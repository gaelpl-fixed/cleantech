package pl.cleantech.app

import android.os.Bundle
import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.content.ContextCompat
import android.net.Uri
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Matrix
import android.graphics.Canvas as AndroidCanvas
import android.graphics.Paint
import android.graphics.pdf.PdfRenderer
import android.graphics.pdf.PdfDocument
import android.os.ParcelFileDescriptor
import androidx.core.content.FileProvider
import androidx.compose.foundation.Image
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.geometry.Offset
import java.io.File
import java.io.FileOutputStream
import java.util.UUID
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import com.google.mlkit.vision.label.ImageLabeling
import com.google.mlkit.vision.label.defaults.ImageLabelerOptions
import com.google.mlkit.vision.barcode.BarcodeScanning
import com.google.mlkit.vision.barcode.common.Barcode
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.launch
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.ui.unit.sp
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.Alignment
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.background
import androidx.compose.animation.core.tween
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.scaleOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.fadeIn
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.AnnotatedString
import coil.compose.AsyncImage

private data class OnlineMachineImage(
    val title: String,
    val thumbnailUrl: String,
    val pageUrl: String,
    val license: String,
    val artist: String
)

/** Public Wikimedia Commons search. Only search terms leave the device; the user's photo is never uploaded. */
private suspend fun searchOnlineMachineImages(query: String): List<OnlineMachineImage> = withContext(Dispatchers.IO) {
    val encoded = URLEncoder.encode(query, "UTF-8")
    val endpoint = "https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch=$encoded&gsrnamespace=6&gsrlimit=8&prop=imageinfo|info&inprop=url&iiprop=url|extmetadata&iiurlwidth=480&format=json"
    val connection = (URL(endpoint).openConnection() as HttpURLConnection).apply {
        requestMethod = "GET"
        connectTimeout = 12000
        readTimeout = 15000
        setRequestProperty("User-Agent", "AML-CleanTech-by-GAEL/3.5 (Android app)")
    }
    try {
        if (connection.responseCode !in 200..299) throw IllegalStateException("Serwis zdjęć zwrócił HTTP ${connection.responseCode}")
        val body = connection.inputStream.bufferedReader(Charsets.UTF_8).use { it.readText() }
        val pages = JSONObject(body).optJSONObject("query")?.optJSONObject("pages") ?: return@withContext emptyList()
        val results = mutableListOf<OnlineMachineImage>()
        val keys = pages.keys()
        while (keys.hasNext()) {
            val page = pages.optJSONObject(keys.next()) ?: continue
            val info = page.optJSONArray("imageinfo")?.optJSONObject(0) ?: continue
            val meta = info.optJSONObject("extmetadata")
            fun metaValue(key: String): String = meta?.optJSONObject(key)?.optString("value", "")
                ?.replace(Regex("<[^>]*>"), "")?.replace("&amp;", "&")?.trim().orEmpty()
            val thumb = info.optString("thumburl", "")
            val pageUrl = info.optString("descriptionurl", "")
            if (thumb.isNotBlank() && pageUrl.startsWith("https://")) {
                results += OnlineMachineImage(page.optString("title", "Zdjęcie maszyny"), thumb, pageUrl, metaValue("LicenseShortName"), metaValue("Artist"))
            }
        }
        results
    } finally { connection.disconnect() }
}

 
/** Runs several metadata-only Commons searches and merges results without uploading the user's photo. */
private suspend fun searchOnlineMachineImagesMulti(queries: List<String>): List<OnlineMachineImage> = withContext(Dispatchers.IO) {
    val merged = linkedMapOf<String, OnlineMachineImage>()
    queries.filter { it.isNotBlank() }.distinct().take(7).forEach { query ->
        runCatching { searchOnlineMachineImages(query) }.getOrDefault(emptyList()).forEach { image ->
            merged.putIfAbsent(image.pageUrl, image)
        }
        if (merged.size >= 24) return@withContext merged.values.take(24)
    }
    merged.values.take(24).toList()
}


/** Downloads a selected Commons thumbnail and stores a local visual reference for a manually confirmed model. */
private suspend fun saveOnlineMachineReference(url: String, target: File): String = withContext(Dispatchers.IO) {
    require(url.startsWith("https://")) { "Dozwolone są wyłącznie bezpieczne adresy HTTPS." }
    val connection = (URL(url).openConnection() as HttpURLConnection).apply {
        requestMethod = "GET"
        connectTimeout = 12000
        readTimeout = 20000
        setRequestProperty("User-Agent", "AML-CleanTech-by-GAEL/3.6 (Android app)")
    }
    try {
        if (connection.responseCode !in 200..299) error("Serwer zdjęć zwrócił HTTP ${connection.responseCode}.")
        val bytes = connection.inputStream.use { it.readBytes() }
        require(bytes.isNotEmpty() && bytes.size <= 12 * 1024 * 1024) { "Plik zdjęcia jest pusty albo przekracza 12 MB." }
        val bitmap = BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
            ?: error("Pobrany plik nie jest prawidłowym obrazem.")
        try {
            target.parentFile?.mkdirs()
            FileOutputStream(target).use { output ->
                check(bitmap.compress(Bitmap.CompressFormat.JPEG, 90, output)) { "Nie udało się zapisać obrazu." }
            }
            computeVisualHash(bitmap)
        } finally { bitmap.recycle() }
    } finally { connection.disconnect() }
}


private fun isReusableCommonsLicense(value: String): Boolean {
    val license = value.lowercase().replace(" ", "")
    if (license.contains("nc") || license.contains("nd")) return false
    return license.contains("cc0") || license.contains("publicdomain") ||
        license.contains("cc-by") || license.contains("ccby")
}
private fun inferReferenceViewFromTitle(title: String): String {
    val value = title.lowercase()
    return when {
        "front" in value || "frontal" in value -> "Przód"
        "rear" in value || "back view" in value -> "Tył"
        "left side" in value || "left profile" in value -> "Lewy bok"
        "right side" in value || "right profile" in value -> "Prawy bok"
        "handle" in value || "control" in value || "dashboard" in value -> "Panel sterowania"
        "brush" in value || "deck" in value -> "Głowica szczotek"
        "squeegee" in value || "suction" in value -> "Belka ssąca"
        "nameplate" in value || "serial" in value || "rating plate" in value -> "Tabliczka znamionowa"
        "battery" in value -> "Komora akumulatorów"
        "tank" in value -> "Zbiorniki"
        else -> "Widok ogólny"
    }
}
private data class OnlineVisualCandidate(
    val title: String,
    val pageUrl: String,
    val license: String,
    val similarity: Int
)

