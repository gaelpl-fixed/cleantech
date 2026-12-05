from pathlib import Path
import re, sys

root = Path(sys.argv[1])
main = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")

start = source.find("            val catalogCandidates = ocrMatches.take(5).flatMap { machine ->")
end = source.find("            val visualTerms =", start)
if start < 0 or end < 0 or end <= start:
    raise SystemExit("Could not locate ALFA 3.22 catalog candidate block")

replacement = r'''            val catalogCandidates = ocrMatches.take(4).flatMap { machine ->
                val canonical = "\${machine.brand} \${machine.model}"
                // Alias text ends before the documentation metadata appended by the catalog loader.
                val aliasText = machine.note.substringAfter("ALIAS:", "").substringBefore(" •")
                val aliases = aliasText.split(";").map { it.trim() }
                    .filter { it.length >= 4 }.take(3)
                listOf(canonical) + aliases.map { "\${machine.brand} \$it" }
            }.distinct()

            // Use model-specific view prompts already stored in the bundled OEM catalogs.
            // These are search prompts, not bundled/licensed photographs.
            val catalogReferenceQueries = buildList {
                for (machine in ocrMatches.take(3)) {
                    for (assetName in listOf("numatic_models.json", "expanded_manufacturer_models.json")) {
                        runCatching {
                            org.json.JSONObject(context.assets.open(assetName).bufferedReader(Charsets.UTF_8).use { it.readText() })
                        }.getOrNull()?.optJSONArray("models")?.let { rows ->
                            for (index in 0 until rows.length()) {
                                val item = rows.optJSONObject(index) ?: continue
                                if (normalizeIdentificationText(item.optString("brand")) != normalizeIdentificationText(machine.brand) ||
                                    normalizeIdentificationText(item.optString("model")) != normalizeIdentificationText(machine.model)) continue
                                item.optJSONArray("visual_search_terms")?.let { terms ->
                                    for (termIndex in 0 until minOf(2, terms.length())) {
                                        terms.optString(termIndex).takeIf { it.isNotBlank() }?.let { add(it) }
                                    }
                                }
                                item.optJSONArray("reference_image_queries")?.let { views ->
                                    val preferredViews = listOf("front", "side", "rear", "handle", "controls", "brush-deck", "nameplate")
                                    for (view in preferredViews) {
                                        val match = (0 until views.length()).asSequence()
                                            .mapNotNull { views.optJSONObject(it) }
                                            .firstOrNull { it.optString("view").equals(view, true) }
                                        match?.optString("query")?.takeIf { it.isNotBlank() }?.let { add(it) }
                                    }
                                }
                            }
                        }
                    }
                }
            }.distinct().take(6)
'''
source = source[:start] + replacement + source[end:]

old = '''            val queries = buildList {
                if (exact.isNotBlank()) add("\$exact cleaning machine")
                catalogCandidates.forEach { candidate -> add("\$candidate floor cleaning machine") }
                if (visualTerms.isNotBlank()) add("\$visualTerms commercial floor scrubber")
                if (isEmpty()) add("commercial floor cleaning machine scrubber dryer")
            }.map { it.replace(Regex("\\\\s+"), " ").trim() }.distinct().take(4)'''
new = '''            val queries = buildList {
                if (exact.isNotBlank()) add("\$exact cleaning machine")
                catalogCandidates.take(2).forEach { candidate -> add("\$candidate floor cleaning machine") }
                catalogReferenceQueries.take(2).forEach { add(it) }
                if (visualTerms.isNotBlank()) add("\$visualTerms commercial floor scrubber")
                if (isEmpty()) add("commercial floor cleaning machine scrubber dryer")
            }.map { it.replace(Regex("\\\\s+"), " ").trim() }.distinct().take(5)'''
if old not in source:
    raise SystemExit("Could not locate ALFA 3.22 query builder")
source = source.replace(old, new, 1)

build = root / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, c1 = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 54", config, count=1)
config, c2 = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.23.0-alpha"', config, count=1)
if c1 != 1 or c2 != 1:
    raise SystemExit("Could not safely update ALFA 3.23 version metadata.")

main.write_text(source, encoding="utf-8")
build.write_text(config, encoding="utf-8")
print("Applied ALFA 3.23 model-specific reference-image retrieval.")
