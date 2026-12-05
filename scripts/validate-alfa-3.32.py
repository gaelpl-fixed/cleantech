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
part_ids = {x["machine_id"] for x in parts_index["models"]}
model_ids = {x["catalog_identity"] for x in index["models"]}
assert part_ids == model_ids, "parts index is not aligned with machine catalog"
assert "private fun balancedMachineCandidates(" in main
assert "balancedMachineCandidates(visualCatalog, ocrMatches, 18)" in main
assert "for (machine in queryMachines.take(18))" in main
assert "val catalogCandidates = queryMachines.flatMap { machine ->" in main
assert 'versionCode = 64' in build and 'versionName = "3.33.0-alpha"' in build
print(f"ALFA 3.33 validation passed: {len(numatic['models'])} Numatic + {len(expanded['models'])} other models, {len(brands)} brands; 9 photo angles and schematic/parts index for every model.")
