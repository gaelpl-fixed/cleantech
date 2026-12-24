#!/usr/bin/env python3
from pathlib import Path
import sys
app=Path(sys.argv[1])
s=(app/'app/src/main/java/pl/cleantech/app/MainActivity.kt').read_text(encoding='utf-8')
b=(app/'app/build.gradle.kts').read_text(encoding='utf-8')
checks={
 'preview is state-backed, not synchronously decoded in remember':'var preview by remember { mutableStateOf<Bitmap?>(null) }' in s and 'val preview = remember(photoUri) { photoUri?.let { loadIdentificationPreview(context, it) } }' not in s,
 'gallery preview decode runs on IO':'preview = withContext(Dispatchers.IO) {\n                loadIdentificationPreview(context, selectedUri)\n            }' in s,
 'crop and perspective preview run on Default':'cropPreview = if (image == null) null else withContext(Dispatchers.Default)' in s,
 'preview refresh is keyed to selected URI':'LaunchedEffect(photoUri)' in s,
 'crop refresh responds to crop controls':'LaunchedEffect(preview, cropLeft, cropTop, cropWidth, cropHeight, perspectiveEnabled, plateCorners)' in s,
 'analysis decoder remains on IO':'withContext(Dispatchers.IO) { loadIdentificationPreview(context, uri) }' in s,
 'analysis preprocessing remains on Default':'withContext(Dispatchers.Default)' in s and 'computeVisualFeatureTokens(croppedBitmap)' in s,
 'versionCode 135':'versionCode = 135' in b,
 'versionName 4.03.0-alpha':'versionName = "4.03.0-alpha"' in b,
}
for name,ok in checks.items(): print(('PASS' if ok else 'FAIL')+': '+name)
if not all(checks.values()): raise SystemExit('ALFA 4.03 validation failed')
print('ALFA 4.03 VALIDATION PASSED.')
