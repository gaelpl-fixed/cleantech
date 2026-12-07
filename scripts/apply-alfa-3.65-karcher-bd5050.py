from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); data=repo/"data"; assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
parts_url="https://d2z4qs2e3spnc1.cloudfront.net/product_file/file/2954/karcher-bd-50-50-walk-behind-floor-scrubber-parts-manual.pdf"
official_url="https://s1.kaercher-media.com/media/file/232125/pro_manual_pdf_bd_43_25_c_classic_bp_bd_50_50_c_classic_202402.pdf"
exp_path=data/"expanded_manufacturer_models.json"; parts_path=data/"machine_parts_index.json"; sch_path=data/"machine_schematic_index.json"
exp=read(exp_path); parts=read(parts_path); sch=read(sch_path)
identity="k-rcher-bd-50-50-c"
m=next(x for x in exp["models"] if x.get("catalog_identity")==identity)
m.setdefault("official_documents",[])
docs=[
 {"title":"Kärcher Spare parts list BD 50/50 C Bp Classic (1.127-001.0), valid 07.06.2019","url":parts_url,"document_type":"oem_spare_parts_catalogue_third_party_hosted","source_status":"Kärcher-branded 80-page spare-parts list; OEM document hosted on external CDN; version/date 07.06.2019","notes":"Zawiera rysunki rozstrzelone i tabele numerów artykułów. Zakres przypisania ograniczony do BD 50/50 C Bp Classic, typ 1.127-001.0. Nie traktować jako potwierdzenie zgodności z BD 50/50 C Ep ani innymi numerami typu/seryjnymi."},
 {"title":"Kärcher BD 43/25 C Classic Bp / BD 50/50 C Classic Bp – oficjalna instrukcja i przegląd części","url":official_url,"document_type":"official_operator_manual","source_status":"Kärcher-hosted manufacturer PDF; includes BD 50/50 C Classic Bp spare-parts overview on page 27","notes":"Dokument producenta potwierdza nazwę wariantu i zawiera skrócony przegląd części; nie jest pełnym katalogiem rozstrzelonym."}
]
for d in docs:
 if not any(x.get("url")==d["url"] for x in m["official_documents"]): m["official_documents"].append(d)
