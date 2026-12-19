"""Active satellites and yearly launches by owner (CelesTrak SATCAT), plus what they are for.

Owner codes follow CelesTrak (https://celestrak.org/satcat/sources.php): US, PRC,
CIS (Russia/USSR), IND/ISRO, JPN, UK, and the EU member states plus European
bodies (ESA, ESRO, EUMETSAT, EUTELSAT, SES and the France/Germany and France/Italy
joint codes), which are summed into EU. 'ISS' objects are jointly owned.

Purpose: CelesTrak's GROUP lists (https://celestrak.org/NORAD/elements/) are fetched as
GP CSV (gp.php?GROUP=<g>&FORMAT=csv; OMM keywords as columns, incl. NORAD_CAT_ID and
OBJECT_NAME) and joined to the SATCAT on NORAD_CAT_ID. Each active payload gets the
first category whose group lists it; active payloads in no fetched group are "other".

Payload:
  active_payloads        {"US": n, ...}
  payloads_launched      {"US": {"2016": n, ...}, ...}  last 10 years
  purpose                {"US": {"communications": n, "navigation": n, ...}, ...}
  purpose_groups_fetched k, purpose_groups_failed k, purpose_groups_failed_names [...]
"""
import csv
import io
import time

from common import http_get, today, try_variants

NAME = "satcat"
TITLE = "Satellites in orbit (CelesTrak SATCAT)"
EVERY_DAYS = 7
SOURCE_URL = "https://celestrak.org/satcat/search.php"

EU_OWNERS = {
    "ASRA", "BEL", "BUL", "HRV", "CZCH", "DEN", "EST", "FIN", "FR", "GER", "GREC", "HUN", "IRL",
    "IT", "LTU", "LUXE", "NETH", "POL", "POR", "ROM", "SVK", "SVN", "SPN", "SWED",
    "ESA", "ESRO", "EUME", "EUTE", "SES", "FGER", "FRIT",
}
OWNER_TO_POWER = {
    "US": "US", "PRC": "CN", "CIS": "RU", "IND": "IN", "ISRO": "IN", "JPN": "JP", "UK": "UK",
    "ISS": "JOINT", **{c: "EU" for c in EU_OWNERS},
}
ACTIVE = set("+PBSX")
POWERS = ("US", "CN", "RU", "EU", "IN", "JP", "UK")

# Category -> CelesTrak GROUP names (verified against the Current GP Data page, 2026-12-19).
# Order matters: a satellite in several groups takes the first category listed here.
PURPOSE_GROUPS = [
    ("stations", ["stations"]),
    ("navigation", ["gnss", "gps-ops", "glo-ops", "galileo", "beidou", "sbas"]),
    ("earth-observation", ["weather", "resource", "sar", "sarsat", "dmc", "planet", "spire"]),
    ("science", ["science", "geodetic", "engineering", "education"]),
    ("military", ["military", "radar"]),
    ("communications", ["starlink", "oneweb", "iridium-NEXT", "intelsat", "ses", "eutelsat", "telesat",
                        "geo", "orbcomm", "globalstar", "qianfan", "hulianwang", "kuiper",
                        "x-comm", "other-comm"]),
]  # 35 groups. Left out on purpose: tdrss (TDRS are in geo), argos (hosted on weather/resource sats),
   # amateur/satnogs/cubesat (hobby and form-factor lists, not a use), analyst/visual/last-30-days/debris.
MAX_GROUPS = 35
PAUSE = 0.3
GP_URL = "https://celestrak.org/NORAD/elements/gp.php?GROUP={group}&FORMAT=csv"


def _group_ids(group: str) -> set[int]:
    raw = http_get(GP_URL.format(group=group), timeout=120)
    text = raw.decode("utf-8", "replace")
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or "NORAD_CAT_ID" not in reader.fieldnames:
        raise ValueError(f"group {group}: no NORAD_CAT_ID column (got {text[:80]!r})")
    ids = set()
    for row in reader:
        try:
            ids.add(int((row.get("NORAD_CAT_ID") or "").strip()))
        except ValueError:
            continue
    return ids


def _purposes() -> tuple[dict[int, str], int, list[str]]:
    """NORAD id -> category for every fetched group. Individual group failures are skipped."""
    cat_of: dict[int, str] = {}
    fetched, failed = 0, []
    budget = MAX_GROUPS
    for cat, groups in PURPOSE_GROUPS:
        for g in groups:
            if budget <= 0:
                failed.append(f"{g} (budget)")
                continue
            budget -= 1
            try:
                ids = _group_ids(g)
            except Exception as e:  # noqa: BLE001 - one dead group must not sink the collector
                failed.append(f"{g}: {str(e)[:60]}")
                continue
            fetched += 1
            for i in ids:
                cat_of.setdefault(i, cat)
            time.sleep(PAUSE)
    return cat_of, fetched, failed


def collect(prev):
    _, raw = try_variants([
        ("pub-csv", lambda: http_get("https://celestrak.org/pub/satcat.csv", timeout=120)),
        ("query-csv", lambda: http_get("https://celestrak.org/satcat/records.php?GROUP=active&FORMAT=csv", timeout=120)),
    ])
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8", "replace")))
    active, launches = {}, {}
    active_ids: dict[str, list[int]] = {}
    first = today().year - 10
    for row in reader:
        power = OWNER_TO_POWER.get((row.get("OWNER") or "").strip())
        if not power:
            continue
        is_payload = (row.get("OBJECT_TYPE") or "PAY").strip() == "PAY"
        if is_payload and (row.get("OPS_STATUS_CODE") or "").strip() in ACTIVE and not (row.get("DECAY_DATE") or "").strip():
            active[power] = active.get(power, 0) + 1
            try:
                active_ids.setdefault(power, []).append(int((row.get("NORAD_CAT_ID") or "").strip()))
            except ValueError:
                pass
        y = (row.get("LAUNCH_DATE") or "")[:4]
        if is_payload and y.isdigit() and int(y) >= first:
            launches.setdefault(power, {}).setdefault(y, 0)
            launches[power][y] += 1

    cat_of, fetched, failed = _purposes()
    purpose = {}
    for power in POWERS:
        counts: dict[str, int] = {}
        for i in active_ids.get(power, []):
            c = cat_of.get(i, "other")
            counts[c] = counts.get(c, 0) + 1
        purpose[power] = dict(sorted(counts.items(), key=lambda kv: -kv[1]))

    return {"active_payloads": active,
            "payloads_launched": {k: dict(sorted(v.items())) for k, v in launches.items()},
            "purpose": purpose, "purpose_groups_fetched": fetched,
            "purpose_groups_failed": len(failed), "purpose_groups_failed_names": failed}


def validate(payload, prev):
    a = payload.get("active_payloads", {})
    problems = []
    if a.get("US", 0) < 1000:
        problems.append(f"US active payloads implausibly low ({a.get('US')})")
    if a.get("CN", 0) < 100:
        problems.append("China active payloads implausibly low")
    purpose = payload.get("purpose")
    if purpose is not None:
        us = purpose.get("US", {})
        if payload.get("purpose_groups_fetched", 0) == 0:
            problems.append("no CelesTrak GROUP list could be fetched; purpose breakdown is empty")
        elif us.get("communications", 0) < 1000:
            problems.append(f"US communications payloads implausibly low ({us.get('communications', 0)})")
    return problems
