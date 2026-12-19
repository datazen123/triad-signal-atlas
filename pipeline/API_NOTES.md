# API endpoint verification

## Live run, 2026-10-13 (plain urllib, `doctor.py --force`)

All eight collectors returned `ok` against the real APIs. Response shapes were checked against the
test fixtures, and the fixtures were updated to match:

| Collector | Live result | What changed |
|-----------|-------------|--------------|
| openalex | 21 pairs, 2000 to now. `group_by[].key` is the year as a string; `meta` carries `groups_count` | Fixture only. The current year can exceed the previous one (2026 US-CN: 96k against 65k for 2025), so the page already drops the current partial year |
| nobel | 1,028 laureates. `links[]` holds an API link first, then the `www.nobelprize.org/laureate/{id}` page; `links.next` is absent on the last page | Fixture only |
| fedreg | Yearly facets keyed `"YYYY-01-01": {count, name}` from 1994 | None |
| comtrade | 32 of 32 flow-years, including US as reporter. One `TOTAL` row with `customsCode` C00 and `motCode` 0 | Fixture only |
| portwatch | `date` is a `YYYY-MM-DD` string; `exceededTransferLimit` paging works | None |
| satcat | `pub/satcat.csv` has 17 columns | EU owner map was missing real member codes (GREC, POR, BEL, ASRA, DEN, CZCH, ...). Now built from the official list at celestrak.org/satcat/sources.php |
| migrants | 2024 workbook, Table 1, 39 pairs (China-born in the US: 2,488,775) | **Bug fixed.** The title cell "International Migrant Stock 2024: Destination and origin" matched both labels, so both columns locked onto it and 0 pairs were parsed. The header row is row 11 (cols B and F; years in H to O, males from P) |
| links | 243 URLs | Network-level failures (timeouts, TLS errors, geo-blocks on kremlin.ru, mil.ru, gazprom.com) were counted as dead and would have been swapped for archive copies. They are now "unreachable" and left alone; only 404/410 counts as dead |

Note: un.org returns 403 to curl's default user agent but serves the pipeline's own user agent.

---

## Original desk check

Checked 2026-10-12 via WebFetch, after the permissions were approved.

**Caveat about the samples:** WebFetch passes pages through a summarizer that will not quote more than
about 125 characters verbatim. So the samples below are exact short quotes where marked `verbatim`. Everything
else is a structured dump that the fetch tool reported field by field (key names and values as returned), not a
raw byte-for-byte copy.

Status legend:
- **VERIFIED**: live call succeeded
- **DOCS-ONLY**: live call failed; structure confirmed from official docs/spec
- **FAILED**: neither worked

| # | Endpoint | Status |
|---|----------|--------|
| 1 | OpenAlex | DOCS-ONLY. Every live call to api.openalex.org returned CLIENT_ERROR (6 attempts, several URL forms) |
| 2 | Nobel v2.1 | DOCS-ONLY. api.nobelprize.org returned CLIENT_ERROR every time; the OpenAPI spec was read from SwaggerHub |
| 3 | Federal Register documents + yearly facets | VERIFIED |
| 4 | UN Comtrade preview | VERIFIED for 156→643. 643 as reporter returns `count:0`. 842 was inconclusive |
| 5 | Wayback availability | VERIFIED |
| 6 | OFAC SDN/ADD CSVs | FAILED. All 4 URLs and the docs pages returned CLIENT_ERROR |
| 7 | CelesTrak SATCAT | csv: FAILED (ROBOTS_DISALLOWED for WebFetch only). Columns and codes are DOCS-VERIFIED |
| 8 | IMF PortWatch | VERIFIED. FeatureServer URL found and queried |
| 9 | World Bank | VERIFIED |
| 10 | UN DESA Migrant Stock 2024 | Download URLs VERIFIED. xlsx unreadable via WebFetch (binary). **No bilateral figures obtained** |

