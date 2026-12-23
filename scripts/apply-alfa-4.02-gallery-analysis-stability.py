#!/usr/bin/env python3
from pathlib import Path
import re,sys
app=Path(sys.argv[1])
main_path=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
gradle_path=app/"app/build.gradle.kts"
s=main_path.read_text(encoding="utf-8")
marker='''private data class PhotoQuality(
    val width: Int,
    val height: Int,
    val sharpness: Double,
    val brightness: Double,
    val advice: String
)'''
prepared='''private data class PreparedIdentificationImage(
    val source: Bitmap,
    val cropped: Bitmap,
    val ocr: Bitmap,
    val quality: PhotoQuality,
    val visualHash: String,
    val visualFeatures: String
)'''
if s.count(marker)!=1: raise SystemExit("ALFA 4.02: PhotoQuality declaration anchor mismatch")
if prepared not in s: s=s.replace(marker,marker+"\n\n"+prepared,1)
old_head='''        if (processing) { statusMessage = "Poprzednia analiza jeszcze trwa. Poczekaj na jej zakończenie."; return }
        photoUri = uri'''
new_head='''        if (processing) { statusMessage = "Poprzednia analiza jeszcze trwa. Poczekaj na jej zakończenie."; return }
        processing = true
        scope.launch {
        photoUri = uri'''
if s.count(old_head)!=1: raise SystemExit(f"ALFA 4.02: analyze entry anchor mismatch {s.count(old_head)}")
s=s.replace(old_head,new_head,1)
old_prep='''        val sourceBitmap = loadIdentificationPreview(context, uri)
            ?: run { ocrStatus = "Nie można odczytać obrazu."; return }
        val quality = assessPhotoQuality(sourceBitmap)
        qualityReport = "${quality.width}×${quality.height}px • ostrość (wskaźnik): ${"%.1f".format(java.util.Locale.US, quality.sharpness)} • jasność: ${"%.0f".format(java.util.Locale.US, quality.brightness)}/255 • ${quality.advice}"
        val analysisCropLeft = cropLeft
        val analysisCropTop = cropTop
        val analysisCropWidth = cropWidth
        val analysisCropHeight = cropHeight
        val rectangularCrop = cropAnalysisBitmap(sourceBitmap, analysisCropLeft, analysisCropTop, analysisCropWidth, analysisCropHeight)
        val croppedBitmap = if (perspectiveEnabled) {
            val rectified = rectifyQuadrilateral(sourceBitmap, plateCorners)
            if (rectangularCrop !== sourceBitmap) rectangularCrop.recycle()
            rectified ?: run {
                ocrStatus = "Zaznaczenie narożników jest nieprawidłowe lub zbyt małe. Popraw punkty i spróbuj ponownie."
                if (!sourceBitmap.isRecycled) sourceBitmap.recycle()
                return
            }
        } else rectangularCrop
        currentVisualHash = computeVisualHash(croppedBitmap)
        currentVisualFeatures = computeVisualFeatureTokens(croppedBitmap)'''
