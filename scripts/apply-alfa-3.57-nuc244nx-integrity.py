from pathlib import Path
import json, re, sys, xml.etree.ElementTree as ET

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
data = repo / "data"
assets = app / "app/src/main/assets"
assets.mkdir(parents=True, exist_ok=True)

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")

numatic_path = data / "numatic_models.json"
expanded_path = data / "expanded_manufacturer_models.json"
parts_path = data / "machine_parts_index.json"
schematic_path = data / "machine_schematic_index.json"
numatic = read_json(numatic_path)
expanded = read_json(expanded_path)
parts = read_json(parts_path)
schematics = read_json(schematic_path)

models = numatic["models"]
standard = next((m for m in models if m.get("brand", "").lower() == "numatic" and re.sub(r"\s+", "", m.get("model", "")).lower() == "nuc244nx"), None)
rc = next((m for m in models if m.get("brand", "").lower() == "numatic" and re.sub(r"[\s-]+", "", m.get("model", "")).lower() in ("244nxrc", "nuc244nxrc")), None)
if standard is None or rc is None:
    raise SystemExit("ALFA 3.57: canonical Numatic data must contain separate NUC 244NX and 244NX-RC records.")

# Keep the standard NUC 244NX and the RC as two exact identities; remove ambiguous cross-variant OCR aliases.
standard["model"] = "NUC 244NX"
standard["aliases"] = ["NUC244NX", "NUC 244 NX", "NUC-244NX", "244NX", "244 NX"]
standard["data_status"] = "Osobny model NUC 244NX (bez RC). Części i schematy przypisane wyłącznie do wersji standardowej; przed zamówieniem sprawdź rewizję i numer seryjny."
standard["schematic_search_terms"] = list(dict.fromkeys(standard.get("schematic_search_terms", []) + [
    "Numatic NUC 244NX DRW-35252 general exploded drawing 913433",
    "Numatic NUC 244NX DRW-31385 mid section assembly exploded drawing 911919",
    "Numatic NUC 244NX DRW-35076 handle assembly exploded drawing",
    "Numatic NUC 244NX DRW-34941 wiring diagram",
    "Numatic NUC 244NX DRW-35236 base assembly drawing",
    "Numatic NUC 244NX DRW-31959 squeegee assembly drawing",
    "Numatic NUC 244NX DRW-36183 DE base assembly drawing",
    "Numatic NUC 244NX official technical support document packet and CAS exploded drawings"
]))
standard["parts_search_terms"] = list(dict.fromkeys(standard.get("parts_search_terms", []) + [
    "Numatic NUC 244NX OEM parts 913837 separator assembly 913827 waste tank kit",
    "Numatic NUC 244NX clean tank parts 913825 913829 915563",
    "Numatic NUC 244NX handle and control parts 913337 914006 913996",
    "Numatic NUC 244NX squeegee 913830 base assembly 913432",
    "Numatic NUC 244NX port filter 911286 ball shut off 913835 gasket kit 914741"
]))
standard_docs = [
    {"title":"Numatic NUC 244NX – oficjalny pakiet dokumentacji technicznej i rysunki rozstrzelone", "assembly":"Strona wsparcia producenta; dokument packet, CAS exploded drawings, instrukcje i materiały serwisowe", "url":"https://numaticsupport.com/technical-documents/nuc244nx/", "document_type":"manufacturer_technical_support"},
    {"title":"Numatic NUC 244NX – szczegółowe rysunki rozstrzelone i wykaz części (wydanie sierpień 2024)", "assembly":"DRW-35252, DRW-31385, DRW-35076 i powiązane zespoły; numery OEM przypisane do NUC 244NX", "url":"https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Aug-2024.pdf", "document_type":"oem_parts_manual_and_exploded_drawings"},
    {"title":"Numatic NUC 244NX – interaktywny model identyfikacji części", "assembly":"Interaktywny model producenta do identyfikacji pozycji; wymaga połączenia internetowego", "url":"https://numaticsupport.com/nuc244nx-interactive-3d-model-for-part-identification/", "document_type":"manufacturer_interactive_parts_model"}
]
standard.setdefault("official_documents", [])
known = {d.get("url") for d in standard["official_documents"]}
standard["official_documents"].extend(d for d in standard_docs if d["url"] not in known)
standard.setdefault("reference_image_queries", [])
for view, detail in [
    ("front", "front full machine view"),
    ("rear", "rear full machine view"),
    ("left-side", "left side full profile"),
    ("right-side", "right side full profile"),
    ("front-left", "front left three quarter view"),
    ("front-right", "front right three quarter view"),
    ("controls", "handle and control panel close up"),
    ("nameplate", "rating plate NUC 244NX model serial number close up"),
    ("brush-deck", "twin brush deck underside close up"),
    ("squeegee", "squeegee assembly close up"),
    ("recovery-tank", "recovery tank and separator detail"),
    ("clean-water-tank", "clean water tank and valves detail"),
    ("battery", "36V battery compartment detail"),
    ("handle", "handle assembly close up"),
    ("base", "machine base assembly underside")
]:
    if not any(x.get("view") == view for x in standard["reference_image_queries"]):
        standard["reference_image_queries"].append({"view":view,"query":"Numatic NUC 244NX standard non-RC floor scrubber " + detail})

