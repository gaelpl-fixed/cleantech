# ALFA 3.96 validator: verify searchable schematic selection and machine-detail document visibility.
#!/usr/bin/env python3
from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
app=Path(sys.argv[1]); assets=app/"app/src/main/assets"
s=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
b=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
ET.parse(app/"app/src/main/AndroidManifest.xml")
def load(n): return json.loads((assets/n).read_text(encoding="utf-8"))
models=load("numatic_models.json")["models"]+load("expanded_manufacturer_models.json")["models"]
parts=load("machine_parts_index.json")["models"]; schematics=load("machine_schematic_index.json")["models"]
def norm(x): return re.sub(r"[^a-z0-9]+","-",x.lower()).strip("-")
ids=[norm(x["brand"]+"-"+x["model"]) for x in models]
assert len(ids)==len(set(ids)), "duplicate canonical model identity"
assert [x["catalog_identity"] for x in schematics]==ids, "schematic index identity/order differs from machine catalogue"
assert [x["machine_id"] for x in parts]==ids, "parts index identity/order differs from machine catalogue"
checks={
 "partial/full model search field exists":"Wyszukaj model – pełna lub częściowa nazwa" in s,
 "search matches partial brand/model string":"contains(machineSearch.trim(), ignoreCase = true)" in s,
 "search results select canonical model ID":"selectedMachineId = \"\u0024{match.brand.lowercase()}|\u0024{match.model.lowercase()}\"" in s,
 "OEM documents loaded from schematic index":"indexedDocumentsForMachine(context, machine)" in s and "context.assets.open(\"machine_schematic_index.json\")" in s,
 "Schematics displays indexed OEM documents":"Dokumentacja przypisana do modelu" in s and "officialMachineDocuments.forEach" in s,
 "Machines detail receives DAO":"MachineDetailPage(Modifier.padding(padding), selected, partCatalog, compatibilityRows, dao" in s,
 "Machines detail displays OEM and saved diagrams":"Schematy i dokumentacja techniczna" in s and "indexedSchematicDocuments.forEach" in s and "machineDiagrams.forEach" in s,
 "saved local file existence is checked":"File(diagram.filePath).exists()" in s,
 "versionCode 128":"versionCode = 128" in b,
 "versionName 3.96.0-alpha":'versionName = "3.96.0-alpha"' in b
}
for k,v in checks.items(): print(("PASS" if v else "FAIL")+": "+k)
if not all(checks.values()): raise SystemExit("ALFA 3.96 validation failed")
print(f"ALFA 3.96 DATA PASSED: {len(models)} unique machine identities; {len(parts)} ordered parts rows; {len(schematics)} ordered schematic rows.")
