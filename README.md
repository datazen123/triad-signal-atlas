# Common Ground Atlas

> **Mission.** Common Ground Atlas is a free, open evidence board on how seven powers cooperate and compete, built from primary sources, labelled for sourcing balance, refreshed daily without AI, and released under CC BY.
>
> Not affiliated with Search for Common Ground or the Common Ground Committee. Positioning and name-risk notes: `docs/positioning-2026-12.md`.

An evidence board for how the world's leaders and powers actually relate, and a lab for building peace between them. It started with the United States, China and Russia, now adds the EU, India, Japan and the UK, and is growing toward every power and, later, every people (see `BACKLOG.md`). The board brings together:

- **116 primary sources** in a rotatable 3D constellation, ranked on an evidence ladder from physical sensors down to state media.
- **76 diplomatic and security channels**, each with its status, primary-source links, a sourcing-balance label (both sides, one side or third parties) and an as-of age badge.
- **55 joint projects**, such as ISS, ITER, smallpox eradication, Megatons to Megawatts and the Rosetta Disk. They sit in a 3D "powers web" with a year slider.
- **80 documented bridge-builders**: scientists, envoys, doctors, artists and religious figures who carried trust across borders. They feed a Bridge Index matrix.
- **49 bridge stories across divides**: documented moments when people on opposite sides helped each other. Stories that a primary or scholarly source does not yet confirm are labelled "unverified".
- **Live data** that refreshes itself: research co-authorship, mirror trade statistics, Entity List actions, satellites in orbit, chokepoint shipping, Nobel laureates who crossed borders, and migrant stock between powers.

The page is one self-contained HTML file: `site/index.html`.

The counts above are checked against `data/curated/` by `pipeline/tests/test_publication_standards.py`, so the self-test fails if they drift; update them when the data changes. The page itself always counts from the data at build time.

The display name is defined once, as `ATLAS_NAME` in `pipeline/common.py`; the build writes it into the page wherever the template says `__ATLAS_NAME__`. The repository and the Pages URL keep their original `triad-signal-atlas` names, so existing links keep working.

## How it updates without anyone spending tokens

A GitHub Actions workflow (`.github/workflows/update.yml`) runs daily at 06:17 UTC. No AI model is involved.

1. **Self-test.** It first runs offline unit tests (`pipeline/tests/`). A failure here means our own code broke, not an upstream API.
2. **Collect.** `pipeline/doctor.py` runs each collector that is due:

   | Collector | Source | Runs every |
   |---|---|---|
   | `openalex` | OpenAlex API: co-authored papers per pair of powers per year | 7 days |
   | `nobel` | Nobel Foundation API: laureates born in one power who did the prize work in another | 30 days |
   | `fedreg` | Federal Register API: Commerce Department Entity List documents naming China or Russia | 3 days |
   | `comtrade` | UN Comtrade public API: US/China/Russia trade, reported by both sides | **paused** (licensing, see below) |
   | `portwatch` | IMF PortWatch ArcGIS service: weekly chokepoint transits | 7 days |
   | `satcat` | CelesTrak SATCAT: active satellites and launches by owner | 7 days |
   | `migrants` | UN DESA International Migrant Stock workbook | 30 days |
   | `links` | Every evidence URL in the curated data | 7 days |

3. **Build.** `pipeline/build.py` embeds curated data, live data and health into `template/atlas.html` and writes `site/index.html`.
4. **Publish.** The refreshed data is committed and the site is deployed to GitHub Pages.
5. **Alert.** `pipeline/notify.py` alerts you only when something stays broken.

### Self-diagnosis and self-repair

Each layer below is ordinary code with no AI and no tokens:

| Problem | What the pipeline does by itself |
|---|---|
| Timeouts, rate limits, 5xx errors | Retries with exponential backoff and jitter, and honours `Retry-After`. |
| An API changes its URL or filter syntax | Tries the alternative spellings each collector lists (`try_variants`). |
| An API returns nonsense (empty, a sudden 35% jump in history) | Validation rejects it and quarantines it in `data/live/quarantine/`. The page keeps the last good data. |
| A source stays down | A circuit breaker drops it to weekly attempts. The page shows the data's age and marks it stale. |
| An evidence link dies (404 twice in a row) | Swaps in the closest Internet Archive snapshot, labelled "archived copy". It reverts automatically if the original returns. |
| A government site blocks bots (403) | Marked "unverifiable", not dead, so working links aren't replaced. |
| A site times out or drops foreign traffic | Marked "unreachable", not dead; only real 404/410 answers trigger an archived copy. |
| A third-party package breaks | Can't happen: the pipeline uses only the Python standard library. |
| One collector crashes | It is isolated. The others still run and the site still builds. |

### How you get told

- **GitHub issue.** After 2 consecutive failures, or when data goes stale, the bot opens an issue labelled `pipeline-health` that @mentions you, so GitHub emails you. It comments only when the set of problems changes, and closes the issue itself after the next clean run.
- **GitHub's own email.** Workflow failures also trigger GitHub's built-in notification. Check that Settings → Notifications → Actions is on.
- **Direct email (optional).** Add these repository secrets and every alert also goes straight to your inbox over SMTP: `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`, `ALERT_TO`. For Gmail, use `smtp.gmail.com`, port `465` and an app password.

