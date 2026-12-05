from pathlib import Path
import json, re, sys

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
data_dir = repo / "data"
assets = app / "app/src/main/assets"
assets.mkdir(parents=True, exist_ok=True)

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def norm(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")

numatic_path = data_dir / "numatic_models.json"
expanded_path = data_dir / "expanded_manufacturer_models.json"
numatic = load(numatic_path)
expanded = load(expanded_path)
parts_path = data_dir / "machine_parts_index.json"
parts_data = load(parts_path)

views = [
    ("front", "front full machine view"),
    ("left-side", "left side full machine view"),
    ("right-side", "right side full machine view"),
    ("rear", "rear full machine view"),
    ("controls", "operator controls and handle close up"),
    ("nameplate", "rating plate model serial number close up"),
    ("brush-deck", "brush deck underside close up"),
    ("squeegee", "squeegee assembly close up"),
    ("tank", "clean and recovery tank detail"),
]
generic_families = [
    "szczotka lub pad roboczy", "listwy gumowe ssawy",
    "filtr zbiornika / filtr ssania", "wąż ssący i przewody",
    "uszczelki i zawory", "akumulator i ładowarka",
    "koła i rolki", "silnik szczotki / napęd",
]
generic_note = "Rodzina części do wyszukania; brak potwierdzonego numeru OEM. Sprawdź wariant, szerokość roboczą i numer seryjny."

# Model data below uses manufacturer-published model names and documents.
# Search prompts are identification aids, not claims that local photos are bundled.
specs = [
    {"brand":"Numatic","model":"TTB1840NX-R","type":"Walk-Behind","aliases":["TTB 1840NX-R","TTB1840 NX-R","1840NX-R"],"source":"https://numatic.com/floorcare/ttb1840nx-r/","docs":[],"parts":[]},
    {"brand":"Numatic","model":"TTB3045NX-R","type":"Walk-Behind","aliases":["TTB 3045NX-R","TTB3045 NX-R","3045NX-R"],"source":"https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","docs":[{"title":"TTB3045NX-R – oficjalna karta techniczna 919181","assembly":"Dane techniczne i wyposażenie OEM","url":"https://cdn.numatic.com/wp-content/uploads/919181-TTB3045NX-R-Data-Sheet.pdf"}],"parts":[
        {"part_number":"606203","name":"450 mm Polyscrub Brush","variant":"TTB3045NX-R – wyposażenie wskazane w karcie technicznej 919181","source_url":"https://cdn.numatic.com/wp-content/uploads/919181-TTB3045NX-R-Data-Sheet.pdf"},
        {"part_number":"903347","name":"650 TwinTec Aluminium Floor Tool","variant":"TTB3045NX-R – wyposażenie wskazane w karcie technicznej 919181","source_url":"https://cdn.numatic.com/wp-content/uploads/919181-TTB3045NX-R-Data-Sheet.pdf"},
        {"part_number":"910820","name":"NX300 Lithium Dual Battery Charger","variant":"TTB3045NX-R – wyposażenie wskazane w karcie technicznej 919181","source_url":"https://cdn.numatic.com/wp-content/uploads/919181-TTB3045NX-R-Data-Sheet.pdf"}
    ]},
    {"brand":"Numatic","model":"TBL3045","type":"Walk-Behind","aliases":["TBL 3045"],"source":"https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","docs":[{"title":"TBL3045 – instrukcja OEM 915935","assembly":"Instrukcja, schemat i zalecane części (sekcje wg spisu treści)","url":"https://cdn.numatic.com/wp-content/uploads/915935-TBL4045-4055-4055T-World-Manual.pdf"}],"parts":[]},
    {"brand":"Numatic","model":"TBL4045","type":"Walk-Behind","aliases":["TBL 4045"],"source":"https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","docs":[{"title":"TBL4045 – instrukcja OEM 915935","assembly":"Instrukcja, schemat i zalecane części (sekcje wg spisu treści)","url":"https://cdn.numatic.com/wp-content/uploads/915935-TBL4045-4055-4055T-World-Manual.pdf"}],"parts":[]},
    {"brand":"Numatic","model":"TBL4055","type":"Walk-Behind","aliases":["TBL 4055"],"source":"https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","docs":[{"title":"TBL4055 – instrukcja OEM 915935","assembly":"Instrukcja, schemat i zalecane części (sekcje wg spisu treści)","url":"https://cdn.numatic.com/wp-content/uploads/915935-TBL4045-4055-4055T-World-Manual.pdf"}],"parts":[]},
    {"brand":"Numatic","model":"TBL4055T","type":"Walk-Behind","aliases":["TBL 4055T"],"source":"https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","docs":[{"title":"TBL4055T – instrukcja OEM 915935","assembly":"Instrukcja, schemat i zalecane części (sekcje wg spisu treści)","url":"https://cdn.numatic.com/wp-content/uploads/915935-TBL4045-4055-4055T-World-Manual.pdf"}],"parts":[]},
    {"brand":"Numatic","model":"TBL6055","type":"Walk-Behind","aliases":["TBL 6055"],"source":"https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","docs":[{"title":"NX1K – oficjalna broszura zakresu TBL6055","assembly":"Karta rodziny i dane techniczne; nie jest rysunkiem rozstrzelonym","url":"https://cdn.numatic.com/wp-content/uploads/916442-NX1K-Brochure-A01-1.pdf"}],"parts":[]},
    {"brand":"Numatic","model":"TBL6055T","type":"Walk-Behind","aliases":["TBL 6055T"],"source":"https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","docs":[{"title":"NX1K – oficjalna broszura zakresu TBL6055T","assembly":"Karta rodziny i dane techniczne; nie jest rysunkiem rozstrzelonym","url":"https://cdn.numatic.com/wp-content/uploads/916442-NX1K-Brochure-A01-1.pdf"}],"parts":[]},
    {"brand":"Numatic","model":"TBL8572","type":"Walk-Behind","aliases":["TBL 8572"],"source":"https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","docs":[{"title":"NX1K – oficjalna broszura zakresu TBL8572","assembly":"Karta rodziny i dane techniczne; nie jest rysunkiem rozstrzelonym","url":"https://cdn.numatic.com/wp-content/uploads/916442-NX1K-Brochure-A01-1.pdf"}],"parts":[]},
    {"brand":"Nilfisk","model":"SC550","type":"Walk-Behind","aliases":["SC 550","SC550 D 53"],"source":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/medium/sc550%2B50000656/","docs":[{"title":"SC550 Series – oficjalna lista części Nilfisk (09.2024)","assembly":"Lista części OEM; dobór po numerze produktu i wariancie","url":"https://www.nilfisk.com/media/2xmphejc/sc550-parts-list.pdf"}],"parts":[
        {"part_number":"L08837025","name":"Brush Disc 530 mm 21 Prolene Blue","variant":"SC550 D 53 Li-Ion EU/UK Full Package; potwierdź wariant","source_url":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/medium/sc550%2B50000656/"},
        {"part_number":"9099671000","name":"Pad Holder Flat 20 508 mm","variant":"SC550 D 53 Li-Ion EU/UK Full Package; potwierdź wariant","source_url":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/medium/sc550%2B50000656/"},
        {"part_number":"55944918","name":"Advanced Filling Kit","variant":"SC550 D 53 Li-Ion EU/UK Full Package; potwierdź wariant","source_url":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/medium/sc550%2B50000656/"},
        {"part_number":"55944926","name":"Front Light SIP","variant":"SC550 D 53 Li-Ion EU/UK Full Package; potwierdź wariant","source_url":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/medium/sc550%2B50000656/"}
    ]},
    {"brand":"Nilfisk","model":"SC750","type":"Walk-Behind","aliases":["SC 750","SC750 26D"],"source":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/large/sc750-sc750-st-sc750-rev%2B56112397/","docs":[],"parts":[
        {"part_number":"56505760","name":"Pad Holder-13 3 Lug","variant":"SC750 26D A312 OBC PH; numer produktu 56112397","source_url":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/large/sc750-sc750-st-sc750-rev%2B56112397/"},
        {"part_number":"56383076","name":"Charger Batt SCR 24V 21A","variant":"SC750 26D ECOFLEX W242 SC PH; numer produktu 56112383 – nie zamieniać między wariantami","source_url":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/large/sc750-sc750-rev%2B56112383/"}
    ]},
    {"brand":"Nilfisk","model":"SC100","type":"Compact / Upright","aliases":["SC 100","SC100 E"],"source":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/small/nilfisk-sc100%2B107408100/","docs":[],"parts":[
        {"part_number":"107413470","name":"2-Hand Handle","variant":"SC100 E; potwierdź wersję","source_url":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/small/nilfisk-sc100%2B107408100/"},
        {"part_number":"107413490","name":"Detachable Cord 10m EU","variant":"SC100 E; potwierdź wersję","source_url":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/small/nilfisk-sc100%2B107408100/"},
        {"part_number":"107411860","name":"Brush Cyl 310mm Medium White","variant":"SC100 E; potwierdź wersję","source_url":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/small/nilfisk-sc100%2B107408100/"},
        {"part_number":"107411867","name":"Squeegee 321mm 13 Kit","variant":"SC100 E; potwierdź wersję","source_url":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/small/nilfisk-sc100%2B107408100/"}
    ]},
    {"brand":"Nilfisk","model":"Dryft","type":"Compact / Upright","aliases":["Nilfisk Dryft","Dryft scrubber"],"source":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/","docs":[],"parts":[]},
    {"brand":"Nilfisk","model":"SC650","type":"Walk-Behind","aliases":["SC 650"],"source":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/","docs":[],"parts":[]},
    {"brand":"Tennant","model":"T350","type":"Stand-On","aliases":["Tennant T350","T350 Stand-On"],"source":"https://www.tennantco.com/en_ap/1/machines/scrubbers/product.t350.stand-on-floor-scrubber.2000073.html","docs":[{"title":"Tennant T350 – oficjalna instrukcja OEM 9016438","assembly":"Widoki maszyny, zespoły robocze i obsługa","url":"https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20stand-on/T350/operator-parts-manual/9016438.pdf"}],"parts":[]},
    {"brand":"Tennant","model":"T16","type":"Ride-On","aliases":["Tennant T16","T16 Battery Rider"],"source":"https://www.tennantco.com/en_eu/1/machines/scrubbers/product.t16.battery-rider-scrubber.m-t16.html","docs":[{"title":"Tennant T16 – oficjalny katalog części i dokumentacji","assembly":"Katalog części OEM i dokumenty serwisowe producenta","url":"https://www.tennantco.com/en_eu/1/machines/scrubbers/product.m-t16.html"}],"parts":[
        {"part_number":"1220191","name":"Brush Assembly, Disk, Scrub, 18.0D, Nylon","variant":"Tennant T16 – pozycja w oficjalnym katalogu części; sprawdź konfigurację głowicy","source_url":"https://www.tennantco.com/en_eu/1/machines/scrubbers/product.m-t16.html"},
        {"part_number":"1220188","name":"Brush Assembly, Disk, Scrub, 18.0D, PYP","variant":"Tennant T16 – pozycja w oficjalnym katalogu części; sprawdź konfigurację głowicy","source_url":"https://www.tennantco.com/en_eu/1/machines/scrubbers/product.m-t16.html"},
        {"part_number":"1220190","name":"Brush Assembly, Disk, Scrub, 18.0D, SAB","variant":"Tennant T16 – pozycja w oficjalnym katalogu części; sprawdź konfigurację głowicy","source_url":"https://www.tennantco.com/en_eu/1/machines/scrubbers/product.m-t16.html"},
        {"part_number":"80058","name":"24 in Cylindrical Poly 6DR Sweep Brush","variant":"Tennant T16 – pozycja w oficjalnym katalogu części; sprawdź konfigurację głowicy","source_url":"https://www.tennantco.com/en_eu/1/machines/scrubbers/product.m-t16.html"},
        {"part_number":"1053894","name":"35 in Cylindrical HD Poly 20SR Scrub Brush","variant":"Tennant T16 – pozycja w oficjalnym katalogu części; sprawdź konfigurację głowicy","source_url":"https://www.tennantco.com/en_eu/1/machines/scrubbers/product.m-t16.html"},
        {"part_number":"1220230","name":"Brush Assembly, Disk, Scrub, 13.0D, Nylon","variant":"Tennant T16 – pozycja w oficjalnym katalogu części; sprawdź konfigurację głowicy","source_url":"https://www.tennantco.com/en_eu/1/machines/scrubbers/product.m-t16.html"},
        {"part_number":"1220186","name":"Brush Assembly, Disk, Sweep, 19.0D, PYP","variant":"Tennant T16 – pozycja w oficjalnym katalogu części; sprawdź konfigurację głowicy","source_url":"https://www.tennantco.com/en_eu/1/machines/scrubbers/product.m-t16.html"}
    ]},
]

existing_ids = {norm(x["brand"] + "-" + x["model"]) for x in numatic["models"] + expanded["models"]}
model_lookup = {norm(x["brand"] + "-" + x["model"]): x for x in numatic["models"] + expanded["models"]}
added = []
enriched = []
for item in specs:
    identity = norm(item["brand"] + "-" + item["model"])
    brand, model = item["brand"], item["model"]
    docs = item["docs"]
    reference_queries = [
        {"view": view, "query": f"{brand} {model} floor cleaning machine {detail}"}
        for view, detail in views
    ]
    schematic_terms = [
        f"{brand} {model} official exploded parts diagram",
        f"{brand} {model} official wiring electrical schematic",
        f"{brand} {model} manufacturer service manual technical drawing",
    ]
    parts_terms = [
        f"{brand} {model} official OEM spare parts catalog",
        f"{brand} {model} brushes pads squeegee blades filters replacement parts",
        f"{brand} {model} parts list exploded view",
    ]
    record = {
        "brand": brand, "model": model, "type": item["type"],
        "aliases": item["aliases"],
        "visual_search_terms": [
            f"{brand} {model} official floor scrubber product photo",
            f"{brand} {model} floor cleaning machine front view",
            f"{brand} {model} floor cleaning machine side view",
            f"{brand} {model} scrubber dryer manufacturer",
        ],
        "reference_image_queries": reference_queries,
        "schematic_search_terms": schematic_terms,
        "parts_search_terms": parts_terms,
        "catalog_identity": identity,
        "data_status": "Model potwierdzony w katalogu producenta; zdjęcia referencyjne są zapytaniami online, a dobór części wymaga weryfikacji wariantu i numeru seryjnego.",
        "official_source_url": item["source"],
        "official_document_urls": [d["url"] for d in docs],
        "official_documents": docs,
    }
    if brand == "Numatic":
        record["range"] = "TwinTec / NX1K"
        record["product_type"] = "Walk-Behind"
        target = numatic["models"]
    else:
        record["product_type"] = item["type"]
        record["technical_document_search"] = f"{brand} {model} official operator manual parts manual exploded view"
        target = expanded["models"]

    current = model_lookup.get(identity)
    if current is None:
        target.append(record)
        model_lookup[identity] = record
        existing_ids.add(identity)
        added.append(item)
    else:
        # Enrich already-catalogued models instead of silently skipping them.
        current["aliases"] = list(dict.fromkeys(current.get("aliases", []) + item["aliases"]))
        current["visual_search_terms"] = list(dict.fromkeys(current.get("visual_search_terms", []) + record["visual_search_terms"]))
        current["schematic_search_terms"] = list(dict.fromkeys(current.get("schematic_search_terms", []) + schematic_terms))
        current["parts_search_terms"] = list(dict.fromkeys(current.get("parts_search_terms", []) + parts_terms))
        existing_views = {x.get("view") for x in current.get("reference_image_queries", []) if isinstance(x, dict)}
        current.setdefault("reference_image_queries", []).extend(x for x in reference_queries if x["view"] not in existing_views)
        current["official_document_urls"] = list(dict.fromkeys(current.get("official_document_urls", []) + [d["url"] for d in docs]))
        existing_docs = {x.get("url") for x in current.get("official_documents", []) if isinstance(x, dict)}
        current.setdefault("official_documents", []).extend(d for d in docs if d["url"] not in existing_docs)
        current["official_source_url"] = current.get("official_source_url") or item["source"]
        current["catalog_identity"] = identity
    enriched.append(item)

# Preserve all previous verified OEM records and generic families; add explicit,
# source-backed part numbers only where manufacturer documentation lists them.
parts_by_id = {x["machine_id"]: x for x in parts_data["models"]}
for item in enriched:
    identity = norm(item["brand"] + "-" + item["model"])
    verified = [
        {"part_number": p["part_number"], "name": p["name"], "variant": p["variant"], "source_url": p["source_url"]}
        for p in item["parts"]
    ]
    previous = parts_by_id.get(identity, {
        "machine_id": identity, "brand": item["brand"], "model": item["model"],
        "part_families": [
            {"category": family, "part_number": None, "fitment_status": "unverified", "verification_note": generic_note}
            for family in generic_families
        ],
        "source_status": "generic_categories_only",
    })
    previous["brand"], previous["model"] = item["brand"], item["model"]
    previous.setdefault("part_families", [
        {"category": family, "part_number": None, "fitment_status": "unverified", "verification_note": generic_note}
        for family in generic_families
    ])
    merged = {x["part_number"]: x for x in previous.get("verified_oem_parts", []) if x.get("part_number")}
    for part in verified:
        merged[part["part_number"]] = part
    if merged:
        previous["verified_oem_parts"] = list(merged.values())
        previous["source_status"] = "verified_oem_parts_included; serial_and_revision_check_required"
    parts_by_id[identity] = previous

# Ensure every previously catalogued machine has a complete set of generic
# part-family search categories. These are explicitly unverified hints, not OEM
# part numbers or compatibility claims.
for model in numatic["models"] + expanded["models"]:
    identity = norm(model["brand"] + "-" + model["model"])
    row = parts_by_id.get(identity)
    if row is None:
        row = {
            "machine_id": identity, "brand": model["brand"], "model": model["model"],
            "part_families": [], "source_status": "generic_categories_only",
        }
        parts_by_id[identity] = row
    existing_categories = {x.get("category") for x in row.get("part_families", [])}
    for family in generic_families:
        if family not in existing_categories:
            row.setdefault("part_families", []).append({
                "category": family, "part_number": None,
                "fitment_status": "unverified", "verification_note": generic_note,
            })

all_models = numatic["models"] + expanded["models"]
model_ids = [norm(x["brand"] + "-" + x["model"]) for x in all_models]
if len(model_ids) != len(set(model_ids)):
    raise SystemExit("Duplicate machine identity after ALFA 3.35 catalog expansion")
if set(model_ids) != set(parts_by_id):
    missing = sorted(set(model_ids) - set(parts_by_id))
    orphan = sorted(set(parts_by_id) - set(model_ids))
    raise SystemExit(f"Parts/model identity mismatch; missing={missing}, orphan={orphan}")

schematic_models = []
for x in all_models:
    identity = norm(x["brand"] + "-" + x["model"])
    docs = x.get("official_document_urls", [])
    schematic_models.append({
        "brand": x["brand"], "model": x["model"],
        "catalog_identity": identity,
        "official_document_urls": docs,
        "schematic_search_terms": x.get("schematic_search_terms", []),
        "parts_search_terms": x.get("parts_search_terms", []),
    })

parts_data["models"] = [parts_by_id[k] for k in sorted(parts_by_id)]
parts_data["dataset_version"] = "2026-12-06-alpha-3.35"
schematic_data = {"schema_version": 1, "dataset_version": "2026-12-06-alpha-3.35", "models": schematic_models}
for dataset in (numatic, expanded):
    dataset["dataset_version"] = "2026-12-06-alpha-3.35"

for path, obj in ((numatic_path, numatic), (expanded_path, expanded),
                  (parts_path, parts_data), (data_dir / "machine_schematic_index.json", schematic_data)):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for filename in ("numatic_models.json", "expanded_manufacturer_models.json",
                 "machine_parts_index.json", "machine_schematic_index.json"):
    (assets / filename).write_text((data_dir / filename).read_text(encoding="utf-8"), encoding="utf-8")

build = app / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, a = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 66", config, count=1)
config, b = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.35.0-alpha"', config, count=1)
if a != 1 or b != 1:
    raise SystemExit(f"Version metadata update failed: code={a}, name={b}")
build.write_text(config, encoding="utf-8")
print(f"ALFA 3.35 catalog expansion: added {len(added)} models; {len(numatic['models'])} Numatic + {len(expanded['models'])} other models; {len(schematic_models)} linked schematic/parts indexes; {sum(len(x.get('verified_oem_parts', [])) for x in parts_data['models'])} verified OEM part records.")
