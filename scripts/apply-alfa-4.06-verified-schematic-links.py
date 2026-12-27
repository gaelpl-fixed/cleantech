#!/usr/bin/env python3
from pathlib import Path
import json, sys

repo = Path(sys.argv[1])
app = Path(sys.argv[2])
data = repo / "data"
assets = app / "app/src/main/assets"

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

schematic_path = data / "machine_schematic_index.json"
models_path = data / "expanded_manufacturer_models.json"
schematics = read(schematic_path)
models = read(models_path)

# Only add references verified against manufacturer/OEM parts-document listings.
# Variant restrictions are explicit to prevent cross-fitment assumptions.
documents = {
    "comac-abila-17": [
        {"title": "COMAC Abila 17B/20B/42B/52B – OEM spare parts catalogue (Doc. 10004656, ed. 07-2009)", "assembly": "Exploded assemblies; family catalogue includes Abila 17B. Confirm machine sub-variant and serial range before ordering.", "url": "https://www.ifmcomac.com/ifmcomac/RIC%20completo%20%20Abila%2017-20-42-52%20-%2007_2009.pdf"}
    ],
    "comac-vispa-35": [
        {"title": "COMAC Vispa 35B – OEM spare parts catalogue (Doc. 10005143, ed. 09-2007)", "assembly": "Exploded assemblies for Vispa 35B; applicability to other Vispa 35 versions must be checked against product plate.", "url": "https://www.ifmcomac.com/ifmcomac/2007_09%20RIC%20VISPA35B.pdf"},
        {"title": "COMAC Vispa – manufacturer spare-parts portal", "assembly": "Online exploded assemblies by group; verify exact Vispa variant.", "url": "https://ifmcomac.com/ifmcomac/Items.aspx?code=VISP&key=cat"}
    ],
    "ipc-ct50": [
        {"title": "IPC CT50 – official Parts Manual / Parts Breakdown", "assembly": "Official IPC CT50 parts manual with exploded assemblies (18 pages). Confirm exact CT50 configuration and serial range.", "url": "https://www.ipcworldwide.com/us/wp-content/uploads/sites/7/2024/05/CT50-Parts-Breakdown.pdf"}
    ],
    "tennant-t300": [
        {"title": "Tennant T300/T300e – official Parts Manual Europe 9014524", "assembly": "Official manufacturer parts manual with exploded assemblies; confirm serial-number range, scrub-head type and T300/T300e variant.", "url": "https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/T300-T300e/operator-parts-manual/9014524.pdf"}
    ],
    "ipc-ct30": [
        {"title": "IPC CT30 Green – spare parts list and exploded assemblies", "assembly": "OEM-hosted CT30 Green parts list; apply only where machine variant matches CT30 Green.", "url": "https://www.ipcworldwide.com/wp-content/uploads/sites/7/2017/11/CT30-Green-Spare-Parts-List.pdf"}
    ],
    "nilfisk-sc500": [
        {"title": "Nilfisk SC500 – spare parts list and exploded assemblies (9099981000)", "assembly": "Dealer-hosted parts list with exploded assemblies and wiring diagram; verify serial/model code before ordering.", "url": "https://nilfisk-shop.nl/wp/wp-content/uploads/2021/11/Onderdelenlijst-SC500.pdf"},
        {"title": "Nilfisk SC500 – parts list, Ecoflex exploded assembly", "assembly": "Third-party hosted scan of SC500 parts list; use as a secondary reference and verify against OEM revision.", "url": "https://www.caliberequipment.com/content/manuals/SC500-parts.pdf"}
    ],
    "tennant-t500": [
        {"title": "Tennant T500 – official Parts Manual Europe 9015530", "assembly": "Official manufacturer parts manual with exploded assemblies and electrical diagrams; select the correct serial-number range and scrub-head configuration.", "url": "https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/T500-T500e/operator-parts-manual/9015530.pdf"}
    ],
    "numatic-hfm1515-r": [
        {"title": "Numatic HFM1515-R – official technical documents and exploded drawings", "assembly": "Manufacturer technical-document page for HFM1515G/HFM1515R; confirm R version and serial range.", "url": "https://numaticsupport.com/technical-documents/hfm1515g/"}
    ],
    "numatic-hfm1523-r": [
        {"title": "Numatic HFM1523-R – official technical documents and exploded drawings", "assembly": "Manufacturer technical-document page for HFM1523G/HFM1523R; confirm R version and serial range.", "url": "https://numaticsupport.com/technical-documents/hurricane-hfm1523g/"}
    ],
    "numatic-hfm1530-r": [
        {"title": "Numatic HFM1530-R – official technical documents and exploded drawings", "assembly": "Manufacturer technical-document page for HFM1530G/HFM1530R; confirm R version and serial range.", "url": "https://numaticsupport.com/technical-documents/hfm1530g/"}
    ],
    "numatic-tt4045g": [
        {"title": "Numatic TT4045G – official technical documents and exploded drawings", "assembly": "Manufacturer support page for TT4045G; check the machine plate and document revision.", "url": "https://numaticsupport.com/technical-documents/tt4045g/"}
    ],
    "numatic-tt4055g": [
        {"title": "Numatic TT4055G – official technical documents and exploded drawings", "assembly": "Manufacturer support page for TT4055G; check the machine plate and document revision.", "url": "https://numaticsupport.com/technical-documents/tt4055g/"}
    ],
    "numatic-244nx-rc": [
        {"title": "Numatic NUC244NX-RC – official technical documents and interactive spares model", "assembly": "Dedicated manufacturer page for NUC244NX-RC. Do not mix with standard NUC 244NX; use only the RC-specific spare model.", "url": "https://numaticsupport.com/technical-documents/nuc244nx-rc/"}
    ],
    "numatic-ncc220nx": [
        {"title": "Numatic NCC220NX – official technical documents and CAS exploded drawings", "assembly": "Manufacturer page for NuClean NCC220 NX with CAS exploded drawings and fitting instructions.", "url": "https://numaticsupport.com/technical-documents/nu-clean-ncc220-nx/"}
    ],
    "numatic-ncc440nx": [
        {"title": "Numatic NCC440NX – official technical documents and exploded drawings", "assembly": "Manufacturer page for NCC440NX with exploded drawings and CAS fitting instructions. Confirm revision/variant.", "url": "https://numaticsupport.com/technical-documents/ncc-440nx/"}
    ],
    "numatic-tt1840g": [
        {"title": "Numatic TT1840G – official technical documents and exploded drawing", "assembly": "Manufacturer support page; open the TT1840G Exploded Drawing document. Confirm TT1840G/HT1840 variant before applying parts.", "url": "https://numaticsupport.com/technical-documents/tt1840g/"},
        {"title": "Numatic TT1840G – official product page and downloads", "assembly": "Manufacturer product page listing TT1840G Exploded Drawing and related manuals.", "url": "https://numatic.com/products/tt1840g/"}
    ]
}