private data class OfficialNumaticDiagram(val title: String, val assembly: String, val url: String)
private val nuc244NxOfficialDiagrams = listOf(
    OfficialNumaticDiagram("NUC 244NX / 244NX-R / 244NX-RC – rysunek rozstrzelony OEM Rev A15 (63 pozycje)", "Zespoły, warianty i numery części", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    OfficialNumaticDiagram("NUC 244NX – oficjalny rysunek rozstrzelony EXP-001060", "Kompletny schemat części", "https://cdn.numatic.com/wp-content/uploads/EXP-001060-NUC244NX-Exploded-Drawing.pdf"),
    OfficialNumaticDiagram("NUC 244NX – szczegółowy diagram części, lipiec 2024", "Uchwyt, sekcja środkowa i podstawa", "https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Jul-2024.pdf"),
    OfficialNumaticDiagram("NUC 244NX – rysunek ogólny, luty 2024", "Zespół ogólny i lista części", "https://numatic.net.au/wp-content/uploads/2021/10/Detailed-exploded-diagram-NUC244NX-Feb-2024.pdf")
)
private suspend fun downloadOfficialNumaticDiagram(url: String, target: File): Long = withContext(Dispatchers.IO) {
    val parsed = URL(url)
    require(parsed.protocol == "https" && parsed.host.lowercase() in setOf("cdn.numatic.com", "numatic.net.au", "c3.thirdlight.com")) {
        "Dozwolone są wyłącznie oficjalne domeny dokumentacji Numatic."
    }
    val connection = (parsed.openConnection() as HttpURLConnection).apply {
        requestMethod = "GET"; connectTimeout = 15000; readTimeout = 30000
        instanceFollowRedirects = true
        setRequestProperty("User-Agent", "AML-CleanTech-by-GAEL/3.15 (Android app)")
    }
    try {
        if (connection.responseCode !in 200..299) error("Serwer dokumentacji zwrócił HTTP " + connection.responseCode + ".")
        val bytes = connection.inputStream.use { input ->
            val output = java.io.ByteArrayOutputStream()
            val buffer = ByteArray(8192)
            var total = 0
            while (true) {
                val count = input.read(buffer)
                if (count < 0) break
                total += count
                require(total <= 30 * 1024 * 1024) { "Dokument przekracza limit 30 MB." }
                output.write(buffer, 0, count)
            }
            output.toByteArray()
        }
        require(bytes.size > 5 && bytes.copyOfRange(0, 5).toString(Charsets.US_ASCII) == "%PDF-") {
            "Pobrany plik nie jest prawidłowym dokumentem PDF."
        }
        target.parentFile?.mkdirs(); target.writeBytes(bytes); bytes.size.toLong()
    } finally { connection.disconnect() }
}

private fun barcodeFormatLabel(format: Int): String = when (format) {
    Barcode.FORMAT_QR_CODE -> "QR Code"
    Barcode.FORMAT_AZTEC -> "Aztec"
    Barcode.FORMAT_DATA_MATRIX -> "Data Matrix"
    Barcode.FORMAT_PDF417 -> "PDF417"
    Barcode.FORMAT_CODE_128 -> "Code 128"
    Barcode.FORMAT_CODE_39 -> "Code 39"
    Barcode.FORMAT_CODE_93 -> "Code 93"
    Barcode.FORMAT_CODABAR -> "Codabar"
    Barcode.FORMAT_EAN_8 -> "EAN-8"
    Barcode.FORMAT_EAN_13 -> "EAN-13"
    Barcode.FORMAT_ITF -> "ITF"
    Barcode.FORMAT_UPC_A -> "UPC-A"
    Barcode.FORMAT_UPC_E -> "UPC-E"
    else -> "Inny format"
}

private data class Machine(
    val brand: String,
    val model: String,
    val type: String,
    val note: String,
    val variant: String = "Wariant do ustalenia",
    val specs: List<String> = emptyList(),
    val dataStatus: String = "Dane podstawowe – wymagają weryfikacji dla numeru seryjnego",
    val productGroup: String = "Szorowarki",
    val serialNumberFrom: String = "",
    val serialNumberTo: String = ""
)
private data class Part(
    val brand: String,
    val model: String,
    val number: String,
    val name: String,
    val status: String,
    val category: String = "Część",
    val compatibility: String = "Potwierdź wariant i numer seryjny przed zamówieniem",
    val assembly: String = "Zespół nieprzypisany",
    val recordType: String = "Pozycja katalogowa",
    val variant: String = "",
    val serialNumberFrom: String = "",
    val serialNumberTo: String = "",
    val verificationSource: String = ""
)

private val manufacturers = listOf("Kärcher", "Hako", "Nilfisk", "Tennant", "TASKI", "COMAC", "Fimap", "IPC", "RCM", "Dulevo", "Numatic", "Viper", "Inny producent")
private val machineTypes = listOf("Wszystkie", "Walk-Behind", "Ride-On", "Stand-On", "Compact / Upright", "Autonomous", "Manual / Push", "Sweeper", "Single-Disc")
private val productGroups = listOf("Wszystkie grupy", "Szorowarki", "Polerki / maszyny jednotarczowe", "Zamiatarki", "Maszyny zamiatająco-szorujące", "Odkurzacze", "Odkurzacze przemysłowe", "Ekstrakcyjne do wykładzin", "Myjki ciśnieniowe", "Parownice", "Maszyny autonomiczne", "Maszyny specjalistyczne")
private val machines = listOf(
    Machine("Nilfisk", "SC430", "Walk-Behind", "Warianty 53 B – sprawdź numer seryjny"),
    Machine("Nilfisk", "SC500 53 B", "Walk-Behind", "Model z katalogiem akcesoriów"),
    Machine(
        "Nilfisk", "SC1500", "Stand-On", "Szorowarka z platformą dla operatora",
        "SC1500 – wariant i wyposażenie do potwierdzenia po numerze seryjnym",
        listOf(
            "Typ: maszyna prowadzona z platformą stojącą (Stand-On)",
            "Numer referencyjny modelu: 56104002",
            "Akcesoria i elementy robocze mogą zależeć od konfiguracji"
        ),
        "Dane referencyjne; potwierdź wariant maszyny przed doborem części"
    ),
    Machine("Nilfisk", "SC2000", "Ride-On", "Maszyna samojezdna z fotelem"),
    Machine("Kärcher", "BD 43/25 C", "Walk-Behind", "Wariant akumulatorowy"),
    Machine("Kärcher", "BD 50/70 R", "Ride-On", "Warianty wyposażenia"),
    Machine("Hako", "Scrubmaster B45", "Walk-Behind", "Warianty TB / WB / CL"),
    Machine("Hako", "Scrubmaster B70", "Walk-Behind", "Różne szerokości robocze"),
    Machine("Hako", "Scrubmaster B75 R", "Ride-On", "Maszyna samojezdna"),
    Machine("Hako", "Scrubmaster B75 i", "Autonomous", "Model autonomiczny"),
    Machine(
        "Numatic", "TT4045", "Walk-Behind", "Szorowarka prowadzona, zasilanie sieciowe",
        "TT4045G – wariant przewodowy",
        listOf("Zasilanie: 230 V", "Szerokość szczotki: 450 mm", "Zbiorniki: 40 l / 40 l", "Silnik szczotki: 1500 W", "Silnik ssący: 1200 W"),
        "Dane modelu TT4045G; potwierdź oznaczenie wykonania na tabliczce znamionowej"
    ),
    Machine(
        "Numatic", "TT4055", "Walk-Behind", "Szorowarka prowadzona, zasilanie sieciowe",
        "TT4055G – wariant przewodowy",
        listOf("Szerokość szczotki: 550 mm", "Zbiorniki: 40 l / 40 l", "Zasilanie sieciowe – sprawdź tabliczkę znamionową"),
        "Dane podstawowe modelu; moc i szczegóły wyposażenia zależą od wykonania"
    ),
    Machine(
        "Numatic", "TBL4055", "Walk-Behind", "Szorowarka prowadzona, wariant akumulatorowy",
        "TBL4055 – konfiguracja akumulatorowa",
        listOf("Napięcie układu akumulatorowego: 25,6 V", "Szerokość szczotki: 550 mm", "Zbiornik roztworu: 40 l", "Deklarowany czas pracy: ok. 98 min"),
        "Dane referencyjne; potwierdź typ i pojemność akumulatora w konkretnej konfiguracji"
    ),
    Machine(
        "Numatic", "NUC 244NX", "Compact / Upright", "Kompaktowa szorowarka pionowa",
        "Wersja akumulatorowa NX – akumulator NX300 Li-Ion",
        listOf(
            "Zasilanie: platforma akumulatorowa 36 V NX",
            "Akumulator: NX300 Li-Ion",
            "Szerokość robocza: 440 mm",
            "Szczotki: 2 × 220 mm",
            "Zbiornik roztworu: 2,2 l",
            "Zbiornik brudnej wody: 3 l",
            "Deklarowany czas pracy: do 80 min",
            "Masa: ok. 21,3 kg"
        ),
        "Dane katalogowe modelu; wyposażenie i akumulator sprawdzić w konkretnej konfiguracji"
    ),
    Machine("Kärcher", "BR 30/4 C", "Compact / Upright", "Kompaktowa szorowarka"),
    Machine("Viper", "AS380", "Compact / Upright", "Model referencyjny do weryfikacji"),
    Machine("Tennant", "CS5", "Compact / Upright", "Model referencyjny do weryfikacji"),
    // Rozszerzenie grup produktowych – nazwy rodzin/modeli wg katalogów producentów.
    Machine("Kärcher", "BDS 43/150 C / BDS 43/Orbital C", "Walk-Behind", "Maszyny jednotarczowe i orbitalne", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("Kärcher", "BDP 43/400 C", "Walk-Behind", "Wysokoobrotowa maszyna jednotarczowa do polerowania", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("Kärcher", "KM 70/20 C / KM 75/40 W", "Manual / Push", "Zamiatarki prowadzone", productGroup = "Zamiatarki"),
    Machine("Kärcher", "KM 85/50 W", "Walk-Behind", "Zamiatarka prowadzona z napędem", productGroup = "Zamiatarki"),
    Machine("Kärcher", "KM 105/180 R", "Ride-On", "Zamiatarka samojezdna", productGroup = "Zamiatarki"),
    Machine("Kärcher", "NT / T professional vacuum range", "Walk-Behind", "Odkurzacze suche oraz sucho-mokro", productGroup = "Odkurzacze"),
    Machine("Kärcher", "Puzzi 10/1 / Puzzi 30/4", "Walk-Behind", "Ekstraktory do wykładzin i tapicerki", productGroup = "Ekstrakcyjne do wykładzin"),
    Machine("Kärcher", "SG 4/4 / SGV 8/5", "Walk-Behind", "Parownice oraz urządzenia parowo-ssące", productGroup = "Parownice"),
    Machine("Kärcher", "HD / HDS professional", "Walk-Behind", "Myjki ciśnieniowe zimno- i gorącowodne", productGroup = "Myjki ciśnieniowe"),
    Machine("Kärcher", "KIRA BR 50 / BR 200 / BD 50 / BD 200", "Autonomous", "Autonomiczne roboty szorujące", productGroup = "Maszyny autonomiczne"),
    Machine("Kärcher", "KIRA CV 50", "Autonomous", "Autonomiczny odkurzacz robotyczny", productGroup = "Maszyny autonomiczne"),
    Machine("Hako", "Cleanserv SD43 / PE53", "Walk-Behind", "Maszyny jednotarczowe i polerki", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("Hako", "Cleanserv VU / VL series", "Walk-Behind", "Odkurzacze profesjonalne, sucho-mokro i przemysłowe", productGroup = "Odkurzacze przemysłowe"),
    Machine("Hako", "Cleanserv C34", "Walk-Behind", "Urządzenie do czyszczenia wykładzin", productGroup = "Ekstrakcyjne do wykładzin"),
    Machine("Hako", "Oertzen High-Pressure Cleaners", "Walk-Behind", "Profesjonalne myjki wysokociśnieniowe", productGroup = "Myjki ciśnieniowe"),
    Machine("COMAC", "Antea", "Walk-Behind", "Rodzina szorowarek prowadzonych", productGroup = "Szorowarki"),
    Machine("COMAC", "Vispa", "Compact / Upright", "Kompaktowa rodzina szorowarek", productGroup = "Szorowarki"),
    Machine("COMAC", "Omnia", "Walk-Behind", "Rodzina szorowarek prowadzonych", productGroup = "Szorowarki"),
    Machine("COMAC", "Innova", "Ride-On", "Rodzina szorowarek samojezdnych", productGroup = "Szorowarki"),
    Machine("COMAC", "Optima", "Ride-On", "Rodzina szorowarek samojezdnych", productGroup = "Szorowarki"),
    Machine("COMAC", "CS50 / CS60 / CS80", "Walk-Behind", "Rodziny zamiatarek – warianty zależne od rynku", productGroup = "Zamiatarki"),
    Machine("COMAC", "CS100 / CS110 / CS120", "Ride-On", "Rodziny zamiatarek samojezdnych", productGroup = "Zamiatarki"),
    Machine("COMAC", "Single Disc Polishers", "Walk-Behind", "Rodzina polerek jednotarczowych; dobór modelu wg katalogu regionalnego", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("COMAC", "Battery Polishers", "Walk-Behind", "Rodzina polerek akumulatorowych", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("COMAC", "Commercial / Industrial Vacuums", "Walk-Behind", "Odkurzacze komercyjne i przemysłowe", productGroup = "Odkurzacze"),
    Machine("COMAC", "Cold / Hot Pressure Washers", "Walk-Behind", "Myjki ciśnieniowe zimno- i gorącowodne", productGroup = "Myjki ciśnieniowe"),
    Machine("Fimap", "FIMOP", "Compact / Upright", "Kompaktowa szorowarka", productGroup = "Szorowarki"),
    Machine("Fimap", "Genie XS / Genie", "Compact / Upright", "Kompaktowa rodzina szorowarek", productGroup = "Szorowarki"),
    Machine("Fimap", "GL / GxL / EMx", "Walk-Behind", "Rodziny szorowarek prowadzonych", productGroup = "Szorowarki"),
    Machine("Fimap", "MxL / Mxr / Magna", "Ride-On", "Rodziny szorowarek samojezdnych", productGroup = "Szorowarki"),
    Machine("Fimap", "CB-1", "Autonomous", "Autonomiczna szorowarka", productGroup = "Maszyny autonomiczne"),
    Machine("Fimap", "FSR / FSR Hybrid / FSR7", "Ride-On", "Rodziny zamiatarek samojezdnych", productGroup = "Zamiatarki"),
    Machine("Fimap", "Broom / FSW5 / FSM", "Walk-Behind", "Rodziny zamiatarek prowadzonych", productGroup = "Zamiatarki"),
    Machine("Fimap", "FM43 / FM50 / FM70", "Walk-Behind", "Maszyny jednotarczowe; FM70 w wersji samojezdnej", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("Fimap", "Orbitizer / FM43 TP Orbital", "Walk-Behind", "Maszyny orbitalne do pielęgnacji podłóg", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("Fimap", "FV / NANO industrial vacuum range", "Walk-Behind", "Odkurzacze profesjonalne i przemysłowe", productGroup = "Odkurzacze"),
    Machine("Fimap", "FE / FB spray-extraction", "Walk-Behind", "Urządzenia do ekstrakcyjnego czyszczenia wykładzin", productGroup = "Ekstrakcyjne do wykładzin"),
    Machine("Hako", "Sweepmaster M600 / B500 / 650 / 800", "Walk-Behind", "Zamiatarki prowadzone", productGroup = "Zamiatarki"),
    Machine("Hako", "Sweepmaster B800 R / 900 R / 980 R", "Ride-On", "Zamiatarki samojezdne", productGroup = "Zamiatarki"),
    Machine("Hako", "Scrubmaster B5 / B8 / B12 / B25", "Compact / Upright", "Kompaktowe szorowarki prowadzone", productGroup = "Szorowarki"),
    Machine("Hako", "Scrubmaster B20 i / B75 i", "Autonomous", "Autonomiczne szorowarki", productGroup = "Maszyny autonomiczne"),
    Machine("Nilfisk", "FM400 H / FM400 D", "Walk-Behind", "Maszyny jednotarczowe do polerowania i pielęgnacji", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("Nilfisk", "SC25", "Autonomous", "Autonomiczna szorowarka", productGroup = "Maszyny autonomiczne"),
    Machine("Nilfisk", "SW / SR Sweeper range", "Ride-On", "Zamiatarki prowadzone i samojezdne – dobierz model z katalogu", productGroup = "Zamiatarki"),
    Machine("Nilfisk", "Carpet Extractor range", "Walk-Behind", "Ekstraktory do wykładzin i tapicerki", productGroup = "Ekstrakcyjne do wykładzin"),
    Machine("Nilfisk", "Steam Cleaner range", "Walk-Behind", "Profesjonalne urządzenia parowe", productGroup = "Parownice"),
    Machine("Nilfisk", "Industrial Vacuum range", "Walk-Behind", "Odkurzacze przemysłowe", productGroup = "Odkurzacze przemysłowe"),
    Machine("Nilfisk", "MC / MH Pressure Washer range", "Walk-Behind", "Myjki ciśnieniowe mobilne i stacjonarne", productGroup = "Myjki ciśnieniowe"),
    Machine("TASKI", "ergodisc 165 / FLEXX", "Walk-Behind", "Maszyny jednotarczowe, w tym warianty akumulatorowe", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("TASKI", "balimat 1600", "Walk-Behind", "Zamiatarka prowadzona", productGroup = "Zamiatarki"),
    Machine("TASKI", "ULTIMAXX 900 / 1900 / 2900", "Walk-Behind", "Platforma szorowarek: jednotarczowe, podwójne, orbitalne i walcowe", productGroup = "Szorowarki"),
    Machine("TASKI", "aquamat / procarpet", "Walk-Behind", "Urządzenia do głębokiego czyszczenia wykładzin", productGroup = "Ekstrakcyjne do wykładzin"),
    Machine("TASKI", "AERO / Jet / Vacumat", "Walk-Behind", "Odkurzacze profesjonalne", productGroup = "Odkurzacze"),
    Machine("TASKI", "Steam", "Walk-Behind", "Profesjonalne urządzenia parowe", productGroup = "Parownice"),
    Machine("TASKI", "Ecobot 40 / 50 pro", "Autonomous", "Roboty do czyszczenia podłóg", productGroup = "Maszyny autonomiczne"),
    Machine("Tennant", "B5 / B7 / B10", "Walk-Behind", "Polerki i burnishery podłogowe", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("Tennant", "M17 / M20 / M30", "Ride-On", "Rodzina maszyn kombinowanych zamiatająco-szorujących", productGroup = "Maszyny zamiatająco-szorujące"),
    Machine("Tennant", "S7 / S10", "Walk-Behind", "Zamiatarki prowadzone", productGroup = "Zamiatarki"),
    Machine("Tennant", "6100 / S20 / S30 / 800", "Ride-On", "Zamiatarki samojezdne", productGroup = "Zamiatarki"),
    Machine("Tennant", "X16 SWEEP", "Autonomous", "Autonomiczna zamiatarka przemysłowa", productGroup = "Maszyny autonomiczne"),
    Machine("Tennant", "Pressure Washer range", "Walk-Behind", "Urządzenia wysokociśnieniowe", productGroup = "Myjki ciśnieniowe"),
    Machine("Tennant", "Carpet Extractor range", "Walk-Behind", "Ekstraktory do wykładzin", productGroup = "Ekstrakcyjne do wykładzin"),
    Machine("Tennant", "Commercial / Industrial Vacuums", "Walk-Behind", "Odkurzacze komercyjne i przemysłowe", productGroup = "Odkurzacze"),
    Machine("Tennant", "Robotics range", "Autonomous", "Autonomiczne urządzenia czyszczące", productGroup = "Maszyny autonomiczne"),
    Machine("IPC", "CT40 MK2", "Walk-Behind", "Kompaktowa szorowarka", productGroup = "Szorowarki"),
    Machine("IPC", "Single Disc / Burnisher range", "Walk-Behind", "Maszyny jednotarczowe i polerki wysokoobrotowe", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("IPC", "Walk-Behind / Ride-On Sweepers", "Ride-On", "Zamiatarki prowadzone i samojezdne", productGroup = "Zamiatarki"),
    Machine("IPC", "Professional Vacuum range", "Walk-Behind", "Odkurzacze profesjonalne", productGroup = "Odkurzacze"),
    Machine("IPC", "High Pressure Washers", "Walk-Behind", "Myjki wysokociśnieniowe", productGroup = "Myjki ciśnieniowe"),
    Machine("RCM", "BYTE I / MEGA I / LINK", "Walk-Behind", "Rodziny szorowarek prowadzonych", productGroup = "Szorowarki"),
    Machine("RCM", "GIGA / ICON / TERA", "Ride-On", "Duże szorowarki samojezdne", productGroup = "Szorowarki"),
    Machine("RCM", "ATOM / SLALOM / SUPRA", "Ride-On", "Rodziny zamiatarek", productGroup = "Zamiatarki"),
    Machine("RCM", "COMBO", "Ride-On", "Maszyna kombinowana zamiatająco-szorująca", productGroup = "Maszyny zamiatająco-szorujące"),
    Machine("RCM", "Single Disc range", "Walk-Behind", "Maszyny jednotarczowe do mycia i polerowania", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("RCM", "Vacuum Cleaner range", "Walk-Behind", "Odkurzacze profesjonalne", productGroup = "Odkurzacze"),
    Machine("Dulevo", "Professional Scrubber range", "Walk-Behind", "Szorowarki prowadzone i samojezdne", productGroup = "Szorowarki"),
    Machine("Dulevo", "Industrial / Street Sweeper range", "Ride-On", "Zamiatarki przemysłowe i uliczne", productGroup = "Zamiatarki"),
    Machine("Dulevo", "Street Washer range", "Ride-On", "Pojazdy do mycia i sanitacji ulic", productGroup = "Maszyny specjalistyczne"),
    Machine("Numatic", "FM Floor Machines", "Walk-Behind", "Maszyny jednotarczowe do szorowania, polerowania i stripowania", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("Numatic", "NX1K", "Walk-Behind", "Rodzina szorowarek akumulatorowych", productGroup = "Szorowarki"),
    Machine("Numatic", "Ride-On Scrubber Dryers", "Ride-On", "Rodzina szorowarek samojezdnych", productGroup = "Szorowarki"),
    Machine("Numatic", "Commercial / Industrial Vacuums", "Walk-Behind", "Odkurzacze profesjonalne i przemysłowe", productGroup = "Odkurzacze"),
    Machine("Numatic", "Carpet Cleaning range", "Walk-Behind", "Profesjonalne urządzenia do prania wykładzin", productGroup = "Ekstrakcyjne do wykładzin"),
    Machine("Viper", "LS160 / DS350", "Walk-Behind", "Maszyny jednotarczowe nisko- i dwubiegowe", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("Viper", "HS350 / Venom VN20DS", "Walk-Behind", "Polerki wysokoobrotowe", productGroup = "Polerki / maszyny jednotarczowe"),
    Machine("Viper", "Small / Medium / Large Scrubber Dryers", "Walk-Behind", "Rodziny szorowarek prowadzonych", productGroup = "Szorowarki"),
    Machine("Viper", "Ride-On Scrubber Dryers", "Ride-On", "Szorowarki samojezdne", productGroup = "Szorowarki"),
    Machine("Viper", "Manual Sweeper range", "Manual / Push", "Zamiatarki ręczne", productGroup = "Zamiatarki"),
    Machine("Viper", "Ride-On Sweeper range", "Ride-On", "Zamiatarki samojezdne", productGroup = "Zamiatarki"),
    Machine("Viper", "Commercial Wet & Dry Vacuums", "Walk-Behind", "Odkurzacze sucho-mokro", productGroup = "Odkurzacze"),
    Machine("Viper", "Carpet Extractors", "Walk-Behind", "Ekstraktory do wykładzin", productGroup = "Ekstrakcyjne do wykładzin")
)
private val parts = listOf(
    Part("Nilfisk", "SC500", "9100000810", "Gumy zbieraka STD", "Potwierdzona pozycja producenta"),
    Part("Nilfisk", "SC500", "9100000703", "Wąż do napełniania", "Potwierdzona pozycja producenta"),
    Part("Nilfisk", "SC500", "56116519", "Klucz kierownika", "Potwierdzona pozycja producenta"),
    Part("Nilfisk", "SC500", "56116518", "Klucz użytkownika", "Potwierdzona pozycja producenta"),
    Part("Numatic", "NUC 244NX", "913686", "Akumulator NX300 Li-Ion", "Pozycja katalogowa – potwierdź wersję zestawu", "Część / akumulator", "Platforma NX300; potwierdź kompatybilność i zawartość zestawu dla konkretnej maszyny", "Zasilanie / akumulator", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "NUC 244NX", "911334", "Ładowarka NX300", "Pozycja katalogowa – potwierdź wersję zestawu", "Akcesorium / ładowarka", "Sprawdź wersję ładowarki i zgodność z akumulatorem NX300", "Ładowanie", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "NUC 244NX", "911931", "Zestaw dwóch szczotek NYLO", "Pozycja katalogowa – potwierdź wykonanie", "Materiał eksploatacyjny", "Potwierdź rodzaj włosia i wersję szczotek dla NUC 244NX", "Układ szczotek", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "TT4045 / TT4055", "903838", "Zespół separatora", "Pozycja katalogowa", "Część / zespół", "Dobierz według rysunku i wykonania maszyny", "Zbiornik / separacja", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "TT4045 / TT4055", "206265", "Filtr beczkowy", "Pozycja katalogowa", "Część", "Potwierdź typ filtra dla konkretnego modelu", "Filtracja", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "TT4045 / TT4055", "906070", "Koszyk filtra", "Pozycja katalogowa", "Część", "Dobierz według wersji separatora", "Filtracja", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "TT4045 / TT4055", "905520", "Wąż ssący", "Pozycja katalogowa", "Część", "Sprawdź długość i zakończenia węża", "Układ ssący", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "TT4045 / TT4055", "921776", "Wąż elastyczny", "Pozycja katalogowa", "Część", "Potwierdź wykonanie i przyłącza", "Układ ssący", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "TT4045 / TT4055", "922713", "Zestaw węża napełniającego", "Pozycja katalogowa", "Akcesorium", "Potwierdź kompletację zestawu", "Napełnianie", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "TT4045 / TT4055", "903983", "Zespół uchwytu", "Pozycja katalogowa", "Część / zespół", "Dobierz według wersji uchwytu", "Konstrukcja / uchwyt", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "TT4045 / TT4055", "903976", "Zbiornik górny", "Pozycja katalogowa", "Część", "Potwierdź model i wykonanie zbiornika", "Zbiorniki", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "TT4045 / TT4055", "903980", "Zbiornik dolny", "Pozycja katalogowa", "Część", "Potwierdź model i wykonanie zbiornika", "Zbiorniki", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "TT4045 / TT4055", "904691", "Ssawa aluminiowa 650 mm", "Pozycja katalogowa", "Akcesorium / zespół", "Wymaga potwierdzenia szerokości i mocowania", "Układ zbierania wody", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "TT4045 / TT4055", "900518", "Zestaw gum ssawy PU 650 mm", "Pozycja katalogowa", "Materiał eksploatacyjny", "Tylko do odpowiedniej ssawy 650 mm – sprawdź zamontowany zespół", "Układ zbierania wody", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Numatic", "TT4045 / TT4055", "900519", "Zestaw gum ssawy PU 750 mm", "Pozycja katalogowa", "Materiał eksploatacyjny", "Wyłącznie do odpowiedniej ssawy 750 mm – zweryfikuj konfigurację", "Układ zbierania wody", "Numer referencyjny – wymaga potwierdzenia OEM"),
    Part("Nilfisk", "SC1500", "56104360", "Zestaw kosza na zanieczyszczenia", "Pozycja referencyjna", "Akcesorium", "Sprawdź wersję SC1500 i zakres zestawu"),
    Part("Nilfisk", "SC1500", "56112355", "Wąż napełniający", "Pozycja referencyjna", "Akcesorium / element wyposażenia", "Potwierdź zgodność z wariantem i numerem seryjnym"),
    Part("Nilfisk", "SC1500", "56104483", "Zestaw gum ssawy Linatex", "Pozycja referencyjna", "Materiał eksploatacyjny", "Potwierdź szerokość i typ ssawy"),
    Part("Nilfisk", "SC1500", "56104240", "Szczotka boczna", "Pozycja referencyjna", "Materiał eksploatacyjny", "Potwierdź konfigurację maszyny" )
)

 
private val nilfiskOemParts = listOf(
    Part("Nilfisk","SC800-71","56112330","Zestaw gum ssawy SC800-71","Potwierdzona w katalogu OEM Nilfisk 2024","Część OEM","Wariant szerokości 71; potwierdź tabliczkę znamionową","Belka ssąca","Część zamienna OEM","71","","","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf"),
    Part("Nilfisk","SC800-86","56112333","Zestaw gum ssawy SC800-86","Potwierdzona w katalogu OEM Nilfisk 2024","Część OEM","Wariant szerokości 86; potwierdź tabliczkę znamionową","Belka ssąca","Część zamienna OEM","86","","","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf"),
    Part("Nilfisk","SC800-71 / SC800-86","56112355","Wąż napełniający","Potwierdzona w katalogu OEM Nilfisk 2024","Akcesorium OEM","Pozycja wymieniona dla obu wersji SC800","Napełnianie zbiornika","Część zamienna OEM","71 / 86","","","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf")
)
private val nilfiskOemCompatibility = listOf(
    CompatibilityEntity("nilfisk-oem-2024-56112330-sc80071","nilfisk|sc800-71","nilfisk|56112330","71","","","Belka ssąca","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","Katalog Nilfisk 2024, SC800-71, akcesoria standardowe",""),
    CompatibilityEntity("nilfisk-oem-2024-56112333-sc80086","nilfisk|sc800-86","nilfisk|56112333","86","","","Belka ssąca","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","Katalog Nilfisk 2024, SC800-86, akcesoria standardowe",""),
    CompatibilityEntity("nilfisk-oem-2024-56112355-sc80071","nilfisk|sc800-71","nilfisk|56112355","71","","","Napełnianie zbiornika","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","Katalog Nilfisk 2024, SC800-71, wąż napełniający",""),
    CompatibilityEntity("nilfisk-oem-2024-56112355-sc80086","nilfisk|sc800-86","nilfisk|56112355","86","","","Napełnianie zbiornika","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","Katalog Nilfisk 2024, SC800-86, wąż napełniający",""),
    CompatibilityEntity("nilfisk-oem-2024-56104483-sc1500","nilfisk|sc1500","nilfisk|56104483","","","","Belka ssąca","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","SC1500: belka ssąca 510 mm, pozycja standardowa",""),
    CompatibilityEntity("nilfisk-oem-2024-56104240-sc1500","nilfisk|sc1500","nilfisk|56104240","","","","Ochrona przeciwbryzgowa","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","SC1500: osłona przeciwbryzgowa, pozycja standardowa",""),
    CompatibilityEntity("nilfisk-oem-2024-56104360-sc1500","nilfisk|sc1500","nilfisk|56104360","","","","Zbieranie zanieczyszczeń","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","SC1500: kosz na zanieczyszczenia, pozycja standardowa",""),
    CompatibilityEntity("nilfisk-oem-2024-56112355-sc1500","nilfisk|sc1500","nilfisk|56112355","","","","Napełnianie zbiornika","Potwierdzona w dokumentacji OEM","https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf","SC1500: wąż napełniający, pozycja standardowa","")
)


private val taskiSwingo455OemParts = listOf(
    Part("TASKI","swingo 455","7510829","Uchwyt pada 43 cm, mocowanie harpoon","Wymieniona jako accessory/additional part w oficjalnej karcie TASKI swingo 455","Część OEM","Sprawdź wariant 455 B/BMS/E i SKU","Uchwyt pada","Akcesorium/część OEM","455 B/BMS/E","","","https://taski.com/wp-content/uploads/2020/12/swingo-455-Information-Sheet.pdf"),
    Part("TASKI","swingo 455","8504750","Szczotka szorująca standard 43 cm","Wymieniona jako accessory/additional part w oficjalnej karcie TASKI swingo 455","Część OEM","Sprawdź wariant 455 B/BMS/E i SKU","Szczotka","Akcesorium/część OEM","455 B/BMS/E","","","https://taski.com/wp-content/uploads/2020/12/swingo-455-Information-Sheet.pdf"),
    Part("TASKI","swingo 455","8504800","Szczotka do betonu mytego 43 cm","Wymieniona jako accessory/additional part w oficjalnej karcie TASKI swingo 455","Część OEM","Sprawdź wariant 455 B/BMS/E i SKU","Szczotka","Akcesorium/część OEM","455 B/BMS/E","","","https://taski.com/wp-content/uploads/2020/12/swingo-455-Information-Sheet.pdf"),
    Part("TASKI","swingo 455","8504780","Szczotka abrazyjna 43 cm","Wymieniona jako accessory/additional part w oficjalnej karcie TASKI swingo 455","Część OEM","Sprawdź wariant 455 B/BMS/E i SKU","Szczotka","Akcesorium/część OEM","455 B/BMS/E","","","https://taski.com/wp-content/uploads/2020/12/swingo-455-Information-Sheet.pdf")
)
private val taskiSwingo455OemCompatibility = taskiSwingo455OemParts.map { part ->
    CompatibilityEntity("taski-swingo455-" + part.number, "taski|swingo 455", "taski|" + part.number,
        "455 B/BMS/E", "", "", part.assembly, "Wymieniona w karcie producenta",
        part.verificationSource, "Zweryfikuj SKU i wariant urządzenia", "")
}

private val tennantT191OemParts = listOf(
    Part("Tennant","T191","SPPV02665","Zespół szczotki tarczowej 45 cm PYP – standard","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Szczotka","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","SPPV02669","Zespół szczotki tarczowej 45 cm – miękkie włókno","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Szczotka","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","SPPV02671","Zespół uchwytu pada 45 cm","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Uchwyt pada","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","995629","Pad stripping 18 cali – brązowy","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Pad","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","995622","Pad szorujący 18 cali – niebieski","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Pad","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","995614","Pad polerski 18 cali – czerwony","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Pad","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","1215457","Pad polerski 18 cali – fioletowy","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Pad","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","MPVR05953","Guma ssawy przednia 660 mm – latex","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Belka ssąca","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","MPVR05954","Guma ssawy tylna 715 mm – latex","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Belka ssąca","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","KTRI02055","Zestaw gum ssawy T191 – PYU","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Belka ssąca","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","MPVR06537","Guma ssawy przednia 660 mm – Linatex","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Belka ssąca","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","MPVR06538","Guma ssawy tylna 715 mm – Linatex","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Belka ssąca","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","9018339","Silnik ssący 240 V","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Silnik ssący","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","PMVR01989","Elektrozawór wody 240 V","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Układ wody","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","MOM000259","Silnik szczotki 240 V","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Napęd szczotki","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","MECE00536","Płytka przekaźników 230 V","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Elektronika","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","9017750","Płytka wyświetlacza","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Elektronika","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","MEVR01938","Szczotka węglowa silnika ssącego","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Silnik ssący","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","MEVR02047","Bezpiecznik 8 A","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Instalacja elektryczna","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","MEVR02092","Bezpiecznik zwłoczny 4 A","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Instalacja elektryczna","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","MEVR04379","Bezpiecznik 3,15 A","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Instalacja elektryczna","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","TBFX00350","Wąż spustowy","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Układ odpływowy","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","9017721","Zacisk węża zbiornika odzysku","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Zbiornik / przewody","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","9017842","Zespół węża zbiornika odzysku","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Zbiornik / przewody","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf"),
    Part("Tennant","T191","MPVR04088","Centralna blokada uchwytu pada","Potwierdzona w katalogu części OEM Tennant T191 – wersja przewodowa","Część OEM","Wersja przewodowa EU/UK; potwierdź LPTE00701/LPTE00702 i numer seryjny","Uchwyt pada","Część zamienna OEM","Corded EU/UK","","","https://www.tennantco.com/content/dam/tennant/tennantco/products/machines/scrubber%20walk-behinds/t191/operator-parts-manuals/9021983.pdf")
)
private val tennantT191OemCompatibility = tennantT191OemParts.map { part ->
    CompatibilityEntity("tennant-t191-9021983-" + part.number, "tennant|t191", "tennant|" + part.number,
        "Corded EU/UK", "", "", part.assembly, "Potwierdzona w dokumentacji OEM",
        part.verificationSource, "T191 przewodowa; sprawdź LPTE00701/LPTE00702 i numer seryjny", "")
}

private val numaticNuc244NxOemParts = listOf(
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913829", "Clean Water Tank Valves", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 2", "Zbiornik / doprowadzenie wody", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "913830", "NUC244NX Squeegee Assembly", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Belka ssąca", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918636", "NUC244NX-R Squeegee Assembly", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Belka ssąca", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913831", "Squeegee Wheel Set", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 3", "Belka ssąca / koła", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913832", "Squeegee Retaining Knob", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 2", "Belka ssąca / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "913842", "NUC244NX Rear Cover Assembly", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Obudowa", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918654", "NUC244NX-R Rear Cover Assembly", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Obudowa", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913825", "Clean Water Tank", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Zbiornik czystej wody", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "918074", "Dual Hose Clip", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 14", "Przewody / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913835", "Ball Shut Off Assembly", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Układ wody", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913837", "Separator Assembly", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Separator / zbiornik", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "913838", "NUC244NX Deck Buffer Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Głowica szczotek", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "913839", "NUC244NX Trim Glide", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 2", "Głowica szczotek", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918656", "NUC244NX-R Trim Glide", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 2", "Głowica szczotek", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913840", "Port Filter Disc", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 5", "Filtracja", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913841", "Handle Protection Strip", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 2", "Uchwyt", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913828", "Replacement Hose", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 15", "Przewody / układ ssący", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "913843", "NUC244NX Left Motor Cover Moulding", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Obudowa silnika", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918646", "NUC244NX-R Left Motor Cover Moulding", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Obudowa silnika", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "913845", "NUC244NX Right Motor Cover Moulding", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Obudowa silnika", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918647", "NUC244NX-R Right Motor Cover Moulding", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Obudowa silnika", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913846", "Hose Cuff", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Przewody / układ ssący", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "913827", "NUC244NX Waste Water Tank Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Zbiornik brudnej wody", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918637", "NUC244NX-R Waste Water Tank Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Zbiornik brudnej wody", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "914004", "Rear Wheel Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 2", "Koła / transport", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913990", "Brush motor Kit (Left or Right)", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Napęd szczotek", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "918060", "Tank Lock Clip", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Zbiornik / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "918064", "Hose End Clip", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 16", "Przewody / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913992", "VAC Motor Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Silnik ssący", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913994", "Solenoid Kit (Left or Right)", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Układ wody / elektrozawór", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913996", "Handle VAC/Water Switch Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Uchwyt / sterowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913998", "Handle Safety Switch Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Uchwyt / sterowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "914000", "NUC244NX Deck Wing Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Głowica szczotek", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918638", "NUC244NX-R Deck Wing Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Głowica szczotek", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "914006", "NUC244NX Handle PCB Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Elektronika / uchwyt", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918639", "NUC244NX-R Handle PCB Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Elektronika / uchwyt", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "914008", "Battery/Control PCB Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Elektronika / sterowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "914010", "Tap Assembly Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Układ wody / zawór", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "914002", "NUC244NX Center Cover Moulding", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Obudowa", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "9187658", "NUC244NX-R Center Cover Moulding", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Obudowa", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "914144", "NUC244NX Floor Tool Trap Moulding Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Belka ssąca / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918648", "NUC244NX-R Floor Tool Trap Moulding Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Belka ssąca / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "914143", "Floor Tool Trap Clip", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Belka ssąca / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "914145", "Floor Tool End Caps (Left or Right)", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Belka ssąca", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "913810", "Blade Set (Front & Rear)", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Gumy zbieraka", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "914741", "Gasket Seal", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 4", "Uszczelnienia", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "915857", "Floor Tool Snap Plate", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 29", "Belka ssąca / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "914445", "NUC244NX Handle Front Cover Moulding", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Uchwyt / obudowa", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918640", "NUC244NX-R Handle Front Cover Moulding", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Uchwyt / obudowa", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "914457", "NUC244NX Handle Grip and Trigger Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Uchwyt / sterowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918641", "NUC244NX-R Handle Grip and Trigger Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Uchwyt / sterowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "914447", "Handle Adjust and Release Control Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Uchwyt / regulacja", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "914444", "NUC244NX Grill Moulding Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Obudowa / wentylacja", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918649", "NUC244NX-R Grill Moulding Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Obudowa / wentylacja", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "914455", "NUC244NX Motor Vent Cover Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 2", "Obudowa silnika", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918650", "NUC244NX-R Motor Vent Cover Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 2", "Obudowa silnika", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "914452", "NUC244NX Replacement Tube Clip Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 4", "Przewody / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918651", "NUC244NX-R Replacement Tube Clip Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 4", "Przewody / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "914463", "Handle Tube Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Uchwyt", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "914449", "Motor Controller Right Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Elektronika / sterowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "914451", "Motor Controller Left Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Elektronika / sterowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "914443", "NUC244NX Floor Tool Bracket Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Belka ssąca / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918642", "NUC244NX-R Floor Tool Bracket Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Belka ssąca / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "915562", "NUC244NX Water Tank Support Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Zbiornik / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918652", "NUC244NX-R Water Tank Support Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Zbiornik / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "915563", "Clean Water Tank Cap Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Zbiornik czystej wody", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "915585", "Floor Tool Latching Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 2", "Belka ssąca / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "915564", "Drive Board Padlock Clip with Clip Centre Moulding Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Głowica szczotek / mocowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "915575", "Pitch Latch Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Głowica szczotek / regulacja", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "918070", "Update Pitch Latch Kit (55mm Version)", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Głowica szczotek / regulacja", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "919151", "Update Pitch Latch Kit (126mm Version)", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Głowica szczotek / regulacja", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "915576", "NUC244NX Battery and Base Support Moulding Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Podstawa / akumulator", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX-R", "918653", "NUC244NX-R Battery and Base Support Moulding Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Podstawa / akumulator", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "915577", "Snap Action Switch Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 2", "Sterowanie", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "915735", "O-Ring Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Uszczelnienia", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "915109", "Red Colour Coding Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Oznaczenia kolorystyczne", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "915110", "Blue Colour Coding Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Oznaczenia kolorystyczne", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "915111", "Green Colour Coding Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Oznaczenia kolorystyczne", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX / NUC 244NX-R / 244NX-RC", "915112", "Yellow Colour Coding Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Oznaczenia kolorystyczne", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "916038", "NUC244NX Maintenance Kit", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Zestaw serwisowy", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf"),
    Part("Numatic", "NUC 244NX", "916046", "NUC244 Maintenance Kit (McDonalds)", "Potwierdzona w rysunku OEM Rev A15", "Część OEM", "Rysunek OEM Rev A15 • ilość katalogowa: 1", "Zestaw serwisowy", "Część zamienna OEM", "", "", "", "https://c3.thirdlight.com/file/24/BGSGrfzBG.G2G67BGbr7BG44gfi/NUC244NX%20Master%20%20kit%20exploded.pdf")
)
private val numaticNuc244NxOemCompatibility = numaticNuc244NxOemParts.flatMap { part ->
    val models = part.model.split(Regex("[/,]")).map { it.trim() }.filter { it.isNotBlank() }
    models.map { model ->
        val machineId = "numatic|" + model.lowercase()
        val partId = "numatic|" + part.number
        CompatibilityEntity(
            "oem-a15-" + part.number + "-" + model.lowercase().replace(Regex("[^a-z0-9]"), ""),
            machineId, partId, model, "", "", part.assembly,
            "Potwierdzona w dokumentacji OEM", part.verificationSource, part.compatibility, ""
        )
    }
}

private fun Machine.toEntity() = MachineEntity(
    machineId = "${brand.lowercase()}|${model.lowercase()}", brand = brand, model = model,
    type = type, productGroup = productGroup, note = note, variant = variant, specsText = specs.joinToString("\n"), dataStatus = dataStatus, serialNumberFrom = serialNumberFrom, serialNumberTo = serialNumberTo
)

private fun MachineEntity.toModel() = Machine(
    brand = brand, model = model, type = type, productGroup = productGroup, note = note, variant = variant,
    specs = specsText.split("\n").filter { it.isNotBlank() }, dataStatus = dataStatus, serialNumberFrom = serialNumberFrom, serialNumberTo = serialNumberTo
)

private fun Part.toEntity() = PartEntity(
    partId = "${brand.lowercase()}|${number}", brand = brand, model = model, number = number,
    name = name, status = status, category = category, compatibility = compatibility,
    assembly = assembly, recordType = recordType, variant = variant, serialNumberFrom = serialNumberFrom, serialNumberTo = serialNumberTo, verificationSource = verificationSource
)

private fun PartEntity.toModel() = Part(
    brand = brand, model = model, number = number, name = name, status = status,
    category = category, compatibility = compatibility, assembly = assembly, recordType = recordType, variant = variant, serialNumberFrom = serialNumberFrom, serialNumberTo = serialNumberTo, verificationSource = verificationSource
)


private fun loadNumaticMachinesFromAssets(context: android.content.Context): List<Machine> = runCatching {
    val root = org.json.JSONObject(context.assets.open("numatic_models.json").bufferedReader(Charsets.UTF_8).use { it.readText() })
    val models = root.getJSONArray("models")
    buildList {
        for (i in 0 until models.length()) {
            val item = models.getJSONObject(i)
            val brand = item.optString("brand", "Numatic")
            val model = item.optString("model").trim()
            if (model.isBlank()) continue
            val aliases = item.optJSONArray("aliases")
            val aliasText = if (aliases == null) "" else (0 until aliases.length()).map { aliases.optString(it) }.filter { it.isNotBlank() }.distinct().joinToString("; ")
            val machineType = item.optString("type", "Maszyna czyszcząca")
            val normalizedType = normalizeIdentificationText(machineType)
            val type = when {
                "samojezdna" in normalizedType || "ride on" in normalizedType -> "Ride-On"
                "odkurzacz" in normalizedType -> "Compact / Upright"
                "jednotarczowa" in normalizedType || "poler" in normalizedType -> "Single-Disc"
                "zamiat" in normalizedType -> "Sweeper"
                else -> "Walk-Behind"
            }
            val group = when {
                "odkurzacz" in normalizedType -> "Odkurzacze"
                "poler" in normalizedType || "jednotarczowa" in normalizedType -> "Polerki / maszyny jednotarczowe"
                "zamiat" in normalizedType -> "Zamiatarki"
                else -> "Szorowarki"
            }
            add(Machine(
                brand = brand, model = model, type = type,
                note = "Numatic 2026 catalog • ALIAS: $aliasText",
                variant = item.optString("range", "Numatic"),
                specs = listOf("Typ: $machineType", "Źródło: katalog Numatic 2026"),
                dataStatus = "Indeks modelu producenta; specyfikację i wariant potwierdź po numerze seryjnym",
                productGroup = group
            ))
        }
    }
}.getOrElse { emptyList() }


private fun loadExpandedManufacturerMachinesFromAssets(context: android.content.Context): List<Machine> = runCatching {
    val root = org.json.JSONObject(context.assets.open("expanded_manufacturer_models.json").bufferedReader(Charsets.UTF_8).use { it.readText() })
    val models = root.getJSONArray("models")
    buildList {
        for (i in 0 until models.length()) {
            val item = models.getJSONObject(i)
            val brand = item.optString("brand").trim()
            val model = item.optString("model").trim()
            if (brand.isBlank() || model.isBlank()) continue
            val aliases = item.optJSONArray("aliases")
            val aliasText = if (aliases == null) "" else (0 until aliases.length())
                .map { aliases.optString(it) }.filter { it.isNotBlank() }.distinct().joinToString("; ")
            val machineType = item.optString("type", "Maszyna czyszcząca")
            val category = item.optString("product_type", "Szorowarka prowadzona")
            val normalized = normalizeIdentificationText(category + " " + machineType)
            val type = when {
                "samojezdna" in normalized || "ride on" in normalized -> "Ride-On"
                "jednotarczowa" in normalized || "poler" in normalized -> "Single-Disc"
                "zamiat" in normalized || "sweeper" in normalized -> "Sweeper"
                else -> "Walk-Behind"
            }
            val group = when {
                type == "Sweeper" -> "Zamiatarki"
                type == "Single-Disc" -> "Polerki / maszyny jednotarczowe"
                else -> "Szorowarki"
            }
            val search = item.optString("technical_document_search")
            add(Machine(
                brand = brand, model = model, type = type,
                note = "Katalog wielomarkowy ALFA 3.18 • ALIAS: $aliasText • DOKUMENTACJA: $search",
                variant = "Katalog producenta – indeks rozpoznawania",
                specs = listOf("Kategoria: $category", "Typ: $machineType", "Wyszukiwanie dokumentacji OEM: $search"),
                dataStatus = item.optString("data_status", "Indeks modelu; potwierdź wariant na tabliczce znamionowej"),
                productGroup = group
            ))
        }
    }
}.getOrElse { emptyList() }

class MainActivity : ComponentActivity() {
    private val notificationPermission = registerForActivityResult(ActivityResultContracts.RequestPermission()) { }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        ServiceReminderScheduler.schedule(applicationContext)
        if (Build.VERSION.SDK_INT >= 33 && ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            notificationPermission.launch(Manifest.permission.POST_NOTIFICATIONS)
        }
        val database = CatalogDatabase.get(applicationContext)
        val dao = database.catalogDao()
        lifecycleScope.launch {
            val bundledMachines = machines + loadNumaticMachinesFromAssets(applicationContext) + loadExpandedManufacturerMachinesFromAssets(applicationContext)
            dao.insertMissingMachines(bundledMachines.distinctBy { it.brand + "|" + it.model }.map { it.toEntity() })
            // Incremental OEM seed: preserve user edits while adding missing OEM records.
            dao.importPartsWithoutOverwrite((parts + numaticNuc244NxOemParts + nilfiskOemParts + tennantT191OemParts + taskiSwingo455OemParts).map { it.toEntity() })
            dao.insertCompatibilityWithoutOverwrite(numaticNuc244NxOemCompatibility + nilfiskOemCompatibility + tennantT191OemCompatibility + taskiSwingo455OemCompatibility)
            val nilfiskSc1500Oem = mapOf(
                "56104483" to ("Zestaw gum ssawy Linatex" to "Belka ssąca (510 mm)"),
                "56104240" to ("Szczotka boczna" to "Osłona przeciwbryzgowa"),
                "56104360" to ("Zestaw kosza na zanieczyszczenia" to "Kosz na zanieczyszczenia"),
                "56112355" to ("Wąż napełniający" to "Wąż napełniający")
            )
            for ((number, names) in nilfiskSc1500Oem) {
                val existing = dao.findPartById("nilfisk|" + number)
                if (existing != null && existing.verificationSource.isBlank()) {
                    val correctedName = if (existing.name == names.first) names.second else existing.name
                    val mergedModel = if (number == "56112355" && existing.model == "SC1500") "SC1500 / SC800-71 / SC800-86" else existing.model
                    dao.savePart(existing.copy(name=correctedName, model=mergedModel, status="Potwierdzona w katalogu OEM Nilfisk 2024",
                        verificationSource="https://www.nilfisk.com/media/vhllzu2q/nilfisk_produktkatalog_2024.pdf"))
                }
            }
        }
        setContent {
            val machineRows by database.catalogDao().observeMachines().collectAsState(initial = emptyList())
            val partRows by database.catalogDao().observeParts().collectAsState(initial = emptyList())
            val bundledMachineCatalog = remember {
                machines + loadNumaticMachinesFromAssets(this@MainActivity) + loadExpandedManufacturerMachinesFromAssets(this@MainActivity)
            }
            // Room is user-editable, but it must never suppress newer bundled OEM models.
            // Keep persisted rows first, then append any model missing from the database.
            val machineCatalog = (machineRows.map { it.toModel() } + bundledMachineCatalog)
                .distinctBy { "${it.brand.trim().lowercase()}|${it.model.trim().lowercase()}" }
            val partCatalog = if (partRows.isEmpty()) parts else partRows.map { it.toModel() }
            AMLCleanTechApp(machineCatalog, partCatalog, dao)
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun AMLCleanTechApp(machineCatalog: List<Machine>, partCatalog: List<Part>, dao: CatalogDao) {
    var page by remember { mutableStateOf("Start") }
    var search by remember { mutableStateOf("") }
    var type by remember { mutableStateOf("Wszystkie") }
    var brand by remember { mutableStateOf("Wszyscy producenci") }
    var productGroup by remember { mutableStateOf("Wszystkie grupy") }
    var selectedMachine by remember { mutableStateOf<Machine?>(null) }
    var selectedPart by remember { mutableStateOf<Part?>(null) }
    val compatibilityRows by dao.observeCompatibility().collectAsState(initial = emptyList())
    val appColors = if (isSystemInDarkTheme()) {
        darkColorScheme(
            primary = Color(0xFF65D7C6), onPrimary = Color(0xFF003731),
            primaryContainer = Color(0xFF164F49), onPrimaryContainer = Color(0xFFB7F2E8),
            secondary = Color(0xFF9BCBC3), background = Color(0xFF101918),
            surface = Color(0xFF172321), surfaceVariant = Color(0xFF263633),
            outline = Color(0xFF82938F)
        )
    } else {
        lightColorScheme(
            primary = Color(0xFF006B61), onPrimary = Color.White,
            primaryContainer = Color(0xFFD0F4EC), onPrimaryContainer = Color(0xFF00201C),
            secondary = Color(0xFF426B68), background = Color(0xFFF3F7F6),
            surface = Color.White, surfaceVariant = Color(0xFFE7EFED),
            outline = Color(0xFF71827E)
        )
    }
    var splashVisible by remember { mutableStateOf(true) }
    LaunchedEffect(Unit) {
        kotlinx.coroutines.delay(1900)
        splashVisible = false
    }
    MaterialTheme(colorScheme = appColors, shapes = Shapes(
        extraLarge = RoundedCornerShape(28.dp),
        large = RoundedCornerShape(22.dp),
        medium = RoundedCornerShape(16.dp),
        small = RoundedCornerShape(12.dp)
    )) {
        if (splashVisible) BrandIntroScreen() else Scaffold(
            containerColor = MaterialTheme.colorScheme.background,
            topBar = { CenterAlignedTopAppBar(title = { Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Text("AML CleanTech", fontWeight = FontWeight.Bold)
                Text("by GAEL • ALFA 3.26", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.primary)
            } }) },
            bottomBar = {
                NavigationBar(containerColor = MaterialTheme.colorScheme.surface, tonalElevation = 8.dp) {
                    listOf("Start", "Maszyny", "Skanuj", "Części", "Więcej").forEach { item ->
                        val icon = when (item) {
                            "Start" -> Icons.Default.Home
                            "Maszyny" -> Icons.Default.CleaningServices
                            "Skanuj" -> Icons.Default.CameraAlt
                            "Części" -> Icons.Default.Build
                            else -> Icons.Default.GridView
                        }
                        NavigationBarItem(
                            selected = page == item,
                            onClick = { page = item; search = ""; selectedPart = null; selectedMachine = null },
                            icon = { Icon(icon, contentDescription = item) },
                            label = { Text(item) },
                            alwaysShowLabel = true
                        )
                    }
                }
            }
        ) { padding ->
            when (page) {
                "Maszyny" -> {
                    val selected = selectedMachine
                    if (selected == null) {
                        MachinesPage(Modifier.padding(padding), machineCatalog, search, { search = it }, type, { type = it }, brand, { brand = it }, productGroup, { productGroup = it }, { selectedMachine = it })
                    } else {
                        MachineDetailPage(Modifier.padding(padding), selected, partCatalog, compatibilityRows, onBack = { selectedMachine = null }, onSelectPart = { selectedPart = it; page = "Części" })
                    }
                }
                "Części" -> {
                    val part = selectedPart
                    if (part == null) PartsPage(Modifier.padding(padding), partCatalog, compatibilityRows, search, { search = it }, { selectedPart = it })
                    else PartDetailPage(Modifier.padding(padding), part, compatibilityRows, machineCatalog, onBack = { selectedPart = null })
                }
                "Serwis" -> ServiceHistoryPage(Modifier.padding(padding), machineCatalog, dao)
                "Schematy" -> TechnicalDiagramsPage(Modifier.padding(padding), machineCatalog, partCatalog, compatibilityRows, dao)
                "Skanuj" -> MachineIdentificationPage(Modifier.padding(padding), machineCatalog, dao) { machine -> selectedMachine = machine; page = "Maszyny" }
                "Zarządzaj" -> ManagementPage(Modifier.padding(padding), machineCatalog, partCatalog, dao)
                "Dane" -> CatalogDataPage(Modifier.padding(padding), dao)
                "Więcej" -> MorePage(Modifier.padding(padding), onGo = { page = it })
                "Info" -> InfoPage(Modifier.padding(padding))
                else -> HomePage(Modifier.padding(padding), onGo = { page = it })
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun ServiceHistoryPage(modifier: Modifier, machineCatalog: List<Machine>, dao: CatalogDao) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val records by dao.observeServiceRecords().collectAsState(initial = emptyList())
    val serviceStates by dao.observeMachineServiceStates().collectAsState(initial = emptyList())
    var machineStatus by remember { mutableStateOf("Sprawna") }
    var scheduleDate by remember { mutableStateOf("") }
    var intervalHours by remember { mutableStateOf("") }
    var lastServiceHours by remember { mutableStateOf("") }
    var currentMeterHours by remember { mutableStateOf("") }
    var faultNote by remember { mutableStateOf("") }
    var selectedMachineId by remember { mutableStateOf(machineCatalog.firstOrNull()?.let { "${it.brand.lowercase()}|${it.model.lowercase()}" }.orEmpty()) }
    val machineFaults by dao.observeMachineFaults(selectedMachineId).collectAsState(initial = emptyList())
    var category by remember { mutableStateOf("Przegląd") }
    var title by remember { mutableStateOf("") }
    var description by remember { mutableStateOf("") }
    var partsNumbers by remember { mutableStateOf("") }
    var meterHours by remember { mutableStateOf("") }
    var cost by remember { mutableStateOf("") }
    var currency by remember { mutableStateOf("") }
    var faultTitle by remember { mutableStateOf("") }
    var faultDescription by remember { mutableStateOf("") }
    var faultResolution by remember { mutableStateOf("") }
    var faultPartsNumbers by remember { mutableStateOf("") }
    var faultPriority by remember { mutableStateOf("Średni") }
    var faultTechnician by remember { mutableStateOf("") }
    var technician by remember { mutableStateOf("") }
    var nextServiceDate by remember { mutableStateOf("") }
    var machineMenu by remember { mutableStateOf(false) }
    var status by remember { mutableStateOf("Historia serwisowa jest przechowywana lokalnie na urządzeniu.") }
    val selectedMachine = machineCatalog.firstOrNull { "${it.brand.lowercase()}|${it.model.lowercase()}" == selectedMachineId }
    val machineRecords = records.filter { it.machineId == selectedMachineId }
    val costTotals = machineRecords.filter { it.cost.isNotBlank() && it.currency.matches(Regex("[A-Z]{3}")) && runCatching { java.util.Currency.getInstance(it.currency) }.isSuccess }
        .groupBy { it.currency }.mapValues { (_, rows) -> rows.mapNotNull { it.cost.replace(',', '.').toBigDecimalOrNull() }.fold(java.math.BigDecimal.ZERO) { a, b -> a + b } }
    val savedServiceState = serviceStates.firstOrNull { it.machineId == selectedMachineId }
    LaunchedEffect(selectedMachineId, savedServiceState?.updatedAt) {
        machineStatus = savedServiceState?.status ?: "Sprawna"
        scheduleDate = savedServiceState?.nextServiceDate.orEmpty()
        intervalHours = savedServiceState?.serviceIntervalHours.orEmpty()
        lastServiceHours = savedServiceState?.lastServiceHours.orEmpty()
        currentMeterHours = savedServiceState?.currentMeterHours.orEmpty()
        faultNote = savedServiceState?.faultNote.orEmpty()
    }
    val dateFormat = remember { java.text.SimpleDateFormat("dd.MM.yyyy HH:mm", java.util.Locale("pl", "PL")) }

    fun shareReport() {
        if (selectedMachine == null || machineRecords.isEmpty()) { status = "Brak wpisów do raportu dla wybranej maszyny."; return }
        runCatching {
            val document = PdfDocument()
            val paint = Paint().apply { color = android.graphics.Color.BLACK; textSize = 12f; isAntiAlias = true }
            var pageNumber = 1
            var page = document.startPage(PdfDocument.PageInfo.Builder(595, 842, pageNumber).create())
            var canvas = page.canvas
            var y = 48f
            fun drawPageHeader() {
                paint.textSize = 20f; paint.isFakeBoldText = true
                canvas.drawText("AML CleanTech by GAEL", 40f, y, paint); y += 28f
                paint.textSize = 15f
                canvas.drawText("Raport serwisowy • strona $pageNumber", 40f, y, paint); y += 24f
                paint.textSize = 11f; paint.isFakeBoldText = false
                canvas.drawText("Maszyna: ${selectedMachine.brand} ${selectedMachine.model}", 40f, y, paint); y += 18f
                canvas.drawText("Wygenerowano: ${dateFormat.format(java.util.Date())}", 40f, y, paint); y += 24f
            }
            fun nextPage() {
                document.finishPage(page)
                pageNumber++
                page = document.startPage(PdfDocument.PageInfo.Builder(595, 842, pageNumber).create())
                canvas = page.canvas
                y = 48f
                drawPageHeader()
            }
            fun ensureSpace() { if (y > 780f) nextPage() }
            drawPageHeader()
            machineRecords.forEachIndexed { index, record ->
                ensureSpace()
                paint.isFakeBoldText = true
                canvas.drawText("${index + 1}. ${record.title} • ${record.category}".take(92), 40f, y, paint); y += 16f
                paint.isFakeBoldText = false
                listOf("Data: ${dateFormat.format(java.util.Date(record.performedAt))}", "Opis: ${record.description}", "Części: ${record.partsNumbers.ifBlank { "—" }}", "Motogodziny: ${record.meterHours.ifBlank { "—" }} • Koszt: ${record.cost.ifBlank { "—" }} ${record.currency}", "Serwisant: ${record.technician.ifBlank { "—" }} • Następny przegląd: ${record.nextServiceDate.ifBlank { "—" }}").forEach { line ->
                    ensureSpace()
                    canvas.drawText(line.take(92), 48f, y, paint); y += 14f
                }
                y += 10f
            }
            document.finishPage(page)
            val dir = File(context.cacheDir, "reports").apply { mkdirs() }
            val output = File(dir, "raport_serwisowy_${System.currentTimeMillis()}.pdf")
            FileOutputStream(output).use { document.writeTo(it) }; document.close()
            val uri = FileProvider.getUriForFile(context, "${context.packageName}.fileprovider", output)
            val intent = Intent(Intent.ACTION_SEND).apply { type = "application/pdf"; putExtra(Intent.EXTRA_STREAM, uri); addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION) }
            context.startActivity(Intent.createChooser(intent, "Udostępnij raport serwisowy"))
            status = "Raport PDF został przygotowany do udostępnienia."
        }.onFailure { status = "Nie udało się przygotować raportu: ${it.message}" }
    }

    LazyColumn(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item { Text("Karta serwisowa maszyny", style = MaterialTheme.typography.headlineSmall); Text("Rejestruj naprawy, przeglądy, części, motogodziny i koszty. Wpisy są lokalne i nie stanowią potwierdzenia wykonania prac przez producenta.", style = MaterialTheme.typography.bodySmall) }
        item {
            ExposedDropdownMenuBox(expanded = machineMenu, onExpandedChange = { machineMenu = it }) {
                OutlinedTextField(value = selectedMachine?.let { "${it.brand} ${it.model}" }.orEmpty(), onValueChange = {}, readOnly = true, label = { Text("Maszyna") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(machineMenu) }, modifier = Modifier.fillMaxWidth().menuAnchor())
                ExposedDropdownMenu(expanded = machineMenu, onDismissRequest = { machineMenu = false }) {
                    machineCatalog.forEach { machine -> DropdownMenuItem(text = { Text("${machine.brand} ${machine.model}") }, onClick = { selectedMachineId = "${machine.brand.lowercase()}|${machine.model.lowercase()}"; machineMenu = false }) }
                }
            }
        }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Stan i harmonogram maszyny", style = MaterialTheme.typography.titleLarge)
                    var stateMenu by remember { mutableStateOf(false) }
                    ExposedDropdownMenuBox(expanded = stateMenu, onExpandedChange = { stateMenu = it }) {
                        OutlinedTextField(value = machineStatus, onValueChange = {}, readOnly = true, label = { Text("Status eksploatacyjny") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(stateMenu) }, modifier = Modifier.fillMaxWidth().menuAnchor())
                        ExposedDropdownMenu(expanded = stateMenu, onDismissRequest = { stateMenu = false }) {
                            listOf("Sprawna", "Wymaga przeglądu", "Wyłączona z eksploatacji").forEach { option -> DropdownMenuItem(text = { Text(option) }, onClick = { machineStatus = option; stateMenu = false }) }
                        }
                    }
                    OutlinedTextField(scheduleDate, { scheduleDate = it }, label = { Text("Termin kolejnego przeglądu (RRRR-MM-DD)") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
                    OutlinedTextField(intervalHours, { intervalHours = it }, label = { Text("Interwał przeglądu – motogodziny") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
                    OutlinedTextField(lastServiceHours, { lastServiceHours = it }, label = { Text("Motogodziny przy ostatnim przeglądzie") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
                    OutlinedTextField(currentMeterHours, { currentMeterHours = it }, label = { Text("Aktualny licznik motogodzin") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
                    OutlinedTextField(faultNote, { faultNote = it }, label = { Text("Usterka / uwagi eksploatacyjne") }, modifier = Modifier.fillMaxWidth(), minLines = 2)
                    val dueByDate = runCatching { java.time.LocalDate.parse(scheduleDate).isBefore(java.time.LocalDate.now().plusDays(31)) }.getOrDefault(false)
                    val dueByHours = (intervalHours.toDoubleOrNull() ?: 0.0) > 0 && (currentMeterHours.toDoubleOrNull() ?: 0.0) >= (lastServiceHours.toDoubleOrNull() ?: 0.0) + (intervalHours.toDoubleOrNull() ?: Double.MAX_VALUE)
                    if (dueByDate || dueByHours || machineStatus != "Sprawna") {
                        Text("Uwaga serwisowa: " + listOfNotNull(if (dueByDate) "zbliża się lub minął termin przeglądu" else null, if (dueByHours) "osiągnięto interwał motogodzin" else null, if (machineStatus != "Sprawna") "status: $machineStatus" else null).joinToString(" • "), color = MaterialTheme.colorScheme.error)
                    }
                    Button(enabled = selectedMachine != null, onClick = { scope.launch {
                        dao.saveMachineServiceState(MachineServiceStateEntity(selectedMachineId, machineStatus, scheduleDate.trim(), intervalHours.trim(), lastServiceHours.trim(), currentMeterHours.trim(), faultNote.trim()))
                        status = "Zapisano status i harmonogram serwisowy maszyny."
                    } }, modifier = Modifier.fillMaxWidth()) { Icon(Icons.Default.Save, null); Spacer(Modifier.width(8.dp)); Text("Zapisz stan maszyny") }
                }
            }
        }
        item { Text("Nowy wpis serwisowy", style = MaterialTheme.typography.titleLarge) }
        item {
            var categoryExpanded by remember { mutableStateOf(false) }
            ExposedDropdownMenuBox(expanded = categoryExpanded, onExpandedChange = { categoryExpanded = it }) {
                OutlinedTextField(value = category, onValueChange = {}, readOnly = true, label = { Text("Rodzaj czynności") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(categoryExpanded) }, modifier = Modifier.fillMaxWidth().menuAnchor())
                ExposedDropdownMenu(expanded = categoryExpanded, onDismissRequest = { categoryExpanded = false }) { listOf("Przegląd", "Naprawa", "Wymiana części", "Diagnostyka", "Konserwacja", "Inne").forEach { option -> DropdownMenuItem(text = { Text(option) }, onClick = { category = option; categoryExpanded = false }) } }
            }
        }
        item { OutlinedTextField(title, { title = it }, label = { Text("Tytuł wpisu") }, modifier = Modifier.fillMaxWidth(), singleLine = true) }
        item { OutlinedTextField(description, { description = it }, label = { Text("Opis wykonanych prac") }, modifier = Modifier.fillMaxWidth(), minLines = 2) }
        item { OutlinedTextField(partsNumbers, { partsNumbers = it }, label = { Text("Numery wymienionych części") }, modifier = Modifier.fillMaxWidth()) }
        item { OutlinedTextField(meterHours, { meterHours = it }, label = { Text("Motogodziny / przebieg (opcjonalnie)") }, modifier = Modifier.fillMaxWidth(), singleLine = true) }
        item { OutlinedTextField(cost, { cost = it }, label = { Text("Koszt (kwota)") }, modifier = Modifier.fillMaxWidth(), singleLine = true) }
        item { OutlinedTextField(currency, { currency = it.uppercase().take(3) }, label = { Text("Waluta ISO 4217 (np. PLN, EUR, USD)") }, modifier = Modifier.fillMaxWidth(), singleLine = true) }
        item { OutlinedTextField(technician, { technician = it }, label = { Text("Serwisant / wykonawca") }, modifier = Modifier.fillMaxWidth(), singleLine = true) }
        item { OutlinedTextField(nextServiceDate, { nextServiceDate = it }, label = { Text("Termin następnego przeglądu (np. 2027-03-15)") }, modifier = Modifier.fillMaxWidth(), singleLine = true) }
        item {
            Button(enabled = selectedMachine != null && title.isNotBlank(), onClick = {
                scope.launch {
                    dao.saveServiceRecord(ServiceRecordEntity(UUID.randomUUID().toString(), selectedMachineId, System.currentTimeMillis(), category, title.trim(), description.trim(), partsNumbers.trim(), meterHours.trim(), cost.trim(), currency.trim(), technician.trim(), nextServiceDate.trim()))
                    title = ""; description = ""; partsNumbers = ""; meterHours = ""; cost = ""; currency = ""; technician = ""; nextServiceDate = ""
                    status = "Dodano wpis do historii serwisowej."
                }
            }, modifier = Modifier.fillMaxWidth()) { Icon(Icons.Default.Save, null); Spacer(Modifier.width(8.dp)); Text("Zapisz wpis serwisowy") }
        }
        item { Divider(); Text("Rejestr awarii", style = MaterialTheme.typography.titleLarge); Text("Oddzielny rejestr zgłoszeń z priorytetem, statusem i sposobem usunięcia.", style = MaterialTheme.typography.bodySmall) }
        item { OutlinedTextField(faultTitle, { faultTitle = it }, label = { Text("Tytuł awarii") }, modifier = Modifier.fillMaxWidth(), singleLine = true) }
        item { OutlinedTextField(faultDescription, { faultDescription = it }, label = { Text("Opis objawów / diagnoza") }, modifier = Modifier.fillMaxWidth(), minLines = 2) }
        item { OutlinedTextField(faultResolution, { faultResolution = it }, label = { Text("Sposób usunięcia awarii (opcjonalnie)") }, modifier = Modifier.fillMaxWidth(), minLines = 2) }
        item { OutlinedTextField(faultPartsNumbers, { faultPartsNumbers = it }, label = { Text("Użyte części / numery katalogowe") }, modifier = Modifier.fillMaxWidth()) }
        item {
            var priorityMenu by remember { mutableStateOf(false) }
            ExposedDropdownMenuBox(expanded = priorityMenu, onExpandedChange = { priorityMenu = it }) {
                OutlinedTextField(faultPriority, {}, readOnly = true, label = { Text("Priorytet") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(priorityMenu) }, modifier = Modifier.fillMaxWidth().menuAnchor())
                ExposedDropdownMenu(expanded = priorityMenu, onDismissRequest = { priorityMenu = false }) { listOf("Niski", "Średni", "Wysoki", "Krytyczny").forEach { value -> DropdownMenuItem(text = { Text(value) }, onClick = { faultPriority = value; priorityMenu = false }) } }
            }
        }
        item { OutlinedTextField(faultTechnician, { faultTechnician = it }, label = { Text("Osoba odpowiedzialna (opcjonalnie)") }, modifier = Modifier.fillMaxWidth(), singleLine = true) }
        item { Button(enabled = selectedMachine != null && faultTitle.isNotBlank(), onClick = { scope.launch { dao.saveMachineFault(MachineFaultEntity(UUID.randomUUID().toString(), selectedMachineId, System.currentTimeMillis(), faultTitle.trim(), faultDescription.trim(), faultPriority, "Nowa", faultResolution.trim(), faultPartsNumbers.trim(), faultTechnician.trim())); faultTitle = ""; faultDescription = ""; faultResolution = ""; faultPartsNumbers = ""; faultTechnician = ""; status = "Dodano zgłoszenie awarii." } }, modifier = Modifier.fillMaxWidth()) { Text("Dodaj zgłoszenie awarii") } }
        if (machineFaults.isEmpty()) item { Text("Brak zgłoszeń awarii dla tej maszyny.", style = MaterialTheme.typography.bodySmall) }
        items(machineFaults, key = { it.faultId }) { fault ->
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                    Text(fault.title, style = MaterialTheme.typography.titleMedium)
                    Text("${fault.priority} • ${fault.status} • ${dateFormat.format(java.util.Date(fault.reportedAt))}", style = MaterialTheme.typography.labelSmall)
                    if (fault.description.isNotBlank()) Text(fault.description)
                    if (fault.resolution.isNotBlank()) Text("Rozwiązanie: ${fault.resolution}", style = MaterialTheme.typography.bodySmall)
                    if (fault.partsNumbers.isNotBlank()) Text("Części: ${fault.partsNumbers}", style = MaterialTheme.typography.bodySmall)
                    if (fault.technician.isNotBlank()) Text("Odpowiedzialny: ${fault.technician}", style = MaterialTheme.typography.bodySmall)
                    var faultStatusMenu by remember(fault.faultId) { mutableStateOf(false) }
                    Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                        TextButton(onClick = { faultStatusMenu = true }) { Text("Status: ${fault.status}") }
                        DropdownMenu(expanded = faultStatusMenu, onDismissRequest = { faultStatusMenu = false }) { listOf("Nowa", "W trakcie", "Usunięta").forEach { value -> DropdownMenuItem(text = { Text(value) }, onClick = { scope.launch { dao.saveMachineFault(fault.copy(status = value)); faultStatusMenu = false } }) } }
                        Spacer(Modifier.weight(1f))
                        TextButton(onClick = { scope.launch { dao.deleteMachineFault(fault.faultId) } }) { Text("Usuń") }
                    }
                }
            }
        }
        item { Text(status, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.secondary) }
        if (costTotals.isNotEmpty()) item { Text("Suma zarejestrowanych kosztów: " + costTotals.entries.sortedBy { it.key }.joinToString(" • ") { (code, amount) -> "${amount.stripTrailingZeros().toPlainString()} $code" }, style = MaterialTheme.typography.bodyMedium) }
        item { Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) { Text("Historia (${machineRecords.size})", style = MaterialTheme.typography.titleLarge); TextButton(onClick = { shareReport() }, enabled = machineRecords.isNotEmpty()) { Icon(Icons.Default.PictureAsPdf, null); Spacer(Modifier.width(4.dp)); Text("Raport PDF") } } }
        if (machineRecords.isEmpty()) item { Text("Brak wpisów dla wybranej maszyny.", style = MaterialTheme.typography.bodyMedium) }
        items(machineRecords, key = { it.recordId }) { record ->
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) { Text(record.title, style = MaterialTheme.typography.titleMedium, modifier = Modifier.weight(1f)); TextButton(onClick = { scope.launch { dao.deleteServiceRecord(record.recordId) } }) { Text("Usuń") } }
                    Text("${record.category} • ${dateFormat.format(java.util.Date(record.performedAt))}", style = MaterialTheme.typography.labelMedium)
                    if (record.description.isNotBlank()) Text(record.description)
                    if (record.partsNumbers.isNotBlank()) Text("Części: ${record.partsNumbers}")
                    val metrics = listOf(record.meterHours.takeIf { it.isNotBlank() }?.let { "Motogodziny: $it" }, record.cost.takeIf { it.isNotBlank() }?.let { "Koszt: $it ${record.currency}" }).filterNotNull().joinToString(" • ")
                    if (metrics.isNotBlank()) Text(metrics, style = MaterialTheme.typography.bodySmall)
                    if (record.technician.isNotBlank()) Text("Wykonawca: ${record.technician}", style = MaterialTheme.typography.bodySmall)
                    if (record.nextServiceDate.isNotBlank()) Text("Następny przegląd: ${record.nextServiceDate}", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}

private fun diagramPdfPageCount(path: String): Int? = runCatching {
    val file = File(path)
    if (!file.isFile || !path.lowercase().endsWith(".pdf")) return@runCatching null
    ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY).use { descriptor ->
        PdfRenderer(descriptor).use { renderer -> renderer.pageCount }
    }
}.getOrNull()

private fun renderDiagramPdfPage(path: String, pageIndex: Int): Bitmap? = runCatching {
    val file = File(path)
    ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY).use { descriptor ->
        PdfRenderer(descriptor).use { renderer ->
            if (pageIndex !in 0 until renderer.pageCount) return@use null
            renderer.openPage(pageIndex).use { page ->
                val scale = minOf(2.5f, 2200f / maxOf(page.width, page.height).toFloat())
                val bitmap = Bitmap.createBitmap((page.width * scale).toInt().coerceAtLeast(1), (page.height * scale).toInt().coerceAtLeast(1), Bitmap.Config.ARGB_8888)
                bitmap.eraseColor(android.graphics.Color.WHITE)
                page.render(bitmap, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
                bitmap
            }
        }
    }
}.getOrNull()

private fun sameDiagramMachineId(left: String, right: String): Boolean =
    left.lowercase().filter { it.isLetterOrDigit() } == right.lowercase().filter { it.isLetterOrDigit() }

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun TechnicalDiagramsPage(
    modifier: Modifier,
    machineCatalog: List<Machine>,
    partCatalog: List<Part>,
    compatibilityRows: List<CompatibilityEntity>,
    dao: CatalogDao
) {
    val context = LocalContext.current
    val diagramScope = rememberCoroutineScope()
    var officialDiagramLoading by remember { mutableStateOf(false) }
    var officialDiagramStatus by remember { mutableStateOf("Oficjalne schematy NUC 244NX można pobrać na żądanie.") }
    val diagrams by dao.observeTechnicalDiagrams().collectAsState(initial = emptyList())
    val markers by dao.observeDiagramMarkers().collectAsState(initial = emptyList())
    var selectedMachineId by remember { mutableStateOf(machineCatalog.firstOrNull()?.let { "${it.brand.lowercase()}|${it.model.lowercase()}" }.orEmpty()) }
    var title by remember { mutableStateOf("") }
    var assembly by remember { mutableStateOf("") }
    var source by remember { mutableStateOf("") }
    var selectedDiagramId by remember { mutableStateOf("") }
    var selectedCompatibilityId by remember { mutableStateOf("") }
    var pdfPageIndex by remember { mutableStateOf(0) }
    var zoom by remember { mutableStateOf(1f) }
    var pan by remember { mutableStateOf(Offset.Zero) }
    var status by remember { mutableStateOf("Dodaj własny schemat lub dokument, do którego masz prawo.") }
    val selectedDiagram = diagrams.firstOrNull { it.diagramId == selectedDiagramId }
    val machineRelations = compatibilityRows.filter { it.machineId == selectedMachineId }
    val selectedMarkers = markers.filter { it.diagramId == selectedDiagramId }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            runCatching {
                val dir = File(context.filesDir, "technical_diagrams").apply { mkdirs() }
                val extension = if (context.contentResolver.getType(uri)?.equals("application/pdf", ignoreCase = true) == true || uri.toString().substringBefore('?').lowercase().endsWith(".pdf")) "pdf" else "img"
                val target = File(dir, "${UUID.randomUUID()}_${uri.lastPathSegment?.substringAfterLast('/')?.takeLast(40) ?: "diagram"}.$extension")
                context.contentResolver.openInputStream(uri)?.use { input -> FileOutputStream(target).use { output -> input.copyTo(output) } }
                    ?: error("Nie można odczytać wybranego pliku")
                val id = UUID.randomUUID().toString()
                kotlinx.coroutines.MainScope().launch {
                    dao.saveTechnicalDiagram(TechnicalDiagramEntity(id, selectedMachineId, title.ifBlank { "Schemat techniczny" }, assembly.ifBlank { "Zespół nieprzypisany" }, target.absolutePath, source.trim()))
                    selectedDiagramId = id
                    status = "Dodano schemat. Dotknij rysunku, aby dodać oznaczenie pozycji."
                }
            }.onFailure { status = "Nie udało się dodać pliku: ${it.message}" }
        }
    }
    val machine = machineCatalog.firstOrNull { "${it.brand.lowercase()}|${it.model.lowercase()}" == selectedMachineId }
    LazyColumn(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item {
            Text("Graficzny katalog schematów", style = MaterialTheme.typography.headlineSmall)
            Text("Możesz dodawać własne schematy oraz pobierać oficjalne dokumenty OEM dla obsługiwanych modeli. Dokumenty są przechowywane lokalnie.", style = MaterialTheme.typography.bodySmall)
        }
        item {
            OutlinedButton(
                onClick = { selectedMachineId = "numatic|nuc 244nx"; selectedDiagramId = "" },
                modifier = Modifier.fillMaxWidth()
            ) { Text("Pokaż dokumentację Numatic NUC 244NX") }
        }
        item {
            var expanded by remember { mutableStateOf(false) }
            ExposedDropdownMenuBox(expanded = expanded, onExpandedChange = { expanded = it }) {
                OutlinedTextField(value = machine?.let { "${it.brand} ${it.model}" }.orEmpty(), onValueChange = {}, readOnly = true, label = { Text("Maszyna") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded) }, modifier = Modifier.fillMaxWidth().menuAnchor())
                ExposedDropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
                    machineCatalog.forEach { item -> DropdownMenuItem(text = { Text("${item.brand} ${item.model}") }, onClick = { selectedMachineId = "${item.brand.lowercase()}|${item.model.lowercase()}"; selectedDiagramId = ""; expanded = false }) }
                }
            }
        }
        item { OutlinedTextField(title, { title = it }, label = { Text("Nazwa schematu") }, modifier = Modifier.fillMaxWidth(), singleLine = true) }
        item { OutlinedTextField(assembly, { assembly = it }, label = { Text("Zespół techniczny") }, modifier = Modifier.fillMaxWidth(), singleLine = true) }
        item { OutlinedTextField(source, { source = it }, label = { Text("Źródło / dokument / strona (opcjonalnie)") }, modifier = Modifier.fillMaxWidth(), singleLine = true) }
        item { Button(onClick = { picker.launch(arrayOf("image/*", "application/pdf")) }, enabled = selectedMachineId.isNotBlank()) { Icon(Icons.Default.AddPhotoAlternate, null); Spacer(Modifier.width(6.dp)); Text("Dodaj schemat (obraz / PDF)") } }
        item { Text(status, style = MaterialTheme.typography.bodySmall) }
        if (machine != null) {
            item {
                OutlinedButton(onClick = {
                    val query = machine.brand + " " + machine.model + " official service manual exploded parts diagram wiring schematic"
                    val url = "https://www.google.com/search?q=" + java.net.URLEncoder.encode(query, "UTF-8")
                    runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) }
                }, modifier = Modifier.fillMaxWidth()) { Text("Szukaj oficjalnych schematów i części OEM dla tego modelu") }
            }
        }
        if (listOf("numatic|nuc 244nx","numatic|nuc 244nx-r","numatic|244nx-rc").any { sameDiagramMachineId(selectedMachineId,it) }) {
            item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("Numatic NUC 244NX – dokumentacja producenta", style = MaterialTheme.typography.titleMedium)
                        Text("Dokumenty producenta. Otwórz wybrany rysunek online albo pobierz cały pakiet do pamięci telefonu, aby korzystać z niego offline.", style = MaterialTheme.typography.bodySmall)
                        nuc244NxOfficialDiagrams.forEach { resource ->
                            TextButton(
                                onClick = {
                                    runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(resource.url))) }
                                        .onFailure { officialDiagramStatus = "Nie można otworzyć dokumentu: ${it.localizedMessage ?: "błąd"}" }
                                },
                                modifier = Modifier.fillMaxWidth()
                            ) { Text(resource.title) }
                        }
                        Button(
                            enabled = !officialDiagramLoading, modifier = Modifier.fillMaxWidth(),
                            onClick = {
                                officialDiagramLoading = true
                                officialDiagramStatus = "Pobieranie dokumentacji Numatic…"
                                diagramScope.launch {
                                    var downloaded = 0; var skipped = 0; var errors = 0
                                    val directory = File(context.filesDir, "technical_diagrams").apply { mkdirs() }
                                    nuc244NxOfficialDiagrams.forEach { resource ->
                                        if (diagrams.any { it.machineId == selectedMachineId && it.source == resource.url }) skipped++
                                        else {
                                            val target = File(directory, "NUC244NX_${UUID.randomUUID()}.pdf")
                                            try {
                                                downloadOfficialNumaticDiagram(resource.url, target)
                                                dao.saveTechnicalDiagram(TechnicalDiagramEntity(
                                                    UUID.randomUUID().toString(), selectedMachineId, resource.title,
                                                    resource.assembly, target.absolutePath, resource.url
                                                ))
                                                downloaded++
                                            } catch (_: Exception) { target.delete(); errors++ }
                                        }
                                    }
                                    officialDiagramStatus = "Pobrano: $downloaded • już zapisane: $skipped • błędy: $errors."
                                    officialDiagramLoading = false
                                }
                            }
                        ) { Text(if (officialDiagramLoading) "Pobieranie…" else "Pobierz oficjalne schematy OEM NUC 244NX") }
                        Text(officialDiagramStatus, style = MaterialTheme.typography.bodySmall)
                        TextButton(onClick = {
                            runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://numaticsupport.com/technical-documents/nuc244nx/"))) }
                        }) { Text("Otwórz centrum wsparcia Numatic") }
                    }
                }
            }
        }
        item { Text("Zapisane schematy", style = MaterialTheme.typography.titleLarge) }
        items(diagrams.filter { sameDiagramMachineId(it.machineId, selectedMachineId) }) { diagram ->
            Card(Modifier.fillMaxWidth().clickable { selectedDiagramId = diagram.diagramId; pdfPageIndex = 0; zoom = 1f; pan = Offset.Zero }) {
                Row(Modifier.fillMaxWidth().padding(12.dp), horizontalArrangement = Arrangement.SpaceBetween) {
                    Column(Modifier.weight(1f)) { Text(diagram.title, style = MaterialTheme.typography.titleMedium); Text("${diagram.assembly} • ${markers.count { it.diagramId == diagram.diagramId }} oznaczeń", style = MaterialTheme.typography.bodySmall); if (diagram.source.isNotBlank()) Text("Źródło: ${diagram.source}", style = MaterialTheme.typography.bodySmall) }
                    if (selectedDiagramId == diagram.diagramId) Icon(Icons.Default.CheckCircle, contentDescription = "Wybrany")
                    TextButton(onClick = { kotlinx.coroutines.MainScope().launch { dao.deleteDiagramMarkersForDiagram(diagram.diagramId); dao.deleteTechnicalDiagram(diagram.diagramId); File(diagram.filePath).delete(); if (selectedDiagramId == diagram.diagramId) selectedDiagramId = "" } }) { Text("Usuń") }
                }
            }
        }
        if (selectedDiagram != null) {
            item {
                Text("${selectedDiagram.title} – oznaczanie pozycji", style = MaterialTheme.typography.titleLarge)
                val isPdf = selectedDiagram.filePath.lowercase().endsWith(".pdf")
                val pageCount = remember(selectedDiagram.filePath) { if (isPdf) diagramPdfPageCount(selectedDiagram.filePath) ?: 0 else 1 }
                val bitmap = remember(selectedDiagram.filePath, pdfPageIndex) {
                    if (isPdf) renderDiagramPdfPage(selectedDiagram.filePath, pdfPageIndex)?.asImageBitmap()
                    else android.graphics.BitmapFactory.decodeFile(selectedDiagram.filePath)?.asImageBitmap()
                }
                val markerColor = MaterialTheme.colorScheme.error
                val currentZoom by rememberUpdatedState(zoom)
                val currentPan by rememberUpdatedState(pan)
                if (bitmap == null) {
                    Text("Nie można wyświetlić pliku. Obsługiwane są obrazy JPG/PNG i dokumenty PDF.", color = MaterialTheme.colorScheme.error)
                } else {
                    if (isPdf && pageCount > 1) {
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Center, verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                            TextButton(onClick = { pdfPageIndex = (pdfPageIndex - 1).coerceAtLeast(0); zoom = 1f; pan = Offset.Zero }, enabled = pdfPageIndex > 0) { Text("Poprzednia") }
                            Text("Strona ${pdfPageIndex + 1} / $pageCount", style = MaterialTheme.typography.bodyMedium)
                            TextButton(onClick = { pdfPageIndex = (pdfPageIndex + 1).coerceAtMost(pageCount - 1); zoom = 1f; pan = Offset.Zero }, enabled = pdfPageIndex < pageCount - 1) { Text("Następna") }
                        }
                    }
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
                        TextButton(onClick = { zoom = 1f; pan = Offset.Zero }) { Text("Resetuj powiększenie") }
                    }
                    Box(Modifier.fillMaxWidth().height(420.dp)
                        .pointerInput(selectedDiagramId) {
                            detectTransformGestures { _, panChange, zoomChange, _ ->
                                val nextZoom = (currentZoom * zoomChange).coerceIn(1f, 5f)
                                zoom = nextZoom
                                pan = if (nextZoom <= 1f) Offset.Zero else currentPan + panChange
                            }
                        }
                        .pointerInput(selectedDiagramId, selectedCompatibilityId, bitmap.width, bitmap.height, zoom, pan) {
                            detectTapGestures { point ->
                                val untransformed = Offset((point.x - size.width / 2f - pan.x) / zoom + size.width / 2f, (point.y - size.height / 2f - pan.y) / zoom + size.height / 2f)
                                val fitScale = minOf(size.width / bitmap.width.toFloat(), size.height / bitmap.height.toFloat())
                                val renderedWidth = bitmap.width * fitScale
                                val renderedHeight = bitmap.height * fitScale
                                val left = (size.width - renderedWidth) / 2f
                                val top = (size.height - renderedHeight) / 2f
                                if (selectedCompatibilityId.isNotBlank() && untransformed.x in left..(left + renderedWidth) && untransformed.y in top..(top + renderedHeight)) {
                                    val nx = ((untransformed.x - left) / renderedWidth).coerceIn(0f, 1f)
                                    val ny = ((untransformed.y - top) / renderedHeight).coerceIn(0f, 1f)
                                    val relation = machineRelations.firstOrNull { it.compatibilityId == selectedCompatibilityId }
                                    val label = relation?.diagramPosition?.ifBlank { "${selectedMarkers.size + 1}" } ?: "${selectedMarkers.size + 1}"
                                    kotlinx.coroutines.MainScope().launch { dao.saveDiagramMarker(DiagramMarkerEntity(UUID.randomUUID().toString(), selectedDiagramId, selectedCompatibilityId, label, nx, ny)); status = "Dodano oznaczenie $label." }
                                } else status = if (selectedCompatibilityId.isBlank()) "Najpierw wybierz powiązaną część poniżej." else "Dotknij obszaru rysunku, nie marginesu."
                            }
                        }) {
                        Box(Modifier.fillMaxSize().graphicsLayer(scaleX = zoom, scaleY = zoom, translationX = pan.x, translationY = pan.y)) {
                            Image(bitmap, contentDescription = selectedDiagram.title, modifier = Modifier.fillMaxSize(), contentScale = ContentScale.Fit)
                            Canvas(Modifier.fillMaxSize()) {
                                val fitScale = minOf(size.width / bitmap.width.toFloat(), size.height / bitmap.height.toFloat())
                                val renderedWidth = bitmap.width * fitScale
                                val renderedHeight = bitmap.height * fitScale
                                val left = (size.width - renderedWidth) / 2f
                                val top = (size.height - renderedHeight) / 2f
                                selectedMarkers.forEach { marker ->
                                    val x = left + marker.x * renderedWidth
                                    val y = top + marker.y * renderedHeight
                                    drawCircle(markerColor, radius = 13.dp.toPx(), center = Offset(x, y))
                                    drawCircle(Color.White, radius = 13.dp.toPx(), center = Offset(x, y), style = androidx.compose.ui.graphics.drawscope.Stroke(width = 2.dp.toPx()))
                                    drawIntoCanvas { canvas ->
                                        val paint = android.graphics.Paint().apply { color = android.graphics.Color.WHITE; textSize = 11.dp.toPx(); textAlign = android.graphics.Paint.Align.CENTER; isFakeBoldText = true }
                                        canvas.nativeCanvas.drawText(marker.label.take(5), x, y + 4.dp.toPx(), paint)
                                    }
                                }
                            }
                        }
                    }
                    Text("Powiększaj i przesuwaj dwoma palcami. Oznaczenia pozostają przypięte do tych samych miejsc rysunku. Dotknij, aby dodać pozycję.", style = MaterialTheme.typography.bodySmall)
                }
            }
            item {
                var expanded by remember { mutableStateOf(false) }
                val chosen = machineRelations.firstOrNull { it.compatibilityId == selectedCompatibilityId }
                val chosenPart = chosen?.let { rel -> partCatalog.firstOrNull { "${it.brand.lowercase()}|${it.number}" == rel.partId } }
                ExposedDropdownMenuBox(expanded = expanded, onExpandedChange = { expanded = it }) {
                    OutlinedTextField(value = chosenPart?.let { "${it.number} • ${it.name}" } ?: "Wybierz powiązaną część", onValueChange = {}, readOnly = true, label = { Text("Część dla nowego oznaczenia") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded) }, modifier = Modifier.fillMaxWidth().menuAnchor())
                    ExposedDropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
                        machineRelations.forEach { relation ->
                            val part = partCatalog.firstOrNull { "${it.brand.lowercase()}|${it.number}" == relation.partId }
                            DropdownMenuItem(text = { Text("${relation.diagramPosition.ifBlank { "—" }} • ${part?.number ?: relation.partId} • ${part?.name.orEmpty()}") }, onClick = { selectedCompatibilityId = relation.compatibilityId; expanded = false })
                        }
                    }
                }
                if (machineRelations.isEmpty()) Text("Brak relacji części dla tej maszyny. Najpierw dodaj je w module Zarządzaj.", style = MaterialTheme.typography.bodySmall)
            }
            items(selectedMarkers) { marker ->
                val relation = machineRelations.firstOrNull { it.compatibilityId == marker.compatibilityId }
                val part = relation?.let { rel -> partCatalog.firstOrNull { "${it.brand.lowercase()}|${it.number}" == rel.partId } }
                ListItem(headlineContent = { Text("${marker.label} • ${part?.number ?: "Brak części"}") }, supportingContent = { Text(part?.name ?: "Relacja nieznaleziona") }, trailingContent = { TextButton(onClick = { kotlinx.coroutines.MainScope().launch { dao.deleteDiagramMarker(marker.markerId) } }) { Text("Usuń") } })
            }
        }
    }
}

@Composable
private fun BrandIntroScreen() {
    val orbit = rememberInfiniteTransition(label = "brand-orbit")
    val rotation by orbit.animateFloat(
        initialValue = 0f, targetValue = 360f,
        animationSpec = infiniteRepeatable(tween(2600, easing = LinearEasing)),
        label = "logo-rotation"
    )
    val pulse by orbit.animateFloat(
        initialValue = 0.94f, targetValue = 1.06f,
        animationSpec = infiniteRepeatable(tween(950), repeatMode = androidx.compose.animation.core.RepeatMode.Reverse),
        label = "logo-pulse"
    )
    Box(
        Modifier.fillMaxSize().background(
            Brush.linearGradient(listOf(Color(0xFF062F32), Color(0xFF006B61), Color(0xFF123F5A)))
        ),
        contentAlignment = Alignment.Center
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
            Box(
                Modifier.size(132.dp).graphicsLayer {
                    rotationZ = rotation
                    scaleX = pulse
                    scaleY = pulse
                }.background(Color.White.copy(alpha = 0.12f), CircleShape),
                contentAlignment = Alignment.Center
            ) {
                Icon(Icons.Default.CleaningServices, contentDescription = "Clean Tech", tint = Color.White, modifier = Modifier.size(68.dp))
            }
            Spacer(Modifier.height(26.dp))
            Text("Clean Tech", color = Color.White, fontSize = 34.sp, fontWeight = FontWeight.Bold)
            Text("by GAEL", color = Color(0xFFB7F2E8), fontSize = 18.sp, fontWeight = FontWeight.SemiBold, letterSpacing = 4.sp)
            Spacer(Modifier.height(28.dp))
            LinearProgressIndicator(
                modifier = Modifier.width(112.dp),
                color = Color.White,
                trackColor = Color.White.copy(alpha = 0.22f)
            )
        }
    }
}

@Composable
private fun HomeQuickCard(title: String, subtitle: String, icon: ImageVector, onClick: () -> Unit, modifier: Modifier = Modifier) {
    Card(
        onClick = onClick,
        modifier = modifier,
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Icon(icon, contentDescription = null, tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(27.dp))
            Text(title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
            Text(subtitle, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable
private fun HomePage(modifier: Modifier, onGo: (String) -> Unit) {
    LazyColumn(modifier.fillMaxSize().padding(horizontal = 16.dp, vertical = 14.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        item {
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(28.dp),
                colors = CardDefaults.cardColors(containerColor = Color(0xFF075C56))
            ) {
                Column(
                    Modifier.fillMaxWidth().background(
                        Brush.linearGradient(listOf(Color(0xFF075C56), Color(0xFF123F5A)))
                    ).padding(22.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    Text("AML CLEAN TECH", color = Color(0xFFB7F2E8), style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.Bold, letterSpacing = 2.sp)
                    Text("Technologia czystości.\nWszystko pod kontrolą.", color = Color.White, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                    Text("Maszyny, dokumentacja, części i serwis w jednym miejscu.", color = Color.White.copy(alpha = 0.88f), style = MaterialTheme.typography.bodyMedium)
                    Button(
                        onClick = { onGo("Skanuj") },
                        colors = ButtonDefaults.buttonColors(containerColor = Color.White, contentColor = Color(0xFF075C56)),
                        shape = RoundedCornerShape(14.dp)
                    ) {
                        Icon(Icons.Default.CameraAlt, contentDescription = null)
                        Spacer(Modifier.width(8.dp))
                        Text("Skanuj maszynę", fontWeight = FontWeight.Bold)
                    }
                    Text("by GAEL  •  ALFA 3.26", color = Color.White.copy(alpha = 0.78f), style = MaterialTheme.typography.labelSmall)
                }
            }
        }
        item {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                Text("Twoje centrum pracy", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                Text("CLEAN TECH", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.Bold)
            }
        }
        item {
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                HomeQuickCard("Baza maszyn", "Modele i producenci", Icons.Default.CleaningServices, { onGo("Maszyny") }, Modifier.weight(1f))
                HomeQuickCard("Części", "Numery i zamienniki", Icons.Default.Build, { onGo("Części") }, Modifier.weight(1f))
            }
        }
        item {
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                HomeQuickCard("Serwis", "Historia i przeglądy", Icons.Default.BuildCircle, { onGo("Serwis") }, Modifier.weight(1f))
                HomeQuickCard("Schematy", "Dokumentacja techniczna", Icons.Default.AccountTree, { onGo("Schematy") }, Modifier.weight(1f))
            }
        }
        item {
            Card(
                modifier = Modifier.fillMaxWidth().clickable { onGo("Więcej") },
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.secondaryContainer),
                shape = RoundedCornerShape(18.dp)
            ) {
                Row(Modifier.fillMaxWidth().padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.Apps, contentDescription = null, tint = MaterialTheme.colorScheme.onSecondaryContainer)
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text("Pozostałe narzędzia", fontWeight = FontWeight.SemiBold)
                        Text("Zarządzanie katalogiem, dane i informacje", style = MaterialTheme.typography.bodySmall)
                    }
                    Icon(Icons.Default.ChevronRight, contentDescription = null)
                }
            }
        }
        item { Text("Kontakt: gael.pl@gmail.com", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
    }
}

@Composable
private fun MorePage(modifier: Modifier, onGo: (String) -> Unit) {
    val entries = listOf(
        Triple("Serwis", "Historia napraw, przeglądy i raporty", Icons.Default.BuildCircle),
        Triple("Schematy", "Rysunki techniczne i dokumentacja OEM", Icons.Default.AccountTree),
        Triple("Zarządzaj", "Dodawanie i edycja maszyn oraz części", Icons.Default.Edit),
        Triple("Dane", "Import, eksport i kopie katalogu", Icons.Default.Folder),
        Triple("Info", "Informacje o AML CleanTech by GAEL", Icons.Default.Info)
    )
    LazyColumn(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item {
            Text("Więcej narzędzi", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
            Text("Dodatkowe moduły aplikacji", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        items(entries) { entry ->
            Card(
                onClick = { onGo(entry.first) },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(18.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
            ) {
                ListItem(
                    headlineContent = { Text(entry.first, fontWeight = FontWeight.SemiBold) },
                    supportingContent = { Text(entry.second) },
                    leadingContent = { Icon(entry.third, contentDescription = null, tint = MaterialTheme.colorScheme.primary) },
                    trailingContent = { Icon(Icons.Default.ChevronRight, contentDescription = null) }
                )
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun MachinesPage(modifier: Modifier, machineCatalog: List<Machine>, search: String, onSearch: (String) -> Unit, type: String, onType: (String) -> Unit, brand: String, onBrand: (String) -> Unit, productGroup: String, onProductGroup: (String) -> Unit, onSelect: (Machine) -> Unit) {
    val filtered = machineCatalog.filter { (search.isBlank() || "${it.brand} ${it.model} ${it.note} ${it.variant} ${it.serialNumberFrom} ${it.serialNumberTo} ${it.specs.joinToString(" ")}".contains(search, true)) && (type == "Wszystkie" || it.type == type) && (brand == "Wszyscy producenci" || it.brand == brand) && (productGroup == "Wszystkie grupy" || it.productGroup == productGroup) }
    LazyColumn(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        item { Text("Baza maszyn", style = MaterialTheme.typography.headlineSmall) }
        item { OutlinedTextField(search, onSearch, Modifier.fillMaxWidth(), label = { Text("Szukaj modelu lub producenta") }, leadingIcon = { Icon(Icons.Default.Search, null) }, singleLine = true) }
        item { Text("Typ konstrukcji", style = MaterialTheme.typography.titleSmall) }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                machineTypes.chunked(2).forEach { row -> Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) { row.forEach { t -> FilterChip(selected = type == t, onClick = { onType(t) }, label = { Text(t) }) } } }
            }
        }
        item { Text("Grupa urządzeń", style = MaterialTheme.typography.titleSmall) }
        item {
            var groupExpanded by remember { mutableStateOf(false) }
            ExposedDropdownMenuBox(expanded = groupExpanded, onExpandedChange = { groupExpanded = it }) {
                OutlinedTextField(productGroup, {}, Modifier.fillMaxWidth().menuAnchor(), readOnly = true, label = { Text("Filtr grupy produktów") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(groupExpanded) })
                ExposedDropdownMenu(expanded = groupExpanded, onDismissRequest = { groupExpanded = false }) {
                    (productGroups + machineCatalog.map { it.productGroup }).distinct().forEach { g -> DropdownMenuItem(text = { Text(g) }, onClick = { onProductGroup(g); groupExpanded = false }) }
                }
            }
        }
        item { Text("Producent", style = MaterialTheme.typography.titleSmall) }
        item {
            var expanded by remember { mutableStateOf(false) }
            ExposedDropdownMenuBox(expanded = expanded, onExpandedChange = { expanded = it }) {
                OutlinedTextField(brand, {}, Modifier.fillMaxWidth().menuAnchor(), readOnly = true, label = { Text("Filtr producenta") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded) })
                ExposedDropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
                    (listOf("Wszyscy producenci") + (manufacturers + machineCatalog.map { it.brand }).distinct().sorted()).forEach { b -> DropdownMenuItem(text = { Text(b) }, onClick = { onBrand(b); expanded = false }) }
                }
            }
        }
        item { Text("Wyniki: ${filtered.size}", style = MaterialTheme.typography.labelMedium) }
        items(filtered) { m -> Card(Modifier.fillMaxWidth().clickable { onSelect(m) }) { ListItem(headlineContent = { Text("${m.brand} ${m.model}") }, supportingContent = { Text("${m.productGroup} • ${m.type} • ${m.note}") }, leadingContent = { Icon(Icons.Default.CleaningServices, null) }, trailingContent = { Icon(Icons.Default.ChevronRight, null) }) } }
        if (filtered.isEmpty()) item { Text("Brak modeli spełniających kryteria.") }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun MachineDetailPage(modifier: Modifier, machine: Machine, partCatalog: List<Part>, compatibilityRows: List<CompatibilityEntity>, onBack: () -> Unit, onSelectPart: (Part) -> Unit) {
    val machineId = "${machine.brand.lowercase()}|${machine.model.lowercase()}"
    val explicitRelations = compatibilityRows.filter { it.machineId == machineId }
    val availableAssemblies = listOf("Wszystkie zespoły") + explicitRelations.map { it.assembly.trim() }
        .filter { it.isNotBlank() }.distinct().sorted()
    var selectedAssembly by remember(machineId) { mutableStateOf("Wszystkie zespoły") }
    var assemblyMenuExpanded by remember { mutableStateOf(false) }
    val visibleRelations = explicitRelations.filter {
        selectedAssembly == "Wszystkie zespoły" || it.assembly.equals(selectedAssembly, ignoreCase = true)
    }
    val relatedParts = partCatalog.filter { part ->
        part.brand.equals(machine.brand, true) && (
            part.model.equals(machine.model, true) ||
            part.model.split(Regex("[/,]")).any { it.trim().equals(machine.model, true) }
        )
    }
    LazyColumn(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item {
            TextButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, null); Spacer(Modifier.width(6.dp)); Text("Wróć do listy") }
            Text("${machine.brand} ${machine.model}", style = MaterialTheme.typography.headlineSmall)
            Text(machine.type, style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.primary)
        }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text("Wariant / konfiguracja", style = MaterialTheme.typography.titleMedium)
                    Text(machine.variant)
                    if (machine.serialNumberFrom.isNotBlank() || machine.serialNumberTo.isNotBlank()) Text("Zakres numerów seryjnych: ${machine.serialNumberFrom.ifBlank { "brak" }} – ${machine.serialNumberTo.ifBlank { "bez ograniczenia" }}")
                    Text(machine.dataStatus, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.secondary)
                }
            }
        }
        if (machine.specs.isNotEmpty()) {
            item { Text("Parametry techniczne", style = MaterialTheme.typography.titleLarge) }
            items(machine.specs) { spec -> ListItem(headlineContent = { Text(spec) }, leadingContent = { Icon(Icons.Default.CheckCircleOutline, null) }) }
        }
        item { Text("Katalog zespołów i powiązanych części", style = MaterialTheme.typography.titleLarge) }
        if (explicitRelations.isEmpty()) {
            item { Text("Brak jawnych relacji części dla tego modelu. Pozycje w katalogu nie są automatycznie uznawane za kompatybilne.", style = MaterialTheme.typography.bodySmall) }
        } else {
            item {
                ExposedDropdownMenuBox(expanded = assemblyMenuExpanded, onExpandedChange = { assemblyMenuExpanded = it }) {
                    OutlinedTextField(
                        value = selectedAssembly,
                        onValueChange = {},
                        modifier = Modifier.fillMaxWidth().menuAnchor(),
                        readOnly = true,
                        label = { Text("Wybierz zespół techniczny") },
                        trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(assemblyMenuExpanded) }
                    )
                    ExposedDropdownMenu(expanded = assemblyMenuExpanded, onDismissRequest = { assemblyMenuExpanded = false }) {
                        availableAssemblies.forEach { value ->
                            DropdownMenuItem(text = { Text(value) }, onClick = { selectedAssembly = value; assemblyMenuExpanded = false })
                        }
                    }
                }
            }
            item {
                Text("Pozycji w wybranym widoku: ${visibleRelations.size}", style = MaterialTheme.typography.labelMedium)
            }
            items(visibleRelations) { relation ->
                val linkedPart = partCatalog.firstOrNull { "${it.brand.lowercase()}|${it.number}" == relation.partId }
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                        Text("${linkedPart?.number ?: relation.partId} • ${linkedPart?.name.orEmpty()}", style = MaterialTheme.typography.titleSmall)
                        Text("${relation.assembly} • ${normalizedCompatibilityStatus(relation.verificationStatus, relation.verificationSource)}", style = MaterialTheme.typography.bodySmall)
                        if (linkedPart != null) Text("Typ wpisu: ${linkedPart.recordType.ifBlank { "Nieokreślony" }} • ${linkedPart.category}", style = MaterialTheme.typography.bodySmall)
                        if (relation.variant.isNotBlank()) Text("Wariant: ${relation.variant}", style = MaterialTheme.typography.bodySmall)
                        if (relation.serialNumberFrom.isNotBlank() || relation.serialNumberTo.isNotBlank()) Text("Numer seryjny: ${relation.serialNumberFrom.ifBlank { "…" }} – ${relation.serialNumberTo.ifBlank { "…" }}", style = MaterialTheme.typography.bodySmall)
                        if (relation.diagramPosition.isNotBlank()) Text("Pozycja na schemacie: ${relation.diagramPosition}", style = MaterialTheme.typography.bodySmall)
                    if (relation.verificationSource.isNotBlank()) Text("Źródło: ${relation.verificationSource}", style = MaterialTheme.typography.bodySmall)
                        if (linkedPart != null) TextButton(onClick = { onSelectPart(linkedPart) }) { Text("Otwórz kartę części") }
                    }
                }
            }
            if (visibleRelations.isEmpty()) item { Text("Brak relacji dla wybranego zespołu.", style = MaterialTheme.typography.bodySmall) }
        }
        item { Text("Części i wyposażenie przypisane do modelu", style = MaterialTheme.typography.titleLarge) }
        if (relatedParts.isEmpty()) {
            item { Text("Brak przypisanych pozycji w lokalnym katalogu. Nie oznacza to braku części u producenta.", style = MaterialTheme.typography.bodyMedium) }
        } else {
            items(relatedParts) { part ->
                Card(Modifier.fillMaxWidth().clickable { onSelectPart(part) }) {
                    Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                        Text(part.name, style = MaterialTheme.typography.titleMedium)
                        Text("Numer katalogowy: ${part.number}", style = MaterialTheme.typography.labelLarge)
                        Text("Kategoria: ${part.category}", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
                        Text(part.compatibility, style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
        item { Text("Zasada doboru: przed zamówieniem porównaj numer seryjny, wariant, szerokość osprzętu i oznaczenie części z dokumentacją producenta.", style = MaterialTheme.typography.bodySmall) }
    }
}

private fun isConfirmedCompatibility(status: String): Boolean =
    status.trim().contains("potwierdz", ignoreCase = true)

private fun normalizedCompatibilityStatus(status: String, source: String): String =
    if (isConfirmedCompatibility(status) && source.isBlank()) "Do weryfikacji" else status.trim().ifBlank { "Do weryfikacji" }

private fun hasReversedNumericSerialRange(from: String, to: String): Boolean {
    val start = from.trim().toLongOrNull() ?: return false
    val end = to.trim().toLongOrNull() ?: return false
    return start > end
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun PartsPage(modifier: Modifier, partCatalog: List<Part>, compatibilityRows: List<CompatibilityEntity>, search: String, onSearch: (String) -> Unit, onSelect: (Part) -> Unit) {
    var category by remember { mutableStateOf("Wszystkie kategorie") }
    var brand by remember { mutableStateOf("Wszyscy producenci") }
    var productGroup by remember { mutableStateOf("Wszystkie grupy") }
    var categoryExpanded by remember { mutableStateOf(false) }
    var brandExpanded by remember { mutableStateOf(false) }
    var assembly by remember { mutableStateOf("Wszystkie zespoły") }
    var assemblyExpanded by remember { mutableStateOf(false) }
    var recordType by remember { mutableStateOf("Wszystkie typy wpisów") }
    var recordTypeExpanded by remember { mutableStateOf(false) }
    val assemblies = listOf("Wszystkie zespoły") + (partCatalog.map { it.assembly } + compatibilityRows.map { it.assembly }).filter { it.isNotBlank() }.distinct().sorted()
    val categories = listOf("Wszystkie kategorie") + partCatalog.map { it.category }.distinct().sorted()
    val brands = listOf("Wszyscy producenci") + partCatalog.map { it.brand }.distinct().sorted()
    val recordTypes = listOf("Wszystkie typy wpisów") + partCatalog.map { it.recordType.ifBlank { "Nieokreślony" } }.distinct().sorted()
    val filtered = partCatalog.filter {
        (search.isBlank() || "${it.brand} ${it.model} ${it.number} ${it.name} ${it.category} ${it.compatibility} ${it.assembly} ${it.variant} ${it.serialNumberFrom} ${it.serialNumberTo}".contains(search, true)) &&
        (category == "Wszystkie kategorie" || it.category == category) &&
        (brand == "Wszyscy producenci" || it.brand == brand) &&
        (recordType == "Wszystkie typy wpisów" || (it.recordType.ifBlank { "Nieokreślony" } == recordType)) &&
        (assembly == "Wszystkie zespoły" || it.assembly.equals(assembly, true) || compatibilityRows.any { relation -> relation.partId == "${it.brand.lowercase()}|${it.number}" && relation.assembly.equals(assembly, true) })
    }
    LazyColumn(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        item { Text("Katalog części", style = MaterialTheme.typography.headlineSmall) }
        item { Text("Wyszukuj po numerze, nazwie, modelu, producencie lub zespole. Zgodność potwierdź z dokumentacją konkretnego urządzenia.", style = MaterialTheme.typography.bodySmall) }
        item { OutlinedTextField(search, onSearch, Modifier.fillMaxWidth(), label = { Text("Nazwa lub numer katalogowy") }, leadingIcon = { Icon(Icons.Default.Search, null) }, singleLine = true) }
        item {
            ExposedDropdownMenuBox(expanded = brandExpanded, onExpandedChange = { brandExpanded = it }) {
                OutlinedTextField(brand, {}, Modifier.fillMaxWidth().menuAnchor(), readOnly = true, label = { Text("Producent") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(brandExpanded) })
                ExposedDropdownMenu(expanded = brandExpanded, onDismissRequest = { brandExpanded = false }) {
                    brands.forEach { value -> DropdownMenuItem(text = { Text(value) }, onClick = { brand = value; brandExpanded = false }) }
                }
            }
        }
        item {
            ExposedDropdownMenuBox(expanded = categoryExpanded, onExpandedChange = { categoryExpanded = it }) {
                OutlinedTextField(category, {}, Modifier.fillMaxWidth().menuAnchor(), readOnly = true, label = { Text("Kategoria") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(categoryExpanded) })
                ExposedDropdownMenu(expanded = categoryExpanded, onDismissRequest = { categoryExpanded = false }) {
                    categories.forEach { value -> DropdownMenuItem(text = { Text(value) }, onClick = { category = value; categoryExpanded = false }) }
                }
            }
        }
        item {
            ExposedDropdownMenuBox(expanded = assemblyExpanded, onExpandedChange = { assemblyExpanded = it }) {
                OutlinedTextField(assembly, {}, Modifier.fillMaxWidth().menuAnchor(), readOnly = true, label = { Text("Zespół techniczny – relacje 0.9") }, trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(assemblyExpanded) })
                ExposedDropdownMenu(expanded = assemblyExpanded, onDismissRequest = { assemblyExpanded = false }) {
                    assemblies.forEach { value -> DropdownMenuItem(text = { Text(value) }, onClick = { assembly = value; assemblyExpanded = false }) }
                }
            }
        }
        item { Text("Wyniki: ${filtered.size}", style = MaterialTheme.typography.labelMedium) }
        items(filtered) { p ->
            Card(Modifier.fillMaxWidth().clickable { onSelect(p) }) {
                ListItem(
                    headlineContent = { Text(p.name) },
                    supportingContent = {
                        val relation = compatibilityRows.firstOrNull { it.partId == "${p.brand.lowercase()}|${p.number}" }
                        Text(buildString {
                            append("${p.brand} • ${p.model}\nNr: ${p.number} • ${p.category}")
                            append("\nZespół: ${p.assembly}")
                            append("\nTyp rekordu: ${p.recordType.ifBlank { "Nieokreślony" }}")
                            if (relation != null) append(" • Relacja: ${relation.verificationStatus}")
                            else append(" • Brak jawnej relacji kompatybilności")
                        })
                    },
                    leadingContent = { Icon(Icons.Default.Build, null) },
                    trailingContent = { Icon(Icons.Default.ChevronRight, null) }
                )
            }
        }
        if (filtered.isEmpty()) item { Text("Nie znaleziono części.") }
    }
}

@Composable
private fun PartDetailPage(modifier: Modifier, part: Part, compatibilityRows: List<CompatibilityEntity>, machineCatalog: List<Machine>, onBack: () -> Unit) {
    val clipboard = LocalClipboardManager.current
    LazyColumn(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        item {
            TextButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, null); Spacer(Modifier.width(6.dp)); Text("Wróć do katalogu") }
            Text(part.name, style = MaterialTheme.typography.headlineSmall)
            Text("${part.brand} • ${part.model}", style = MaterialTheme.typography.titleMedium)
            if (part.variant.isNotBlank()) Text("Wariant: ${part.variant}")
            if (part.serialNumberFrom.isNotBlank() || part.serialNumberTo.isNotBlank()) Text("Zakres seryjny: ${part.serialNumberFrom.ifBlank { "brak" }} – ${part.serialNumberTo.ifBlank { "bez ograniczenia" }}")
            if (part.verificationSource.isNotBlank()) Text("Źródło weryfikacji: ${part.verificationSource}")
        }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Numer katalogowy", style = MaterialTheme.typography.labelLarge)
                    Text(part.number, style = MaterialTheme.typography.headlineMedium)
                    Button(onClick = { clipboard.setText(AnnotatedString(part.number)) }) {
                        Icon(Icons.Default.ContentCopy, null); Spacer(Modifier.width(8.dp)); Text("Kopiuj numer")
                    }
                }
            }
        }
        item { DetailRow("Kategoria", part.category) }
        item { DetailRow("Zespół", part.assembly) }
        item { DetailRow("Status wpisu", part.status) }
        item { DetailRow("Źródło / poziom weryfikacji", part.recordType) }
        item {
            Card(Modifier.fillMaxWidth(), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.secondaryContainer)) {
                Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text("Kompatybilność i uwagi", style = MaterialTheme.typography.titleMedium)
                    Text(part.compatibility)
                }
            }
        }
        item { Text("Maszyny powiązane relacją kompatybilności", style = MaterialTheme.typography.titleMedium) }
        val partId = "${part.brand.lowercase()}|${part.number}"
        val partRelations = compatibilityRows.filter { it.partId == partId }
        if (partRelations.isEmpty()) item { Text("Brak jawnych relacji z maszynami. Nie oznacza to, że producent nie oferuje tej części do innych modeli.", style = MaterialTheme.typography.bodySmall) }
        else items(partRelations) { relation ->
            val linkedMachine = machineCatalog.firstOrNull { "${it.brand.lowercase()}|${it.model.lowercase()}" == relation.machineId }
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    Text("${linkedMachine?.brand.orEmpty()} ${linkedMachine?.model ?: relation.machineId}", style = MaterialTheme.typography.titleSmall)
                    Text("${relation.assembly} • ${relation.verificationStatus}", style = MaterialTheme.typography.bodySmall)
                    if (relation.variant.isNotBlank()) Text("Wariant: ${relation.variant}", style = MaterialTheme.typography.bodySmall)
                    if (relation.serialNumberFrom.isNotBlank() || relation.serialNumberTo.isNotBlank()) Text("Zakres seryjny: ${relation.serialNumberFrom.ifBlank { "…" }} – ${relation.serialNumberTo.ifBlank { "…" }}", style = MaterialTheme.typography.bodySmall)
                    if (relation.verificationSource.isNotBlank()) Text("Źródło: ${relation.verificationSource}", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
        item { Text("Przed zamówieniem porównaj numer części, wariant urządzenia, numer seryjny oraz rysunek zespołu. Ten wpis nie potwierdza dostępności ani ceny.", style = MaterialTheme.typography.bodySmall) }
    }
}

@Composable
private fun DetailRow(label: String, value: String) {
    Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
        Text(label, style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.secondary)
        Text(value, style = MaterialTheme.typography.bodyLarge)
        HorizontalDivider()
    }
}


@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun ManagementPage(modifier: Modifier, machineCatalog: List<Machine>, partCatalog: List<Part>, dao: CatalogDao) {
    val compatibilityRows by dao.observeCompatibility().collectAsState(initial = emptyList())
    val scope = rememberCoroutineScope()
    var section by remember { mutableStateOf("Maszyny") }
    var machineEditor by remember { mutableStateOf<Machine?>(null) }
    var machineOriginal by remember { mutableStateOf<Machine?>(null) }
    var partEditor by remember { mutableStateOf<Part?>(null) }
    var partOriginal by remember { mutableStateOf<Part?>(null) }
    var deletePart by remember { mutableStateOf<Part?>(null) }
    var deleteMachine by remember { mutableStateOf<Machine?>(null) }
    LazyColumn(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item { Text("Zarządzanie katalogiem", style = MaterialTheme.typography.headlineSmall) }
        item { Text("Zmiany są zapisywane lokalnie w bazie urządzenia. Wpisy własne nie są automatycznie potwierdzeniem danych OEM.", style = MaterialTheme.typography.bodySmall) }
        item {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                FilterChip(selected = section == "Maszyny", onClick = { section = "Maszyny" }, label = { Text("Maszyny") })
                FilterChip(selected = section == "Części", onClick = { section = "Części" }, label = { Text("Części") })
                FilterChip(selected = section == "Kompatybilność", onClick = { section = "Kompatybilność" }, label = { Text("Kompatybilność") })
            }
        }
        if (section == "Maszyny") {
            item { Button(onClick = { machineOriginal = null; machineEditor = Machine("Inny producent", "", "Walk-Behind", "Wpis użytkownika", dataStatus = "Dane wprowadzone ręcznie – wymagają weryfikacji") }, modifier = Modifier.fillMaxWidth()) { Icon(Icons.Default.Add, null); Spacer(Modifier.width(8.dp)); Text("Dodaj maszynę") } }
            items(machineCatalog, key = { "${it.brand}|${it.model}" }) { machine ->
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(10.dp)) {
                        Text("${machine.brand} ${machine.model}", style = MaterialTheme.typography.titleMedium)
                        Text("${machine.productGroup} • ${machine.type}", style = MaterialTheme.typography.bodySmall)
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            TextButton(onClick = { machineOriginal = machine; machineEditor = machine }) { Text("Edytuj") }
                            TextButton(onClick = { deleteMachine = machine }) { Text("Usuń") }
                        }
                    }
                }
            }
        } else if (section == "Części") {
            item { Button(onClick = { partOriginal = null; partEditor = Part("Inny producent", "", "", "", "Wpis użytkownika", recordType = "Dane wprowadzone ręcznie") }, modifier = Modifier.fillMaxWidth()) { Icon(Icons.Default.Add, null); Spacer(Modifier.width(8.dp)); Text("Dodaj część") } }
            items(partCatalog, key = { "${it.brand}|${it.number}" }) { part ->
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(10.dp)) {
                        Text(part.name.ifBlank { "Nowa pozycja" }, style = MaterialTheme.typography.titleMedium)
                        Text("${part.brand} ${part.model} • ${part.number}", style = MaterialTheme.typography.bodySmall)
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            TextButton(onClick = { partOriginal = part; partEditor = part }) { Text("Edytuj") }
                            TextButton(onClick = { deletePart = part }) { Text("Usuń") }
                        }
                    }
                }
            }
        } else {
            item { CompatibilityManager(machineCatalog, partCatalog, compatibilityRows, dao) }
        }
    }
    machineEditor?.let { current ->
        MachineEditorDialog(current, onDismiss = { machineEditor = null }) { updated ->
            scope.launch {
                val old = machineOriginal
                if (old != null && (old.brand != updated.brand || old.model != updated.model)) {
                    val oldMachineId = "${old.brand.lowercase()}|${old.model.lowercase()}"
                    dao.deleteCompatibilityForMachine(oldMachineId)
                    dao.imagesForMachine(oldMachineId).forEach { File(it.filePath).delete() }
                    dao.deleteMachineImagesForMachine(oldMachineId)
                    dao.deleteMachine(oldMachineId)
                }
                dao.saveMachine(updated.toEntity())
                machineEditor = null
                machineOriginal = null
            }
        }
    }
    partEditor?.let { current ->
        PartEditorDialog(current, onDismiss = { partEditor = null }) { updated ->
            scope.launch {
                val old = partOriginal
                if (old != null && (old.brand != updated.brand || old.number != updated.number)) {
                    dao.deleteCompatibilityForPart("${old.brand.lowercase()}|${old.number}")
                    dao.deletePart("${old.brand.lowercase()}|${old.number}")
                }
                dao.savePart(updated.toEntity())
                partEditor = null
                partOriginal = null
            }
        }
    }
    deletePart?.let { target ->
        AlertDialog(onDismissRequest = { deletePart = null }, title = { Text("Usunąć część?") }, text = { Text("${target.name} (${target.number}) zostanie usunięta z lokalnego katalogu.") }, confirmButton = { TextButton(onClick = { scope.launch { dao.deleteCompatibilityForPart("${target.brand.lowercase()}|${target.number}"); dao.deletePart("${target.brand.lowercase()}|${target.number}"); deletePart = null } }) { Text("Usuń") } }, dismissButton = { TextButton(onClick = { deletePart = null }) { Text("Anuluj") } })
    }
    deleteMachine?.let { target ->
        AlertDialog(onDismissRequest = { deleteMachine = null }, title = { Text("Usunąć maszynę?") }, text = { Text("${target.brand} ${target.model} zostanie usunięta z lokalnego katalogu. Powiązania kompatybilności zostaną również usunięte.") }, confirmButton = { TextButton(onClick = { scope.launch { val machineId = "${target.brand.lowercase()}|${target.model.lowercase()}"; dao.deleteCompatibilityForMachine(machineId); dao.imagesForMachine(machineId).forEach { File(it.filePath).delete() }; dao.deleteMachineImagesForMachine(machineId); dao.deleteMachine(machineId); deleteMachine = null } }) { Text("Usuń") } }, dismissButton = { TextButton(onClick = { deleteMachine = null }) { Text("Anuluj") } })
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun CompatibilityManager(
    machines: List<Machine>,
    parts: List<Part>,
    relations: List<CompatibilityEntity>,
    dao: CatalogDao
) {
    val scope = rememberCoroutineScope()
    var machineLabel by remember { mutableStateOf("") }
    var partNumber by remember { mutableStateOf("") }
    var partBrand by remember { mutableStateOf("") }
    var variant by remember { mutableStateOf("") }
    var serialFrom by remember { mutableStateOf("") }
    var serialTo by remember { mutableStateOf("") }
    var assembly by remember { mutableStateOf("Zespół nieprzypisany") }
    var status by remember { mutableStateOf("Do weryfikacji") }
    var source by remember { mutableStateOf("") }
    var note by remember { mutableStateOf("") }
    var diagramPosition by remember { mutableStateOf("") }
    var editingId by remember { mutableStateOf<String?>(null) }
    var relationSearch by remember { mutableStateOf("") }
    var message by remember { mutableStateOf("Powiązanie jest osobnym rekordem. Samo dodanie nie oznacza potwierdzonej kompatybilności.") }
    val assemblyOptions = listOf("Zespół szczotek", "Zespół ssawy", "Układ napędowy", "Układ akumulatorowy", "Zbiorniki", "Układ dozowania", "Układ elektryczny", "Filtracja", "Obudowa / konstrukcja", "Zespół nieprzypisany")
    val filteredRelations = relations.filter { relation ->
        val machine = machines.firstOrNull { "${it.brand.lowercase()}|${it.model.lowercase()}" == relation.machineId }
        val part = parts.firstOrNull { "${it.brand.lowercase()}|${it.number}" == relation.partId }
        val haystack = listOf(machine?.brand.orEmpty(), machine?.model.orEmpty(), part?.brand.orEmpty(), part?.number.orEmpty(), part?.name.orEmpty(), relation.assembly, relation.variant, relation.verificationStatus, relation.verificationSource, relation.diagramPosition).joinToString(" ")
        relationSearch.isBlank() || haystack.contains(relationSearch, ignoreCase = true)
    }

    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Macierz kompatybilności", style = MaterialTheme.typography.titleLarge)
        Text("Relacje wiele-do-wielu: każda ma własny wariant, zakres seryjny, zespół i status. Status ‘Potwierdzona’ wymaga wpisanego źródła. Numery seryjne porównywane są liczbowo tylko wtedy, gdy oba pola zawierają same cyfry.", style = MaterialTheme.typography.bodySmall)
        OutlinedTextField(machineLabel, { machineLabel = it }, label = { Text("Maszyna – producent i model") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        if (machineLabel.isNotBlank()) {
            machines.filter { "${it.brand} ${it.model}".contains(machineLabel, true) }.take(5).forEach { candidate ->
                TextButton(onClick = { machineLabel = "${candidate.brand} ${candidate.model}" }) { Text("${candidate.brand} ${candidate.model}") }
            }
        }
        OutlinedTextField(partNumber, { partNumber = it }, label = { Text("Numer katalogowy części") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        if (partNumber.isNotBlank()) {
            parts.filter { it.number.contains(partNumber, true) || it.name.contains(partNumber, true) }.take(5).forEach { candidate ->
                TextButton(onClick = { partNumber = candidate.number; partBrand = candidate.brand }) { Text("${candidate.number} • ${candidate.brand} • ${candidate.name}") }
            }
        }
        OutlinedTextField(partBrand, { partBrand = it }, label = { Text("Producent części (opcjonalnie)") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        OutlinedTextField(variant, { variant = it }, label = { Text("Wariant maszyny (opcjonalnie)") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(serialFrom, { serialFrom = it }, label = { Text("Numer seryjny od") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        OutlinedTextField(serialTo, { serialTo = it }, label = { Text("Numer seryjny do") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        OutlinedTextField(assembly, { assembly = it }, label = { Text("Zespół techniczny") }, modifier = Modifier.fillMaxWidth())
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            assemblyOptions.take(8).chunked(2).forEach { row ->
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    row.forEach { option -> FilterChip(selected = assembly == option, onClick = { assembly = option }, label = { Text(option) }) }
                }
            }
        }
        OutlinedTextField(status, { status = it }, label = { Text("Status weryfikacji") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(source, { source = it }, label = { Text("Źródło potwierdzenia (np. DTR / katalog OEM)") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(diagramPosition, { diagramPosition = it }, label = { Text("Pozycja na schemacie (np. 12 / 12A)") }, supportingText = { Text("Numer pozycji z rysunku producenta; nie zastępuje numeru OEM.") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        OutlinedTextField(note, { note = it }, label = { Text("Uwagi") }, modifier = Modifier.fillMaxWidth())
        Button(onClick = {
            val machine = machines.firstOrNull { "${it.brand} ${it.model}".equals(machineLabel.trim(), ignoreCase = true) }
            val part = parts.firstOrNull { it.number.equals(partNumber.trim(), ignoreCase = true) && (partBrand.isBlank() || it.brand.equals(partBrand.trim(), ignoreCase = true)) }
            when {
                machine == null -> message = "Nie znaleziono maszyny. Wybierz podpowiedź lub wpisz dokładny model z katalogu."
                part == null -> message = "Nie znaleziono części o podanym numerze. Wybierz pozycję z podpowiedzi."
                serialFrom.isNotBlank() && serialTo.isNotBlank() && hasReversedNumericSerialRange(serialFrom, serialTo) -> message = "Zakres seryjny jest odwrócony: wartość początkowa jest większa od końcowej."
                else -> {
                    val machineId = "${machine.brand.lowercase()}|${machine.model.lowercase()}"
                    val partId = "${part.brand.lowercase()}|${part.number}"
                    val identity = listOf(machineId, partId, variant.trim(), serialFrom.trim(), serialTo.trim()).joinToString("|")
                    scope.launch {
                        try {
                            val oldId = editingId
                            if (oldId != null && oldId != identity) dao.deleteCompatibility(oldId)
                            val safeStatus = normalizedCompatibilityStatus(status, source)
                            dao.saveCompatibility(CompatibilityEntity(identity, machineId, partId, variant.trim(), serialFrom.trim(), serialTo.trim(), assembly.trim().ifBlank { "Zespół nieprzypisany" }, safeStatus, source.trim(), note.trim(), diagramPosition.trim()))
                            val statusNotice = if (isConfirmedCompatibility(status) && source.isBlank()) " Brak źródła, dlatego status ustawiono na ‘Do weryfikacji’." else ""
                            message = (if (oldId == null) "Dodano relację: ${machine.brand} ${machine.model} ↔ ${part.number}." else "Zaktualizowano relację: ${machine.brand} ${machine.model} ↔ ${part.number}.") + statusNotice
                            editingId = null
                        } catch (e: Exception) { message = "Nie udało się zapisać powiązania: ${e.message ?: "błąd danych"}" }
                    }
                }
            }
        }, modifier = Modifier.fillMaxWidth()) { Icon(Icons.Default.Link, null); Spacer(Modifier.width(8.dp)); Text(if (editingId == null) "Dodaj powiązanie" else "Zapisz zmiany relacji") }
        if (editingId != null) TextButton(onClick = { editingId = null; machineLabel = ""; partNumber = ""; partBrand = ""; variant = ""; serialFrom = ""; serialTo = ""; assembly = "Zespół nieprzypisany"; status = "Do weryfikacji"; source = ""; note = ""; diagramPosition = "" }) { Text("Anuluj edycję") }
        Text(message, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.secondary)
        HorizontalDivider()
        Text("Zapisane powiązania (${relations.size})", style = MaterialTheme.typography.titleMedium)
        OutlinedTextField(relationSearch, { relationSearch = it }, modifier = Modifier.fillMaxWidth(), label = { Text("Filtruj po maszynie, części, zespole lub źródle") }, leadingIcon = { Icon(Icons.Default.Search, null) }, singleLine = true)
        if (filteredRelations.isEmpty()) Text("Brak relacji pasujących do filtra.", style = MaterialTheme.typography.bodySmall)
        filteredRelations.forEach { relation ->
            val machine = machines.firstOrNull { "${it.brand.lowercase()}|${it.model.lowercase()}" == relation.machineId }
            val part = parts.firstOrNull { "${it.brand.lowercase()}|${it.number}" == relation.partId }
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    Text("${machine?.brand ?: "Nieznany producent"} ${machine?.model ?: relation.machineId}", style = MaterialTheme.typography.titleSmall)
                    Text("Część: ${part?.number ?: relation.partId} • ${part?.name.orEmpty()}", style = MaterialTheme.typography.bodyMedium)
                    Text("${relation.assembly} • ${relation.verificationStatus}", style = MaterialTheme.typography.bodySmall)
                    if (relation.variant.isNotBlank()) Text("Wariant: ${relation.variant}", style = MaterialTheme.typography.bodySmall)
                    if (relation.serialNumberFrom.isNotBlank() || relation.serialNumberTo.isNotBlank()) Text("Zakres seryjny: ${relation.serialNumberFrom.ifBlank { "…" }} – ${relation.serialNumberTo.ifBlank { "…" }}", style = MaterialTheme.typography.bodySmall)
                    if (relation.verificationSource.isNotBlank()) Text("Źródło: ${relation.verificationSource}", style = MaterialTheme.typography.bodySmall)
                    if (relation.note.isNotBlank()) Text(relation.note, style = MaterialTheme.typography.bodySmall)
                    Row {
                        TextButton(onClick = {
                            editingId = relation.compatibilityId
                            machineLabel = "${machine?.brand.orEmpty()} ${machine?.model.orEmpty()}".trim()
                            partNumber = part?.number.orEmpty()
                            partBrand = part?.brand.orEmpty()
                            variant = relation.variant
                            serialFrom = relation.serialNumberFrom
                            serialTo = relation.serialNumberTo
                            assembly = relation.assembly
                            status = relation.verificationStatus
                            source = relation.verificationSource
                            note = relation.note
                            diagramPosition = relation.diagramPosition
                        }) { Text("Edytuj") }
                        TextButton(onClick = { scope.launch { dao.deleteCompatibility(relation.compatibilityId) } }) { Text("Usuń") }
                    }
                }
            }
        }
    }
}

@Composable
private fun CatalogDataPage(modifier: Modifier, dao: CatalogDao) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var exportKind by remember { mutableStateOf("json") }
    var importKind by remember { mutableStateOf("json") }
    var status by remember { mutableStateOf("Wybierz operację. Import dopisuje nowe rekordy i nie nadpisuje istniejących.") }
    var busy by remember { mutableStateOf(false) }

    fun saveToUri(uri: Uri?, kind: String) {
        if (uri != null) scope.launch {
            busy = true
            try {
                val machines = dao.allMachines()
                val parts = dao.allParts()
                val compatibility = dao.allCompatibility()
                val serviceRecords = dao.allServiceRecords()
                val serviceStates = dao.allMachineServiceStates()
                val machineFaults = dao.allMachineFaults()
                val content = when (kind) {
                    "machines" -> CatalogTransfer.machinesCsv(machines)
                    "parts" -> CatalogTransfer.partsCsv(parts)
                    else -> CatalogTransfer.backupJson(machines, parts, compatibility, serviceRecords, serviceStates, machineFaults)
                }
                context.contentResolver.openOutputStream(uri)?.bufferedWriter(Charsets.UTF_8)?.use { it.write(content) }
                    ?: error("Nie można utworzyć pliku docelowego.")
                status = when (kind) {
                    "machines" -> "Eksport maszyn zakończony: ${machines.size} rekordów."
                    "parts" -> "Eksport części zakończony: ${parts.size} rekordów."
                    else -> "Kopia JSON zapisana: ${machines.size} maszyn, ${parts.size} części, ${compatibility.size} powiązań i ${serviceRecords.size} wpisów serwisowych."
                }
            } catch (e: Exception) { status = "Błąd eksportu: ${e.message ?: "nieznany błąd"}" }
            finally { busy = false }
        }
    }
    val saveJsonLauncher = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri -> saveToUri(uri, "json") }
    val saveCsvLauncher = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/csv")) { uri -> saveToUri(uri, exportKind) }
    val saveDiagramBackupLauncher = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/zip")) { uri ->
        if (uri != null) scope.launch {
            busy = true
            try { status = DiagramBackup.export(context, uri, dao) }
            catch (e: Exception) { status = "Błąd kopii schematów: ${e.message ?: "nieznany błąd"}" }
            finally { busy = false }
        }
    }
    val openDiagramBackupLauncher = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) scope.launch {
            busy = true
            try { status = DiagramBackup.importBackup(context, uri, dao) }
            catch (e: Exception) { status = "Nie udało się odtworzyć schematów: ${e.message ?: "nieznany błąd"}" }
            finally { busy = false }
        }
    }

    val openLauncher = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) scope.launch {
            busy = true
            try {
                val content = context.contentResolver.openInputStream(uri)?.bufferedReader(Charsets.UTF_8)?.use { it.readText() }
                    ?: error("Nie można odczytać wskazanego pliku.")
                val beforeMachines = dao.machineCount()
                val beforeParts = dao.partCount()
                when (importKind) {
                    "machines" -> dao.importMachinesWithoutOverwrite(CatalogTransfer.parseMachinesCsv(content))
                    "parts" -> dao.importPartsWithoutOverwrite(CatalogTransfer.parsePartsCsv(content))
                    else -> {
                        val backup = CatalogTransfer.parseBackup(content)
                        dao.importMachinesWithoutOverwrite(backup.machines)
                        dao.importPartsWithoutOverwrite(backup.parts)
                        val validRelations = backup.compatibility.filter { relation ->
                            dao.findMachine(relation.machineId) != null && dao.findPartById(relation.partId) != null
                        }
                        dao.insertCompatibilityWithoutOverwrite(validRelations)
                        val validServiceRecords = backup.serviceRecords.filter { dao.findMachine(it.machineId) != null }
                        dao.importServiceRecordsWithoutOverwrite(validServiceRecords)
                        dao.importMachineServiceStatesWithoutOverwrite(backup.serviceStates.filter { dao.findMachine(it.machineId) != null })
                        dao.importMachineFaultsWithoutOverwrite(backup.machineFaults.filter { dao.findMachine(it.machineId) != null })
                    }
                }
                val addedMachines = dao.machineCount() - beforeMachines
                val addedParts = dao.partCount() - beforeParts
                status = "Import zakończony. Dodano: $addedMachines maszyn i $addedParts części. Istniejące rekordy pozostały bez zmian."
            } catch (e: Exception) { status = "Nie udało się zaimportować pliku: ${e.message ?: "nieznany błąd"}" }
            finally { busy = false }
        }
    }

    LazyColumn(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        item { Text("Import, eksport i kopie zapasowe", style = MaterialTheme.typography.headlineSmall) }
        item { Text("Dane są przechowywane lokalnie na urządzeniu. Kopię JSON można przenieść na inne urządzenie z AML CleanTech.", style = MaterialTheme.typography.bodyMedium) }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Pełna kopia zapasowa", style = MaterialTheme.typography.titleMedium)
                    Text("Jeden plik JSON zawierający maszyny, części, powiązania kompatybilności, historię serwisową, harmonogramy i rejestr awarii. Schematy PDF/obrazy mają osobną kopię ZIP.", style = MaterialTheme.typography.bodySmall)
                    Button(enabled = !busy, onClick = { exportKind = "json"; saveJsonLauncher.launch("AML-CleanTech-backup.json") }, modifier = Modifier.fillMaxWidth()) {
                        Icon(Icons.Default.Backup, null); Spacer(Modifier.width(8.dp)); Text("Zapisz kopię JSON")
                    }
                    OutlinedButton(enabled = !busy, onClick = { importKind = "json"; openLauncher.launch(arrayOf("application/json", "text/*")) }, modifier = Modifier.fillMaxWidth()) {
                        Icon(Icons.Default.Restore, null); Spacer(Modifier.width(8.dp)); Text("Importuj kopię JSON (scal)" )
                    }
                }
            }
        }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Kopia schematów technicznych", style = MaterialTheme.typography.titleMedium)
                    Text("Archiwum ZIP zawiera pliki PDF i obrazy schematów, ich opisy oraz oznaczenia powiązane z częściami. Import scala dane i pomija istniejące identyfikatory.", style = MaterialTheme.typography.bodySmall)
                    Button(enabled = !busy, onClick = { saveDiagramBackupLauncher.launch("AML-CleanTech-schematy.zip") }, modifier = Modifier.fillMaxWidth()) {
                        Icon(Icons.Default.Backup, null); Spacer(Modifier.width(8.dp)); Text("Zapisz kopię schematów ZIP")
                    }
                    OutlinedButton(enabled = !busy, onClick = { openDiagramBackupLauncher.launch(arrayOf("application/zip", "application/octet-stream", "*/*")) }, modifier = Modifier.fillMaxWidth()) {
                        Icon(Icons.Default.Restore, null); Spacer(Modifier.width(8.dp)); Text("Odtwórz schematy z ZIP")
                    }
                }
            }
        }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Eksport CSV", style = MaterialTheme.typography.titleMedium)
                    Text("Pliki CSV można otworzyć w arkuszu kalkulacyjnym. Maszyny i części są eksportowane osobno.", style = MaterialTheme.typography.bodySmall)
                    OutlinedButton(enabled = !busy, onClick = { exportKind = "machines"; saveCsvLauncher.launch("AML-CleanTech-maszyny.csv") }, modifier = Modifier.fillMaxWidth()) { Text("Eksportuj maszyny CSV") }
                    OutlinedButton(enabled = !busy, onClick = { exportKind = "parts"; saveCsvLauncher.launch("AML-CleanTech-czesci.csv") }, modifier = Modifier.fillMaxWidth()) { Text("Eksportuj części CSV") }
                }
            }
        }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Import CSV", style = MaterialTheme.typography.titleMedium)
                    Text("CSV musi zawierać nagłówki brand, model (maszyny) albo brand, number (części). Pozostałe kolumny są opcjonalne.", style = MaterialTheme.typography.bodySmall)
                    OutlinedButton(enabled = !busy, onClick = { importKind = "machines"; openLauncher.launch(arrayOf("text/*", "application/csv", "application/vnd.ms-excel")) }, modifier = Modifier.fillMaxWidth()) { Text("Importuj maszyny CSV") }
                    OutlinedButton(enabled = !busy, onClick = { importKind = "parts"; openLauncher.launch(arrayOf("text/*", "application/csv", "application/vnd.ms-excel")) }, modifier = Modifier.fillMaxWidth()) { Text("Importuj części CSV") }
                }
            }
        }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(14.dp)) {
                    Text(if (busy) "Przetwarzanie…" else "Status operacji", style = MaterialTheme.typography.titleSmall)
                    Text(status, style = MaterialTheme.typography.bodyMedium)
                }
            }
        }
        item { Text("Bezpieczeństwo danych: import scala katalogi. Rekordy o tym samym identyfikatorze są pomijane, a istniejące wpisy nie są nadpisywane. Przed większą aktualizacją wykonaj kopię JSON.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.secondary) }
    }
}

