from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "app/src/main/java/pl/cleantech/app/OfflineCatalogSeeder.kt"
text = path.read_text(encoding="utf-8")
old = '''    val rcOem = partRows[rcId]?.optJSONArray("verified_oem_parts")
    if (rcOem != null && rcOem.length() > 0) issues += "Podejrzane współdzielenie OEM: NUC 244NX-RC"
'''
new = '''    val rcOem = partRows[rcId]?.optJSONArray("verified_oem_parts")
    if (rcOem != null) for (i in 0 until rcOem.length()) {
        val item = rcOem.optJSONObject(i) ?: continue
        val number = item.optString("part_number")
        val fitment = item.optJSONArray("fitment_models")
        val explicitlyFitsRc = fitment != null && (0 until fitment.length()).any {
            fitment.optString(it).trim().equals("244NX-RC", ignoreCase = true)
        }
        if (!explicitlyFitsRc) issues += "Niepotwierdzone dopasowanie OEM do NUC 244NX-RC: $number"
    }
    if (rcOem != null && rcOem.length() > 0) {
        val rcNumbers = (0 until rcOem.length()).mapNotNull { rcOem.optJSONObject(it)?.optString("part_number") }.toSet()
        val plainNumbers = plainOem?.let { array -> (0 until array.length()).mapNotNull { array.optJSONObject(it)?.optString("part_number") }.toSet() } ?: emptySet()
        val sourceDoc = read("numatic_nuc244nx_oem_parts.json").getJSONArray("parts")
        for (number in rcNumbers.intersect(plainNumbers)) {
            val sourceItem = (0 until sourceDoc.length()).mapNotNull { sourceDoc.optJSONObject(it) }
                .firstOrNull { it.optString("number") == number }
            val aliases = sourceItem?.optJSONArray("machine_models")
            val explicitlyShared = aliases != null && (0 until aliases.length()).any { aliases.optString(it).equals("NUC 244NX", true) } &&
                (0 until (aliases?.length() ?: 0)).any { aliases?.optString(it)?.equals("244NX-RC", true) == true }
            if (!explicitlyShared) issues += "Niepotwierdzona wspólna część NUC/RC: $number"
        }
    }
'''
if text.count(old) != 1:
    raise SystemExit(f"Expected one RC integrity block, found {text.count(old)}")
text = text.replace(old, new)
path.write_text(text, encoding="utf-8")
print("ALFA 3.78 RC integrity validator updated: RC OEM entries require explicit fitment_models; shared numbers require OEM source to list both variants.")
