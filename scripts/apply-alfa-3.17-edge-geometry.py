from pathlib import Path
import re, sys

root = Path(sys.argv[1])
main = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")

edge_anchor = '''        val darkCells = tokens.count { it.startsWith("vf:b") && it.endsWith(":0") }
'''
edge_code = '''        // Edge density in each spatial cell adds a coarse structural cue:
        // tank outlines, handle geometry, wheel boundaries and squeegee edges.
        // It is deliberately quantized to remain tolerant of lighting changes.
        for (gy in 0 until 4) for (gx in 0 until 4) {
            var edgePixels = 0
            var sampledPixels = 0
            for (y in gy * 12 + 1 until gy * 12 + 11) for (x in gx * 12 + 1 until gx * 12 + 11) {
                fun lum(px: Int, py: Int): Int {
                    val c = sample.getPixel(px, py)
                    return (android.graphics.Color.red(c) * 299 +
                        android.graphics.Color.green(c) * 587 +
                        android.graphics.Color.blue(c) * 114) / 1000
                }
                val gxGradient = kotlin.math.abs(lum(x + 1, y) - lum(x - 1, y))
                val gyGradient = kotlin.math.abs(lum(x, y + 1) - lum(x, y - 1))
                if (gxGradient + gyGradient >= 52) edgePixels++
                sampledPixels++
            }
            val density = edgePixels.toFloat() / sampledPixels.coerceAtLeast(1)
            val bucket = when {
                density < 0.08f -> 0
                density < 0.18f -> 1
                density < 0.32f -> 2
                else -> 3
            }
            tokens += "vf:e" + gx + gy + ":" + bucket
        }
        val darkCells = tokens.count { it.startsWith("vf:b") && it.endsWith(":0") }
'''
if 'tokens += "vf:e"' not in source:
    if edge_anchor not in source:
        raise SystemExit("Cannot find visual grid insertion point.")
    source = source.replace(edge_anchor, edge_code, 1)

old_similarity = '''private fun visualFeatureSimilarity(current: String, referenceLabels: String): Int? {
    val first = current.split('|').filter { it.startsWith("vf:") }.toSet()
    val second = referenceLabels.split('|').filter { it.startsWith("vf:") }.toSet()
    if (first.size < 10 || second.size < 10) return null
    val union = first union second
    if (union.isEmpty()) return null
    return (first intersect second).size * 100 / union.size
}
'''
new_similarity = '''private fun visualFeatureSimilarity(current: String, referenceLabels: String): Int? {
    val first = current.split('|').filter { it.startsWith("vf:") }.toSet()
    val second = referenceLabels.split('|').filter { it.startsWith("vf:") }.toSet()
    if (first.size < 10 || second.size < 10) return null
    // Compare descriptor families separately so 16 color cells cannot drown
    // out geometry. Old references without edge tokens remain comparable.
    val families = listOf(
        "vf:aspect:" to 0.10,
        "vf:contrast:" to 0.10,
        "vf:b" to 0.18,
        "vf:c" to 0.24,
        "vf:e" to 0.38
    )
    val scores = families.mapNotNull { (prefix, weight) ->
        val a = first.filter { it.startsWith(prefix) }.toSet()
        val b = second.filter { it.startsWith(prefix) }.toSet()
        if (a.isEmpty() || b.isEmpty()) null
        else {
            val union = a union b
            if (union.isEmpty()) null else Triple((a intersect b).size * 100.0 / union.size, weight, prefix)
        }
    }
    if (scores.isEmpty()) return null
    val totalWeight = scores.sumOf { it.second }
    return (scores.sumOf { it.first * it.second } / totalWeight).toInt()
}
'''
if new_similarity not in source:
    if old_similarity not in source:
        raise SystemExit("Cannot find existing visual similarity function.")
    source = source.replace(old_similarity, new_similarity, 1)

main.write_text(source, encoding="utf-8")
build = root / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, c1 = re.subn(r"versionCode[ ]*=[ ]*[0-9]+", "versionCode = 48", config, count=1)
config, c2 = re.subn(r'versionName[ ]*=[ ]*"[^"]+"', 'versionName = "3.17.0-alpha"', config, count=1)
if c1 != 1 or c2 != 1:
    raise SystemExit("Could not safely update ALFA 3.17 version metadata.")
build.write_text(config, encoding="utf-8")
print("Applied ALFA 3.17 spatial edge-density descriptors and family-balanced visual similarity.")
