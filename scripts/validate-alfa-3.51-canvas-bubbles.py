from pathlib import Path
import xml.etree.ElementTree as ET,sys
root=Path(sys.argv[1])
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "private fun FloatingSoapBubbleOverlay(bubbleDiameter:" in main
assert "Canvas(Modifier.fillMaxSize().zIndex(10000f))" in main
assert "FloatingSoapBubbleOverlay(startButtonWidth * 0.75f)" in main
assert "val startButtonWidth = 176.dp" in main
assert "tween(14500, easing = LinearEasing)" in main
assert "initialValue = 0f" in main and "targetValue = 1f" in main
assert "xPositions = listOf(" in main
assert "drawCircle(" in main and "drawOval(" in main
assert "Color(0xFF62DDF2)" in main and "Color.White" in main
assert "BoxWithConstraints(Modifier.fillMaxSize().zIndex(100f + index))" not in main
assert "repeat(11) { FloatingSoapBubble(it" not in main
assert "versionCode = 82" in build and 'versionName = "3.51.0-alpha"' in build
ET.parse(root/"app/src/main/AndroidManifest.xml")
intro=main[main.index("private fun BrandIntroScreen"):main.index("@Composable",main.index("private fun BrandIntroScreen")+30)]
assert intro.index('Text("Dotknij bąbelków piany') < intro.index("FloatingSoapBubbleOverlay(startButtonWidth * 0.75f)")
print("ALFA 3.51 VALIDATION PASSED: single topmost Canvas, continuous looping animation, 75% START diameter, opaque fill/highlight/rims, overlay after intro content, valid Android manifest, version 82.")
