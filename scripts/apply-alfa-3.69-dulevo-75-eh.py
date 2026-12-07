from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); data=repo/"data"; assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
exp_path=data/"expanded_manufacturer_models.json"; parts_path=data/"machine_parts_index.json"; sch_path=data/"machine_schematic_index.json"
exp=read(exp_path); parts=read(parts_path); sch=read(sch_path)
identity="dulevo-75-eh"
url="https://it.scribd.com/document/478972154/75-00-ED-02-07"
m=next(x for x in exp["models"] if x.get("catalog_identity")==identity)
m["aliases"]=list(dict.fromkeys(m.get("aliases",[])+["Dulevo 75EH","Sweeper 75 EH","Spazzatrice 75 EH","75 EH Electric","Dulevo Sweeper 75 electric"]))
m["visual_search_terms"]=list(dict.fromkeys(m.get("visual_search_terms",[])+[
"Dulevo Sweeper 75 EH electric ride-on sweeper",
"Dulevo 75 EH electric street sweeper waste hopper",
"Dulevo Sweeper 75 EH 24V electric motor version"]))
for view,q in [
("front","Dulevo Sweeper 75 EH electric sweeper front three quarter view"),
("side","Dulevo Sweeper 75 EH electric sweeper full side view"),
("rear","Dulevo 75 EH waste hopper rear view"),
("controls","Dulevo 75 EH dashboard controls instrument panel"),
("nameplate","Dulevo Sweeper 75 EH identification plate model serial voltage"),
("main-brush","Dulevo 75 EH central main brush assembly exploded view"),
("side-brush","Dulevo 75 EH right side brush assembly"),
("filter","Dulevo 75 EH sack filter waste container filter shaker assembly"),
("electric-motor","Dulevo 75 EH electric motor Mod EH battery wiring"),
("transmission","Dulevo 75 EH Mod EH transmission fan rear axle drive chain")]:
 if not any(x.get("view")==view and x.get("query")==q for x in m.get("reference_image_queries",[])):
  m.setdefault("reference_image_queries",[]).append({"view":view,"query":q})
