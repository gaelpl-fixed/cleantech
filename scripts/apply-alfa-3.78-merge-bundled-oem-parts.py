#!/usr/bin/env python3
"""Merge already bundled, source-verified OEM part files into the app's active index."""
from pathlib import Path
import json, sys

root = Path(sys.argv[1])
assets = root / "app/src/main/assets"
index_path = assets / "machine_parts_index.json"
index = json.loads(index_path.read_text(encoding="utf-8"))
rows = index.get("models", [])

def norm(s):
    return " ".join(str(s or "").strip().lower().split())

by_identity = {(norm(r.get("brand")), norm(r.get("model"))): r for r in rows}
added = {}
matched = {}
skipped = []

def merge_part(row, item, source_default, label):
    number = str(item.get("number") or item.get("part_number") or "").strip()
    name = str(item.get("name") or "").strip()
    source = str(item.get("verification_source") or item.get("source_url") or source_default or "").strip()
    if not number or not name or not source.startswith("https://"):
        skipped.append(f"{label}: invalid item {number!r}")
        return
    verified = row.setdefault("verified_oem_parts", [])
    if not isinstance(verified, list):
        raise SystemExit(f"verified_oem_parts is not an array for {row.get('machine_id')}")
    if any(str(x.get("part_number", "")).strip() == number for x in verified):
        return
    verified.append({
        "part_number": number,
        "name": name,
        "assembly": str(item.get("assembly") or "Zespół do ustalenia").strip(),
        "variant": str(item.get("variant") or item.get("note") or "Sprawdź wariant i numer seryjny").strip(),
        "source_url": source,
        "fitment_models": list(item.get("machine_models") or [row.get("model", "")]),
        "verification_status": str(item.get("verification_status") or "Pozycja wykazana w dokumencie OEM; potwierdź wariant i numer seryjny").strip(),
        "note": str(item.get("note") or "").strip()
    })
    added[row["machine_id"]] = added.get(row["machine_id"], 0) + 1

# Numatic exploded OEM drawing: apply only to exact model names explicitly listed per part.
numatic_path = assets / "numatic_nuc244nx_oem_parts.json"
if numatic_path.exists():
    doc = json.loads(numatic_path.read_text(encoding="utf-8"))
    default_source = doc.get("source_url", "")
    for item in doc.get("parts", []):
        exact_models = item.get("machine_models") or doc.get("models") or []
        for model_alias in exact_models:
            target = by_identity.get((norm("Numatic"), norm(model_alias)))
            if target is None:
                continue
            merge_part(target, item, default_source, f"Numatic/{model_alias}")
            matched[model_alias] = matched.get(model_alias, 0) + 1

# TASKI swingo 455 accessory/OEM information from the dedicated source file.
taski_path = assets / "taski_swingo_455_oem_parts.json"
if taski_path.exists():
    doc = json.loads(taski_path.read_text(encoding="utf-8"))
    target = by_identity.get((norm(doc.get("manufacturer") or "TASKI"), norm(doc.get("model") or "swingo 455")))
    if target is not None:
        for item in doc.get("parts", []):
            merge_part(target, item, doc.get("source_url", ""), "TASKI/swingo 455")
            matched["TASKI swingo 455"] = matched.get("TASKI swingo 455", 0) + 1

index["dataset_version"] = "2026-12-08-oem-merge-3.78"
index["description"] = (index.get("description", "").rstrip() +
    " Verified OEM rows from bundled dedicated catalogues are merged into verified_oem_parts; exact model fitment only.")
index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("ALFA 3.78 OEM merge complete")
print("Added unique verified part rows by machine:", json.dumps(added, ensure_ascii=False, sort_keys=True))
print("Exact aliases matched:", json.dumps(matched, ensure_ascii=False, sort_keys=True))
print("Skipped/unmatched source items:", len(skipped))
for item in skipped[:10]:
    print("SKIP:", item)

# Version metadata
build_path = root / "app/build.gradle.kts"
build = build_path.read_text(encoding="utf-8")
import re
build, c = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 109", build, count=1)
build, n = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.78.0-alpha"', build, count=1)
if c != 1 or n != 1:
    raise SystemExit(f"Version metadata update failed: code={c}, name={n}")
build_path.write_text(build, encoding="utf-8")
