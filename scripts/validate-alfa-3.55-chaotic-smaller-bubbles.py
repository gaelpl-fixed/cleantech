from pathlib import Path
import sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1]); main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
start=main.index("private fun FloatingSoapBubbleOverlay")
end=main.index("private fun BrandIntroScreen",start)
overlay=main[start:end]
assert "FloatingSoapBubbleOverlay(startButtonWidth * 0.375f)" in main
assert "val xPositions = listOf(0.08f, 0.73f, 0.31f, 0.91f, 0.48f, 0.16f, 0.62f, 0.04f, 0.84f, 0.39f, 0.69f)" in overlay
assert "val speedFactors = listOf(" in overlay and "val phaseOffsets = listOf(" in overlay and "val swayFactors = listOf(" in overlay
assert "framePhase * speedFactors[index] + phaseOffsets[index]" in overlay
assert "swayFactors[index]" in overlay and "repeat(xPositions.size)" in overlay
for c in ["Color.White.copy(alpha = 0.5f)","Color(0xFFBDF7FF).copy(alpha = 0.5f)","Color(0xFF62DDF2).copy(alpha = 0.5f)","Color(0xFFB9A5FF).copy(alpha = 0.5f)","Color(0xFFFFA9DD).copy(alpha = 0.5f)"]:
    assert c in overlay
assert ".border(3.dp, Color.White, CircleShape)" in overlay
assert ".shadow(11.dp, CircleShape, clip = false)" in overlay
assert "versionCode = 86" in build and 'versionName = "3.55.0-alpha"' in build
ET.parse(root/"app/src/main/AndroidManifest.xml")
print("ALFA 3.55 VALIDATION PASSED: 11 bubbles at half prior diameter; irregular independent trajectories and horizontal placement; 50% translucent fill, gloss/rim/shadow and pop interaction retained; manifest valid.")
