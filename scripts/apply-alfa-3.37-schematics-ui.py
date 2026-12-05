from pathlib import Path
import re, sys
app=Path(sys.argv[2]); p=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"; s=p.read_text(encoding="utf-8")
anchor="private fun sameDiagramMachineId(left: String, right: String): Boolean ="
helper=r'''
private data class IndexedMachineDocument(val title: String, val url: String)
private fun officialDocumentsForMachine(context: android.content.Context, machine: Machine): List<IndexedMachineDocument> {
    val identity=(machine.brand+"-"+machine.model).lowercase().replace(Regex("[^a-z0-9]+"),"-").trim('-')
    return runCatching {
        val root=org.json.JSONObject(context.assets.open("machine_schematic_index.json").bufferedReader(Charsets.UTF_8).use { it.readText() })
        val rows=root.optJSONArray("models") ?: return@runCatching emptyList()
        val out=mutableListOf<IndexedMachineDocument>()
        for(i in 0 until rows.length()) {
            val row=rows.optJSONObject(i) ?: continue
            if(!row.optString("catalog_identity").equals(identity,true)) continue
            val urls=row.optJSONArray("official_document_urls") ?: continue
            for(j in 0 until urls.length()) {
                val url=urls.optString(j).trim()
                if(!url.startsWith("https://",true)) continue
                if(android.net.Uri.parse(url).host.isNullOrBlank()) continue
                val label=url.substringAfterLast('/').substringBefore('?').replace(Regex("[-_]+")," ").take(72).ifBlank { "Dokument OEM "+(j+1) }
                out+=IndexedMachineDocument(label,url)
            }
        }
        out.distinctBy { it.url }
    }.getOrDefault(emptyList())
}
'''
if "private data class IndexedMachineDocument" not in s:
    if anchor not in s: raise SystemExit("missing helper anchor")
    s=s.replace(anchor,helper+anchor,1)
needle='    val machine = machineCatalog.firstOrNull { "\${it.brand.lowercase()}|\${it.model.lowercase()}" == selectedMachineId }\n'
if "val officialMachineDocuments = remember(selectedMachineId" not in s:
    if needle not in s: raise SystemExit("missing machine declaration")
    s=s.replace(needle,needle+'    val officialMachineDocuments = remember(selectedMachineId, machineCatalog) { machine?.let { officialDocumentsForMachine(context, it) } ?: emptyList() }\n',1)
ui_anchor='        if (listOf("numatic|nuc 244nx","numatic|nuc 244nx-r","numatic|244nx-rc").any { sameDiagramMachineId(selectedMachineId,it) }) {'
ui=r'''        if (machine != null) {
            item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("\${machine.brand} \${machine.model} – dokumentacja producenta", style = MaterialTheme.typography.titleMedium)
                        if (officialMachineDocuments.isEmpty()) {
                            Text("W indeksie nie ma jeszcze bezpośredniego dokumentu OEM dla tego modelu. Możesz wyszukać dokumentację u producenta.", style = MaterialTheme.typography.bodySmall)
                        } else {
                            Text("Dokumenty znalezione w indeksie OEM: \${officialMachineDocuments.size}. Otwierają się ze źródła producenta; nie są automatycznie zapisywane offline.", style = MaterialTheme.typography.bodySmall)
                            officialMachineDocuments.forEach { document ->
                                TextButton(onClick = {
                                    runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(document.url))) }
                                        .onFailure { status = "Nie można otworzyć dokumentu: \${it.localizedMessage ?: "błąd"}" }
                                }, modifier = Modifier.fillMaxWidth()) { Text(document.title, maxLines = 2) }
                            }
                        }
                    }
                }
            }
        }
'''
if "Dokumenty znalezione w indeksie OEM:" not in s:
    if ui_anchor not in s: raise SystemExit("missing UI anchor")
    s=s.replace(ui_anchor,ui+ui_anchor,1)
bp=app/"app/build.gradle.kts"; b=bp.read_text(encoding="utf-8")
b,a=re.subn(r"versionCode\s*=\s*\d+","versionCode = 68",b,count=1)
b,c=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.37.0-alpha"',b,count=1)
if a!=1 or c!=1: raise SystemExit("version update failed")
p.write_text(s,encoding="utf-8"); bp.write_text(b,encoding="utf-8")
print("ALFA 3.37 applied: generic OEM document loading and display for selected machine.")