private fun createMachinePhotoUri(context: Context): Uri {
    val directory = File(context.cacheDir, "machine-identification").apply { mkdirs() }
    val photo = File.createTempFile("aml-machine-", ".jpg", directory)
    return FileProvider.getUriForFile(context, "${context.packageName}.fileprovider", photo)
}

private fun normalizeIdentificationText(value: String): String =
    value.uppercase().replace(Regex("[^\\p{L}\\p{N}]+"), " ").trim().replace(Regex("\\s+"), " ")

/** True only when the complete normalized token sequence occurs in OCR text. */
private fun containsOcrPhrase(ocrText: String, phrase: String): Boolean {
    val haystack = " ${normalizeIdentificationText(ocrText)} "
    val needle = normalizeIdentificationText(phrase)
    if (needle.length < 3) return false
    return haystack.contains(" $needle ")
}

/**
 * Conservative catalog candidates. A model alias must match as a complete phrase;
 * a short fragment inside a serial number or another model is not sufficient.
 * These candidates are never proof of machine identity.
 */
private fun ocrEditDistance(a: String, b: String, limit: Int = 1): Int {
    if (kotlin.math.abs(a.length - b.length) > limit) return limit + 1
    var previous = IntArray(b.length + 1) { it }
    for (i in a.indices) {
        val current = IntArray(b.length + 1)
        current[0] = i + 1
        var rowMin = current[0]
        for (j in b.indices) {
            current[j + 1] = minOf(current[j] + 1, previous[j + 1] + 1, previous[j] + if (a[i] == b[j]) 0 else 1)
            rowMin = minOf(rowMin, current[j + 1])
        }
        if (rowMin > limit) return limit + 1
        previous = current
    }
    return previous[b.length]
}

