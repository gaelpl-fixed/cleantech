#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, re, sys

app = Path(sys.argv[1])
assets = app / "app/src/main/assets"
manifest = json.loads((assets / "reference_images_manifest.json").read_text(encoding="utf-8"))
parts = json.loads((assets / "machine_parts_index.json").read_text(encoding="utf-8"))
models = json.loads((assets / "expanded_manufacturer_models.json").read_text(encoding="utf-8"))
known = {x.get("machine_id") for x in parts["models"]}
known.update(x.get("catalog_identity") for x in models["models"])
images = manifest["images"]
assert manifest["dataset_version"] == "2026-12-08-alpha-3.79"
assert len(images) >= 2
assert len({x["file"] for x in images}) == len(images)
for item in images:
    assert item["machine_id"] in known, item
    path = assets / "reference-images" / item["file"]
    data = path.read_bytes()
    assert len(data) == item["bytes"] and len(data) >= 50000, item["file"]
    assert hashlib.sha256(data).hexdigest() == item["sha256"], item["file"]
    assert data.startswith(b"\\xff\\xd8") and data.endswith(b"\\xff\\xd9"), item["file"]
    for field in ("brand", "model", "view", "license", "license_url", "author", "source_url"):
        assert str(item.get(field, "")).strip(), (item["file"], field)
build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert re.search(r"versionCode\\s*=\\s*110", build)
assert 'versionName = "3.79.0-alpha"' in build
print(f"ALFA 3.79 VALIDATION PASSED: {len(images)} bundled JPEGs; machine IDs exist; filenames unique; SHA-256, byte sizes, JPEG markers and attribution/license provenance valid; version 110.")
