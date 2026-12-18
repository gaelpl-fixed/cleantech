#!/usr/bin/env python3
from pathlib import Path
import re,sys
app=Path(sys.argv[1])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
s=main.read_text(encoding="utf-8")

# Reuse indexedDocumentsForMachine from the existing shared schematic index loader.

# Search by partial or full manufacturer/model name in Schematics.
old='''    var selectedMachineId by remember { mutableStateOf(machineCatalog.firstOrNull()?.let { "${it.brand.lowercase()}|${it.model.lowercase()}" }.orEmpty()) }
    var machineSearch by remember { mutableStateOf("") }
    val matchingMachines = remember(machineSearch, machineCatalog) {
        if (machineSearch.isBlank()) emptyList() else canonicalMachineCatalog(machineCatalog).filter {
            "${it.brand} ${it.model}".contains(machineSearch.trim(), ignoreCase = true)
        }.take(30)
    }
    var title by remember { mutableStateOf("") }'''
new='''    var selectedMachineId by remember { mutableStateOf(machineCatalog.firstOrNull()?.let { "${it.brand.lowercase()}|${it.model.lowercase()}" }.orEmpty()) }
    var machineSearch by remember { mutableStateOf("") }
    val matchingMachines = remember(machineSearch, machineCatalog) {
        if (machineSearch.isBlank()) emptyList() else machineCatalog.filter {
            "${it.brand} ${it.model}".contains(machineSearch.trim(), ignoreCase = true)
        }.take(30)
    }
    var title by remember { mutableStateOf("") }'''
if old not in s: raise SystemExit("schematics selected machine state anchor missing")
s=s.replace(old,new,1)

old='''        item {
            OutlinedTextField(value = machineSearch, onValueChange = { machineSearch = it }, modifier = Modifier.fillMaxWidth(), label = { Text("Wyszukaj model – pełna lub częściowa nazwa") }, leadingIcon = { Icon(Icons.Default.Search, null) }, singleLine = true)
        }
        if (machineSearch.isNotBlank()) {
            if (matchingMachines.isEmpty()) item { Text("Nie znaleziono modelu zawierającego: $machineSearch", style = MaterialTheme.typography.bodySmall) }
            items(matchingMachines, key = { "schematic-search-${it.brand}-${it.model}" }) { match ->
                Card(Modifier.fillMaxWidth().clickable {
                    selectedMachineId = "${match.brand.lowercase()}|${match.model.lowercase()}"
                    selectedDiagramId = ""
                    machineSearch = "${match.brand} ${match.model}"
                }) {
                    ListItem(headlineContent = { Text("${match.brand} ${match.model}") }, supportingContent = { Text("Wybierz, aby wyświetlić schematy") }, trailingContent = { Icon(Icons.Default.ChevronRight, null) })
                }
            }
        }
        item {
            var expanded by remember { mutableStateOf(false) }
            ExposedDropdownMenuBox(expanded = expanded, onExpandedChange = { expanded = it }) {
                OutlinedTextField(value = machine?.let { "${it.brand} ${it.model}" }.orEmpty(), onValueChange = {}, readOnly = true, label = { Text("Wybrany model") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded) }, modifier = Modifier.fillMaxWidth().menuAnchor())
                ExposedDropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
                    canonicalMachineCatalog(machineCatalog).forEach { item -> DropdownMenuItem(text = { Text("${item.brand} ${item.model}") }, onClick = { selectedMachineId = "${item.brand.lowercase()}|${item.model.lowercase()}"; selectedDiagramId = ""; machineSearch = "${item.brand} ${item.model}"; expanded = false }) }
                }
            }
        }'''
new='''        item {
            OutlinedTextField(
                value = machineSearch,
                onValueChange = { machineSearch = it },
                modifier = Modifier.fillMaxWidth(),
                label = { Text("Wyszukaj model – pełna lub częściowa nazwa") },
                leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },
                singleLine = true
            )
        }
        if (machineSearch.isNotBlank()) {
            if (matchingMachines.isEmpty()) item { Text("Nie znaleziono modelu zawierającego: $machineSearch", style = MaterialTheme.typography.bodySmall) }
            items(matchingMachines, key = { "schematic-search-${it.brand}-${it.model}" }) { match ->
                Card(Modifier.fillMaxWidth().clickable {
                    selectedMachineId = "${match.brand.lowercase()}|${match.model.lowercase()}"
                    selectedDiagramId = ""
                    machineSearch = "${match.brand} ${match.model}"
                }) {
                    ListItem(
                        headlineContent = { Text("${match.brand} ${match.model}") },
                        supportingContent = { Text("Wybierz, aby wyświetlić powiązane schematy") },
                        trailingContent = { Icon(Icons.Default.ChevronRight, contentDescription = null) }
                    )
                }
            }
        }
        item {
            var expanded by remember { mutableStateOf(false) }
            ExposedDropdownMenuBox(expanded = expanded, onExpandedChange = { expanded = it }) {
                OutlinedTextField(value = machine?.let { "${it.brand} ${it.model}" }.orEmpty(), onValueChange = {}, readOnly = true, label = { Text("Wybrany model") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded) }, modifier = Modifier.fillMaxWidth().menuAnchor())
                ExposedDropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
                    machineCatalog.forEach { item -> DropdownMenuItem(text = { Text("${item.brand} ${item.model}") }, onClick = { selectedMachineId = "${item.brand.lowercase()}|${item.model.lowercase()}"; selectedDiagramId = ""; machineSearch = "${item.brand} ${item.model}"; expanded = false }) }
                }
            }
        }'''
