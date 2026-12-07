from pathlib import Path
import re, sys, xml.etree.ElementTree as ET
app = Path(sys.argv[2])
main = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")
seed_file = app / "app/src/main/java/pl/cleantech/app/OfflineCatalogSeeder.kt"
seed_file.write_text(r'''package pl.cleantech.app

import android.content.Context
import org.json.JSONObject
import java.util.Locale

suspend fun seedOfflineCatalogIndexes(context: Context, dao: CatalogDao) {
    val root = JSONObject(context.assets.open("machine_parts_index.json").bufferedReader(Charsets.UTF_8).use { it.readText() })
    val rows = root.getJSONArray("models")
    val groupedOem = linkedMapOf<String, Pair<PartEntity, MutableList<String>>>()
    val searchParts = mutableListOf<PartEntity>()
    val compatibility = linkedMapOf<String, CompatibilityEntity>()
    for (i in 0 until rows.length()) {
        val row = rows.getJSONObject(i)
        val brand = row.optString("brand").trim()
        val model = row.optString("model").trim()
        if (brand.isBlank() || model.isBlank()) continue
        val brandKey = brand.lowercase(Locale.ROOT)
        val machineId = brandKey + "|" + model.lowercase(Locale.ROOT)
        val oem = row.optJSONArray("verified_oem_parts")
        if (oem != null) for (j in 0 until oem.length()) {
            val item = oem.optJSONObject(j) ?: continue
            val number = item.optString("part_number").trim()
            val name = item.optString("name").trim()
            val source = item.optString("source_url").trim()
            if (number.isBlank() || name.isBlank() || !source.startsWith("https://")) continue
            val partId = brandKey + "|" + number
            val variant = item.optString("variant").trim()
            val assembly = item.optString("assembly", "Zespół do ustalenia").ifBlank { "Zespół do ustalenia" }
            val existing = groupedOem[partId]
            if (existing == null) {
                groupedOem[partId] = PartEntity(
                    partId = partId, brand = brand, model = model, number = number, name = name,
                    status = "Wykaz producenta — potwierdź wariant i numer seryjny",
                    category = "Część OEM", compatibility = "Pozycja wykazana w źródle producenta. Przed zamówieniem sprawdź wariant, rewizję i numer seryjny.",
                    assembly = assembly, recordType = "OEM — katalog producenta", variant = variant,
                    verificationSource = source
                ) to mutableListOf(model)
            } else if (model !in existing.second) existing.second += model
            val compatId = "IDX|" + machineId + "|" + partId + "|" + variant
            compatibility.putIfAbsent(compatId, CompatibilityEntity(
                compatibilityId = compatId, machineId = machineId, partId = partId, variant = variant,
                assembly = assembly, verificationStatus = "Wykaz producenta — sprawdź wariant",
                verificationSource = source, note = "Indeks OEM; dopasowanie zależy od konfiguracji i numeru seryjnego."
            ))
        }
        val families = row.optJSONArray("part_families")
        if (families != null) for (j in 0 until families.length()) {
            val item = families.optJSONObject(j) ?: continue
            val category = item.optString("category").trim()
            if (category.isBlank()) continue
            val identity = row.optString("machine_id").ifBlank { machineId.replace('|', '-') }
            val number = "SZUKAJ-" + identity + "-" + (j + 1)
            val partId = brandKey + "|" + number
            val note = item.optString("verification_note").ifBlank { "Rodzina części do wyszukania w katalogu OEM; numer i zgodność nie zostały potwierdzone." }
            searchParts += PartEntity(
                partId = partId, brand = brand, model = model, number = number, name = category,
                status = "Do weryfikacji — brak potwierdzonego numeru OEM",
                category = category, compatibility = note, assembly = category,
                recordType = "Rodzina wyszukiwawcza — nie jest numerem OEM", verificationSource = ""
            )
            val compatId = "IDX|" + machineId + "|" + partId
            compatibility.putIfAbsent(compatId, CompatibilityEntity(
                compatibilityId = compatId, machineId = machineId, partId = partId,
                assembly = category, verificationStatus = "Do weryfikacji", note = note
            ))
        }
    }
    val oemParts = groupedOem.map { pair -> pair.value.first.copy(model = pair.value.second.distinct().joinToString(" / ")) }
    val allParts = (oemParts + searchParts).distinctBy { it.partId }
    allParts.chunked(250).forEach { dao.importPartsWithoutOverwrite(it) }
    compatibility.values.toList().chunked(250).forEach { dao.insertCompatibilityWithoutOverwrite(it) }
}

fun loadOfflineSchematicSearchTerms(context: Context, brand: String, model: String): List<String> = runCatching {
    val root = JSONObject(context.assets.open("machine_schematic_index.json").bufferedReader(Charsets.UTF_8).use { it.readText() })
    val rows = root.getJSONArray("models")
    val targetBrand = brand.trim().lowercase(Locale.ROOT)
    val targetModel = model.trim().lowercase(Locale.ROOT)
    val row = (0 until rows.length()).asSequence().mapNotNull { rows.optJSONObject(it) }
        .firstOrNull {
            it.optString("brand").trim().lowercase(Locale.ROOT) == targetBrand &&
            it.optString("model").trim().lowercase(Locale.ROOT) == targetModel
        } ?: return@runCatching emptyList()
    val terms = row.optJSONArray("schematic_search_terms") ?: return@runCatching emptyList()
    (0 until terms.length()).map { terms.optString(it) }.filter { it.isNotBlank() }.distinct()
}.getOrDefault(emptyList())
''', encoding="utf-8")