CLIENT_ERROR here is a fetch-tool failure. It does not mean the API is down: Comtrade failed intermittently, then
succeeded on a repeat. A plain urllib call from GitHub Actions will very likely work. Test with a smoke run.

---

## 1. OpenAlex — DOCS-ONLY

URLs tried (all CLIENT_ERROR):
- `/works?filter=authorships.institutions.country_code:US,authorships.institutions.country_code:CN&group_by=publication_year` (with and without mailto)
- the lowercase `us`/`cn` + `publication_year:2024` + `per_page=1` variant
- the trivial `/works?filter=publication_year:2024&per_page=1`

From docs.openalex.org (filter-entity-lists and get-groups-of-entities pages):
- **Repeating a key with commas = AND.** The docs example `institutions.country_code:fr,institutions.country_code:gb` returns
  "works with an author from France and an author from the UK". `fr+gb` is equivalent. A pipe `fr|gb` = OR (max 100 values).
- **Filters are case-insensitive** (verbatim: "Filters are case-insensitive"). So `us`/`cn` are equivalent to `US`/`CN`.
- **mailto / api_key:** not mentioned on these pages. `mailto=` has historically been accepted (polite pool). This is unconfirmed here;
  sending it is harmless.
- Response shape:
  - `meta.count` (int: total matching works). `meta.db_response_time_ms`, `meta.page`, `meta.per_page`, `meta.groups_count`
    (number of groups on this page; null if none).
  - `group_by[]`: `{ "key": <raw value, string>, "key_display_name": <string>, "count": <int> }`
  - `results` is a list (empty when you use group_by).
  - At most 200 groups per response. Paged group results are sorted by key.
- A per-year total is `filter=...,publication_year:2024&per_page=1`, then read `meta.count`. NOT live-tested.
- Collector tip: `int(g["key"])` for the year, `g["count"]`.

## 2. Nobel Prize API v2.1 — DOCS-ONLY

Live `api.nobelprize.org/2.1/laureates?limit=…` and `/2.1/laureate/1` gave CLIENT_ERROR every time.
Schema source: `https://api.swaggerhub.com/apis/NobelMedia/NobelMasterData/2.1` (official OpenAPI spec).
- Top level: `laureates[]`, `meta`, `links`.
- Birth (persons): `laureates[].birth.place.{city, country, cityNow, countryNow, continent, locationString}`
  - `country` = translation `{en, se, no}`. This is the name at the time of birth.
  - `countryNow` = translationWithSameas `{en, se, no, sameAs: [url, ...]}`. This is the current country name.
  - **There is no ISO code field.** The only identifiers are the `sameAs` URLs (Wikipedia/Wikidata). Map `countryNow.en` → ISO yourself.
  - Organizations have no `birth`. The spec has `founded.place` (same location schema).
- Per prize: `laureates[].nobelPrizes[].affiliations[].{name, nameNow, nativeName, city, country, cityNow, countryNow, locationString}`.
  `countryNow.en` is the current country name.
  - (The prize year is `nobelPrizes[].awardYear` and the category is `nobelPrizes[].category.en`. These come from prior knowledge,
    not re-confirmed in this spec read.)
- Pagination: `meta.{offset, limit, count, ...filters}`, `links.{first, prev, self, next, last}`.
  `limit` has minimum 1 and **no documented maximum or default**. Loop on `links.next` until absent, or use `offset += limit` until
  `offset >= meta.count`. A large limit (e.g. 1000) is commonly used. Unverified.

## 3. Federal Register — VERIFIED

`documents.json?per_page=1&conditions[term]="entity list"&conditions[agencies][]=industry-and-security-bureau`
- Top-level keys: `count` (int), `description` (str), `total_pages` (int), `next_page_url` (str), `results` (array)
- **`count` = 355** (2026-10-12)
- `results[0]` keys: `title, type, abstract, document_number, html_url, pdf_url, public_inspection_pdf_url, publication_date, agencies, excerpts`
- Latest result: "Revisions to the Entity List" / "Removal From the Entity List", publication_date 2026-08-24

