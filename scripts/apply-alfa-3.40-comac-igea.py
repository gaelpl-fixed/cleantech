from pathlib import Path
import copy, json, re, sys

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
data = repo / "data"
assets = app / "app/src/main/assets"
assets.mkdir(parents=True, exist_ok=True)

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def norm(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")

numatic_path = assets / "numatic_models.json"
expanded_path = assets / "expanded_manufacturer_models.json"
parts_path = assets / "machine_parts_index.json"
schematic_path = assets / "machine_schematic_index.json"
numatic, expanded = load(numatic_path), load(expanded_path)
parts, schematics = load(parts_path), load(schematic_path)
models = numatic["models"] + expanded["models"]
by_key = {(m["brand"].lower(), m["model"].lower()): m for m in models}
key = ("comac", "igea")
manual_url = "https://www.ifmcomac.com/mmifmcomac/Images/Comac/um/um-comac-igea-floor-scrubber.pdf"
parts_portal = "https://www.ifmcomac.com/ifmcomac/Items.aspx?code=IgeaSpares&key=cat"

if key not in by_key:
    template = by_key.get(("comac", "abila 17"))
    if template is None:
        raise SystemExit("Brak wzorca Comac Abila 17; przerwano dodawanie Igea.")
    model = copy.deepcopy(template)
    model.update({
        "model": "Igea",
        "type": "Szorowarka kompaktowa prowadzona",
        "product_type": "Walk-Behind",
        "aliases": ["Comac Igea", "Igea scrubber dryer"],
        "catalog_identity": "comac-igea",
        "visual_search_terms": [
            "Comac Igea floor scrubber full machine front",
            "Comac Igea compact walk behind scrubber side view",
            "Comac Igea handle control and tanks",
            "Comac Igea brush base and squeegee assembly",
            "Comac Igea serial number rating plate"
        ],
        "technical_document_search": "Comac Igea official use maintenance manual spare parts exploded diagram",
        "data_status": "Model potwierdzony w dokumentacji producenta. Części z instrukcji Igea; przed zamówieniem sprawdź wersję i numer seryjny."
    })
    model["reference_image_queries"] = [
        {"view": view, "query": "Comac Igea compact floor scrubber " + detail}
        for view, detail in [
            ("front", "front full machine view"),
            ("left-side", "left side full profile"),
            ("right-side", "right side full profile"),
            ("rear", "rear full machine view"),
            ("controls", "control handle and operator controls close up"),
            ("nameplate", "rating plate model and serial number"),
            ("brush-deck", "brush base underside and brush"),
            ("squeegee", "squeegee rubber assembly close up"),
            ("tank", "solution tank and recovery tank"),
            ("front-left", "front left three quarter view"),
            ("front-right", "front right three quarter view"),
            ("rear-left", "rear left three quarter view"),
            ("rear-right", "rear right three quarter view")
        ]
    ]
    model["schematic_search_terms"] = [
        "Comac Igea official exploded spare parts drawing",
        "Comac Igea use and maintenance manual spare parts page 9",
        "Comac Igea battery charger solution filter dust filter diagram",
        "Comac Igea recovery tank solution tank squeegee assembly",
        "Comac Igea brush base suction motor water unit parts",
        "Comac Igea official OEM parts catalogue"
    ]
    model["parts_search_terms"] = [
        "Comac Igea OEM spare parts codes 440974 441033 439888",
        "Comac Igea battery charger filters squeegee rubber kit",
        "Comac Igea control handle recovery tank solution tank",
        "Comac Igea soft brush hard brush 440905 440904",
        "Comac Igea official spare parts product structure",
        "Comac Igea suction motor water unit brush base parts"
    ]
    model["official_documents"] = [
        {"title":"Comac Igea – instrukcja użytkowania i konserwacji, strona 9: schemat części","assembly":"Ilustracja części rozstrzelonych i tabela 11 pozycji; instrukcja producenta","url":manual_url,"document_type":"operator_manual_and_spare_parts_diagram"},
        {"title":"Comac Igea – katalog części i zespołów OEM","assembly":"22 grupy zespołów: obudowa, podstawa szczotki, zbiorniki, ssawa, silnik ssący i układ wody","url":parts_portal,"document_type":"manufacturer_parts_catalog"},
        {"title":"Comac Igea – rysunki obsługowe i konserwacyjne, strona 12","assembly":"Rysunki demontażu baterii, szczotki, zbiorników, korków spustowych i filtra roztworu","url":manual_url+"#page=12","document_type":"maintenance_diagrams"},
        {"title":"Comac Igea – schemat ssawy i filtra wylotowego, strona 13","assembly":"Rysunki ssawy, gum przedniej i tylnej, mocowania ssawy i wkładów filtra powietrza","url":manual_url+"#page=13","document_type":"maintenance_diagrams"},
        {"title":"Comac Igea – polska karta produktu i instrukcja","assembly":"Dodatkowe źródło dystrybutora; nie zastępuje instrukcji OEM","url":"https://agapit.pl/maszyna-czyszczaca-comac-igea","document_type":"distributor_product_page"}
    ]
    expanded["models"].append(model)
    models.append(model)
    by_key[key] = model
else:
    model = by_key[key]
    model.setdefault("official_documents", [])
    have = {d.get("url") for d in model["official_documents"]}
    if manual_url not in have:
        model["official_documents"].append({"title":"Comac Igea – instrukcja użytkowania i konserwacji, strona 9: schemat części","assembly":"Ilustracja części rozstrzelonych i tabela 11 pozycji; instrukcja producenta","url":manual_url,"document_type":"operator_manual_and_spare_parts_diagram"})
    if parts_portal not in have:
        model["official_documents"].append({"title":"Comac Igea – katalog części i zespołów OEM","assembly":"22 grupy zespołów: obudowa, podstawa szczotki, zbiorniki, ssawa, silnik ssący i układ wody","url":parts_portal,"document_type":"manufacturer_parts_catalog"})
    page_docs = [
        {"title":"Comac Igea – rysunki obsługowe i konserwacyjne, strona 12","assembly":"Rysunki demontażu baterii, szczotki, zbiorników, korków spustowych i filtra roztworu","url":manual_url+"#page=12","document_type":"maintenance_diagrams"},
        {"title":"Comac Igea – schemat ssawy i filtra wylotowego, strona 13","assembly":"Rysunki ssawy, gum przedniej i tylnej, mocowania ssawy i wkładów filtra powietrza","url":manual_url+"#page=13","document_type":"maintenance_diagrams"},
        {"title":"Comac Igea – polska karta produktu i instrukcja","assembly":"Dodatkowe źródło dystrybutora; nie zastępuje instrukcji OEM","url":"https://agapit.pl/maszyna-czyszczaca-comac-igea","document_type":"distributor_product_page"}
    ]
    have.update(d.get("url") for d in model["official_documents"])
    model["official_documents"].extend(d for d in page_docs if d["url"] not in have)

# Manufacturer manual, page 9, explicitly lists these Igea part codes.
oem_parts = [
    ("440974","Akumulator","Bateria Igea"),
    ("441033","Ładowarka akumulatora","Ładowarka Igea"),
    ("439888","Filtr roztworu czyszczącego","Filtr roztworu Igea"),
    ("441025","Filtr przeciwpyłowy","2 sztuki; Igea"),
    ("224800","Zestaw gum ssawy","Zestaw listew ssawy Igea"),
    ("224615","Uchwyt sterujący","Drążek sterowania Igea"),
    ("441023","Szczotka do czyszczenia przewodu","Akcesorium Igea"),
    ("227332","Zbiornik wody brudnej","Zbiornik odzysku Igea"),
    ("224619","Zbiornik roztworu czyszczącego","Zbiornik roztworu Igea"),
    ("440905","Szczotka miękka","Wariant miękkiej szczotki Igea"),
    ("440904","Szczotka twarda","Wariant twardej szczotki Igea")
]
parts_by_id = {x["machine_id"]: x for x in parts["models"]}
if "comac-igea" not in parts_by_id:
    template = parts_by_id.get("comac-abila-17")
    if template is None:
        raise SystemExit("Brak indeksu części Comac Abila 17.")
    row = copy.deepcopy(template)
    row.update({"machine_id":"comac-igea","brand":"Comac","model":"Igea","verified_oem_parts":[]})
    parts["models"].append(row)
    parts_by_id["comac-igea"] = row
part_row = parts_by_id["comac-igea"]
known = {p.get("part_number"):p for p in part_row.get("verified_oem_parts",[])}
for number, name, fitment in oem_parts:
    known[number] = {"part_number":number,"name":name,"variant":fitment,"source_url":manual_url,"fitment_status":"manufacturer-listed"}
part_row["verified_oem_parts"] = list(known.values())
part_row["source_status"] = "11 manufacturer-listed Comac Igea parts from operator manual; confirm serial/configuration before ordering"

# Rebuild the schematic and parts indexes in catalog order, preserving document ordering.
schematic_by_id = {x["catalog_identity"]:x for x in schematics["models"]}
part_by_id = {x["machine_id"]:x for x in parts["models"]}
for m in models:
    identity = norm(m["brand"] + "-" + m["model"])
    old = schematic_by_id.get(identity, {})
    urls = [d["url"] for d in m.get("official_documents",[]) if d.get("url","").startswith("https://")]
    urls += old.get("official_document_urls",[])
    schematic_by_id[identity] = {
        "brand":m["brand"],"model":m["model"],"catalog_identity":identity,
        "official_document_urls":list(dict.fromkeys(urls)),
        "schematic_search_terms":list(dict.fromkeys(old.get("schematic_search_terms",[])+m.get("schematic_search_terms",[]))),
        "parts_search_terms":list(dict.fromkeys(old.get("parts_search_terms",[])+m.get("parts_search_terms",[])))
    }
    if identity not in part_by_id:
        raise SystemExit("Brak indeksu części dla " + identity)
parts["models"] = [part_by_id[norm(m["brand"]+"-"+m["model"])] for m in models]
schematics["models"] = [schematic_by_id[norm(m["brand"]+"-"+m["model"])] for m in models]
ids = [norm(m["brand"]+"-"+m["model"]) for m in models]
if len(ids) != len(set(ids)): raise SystemExit("Powielone identyfikatory katalogu.")
if [x["machine_id"] for x in parts["models"]] != ids: raise SystemExit("Niezgodna kolejność indeksu części.")
if [x["catalog_identity"] for x in schematics["models"]] != ids: raise SystemExit("Niezgodna kolejność indeksu schematów.")
if len([p for p in part_row["verified_oem_parts"] if p.get("source_url")==manual_url]) < 11:
    raise SystemExit("Niekompletna lista części OEM Comac Igea.")

for obj in (expanded,parts,schematics):
    obj["dataset_version"] = "2026-12-06-alpha-3.40"
for path,obj in ((expanded_path,expanded),(parts_path,parts),(schematic_path,schematics)):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
build = app/"app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config,a = re.subn(r"versionCode\s*=\s*\d+","versionCode = 71",config,count=1)
config,b = re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.40.0-alpha"',config,count=1)
if a != 1 or b != 1: raise SystemExit("Nie udało się ustawić wersji ALFA 3.40.")
build.write_text(config,encoding="utf-8")
print("ALFA 3.40 applied: " + str(len(models)) + " total models; Comac Igea; 13 image-query angles; 2 OEM document links; 11 manufacturer-listed parts; ordered indexes.")
