from pathlib import Path
import re, sys
root = Path(sys.argv[1])
main = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")
helpers = r'''
/** Coarse spatial color profile; a heuristic, not a learned machine classifier. */
private fun computeVisualFeatureTokens(bitmap: Bitmap): String {
    val sample = Bitmap.createScaledBitmap(bitmap, 48, 48, true)
    val tokens = mutableListOf<String>()
    try {
        val ratio = bitmap.width.toFloat() / bitmap.height.coerceAtLeast(1)
        val aspect = if (ratio < 0.78f) "portrait" else if (ratio > 1.28f) "landscape" else "square"
        tokens += "vf:aspect:" + aspect
        for (gy in 0 until 4) for (gx in 0 until 4) {
            var red = 0L; var green = 0L; var blue = 0L; var gray = 0L; var count = 0
            for (y in gy * 12 until gy * 12 + 12) for (x in gx * 12 until gx * 12 + 12) {
                val c = sample.getPixel(x, y)
                val r = android.graphics.Color.red(c); val g = android.graphics.Color.green(c); val b = android.graphics.Color.blue(c)
                red += r; green += g; blue += b
                gray += (r * 299L + g * 587L + b * 114L) / 1000L
                count++
            }
            val r = (red / count).toInt(); val g = (green / count).toInt(); val b = (blue / count).toInt()
            val luminance = (gray / count).toInt()
            val brightness = if (luminance < 64) 0 else if (luminance < 128) 1 else if (luminance < 192) 2 else 3
            val max = maxOf(r, g, b); val min = minOf(r, g, b)
            val saturation = if (max == 0) 0f else (max - min).toFloat() / max
            val hue = if (saturation < 0.18f) "gray" else when {
                max == r && g >= b -> "yellow"; max == r -> "red"
                max == g && b >= r -> "cyan"; max == g -> "green"
                r >= g -> "magenta"; else -> "blue"
            }
            tokens += "vf:b" + gx + gy + ":" + brightness
            tokens += "vf:c" + gx + gy + ":" + hue
        }
        val darkCells = tokens.count { it.startsWith("vf:b") && it.endsWith(":0") }
        val brightCells = tokens.count { it.startsWith("vf:b") && it.endsWith(":3") }
        val contrast = if (darkCells >= 9 && brightCells >= 3) "high" else if (darkCells <= 2 && brightCells <= 2) "low" else "medium"
        tokens += "vf:contrast:" + contrast
    } finally { if (sample !== bitmap) sample.recycle() }
    return tokens.joinToString("|")
}
private fun visualFeatureTokensFromFile(file: File): String {
    val bitmap = BitmapFactory.decodeFile(file.absolutePath) ?: error("Nie można odczytać pobranego zdjęcia referencyjnego.")
    return try { computeVisualFeatureTokens(bitmap) } finally { bitmap.recycle() }
}
private fun visualFeatureSimilarity(current: String, referenceLabels: String): Int? {
    val first = current.split('|').filter { it.startsWith("vf:") }.toSet()
    val second = referenceLabels.split('|').filter { it.startsWith("vf:") }.toSet()
    if (first.size < 10 || second.size < 10) return null
    val union = first union second
    if (union.isEmpty()) return null
    return (first intersect second).size * 100 / union.size
}
'''
anchor = 'private fun visualHashSimilarity(first: String, second: String): Int? {'
if 'private fun computeVisualFeatureTokens' not in source:
    if anchor not in source: raise SystemExit("Missing visual hash helper anchor")
    source = source.replace(anchor, helpers + "\n" + anchor, 1)
state = '    var currentVisualHash by remember { mutableStateOf("") }\n'
if 'var currentVisualFeatures by remember' not in source:
    if state not in source: raise SystemExit("Missing currentVisualHash state")
    source = source.replace(state, state + '    var currentVisualFeatures by remember { mutableStateOf("") }\n', 1)
analyze = '        currentVisualHash = computeVisualHash(croppedBitmap)\n'
if 'currentVisualFeatures = computeVisualFeatureTokens(croppedBitmap)' not in source:
    if analyze not in source: raise SystemExit("Missing analyze visual hash assignment")
    source = source.replace(analyze, analyze + '        currentVisualFeatures = computeVisualFeatureTokens(croppedBitmap)\n', 1)
old_tokens = 'val refTokens = photo.labelsText.split("|").map { it.trim().lowercase() }.filter { it.isNotBlank() }.toSet()'
new_tokens = 'val refTokens = photo.labelsText.split("|").map { it.trim().lowercase() }.filter { it.isNotBlank() && !it.startsWith("vf:") }.toSet()'
if new_tokens not in source:
    if old_tokens not in source: raise SystemExit("Missing reference label token parser")
    source = source.replace(old_tokens, new_tokens, 1)
