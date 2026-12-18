from pathlib import Path
import sys
root=Path(sys.argv[1])
g=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 124" in g and 'versionName = "3.92.0-alpha"' in g
print("ALFA 3.92 VERSION VALIDATION PASSED.")
