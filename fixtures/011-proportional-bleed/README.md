# 011 Proportional bleed

Two artworks with `bleedProportional` (§6), so the artwork box keeps the shape of the size. A4 portrait, margin 10, gaps 20 × 20, centred; `exact` 2 copies; outer marks, `item` style, offset 2, length 5.

**a1** (shared grid): 40 × 80, bleed 3 `inside`. `bx = 2·3·40/120 = 2`, `by = 2·3·80/120 = 4`, both inside [1.5, 4.5]. Artwork box 40 × 80, trim 36 × 72 (still 1 : 2). `rotate` off.

**a2** (override): 100 × 25 (1 : 4), bleed 4 `around`, `qty` 2. Unclamped `bx = 2·4·100/125 = 6.4`, `by = 1.6`; clamped to [2, 6]: `bx = 6`, `by = 2`. Trim 100 × 25, artwork box 112 × 29. Turning it: AW = 190, AH = 277; `count(112, 29) = ⌊210/132⌋·⌊297/49⌋ = 1·6 = 6`, `count(29, 112) = ⌊210/49⌋·⌊297/132⌋ = 4·2 = 8`, so it is rotated: placed box 29 × 112, trim 25 × 100, placed bleed 2 across (`bleed`) and 6 down (`bleedY`).

**Placement** (boxes, relative to the printable area): a1 at (0, 0) and (60, 0); a2 at (120, 0) (ends at 149); the next a2 does not fit (169 + 29 > 190), so a new row at y = 112 + 20 = 132: (0, 132). Bounding box 149 × 244; centring adds (190 − 149)/2 = 20.5 and (277 − 244)/2 = 16.5, then the margin 10. Trim = box + (bleed, bleedY): a1 (32.5, 30.5), (92.5, 30.5); a2 (152.5, 32.5), (32.5, 164.5).

**Marks:** horizontal segments start `bleed + 2` from the trim corner, vertical ones `bleedY + 2`, each 5 long (§8), clipped as usual. For a1's top-left corner (32.5, 30.5): horizontal from (28.5, 30.5) to (23.5, 30.5), vertical from (32.5, 24.5) to (32.5, 19.5).

Values derived with a throwaway script from the formulas above, not from an implementation.
