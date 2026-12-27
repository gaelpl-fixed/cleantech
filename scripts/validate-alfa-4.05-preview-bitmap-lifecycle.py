#!/usr/bin/env python3
from pathlib import Path
import sys

app = Path(sys.argv[1])
source = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
gradle = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
start = source.index("    var preview by remember { mutableStateOf<Bitmap?>(null) }")
end = source.index("    val standardNuc244Nx =", start)
block = source[start:end]
checks = {
    "distinct bitmap cleanup helper exists": "private fun recycleDistinctBitmaps(" in source,
    "preview cleanup is registered on composition disposal": "DisposableEffect(Unit)" in block and "onDispose" in block,
    "latest preview states are used for disposal": "previewCleanupState.value" in block and "cropPreviewCleanupState.value" in block,
    "old preview and crop are released on URI change": "recycleDistinctBitmaps(previousCropPreview, previousPreview)" in block,
    "preview decode remains on IO": "withContext(Dispatchers.IO)" in block,
    "cancelled decode result is recycled": "catch (cancelled: CancellationException)" in block and "recycleDistinctBitmaps(decodedBitmap)" in block,
    "crop generation remains on Default": "withContext(Dispatchers.Default)" in block,
    "superseded crop is recycled without recycling source preview": "previousCropPreview !== image" in block and "previousCropPreview !== generated" in block,
    "cancelled crop result is recycled": "recycleDistinctBitmaps(generatedCrop)" in block,
    "coroutine cancellation is rethrown": "throw cancelled" in block,
    "versionCode 137": "versionCode = 137" in gradle,
    "versionName 4.05.0-alpha": 'versionName = "4.05.0-alpha"' in gradle,
}
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + name)
if not all(checks.values()):
    raise SystemExit("ALFA 4.05 validation failed")
print("ALFA 4.05 VALIDATION PASSED.")