/** OCR-tolerant candidate ranking; fuzzy matching is limited to one character in long tokens. */
private fun compactOcrModelCode(value: String): String =
    normalizeIdentificationText(value).replace(Regex("[^A-Z0-9]"), "")
private fun containsOcrModelAlias(text: String, alias: String): Boolean {
    val expected=compactOcrModelCode(alias)
    if(expected.length<5) return false
    if(compactOcrModelCode(text).contains(expected)) return true
    val tokens=normalizeIdentificationText(text).split(Regex("\\s+")).filter{it.isNotBlank()}
    for(i in tokens.indices) {
        var joined=""
        for(j in i until minOf(tokens.size,i+5)) {
            joined+=compactOcrModelCode(tokens[j])
            if(joined==expected) return true
            if(joined.length>expected.length+1) break
        }
    }
    if(expected.length>=7) for(i in tokens.indices) {
        var joined=""
        for(j in i until minOf(tokens.size,i+4)) {
            joined+=compactOcrModelCode(tokens[j])
            if(kotlin.math.abs(joined.length-expected.length)<=1 && ocrEditDistance(expected,joined,1)<=1) return true
            if(joined.length>expected.length+1) break
        }
    }
    return false
}
private fun findOcrMachineMatches(text: String, catalog: List<Machine>): List<Machine> {
    if(normalizeIdentificationText(text).isBlank()) return emptyList()
    return catalog.mapNotNull { m ->
        val stored=m.note.substringAfter("ALIAS:","").split(";").map{it.trim()}.filter{it.isNotBlank()}
        val aliases=(listOf(m.model)+stored).flatMap{it.split(Regex("[/,|()]"))}
            .filter{compactOcrModelCode(it).length>=5}.distinct()
        val hit=aliases.filter{containsOcrModelAlias(text,it)}.maxByOrNull{compactOcrModelCode(it).length}
            ?: return@mapNotNull null
        Triple(m,(if(containsOcrPhrase(text,m.brand))100 else 60)+(if(containsOcrModelAlias(text,m.model))35 else 0)+compactOcrModelCode(hit).length,hit)
    }.sortedWith(compareByDescending<Triple<Machine,Int,String>>{it.second}
        .thenByDescending{compactOcrModelCode(it.third).length})
        .map{it.first}.distinctBy{it.brand+"|"+it.model}
}

