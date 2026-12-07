from pathlib import Path
import json, re, sys, urllib.request, hashlib, shutil

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
data = repo / "data"
assets = app / "app/src/main/assets"
image_dir = assets / "reference-images"
image_dir.mkdir(parents=True, exist_ok=True)

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")

# Exact model photographs whose individual Commons file pages explicitly grant CC0.
# These are bundled as visual references, not as proof that an arbitrary machine is that model.
media = [
    {
        "brand": "Kärcher", "model": "B 40 RS",
        "file": "kaercher_b40_rs_cc0.jpg",
        "url": "https://upload.wikimedia.org/wikipedia/commons/3/3f/Autolaveuse_K%C3%A4rcher_B_40_RS.jpg",
        "page": "https://commons.wikimedia.org/wiki/File:Autolaveuse_K%C3%A4rcher_B_40_RS.jpg",
        "author": "Benoît Prieur",
        "license": "CC0 1.0",
        "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "sha1": "66f0f4c2899d1b1777cbfc31cfe16845161304a1",
        "note": "Zdjęcie przedstawia Kärcher B 40 RS; CC0 potwierdzone na stronie pliku Wikimedia Commons."
    },
    {
        "brand": "Comac", "model": "Innova 85B",
        "file": "comac_innova_85b_cc0.jpg",
        "url": "https://upload.wikimedia.org/wikipedia/commons/4/41/Moscow%2C_Paveletskaya_Plaza%2C_Comac_Innova_85b_sweeper%2C_June_2025_02.jpg",
        "page": "https://commons.wikimedia.org/wiki/File:Moscow,_Paveletskaya_Plaza,_Comac_Innova_85b_sweeper,_June_2025_02.jpg",
        "author": "Retired electrician",
        "license": "CC0 1.0",
        "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "sha1": None,
        "note": "Zdjęcie przedstawia Comac Innova 85B; CC0 potwierdzone na stronie pliku Wikimedia Commons."
    }
]

models_path = data / "expanded_manufacturer_models.json"
parts_path = data / "machine_parts_index.json"
schematic_path = data / "machine_schematic_index.json"
expanded = read(models_path)
parts = read(parts_path)
schematics = read(schematic_path)
model_rows = expanded["models"]
part_rows = parts["models"]
schematic_rows = schematics["models"]

def add_model(item):
    brand, model = item["brand"], item["model"]
    identity = slug(brand + " " + model)
    existing = next((m for m in model_rows if m["brand"].lower() == brand.lower() and m["model"].lower() == model.lower()), None)
    if existing is None:
        canonical = f"{brand} {model}"
        views = [
            ("front", "front three-quarter view"), ("left-side", "left side full machine view"),
            ("right-side", "right side full machine view"), ("rear", "rear view"),
            ("controls", "operator controls and steering"), ("brush-deck", "brush deck and squeegee"),
            ("squeegee", "squeegee assembly close-up"), ("tank", "solution and recovery tanks"),
            ("nameplate", "rating plate and serial number"), ("battery", "battery compartment")
        ]
        existing = {
            "brand": brand, "model": model,
            "type": "Szorowarka samojezdna",
            "product_type": "Ride-On",
            "aliases": [re.sub(r"\s+", "", model)],
            "visual_search_terms": [
                f"{canonical} floor scrubber machine",
                f"{canonical} walk around machine",
                f"{canonical} operator controls and brush deck"
            ],
            "reference_image_queries": [
                {"view": view, "query": f"{canonical} floor scrubber {detail}"}
                for view, detail in views
            ],
            "technical_document_search": f"{canonical} official operator manual parts list exploded diagram wiring schematic",
            "data_status": "Model dodany na podstawie zdjęcia identyfikacyjnego CC0; numery OEM i zgodność części wymagają potwierdzenia po wariancie i numerze seryjnym.",
            "catalog_identity": identity,
            "schematic_search_terms": [
                f"{canonical} official exploded parts diagram",
                f"{canonical} official wiring electrical schematic",
                f"{canonical} manufacturer service manual technical drawing",
                f"{canonical} brush deck squeegee tank drive assembly diagram"
            ],
            "parts_search_terms": [
                f"{canonical} official OEM spare parts catalog",
                f"{canonical} OEM brush squeegee filter hose motor battery parts",
                f"{canonical} exploded parts list serial number"
            ],
            "official_documents": []
        }
        model_rows.append(existing)

        template = part_rows[0]
        new_part = json.loads(json.dumps(template))
        new_part["machine_id"] = identity
        new_part["brand"] = brand
        new_part["model"] = model
        new_part["verified_oem_parts"] = []
        new_part["source_status"] = "generic_categories_only; no model-specific OEM part numbers verified"
        new_part["part_families"] = [
            {
                "category": x.get("category", "część eksploatacyjna"),
                "part_number": None,
                "fitment_status": "unverified",
                "verification_note": "Rodzina wyszukiwawcza — nie jest numerem OEM. Potwierdź wariant, szerokość roboczą i numer seryjny."
            } for x in template.get("part_families", [])
        ]
        part_rows.append(new_part)

        new_schematic = {
            "brand": brand,
            "model": model,
            "catalog_identity": identity,
            "official_document_urls": [],
            "schematic_search_terms": list(existing["schematic_search_terms"]),
            "parts_search_terms": list(existing["parts_search_terms"])
        }
        schematic_rows.append(new_schematic)
    else:
        identity = existing.get("catalog_identity") or slug(brand + " " + model)
        existing["catalog_identity"] = identity
    return existing, identity

