from pathlib import Path
import re, sys
root=Path(sys.argv[1])
main=root/'app/src/main/java/pl/cleantech/app/MainActivity.kt'
s=main.read_text()
needle='\n\n/** Downloads a selected Commons thumbnail'
helper=r'''
 
/** Runs several metadata-only Commons searches and merges results without uploading the user's photo. */
private suspend fun searchOnlineMachineImagesMulti(queries: List<String>): List<OnlineMachineImage> = withContext(Dispatchers.IO) {
    val merged = linkedMapOf<String, OnlineMachineImage>()
    queries.filter { it.isNotBlank() }.distinct().take(4).forEach { query ->
        runCatching { searchOnlineMachineImages(query) }.getOrDefault(emptyList()).forEach { image ->
            merged.putIfAbsent(image.pageUrl, image)
        }
        if (merged.size >= 16) return@withContext merged.values.take(16)
    }
    merged.values.take(16).toList()
}
'''
if 'searchOnlineMachineImagesMulti' not in s:
    assert needle in s
    s=s.replace(needle,helper+needle,1)
state='    var onlineImageLoading by remember { mutableStateOf(false) }\n'
assert state in s
s=s.replace(state,state+'    var onlineAutoSearchFor by remember { mutableStateOf("") }\n',1)
needle='        photoUri = uri\n'
assert needle in s
s=s.replace(needle,needle+'        onlineAutoSearchFor = ""\n        onlineImages = emptyList()\n',1)
needle='    fun analyze(uri: Uri) {\n'
block=r'''    LaunchedEffect(photoUri, ocrDone, labelsDone) {
        val uri = photoUri
        if (uri != null && ocrDone && labelsDone && !processing && onlineAutoSearchFor != uri.toString()) {
            onlineAutoSearchFor = uri.toString()
            val exact = listOf(ocrManufacturer, ocrModel).filter { it.isNotBlank() }.joinToString(" ").trim()
            val catalogCandidate = ocrMatches.firstOrNull()?.let { "${it.brand} ${it.model}" }.orEmpty()
            val visualTerms = labels.map { it.substringBefore(" (").trim() }
                .filter { it.length >= 3 && !it.equals("machine", true) }
                .take(3).joinToString(" ")
            val queries = buildList {
                if (exact.isNotBlank()) add("$exact cleaning machine")
                if (catalogCandidate.isNotBlank()) add("$catalogCandidate floor cleaning machine")
                if (visualTerms.isNotBlank()) add("$visualTerms floor scrubber cleaning machine")
                if (isEmpty() || (exact.isBlank() && catalogCandidate.isBlank())) add("TASKI scrubber dryer floor cleaning machine")
            }.distinct().take(4)
            onlineImageLoading = true
            onlineImageStatus = "Automatyczne wyszukiwanie zdjęć porównawczych online: ${queries.first()}"
            try {
                onlineImages = searchOnlineMachineImagesMulti(queries)
                onlineImageStatus = if (onlineImages.isEmpty())
                    "Nie znaleziono publicznych zdjęć referencyjnych. Możesz użyć wyszukiwania ręcznego."
                else "Automatycznie pobrano ${onlineImages.size} zdjęć porównawczych z Wikimedia Commons. Wyniki są wskazówkami, nie potwierdzeniem modelu."
            } catch (e: Exception) {
                onlineImageStatus = "Wyszukiwanie online niedostępne: ${e.message ?: "brak połączenia"}. Analiza lokalna nadal działa."
            } finally { onlineImageLoading = false }
        }
    }

'''
assert needle in s
if 'LaunchedEffect(photoUri, ocrDone, labelsDone)' not in s:
    s=s.replace(needle,block+needle,1)
main.write_text(s)
build=root/'app/build.gradle.kts'
b=build.read_text()
b=re.sub(r'versionCode\s*=\s*\d+', 'versionCode = 43', b)
b=re.sub(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.12.0-alpha"', b)
build.write_text(b)
print('Applied ALFA 3.12 automatic multi-query online image search.')