private data class OcrPlateFields(
    val manufacturer: String = "",
    val model: String = "",
    val serialNumber: String = "",
    val electricalRating: String = ""
)

/** Conservative OCR field suggestions; these are never treated as verified identity. */
private fun extractOcrPlateFields(text: String, catalog: List<Machine>): OcrPlateFields {
    if (text.isBlank()) return OcrPlateFields()
    val manufacturer = catalog.map { it.brand }.distinct().firstOrNull { brand ->
        containsOcrPhrase(text, brand)
    }.orEmpty()
    val model = findOcrMachineMatches(text, catalog).firstOrNull()?.model.orEmpty()
    val lines = text.lines().map { it.trim() }.filter { it.isNotBlank() }
    val serialLine = lines.firstOrNull { line ->
        val upper = line.uppercase()
        listOf("SERIAL", "SER. NO", "SER NO", "S/N", "SN:", "NUMER SERYJNY", "NR SERYJNY").any { upper.contains(it) }
    }
    val serial = serialLine?.let { line ->
        val remainder = line.replace(
            Regex("(?i)(SERIAL\\s*(?:NO\\.?|NUMBER)?|SER\\.?\\s*NO\\.?|S/N|SN:|NUMER\\s*SERYJNY|NR\\s*SERYJNY)\\s*[:#-]?"),
            " "
        )
        Regex("(?i)\\b[A-Z0-9][A-Z0-9./-]{3,}\\b").findAll(remainder)
            .map { it.value.trim('.', '/', '-') }
            .firstOrNull { it.any(Char::isDigit) && it.length >= 4 }
    }.orEmpty()
    val voltage = Regex("(?i)\\b\\d{2,3}\\s*V(?:\\s*(?:AC|DC))?\\b").find(text)?.value?.replace(Regex("\\s+"), " ").orEmpty()
    val frequency = Regex("(?i)\\b\\d{2,3}\\s*Hz\\b").find(text)?.value.orEmpty()
    val power = Regex("(?i)\\b\\d+(?:[.,]\\d+)?\\s*(?:kW|W)\\b").find(text)?.value.orEmpty()
    val electrical = listOf(voltage, frequency, power).filter { it.isNotBlank() }.distinct().joinToString(" • ")
    return OcrPlateFields(manufacturer, model, serial, electrical)
}

