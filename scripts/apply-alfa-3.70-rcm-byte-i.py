from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); data=repo/"data"; assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
exp_path=data/"expanded_manufacturer_models.json"; parts_path=data/"machine_parts_index.json"; sch_path=data/"machine_schematic_index.json"
exp=read(exp_path); parts=read(parts_path); sch=read(sch_path)
identity="rcm-byte-i"
url="https://www.vandamme.eu/fr-fr/download/download/933"
m=next(x for x in exp["models"] if x.get("catalog_identity")==identity)
m["aliases"]=list(dict.fromkeys(m.get("aliases",[])+[
"BYTE I 461 C","BYTE I 461 S","BYTE I 461 T","RCM BYTE I 461C","RCM BYTE I 461S","RCM BYTE I 461T",
"33.BY.101","33.BY.102","33.BY.103","BYTE I 461","BYTE I 461T"]))
m["visual_search_terms"]=list(dict.fromkeys(m.get("visual_search_terms",[])+[
"RCM BYTE I 461 C walk behind scrubber 230V",
"RCM BYTE I 461 S battery scrubber",
"RCM BYTE I 461 T traction scrubber 24V"]))
for view,q in [
("front","RCM BYTE I red walk behind scrubber front three quarter view"),
("side","RCM BYTE I 461 full side view red scrubber"),
("rear","RCM BYTE I rear squeegee recovery tank view"),
("controls","RCM BYTE I control handle switches and dashboard"),
("nameplate","RCM BYTE I machine type label model serial number electrical rating"),
("brush-base","RCM BYTE I brush support base motor exploded view"),
("tank","RCM BYTE I solution and recovery tank assembly exploded"),
("chassis-filter","RCM BYTE I 461C chassis wheels water filter assembly"),
("electrical-24v","RCM BYTE I 461 461T 24V battery electrical components"),
("electrical-230v","RCM BYTE I 461C 230V AC electrical system"),
("squeegee","RCM BYTE I V squeegee assembly rubber blades wheels")]:
 if not any(x.get("view")==view and x.get("query")==q for x in m.get("reference_image_queries",[])):
  m.setdefault("reference_image_queries",[]).append({"view":view,"query":q})
