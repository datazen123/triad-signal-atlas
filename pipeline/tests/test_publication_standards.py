"""Publication standards: sourcing balance, as-of dates, the no-recognition note, the dome's pair cap,
and README/CLAUDE.md counts that must match the curated data."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PIPE = Path(__file__).resolve().parents[1]
ROOT = PIPE.parent
sys.path.insert(0, str(PIPE))

import build  # noqa: E402
import common  # noqa: E402

NODE = shutil.which("node")
TEMPLATE = (ROOT / "template" / "atlas.html").read_text(encoding="utf-8")


def ch(dyad, *urls):
    return {"dyad": dyad, "links": [{"label": "x", "url": u} for u in urls]}


class SourcingBalanceTests(unittest.TestCase):
    def test_side_of_domains(self):
        cases = {
            "https://www.whitehouse.gov/fact-sheets/x/": "US",
            "https://2021-2025.state.gov/x": "US",
            "https://www.fmprc.gov.cn/mfa_eng/x.html": "CN",
            "http://eng.mod.gov.cn/x.html": "CN",
            "https://www.tid.gov.hk/x.pdf": "CN",
            "http://en.kremlin.ru/events/president/news/1": "RU",
            "http://government.ru/news/1/": "RU",
            "https://www.gov.uk/government/x": "UK",
            "https://assets.publishing.service.gov.uk/x.pdf": "UK",
            "https://www.eeas.europa.eu/x": "EU",
            "https://japan.kantei.go.jp/x": "JP",
            "https://www.pib.gov.in/x": "IN",
            "https://india.un.org/en/x": None,   # a UN country team is a third party, not India
            "https://www.mofa.gov.ae/x": None,   # a third government
            "https://www.iter.org/x": None,
            "https://notgov.cn.example.com/": None,
        }
        for url, side in cases.items():
            self.assertEqual(build.side_of(url), side, url)

    def test_both_one_third_none(self):
        b = build.sourcing_balance
        self.assertEqual(b(ch("US–CN", "https://www.whitehouse.gov/a", "https://www.mfa.gov.cn/b"))["kind"], "both")
        one = b(ch("US–CN", "https://www.mfa.gov.cn/b"))
        self.assertEqual((one["kind"], one["sides"], one["label"]), ("one", ["CN"], "One side only: CN"))
        mixed = b(ch("US–RU", "https://2021-2025.state.gov/a", "https://india.un.org/b"))
        self.assertEqual(mixed["label"], "One side only: US + third party")
        self.assertEqual(b(ch("CN–RU", "https://www.un.org/a"))["kind"], "third")
        self.assertEqual(b(ch("CN–RU"))["kind"], "none")
        # a third power's page does not count as either side of this pair
        self.assertEqual(b(ch("UK–JP", "https://www.whitehouse.gov/a"))["kind"], "third")

    def test_multilateral(self):
        m = build.sourcing_balance(ch("Multilateral", "https://www.iter.org/a", "https://www.whitehouse.gov/b"))
        self.assertEqual(m["kind"], "multi")
        self.assertTrue(m["third"])
        self.assertIn("Intergovernmental", m["label"])

    def test_every_built_channel_has_a_label(self):
        data = build.compose()
        for c in data["channels"]:
            self.assertIn(c["balance"]["kind"], {"both", "one", "third", "none", "multi"}, c["id"])
            self.assertTrue(c["balance"]["label"], c["id"])
        # the template shows the label on each card and explains it in Methods
        self.assertIn("balHTML(c)", TEMPLATE)
        self.assertIn("<h3>Sourcing balance</h3>", TEMPLATE)

    def test_uscn_summits_cites_both_governments(self):
        channels = common.read_json(common.CURATED / "channels.json")
        self.assertEqual(build.sourcing_balance(channels["uscn_summits"])["kind"], "both")


class AsOfTests(unittest.TestCase):
    def test_asof_is_iso(self):
        channels = common.read_json(common.CURATED / "channels.json")
        for k, v in channels.items():
            self.assertRegex(v.get("asof", ""), r"^\d{4}(-\d{2}(-\d{2})?)?$", k)

    def test_age_badge_in_template(self):
        self.assertIn("asofHTML(c)", TEMPLATE)
        self.assertIn("<h3>What \"as of\" means</h3>", TEMPLATE)


class SensitivePairTests(unittest.TestCase):
    NOTE = "Pairings describe people and projects, not recognition or sovereignty claims."

    def test_note_text(self):
        self.assertEqual(build.SENSITIVE_NOTE, self.NOTE)
        self.assertIn(self.NOTE, TEMPLATE)  # Methods states it for every reader

    def test_sensitive_pairs_are_flagged_in_either_order(self):
        doc = {"stories": [
            {"id": "a", "pair": ["CN", "TW"], "title": "t", "what": "w", "src": [{"url": "https://e.org/1"}]},
            {"id": "b", "pair": ["TW", "CN"], "title": "t", "what": "w", "src": [{"url": "https://e.org/2"}]},
            {"id": "c", "pair": ["KP", "KR"], "title": "t", "what": "w", "src": [{"url": "https://e.org/3"}]},
            {"id": "d", "pair": ["FR", "DE"], "title": "t", "what": "w", "src": [{"url": "https://e.org/4"}]},
        ]}
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "b.json"
            p.write_text(json.dumps(doc), encoding="utf-8")
            out = build.load_bridges(p, warn=lambda *_: None)
        flags = {s["id"]: s["sensitive"] for s in out["stories"]}
        self.assertEqual(flags, {"a": True, "b": True, "c": True, "d": False})
        self.assertEqual(out["sensitive_note"], self.NOTE)

    def test_curated_sensitive_stories_render_the_note(self):
        data = build.compose()
        stories = data["bridges"]["stories"]
        sens = {tuple(sorted(s["pair"])) for s in stories if s["sensitive"]}
        for pair in [("CN", "TW"), ("IL", "PS"), ("RU", "UA"), ("KP", "KR")]:
            self.assertIn(pair, sens)
        # both the hover card and the list card call standing(b)
        self.assertGreaterEqual(TEMPLATE.count("${standing(b)}"), 2)


@unittest.skipUnless(NODE, "node not installed")
class DomeFeatureTests(unittest.TestCase):
    def test_only_sourced_stories_are_featured(self):
        self.assertIn("BST.filter(b=>b.conf==='ok')", TEMPLATE)

    def test_no_pair_exceeds_a_quarter_of_the_bridge_slot(self):
        sched = re.search(r"/\*SCHED:BEGIN\*/(.*?)/\*SCHED:END\*/", TEMPLATE, flags=re.S).group(1)
        stories = [s for s in build.compose()["bridges"]["stories"] if s["conf"] == "ok"]
        items = [{"id": "b:" + s["id"], "group": "-".join(sorted(s["pair"])), "w": 1} for s in stories]
        code = sched + """
