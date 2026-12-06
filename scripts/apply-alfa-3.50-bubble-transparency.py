from pathlib import Path
import re,sys

app=Path(sys.argv[2])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
src=main.read_text(encoding="utf-8")
start=src.index("private fun FloatingSoapBubble(index: Int)")
end=src.find("\n@Composable", start+1)
if end < 0: end=len(src)
segment=src[start:end]
colors=["0xFFFFFDFE","0xFFB8F5FF","0xFF70DDF4","0xFFB8A7FF","0xFFFFAEE0"]
for color in colors:
    old=f"Color({color})"
    new=f"Color({color}).copy(alpha = 0.5f)"
    if old not in segment:
        raise SystemExit(f"ALFA 3.50: missing bubble fill color {color}")
    segment=segment.replace(old,new)
src=src[:start]+segment+src[end:]
main.write_text(src,encoding="utf-8")
print("ALFA 3.50: bubble fill colors set to 50% alpha; rim, highlights, shadow and motion unchanged.")
