from pathlib import Path
import xml.etree.ElementTree as ET,sys
root=Path(sys.argv[1])
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "private fun FloatingSoapBubble(index: Int, bubbleDiameter: androidx.compose.ui.unit.Dp)" in main
assert "val startButtonWidth = 176.dp" in main
assert "repeat(11) { FloatingSoapBubble(it, startButtonWidth * 0.75f) }" in main
assert ".width(startButtonWidth)" in main
assert "initialValue = 1.10f, targetValue = -0.10f" in main
assert "infiniteRepeatable(" in main
assert ".zIndex(100f + index)" in main
assert ".size(diameter)" in main
assert ".shadow(11.dp, CircleShape, clip = false)" in main
assert ".border(3.dp, Color.White, CircleShape)" in main
assert "clickable(enabled = !popped) { popped = true }" in main
intro=main[main.index("private fun BrandIntroScreen"):main.index("@Composable",main.index("private fun BrandIntroScreen")+30)]
assert intro.index('Text("Dotknij bąbelków piany') < intro.index("repeat(11) { FloatingSoapBubble")
assert "versionCode = 81" in build and 'versionName = "3.50.0-alpha"' in build
ET.parse(root/"app/src/main/AndroidManifest.xml")
print("ALFA 3.50 VALIDATION PASSED: 11 bubbles at 75% of START width; same measured width drives button and bubble diameter; infinite upward animation; overlay above intro content; valid manifest; version 81.")