anchor = 'dao.insertCompatibilityWithoutOverwrite(numaticNuc244NxOemCompatibility + nilfiskOemCompatibility + tennantT191OemCompatibility + taskiSwingo455OemCompatibility)'
if source.count(anchor) != 1: raise SystemExit("ALFA 3.56: startup compatibility seed anchor not found")
source = source.replace(anchor, anchor + '\n            seedOfflineCatalogIndexes(applicationContext, dao)', 1)
old_parts = 'val partCatalog = if (partRows.isEmpty()) parts else partRows.map { it.toModel() }'
if source.count(old_parts) == 1:
    new_parts = 'val partCatalog = (partRows.map { it.toModel() } + parts).distinctBy { it.brand.trim().lowercase() + "|" + it.number.trim() }'
    source = source.replace(old_parts, new_parts, 1)
elif 'val partCatalog = (partRows.map { it.toModel() } + parts).distinctBy {' not in source:
    raise SystemExit("ALFA 3.56: unknown partCatalog merge implementation")

state_anchor = 'var catalogSearch by remember { mutableStateOf("") }'
if source.count(state_anchor) != 1: raise SystemExit("ALFA 3.56: scanner catalog search state not found")
source = source.replace(state_anchor, state_anchor + '\n    var expandedTreeBrand by remember { mutableStateOf("") }', 1)
tree_anchor = '    val manualMatches = machineCatalog.filter {'
if source.count(tree_anchor) != 1: raise SystemExit("ALFA 3.56: scanner match list anchor not found")
source = source.replace(tree_anchor, '    val identificationTree = machineCatalog.groupBy { it.brand }.toSortedMap()\n' + tree_anchor, 1)

advanced_anchor = '            item { OutlinedButton(onClick={showAdvancedTools=true},modifier=Modifier.fillMaxWidth()) {'
tree_ui = '''            item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                        Text("Drzewo identyfikacji", style = MaterialTheme.typography.titleMedium)
                        Text("Pełny katalog offline: " + machineCatalog.size + " modeli • " + identificationTree.size + " producentów", style = MaterialTheme.typography.bodySmall)
                        identificationTree.forEach { (maker, rows) ->
                            TextButton(onClick = { expandedTreeBrand = if (expandedTreeBrand == maker) "" else maker }, modifier = Modifier.fillMaxWidth()) {
                                Text(maker + " • " + rows.size + " modeli", modifier = Modifier.weight(1f))
                                Icon(if (expandedTreeBrand == maker) Icons.Default.ExpandLess else Icons.Default.ExpandMore, contentDescription = null)
                            }
                            if (expandedTreeBrand == maker) rows.sortedBy { it.model.lowercase() }.forEach { machine ->
                                TextButton(onClick = { onSelectMachine(machine) }, modifier = Modifier.fillMaxWidth().padding(start = 12.dp)) {
                                    Text(machine.model, modifier = Modifier.weight(1f))
                                    Icon(Icons.Default.ChevronRight, contentDescription = null)
                                }
                            }
                        }
                    }
                }
            }
'''
if source.count(advanced_anchor) != 1: raise SystemExit("ALFA 3.56: identification tree insertion point not found")
source = source.replace(advanced_anchor, tree_ui + advanced_anchor, 1)

