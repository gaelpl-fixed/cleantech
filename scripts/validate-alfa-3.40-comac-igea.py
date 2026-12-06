from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1]); assets=root/"app/src/main/assets"
def load(n): return json.loads((assets/n).read_text(encoding="utf-8"))
def norm(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
numatic=load("numatic_models.json"); expanded=load("expanded_manufacturer_models.json")
parts=load("machine_parts_index.json"); schematics=load("machine_schematic_index.json")
models=numatic["models"]+expanded["models"]; ids=[norm(m["brand"]+"-"+m["model"]) for m in models]
assert len(ids)==len(set(ids)),"Duplicate model IDs"
assert [p["machine_id"] for p in parts["models"]]==ids,"Parts index ordering/link mismatch"
assert [s["catalog_identity"] for s in schematics["models"]]==ids,"Schematic index ordering/link mismatch"
igea=next(m for m in models if norm(m["brand"]+"-"+m["model"])=="comac-igea")
assert len(igea["reference_image_queries"])>=13
assert len(igea["schematic_search_terms"])>=6 and len(igea["parts_search_terms"])>=6
docs={d["url"] for d in igea["official_documents"]}
manual="https://www.ifmcomac.com/mmifmcomac/Images/Comac/um/um-comac-igea-floor-scrubber.pdf"
assert manual in docs
row=next(p for p in parts["models"] if p["machine_id"]=="comac-igea")
numbers={p["part_number"] for p in row["verified_oem_parts"] if p["source_url"]==manual}
assert len(numbers)>=11,"Missing Igea manufacturer-listed part codes"
assert {"440974","441033","439888","441025","224800","224615","441023","227332","224619","440905","440904"}.issubset(numbers)
assert manual in next(s for s in schematics["models"] if s["catalog_identity"]=="comac-igea")["official_document_urls"]
ET.parse(root/"app/src/main/AndroidManifest.xml")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 71" in build and 'versionName = "3.40.0-alpha"' in build
print(f"ALFA 3.40 VALIDATION PASSED: {len(models)} models; Comac Igea linked to official manual and schematic index; 11 OEM part codes; catalog order and XML integrity checked.")
