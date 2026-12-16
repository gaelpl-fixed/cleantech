#!/usr/bin/env python3
from pathlib import Path
import re,sys
app=Path(sys.argv[1])
p=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
s=p.read_text(encoding="utf-8")
old_call="AMLCleanTechApp(machineCatalog, partCatalog, dao)"
new_call="AMLCleanTechApp(machineCatalog, partCatalog, dao, database)"
old_sig="private fun AMLCleanTechApp(machineCatalog: List<Machine>, partCatalog: List<Part>, dao: CatalogDao) {"
new_sig="private fun AMLCleanTechApp(machineCatalog: List<Machine>, partCatalog: List<Part>, dao: CatalogDao, database: CatalogDatabase) {"
if new_call in s and new_sig in s:
    pass
elif old_call in s and old_sig in s:
    s=s.replace(old_call,new_call,1).replace(old_sig,new_sig,1)
else:
    raise SystemExit("ALFA 3.89.1: expected app call/signature not found; no partial change.")
p.write_text(s,encoding="utf-8")
g=app/"app/build.gradle.kts"
t=g.read_text(encoding="utf-8")
t,n1=re.subn(r"versionCode\\s*=\\s*\\d+","versionCode = 121",t,count=1)
t,n2=re.subn(r'versionName\\s*=\\s*"[^"]+"','versionName = "3.89.1-alpha"',t,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.89.1: version metadata not found.")
g.write_text(t,encoding="utf-8")
print("ALFA 3.89.1 applied: propagate Room database from MainActivity through AMLCleanTechApp into CatalogDataPage; version 121.")
