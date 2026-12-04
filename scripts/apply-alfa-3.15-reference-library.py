from pathlib import Path
import re, sys

root = Path(sys.argv[1])
main = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")
helpers = r'''
private fun isReusableCommonsLicense(value: String): Boolean {
    val license = value.lowercase().replace(" ", "")
    if (license.contains("nc") || license.contains("nd")) return false
    return license.contains("cc0") || license.contains("publicdomain") ||
        license.contains("cc-by") || license.contains("ccby")
}
private fun inferReferenceViewFromTitle(title: String): String {
    val value = title.lowercase()
    return when {
        "front" in value || "frontal" in value -> "Przód"
        "rear" in value || "back view" in value -> "Tył"
        "left side" in value || "left profile" in value -> "Lewy bok"
        "right side" in value || "right profile" in value -> "Prawy bok"
        "handle" in value || "control" in value || "dashboard" in value -> "Panel sterowania"
        "brush" in value || "deck" in value -> "Głowica szczotek"
        "squeegee" in value || "suction" in value -> "Belka ssąca"
        "nameplate" in value || "serial" in value || "rating plate" in value -> "Tabliczka znamionowa"
        "battery" in value -> "Komora akumulatorów"
        "tank" in value -> "Zbiorniki"
        else -> "Widok ogólny"
    }
}
private data class OfficialNumaticDiagram(val title: String, val assembly: String, val url: String)
private val nuc244NxOfficialDiagrams = listOf(
    OfficialNumaticDiagram("NUC 244NX – oficjalny rysunek rozstrzelony EXP-001060", "Kompletny schemat części", "https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf"),
    OfficialNumaticDiagram("NUC 244NX – szczegółowy diagram części, lipiec 2024", "Uchwyt, sekcja środkowa i podstawa", "https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Jul-2024.pdf"),
    OfficialNumaticDiagram("NUC 244NX – rysunek ogólny, luty 2024", "Zespół ogólny i lista części", "https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Feb-2024.pdf")
)
private suspend fun downloadOfficialNumaticDiagram(url: String, target: File): Long = withContext(Dispatchers.IO) {
    val parsed = URL(url)
    require(parsed.protocol == "https" && parsed.host.lowercase() in setOf("cdn.numatic.com", "numatic.net.au")) {
        "Dozwolone są wyłącznie oficjalne domeny dokumentacji Numatic."
    }
    val connection = (parsed.openConnection() as HttpURLConnection).apply {
        requestMethod = "GET"; connectTimeout = 15000; readTimeout = 30000
        instanceFollowRedirects = true
        setRequestProperty("User-Agent", "AML-CleanTech-by-GAEL/3.15 (Android app)")
    }
    try {
        if (connection.responseCode !in 200..299) error("Serwer dokumentacji zwrócił HTTP " + connection.responseCode + ".")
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
            "Pobrany plik nie jest prawidłowym dokumentem PDF."
        }
        target.parentFile?.mkdirs(); target.writeBytes(bytes); bytes.size.toLong()
    } finally { connection.disconnect() }
}
'''
if "private fun isReusableCommonsLicense" not in source:
    anchor = "private fun barcodeFormatLabel(format: Int): String = when (format) {"
    if anchor not in source: raise SystemExit("Cannot find helper insertion point in MainActivity.kt")
    source = source.replace(anchor, helpers + "\n" + anchor, 1)

state_anchor = '    var onlineImageLoading by remember { mutableStateOf(false) }\n'
if "var onlineBulkSaving by remember" not in source:
    if state_anchor not in source: raise SystemExit("Cannot find online image state declarations")
    source = source.replace(state_anchor, state_anchor + '    var onlineBulkSaving by remember { mutableStateOf(false) }\n', 1)

