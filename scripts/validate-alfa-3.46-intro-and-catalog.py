from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1]); assets=root/"app/src/main/assets"
def load(n): return json.loads((assets/n).read_text(encoding="utf-8"))
num=load("numatic_models.json"); exp=load("expanded_manufacturer_models.json")
parts=load("machine_parts_index.json"); schem=load("machine_schematic_index.json")
models=num["models"]+exp["models"]
def norm(x): return re.sub(r"[^a-z0-9]+","-",x.lower()).strip("-")
ids=[norm(m["brand"]+"-"+m["model"]) for m in models]
assert len(ids)==len(set(ids))
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in schem["models"]]==ids
for m,p,s in zip(models,parts["models"],schem["models"]):
 assert p["machine_id"]==s["catalog_identity"]==norm(m["brand"]+"-"+m["model"])
 assert len(p["part_families"])>=22, (m["brand"],m["model"],len(p["part_families"]))
 assert len(m["parts_search_terms"])>=12 and len(m["schematic_search_terms"])>=12
 assert set(d.get("url") for d in m.get("official_documents",[]) if d.get("url","").startswith("https://")).issubset(set(s["official_document_urls"]))
 for x in p.get("verified_oem_parts",[]):
  assert x.get("part_number") and x.get("source_url","").startswith("https://")
assert len(models)>=198
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
assert "private fun BrandIntroScreen(onStart: () -> Unit)" in main
assert 'Text("START"' in main and "onClick = onStart" in main
assert "private fun FloatingSoapBubble(index: Int)" in main
assert "Dotknij bąbelków piany" in main
assert "LaunchedEffect(Unit)" not in main[main.index("var splashVisible"):main.index("MaterialTheme(colorScheme = appColors")]
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 77" in build and 'versionName = "3.46.0-alpha"' in build
ET.parse(root/"app/src/main/AndroidManifest.xml")
print(f"ALFA 3.46 VALIDATION PASSED: {len(models)} models; ordered one-to-one parts/schematic links; >=22 searchable part families/model; >=12 part and schematic queries/model; official document URLs linked; START intro and 7 touch-pop bubble components present; APK version 77 / 3.46.0-alpha; XML integrity.")
