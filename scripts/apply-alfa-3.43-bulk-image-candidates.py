from pathlib import Path
import re,sys
root=Path(sys.argv[1]); app=Path(sys.argv[2])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
s=main.read_text(encoding="utf-8")
state="    var onlineBulkSaving by remember { mutableStateOf(false) }"
newstate="    var onlineBulkSaving by remember { mutableStateOf(false) }\n    var onlineCatalogBulkSaving by remember { mutableStateOf(false) }\n    var onlineCatalogBulkStatus by remember { mutableStateOf(\"Zdjęcia dla całej bazy nie zostały jeszcze sprawdzone.\") }"
license="                    Text(\"Pobierane są tylko obrazy z rozpoznaną licencją CC lub domeną publiczną; autor, licencja i źródło są zachowywane.\", style = MaterialTheme.typography.bodySmall)"
newui="                    Text(\"Pobierane są tylko obrazy z rozpoznaną licencją CC lub domeną publiczną; autor, licencja i źródło są zachowywane.\", style = MaterialTheme.typography.bodySmall)\n                    OutlinedButton(\n                        enabled = !onlineCatalogBulkSaving,\n                        modifier = Modifier.fillMaxWidth(),\n                        onClick = {\n                            onlineCatalogBulkSaving = true\n                            onlineCatalogBulkStatus = \"Rozpoczynam sprawdzanie wszystkich modeli katalogu…\"\n                            scope.launch {\n                                var saved = 0\n                                var notFound = 0\n                                var failed = 0\n                                val seenUrls = mutableSetOf<String>()\n                                val directory = File(context.filesDir, \"machine-reference-candidates\").apply { mkdirs() }\n                                val allModels = machineCatalog.distinctBy { \"${it.brand.lowercase()}|${it.model.lowercase()}\" }\n                                allModels.forEachIndexed { index, machine ->\n                                    onlineCatalogBulkStatus = \"Wyszukiwanie zdjęć ${index + 1}/${allModels.size}: ${machine.brand} ${machine.model}\"\n                                    val machineId = \"${machine.brand.lowercase()}|${machine.model.lowercase()}\"\n                                    try {\n                                        val found = searchOnlineMachineImages(\"${machine.brand} ${machine.model}\")\n                                        val candidates = found.filter {\n                                            isReusableCommonsLicense(it.license) &&\n                                                commonsImageTitleMatchesModel(it.title, machine.brand, machine.model) &&\n                                                seenUrls.add(it.pageUrl)\n                                        }.take(2)\n                                        if (candidates.isEmpty()) notFound++\n                                        candidates.forEach { image ->\n                                            val target = File(directory, \"${UUID.randomUUID()}.jpg\")\n                                            try {\n                                                val hash = saveOnlineMachineReference(image.thumbnailUrl, target)\n                                                val angle = inferReferenceViewFromTitle(image.title)\n                                                dao.insertMachineImageReference(\n                                                    MachineImageReferenceEntity(\n                                                        UUID.randomUUID().toString(),\n                                                        machineId,\n                                                        target.absolutePath,\n                                                        \"CANDIDATE\",\n                                                        visualFeatureTokensFromFile(target),\n                                                        \"\",\n                                                        \"Kandydat zdjęcia – dopasowanie nazwy pliku do modelu, wymaga potwierdzenia wizualnego • Wikimedia Commons • licencja: ${image.license} • autor: ${image.artist} • ${image.pageUrl}\",\n                                                        viewAngle = angle,\n                                                        visualHash = hash\n                                                    )\n                                                )\n                                                saved++\n                                            } catch (_: Exception) {\n                                                target.delete()\n                                                failed++\n                                            }\n                                        }\n                                    } catch (_: Exception) {\n                                        failed++\n                                    }\n                                }\n                                onlineCatalogBulkStatus = \"Zakończono: ${allModels.size} modeli sprawdzonych; ${saved} zdjęć zapisanych offline jako kandydaci; ${notFound} modeli bez pasującego zdjęcia; ${failed} błędów pobierania.\"\n                                statusMessage = onlineCatalogBulkStatus\n                                onlineCatalogBulkSaving = false\n                            }\n                        }\n                    ) {\n                        Text(if (onlineCatalogBulkSaving) \"Sprawdzanie całej bazy…\" else \"Wyszukaj i zapisz zdjęcia dla wszystkich modeli\")\n                    }\n                    Text(onlineCatalogBulkStatus, style = MaterialTheme.typography.bodySmall)\n                    Text(\"Kandydaci są przypisani do machine_id i zapisani offline, ale nie trafiają automatycznie do rozpoznawania, dopóki nie zostaną potwierdzeni. Chroni to przed uczeniem aplikacji na błędnych zdjęciach.\", style = MaterialTheme.typography.bodySmall)"
if state not in s or license not in s: raise SystemExit("ALFA 3.43: MainActivity anchors not found")
s=s.replace(state,newstate,1).replace(license,newui,1)
refline = '    val referencePhotos = savedImages.filter { it.imageType == "REFERENCE" }'
newrefline = refline + '\\n    val candidatePhotos = savedImages.filter { it.imageType == "CANDIDATE" }'
if refline not in s: raise SystemExit("ALFA 3.43: reference list anchor not found")
s=s.replace(refline,newrefline,1)
reviewAnchor = '                    Text("Zdjęcia referencyjne: ${referencePhotos.size}", style = MaterialTheme.typography.labelLarge)'
reviewUi = reviewAnchor + """
                    Text("Zdjęcia znalezione automatycznie – do potwierdzenia: ${candidatePhotos.size}", style = MaterialTheme.typography.labelLarge)
                    candidatePhotos.take(20).forEach { candidate ->
                        val linkedCandidate = machineCatalog.firstOrNull { "${it.brand.lowercase()}|${it.model.lowercase()}" == candidate.machineId }
                        Column(Modifier.fillMaxWidth()) {
                            Text("${linkedCandidate?.brand.orEmpty()} ${linkedCandidate?.model.orEmpty()} • ${candidate.viewAngle}", style = MaterialTheme.typography.bodySmall)
                            Text(candidate.note.take(220), style = MaterialTheme.typography.bodySmall)
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                TextButton(onClick = {
                                    scope.launch {
                                        dao.insertMachineImageReference(candidate.copy(imageType = "REFERENCE", note = candidate.note + " • potwierdzono ręcznie"))
                                        statusMessage = "Zdjęcie potwierdzone i dodane do rozpoznawania."
                                    }
                                }) { Text("Potwierdź i użyj") }
                                TextButton(onClick = {
                                    scope.launch {
                                        File(candidate.filePath).delete()
                                        dao.deleteMachineImageReference(candidate.imageId)
                                        statusMessage = "Odrzucono zdjęcie kandydujące."
                                    }
                                }) { Text("Odrzuć") }
                            }
                        }
                    }
"""
if reviewAnchor not in s: raise SystemExit("ALFA 3.43: candidate review UI anchor not found")
s=s.replace(reviewAnchor,reviewUi,1)