old = '''        val visualScore = visualHashSimilarity(currentVisualHash, photo.visualHash)
        val machine = machineCatalog.firstOrNull { "\${it.brand.lowercase()}|\${it.model.lowercase()}" == photo.machineId }
'''
new = '''        val visualScore = visualHashSimilarity(currentVisualHash, photo.visualHash)
        val structureColorScore = visualFeatureSimilarity(currentVisualFeatures, photo.labelsText)
        val machine = machineCatalog.firstOrNull { "\${it.brand.lowercase()}|\${it.model.lowercase()}" == photo.machineId }
'''
if 'val structureColorScore = visualFeatureSimilarity' not in source:
    if old not in source: raise SystemExit("Missing reference scoring insertion point")
    source = source.replace(old, new, 1)
old = '''        val evidence = listOfNotNull(
            visualScore?.takeIf { it >= 35 }?.let { it to 0.55f },
            labelScore?.takeIf { it >= 15 }?.let { it to 0.15f },
            ocrScore?.let { it to 0.25f },
            familyScore?.let { it to 0.05f }
        )
'''
new = '''        val evidence = listOfNotNull(
            visualScore?.takeIf { it >= 35 }?.let { it to 0.40f },
            structureColorScore?.takeIf { it >= 30 }?.let { it to 0.20f },
            labelScore?.takeIf { it >= 15 }?.let { it to 0.10f },
            ocrScore?.let { it to 0.25f },
            familyScore?.let { it to 0.05f }
        )
'''
if 'structureColorScore?.takeIf' not in source:
    if old not in source: raise SystemExit("Missing weighted evidence block")
    source = source.replace(old, new, 1)
old = '''        val hasStrongEvidence = exactOcrModel || (visualScore != null && visualScore >= 55) ||
            (labelScore != null && labelScore >= 30 && familyScore != null)
        if (hasStrongEvidence && combined >= 40) ReferenceMatch(machine, labelScore, visualScore, combined) else null
'''
new = '''        val hasStrongEvidence = exactOcrModel || (visualScore != null && visualScore >= 55) ||
            (structureColorScore != null && structureColorScore >= 72 && familyScore != null) ||
            (labelScore != null && labelScore >= 30 && familyScore != null)
        if (hasStrongEvidence && combined >= 40) ReferenceMatch(machine, labelScore, visualScore, combined) else null
'''
if 'structureColorScore >= 72' not in source:
    if old not in source: raise SystemExit("Missing strong evidence gate")
    source = source.replace(old, new, 1)
old = 'labels.map { it.substringBefore(" (") }.joinToString("|"), ocrText, "Zdjęcie referencyjne • obszar: $regionType"'
new = '(labels.map { it.substringBefore(" (") } + currentVisualFeatures.split("|")).joinToString("|"), ocrText, "Zdjęcie referencyjne • obszar: $regionType"'
if new not in source:
    if old not in source: raise SystemExit("Missing confirmed-reference labelsText constructor")
    source = source.replace(old, new, 1)
old = 'labels.map { it.substringBefore(" (") }.joinToString("|"), ocrText, "Historia analizy • obszar: $regionType – model niepotwierdzony ręcznie"'
new = '(labels.map { it.substringBefore(" (") } + currentVisualFeatures.split("|")).joinToString("|"), ocrText, "Historia analizy • obszar: $regionType – model niepotwierdzony ręcznie"'
if new not in source:
    if old not in source: raise SystemExit("Missing history labelsText constructor")
    source = source.replace(old, new, 1)
source = source.replace('target.absolutePath, "REFERENCE", "", "",', 'target.absolutePath, "REFERENCE", visualFeatureTokensFromFile(target), "",')
source = source.replace('''                                                    "REFERENCE",
                                                    "",
                                                    "",
''', '''                                                    "REFERENCE",
                                                    visualFeatureTokensFromFile(target),
                                                    "",
''')
if 'visualFeatureTokensFromFile(target)' not in source:
    raise SystemExit("No online-reference constructors were updated")
main.write_text(source, encoding="utf-8")
build = root / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, c1 = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 47", config, count=1)
config, c2 = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.16.0-alpha"', config, count=1)
if c1 != 1 or c2 != 1:
    raise SystemExit("Could not safely update ALFA 3.16 version metadata.")
build.write_text(config, encoding="utf-8")
print("Applied ALFA 3.16 spatial color/structure descriptors and evidence-gated visual matching.")
