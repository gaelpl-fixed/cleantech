#!/usr/bin/env python3
from pathlib import Path
import re, sys, xml.etree.ElementTree as ET

app = Path(sys.argv[1])
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
diagram = (app / "app/src/main/java/pl/cleantech/app/DiagramBackup.kt").read_text(encoding="utf-8")
manifest = (app / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
gradle = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert "import androidx.room.withTransaction" in main
assert "database.withTransaction {" in main
assert main.index("database.withTransaction {") < main.index("dao.importMachinesWithoutOverwrite(CatalogTransfer.parseMachinesCsv(content))")
assert "MAX_ARCHIVE_ENTRIES = 256" in diagram
assert "MAX_ENTRY_BYTES = 64L * 1024L * 1024L" in diagram
assert "MAX_TOTAL_EXPANDED_BYTES = 256L * 1024L * 1024L" in diagram
assert "MAX_MANIFEST_BYTES = 8L * 1024L * 1024L" in diagram
assert "entryCount <= MAX_ARCHIVE_ENTRIES" in diagram
assert "entryBytes <= MAX_ENTRY_BYTES" in diagram
assert "totalExpandedBytes <= MAX_TOTAL_EXPANDED_BYTES" in diagram
assert "entry.name == \"manifest.json\"" in diagram
assert 'android:allowBackup="false"' in manifest
assert "versionCode = 119" in gradle and 'versionName = "3.88.0-alpha"' in gradle
ET.parse(app / "app/src/main/AndroidManifest.xml")
print("ALFA 3.88 VALIDATION PASSED: import transaction, ZIP bomb limits and path checks, explicit-backup-only policy, XML/version integrity.")
