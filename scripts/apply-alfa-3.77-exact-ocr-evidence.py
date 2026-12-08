from pathlib import Path
import re, sys

app = Path(sys.argv[1])
main = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")

anchor = "private fun findOcrMachineMatches(text: String, catalog: List<Machine>): List<Machine> {"
if anchor not in source:
    raise SystemExit("ALFA 3.77: OCR matcher anchor missing")

helper = r'''/**
 * Strict OCR evidence: exact compact model code across adjacent OCR tokens.
 * Unlike containsOcrModelAlias, this helper never uses edit distance.
 * NUC 244NX must not match the longer NUC 244NX-RC variant.
 */
private fun containsExactOcrModelAlias(text: String, alias: String): Boolean {
    val expected = compactOcrModelCode(alias)
    if (expected.length < 3) return false
    val tokens = normalizeIdentificationText(text).split(Regex("\\s+")).filter { it.isNotBlank() }
    for (i in tokens.indices) {
        var joined = ""
        for (j in i until minOf(tokens.size, i + 5)) {
            joined += compactOcrModelCode(tokens[j])
            if (joined == expected) {
                val next = tokens.getOrNull(j + 1)?.let(::compactOcrModelCode).orEmpty()
                // The standard NUC 244NX name is a prefix of the distinct 244NX-RC variant.
                if (expected.endsWith("244NX") && next == "RC") continue
                return true
            }
            if (joined.length > expected.length) break
        }
    }
    return false
}

private fun hasExactOcrModelEvidence(text: String, machine: Machine): Boolean {
    val stored = machine.note.substringAfter("ALIAS:", "").split(";")
        .map { it.trim() }.filter { it.isNotBlank() }
    val aliases = (listOf(machine.model) + stored).flatMap { it.split(Regex("[/,|()]")) }
        .map { it.trim() }.filter { it.isNotBlank() }.distinct()
    return aliases.any { containsExactOcrModelAlias(text, it) }
}

'''
source = source.replace(anchor, helper + anchor, 1)

old = '''        val exactOcrModel = ocrMatches.any { it.brand.equals(machine.brand, true) && it.model.equals(machine.model, true) }
        val ocrScore = if (exactOcrModel) 100 else if (ocrManufacturer.equals(machine.brand, true)) 65 else null'''
new = '''        // Fuzzy OCR candidates must never be promoted to exact model evidence.
        // Re-check the raw OCR text against the candidate's exact model/alias code.
        val exactOcrModel = hasExactOcrModelEvidence(ocrText, machine)
        val fuzzyOcrCandidate = ocrMatches.any {
            it.brand.equals(machine.brand, true) && it.model.equals(machine.model, true)
        }
        val ocrScore = when {
            exactOcrModel -> 100
            fuzzyOcrCandidate -> 70
            ocrManufacturer.equals(machine.brand, true) -> 55
            else -> null
        }'''
if source.count(old) != 1:
    raise SystemExit(f"ALFA 3.77: expected one OCR score block, found {source.count(old)}")
source = source.replace(old, new, 1)

if "hasExactOcrModelEvidence(ocrText, machine)" not in source:
    raise SystemExit("ALFA 3.77: raw OCR exact-evidence call missing")

main.write_text(source, encoding="utf-8")
build_path = app / "app/build.gradle.kts"
build = build_path.read_text(encoding="utf-8")
build, n1 = re.subn(r"versionCode\\s*=\\s*\\d+", "versionCode = 108", build, count=1)
build, n2 = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.77.0-alpha"', build, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit(f"ALFA 3.77: version metadata count code={n1} name={n2}")
build_path.write_text(build, encoding="utf-8")
print("ALFA 3.77 applied: strict exact OCR evidence separated from fuzzy candidates; NUC 244NX/244NX-RC boundary protection; version 108.")
