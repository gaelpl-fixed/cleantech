from pathlib import Path
import re, sys
app = Path(sys.argv[2])
main = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")
old = "    if(compactOcrModelCode(text).contains(expected)) return true"
if source.count(old) != 1: raise SystemExit(f"ALFA 3.72: OCR matcher anchor count={source.count(old)}")
source = source.replace(old, """    // Whole-payload substring matching disabled; contiguous OCR tokens only.""", 1)
old_rank = ".thenByDescending{compactOcrModelCode(it.third).length})"
new_rank = """.thenByDescending{compactOcrModelCode(it.third).length}
        .thenBy { it.first.brand.lowercase() }
        .thenBy { it.first.model.lowercase() })"""
if source.count(old_rank) != 1: raise SystemExit("ALFA 3.72: ranking anchor missing")
source = source.replace(old_rank, new_rank, 1)
old_query = """                                    val firstCandidate = ocrMatches.firstOrNull()
                                    if (firstCandidate != null) "\${firstCandidate.brand} \${firstCandidate.model}"
                                    else if (visualGroups.isNotEmpty()) "TASKI \${visualGroups.first()} cleaning machine"
                                    else "commercial floor scrubber cleaning machine" """
new_query = """                                    if (visualGroups.isNotEmpty()) "\${visualGroups.first()} commercial floor cleaning machine"
                                    else "commercial floor scrubber cleaning machine" """
if source.count(old_query) != 1: raise SystemExit("ALFA 3.72: first candidate query anchor missing")
source = source.replace(old_query, new_query, 1)
build = app / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, c = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 103", config, count=1)
config, v = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.72.0-alpha"', config, count=1)
if c != 1 or v != 1: raise SystemExit(f"ALFA 3.72: version metadata update failed code={c} name={v}")
main.write_text(source, encoding="utf-8")
build.write_text(config, encoding="utf-8")
print("ALFA 3.72 applied.")
