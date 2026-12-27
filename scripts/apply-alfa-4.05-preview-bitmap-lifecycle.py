#!/usr/bin/env python3
from pathlib import Path
import sys

app = Path(sys.argv[1])
main_path = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
gradle_path = app / "app/build.gradle.kts"
source = main_path.read_text(encoding="utf-8")

old_import = "import kotlinx.coroutines.withContext"
new_import = """import kotlinx.coroutines.withContext
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive"""
if source.count(old_import) != 1:
    raise SystemExit("ALFA 4.05: coroutine import anchor mismatch")
source = source.replace(old_import, new_import, 1)

old_block = """    var preview by remember { mutableStateOf<Bitmap?>(null) }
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
    }"""
new_block = """    var preview by remember { mutableStateOf<Bitmap?>(null) }
    var cropPreview by remember { mutableStateOf<Bitmap?>(null) }
    val previewCleanupState = rememberUpdatedState(preview)
    val cropPreviewCleanupState = rememberUpdatedState(cropPreview)
    DisposableEffect(Unit) {
        onDispose {
            recycleDistinctBitmaps(cropPreviewCleanupState.value, previewCleanupState.value)
        }
    }
    LaunchedEffect(photoUri) {
        val previousPreview = preview
        val previousCropPreview = cropPreview
        preview = null
        cropPreview = null
        recycleDistinctBitmaps(previousCropPreview, previousPreview)
        val selectedUri = photoUri
        if (selectedUri != null) {
            var decodedBitmap: Bitmap? = null
            try {
                val decoded = withContext(Dispatchers.IO) {
                    loadIdentificationPreview(context, selectedUri)
                }.also { decodedBitmap = it }
                currentCoroutineContext().ensureActive()
                preview = decoded
            } catch (cancelled: CancellationException) {
                recycleDistinctBitmaps(decodedBitmap)
                throw cancelled
            }
        }
    }
    LaunchedEffect(preview, cropLeft, cropTop, cropWidth, cropHeight, perspectiveEnabled, plateCorners) {
        val image = preview
        val previousCropPreview = cropPreview
        if (image == null) {
            cropPreview = null
            if (previousCropPreview !== preview) recycleDistinctBitmaps(previousCropPreview)
            return@LaunchedEffect
        }
        var generatedCrop: Bitmap? = null
        try {
            val generated = withContext(Dispatchers.Default) {
                if (perspectiveEnabled) rectifyQuadrilateral(image, plateCorners)
                else cropAnalysisBitmap(image, cropLeft, cropTop, cropWidth, cropHeight)
            }.also { generatedCrop = it }
            currentCoroutineContext().ensureActive()
            cropPreview = generated
            if (previousCropPreview !== image && previousCropPreview !== generated) {
                recycleDistinctBitmaps(previousCropPreview)
            }
        } catch (cancelled: CancellationException) {
            if (generatedCrop !== image) recycleDistinctBitmaps(generatedCrop)
            throw cancelled
        }
    }"""
if source.count(old_block) != 1:
    raise SystemExit(f"ALFA 4.05: preview effect anchor mismatch {source.count(old_block)}")
source = source.replace(old_block, new_block, 1)

helper_marker = "private data class PhotoQuality("
helper = """private fun recycleDistinctBitmaps(vararg bitmaps: Bitmap?) {
    bitmaps.filterNotNull().distinct().forEach { bitmap ->
        if (!bitmap.isRecycled) bitmap.recycle()
    }
}

"""
if source.count(helper_marker) != 1:
    raise SystemExit("ALFA 4.05: PhotoQuality helper insertion anchor mismatch")
if "private fun recycleDistinctBitmaps(" not in source:
    source = source.replace(helper_marker, helper + helper_marker, 1)

main_path.write_text(source, encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")
if "versionCode = 136" not in gradle or 'versionName = "4.04.0-alpha"' not in gradle:
    raise SystemExit("ALFA 4.05: unexpected base version")
gradle = gradle.replace("versionCode = 136", "versionCode = 137", 1)
gradle = gradle.replace('versionName = "4.04.0-alpha"', 'versionName = "4.05.0-alpha"', 1)
gradle_path.write_text(gradle, encoding="utf-8")
print("ALFA 4.05 applied: preview bitmaps are released on URI changes and composition disposal; superseded crop previews are recycled; cancelled decode/crop results are cleaned up; versionCode 137.")
