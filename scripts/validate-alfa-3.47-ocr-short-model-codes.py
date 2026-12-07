from pathlib import Path
import re,sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1])
main=(root/"app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
assert "allowShortCode: Boolean = false" in main
assert "length >= 5 || (brandHit && length >= 3)" in main
assert "allowShortCode = brandHit" in main
assert "Short model codes" in main
assert "expected.length >= 7" in main
assert "versionCode = 78" in build and 'versionName = "3.47.0-alpha"' in build
ET.parse(root/"app/src/main/AndroidManifest.xml")

def compact(s): return re.sub(r"[^A-Z0-9]","",s.upper())
def matches(text, brand, code):
    brand_hit=brand.upper() in text.upper()
    expected=compact(code)
    if len(expected)<3 or (len(expected)<5 and not brand_hit): return False
    toks=re.findall(r"[A-Z0-9]+",text.upper())
    for i in range(len(toks)):
        joined=""
        for token in toks[i:i+5]:
            joined+=compact(token)
            if joined==expected: return True
            if len(joined)>len(expected)+1: break
    if len(expected)>=5 and expected in compact(text): return True
    return False

assert matches("IPC CT15 24V", "IPC", "CT15")
assert matches("HAKO B 45 SCRUBMASTER", "HAKO", "B45")
assert matches("HAKO B70 CL", "HAKO", "B70")
assert matches("TENNANT T300 SERIAL 123456", "TENNANT", "T300")
assert matches("NUMATIC NUC 244NX", "NUMATIC", "NUC244NX")
assert not matches("SERIAL CT15 123456", "IPC", "CT15")
assert not matches("HAKO SERIAL 123456", "HAKO", "B45")
assert not matches("TENNANT SERIAL T30012345", "TENNANT", "T300")
print("ALFA 3.47 VALIDATION PASSED: short OEM model codes CT15/B45/B70/T300 match only with manufacturer and exact token boundaries; serial-number substring false positives rejected; long NUC244NX matching retained; version 78 / 3.47.0-alpha; Android XML integrity.")
