#!/usr/bin/env python3
from pathlib import Path
import re,sys
app=Path(sys.argv[1])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
s=main.read_text(encoding="utf-8")
start='''            val visualTasksRemaining = java.util.concurrent.atomic.AtomicInteger(3)
            fun finishRecognitionTask() {'''
end='''        } catch (error: Exception) {
            handleRecognitionSetupFailure("Nie można bezpiecznie uruchomić analizy zdjęcia: \${error.localizedMessage ?: "nieznany błąd"}")
        }'''
i=s.find(start); j=s.find(end,i)
if i<0 or j<0: raise SystemExit("ALFA 3.97: recognition pipeline anchors missing")
j+=len(end)
replacement=r'''            fun releaseBitmaps(vararg bitmaps: Bitmap?) {
                bitmaps.filterNotNull().distinctBy { System.identityHashCode(it) }
                    .forEach { bitmap -> if (!bitmap.isRecycled) bitmap.recycle() }
            }
            fun finishRecognition() {
                releaseBitmaps(sourceBitmap)
                labelsDone = true
                processing = false
            }
            fun startImageLabeling() {
                try {
                    val labeler = ImageLabeling.getClient(ImageLabelerOptions.DEFAULT_OPTIONS)
                    labeler.process(fullImage)
                        .addOnSuccessListener { result ->
                            labels = result.sortedByDescending { it.confidence }.take(8).map { "\${it.text} (\${(it.confidence * 100).toInt()}%)" }
                            visualGroups = inferProductGroupsFromLabels(result.map { it.text })
                            labelStatus = if (labels.isEmpty()) "Nie uzyskano etykiet wizualnych. Możesz porównać zdjęcie z katalogiem poniżej." else "Etykiety obrazu są wskazówkami, a nie potwierdzeniem modelu."
                        }
                        .addOnFailureListener { error ->
                            labelStatus = "Analiza wyglądu niedostępna: \${error.localizedMessage ?: "błąd analizy"}. Użyj OCR lub wyszukiwarki katalogu."
                        }
                        .addOnCompleteListener {
                            labeler.close()
                            finishRecognition()
                        }
                } catch (error: OutOfMemoryError) {
                    labelStatus = "Brak pamięci na analizę wyglądu. Wyniki OCR i kodów zostały zachowane."
                    finishRecognition()
                } catch (error: Exception) {
                    labelStatus = "Nie można uruchomić analizy wyglądu: \${error.localizedMessage ?: "błąd analizy"}"
                    finishRecognition()
                }
            }
            fun startBarcodeScanning() {
                try {
                    val barcodeScanner = BarcodeScanning.getClient()
                    barcodeScanner.process(fullImage)
                        .addOnSuccessListener { result ->
                            barcodeResults = result.mapNotNull { barcode ->
                                val value = barcode.rawValue?.trim().orEmpty()
                                if (value.isBlank()) null else (barcodeFormatLabel(barcode.format) to value)
                            }.distinct()
                            barcodeStatus = if (barcodeResults.isEmpty())
                                "Nie wykryto kodu QR ani kreskowego. Możesz kontynuować przez OCR lub wyszukiwarkę."
                            else "Wykryto \${barcodeResults.size} kod(y). Odczyt jest wskazówką — sprawdź numer na oryginalnej etykiecie."
                        }
                        .addOnFailureListener { error ->
                            barcodeStatus = "Skanowanie kodu nie powiodło się: \${error.localizedMessage ?: "błąd odczytu"}"
                        }
                        .addOnCompleteListener {
                            barcodeScanner.close()
                            startImageLabeling()
                        }
                } catch (error: OutOfMemoryError) {
                    barcodeStatus = "Pominięto skanowanie kodu z powodu braku pamięci."
                    startImageLabeling()
                } catch (error: Exception) {
                    barcodeStatus = "Skanowanie kodu niedostępne: \${error.localizedMessage ?: "błąd uruchomienia"}"
                    startImageLabeling()
                }
            }

            // Run one ML Kit task at a time; free OCR-only bitmaps before the
            // barcode and visual stages to reduce peak native bitmap/model memory.
            val recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)
            recognizer.process(ocrImage)
                .addOnSuccessListener { result ->
                    ocrText = result.text
                    ocrMatches = findOcrMachineMatches(result.text, machineCatalog)
                    val plateFields = extractOcrPlateFields(result.text, machineCatalog)
                    ocrManufacturer = plateFields.manufacturer
                    ocrModel = plateFields.model
                    ocrSerialNumber = plateFields.serialNumber
                    ocrElectricalRating = plateFields.electricalRating
                    val textRects = result.textBlocks.mapNotNull { it.boundingBox }
                    if (textRects.isNotEmpty()) {
                        val minX = textRects.minOf { it.left }.coerceIn(0, ocrBitmap.width - 1)
                        val minY = textRects.minOf { it.top }.coerceIn(0, ocrBitmap.height - 1)
                        val maxX = textRects.maxOf { it.right }.coerceIn(minX + 1, ocrBitmap.width)
                        val maxY = textRects.maxOf { it.bottom }.coerceIn(minY + 1, ocrBitmap.height)
                        val padX = ((maxX - minX) * 0.08f).toInt()
                        val padY = ((maxY - minY) * 0.18f).toInt()
                        val x1 = (minX - padX).coerceAtLeast(0)
                        val y1 = (minY - padY).coerceAtLeast(0)
                        val x2 = (maxX + padX).coerceAtMost(ocrBitmap.width)
                        val y2 = (maxY + padY).coerceAtMost(ocrBitmap.height)
                        val localLeft = x1.toFloat() / ocrBitmap.width
                        val localTop = y1.toFloat() / ocrBitmap.height
                        val localWidth = (x2 - x1).toFloat() / ocrBitmap.width
                        val localHeight = (y2 - y1).toFloat() / ocrBitmap.height
                        val candidate = CropSuggestion(
                            (analysisCropLeft + localLeft * analysisCropWidth).coerceIn(0f, 0.8f),
                            (analysisCropTop + localTop * analysisCropHeight).coerceIn(0f, 0.8f),
                            (localWidth * analysisCropWidth).coerceIn(0.2f, 1f),
                            (localHeight * analysisCropHeight).coerceIn(0.2f, 1f)
                        )
                        if (!perspectiveEnabled && candidate.left + candidate.width <= 1f && candidate.top + candidate.height <= 1f &&
                            candidate.width < 0.96f && candidate.height < 0.96f) {
                            suggestedCrop = candidate
                            suggestedPlateCorners = listOf(
                                Offset(candidate.left, candidate.top),
                                Offset(candidate.left + candidate.width, candidate.top),
                                Offset(candidate.left + candidate.width, candidate.top + candidate.height),
                                Offset(candidate.left, candidate.top + candidate.height)
                            )
                        }
                    }
                    ocrStatus = if (result.text.isBlank()) "Nie wykryto czytelnego tekstu. Spróbuj zrobić ostrzejsze zdjęcie tabliczki." else "Odczytano tekst. Dopasowanie modeli: \${ocrMatches.size}."
                }
                .addOnFailureListener { error ->
                    ocrStatus = "Nie udało się odczytać tabliczki: \${error.localizedMessage ?: "błąd OCR"}"
                }
                .addOnCompleteListener {
                    recognizer.close()
                    releaseBitmaps(ocrBitmap, croppedBitmap)
                    ocrDone = true
                    startBarcodeScanning()
                }
        } catch (error: OutOfMemoryError) {
            handleRecognitionSetupFailure("Zdjęcie wymaga zbyt dużo pamięci. Zmniejsz kadr lub wybierz mniejsze zdjęcie i spróbuj ponownie.")
        } catch (error: Exception) {
            handleRecognitionSetupFailure("Nie można bezpiecznie uruchomić analizy zdjęcia: \${error.localizedMessage ?: "nieznany błąd"}")
        }'''
