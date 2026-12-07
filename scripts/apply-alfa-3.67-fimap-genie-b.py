from pathlib import Path
import json,re,sys
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); data=repo/"data"; assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
exp_path=data/"expanded_manufacturer_models.json"; parts_path=data/"machine_parts_index.json"; sch_path=data/"machine_schematic_index.json"
exp=read(exp_path); parts=read(parts_path); sch=read(sch_path)
identity="fimap-genie-b"
pdf="https://www.wgservices.ch/wp-content/uploads/2016/10/CatRic_GenieB_verAD.pdf"
parts_page="https://pieces.r2ms.fr/marques/fimap-prodim-ecolab/genie-b/"
model={
 "brand":"Fimap","model":"Genie B","type":"Szorowarka prowadzona ręcznie","product_type":"Walk-Behind",
 "aliases":["GENIE B","Genie Basic","Fimap Genie B"],
 "visual_search_terms":["Fimap Genie B scrubber dryer","Fimap Genie B Basicline front view","Fimap Genie B walk behind floor scrubber"],
 "reference_image_queries":[
  {"view":"front","query":"Fimap Genie B Basicline scrubber dryer front three quarter view"},
  {"view":"side","query":"Fimap Genie B scrubber dryer side view"},
  {"view":"rear","query":"Fimap Genie B scrubber dryer rear view"},
  {"view":"controls","query":"Fimap Genie B handlebar control panel close up"},
  {"view":"nameplate","query":"Fimap Genie B rating plate serial number label"},
  {"view":"brush-deck","query":"Fimap Genie B 335 mm brush base underside"},
  {"view":"squeegee","query":"Fimap Genie B rear squeegee assembly"},
  {"view":"tanks","query":"Fimap Genie B solution recovery tank assembly"}
 ],
 "technical_document_search":"Fimap Genie B spare parts catalogue Doc 10005142 Ver AD exploded drawings 2011",
 "data_status":"Model and OEM catalogue identity confirmed as FIMAP Genie B, document 10005142 Ver. AD (03-2011). Parts list is based on manufacturer-authored catalogue mirrored by a third party; confirm machine serial number and configuration before ordering.",
 "catalog_identity":identity,
 "official_documents":[
  {"title":"FIMAP Genie B Spare Parts Catalogue, Doc. 10005142 Ver. AD (03-2011), 27 pages","url":pdf,"document_type":"oem_parts_catalogue_third_party_hosted","source_status":"FIMAP-branded manufacturer-authored spare-parts catalogue hosted by WG Services mirror; includes exploded drawings and parts tables for brush base, frame, tanks/accessories, squeegee, squeegee control, handlebar, electrical controls and external charger","notes":"Mirror hosting, not FIMAP's own domain. Confirm machine serial number, options and exact Genie B variant; catalogue states manufacturer may revise components."},
  {"title":"FIMAP Genie B parts listing and exploded-view download page","url":parts_page,"document_type":"third_party_parts_listing","source_status":"R2MS parts page lists 126 Genie B items and a download exploded-view link","notes":"Third-party parts seller; listings may include compatible/shared components. Do not treat all items on seller page as OEM fitment without checking catalogue reference."}
 ],
 "schematic_search_terms":["FIMAP Genie B Doc 10005142 Ver AD exploded spare parts catalogue","FIMAP Genie B brush base exploded drawing","FIMAP Genie B frame tanks squeegee electrical assembly exploded view"],
 "parts_search_terms":["FIMAP Genie B OEM part numbers 421701 422660 420672 421121","FIMAP Genie B 335 mm brush 421701 suction motor 420672 12V 250W","FIMAP Genie B squeegee frame tanks battery base spare parts"]
}
if not any(x.get("catalog_identity")==identity for x in exp["models"]): exp["models"].append(model)
families=[
 {"category":"szczotka lub pad roboczy","part_number":"421701","fitment_status":"manufacturer-catalogue-listed","verification_note":"Szczotka PPL D=335 mm (14 in); katalog FIMAP Genie B, sekcja CR-01."},
 {"category":"listwy gumowe ssawy","part_number":None,"fitment_status":"catalogue-indexed","verification_note":"Katalog zawiera zespół ssawy; przed doborem gum potwierdź wariant i wymiary na maszynie."},
 {"category":"filtr zbiornika / filtr ssania","part_number":None,"fitment_status":"catalogue-indexed","verification_note":"Sprawdź tabelę zespołu zbiorników i konfigurację."},
 {"category":"wąż ssący i przewody","part_number":"421576","fitment_status":"manufacturer-catalogue-listed","verification_note":"Rura rozdzielcza D=76, sekcja CR-01; nie utożsamiać z wężem ssącym."},
 {"category":"uszczelki i zawory","part_number":"421121","fitment_status":"manufacturer-catalogue-listed","verification_note":"Elektrozawór 12 V DC; katalog CR-01."},
 {"category":"akumulator i ładowarka","part_number":"420585","fitment_status":"manufacturer-catalogue-listed","verification_note":"Podstawa komory akumulatora; ładowarka zewnętrzna w osobnej sekcji katalogu."},
 {"category":"koła i rolki","part_number":"420674","fitment_status":"manufacturer-catalogue-listed","verification_note":"Koło RES 200×42; sekcja CR-02."},
 {"category":"silnik szczotki / napęd","part_number":"422660","fitment_status":"manufacturer-catalogue-listed","verification_note":"Silnik szczotki 12 V, 360 W, 2300 obr./min; sekcja CR-01."}
]
p={
 "machine_id":identity,"brand":"Fimap","model":"Genie B","part_families":families,"source_status":"FIMAP manufacturer-authored parts catalogue mirrored by third party; exact OEM catalogue numbers listed below; verify serial/option fitment",
 "verified_oem_parts":[
  {"part_number":"202475","name":"Sprężyna naciągowa 7,5×2,5×69","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"204329","name":"Dystans mocowania szczotki","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"206829","name":"Kołnierz mocowania szczotki","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"212363","name":"Dystans D30 d20,2 S6","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"212364","name":"Tuleja napinacza paska","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"212365","name":"Dystans D30 d21 S3","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"212375","name":"Kołnierz koła pasowego podstawy","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"212413","name":"Sworzeń kołnierza podstawy","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"213120","name":"Dolny wspornik podstawy","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"213121","name":"Górny wspornik podstawy","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"213122","name":"Napinacz paska","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"213170","name":"Koło pasowe gładkie D200","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"213251","name":"Przewód szklany D8 d5 L105","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"213391","name":"Przewód szklany D8 d5 L30","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"407663","name":"Śruba M6×16","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"408420","name":"Łożysko kulkowe 6001-2RS1","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"408435","name":"Łożysko kulkowe 6204","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"421111","name":"Pasek Poly-V PJ 769/303 J6","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"421121","name":"Elektrozawór 12 V DC","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"421576","name":"Rura rozdzielcza D76","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"421701","name":"Szczotka PPL D335 (14 cali)","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"421743","name":"Szybkozłącze męskie 1/4 cala","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"422091","name":"Osłona przeciwrozbryzgowa PP 716","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"422183","name":"Zawór 1/4 cala F-F z dźwignią","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"422184","name":"Kolanko 1/4 cala M-M, mosiądz niklowany","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"422186","name":"Złączka przewodu 1/4 cala","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"422187","name":"Uszczelnienie sześciokątne CH18","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"422206","name":"Tuleja PVC D45,3 d15,5 S23","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"422462","name":"Szczotki węglowe silnika","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"422660","name":"Silnik szczotki 12 V 360 W 2300 obr./min 30 A IP20","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"422790","name":"Uchwyt szczotek węglowych silnika","variant":"CR-01 – podstawa szczotki","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"212368","name":"Tuleja CH15","variant":"CR-02 – rama","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"212373","name":"Sworzeń centrujący zbiornik","variant":"CR-02 – rama","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"214124","name":"Płyta mocowania silnika","variant":"CR-02 – rama","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"214125","name":"Wspornik zbiornika Vispa/Genie","variant":"CR-02 – rama","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"215598","name":"Uszczelka piankowa 15×5 L80","variant":"CR-02 – rama","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"420585","name":"Podstawa komory akumulatora Vispa/Genie","variant":"CR-02 – rama","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"420599","name":"Wzmocnienie komory akumulatora","variant":"CR-02 – rama","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"420601","name":"Pokrywa komory akumulatora","variant":"CR-02 – rama","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"420672","name":"Silnik ssący 12 V 250 W H593","variant":"CR-02 – rama","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"420674","name":"Koło RES 200×42","variant":"CR-02 – rama","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"},
  {"part_number":"421106","name":"Kompletny uchwyt szczotek węglowych BA227","variant":"CR-02 – rama","source_url":pdf,"fitment_status":"manufacturer-catalogue-listed"}
 ]
}
if not any(x.get("machine_id")==identity for x in parts["models"]): parts["models"].append(p)
s={"brand":"Fimap","model":"Genie B","catalog_identity":identity,"official_document_urls":[pdf,parts_page],"schematic_search_terms":model["schematic_search_terms"],"parts_search_terms":model["parts_search_terms"],"source_notes":"FIMAP-branded manufacturer-authored 27-page spare-parts catalogue, Doc. 10005142 Ver. AD (03-2011), mirrored by WG Services. Contains exploded assemblies for brush base, frame, tanks/accessories, squeegee, squeegee control, handlebar, electrical controls and external charger. Mirror host is not FIMAP; verify serial/configuration."}
if not any(x.get("catalog_identity")==identity for x in sch["models"]): sch["models"].append(s)
exp["dataset_version"]=parts["dataset_version"]=sch["dataset_version"]="2026-12-07-alpha-3.67"
for path,obj in ((exp_path,exp),(parts_path,parts),(sch_path,sch)):
 write(path,obj); write(assets/path.name,obj)
ids=[re.sub(r"[^a-z0-9]+","-",x["brand"].lower()+" "+x["model"].lower()).strip("-") for x in read(data/"numatic_models.json")["models"]+exp["models"]]
assert len(ids)==len(set(ids))==202, len(ids)
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in sch["models"]]==ids
bp=app/"app/build.gradle.kts"; b=bp.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*\d+","versionCode = 98",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.67.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.67: version metadata not found")
bp.write_text(b,encoding="utf-8")
print("ALFA 3.67 applied: FIMAP Genie B added; 42 unique OEM catalogue part numbers; 27-page exploded catalogue indexed; recognition image query set added; 202-model order and assets synchronized; version 98.")
