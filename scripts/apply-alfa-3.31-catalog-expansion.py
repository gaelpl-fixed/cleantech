from pathlib import Path
import json,re,sys

repo=Path(sys.argv[1]); app=Path(sys.argv[2])
catalog=repo/"data/expanded_manufacturer_models.json"
data=json.loads(catalog.read_text(encoding="utf-8")); models=data["models"]
def norm(s): return re.sub(r"[^a-z0-9]","",s.lower())
views=["front","left-side","right-side","rear","controls","nameplate","brush-deck","squeegee","tank"]
records=[
 {"brand":"Nilfisk","model":"SC100","type":"Szorowarka pionowa prowadzona","product_type":"Walk-Behind","aliases":["SC100","SC 100"],"official_source_url":"https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf","official_document_urls":["https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf","https://www.nilfisk.com/pl-pl/produkty-profesjonalne/serwis/filmy-instruktazowe/"],"document_ids":["Nilfisk Product Catalogue 2024"],"notes":"Dane katalogowe; przed zamówieniem części potwierdzić wariant i numer seryjny."},
 {"brand":"Nilfisk","model":"SC250","type":"Mikroautomat szorująco-zbierający","product_type":"Walk-Behind","aliases":["SC250"],"official_source_url":"https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf","official_document_urls":["https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf","https://www.nilfisk.com/pl-pl/produkty-profesjonalne/serwis/filmy-instruktazowe/"],"document_ids":["Nilfisk Product Catalogue 2024","Nilfisk SC250 service videos"],"notes":"W katalogu producenta występują różne numery baterii; nie mieszać wariantów."},
 {"brand":"Nilfisk","model":"SC351","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["SC351"],"official_source_url":"https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf","official_document_urls":["https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf","https://www.nilfisk.com/pl-pl/produkty-profesjonalne/serwis/filmy-instruktazowe/"],"document_ids":["Nilfisk Product Catalogue 2024","Nilfisk SC351 service videos"],"notes":"Warianty akumulatorów AGM/spiralcell mają odrębne numery OEM."},
 {"brand":"Nilfisk","model":"SC370","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["SC370"],"official_source_url":"https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf","official_document_urls":["https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf","https://www.nilfisk.com/pl-pl/produkty-profesjonalne/serwis/filmy-instruktazowe/"],"document_ids":["Nilfisk Product Catalogue 2024","Nilfisk SC370 service videos"],"notes":"Dobrać akumulator według konfiguracji i numeru seryjnego."},
 {"brand":"Nilfisk","model":"SC401","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["SC401","SC401B","SC401BD","SC401E"],"official_source_url":"https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf","official_document_urls":["https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf","https://www.nilfisk.com/pl-pl/produkty-profesjonalne/serwis/filmy-instruktazowe/"],"document_ids":["Nilfisk Product Catalogue 2024","Nilfisk SC401 service videos"],"notes":"Oznaczenia B/BD/E oznaczają odmienne konfiguracje; sprawdź napęd i źródło zasilania."},
 {"brand":"Nilfisk","model":"SC430","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["SC430"],"official_source_url":"https://backoffice.nilfisk.com/media/llaha2qf/uk-4610-mini-catalogue.pdf","official_document_urls":["https://backoffice.nilfisk.com/media/llaha2qf/uk-4610-mini-catalogue.pdf","https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf"],"document_ids":["Nilfisk Mini Catalogue 2023"],"notes":"Weryfikuj szerokość głowicy i wariant szczotki."},
 {"brand":"Nilfisk","model":"SC450B","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["SC450B","SC450"],"official_source_url":"https://backoffice.nilfisk.com/media/llaha2qf/uk-4610-mini-catalogue.pdf","official_document_urls":["https://backoffice.nilfisk.com/media/llaha2qf/uk-4610-mini-catalogue.pdf","https://www.nilfisk.com/pl-pl/produkty-profesjonalne/serwis/filmy-instruktazowe/"],"document_ids":["Nilfisk Mini Catalogue 2023","Nilfisk SC450 service videos"],"notes":"Nie utożsamiać wszystkich odmian SC450; potwierdzić wariant."},
 {"brand":"Nilfisk","model":"SC500","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["SC500","SC500 53B"],"official_source_url":"https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf","official_document_urls":["https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf","https://www.nilfisk.com/pl-pl/produkty-profesjonalne/serwis/filmy-instruktazowe/"],"document_ids":["Nilfisk Product Catalogue 2024","Nilfisk SC500 service videos"],"notes":"Głowice i konfiguracje 53/61 cm wymagają osobnego doboru części."},
 {"brand":"Nilfisk","model":"SC530","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["SC530"],"official_source_url":"https://backoffice.nilfisk.com/media/llaha2qf/uk-4610-mini-catalogue.pdf","official_document_urls":["https://backoffice.nilfisk.com/media/llaha2qf/uk-4610-mini-catalogue.pdf","https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf"],"document_ids":["Nilfisk Mini Catalogue 2023","Nilfisk Product Catalogue 2024"],"notes":"Potwierdzić typ głowicy 530/508 mm i numer seryjny."},
 {"brand":"TASKI","model":"swingo 455","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["455B","455E","swingo 455 B","swingo 455 E","7518366","7518368","7518535"],"official_source_url":"https://taski.com/pl/taski-products/swingo-455/","official_document_urls":["https://taski.com/pl/taski-products/swingo-455/","https://taski.com/wp-content/uploads/2020/12/swingo-455-Information-Sheet.pdf"],"document_ids":["swingo 455 Information Sheet","User manual swingo 455B"],"notes":"Warianty B/BMS/E/Li-Ion; SKU 7518366, 7518368, 7518535. Części zależą od wariantu."},
 {"brand":"TASKI","model":"swingo 1255","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["1255B","1255E","swingo 1255 B","swingo 1255 E"],"official_source_url":"https://nam.taski.com/pl/taski-products/swingo-1255/","official_document_urls":["https://nam.taski.com/pl/taski-products/swingo-1255/"],"document_ids":["swingo 1255 Information Sheet","User manual swingo 1255B/E"],"notes":"Warianty E i B różnią się układem szczotek, zbiornikami i napędem; weryfikuj tabliczkę."},
 {"brand":"Numatic","model":"TBL3045","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["TBL 3045","TBL3045N"],"official_source_url":"https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","official_document_urls":["https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","https://cdn.numatic.com/wp-content/uploads/Full-Range-Global-Catalogue.pdf"],"document_ids":["Numatic Full Range Global Catalogue"],"notes":"Wersje i liczba akumulatorów mogą się różnić; dobór po numerze seryjnym."},
 {"brand":"Numatic","model":"TBL4045","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["TBL 4045","TBL4045 1 battery","TBL4045 2 battery"],"official_source_url":"https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","official_document_urls":["https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","https://cdn.numatic.com/wp-content/uploads/Full-Range-Global-Catalogue.pdf"],"document_ids":["Numatic Full Range Global Catalogue"],"notes":"Producent wymienia warianty z jedną i dwiema bateriami; sprawdź konfigurację."},
 {"brand":"Numatic","model":"TBL4055","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["TBL 4055","TBL4055T"],"official_source_url":"https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","official_document_urls":["https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","https://cdn.numatic.com/wp-content/uploads/Full-Range-Global-Catalogue.pdf"],"document_ids":["Numatic Full Range Global Catalogue"],"notes":"Warianty T i standard mają różne konfiguracje głowicy; potwierdzić tabliczkę."},
 {"brand":"Numatic","model":"TT4045","type":"Szorowarka prowadzona przewodowa","product_type":"Walk-Behind","aliases":["TT 4045"],"official_source_url":"https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","official_document_urls":["https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","https://cdn.numatic.com/wp-content/uploads/Full-Range-Global-Catalogue.pdf"],"document_ids":["Numatic Full Range Global Catalogue"],"notes":"Wersja przewodowa; części dobierać według rewizji i numeru seryjnego."},
 {"brand":"Numatic","model":"TT4055","type":"Szorowarka prowadzona przewodowa","product_type":"Walk-Behind","aliases":["TT 4055"],"official_source_url":"https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","official_document_urls":["https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/","https://cdn.numatic.com/wp-content/uploads/Full-Range-Global-Catalogue.pdf"],"document_ids":["Numatic Full Range Global Catalogue"],"notes":"Wersja przewodowa; potwierdzić wariant szczotki i ssawy."}
]
for x in records:
 key=x["brand"]+" "+x["model"]
 x["visual_search_terms"]=[key+" official floor scrubber product photo",key+" scrubber dryer manufacturer",'"' + key + '" floor cleaning machine']
 x["reference_image_queries"]=[{"view":v,"query":key+" official manufacturer photo "+v+" view"} for v in views]
 x["schematic_search_terms"]=[key+" official parts manual exploded diagram",key+" service manual wiring diagram OEM",key+" manufacturer technical drawings parts list"]
 x["parts_search_terms"]=[key+" official OEM spare parts catalog",key+" brush pad squeegee filter hose spare parts"]
 x["technical_document_search"]=key+" official operator manual parts manual exploded view wiring schematic"
 x["catalog_identity"]=norm(key)
 x["data_status"]="Model potwierdzony w katalogu/serwisie producenta; numery części wymagają weryfikacji według wariantu i numeru seryjnego."
 ident=(norm(x["brand"]),norm(x["model"]))
 existing=next((m for m in models if (norm(m["brand"]),norm(m["model"]))==ident),None)
 if existing: existing.update(x)
 else: models.append(x)
data["dataset_version"]="2026-12-05-alpha-3.31"
data["description"]=data.get("description","")+" ALFA 3.31: rozszerzenie indeksu modeli Nilfisk, TASKI i Numatic; wpisy zapytań wizualnych są metadanymi wyszukiwania, nie lokalnymi zdjęciami."
catalog.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
assets=app/"app/src/main/assets"; assets.mkdir(parents=True,exist_ok=True)
(assets/catalog.name).write_text(catalog.read_text(encoding="utf-8"),encoding="utf-8")

# TASKI swingo 455 accessories explicitly listed in the manufacturer's technical sheet.
taski_url="https://taski.com/wp-content/uploads/2020/12/swingo-455-Information-Sheet.pdf"
parts=[
 ("7510829","Uchwyt pada 43 cm, mocowanie harpoon","Uchwyt pada"),
 ("8504750","Szczotka szorująca standard 43 cm","Szczotka"),
 ("8504800","Szczotka do betonu mytego 43 cm","Szczotka"),
 ("8504780","Szczotka abrazyjna 43 cm","Szczotka")
]
part_data={"schema_version":1,"manufacturer":"TASKI","model":"swingo 455","variants":["455 B","455 B BMS","455 E"],"source_url":taski_url,"parts":[{"brand":"TASKI","model":"swingo 455","number":n,"name":name,"assembly":assembly,"variant":"sprawdzić typ maszyny i kompatybilność SKU","verification_status":"Wymieniona jako accessory/additional part w oficjalnej karcie TASKI swingo 455","verification_source":taski_url} for n,name,assembly in parts]}
p=repo/"data/taski_swingo_455_oem_parts.json"; p.write_text(json.dumps(part_data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
(assets/p.name).write_text(p.read_text(encoding="utf-8"),encoding="utf-8")
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
source=main.read_text(encoding="utf-8")
anchor="private val tennantT191OemParts = listOf("
if source.count(anchor)!=1: raise SystemExit("TASKI insertion point missing")
kotlin="private val taskiSwingo455OemParts = listOf(\n"+",\n".join(
 '    Part("TASKI","swingo 455",'+json.dumps(n)+','+json.dumps(name,ensure_ascii=False)+',"Wymieniona jako accessory/additional part w oficjalnej karcie TASKI swingo 455","Część OEM",'+json.dumps("Sprawdź wariant 455 B/BMS/E i SKU",ensure_ascii=False)+','+json.dumps(assembly,ensure_ascii=False)+',"Akcesorium/część OEM","455 B/BMS/E","","",'+json.dumps(taski_url)+')' for n,name,assembly in parts)+"\n)\nprivate val taskiSwingo455OemCompatibility = taskiSwingo455OemParts.map { part ->\n    CompatibilityEntity(\"taski-swingo455-\" + part.number, \"taski|swingo 455\", \"taski|\" + part.number,\n        \"455 B/BMS/E\", \"\", \"\", part.assembly, \"Wymieniona w karcie producenta\",\n        part.verificationSource, \"Zweryfikuj SKU i wariant urządzenia\", \"\")\n}\n\n"
source=source.replace(anchor,kotlin+anchor,1)
source=source.replace("parts + numaticNuc244NxOemParts + nilfiskOemParts + tennantT191OemParts","parts + numaticNuc244NxOemParts + nilfiskOemParts + tennantT191OemParts + taskiSwingo455OemParts")
source=source.replace("numaticNuc244NxOemCompatibility + nilfiskOemCompatibility + tennantT191OemCompatibility","numaticNuc244NxOemCompatibility + nilfiskOemCompatibility + tennantT191OemCompatibility + taskiSwingo455OemCompatibility")
main.write_text(source,encoding="utf-8")
build=app/"app/build.gradle.kts"; cfg=build.read_text(encoding="utf-8")
cfg,a=re.subn(r"versionCode\s*=\s*\d+","versionCode = 62",cfg,count=1)
cfg,b=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.31.0-alpha"',cfg,count=1)
if a!=1 or b!=1: raise SystemExit("Nie udało się ustawić wersji 3.31")
build.write_text(cfg,encoding="utf-8")
print("ALFA 3.31: dodano/uzupełniono "+str(len(records))+" modeli OEM; 4 części TASKI swingo 455.")
