from pathlib import Path
import re,sys
app=Path(sys.argv[1])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
s=main.read_text(encoding="utf-8")
old='''    while (bounds.outWidth / sample > 1200 || bounds.outHeight / sample > 1200) sample *= 2'''
new='''    // Bound decoded pixel count before OCR/ML Kit to avoid camera-photo OOMs.
    while (bounds.outWidth / sample > 960 || bounds.outHeight / sample > 960) sample *= 2'''
if old not in s: raise SystemExit("ALFA 3.93: preview sampling anchor missing")
s=s.replace(old,new,1)
old='''            val ocrImage = InputImage.fromBitmap(ocrBitmap, 0)
            val fullImage = InputImage.fromFilePath(context, uri)
            val recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)'''
new='''            val ocrImage = InputImage.fromBitmap(ocrBitmap, 0)
            // Share the bounded preview bitmap with barcode and image-label tasks.
            val fullImage = InputImage.fromBitmap(sourceBitmap, 0)
            val pendingRecognitionTasks = java.util.concurrent.atomic.AtomicInteger(3)
            fun finishRecognitionTask() {
                if (pendingRecognitionTasks.decrementAndGet() == 0) {
                    listOf(ocrBitmap, croppedBitmap, sourceBitmap)
                        .distinctBy { System.identityHashCode(it) }
                        .forEach { bitmap -> if (!bitmap.isRecycled) bitmap.recycle() }
                }
            }
            val recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)'''
new='''            val ocrImage = InputImage.fromBitmap(ocrBitmap, 0)
            // Reuse the already downsampled bitmap for all ML Kit passes. Decoding the
            // original full-resolution URI a second time caused large transient allocations.
            val fullImage = InputImage.fromBitmap(sourceBitmap, 0)
            val pendingRecognitionTasks = java.util.concurrent.atomic.AtomicInteger(3)
            fun finishRecognitionTask() {
                if (pendingRecognitionTasks.decrementAndGet() == 0) {
                    val bitmaps = listOf(ocrBitmap, croppedBitmap, sourceBitmap).distinctBy { System.identityHashCode(it) }
                    bitmaps.forEach { bitmap -> if (!bitmap.isRecycled) bitmap.recycle() }
                }
            }
            val recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)'''
if old not in s: raise SystemExit("ALFA 3.93: ML image anchor missing")
s=s.replace(old,new,1)
old='''.addOnCompleteListener { recognizer.close(); if (ocrBitmap !== croppedBitmap) ocrBitmap.recycle(); if (!croppedBitmap.isRecycled) croppedBitmap.recycle(); if (!sourceBitmap.isRecycled) sourceBitmap.recycle(); ocrDone = true; processing = labelsDone.not() }'''
new='''.addOnCompleteListener { recognizer.close(); finishRecognitionTask(); ocrDone = true; processing = labelsDone.not() }'''
if old not in s: raise SystemExit("ALFA 3.93: OCR cleanup anchor missing")
s=s.replace(old,new,1)
old='''.addOnCompleteListener { barcodeScanner.close() }'''
new='''.addOnCompleteListener { barcodeScanner.close(); finishRecognitionTask() }'''
if old not in s: raise SystemExit("ALFA 3.93: barcode cleanup anchor missing")
s=s.replace(old,new,1)
old='''.addOnCompleteListener { labeler.close(); labelsDone = true; processing = ocrDone.not() }'''
new='''.addOnCompleteListener { labeler.close(); finishRecognitionTask(); labelsDone = true; processing = ocrDone.not() }'''
if old not in s: raise SystemExit("ALFA 3.93: label cleanup anchor missing")
s=s.replace(old,new,1)
old='''        } catch (error: Exception) {
            processing = false
            ocrDone = true
            labelsDone = true
            ocrStatus = "Nie można otworzyć zdjęcia: ${error.localizedMessage ?: "nieznany błąd"}"
        }'''
new='''        } catch (error: Exception) {
            processing = false
            ocrDone = true
            labelsDone = true
            ocrStatus = "Nie można bezpiecznie przetworzyć zdjęcia: ${error.localizedMessage ?: "nieznany błąd"}"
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
print("ALFA 3.93 applied: decode cap 960px; OCR/barcode/label use one bounded bitmap; shared atomic lifetime releases image buffers only after all three ML Kit tasks complete; safe exception cleanup; version 125.")
