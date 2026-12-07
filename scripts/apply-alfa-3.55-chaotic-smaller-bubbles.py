from pathlib import Path
import re,sys,xml.etree.ElementTree as ET

root=Path(sys.argv[1]); app=Path(sys.argv[2])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
src=main.read_text(encoding="utf-8")
old_call="FloatingSoapBubbleOverlay(startButtonWidth * 0.75f)"
if src.count(old_call)!=1:
    raise SystemExit("ALFA 3.55: expected exactly one 75%-diameter bubble call")
src=src.replace(old_call,"FloatingSoapBubbleOverlay(startButtonWidth * 0.375f)",1)

old_positions="val xPositions = listOf(0.04f, 0.22f, 0.40f, 0.58f, 0.76f, 0.94f, 0.13f, 0.31f, 0.49f, 0.67f, 0.85f)"
new_positions="""val xPositions = listOf(0.08f, 0.73f, 0.31f, 0.91f, 0.48f, 0.16f, 0.62f, 0.04f, 0.84f, 0.39f, 0.69f)
    val speedFactors = listOf(0.78f, 1.16f, 0.91f, 1.28f, 0.84f, 1.09f, 0.72f, 1.21f, 0.96f, 1.34f, 0.87f)
    val phaseOffsets = listOf(0.03f, 0.57f, 0.22f, 0.81f, 0.41f, 0.94f, 0.13f, 0.68f, 0.34f, 0.76f, 0.49f)
    val swayFactors = listOf(0.7f, 1.3f, 0.9f, 1.5f, 0.6f, 1.2f, 0.8f, 1.4f, 1.0f, 1.6f, 0.75f)"""
if src.count(old_positions)!=1:
    raise SystemExit("ALFA 3.55: expected x-position sequence not found")
src=src.replace(old_positions,new_positions,1)
old_motion="""val progress = (framePhase + index.toFloat() / xPositions.size) % 1f
            val sway = kotlin.math.sin(progress * 2.0 * Math.PI + index.toDouble()).toFloat()
            val x = travelWidth * xPositions[index] + 14.dp * sway
            val y = maxHeight * (1.12f - progress * 1.24f) - bubbleDiameter / 2f"""
new_motion="""val progress = (framePhase * speedFactors[index] + phaseOffsets[index]) % 1f
            val sway = kotlin.math.sin(progress * (1.35 + index * 0.19) * 2.0 * Math.PI + index * 1.73).toFloat()
            val x = (travelWidth * xPositions[index] + (8 + index % 5 * 5).dp * sway * swayFactors[index])
                .coerceIn(0.dp, travelWidth)
            val y = maxHeight * (1.08f - progress * (1.16f + (index % 3) * 0.08f)) - bubbleDiameter / 2f"""
if src.count(old_motion)!=1:
    raise SystemExit("ALFA 3.55: expected frame-clock motion block not found")
src=src.replace(old_motion,new_motion,1)
main.write_text(src,encoding="utf-8")

build=app/"app/build.gradle.kts"
cfg=build.read_text(encoding="utf-8")
cfg,n1=re.subn(r"versionCode\\s*=\\s*85","versionCode = 86",cfg,count=1)
cfg,n2=re.subn(r'versionName\\s*=\\s*"3\\.54\\.0-alpha"','versionName = "3.55.0-alpha"',cfg,count=1)
if n1!=1 or n2!=1:
    raise SystemExit("ALFA 3.55: expected 3.54 version metadata not found")
build.write_text(cfg,encoding="utf-8")
ET.parse(app/"app/src/main/AndroidManifest.xml")
print("ALFA 3.55 applied: bubbles at 50% previous diameter; irregular horizontal placement, independent speed/phase/sway per bubble; translucent fill, gloss, rim, shadow, tap-to-pop and frame-clock motion preserved.")
