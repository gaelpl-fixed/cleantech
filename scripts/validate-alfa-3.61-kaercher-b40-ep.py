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
identity=slug("Kärcher B 40 Ep"); url="https://s1.kaercher-media.com/documents/manuals/raw/002/BTA-5278787-002-03.pdf"
m=next(x for x in exp if x["catalog_identity"]==identity)
assert m["model"]=="B 40 Ep" and m["brand"]=="Kärcher"
assert any(d["url"]==url and d["document_type"]=="manufacturer_exploded_parts_pdf" for d in m["official_documents"])
assert url in next(x for x in sch if x["catalog_identity"]==identity)["official_document_urls"]
assert next(x for x in parts if x["machine_id"]==identity)["verified_oem_parts"]==[]
assert not any("BTA-5278787-002-03.pdf" in d.get("url","") for x in exp if x["model"]=="B 40 W" for d in x.get("official_documents",[]))
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
assert main.exists()
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 92" in b and 'versionName = "3.61.0-alpha"' in b
ET.parse(app/"app/src/main/AndroidManifest.xml")
for n in ["expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"]:
 assert read(repo/"data"/n)==read(assets/n), "data/assets mismatch "+n
print(f"ALFA 3.61 VALIDATION PASSED: {len(ids)} unique models; B 40 Ep has dedicated official exploded PDF; B 40 W remains separate; parts and schematic indices aligned; no unverified OEM numbers added; version 92.")
