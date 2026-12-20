#!/usr/bin/env python3
from pathlib import Path
import sys
app=Path(sys.argv[1])
s=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "ML Kit no longer opens the original full-resolution URI":"InputImage.fromFilePath(context, uri)" not in s,
 "shared ML input uses the downscaled preview":"val fullImage = InputImage.fromBitmap(sourceBitmap, 0)" in s,
 "OCR crop cleanup preserves shared source bitmap":"if (croppedBitmap !== sourceBitmap) releaseBitmaps(ocrBitmap, croppedBitmap) else releaseBitmaps(ocrBitmap)" in s,
 "source bitmap is released after final ML stage":"releaseBitmaps(sourceBitmap)" in s,
 "recognition stages remain sequential":"recognizer.close()\\n                    if (croppedBitmap !== sourceBitmap)" in s and "barcodeScanner.close()\\n                            startImageLabeling()" in s,
 "versionCode 131":"versionCode = 131" in b,
 "versionName 3.99.0-alpha":'versionName = "3.99.0-alpha"' in b
}
for name,ok in checks.items(): print(("PASS" if ok else "FAIL")+": "+name)
if not all(checks.values()): raise SystemExit("ALFA 3.99 validation failed")