terms_anchor = '    val machine = machineCatalog.firstOrNull { "' + chr(36) + '{it.brand.lowercase()}|' + chr(36) + '{it.model.lowercase()}" == selectedMachineId }'
if source.count(terms_anchor) != 1: raise SystemExit("ALFA 3.56: technical-diagram selected machine anchor not found")
source = source.replace(terms_anchor, terms_anchor + '\n    val indexedSchematicSearchTerms = remember(selectedMachineId) { machine?.let { loadOfflineSchematicSearchTerms(context, it.brand, it.model) } ?: emptyList() }', 1)
schematic_anchor = '        item { Text("Zapisane schematy", style = MaterialTheme.typography.titleLarge) }'
schematic_ui = '''        if (machine != null && indexedSchematicSearchTerms.isNotEmpty()) {
            item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                        Text("Indeks schematów dla " + machine.brand + " " + machine.model, style = MaterialTheme.typography.titleMedium)
                        Text(indexedSchematicSearchTerms.size.toString() + " haseł katalogowych. To wskazówki wyszukiwania, a nie pliki schematów.", style = MaterialTheme.typography.bodySmall)
                        indexedSchematicSearchTerms.forEach { term ->
                            TextButton(onClick = {
                                val url = "https://www.google.com/search?q=" + java.net.URLEncoder.encode(term, "UTF-8")
                                runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) }
                                    .onFailure { status = "Nie można otworzyć wyszukiwania: " + (it.localizedMessage ?: "błąd") }
                            }, modifier = Modifier.fillMaxWidth()) { Text(term, maxLines = 2) }
                        }
                    }
                }
            }
        }
'''
if source.count(schematic_anchor) != 1: raise SystemExit("ALFA 3.56: schematic list insertion point not found")
source = source.replace(schematic_anchor, schematic_ui + schematic_anchor, 1)

old_full = '            val fullImage = InputImage.fromFilePath(context, uri)'
new_full = '''            val visualBitmapForTasks = sourceBitmap.copy(Bitmap.Config.ARGB_8888, false)
            val fullImage = InputImage.fromBitmap(visualBitmapForTasks, 0)
            val visualTasksRemaining = java.util.concurrent.atomic.AtomicInteger(2)'''
if source.count(old_full) != 1: raise SystemExit("ALFA 3.56: full-resolution ML Kit image source not found")
source = source.replace(old_full, new_full, 1)
old_barcode = '.addOnCompleteListener { barcodeScanner.close() }'
new_barcode = '.addOnCompleteListener { barcodeScanner.close(); if (visualTasksRemaining.decrementAndGet() == 0 && !visualBitmapForTasks.isRecycled) visualBitmapForTasks.recycle() }'
if source.count(old_barcode) != 1: raise SystemExit("ALFA 3.56: barcode completion callback not found")
source = source.replace(old_barcode, new_barcode, 1)
old_label = '.addOnCompleteListener { labeler.close(); labelsDone = true; processing = ocrDone.not() }'
new_label = '.addOnCompleteListener { labeler.close(); labelsDone = true; processing = ocrDone.not(); if (visualTasksRemaining.decrementAndGet() == 0 && !visualBitmapForTasks.isRecycled) visualBitmapForTasks.recycle() }'
if source.count(old_label) != 1: raise SystemExit("ALFA 3.56: image-label completion callback not found")
source = source.replace(old_label, new_label, 1)

analyze_anchor = '    fun analyze(uri: Uri) {\n        photoUri = uri'
if source.count(analyze_anchor) != 1: raise SystemExit("ALFA 3.56: analyze entry point not found")
source = source.replace(analyze_anchor, '    fun analyze(uri: Uri) {\n        if (processing) { statusMessage = "Poprzednia analiza jeszcze trwa. Poczekaj na jej zakończenie."; return }\n        photoUri = uri', 1)

build = app / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, n1 = re.subn(r'versionCode\s*=\s*86', 'versionCode = 87', config, count=1)
config, n2 = re.subn(r'versionName\s*=\s*"3\.55\.0-alpha"', 'versionName = "3.56.0-alpha"', config, count=1)
if n1 != 1 or n2 != 1: raise SystemExit("ALFA 3.56: expected 3.55 version metadata not found")
build.write_text(config, encoding="utf-8")
main.write_text(source, encoding="utf-8")
ET.parse(app / "app/src/main/AndroidManifest.xml")
print("ALFA 3.56 applied: offline parts and compatibility seeding, full manufacturer/model tree, per-model schematic search index, bounded ML Kit image input, version 3.56.")