let seed = 7; const rnd = () => (seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296;
const items = ITEMS; const seen = {}; let now = 1e12; const shown = {}; const N = 600;
for (let i = 0; i < N; i++) {
  const it = schedPick(capGroups(items, seen, .25), seen, [], now, rnd);
  const s = seen[it.id] || (seen[it.id] = {s: 0, o: 0, l: 0}); s.s++; s.l = now; now += 60000;
  shown[it.group] = (shown[it.group] || 0) + 1;
}
console.log(JSON.stringify({max: Math.max(...Object.values(shown)) / N, cntw: (shown['CN-TW'] || 0) / N,
  uncapped: items.filter(i => i.group === 'CN-TW').length / items.length}));
""".replace("ITEMS", json.dumps(items))
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "cap.js"
            f.write_text(code, encoding="utf-8")
            r = subprocess.run([NODE, str(f)], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertLessEqual(out["max"], 0.26, out)
        self.assertLessEqual(out["cntw"], 0.26, out)


class DocCountTests(unittest.TestCase):
    """README.md and CLAUDE.md quote the curated counts; this fails when they drift from the data."""

    def counts(self):
        c = common.CURATED
        return {
            "sources": len(common.read_json(c / "sources.json")),
            "channels": len(common.read_json(c / "channels.json")),
            "projects": len(common.read_json(c / "projects.json")),
            "people": len(common.read_json(c / "people.json")),
            "bridges": len(common.read_json(c / "bridges.json")["stories"]),
            "nodes": len(common.read_json(c / "peace.json")["nodes"]),
        }

    def test_readme_counts(self):
        n = self.counts()
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        expect = {
            rf"\*\*{n['sources']} primary sources\*\*": "sources",
            rf"\*\*{n['channels']} diplomatic and security channels\*\*": "channels",
            rf"\*\*{n['projects']} joint projects\*\*": "projects",
            rf"\*\*{n['people']} documented bridge-builders\*\*": "people",
            rf"\*\*{n['bridges']} bridge stories across divides\*\*": "bridges",
            rf"The {n['sources']} sources": "sources table row",
        }
        for pattern, what in expect.items():
            self.assertTrue(re.search(pattern, text), f"README.md {what} count is out of date; expected {pattern}")

    def test_claude_md_counts(self):
        n = self.counts()
        text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn(f"{n['sources']} sources, {n['channels']} channels, {n['projects']} projects and {n['people']} people", text)
        self.assertIn(f"{n['bridges']} bridge stories", text)


if __name__ == "__main__":
    unittest.main()
