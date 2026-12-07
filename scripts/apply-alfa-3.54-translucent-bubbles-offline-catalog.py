from pathlib import Path
import json,re,sys

root=Path(sys.argv[1]); app=Path(sys.argv[2])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
src=main.read_text(encoding="utf-8")
start=src.index("private fun FloatingSoapBubbleOverlay")
end=src.index("private fun BrandIntroScreen", start)
overlay=src[start:end]
for old,new in [
    ("Color.White,\\n                                Color(0xFFBDF7FF)","Color.White.copy(alpha = 0.5f),\\n                                Color(0xFFBDF7FF).copy(alpha = 0.5f)"),
    ("Color(0xFF62DDF2)","Color(0xFF62DDF2).copy(alpha = 0.5f)"),
    ("Color(0xFFB9A5FF)","Color(0xFFB9A5FF).copy(alpha = 0.5f)"),
    ("Color(0xFFFFA9DD)","Color(0xFFFFA9DD).copy(alpha = 0.5f)"),
]:
    if old not in overlay: raise SystemExit("ALFA 3.54: missing bubble fill stop: "+old)
    overlay=overlay.replace(old,new,1)
src=src[:start]+overlay+src[end:]

main.write_text(src,encoding="utf-8")

assets=app/"app/src/main/assets"
def load(name): return json.loads((assets/name).read_text(encoding="utf-8"))
def norm(x): return re.sub(r"[^a-z0-9]+","-",x.lower()).strip("-")
parts=load("machine_parts_index.json")
schem=load("machine_schematic_index.json")
models=load("numatic_models.json")["models"]+load("expanded_manufacturer_models.json")["models"]
ids=[norm(x["brand"]+"-"+x["model"]) for x in models]
pmap={x["machine_id"]:x for x in parts["models"]}
smap={x["catalog_identity"]:x for x in schem["models"]}
if len(ids)!=len(set(ids)) or set(ids)!=set(pmap) or set(ids)!=set(smap):
    raise SystemExit("ALFA 3.54: catalog/parts/schematic model identity mismatch")
new_families=[
("zespół ssawy: przeguby, rolki i mocowania","squeegee pivot caster wheel mounting kit OEM parts"),
("zawór spustowy i przewody zbiornika odzysku","recovery tank drain valve hose elbow spare parts"),
("czujniki poziomu, pływaki i zabezpieczenia zbiorników","tank level sensor float switch safety parts"),
("elementy mocowania baterii i przewody zasilające","battery tray restraint power cable connector replacement parts"),
]
schematic_queries=[
"manufacturer exploded view squeegee pivot caster mounting and recovery tank drain valve diagram",
"official wiring schematic tank level float sensor battery interlock fuse harness",
"OEM service parts manual serial range revision illustrated assemblies fasteners seals"
]
for identity in ids:
    row=pmap[identity]
    families=row.setdefault("part_families",[])
    existing={x.get("category","").strip().casefold() for x in families}
    for category,_ in new_families:
        if category.casefold() not in existing:
            families.append({"category":category,"part_number":None,"fitment_status":"unverified",
                "verification_note":"Rodzina wyszukiwawcza, niepotwierdzona część OEM. Wymaga porównania z katalogiem producenta, wariantem i numerem seryjnym."})
            existing.add(category.casefold())
    s=smap[identity]
    model=next(x for x in models if norm(x["brand"]+"-"+x["model"])==identity)
    label=model["brand"]+" "+model["model"]
    for q in schematic_queries:
        term=label+" "+q
        if term not in s.setdefault("schematic_search_terms",[]): s["schematic_search_terms"].append(term)
    for _,q in new_families:
        term=label+" official OEM "+q
        if term not in s.setdefault("parts_search_terms",[]): s["parts_search_terms"].append(term)
parts["models"]=[pmap[i] for i in ids]
schem["models"]=[smap[i] for i in ids]
parts["dataset_version"]="3.54"
schem["dataset_version"]="3.54"
for name,obj in [("machine_parts_index.json",parts),("machine_schematic_index.json",schem)]:
    (assets/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (root/"data"/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
build=app/"app/build.gradle.kts"
cfg=build.read_text(encoding="utf-8")
cfg,n1=re.subn(r"versionCode\s*=\s*84","versionCode = 85",cfg,count=1)
cfg,n2=re.subn(r'versionName\s*=\s*"3\.53\.0-alpha"','versionName = "3.54.0-alpha"',cfg,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.54: expected version 3.53 metadata not found")
build.write_text(cfg,encoding="utf-8")
print(f"ALFA 3.54 applied: 50% bubble fill alpha; retained 11 bubbles, 75% START diameter, rim/highlights/shadow/motion; {len(ids)} models received +4 unverified part-family search categories and +3 schematic search dimensions; model order and verified OEM rows preserved.")
