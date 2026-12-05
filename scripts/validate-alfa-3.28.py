from pathlib import Path
import json, re, sys

root = Path(sys.argv[1])
main = root / "app/src/main/assets"
numatic = json.loads((main / "numatic_models.json").read_text(encoding="utf-8"))
expanded = json.loads((main / "expanded_manufacturer_models.json").read_text(encoding="utf-8"))
build = (root / "app/build.gradle.kts").read_text(encoding="utf-8")

def check_dataset(label, entries):
    ids = set()
    for item in entries:
        brand, model = item.get("brand", "").strip(), item.get("model", "").strip()
        assert brand and model, f"{label}: blank brand/model: {item}"
        identity = re.sub(r"[^a-z0-9]+", "-", f"{brand}-{model}".lower()).strip("-")
        assert item.get("catalog_identity") == identity, f"{label}: identity mismatch for {brand} {model}"
        assert identity not in ids, f"{label}: duplicate canonical model {identity}"
        ids.add(identity)
        views = {q.get("view") for q in item.get("reference_image_queries", []) if isinstance(q, dict)}
        assert len(views) >= 9, f"{label}: insufficient recognition views for {brand} {model}: {views}"
        for field in ("schematic_search_terms", "parts_search_terms"):
            terms = item.get(field, [])
            assert len(terms) >= 3, f"{label}: missing {field} for {brand} {model}"
            assert all(brand.lower() in q.lower() and model.lower() in q.lower() for q in terms), f"{label}: cross-model query leak for {brand} {model}"
    return len(ids)

n_count = check_dataset("Numatic", numatic["models"])
e_count = check_dataset("Other manufacturers", expanded["models"])
# Regression: visually similar NUC 244NX / 244NX-RC must remain separate records.
by_model = {re.sub(r"[^a-z0-9]", "", x["model"].lower()): x for x in numatic["models"]}
assert "nuc244nx" in by_model and "244nxrc" in by_model
assert by_model["nuc244nx"]["catalog_identity"] != by_model["244nxrc"]["catalog_identity"]
assert 'versionCode = 59' in build and 'versionName = "3.28.0-alpha"' in build
print(f"ALFA 3.28 data tests passed: {n_count} Numatic + {e_count} other models; per-model identity, 9-view coverage, schematic/parts query scoping and NUC 244NX vs 244NX-RC separation.")
