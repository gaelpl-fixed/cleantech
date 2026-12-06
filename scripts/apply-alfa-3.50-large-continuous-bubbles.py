from pathlib import Path
import re,sys

root=Path(sys.argv[1]); app=Path(sys.argv[2])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
src=main.read_text(encoding="utf-8")

pattern=re.compile(r"@Composable\\s+private fun FloatingSoapBubble\\(index: Int\\) \\{.*?(?=\\n@Composable\\s+private fun BrandIntroScreen)",re.S)
bubble=r'''@Composable
private fun FloatingSoapBubble(index: Int, bubbleDiameter: androidx.compose.ui.unit.Dp) {
    // Every bubble is exactly 75% of the START button width.
    // It loops for the entire time BrandIntroScreen remains on screen.
    val xPositions = listOf(0.18f, 0.82f)
    val motion = rememberInfiniteTransition(label = "large-soap-bubble-$index")
    val rise by motion.animateFloat(
        initialValue = 1.10f, targetValue = -0.10f,
        animationSpec = infiniteRepeatable(
            tween(7600 + index * 530, delayMillis = index * 390, easing = LinearEasing),
            repeatMode = androidx.compose.animation.core.RepeatMode.Restart
        ),
        label = "large-bubble-rise-$index"
    )
    val sway by motion.animateFloat(
        initialValue = -1f, targetValue = 1f,
        animationSpec = infiniteRepeatable(
            tween(2100 + index * 170),
            repeatMode = androidx.compose.animation.core.RepeatMode.Reverse
        ),
        label = "large-bubble-sway-$index"
    )
    var popped by remember { mutableStateOf(false) }
    val popScale by animateFloatAsState(
        targetValue = if (popped) 0f else 1f,
        animationSpec = tween(210),
        label = "large-bubble-pop-$index"
    )
    BoxWithConstraints(Modifier.fillMaxSize().zIndex(100f + index)) {
        val diameter = bubbleDiameter
        Box(
            Modifier
                .offset(
                    x = maxWidth * xPositions[index % xPositions.size] - diameter / 2 + 14.dp * sway,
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
if n!=1: raise SystemExit("ALFA 3.50: FloatingSoapBubble block not found")

signature="private fun BrandIntroScreen(onStart: () -> Unit) {"
if src.count(signature)!=1: raise SystemExit("ALFA 3.50: BrandIntroScreen signature mismatch")
src=src.replace(signature,signature+"\\n    val startButtonWidth = 176.dp",1)
old="repeat(11) { FloatingSoapBubble(it) }"
if src.count(old)!=1: raise SystemExit("ALFA 3.50: expected 11-bubble overlay missing")
src=src.replace(old,"repeat(11) { FloatingSoapBubble(it, startButtonWidth * 0.75f) }",1)
if src.count(".width(176.dp)")!=1: raise SystemExit("ALFA 3.50: START button width declaration mismatch")
src=src.replace(".width(176.dp)",".width(startButtonWidth)",1)
main.write_text(src,encoding="utf-8")

build=app/"app/build.gradle.kts"
cfg=build.read_text(encoding="utf-8")
cfg,n1=re.subn(r"versionCode\\s*=\\s*80","versionCode = 81",cfg,count=1)
cfg,n2=re.subn(r'versionName\\s*=\\s*"3\\.49\\.0-alpha"','versionName = "3.50.0-alpha"',cfg,count=1)
if n1!=1 or n2!=1: raise SystemExit("ALFA 3.50: version metadata not found")
build.write_text(cfg,encoding="utf-8")
print("ALFA 3.50 applied: all 11 bubbles are 75% of START width (132dp at 176dp); continuous upward looping motion for the entire intro; bubbles remain above the content; version 81 / 3.50.0-alpha.")
