#!/usr/bin/env python3
from pathlib import Path
import sys
app=Path(sys.argv[1])
s=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
a=s.index("    fun analyze(uri: Uri) {")
z=s.index("    val cameraLauncher",a)
f=s[a:z]
checks={
 "gallery analysis runs in lifecycle-bound Compose coroutine":"scope.launch {" in f,
 "gallery bitmap decoding leaves UI thread":"withContext(Dispatchers.IO) { loadIdentificationPreview(context, uri) }" in f,
 "crop, perspective, quality and feature extraction run on Default":"withContext(Dispatchers.Default)" in f and "assessPhotoQuality(sourceBitmap)" in f and "computeVisualFeatureTokens(croppedBitmap)" in f,
 "OCR enhancement runs off UI thread":"val ocrBitmap = enhanceForOcr(croppedBitmap)" in f and f.index("val prepared = try") < f.index("enhanceForOcr(croppedBitmap)"),
 "bounded bitmap remains shared by ML Kit":"InputImage.fromBitmap(sourceBitmap, 0)" in f and "InputImage.fromFilePath(context, uri)" not in f,
 "ML Kit tasks remain sequential":"recognizer.close()" in f and "startBarcodeScanning()" in f and "barcodeScanner.close()" in f and "startImageLabeling()" in f,
 "OOM during preparation resets processing and reports actionable error":"catch (error: OutOfMemoryError)" in f and "processing = false" in f and "Wybierz mniejszy plik" in f,
 "image preparation failure resets processing":"Nie można przygotować zdjęcia do analizy" in f and "return@launch" in f,
 "prepared bitmaps are tracked for cleanup":"PreparedIdentificationImage" in s and "ocrBitmapForFailure: Bitmap? = prepared.ocr" in f,
 "versionCode 134":"versionCode = 134" in b,
 "versionName 4.02.0-alpha":'versionName = "4.02.0-alpha"' in b
}
for name,ok in checks.items(): print(("PASS" if ok else "FAIL")+": "+name)
if not all(checks.values()): raise SystemExit("ALFA 4.02 validation failed")
print("ALFA 4.02 VALIDATION PASSED.")
