from pathlib import Path
import json, re, sys

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
data = repo / "data"
assets = app / "app/src/main/assets"
def read(path): return json.loads(path.read_text(encoding="utf-8"))
def write(path, obj): path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
def slug(value): return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")

expanded_path = data / "expanded_manufacturer_models.json"
parts_path = data / "machine_parts_index.json"
schematic_path = data / "machine_schematic_index.json"
expanded = read(expanded_path)
parts = read(parts_path)
schematics = read(schematic_path)

docs_by_model = {
    ("kärcher", "b 40 rs"): {
        "official_documents": [
            {"title":"Kärcher B 40 RS – karta techniczna produktu OEM","assembly":"Specyfikacja i ilustracje produktu; dokument nie jest katalogiem części","url":"https://s3.kaercher-media.com/asset/10501/1446458322/pds_b_95_rs.pdf","document_type":"product_data_sheet"},
            {"title":"Kärcher – oficjalny portal instrukcji obsługi","assembly":"Wyszukaj instrukcję po numerze urządzenia i wariancie","url":"https://www.kaercher.com/int/support/service/downloads/operating-manuals.html","document_type":"manufacturer_support"}
        ],
        "documents": []
    },
    ("comac", "innova 85b"): {
        "official_documents": [
            {"title":"Comac Innova 85B – oficjalna karta modelu i dane techniczne","assembly":"Dane techniczne, wariant 85B, szerokość 850 mm","url":"https://comacindia.com/product/innova-85b/","document_type":"manufacturer_product_page"},
            {"title":"Comac Innova 85B – katalog akcesoriów i części dystrybutora","assembly":"Szczotki, uchwyty padów, baterie i wyposażenie; weryfikuj kod produktu","url":"https://www.ifmcomac.com/ifmcomac/ProductDesc.aspx?code=105382&type=0","document_type":"authorized_distributor_parts_page"}
        ],
        "documents": [
            {"title":"Comac Innova 85B – instrukcja użytkowania i konserwacji (archiwum zewnętrzne)","assembly":"Instrukcja dla Innova 60/65/75/85/100 B; potwierdź wariant i numer seryjny","url":"https://pagliotti.it/public/PDF_uso/manuale%20comac%20105382%20INNOVA%2085%20B%20%20%20%20uso-e-manutenzione.pdf","document_type":"third_party_archive_manual","source_status":"Zewnętrzne archiwum; nie jest hostowane przez producenta."}
        ]
    }
}
for model in expanded["models"]:
    addition = docs_by_model.get((model.get("brand", "").lower(), model.get("model", "").lower()))
    if not addition: continue
    for field in ("official_documents", "documents"):
        model.setdefault(field, [])
        known = {x.get("url") for x in model[field]}
        model[field].extend(x for x in addition[field] if x.get("url") not in known)
    model["schematic_search_terms"] = list(dict.fromkeys(model.get("schematic_search_terms", []) + [
        model["brand"] + " " + model["model"] + " official exploded parts diagram",
        model["brand"] + " " + model["model"] + " electrical wiring schematic",
        model["brand"] + " " + model["model"] + " service manual brush deck squeegee assembly"
    ]))
    model["parts_search_terms"] = list(dict.fromkeys(model.get("parts_search_terms", []) + [
        model["brand"] + " " + model["model"] + " OEM parts catalog brush motor squeegee battery",
        model["brand"] + " " + model["model"] + " serial number specific spare parts"
    ]))

models = read(data / "numatic_models.json")["models"] + expanded["models"]
ids = [slug(m["brand"] + " " + m["model"]) for m in models]
part_rows, schematic_rows = parts["models"], schematics["models"]
if [x["machine_id"] for x in part_rows] != ids or [x["catalog_identity"] for x in schematic_rows] != ids:
    raise SystemExit("ALFA 3.59: model/parts/schematic index order mismatch.")
for model in expanded["models"]:
    identity = model.get("catalog_identity") or slug(model["brand"] + " " + model["model"])
    row = next((x for x in schematic_rows if x["catalog_identity"] == identity), None)
    if row is None: raise SystemExit("ALFA 3.59: missing schematic row " + identity)
    urls = [x.get("url", "") for field in ("official_documents", "documents") for x in model.get(field, [])]
    row["official_document_urls"] = list(dict.fromkeys(row.get("official_document_urls", []) + [u for u in urls if u.startswith("https://")]))
