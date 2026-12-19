"""Co-authored research papers between each pair of powers, per year (OpenAlex).

A paper counts for a pair when its author list includes institutions in both.
This is raw cooperation data that keeps flowing even when politics sour.

Payload:
  pairs        {"US-CN": {"2000": n, ...}, ...}        per-year series since FIRST_YEAR (21 pairs)
  totals       {"US": {...}, ...}                       per-year series per power
  fields       {"US-CN": [{"field": "Medicine", "count": n}, ...], ...}
               distribution by primary_topic.field over the last 3 full years (top 12, desc)
  papers       {"US-CN": [{"title","year","cited","field","topic","url","oa"}, ...], ...}
               the 12 most-cited co-authored papers of the last 3 full years
  window       "2023-2025"  the 3-full-year window used by fields and papers
  first_year, note

Calls: 21 pair series + 7 totals + 21 field groupings + 21 paper lists = 70 when every
first-choice URL works (try_variants only spends extra calls on failure).
"""
import os
import time
from itertools import combinations

from common import get_json, today, try_variants

NAME = "openalex"
TITLE = "Research co-authorship (OpenAlex)"
EVERY_DAYS = 7
SOURCE_URL = "https://openalex.org"

# ISO codes OpenAlex uses. The EU is approximated by its largest research systems.
CODES = {
    "US": "US", "CN": "CN", "RU": "RU", "UK": "GB", "IN": "IN", "JP": "JP",
    "EU": "DE|FR|IT|ES|NL|SE|BE|AT|PL|DK|FI|IE|PT|CZ|GR",
}
FIRST_YEAR = 2000
TOP_N = 12
PAUSE = 0.3  # seconds between calls (polite pool etiquette)
# Verified 2026-12-19: every one of these is returned by select=; authorships is left out on
# purpose (one 7-author paper carried 5.8 KB of it; thousand-author papers would be megabytes).
PAPER_SELECT = "id,doi,title,publication_year,cited_by_count,primary_topic,open_access"

# Filter spellings, best first. The winner of the first call is moved to the front for the rest.
_FIELDS = ("authorships.institutions.country_code", "institutions.country_code")
_JOINERS = (",", "+")
_variants: list[tuple[str, str]] = [(f, j) for f in _FIELDS for j in _JOINERS]


def _window() -> tuple[int, int]:
    """The last three full calendar years."""
    y = today().year
    return y - 3, y - 1


def _mailto() -> str:
    mail = os.environ.get("CONTACT_EMAIL")
    return f"&mailto={mail}" if mail else ""


def _url(field: str, codes: list[str], joiner: str, years: tuple[int, int], tail: str) -> str:
    parts = [f"{field}:{c}" for c in codes] + [f"publication_year:{years[0]}-{years[1]}"]
    return "https://api.openalex.org/works?filter=" + joiner.join(parts) + tail + _mailto()


def _get(codes: list[str], years: tuple[int, int], tail: str) -> dict:
    """GET one works query, trying the filter spellings in order and remembering the winner."""
    global _variants
    variants = [(f"{f}{j}", lambda f=f, j=j: get_json(_url(f, codes, j, years, tail))) for f, j in _variants]
    label, data = try_variants(variants)
    won = next((v for v in _variants if f"{v[0]}{v[1]}" == label), None)
    if won and _variants[0] != won:
        _variants = [won] + [v for v in _variants if v != won]
    time.sleep(PAUSE)
    return data


def _series(codes: list[str]) -> dict:
    data = _get(codes, (FIRST_YEAR, today().year), "&group_by=publication_year&per-page=200")
    out = {}
    for g in data.get("group_by", []):
        try:
            out[str(int(g["key"]))] = int(g["count"])
        except (KeyError, ValueError, TypeError):
            continue
    return dict(sorted(out.items()))


def _fields(codes: list[str]) -> list[dict]:
    """Top fields by paper count. group_by keys look like https://openalex.org/fields/27 and
    key_display_name carries the name ("Medicine")."""
    data = _get(codes, _window(), "&group_by=primary_topic.field.id&per-page=200")
    out = []
    for g in data.get("group_by", []):
        name = g.get("key_display_name") or str(g.get("key", "")).rsplit("/", 1)[-1]
        try:
            n = int(g["count"])
        except (KeyError, ValueError, TypeError):
            continue
        if name and n > 0:
            out.append({"field": name, "count": n})
    out.sort(key=lambda x: -x["count"])
    return out[:TOP_N]


def _papers(codes: list[str]) -> list[dict]:
    data = _get(codes, _window(), f"&sort=cited_by_count:desc&per-page={TOP_N}&select={PAPER_SELECT}")
    out = []
    for w in data.get("results", []):
        if not isinstance(w, dict):
            continue
        topic = w.get("primary_topic") or {}
        field = (topic.get("field") or {}).get("display_name") or ""
        url = w.get("doi") or w.get("id") or ""
        title = (w.get("title") or "").strip()
        if not title or not url:
            continue
        out.append({
            "title": title[:300],
            "year": w.get("publication_year"),
            "cited": int(w.get("cited_by_count") or 0),
            "field": field,
            "topic": topic.get("display_name") or "",
            "url": url,
            "oa": bool((w.get("open_access") or {}).get("is_oa")),
        })
    return out[:TOP_N]


def collect(prev):
    pairs, fields, papers = {}, {}, {}
    for a, b in combinations(CODES, 2):
        key = f"{a}-{b}"
        codes = [CODES[a], CODES[b]]
        pairs[key] = _series(codes)
        fields[key] = _fields(codes)
        papers[key] = _papers(codes)
    totals = {k: _series([v]) for k, v in CODES.items()}
    lo, hi = _window()
    return {"pairs": pairs, "totals": totals, "first_year": FIRST_YEAR,
            "fields": fields, "papers": papers, "window": f"{lo}-{hi}",
            "note": "EU approximated by 15 member states' institutions. "
                    f"fields and papers cover {lo}-{hi}; papers ranked by citations."}


def validate(payload, prev):
    problems = []
    pairs = payload.get("pairs", {})
    if len(pairs) < 21:
        problems.append(f"expected 21 pairs, got {len(pairs)}")
    us_cn = pairs.get("US-CN", {})
    if len(us_cn) < 10 or max(us_cn.values() or [0]) < 1000:
        problems.append("US-CN series implausibly small")
    if prev:
        old = prev.get("pairs", {}).get("US-CN", {}).get("2019")
        new = us_cn.get("2019")
        if old and new and abs(new - old) / old > 0.35:
            problems.append(f"US-CN 2019 count jumped {old}->{new}; API semantics may have changed")
    fields = payload.get("fields", {})
    papers = payload.get("papers", {})
    if len(fields.get("US-CN") or []) < 5:
        problems.append("US-CN field distribution missing or too small")
    us_cn_papers = papers.get("US-CN") or []
    if len(us_cn_papers) < 5:
        problems.append(f"US-CN top papers missing or too few ({len(us_cn_papers)})")
    elif not all(p.get("title") and str(p.get("url", "")).startswith("http") for p in us_cn_papers):
        problems.append("US-CN papers have entries without title or URL")
    return problems
