#!/usr/bin/env python3
from pathlib import Path
import json, re, sys

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
data = repo / "data"
assets = app / "app/src/main/assets"

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def unique_extend(items, additions):
    seen = {str(x.get("part_number")) for x in items}
    for number, name, family, drawing, note in additions:
        if number in seen:
            continue
        items.append({
            "part_number": number,
            "name": name,
            "variant": f"{family}; {drawing}; {note}",
            "fitment_models": ["NUC 244NX"],
            "source_url": MIRROR_2024,
            "fitment_status": "manufacturer-listed"
        })
        seen.add(number)

OFFICIAL_PDF = "https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf"
SUPPORT = "https://numaticsupport.com/technical-documents/nuc244nx/"
MIRROR_2024 = "https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Feb-2024.pdf"

numatic_path = assets / "numatic_models.json"
parts_path = assets / "machine_parts_index.json"
schematic_path = assets / "machine_schematic_index.json"
numatic, parts, schematics = read(numatic_path), read(parts_path), read(schematic_path)

standard = next((m for m in numatic["models"] if m.get("brand", "").casefold() == "numatic"
                 and re.sub(r"\s+", "", m.get("model", "")).casefold() == "nuc244nx"), None)
rc = next((m for m in numatic["models"] if m.get("brand", "").casefold() == "numatic"
           and re.sub(r"[\s-]+", "", m.get("model", "")).casefold() in ("244nxrc", "nuc244nxrc")), None)
if standard is None or rc is None:
    raise SystemExit("ALFA 3.85: separate standard NUC 244NX and RC records required.")
if standard.get("model") != "NUC 244NX" or rc.get("model") != "244NX-RC":
    raise SystemExit("ALFA 3.85: canonical NUC model names changed unexpectedly.")

docs = standard.setdefault("official_documents", [])
new_docs = [
    {"title":"Numatic NUC 244NX – EXP-001060 oficjalny katalog rysunków rozstrzelonych (26 stron)",
     "assembly":"Oficjalny plik Numatic CDN; rysunki zespołów i wykazy części NUC 244NX. Dokument dotyczy wersji standardowej, nie 244NX-RC.",
     "url":OFFICIAL_PDF,"document_type":"official_oem_exploded_parts_drawings","source_status":"Manufacturer-issued A15 PDF covers 244NX / 244NX-R / 244NX-RC with variant-specific part rows; indexed online and downloaded on demand into app-private offline cache, not bundled in APK."},
    {"title":"Numatic NUC 244NX – oficjalny pakiet wsparcia technicznego i CAS exploded drawings",
     "assembly":"Portal producenta z pakietem dokumentów, rysunkami CAS i materiałami serwisowymi.",
     "url":SUPPORT,"document_type":"manufacturer_technical_support"},
    {"title":"Numatic NUC 244NX – szczegółowe rysunki rozstrzelone (wydanie luty 2024, kopia regionalna)",
     "assembly":"Regionalna kopia katalogu z rysunkami DRW-35252, DRW-31385, DRW-35076, DRW-35236, DRW-35122 i powiązanymi wykazami części.",
     "url":MIRROR_2024,"document_type":"oem_exploded_parts_drawings_mirror","source_status":"Regional distributor-hosted copy of Numatic International spare-parts drawings; use official CDN document as primary source."}
]
for document in new_docs:
    existing = next((d for d in docs if d.get("url") == document["url"]), None)
    if existing is None:
        docs.append(document)
    else:
        existing.update(document)
standard["data_status"] = "Standardowy NUC 244NX: oficjalny katalog EXP-001060 i rysunki zespołów potwierdzone. Nie łączyć z 244NX-RC. Części zależą od rewizji, wariantu i numeru seryjnego."
standard["schematic_search_terms"] = list(dict.fromkeys(standard.get("schematic_search_terms", []) + [
    "Numatic NUC 244NX official EXP-001060 exploded drawing",
    "Numatic NUC 244NX DRW-35076 handle assembly parts list",
    "Numatic NUC 244NX DRW-35236 base assembly parts list",
    "Numatic NUC 244NX DRW-35122 squeegee and lifting mechanism exploded drawing",
    "Numatic NUC 244NX DRW-32517 brush motor sub assembly exploded drawing",
    "Numatic NUC 244NX DRW-31385 mid section assembly exploded drawing"
]))
standard["parts_search_terms"] = list(dict.fromkeys(standard.get("parts_search_terms", []) + [
    "Numatic NUC 244NX OEM parts 910622 913990 910361 910280",
    "Numatic NUC 244NX handle parts 910887 914006 913996 913246",
    "Numatic NUC 244NX base parts 913289 913290 913889 913365",
    "Numatic NUC 244NX squeegee lift parts 914421 913255 914004 913270"
]))