ui_anchor = '                    onlineImages.forEach { image ->\n'
if "Zapisz pakiet zdjęć porównawczych" not in source:
    if ui_anchor not in source: raise SystemExit("Cannot find online image result list")
    batch_ui = r'''                    val bulkTargetMachine = machineCatalog.firstOrNull {
                        "${it.brand} ${it.model}".equals(onlineReferenceTarget.trim(), ignoreCase = true)
                    }
                    val reusableOnlineImages = onlineImages.filter { isReusableCommonsLicense(it.license) }.take(12)
                    Button(
                        enabled = bulkTargetMachine != null && reusableOnlineImages.isNotEmpty() && !onlineBulkSaving,
                        modifier = Modifier.fillMaxWidth(),
                        onClick = {
                            val selected = bulkTargetMachine ?: return@Button
                            onlineBulkSaving = true
                            scope.launch {
                                var saved = 0
                                var failed = 0
                                val directory = File(context.filesDir, "machine-reference-online").apply { mkdirs() }
                                reusableOnlineImages.forEach { image ->
                                    val target = File(directory, "${UUID.randomUUID()}.jpg")
                                    try {
                                        val hash = saveOnlineMachineReference(image.thumbnailUrl, target)
                                        val angle = inferReferenceViewFromTitle(image.title).let {
                                            if (it == "Widok ogólny") referenceView else it
                                        }
                                        dao.insertMachineImageReference(
                                            MachineImageReferenceEntity(
                                                UUID.randomUUID().toString(),
                                                "${selected.brand.lowercase()}|${selected.model.lowercase()}",
                                                target.absolutePath, "REFERENCE", "", "",
                                                "Referencja online: ${image.title} • Wikimedia Commons • licencja: ${image.license} • autor: ${image.artist} • ${image.pageUrl}",
                                                viewAngle = angle, visualHash = hash
                                            )
                                        )
                                        saved++
                                    } catch (_: Exception) { target.delete(); failed++ }
                                }
                                statusMessage = "Zapisano $saved zdjęć porównawczych dla ${selected.brand} ${selected.model}." +
                                    if (failed > 0) " Nie udało się pobrać: $failed." else ""
                                onlineImageStatus = statusMessage
                                onlineBulkSaving = false
                            }
                        }
                    ) {
                        Text(if (onlineBulkSaving) "Pobieranie zdjęć…" else "Zapisz pakiet zdjęć porównawczych (${reusableOnlineImages.size})")
                    }
                    Text("Pobierane są tylko obrazy z rozpoznaną licencją CC lub domeną publiczną; autor, licencja i źródło są zachowywane.", style = MaterialTheme.typography.bodySmall)
'''
    source = source.replace(ui_anchor, batch_ui + ui_anchor, 1)

source = source.replace(
    'enabled = selectedReferenceMachine != null && !onlineImageLoading,',
    'enabled = selectedReferenceMachine != null && !onlineImageLoading && isReusableCommonsLicense(image.license),', 1
)
source = source.replace(
    ') { Text("Zapisz jako referencję dla wybranego modelu") }',
    ') { Text(if (isReusableCommonsLicense(image.license)) "Zapisz jako referencję dla wybranego modelu" else "Licencja niepotwierdzona – pobieranie wyłączone") }', 1
)
source = source.replace(
    '"Referencja online: ${image.title} • Wikimedia Commons • ${image.pageUrl}",',
    '"Referencja online: ${image.title} • Wikimedia Commons • licencja: ${image.license} • autor: ${image.artist} • ${image.pageUrl}",', 1
)
main.write_text(source, encoding="utf-8")
source = main.read_text(encoding="utf-8")

tech_anchor = '    val context = LocalContext.current\n    val diagrams by dao.observeTechnicalDiagrams().collectAsState(initial = emptyList())'
if "var officialDiagramLoading by remember" not in source:
    if tech_anchor not in source: raise SystemExit("Cannot find TechnicalDiagramsPage state declarations")
    source = source.replace(tech_anchor,
        '    val context = LocalContext.current\n    val diagramScope = rememberCoroutineScope()\n    var officialDiagramLoading by remember { mutableStateOf(false) }\n    var officialDiagramStatus by remember { mutableStateOf("Oficjalne schematy NUC 244NX można pobrać na żądanie.") }\n    val diagrams by dao.observeTechnicalDiagrams().collectAsState(initial = emptyList())', 1)

