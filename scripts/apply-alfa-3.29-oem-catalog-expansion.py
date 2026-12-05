from pathlib import Path
import json,re,sys

repo=Path(sys.argv[1]); app=Path(sys.argv[2])
np=repo/"data/numatic_models.json"; ep=repo/"data/expanded_manufacturer_models.json"
n=json.loads(np.read_text(encoding="utf-8")); e=json.loads(ep.read_text(encoding="utf-8"))
numatic_add=[
("220NX 100","Kompaktowa szorowarka prowadzona","Compact Scrubber Dryers","https://numatic.com/our-products/floorcare/compact-scrubber-dryers/"),
("TTB3045NX-R","Szorowarka prowadzona","Walk-Behind Scrubber Dryers","https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/"),
("TBL4055T","Szorowarka prowadzona","Walk-Behind Scrubber Dryers","https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/"),
("TBL6055T","Szorowarka prowadzona","Walk-Behind Scrubber Dryers","https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/"),
("TT4045","Szorowarka prowadzona","Walk-Behind Scrubber Dryers","https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/"),
("TT4055","Szorowarka prowadzona","Walk-Behind Scrubber Dryers","https://numatic.com/our-products/floorcare/walk-behind-scrubber-dryers/"),
("NUC 244NX-R","Szorowarka kompaktowa","Compact Scrubber Dryers","https://numaticsupport.com/nuc244nx/")]
other_add=[
("Hako","Scrubmaster B5","Szorowarka prowadzona","Walk-Behind","https://www.hako.com/en/products/cleaning-technology/scrubber-driers/overview"),
("Hako","Scrubmaster B8","Szorowarka prowadzona","Walk-Behind","https://www.hako.com/en/products/cleaning-technology/scrubber-driers/overview"),
("Hako","Scrubmaster B12","Szorowarka prowadzona","Walk-Behind","https://www.hako.com/en/products/cleaning-technology/scrubber-driers/overview"),
("Hako","Scrubmaster B25","Szorowarka prowadzona","Walk-Behind","https://www.hako.com/en/products/cleaning-technology/scrubber-driers/overview"),
("Hako","Scrubmaster B35","Szorowarka prowadzona","Walk-Behind","https://www.hako.com/en/products/cleaning-technology/scrubber-driers/overview"),
("Hako","Scrubmaster B50","Szorowarka prowadzona","Walk-Behind","https://www.hako.com/en/products/cleaning-technology/scrubber-driers/overview"),
("Hako","Scrubmaster B75 i","Szorowarka autonomiczna","Autonomous","https://www.hako.com/en/products/cleaning-technology/scrubber-driers/overview"),
("Hako","Scrubmaster B20 i","Szorowarka autonomiczna","Autonomous","https://www.hako.com/en/products/cleaning-technology/scrubber-driers/overview"),
("Hako","Scrubmaster B400 R","Szorowarka samojezdna","Ride-On","https://www.hako.com/en/products/cleaning-technology/scrubber-driers/overview"),
("Nilfisk","Dryft","Szorowarka kompaktowa","Walk-Behind","https://www.nilfisk.com/en-gb/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/"),
("Nilfisk","SC351","Szorowarka kompaktowa","Walk-Behind","https://www.nilfisk.com/en-gb/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/"),
("Nilfisk","SC370","Szorowarka prowadzona","Walk-Behind","https://www.nilfisk.com/en-gb/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/"),
("Nilfisk","SC401","Szorowarka prowadzona","Walk-Behind","https://www.nilfisk.com/en-gb/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/"),
("Nilfisk","SC530","Szorowarka prowadzona","Walk-Behind","https://www.nilfisk.com/en-gb/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/"),
("Nilfisk","SC650","Szorowarka prowadzona","Walk-Behind","https://www.nilfisk.com/en-gb/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/"),
("Nilfisk","SC1500","Szorowarka samojezdna","Ride-On","https://www.nilfisk.com/media/dyvb4ws1/range-poster-50x70-floorcare-jnhuolj.pdf"),
("Nilfisk","SC2000","Szorowarka samojezdna","Ride-On","https://www.nilfisk.com/media/dyvb4ws1/range-poster-50x70-floorcare-jnhuolj.pdf"),
("Nilfisk","SC4000","Szorowarka samojezdna","Ride-On","https://www.nilfisk.com/media/dyvb4ws1/range-poster-50x70-floorcare-jnhuolj.pdf"),
("Nilfisk","SC5000","Szorowarka samojezdna","Ride-On","https://www.nilfisk.com/media/dyvb4ws1/range-poster-50x70-floorcare-jnhuolj.pdf"),
("Tennant","T260","Szorowarka prowadzona","Walk-Behind","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/tennant-machine-group-photos/scrubber-product-comparison-en-noam.pdf"),
("Tennant","T290","Szorowarka prowadzona","Walk-Behind","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/tennant-machine-group-photos/scrubber-product-comparison-en-noam.pdf"),
("Tennant","T390","Szorowarka prowadzona","Walk-Behind","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/tennant-machine-group-photos/scrubber-product-comparison-en-noam.pdf"),
("Tennant","T391","Szorowarka prowadzona","Walk-Behind","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/tennant-machine-group-photos/scrubber-product-comparison-en-noam.pdf"),
("Tennant","T350","Szorowarka samojezdna / stand-on","Stand-On","https://www.tennantco.com/en_us/1/machines/scrubbers.html"),
("Tennant","T17","Szorowarka samojezdna","Ride-On","https://www.tennantco.com/en_us/1/machines/scrubbers.html"),
("Tennant","T20","Szorowarka samojezdna","Ride-On","https://www.tennantco.com/en_us/1/machines/scrubbers.html"),
("Kärcher","B 260 R I","Szorowarka samojezdna","Ride-On","https://www.kaercher.com/ie/en/professional/products/floor-scrubbers-scrubber-driers-c4428"),
("Kärcher","BD 50/55 W","Szorowarka prowadzona","Walk-Behind","https://www.kaercher.com/ie/en/professional/products/floor-scrubbers-scrubber-driers-c4428"),
("Kärcher","BD 50/70 R","Szorowarka samojezdna","Ride-On","https://www.kaercher.com/ie/en/professional/products/floor-scrubbers-scrubber-driers-c4428"),
("Nilfisk","SC800-71","Szorowarka prowadzona","Walk-Behind","https://www.nilfisk.com/en-gb/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/"),
("Nilfisk","SC800-86","Szorowarka prowadzona","Walk-Behind","https://www.nilfisk.com/en-gb/professional/products/floor-cleaning/scrubber-dryers/walk-behind-scrubber-and-dryers/")]
views={"front":"front three-quarter full machine view","side":"side profile full machine view","rear":"rear full machine view","controls":"operator controls and handle close up","nameplate":"rating plate model serial number close up","brush-deck":"brush deck underside close up","squeegee":"squeegee assembly close up","tank":"clean and recovery tank detail","service-panel":"service access panel detail"}
def enrich(x):
    key=x["brand"]+" "+x["model"]; q=x.setdefault("reference_image_queries",[])
    seen={v.get("view") for v in q if isinstance(v,dict)}
    for view,desc in views.items():
        if view not in seen:q.append({"view":view,"query":key+" floor cleaning machine "+desc})
    terms=x.setdefault("visual_search_terms",[])
    for term in (key+" floor cleaning machine",key+" scrubber dryer",key+" manufacturer product photo"):
        if term not in terms:terms.append(term)
    x["schematic_search_terms"]=list(dict.fromkeys(x.get("schematic_search_terms",[])+[key+" official exploded parts diagram",key+" wiring electrical schematic",key+" service manual technical drawing"]))
    x["parts_search_terms"]=list(dict.fromkeys(x.get("parts_search_terms",[])+[key+" genuine spare parts",key+" brushes pads squeegee blades filters",key+" OEM parts list"]))
    x["catalog_identity"]=re.sub(r"[^a-z0-9]+","-",key.lower()).strip("-")
    x["data_status"]="Model potwierdzony w katalogu/na stronie producenta; wariant i numer seryjny wymagają sprawdzenia."
