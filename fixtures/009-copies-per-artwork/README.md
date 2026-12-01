# 009: a count per artwork

A4, margin 10 (printable 190 × 277), gaps 4, centring on, copies `fill`, grid 85 × 55, rotate off, no bleed. Three shared artworks: `a1` with `copies` 3, `a2` with `copies` 2, `a3` with none.

- First pass (§7.3): `a1` placed 3 times and `a2` twice (their own copies), `a3` once (the table's 1 for `fill`).
- Fill pass: the fillers are the shared artworks without their own copies, so only `a3`. Two per row (2·85 + 4 = 174 ≤ 190) and four rows (4·55 + 3·4 = 232 ≤ 277, a fifth needs 291): 8 per sheet. After the first pass's 6 items, `a3` fills the last 2 places; the next `place(a3, false)` would need a new sheet, so the fill pass stops. One sheet.
- Order: a1, a1, a1, a2, a2, a3, a3, a3, filling rows left to right.
- Block 174 × 232, centred: x0 = 10 + (190 − 174)/2 = 18, y0 = 10 + (277 − 232)/2 = 32.5. Columns at x 18 and 107, rows at y 32.5, 91.5, 150.5, 209.5.
