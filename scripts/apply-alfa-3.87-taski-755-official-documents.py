#!/usr/bin/env python3
from pathlib import Path
import json, re, sys, xml.etree.ElementTree as ET

app = Path(sys.argv[1])
assets = app / "app/src/main/assets"

def read(name):
    return json.loads((assets / name).read_text(encoding="utf-8"))

def write(name, obj):
    (assets / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

identity = "taski-swingo-755"
expanded = read("expanded_manufacturer_models.json")
schematics = read("machine_schematic_index.json")
model = next((x for x in expanded["models"] if x.get("catalog_identity") == identity), None)
schematic = next((x for x in schematics["models"] if x.get("catalog_identity") == identity), None)
if model is None or schematic is None:
    raise SystemExit("ALFA 3.87: TASKI swingo 755 missing from model/schematic catalogue.")

docs = [
    {
        "title": "TASKI swingo 755 B – official product information sheet (09/2020)",
        "url": "https://taski.com/wp-content/uploads/2020/12/swingo-755B-Information-Sheet.pdf",
        "document_type": "official_product_information_sheet",
        "source_status": "Official TASKI/Diversey PDF; 2 pages; identifies 755 B, technical data, article codes and listed accessories.",
        "notes": "Karta produktu, nie katalog rozstrzelony ani pełny wykaz części. Numery akcesoriów nie oznaczają automatycznie zgodności wszystkich wariantów."
    },
    {
        "title": "TASKI swingo 755 E – official operating wallchart (06/2021)",
        "url": "https://taski.com/wp-content/uploads/2021/06/swingo-755E_Wallchart.pdf",
        "document_type": "official_operator_wallchart",
        "source_status": "Official TASKI/Diversey one-page operator wallchart for swingo 755 E.",
        "notes": "Instrukcja przygotowania, obsługi i konserwacji wariantu 755 E; nie jest katalogiem części ani schematem rozstrzelonym."
    },
    {
        "title": "TASKI swingo 755 B/855 B Economy – official user manual",
        "url": "https://taski.com/wp-content/uploads/2020/12/swingo-755-Eco-User-Manual.pdf",
        "document_type": "official_operator_manual",
        "source_status": "Official TASKI/Diversey-hosted multi-language operator manual; covers swingo 755B/855B Economy.",
        "notes": "Zakres obejmuje wskazane warianty Economy; nie przypisywać automatycznie do 755E, 755B Power ani innych wersji bez sprawdzenia tabliczki i konfiguracji."
    }
]
model.setdefault("official_documents", [])
for doc in docs:
    if not any(x.get("url") == doc["url"] for x in model["official_documents"]):
        model["official_documents"].append(doc)
model["schematic_search_terms"] = list(dict.fromkeys(model.get("schematic_search_terms", []) + [
    "TASKI swingo 755 B official service manual wiring diagram",
    "TASKI swingo 755 E official operator wallchart maintenance",
    "TASKI swingo 755 B official product information sheet 2020"
]))
model["parts_search_terms"] = list(dict.fromkeys(model.get("parts_search_terms", []) + [
    "TASKI swingo 755 B official accessory article codes 7524165 8504750 8504800",
    "TASKI swingo 755 E official manual variant-specific service parts"
]))
schematic["official_document_urls"] = list(dict.fromkeys(
    schematic.get("official_document_urls", []) + [x["url"] for x in docs]
))
schematic["source_notes"] = (schematic.get("source_notes", "").rstrip() +
    " Official TASKI 755 B product sheet, 755 E operator wallchart and 755B/855B Economy operator manual are indexed separately by document type; none is represented as an exploded parts catalogue.")
expanded["dataset_version"] = "2026-12-15-alpha-3.87"
schematics["dataset_version"] = "2026-12-15-alpha-3.87"
write("expanded_manufacturer_models.json", expanded)
write("machine_schematic_index.json", schematics)

build_path = app / "app/build.gradle.kts"
build = build_path.read_text(encoding="utf-8")
build, n1 = re.subn(r"versionCode\\s*=\\s*\\d+", "versionCode = 118", build, count=1)
build, n2 = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.87.0-alpha"', build, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit("ALFA 3.87: version metadata update failed.")
build_path.write_text(build, encoding="utf-8")
ET.parse(app / "app/src/main/AndroidManifest.xml")
print("ALFA 3.87 applied: three official TASKI swingo 755 documents indexed with exact variant scope and correct document types; no operator document mislabeled as exploded parts catalogue; version 118.")
