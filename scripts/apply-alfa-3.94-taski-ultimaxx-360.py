#!/usr/bin/env python3
from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); assets=app/"app/src/main/assets"; data=repo/"data"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ep=assets/"expanded_manufacturer_models.json"; pp=assets/"machine_parts_index.json"; sp=assets/"machine_schematic_index.json"
expanded=read(ep); parts=read(pp); schematics=read(sp)
identity="taski-ultimaxx-360"
manual="https://usaclean.com/pm/pdfview.aspx?documentid=16923"
product="https://taski.com/pl/taski-products/ultimaxx-360/"
portal="https://taskispares.diversey.com/index.php/m/spc/index/catalog/TASKI%20ULTIMAXX%20360_1/path/"
base="https://usaclean.com/pm/diagram.aspx?DiagNbr={}&MFG=TASKI&model=ULTIMAXX+360"
diagrams=[
("292-0106","Handle Assembly"),("292-0107","Upper Assembly"),("292-0108","Fresh Water Tank Assembly"),
("292-0109","Guide Bar Assembly"),("292-0110","Drive Assembly"),("292-0111","Brush Plate Assembly - External"),
("292-0112","Brush Plate Assembly - Internal"),("292-0113","Motor Plate Assembly"),
("292-0114","Waste Tank Assembly - Cover"),("292-0115","Waste Tank Assembly - Tank and Squeegee"),
("292-0117","Wiring Diagram")]
diagram_urls=[base.format(x[0]) for x in diagrams]
m=next((x for x in expanded["models"] if x.get("catalog_identity")==identity),None)
if m is None:
 m={"brand":"TASKI","model":"ULTIMAXX 360","type":"Szorowarka prowadzona","product_type":"Walk-Behind",
    "aliases":["ULTIMAXX 360","ULTIMAXX360","TASKI ULTIMAXX 360"],"catalog_identity":identity,
    "official_source_url":product,"data_status":"Model potwierdzony na stronie producenta. 9310214 (zestaw padów/tarcz) i 9310217 (zestaw szczotek) to konfiguracje wyposażenia, nie odrębne modele."}
 expanded["models"].append(m)
m["visual_search_terms"]=list(dict.fromkeys(m.get("visual_search_terms",[])+["TASKI ULTIMAXX 360 official floor scrubber product photo","TASKI ULTIMAXX 360 front side rear view","TASKI ULTIMAXX 360 brush deck squeegee assembly"]))
m["reference_image_queries"]=m.get("reference_image_queries") or [{"view":v,"query":f"TASKI ULTIMAXX 360 official machine {v} view"} for v in ["front","side","rear","controls","nameplate","brush-deck","squeegee","tank"]]
docs=[
 {"title":"TASKI ULTIMAXX 360 – Spare Parts List V1.05/2026 (39 pages)","url":manual,"document_type":"oem_spare_parts_catalogue_third_party_hosted","source_status":"TASKI OEM spare-parts list, edition V1.05/2026 dated 02.06.2026; 39 pages; hosted by USA-CLEAN; contains exploded assemblies and electrical diagram.","notes":"Zakres: ULTIMAXX 360_1 (TASKI ultimax 360_0). Dokument online; nie oznacza, że PDF jest już osadzony offline. Sprawdź numer seryjny, rynek i wariant baterii/ładowarki."},
 {"title":"TASKI ULTIMAXX 360 – official product page","url":product,"document_type":"official_product_page","source_status":"Official TASKI product page; two kit configurations 9310214 (pad kit) and 9310217 (brush kit); 49 cm working width, 53 cm squeegee, 37 V battery.","notes":"9310214 i 9310217 są konfiguracjami wyposażenia, nie odrębnymi modelami."},
 {"title":"TASKI ULTIMAXX 360 – official interactive spare parts catalogue","url":portal,"document_type":"official_interactive_spare_parts_catalogue","source_status":"Official TASKI/Diversey parts portal linked from manufacturer product page; browser-based interactive catalogue.","notes":"Portal wymaga połączenia z internetem; nie jest plikiem offline."}]
m.setdefault("official_documents",[])
for d in docs:
 if not any(x.get("url")==d["url"] for x in m["official_documents"]): m["official_documents"].append(d)
