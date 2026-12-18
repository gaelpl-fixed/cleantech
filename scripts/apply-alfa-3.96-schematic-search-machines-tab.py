#!/usr/bin/env python3
from pathlib import Path
import re,sys
app=Path(sys.argv[1])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
s=main.read_text(encoding="utf-8")

# Reuse indexedDocumentsForMachine(context, machine), installed by the consolidated catalogue UI.
old_state='''    var selectedMachineId by remember { mutableStateOf(machineCatalog.firstOrNull()?.let { "\${it.brand.lowercase()}|\${it.model.lowercase()}" }.orEmpty()) }
    var title by remember { mutableStateOf("") }'''
new_state='''    var selectedMachineId by remember { mutableStateOf(machineCatalog.firstOrNull()?.let { "\${it.brand.lowercase()}|\${it.model.lowercase()}" }.orEmpty()) }
    var machineSearch by remember { mutableStateOf("") }
    val matchingMachines = remember(machineSearch, machineCatalog) {
        if (machineSearch.isBlank()) emptyList() else canonicalMachineCatalog(machineCatalog).filter {
            "\${it.brand} \${it.model}".contains(machineSearch.trim(), ignoreCase = true)
        }.take(30)
    }
    var title by remember { mutableStateOf("") }'''
if "var machineSearch by remember" not in s:
    if old_state not in s: raise SystemExit("ALFA 3.96: selected machine state anchor missing")
    s=s.replace(old_state,new_state,1)

old_dropdown='''        item {
            var expanded by remember { mutableStateOf(false) }
            ExposedDropdownMenuBox(expanded = expanded, onExpandedChange = { expanded = it }) {
                OutlinedTextField(value = machine?.let { "\${it.brand} \${it.model}" }.orEmpty(), onValueChange = {}, readOnly = true, label = { Text("Maszyna") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded) }, modifier = Modifier.fillMaxWidth().menuAnchor())
                ExposedDropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
                    canonicalMachineCatalog(machineCatalog).forEach { item -> DropdownMenuItem(text = { Text("\${item.brand} \${item.model}") }, onClick = { selectedMachineId = "\${item.brand.lowercase()}|\${item.model.lowercase()}"; selectedDiagramId = ""; expanded = false }) }
                }
            }
        }'''
new_dropdown='''        item {
            OutlinedTextField(value = machineSearch, onValueChange = { machineSearch = it }, modifier = Modifier.fillMaxWidth(), label = { Text("Wyszukaj model – pełna lub częściowa nazwa") }, leadingIcon = { Icon(Icons.Default.Search, null) }, singleLine = true)
        }
        if (machineSearch.isNotBlank()) {
            if (matchingMachines.isEmpty()) item { Text("Nie znaleziono modelu zawierającego: $machineSearch", style = MaterialTheme.typography.bodySmall) }
            items(matchingMachines, key = { "schematic-search-\${it.brand}-\${it.model}" }) { match ->
                Card(Modifier.fillMaxWidth().clickable {
                    selectedMachineId = "\${match.brand.lowercase()}|\${match.model.lowercase()}"
                    selectedDiagramId = ""
                    machineSearch = "\${match.brand} \${match.model}"
                }) {
                    ListItem(headlineContent = { Text("\${match.brand} \${match.model}") }, supportingContent = { Text("Wybierz, aby wyświetlić schematy") }, trailingContent = { Icon(Icons.Default.ChevronRight, null) })
                }
            }
        }
        item {
            var expanded by remember { mutableStateOf(false) }
            ExposedDropdownMenuBox(expanded = expanded, onExpandedChange = { expanded = it }) {
                OutlinedTextField(value = machine?.let { "\${it.brand} \${it.model}" }.orEmpty(), onValueChange = {}, readOnly = true, label = { Text("Wybrany model") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded) }, modifier = Modifier.fillMaxWidth().menuAnchor())
                ExposedDropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
                    canonicalMachineCatalog(machineCatalog).forEach { item -> DropdownMenuItem(text = { Text("\${item.brand} \${item.model}") }, onClick = { selectedMachineId = "\${item.brand.lowercase()}|\${item.model.lowercase()}"; selectedDiagramId = ""; machineSearch = "\${item.brand} \${item.model}"; expanded = false }) }
                }
            }
        }'''
