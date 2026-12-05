from pathlib import Path
import re, sys

root = Path(sys.argv[1])
main = root / 'app/src/main/java/pl/cleantech/app/MainActivity.kt'
source = main.read_text(encoding='utf-8')

old_views = 'val preferredViews = listOf("front", "side", "rear", "handle", "controls", "brush-deck", "nameplate")'
new_views = '''val preferredViews = listOf(
    "front", "left", "right", "side", "rear", "handle", "controls", "control-panel",
    "recovery-tank", "clean-water-tank", "brush-deck", "squeegee", "battery", "nameplate", "in-use"
)'''
if old_views not in source: raise SystemExit('ALFA 3.23 preferred view list not found')
source = source.replace(old_views, new_views, 1)

# Pull more model-specific search terms and actually pass them to the multi-query search.
source = source.replace('for (termIndex in 0 until minOf(2, terms.length())) {', 'for (termIndex in 0 until minOf(4, terms.length())) {', 1)
source = source.replace('catalogReferenceQueries.take(2).forEach { add(it) }', 'catalogReferenceQueries.take(4).forEach { add(it) }', 1)
source = source.replace('}.map { it.replace(Regex("\\\\s+"), " ").trim() }.distinct().take(5)', '}.map { it.replace(Regex("\\\\s+"), " ").trim() }.distinct().take(7)', 1)

# The helper previously truncated the seven prepared queries back to four.
old_cap = 'queries.filter { it.isNotBlank() }.distinct().take(4).forEach { query ->'
if old_cap not in source: raise SystemExit('Multi-search query cap not found')
source = source.replace(old_cap, 'queries.filter { it.isNotBlank() }.distinct().take(7).forEach { query ->', 1)
source = source.replace('if (merged.size >= 16) return@withContext merged.values.take(16)', 'if (merged.size >= 24) return@withContext merged.values.take(24)', 1)
source = source.replace('merged.values.take(16).toList()', 'merged.values.take(24).toList()', 1)
source = source.replace('onlineImageStatus = "Automatyczne wyszukiwanie zdjęć porównawczych online: ${queries.first()}"', 'onlineImageStatus = "Wyszukiwanie zdjęć porównawczych: ${queries.size} zapytań, w tym ujęcia katalogowe modelu."', 1)

build = root / 'app/build.gradle.kts'
config = build.read_text(encoding='utf-8')
config, c1 = re.subn(r'versionCode\s*=\s*\d+', 'versionCode = 55', config, count=1)
config, c2 = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.24.0-alpha"', config, count=1)
if c1 != 1 or c2 != 1: raise SystemExit('Could not update ALFA 3.24 version metadata')
main.write_text(source, encoding='utf-8')
build.write_text(config, encoding='utf-8')
print('Applied ALFA 3.24 view-aware OEM image retrieval')