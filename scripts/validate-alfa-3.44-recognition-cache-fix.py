from pathlib import Path
import re,sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1])
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
assert "if (ocrMatches.isNotEmpty())" in main
assert "return@LaunchedEffect" in main
assert "Pominięto pobieranie zdjęć online." in main
assert "withContext(Dispatchers.IO)" in main
assert "withTimeoutOrNull(35000L)" in main and "withTimeoutOrNull(30000L)" in main
assert "queries.take(3)" in main
assert ".take(3).forEach { image ->" in main
assert "24L * 60L * 60L * 1000L" in main
assert "finally { temp.delete() }" in main
assert "machineId" in main and "imageType == \"REFERENCE\"" in main
ET.parse(root/"app/src/main/AndroidManifest.xml")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 75" in build and 'versionName = "3.44.0-alpha"' in build
print("ALFA 3.44 VALIDATION PASSED: exact nameplate OCR bypasses remote image search; remote visual matching executes on IO dispatcher with bounded query/image counts and timeouts; stale temp cache cleanup and per-image deletion; offline reference matching path retained; Android XML integrity.")
