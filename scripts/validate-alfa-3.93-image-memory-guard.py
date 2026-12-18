from pathlib import Path
import sys
app=Path(sys.argv[1])
s=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "bounded 960px decode":"bounds.outWidth / sample > 960 || bounds.outHeight / sample > 960" in s,
 "no full-resolution URI decode in analyzer":"InputImage.fromFilePath(context, uri)" not in s,
 "single bounded bitmap for ML Kit":"InputImage.fromBitmap(sourceBitmap, 0)" in s and "visualBitmapForTasks" not in s,
 "three-task shared completion counter":"AtomicInteger(3)" in s and s.count("visualTasksRemaining.decrementAndGet()") >= 3,
 "OCR completion defers bitmap release":"recognizer.close(); if (visualTasksRemaining.decrementAndGet() == 0)" in s,
 "barcode completion defers bitmap release":"barcodeScanner.close(); if (visualTasksRemaining.decrementAndGet() == 0)" in s,
 "label completion defers bitmap release":"labeler.close(); labelsDone = true; processing = ocrDone.not(); if (visualTasksRemaining.decrementAndGet() == 0)" in s,
 "versionCode 125":"versionCode = 125" in b,
 "versionName 3.93.0-alpha":'versionName = "3.93.0-alpha"' in b
}
for k,v in checks.items(): print(("PASS" if v else "FAIL")+": "+k)
if not all(checks.values()): raise SystemExit("ALFA 3.93 validation failed")
