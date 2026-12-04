from pathlib import Path
import re, sys
root = Path(sys.argv[1])
main = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")
def rep(old, new, label):
    global source
    if old not in source:
        raise SystemExit("Missing insertion point: " + label)
    source = source.replace(old, new, 1)
rep("import androidx.compose.ui.text.AnnotatedString\n",
    "import androidx.compose.ui.text.AnnotatedString\nimport androidx.compose.ui.text.input.PasswordVisualTransformation\n", "password import")
anchor = '''private data class OnlineMachineImage(
    val title: String,
    val thumbnailUrl: String,
    val pageUrl: String,
    val license: String,
    val artist: String
)
'''
helper = r'''
private data class GoogleWebDetectionResult(
    val bestGuessLabels: List<String>,
    val webEntities: List<String>,
    val similarImageUrls: List<String>,
    val matchingPages: List<Pair<String, String>>
)

/** Google Cloud Vision WEB_DETECTION: sends the selected photo only after explicit user consent. */
private suspend fun searchGoogleVisionWeb(bitmap: Bitmap, apiKey: String): GoogleWebDetectionResult = withContext(Dispatchers.IO) {
    require(apiKey.isNotBlank()) { "Wklej klucz Google Cloud Vision API." }
    val maxDimension = maxOf(bitmap.width, bitmap.height)
    val scale = minOf(1f, 1600f / maxDimension.toFloat())
    val requestBitmap = if (scale < 1f) Bitmap.createScaledBitmap(bitmap,
        (bitmap.width * scale).toInt().coerceAtLeast(1),
        (bitmap.height * scale).toInt().coerceAtLeast(1), true) else bitmap
    try {
        val imageBytes = java.io.ByteArrayOutputStream().use { output ->
            check(requestBitmap.compress(Bitmap.CompressFormat.JPEG, 82, output)) { "Nie udało się przygotować zdjęcia." }
            output.toByteArray()
        }
        require(imageBytes.size <= 8 * 1024 * 1024) { "Zdjęcie po kompresji przekracza limit 8 MB." }
        val encoded = android.util.Base64.encodeToString(imageBytes, android.util.Base64.NO_WRAP)
        val feature = JSONObject().put("type", "WEB_DETECTION").put("maxResults", 10)
        val request = JSONObject().put("requests", org.json.JSONArray().put(
            JSONObject().put("image", JSONObject().put("content", encoded))
                .put("features", org.json.JSONArray().put(feature))))
        val endpoint = "https://vision.googleapis.com/v1/images:annotate?key=" + URLEncoder.encode(apiKey, "UTF-8")
        val connection = (URL(endpoint).openConnection() as HttpURLConnection).apply {
            requestMethod = "POST"; connectTimeout = 20000; readTimeout = 30000; doOutput = true
            setRequestProperty("Content-Type", "application/json; charset=utf-8")
        }
        try {
            connection.outputStream.use { it.write(request.toString().toByteArray(Charsets.UTF_8)) }
            val code = connection.responseCode
            val stream = if (code in 200..299) connection.inputStream else connection.errorStream
            val body = stream?.bufferedReader(Charsets.UTF_8)?.use { it.readText() }.orEmpty()
            val rootJson = runCatching { JSONObject(body) }.getOrElse { JSONObject() }
            if (code !in 200..299) {
                val message = rootJson.optJSONObject("error")?.optString("message").orEmpty()
                throw IllegalStateException(if (message.isNotBlank()) message else "Google Vision zwrócił HTTP " + code)
            }
            val annotation = rootJson.optJSONArray("responses")?.optJSONObject(0)
                ?: throw IllegalStateException("Google Vision nie zwrócił wyników.")
            annotation.optJSONObject("error")?.let { throw IllegalStateException(it.optString("message", "Błąd Google Vision.")) }
            val detection = annotation.optJSONObject("webDetection") ?: JSONObject()
            fun readStrings(arrayName: String, fieldName: String): List<String> {
                val array = detection.optJSONArray(arrayName) ?: return emptyList()
                return (0 until array.length()).mapNotNull { i ->
                    array.optJSONObject(i)?.optString(fieldName)?.trim()?.takeIf { it.isNotBlank() }
                }.distinct().take(12)
            }
            val pagesArray = detection.optJSONArray("pagesWithMatchingImages")
            val pages = (0 until (pagesArray?.length() ?: 0)).mapNotNull { i ->
                val item = pagesArray?.optJSONObject(i) ?: return@mapNotNull null
                val url = item.optString("url", "")
                val title = item.optString("pageTitle", "Strona ze zbliżonym zdjęciem").ifBlank { "Strona ze zbliżonym zdjęciem" }
                if (url.startsWith("https://")) title to url else null
            }.distinctBy { it.second }.take(8)
            GoogleWebDetectionResult(
                readStrings("bestGuessLabels", "label"),
                readStrings("webEntities", "description"),
                readStrings("visuallySimilarImages", "url").filter { it.startsWith("https://") }.take(8),
                pages
            )
        } finally { connection.disconnect() }
    } finally { if (requestBitmap !== bitmap && !requestBitmap.isRecycled) requestBitmap.recycle() }
}
'''
rep(anchor, anchor + helper, "Google Vision client")
rep('''    var onlineReferenceTarget by remember { mutableStateOf("") }
    var catalogSearch by remember { mutableStateOf("") }
''', '''    var onlineReferenceTarget by remember { mutableStateOf("") }
    var googleVisionApiKey by remember { mutableStateOf("") }
    var googleVisionConsent by remember { mutableStateOf(false) }
    var googleVisionLoading by remember { mutableStateOf(false) }
    var googleVisionStatus by remember { mutableStateOf("Wyszukiwanie wizualne Google wymaga własnego klucza Cloud Vision API.") }
    var googleVisionResult by remember { mutableStateOf<GoogleWebDetectionResult?>(null) }
    var catalogSearch by remember { mutableStateOf("") }
''', "Google Vision state")
rep('''    fun analyze(uri: Uri) {
        photoUri = uri
        analyzedView = referenceView
''', '''    fun analyze(uri: Uri) {
        photoUri = uri
        googleVisionConsent = false
        googleVisionResult = null
        googleVisionStatus = "Nowe zdjęcie wybrane. Wyszukiwanie internetowe wymaga ponownego potwierdzenia zgody."
        analyzedView = referenceView
''', "reset consent")
ui_anchor = '''                    OutlinedButton(
                        enabled = !onlineImageLoading,
                        modifier = Modifier.fillMaxWidth(),
                        onClick = {
'''
ui = r'''                    HorizontalDivider()
                    Text("AI – wyszukiwanie wizualne w internecie (Google Vision)", style = MaterialTheme.typography.titleSmall)
                    Text("Web Detection porównuje zdjęcie z publicznymi zasobami internetowymi. Zwraca podobne obrazy, strony zawierające podobne zdjęcia i etykiety obiektów. To wyszukiwanie podobne do Lens, ale nie jest oficjalną aplikacją ani pełnym klonem Google Lens.", style = MaterialTheme.typography.bodySmall)
                    OutlinedTextField(
                        value = googleVisionApiKey, onValueChange = { googleVisionApiKey = it },
                        modifier = Modifier.fillMaxWidth(), label = { Text("Klucz Google Cloud Vision API") },
                        visualTransformation = PasswordVisualTransformation(), singleLine = true
                    )
                    Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                        Checkbox(checked = googleVisionConsent, onCheckedChange = { googleVisionConsent = it })
                        Text("Zgadzam się wysłać wybrane zdjęcie do Google Cloud Vision w celu wyszukania podobnych obrazów.", style = MaterialTheme.typography.bodySmall)
                    }
                    Button(
                        enabled = photoUri != null && googleVisionApiKey.isNotBlank() && googleVisionConsent && !googleVisionLoading && !processing,
                        modifier = Modifier.fillMaxWidth(),
                        onClick = {
                            val sourceUri = photoUri ?: return@Button
                            val key = googleVisionApiKey.trim()
                            googleVisionLoading = true
                            googleVisionResult = null
                            googleVisionStatus = "Przygotowywanie zdjęcia i wyszukiwanie w zasobach internetowych Google…"
                            scope.launch {
                                try {
                                    val bitmap = withContext(Dispatchers.IO) { loadIdentificationPreview(context, sourceUri) }
                                        ?: error("Nie można odczytać wybranego zdjęcia.")
                                    val result = try { searchGoogleVisionWeb(bitmap, key) } finally { if (!bitmap.isRecycled) bitmap.recycle() }
                                    googleVisionResult = result
                                    val count = result.bestGuessLabels.size + result.webEntities.size + result.similarImageUrls.size + result.matchingPages.size
                                    googleVisionStatus = if (count == 0) "Google nie znalazł użytecznych dopasowań. Spróbuj zdjęcia całej maszyny, innego kąta lub tabliczki znamionowej." else "Znaleziono: ${result.bestGuessLabels.size} etykiet, ${result.webEntities.size} encji, ${result.similarImageUrls.size} podobnych obrazów i ${result.matchingPages.size} stron. Sprawdź źródła i potwierdź model ręcznie."
                                } catch (e: Exception) {
                                    googleVisionStatus = "Wyszukiwanie Google Vision nie powiodło się: ${e.message ?: "błąd połączenia"}. Sprawdź klucz, aktywację API i rozliczenia projektu."
                                } finally { googleVisionLoading = false }
                            }
                        }
                    ) { Text(if (googleVisionLoading) "Analizowanie w Google…" else "Szukaj podobnych maszyn w internecie") }
                    Text("Prywatność: pomniejszona kopia JPEG jest wysyłana do Google dopiero po zaznaczeniu zgody i naciśnięciu przycisku. Klucz jest przechowywany tylko w pamięci tego ekranu.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.secondary)
                    Text(googleVisionStatus, style = MaterialTheme.typography.bodySmall)
                    googleVisionResult?.let { result ->
                        val webSignal = normalizeIdentificationText((result.bestGuessLabels + result.webEntities + result.matchingPages.map { it.first }).joinToString(" "))
                        val webCandidates = machineCatalog.mapNotNull { machine ->
                            val aliases = machine.model.split(Regex("[/,|()]")).map { normalizeIdentificationText(it) }.filter { it.length >= 3 }
                            val modelHit = aliases.any { containsOcrPhrase(webSignal, it) }
                            val brandHit = containsOcrPhrase(webSignal, machine.brand)
                            val score = (if (modelHit) 70 else 0) + (if (brandHit) 30 else 0)
                            if (score > 0) Triple(machine, score, modelHit) else null
                        }.sortedWith(compareByDescending<Triple<Machine, Int, Boolean>> { it.second }.thenBy { it.first.brand }.thenBy { it.first.model }).take(8)
                        if (result.bestGuessLabels.isNotEmpty()) Text("Najlepsze etykiety Google: ${result.bestGuessLabels.joinToString(", ")}", style = MaterialTheme.typography.bodyMedium)
                        if (result.webEntities.isNotEmpty()) Text("Obiekty / encje rozpoznane w sieci: ${result.webEntities.joinToString(", ")}", style = MaterialTheme.typography.bodyMedium)
                        if (webCandidates.isNotEmpty()) {
                            Text("Kandydaci z katalogu na podstawie opisów stron (nie jest to prawdopodobieństwo rozpoznania):", style = MaterialTheme.typography.labelLarge)
                            webCandidates.forEach { (machine, score, modelHit) ->
                                TextButton(onClick = { onSelectMachine(machine) }) {
                                    Text("${machine.brand} ${machine.model} • ${if (modelHit) "wzmianka o modelu w wynikach" else "wzmianka o producencie"} • sygnał ${score}/100")
                                }
                            }
                        }
                        result.similarImageUrls.forEach { imageUrl ->
                            Column(Modifier.fillMaxWidth().clickable { runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(imageUrl))) } }) {
                                AsyncImage(model = imageUrl, contentDescription = "Podobny obraz z internetu", modifier = Modifier.fillMaxWidth().heightIn(max = 170.dp), contentScale = ContentScale.Fit)
                                Text("Otwórz podobny obraz w źródle", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
                            }
                        }
                        result.matchingPages.forEach { (title, url) ->
                            TextButton(onClick = { runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) } }) { Text("${title.take(100)} – otwórz stronę") }
                        }
                    }
                    OutlinedButton(
                        enabled = !onlineImageLoading,
                        modifier = Modifier.fillMaxWidth(),
                        onClick = {
'''
ui = ui.replaceAll("${", chr(36) + "{")
rep(ui_anchor, ui, "Google Vision UI")
main.write_text(source, encoding="utf-8")
build = root / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config = re.sub(r"versionCode = \d+", "versionCode = 39", config)
config = re.sub(r'versionName = "[^"]+"', 'versionName = "3.8.0-alpha"', config)
build.write_text(config, encoding="utf-8")
print("Applied ALFA 3.8 Google Cloud Vision WEB_DETECTION integration.")
