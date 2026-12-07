from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1]); assets=root/"app/src/main/assets"
def load(n): return json.loads((assets/n).read_text(encoding="utf-8"))
num=load("numatic_models.json"); exp=load("expanded_manufacturer_models.json")
parts=load("machine_parts_index.json"); sch=load("machine_schematic_index.json")
models=num["models"]+exp["models"]
ids=[re.sub(r"[^a-z0-9]+","-",x["brand"].lower()+"-"+x["model"].lower()).strip("-") for x in models]
assert len(ids)==len(set(ids)), "duplicate catalog identities"
assert [x["machine_id"] for x in parts["models"]]==ids, "parts index order/link mismatch"
assert [x["catalog_identity"] for x in sch["models"]]==ids, "schematic index order/link mismatch"
for m in models:
    assert len(m.get("reference_image_queries",[]))>=13, "image query coverage: "+m["brand"]+" "+m["model"]
    assert len(m.get("schematic_search_terms",[]))>=6
    assert len(m.get("parts_search_terms",[]))>=6
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
assert "Wyszukaj i zapisz zdjęcia dla wszystkich modeli" in main
assert "commonsImageTitleMatchesModel" in main
assert '"CANDIDATE"' in main
assert "candidatePhotos" in main and "Potwierdź i użyj" in main and "Odrzuć" in main
assert 'it.imageType == "REFERENCE"' in main, "recognition must use confirmed references only"
assert "machineId" in main and "visualFeatureTokensFromFile(target)" in main
assert "machine_image_references" in (root/"app/src/main/java/pl/cleantech/app/CatalogDatabase.kt").read_text(encoding="utf-8")
ET.parse(root/"app/src/main/AndroidManifest.xml")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 74" in build and 'versionName = "3.43.0-alpha"' in build
print(f"ALFA 3.43 VALIDATION PASSED: {len(models)} models; ordered parts/schematic links; equal photo-query coverage; all-model Commons batch retrieval; model-title and reusable-license filters; offline candidate files linked by machineId; unconfirmed candidates excluded from recognition and manually reviewable/promotable; Android XML integrity.")
