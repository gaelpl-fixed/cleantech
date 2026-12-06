from pathlib import Path
import json,re,sys

root=Path(sys.argv[1]); app=Path(sys.argv[2]); assets=app/"app/src/main/assets"; data=root/"data"
def load(p): return json.loads(p.read_text(encoding="utf-8"))
num=load(assets/"numatic_models.json"); exp=load(assets/"expanded_manufacturer_models.json")
parts=load(assets/"machine_parts_index.json"); schem=load(assets/"machine_schematic_index.json")
models=num["models"]+exp["models"]
def norm(x): return re.sub(r"[^a-z0-9]+","-",x.lower()).strip("-")
ids=[norm(m["brand"]+"-"+m["model"]) for m in models]
pmap={x["machine_id"]:x for x in parts["models"]}; smap={x["catalog_identity"]:x for x in schem["models"]}
if len(ids)!=len(set(ids)): raise SystemExit("ALFA 3.46: duplicate model identities")
extra=[
("ładowarka pokładowa / moduł ładowania","onboard charger battery charger module OEM spare parts"),
("koło napędowe / hamulec elektromagnetyczny","drive wheel gearbox electromagnetic brake parts"),
("belka ssąca / gumy i uchwyty","squeegee assembly rubber blades holders replacement parts"),
("uchwyt pada / przekładnia głowicy szczotek","pad driver brush deck gearbox coupling parts"),
]
for m in models:
 identity=norm(m["brand"]+"-"+m["model"])
 if identity not in pmap or identity not in smap: raise SystemExit("ALFA 3.46: missing linked indexes "+identity)
 p=pmap[identity]; fam=p.setdefault("part_families",[])
 have={x.get("category","").strip().lower() for x in fam}
 for category,note in extra:
  if category.lower() not in have:
   fam.append({"category":category,"part_number":None,"fitment_status":"unverified","verification_note":"Rodzina części do sprawdzenia w katalogu OEM; nie jest potwierdzonym numerem katalogowym. Weryfikuj wariant i numer seryjny."})
   have.add(category.lower())
 key=m["brand"]+" "+m["model"]
 m["parts_search_terms"]=list(dict.fromkeys(m.get("parts_search_terms",[])+[
  key+" official OEM onboard charger battery charger drive wheel electromagnetic brake",
  key+" manufacturer squeegee rubber blades pad driver brush deck gearbox spare parts"
 ]))
 m["schematic_search_terms"]=list(dict.fromkeys(m.get("schematic_search_terms",[])+[
  key+" OEM battery charger wiring and charging circuit diagram",
  key+" official exploded drawing squeegee assembly drive wheel brake brush deck gearbox"
 ]))
 smap[identity]["parts_search_terms"]=list(dict.fromkeys(smap[identity].get("parts_search_terms",[])+m["parts_search_terms"]))
 smap[identity]["schematic_search_terms"]=list(dict.fromkeys(smap[identity].get("schematic_search_terms",[])+m["schematic_search_terms"]))
parts["models"]=[pmap[i] for i in ids]; schem["models"]=[smap[i] for i in ids]
parts["dataset_version"]="3.46"; schem["dataset_version"]="3.46"

