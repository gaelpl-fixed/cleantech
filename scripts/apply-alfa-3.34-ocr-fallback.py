from pathlib import Path
import re, sys

app = Path(sys.argv[1])
main = app / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")
old = '''    val source = (if (preferred.isNotEmpty()) preferred else catalog)
        .distinctBy { "${it.brand.trim().lowercase()}|${it.model.trim().lowercase()}" }'''
new = '''    // OCR hits are useful hints, not a hard filter: OCR can read a serial label,
    // a logo, or a nearby object as a model. Merge them with the visual-family
    // catalog before round-robin selection so one bad OCR hit cannot hide the
    // correct machine or exclude other manufacturers.
    val source = (preferred + catalog)
        .distinctBy { "${it.brand.trim().lowercase()}|${it.model.trim().lowercase()}" }'''
if source.count(old) != 1:
    raise SystemExit(f"candidate merge anchor expected once, found {source.count(old)}")
source = source.replace(old, new, 1)
main.write_text(source, encoding="utf-8")

build = app / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, code_count = re.subn(r"versionCode\\s*=\\s*\\d+", "versionCode = 65", config, count=1)
config, name_count = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.34.0-alpha"', config, count=1)
if code_count != 1 or name_count != 1:
    raise SystemExit(f"version metadata anchors failed: code={code_count}, name={name_count}")
build.write_text(config, encoding="utf-8")
print("ALFA 3.34: OCR candidates are prioritized but never suppress the wider catalog; version 3.34.0-alpha / code 65.")
