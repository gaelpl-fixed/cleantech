from pathlib import Path
import re,sys
root=Path(sys.argv[1])
audit=root/"app/src/main/java/pl/cleantech/app/CatalogIntegrityAudit.kt"
gradle=root/"app/build.gradle.kts"
s=audit.read_text(encoding="utf-8")
old='val orphanImages = images.count { it.machineId !in machineIds }'
new='''// HISTORY rows with machineId=UNASSIGNED are intentionally unassigned
        // recognition records, not broken machine references.
        val orphanImages = images.count {
            it.machineId !in machineIds && !(it.imageType == "HISTORY" && it.machineId == "UNASSIGNED")
        }'''
if old not in s: raise SystemExit("ALFA 3.91: image orphan check insertion point missing")
s=s.replace(old,new,1)
if 'imageType == "HISTORY" && it.machineId == "UNASSIGNED"' not in s: raise SystemExit("ALFA 3.91: unassigned history exemption missing")
audit.write_text(s,encoding="utf-8")
g=gradle.read_text(encoding="utf-8")
g,n1=re.subn(r"versionCode\s*=\s*122","versionCode = 123",g,count=1)
g,n2=re.subn(r'versionName\s*=\s*"3.90.0-alpha"','versionName = "3.91.0-alpha"',g,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.91: version metadata not found")
gradle.write_text(g,encoding="utf-8")
print("ALFA 3.91 applied: intentional UNASSIGNED HISTORY images excluded from orphan-machine warnings; version 123.")
