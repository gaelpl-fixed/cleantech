from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
num=read(assets/"numatic_models.json")["models"]; exp=read(assets/"expanded_manufacturer_models.json")["models"]; parts=read(assets/"machine_parts_index.json")["models"]; sch=read(assets/"machine_schematic_index.json")["models"]
models=num+exp; ids=[slug(m["brand"]+" "+m["model"]) for m in models]
assert len(ids)==len(set(ids)); assert [x["machine_id"] for x in parts]==ids; assert [x["catalog_identity"] for x in sch]==ids
nuc=next(m for m in num if m["brand"]=="Numatic" and m["model"]=="NUC 244NX"); rc=next(m for m in num if m["brand"]=="Numatic" and m["model"]=="244NX-RC")
assert nuc["aliases"]==["NUC244NX","NUC 244 NX","NUC-244NX","244NX","244 NX"]
assert not any("244NX" in a and "RC" not in a for a in rc["aliases"])
nuc_urls={d["url"] for d in nuc["official_documents"]}; nuc_id=slug("Numatic NUC 244NX")
assert "https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf" in nuc_urls
assert "https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Aug-2024.pdf" in nuc_urls
nuc_p=next(x for x in parts if x["machine_id"]==nuc_id); assert len(nuc_p["verified_oem_parts"])>=18
nuc_s=next(x for x in sch if x["catalog_identity"]==nuc_id); assert nuc_urls.issubset(set(nuc_s["official_document_urls"]))
assert "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf" not in nuc_s["official_document_urls"]
assert "https://numaticsupport.com/technical-documents/nuc244nx-rc/" in next(x for x in sch if x["catalog_identity"]==slug("Numatic 244NX-RC"))["official_document_urls"]
next(m for m in exp if m["brand"]=="Nilfisk" and m["model"]=="SC650")
assert "https://www.nilfisk.com/media/vzgnwqp0/en-uk-sc650-parts-list-brochure.pdf" in next(x for x in sch if x["catalog_identity"]=="nilfisk-sc650")["official_document_urls"]
assert not any("SC650" in u for u in next(x for x in sch if x["catalog_identity"]=="nilfisk-sc6500")["official_document_urls"])
t=next(m for m in exp if m["brand"]=="Tennant" and m["model"]=="T350"); assert any(d["url"].endswith("/9016437.pdf") for d in t["official_documents"])
assert any(d["url"].endswith("/9016437.pdf") for d in next(x for x in sch if x["catalog_identity"]=="tennant-t350")["official_document_urls"])
main=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8"); build=(app/"app/build.gradle.kts").read_text(encoding="utf-8"); ET.parse(app/"app/src/main/AndroidManifest.xml")
for token in ["val standardNuc = loaded.firstOrNull","val machineCatalog = (bundledMachineCatalog + machineRows.map","loadOfflineVerifiedPartsFromAssets","PartsPage(Modifier.padding(padding), partCatalog, compatibilityRows, machineCatalog","Model maszyny","selectedMachineId.isBlank()","sameDiagramMachineId(selectedMachineId, \"numatic|nuc 244nx\")","EXP-001060-NUC244NX-Exploded-Drawing.pdf","Pobierz oficjalne schematy OEM NUC 244NX"]: assert token in main, token
assert "pds_b_95_rs.pdf" not in next(m for m in exp if m["brand"]=="Kärcher" and m["model"]=="B 40 RS").get("official_documents",[])
assert "versionCode = 91" in build and 'versionName = "3.60.0-alpha"' in build
for n in ["numatic_models.json","expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"]: assert read(repo/"data"/n)==read(assets/n), "canonical/package mismatch "+n
print(f"ALFA 3.60 VALIDATION PASSED: {len(models)} unique models; standard NUC in shared catalogue; >=18 NUC OEM parts; RC isolated; NUC exploded PDFs indexed; Nilfisk SC650 distinct from SC6500; Tennant T350 9016437 PDF indexed; machine selector on Parts tab; model/parts/schematic order aligned; version 91.")
