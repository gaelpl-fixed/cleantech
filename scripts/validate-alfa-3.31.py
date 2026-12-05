from pathlib import Path
import json,re,sys
root=Path(sys.argv[1]); assets=root/"app/src/main/assets"
data=json.loads((assets/"expanded_manufacturer_models.json").read_text(encoding="utf-8"))
rows=data["models"]
def norm(s): return re.sub(r"[^a-z0-9]","",s.lower())
keys=[(norm(x["brand"]),norm(x["model"])) for x in rows]
assert len(keys)==len(set(keys)),"duplikat modelu"
required=[("Nilfisk","SC100"),("Nilfisk","SC250"),("Nilfisk","SC351"),("Nilfisk","SC370"),("Nilfisk","SC401"),("Nilfisk","SC430"),("Nilfisk","SC450B"),("Nilfisk","SC500"),("Nilfisk","SC530"),("TASKI","swingo 455"),("TASKI","swingo 1255"),("Numatic","TBL3045"),("Numatic","TBL4045"),("Numatic","TBL4055"),("Numatic","TT4045"),("Numatic","TT4055")]
for brand,model in required:
 x=next((x for x in rows if norm(x["brand"])==norm(brand) and norm(x["model"])==norm(model)),None)
 assert x is not None,f"brak modelu {brand} {model}"
 assert len(x.get("reference_image_queries",[]))>=9
 assert len(x.get("official_document_urls",[]))>=1
 assert x.get("schematic_search_terms") and x.get("parts_search_terms")
taski=json.loads((assets/"taski_swingo_455_oem_parts.json").read_text(encoding="utf-8"))
assert len(taski["parts"])==4
assert len({x["number"] for x in taski["parts"]})==4
assert all(x["verification_source"]==taski["source_url"] for x in taski["parts"])
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
assert "taskiSwingo455OemParts" in main and "taskiSwingo455OemCompatibility" in main
assert "parts + numaticNuc244NxOemParts + nilfiskOemParts + tennantT191OemParts + taskiSwingo455OemParts" in main
assert "numaticNuc244NxOemCompatibility + nilfiskOemCompatibility + tennantT191OemCompatibility + taskiSwingo455OemCompatibility" in main
cfg=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert 'versionName = "3.31.0-alpha"' in cfg and "versionCode = 62" in cfg
print(f"ALFA 3.31 validation: {len(rows)} unikalnych modeli; 16 rozszerzeń/rekordów kontrolnych, 9 widoków na model; 4 części TASKI i mapowania OEM OK.")
