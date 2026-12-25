#!/usr/bin/env python3
from pathlib import Path
import sys
app = Path(sys.argv[1])
main_path = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
gradle_path = app / "app/build.gradle.kts"
source = main_path.read_text(encoding="utf-8")
old = """private fun loadIdentificationPreview(context: Context, uri: Uri): Bitmap? = try {
    val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
    context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, bounds) }
    val longestSide = maxOf(bounds.outWidth, bounds.outHeight)
    var sample = 1
    while (longestSide / sample > 960) {
        if (sample >= (1 shl 29)) return null
        sample *= 2
    }
    val options = BitmapFactory.Options().apply {
        inJustDecodeBounds = false
        inSampleSize = sample
        inScaled = false
        inPreferredConfig = Bitmap.Config.ARGB_8888
    }
    val imageStream = context.contentResolver.openInputStream(uri) ?: return null
    imageStream.use { BitmapFactory.decodeStream(it, null, options) }
} catch (_: OutOfMemoryError) {
    null
} catch (_: Exception) { null }"""
new = """private fun loadIdentificationPreview(context: Context, uri: Uri): Bitmap? {
    return try {
        val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        val boundsStream = context.contentResolver.openInputStream(uri) ?: return null
        boundsStream.use { BitmapFactory.decodeStream(it, null, bounds) }
        if (bounds.outWidth <= 0 || bounds.outHeight <= 0) return null
        // Bound both gallery preview and ML Kit input before allocating pixels.
        val longestSide = maxOf(bounds.outWidth, bounds.outHeight)
        var sample = 1
        while (longestSide / sample > 960) {
            if (sample >= (1 shl 29)) return null
            sample *= 2
        }
        val options = BitmapFactory.Options().apply {
            inJustDecodeBounds = false
            inSampleSize = sample
            inScaled = false
            inPreferredConfig = Bitmap.Config.ARGB_8888
        }
        val imageStream = context.contentResolver.openInputStream(uri) ?: return null
        imageStream.use { BitmapFactory.decodeStream(it, null, options) }
    } catch (_: OutOfMemoryError) {
        null
    } catch (_: Exception) {
        null
    }
}"""
if source.count(old) != 1: raise SystemExit(f"decoder anchor mismatch: {source.count(old)}")
source = source.replace(old, new, 1)
main_path.write_text(source, encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")
if "versionCode = 135" not in gradle or 'versionName = "4.03.0-alpha"' not in gradle:
    raise SystemExit("unexpected base version")
gradle = gradle.replace("versionCode = 135", "versionCode = 136", 1)
gradle = gradle.replace('versionName = "4.03.0-alpha"', 'versionName = "4.04.0-alpha"', 1)
gradle_path.write_text(gradle, encoding="utf-8")
print("ALFA 4.04 applied: bounded decode, dimension validation, OOM handling, ARGB_8888; versionCode 136.")
