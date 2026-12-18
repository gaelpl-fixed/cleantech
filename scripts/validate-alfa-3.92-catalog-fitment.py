from pathlib import Path
import json, re, sys

root = Path(sys.argv[1])
assets = root / "app/src/main/assets"
models = []
for filename in ("numatic_models.json", "expanded_manufacturer_models.json"):
    payload = json.loads((assets / filename).read_text(encoding="utf-8"))
    models.extend(payload["models"])

def norm(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value).lower()).strip()

canonical = {}
for machine in models:
    brand = norm(machine.get("brand", ""))
    model = norm(machine.get("model", ""))
    assert brand and model, "Machine row has empty brand/model"
    key = (brand, model)
    assert key not in canonical, f"Duplicate canonical machine identity: {key}"
    canonical[key] = machine.get("model", "")

parts_payload = json.loads((assets / "machine_parts_index.json").read_text(encoding="utf-8"))
parts_rows = parts_payload["models"]
assert len(parts_rows) == len(models), "Parts index/model count mismatch"
assert len({row.get("machine_id") for row in parts_rows}) == len(parts_rows), "Duplicate machine_id in parts index"

machine_keys = [(norm(m.get("brand", "")), norm(m.get("model", ""))) for m in models]
part_keys = [(norm(p.get("brand", "")), norm(p.get("model", ""))) for p in parts_rows]
assert machine_keys == part_keys, "Parts index order or model identity mismatch"

checked = 0
unresolved_fitment = []
for row in parts_rows:
    brand = norm(row.get("brand", ""))
    model = norm(row.get("model", ""))
    assert (brand, model) in canonical, f"Parts row references unknown model: {row.get('brand')} {row.get('model')}"
    for part in row.get("verified_oem_parts", []):
        checked += 1
        fitment = part.get("fitment_models")
        if fitment is not None:
            assert isinstance(fitment, list) and fitment, f"Empty/invalid fitment_models for {row.get('model')} / {part.get('part_number')}"
            normalized_fitment = {norm(x) for x in fitment}
            assert model in normalized_fitment, f"Part fitment does not include owning model: {row.get('model')} / {part.get('part_number')}"
            known_models = {k[1] for k in canonical if k[0] == brand}
            for fit_model in fitment:
                if norm(fit_model) not in known_models:
                    # Preserve source-listed fitment verbatim; do not silently map
                    # truncated/ambiguous aliases to another machine identity.
                    unresolved_fitment.append((row.get("brand"), row.get("model"), part.get("part_number"), fit_model))


# Keep the two Numatic identities distinct; shared part families do not imply shared OEM fitment.
nuc = next(m for m in models if norm(m.get("brand")) == "numatic" and norm(m.get("model")) == "nuc 244nx")
rc = next(m for m in models if norm(m.get("brand")) == "numatic" and norm(m.get("model")) in {"244nx rc", "nuc 244nx rc"})
assert norm(nuc["model"]) != norm(rc["model"])
assert "rc" not in norm(nuc["model"]) and "rc" in norm(rc["model"])

print(f"ALFA 3.92 CATALOG FITMENT STRUCTURE PASSED: {len(models)} unique machine rows; {len(parts_rows)} ordered parts rows; {checked} OEM part records inspected; NUC 244NX and NUC 244NX-RC remain separate.")
if unresolved_fitment:
    print(f"ALFA 3.92 WARNING: {len(unresolved_fitment)} source-listed fitment aliases are not canonical model names; preserved without automatic reassignment.")
    for item in unresolved_fitment[:20]:
        print("UNRESOLVED FITMENT:", item)