m["schematic_search_terms"]=list(dict.fromkeys(m.get("schematic_search_terms",[])+["Kärcher BD 50/50 C Bp Classic type 1.127-001.0 spare parts list 5.974-025.0 exploded diagrams","Kärcher BD 50/50 C Bp Classic 2019 exploded parts list tank motor carriage control panel brush head squeegee","Kärcher BD 50/50 C Classic Bp official manual parts overview 2024"]))
m["parts_search_terms"]=list(dict.fromkeys(m.get("parts_search_terms",[])+["Kärcher BD 50/50 C Bp Classic 1.127-001.0 OEM part numbers 9.755-478.0 9.755-479.0","Kärcher BD 50/50 C Bp Classic vacuum motor 4.035-420.0 gear motor 9.755-519.0","Kärcher BD 50/50 C Bp Classic brush head D51 squeegee 4.777-401.0 4.777-411.0"]))
p=next(x for x in parts["models"] if x.get("machine_id")==identity)
records=[
("9.753-007.0","Zespół elektryczny Bp","ELECTRICS; 1.127-001.0"),
("4.035-420.0","Silnik ssący – część zamienna","VACUUM MOTOR; 1.127-001.0"),
("9.755-519.0","Motoreduktor 24 V Hengye","GEAR MOTOR; 1.127-001.0"),
("9.763-222.0","Dystans akumulatorów","ELECTRICS; 1.127-001.0"),
("9.763-051.0","Mikrowyłącznik Bp","ELECTRICS; 1.127-001.0"),
("9.755-493.0","Przełącznik kodujący 24 V","ELECTRICS; 1.127-001.0"),
("7.303-108.0","Śruba 5×20","FASTENER; 1.127-001.0"),
("6.594-709.0","Opaska kablowa","ELECTRICS; 1.127-001.0"),
("7.305-036.0","Śruba z łbem stożkowym M4×12","FASTENER; 1.127-001.0"),
("2.643-986.0","Zestaw zaworu kulowego węża spustowego","ACCESSORY; 1.127-001.0"),
("4.777-411.0","Belka ssąca zakrzywiona 850 mm","SQUEEGEE; 1.127-001.0"),
("4.777-401.0","Belka ssąca prosta 850 mm","SQUEEGEE; 1.127-001.0"),
("2.643-723.0","Zestaw rolki wózka","ACCESSORY; 1.127-001.0"),
("9.753-023.0","Kompletny uchwyt mopa","ACCESSORY; 1.127-001.0"),
("9.755-620.0","Zespół zbiornika głowicy szczotki BD50Bp","TANK; bez elektrozaworu; 1.127-001.0"),
("9.755-622.0","Zbiornik czystej wody BD50Bp","TANK; wariant z elektrozaworem; 1.127-001.0"),
("9.755-478.0","Zbiornik brudnej wody B50","TANK; 1.127-001.0"),
("9.755-479.0","Pokrywa zbiornika brudnej wody","TANK; 1.127-001.0"),
("6.391-913.0","Kolanko przyłączeniowe","TANK; 1.127-001.0"),
("9.763-068.0","Silikonowy wąż wskaźnika poziomu","TANK; 1.127-001.0"),
("6.035-072.0","Pływak wskaźnika poziomu D6","TANK; 1.127-001.0"),
("5.035-608.0","Osłona przewodu","TANK; 1.127-001.0"),
("9.763-012.0","Uszczelka filtra turbiny","TANK; 1.127-001.0"),
("5.035-380.0","Pokrywa wlewu czystej wody","TANK; 1.127-001.0"),
("9.763-007.0","Pokrywa zbiornika czystej wody","TANK; 1.127-001.0"),
("9.763-008.0","Uszczelka odpływu czystej wody","TANK; 1.127-001.0"),
("9.763-084.0","Zawór kulowy G 1/2 cala","VALVE; 1.127-001.0; wariant elektrozaworu"),
("6.472-004.0","Elektrozawór 24 V","VALVE; 1.127-001.0; wariant elektrozaworu"),
("5.037-510.0","Pokrywa zaworu elektromagnetycznego","VALVE; 1.127-001.0"),
("5.037-512.0","Uszczelka pokrywy elektrozaworu","VALVE; 1.127-001.0"),
("9.755-638.0","Wąż spustowy z pokrywą","TANK; 1.127-001.0"),
("5.035-358.0","Linka mocująca pokrywę zbiornika czystej wody","TANK; 1.127-001.0"),
("9.763-035.0","Uchwyt przewodu","TANK; 1.127-001.0"),
("9.763-036.0","Przegroda obiegu powietrza silnika","TANK; 1.127-001.0"),
("9.763-037.0","Wąż ssący DN32","TANK; 1.127-001.0"),
("9.755-482.0","Profil uszczelniający","TANK; 1.127-001.0"),
("6.388-713.0","Opaska zaciskowa węża","TANK; 1.127-001.0"),
("9.763-045.0","Uchwyt wtyku akumulatora Anderson","TANK; 1.127-001.0"),
("9.763-043.0","Uszczelka kanału belki ssącej","TANK; 1.127-001.0"),
("9.763-041.0","Dźwignia zwalniania belki ssącej","TANK; 1.127-001.0"),
("9.763-079.0","Podkładka zabezpieczająca","TANK; 1.127-001.0"),
("9.755-483.0","Taśma uszczelniająca z gumy komórkowej","TANK; 1.127-001.0"),
("9.763-060.0","Etykieta regulacji wody","TANK; 1.127-001.0"),
("9.763-040.0","Płytka mocująca silnik","TANK; 1.127-001.0"),
("6.373-876.0","Opaska węża 17,5","TANK; 1.127-001.0"),
("9.755-484.0","Płyta sterująca – część zamienna B50 2","ELECTRICS; 1.127-001.0"),
("9.753-083.0","Wiązka przewodów z elektrozaworem BD50/B","ELECTRICS; 1.127-001.0"),
("6.321-192.0","Uchwyt dłoni SB50-HDL","CONTROL; 1.127-001.0"),
("6.650-518.0","Przewód przełącznika programów","ELECTRICS; 1.127-001.0"),
("5.035-962.0","Tuleja","CONTROL; 1.127-001.0"),
("7.311-000.0","Nakrętka sześciokątna M3","FASTENER; 1.127-001.0"),
("6.490-011.0","Zestaw szczotek węglowych silnika ssącego","VACUUM MOTOR; 1.127-001.0"),
("9.755-590.0","Zestaw szczotek węglowych Hengye 24 V","GEAR MOTOR; 1.127-001.0"),
("7.343-083.0","Pierścień zabezpieczający 12×1","GEAR MOTOR/CARRIAGE; 1.127-001.0"),
("9.763-015.0","Uchwyt osi","CARRIAGE; 1.127-001.0"),
("6.303-315.0","Śruba 8×35","CARRIAGE; 1.127-001.0"),
("9.763-081.0","Koło D200","CARRIAGE; 1.127-001.0"),
("9.763-016.0","Uchwyt koła transportowego","CARRIAGE; 1.127-001.0"),
("9.763-053.0","Rolka z łożyskiem kulkowym","CARRIAGE; 1.127-001.0"),
("9.763-014.0","Oś","CARRIAGE; 1.127-001.0"),
("6.343-240.0","Podkładka zabezpieczająca","CARRIAGE; 1.127-001.0"),
("7.312-028.0","Podkładka 14","CARRIAGE; 1.127-001.0"),
("9.763-006.0","Oś rolki przechylnej","CARRIAGE; 1.127-001.0"),
("7.312-075.0","Podkładka 12 CuZn","CARRIAGE; 1.127-001.0"),
("9.755-490.0","Dolna część panelu sterowania – część zamienna","CONTROL PANEL; 1.127-001.0"),
("9.755-491.0","Górna część panelu sterowania – część zamienna","CONTROL PANEL; 1.127-001.0"),
("9.763-029.0","Wyłącznik bezpieczeństwa uchwytu","CONTROL PANEL; 1.127-001.0"),
("7.303-109.0","Śruba 5×25","CONTROL PANEL; 1.127-001.0"),
("5.321-738.0","Uchwyt sterowania","CONTROL PANEL; 1.127-001.0"),
("6.313-014.0","Element sprężynowy","CONTROL PANEL; 1.127-001.0"),
("9.753-006.0","Kompletny zespół docisku szczotki","BRUSH HEAD; 1.127-001.0"),
("5.035-498.0","Mocowanie rolki odbojowej","BRUSH HEAD; 1.127-001.0"),
("5.037-537.0","Uchwyt przekładni","BRUSH HEAD; 1.127-001.0"),
("9.753-021.0","Szczotka tarczowa czerwona D51","BRUSH HEAD; 1.127-001.0"),
("4.905-029.0","Szczotka tarczowa czarna D51","BRUSH HEAD; 1.127-001.0"),
("4.905-027.0","Szczotka tarczowa z włosiem naturalnym D51","BRUSH HEAD; 1.127-001.0"),
("4.905-028.0","Szczotka tarczowa biała D51","BRUSH HEAD; 1.127-001.0"),
("9.763-023.0","Wspornik mocujący odpływ","BRUSH HEAD; 1.127-001.0"),
("6.373-689.0","Obejma przewodu","BRUSH HEAD; 1.127-001.0"),
("9.763-026.0","Profil przeciwbryzgowy głowicy szczotki B50","BRUSH HEAD; 1.127-001.0"),
("5.035-499.0","Rolka odbojowa","BRUSH HEAD; 1.127-001.0"),
("5.039-179.0","Płytka gwintowana","BRUSH HEAD; 1.127-001.0"),
("6.388-559.0","Opaska zaciskowa węża","BRUSH HEAD; 1.127-001.0"),
("9.763-076.0","Sprężyna naciągowa","BRUSH HEAD; 1.127-001.0"),
("9.763-063.0","Rolka D56","BRUSH PRESSURE; 1.127-001.0"),
("9.763-022.0","Oś rolki dociskowej","BRUSH PRESSURE; 1.127-001.0"),
("7.343-015.0","Pierścień zabezpieczający 15×1","BRUSH PRESSURE; 1.127-001.0"),
("7.343-167.0","Pierścień zabezpieczający 35×1,5","BRUSH PRESSURE; 1.127-001.0"),
("7.401-128.0","Łożysko kulkowe 6202-2RS","BRUSH PRESSURE; 1.127-001.0"),
("5.033-002.0","Uchwyt szczotki SWS","DISC BRUSH; 1.127-001.0"),
("5.035-354.0","Uchwyt belki ssącej","SQUEEGEE LIFT; 1.127-001.0"),
("5.034-141.0","Płytka mocująca belkę ssącą","SQUEEGEE LIFT; 1.127-001.0"),
("5.035-292.0","Pokrętło regulacji uzębienia belki ssącej","SQUEEGEE LIFT; 1.127-001.0"),
("9.763-188.0","Pierścień łączący turbiny","TURBINE; 1.127-001.0"),
("9.763-018.0","Turbina obiegu powietrza","TURBINE; 1.127-001.0"),
("5.363-395.0","Uszczelka","TURBINE; 1.127-001.0"),
("6.273-290.0","Zestaw listew do podłóg fakturowanych","SQUEEGEE BLADES; 1.127-001.0"),
("6.273-229.0","Zestaw gum ssawy olejoodpornych anti-stripe","SQUEEGEE BLADES; 1.127-001.0"),
("6.273-213.0","Standardowy zestaw gum ssawy","SQUEEGEE BLADES; 1.127-001.0"),
("6.273-207.0","Zestaw gum ssawy olejoodpornych","SQUEEGEE BLADES; 1.127-001.0")
]
p.setdefault("verified_oem_parts",[])
known={x.get("part_number") for x in p["verified_oem_parts"]}
added=0
for no,name,detail in records:
 if no not in known:
  p["verified_oem_parts"].append({"part_number":no,"name":name,"variant":detail,"source_url":parts_url,"fitment_status":"catalog-listed for type 1.127-001.0; verify serial range and valve/equipment variant"})
  known.add(no); added+=1
