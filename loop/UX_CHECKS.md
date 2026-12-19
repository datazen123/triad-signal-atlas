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

## How to check before merging
1. Phone (390 px) and desktop (1280 px) screenshots of every 3D view after a tap: no card over the canvas, panel updated.
2. `python -m unittest discover -s pipeline/tests` passes (R1/R2 copy rules).
3. Record the change in `CHANGELOG.md` and tag the release.