rc["model"] = "244NX-RC"
rc["aliases"] = ["NUC244NX-RC", "NUC 244NX RC", "244 NX RC", "244NX RC"]
rc["data_status"] = "Osobny model 244NX-RC. Nie dziedziczy numerów OEM ani schematów NUC 244NX bez odrębnego potwierdzenia producenta."
rc["schematic_search_terms"] = list(dict.fromkeys(rc.get("schematic_search_terms", []) + [
    "Numatic NUC244NX-RC official technical support packet",
    "Numatic NUC244NX-RC interactive spares model exploded drawings",
    "Numatic 244NX-RC manufacturer wiring and service documentation"
]))
rc["parts_search_terms"] = list(dict.fromkeys(rc.get("parts_search_terms", []) + [
    "Numatic 244NX-RC dedicated interactive spare parts model",
    "Numatic NUC244NX-RC OEM parts list verify RC-specific serial range"
]))
rc_docs = [
    {"title":"Numatic NUC244NX-RC – oddzielna dokumentacja techniczna producenta", "assembly":"Dedykowany pakiet RC i rysunki exploded; nie używać jako dokumentacji standardowego NUC 244NX", "url":"https://numaticsupport.com/technical-documents/nuc244nx-rc/", "document_type":"manufacturer_technical_support"},
    {"title":"Numatic 244NX-RC – Nu-Assist i dedykowany interaktywny wykaz części", "assembly":"Dokument packet i interaktywny model spares dla wersji RC", "url":"https://numaticsupport.com/nu-assist/nuc244nx-rc/", "document_type":"manufacturer_interactive_parts_model"}
]
rc.setdefault("official_documents", [])
rc_known = {d.get("url") for d in rc["official_documents"]}
rc["official_documents"].extend(d for d in rc_docs if d["url"] not in rc_known)

part_rows = parts["models"]
standard_id = slug("Numatic NUC 244NX")
rc_id = slug("Numatic 244NX-RC")
standard_parts = next((x for x in part_rows if x.get("machine_id") == standard_id), None)
rc_parts = next((x for x in part_rows if x.get("machine_id") == rc_id), None)
if standard_parts is None or rc_parts is None:
    raise SystemExit("ALFA 3.57: separate NUC 244NX / 244NX-RC part-index rows missing.")

