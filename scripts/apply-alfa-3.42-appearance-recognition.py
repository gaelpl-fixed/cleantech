from pathlib import Path
import re,sys
root=Path(sys.argv[1]); app=Path(sys.argv[2])
src=root/"baseline/3.31/app/src/main/java/pl/cleantech/app/MainActivity.kt"
dst=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
text=dst.read_text(encoding="utf-8")
old="        val combined = if (weight <= 0f) 0 else (weighted / weight.toDouble()).toInt()\n        val hasStrongEvidence = exactOcrModel || (visualScore != null && visualScore >= 55) ||\n            (structureColorScore != null && structureColorScore >= 72 && familyScore != null) ||\n            (labelScore != null && labelScore >= 30 && familyScore != null)\n        if (hasStrongEvidence && combined >= 40) ReferenceMatch(machine, labelScore, visualScore, combined) else null"
new="        val combined = if (weight <= 0f) 0 else (weighted / weight.toDouble()).toInt()\n        // Appearance-only path: do not require OCR, manufacturer text or product-family labels.\n        // This path is available only when the model has a manually confirmed local reference photo.\n        val visualOnlyScore = when {\n            visualScore != null && structureColorScore != null ->\n                (visualScore * 0.55f + structureColorScore * 0.45f).toInt()\n            visualScore != null -> visualScore\n            structureColorScore != null -> structureColorScore\n            else -> null\n        }\n        val visualOnlyStrong = visualOnlyScore != null && visualOnlyScore >= 76 &&\n            (visualScore == null || visualScore >= 58) &&\n            (structureColorScore == null || structureColorScore >= 68)\n        val hasStrongEvidence = exactOcrModel || visualOnlyStrong ||\n            (labelScore != null && labelScore >= 30 && familyScore != null)\n        val finalScore = if (visualOnlyStrong) maxOf(combined, visualOnlyScore ?: 0) else combined\n        if (hasStrongEvidence && finalScore >= 55) ReferenceMatch(machine, labelScore, visualScore, finalScore) else null"
if old not in text: raise SystemExit("ALFA 3.42: recognition scoring block not found; refusing unsafe patch")
text=text.replace(old,new,1)
dst.write_text(text,encoding="utf-8")
build=app/"app/build.gradle.kts"
cfg=build.read_text(encoding="utf-8")
cfg,a=re.subn(r"versionCode\\s*=\\s*\\d+","versionCode = 73",cfg,count=1)
cfg,b=re.subn(r'versionName\\s*=\\s*"[^"]+"','versionName = "3.42.0-alpha"',cfg,count=1)
if a!=1 or b!=1: raise SystemExit("ALFA 3.42: failed to update app version")
build.write_text(cfg,encoding="utf-8")
print("ALFA 3.42 applied: appearance-only candidate scoring enabled from locally confirmed model references; OCR/family evidence no longer required for strong visual candidates; conservative confidence gates retained.")
