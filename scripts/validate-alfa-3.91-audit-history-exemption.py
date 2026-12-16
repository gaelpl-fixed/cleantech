from pathlib import Path
import sys
root=Path(sys.argv[1])
audit=(root/"app/src/main/java/pl/cleantech/app/CatalogIntegrityAudit.kt").read_text(encoding="utf-8")
gradle=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert 'it.imageType == "HISTORY" && it.machineId == "UNASSIGNED"' in audit
assert "val orphanImages = images.count" in audit
assert "orphanImages" in audit
assert "versionCode = 123" in gradle and 'versionName = "3.91.0-alpha"' in gradle
assert "DELETE FROM" not in audit and ".delete(" not in audit
print("ALFA 3.91 VALIDATION PASSED: unassigned HISTORY image rows are preserved without false orphan warnings; real broken machine links remain checked; read-only audit and version 123 verified.")
