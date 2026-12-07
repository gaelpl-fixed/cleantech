from pathlib import Path
import re,sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1])
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
start=main.index("private fun BrandIntroScreen")
end=main.index("@Composable",start+30)
intro=main[start:]
assert "private fun FloatingSoapBubble(index: Int)" in main
assert "repeat(9) { FloatingSoapBubble(it) }" in intro
assert "repeat(7) { FloatingSoapBubble(it) }" not in intro
assert "sizes = listOf(26, 32, 22, 36, 28, 24, 30, 25, 34)" in main
assert "Color(0x55FFFFFF)" in main
assert "Color.White.copy(alpha = 0.72f)" in main
assert "maxHeight * rise" in main and "18.dp * sway" in main
assert "clickable(enabled = !popped) { popped = true }" in main
assert "initialValue = -0.06f, targetValue = 1.06f" in main
assert "versionCode = 79" in build and 'versionName = "3.48.0-alpha"' in build
ET.parse(root/"app/src/main/AndroidManifest.xml")
# Ensure the visible bubble layer is composed after the central intro content.
assert intro.index('Text("Dotknij bąbelków piany') < intro.index("repeat(9) { FloatingSoapBubble(it) }")
print("ALFA 3.48 VALIDATION PASSED: 9 bubbles 22–36dp; translucent fill plus 0.72-alpha white outline; rise and sway animations; tap-to-pop; overlay composed above logo/START; version 79 / 3.48.0-alpha; Android XML integrity.")