pdf = "https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Aug-2024.pdf"
additional_oem = [
    ("913837", "NUC244NX separator assembly", "NUC 244NX; mid-section assembly DRW-31385"),
    ("913825", "CSD P5 clean tank blow moulding", "NUC 244NX; mid-section assembly DRW-31385"),
    ("913829", "Clean water tank valves set of 2", "NUC 244NX; mid-section assembly DRW-31385"),
    ("219569", "No.8 x 1/2 inch stainless steel Plastite screw", "NUC 244NX; mid-section assembly DRW-31385"),
    ("911534", "Waste tank shelf moulding", "NUC 244NX; mid-section assembly DRW-31385"),
    ("911786", "Foam pad 40 x 10 x 2 mm", "NUC 244NX; mid-section assembly DRW-31385"),
    ("913483", "Waste tank support moulding printed Numatic 244NX", "NUC 244NX; mid-section assembly DRW-31385")
]
oem = {str(x.get("part_number")): x for x in standard_parts.get("verified_oem_parts", [])}
for number, name, variant in additional_oem:
    oem[number] = {"part_number":number,"name":name,"variant":variant,"source_url":pdf,"fitment_status":"manufacturer-listed"}
standard_parts["verified_oem_parts"] = list(oem.values())
standard_parts["source_status"] = "OEM Numatic exploded drawings: general assembly DRW-35252 and mid-section DRW-31385; verify revision and serial number."
standard_parts.setdefault("part_families", [])
extra_families = [
    "separator assembly and port filter disc",
    "clean-water tank moulding, cap and valve set",
    "waste-tank shelf and support mouldings",
    "handle assembly, handle PCB and control switches",
    "base assembly and brush-deck components",
    "squeegee assembly and recovery hoses",
    "ball shut-off assembly and gasket seal kit",
    "battery and battery/control PCB assembly"
]
family_names = {x.get("category","").lower() for x in standard_parts["part_families"]}
for name in extra_families:
    if name.lower() not in family_names:
        standard_parts["part_families"].append({
            "category":name,
            "part_number":None,
            "fitment_status":"unverified",
            "verification_note":"Rodzina przypisana do standardowego NUC 244NX na podstawie układu zespołów; numer OEM i zgodność konkretnej rewizji wymagają sprawdzenia w rysunku producenta."
        })
standard_parts["source_status"] += " Added seven additional manufacturer-listed OEM part numbers from DRW-31385."
# Never copy standard-model OEM numbers into the RC record.
rc_numbers = {str(x.get("part_number")) for x in rc_parts.get("verified_oem_parts", [])}
standard_numbers = {str(x.get("part_number")) for x in standard_parts["verified_oem_parts"]}
if rc_numbers & standard_numbers:
    raise SystemExit("ALFA 3.57: detected shared NUC 244NX / RC OEM part numbers without an explicit cross-fitment record.")
if rc_parts.get("verified_oem_parts"):
    raise SystemExit("ALFA 3.57: RC row unexpectedly contains OEM parts; require dedicated RC source validation before import.")

schematic_rows = schematics["models"]
schematic_by_id = {x.get("catalog_identity"): x for x in schematic_rows}
for model in (standard, rc):
    identity = slug(model["brand"] + "-" + model["model"])
    row = schematic_by_id.get(identity)
    if row is None:
        raise SystemExit("ALFA 3.57: missing schematic index row " + identity)
    row["schematic_search_terms"] = list(dict.fromkeys(row.get("schematic_search_terms", []) + model.get("schematic_search_terms", [])))
    row["parts_search_terms"] = list(dict.fromkeys(row.get("parts_search_terms", []) + model.get("parts_search_terms", [])))
    row["official_document_urls"] = list(dict.fromkeys(row.get("official_document_urls", []) + [d["url"] for d in model.get("official_documents", []) if d.get("url","").startswith("https://")]))

# Canonical catalog identity, part index and schematic index must remain in the same model order.
all_models = models + expanded["models"]
ids = [slug(x["brand"] + "-" + x["model"]) for x in all_models]
if len(ids) != len(set(ids)):
    raise SystemExit("ALFA 3.57: duplicate machine identities.")
if [x["machine_id"] for x in part_rows] != ids:
    raise SystemExit("ALFA 3.57: part index model order mismatch.")
