# 010: `auto` with an artwork that has its own count

Same sheet and grid as 009 (A4, margin 10, gaps 4, centring on, 85 × 55, rotate off, 8 per sheet), copies `auto`. Two shared artworks: `a1` with `copies` 5, `a3` with none.

- `sharedCount` leaves out artworks with their own copies, so it is 1 (`a3`) and `auto` means `fill` (§7.3).
- First pass: `a1` 5 times, `a3` once. Fill pass: the only filler is `a3`, which takes the last 2 places on the sheet.
- Order: a1 × 5, then a3 × 3, rows left to right; positions as in 009: columns 18 and 107, rows 32.5, 91.5, 150.5, 209.5.