m["technical_document_search"]="RCM BYTE I spare parts catalogue 10/2019 REV.04 33.BY.101 33.BY.102 33.BY.103 exploded tables 1-9"
m["schematic_search_terms"]=list(dict.fromkeys(m.get("schematic_search_terms",[])+[
"RCM BYTE I 10/2019 REV.04 exploded parts catalogue table 1 tanks",
"RCM BYTE I table 2 brush support motor gearmotor Ø450 pad holder",
"RCM BYTE I table 3 chassis wheels filter 461 461C",
"RCM BYTE I table 4 chassis wheels filter 461T",
"RCM BYTE I table 5 electrical 230V AC BYTE I 461 C",
"RCM BYTE I table 6 electrical 24V BYTE I 461 461T with and without traction",
"RCM BYTE I table 7 optional battery charger 461 461T",
"RCM BYTE I table 8 V squeegee exploded view",
"RCM BYTE I serial number change parts 214992 216459 224852"]))
m["parts_search_terms"]=list(dict.fromkeys(m.get("parts_search_terms",[])+[
"RCM BYTE I OEM spare parts catalogue 10/2019 REV.04",
"RCM BYTE I 24V gearmotor A13.2707 A13.3591 serial number",
"RCM BYTE I 230V 550W suction motor A13.1537 and motor A13.3376",
"RCM BYTE I battery 12V 85Ah A13.10214? electric system A13.3490",
"RCM BYTE I V squeegee kit A27.3099 rear rubber A12.2705"]))
m.setdefault("official_documents",[])
doc={"title":"RCM BYTE I Spare Parts Catalogue, 10/2019 REV.04, models 33.BY.101 / 33.BY.102 / 33.BY.103",
"url":url,"document_type":"oem_exploded_parts_catalogue_third_party_mirror",
"source_status":"RCM S.p.A.-authored multilingual spare-parts catalogue (RCM manufacturer imprint, address and contact on cover), mirrored by Van Damme. Includes exploded drawings and tables 1–9 for tanks, brush support, chassis/wheels/filter, 230V AC electrical system (461 C), 24V electrical system (461/461T), optional battery charger, squeegee and labels.",
"notes":"Third-party mirror, not hosted on RCM domain. Catalogue cover: 10/2019 REV.04. It requires serial number, machine type, table number and part reference for ordering. Parts are variant- and serial-dependent: 461 C uses 230V AC table 5; 461/461T use 24V table 6; table 3 applies 461/461C, table 4 applies 461T. Specific code changes occur at serial numbers 214992/214993, 216459/216460 and 224852/224853. Confirm the machine type plate and serial number before ordering. PDF is indexed by URL and is not embedded in APK."}
if not any(x.get("url")==url for x in m["official_documents"]): m["official_documents"].append(doc)
p=next(x for x in parts["models"] if x.get("machine_id")==identity)
records=[
("1.1.02008","Wpust A 5×5×25","Tav. 2 – podstawa szczotki","SN od 224853"),
("A11.0788","Wpust 5×5×30","Tav. 2 – podstawa szczotki","SN do 224852; alternatywa dla 1.1.02008"),
("1.3.11577","Zestaw szczotek węglowych (4 szt.)","Tav. 2 – silnik szczotki","SN do 216459; CT621"),
("A13.3606","Zestaw szczotek węglowych (4 szt.)","Tav. 2 – silnik szczotki","SN od 216460; CT621"),
("1.5.07920","Izolator M6","Tav. 2 – podstawa szczotki","ogólny"),
("A11.0392","Śruba M8×25","Tav. 2 – podstawa szczotki","SN od 224853"),
("A11.0434","Śruba stożkowa M8×25","Tav. 2 – podstawa szczotki","SN do 224852"),
("A13.2707","Motoreduktor 24 V","Tav. 2 – napęd szczotki","461/461T; SN do 216459; CT621"),
("A13.3591","Motoreduktor 24 V","Tav. 2 – napęd szczotki","461/461T; SN od 216460; CT621"),
("A13.3370","Elektrozawór 220 V","Tav. 2 – układ wodny","461 C; opcjonalny"),
("A13.3376","Motoreduktor 230 V","Tav. 2 – napęd szczotki","461 C"),
("A15.3351N","Osłona / obudowa zespołu szczotki","Tav. 2 – podstawa szczotki","ogólny"),
("A15.3428","Uchwyt pada Ø450","Tav. 2 – podstawa szczotki","wariant uchwytu pada"),
("A15.2307","Pierścień blokujący uchwyt pada","Tav. 2 – podstawa szczotki","ogólny"),
("A12.3450","Koło poliuretanowe 200×50","Tav. 3 – podwozie 461/461C","ogólny"),
("A15.2206","Filtr wody","Tav. 3 – filtr","opcja"),
("A15.2208","Korpus filtra wody","Tav. 3 – filtr","opcja"),
("A15.2209","Wkład filtra wody","Tav. 3 – filtr","opcja"),
("A15.2210","Korek gwintowany filtra","Tav. 3 – filtr","opcja"),
("A12.0713","Uszczelka 1/2 cala","Tav. 3 – filtr i układ wodny","ogólny"),
("A12.1501","O-ring 14×3","Tav. 3 – filtr i układ wodny","ogólny"),
("A15.2207","Kolanko przyłączeniowe","Tav. 3 – filtr i układ wodny","opcja"),
("A13.0957","Przycisk włączania ssania","Tav. 5 – instalacja 230 V AC","461 C"),
("A13.1024","Czerwona lampka ostrzegawcza","Tav. 5 – instalacja 230 V AC","461 C"),
("A13.1106","Przewód zasilający 230 V","Tav. 5 – instalacja 230 V AC","461 C"),
("A13.1537","Silnik ssący 230 V 550 W","Tav. 5 – instalacja 230 V AC","461 C"),
("A13.1743","Przycisk szczotek","Tav. 5 – instalacja 230 V AC","461 C"),
("A13.2283","Płytka zabezpieczenia silnika","Tav. 5 – instalacja 230 V AC","461 C"),
("A13.3375","Kompletny zestaw instalacji elektrycznej","Tav. 5 – instalacja 230 V AC","461 C"),
("A13.3404","Wiązka przewodów z kablem 230 V","Tav. 5 – instalacja 230 V AC","461 C"),
("A13.3452","Wyłącznik dwubiegunowy","Tav. 5 – instalacja 230 V AC","461 C"),
("A13.0512","Silnik ssący 36 V","Tav. 6 – instalacja 24 V","461/461T; pozycja katalogowa"),
("1.3.10214","Akumulator 12 V 85 Ah","Tav. 6 – instalacja 24 V","2 sztuki"),
("A13.1061","Bezpiecznik 3 A","Tav. 6 – instalacja 24 V","461/461T"),
("A13.1077","Mikrowyłącznik","Tav. 6 – instalacja 24 V","461T; SN od 214993; CT611"),
("A13.1078","Mikrowyłącznik","Tav. 6 – instalacja 24 V","461T; SN do 214992; CT611"),
("A13.1217","Uchwyt bezpiecznika Maxival","Tav. 6 – instalacja 24 V","461"),
("A13.1433","Bezpiecznik 30 A","Tav. 6 – instalacja 24 V","461/461T"),
("A13.3542","Kontrolka akumulatora","Tav. 6 – instalacja 24 V","standard"),
("A13.1597","Licznik motogodzin","Tav. 6 – instalacja 24 V","opcja"),
("A13.3363","Zestaw instalacji elektrycznej bez napędu","Tav. 6 – instalacja 24 V","461"),
("A13.3380","Bezpiecznik resetowalny 35 A","Tav. 6 – instalacja 24 V","461/461T"),
("A13.3391","Zestaw instalacji elektrycznej z napędem","Tav. 6 – instalacja 24 V","461T"),
("A13.3405","Wiązka elektryczna bez napędu","Tav. 6 – instalacja 24 V","461"),
("A13.3406","Wiązka elektryczna z napędem","Tav. 6 – instalacja 24 V","461T"),
("A13.3454","Przełącznik kołyskowy szczotki","Tav. 6 – instalacja 24 V","461/461T"),
("A13.3456","Przełącznik kołyskowy ssania","Tav. 6 – instalacja 24 V","461/461T"),
("A13.3490","Przewód akumulatora z bezpiecznikiem 70 A","Tav. 6 – instalacja 24 V","461/461T"),
("A13.3491","Przewód akumulatora z wtykiem Anderson","Tav. 6 – instalacja 24 V","461/461T"),
("A13.3492","Przekaźnik 70 A","Tav. 6 – instalacja 24 V","2 sztuki"),
("A13.3493","Wspornik przekaźnika","Tav. 6 – instalacja 24 V","461"),
("A13.3494","Bezpiecznik płytkowy 70 A","Tav. 6 – instalacja 24 V","461/461T"),
("A27.3099","Zestaw ssawy typu V","Tav. 8 – ssawa","zespół kompletny"),
("A27.1879XZ","Listwa ssawy","Tav. 8 – ssawa","ogólny"),
("A12.1802","Tylna guma ssawy poliuretanowa","Tav. 8 – ssawa","opcja"),
("A12.2705","Tylna guma ssawy czerwona 35 Shore","Tav. 8 – ssawa","standard"),
("A27.2991XZ","Wspornik ssawy","Tav. 8 – ssawa","ogólny"),
("A27.1401XZ","Uchwyt gumy ssawy","Tav. 8 – ssawa","ogólny"),
("A12.1563","Kółko poliuretanowe D60","Tav. 8 – ssawa","ogólny"),
("A12.2205","Kółko D50","Tav. 8 – ssawa","ogólny"),
("A12.2135","Kółko D60","Tav. 8 – ssawa","ogólny"),
("A27.1399","Korpus ssawy","Tav. 8 – ssawa","ogólny")
]
p.setdefault("verified_oem_parts",[])
known={str(x.get("part_number")) for x in p["verified_oem_parts"]}
added=0
for no,name,table,variant in records:
 if no not in known:
  p["verified_oem_parts"].append({"part_number":no,"name":name,"variant":table+"; "+variant,"source_url":url,"fitment_status":"manufacturer-catalogue-listed; RCM BYTE I; verify exact variant and serial number"})
  known.add(no); added+=1
