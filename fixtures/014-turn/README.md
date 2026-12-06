# 014 Turn

Four raster artworks with their own `turn` (§4) on A4 portrait, margin 10, gaps 4 × 4, centered (AW = 190, AH = 277); grid 100 × 50 with rotation off, `exact` 1 copy each. `turn` doesn't change the layout, only the natural size that effective dpi (§6) uses.

`autoTurn` is `false`, so a1 (turn 0) is not turned to match the box: only the artworks' own `turn` counts here. Fixture 016 covers the automatic turn.

**Layout**: one 100 × 50 box per row (a second one would need 100 + 4 + 100 = 204 > 190): rows at y = 0, 54, 108, 162. Bounding box 100 × 212; centering adds (190 − 100)/2 = 45 and (277 − 212)/2 = 32.5, plus the margin 10: x = 55 and y = 42.5, 96.5, 150.5, 204.5.

**Dpi**: the box is 100/25.4 = 3.937 in × 50/25.4 = 1.969 in.

- a1, 600 × 1200 px, turn 0, `cover`: min(600/3.937, 1200/1.969) = min(152.4, 609.6) = 152.4 < 200 → `low_dpi`.
- a2, the same pixels, turn 90: turned to 1200 × 600, min(304.8, 304.8) = 304.8 → no warning.
- a3, the same pixels, turn 180: not swapped, 152.4 → `low_dpi`.
- a4, 300 × 600 px, turn 270, `contain`: turned to 600 × 300, max(600/3.937, 300/1.969) = max(152.4, 152.4) = 152.4 → `low_dpi` (unturned it would be max(76.2, 304.8) = 304.8, no warning).

Values worked out by hand from the rules above, not from an implementation.
