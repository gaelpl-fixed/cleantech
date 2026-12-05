from pathlib import Path
import re, sys

root = Path(sys.argv[1])
main = root / 'app/src/main/java/pl/cleantech/app/MainActivity.kt'
source = main.read_text(encoding='utf-8')

def replace_once(old: str, new: str, label: str):
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f'{label}: expected exactly one anchor, found {count}')
    source = source.replace(old, new, 1)

# Room may contain an older/partial catalog. Always merge persisted user data
# with current bundled catalogs instead of hiding bundled rows.
replace_once(
'''            val machineCatalog = if (machineRows.isEmpty()) machines + loadNumaticMachinesFromAssets(this@MainActivity) + loadExpandedManufacturerMachinesFromAssets(this@MainActivity) else machineRows.map { it.toModel() }''',
'''            val bundledMachineCatalog = remember {
                machines + loadNumaticMachinesFromAssets(this@MainActivity) + loadExpandedManufacturerMachinesFromAssets(this@MainActivity)
            }
            // Room is user-editable, but it must never suppress newer bundled OEM models.
            // Keep persisted rows first, then append any model missing from the database.
            val machineCatalog = (machineRows.map { it.toModel() } + bundledMachineCatalog)
                .distinctBy { "${it.brand.trim().lowercase()}|${it.model.trim().lowercase()}" }''',
'catalog merge'
)

anchor = '''@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun TechnicalDiagramsPage('''
helper = '''private fun sameDiagramMachineId(left: String, right: String): Boolean =
    left.lowercase().filter { it.isLetterOrDigit() } == right.lowercase().filter { it.isLetterOrDigit() }

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun TechnicalDiagramsPage('''
replace_once(anchor, helper, 'diagram ID helper')

replace_once(
'''        item {
            Text("Graficzny katalog schematów", style = MaterialTheme.typography.headlineSmall)
            Text("Możesz dodawać własne schematy oraz pobierać oficjalne dokumenty OEM dla obsługiwanych modeli. Dokumenty są przechowywane lokalnie.", style = MaterialTheme.typography.bodySmall)
        }
        item {
            var expanded by remember { mutableStateOf(false) }
            ExposedDropdownMenuBox(expanded = expanded, onExpandedChange = { expanded = it }) {''',
'''        item {
            Text("Graficzny katalog schematów", style = MaterialTheme.typography.headlineSmall)
            Text("Możesz dodawać własne schematy oraz pobierać oficjalne dokumenty OEM dla obsługiwanych modeli. Dokumenty są przechowywane lokalnie.", style = MaterialTheme.typography.bodySmall)
        }
        item {
            OutlinedButton(
                onClick = { selectedMachineId = "numatic|nuc 244nx"; selectedDiagramId = "" },
                modifier = Modifier.fillMaxWidth()
            ) { Text("Pokaż dokumentację Numatic NUC 244NX") }
        }
        item {
            var expanded by remember { mutableStateOf(false) }
            ExposedDropdownMenuBox(expanded = expanded, onExpandedChange = { expanded = it }) {''',
'NUC quick selector'
)

replace_once(
'''        if (selectedMachineId == "numatic|nuc 244nx") {''',
'''        if (sameDiagramMachineId(selectedMachineId, "numatic|nuc 244nx")) {''',
'NUC diagram condition'
)

replace_once(
'''                        Text("Pakiet obejmuje oficjalny rysunek rozstrzelony, szczegółowy diagram z lipca 2024 oraz rysunek ogólny z lutego 2024. PDF-y będą dostępne lokalnie także bez internetu.", style = MaterialTheme.typography.bodySmall)
                        Button(''',
'''                        Text("Dokumenty producenta. Otwórz wybrany rysunek online albo pobierz cały pakiet do pamięci telefonu, aby korzystać z niego offline.", style = MaterialTheme.typography.bodySmall)
                        nuc244NxOfficialDiagrams.forEach { resource ->
                            TextButton(
                                onClick = {
                                    runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(resource.url))) }
                                        .onFailure { officialDiagramStatus = "Nie można otworzyć dokumentu: ${it.localizedMessage ?: "błąd"}" }
                                },
                                modifier = Modifier.fillMaxWidth()
                            ) { Text(resource.title) }
                        }
                        Button(''',
'NUC direct document links'
)

replace_once(
'''        items(diagrams.filter { it.machineId == selectedMachineId }) { diagram ->''',
'''        items(diagrams.filter { sameDiagramMachineId(it.machineId, selectedMachineId) }) { diagram ->''',
'legacy diagram filter'
)

# Previously, model-specific online image retrieval ran only when OCR had
# already found a model. Use visual-family candidates as retrieval hints when OCR is blank.
replace_once(
'''            val catalogCandidates = ocrMatches.take(4).flatMap { machine ->''',
'''            val queryMachines = if (ocrMatches.isNotEmpty()) ocrMatches.take(4)
                else machineCatalog.filter { it.productGroup in visualGroups }.take(4)
            val catalogCandidates = queryMachines.flatMap { machine ->''',
'visual fallback candidate source'
)
replace_once(
'''                for (machine in ocrMatches.take(3)) {''',
'''                for (machine in queryMachines.take(4)) {''',
'visual fallback reference prompts'
)

main.write_text(source, encoding='utf-8')

build = root / 'app/build.gradle.kts'
config = build.read_text(encoding='utf-8')
config, a = re.subn(r'versionCode\s*=\s*\d+', 'versionCode = 58', config, count=1)
config, b = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.27.0-alpha"', config, count=1)
if a != 1 or b != 1:
    raise SystemExit(f'Could not update ALFA 3.27 metadata (code={a}, name={b})')
build.write_text(config, encoding='utf-8')
print('Applied ALFA 3.27 catalog merge, NUC 244NX diagram access and OCR-independent visual-family retrieval.')
