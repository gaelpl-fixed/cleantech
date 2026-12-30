#!/usr/bin/env python3
from pathlib import Path
import sys

app = Path(sys.argv[1])
source_path = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = source_path.read_text(encoding="utf-8")

anchor = """        } catch (error: OutOfMemoryError) {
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
"""
replacement = """        } catch (cancelled: CancellationException) {
            // Cancellation is not an image failure. Release the decoded source and let
            // the screen's coroutine scope finish cancelling instead of swallowing it.
            if (!sourceBitmap.isRecycled) sourceBitmap.recycle()
            throw cancelled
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
"""
if source.count(anchor)!=1:
    raise SystemExit(f"Expected one preparation catch block, found {source.count(anchor)}")
source=source.replace(anchor,replacement,1)
source_path.write_text(source,encoding="utf-8")

gradle_path=app/"app/build.gradle.kts"
gradle=gradle_path.read_text(encoding="utf-8")
if "versionCode = 140" not in gradle or 'versionName = "4.08.0-alpha"' not in gradle:
    raise SystemExit("Unexpected base version; ALFA 4.09 patch requires 4.08.")
gradle=gradle.replace("versionCode = 140","versionCode = 141",1)
gradle=gradle.replace('versionName = "4.08.0-alpha"','versionName = "4.09.0-alpha"',1)
gradle_path.write_text(gradle,encoding="utf-8")
print("ALFA 4.09 applied: preserve coroutine cancellation during image preparation and recycle source bitmap; versionCode 141.")