if old not in s: raise SystemExit("schematics dropdown block anchor missing")
s=s.replace(old,new,1)

# Make OEM index documents visible generically in Schematics, not only special-case Numatic.
old='''        if (machine != null) {
            item {
                OutlinedButton(onClick = {
                    val query = machine.brand + " " + machine.model + " official service manual exploded parts diagram wiring schematic"
                    val url = "https://www.google.com/search?q=" + java.net.URLEncoder.encode(query, "UTF-8")
                    runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) }
                }, modifier = Modifier.fillMaxWidth()) { Text("Szukaj oficjalnych schematów i części OEM dla tego modelu") }
            }
        }'''
new='''        if (machine != null) {
            val indexedDocuments = remember(selectedMachineId, machineCatalog) { schematicDocumentsForMachine(context, machine) }
            item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                        Text("Dokumentacja i schematy OEM", style = MaterialTheme.typography.titleMedium)
                        if (indexedDocuments.isEmpty()) {
                            Text("Brak bezpośredniego dokumentu OEM w indeksie dla tego modelu. Możesz wyszukać dokumentację producenta.", style = MaterialTheme.typography.bodySmall)
                        } else {
                            Text("Dokumenty dostępne online: ${indexedDocuments.size}. Sam wpis w indeksie nie oznacza pobrania pliku do trybu offline.", style = MaterialTheme.typography.bodySmall)
                            indexedDocuments.forEach { document ->
                                TextButton(onClick = {
                                    runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(document.url))) }
                                        .onFailure { status = "Nie można otworzyć dokumentu: ${it.localizedMessage ?: "błąd"}" }
                                }, modifier = Modifier.fillMaxWidth()) { Text(document.title, maxLines = 2) }
                            }
                        }
                    }
                }
            }
            item {
                OutlinedButton(onClick = {
                    val query = machine.brand + " " + machine.model + " official service manual exploded parts diagram wiring schematic"
                    val url = "https://www.google.com/search?q=" + java.net.URLEncoder.encode(query, "UTF-8")
                    runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) }
                }, modifier = Modifier.fillMaxWidth()) { Text("Szukaj dodatkowych schematów OEM dla tego modelu") }
            }
        }'''
if old not in s: raise SystemExit("generic schematic documents UI anchor missing")
s=s.replace(old,new,1)

# Expose same document index from the Machines > machine detail screen.
old='''"Maszyny" -> {
                    val selected = selectedMachine
                    if (selected == null) {
                        MachinesPage(Modifier.padding(padding), machineCatalog, search, { search = it }, type, { type = it }, brand, { brand = it }, productGroup, { productGroup = it }, { selectedMachine = it })
                    } else {
                        MachineDetailPage(Modifier.padding(padding), selected, partCatalog, compatibilityRows, dao, onBack = { selectedMachine = null }, onSelectPart = { selectedPart = it; page = "Części" })
                    }
                }'''
new='''"Maszyny" -> {
                    val selected = selectedMachine
                    if (selected == null) {
                        MachinesPage(Modifier.padding(padding), machineCatalog, search, { search = it }, type, { type = it }, brand, { brand = it }, productGroup, { onProductGroup(it) }, { selectedMachine = it })
                    } else {
                        MachineDetailPage(Modifier.padding(padding), selected, partCatalog, compatibilityRows, dao, onBack = { selectedMachine = null }, onSelectPart = { selectedPart = it; page = "Części" })
                    }
                }'''
# Avoid replacing accidental malformed lambda: exact original has onProductGroup? verify signature call in source
# Do a safer focused replace only MachineDetailPage call.
if "MachineDetailPage(Modifier.padding(padding), selected, partCatalog, compatibilityRows, onBack" not in s:
    raise SystemExit("MachineDetailPage caller anchor missing")
s=s.replace("MachineDetailPage(Modifier.padding(padding), selected, partCatalog, compatibilityRows, onBack", "MachineDetailPage(Modifier.padding(padding), selected, partCatalog, compatibilityRows, dao, onBack",1)

old='''private fun MachineDetailPage(modifier: Modifier, machine: Machine, partCatalog: List<Part>, compatibilityRows: List<CompatibilityEntity>, dao: CatalogDao, onBack: () -> Unit, onSelectPart: (Part) -> Unit) {
    val context = LocalContext.current
    val machineId = "${machine.brand.lowercase()}|${machine.model.lowercase()}"
    val indexedSchematicDocuments = remember(machineId) { indexedDocumentsForMachine(context, machine) }
    val savedMachineDiagrams by dao.observeTechnicalDiagrams().collectAsState(initial = emptyList())
    val machineDiagrams = savedMachineDiagrams.filter { sameDiagramMachineId(it.machineId, machineId) }'''