replacement=replacement.replace(r"\${", "${")
s=s[:i]+replacement+s[j:]
old='''        var ocrTaskStarted = false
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
        }'''
new='''        var ocrBitmapForFailure: Bitmap? = null
        fun handleRecognitionSetupFailure(message: String) {
            listOf(ocrBitmapForFailure, croppedBitmap, sourceBitmap)
                .filterNotNull().distinctBy { System.identityHashCode(it) }
                .forEach { bitmap -> if (!bitmap.isRecycled) bitmap.recycle() }
            ocrDone = true
            labelsDone = true
            processing = false
            barcodeStatus = "Skanowanie kodu pominięto z powodu błędu uruchomienia analizy."
            labelStatus = "Analiza wyglądu nie została uruchomiona."
            ocrStatus = message
        }'''
if old not in s: raise SystemExit("ALFA 3.97: old task flags/setup failure block missing")
s=s.replace(old,new,1)
if "AtomicInteger(3)" in s or "ocrTaskStarted = true" in s:
    raise SystemExit("ALFA 3.97: concurrent task lifecycle remnants remain")
main.write_text(s,encoding="utf-8")
build=app/"app/build.gradle.kts"
b=build.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*128","versionCode = 129",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"3.96.0-alpha"','versionName = "3.97.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit(f"ALFA 3.97: version anchors mismatch {n1}/{n2}")
build.write_text(b,encoding="utf-8")
print("ALFA 3.97 applied: OCR, barcode and visual labeling run sequentially; OCR/crop bitmaps released before barcode and labeling; source bitmap released after final task; version 129.")
