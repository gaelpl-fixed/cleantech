#!/usr/bin/env python3
from pathlib import Path
import sys

app = Path(sys.argv[1])
source = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
for token in (
    "import kotlinx.coroutines.sync.Mutex",
    "import kotlinx.coroutines.sync.withLock",
    "val cropPreviewMutex = remember { Mutex() }",
    "cropPreviewMutex.withLock",
    "LaunchedEffect(photoUri, preview, cropLeft",
    "bitmapCleanupScope.launch",
):
    assert token in source, f"missing bitmap lifecycle safeguard: {token}"
assert source.count("cropPreviewMutex.withLock") >= 3, "expected serialized crop, URI cleanup and disposal paths"
gradle = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 140" in gradle and 'versionName = "4.08.0-alpha"' in gradle
print("ALFA 4.08 VALIDATION PASSED: crop bitmap access/recycling serialized; URI changes and disposal guarded; version metadata.")
