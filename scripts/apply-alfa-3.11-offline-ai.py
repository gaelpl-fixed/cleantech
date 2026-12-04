from pathlib import Path
import re, sys

root = Path(sys.argv[1])
main = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")

# Expand the existing on-device ML Kit label-to-machine-family mapping.
start = source.find("private fun inferProductGroupsFromLabels(")
if start < 0:
    raise SystemExit("Cannot find inferProductGroupsFromLabels; refusing to build a partial 3.11 patch.")
end_marker = "\n}\n\nprivate fun loadIdentificationPreview"
end = source.find(end_marker, start)
if end < 0:
    raise SystemExit("Cannot locate end of inferProductGroupsFromLabels.")
replacement = r'''private fun inferProductGroupsFromLabels(labels: List<String>): List<String> {
    val words = normalizeIdentificationText(labels.joinToString(" "))
    val groups = linkedSetOf<String>()
    fun has(vararg terms: String) = terms.any { normalizeIdentificationText(it) in words }

    // ML Kit Image Labeling is an on-device general-purpose model. These rules
    // translate its broad labels into machine families; they do not claim an
    // exact model identification.
    if (has("scrubber", "scrubber dryer", "floor scrubber", "ride on scrubber",
            "walk behind scrubber", "floor cleaner", "floor cleaning machine",
            "floor washing machine", "automatic scrubber", "szorowarka", "maszyna czyszczaca")) {
        groups += "Szorowarki"
    }
    if (has("sweeper", "sweeping machine", "ride on sweeper", "industrial sweeper",
            "street sweeper", "floor sweeper", "zamiatarka")) {
        groups += "Zamiatarki"
    }
    if (has("vacuum", "vacuum cleaner", "industrial vacuum", "wet dry vacuum",
            "vacuum cleaner machine", "odkurzacz")) {
        groups += "Odkurzacze"
        if (has("industrial", "heavy duty", "factory", "workshop")) groups += "Odkurzacze przemysłowe"
    }
    if (has("polisher", "floor buffer", "buffer machine", "single disc machine",
            "floor polishing machine", "burnisher", "high speed burnisher", "polerka")) {
        groups += "Polerki / maszyny jednotarczowe"
    }
    if (has("carpet cleaner", "carpet extractor", "upholstery cleaner",
            "spray extraction", "extraction cleaner", "ekstraktor", "pranie wykladzin")) {
        groups += "Ekstrakcyjne do wykładzin"
    }
    if (has("pressure washer", "power washer", "high pressure cleaner",
            "pressure cleaning machine", "myjka cisnieniowa")) {
        groups += "Myjki ciśnieniowe"
    }
    if (has("steam cleaner", "steam cleaning machine", "steamer", "parownica")) groups += "Parownice"
    if (has("sweeper scrubber", "combination machine", "sweeping scrubber",
            "combination scrubber", "zamiatajaco szorujaca")) {
        groups += "Maszyny zamiatająco-szorujące"
    }
    if (has("autonomous cleaning robot", "robotic floor cleaner", "cleaning robot",
            "autonomous scrubber", "robot sprzatajacy")) {
        groups += "Maszyny autonomiczne"
    }
    if (has("floor dryer", "air mover", "carpet dryer", "osuszacz podlogowy")) {
        groups += "Osuszacze podłogowe"
    }

    // Avoid overconfident guesses from generic labels.
    if (groups.isEmpty() && has("floor", "flooring", "hard surface", "podloga")) {
        groups += "Szorowarki"
        groups += "Polerki / maszyny jednotarczowe"
    }
    return groups.toList()
}'''
source = source[:start] + replacement + source[end + 2:]

# Keep status text explicit about the offline, broad-category nature of ML Kit.
source = source.replace(
    'Analiza ML Kit zawęża grupę urządzeń. To model ogólnego obrazu, nie klasyfikator konkretnych maszyn — sugestie wymagają potwierdzenia.',
    'Analiza ML Kit działa lokalnie i offline. Wskazuje rodzinę urządzeń, nie potwierdza konkretnego modelu — sprawdź oznaczenia i katalog.'
)
main.write_text(source, encoding="utf-8")

build = root / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, count_code = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 42", config, count=1)
config, count_name = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.11.0-alpha"', config, count=1)
if count_code != 1 or count_name != 1:
    raise SystemExit("Could not safely update Android version metadata.")
build.write_text(config, encoding="utf-8")
print("Applied ALFA 3.11 offline ML Kit machine-family improvements.")
