# 005: fill round robin with an override that runs out of room

A shared 85 × 55 card (`a1`, rotate off) and a 100 × 100 override (`a2`, `fixed`, `qty` 0, rotate off) on A4, margin 10, gaps 4, centring off. One shared artwork, so `auto` means `fill`. Positions below are artwork boxes relative to the printable area (190 × 277); the output adds the margin (10).

- First pass: `a1` at (0, 0), then `a2` (qty 0 counts as 1) at (89, 0) since 89 + 100 = 189 ≤ 190. Now x = 193, row height 100.
- Fill pass, fillers [a1, a2]:
  - `a1`: 193 + 85 > 190, new row at y = 104; placed at (0, 104).
  - `a2`: 89 + 100 ≤ 190; placed at (89, 104). Row height 100.
  - `a1`: new row at y = 208; placed at (0, 208). Row height 55.
  - `a2`: fits across (189 ≤ 190) but 208 + 100 = 308 > 277: false, so `a2` leaves the fillers.
  - `a1`: 89 + 85 = 174 ≤ 190; placed at (89, 208).
  - `a1`: 178 + 85 > 190, the row break gives y = 267, 267 + 55 > 277: false, `a1` leaves the fillers. Done.
- Output (+10): a1 (10, 10), a2 (99, 10), a1 (10, 114), a2 (99, 114), a1 (10, 218), a1 (99, 218).
