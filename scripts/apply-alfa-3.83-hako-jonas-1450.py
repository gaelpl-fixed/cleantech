#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, re, sys, urllib.request, xml.etree.ElementTree as ET

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
assets = app / "app/src/main/assets"
def read(path):
    return json.loads(path.read_text(encoding="utf-8"))
def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

identity = "hako-jonas-1450"
source_files = {
    "expanded_manufacturer_models.json": repo / "data/expanded_manufacturer_models.json",
    "machine_parts_index.json": repo / "data/machine_parts_index.json",
    "machine_schematic_index.json": repo / "data/machine_schematic_index.json",
}
for filename, source_path in source_files.items():
    source = read(source_path)
    target_path = assets / filename
    target = read(target_path)
    key = "machine_id" if filename == "machine_parts_index.json" else "catalog_identity"
    matches = [row for row in source["models"] if row.get(key) == identity]
    if len(matches) != 1:
        raise SystemExit(f"ALFA 3.83: expected one {identity} source row in {filename}, got {len(matches)}")
    if any(row.get(key) == identity for row in target["models"]):
        raise SystemExit(f"ALFA 3.83: duplicate {identity} in app asset {filename}")
    target["models"].append(matches[0])
    target["dataset_version"] = "2026-12-10-alpha-3.83"
    write(target_path, target)

# Bundle an explicitly licensed, exact-model reference photo from Wikimedia Commons.
image_url = "https://upload.wikimedia.org/wikipedia/commons/8/86/Hako_Jonas_1450_h.jpg"
image_path = assets / "reference-images/hako-jonas-1450-h.jpg"
image_path.parent.mkdir(parents=True, exist_ok=True)
request = urllib.request.Request(image_url, headers={"User-Agent": "AML-CleanTech/3.83 (offline repair reference app)"})
with urllib.request.urlopen(request, timeout=45) as response:
    data = response.read()
if len(data) != 318566:
    raise SystemExit(f"ALFA 3.83: unexpected Hako Jonas image size {len(data)}")
if hashlib.sha1(data).hexdigest() != "169300738dd8475b0896c81cf0138db0b6d3400a":
    raise SystemExit("ALFA 3.83: Wikimedia image SHA-1 mismatch")
if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
    raise SystemExit("ALFA 3.83: Hako Jonas reference is not a complete JPEG")
image_path.write_bytes(data)

manifest_path = assets / "reference_images_manifest.json"
manifest = read(manifest_path)
if any(item.get("file") == image_path.name for item in manifest.get("images", [])):
    raise SystemExit("ALFA 3.83: Hako Jonas image already present in manifest")
manifest.setdefault("images", []).append({
    "file": image_path.name,
    "machine_id": identity,
    "brand": "Hako",
    "model": "Jonas 1450",
    "view": "rear three-quarter view",
    "bytes": len(data),
    "sha256": hashlib.sha256(data).hexdigest(),
    "source_url": "https://commons.wikimedia.org/wiki/File:Hako_Jonas_1450_h.jpg",
    "direct_file_url": image_url,
    "author": "Norbert Schnitzler",
    "license": "CC BY-SA 3.0",
    "license_url": "https://creativecommons.org/licenses/by-sa/3.0/",
    "changes": "No changes; original image bundled."
})
manifest["dataset_version"] = "2026-12-10-alpha-3.83"
write(manifest_path, manifest)
attribution = assets / "reference-images/ATTRIBUTION-Hako-Jonas-1450.txt"
attribution.write_text(
    "Hako Jonas 1450 reference photograph\n"
    "Author: Norbert Schnitzler\n"
    "Source: https://commons.wikimedia.org/wiki/File:Hako_Jonas_1450_h.jpg\n"
    "License: Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0)\n"
    "License text: https://creativecommons.org/licenses/by-sa/3.0/\n"
    "Changes: none; original file reproduced without modification.\n",
    encoding="utf-8"
)

# Keep the canonical machine list, parts list and schematic list in exact same order.
numatic = read(assets / "numatic_models.json")["models"]
expanded = read(assets / "expanded_manufacturer_models.json")["models"]
parts = read(assets / "machine_parts_index.json")["models"]
schematics = read(assets / "machine_schematic_index.json")["models"]
slug = lambda value: re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
ids = [slug(row["brand"] + " " + row["model"]) for row in numatic + expanded]
if len(ids) != len(set(ids)) or ids.count(identity) != 1:
    raise SystemExit("ALFA 3.83: model identities are not unique")
if [row["machine_id"] for row in parts] != ids:
    raise SystemExit("ALFA 3.83: parts index order/identity differs from machine catalogue")
if [row["catalog_identity"] for row in schematics] != ids:
    raise SystemExit("ALFA 3.83: schematic index order/identity differs from machine catalogue")

build_path = app / "app/build.gradle.kts"
build = build_path.read_text(encoding="utf-8")
build, n_code = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 114", build, count=1)
build, n_name = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.83.0-alpha"', build, count=1)
if n_code != 1 or n_name != 1:
    raise SystemExit("ALFA 3.83: version metadata not found")
build_path.write_text(build, encoding="utf-8")
print("ALFA 3.83 applied: Hako Jonas 1450 added to machine/parts/schematic indexes; 6 replacement-catalogue references and 1 licensed offline reference photo bundled; image attribution written; version 114.")
