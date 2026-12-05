from pathlib import Path
import json,re,sys

repo=Path(sys.argv[1]); app=Path(sys.argv[2])
catalog=repo/"data/expanded_manufacturer_models.json"
data=json.loads(catalog.read_text(encoding="utf-8"))
models=data["models"]
known={(x["brand"].lower(),re.sub(r"[^a-z0-9]","",x["model"].lower())) for x in models}
records=[
 {"brand":"Nilfisk","model":"SC550 Series","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["SC550","50000670","50000671","50000672","50000673"],"official_source_url":"https://www.nilfisk.com/media/xsgjx4kv/sc550-instructions-for-use.pdf","official_document_urls":["https://www.nilfisk.com/media/xsgjx4kv/sc550-instructions-for-use.pdf","https://www.nilfisk.com/media/ohao1yzh/uki-nilfisk-product-catalogue-2024.pdf"],"document_ids":["55944900 (09.2024)"],"notes":"Modele katalogowe 50000670–50000673; wariant potwierdzić na tabliczce znamionowej."},
 {"brand":"Tennant","model":"T191","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["T191","9021374","LPTE00701","LPTE00702"],"official_source_url":"https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/PLDC04475.pdf","official_document_urls":["https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/PLDC04475.pdf","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021581.pdf","https://www.tennantco.com/en_eu/online-parts-catalog.html"],"document_ids":["PLDC04475 Rev.03 (01-2022)","9021983 Rev.00 (02-2022) – Parts Manual, corded EU/UK","9021581 – Parts Manual, battery model"],"notes":"Numery 9021374, LPTE00701 i LPTE00702 to oznaczenia konfiguracji maszyny, nie numery części zamiennych."},
 {"brand":"Tennant","model":"T300","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["T300","T300e"],"official_source_url":"https://www.tennantco.com/en_eu/1/machines/scrubbers/product.t300.walk-behind-floor-scrubber.m-t300.html","official_document_urls":["https://www.tennantco.com/en_eu/1/machines/scrubbers/product.t300.walk-behind-floor-scrubber.m-t300.html","https://www.tennantco.com/en_eu/online-parts-catalog.html"],"document_ids":["T300 / T300e Parts Manual Europe (S/N 00001 - )"],"notes":"T300 i T300e mają różne konfiguracje; przed doborem części potwierdzić wariant i numer seryjny."},
 {"brand":"Tennant","model":"T500","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["T500"],"official_source_url":"https://www.tennantco.com/en_gb/1/machines/scrubbers/product.t500.walk-behind-floor-scrubber-dryer.M-T500.html","official_document_urls":["https://www.tennantco.com/en_gb/1/machines/scrubbers/product.t500.walk-behind-floor-scrubber-dryer.M-T500.html","https://www.tennantco.com/en_eu/online-parts-catalog.html"],"document_ids":["T500 Parts Manual Europe (S/N 00001 - )"],"notes":"Dostępne warianty głowic i wyposażenia; zgodność części wymaga numeru seryjnego."},
 {"brand":"Tennant","model":"T600","type":"Szorowarka prowadzona","product_type":"Walk-Behind","aliases":["T600","T600e"],"official_source_url":"https://www.tennantco.com/en_eu/1/machines/scrubbers/product.t600---t600e.walk-behind-floor-scrubbers.m-t600.html","official_document_urls":["https://www.tennantco.com/en_eu/1/machines/scrubbers/product.t600---t600e.walk-behind-floor-scrubbers.m-t600.html","https://www.tennantco.com/en_eu/online-parts-catalog.html"],"document_ids":["T600e / T600 Parts Manual Europe (S/N 00001 - )"],"notes":"T600/T600e: dobrać dokumentację do wersji i numeru seryjnego."}
]
views=["front","side","rear","controls","nameplate","brush-deck","squeegee","tank","service-panel"]
for x in records:
 key=x["brand"]+" "+x["model"]
 ident=(x["brand"].lower(),re.sub(r"[^a-z0-9]","",x["model"].lower()))
 existing=next((m for m in models if (m["brand"].lower(),re.sub(r"[^a-z0-9]","",m["model"].lower()))==ident),None)
 x["visual_search_terms"]=[key+" floor scrubber manufacturer product photo",key+" floor cleaning machine"," ".join([key,"walk behind scrubber dryer"])]
 x["reference_image_queries"]=[{"view":v,"query":key+" official machine photo "+v+" view"} for v in views]
 x["schematic_search_terms"]=[key+" official parts manual exploded view",key+" official wiring diagram service manual",key+" manufacturer technical drawings"]
 x["parts_search_terms"]=[key+" official OEM spare parts catalog",key+" squeegee brush filter hose replacement parts"]
 x["technical_document_search"]=key+" official operator manual parts manual exploded diagram wiring schematic"
 x["catalog_identity"]=re.sub(r"[^a-z0-9]+","-",key.lower()).strip("-")
 x["data_status"]="Model potwierdzony w dokumentacji producenta; numery części wymagają potwierdzenia w katalogu dla numeru seryjnego."
 if existing is not None:
  existing.update(x)
 else:
  models.append(x); known.add(ident)
data["dataset_version"]="2026-12-05-alpha-3.30"
data["description"]=data.get("description","")+" Rozszerzenie ALFA 3.30 dodaje rekordy modeli z linkami do dokumentacji OEM; same zapytania wizualne nie są zdjęciami treningowymi."
catalog.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
assets=app/"app/src/main/assets"; assets.mkdir(parents=True,exist_ok=True)
(assets/catalog.name).write_text(catalog.read_text(encoding="utf-8"),encoding="utf-8")
# T191 corded OEM recommended consumables and service parts, transcribed from Tennant parts manual 9021983.
t191_url="https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"
t191_parts=[
 ("SPPV02665","Zespół szczotki tarczowej 45 cm PYP – standard","Szczotka"),
 ("SPPV02669","Zespół szczotki tarczowej 45 cm – miękkie włókno","Szczotka"),
 ("SPPV02671","Zespół uchwytu pada 45 cm","Uchwyt pada"),
 ("995629","Pad stripping 18 cali – brązowy","Pad"),
 ("995622","Pad szorujący 18 cali – niebieski","Pad"),
 ("995614","Pad polerski 18 cali – czerwony","Pad"),
 ("1215457","Pad polerski 18 cali – fioletowy","Pad"),
 ("MPVR05953","Guma ssawy przednia 660 mm – latex","Belka ssąca"),
 ("MPVR05954","Guma ssawy tylna 715 mm – latex","Belka ssąca"),
 ("KTRI02055","Zestaw gum ssawy T191 – PYU","Belka ssąca"),
 ("MPVR06537","Guma ssawy przednia 660 mm – Linatex","Belka ssąca"),
 ("MPVR06538","Guma ssawy tylna 715 mm – Linatex","Belka ssąca"),
 ("9018339","Silnik ssący 240 V","Silnik ssący"),
 ("PMVR01989","Elektrozawór wody 240 V","Układ wody"),
 ("MOM000259","Silnik szczotki 240 V","Napęd szczotki"),
 ("MECE00536","Płytka przekaźników 230 V","Elektronika"),
 ("9017750","Płytka wyświetlacza","Elektronika"),
 ("MEVR01938","Szczotka węglowa silnika ssącego","Silnik ssący"),
 ("MEVR02047","Bezpiecznik 8 A","Instalacja elektryczna"),
 ("MEVR02092","Bezpiecznik zwłoczny 4 A","Instalacja elektryczna"),
 ("MEVR04379","Bezpiecznik 3,15 A","Instalacja elektryczna"),
 ("TBFX00350","Wąż spustowy","Układ odpływowy"),
 ("9017721","Zacisk węża zbiornika odzysku","Zbiornik / przewody"),
 ("9017842","Zespół węża zbiornika odzysku","Zbiornik / przewody"),
 ("MPVR04088","Centralna blokada uchwytu pada","Uchwyt pada")
]
t191_json={"schema_version":1,"manufacturer":"Tennant","model":"T191","variant":"Corded EU/UK only","document_number":"9021983 Rev.00 (02-2022)","source_url":t191_url,"parts":[{"brand":"Tennant","model":"T191","number":num,"name":name,"assembly":assembly,"variant":"Corded EU/UK; confirm LPTE00701/LPTE00702 and serial number","verification_status":"Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","verification_source":t191_url} for num,name,assembly in t191_parts]}
t191_path=repo/"data/tennant_t191_corded_oem_parts.json"
t191_path.write_text(json.dumps(t191_json,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
assets=app/"app/src/main/assets"
(assets/t191_path.name).write_text(t191_path.read_text(encoding="utf-8"),encoding="utf-8")
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
source=main.read_text(encoding="utf-8")
part_anchor="private val numaticNuc244NxOemParts = listOf("
if source.count(part_anchor)!=1: raise SystemExit("T191 Kotlin part insertion point missing")
kotlin='''private val tennantT191OemParts = listOf(
'''+",\\n".join('    Part("Tennant","T191",'+json.dumps(num)+','+json.dumps(name,ensure_ascii=False)+',"Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM",'+json.dumps("Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny",ensure_ascii=False)+','+json.dumps(assembly,ensure_ascii=False)+',"Część zamienna OEM","Corded EU/UK","","",'+json.dumps(t191_url)+')' for num,name,assembly in t191_parts)+'''
)
private val tennantT191OemCompatibility = tennantT191OemParts.map { part ->
    CompatibilityEntity("tennant-t191-9021983-" + part.number, "tennant|t191", "tennant|" + part.number,
        "Corded EU/UK", "", "", part.assembly, "Potwierdzona w dokumentacji OEM",
        part.verificationSource, "T191 przewodowa; sprawdź LPTE00701/LPTE00702 i numer seryjny", "")
}

'''
source=source.replace(part_anchor,kotlin+part_anchor,1)
source=source.replace("dao.importPartsWithoutOverwrite((parts + numaticNuc244NxOemParts + nilfiskOemParts).map { it.toEntity() })",
                      "dao.importPartsWithoutOverwrite((parts + numaticNuc244NxOemParts + nilfiskOemParts + tennantT191OemParts).map { it.toEntity() })")
source=source.replace("dao.insertCompatibilityWithoutOverwrite(numaticNuc244NxOemCompatibility + nilfiskOemCompatibility)",
                      "dao.insertCompatibilityWithoutOverwrite(numaticNuc244NxOemCompatibility + nilfiskOemCompatibility + tennantT191OemCompatibility)")
main.write_text(source,encoding="utf-8")
build=app/"app/build.gradle.kts"; cfg=build.read_text(encoding="utf-8")
cfg,a=re.subn(r"versionCode\s*=\s*\d+","versionCode = 61",cfg,count=1)
cfg,b=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.30.0-alpha"',cfg,count=1)
if a!=1 or b!=1: raise SystemExit("Nie udało się podnieść wersji aplikacji")
build.write_text(cfg,encoding="utf-8")
print("ALFA 3.30: dodano "+str(len(records))+" rekordów OEM (łącznie "+str(len(models))+").")
