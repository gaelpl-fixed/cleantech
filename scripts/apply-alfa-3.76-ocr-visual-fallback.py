from pathlib import Path
import re, sys

app = Path(sys.argv[1])
main = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")

start = source.index("private fun balancedMachineCandidates(")
end = source.index("\n\nprivate fun officialDocumentsForMachine", start)
replacement = r'''private fun balancedMachineCandidates(
    catalog: List<Machine>,
    preferred: List<Machine>,
    limit: Int = 18
): List<Machine> {
    fun identity(machine: Machine) =
        normalizeIdentificationText(machine.brand).replace(" ", "") + "|" +
            normalizeIdentificationText(machine.model).replace(" ", "")

    val uniqueCatalog = catalog.distinctBy(::identity)
    val preferredIds = preferred.map(::identity).toSet()
    val rankedPreferred = preferred.distinctBy(::identity)
        .filter { candidate -> uniqueCatalog.any { identity(it) == identity(candidate) } }
    val remaining = uniqueCatalog.filter { identity(it) !in preferredIds }

    // Round-robin brands so one OCR alias cannot monopolize visual comparison.
    val byBrand = remaining.groupBy { normalizeIdentificationText(it.brand) }
        .toSortedMap()
        .mapValues { (_, machines) -> machines.sortedBy { normalizeIdentificationText(it.model) }.toMutableList() }
    val balanced = mutableListOf<Machine>()
    var index = 0
    while (byBrand.values.any { index < it.size }) {
        for (brand in byBrand.keys) {
            val rows = byBrand.getValue(brand)
            if (index < rows.size) balanced += rows[index]
        }
        index++
    }
    return (rankedPreferred + balanced).distinctBy(::identity).take(limit)
}'''
source = source[:start] + replacement + source[end:]

# OCR hits are suggestions, not proof: always run the visual web comparison.
block = re.compile(
    r'''(?ms)^\s*// An exact model hit on a nameplate is already stronger than a visual web search\.\s*
\s*// Do not launch network lookups/downloads for a confirmed OCR match \(e\.g\. NUC 244NX\)\.\s*
\s*if \(ocrMatches\.isNotEmpty\(\)\) \{.*?^\s*}\s*
\s*val exact =''')
source, count = block.subn(
    '''            // OCR candidates are suggestions, not verified identity. Always compare visual references,
            // including when OCR returned a candidate, to avoid a false-positive model lock.
            val exact =''',
    source, count=1
)
if count != 1:
    raise SystemExit(f"ALFA 3.76: OCR early-return block count={count}")

source = source.replace(
    '''            val visualCatalog = if (visualGroups.isEmpty()) machineCatalog
                else machineCatalog.filter { it.productGroup in visualGroups }
            val queryMachines = balancedMachineCandidates(visualCatalog, ocrMatches, 18)''',
    '''            // Keep the full manufacturer catalogue available. Visual family labels are weak hints
            // and must not hide OCR candidates or models from other manufacturers.
            val queryMachines = balancedMachineCandidates(machineCatalog, ocrMatches, 18)''',
    1
)
if "balancedMachineCandidates(machineCatalog, ocrMatches, 18)" not in source:
    raise SystemExit("ALFA 3.76: full-catalog candidate source not patched")
if "if (ocrMatches.isNotEmpty()) {" in source[source.find("LaunchedEffect(photoUri"):source.find("fun analyze(uri: Uri)")]:
    raise SystemExit("ALFA 3.76: OCR early return remains in auto-search effect")

main.write_text(source, encoding="utf-8")
build_path = app / "app/build.gradle.kts"
build = build_path.read_text(encoding="utf-8")
build, n1 = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 107", build, count=1)
build, n2 = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.76.0-alpha"', build, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit(f"ALFA 3.76: version metadata count code={n1} name={n2}")
build_path.write_text(build, encoding="utf-8")
print("ALFA 3.76 applied: OCR treated as candidate only; online visual comparison always runs; full catalogue and round-robin manufacturer candidates; version 107.")
