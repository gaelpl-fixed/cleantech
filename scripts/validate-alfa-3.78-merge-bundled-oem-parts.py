#!/usr/bin/env python3
from pathlib import Path
import json, sys, xml.etree.ElementTree as ET

root = Path(sys.argv[1])
assets = root / "app/src/main/assets"
index = json.loads((assets / "machine_parts_index.json").read_text(encoding="utf-8"))
rows = index["models"]
by = {(r["brand"].strip().lower(), r["model"].strip().lower()): r for r in rows}

def part_map(row):
    return {str(x.get("part_number", "")).strip(): x for x in row.get("verified_oem_parts", [])}

standard = by[("numatic", "nuc 244nx")]
rc = by[("numatic", "244nx-rc")]
taski = by[("taski", "swingo 455")]
std_parts, rc_parts, taski_parts = part_map(standard), part_map(rc), part_map(taski)

assert len(std_parts) >= 60, f"NUC 244NX expected >=60 OEM rows, got {len(std_parts)}"
assert len(rc_parts) >= 40, f"244NX-RC expected >=40 OEM rows, got {len(rc_parts)}"
assert len(taski_parts) >= 4, f"TASKI swingo 455 expected >=4 OEM rows, got {len(taski_parts)}"

# The same exact part number may be shared only when the source explicitly lists both variants.
numatic_doc = json.loads((assets / "numatic_nuc244nx_oem_parts.json").read_text(encoding="utf-8"))
source_by_number = {str(x.get("number", "")).strip(): x for x in numatic_doc["parts"]}
for number, item in std_parts.items():
    if number not in source_by_number:
        continue
    allowed = {x.lower() for x in source_by_number[number].get("machine_models", [])}
    assert "nuc 244nx" in allowed, f"Part {number} incorrectly linked to standard NUC 244NX"
for number, item in rc_parts.items():
    if number not in source_by_number:
        continue
    allowed = {x.lower() for x in source_by_number[number].get("machine_models", [])}
    assert "244nx-rc" in allowed, f"Part {number} incorrectly linked to NUC 244NX-RC"

for row in rows:
    seen = set()
    for item in row.get("verified_oem_parts", []):
        number = str(item.get("part_number", "")).strip()
        assert number and number not in seen, f"Missing/duplicate OEM part {row['machine_id']}/{number}"
        seen.add(number)
        assert str(item.get("source_url", "")).startswith("https://"), f"Missing source URL {row['machine_id']}/{number}"

# Ensure all 202 machine identities still have schematic and parts rows.
schematics = json.loads((assets / "machine_schematic_index.json").read_text(encoding="utf-8"))["models"]
assert len(rows) == 202
assert len(schematics) == 202
assert {r["machine_id"] for r in rows} == {r["catalog_identity"] for r in schematics}

build = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 109" in build and 'versionName = "3.78.0-alpha"' in build
ET.parse(root / "app/src/main/AndroidManifest.xml")

print("ALFA 3.78 VALIDATION PASSED")
print(f"Models: {len(rows)}; schematic links: {len(schematics)}")
print(f"NUC 244NX OEM parts: {len(std_parts)}; NUC 244NX-RC OEM parts: {len(rc_parts)}; TASKI swingo 455: {len(taski_parts)}")
print("Exact model fitment, duplicate part numbers, HTTPS sources, JSON structure and version metadata checked.")
