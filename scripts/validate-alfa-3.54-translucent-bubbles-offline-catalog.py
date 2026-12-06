from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1]); assets=root/"app/src/main/assets"
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
start=main.index("private fun FloatingSoapBubbleOverlay")
end=main.index("@Composable\\nprivate fun BrandIntroScreen",start)
overlay=main[start:end]
for c in ["0xFFBDF7FF","0xFF62DDF2","0xFFB9A5FF","0xFFFFA9DD"]:
    assert f"Color({c}).copy(alpha = 0.5f)" in overlay
assert "repeat(xPositions.size)" in overlay and "FloatingSoapBubbleOverlay(startButtonWidth * 0.75f)" in main
assert ".border(3.dp, Color.White, CircleShape)" in overlay
assert ".shadow(11.dp, CircleShape, clip = false)" in overlay
def load(n): return json.loads((assets/n).read_text(encoding="utf-8"))
def norm(x): return re.sub(r"[^a-z0-9]+","-",x.lower()).strip("-")
num=load("numatic_models.json"); exp=load("expanded_manufacturer_models.json")
parts=load("machine_parts_index.json"); schem=load("machine_schematic_index.json")
models=num["models"]+exp["models"]; ids=[norm(x["brand"]+"-"+x["model"]) for x in models]
assert len(ids)==len(set(ids)) and len(ids)>=198
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in schem["models"]]==ids
for model,p,s in zip(models,parts["models"],schem["models"]):
    assert p["machine_id"]==s["catalog_identity"]==norm(model["brand"]+"-"+model["model"])
    assert len(p["part_families"])>=22
    assert len(s["schematic_search_terms"])>=13
    assert len(s["parts_search_terms"])>=13
    assert all(x.get("fitment_status")=="unverified" for x in p["part_families"] if x.get("part_number") is None)
    for part in p.get("verified_oem_parts",[]):
        assert part.get("part_number") and part.get("source_url","").startswith("https://")
assert "versionCode = 85" in build and 'versionName = "3.54.0-alpha"' in build
ET.parse(root/"app/src/main/AndroidManifest.xml")
print(f"ALFA 3.54 VALIDATION PASSED: {len(models)} models, strict ordered one-to-one machine/parts/schematic identity; >=22 part families and >=13 schematic/parts searches per model; OEM provenance retained; 50% bubble fill alpha and 75% START diameter; manifest valid.")
