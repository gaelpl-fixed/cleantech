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


# Add Tennant T350 as a distinct stand-on rider model (not the walk-behind T300).
t350_key = ("tennant", "t350")
if t350_key not in by_key:
    template = by_key.get(("tennant", "t300"))
    if template is None:
        raise SystemExit("Brak wzorca Tennant T300; nie można bezpiecznie dodać T350.")
    t350 = copy.deepcopy(template)
    t350.update({
        "model": "T350",
        "type": "Szorowarka samojezdna z operatorem stojącym",
        "product_type": "Stand-On",
        "aliases": ["T-350", "T350 Battery", "T350 Stand-On Rider"],
        "catalog_identity": "tennant-t350",
        "data_status": "Model stand-on potwierdzony w instrukcji OEM 9016437 Rev.06 (06-2024). Części zależą od szerokości głowicy 500/600 mm, opcji i numeru seryjnego."
    })
    t350["visual_search_terms"] = [
        "Tennant T350 stand-on rider scrubber full machine front",
        "Tennant T350 stand-on floor scrubber side view",
        "Tennant T350 operator platform steering controls",
        "Tennant T350 scrub head and squeegee assembly",
        "Tennant T350 machine data plate serial number"
    ]
    t350["reference_image_queries"] = [
        {"view": view, "query": "Tennant T350 stand-on rider floor scrubber " + detail}
        for view, detail in [
            ("front", "front full machine view"),
            ("left-side", "left side full profile"),
            ("right-side", "right side full profile"),
            ("rear", "rear full machine view"),
            ("controls", "operator standing platform and control panel close up"),
            ("nameplate", "rating plate model and serial number"),
            ("brush-deck", "scrub head brush deck underside"),
            ("squeegee", "rear squeegee assembly close up"),
            ("tank", "recovery tank and solution tank"),
            ("front-left", "front left three quarter view"),
            ("front-right", "front right three quarter view"),
            ("rear-left", "rear left three quarter view"),
            ("rear-right", "rear right three quarter view")
        ]
    ]
    t350["technical_document_search"] = "Tennant T350 stand-on rider scrubber official parts manual 9016437 exploded drawings wiring"
    t350["schematic_search_terms"] = [
        "Tennant T350 9016437 official exploded parts drawings",
        "Tennant T350 500 mm 600 mm scrub head and brush group diagrams",
        "Tennant T350 squeegee group rail assembly exploded diagram",
        "Tennant T350 operator platform steering cable wiring diagram",
        "Tennant T350 recovery tank solution tank vacuum fan assembly drawing",
        "Tennant T350 official electrical schematic service manual"
    ]
    t350["parts_search_terms"] = [
        "Tennant T350 OEM parts 9016437 serial number",
        "Tennant T350 squeegee blades 500mm 600mm part numbers",
        "Tennant T350 brush pad driver scrub head parts",
        "Tennant T350 steering cable wheel motor replacement parts",
        "Tennant T350 vacuum fan filter hose tank parts",
        "Tennant T350 official maintenance kits and blade kits"
    ]
    t350["official_documents"] = [
        {"title":"Tennant T350 Battery Stand-On Rider – Parts Manual 9016437 Rev.06 (06-2024)","assembly":"Oficjalny katalog części i rysunki rozstrzelone; warianty 500/600 mm, zespoły szczotek, ssawy, prowadzenia i platformy","url":"https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20stand-on/T350/operator-parts-manual/9016437.pdf","document_type":"parts_manual_and_exploded_drawings"},
        {"title":"Tennant T350 – oficjalna karta produktu i dokumentacja producenta","assembly":"Dokumentacja operatora, parts manual i dane produktu; potwierdź wariant i numer seryjny","url":"https://www.tennantco.com/en_us/1/machines/scrubbers/product.t350.stand-on-floor-scrubber.2000073.html","document_type":"manufacturer_product_and_documentation_page"}
    ]
    expanded["models"].append(t350)
    models.append(t350)
    by_key[t350_key] = t350
else:
    t350 = by_key[t350_key]
    t350.setdefault("official_documents", [])
    t350_docs = [
        {"title":"Tennant T350 Battery Stand-On Rider – Parts Manual 9016437 Rev.06 (06-2024)","assembly":"Oficjalny katalog części i rysunki rozstrzelone; warianty 500/600 mm, zespoły szczotek, ssawy, prowadzenia i platformy","url":"https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20stand-on/T350/operator-parts-manual/9016437.pdf","document_type":"parts_manual_and_exploded_drawings"},
        {"title":"Tennant T350 – oficjalna karta produktu i dokumentacja producenta","assembly":"Dokumentacja operatora, parts manual i dane produktu; potwierdź wariant i numer seryjny","url":"https://www.tennantco.com/en_us/1/machines/scrubbers/product.t350.stand-on-floor-scrubber.2000073.html","document_type":"manufacturer_product_and_documentation_page"}
    ]
    known_urls = {d.get("url") for d in t350["official_documents"]}
    t350["official_documents"].extend(d for d in t350_docs if d["url"] not in known_urls)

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


# Tennant T350 OEM part numbers transcribed from the official 9016437 manual.
t350_manual = "https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20stand-on/T350/operator-parts-manual/9016437.pdf"
if "tennant-t350" not in parts_by_id:
    template = parts_by_id.get("tennant-t300")
    if template is None:
        raise SystemExit("Brak indeksu części Tennant T300.")
    row = copy.deepcopy(template)
    row.update({"machine_id":"tennant-t350","brand":"Tennant","model":"T350","verified_oem_parts":[]})
    parts["models"].append(row)
    parts_by_id["tennant-t350"] = row
