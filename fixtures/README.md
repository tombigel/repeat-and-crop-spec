# Conformance fixtures

One folder per case. See SPEC.md §12 for the file list and the pass rules.

| Fixture | Covers |
| --- | --- |
| `001-fill-rotated` | auto copies with one artwork, orientation choice, centering |
| `002-exact-copies` | exact copies, rotation off, partial last row |
| `003-bleed-inside-edge-to-edge` | bleed `inside`, margin and gaps 0, rotation |
| `004-single-outer-marks` | outer crop marks, `item` style |
| `005-fill-round-robin-override` | fill pass round robin, a filler leaving the cycle, `fixed` override with `qty` 0 |
| `006-edge-and-inner-marks` | `edge` marks with offset 0, inner marks, duplicate removal |
| `007-warnings` | every warning code, skip order, `auto` with two shared artworks |

`svg-natural-size.json` is not a folder: it lists SVG documents and the natural size (§9, *SVG artwork*) each must get, in mm rounded to 0.001, or `null` when the document gets `load_failed`. Values follow from 1 px = 25.4/96 mm, 1 pt = 25.4/72 mm and 1 pc = 25.4/6 mm; for example `viewBox="0 0 200 100"` alone is 200 × 100 px = 52.917 × 26.458 mm, and `width="300"` with that viewBox is 300 × 150 px = 79.375 × 39.688 mm.

Every fixture's README shows how its numbers were derived from the spec, so a reviewer can check them by hand. New fixtures should do the same. Cases still to add: `fitN` and `fitNMax`, bleed `around`, fit-mode overrides, `item` marks clipped by neighbours and the sheet edge, `manual` layouts, landscape sheets.

Run `python3 tools/check.py` before committing: it checks that every fixture parses, that its project matches the schema's required structure, and that expected files are well formed.
