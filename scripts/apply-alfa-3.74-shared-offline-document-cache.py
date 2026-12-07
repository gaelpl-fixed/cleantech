from pathlib import Path
import re,sys

app=Path(sys.argv[1])
main_path=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
main=main_path.read_text(encoding="utf-8")

# Remove any legacy Numatic-only shortcut if present in this baseline.
shortcut_label='Pokaż dokumentację Numatic NUC 244NX'
label_at=main.find(shortcut_label)
if label_at>=0:
    item_start=main.rfind("        item {",0,label_at)
    if item_start<0: raise SystemExit("ALFA 3.74: cannot locate enclosing NUC shortcut item.")
    brace=main.find("{",item_start); depth=0; item_end=None
    for i in range(brace,len(main)):
        if main[i]=="{": depth+=1
        elif main[i]=="}":
            depth-=1
            if depth==0: item_end=i+1; break
    if item_end is None: raise SystemExit("ALFA 3.74: cannot close NUC shortcut item.")
    main=main[:item_start]+main[item_end:]

# Remove the legacy NUC-specific downloader card; its documents are in the same
# model-indexed OEM list used by all manufacturers.
nuc_heading='Numatic NUC 244NX – dokumentacja producenta'
heading_at=main.find(nuc_heading)
if heading_at>=0:
    start=main.rfind('        if (listOf(',0,heading_at)
    if start<0:
        start=main.rfind('        if (',0,heading_at)
    if start<0: raise SystemExit("ALFA 3.74: cannot locate enclosing NUC-only document panel.")
    brace=main.find("{",start); depth=0; block_end=None
    for i in range(brace,len(main)):
        if main[i]=="{": depth+=1
        elif main[i]=="}":
            depth-=1
            if depth==0: block_end=i+1; break
    if block_end is None: raise SystemExit("ALFA 3.74: cannot close NUC-only document panel.")
    main=main[:start]+main[block_end:]
 
helper='''private fun isCachedTechnicalPdfValid(path: String): Boolean = runCatching {
    val file = File(path)
    if (!file.isFile || file.length() < 6 || !path.lowercase().endsWith(".pdf")) return@runCatching false
    file.inputStream().use { input ->
        val header = ByteArray(5)
        var offset = 0
        while (offset < header.size) {
            val count = input.read(header, offset, header.size - offset)
            if (count < 0) return@use false
            offset += count
        }
        header.toString(Charsets.US_ASCII) == "%PDF-"
    }
}.getOrDefault(false)

'''
if "private fun isCachedTechnicalPdfValid" not in main:
    anchor="private suspend fun downloadOfficialMachineDocument(url: String, target: File): Long"
    at=main.find(anchor)
    if at<0: raise SystemExit("ALFA 3.74: generic PDF downloader not found.")
    main=main[:at]+helper+main[at:]

old='''                                        if (diagrams.any { it.machineId == selectedMachineId && it.source == resource.url }) {
                                            skipped++
                                        } else {
                                            val target = File(directory, safeName + "_" + UUID.randomUUID().toString() + ".pdf")
'''
new='''                                        val existingForSource = diagrams.filter { it.machineId == selectedMachineId && it.source == resource.url }
                                        val validCached = existingForSource.firstOrNull { isCachedTechnicalPdfValid(it.filePath) }
                                        if (validCached != null) {
                                            skipped++
                                        } else {
                                            existingForSource.forEach { stale ->
                                                dao.deleteDiagramMarkersForDiagram(stale.diagramId)
                                                dao.deleteTechnicalDiagram(stale.diagramId)
                                                File(stale.filePath).delete()
                                            }
                                            val target = File(directory, safeName + "_" + UUID.randomUUID().toString() + ".pdf")
'''
if old not in main:
    raise SystemExit("ALFA 3.74: generic offline duplicate check not found.")
main=main.replace(old,new,1)

# Explicitly describe verified cache behaviour to the user in the UI.
main=main.replace(
'Pliki PDF pobrane tutaj są zapisywane w pamięci aplikacji i dostępne bez internetu. Dokumenty chronione prawem autorskim nie są kopiowane do publicznego APK.',
'Pliki PDF pobrane tutaj są zapisywane lokalnie i dostępne bez internetu. Aplikacja sprawdza poprawność lokalnego pliku; brakujący lub uszkodzony plik pobiera ponownie. Dokumenty chronione prawem autorskim nie są kopiowane do publicznego APK.',
1)
main_path.write_text(main,encoding="utf-8")

build_path=app/"app/build.gradle.kts"
build=build_path.read_text(encoding="utf-8")
build=re.sub(r"versionCode\s*=\s*\d+","versionCode = 105",build,count=1)
build=re.sub(r'versionName\s*=\s*"[^"]+"','versionName = "3.74.0-alpha"',build,count=1)
if "versionCode = 105" not in build or 'versionName = "3.74.0-alpha"' not in build:
    raise SystemExit("ALFA 3.74: could not set version metadata.")
build_path.write_text(build,encoding="utf-8")
print("ALFA 3.74 applied: removed the Numatic-only shortcut and duplicate panel; all indexed OEM PDFs use the shared selected-model offline flow; broken/missing cached PDFs are re-downloaded; version 105.")
