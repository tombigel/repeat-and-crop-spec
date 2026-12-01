# 012 Page groups

Three page groups (§7.6) on A4 portrait, margin 10, gaps 4 × 4, centred (AW = 190, AH = 277). The project-level `copies: 7` on a1 and the 30 × 30 override on a2 are ignored, because page groups replace them.

**Group 0 "Cards"**: 85 × 55, `exact` 2, all artwork. Placement: a1 at (0, 0) and (89, 0); a2 does not fit next (178 + 85 > 190), so (0, 59) and (89, 59). Bounding box 174 × 114; centring adds (190 − 174)/2 = 8 and (277 − 114)/2 = 81.5, plus the margin 10: (18, 91.5), (107, 91.5), (18, 150.5), (107, 150.5). Sheet `group` 0.

**Group 1 "Stickers"**: 50 × 50, `fill`, artwork a2 only. Across: 3 fit (3·50 + 2·4 = 158 ≤ 190, 4 would need 212); down: 5 (5·50 + 4·4 = 266 ≤ 277). The first pass places 1, the fill pass the other 14 on the same sheet. Bounding box 158 × 266; offsets (190 − 158)/2 + 10 = 26 and (277 − 266)/2 + 10 = 15.5; columns at x = 26, 80, 134 and rows at y = 15.5, 69.5, 123.5, 177.5, 231.5. Sheet `group` 1.

**Group 2 "Unused"**: `exact` 0 copies of a1 places nothing, so it adds no sheet.

Values worked out by hand from the rules above, not from an implementation.
