from pathlib import Path
import re, sys

root = Path(sys.argv[1])
main = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")

if "private data class WebMachineCandidate" not in source:
    start = source.index("private fun normalizeIdentificationText(value: String): String =")
    end = source.index("\n\n", start)
    helpers = r'''

/** Ranking evidence from Google's web index; this is not a probability. */
private data class WebMachineCandidate(
    val machine: Machine, val score: Int, val evidence: String
)

private fun machineBrandSearchAliases(brand: String): List<String> = when (normalizeIdentificationText(brand)) {
    "KARCHER", "KAERCHER" -> listOf("Kärcher", "Karcher", "Kaercher")
    "NILFISK" -> listOf("Nilfisk", "Nilfisk Advance", "Nilfisk-Advance")
    "NUMATIC" -> listOf("Numatic", "Numatic International")
    "HAKO" -> listOf("Hako", "Hako GmbH")
    "TASKI" -> listOf("TASKI", "Diversey TASKI")
    "TENNANT" -> listOf("Tennant", "Tennant Company")
    "FIMAP" -> listOf("Fimap")
    "COMAC" -> listOf("Comac")
    "IPC" -> listOf("IPC", "IPC Gansow")
    else -> listOf(brand)
}

private fun machineModelSearchAliases(machine: Machine): List<String> {
    val raw = machine.model.trim()
    return listOf(raw, raw.replace(Regex("[._-]+"), " "), raw.replace(Regex("[\\s._-]+"), ""))
        .map { normalizeIdentificationText(it) }.filter { it.length >= 3 }.distinct()
}

private fun officialMachineDomains(brand: String): List<String> = when (normalizeIdentificationText(brand)) {
    "KARCHER", "KAERCHER" -> listOf("kaercher.com", "karcher.com")
    "NILFISK" -> listOf("nilfisk.com")
    "NUMATIC" -> listOf("numatic.com", "numatic.co.uk")
    "HAKO" -> listOf("hako.com", "hako.de")
    "TASKI" -> listOf("taski.com", "diversey.com")
    "TENNANT" -> listOf("tennantco.com")
    "FIMAP" -> listOf("fimap.com")
    "COMAC" -> listOf("comac.it")
    "IPC" -> listOf("ipcgansow.com", "ipcworldwide.com")
    else -> emptyList()
}

/** Exact model mention carries most weight; brand and official domain add context. */
private fun rankGoogleWebMachineCandidates(
    result: GoogleWebDetectionResult, catalog: List<Machine>
): List<WebMachineCandidate> {
    val text = normalizeIdentificationText(
        (result.bestGuessLabels + result.webEntities + result.matchingPages.map { it.first }).joinToString(" ")
    )
    val urlText = normalizeIdentificationText(result.matchingPages.joinToString(" ") { it.second })
    val hosts = result.matchingPages.mapNotNull { (_, url) -> Uri.parse(url).host?.lowercase() }
    return catalog.mapNotNull { machine ->
        val modelHit = machineModelSearchAliases(machine).any {
            containsOcrPhrase(text, it) || containsOcrPhrase(urlText, it)
        }
        val brandHit = machineBrandSearchAliases(machine.brand).any { containsOcrPhrase(text, it) }
        val officialHit = brandHit && officialMachineDomains(machine.brand).any { domain ->
            hosts.any { it == domain || it.endsWith(".$domain") }
        }
        if (!modelHit && !brandHit) return@mapNotNull null
        val score = ((if (modelHit) 65 else 0) + (if (brandHit) 20 else 0) + (if (officialHit) 15 else 0)).coerceAtMost(100)
        val evidence = buildList {
            if (modelHit) add("wzmianka o modelu")
            if (brandHit) add("wzmianka o marce")
            if (officialHit) add("domena producenta")
        }.joinToString(" + ")
        WebMachineCandidate(machine, score, evidence)
    }.sortedWith(compareByDescending<WebMachineCandidate> { it.score }
        .thenBy { it.machine.brand }.thenBy { it.machine.model })
        .distinctBy { "@@{it.machine.brand}|@@{it.machine.model}".replace("@@", "$") }.take(8)
}
'''.replace("@@", "$")
    source = source[:end] + helpers + source[end:]

start = source.find("                        val webSignal = normalizeIdentificationText(")
if start < 0:
    raise SystemExit("Google web candidate ranking block not found")
end = source.find("                        if (result.bestGuessLabels.isNotEmpty())", start)
if end < 0:
    raise SystemExit("Google web result rendering block not found")
source = source[:start] + "                        val webCandidates = rankGoogleWebMachineCandidates(result, machineCatalog)\n" + source[end:]

loop_start = source.find("                            webCandidates.forEach {")
if loop_start < 0:
    raise SystemExit("Google candidate UI loop not found")
loop_end = source.find("\n                            }", source.find("\n                                }", loop_start) + 1)
if loop_end < 0:
    raise SystemExit("Google candidate UI loop end not found")
loop_end += len("\n                            }")
new_loop = '''                            webCandidates.forEach { candidate ->
                                TextButton(onClick = { onSelectMachine(candidate.machine) }) {
                                    Text("@@{candidate.machine.brand} @@{candidate.machine.model} • @@{candidate.evidence} • sygnał @@{candidate.score}/100")
                                }
                            }'''.replace("@@", "$")
source = source[:loop_start] + new_loop + source[loop_end:]
main.write_text(source, encoding="utf-8")

build = root / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config = re.sub(r"versionCode\s*=\s*\d+", "versionCode = 41", config)
config = re.sub(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.10.0-alpha"', config)
build.write_text(config, encoding="utf-8")
print("Applied ALFA 3.10 evidence-weighted Google Web Detection ranking.")
