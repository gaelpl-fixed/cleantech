from pathlib import Path
import json, re, sys
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); data=repo/"data"; assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
num_path=data/"numatic_models.json"; exp_path=data/"expanded_manufacturer_models.json"; parts_path=data/"machine_parts_index.json"; sch_path=data/"machine_schematic_index.json"
num=read(num_path); exp=read(exp_path); parts=read(parts_path); sch=read(sch_path)
nuc=next((m for m in num["models"] if m.get("brand","").lower()=="numatic" and re.sub(r"\s+","",m.get("model","")).lower()=="nuc244nx"),None)
rc=next((m for m in num["models"] if m.get("brand","").lower()=="numatic" and re.sub(r"[\s-]+","",m.get("model","")).lower() in ("244nxrc","nuc244nxrc")),None)
if nuc is None or rc is None: raise SystemExit("ALFA 3.60: standard NUC and RC must exist separately")
nuc["model"]="NUC 244NX"; nuc["aliases"]=["NUC244NX","NUC 244 NX","NUC-244NX","244NX","244 NX"]
nuc["official_documents"]=[
 {"title":"Numatic NUC 244NX – EXP-001060 exploded drawing","assembly":"Oficjalny rysunek rozstrzelony części; wersja standardowa","url":"https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf","document_type":"manufacturer_exploded_parts_pdf"},
 {"title":"Numatic NUC 244NX – detailed exploded diagram, August 2024","assembly":"DRW-35252, DRW-31385 oraz powiązane zespoły; potwierdź rewizję i numer seryjny","url":"https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Aug-2024.pdf","document_type":"manufacturer_parts_manual_pdf"},
 {"title":"Numatic NUC 244NX – detailed exploded diagram, February 2024","assembly":"Rysunki rozstrzelone i lista części; starsza rewizja do porównania","url":"https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Feb-2024.pdf","document_type":"manufacturer_parts_manual_pdf"}]
