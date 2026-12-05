from pathlib import Path
import json, sys

root = Path(sys.argv[1])
main = (root/'app/src/main/java/pl/cleantech/app/MainActivity.kt').read_text(encoding='utf-8')
numatic = json.loads((root/'app/src/main/assets/numatic_models.json').read_text(encoding='utf-8'))
expanded = json.loads((root/'app/src/main/assets/expanded_manufacturer_models.json').read_text(encoding='utf-8'))

# Room regression: bundled models must be merged even when Room already has rows.
assert 'val bundledMachineCatalog = remember {' in main
assert '(machineRows.map { it.toModel() } + bundledMachineCatalog)' in main
assert '.distinctBy { "${it.brand.trim().lowercase()}|${it.model.trim().lowercase()}" }' in main

# Schematics: NUC 244NX must exist as a model, have three OEM drawing URLs and be reachable.
by_name = {m.get('model','').replace(' ','').upper(): m for m in numatic.get('models',[])}
assert 'NUC244NX' in by_name, 'NUC 244NX missing from Numatic asset catalog'
assert '244NX-RC' in by_name, '244NX-RC must remain a separate model'
for token in (
    'EXP-001060-NUC244NX-Exploded-Drawing.pdf',
    'Detailed-exploded-diagram-NUC244NX-Jul-2024.pdf',
    'Detailed-exploded-diagram-NUC244NX-Feb-2024.pdf'
):
    assert token in main, f'Missing NUC OEM drawing reference: {token}'
assert 'Pokaż dokumentację Numatic NUC 244NX' in main
assert 'sameDiagramMachineId(it.machineId, selectedMachineId)' in main

# Recognition: when OCR finds no model, visual product-family hints must still seed
# model-specific online reference searches. This is retrieval support, not AI certainty.
assert 'val queryMachines = if (ocrMatches.isNotEmpty()) ocrMatches.take(4)' in main
assert 'machineCatalog.filter { it.productGroup in visualGroups }.take(4)' in main
assert 'for (machine in queryMachines.take(4))' in main

models = numatic.get('models', [])
assert len(models) >= 20, f'Numatic catalog unexpectedly shrank: {len(models)}'
assert len(expanded.get('models', [])) >= 50, 'Expanded manufacturer catalog unexpectedly shrank'
for model in models:
    if model.get('range') == 'FloorCare':
        views = {v.get('view') for v in model.get('reference_image_queries',[]) if isinstance(v,dict)}
        assert len(views) >= 8, f"Insufficient views for {model.get('model')}"

build = (root/'app/build.gradle.kts').read_text(encoding='utf-8')
assert 'versionCode = 58' in build and 'versionName = "3.27.0-alpha"' in build
print(f'ALFA 3.27 checks passed: {len(models)} Numatic models, {len(expanded.get("models",[]))} expanded models, 3 NUC 244NX OEM diagram links, Room+assets catalog merge, OCR-independent visual candidate retrieval.')
