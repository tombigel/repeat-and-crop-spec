# 006: edge marks with offset 0, and inner marks

Two 85 × 55 cards (`exact` n = 2, rotate off) side by side on A4, margin 10, gaps 0, centring off, no bleed. Outer marks `edge` with offset 0 and length 5; inner marks with size 6.

- Items: (10, 10) and (95, 10), each 85 × 55. Bounding box of the artwork boxes: gl 10, gt 10, gr 180, gb 65.
- Edge marks: distinct trim x 10, 95, 180 (95 is shared by both cards); each gets (x, 10) → (x, 5) and (x, 65) → (x, 70). Distinct trim y 10 and 65; each gets (10, y) → (5, y) and (180, y) → (185, y). Edge marks skip clipping step 1, so offset 0 keeps them all: 10 segments, all inside the sheet.
- Inner marks: a = 3. Corners (10, 10), (10, 65), (95, 10), (95, 65), (180, 10), (180, 65): the two middle corners are shared by both cards, so their arms are exact duplicates and are dropped. 6 corners × 4 arms = 24 segments, each 3 mm long, none reaching a sheet edge.
- Total 34 segments.
