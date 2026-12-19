# Changelog

Versions are git tags, with the commit hash beside each version. Each entry lists what a reader would notice.

## Unreleased
- docs: `docs/business-model-board.html` — competitor / business-model board (Ground News, AllSides, Ad Fontes, NewsGuard, Tangle, Verity): go-to-market, documented deals + FTC 2025–26 risk, playbook (11 lessons, 4 gated stages, funding ladder, extension brief, open questions), Updates tab with per-tab change badges; built-in 8-part narrated podcast (`docs/board-audio/`, Piper en_US-lessac, MediaSession lock-screen controls, resume, auto-advance, follow-along text); Pain → value tab from ~250 reviews (clusters, anchors, Reuters figures, value map, 12-question survey) + part 9; served as a claude.ai artifact.
- loop: UX_CHECKS U14–U16 (swipe guard for scrollable regions, tab rows and matrices must fit 360 px) from owner feedback on the board.

## v1.4.0 · 2026-12-19
- World maps: Sources (where each publisher sits, coloured by evidence class), Across divides (lines between the two sides, thicker with more stories, tap to filter), Bridges (lines from where people came from to where they worked, beside the matrix).
- Sources panel merged with the old Catalog: Sky · Map · List views, filters by evidence class, who publishes, power covered and language, and a sort menu. 116 sources now carry category, HQ country and language.
- Across divides: concise cards (≤3 bullets, one "why" line, source chips) and a ▶ Story view per story; mirrored pairs merged (PRC – Taiwan 18).
- Live pulse: co-authored papers are tappable pair cards with fields, top-cited papers (sortable) and a map; satellites show what they are used for (communications, navigation, earth observation, science, military, stations) once the next data run lands.
- Site-wide search as you type from a floating 🔎 (press /): sources, channels, projects, people, Peace Lab, divide stories, words for peace. Zero-token: index built at build time; synonyms in `data/curated/synonyms.json`; zero-result queries can be sent as a `search-gap` issue.
- Background refresh: the page fetches `data.json` every 20 minutes and when you return to the tab; new numbers slide in without losing your panel, scroll or selection. A code change shows a one-line reload pill.
- Prep for one deployment on Cloudflare Pages (`site/_headers`, canonical URL); the demo-cloudflare copy is removed.

## v1.3.0 · 2026-12-19 · commit bbded47
- Tapping a star (Sources), a point (Peace Lab) or a node (Powers web) no longer opens a pop-up over the shape. The side panel updates; on phones a small "↓ details below" pill points to it when it is off-screen. (UX_CHECKS U1–U3)
- Powers web: the selected project or person shows at the top of its side panel, with a clear button.
- Trade table credits "Source: UN Comtrade" with the record count; `docs/DATA_LICENSES.md` records the self-assessment.

## v1.2.0 · 2026-12-17 · commit 27c3269
- Sections are swipeable panels with sticky tabs; ← → keys and `#hash` links work.
- Every lead cut under 200 characters, with a glyph how-to strip (tests enforce it).
- Review loop: 👍/👎 on every panel → GitHub issue → daily digest → weekly revise pass (`loop/`).
- Peace Lab auto-rotate slowed; hover cards sit beside the canvas with a leader line.

## v1.1.0 · 2026-12-16
- Share preview image for links; launch board.

## v1.0.0 · 2026-10-14
- Seven-power channels and sources, Peace Lab v2 dome, bridges across divides, live data pipeline.
