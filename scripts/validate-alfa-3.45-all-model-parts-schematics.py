from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1]); assets=root/"app/src/main/assets"
def load(n): return json.loads((assets/n).read_text(encoding="utf-8"))
num=load("numatic_models.json"); exp=load("expanded_manufacturer_models.json")
parts=load("machine_parts_index.json"); schem=load("machine_schematic_index.json")
models=num["models"]+exp["models"]
def norm(x): return re.sub(r"[^a-z0-9]+","-",x.lower()).strip("-")
ids=[norm(m["brand"]+"-"+m["model"]) for m in models]
assert len(ids)==len(set(ids))
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in schem["models"]]==ids
for m,p,s in zip(models,parts["models"],schem["models"]):
 assert p["machine_id"]==s["catalog_identity"]==norm(m["brand"]+"-"+m["model"])
 assert len(p["part_families"])>=18
 assert len(m["parts_search_terms"])>=10 and len(m["schematic_search_terms"])>=10
 assert set(d.get("url") for d in m.get("official_documents",[]) if d.get("url","").startswith("https://")).issubset(set(s["official_document_urls"]))
 for x in p.get("verified_oem_parts",[]):
  assert x.get("part_number") and x.get("source_url","").startswith("https://")
assert len(models)>=198
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 76" in build and 'versionName = "3.45.0-alpha"' in build, "APK version metadata mismatch"
ET.parse(root/"app/src/main/AndroidManifest.xml")
print(f"ALFA 3.45 VALIDATION PASSED: {len(models)} catalog models; ordered one-to-one parts/schematic links; >=18 part families/model; >=10 parts and schematic queries/model; official model-document URLs linked; verified OEM provenance retained; XML integrity.")
