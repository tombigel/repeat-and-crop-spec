# Repeat & Crop: API spec

**Fill a sheet with your artwork, add bleed and crop marks, export a print-ready PDF. Three clicks.**

This repository is the source of truth for Repeat & Crop. It holds the API specification, the JSON schemas, the built-in presets and the conformance fixtures. The apps implement it separately and share no code:

| Implementation | Repository |
| --- | --- |
| Mac app and `repeatcrop` CLI (Swift, MIT) | [tombigel/RepeatAndCrop](https://github.com/tombigel/RepeatAndCrop) |
| Web app (TypeScript) | private |

## What's here

| Path | What it is |
| --- | --- |
| [`SPEC.md`](SPEC.md) | The specification: concepts, project format, operations, normative layout and crop-mark algorithms, PDF output rules, CLI grammar, presets, conformance, security |
| [`schemas/`](schemas) | JSON Schemas (draft 2020-12) for the project file, the layout and marks outputs, and the presets file |
| [`presets/builtin.json`](presets/builtin.json) | The built-in sheet and artwork sizes every implementation offers |
| [`fixtures/`](fixtures) | Conformance cases: input project, artwork info, expected layout and marks |
| [`tools/check.py`](tools/check.py) | Validates the JSON, schemas and fixtures |

## Changing the spec

1. Change `SPEC.md`, the schemas and the fixtures together, in one pull request.
2. For a new fixture, include a README that shows how its numbers follow from the spec.
3. Run `python3 tools/check.py` (with `pip install jsonschema` for full validation).
4. After merging, the implementations update the `spec` submodule and follow.

## Using it from an implementation

Add this repository as a git submodule at `spec/`, pinned to a tag:

```bash
git submodule add https://github.com/tombigel/repeat-and-crop-spec.git spec
```

Run every folder in `spec/fixtures/` through your `layout` and `marks` operations and compare as described in SPEC.md §12.

## License

MIT. See [LICENSE](LICENSE).
