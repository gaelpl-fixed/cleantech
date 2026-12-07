from pathlib import Path
import json,re,sys
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); data=repo/"data"; assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
identity="taski-swingo-755"
pdf="https://taskicentrum.cz/uploads/s/l/f/t/lftexk67kdkl/file/tdJY859T.pdf"
parts_source="https://manuals.plus/m/ee60262dfdfc6f8f9efee8e6a2fa0968dd6b23c3ef24aabe4f77b338a4a36b35"
exp_path=data/"expanded_manufacturer_models.json"; parts_path=data/"machine_parts_index.json"; sch_path=data/"machine_schematic_index.json"
exp=read(exp_path); parts=read(parts_path); sch=read(sch_path)
m=next((x for x in exp["models"] if x.get("catalog_identity")==identity),None)
if m is None: raise SystemExit("ALFA 3.62: TASKI swingo 755 model missing")
doc={"title":"TASKI swingo 755 B – katalog części i rysunki rozstrzelone (wyd. V3.07/2023)","assembly":"38 stron; serie 755 B, 855 B i 855 R_3. Kopia dokumentu producenta w zewnętrznym archiwum, nie hostowana przez TASKI. Części z opisanym zastosowaniem swingo 755 oznaczone osobno; przed zamówieniem potwierdź wariant i numer seryjny.","url":pdf,"document_type":"third_party_exploded_parts_pdf","source_status":"third_party_hosted_copy; model applicability stated in source"}
m.setdefault("official_documents",[])
if not any(x.get("url")==pdf for x in m["official_documents"]): m["official_documents"].append(doc)
m["schematic_search_terms"]=list(dict.fromkeys(m.get("schematic_search_terms",[])+["TASKI swingo 755 B exploded parts drawing V3.07/2023","TASKI swingo 755 B squeegee assembly exploded diagram","TASKI swingo 755 B tank brush drive exploded drawing"]))
m["parts_search_terms"]=list(dict.fromkeys(m.get("parts_search_terms",[])+["TASKI swingo 755 B part number 4122899 brush housing","TASKI swingo 755 B part number 4128714 tank set","TASKI swingo 755B part number 4128315 decorative label"]))
row=next((x for x in parts["models"] if x.get("machine_id")==identity),None)
if row is None: raise SystemExit("ALFA 3.62: TASKI parts row missing")
additions=[
 {"part_number":"4122899","name":"Obudowa szczotki","variant":"TASKI swingo 755; Brush drive","source_url":parts_source,"fitment_status":"catalog-listed; verify serial/variant"},
 {"part_number":"4128714","name":"Kompletny zbiornik","variant":"TASKI swingo 755; Tank, Brush Drive","source_url":parts_source,"fitment_status":"catalog-listed; verify serial/variant"},
 {"part_number":"4128315","name":"Etykieta dekoracyjna swingo 755B","variant":"TASKI swingo 755B; Tank, Brush Drive","source_url":parts_source,"fitment_status":"catalog-listed; 755B-specific"}
]
row.setdefault("verified_oem_parts",[])
known={x.get("part_number") for x in row["verified_oem_parts"]}
row["verified_oem_parts"].extend(x for x in additions if x["part_number"] not in known)
row["source_status"]="third_party_hosted_copy_of_TASKI_parts_catalog; three part numbers explicitly listed for swingo 755; confirm serial and power variant"
srow=next((x for x in sch["models"] if x.get("catalog_identity")==identity),None)
if srow is None: raise SystemExit("ALFA 3.62: TASKI schematic row missing")
srow["official_document_urls"]=list(dict.fromkeys(srow.get("official_document_urls",[])+[pdf]))
srow["source_notes"]="The indexed PDF is a third-party hosted copy of a TASKI parts manual; do not label it as manufacturer-hosted."
all_ids=[slug(x["brand"]+" "+x["model"]) for x in read(data/"numatic_models.json")["models"]+exp["models"]]
if len(all_ids)!=len(set(all_ids)): raise SystemExit("ALFA 3.62: duplicate model identities")
parts["models"].sort(key=lambda x: all_ids.index(x["machine_id"]) if x["machine_id"] in all_ids else 999999)
sch["models"].sort(key=lambda x: all_ids.index(x["catalog_identity"]) if x["catalog_identity"] in all_ids else 999999)
if [x["machine_id"] for x in parts["models"]]!=all_ids: raise SystemExit("ALFA 3.62: parts index order mismatch")
if [x["catalog_identity"] for x in sch["models"]]!=all_ids: raise SystemExit("ALFA 3.62: schematic index order mismatch")
for obj in (exp,parts,sch): obj["dataset_version"]="2026-12-07-alpha-3.62"
for p,o in ((exp_path,exp),(parts_path,parts),(sch_path,sch)): write(p,o); write(assets/p.name,o)
bp=app/"app/build.gradle.kts"; b=bp.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\\s*=\\s*\\d+","versionCode = 93",b,count=1)
b,n2=re.subn(r'versionName\\s*=\\s*"[^"]+"','versionName = "3.62.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.62: version metadata not found")
bp.write_text(b,encoding="utf-8")
print("ALFA 3.62 applied: TASKI swingo 755 exploded parts manual indexed with third-party provenance; 3 catalog-listed part numbers added; indices and assets synchronized; version 93.")
