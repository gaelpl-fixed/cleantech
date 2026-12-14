#!/usr/bin/env python3
from pathlib import Path
import copy, hashlib, json, re, shutil, sys, time, urllib.error, urllib.request
from PIL import Image

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
assets = app / "app/src/main/assets"

def read(name):
    return json.loads((assets / name).read_text(encoding="utf-8"))

def write(name, obj):
    (assets / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")

identity = "tennant-t5"
manual = "https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/T5/operator-parts-manual/9002329.pdf"
product = "https://www.tennantco.com/en_eu/online-parts-catalog.html"
models_numatic = read("numatic_models.json")
expanded = read("expanded_manufacturer_models.json")
parts = read("machine_parts_index.json")
schematics = read("machine_schematic_index.json")
all_models = models_numatic["models"] + expanded["models"]
if any(slug(x["brand"] + " " + x["model"]) == identity for x in all_models):
    raise SystemExit("ALFA 3.84: Tennant T5 already exists; refusing duplicate model.")

template = next((x for x in expanded["models"] if x.get("brand", "").casefold() == "tennant" and x.get("model", "").casefold() == "t300"), None)
if template is None:
    raise SystemExit("ALFA 3.84: no Tennant T300 template found; refusing unsafe model creation.")
model = copy.deepcopy(template)
model.update({
    "model": "T5",
    "type": "Szorowarka prowadzona akumulatorowa",
    "product_type": "Walk-Behind Scrubber",
    "aliases": ["Tennant T5", "T-5", "T5 Automatic Scrubber"],
    "catalog_identity": identity,
    "data_status": "Model T5 potwierdzony w oficjalnym katalogu części Tennant 9002329 Rev.17 (06-2017). T500 jest następcą T5, ale nie jest tym samym modelem. Części zależą od typu głowicy, szerokości roboczej, opcji i numeru seryjnego.",
    "technical_document_search": "Tennant T5 official parts manual 9002329 Rev 17 exploded diagrams operator manual",
    "visual_search_terms": [
        "Tennant T5 walk behind scrubber full machine front view",
        "Tennant T5 walk behind scrubber side view",
        "Tennant T5 scrubber rear squeegee assembly",
        "Tennant T5 scrubber operator controls",
        "Tennant T5 machine data plate serial number"
    ],
    "reference_image_queries": [
        {"view": "front-left", "query": "Tennant T5 walk-behind floor scrubber full machine left three quarter"},
        {"view": "side", "query": "Tennant T5 walk-behind floor scrubber full side profile"},
        {"view": "rear", "query": "Tennant T5 walk-behind floor scrubber rear squeegee"},
        {"view": "controls", "query": "Tennant T5 scrubber control panel handle"},
        {"view": "nameplate", "query": "Tennant T5 serial number data plate"}
    ],
    "official_documents": [
        {"title": "Tennant T5 Automatic Scrubber – Parts Manual 9002329 Rev.17 (06-2017)",
         "assembly": "Oficjalny katalog części producenta z rysunkami rozstrzelonymi: zbiorniki, silnik ssący, napęd, głowice dyskowe i cylindryczne, ssawa, baterie, układy FaST/ec-H2O oraz schematy elektryczne. Weryfikuj wariant i numer seryjny.",
         "url": manual, "document_type": "official_oem_parts_manual_and_exploded_drawings"},
        {"title": "Tennant – oficjalny katalog części online",
         "assembly": "Katalog producenta do sprawdzania aktualnych numerów części i zamienników według modelu, numeru lub opisu.",
         "url": product, "document_type": "official_oem_parts_catalog"}
    ],
    "schematic_search_terms": [
        "Tennant T5 9002329 exploded parts diagrams recovery tank group",
        "Tennant T5 9002329 vacuum motor group exploded diagram page 22",
        "Tennant T5 9002329 solution tank group exploded diagram page 24",
        "Tennant T5 9002329 scrub head disk 600 700 800 mm cylindrical 650 800 mm",
        "Tennant T5 9002329 squeegee lift and squeegee group exploded diagrams",
        "Tennant T5 9002329 standard FaST ec-H2O electrical diagrams serial number"
    ],
    "parts_search_terms": [
        "Tennant T5 OEM part 9002562 vacuum motor kit 1073334 carbon brushes",
        "Tennant T5 disk brush assemblies 1220203 1220204 1220205",
        "Tennant T5 solution tank kit 9002566 gasket 1024868 cap 1028723",
        "Tennant T5 9002329 parts serial number range brush head width"
    ]
})
expanded["models"].append(model)

part_template = next((x for x in parts["models"] if x.get("brand", "").casefold() == "tennant" and x.get("model", "").casefold() == "t300"), None)
if part_template is None:
    raise SystemExit("ALFA 3.84: no Tennant T300 parts-index template found.")
part_row = copy.deepcopy(part_template)
part_row.update({"machine_id": identity, "brand": "Tennant", "model": "T5"})
part_row["verified_oem_parts"] = []
part_row["part_families"] = [
    {"category": "zespół silnika ssącego", "part_number": "9002562", "fitment_status": "manufacturer-listed", "verification_note": "Tennant 9002329 Rev.17; zakres seryjny 0000000-; sprawdź konfigurację."},
    {"category": "szczotki tarczowe", "part_number": "1220203 / 1220204 / 1220205", "fitment_status": "manufacturer-listed", "verification_note": "Zespoły szczotek 12 cali: nylon, polipropylen, super abrasive; dobierz do głowicy i zastosowania."},
    {"category": "zespół zbiornika roztworu", "part_number": "9002566", "fitment_status": "manufacturer-listed", "verification_note": "Zestaw pokrywy wlewu zbiornika roztworu; sprawdź wariant."},
    {"category": "uszczelnienia i przewody zbiornika", "part_number": "1024868 / 1028723 / 1023809", "fitment_status": "manufacturer-listed", "verification_note": "Uszczelka, korek zbiornika i wąż spustowy wymienione w katalogu 9002329."}
]
parts_list = [
    ("9002562", "Zestaw silnika ssącego", "VACUUM MOTOR GROUP; zakres seryjny 0000000-"),
    ("1073334", "Szczotki węglowe silnika elektrycznego", "VACUUM MOTOR GROUP; 1 opakowanie = 2 szczotki; zakres seryjny 0000000-"),
    ("130487", "Obudowa wentylatora silnika", "VACUUM MOTOR GROUP; zakres seryjny 0000000-"),
    ("100038", "Uszczelka silnika ssącego", "VACUUM MOTOR GROUP; zakres seryjny 0000000-"),
    ("1011093", "Izolator drgań silnika", "VACUUM MOTOR GROUP; zakres seryjny 0000000-10519188"),
    ("30406", "Zatrzask zabezpieczający", "VACUUM MOTOR GROUP; zakres seryjny 0000000-"),
    ("08712", "Nakrętka samohamowna M6", "VACUUM MOTOR GROUP; zakres seryjny 0000000-10358064"),
    ("9002565", "Zestaw pokrywy silnika ssącego z pianką", "VACUUM MOTOR GROUP; zakres seryjny 0000000-"),
    ("1024112", "Wkład piankowy izolacji akustycznej", "VACUUM MOTOR GROUP; zakres seryjny 0000000-"),
    ("1220203", "Zespół szczotki tarczowej 12 cali, nylon miękki", "REPLACEMENT BRUSHES AND PAD DRIVERS; zakres seryjny 00000000-"),
    ("1220204", "Zespół szczotki tarczowej 12 cali, polipropylen średni", "REPLACEMENT BRUSHES AND PAD DRIVERS; zakres seryjny 00000000-"),
    ("1220205", "Zespół szczotki tarczowej 12 cali, super abrasive", "REPLACEMENT BRUSHES AND PAD DRIVERS; zakres seryjny 00000000-"),
    ("9002566", "Zestaw pokrywy wlewu zbiornika roztworu", "SOLUTION TANK GROUP; zakres seryjny 0000000-"),
    ("1024868", "Uszczelka wargowa", "SOLUTION TANK GROUP; zakres seryjny 0000000-"),
    ("1028723", "Korek zbiornika 3,5 cala", "SOLUTION TANK GROUP; zakres seryjny 0000000-"),
    ("1023809", "Wąż spustowy zbiornika roztworu", "SOLUTION TANK GROUP; zakres seryjny 0000000-")
]
for number, name, fitment in parts_list:
    part_row["verified_oem_parts"].append({
        "part_number": number, "name": name, "variant": fitment,
        "fitment_models": ["T5"], "source_url": manual,
        "fitment_status": "manufacturer-listed"
    })
part_row["source_status"] = "16 manufacturer-listed Tennant T5 part numbers transcribed from official 9002329 Rev.17; verify serial range, scrub-head type/width and options before ordering"
parts["models"].append(part_row)

schematic_row = {
    "brand": "Tennant", "model": "T5", "catalog_identity": identity,
    "official_document_urls": [manual, product],
    "schematic_search_terms": model["schematic_search_terms"],
    "parts_search_terms": model["parts_search_terms"],
    "source_notes": "Oficjalny katalog części Tennant 9002329 Rev.17 (06-2017) zawiera rysunki rozstrzelone i listy części m.in. dla zespołu silnika ssącego, zbiorników, głowic dyskowych i cylindrycznych, ssawy oraz schematy elektryczne. Nie pobrano ani nie osadzono PDF z uwagi na prawa autorskie; dokument jest dostępny przez URL producenta. Dobór części wymaga weryfikacji numeru seryjnego, głowicy i wyposażenia."
}
schematics["models"].append(schematic_row)

# Bundle only the Tennant T5 portion of the freely licensed Commons photograph.
image_url = "https://upload.wikimedia.org/wikipedia/commons/5/55/Floor_scrubbers.jpg"
image_path = assets / "reference-images/tennant-t5-commons-crop.jpg"
image_path.parent.mkdir(parents=True, exist_ok=True)
cached_crop = repo / "data/reference-images/tennant-t5-commons-crop.jpg"
if cached_crop.is_file():
    shutil.copyfile(cached_crop, image_path)
    if hashlib.sha256(image_path.read_bytes()).hexdigest() != "48ac4d3230b673a4a6745924a656ad7053218de38ebcc4d7c40dba796383f01e":
        raise SystemExit("ALFA 3.84: cached T5 crop SHA-256 mismatch.")
else:
    request = urllib.request.Request(image_url, headers={
        "User-Agent": "AML-CleanTech/3.84 (offline repair reference app)",
        "Accept": "image/jpeg,*/*;q=0.8"
    })
    original = None
    last_error = None
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                original = response.read()
            break
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as error:
            last_error = error
            if attempt == 5:
                raise SystemExit(f"ALFA 3.84: Wikimedia image download failed after 5 attempts: {error}")
            time.sleep(12 * attempt)
    if original is None:
        raise SystemExit(f"ALFA 3.84: no image bytes received: {last_error}")
    if hashlib.sha1(original).hexdigest() != "4b48812b06a559d7a69bb3bc7fc4c9d1ba0df65d":
        raise SystemExit("ALFA 3.84: Wikimedia source image SHA-1 mismatch.")
    from io import BytesIO
    with Image.open(BytesIO(original)) as image:
        image = image.convert("RGB")
        if image.size != (2655, 1991):
            raise SystemExit(f"ALFA 3.84: unexpected source image dimensions {image.size}")
        crop = image.crop((0, 0, 1480, 1991))
        crop.save(image_path, format="JPEG", quality=94, optimize=True)
cropped = image_path.read_bytes()
if not cropped.startswith(b"\xff\xd8") or not cropped.endswith(b"\xff\xd9"):
    raise SystemExit("ALFA 3.84: cropped T5 image is not a complete JPEG.")
manifest = read("reference_images_manifest.json")
if any(x.get("machine_id") == identity for x in manifest.get("images", [])):
    raise SystemExit("ALFA 3.84: duplicate Tennant T5 image manifest entry.")
manifest.setdefault("images", []).append({
    "file": image_path.name, "machine_id": identity, "brand": "Tennant", "model": "T5",
    "view": "front-left three-quarter view; cropped from a photograph showing T5 on the left",
    "bytes": len(cropped), "sha256": hashlib.sha256(cropped).hexdigest(),
    "source_url": "https://commons.wikimedia.org/wiki/File:Floor_scrubbers.jpg",
    "direct_file_url": image_url, "author": "Z22", "license": "CC BY-SA 4.0",
    "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
    "changes": "Cropped to retain the Tennant T5 on the left and exclude the HydroBot machine on the right; JPEG recompressed."
})
write("reference_images_manifest.json", manifest)
(assets / "reference-images/ATTRIBUTION-Tennant-T5.txt").write_text(
    "Tennant T5 reference photograph (cropped derivative)\n"
    "Author: Z22\nSource: https://commons.wikimedia.org/wiki/File:Floor_scrubbers.jpg\n"
    "Original description: Tennant T5 walk-behind scrubber on the left; HydroBot on the right.\n"
    "License: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)\n"
    "License text: https://creativecommons.org/licenses/by-sa/4.0/\n"
    "Changes: crop retaining the left-hand Tennant T5 and excluding the HydroBot on the right; JPEG recompressed.\n"
    "This derivative is distributed under CC BY-SA 4.0.\n", encoding="utf-8"
)

ids = [slug(x["brand"] + " " + x["model"]) for x in models_numatic["models"] + expanded["models"]]
if len(ids) != len(set(ids)) or ids[-1] != identity:
    raise SystemExit("ALFA 3.84: machine identities are not unique or T5 is not last.")
if [x["machine_id"] for x in parts["models"]] != ids:
    raise SystemExit("ALFA 3.84: parts index order differs from machine catalogue.")
if [x["catalog_identity"] for x in schematics["models"]] != ids:
    raise SystemExit("ALFA 3.84: schematic index order differs from machine catalogue.")
for name, obj in (("expanded_manufacturer_models.json", expanded), ("machine_parts_index.json", parts), ("machine_schematic_index.json", schematics)):
    obj["dataset_version"] = "2026-12-10-alpha-3.84"
    write(name, obj)

build_path = app / "app/build.gradle.kts"
build = build_path.read_text(encoding="utf-8")
build, n_code = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 115", build, count=1)
build, n_name = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.84.0-alpha"', build, count=1)
if n_code != 1 or n_name != 1:
    raise SystemExit("ALFA 3.84: version metadata not found.")
build_path.write_text(build, encoding="utf-8")
print("ALFA 3.84 applied: Tennant T5 added as distinct model; 16 official OEM parts and official exploded-parts manual indexed; CC BY-SA 4.0 T5-only crop bundled offline; model/parts/schematic order synchronized; version 115.")
