from pathlib import Path
import sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1])
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "val framePhase = phase" in main
assert "(framePhase + index.toFloat() / xPositions.size)" in main
assert "(phase + index.toFloat() / xPositions.size)" not in main
assert "Canvas(Modifier.fillMaxSize().zIndex(10000f))" in main
assert "FloatingSoapBubbleOverlay(startButtonWidth * 0.75f)" in main
assert "tween(14500, easing = LinearEasing)" in main
assert "versionCode = 83" in build and 'versionName = "3.52.0-alpha"' in build
ET.parse(root/"app/src/main/AndroidManifest.xml")
print("ALFA 3.52 VALIDATION PASSED: phase read during composition, Canvas uses fresh frame phase, topmost layer and 75% START size retained.")