ns={re.sub(r"[^a-z0-9]","",x["model"].lower()) for x in n["models"]}
for model,typ,rng,url in numatic_add:
    key=re.sub(r"[^a-z0-9]","",model.lower())
    if key in ns:continue
    x={"brand":"Numatic","model":model,"range":rng,"type":typ,"aliases":[model,model.replace(" ",""),model.replace("-"," ")] if model!="NUC 244NX-R" else ["NUC244NX-R","244NX-R"],"visual_search_terms":[],"reference_image_queries":[],"official_source_url":url}
    enrich(x);n["models"].append(x);ns.add(key)
es={(x["brand"].lower(),re.sub(r"[^a-z0-9]","",x["model"].lower())) for x in e["models"]}
for brand,model,typ,pt,url in other_add:
    key=(brand.lower(),re.sub(r"[^a-z0-9]","",model.lower()))
    if key in es:continue
    x={"brand":brand,"model":model,"type":typ,"product_type":pt,"aliases":[model,model.replace(" ","")],"visual_search_terms":[],"reference_image_queries":[],"technical_document_search":brand+" "+model+" official service manual parts list exploded diagram","official_source_url":url}
    enrich(x);e["models"].append(x);es.add(key)

# Exact OEM references transcribed from the 14-page Numatic Rev A15 exploded drawing.
pdf="https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"
base="NUC 244NX"; rev="NUC 244NX-R"; rc="244NX-RC"
raw=[
(1,"913829","Clean Water Tank Valves","Zbiornik / doprowadzenie wody",2,[base,rev,rc]),
(2,"913830","NUC244NX Squeegee Assembly","Belka ssąca",1,[base]),
(2,"918636","NUC244NX-R Squeegee Assembly","Belka ssąca",1,[rev]),
(3,"913831","Squeegee Wheel Set","Belka ssąca / koła",3,[base,rev,rc]),
(4,"913832","Squeegee Retaining Knob","Belka ssąca / mocowanie",2,[base,rev,rc]),
(5,"913842","NUC244NX Rear Cover Assembly","Obudowa",1,[base]),
(5,"918654","NUC244NX-R Rear Cover Assembly","Obudowa",1,[rev]),
(6,"913825","Clean Water Tank","Zbiornik czystej wody",1,[base,rev,rc]),
(7,"918074","Dual Hose Clip","Przewody / mocowanie",14,[base,rev,rc]),
(8,"913835","Ball Shut Off Assembly","Układ wody",1,[base,rev,rc]),
(9,"913837","Separator Assembly","Separator / zbiornik",1,[base,rev,rc]),
(10,"913838","NUC244NX Deck Buffer Kit","Głowica szczotek",1,[base]),
(11,"913839","NUC244NX Trim Glide","Głowica szczotek",2,[base]),
(11,"918656","NUC244NX-R Trim Glide","Głowica szczotek",2,[rev]),
(12,"913840","Port Filter Disc","Filtracja",5,[base,rev,rc]),
(13,"913841","Handle Protection Strip","Uchwyt",2,[base,rev,rc]),
(14,"913828","Replacement Hose","Przewody / układ ssący",15,[base,rev,rc]),
(15,"913843","NUC244NX Left Motor Cover Moulding","Obudowa silnika",1,[base]),
(15,"918646","NUC244NX-R Left Motor Cover Moulding","Obudowa silnika",1,[rev]),
(16,"913845","NUC244NX Right Motor Cover Moulding","Obudowa silnika",1,[base]),
(16,"918647","NUC244NX-R Right Motor Cover Moulding","Obudowa silnika",1,[rev]),
(17,"913846","Hose Cuff","Przewody / układ ssący",1,[base,rev,rc]),
(18,"913827","NUC244NX Waste Water Tank Kit","Zbiornik brudnej wody",1,[base]),
(18,"918637","NUC244NX-R Waste Water Tank Kit","Zbiornik brudnej wody",1,[rev]),
(19,"914004","Rear Wheel Kit","Koła / transport",2,[base,rev,rc]),
(20,"913990","Brush motor Kit (Left or Right)","Napęd szczotek",1,[base,rev,rc]),
(21,"918060","Tank Lock Clip","Zbiornik / mocowanie",1,[base,rev,rc]),
(22,"918064","Hose End Clip","Przewody / mocowanie",16,[base,rev,rc]),
(23,"913992","VAC Motor Kit","Silnik ssący",1,[base,rev,rc]),
(24,"913994","Solenoid Kit (Left or Right)","Układ wody / elektrozawór",1,[base,rev,rc]),
(25,"913996","Handle VAC/Water Switch Kit","Uchwyt / sterowanie",1,[base,rev,rc]),
(26,"913998","Handle Safety Switch Kit","Uchwyt / sterowanie",1,[base,rev,rc]),
(27,"914000","NUC244NX Deck Wing Kit","Głowica szczotek",1,[base]),
(27,"918638","NUC244NX-R Deck Wing Kit","Głowica szczotek",1,[rev]),
(28,"914006","NUC244NX Handle PCB Kit","Elektronika / uchwyt",1,[base]),
(28,"918639","NUC244NX-R Handle PCB Kit","Elektronika / uchwyt",1,[rev]),
(29,"914008","Battery/Control PCB Kit","Elektronika / sterowanie",1,[base,rev,rc]),
(30,"914010","Tap Assembly Kit","Układ wody / zawór",1,[base,rev,rc]),
(31,"914002","NUC244NX Center Cover Moulding","Obudowa",1,[base]),
(31,"9187658","NUC244NX-R Center Cover Moulding","Obudowa",1,[rev]),
(32,"914144","NUC244NX Floor Tool Trap Moulding Kit","Belka ssąca / mocowanie",1,[base]),
(32,"918648","NUC244NX-R Floor Tool Trap Moulding Kit","Belka ssąca / mocowanie",1,[rev]),
(33,"914143","Floor Tool Trap Clip","Belka ssąca / mocowanie",1,[base,rev,rc]),
(34,"914145","Floor Tool End Caps (Left or Right)","Belka ssąca",1,[base,rev,rc]),
(35,"913810","Blade Set (Front & Rear)","Gumy zbieraka",1,[base,rev,rc]),
(36,"914741","Gasket Seal","Uszczelnienia",4,[base,rev,rc]),
(37,"915857","Floor Tool Snap Plate","Belka ssąca / mocowanie",29,[base,rev,rc]),
(38,"914445","NUC244NX Handle Front Cover Moulding","Uchwyt / obudowa",1,[base]),
(38,"918640","NUC244NX-R Handle Front Cover Moulding","Uchwyt / obudowa",1,[rev]),
(39,"914457","NUC244NX Handle Grip and Trigger Kit","Uchwyt / sterowanie",1,[base]),
(39,"918641","NUC244NX-R Handle Grip and Trigger Kit","Uchwyt / sterowanie",1,[rev]),
(40,"914447","Handle Adjust and Release Control Kit","Uchwyt / regulacja",1,[base,rev,rc]),
(41,"914444","NUC244NX Grill Moulding Kit","Obudowa / wentylacja",1,[base]),
(41,"918649","NUC244NX-R Grill Moulding Kit","Obudowa / wentylacja",1,[rev]),
(42,"914455","NUC244NX Motor Vent Cover Kit","Obudowa silnika",2,[base]),
(42,"918650","NUC244NX-R Motor Vent Cover Kit","Obudowa silnika",2,[rev]),
(43,"914452","NUC244NX Replacement Tube Clip Kit","Przewody / mocowanie",4,[base]),
(43,"918651","NUC244NX-R Replacement Tube Clip Kit","Przewody / mocowanie",4,[rev]),
(44,"914463","Handle Tube Kit","Uchwyt",1,[base,rev,rc]),
(45,"914449","Motor Controller Right Kit","Elektronika / sterowanie",1,[base,rev,rc]),
(46,"914451","Motor Controller Left Kit","Elektronika / sterowanie",1,[base,rev,rc]),
(47,"914443","NUC244NX Floor Tool Bracket Kit","Belka ssąca / mocowanie",1,[base]),
(47,"918642","NUC244NX-R Floor Tool Bracket Kit","Belka ssąca / mocowanie",1,[rev]),
(48,"915562","NUC244NX Water Tank Support Kit","Zbiornik / mocowanie",1,[base]),
(48,"918652","NUC244NX-R Water Tank Support Kit","Zbiornik / mocowanie",1,[rev]),
(49,"915563","Clean Water Tank Cap Kit","Zbiornik czystej wody",1,[base,rev,rc]),
(50,"915585","Floor Tool Latching Kit","Belka ssąca / mocowanie",2,[base,rev,rc]),
(51,"915564","Drive Board Padlock Clip with Clip Centre Moulding Kit","Głowica szczotek / mocowanie",1,[base,rev,rc]),
(52,"915575","Pitch Latch Kit","Głowica szczotek / regulacja",1,[base,rev,rc]),
(53,"918070","Update Pitch Latch Kit (55mm Version)","Głowica szczotek / regulacja",1,[base,rev,rc]),
(54,"919151","Update Pitch Latch Kit (126mm Version)","Głowica szczotek / regulacja",1,[base,rev,rc]),
(55,"915576","NUC244NX Battery and Base Support Moulding Kit","Podstawa / akumulator",1,[base]),
(55,"918653","NUC244NX-R Battery and Base Support Moulding Kit","Podstawa / akumulator",1,[rev]),
(56,"915577","Snap Action Switch Kit","Sterowanie",2,[base,rev,rc]),
(57,"915735","O-Ring Kit","Uszczelnienia",1,[base,rev,rc]),
(58,"915109","Red Colour Coding Kit","Oznaczenia kolorystyczne",1,[base,rev,rc]),
(59,"915110","Blue Colour Coding Kit","Oznaczenia kolorystyczne",1,[base,rev,rc]),
(60,"915111","Green Colour Coding Kit","Oznaczenia kolorystyczne",1,[base,rev,rc]),
(61,"915112","Yellow Colour Coding Kit","Oznaczenia kolorystyczne",1,[base,rev,rc]),
(62,"916038","NUC244NX Maintenance Kit","Zestaw serwisowy",1,[base]),
(63,"916046","NUC244 Maintenance Kit (McDonalds)","Zestaw serwisowy",1,[base])]
parts=[]
for pos,num,name,assembly,qty,models in raw:
    parts.append({"brand":"Numatic","model":" / ".join(models),"number":num,"name":name,"item_number":pos,"quantity":qty,"assembly":assembly,"machine_models":models,"verification_status":"Potwierdzona w rysunku OEM Rev A15","verification_source":pdf,"note":"Pozycja "+str(pos)+" z rysunku OEM Rev A15; ilość katalogowa: "+str(qty)+". Sprawdź wariant i numer seryjny przed zamówieniem."})
