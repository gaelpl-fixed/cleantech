from pathlib import Path
import sys,xml.etree.ElementTree as ET
app=Path(sys.argv[1])
main=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
start=main.index("private fun FloatingSoapBubble(index: Int)")
end=main.find("\n@Composable",start+1)
segment=main[start:end if end>=0 else len(main)]
for color in ["0xFFFFFDFE","0xFFB8F5FF","0xFF70DDF4","0xFFB8A7FF","0xFFFFAEE0"]:
    assert f"Color({color}).copy(alpha = 0.5f)" in segment, color
assert ".border(3.dp, Color.White, CircleShape)" in segment
assert ".shadow(11.dp, CircleShape, clip = false)" in segment
assert "initialValue = -0.10f, targetValue = 1.10f" in segment
ET.parse(app/"app/src/main/AndroidManifest.xml")
print("ALFA 3.50 VALIDATION PASSED: all five bubble fill stops use 50% alpha; white rim, dimensional shadow and continuous rise animation retained; manifest valid.")
