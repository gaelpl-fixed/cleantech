from pathlib import Path
import sys
app=Path(sys.argv[1])
p=app/'app/src/main/java/pl/cleantech/app/MainActivity.kt'
s=p.read_text(encoding='utf-8')
anchor='''    var processing by remember { mutableStateOf(false) }
'''
repl='''    var processing by remember { mutableStateOf(false) }
    val analysisGeneration = remember { java.util.concurrent.atomic.AtomicInteger(0) }
    DisposableEffect(analysisGeneration) {
        onDispose { analysisGeneration.incrementAndGet() }
    }
'''
assert s.count(anchor)==1
s=s.replace(anchor,repl,1)
anchor='''        processing = true
        scope.launch {
        photoUri = uri
'''
repl='''        processing = true
        val generation = analysisGeneration.incrementAndGet()
        scope.launch {
        photoUri = uri
'''
assert s.count(anchor)==1
s=s.replace(anchor,repl,1)
old='''        fun handleRecognitionSetupFailure(message: String) {
            listOf(ocrBitmapForFailure, croppedBitmap, sourceBitmap)
                .filterNotNull().distinctBy { System.identityHashCode(it) }
                .forEach { bitmap -> if (!bitmap.isRecycled) bitmap.recycle() }
            ocrDone = true
            labelsDone = true
            processing = false
            barcodeStatus = "Skanowanie kodu pominięto z powodu błędu uruchomienia analizy."
            labelStatus = "Analiza wyglądu nie została uruchomiona."
            ocrStatus = message
        }
'''
new=old.replace('''            ocrDone = true
''','''            if (analysisGeneration.get() != generation) return
            ocrDone = true
''')
assert s.count(old)==1
s=s.replace(old,new,1)
old='''            fun finishRecognition() {
                releaseBitmaps(sourceBitmap)
                labelsDone = true
                processing = false
            }
'''
new='''            fun finishRecognition() {
                // Keep the source alive until ML Kit finishes, then release it even if
                // the Compose screen was disposed while the task was running.
                releaseBitmaps(sourceBitmap)
                if (analysisGeneration.get() != generation) return
                labelsDone = true
                processing = false
            }
'''
assert s.count(old)==1
s=s.replace(old,new,1)
repls=[
('''                        .addOnSuccessListener { result ->
                            labels = result.sortedByDescending''','''                        .addOnSuccessListener { result ->
                            if (analysisGeneration.get() != generation) return@addOnSuccessListener
                            labels = result.sortedByDescending'''),
('''                        .addOnFailureListener { error ->
                            labelStatus = "Analiza wyglądu niedostępna:''','''                        .addOnFailureListener { error ->
                            if (analysisGeneration.get() != generation) return@addOnFailureListener
                            labelStatus = "Analiza wyglądu niedostępna:'''),
('''                } catch (error: OutOfMemoryError) {
                    labelStatus = "Brak pamięci na analizę wyglądu.''','''                } catch (error: OutOfMemoryError) {
                    if (analysisGeneration.get() != generation) { finishRecognition(); return }
                    labelStatus = "Brak pamięci na analizę wyglądu.'''),
('''                } catch (error: Exception) {
                    labelStatus = "Nie można uruchomić analizy wyglądu:''','''                } catch (error: Exception) {
                    if (analysisGeneration.get() != generation) { finishRecognition(); return }
                    labelStatus = "Nie można uruchomić analizy wyglądu:'''),
('''                        .addOnSuccessListener { result ->
                            barcodeResults = result.mapNotNull''','''                        .addOnSuccessListener { result ->
                            if (analysisGeneration.get() != generation) return@addOnSuccessListener
                            barcodeResults = result.mapNotNull'''),
('''                        .addOnFailureListener { error ->
                            barcodeStatus = "Skanowanie kodu nie powiodło się:''','''                        .addOnFailureListener { error ->
                            if (analysisGeneration.get() != generation) return@addOnFailureListener
                            barcodeStatus = "Skanowanie kodu nie powiodło się:'''),
('''                        .addOnCompleteListener {
                            barcodeScanner.close()
                            startImageLabeling()
                        }
                } catch (error: OutOfMemoryError) {
                    barcodeStatus = "Pominięto skanowanie kodu z powodu braku pamięci."
                    startImageLabeling()
                } catch (error: Exception) {
                    barcodeStatus = "Skanowanie kodu niedostępne:''','''                        .addOnCompleteListener {
                            barcodeScanner.close()
                            if (analysisGeneration.get() != generation) {
                                releaseBitmaps(sourceBitmap)
                                return@addOnCompleteListener
                            }
                            startImageLabeling()
                        }
                } catch (error: OutOfMemoryError) {
                    if (analysisGeneration.get() != generation) { releaseBitmaps(sourceBitmap); return }
                    barcodeStatus = "Pominięto skanowanie kodu z powodu braku pamięci."
                    startImageLabeling()
                } catch (error: Exception) {
                    if (analysisGeneration.get() != generation) { releaseBitmaps(sourceBitmap); return }
                    barcodeStatus = "Skanowanie kodu niedostępne:'''),
('''                .addOnSuccessListener { result ->
                    ocrText = result.text''','''                .addOnSuccessListener { result ->
                    if (analysisGeneration.get() != generation) return@addOnSuccessListener
                    ocrText = result.text'''),
('''                .addOnFailureListener { error ->
                    ocrStatus = "Nie udało się odczytać tabliczki:''','''                .addOnFailureListener { error ->
                    if (analysisGeneration.get() != generation) return@addOnFailureListener
                    ocrStatus = "Nie udało się odczytać tabliczki:'''),
('''                .addOnCompleteListener {
                    recognizer.close()
                    if (croppedBitmap !== sourceBitmap) releaseBitmaps(ocrBitmap, croppedBitmap) else releaseBitmaps(ocrBitmap)
                    ocrDone = true
                    startBarcodeScanning()
                }
''','''                .addOnCompleteListener {
                    recognizer.close()
                    if (croppedBitmap !== sourceBitmap) releaseBitmaps(ocrBitmap, croppedBitmap) else releaseBitmaps(ocrBitmap)
                    if (analysisGeneration.get() != generation) {
                        releaseBitmaps(sourceBitmap)
                        return@addOnCompleteListener
                    }
                    ocrDone = true
                    startBarcodeScanning()
                }
''')]
for old,new in repls:
    assert s.count(old)==1, 'Expected one source anchor: '+old[:70]
    s=s.replace(old,new,1)
p.write_text(s,encoding='utf-8')
g=app/'app/build.gradle.kts'
gs=g.read_text(encoding='utf-8')
assert 'versionCode = 141' in gs and 'versionName = "4.09.0-alpha"' in gs
gs=gs.replace('versionCode = 141','versionCode = 142',1).replace('versionName = "4.09.0-alpha"','versionName = "4.10.0-alpha"',1)
g.write_text(gs,encoding='utf-8')
print('ALFA 4.10 applied: stale ML Kit callbacks ignored after screen disposal; bitmaps released after task completion; versionCode 142.')
