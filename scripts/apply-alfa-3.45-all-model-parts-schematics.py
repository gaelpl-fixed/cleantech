from pathlib import Path
import json,re,sys
root=Path(sys.argv[1]); app=Path(sys.argv[2]); data=root/"data"; assets=app/"app/src/main/assets"
def load(p): return json.loads(p.read_text(encoding="utf-8"))
num=load(assets/"numatic_models.json"); exp=load(assets/"expanded_manufacturer_models.json")
build_path=app/"app/build.gradle.kts"
build_text=build_path.read_text(encoding="utf-8")
build_text,n=re.subn(r"versionCode\s*=\s*\d+", "versionCode = 76", build_text, count=1)
if n != 1: raise SystemExit("ALFA 3.45: expected one versionCode declaration")
build_text,n=re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.45.0-alpha"', build_text, count=1)
if n != 1: raise SystemExit("ALFA 3.45: expected one versionName declaration")
build_path.write_text(build_text,encoding="utf-8")
parts=load(assets/"machine_parts_index.json"); schem=load(assets/"machine_schematic_index.json")
models=num["models"]+exp["models"]
def norm(x): return re.sub(r"[^a-z0-9]+","-",x.lower()).strip("-")
ids=[norm(m["brand"]+"-"+m["model"]) for m in models]
pmap={x["machine_id"]:x for x in parts["models"]}; smap={x["catalog_identity"]:x for x in schem["models"]}
if len(ids)!=len(set(ids)): raise SystemExit("ALFA 3.45: duplicate model identities")
extra=[
("silnik podciśnienia / turbina ssąca","vacuum motor fan assembly exploded parts"),
("pompa dozująca / układ doprowadzania roztworu","solution pump solenoid valve plumbing parts"),
("sterownik trakcji / moduł elektroniczny","traction controller PCB wiring harness parts"),
("złącza, przewody i zabezpieczenia elektryczne","electrical connectors fuses cable harness parts"),
("łożyska, tuleje i uszczelnienia napędu","drive bearings bushings seals replacement parts"),
("zespół zbiornika i mocowania pokryw","recovery solution tank lid latch seals assembly"),
]
for m in models:
 key=m["brand"]+" "+m["model"]; identity=norm(key)
 if identity not in pmap or identity not in smap: raise SystemExit("ALFA 3.45: missing part/schematic index "+identity)
 row=pmap[identity]; fam=row.setdefault("part_families",[])
 have={x.get("category","").strip().lower() for x in fam}
 for category,query in extra:
  if category.lower() not in have:
   fam.append({"category":category,"part_number":None,"fitment_status":"unverified","verification_note":"Kategoria do wyszukania w katalogu OEM; nie jest potwierdzonym numerem części. Dobór po wariancie i numerze seryjnym."})
   have.add(category.lower())
 m["schematic_search_terms"]=list(dict.fromkeys(m.get("schematic_search_terms",[])+[
  key+" official OEM exploded drawing chassis tank brush deck squeegee",
  key+" official electrical wiring diagram controller harness",
  key+" manufacturer parts manual assembly groups serial number revision",
  key+" service manual hydraulic water vacuum drive system diagram"
 ]))
 m["parts_search_terms"]=list(dict.fromkeys(m.get("parts_search_terms",[])+[
  key+" OEM parts list vacuum motor pump controller wiring harness",
  key+" manufacturer spare parts assembly numbers serial number",
  key+" OEM tank lid seals bearings drive assembly replacement parts",
  key+" official parts catalogue brush deck squeegee water recovery system"
 ]))
 smap[identity]["schematic_search_terms"]=list(dict.fromkeys(smap[identity].get("schematic_search_terms",[])+m["schematic_search_terms"]))
 smap[identity]["parts_search_terms"]=list(dict.fromkeys(smap[identity].get("parts_search_terms",[])+m["parts_search_terms"]))
 smap[identity]["official_document_urls"]=list(dict.fromkeys(smap[identity].get("official_document_urls",[])+[
  d["url"] for d in m.get("official_documents",[]) if d.get("url","").startswith("https://")
 ]))
parts["models"]=[pmap[i] for i in ids]; schem["models"]=[smap[i] for i in ids]
parts["dataset_version"]="3.45"; schem["dataset_version"]="3.45"
for path,obj in [(assets/"numatic_models.json",num),(assets/"expanded_manufacturer_models.json",exp),(assets/"machine_parts_index.json",parts),(assets/"machine_schematic_index.json",schem)]:
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
for name,obj in [("numatic_models.json",num),("expanded_manufacturer_models.json",exp),("machine_parts_index.json",parts),("machine_schematic_index.json",schem)]:
 (data/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
oem=sum(len(x.get("verified_oem_parts",[])) for x in parts["models"])
print(f"ALFA 3.45 applied: {len(models)} models; {oem} manufacturer-listed OEM part records retained; +6 searchable part families per model; 4 additional schematic and parts search dimensions per model; official document URLs synchronized; indexes rebuilt in catalog order.")
