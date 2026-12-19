# UX friction checks

Rules learned from owner reviews. The weekly revise pass and every PR review run through this list. Each rule names the review that created it, so the reason is never lost.

| id | rule | from |
|---|---|---|
| U1 | Never show the same information twice on one screen. If a side panel shows the selection, a tap must not also open a pop-up. | owner screen recording, 2026-12-19 (Sources tap opened a card over the shape while "Selected source" showed the same text) |
| U2 | A pop-up never covers the thing the reader is looking at. Hover cards sit beside the canvas with a faint leader; on phones, details go to the panel. | owner, 2026-12-17 |
| U3 | When the result of a tap lands off-screen, show a small pointer to it ("↓ details below") that disappears once the panel is in view or after 6 s. | owner, 2026-12-19 |
| U4 | Tappable things look like buttons; non-tappable things look like text. | owner standing rule |
| U5 | No sideways scroll at 360 px. | owner standing rule |
| U6 | Every artifact update adds a collapsed "NEW as of" note at the foot. | owner standing rule |
| U7 | One deployment, one truth. Never keep a separate demo copy; the live site is the only version. Mutually exclusive views of the same data are merged into one panel with view tabs (Catalog → Sources · List). | owner, 2026-12-19 |
| U8 | Prefer a map to a list of buttons when the data has places. Lines show relationships; thickness shows count; tap a line to filter. | owner, 2026-12-19 (Across divides, Bridges) |
| U9 | Long detail goes into a story view (9:16 cards, one idea per card), never a wall of text on the panel. Panels keep ≤3 bullets + one "why" line + source chips. | owner, 2026-12-19 |
| U10 | Filters and sorting exist on every list: by evidence, who publishes, language, country, cadence. Design for people who don't know what they don't know: show the categories before the items. | owner, 2026-12-19 |
| U11 | Every text on the site is searchable as you type, with previews, from one floating search icon. Zero-result queries are logged locally and can be sent as a `search-gap` issue; synonyms grow in `data/curated/synonyms.json`. | owner, 2026-12-19 |
| U12 | Updates arrive in the background and never reset the reader's place: new numbers slide in from `data.json`; a code change shows a one-line "reload" pill and waits. | owner, 2026-12-19 |
| U13 | A live number is an info card: tap it for the list behind it (papers, categories), sortable, with a small map. | owner, 2026-12-19 (co-authored papers, satellites) |
| U14 | Swipe-to-switch-panel must never fire from a gesture that starts inside anything that scrolls or pans sideways (tables, chip rows, tab bars, maps, canvases, inputs). Guard by ancestor check, require the gesture to be clearly horizontal (|dx| ≥ 2.5·|dy|, ≥ 80 px, < 700 ms), and test it with a synthetic drag inside the table. | owner, 2026-12-19 (business-model board: table + tab row toggled tabs) |
| U15 | A tab/filter row must fit the viewport at 360 px without horizontal scrolling: icon-over-label tabs in a fixed grid, or wrap. A row that scrolls sideways is a swipe trap. | owner, 2026-12-19 |
| U16 | A comparison matrix must fit 360 px: abbreviate column headers on phones with a legend underneath, keep marks (✓ ◐ —) only, move annotations to a `.note` shown on wide screens, let the first column wrap. | owner, 2026-12-19 |

## How to check before merging
1. Phone (390 px) and desktop (1280 px) screenshots of every 3D view after a tap: no card over the canvas, panel updated.
1b. Phone (360 px): no element wider than the viewport; a synthetic horizontal drag inside each table, chip row and the tab bar leaves the active panel unchanged (U14–U16).
2. `python -m unittest discover -s pipeline/tests` passes (R1/R2 copy rules).
3. Record the change in `CHANGELOG.md` and tag the release.
