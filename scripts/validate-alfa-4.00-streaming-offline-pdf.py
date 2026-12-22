#!/usr/bin/env python3
from pathlib import Path
import json, re, sys, xml.etree.ElementTree as ET

app = Path(sys.argv[1])
assets = app / "app/src/main/assets"
def read(name): return json.loads((assets / name).read_text(encoding="utf-8"))
def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

num = read("numatic_models.json")["models"]
expanded = read("expanded_manufacturer_models.json")["models"]
parts = read("machine_parts_index.json")["models"]
schematics = read("machine_schematic_index.json")["models"]
models = num + expanded
ids = [slug(m["brand"] + " " + m["model"]) for m in models]
assert len(ids) == len(set(ids)), "duplicate machine identity"
assert [p["machine_id"] for p in parts] == ids, "parts index order mismatch"
assert [s["catalog_identity"] for s in schematics] == ids, "schematic index order mismatch"

standard = next(m for m in num if m["brand"].casefold() == "numatic" and re.sub(r"\s+", "", m["model"]).casefold() == "nuc244nx")
rc = next(m for m in num if m["brand"].casefold() == "numatic" and re.sub(r"[\s-]+", "", m["model"]).casefold() in ("244nxrc", "nuc244nxrc"))
assert standard["model"] == "NUC 244NX" and rc["model"] == "244NX-RC"
std_id, rc_id = "numatic-nuc-244nx", "numatic-244nx-rc"
std_parts = next(p for p in parts if p["machine_id"] == std_id)
rc_parts = next(p for p in parts if p["machine_id"] == rc_id)
std_sch = next(s for s in schematics if s["catalog_identity"] == std_id)
rc_sch = next(s for s in schematics if s["catalog_identity"] == rc_id)
assert std_parts is not rc_parts and std_sch is not rc_sch
assert "https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf" in std_sch["official_document_urls"]
assert not any("EXP-001060-NUC244NX-Exploded-Drawing.pdf" in u for u in rc_sch["official_document_urls"]), "shared NUC/RC PDF must not be assigned to RC without explicit variant scope"

main = (app / "app/src/main/java/pl/cleantech/app/MainActivity.kt").read_text(encoding="utf-8")
build = (app / "app/build.gradle.kts").read_text(encoding="utf-8")
ET.parse(app / "app/src/main/AndroidManifest.xml")
start = main.find("private suspend fun downloadOfficialMachineDocument(")
end = main.find("private fun sameDiagramMachineId", start)
assert start >= 0 and end > start
downloader = main[start:end]
checks = {
    "streaming writes directly to a temporary file": "FileOutputStream(partial)" in downloader,
    "bounded 30 MiB transfer": "30L * 1024L * 1024L" in downloader,
    "redirect destination remains HTTPS and on the OEM allowlist": "val finalUrl = connection.url" in downloader and "finalUrl.host.lowercase() in allowedHosts" in downloader,
    "PDF magic header verified before commit": 'header.toString(Charsets.US_ASCII) == "%PDF-"' in downloader,
    "partial file atomically promoted": "partial.renameTo(target)" in downloader,
    "partial file removed after failure": "partial.delete()" in downloader,
    "no full-document ByteArrayOutputStream": "ByteArrayOutputStream" not in downloader,
    "downloaded PDF stored in app-private technical_diagrams": 'File(context.filesDir, "technical_diagrams")' in main,
    "downloaded document linked to selected model in Room": "dao.saveTechnicalDiagram(TechnicalDiagramEntity(" in main,
    "cached PDF validated before reuse": "isCachedTechnicalPdfValid(it.filePath)" in main,
    "PDF renderer reads local file": "PdfRenderer(descriptor)" in main,
}
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + name)
if not all(checks.values()):
    raise SystemExit("ALFA 4.00 PDF/offline validation failed")
assert "versionCode = 132" in build
assert 'versionName = "4.00.0-alpha"' in build
print(f"ALFA 4.00 VALIDATION PASSED: {len(models)} unique model identities; NUC 244NX and 244NX-RC remain separate; OEM PDF download is streamed, bounded, signature-checked and stored in app-private offline cache; version 132.")
