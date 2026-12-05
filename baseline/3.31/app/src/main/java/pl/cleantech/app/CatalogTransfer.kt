package pl.cleantech.app

import org.json.JSONArray
import org.json.JSONObject

/** Portable, versioned backup format. No OEM verification is implied by importing a record. */
internal object CatalogTransfer {
    data class Backup(val machines: List<MachineEntity>, val parts: List<PartEntity>, val compatibility: List<CompatibilityEntity> = emptyList(), val serviceRecords: List<ServiceRecordEntity> = emptyList(), val serviceStates: List<MachineServiceStateEntity> = emptyList(), val machineFaults: List<MachineFaultEntity> = emptyList())

    fun backupJson(machines: List<MachineEntity>, parts: List<PartEntity>, compatibility: List<CompatibilityEntity> = emptyList(), serviceRecords: List<ServiceRecordEntity> = emptyList(), serviceStates: List<MachineServiceStateEntity> = emptyList(), machineFaults: List<MachineFaultEntity> = emptyList()): String {
        val root = JSONObject()
        root.put("format", "AML-CleanTech-Catalog")
        root.put("schemaVersion", 5)
        root.put("createdAt", System.currentTimeMillis())
        root.put("machines", JSONArray().apply {
            machines.forEach { m -> put(JSONObject().apply {
                put("machineId", m.machineId); put("brand", m.brand); put("model", m.model)
                put("type", m.type); put("productGroup", m.productGroup); put("note", m.note)
                put("variant", m.variant); put("specsText", m.specsText); put("dataStatus", m.dataStatus)
                put("serialNumberFrom", m.serialNumberFrom); put("serialNumberTo", m.serialNumberTo)
            }) }
        })
        root.put("parts", JSONArray().apply {
            parts.forEach { p -> put(JSONObject().apply {
                put("partId", p.partId); put("brand", p.brand); put("model", p.model)
                put("number", p.number); put("name", p.name); put("status", p.status)
                put("category", p.category); put("compatibility", p.compatibility)
                put("assembly", p.assembly); put("recordType", p.recordType)
                put("variant", p.variant); put("serialNumberFrom", p.serialNumberFrom)
                put("serialNumberTo", p.serialNumberTo); put("verificationSource", p.verificationSource)
            }) }
        })
        root.put("compatibility", JSONArray().apply {
            compatibility.forEach { c -> put(JSONObject().apply {
                put("compatibilityId", c.compatibilityId); put("machineId", c.machineId); put("partId", c.partId)
                put("variant", c.variant); put("serialNumberFrom", c.serialNumberFrom); put("serialNumberTo", c.serialNumberTo)
                put("assembly", c.assembly); put("verificationStatus", c.verificationStatus)
                put("verificationSource", c.verificationSource); put("note", c.note); put("diagramPosition", c.diagramPosition)
            }) }
        })
        root.put("serviceRecords", JSONArray().apply {
            serviceRecords.forEach { r -> put(JSONObject().apply {
                put("recordId", r.recordId); put("machineId", r.machineId); put("performedAt", r.performedAt)
                put("category", r.category); put("title", r.title); put("description", r.description)
                put("partsNumbers", r.partsNumbers); put("meterHours", r.meterHours); put("cost", r.cost); put("currency", r.currency)
                put("technician", r.technician); put("nextServiceDate", r.nextServiceDate)
            }) }
        })
        root.put("machineServiceStates", JSONArray().apply {
            serviceStates.forEach { state -> put(JSONObject().apply {
                put("machineId", state.machineId); put("status", state.status); put("nextServiceDate", state.nextServiceDate)
                put("serviceIntervalHours", state.serviceIntervalHours); put("lastServiceHours", state.lastServiceHours)
                put("currentMeterHours", state.currentMeterHours); put("faultNote", state.faultNote); put("updatedAt", state.updatedAt)
            }) }
        })
        root.put("machineFaults", JSONArray().apply {
            machineFaults.forEach { f -> put(JSONObject().apply {
                put("faultId", f.faultId); put("machineId", f.machineId); put("reportedAt", f.reportedAt)
                put("title", f.title); put("description", f.description); put("priority", f.priority)
                put("status", f.status); put("resolution", f.resolution); put("partsNumbers", f.partsNumbers); put("technician", f.technician)
            }) }
        })
        return root.toString(2)
    }