manifest = {"schema_version": 1, "dataset_version": "2026-12-07-alpha-3.58", "images": []}
for item in media:
    model, identity = add_model(item)
    target = image_dir / item["file"]
    if not target.exists() or target.stat().st_size < 50000:
        request = urllib.request.Request(item["url"], headers={"User-Agent": "AML-CleanTech-by-GAEL/3.58 (offline reference asset build)"})
        with urllib.request.urlopen(request, timeout=45) as response:
            payload = response.read(12 * 1024 * 1024 + 1)
        if len(payload) > 12 * 1024 * 1024:
            raise SystemExit("Reference image exceeds 12 MiB: " + item["file"])
        if not payload.startswith(b"\xff\xd8\xff"):
            raise SystemExit("Downloaded reference is not a JPEG: " + item["file"])
        target.write_bytes(payload)
    if item["sha1"] and hashlib.sha1(target.read_bytes()).hexdigest() != item["sha1"]:
        raise SystemExit("SHA-1 mismatch for " + item["file"])
    if target.stat().st_size < 50000:
        raise SystemExit("Downloaded reference image is unexpectedly small: " + item["file"])
    model.setdefault("reference_image_assets", [])
    if not any(x.get("file") == item["file"] for x in model["reference_image_assets"]):
        model["reference_image_assets"].append({
            "file": item["file"], "view": "Widok ogólny",
            "license": item["license"], "author": item["author"], "source_url": item["page"]
        })
    manifest["images"].append({
        "machine_id": identity,
        "brand": item["brand"], "model": item["model"],
        "file": item["file"], "view": "Widok ogólny",
        "license": item["license"], "license_url": item["license_url"],
        "author": item["author"], "source_url": item["page"],
        "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "bytes": target.stat().st_size
    })

# Strict order: catalog models, parts rows and schematic rows must remain aligned.
all_models = read(data / "numatic_models.json")["models"] + model_rows
ids = [slug(m["brand"] + " " + m["model"]) for m in all_models]
if len(ids) != len(set(ids)):
    raise SystemExit("Duplicate model identity after reference-model import.")
if [x["machine_id"] for x in part_rows] != ids:
    raise SystemExit("Parts index order/link mismatch after adding reference models.")
if [x["catalog_identity"] for x in schematic_rows] != ids:
    raise SystemExit("Schematic index order/link mismatch after adding reference models.")

for obj in (expanded, parts, schematics):
    obj["dataset_version"] = "2026-12-07-alpha-3.58"
write(models_path, expanded)
write(parts_path, parts)
write(schematic_path, schematics)
write(assets / "reference_images_manifest.json", manifest)

# Keep packaged catalogues byte-for-byte synchronized with canonical repository data.
for path in (models_path, parts_path, schematic_path):
    shutil.copy2(path, assets / path.name)

# Seed bundled CC0 reference photos into the same local Room reference-photo table used
# by user-confirmed images, so the image comparison works without a network connection.
main_path = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
main = main_path.read_text(encoding="utf-8")
anchor = '    val savedImages by dao.observeMachineImages().collectAsState(initial = emptyList())'
if "seedBundledReferenceImages" not in main:
    if anchor not in main:
        raise SystemExit("Could not locate machine identification screen image-observer anchor.")
    insertion = anchor + '''
    LaunchedEffect(machineCatalog.size, savedImages.size) {
        runCatching {
            val manifest = org.json.JSONObject(
                context.assets.open("reference_images_manifest.json").bufferedReader(Charsets.UTF_8).use { it.readText() }
            )
            val images = manifest.optJSONArray("images") ?: org.json.JSONArray()
            val existingSources = savedImages.map { it.note }.toSet()
            val directory = File(context.filesDir, "machine-reference-bundled").apply { mkdirs() }
            for (index in 0 until images.length()) {
                val item = images.optJSONObject(index) ?: continue
                val fileName = item.optString("file")
                val machineId = item.optString("machine_id")
                if (fileName.isBlank() || machineId.isBlank()) continue
                val sourceTag = "BUNDLED_REFERENCE_ASSET:$fileName"
                if (existingSources.any { it.contains(sourceTag) }) continue
                val target = File(directory, fileName)
                if (!target.exists() || target.length() < 50000L) {
                    context.assets.open("reference-images/$fileName").use { input ->
                        target.outputStream().use { output -> input.copyTo(output) }
                    }
                }
                val bitmap = BitmapFactory.decodeFile(target.absolutePath) ?: error("Nie można odczytać zasobu $fileName")
                val hash = try { computeVisualHash(bitmap) } finally { /* recycled below after feature extraction */ }
                val features = try { computeVisualFeatureTokens(bitmap) } finally { bitmap.recycle() }
                val notes = sourceTag + " • Wikimedia Commons • " + item.optString("license") + " • autor: " + item.optString("author") + " • " + item.optString("source_url")
                dao.insertMachineImageReference(
                    MachineImageReferenceEntity(
                        UUID.randomUUID().toString(), machineId, target.absolutePath, "REFERENCE",
                        features, "", notes, viewAngle = item.optString("view", "Widok ogólny"), visualHash = hash
                    )
                )
            }
        }.onFailure { android.util.Log.e("OfflineReferenceImages", "Bundled reference seed failed", it) }
    }'''
    main = main.replace(anchor, insertion, 1)
    main_path.write_text(main, encoding="utf-8")

build_path = app / "app/build.gradle.kts"
build = build_path.read_text(encoding="utf-8")
build = re.sub(r'versionCode\s*=\s*\d+', 'versionCode = 89', build, count=1)
build = re.sub(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.58.0-alpha"', build, count=1)
build_path.write_text(build, encoding="utf-8")

print("ALFA 3.58 applied: 2 exact CC0 machine photos downloaded and bundled; model, parts and schematic indices extended in order; Room reference seeding added; version 89.")
