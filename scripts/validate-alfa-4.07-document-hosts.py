#!/usr/bin/env python3
from pathlib import Path
import sys

app = Path(sys.argv[1])
source = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
for host in ("ifmcomac.com", "www.ifmcomac.com", "nilfisk-shop.nl", "www.nilfisk-shop.nl", "caliberequipment.com", "www.caliberequipment.com"):
    assert f'"{host}"' in source, f"missing allowed document host: {host}"
assert "finalUrl.protocol.equals(\"https\", true)" in source
assert "finalUrl.host.lowercase() in allowedHosts" in source
gradle = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 139" in gradle and 'versionName = "4.07.0-alpha"' in gradle
print("ALFA 4.07 VALIDATION PASSED: Comac/Nilfisk document host allowlist, HTTPS redirect validation, and version metadata.")