standard_id = "numatic-nuc-244nx"
rc_id = "numatic-244nx-rc"
pstd = next((p for p in parts["models"] if p.get("machine_id") == standard_id), None)
prc = next((p for p in parts["models"] if p.get("machine_id") == rc_id), None)
sstd = next((s for s in schematics["models"] if s.get("catalog_identity") == standard_id), None)
src = next((s for s in schematics["models"] if s.get("catalog_identity") == rc_id), None)
if not all((pstd, prc, sstd, src)):
    raise SystemExit("ALFA 3.85: NUC 244NX/RC parts and schematic rows must remain distinct.")

additions = [
    ("910887","Rura poprzeczna uchwytu","uchwyt","DRW-35076","standard handle assembly"),
    ("910726","Uchwyt gumowy","uchwyt","DRW-35076","standard handle assembly"),
    ("910727","Spust uchwytu","uchwyt","DRW-35076","standard handle assembly"),
    ("910733","Dźwignia zwalniania uchwytu","uchwyt","DRW-35076","standard handle assembly"),
    ("910734","Przycisk blokady uchwytu","uchwyt","DRW-35076","standard handle assembly"),
    ("229483","Mikrowyłącznik snap-action","sterowanie","DRW-35076","standard handle assembly"),
    ("910850","Przednia osłona uchwytu","uchwyt","DRW-35076","standard handle assembly"),
    ("910851","Tylna osłona uchwytu","uchwyt","DRW-35076","913337 handle configuration only"),
    ("914006","Zestaw PCB uchwytu NUC 244NX","elektronika","DRW-35076","handle PCB kit"),
    ("913996","Zestaw przełącznika VAC/WATER uchwytu","sterowanie","DRW-35076","handle switch kit"),
    ("912145","Osłona przewodów uchwytu","elektryka","DRW-35076","standard handle assembly"),
    ("913246","Żółty uszczelniony przycisk 12 mm","sterowanie","DRW-35076","standard handle assembly"),
    ("913456","Samoprzylepna listwa ochronna","uchwyt","DRW-35076","standard handle assembly"),
    ("911370","Kapturek odpowietrznika","obudowa silnika","DRW-35236","base assembly"),
    ("911800","Uchwyt przewodu rurowego","obudowa silnika","DRW-35236","base assembly"),
    ("911778","Lewa osłona silnika","obudowa silnika","DRW-35236","base assembly"),
    ("911779","Prawa osłona silnika","obudowa silnika","DRW-35236","base assembly"),
    ("910884","Jarzmo","mechanizm głowicy","DRW-35236","base assembly"),
    ("911101","Zewnętrzna obudowa ssania","silnik ssący","DRW-35236","base assembly"),
    ("911687","Piankowy filtr/krążek","silnik ssący","DRW-35236","base assembly"),
    ("911328","Górna część obudowy ssania","silnik ssący","DRW-35236","base assembly"),
    ("911339","Uszczelka silnika ssącego","silnik ssący","DRW-35236","base assembly"),
    ("910622","Silnik ssący 100 W Cinderson","silnik ssący","DRW-35236","base assembly"),
    ("911330","Środkowa część obudowy ssania","silnik ssący","DRW-35236","base assembly"),
    ("911329","Dolna część obudowy ssania","silnik ssący","DRW-35236","base assembly"),
    ("911777","Środkowa osłona","obudowa","DRW-35236","base assembly"),
    ("911369","Kratka osłonowa","obudowa","DRW-35236","base assembly"),
    ("913990","Zestaw silnika szczotki NUC 244NX","napęd szczotki","DRW-35236","includes centre cover"),
    ("911208","Zawór elektromagnetyczny 24 V Meishuo","układ wody","DRW-35236","two solenoid valves listed"),
    ("910361","Sterownik silnika BLDC 36 V – lewy, CCW","napęd szczotki","DRW-35236","left counter-clockwise controller"),
    ("910280","Sterownik silnika BLDC 36 V – prawy, CW","napęd szczotki","DRW-35236","right clockwise controller"),
    ("913889","Odlew głowicy szczotki, malowany","głowica szczotki","DRW-35236","base assembly"),
    ("913347","Płytka zatrzasku prawa","mechanizm głowicy","DRW-35236","base assembly"),
    ("913348","Płytka zatrzasku lewa","mechanizm głowicy","DRW-35236","base assembly"),
    ("913365","Zespół ssawy i mechanizmu podnoszenia","ssawa","DRW-35236 / DRW-35122","squeegee and lifting mechanism"),
    ("914421","Piasta","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("910722","Oś","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("914431","Płytka pedału","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("913614","Pedał","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("913708","Czerwona zaślepka stożkowa","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("913378","Śruba barkowa M8","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("913439","Podkładka oporowa","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("913237","Dystans 10,1 × 15 × 6,5 mm","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("913217","Łożysko IGUS GFM-1516-02","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("913255","Ramię łącznika ssawy","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("910883","Rura obrotu ssawy","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("911539","Plastikowa płyta mechanizmu ssawy","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("910990","Sworzeń podnoszenia ssawy","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("913270","Spawany wspornik osi","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("914004","Zestaw tylnych kół 50 × 40 mm","koła","DRW-35122","includes two wheels"),
    ("913557","Sprężyna naciągowa SS304","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("913245","Dystans 6 × 8 × 16 mm","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism"),
    ("913216","Dystans nylonowy 8,2 × 12 × 15 mm","mechanizm ssawy","DRW-35122","squeegee and lifting mechanism")
]
unique_extend(pstd.setdefault("verified_oem_parts", []), additions)
required_numatic_parts = {"910622","913990","910361","910280","913365","914421","913255","914004","910887","914006","913996"}
for item in pstd["verified_oem_parts"]:
    if not item.get("fitment_models"):
        item["fitment_models"] = ["NUC 244NX"]
    if str(item.get("part_number")) in required_numatic_parts:
        item["fitment_status"] = "manufacturer-listed"
        item["source_url"] = MIRROR_2024
        item["fitment_models"] = ["NUC 244NX"]
pstd["source_status"] = "Manufacturer-listed OEM parts consolidated from Numatic drawings DRW-31385, DRW-35076, DRW-35236, DRW-32517 and DRW-35122. Variant and serial applicability must be checked against the drawing."
pstd.setdefault("part_families", []).extend([
    {"category":"uchwyt i sterowanie","part_number":"DRW-35076","fitment_status":"manufacturer-listed","verification_note":"Zespół uchwytu; warianty bez telematyki i z telematyką mają różne osłony."},
    {"category":"silnik ssący i obudowa","part_number":"DRW-35236","fitment_status":"manufacturer-listed","verification_note":"Rysunek podstawy i obudowy; silnik ssący 100 W."},
    {"category":"napęd szczotek i sterowniki BLDC","part_number":"DRW-35236 / DRW-32517","fitment_status":"manufacturer-listed","verification_note":"Rozróżnia sterownik lewy CCW i prawy CW."},
    {"category":"ssawa i mechanizm podnoszenia","part_number":"DRW-35122","fitment_status":"manufacturer-listed","verification_note":"Zespół ssawy i mechanizmu podnoszenia; zweryfikuj wariant."}
])
sstd["official_document_urls"] = list(dict.fromkeys(sstd.get("official_document_urls", []) + [OFFICIAL_PDF, SUPPORT, MIRROR_2024]))
sstd["schematic_search_terms"] = list(dict.fromkeys(sstd.get("schematic_search_terms", []) + standard["schematic_search_terms"]))
sstd["parts_search_terms"] = list(dict.fromkeys(sstd.get("parts_search_terms", []) + standard["parts_search_terms"]))
sstd["source_notes"] = "Primary manufacturer source: official Numatic EXP-001060 NUC244NX exploded-drawing PDF, revision A15. The single manufacturer-issued document contains variant-specific rows for 244NX, 244NX-R and 244NX-RC; use only rows explicitly marked for the selected machine variant and never transfer RC-specific part numbers to standard NUC 244NX. Assembly drawings include DRW-31385, DRW-35076, DRW-35236, DRW-32517 and DRW-35122. Regional 2024 copy is retained as a secondary reference. PDF is indexed online and downloaded on demand into the app-private offline cache; it is not embedded in the APK."

if any(d.get("url") == OFFICIAL_PDF for d in rc.get("official_documents", [])) or OFFICIAL_PDF in src.get("official_document_urls", []):
    raise SystemExit("ALFA 3.85: standard NUC 244NX exploded PDF leaked into RC documentation.")

all_models = numatic["models"] + read(assets / "expanded_manufacturer_models.json")["models"]
ids = [re.sub(r"[^a-z0-9]+", "-", (m["brand"] + "-" + m["model"]).lower()).strip("-") for m in all_models]
if [x["machine_id"] for x in parts["models"]] != ids or [x["catalog_identity"] for x in schematics["models"]] != ids:
    raise SystemExit("ALFA 3.85: model, parts and schematic order mismatch.")
for obj in (numatic, parts, schematics):
    obj["dataset_version"] = "2026-12-14-alpha-3.85"
for path, obj in ((numatic_path, numatic), (parts_path, parts), (schematic_path, schematics)):
    write(path, obj)
    write(data / path.name, obj)

build = app / "app/build.gradle.kts"
text = build.read_text(encoding="utf-8")
text, n1 = re.subn(r"versionCode\s*=\s*115", "versionCode = 116", text, count=1)
text, n2 = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.85.0-alpha"', text, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit(f"ALFA 3.85: version metadata mismatch ({n1}, {n2})")
build.write_text(text, encoding="utf-8")
print(f"ALFA 3.85 applied: standard NUC 244NX now points to official EXP-001060 exploded drawings; {len(additions)} documented component entries reconciled (duplicates skipped); handle, base, brush drive and squeegee assemblies linked; RC source/parts remain isolated; version 116.")
