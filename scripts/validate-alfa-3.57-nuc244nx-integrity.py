from pathlib import Path
import json, re, sys, xml.etree.ElementTree as ET

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
data = repo / "data"
assets = app / "app/src/main/assets"
def read(path): return json.loads(path.read_text(encoding="utf-8"))
def slug(v): return re.sub(r"[^a-z0-9]+", "-", v.lower()).strip("-")
numatic = read(assets / "numatic_models.json")["models"]
expanded = read(assets / "expanded_manufacturer_models.json")["models"]
parts = read(assets / "machine_parts_index.json")["models"]
schematics = read(assets / "machine_schematic_index.json")["models"]
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
seed = (app / "app/src/main/java/pl/cleantech/app/OfflineCatalogSeeder.kt").read_text(encoding="utf-8")
build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
ET.parse(app / "app/src/main/AndroidManifest.xml")
models = numatic + expanded
ids = [slug(m["brand"] + "-" + m["model"]) for m in models]
assert len(ids) == len(set(ids)), "duplicate model identity"
assert [x["machine_id"] for x in parts] == ids, "parts index order mismatch"
assert [x["catalog_identity"] for x in schematics] == ids, "schematic index order mismatch"
standard = next(m for m in numatic if m["brand"] == "Numatic" and re.sub(r"\s+","",m["model"]).lower()=="nuc244nx")
rc = next(m for m in numatic if m["brand"] == "Numatic" and re.sub(r"[\s-]+","",m["model"]).lower()=="244nxrc")
assert standard["model"] == "NUC 244NX" and rc["model"] == "244NX-RC"
assert "244NX" not in rc.get("aliases", []) and "244 NX" not in rc.get("aliases", [])
assert "NUC244NX" in standard.get("aliases", [])
standard_id, rc_id = slug("Numatic NUC 244NX"), slug("Numatic 244NX-RC")
pstd = next(x for x in parts if x["machine_id"] == standard_id)
prc = next(x for x in parts if x["machine_id"] == rc_id)
assert len(pstd.get("verified_oem_parts", [])) >= 18
assert not prc.get("verified_oem_parts"), "RC inherits unverified standard model OEM parts"
assert {"913837","913825","913829","219569","911534","911786","913483"}.issubset({str(x["part_number"]) for x in pstd["verified_oem_parts"]})
sstd = next(x for x in schematics if x["catalog_identity"] == standard_id)
src = next(x for x in schematics if x["catalog_identity"] == rc_id)
assert "https://numaticsupport.com/technical-documents/nuc244nx/" in sstd["official_document_urls"]
assert "https://numaticsupport.com/technical-documents/nuc244nx-rc/" in src["official_document_urls"]
assert any("DRW-31385" in x for x in sstd["schematic_search_terms"])
assert not any("NUC 244NX" in x and "RC" in x for x in src["schematic_search_terms"])
for m in models:
    assert len(m.get("reference_image_queries", [])) >= 8
    assert len(m.get("schematic_search_terms", [])) >= 3
    assert len(m.get("parts_search_terms", [])) >= 3
assert "standardNuc244Nx" in main and "NUC 244NX • wersja standardowa" in main
assert "NUC 244NX-RC • wersja RC" in main
assert "validateOfflineCatalogAssets(applicationContext)" in main
assert "fun validateOfflineCatalogAssets" in seed
assert "Niepełne powiązanie modeli z indeksem części" in seed
assert "versionCode = 88" in build and 'versionName = "3.57.0-alpha"' in build
for filename in ("numatic_models.json","machine_parts_index.json","machine_schematic_index.json"):
    canonical = read(data / filename)
    packaged = read(assets / filename)
    assert canonical == packaged, "canonical/package mismatch: " + filename
print("ALFA 3.57 VALIDATION PASSED: " + str(len(models)) + " unique models; standard NUC 244NX and RC remain separate; " + str(len(pstd["verified_oem_parts"])) + " standard NUC OEM parts; RC has no borrowed NUC OEM parts; model/parts/schematic order and source URLs verified; runtime integrity audit wired; manifest valid.")
