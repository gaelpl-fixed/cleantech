from pathlib import Path
import re, sys

root = Path(sys.argv[1])
main = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text()

marker = "private data class OfficialNumaticDiagram("
if "private data class OnlineVisualCandidate(" not in source:
    if marker not in source:
        raise SystemExit("Online image model insertion point missing")
    source = source.replace(marker, """private data class OnlineVisualCandidate(
    val title: String,
    val pageUrl: String,
    val license: String,
    val similarity: Int
)

""" + marker, 1)

state = "    var onlineImages by remember { mutableStateOf<List<OnlineMachineImage>>(emptyList()) }"
if "var onlineVisualCandidates by remember" not in source:
    if state not in source:
        raise SystemExit("Online image state missing")
    source = source.replace(state, state + '\n    var onlineVisualCandidates by remember { mutableStateOf<List<OnlineVisualCandidate>>(emptyList()) }', 1)

old = """                onlineImages = searchOnlineMachineImagesMulti(queries)
                onlineImageStatus = if (onlineImages.isEmpty())
                    "Nie znaleziono publicznych zdjęć referencyjnych. Możesz użyć wyszukiwania ręcznego."
                else "Automatycznie pobrano ${onlineImages.size} zdjęć porównawczych z Wikimedia Commons. Wyniki są wskazówkami, nie potwierdzeniem modelu.""""
new = """                onlineImages = searchOnlineMachineImagesMulti(queries)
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
                            // A failed remote image must not block local OCR or catalog matching.
                        } finally { temp.delete() }
                    }
                    onlineVisualCandidates = ranked.sortedByDescending { it.similarity }.take(5)
                }
                onlineImageStatus = if (onlineImages.isEmpty())
                    "Nie znaleziono publicznych zdjęć referencyjnych. Możesz użyć wyszukiwania ręcznego."
                else if (onlineVisualCandidates.isEmpty())
                    "Znaleziono ${onlineImages.size} zdjęć. Brak licencjonowanych obrazów z deskryptorem do porównania; nie potwierdzono modelu."
                else "Porównano zdjęcie z ${onlineVisualCandidates.size} legalnie używalnymi materiałami. Ranking jest heurystyczną podpowiedzią, nie identyfikacją modelu.""""
if old not in source:
    raise SystemExit("Online search effect block not found")
source = source.replace(old, new, 1)

old = """        onlineImages = emptyList()
        analyzedView = referenceView"""
new = """        onlineImages = emptyList()
        onlineVisualCandidates = emptyList()
        analyzedView = referenceView"""
if old not in source:
    raise SystemExit("Analyze reset block missing")
source = source.replace(old, new, 1)

old = """                        if(visualGroups.isNotEmpty()) Text("Rodzina: " + visualGroups.joinToString(", "))"""
new = """                        if(visualGroups.isNotEmpty()) Text("Rodzina: " + visualGroups.joinToString(", "))
                        if(onlineVisualCandidates.isNotEmpty()) {
                            Text("Podobne zdjęcia online — kandydaci do sprawdzenia", style=MaterialTheme.typography.titleSmall)
                            onlineVisualCandidates.forEach { candidate ->
                                Text("${candidate.title.removePrefix("File:")} • podobieństwo obrazu: ${candidate.similarity}% • ${candidate.license}", style=MaterialTheme.typography.bodySmall)
                            }
                            Text("Wynik porównuje kolory i układ krawędzi. Nie potwierdza producenta ani modelu; sprawdź źródło zdjęcia i oznaczenie maszyny.", style=MaterialTheme.typography.bodySmall)
                        }"""
if old not in source:
    raise SystemExit("Simple result insertion point missing")
source = source.replace(old, new, 1)
main.write_text(source)

build = root / "app/build.gradle.kts"
config = build.read_text()
config, c1 = re.subn(r"versionCode\\s*=\\s*\\d+", "versionCode = 52", config, count=1)
config, c2 = re.subn(r'versionName\\s*=\\s*"[^"]+"', 'versionName = "3.21.0-alpha"', config, count=1)
if c1 != 1 or c2 != 1:
    config, c1 = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 52", config, count=1)
    config, c2 = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.21.0-alpha"', config, count=1)
if c1 != 1 or c2 != 1:
    raise SystemExit("Could not update app version")
build.write_text(config)
print("Applied ALFA 3.21 online visual candidate ranking")
