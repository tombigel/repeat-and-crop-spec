# Output format cases (§9.1)

`cases.json` checks the two numbers §9.1 defines for the extra output formats.

- `images`: a sheet of `w × h` mm at `dpi` is `round(w·dpi/25.4) × round(h·dpi/25.4)` px. A4 at 300 dpi: 210 / 25.4 · 300 = 2480.3 → 2480, 297 / 25.4 · 300 = 3507.9 → 3508.
- `pdfSmall`: an artwork of `px = (pw, ph)` whose items have the artwork boxes `boxes` (trim + 2·bleed, in mm, in the artwork's own orientation) needs `scale = max over boxes of max(bw·d/pw, bh·d/ph)` with `d = dpi/25.4`. It is `scaled` when `scale < 1/1.1` (0.909…), to `result = (round(pw·scale), round(ph·scale))`; otherwise `result = px`.
  First case: d = 150 / 25.4 = 5.9055; 85·d / 3000 = 0.1673, 55·d / 2000 = 0.1624, so scale = 0.1673 and the result is 502 × 335.
  "Already at the resolution": 85·d / 502 = 0.99995 → not scaled. "Just within 10%": 85·d / 550 = 0.9127 ≥ 0.909 → not scaled.

`scale` is rounded to 4 places here; compare within 0.001. Values were worked out with a throwaway script from the formulas above, not from either implementation.
