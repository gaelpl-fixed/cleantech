from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); data=repo/"data"; assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
exp_path=data/"expanded_manufacturer_models.json"; parts_path=data/"machine_parts_index.json"; sch_path=data/"machine_schematic_index.json"
exp=read(exp_path); parts=read(parts_path); sch=read(sch_path)
identity="hako-scrubmaster-b45"
product_url="https://hako.co.uk/products/b45-consumables/"
des_url="https://www.des-foerdertechnik.de/images/kataloge/DES_Foerdertechnik_Scheuersaug_Kehrmaschinen.pdf"
manual_url="https://www.hako.no/wp-content/uploads/2023/01/Brukerveiledning-Scrubmaster-B45-Engelsk.pdf"
m=next(x for x in exp["models"] if x.get("catalog_identity")==identity)
m.setdefault("official_documents",[])
docs=[
 {"title":"Hako B45 Consumables – katalog materiałów eksploatacyjnych i listew ssawy","url":product_url,"document_type":"manufacturer_group_parts_and_consumables_listing","source_status":"Hako Machines Limited UK product listing; item codes and B45 association shown on page; web catalogue, not an exploded parts manual","notes":"Strona B45 Consumables podaje numery katalogowe listew ssawy i wybranych materiałów eksploatacyjnych. Rozmiar listwy i pad/szczotki musi odpowiadać rzeczywistej szerokości ssawy i głowicy maszyny."},
 {"title":"DES Fördertechnik – Scrubber & Sweeper Parts, sekcja HAKO / Scrubmaster B45","url":des_url,"document_type":"third_party_replacement_parts_cross_reference","source_status":"Third-party replacement-parts catalogue; B45 section includes cross-reference numbers for filter, hoses, squeegee blades, brush/pad assembly and vacuum motor","notes":"Nie jest katalogiem OEM Hako ani rysunkiem rozstrzelonym producenta. Numery DES są referencjami zamienników; nie mieszaj ich z numerami OEM Hako."}
]
for d in docs:
 if not any(x.get("url")==d["url"] for x in m["official_documents"]): m["official_documents"].append(d)
m["schematic_search_terms"]=list(dict.fromkeys(m.get("schematic_search_terms",[])+[
 "Hako Scrubmaster B45 exploded spare parts catalogue OEM parts diagram serial number",
 "Hako Scrubmaster B45 brush head squeegee tank suction motor parts diagram",
 "Hako Scrubmaster B45 Hako UK B45 consumables squeegee blade part numbers"
]))
m["parts_search_terms"]=list(dict.fromkeys(m.get("parts_search_terms",[])+[
 "Hako Scrubmaster B45 Hako UK front squeegee 01077470 rear squeegee 01077480",
 "Hako Scrubmaster B45 760mm 860mm 950mm squeegee blades Hako part numbers",
 "Hako Scrubmaster B45 17 inch pads 80127310 80127311 99769105 99783805",
 "Hako Scrubmaster B45 third party replacement vacuum motor 101SG3523 hoses filters"
]))
p=next(x for x in parts["models"] if x.get("machine_id")==identity)
records=[
 ("01077470","Listwa ssawy przednia 950 mm","Hako UK B45 consumables; szerokość 950 mm"),
 ("01077480","Listwa ssawy tylna 950 mm","Hako UK B45 consumables; szerokość 950 mm"),
 ("01171460","Listwa ssawy tylna 860 mm","Hako UK B45 consumables; szerokość 860 mm"),
 ("01172700","Listwa ssawy tylna 760 mm","Hako UK B45 consumables; szerokość 760 mm"),
 ("01172710","Listwa ssawy przednia 760 mm","Hako UK B45 consumables; szerokość 760 mm"),
 ("01175740","Listwa ssawy przednia 860 mm","Hako UK B45 consumables; szerokość 860 mm"),
 ("80127310","Pad czyszczący Orange 17 cali – pojedynczy","Hako UK B45 consumables; pad 17 cali"),
 ("80127311","Pad czyszczący Blue 17 cali – pojedynczy","Hako UK B45 consumables; pad 17 cali"),
 ("80127312","Pad czyszczący Pink 17 cali – pojedynczy","Hako UK B45 consumables; pad 17 cali"),
 ("99764705","Pad Green – opakowanie 5 szt., 17 cali","Hako UK B45 consumables; pad 17 cali"),
 ("99769105","Pad Blue – opakowanie 5 szt., 17 cali","Hako UK B45 consumables; pad 17 cali"),
 ("99783705","Pad Brown – opakowanie 5 szt., 17 cali","Hako UK B45 consumables; pad 17 cali"),
 ("99783805","Pad Red – opakowanie 5 szt., 17 cali","Hako UK B45 consumables; pad 17 cali"),
 ("99784005","Pad Black – opakowanie 5 szt., 17 cali","Hako UK B45 consumables; pad 17 cali")
]
p.setdefault("verified_oem_parts",[])
known={x.get("part_number") for x in p["verified_oem_parts"]}
added=0
for no,name,detail in records:
 if no not in known:
  p["verified_oem_parts"].append({"part_number":no,"name":name,"variant":detail,"source_url":product_url,"fitment_status":"listed_on_Hako_UK_B45_consumables_page; confirm exact deck/squeegee size and machine configuration"})
  known.add(no); added+=1
