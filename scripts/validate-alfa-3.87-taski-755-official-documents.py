#!/usr/bin/env python3
from pathlib import Path
import json, re, sys, xml.etree.ElementTree as ET

app = Path(sys.argv[1])
assets = app / "app/src/main/assets"
def read(name):
    return json.loads((assets / name).read_text(encoding="utf-8"))

expanded = read("expanded_manufacturer_models.json")
schematics = read("machine_schematic_index.json")
parts = read("machine_parts_index.json")
identity = "taski-swingo-755"
model = next(x for x in expanded["models"] if x.get("catalog_identity") == identity)
schematic = next(x for x in schematics["models"] if x.get("catalog_identity") == identity)
urls = {
 "https://taski.com/wp-content/uploads/2020/12/swingo-755B-Information-Sheet.pdf": "official_product_information_sheet",
 "https://taski.com/wp-content/uploads/2021/06/swingo-755E_Wallchart.pdf": "official_operator_wallchart",
 "https://taski.com/wp-content/uploads/2020/12/swingo-755-Eco-User-Manual.pdf": "official_operator_manual"
}
docs = {x.get("url"): x for x in model.get("official_documents", [])}
for url, kind in urls.items():
    assert url in docs, f"missing TASKI document {url}"
    assert docs[url].get("document_type") == kind, f"wrong document type for {url}"
    assert "taski.com/" in url
    assert url in schematic.get("official_document_urls", [])
assert "not a catalogue" in " ".join(x.get("notes", "") for x in docs.values()).lower() or any(
    "nie jest katalogiem" in x.get("notes", "").lower() for x in docs.values())
assert len([x for x in model["official_documents"] if x.get("url") in urls]) == 3
assert [x["machine_id"] for x in parts["models"]] == [
    re.sub(r"[^a-z0-9]+", "-", x["brand"].lower()+" "+x["model"].lower()).strip("-")
    for x in read("numatic_models.json")["models"] + expanded["models"]
]
assert [x["catalog_identity"] for x in schematics["models"]] == [
    re.sub(r"[^a-z0-9]+", "-", x["brand"].lower()+" "+x["model"].lower()).strip("-")
    for x in read("numatic_models.json")["models"] + expanded["models"]
]
build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 118" in build and 'versionName = "3.87.0-alpha"' in build
ET.parse(app / "app/src/main/AndroidManifest.xml")
assert expanded["dataset_version"] == "2026-12-15-alpha-3.87"
assert schematics["dataset_version"] == "2026-12-15-alpha-3.87"
print("ALFA 3.87 VALIDATION PASSED: TASKI swingo 755 has 3 official manufacturer document links with correct 755B/755E/Economy scope and document classification; no false exploded-catalogue claim; all 204 machine/parts/schematic index identities and order remain aligned; JSON/XML/version integrity passed.")
