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
| `007-warnings` | every layout warning code, skip order, `auto` with two shared artworks |
| `008-svg-warnings-and-dpi` | SVG warnings from `ArtworkInfo`, effective dpi of SVG with embedded images, `cover` vs `contain` dpi |
| `009-copies-per-artwork` | `artwork[].copies`: own counts in the first pass, left out of the fill pass |
| `010-auto-with-own-counts` | `auto` leaves artworks with their own count out of `sharedCount`, so the other one fills |
| `011-proportional-bleed` | `bleedProportional`: bleed per axis keeps the size's shape, clamped to ½–1½ × the bleed; a rotated override reports `bleed` and `bleedY` swapped; item marks start at each axis's bleed |
| `012-page-groups` | page groups: each group laid out with its own size, copies and artwork on its own sheets; overrides and own copies ignored; a group that places nothing adds no sheet |
| `013-last-sheet-keeps-grid` | centring: a partly filled last sheet takes the full sheet's shift, so its items sit where the grid's first row is |
| `014-turn` | `artwork[].turn`: effective dpi with the turned pixel size (90 and 270 swap, 180 doesn't), `cover` and `contain`; the layout is unchanged |
| `015-rotate-tie` | §7.1 tie: equal counts turn a landscape box on a portrait area and keep a portrait one |
| `016-auto-turn` | `autoTurn`: portrait artwork in a landscape box turned (`autoTurned`, dpi from the turned size, `cover` and `contain`); matching, square, own-`turn` and `autoTurn: false` artwork not turned; the layout is unchanged |

`svg-natural-size.json` is not a folder: it lists SVG documents and the natural size (§9, *SVG artwork*) each must get, in mm rounded to 0.001, or `null` when the document gets `load_failed`. Values follow from 1 px = 25.4/96 mm, 1 pt = 25.4/72 mm and 1 pc = 25.4/6 mm; for example `viewBox="0 0 200 100"` alone is 200 × 100 px = 52.917 × 26.458 mm, and `width="300"` with that viewBox is 300 × 150 px = 79.375 × 39.688 mm.

`layout-presets.json` lists layout preset cases (§11 *Layout presets*): `apply` (a project and a layout, and the project `applyLayout` must return: the five fields replaced, artwork, overrides, own copies and page groups kept, `manual` null), `defaultLayout` (a presets store and the name of the layout new projects start from, with `expectedLayout` when a user layout shadows a built-in), and `merge` (a store, a file and `replace`, and the store's `layouts` and `defaultLayout` afterwards: merged layouts keep the store's order, a replaced one takes its place and the file's name, new ones go at the end; `defaultLayout` absent in `expected` means absent; `favorites`, when `expected` has it, is the store's favorites afterwards, and the store has no `favourites`).

`artwork-formats.json` lists the first bytes of artwork sources (`hex`, or `text` as UTF-8) and the format §5 *Artwork formats* tells from them: `jpeg`, `png`, `heif`, `pdf`, `svg`, or `null` (`load_failed`). Only the format is checked, not that the bytes decode. HEIF is an ISO base media file whose first box is `ftyp` (a 4-byte big-endian size, then `ftyp`, the major brand, a minor version and compatible brands); only the major brand counts, so AVIF (major brand `avif`, with `mif1` among its compatible brands) and MP4 (`isom`) are `null`, and so is a brand in the wrong case.

Every fixture's README shows how its numbers were derived from the spec, so a reviewer can check them by hand. New fixtures should do the same. Cases still to add: `fitN` and `fitNMax`, bleed `around`, fit-mode overrides, `item` marks clipped by neighbours and the sheet edge, `manual` layouts, landscape sheets.

Run `python3 tools/check.py` before committing: it checks that every fixture parses, that its project matches the schema's required structure, and that expected files are well formed.

`svg-natural-size.json` also covers entities (§9 step 1): legacy Illustrator files that declare their namespace as an entity, nesting within and just over the 1,000,000-character limit (`&c;` is 1,000 characters, so 1,000 references are exactly the limit and 1,001 are over it), the billion laughs (10⁹ characters), one 10,000-character entity used 101 times, parameter, external, self-referencing, markup and undeclared entities, nesting of elements (1,000 levels pass counting the root, 1,001 and 30,000 fail), `use` instance counts (each element 1; a `use` adds the count of what it references: 3 levels of ten `use`s stay under 100,000, 5 and 30 go over, a self-containing `use` fails), url(#id) references counted like `use` (nested patterns, also through `<style>` class rules; marker-mid per vertex), duplicate `id` and `xml:id` refused, a comment inside the DOCTYPE subset that must not hide a deep document, and entity nesting depth: 64 levels pass, 65 and 2,000 fail (an implementation must not recurse once per level without a limit).

`svg-checks.json` lists SVG documents with the `warnings` and `imageDpi` that `inspect` must give them (§9 step 8). The embedded PNGs are 300 × 300 px (one is 300 × 200). For example, a 300 × 300 px image drawn at 100 × 100 px has dpi 96 · √(90,000 / 10,000) = 288; under `scale(2)` its area is 40,000 px² and its dpi 144; with `matrix(2,0,0,3,…)` (det 6) around `scale(0.5 , 2)` (det 1) a 10 × 10 image has area 600 and dpi 96 · √150 = 1,175.755; a 200 × 200 root with `viewBox="0 0 100 50"` has sx = 2 and sy = 4, so a 10 × 10 image has area 400 (meet), 1,600 (slice) or 800 (none).
