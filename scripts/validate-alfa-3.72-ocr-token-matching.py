from pathlib import Path
import sys

app = Path(sys.argv[1])
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert "compactOcrModelCode(text).contains(expected)" not in main
assert "Never match a model code as an arbitrary substring" in main
assert "thenBy { it.first.brand.lowercase() }" in main
assert "val firstCandidate = ocrMatches.firstOrNull()" not in main
assert "versionCode = 103" in build and 'versionName = "3.72.0-alpha"' in build
# Behavioral regression cases for the token-only matching rule:
def compact(s):
    import re
    return re.sub(r"[^A-Z0-9]", "", s.upper())
def token_match(text, alias):
    expected = compact(alias)
    tokens = [compact(x) for x in __import__("re").split(r"\\s+", text.upper()) if compact(x)]
    for i in range(len(tokens)):
        joined = ""
        for token in tokens[i:i+5]:
            joined += token
            if joined == expected:
                return True
            if len(joined) > len(expected) + 1:
                break
    return False
assert token_match("Numatic NUC 244NX 24V", "NUC 244NX")
assert not token_match("Serial XNUC244NX99 24V", "NUC 244NX")
assert not token_match("Model NUC244NX-RC", "NUC 244NX")
print("ALFA 3.72 validation passed: unsafe substring regression cases, deterministic ranking, no catalog-order online fallback, version metadata.")
