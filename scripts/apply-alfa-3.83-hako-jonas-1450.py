#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, re, sys, time, urllib.error, urllib.request

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
assets = app / "app/src/main/assets"
def read(path):
    return json.loads(path.read_text(encoding="utf-8"))
def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

identity = "hako-jonas-1450"
model = {
    "brand": "Hako", "model": "Jonas 1450", "type": "Zamiatarka samojezdna",
    "product_type": "Ride-On Sweeper",
    "aliases": ["Jonas 1450", "Jonas 1450 V", "Hako Jonas 1450", "JONAS1450"],
    "visual_search_terms": ["Hako Jonas 1450 ride-on sweeper", "Hako Jonas 1450 rear view", "Hako Jonas 1450 side view", "Hako Jonas 1450 control panel"],
    "reference_image_queries": [{"view": "rear", "query": "Hako Jonas 1450 rear three-quarter view"}, {"view": "controls", "query": "Hako Jonas 1450 operator control panel"}],
    "technical_document_search": "Hako Jonas 1450 V spare parts catalogue exploded diagrams operator manual",
    "data_status": "Model zidentyfikowany w źródłach Hako/Commons; dostępna fotografia CC BY-SA 3.0. Części poniżej pochodzą z katalogu zamienników dla wariantu Jonas 1450 V; potwierdź wersję i datę produkcji przed zamówieniem.",
    "catalog_identity": identity,
    "schematic_search_terms": ["Hako Jonas 1450 V exploded spare parts catalogue", "Hako Jonas 1450 official service manual wiring diagram", "Hako Jonas 1450 sweeper parts breakdown"],
    "parts_search_terms": ["Hako Jonas 1450 V air filter primary safety dust filter reference 100SG2045 100SG2044 100SG2016", "Hako Jonas 1450 V brush hydraulic motor reference 100SG2034 100SG2055", "Hako Jonas 1450 V main and side sweeper brushes reference 100SG2137"]
}
source_url = "https://www.mixtcar.ru/upload/iblock/fa9/fa9d54a863d80ea35af1fe2c1d88d57a.pdf#page=140"
part_specs = [
    ("100SG2045", "Filtr powietrza – główny"),
    ("100SG2044", "Filtr powietrza – bezpieczeństwa"),
    ("100SG2016", "Filtr przeciwpyłowy"),
    ("100SG2034", "Hydromotor szczotki – prawy (01.04.1997–31.08.2001)"),
    ("100SG2055", "Hydromotor szczotki – prawy (od 01.09.2002)"),
    ("100SG2137", "Szczotka boczna zamiatarki, 330 mm")
]
parts_row = {
    "machine_id": identity, "brand": "Hako", "model": "Jonas 1450",
    "part_families": [
        {"category": name, "part_number": number, "fitment_status": "third-party-catalogue-listed",
         "verification_note": "Katalog zamienników Mixtcar, strona 140, przypisanie do Hako JONAS 1450 V. Nie jest to numer OEM Hako; sprawdź wariant i datę produkcji."}
        for number, name in part_specs
    ],
    "verified_replacement_parts": [
        {"part_number": number, "name": name, "fitment_models": ["JONAS 1450 V"],
         "source_url": source_url, "fitment_status": "third-party-catalogue-listed"}
        for number, name in part_specs
    ],
    "source_status": "third_party_replacement_catalogue_partial"
}
schematic_row = {
    "brand": "Hako", "model": "Jonas 1450", "catalog_identity": identity,
    "official_document_urls": [],
    "third_party_document_urls": [source_url, "https://www.sweeperland.com/wp-content/uploads/2020/06/PowerBoss-Sweepmaster-B1500-RH-Parts-Manual-6464-40.pdf#page=150"],
    "schematic_search_terms": ["Hako Jonas 1450 V exploded spare parts catalogue", "Hako Jonas 1450 electrical wiring diagram", "Hako Jonas 1450 hydraulic drive exploded assembly"],
    "parts_search_terms": ["Hako Jonas 1450 V replacement parts catalogue page 140", "Hako Jonas 1450 V filters hydromotor side brush"],
    "source_notes": "Nie dodano oficjalnego rysunku rozstrzelonego Hako. Katalog Mixtcar to katalog zamienników dla JONAS 1450 V (str. 140), nie pełny katalog OEM. Dokument Sweepmaster B1500 RH zawiera rysunek Jonas 1450E KUD i nie jest przypisany jako dokument kompatybilny z tym modelem."
}
for filename, row, key in (
    ("expanded_manufacturer_models.json", model, "catalog_identity"),
    ("machine_parts_index.json", parts_row, "machine_id"),
    ("machine_schematic_index.json", schematic_row, "catalog_identity")
):
    path = assets / filename
    data = read(path)
    if any(item.get(key) == identity for item in data["models"]):
        raise SystemExit(f"ALFA 3.83: duplicate {identity} in {filename}")
    data["models"].append(row)
    data["dataset_version"] = "2026-12-10-alpha-3.83"
    write(path, data)