p.setdefault("third_party_parts_references",[])
crossrefs=[
 ("100SG2097","Filtr liniowy roztworu – zamiennik","DES catalogue B45; filter complete, solution inline"),
 ("100SG2100","Wąż spustowy – zamiennik","DES catalogue B45; drain hose"),
 ("100SG2113","Wąż roztworu – zamiennik","DES catalogue B45; solution hose"),
 ("100SG2096","Wąż ssawy – zamiennik","DES catalogue B45; squeegee hose"),
 ("100SG2101","Wąż podciśnienia – zamiennik","DES catalogue B45; vacuum hose"),
 ("100SG2095","Guma ssawy przednia PU 812,8 mm – zamiennik","DES catalogue B45; front squeegee blade"),
 ("100SG2094","Guma ssawy tylna PU 812,8 mm – zamiennik","DES catalogue B45; rear squeegee blade"),
 ("100SG2142","Uchwyt pada / zespół pada 17 cali – zamiennik","DES catalogue B45; main scrubber brush pad assembly"),
 ("100SG2143","Szczotka główna PP 0,5 17 cali – zamiennik","DES catalogue B45; main scrubber brush"),
 ("101SG3523","Silnik ssący – zamiennik","DES catalogue B45; vacuum motor")
]
cross_known={x.get("part_number") for x in p["third_party_parts_references"]}
for no,name,detail in crossrefs:
 if no not in cross_known:
  p["third_party_parts_references"].append({"part_number":no,"name":name,"variant":detail,"source_url":des_url,"fitment_status":"third_party_cross_reference_only; verify dimensions, voltage, connector and serial range; not an OEM Hako number"})
p["source_status"]="Hako UK B45 consumables listing provides 14 model-associated item codes; DES catalogue separately indexed as third-party replacement cross-references, not OEM numbers."
s=next(x for x in sch["models"] if x.get("catalog_identity")==identity)
s["official_document_urls"]=list(dict.fromkeys(s.get("official_document_urls",[])+[product_url,des_url,manual_url]))
s["source_notes"]="Hako B45 operator manual and technical datasheet remain operating/technical documents, not exploded catalogues. Hako UK B45 consumables page lists model-associated blade/pad item codes; DES third-party catalogue lists replacement cross-references (not OEM). No manufacturer exploded parts catalogue has been verified or embedded."
for obj in (exp,parts,sch): obj["dataset_version"]="2026-12-07-alpha-3.71"
for path,obj in ((exp_path,exp),(parts_path,parts),(sch_path,sch)):
 write(path,obj); write(assets/path.name,obj)
ids=[re.sub(r"[^a-z0-9]+","-",x["brand"].lower()+" "+x["model"].lower()).strip("-") for x in read(data/"numatic_models.json")["models"]+exp["models"]]
assert len(ids)==len(set(ids))==202
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in sch["models"]]==ids
bp=app/"app/build.gradle.kts"; b=bp.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*\d+","versionCode = 102",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.71.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.71: version metadata not found")
bp.write_text(b,encoding="utf-8")
print(f"ALFA 3.71 applied: Hako Scrubmaster B45; {added} Hako UK-listed part/consumable codes; {len(crossrefs)} third-party replacement cross-references kept in a separate non-OEM field; 202 model identities and index order preserved; version 102.")
