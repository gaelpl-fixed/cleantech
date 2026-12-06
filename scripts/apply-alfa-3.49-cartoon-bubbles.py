from pathlib import Path
import re,sys

root=Path(sys.argv[1]); app=Path(sys.argv[2])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
src=main.read_text(encoding="utf-8")

imports = [
    "import androidx.compose.foundation.border",
    "import androidx.compose.ui.draw.shadow",
    "import androidx.compose.ui.zIndex",
]
for item in imports:
    if item not in src:
        anchor="import androidx.compose.foundation.clickable"
        if anchor not in src: raise SystemExit("ALFA 3.49: import insertion point missing")
        src=src.replace(anchor, anchor+"\n"+item, 1)

pattern=re.compile(r"@Composable\\s+private fun FloatingSoapBubble\\(index: Int\\) \\{.*?(?=\\n@Composable\\s+private fun BrandIntroScreen)",re.S)
bubble=r'''@Composable
private fun FloatingSoapBubble(index: Int) {
    // Opaque, cartoon-style soap bubbles: saturated pearlescent fill,
    // thick white rim, dimensional shadow and painted glossy highlights.
    val xPositions = listOf(0.07f, 0.18f, 0.31f, 0.44f, 0.57f, 0.70f, 0.84f, 0.93f, 0.25f, 0.63f, 0.78f)
    val sizes = listOf(48, 58, 44, 64, 52, 46, 60, 50, 42, 56, 62)
    val motion = rememberInfiniteTransition(label = "cartoon-soap-bubble-$index")
    val rise by motion.animateFloat(
        initialValue = -0.10f, targetValue = 1.10f,
        animationSpec = infiniteRepeatable(
            tween(7600 + index * 530, delayMillis = index * 390, easing = LinearEasing),
            repeatMode = androidx.compose.animation.core.RepeatMode.Restart
        ),
        label = "cartoon-bubble-rise-$index"
    )
    val sway by motion.animateFloat(
        initialValue = -1f, targetValue = 1f,
        animationSpec = infiniteRepeatable(
            tween(1900 + index * 170),
            repeatMode = androidx.compose.animation.core.RepeatMode.Reverse
        ),
        label = "cartoon-bubble-sway-$index"
    )
    var popped by remember { mutableStateOf(false) }
    val popScale by animateFloatAsState(
        targetValue = if (popped) 0f else 1f,
        animationSpec = tween(210),
        label = "cartoon-bubble-pop-$index"
    )
    BoxWithConstraints(Modifier.fillMaxSize().zIndex(100f + index)) {
        val diameter = sizes[index % sizes.size].dp
        Box(
            Modifier
                .offset(
                    x = maxWidth * xPositions[index % xPositions.size] + 24.dp * sway,
                    y = maxHeight * rise - diameter / 2
                )
                .size(diameter)
                .graphicsLayer {
                    scaleX = popScale
                    scaleY = popScale
                    alpha = popScale
                }
                .shadow(11.dp, CircleShape, clip = false)
                .background(
                    Brush.linearGradient(
                        listOf(
                            Color(0xFFFFFDFE),
                            Color(0xFFB8F5FF),
                            Color(0xFF70DDF4),
                            Color(0xFFB8A7FF),
                            Color(0xFFFFAEE0)
                        )
                    ),
                    CircleShape
                )
                .border(3.dp, Color.White, CircleShape)
                .border(1.2.dp, Color(0xFF48BFE3), CircleShape)
                .clickable(enabled = !popped) { popped = true },
            contentAlignment = Alignment.TopStart
        ) {
            // Large cartoon shine and a secondary sparkle, not transparent outlines alone.
            Box(
                Modifier
                    .padding(start = diameter * 0.18f, top = diameter * 0.13f)
                    .size(width = diameter * 0.34f, height = diameter * 0.17f)
                    .graphicsLayer { rotationZ = -32f }
                    .background(
                        Brush.linearGradient(listOf(Color.White, Color(0xFFF3FFFF))),
                        RoundedCornerShape(50)
                    )
            )
            Box(
                Modifier
                    .padding(start = diameter * 0.62f, top = diameter * 0.30f)
                    .size(diameter * 0.11f)
                    .background(Color.White, CircleShape)
            )
        }
    }
}'''
src,n=pattern.subn(lambda _:bubble,src,count=1)
if n!=1: raise SystemExit("ALFA 3.49: FloatingSoapBubble replacement failed")
if "repeat(9) { FloatingSoapBubble(it) }" not in src:
    raise SystemExit("ALFA 3.49: expected top overlay call missing")
src=src.replace("repeat(9) { FloatingSoapBubble(it) }","repeat(11) { FloatingSoapBubble(it) }",1)
if "repeat(11) { FloatingSoapBubble(it) }" not in src:
    raise SystemExit("ALFA 3.49: 11-bubble overlay not installed")
main.write_text(src,encoding="utf-8")

build=app/"app/build.gradle.kts"
cfg=build.read_text(encoding="utf-8")
cfg,n1=re.subn(r"versionCode\\s*=\\s*79","versionCode = 80",cfg,count=1)
cfg,n2=re.subn(r'versionName\\s*=\\s*"3\\.48\\.0-alpha"','versionName = "3.49.0-alpha"',cfg,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.49: version metadata not found")
build.write_text(cfg,encoding="utf-8")
print("ALFA 3.49 applied: 11 opaque cartoon-style pearlescent bubbles (42–64dp), bright thick rims, glossy highlights, dimensional shadows, explicit top z-index, rise/sway motion and tap-to-pop; version 80 / 3.49.0-alpha.")
