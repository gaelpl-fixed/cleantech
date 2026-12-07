from pathlib import Path
import json, re, sys, xml.etree.ElementTree as ET
root = Path(sys.argv[1])
assets = root / "app/src/main/assets"
main = (root / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
seed = (root / "app/src/main/java/pl/cleantech/app/OfflineCatalogSeeder.kt").read_text(encoding="utf-8")
build = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
ET.parse(root / "app/src/main/AndroidManifest.xml")
def load(name): return json.loads((assets / name).read_text(encoding="utf-8"))
numatic = load("numatic_models.json")["models"]
expanded = load("expanded_manufacturer_models.json")["models"]
parts = load("machine_parts_index.json")["models"]
schematics = load("machine_schematic_index.json")["models"]
models = numatic + expanded
norm = lambda x: re.sub(r"[^a-z0-9]+", "-", x.lower()).strip("-")
ids = [norm(m["brand"] + "-" + m["model"]) for m in models]
assert len(ids) == len(set(ids)), "duplicate catalog model identity"
assert len(models) >= 198, "catalog unexpectedly small: " + str(len(models))
assert [p["machine_id"] for p in parts] == ids, "parts index order/link mismatch"
assert [s["catalog_identity"] for s in schematics] == ids, "schematic index order/link mismatch"
total_families = 0
total_oem = 0
for model, part, schematic in zip(models, parts, schematics):
    assert part["machine_id"] == schematic["catalog_identity"] == norm(model["brand"] + "-" + model["model"])
    families = part.get("part_families", [])
    total_families += len(families)
    total_oem += len(part.get("verified_oem_parts", []))
    assert len(families) >= 22, "part families missing: " + part["machine_id"]
    assert len(model.get("parts_search_terms", [])) >= 10
    assert len(model.get("schematic_search_terms", [])) >= 10
    urls = {d.get("url") for d in model.get("official_documents", []) if d.get("url", "").startswith("https://")}
    assert urls.issubset(set(schematic.get("official_document_urls", [])))
    for item in part.get("verified_oem_parts", []):
        assert item.get("part_number") and item.get("source_url", "").startswith("https://")
assert "seedOfflineCatalogIndexes(applicationContext, dao)" in main
assert "importPartsWithoutOverwrite" in seed and "insertCompatibilityWithoutOverwrite" in seed
assert "Rodzina wyszukiwawcza — nie jest numerem OEM" in seed
assert "Drzewo identyfikacji" in main and "identificationTree.forEach" in main
assert "loadOfflineSchematicSearchTerms" in main and "machine_schematic_index.json" in seed
assert "InputImage.fromBitmap(visualBitmapForTasks, 0)" in main
assert "InputImage.fromFilePath(context, uri)" not in main
assert "visualTasksRemaining.decrementAndGet()" in main
assert "if (processing) { statusMessage" in main
assert "val partCatalog = (partRows.map { it.toModel() } + parts).distinctBy" in main
assert "versionCode = 87" in build and 'versionName = "3.56.0-alpha"' in build
print("ALFA 3.56 VALIDATION PASSED: " + str(len(models)) + " models; " + str(len(set(m["brand"] for m in models))) + " brands; " + str(total_families) + " part families; " + str(total_oem) + " OEM part records; model links, Room seeding, tree, schematic index, ML Kit memory bounds and manifest checked.")
