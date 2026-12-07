from pathlib import Path
import json,re,sys

app=Path(sys.argv[1])
assets=app/"app/src/main/assets"
main=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build=app/"app/build.gradle.kts"
def read(name): return json.loads((assets/name).read_text(encoding="utf-8"))
num=read("numatic_models.json")["models"]
expanded=read("expanded_manufacturer_models.json")["models"]
parts=read("machine_parts_index.json")["models"]
schematics=read("machine_schematic_index.json")["models"]
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
models=num+expanded
ids=[slug(m["brand"]+" "+m["model"]) for m in models]
assert len(ids)==len(set(ids)), "duplicate model identities"
assert [p.get("machine_id") for p in parts]==ids, "parts index is not in model database order"
assert [s.get("catalog_identity") for s in schematics]==ids, "schematic index is not in model database order"
assert all(m.get("brand") and m.get("model") for m in models), "blank machine identity"
assert 'loadNumaticMachinesFromAssets(this@MainActivity) + loadExpandedManufacturerMachinesFromAssets(this@MainActivity)' in main
assert 'val machineCatalog = (bundledMachineCatalog + machineRows.map { it.toModel() })' in main
assert 'MachinesPage(Modifier.padding(padding), machineCatalog' in main
assert 'MachineIdentificationPage(Modifier.padding(padding), machineCatalog' in main
assert 'PartsPage(Modifier.padding(padding), partCatalog, compatibilityRows, machineCatalog' in main
assert 'private fun PartsPage(modifier: Modifier, partCatalog: List<Part>, compatibilityRows: List<CompatibilityEntity>, machineCatalog: List<Machine>' in main
assert 'val machineOptions = machineCatalog.sortedWith' in main
assert 'DropdownMenuItem(text = { Text("Wszystkie modele") }' in main
assert 'TechnicalDiagramsPage(Modifier.padding(padding), machineCatalog, partCatalog' in main
assert 'val standardNuc = loaded.firstOrNull' in main
nuc=next(m for m in num if m.get("brand")=="Numatic" and m.get("model")=="NUC 244NX")
nuc_id=slug("Numatic NUC 244NX")
nuc_parts=next(p for p in parts if p["machine_id"]==nuc_id)
nuc_schematic=next(s for s in schematics if s["catalog_identity"]==nuc_id)
assert len(nuc_parts.get("verified_oem_parts",[]))>=18
required="https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf"
assert required in {d.get("url") for d in nuc.get("official_documents",[])} and required in nuc_schematic.get("official_document_urls",[])
assert all(u.startswith("https://") for s in schematics for u in s.get("official_document_urls",[]))
# No variant leakage: standard NUC aliases must not include RC; RC must be a separate catalog record.
rc=next(m for m in num if m.get("brand")=="Numatic" and m.get("model")=="244NX-RC")
assert all("RC" not in a.upper() for a in nuc.get("aliases",[]))
assert all("244NX" not in a.upper().replace("-RC","").replace(" RC","") or "RC" in a.upper() for a in rc.get("aliases",[]))
b=build.read_text(encoding="utf-8")
b=re.sub(r"versionCode\s*=\s*\d+","versionCode = 104",b,count=1)
b=re.sub(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.73.0-alpha"', b, count=1)
if "versionCode = 104" not in b or 'versionName = "3.73.0-alpha"' not in b: raise SystemExit("Could not set ALFA 3.73 version metadata")
build.write_text(b,encoding="utf-8")
print(f"ALFA 3.73 applied: checked {len(models)} model identities and all four model surfaces; standard NUC 244NX remains distinct from RC with {len(nuc_parts.get('verified_oem_parts',[]))} OEM-index rows and EXP-001060 drawing linked; version 104.")
