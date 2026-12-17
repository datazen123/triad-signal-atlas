"""Collects reader reviews into one digest. Standard library, no AI, runs daily in Actions.

Reviews arrive as GitHub issues labelled `review` (the page's review widget opens a
prefilled issue). This script groups them by panel and by the rule they cite, counts
repeats, and writes:
  loop/reviews.json   machine-readable, consumed by the revise pass
  loop/DIGEST.md      human-readable, what the owner sees at a glance
It also closes the loop on recurrence: a panel or rule mentioned 3+ times is flagged
`ripe`, which is the trigger the revise pass acts on.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "loop" / "reviews.json"
OUT_MD = ROOT / "loop" / "DIGEST.md"
RIPE = 3


def gh(path):
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY", "datazen123/triad-signal-atlas")
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}{path}", headers={
        "Accept": "application/vnd.github+json", "User-Agent": "atlas-loop",
        **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def parse(issue):
    body = issue.get("body") or ""
    field = lambda k: (re.search(rf"^{k}:\s*(.+)$", body, re.M) or [None, ""])[1].strip()
    return {
        "n": issue["number"], "url": issue["html_url"], "state": issue["state"],
        "created": issue["created_at"][:10], "author": (issue.get("user") or {}).get("login", ""),
        "panel": field("panel") or "unknown", "verdict": field("verdict") or "unclear",
        "rule": field("rule"), "layout": field("layout"), "note": field("note")[:400],
        "title": issue["title"][:120],
    }


def main() -> int:
    try:
        raw = [i for i in gh("/issues?labels=review&state=all&per_page=100") if "pull_request" not in i]
    except Exception as e:  # noqa: BLE001
        print(f"digest: GitHub unavailable ({e}); keeping previous digest")
        return 0
    reviews = [parse(i) for i in raw]
    open_r = [r for r in reviews if r["state"] == "open"]
    by_panel = Counter(r["panel"] for r in open_r if r["verdict"] != "clear")
    by_rule = Counter(r["rule"] for r in open_r if r["rule"])
    layout = Counter(r["layout"] for r in open_r if r["layout"])
    ripe = {"panels": [p for p, n in by_panel.items() if n >= RIPE], "rules": [k for k, n in by_rule.items() if n >= RIPE]}
    doc = {"generated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "open": len(open_r),
           "total": len(reviews), "by_panel": dict(by_panel), "by_rule": dict(by_rule), "layout": dict(layout),
           "ripe": ripe, "reviews": open_r}
    OUT_JSON.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    lines = [f"# Review digest · {doc['generated'][:10]}", "",
             f"**{len(open_r)} open** of {len(reviews)} reviews. Ripe for the revise pass: "
             f"{', '.join(ripe['panels'] + ripe['rules']) or 'nothing yet'}.", "",
             "## Unclear, by panel", "| panel | reports |", "|---|---|",
             *[f"| {p} | {n} |" for p, n in by_panel.most_common()],
             "", "## Layout experiment L1 (swipe panels)", "| vote | n |", "|---|---|",
             *[f"| {k} | {n} |" for k, n in layout.most_common()],
             "", "## Latest notes", *[f"- #{r['n']} `{r['panel']}` {r['verdict']}: {r['note'] or r['title']}" for r in open_r[:15]]]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"digest: {len(open_r)} open reviews, ripe={ripe}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
