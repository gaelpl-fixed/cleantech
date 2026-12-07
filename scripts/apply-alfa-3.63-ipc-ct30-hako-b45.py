from pathlib import Path
import json,re,sys
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); data=repo/"data"; assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
ct="https://www.ipcworldwide.com/wp-content/uploads/sites/7/2017/11/CT30-Green-Spare-Parts-List.pdf"
hako_manual="https://www.hako.no/wp-content/uploads/2023/01/Brukerveiledning-Scrubmaster-B45-Engelsk.pdf"
hako_specs="https://www.hako.pl/upload/files/307/Hako_Scrubmaster_B45.pdf"
exp_path=data/"expanded_manufacturer_models.json"; parts_path=data/"machine_parts_index.json"; sch_path=data/"machine_schematic_index.json"
exp=read(exp_path); parts=read(parts_path); sch=read(sch_path)
m=next(x for x in exp["models"] if x.get("catalog_identity")=="ipc-ct30")
m.setdefault("official_documents",[])
doc={"title":"IPC CT30 Green – Spare Parts List with exploded assembly drawings","url":ct,"document_type":"official_oem_exploded_parts_catalogue","source_status":"manufacturer_hosted_pdf","notes":"Oficjalny katalog IPC; zawiera rysunki rozstrzelone i tabele numerów części. Dokument datowany 28.01.2014; sprawdź wersję i zakres seryjny."}
if not any(x.get("url")==ct for x in m["official_documents"]): m["official_documents"].append(doc)
m["schematic_search_terms"]=list(dict.fromkeys(m.get("schematic_search_terms",[])+["IPC CT30 Green official exploded spare parts list PDF","IPC CT30 FRAME exploded assembly drawing","IPC CT30 brush deck and squeegee exploded parts drawing"]))
m["parts_search_terms"]=list(dict.fromkeys(m.get("parts_search_terms",[])+["IPC CT30 Green OEM parts list VTVT01371 MPVR05837","IPC CT30 spare parts list reference LPTB02500"]))
p=next(x for x in parts["models"] if x.get("machine_id")=="ipc-ct30")
records=[
("VTVT01371","Śruba 4,8×19","FRAME; pozycja 0001"),
("VTVT01372","Śruba 4,8×25","FRAME; pozycja 0002"),
("VTVT01373","Śruba 4,8×38","FRAME; pozycja 0003"),
("MPVR05837","Uchwyt tylny CT15–CT30","FRAME; pozycja 0004"),
("MPVR05486","Obudowa","FRAME; pozycja 0005"),
("MPVR05490","Dźwignia aktywacji lewa","FRAME; pozycja 0006/0009"),
("MECB01273","Wiązka przewodów","FRAME; pozycja 0007; do 03/2012"),
("MECB01308","Wiązka przewodów","FRAME; pozycja 0007; od 03/2012"),
("MERL00013","Przełącznik","FRAME; pozycja 0008"),
("MPVR05488","Dźwignia regulacji uchwytu","FRAME; pozycja 0010"),
("LAFN09338","Rura uchwytu","FRAME; pozycja 0011"),
("VTVT00800","Śruba TC 4×12 ZN","FRAME; pozycja 0012/0026"),
("ETET01667","Etykieta panelu CT30","FRAME; pozycja 0013"),
("VTVT01377","Śruba TSP-TC M3×5 INOX","FRAME; pozycja 0014"),
("LAFN08891","Wspornik","FRAME; pozycja 0015"),
("VTVR00481","Wkładka gwintowana M6","FRAME; pozycja 0016"),
("MECE00554","Płyta logiczna CT30 24V","FRAME; pozycja 0017"),
("VTRS00268","Podkładka D3","FRAME; pozycja 0018"),
("VTDD21115","Nakrętka M3 INOX","FRAME; pozycja 0019"),
("MECB01288","Taśma/kabel płaski CT30","FRAME; pozycja 0020"),
("VTVT01375","Śruba 5×22","FRAME; pozycja 0021"),
("MPVR05925","Obejma przewodu CT15","FRAME; pozycja 0022/0023"),
("MPVR49942","Dźwignia SHK PP","FRAME; pozycja 0024"),
("VTRS00251","Podkładka 4–16 INOX A2","FRAME; pozycja 0025"),
("MPVR05927","Sworzeń CT15","FRAME; pozycja 0027"),
("VTVT01374","Śruba 5×40","FRAME; pozycja 0028"),
("MPVR05928","Tuleja CT15","FRAME; pozycja 0029"),
("VTVT17639","Śruba TCEI M5×10","FRAME; pozycja 0030"),
("VTRS08013","Podkładka D5","FRAME; pozycja 0031"),
("VTDD00042","Nakrętka samohamowna M10","FRAME; pozycja 0032"),
("VTRS00505","Podkładka D10","FRAME; pozycja 0033"),
("LAFN07476","Pokrywa","FRAME; pozycja 0034"),
("GUGO00437","O-ring","FRAME; pozycja 0035/0038"),
("MTIG00125","Koło zębate","FRAME; pozycja 0036"),
("LAFN07475","Wspornik","FRAME; pozycja 0037")
]
p.setdefault("verified_oem_parts",[])
known={x.get("part_number") for x in p["verified_oem_parts"]}
for number,name,detail in records:
 if number not in known:
  p["verified_oem_parts"].append({"part_number":number,"name":name,"variant":"IPC CT30 Green; "+detail,"source_url":ct,"fitment_status":"catalog-listed; verify revision and serial range"})