p["source_status"]="Kärcher-branded 80-page OEM spare-parts list, valid 07.06.2019, hosted on external CDN; scoped to BD 50/50 C Bp Classic type 1.127-001.0; variant and serial-range verification required"
s=next(x for x in sch["models"] if x.get("catalog_identity")==identity)
s["official_document_urls"]=list(dict.fromkeys(s.get("official_document_urls",[])+[parts_url,official_url]))
s["source_notes"]="Exploded OEM diagrams and part tables for tank, electricics, vacuum motor, gear motor, carriage, control panel, brush head, suction-bar lift, turbine and squeegee assemblies. 80-page OEM-branded list valid 07.06.2019, externally hosted; applies specifically to BD 50/50 C Bp Classic type 1.127-001.0. Kärcher-hosted 2024 manual is an additional official reference and parts overview, not the full exploded catalogue. Confirm machine type/serial and solenoid-valve configuration before ordering."
for obj in (exp,parts,sch): obj["dataset_version"]="2026-12-07-alpha-3.65"
for path,obj in ((exp_path,exp),(parts_path,parts),(sch_path,sch)):
 write(path,obj); write(assets/path.name,obj)
ids=[re.sub(r"[^a-z0-9]+","-",x["brand"].lower()+" "+x["model"].lower()).strip("-") for x in read(data/"numatic_models.json")["models"]+exp["models"]]
assert len(ids)==len(set(ids))==201
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in sch["models"]]==ids
bp=app/"app/build.gradle.kts"; b=bp.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*\d+","versionCode = 96",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.65.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.65: version metadata not found")
bp.write_text(b,encoding="utf-8")
print(f"ALFA 3.65 applied: Kärcher BD 50/50 C Bp Classic type 1.127-001.0; {len(records)} catalogue rows checked, {added} new OEM part numbers added; model/index ordering and assets synchronized; version 96.")
