from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
num=read(assets/"numatic_models.json")["models"]; exp=read(assets/"expanded_manufacturer_models.json")["models"]; parts=read(assets/"machine_parts_index.json")["models"]; sch=read(assets/"machine_schematic_index.json")["models"]
slug=lambda s: re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
ids=[slug(m["brand"]+" "+m["model"]) for m in num+exp]
assert len(ids)==len(set(ids))==202, len(ids)
assert [x["machine_id"] for x in parts]==ids
assert [x["catalog_identity"] for x in sch]==ids
identity="dulevo-75-eh"; url="https://it.scribd.com/document/478972154/75-00-ED-02-07"
m=next(x for x in exp if x["catalog_identity"]==identity)
assert {"Dulevo 75EH","Sweeper 75 EH","Spazzatrice 75 EH","75 EH Electric"}.issubset(set(m["aliases"]))
assert any(d["url"]==url and d["document_type"]=="oem_exploded_parts_catalogue_third_party_mirror" for d in m["official_documents"])
assert len(m["reference_image_queries"])>=10
p=next(x for x in parts if x["machine_id"]==identity)
by={str(x["part_number"]):x for x in p["verified_oem_parts"]}
required={"4290030043","6208130044","D671400000","6240030076","6240030625","D082900000","D063001720","D670400000","6190030858","E472300000","E474600000","E479000000","E057B00000","E013100000","E212600000","E212700000","6157030888","2080030917","B460400315","4070030156","4060030061","E180500000","6332030755","E173900000","E133100000","E027200000","E028400000","6032932056","C051000000"}
assert required.issubset(set(by)), sorted(required-set(by))
assert all(x["source_url"]==url and "Dulevo 75 EH Mod. EH" in x["fitment_status"] for x in by.values())
assert any("EH only" in x["variant"] for x in by.values())
assert any("opcja" in x["variant"] for x in by.values())
s=next(x for x in sch if x["catalog_identity"]==identity)
assert url in s["official_document_urls"] and "0.9.1 electric motor" in s["source_notes"]
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 100" in b and 'versionName = "3.69.0-alpha"' in b
ET.parse(app/"app/src/main/AndroidManifest.xml")
for n in ["expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"]:
 assert read(repo/"data"/n)==read(assets/n), "data/assets mismatch "+n
print(f"ALFA 3.69 DATA AND LINK VALIDATION PASSED: 202 unique models; Dulevo 75 EH manual and exploded plate mapping; {len(by)} unique OEM parts with EH/SH separation; image query coverage; exact index order; synchronized offline assets; version 100 and Manifest XML.")