    fun parseBackup(source: String): Backup {
        val root = JSONObject(source)
        require(root.optString("format") == "AML-CleanTech-Catalog") { "To nie jest kopia AML CleanTech." }
        require(root.optInt("schemaVersion", -1) in 1..5) { "Nieobsługiwana wersja formatu kopii." }
        val machines = mutableListOf<MachineEntity>()
        val machineArray = root.optJSONArray("machines") ?: JSONArray()
        for (i in 0 until machineArray.length()) {
            val o = machineArray.getJSONObject(i)
            val brand = o.getString("brand").trim(); val model = o.getString("model").trim()
            if (brand.isNotEmpty() && model.isNotEmpty()) machines += MachineEntity(
                machineId = "${brand.lowercase()}|${model.lowercase()}",
                brand = brand, model = model, type = o.optString("type", "Walk-Behind"),
                productGroup = o.optString("productGroup", "Maszyny specjalistyczne"),
                note = o.optString("note"), variant = o.optString("variant"),
                specsText = o.optString("specsText"), dataStatus = o.optString("dataStatus", "Import – wymaga weryfikacji"),
                serialNumberFrom = o.optString("serialNumberFrom"), serialNumberTo = o.optString("serialNumberTo")
            )
        }
        val parts = mutableListOf<PartEntity>()
        val partArray = root.optJSONArray("parts") ?: JSONArray()
        for (i in 0 until partArray.length()) {
            val o = partArray.getJSONObject(i)
            val brand = o.optString("brand").trim(); val number = o.optString("number").trim()
            if (brand.isNotEmpty() && number.isNotEmpty()) parts += PartEntity(
                partId = "${brand.lowercase()}|$number",
                brand = brand, model = o.optString("model"), number = number,
                name = o.optString("name"), status = o.optString("status", "Do weryfikacji"),
                category = o.optString("category", "Część"),
                compatibility = o.optString("compatibility", "Potwierdź wariant i numer seryjny"),
                assembly = o.optString("assembly", "Zespół nieprzypisany"),
                recordType = o.optString("recordType", "Import użytkownika"), variant = o.optString("variant"),
                serialNumberFrom = o.optString("serialNumberFrom"), serialNumberTo = o.optString("serialNumberTo"),
                verificationSource = o.optString("verificationSource")
            )
        }
        val compatibility = mutableListOf<CompatibilityEntity>()
        val compatibilityArray = root.optJSONArray("compatibility") ?: JSONArray()
        for (i in 0 until compatibilityArray.length()) {
            val o = compatibilityArray.getJSONObject(i)
            val machineId = o.optString("machineId").trim()
            val partId = o.optString("partId").trim()
            if (machineId.isNotBlank() && partId.isNotBlank()) {
                val variant = o.optString("variant")
                val serialFrom = o.optString("serialNumberFrom")
                val serialTo = o.optString("serialNumberTo")
                val identity = listOf(machineId, partId, variant, serialFrom, serialTo).joinToString("|")
                compatibility += CompatibilityEntity(identity, machineId, partId, variant, serialFrom, serialTo,
                    o.optString("assembly", "Zespół nieprzypisany"), o.optString("verificationStatus", "Do weryfikacji"),
                    o.optString("verificationSource"), o.optString("note"), o.optString("diagramPosition"))
            }
        }
        val serviceRecords = mutableListOf<ServiceRecordEntity>()
        val serviceArray = root.optJSONArray("serviceRecords") ?: JSONArray()
        for (i in 0 until serviceArray.length()) {
            val o = serviceArray.getJSONObject(i)
            val machineId = o.optString("machineId").trim()
            val title = o.optString("title").trim()
            if (machineId.isNotBlank() && title.isNotBlank()) serviceRecords += ServiceRecordEntity(
                recordId = o.optString("recordId").ifBlank { java.util.UUID.randomUUID().toString() },
                machineId = machineId, performedAt = o.optLong("performedAt", System.currentTimeMillis()),
                category = o.optString("category", "Inne"), title = title, description = o.optString("description"),
                partsNumbers = o.optString("partsNumbers"), meterHours = o.optString("meterHours"),
                cost = o.optString("cost"), currency = o.optString("currency"), technician = o.optString("technician"), nextServiceDate = o.optString("nextServiceDate")
            )
        }
        val serviceStates = mutableListOf<MachineServiceStateEntity>()
        val stateArray = root.optJSONArray("machineServiceStates") ?: JSONArray()
        for (i in 0 until stateArray.length()) {
            val o = stateArray.getJSONObject(i)
            val machineId = o.optString("machineId").trim()
            if (machineId.isNotBlank()) serviceStates += MachineServiceStateEntity(
                machineId, o.optString("status", "Sprawna"), o.optString("nextServiceDate"),
                o.optString("serviceIntervalHours"), o.optString("lastServiceHours"),
                o.optString("currentMeterHours"), o.optString("faultNote"), o.optLong("updatedAt", System.currentTimeMillis())
            )
        }
        val machineFaults = mutableListOf<MachineFaultEntity>()
        val faultArray = root.optJSONArray("machineFaults") ?: JSONArray()
        for (i in 0 until faultArray.length()) {
            val o = faultArray.getJSONObject(i)
            val machineId = o.optString("machineId").trim()
            val title = o.optString("title").trim()
            if (machineId.isNotBlank() && title.isNotBlank()) machineFaults += MachineFaultEntity(
                faultId = o.optString("faultId").ifBlank { java.util.UUID.randomUUID().toString() },
                machineId = machineId, reportedAt = o.optLong("reportedAt", System.currentTimeMillis()), title = title,
                description = o.optString("description"), priority = o.optString("priority", "Średni"), status = o.optString("status", "Nowa"),
                resolution = o.optString("resolution"), partsNumbers = o.optString("partsNumbers"), technician = o.optString("technician")
            )
        }
        return Backup(machines, parts, compatibility, serviceRecords, serviceStates, machineFaults)
    }