private fun inferProductGroupsFromLabels(labels: List<String>): List<String> {
    val words = normalizeIdentificationText(labels.joinToString(" "))
    val groups = linkedSetOf<String>()
    fun has(vararg terms: String) = terms.any { normalizeIdentificationText(it) in words }

    // ML Kit Image Labeling is an on-device general-purpose model. These rules
    // translate its broad labels into machine families; they do not claim an
    // exact model identification.
    if (has("scrubber", "scrubber dryer", "floor scrubber", "ride on scrubber",
            "walk behind scrubber", "floor cleaner", "floor cleaning machine",
            "floor washing machine", "automatic scrubber", "szorowarka", "maszyna czyszczaca")) {
        groups += "Szorowarki"
    }
    if (has("sweeper", "sweeping machine", "ride on sweeper", "industrial sweeper",
            "street sweeper", "floor sweeper", "zamiatarka")) {
        groups += "Zamiatarki"
    }
    if (has("vacuum", "vacuum cleaner", "industrial vacuum", "wet dry vacuum",
            "vacuum cleaner machine", "odkurzacz")) {
        groups += "Odkurzacze"
        if (has("industrial", "heavy duty", "factory", "workshop")) groups += "Odkurzacze przemysłowe"
    }
    if (has("polisher", "floor buffer", "buffer machine", "single disc machine",
            "floor polishing machine", "burnisher", "high speed burnisher", "polerka")) {
        groups += "Polerki / maszyny jednotarczowe"
    }
    if (has("carpet cleaner", "carpet extractor", "upholstery cleaner",
            "spray extraction", "extraction cleaner", "ekstraktor", "pranie wykladzin")) {
        groups += "Ekstrakcyjne do wykładzin"
    }
    if (has("pressure washer", "power washer", "high pressure cleaner",
            "pressure cleaning machine", "myjka cisnieniowa")) {
        groups += "Myjki ciśnieniowe"
    }
    if (has("steam cleaner", "steam cleaning machine", "steamer", "parownica")) groups += "Parownice"
    if (has("sweeper scrubber", "combination machine", "sweeping scrubber",
            "combination scrubber", "zamiatajaco szorujaca")) {
        groups += "Maszyny zamiatająco-szorujące"
    }
    if (has("autonomous cleaning robot", "robotic floor cleaner", "cleaning robot",
            "autonomous scrubber", "robot sprzatajacy")) {
        groups += "Maszyny autonomiczne"
    }
    if (has("floor dryer", "air mover", "carpet dryer", "osuszacz podlogowy")) {
        groups += "Osuszacze podłogowe"
    }

    // Avoid overconfident guesses from generic labels.
    if (groups.isEmpty() && has("floor", "flooring", "hard surface", "podloga")) {
        groups += "Szorowarki"
        groups += "Polerki / maszyny jednotarczowe"
    }
    return groups.toList()
}

private fun loadIdentificationPreview(context: Context, uri: Uri): Bitmap? = try {
    val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
    context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, bounds) }
    var sample = 1
    while (bounds.outWidth / sample > 1200 || bounds.outHeight / sample > 1200) sample *= 2
    val options = BitmapFactory.Options().apply { inSampleSize = sample.coerceAtLeast(1) }
    context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, options) }
} catch (_: Exception) { null }


private data class PhotoQuality(
    val width: Int,
    val height: Int,
    val sharpness: Double,
    val brightness: Double,
    val advice: String
)

/** Heuristic quality indicators only; thresholds need calibration on real phone photos. */
private fun assessPhotoQuality(bitmap: Bitmap): PhotoQuality {
    val w = bitmap.width
    val h = bitmap.height
    val stepX = (w / 80).coerceAtLeast(1)
    val stepY = (h / 80).coerceAtLeast(1)
    fun gray(x: Int, y: Int): Double {
        val c = bitmap.getPixel(x.coerceIn(0, w - 1), y.coerceIn(0, h - 1))
        return (android.graphics.Color.red(c) * 0.299 +
            android.graphics.Color.green(c) * 0.587 +
            android.graphics.Color.blue(c) * 0.114)
    }
    var brightnessSum = 0.0
    var brightnessCount = 0
    var lapSum = 0.0
    var lapSquared = 0.0
    var lapCount = 0
    for (y in stepY until h - stepY step stepY) {
        for (x in stepX until w - stepX step stepX) {
            val center = gray(x, y)
            brightnessSum += center
            brightnessCount++
            val lap = gray(x - stepX, y) + gray(x + stepX, y) +
                gray(x, y - stepY) + gray(x, y + stepY) - 4.0 * center
            lapSum += lap
            lapSquared += lap * lap
            lapCount++
        }
    }
    val brightness = if (brightnessCount == 0) 0.0 else brightnessSum / brightnessCount
    val meanLap = if (lapCount == 0) 0.0 else lapSum / lapCount
    val sharpness = if (lapCount == 0) 0.0 else (lapSquared / lapCount) - meanLap * meanLap
    val advice = buildList {
        if (w < 640 || h < 480) add("niska rozdzielczość")
        if (sharpness < 80.0) add("możliwe poruszenie lub brak ostrości")
        if (brightness < 45.0) add("zdjęcie może być zbyt ciemne")
        if (brightness > 220.0) add("zdjęcie może być prześwietlone")
    }.let { if (it.isEmpty()) "parametry podstawowe wyglądają poprawnie; sprawdź czytelność ręcznie" else it.joinToString(", ") }
    return PhotoQuality(w, h, sharpness, brightness, advice)
}

private data class CropSuggestion(
    val left: Float,
    val top: Float,
    val width: Float,
    val height: Float,
    val source: String = "Obszar tekstu wykryty przez OCR"
)

/** Creates an OCR-only grayscale/contrast-stretched copy; the source photo remains unchanged. */
private fun enhanceForOcr(source: Bitmap): Bitmap {
    val width = source.width
    val height = source.height
    val histogram = IntArray(256)
    val pixels = IntArray(width * height)
    source.getPixels(pixels, 0, width, 0, 0, width, height)
    for (pixel in pixels) {
        val gray = (android.graphics.Color.red(pixel) * 299 +
            android.graphics.Color.green(pixel) * 587 +
            android.graphics.Color.blue(pixel) * 114) / 1000
        histogram[gray]++
    }
    val total = pixels.size
    val lowTarget = (total * 0.03).toInt()
    val highTarget = (total * 0.97).toInt()
    var cumulative = 0
    var low = 0
    var high = 255
    for (i in histogram.indices) {
        cumulative += histogram[i]
        if (cumulative >= lowTarget) { low = i; break }
    }
    cumulative = 0
    for (i in histogram.indices) {
        cumulative += histogram[i]
        if (cumulative >= highTarget) { high = i; break }
    }
    if (high <= low + 8) return source.copy(Bitmap.Config.ARGB_8888, false)
    val range = (high - low).toFloat()
    for (i in pixels.indices) {
        val pixel = pixels[i]
        val gray = (android.graphics.Color.red(pixel) * 299 +
            android.graphics.Color.green(pixel) * 587 +
            android.graphics.Color.blue(pixel) * 114) / 1000
        val adjusted = (((gray - low) * 255f / range).toInt()).coerceIn(0, 255)
        pixels[i] = android.graphics.Color.rgb(adjusted, adjusted, adjusted)
    }
    return Bitmap.createBitmap(pixels, width, height, Bitmap.Config.ARGB_8888)
}

/** Rectifies a manually selected convex quadrilateral. Returns null when the geometry is unsafe. */
private fun rectifyQuadrilateral(source: Bitmap, normalized: List<Offset>): Bitmap? {
    if (normalized.size != 4) return null
    if (normalized.any { it.x !in 0f..1f || it.y !in 0f..1f }) return null
    val pts = normalized.map { Offset(it.x * (source.width - 1), it.y * (source.height - 1)) }
    fun cross(a: Offset, b: Offset, c: Offset): Float =
        (b.x - a.x) * (c.y - b.y) - (b.y - a.y) * (c.x - b.x)
    val turns = (0..3).map { cross(pts[it], pts[(it + 1) % 4], pts[(it + 2) % 4]) }
    if (turns.any { kotlin.math.abs(it) < 1f } || !(turns.all { it > 0f } || turns.all { it < 0f })) return null
    val area = kotlin.math.abs(pts.indices.sumOf { i ->
        val a = pts[i]; val b = pts[(i + 1) % 4]
        (a.x.toDouble() * b.y - b.x.toDouble() * a.y)
    }.toFloat()) / 2f
    if (area < source.width * source.height * 0.015f) return null
    fun distance(a: Offset, b: Offset) = kotlin.math.hypot((a.x - b.x).toDouble(), (a.y - b.y).toDouble()).toFloat()
    val edgeLengths = listOf(distance(pts[0], pts[1]), distance(pts[1], pts[2]), distance(pts[2], pts[3]), distance(pts[3], pts[0]))
    if (edgeLengths.any { it < 24f }) return null
    val outW = maxOf(edgeLengths[0], edgeLengths[2]).toInt().coerceIn(64, 4096)
    val outH = maxOf(edgeLengths[1], edgeLengths[3]).toInt().coerceIn(64, 4096)
    if (outW.toLong() * outH > 16_000_000L) return null
    val src = floatArrayOf(pts[0].x, pts[0].y, pts[1].x, pts[1].y, pts[2].x, pts[2].y, pts[3].x, pts[3].y)
    val dst = floatArrayOf(0f, 0f, outW.toFloat(), 0f, outW.toFloat(), outH.toFloat(), 0f, outH.toFloat())
    val matrix = Matrix()
    if (!matrix.setPolyToPoly(src, 0, dst, 0, 4)) return null
    return try {
        Bitmap.createBitmap(outW, outH, Bitmap.Config.ARGB_8888).also { output ->
            val canvas = AndroidCanvas(output)
            canvas.drawColor(android.graphics.Color.WHITE)
            canvas.drawBitmap(source, matrix, Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG))
        }
    } catch (_: Exception) { null }
}

private fun cropAnalysisBitmap(bitmap: Bitmap, leftFraction: Float, topFraction: Float, widthFraction: Float, heightFraction: Float): Bitmap {
    val left = (bitmap.width * leftFraction.coerceIn(0f, 0.8f)).toInt().coerceIn(0, bitmap.width - 1)
    val top = (bitmap.height * topFraction.coerceIn(0f, 0.8f)).toInt().coerceIn(0, bitmap.height - 1)
    val width = (bitmap.width * widthFraction.coerceIn(0.2f, 1f)).toInt().coerceAtLeast(1).coerceAtMost(bitmap.width - left)
    val height = (bitmap.height * heightFraction.coerceIn(0.2f, 1f)).toInt().coerceAtLeast(1).coerceAtMost(bitmap.height - top)
    return Bitmap.createBitmap(bitmap, left, top, width, height)
}

/** Perceptual difference hash: a compact visual fingerprint, not an ML model classifier. */
private fun computeVisualHash(bitmap: Bitmap): String {
    val sample = Bitmap.createScaledBitmap(bitmap, 9, 8, true)
    val bits = StringBuilder(64)
    for (y in 0 until 8) {
        for (x in 0 until 8) {
            val left = sample.getPixel(x, y)
            val right = sample.getPixel(x + 1, y)
            fun gray(color: Int): Int = (android.graphics.Color.red(color) * 299 + android.graphics.Color.green(color) * 587 + android.graphics.Color.blue(color) * 114) / 1000
            bits.append(if (gray(left) > gray(right)) '1' else '0')
        }
    }
    if (sample !== bitmap) sample.recycle()
    return bits.toString()
}


/** Coarse spatial color profile; a heuristic, not a learned machine classifier. */
private fun computeVisualFeatureTokens(bitmap: Bitmap): String {
    val sample = Bitmap.createScaledBitmap(bitmap, 48, 48, true)
    val tokens = mutableListOf<String>()
    try {
        val ratio = bitmap.width.toFloat() / bitmap.height.coerceAtLeast(1)
        val aspect = if (ratio < 0.78f) "portrait" else if (ratio > 1.28f) "landscape" else "square"
        tokens += "vf:aspect:" + aspect
        for (gy in 0 until 4) for (gx in 0 until 4) {
            var red = 0L; var green = 0L; var blue = 0L; var gray = 0L; var count = 0
            for (y in gy * 12 until gy * 12 + 12) for (x in gx * 12 until gx * 12 + 12) {
                val c = sample.getPixel(x, y)
                val r = android.graphics.Color.red(c); val g = android.graphics.Color.green(c); val b = android.graphics.Color.blue(c)
                red += r; green += g; blue += b
                gray += (r * 299L + g * 587L + b * 114L) / 1000L
                count++
            }
            val r = (red / count).toInt(); val g = (green / count).toInt(); val b = (blue / count).toInt()
            val luminance = (gray / count).toInt()
            val brightness = if (luminance < 64) 0 else if (luminance < 128) 1 else if (luminance < 192) 2 else 3
            val max = maxOf(r, g, b); val min = minOf(r, g, b)
            val saturation = if (max == 0) 0f else (max - min).toFloat() / max
            val hue = if (saturation < 0.18f) "gray" else when {
                max == r && g >= b -> "yellow"; max == r -> "red"
                max == g && b >= r -> "cyan"; max == g -> "green"
                r >= g -> "magenta"; else -> "blue"
            }
            tokens += "vf:b" + gx + gy + ":" + brightness
            tokens += "vf:c" + gx + gy + ":" + hue
        }
        // Edge density in each spatial cell adds a coarse structural cue:
        // tank outlines, handle geometry, wheel boundaries and squeegee edges.
        // It is deliberately quantized to remain tolerant of lighting changes.
        for (gy in 0 until 4) for (gx in 0 until 4) {
            var edgePixels = 0
            var sampledPixels = 0
            for (y in gy * 12 + 1 until gy * 12 + 11) for (x in gx * 12 + 1 until gx * 12 + 11) {
                fun lum(px: Int, py: Int): Int {
                    val c = sample.getPixel(px, py)
                    return (android.graphics.Color.red(c) * 299 +
                        android.graphics.Color.green(c) * 587 +
                        android.graphics.Color.blue(c) * 114) / 1000
                }
                val gxGradient = kotlin.math.abs(lum(x + 1, y) - lum(x - 1, y))
                val gyGradient = kotlin.math.abs(lum(x, y + 1) - lum(x, y - 1))
                if (gxGradient + gyGradient >= 52) edgePixels++
                sampledPixels++
            }
            val density = edgePixels.toFloat() / sampledPixels.coerceAtLeast(1)
            val bucket = when {
                density < 0.08f -> 0
                density < 0.18f -> 1
                density < 0.32f -> 2
                else -> 3
            }
            tokens += "vf:e" + gx + gy + ":" + bucket
        }
        val darkCells = tokens.count { it.startsWith("vf:b") && it.endsWith(":0") }
        val brightCells = tokens.count { it.startsWith("vf:b") && it.endsWith(":3") }
        val contrast = if (darkCells >= 9 && brightCells >= 3) "high" else if (darkCells <= 2 && brightCells <= 2) "low" else "medium"
        tokens += "vf:contrast:" + contrast
    } finally { if (sample !== bitmap) sample.recycle() }
    return tokens.joinToString("|")
}
private fun visualFeatureTokensFromFile(file: File): String {
    val bitmap = BitmapFactory.decodeFile(file.absolutePath) ?: error("Nie można odczytać pobranego zdjęcia referencyjnego.")
    return try { computeVisualFeatureTokens(bitmap) } finally { bitmap.recycle() }
}
private fun visualFeatureSimilarity(current: String, referenceLabels: String): Int? {
    val first = current.split('|').filter { it.startsWith("vf:") }.toSet()
    val second = referenceLabels.split('|').filter { it.startsWith("vf:") }.toSet()
    if (first.size < 10 || second.size < 10) return null
    // Compare descriptor families separately so 16 color cells cannot drown
    // out geometry. Old references without edge tokens remain comparable.
    val families = listOf(
        "vf:aspect:" to 0.10,
        "vf:contrast:" to 0.10,
        "vf:b" to 0.18,
        "vf:c" to 0.24,
        "vf:e" to 0.38
    )
    val scores = families.mapNotNull { (prefix, weight) ->
        val a = first.filter { it.startsWith(prefix) }.toSet()
        val b = second.filter { it.startsWith(prefix) }.toSet()
        if (a.isEmpty() || b.isEmpty()) null
        else {
            val union = a union b
            if (union.isEmpty()) null else Triple((a intersect b).size * 100.0 / union.size, weight, prefix)
        }
    }
    if (scores.isEmpty()) return null
    val totalWeight = scores.sumOf { it.second }
    return (scores.sumOf { it.first * it.second } / totalWeight).toInt()
}

private fun visualHashSimilarity(first: String, second: String): Int? {
    if (first.length != 64 || second.length != 64 || first.any { it != '0' && it != '1' } || second.any { it != '0' && it != '1' }) return null
    val distance = first.indices.count { first[it] != second[it] }
    return ((64 - distance) * 100 / 64)
}

private data class ReferenceMatch(
    val machine: Machine,
    val labelSimilarity: Int?,
    val visualSimilarity: Int?,
    val combinedSimilarity: Int
)

