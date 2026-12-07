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
identity="hako-scrubmaster-b45"; product_url="https://hako.co.uk/products/b45-consumables/"; des_url="https://www.des-foerdertechnik.de/images/kataloge/DES_Foerdertechnik_Scheuersaug_Kehrmaschinen.pdf"
m=next(x for x in exp if x["catalog_identity"]==identity)
docs={x["url"]:x for x in m["official_documents"]}
assert docs[product_url]["document_type"]=="manufacturer_group_parts_and_consumables_listing"
assert docs[des_url]["document_type"]=="third_party_replacement_parts_cross_reference"
p=next(x for x in parts if x["machine_id"]==identity)
oem={x["part_number"] for x in p["verified_oem_parts"]}
assert {"01077470","01077480","01171460","01172700","01172710","01175740","80127310","80127311","80127312","99764705","99769105","99783705","99783805","99784005"}.issubset(oem)
third={x["part_number"] for x in p["third_party_parts_references"]}
assert {"100SG2097","100SG2100","100SG2113","100SG2096","100SG2101","100SG2095","100SG2094","100SG2142","100SG2143","101SG3523"}.issubset(third)
assert not (oem & third)
s=next(x for x in sch if x["catalog_identity"]==identity)
assert product_url in s["official_document_urls"] and des_url in s["official_document_urls"]
assert "No manufacturer exploded parts catalogue" in s["source_notes"]
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 102" in b and 'versionName = "3.71.0-alpha"' in b
ET.parse(app/"app/src/main/AndroidManifest.xml")
for n in ["expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"]:
 assert read(repo/"data"/n)==read(assets/n),"data/assets mismatch "+n
print(f"ALFA 3.71 VALIDATION PASSED: 202 unique models; Hako B45 has {len(oem)} Hako UK-listed items and {len(third)} separate third-party replacement cross-references; source types and no-exploded-catalogue caveat verified; model/index ordering, JSON/assets synchronization and manifest passed; version 102.")
