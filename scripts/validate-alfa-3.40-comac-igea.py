from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET

root=Path(sys.argv[1])
assets=root/"app/src/main/assets"
def load(n):
    path=assets/n
    assert path.is_file() and path.stat().st_size>20, f"Missing or empty asset: {n}"
    return json.loads(path.read_text(encoding="utf-8"))
def norm(s):
    return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")

numatic=load("numatic_models.json")
expanded=load("expanded_manufacturer_models.json")
parts=load("machine_parts_index.json")
schematics=load("machine_schematic_index.json")
models=numatic["models"]+expanded["models"]
ids=[norm(m["brand"]+"-"+m["model"]) for m in models]
assert len(ids)==len(set(ids)),"Duplicate model IDs"

part_ids=[p["machine_id"] for p in parts["models"]]
if part_ids != ids:
    mismatch=[(i,ids[i] if i<len(ids) else "<missing>",part_ids[i] if i<len(part_ids) else "<missing>") for i in range(max(len(ids),len(part_ids))) if i>=len(ids) or i>=len(part_ids) or ids[i]!=part_ids[i]]
    raise AssertionError(f"Parts index ordering/link mismatch; model_count={len(ids)} parts_count={len(part_ids)} first_diffs={mismatch[:12]}")
assert [s["catalog_identity"] for s in schematics["models"]]==ids,"Schematic index ordering/link mismatch"

# Equal minimum coverage for every model, not just the newly added one.
required_views={"front","left-side","right-side","rear","controls","nameplate","brush-deck","squeegee","tank","front-left","front-right","rear-left","rear-right"}
parts_by_id={p["machine_id"]:p for p in parts["models"]}
schematics_by_id={s["catalog_identity"]:s for s in schematics["models"]}
for model,identity in zip(models,ids):
    views={q.get("view") for q in model.get("reference_image_queries",[]) if isinstance(q,dict)}
    assert required_views.issubset(views),f"Unequal image-reference coverage: {identity}"
    assert len(model.get("schematic_search_terms",[]))>=6,f"Insufficient schematic search coverage: {identity}"
    assert len(model.get("parts_search_terms",[]))>=6,f"Insufficient parts search coverage: {identity}"
    part_row=parts_by_id[identity]
    assert len(part_row.get("part_families",[]))>=12,f"Insufficient generic parts coverage: {identity}"
    numbers=[p.get("part_number") for p in part_row.get("verified_oem_parts",[])]
    assert len(numbers)==len(set(numbers)),f"Duplicate OEM part number: {identity}"
    for part in part_row.get("verified_oem_parts",[]):
        assert part.get("part_number") and part.get("name") and part.get("source_url","").startswith("https://"),f"Untraceable OEM part: {identity}"
    assert len(schematics_by_id[identity].get("schematic_search_terms",[]))>=6,f"Missing indexed schematic terms: {identity}"
    assert len(schematics_by_id[identity].get("parts_search_terms",[]))>=6,f"Missing indexed parts terms: {identity}"

igea=next(m for m in models if norm(m["brand"]+"-"+m["model"])=="comac-igea")
assert len(igea["reference_image_queries"])>=13
docs={d["url"] for d in igea["official_documents"]}
manual="https://www.ifmcomac.com/mmifmcomac/Images/Comac/um/um-comac-igea-floor-scrubber.pdf"
assert manual in docs
assert manual+"#page=12" in docs and manual+"#page=13" in docs
assert "https://agapit.pl/maszyna-czyszczaca-comac-igea" in docs
row=parts_by_id["comac-igea"]
numbers={p["part_number"] for p in row["verified_oem_parts"] if p["source_url"]==manual}
required_numbers={"440974","441033","439888","441025","224800","224615","441023","227332","224619","440905","440904"}
assert required_numbers.issubset(numbers),"Missing manufacturer-listed Comac Igea part codes"
assert manual in schematics_by_id["comac-igea"]["official_document_urls"]

ET.parse(root/"app/src/main/AndroidManifest.xml")
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
db=(root/"app/src/main/java/pl/cleantech/app/CatalogDatabase.kt").read_text(encoding="utf-8")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "searchOnlineMachineImagesMulti(queries)" in main
assert "visualFeatureSimilarity(currentVisualFeatures, descriptor)" in main
assert "balancedMachineCandidates(visualCatalog, ocrMatches, 18)" in main
assert 'var selectedMachineId by remember { mutableStateOf("") }' in main
assert "shuffled(kotlin.random.Random(System.nanoTime()))" in main
assert "machine_image_references" in db and "observeMachineImages()" in db
assert "versionCode = 71" in build and 'versionName = "3.40.0-alpha"' in build

print(f"ALFA 3.40 FULL VALIDATION PASSED: {len(models)} models; equal image/schematic/parts coverage; ordered model links; Comac Igea official manual and 11 OEM codes; recognition and offline reference-storage code checks; Android XML integrity.")
