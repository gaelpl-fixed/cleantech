from pathlib import Path
import json, re, sys, copy

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
data = repo / "data"
assets = app / "app/src/main/assets"
assets.mkdir(parents=True, exist_ok=True)

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def norm(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")

numatic_path = data / "numatic_models.json"
expanded_path = data / "expanded_manufacturer_models.json"
parts_path = data / "machine_parts_index.json"
schematic_path = data / "machine_schematic_index.json"
numatic, expanded = load(numatic_path), load(expanded_path)
parts, schematics = load(parts_path), load(schematic_path)
models = numatic["models"] + expanded["models"]
by_key = {(m["brand"].lower(), m["model"].lower()): m for m in models}

# Add SC650 as a separate model from SC6500, with only variant-scoped OEM fitments.
sc650_docs = [
    {"title":"Nilfisk SC650 – parts list, exploded drawings and wiring diagrams (55943386)","assembly":"SC650 66D / 71D / 85D / 71C; tank, chassis, drive, brush deck, squeegee and electrical sections","url":"https://www.nilfisk.com/media/vzgnwqp0/en-uk-sc650-parts-list-brochure.pdf","document_type":"parts_manual_and_schematics"},
    {"title":"Nilfisk SC650 – oficjalna instrukcja serwisowa","assembly":"Instrukcja serwisowa; sprawdź wariant i numer seryjny","url":"https://www.nilfisk.com/media/j1rfynbc/en-uk-uki-sc650-service-manual.pdf","document_type":"service_manual"},
    {"title":"Nilfisk SC650 – instrukcja szybkiego uruchomienia 55943388","assembly":"Szybki start dla SC650 66D/71D/85D/71C","url":"https://www.nilfisk.com/media/wt3o3scj/en-uk-sc650-quick-start-guide.pdf","document_type":"quick_start_guide"},
    {"title":"Nilfisk SC650 66D – karta modelu OEM","assembly":"Strona producenta; potwierdź wariant i numer produktu","url":"https://www.nilfisk.com/global/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/large/sc650-66d%2B50000628/","document_type":"manufacturer_product_page"},
]
sc650 = by_key.get(("nilfisk","sc650"))
if sc650 is None:
    template = by_key.get(("nilfisk","sc6500"))
    if template is None:
        raise SystemExit("Brak modelu Nilfisk SC6500 – nie można bezpiecznie utworzyć osobnego SC650.")
    sc650 = copy.deepcopy(template)
    sc650.update({
        "model":"SC650", "type":"Szorowarka prowadzona ręcznie", "product_type":"Walk-Behind",
        "aliases":["SC650 66D","SC650 71D","SC650 85D","SC650 71C"],
        "catalog_identity":"nilfisk-sc650",
        "data_status":"Model OEM SC650; dobór części zależy od wariantu 66D/71D/85D/71C i numeru seryjnego."
    })
    sc650["visual_search_terms"] = [
        "Nilfisk SC650 66D floor scrubber front side rear",
        "Nilfisk SC650 71D walk behind floor scrubber",
        "Nilfisk SC650 85D brush deck squeegee",
        "Nilfisk SC650 71C cylindrical scrubber",
        "Nilfisk SC650 rating plate model serial number",
    ]
    sc650["schematic_search_terms"] = [
        "Nilfisk SC650 66D 71D 85D 71C official exploded parts diagram",
        "Nilfisk SC650 55943386 wiring electrical schematic",
        "Nilfisk SC650 solution tank chassis drive brush deck squeegee parts list",
    ]
    sc650["parts_search_terms"] = [
        "Nilfisk SC650 66D 71D 85D 71C OEM part numbers",
        "Nilfisk SC650 55943386 replacement parts",
        "Nilfisk SC650 brushes squeegee blades motors filters pump",
    ]
    sc650["reference_image_queries"] = []
    expanded["models"].append(sc650)
    models.append(sc650)
    by_key[("nilfisk","sc650")] = sc650
sc650.setdefault("official_documents", [])
seen = {x.get("url") for x in sc650["official_documents"]}
sc650["official_documents"].extend(x for x in sc650_docs if x["url"] not in seen)

# Model-specific OEM resources only. Broad supplier catalogues are not mislabeled as OEM drawings.
document_map = {
    ("numatic","nuc 244nx"): [
        {"title":"Numatic NUC 244NX / 244NX-R / 244NX-RC – rysunek rozstrzelony OEM Rev A15","assembly":"Zespoły, warianty i pozycje części; sprawdź rewizję","url":"https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf","document_type":"exploded_parts_drawing"},
        {"title":"Numatic NUC 244NX – rysunek rozstrzelony EXP-001060","assembly":"Kompletny schemat części OEM","url":"https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf","document_type":"exploded_parts_drawing"},
        {"title":"Numatic NUC 244NX – szczegółowy diagram części, lipiec 2024","assembly":"Uchwyt, sekcja środkowa i podstawa","url":"https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Jul-2024.pdf","document_type":"exploded_parts_drawing"},
        {"title":"Numatic NUC 244NX – rysunek ogólny, luty 2024","assembly":"Zespół ogólny i lista części","url":"https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Feb-2024.pdf","document_type":"exploded_parts_drawing"},
        {"title":"Numatic NUC 244NX – centrum dokumentacji producenta","assembly":"Pakiet dokumentów, rysunki rozstrzelone i wsparcie","url":"https://numaticsupport.com/technical-documents/nuc244nx/","document_type":"manufacturer_support"},
    ],
    ("tennant","t300"): [
        {"title":"Tennant T300 / T300e – Parts Manual Europe 9014524 Rev. 11","assembly":"Rysunki rozstrzelone, wykazy części, warianty i zakresy numerów seryjnych","url":"https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/T300-T300e/operator-parts-manual/9014524.pdf","document_type":"parts_manual_and_schematics"},
        {"title":"Tennant T300 – oficjalna karta produktu i katalog części","assembly":"Szczotki, pady, ssawa, akumulatory i ładowarki; sprawdź konfigurację","url":"https://www.tennantco.com/en_gb/1/machines/scrubbers/product.m-t300---t300e.high-performance-walk-behind-scrubbers.m-t300.html/","document_type":"manufacturer_parts_catalog"},
    ],
    ("taski","swingo 455"): [
        {"title":"TASKI swingo 455B – instrukcja użytkownika V011","assembly":"Instrukcja obsługi; schemat elektryczny wskazany w wykazie części OEM","url":"https://nam.taski.com/wp-content/uploads/2022/06/User-manual-swingo-455B-V011-CH.pdf","document_type":"operator_manual"},
        {"title":"TASKI swingo 455E – ilustrowana karta obsługi i konserwacji","assembly":"Ilustracje maszyny, obsługa i konserwacja; nie jest pełnym katalogiem części","url":"https://nam.taski.com/wp-content/uploads/2020/12/swingo-455E-Wallchart.pdf","document_type":"illustrated_wallchart"},
        {"title":"TASKI – oficjalny portal instrukcji i dokumentacji","assembly":"Wybierz dokładny wariant i numer seryjny","url":"https://taski.com/instructions-use/","document_type":"manufacturer_support"},
    ],
    ("hako","scrubmaster b45"): [
        {"title":"Hako Scrubmaster B45 – polska instrukcja ścienna","assembly":"Ilustracje, elementy obsługi, filtr, ssawa, zbiorniki, szczotka i konserwacja","url":"https://www.hako.pl/upload/files/257/Instrukcja_scienna_Scrubmaster_B45_bez_dozowania.pdf","document_type":"illustrated_wallchart"},
    ],
    ("hako","scrubmaster b70"): [
        {"title":"Hako Scrubmaster B70 CL – instrukcja ścienna","assembly":"Ilustrowana obsługa i konserwacja wariantu B70 CL","url":"https://www.hako.pl/upload/files/164/Instrukcja_scienna_Scrubmaster_B70CL.pdf","document_type":"illustrated_wallchart"},
    ],
    ("ipc","ct15"): [
        {"title":"IPC CT15E – rysunki rozstrzelone i lista części LPTE00541","assembly":"Dotyczy wariantu CT15E; nie przenosić automatycznie na CT15 Li-Ion","url":"https://www.ipcworldwide.com/us/wp-content/uploads/sites/7/2017/11/CT15E-LPTE00541.pdf","document_type":"parts_manual_and_exploded_drawings"},
        {"title":"IPC – oficjalny indeks instrukcji serwisowych","assembly":"Wybierz dokładny model, rynek i wariant","url":"https://www.ipcworldwide.com/us/service-manuals/","document_type":"manufacturer_support"},
    ],
}
for key, docs in document_map.items():
    row = by_key.get(key)
    if row is None:
        raise SystemExit("Brak modelu do przypisania dokumentów: " + str(key))
    row.setdefault("official_documents", [])
    existing = {x.get("url") for x in row["official_documents"]}
    row["official_documents"].extend(x for x in docs if x["url"] not in existing)

# Exact OEM part entries with variant notes. Do not copy generic categories into verified numbers.
sc650_parts = [
("9100003042","Silnik ssący 3-stopniowy 24 V 400 W – zestaw","SC650 66D/71D/85D/71C"),
("9097653000","Szczotki węglowe silnika ssącego","SC650 66D/71D/85D/71C"),
("146063000","Uszczelka","SC650 66D/71D/85D/71C"),
("9100000680","Siłownik liniowy 24 V, skok 100 mm","SC650 66D/71D/85D/71C"),
("9095637000","Sprężyna gazowa 200 N","SC650 66D/71D/85D/71C"),
("9097621000","Podwójne koło skrętne D100×30 – zestaw","SC650 66D/71D/85D/71C"),
("9100002121","Przednie koło napędowe – zestaw","SC650 66D/71D/85D/71C"),
("9097363000","Silnik napędowy 200 W 24 V","SC650 66D/71D/85D/71C"),
("1464434000","Zestaw dwóch szczotek węglowych","SC650 66D/71D/85D/71C"),
("55943437","Potencjometr 100 kΩ – zestaw","SC650 66D/71D/85D/71C"),
("55943439","Wiązka przewodów obudowy dźwigni","SC650 66D/71D/85D/71C"),
("9100000837","Potencjometr 5 kΩ SIP","SC650 66D/71D/85D/71C"),
("55943440","Zestaw zacisku drążka","SC650 66D/71D/85D/71C"),
("9096555000","Elektrozawór 24 V","SC650 66D/71D/85D/71C"),
("9100000860","Filtr wody SIP","SC650 66D/71D/85D/71C"),
("9100000861","Wzmocniona siatka filtra wody SIP","SC650 66D/71D/85D/71C"),
("9097626000","Zawór kulowy kątowy D13 – zestaw","SC650 66D/71D/85D/71C"),
("55943442","Pompa 24 V – zestaw","SC650 66D/71D/85D/71C"),
("9097629000","Linka podnoszenia ssawy 420 mm – zestaw","SC650 66D/71D/85D/71C"),
("9097632000","Zestaw mocowania uchwytu ssawy","SC650 66D/71D/85D/71C"),
("9097635000","Zestaw mocowania gum ssawy 890 mm / 35 in","SC650 66D/71D/71C"),
("9097636000","Zestaw mocowania gum ssawy 1040 mm / 41 in","SC650 85D"),
("9096887000","Zestaw rolek odbojowych","SC650 66D/71D/85D/71C"),
("9097637000","Zestaw mocowania ssawy","SC650 66D/71D/85D/71C"),
("9096883000","Zestaw kół ssawy","SC650 66D/71D/85D/71C"),
("9100000281","Zestaw gum niebrudzących 890 mm / 35 in","SC650 66D/71D/71C"),
("9100000282","Zestaw gum niebrudzących 1040 mm / 41 in","SC650 85D"),
("9099546000","Przekładniowy silnik szczotki 400 W 24 V – zestaw","SC650 66D/71D/85D"),
("9098376000","Zestaw czterech szczotek węglowych","SC650 66D/71D/85D"),
("9097640000","Prawy wielokątny uchwyt szczotki","SC650 66D/71D/85D"),
("9095224000","Osłona przeciwbryzgowa 650 mm / 26 in","SC650 66D"),
("9095345000","Osłona przeciwbryzgowa 750 mm / 28 in","SC650 71D"),
("9097471000","Osłona przeciwbryzgowa 850 mm / 34 in","SC650 85D"),
("9099858000","Silnik elektryczny 600 W 24 V SIP","SC650 71C – szczotka walcowa"),
("L08603949","Zestaw szczotek węglowych","SC650 71C – szczotka walcowa"),
("9098488000","Zestaw rolek odbojowych","SC650 71C"),
("9096731000","Pasek Poly-V prawy","SC650 71C"),
("9095761000","Pasek Poly-V lewy","SC650 71C"),
("9097660000","Zestaw osłon przeciwbryzgowych","SC650 71C"),
("9097659000","Zestaw uchwytów szczotki","SC650 71C"),
("55943448","Zestaw kontrolera interfejsu użytkownika","SC650 66D/71D/85D/71C"),
("55943455","Główny sterownik maszyny","SC650 66D/71D/85D/71C"),
("55943461","Czujnik poziomu detergentu","SC650 66D/71D/85D/71C"),
("9100002398","Pompa perystaltyczna mieszania detergentu 24 V SIP","SC650 66D/71D/85D/71C"),
]
t300_parts = [
("1213035","Szczotka polipropylenowa 17 in / 43 cm","T300; głowica tarczowa 43 cm"),
("1213032","Szczotka polipropylenowa 20 in / 51 cm","T300; głowica tarczowa 51 cm"),
("1213040","Szczotka polipropylenowa 12 in / 30 cm","T300; głowica tarczowa 30 cm"),
("1212762","Szczotka polipropylenowa 53 cm","T300; głowica walcowa"),
("17261","Pad czyszczący 3M czerwony 20 in / 51 cm","T300; odpowiednia głowica i uchwyt pada"),
("1074740","Pad orbitalny Green Turf, opakowanie 4 szt.","T300; tylko konfiguracja orbitalna"),
("1217830","Uchwyt pada orbitalnego z paskami Velcro","T300; tylko konfiguracja orbitalna"),
("1203954","Przednia guma ssawy Linatex 500 mm","T300/T300e; potwierdź wariant ssawy"),
("1203953","Tylna guma ssawy Linatex 500 mm","T300/T300e; potwierdź wariant ssawy"),
("9014179","Zestaw obsługowy / maintenance parts kit","T300; zestaw zgodny z kartą producenta"),
("1015046","Akumulator mokry 12 V 155 Ah","T300; konfiguracja zgodna z instalacją baterii"),
("1202261","Ładowarka 24 V DC 13 A – zastąpiona przez 1242853","T300; numer zastąpiony, sprawdź aktualny zamiennik"),
("1212837","Ładowarka zewnętrzna 24 V DC / 13 A, 100–240 VAC","T300; konfiguracja ładowarki zewnętrznej"),
]
parts_by_id = {x["machine_id"]: x for x in parts["models"]}
if "nilfisk-sc650" not in parts_by_id:
    template = parts_by_id.get("nilfisk-sc6500")
    if template is None:
        raise SystemExit("Brak szablonu części Nilfisk SC6500")
    row = copy.deepcopy(template)
    row["machine_id"], row["brand"], row["model"] = "nilfisk-sc650", "Nilfisk", "SC650"
    row["verified_oem_parts"] = []
    row["source_status"] = "verified_oem_parts_from_Nilfisk_55943386; variant_and_serial_check_required"
    parts["models"].append(row)
    parts_by_id["nilfisk-sc650"] = row
nilfisk_url = "https://www.nilfisk.com/media/vzgnwqp0/en-uk-sc650-parts-list-brochure.pdf"
scrow = parts_by_id["nilfisk-sc650"]
verified = {x.get("part_number"): x for x in scrow.get("verified_oem_parts", [])}
for number, name, variant in sc650_parts:
    verified[number] = {"part_number":number,"name":name,"variant":variant,"source_url":nilfisk_url,"fitment_status":"manufacturer-listed"}
scrow["verified_oem_parts"] = list(verified.values())
trow = parts_by_id.get("tennant-t300")
if trow is None:
    raise SystemExit("Brak indeksu części Tennant T300")
tennant_url = "https://www.tennantco.com/en_gb/1/machines/scrubbers/product.m-t300---t300e.high-performance-walk-behind-scrubbers.m-t300.html/"
tverified = {x.get("part_number"): x for x in trow.get("verified_oem_parts", [])}
for number, name, variant in t300_parts:
    tverified[number] = {"part_number":number,"name":name,"variant":variant,"source_url":tennant_url,"fitment_status":"manufacturer-listed"}
trow["verified_oem_parts"] = list(tverified.values())
trow["source_status"] = "verified_oem_parts_included; serial_and_configuration_check_required"

# Equal model coverage: same image angles, search depth and generic part families for every record.
view_prompts = [
("front","front three-quarter full machine view"),
("left-side","left side full profile"),
("right-side","right side full profile"),
("rear","rear full machine view"),
("controls","operator controls and handle close up"),
("nameplate","rating plate model and serial number close up"),
("brush-deck","brush deck or roller underside close up"),
("squeegee","squeegee assembly close up"),
("tank","solution and recovery tanks"),
("front-left","front left three-quarter view"),
("front-right","front right three-quarter view"),
("rear-left","rear left three-quarter view"),
("rear-right","rear right three-quarter view"),
]
extra_families = [
"silnik ssący / turbina",
"pompa roztworu / elektrozawór",
"sterownik / wiązka elektryczna",
"elementy mocujące / uszczelnienia",
]
base_families = [
"szczotka / pad / szczotka walcowa",
"listwy gumowe ssawy",
"filtr zbiornika / filtr ssania",
"wąż ssący i przewody",
"uszczelki i zawory",
"akumulator i ładowarka",
"koła i rolki",
"silnik szczotki / napęd",
]
for m in models:
    key = m["brand"] + " " + m["model"]
    m["catalog_identity"] = norm(key)
    refs = m.setdefault("reference_image_queries", [])
    have = {x.get("view") for x in refs if isinstance(x, dict)}
    for view, detail in view_prompts:
        if view not in have:
            refs.append({"view":view,"query":key + " floor cleaning machine " + detail})
    m["schematic_search_terms"] = list(dict.fromkeys(m.get("schematic_search_terms", []) + [
        key + " official exploded parts diagram",
        key + " official wiring electrical schematic",
        key + " manufacturer service manual technical drawing",
        key + " OEM parts manual exploded assembly drawing",
        key + " official repair manual revision serial number",
        key + " technical parts catalogue machine variant",
    ]))
    m["parts_search_terms"] = list(dict.fromkeys(m.get("parts_search_terms", []) + [
        key + " official OEM spare parts catalog",
        key + " brushes pads squeegee blades filters replacement parts",
        key + " parts list exploded view",
        key + " manufacturer replacement part numbers",
        key + " maintenance kit battery charger motor pump",
        key + " serial number variant compatible spare parts",
    ]))
    m["data_status"] = m.get("data_status") or "Katalog modelu; zgodność części i dokumentów wymaga potwierdzenia dla wariantu i numeru seryjnego."

for row in parts["models"]:
    existing = {x.get("category","").strip().lower() for x in row.get("part_families", [])}
    for category in base_families + extra_families:
        if category.lower() not in existing:
            row.setdefault("part_families", []).append({
                "category":category,"part_number":None,"fitment_status":"unverified",
                "verification_note":"Rodzina wyszukiwawcza, nie potwierdzony numer OEM. Sprawdź dokładny model, wariant, szerokość roboczą i numer seryjny."
            })
            existing.add(category.lower())

# Rebuild both indexes in the exact catalogue order. Document URL order is preserved as stored.
old_schematics = {x["catalog_identity"]: x for x in schematics["models"]}
old_parts = {x["machine_id"]: x for x in parts["models"]}
ordered_schematics, ordered_parts = [], []
for m in models:
    identity = norm(m["brand"] + "-" + m["model"])
    old = old_schematics.get(identity, {})
    urls = [d.get("url") for d in m.get("official_documents", []) if d.get("url","").startswith("https://")]
    urls += old.get("official_document_urls", [])
    urls = list(dict.fromkeys(urls))
    ordered_schematics.append({
        "brand":m["brand"],"model":m["model"],"catalog_identity":identity,
        "official_document_urls":urls,
        "schematic_search_terms":list(dict.fromkeys(old.get("schematic_search_terms",[]) + m.get("schematic_search_terms",[]))),
        "parts_search_terms":list(dict.fromkeys(old.get("parts_search_terms",[]) + m.get("parts_search_terms",[]))),
    })
    part = old_parts.get(identity)
    if part is None:
        raise SystemExit("Brak wpisu części dla modelu: " + identity)
    ordered_parts.append(part)
parts["models"] = ordered_parts
schematics["models"] = ordered_schematics

# Verify one-to-one identity and part provenance before writing.
ids = [norm(m["brand"] + "-" + m["model"]) for m in models]
if len(ids) != len(set(ids)): raise SystemExit("Powielone identyfikatory modeli")
if [x["catalog_identity"] for x in schematics["models"]] != ids: raise SystemExit("Kolejność / powiązanie indeksu schematów niezgodne z katalogiem")
if [x["machine_id"] for x in parts["models"]] != ids: raise SystemExit("Kolejność / powiązanie indeksu części niezgodne z katalogiem")
for row in parts["models"]:
    nums = [x.get("part_number") for x in row.get("verified_oem_parts",[])]
    if len(nums) != len(set(nums)): raise SystemExit("Powielony numer OEM: " + row["machine_id"])
    for item in row.get("verified_oem_parts",[]):
        if not item.get("part_number") or not item.get("source_url","").startswith("https://"):
            raise SystemExit("Niepełny wpis OEM: " + row["machine_id"])

# Update the generated Android source: one generic document panel, no privileged NUC shortcut.
main = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")
source = source.replace(
"private fun officialDocumentsForMachine(context: android.content.Context, machine: Machine): List<IndexedMachineDocument>",
"private fun indexedDocumentsForMachine(context: android.content.Context, machine: Machine): List<IndexedMachineDocument>"
)
source = source.replace(
"machine?.let { officialDocumentsForMachine(context, it) } ?: emptyList()",
"machine?.let { indexedDocumentsForMachine(context, it) } ?: emptyList()"
)
if "private fun indexedDocumentsForMachine(context: android.content.Context, machine: Machine)" not in source:
    raise SystemExit("Nie znaleziono helpera dokumentów z ALFA 3.37.")
if "machine?.let { indexedDocumentsForMachine(context, it) }" not in source:
    raise SystemExit("Nie znaleziono wywołania helpera dokumentów.")

# Remove the old non-NUC document card inserted in 3.32; 3.37 generic panel replaces it.
old_card = '        if (machine != null && !listOf("numatic|nuc 244nx","numatic|nuc 244nx-r","numatic|244nx-rc").any { sameDiagramMachineId(selectedMachineId,it) }) {'
start = source.find(old_card)
if start >= 0:
    end = source.find('        if (machine != null) {', start + len(old_card))
    if end < 0: raise SystemExit("Nie znaleziono końca starej karty dokumentów.")
    source = source[:start] + source[end:]

# Remove NUC-only shortcut and NUC-only highlighted panel.
button = '''        item {
            OutlinedButton(
                onClick = { selectedMachineId = "numatic|nuc 244nx"; selectedDiagramId = "" },
                modifier = Modifier.fillMaxWidth()
            ) { Text("Pokaż dokumentację Numatic NUC 244NX") }
        }
'''
source = source.replace(button, "")
special = '        if (listOf("numatic|nuc 244nx","numatic|nuc 244nx-r","numatic|244nx-rc").any { sameDiagramMachineId(selectedMachineId,it) }) {'
start = source.find(special)
if start >= 0:
    end = source.find('        item { Text("Zapisane schematy"', start)
    if end < 0: raise SystemExit("Nie znaleziono końca wyróżnionej sekcji NUC.")
    source = source[:start] + source[end:]
if "Pokaż dokumentację Numatic NUC 244NX" in source or special in source:
    raise SystemExit("Pozostał wyróżniony element NUC w interfejsie.")

# Use model-level uniform sampling when OCR has no reliable preference; do not balance by brand.
candidate_pattern = re.compile(r"private fun balancedMachineCandidates\([\s\S]*?\n}\n")
candidate = '''private fun balancedMachineCandidates(
    catalog: List<Machine>,
    preferred: List<Machine>,
    limit: Int = 18
): List<Machine> {
    val source = (if (preferred.isNotEmpty()) preferred else catalog)
        .distinctBy { it.brand.trim().lowercase() + "|" + it.model.trim().lowercase() }
    if (preferred.isNotEmpty()) return source.take(limit)
    return source.shuffled(kotlin.random.Random(System.nanoTime())).take(limit)
}

'''
source, count = candidate_pattern.subn(candidate, source, count=1)
if count != 1: raise SystemExit("Nie udało się zastąpić ważenia producentów równym doborem modeli.")

# No machine is preselected or given a shortcut. The user chooses any model from the same list.
source, selected_count = re.subn(
    r'var selectedMachineId by remember \{ mutableStateOf\(machineCatalog\.firstOrNull\(\)\?\.let \{ .+? \}\.orEmpty\(\)\) \}',
    'var selectedMachineId by remember { mutableStateOf("") }',
    source,
    count=1
)
if selected_count != 1:
    raise SystemExit("Nie udało się wyzerować domyślnego wyboru modelu.")


# Add a generic OEM PDF cache to the same panel for every model, in index order.
download_helper = r'''
private suspend fun downloadOfficialMachineDocument(url: String, target: File): Long = withContext(Dispatchers.IO) {
    val parsed = URL(url)
    val allowedHosts = setOf(
        "cdn.numatic.com", "numatic.net.au", "numaticsupport.com", "c3.thirdlight.com",
        "nilfisk.com", "www.nilfisk.com", "tennantco.com", "www.tennantco.com",
        "taski.com", "www.taski.com", "nam.taski.com", "hako.pl", "www.hako.pl",
        "ipcworldwide.com", "www.ipcworldwide.com"
    )
    require(parsed.protocol.equals("https", true) && parsed.host.lowercase() in allowedHosts) {
        "Źródło dokumentu OEM spoza dozwolonej listy producentów."
    }
    val connection = (parsed.openConnection() as HttpURLConnection).apply {
        requestMethod = "GET"; connectTimeout = 15000; readTimeout = 30000
        instanceFollowRedirects = true
        setRequestProperty("User-Agent", "AML-CleanTech-by-GAEL/3.39 (Android app)")
    }
    try {
        if (connection.responseCode !in 200..299) error("Serwer OEM zwrócił HTTP " + connection.responseCode + ".")
        val bytes = connection.inputStream.use { input ->
            val output = java.io.ByteArrayOutputStream()
            val buffer = ByteArray(8192)
            var total = 0
            while (true) {
                val count = input.read(buffer)
                if (count < 0) break
                total += count
                require(total <= 30 * 1024 * 1024) { "Dokument przekracza limit 30 MB." }
                output.write(buffer, 0, count)
            }
            output.toByteArray()
        }
        require(bytes.size > 5 && bytes.copyOfRange(0, 5).toString(Charsets.US_ASCII) == "%PDF-") {
            "Źródło nie zwróciło prawidłowego pliku PDF."
        }
        target.parentFile?.mkdirs()
        FileOutputStream(target).use { it.write(bytes) }
        bytes.size.toLong()
    } finally { connection.disconnect() }
}
'''
anchor = "private fun sameDiagramMachineId(left: String, right: String): Boolean ="
if "private suspend fun downloadOfficialMachineDocument" not in source:
    if anchor not in source: raise SystemExit("Brak punktu wstawienia pobierania PDF.")
    source = source.replace(anchor, download_helper + "\n" + anchor, 1)
query_line = 'val officialMachineDocuments = remember(selectedMachineId, machineCatalog) { machine?.let { indexedDocumentsForMachine(context, it) } ?: emptyList() }'
if query_line not in source: raise SystemExit("Brak listy dokumentów OEM w UI.")
download_line = '    val downloadableMachineDocuments = remember(officialMachineDocuments) { officialMachineDocuments.filter { Uri.parse(it.url).path?.lowercase()?.endsWith(".pdf") == true } }'
if download_line not in source:
    source = source.replace(query_line, query_line + "\n" + download_line, 1)
source = source.replace(
    '"Dokumenty znalezione w indeksie OEM: " + officialMachineDocuments.size + ". Otwierają się ze źródła producenta; nie są automatycznie zapisywane offline."',
    '"Dokumenty są wyświetlane w kolejności zapisanej w bazie. Dostępne pliki PDF można pobrać do pamięci offline."'
)
ui_loop = '''                            officialMachineDocuments.forEach { document ->
                                TextButton(onClick = {
                                    runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(document.url))) }
                                        .onFailure { status = "Nie można otworzyć dokumentu: " + (it.localizedMessage ?: "błąd") }
                                }, modifier = Modifier.fillMaxWidth()) { Text(document.title, maxLines = 2) }
                            }'''
ui_download = ui_loop + '''
                            if (downloadableMachineDocuments.isNotEmpty()) {
                                Button(
                                    enabled = !officialDiagramLoading,
                                    modifier = Modifier.fillMaxWidth(),
                                    onClick = {
                                        officialDiagramLoading = true
                                        officialDiagramStatus = "Pobieranie dokumentów OEM do pamięci offline…"
                                        diagramScope.launch {
                                            var downloaded = 0; var skipped = 0; var errors = 0
                                            val directory = File(context.filesDir, "technical_diagrams").apply { mkdirs() }
                                            downloadableMachineDocuments.forEach { document ->
                                                if (diagrams.any { it.machineId == selectedMachineId && it.source == document.url }) skipped++
                                                else {
                                                    val target = File(directory, "OEM_" + UUID.randomUUID().toString() + ".pdf")
                                                    try {
                                                        downloadOfficialMachineDocument(document.url, target)
                                                        dao.saveTechnicalDiagram(TechnicalDiagramEntity(
                                                            UUID.randomUUID().toString(), selectedMachineId, document.title,
                                                            "Dokument OEM – PDF", target.absolutePath, document.url
                                                        ))
                                                        downloaded++
                                                    } catch (_: Exception) { target.delete(); errors++ }
                                                }
                                            }
                                            officialDiagramStatus = "PDF offline: pobrano " + downloaded + " • już zapisane " + skipped + " • błędy " + errors + "."
                                            officialDiagramLoading = false
                                        }
                                    }
                                ) { Text(if (officialDiagramLoading) "Pobieranie…" else "Pobierz PDF-y OEM do pamięci offline") }
                            }
                            Text(officialDiagramStatus, style = MaterialTheme.typography.bodySmall)'''
if "Pobierz PDF-y OEM do pamięci offline" not in source:
    if ui_loop not in source: raise SystemExit("Brak wspólnej listy dokumentów do dodania pobierania.")
    source = source.replace(ui_loop, ui_download, 1)
if "indexedDocumentsForMachine" not in source or "officialMachineDocuments.forEach" not in source:
    raise SystemExit("Niekompletna wspólna obsługa dokumentów.")

# Persist model catalogue and indexes in the same exact order, with equal coverage for every model.
version = "2026-12-06-alpha-3.39"
for obj in (numatic, expanded, parts, schematics):
    obj["dataset_version"] = version
for path, obj in ((numatic_path,numatic),(expanded_path,expanded),(parts_path,parts),(schematic_path,schematics)):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for filename in ("numatic_models.json","expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"):
    (assets / filename).write_text((data / filename).read_text(encoding="utf-8"), encoding="utf-8")

build = app / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, a = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 70", config, count=1)
config, b = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.39.0-alpha"', config, count=1)
if a != 1 or b != 1: raise SystemExit("Nie udało się ustawić wersji 3.39.")
build.write_text(config, encoding="utf-8")
main.write_text(source, encoding="utf-8")
print("ALFA 3.39 applied: " + str(len(numatic["models"])) + " Numatic + " + str(len(expanded["models"])) +
      " other models; " + str(len(schematics["models"])) + " ordered schematic links; " +
      str(len(parts["models"])) + " ordered parts links; " + str(len(sc650_parts)) +
      " SC650 OEM part numbers; " + str(len(t300_parts)) + " T300 OEM part numbers; 13 image-query angles per model.")