m["technical_document_search"]="Dulevo Sweeper 75 spare parts manual F033300000 Ed.02-2007 Mod. EH electric motor exploded parts tables"
m["schematic_search_terms"]=list(dict.fromkeys(m.get("schematic_search_terms",[])+[
"Dulevo Sweeper 75 F033300000 Ed 02-2007 exploded parts catalogue 82 pages",
"Dulevo 75 EH Tav 0.2 waste container sack filter exploded diagram",
"Dulevo 75 EH Tav 0.3 steering front wheel exploded diagram",
"Dulevo 75 EH Tav 0.4 central main brush exploded diagram",
"Dulevo 75 EH Tav 0.5 right side brush exploded diagram",
"Dulevo 75 EH Tav 0.9 Mod EH transmission fan exploded diagram",
"Dulevo 75 EH Tav 0.9.1 electric motor exploded diagram",
"Dulevo 75 EH Tav 0.10 EH transmission exploded diagram",
"Dulevo 75 EH Tav 0.11 rear axle and Tav 0.12 rear wheels brakes exploded diagrams",
"Dulevo 75 EH Tav 0.14 electric controls dashboard wiring parts diagram"]))
m["parts_search_terms"]=list(dict.fromkeys(m.get("parts_search_terms",[])+[
"Dulevo Sweeper 75 EH F033300000 OEM parts catalogue",
"Dulevo 75 EH electric motor 6190030858 carbon brushes E472300000",
"Dulevo 75 EH sack filter 6208130044 filter shaker motor D671400000",
"Dulevo 75 EH main brush 6240030076 belt D082900000",
"Dulevo 75 EH side brush 6240030625 reducer D670400000",
"Dulevo 75 EH rear axle 2080030917 chain B460400315"]))
m.setdefault("official_documents",[])
doc={"title":"DULEVO Sweeper 75 Spare Parts Manual, F033300000, Ed. 02-2007, Mod. EH parts identified separately",
"url":url,"document_type":"oem_exploded_parts_catalogue_third_party_mirror",
"source_status":"Dulevo-authored spare-parts manual (DULEVO International imprint and document code F033300000), available through a third-party Scribd mirror. The manual explicitly distinguishes Mod. EH electric-motor parts from Mod. SH petrol-engine parts and includes exploded drawings and tables for frame, waste hopper/filter, steering/front wheel, main and side brushes, EH transmission/fan, electric motor, EH transmission, rear axle, brakes and controls.",
"notes":"Third-party mirror, not hosted on Dulevo domain. Manual Ed.02-2007; confirm machine serial number, manual edition and Mod. EH before ordering. Do not apply SH-only petrol engine parts or optional components without checking the machine configuration. PDF is indexed by URL and is not embedded in the APK."}
if not any(x.get("url")==url for x in m["official_documents"]): m["official_documents"].append(doc)
p=next(x for x in parts["models"] if x.get("machine_id")==identity)
records=[
("4290030043","Kompletny zespół filtra workowego","Tav. 0.2 – zbiornik odpadów / filtr","ogólny zespół"),
("6020430046","Pręt filtra","Tav. 0.2 – filtr workowy","ogólny"),
("6020130045","Listwa / stelaż filtra","Tav. 0.2 – filtr workowy","ogólny"),
("6208130044","Filtr workowy","Tav. 0.2 – filtr workowy","ogólny"),
("6118330050","Uszczelka filtra","Tav. 0.2 – filtr workowy","ogólny"),
("D671400000","Silnik otrząsacza filtra, wariant Mod. EH","Tav. 0.2 – otrząsacz filtra","EH only"),
("6020030220","Wspornik silnika otrząsacza filtra","Tav. 0.2 – otrząsacz filtra","ogólny"),
("6240030076","Szczotka główna centralna NAT-PPL","Tav. 0.4 – szczotka centralna","wariant standardowy z tabeli"),
("6240030204","Szczotka główna centralna PPL","Tav. 0.4 – szczotka centralna","opcja"),
("6240030206","Szczotka główna centralna Nylon","Tav. 0.4 – szczotka centralna","opcja"),
("6240030201","Szczotka główna centralna Nylon-Stal","Tav. 0.4 – szczotka centralna","opcja"),
("6240030203","Szczotka główna centralna NAT-Nylon","Tav. 0.4 – szczotka centralna","opcja"),
("6240030205","Szczotka główna centralna PPL-Stal","Tav. 0.4 – szczotka centralna","opcja"),
("6240030207","Szczotka główna centralna NAT-Stal","Tav. 0.4 – szczotka centralna","opcja"),
("D082900000","Pas napędu szczotki centralnej, wariant Mod. EH","Tav. 0.4 – napęd szczotki","EH only"),
("6240030625","Szczotka boczna prawa PPL","Tav. 0.5 – szczotka boczna prawa","wariant standardowy z tabeli"),
("6240030686","Szczotka boczna prawa PPL-Stal","Tav. 0.5 – szczotka boczna prawa","opcja"),
("D063001720","Pas napędu szczotki bocznej","Tav. 0.5 – napęd szczotki bocznej","ogólny"),
("D670400000","Reduktor szczotki bocznej","Tav. 0.5 – napęd szczotki bocznej","ogólny"),
("6190030858","Silnik elektryczny napędu wentylatora / zespołu EH","Tav. 0.9.1 – silnik elektryczny","EH only"),
("E472300000","Szczotka węglowa silnika elektrycznego","Tav. 0.9.1 – silnik elektryczny","EH only; element silnika 6190030858"),
("E474600000","Wentylator silnika elektrycznego","Tav. 0.9.1 – silnik elektryczny","EH only"),
("E479000000","Pierścień i uchwyt silnika elektrycznego","Tav. 0.9.1 – silnik elektryczny","EH only"),
("E057B00000","Wiązka przewodów silnika","Tav. 0.9.1 – silnik elektryczny","EH only"),
("E320100000","Wtyk akumulatora","Tav. 0.9.1 – instalacja silnika","EH only"),
("E212600000","Przewód akumulatora, zestaw 3 szt.","Tav. 0.9 – napęd i wentylator","EH only"),
("E212700000","Przewód akumulatora","Tav. 0.9 – napęd i wentylator","EH only"),
("6157030888","Taca akumulatorów","Tav. 0.9 – napęd i wentylator","EH only"),
("E013100000","Akumulator, 4 sztuki w zespole","Tav. 0.9 – napęd i wentylator","EH only"),
("2080030917","Kompletny most tylny, wariant Mod. EH","Tav. 0.11 – most tylny","EH only"),
("B460400315","Łańcuch przekładni, wariant Mod. EH","Tav. 0.11 – most tylny","EH only"),
("4070030156","Kompletny zestaw koła tylnego superelastycznego","Tav. 0.12 – koła tylne i hamulce","ogólny; wariant opony"),
("4060030061","Kompletny zestaw przedniego koła superelastycznego","Tav. 0.3 – koło przednie i układ kierowniczy","ogólny; wariant koła"),
("E180500000","Sygnał dźwiękowy 24 V, wariant Mod. EH","Tav. 0.3 – układ kierowniczy","EH only"),
("6332030755","Panel przyrządów","Tav. 0.14 – elementy sterowania","EH table"),
("E173900000","Wskaźnik naładowania akumulatora","Tav. 0.14 – elementy sterowania","EH only"),
("E133100000","Przycisk zatrzymania awaryjnego","Tav. 0.14 – elementy sterowania","EH only"),
("E027200000","Oprawa bezpiecznika","Tav. 0.14 – elementy sterowania","EH only"),
("E028400000","Bezpiecznik","Tav. 0.14 – elementy sterowania","EH only"),
("6032932056","Kolumna kierownicy","Tav. 0.3 – układ kierowniczy","ogólny"),
("C051000000","Kierownica","Tav. 0.3 – układ kierowniczy","ogólny"),
("C053000000","Pokrywa kierownicy","Tav. 0.3 – układ kierowniczy","ogólny")
]
p.setdefault("verified_oem_parts",[])
known={str(x.get("part_number")) for x in p["verified_oem_parts"]}
added=0
for no,name,table,variant in records:
 if no not in known:
  p["verified_oem_parts"].append({"part_number":no,"name":name,"variant":table+"; "+variant,"source_url":url,"fitment_status":"manufacturer-catalogue-listed; Dulevo 75 EH Mod. EH; verify serial number and configuration"})
  known.add(no); added+=1