if [x["catalog_identity"] for x in schematic_rows] != ids:
    raise SystemExit("ALFA 3.57: schematic index model order mismatch.")

numatic["dataset_version"] = "2026-12-07-alpha-3.57"
parts["dataset_version"] = "2026-12-07-alpha-3.57"
schematics["dataset_version"] = "2026-12-07-alpha-3.57"
for path, obj in ((numatic_path, numatic), (parts_path, parts), (schematic_path, schematics)):
    write_json(path, obj)
    write_json(assets / path.name, obj)

main = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")
tree_old = 'val identificationTree = machineCatalog.groupBy { it.brand }.toSortedMap()'
tree_new = '''val standardNuc244Nx = machineCatalog.firstOrNull {
        it.brand.equals("Numatic", true) && it.model.replace(" ", "").equals("NUC244NX", true)
    } ?: Machine(
        brand = "Numatic", model = "NUC 244NX", type = "Walk-Behind",
        note = "Oddzielny model standardowy — nie jest wersją RC",
        variant = "Standard / non-RC",
        specs = listOf("Model: NUC 244NX", "Dokumentacja i części: osobny indeks OEM"),
        dataStatus = "Osobny model standardowy NUC 244NX; nie łączyć z 244NX-RC",
        productGroup = "Szorowarki"
    )
    val identificationTree = (machineCatalog + standardNuc244Nx)
        .distinctBy { it.brand.trim().lowercase() + "|" + it.model.trim().lowercase() }
        .groupBy { it.brand }.toSortedMap()'''
if source.count(tree_old) != 1:
    raise SystemExit("ALFA 3.57: identification tree anchor missing or duplicated.")
source = source.replace(tree_old, tree_new, 1)
tree_start = source.index("val identificationTree =")
tree_end = source.index("val manualMatches", tree_start)
tree_region = source[tree_start:tree_end]
old_label = "Text(machine.model, modifier = Modifier.weight(1f))"
new_label = '''Text(
                                        when {
                                            machine.brand.equals("Numatic", true) && machine.model.replace(" ", "").equals("NUC244NX", true) -> "NUC 244NX • wersja standardowa"
                                            machine.brand.equals("Numatic", true) && machine.model.replace(" ", "").replace("-", "").equals("244NXRC", true) -> "NUC 244NX-RC • wersja RC"
                                            else -> machine.model
                                        },
                                        modifier = Modifier.weight(1f)
                                    )'''
if tree_region.count(old_label) != 1:
    raise SystemExit("ALFA 3.57: tree model label anchor missing or duplicated.")
source = source[:tree_start] + tree_region.replace(old_label, new_label, 1) + source[tree_end:]

# Add runtime integrity reporting for the bundled model/parts/schematic indexes.
call = "seedOfflineCatalogIndexes(applicationContext, dao)"
if source.count(call) != 1:
    raise SystemExit("ALFA 3.57: offline seeder startup call missing or duplicated.")
source = source.replace(call, call + '''
            val offlineIntegrityIssues = validateOfflineCatalogAssets(applicationContext)
            if (offlineIntegrityIssues.isEmpty()) {
                android.util.Log.i("OfflineCatalogIntegrity", "OK: model, parts and schematic indexes are consistent.")
            } else {
                android.util.Log.e("OfflineCatalogIntegrity", offlineIntegrityIssues.joinToString(" | "))
            }''', 1)
main.write_text(source, encoding="utf-8")

