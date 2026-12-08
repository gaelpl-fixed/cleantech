#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, re, sys

app = Path(sys.argv[1])
assets = app / "app/src/main/assets"
manifest_path = assets / "reference_images_manifest.json"
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
parts = json.loads((assets / "machine_parts_index.json").read_text(encoding="utf-8"))
schematics = json.loads((assets / "machine_schematic_index.json").read_text(encoding="utf-8"))
models = json.loads((assets / "expanded_manufacturer_models.json").read_text(encoding="utf-8"))
known_ids = {row.get("machine_id") for row in parts.get("models", [])}
known_ids.update(row.get("catalog_identity") for row in models.get("models", []))
images = manifest.get("images", [])
if not images:
    raise SystemExit("ALFA 3.79: no bundled reference images found")
seen = set()
for item in images:
    name = item.get("file", "")
    machine_id = item.get("machine_id", "")
    if not name or Path(name).name != name or name in seen:
        raise SystemExit(f"ALFA 3.79: invalid or duplicate image filename: {name!r}")
    seen.add(name)
    if machine_id not in known_ids:
        raise SystemExit(f"ALFA 3.79: orphan reference image machine_id: {machine_id}")
    path = assets / "reference-images" / name
    if not path.is_file():
        raise SystemExit(f"ALFA 3.79: missing bundled image: {path}")
    data = path.read_bytes()
    if len(data) < 50000 or len(data) != int(item.get("bytes", -1)):
        raise SystemExit(f"ALFA 3.79: invalid byte count for {name}")
    digest = hashlib.sha256(data).hexdigest()
    if digest != item.get("sha256"):
        raise SystemExit(f"ALFA 3.79: SHA-256 mismatch for {name}")
    if not (data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")):
        raise SystemExit(f"ALFA 3.79: file is not a complete JPEG: {name}")
    for field in ("brand", "model", "view", "license", "license_url", "author", "source_url"):
        if not str(item.get(field, "")).strip():
            raise SystemExit(f"ALFA 3.79: {name} is missing required provenance field {field}")
    if "creativecommons.org" not in item["license_url"]:
        raise SystemExit(f"ALFA 3.79: unrecognized license URL for {name}")
manifest["dataset_version"] = "2026-12-08-alpha-3.79"
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
build_file = app / "app/build.gradle.kts"
build = build_file.read_text(encoding="utf-8")
build, n_code = re.subn(r"versionCode\\s*=\\s*\\d+", "versionCode = 110", build, count=1)
build, n_name = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.79.0-alpha"', build, count=1)
if n_code != 1 or n_name != 1:
    raise SystemExit("ALFA 3.79: version metadata not found")
build_file.write_text(build, encoding="utf-8")
print(f"ALFA 3.79 applied: {len(images)} real bundled image assets re-indexed; provenance, machine links, JPEG signatures, byte sizes and SHA-256 checked; version 110.")
