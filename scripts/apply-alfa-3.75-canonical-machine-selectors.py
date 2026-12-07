from pathlib import Path
import sys

app = Path(sys.argv[1])
path = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = path.read_text(encoding="utf-8")

def replace_function(source, start, end, replacement):
    a = source.find(start)
    if a < 0:
        raise SystemExit("ALFA 3.75: missing function " + start)
    b = source.find(end, a + len(start))
    if b < 0:
        raise SystemExit("ALFA 3.75: missing function boundary " + end)
    return source[:a] + replacement.rstrip() + "\n\n" + source[b:]

numatic_loader = '''private fun loadNumaticMachinesFromAssets(context: android.content.Context): List<Machine> = runCatching {
    val root = org.json.JSONObject(context.assets.open("numatic_models.json").bufferedReader(Charsets.UTF_8).use { it.readText() })
    val models = root.getJSONArray("models")
    buildList {
        for (i in 0 until models.length()) {
            val parsed = runCatching {
                val item = models.getJSONObject(i)
                val brand = item.optString("brand", "Numatic").trim()
                val model = item.optString("model").trim()
                if (brand.isBlank() || model.isBlank()) null else {
                    val aliases = item.optJSONArray("aliases")
                    val aliasText = if (aliases == null) "" else (0 until aliases.length()).map { aliases.optString(it) }.filter { it.isNotBlank() }.distinct().joinToString("; ")
                    val machineType = item.optString("type", "Maszyna czyszcząca")
                    val normalizedType = normalizeIdentificationText(machineType)
                    val type = when {
                        "samojezdna" in normalizedType || "ride on" in normalizedType -> "Ride-On"
                        "odkurzacz" in normalizedType -> "Compact / Upright"
                        "jednotarczowa" in normalizedType || "poler" in normalizedType -> "Single-Disc"
                        "zamiat" in normalizedType -> "Sweeper"
                        else -> "Walk-Behind"
                    }
                    val group = when {
                        "odkurzacz" in normalizedType -> "Odkurzacze"
                        "poler" in normalizedType || "jednotarczowa" in normalizedType -> "Polerki / maszyny jednotarczowe"
                        "zamiat" in normalizedType -> "Zamiatarki"
                        else -> "Szorowarki"
                    }
                    Machine(
                        brand = brand, model = model, type = type,
                        note = "Numatic 2026 catalog • ALIAS: $aliasText",
                        variant = item.optString("range", "Numatic"),
                        specs = listOf("Typ: $machineType", "Źródło: katalog Numatic 2026"),
                        dataStatus = "Indeks modelu producenta; specyfikację i wariant potwierdź po numerze seryjnym",
                        productGroup = group
                    )
                }
            }.getOrNull()
            if (parsed != null) add(parsed)
        }
    }
}.getOrElse { emptyList() }'''

expanded_loader = '''private fun loadExpandedManufacturerMachinesFromAssets(context: android.content.Context): List<Machine> = runCatching {
    val root = org.json.JSONObject(context.assets.open("expanded_manufacturer_models.json").bufferedReader(Charsets.UTF_8).use { it.readText() })
    val models = root.getJSONArray("models")
    buildList {
        for (i in 0 until models.length()) {
            val parsed = runCatching {
                val item = models.getJSONObject(i)
                val brand = item.optString("brand").trim()
                val model = item.optString("model").trim()
                if (brand.isBlank() || model.isBlank()) null else {
                    val aliases = item.optJSONArray("aliases")
                    val aliasText = if (aliases == null) "" else (0 until aliases.length())
                        .map { aliases.optString(it) }.filter { it.isNotBlank() }.distinct().joinToString("; ")
                    val machineType = item.optString("type", "Maszyna czyszcząca")
                    val category = item.optString("product_type", "Szorowarka prowadzona")
                    val normalized = normalizeIdentificationText(category + " " + machineType)
                    val type = when {
                        "samojezdna" in normalized || "ride on" in normalized -> "Ride-On"
                        "jednotarczowa" in normalized || "poler" in normalized -> "Single-Disc"
                        "zamiat" in normalized || "sweeper" in normalized -> "Sweeper"
                        else -> "Walk-Behind"
                    }
                    val group = when {
                        type == "Sweeper" -> "Zamiatarki"
                        type == "Single-Disc" -> "Polerki / maszyny jednotarczowe"
                        else -> "Szorowarki"
                    }
                    val search = item.optString("technical_document_search")
                    Machine(
                        brand = brand, model = model, type = type,
                        note = "Katalog wielomarkowy ALFA 3.18 • ALIAS: $aliasText • DOKUMENTACJA: $search",
                        variant = "Katalog producenta – indeks rozpoznawania",
                        specs = listOf("Kategoria: $category", "Typ: $machineType", "Wyszukiwanie dokumentacji OEM: $search"),
                        dataStatus = item.optString("data_status", "Indeks modelu; potwierdź wariant na tabliczce znamionowej"),
                        productGroup = group
                    )
                }
            }.getOrNull()
            if (parsed != null) add(parsed)
        }
    }
}.getOrElse { emptyList() }'''

