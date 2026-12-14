#!/usr/bin/env python3
from pathlib import Path
import json, re, sys, xml.etree.ElementTree as ET

app = Path(sys.argv[1])
assets = app / "app/src/main/assets"
def read(name): return json.loads((assets / name).read_text(encoding="utf-8"))
def slug(v): return re.sub(r"[^a-z0-9]+", "-", v.lower()).strip("-")

numatic = read("numatic_models.json")["models"]
expanded = read("expanded_manufacturer_models.json")["models"]
parts = read("machine_parts_index.json")["models"]
schematics = read("machine_schematic_index.json")["models"]
models = numatic + expanded
ids = [slug(m["brand"] + "-" + m["model"]) for m in models]
assert len(ids) == len(set(ids))
part_ids = [p["machine_id"] for p in parts]\nif part_ids != ids:\n    mismatch = next((i for i,(a,b) in enumerate(zip(part_ids, ids)) if a != b), None)\n    raise SystemExit(f"parts index mismatch at {mismatch}: got={part_ids[mismatch] if mismatch is not None else len(part_ids)} expected={ids[mismatch] if mismatch is not None else len(ids)}; lengths={len(part_ids)}/{len(ids)}")
assert [s["catalog_identity"] for s in schematics] == ids

standard = next(m for m in numatic if m["brand"].casefold()=="numatic" and re.sub(r"\s+","",m["model"]).casefold()=="nuc244nx")
rc = next(m for m in numatic if m["brand"].casefold()=="numatic" and re.sub(r"[\s-]+","",m["model"]).casefold() in ("244nxrc","nuc244nxrc"))
assert standard["model"] == "NUC 244NX" and rc["model"] == "244NX-RC"
official = "https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf"
assert any(d["url"] == official and d["document_type"] == "official_oem_exploded_parts_drawings" for d in standard["official_documents"])
assert not any(d.get("url") == official for d in rc.get("official_documents", []))
pstd = next(p for p in parts if p["machine_id"] == "numatic-nuc-244nx")
prc = next(p for p in parts if p["machine_id"] == "numatic-244nx-rc")
sstd = next(s for s in schematics if s["catalog_identity"] == "numatic-nuc-244nx")
src = next(s for s in schematics if s["catalog_identity"] == "numatic-244nx-rc")
oem = {str(x["part_number"]):x for x in pstd["verified_oem_parts"]}
required = {"910622","913990","910361","910280","913365","914421","913255","914004","910887","914006","913996"}
assert required.issubset(oem.keys()), f"missing OEM parts: {required-set(oem)}"
assert len(oem) >= 60, f"expected expanded standard NUC OEM list, got {len(oem)}"
assert all(x.get("fitment_status")=="manufacturer-listed" and x.get("source_url")=="https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Feb-2024.pdf" for x in oem.values() if x["part_number"] in required)
assert all(x.get("fitment_models")==["NUC 244NX"] for x in oem.values() if x["part_number"] in required)
rc_numbers = {str(x.get("part_number")) for x in prc.get("verified_oem_parts",[])}
assert not (set(oem) & rc_numbers), "standard NUC parts were copied into RC"
assert official in sstd["official_document_urls"] and official not in src["official_document_urls"]
assert all(x in sstd["schematic_search_terms"] for x in ["Numatic NUC 244NX official EXP-001060 exploded drawing","Numatic NUC 244NX DRW-35122 squeegee and lifting mechanism exploded drawing"])
build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 116" in build and 'versionName = "3.85.0-alpha"' in build
ET.parse(app / "app/src/main/AndroidManifest.xml")
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
assert "validateOfflineCatalogAssets(applicationContext)" in main
print(f"ALFA 3.85 VALIDATION PASSED: {len(models)} unique machine identities and synchronized part/schematic index order; standard NUC 244NX has {len(oem)} manufacturer-listed parts; official EXP-001060 source and assembly drawing references verified; RC documentation and OEM list remain separate; version 116.")
