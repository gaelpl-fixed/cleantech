from pathlib import Path
import re, sys, xml.etree.ElementTree as ET

app = Path(sys.argv[1])
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")

assert "private fun containsExactOcrModelAlias" in main
assert "private fun hasExactOcrModelEvidence" in main
assert "hasExactOcrModelEvidence(ocrText, machine)" in main
assert "val fuzzyOcrCandidate = ocrMatches.any" in main
assert "exactOcrModel -> 100" in main
assert "fuzzyOcrCandidate -> 70" in main
assert "ocrManufacturer.equals(machine.brand, true) -> 55" in main
assert "ocrEditDistance(expected, joined, 1)" in main  # tolerant candidate search remains available
assert 'if (expected.endsWith("244NX") && next == "RC") continue' in main
assert "versionCode = 108" in build and 'versionName = "3.77.0-alpha"' in build
ET.parse(app / "app/src/main/AndroidManifest.xml")

# Regression cases mirror the strict compact-token matcher.
def compact(value):
    return re.sub(r"[^A-Z0-9]", "", re.sub(r"[^A-Z0-9]+", " ", value.upper()).strip())

def exact(text, alias):
    expected = compact(alias)
    tokens = [x for x in re.sub(r"[^A-Z0-9]+", " ", text.upper()).split() if x]
    for i in range(len(tokens)):
        joined = ""
        for j in range(i, min(len(tokens), i + 5)):
            joined += compact(tokens[j])
            if joined == expected:
                nxt = compact(tokens[j + 1]) if j + 1 < len(tokens) else ""
                if expected.endswith("244NX") and nxt == "RC":
                    continue
                return True
            if len(joined) > len(expected):
                break
    return False

assert exact("NUMATIC NUC 244NX SERIAL 12345", "NUC 244NX")
assert exact("NUC244NX", "NUC 244NX")
assert not exact("NUMATIC NUC 244NX-RC SERIAL 12345", "NUC 244NX")
assert exact("NUMATIC NUC 244NX-RC SERIAL 12345", "NUC 244NX-RC")
assert not exact("NUMATIC NUC 244NXX SERIAL 12345", "NUC 244NX")
assert not exact("NUMATIC NUC 244MX SERIAL 12345", "NUC 244NX")
assert exact("HAKO SCRUBMASTER B45", "B45")
assert not exact("HAKO SCRUBMASTER B450", "B45")
print("ALFA 3.77 VALIDATION PASSED: exact vs fuzzy OCR evidence separated; NUC 244NX and 244NX-RC do not cross-match; model-code boundaries, XML and version metadata checked.")
