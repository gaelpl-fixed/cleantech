from pathlib import Path
import json, re, sys

root = Path(sys.argv[1])
assets = root / "app/src/main/assets"
main = (root / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
numatic = json.loads((assets / "numatic_models.json").read_text(encoding="utf-8"))
expanded = json.loads((assets / "expanded_manufacturer_models.json").read_text(encoding="utf-8"))
index = json.loads((assets / "machine_schematic_index.json").read_text(encoding="utf-8"))
parts_index = json.loads((assets / "machine_parts_index.json").read_text(encoding="utf-8"))

def norm(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

for label, data in (("Numatic", numatic), ("other manufacturers", expanded)):
    seen = set()
    for item in data["models"]:
        key = norm(item["brand"] + "-" + item["model"])
        assert key not in seen, f"{label}: duplicate {key}"
        seen.add(key)
        assert item["catalog_identity"] == key, f"{label}: wrong identity {key}"
        views = {x.get("view") for x in item.get("reference_image_queries", []) if isinstance(x, dict)}
        assert len(views) >= 9, f"{label}: missing photo angles for {key}"
        assert len(item.get("schematic_search_terms", [])) >= 3, f"{label}: no schematic queries for {key}"
        assert len(item.get("parts_search_terms", [])) >= 3, f"{label}: no parts queries for {key}"

brands = {x["brand"] for x in index["models"]}
assert len(brands) >= 8, f"manufacturer coverage collapsed: {brands}"
assert len(index["models"]) == len(numatic["models"]) + len(expanded["models"])
assert len(parts_index["models"]) == len(index["models"])
assert len(expanded["models"]) >= 110
parts_by_id = {x["machine_id"]: x for x in parts_index["models"]}
nuc_parts = parts_by_id.get("numatic-nuc-244nx", {}).get("verified_oem_parts", [])
taski150_parts = parts_by_id.get("taski-swingo-150", {}).get("verified_oem_parts", [])
taski3500_parts = parts_by_id.get("taski-swingo-3500", {}).get("verified_oem_parts", [])
assert len(nuc_parts) >= 8, "NUC 244NX OEM parts list missing"
assert len(taski150_parts) >= 8, "TASKI swingo 150 parts list missing"
assert len(taski3500_parts) >= 4, "TASKI swingo 3500 parts list missing"
assert any(x["model"] == "swingo 3500" and x["brand"] == "TASKI" for x in expanded["models"]), "TASKI swingo 3500 missing from catalog"
assert any(x["model"] == "NUC 244NX" and x.get("official_documents") for x in numatic["models"]), "NUC 244NX exploded drawing reference missing"
part_ids = {x["machine_id"] for x in parts_index["models"]}
model_ids = {x["catalog_identity"] for x in index["models"]}
assert part_ids == model_ids, "parts index is not aligned with machine catalog"
assert "val families = row.optJSONArray(\"part_families\")" in main, "generic part families not loaded into app"
assert 'val internalId = "KAT-"' in main, "generic part families need unique non-OEM IDs"
assert "partRows.map { it.toModel() } + parts" in main, "bundled parts suppressed by Room records"
assert "loadIndexedOemParts(this@MainActivity)" in main, "indexed OEM parts must use the Activity context"
assert "loadIndexedOemParts(appContext)" not in main, "unresolved appContext reference in OEM parts import"
assert "private fun balancedMachineCandidates(" in main
assert "balancedMachineCandidates(visualCatalog, ocrMatches, 18)" in main
assert "for (machine in queryMachines.take(18))" in main
assert "val catalogCandidates = queryMachines.flatMap { machine ->" in main
assert 'versionCode = 64' in build and 'versionName = "3.33.0-alpha"' in build
print(f"ALFA 3.33 validation passed: {len(numatic['models'])} Numatic + {len(expanded['models'])} other models, {len(brands)} brands; 9 photo angles and schematic/parts index for every model.")
