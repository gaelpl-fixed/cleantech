from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
num=read(assets/"numatic_models.json")["models"]; exp=read(assets/"expanded_manufacturer_models.json")["models"]; parts=read(assets/"machine_parts_index.json")["models"]; sch=read(assets/"machine_schematic_index.json")["models"]
slug=lambda s: re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
ids=[slug(m["brand"]+" "+m["model"]) for m in num+exp]
assert len(ids)==len(set(ids))==202
assert [x["machine_id"] for x in parts]==ids
assert [x["catalog_identity"] for x in sch]==ids
identity="fimap-genie-b"; pdf="https://www.wgservices.ch/wp-content/uploads/2016/10/CatRic_GenieB_verAD.pdf"
m=next(x for x in exp if x["catalog_identity"]==identity)
assert "Genie Basic" in m["aliases"]
assert any(x["url"]==pdf and x["document_type"]=="oem_parts_catalogue_third_party_hosted" for x in m["official_documents"])
p=next(x for x in parts if x["machine_id"]==identity)
pn={x["part_number"] for x in p["verified_oem_parts"]}
assert len(pn)==42, len(pn)
assert {"421701","422660","420672","421121","420674","421111"}.issubset(pn)
assert all(x["source_url"]==pdf and x["fitment_status"]=="manufacturer-catalogue-listed" for x in p["verified_oem_parts"])
s=next(x for x in sch if x["catalog_identity"]==identity)
assert pdf in s["official_document_urls"] and len(s["schematic_search_terms"])>=3
assert len(m["reference_image_queries"])>=7
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 98" in b and 'versionName = "3.67.0-alpha"' in b
ET.parse(app/"app/src/main/AndroidManifest.xml")
for n in ["expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"]:
 assert read(repo/"data"/n)==read(assets/n), "data/assets mismatch "+n
print(f"ALFA 3.67 DATA AND LINK VALIDATION PASSED: 202 unique models; FIMAP Genie B has {len(pn)} catalogue-listed part numbers; correct parts-manual association, recognition query coverage, ordered indices, synchronized assets and version 98.")
