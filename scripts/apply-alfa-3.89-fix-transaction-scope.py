#!/usr/bin/env python3
from pathlib import Path
import re, sys

app = Path(sys.argv[1])
main_path = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
main = main_path.read_text(encoding="utf-8")
call_old = '"Dane" -> CatalogDataPage(Modifier.padding(padding), dao)'
call_new = '"Dane" -> CatalogDataPage(Modifier.padding(padding), dao, database)'
app_call_old = "AMLCleanTechApp(machineCatalog, partCatalog, dao)"
app_call_new = "AMLCleanTechApp(machineCatalog, partCatalog, dao, database)"
app_sig_old = "private fun AMLCleanTechApp(machineCatalog: List<Machine>, partCatalog: List<Part>, dao: CatalogDao)"
app_sig_new = "private fun AMLCleanTechApp(machineCatalog: List<Machine>, partCatalog: List<Part>, dao: CatalogDao, database: CatalogDatabase)"
sig_old = 'private fun CatalogDataPage(modifier: Modifier, dao: CatalogDao) {'
sig_new = 'private fun CatalogDataPage(modifier: Modifier, dao: CatalogDao, database: CatalogDatabase) {'
if call_old not in main or sig_old not in main or app_call_old not in main or app_sig_old not in main:
    raise SystemExit("ALFA 3.89: CatalogDataPage call/signature not found; no partial change made.")
main = main.replace(call_old, call_new, 1).replace(sig_old, sig_new, 1).replace(app_call_old, app_call_new, 1).replace(app_sig_old, app_sig_new, 1)
main_path.write_text(main, encoding="utf-8")

gradle_path = app / "app/build.gradle.kts"
gradle = gradle_path.read_text(encoding="utf-8")
if "compileOptions {" not in gradle:
    gradle = gradle.replace(
        "    buildFeatures { compose = true }",
        """    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildFeatures { compose = true }"""
    )
if "kotlinOptions {" not in gradle:
    gradle = gradle.replace(
        "    buildFeatures { compose = true }",
        """    kotlinOptions { jvmTarget = "17" }
    buildFeatures { compose = true }"""
    )
gradle = re.sub(r"versionCode\s*=\s*\d+", "versionCode = 121", gradle, count=1)
gradle = re.sub(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.89.1-alpha"', gradle, count=1)
if "versionCode = 120" not in gradle or 'versionName = "3.89.0-alpha"' not in gradle:
    raise SystemExit("ALFA 3.89: failed to update app version.")
gradle_path.write_text(gradle, encoding="utf-8")
print("ALFA 3.89 applied: pass Room database into CatalogDataPage for transactional import; set Java and Kotlin bytecode targets to 17; version 120.")
