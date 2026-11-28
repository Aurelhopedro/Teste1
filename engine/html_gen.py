import json, pathlib, html as hl, subprocess

FONTS_JSON = pathlib.Path("fonts/inter.json")

def get_font_css():
    if not FONTS_JSON.exists():
        return ""
    fonts = json.loads(FONTS_JSON.read_text())
    css = ""
    weights = {"inter-regular":"400","inter-bold":"700","inter-light":"300"}
    for name, weight in weights.items():
        b64 = fonts.get(name,"")
        if b64:
            css += "@font-face{{font-family:'Inter';font-weight:{};src:url(data:font/woff2;base64,{}) format('woff2');}}\n".format(weight, b64)
    return css

def dur_wav(path):
    try:
        out = subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)])
        return float(out.strip())
    except:
        return 4.0

SHAPES_THREE = {
    "orb": """
        const geo = new THREE.SphereGeometry(2.2, 64, 64);
        const mat = new THREE.MeshPhongMaterial({color:0x38bdf8, transparent:true, opacity:0.18, wireframe:false});
        const mesh = new THREE.Mesh(geo, mat);
        scene.add(mesh);
        const wire = new THREE.Mesh(new THREE.SphereGeometry(2.4, 24, 24), new THREE.MeshBasicMaterial({color:0x5eead4,wireframe:true,transparent:true,opacity:0.08}));
        scene.add(wire);
        function animShape(t){ mesh.rotation.y=t*0.3; mesh.rotation.x=t*0.1; wire.rotation.y=-t*0.2; }
    """,
    "hex": """
        const geo = new THREE.OctahedronGeometry(2.0, 0);
        const mat = new THREE.MeshPhongMaterial({color:0x818cf8, transparent:true, opacity:0.2, wireframe:false});
        const mesh = new THREE.Mesh(geo, mat);
        scene.add(mesh);
        const wire = new THREE.Mesh(new THREE.OctahedronGeometry(2.1, 0), new THREE.MeshBasicMaterial({color:0xc084fc,wireframe:true,transparent:true,opacity:0.15}));
        scene.add(wire);
        function animShape(t){ mesh.rotation.y=t*0.4; mesh.rotation.z=t*0.2; wire.rotation.y=-t*0.3; }
    """,
    "tri": """
        const geo = new THREE.TetrahedronGeometry(2.2, 0);
        const mat = new THREE.MeshPhongMaterial({color:0xe879f9, transparent:true, opacity:0.2, wireframe:false});
        const mesh = new THREE.Mesh(geo, mat);
        scene.add(mesh);
        const wire = new THREE.Mesh(new THREE.TetrahedronGeometry(2.3, 0), new THREE.MeshBasicMaterial({color:0xc084fc,wireframe:true,transparent:true,opacity:0.15}));
        scene.add(wire);
        function animShape(t){ mesh.rotation.y=t*0.5; mesh.rotation.x=t*0.3; wire.rotation.z=t*0.2; }
    """,
    "grid": """
        const geo = new THREE.TorusGeometry(2.0, 0.3, 16, 60);
        const mat = new THREE.MeshPhongMaterial({color:0x34d399, transparent:true, opacity:0.2});
        const mesh = new THREE.Mesh(geo, mat);
        scene.add(mesh);
        const wire = new THREE.Mesh(new THREE.TorusGeometry(2.1, 0.35, 8, 30), new THREE.MeshBasicMaterial({color:0x22d3ee,wireframe:true,transparent:true,opacity:0.12}));
        scene.add(wire);
        function animShape(t){ mesh.rotation.x=t*0.4; mesh.rotation.z=t*0.2; wire.rotation.x=-t*0.3; }
    """,
    "cross": """
        const geo = new THREE.IcosahedronGeometry(2.0, 0);
        const mat = new THREE.MeshPhongMaterial({color:0x60a5fa, transparent:true, opacity:0.18});
        const mesh = new THREE.Mesh(geo, mat);
        scene.add(mesh);
        const wire = new THREE.Mesh(new THREE.IcosahedronGeometry(2.1, 0), new THREE.MeshBasicMaterial({color:0x818cf8,wireframe:true,transparent:true,opacity:0.12}));
        scene.add(wire);
        function animShape(t){ mesh.rotation.y=t*0.3; mesh.rotation.x=t*0.4; wire.rotation.z=t*0.25; }
    """,
}

