from pathlib import Path
import re, sys

root = Path(sys.argv[1])
main = root / "app/src/main/java/pl/cleantech/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")

imports = [
    "import androidx.compose.animation.AnimatedVisibility",
    "import androidx.compose.animation.fadeIn",
    "import androidx.compose.animation.fadeOut",
    "import androidx.compose.animation.scaleIn",
    "import androidx.compose.animation.scaleOut",
    "import androidx.compose.animation.core.LinearEasing",
    "import androidx.compose.animation.core.animateFloat",
    "import androidx.compose.animation.core.infiniteRepeatable",
    "import androidx.compose.animation.core.rememberInfiniteTransition",
    "import androidx.compose.animation.core.tween",
    "import androidx.compose.foundation.background",
    "import androidx.compose.foundation.shape.CircleShape",
    "import androidx.compose.foundation.shape.RoundedCornerShape",
    "import androidx.compose.ui.Alignment",
    "import androidx.compose.ui.graphics.Brush",
    "import androidx.compose.ui.graphics.vector.ImageVector",
    "import androidx.compose.ui.platform.isSystemInDarkTheme",
    "import androidx.compose.ui.text.font.FontWeight",
    "import androidx.compose.ui.unit.sp",
]
for item in imports:
    if item not in source:
        source = source.replace("import androidx.compose.foundation.clickable\n", "import androidx.compose.foundation.clickable\n" + item + "\n", 1)

old_theme = """    MaterialTheme {
        Scaffold(
            topBar = { TopAppBar(title = { Column { Text("AML CleanTech"); Text("by GAEL • ALFA 3.15", style = MaterialTheme.typography.labelSmall) } }) },"""
new_theme = """    val appColors = if (isSystemInDarkTheme()) {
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
            } }) },"""
if old_theme not in source:
    raise SystemExit("Could not locate main MaterialTheme/Scaffold block for ALFA 3.26")
source = source.replace(old_theme, new_theme, 1)

old_nav = """                NavigationBar {
                    listOf("Start", "Maszyny", "Części", "Serwis", "Schematy", "Skanuj", "Zarządzaj", "Dane").forEach { item ->
                        val icon = when (item) { "Start" -> Icons.Default.Home; "Maszyny" -> Icons.Default.CleaningServices; "Części" -> Icons.Default.Build; "Schematy" -> Icons.Default.AccountTree; "Serwis" -> Icons.Default.BuildCircle; "Skanuj" -> Icons.Default.CameraAlt; "Zarządzaj" -> Icons.Default.Edit; "Dane" -> Icons.Default.Folder; else -> Icons.Default.Info }
                        NavigationBarItem(selected = page == item, onClick = { page = item; search = ""; selectedPart = null; selectedMachine = null }, icon = { Icon(icon, contentDescription = item) }, label = { Text(item) })
                    }
                }"""
new_nav = """                NavigationBar(containerColor = MaterialTheme.colorScheme.surface, tonalElevation = 8.dp) {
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
                }"""
if old_nav not in source:
    raise SystemExit("Could not locate existing bottom navigation")
source = source.replace(old_nav, new_nav, 1)

branch = """                "Dane" -> CatalogDataPage(Modifier.padding(padding), dao)
                "Info" -> InfoPage(Modifier.padding(padding))"""
branch_new = """                "Dane" -> CatalogDataPage(Modifier.padding(padding), dao)
                "Więcej" -> MorePage(Modifier.padding(padding), onGo = { page = it })
                "Info" -> InfoPage(Modifier.padding(padding))"""
if branch not in source:
    raise SystemExit("Could not locate page routing insertion point")
source = source.replace(branch, branch_new, 1)

home_start = source.index("@Composable\nprivate fun HomePage(")
home_end = source.index("\n@OptIn(ExperimentalMaterial3Api::class)\n@Composable\nprivate fun MachinesPage", home_start)
home_replacement = r'''@Composable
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
                    Text("Technologia czystości.\\nWszystko pod kontrolą.", color = Color.White, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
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
'''
source = source[:home_start] + home_replacement + source[home_end:]

main.write_text(source, encoding="utf-8")
build = root / "app/build.gradle.kts"
config = build.read_text(encoding="utf-8")
config, code_count = re.subn(r"versionCode\s*=\s*\d+", "versionCode = 57", config, count=1)
config, name_count = re.subn(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.26.0-alpha"', config, count=1)
if code_count != 1 or name_count != 1:
    raise SystemExit("Could not set ALFA 3.26 version metadata")
build.write_text(config, encoding="utf-8")
print("Applied ALFA 3.26 Material 3 refresh, five-item navigation, redesigned home and animated brand intro.")