@Composable
private fun MachineIdentificationPage(
    modifier: Modifier,
    machineCatalog: List<Machine>,
    dao: CatalogDao,
    onSelectMachine: (Machine) -> Unit
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val savedImages by dao.observeMachineImages().collectAsState(initial = emptyList())
    val savedParts by dao.observeParts().collectAsState(initial = emptyList())
    var referenceMachineSearch by remember { mutableStateOf("") }
    var referenceView by remember { mutableStateOf("Widok ogólny") }
    var analyzedView by remember { mutableStateOf("Widok ogólny") }
    var viewMenuExpanded by remember { mutableStateOf(false) }
    var statusMessage by remember { mutableStateOf("") }
    var showAdvancedTools by remember { mutableStateOf(false) }
    var photoUri by remember { mutableStateOf<Uri?>(null) }
    var ocrText by remember { mutableStateOf("") }
    var barcodeResults by remember { mutableStateOf<List<Pair<String, String>>>(emptyList()) }
    var barcodeStatus by remember { mutableStateOf("Wybierz zdjęcie etykiety z kodem QR lub kreskowym.") }
    var ocrManufacturer by remember { mutableStateOf("") }
    var ocrModel by remember { mutableStateOf("") }
    var ocrSerialNumber by remember { mutableStateOf("") }
    var ocrElectricalRating by remember { mutableStateOf("") }
    var labels by remember { mutableStateOf<List<String>>(emptyList()) }
    var currentVisualHash by remember { mutableStateOf("") }
    var currentVisualFeatures by remember { mutableStateOf("") }
    var ocrMatches by remember { mutableStateOf<List<Machine>>(emptyList()) }
    var visualGroups by remember { mutableStateOf<List<String>>(emptyList()) }
    var onlineImages by remember { mutableStateOf<List<OnlineMachineImage>>(emptyList()) }
    var onlineVisualCandidates by remember { mutableStateOf<List<OnlineVisualCandidate>>(emptyList()) }
    var onlineImageStatus by remember { mutableStateOf("Zdjęcia online są opcjonalnymi materiałami porównawczymi.") }
    var onlineImageLoading by remember { mutableStateOf(false) }
    var onlineBulkSaving by remember { mutableStateOf(false) }
    var onlineAutoSearchFor by remember { mutableStateOf("") }
    var onlineReferenceTarget by remember { mutableStateOf("") }
    var catalogSearch by remember { mutableStateOf("") }
    var processing by remember { mutableStateOf(false) }
    var ocrStatus by remember { mutableStateOf("Zrób zdjęcie tabliczki znamionowej albo całej maszyny.") }
    var labelStatus by remember { mutableStateOf("Analiza ML Kit działa lokalnie i offline. Wskazuje rodzinę urządzeń, nie potwierdza konkretnego modelu — sprawdź oznaczenia i katalog.") }
    var ocrDone by remember { mutableStateOf(true) }
    var labelsDone by remember { mutableStateOf(true) }
    var cropLeft by remember { mutableStateOf(0f) }
    var cropTop by remember { mutableStateOf(0f) }
    var cropWidth by remember { mutableStateOf(1f) }
    var cropHeight by remember { mutableStateOf(1f) }
    var perspectiveEnabled by remember { mutableStateOf(false) }
    var plateCorners by remember { mutableStateOf(listOf(Offset(0.12f, 0.18f), Offset(0.88f, 0.18f), Offset(0.88f, 0.82f), Offset(0.12f, 0.82f))) }
    var regionType by remember { mutableStateOf("Cała maszyna / widok ogólny") }
    var qualityReport by remember { mutableStateOf("Po wykonaniu zdjęcia pojawi się ocena jakości.") }
    var suggestedCrop by remember { mutableStateOf<CropSuggestion?>(null) }
    var suggestedPlateCorners by remember { mutableStateOf<List<Offset>?>(null) }

    LaunchedEffect(photoUri, ocrDone, labelsDone) {
        val uri = photoUri
        if (uri != null && ocrDone && labelsDone && !processing && onlineAutoSearchFor != uri.toString()) {
            onlineAutoSearchFor = uri.toString()
            val exact = listOf(ocrManufacturer, ocrModel).filter { it.isNotBlank() }.joinToString(" ").trim()
            // Search several independently ranked catalog candidates, not only the first OCR hit.
            // Stored aliases help with OCR variants such as NUC 244 NX / NUC244NX-R.
            val queryMachines = if (ocrMatches.isNotEmpty()) ocrMatches.take(4)
                else machineCatalog.filter { it.productGroup in visualGroups }.take(4)
            val catalogCandidates = queryMachines.flatMap { machine ->
                val canonical = machine.brand + " " + machine.model
                // Alias text ends before the documentation metadata appended by the catalog loader.
                val aliasText = machine.note.substringAfter("ALIAS:", "").substringBefore(" •")
                val aliases = aliasText.split(";").map { it.trim() }
                    .filter { it.length >= 4 }.take(3)
                listOf(canonical) + aliases.map { machine.brand + " " + it }
            }.distinct()

            // Use model-specific view prompts already stored in the bundled OEM catalogs.
            // These are search prompts, not bundled/licensed photographs.
            val catalogReferenceQueries = buildList {
                for (machine in queryMachines.take(4)) {
                    for (assetName in listOf("numatic_models.json", "expanded_manufacturer_models.json")) {
                        runCatching {
                            org.json.JSONObject(context.assets.open(assetName).bufferedReader(Charsets.UTF_8).use { it.readText() })
                        }.getOrNull()?.optJSONArray("models")?.let { rows ->
                            for (index in 0 until rows.length()) {
                                val item = rows.optJSONObject(index) ?: continue
                                if (normalizeIdentificationText(item.optString("brand")) != normalizeIdentificationText(machine.brand) ||
                                    normalizeIdentificationText(item.optString("model")) != normalizeIdentificationText(machine.model)) continue
                                item.optJSONArray("visual_search_terms")?.let { terms ->
                                    for (termIndex in 0 until minOf(4, terms.length())) {
                                        terms.optString(termIndex).takeIf { it.isNotBlank() }?.let { add(it) }
                                    }
                                }
                                item.optJSONArray("reference_image_queries")?.let { views ->
                                    val preferredViews = listOf(
    "front", "left", "right", "side", "rear", "handle", "controls", "control-panel",
    "recovery-tank", "clean-water-tank", "brush-deck", "squeegee", "battery", "nameplate", "in-use"
)
                                    for (view in preferredViews) {
                                        val match = (0 until views.length()).asSequence()
                                            .mapNotNull { views.optJSONObject(it) }
                                            .firstOrNull { it.optString("view").equals(view, true) }
                                        match?.optString("query")?.takeIf { it.isNotBlank() }?.let { add(it) }
                                    }
                                }
                            }
                        }
                    }
                }
            }.distinct().take(6)
            val visualTerms = labels.map { it.substringBefore(" (").trim() }
                .filter { it.length >= 3 && !it.equals("machine", true) && !it.equals("floor", true) }
                .take(3).joinToString(" ")
            val queries = buildList {
                if (exact.isNotBlank()) add("$exact cleaning machine")
                catalogCandidates.take(2).forEach { candidate -> add("$candidate floor cleaning machine") }
                catalogReferenceQueries.take(4).forEach { add(it) }
                if (visualTerms.isNotBlank()) add("$visualTerms commercial floor scrubber")
                if (isEmpty()) add("commercial floor cleaning machine scrubber dryer")
            }.map { it.replace(Regex("\\s+"), " ").trim() }.distinct().take(7)
            onlineImageLoading = true
            onlineImageStatus = "Wyszukiwanie zdjęć porównawczych: ${queries.size} zapytań, w tym ujęcia katalogowe modelu."
            try {
                onlineImages = searchOnlineMachineImagesMulti(queries)
                onlineVisualCandidates = emptyList()
                if (currentVisualFeatures.isNotBlank()) {
                    val cacheDir = File(context.cacheDir, "online-visual-candidates").apply { mkdirs() }
                    val ranked = mutableListOf<OnlineVisualCandidate>()
                    onlineImages.filter { isReusableCommonsLicense(it.license) }.take(8).forEach { image ->
                        val temp = File(cacheDir, "${UUID.randomUUID()}.jpg")
                        try {
                            saveOnlineMachineReference(image.thumbnailUrl, temp)
                            val descriptor = visualFeatureTokensFromFile(temp)
                            val score = visualFeatureSimilarity(currentVisualFeatures, descriptor)
                            if (score != null) ranked += OnlineVisualCandidate(image.title, image.pageUrl, image.license, score)
                        } catch (_: Exception) {
                            // Failed remote images are skipped; local OCR and catalog matching continue.
                        } finally { temp.delete() }
                    }
                    onlineVisualCandidates = ranked.sortedByDescending { it.similarity }.take(5)
                }
                onlineImageStatus = if (onlineImages.isEmpty())
                    "Nie znaleziono publicznych zdjęć referencyjnych. Możesz użyć wyszukiwania ręcznego."
                else if (onlineVisualCandidates.isEmpty())
                    "Znaleziono ${onlineImages.size} zdjęć. Brak licencjonowanych obrazów z deskryptorem do porównania; nie potwierdzono modelu."
                else "Porównano zdjęcie z ${onlineVisualCandidates.size} legalnie używalnymi materiałami. Ranking jest heurystyczną podpowiedzią, nie identyfikacją modelu."
            } catch (e: Exception) {
                onlineImageStatus = "Wyszukiwanie online niedostępne: ${e.message ?: "brak połączenia"}. Analiza lokalna nadal działa."
            } finally { onlineImageLoading = false }
        }
    }

    fun analyze(uri: Uri) {
        photoUri = uri
        onlineAutoSearchFor = ""
        onlineImages = emptyList()
        onlineVisualCandidates = emptyList()
        analyzedView = referenceView
        ocrText = ""
        barcodeResults = emptyList()
        barcodeStatus = "Skanowanie kodów QR i kreskowych…"
        ocrManufacturer = ""
        ocrModel = ""
        ocrSerialNumber = ""
        ocrElectricalRating = ""
        labels = emptyList()
        suggestedCrop = null
        suggestedPlateCorners = null
        val sourceBitmap = loadIdentificationPreview(context, uri)
            ?: run { ocrStatus = "Nie można odczytać obrazu."; return }
        val quality = assessPhotoQuality(sourceBitmap)
        qualityReport = "${quality.width}×${quality.height}px • ostrość (wskaźnik): ${"%.1f".format(java.util.Locale.US, quality.sharpness)} • jasność: ${"%.0f".format(java.util.Locale.US, quality.brightness)}/255 • ${quality.advice}"
        val analysisCropLeft = cropLeft
        val analysisCropTop = cropTop
        val analysisCropWidth = cropWidth
        val analysisCropHeight = cropHeight
        val rectangularCrop = cropAnalysisBitmap(sourceBitmap, analysisCropLeft, analysisCropTop, analysisCropWidth, analysisCropHeight)
        val croppedBitmap = if (perspectiveEnabled) {
            val rectified = rectifyQuadrilateral(sourceBitmap, plateCorners)
            if (rectangularCrop !== sourceBitmap) rectangularCrop.recycle()
            rectified ?: run {
                ocrStatus = "Zaznaczenie narożników jest nieprawidłowe lub zbyt małe. Popraw punkty i spróbuj ponownie."
                return
            }
        } else rectangularCrop
        currentVisualHash = computeVisualHash(croppedBitmap)
        currentVisualFeatures = computeVisualFeatureTokens(croppedBitmap)
        ocrMatches = emptyList()
        visualGroups = emptyList()
        processing = true
        ocrDone = false
        labelsDone = false
        ocrStatus = "Odczytywanie tekstu z fotografii…"
        labelStatus = "Analizowanie wyglądu urządzenia…"
        try {
            val ocrBitmap = enhanceForOcr(croppedBitmap)
            val ocrImage = InputImage.fromBitmap(ocrBitmap, 0)
            val fullImage = InputImage.fromFilePath(context, uri)
            val recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)
            recognizer.process(ocrImage)
                .addOnSuccessListener { result ->
                    ocrText = result.text
                    ocrMatches = findOcrMachineMatches(result.text, machineCatalog)
                    val plateFields = extractOcrPlateFields(result.text, machineCatalog)
                    ocrManufacturer = plateFields.manufacturer
                    ocrModel = plateFields.model
                    ocrSerialNumber = plateFields.serialNumber
                    ocrElectricalRating = plateFields.electricalRating
                    val textRects = result.textBlocks.mapNotNull { it.boundingBox }
                    if (textRects.isNotEmpty()) {
                        val minX = textRects.minOf { it.left }.coerceIn(0, ocrBitmap.width - 1)
                        val minY = textRects.minOf { it.top }.coerceIn(0, ocrBitmap.height - 1)
                        val maxX = textRects.maxOf { it.right }.coerceIn(minX + 1, ocrBitmap.width)
                        val maxY = textRects.maxOf { it.bottom }.coerceIn(minY + 1, ocrBitmap.height)
                        val padX = ((maxX - minX) * 0.08f).toInt()
                        val padY = ((maxY - minY) * 0.18f).toInt()
                        val x1 = (minX - padX).coerceAtLeast(0)
                        val y1 = (minY - padY).coerceAtLeast(0)
                        val x2 = (maxX + padX).coerceAtMost(ocrBitmap.width)
                        val y2 = (maxY + padY).coerceAtMost(ocrBitmap.height)
                        val localLeft = x1.toFloat() / ocrBitmap.width
                        val localTop = y1.toFloat() / ocrBitmap.height
                        val localWidth = (x2 - x1).toFloat() / ocrBitmap.width
                        val localHeight = (y2 - y1).toFloat() / ocrBitmap.height
                        val candidate = CropSuggestion(
                            (analysisCropLeft + localLeft * analysisCropWidth).coerceIn(0f, 0.8f),
                            (analysisCropTop + localTop * analysisCropHeight).coerceIn(0f, 0.8f),
                            (localWidth * analysisCropWidth).coerceIn(0.2f, 1f),
                            (localHeight * analysisCropHeight).coerceIn(0.2f, 1f)
                        )
                        if (!perspectiveEnabled && candidate.left + candidate.width <= 1f && candidate.top + candidate.height <= 1f &&
                            candidate.width < 0.96f && candidate.height < 0.96f) {
                            suggestedCrop = candidate
                            // OCR text bounds provide a conservative rectangular starting guess only.
                            // They do not detect the physical plate edge; the user must inspect and adjust all corners.
                            suggestedPlateCorners = listOf(
                                Offset(candidate.left, candidate.top),
                                Offset(candidate.left + candidate.width, candidate.top),
                                Offset(candidate.left + candidate.width, candidate.top + candidate.height),
                                Offset(candidate.left, candidate.top + candidate.height)
                            )
                        }
                    }
                    ocrStatus = if (result.text.isBlank()) "Nie wykryto czytelnego tekstu. Spróbuj zrobić ostrzejsze zdjęcie tabliczki." else "Odczytano tekst. Dopasowanie modeli: ${ocrMatches.size}."
                }
                .addOnFailureListener { error -> ocrStatus = "Nie udało się odczytać tabliczki: ${error.localizedMessage ?: "błąd OCR"}" }
                .addOnCompleteListener { recognizer.close(); if (ocrBitmap !== croppedBitmap) ocrBitmap.recycle(); if (!croppedBitmap.isRecycled) croppedBitmap.recycle(); if (!sourceBitmap.isRecycled) sourceBitmap.recycle(); ocrDone = true; processing = labelsDone.not() }

            // Barcode recognition is performed on the original image, independently of OCR cropping.
            val barcodeScanner = BarcodeScanning.getClient()
            barcodeScanner.process(fullImage)
                .addOnSuccessListener { result ->
                    barcodeResults = result.mapNotNull { barcode ->
                        val value = barcode.rawValue?.trim().orEmpty()
                        if (value.isBlank()) null else (barcodeFormatLabel(barcode.format) to value)
                    }.distinct()
                    barcodeStatus = if (barcodeResults.isEmpty())
                        "Nie wykryto kodu QR ani kreskowego. Możesz kontynuować przez OCR lub wyszukiwarkę."
                    else "Wykryto ${barcodeResults.size} kod(y). Odczyt jest wskazówką — sprawdź numer na oryginalnej etykiecie."
                }
                .addOnFailureListener { error ->
                    barcodeStatus = "Skanowanie kodu nie powiodło się: ${error.localizedMessage ?: "błąd odczytu"}"
                }
                .addOnCompleteListener { barcodeScanner.close() }

            val labeler = ImageLabeling.getClient(ImageLabelerOptions.DEFAULT_OPTIONS)
            labeler.process(fullImage)
                .addOnSuccessListener { result ->
                    labels = result.sortedByDescending { it.confidence }.take(8).map { "${it.text} (${(it.confidence * 100).toInt()}%)" }
                    visualGroups = inferProductGroupsFromLabels(result.map { it.text })
                    labelStatus = if (labels.isEmpty()) "Nie uzyskano etykiet wizualnych. Możesz porównać zdjęcie z katalogiem poniżej." else "Etykiety obrazu są wskazówkami, a nie potwierdzeniem modelu."
                }
                .addOnFailureListener { error -> labelStatus = "Analiza wyglądu niedostępna: ${error.localizedMessage ?: "błąd analizy"}. Użyj OCR lub wyszukiwarki katalogu." }
                .addOnCompleteListener { labeler.close(); labelsDone = true; processing = ocrDone.not() }
        } catch (error: Exception) {
            processing = false
            ocrDone = true
            labelsDone = true
            ocrStatus = "Nie można otworzyć zdjęcia: ${error.localizedMessage ?: "nieznany błąd"}"
        }
    }

    val cameraLauncher = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { success ->
        val uri = photoUri
        if (success && uri != null) analyze(uri)
        else if (!success) ocrStatus = "Aparat nie zwrócił zdjęcia. Spróbuj ponownie."
    }
    val galleryLauncher = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri ->
        if (uri != null) analyze(uri)
    }
    val preview = remember(photoUri) { photoUri?.let { loadIdentificationPreview(context, it) } }
    val cropPreview = remember(preview, cropLeft, cropTop, cropWidth, cropHeight, perspectiveEnabled, plateCorners) {
        preview?.let { image ->
            if (perspectiveEnabled) rectifyQuadrilateral(image, plateCorners)
            else cropAnalysisBitmap(image, cropLeft, cropTop, cropWidth, cropHeight)
        }
    }
    val manualMatches = machineCatalog.filter {
        catalogSearch.isNotBlank() && "${it.brand} ${it.model} ${it.note} ${it.productGroup}".contains(catalogSearch, ignoreCase = true)
    }.take(12)
    val manualPartMatches = savedParts.filter {
        catalogSearch.isNotBlank() && "${it.brand} ${it.model} ${it.number} ${it.name} ${it.assembly}".contains(catalogSearch, ignoreCase = true)
    }.take(12)
    val visualMatches = if (visualGroups.isEmpty()) emptyList() else machineCatalog.filter { it.productGroup in visualGroups }.take(8)
    val referenceCandidates = machineCatalog.filter { referenceMachineSearch.isNotBlank() && "${it.brand} ${it.model}".contains(referenceMachineSearch, true) }.take(5)
    val referencePhotos = savedImages.filter { it.imageType == "REFERENCE" }
    // Preferuj dokładny typ ujęcia. Widok ogólny jest używany jako fallback
    // wyłącznie wtedy, gdy nie ma zdjęć referencyjnych danego podzespołu.
    val exactViewReferences = referencePhotos.filter { it.viewAngle == analyzedView }
    val angleCompatibleReferences = if (exactViewReferences.isNotEmpty()) exactViewReferences
        else referencePhotos.filter { it.viewAngle == "Widok ogólny" }
    val labelTokens = labels.map { it.substringBefore(" (").trim().lowercase() }.filter { it.isNotBlank() }.toSet()
    val referenceSimilarity = angleCompatibleReferences.mapNotNull { photo ->
        val refTokens = photo.labelsText.split("|").map { it.trim().lowercase() }.filter { it.isNotBlank() && !it.startsWith("vf:") }.toSet()
        val overlap = labelTokens.intersect(refTokens).size
        val union = labelTokens.union(refTokens).size
        val labelScore = if (union == 0) null else (overlap * 100 / union)
        val visualScore = visualHashSimilarity(currentVisualHash, photo.visualHash)
        val structureColorScore = visualFeatureSimilarity(currentVisualFeatures, photo.labelsText)
        val machine = machineCatalog.firstOrNull { "${it.brand.lowercase()}|${it.model.lowercase()}" == photo.machineId }
        if (machine == null) return@mapNotNull null

        // Combine independent evidence, rather than treating any non-zero hash
        // similarity as a model match. OCR model confirmation receives the
        // strongest weight; broad ML Kit family labels are only a weak hint.
        val exactOcrModel = ocrMatches.any { it.brand.equals(machine.brand, true) && it.model.equals(machine.model, true) }
        val ocrScore = if (exactOcrModel) 100 else if (ocrManufacturer.equals(machine.brand, true)) 65 else null
        val familyScore = if (machine.productGroup in visualGroups) 55 else null
        val evidence = listOfNotNull(
            visualScore?.takeIf { it >= 35 }?.let { it to 0.40f },
            structureColorScore?.takeIf { it >= 30 }?.let { it to 0.20f },
            labelScore?.takeIf { it >= 15 }?.let { it to 0.10f },
            ocrScore?.let { it to 0.25f },
            familyScore?.let { it to 0.05f }
        )
        val weight = evidence.sumOf { it.second.toDouble() }.toFloat()
        val weighted = evidence.sumOf { it.first.toDouble() * it.second.toDouble() }
        val combined = if (weight <= 0f) 0 else (weighted / weight.toDouble()).toInt()
        val hasStrongEvidence = exactOcrModel || (visualScore != null && visualScore >= 55) ||
            (structureColorScore != null && structureColorScore >= 72 && familyScore != null) ||
            (labelScore != null && labelScore >= 30 && familyScore != null)
        if (hasStrongEvidence && combined >= 40) ReferenceMatch(machine, labelScore, visualScore, combined) else null
    }.groupBy { it.machine }.mapNotNull { (machine, matches) ->
        val best = matches.maxByOrNull { it.combinedSimilarity } ?: return@mapNotNull null
        best
    }.sortedByDescending { it.combinedSimilarity }.take(5)

    if (!showAdvancedTools) {
        LazyColumn(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            item {
                Text("Rozpoznaj maszynę", style = MaterialTheme.typography.headlineSmall)
                Text("Zrób zdjęcie całej maszyny lub tabliczki znamionowej. Sprawdzimy oznaczenia i katalog.", style = MaterialTheme.typography.bodyMedium)
            }
            item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                        Text("1. Dodaj zdjęcie", style = MaterialTheme.typography.titleMedium)
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                            Button(onClick = {
                                try { val u=createMachinePhotoUri(context); photoUri=u; cameraLauncher.launch(u) }
                                catch(e: Exception) { ocrStatus="Błąd aparatu: " + (e.localizedMessage ?: "nieznany") }
                            }, modifier = Modifier.weight(1f)) { Icon(Icons.Default.CameraAlt,null); Text("Aparat") }
                            OutlinedButton(onClick={galleryLauncher.launch("image/*")}, modifier=Modifier.weight(1f)) {
                                Icon(Icons.Default.PhotoLibrary,null); Text("Galeria")
                            }
                        }
                        Text("Najlepszy wynik daje ostre zdjęcie tabliczki znamionowej.", style=MaterialTheme.typography.bodySmall)
                    }
                }
            }
            if(preview!=null) item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(10.dp), verticalArrangement=Arrangement.spacedBy(8.dp)) {
                        Image(bitmap=preview.asImageBitmap(), contentDescription="Zdjęcie maszyny",
                            modifier=Modifier.fillMaxWidth().heightIn(max=250.dp), contentScale=ContentScale.Fit)
                        Button(enabled=!processing, onClick={photoUri?.let{analyze(it)}}, modifier=Modifier.fillMaxWidth()) {
                            Text(if(processing) "Analizuję…" else "Analizuj ponownie")
                        }
                    }
                }
            }
            item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(14.dp), verticalArrangement=Arrangement.spacedBy(7.dp)) {
                        Text("2. Wynik", style=MaterialTheme.typography.titleMedium)
                        if(processing) LinearProgressIndicator(Modifier.fillMaxWidth())
                        Text(ocrStatus)
                        Text(labelStatus, style=MaterialTheme.typography.bodySmall)
                        if(ocrManufacturer.isNotBlank()) Text("Producent: " + ocrManufacturer)
                        if(ocrModel.isNotBlank()) Text("Model: " + ocrModel, style=MaterialTheme.typography.titleLarge)
                        if(ocrSerialNumber.isNotBlank()) Text("Numer seryjny: " + ocrSerialNumber)
                        ocrMatches.take(5).forEach { m ->
                            OutlinedButton(onClick={onSelectMachine(m)}, modifier=Modifier.fillMaxWidth()) {
                                Text(m.brand + " " + m.model, modifier=Modifier.weight(1f))
                                Icon(Icons.Default.ChevronRight,null)
                            }
                        }
                        if(photoUri!=null && !processing && ocrMatches.isEmpty())
                            Text("Nie potwierdzono modelu. Obecny ML Kit rozpoznaje ogólne cechy, a nie konkretne modele. Bez czytelnej tabliczki lub zapisanych zdjęć referencyjnych nie można wiarygodnie wskazać NUC 244NX tylko po wyglądzie.", style=MaterialTheme.typography.bodySmall)
                        if(visualGroups.isNotEmpty()) Text("Rodzina: " + visualGroups.joinToString(", "))
                        if(onlineVisualCandidates.isNotEmpty()) {
                            Text("Podobne zdjęcia online — kandydaci do sprawdzenia", style=MaterialTheme.typography.titleSmall)
                            onlineVisualCandidates.forEach { candidate ->
                                Text("${candidate.title.removePrefix("File:")} • podobieństwo obrazu: ${candidate.similarity}% • ${candidate.license}", style=MaterialTheme.typography.bodySmall)
                            }
                            Text("Wynik porównuje kolory i układ krawędzi. Nie potwierdza producenta ani modelu; sprawdź źródło zdjęcia i oznaczenie maszyny.", style=MaterialTheme.typography.bodySmall)
                        }
                    }
                }
            }
            item {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(14.dp), verticalArrangement=Arrangement.spacedBy(8.dp)) {
                        Text("3. Wyszukaj w katalogu", style=MaterialTheme.typography.titleMedium)
                        OutlinedTextField(catalogSearch,{catalogSearch=it},Modifier.fillMaxWidth(),
                            label={Text("Producent lub model")},singleLine=true)
                        manualMatches.take(8).forEach { m ->
                            TextButton(onClick={onSelectMachine(m)},modifier=Modifier.fillMaxWidth()) {
                                Text(m.brand + " " + m.model,modifier=Modifier.weight(1f))
                                Icon(Icons.Default.ChevronRight,null)
                            }
                        }
                    }
                }
            }
            item { OutlinedButton(onClick={showAdvancedTools=true},modifier=Modifier.fillMaxWidth()) {
                Icon(Icons.Default.Tune,null); Text("Narzędzia zaawansowane")
            } }
        }
    } else {
    LazyColumn(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        item { OutlinedButton(onClick={showAdvancedTools=false},modifier=Modifier.fillMaxWidth()){Icon(Icons.Default.ArrowBack,null);Text("Wróć do prostego skanowania")} }
        item { Text("Identyfikacja maszyny ze zdjęcia", style = MaterialTheme.typography.headlineSmall) }
        item { Text("Wybierz tabliczkę znamionową, aby odczytać oznaczenia, albo sfotografuj maszynę z kilku stron. Kąt zdjęcia zapisujemy przy materiale referencyjnym.", style = MaterialTheme.typography.bodyMedium) }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Obszar analizy / ręczne kadrowanie", style = MaterialTheme.typography.titleMedium)
                    OutlinedTextField(
                        value = regionType,
                        onValueChange = { regionType = it },
                        modifier = Modifier.fillMaxWidth(),
                        label = { Text("Oznaczenie fragmentu (np. tabliczka, panel, głowica)") },
                        singleLine = true
                    )
                    Text("Ustaw ramkę bezpośrednio na zdjęciu albo użyj suwaków poniżej. OCR i odcisk obrazu będą liczone z wybranego obszaru; etykiety ML Kit nadal analizują całe zdjęcie.", style = MaterialTheme.typography.bodySmall)
                    Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                        Switch(checked = perspectiveEnabled, onCheckedChange = { perspectiveEnabled = it })
                        Spacer(Modifier.width(8.dp))
                        Text("Prostowanie perspektywy tabliczki", style = MaterialTheme.typography.bodyMedium)
                    }
                    if (perspectiveEnabled) Text("Przeciągnij cztery punkty na narożniki tabliczki w kolejności: lewy górny, prawy górny, prawy dolny, lewy dolny. Zastosowanie utworzy kopię obrazu do OCR; oryginał pozostaje bez zmian.", style = MaterialTheme.typography.bodySmall)
                    Text("Położenie poziome: ${(cropLeft * 100).toInt()}%", style = MaterialTheme.typography.labelSmall)
                    Slider(value = cropLeft, onValueChange = { cropLeft = it.coerceAtMost(1f - cropWidth) }, valueRange = 0f..0.8f)
                    Text("Położenie pionowe: ${(cropTop * 100).toInt()}%", style = MaterialTheme.typography.labelSmall)
                    Slider(value = cropTop, onValueChange = { cropTop = it.coerceAtMost(1f - cropHeight) }, valueRange = 0f..0.8f)
                    Text("Szerokość kadru: ${(cropWidth * 100).toInt()}%", style = MaterialTheme.typography.labelSmall)
                    Slider(value = cropWidth, onValueChange = { cropWidth = it.coerceIn(0.2f, 1f - cropLeft) }, valueRange = 0.2f..(1f - cropLeft))
                    Text("Wysokość kadru: ${(cropHeight * 100).toInt()}%", style = MaterialTheme.typography.labelSmall)
                    Slider(value = cropHeight, onValueChange = { cropHeight = it.coerceIn(0.2f, 1f - cropTop) }, valueRange = 0.2f..(1f - cropTop))
                    TextButton(onClick = { cropLeft = 0f; cropTop = 0f; cropWidth = 1f; cropHeight = 1f; plateCorners = listOf(Offset(0.12f, 0.18f), Offset(0.88f, 0.18f), Offset(0.88f, 0.82f), Offset(0.12f, 0.82f)); regionType = "Cała maszyna / widok ogólny" }) {
                        Text("Przywróć pełny kadr")
                    }
                    Text("Ocena jakości zdjęcia", style = MaterialTheme.typography.titleSmall)
                    Text(qualityReport, style = MaterialTheme.typography.bodySmall)
                    Button(
                        enabled = photoUri != null && !processing,
                        onClick = { photoUri?.let { analyze(it) } },
                        modifier = Modifier.fillMaxWidth()
                    ) { Text("Zastosuj kadr i ponów analizę") }
                }
            }
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("Rodzaj ujęcia", style = MaterialTheme.typography.labelLarge)
                Box {
                    OutlinedButton(onClick = { viewMenuExpanded = true }, modifier = Modifier.fillMaxWidth()) { Text(referenceView); Icon(Icons.Default.ArrowDropDown, null) }
                    DropdownMenu(expanded = viewMenuExpanded, onDismissRequest = { viewMenuExpanded = false }) {
                        listOf("Widok ogólny", "Przód", "Tył", "Lewy bok", "Prawy bok", "Panel sterowania", "Głowica szczotek", "Belka ssąca", "Tabliczka znamionowa", "Komora akumulatorów", "Zespół napędowy", "Silnik szczotki", "Silnik ssący", "Koło / układ jezdny", "Zbiorniki", "Filtracja", "Instalacja elektryczna", "Ładowarka", "Osłony i obudowa").forEach { angle ->
                            DropdownMenuItem(text = { Text(angle) }, onClick = { referenceView = angle; viewMenuExpanded = false })
                        }
                    }
                }
                Text("Wybierz widok lub konkretny zespół przed wykonaniem zdjęcia. Zapisuj osobne referencje dla podzespołów; zdjęcie ogólne nie zastępuje fotografii części.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.secondary)
            }
        }
        item {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                Button(onClick = {
                    try { val uri = createMachinePhotoUri(context); photoUri = uri; cameraLauncher.launch(uri) }
                    catch (error: Exception) { ocrStatus = "Nie można uruchomić aparatu: ${error.localizedMessage ?: "błąd"}" }
                }, modifier = Modifier.weight(1f)) { Icon(Icons.Default.CameraAlt, null); Spacer(Modifier.width(6.dp)); Text("Aparat") }
                OutlinedButton(onClick = { galleryLauncher.launch("image/*") }, modifier = Modifier.weight(1f)) { Icon(Icons.Default.PhotoLibrary, null); Spacer(Modifier.width(6.dp)); Text("Galeria") }
            }
        }
        if (statusMessage.isNotBlank()) item { Text(statusMessage, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.secondary) }
        if (preview != null) item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text("Przeciągnij ramkę lub jej narożniki, aby ustawić obszar analizy.", style = MaterialTheme.typography.bodySmall)
                    BoxWithConstraints(Modifier.fillMaxWidth()) {
                        val imageAspect = preview.width.toFloat() / preview.height.toFloat()
                        val frameHeight = (maxWidth / imageAspect).coerceAtMost(260.dp)
                        var activeCorner by remember { mutableStateOf(-1) }
                        Box(Modifier.fillMaxWidth().height(frameHeight)) {
                            Image(
                                bitmap = preview.asImageBitmap(),
                                contentDescription = "Zdjęcie analizowanej maszyny",
                                contentScale = ContentScale.FillBounds,
                                modifier = Modifier.fillMaxSize()
                            )
                            Canvas(
                                Modifier.fillMaxSize().pointerInput(preview) {
                                    detectDragGestures(
                                        onDragStart = { point ->
                                            val corners = listOf(
                                                Offset(cropLeft * size.width, cropTop * size.height),
                                                Offset((cropLeft + cropWidth) * size.width, cropTop * size.height),
                                                Offset(cropLeft * size.width, (cropTop + cropHeight) * size.height),
                                                Offset((cropLeft + cropWidth) * size.width, (cropTop + cropHeight) * size.height)
                                            )
                                            if (perspectiveEnabled) {
                                                val quad = plateCorners.map { Offset(it.x * size.width, it.y * size.height) }
                                                activeCorner = quad.indices.minByOrNull { (quad[it] - point).getDistance() }
                                                    ?.takeIf { (quad[it] - point).getDistance() < 64.dp.toPx() } ?: -1
                                            } else {
                                                activeCorner = corners.indices.minByOrNull { (corners[it] - point).getDistance() }
                                                    ?.takeIf { (corners[it] - point).getDistance() < 52.dp.toPx() } ?: -1
                                            }
                                        },
                                        onDragEnd = { activeCorner = -1 },
                                        onDragCancel = { activeCorner = -1 },
                                        onDrag = { change, dragAmount ->
                                            change.consume()
                                            val dx = dragAmount.x / size.width
                                            val dy = dragAmount.y / size.height
                                            if (perspectiveEnabled && activeCorner in 0..3) {
                                                plateCorners = plateCorners.toMutableList().also { points ->
                                                    points[activeCorner] = Offset(
                                                        (points[activeCorner].x + dx).coerceIn(0f, 1f),
                                                        (points[activeCorner].y + dy).coerceIn(0f, 1f)
                                                    )
                                                }
                                            } else if (!perspectiveEnabled) when (activeCorner) {
                                                0 -> {
                                                    val right = cropLeft + cropWidth
                                                    val bottom = cropTop + cropHeight
                                                    cropLeft = (cropLeft + dx).coerceIn(0f, right - 0.2f)
                                                    cropTop = (cropTop + dy).coerceIn(0f, bottom - 0.2f)
                                                    cropWidth = right - cropLeft
                                                    cropHeight = bottom - cropTop
                                                }
                                                1 -> {
                                                    val bottom = cropTop + cropHeight
                                                    cropWidth = (cropWidth + dx).coerceIn(0.2f, 1f - cropLeft)
                                                    cropTop = (cropTop + dy).coerceIn(0f, bottom - 0.2f)
                                                    cropHeight = bottom - cropTop
                                                }
                                                2 -> {
                                                    val right = cropLeft + cropWidth
                                                    cropLeft = (cropLeft + dx).coerceIn(0f, right - 0.2f)
                                                    cropWidth = right - cropLeft
                                                    cropHeight = (cropHeight + dy).coerceIn(0.2f, 1f - cropTop)
                                                }
                                                3 -> {
                                                    cropWidth = (cropWidth + dx).coerceIn(0.2f, 1f - cropLeft)
                                                    cropHeight = (cropHeight + dy).coerceIn(0.2f, 1f - cropTop)
                                                }
                                                else -> {
                                                    cropLeft = (cropLeft + dx).coerceIn(0f, 1f - cropWidth)
                                                    cropTop = (cropTop + dy).coerceIn(0f, 1f - cropHeight)
                                                }
                                            }
                                        }
                                    )
                                }
                            ) {
                                if (perspectiveEnabled) {
                                    val pts = plateCorners.map { Offset(it.x * size.width, it.y * size.height) }
                                    val platePath = Path().apply { moveTo(pts[0].x, pts[0].y); pts.drop(1).forEach { lineTo(it.x, it.y) }; close() }
                                    drawPath(platePath, Color(0xAA00A6FF), style = Stroke(width = 4.dp.toPx()))
                                    pts.forEachIndexed { index, pt ->
                                        drawCircle(Color.White, radius = 13.dp.toPx(), center = pt)
                                        drawCircle(Color(0xFF0077CC), radius = 11.dp.toPx(), center = pt, style = Stroke(width = 3.dp.toPx()))
                                    }
                                }
                                if (!perspectiveEnabled) {
                                    val left = cropLeft * size.width
                                    val top = cropTop * size.height
                                    val right = (cropLeft + cropWidth) * size.width
                                    val bottom = (cropTop + cropHeight) * size.height
                                    drawRect(Color(0xAA00C853), topLeft = Offset(left, top), size = androidx.compose.ui.geometry.Size(right - left, bottom - top), style = Stroke(width = 3.dp.toPx()))
                                    val corners = listOf(Offset(left, top), Offset(right, top), Offset(left, bottom), Offset(right, bottom))
                                    corners.forEach { drawCircle(Color.White, radius = 8.dp.toPx(), center = it); drawCircle(Color(0xFF00A843), radius = 8.dp.toPx(), center = it, style = Stroke(width = 2.dp.toPx())) }
                                }
                            }
                        }
                    }
                }
            }
        }
        if (cropPreview != null) item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text("Podgląd obszaru przekazywanego do OCR i porównania dHash", style = MaterialTheme.typography.labelLarge)
                    Image(bitmap = cropPreview.asImageBitmap(), contentDescription = "Podgląd wykadrowanego fragmentu", modifier = Modifier.fillMaxWidth().heightIn(max = 220.dp))
                    suggestedCrop?.let { suggestion ->
                        Text("OCR wykrył skupisko tekstu. To propozycja kadru, nie potwierdzenie wykrycia tabliczki.", style = MaterialTheme.typography.bodySmall)
                        OutlinedButton(
                            enabled = !processing,
                            onClick = {
                                cropLeft = suggestion.left.coerceIn(0f, 0.8f)
                                cropTop = suggestion.top.coerceIn(0f, 0.8f)
                                cropWidth = suggestion.width.coerceIn(0.2f, 1f - cropLeft)
                                cropHeight = suggestion.height.coerceIn(0.2f, 1f - cropTop)
                                regionType = "Obszar tekstu – propozycja OCR"
                            },
                            modifier = Modifier.fillMaxWidth()
                        ) { Text("Użyj proponowanego obszaru tekstu") }
                        suggestedPlateCorners?.let { proposedCorners ->
                            OutlinedButton(
                                enabled = !processing,
                                onClick = {
                                    plateCorners = proposedCorners
                                    perspectiveEnabled = true
                                    regionType = "Wstępne narożniki z obszaru OCR – do ręcznej korekty"
                                },
                                modifier = Modifier.fillMaxWidth()
                            ) { Text("Ustaw wstępne narożniki z OCR i sprawdź ręcznie") }
                            Text("To prostokątna propozycja oparta na granicach wykrytego tekstu, a nie automatyczne wykrycie krawędzi tabliczki. Przed ponownym OCR popraw położenie każdego narożnika.", style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }
            }
        }
        if (processing) item { LinearProgressIndicator(Modifier.fillMaxWidth()) }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("1. Kody QR i kreskowe", style = MaterialTheme.typography.titleMedium)
                    Text(barcodeStatus, style = MaterialTheme.typography.bodySmall)
                    barcodeResults.forEach { (format, value) ->
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            Column(Modifier.weight(1f)) {
                                Text(format, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.secondary)
                                Text(value, style = MaterialTheme.typography.bodyMedium)
                            }
                            TextButton(onClick = { catalogSearch = value }) { Text("Szukaj w katalogu") }
                        }
                    }
                    Text("2. Tabliczka znamionowa – OCR", style = MaterialTheme.typography.titleMedium)
                    Text(ocrStatus, style = MaterialTheme.typography.bodySmall)
                    if (ocrText.isNotBlank()) {
                        Text("Odczytany tekst", style = MaterialTheme.typography.labelLarge)
                        Text(ocrText.take(1800), style = MaterialTheme.typography.bodySmall)
                    }
                    if (ocrText.isNotBlank()) {
                        HorizontalDivider()
                        Text("Pola odczytane z tabliczki – sprawdź i popraw ręcznie", style = MaterialTheme.typography.titleSmall)
                        OutlinedTextField(ocrManufacturer, { ocrManufacturer = it }, modifier = Modifier.fillMaxWidth(), label = { Text("Producent – sugestia OCR") }, singleLine = true)
                        OutlinedTextField(ocrModel, { ocrModel = it }, modifier = Modifier.fillMaxWidth(), label = { Text("Model – sugestia z katalogu") }, singleLine = true)
                        OutlinedTextField(ocrSerialNumber, { ocrSerialNumber = it }, modifier = Modifier.fillMaxWidth(), label = { Text("Numer seryjny – sugestia OCR") }, singleLine = true)
                        OutlinedTextField(ocrElectricalRating, { ocrElectricalRating = it }, modifier = Modifier.fillMaxWidth(), label = { Text("Parametry elektryczne – sugestia OCR") }, singleLine = true)
                        Text("Puste pole oznacza brak bezpiecznej sugestii. Aplikacja nie dopisuje brakujących danych i nie traktuje odczytu jako potwierdzenia wariantu.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.secondary)
                    }
                    if (ocrMatches.isNotEmpty()) {
                        Text("Kandydaci na podstawie OCR (model lub producent) — wybór wymaga potwierdzenia na tabliczce", style = MaterialTheme.typography.titleSmall)
                        ocrMatches.take(8).forEach { machine ->
                            TextButton(onClick = { onSelectMachine(machine) }) { Text("${machine.brand} ${machine.model}") }
                        }
                    }
                }
            }
        }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text("3. Wygląd maszyny – analiza obrazu", style = MaterialTheme.typography.titleMedium)
                    Text(labelStatus, style = MaterialTheme.typography.bodySmall)
                    if (labels.isNotEmpty()) Text("Wykryte wskazówki: ${labels.joinToString(", ")}", style = MaterialTheme.typography.bodySmall)
                    if (visualGroups.isNotEmpty()) {
                        Text("Sugerowane grupy katalogowe: ${visualGroups.joinToString(", ")}", style = MaterialTheme.typography.bodyMedium)
                        visualMatches.forEach { machine ->
                            TextButton(onClick = { onSelectMachine(machine) }) { Text("${machine.brand} ${machine.model} • ${machine.productGroup}") }
                        }
                    }
                    OutlinedButton(
                        enabled = !onlineImageLoading,
                        modifier = Modifier.fillMaxWidth(),
                        onClick = {
                            val query = listOf(ocrManufacturer, ocrModel).filter { it.isNotBlank() }.joinToString(" ")
                                .ifBlank {
                                    val firstCandidate = ocrMatches.firstOrNull()
                                    if (firstCandidate != null) "${firstCandidate.brand} ${firstCandidate.model}"
                                    else if (visualGroups.isNotEmpty()) "TASKI ${visualGroups.first()} cleaning machine"
                                    else "commercial floor scrubber cleaning machine"
                                }
                            onlineImageLoading = true
                            onlineImageStatus = "Wyszukiwanie zdjęć referencyjnych: $query"
                            scope.launch {
                                try {
                                    onlineImages = searchOnlineMachineImages(query)
                                    onlineImageStatus = if (onlineImages.isEmpty()) "Nie znaleziono zdjęć. Spróbuj wpisać producenta lub model w polach OCR." else "Znaleziono ${onlineImages.size} zdjęć. To materiały porównawcze, nie potwierdzenie modelu."
                                } catch (e: Exception) {
                                    onlineImageStatus = "Nie udało się pobrać zdjęć: ${e.message ?: "brak połączenia"}. Analiza lokalna nadal działa."
                                } finally { onlineImageLoading = false }
                            }
                        }
                    ) { Text(if (onlineImageLoading) "Wyszukiwanie…" else "Wyszukaj zdjęcia referencyjne w internecie") }
                    Text(onlineImageStatus, style = MaterialTheme.typography.bodySmall)
                    OutlinedTextField(
                        value = onlineReferenceTarget,
                        onValueChange = { onlineReferenceTarget = it },
                        modifier = Modifier.fillMaxWidth(),
                        label = { Text("Potwierdzony model dla zdjęcia referencyjnego") },
                        supportingText = { Text("Wpisz dokładnie producenta i model z katalogu, np. TASKI swingo 455.") },
                        singleLine = true
                    )
                    val bulkTargetMachine = machineCatalog.firstOrNull {
                        "${it.brand} ${it.model}".equals(onlineReferenceTarget.trim(), ignoreCase = true)
                    }
                    val reusableOnlineImages = onlineImages.filter { isReusableCommonsLicense(it.license) }.take(12)
                    Button(
                        enabled = bulkTargetMachine != null && reusableOnlineImages.isNotEmpty() && !onlineBulkSaving,
                        modifier = Modifier.fillMaxWidth(),
                        onClick = {
                            val selected = bulkTargetMachine ?: return@Button
                            onlineBulkSaving = true
                            scope.launch {
                                var saved = 0
                                var failed = 0
                                val directory = File(context.filesDir, "machine-reference-online").apply { mkdirs() }
                                reusableOnlineImages.forEach { image ->
                                    val target = File(directory, "${UUID.randomUUID()}.jpg")
                                    try {
                                        val hash = saveOnlineMachineReference(image.thumbnailUrl, target)
                                        val angle = inferReferenceViewFromTitle(image.title).let {
                                            if (it == "Widok ogólny") referenceView else it
                                        }
                                        dao.insertMachineImageReference(
                                            MachineImageReferenceEntity(
                                                UUID.randomUUID().toString(),
                                                "${selected.brand.lowercase()}|${selected.model.lowercase()}",
                                                target.absolutePath, "REFERENCE", visualFeatureTokensFromFile(target), "",
                                                "Referencja online: ${image.title} • Wikimedia Commons • licencja: ${image.license} • autor: ${image.artist} • ${image.pageUrl}",
                                                viewAngle = angle, visualHash = hash
                                            )
                                        )
                                        saved++
                                    } catch (_: Exception) { target.delete(); failed++ }
                                }
                                statusMessage = "Zapisano $saved zdjęć porównawczych dla ${selected.brand} ${selected.model}." +
                                    if (failed > 0) " Nie udało się pobrać: $failed." else ""
                                onlineImageStatus = statusMessage
                                onlineBulkSaving = false
                            }
                        }
                    ) {
                        Text(if (onlineBulkSaving) "Pobieranie zdjęć…" else "Zapisz pakiet zdjęć porównawczych (${reusableOnlineImages.size})")
                    }
                    Text("Pobierane są tylko obrazy z rozpoznaną licencją CC lub domeną publiczną; autor, licencja i źródło są zachowywane.", style = MaterialTheme.typography.bodySmall)
                    onlineImages.forEach { image ->
                        Column(Modifier.fillMaxWidth().clickable {
                            runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(image.pageUrl))) }
                        }.padding(vertical = 4.dp)) {
                            AsyncImage(
                                model = image.thumbnailUrl,
                                contentDescription = image.title,
                                modifier = Modifier.fillMaxWidth().heightIn(max = 190.dp),
                                contentScale = ContentScale.Fit
                            )
                            Text(image.title.removePrefix("File:"), style = MaterialTheme.typography.bodyMedium)
                            Text("Źródło: Wikimedia Commons${if (image.license.isNotBlank()) " • Licencja: ${image.license}" else " • sprawdź licencję na stronie źródłowej"}", style = MaterialTheme.typography.bodySmall)
                            if (image.artist.isNotBlank()) Text("Autor: ${image.artist.take(180)}", style = MaterialTheme.typography.bodySmall)
                            Text("Otwórz stronę zdjęcia", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
                            val selectedReferenceMachine = machineCatalog.firstOrNull {
                                "${it.brand} ${it.model}".equals(onlineReferenceTarget.trim(), ignoreCase = true)
                            }
                            OutlinedButton(
                                enabled = selectedReferenceMachine != null && !onlineImageLoading && isReusableCommonsLicense(image.license),
                                modifier = Modifier.fillMaxWidth(),
                                onClick = {
                                    val selected = selectedReferenceMachine ?: return@OutlinedButton
                                    scope.launch {
                                        try {
                                            val directory = File(context.filesDir, "machine-reference-online").apply { mkdirs() }
                                            val target = File(directory, "${UUID.randomUUID()}.jpg")
                                            val hash = saveOnlineMachineReference(image.thumbnailUrl, target)
                                            dao.insertMachineImageReference(
                                                MachineImageReferenceEntity(
                                                    UUID.randomUUID().toString(),
                                                    "${selected.brand.lowercase()}|${selected.model.lowercase()}",
                                                    target.absolutePath,
                                                    "REFERENCE",
                                                    visualFeatureTokensFromFile(target),
                                                    "",
                                                    "Referencja online: ${image.title} • Wikimedia Commons • licencja: ${image.license} • autor: ${image.artist} • ${image.pageUrl}",
                                                    viewAngle = "Widok ogólny",
                                                    visualHash = hash
                                                )
                                            )
                                            statusMessage = "Zapisano zdjęcie internetowe jako referencję ${selected.brand} ${selected.model}. Będzie używane w kolejnych porównaniach lokalnych."
                                        } catch (e: Exception) {
                                            statusMessage = "Nie udało się zapisać zdjęcia referencyjnego: ${e.message ?: "błąd pobierania"}"
                                        }
                                    }
                                }
                            ) { Text(if (isReusableCommonsLicense(image.license)) "Zapisz jako referencję dla wybranego modelu" else "Licencja niepotwierdzona – pobieranie wyłączone") }
                        }
                        HorizontalDivider()
                    }
                }
            }
        }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("3. Własna baza zdjęć referencyjnych", style = MaterialTheme.typography.titleMedium)
                    Text("Zapisuj zdjęcia przypisane do potwierdzonego modelu i oznaczaj kąt ujęcia. Przy kolejnych skanach porównywany jest 64-bitowy odcisk obrazu oraz etykiety ML Kit dla tego samego kąta lub widoku ogólnego. To wskaźnik podobieństwa, nie rozpoznawanie modelu ani dowód zgodności.", style = MaterialTheme.typography.bodySmall)
                    OutlinedTextField(referenceMachineSearch, { referenceMachineSearch = it }, modifier = Modifier.fillMaxWidth(), label = { Text("Przypisz zdjęcie do producenta i modelu") }, singleLine = true)
                    referenceCandidates.forEach { candidate ->
                        TextButton(onClick = { referenceMachineSearch = "${candidate.brand} ${candidate.model}" }) { Text("${candidate.brand} ${candidate.model}") }
                    }
                    Button(enabled = photoUri != null && !processing && machineCatalog.any { "${it.brand} ${it.model}".equals(referenceMachineSearch.trim(), true) }, onClick = {
                        val selected = machineCatalog.first { "${it.brand} ${it.model}".equals(referenceMachineSearch.trim(), true) }
                        val sourceUri = photoUri
                        if (sourceUri != null) scope.launch {
                            try {
                                val directory = File(context.filesDir, "machine-reference").apply { mkdirs() }
                                val target = File(directory, "${UUID.randomUUID()}.jpg")
                                context.contentResolver.openInputStream(sourceUri)?.use { input -> target.outputStream().use { output -> input.copyTo(output) } } ?: error("Nie można odczytać zdjęcia.")
                                val id = UUID.randomUUID().toString()
                                dao.insertMachineImageReference(MachineImageReferenceEntity(id, "${selected.brand.lowercase()}|${selected.model.lowercase()}", target.absolutePath, "REFERENCE", (labels.map { it.substringBefore(" (") } + currentVisualFeatures.split("|")).joinToString("|"), ocrText, "Zdjęcie referencyjne • obszar: $regionType", viewAngle = analyzedView, visualHash = currentVisualHash))
                                statusMessage = "Zdjęcie zapisano jako materiał referencyjny: ${selected.brand} ${selected.model}."
                            } catch (e: Exception) { statusMessage = "Nie udało się zapisać zdjęcia: ${e.message ?: "błąd pliku"}" }
                        }
                    }, modifier = Modifier.fillMaxWidth()) { Icon(Icons.Default.Collections, null); Spacer(Modifier.width(6.dp)); Text("Zapisz zdjęcie jako referencyjne") }
                    OutlinedButton(enabled = photoUri != null && !processing, onClick = {
                        val sourceUri = photoUri
                        if (sourceUri != null) scope.launch {
                            try {
                                val directory = File(context.filesDir, "machine-identification-history").apply { mkdirs() }
                                val target = File(directory, "${UUID.randomUUID()}.jpg")
                                context.contentResolver.openInputStream(sourceUri)?.use { input -> target.outputStream().use { output -> input.copyTo(output) } } ?: error("Nie można odczytać zdjęcia.")
                                // OCR candidates are suggestions only. Do not bind a history record
                                // to the first ranked model until a person confirms the identity.
                                val machineId = "UNASSIGNED"
                                dao.insertMachineImageReference(MachineImageReferenceEntity(UUID.randomUUID().toString(), machineId, target.absolutePath, "HISTORY", (labels.map { it.substringBefore(" (") } + currentVisualFeatures.split("|")).joinToString("|"), ocrText, "Historia analizy • obszar: $regionType – model niepotwierdzony ręcznie", viewAngle = analyzedView, visualHash = currentVisualHash))
                                statusMessage = "Zapisano zdjęcie i wynik w historii identyfikacji."
                            } catch (e: Exception) { statusMessage = "Nie udało się zapisać historii: ${e.message ?: "błąd pliku"}" }
                        }
                    }, modifier = Modifier.fillMaxWidth()) { Icon(Icons.Default.History, null); Spacer(Modifier.width(6.dp)); Text("Zapisz skan w historii") }
                    val historyItems = savedImages.filter { it.imageType == "HISTORY" }
                    Text("Historia skanów: ${historyItems.size}", style = MaterialTheme.typography.labelLarge)
                    historyItems.take(6).forEach { entry ->
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                            Text("${java.text.DateFormat.getDateTimeInstance().format(java.util.Date(entry.createdAt))} • ${entry.ocrText.replace('\n', ' ').take(55)}", modifier = Modifier.weight(1f), style = MaterialTheme.typography.bodySmall)
                            TextButton(onClick = { scope.launch { File(entry.filePath).delete(); dao.deleteMachineImageReference(entry.imageId); statusMessage = "Usunięto wpis historii." } }) { Text("Usuń") }
                        }
                    }
                    Text("Zdjęcia referencyjne: ${referencePhotos.size}", style = MaterialTheme.typography.labelLarge)
                    val viewCounts = referencePhotos.groupingBy { it.viewAngle }.eachCount()
                    Text(
                        "Pokrycie ujęć: " + listOf("Widok ogólny", "Przód", "Tył", "Lewy bok", "Prawy bok", "Panel sterowania", "Głowica szczotek", "Belka ssąca", "Tabliczka znamionowa", "Komora akumulatorów", "Zespół napędowy", "Silnik szczotki", "Silnik ssący", "Koło / układ jezdny", "Zbiorniki", "Filtracja", "Instalacja elektryczna", "Ładowarka", "Osłony i obudowa")
                            .joinToString(" • ") { angle -> "$angle: ${viewCounts[angle] ?: 0}" },
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.secondary
                    )
                    if (referenceSimilarity.isNotEmpty()) {
                        Text(
                            if (exactViewReferences.isNotEmpty()) "Porównanie: dokładne ujęcie '$analyzedView'"
                            else "Brak dokładnego ujęcia '$analyzedView' – użyto referencji ogólnych",
                            style = MaterialTheme.typography.labelLarge
                        )
                        referenceSimilarity.forEach { match ->
                            Text("${match.machine.brand} ${match.machine.model} • obraz: ${match.visualSimilarity?.let { "$it%" } ?: "brak"} • etykiety: ${match.labelSimilarity?.let { "$it%" } ?: "brak"} • pewność dopasowania: ${match.combinedSimilarity}% (${if (match.combinedSimilarity >= 80) "wysoka" else if (match.combinedSimilarity >= 60) "średnia" else "niska"})", style = MaterialTheme.typography.bodySmall)
                            TextButton(onClick = { onSelectMachine(match.machine) }) { Text("Otwórz kartę maszyny") }
                        }
                    } else if ((labelTokens.isNotEmpty() || currentVisualHash.isNotBlank()) && referencePhotos.isNotEmpty()) {
                        Text("Nie znaleziono wiarygodnego dopasowania. Niski wynik podobieństwa nie jest prezentowany jako rozpoznany model.", style = MaterialTheme.typography.bodySmall)
                    }
                    referencePhotos.take(8).forEach { photo ->
                        val linked = machineCatalog.firstOrNull { "${it.brand.lowercase()}|${it.model.lowercase()}" == photo.machineId }
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                            Text("${linked?.brand.orEmpty()} ${linked?.model.orEmpty()} • ${photo.viewAngle} • ${photo.labelsText.take(48)}", modifier = Modifier.weight(1f), style = MaterialTheme.typography.bodySmall)
                            TextButton(onClick = { scope.launch { File(photo.filePath).delete(); dao.deleteMachineImageReference(photo.imageId); statusMessage = "Usunięto zdjęcie referencyjne." } }) { Text("Usuń") }
                        }
                    }
                }
            }
        }
        item {
            Text("Porównaj ręcznie z katalogiem", style = MaterialTheme.typography.titleMedium)
            OutlinedTextField(catalogSearch, { catalogSearch = it }, Modifier.fillMaxWidth(), label = { Text("Producent, model, numer części lub opis") }, leadingIcon = { Icon(Icons.Default.Search, null) }, singleLine = true)
        }
        items(manualMatches) { machine ->
            Card(Modifier.fillMaxWidth().clickable { onSelectMachine(machine) }) {
                ListItem(headlineContent = { Text("${machine.brand} ${machine.model}") }, supportingContent = { Text("${machine.productGroup} • ${machine.type}") }, trailingContent = { Icon(Icons.Default.ChevronRight, null) })
            }
        }
        items(manualPartMatches) { part ->
            Card(Modifier.fillMaxWidth()) {
                ListItem(
                    headlineContent = { Text("${part.brand} ${part.number} • ${part.name}") },
                    supportingContent = { Text("${part.model} • ${part.category} • ${part.assembly}") }
                )
            }
        }
        if (manualMatches.isEmpty() && manualPartMatches.isEmpty() && catalogSearch.isNotBlank()) item { Text("Nie znaleziono pasującego wpisu. Sprawdź oznaczenie lub dodaj rekord w module Zarządzaj.", style = MaterialTheme.typography.bodySmall) }
        item { Text("Ważne: rozpoznawanie obrazu i OCR generują podpowiedzi. Sprawdź model, numer seryjny i wariant na oryginalnej tabliczce. Nie zamawiaj części wyłącznie na podstawie wyniku rozpoznawania.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error) }
        item { Text("Prywatność: analiza ML Kit działa na urządzeniu. Zdjęcia pozostają w prywatnym katalogu aplikacji tylko wtedy, gdy ręcznie zapiszesz je w historii lub bazie referencyjnej; nie są wysyłane na serwer AML CleanTech i nie są dołączane do kopii JSON/CSV.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.secondary) }
    }
    }
}

@Composable
private fun MachineEditorDialog(machine: Machine, onDismiss: () -> Unit, onSave: (Machine) -> Unit) {
    var brand by remember(machine) { mutableStateOf(machine.brand) }
    var model by remember(machine) { mutableStateOf(machine.model) }
    var type by remember(machine) { mutableStateOf(machine.type) }
    var group by remember(machine) { mutableStateOf(machine.productGroup) }
    var note by remember(machine) { mutableStateOf(machine.note) }
    var variant by remember(machine) { mutableStateOf(machine.variant) }
    var specs by remember(machine) { mutableStateOf(machine.specs.joinToString("\n")) }
    var status by remember(machine) { mutableStateOf(machine.dataStatus) }
    var serialFrom by remember(machine) { mutableStateOf(machine.serialNumberFrom) }
    var serialTo by remember(machine) { mutableStateOf(machine.serialNumberTo) }
    AlertDialog(onDismissRequest = onDismiss, title = { Text(if (machine.model.isBlank()) "Nowa maszyna" else "Edycja maszyny") }, text = {
        LazyColumn(verticalArrangement = Arrangement.spacedBy(6.dp), modifier = Modifier.heightIn(max = 520.dp)) {
            item { EditorField("Producent", brand) { brand = it } }
            item { EditorField("Model", model) { model = it } }
            item { EditorField("Typ konstrukcji", type) { type = it } }
            item { EditorField("Grupa produktu", group) { group = it } }
            item { EditorField("Opis", note) { note = it } }
            item { EditorField("Wariant / wykonanie", variant) { variant = it } }
            item { EditorField("Numer seryjny od", serialFrom) { serialFrom = it } }
            item { EditorField("Numer seryjny do", serialTo) { serialTo = it } }
            item { EditorField("Parametry – każdy w osobnej linii", specs, minLines = 3) { specs = it } }
            item { EditorField("Status / źródło danych", status, minLines = 2) { status = it } }
        }
    }, confirmButton = { TextButton(enabled = brand.isNotBlank() && model.isNotBlank(), onClick = { onSave(Machine(brand.trim(), model.trim(), type.trim(), note.trim(), variant.trim(), specs.lines().filter { it.isNotBlank() }, status.trim(), group.trim().ifBlank { "Maszyny specjalistyczne" }, serialFrom.trim(), serialTo.trim())) }) { Text("Zapisz") } }, dismissButton = { TextButton(onClick = onDismiss) { Text("Anuluj") } })
}

@Composable
private fun PartEditorDialog(part: Part, onDismiss: () -> Unit, onSave: (Part) -> Unit) {
    var brand by remember(part) { mutableStateOf(part.brand) }
    var model by remember(part) { mutableStateOf(part.model) }
    var number by remember(part) { mutableStateOf(part.number) }
    var name by remember(part) { mutableStateOf(part.name) }
    var category by remember(part) { mutableStateOf(part.category) }
    var assembly by remember(part) { mutableStateOf(part.assembly) }
    var status by remember(part) { mutableStateOf(part.status) }
    var compatibility by remember(part) { mutableStateOf(part.compatibility) }
    var recordType by remember(part) { mutableStateOf(part.recordType) }
    var variant by remember(part) { mutableStateOf(part.variant) }
    var serialFrom by remember(part) { mutableStateOf(part.serialNumberFrom) }
    var serialTo by remember(part) { mutableStateOf(part.serialNumberTo) }
    var verificationSource by remember(part) { mutableStateOf(part.verificationSource) }
    AlertDialog(onDismissRequest = onDismiss, title = { Text(if (part.number.isBlank()) "Nowa część" else "Edycja części") }, text = {
        LazyColumn(verticalArrangement = Arrangement.spacedBy(6.dp), modifier = Modifier.heightIn(max = 520.dp)) {
            item { EditorField("Producent", brand) { brand = it } }
            item { EditorField("Model / modele", model) { model = it } }
            item { EditorField("Wariant maszyny", variant) { variant = it } }
            item { EditorField("Numer seryjny od", serialFrom) { serialFrom = it } }
            item { EditorField("Numer seryjny do", serialTo) { serialTo = it } }
            item { EditorField("Numer katalogowy", number) { number = it } }
            item { EditorField("Nazwa", name) { name = it } }
            item { EditorField("Kategoria", category) { category = it } }
            item { EditorField("Zespół", assembly) { assembly = it } }
            item { EditorField("Status", status) { status = it } }
            item { EditorField("Kompatybilność / uwagi", compatibility, minLines = 2) { compatibility = it } }
            item { EditorField("Typ rekordu", recordType) { recordType = it } }
            item { EditorField("Źródło potwierdzenia kompatybilności", verificationSource, minLines = 2) { verificationSource = it } }
        }
    }, confirmButton = { TextButton(enabled = brand.isNotBlank() && model.isNotBlank() && number.isNotBlank() && name.isNotBlank(), onClick = { onSave(Part(brand.trim(), model.trim(), number.trim(), name.trim(), status.trim(), category.trim(), compatibility.trim(), assembly.trim(), recordType.trim(), variant.trim(), serialFrom.trim(), serialTo.trim(), verificationSource.trim())) }) { Text("Zapisz") } }, dismissButton = { TextButton(onClick = onDismiss) { Text("Anuluj") } })
}

@Composable
private fun EditorField(label: String, value: String, minLines: Int = 1, onValueChange: (String) -> Unit) {
    OutlinedTextField(value = value, onValueChange = onValueChange, label = { Text(label) }, modifier = Modifier.fillMaxWidth(), minLines = minLines)
}

@Composable
private fun InfoPage(modifier: Modifier) {
    Column(modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("AML CleanTech by GAEL", style = MaterialTheme.typography.headlineSmall)
        Text("Wersja ALFA 3.1.0 • Room 10")
        Text("Kontakt: gael.pl@gmail.com")
        HorizontalDivider()
        Text("ALFA 3.1: karta serwisowa z historią przeglądów, napraw i wymiany części, motogodzinami, kosztami, wykonawcą, terminem kolejnego przeglądu oraz raportem PDF. ALFA 2.7: lokalne rysunki techniczne z dotykowymi znacznikami pozycji powiązanymi z relacjami części. Zdjęcia referencyjne i analiza OCR/obrazu nadal dostarczają wyłącznie sugestii, a nie potwierdzenia modelu lub kompatybilności.")
        Text("ALFA 0.9: relacyjna macierz kompatybilności wiele-do-wielu. Relacje można dodawać, edytować, filtrować i usuwać; każda przechowuje wariant, zakres seryjny, zespół techniczny, status i źródło weryfikacji.")
        Text("Katalog maszyn, części i dodane przez użytkownika schematy są przechowywane lokalnie. Schematy graficzne nie są automatycznie pobierane od producentów ani dołączane do kopii katalogu. Obsługa wielostronicowych PDF, synchronizacja cen i stanów oraz aktywne zamówienia wymagają kolejnych etapów.")
        Text("Przed zamówieniem części należy potwierdzić numer katalogowy, wariant urządzenia i numer seryjny u producenta lub dostawcy.", style = MaterialTheme.typography.bodySmall)
    }
}
