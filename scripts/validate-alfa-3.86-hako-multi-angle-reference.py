#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, re, sys, xml.etree.ElementTree as ET

app = Path(sys.argv[1])
assets = app / "app/src/main/assets"
def read(name): return json.loads((assets / name).read_text(encoding="utf-8"))
def slug(v): return re.sub(r"[^a-z0-9]+", "-", v.lower()).strip("-")

numatic = read("numatic_models.json")["models"]
expanded = read("expanded_manufacturer_models.json")["models"]
parts = read("machine_parts_index.json")["models"]
schematics = read("machine_schematic_index.json")["models"]
models = numatic + expanded
ids = [slug(x["brand"] + " " + x["model"]) for x in models]
assert len(ids) == len(set(ids)) == 204
assert [x["machine_id"] for x in parts] == ids
assert [x["catalog_identity"] for x in schematics] == ids
hako = next(x for x in expanded if x.get("catalog_identity") == "hako-jonas-1450")
assert hako["brand"] == "Hako" and hako["model"] == "Jonas 1450"
manifest = read("reference_images_manifest.json")
images = [x for x in manifest["images"] if x.get("machine_id") == "hako-jonas-1450"]
assert len(images) == 3, f"expected 3 Hako Jonas 1450 views, got {len(images)}"
expected = {
    "hako-jonas-1450-h.jpg": ("https://commons.wikimedia.org/wiki/File:Hako_Jonas_1450_h.jpg", "rear three-quarter view"),
    "hako-jonas-1450-i.jpg": ("https://commons.wikimedia.org/wiki/File:Hako_Jonas_1450_i.jpg", "side three-quarter view"),
    "hako-jonas-1450-v.jpg": ("https://commons.wikimedia.org/wiki/File:Hako_Jonas_1450_v.jpg", "front three-quarter view")
}
assert {x["file"] for x in images} == set(expected)
for entry in images:
    assert entry["machine_id"] == "hako-jonas-1450"
    assert entry["brand"] == "Hako" and entry["model"] == "Jonas 1450"
    assert entry["source_url"] == expected[entry["file"]][0]
    assert entry["author"] == "Norbert Schnitzler" and entry["license"] == "CC BY-SA 3.0"
    path = assets / "reference-images" / entry["file"]
    data = path.read_bytes()
    assert len(data) == entry["bytes"] and hashlib.sha256(data).hexdigest() == entry["sha256"]
    assert data.startswith(b"\\xff\\xd8") and data.endswith(b"\\xff\\xd9")
assert (assets / "reference-images/ATTRIBUTION-Hako-Jonas-1450.txt").is_file()
build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 117" in build and 'versionName = "3.86.0-alpha"' in build
ET.parse(app / "app/src/main/AndroidManifest.xml")
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
assert "reference_images_manifest.json" in main and "machine-reference-bundled" in main and "MachineImageReferenceEntity" in main
print("ALFA 3.86 VALIDATION PASSED: 204 unique models; machine/parts/schematic index order unchanged; Hako Jonas 1450 has 3 exact-model offline reference views; all JPEG signatures, byte counts, SHA-256, Commons source, CC BY-SA 3.0 attribution and shared offline seeding verified; version 117.")