p["part_families"]=[
{"category":"szczotka główna centralna","part_number":"6240030076","fitment_status":"manufacturer-catalogue-listed","verification_note":"Katalog wymienia standardową NAT-PPL i osobne opcjonalne warianty PPL, nylon, stal i mieszane; dobór zależy od zastosowania."},
{"category":"szczotka boczna prawa","part_number":"6240030625","fitment_status":"manufacturer-catalogue-listed","verification_note":"Wariant PPL z tabeli Tav. 0.5; stalowy wariant 6240030686 oznaczono jako opcjonalny."},
{"category":"filtr workowy / otrząsacz","part_number":"6208130044","fitment_status":"manufacturer-catalogue-listed","verification_note":"Filtr workowy i silnik otrząsacza D671400000 w wariancie EH; nie używać numeru silnika SH."},
{"category":"pas napędu szczotki centralnej","part_number":"D082900000","fitment_status":"manufacturer-catalogue-listed","verification_note":"Tabela Tav. 0.4 rozdziela pas SH D082400000 od EH D082900000."},
{"category":"silnik elektryczny i osprzęt","part_number":"6190030858","fitment_status":"manufacturer-catalogue-listed","verification_note":"Tav. 0.9.1 zawiera silnik elektryczny, szczotki węglowe, wentylator i wiązkę."},
{"category":"most tylny i łańcuch","part_number":"2080030917","fitment_status":"manufacturer-catalogue-listed","verification_note":"Tav. 0.11 rozróżnia most SH 2080030893 i EH 2080030917; łańcuch EH B460400315."},
{"category":"koła i hamulce","part_number":"4070030156","fitment_status":"manufacturer-catalogue-listed","verification_note":"Katalog pokazuje warianty kół pneumatycznych i superelastycznych; potwierdzić typ założony w maszynie."},
{"category":"panel i zabezpieczenia elektryczne","part_number":"6332030755","fitment_status":"manufacturer-catalogue-listed","verification_note":"Tav. 0.14 opisuje panel, wskaźnik naładowania, bezpieczniki i przycisk awaryjny w wersji EH."}
]
p["source_status"]="Dulevo-authored spare-parts manual F033300000 Ed.02-2007, third-party Scribd mirror. OEM part numbers are transcribed from tables for Dulevo Sweeper 75 Mod. EH. SH petrol-engine items excluded; optional brush and wheel configurations remain separate. Verify serial number and manual edition before ordering."
s=next(x for x in sch["models"] if x.get("catalog_identity")==identity)
s["official_document_urls"]=list(dict.fromkeys(s.get("official_document_urls",[])+[url]))
s["schematic_search_terms"]=m["schematic_search_terms"]
s["parts_search_terms"]=m["parts_search_terms"]
s["source_notes"]="Dulevo-authored Spare Parts Manual F033300000 Ed.02-2007. Internal index covers 38 plates in Group 0 and optional Group 1; relevant EH plates: 0.2 waste hopper/filter, 0.3 steering/front wheel, 0.4 main brush, 0.5 right side brush, 0.9 EH transmission/fan, 0.9.1 electric motor, 0.10 EH transmission, 0.11 rear axle, 0.12 rear wheels/brakes, 0.14 controls. SH and EH engine/drive parts are explicitly distinguished."
for obj in (exp,parts,sch): obj["dataset_version"]="2026-12-07-alpha-3.69"
for path,obj in ((exp_path,exp),(parts_path,parts),(sch_path,sch)):
 write(path,obj); write(assets/path.name,obj)
ids=[re.sub(r"[^a-z0-9]+","-",x["brand"].lower()+" "+x["model"].lower()).strip("-") for x in read(data/"numatic_models.json")["models"]+exp["models"]]
assert len(ids)==len(set(ids))==202, f"model order/count changed: {len(ids)}"
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in sch["models"]]==ids
assert len(known)>=len(records)
bp=app/"app/build.gradle.kts"; b=bp.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*\d+","versionCode = 100",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.69.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.69: version metadata not found")
bp.write_text(b,encoding="utf-8")
ET.parse(app/"app/src/main/AndroidManifest.xml")
print(f"ALFA 3.69 applied: Dulevo 75 EH OEM manual indexed; {added} new OEM parts; EH/SH distinctions and optional configurations recorded; 202-model order, index mappings, synchronized offline assets, version 100 and Manifest XML validated.")