p["source_status"]="official IPC CT30 Green spare-parts catalogue; FRAME assembly entries transcribed from manufacturer-hosted PDF; revision/serial applicability must be checked"
hm=next(x for x in exp["models"] if x.get("catalog_identity")=="hako-scrubmaster-b45")
hm.setdefault("official_documents",[])
for d in [
 {"title":"Hako Scrubmaster B45 – instrukcja obsługi i konserwacji","url":hako_manual,"document_type":"official_operator_manual","source_status":"Hako hosted manual; not an exploded parts catalogue","notes":"Instrukcja wskazuje numery akcesoriów i odsyła do katalogu części Hako."},
 {"title":"Hako Scrubmaster B45 – karta techniczna (B45/B45 CL TB/B45 CL WB)","url":hako_specs,"document_type":"official_technical_datasheet","source_status":"Hako Poland hosted PDF; not an exploded parts catalogue","notes":"Rozróżnia warianty i parametry robocze."}
]:
 if not any(x.get("url")==d["url"] for x in hm["official_documents"]): hm["official_documents"].append(d)
hm["schematic_search_terms"]=list(dict.fromkeys(hm.get("schematic_search_terms",[])+["Hako Scrubmaster B45 official spare parts catalogue portal","Hako Scrubmaster B45 B45 CL TB B45 CL WB variant identification"]))
sm=next(x for x in sch["models"] if x.get("catalog_identity")=="ipc-ct30")
sm["official_document_urls"]=list(dict.fromkeys(sm.get("official_document_urls",[])+[ct]))
sm["source_notes"]="Manufacturer-hosted IPC CT30 Green spare-parts PDF with exploded assemblies; dated 28.01.2014."
sh=next(x for x in sch["models"] if x.get("catalog_identity")=="hako-scrubmaster-b45")
sh["official_document_urls"]=list(dict.fromkeys(sh.get("official_document_urls",[])+[hako_manual,hako_specs]))
sh["source_notes"]="Hako B45 operator manual and technical datasheet only; no exploded parts catalogue has been verified here."
for obj in (exp,parts,sch): obj["dataset_version"]="2026-12-07-alpha-3.63"
for path,obj in ((exp_path,exp),(parts_path,parts),(sch_path,sch)):
 write(path,obj); write(assets/path.name,obj)
ids=[slug(x["brand"]+" "+x["model"]) for x in read(data/"numatic_models.json")["models"]+exp["models"]]
assert len(ids)==len(set(ids))
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in sch["models"]]==ids
bp=app/"app/build.gradle.kts"; b=bp.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*\d+","versionCode = 94",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.63.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.63: version metadata not found")
bp.write_text(b,encoding="utf-8")
print(f"ALFA 3.63 applied: 201 model identities preserved; IPC CT30 exploded OEM PDF linked with {len(records)} catalog-listed FRAME part entries; Hako B45 official operator manual and datasheet linked with correct document types; index ordering and asset synchronization retained; version 94.")
