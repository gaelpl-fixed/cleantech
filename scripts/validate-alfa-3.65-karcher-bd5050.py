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
identity="k-rcher-bd-50-50-c"
parts_url="https://d2z4qs2e3spnc1.cloudfront.net/product_file/file/2954/karcher-bd-50-50-walk-behind-floor-scrubber-parts-manual.pdf"
official_url="https://s1.kaercher-media.com/media/file/232125/pro_manual_pdf_bd_43_25_c_classic_bp_bd_50_50_c_classic_202402.pdf"
m=next(x for x in exp if x["catalog_identity"]==identity)
docs={x["url"]:x for x in m["official_documents"]}
assert docs[parts_url]["document_type"]=="oem_spare_parts_catalogue_third_party_hosted"
assert docs[official_url]["document_type"]=="official_operator_manual"
p=next(x for x in parts if x["machine_id"]==identity)
pn={x["part_number"] for x in p["verified_oem_parts"]}
assert len(pn)>=85, len(pn)
assert {"9.753-007.0","4.035-420.0","9.755-519.0","9.755-478.0","9.755-479.0","6.472-004.0","9.755-484.0","9.763-081.0","9.755-490.0","9.753-021.0","9.763-188.0","6.273-213.0"}.issubset(pn)
s=next(x for x in sch if x["catalog_identity"]==identity)
assert parts_url in s["official_document_urls"] and official_url in s["official_document_urls"]
assert "1.127-001.0" in s["source_notes"] and "externally hosted" in s["source_notes"]
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 96" in b and 'versionName = "3.65.0-alpha"' in b
ET.parse(app/"app/src/main/AndroidManifest.xml")
for n in ["expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"]:
 assert read(repo/"data"/n)==read(assets/n), "data/assets mismatch "+n
print(f"ALFA 3.65 VALIDATION PASSED: 201 unique models; Kärcher BD 50/50 C Bp Classic type 1.127-001.0 has {len(pn)} unique catalogue part numbers; exploded catalogue and official manufacturer manual correctly distinguished; model/index ordering and assets synchronized; version 96.")
