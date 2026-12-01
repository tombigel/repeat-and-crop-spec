# 008: SVG warnings and effective dpi

A4, margin 10 (printable 190 × 277), gaps 4, centring on, `exact` with n = 1, grid 85 × 55 (3.3465 × 2.1654 in), rotate off, no bleed. Four shared artworks, one copy each.

- `s1` (SVG, natural 85 × 55 mm, `imageDpi` 300, `warnings` `svg_text`, `cover`): k = max(85/85, 55/55) = 1, dpi = 300 / 1 = 300 ≥ 200. Gets `svg_text` only.
- `s2` (SVG, natural 42.5 × 20 mm, `imageDpi` 300, `warnings` `svg_content_removed`, `cover`): k = max(85/42.5, 55/20) = max(2, 2.75) = 2.75, dpi = 300 / 2.75 = 109.1 < 200: `low_dpi`, plus `svg_content_removed`.
- `r1` (raster 1000 × 300 px, `cover`): min(1000/3.3465, 300/2.1654) = min(298.8, 138.5) = 138.5 < 200: `low_dpi`. Cover scales the image until its height fills the box, so the height decides.
- `r2` (the same pixels, `contain`): max(298.8, 138.5) = 298.8: no warning. Contain scales the image until its width fits, so the width decides.
- Placement: two per row (2·85 + 4 = 174 ≤ 190), two rows: block 174 × 114. Centred: x0 = 10 + (190 − 174)/2 = 18, y0 = 10 + (277 − 114)/2 = 91.5. Items at (18, 91.5), (107, 91.5), (18, 150.5), (107, 150.5).
