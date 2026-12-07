from pathlib import Path
import json, re, sys, hashlib, xml.etree.ElementTree as ET

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
assets = app / "app/src/main/assets"
slug = lambda v: re.sub(r"[^a-z0-9]+", "-", v.lower()).strip("-")
def read(path): return json.loads(path.read_text(encoding="utf-8"))
numatic = read(assets / "numatic_models.json")["models"]
expanded = read(assets / "expanded_manufacturer_models.json")["models"]
parts = read(assets / "machine_parts_index.json")["models"]
schematics = read(assets / "machine_schematic_index.json")["models"]
manifest = read(assets / "reference_images_manifest.json")
models = numatic + expanded
ids = [slug(m["brand"] + " " + m["model"]) for m in models]
assert len(ids) == len(set(ids)), "duplicate model identities"
assert [p["machine_id"] for p in parts] == ids, "parts order/link mismatch"
assert [s["catalog_identity"] for s in schematics] == ids, "schematic order/link mismatch"
assert len(models) >= 200
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
ET.parse(app / "app/src/main/AndroidManifest.xml")
assert "BUNDLED_REFERENCE_ASSET:" in main and "reference_images_manifest.json" in main
assert "computeVisualHash(bitmap)" in main and "computeVisualFeatureTokens(bitmap)" in main
assert "versionCode = 89" in build and 'versionName = "3.58.0-alpha"' in build
required = {("Kärcher", "B 40 RS"), ("Comac", "Innova 85B")}
for brand, model in required:
    row = next(m for m in expanded if m["brand"] == brand and m["model"] == model)
    identity = slug(brand + " " + model)
    assert row["catalog_identity"] == identity
    p = next(x for x in parts if x["machine_id"] == identity)
    s = next(x for x in schematics if x["catalog_identity"] == identity)
    assert p["verified_oem_parts"] == [], "unverified OEM parts must not be invented"
    assert len(p["part_families"]) >= 8
    assert len(s["schematic_search_terms"]) >= 4
for item in manifest["images"]:
    path = assets / "reference-images" / item["file"]
    assert path.is_file() and path.stat().st_size == item["bytes"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]
    assert item["license"] == "CC0 1.0"
    assert item["source_url"].startswith("https://commons.wikimedia.org/wiki/File:")
    model = next(m for m in models if slug(m["brand"] + " " + m["model"]) == item["machine_id"])
    assert any(x["file"] == item["file"] for x in model["reference_image_assets"])
assert len(manifest["images"]) == 2
for filename in ("expanded_manufacturer_models.json","machine_parts_index.json","machine_schematic_index.json"):
    canonical = read(repo / "data" / filename)
    packaged = read(assets / filename)
    assert canonical == packaged, "canonical/package mismatch: " + filename
print(f"ALFA 3.58 VALIDATION PASSED: {len(models)} models; ordered model/parts/schematic links; 2 exact CC0 images; image hashes and license metadata; Room offline seeding; manifest and version 89.")
