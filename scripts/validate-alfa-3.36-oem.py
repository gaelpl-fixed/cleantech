from pathlib import Path
import json, re, sys, xml.etree.ElementTree as ET

root = Path(sys.argv[1])
assets = root / "app/src/main/assets"
main = (root / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
ET.parse(root / "app/src/main/AndroidManifest.xml")

def load(name):
    path = assets / name
    assert path.is_file() and path.stat().st_size > 20, f"Missing/empty asset: {name}"
    return json.loads(path.read_text(encoding="utf-8"))

def norm(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")

numatic = load("numatic_models.json")
expanded = load("expanded_manufacturer_models.json")
schematics = load("machine_schematic_index.json")
parts = load("machine_parts_index.json")
models = numatic["models"] + expanded["models"]
ids = [norm(x["brand"] + "-" + x["model"]) for x in models]
assert len(ids) == len(set(ids)), "Duplicate brand/model identity"
assert len(schematics["models"]) == len(models), "Schematic index/model count mismatch"
assert len(parts["models"]) == len(models), "Parts index/model count mismatch"
assert {x["catalog_identity"] for x in schematics["models"]} == set(ids), "Schematic index identity mismatch"
assert {x["machine_id"] for x in parts["models"]} == set(ids), "Parts index identity mismatch"

for model in models:
    identity = norm(model["brand"] + "-" + model["model"])
    assert model["catalog_identity"] == identity, f"Bad catalog identity: {identity}"
    views = {x.get("view") for x in model.get("reference_image_queries", []) if isinstance(x, dict)}
    assert len(views) >= 9, f"Insufficient camera/gallery image-query angles: {identity}"
    assert len(model.get("schematic_search_terms", [])) >= 3, f"Missing schematic search terms: {identity}"
    assert len(model.get("parts_search_terms", [])) >= 3, f"Missing parts search terms: {identity}"
    for url in model.get("official_document_urls", []):
        assert url.startswith("https://"), f"Unsafe OEM document URL: {identity}"
    for doc in model.get("official_documents", []):
        assert doc.get("url", "").startswith("https://"), f"Invalid OEM UI document URL: {identity}"

parts_by_id = {x["machine_id"]: x for x in parts["models"]}
for row in parts["models"]:
    assert row["brand"] and row["model"]
    assert len(row.get("part_families", [])) >= 8, f"Part family coverage missing: {row['machine_id']}"
    for item in row.get("verified_oem_parts", []):
        assert item.get("part_number") and item.get("name")
        assert item.get("source_url", "").startswith("https://")
    for family in row["part_families"]:
        assert family.get("category")
        if family.get("fitment_status") == "verified":
            assert family.get("part_number") and family.get("source_url", "").startswith("https://")

# Regression checks for important machine/document/parts joins.
for identity in ("numatic-nuc-244nx", "numatic-ttb3045nx-r", "nilfisk-sc550", "nilfisk-sc750", "nilfisk-sc100"):
    assert identity in set(ids), f"Required model missing: {identity}"
assert len(parts_by_id["numatic-nuc-244nx"].get("verified_oem_parts", [])) >= 8, "NUC 244NX OEM parts regression"
assert len(parts_by_id["numatic-ttb3045nx-r"].get("verified_oem_parts", [])) >= 3, "TTB3045NX-R OEM accessory mapping regression"
assert len(parts_by_id["nilfisk-sc550"].get("verified_oem_parts", [])) >= 4, "SC550 accessory mapping regression"
assert len(parts_by_id["nilfisk-sc100"].get("verified_oem_parts", [])) >= 4, "SC100 accessory mapping regression"
assert len(parts_by_id["nilfisk-sc650"].get("verified_oem_parts", [])) >= 8, "SC650 OEM parts mapping regression"
assert len(parts_by_id["tennant-t300"].get("verified_oem_parts", [])) >= 7, "Tennant T300 OEM parts mapping regression"
assert len(parts_by_id["tennant-t300e"].get("verified_oem_parts", [])) >= 7, "Tennant T300e OEM parts mapping regression"
for identity in ("numatic-tt4045", "numatic-tt4055", "numatic-trl720", "numatic-tvl850"):
    assert identity in set(ids), f"New Numatic model missing: {identity}"
    assert len(parts_by_id[identity].get("verified_oem_parts", [])) >= 3, f"Numatic OEM parts missing: {identity}"
for identity in ("numatic-tbl4045", "numatic-tbl4055", "numatic-tbl4055t", "numatic-tbl6055", "numatic-tbl6055t", "numatic-ttb1840nx-r", "numatic-ttb3045nx-r", "numatic-440nx", "numatic-440nx-flex", "numatic-440nx-drive"):
    assert len(parts_by_id[identity].get("verified_oem_parts", [])) >= 2, f"Existing Numatic parts not enriched: {identity}"
assert any("sc650-parts-list-brochure.pdf" in u for u in next(x for x in models if x["model"] == "SC650")["official_document_urls"]), "SC650 OEM parts manual missing"
assert any("9014524.pdf" in u for u in next(x for x in models if x["model"] == "T300e")["official_document_urls"]), "T300e OEM parts manual missing"
assert any("tvl850" in u for u in next(x for x in models if x["model"] == "TVL850")["official_document_urls"]), "TVL850 support drawings missing"
assert any("trl720" in u for u in next(x for x in models if x["model"] == "TRL720")["official_document_urls"]), "TRL720 support drawings missing"
assert len(parts_by_id["tennant-t16"].get("verified_oem_parts", [])) >= 7, "Tennant T16 OEM part mapping regression"
assert any("9016438.pdf" in u for u in next(x for x in models if x["model"] == "T350")["official_document_urls"]), "Tennant T350 OEM manual missing"
assert any("915935-TBL4045-4055-4055T-World-Manual.pdf" in u for u in next(x for x in models if x["model"] == "TBL4055")["official_document_urls"]), "TBL4055 OEM manual/diagram link missing"

# Photo-recognition pipeline smoke checks: catalog prompts, balanced OCR merge,
# and multi-brand online image search must remain connected to the bundled data.
assert "expanded_manufacturer_models.json" in main
assert "balancedMachineCandidates(visualCatalog, ocrMatches, 18)" in main
assert "val source = (preferred + catalog)" in main
assert "searchOnlineMachineImagesMulti(queries)" in main
assert "visualFeatureSimilarity(currentVisualFeatures, descriptor)" in main
assert "visualHashSimilarity(currentVisualHash, photo.visualHash)" in main
assert "for (machine in queryMachines.take(18))" in main
assert "loadIndexedOemParts(this@MainActivity)" in main
assert "officialDocumentsForMachine(context, machine)" in main
assert "diagrams.filter { sameDiagramMachineId(it.machineId, selectedMachineId) }" in main
assert "versionCode = 67" in build and 'versionName = "3.36.0-alpha"' in build

# Candidate-selection simulation: OCR hit from one brand must not hide others.
def balanced(preferred, catalog, limit=18):
    merged, seen = [], set()
    for item in preferred + catalog:
        key = (item["brand"].lower(), item["model"].lower())
        if key not in seen:
            seen.add(key); merged.append(item)
    groups = {}
    for item in merged:
        groups.setdefault(item["brand"].lower(), []).append(item)
    result, depth = [], 0
    brands = sorted(groups)
    while len(result) < limit:
        added = False
        for brand in brands:
            if depth < len(groups[brand]):
                result.append(groups[brand][depth]); added = True
                if len(result) >= limit: break
        if not added: break
        depth += 1
    return result

pool = [{"brand": b, "model": f"m{i}"} for b in ["Numatic","Nilfisk","Tennant","Hako","Kärcher","Comac"] for i in range(4)]
result = balanced([{"brand":"TASKI","model":"swingo 455"}], pool)
assert len({x["brand"] for x in result}) >= 6, "OCR fallback suppressed manufacturers"
assert any(x["brand"] == "Numatic" for x in result), "Numatic fallback missing"

print(f"ALFA 3.36 tests PASSED: {len(numatic['models'])} Numatic + {len(expanded['models'])} cross-brand models; {len(schematics['models'])} schematic links; {len(parts['models'])} machine/parts mappings; {sum(len(x.get('verified_oem_parts', [])) for x in parts['models'])} source-backed OEM part records; recognition/diagram/parts consistency smoke tests passed.")
