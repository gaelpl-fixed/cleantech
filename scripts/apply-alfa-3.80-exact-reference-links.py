#!/usr/bin/env python3
from pathlib import Path
import json, re, sys

app = Path(sys.argv[1])
assets = app / "app/src/main/assets"
manifest_path = assets / "reference_images_manifest.json"
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
models = json.loads((assets / "expanded_manufacturer_models.json").read_text(encoding="utf-8"))["models"]
parts = json.loads((assets / "machine_parts_index.json").read_text(encoding="utf-8"))["models"]
schematics = json.loads((assets / "machine_schematic_index.json").read_text(encoding="utf-8"))["models"]

# Each bundled photograph must point to one exact catalogue identity and matching
# parts/schematic rows. A coincidental ID in only one auxiliary index is insufficient.
catalog = {}
for row in models:
    identity = row.get("catalog_identity")
    if identity:
        if identity in catalog:
            raise SystemExit(f"ALFA 3.80: duplicate canonical catalogue identity: {identity}")
        catalog[identity] = row
parts_by_id = {row.get("machine_id"): row for row in parts}
schematics_by_id = {row.get("catalog_identity"): row for row in schematics}
if len(parts_by_id) != len(parts):
    raise SystemExit("ALFA 3.80: duplicate machine_id in parts index")
if len(schematics_by_id) != len(schematics):
    raise SystemExit("ALFA 3.80: duplicate catalog_identity in schematic index")

images = manifest.get("images", [])
if not images:
    raise SystemExit("ALFA 3.80: no bundled reference images")
for item in images:
    identity = item.get("machine_id")
    model = catalog.get(identity)
    part = parts_by_id.get(identity)
    schematic = schematics_by_id.get(identity)
    if not model or not part or not schematic:
        raise SystemExit(f"ALFA 3.80: image {item.get('file')} has no complete model/parts/schematic link: {identity}")
    expected = (item.get("brand", "").casefold(), item.get("model", "").casefold())
    for source_name, row in (("catalogue", model), ("parts", part), ("schematics", schematic)):
        actual = (row.get("brand", "").casefold(), row.get("model", "").casefold())
        if actual != expected:
            raise SystemExit(f"ALFA 3.80: {source_name} model mismatch for image {identity}: {actual} != {expected}")

manifest["dataset_version"] = "2026-12-09-alpha-3.80"
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
build_file = app / "app/build.gradle.kts"
build = build_file.read_text(encoding="utf-8")
build, n_code = re.subn(r"versionCode\\s*=\\s*\\d+", "versionCode = 111", build, count=1)
build, n_name = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.80.0-alpha"', build, count=1)
if n_code != 1 or n_name != 1:
    raise SystemExit("ALFA 3.80: version metadata not found")
build_file.write_text(build, encoding="utf-8")
print(f"ALFA 3.80 applied: {len(images)} bundled image-to-model-to-parts-to-schematic relationships checked; version 111.")