source = replace_function(source, "private fun loadNumaticMachinesFromAssets", "private fun loadExpandedManufacturerMachinesFromAssets", numatic_loader)
# Replace expanded loader up to the next top-level private declaration.
start = source.find("private fun loadExpandedManufacturerMachinesFromAssets")
if start < 0:
    raise SystemExit("ALFA 3.75: expanded loader missing after replacement")
next_fn = source.find("\n\nprivate fun ", start + 10)
if next_fn < 0:
    raise SystemExit("ALFA 3.75: expanded loader boundary missing")
source = source[:start] + expanded_loader + source[next_fn:]

helper = '''private fun normalizedMachineCatalogIdentity(machine: Machine): String {
    val brand = normalizeIdentificationText(machine.brand).replace(" ", "")
    val model = normalizeIdentificationText(machine.model).replace(" ", "")
    return "$brand|$model"
}

private fun canonicalMachineCatalog(items: List<Machine>): List<Machine> =
    items.filter { it.brand.isNotBlank() && it.model.isNotBlank() }
        .distinctBy { normalizedMachineCatalogIdentity(it) }

'''
if "private fun normalizedMachineCatalogIdentity" not in source:
    anchor = "private fun loadNumaticMachinesFromAssets"
    pos = source.find(anchor)
    if pos < 0:
        raise SystemExit("ALFA 3.75: loader anchor missing")
    source = source[:pos] + helper + source[pos:]

# Use one canonical model identity for the master list and all three selectors.
source = source.replace(
    '(loaded + standardNuc).distinctBy { it.brand.trim().lowercase() + "|" + it.model.trim().lowercase() }',
    'canonicalMachineCatalog(loaded + standardNuc)',
    1
)
source = source.replace(
    '(bundledMachineCatalog + machineRows.map { it.toModel() })\n                .distinctBy { "${it.brand.trim().lowercase()}|${it.model.trim().lowercase()}" }',
    'canonicalMachineCatalog(bundledMachineCatalog + machineRows.map { it.toModel() })',
    1
)
source = source.replace(
    'val identificationTree = (machineCatalog + standardNuc244Nx)\n        .distinctBy { it.brand.trim().lowercase() + "|" + it.model.trim().lowercase() }\n        .groupBy { it.brand }.toSortedMap()',
    'val identificationTree = canonicalMachineCatalog(machineCatalog + standardNuc244Nx)\n        .groupBy { it.brand }.toSortedMap()',
    1
)
source = source.replace(
    'val machineOptions = machineCatalog.sortedWith(compareBy<Machine> { it.brand.lowercase() }.thenBy { it.model.lowercase() })',
    'val machineOptions = canonicalMachineCatalog(machineCatalog).sortedWith(compareBy<Machine> { it.brand.lowercase() }.thenBy { it.model.lowercase() })',
    1
)
source = source.replace('machineCatalog.forEach { machine -> DropdownMenuItem', 'canonicalMachineCatalog(machineCatalog).forEach { machine -> DropdownMenuItem')
source = source.replace('machineCatalog.forEach { item -> DropdownMenuItem(', 'canonicalMachineCatalog(machineCatalog).forEach { item -> DropdownMenuItem(')
source = source.replace('val filtered = machineCatalog.filter {', 'val filtered = canonicalMachineCatalog(machineCatalog).filter {', 1)

if "canonicalMachineCatalog(bundledMachineCatalog + machineRows.map { it.toModel() })" not in source:
    raise SystemExit("ALFA 3.75: master catalog merge not patched")
if "canonicalMachineCatalog(machineCatalog).sortedWith" not in source:
    raise SystemExit("ALFA 3.75: parts selector not patched")
if "val identificationTree = canonicalMachineCatalog(machineCatalog + standardNuc244Nx)" not in source:
    raise SystemExit("ALFA 3.75: scan selector not patched")
if source.count("canonicalMachineCatalog(machineCatalog).forEach") < 2:
    raise SystemExit("ALFA 3.75: schematic/maintenance selectors not patched")

path.write_text(source, encoding="utf-8")
build_path = app / "app/build.gradle.kts"
build = build_path.read_text(encoding="utf-8")
import re
build, n1 = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 106", build, count=1)
build, n2 = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.75.0-alpha"', build, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit("ALFA 3.75: version metadata not found")
build_path.write_text(build, encoding="utf-8")
print("ALFA 3.75 applied: per-row resilient machine JSON parsing; whitespace/punctuation-normalized canonical model identity; shared complete catalogue across machine, parts, schematic and scan selectors; version 106.")
