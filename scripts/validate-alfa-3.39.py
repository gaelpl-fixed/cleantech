from pathlib import Path
import json, re, sys, xml.etree.ElementTree as ET

root = Path(sys.argv[1])
assets = root / "app/src/main/assets"
main = (root / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
db = (root / "app/src/main/java/pl/cleantech/app/CatalogDatabase.kt").read_text(encoding="utf-8")
build = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
ET.parse(root / "app/src/main/AndroidManifest.xml")

def load(name):
    p = assets / name
    assert p.is_file() and p.stat().st_size > 20, "Missing asset: " + name
    return json.loads(p.read_text(encoding="utf-8"))

def norm(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")

numatic = load("numatic_models.json")
expanded = load("expanded_manufacturer_models.json")
parts = load("machine_parts_index.json")
schematics = load("machine_schematic_index.json")
models = numatic["models"] + expanded["models"]
ids = [norm(m["brand"] + "-" + m["model"]) for m in models]
assert len(ids) == len(set(ids)), "Duplicate model identity"
assert [x["machine_id"] for x in parts["models"]] == ids, "Parts index order/link mismatch"
assert [x["catalog_identity"] for x in schematics["models"]] == ids, "Schematic index order/link mismatch"

required_views = {"front","left-side","right-side","rear","controls","nameplate","brush-deck","squeegee","tank","front-left","front-right","rear-left","rear-right"}
for m in models:
    identity = norm(m["brand"] + "-" + m["model"])
    views = {x.get("view") for x in m.get("reference_image_queries", []) if isinstance(x, dict)}
    assert required_views.issubset(views), "Missing image angles: " + identity
    assert len(m.get("schematic_search_terms", [])) >= 6, "Missing schematic search coverage: " + identity
    assert len(m.get("parts_search_terms", [])) >= 6, "Missing parts search coverage: " + identity

parts_by_id = {x["machine_id"]: x for x in parts["models"]}
for row in parts["models"]:
    assert len(row.get("part_families", [])) >= 12, "Insufficient part families: " + row["machine_id"]
    nums = [x.get("part_number") for x in row.get("verified_oem_parts", [])]
    assert len(nums) == len(set(nums)), "Duplicate OEM part number: " + row["machine_id"]
    for part in row.get("verified_oem_parts", []):
        assert part.get("part_number") and part.get("name") and part.get("source_url","").startswith("https://"), "Untraceable OEM part: " + row["machine_id"]

by_id = {norm(m["brand"] + "-" + m["model"]): m for m in models}
assert "nilfisk-sc650" in by_id and "nilfisk-sc6500" in by_id
assert by_id["nilfisk-sc650"]["model"] != by_id["nilfisk-sc6500"]["model"]
assert len(parts_by_id["nilfisk-sc650"].get("verified_oem_parts", [])) >= 40
assert len(parts_by_id["tennant-t300"].get("verified_oem_parts", [])) >= 12
nuc_urls = set(next(x for x in schematics["models"] if x["catalog_identity"] == "numatic-nuc-244nx")["official_document_urls"])
assert len(nuc_urls) >= 5, "NUC244NX OEM resources missing from generic index"

assert "Pokaż dokumentację Numatic NUC 244NX" not in main
assert 'if (listOf("numatic|nuc 244nx"' not in main
assert "Dokumenty są wyświetlane w kolejności zapisanej w bazie." in main
assert "private fun indexedDocumentsForMachine(context: android.content.Context, machine: Machine)" in main
assert "private suspend fun downloadOfficialMachineDocument" in main
assert "Pobierz PDF-y OEM do pamięci offline" in main
assert "officialMachineDocuments.forEach" in main
assert "shuffled(kotlin.random.Random(System.nanoTime()))" in main
assert "groupBy { it.brand.trim().lowercase() }" not in main
assert 'var selectedMachineId by remember { mutableStateOf("") }' in main
assert "searchOnlineMachineImagesMulti(queries)" in main
assert "visualFeatureSimilarity(currentVisualFeatures, descriptor)" in main
assert "balancedMachineCandidates(visualCatalog, ocrMatches, 18)" in main
assert "machine_image_references" in db and "observeMachineImages()" in main
assert "versionCode = 70" in build and 'versionName = "3.39.0-alpha"' in build
print("ALFA 3.39 VALIDATION PASSED: " + str(len(models)) + " models; equal model coverage; ordered parts/schematic indexes; " +
      str(len(parts_by_id["nilfisk-sc650"]["verified_oem_parts"])) + " SC650 OEM parts; " +
      str(len(parts_by_id["tennant-t300"]["verified_oem_parts"])) + " T300 OEM parts; offline image-reference storage and generic PDF cache checked.")