image_url = "https://upload.wikimedia.org/wikipedia/commons/8/86/Hako_Jonas_1450_h.jpg"
image_path = assets / "reference-images/hako-jonas-1450-h.jpg"
image_path.parent.mkdir(parents=True, exist_ok=True)
request = urllib.request.Request(image_url, headers={"User-Agent": "AML-CleanTech/3.83 (offline repair reference app; contact: project-maintainer)"})
data = None
last_error = None
for attempt in range(7):
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            data = response.read()
        break
    except urllib.error.HTTPError as error:
        last_error = error
        if error.code not in (429, 500, 502, 503, 504) or attempt == 6:
            raise
        time.sleep(min(90, 8 * (2 ** attempt)))
    except (urllib.error.URLError, TimeoutError) as error:
        last_error = error
        if attempt == 6:
            raise
        time.sleep(min(90, 8 * (2 ** attempt)))
if data is None:
    raise SystemExit(f"ALFA 3.83: image download failed after retries: {last_error}")
if len(data) != 318566 or hashlib.sha1(data).hexdigest() != "169300738dd8475b0896c81cf0138db0b6d3400a":
    raise SystemExit("ALFA 3.83: Wikimedia image size/SHA-1 mismatch")
if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
    raise SystemExit("ALFA 3.83: Hako Jonas reference is not a complete JPEG")
image_path.write_bytes(data)
manifest_path = assets / "reference_images_manifest.json"
manifest = read(manifest_path)
if any(item.get("file") == image_path.name for item in manifest.get("images", [])):
    raise SystemExit("ALFA 3.83: Hako Jonas image already present in manifest")
manifest.setdefault("images", []).append({
    "file": image_path.name, "machine_id": identity, "brand": "Hako", "model": "Jonas 1450",
    "view": "rear three-quarter view", "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
    "source_url": "https://commons.wikimedia.org/wiki/File:Hako_Jonas_1450_h.jpg",
    "direct_file_url": image_url, "author": "Norbert Schnitzler", "license": "CC BY-SA 3.0",
    "license_url": "https://creativecommons.org/licenses/by-sa/3.0/", "changes": "No changes; original image bundled."
})
manifest["dataset_version"] = "2026-12-10-alpha-3.83"
write(manifest_path, manifest)
(assets / "reference-images/ATTRIBUTION-Hako-Jonas-1450.txt").write_text(
    "Hako Jonas 1450 reference photograph\nAuthor: Norbert Schnitzler\n"
    "Source: https://commons.wikimedia.org/wiki/File:Hako_Jonas_1450_h.jpg\n"
    "License: Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0)\n"
    "License text: https://creativecommons.org/licenses/by-sa/3.0/\n"
    "Changes: none; original file reproduced without modification.\n", encoding="utf-8"
)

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
