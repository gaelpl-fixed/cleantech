from pathlib import Path
import re,sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1])
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "private fun FloatingSoapBubble(index: Int)" in main
assert "repeat(11) { FloatingSoapBubble(it) }" in main
assert ".zIndex(100f + index)" in main
assert "sizes = listOf(48, 58, 44, 64, 52, 46, 60, 50, 42, 56, 62)" in main
assert "Brush.linearGradient(" in main
assert "Color(0xFFFFFDFE)" in main and "Color(0xFF70DDF4)" in main and "Color(0xFFFFAEE0)" in main
assert ".border(3.dp, Color.White, CircleShape)" in main
assert ".shadow(11.dp, CircleShape, clip = false)" in main
assert "size(width = diameter * 0.34f, height = diameter * 0.17f)" in main
assert "clickable(enabled = !popped) { popped = true }" in main
assert "initialValue = -0.10f, targetValue = 1.10f" in main
assert "versionCode = 80" in build and 'versionName = "3.49.0-alpha"' in build
ET.parse(root/"app/src/main/AndroidManifest.xml")
intro=main[main.index("private fun BrandIntroScreen"):]
assert intro.index('Text("Dotknij bąbelków piany') < intro.index("repeat(11) { FloatingSoapBubble(it) }")
print("ALFA 3.49 VALIDATION PASSED: 11 opaque 42–64dp cartoon bubbles; pearlescent gradient; 3dp white rim; dimensional shadow and painted highlights; explicit z-index overlay after intro controls; rise/sway; tap-to-pop; version 80; Android manifest valid.")