# Update the app baseline: an explicit intro button and a small set of moving, touch-to-pop bubbles.
main=app/"app/src/main/java/pl/cleantech/app/MainActivity.kt"
src=main.read_text(encoding="utf-8")
old_import="import androidx.compose.animation.core.tween"
if src.count(old_import)!=1: raise SystemExit("ALFA 3.46: animation import insertion point mismatch")
src=src.replace(old_import,old_import+"\nimport androidx.compose.animation.core.animateFloatAsState",1)
old_timer='''    LaunchedEffect(Unit) {
        kotlinx.coroutines.delay(1900)
        splashVisible = false
    }
'''
if src.count(old_timer)!=1: raise SystemExit("ALFA 3.46: splash timer block mismatch")
src=src.replace(old_timer,"",1)
old_call="if (splashVisible) BrandIntroScreen() else Scaffold("
if src.count(old_call)!=1: raise SystemExit("ALFA 3.46: intro call mismatch")
src=src.replace(old_call,"if (splashVisible) BrandIntroScreen(onStart = { splashVisible = false }) else Scaffold(",1)
start=src.index("@Composable\nprivate fun BrandIntroScreen()")
end=src.index("\n@Composable\nprivate fun HomeQuickCard",start)
new_intro=r'''@Composable
private fun FloatingSoapBubble(index: Int) {
    val xPositions = listOf(0.08f, 0.23f, 0.39f, 0.57f, 0.72f, 0.88f, 0.48f)
    val sizes = listOf(10, 15, 8, 18, 12, 9, 14)
    val motion = rememberInfiniteTransition(label = "soap-bubble-$index")
    val rise by motion.animateFloat(
        initialValue = -0.08f, targetValue = 1.08f,
        animationSpec = infiniteRepeatable(
            tween(6500 + index * 530, delayMillis = index * 370, easing = LinearEasing),
            repeatMode = androidx.compose.animation.core.RepeatMode.Restart
        ),
        label = "bubble-rise-$index"
    )
    val sway by motion.animateFloat(
        initialValue = 0f, targetValue = 1f,
        animationSpec = infiniteRepeatable(
            tween(2100 + index * 170),
            repeatMode = androidx.compose.animation.core.RepeatMode.Reverse
        ),
        label = "bubble-sway-$index"
    )
    var popped by remember { mutableStateOf(false) }
    val popScale by animateFloatAsState(
        targetValue = if (popped) 0f else 1f,
        animationSpec = tween(180),
        label = "bubble-pop-$index"
    )
    BoxWithConstraints(Modifier.fillMaxSize()) {
        val diameter = sizes[index % sizes.size].dp
        Box(
            Modifier
                .offset(
                    x = maxWidth * xPositions[index % xPositions.size] + 22.dp * (sway - 0.5f),
                    y = maxHeight * rise - diameter
                )
                .size(diameter)
                .graphicsLayer {
                    scaleX = popScale
                    scaleY = popScale
                    alpha = popScale * 0.78f
                }
                .background(Color.White.copy(alpha = 0.13f), CircleShape)
                .clickable(enabled = !popped) { popped = true },
            contentAlignment = Alignment.TopStart
        ) {
            Box(
                Modifier
                    .padding(start = diameter * 0.22f, top = diameter * 0.18f)
                    .size(diameter * 0.22f)
                    .background(Color.White.copy(alpha = 0.82f), CircleShape)
            )
        }
    }
}

@Composable
private fun BrandIntroScreen(onStart: () -> Unit) {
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
        repeat(7) { FloatingSoapBubble(it) }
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
            Button(
                onClick = onStart,
                shape = RoundedCornerShape(50),
                colors = ButtonDefaults.buttonColors(containerColor = Color.White, contentColor = Color(0xFF006B61)),
                modifier = Modifier.width(176.dp).height(50.dp)
            ) {
                Text("START", fontWeight = FontWeight.Bold, letterSpacing = 2.sp)
            }
            Spacer(Modifier.height(12.dp))
            Text("Dotknij bąbelków piany, aby je przebić", color = Color.White.copy(alpha = 0.76f), fontSize = 11.sp)
        }
    }
}'''
src=src[:start]+new_intro+src[end:]
main.write_text(src,encoding="utf-8")

build=app/"app/build.gradle.kts"
bt=build.read_text(encoding="utf-8")
bt,n=re.subn(r"versionCode\s*=\s*\d+","versionCode = 77",bt,count=1)
if n!=1: raise SystemExit("ALFA 3.46: versionCode declaration mismatch")
bt,n=re.subn(r'versionName\s*=\s*"[^"]+"','versionName = "3.46.0-alpha"',bt,count=1)
if n!=1: raise SystemExit("ALFA 3.46: versionName declaration mismatch")
build.write_text(bt,encoding="utf-8")
for path,obj in [(assets/"numatic_models.json",num),(assets/"expanded_manufacturer_models.json",exp),(assets/"machine_parts_index.json",parts),(assets/"machine_schematic_index.json",schem)]:
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
for name,obj in [("numatic_models.json",num),("expanded_manufacturer_models.json",exp),("machine_parts_index.json",parts),("machine_schematic_index.json",schem)]:
 (data/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"ALFA 3.46 applied: {len(models)} models; +4 unverified searchable part families/model; charging, drive, squeegee and brush-deck search dimensions synchronized; intro requires explicit START; 7 subtle moving tappable soap bubbles; APK version 77 / 3.46.0-alpha.")
