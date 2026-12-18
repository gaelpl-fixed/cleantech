#!/usr/bin/env python3
from pathlib import Path
import re,sys
app=Path(sys.argv[1])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
s=main.read_text(encoding="utf-8")

old='''} catch (_: Exception) { null }


private data class PhotoQuality'''
new='''} catch (_: OutOfMemoryError) { null } catch (_: Exception) { null }


private data class PhotoQuality'''
if old not in s: raise SystemExit("ALFA 3.95: preview OOM catch anchor missing")
s=s.replace(old,new,1)

old='''                ocrStatus = "Zaznaczenie narożników jest nieprawidłowe lub zbyt małe. Popraw punkty i spróbuj ponownie."
                return'''
new='''                ocrStatus = "Zaznaczenie narożników jest nieprawidłowe lub zbyt małe. Popraw punkty i spróbuj ponownie."
                if (!sourceBitmap.isRecycled) sourceBitmap.recycle()
                return'''
if old not in s: raise SystemExit("ALFA 3.95: perspective early-return cleanup anchor missing")
s=s.replace(old,new,1)

old='''        try {
            val ocrBitmap = enhanceForOcr(croppedBitmap)
            ocrBitmapForFailure = ocrBitmap'''
new='''        var ocrTaskStarted = false
        var barcodeTaskStarted = false
        var labelTaskStarted = false
        var ocrBitmapForFailure: Bitmap? = null
        var cleanupUnstartedRecognitionTasks: (() -> Unit)? = null
        fun handleRecognitionSetupFailure(message: String) {
            val cleanup = cleanupUnstartedRecognitionTasks
            if (cleanup != null) cleanup()
            else listOfNotNull(ocrBitmapForFailure, croppedBitmap, sourceBitmap)
                .distinctBy { System.identityHashCode(it) }
                .forEach { bitmap -> if (!bitmap.isRecycled) bitmap.recycle() }
            if (!ocrTaskStarted) ocrDone = true
            if (!labelTaskStarted) labelsDone = true
            if (!barcodeTaskStarted) barcodeStatus = "Skanowanie kodu pominięto z powodu błędu uruchomienia analizy."
            if (!labelTaskStarted) labelStatus = "Analiza wyglądu nie została uruchomiona."
            processing = !ocrDone || !labelsDone
            ocrStatus = message
        }
        try {
            val ocrBitmap = enhanceForOcr(croppedBitmap)'''
if old not in s: raise SystemExit("ALFA 3.95: recognition lifecycle insertion anchor missing")
s=s.replace(old,new,1)

old='''            val visualTasksRemaining = java.util.concurrent.atomic.AtomicInteger(3)
            val recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)'''
new='''            val visualTasksRemaining = java.util.concurrent.atomic.AtomicInteger(3)
            fun finishRecognitionTask() {
                if (visualTasksRemaining.decrementAndGet() == 0) {
                    listOf(ocrBitmap, croppedBitmap, sourceBitmap)
                        .distinctBy { System.identityHashCode(it) }
                        .forEach { bitmap -> if (!bitmap.isRecycled) bitmap.recycle() }
                }
            }
            cleanupUnstartedRecognitionTasks = {
                if (!ocrTaskStarted) finishRecognitionTask()
                if (!barcodeTaskStarted) finishRecognitionTask()
                if (!labelTaskStarted) finishRecognitionTask()
            }
            val recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)'''
if old not in s: raise SystemExit("ALFA 3.95: shared completion helper anchor missing")
s=s.replace(old,new,1)

old='''.addOnCompleteListener { recognizer.close(); if (visualTasksRemaining.decrementAndGet() == 0) { listOf(ocrBitmap, croppedBitmap, sourceBitmap).distinctBy { System.identityHashCode(it) }.forEach { bitmap -> if (!bitmap.isRecycled) bitmap.recycle() } }; ocrDone = true; processing = labelsDone.not() }

            // Barcode recognition'''
new='''.addOnCompleteListener { recognizer.close(); finishRecognitionTask(); ocrDone = true; processing = labelsDone.not() }
            ocrTaskStarted = true

            // Barcode recognition'''
if old not in s: raise SystemExit("ALFA 3.95: OCR completion anchor missing")
s=s.replace(old,new,1)

old='''.addOnCompleteListener { barcodeScanner.close(); if (visualTasksRemaining.decrementAndGet() == 0) { listOf(ocrBitmap, croppedBitmap, sourceBitmap).distinctBy { System.identityHashCode(it) }.forEach { bitmap -> if (!bitmap.isRecycled) bitmap.recycle() } } }

            val labeler'''
new='''.addOnCompleteListener { barcodeScanner.close(); finishRecognitionTask() }
            barcodeTaskStarted = true

            val labeler'''
if old not in s: raise SystemExit("ALFA 3.95: barcode completion anchor missing")
s=s.replace(old,new,1)

old='''.addOnCompleteListener { labeler.close(); labelsDone = true; processing = ocrDone.not(); if (visualTasksRemaining.decrementAndGet() == 0) { listOf(ocrBitmap, croppedBitmap, sourceBitmap).distinctBy { System.identityHashCode(it) }.forEach { bitmap -> if (!bitmap.isRecycled) bitmap.recycle() } } }
        } catch (error: Exception) {
            processing = false
            ocrDone = true
            labelsDone = true
            ocrStatus = "Nie można otworzyć zdjęcia: \${error.localizedMessage ?: "nieznany błąd"}"
        }'''
new='''.addOnCompleteListener { labeler.close(); labelsDone = true; processing = ocrDone.not(); finishRecognitionTask() }
            labelTaskStarted = true
        } catch (error: OutOfMemoryError) {
            handleRecognitionSetupFailure("Zdjęcie wymaga zbyt dużo pamięci. Zmniejsz kadr lub wybierz mniejsze zdjęcie i spróbuj ponownie.")
        } catch (error: Exception) {
            handleRecognitionSetupFailure("Nie można bezpiecznie uruchomić analizy zdjęcia: \${error.localizedMessage ?: "nieznany błąd"}")
        }'''
if old not in s: raise SystemExit("ALFA 3.95: recognition catch and label completion anchor missing")
s=s.replace(old,new,1)

main.write_text(s,encoding="utf-8")
build=app/"app/build.gradle.kts"
b=build.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*126","versionCode = 127",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"3.94.0-alpha"','versionName = "3.95.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit(f"ALFA 3.95: version anchors mismatch {n1}/{n2}")
build.write_text(b,encoding="utf-8")
print("ALFA 3.95 applied: catch bitmap OOM during decode; release bitmap on invalid perspective crop; defer cleanup only for started ML tasks; release unstarted task slots on synchronous setup failure; version 127.")
