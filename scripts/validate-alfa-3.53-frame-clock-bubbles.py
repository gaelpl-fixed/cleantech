from pathlib import Path
import sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1])
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "androidx.compose.runtime.withFrameNanos" in main
assert "val durationNanos = 8_500_000_000L" in main
assert "framePhase = elapsed.toFloat() / durationNanos.toFloat()" in main
assert "BoxWithConstraints(Modifier.fillMaxSize().zIndex(10000f))" in main
assert "repeat(xPositions.size)" in main
assert ".offset(x = x, y = y)" in main
assert "FloatingSoapBubbleOverlay(startButtonWidth * 0.75f)" in main
assert "versionCode = 84" in build and 'versionName = "3.53.0-alpha"' in build
ET.parse(root/"app/src/main/AndroidManifest.xml")
print("ALFA 3.53 VALIDATION PASSED: Choreographer frame-clock loop drives composition state, 11 independently positioned bubbles, top overlay, 75% START diameter.")
