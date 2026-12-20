#!/usr/bin/env python3
from pathlib import Path
import re,sys
app=Path(sys.argv[1])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
s=main.read_text(encoding="utf-8")
old="val fullImage = InputImage.fromFilePath(context, uri)"
new="val fullImage = InputImage.fromBitmap(sourceBitmap, 0)"
if s.count(old)==1:
    s=s.replace(old,new,1)
elif s.count(new)==1:
    print("ALFA 3.99: bounded sourceBitmap ML input already present from ALFA 3.93; retained.")
else:
    raise SystemExit(f"ALFA 3.99: expected exactly one bounded or original ML input, found original={s.count(old)}, bounded={s.count(new)}")
old_cleanup="releaseBitmaps(ocrBitmap, croppedBitmap)\n                    ocrDone = true"
new_cleanup="if (croppedBitmap !== sourceBitmap) releaseBitmaps(ocrBitmap, croppedBitmap) else releaseBitmaps(ocrBitmap)\n                    ocrDone = true"
if s.count(old_cleanup)!=1: raise SystemExit("ALFA 3.99: OCR bitmap cleanup anchor missing")
s=s.replace(old_cleanup,new_cleanup,1)
main.write_text(s,encoding="utf-8")
build=app/"app/build.gradle.kts"
b=build.read_text(encoding="utf-8")
b,n1=re.subn(r"versionCode\s*=\s*130","versionCode = 131",b,count=1)
b,n2=re.subn(r'versionName\s*=\s*"3.98.0-alpha"','versionName = "3.99.0-alpha"',b,count=1)
if n1!=1 or n2!=1: raise SystemExit(f"ALFA 3.99: version anchors mismatch {n1}/{n2}")
build.write_text(b,encoding="utf-8")
print("ALFA 3.99 applied: OCR, barcode and visual labeling all use the bounded 1200px preview bitmap; OCR cleanup preserves the shared source bitmap until the final ML Kit stage; version 131.")
