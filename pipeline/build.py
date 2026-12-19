"""Builds the self-contained page from curated data, live data and health.

Outputs:
  site/index.html     the full document for GitHub Pages: doctype, charset, viewport,
                      description and Open Graph tags wrapped around the template.
  site/artifact.html  the same page unwrapped, for publishing as a claude.ai artifact
                      (the artifact host adds its own document skeleton).
All data is embedded; neither file makes network calls for data.
"""
from __future__ import annotations

import html as htmllib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ATLAS_NAME, CURATED, DATA, LIVE, ROOT, now_iso, read_json  # noqa: E402

TEMPLATE = ROOT / "template" / "atlas.html"
OUT = ROOT / "site" / "index.html"
OUT_ARTIFACT = ROOT / "site" / "artifact.html"
BODY_MARK = '<div class="wrap">'
TITLE = ATLAS_NAME
NAME_MARK = "__ATLAS_NAME__"  # every occurrence in the template becomes ATLAS_NAME
DESCRIPTION = ("Primary evidence on how the world's leaders and powers relate, starting with the US, China and Russia: "
               "channels, joint projects, bridge people, live data, and a Peace Lab of playable approaches to building peace.")
PLACEHOLDER = "/*__ATLAS_DATA__*/"
LIVE_KEYS = ["openalex", "nobel", "fedreg", "comtrade", "portwatch", "satcat", "migrants"]
MAX_BYTES = 15 * 1024 * 1024

# "Bridges across divides": optional curated stories. If the file is missing, the page gets an empty set
# and hides the feature. ATLAS_BRIDGES overrides the path (for previewing a fixture locally).
BRIDGES = CURATED / "bridges.json"
BRIDGE_KINDS = {"disaster-aid", "rescue", "statement", "cultural", "humanitarian", "economic", "personal", "institutional"}
BRIDGE_CONF = {"ok", "check", "unconfirmed"}


def repo_urls():
    repo = os.environ.get("GITHUB_REPOSITORY", "datazen123/triad-signal-atlas")
    owner, name = repo.split("/", 1)
    live = os.environ.get("ATLAS_LIVE_URL", "https://common-ground-atlas.pages.dev/")
    return live, f"https://github.com/{repo}"


def _text(v) -> str:
    return v.strip() if isinstance(v, str) else ""


def load_bridges(path=None, warn=print) -> dict:
    """Reads bridges.json and keeps only well-formed stories, so one bad entry can't break the page.

    A story needs an id, a pair of two codes, a title, a "what", and at least one http(s) source.
    An unknown kind becomes "personal"; an unknown or missing confidence becomes "unconfirmed", which
    the page flags. Anything dropped is reported on stdout, never silently patched into a claim."""
    path = Path(path or os.environ.get("ATLAS_BRIDGES") or BRIDGES)
    empty = {"about": "", "verified": "", "stories": []}
    if not path.exists():
        return empty
    doc = read_json(path)
    if not isinstance(doc, dict):
        warn(f"bridges: {path.name} is not a readable JSON object; feature hidden")
        return empty
    stories, seen = [], set()
    for i, st in enumerate(doc.get("stories") or []):
        if not isinstance(st, dict):
            warn(f"bridges: story #{i} is not an object; skipped")
            continue
        sid, pair = _text(st.get("id")), st.get("pair")
        src = [{"label": _text(x.get("label")) or _text(x.get("url")), "url": _text(x.get("url")), "lang": _text(x.get("lang"))}
               for x in (st.get("src") or []) if isinstance(x, dict) and _text(x.get("url")).startswith(("http://", "https://"))]
        why = []
        if not sid or sid in seen:
            why.append("missing or duplicate id")
        if not (isinstance(pair, list) and len(pair) == 2 and all(_text(p) for p in pair)):
            why.append("pair must be two codes")
        if not _text(st.get("title")) or not _text(st.get("what")):
            why.append("needs title and what")
        if not src:
            why.append("needs at least one http(s) source")
        if why:
            warn(f"bridges: story {sid or '#' + str(i)} skipped ({'; '.join(why)})")
            continue
        seen.add(sid)
        sides = st.get("sides")
        if not (isinstance(sides, list) and len(sides) == 2):
            sides = pair
        stories.append({
            "id": sid,
            "pair": [_text(p) for p in pair],
            "sides": [_text(x) or _text(p) for x, p in zip(sides, pair)],
            "year": _text(str(st.get("year") or "")),
            "kind": st.get("kind") if st.get("kind") in BRIDGE_KINDS else "personal",
            "who": _text(st.get("who")),
            "title": _text(st.get("title")),
            "what": _text(st.get("what")),
            "why_it_matters": _text(st.get("why_it_matters")),
            "src": src,
            "conf": st.get("conf") if st.get("conf") in BRIDGE_CONF else "unconfirmed",
            "note": _text(st.get("note")),
        })
    return {"about": _text(doc.get("about")), "verified": _text(doc.get("verified")), "stories": stories}


