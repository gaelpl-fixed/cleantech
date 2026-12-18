from pathlib import Path
import re,sys
app=Path(sys.argv[1])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
s=main.read_text(encoding="utf-8")
old='''    while (bounds.outWidth / sample > 1200 || bounds.outHeight / sample > 1200) sample *= 2'''
new='''    // Bound decoded pixel count before OCR/ML Kit to reduce camera-photo OOM risk.
    while (bounds.outWidth / sample > 960 || bounds.outHeight / sample > 960) sample *= 2'''
if old not in s: raise SystemExit("ALFA 3.93: preview sampling anchor missing")
s=s.replace(old,new,1)
old='''            val visualBitmapForTasks = sourceBitmap.copy(Bitmap.Config.ARGB_8888, false)
            val fullImage = InputImage.fromBitmap(visualBitmapForTasks, 0)
            val visualTasksRemaining = java.util.concurrent.atomic.AtomicInteger(2)'''
new='''            // OCR, barcode and image-label tasks share one bounded bitmap. Do not copy or
            // decode the original full-resolution camera URI a second time.
            val fullImage = InputImage.fromBitmap(sourceBitmap, 0)
            val visualTasksRemaining = java.util.concurrent.atomic.AtomicInteger(3)'''
if old not in s: raise SystemExit("ALFA 3.93: bounded ML Kit bitmap source anchor missing")
s=s.replace(old,new,1)
old='''.addOnCompleteListener { recognizer.close(); if (ocrBitmap !== croppedBitmap) ocrBitmap.recycle(); if (!croppedBitmap.isRecycled) croppedBitmap.recycle(); if (!sourceBitmap.isRecycled) sourceBitmap.recycle(); ocrDone = true; processing = labelsDone.not() }'''
new='''.addOnCompleteListener { recognizer.close(); if (visualTasksRemaining.decrementAndGet() == 0) { listOf(ocrBitmap, croppedBitmap, sourceBitmap).distinctBy { System.identityHashCode(it) }.forEach { bitmap -> if (!bitmap.isRecycled) bitmap.recycle() } }; ocrDone = true; processing = labelsDone.not() }'''
if old not in s: raise SystemExit("ALFA 3.93: OCR cleanup anchor missing")
s=s.replace(old,new,1)
old='''.addOnCompleteListener { barcodeScanner.close(); if (visualTasksRemaining.decrementAndGet() == 0 && !visualBitmapForTasks.isRecycled) visualBitmapForTasks.recycle() }'''
new='''.addOnCompleteListener { barcodeScanner.close(); if (visualTasksRemaining.decrementAndGet() == 0) { listOf(ocrBitmap, croppedBitmap, sourceBitmap).distinctBy { System.identityHashCode(it) }.forEach { bitmap -> if (!bitmap.isRecycled) bitmap.recycle() } } }'''
if old not in s: raise SystemExit("ALFA 3.93: barcode cleanup anchor missing")
s=s.replace(old,new,1)
old='''.addOnCompleteListener { labeler.close(); labelsDone = true; processing = ocrDone.not(); if (visualTasksRemaining.decrementAndGet() == 0 && !visualBitmapForTasks.isRecycled) visualBitmapForTasks.recycle() }'''
new='''.addOnCompleteListener { labeler.close(); labelsDone = true; processing = ocrDone.not(); if (visualTasksRemaining.decrementAndGet() == 0) { listOf(ocrBitmap, croppedBitmap, sourceBitmap).distinctBy { System.identityHashCode(it) }.forEach { bitmap -> if (!bitmap.isRecycled) bitmap.recycle() } } }'''
if old not in s: raise SystemExit("ALFA 3.93: label cleanup anchor missing")
s=s.replace(old,new,1)
old='''        } catch (error: Exception) {
            processing = false
            ocrDone = true
            labelsDone = true
            ocrStatus = "Nie można otworzyć zdjęcia: \${error.localizedMessage ?: "nieznany błąd"}"
        }'''
new='''        } catch (error: Exception) {
            processing = false
            ocrDone = true
            labelsDone = true
            ocrStatus = "Nie można bezpiecznie przetworzyć zdjęcia: \${error.localizedMessage ?: "nieznany błąd"}"
        }'''
if old not in s: raise SystemExit("ALFA 3.93: exception cleanup anchor missing")
s=s.replace(old,new,1)
main.write_text(s,encoding="utf-8")
build=app/"app/build.gradle.kts"
b=build.read_text(encoding="utf-8")
b=b.replace("versionCode = 124","versionCode = 125",1)
b=b.replace('versionName = "3.92.0-alpha"','versionName = "3.93.0-alpha"',1)
if "versionCode = 125" not in b or 'versionName = "3.93.0-alpha"' not in b: raise SystemExit("ALFA 3.93: version anchors mismatch")
build.write_text(b,encoding="utf-8")
print("ALFA 3.93 applied: 960px decode cap; one bounded bitmap shared by OCR/barcode/label tasks; three-task atomic lifetime and deferred cleanup; version 125.")