`documents/facets/yearly?...same conditions`
- A dict keyed by a **full date string `YYYY-01-01`** (not a bare year), covering 1994–2026. Each value is `{"count": int, "name": "YYYY"}`.
- verbatim:
  ```
  "2026-01-01":{"count":5,"name":"2026"}
  "2025-01-01":{"count":16,"name":"2025"}
  "2024-01-01":{"count":34,"name":"2024"}
  ```
- Collector: `{v["name"]: v["count"] for v in resp.values()}`

## 4. UN Comtrade public preview — VERIFIED (156)

`/public/v1/preview/C/A/HS?reporterCode=156&period=2023&partnerCode=643&cmdCode=TOTAL&flowCode=X`
- Top-level keys: `elapsedTime` ("1.05 secs"), `count` (1), `data` (array), `error` ("")
- `data[0]` (all fields): `typeCode:"C", freqCode:"A", refPeriodId:20230101, refYear:2023, refMonth:52, period:"2023",
  reporterCode:156, reporterISO:null, reporterDesc:null, flowCode:"X", flowDesc:null, partnerCode:643, partnerISO:null,
  partnerDesc:null, partner2Code:0, ..., classificationCode:"H6", cmdCode:"TOTAL", cmdDesc:null, customsCode:"C00", mosCode:"0",
  motCode:0, qty:0.0, netWgt:0.0, grossWgt:0.0, cifvalue:null, fobvalue:110935409106.0, primaryValue:110935409106.0,
  legacyEstimationFlag:4, isReported:false, isAggregate:true`
- **Value field: `data[i].primaryValue`** (USD, float). China→Russia exports 2023 = 110,935,409,106. Repeated twice with the same result.
- The preview returns **null `*Desc`/`*ISO` fields**, so map codes yourself (156 CHN, 643 RUS, 842 USA).
- `reporterCode=643` (period 2023, flowCode X, all partners): **`count: 0`, empty `data`.** Russia does not report, so use mirror flows.
- `reporterCode=842`: flowCode M with partner 156 → CLIENT_ERROR twice. flowCode X → the tool got "unreadable binary" data. **Inconclusive.**
  The US does report to Comtrade, so expect it to work. Possibly rate limiting: space the calls out (sleep 2–5 s), and retry on 429/5xx.
- The endpoint is flaky under rapid or parallel requests. Do requests sequentially with retries.

## 5. Wayback availability — VERIFIED

verbatim:
```json
{"url": "iter.org", "archived_snapshots": {"closest": {"status": "200", "available": true, "url": "http://web.archive.org/web/20261010220044/https://www.iter.org/", "timestamp": "20261010220044"}}}
```
Paths: `archived_snapshots.closest.{status (str), available (bool), url (str), timestamp (str YYYYMMDDhhmmss)}`.
Guard for `archived_snapshots == {}`.

## 6. OFAC SDN — FAILED (no live or docs confirmation)

Results:
- `https://www.treasury.gov/ofac/downloads/sdn.csv`: CLIENT_ERROR
- `https://www.treasury.gov/ofac/downloads/add.csv`: CLIENT_ERROR
- `https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.CSV`: CLIENT_ERROR (×2)
- `https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADD.CSV`: CLIENT_ERROR (×2)
- `https://www.treasury.gov/ofac/downloads/dat_spec.txt`: CLIENT_ERROR
- `ofac.treasury.gov/specially-designated-nationals-list-data-formats-data-schemas` → 302 to `https://sanctionslist.ofac.treas.gov/Home/SdnList`
  (a JS app). Its `/static/` page → CLIENT_ERROR.