p["part_families"]=[
{"category":"silnik szczotki i przekładnia","part_number":"A13.2707","fitment_status":"manufacturer-catalogue-listed","verification_note":"Motoreduktor 24 V zmienia się na A13.3591 od numeru seryjnego 216460; 461 C ma osobny motoreduktor 230 V A13.3376."},
{"category":"filtr i układ wodny","part_number":"A15.2206","fitment_status":"manufacturer-catalogue-listed","verification_note":"Filtr, korpus i wkład w Tav. 3 są oznaczone jako opcjonalne; sprawdzić wyposażenie."},
{"category":"silnik ssący i zasilanie 230 V","part_number":"A13.1537","fitment_status":"manufacturer-catalogue-listed","verification_note":"Silnik ssący 230 V 550 W i przewody dotyczą BYTE I 461 C; nie stosować do wersji 24 V."},
{"category":"akumulator i instalacja 24 V","part_number":"1.3.10214","fitment_status":"manufacturer-catalogue-listed","verification_note":"Tav. 6 wymienia 2 akumulatory 12 V 85 Ah; osobne zestawy wiązek dla 461 bez napędu i 461T z napędem."},
{"category":"szczotki węglowe silnika","part_number":"1.3.11577","fitment_status":"manufacturer-catalogue-listed","verification_note":"Zestaw szczotek węglowych CT621 zmienia się na A13.3606 od numeru seryjnego 216460."},
{"category":"ssawa i listwy gumowe","part_number":"A27.3099","fitment_status":"manufacturer-catalogue-listed","verification_note":"Kompletny zestaw ssawy typu V; standardowa tylna guma A12.2705 35 Shore, PU A12.1802 jest opcjonalna."},
{"category":"uchwyt pada i osłona szczotki","part_number":"A15.3428","fitment_status":"manufacturer-catalogue-listed","verification_note":"Uchwyt pada Ø450 w Tav. 2; potwierdzić czy maszyna pracuje z uchwytem pada czy szczotką."}
]
p["source_status"]="RCM S.p.A.-authored BYTE I spare parts catalogue 10/2019 REV.04, third-party mirror. Verified OEM codes transcribed from tables 1, 2, 3, 5, 6 and 8. Separate 461 C 230V AC and 461/461T 24V systems; 461T drive wiring, optional filter/charger, serial-dependent replacements and squeegee materials are explicitly distinguished."
s=next(x for x in sch["models"] if x.get("catalog_identity")==identity)
s["official_document_urls"]=list(dict.fromkeys(s.get("official_document_urls",[])+[url]))
s["schematic_search_terms"]=m["schematic_search_terms"]
s["parts_search_terms"]=m["parts_search_terms"]
s["source_notes"]="RCM BYTE I Spare Parts Catalogue 10/2019 REV.04. Table 1 tanks; Table 2 brush support; Table 3 chassis/wheels/filter for 461/461C; Table 4 chassis/wheels/filter for 461T; Table 5 electrical 230V AC for 461C; Table 6 electrical 24V for 461/461T, with separate drive/no-drive wiring; Table 7 optional onboard charger; Table 8 V squeegee; Table 9 labels. Catalogue specifies type and serial number for ordering. Serial breaks include 214992/214993, 216459/216460 and 224852/224853."
for obj in (exp,parts,sch): obj["dataset_version"]="2026-12-07-alpha-3.70"
for path,obj in ((exp_path,exp),(parts_path,parts),(sch_path,sch)):
 write(path,obj); write(assets/path.name,obj)
ids=[re.sub(r"[^a-z0-9]+","-",x["brand"].lower()+" "+x["model"].lower()).strip("-") for x in read(data/"numatic_models.json")["models"]+exp["models"]]
assert len(ids)==len(set(ids))==202, f"model order/count changed: {len(ids)}"
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in sch["models"]]==ids
bp=app/"app/build.gradle.kts"; b=bp.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*\d+","versionCode = 101",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.70.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.70: version metadata not found")
bp.write_text(b,encoding="utf-8")
ET.parse(app/"app/src/main/AndroidManifest.xml")
print(f"ALFA 3.70 applied: existing RCM BYTE I expanded; {added} new OEM part records; 461C/461S/461T aliases, electrical variants, serial thresholds and tables 1-9 mapped; 202-model order, index mappings, synchronized assets and version 101 validated.")
