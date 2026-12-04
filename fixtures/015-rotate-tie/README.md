# 015 Rotation tie

"Turn 90° when more fit" (§7.1) when both orientations fit the same number: the box turns to match the printable area's shape. Two page groups on A4 portrait, margin 10, gaps 0, centered (AW = 190, AH = 277), each `fill` with rotation on.

**Counts**: for a 130 × 100 box, count(130, 100) = ⌊190/130⌋ · ⌊277/100⌋ = 1 · 2 = 2 and count(100, 130) = ⌊190/100⌋ · ⌊277/130⌋ = 1 · 2 = 2: a tie.

**Group 0** (130 × 100, a1): the box is landscape and the area portrait, so the tie turns it (rotation 90; before this rule a tie never turned). Placed box 100 × 130.

**Group 1** (100 × 130, a2): the same tie, but the box is portrait like the area, so it stays (rotation 0). Placed box 100 × 130.

**Placement** (both groups): the first pass places one at (0, 0); the fill pass goes to a new row (100 + 100 > 190) at (0, 130); the next row would end at 260 + 130 > 277, so the fill stops. Bounding box 100 × 260; centering adds (190 − 100)/2 = 45 and (277 − 260)/2 = 8.5, plus the margin 10: (55, 18.5) and (55, 148.5), trim 100 × 130 as placed.

Values worked out by hand from the rules above, not from an implementation.
