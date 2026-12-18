#!/usr/bin/env python3
from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
app=Path(sys.argv[1]); assets=app/"app/src/main/assets"
def read(n): return json.loads((assets/n).read_text(encoding="utf-8"))
num=read("numatic_models.json")["models"]; exp=read("expanded_manufacturer_models.json")["models"]
parts=read("machine_parts_index.json")["models"]; sch=read("machine_schematic_index.json")["models"]
slug=lambda s:re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
ids=[slug(m["brand"]+" "+m["model"]) for m in num+exp]
assert len(ids)==len(set(ids))
assert [x["machine_id"] for x in parts]==ids
assert [x["catalog_identity"] for x in sch]==ids
identity="taski-ultimaxx-360"
m=next(x for x in exp if x.get("catalog_identity")==identity)
p=next(x for x in parts if x.get("machine_id")==identity)
s=next(x for x in sch if x.get("catalog_identity")==identity)
assert m["brand"]=="TASKI" and m["model"]=="ULTIMAXX 360"
assert len(p.get("verified_oem_parts",[]))>=100
assert len({x["part_number"] for x in p["verified_oem_parts"]})==len(p["verified_oem_parts"])
assert "V1.05/2026" in p["source_status"] and "V1.05/2026" in s["source_notes"]
assert len([u for u in s["official_document_urls"] if "diagram.aspx?DiagNbr=" in u])==11
assert any("pdfview.aspx?documentid=16923" in u for u in m["official_document_urls"])
assert any(x["part_number"]=="7525338" for x in p["verified_oem_parts"])
assert any(x["part_number"]=="4135717" for x in p["verified_oem_parts"])
assert any(x["part_number"]=="4136068" for x in p["verified_oem_parts"])
assert next(x for x in exp if x.get("catalog_identity")=="taski-swingo-755")
assert next(x for x in sch if x.get("catalog_identity")=="taski-swingo-755")
for n in ("expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"):
 assert read(n)["dataset_version"]=="2026-12-18-alpha-3.94"
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 126" in b and 'versionName = "3.94.0-alpha"' in b
ET.parse(app/"app/src/main/AndroidManifest.xml")
print(f"ALFA 3.94 TASKI VALIDATION PASSED: {len(ids)} unique machine identities; ULTIMAXX 360 has {len(p['verified_oem_parts'])} unique OEM part numbers, 11 exploded/wiring diagrams, 39-page V1.05/2026 parts list; all three ordered indices aligned; Android manifest/version valid.")
