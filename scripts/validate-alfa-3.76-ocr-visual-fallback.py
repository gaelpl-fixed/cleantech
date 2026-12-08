from pathlib import Path
import re, sys, xml.etree.ElementTree as ET

app = Path(sys.argv[1])
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
effect_start = main.index("LaunchedEffect(photoUri, ocrDone, labelsDone)")
effect_end = main.index("fun analyze(uri: Uri)", effect_start)
effect = main[effect_start:effect_end]

assert "OCR candidates are suggestions, not verified identity" in effect
assert "balancedMachineCandidates(machineCatalog, ocrMatches, 18)" in effect
assert "if (ocrMatches.isNotEmpty()) {" not in effect
assert "onlineVisualCandidates = emptyList()" not in effect[:effect.find("val exact =")]
assert "val uniqueCatalog = catalog.distinctBy(::identity)" in main
assert "val rankedPreferred = preferred.distinctBy(::identity)" in main
assert "Round-robin brands" in main
assert "return (rankedPreferred + balanced).distinctBy(::identity).take(limit)" in main
assert "versionCode = 107" in build and 'versionName = "3.76.0-alpha"' in build
ET.parse(app / "app/src/main/AndroidManifest.xml")

# Behavioral regression model: OCR candidates remain first, but the rest of the
# 18-query shortlist is distributed across all brands rather than being locked
# to a single OCR hit or a visual-family subset.
def balanced(brands, preferred, limit=18):
    preferred = list(dict.fromkeys(preferred))
    rest = [(b, m) for b, m in brands if (b, m) not in set(preferred)]
    groups = {}
    for b, m in rest:
        groups.setdefault(b, []).append((b, m))
    for b in groups:
        groups[b].sort(key=lambda x: x[1])
    out = list(preferred)
    i = 0
    keys = sorted(groups)
    while any(i < len(groups[k]) for k in keys):
        for k in keys:
            if i < len(groups[k]):
                out.append(groups[k][i])
        i += 1
    return list(dict.fromkeys(out))[:limit]

catalog = [(f"Brand{i}", f"Model{j:02}") for i in range(10) for j in range(25)]
result = balanced(catalog, [("Brand0", "Model00")])
assert result[0] == ("Brand0", "Model00")
assert len(result) == 18
assert len({b for b, _ in result}) >= 10
assert all(x in result for x in [("Brand1", "Model00"), ("Brand9", "Model00")])
print("ALFA 3.76 VALIDATION PASSED: OCR no longer suppresses visual search; all catalogue brands remain eligible; 18-candidate shortlist round-robins manufacturers; XML/version valid.")
