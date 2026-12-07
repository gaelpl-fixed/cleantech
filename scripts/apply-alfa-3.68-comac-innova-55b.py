from pathlib import Path
import json,re,sys
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); data=repo/"data"; assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
exp_path=data/"expanded_manufacturer_models.json"; parts_path=data/"machine_parts_index.json"; sch_path=data/"machine_schematic_index.json"
exp=read(exp_path); parts=read(parts_path); sch=read(sch_path)
identity="comac-innova-55"
pdf="https://www.cleanso.ru/upload/files/techdocs/scheme/CatRic_Innova55B_verAB.pdf"
m=next(x for x in exp["models"] if x.get("catalog_identity")==identity)
m["aliases"]=list(dict.fromkeys(m.get("aliases",[])+["Innova 55 B","Innova55B","COMAC Innova 55B","Innova 55 B 24V"]))
m["visual_search_terms"]=list(dict.fromkeys(m.get("visual_search_terms",[])+["COMAC Innova 55 B ride-on scrubber dryer","Comac Innova 55 B floor scrubber 24V","Comac Innova 55 B operator seat steering wheel"]))
for view,q in [
("front","Comac Innova 55 B ride-on scrubber front three quarter view"),
("side","Comac Innova 55 B floor scrubber full side view"),
("rear","Comac Innova 55 B recovery tank rear view"),
("controls","Comac Innova 55 B steering wheel dashboard controls"),
("nameplate","Comac Innova 55 B serial number rating plate"),
("brush-deck","Comac Innova 55 B 560 mm brush base underside"),
("squeegee","Comac Innova 55 B 705 mm rear squeegee assembly"),
("tanks","Comac Innova 55 B solution and recovery tank assembly"),
("water-unit","Comac Innova 55 B water filter valve plumbing assembly"),
("electrical","Comac Innova 55 B 24V electrical control board battery charger")]:
 if not any(x.get("view")==view and x.get("query")==q for x in m.get("reference_image_queries",[])):
  m.setdefault("reference_image_queries",[]).append({"view":view,"query":q})