seed_file = app / "app/src/main/java/pl/cleantech/app/OfflineCatalogSeeder.kt"
seed = seed_file.read_text(encoding="utf-8")
if "fun validateOfflineCatalogAssets" not in seed:
    seed += r'''

fun validateOfflineCatalogAssets(context: Context): List<String> = runCatching {
    val issues = mutableListOf<String>()
    fun read(name: String) = JSONObject(context.assets.open(name).bufferedReader(Charsets.UTF_8).use { it.readText() })
    fun identity(brand: String, model: String) =
        (brand.trim() + "-" + model.trim()).lowercase(Locale.ROOT)
            .replace(Regex("[^a-z0-9]+"), "-").trim('-')
    val numatic = read("numatic_models.json").getJSONArray("models")
    val expanded = read("expanded_manufacturer_models.json").getJSONArray("models")
    val expected = linkedMapOf<String, Pair<String, String>>()
    for (array in listOf(numatic, expanded)) for (i in 0 until array.length()) {
        val row = array.optJSONObject(i) ?: continue
        val brand = row.optString("brand").trim()
        val model = row.optString("model").trim()
        if (brand.isBlank() || model.isBlank()) continue
        val key = identity(brand, model)
        if (expected.put(key, brand to model) != null) issues += "Powtórzony model: $key"
    }
    val parts = read("machine_parts_index.json").getJSONArray("models")
    val partIds = mutableSetOf<String>()
    val partRows = mutableMapOf<String, org.json.JSONObject>()
    for (i in 0 until parts.length()) {
        val row = parts.optJSONObject(i) ?: continue
        val id = row.optString("machine_id")
        if (!partIds.add(id)) issues += "Powtórzony indeks części: $id"
        partRows[id] = row
        if (id !in expected.keys) issues += "Części bez modelu: $id"
        val oem = row.optJSONArray("verified_oem_parts")
        val numbers = mutableSetOf<String>()
        if (oem != null) for (j in 0 until oem.length()) {
            val item = oem.optJSONObject(j) ?: continue
            val number = item.optString("part_number")
            if (number.isBlank() || !numbers.add(number)) issues += "Brak lub duplikat numeru OEM: $id/$number"
            if (!item.optString("source_url").startsWith("https://")) issues += "Brak źródła OEM: $id/$number"
        }
    }
    val schematics = read("machine_schematic_index.json").getJSONArray("models")
    val schematicIds = mutableSetOf<String>()
    for (i in 0 until schematics.length()) {
        val row = schematics.optJSONObject(i) ?: continue
        val id = row.optString("catalog_identity")
        if (!schematicIds.add(id)) issues += "Powtórzony indeks schematów: $id"
        if (id !in expected.keys) issues += "Schemat bez modelu: $id"
    }
    if (partIds != expected.keys) issues += "Niepełne powiązanie modeli z indeksem części"
    if (schematicIds != expected.keys) issues += "Niepełne powiązanie modeli z indeksem schematów"
    val plainId = identity("Numatic", "NUC 244NX")
    val rcId = identity("Numatic", "244NX-RC")
    if (plainId !in expected.keys) issues += "Brak standardowego NUC 244NX"
    if (rcId !in expected.keys) issues += "Brak osobnego NUC 244NX-RC"
    val plainOem = partRows[plainId]?.optJSONArray("verified_oem_parts")
    if (plainOem == null || plainOem.length() < 18) issues += "Niepełna lista OEM standardowego NUC 244NX"
    val rcOem = partRows[rcId]?.optJSONArray("verified_oem_parts")
    if (rcOem != null && rcOem.length() > 0) issues += "Podejrzane współdzielenie OEM: NUC 244NX-RC"
    issues
}.getOrElse { listOf("Nie można zweryfikować indeksów offline: " + (it.localizedMessage ?: "błąd JSON")) }
'''
seed_file.write_text(seed, encoding="utf-8")

build = app / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, n1 = re.subn(r"versionCode\s*=\s*87", "versionCode = 88", config, count=1)
config, n2 = re.subn(r'versionName\s*=\s*"3\.56\.0-alpha"', 'versionName = "3.57.0-alpha"', config, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit("ALFA 3.57: expected 3.56 version metadata not found.")
build.write_text(config, encoding="utf-8")
ET.parse(app / "app/src/main/AndroidManifest.xml")
print("ALFA 3.57 applied: standard NUC 244NX explicitly retained separately from RC; 18+ OEM parts; distinct technical sources; identification tree fallback; runtime offline integrity audit; version 3.57.")
