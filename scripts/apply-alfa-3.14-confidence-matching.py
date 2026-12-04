from pathlib import Path
import re, sys

root = Path(sys.argv[1])
main = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")

old = '''        val labelScore = if (union == 0) null else (overlap * 100 / union)
        val visualScore = visualHashSimilarity(currentVisualHash, photo.visualHash)
        val machine = machineCatalog.firstOrNull { "${it.brand.lowercase()}|${it.model.lowercase()}" == photo.machineId }
        val availableScores = listOfNotNull(labelScore, visualScore)
        val combined = if (availableScores.isEmpty()) 0 else availableScores.sum() / availableScores.size
        if (machine != null && combined > 0) ReferenceMatch(machine, labelScore, visualScore, combined) else null'''
new = '''        val labelScore = if (union == 0) null else (overlap * 100 / union)
        val visualScore = visualHashSimilarity(currentVisualHash, photo.visualHash)
        val machine = machineCatalog.firstOrNull { "${it.brand.lowercase()}|${it.model.lowercase()}" == photo.machineId }
        if (machine == null) return@mapNotNull null

        // Combine independent evidence, rather than treating any non-zero hash
        // similarity as a model match. OCR model confirmation receives the
        // strongest weight; broad ML Kit family labels are only a weak hint.
        val exactOcrModel = ocrMatches.any { it.brand.equals(machine.brand, true) && it.model.equals(machine.model, true) }
        val ocrScore = if (exactOcrModel) 100 else if (ocrManufacturer.equals(machine.brand, true)) 65 else null
        val familyScore = if (machine.productGroup in visualGroups) 55 else null
        val evidence = listOfNotNull(
            visualScore?.takeIf { it >= 35 }?.let { it to 0.55f },
            labelScore?.takeIf { it >= 15 }?.let { it to 0.15f },
            ocrScore?.let { it to 0.25f },
            familyScore?.let { it to 0.05f }
        )
        val weight = evidence.sumOf { it.second.toDouble() }.toFloat()
        val weighted = evidence.sumOf { it.first.toDouble() * it.second.toDouble() }\n        val combined = if (weight <= 0f) 0 else (weighted / weight.toDouble()).toInt()
        val hasStrongEvidence = exactOcrModel || (visualScore != null && visualScore >= 55) ||
            (labelScore != null && labelScore >= 30 && familyScore != null)
        if (hasStrongEvidence && combined >= 40) ReferenceMatch(machine, labelScore, visualScore, combined) else null'''
if old not in source:
    raise SystemExit("Cannot find expected reference-matching scoring block; refusing unsafe patch.")
source = source.replace(old, new, 1)

old_ui = 'Text("${match.machine.brand} ${match.machine.model} • podobieństwo wizualne: ${match.visualSimilarity?.let { "$it%" } ?: "brak"} • etykiety: ${match.labelSimilarity?.let { "$it%" } ?: "brak"} • wskaźnik łączny: ${match.combinedSimilarity}%", style = MaterialTheme.typography.bodySmall)'
new_ui = 'Text("${match.machine.brand} ${match.machine.model} • obraz: ${match.visualSimilarity?.let { "$it%" } ?: "brak"} • etykiety: ${match.labelSimilarity?.let { "$it%" } ?: "brak"} • pewność dopasowania: ${match.combinedSimilarity}% (${if (match.combinedSimilarity >= 80) "wysoka" else if (match.combinedSimilarity >= 60) "średnia" else "niska"})", style = MaterialTheme.typography.bodySmall)'
if old_ui not in source:
    raise SystemExit("Cannot find reference-match result label.")
source = source.replace(old_ui, new_ui, 1)

source = source.replace(
    'Text("Nie znaleziono wystarczającego podobieństwa w zapisanych zdjęciach.", style = MaterialTheme.typography.bodySmall)',
    'Text("Nie znaleziono wiarygodnego dopasowania. Niski wynik podobieństwa nie jest prezentowany jako rozpoznany model.", style = MaterialTheme.typography.bodySmall)',
    1
)
main.write_text(source, encoding="utf-8")

build = root / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, c1 = re.subn(r"versionCode\\s*=\\s*\\d+", "versionCode = 45", config, count=1)
config, c2 = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.14.0-alpha"', config, count=1)
if c1 != 1 or c2 != 1:
    raise SystemExit("Could not safely update ALFA 3.14 version metadata.")
build.write_text(config, encoding="utf-8")
print("Applied ALFA 3.14 evidence-weighted reference matching and confidence display.")