m["technical_document_search"]="COMAC Innova 55 B spare parts catalogue Doc. 10035593 Ver. AB 09-2012 exploded diagrams"
m["data_status"]="Istniejący rekord Innova 55 uzupełniono o wariant Innova 55 B na podstawie katalogu części COMAC Doc. 10035593 Ver. AB (09-2012). Numery części i zespoły odnoszą się do wariantu B i tabel wskazanych w katalogu; przed zamówieniem sprawdzić numer seryjny, wyposażenie i wersję ssawy."
m["schematic_search_terms"]=list(dict.fromkeys(m.get("schematic_search_terms",[])+[
"COMAC Innova 55 B Doc 10035593 Ver AB exploded spare parts catalogue",
"COMAC Innova 55 B CR-01 brush base exploded drawing",
"COMAC Innova 55 B CR-03 705 mm squeegee exploded drawing",
"COMAC Innova 55 B CR-05 bodywork and steering exploded parts diagram",
"COMAC Innova 55 B tanks recovery solution water unit electrical exploded diagrams",
"COMAC Innova 55 B 24V wiring and control board technical drawing"]))
m["parts_search_terms"]=list(dict.fromkeys(m.get("parts_search_terms",[])+[
"COMAC Innova 55 B OEM spare parts catalogue 10035593 AB 2012",
"COMAC Innova 55 B brush motor 222452 24V 400W 140RPM",
"COMAC Innova 55 B squeegee 705 mm 222381 219451 219452 219453",
"COMAC Innova 55 B suction motor 222453 24V 310W H950",
"COMAC Innova 55 B solution tank 436101 recovery tank 436454 filter 212616"]))
m.setdefault("official_documents",[])
doc={"title":"COMAC Innova 55 B Spare Parts Catalogue, Doc. 10035593 Ver. AB (09-2012), 52 pages",
"url":pdf,"document_type":"oem_parts_catalogue_third_party_hosted",
"source_status":"COMAC-authored spare-parts catalogue (COMAC S.p.A. imprint/contact and manufacturer document number), mirrored by CleanSo; includes exploded drawings and parts tables for brush base, 705/800 mm squeegee options, chassis, steering/controls, wheels, tanks, water unit, electrical system and optional charger.",
"notes":"External mirror, not hosted on COMAC domain. Catalogue explicitly asks for model and machine serial number when ordering and notes that components/options may change. The records added here are scoped to Innova 55 B and the listed tables; 705 mm and optional 800 mm squeegee parts are separate variants."}
if not any(x.get("url")==pdf for x in m["official_documents"]): m["official_documents"].append(doc)
p=next(x for x in parts["models"] if x.get("machine_id")==identity)
records=[
("222452","Motoreduktor 24 V 400 W 140 rpm, H2O, złącze Molex","CR-01 – podstawa szczotki"),
("428364","Zespół motoreduktora 24 V 400 W 140 rpm, wał gwintowany","CR-01 – podstawa szczotki"),
("407887","Kompletny elektrozawór 24 V 1/2 cala ACL 3","CR-01 – podstawa szczotki"),
("407859","Korpus elektrozaworu 1/2 cala 24/36 V ACL","CR-01 – elektrozawór"),
("407866","Cewka elektrozaworu 24 V 1/2 cala","CR-01 – elektrozawór 407887"),
("408128","Sprężyna blokady szczotki","CR-01 – podstawa szczotki"),
("436118","Podstawa szczotki","CR-01 – podstawa szczotki"),
("436232","Szczotka PPL D560 H35 d128, włosie 0,3","CR-01 – szczotka"),
("436233","Szczotka PPL D560 H35 d128, włosie 0,6","CR-01 – szczotka"),
("436234","Szczotka PPL D560 H35 d128, włosie 0,9","CR-01 – szczotka"),
("436235","Szczotka Tynex D560 H35 d128, włosie 0,9","CR-01 – szczotka"),
("436236","Uchwyt pada D560 H6 d128","CR-01 – uchwyt pada"),
("219374","Przednia guma ssawy poliuretanowa H45 L690","CR-03 – ssawa 705 mm"),
("219451","Zestaw gum ssawy 33 Shore","CR-03 – ssawa 705 mm; wariant materiału"),
("219452","Zestaw gum ssawy poliuretanowych","CR-03 – ssawa 705 mm; wariant materiału"),
("219453","Zestaw gum ssawy lateksowych","CR-03 – ssawa 705 mm; wariant materiału"),
("222381","Kompletny zespół ssawy L705","CR-03 – ssawa 705 mm"),
("430940","Korpus ssawy 2010 L638","CR-03 – ssawa 705 mm"),
("430944","Przednia listwa gumowa centralna","CR-03 – ssawa 705 mm"),
("430945","Przednia listwa gumowa L638","CR-03 – ssawa 705 mm"),
("430949","Tylna listwa gumowa centralna","CR-03 – ssawa 705 mm"),
("430950","Tylna listwa gumowa L638","CR-03 – ssawa 705 mm"),
("431024","Tylna guma ssawy 33 Shore H70 L750","CR-03 – ssawa 705 mm"),
("222454","Motoreduktor 24 V 300 W 115G, hamulec elektryczny, Molex","CR-05 – podwozie"),
("426460","Koło D225 L69","CR-05 – podwozie"),
("436121","Podstawa akumulatorów ABS 371×360","CR-05 – podwozie"),
("436184","Rama maszyny","CR-05 – podwozie"),
("222359","Kompletny zespół przedniego koła","CR-02/06/07 – układ kierowniczy"),
("222360","Kompletny zespół kierownicy","CR-02/06/07 – układ kierowniczy"),
("436267","Karta sterowania kierownicy","CR-06A – zespół elektryczny kierownicy"),
("436222","Koło przednie D175 d20 S60 z łożyskami","CR-06B – koło przednie"),
("222372","Kompletny zbiornik roztworu","CR-09 – zbiornik roztworu"),
("222462","Kompletny zbiornik odzysku","CR-10 – zbiornik odzysku"),
("436101","Zbiornik roztworu","CR-09 – zbiornik roztworu"),
("436126","Sworzeń zwalniania zbiornika","CR-09 – zbiornik roztworu"),
("436138","Płoza/odbojnik przeciw wywróceniu","CR-09 – zbiornik roztworu"),
("436198","Wąż ssący D38 L980 z dwoma mankietami","CR-09/10 – zbiorniki"),
("222453","Silnik ssący 24 V 310 W H950, 2-stopniowy","CR-10 – zbiornik odzysku"),
("424210","Szczotki węglowe silnika ssącego A471","CR-10 – silnik ssący"),
("436454","Zbiornik odzysku P211","CR-10 – zbiornik odzysku"),
("436106","Korpus pływaka","CR-10 – zbiornik odzysku"),
("436107","Pokrywa pływaka","CR-10 – zbiornik odzysku"),
("436108","Ruchomy korpus pływaka","CR-10 – zbiornik odzysku"),
("436361","Wkład filtracyjny D103×25 PPI 10","CR-10 – filtr zbiornika odzysku"),
("212616","Kompletny filtr 1/2 cala F-F","CR-13 – układ wodny"),
("420947","Korpus filtra 1/2 cala F-F","CR-13 – filtr"),
("420948","Pokrywa filtra 1/2 cala F-F","CR-13 – filtr"),
("420949","Wkład filtra 1/2 cala F-F","CR-13 – filtr"),
("420950","Uszczelka pokrywy filtra 1/2 cala F-F","CR-13 – filtr"),
("410330","Korpus zaworu 1/2 cala G FF","CR-13 – układ wodny"),
("436265","Karta sterowania funkcjami i zasilania","CR-14 – instalacja elektryczna"),
("436266","Zestaw przewodów elektrycznych","CR-14 – instalacja elektryczna"),
("436434","Ładowarka akumulatorów CBHD2 24 V 15 A z Molex","CR-15 – opcjonalny zestaw ładowarki")
]
p.setdefault("verified_oem_parts",[])
known={x.get("part_number") for x in p["verified_oem_parts"]}
added=0
for no,name,variant in records:
 if no not in known:
  p["verified_oem_parts"].append({"part_number":no,"name":name,"variant":variant,"source_url":pdf,"fitment_status":"manufacturer-catalogue-listed; Innova 55 B; verify serial range and configuration"})
  known.add(no); added+=1
