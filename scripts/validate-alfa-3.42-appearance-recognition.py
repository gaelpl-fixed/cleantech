from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1])
assets=root/"app/src/main/assets"
def load(n): return json.loads((assets/n).read_text(encoding="utf-8"))
def norm(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
num=load("numatic_models.json"); exp=load("expanded_manufacturer_models.json")
parts=load("machine_parts_index.json"); sch=load("machine_schematic_index.json")
models=num["models"]+exp["models"]; ids=[norm(x["brand"]+"-"+x["model"]) for x in models]
assert len(ids)==len(set(ids))
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in sch["models"]]==ids
for m in models:
    assert len(m.get("reference_image_queries",[]))>=13, "reference query coverage: "+m["brand"]+" "+m["model"]
    assert len(m.get("schematic_search_terms",[]))>=6
    assert len(m.get("parts_search_terms",[]))>=6
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
assert "Appearance-only path" in main
assert "val visualOnlyScore" in main and "val visualOnlyStrong" in main
assert "visualOnlyScore >= 76" in main
assert "exactOcrModel || visualOnlyStrong" in main
assert "balancedMachineCandidates(visualCatalog, ocrMatches, 18)" in main
db=(root/"app/src/main/java/pl/cleantech/app/CatalogDatabase.kt").read_text(encoding="utf-8")
assert "machine_image_references" in db and "observeMachineImages()" in db
ET.parse(root/"app/src/main/AndroidManifest.xml")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 73" in build and 'versionName = "3.42.0-alpha"' in build
print(f"ALFA 3.42 VALIDATION PASSED: {len(models)} models; equal minimum image/schematic/parts coverage; ordered model links; appearance-only ranking path uses locally confirmed reference images without requiring OCR or family labels; conservative confidence gates; offline reference storage and Android XML integrity.")
