from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
num=read(assets/"numatic_models.json")["models"]; exp=read(assets/"expanded_manufacturer_models.json")["models"]; parts=read(assets/"machine_parts_index.json")["models"]; sch=read(assets/"machine_schematic_index.json")["models"]
ids=[slug(m["brand"]+" "+m["model"]) for m in num+exp]
assert len(ids)==len(set(ids))
assert [x["machine_id"] for x in parts]==ids
assert [x["catalog_identity"] for x in sch]==ids
identity="taski-swingo-755"; pdf="https://taskicentrum.cz/uploads/s/l/f/t/lftexk67kdkl/file/tdJY859T.pdf"
m=next(x for x in exp if x["catalog_identity"]==identity)
doc=next(x for x in m["official_documents"] if x["url"]==pdf)
assert doc["document_type"]=="third_party_exploded_parts_pdf" and "zewnętrznym archiwum" in doc["assembly"].lower()
p=next(x for x in parts if x["machine_id"]==identity)
found={x["part_number"]:x for x in p["verified_oem_parts"]}
assert {"4122899","4128714","4128315"}.issubset(found)
assert all(found[k]["source_url"].endswith("ee60262dfdfc6f8f9efee8e6a2fa0968dd6b23c3ef24aabe4f77b338a4a36b35") for k in ["4122899","4128714","4128315"])
assert pdf in next(x for x in sch if x["catalog_identity"]==identity)["official_document_urls"]
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 93" in b and 'versionName = "3.62.0-alpha"' in b
ET.parse(app/"app/src/main/AndroidManifest.xml")
for n in ["expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"]:
 assert read(repo/"data"/n)==read(assets/n),"data/assets mismatch "+n
print(f"ALFA 3.62 VALIDATION PASSED: {len(ids)} unique models; TASKI swingo 755 exploded PDF and 3 catalog-listed parts linked; third-party source clearly labelled; index ordering and asset sync verified; version 93.")
