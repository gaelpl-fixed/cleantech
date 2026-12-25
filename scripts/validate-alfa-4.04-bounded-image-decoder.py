#!/usr/bin/env python3
from pathlib import Path
import sys
app = Path(sys.argv[1])
source = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
gradle = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
start = source.index("private fun loadIdentificationPreview(")
end = source.index("\nprivate data class PhotoQuality", start)
decoder = source[start:end]
checks = {
    "rejects invalid dimensions": "bounds.outWidth <= 0 || bounds.outHeight <= 0" in decoder,
    "uses bounded power-of-two sampling": "while (longestSide / sample > 960)" in decoder and "sample *= 2" in decoder,
    "guards sample growth": "if (sample >= (1 shl 29)) return null" in decoder,
    "closes separate bounds and decode streams": "boundsStream.use" in decoder and "imageStream.use" in decoder,
    "preserves ARGB_8888 for OCR": "inPreferredConfig = Bitmap.Config.ARGB_8888" in decoder,
    "handles allocation pressure": "catch (_: OutOfMemoryError)" in decoder,
    "handles provider/decode errors": "catch (_: Exception)" in decoder,
    "versionCode 136": "versionCode = 136" in gradle,
    "versionName 4.04.0-alpha": 'versionName = "4.04.0-alpha"' in gradle,
}
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + name)
if not all(checks.values()): raise SystemExit("ALFA 4.04 validation failed")
print("ALFA 4.04 VALIDATION PASSED.")
