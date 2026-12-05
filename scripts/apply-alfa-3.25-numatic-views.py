from pathlib import Path
import json, re, sys

root = Path(sys.argv[1])
assets = root / 'app/src/main/assets'
path = assets / 'numatic_models.json'
data = json.loads(path.read_text(encoding='utf-8'))
view_templates = {
    'front': 'front full machine view', 'rear': 'rear full machine view',
    'left': 'left side profile', 'right': 'right side profile',
    'handle': 'operator handle close up', 'control-panel': 'operator control panel close up',
    'recovery-tank': 'recovery waste water tank detail',
    'clean-water-tank': 'clean water tank detail', 'brush-deck': 'brush deck underside detail',
    'squeegee': 'squeegee assembly detail', 'nameplate': 'rating plate serial number close up',
}
added = 0
for model in data.get('models', []):
    if model.get('range') != 'FloorCare': continue
    brand, name = model.get('brand', 'Numatic').strip(), model.get('model', '').strip()
    if not name: continue
    existing = model.setdefault('reference_image_queries', [])
    views = {str(item.get('view', '')).lower() for item in existing if isinstance(item, dict)}
    for view, description in view_templates.items():
        if view not in views:
            existing.append({'view': view, 'query': f'{brand} {name} {description}'})
            added += 1
    terms = model.setdefault('visual_search_terms', [])
    for term in (f'{brand} {name} floor cleaning machine', f'{brand} {name} scrubber dryer'):
        if term not in terms: terms.append(term)
data['dataset_version'] = '2026-12-05'
note = 'View prompts are model-specific retrieval queries, not embedded photographs or proof of identity. Confirm exact suffix and rating plate; NUC 244NX and 244NX-RC remain separate models.'
if note not in data.get('matching_notes', ''):
    data['matching_notes'] = (data.get('matching_notes', '') + ' ' + note).strip()
path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
build = root / 'app/build.gradle.kts'
config = build.read_text(encoding='utf-8')
config, a = re.subn(r'versionCode\\s*=\\s*\\d+', 'versionCode = 56', config, count=1)
config, b = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.25.0-alpha"', config, count=1)
if a != 1 or b != 1: raise SystemExit('Could not update ALFA 3.25 version metadata')
build.write_text(config, encoding='utf-8')
print(f'Added {added} Numatic FloorCare view prompts; version 3.25.0-alpha')
