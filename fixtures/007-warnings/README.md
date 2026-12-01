# 007: one of each warning

A4, margin 10 (printable 190 × 277), gaps 4, centring on, copies `auto`. Grid 85 × 55, rotate off, no bleed.

- `a1` (shared, raster 300 × 200 px, `cover`): box 85 × 55 mm = 3.346 × 2.165 in; dpi = min(300 / 3.346, 200 / 2.165) = min(89.6, 92.4) = 89.6 < 200: `low_dpi`. It is still laid out.
- `a2` (override 400 × 100, rotate on): neither 400 × 100 nor 100 × 400 fits 190 × 277: `larger_than_printable`, skipped. Its tiny pixel size gives no `low_dpi`, because it is skipped.
- `a3` (override 20 × 20 with bleed 10 `inside`): trim 0 × 0: `bleed_exceeds_size`, skipped.
- `a4` (shared): no entry in `artwork.json`: `load_failed`, skipped.
- Two artworks have no override (`a1`, `a4`), so `auto` means `exact` with n = 1: one copy of `a1`, centred at x = 10 + (190 − 85) / 2 = 62.5, y = 10 + (277 − 55) / 2 = 121.
