# Copy & diagram style — the living rulebook

This file is what the revise pass reads before it touches any copy. It grows: every rule below came from a review or a measured outcome. Rules are numbered so reviews can cite them.

## Hard limits (tests enforce)
- R1. No paragraph over 200 characters on the page (`<p>` and lead strings). Split or cut.
- R2. Every interaction a panel offers appears in a `howto` glyph strip: `glyph verb object`, 2–4 words each, 3–6 items.
- R3. One idea per line. If a sentence has "and ... and", it is two lines.
- R4. Say what the reader can do, not what the system is. "Tap a cell" beats "The matrix is interactive".

## Voice (from world-class app copy)
- R5. Verb first, object second, reason never. ("Drag to turn", not "You can drag the shape to rotate it.")
- R6. Numbers are concrete: "75 ways", not "many approaches".
- R7. No hedges in UI copy ("might", "basically", "simply").
- R8. Name things by what people recognise: "share image", not "og:image".
- R9. Plain words a non-technical reader of any generation gets. Spell out any term of art once.

## Diagrams (little, understandable)
- D1. A diagram earns its place only if it shows a mechanism (flow, ranking, position). Decoration is cut.
- D2. One diagram, one claim. Title says the claim ("Thicker line = more channels").
- D3. Labels inside the picture; no legend when 4 or fewer categories can be labelled directly.
- D4. Glyph strips are the smallest diagram: a row of `symbol + 2-word label`.
- D5. Colour never carries meaning alone: pair it with shape, position or a label.
- D6. Mobile first: it must read at 360px without zoom.

## Layout experiments (log; the loop decides)
| id | change | started | measure | status |
|---|---|---|---|---|
| L1 | Long vertical scroll → swipeable panels with sticky tabs | 2026-12-17 | reviews tagged `layout`, panel-switch counts (local) | running |

## How a rule gets added
1. Three reviews point at the same problem (same panel or same rule), or one review from the owner says "always".
2. The revise pass proposes the rule in the PR description, with the before/after.
3. The owner merges → the rule is live. Rejected rules go to `loop/rejected.md` with the reason, so they are not proposed again.

## Examples bank
See `loop/examples.json`: before → after pairs that were merged. The revise pass imitates these before inventing new phrasing.
