from pathlib import Path
import json,re,sys
root=Path(sys.argv[1]); assets=root/"app/src/main/assets"
n=json.loads((assets/"numatic_models.json").read_text(encoding="utf-8"))
e=json.loads((assets/"expanded_manufacturer_models.json").read_text(encoding="utf-8"))
p=json.loads((assets/"numatic_nuc244nx_oem_parts.json").read_text(encoding="utf-8"))
nilfisk=json.loads((assets/"nilfisk_oem_parts.json").read_text(encoding="utf-8"))
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
def models(label,rows):
    ids=[(x["brand"].lower(),re.sub(r"[^a-z0-9]","",x["model"].lower())) for x in rows]
    assert len(ids)==len(set(ids)),label+" duplicate model"
    for x in rows:
        views={v.get("view") for v in x.get("reference_image_queries",[]) if isinstance(v,dict)}
        assert len(views)>=9,(label,x["model"],views)
        assert x.get("schematic_search_terms") and x.get("parts_search_terms")
    return len(ids)
nc=models("Numatic",n["models"]); ec=models("Other OEM",e["models"])
nums=[x["number"] for x in p["parts"]]
assert len(nums)==len(set(nums)),"duplicate OEM part number"
assert len(nums)>=60
assert all(x["verification_source"]==p["source_url"] for x in p["parts"])
for required in ("913830","918636","913842","918654","913810","916038"):
    assert required in nums,"missing "+required
for m in ("NUC 244NX","NUC 244NX-R","244NX-RC"):
    assert any(m in x["machine_models"] for x in p["parts"]),"missing part mapping "+m
assert len(nilfisk["parts"])==3
assert {x["number"] for x in nilfisk["parts"]}=={"56112330","56112333","56112355"}
assert all(x["verification_source"]==nilfisk["source_url"] for x in nilfisk["parts"])
for m in ("SC800-71","SC800-86"):
    assert any(x["model"]==m for x in e["models"])
assert "nilfiskOemParts" in main and "nilfiskOemCompatibility" in main
assert "dao.importPartsWithoutOverwrite((parts + numaticNuc244NxOemParts + nilfiskOemParts)" in main
assert "dao.insertCompatibilityWithoutOverwrite(numaticNuc244NxOemCompatibility + nilfiskOemCompatibility)" in main
assert "NUC244NX%20Master" in main
assert 'versionCode = 60' in build and 'versionName = "3.29.0-alpha"' in build
print("ALFA 3.29 validation passed: "+str(nc)+" Numatic, "+str(ec)+" other models, "+str(len(nums))+" unique Numatic OEM parts, "+str(len(nilfisk["parts"]))+" Nilfisk OEM parts and incremental Room links.")
