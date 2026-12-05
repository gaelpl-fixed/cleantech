from pathlib import Path
import json, re, sys

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
main = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected 1 anchor, found {count}")
    source = source.replace(old, new, 1)

# A round-robin candidate pool prevents the first brand/model in Room or assets
# from monopolizing online image retrieval. OCR-ranked candidates retain their
# order within each manufacturer; no-OCR fallback samples every manufacturer.
helper = r"""
private fun balancedMachineCandidates(
    catalog: List<Machine>,
    preferred: List<Machine>,
    limit: Int = 18
): List<Machine> {
    val source = (if (preferred.isNotEmpty()) preferred else catalog)
        .distinctBy { "${it.brand.trim().lowercase()}|${it.model.trim().lowercase()}" }
    val byBrand = source.groupBy { it.brand.trim().lowercase() }
    val brands = byBrand.keys.sorted()
    val result = mutableListOf<Machine>()
    var depth = 0
    while (result.size < limit) {
        var added = false
        for (brand in brands) {
            val candidate = byBrand[brand]?.getOrNull(depth)
            if (candidate != null) {
                result += candidate
                added = true
                if (result.size >= limit) break
            }
        }
        if (!added) break
        depth++
    }
    return result
}

"""
anchor = "private fun sameDiagramMachineId("
if source.count(anchor) != 1:
    raise SystemExit("balanced candidate helper insertion point missing")
source = source.replace(anchor, helper + anchor, 1)

replace_once(
'''            val queryMachines = if (ocrMatches.isNotEmpty()) ocrMatches.take(4)
                else machineCatalog.filter { it.productGroup in visualGroups }.take(4)''',
'''            val visualCatalog = if (visualGroups.isEmpty()) machineCatalog
                else machineCatalog.filter { it.productGroup in visualGroups }
            val queryMachines = balancedMachineCandidates(visualCatalog, ocrMatches, 18)''',
"manufacturer-balanced online fallback"
)
replace_once(
'''                for (machine in queryMachines.take(4)) {''',
'''                for (machine in queryMachines.take(18)) {''',
"expanded balanced online reference prompts"
)

# Normalize both manufacturer datasets. Search prompts are metadata, not claims
# that a photo or PDF has been downloaded. Only explicitly supplied OEM URLs are
# retained as documents; no fictitious manuals or parts are created.
views = {
    "front": "front full machine view",
    "left-side": "left side full machine view",
    "right-side": "right side full machine view",
    "rear": "rear full machine view",
    "controls": "operator controls and handle close up",
    "nameplate": "rating plate model serial number close up",
    "brush-deck": "brush deck underside close up",
    "squeegee": "squeegee assembly close up",
    "tank": "clean and recovery tank detail",
}
for filename in ("numatic_models.json", "expanded_manufacturer_models.json"):
    path = repo / "data" / filename
    data = json.loads(path.read_text(encoding="utf-8"))
    models = data.get("models", [])
    for item in models:
        brand, model = item.get("brand", "").strip(), item.get("model", "").strip()
        if not brand or not model:
            raise SystemExit(f"Invalid model record in {filename}: {item!r}")
        key = f"{brand} {model}"
        refs = item.setdefault("reference_image_queries", [])
        present = {x.get("view") for x in refs if isinstance(x, dict)}
        for view, detail in views.items():
            if view not in present:
                refs.append({"view": view, "query": f"{key} floor cleaning machine {detail}"})
        item["schematic_search_terms"] = list(dict.fromkeys(
            item.get("schematic_search_terms", []) + [
                f"{key} official exploded parts diagram",
                f"{key} official wiring electrical schematic",
                f"{key} manufacturer service manual technical drawing",
            ]
        ))
        item["parts_search_terms"] = list(dict.fromkeys(
            item.get("parts_search_terms", []) + [
                f"{key} official OEM spare parts catalog",
                f"{key} brushes pads squeegee blades filters replacement parts",
                f"{key} parts list exploded view",
            ]
        ))
        item["catalog_identity"] = re.sub(r"[^a-z0-9]+", "-", key.lower()).strip("-")
        item["data_status"] = item.get("data_status") or (
            "Indeks modelu i zapytań wyszukiwawczych; dokumenty i kompatybilność części "
            "wymagają potwierdzenia w dokumentacji OEM dla wariantu i numeru seryjnego."
        )
    data["dataset_version"] = "2026-12-06-alpha-3.33"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assets = app / "app/src/main/assets"
    assets.mkdir(parents=True, exist_ok=True)
    (assets / filename).write_text(path.read_text(encoding="utf-8"), encoding="utf-8")

