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
identity="rcm-byte-i"; url="https://www.vandamme.eu/fr-fr/download/download/933"
m=next(x for x in exp if x["catalog_identity"]==identity)
assert {"BYTE I 461 C","BYTE I 461 S","BYTE I 461 T","33.BY.101","33.BY.102","33.BY.103"}.issubset(set(m["aliases"]))
assert any(d["url"]==url and d["document_type"]=="oem_exploded_parts_catalogue_third_party_mirror" for d in m["official_documents"])
assert len(m["reference_image_queries"])>=10
p=next(x for x in parts if x["machine_id"]==identity)
by={str(x["part_number"]):x for x in p["verified_oem_parts"]}
required={"1.1.02008","A11.0788","1.3.11577","A13.3606","1.5.07920","A11.0392","A11.0434","A13.2707","A13.3591","A13.3370","A13.3376","A15.3351N","A15.3428","A15.2307","A12.3450","A15.2206","A15.2208","A15.2209","A15.2210","A12.0713","A12.1501","A15.2207","A13.0957","A13.1024","A13.1106","A13.1537","A13.1743","A13.2283","A13.3375","A13.3404","A13.3452","A13.0512","1.3.10214","A13.1061","A13.1077","A13.1078","A13.1217","A13.1433","A13.3542","A13.1597","A13.3363","A13.3380","A13.3391","A13.3405","A13.3406","A13.3454","A13.3456","A13.3490","A13.3491","A13.3492","A13.3493","A13.3494","A27.3099","A27.1879XZ","A12.1802","A12.2705","A27.2991XZ","A27.1401XZ","A12.1563","A12.2205","A12.2135","A27.1399"}
assert required.issubset(set(by)), sorted(required-set(by))
assert all(x["source_url"]==url and "RCM BYTE I" in x["fitment_status"] for x in by.values())
assert any("SN do 216459" in x["variant"] for x in by.values())
assert any("SN od 216460" in x["variant"] for x in by.values())
assert any("461 C" in x["variant"] for x in by.values()) and any("461T" in x["variant"] for x in by.values())
s=next(x for x in sch if x["catalog_identity"]==identity)
assert url in s["official_document_urls"] and "Table 5 electrical 230V AC" in s["source_notes"] and "Table 6 electrical 24V" in s["source_notes"]
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 101" in b and 'versionName = "3.70.0-alpha"' in b
ET.parse(app/"app/src/main/AndroidManifest.xml")
for n in ["expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"]:
 assert read(repo/"data"/n)==read(assets/n), "data/assets mismatch "+n
print(f"ALFA 3.70 DATA AND LINK VALIDATION PASSED: 202 unique models; RCM BYTE I catalogue tables and variant scope; {len(by)} OEM parts; 461C/461S/461T, 230V/24V, serial-number replacements and options validated; exact index order; synchronized offline assets; version 101.")
