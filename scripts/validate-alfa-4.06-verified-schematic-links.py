#!/usr/bin/env python3
from pathlib import Path
import json, sys
repo, app = Path(sys.argv[1]), Path(sys.argv[2])
def load(path): return json.loads(path.read_text(encoding="utf-8"))
s = load(repo / "data/machine_schematic_index.json")
m = load(repo / "data/expanded_manufacturer_models.json")
sa = load(app / "app/src/main/assets/machine_schematic_index.json")
ma = load(app / "app/src/main/assets/expanded_manufacturer_models.json")
ids = ["comac-abila-17", "comac-vispa-35", "ipc-ct30", "ipc-ct50", "nilfisk-sc500", "tennant-t300", "tennant-t500", "numatic-tt1840g", "numatic-hfm1515-r", "numatic-hfm1523-r", "numatic-hfm1530-r", "numatic-tt4045g", "numatic-tt4055g", "numatic-244nx-rc", "numatic-ncc220nx", "numatic-ncc440nx"]
for identity in ids:
    sr = next((x for x in s["models"] if x.get("catalog_identity") == identity), None)
    mr = next((x for x in m["models"] if x.get("catalog_identity") == identity), None)
    assert sr, f"missing schematic index identity {identity}"
    assert sr.get("official_document_urls"), f"no schematic URLs for {identity}"
    if mr is not None:
        assert mr.get("official_documents"), f"no machine detail documents for {identity}"
        assert set(sr["official_document_urls"]) <= {x.get("url") for x in mr["official_documents"]}, f"index/detail mismatch for {identity}"
    print(f"PASS: {identity}: {len(sr['official_document_urls'])} document links")
assert s == sa, "schematic index differs from packaged app asset"
assert m == ma, "expanded model catalogue differs from packaged app asset"
gradle = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 138" in gradle and 'versionName = "4.06.0-alpha"' in gradle
print("ALFA 4.06 VALIDATION PASSED: sixteen schematic index records, optional detail parity, packaged assets, and version metadata.")
