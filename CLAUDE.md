# Common Ground Atlas: context for Claude Code

## What this is
Common Ground Atlas (formerly Triad Signal Atlas) is an evidence board on how the world's leaders and powers relate, plus a Peace Lab. It started with the US–China–Russia triad; the second view adds the EU, India, Japan and the UK. `BACKLOG.md` plans a version for all peoples, not just states.

The display name lives in one place: `ATLAS_NAME` in `pipeline/common.py`. `build.py` replaces every `__ATLAS_NAME__` in the template with it, and `notify.py` uses it in alerts. The repo, the Pages URL, the user agent and the localStorage keys keep their old `triad`/`peacelab` names on purpose, so links and saved journals keep working. Everything is one self-contained HTML page (`site/index.html`) built from `template/atlas.html` plus JSON data. A zero-token pipeline (GitHub Actions + standard-library Python) keeps it updated. The owner is Data (Alex Kim), GitHub `datazen123`.

The page is also published as a claude.ai artifact, which is a static snapshot: https://claude.ai/artifact/3gN2WL2M1QJLGAS7r1Wqr9
The auto-updating version is live at https://datazen123.github.io/triad-signal-atlas/

## Owner's standing preferences
- Use primary, official sources: governments, intergovernmental bodies, universities, academies, peer-reviewed journals, the project's own site. Avoid SEO blogs, AI content farms and "power blogger" sites.
- Use Chinese-language web search queries; report and respond in English.
- Every curated entry needs a source URL (the tests enforce this). Never invent URLs. If a fact can't be confirmed, mark it (`confidence: "medium"`, or empty `links` for channels, which the page shows as "unconfirmed").
- The pipeline must stay zero-token: no AI calls at runtime, standard library only.

## Layout
- `data/curated/`: hand-checked evidence, 116 sources, 76 channels, 55 projects and 80 people.
  - `sources.json`: evidence class A–F, `cov` = countries covered, `topics`.
  - `channels.json`: a dict keyed by id, holding dyad, status, desc, links, asof (ISO: `YYYY`, `YYYY-MM` or `YYYY-MM-DD`; the date of the latest confirmed fact or re-check), optional asof_note, and note. `build.py` adds a computed `balance` (sourcing balance by link domain, `SIDE_DOMAINS`).
  - `projects.json`: start, end, members (US/CN/RU/EU/IN/JP/UK), achieved, url, confidence.
  - `people.json`: from, to, type (resident or envoy), cat, years, did, url, caveat, confidence.
  - `peace.json`: the Peace Lab. Approach nodes (domain, scale, phase, horizon, tags, what/why/mvp/q, play.engine, src, url, conf `ok` or `check`), the 16-card deck, the creation loop, practices by cadence, words for peace and shared problems. Nodes marked `check` show a "check source" flag until verified.
  - `bridges.json` (optional): "Bridges across divides" stories. `build.py` (`load_bridges`) keeps only well-formed stories (id, pair of two, title, what, at least one http(s) source; unknown conf becomes `unconfirmed`), injects an empty set when the file is missing, and the page then hides the view. `ATLAS_BRIDGES=<path>` previews another file, e.g. `pipeline/tests/fixtures/bridges_sample.json` (fictional, tests only).
- Peace Lab v2 on the page:
  - The dome: prompts drift on the inner wall of a sky-sphere around the shape (questions in Contemplate, approach names elsewhere, bridge titles in a ~1-in-7 slot). Tap one to start Contemplate, open the play card, or open the bridge card. Capped at 5/4/3/2 by canvas width.
  - `schedPick` (between `/*SCHED:BEGIN*/` and `/*SCHED:END*/` in the template) is the fairness scheduler: never-shown and never-opened boosts, a 20-minute cool-down, domain balance. Tests run it under node. Per-viewer history: localStorage `peacelab.seen.v1` (`a:`/`q:`/`b:` ids, shown/opened counts).
- `data/live/`: collector outputs (last-known-good). Suspect results go to `quarantine/`.
- `data/health.json`: per-collector status, failure streaks, alerts.
- `pipeline/`:
  - `common.py`: http with backoff, `try_variants`.
  - `doctor.py`: runs due collectors, validation, circuit breaker, alerts.
  - `build.py`: injects data into the template.
  - `notify.py`: GitHub issue labelled `pipeline-health` with an @mention, plus optional SMTP email. Auto-closes on recovery.
  - `collectors/`: openalex, nobel, fedreg, comtrade, portwatch, satcat, migrants, links.
  - `tests/`: offline fixtures plus self-healing tests (`python -m unittest discover -s pipeline/tests -v`).
  - `API_NOTES.md`: what was verified about each upstream API.
- `.github/workflows/update.yml`: daily cron (06:17 UTC). It runs the tests, then doctor, build, commit, Pages deploy and notify.

## Current state (as of 2026-12-16)
- Live on Pages: https://datazen123.github.io/triad-signal-atlas/ (deployed by the workflow).
- Merged: Peace Lab (#2), bridges (#3), Peace Lab v2 dome + rename (#5), seven-power channels/sources (#6, includes #1 and #4), and the primary-source acquisition plan (BACKLOG).
- Curated data: 116 sources, 76 channels, 55 projects and 80 people; 49 bridge stories (35 ok, 13 check, 1 unconfirmed); 75 Peace Lab nodes. `pipeline/tests/test_publication_standards.py` fails if these doc counts drift.
- Sourcing balance: 16 of 66 bilateral channels cite both governments, 50 cite one side only; 10 multilateral. Adding the other side's readout is the main open task (TODO list in BACKLOG.md).
- Publication standards (2026-12-16): Methods section (evidence ladder, sourcing balance, "as of", no recognition claims, corrections), as-of age badges, the no-recognition note on sensitive bridge pairs, unverified stories kept out of the dome, a 25% pair cap in the dome, LICENSE (MIT) and LICENSE-DATA (CC BY 4.0 for curated data), credits footer, mobile fixes checked by `tools/mobile_check.cjs`.
- Workflows on Node 24 actions (checkout v6, setup-python v6, configure-pages v6, upload-pages-artifact v5, deploy-pages v5). `demo.yml` builds the Cloudflare demo as an artifact only.
- The artifact declares `downloads` and `sample` ("Deepen with Claude" appears when the viewer grants it).

## Next steps
1. (done 2026-10-14) All Peace Lab nodes verified.
2. Integration with Record Field, Agora, News Engine and Left Behind Ledger: see the owner's launch answers before starting.
3. Optional: SMTP and `CONTACT_EMAIL` secrets; a light theme.
4. Add the other government's readout to one-sided channels (BACKLOG.md, "Sourcing balance TODO").

## Conventions
- After editing the template or data, run `python pipeline/build.py`, then syntax-check the embedded script before committing:

  ```
  sed -n '/<script>/,/<\/script>/p' site/index.html | sed '1d;$d' > /tmp/c.js && node --check /tmp/c.js
  ```

- Run `node tools/mobile_check.cjs site/index.html` after layout changes (390px and 360px, light and dark).
- Write attributively and neutrally ("China's foreign ministry said..."), with absolute dates.
- Commit messages end with the co-author lines used in the git history.