helper="""
private fun commonsImageTitleMatchesModel(title: String, brand: String, model: String): Boolean {
    val normalizedTitle = normalizeIdentificationText(title)
    val normalizedModel = normalizeIdentificationText(model)
    if (normalizedModel.length >= 3 && normalizedTitle.contains(normalizedModel)) return true
    val modelDigits = Regex("[0-9]+").findAll(model).map { it.value }.toList()
    return modelDigits.isNotEmpty() && modelDigits.all { normalizedTitle.contains(it) } &&
        normalizedTitle.contains(normalizeIdentificationText(brand).take(4))
}

"""
marker="private fun inferReferenceViewFromTitle(title: String): String {"
if marker not in s: raise SystemExit("ALFA 3.43: helper insertion marker not found")
s=s.replace(marker,helper+marker,1)
main.write_text(s,encoding="utf-8")
build=app/"app/build.gradle.kts"
cfg=build.read_text(encoding="utf-8")
cfg,a=re.subn(r"versionCode\s*=\s*\d+","versionCode = 74",cfg,count=1)
cfg,b=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.43.0-alpha"',cfg,count=1)
if a!=1 or b!=1: raise SystemExit("ALFA 3.43: failed to update app version")
build.write_text(cfg,encoding="utf-8")
print("ALFA 3.43 applied: batch Wikimedia Commons retrieval for all catalog models; only reusable-license, model-title-matched images are saved offline as linked CANDIDATE records; candidates excluded from recognition until confirmed.")
