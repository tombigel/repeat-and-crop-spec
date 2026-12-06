# 003: bleed inside the size, edge to edge

A7 artwork (74 × 105) with 3 mm bleed `inside`, A4 with margin 0 and gaps 0, filling the sheet.

`autoTurn` is `false`, so the landscape image is not turned to match the portrait box (§6 *Effective turn*).

- Artwork box 74 × 105; trim 68 × 99.
- Unrotated count: ⌊210/74⌋ · ⌊297/105⌋ = 2 · 2 = 4. Rotated (105 × 74): ⌊210/105⌋ · ⌊297/74⌋ = 2 · 4 = 8, so rotated.
- Block 210 × 296; centred: y0 = (297 − 296)/2 = 0.5.
- Artwork boxes at x 0, 105 and y 0.5, 74.5, 148.5, 222.5. Trim = box + 3: x 3, 108; y 3.5, 77.5, 151.5, 225.5; trim size on the sheet 99 × 68.
- Effective dpi (§6, `cover`): the artwork box is 74 × 105 mm = 2.913 × 4.134 in and the image 1004 × 650 px, so min(1004 / 2.913, 650 / 4.134) = min(344.6, 157.2) = 157.2 < 200: `low_dpi`. The landscape image has to grow until its 650 px cover the box's height.
