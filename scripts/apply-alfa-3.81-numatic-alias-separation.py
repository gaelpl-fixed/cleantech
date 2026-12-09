#!/usr/bin/env python3
from pathlib import Path
import json, re, sys

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
data = repo / "data"
assets = app / "app/src/main/assets"
path = data / "numatic_models.json"
doc = json.loads(path.read_text(encoding="utf-8"))
models = doc["models"]

def find_model(predicate, label):
    matches = [m for m in models if predicate(m)]
    if len(matches) != 1:
        raise SystemExit(f"ALFA 3.81: expected exactly one {label}, found {len(matches)}")
    return matches[0]

standard = find_model(
    lambda m: m.get("brand", "").casefold() == "numatic"
    and re.sub(r"\s+", "", m.get("model", "")).casefold() == "nuc244nx",
    "standard NUC 244NX"
)
rc = find_model(
    lambda m: m.get("brand", "").casefold() == "numatic"
    and re.sub(r"[\s-]+", "", m.get("model", "")).casefold() in ("244nxrc", "nuc244nxrc"),
    "244NX-RC"
)

# The bare 244NX alias belongs only to the standard machine. The RC record
# must use explicit RC-bearing aliases to avoid OCR/selector cross-matching.
standard["model"] = "NUC 244NX"
standard["aliases"] = ["NUC244NX", "NUC 244 NX", "NUC-244NX", "244NX", "244 NX"]
rc["model"] = "244NX-RC"
rc["aliases"] = ["NUC244NX-RC", "NUC 244NX RC", "244 NX RC", "244NX RC"]

doc["dataset_version"] = "2026-12-09-alpha-3.81"
path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(assets / path.name).write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

build_path = app / "app/build.gradle.kts"
build = build_path.read_text(encoding="utf-8")
build, n_code = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 112", build, count=1)
build, n_name = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.81.0-alpha"', build, count=1)
if n_code != 1 or n_name != 1:
    raise SystemExit(f"ALFA 3.81: version metadata update failed code={n_code}, name={n_name}")
build_path.write_text(build, encoding="utf-8")
print("ALFA 3.81 applied: ambiguous bare 244NX alias removed from RC; exact aliases written to canonical and packaged Numatic catalogue; version 112.")
