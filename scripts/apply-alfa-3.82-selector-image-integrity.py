#!/usr/bin/env python3
from pathlib import Path
import json, re, sys

app = Path(sys.argv[1])
assets = app / "app/src/main/assets"
main_path = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
main = main_path.read_text(encoding="utf-8")

required_selectors = {
    "master catalogue": "canonicalMachineCatalog(bundledMachineCatalog + machineRows.map { it.toModel() })",
    "scan / identification tree": "val identificationTree = canonicalMachineCatalog(machineCatalog + standardNuc244Nx)",
    "machine selector": "canonicalMachineCatalog(machineCatalog).forEach { machine ->",
    "schematic selector": "canonicalMachineCatalog(machineCatalog).forEach { item ->",
    "parts selector": "val machineOptions = canonicalMachineCatalog(machineCatalog).sortedWith",
}
for label, token in required_selectors.items():
    if token not in main:
        raise SystemExit(f"ALFA 3.82: {label} is not using the canonical full machine catalogue")

for token in (
    "reference_images_manifest.json",
    "machine-reference-bundled",
    "MachineImageReferenceEntity",
):
    if token not in main:
        raise SystemExit(f"ALFA 3.82: offline reference-image seeding path missing {token}")

build_path = app / "app/build.gradle.kts"
build = build_path.read_text(encoding="utf-8")
build, n_code = re.subn(r"versionCode\\s*=\\s*\\d+", "versionCode = 113", build, count=1)
build, n_name = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.82.0-alpha"', build, count=1)
if n_code != 1 or n_name != 1:
    raise SystemExit(f"ALFA 3.82: version metadata update failed code={n_code}, name={n_name}")
build_path.write_text(build, encoding="utf-8")
print("ALFA 3.82 applied: enforce shared complete catalogue across scan/machines/parts/schematics and verify bundled reference-image seeding path; version 113.")
