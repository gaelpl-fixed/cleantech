#!/usr/bin/env python3
from pathlib import Path
import sys
app = Path(sys.argv[1])
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
gradle = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert '"Dane" -> CatalogDataPage(Modifier.padding(padding), dao, database)' in main
assert "AMLCleanTechApp(machineCatalog, partCatalog, dao, database)" in main
assert "private fun AMLCleanTechApp(machineCatalog: List<Machine>, partCatalog: List<Part>, dao: CatalogDao, database: CatalogDatabase)" in main
assert "private fun AMLCleanTechApp(machineCatalog: List<Machine>, partCatalog: List<Part>, dao: CatalogDao, database: CatalogDatabase)" in main
assert 'private fun CatalogDataPage(modifier: Modifier, dao: CatalogDao, database: CatalogDatabase)' in main
assert "database.withTransaction {" in main
assert "sourceCompatibility = JavaVersion.VERSION_17" in gradle
assert "targetCompatibility = JavaVersion.VERSION_17" in gradle
assert 'jvmTarget = "17"' in gradle
assert "versionCode = 121" in gradle and 'versionName = "3.89.1-alpha"' in gradle
print("ALFA 3.89 VALIDATION PASSED: transactional import database scope, Java/Kotlin JVM 17 and version metadata.")
