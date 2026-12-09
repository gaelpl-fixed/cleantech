#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, re, sys

app = Path(sys.argv[1])
assets = app / "app/src/main/assets"
manifest = json.loads((assets / "reference_images_manifest.json").read_text(encoding="utf-8"))
models = json.loads((assets / "expanded_manufacturer_models.json").read_text(encoding="utf-8"))["models"]
parts = json.loads((assets / "machine_parts_index.json").read_text(encoding="utf-8"))["models"]
schematics = json.loads((assets / "machine_schematic_index.json").read_text(encoding="utf-8"))["models"]
catalog = {x.get("catalog_identity"): x for x in models if x.get("catalog_identity")}
parts_by_id = {x.get("machine_id"): x for x in parts}
schematics_by_id = {x.get("catalog_identity"): x for x in schematics}
images = manifest["images"]
assert manifest["dataset_version"] == "2026-12-09-alpha-3.80"
assert images and len({x["file"] for x in images}) == len(images)
for item in images:
    identity = item["machine_id"]
    assert identity in catalog and identity in parts_by_id and identity in schematics_by_id, item
    expected = (item["brand"].casefold(), item["model"].casefold())
    for row in (catalog[identity], parts_by_id[identity], schematics_by_id[identity]):
        assert (row["brand"].casefold(), row["model"].casefold()) == expected, item
    path = assets / "reference-images" / item["file"]
    data = path.read_bytes()
    assert len(data) == item["bytes"] and len(data) >= 50000
    assert hashlib.sha256(data).hexdigest() == item["sha256"]
    assert data.startswith(b"\\xff\\xd8") and data.endswith(b"\\xff\\xd9")
    for field in ("view", "license", "license_url", "author", "source_url"):
        assert str(item.get(field, "")).strip(), (item["file"], field)
    assert "creativecommons.org" in item["license_url"]
build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert re.search(r"versionCode\\s*=\\s*111", build)
assert 'versionName = "3.80.0-alpha"' in build
print(f"ALFA 3.80 VALIDATION PASSED: {len(images)} real offline JPEGs; exact brand/model identity agrees across model, parts and schematic indexes; file size, JPEG markers, SHA-256 and CC attribution valid; version 111.")