Unverified prior knowledge (test in CI):
- Prefer the sanctionslistservice URLs. The treasury.gov/ofac/downloads paths are legacy and may redirect.
- SDN.CSV has **no header row**, 12 columns: `ent_num, SDN_Name, SDN_Type, Program, Title, Call_Sign, Vess_type, Tonnage, GRT, Vess_flag, Vess_owner, Remarks`.
  - Program is index 3. Multiple programs appear as `RUSSIA-EO14024] [IRAN` style; split on `] [`.
  - **No country column.** Some country info is in Remarks.
- ADD.CSV has no header, 6 columns: `ent_num, Add_num, Address, City/State/Province/Postal Code, Country, Add_remarks`. Country is index 4.
  Join to SDN on `ent_num`.
- The null marker is `-0-` (often padded with a trailing space). The file may end with a `\x1a` EOF line. Use `csv.reader`, strip fields,
  and skip rows with fewer than 2 columns.

## 7. CelesTrak SATCAT — csv FAILED (robots); schema DOCS-VERIFIED

`https://celestrak.org/pub/satcat.csv` returned `ROBOTS_DISALLOWED`. This is WebFetch honoring robots.txt, and it is not an
indication that urllib will fail. Set a descriptive User-Agent, and download at most once per day (CelesTrak rate-limits repeat downloads).

From `celestrak.org/satcat/satcat-format.php`, the CSV columns in order:
`OBJECT_NAME, OBJECT_ID, NORAD_CAT_ID, OBJECT_TYPE, OPS_STATUS_CODE, OWNER, LAUNCH_DATE, LAUNCH_SITE, DECAY_DATE, PERIOD, INCLINATION, APOGEE, PERIGEE, RCS, DATA_STATUS_CODE, ORBIT_CENTER, ORBIT_TYPE`
(the header row presence is not live-confirmed, but the named columns imply a header; use `csv.DictReader`).
- OBJECT_TYPE: `PAY`, `R/B`, `DEB`, `UNK`
- OPS_STATUS_CODE (`satcat/status.php`): `+` operational, `-` nonoperational, `P` partially operational, `B` backup/standby,
  `S` spare, `X` extended mission, `D` decayed, `?` unknown. **Active = `+ P B S X`.**
- OWNER codes (`satcat/sources.php`): US=`US`, China=`PRC`, Russia/USSR=`CIS` ("Commonwealth of Independent States (former USSR)";
  no separate Russia code), ESA=`ESA`, India=`IND`, Japan=`JPN`, UK=`UK`.

## 8. IMF PortWatch — VERIFIED

Found via the Hub search API `https://portwatch.imf.org/api/search/v1/collections/all/items?q=chokepoint`:
- Daily_Chokepoints_Data (item 3da2b9ca97684916b75c4013f95d18ab):
  `https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer`
- Chokepoints (static metadata): `.../PortWatch_chokepoints_database/FeatureServer`
- Disruptions: `.../portwatch_disruptions_database/FeatureServer`

Verified query:
`https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query?where=1%3D1&outFields=*&resultRecordCount=2&orderByFields=date%20DESC&f=json`
- Top-level: `objectIdFieldName, uniqueIdField, globalIdFieldName, fields, exceededTransferLimit (true), features[]`
- Fields: `date` (esriFieldTypeDateOnly), `year, month, day` (int), `portid, portname` (str), `n_container, n_dry_bulk,
  n_general_cargo, n_roro, n_tanker, n_cargo, n_total` (int), `capacity_container, capacity_dry_bulk, capacity_general_cargo,
  capacity_roro, capacity_tanker, capacity_cargo, capacity` (int), `ObjectId` (OID)
- `features[0].attributes`:
  `{date:"2026-09-06", year:2026, month:9, day:6, portid:"chokepoint1", portname:"Suez Canal", n_container:9, n_dry_bulk:2,
  n_general_cargo:1, n_roro:2, n_tanker:16, n_cargo:14, n_total:30, capacity_container:326827, ..., capacity:1081066, ObjectId:2407}`