    fun machinesCsv(items: List<MachineEntity>): String = csv(
        listOf(listOf("brand", "model", "type", "productGroup", "note", "variant", "specsText", "dataStatus", "serialNumberFrom", "serialNumberTo")) +
            items.map { listOf(it.brand, it.model, it.type, it.productGroup, it.note, it.variant, it.specsText, it.dataStatus, it.serialNumberFrom, it.serialNumberTo) }
    )

    fun partsCsv(items: List<PartEntity>): String = csv(
        listOf(listOf("brand", "model", "number", "name", "status", "category", "compatibility", "assembly", "recordType", "variant", "serialNumberFrom", "serialNumberTo", "verificationSource")) +
            items.map { listOf(it.brand, it.model, it.number, it.name, it.status, it.category, it.compatibility, it.assembly, it.recordType, it.variant, it.serialNumberFrom, it.serialNumberTo, it.verificationSource) }
    )

    fun parseMachinesCsv(source: String): List<MachineEntity> {
        val rows = parseCsv(source)
        require(rows.isNotEmpty()) { "Plik CSV jest pusty." }
        val header = rows.first().map { it.trim().removePrefix("\uFEFF") }
        val required = listOf("brand", "model")
        require(required.all { it in header }) { "CSV maszyn musi zawierać kolumny brand i model." }
        return rows.drop(1).mapNotNull { row ->
            fun v(key: String, default: String = "") = row.getOrNull(header.indexOf(key)).orEmpty().ifBlank { default }
            val brand = v("brand").trim(); val model = v("model").trim()
            if (brand.isBlank() || model.isBlank()) null else MachineEntity(
                "${brand.lowercase()}|${model.lowercase()}", brand, model, v("type", "Walk-Behind"),
                v("productGroup", "Maszyny specjalistyczne"), v("note"), v("variant"), v("specsText"),
                v("dataStatus", "Import CSV – wymaga weryfikacji"), v("serialNumberFrom"), v("serialNumberTo")
            )
        }
    }

    fun parsePartsCsv(source: String): List<PartEntity> {
        val rows = parseCsv(source)
        require(rows.isNotEmpty()) { "Plik CSV jest pusty." }
        val header = rows.first().map { it.trim().removePrefix("\uFEFF") }
        require(listOf("brand", "number").all { it in header }) { "CSV części musi zawierać kolumny brand i number." }
        return rows.drop(1).mapNotNull { row ->
            fun v(key: String, default: String = "") = row.getOrNull(header.indexOf(key)).orEmpty().ifBlank { default }
            val brand = v("brand").trim(); val number = v("number").trim()
            if (brand.isBlank() || number.isBlank()) null else PartEntity(
                "${brand.lowercase()}|$number", brand, v("model"), number, v("name"),
                v("status", "Do weryfikacji"), v("category", "Część"),
                v("compatibility", "Potwierdź wariant i numer seryjny"),
                v("assembly", "Zespół nieprzypisany"), v("recordType", "Import CSV"), v("variant"),
                v("serialNumberFrom"), v("serialNumberTo"), v("verificationSource")
            )
        }
    }

    private fun csv(rows: List<List<String>>): String = "\uFEFF" + rows.joinToString("\r\n") { row ->
        row.joinToString(",") { value -> "\"${value.replace("\"", "\"\"")}\"" }
    }

    /** RFC-4180-style parser supporting quoted commas, quotes and line breaks. */
    private fun parseCsv(input: String): List<List<String>> {
        val rows = mutableListOf<List<String>>()
        var row = mutableListOf<String>()
        val field = StringBuilder()
        var quoted = false
        var i = 0
        while (i < input.length) {
            val c = input[i]
            when {
                quoted && c == '"' && i + 1 < input.length && input[i + 1] == '"' -> { field.append('"'); i++ }
                c == '"' -> quoted = !quoted
                !quoted && c == ',' -> { row += field.toString(); field.setLength(0) }
                !quoted && (c == '\n' || c == '\r') -> {
                    row += field.toString(); field.setLength(0)
                    if (row.any { it.isNotEmpty() }) rows += row
                    row = mutableListOf()
                    if (c == '\r' && i + 1 < input.length && input[i + 1] == '\n') i++
                }
                else -> field.append(c)
            }
            i++
        }
        require(!quoted) { "Nieprawidłowy CSV: niedomknięty cudzysłów." }
        if (field.isNotEmpty() || row.isNotEmpty()) { row += field.toString(); rows += row }
        return rows
    }
}
