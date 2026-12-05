from pathlib import Path
import re, sys

root = Path(sys.argv[1])
main = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")

helper = r'''
private fun loadExpandedManufacturerMachinesFromAssets(context: android.content.Context): List<Machine> = runCatching {
    val root = org.json.JSONObject(context.assets.open("expanded_manufacturer_models.json").bufferedReader(Charsets.UTF_8).use { it.readText() })
    val models = root.getJSONArray("models")
    buildList {
        for (i in 0 until models.length()) {
            val item = models.getJSONObject(i)
            val brand = item.optString("brand").trim()
            val model = item.optString("model").trim()
            if (brand.isBlank() || model.isBlank()) continue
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
            add(Machine(
                brand = brand, model = model, type = type,
                note = "Katalog wielomarkowy ALFA 3.18 • ALIAS: $aliasText • DOKUMENTACJA: $search",
                variant = "Katalog producenta – indeks rozpoznawania",
                specs = listOf("Kategoria: $category", "Typ: $machineType", "Wyszukiwanie dokumentacji OEM: $search"),
                dataStatus = item.optString("data_status", "Indeks modelu; potwierdź wariant na tabliczce znamionowej"),
                productGroup = group
            ))
        }
    }
}.getOrElse { emptyList() }

'''
if "private fun loadExpandedManufacturerMachinesFromAssets" not in source:
    marker = "class MainActivity : ComponentActivity() {"
    if marker not in source:
        raise SystemExit("Cannot find MainActivity insertion point.")
    source = source.replace(marker, helper + marker, 1)

old = "val bundledMachines = machines + loadNumaticMachinesFromAssets(applicationContext)"
new = "val bundledMachines = machines + loadNumaticMachinesFromAssets(applicationContext) + loadExpandedManufacturerMachinesFromAssets(applicationContext)"
if old in source:
    source = source.replace(old, new, 1)
elif "loadExpandedManufacturerMachinesFromAssets(applicationContext)" not in source:
    raise SystemExit("Cannot locate bundled machine insertion point.")

old = "machines + loadNumaticMachinesFromAssets(this@MainActivity)"
new = "machines + loadNumaticMachinesFromAssets(this@MainActivity) + loadExpandedManufacturerMachinesFromAssets(this@MainActivity)"
if old in source:
    source = source.replace(old, new, 1)
elif "loadExpandedManufacturerMachinesFromAssets(this@MainActivity)" not in source:
    raise SystemExit("Cannot locate machine catalog fallback.")

main.write_text(source, encoding="utf-8")

assets = root / "app/src/main/assets"
assets.mkdir(parents=True, exist_ok=True)
import shutil
source_json = Path(sys.argv[2]) / "data/expanded_manufacturer_models.json"
if not source_json.exists():
    raise SystemExit("Expanded manufacturer catalog is missing.")
shutil.copy2(source_json, assets / "expanded_manufacturer_models.json")

build = root / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, c1 = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 49", config, count=1)
config, c2 = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.18.0-alpha"', config, count=1)
if c1 != 1 or c2 != 1:
    raise SystemExit("Could not safely update ALFA 3.18 version metadata.")
build.write_text(config, encoding="utf-8")
print("Integrated multi-brand model catalog into app assets, Room seeding and local catalog fallback.")
