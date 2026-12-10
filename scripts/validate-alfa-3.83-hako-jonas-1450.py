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
ids = [slug(row["brand"] + " " + row["model"]) for row in models]
assert len(ids) == len(set(ids)) == 203, f"expected 203 unique models, got {len(ids)}"
assert ids[-1] == "hako-jonas-1450"
assert [row["machine_id"] for row in parts] == ids
assert [row["catalog_identity"] for row in schematics] == ids
model = next(row for row in expanded if row["catalog_identity"] == "hako-jonas-1450")
assert model["brand"] == "Hako" and model["model"] == "Jonas 1450"
assert "Jonas 1450 V" in model["aliases"]
part = next(row for row in parts if row["machine_id"] == "hako-jonas-1450")
assert len(part["part_families"]) >= 6
assert part["source_status"] == "third_party_replacement_catalogue_partial"
refs = {row["part_number"]: row for row in part["verified_replacement_parts"]}
assert set(refs) == {"100SG2045","100SG2044","100SG2016","100SG2034","100SG2055","100SG2137"}
assert all(row["fitment_models"] == ["JONAS 1450 V"] for row in refs.values())
assert all(row["fitment_status"] == "third-party-catalogue-listed" for row in refs.values())
assert all("mixtcar.ru" in row["source_url"] for row in refs.values())
assert not part.get("verified_oem_parts"), "aftermarket references must not be mislabeled as OEM"
schematic = next(row for row in schematics if row["catalog_identity"] == "hako-jonas-1450")
assert schematic["official_document_urls"] == []
assert any("mixtcar.ru" in url for url in schematic["third_party_document_urls"])
assert "Nie dodano oficjalnego rysunku rozstrzelonego Hako" in schematic["source_notes"]

manifest = read("reference_images_manifest.json")
matches = [row for row in manifest["images"] if row.get("machine_id") == "hako-jonas-1450"]
assert len(matches) == 1
image = matches[0]
path = assets / "reference-images" / image["file"]
data = path.read_bytes()
assert len(data) == 318566 == image["bytes"]
assert hashlib.sha1(data).hexdigest() == "169300738dd8475b0896c81cf0138db0b6d3400a"
assert hashlib.sha256(data).hexdigest() == image["sha256"]
assert data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")
assert image["license"] == "CC BY-SA 3.0"
assert image["author"] == "Norbert Schnitzler"
assert image["source_url"] == "https://commons.wikimedia.org/wiki/File:Hako_Jonas_1450_h.jpg"
assert (assets / "reference-images/ATTRIBUTION-Hako-Jonas-1450.txt").is_file()
for index in (parts, schematics):
    assert index[-1].get("machine_id", index[-1].get("catalog_identity")) == "hako-jonas-1450"

build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 114" in build and 'versionName = "3.83.0-alpha"' in build
ET.parse(app / "app/src/main/AndroidManifest.xml")
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
assert "reference_images_manifest.json" in main and "machine-reference-bundled" in main and "MachineImageReferenceEntity" in main
print("ALFA 3.83 VALIDATION PASSED: 203 unique models; Hako Jonas 1450 linked in exact machine/parts/schematic order; six third-party replacement refs explicitly limited to Jonas 1450 V and not mislabeled OEM; official exploded diagram not falsely claimed; exact Wikimedia image bytes/SHA-1/SHA-256/license/attribution verified; offline seeding path and Android manifest checked; version 114.")