# A cross-manufacturer offline index is bundled with the app. It lists every
# machine and its model-specific diagram/parts queries, and only known OEM URLs.
all_models = []
for filename in ("numatic_models.json", "expanded_manufacturer_models.json"):
    data = json.loads((repo / "data" / filename).read_text(encoding="utf-8"))
    for item in data.get("models", []):
        all_models.append({
            "brand": item["brand"],
            "model": item["model"],
            "catalog_identity": item["catalog_identity"],
            "official_document_urls": item.get("official_document_urls", []),
            "schematic_search_terms": item.get("schematic_search_terms", []),
            "parts_search_terms": item.get("parts_search_terms", []),
        })
index = {"schema_version": 1, "dataset_version": "2026-12-06-alpha-3.33", "models": all_models}
(repo / "data" / "machine_schematic_index.json").write_text(
    json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
assets = app / "app/src/main/assets"
assets.mkdir(parents=True, exist_ok=True)
(assets / "machine_schematic_index.json").write_text(
    json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)

parts_source = repo / "data" / "machine_parts_index.json"
parts_data = json.loads(parts_source.read_text(encoding="utf-8"))
parts_data["dataset_version"] = "2026-12-06-alpha-3.33"
if len(parts_data.get("models", [])) != len(all_models):
    raise SystemExit("Parts index/model catalog count mismatch")
(assets / "machine_parts_index.json").write_text(
    json.dumps(parts_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)

# Expose model-scoped OEM PDFs and verified OEM part numbers in the app UI.
doc_helper = r"""
private fun officialDocumentsForMachine(context: Context, machine: Machine?): List<OfficialNumaticDiagram> {
    if (machine == null) return emptyList()
    for (file in listOf("numatic_models.json", "expanded_manufacturer_models.json")) {
        val root = runCatching { JSONObject(context.assets.open(file).bufferedReader(Charsets.UTF_8).use { it.readText() }) }.getOrNull() ?: continue
        val rows = root.optJSONArray("models") ?: continue
        for (i in 0 until rows.length()) {
            val row = rows.optJSONObject(i) ?: continue
            if (!row.optString("brand").equals(machine.brand, true) || !row.optString("model").equals(machine.model, true)) continue
            val docs = row.optJSONArray("official_documents") ?: return emptyList()
            return (0 until docs.length()).mapNotNull { j ->
                val doc = docs.optJSONObject(j) ?: return@mapNotNull null
                val url = doc.optString("url")
                if (!url.startsWith("https://")) null else OfficialNumaticDiagram(doc.optString("title", "Dokument OEM"), doc.optString("assembly", "Dokumentacja producenta"), url)
            }
        }
    }
    return emptyList()
}
"""
doc_anchor = "private fun sameDiagramMachineId("
if source.count(doc_anchor) != 1:
    raise SystemExit("OEM document helper insertion point missing")
source = source.replace(doc_anchor, doc_helper + "\n" + doc_anchor, 1)

parts_helper = r"""
private fun loadIndexedOemParts(context: Context): List<Part> = runCatching {
    val root = JSONObject(context.assets.open("machine_parts_index.json").bufferedReader(Charsets.UTF_8).use { it.readText() })
    val models = root.optJSONArray("models") ?: return@runCatching emptyList()
    buildList {
        for (i in 0 until models.length()) {
            val row = models.optJSONObject(i) ?: continue
            val brand = row.optString("brand")
            val model = row.optString("model")
            val verified = row.optJSONArray("verified_oem_parts")
            if (verified != null) {
                for (j in 0 until verified.length()) {
                    val item = verified.optJSONObject(j) ?: continue
                    val number = item.optString("part_number")
                    if (number.isBlank()) continue
                    val variant = item.optString("variant")
                    add(Part(brand, model, number, item.optString("name"),
                        "Potwierdzona w katalogu części; sprawdź wariant i numer seryjny", "Część OEM",
                        variant.ifBlank { "Wg dokumentacji producenta" }, "Katalog OEM", "Część OEM", variant,
                        verificationSource = item.optString("source_url")))
                }
            }
            val families = row.optJSONArray("part_families") ?: continue
            for (j in 0 until families.length()) {
                val family = families.optJSONObject(j) ?: continue
                val category = family.optString("category").trim()
                if (category.isBlank()) continue
                add(Part(brand, model, "—", category,
                    "Rodzina części do wyszukania – numer OEM niepotwierdzony", "Rodzina części",
                    family.optString("verification_note", "Sprawdź katalog OEM, wariant i numer seryjny."),
                    category, "Wskazówka wyszukiwania", "Nie zamawiać bez weryfikacji"))
            }
        }
    }
}.getOrDefault(emptyList())
"""
parts_anchor = "private val manufacturers = listOf("
if source.count(parts_anchor) != 1:
    raise SystemExit("OEM parts helper insertion point missing")
source = source.replace(parts_anchor, parts_helper + "\n" + parts_anchor, 1)

app_context_anchor = "private fun AMLCleanTechApp(machineCatalog: List<Machine>, partCatalog: List<Part>, dao: CatalogDao) {\n    var page by remember"
replace_once(app_context_anchor, "private fun AMLCleanTechApp(machineCatalog: List<Machine>, partCatalog: List<Part>, dao: CatalogDao) {\n    val appContext = LocalContext.current\n    var page by remember", "application context for bundled OEM parts")

replace_once(
'''            val partCatalog = if (partRows.isEmpty()) parts else partRows.map { it.toModel() }''',
'''            val partCatalog = (partRows.map { it.toModel() } + parts).distinctBy {
                "${it.brand.trim().lowercase()}|${it.model.trim().lowercase()}|${it.number.trim().lowercase()}|${it.name.trim().lowercase()}"
            }''',
"merge Room parts with bundled verified OEM and generic part-family records"
)
parts_import_anchor = "(parts + numaticNuc244NxOemParts + nilfiskOemParts + tennantT191OemParts + taskiSwingo455OemParts).map"
if source.count(parts_import_anchor) != 1:
    raise SystemExit("OEM parts import insertion point missing")
source = source.replace(parts_import_anchor, "(parts + numaticNuc244NxOemParts + nilfiskOemParts + tennantT191OemParts + taskiSwingo455OemParts + loadIndexedOemParts(appContext)).map", 1)

docs_ui_anchor = '        if (listOf("numatic|nuc 244nx","numatic|nuc 244nx-r","numatic|244nx-rc").any { sameDiagramMachineId(selectedMachineId,it) }) {'
docs_ui = r"""
        if (machine != null && !listOf("numatic|nuc 244nx","numatic|nuc 244nx-r","numatic|244nx-rc").any { sameDiagramMachineId(selectedMachineId,it) }) {
            item {
                val modelDocuments = officialDocumentsForMachine(context, machine)
                if (modelDocuments.isNotEmpty()) {
                    Card(Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            Text("${machine.brand} ${machine.model} – dokumenty producenta", style = MaterialTheme.typography.titleMedium)
                            Text("Dokumenty producenta. Możesz otworzyć je online lub pobrać dostępne pliki PDF do pamięci aplikacji.", style = MaterialTheme.typography.bodySmall)
                            modelDocuments.forEach { resource ->
                                TextButton(onClick = {
                                    runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(resource.url))) }
                                        .onFailure { officialDiagramStatus = "Nie można otworzyć dokumentu: ${it.localizedMessage ?: "błąd"}" }
                                }, modifier = Modifier.fillMaxWidth()) { Text(resource.title) }
                            }
                            Button(enabled = !officialDiagramLoading && modelDocuments.any { it.url.substringBefore('?').endsWith(".pdf", true) },
                                onClick = {
                                    officialDiagramLoading = true
                                    officialDiagramStatus = "Pobieranie dokumentów…"
                                    diagramScope.launch {
                                        var downloaded = 0; var skipped = 0; var errors = 0
                                        val directory = File(context.filesDir, "technical_diagrams").apply { mkdirs() }
                                        modelDocuments.filter { it.url.substringBefore('?').endsWith(".pdf", true) }.forEach { resource ->
                                            if (diagrams.any { it.machineId == selectedMachineId && it.source == resource.url }) skipped++
                                            else {
                                                val safe = (machine.brand + "_" + machine.model).replace(Regex("[^A-Za-z0-9_-]"), "_")
                                                val target = File(directory, "${safe}_${UUID.randomUUID()}.pdf")
                                                try {
                                                    downloadOfficialNumaticDiagram(resource.url, target)
                                                    dao.saveTechnicalDiagram(TechnicalDiagramEntity(UUID.randomUUID().toString(), selectedMachineId,
                                                        resource.title, resource.assembly, target.absolutePath, resource.url))
                                                    downloaded++
                                                } catch (_: Exception) { target.delete(); errors++ }
                                            }
                                        }
                                        officialDiagramStatus = "Pobrano: $downloaded • już zapisane: $skipped • błędy: $errors."
                                        officialDiagramLoading = false
                                    }
                                }, modifier = Modifier.fillMaxWidth()
                            ) { Text(if (officialDiagramLoading) "Pobieranie…" else "Pobierz dokumenty OEM") }
                            Text(officialDiagramStatus, style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }
            }
        }
"""
if source.count(docs_ui_anchor) != 1:
    raise SystemExit("OEM docs UI insertion point missing")
source = source.replace(docs_ui_anchor, docs_ui + "\n" + docs_ui_anchor, 1)

build = app / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, a = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 64", config, count=1)
config, b = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.33.0-alpha"', config, count=1)
if a != 1 or b != 1:
    raise SystemExit(f"Could not update ALFA 3.32 version metadata (code={a}, name={b})")
build.write_text(config, encoding="utf-8")
main.write_text(source, encoding="utf-8")
print(f"ALFA 3.33: manufacturer-balanced retrieval; normalized {len(all_models)} models across both datasets; bundled model-scoped schematic/parts index.")
