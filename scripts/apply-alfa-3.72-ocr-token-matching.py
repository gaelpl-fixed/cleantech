from pathlib import Path
import re, sys
app = Path(sys.argv[2])
main = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")
pattern = r"(?m)^.*compactOcrModelCode\(text\).*contains\(expected\).*$"
source, count = re.subn(pattern, "    // Disabled whole-OCR substring match; use token-bounded matching below.", source, count=1)
if count != 1:
    near = [x for x in source.splitlines() if "contains(expected)" in x or "compactOcrModelCode(text)" in x]
    raise SystemExit(f"ALFA 3.72: OCR matcher pattern count={count}; candidates={near[:8]}")
rank = ".thenByDescending{compactOcrModelCode(it.third).length})"
if source.count(rank) != 1: raise SystemExit("ALFA 3.72: ranking anchor missing")
source = source.replace(rank, """.thenByDescending{compactOcrModelCode(it.third).length}
        .thenBy { it.first.brand.lowercase() }
        .thenBy { it.first.model.lowercase() })""", 1)
q = re.compile(r'(?m)^\s*val firstCandidate = ocrMatches\.firstOrNull\(\)\n\s*if \(firstCandidate != null\).*?\n\s*else "commercial floor scrubber cleaning machine"$')
source, qc = q.subn('''                                    if (visualGroups.isNotEmpty()) "\${visualGroups.first()} commercial floor cleaning machine"
                                    else "commercial floor scrubber cleaning machine"''', source, count=1)
if qc != 1: raise SystemExit(f"ALFA 3.72: first-candidate query anchor count={qc}")
build = app / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, c = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 103", config, count=1)
config, v = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.72.0-alpha"', config, count=1)
if c != 1 or v != 1: raise SystemExit(f"ALFA 3.72: version metadata update failed code={c} name={v}")
main.write_text(source, encoding="utf-8")
build.write_text(config, encoding="utf-8")
print("ALFA 3.72 applied.")
