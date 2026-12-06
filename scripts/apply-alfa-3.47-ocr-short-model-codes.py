from pathlib import Path
import re,sys

root=Path(sys.argv[1]); app=Path(sys.argv[2])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
src=main.read_text(encoding="utf-8")

old='''private fun containsOcrModelAlias(text: String, alias: String): Boolean {
    val expected=compactOcrModelCode(alias)
    if(expected.length<5) return false
    if(compactOcrModelCode(text).contains(expected)) return true
    val tokens=normalizeIdentificationText(text).split(Regex("\\s+")).filter{it.isNotBlank()}
    for(i in tokens.indices) {
        var joined=""
        for(j in i until minOf(tokens.size,i+5)) {
            joined+=compactOcrModelCode(tokens[j])
            if(joined==expected) return true
            if(joined.length>expected.length+1) break
        }
    }
    if(expected.length>=7) for(i in tokens.indices) {
        var joined=""
        for(j in i until minOf(tokens.size,i+4)) {
            joined+=compactOcrModelCode(tokens[j])
            if(kotlin.math.abs(joined.length-expected.length)<=1 && ocrEditDistance(expected,joined,1)<=1) return true
            if(joined.length>expected.length+1) break
        }
    }
    return false
}
private fun findOcrMachineMatches(text: String, catalog: List<Machine>): List<Machine> {
    if(normalizeIdentificationText(text).isBlank()) return emptyList()
    return catalog.mapNotNull { m ->
        val stored=m.note.substringAfter("ALIAS:","").split(";").map{it.trim()}.filter{it.isNotBlank()}
        val aliases=(listOf(m.model)+stored).flatMap{it.split(Regex("[/,|()]"))}
            .filter{compactOcrModelCode(it).length>=5}.distinct()
        val hit=aliases.filter{containsOcrModelAlias(text,it)}.maxByOrNull{compactOcrModelCode(it).length}
            ?: return@mapNotNull null
        Triple(m,(if(containsOcrPhrase(text,m.brand))100 else 60)+(if(containsOcrModelAlias(text,m.model))35 else 0)+compactOcrModelCode(hit).length,hit)
    }.sortedWith(compareByDescending<Triple<Machine,Int,String>>{it.second}
        .thenByDescending{compactOcrModelCode(it.third).length})
        .map{it.first}.distinctBy{it.brand+"|"+it.model}
}
'''
new='''private fun containsOcrModelAlias(text: String, alias: String, allowShortCode: Boolean = false): Boolean {
    val expected = compactOcrModelCode(alias)
    if (expected.length < 3 || (expected.length < 5 && !allowShortCode)) return false
    val tokens = normalizeIdentificationText(text).split(Regex("\\s+")).filter { it.isNotBlank() }
    // Short model codes (e.g. CT15, B45, B70) are accepted only after the
    // manufacturer has matched, and only as complete token sequences. This
    // prevents accidental matches inside serial numbers or unrelated words.
    for (i in tokens.indices) {
        var joined = ""
        for (j in i until minOf(tokens.size, i + 5)) {
            joined += compactOcrModelCode(tokens[j])
            if (joined == expected) return true
            if (joined.length > expected.length + 1) break
        }
    }
    if (expected.length >= 5 && compactOcrModelCode(text).contains(expected)) return true
    if (expected.length >= 7) for (i in tokens.indices) {
        var joined = ""
        for (j in i until minOf(tokens.size, i + 4)) {
            joined += compactOcrModelCode(tokens[j])
            if (kotlin.math.abs(joined.length - expected.length) <= 1 &&
                ocrEditDistance(expected, joined, 1) <= 1) return true
            if (joined.length > expected.length + 1) break
        }
    }
    return false
}
private fun findOcrMachineMatches(text: String, catalog: List<Machine>): List<Machine> {
    if (normalizeIdentificationText(text).isBlank()) return emptyList()
    return catalog.mapNotNull { m ->
        val brandHit = containsOcrPhrase(text, m.brand)
        val stored = m.note.substringAfter("ALIAS:", "").split(";").map { it.trim() }.filter { it.isNotBlank() }
        val aliases = (listOf(m.model) + stored).flatMap { it.split(Regex("[/,|()]")) }
            .filter {
                val length = compactOcrModelCode(it).length
                length >= 5 || (brandHit && length >= 3)
            }.distinct()
        val hit = aliases.filter { containsOcrModelAlias(text, it, allowShortCode = brandHit) }
            .maxByOrNull { compactOcrModelCode(it).length } ?: return@mapNotNull null
        val modelHit = containsOcrModelAlias(text, m.model, allowShortCode = brandHit)
        Triple(m, (if (brandHit) 100 else 60) + (if (modelHit) 35 else 0) + compactOcrModelCode(hit).length, hit)
    }.sortedWith(compareByDescending<Triple<Machine, Int, String>> { it.second }
        .thenByDescending { compactOcrModelCode(it.third).length })
        .map { it.first }.distinctBy { it.brand + "|" + it.model }
}
'''
if src.count(old)!=1:
    raise SystemExit(f"ALFA 3.47: expected one OCR matcher block, found {src.count(old)}")
src=src.replace(old,new,1)
main.write_text(src,encoding="utf-8")

build=app/"app/build.gradle.kts"
gradle=build.read_text(encoding="utf-8")
gradle,n1=re.subn(r"versionCode\s*=\s*77", "versionCode = 78", gradle, count=1)
gradle,n2=re.subn(r'versionName\s*=\s*"3\.46\.0-alpha"', 'versionName = "3.47.0-alpha"', gradle, count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.47: version metadata not found exactly once")
build.write_text(gradle,encoding="utf-8")
print("ALFA 3.47 OCR short-code matching applied; short codes require a matching manufacturer; version 78 / 3.47.0-alpha.")
