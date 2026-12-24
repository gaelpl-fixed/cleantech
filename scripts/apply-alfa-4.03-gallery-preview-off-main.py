#!/usr/bin/env python3
from pathlib import Path
import sys
app=Path(sys.argv[1])
main=app/'app/src/main/java/pl/cleantech/app/MainActivity.kt'
gradle=app/'app/build.gradle.kts'
s=main.read_text(encoding='utf-8')
old='''    val preview = remember(photoUri) { photoUri?.let { loadIdentificationPreview(context, it) } }
    val cropPreview = remember(preview, cropLeft, cropTop, cropWidth, cropHeight, perspectiveEnabled, plateCorners) {
        preview?.let { image ->
            if (perspectiveEnabled) rectifyQuadrilateral(image, plateCorners)
            else cropAnalysisBitmap(image, cropLeft, cropTop, cropWidth, cropHeight)
        }
    }'''
new='''    var preview by remember { mutableStateOf<Bitmap?>(null) }
    var cropPreview by remember { mutableStateOf<Bitmap?>(null) }
    LaunchedEffect(photoUri) {
        val selectedUri = photoUri
        preview = null
        cropPreview = null
        if (selectedUri != null) {
            preview = withContext(Dispatchers.IO) {
                loadIdentificationPreview(context, selectedUri)
            }
        }
    }
    LaunchedEffect(preview, cropLeft, cropTop, cropWidth, cropHeight, perspectiveEnabled, plateCorners) {
        val image = preview
        cropPreview = if (image == null) null else withContext(Dispatchers.Default) {
            if (perspectiveEnabled) rectifyQuadrilateral(image, plateCorners)
            else cropAnalysisBitmap(image, cropLeft, cropTop, cropWidth, cropHeight)
        }
    }'''
if s.count(old)!=1: raise SystemExit(f'preview block anchor mismatch: {s.count(old)}')
s=s.replace(old,new,1)
main.write_text(s,encoding='utf-8')
b=gradle.read_text(encoding='utf-8')
if 'versionCode = 134' not in b or 'versionName = "4.02.0-alpha"' not in b: raise SystemExit('unexpected base version')
b=b.replace('versionCode = 134','versionCode = 135',1).replace('versionName = "4.02.0-alpha"','versionName = "4.03.0-alpha"',1)
gradle.write_text(b,encoding='utf-8')
print('ALFA 4.03 applied: gallery preview decoding on IO; crop/perspective preview on Default; versionCode 135.')
