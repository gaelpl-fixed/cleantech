from pathlib import Path
import re,sys
root=Path(sys.argv[1])
main=root/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
db=root/"app/src/main/java/pl/cleantech/app/CatalogDatabase.kt"
gradle=root/"app/build.gradle.kts"
s=main.read_text(encoding="utf-8")
d=db.read_text(encoding="utf-8")
g=gradle.read_text(encoding="utf-8")
old_call='"Dane" -> CatalogDataPage(Modifier.padding(padding), dao, database)'
new_call=old_call
old_sig='private fun CatalogDataPage(modifier: Modifier, dao: CatalogDao, database: CatalogDatabase) {'
if old_call not in s or old_sig not in s:
    raise SystemExit("ALFA 3.90: expected ALFA 3.89 database-aware page not found")
dao_old='    @Query("SELECT * FROM machine_image_references WHERE machineId = :machineId ORDER BY createdAt DESC")'
dao_new='    @Query("SELECT * FROM machine_image_references ORDER BY createdAt DESC")\n    suspend fun allMachineImageReferences(): List<MachineImageReferenceEntity>\n\n'+dao_old
if "suspend fun allMachineImageReferences()" not in d:
    if dao_old not in d: raise SystemExit("ALFA 3.90: image DAO insertion point missing")
    d=d.replace(dao_old,dao_new,1)
if "var integrityStatus by remember" not in s:
    anchor='    var busy by remember { mutableStateOf(false) }'
    insert=anchor+'\n    var integrityStatus by remember { mutableStateOf("Audyt nie był jeszcze uruchomiony.") }\n    var integrityBusy by remember { mutableStateOf(false) }'
    if anchor not in s: raise SystemExit("ALFA 3.90: page state insertion point missing")
    s=s.replace(anchor,insert,1)
    marker='        item { Text("Bezpieczeństwo danych: import scala katalogi.'
    ui='''        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Kontrola integralności bazy", style = MaterialTheme.typography.titleMedium)
                    Text("Sprawdza osierocone powiązania maszyn, części, zdjęć, schematów i historii serwisowej oraz obecność lokalnych plików. Audyt niczego nie usuwa ani nie naprawia automatycznie.", style = MaterialTheme.typography.bodySmall)
                    Button(enabled = !busy && !integrityBusy, onClick = {
                        scope.launch {
                            integrityBusy = true
                            try { integrityStatus = CatalogIntegrityAudit.run(context, dao) }
                            catch (e: Exception) { integrityStatus = "Audyt nie powiódł się: ${e.message ?: "nieznany błąd"}" }
                            finally { integrityBusy = false }
                        }
                    }, modifier = Modifier.fillMaxWidth()) {
                        Text(if (integrityBusy) "Sprawdzanie…" else "Sprawdź integralność bazy")
                    }
                    Text(integrityStatus, style = MaterialTheme.typography.bodyMedium)
                }
            }
        }
'''
    if marker not in s: raise SystemExit("ALFA 3.90: UI insertion point missing")
    s=s.replace(marker,ui+marker,1)
if "versionCode = 122" not in g:
    g=re.sub(r'versionCode\s*=\s*\d+', 'versionCode = 122', g, count=1)
    g=re.sub(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.90.0-alpha"', g, count=1)
    if "versionCode = 122" not in g or 'versionName = "3.90.0-alpha"' not in g:
        raise SystemExit("ALFA 3.90: version metadata not updated")
audit=root/"app/src/main/java/pl/cleantech/app/CatalogIntegrityAudit.kt"
audit.write_text("""package pl.cleantech.app

import android.content.Context
import java.io.File

/**
 * Read-only referential and offline-file audit. No records or files are changed.
 */
internal object CatalogIntegrityAudit {
    suspend fun run(context: Context, dao: CatalogDao): String {
        val machines = dao.allMachines()
        val parts = dao.allParts()
        val relations = dao.allCompatibility()
        val images = dao.allMachineImageReferences()
        val diagrams = dao.allTechnicalDiagrams()
        val markers = dao.allDiagramMarkers()
        val serviceRecords = dao.allServiceRecords()
        val serviceStates = dao.allMachineServiceStates()
        val faults = dao.allMachineFaults()

        val machineIds = machines.map { it.machineId }.toSet()
        val partIds = parts.map { it.partId }.toSet()
        val relationIds = relations.map { it.compatibilityId }.toSet()
        val diagramIds = diagrams.map { it.diagramId }.toSet()
        val issues = mutableListOf<String>()

        fun missingFile(path: String): Boolean {
            if (path.isBlank()) return true
            val direct = File(path)
            val inFiles = File(context.filesDir, path)
            val inCache = File(context.cacheDir, path)
            return !direct.exists() && !inFiles.exists() && !inCache.exists()
        }

        val orphanRelations = relations.count { it.machineId !in machineIds || it.partId !in partIds }
        val orphanImages = images.count { it.machineId !in machineIds }
        val missingImages = images.count { missingFile(it.filePath) }
        val orphanDiagrams = diagrams.count { it.machineId !in machineIds }
        val missingDiagrams = diagrams.count { missingFile(it.filePath) }
        val orphanMarkers = markers.count { it.diagramId !in diagramIds || it.compatibilityId !in relationIds }
        val orphanService = serviceRecords.count { it.machineId !in machineIds }
        val orphanStates = serviceStates.count { it.machineId !in machineIds }
        val orphanFaults = faults.count { it.machineId !in machineIds }

        fun add(label: String, count: Int) {
            if (count > 0) issues += "$label: $count"
        }
        add("Powiązania część–maszyna z brakującym rekordem", orphanRelations)
        add("Zdjęcia przypisane do nieistniejącej maszyny", orphanImages)
        add("Brakujące pliki zdjęć", missingImages)
        add("Schematy przypisane do nieistniejącej maszyny", orphanDiagrams)
        add("Brakujące pliki schematów", missingDiagrams)
        add("Znaczniki bez schematu lub powiązania części", orphanMarkers)
        add("Wpisy historii serwisowej bez maszyny", orphanService)
        add("Stany serwisowe bez maszyny", orphanStates)
        add("Usterki bez maszyny", orphanFaults)

        val total = orphanRelations + orphanImages + missingImages + orphanDiagrams +
            missingDiagrams + orphanMarkers + orphanService + orphanStates + orphanFaults
        val header = "Audyt zakończony. Maszyny: ${machines.size}; części: ${parts.size}; powiązania: ${relations.size}; zdjęcia: ${images.size}; schematy: ${diagrams.size}; znaczniki: ${markers.size}."
        return if (total == 0) "$header\\nNie wykryto osieroconych relacji ani brakujących plików." 
        else "$header\\nWykryte problemy (łącznie $total):\\n" + issues.joinToString("\\n") + "\\nDane pozostawiono bez zmian."
    }
}
""",encoding="utf-8")
main.write_text(s,encoding="utf-8")
db.write_text(d,encoding="utf-8")
gradle.write_text(g,encoding="utf-8")
print("ALFA 3.90 read-only integrity audit applied")