p["part_families"]=[
{"category":"szczotka lub pad roboczy","part_number":"436232","fitment_status":"manufacturer-catalogue-listed","verification_note":"Szczotki PPL/Tynex D560 i uchwyt pada D560 są w tabeli CR-01; dobierz materiał do posadzki."},
{"category":"listwy gumowe ssawy","part_number":"219451","fitment_status":"manufacturer-catalogue-listed","verification_note":"Katalog rozróżnia zestawy 33 Shore, PU i latex dla ssawy L705; nie mieszać z opcjonalną ssawą L800."},
{"category":"filtr zbiornika / filtr ssania","part_number":"212616","fitment_status":"manufacturer-catalogue-listed","verification_note":"Kompletny filtr 1/2 cala F-F w tabeli CR-13; wkład, korpus, pokrywa i uszczelka mają oddzielne numery."},
{"category":"wąż ssący i przewody","part_number":"436198","fitment_status":"manufacturer-catalogue-listed","verification_note":"Wąż ssący D38 L980 z mankietami w tabeli CR-09/10."},
{"category":"uszczelki i zawory","part_number":"407887","fitment_status":"manufacturer-catalogue-listed","verification_note":"Elektrozawór 24 V 1/2 cala w CR-01; potwierdź numer seryjny i wersję układu."},
{"category":"akumulator i ładowarka","part_number":"436434","fitment_status":"manufacturer-catalogue-listed","verification_note":"Opcjonalna ładowarka CBHD2 24 V 15 A z Molex, tabela CR-15; nie jest wyposażeniem każdej maszyny."},
{"category":"koła i rolki","part_number":"426460","fitment_status":"manufacturer-catalogue-listed","verification_note":"Koło D225 L69 w tabeli CR-05; koło przednie D175 jest osobnym zespołem CR-06B."},
{"category":"silnik szczotki / napęd","part_number":"222452","fitment_status":"manufacturer-catalogue-listed","verification_note":"Motoreduktor 24 V 400 W 140 rpm H2O z Molex, tabela CR-01; odrębny napęd podwozia jest w CR-05."}
]
p["source_status"]="COMAC-authored 52-page spare-parts catalogue Doc. 10035593 Ver. AB (09-2012), mirrored externally; verified OEM part numbers listed below for Innova 55 B. Check serial number, options, 705/800 mm squeegee and electrical configuration before ordering."
s=next(x for x in sch["models"] if x.get("catalog_identity")==identity)
s["official_document_urls"]=list(dict.fromkeys(s.get("official_document_urls",[])+[pdf]))
s["schematic_search_terms"]=m["schematic_search_terms"]
s["parts_search_terms"]=m["parts_search_terms"]
s["source_notes"]="COMAC Innova 55 B Doc. 10035593 Ver. AB (09-2012), 52-page manufacturer-authored spare-parts catalogue hosted by external mirror. Contains exploded assemblies and part tables for brush base, squeegee 705 mm and optional 800 mm, chassis, steering/controls, front wheel, tanks, solution/recovery tanks, water unit, electrical components and optional charger. Exact fitment must be checked against machine serial number and option configuration."
for obj in (exp,parts,sch): obj["dataset_version"]="2026-12-07-alpha-3.68"
for path,obj in ((exp_path,exp),(parts_path,parts),(sch_path,sch)):
 write(path,obj); write(assets/path.name,obj)
ids=[re.sub(r"[^a-z0-9]+","-",x["brand"].lower()+" "+x["model"].lower()).strip("-") for x in read(data/"numatic_models.json")["models"]+exp["models"]]
assert len(ids)==len(set(ids))==202, len(ids)
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in sch["models"]]==ids
bp=app/"app/build.gradle.kts"; b=bp.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*\d+","versionCode = 99",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.68.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.68: version metadata not found")
bp.write_text(b,encoding="utf-8")
print(f"ALFA 3.68 applied: existing Comac Innova 55 updated with Innova 55 B variant; {len(known)} total unique OEM parts in this model ({added} newly added); manufacturer catalogue and exploded assembly groups indexed; 202-model order and assets synchronized; version 99.")
