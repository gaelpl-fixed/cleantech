from pathlib import Path
import sys
root = Path(sys.argv[1])
main = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")
if "private fun loadNumaticMachinesFromAssets" not in source:
    marker = "class MainActivity : ComponentActivity() {"
    if marker not in source: raise SystemExit("Cannot find MainActivity insertion point.")
    helper = r'''
private fun loadNumaticMachinesFromAssets(context: android.content.Context): List<Machine> = runCatching {
    val root = org.json.JSONObject(context.assets.open("numatic_models.json").bufferedReader(Charsets.UTF_8).use { it.readText() })
    val models = root.getJSONArray("models")
    buildList {
        for (i in 0 until models.length()) {
            val item = models.getJSONObject(i)
            val brand = item.optString("brand", "Numatic")
            val model = item.optString("model").trim()
            if (model.isBlank()) continue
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
            add(Machine(
                brand = brand, model = model, type = type,
                note = "Numatic 2026 catalog • ALIAS: $aliasText",
                variant = item.optString("range", "Numatic"),
                specs = listOf("Typ: $machineType", "Źródło: katalog Numatic 2026"),
                dataStatus = "Indeks modelu producenta; specyfikację i wariant potwierdź po numerze seryjnym",
                productGroup = group
            ))
        }
    }
}.getOrElse { emptyList() }

'''
    source = source.replace(marker, helper + marker, 1)
source = source.replace(
    "dao.insertMissingMachines(machines.map { it.toEntity() })",
    "val bundledMachines = machines + loadNumaticMachinesFromAssets(applicationContext)\n            dao.insertMissingMachines(bundledMachines.distinctBy { it.brand + \"|\" + it.model }.map { it.toEntity() })", 1)
source = source.replace(
    "val machineCatalog = if (machineRows.isEmpty()) machines else machineRows.map { it.toModel() }",
    "val machineCatalog = if (machineRows.isEmpty()) machines + loadNumaticMachinesFromAssets(this@MainActivity) else machineRows.map { it.toModel() }", 1)
old = 'val aliases = machine.model.split(Regex("[/,|()]"))'
new = 'val storedAliases = machine.note.substringAfter("ALIAS:", "").split(";").map { it.trim() }.filter { it.isNotBlank() }\n        val aliases = (listOf(machine.model) + storedAliases).flatMap { it.split(Regex("[/,|()]")) }'
if old in source: source = source.replace(old, new, 1)
elif "val storedAliases = machine.note.substringAfter" not in source: raise SystemExit("Cannot locate OCR model alias matching block.")
source = source.replace("by GAEL • ALFA 3.3", "by GAEL • ALFA 3.13", 1)
main.write_text(source, encoding="utf-8")
print("Integrated Numatic asset into Room catalog and OCR alias matching.")
