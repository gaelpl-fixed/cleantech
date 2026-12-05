from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1]); assets=root/"app/src/main/assets"
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
ET.parse(root/"app/src/main/AndroidManifest.xml")
def load(n):
 p=assets/n; assert p.is_file() and p.stat().st_size>20; return json.loads(p.read_text(encoding="utf-8"))
def norm(x): return re.sub(r"[^a-z0-9]+","-",x.lower()).strip("-")
n=load("numatic_models.json"); e=load("expanded_manufacturer_models.json"); d=load("machine_schematic_index.json"); p=load("machine_parts_index.json")
models=n["models"]+e["models"]; ids={norm(x["brand"]+"-"+x["model"]) for x in models}
assert len(d["models"])==len(models) and {x["catalog_identity"] for x in d["models"]}==ids
assert {x["machine_id"] for x in p["models"]}==ids
doc_count=sum(1 for row in d["models"] for url in row.get("official_document_urls",[]) if url.startswith("https://"))
for m in models:
 k=norm(m["brand"]+"-"+m["model"]); assert len(m.get("reference_image_queries",[]))>=9,k
 assert len(m.get("schematic_search_terms",[]))>=3,k; assert len(m.get("parts_search_terms",[]))>=3,k
for row in p["models"]:
 assert len(row.get("part_families",[]))>=8,row["machine_id"]
 for part in row.get("verified_oem_parts",[]): assert part.get("part_number") and part.get("source_url","").startswith("https://")
assert "officialDocumentsForMachine(context, it)" in main
assert 'context.assets.open("machine_schematic_index.json")' in main
assert "Dokumenty znalezione w indeksie OEM:" in main and "officialMachineDocuments.forEach" in main
assert "diagrams.filter { sameDiagramMachineId(it.machineId, selectedMachineId) }" in main
assert "loadIndexedOemParts(this@MainActivity)" in main
assert "searchOnlineMachineImagesMulti(queries)" in main
assert "balancedMachineCandidates(visualCatalog, ocrMatches, 18)" in main
assert "versionCode = 68" in build and 'versionName = "3.37.0-alpha"' in build
print(f"ALFA 3.37 PASSED: {len(models)} models, {doc_count} OEM document URLs, {len(p['models'])} parts mappings, {sum(len(x.get('verified_oem_parts',[])) for x in p['models'])} verified OEM part records; generic Schematy UI binding and recognition checks passed.")
