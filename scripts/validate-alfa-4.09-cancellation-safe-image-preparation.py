#!/usr/bin/env python3
from pathlib import Path
import json,sys

app=Path(sys.argv[1])
source=(app/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
start=source.index("val prepared = try {")
end=source.index("val quality = prepared.quality",start)
block=source[start:end]
assert "catch (cancelled: CancellationException)" in block, "image preparation must handle cancellation separately"
assert "if (!sourceBitmap.isRecycled) sourceBitmap.recycle()" in block
assert "throw cancelled" in block, "cancellation must propagate to the coroutine scope"
assert block.index("catch (cancelled: CancellationException)") < block.index("catch (error: OutOfMemoryError)")
gradle=(app/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "versionCode = 141" in gradle and 'versionName = "4.09.0-alpha"' in gradle

assets=app/"app/src/main/assets"
def read(name):
    return json.loads((assets/name).read_text(encoding="utf-8"))
for name in ("numatic_models.json","machine_schematic_index.json","machine_parts_index.json"):
    read(name)
models=read("numatic_models.json")["models"]
schematics=read("machine_schematic_index.json")["models"]
parts=read("machine_parts_index.json")["models"]
def matches(rows,field,value):
    return [x for x in rows if str(x.get(field,"")).strip().lower()==value.lower()]
for identity,model in (("numatic-nuc-244nx","NUC 244NX"),("numatic-244nx-rc","244NX-RC")):
    assert len(matches(models,"catalog_identity",identity))==1, f"Numatic model identity missing/duplicated: {identity}"
    assert len(matches(schematics,"catalog_identity",identity))==1, f"schematic index identity missing/duplicated: {identity}"
    assert len(matches(parts,"machine_id",identity))==1, f"parts index identity missing/duplicated: {identity}"
assert matches(models,"catalog_identity","numatic-nuc-244nx")[0].get("model")== "NUC 244NX"
assert matches(models,"catalog_identity","numatic-244nx-rc")[0].get("model")== "244NX-RC"
print("ALFA 4.09 VALIDATION PASSED: cancellation propagates safely and source bitmap is recycled; NUC 244NX and 244NX-RC remain separate in model, schematic and parts indexes; version 141.")
