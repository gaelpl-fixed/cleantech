from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); data=repo/"data"; assets=app/"app/src/main/assets"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
manual="https://manuals.plus/m/ee60262dfdfc6f8f9efee8e6a2fa0968dd6b23c3ef24aabe4f77b338a4a36b35"
official="https://taski.com/taski-products/swingo-755/"
exp_path=data/"expanded_manufacturer_models.json"; parts_path=data/"machine_parts_index.json"; sch_path=data/"machine_schematic_index.json"
exp=read(exp_path); parts=read(parts_path); sch=read(sch_path)
m=next(x for x in exp["models"] if x.get("catalog_identity")=="taski-swingo-755")
m.setdefault("official_documents",[])
docs=[
 {"title":"TASKI swingo 755 B Spare Parts List, edition V3.07/2023","url":manual,"document_type":"oem_spare_parts_catalogue_third_party_hosted","source_status":"Diversey-branded OEM document hosted by third party; 38 pages; applicability includes 755B and selected 855 variants","notes":"Źródło zawiera rysunki rozstrzelone i tabele części. Wpisy z kolumną used for=855 nie są przypisywane do 755; warianty Power/Eco i numery seryjne wymagają weryfikacji."},
 {"title":"TASKI swingo 755 B & E – oficjalna karta produktu i pobrania","url":official,"document_type":"official_product_page","source_status":"TASKI manufacturer product page","notes":"Oficjalne parametry i warianty 755 E, 755 B Eco, 755 B Power; strona zawiera materiały do pobrania."}
]
for d in docs:
 if not any(x.get("url")==d["url"] for x in m["official_documents"]): m["official_documents"].append(d)
m["schematic_search_terms"]=list(dict.fromkeys(m.get("schematic_search_terms",[])+["TASKI swingo 755 B spare parts list V3.07 2023 exploded diagrams","TASKI swingo 755 handle upper part squeegee lower part drive brush drive tank exploded view","TASKI swingo 755 E spare parts catalogue exploded drawings"]))
m["parts_search_terms"]=list(dict.fromkeys(m.get("parts_search_terms",[])+["TASKI swingo 755 B OEM part numbers 4122573 4130377 4122529","TASKI swingo 755 B vacuum motor 4123132 squeegee blade 4122528 4122529","TASKI swingo 755 B brush drive 4122899 4123169 pump 24V"]))
p=next(x for x in parts["models"] if x.get("machine_id")=="taski-swingo-755")
records=[
("4122573","Zespół panelu sterowania","HANDLE; 755B; pozycja 101"),
("4122731","Sworzeń","HANDLE; 755B"),
("4122575","Mieszek","HANDLE; 755B"),
("4122732","Sworzeń blokujący z zębami","HANDLE; 755B"),
("4122733","Sprężyna naciskowa","HANDLE; 755B"),
("4122734","Dźwignia","HANDLE; 755B"),
("4122641","Wkręt Delta PT Torx 40×16","HANDLE; 755B; element powtarzalny"),
("4124476","Mikroprzełącznik","HANDLE; 755B"),
("4128145","Taśma przewodowa 6-pin","HANDLE; 755B"),
("4122667","Osłona przeciwbryzgowa","HANDLE; 755B"),
("4122792","Wspornik","HANDLE; 755B"),
("4007150","Nakrętka sześciokątna M3","HANDLE; 755B"),
("4042400","Podkładka 3,2/7×0,5","HANDLE; 755B"),
("4067140","Śruba M3×16","HANDLE; 755B"),
("4122665","Zaczep","HANDLE; 755B"),
("4122664","Płaska sprężyna","HANDLE; 755B"),
("4021120","Mikroprzełącznik","HANDLE; 755B"),
("4122666","Kątownik","HANDLE; 755B"),
("4122791","Podpora","HANDLE; 755B"),
("4122618","Uchwyt","HANDLE; 755B"),
("4122619","Pokrywa","HANDLE; 755B"),
("4127397","Pokrywa","HANDLE; 755B"),
("4123116","Pokrywa","HANDLE; 755B"),
("4124985","Pokrywa","HANDLE; 755B"),
("4129049","Zestaw elektroniki","UPPER PART; wariant Power"),
("4128172","Pokrywa zbiornika","UPPER PART; 755B"),
("4123132","Silnik ssący 24V 491W 17,4A","UPPER PART; 755B"),
("4122552","Filtr","UPPER PART; 755B"),
("4122553","Pływak kompletny","UPPER PART; 755B"),
("4122621","Uszczelka","UPPER PART; 755B"),
("4126807","Płyta ssawy kompletna","UPPER PART; 755B"),
("4128230","Ramię wahliwe","SQUEEGEE LOWERING; 755B"),
("4128232","Sworzeń 8×56,6","SQUEEGEE LOWERING; 755B"),
("4128598","Łożysko ślizgowe 28/32/42×14","SQUEEGEE LOWERING; 755B"),
("4128743","Sprężyna naciskowa","SQUEEGEE LOWERING; 755B"),
("4128235","Ramię wahliwe","SQUEEGEE LOWERING; 755B"),
("4128597","Sprężyna naciągowa","SQUEEGEE LOWERING; 755B"),
("4130377","Ssawa kompletna","SQUEEGEE; 755B"),
("4122783","Rolka 109","SQUEEGEE; 755B"),
("4129465","Pokrętło gwiazdowe M10","SQUEEGEE; 755B"),
("4127629","Koło 64/24 kompletne","SQUEEGEE; 755B"),
("4130313","Korpus ssawy","SQUEEGEE; 755B"),
("4122529","Guma ssawy 56/4×750","SQUEEGEE; 755B; wariant wg katalogu"),
("4122528","Guma ssawy 56/3×712","SQUEEGEE; 755B; wariant wg katalogu"),
("4128657","Kółko podporowe kompletne 50/20","SQUEEGEE; 755B"),
("4122633","Podwozie","LOWER PART; 755B"),
("4127101","Kółko skrętne kompletne 100/43","LOWER PART; 755B"),
("4122940","Tacka akumulatorów","LOWER PART; 755B"),
("4131747","Ładowarka 24V 13A CL1 100–240V","LOWER PART; wariant BMS"),
("4130986","Zestaw elektroniki","LOWER PART; 755B"),
("4123154","Koło napędowe 200/45,5 zielone","DRIVE/WHEEL; 755B"),
("4133581","Zespół napędu kompletny","DRIVE/WHEEL; 755B"),
("4123099","Oś kompletna","DRIVE/WHEEL; 755B"),
("4123190","Zestaw szczotek węglowych","DRIVE/WHEEL; 755B"),
("4124267","Płyta podstawy szczotki","BRUSH DRIVE; 755B"),
("4122594","Pas wielorowkowy 6 EPJ 508","BRUSH DRIVE; 755B"),
("4122595","Pas wielorowkowy 11 EPJ 675","BRUSH DRIVE; 755B"),
("4123169","Pompa 24V 25W","BRUSH DRIVE; 755B"),
("4126095","Uchwyt kompletny","BRUSH DRIVE; 755B"),
("4128714","Zestaw zbiornika","TANK; pozycja wskazana jako swingo 755"),
("4130739","Silnik 24V 750W 40A","TANK/BRUSH DRIVE; 755B"),
("4126924","Zawór elektromagnetyczny 24V","TUBES/VALVES/FILTERS; 755B"),
("4130411","Filtr kompletny","TUBES/VALVES/FILTERS; 755B"),
("4066380","Zawór zwrotny","TUBES/VALVES/FILTERS; 755B")
]
p.setdefault("verified_oem_parts",[])
known={x.get("part_number") for x in p["verified_oem_parts"]}
for no,name,detail in records:
 if no not in known:
  p["verified_oem_parts"].append({"part_number":no,"name":name,"variant":"TASKI swingo 755 B; "+detail,"source_url":manual,"fitment_status":"catalog-listed; verify Eco/Power variant and serial range"})