if "Wyszukaj model – pełna lub częściowa nazwa" not in s:
    if old_dropdown not in s: raise SystemExit("ALFA 3.96: schematic machine dropdown anchor missing")
    s=s.replace(old_dropdown,new_dropdown,1)

caller='MachineDetailPage(Modifier.padding(padding), selected, partCatalog, compatibilityRows, onBack'
if caller not in s: raise SystemExit("ALFA 3.96: machine detail caller anchor missing")
s=s.replace(caller,'MachineDetailPage(Modifier.padding(padding), selected, partCatalog, compatibilityRows, dao, onBack',1)

old_sig='''private fun MachineDetailPage(modifier: Modifier, machine: Machine, partCatalog: List<Part>, compatibilityRows: List<CompatibilityEntity>, onBack: () -> Unit, onSelectPart: (Part) -> Unit) {
    val machineId = "\${machine.brand.lowercase()}|\${machine.model.lowercase()}"'''
new_sig='''private fun MachineDetailPage(modifier: Modifier, machine: Machine, partCatalog: List<Part>, compatibilityRows: List<CompatibilityEntity>, dao: CatalogDao, onBack: () -> Unit, onSelectPart: (Part) -> Unit) {
    val context = LocalContext.current
    val machineId = "\${machine.brand.lowercase()}|\${machine.model.lowercase()}"
    val indexedSchematicDocuments = remember(machineId) { indexedDocumentsForMachine(context, machine) }
    val savedMachineDiagrams by dao.observeTechnicalDiagrams().collectAsState(initial = emptyList())
    val machineDiagrams = savedMachineDiagrams.filter { sameDiagramMachineId(it.machineId, machineId) }'''
if "val indexedSchematicDocuments = remember(machineId)" not in s:
    if old_sig not in s: raise SystemExit("ALFA 3.96: machine detail signature anchor missing")
    s=s.replace(old_sig,new_sig,1)

old_insert='        item { Text("Katalog zespołów i powiązanych części", style = MaterialTheme.typography.titleLarge) }'
new_insert='''        item {
            Text("Schematy i dokumentacja techniczna", style = MaterialTheme.typography.titleLarge)
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    if (indexedSchematicDocuments.isEmpty() && machineDiagrams.isEmpty()) Text("Brak przypisanych dokumentów OEM i zapisanych schematów dla tego modelu.", style = MaterialTheme.typography.bodySmall)
                    if (indexedSchematicDocuments.isNotEmpty()) {
                        Text("Dokumenty z indeksu OEM: \${indexedSchematicDocuments.size}", style = MaterialTheme.typography.labelLarge)
                        indexedSchematicDocuments.forEach { document ->
                            TextButton(onClick = { runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(document.url))) } }, modifier = Modifier.fillMaxWidth()) { Text(document.title, maxLines = 2) }
                        }
                        Text("Dokumenty z indeksu otwierają źródło online; nie wszystkie są zapisane offline.", style = MaterialTheme.typography.bodySmall)
                    }
                    if (machineDiagrams.isNotEmpty()) {
                        Divider()
                        Text("Schematy zapisane w urządzeniu: \${machineDiagrams.size}", style = MaterialTheme.typography.labelLarge)
                        machineDiagrams.forEach { diagram ->
                            ListItem(headlineContent = { Text(diagram.title) }, supportingContent = { Text("\${diagram.assembly} • \${if (File(diagram.filePath).exists()) "plik lokalny" else "brak pliku lokalnego"}") }, leadingContent = { Icon(Icons.Default.AccountTree, null) })
                        }
                    }
                }
            }
        }
        item { Text("Katalog zespołów i powiązanych części", style = MaterialTheme.typography.titleLarge) }'''
if "Schematy i dokumentacja techniczna" not in s:
    if old_insert not in s: raise SystemExit("ALFA 3.96: machine detail schematic insertion anchor missing")
    s=s.replace(old_insert,new_insert,1)

build=app/"app/build.gradle.kts"
b=build.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*127","versionCode = 128",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"3.95.0-alpha"','versionName = "3.96.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit(f"ALFA 3.96: version anchors mismatch {n1}/{n2}")
main.write_text(s,encoding="utf-8")
build.write_text(b,encoding="utf-8")
print("ALFA 3.96 applied: partial/full model-name search in Schematics; indexed OEM and saved local diagrams in Machines detail; model identity/order preserved; version 128.")
