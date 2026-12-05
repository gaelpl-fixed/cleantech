from pathlib import Path
import re, sys

root = Path(sys.argv[1])
main = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")

old = '''            val exact = listOf(ocrManufacturer, ocrModel).filter { it.isNotBlank() }.joinToString(" ").trim()
            val catalogCandidate = ocrMatches.firstOrNull()?.let { "${it.brand} ${it.model}" }.orEmpty()
            val visualTerms = labels.map { it.substringBefore(" (").trim() }
                .filter { it.length >= 3 && !it.equals("machine", true) }
                .take(3).joinToString(" ")
            val queries = buildList {
                if (exact.isNotBlank()) add("$exact cleaning machine")
                if (catalogCandidate.isNotBlank()) add("$catalogCandidate floor cleaning machine")
                if (visualTerms.isNotBlank()) add("$visualTerms floor scrubber cleaning machine")
                if (isEmpty() || (exact.isBlank() && catalogCandidate.isBlank())) add("TASKI scrubber dryer floor cleaning machine")
            }.distinct().take(4)'''
new = '''            val exact = listOf(ocrManufacturer, ocrModel).filter { it.isNotBlank() }.joinToString(" ").trim()
            // Search several independently ranked catalog candidates, not only the first OCR hit.
            // Stored aliases help with OCR variants such as NUC 244 NX / NUC244NX-R.
            val catalogCandidates = ocrMatches.take(5).flatMap { machine ->
                val canonical = "${machine.brand} ${machine.model}"
                val aliases = machine.note.substringAfter("ALIAS:", "")
                    .split(";").map { it.trim() }
                    .filter { it.length >= 4 }.take(3)
                listOf(canonical) + aliases.map { "${machine.brand} $it" }
            }.distinct()
            val visualTerms = labels.map { it.substringBefore(" (").trim() }
                .filter { it.length >= 3 && !it.equals("machine", true) && !it.equals("floor", true) }
                .take(3).joinToString(" ")
            val queries = buildList {
                if (exact.isNotBlank()) add("$exact cleaning machine")
                catalogCandidates.forEach { candidate -> add("$candidate floor cleaning machine") }
                if (visualTerms.isNotBlank()) add("$visualTerms commercial floor scrubber")
                if (isEmpty()) add("commercial floor cleaning machine scrubber dryer")
            }.map { it.replace(Regex("\\s+"), " ").trim() }.distinct().take(4)'''
if old not in source:
    raise SystemExit("ALFA 3.12 online query construction block not found")
source = source.replace(old, new, 1)

# Make the search status transparent about multi-candidate retrieval.
source = source.replace(
    'onlineImageStatus = "Automatyczne wyszukiwanie zdjęć porównawczych online: ${queries.first()}"',
    'onlineImageStatus = "Wyszukiwanie zdjęć porównawczych dla ${queries.size} zapytań katalogowych."',
    1
)

build = root / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, c1 = re.subn(r"versionCode\\s*=\\s*\\d+", "versionCode = 53", config, count=1)
config, c2 = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.22.0-alpha"', config, count=1)
if c1 != 1 or c2 != 1:
    raise SystemExit("Could not safely update ALFA 3.22 version metadata.")
main.write_text(source, encoding="utf-8")
build.write_text(config, encoding="utf-8")
print("Applied ALFA 3.22 multi-candidate online image retrieval.")