new='''private fun MachineDetailPage(modifier: Modifier, machine: Machine, partCatalog: List<Part>, compatibilityRows: List<CompatibilityEntity>, dao: CatalogDao, onBack: () -> Unit, onSelectPart: (Part) -> Unit) {
    val context = LocalContext.current
    val machineId = "${machine.brand.lowercase()}|${machine.model.lowercase()}"
    val indexedSchematicDocuments = remember(machineId) { schematicDocumentsForMachine(context, machine) }
    val savedMachineDiagrams by dao.observeTechnicalDiagrams().collectAsState(initial = emptyList())
    val machineDiagrams = savedMachineDiagrams.filter { sameDiagramMachineId(it.machineId, machineId) }'''
if old not in s: raise SystemExit("MachineDetailPage signature anchor missing")
s=s.replace(old,new,1)

old='''        item {
            Text("Schematy i dokumentacja techniczna", style = MaterialTheme.typography.titleLarge)
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    if (indexedSchematicDocuments.isEmpty() && machineDiagrams.isEmpty()) Text("Brak przypisanych dokumentów OEM i zapisanych schematów dla tego modelu.", style = MaterialTheme.typography.bodySmall)
                    if (indexedSchematicDocuments.isNotEmpty()) {
                        Text("Dokumenty z indeksu OEM: ${indexedSchematicDocuments.size}", style = MaterialTheme.typography.labelLarge)
                        indexedSchematicDocuments.forEach { document ->
                            TextButton(onClick = { runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(document.url))) } }, modifier = Modifier.fillMaxWidth()) { Text(document.title, maxLines = 2) }
                        }
                        Text("Dokumenty z indeksu otwierają źródło online; nie wszystkie są zapisane offline.", style = MaterialTheme.typography.bodySmall)
                    }
                    if (machineDiagrams.isNotEmpty()) {
                        Divider()
                        Text("Schematy zapisane w urządzeniu: ${machineDiagrams.size}", style = MaterialTheme.typography.labelLarge)
                        machineDiagrams.forEach { diagram ->
                            ListItem(headlineContent = { Text(diagram.title) }, supportingContent = { Text("${diagram.assembly} • ${if (File(diagram.filePath).exists()) "plik lokalny" else "brak pliku lokalnego"}") }, leadingContent = { Icon(Icons.Default.AccountTree, null) })
                        }
                    }
                }
            }
        }
        item { Text("Katalog zespołów i powiązanych części", style = MaterialTheme.typography.titleLarge) }'''
new='''        item {
            Text("Schematy i dokumentacja techniczna", style = MaterialTheme.typography.titleLarge)
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    if (indexedSchematicDocuments.isEmpty() && machineDiagrams.isEmpty()) {
                        Text("Brak przypisanych dokumentów OEM i zapisanych schematów dla tego modelu.", style = MaterialTheme.typography.bodySmall)
                    }
                    if (indexedSchematicDocuments.isNotEmpty()) {
                        Text("Dokumenty z indeksu OEM: ${indexedSchematicDocuments.size}", style = MaterialTheme.typography.labelLarge)
                        indexedSchematicDocuments.forEach { document ->
                            TextButton(onClick = {
                                runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(document.url))) }
                            }, modifier = Modifier.fillMaxWidth()) { Text(document.title, maxLines = 2) }
                        }
                        Text("Dokumenty z indeksu otwierają źródło online; nie wszystkie są zapisane offline.", style = MaterialTheme.typography.bodySmall)
                    }
                    if (machineDiagrams.isNotEmpty()) {
                        Divider()
                        Text("Schematy zapisane w urządzeniu: ${machineDiagrams.size}", style = MaterialTheme.typography.labelLarge)
                        machineDiagrams.forEach { diagram ->
                            ListItem(
                                headlineContent = { Text(diagram.title) },
                                supportingContent = { Text("${diagram.assembly} • ${if (File(diagram.filePath).exists()) "plik lokalny" else "brak pliku lokalnego"}") },
                                leadingContent = { Icon(Icons.Default.AccountTree, contentDescription = null) }
                            )
                        }
                    }
                }
            }
        }
        item { Text("Katalog zespołów i powiązanych części", style = MaterialTheme.typography.titleLarge) }'''
if old not in s: raise SystemExit("machine detail schematic insertion anchor missing")
s=s.replace(old,new,1)

main.write_text(s,encoding="utf-8")
build=app/"app/build.gradle.kts"; b=build.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*127","versionCode = 128",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"3.95.0-alpha"','versionName = "3.96.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit(f"version anchors mismatch {n1}/{n2}")
build.write_text(b,encoding="utf-8")
print("ALFA 3.96 applied: partial/full machine-name search in Schematics; OEM and saved local diagrams shown in Machines detail; shared canonical model identity; version 128.")
