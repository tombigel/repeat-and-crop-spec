# Repeat & Crop: API Specification

**Version 1.0.0-draft · 30 Nov 2026**

Repeat & Crop fills a print sheet with artwork, adds bleed and crop marks, and writes a print-ready PDF. This document is the source of truth for every implementation. Two independent implementations follow it and share no code:

| Implementation | Repository | Language | PDF output |
| --- | --- | --- | --- |
| Mac app + `repeatcrop` CLI | `tombigel/RepeatAndCrop` (public, MIT) | Swift | Core Graphics / PDFKit |
| Web app | `tombigel/repeat-and-crop-web` (private) | TypeScript | pdf-lib |

The words MUST, SHOULD and MAY are used as in RFC 2119. Sections marked *normative* define exact behavior; everything else is guidance.

## Contents

1. [Rules for changes](#1-rules-for-changes)
2. [Units and coordinates](#2-units-and-coordinates)
3. [Concepts and box model](#3-concepts-and-box-model)
4. [Project document](#4-project-document)
5. [Operations](#5-operations)
6. [Resolving sizes](#6-resolving-sizes-normative)
7. [Layout](#7-layout-normative)
8. [Crop marks](#8-crop-marks-normative)
9. [Rendering the PDF](#9-rendering-the-pdf)
10. [CLI](#10-cli)
11. [Presets module](#11-presets-module)
12. [Conformance](#12-conformance)
13. [Security requirements](#13-security-requirements)
14. [Not in v1](#14-not-in-v1)

## 1. Rules for changes

- Every behavior change starts in this repository: SPEC.md, the schemas and the fixtures change first, in one pull request. Implementations follow.
- The API uses semantic versioning. Project and presets files carry `apiVersion`. An implementation MUST open any file with the same major version and MUST refuse a newer major version with a clear message.
- Anything this document does not define is free per platform: UI, preview quality, file dialogs, printing, shortcuts, storage locations.

## 2. Units and coordinates

- All lengths are millimeters. Mark weight is points (1 pt = 25.4/72 mm).
- Display units (mm or in) are a UI choice and are never stored.
- The sheet origin is its top-left corner; x grows right, y grows down.
- Computed lengths are rounded to 0.001 mm when written out (layout JSON, marks JSON). Comparisons in conformance tests use a tolerance of 0.01 mm.
- A comparison `a ≤ b` in the algorithms below means `a ≤ b + 1e-6`.

## 3. Concepts and box model

Every placed copy (an **item**) is three nested boxes:

| Box | Meaning |
| --- | --- |
| Trim box | The finished, cut size. Crop marks always mark the trim. |
| Bleed | Extra artwork beyond the trim on every side, cut away after printing. |
| Artwork box | Trim + bleed on every side. This is what is drawn, and what layout spaces out. |

- **Sheet:** the paper, W × H.
- **Margin:** space kept clear on all four sides. The **printable area** is the sheet minus the margin.
- **Gap:** space between neighboring artwork boxes, across (`gapX`) and down (`gapY`). Gap 0 means the artwork touches.
- **Grid:** the shared size every artwork uses unless it has an `override`.

**Bleed model** (per grid or per override):

- `inside` (default, like CSS border-box): the artwork box is the size you set; the trim is inset by the bleed. An A7 (74 × 105) with 3 mm bleed cuts to 68 × 99.
- `around` (like CSS content-box): the trim is the size you set; the artwork box grows by the bleed on each side.

**Proportional bleed** (`bleedProportional`, per grid or per override, default `false`): a uniform bleed changes the shape of a box that isn't square (a 10 × 20 box with 3 mm bleed inside cuts to 4 × 14, no longer 1 : 2). With `bleedProportional`, the longer side gets more bleed and the shorter side less, so the trim and the artwork box keep the size's proportions, within limits (§6): a 10 × 20 size with bleed 3 gets 2 on the left and right and 4 on the top and bottom.

**Auto turn** (`autoTurn`, per grid or per override, default `true`): artwork whose shape doesn't match its box (a portrait photo in a landscape box, or a landscape one in a portrait box) is turned a quarter turn clockwise inside the box, so more of it shows: larger with `contain`, less cut off with `cover`. The layout doesn't change. Artwork with its own `turn` (§4) is never turned again. The rule is in §6 *Effective turn*.

## 4. Project document

File extension: `.repeatcrop`. A project file is either this JSON document (UTF-8; `.repeatcrop.json` is also read) or a *project package*: a ZIP archive holding the JSON document as `project.json` and artwork files under `artwork/` (see *Project packages* below). Readers tell them apart by the first bytes: `PK\x03\x04` is a package, anything else is JSON. JSON Schema: [`schemas/project.schema.json`](schemas/project.schema.json). Example:

```json
{
  "apiVersion": "1.0",
  "sheet":   { "size": { "w": 210, "h": 297, "preset": "A4" },
               "orientation": "portrait", "margin": 10, "background": null },
  "spacing": { "gapX": 4, "gapY": 4, "center": true },
  "grid":    { "sizing": "fixed", "w": 85, "h": 55, "preset": null, "perSheet": 8,
               "bleed": 0, "bleedModel": "inside", "rotate": true, "autoTurn": true },
  "copies":  { "mode": "auto", "n": 1 },
  "marks":   { "outer": { "enabled": true, "style": "item", "offset": 2, "length": 5 },
               "inner": { "enabled": false, "size": 6 },
               "weight": 0.25, "color": "#000000", "outline": false },
  "artwork": [
    { "id": "a1", "name": "Card", "source": { "path": "card.pdf", "page": 1 },
      "fit": "cover", "turn": 0, "override": null, "copies": null }
  ],
  "manual": null
}
```

Field rules:

- `sheet.size`: always numbers. `preset` is an optional label recording which preset filled the numbers in. The core ignores it (see §11).
- `sheet.orientation`: `portrait` uses W = min(w, h), H = max(w, h); `landscape` uses W = max, H = min.
- `sheet.background`: `null` (or absent), or a color `#RRGGBB` that fills the printable area under the artwork (§9), so gaps and the space around the items match artwork with solid edges.
- `grid.sizing`: `fixed` | `fitN` | `fitNMax` (see §6). `grid.preset` is a label, like `sheet.size.preset`.
- `grid.autoTurn` (also on an override and a page group's grid): `true`, or absent, turns artwork to match its box (§3, §6 *Effective turn*); `false` never does.
- `copies.mode`: `auto` | `fill` | `exact` (see §7.3). `copies.n` is used by `exact`.
- `artwork[].source`: `{ "path", "page"? }` relative to the project file, or `{ "data": base64, "type": MIME }` for a self-contained file (`type` is informative: readers tell the format from the bytes, §5 *Artwork formats*). `page` is 1-based and only for PDF. In a package, a `path` names the archive entry with that name when there is one (the artwork is *embedded*); otherwise it is relative to the package file's folder (the artwork is *linked*).
- `artwork[].fit`: `cover` (fills the artwork box, crops the image edges) or `contain` (whole image visible, centered, white elsewhere).
- `artwork[].turn`: `0` (or absent, or `null`), `90`, `180` or `270`: the artwork is turned clockwise by that many degrees before anything else uses it, after its own EXIF orientation or PDF `/Rotate`. Its natural size (§9) is the turned size (90 and 270 swap width and height), so effective dpi (§6) and placement (§9) use it, and it is drawn turned. It does not change the layout: the artwork box stays the size the grid or override gives, and the layout's own quarter turn (§7.1) turns the box with the turned artwork inside it. Use it for a sideways photo, or for landscape art on a portrait card. With `turn` 0 the artwork may still be turned automatically (§6 *Effective turn*).
- `artwork[].copies`: `null` (or absent), or a number ≥ 0: this artwork's own number of copies, used instead of `copies.mode` for it (§7.3). It applies only to an artwork without an override; an override has `qty`.
- `artwork[].override`: `null` to use the grid, or an object with all grid fields plus `qty` to size this artwork alone. For `fixed`, `qty` is the number of copies (0 = fill the rest of the sheet); for `fitN`/`fitNMax`, `perSheet` applies and `qty` is ignored.
- `marks.color`: `#RRGGBB`, or `auto`: each mark black or white, whichever stands out more from what is under it (§9).
- `pageGroups`: `null` (or absent, or empty) for one layout, or a list of *page groups* (§7.6), each `{ "name"?, "grid", "copies", "artwork" }`: `grid` and `copies` as above, `artwork` a list of artwork ids or `null` for every artwork. Each group is laid out on pages of its own, after the previous group's. `name` is a label. With page groups, the project's own `grid` and `copies`, and every artwork's `override` and `copies`, are not used by `layout`; `manual` must be `null`.
- `pageGroupsByArtwork`: optional `true` when an app keeps one page group per artwork, adding and removing groups as artwork is added and removed. A hint for apps; `layout` ignores it.
- `manual`: `null` for auto layout, or `{ "sheets": n, "items": [ { "artwork", "sheet", "x", "y", "rotation" } ] }` with x, y = trim top-left on the sheet in mm and rotation 0 or 90. When `manual` is set, `layout` runs §6 and the §7.1 size check (with their warnings), then returns the items in the given order with the resolved trim size and bleed, instead of running §7.2–§7.4: no centering, no margin offset. Items of a skipped artwork are left out. The layout has exactly `sheets` sheets.

**Project packages** (normative):

1. A package is a ZIP archive whose entries are stored or deflated, with no encryption, and with UTF-8 names. It holds `project.json` at its root; other entries are artwork files. A writer puts `project.json` first, writes artwork under `artwork/` with unique names, stores artwork files as they are (no recompression), and gives every embedded artwork a `path` naming its entry and no `data`.
2. A reader refuses the whole package when: it isn't a ZIP it can read; it has no `project.json`; an entry's name is empty, starts with `/`, contains `\`, `:` or a `..` segment, or appears twice; an entry is encrypted or uses another compression method; it has more than 1,000 entries; an entry's size is over the file limit of §13 (200 MB, 10 MB for `project.json`); an entry inflates to more bytes than its stated size or its CRC-32 doesn't match; or the entries total more than 1 GB uncompressed.
3. Entries that no artwork names are ignored.

## 5. Operations

All operations are pure and deterministic.

| Operation | Input | Output |
| --- | --- | --- |
| `validate` | project | list of errors: schema violations, unknown artwork ids in `manual` or `pageGroups`, `manual` together with page groups, non-positive sizes, values over the §13 project limits, unsupported `apiVersion` |
| `inspect` | artwork source | `ArtworkInfo`: `{ id, kind: "raster" \| "vector", pixelWidth?, pixelHeight?, pageWidth?, pageHeight?, imageDpi?, warnings? }`: JPEG, PNG and HEIF are `raster` with their pixel size, PDF and SVG are `vector` with their natural size (§9) in mm as the page size; for SVG, `imageDpi` and `warnings` as §9 *SVG artwork* step 8 says |
| `resolve` | project + ArtworkInfo[] | per artwork: artwork box, trim box, bleed, rotate allowed, effective dpi (§6) |
| `layout` | project + ArtworkInfo[] | `Layout` ([`schemas/layout.schema.json`](schemas/layout.schema.json)) |
| `marks` | project + Layout | per sheet: list of segments `[x1, y1, x2, y2]` |
| `render` | project + Layout + marks + sources | PDF bytes (§9) |

**Artwork formats** (normative): a source's format is told from its first bytes, never from a file name or `source.type`:

| Format | First bytes |
| --- | --- |
| PDF | `%PDF-` |
| JPEG | `FF D8 FF` |
| PNG | `89 50 4E 47 0D 0A 1A 0A` |
| HEIF (HEIC) | bytes 4–7 are `ftyp` and bytes 8–11, the major brand, are one of `heic`, `heix`, `heim`, `heis`, `hevc`, `hevx`, `mif1`, `msf1` |
| SVG | as §9 *SVG artwork* step 1 says |

Anything else gets `load_failed`. For HEIF the artwork is the file's primary image; its other images (thumbnails, depth maps, burst frames) are ignored. Cases: [`fixtures/artwork-formats.json`](fixtures/artwork-formats.json).

Warning codes (in `Layout.warnings`, each `{ code, artwork? }`):

| Code | When |
| --- | --- |
| `bleed_exceeds_size` | an artwork's trim would be 0 or negative |
| `larger_than_printable` | an artwork box does not fit the printable area in either allowed orientation |
| `low_dpi` | effective dpi (§6) < 200 |
| `load_failed` | a source could not be read or decoded, or no `ArtworkInfo` was given for it |
| `svg_text` | an SVG artwork has text, which is drawn with the fonts of the machine that renders it (§9 step 8) |
| `svg_content_removed` | an SVG artwork had content that §9 step 6 ignores (§9 step 8) |

Each artwork gets at most one of `load_failed`, `bleed_exceeds_size` and `larger_than_printable`, checked in that order; an artwork with one of them is skipped (it is laid out nowhere). `low_dpi`, and the codes in its `ArtworkInfo.warnings`, are given only to artwork that is not skipped, each at most once.

## 6. Resolving sizes (normative)

For each artwork, take its settings `g` = `override` if set, else `grid`. Let `b = g.bleed`, `AW = W − 2·margin`, `AH = H − 2·margin`, `gx = gapX`, `gy = gapY`.

**Bleed per axis:** `bx` is the bleed on the left and right edges and `by` on the top and bottom, for the size unrotated. Without `g.bleedProportional`, `bx = by = b`. With it, `bx = clamp(2b·g.w / (g.w + g.h))` and `by = clamp(2b·g.h / (g.w + g.h))`, where `clamp(v) = min(max(v, b/2), 3b/2)`: no side gets less than half the bleed or more than one and a half times it. (Unclamped, `bx : by = g.w : g.h` and `bx + by = 2b`, so the shape is kept exactly; a size more elongated than 1 : 3 hits the limits and keeps it only approximately.) Let `exw = 2bx`, `exh = 2by` when `bleedModel = around`, else `0`.

**Scale `s`:**

- `fixed`: `s = 1`.
- `fitN` / `fitNMax`: let `N = max(1, g.perSheet)`. For each orientation allowed (`(g.w, g.h)`, plus `(g.h, g.w)` when `g.rotate`), and each column count `c = 1…N` with rows `r = ⌈N / c⌉`:
  `s_c = min( (AW − (c−1)·gx − c·ew) / (c·w0), (AH − (r−1)·gy − r·eh) / (r·h0) )`, with `(ew, eh) = (exw, exh)` for `(g.w, g.h)` and `(exh, exw)` for `(g.h, g.w)`.
  `s` = the largest `s_c`, floored at 0. For `fitNMax`, `s = min(s, 1)`. Then `s = s × 0.999999` (guards against rounding pushing the last item out).

An artwork with no `ArtworkInfo` is skipped with `load_failed` before any of this.

**Boxes** (unrotated):

- `inside`: artwork box = `(g.w·s, g.h·s)`; trim = `(g.w·s − 2bx, g.h·s − 2by)`.
- `around`: trim = `(g.w·s, g.h·s)`; artwork box = `(g.w·s + 2bx, g.h·s + 2by)`.

When the artwork is rotated (§7.1), its boxes and its bleeds turn with it: placed, the bleed on the left and right edges is `by` and on the top and bottom `bx`.

If either trim dimension is ≤ 0, the artwork is skipped with `bleed_exceeds_size`.

**Effective turn** `t` of an artwork (normative), used wherever the artwork's turn is: effective dpi below, natural size and drawing (§9), `pdf-small` (§9.1):

1. When `artwork.turn` is 90, 180 or 270, `t = artwork.turn`.
2. Otherwise, when `g.autoTurn` is not `false` and the artwork's shape and its artwork box's shape (unrotated, as above) are one landscape and the other portrait, `t = 90`. The box is *landscape* or *portrait* as in §7.1 (one side exceeds the other by more than 0.001 mm). The artwork's shape comes from its pixel size (raster) or page size (vector) before any turn: *landscape* when its width exceeds its height × 1.001, *portrait* when its height exceeds its width × 1.001, square otherwise. Square artwork or a square box never turns.
3. Otherwise `t = 0`.

The items of an artwork turned by step 2 carry `autoTurned: true` (§7.5).

**Effective dpi:** with the artwork box in inches `(bw, bh)`, and the artwork's pixel size or natural size turned by its effective turn `t` (swapped for 90 and 270):

- raster artwork of `(pw, ph)` pixels: `cover` → `min(pw/bw, ph/bh)`; `contain` → `max(pw/bw, ph/bh)` (the pixels per inch the image is drawn at, §9 *Placement*);
- vector artwork with `imageDpi` and natural size `(iw, ih)` in inches: `imageDpi / k`, with `k` as in §9 *Placement* (`cover` → `max(bw/iw, bh/ih)`, `contain` → `min(bw/iw, bh/ih)`);
- other vector artwork has no dpi.

## 7. Layout (normative)

### 7.1 Orientation

For each artwork, `count(w, h) = ⌊(AW + gx)/(w + gx)⌋ · ⌊(AH + gy)/(h + gy)⌋` using artwork boxes. The artwork is rotated 90° when `g.rotate` and either `count(h, w) > count(w, h)`, or the counts are equal and the artwork box's shape doesn't match the printable area's: the box is landscape and the area portrait, or the box is portrait and the area landscape. A box or area is *landscape* when its width exceeds its height by more than 0.001 mm, *portrait* when its height exceeds its width by more than 0.001 mm, and square otherwise; a square box or area never turns on a tie. (So on a tie, portrait items go on portrait sheets and landscape items on landscape sheets; rotation never places fewer copies.) All items of one artwork share its orientation. Rotation is clockwise: the image's top edge ends up on the right.

An artwork whose (oriented) artwork box exceeds `AW × AH` is skipped with `larger_than_printable`.

### 7.2 Placement

Artworks are placed in this order: shared-grid artworks in list order, then artworks with an override in list order. Placement fills rows left to right, top to bottom, working in artwork boxes relative to the printable area's top-left:

```
place(a, mayAddSheet):
  (w, h) = oriented artwork box of a
  cap    = a uses fitN/fitNMax ? perSheet : ∞
  if total items = 5000:         return false
  if itemsOnSheet[s] ≥ cap:      if !mayAddSheet return false; newSheet()
  if x > 0 and x + w > AW:       y += rowHeight + gy; x = 0; rowHeight = 0
  if y + h > AH:                 if !mayAddSheet return false; newSheet()
  add item (sheet s, artwork box at (x, y))
  x += w + gx; rowHeight = max(rowHeight, h); itemsOnSheet[s] += 1
  return true

newSheet(): s += 1; x = y = rowHeight = 0
```

When `place` returns false it leaves `s`, `x`, `y`, `rowHeight` and `itemsOnSheet` exactly as they were before the call (a row break taken on the way to a false result is undone).

An artwork with an override in a fit mode starts on a new sheet when the current sheet already has items.

### 7.3 Copies

`sharedCount` = number of artworks without an override and without their own `copies`. So with `auto`, one artwork left without a count fills the sheet around artworks that have one.

| `copies.mode` | Effective mode | Copies per shared artwork in the first pass |
| --- | --- | --- |
| `auto` | `fill` if `sharedCount ≤ 1`, else `exact` with n = 1 | 1 |
| `fill` | `fill` | 1 |
| `exact` | `exact` | `max(0, n)` |

1. **First pass:** for each artwork in placement order, call `place(a, true)` k times: for shared artworks, their `copies` when set, else k from the table; for overrides, `perSheet` in fit modes, else `qty` (0 counts as 1).
2. **Fill pass:** `fillers` = shared artworks without their own `copies` when the effective mode is `fill`, plus overrides with `fixed` sizing and `qty = 0`, in placement order, leaving out skipped artworks. Cycle through `fillers` (a, b, c, a, b…) calling `place(f, false)`. When it returns false, remove `f` from `fillers` and go on with the artwork after it. Stop when `fillers` is empty.
3. A layout never holds more than 5,000 items in total.

### 7.4 Centering

When `spacing.center` is true, each sheet's items are shifted together so the bounding box of their artwork boxes is centered in the printable area. A sheet whose artwork boxes all have sizes (oriented width and height, to 0.001 mm) that the sheet before it has, and whose bounding box lies inside that sheet's bounding box (before shifting), takes that sheet's shift instead, so a partly filled last sheet keeps the grid of the full sheets. With page groups, "the sheet before" is the one before it in the same group; the first sheet of a group is centered on its own. Otherwise the block starts at the printable area's top-left. Finally every position is offset by `margin`, and item positions are reported as **trim** top-left: artwork box position + (placed left/right bleed, placed top/bottom bleed).

### 7.5 Output

`Layout = { sheets: [ { group?, items: [ { artwork, x, y, w, h, bleed, bleedY?, rotation, autoTurned? } ] } ], warnings }` where `w, h` are the trim size as placed on the sheet (already swapped when rotation = 90), `bleed` is the bleed on the left and right edges as placed, and `bleedY` the bleed on the top and bottom as placed. `bleedY` is given only when it differs from `bleed` by more than 0.0005 mm; when absent it equals `bleed`. The artwork box of an item is its trim widened by `bleed` on the left and right and `bleedY` on the top and bottom. `autoTurned` is `true` when the artwork is turned to match its box (§6 *Effective turn*, step 2), and absent otherwise. The number of sheets is the highest sheet index used + 1 (at least 1). `group` is the index of the sheet's page group (§7.6), given only when the project has page groups.

### 7.6 Page groups

When `pageGroups` has groups, `layout` runs once per group, in order, as if the project had the group's `grid` and `copies`, only the group's artwork (in the project's artwork order; `null` = all), no overrides, no own `copies`, and no page groups. The layout is the groups' sheets one after another; a group that places no item adds no sheet, and the layout has at least one sheet. Each sheet records the index of its group (`group`, §7.5). Warnings of all groups are merged, each code and artwork once, in the order first given. The 5,000-item limit counts the whole layout: a group places items only while the total is under it.

## 8. Crop marks (normative)

Marks are straight segments on trim lines. All items of one sheet are considered together. Let `R` = the artwork boxes of the sheet's items.

**Outer marks** (`marks.outer.enabled`), with `o = offset`, `l = length`:

- `style = item`: for each item with trim `(L, T, Rt, B)` and placed bleeds `bleed` and `bleedY` (§7.5), let `dh = bleed + o` and `dv = bleedY + o`. For each corner, in the order (L,T), (L,B), (Rt,T), (Rt,B), add a horizontal segment from `(cx ± dh, cy)` to `(cx ± (dh + l), cy)` and a vertical segment from `(cx, cy ± dv)` to `(cx, cy ± (dv + l))`, pointing away from the item. Each segment is clipped against every other item's artwork box.
- `style = edge`: let `(gl, gt, gr, gb)` be the bounding box of all artwork boxes. For each distinct trim x (left and right edges, in item order, distinct after rounding to 0.001 mm): a segment from `(x, gt − o)` to `(x, gt − o − l)` and from `(x, gb + o)` to `(x, gb + o + l)`. For each distinct trim y: from `(gl − o, y)` to `(gl − o − l, y)` and from `(gr + o, y)` to `(gr + o + l, y)`. These segments lie outside the bounding box, so they skip clipping step 1.

**Inner marks** (`marks.inner.enabled`), with `a = size / 2`: at each trim corner of each item, in the order (L,T), (L,B), (Rt,T), (Rt,B), four arms of length `a` starting at the corner: right, left, down, up. They skip clipping step 1.

**Clipping**: every segment, outer and inner, from start P toward end Q, goes through these steps in order. "Inside" includes the edge.

1. For each box it is clipped against, expanded by 0.4 mm on every side: if P is inside the box, drop the segment; otherwise, if the segment enters the box, shorten it to end where it first enters. Over several boxes the shortest result wins.
2. If P is outside the sheet `[0, W] × [0, H]`, drop the segment. Otherwise shorten it to end at the sheet edge.
3. Drop segments shorter than 0.8 mm.
4. Drop exact duplicates (same four coordinates in the same order after rounding to 0.01 mm), keeping the first. Segments are output in the order they were generated: outer marks, then inner marks.

**Style:** stroke weight `marks.weight` pt, color `marks.color` (RGB hex, or `auto`: §9). With `marks.outline`, every segment is first drawn in white at 3× the weight, then in the color.

## 9. Rendering the PDF

- One page per sheet, in order; the MediaBox equals the sheet size exactly (W × H after orientation, converted to points: `pt = mm × 72 / 25.4`). The sheet's y axis points down, so a sheet point `(x, y)` in mm is `(x, H − y)` in PDF space, then scaled to points.
- **No resampling:** JPEG data is embedded byte for byte (CMYK kept); PNG is embedded losslessly; HEIF, which PDF can't hold as is, is decoded and embedded losslessly at its pixel size (Flate, its color profile kept), so the PDF holds exactly the decoded pixels and is larger than the HEIF file; PDF pages are placed as vector form XObjects; SVG is drawn as vector paths where the platform allows, otherwise rasterized as described under *SVG artwork*.
- **Natural size** of an artwork: its pixel size for raster artwork, upright after its EXIF orientation (for HEIF, its `irot` and `imir` transforms, which platform decoders report as an EXIF orientation); for PDF artwork, the page's CropBox (MediaBox when it has none) after its `/Rotate`; for SVG artwork, as defined under *SVG artwork*; in each case then turned by the artwork's effective turn (§6). Raster artwork is drawn upright as its EXIF orientation says; PDF artwork shows the CropBox region only. An artwork with an effective turn is drawn turned clockwise by it within that natural size, before the placement below.
- **Placement** of each item, in item order: let `(bw, bh)` be the item's artwork box before rotation (the placed box with w and h swapped back when rotation = 90) and `(iw, ih)` the natural size. With `cover`, `k = max(bw / iw, bh / ih)`; with `contain`, `k = min(bw / iw, bh / ih)`, and the artwork box is filled white first. The artwork is drawn at `iw·k × ih·k`, centered in the `bw × bh` box. For rotation 90 that box is turned a quarter turn clockwise onto the placed artwork box (the artwork's top edge ends up on the right). Drawing is clipped to the placed artwork box.
- **Background:** when `sheet.background` is set, the printable area (the sheet inset by `margin`) is filled with it before any artwork is drawn.
- **Marks** are vector strokes drawn above all artwork, with butt caps, in segment order. With `marks.outline`, all of the sheet's segments are drawn in white at 3× the weight first, then all of them in `marks.color`.
- **Automatic mark color** (`marks.color` = `auto`): segments that start at the same point (within 0.01 mm), such as the arms of one cross, form a group that gets one color. For each group, take the average color of the sheet as drawn before the marks (white paper, the background, the artwork) over its segments' rectangles, each widened by 1 mm on each side, sampled at 2 or more pixels per mm (fewer only where §13's 64,000,000-pixel limit requires it); a pixel counts when its center is inside one of the rectangles, once even when it is inside several. With its relative luminance `L` (sRGB, as WCAG defines it), the group is black when `L > 0.179` and white otherwise. With `marks.outline`, the outline takes the other color. Artwork an implementation cannot draw to pixels counts as white paper. Near `L = 0.179` implementations may pick differently.
- **SVG artwork** (normative):
  1. A source is SVG when it is a well-formed XML document in UTF-8 (a byte order mark is allowed; an XML declaration naming another encoding is not) whose root element is `svg` in the namespace `http://www.w3.org/2000/svg`. Compressed SVG (`.svgz`) is not supported. An SVG source larger than 20 MB gets `load_failed`. Entities:
     - General entities declared in the document's internal DTD subset with a literal value are expanded. The external subset and external entities are never loaded.
     - The source gets `load_failed` when its internal subset declares or references a parameter entity (`%`), when it references an external entity or an entity that is not declared in the internal subset (other than `amp`, `lt`, `gt`, `quot`, `apos`), when an entity's replacement text (its literal value with character references replaced) contains `<`, when an entity references itself directly or through others, when entity references are nested more than 64 deep (an entity whose replacement text references an entity, and so on), or when the replacement texts of all its entity references, each counted with the references inside it expanded the same way, total more than 1,000,000 characters (inside replacement text, a character reference or a reference to one of the five predefined entities counts as one character; outside entity values only references to declared entities count; references in comments, CDATA sections and processing instructions are not references). Whether an entity is referenced, recursive or too large is decided where it is referenced; an entity that is declared but never referenced has no effect, except a parameter entity.
  2. A *length* is the attribute value with leading and trailing whitespace (space, tab, CR, LF) removed, read as a number (an optional `+` or `-`; then digits, digits `.` digits, or `.` digits; then an optional exponent: `e` or `E`, an optional sign, digits) directly followed by an optional unit, matched ignoring ASCII case: none or `px` (1/96 in), `pt` (1/72 in), `pc` (1/6 in), `mm`, `cm` or `in`. Any other value, including percentages and `em`, counts as absent, and so does a length ≤ 0.
  3. The root's `viewBox` is four numbers (as in step 2, without units) separated by whitespace, a comma, or a comma with whitespace around it; it counts as absent unless it has exactly four numbers and its width and height (the third and fourth) are > 0.
  4. **Natural size** (in mm): with both `width` and `height` lengths, those. With one of them and a `viewBox`, that one, and the other from the `viewBox` ratio. With neither and a `viewBox`, the `viewBox` width and height as px. Otherwise the source gets `load_failed`, as it does when either side of the natural size is more than 50,000 px.
  5. The artwork is drawn as if its root had `width` and `height` equal to the natural size and, when it has no `viewBox`, `viewBox="0 0 w h"` with the natural size in px; its content then maps into the natural size by its `viewBox` and `preserveAspectRatio` as SVG defines.
  6. Elements `script`, `foreignObject` and `filter`, animation (the elements `animate`, `set`, `animateTransform`, `animateMotion`, `animateColor` and `discard`, and CSS `animation…` properties and `@keyframes` rules), the `filter` property (attribute or style), CSS `url(…)` with anything but `#id` (a `data:` URI is allowed only as an `image` element's reference), event-handler attributes (`on…`), `image` elements whose reference is a `data:` URI of anything but JPEG or PNG, and every reference to anything but the same document (`#…`) or a `data:` URI are ignored. (Filters and nested documents can make drawing take unbounded time.)
  7. When rasterized, each artwork is rasterized once. With its drawn rectangle `iw·k × ih·k` (from *Placement*) as `wi × hi` inches and `d = 600`, the image is `⌈wi·d⌉ × ⌈hi·d⌉` pixels; when that is more than 100,000,000 pixels, `d = √(100,000,000 / (wi·hi))` and the image is `⌊wi·d⌋ × ⌊hi·d⌋`. It shows the whole natural size stretched to the image, with transparent areas composited onto white, is embedded losslessly, and is drawn in place of the vector artwork at the same rectangle.
  8. **Checks** done by `inspect`, after the entities are expanded and before step 6 removes anything. An element is *in SVG* when its namespace is `http://www.w3.org/2000/svg`.
     - **Instances.** Every element counts 1. A `use` element in SVG whose reference (`href` without a namespace, else XLink `href`) is `#id` naming an element of the document counts 1 plus the instance count of that element (its own count, including everything inside it, with `use` elements inside counted the same way). Likewise every `url(#id)` naming an element of the document in the properties `fill`, `stroke`, `clip-path`, `mask`, `marker-start`, `marker-mid` and `marker-end` (as an attribute, or in a `style` attribute; each occurrence counts, so a reference given both ways counts twice) adds the instance count of that element to the element that has it; for `marker-mid` it is added once per vertex, counted as half the numbers in the element's `d` or `points` attribute (at least 1). A reference in a `style` element's rules adds it to every element the rule's selector matches: a selector list whose selectors are each a single type, class (`.c`), id (`#a`) or universal (`*`) selector matches as CSS says; any other selector counts as matching every element. The document's instance count is the root's. When it is over 100,000, or a `use` refers to itself or to an element that contains it, directly or through other `use` elements, the source gets `load_failed`. A `use` with any other reference counts 1. Implementations must compute this without expanding (count each element once and multiply), and without recursing once per level.
     - **Embedded images.** Each `data:` JPEG or PNG in an `image` element in any namespace (both its `href` without a namespace and its XLink `href` are checked) whose pixel size can be read must be within 50,000 px on each side and 400,000,000 px in all, and all of them together within 400,000,000 px; otherwise the source gets `load_failed`.
     - **Well-formed for drawing.** The source gets `load_failed` when two elements have the same `id`, when any element has an `xml:id` attribute, or when any single comment, CDATA section, processing instruction, or tag (from `<` to its `>`, attributes included) is longer than 8,000,000 bytes.
     - `warnings` holds `svg_text` when the document has a `text` element in SVG, and `svg_content_removed` when it has a `script`, `foreignObject`, `filter` or animation element in SVG, CSS animation, a CSS `url(…)` that isn't `#id`, a `filter` property, an `image` element in SVG with a `data:` reference that isn't JPEG or PNG, an attribute without a namespace whose name starts with `on` (ignoring ASCII case), or an `href` attribute (without a namespace, or in the XLink namespace) whose value, trimmed, starts neither with `#` nor with `data:` (ignoring ASCII case). It is left out when empty.
     - `imageDpi` is the lowest dpi of the *checked images* when the artwork is drawn at its natural size, and is left out when there are none. A checked image is an `image` element in SVG that has no ancestor `defs`, `symbol`, `pattern`, `mask`, `clipPath`, `marker` or `svg` element in SVG other than the root, whose reference (`href` without a namespace, else XLink `href`) is a `data:` URI with `;base64` before its comma whose decoded bytes are a JPEG or PNG image; its pixel size `(pw, ph)` is upright after its EXIF orientation. An image is not checked when any of the following can't be read.
     - The image's `width` and `height` are lengths (step 2) in px; when only one is given the other follows from `pw : ph`, and when neither is, they are `pw` and `ph`.
     - `det` is the product of the determinants of every transform in the `transform` attributes of the root, of every ancestor, and of the image itself (an absent attribute counts as 1): `matrix(a b c d e f)` → `a·d − b·c`; `scale(x)` → `x²`; `scale(x y)` → `x·y`; `translate`, `rotate` and `skewX`/`skewY` → 1. A transform list is transform functions separated by whitespace and/or a comma, each a name, optional whitespace, `(`, its numbers (step 2, without units) separated by whitespace and/or a comma, and `)`, with whitespace allowed around them: `matrix` takes 6 numbers, `translate` and `scale` 1 or 2, `rotate` 1 or 3, `skewX` and `skewY` 1. Any other value makes the image not checked, and so does `det = 0`.
     - The root's area factor `f`: with the natural size `(W, H)` in px and the viewBox width and height `(vw, vh)` (the natural size when it has none), `sx = W/vw`, `sy = H/vh`. When the root's `preserveAspectRatio`, split at whitespace with a leading `defer` left out, starts with `none`, `f = sx·sy`; otherwise, when it has the word `slice`, `f = max(sx, sy)²`; otherwise `f = min(sx, sy)²`.
     - The image's drawn area at the natural size is `A = width · height · |det| · f` px², and its dpi is `96 · √(pw · ph / A)`.
- An artwork that was laid out but whose source can no longer be read leaves its artwork boxes empty, and the result carries `load_failed` for it.
- The PDF MUST NOT contain JavaScript, launch actions, external references or embedded files.

### 9.1 Other output formats

The PDF above (`pdf`) is the print output. An implementation MAY also offer the formats below; when it does, they follow these rules. Each takes a resolution `dpi`, a whole number from 72 to 1200 (default 300).

- **`pdf-small`:** the same render, except that raster artwork (JPEG, PNG or HEIF) with more pixels than it needs is scaled down first. For one artwork with pixel size `(pw, ph)` (upright after its EXIF orientation, then turned by its effective turn, §6), each of its items needs the scale `s = max(bw·d / pw, bh·d / ph)`, where `(bw, bh)` is the item's artwork box (§7.5) in the artwork's own orientation (w and h swapped back for rotation 90) and `d = dpi / 25.4` px per mm; the artwork needs the largest `s` over its items. When that is below 1 / 1.1, the image is scaled to `round(pw·s) × round(ph·s)` pixels (upright), encoded as JPEG (as PNG when it has an alpha channel; quality is the implementation's choice), and used instead of the original only when it has fewer bytes (HEIF: always, since the PDF holds it decoded). Vector artwork, PDF and SVG artwork, the background and the marks are unchanged. This is the only case where the no-resampling rule does not hold.
- **`png`, `jpeg`, `tiff`:** one image per sheet, drawn from the `pdf` output at `dpi`: `round(W·dpi / 25.4) × round(H·dpi / 25.4)` pixels for a sheet of `W × H` mm (after orientation), sRGB, on white, with `dpi` recorded in the file. One sheet is written to the file as named; with several, sheet *n* goes to the name with `-n` before the extension (`sheets.png` → `sheets-1.png`, `sheets-2.png`, …).

## 10. CLI

Both CLIs implement the same grammar. The binary is `repeatcrop`; Homebrew also installs the alias `rnc`.

```
repeatcrop ART... [options] -o sheet.pdf
repeatcrop --project job.repeatcrop.json [options] -o sheet.pdf

  --sheet A4|210x297     --landscape       --margin 10     --gap 4[,4]   --no-center
  --size 85x55 | --per-sheet 8 [--max 85x55]
  --bleed 3 [--bleed-around] [--bleed-proportional]   --no-rotate   --fit cover|contain
  --turn 0|90|180|270    --no-auto-turn    --copies auto|fill|N
  --marks outer,inner|none   --mark-style item|edge   --mark-offset 2
  --mark-length 5   --cross-size 6   --mark-weight 0.25   --mark-color '#000'|auto
  --mark-outline          --background '#RRGGBB'|none
  --layout NAME          start from a layout preset (§11)
  --format pdf|pdf-small|png|jpeg|tiff   --dpi 300
  --layout-json          print the Layout as JSON instead of writing a PDF
  --marks-json           print the crop-mark segments as JSON
  --save-project FILE    write the effective project file
  --strict               treat warnings as errors
  --version | --help

repeatcrop presets list [sheets|artwork]
repeatcrop presets add sheet "My card stock" 230x330
repeatcrop presets add artwork "Round sticker 60" 60x60 [--bleed 2] [--bleed-around]
repeatcrop presets delete sheet|artwork NAME
repeatcrop presets hide|show sheet|artwork NAME
repeatcrop presets favorite|unfavorite sheet|artwork NAME
repeatcrop presets list layouts
repeatcrop presets add layout "Business cards" [layout options | --project FILE]
repeatcrop presets delete layout NAME
repeatcrop presets default layout NAME
repeatcrop presets export [FILE]
repeatcrop presets import FILE [--replace]
```

**Values**

- A length is a number with an optional unit: `mm` (default) or `in` (`3.5in`). A size is `WxH` with one optional unit for both (`85x55`, `3.5x2in`). `--sheet` and `--size` also take a preset name (§11), case-insensitive; the preset's name is stored as the `preset` label.
- `--gap X[,Y]`: one value sets both gaps.
- `--copies auto|fill|N`: a number N means `exact` with `n = N`.
- `--marks`: a comma list of `outer` and `inner`, or `none`. It replaces the enabled flags; the other mark options only change values.
- `--mark-color` and `--background`: `#RGB` or `#RRGGBB`, stored as `#RRGGBB`; `--mark-color auto` sets `auto`; `--background none` sets `null`.
- `--project` reads JSON or a package.
- `--fit` applies to every artwork, and so does `--turn 0|90|180|270` (sets `artwork[].turn`).
- `--no-auto-turn` sets `grid.autoTurn = false` (otherwise it stays as the project has it, `true` by default).
- `--size` sets `grid.sizing = fixed` and `grid.w × grid.h`. `--per-sheet N` sets `grid.perSheet = N` and `grid.sizing = fitN`; with `--max WxH`, `fitNMax` with `grid.w × grid.h` = the maximum. `--per-sheet` without `--max` takes `grid.w × grid.h` from the first artwork's natural size: its page size for vector artwork, its pixel size at 300 dpi for raster (`px × 25.4 / 300` mm). `--size` with `--per-sheet` is an error.
- `--bleed` sets `grid.bleed`, and `grid.bleedModel = around` with `--bleed-around`, else `inside`. `--bleed-proportional` sets `grid.bleedProportional = true` (otherwise it stays as the project has it, `false` by default).
- `--format` picks the output (§9.1; default `pdf`). `--dpi` sets its resolution (72–1200, default 300); it is ignored for `pdf`.

**Layouts:** `--layout NAME` applies that layout preset (§11) to the starting project (the defaults below, or the `--project` file) before the other options, so options still change single values. Without `--layout` the CLI never uses the default layout: the same command gives the same output on any machine.

**Defaults:** without `--project`, the project starts from these values, then the options apply: A4 portrait, margin 10, gaps 4 × 4, centered; grid `fixed` 85 × 55, `perSheet` 8, bleed 0 `inside`, rotate on, auto turn on; copies `auto`; outer marks on, `item` style, offset 2, length 5; inner marks off, size 6; weight 0.25 pt, `#000000`, no outline; no background; every artwork `cover`, turn 0, with no override and no own copies; `manual` null. With `--project`, the file's values are the start.

**Artwork:** `ART...` are image or PDF files, given in order, with ids `a1`, `a2`… and the file name as `name`. With `--project`, `ART...` is an error. PDF artwork uses page 1. Each file is inspected (§5) before layout; a file that cannot be read gets `load_failed`.

**Output**

- Without `--layout-json` or `--marks-json`, `-o FILE` is required and the output is written there in the `--format` (§9.1; images of several sheets go to the numbered names).
- `--layout-json` prints the `Layout` and `--marks-json` the marks (`{ "sheets": [ [ [x1, y1, x2, y2], … ], … ] }`, [`schemas/marks.schema.json`](schemas/marks.schema.json)) to stdout as JSON, instead of writing a PDF. Giving both, or either with `-o`, is an error.
- `--save-project FILE` also writes the effective project. When FILE ends in `.repeatcrop`, it is a package with every artwork embedded. Otherwise it is JSON, with artwork paths written relative to FILE's folder; an artwork outside that folder is an error (§13), so save the project next to the artwork or in a folder above it.
- Warnings go to stderr, one per line: `warning: CODE` or `warning: CODE (ARTWORK-ID)`. With `--strict`, any warning means nothing is written and the exit code is 1.
- Exit codes: 0 done, 1 warnings with `--strict`, 2 invalid input or failure (with a message on stderr).
- Output goes only to the `-o` path (or its numbered names for images), the `--save-project` path or stdout; the CLI never writes anywhere else except the presets store for `presets` commands.

**Presets commands:** `list` prints one preset per line, favorites first (in the order they were marked), then built-ins, then user presets, leaving out hidden ones: `NAME<TAB>WxH` in mm, then `<TAB>bleed B` and `<TAB>around` when set, then `<TAB>favorite` for a favorite. `favorite` marks any listed preset name as a favorite (at the end of the favorites); `unfavorite` removes the mark. `add` replaces a user preset of the same name. `delete` removes a user preset; deleting a built-in is an error (hide it instead). `hide` and `show` take any preset name. `list layouts` prints one layout per line, built-ins first, then user layouts: `NAME`, then `<TAB>default` for the default layout. `add layout NAME` saves a layout (§11) taken from §10 *Defaults* with the layout options given (the options that set sheet, spacing, grid, copies or marks; artwork and output options are errors), or from `--project FILE`; it replaces a user layout of the same name. `delete layout NAME` removes a user layout (a built-in is an error). `default layout NAME` makes NAME the default layout. `export` writes the presets file (user presets and hidden names; §11) to FILE or stdout. `import` merges a presets file (its presets replace user presets of the same name; hidden names are added) or, with `--replace`, replaces the store.

## 11. Presets module

Presets sit **outside the core**. The UI and the CLI turn a preset name into numbers before calling the core; the project stores the numbers and keeps the name only as the `preset` label. The core never sees a preset name, so the same project file gives the same PDF on any machine.

- **Presets file** ([`schemas/presets.schema.json`](schemas/presets.schema.json)): user sheet presets, user artwork presets (optionally with bleed and bleed model), hidden built-ins, and favorites.
- **Favorites:** names of sheet and artwork presets, built-in or user, in the order the user marked them, under `favorites`. Files written before 1.0 may have `favourites` instead: a reader takes it when `favorites` is absent, and writes `favorites` only. Lists show favorites first, in that order; a hidden preset is not listed even when it is a favorite. Deleting a user preset removes it from the favorites.
- **Built-in presets:** [`presets/builtin.json`](presets/builtin.json). Every implementation offers exactly this list, in this order. Built-in sheet presets carry a `group` for grouping lists: `paper` (home and office paper), `photo` (photo paper and postcards), `large` (large and print-shop sheets). User presets may leave it out; lists show them as the user's own. The CLI ignores groups.
- **Lookup:** case-insensitive; a user preset with a built-in's name wins; hidden presets are left out of lists but still resolve by name.
- **Operations:** `presets.list`, `presets.resolve`, `presets.save`, `presets.delete`, `presets.hide`, `presets.show`, `presets.favorite`, `presets.unfavorite`, `presets.saveLayout`, `presets.deleteLayout`, `presets.setDefaultLayout`, `presets.applyLayout`, `presets.newProject`, `presets.export`, `presets.import` (merge or replace; merging adds the file's favorites that are not already favorites, at the end).
- **Storage** is per platform and not specified: Mac preferences, browser storage. Only the file format is shared.
- **First use:** when the store has no `favorites` entry at all, an app MAY mark a few built-in sheet sizes for the user's region as favorites and save them, so its lists don't start empty. Once `favorites` exists (even empty) it is left alone. The CLI never does this.
- Sizes accepted: 1 mm to 5000 mm on each side.

**Layout presets** (normative):

1. A layout preset is a name and a `layout`: the project fields `sheet`, `spacing`, `grid`, `copies` and `marks`, each exactly as in §4 (with every rule and limit of §4 and §13). It holds no artwork, overrides, page groups or `manual`.
2. Built-in layouts are in `presets/builtin.json` (`layouts`). `Standard` holds the values of §10 *Defaults*. User layouts are in the presets file's `layouts`, at most 200. Lookup is case-insensitive and a user layout with a built-in's name wins, as for sizes. Built-in layouts can't be deleted or hidden.
3. `defaultLayout` names the layout new projects start from. When it is absent or names no layout, new projects start from `Standard`. Deleting the default layout removes `defaultLayout`.
4. **Save** (`presets.saveLayout(name, project)`): copies the five fields from the project (with page groups, from the project's own `grid` and `copies`; an app editing one page group may pass that group's grid and copies instead). It replaces a user layout of the same name.
5. **Apply** (`presets.applyLayout(project, layout)`): returns the project with `sheet`, `spacing`, `marks`, `grid` and `copies` replaced by the layout's, and `manual` set to `null` (placed items no longer fit). Artwork, artwork overrides and own copies, and page groups are kept. With page groups the project's own `grid` and `copies` are not used by `layout` (§4), so an app should tell the user that only the sheet, spacing and marks changed.
6. **New project** (`presets.newProject()`): the default layout applied to an empty project (§10 *Defaults* for everything a layout doesn't hold).
7. Export, import and merging treat layouts like sizes: merging replaces a user layout of the same name (case-insensitive) in its place, with the file's name, and adds the others at the end in the file's order; the file's `defaultLayout` is taken only when the store has none, or with `--replace`.
8. **First use:** when the store has no `layouts` entry and no `defaultLayout`, an app MAY save a layout named `Default` with its own starting values (for example the sheet size for the user's region, or the values of the settings it had before layouts) and make it the default. The CLI never does this.

**App preferences in the presets file:** `app` is an optional object with one object per app (`mac`, `web`, …) for that app's own preferences (display units, warning thresholds and the like). An app reads only its own key, validates it like any input (§13: unknown or invalid values are ignored, not trusted), and keeps the other apps' keys unchanged when it writes the file. Merging a file replaces each app's object that the file has and keeps the store's others; replacing takes the file's `app` as it is. Implementations other than that app ignore it. This lets one file carry everything an app calls its settings: export, import and sync of settings use the presets file.

## 12. Conformance

The [`fixtures/`](fixtures/) folder holds one folder per case:

| File | Content |
| --- | --- |
| `project.json` | the input project |
| `artwork.json` | `ArtworkInfo[]` for every artwork in the project, except one the case expects to get `load_failed` |
| `expected-layout.json` | the expected `Layout` |
| `expected-marks.json` | optional: expected segments per sheet |
| `README.md` | one paragraph: what the case covers and how the numbers were derived |

[`fixtures/svg-natural-size.json`](fixtures/svg-natural-size.json) lists SVG documents with their expected natural size in mm (`null` for `load_failed`); an implementation's inspect must match each within 0.01 mm. [`fixtures/svg-checks.json`](fixtures/svg-checks.json) lists SVG documents with their expected `warnings` (order ignored, `[]` for none) and `imageDpi` (`null` for none), which must match within 0.01.

[`formats/cases.json`](formats/cases.json) lists §9.1 cases: image sizes for a sheet at a dpi, and the `pdf-small` scale for an artwork of pixel size `px` whose items have the artwork boxes `boxes` (in mm, already in the artwork's own orientation); an implementation that offers a format must match its cases (pixel sizes exactly, the scale within 0.001, and whether the image is scaled at all).

[`packages/`](packages/) holds project packages (§4), each to be opened or refused as [`packages/cases.json`](packages/cases.json) says; an opened package's artwork bytes must match the listed SHA-256.

An implementation conforms when, for every fixture:

- the number of sheets and items per sheet match, item order included;
- every item's `artwork`, `rotation` and `autoTurned` match (an absent `autoTurned` counts as `false`) and `x, y, w, h, bleed, bleedY` match within 0.01 mm (an absent `bleedY` counts as `bleed`);
- every sheet's `group` matches (both absent, or equal);
- warnings match by code and artwork, order ignored;
- marks match as an unordered set of segments, each compared in either direction within 0.01 mm;
- every case in `svg-natural-size.json` and `svg-checks.json` matches, for an implementation that accepts SVG artwork (see §13);
- every case in `artwork-formats.json` is told apart as listed (a format the implementation doesn't accept counts as `null`);
- every package in `packages/` is opened or refused as listed;
- every case in `formats/cases.json` matches, for the formats it offers.

Both CLIs expose `--layout-json` and `--marks-json` so the suite can run against them headlessly; the web implementation runs the same fixtures through its core in its test runner.

## 13. Security requirements

All implementations MUST:

- Treat every input file (images, including HEIF, PDFs, SVGs, project files, presets files) as untrusted. Parse with platform decoders or well-maintained libraries; never load external XML entities or DTDs; enforce limits: 200 MB per file and 20 MB per SVG, the package rules of §4, 50,000 × 50,000 px per image and 400,000,000 px in all (width × height; an SVG's natural size counts in px), 500 pages per PDF, 1,000,000 characters of entity expansion per SVG and entity references nested at most 64 deep (§9 step 1), SVG elements nested at most 1,000 deep (deeper documents get `load_failed`; implementations must check this without recursing once per level), at most 100,000 element instances per SVG once every `use` is expanded (see §9 step 8), and images embedded in an SVG (`data:` JPEG or PNG) within the same per-image limits, at most 400,000,000 px together.
- Project limits, checked by `validate` (§5) so `layout` never loops or allocates without bound: lengths (margin, gaps, bleed, mark offset, length and cross size) from 0 to 5,000 mm and manual positions from −5,000 to 5,000 mm; artwork and page group names without control characters; at most 1,000 artworks; `perSheet`, `copies.n`, an override's `qty` and an artwork's own `copies` at most 5,000; `manual.sheets` at most 5,000; at most 100 page groups; artwork names at most 256 characters and page group names at most 80. The automatic mark color samples at least 2 pixels per mm (§9) but at most 64,000,000 pixels per sheet, lowering the density for very large sheets.
- **Formats and limits are the most an implementation must handle.** An implementation MAY accept only JPEG, PNG and PDF artwork; HEIF and SVG artwork it doesn't accept then gets `load_failed` (§5), and it should say why (for example, "SVG isn't supported here" or "HEIC isn't supported here: export it as JPEG"). An implementation MAY also set lower limits than those above (a smaller file size, fewer pixels or pages, fewer artworks per project), and refuses input over its own limits the same way, telling the user the limit. Projects stay the same on every implementation; only what a given implementation can open differs.
- Bound the cost of drawing. Input within every limit above can still be slow to draw (forms in a PDF that draw each other many times, very large content streams, heavy SVGs repeated thousands of times). Implementations MUST keep a slow drawing from hanging their interface and SHOULD read and test-draw each artwork apart from it (a worker, a helper process), with a time and memory budget. Artwork that exceeds the budget, or whose reading fails there, is refused like unreadable artwork: `load_failed` (§5). Budgets are the implementation's choice; they MUST accept ordinary artwork within the limits above.
- Never execute scripts from inputs: SVG `<script>`, `<foreignObject>`, event handlers and external references are ignored (§9); PDF actions and JavaScript are ignored.
- Never fetch network resources referenced by inputs.
- Resolve `source.path` relative to the project file and refuse paths that escape its folder (`..`, absolute paths) unless the user opened that file explicitly.
- Make no network connections of their own, except the web app loading its own static assets and, optionally, a visit counter: at most one request per page load to one counting service, carrying no cookies and nothing from the user's artwork, projects, settings or file names. Artwork and projects never leave the user's device.
- Write output only where the user chose.

## 14. Not in v1

Color management and CMYK conversion, spot colors, registration black, booklets and signatures, duplex, die lines, mixed orientations inside one artwork's run, filling leftover strips with rotated copies, mirrored or stretched bleed for artwork without bleed, cutting-machine registration marks (Silhouette, Cricut).
