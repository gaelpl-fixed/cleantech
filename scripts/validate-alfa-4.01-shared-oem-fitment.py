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
assert (len(standard_numbers), len(rc_numbers), len(shared)) == (122, 42, 42), "NUC/RC OEM counts or shared fitment changed"
a = main.index("private fun MachineDetailPage(")
b = main.index("private fun PartsPage(", a)
machine_detail = main[a:b]
c = main.index("private fun PartDetailPage(", b)
parts_page = main[b:c]
checks = {
 "direct model fitment retained": "part.model.equals(machine.model, true)" in machine_detail,
 "shared part requires exact machine compatibility relation": "explicitRelations.any { relation -> relation.partId ==" in machine_detail,
 "selected machine scopes relation lookup": "selectedMachineId.isBlank() || it.machineId == selectedMachineId" in parts_page,
 "selected machine is shown for matching relation": "selectedMachine.brand} ${selectedMachine.model}" in parts_page,
 "version code 133": "versionCode = 133" in gradle,
 "version name 4.01.0-alpha": 'versionName = "4.01.0-alpha"' in gradle,
}
for label, ok in checks.items(): print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()): raise SystemExit("ALFA 4.01 shared-fitment validation failed")
print("ALFA 4.01 VALIDATION PASSED: 122 standard, 42 RC, 42 shared OEM numbers; selected-machine compatibility is scoped.")
