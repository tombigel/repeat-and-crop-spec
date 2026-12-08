# Repeat & Crop spec: notes for Claude Code

This repo is the **source of truth** for Repeat & Crop (Mac app + CLI in `tombigel/RepeatAndCrop`, private web app in `tombigel/repeat-and-crop-web`). The two implementations share no code; both must pass the fixtures here.

## Rules

- Behavior changes start here: change `SPEC.md`, `schemas/` and `fixtures/` together in one PR, then update both implementations' `spec` submodule.
- Every new fixture gets a README showing how its numbers follow from the spec, so a human can check it by hand. Derive expected values by hand or with a throwaway script; never generate them from one of the implementations (that would make it the source of truth).
- Run `python3 tools/check.py` (needs `pip install jsonschema` for full validation) before committing.
- Lengths in mm, mark weight in pt, rounding 0.001 mm, test tolerance 0.01 mm.
- Acknowledgements: README.md credits any open-source or licensed code, fonts or graphics this repo uses (none so far); each implementation keeps its own Acknowledgements (Mac README + `docs/docs.html#acknowledgements`, web README + `public/third-party-notices.txt`). Update them whenever a dependency or asset is added or changed.
- Keep the spec precise: normative sections are step-by-step algorithms.
- Text is US English (color, center, favorite, gray, millimeter, canceled). That includes the API (`favorites`, `presets favorite|unfavorite`); presets files from before 1.0 with `favourites` are still read.

## Status (1 Dec 2026)

- API v1.0.0-draft: SPEC.md, 4 schemas, built-in presets, 12 fixtures (001 fill+rotation, 002 exact copies, 003 bleed inside edge-to-edge, 004 outer item marks, 005 fill round robin with override, 006 edge + inner marks, 007 warnings, 008 SVG warnings and dpi, 009 copies per artwork, 010 auto with own counts, 011 proportional bleed, 012 page groups) plus `fixtures/svg-natural-size.json` (SVG natural size and entity cases) and `fixtures/svg-checks.json` (SVG `warnings` and embedded image dpi).
- SVG limits (§9 step 1, §13): 20 MB per SVG, internal entities expanded up to 1,000,000 characters, no parameter/external entities. `inspect` warns about text (`svg_text`) and removed content (`svg_content_removed`) and gives `imageDpi` for embedded JPEG/PNG images (§9 step 8).
- UX-driven additions (1 Dec 2026): `sheet.background` (fills the printable area, §9), `artwork[].copies` (own count, §7.3), preset favorites (§11, `presets favorite|unfavorite`), CLI `--background`.
- Project packages (§4): `.repeatcrop` is JSON or a ZIP with `project.json` + `artwork/`; `packages/` holds good and broken packages (`cases.json`). `marks.color` can be `auto` (black or white per mark, §9).
- Proportional bleed (§3, §6): `bleedProportional` on grid/override gives bleed per axis (`bx`, `by`, clamped to b/2…3b/2); layout items carry optional `bleedY` (top/bottom as placed); item marks use each axis's bleed; CLI `--bleed-proportional`.
- Limits from the security review (§13): perSheet/copies/qty/own copies and manual.sheets ≤ 5,000, ≤ 100 page groups, names ≤ 256/80, images ≤ 400 MP in all, SVG entity nesting ≤ 64, SVG element nesting ≤ 1,000, ≤ 100,000 SVG instances after `use` expansion, embedded SVG images within the image limits, ≤ 1,000 artworks, url(#) references counted as instances, filters and non-JPEG/PNG data images removed, unique ids (no xml:id), XML tokens ≤ 8 MB, lengths ≤ 5,000 mm, no control characters in names, auto mark color sampling ≤ 64 MP per sheet.
- Optional SVG and lower limits (§12, §13, 3 Dec 2026): an implementation may accept only JPEG/PNG/PDF (SVG gets `load_failed`, the SVG cases then don't apply) and may use lower limits than §13's; the web app does both, the Mac app accepts everything.
- Layout presets (§11, 2 Dec 2026): the presets file holds `layouts` (sheet, spacing, grid, copies, marks), `defaultLayout` and per-app `app` preferences; built-in `Standard` = §10 defaults; apply keeps artwork and page groups and clears `manual`; CLI `--layout`, `presets list|add|delete|default layout`; cases in `fixtures/layout-presets.json`. Settings export/import/sync use the presets file.
- Page groups (§4, §7.6): `pageGroups` lists groups with their own grid, copies and artwork; each is laid out on its own sheets; sheets carry `group`; `pageGroupsByArtwork` is an app hint.
- Output formats (§9.1, optional for implementations): `pdf-small` (raster artwork scaled down to a dpi) and `png`/`jpeg`/`tiff` (one image per sheet); CLI `--format`, `--dpi`; cases in `formats/cases.json`. Built-in sheet presets carry `group` (paper, photo, large); 20 sheet sizes incl. photo sizes. Apps may star region defaults on first use (§11).
- Both implementations have a core (sizes, layout, marks) passing every fixture, and render JPEG, PNG, PDF and SVG artwork (§9).
- Tag `v1.0.0-draft.1` was created locally but never reached GitHub; push it if wanted.
- The working Google-doc-style draft lives in Claude Docs ("Step & Repeat — Product Spec", renamed inside to Repeat & Crop); SPEC.md here supersedes it.
- Turn, tie and HEIF (4 Dec 2026): `artwork[].turn` (0/90/180/270 clockwise, the artwork itself: natural size, dpi, drawing; layout unchanged; CLI `--turn`), fixture 014; §7.1 tie rule (equal counts → match the printable area's shape), fixture 015; §5 *Artwork formats* (first-byte sniffing, HEIF by `ftyp` major brand, primary image), HEIF embedded decoded and lossless (§9), always replaced in pdf-small, optional like SVG (§13); cases in `fixtures/artwork-formats.json`.
- Auto turn (7 Dec 2026): `autoTurn` on grid, override and page group grid (absent = true): artwork with turn 0 whose shape (pixel/page size, 0.1%) differs from its unrotated artwork box's (0.001 mm), one landscape and the other portrait, gets effective turn 90 (§6 *Effective turn*), used for dpi, natural size, drawing and pdf-small; layout unchanged; items carry `autoTurned: true`; CLI `--no-auto-turn`; fixture 016; 003 and 014 set `autoTurn: false` to keep testing what they did.

## Next

1. More fixtures: fitN / fitNMax, bleed `around`, fit-mode overrides, `item` marks clipped by neighbors and the sheet edge, `manual`, landscape.
2. A fixture for `render` (PDF structure: page size, image placement matrices, mark segments).
3. Decide UX-driven API changes (open questions in the product spec) before v1.0.0 final.
