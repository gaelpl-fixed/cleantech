#!/usr/bin/env python3
from pathlib import Path
import sys

app = Path(sys.argv[1])
source_path = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = source_path.read_text(encoding="utf-8")

imports_old = """import kotlinx.coroutines.ensureActive
"""
imports_new = """import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
"""
if imports_old not in source:
    raise SystemExit("Expected coroutine import anchor not found.")
source = source.replace(imports_old, imports_new, 1)

old = """    var preview by remember { mutableStateOf<Bitmap?>(null) }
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
    }
"""
new = """    var preview by remember { mutableStateOf<Bitmap?>(null) }
    var cropPreview by remember { mutableStateOf<Bitmap?>(null) }
    // A source bitmap must not be recycled while a crop/perspective operation is reading it.
    // URI changes, crop changes and composition disposal all serialize through this lock.
    val cropPreviewMutex = remember { Mutex() }
    val bitmapCleanupScope = remember { CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate) }
    val previewCleanupState = rememberUpdatedState(preview)
    val cropPreviewCleanupState = rememberUpdatedState(cropPreview)
    DisposableEffect(cropPreviewMutex) {
        onDispose {
            val cleanupPreview = previewCleanupState.value
            val cleanupCrop = cropPreviewCleanupState.value
            bitmapCleanupScope.launch {
                try {
                    cropPreviewMutex.withLock {
                        recycleDistinctBitmaps(cleanupCrop, cleanupPreview)
                    }
                } finally {
                    bitmapCleanupScope.cancel()
                }
            }
        }
    }
    LaunchedEffect(photoUri) {
        val previousPreview = preview
        val previousCropPreview = cropPreview
        preview = null
        cropPreview = null
        // Wait until any cancelled crop job has stopped reading the old source bitmap.
        cropPreviewMutex.withLock {
            recycleDistinctBitmaps(previousCropPreview, previousPreview)
        }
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
    LaunchedEffect(photoUri, preview, cropLeft, cropTop, cropWidth, cropHeight, perspectiveEnabled, plateCorners) {
        val image = preview
        cropPreviewMutex.withLock {
            val previousCropPreview = cropPreview
            if (image == null) {
                cropPreview = null
                if (previousCropPreview !== preview) recycleDistinctBitmaps(previousCropPreview)
                return@withLock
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
        }
    }
"""
if old not in source:
    raise SystemExit("Expected ALFA 4.07 bitmap lifecycle block not found; refusing blind patch.")
source = source.replace(old, new, 1)
source_path.write_text(source, encoding="utf-8")

gradle_path = app / "app/build.gradle.kts"
gradle = gradle_path.read_text(encoding="utf-8")
if "versionCode = 139" not in gradle or 'versionName = "4.07.0-alpha"' not in gradle:
    raise SystemExit("Unexpected base version before ALFA 4.08.")
gradle = gradle.replace("versionCode = 139", "versionCode = 140", 1)
gradle = gradle.replace('versionName = "4.07.0-alpha"', 'versionName = "4.08.0-alpha"', 1)
gradle_path.write_text(gradle, encoding="utf-8")
print("ALFA 4.08 applied: serialize crop bitmap reads and recycling across URI changes and composition disposal; versionCode 140.")
