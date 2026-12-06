# 016 Auto turn

Artwork turned to match its box (§3 *Auto turn*, §6 *Effective turn*). Six raster artworks on A4 portrait, margin 10, gaps 4 × 4, centered (AW = 190, AH = 277); grid 100 × 40 (landscape) with rotation off and `autoTurn` absent (so on), `exact` 1 copy each. a5 has an override of the same size with `autoTurn: false` and `qty` 1.

**Effective turn** (box 100 × 40 is landscape):

- a1, 600 × 1200 px (portrait), turn 0: shapes differ → t = 90, `autoTurned`.
- a2, 1200 × 600 (landscape): shapes match → t = 0.
- a3, 600 × 1200, turn 180: its own turn counts → t = 180, not `autoTurned`.
- a4, 600 × 600 (square): never turns → t = 0.
- a5, 600 × 1200, override with `autoTurn: false` → t = 0.
- a6, 300 × 600 (portrait), `contain`: shapes differ → t = 90, `autoTurned`.

**Layout** (unchanged by the turn): shared artworks first in list order, then the override (§7.2): a1, a2, a3, a4, a6, a5. One 100 × 40 box per row (100 + 4 + 100 = 204 > 190): rows at y = 0, 44, 88, 132, 176, 220. Bounding box 100 × 260; centering adds (190 − 100)/2 = 45 and (277 − 260)/2 = 8.5, plus the margin 10: x = 55 and y = 18.5, 62.5, 106.5, 150.5, 194.5, 238.5.

**Dpi** (§6): the box is 100/25.4 = 3.937 in × 40/25.4 = 1.575 in; pixel sizes turned by t.

- a1, turned to 1200 × 600, `cover`: min(1200 × 25.4/100, 600 × 25.4/40) = min(304.8, 381) = 304.8 → no warning (unturned it would be 152.4, `low_dpi`).
- a2, 1200 × 600: 304.8 → no warning.
- a3, 600 × 1200 (180 doesn't swap): min(152.4, 762) = 152.4 < 200 → `low_dpi`.
- a4, 600 × 600: min(152.4, 381) = 152.4 → `low_dpi`.
- a5, 600 × 1200 unturned: 152.4 → `low_dpi`.
- a6, turned to 600 × 300, `contain`: max(600 × 25.4/100, 300 × 25.4/40) = max(152.4, 190.5) = 190.5 < 200 → `low_dpi` (unturned it would be max(76.2, 381) = 381).

Values worked out by hand from the rules above, not from an implementation.
