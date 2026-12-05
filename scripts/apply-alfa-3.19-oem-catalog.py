from pathlib import Path
import json, re, sys

root = Path(sys.argv[1])
source = root / "data/expanded_manufacturer_models.json"
data = json.loads(source.read_text(encoding="utf-8"))
models = data["models"]
known = {(m["brand"].casefold(), re.sub(r"[^a-z0-9]", "", m["model"].casefold())) for m in models}

# Model families verified against current manufacturer product-category pages and catalogues.
additions = [
 ("Numatic","220NX","Szorowarka kompaktowa","Walk-Behind",["220 NX","220NX"]),
 ("Numatic","440NX","Szorowarka kompaktowa","Walk-Behind",["440 NX","440NX"]),
 ("Numatic","440NX Drive","Szorowarka kompaktowa z napędem","Walk-Behind",["440 NX Drive","440NXDrive"]),
 ("Numatic","440NX Flex","Szorowarka kompaktowa","Walk-Behind",["440 NX Flex","440NXFlex"]),
 ("Numatic","TT1840","Szorowarka prowadzona","Walk-Behind",["TT 1840","TT1840"]),
 ("Numatic","TTB1840NX-R","Szorowarka prowadzona","Walk-Behind",["TTB 1840 NX-R","TTB1840NXR"]),
 ("Numatic","TBL3045","Szorowarka prowadzona","Walk-Behind",["TBL 3045","TBL3045"]),
 ("Numatic","TBL4045","Szorowarka prowadzona","Walk-Behind",["TBL 4045","TBL4045"]),
 ("Numatic","TBL4055","Szorowarka prowadzona","Walk-Behind",["TBL 4055","TBL4055"]),
 ("Numatic","TBL4055T","Szorowarka prowadzona","Walk-Behind",["TBL 4055T","TBL4055T"]),
 ("Numatic","TBL6055","Szorowarka prowadzona","Walk-Behind",["TBL 6055","TBL6055"]),
 ("Numatic","TBL6055T","Szorowarka prowadzona","Walk-Behind",["TBL 6055T","TBL6055T"]),
 ("Numatic","TBL8572","Szorowarka prowadzona","Walk-Behind",["TBL 8572","TBL8572"]),
 ("Numatic","TT4045","Szorowarka prowadzona","Walk-Behind",["TT 4045","TT4045"]),
 ("Numatic","TT4055","Szorowarka prowadzona","Walk-Behind",["TT 4055","TT4055"]),
 ("Nilfisk","Dryft","Szorowarka kompaktowa","Walk-Behind",["Nilfisk Dryft"]),
 ("Nilfisk","SC550","Szorowarka prowadzona","Walk-Behind",["SC 550","SC550"]),
 ("Nilfisk","SC370","Szorowarka prowadzona","Walk-Behind",["SC 370","SC370"]),
 ("Nilfisk","SC650","Szorowarka prowadzona","Walk-Behind",["SC 650","SC650"]),
 ("Nilfisk","SC100","Szorowarka pionowa","Walk-Behind",["SC 100","SC100"]),
 ("Nilfisk","SC250","Szorowarka kompaktowa","Walk-Behind",["SC 250","SC250"]),
 ("Nilfisk","SC800 ST","Szorowarka prowadzona","Walk-Behind",["SC800ST","SC 800 ST"]),
 ("Nilfisk","SC3500","Szorowarka samojezdna","Ride-On",["SC 3500","SC3500"]),
 ("Nilfisk","SC4000","Szorowarka samojezdna","Ride-On",["SC 4000","SC4000"]),
 ("Nilfisk","SC5000","Szorowarka samojezdna","Ride-On",["SC 5000","SC5000"]),
 ("Nilfisk","SC6000","Szorowarka samojezdna","Ride-On",["SC 6000","SC6000"]),
 ("Nilfisk","SC6500","Szorowarka samojezdna","Ride-On",["SC 6500","SC6500"]),
 ("Nilfisk","BR652/752","Szorowarka samojezdna","Ride-On",["BR 652","BR 752","BR652/752"]),
 ("Nilfisk","BR755/755C/855","Szorowarka samojezdna","Ride-On",["BR 755","BR 755C","BR 855"]),
]
for brand, model, typ, group, aliases in additions:
    key = (brand.casefold(), re.sub(r"[^a-z0-9]", "", model.casefold()))
    if key in known:
        continue
    base = f"{brand} {model}"
    is_numatic = brand == "Numatic"
    docs = ("Numatic Support technical data exploded diagrams; " if is_numatic else "Nilfisk official product pages and technical documentation; ")
    queries = [
        {"view":"front","query":f"{base} floor scrubber front view"},
        {"view":"side","query":f"{base} floor scrubber side view"},
        {"view":"rear","query":f"{base} floor scrubber rear view"},
        {"view":"controls","query":f"{base} operator control panel"},
        {"view":"nameplate","query":f"{base} machine rating plate serial number"},
        {"view":"brush-deck","query":f"{base} brush deck squeegee underside"},
        {"view":"side-panel","query":f"{base} side panel service access"}
    ]
    models.append({
        "brand":brand, "model":model, "type":typ, "product_type":group,
        "aliases":aliases, "visual_search_terms":[f"{base} floor cleaning machine",f"{base} scrubber dryer"],
        "reference_image_queries":queries,
        "technical_document_search":f"{docs}{base} official operator manual parts list exploded diagram wiring diagram",
        "data_status":"Model potwierdzony w katalogu/na stronie producenta; wersję, rocznik i wyposażenie potwierdź z tabliczki znamionowej."
    })
    known.add(key)

# Expand image query diversity for existing entries without overwriting their existing records.
for item in models:
    brand, model = item.get("brand",""), item.get("model","")
    existing = {q.get("view") for q in item.get("reference_image_queries",[]) if isinstance(q,dict)}
    for view, suffix in [
        ("rear","rear view"),("side-panel","side panel service access"),
        ("brush-detail","brush deck and squeegee detail")
    ]:
        if view not in existing:
            item.setdefault("reference_image_queries",[]).append({
                "view":view,"query":f"{brand} {model} floor cleaning machine {suffix}"
            })
    if "visual_search_terms" not in item:
        item["visual_search_terms"] = [f"{brand} {model} floor cleaning machine"]

data["schema_version"] = max(int(data.get("schema_version",1)), 2)
data["description"] = "Expanded OEM-oriented model index with OCR aliases and multi-angle image queries. Model/variant details must be checked against the machine rating plate and manufacturer documentation."
source.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Copy the enriched data into Android assets and bump the app version.
app_root = Path(sys.argv[2]) if len(sys.argv) > 2 else root
assets = app_root / "app/src/main/assets"
assets.mkdir(parents=True, exist_ok=True)
(assets / "expanded_manufacturer_models.json").write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
build = app_root / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, c1 = re.subn(r"versionCode\\s*=\\s*\\d+", "versionCode = 50", config, count=1)
config, c2 = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.19.0-alpha"', config, count=1)
if c1 != 1 or c2 != 1:
    raise SystemExit("Could not safely update ALFA 3.19 version metadata.")
build.write_text(config, encoding="utf-8")
print(f"ALFA 3.19: {len(models)} indexed models; added {len(additions)} model candidates; extended multi-angle image queries.")
