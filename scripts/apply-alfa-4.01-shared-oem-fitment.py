#!/usr/bin/env python3
from pathlib import Path
import sys
app = Path(sys.argv[1])
main_path = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
gradle_path = app / "app/build.gradle.kts"
main = main_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")
old_related = '''    val relatedParts = partCatalog.filter { part ->
        part.brand.equals(machine.brand, true) && (
            part.model.equals(machine.model, true) ||
            part.model.split(Regex("[/,]")).any { it.trim().equals(machine.model, true) }
        )
    }'''
new_related = '''    // Shared OEM numbers are shown for another machine only when an explicit
    // compatibility relation links that exact machineId to the part.
    val relatedParts = partCatalog.filter { part ->
        part.brand.equals(machine.brand, true) && (
            part.model.equals(machine.model, true) ||
            part.model.split(Regex("[/,]")).any { it.trim().equals(machine.model, true) } ||
            explicitRelations.any { relation -> relation.partId == "\${part.brand.lowercase()}|\${part.number}" }
        )
    }'''
if main.count(old_related) != 1:
    raise SystemExit(f"expected exactly one MachineDetailPage relatedParts block, found {main.count(old_related)}")
main = main.replace(old_related, new_related)
old_relation = '''                        val relation = compatibilityRows.firstOrNull { it.partId == "\${p.brand.lowercase()}|\${p.number}" }
                        Text(buildString {
                            append("\${p.brand} • \${p.model}\\nNr: \${p.number} • \${p.category}")'''
new_relation = '''                        val relation = compatibilityRows.firstOrNull {
                            it.partId == "\${p.brand.lowercase()}|\${p.number}" &&
                                (selectedMachineId.isBlank() || it.machineId == selectedMachineId)
                        }
                        val displayedMachine = if (selectedMachine != null && relation?.machineId == selectedMachineId) {
                            "\${selectedMachine.brand} \${selectedMachine.model}"
                        } else {
                            "\${p.brand} \${p.model}"
                        }
                        Text(buildString {
                            append("$displayedMachine\\nNr: \${p.number} • \${p.category}")'''
if main.count(old_relation) != 1:
    raise SystemExit(f"expected exactly one PartsPage relation display block, found {main.count(old_relation)}")
main = main.replace(old_relation, new_relation)
if "versionCode = 132" not in gradle or 'versionName = "4.00.0-alpha"' not in gradle:
    raise SystemExit("unexpected base version; refusing to overwrite")
gradle = gradle.replace("versionCode = 132", "versionCode = 133", 1)
gradle = gradle.replace('versionName = "4.00.0-alpha"', 'versionName = "4.01.0-alpha"', 1)
main_path.write_text(main, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("ALFA 4.01 applied: relation-aware shared OEM parts, selected-machine-scoped relation status/display, version 133.")