- **`date` is a `"YYYY-MM-DD"` string** (DateOnly), not epoch ms. The latest data was 2026-09-06, about a 5-week lag.
- To filter one chokepoint, use `where=portid%3D%27chokepoint1%27`. Paginate with `resultOffset` while `exceededTransferLimit` is true.

## 9. World Bank — VERIFIED

`/v2/country/CHN;RUS;USA/indicator/NE.TRD.GNFS.ZS?format=json&date=2020:2024`
- A 2-element array. `[0]` = `{page:1, pages:1, per_page:50, total:15, sourceid:"2", lastupdated:"2026-10-08"}`
- `[1]` = 15 rows. Row: `{indicator:{id,value}, country:{id:"CN", value:"China"}, countryiso3code:"CHN", date:"2024", value:37.956…, unit:"", obs_status:"", decimal:0}`
- verbatim (truncated): `{"indicator":{"id":"NE.TRD.GNFS.ZS","value":"Trade (% of GDP)"},"country":{"id":"CN","value":"China"},`
- `value` can be null for years that are not yet available. `date` is a string. Add `per_page=1000`.

## 10. UN DESA International Migrant Stock 2024 — partial

Official page (VERIFIED): https://www.un.org/development/desa/pd/content/international-migrant-stock
2024 downloads:
- Destination and origin (bilateral):
  https://www.un.org/development/desa/pd/sites/www.un.org.development.desa.pd/files/undesa_pd_2024_ims_stock_by_sex_destination_and_origin.xlsx
- By destination: .../files/undesa_pd_2024_ims_stock_by_sex_and_destination.xlsx
- By origin: .../files/undesa_pd_2024_ims_stock_by_sex_and_origin.xlsx

The bilateral xlsx came back as `[binary data]`, so WebFetch cannot parse it. **None of the 12 requested pair figures were obtained.**
I did not substitute numbers from memory. Options:
(a) In the Action, download the xlsx, unzip it with `zipfile`, and parse `xl/sharedStrings.xml` + `xl/worksheets/sheet*.xml` with
    `xml.etree` (stdlib only). Table 1 holds destination rows × origin columns, by year.
(b) Extract the 12 values by hand once into a committed CSV. The data is updated only every few years.

## 11. OpenAlex field grouping + top papers — VERIFIED live 2026-12-19 (sandbox curl + collector run)

`GET https://api.openalex.org/works?filter=authorships.institutions.country_code:US,authorships.institutions.country_code:CN,publication_year:2023-2025&group_by=primary_topic.field.id&per-page=200`

```
"meta": {"count": 205527, "db_response_time_ms": 7, "page": 1, "per_page": 200, "groups_count": 26, ...}
"group_by": [{"key": "https://openalex.org/fields/27", "key_display_name": "Medicine", "count": 29418},
             {"key": "https://openalex.org/fields/22", "key_display_name": "Engineering", "count": 24484},
             {"key": "https://openalex.org/fields/17", "key_display_name": "Computer Science", "count": 24353}, ...]
```
- 26 groups returned, already sorted by count desc ("order": "most works first"). Keys are field URLs; use `key_display_name`.

`...&sort=cited_by_count:desc&per-page=2&select=id,doi,title,publication_year,cited_by_count,primary_topic,open_access,authorships`

