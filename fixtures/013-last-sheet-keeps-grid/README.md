# 013: a partly filled last sheet keeps the grid

Ten copies (`exact`, n = 10) of an 85 × 55 card, `rotate` false, on A4 (margin 10, gaps 4), centred. Same as 002 with n = 10.

- Two per row (2·85 + 4 = 174 ≤ 190); four rows fit (4·55 + 3·4 = 232 ≤ 277, a fifth row would need 291). So 8 per sheet: 8 on sheet 1, 2 on sheet 2.
- Sheet 1 block: 174 × 232. Centred: x0 = 10 + (190 − 174)/2 = 18, y0 = 10 + (277 − 232)/2 = 32.5. Rows at y = 32.5, 91.5, 150.5, 209.5; columns at x = 18, 107.
- Sheet 2 holds only 85 × 55 boxes, which sheet 1 has, and its block (174 × 55 from the top-left) fits inside sheet 1's, so it takes sheet 1's shift (§7.4): items at (18, 32.5) and (107, 32.5), where sheet 1's first row is. Centring sheet 2 on its own would have put them at y = 10 + (277 − 55)/2 = 121.
