#!/usr/bin/env python3
"""Checks the spec repo: every JSON file parses, every fixture has its files,
and fixtures/presets validate against the schemas.

Uses the `jsonschema` package when installed (pip install jsonschema) for full
validation; without it, falls back to checking required keys only.
Exit code 0 = all good, 1 = problems found.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
problems = []


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as err:  # noqa: BLE001 - report any parse failure
        problems.append(f"{path.relative_to(ROOT)}: does not parse ({err})")
        return None


try:
    import jsonschema  # type: ignore
except ImportError:
    jsonschema = None


_registry = None


def registry():
    """Every schema by its $id, so one schema can refer to another."""
    global _registry
    if _registry is None:
        from referencing import Registry, Resource  # installed with jsonschema
        _registry = Registry().with_resources(
            (s["$id"], Resource.from_contents(s))
            for s in (load(p) for p in sorted((ROOT / "schemas").glob("*.json")))
            if s and "$id" in s
        )
    return _registry


def validate(instance, schema_name, where):
    schema = load(ROOT / "schemas" / schema_name)
    if instance is None or schema is None:
        return
    if jsonschema:
        validator = jsonschema.Draft202012Validator(schema, registry=registry())
        for err in validator.iter_errors(instance):
            path = "/".join(str(p) for p in err.absolute_path) or "(root)"
            problems.append(f"{where}: {path}: {err.message}")
    else:
        for key in schema.get("required", []):
            if key not in instance:
                problems.append(f"{where}: missing required key '{key}'")


for path in sorted(ROOT.rglob("*.json")):
    if ".git" not in path.parts:
        load(path)

validate(load(ROOT / "presets" / "builtin.json"), "presets.schema.json", "presets/builtin.json")

layout_cases = load(ROOT / "fixtures" / "layout-presets.json") or {}
for case in layout_cases.get("apply", []):
    validate(case["project"], "project.schema.json", f"layout-presets.json apply '{case['name']}' project")
    validate(case["expected"], "project.schema.json", f"layout-presets.json apply '{case['name']}' expected")
for case in layout_cases.get("defaultLayout", []) + layout_cases.get("merge", []):
    for key in ("store", "file"):
        if key in case:
            validate(case[key], "presets.schema.json", f"layout-presets.json '{case['name']}' {key}")

fixtures = sorted(p for p in (ROOT / "fixtures").iterdir() if p.is_dir())
for fx in fixtures:
    name = fx.name
    for required in ("project.json", "artwork.json", "expected-layout.json", "README.md"):
        if not (fx / required).exists():
            problems.append(f"fixtures/{name}: missing {required}")
    project = load(fx / "project.json") if (fx / "project.json").exists() else None
    validate(project, "project.schema.json", f"fixtures/{name}/project.json")
    if (fx / "expected-layout.json").exists():
        validate(load(fx / "expected-layout.json"), "layout.schema.json", f"fixtures/{name}/expected-layout.json")
    if (fx / "expected-marks.json").exists():
        validate(load(fx / "expected-marks.json"), "marks.schema.json", f"fixtures/{name}/expected-marks.json")
    if project and (fx / "artwork.json").exists():
        info = load(fx / "artwork.json") or []
        ids = {a["id"] for a in project.get("artwork", [])}
        have = {a.get("id") for a in info}
        # An artwork may be missing only when the case expects load_failed for it.
        expected = load(fx / "expected-layout.json") or {}
        failed = {w.get("artwork") for w in expected.get("warnings", []) if w.get("code") == "load_failed"}
        if ids - have - failed:
            problems.append(f"fixtures/{name}: artwork.json lacks {sorted(ids - have - failed)}")

svg_cases = load(ROOT / "fixtures" / "svg-natural-size.json") or []
for i, case in enumerate(svg_cases):
    size = case.get("size")
    ok = isinstance(case.get("name"), str) and isinstance(case.get("svg"), str) and (
        size is None or (isinstance(size, list) and len(size) == 2 and all(isinstance(v, (int, float)) and v > 0 for v in size)))
    if not ok:
        problems.append(f"fixtures/svg-natural-size.json: case {i} is malformed")

checks = load(ROOT / "fixtures" / "svg-checks.json") or []
codes = {"svg_text", "svg_content_removed"}
for i, case in enumerate(checks):
    dpi = case.get("imageDpi")
    w = case.get("warnings")
    ok = isinstance(case.get("name"), str) and isinstance(case.get("svg"), str) and isinstance(w, list) and set(w) <= codes and (
        dpi is None or (isinstance(dpi, (int, float)) and dpi > 0))
    if not ok:
        problems.append(f"fixtures/svg-checks.json: case {i} is malformed")

formats = load(ROOT / "fixtures" / "artwork-formats.json") or []
for i, case in enumerate(formats):
    ok = isinstance(case.get("name"), str) and (isinstance(case.get("hex"), str) != isinstance(case.get("text"), str)) and \
        case.get("format") in ("jpeg", "png", "heif", "pdf", "svg", None) and "format" in case
    if ok and "hex" in case:
        try:
            bytes.fromhex(case["hex"])
        except ValueError:
            ok = False
    if not ok:
        problems.append(f"fixtures/artwork-formats.json: case {i} is malformed")

pk = load(ROOT / "packages" / "cases.json") or {}
for case in pk.get("cases", []):
    if not (ROOT / "packages" / case.get("file", "")).exists() or not isinstance(case.get("ok"), bool):
        problems.append(f"packages/cases.json: bad case {case}")

mode = "full schema validation" if jsonschema else "required-keys check (install jsonschema for full validation)"
if problems:
    print(f"✗ {len(problems)} problem(s), {mode}:")
    for p in problems:
        print("  -", p)
    sys.exit(1)
print(f"✓ {len(fixtures)} fixtures and all JSON files OK ({mode})")

