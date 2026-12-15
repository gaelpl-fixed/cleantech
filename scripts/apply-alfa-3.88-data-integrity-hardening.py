#!/usr/bin/env python3
from pathlib import Path
import re, sys, xml.etree.ElementTree as ET

app = Path(sys.argv[1])
main_path = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
main = main_path.read_text(encoding="utf-8")
if "import androidx.room.withTransaction" not in main:
    main = main.replace("import androidx.lifecycle.lifecycleScope\n", "import androidx.lifecycle.lifecycleScope\nimport androidx.room.withTransaction\n")
old = '''                when (importKind) {
                    "machines" -> dao.importMachinesWithoutOverwrite(CatalogTransfer.parseMachinesCsv(content))
                    "parts" -> dao.importPartsWithoutOverwrite(CatalogTransfer.parsePartsCsv(content))
                    else -> {
                        val backup = CatalogTransfer.parseBackup(content)
                        dao.importMachinesWithoutOverwrite(backup.machines)
                        dao.importPartsWithoutOverwrite(backup.parts)
                        val validRelations = backup.compatibility.filter { relation ->
                            dao.findMachine(relation.machineId) != null && dao.findPartById(relation.partId) != null
                        }
                        dao.insertCompatibilityWithoutOverwrite(validRelations)
                        val validServiceRecords = backup.serviceRecords.filter { dao.findMachine(it.machineId) != null }
                        dao.importServiceRecordsWithoutOverwrite(validServiceRecords)
                        dao.importMachineServiceStatesWithoutOverwrite(backup.serviceStates.filter { dao.findMachine(it.machineId) != null })
                        dao.importMachineFaultsWithoutOverwrite(backup.machineFaults.filter { dao.findMachine(it.machineId) != null })
                    }
                }'''
new = '''                database.withTransaction {
                    when (importKind) {
                        "machines" -> dao.importMachinesWithoutOverwrite(CatalogTransfer.parseMachinesCsv(content))
                        "parts" -> dao.importPartsWithoutOverwrite(CatalogTransfer.parsePartsCsv(content))
                        else -> {
                            val backup = CatalogTransfer.parseBackup(content)
                            dao.importMachinesWithoutOverwrite(backup.machines)
                            dao.importPartsWithoutOverwrite(backup.parts)
                            val validRelations = backup.compatibility.filter { relation ->
                                dao.findMachine(relation.machineId) != null && dao.findPartById(relation.partId) != null
                            }
                            dao.insertCompatibilityWithoutOverwrite(validRelations)
                            val validServiceRecords = backup.serviceRecords.filter { dao.findMachine(it.machineId) != null }
                            dao.importServiceRecordsWithoutOverwrite(validServiceRecords)
                            dao.importMachineServiceStatesWithoutOverwrite(backup.serviceStates.filter { dao.findMachine(it.machineId) != null })
                            dao.importMachineFaultsWithoutOverwrite(backup.machineFaults.filter { dao.findMachine(it.machineId) != null })
                        }
                    }
                }'''
if old not in main:
    raise SystemExit("ALFA 3.88: import block not found; refusing unsafe partial patch.")
main = main.replace(old, new, 1)
main_path.write_text(main, encoding="utf-8")

diagram_path = app / "app/src/main/java/pl/cleantech/app/DiagramBackup.kt"
diagram = diagram_path.read_text(encoding="utf-8")
old_loop = '''                ZipInputStream(input).use { zip ->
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
                }'''
new_loop = '''                ZipInputStream(input).use { zip ->
                    var entryCount = 0
                    var totalExpandedBytes = 0L
                    val buffer = ByteArray(8192)
                    while (true) {
                        val entry = zip.nextEntry ?: break
                        entryCount += 1
                        require(entryCount <= MAX_ARCHIVE_ENTRIES) { "Archiwum zawiera zbyt wiele plików." }
                        val target = File(temp, entry.name).canonicalFile
                        require(target.path.startsWith(temp.canonicalPath + File.separator) || target == temp) { "Archiwum zawiera niedozwoloną ścieżkę." }
                        if (entry.isDirectory) {
                            target.mkdirs()
                        } else {
                            target.parentFile?.mkdirs()
                            var entryBytes = 0L
                            target.outputStream().buffered().use { output ->
                                while (true) {
                                    val count = zip.read(buffer)
                                    if (count < 0) break
                                    entryBytes += count
                                    totalExpandedBytes += count
                                    require(entryBytes <= MAX_ENTRY_BYTES) { "Plik w archiwum przekracza dozwolony rozmiar." }
                                    require(totalExpandedBytes <= MAX_TOTAL_EXPANDED_BYTES) { "Archiwum po rozpakowaniu przekracza limit bezpieczeństwa." }
                                    if (entry.name == "manifest.json") require(entryBytes <= MAX_MANIFEST_BYTES) { "Manifest kopii jest zbyt duży." }
                                    output.write(buffer, 0, count)
                                }
                            }
                        }
                        zip.closeEntry()
                    }
                }'''
if old_loop not in diagram:
    raise SystemExit("ALFA 3.88: ZIP extraction loop not found; refusing unsafe partial patch.")
diagram = diagram.replace(old_loop, new_loop, 1)
diagram = diagram.replace('internal object DiagramBackup {', '''internal object DiagramBackup {
    private const val MAX_ARCHIVE_ENTRIES = 256
    private const val MAX_ENTRY_BYTES = 64L * 1024L * 1024L
    private const val MAX_TOTAL_EXPANDED_BYTES = 256L * 1024L * 1024L
    private const val MAX_MANIFEST_BYTES = 8L * 1024L * 1024L''', 1)
diagram_path.write_text(diagram, encoding="utf-8")

manifest_path = app / "app/src/main/AndroidManifest.xml"
manifest = manifest_path.read_text(encoding="utf-8")
if 'android:allowBackup="true"' in manifest:
    manifest = manifest.replace('android:allowBackup="true"', 'android:allowBackup="false"', 1)
elif 'android:allowBackup="false"' not in manifest:
    raise SystemExit("ALFA 3.88: allowBackup attribute not found.")
manifest_path.write_text(manifest, encoding="utf-8")

gradle_path = app / "app/build.gradle.kts"
gradle = gradle_path.read_text(encoding="utf-8")
gradle, c1 = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 119", gradle, count=1)
gradle, c2 = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.88.0-alpha"', gradle, count=1)
if c1 != 1 or c2 != 1:
    raise SystemExit("ALFA 3.88: version metadata update failed.")
gradle_path.write_text(gradle, encoding="utf-8")
ET.parse(manifest_path)
print("ALFA 3.88 applied: JSON/CSV imports run in one Room transaction; diagram ZIP restore has entry/per-file/total/manifest limits; Android automatic cloud/device backup disabled in favor of explicit in-app export; version 119.")
