from pathlib import Path
import json,re,sys
root=Path(sys.argv[1]); assets=root/"app/src/main/assets"
data=json.loads((assets/"expanded_manufacturer_models.json").read_text(encoding="utf-8"))
rows=data["models"]
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
ids=[(x["brand"].lower(),re.sub(r"[^a-z0-9]","",x["model"].lower())) for x in rows]
assert len(ids)==len(set(ids)),"duplikat modelu"
required={("Nilfisk","SC550 Series"),("Tennant","T191"),("Tennant","T300"),("Tennant","T500"),("Tennant","T600")}
for brand,model in required:
 x=next((x for x in rows if x["brand"]==brand and x["model"]==model),None)
 assert x is not None,"brak modelu "+brand+" "+model
 assert len(x.get("reference_image_queries",[]))>=9
 assert len(x.get("official_document_urls",[]))>=1
 assert x.get("schematic_search_terms") and x.get("parts_search_terms")
assert any(any("PLDC04475" in d for d in x.get("document_ids",[])) for x in rows if x["model"]=="T191")
t191_model=next(x for x in rows if x["model"]=="T191")
assert any("9021983.pdf" in u for u in t191_model["official_document_urls"])
assert any("9021581.pdf" in u for u in t191_model["official_document_urls"])
assert any("9021983" in d for d in t191_model["document_ids"])
tn=json.loads((assets/"tennant_t191_corded_oem_parts.json").read_text(encoding="utf-8"))
assert len(tn["parts"])==25
assert len({x["number"] for x in tn["parts"]})==25
assert all(x["verification_source"]==tn["source_url"] for x in tn["parts"])
assert tn["variant"]=="Corded EU/UK only"
assert "tennantT191OemParts" in main and "tennantT191OemCompatibility" in main
assert "parts + numaticNuc244NxOemParts + nilfiskOemParts + tennantT191OemParts" in main
cfg=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert 'versionName = "3.30.0-alpha"' in cfg and "versionCode = 61" in cfg
print("ALFA 3.30 validation: "+str(len(rows))+" modeli, 5 rekordów dokumentacji OEM i "+str(len(tn["parts"]))+" części Tennant T191; mapowania, 9 widoków/model i źródła OEM OK.")
