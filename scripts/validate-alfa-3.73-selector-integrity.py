from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
app=Path(sys.argv[1]); assets=app/"app/src/main/assets"
def read(n): return json.loads((assets/n).read_text(encoding="utf-8"))
num=read("numatic_models.json")["models"]; exp=read("expanded_manufacturer_models.json")["models"]
parts=read("machine_parts_index.json")["models"]; sch=read("machine_schematic_index.json")["models"]
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
models=num+exp; ids=[slug(m["brand"]+" "+m["model"]) for m in models]
assert len(models)==len(ids)==len(set(ids))
assert [p["machine_id"] for p in parts]==ids
assert [s["catalog_identity"] for s in sch]==ids
main=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
for token in [
'val machineCatalog = (bundledMachineCatalog + machineRows.map { it.toModel() })',
'MachinesPage(Modifier.padding(padding), machineCatalog',
'MachineIdentificationPage(Modifier.padding(padding), machineCatalog',
'PartsPage(Modifier.padding(padding), partCatalog, compatibilityRows, machineCatalog',
'val machineOptions = machineCatalog.sortedWith',
'DropdownMenuItem(text = { Text("Wszystkie modele") }',
'TechnicalDiagramsPage(Modifier.padding(padding), machineCatalog, partCatalog',
'val standardNuc = loaded.firstOrNull'
]: assert token in main, token
nuc=next(m for m in num if m["brand"]=="Numatic" and m["model"]=="NUC 244NX")
rc=next(m for m in num if m["brand"]=="Numatic" and m["model"]=="244NX-RC")
nid=slug("Numatic NUC 244NX")
np=next(p for p in parts if p["machine_id"]==nid)
ns=next(s for s in sch if s["catalog_identity"]==nid)
drawing="https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf"
assert len(np.get("verified_oem_parts",[]))>=18
assert drawing in {d["url"] for d in nuc["official_documents"]}
assert drawing in ns["official_document_urls"]
assert all("RC" not in a.upper() for a in nuc["aliases"])
assert all("RC" in a.upper() for a in rc["aliases"])
assert all(u.startswith("https://") for row in sch for u in row.get("official_document_urls",[]))
build=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 104" in build and 'versionName = "3.73.0-alpha"' in build
ET.parse(app/"app/src/main/AndroidManifest.xml")
print(f"ALFA 3.73 VALIDATION PASSED: {len(models)} models; selector wiring checked for Machines, Scan, Parts and Schematics; parts/schematic index order matches model order; standard NUC 244NX and RC isolated; NUC has {len(np.get('verified_oem_parts',[]))} indexed OEM parts and EXP-001060 drawing; URLs and manifest valid.")