m["official_document_urls"]=list(dict.fromkeys(m.get("official_document_urls",[])+[manual,product,portal]+diagram_urls))
m["schematic_search_terms"]=list(dict.fromkeys(m.get("schematic_search_terms",[])+["TASKI ULTIMAXX 360 spare parts list V1.05/2026 exploded drawings","TASKI ULTIMAXX 360 electrical diagram page 38"]+[f"TASKI ULTIMAXX 360 {n} exploded drawing" for _,n in diagrams]))
m["parts_search_terms"]=list(dict.fromkeys(m.get("parts_search_terms",[])+["TASKI ULTIMAXX 360 OEM spare parts 4136044 4135717 4136069","TASKI ULTIMAXX 360 36V battery 7525338 charger 7525339 7525360","TASKI ULTIMAXX 360 squeegee blades 4136068 4136069 7000001313 7000001461"]))
m["technical_document_search"]="TASKI ULTIMAXX 360 spare parts list V1.05/2026 39 pages exploded diagrams electrical diagram"
# OEM article numbers transcribed from the 39-page TASKI V1.05/2026 spare-parts list.
raw="""4136044|Handle housing|Handle
4136156|Bumper|Handle
4136043|Handle housing|Handle
4135889|Profile pipe|Handle/guide bar
4136128|Lever|Handle
4124476|Microswitch|Handle
4134028|Holder|Handle
7000000408|Wire harness|Handle
4136139|Electronics|Handle
7000000407|Connecting cable 4L|Handle
4062760|Screw for plastic KA30x8|Handle
7000000510|Support|Handle
4110380|Pressure spring|Handle
4136129|Lever right|Handle
4136127|Driving stud|Handle
4001020|Clamp|Handle
4136126|Lever|Handle
4136125|Holder|Handle
4135724|Keypad|Handle
4123906|Screw for plastic Torx KA40x8|Handle
4122641|Screw delta PT Torx 40x16|Handle/upper part
4015720|Screw for plastic KA40x14|Handle
7000000002|Decorative label ULTIMAXX 360|Handle
4135893|Rear panel|Upper part
4135894|Front cover|Upper part
7000001446|O-ring 9.6x2.3|Upper part
4135895|T-nipple 6-14-6|Upper part
7000001544|Raised cheese head screw M4x10|Upper part
4136120|Button|Upper part
4136121|Holder|Upper part
4130494|Thread form screw Torx M6x20|Upper part
4019790|Washer 6.4/20x1.5|Upper part
4136119|Locking plate|Upper part
7000000315|Battery housing|Upper part
4135892|Support|Upper part
4135740|Electronics complete|Upper part
7000000417|Countersunk head screw Torx M3x10|Upper part
4069150|Self-locking nut M3|Upper part
7000000330|Cable strand complete|Upper part
4135891|Support|Upper part
4136140|Magnetic valve 36V|Upper part
7000000019|Angled nipple 6|Upper part
4055370|Silicone hose 4/7|Upper part
7000001334|Splash guard|Upper part
4135888|Articulation|Upper part/guide bar
7000000409|Valve|Fresh water tank
7000000007|Cap nut|Fresh water tank
7000000235|Gasket|Fresh water tank
4078180|Screw for plastic KA40x10|Fresh water tank/tank
4103270|Washer 4.3/12x1|Fresh water tank
4135735|Ball joint|Guide bar
4046910|Pressure spring|Guide bar
4023860|Hexagon nut M5|Guide bar
4136045|Bush 12/20x10|Guide bar
7000000039|Retaining ring 20 JV|Guide bar
4136046|Bush special|Guide bar
4136042|Locking pin|Guide bar
4136040|Bearing shell|Guide bar
4008960|O-ring 14x1.78|Guide bar
4136135|Sliding block|Guide bar
4136170|Cable holder|Guide bar
4136141|Bowden cable|Guide bar
4122512|Ball bearing grease 1000 g|Guide bar/motor plate
4123181|Cylindrical screw Torx M6x16|Guide bar/motor plate
4023260|Cable tie 200|Guide bar
4136097|Bolt|Drive part
4136086|Wheel 45/8|Drive part
7000000319|Bolt|Drive part
4136079|Right cover|Drive part
4136078|Left cover|Drive part
4136048|Cover|Drive part
4006900|Countersunk head screw M4x10|Drive part
4042420|Self-locking nut M4|Drive part
7000000460|Screw delta PT Torx 40x12|Drive part
7000000320|TASKI label|Drive part
7000000317|Left splash guard|Drive part
7000000318|Right splash guard|Drive part
4136110|Suction hose complete|Brush plate
4135749|Adapter|Brush plate
4043560|Self-locking nut M6|Brush plate
4007490|Washer 6.4/18x1.6|Brush plate
4136113|Pressure spring 1.5x12x35|Brush plate
4121580|Pressure spring|Brush plate
4008770|Retaining washer 5|Brush plate/tank holder
4135907|Tank holder complete|Brush plate
4136105|Bolt|Brush plate
4136082|Bolt|Brush plate
4136111|Spring|Brush plate
4048670|Socket head cap screw M4x12|Brush plate
4136083|Right hand lifter|Brush plate
4136084|Left hand lifter|Brush plate
7000000001|Cable routing|Brush plate
4088700|Raised cheese head screw M3x8|Brush plate
7000000003|Hose bracket|Brush plate
4135748|Brush base plate|Brush plate
4136093|Guide bar|Brush plate
4136092|Water connector|Brush plate
4136104|Gasket|Brush plate
7000001449|Rear wheel complete|Brush plate
4123182|Countersunk head screw Torx M6x16|Brush plate
4025960|Screw for plastic KA40x12|Brush plate
4126764|Plug 8.4|Brush plate
4136106|Nozzle|Brush plate
4136088|Right LED complete|Brush plate
7000000252|Left LED complete|Brush plate
4132896|Raised cheese head screw M5x8|Brush plate
4136107|Splash guard|Brush plate
7000001450|Front wheel complete|Brush plate
4094580|Sealing strip 10x5|Brush plate
4135717|BLDC motor 36V 340W|Motor plate
4031170|Key 5/5x14|Motor plate
7000001571|Motor plate|Motor plate
4136055|Adapter|Motor plate
4135727|Motor controller|Motor plate
4065440|Cable tie 100|Motor plate
4136132|Cover|Motor plate
4042530|Countersunk head screw M4x8|Motor plate
4135913|Washer|Motor plate
7000001512|Coupling complete|Motor plate
4129102|Socket head cap screw M5x12|Motor plate
7000001577|Raised cheese head screw M4x6|Motor plate
7000001578|Raised cheese head screw M3x6|Motor plate
7000001451|Suction unit complete|Suction unit
4136146|Filter housing|Suction unit
4136154|Filter|Suction unit
7000001477|Waste water tank complete|Waste water tank
4136069|Blade 586x45x2|Waste water tank
4136068|Blade 620x45x2.5|Waste water tank
7000001313|Blade 586x45x2 optional|Waste water tank
7000001461|Blade 620x45x2.5 optional|Waste water tank
4136000|Tank cover|Waste tank cover
4136058|Gasket|Waste tank cover
4136059|Gasket|Waste tank cover
4136066|Filter|Waste tank cover
4136064|Float|Waste tank cover
4136001|Gasket|Waste tank cover
4071680|Screw for plastic KA50x12|Waste tank cover
4090640|Screw for plastic KA30x10|Waste tank cover
4136067|Hinge|Waste tank cover
4135997|Handle|Waste tank cover
4093840|Washer 5.3/15x1.2|Waste tank cover
4126719|Flange bolt|Waste tank cover
4135902|Tank gasket|Waste tank cover
4136061|Tank lock|Tank
4136074|Holder|Tank
7000001576|Tank insert complete|Tank
4136075|Gasket|Tank
4136054|Locking|Tank
4136060|Clamping part|Tank
4136063|Axle|Tank
4136076|Wheel 34/11|Tank
4046160|Grommet 8|Tank
4136072|Star knob M6 complete|Tank
4132238|Countersunk head screw KA40x12|Tank insert
7525338|TASKI IP Li-Ion Battery 36V 14.5Ah|Battery/Charger
7525339|TASKI IP Li-Ion Charger 36V EU|Battery/Charger EU
7525360|TASKI IP Li-Ion Charger 36V UNI|Battery/Charger international
4132709|Main cord 2L+P SEA|Battery/Charger regional
4132181|Main cord 2L+P EURO|Battery/Charger EU
4132183|Main cord 2L+P UK|Battery/Charger UK
4131520|Main cord 2L+P NA|Battery/Charger North America"""
records=[line.split("|",2) for line in raw.splitlines() if line.strip()]
pr=next((x for x in parts["models"] if x.get("machine_id")==identity),None)
if pr is None:
 pr={"machine_id":identity,"brand":"TASKI","model":"ULTIMAXX 360","part_families":[
 {"category":c,"part_number":None,"fitment_status":"unverified","verification_note":"Kategoria do wyszukania; weryfikuj wariant i numer seryjny."}
 for c in ["szczotki/tarcze/pady","listwy ssawy","zbiornik czystej wody","zbiornik brudnej wody i filtr","silniki BLDC i sterownik","akumulator 36 V i ładowarka","przewody/uszczelki/elementy mocujące"]],
 "source_status":"TASKI OEM Spare Parts List V1.05/2026; 39 pages; ULTIMAXX 360_1 / TASKI ultimax 360_0; verify serial/market."}
 parts["models"].append(pr)
