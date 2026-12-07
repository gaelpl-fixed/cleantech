from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
num=read(assets/"numatic_models.json")["models"]; exp=read(assets/"expanded_manufacturer_models.json")["models"]; parts=read(assets/"machine_parts_index.json")["models"]; sch=read(assets/"machine_schematic_index.json")["models"]
ids=[slug(m["brand"]+" "+m["model"]) for m in num+exp]
assert len(ids)==len(set(ids))==201
assert [x["machine_id"] for x in parts]==ids
assert [x["catalog_identity"] for x in sch]==ids
ct="https://www.ipcworldwide.com/wp-content/uploads/sites/7/2017/11/CT30-Green-Spare-Parts-List.pdf"
ip=next(x for x in exp if x["catalog_identity"]=="ipc-ct30")
assert any(d["url"]==ct and d["document_type"]=="official_oem_exploded_parts_catalogue" for d in ip["official_documents"])
pp=next(x for x in parts if x["machine_id"]=="ipc-ct30")
nums={x["part_number"] for x in pp["verified_oem_parts"]}
assert {"VTVT01371","MPVR05837","MECE00554","MPVR05928","MTIG00125"}.issubset(nums)
assert len(pp["verified_oem_parts"])>=35
assert ct in next(x for x in sch if x["catalog_identity"]=="ipc-ct30")["official_document_urls"]
hm=next(x for x in exp if x["catalog_identity"]=="hako-scrubmaster-b45")
types={x["document_type"] for x in hm["official_documents"]}
assert {"official_operator_manual","official_technical_datasheet"}.issubset(types)
assert not any("exploded" in x["document_type"] for x in hm["official_documents"])
hs=next(x for x in sch if x["catalog_identity"]=="hako-scrubmaster-b45")
assert len(hs["official_document_urls"])>=2 and "no exploded parts catalogue" in hs["source_notes"]
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 94" in b and 'versionName = "3.63.0-alpha"' in b
ET.parse(app/"app/src/main/AndroidManifest.xml")
for n in ["expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"]:
 assert read(repo/"data"/n)==read(assets/n),"data/assets mismatch "+n
print("ALFA 3.63 VALIDATION PASSED: 201 unique models; IPC CT30 official exploded parts PDF and >=35 OEM catalogue entries linked; Hako B45 manual/datasheet correctly typed, no false exploded-diagram claim; index order and assets synchronized; version 94.")
