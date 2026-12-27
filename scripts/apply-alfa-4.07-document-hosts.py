#!/usr/bin/env python3
from pathlib import Path
import sys

app = Path(sys.argv[1])
source_path = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = source_path.read_text(encoding="utf-8")
old = '''        "ipcworldwide.com", "www.ipcworldwide.com"
    )'''
new = '''        "ipcworldwide.com", "www.ipcworldwide.com",
        "ifmcomac.com", "www.ifmcomac.com",
        "nilfisk-shop.nl", "www.nilfisk-shop.nl",
        "caliberequipment.com", "www.caliberequipment.com"
    )'''
if old not in source:
    raise SystemExit("Expected ALFA 4.06 document host allowlist was not found; refusing unsafe blind edit.")
source = source.replace(old, new, 1)
source_path.write_text(source, encoding="utf-8")

gradle_path = app / "app/build.gradle.kts"
gradle = gradle_path.read_text(encoding="utf-8")
if "versionCode = 138" not in gradle or 'versionName = "4.06.0-alpha"' not in gradle:
    raise SystemExit("Unexpected base version before ALFA 4.07")
gradle = gradle.replace("versionCode = 138", "versionCode = 139", 1)
gradle = gradle.replace('versionName = "4.06.0-alpha"', 'versionName = "4.07.0-alpha"', 1)
gradle_path.write_text(gradle, encoding="utf-8")
print("ALFA 4.07 applied: allowlisted exact hosts used by indexed Comac and Nilfisk PDF sources; versionCode 139.")