def compose() -> dict:
    channels = read_json(CURATED / "channels.json", {}) or {}
    live = {}
    for key in LIVE_KEYS:
        doc = read_json(LIVE / f"{key}.json")
        if doc and doc.get("payload"):
            live[key] = {k: doc.get(k) for k in ("title", "source_url", "collected_at", "payload")}
    links = (read_json(LIVE / "links.json") or {}).get("payload") or {}
    health = read_json(DATA / "health.json", {}) or {}
    for e in health.get("collectors", {}).values():
        e.pop("trace", None)  # stack traces belong in the issue, not on the public page
    live_url, repo_url = repo_urls()
    out = {
        "name": TITLE,
        "built_at": now_iso(),
        "live_url": live_url,
        "repo_url": repo_url,
        "sources": read_json(CURATED / "sources.json", []),
        "channels": [{"id": k, **v} for k, v in channels.items()],
        "projects": read_json(CURATED / "projects.json", []),
        "people": read_json(CURATED / "people.json", []),
        "live": live,
        "health": health,
        "peace": read_json(CURATED / "peace.json", {}) or {},
        "bridges": load_bridges(),
        "links": {"healed": links.get("healed", {}), "counts": links.get("counts", {})},
        "geo": read_json(CURATED / "geo.json", {}) or {},
        "worldmap": read_json(CURATED / "worldmap.json"),
        "synonyms": read_json(SYNONYMS, {}) or {},
        "version": version_hash(),
    }
    out["index"] = build_index(out)
    return out


EXTRA_CSS = ROOT / "template" / "extra.css"
EXTRA_JS = ROOT / "template" / "extra.js"
SYNONYMS = CURATED / "synonyms.json"
DATA_OUT = ROOT / "site" / "data.json"


def _words(*parts):
    import re as _re
    out = []
    for p in parts:
        if isinstance(p, (list, tuple)):
            p = " ".join(str(x) for x in p)
        out += _re.findall(r"[a-z0-9\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]+", str(p or "").lower())
    return sorted(set(out))


def build_index(d: dict) -> list:
    """One entry per searchable thing: k kind, key card key, t title, s subtitle, tt title words, tx text words, p panel."""
    idx = []
    for s in d["sources"]:
        idx.append({"k": "src", "key": f"src:{s['id']}", "t": s["name"], "s": f"{s.get('pub','')} · {s.get('watch','')}", "p": "sec-sky",
                    "tt": _words(s["name"], s.get("pub")), "tx": _words(s.get("watch"), s.get("cav"), s.get("topics"), s.get("cov"), s.get("hq"), s.get("cat")), "boost": 1})
    for c in d["channels"]:
        idx.append({"k": "ch", "key": f"ch:{c['id']}", "t": c.get("title", ""), "s": f"{c.get('dyad','')} · {c.get('status','')} · {c.get('desc','')}", "p": "sec-ch",
                    "tt": _words(c.get("title")), "tx": _words(c.get("desc"), c.get("dyad"), c.get("status"), c.get("note"))})
    for pj in d["projects"]:
        idx.append({"k": "project", "key": f"project:{pj['id']}", "t": pj["name"], "s": pj.get("achieved", ""), "p": "sec-web",
                    "tt": _words(pj["name"]), "tx": _words(pj.get("achieved"), pj.get("domain"), pj.get("members"), pj.get("caveat"))})
    for pe in d["people"]:
        idx.append({"k": "person", "key": f"person:{pe['id']}", "t": pe["name"], "s": pe.get("did", ""), "p": "sec-web",
                    "tt": _words(pe["name"], pe.get("native")), "tx": _words(pe.get("did"), pe.get("cat"), pe.get("from"), pe.get("to"), pe.get("years"))})
    for n in (d.get("peace") or {}).get("nodes", []):
        idx.append({"k": "peace", "key": f"peace:{n['id']}", "t": n["name"], "s": n.get("what", ""), "p": "sec-peace",
                    "tt": _words(n["name"]), "tx": _words(n.get("what"), n.get("why"), n.get("mvp"), n.get("q"), n.get("tags"), n.get("domain"), n.get("src"))})
    for b in (d.get("bridges") or {}).get("stories", []):
        idx.append({"k": "bridge", "key": f"bridge:{b['id']}", "t": b["title"], "s": f"{' – '.join(b.get('sides') or b['pair'])} · {b.get('year','')}", "p": "sec-divides",
                    "tt": _words(b["title"], b.get("sides"), b.get("pair")), "tx": _words(b.get("what"), b.get("why_it_matters"), b.get("who"), b.get("kind"), b.get("year"))})
    for w in (d.get("peace") or {}).get("words", []):
        idx.append({"k": "word", "key": f"word:{w.get('lang','')}", "t": f"{w.get('w','')} · {w.get('lang','')}", "s": w.get("lit", ""), "p": "sec-peace",
                    "tt": _words(w.get("w"), w.get("rom"), w.get("lang")), "tx": _words(w.get("lit"))})
    for pid, title, blurb in [("sec-peace", "Peace Lab", "75 approaches to peace, playable"), ("sec-sky", "Sources", "116 primary sources on a sky, a map, a list"),
                              ("sec-ch", "Channels", "who still talks to whom"), ("sec-web", "Powers web", "joint projects and bridge people over time"),
                              ("sec-bridges", "Bridges", "people between powers, matrix and map"), ("sec-divides", "Across divides", "moments people reached across a divide"),
                              ("sec-pulse", "Live pulse", "research, trade, satellites, shipping, export controls"), ("sec-ladder", "Evidence ladder", "how hard each kind of evidence is to fake"),
                              ("sec-cal", "Release calendar", "when the big datasets come out"), ("sec-health", "Data health", "pipeline status")]:
        idx.append({"k": "panel", "key": f"panel:{pid}", "t": title, "s": blurb, "p": pid, "tt": _words(title), "tx": _words(blurb), "boost": .5})
    return idx


