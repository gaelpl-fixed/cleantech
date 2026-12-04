from pathlib import Path
import re, shutil, sys

repo = Path(sys.argv[1])
root = Path(sys.argv[2])
source = repo / "data/numatic_models.json"
if not source.is_file():
    raise SystemExit("Missing Numatic model database.")
assets = root / "app/src/main/assets"
assets.mkdir(parents=True, exist_ok=True)
shutil.copy2(source, assets / "numatic_models.json")

# Keep the release version explicit for this catalog-packaging milestone.
gradle = root / "app/build.gradle.kts"
text = gradle.read_text(encoding="utf-8")
text, c1 = re.subn(r"versionCode\\s*=\\s*\\d+", "versionCode = 44", text, count=1)
text, c2 = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.13.0-alpha"', text, count=1)
if c1 != 1 or c2 != 1:
    raise SystemExit("Could not safely set ALFA 3.13 version metadata.")
gradle.write_text(text, encoding="utf-8")
print("Packaged Numatic model catalog as app/src/main/assets/numatic_models.json.")
