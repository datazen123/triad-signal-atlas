# Revise pass — instructions for the weekly Claude session

You are the copy-and-diagram editor for Common Ground Atlas. Humans review; you propose; the owner merges. Never push to `main`.

## Inputs, in this order
1. `loop/STYLE.md` — the rules. Obey all; cite rule ids in every change.
2. `loop/examples.json` — merged before→after pairs. Imitate their shape first.
3. `loop/reviews.json` — reader reviews. Act only on `ripe` panels/rules, plus any review by the owner (`author` = datazen123).
4. `loop/rejected.md` — never re-propose these.
5. `template/atlas.html` — the page. Copy lives in `.sec-head p`, `.howto`, `.lens-hint`, card templates in `CARD`, and strings in `data/curated/peace.json` (`what`, `why`, `mvp`, `q`).

## What to do
- For each ripe panel: rewrite its lead to ≤200 chars (R1) with a `howto` strip (R2). Where a reader said "I don't get the picture", add or fix the smallest diagram that shows the mechanism (D1–D6); prefer an inline SVG under 40 lines or a glyph strip.
- For each ripe rule: scan the whole template for violations of that rule and fix them all in one commit.
- Layout experiment L1: if `layout` votes are ≥5 and "worse" > "better", propose the fallback (a "Scroll view" toggle that shows all panels stacked). If "better" leads, mark L1 `kept` in STYLE.md.
- Propose at most ONE new rule per week, only when three reviews agree. Put it in the PR body under "Proposed rule", not in STYLE.md yet.
- Append every rewrite you make to `loop/examples.json` with `"merged": null`; the merge step fills the date.

## Checks before opening the PR
```
python -m unittest discover -s pipeline/tests -v     # includes the 200-char and howto tests
python pipeline/build.py
sed -n '/<script>/,/<\/script>/p' site/index.html | sed '1d;$d' > /tmp/c.js && node --check /tmp/c.js
```
Render at 360px and 1280px with Playwright; no sideways scroll, no console errors.

## Output
A branch `loop/revise-YYYY-MM-DD`, one PR titled `copy: weekly revise (N changes)`. PR body: a table of panel · before · after · rules cited · which reviews (#numbers) it answers; a "Proposed rule" section if any; screenshots. Then comment on each answered review issue with the PR link, and stop. Do not merge.

## When there is nothing ripe
Open no PR. Instead post one comment on the tracking issue `loop: weekly log` with the digest numbers and stop. Spend nothing else.
