from pathlib import Path
import re,sys
root=Path(sys.argv[1]); app=Path(sys.argv[2])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
s=main.read_text(encoding="utf-8")
anchor='''            onlineAutoSearchFor = uri.toString()
            val exact = listOf(ocrManufacturer, ocrModel).filter { it.isNotBlank() }.joinToString(" ").trim()'''
replacement='''            onlineAutoSearchFor = uri.toString()
            // An exact model hit on a nameplate is already stronger than a visual web search.
            // Do not launch network lookups/downloads for a confirmed OCR match (e.g. NUC 244NX).
            if (ocrMatches.isNotEmpty()) {
                onlineImages = emptyList()
                onlineVisualCandidates = emptyList()
                onlineImageLoading = false
                onlineImageStatus = "Odczytano model z tabliczki: ${ocrMatches.take(3).joinToString { it.brand + " " + it.model }}. Pominięto pobieranie zdjęć online."
                return@LaunchedEffect
            }
            val exact = listOf(ocrManufacturer, ocrModel).filter { it.isNotBlank() }.joinToString(" ").trim()'''
if anchor not in s: raise SystemExit("ALFA 3.44: OCR online-search anchor missing")
s=s.replace(anchor,replacement,1)
s=s.replace('''                onlineImages = searchOnlineMachineImagesMulti(queries)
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
                }''','''                onlineImages = kotlinx.coroutines.withTimeoutOrNull(35000L) {
                    searchOnlineMachineImagesMulti(queries.take(3))
                }.orEmpty()
                onlineVisualCandidates = emptyList()
                if (currentVisualFeatures.isNotBlank() && onlineImages.isNotEmpty()) {
                    val ranked = kotlinx.coroutines.withTimeoutOrNull(30000L) {
                        withContext(Dispatchers.IO) {
                            val cacheDir = File(context.cacheDir, "online-visual-candidates").apply { mkdirs() }
                            // Bound cache growth and remove abandoned files left by interrupted requests.
                            cacheDir.listFiles()?.filter { it.isFile && System.currentTimeMillis() - it.lastModified() > 24L * 60L * 60L * 1000L }?.forEach { it.delete() }
                            val matches = mutableListOf<OnlineVisualCandidate>()
                            onlineImages.filter { isReusableCommonsLicense(it.license) }.take(3).forEach { image ->
                                val temp = File(cacheDir, "${UUID.randomUUID()}.jpg")
                                try {
                                    saveOnlineMachineReference(image.thumbnailUrl, temp)
                                    val descriptor = visualFeatureTokensFromFile(temp)
                                    val score = visualFeatureSimilarity(currentVisualFeatures, descriptor)
                                    if (score != null) matches += OnlineVisualCandidate(image.title, image.pageUrl, image.license, score)
                                } catch (_: Exception) {
                                    // Failed remote images are skipped; local OCR and catalog matching continue.
                                } finally { temp.delete() }
                            }
                            matches.sortedByDescending { it.similarity }.take(3)
                        }
                    }.orEmpty()
                    onlineVisualCandidates = ranked
                }''',1)
if "withTimeoutOrNull(35000L)" not in s: raise SystemExit("ALFA 3.44: async network replacement failed")
main.write_text(s,encoding="utf-8")
build=app/"app/build.gradle.kts"
cfg=build.read_text(encoding="utf-8")
cfg,a=re.subn(r"versionCode\\s*=\\s*\\d+","versionCode = 75",cfg,count=1)
cfg,b=re.subn(r'versionName\\s*=\\s*"[^"]+"','versionName = "3.44.0-alpha"',cfg,count=1)
if a!=1 or b!=1: raise SystemExit("ALFA 3.44: failed to update app version")
build.write_text(cfg,encoding="utf-8")
print("ALFA 3.44 applied: exact OCR plate hits skip web image search; visual-web candidate downloads and feature extraction moved off main thread; max 3 queries/3 images with timeouts and stale temp-cache cleanup; app version 3.44.")