## One-time setup

1. Push this folder to `github.com/<you>/triad-signal-atlas`.
2. **Settings → Pages → Source: GitHub Actions.** The workflow also tries to enable this itself.
3. **Settings → Actions → General → Workflow permissions: Read and write.**
4. Optional: add the SMTP secrets above, and `CONTACT_EMAIL` to join OpenAlex's faster "polite pool".
5. **Actions → Update atlas → Run workflow**, with "force" ticked, for the first full collection.

## Run locally

```bash
python -m unittest discover -s pipeline/tests -v   # offline tests
python pipeline/doctor.py --force                  # collect everything now
python pipeline/doctor.py --only openalex          # one collector
python pipeline/build.py                           # writes site/index.html
```

## Editing the evidence

The curated data lives in `data/curated/`:

| File | Contents |
|---|---|
| `sources.json` | The 116 sources: evidence class, coverage, what to watch, bias. |
| `channels.json` | Bilateral and trilateral channels, with status, `asof` (an ISO date: `YYYY`, `YYYY-MM` or `YYYY-MM-DD`), an optional `asof_note`, and primary links. Entries with empty `links` show as "unconfirmed". |
| `projects.json` | Joint projects: years, member powers, measured outcome, source, confidence. |
| `people.json` | Bridge-builders: origin, where they worked, field, the specific contribution, source, caveat. |
| `bridges.json` | Bridge stories across divides: pair, sources, and `conf` (`ok`, `check` or `unconfirmed`). |

Every entry needs a source URL; the tests enforce this. Pushing a change rebuilds the site.

### Editorial standards

The page's **Methods** section states these rules for readers:

- **Attribution.** Readouts are attributed to the government that issued them ("China's foreign ministry said..."). Where two governments describe the same meeting, both are linked when both can be fetched.
- **Sourcing balance.** `build.py` labels each channel by the web domain of its links (`SIDE_DOMAINS`): both sides, one side only, third parties only, or, for multilateral bodies, whether an intergovernmental source is linked. Adding the other side's readout is the most useful correction.
- **As of.** `asof` is the date of the latest fact the sources confirm, or the day a status page was re-checked. Never move it forward without fetching a source that supports it. Badges turn amber after 12 months.
- **No recognition claims.** Pairings describe people and projects, not recognition or sovereignty claims. Bridge stories for pairs in `SENSITIVE_PAIRS` show this note on the card.
- **Featured content.** Only `ok` bridge stories appear in the Peace Lab dome, and no pair may take more than 25% of the bridge slot (`capGroups`).
- **Corrections** go through GitHub issues on this repository (linked from the page footer); the fix lands in `data/curated/` and the commit history is the record.

## Mobile check

`tools/mobile_check.cjs` loads the built page in Playwright at 390x844 and 360x800, in light and dark colour schemes, and fails on horizontal overflow, console errors, or tap targets under 24px (inline links in running text and the SVG ring edges are exempt; the ring's dyad tabs are the equivalent control). It also counts targets under 44px for information.

```bash
node tools/mobile_check.cjs site/index.html [--shots <dir>]
```

Result on 2026-12-16 (Chromium via Playwright, Google Fonts stubbed): all four runs passed. No horizontal overflow, no console errors, 0 of 699 tap targets under 24px; 563 (390px) and 555 (360px) are under 44px in at least one dimension, mostly links in source lists. The page has one dark design, so the light run checks that nothing breaks when the system prefers light; a light theme is still on the backlog.

## Licences and credits

- **Code** (`pipeline/`, `template/`, `tools/`, `demo-cloudflare/`, workflows): MIT, see `LICENSE`.
- **Curated data** written for this project (`data/curated/`): CC BY 4.0, see `LICENSE-DATA`. Linked pages and quotations belong to their publishers.
- **Third-party data** in `data/live/` stays under its owners' terms; `pipeline/API_NOTES.md` has a per-source attribution table. UN Comtrade's terms require written permission to redistribute its data, so the Comtrade collector is paused (`collectors.PAUSED`), the page shows no Comtrade figures, and `data/live/comtrade.json` is no longer committed while we ask the UN Statistics Division for permission. Earlier commits still contain past copies of that file.
- **`site/og.png`** (social preview) was generated by the project: a render of the atlas page itself with a title overlay, no third-party imagery. It is covered by CC BY 4.0 with the curated data.

## Demo build (Cloudflare)

`demo-cloudflare/build.py` turns the repository's own `site/index.html` into a demo copy with a banner, `noindex` and security headers. The workflow `.github/workflows/demo.yml` builds it on every push to `main` and uploads it as the `demo-site` artifact; nothing is deployed. To publish it by hand:

```bash
python demo-cloudflare/build.py dist-demo --banner "Demo · under construction." --banner-link https://idea-trail.pages.dev
npx wrangler pages deploy dist-demo --project-name <your-project>
```

## Adding a collector

Write a module in `pipeline/collectors/` with these attributes:

- `NAME`, `TITLE`, `EVERY_DAYS`, `SOURCE_URL`
- `collect(prev) -> dict`
- `validate(payload, prev) -> list[str]`

Add the module to `collectors/__init__.py` and add a fixture in the tests. `pipeline/API_NOTES.md` records what was verified about each upstream API.