t350_part_row = parts_by_id["tennant-t350"]
t350_oem_parts = [
    ("9016983","Zestaw konserwacyjny OEM 500 mm","T350; głowica 500 mm; potwierdzić numer seryjny"),
    ("1224431","Zespół węża ssącego z mankietami","T350; zgodnie z wykazem 9016437"),
    ("1226633","Zespół węża spustowego zbiornika","T350; zgodnie z wykazem 9016437"),
    ("630052","Pływakowy wyłącznik przepełnienia","T350; zgodnie z wykazem 9016437"),
    ("1223124","Przednia listwa ssawy Linatex 500 mm","T350; głowica 500 mm"),
    ("1223125","Tylna listwa ssawy Linatex 500 mm","T350; głowica 500 mm"),
    ("1211537","Filtr liniowy PF06/PF06 080 μm","T350; zgodnie z wykazem 9016437"),
    ("1055025","Odbojnik głowicy 50 cm z osłoną szczotkową","T350; głowica 500 mm"),
    ("9016742","Zestaw listew ssawy Linatex 500 mm","T350; głowica 500 mm"),
    ("9016741","Zestaw listew ssawy gumowych 500 mm","T350; opcja; głowica 500 mm"),
    ("1227127","Tylna listwa ssawy gumowa 500 mm","T350; opcja; głowica 500 mm"),
    ("1227126","Przednia listwa ssawy gumowa 500 mm","T350; opcja; głowica 500 mm"),
    ("9016743","Zestaw listew ssawy poliuretanowych 500 mm","T350; opcja; głowica 500 mm"),
    ("1227125","Tylna listwa ssawy poliuretanowa 500 mm","T350; opcja; głowica 500 mm"),
    ("1227124","Przednia listwa ssawy poliuretanowa 500 mm","T350; opcja; głowica 500 mm"),
    ("9016984","Zestaw konserwacyjny OEM 600 mm","T350; głowica 600 mm; potwierdzić numer seryjny"),
    ("1222960","Przednia listwa ssawy Linatex 600 mm","T350; głowica 600 mm"),
    ("1222961","Tylna listwa ssawy Linatex 600 mm","T350; głowica 600 mm"),
    ("9011849","Odbojnik głowicy 60 cm z osłoną szczotkową","T350; głowica 600 mm"),
    ("9016745","Zestaw listew ssawy Linatex 600 mm","T350; głowica 600 mm"),
    ("9016744","Zestaw listew ssawy gumowych 600 mm","T350; opcja; głowica 600 mm"),
    ("1227131","Tylna listwa ssawy gumowa 600 mm","T350; opcja; głowica 600 mm"),
    ("1227130","Przednia listwa ssawy gumowa 600 mm","T350; opcja; głowica 600 mm"),
    ("9016746","Zestaw listew ssawy poliuretanowych 600 mm","T350; opcja; głowica 600 mm"),
    ("1227129","Tylna listwa ssawy poliuretanowa 600 mm","T350; opcja; głowica 600 mm"),
    ("1227128","Przednia listwa ssawy poliuretanowa 600 mm","T350; opcja; głowica 600 mm"),
    ("9016804","Zestaw narzędzi montażowych linek kierowniczych","T350; zgodnie z wykazem 9016437"),
    ("9016803","Zestaw linek układu kierowniczego","T350; zgodnie z wykazem 9016437"),
    ("1231914","Górna linka układu kierowniczego","T350; zgodnie z wykazem 9016437"),
    ("1231915","Dolna linka układu kierowniczego","T350; zgodnie z wykazem 9016437"),
    ("1034731","Śruba sześciokątna M6×1×16 nierdzewna","T350; zgodnie z wykazem 9016437"),
    ("44961","Opaska kablowa nylonowa 14,5 cala","T350; zgodnie z wykazem 9016437"),
    ("9016802","Zestaw narzędzi montażowych układu kierowniczego","T350; zgodnie z wykazem 9016437"),
    ("1233471","Miernik napięcia linki","T350; zgodnie z wykazem 9016437"),
    ("1234220","Pręt do ustawiania koła","T350; zgodnie z wykazem 9016437")
]
known_t350 = {p.get("part_number"):p for p in t350_part_row.get("verified_oem_parts",[])}
for number, name, fitment in t350_oem_parts:
    known_t350[number] = {"part_number":number,"name":name,"variant":fitment,"source_url":t350_manual,"fitment_status":"manufacturer-listed"}
t350_part_row["verified_oem_parts"] = list(known_t350.values())
t350_part_row["source_status"] = "35 manufacturer-listed Tennant T350 parts from official 9016437 manual; verify 500/600 mm head, options and serial number before ordering"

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
    obj["dataset_version"] = "2026-12-06-alpha-3.41"
for path,obj in ((expanded_path,expanded),(parts_path,parts),(schematic_path,schematics)):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
build = app/"app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config,a = re.subn(r"versionCode\s*=\s*\d+","versionCode = 72",config,count=1)
config,b = re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.41.0-alpha"',config,count=1)
if a != 1 or b != 1: raise SystemExit("Nie udało się ustawić wersji ALFA 3.40.")
build.write_text(config,encoding="utf-8")
print("ALFA 3.41 applied: " + str(len(models)) + " total models; Comac Igea and Tennant T350; 13 image-query angles each; 35 Tennant OEM parts; ordered indexes.")
