#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, re, sys, time, urllib.error, urllib.request

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
assets = app / "app/src/main/assets"

def read(name):
    return json.loads((assets / name).read_text(encoding="utf-8"))

def write(name, obj):
    (assets / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

identity = "hako-jonas-1450"
model = next((x for x in read("expanded_manufacturer_models.json")["models"]
              if x.get("catalog_identity") == identity), None)
if model is None:
    raise SystemExit("ALFA 3.86: Hako Jonas 1450 identity missing.")

model["visual_search_terms"] = list(dict.fromkeys(model.get("visual_search_terms", []) + [
    "Hako Jonas 1450 front view",
    "Hako Jonas 1450 side view",
    "Hako Jonas 1450 rear view"
]))
model["reference_image_queries"] = [
    {"view": "rear", "query": "Hako Jonas 1450 rear three-quarter view"},
    {"view": "side", "query": "Hako Jonas 1450 side profile"},
    {"view": "front", "query": "Hako Jonas 1450 front three-quarter view"}
]
expanded_path = assets / "expanded_manufacturer_models.json"
expanded = read("expanded_manufacturer_models.json")
for row in expanded["models"]:
    if row.get("catalog_identity") == identity:
        row.update(model)
expanded["dataset_version"] = "2026-12-14-alpha-3.86"
write("expanded_manufacturer_models.json", expanded)

# Two additional Commons angles complement the already bundled rear-view photo.
# Both depict the exact Jonas 1450 and are published under CC BY-SA 3.0.
images = [
    {
        "file": "hako-jonas-1450-i.jpg",
        "url": "https://upload.wikimedia.org/wikipedia/commons/7/7b/Hako_Jonas_1450_i.jpg",
        "source": "https://commons.wikimedia.org/wiki/File:Hako_Jonas_1450_i.jpg",
        "bytes": 445852,
        "sha1": "2085815ae8c036c10d25119916a64e537a42a720",
        "view": "side three-quarter view"
    },
    {
        "file": "hako-jonas-1450-v.jpg",
        "url": "https://upload.wikimedia.org/wikipedia/commons/d/d8/Hako_Jonas_1450_v.jpg",
        "source": "https://commons.wikimedia.org/wiki/File:Hako_Jonas_1450_v.jpg",
        "bytes": 303478,
        "sha1": "1c77443c0681602fb1b3d4c881f5a017cc71884e",
        "view": "front three-quarter view"
    }
]
directory = assets / "reference-images"
directory.mkdir(parents=True, exist_ok=True)
manifest = read("reference_images_manifest.json")
existing = {x.get("file") for x in manifest.get("images", [])}
for item in images:
    if item["file"] in existing:
        raise SystemExit(f"ALFA 3.86: duplicate image manifest entry {item['file']}")
    request = urllib.request.Request(item["url"], headers={"User-Agent": "AML-CleanTech/3.86 (offline machine reference app)"})
    data = None
    last_error = None
    for attempt in range(7):
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                data = response.read()
            break
        except urllib.error.HTTPError as error:
            last_error = error
            if error.code not in (429, 500, 502, 503, 504) or attempt == 6:
                raise
            time.sleep(min(90, 8 * (2 ** attempt)))
        except (urllib.error.URLError, TimeoutError) as error:
            last_error = error
            if attempt == 6:
                raise
            time.sleep(min(90, 8 * (2 ** attempt)))
    if data is None:
        raise SystemExit(f"ALFA 3.86: image download failed: {last_error}")
    if len(data) != item["bytes"] or hashlib.sha1(data).hexdigest() != item["sha1"]:
        raise SystemExit(f"ALFA 3.86: Commons bytes/SHA-1 mismatch for {item['file']}")
    if not data.startswith(b"\\xff\\xd8") or not data.endswith(b"\\xff\\xd9"):
        raise SystemExit(f"ALFA 3.86: incomplete JPEG {item['file']}")
    (directory / item["file"]).write_bytes(data)
    manifest.setdefault("images", []).append({
        "file": item["file"], "machine_id": identity, "brand": "Hako", "model": "Jonas 1450",
        "view": item["view"], "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        "source_url": item["source"], "direct_file_url": item["url"],
        "author": "Norbert Schnitzler", "license": "CC BY-SA 3.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/3.0/",
        "changes": "No changes; original Commons JPEG bundled."
    })
    existing.add(item["file"])
manifest["dataset_version"] = "2026-12-14-alpha-3.86"
write("reference_images_manifest.json", manifest)

attribution = directory / "ATTRIBUTION-Hako-Jonas-1450.txt"
attribution.write_text(
    "Hako Jonas 1450 reference photographs\n"
    "Author: Norbert Schnitzler\n"
    "Sources:\n"
    "https://commons.wikimedia.org/wiki/File:Hako_Jonas_1450_h.jpg\n"
    "https://commons.wikimedia.org/wiki/File:Hako_Jonas_1450_i.jpg\n"
    "https://commons.wikimedia.org/wiki/File:Hako_Jonas_1450_v.jpg\n"
    "License: Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0)\n"
    "License text: https://creativecommons.org/licenses/by-sa/3.0/\n"
    "Changes: none; original files reproduced without modification.\n",
    encoding="utf-8"
)

# The shared offline recognition seeder consumes the complete manifest.
main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
if "reference_images_manifest.json" not in main or "machine-reference-bundled" not in main:
    raise SystemExit("ALFA 3.86: shared offline image seeding path missing.")

build_path = app / "app/build.gradle.kts"
build = build_path.read_text(encoding="utf-8")
build = re.sub(r"versionCode\\s*=\\s*\\d+", "versionCode = 117", build, count=1)
build = re.sub(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.86.0-alpha"', build, count=1)
if "versionCode = 117" not in build or 'versionName = "3.86.0-alpha"' not in build:
    raise SystemExit("ALFA 3.86: version metadata update failed.")
build_path.write_text(build, encoding="utf-8")
print("ALFA 3.86 applied: two additional exact-model Hako Jonas 1450 Commons views bundled; source SHA-1, JPEG integrity, SHA-256, license and attribution checked; shared offline recognition seeder retained; version 117.")