pr.setdefault("verified_oem_parts",[]); known={str(x.get("part_number")) for x in pr["verified_oem_parts"]}
for number,name,assembly in records:
 if number not in known:
  pr["verified_oem_parts"].append({"part_number":number,"name":name,"variant":"ULTIMAXX 360_1 / TASKI ultimax 360_0; assembly: "+assembly,"source_url":manual,"fitment_status":"Listed in TASKI OEM spare-parts list V1.05/2026; verify serial range and regional equipment."})
  known.add(number)
sr=next((x for x in schematics["models"] if x.get("catalog_identity")==identity),None)
if sr is None:
 sr={"brand":"TASKI","model":"ULTIMAXX 360","catalog_identity":identity,"official_document_urls":[],"schematic_search_terms":[],"parts_search_terms":[]}
 schematics["models"].append(sr)
sr["official_document_urls"]=list(dict.fromkeys(sr.get("official_document_urls",[])+[manual,portal]+diagram_urls))
sr["schematic_search_terms"]=list(dict.fromkeys(sr.get("schematic_search_terms",[])+["TASKI ULTIMAXX 360 V1.05/2026 exploded parts diagrams","TASKI ULTIMAXX 360 electrical diagram page 38"]+[f"TASKI ULTIMAXX 360 {n} exploded drawing" for _,n in diagrams]))
sr["parts_search_terms"]=list(dict.fromkeys(sr.get("parts_search_terms",[])+["TASKI ULTIMAXX 360 OEM spare parts list V1.05/2026","TASKI ULTIMAXX 360 36V battery 7525338 BLDC motor 4135717"]))
sr["source_notes"]="39-page TASKI OEM Spare Parts List V1.05/2026 (02.06.2026), model ULTIMAXX 360_1 / TASKI ultim 360_0. Contains exploded assemblies and electrical diagram page 38. Hosted by USA-CLEAN; indexed URL, not claimed as already bundled offline."
for obj in (expanded,parts,schematics): obj["dataset_version"]="2026-12-18-alpha-3.94"
for path,obj in ((ep,expanded),(pp,parts),(sp,schematics)):
 write(path,obj); write(data/path.name,obj)
