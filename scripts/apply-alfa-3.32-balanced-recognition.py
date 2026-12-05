from pathlib import Path
import json, re, sys

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
main = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected 1 anchor, found {count}")
    source = source.replace(old, new, 1)

# A round-robin candidate pool prevents the first brand/model in Room or assets
# from monopolizing online image retrieval. OCR-ranked candidates retain their
# order within each manufacturer; no-OCR fallback samples every manufacturer.
helper = r"""
private fun balancedMachineCandidates(
    catalog: List<Machine>,
    preferred: List<Machine>,
    limit: Int = 18
): List<Machine> {
    val source = (if (preferred.isNotEmpty()) preferred else catalog)
        .distinctBy { "${it.brand.trim().lowercase()}|${it.model.trim().lowercase()}" }
    val byBrand = source.groupBy { it.brand.trim().lowercase() }
    val brands = byBrand.keys.sorted()
    val result = mutableListOf<Machine>()
    var depth = 0
    while (result.size < limit) {
        var added = false
        for (brand in brands) {
            val candidate = byBrand[brand]?.getOrNull(depth)
            if (candidate != null) {
                result += candidate
                added = true
                if (result.size >= limit) break
            }
        }
        if (!added) break
        depth++
    }
    return result
}

"""
anchor = "private fun sameDiagramMachineId("
if source.count(anchor) != 1:
    raise SystemExit("balanced candidate helper insertion point missing")
source = source.replace(anchor, helper + anchor, 1)

replace_once(
'''            val queryMachines = if (ocrMatches.isNotEmpty()) ocrMatches.take(4)
                else machineCatalog.filter { it.productGroup in visualGroups }.take(4)''',
'''            val visualCatalog = if (visualGroups.isEmpty()) machineCatalog
                else machineCatalog.filter { it.productGroup in visualGroups }
            val queryMachines = balancedMachineCandidates(visualCatalog, ocrMatches, 18)''',
"manufacturer-balanced online fallback"
)
replace_once(
'''            val catalogCandidates = ocrMatches.take(4).flatMap { machine ->''',
'''            val catalogCandidates = balancedMachineCandidates(machineCatalog, ocrMatches, 18).flatMap { machine ->''',
"balanced model candidate retrieval"
)
replace_once(
'''                for (machine in ocrMatches.take(3)) {''',
'''                for (machine in balancedMachineCandidates(machineCatalog, ocrMatches, 18)) {''',
"balanced per-model reference image retrieval"
)
replace_once(
'''                for (machine in queryMachines.take(4)) {''',
'''                for (machine in queryMachines.take(18)) {''',
"expanded balanced online reference prompts"
)

# Normalize both manufacturer datasets. Search prompts are metadata, not claims
# that a photo or PDF has been downloaded. Only explicitly supplied OEM URLs are
# retained as documents; no fictitious manuals or parts are created.
views = {
    "front": "front full machine view",
    "left-side": "left side full machine view",
    "right-side": "right side full machine view",
    "rear": "rear full machine view",
    "controls": "operator controls and handle close up",
    "nameplate": "rating plate model serial number close up",
    "brush-deck": "brush deck underside close up",
    "squeegee": "squeegee assembly close up",
    "tank": "clean and recovery tank detail",
}
for filename in ("numatic_models.json", "expanded_manufacturer_models.json"):
    path = repo / "data" / filename
    data = json.loads(path.read_text(encoding="utf-8"))
    models = data.get("models", [])
    for item in models:
        brand, model = item.get("brand", "").strip(), item.get("model", "").strip()
        if not brand or not model:
            raise SystemExit(f"Invalid model record in {filename}: {item!r}")
        key = f"{brand} {model}"
        refs = item.setdefault("reference_image_queries", [])
        present = {x.get("view") for x in refs if isinstance(x, dict)}
        for view, detail in views.items():
            if view not in present:
                refs.append({"view": view, "query": f"{key} floor cleaning machine {detail}"})
        item["schematic_search_terms"] = list(dict.fromkeys(
            item.get("schematic_search_terms", []) + [
                f"{key} official exploded parts diagram",
                f"{key} official wiring electrical schematic",
                f"{key} manufacturer service manual technical drawing",
            ]
        ))
        item["parts_search_terms"] = list(dict.fromkeys(
            item.get("parts_search_terms", []) + [
                f"{key} official OEM spare parts catalog",
                f"{key} brushes pads squeegee blades filters replacement parts",
                f"{key} parts list exploded view",
            ]
        ))
        item["catalog_identity"] = re.sub(r"[^a-z0-9]+", "-", key.lower()).strip("-")
        item["data_status"] = item.get("data_status") or (
            "Indeks modelu i zapytań wyszukiwawczych; dokumenty i kompatybilność części "
            "wymagają potwierdzenia w dokumentacji OEM dla wariantu i numeru seryjnego."
        )
    data["dataset_version"] = "2026-12-05-alpha-3.32"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assets = app / "app/src/main/assets"
    assets.mkdir(parents=True, exist_ok=True)
    (assets / filename).write_text(path.read_text(encoding="utf-8"), encoding="utf-8")

# A cross-manufacturer offline index is bundled with the app. It lists every
# machine and its model-specific diagram/parts queries, and only known OEM URLs.
all_models = []
for filename in ("numatic_models.json", "expanded_manufacturer_models.json"):
    data = json.loads((repo / "data" / filename).read_text(encoding="utf-8"))
    for item in data.get("models", []):
        all_models.append({
            "brand": item["brand"],
            "model": item["model"],
            "catalog_identity": item["catalog_identity"],
            "official_document_urls": item.get("official_document_urls", []),
            "schematic_search_terms": item.get("schematic_search_terms", []),
            "parts_search_terms": item.get("parts_search_terms", []),
        })
index = {"schema_version": 1, "dataset_version": "2026-12-05-alpha-3.32", "models": all_models}
(repo / "data" / "machine_schematic_index.json").write_text(
    json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
assets = app / "app/src/main/assets"
assets.mkdir(parents=True, exist_ok=True)
(assets / "machine_schematic_index.json").write_text(
    json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)

build = app / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, a = re.subn(r"versionCode\\s*=\\s*\\d+", "versionCode = 63", config, count=1)
config, b = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.32.0-alpha"', config, count=1)
if a != 1 or b != 1:
    raise SystemExit(f"Could not update ALFA 3.32 version metadata (code={a}, name={b})")
build.write_text(config, encoding="utf-8")
main.write_text(source, encoding="utf-8")
print(f"ALFA 3.32: manufacturer-balanced retrieval; normalized {len(all_models)} models across both datasets; bundled model-scoped schematic/parts index.")
