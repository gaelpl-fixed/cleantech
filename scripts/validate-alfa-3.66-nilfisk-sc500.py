from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
num=read(assets/"numatic_models.json")["models"]; exp=read(assets/"expanded_manufacturer_models.json")["models"]; parts=read(assets/"machine_parts_index.json")["models"]; sch=read(assets/"machine_schematic_index.json")["models"]
slug=lambda s: re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
ids=[slug(m["brand"]+" "+m["model"]) for m in num+exp]
assert len(ids)==len(set(ids))==201
assert [x["machine_id"] for x in parts]==ids
assert [x["catalog_identity"] for x in sch]==ids
identity="nilfisk-sc500"
parts_url="https://nilfisk-shop.nl/wp/wp-content/uploads/2021/11/Onderdelenlijst-SC500.pdf"
service_url="https://letdom.pl/media/97/95/bf/1738152852/SM_SC500_9099984000%28G%292021.06_opt.pdf"
ifu_url="https://www.nilfisk.com/media/gfdjquw1/sc500the-instruction-for-use.pdf"
m=next(x for x in exp if x["catalog_identity"]==identity)
docs={x["url"]:x for x in m["official_documents"]}
assert docs[parts_url]["document_type"]=="oem_parts_catalogue_third_party_hosted"
assert docs[service_url]["document_type"]=="service_manual_third_party_hosted"
assert docs[ifu_url]["document_type"]=="official_operator_manual"
p=next(x for x in parts if x["machine_id"]==identity)
pn={x["part_number"] for x in p["verified_oem_parts"]}
assert len(pn)>=35, len(pn)
assert {"9100000804","9100000813","9100000904","9100000827","9100001366","9100001367","9100000873","9100000874","9100003101"}.issubset(pn)
assert all(x["source_url"]==parts_url for x in p["verified_oem_parts"])
assert any("DISC" in x["variant"] for x in p["verified_oem_parts"])
assert any("REV" in x["variant"] for x in p["verified_oem_parts"])
s=next(x for x in sch if x["catalog_identity"]==identity)
assert all(u in s["official_document_urls"] for u in [parts_url,service_url,ifu_url])
assert "SC500I 53D B FULL PKG NIL" in s["source_notes"]
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 97" in b and 'versionName = "3.66.0-alpha"' in b
ET.parse(app/"app/src/main/AndroidManifest.xml")
for n in ["expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"]:
 assert read(repo/"data"/n)==read(assets/n), "data/assets mismatch "+n
print(f"ALFA 3.66 VALIDATION PASSED: 201 unique models; Nilfisk SC500 has {len(pn)} unique parts-list entries; DISC/REV alternatives kept distinct; parts list, service manual and official IFU correctly classified; model/index ordering and assets synchronized; version 97.")
