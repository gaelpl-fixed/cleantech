from pathlib import Path
import re,sys
root=Path(sys.argv[1])
p=root/'app/src/main/java/pl/cleantech/app/MainActivity.kt'
s=p.read_text()
a=s.index('private fun findOcrMachineMatches(')
b=s.index('\nprivate data class OcrPlateFields',a)
fn=r'''private fun compactOcrModelCode(value: String): String =
    normalizeIdentificationText(value).replace(Regex("[^A-Z0-9]"), "")
private fun containsOcrModelAlias(text: String, alias: String): Boolean {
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
s=s[:a]+fn+s[b:]
s=s.replace('add("TASKI scrubber dryer floor cleaning machine")','add("commercial floor scrubber cleaning machine identification")')
s=s.replace('else "TASKI scrubber dryer floor cleaning machine"','else "commercial floor scrubber cleaning machine"')
f=s.index('private fun MachineIdentificationPage(')
anchor='    var statusMessage by remember { mutableStateOf("") }'
i=s.find(anchor,f)
if i<0: raise SystemExit('state missing')
s=s[:i]+s[i:].replace(anchor,anchor+'\n    var showAdvancedTools by remember { mutableStateOf(false) }',1)
mark='    LazyColumn(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {'
i=s.find(mark,f)
if i<0: raise SystemExit('scan list missing')
ui=r'''    if (!showAdvancedTools) {
        LazyColumn(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            item {
                Text("Rozpoznaj maszynę", style = MaterialTheme.typography.headlineSmall)
                Text("Zrób zdjęcie całej maszyny lub tabliczki znamionowej. Sprawdzimy oznaczenia i katalog.", style = MaterialTheme.typography.bodyMedium)
            }
            item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                        Text("1. Dodaj zdjęcie", style = MaterialTheme.typography.titleMedium)
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                            Button(onClick = {
                                try { val u=createMachinePhotoUri(context); photoUri=u; cameraLauncher.launch(u) }
                                catch(e: Exception) { ocrStatus="Błąd aparatu: " + (e.localizedMessage ?: "nieznany") }
                            }, modifier = Modifier.weight(1f)) { Icon(Icons.Default.CameraAlt,null); Text("Aparat") }
                            OutlinedButton(onClick={galleryLauncher.launch("image/*")}, modifier=Modifier.weight(1f)) {
                                Icon(Icons.Default.PhotoLibrary,null); Text("Galeria")
                            }
                        }
                        Text("Najlepszy wynik daje ostre zdjęcie tabliczki znamionowej.", style=MaterialTheme.typography.bodySmall)
                    }
                }
            }
            if(preview!=null) item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(10.dp), verticalArrangement=Arrangement.spacedBy(8.dp)) {
                        Image(bitmap=preview.asImageBitmap(), contentDescription="Zdjęcie maszyny",
                            modifier=Modifier.fillMaxWidth().heightIn(max=250.dp), contentScale=ContentScale.Fit)
                        Button(enabled=!processing, onClick={photoUri?.let{analyze(it)}}, modifier=Modifier.fillMaxWidth()) {
                            Text(if(processing) "Analizuję…" else "Analizuj ponownie")
                        }
                    }
                }
            }
            item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(14.dp), verticalArrangement=Arrangement.spacedBy(7.dp)) {
                        Text("2. Wynik", style=MaterialTheme.typography.titleMedium)
                        if(processing) LinearProgressIndicator(Modifier.fillMaxWidth())
                        Text(ocrStatus)
                        Text(labelStatus, style=MaterialTheme.typography.bodySmall)
                        if(ocrManufacturer.isNotBlank()) Text("Producent: " + ocrManufacturer)
                        if(ocrModel.isNotBlank()) Text("Model: " + ocrModel, style=MaterialTheme.typography.titleLarge)
                        if(ocrSerialNumber.isNotBlank()) Text("Numer seryjny: " + ocrSerialNumber)
                        ocrMatches.take(5).forEach { m ->
                            OutlinedButton(onClick={onSelectMachine(m)}, modifier=Modifier.fillMaxWidth()) {
                                Text(m.brand + " " + m.model, modifier=Modifier.weight(1f))
                                Icon(Icons.Default.ChevronRight,null)
                            }
                        }
                        if(photoUri!=null && !processing && ocrMatches.isEmpty())
                            Text("Nie potwierdzono modelu. Obecny ML Kit rozpoznaje ogólne cechy, a nie konkretne modele. Bez czytelnej tabliczki lub zapisanych zdjęć referencyjnych nie można wiarygodnie wskazać NUC 244NX tylko po wyglądzie.", style=MaterialTheme.typography.bodySmall)
                        if(visualGroups.isNotEmpty()) Text("Rodzina: " + visualGroups.joinToString(", "))
                    }
                }
            }
            item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(14.dp), verticalArrangement=Arrangement.spacedBy(8.dp)) {
                        Text("3. Wyszukaj w katalogu", style=MaterialTheme.typography.titleMedium)
                        OutlinedTextField(catalogSearch,{catalogSearch=it},Modifier.fillMaxWidth(),
                            label={Text("Producent lub model")},singleLine=true)
                        manualMatches.take(8).forEach { m ->
                            TextButton(onClick={onSelectMachine(m)},modifier=Modifier.fillMaxWidth()) {
                                Text(m.brand + " " + m.model,modifier=Modifier.weight(1f))
                                Icon(Icons.Default.ChevronRight,null)
                            }
                        }
                    }
                }
            }
            item { OutlinedButton(onClick={showAdvancedTools=true},modifier=Modifier.fillMaxWidth()) {
                Icon(Icons.Default.Tune,null); Text("Narzędzia zaawansowane")
            } }
        }
    } else {
'''
s=s[:i]+ui+s[i:]
j=s.find(mark,i+len(ui))
if j<0: raise SystemExit('advanced list missing')
s=s[:j]+s[j:].replace(mark,mark+'\n        item { OutlinedButton(onClick={showAdvancedTools=false},modifier=Modifier.fillMaxWidth()){Icon(Icons.Default.ArrowBack,null);Text("Wróć do prostego skanowania")} }',1)
end='\n}\n\n@Composable\nprivate fun MachineEditorDialog'
if end not in s: raise SystemExit('end missing')
s=s.replace(end,'\n    }'+end,1)
build=root/'app/build.gradle.kts'
g=build.read_text()
g,n1=re.subn(r'versionCode\s*=\s*\d+','versionCode = 51',g,count=1)
g,n2=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.20.0-alpha"',g,count=1)
if n1!=1 or n2!=1: raise SystemExit('version missing')
p.write_text(s); build.write_text(g)
print('ALFA 3.20 scan UX and OCR model-code matching applied')
