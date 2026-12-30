from pathlib import Path
import sys
app=Path(sys.argv[1])
s=(app/'app/src/main/java/pl/cleantech/app/MainActivity.kt').read_text(encoding='utf-8')
assert 'val analysisGeneration = remember { java.util.concurrent.atomic.AtomicInteger(0) }' in s
assert 'onDispose { analysisGeneration.incrementAndGet() }' in s
assert 'val generation = analysisGeneration.incrementAndGet()' in s
assert s.count('if (analysisGeneration.get() != generation) return@addOnSuccessListener') >= 3
assert s.count('if (analysisGeneration.get() != generation) return@addOnFailureListener') >= 3
assert 'releaseBitmaps(sourceBitmap)\n                        return@addOnCompleteListener' in s
assert 'releaseBitmaps(sourceBitmap)\n                                return@addOnCompleteListener' in s
assert 'fun finishRecognition()' in s and 'releaseBitmaps(sourceBitmap)' in s
for name in ('recognizer.close()', 'barcodeScanner.close()', 'labeler.close()'):
    assert name in s, 'missing ML Kit cleanup: '+name
assert 'ocrDone = true\n                    startBarcodeScanning()' in s
assert 'barcodeScanner.close()\n                            if (analysisGeneration.get() != generation)' in s
g=(app/'app/build.gradle.kts').read_text(encoding='utf-8')
assert 'versionCode = 142' in g and 'versionName = "4.10.0-alpha"' in g
print('ALFA 4.10 VALIDATION PASSED: stale callbacks guarded, bitmap release deferred until ML Kit completion, task chain serialized, clients closed, version 142.')
