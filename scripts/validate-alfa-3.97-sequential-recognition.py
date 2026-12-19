#!/usr/bin/env python3
from pathlib import Path
import sys
app=Path(sys.argv[1])
s=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "concurrent three-task counter removed":"AtomicInteger(3)" not in s,
 "OCR completion starts barcode scanning":"recognizer.close()\n                    releaseBitmaps(ocrBitmap, croppedBitmap)\n                    ocrDone = true\n                    startBarcodeScanning()" in s,
 "barcode completion starts visual labeling":"barcodeScanner.close()\n                            startImageLabeling()" in s,
 "one ML Kit task at a time":"Run one ML Kit task at a time" in s,
 "OCR-only bitmaps released before later tasks":"releaseBitmaps(ocrBitmap, croppedBitmap)" in s,
 "source bitmap released after final task":"releaseBitmaps(sourceBitmap)" in s,
 "OOM handled in each stage":s.count("catch (error: OutOfMemoryError)") >= 3,
 "processing ends after visual stage":"labelsDone = true\n                processing = false" in s,
 "versionCode 129":"versionCode = 129" in b,
 "versionName 3.97.0-alpha":'versionName = "3.97.0-alpha"' in b
}
for k,v in checks.items(): print(("PASS" if v else "FAIL")+": "+k)
if not all(checks.values()): raise SystemExit("ALFA 3.97 validation failed")
