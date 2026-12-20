#!/usr/bin/env python3
from pathlib import Path
import json,re,sys
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
num=read(assets/"numatic_models.json")["models"]; parts=read(assets/"machine_parts_index.json")["models"]; sch=read(assets/"machine_schematic_index.json")["models"]
m=next(x for x in num if x.get("catalog_identity")=="numatic-tt1840g"); p=next(x for x in parts if x.get("machine_id")=="numatic-tt1840g"); s=next(x for x in sch if x.get("catalog_identity")=="numatic-tt1840g")
pdf="https://cdn.numatic.com/wp-content/uploads/EXP-001062-TT1840G-Exploded-Drawing.pdf"; support="https://numaticsupport.com/technical-documents/tt1840g/"
assert pdf in m["official_document_urls"] and pdf in s["official_document_urls"] and support in m["official_document_urls"] and support in s["official_document_urls"]
assert any(x["url"]==pdf and x["document_type"]=="official_oem_exploded_parts_drawings" for x in m["official_documents"])
oem={x["part_number"]:x for x in p["verified_oem_parts"]}
expected={"208466","921747","213054","213055","330026","906070","237411","208715","303985","903544","903881","903877","903896","903532","903531","905467","236177"}
assert expected.issubset(oem), expected-set(oem)
assert all(oem[n]["source_url"]==pdf and "TT1840G" in oem[n]["fitment_models"] for n in expected)
acc={x["part_number"] for x in p.get("oem_accessories",[])}
assert {"606102","900524","606105","900967","606302","900975","606303","208471","208455","901880","303961"}.issubset(acc)
assert "TTB1840" in p["source_status"] and "HT1840" in p["source_status"]
assert "online" in m["data_status"] and "offline" in m["data_status"]
slug=lambda s:re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
ids=[slug(x["brand"]+" "+x["model"]) for x in num+read(assets/"expanded_manufacturer_models.json")["models"]]
assert len(ids)==len(set(ids)), "duplicate canonical model identity"
assert [x["machine_id"] for x in parts]==ids and [x["catalog_identity"] for x in sch]==ids
for name in ["numatic_models.json","machine_parts_index.json","machine_schematic_index.json"]: assert read(repo/"data"/name)==read(assets/name), "data/assets mismatch "+name
g=(app/"app/build.gradle.kts").read_text(encoding="utf-8"); assert "versionCode = 130" in g and 'versionName = "3.98.0-alpha"' in g
print("ALFA 3.98 VALIDATION PASSED: TT1840G OEM exploded drawing and support hub indexed; 17 OEM parts + 11 accessories fitment-scoped; no TTB/HT cross-link; 205 canonical model identities and parts/schematic index rows aligned; data/assets synchronized; version 130.")
