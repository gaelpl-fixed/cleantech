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
m=next(x for x in exp if x["catalog_identity"]=="taski-swingo-755")
manual="https://manuals.plus/m/ee60262dfdfc6f8f9efee8e6a2fa0968dd6b23c3ef24aabe4f77b338a4a36b35"
official="https://taski.com/taski-products/swingo-755/"
docs={x["url"]:x for x in m["official_documents"]}
assert docs[manual]["document_type"]=="oem_spare_parts_catalogue_third_party_hosted"
assert docs[official]["document_type"]=="official_product_page"
p=next(x for x in parts if x["machine_id"]=="taski-swingo-755")
pn={x["part_number"] for x in p["verified_oem_parts"]}
assert len(pn)>=55
assert {"4122573","4123132","4130377","4122529","4122528","4128714","4130739","4126924","4130411"}.issubset(pn)
s=next(x for x in sch if x["catalog_identity"]=="taski-swingo-755")
assert manual in s["official_document_urls"] and official in s["official_document_urls"]
assert "third party" in s["source_notes"].lower()
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 95" in b and 'versionName = "3.64.0-alpha"' in b
ET.parse(app/"app/src/main/AndroidManifest.xml")
for n in ["expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"]:
 assert read(repo/"data"/n)==read(assets/n), "data/assets mismatch "+n
print("ALFA 3.64 VALIDATION PASSED: 201 unique models; TASKI swingo 755 B exploded parts catalogue indexed with >=55 unique OEM part numbers; official product page and third-party-hosted OEM document correctly distinguished; model/index ordering and assets synchronized; version 95.")
