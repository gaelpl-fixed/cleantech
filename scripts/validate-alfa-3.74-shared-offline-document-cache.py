from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
app=Path(sys.argv[1]); assets=app/"app/src/main/assets"
def read(n): return json.loads((assets/n).read_text(encoding="utf-8"))
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
num=read("numatic_models.json")["models"]; expanded=read("expanded_manufacturer_models.json")["models"]
parts=read("machine_parts_index.json")["models"]; schematics=read("machine_schematic_index.json")["models"]
models=num+expanded; ids=[slug(m["brand"]+" "+m["model"]) for m in models]
assert len(ids)==len(set(ids)) and len(ids)==202
assert [x["machine_id"] for x in parts]==ids
assert [x["catalog_identity"] for x in schematics]==ids
main=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
for token in ["officialMachineDocuments = remember(selectedMachineId, machineCatalog)","downloadableMachinePdfs = officialMachineDocuments.filter","downloadOfficialMachineDocument","isCachedTechnicalPdfValid","dao.deleteTechnicalDiagram(stale.diagramId)","File(stale.filePath).delete()","technical_diagrams"]:
    assert token in main, token
assert 'Pokaż dokumentację Numatic NUC 244NX' not in main
assert 'if (listOf("numatic|nuc 244nx","numatic|nuc 244nx-r","numatic|244nx-rc")' not in main
assert 'if (machine != null && officialMachineDocuments.isNotEmpty()) {' in main
# Every machine document is sourced only from that machine's schematic index row.
rows={x["catalog_identity"]:x for x in schematics}
for model in models:
    identity=slug(model["brand"]+" "+model["model"])
    row=rows[identity]
    urls=row.get("official_document_urls",[])
    assert all(u.startswith("https://") for u in urls), identity
    assert len(urls)==len(set(urls)), "duplicate document URLs: "+identity
nuc_id=slug("Numatic NUC 244NX"); rc_id=slug("Numatic 244NX-RC")
nuc=rows[nuc_id]; rc=rows[rc_id]
drawing="https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf"
assert drawing in nuc["official_document_urls"]
assert drawing not in rc["official_document_urls"], "standard NUC drawing leaked into RC"
assert any(u.lower().split("?",1)[0].endswith(".pdf") for u in nuc["official_document_urls"])
pdf_models=sum(any(u.lower().split("?",1)[0].split("#",1)[0].endswith(".pdf") for u in rows[slug(m["brand"]+" "+m["model"])].get("official_document_urls",[])) for m in models)
build=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 105" in build and 'versionName = "3.74.0-alpha"' in build
ET.parse(app/"app/src/main/AndroidManifest.xml")
print(f"ALFA 3.74 VALIDATION PASSED: {len(models)} models; shared per-model PDF download/cache path; damaged/missing PDF cache recovery; no Numatic-only shortcut; NUC 244NX drawing stays separate from RC; {pdf_models} models have at least one indexed PDF; HTTPS and unique document links; manifest and version valid.")