def gerar_html(m, words):
    i       = m["index"]
    total   = m["total"]
    bg      = m.get("bg","#050d1a")
    ac      = m.get("ac","#38bdf8")
    a2      = m.get("a2","#5eead4")
    icone   = m.get("icone","✨")
    titulo  = hl.escape(m.get("titulo",""))
    anim    = m.get("animacao","fade")
    palavras= m.get("palavras_chave",[])
    shape   = m.get("shape","orb")
    wav     = pathlib.Path("cenas/cena_{:03d}.wav".format(i))
    duracao = dur_wav(wav)
    pct     = round((i+1)/total*100)

    font_css = get_font_css()
    three_shape = SHAPES_THREE.get(shape, SHAPES_THREE["orb"])

    # Palavras sincronizadas
    words_js = json.dumps(words)

    # Tags
    tags_html = "".join('<span class="tag tag{}">{}</span>'.format(j, hl.escape(kw)) for j,kw in enumerate(palavras[:4]))

    entrada = {
        "fade":  "fadeIn 0.8s ease forwards",
        "slide": "slideIn 0.8s ease forwards",
        "zoom":  "zoomIn 0.8s ease forwards",
        "pulse": "fadeIn 0.8s ease forwards",
    }.get(anim, "fadeIn 0.8s ease forwards")

    html = """<!doctype html><html><head><meta charset="utf-8">
<style>
{font_css}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1280px;height:720px;overflow:hidden;background:{bg};font-family:'Inter',Arial,sans-serif}}
canvas{{position:absolute;top:0;right:0;width:600px;height:720px;opacity:0.85}}
.bg{{position:absolute;inset:0;background:radial-gradient(ellipse at 75% 50%,{ac}15 0%,transparent 55%),radial-gradient(ellipse at 20% 85%,{a2}0d 0%,transparent 45%),{bg}}}
.particles{{position:absolute;inset:0;overflow:hidden;pointer-events:none}}
.p{{position:absolute;border-radius:50%;opacity:0;animation:particle 5s infinite ease-in-out}}
.bar{{position:absolute;left:38px;top:75px;width:4px;height:0;background:linear-gradient(to bottom,{ac},{a2});border-radius:2px;animation:barGrow 0.7s ease forwards}}
.content{{position:absolute;left:72px;top:75px;width:660px}}
.num{{font-size:11px;letter-spacing:6px;font-weight:600;color:{ac};margin-bottom:22px;opacity:0;animation:{entrada};animation-delay:0.1s}}
.it{{display:flex;align-items:center;gap:14px;margin-bottom:14px;opacity:0;animation:{entrada};animation-delay:0.3s}}
.ico{{font-size:46px;line-height:1}}
.tit{{font-size:32px;font-weight:700;color:#f8fafc;line-height:1.25}}
.div{{width:0;height:1.5px;background:linear-gradient(to right,{ac},transparent);margin-bottom:18px;animation:lineGrow 0.8s ease forwards;animation-delay:0.45s}}
.tags{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:22px;min-height:34px}}
.tag{{padding:4px 13px;border-radius:20px;font-size:12px;font-weight:600;background:{ac}20;color:{ac};border:1px solid {ac}40;opacity:0;animation:fadeIn 0.5s ease forwards}}
.tag0{{animation-delay:0.55s}}.tag1{{animation-delay:0.70s}}.tag2{{animation-delay:0.85s}}.tag3{{animation-delay:1.0s}}
.palavras{{font-size:21px;font-weight:300;color:#cbd5e1;line-height:1.75;min-height:120px}}
.palavra{{display:inline; color:#94a3b8; transition:color 0.15s ease, text-shadow 0.15s ease}}
.palavra.ativa{{color:#f8fafc; text-shadow:0 0 20px {ac}80}}
.palavra.passada{{color:#64748b}}
.prog{{position:absolute;bottom:0;left:0;height:3px;width:100%;background:#0a0a0a}}
.pf{{height:3px;width:0;background:linear-gradient(to right,{ac},{a2});animation:progFill {dur}s linear forwards;animation-delay:0.1s}}
.ppct{{position:absolute;bottom:9px;right:18px;font-size:10px;color:{ac}70;letter-spacing:3px;font-weight:600}}
.sc{{position:absolute;bottom:18px;left:72px;font-size:10px;color:{a2}50;letter-spacing:4px}}
.scan{{position:absolute;inset:0;background:repeating-linear-gradient(to bottom,transparent 0px,transparent 3px,rgba(0,0,0,0.025) 3px,rgba(0,0,0,0.025) 4px);pointer-events:none}}
.vig{{position:absolute;inset:0;background:radial-gradient(ellipse at center,transparent 45%,rgba(0,0,0,0.6) 100%);pointer-events:none}}
@keyframes fadeIn{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes slideIn{{from{{opacity:0;transform:translateX(-35px)}}to{{opacity:1;transform:translateX(0)}}}}
@keyframes zoomIn{{from{{opacity:0;transform:scale(0.88)}}to{{opacity:1;transform:scale(1)}}}}
@keyframes barGrow{{from{{height:0}}to{{height:370px}}}}
@keyframes lineGrow{{from{{width:0}}to{{width:520px}}}}
@keyframes progFill{{from{{width:0}}to{{width:{pct}%}}}}
@keyframes particle{{0%{{opacity:0;transform:translateY(0) scale(1)}}20%{{opacity:0.5}}100%{{opacity:0;transform:translateY(-140px) scale(0.2)}}}}
</style>
</head><body>
<div class="bg"></div>
<canvas id="c3d"></canvas>
<div class="particles">
  <div class="p" style="width:3px;height:3px;left:12%;bottom:18%;background:{ac};animation-delay:0s;animation-duration:5s"></div>
  <div class="p" style="width:4px;height:4px;left:22%;bottom:28%;background:{ac};animation-delay:1.2s;animation-duration:4.5s"></div>
  <div class="p" style="width:2px;height:2px;left:38%;bottom:12%;background:{a2};animation-delay:2.5s;animation-duration:6s"></div>
  <div class="p" style="width:5px;height:5px;left:55%;bottom:22%;background:{ac};animation-delay:0.8s;animation-duration:5.5s"></div>
  <div class="p" style="width:3px;height:3px;left:68%;bottom:35%;background:{a2};animation-delay:3.5s;animation-duration:4s"></div>
  <div class="p" style="width:4px;height:4px;left:80%;bottom:15%;background:{ac};animation-delay:1.8s;animation-duration:7s"></div>
  <div class="p" style="width:2px;height:2px;left:45%;bottom:8%;background:{a2};animation-delay:4.2s;animation-duration:5s"></div>
  <div class="p" style="width:6px;height:6px;left:28%;bottom:45%;background:{ac};animation-delay:2.0s;animation-duration:6.5s"></div>
</div>
<div class="bar"></div>
<div class="content">
  <div class="num">CENA {cn} &nbsp;/&nbsp; {tot}</div>
  <div class="it"><span class="ico">{ico}</span><span class="tit">{tit}</span></div>
  <div class="div"></div>
  <div class="tags">{tags}</div>
  <div class="palavras" id="palavras"></div>
</div>
<div class="scan"></div><div class="vig"></div>
<div class="prog"><div class="pf"></div></div>
<div class="sc">CENA {cn} DE {tot}</div>
<div class="ppct">{pct}%</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
// === THREE.JS 3D ===
const canvas = document.getElementById('c3d');
const renderer = new THREE.WebGLRenderer({{canvas, alpha:true, antialias:true}});
renderer.setSize(600, 720);
renderer.setClearColor(0x000000, 0);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(45, 600/720, 0.1, 100);
camera.position.z = 6;
const ambLight = new THREE.AmbientLight(0xffffff, 0.4);
scene.add(ambLight);
const dirLight = new THREE.DirectionalLight(0x{ac_hex}, 1.5);
dirLight.position.set(2, 3, 4);
scene.add(dirLight);
const dirLight2 = new THREE.DirectionalLight(0x{a2_hex}, 0.8);
dirLight2.position.set(-3, -1, 2);
scene.add(dirLight2);
{three_shape}
let startTime = null;
function animate(ts) {{
  if(!startTime) startTime = ts;
  const t = (ts - startTime) / 1000;
  animShape(t);
  renderer.render(scene, camera);
  requestAnimationFrame(animate);
}}
requestAnimationFrame(animate);

// === SINCRONIZACAO PALAVRAS ===
const wordsData = {words_js};
const container = document.getElementById('palavras');
const startMs = Date.now();

if(wordsData.length === 0) {{
  container.textContent = document.querySelector('body').dataset.texto || '';
}} else {{
  wordsData.forEach((w, idx) => {{
    const span = document.createElement('span');
    span.className = 'palavra';
    span.id = 'w' + idx;
    span.textContent = w.word + ' ';
    container.appendChild(span);
  }});
  function syncWords() {{
    const elapsed = (Date.now() - startMs) / 1000;
    wordsData.forEach((w, idx) => {{
      const el = document.getElementById('w' + idx);
      if(!el) return;
      if(elapsed >= w.start && elapsed <= w.end) {{
        el.className = 'palavra ativa';
      }} else if(elapsed > w.end) {{
        el.className = 'palavra passada';
      }} else {{
        el.className = 'palavra';
      }}
    }});
    requestAnimationFrame(syncWords);
  }}
  syncWords();
}}
</script>
</body></html>""".format(
        font_css=font_css,
        bg=bg, ac=ac, a2=a2,
        ac_hex=ac.lstrip("#"), a2_hex=a2.lstrip("#"),
        ico=icone, tit=titulo,
        cn=i+1, tot=total,
        tags=tags_html,
        entrada=entrada,
        pct=pct, dur=round(duracao,1),
        three_shape=three_shape,
        words_js=words_js,
    )

    return html

def run():
    meta = json.loads(pathlib.Path("cenas/meta.json").read_text())
    for m in meta:
        i = m["index"]
        words_file = pathlib.Path("cenas/cena_{:03d}_words.json".format(i))
        words = json.loads(words_file.read_text()) if words_file.exists() else []
        html = gerar_html(m, words)
        pathlib.Path("cenas/cena_{:03d}.html".format(i)).write_text(html, encoding="utf-8")
        print("HTML {}/{} OK".format(i+1, m["total"]))
    print("HTML gerado.")

if __name__ == "__main__":
    run()
