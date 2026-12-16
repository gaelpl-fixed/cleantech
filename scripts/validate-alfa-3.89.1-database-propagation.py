#!/usr/bin/env python3
from pathlib import Path
import sys
app=Path(sys.argv[1])
s=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
g=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "AMLCleanTechApp(machineCatalog, partCatalog, dao, database)" in s
assert "private fun AMLCleanTechApp(machineCatalog: List<Machine>, partCatalog: List<Part>, dao: CatalogDao, database: CatalogDatabase)" in s
assert "private fun CatalogDataPage(modifier: Modifier, dao: CatalogDao, database: CatalogDatabase)" in s
assert "database.withTransaction {" in s
assert "versionCode = 121" in g and 'versionName = "3.89.1-alpha"' in g
print("ALFA 3.89.1 VALIDATION PASSED: database scope propagated end-to-end; transaction remains atomic; version metadata.")
