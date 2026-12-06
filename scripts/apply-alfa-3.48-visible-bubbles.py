from pathlib import Path
import re,sys

root=Path(sys.argv[1]); app=Path(sys.argv[2])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
src=main.read_text(encoding="utf-8")

if "import androidx.compose.foundation.border" not in src:
    src=src.replace("import androidx.compose.foundation.clickable", "import androidx.compose.foundation.clickable\\nimport androidx.compose.foundation.border", 1)

pattern=re.compile(r"@Composable\s+private fun FloatingSoapBubble\(index: Int\) \{.*?(?=\n@Composable\s+private fun BrandIntroScreen)",re.S)
bubble=r'''@Composable
private fun FloatingSoapBubble(index: Int) {
    // Larger, high-contrast bubbles are drawn above the intro content so
    // they remain visible on narrow/high-density screens as well.
    val xPositions = listOf(0.06f, 0.19f, 0.32f, 0.48f, 0.64f, 0.79f, 0.92f, 0.42f, 0.72f)
    val sizes = listOf(26, 32, 22, 36, 28, 24, 30, 25, 34)
    val motion = rememberInfiniteTransition(label = "soap-bubble-$index")
    val rise by motion.animateFloat(
        initialValue = -0.06f, targetValue = 1.06f,
        animationSpec = infiniteRepeatable(
            tween(7200 + index * 610, delayMillis = index * 410, easing = LinearEasing),
            repeatMode = androidx.compose.animation.core.RepeatMode.Restart
        ),
        label = "bubble-rise-$index"
    )
    val sway by motion.animateFloat(
        initialValue = -1f, targetValue = 1f,
        animationSpec = infiniteRepeatable(
            tween(2300 + index * 190),
            repeatMode = androidx.compose.animation.core.RepeatMode.Reverse
        ),
        label = "bubble-sway-$index"
    )
    var popped by remember { mutableStateOf(false) }
    val popScale by animateFloatAsState(
        targetValue = if (popped) 0f else 1f,
        animationSpec = tween(190),
        label = "bubble-pop-$index"
    )
    BoxWithConstraints(Modifier.fillMaxSize()) {
        val diameter = sizes[index % sizes.size].dp
        Box(
            Modifier
                .offset(
                    x = maxWidth * xPositions[index % xPositions.size] + 18.dp * sway,
                    y = maxHeight * rise - diameter / 2
                )
                .size(diameter)
                .graphicsLayer {
                    scaleX = popScale
                    scaleY = popScale
                    alpha = popScale
                }
                .background(Color(0x55FFFFFF), CircleShape)
                .border(1.5.dp, Color.White.copy(alpha = 0.72f), CircleShape)
                .clickable(enabled = !popped) { popped = true },
            contentAlignment = Alignment.TopStart
        ) {
            Box(
                Modifier
                    .padding(start = diameter * 0.20f, top = diameter * 0.16f)
                    .size(diameter * 0.24f)
                    .background(Color.White.copy(alpha = 0.95f), CircleShape)
            )
        }
    }
}'''
src,n=pattern.subn(lambda _:bubble,src,count=1)
if n!=1: raise SystemExit("ALFA 3.48: existing bubble composable not found")

old='''        repeat(7) { FloatingSoapBubble(it) }
        Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {'''
new='''        Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {'''
if src.count(old)!=1: raise SystemExit("ALFA 3.48: bubble layer placement before intro content not found")
src=src.replace(old,new,1)
needle='''            Text("Dotknij bąbelków piany, aby je przebić", color = Color.White.copy(alpha = 0.76f), fontSize = 11.sp)
        }
    }
}'''
replacement='''            Text("Dotknij bąbelków piany, aby je przebić", color = Color.White.copy(alpha = 0.76f), fontSize = 11.sp)
        }
        // Overlay after the logo and START content: bubbles are not hidden
        // behind the central Column and stay individually tappable.
        repeat(9) { FloatingSoapBubble(it) }
    }
}'''
if src.count(needle)!=1: raise SystemExit("ALFA 3.48: intro content tail not found")
src=src.replace(needle,replacement,1)
main.write_text(src,encoding="utf-8")

build=app/"app/build.gradle.kts"
cfg=build.read_text(encoding="utf-8")
cfg,n1=re.subn(r"versionCode\s*=\s*78","versionCode = 79",cfg,count=1)
cfg,n2=re.subn(r'versionName\s*=\s*"3\.47\.0-alpha"','versionName = "3.48.0-alpha"',cfg,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.48: version metadata not found")
build.write_text(cfg,encoding="utf-8")
print("ALFA 3.48 applied: 9 larger high-contrast outlined bubbles; bubbles drawn above intro content; retained rise/sway motion and tap-to-pop; version 79 / 3.48.0-alpha.")