num=read(assets/"numatic_models.json")["models"]
slug=lambda s:re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
ids=[slug(x["brand"]+" "+x["model"]) for x in num+expanded["models"]]
assert len(ids)==len(set(ids))
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in schematics["models"]]==ids
assert len(pr["verified_oem_parts"])>=100
assert len({x["part_number"] for x in pr["verified_oem_parts"]})==len(pr["verified_oem_parts"])
assert all(u in sr["official_document_urls"] for u in diagram_urls)
assert manual in m["official_document_urls"]
assert any(x.get("catalog_identity")=="taski-swingo-755" for x in expanded["models"])
build=app/"app/build.gradle.kts"; cfg=build.read_text(encoding="utf-8")
cfg,n1=re.subn(r"versionCode\s*=\s*125","versionCode = 126",cfg,count=1)
cfg,n2=re.subn(r'versionName\s*=\s*"3.93.0-alpha"','versionName = "3.94.0-alpha"',cfg,count=1)
if n1!=1 or n2!=1: raise SystemExit(f"ALFA 3.94 version anchor mismatch: {n1}/{n2}")
build.write_text(cfg,encoding="utf-8"); ET.parse(app/"app/src/main/AndroidManifest.xml")
print(f"ALFA 3.94 applied: TASKI ULTIMAXX 360; {len(pr['verified_oem_parts'])} unique OEM parts; 11 exploded/wiring diagram links and 39-page V1.05/2026 catalogue; {len(ids)} ordered models; version 126.")
