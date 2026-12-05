from pathlib import Path
import json, sys
root = Path(sys.argv[1])
files = [root/'app/src/main/assets/numatic_models.json', root/'app/src/main/assets/expanded_manufacturer_models.json']
total = 0
for path in files:
    if not path.exists(): raise SystemExit(f'Missing catalog asset: {path}')
    data = json.loads(path.read_text(encoding='utf-8'))
    models = data.get('models')
    if not isinstance(models, list): raise SystemExit(f'Invalid models array in {path.name}')
    for item in models:
        if not item.get('brand') or not item.get('model'): raise SystemExit(f'Missing brand/model in {path.name}')
        for q in item.get('visual_search_terms', []):
            if not isinstance(q, str) or not q.strip(): raise SystemExit(f'Invalid visual term in {path.name}')
        for v in item.get('reference_image_queries', []):
            if not isinstance(v, dict) or not v.get('view') or not v.get('query'): raise SystemExit(f'Invalid reference view in {path.name}')
    total += len(models)
    print(f'{path.name}: {len(models)} models; schema valid')
numatic = json.loads(files[0].read_text(encoding='utf-8'))['models']
nuc = next((m for m in numatic if m.get('model') == 'NUC 244NX'), None)
rc = next((m for m in numatic if m.get('model') == '244NX-RC'), None)
if not nuc or not rc: raise SystemExit('NUC 244NX and 244NX-RC must remain separate catalog entries')
views = {v.get('view') for v in nuc.get('reference_image_queries', [])}
required = {'front','rear','left','right','handle','brush-deck','nameplate'}
if required - views: raise SystemExit('NUC 244NX missing views: ' + ', '.join(sorted(required-views)))
print(f'Validated {total} indexed models; NUC 244NX has {len(views)} view prompts and remains distinct from 244NX-RC.')