nuc["schematic_search_terms"]=list(dict.fromkeys(nuc.get("schematic_search_terms",[])+["Numatic NUC 244NX EXP-001060 exploded drawing","Numatic NUC 244NX DRW-35252 general exploded drawing","Numatic NUC 244NX DRW-31385 mid section exploded drawing","Numatic NUC 244NX DRW-35076 handle assembly exploded drawing","Numatic NUC 244NX DRW-34941 wiring diagram"]))
rc["model"]="244NX-RC"; rc["aliases"]=["NUC244NX-RC","NUC 244NX RC","244 NX RC","244NX RC"]
rc["official_documents"]=[{"title":"Numatic NUC244NX-RC – osobny pakiet dokumentacji producenta","assembly":"Dokumentacja i interaktywny wykaz części wersji RC; nie stosować do standardowego NUC 244NX","url":"https://numaticsupport.com/technical-documents/nuc244nx-rc/","document_type":"manufacturer_support"}]
sc650=next((m for m in exp["models"] if m.get("brand","").lower()=="nilfisk" and m.get("model","").lower()=="sc650"),None)
if sc650 is None:
 sc650={"brand":"Nilfisk","model":"SC650","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["SC650 66D","SC650 71D","SC650 85D","SC650 71C"],"visual_search_terms":["Nilfisk SC650 66D floor scrubber","Nilfisk SC650 walk behind scrubber"],"reference_image_queries":[{"view":"front","query":"Nilfisk SC650 floor scrubber front view"},{"view":"rear","query":"Nilfisk SC650 floor scrubber rear view"},{"view":"nameplate","query":"Nilfisk SC650 model serial number rating plate"}],"technical_document_search":"Nilfisk SC650 official parts list exploded diagrams 55943386","data_status":"Model SC650 oddzielony od SC6500; oficjalny wykaz części obejmuje warianty 66D, 71D, 85D i 71C. Potwierdź wariant i numer seryjny.","catalog_identity":"nilfisk-sc650","schematic_search_terms":["Nilfisk SC650 55943386 official exploded parts diagram","Nilfisk SC650 brush system exploded view","Nilfisk SC650 squeegee blade exploded drawing","Nilfisk SC650 electrical parts list"],"parts_search_terms":["Nilfisk SC650 55943386 OEM parts list","Nilfisk SC650 brush motor squeegee battery OEM parts"],"official_documents":[]}
 exp["models"].append(sc650)
docs={
 ("Tennant","T350"):[{"title":"Tennant T350 – official parts manual 9016437","assembly":"Pełny katalog części i rysunki rozstrzelone zespołów; rewizja dokumentu 2-2023","url":"https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20stand-on/T350/operator-parts-manual/9016437.pdf","document_type":"manufacturer_parts_manual_pdf"}],
 ("Nilfisk","SC650"):[{"title":"Nilfisk SC650 – official parts list brochure 55943386","assembly":"Rysunki rozstrzelone: zespoły ogólne, szczotki, ssawa i części; warianty 66D, 71D, 85D, 71C","url":"https://www.nilfisk.com/media/vzgnwqp0/en-uk-sc650-parts-list-brochure.pdf","document_type":"manufacturer_parts_manual_pdf"}],
 ("Hako","Scrubmaster B45"):[{"title":"Hako – oficjalny portal pobierania dokumentacji","assembly":"Portal producenta; dobierz dokument do wariantu B45, CL/CLH i numeru seryjnego","url":"https://www.hako.com/services/downloads","document_type":"manufacturer_download_portal"}],
 ("Kärcher","B 40 RS"):[{"title":"Kärcher – oficjalny portal instrukcji i dokumentacji","assembly":"Wyszukaj dokładny wariant B 40 RS i numer urządzenia; brak potwierdzonego bezpośredniego PDF exploded dla tego wpisu","url":"https://www.kaercher.com/int/support/service/downloads/operating-manuals.html","document_type":"manufacturer_download_portal"}]}
for m in exp["models"]:
 if m.get("brand")=="Kärcher" and m.get("model")=="B 40 RS":
  for field in ("official_documents","documents"): m[field]=[d for d in m.get(field,[]) if "pds_b_95_rs.pdf" not in d.get("url","")]
for (brand,model),additions in docs.items():
 m=next((x for x in exp["models"] if x.get("brand","").lower()==brand.lower() and x.get("model","").lower()==model.lower()),None)
 if m is None: raise SystemExit("ALFA 3.60: missing model "+brand+" "+model)
 m.setdefault("official_documents",[]); known={d.get("url") for d in m["official_documents"]}
 m["official_documents"].extend(d for d in additions if d["url"] not in known)
part_rows=parts["models"]; sch_rows=sch["models"]; all_models=num["models"]+exp["models"]; ids=[slug(m["brand"]+" "+m["model"]) for m in all_models]
if len(ids)!=len(set(ids)): raise SystemExit("ALFA 3.60: duplicate catalog identities")
part_by={x.get("machine_id"):x for x in part_rows}; sch_by={x.get("catalog_identity"):x for x in sch_rows}
if "nilfisk-sc650" not in part_by:
 row=json.loads(json.dumps(part_rows[0])); row.update({"machine_id":"nilfisk-sc650","brand":"Nilfisk","model":"SC650","verified_oem_parts":[],"source_status":"Official parts manual 55943386 linked; exact OEM part fitment still requires variant and serial validation."}); part_rows.append(row); part_by["nilfisk-sc650"]=row
if "nilfisk-sc650" not in sch_by:
 row={"brand":"Nilfisk","model":"SC650","catalog_identity":"nilfisk-sc650","official_document_urls":[],"schematic_search_terms":list(sc650["schematic_search_terms"]),"parts_search_terms":list(sc650["parts_search_terms"])}; sch_rows.append(row); sch_by["nilfisk-sc650"]=row
for m in all_models:
 identity=m.get("catalog_identity") or slug(m["brand"]+" "+m["model"]); sr=sch_by.get(identity)
 if sr is None: raise SystemExit("ALFA 3.60: schematic row missing "+identity)
 urls=[]
 for field in ("official_documents","documents"): urls.extend(d.get("url","") for d in m.get(field,[]) if d.get("url","").startswith("https://"))
 if m.get("brand","").lower()=="numatic" and m.get("model","").upper()=="NUC 244NX": urls.extend(d["url"] for d in nuc["official_documents"])
 sr["official_document_urls"]=list(dict.fromkeys([u for u in sr.get("official_document_urls",[]) if u.startswith("https://")]+urls))
 sr["schematic_search_terms"]=list(dict.fromkeys(sr.get("schematic_search_terms",[])+m.get("schematic_search_terms",[])))
 sr["parts_search_terms"]=list(dict.fromkeys(sr.get("parts_search_terms",[])+m.get("parts_search_terms",[])))
part_rows.sort(key=lambda x: ids.index(x["machine_id"]) if x["machine_id"] in ids else 999999)
sch_rows.sort(key=lambda x: ids.index(x["catalog_identity"]) if x["catalog_identity"] in ids else 999999)
if [x["machine_id"] for x in part_rows]!=ids: raise SystemExit("ALFA 3.60: parts index order mismatch")
if [x["catalog_identity"] for x in sch_rows]!=ids: raise SystemExit("ALFA 3.60: schematic index order mismatch")
for obj in (num,exp,parts,sch): obj["dataset_version"]="2026-12-07-alpha-3.60"
for path,obj in ((num_path,num),(exp_path,exp),(parts_path,parts),(sch_path,sch)): write(path,obj); write(assets/path.name,obj)

main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"; s=main.read_text(encoding="utf-8")
old='''            val bundledMachineCatalog = remember {
                machines + loadNumaticMachinesFromAssets(this@MainActivity) + loadExpandedManufacturerMachinesFromAssets(this@MainActivity)
            }
            // Room is user-editable, but it must never suppress newer bundled OEM models.
            // Keep persisted rows first, then append any model missing from the database.
            val machineCatalog = (machineRows.map { it.toModel() } + bundledMachineCatalog)
                .distinctBy { "\${it.brand.trim().lowercase()}|\${it.model.trim().lowercase()}" }
            val partCatalog = (partRows.map { it.toModel() } + parts).distinctBy { it.brand.trim().lowercase() + "|" + it.number.trim() }'''
new='''            val bundledMachineCatalog = remember {
                val loaded = machines + loadNumaticMachinesFromAssets(this@MainActivity) + loadExpandedManufacturerMachinesFromAssets(this@MainActivity)
                val standardNuc = loaded.firstOrNull { it.brand.equals("Numatic", true) && it.model.replace(" ", "").equals("NUC244NX", true) }
                    ?: Machine("Numatic", "NUC 244NX", "Walk-Behind", "Standardowa kompaktowa szorowarka pionowa – osobny model, nie RC",
                        "Standard / non-RC", listOf("Model: NUC 244NX", "Akumulator: NX300 Li-Ion", "Szerokość robocza: 440 mm"),
                        "Model standardowy; części i schematy przypisane do NUC 244NX, nie do wersji RC", "Szorowarki")
                (loaded + standardNuc).distinctBy { it.brand.trim().lowercase() + "|" + it.model.trim().lowercase() }
            }
            // Bundled manufacturer records are authoritative for model identity and prevent stale Room rows hiding models.
            val machineCatalog = (bundledMachineCatalog + machineRows.map { it.toModel() })
                .distinctBy { "\${it.brand.trim().lowercase()}|\${it.model.trim().lowercase()}" }
            val bundledIndexedOemParts = remember { loadOfflineVerifiedPartsFromAssets(this@MainActivity) }
            val partCatalog = (bundledIndexedOemParts + partRows.map { it.toModel() } + parts)
                .distinctBy { it.brand.trim().lowercase() + "|" + it.number.trim() }'''
if old not in s: raise SystemExit("ALFA 3.60: shared catalog block not found")
s=s.replace(old,new,1)
helper=r'''
private fun loadOfflineVerifiedPartsFromAssets(context: android.content.Context): List<Part> = runCatching {
    val root = org.json.JSONObject(context.assets.open("machine_parts_index.json").bufferedReader(Charsets.UTF_8).use { it.readText() })
    val rows = root.optJSONArray("models") ?: org.json.JSONArray()
    buildList {
        for (i in 0 until rows.length()) {
            val row = rows.optJSONObject(i) ?: continue
            val brand = row.optString("brand").trim(); val model = row.optString("model").trim()
            if (brand.isBlank() || model.isBlank()) continue
            val oem = row.optJSONArray("verified_oem_parts") ?: continue
            for (j in 0 until oem.length()) {
                val item = oem.optJSONObject(j) ?: continue
                val number = item.optString("part_number").trim(); val name = item.optString("name").trim()
                val source = item.optString("source_url").trim()
                if (number.isBlank() || name.isBlank() || !source.startsWith("https://")) continue
                val variant = item.optString("variant").trim()
                add(Part(brand, model, number, name, "Pozycja OEM w indeksie offline — potwierdź wariant i numer seryjny",
                    "Część OEM", "Źródło producenta: $source. $variant", variant.ifBlank { "Zespół według rysunku OEM" },
                    "OEM — katalog producenta", variant, "", "", source))
            }
        }
    }.distinctBy { it.brand.lowercase() + "|" + it.number }
}.getOrDefault(emptyList())

'''
anchor='class MainActivity : ComponentActivity() {'
if "private fun loadOfflineVerifiedPartsFromAssets" not in s:
 if anchor not in s: raise SystemExit("ALFA 3.60: helper anchor missing")
 s=s.replace(anchor,helper+anchor,1)
old_call='PartsPage(Modifier.padding(padding), partCatalog, compatibilityRows, search, { search = it }, { selectedPart = it })'
new_call='PartsPage(Modifier.padding(padding), partCatalog, compatibilityRows, machineCatalog, search, { search = it }, { selectedPart = it })'
if old_call not in s: raise SystemExit("ALFA 3.60: PartsPage call missing")
s=s.replace(old_call,new_call,1)
old_sig='private fun PartsPage(modifier: Modifier, partCatalog: List<Part>, compatibilityRows: List<CompatibilityEntity>, search: String, onSearch: (String) -> Unit, onSelect: (Part) -> Unit) {'
new_sig='private fun PartsPage(modifier: Modifier, partCatalog: List<Part>, compatibilityRows: List<CompatibilityEntity>, machineCatalog: List<Machine>, search: String, onSearch: (String) -> Unit, onSelect: (Part) -> Unit) {'
if old_sig not in s: raise SystemExit("ALFA 3.60: PartsPage signature missing")
s=s.replace(old_sig,new_sig,1)
state='''    var recordTypeExpanded by remember { mutableStateOf(false) }
    val assemblies ='''
state_new='''    var recordTypeExpanded by remember { mutableStateOf(false) }
    var selectedMachineId by remember { mutableStateOf("") }
    var machineExpanded by remember { mutableStateOf(false) }
    val selectedMachine = machineCatalog.firstOrNull { it.brand.trim().lowercase() + "|" + it.model.trim().lowercase() == selectedMachineId }
    val machineOptions = machineCatalog.sortedWith(compareBy<Machine> { it.brand.lowercase() }.thenBy { it.model.lowercase() })
    val assemblies ='''
if state not in s: raise SystemExit("ALFA 3.60: PartsPage state anchor missing")
s=s.replace(state,state_new,1)
old_filter='''        (assembly == "Wszystkie zespoły" || it.assembly.equals(assembly, true) || compatibilityRows.any { relation -> relation.partId == "\${it.brand.lowercase()}|\${it.number}" && relation.assembly.equals(assembly, true) })
    }'''
new_filter='''        (assembly == "Wszystkie zespoły" || it.assembly.equals(assembly, true) || compatibilityRows.any { relation -> relation.partId == "\${it.brand.lowercase()}|\${it.number}" && relation.assembly.equals(assembly, true) }) &&
        (selectedMachineId.isBlank() || it.model.equals(selectedMachine?.model, true) ||
            it.model.split(Regex("[/,]")).any { modelName -> modelName.trim().equals(selectedMachine?.model, true) } ||
            compatibilityRows.any { relation -> relation.machineId == selectedMachineId && relation.partId == "\${it.brand.lowercase()}|\${it.number}" })
    }'''
if old_filter not in s: raise SystemExit("ALFA 3.60: PartsPage filter anchor missing")
s=s.replace(old_filter,new_filter,1)
search_anchor='''        item { OutlinedTextField(search, onSearch, Modifier.fillMaxWidth(), label = { Text("Nazwa lub numer katalogowy") }, leadingIcon = { Icon(Icons.Default.Search, null) }, singleLine = true) }
        item {'''
machine_ui='''        item { OutlinedTextField(search, onSearch, Modifier.fillMaxWidth(), label = { Text("Nazwa lub numer katalogowy") }, leadingIcon = { Icon(Icons.Default.Search, null) }, singleLine = true) }
        item {
            ExposedDropdownMenuBox(expanded = machineExpanded, onExpandedChange = { machineExpanded = it }) {
                OutlinedTextField(value = selectedMachine?.let { it.brand + " " + it.model } ?: "Wszystkie modele",
                    onValueChange = {}, readOnly = true, label = { Text("Model maszyny") },
                    trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(machineExpanded) }, modifier = Modifier.fillMaxWidth().menuAnchor())
                ExposedDropdownMenu(expanded = machineExpanded, onDismissRequest = { machineExpanded = false }) {
                    DropdownMenuItem(text = { Text("Wszystkie modele") }, onClick = { selectedMachineId = ""; machineExpanded = false })
                    machineOptions.forEach { model -> DropdownMenuItem(text = { Text(model.brand + " " + model.model) }, onClick = {
                        selectedMachineId = model.brand.trim().lowercase() + "|" + model.model.trim().lowercase(); machineExpanded = false
                    }) }
                }
            }
        }
        item {'''
if search_anchor not in s: raise SystemExit("ALFA 3.60: PartsPage UI anchor missing")
s=s.replace(search_anchor,machine_ui,1)
old_nav='onClick = { page = item; search = ""; selectedPart = null; selectedMachine = null },'
new_nav='onClick = { page = item; search = ""; selectedPart = null; selectedMachine = null; if (item == "Maszyny") { type = "Wszystkie"; brand = "Wszyscy producenci"; productGroup = "Wszystkie grupy" } },'
if old_nav not in s: raise SystemExit("ALFA 3.60: nav anchor missing")
s=s.replace(old_nav,new_nav,1)
old_diags='''    OfficialNumaticDiagram("NUC 244NX / 244NX-R / 244NX-RC – rysunek rozstrzelony OEM Rev A15 (63 pozycje)", "Zespoły, warianty i numery części", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    OfficialNumaticDiagram("NUC 244NX – oficjalny rysunek rozstrzelony EXP-001060", "Kompletny schemat części", "https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf"),
    OfficialNumaticDiagram("NUC 244NX – szczegółowy diagram części, lipiec 2024", "Uchwyt, sekcja środkowa i podstawa", "https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Jul-2024.pdf"),
    OfficialNumaticDiagram("NUC 244NX – rysunek ogólny, luty 2024", "Zespół ogólny i lista części", "https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Feb-2024.pdf")'''
new_diags='''    OfficialNumaticDiagram("NUC 244NX – oficjalny rysunek rozstrzelony EXP-001060", "Kompletny schemat części wersji standardowej", "https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf"),
    OfficialNumaticDiagram("NUC 244NX – szczegółowy diagram części, sierpień 2024", "DRW-35252, DRW-31385 i powiązane zespoły", "https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Aug-2024.pdf"),
    OfficialNumaticDiagram("NUC 244NX – rysunek rozstrzelony, luty 2024", "Wcześniejsza rewizja do porównania", "https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Feb-2024.pdf")'''
if old_diags not in s: raise SystemExit("ALFA 3.60: Numatic drawing list not found")
s=s.replace(old_diags,new_diags,1)
old_cond='if (listOf("numatic|nuc 244nx","numatic|nuc 244nx-r","numatic|244nx-rc").any { sameDiagramMachineId(selectedMachineId,it) }) {'
new_cond='if (sameDiagramMachineId(selectedMachineId, "numatic|nuc 244nx")) {'
if old_cond not in s: raise SystemExit("ALFA 3.60: Numatic shared diagram condition not found")
s=s.replace(old_cond,new_cond,1)
bp=app/"app/build.gradle.kts"; b=bp.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*\d+","versionCode = 91",b,count=1); b,n2=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.60.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.60: version metadata missing")
main.write_text(s,encoding="utf-8"); bp.write_text(b,encoding="utf-8")
print("ALFA 3.60 applied: shared machine catalogue guarantees standard NUC 244NX; parts selector filters by machine; verified OEM parts loaded from bundled index; NUC-only exploded PDFs; Nilfisk SC650 and official Tennant T350/Nilfisk SC650 documents linked for offline download; removed B95 RS/B40 RS mismatch; version 91.")
