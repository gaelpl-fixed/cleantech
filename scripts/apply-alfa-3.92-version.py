from pathlib import Path
import re, sys
root=Path(sys.argv[1])
p=root/"app/build.gradle.kts"
s=p.read_text(encoding="utf-8")
s,n1=re.subn(r"versionCode\\s*=\\s*123", "versionCode = 124", s, count=1)
s,n2=re.subn(r'versionName\\s*=\\s*"3.91.0-alpha"', 'versionName = "3.92.0-alpha"', s, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit("ALFA 3.92: expected 3.91 version metadata not found")
p.write_text(s,encoding="utf-8")
print("ALFA 3.92 applied: catalog fitment validation release version 124.")
