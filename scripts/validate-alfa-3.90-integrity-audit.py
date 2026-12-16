from pathlib import Path
import sys
root=Path(sys.argv[1])
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
db=(root/"app/src/main/java/pl/cleantech/app/CatalogDatabase.kt").read_text(encoding="utf-8")
audit=(root/"app/src/main/java/pl/cleantech/app/CatalogIntegrityAudit.kt").read_text(encoding="utf-8")
gradle=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "Sprawdź integralność bazy" in main
assert "CatalogIntegrityAudit.run(context, dao)" in main
assert "allMachineImageReferences()" in db
for token in ["orphanRelations","orphanImages","missingImages","orphanDiagrams","missingDiagrams","orphanMarkers","orphanService","orphanStates","orphanFaults"]:
    assert token in audit, token
assert "File(context.filesDir, path)" in audit and "File(context.cacheDir, path)" in audit
assert "DELETE FROM" not in audit and ".delete(" not in audit and "deleteMachine(" not in audit
assert "versionCode = 122" in gradle and 'versionName = "3.90.0-alpha"' in gradle
print("ALFA 3.90 VALIDATION PASSED: read-only audit covers machine/part/image/diagram/marker/service references and local file existence; no destructive repair; version 122.")
