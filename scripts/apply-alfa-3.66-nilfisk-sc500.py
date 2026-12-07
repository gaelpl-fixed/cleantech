from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); data=repo/"data"; assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
identity="nilfisk-sc500"
parts_url="https://nilfisk-shop.nl/wp/wp-content/uploads/2021/11/Onderdelenlijst-SC500.pdf"
service_url="https://letdom.pl/media/97/95/bf/1738152852/SM_SC500_9099984000%28G%292021.06_opt.pdf"
ifu_url="https://www.nilfisk.com/media/gfdjquw1/sc500the-instruction-for-use.pdf"
exp_path=data/"expanded_manufacturer_models.json"; parts_path=data/"machine_parts_index.json"; sch_path=data/"machine_schematic_index.json"
exp=read(exp_path); parts=read(parts_path); sch=read(sch_path)
m=next(x for x in exp["models"] if x.get("catalog_identity")==identity)
m.setdefault("official_documents",[])
docs=[
 {"title":"Nilfisk SC500 Parts List – SC500I 53D B FULL PKG NIL; dated sections 2017–2023","url":parts_url,"document_type":"oem_parts_catalogue_third_party_hosted","source_status":"Nilfisk parts-list document hosted by Nilfisk reseller site; cover date 2023-02-06; includes exploded assemblies, wiring diagram and parts tables","notes":"Zakres potwierdzony dla konfiguracji SC500I 53D B FULL PKG NIL. Warianty 908735/908740, DISC/REV, wyposażenie EcoFlex i zakresy numerów seryjnych mogą różnić się częściami. Nie stosować automatycznie do SC5000 ani do każdej konfiguracji SC500."},
 {"title":"Nilfisk SC500 Service Manual 9099984000, revision G (06/2021)","url":service_url,"document_type":"service_manual_third_party_hosted","source_status":"Nilfisk service manual copy hosted by a third party; document identifies SC500 model/product-number variants and contains wiring diagrams and service procedures","notes":"Dokument obejmuje kilka numerów produktu SC500. Potwierdź numer produktu i wariant DISC/REV przed użyciem schematu."},
 {"title":"Nilfisk SC500 Instructions for Use 9099974000","url":ifu_url,"document_type":"official_operator_manual","source_status":"Nilfisk-hosted manufacturer manual","notes":"Instrukcja obsługi producenta; nie jest katalogiem części rozstrzelonych."}
]
for d in docs:
 if not any(x.get("url")==d["url"] for x in m["official_documents"]): m["official_documents"].append(d)