for obj in (expanded, parts, schematics): obj["dataset_version"] = "2026-12-07-alpha-3.59"
write(expanded_path, expanded); write(parts_path, parts); write(schematic_path, schematics)
for path in (expanded_path, parts_path, schematic_path):
    (assets / path.name).write_text(path.read_text(encoding="utf-8"), encoding="utf-8")

main_path = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
main = main_path.read_text(encoding="utf-8")
helper_anchor = "private suspend fun downloadOfficialNumaticDiagram(url: String, target: File): Long"
if "private suspend fun downloadOfficialMachineDocument" not in main:
    start = main.find(helper_anchor)
    if start < 0: raise SystemExit("ALFA 3.59: Numatic PDF download helper not found.")
    end = main.find("\n}\n", start)
    if end < 0: raise SystemExit("ALFA 3.59: could not find end of Numatic PDF helper.")
    end += 3
    helper = '''
private suspend fun downloadOfficialMachineDocument(url: String, target: File): Long = withContext(Dispatchers.IO) {
    val parsed = URL(url)
    require(parsed.protocol.equals("https", true)) { "Dokumenty można pobierać wyłącznie przez HTTPS." }
    val connection = (parsed.openConnection() as HttpURLConnection).apply {
        requestMethod = "GET"
        connectTimeout = 15000
        readTimeout = 45000
        instanceFollowRedirects = true
        setRequestProperty("User-Agent", "AML-CleanTech-by-GAEL/3.59 (Android app)")
    }
    try {
        if (connection.responseCode !in 200..299) error("Serwer dokumentacji zwrócił HTTP " + connection.responseCode + ".")
        require(connection.url.protocol.equals("https", true)) { "Przekierowanie poza HTTPS zostało zablokowane." }
        target.parentFile?.mkdirs()
        val output = java.io.ByteArrayOutputStream()
        val buffer = ByteArray(8192)
        var total = 0
        connection.inputStream.use { input ->
            while (true) {
                val count = input.read(buffer)
                if (count < 0) break
                total += count
                require(total <= 40 * 1024 * 1024) { "Dokument przekracza limit 40 MB." }
                output.write(buffer, 0, count)
            }
        }
        val bytes = output.toByteArray()
        require(bytes.size > 5 && bytes.copyOfRange(0, 5).toString(Charsets.US_ASCII) == "%PDF-") {
            "Źródło nie zwróciło prawidłowego pliku PDF."
        }
        target.writeBytes(bytes)
        bytes.size.toLong()
    } finally { connection.disconnect() }
}
'''
    main = main[:end] + helper + main[end:]

machine_anchor = '    val machine = machineCatalog.firstOrNull { "' + chr(36) + '{it.brand.lowercase()}|' + chr(36) + '{it.model.lowercase()}" == selectedMachineId }'
if "val officialMachineDocuments = remember(machine?.brand, machine?.model)" not in main:
    if machine_anchor not in main: raise SystemExit("ALFA 3.59: technical diagrams selected-machine anchor not found.")
    block = machine_anchor + '''
    val officialMachineDocuments = remember(machine?.brand, machine?.model) {
        if (machine == null) emptyList() else {
            listOf("numatic_models.json", "expanded_manufacturer_models.json").flatMap { assetName ->
                runCatching {
                    val root = org.json.JSONObject(context.assets.open(assetName).bufferedReader(Charsets.UTF_8).use { it.readText() })
                    val rows = root.optJSONArray("models") ?: org.json.JSONArray()
                    buildList {
                        for (index in 0 until rows.length()) {
                            val row = rows.optJSONObject(index) ?: continue
                            if (!row.optString("brand").equals(machine.brand, true) ||
                                !row.optString("model").equals(machine.model, true)) continue
                            for (field in listOf("official_documents", "documents")) {
                                val docs = row.optJSONArray(field) ?: continue
                                for (docIndex in 0 until docs.length()) {
                                    val doc = docs.optJSONObject(docIndex) ?: continue
                                    val url = doc.optString("url")
                                    if (url.startsWith("https://")) add(OfficialNumaticDiagram(
                                        doc.optString("title", "Dokument producenta"),
                                        doc.optString("assembly", "Dokumentacja techniczna"), url
                                    ))
                                }
                            }
                        }
                    }
                }.getOrDefault(emptyList())
            }.distinctBy { it.url }
        }
    }
    val downloadableMachinePdfs = officialMachineDocuments.filter {
        it.url.substringBefore("?").substringBefore("#").endsWith(".pdf", true)
    }
    val isNuc244Machine = listOf("numatic|nuc 244nx", "numatic|nuc 244nx-r", "numatic|244nx-rc")
        .any { sameDiagramMachineId(selectedMachineId, it) }'''
    main = main.replace(machine_anchor, block, 1)

