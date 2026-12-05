package pl.cleantech.app

import android.content.Context
import android.net.Uri
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream
import java.util.zip.ZipOutputStream

/** ZIP backup for technical diagrams, their source files and part markers. */
internal object DiagramBackup {
    suspend fun export(context: Context, uri: Uri, dao: CatalogDao): String {
        val diagrams = dao.allTechnicalDiagrams()
        val markers = dao.allDiagramMarkers()
        val root = JSONObject().apply {
            put("format", "AML-CleanTech-Diagrams")
            put("schemaVersion", 1)
            put("createdAt", System.currentTimeMillis())
            put("diagrams", JSONArray().apply {
                diagrams.forEachIndexed { index, diagram ->
                    val source = File(diagram.filePath)
                    val assetName = if (source.isFile) "assets/diagram_$index${source.extension.takeIf { it.isNotBlank() }?.let { ".$it" } ?: ".bin"}" else ""
                    put(JSONObject().apply {
                        put("diagramId", diagram.diagramId); put("machineId", diagram.machineId)
                        put("title", diagram.title); put("assembly", diagram.assembly)
                        put("source", diagram.source); put("createdAt", diagram.createdAt)
                        put("asset", assetName)
                    })
                }
            })
            put("markers", JSONArray().apply {
                markers.forEach { marker -> put(JSONObject().apply {
                    put("markerId", marker.markerId); put("diagramId", marker.diagramId)
                    put("compatibilityId", marker.compatibilityId); put("label", marker.label)
                    put("x", marker.x.toDouble()); put("y", marker.y.toDouble())
                }) }
            })
        }
        val resolver = context.contentResolver
        resolver.openOutputStream(uri)?.use { output ->
            ZipOutputStream(output).use { zip ->
                zip.putNextEntry(ZipEntry("manifest.json")); zip.write(root.toString(2).toByteArray(Charsets.UTF_8)); zip.closeEntry()
                diagrams.forEachIndexed { index, diagram ->
                    val source = File(diagram.filePath)
                    if (source.isFile) {
                        val assetName = "assets/diagram_$index${source.extension.takeIf { it.isNotBlank() }?.let { ".$it" } ?: ".bin"}"
                        zip.putNextEntry(ZipEntry(assetName)); source.inputStream().use { it.copyTo(zip) }; zip.closeEntry()
                    }
                }
            }
        } ?: error("Nie można utworzyć pliku kopii schematów.")
        return "Utworzono kopię schematów: ${diagrams.size} dokumentów i ${markers.size} oznaczeń."
    }

    suspend fun importBackup(context: Context, uri: Uri, dao: CatalogDao): String {
        val temp = File(context.cacheDir, "diagram-restore-${System.currentTimeMillis()}").apply { mkdirs() }
        try {
            context.contentResolver.openInputStream(uri)?.use { input ->
                ZipInputStream(input).use { zip ->
                    while (true) {
                        val entry = zip.nextEntry ?: break
                        val target = File(temp, entry.name).canonicalFile
                        require(target.path.startsWith(temp.canonicalPath + File.separator) || target == temp) { "Archiwum zawiera niedozwoloną ścieżkę." }
                        if (entry.isDirectory) target.mkdirs() else {
                            target.parentFile?.mkdirs()
                            target.outputStream().use { zip.copyTo(it) }
                        }
                        zip.closeEntry()
                    }
                }
            } ?: error("Nie można odczytać kopii schematów.")
            val manifestFile = File(temp, "manifest.json")
            require(manifestFile.isFile) { "Brak manifest.json w archiwum." }
            val root = JSONObject(manifestFile.readText(Charsets.UTF_8))
            require(root.optString("format") == "AML-CleanTech-Diagrams") { "To nie jest kopia schematów AML CleanTech." }
            require(root.optInt("schemaVersion", -1) == 1) { "Nieobsługiwana wersja kopii schematów." }

            val existing = dao.allTechnicalDiagrams().map { it.diagramId }.toSet()
            val diagramArray = root.optJSONArray("diagrams") ?: JSONArray()
            val restored = mutableListOf<TechnicalDiagramEntity>()
            val importedIds = mutableSetOf<String>()
            val targetDir = File(context.filesDir, "technical_diagrams").apply { mkdirs() }
            for (i in 0 until diagramArray.length()) {
                val item = diagramArray.getJSONObject(i)
                val id = item.getString("diagramId")
                if (id in existing) continue
                val machineId = item.getString("machineId")
                if (dao.findMachine(machineId) == null) continue
                val asset = item.optString("asset")
                val source = if (asset.isNotBlank()) {
                    val sourceFile = File(temp, asset).canonicalFile
                    require(sourceFile.path.startsWith(temp.canonicalPath + File.separator)) { "Nieprawidłowa ścieżka pliku schematu." }
                    if (!sourceFile.isFile) continue
                    val ext = sourceFile.extension.filter { it.isLetterOrDigit() }.take(8).ifBlank { "bin" }
                    val target = File(targetDir, "restored_${id.hashCode().toUInt().toString(16)}.$ext")
                    sourceFile.copyTo(target, overwrite = false)
                    target.absolutePath
                } else continue
                restored += TechnicalDiagramEntity(
                    diagramId = id, machineId = machineId, title = item.optString("title", "Schemat techniczny"),
                    assembly = item.optString("assembly", "Zespół nieprzypisany"), filePath = source,
                    source = item.optString("source", ""), createdAt = item.optLong("createdAt", System.currentTimeMillis())
                )
                importedIds += id
            }
            dao.insertTechnicalDiagramsWithoutOverwrite(restored)
            val markerArray = root.optJSONArray("markers") ?: JSONArray()
            val markers = mutableListOf<DiagramMarkerEntity>()
            for (i in 0 until markerArray.length()) {
                val item = markerArray.getJSONObject(i)
                val diagramId = item.getString("diagramId")
                val compatibilityId = item.getString("compatibilityId")
                if ((diagramId in importedIds || diagramId in existing) && dao.findCompatibility(compatibilityId) != null) {
                    markers += DiagramMarkerEntity(
                        markerId = item.getString("markerId"), diagramId = diagramId,
                        compatibilityId = compatibilityId, label = item.optString("label", ""),
                        x = item.optDouble("x", 0.0).toFloat().coerceIn(0f, 1f),
                        y = item.optDouble("y", 0.0).toFloat().coerceIn(0f, 1f)
                    )
                }
            }
            dao.insertDiagramMarkersWithoutOverwrite(markers)
            return "Import schemat zakończony: ${restored.size} dokumentów i ${markers.size} oznaczeń. Pominięto istniejące lub niepowiązane rekordy."
        } finally { temp.deleteRecursively() }
    }
}
