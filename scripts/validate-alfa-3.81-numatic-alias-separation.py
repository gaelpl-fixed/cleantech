#!/usr/bin/env python3
from pathlib import Path
import json, re, sys

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
assets = app / "app/src/main/assets"

def read(base, name):
    return json.loads((base / name).read_text(encoding="utf-8"))

canonical = read(repo / "data", "numatic_models.json")
packaged = read(assets, "numatic_models.json")
assert canonical == packaged, "canonical Numatic data differs from packaged app asset"
numatic = packaged["models"]
expanded = read(assets, "expanded_manufacturer_models.json")["models"]
parts = read(assets, "machine_parts_index.json")["models"]
schematics = read(assets, "machine_schematic_index.json")["models"]

def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")

models = numatic + expanded
ids = [slug(m["brand"] + " " + m["model"]) for m in models]
assert len(ids) == len(set(ids)) == 202, f"expected 202 unique machine identities, got {len(ids)}"
assert [x["machine_id"] for x in parts] == ids, "parts index order/identity differs from machine catalogue"
assert [x["catalog_identity"] for x in schematics] == ids, "schematic index order/identity differs from machine catalogue"

def one(predicate, label):
    found = [m for m in numatic if predicate(m)]
    assert len(found) == 1, f"expected one {label}, got {len(found)}"
    return found[0]

standard = one(lambda m: m["brand"] == "Numatic" and re.sub(r"\s+", "", m["model"]).casefold() == "nuc244nx", "standard NUC 244NX")
rc = one(lambda m: m["brand"] == "Numatic" and re.sub(r"[\s-]+", "", m["model"]).casefold() in ("244nxrc", "nuc244nxrc"), "244NX-RC")
assert standard["model"] == "NUC 244NX"
assert rc["model"] == "244NX-RC"
assert standard["aliases"] == ["NUC244NX", "NUC 244 NX", "NUC-244NX", "244NX", "244 NX"]
assert rc["aliases"] == ["NUC244NX-RC", "NUC 244NX RC", "244 NX RC", "244NX RC"]
norm = lambda x: re.sub(r"[^a-z0-9]", "", str(x).casefold())
assert not ({norm(x) for x in standard["aliases"]} & {norm(x) for x in rc["aliases"]}), "ambiguous alias shared between NUC and RC"

standard_id = "numatic-nuc-244nx"
rc_id = "numatic-244nx-rc"
p = {x["machine_id"]: x for x in parts}
s = {x["catalog_identity"]: x for x in schematics}
assert len(p[standard_id].get("verified_oem_parts", [])) >= 60
assert len(p[rc_id].get("verified_oem_parts", [])) >= 40
for item in p[rc_id]["verified_oem_parts"]:
    fitment = item.get("fitment_models")
    assert fitment and "244NX-RC" in fitment, f"RC OEM part lacks exact fitment: {item.get('part_number')}"
standard_urls = [u.casefold() for u in s[standard_id].get("official_document_urls", [])]
rc_urls = [u.casefold() for u in s[rc_id].get("official_document_urls", [])]
assert any("/nuc244nx/" in u for u in standard_urls), "standard NUC technical document missing"
assert not any("/nuc244nx-rc/" in u for u in standard_urls), "RC technical document leaked into standard NUC"
assert any("/nuc244nx-rc/" in u for u in rc_urls), "RC technical document missing"
assert not any(u.endswith("/nuc244nx/") for u in rc_urls), "standard NUC technical document leaked into RC"
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
assert "canonicalMachineCatalog(bundledMachineCatalog + machineRows.map { it.toModel() })" in main
assert "val machineOptions = canonicalMachineCatalog(machineCatalog)" in main
build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 112" in build and 'versionName = "3.81.0-alpha"' in build
print(f"ALFA 3.81 VALIDATION PASSED: {len(models)} unique models and all parts/schematic rows in catalogue order; standard NUC aliases and RC aliases are disjoint; {len(p[standard_id]['verified_oem_parts'])} standard and {len(p[rc_id]['verified_oem_parts'])} RC OEM entries retained with explicit RC fitment; standard/RC documents remain separate; version 112.")