new_prep='''        val analysisCropLeft = cropLeft
        val analysisCropTop = cropTop
        val analysisCropWidth = cropWidth
        val analysisCropHeight = cropHeight
        val usePerspective = perspectiveEnabled
        val corners = plateCorners
        val sourceBitmap = withContext(Dispatchers.IO) { loadIdentificationPreview(context, uri) }
        if (sourceBitmap == null) {
            processing = false
            ocrDone = true
            labelsDone = true
            ocrStatus = "Nie można odczytać obrazu z galerii. Wybierz inny plik lub zapisz zdjęcie ponownie."
            return@launch
        }
        val prepared = try {
            withContext(Dispatchers.Default) {
                val quality = assessPhotoQuality(sourceBitmap)
                val rectangularCrop = cropAnalysisBitmap(sourceBitmap, analysisCropLeft, analysisCropTop, analysisCropWidth, analysisCropHeight)
                val croppedBitmap = if (usePerspective) {
                    val rectified = rectifyQuadrilateral(sourceBitmap, corners)
                    if (rectangularCrop !== sourceBitmap && !rectangularCrop.isRecycled) rectangularCrop.recycle()
                    rectified ?: throw IllegalArgumentException("Zaznaczenie narożników jest nieprawidłowe lub zbyt małe.")
                } else rectangularCrop
                val visualHash = computeVisualHash(croppedBitmap)
                val visualFeatures = computeVisualFeatureTokens(croppedBitmap)
                val ocrBitmap = enhanceForOcr(croppedBitmap)
                PreparedIdentificationImage(sourceBitmap, croppedBitmap, ocrBitmap, quality, visualHash, visualFeatures)
            }
        } catch (error: OutOfMemoryError) {
            if (!sourceBitmap.isRecycled) sourceBitmap.recycle()
            processing = false; ocrDone = true; labelsDone = true
            ocrStatus = "Zdjęcie przekracza dostępną pamięć urządzenia. Wybierz mniejszy plik lub przytnij zdjęcie przed analizą."
            labelStatus = "Analiza wyglądu pominięta z powodu braku pamięci."
            return@launch
        } catch (error: Exception) {
            if (!sourceBitmap.isRecycled) sourceBitmap.recycle()
            processing = false; ocrDone = true; labelsDone = true
            ocrStatus = "Nie można przygotować zdjęcia do analizy: ${error.localizedMessage ?: "błąd obrazu"}"
            labelStatus = "Analiza wyglądu nie została uruchomiona."
            return@launch
        }
        val quality = prepared.quality
        val croppedBitmap = prepared.cropped
        qualityReport = "${quality.width}×${quality.height}px • ostrość (wskaźnik): ${"%.1f".format(java.util.Locale.US, quality.sharpness)} • jasność: ${"%.0f".format(java.util.Locale.US, quality.brightness)}/255 • ${quality.advice}"
        currentVisualHash = prepared.visualHash
        currentVisualFeatures = prepared.visualFeatures'''
if s.count(old_prep)!=1: raise SystemExit(f"ALFA 4.02: preprocessing block mismatch {s.count(old_prep)}")
s=s.replace(old_prep,new_prep,1)
s=s.replace('''        var ocrBitmapForFailure: Bitmap? = null
        fun handleRecognitionSetupFailure''','''        var ocrBitmapForFailure: Bitmap? = prepared.ocr
        fun handleRecognitionSetupFailure''',1)
s=s.replace('''            val ocrBitmap = enhanceForOcr(croppedBitmap)
            ocrBitmapForFailure = ocrBitmap''','''            val ocrBitmap = prepared.ocr
            ocrBitmapForFailure = ocrBitmap''',1)
old_end='''        } catch (error: Exception) {
            handleRecognitionSetupFailure("Nie można bezpiecznie uruchomić analizy zdjęcia: ${error.localizedMessage ?: "nieznany błąd"}")
        }
    }

    val cameraLauncher'''
new_end='''        } catch (error: Exception) {
            handleRecognitionSetupFailure("Nie można bezpiecznie uruchomić analizy zdjęcia: ${error.localizedMessage ?: "nieznany błąd"}")
        }
        }
    }

    val cameraLauncher'''
if s.count(old_end)!=1: raise SystemExit(f"ALFA 4.02: analyze closure anchor mismatch {s.count(old_end)}")
s=s.replace(old_end,new_end,1)
main_path.write_text(s,encoding="utf-8")
b=gradle_path.read_text(encoding="utf-8")
if "versionCode = 133" not in b or 'versionName = "4.01.0-alpha"' not in b: raise SystemExit("ALFA 4.02: unexpected base version")
b=b.replace("versionCode = 133","versionCode = 134",1).replace('versionName = "4.01.0-alpha"','versionName = "4.02.0-alpha"',1)
gradle_path.write_text(b,encoding="utf-8")
print("ALFA 4.02 applied: gallery decode on IO; image quality/crop/perspective/hash/features/OCR enhancement on Default; ML Kit remains sequential; explicit OOM/error reset; version 134.")
