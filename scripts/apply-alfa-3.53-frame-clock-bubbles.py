from pathlib import Path
import re,sys,xml.etree.ElementTree as ET

root=Path(sys.argv[1]); app=Path(sys.argv[2])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
src=main.read_text(encoding="utf-8")

pattern=re.compile(r"@Composable\s+private fun FloatingSoapBubbleOverlay\(bubbleDiameter: androidx\.compose\.ui\.unit\.Dp\) \{.*?(?=\n@Composable\s+private fun BrandIntroScreen)",re.S)
overlay=r'''@Composable
private fun FloatingSoapBubbleOverlay(bubbleDiameter: androidx.compose.ui.unit.Dp) {
    // Drive motion from the frame clock directly. This does not depend on
    // the animation-duration scale or Canvas draw invalidation.
    var framePhase by remember { mutableStateOf(0f) }
    LaunchedEffect(Unit) {
        val durationNanos = 8_500_000_000L
        var firstFrameNanos = 0L
        while (true) {
            androidx.compose.runtime.withFrameNanos { frameTimeNanos ->
                if (firstFrameNanos == 0L) firstFrameNanos = frameTimeNanos
                val elapsed = (frameTimeNanos - firstFrameNanos) % durationNanos
                framePhase = elapsed.toFloat() / durationNanos.toFloat()
            }
        }
    }

    val xPositions = listOf(0.04f, 0.22f, 0.40f, 0.58f, 0.76f, 0.94f, 0.13f, 0.31f, 0.49f, 0.67f, 0.85f)
    BoxWithConstraints(Modifier.fillMaxSize().zIndex(10000f)) {
        val travelWidth = (maxWidth - bubbleDiameter).coerceAtLeast(0.dp)
        repeat(xPositions.size) { index ->
            val progress = (framePhase + index.toFloat() / xPositions.size) % 1f
            val sway = kotlin.math.sin(progress * 2.0 * Math.PI + index.toDouble()).toFloat()
            val x = travelWidth * xPositions[index] + 14.dp * sway
            val y = maxHeight * (1.12f - progress * 1.24f) - bubbleDiameter / 2f
            var popped by remember(index) { mutableStateOf(false) }
            val popScale by animateFloatAsState(
                targetValue = if (popped) 0f else 1f,
                animationSpec = tween(180),
                label = "frame-clock-bubble-pop-$index"
            )
            Box(
                Modifier
                    .offset(x = x, y = y)
                    .size(bubbleDiameter)
                    .zIndex(100f + index)
                    .graphicsLayer {
                        scaleX = popScale
                        scaleY = popScale
                        alpha = popScale
                    }
                    .shadow(11.dp, CircleShape, clip = false)
                    .background(
                        Brush.radialGradient(
                            listOf(
                                Color.White,
                                Color(0xFFBDF7FF),
                                Color(0xFF62DDF2),
                                Color(0xFFB9A5FF),
                                Color(0xFFFFA9DD)
                            )
                        ),
                        CircleShape
                    )
                    .border(3.dp, Color.White, CircleShape)
                    .border(1.2.dp, Color(0xFF37BDE0), CircleShape)
                    .clickable(enabled = !popped) { popped = true },
                contentAlignment = Alignment.TopStart
            ) {
                Box(
                    Modifier
                        .padding(start = bubbleDiameter * 0.18f, top = bubbleDiameter * 0.13f)
                        .size(width = bubbleDiameter * 0.34f, height = bubbleDiameter * 0.17f)
                        .graphicsLayer { rotationZ = -32f }
                        .background(
                            Brush.linearGradient(listOf(Color.White, Color(0xFFF3FFFF))),
                            RoundedCornerShape(50)
                        )
                )
                Box(
                    Modifier
                        .padding(start = bubbleDiameter * 0.62f, top = bubbleDiameter * 0.30f)
                        .size(bubbleDiameter * 0.11f)
                        .background(Color.White, CircleShape)
                )
            }
        }
    }
}'''
src,n=pattern.subn(lambda _:overlay,src,count=1)
if n!=1: raise SystemExit("ALFA 3.53: previous overlay not found")
if "import androidx.compose.ui.zIndex" not in src:
    anchor="import androidx.compose.foundation.clickable"
    if anchor not in src: raise SystemExit("ALFA 3.53: zIndex import anchor missing")
    src=src.replace(anchor,anchor+"\nimport androidx.compose.ui.zIndex",1)
if "import androidx.compose.ui.draw.shadow" not in src:
    anchor="import androidx.compose.foundation.clickable"
    if anchor not in src: raise SystemExit("ALFA 3.53: shadow import anchor missing")
    src=src.replace(anchor,anchor+"\nimport androidx.compose.ui.draw.shadow",1)
main.write_text(src,encoding="utf-8")

build=app/"app/build.gradle.kts"
cfg=build.read_text(encoding="utf-8")
if cfg.count("versionCode = 83")!=1 or cfg.count('versionName = "3.52.0-alpha"')!=1:
    raise SystemExit("ALFA 3.53: version metadata not found")
cfg=cfg.replace("versionCode = 83","versionCode = 84",1).replace('versionName = "3.52.0-alpha"','versionName = "3.53.0-alpha"',1)
build.write_text(cfg,encoding="utf-8")
ET.parse(app/"app/src/main/AndroidManifest.xml")
print("ALFA 3.53 applied: frame-clock-driven bubble movement, independent Compose bubble positions, no Canvas/InfiniteTransition dependency; version 84 / 3.53.0-alpha.")