page_anchor = '        item { Text("Zapisane schematy", style = MaterialTheme.typography.titleLarge) }'
if "Pobierz oficjalne schematy OEM NUC 244NX" not in source:
    if page_anchor not in source: raise SystemExit("Cannot find technical diagram list heading")
    diagram_ui = r'''        if (selectedMachineId == "numatic|nuc 244nx") {
            item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("Numatic NUC 244NX – dokumentacja producenta", style = MaterialTheme.typography.titleMedium)
                        Text("Pakiet obejmuje oficjalny rysunek rozstrzelony, szczegółowy diagram z lipca 2024 oraz rysunek ogólny z lutego 2024. PDF-y będą dostępne lokalnie także bez internetu.", style = MaterialTheme.typography.bodySmall)
                        Button(
                            enabled = !officialDiagramLoading, modifier = Modifier.fillMaxWidth(),
                            onClick = {
                                officialDiagramLoading = true
                                officialDiagramStatus = "Pobieranie dokumentacji Numatic…"
                                diagramScope.launch {
                                    var downloaded = 0; var skipped = 0; var errors = 0
                                    val directory = File(context.filesDir, "technical_diagrams").apply { mkdirs() }
                                    nuc244NxOfficialDiagrams.forEach { resource ->
                                        if (diagrams.any { it.machineId == selectedMachineId && it.source == resource.url }) skipped++
                                        else {
                                            val target = File(directory, "NUC244NX_${UUID.randomUUID()}.pdf")
                                            try {
                                                downloadOfficialNumaticDiagram(resource.url, target)
                                                dao.saveTechnicalDiagram(TechnicalDiagramEntity(
                                                    UUID.randomUUID().toString(), selectedMachineId, resource.title,
                                                    resource.assembly, target.absolutePath, resource.url
                                                ))
                                                downloaded++
                                            } catch (_: Exception) { target.delete(); errors++ }
                                        }
                                    }
                                    officialDiagramStatus = "Pobrano: $downloaded • już zapisane: $skipped • błędy: $errors."
                                    officialDiagramLoading = false
                                }
                            }
                        ) { Text(if (officialDiagramLoading) "Pobieranie…" else "Pobierz oficjalne schematy OEM NUC 244NX") }
                        Text(officialDiagramStatus, style = MaterialTheme.typography.bodySmall)
                        TextButton(onClick = {
                            runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://numaticsupport.com/technical-documents/nuc244nx/"))) }
                        }) { Text("Otwórz centrum wsparcia Numatic") }
                    }
                }
            }
        }
'''
    source = source.replace(page_anchor, diagram_ui + page_anchor, 1)

source = source.replace(
    'Text("Schematy pochodzą z materiałów dodanych przez użytkownika. Aplikacja nie pobiera ani nie przypisuje automatycznie rysunków OEM.", style = MaterialTheme.typography.bodySmall)',
    'Text("Możesz dodawać własne schematy oraz pobierać oficjalne dokumenty OEM dla obsługiwanych modeli. Dokumenty są przechowywane lokalnie.", style = MaterialTheme.typography.bodySmall)', 1
)
main.write_text(source, encoding="utf-8")

build = root / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, c1 = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 46", config, count=1)
config, c2 = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.15.0-alpha"', config, count=1)
if c1 != 1 or c2 != 1: raise SystemExit("Could not safely update ALFA 3.15 version metadata.")
build.write_text(config, encoding="utf-8")
print("Applied ALFA 3.15: licensed batch image caching and official NUC 244NX PDF library.")
