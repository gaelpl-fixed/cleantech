from pathlib import Path
import json,re,sys
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); data=repo/"data"; assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
exp_path=data/"expanded_manufacturer_models.json"; parts_path=data/"machine_parts_index.json"; sch_path=data/"machine_schematic_index.json"
exp=read(exp_path); parts=read(parts_path); sch=read(sch_path)
brand,model="Kärcher","B 40 Ep"; identity=slug(brand+" "+model)
if any(x.get("catalog_identity")==identity for x in exp["models"]): raise SystemExit("ALFA 3.61: model already exists")
url="https://s1.kaercher-media.com/documents/manuals/raw/002/BTA-5278787-002-03.pdf"
m={"brand":brand,"model":model,"type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["B40 Ep","B 40 Ep","B40EP"],"visual_search_terms":["Kärcher B 40 Ep floor scrubber","Kärcher B 40 Ep walk behind scrubber front view","Kärcher B 40 Ep rear squeegee assembly"],"reference_image_queries":[{"view":"front","query":"Kärcher B 40 Ep floor scrubber front view"},{"view":"side","query":"Kärcher B 40 Ep floor scrubber side view"},{"view":"rear","query":"Kärcher B 40 Ep floor scrubber rear view"},{"view":"nameplate","query":"Kärcher B 40 Ep rating plate model serial number"},{"view":"brush-deck","query":"Kärcher B 40 Ep brush deck close up"}],"technical_document_search":"Kärcher B 40 Ep official BTA-5278787-002-03 exploded parts diagram","data_status":"Osobny wariant B 40 Ep. Oficjalny PDF producenta zawiera rysunek rozstrzelony; potwierdź wariant wykonania i numer seryjny przed doborem części.","catalog_identity":identity,"schematic_search_terms":["Kärcher B 40 Ep BTA-5278787-002-03 official exploded parts diagram","Kärcher B 40 Ep brush assembly exploded view","Kärcher B 40 Ep squeegee assembly exploded drawing","Kärcher B 40 Ep wheel and tank exploded parts"],"parts_search_terms":["Kärcher B 40 Ep OEM parts list BTA-5278787-002-03","Kärcher B 40 Ep brush squeegee wheel tank replacement parts"],"official_documents":[{"title":"Kärcher B 40 Ep – official exploded parts diagram (BTA-5278787-002-03)","assembly":"Rysunek rozstrzelony i wykaz pozycji; PDF producenta, strona 12. Nie stosować automatycznie do B 40 W.","url":url,"document_type":"manufacturer_exploded_parts_pdf"}]}
exp["models"].append(m)
row=json.loads(json.dumps(parts["models"][0])); row.update({"machine_id":identity,"brand":brand,"model":model,"verified_oem_parts":[],"source_status":"official_exploded_pdf_linked; exact OEM part numbers not yet independently verified"})
parts["models"].append(row)
srow={"brand":brand,"model":model,"catalog_identity":identity,"official_document_urls":[url],"schematic_search_terms":m["schematic_search_terms"],"parts_search_terms":m["parts_search_terms"]}
sch["models"].append(srow)
# Match canonical catalogue order (Numatic records followed by expanded manufacturers)
all_ids=[slug(x["brand"]+" "+x["model"]) for x in read(data/"numatic_models.json")["models"]+exp["models"]]
if len(all_ids)!=len(set(all_ids)): raise SystemExit("ALFA 3.61: duplicate model identities")
parts["models"].sort(key=lambda x: all_ids.index(x["machine_id"]) if x["machine_id"] in all_ids else 999999)
sch["models"].sort(key=lambda x: all_ids.index(x["catalog_identity"]) if x["catalog_identity"] in all_ids else 999999)
if [x["machine_id"] for x in parts["models"]]!=all_ids: raise SystemExit("ALFA 3.61: parts order / model mapping mismatch")
if [x["catalog_identity"] for x in sch["models"]]!=all_ids: raise SystemExit("ALFA 3.61: schematic order / model mapping mismatch")
for obj in (exp,parts,sch): obj["dataset_version"]="2026-12-07-alpha-3.61"
for p,o in ((exp_path,exp),(parts_path,parts),(sch_path,sch)): write(p,o); write(assets/p.name,o)
bp=app/"app/build.gradle.kts"; b=bp.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*\d+","versionCode = 92",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.61.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.61: version metadata not found")
bp.write_text(b,encoding="utf-8")
print(f"ALFA 3.61 applied: added {brand} {model} as {identity}; official exploded PDF indexed; parts/schematic rows aligned; no unverified OEM part numbers invented; version 92.")
