from pathlib import Path
import json, sys

root = Path(sys.argv[1])
path = root / "app/src/main/java/pl/cleantech/app/OfflineCatalogSeeder.kt"
src = path.read_text(encoding="utf-8")
assert "Niepotwierdzone dopasowanie OEM do NUC 244NX-RC" in src
assert "Niepotwierdzona wspólna część NUC/RC" in src
assert "if (rcOem != null && rcOem.length() > 0) issues += \"Podejrzane współdzielenie OEM" not in src

assets = root / "app/src/main/assets"
idx = json.loads((assets / "machine_parts_index.json").read_text(encoding="utf-8"))["models"]
by = {(x["brand"].lower(), x["model"].lower()): x for x in idx}
for key, alias, minimum in [
    (("numatic", "nuc 244nx"), "NUC 244NX", 60),
    (("numatic", "244nx-rc"), "244NX-RC", 40),
    (("taski", "swingo 455"), "swingo 455", 4),
]:
    row = by[key]
    parts = row.get("verified_oem_parts", [])
    assert len(parts) >= minimum
    for item in parts:
        fitment = item.get("fitment_models")
        if fitment is not None:
            assert alias in fitment, f"fitment alias missing for {key}/{item.get('part_number')}"
        if key == ("numatic", "244nx-rc"):
            assert fitment and "244NX-RC" in fitment, f"RC entry lacks explicit fitment: {item.get('part_number')}"
print("ALFA 3.78 RC FITMENT VALIDATION PASSED: no blanket RC rejection; exact model fitment metadata is retained and validated.")