card_anchor = 'Text("Numatic NUC 244NX – dokumentacja producenta"'
if "Pobierz dostępne pliki PDF dla wybranego modelu" not in main:
    card_index = main.find(card_anchor)
    if card_index < 0: raise SystemExit("ALFA 3.59: Numatic document card title not found.")
    insert_at = main.rfind("        if (", 0, card_index)
    if insert_at < 0: raise SystemExit("ALFA 3.59: could not locate document-card condition.")
    ui = '''
        if (machine != null && officialMachineDocuments.isNotEmpty() && !isNuc244Machine) {
            item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("Dokumentacja przypisana do modelu", style = MaterialTheme.typography.titleMedium)
                        Text("Wybierz dokument źródłowy. Pliki PDF pobrane tutaj są zapisywane w pamięci aplikacji i dostępne bez internetu. Dokumenty chronione prawem autorskim nie są kopiowane do publicznego APK.", style = MaterialTheme.typography.bodySmall)
                        officialMachineDocuments.forEach { resource ->
                            TextButton(
                                onClick = {
                                    runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(resource.url))) }
                                        .onFailure { officialDiagramStatus = "Nie można otworzyć źródła: " + (it.localizedMessage ?: "błąd") }
                                },
                                modifier = Modifier.fillMaxWidth()
                            ) { Text(resource.title) }
                        }
                        Button(
                            enabled = downloadableMachinePdfs.isNotEmpty() && !officialDiagramLoading,
                            modifier = Modifier.fillMaxWidth(),
                            onClick = {
                                officialDiagramLoading = true
                                officialDiagramStatus = "Pobieranie dokumentów PDF wybranego modelu…"
                                diagramScope.launch {
                                    var downloaded = 0
                                    var skipped = 0
                                    var errors = 0
                                    val directory = File(context.filesDir, "technical_diagrams").apply { mkdirs() }
                                    val safeName = (machine.brand + "_" + machine.model).replace(Regex("[^A-Za-z0-9_-]"), "_").take(40)
                                    downloadableMachinePdfs.forEach { resource ->
                                        if (diagrams.any { it.machineId == selectedMachineId && it.source == resource.url }) {
                                            skipped++
                                        } else {
                                            val target = File(directory, safeName + "_" + UUID.randomUUID().toString() + ".pdf")
                                            try {
                                                downloadOfficialMachineDocument(resource.url, target)
                                                dao.saveTechnicalDiagram(TechnicalDiagramEntity(
                                                    UUID.randomUUID().toString(), selectedMachineId, resource.title,
                                                    resource.assembly, target.absolutePath, resource.url
                                                ))
                                                downloaded++
                                            } catch (_: Exception) {
                                                target.delete()
                                                errors++
                                            }
                                        }
                                    }
                                    officialDiagramStatus = "Pobrano: " + downloaded + " • już zapisane: " + skipped + " • błędy: " + errors + "."
                                    officialDiagramLoading = false
                                }
                            }
                        ) { Text(if (officialDiagramLoading) "Pobieranie…" else "Pobierz dostępne pliki PDF dla wybranego modelu") }
                        Text(officialDiagramStatus, style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
'''
    main = main[:insert_at] + ui + "\n" + main[insert_at:]

main_path.write_text(main, encoding="utf-8")
build_path = app / "app/build.gradle.kts"
build = build_path.read_text(encoding="utf-8")
build = re.sub(r'versionCode\s*=\s*\d+', 'versionCode = 90', build, count=1)
build = re.sub(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.59.0-alpha"', build, count=1)
build_path.write_text(build, encoding="utf-8")
print("ALFA 3.59 applied: generic per-model HTTPS PDF download to local offline technical-diagrams storage; document lists read from manufacturer and external metadata; version 90.")
