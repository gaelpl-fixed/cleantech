#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, re, sys, xml.etree.ElementTree as ET

app = Path(sys.argv[1])
assets = app / "app/src/main/assets"
def read(name):
    return json.loads((assets / name).read_text(encoding="utf-8"))
def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")

numatic = read("numatic_models.json")["models"]
expanded = read("expanded_manufacturer_models.json")["models"]
parts = read("machine_parts_index.json")["models"]
schematics = read("machine_schematic_index.json")["models"]
models = numatic + expanded
ids = [slug(x["brand"] + " " + x["model"]) for x in models]
assert len(ids) == len(set(ids)) == 204, f"expected 204 unique models, got {len(ids)}"
assert ids[-1] == "tennant-t5"
assert [x["machine_id"] for x in parts] == ids
assert [x["catalog_identity"] for x in schematics] == ids
model = next(x for x in expanded if x["catalog_identity"] == "tennant-t5")
assert model["brand"] == "Tennant" and model["model"] == "T5"
assert "T500" not in model["aliases"]
manual = "https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/T5/operator-parts-manual/9002329.pdf"
assert any(x["url"] == manual and x["document_type"] == "official_oem_parts_manual_and_exploded_drawings" for x in model["official_documents"])
part = next(x for x in parts if x["machine_id"] == "tennant-t5")
numbers = {x["part_number"]: x for x in part["verified_oem_parts"]}
expected = {"9002562","1073334","130487","100038","1011093","30406","08712","9002565","1024112","1220203","1220204","1220205","9002566","1024868","1028723","1023809"}
assert set(numbers) == expected
assert all(x["fitment_models"] == ["T5"] for x in numbers.values())
assert all(x["fitment_status"] == "manufacturer-listed" and x["source_url"] == manual for x in numbers.values())
assert not part.get("verified_replacement_parts"), "T5 OEM entries must not be mixed with aftermarket entries"
schematic = next(x for x in schematics if x["catalog_identity"] == "tennant-t5")
assert manual in schematic["official_document_urls"]
assert "rysunki rozstrzelone" in schematic["source_notes"]
manifest = read("reference_images_manifest.json")
images = [x for x in manifest["images"] if x.get("machine_id") == "tennant-t5"]
assert len(images) == 1
entry = images[0]
path = assets / "reference-images" / entry["file"]
data = path.read_bytes()
assert len(data) == entry["bytes"] and hashlib.sha256(data).hexdigest() == entry["sha256"]
assert data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")
assert entry["author"] == "Z22" and entry["license"] == "CC BY-SA 4.0"
assert entry["source_url"] == "https://commons.wikimedia.org/wiki/File:Floor_scrubbers.jpg"
assert "cropped" in entry["changes"].lower()
assert (assets / "reference-images/ATTRIBUTION-Tennant-T5.txt").is_file()
build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 115" in build and 'versionName = "3.84.0-alpha"' in build
ET.parse(app / "app/src/main/AndroidManifest.xml")
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
assert "reference_images_manifest.json" in main and "machine-reference-bundled" in main and "MachineImageReferenceEntity" in main
print("ALFA 3.84 VALIDATION PASSED: 204 unique models; Tennant T5 has exact machine/parts/schematic index links; 16 OEM part numbers from Tennant 9002329; T5 manual indexed as official exploded-parts reference; CC BY-SA 4.0 photo crop has verified source attribution and SHA-256; offline image seeding path, Android manifest and version 115 checked.")
