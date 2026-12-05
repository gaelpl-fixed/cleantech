from pathlib import Path
import json, re, sys

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
numatic_path = repo / "data/numatic_models.json"
expanded_path = repo / "data/expanded_manufacturer_models.json"
numatic = json.loads(numatic_path.read_text(encoding="utf-8"))
expanded = json.loads(expanded_path.read_text(encoding="utf-8"))

# Keep existing OEM/model metadata intact. Add model-specific retrieval prompts
# for identification views, wiring/parts diagrams, manuals and consumables.
view_templates = {
    "front": "front full machine view",
    "side": "side profile full machine view",
    "rear": "rear full machine view",
    "controls": "operator controls and handle close up",
    "nameplate": "rating plate model serial number close up",
    "brush-deck": "brush deck underside close up",
    "squeegee": "squeegee assembly close up",
    "tank": "clean and recovery tank detail",
    "service-panel": "service access panel detail",
}
def enrich(item, family):
    brand = str(item.get("brand", "")).strip()
    model = str(item.get("model", "")).strip()
    if not brand or not model:
        raise SystemExit(f"Invalid model entry: {item!r}")
    key = f"{brand} {model}"
    queries = item.setdefault("reference_image_queries", [])
    existing = {str(q.get("view", "")).lower() for q in queries if isinstance(q, dict)}
    for view, description in view_templates.items():
        if view not in existing:
            queries.append({"view": view, "query": f"{key} floor cleaning machine {description}"})
    terms = item.setdefault("visual_search_terms", [])
    for term in (f"{key} floor cleaning machine", f"{key} scrubber dryer", f"{key} parts diagram"):
        if term not in terms:
            terms.append(term)
    # Search hints are explicitly model-scoped; no unverified OEM part numbers are fabricated.
    item["schematic_search_terms"] = list(dict.fromkeys(item.get("schematic_search_terms", []) + [
        f"{key} official exploded parts diagram",
        f"{key} wiring electrical schematic",
        f"{key} service manual technical drawing",
    ]))
    item["parts_search_terms"] = list(dict.fromkeys(item.get("parts_search_terms", []) + [
        f"{key} genuine spare parts",
        f"{key} consumables brushes pads squeegee blades filters",
        f"{key} parts list exploded view",
    ]))
    item["catalog_family"] = family
    item["catalog_identity"] = re.sub(r"[^a-z0-9]+", "-", f"{brand}-{model}".lower()).strip("-")

for item in numatic.get("models", []):
    enrich(item, "Numatic")
for item in expanded.get("models", []):
    enrich(item, item.get("brand", "Other"))

numatic["dataset_version"] = "2026-12-05-alpha-3.28"
numatic["matching_notes"] = (numatic.get("matching_notes", "") + " ALFA 3.28 adds model-scoped multi-view prompts and OEM document/parts search hints; these are retrieval queries, not verified photographs, part numbers or confirmed fitment. Verify variant/serial range against OEM documentation.").strip()
expanded["schema_version"] = max(int(expanded.get("schema_version", 1)), 3)
expanded["description"] = "OEM-oriented model index with OCR aliases, multi-angle recognition prompts and model-scoped schematic/parts retrieval hints. Search hints are not verified fitment data."

for path, data in ((numatic_path, numatic), (expanded_path, expanded)):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

assets = app / "app/src/main/assets"
assets.mkdir(parents=True, exist_ok=True)
(assets / "numatic_models.json").write_text(numatic_path.read_text(encoding="utf-8"), encoding="utf-8")
(assets / "expanded_manufacturer_models.json").write_text(expanded_path.read_text(encoding="utf-8"), encoding="utf-8")

build = app / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, a = re.subn(r"versionCode\\s*=\\s*\\d+", "versionCode = 59", config, count=1)
config, b = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.28.0-alpha"', config, count=1)
if a != 1 or b != 1:
    raise SystemExit(f"Could not update ALFA 3.28 version metadata (code={a}, name={b})")
build.write_text(config, encoding="utf-8")
print(f"ALFA 3.28: enriched {len(numatic.get('models', []))} Numatic + {len(expanded.get('models', []))} other model records with 9-view, schematic and parts search metadata.")