parts_path=repo/"data/numatic_nuc244nx_oem_parts.json"
parts_path.write_text(json.dumps({"schema_version":1,"manufacturer":"Numatic","source_revision":"A15","source_url":pdf,"models":[base,rev,rc],"parts":parts},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# Nilfisk parts taken from the manufacturer's 2024 product catalogue.
nilfisk_pdf="https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf"
nilfisk_parts=[
 {"brand":"Nilfisk","model":"SC800-71","number":"56112330","name":"Zestaw gum ssawy SC800-71","machine_models":["SC800-71"],"assembly":"Belka ssąca","variant":"71","verification_status":"Potwierdzona w katalogu OEM Nilfisk 2024","verification_source":nilfisk_pdf},
 {"brand":"Nilfisk","model":"SC800-86","number":"56112333","name":"Zestaw gum ssawy SC800-86","machine_models":["SC800-86"],"assembly":"Belka ssąca","variant":"86","verification_status":"Potwierdzona w katalogu OEM Nilfisk 2024","verification_source":nilfisk_pdf},
 {"brand":"Nilfisk","model":"SC800-71 / SC800-86","number":"56112355","name":"Wąż napełniający","machine_models":["SC800-71","SC800-86"],"assembly":"Napełnianie zbiornika","variant":"71 / 86","verification_status":"Potwierdzona w katalogu OEM Nilfisk 2024","verification_source":nilfisk_pdf}
]
nilfisk_path=repo/"data/nilfisk_oem_parts.json"
nilfisk_path.write_text(json.dumps({"schema_version":1,"manufacturer":"Nilfisk","source_year":2024,"source_url":nilfisk_pdf,"parts":nilfisk_parts},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
for x in n["models"]:
    if x["model"] in (base,rev,rc,"NUC244NX-R"):
        x["official_support_url"]="https://numaticsupport.com/nuc244nx/"
        x["official_parts_diagram_url"]=pdf
    if x["model"]=="244NX-RC":
        x["official_support_url"]="https://numaticsupport.com/nu-assist/nuc244nx-rc/"
        x["aliases"]=list(dict.fromkeys(x.get("aliases",[])+["NUC244NX-RC","NUC 244NX RC"]))
n["dataset_version"]="2026-12-05-alpha-3.29"
e["schema_version"]=max(4,int(e.get("schema_version",1)))
e["description"]="Expanded OEM model index; image prompts and official source links are retrieval aids, not verified reference photos or fitment."
for path,data in ((np,n),(ep,e)):path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def q(s):return json.dumps(str(s),ensure_ascii=False)
kparts=[]
for p in parts:
    vals=[p["brand"],p["model"],p["number"],p["name"],p["verification_status"],"Część OEM",
          "Rysunek OEM Rev A15 • ilość katalogowa: "+str(p["quantity"]),p["assembly"],"Część zamienna OEM","","","",p["verification_source"]]
    kparts.append("    Part("+", ".join(q(v) for v in vals)+")")
block="\nprivate val numaticNuc244NxOemParts = listOf(\n"+",\n".join(kparts)+"\n)\n"
block+="""private val numaticNuc244NxOemCompatibility = numaticNuc244NxOemParts.flatMap { part ->
    val models = part.model.split(Regex("[/,]")).map { it.trim() }.filter { it.isNotBlank() }
    models.map { model ->
        val machineId = "numatic|" + model.lowercase()
        val partId = "numatic|" + part.number
        CompatibilityEntity(
            "oem-a15-" + part.number + "-" + model.lowercase().replace(Regex("[^a-z0-9]"), ""),
            machineId, partId, model, "", "", part.assembly,
            "Potwierdzona w dokumentacji OEM", part.verificationSource, part.compatibility, ""
        )
    }
}
"""
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
s=main.read_text(encoding="utf-8")
nilfisk_kotlin=""" 
private val nilfiskOemParts = listOf(
    Part("Nilfisk","SC800-71","56112330","Zestaw gum ssawy SC800-71","Potwierdzona w katalogu OEM Nilfisk 2024","Część OEM","Wariant szerokości 71; potwierdź tabliczkę znamionową","Belka ssąca","Część zamienna OEM","71","","","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf"),
    Part("Nilfisk","SC800-86","56112333","Zestaw gum ssawy SC800-86","Potwierdzona w katalogu OEM Nilfisk 2024","Część OEM","Wariant szerokości 86; potwierdź tabliczkę znamionową","Belka ssąca","Część zamienna OEM","86","","","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf"),
    Part("Nilfisk","SC800-71 / SC800-86","56112355","Wąż napełniający","Potwierdzona w katalogu OEM Nilfisk 2024","Akcesorium OEM","Pozycja wymieniona dla obu wersji SC800","Napełnianie zbiornika","Część zamienna OEM","71 / 86","","","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf")
)
private val nilfiskOemCompatibility = listOf(
    CompatibilityEntity("nilfisk-oem-2024-56112330-sc80071","nilfisk|sc800-71","nilfisk|56112330","71","","","Belka ssąca","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","Katalog Nilfisk 2024, SC800-71, akcesoria standardowe",""),
    CompatibilityEntity("nilfisk-oem-2024-56112333-sc80086","nilfisk|sc800-86","nilfisk|56112333","86","","","Belka ssąca","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","Katalog Nilfisk 2024, SC800-86, akcesoria standardowe",""),
    CompatibilityEntity("nilfisk-oem-2024-56112355-sc80071","nilfisk|sc800-71","nilfisk|56112355","71","","","Napełnianie zbiornika","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","Katalog Nilfisk 2024, SC800-71, wąż napełniający",""),
    CompatibilityEntity("nilfisk-oem-2024-56112355-sc80086","nilfisk|sc800-86","nilfisk|56112355","86","","","Napełnianie zbiornika","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","Katalog Nilfisk 2024, SC800-86, wąż napełniający",""),
    CompatibilityEntity("nilfisk-oem-2024-56104483-sc1500","nilfisk|sc1500","nilfisk|56104483","","","","Belka ssąca","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","SC1500: belka ssąca 510 mm, pozycja standardowa",""),
    CompatibilityEntity("nilfisk-oem-2024-56104240-sc1500","nilfisk|sc1500","nilfisk|56104240","","","","Ochrona przeciwbryzgowa","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","SC1500: osłona przeciwbryzgowa, pozycja standardowa",""),
    CompatibilityEntity("nilfisk-oem-2024-56104360-sc1500","nilfisk|sc1500","nilfisk|56104360","","","","Zbieranie zanieczyszczeń","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","SC1500: kosz na zanieczyszczenia, pozycja standardowa",""),
    CompatibilityEntity("nilfisk-oem-2024-56112355-sc1500","nilfisk|sc1500","nilfisk|56112355","","","","Napełnianie zbiornika","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","SC1500: wąż napełniający, pozycja standardowa","")
)
"""
anchor="private fun Machine.toEntity() = MachineEntity("
if s.count(anchor)!=1: raise SystemExit("Nilfisk OEM Kotlin insertion point missing")
s=s.replace(anchor,nilfisk_kotlin+"\n"+anchor,1)
s=s.replace("dao.importPartsWithoutOverwrite((parts + numaticNuc244NxOemParts + nilfiskOemParts).map { it.toEntity() })",
            "dao.importPartsWithoutOverwrite((parts + numaticNuc244NxOemParts + nilfiskOemParts).map { it.toEntity() })",1)
seed_anchor="dao.insertCompatibilityWithoutOverwrite(numaticNuc244NxOemCompatibility + nilfiskOemCompatibility)"
seed_add=seed_anchor+"""
            val nilfiskSc1500Oem = mapOf(
                "56104483" to ("Zestaw gum ssawy Linatex" to "Belka ssąca (510 mm)"),
                "56104240" to ("Szczotka boczna" to "Osłona przeciwbryzgowa"),
                "56104360" to ("Zestaw kosza na zanieczyszczenia" to "Kosz na zanieczyszczenia"),
                "56112355" to ("Wąż napełniający" to "Wąż napełniający")
            )
            for ((number, names) in nilfiskSc1500Oem) {
                val existing = dao.findPartById("nilfisk|" + number)
                if (existing != null && existing.verificationSource.isBlank()) {
                    val correctedName = if (existing.name == names.first) names.second else existing.name
                    val mergedModel = if (number == "56112355" && existing.model == "SC1500") "SC1500 / SC800-71 / SC800-86" else existing.model
                    dao.savePart(existing.copy(name=correctedName, model=mergedModel, status="Potwierdzona w katalogu OEM Nilfisk 2024",
                        verificationSource="https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf"))
                }
            }"""
if s.count(seed_anchor)!=1:raise SystemExit("Nilfisk SC1500 seed insertion point missing")
s=s.replace(seed_anchor,seed_add,1)
host_old='parsed.host.lowercase() in setOf("cdn.numatic.com", "numatic.net.au")'
host_new='parsed.host.lowercase() in setOf("cdn.numatic.com", "numatic.net.au", "c3.thirdlight.com")'
if s.count(host_old)!=1: raise SystemExit("Numatic diagram download host whitelist anchor missing")
s=s.replace(host_old,host_new,1)
anchor="private fun Machine.toEntity() = MachineEntity("
if s.count(anchor)!=1:raise SystemExit("MainActivity insertion anchor missing")
s=s.replace(anchor,block+"\n"+anchor,1)
old='''            dao.insertMissingMachines(bundledMachines.distinctBy { it.brand + "|" + it.model }.map { it.toEntity() })
            if (dao.partCount() == 0) dao.insertParts(parts.map { it.toEntity() })'''
new='''            dao.insertMissingMachines(bundledMachines.distinctBy { it.brand + "|" + it.model }.map { it.toEntity() })
            // Incremental OEM seed: preserve user edits while adding missing OEM records.
            dao.importPartsWithoutOverwrite((parts + numaticNuc244NxOemParts + nilfiskOemParts).map { it.toEntity() })
            dao.insertCompatibilityWithoutOverwrite(numaticNuc244NxOemCompatibility + nilfiskOemCompatibility)'''
if s.count(old)!=1:raise SystemExit("Room seed anchor missing")
s=s.replace(old,new,1)
s=s.replace('if (sameDiagramMachineId(selectedMachineId, "numatic|nuc 244nx")) {','if (listOf("numatic|nuc 244nx","numatic|nuc 244nx-r","numatic|244nx-rc").any { sameDiagramMachineId(selectedMachineId,it) }) {',1)
needle='''        item { Text(status, style = MaterialTheme.typography.bodySmall) }
        if (listOf("numatic|nuc 244nx","numatic|nuc 244nx-r","numatic|244nx-rc").any { sameDiagramMachineId(selectedMachineId,it) }) {'''
replacement='''        item { Text(status, style = MaterialTheme.typography.bodySmall) }
        if (machine != null) {
            item {
                OutlinedButton(onClick = {
                    val query = machine.brand + " " + machine.model + " official service manual exploded parts diagram wiring schematic"
                    val url = "https://www.google.com/search?q=" + java.net.URLEncoder.encode(query, "UTF-8")
                    runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) }
                }, modifier = Modifier.fillMaxWidth()) { Text("Szukaj oficjalnych schematów i części OEM dla tego modelu") }
            }
        }
        if (listOf("numatic|nuc 244nx","numatic|nuc 244nx-r","numatic|244nx-rc").any { sameDiagramMachineId(selectedMachineId,it) }) {'''
if s.count(needle)!=1:raise SystemExit("OEM search button anchor missing")
s=s.replace(needle,replacement,1)
decl='''private val nuc244NxOfficialDiagrams = listOf(
    OfficialNumaticDiagram("NUC 244NX – oficjalny rysunek rozstrzelony EXP-001060",'''
decl2='''private val nuc244NxOfficialDiagrams = listOf(
    OfficialNumaticDiagram("NUC 244NX / 244NX-R / 244NX-RC – rysunek rozstrzelony OEM Rev A15 (63 pozycje)", "Zespoły, warianty i numery części", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    OfficialNumaticDiagram("NUC 244NX – oficjalny rysunek rozstrzelony EXP-001060",'''
if s.count(decl)!=1:raise SystemExit("Numatic diagrams declaration missing")
s=s.replace(decl,decl2,1)
main.write_text(s,encoding="utf-8")
assets=app/"app/src/main/assets";assets.mkdir(parents=True,exist_ok=True)
for path in (np,ep,parts_path,nilfisk_path):(assets/path.name).write_text(path.read_text(encoding="utf-8"),encoding="utf-8")
build=app/"app/build.gradle.kts";cfg=build.read_text(encoding="utf-8")
cfg,a=re.subn(r"versionCode\s*=\s*\d+","versionCode = 60",cfg,count=1)
cfg,b=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.29.0-alpha"',cfg,count=1)
if a!=1 or b!=1:raise SystemExit("Version metadata update failed")
build.write_text(cfg,encoding="utf-8")
print("ALFA 3.29: "+str(len(n["models"]))+" Numatic, "+str(len(e["models"]))+" other OEM models, "+str(len(parts))+" NUC244NX-family OEM parts.")
