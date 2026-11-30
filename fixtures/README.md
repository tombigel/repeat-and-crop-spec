# Conformance fixtures

One folder per case. See SPEC.md §12 for the file list and the pass rules.

| Fixture | Covers |
| --- | --- |
| `001-fill-rotated` | auto copies with one artwork, orientation choice, centering |
| `002-exact-copies` | exact copies, rotation off, partial last row |
| `003-bleed-inside-edge-to-edge` | bleed `inside`, margin and gaps 0, rotation |
| `004-single-outer-marks` | outer crop marks, `item` style |

Every fixture's README shows how its numbers were derived from the spec, so a reviewer can check them by hand. New fixtures should do the same. Cases still to add: `fitN` and `fitNMax`, bleed `around`, several artworks with `fill` (round robin), overrides, `edge` mark style with clipping, inner marks, warnings, `manual` layouts, landscape sheets.

Run `python3 tools/check.py` before committing: it checks that every fixture parses, that its project matches the schema's required structure, and that expected files are well formed.
