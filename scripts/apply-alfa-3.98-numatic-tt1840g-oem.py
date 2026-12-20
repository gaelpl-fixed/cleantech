#!/usr/bin/env python3
from pathlib import Path
import json,re,sys
repo=Path(sys.argv[1]); app=Path(sys.argv[2]); data=repo/"data"; assets=app/"app/src/main/assets"
def read(path): return json.loads(path.read_text(encoding="utf-8"))
def write_pair(name,obj):
    payload=json.dumps(obj,ensure_ascii=False,indent=2)+"\n"
    (data/name).write_text(payload,encoding="utf-8"); (assets/name).write_text(payload,encoding="utf-8")
models=read(assets/"numatic_models.json")
m=next((x for x in models["models"] if x.get("catalog_identity")=="numatic-tt1840g"),None)
if m is None: raise SystemExit("TT1840G model missing")
pdf="https://cdn.numatic.com/wp-content/uploads/EXP-001062-TT1840G-Exploded-Drawing.pdf"
support="https://numaticsupport.com/technical-documents/tt1840g/"
docs=[
{"title":"Numatic TT1840G – EXP-001062 oficjalny rysunek rozstrzelony i wykaz części (A03, 03/26)","assembly":"Dokument producenta; zestawy przewodów, separator, korek wlewu, uchwyt, zbiorniki, ssawa, listwy, przewód zasilający i akcesoria. Numery katalogowe z tabeli OEM; sprawdzić rewizję i konfigurację maszyny.","url":pdf,"document_type":"official_oem_exploded_parts_drawings","source_status":"Bezpośredni plik CDN producenta Numatic; indeksowany do dostępu online, nie jest wbudowany offline."},
{"title":"Numatic TT1840G – oficjalny pakiet wsparcia technicznego","assembly":"Portal producenta z pakietem dokumentów, rysunkami rozstrzelonymi, materiałami eksploatacyjnymi i instrukcjami serwisowymi.","url":support,"document_type":"manufacturer_technical_support"}]
m["official_documents"]=docs
m["official_document_urls"]=list(dict.fromkeys(m.get("official_document_urls",[])+[pdf,support]))
m["data_status"]="Oficjalny rysunek rozstrzelony EXP-001062 A03 (03/26) z tabelą części i akcesoriów. Dokument jest dostępny online; nie jest spakowany offline. Dobór części należy potwierdzić według rewizji, napięcia i numeru seryjnego."
m["matching_notes"]="Nie przenosić części z wersji TTB1840/TTB1840NX-R ani HT1840 bez potwierdzenia. TT1840G jest wersją sieciową; dokument EXP-001062 opisuje właściwą konfigurację."
write_pair("numatic_models.json",models)
schematics=read(assets/"machine_schematic_index.json")
s=next(x for x in schematics["models"] if x.get("catalog_identity")=="numatic-tt1840g")
s["official_document_urls"]=list(dict.fromkeys(s.get("official_document_urls",[])+[pdf,support]))
s["source_notes"]="Numatic OEM EXP-001062 TT1840G Exploded Spares, revision A03 dated 03/26, direct manufacturer CDN; includes assembly diagram and part-number table. Manufacturer support hub also indexed. Online references only; not bundled offline."
s["schematic_search_terms"]=list(dict.fromkeys(s.get("schematic_search_terms",[])+["Numatic TT1840G EXP-001062 official exploded spares A03","Numatic TT1840G EXP-001062 parts list hoses separator tank handle squeegee","Numatic TT1840G manufacturer technical support package exploded drawings"]))
s["parts_search_terms"]=list(dict.fromkeys(s.get("parts_search_terms",[])+["Numatic TT1840G EXP-001062 OEM part numbers 903881 903877 903896 903532","Numatic TT1840G OEM hose separator filler cap blade set mains cable","Numatic TT1840G accessories brush 606102 606105 606302 pads drive board"]))
write_pair("machine_schematic_index.json",schematics)
parts=read(assets/"machine_parts_index.json")
p=next(x for x in parts["models"] if x.get("machine_id")=="numatic-tt1840g")
core=[
("208466","Dump Hose","Przewody i odpływ","Pozycja 1 z EXP-001062; ilość 1."),
("921747","32mm Cap (Red)","Przewody i odpływ","Pozycja 1 z EXP-001062; ilość 1."),
("213054","Suction Hose","Przewody i ssanie","Pozycja 1 z EXP-001062; ilość 1."),
("213055","Vac Hose","Przewody i ssanie","Pozycja 1 z EXP-001062; ilość 1."),
("330026","Separator Assembly","Separator i filtracja","Pozycja 2 z EXP-001062; ilość 1."),
("906070","Separator Filter","Separator i filtracja","Pozycja 2 z EXP-001062; ilość 1."),
("237411","Grit Basket","Separator i filtracja","Pozycja 2 z EXP-001062; ilość 1."),
("208715","O Ring 95 x 3mm","Uszczelnienia","Pozycja 2 z EXP-001062; ilość 1."),
("303985","Filler Cap Assembly","Zbiornik i wlew","Pozycja 3 z EXP-001062; ilość 1."),
("903544","Filler Cap Lid","Zbiornik i wlew","Pozycja 3 z EXP-001062; ilość 1."),
("903881","TT.1840G Handle Assembly V17","Uchwyt","Pozycja 4 z EXP-001062; ilość 1."),
("903877","TT.1840G Top Tank Assembly","Zbiornik górny","Pozycja 5 z EXP-001062; ilość 1."),
("903896","TT.1840G Bottom Tank Assembly","Zbiornik dolny","Pozycja 6 z EXP-001062; ilość 1."),
("903532","Squeegee Assembly","Ssawa","Pozycja 7 z EXP-001062; ilość 1."),
("903531","Replacement Blade Sets (2 Piece)","Gumy ssawy","Pozycja 8 z EXP-001062; zestaw 2-częściowy."),
("905467","Sealing Bung / Filler Cap (Red)","Zamknięcia i uszczelnienia","Pozycja 9 z EXP-001062; ilość 1."),
("236177","20m x 1mm x 3 Core Cable with UK Plug","Zasilanie sieciowe","Pozycja 10 z EXP-001062; przewód z wtyczką UK.")]
accessories=[("606102","400mm Union Mix Brush"),("900524","360mm NuLoc Drive Board"),("606105","400mm PolyScrub Scrubbing Brush"),("900967","Nuplex Pads – 3 Pack 350mm"),("606302","370mm LongLife Scrubbing Brush"),("900975","Nuplex Pads – 5 Pack 350mm"),("606303","370mm LongLife Light Scrubbing Brush"),("208471","Constant Tension Clip (Dump Hose)"),("208455","M5 Knob (Black)"),("901880","Protection Plug"),("303961","Tank Filter Assembly")]
known={x.get("part_number") for x in p.get("verified_oem_parts",[])}
for no,name,assembly,note in core:
 if no not in known:
  p.setdefault("verified_oem_parts",[]).append({"part_number":no,"name":name,"assembly":assembly,"variant":note+" Dopasowanie do Numatic TT1840G potwierdzone w EXP-001062 A03; sprawdź numer seryjny i rewizję.","source_url":pdf,"fitment_models":["TT1840G"],"verification_status":"Wykazane w oficjalnym rysunku OEM EXP-001062 A03"}); known.add(no)
