#!/usr/bin/env python3
from pathlib import Path
import json, re, sys, xml.etree.ElementTree as ET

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
assert len(ids) == len(set(ids)) == 202, f"model identity count/uniqueness: {len(ids)}"
assert [x["machine_id"] for x in parts] == ids, "parts index does not exactly follow model catalogue"
assert [x["catalog_identity"] for x in schematics] == ids, "schematic index does not exactly follow model catalogue"
assert len({x["machine_id"] for x in parts}) == len(parts), "duplicate parts machine_id"
assert len({x["catalog_identity"] for x in schematics}) == len(schematics), "duplicate schematic identity"

def one(rows, predicate, label):
    found = [x for x in rows if predicate(x)]
    assert len(found) == 1, f"{label}: expected exactly one, found {len(found)}"
    return found[0]

standard = one(numatic, lambda x: x["brand"].casefold() == "numatic" and re.sub(r"\\s+", "", x["model"]).casefold() == "nuc244nx", "standard NUC 244NX")
rc = one(numatic, lambda x: x["brand"].casefold() == "numatic" and re.sub(r"[\\s-]+", "", x["model"]).casefold() in ("244nxrc", "nuc244nxrc"), "NUC 244NX-RC")
assert standard["model"] == "NUC 244NX" and rc["model"] == "244NX-RC"
standard_id = slug(standard["brand"] + " " + standard["model"])
rc_id = slug(rc["brand"] + " " + rc["model"])
assert standard_id != rc_id
parts_by_id = {x["machine_id"]: x for x in parts}
schematics_by_id = {x["catalog_identity"]: x for x in schematics}
assert len(parts_by_id[standard_id].get("verified_oem_parts", [])) >= 60
assert len(parts_by_id[rc_id].get("verified_oem_parts", [])) >= 40
for part in parts_by_id[rc_id]["verified_oem_parts"]:
    assert "244NX-RC" in part.get("fitment_models", []), part.get("part_number")
assert any("/nuc244nx/" in u.casefold() for u in schematics_by_id[standard_id].get("official_document_urls", []))
assert any("/nuc244nx-rc/" in u.casefold() for u in schematics_by_id[rc_id].get("official_document_urls", []))

main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
selector_tokens = [
    "canonicalMachineCatalog(bundledMachineCatalog + machineRows.map { it.toModel() })",
    "val identificationTree = canonicalMachineCatalog(machineCatalog + standardNuc244Nx)",
    "canonicalMachineCatalog(machineCatalog).forEach { machine ->",
    "canonicalMachineCatalog(machineCatalog).forEach { item ->",
    "val machineOptions = canonicalMachineCatalog(machineCatalog).sortedWith",
]
for token in selector_tokens:
    assert token in main, "selector bypasses canonical catalogue: " + token
for token in ("reference_images_manifest.json", "machine-reference-bundled", "MachineImageReferenceEntity"):
    assert token in main, "offline image seeding code missing: " + token

manifest_path = assets / "reference_images_manifest.json"
manifest = read("reference_images_manifest.json")
assert manifest.get("images"), "no offline reference images are bundled"
assert len({x["file"] for x in manifest["images"]}) == len(manifest["images"])
for item in manifest["images"]:
    image_path = assets / "reference-images" / item["file"]
    data = image_path.read_bytes()
    import hashlib
    assert len(data) == item["bytes"] and hashlib.sha256(data).hexdigest() == item["sha256"]
    assert item["machine_id"] in parts_by_id and item["machine_id"] in schematics_by_id

build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 113" in build and 'versionName = "3.82.0-alpha"' in build
ET.parse(app / "app/src/main/AndroidManifest.xml")
print(f"ALFA 3.82 VALIDATION PASSED: {len(models)} unique models; {len(parts)} parts rows and {len(schematics)} schematic rows in exact catalogue order; scan/machines/parts/schematics use one canonical selector; standard NUC and RC remain distinct; {len(manifest['images'])} bundled reference images have valid hashes and complete model/parts/schematic links; offline image seeding path and Android manifest checked; version 113.")
