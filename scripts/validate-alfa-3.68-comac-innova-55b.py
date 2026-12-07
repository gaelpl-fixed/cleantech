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
identity="comac-innova-55"; pdf="https://www.cleanso.ru/upload/files/techdocs/scheme/CatRic_Innova55B_verAB.pdf"
m=next(x for x in exp if x["catalog_identity"]==identity)
assert {"Innova 55 B","Innova55B"}.issubset(set(m["aliases"]))
assert any(d["url"]==pdf and d["document_type"]=="oem_parts_catalogue_third_party_hosted" for d in m["official_documents"])
assert len(m["reference_image_queries"])>=10
p=next(x for x in parts if x["machine_id"]==identity)
pn={x["part_number"] for x in p["verified_oem_parts"]}
required={"222452","407887","436118","436232","436233","436234","436235","436236","219374","219451","219452","219453","222381","430940","430944","430945","430949","430950","431024","222454","426460","436121","436184","222359","222360","436267","436222","222372","222462","436101","436126","436138","436198","222453","424210","436454","436106","436107","436108","436361","212616","420947","420948","420949","420950","410330","436265","436266","436434"}
assert required.issubset(pn), sorted(required-pn)
assert all(x["source_url"]==pdf and "Innova 55 B" in x["fitment_status"] for x in p["verified_oem_parts"])
s=next(x for x in sch if x["catalog_identity"]==identity)
assert pdf in s["official_document_urls"] and "705 mm" in s["source_notes"] and "800 mm" in s["source_notes"]
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 99" in b and 'versionName = "3.68.0-alpha"' in b
ET.parse(app/"app/src/main/AndroidManifest.xml")
for n in ["expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"]:
 assert read(repo/"data"/n)==read(assets/n), "data/assets mismatch "+n
print(f"ALFA 3.68 DATA AND LINK VALIDATION PASSED: 202 unique models; Comac Innova 55 B alias/variant mapped to existing Innova 55 identity; {len(pn)} unique catalogue-listed parts; OEM exploded manual, image-query coverage, serial/option cautions, exact index order, synchronized offline assets and version 99.")
