from pathlib import Path
import json, sys
root = Path(sys.argv[1])
models = json.loads((root/'app/src/main/assets/numatic_models.json').read_text(encoding='utf-8'))['models']
by_name = {m.get('model'): m for m in models}
for name in ('NUC 244NX', '244NX-RC'):
    if name not in by_name: raise SystemExit(f'Missing separate Numatic entry: {name}')
for m in models:
    if m.get('range') == 'FloorCare':
        views = {v.get('view') for v in m.get('reference_image_queries', []) if isinstance(v, dict)}
        if len(views) < 8: raise SystemExit(f"Insufficient view prompts for {m.get('model')}: {len(views)}")
        if not m.get('visual_search_terms'): raise SystemExit(f"Missing visual terms for {m.get('model')}")
print(f"Validated {len(models)} Numatic models; {sum(m.get('range') == 'FloorCare' for m in models)} FloorCare entries have multi-view prompts.")