known_acc={x.get("part_number") for x in p.get("oem_accessories",[])}
for no,name in accessories:
 if no not in known_acc: p.setdefault("oem_accessories",[]).append({"part_number":no,"name":name,"source_url":pdf,"fitment_models":["TT1840G"],"verification_status":"Wymienione w sekcji akcesoriów oficjalnego EXP-001062 A03; sprawdzić wariant"})
p["source_status"]="17 numerów części i 11 akcesoriów z oficjalnego Numatic EXP-001062 A03 (03/26). Rysunek online; dobór potwierdzić po rewizji i numerze seryjnym. Nie mieszać z TTB1840/TTB1840NX-R ani HT1840."
write_pair("machine_parts_index.json",parts)
gpath=app/"app/build.gradle.kts"; g=gpath.read_text(encoding="utf-8")
g,n1=re.subn(r"versionCode\s*=\s*129","versionCode = 130",g,count=1)
g,n2=re.subn(r'versionName\s*=\s*"3\.97\.0-alpha"','versionName = "3.98.0-alpha"',g,count=1)
if n1!=1 or n2!=1: raise SystemExit(f"Version anchors mismatch {n1}/{n2}")
gpath.write_text(g,encoding="utf-8")
print(f"ALFA 3.98 applied: TT1840G EXP-001062; {len(core)} OEM parts + {len(accessories)} accessories; synchronized indexes; version 130.")
