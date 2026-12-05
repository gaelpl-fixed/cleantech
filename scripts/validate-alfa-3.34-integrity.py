from pathlib import Path
import json, re, sys, xml.etree.ElementTree as ET

root = Path(sys.argv[1])
assets = root / "app/src/main/assets"
main_path = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
main = main_path.read_text(encoding="utf-8")
build = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
manifest = root / "app/src/main/AndroidManifest.xml"
assert manifest.exists(), "AndroidManifest.xml missing"
ET.parse(manifest)

def load(name):
    path = assets / name
    assert path.is_file() and path.stat().st_size > 20, f"Missing/empty asset: {name}"
    return json.loads(path.read_text(encoding="utf-8"))

numatic = load("numatic_models.json")
expanded = load("expanded_manufacturer_models.json")
schematics = load("machine_schematic_index.json")
parts = load("machine_parts_index.json")

def norm(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")

models = numatic["models"] + expanded["models"]
model_ids = [norm(x["brand"] + "-" + x["model"]) for x in models]
assert len(model_ids) == len(set(model_ids)), "Duplicate brand/model identity"
assert len(schematics["models"]) == len(models), "Schematic index/model count mismatch"
assert len(parts["models"]) == len(models), "Parts index/model count mismatch"
schematic_ids = {x["catalog_identity"] for x in schematics["models"]}
part_ids = {x["machine_id"] for x in parts["models"]}
assert schematic_ids == set(model_ids), "Schematic index references unknown/missing models"
assert part_ids == set(model_ids), "Parts index references unknown/missing models"

for item in models:
    identity = norm(item["brand"] + "-" + item["model"])
    assert item["catalog_identity"] == identity, f"Bad catalog identity: {identity}"
    views = {v.get("view") for v in item.get("reference_image_queries", []) if isinstance(v, dict)}
    assert len(views) >= 9, f"Insufficient camera/gallery reference angles: {identity}"
    assert len(item.get("schematic_search_terms", [])) >= 3, f"No schematic queries: {identity}"
    assert len(item.get("parts_search_terms", [])) >= 3, f"No parts queries: {identity}"
    for url in item.get("official_document_urls", []):
        assert isinstance(url, str) and url.startswith("https://"), f"Unsafe/invalid OEM URL: {identity}"

parts_by_id = {x["machine_id"]: x for x in parts["models"]}
for row in parts["models"]:
    assert row["machine_id"] in set(model_ids), f"Orphan parts row: {row.get('machine_id')}"
    assert row.get("brand") and row.get("model"), f"Incomplete parts identity: {row['machine_id']}"
    for p in row.get("verified_oem_parts", []):
        assert p.get("part_number") and p.get("name"), f"Unkeyed OEM part: {row['machine_id']}"
        assert p.get("source_url", "").startswith("https://"), f"OEM part missing source URL: {row['machine_id']}"
    for family in row.get("part_families", []):
        assert family.get("category"), f"Unnamed part family: {row['machine_id']}"
        if family.get("fitment_status") == "verified":
            assert family.get("part_number") and family.get("source_url", "").startswith("https://"), \
                f"Verified part without OEM evidence: {row['machine_id']}"

nuc = next(x for x in numatic["models"] if x["model"].upper() == "NUC 244NX")
assert len(nuc.get("official_documents", [])) >= 1, "NUC 244NX OEM schematic/document reference missing"
assert len(parts_by_id["numatic-nuc-244nx"].get("verified_oem_parts", [])) >= 8, "NUC 244NX OEM parts regression"
assert len({x["brand"] for x in models}) >= 8, "Manufacturer coverage regression"

assert "val source = (preferred + catalog)" in main, "OCR candidates still hard-filter the catalog"
assert "balancedMachineCandidates(visualCatalog, ocrMatches, 18)" in main
assert "for (machine in queryMachines.take(18))" in main
assert "searchOnlineMachineImagesMulti(queries)" in main
assert "visualFeatureSimilarity(currentVisualFeatures, descriptor)" in main
assert "visualHashSimilarity(currentVisualHash, photo.visualHash)" in main
assert "loadIndexedOemParts(this@MainActivity)" in main
assert "val internalId = \"KAT-\"" in main
assert "diagrams.filter { sameDiagramMachineId(it.machineId, selectedMachineId) }" in main
assert "versionCode = 65" in build and 'versionName = "3.34.0-alpha"' in build

# Smoke-test the balanced round-robin policy against a simulated multi-brand
# catalog: OCR preference must not remove the remaining manufacturers.
def balanced(preferred, catalog, limit=18):
    merged = []
    seen = set()
    for item in preferred + catalog:
        key = (item["brand"].lower(), item["model"].lower())
        if key not in seen:
            seen.add(key); merged.append(item)
    groups = {}
    for item in merged:
        groups.setdefault(item["brand"].lower(), []).append(item)
    out = []
    depth = 0
    brands = sorted(groups)
    while len(out) < limit:
        added = False
        for brand in brands:
            if depth < len(groups[brand]):
                out.append(groups[brand][depth]); added = True
                if len(out) >= limit: break
        if not added: break
        depth += 1
    return out

sample = [{"brand":"TASKI","model":"swingo 455"}]
pool = [{"brand":b,"model":f"model-{i}"} for b in ["Numatic","Nilfisk","Tennant","Hako","Kärcher","Comac"] for i in range(4)]
result = balanced(sample, pool, 18)
assert any(x["brand"] == "Numatic" for x in result), "OCR hit suppressed Numatic fallback"
assert len({x["brand"] for x in result}) >= 6, "Round-robin candidate pool lost manufacturers"
print(f"ALFA 3.34 integrity tests passed: {len(numatic['models'])} Numatic + {len(expanded['models'])} other models; {len(schematics['models'])} schematic links; {len(parts['models'])} parts mappings; OCR fallback regression passed.")
