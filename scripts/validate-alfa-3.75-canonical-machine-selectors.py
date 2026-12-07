from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET

app=Path(sys.argv[1]); assets=app/"app/src/main/assets"
def read(name): return json.loads((assets/name).read_text(encoding="utf-8"))
slug=lambda s: re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
num=read("numatic_models.json")["models"]
expanded=read("expanded_manufacturer_models.json")["models"]
parts=read("machine_parts_index.json")["models"]
schematics=read("machine_schematic_index.json")["models"]
models=num+expanded
ids=[slug(m["brand"]+" "+m["model"]) for m in models]
assert len(ids)==len(set(ids))==202, f"expected 202 unique models, got {len(ids)}"
assert len(parts)==len(schematics)==202
assert [x["machine_id"] for x in parts]==ids
assert [x["catalog_identity"] for x in schematics]==ids
main=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
for token in [
 "private fun normalizedMachineCatalogIdentity(machine: Machine)",
 "private fun canonicalMachineCatalog(items: List<Machine>)",
 "canonicalMachineCatalog(bundledMachineCatalog + machineRows.map { it.toModel() })",
 "val machineOptions = canonicalMachineCatalog(machineCatalog)",
 "val identificationTree = canonicalMachineCatalog(machineCatalog + standardNuc244Nx)",
 "canonicalMachineCatalog(machineCatalog).forEach { machine ->",
 "canonicalMachineCatalog(machineCatalog).forEach { item ->",
 "val filtered = canonicalMachineCatalog(machineCatalog).filter {",
 "val parsed = runCatching {",
]:
    assert token in main, "missing selector/catalog guard: "+token
assert "private fun loadNumaticMachinesFromAssets" in main
assert "private fun loadExpandedManufacturerMachinesFromAssets" in main
# Per-row parsing must be used by both loaders, preventing one malformed row hiding a whole brand catalogue.
for loader, boundary in [
 ("private fun loadNumaticMachinesFromAssets","private fun loadExpandedManufacturerMachinesFromAssets"),
 ("private fun loadExpandedManufacturerMachinesFromAssets","private fun officialDocumentsForMachine")
]:
    a=main.index(loader); b=main.find(boundary,a+len(loader))
    if b<0: b=len(main)
    chunk=main[a:b]
    assert "val parsed = runCatching" in chunk and "if (parsed != null) add(parsed)" in chunk, loader
nuc=next(m for m in num if m["brand"].lower()=="numatic" and m["model"].replace(" ","").upper()=="NUC244NX")
nuc_id=slug(nuc["brand"]+" "+nuc["model"])
rc=next(m for m in models if m["brand"].lower()=="numatic" and "244nx-rc" in m["model"].lower())
rc_id=slug(rc["brand"]+" "+rc["model"])
rows={x["catalog_identity"]:x for x in schematics}
drawing="https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf"
assert drawing in rows[nuc_id]["official_document_urls"]
assert drawing not in rows[rc_id]["official_document_urls"]
p_rows={x["machine_id"]:x for x in parts}
assert len(p_rows[nuc_id].get("verified_oem_parts",[]))>=10
assert all(x.get("source_url","").startswith("https://") for x in p_rows[nuc_id].get("verified_oem_parts",[]))
build=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 106" in build and 'versionName = "3.75.0-alpha"' in build
ET.parse(app/"app/src/main/AndroidManifest.xml")
print(f"ALFA 3.75 VALIDATION PASSED: {len(models)} unique models; all 202 part/schematic rows in catalogue order; common canonical selector source across machines/parts/schematics/scanning; per-row JSON resilience; standard NUC 244NX remains distinct from RC; {len(p_rows[nuc_id].get('verified_oem_parts',[]))} OEM parts linked to standard NUC; manifest/version valid.")
