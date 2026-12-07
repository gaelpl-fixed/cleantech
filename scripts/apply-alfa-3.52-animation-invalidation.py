from pathlib import Path
import sys
root=Path(sys.argv[1]); app=Path(sys.argv[2])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
src=main.read_text(encoding="utf-8")
needle='    val density = androidx.compose.ui.platform.LocalDensity.current\n    val xPositions = listOf('
replacement='    val density = androidx.compose.ui.platform.LocalDensity.current\n    // Read the animated state during composition, not only inside the draw lambda.\n    // This guarantees a fresh Canvas lambda for every animation frame.\n    val framePhase = phase\n    val xPositions = listOf('
if src.count(needle)!=1: raise SystemExit("ALFA 3.52: Canvas density/xPositions anchor missing")
src=src.replace(needle,replacement,1)
if src.count('(phase + index.toFloat() / xPositions.size)')!=1: raise SystemExit("ALFA 3.52: phase calculation missing/ambiguous")
src=src.replace('(phase + index.toFloat() / xPositions.size)','(framePhase + index.toFloat() / xPositions.size)',1)
main.write_text(src,encoding="utf-8")
build=app/"app/build.gradle.kts"
cfg=build.read_text(encoding="utf-8")
if cfg.count("versionCode = 82")!=1 or cfg.count('versionName = "3.51.0-alpha"')!=1: raise SystemExit("ALFA 3.52: version metadata not found")
cfg=cfg.replace("versionCode = 82","versionCode = 83",1).replace('versionName = "3.51.0-alpha"','versionName = "3.52.0-alpha"',1)
build.write_text(cfg,encoding="utf-8")
print("ALFA 3.52 applied: animated phase is observed during composition and supplied as an immutable frame value to Canvas; version 83.")
