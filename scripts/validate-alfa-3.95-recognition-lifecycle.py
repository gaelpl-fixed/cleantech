#!/usr/bin/env python3
from pathlib import Path
import sys
app=Path(sys.argv[1])
s=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "preview catches bitmap allocation OOM":"catch (_: OutOfMemoryError) { null }" in s,
 "invalid perspective crop releases source bitmap":"if (!sourceBitmap.isRecycled) sourceBitmap.recycle()\n                return" in s,
 "one shared three-task completion counter":"AtomicInteger(3)" in s and "fun finishRecognitionTask()" in s,
 "only started ML tasks await callbacks":"cleanupUnstartedRecognitionTasks = {" in s and "if (!ocrTaskStarted) finishRecognitionTask()" in s and "if (!barcodeTaskStarted) finishRecognitionTask()" in s and "if (!labelTaskStarted) finishRecognitionTask()" in s,
 "all three completion listeners use common cleanup":s.count("finishRecognitionTask()") >= 7,
 "synchronous OOM setup failure handled":"catch (error: OutOfMemoryError)" in s and "handleRecognitionSetupFailure(" in s,
 "processing state waits for started OCR/label tasks":"processing = !ocrDone || !labelsDone" in s,
 "versionCode 127":"versionCode = 127" in b,
 "versionName 3.95.0-alpha":'versionName = "3.95.0-alpha"' in b
}
for k,v in checks.items(): print(("PASS" if v else "FAIL")+": "+k)
if not all(checks.values()): raise SystemExit("ALFA 3.95 validation failed")