p["source_status"]="Diversey-branded TASKI swingo 755 B OEM spare-parts list V3.07/2023 hosted by third party; part applicability retained from source notes; verify machine variant and serial range"
s=next(x for x in sch["models"] if x.get("catalog_identity")=="taski-swingo-755")
s["official_document_urls"]=list(dict.fromkeys(s.get("official_document_urls",[])+[manual,official]))
s["source_notes"]="Exploded parts groups Handle, Upper part, Squeegee lowering mechanism, Squeegee, Lower part, Drive/Wheel, Tool lowering, Brush drive, Tank/Brush drive, Tubes/Valves/Filters; OEM-branded V3.07/2023 copy hosted by third party. Applicability by 755B/Power/Eco and serial range must be checked."
for obj in (exp,parts,sch): obj["dataset_version"]="2026-12-07-alpha-3.64"
for path,obj in ((exp_path,exp),(parts_path,parts),(sch_path,sch)):
 write(path,obj); write(assets/path.name,obj)
ids=[re.sub(r"[^a-z0-9]+","-",x["brand"].lower()+" "+x["model"].lower()).strip("-") for x in read(data/"numatic_models.json")["models"]+exp["models"]]
assert len(ids)==len(set(ids))==201
assert [x["machine_id"] for x in parts["models"]]==ids
assert [x["catalog_identity"] for x in sch["models"]]==ids
bp=app/"app/build.gradle.kts"; b=bp.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*\d+","versionCode = 95",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.64.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.64: version metadata not found")
bp.write_text(b,encoding="utf-8")
print(f"ALFA 3.64 applied: TASKI swingo 755 B exploded parts list indexed; {len(records)} OEM part rows considered, {len(p['verified_oem_parts'])} unique catalog part numbers retained; model ordering and assets synchronized; version 95.")