added = 0
for identity, docs in documents.items():
    row = next((x for x in schematics["models"] if x.get("catalog_identity") == identity), None)
    if row is None:
        raise SystemExit(f"Missing schematic index identity: {identity}")
    machine = next((x for x in models["models"] if x.get("catalog_identity") == identity), None)
    row.setdefault("official_document_urls", [])
    if machine is not None:
        machine.setdefault("official_documents", [])
    for doc in docs:
        if doc["url"] not in row["official_document_urls"]:
            row["official_document_urls"].append(doc["url"])
            added += 1
        if machine is not None and not any(x.get("url") == doc["url"] for x in machine["official_documents"]):
            machine["official_documents"].append(doc)
    row["schematic_search_terms"] = list(dict.fromkeys(row.get("schematic_search_terms", []) + [
        f"{row['brand']} {row['model']} official OEM spare parts catalogue exploded drawings",
        f"{row['brand']} {row['model']} exploded assembly diagrams wiring schematic parts list"
    ]))

write(schematic_path, schematics)
write(models_path, models)
for filename, value in [("machine_schematic_index.json", schematics), ("expanded_manufacturer_models.json", models)]:
    target = assets / filename
    if not target.exists():
        raise SystemExit(f"Missing app asset: {target}")
    write(target, value)

gradle_path = app / "app/build.gradle.kts"
gradle = gradle_path.read_text(encoding="utf-8")
if "versionCode = 137" not in gradle or 'versionName = "4.05.0-alpha"' not in gradle:
    raise SystemExit("Unexpected base version before ALFA 4.06")
gradle = gradle.replace("versionCode = 137", "versionCode = 138", 1)
gradle = gradle.replace('versionName = "4.05.0-alpha"', 'versionName = "4.06.0-alpha"', 1)
gradle_path.write_text(gradle, encoding="utf-8")
print(f"ALFA 4.06 applied: {added} verified diagram/document links added across 16 machine identities; variant limits preserved; versionCode 138.")