m["schematic_search_terms"]=list(dict.fromkeys(m.get("schematic_search_terms",[])+["Nilfisk SC500I 53D B FULL PKG NIL parts list exploded assemblies 2023-02-06","Nilfisk SC500 service manual 9099984000 revision G wiring diagrams DISC REV","Nilfisk SC500 9087350020 9087351020 9087400020 9087401020 wiring diagram"]))
m["parts_search_terms"]=list(dict.fromkeys(m.get("parts_search_terms",[])+["Nilfisk SC500I 53D B FULL PKG NIL parts list 2023 9100000804 9100000813","Nilfisk SC500 squeegee 730mm 9100001366 9100001367 9100000810 9100000490","Nilfisk SC500 disc deck 9100000873 gearmotor 9100000874 vacuum motor 9100000904"]))
m["data_status"]="Model identity confirmed; OEM parts-list data below is scoped to SC500I 53D B FULL PKG NIL configuration. Check product number, serial range and DISC/REV/EcoFlex options before ordering."
p=next(x for x in parts["models"] if x.get("machine_id")==identity)
records=[
("9100000735","Zestaw naklejek SC500","GENERAL; SC500I 53D B FULL PKG NIL"),
("9100000803","Zawór wody – zestaw","SOLUTION TANK; SC500I 53D B FULL PKG NIL"),
("9100000804","Zbiornik roztworu 40 l, szary","SOLUTION TANK; SC500I 53D B FULL PKG NIL"),
("9100000805","Siłownik liniowy 24 V, skok 120 mm","SOLUTION TANK; DISC version"),
("9100000806","Siłownik liniowy 24 V, skok 98 mm","SOLUTION TANK; REV version"),
("9100000899","Filtr wlotu wody","SOLUTION TANK; SC500I 53D B FULL PKG NIL"),
("9100000813","Zbiornik wody brudnej 40 l","RECOVERY TANK; SC500I 53D B FULL PKG NIL"),
("9100000814","Pokrywa zbiornika brudnej wody","RECOVERY TANK; SC500I 53D B FULL PKG NIL"),
("9100000816","Wąż ssący 1000 mm, kolanko 90°","RECOVERY TANK; SC500I 53D B FULL PKG NIL"),
("9100000904","Kompletny silnik ssący 24 V 280 W","RECOVERY TANK; configuration-specific"),
("9100000491","Zestaw silnika ssącego 24 V 450 W, high power","RECOVERY TANK; optional alternative, not interchangeable without verification"),
("9100000817","Pływak","RECOVERY TANK; SC500I 53D B FULL PKG NIL"),
("9100000819","Uszczelka gumowa zbiornika 1670 mm","RECOVERY TANK; SC500I 53D B FULL PKG NIL"),
("9100000823","Silnik ssący 24 V 280 W","RECOVERY TANK; SC500I 53D B FULL PKG NIL"),
("9100000827","Napęd 200 W 24 V","MOTOR DRIVE; configuration-specific"),
("9100002349","Silnik elektryczny 200 W 24 V – zestaw","MOTOR DRIVE; SC500I 53D B FULL PKG NIL"),
("9100000920","Zestaw szczotek węglowych z uchwytem","MOTOR DRIVE; SC500I 53D B FULL PKG NIL"),
("9100003038","Koło D200×50, szaro-czarne – zestaw 2 szt.","MOTOR DRIVE; SC500I 53D B FULL PKG NIL"),
("9100000835","Kierownica / uchwyt prowadzenia","PADDLE AND DASHBOARD; SC500I 53D B FULL PKG NIL"),
("9100000836","Wałek połączenia dźwigni","PADDLE AND DASHBOARD; SC500I 53D B FULL PKG NIL"),
("9100000837","Potencjometr 5 kΩ","PADDLE AND DASHBOARD; SC500I 53D B FULL PKG NIL"),
("9100002167","Zespół dźwigni jazdy lewa/prawa – zestaw","PADDLE AND DASHBOARD; SC500I 53D B FULL PKG NIL"),
("9100003101","Sterownik wyświetlacza","PADDLE AND DASHBOARD; check revision/TSB"),
("9100000845","Wiązka panelu sterowania","PADDLE AND DASHBOARD; SC500I 53D B FULL PKG NIL"),
("9100002915","Zespół interfejsu użytkownika – DISC","PADDLE AND DASHBOARD; only SC500 53 B DISC"),
("9100002916","Zespół interfejsu użytkownika – REV","PADDLE AND DASHBOARD; only SC500 53 B REV"),
("9100001366","Belka ssąca 730 mm – guma non-marking","SQUEEGEE; SC500; alternative to PU"),
("9100001367","Belka ssąca 730 mm – PU","SQUEEGEE; alternative to non-marking rubber"),
("9100000747","Belka ssąca 730 mm – wstępnie zmontowana","SQUEEGEE; SC500I 53D B FULL PKG NIL"),
("9100000810","Gumy ssawy 740 mm – guma","SQUEEGEE; optional material alternative"),
("9100000490","Gumy ssawy 740 mm – PU","SQUEEGEE; optional material alternative"),
("9100000060","Gumy ssawy 740 mm – czerwony kauczuk","SQUEEGEE; optional material alternative"),
("9100000559","Koło D51 szare","SQUEEGEE; SC500I 53D B FULL PKG NIL"),
("9100000797","Zestaw przewodów głowicy szczotki","DISC DECK; SC500I 53D B FULL PKG NIL"),
("9100000870","Zawór wody 24 V","DISC DECK; SC500I 53D B FULL PKG NIL"),
("9100000871","Piasta szczotki","DISC DECK; verify TSB-FC-2019-037"),
("9100000872","Płyta mocowania głowicy szczotki","DISC DECK; SC500I 53D B FULL PKG NIL"),
("9100000873","Głowica szczotki tarczowej","DISC DECK; SC500I 53D B FULL PKG NIL"),
("9100000874","Motoreduktor 450 W 24 V","DISC DECK; SC500I 53D B FULL PKG NIL"),
("9100000875","Klin 5×5×30 – zestaw 2 szt.","DISC DECK; SC500I 53D B FULL PKG NIL"),
("9100000868","Wibroizolator M8 60SH – zestaw 2 szt.","DISC DECK; SC500I 53D B FULL PKG NIL")
]
p.setdefault("verified_oem_parts",[])
known={x.get("part_number") for x in p["verified_oem_parts"]}
added=0
for no,name,variant in records:
 if no not in known:
  p["verified_oem_parts"].append({"part_number":no,"name":name,"variant":variant,"source_url":parts_url,"fitment_status":"listed in Nilfisk SC500 parts list; confirm exact product number, serial range and options before ordering"})
  known.add(no); added+=1
p["source_status"]="Nilfisk SC500 parts-list document hosted by reseller; verified catalogue entries scoped to SC500I 53D B FULL PKG NIL and explicitly stated DISC/REV/option alternatives. Confirm product number and serial range before ordering."
s=next(x for x in sch["models"] if x.get("catalog_identity")==identity)
s["official_document_urls"]=list(dict.fromkeys(s.get("official_document_urls",[])+[parts_url,service_url,ifu_url]))
s["source_notes"]="Exploded parts drawings and tables include solution/recovery tanks, drive, dashboard, rear wheels, squeegee, disc deck, battery charger, electrical components, EcoFlex and wiring diagram. Parts-list source is third-party hosted and scoped to SC500I 53D B FULL PKG NIL; service manual 9099984000 rev G includes multiple SC500 product numbers and wiring diagrams; Nilfisk-hosted IFU is operator documentation only. Verify product number/serial and DISC/REV/options."
for obj in (exp,parts,sch): obj["dataset_version"]="2026-12-07-alpha-3.66"
for path,obj in ((exp_path,exp),(parts_path,parts),(sch_path,sch)):
 write(path,obj); write(assets/path.name,obj)
ids=[re.sub(r"[^a-z0-9]+","-",x["brand"].lower()+" "+x["model"].lower()).strip("-") for x in read(data/"numatic_models.json")["models"]+exp["models"]]
assert len(ids)==len(set(ids))==201
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in sch["models"]]==ids
bp=app/"app/build.gradle.kts"; b=bp.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*\d+","versionCode = 97",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.66.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.66: version metadata not found")
bp.write_text(b,encoding="utf-8")
print(f"ALFA 3.66 applied: Nilfisk SC500; {len(records)} catalogue rows checked, {added} unique OEM part numbers added; scoped to source configuration; 201 model ordering and assets synchronized; version 97.")
