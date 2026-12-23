#!/usr/bin/env python3
from pathlib import Path
import json, sys
app = Path(sys.argv[1])
assets = app / "app/src/main/assets"
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
gradle = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
def read(name): return json.loads((assets / name).read_text(encoding="utf-8"))
parts = read("machine_parts_index.json")["models"]
by_id = {row["machine_id"]: row for row in parts}
standard, rc = by_id["numatic-nuc-244nx"], by_id["numatic-244nx-rc"]
standard_numbers = {str(x["part_number"]) for x in standard.get("verified_oem_parts", [])}
rc_numbers = {str(x["part_number"]) for x in rc.get("verified_oem_parts", [])}
shared = standard_numbers & rc_numbers
assert len(standard_numbers) == 122, f"unexpected standard NUC OEM count: {len(standard_numbers)}"
assert len(rc_numbers) == 42, f"unexpected RC OEM count: {len(rc_numbers)}"
assert len(shared) == 42, f"unexpected shared OEM number count: {len(shared)}"
a = main.index("private fun MachineDetailPage(")
b = main.index("private fun PartsPage(", a)
machine_detail = main[a:b]
c = main.index("private fun PartDetailPage(", b)
parts_page = main[b:c]
checks = {
 "machine detail retains direct model fitment": "part.model.equals(machine.model, true)" in machine_detail,
 "machine detail includes shared parts only via exact machine relation": "explicitRelations.any { relation -> relation.partId ==" in machine_detail,
 "parts-page relation lookup is scoped to selected machine": "selectedMachineId.isBlank() || it.machineId == selectedMachineId" in parts_page,
 "parts-page label uses selected machine when relation matches": "selectedMachine.brand} \${selectedMachine.model}" in parts_page,
 "parts-page retains explicit relation-based inclusion": "relation.machineId == selectedMachineId" in parts_page,
 "version code 133": "versionCode = 133" in gradle,
 "version name 4.01.0-alpha": 'versionName = "4.01.0-alpha"' in gradle,
}
for label, ok in checks.items():
 print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()): raise SystemExit("ALFA 4.01 shared-fitment validation failed")
print(f"ALFA 4.01 VALIDATION PASSED: {len(standard_numbers)} standard NUC OEM, {len(rc_numbers)} RC OEM, {len(shared)} shared; UI relation lookup is machine-scoped.")