- `select=` works with every field above (`results[0]` keys: `authorships, cited_by_count, doi, id, open_access, primary_topic, publication_year, title`).
- `authorships` for a 7-author paper was 5,839 bytes on its own; **dropped from the collector's select** (the pair key already names the two countries).
- Sample `results[0]` (authorships removed):
```
{"id": "https://openalex.org/W4321232185", "doi": "https://doi.org/10.1007/978-3-031-25066-8_9",
 "title": "Swin-Unet: Unet-Like Pure Transformer for Medical Image Segmentation", "publication_year": 2023, "cited_by_count": 8548,
 "primary_topic": {"id": "https://openalex.org/T10052", "display_name": "Medical Image Segmentation Techniques", "score": 0.9819,
   "subfield": {"id": "https://openalex.org/subfields/1707", "display_name": "Computer Vision and Pattern Recognition"},
   "field": {"id": "https://openalex.org/fields/17", "display_name": "Computer Science"},
   "domain": {"id": "https://openalex.org/domains/3", "display_name": "Physical Sciences"}},
 "open_access": {"is_oa": true, "oa_status": "green", "oa_url": "https://arxiv.org/pdf/2105.05537", "any_repository_has_fulltext": true}}
```
- `doi` can be null; fall back to `id` (an https URL) for the paper link. `primary_topic` can be null; guard it.
- Full collector run (21 pairs): exactly 70 calls, 34 s with 0.3 s pauses, payload 97 KB, validate() clean. `meta.cost_usd` 0.0001 per call is informational.

## 12. CelesTrak GP group lists (gp.php?GROUP=…&FORMAT=csv) — header VERIFIED live via urllib; WebFetch robots-blocked

- WebFetch: `robots_disallowed` for `celestrak.org/NORAD/elements/gp.php` (same as satcat.csv, section 7). urllib with our User-Agent works,
  but CelesTrak resets connections on quick repeat downloads (`[Errno 104] Connection reset by peer` on the 2nd–3rd hit within a minute).
  Keep one fetch per group per run and the 0.3 s pause; a failed group is skipped and counted in `purpose_groups_failed`.
- `GROUP=stations&FORMAT=csv` returned a CSV whose header starts
  `OBJECT_NAME,OBJECT_ID,EPOCH,MEAN_MOTION,ECCENTRICITY,INCLINATION,RA_OF_ASC_NODE,ARG_OF_PERICENTER,MEAN_ANOMALY,EPHEMERIS…`
  and whose first data row was (17 fields, OMM keyword order):
  `ISS (ZARYA),1998-067A,2026-12-18T13:05:57.703200,15.49916203,.0006943,51.6317,107.6396,142.0852,218.0627,0,U,25544,999,60033,.73773E-4,.3744E-4,0`
  `csv.DictReader` gave `{'OBJECT_NAME': 'ISS (ZARYA)', 'OBJECT_ID': '1998-067A', 'NORAD_CAT_ID': '25544'}`, so the full header is the
  standard OMM set `…,EPHEMERIS_TYPE,CLASSIFICATION_TYPE,NORAD_CAT_ID,ELEMENT_SET_NO,REV_AT_EPOCH,BSTAR,MEAN_MOTION_DOT,MEAN_MOTION_DDOT`.
- Docs (`NORAD/documentation/gp-data-formats.php`, fetched 2026-12-18): FORMAT is optional and defaults to CSV since 2026-05-09; {QUERY}
  values must be uppercase (`GROUP`, `CATNR`, `SPECIAL`…); CSV uses OMM keywords; catalog numbers went 6-digit on 2026-07-11 (CSV is unaffected).
- GROUP names on `NORAD/elements/` (2026-12-18): special-interest `last-30-days, stations, visual, active, analyst, *-debris`;
  weather/earth `weather, resource, sar, sarsat, dmc, tdrss, argos, planet, spire`; comms `geo, intelsat, ses, eutelsat, telesat, starlink,
  oneweb, qianfan, hulianwang, kuiper, iridium-NEXT, orbcomm, globalstar, amateur, satnogs, x-comm, other-comm`; nav `gnss, gps-ops, glo-ops,
  galileo, beidou, sbas`; science `science, geodetic, engineering, education`; misc `military, radar, cubesat`.
  The old `nnss` and `musson` navigation groups no longer appear. The collector fetches 35 of these (see `PURPOSE_GROUPS`).
- An unknown/empty GROUP is believed to return the plain text `No GP data found` (not live-confirmed: the connection was reset); the collector
  treats any response without a `NORAD_CAT_ID` header as a failed group, which covers that case either way.
