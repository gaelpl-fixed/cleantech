from pathlib import Path
import json, re, sys, xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); assets=app/"app/src/main/assets"
slug=lambda v: re.sub(r"[^a-z0-9]+","-",v.lower()).strip("-")
def read(p): return json.loads(p.read_text(encoding="utf-8"))
num=read(assets/"numatic_models.json")["models"]; exp=read(assets/"expanded_manufacturer_models.json")["models"]
parts=read(assets/"machine_parts_index.json")["models"]; schem=read(assets/"machine_schematic_index.json")["models"]
models=num+exp; ids=[slug(m["brand"]+" "+m["model"]) for m in models]
assert len(ids)==len(set(ids))
assert [x["machine_id"] for x in parts]==ids
assert [x["catalog_identity"] for x in schem]==ids
main=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
ET.parse(app/"app/src/main/AndroidManifest.xml")
for token in ["downloadOfficialMachineDocument","officialMachineDocuments","downloadableMachinePdfs","Pobierz dostępne pliki PDF dla wybranego modelu","Dokument przekracza limit 40 MB.","%PDF-","technical_diagrams"]:
    assert token in main, token
assert "versionCode = 90" in build and 'versionName = "3.59.0-alpha"' in build
k=next(m for m in exp if m["brand"]=="Kärcher" and m["model"]=="B 40 RS")
c=next(m for m in exp if m["brand"]=="Comac" and m["model"]=="Innova 85B")
assert any(x["url"].endswith("pds_b_95_rs.pdf") for x in k["official_documents"])
assert any(x["document_type"]=="third_party_archive_manual" for x in c["documents"])
for m in exp:
    identity=m.get("catalog_identity") or slug(m["brand"]+" "+m["model"])
    row=next(x for x in schem if x["catalog_identity"]==identity)
    urls=[d.get("url","") for field in ("official_documents","documents") for d in m.get(field,[])]
    assert set(u for u in urls if u.startswith("https://")).issubset(set(row["official_document_urls"]))
for name in ("expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"):
    assert read(repo/"data"/name)==read(assets/name), "canonical/package mismatch "+name
print(f"ALFA 3.59 VALIDATION PASSED: {len(models)} models; ordered parts/schematic links; per-model PDF downloader; HTTPS, 40 MiB cap, PDF signature, local technical_diagrams storage; model document metadata synchronized; version 90.")