def version_hash() -> str:
    import hashlib
    h = hashlib.sha1()
    for f in (TEMPLATE, EXTRA_CSS, EXTRA_JS):
        if f.exists():
            h.update(f.read_bytes())
    return h.hexdigest()[:10]


def render(data: dict) -> str:
    tpl = TEMPLATE.read_text(encoding="utf-8")
    tpl = tpl.replace("/*__EXTRA_CSS__*/", EXTRA_CSS.read_text(encoding="utf-8") if EXTRA_CSS.exists() else "")
    tpl = tpl.replace("/*__EXTRA_JS__*/", EXTRA_JS.read_text(encoding="utf-8") if EXTRA_JS.exists() else "")
    if tpl.count(PLACEHOLDER) != 1:
        raise SystemExit("template must contain the data placeholder exactly once")
    if NAME_MARK not in tpl:
        raise SystemExit(f"template must use the {NAME_MARK} placeholder for the display name")
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    # The name goes in before the data, so a data string that happens to contain the mark stays untouched.
    return tpl.replace(NAME_MARK, htmllib.escape(TITLE)).replace(PLACEHOLDER, blob)


def wrap(page: str, live_url: str) -> str:
    """Wraps the template output in a standards-mode document for GitHub Pages."""
    if page.count(BODY_MARK) != 1:
        raise SystemExit(f"template must contain {BODY_MARK!r} exactly once")
    head, body = page.split(BODY_MARK, 1)
    e = htmllib.escape
    meta = "\n".join([
        "<!doctype html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        '<meta name="color-scheme" content="dark">',
        '<meta name="theme-color" content="#0a0f1e">',
        f'<meta name="description" content="{e(DESCRIPTION)}">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:title" content="{e(TITLE)}">',
        f'<meta property="og:description" content="{e(DESCRIPTION)}">',
        f'<meta property="og:url" content="{e(live_url)}">',
        f'<meta property="og:site_name" content="{e(TITLE)}">',
        f'<meta property="og:image" content="{e(live_url)}og.png">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:image" content="{e(live_url)}og.png">',
        f'<meta name="twitter:title" content="{e(TITLE)}">',
        f'<meta name="twitter:description" content="{e(DESCRIPTION)}">',
        f'<link rel="canonical" href="{e(live_url)}">',
        "<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
        "%3Ccircle cx='16' cy='16' r='14' fill='%230a0f1e'/%3E%3Ccircle cx='16' cy='16' r='5' fill='%239fe6d6'/%3E%3C/svg%3E\">",
    ])
    return f"{meta}\n{head.strip()}\n</head>\n<body>\n{BODY_MARK}{body.rstrip()}\n</body>\n</html>\n"


def check(html: str, data: dict) -> list[str]:
    problems = []
    if len(html.encode()) > MAX_BYTES:
        problems.append(f"page is {len(html.encode())} bytes, over the limit")
    for key in ("sources", "channels", "projects", "people"):
        if not data[key]:
            problems.append(f"no {key} in curated data")
    if not (data.get("peace") or {}).get("nodes"):
        problems.append("no Peace Lab nodes in curated data (data/curated/peace.json)")
    start = html.index('type="application/json">') + len('type="application/json">')
    end = html.index("</script>", start)
    json.loads(html[start:end])  # raises if the embedded data is not valid JSON
    return problems


def main() -> int:
    data = compose()
    html = render(data)
    problems = check(html, data)
    if problems:
        print("BUILD FAILED:", *problems, sep="\n  ")
        return 1
    page = wrap(html, data["live_url"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    DATA_OUT.write_text(json.dumps({"built_at": data["built_at"], "version": data["version"], "live": data["live"], "health": data["health"], "links": data["links"]},
                                   ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    OUT_ARTIFACT.write_text(html, encoding="utf-8")
    (OUT.parent / ".nojekyll").write_text("")
    print(f"built {OUT.relative_to(ROOT)} ({len(page.encode()) // 1024} KB) and {OUT_ARTIFACT.relative_to(ROOT)} (unwrapped), "
          f"live datasets: {', '.join(data['live']) or 'none yet'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
