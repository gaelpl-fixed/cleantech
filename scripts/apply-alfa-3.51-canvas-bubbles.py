from pathlib import Path
import re,sys

root=Path(sys.argv[1]); app=Path(sys.argv[2])
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
src=main.read_text(encoding="utf-8")

if "import androidx.compose.ui.zIndex" not in src:
    anchor="import androidx.compose.foundation.clickable"
    if anchor not in src: raise SystemExit("ALFA 3.51: import insertion point missing")
    src=src.replace(anchor,anchor+"\nimport androidx.compose.ui.zIndex",1)

pattern=re.compile(r"@Composable\\s+private fun FloatingSoapBubble\\(index: Int, bubbleDiameter: androidx\\.compose\\.ui\\.unit\\.Dp\\) \\{.*?(?=\\n@Composable\\s+private fun BrandIntroScreen)",re.S)
overlay=r'''@Composable
private fun FloatingSoapBubbleOverlay(bubbleDiameter: androidx.compose.ui.unit.Dp) {
    // One Canvas owns the entire effect. It draws directly in screen pixels,
    // avoiding 11 nested full-screen BoxWithConstraints measurement/layout layers.
    val motion = rememberInfiniteTransition(label = "soap-bubble-canvas-motion")
    val phase by motion.animateFloat(
        initialValue = 0f,
        targetValue = 1f,
        animationSpec = infiniteRepeatable(
            tween(14500, easing = LinearEasing),
            repeatMode = androidx.compose.animation.core.RepeatMode.Restart
        ),
        label = "soap-bubble-canvas-phase"
    )
    val xPositions = listOf(0.08f, 0.28f, 0.50f, 0.72f, 0.92f, 0.17f, 0.39f, 0.61f, 0.83f, 0.31f, 0.69f)
    Canvas(Modifier.fillMaxSize().zIndex(10000f)) {
        val radius = with(androidx.compose.ui.platform.LocalDensity.current) { bubbleDiameter.toPx() } / 2f
        val rim = with(androidx.compose.ui.platform.LocalDensity.current) { 3.dp.toPx() }
        val innerRim = with(androidx.compose.ui.platform.LocalDensity.current) { 1.2.dp.toPx() }
        val shineWidth = radius * 0.70f
        val shineHeight = radius * 0.34f
        for (index in xPositions.indices) {
            val p = (phase + index.toFloat() / xPositions.size) % 1f
            val sway = kotlin.math.sin((p * 2f * Math.PI) + index.toDouble()).toFloat()
            val center = Offset(
                x = size.width * xPositions[index] + sway * radius * 0.20f,
                y = size.height * (1.12f - p * 1.24f)
            )
            // Fully filled, opaque pearlescent bubbles with a strong outline.
            drawCircle(
                brush = Brush.radialGradient(
                    colors = listOf(
                        Color(0xFFFFFFFF),
                        Color(0xFFBDF7FF),
                        Color(0xFF62DDF2),
                        Color(0xFFB9A5FF),
                        Color(0xFFFFA9DD)
                    ),
                    center = Offset(center.x - radius * 0.28f, center.y - radius * 0.34f),
                    radius = radius * 1.55f
                ),
                radius = radius,
                center = center
            )
            drawCircle(
                color = Color.White,
                radius = radius,
                center = center,
                style = Stroke(width = rim)
            )
            drawCircle(
                color = Color(0xFF37BDE0),
                radius = radius - rim * 1.25f,
                center = center,
                style = Stroke(width = innerRim)
            )
            drawOval(
                color = Color.White.copy(alpha = 0.96f),
                topLeft = Offset(center.x - radius * 0.48f, center.y - radius * 0.62f),
                size = androidx.compose.ui.geometry.Size(shineWidth, shineHeight)
            )
            drawCircle(
                color = Color.White,
                radius = radius * 0.10f,
                center = Offset(center.x + radius * 0.42f, center.y - radius * 0.28f)
            )
        }
    }
}'''
src,n=pattern.subn(lambda _:overlay,src,count=1)
if n!=1: raise SystemExit("ALFA 3.51: existing bubble composable signature/body not found")
old="repeat(11) { FloatingSoapBubble(it, startButtonWidth * 0.75f) }"
if src.count(old)!=1: raise SystemExit("ALFA 3.51: expected 11-bubble composable call not found")
src=src.replace(old,"FloatingSoapBubbleOverlay(startButtonWidth * 0.75f)",1)
main.write_text(src,encoding="utf-8")

build=app/"app/build.gradle.kts"
cfg=build.read_text(encoding="utf-8")
if cfg.count("versionCode = 81")!=1 or cfg.count('versionName = "3.50.0-alpha"')!=1:
    raise SystemExit("ALFA 3.51: version metadata not found")
cfg=cfg.replace("versionCode = 81","versionCode = 82",1)
cfg=cfg.replace('versionName = "3.50.0-alpha"','versionName = "3.51.0-alpha"',1)
build.write_text(cfg,encoding="utf-8")
print("ALFA 3.51 applied: one topmost full-screen Canvas draws 11 opaque 132dp bubbles with continuous looping upward motion; removed per-bubble full-screen layout nodes; version 82 / 3.51.0-alpha.")
