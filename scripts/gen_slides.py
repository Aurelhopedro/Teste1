import os, json, pathlib, urllib.request, html as hl, sys

PALETAS = {
    "intro":        ["#0a1628", "#5eead4", "#38bdf8"],
    "passos":       ["#0f1923", "#818cf8", "#c084fc"],
    "comparacao":   ["#120a28", "#c084fc", "#e879f9"],
    "formula":      ["#0a1a10", "#34d399", "#22d3ee"],
    "valores":      ["#1a100a", "#fb923c", "#fbbf24"],
    "exemplo":      ["#0a0f1a", "#60a5fa", "#818cf8"],
    "encerramento": ["#0a1628", "#5eead4", "#34d399"],
}

SHAPES = [
    '<circle cx="960" cy="200" r="260" fill="ACC" opacity="0.15"/><circle cx="1100" cy="380" r="180" fill="A2C" opacity="0.20"/>',
    '<polygon points="1000,80 1120,150 1120,290 1000,360 880,290 880,150" fill="none" stroke="ACC" stroke-width="3" opacity="0.5"/><circle cx="1050" cy="250" r="80" fill="A2C" opacity="0.15"/>',
    '<polygon points="960,60 1180,420 740,420" fill="none" stroke="ACC" stroke-width="2" opacity="0.4"/><circle cx="960" cy="250" r="70" fill="A2C" opacity="0.20"/>',
    '<rect x="930" y="80" width="60" height="340" rx="10" fill="ACC" opacity="0.25"/><rect x="800" y="210" width="320" height="60" rx="10" fill="A2C" opacity="0.25"/>',
    '<path d="M800,150 Q960,50 1120,150 Q960,250 800,150Z" fill="ACC" opacity="0.2"/><path d="M800,300 Q960,200 1120,300 Q960,400 800,300Z" fill="A2C" opacity="0.2"/>',
]

api_key = os.environ.get("GEMINI_API_KEY", "")
scenes = sorted(pathlib.Path("scenes").glob("scene_*.txt"))
total = len(scenes)

for i, f in enumerate(scenes):
    texto = f.read_text(encoding="utf-8").strip()
    info = None

    if api_key:
        try:
            prompt = (
                "Analisa esta cena de video educativo e responde APENAS com JSON valido sem markdown:\n"
                + texto + "\n\n"
                + '{"titulo":"titulo curto max 5 palavras","icone":"emoji relevante",'
                + '"tipo":"intro|passos|formula|comparacao|exemplo|valores|encerramento",'
                + '"palavras_chave":["t1","t2","t3"]}'
            )
            body = json.dumps({
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"maxOutputTokens": 200, "temperature": 0.3}
            }).encode("utf-8")
            url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=" + api_key
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read())
            raw = data["candidates"][0]["content"]["parts"][0]["text"].strip()
            raw = raw.strip("`").replace("json\n", "").replace("json", "").strip()
            info = json.loads(raw)
            print("Cena {}: [{}] {} {}".format(i+1, info.get("tipo","?"), info.get("titulo","?"), info.get("icone","")))
        except Exception as e:
            print("Gemini falhou cena {}: {}".format(i+1, e))
            info = None
    else:
        print("Sem GEMINI_API_KEY - fallback cena {}".format(i+1))

    if not info:
        info = {"titulo": texto[:35], "icone": "🔬", "tipo": "intro", "palavras_chave": []}

    tipo  = info.get("tipo", "intro")
    cores = PALETAS.get(tipo, ["#0e1116", "#5eead4", "#38bdf8"])
    bg, acc, a2 = cores[0], cores[1], cores[2]
    icone    = info.get("icone", "🔬")
    titulo   = hl.escape(info.get("titulo", "Cena " + str(i+1)))
    palavras = info.get("palavras_chave", [])
    pct      = round((i + 1) / total * 100)
    bar_w    = pct * 1280 // 100
    shape    = SHAPES[i % len(SHAPES)].replace("ACC", acc).replace("A2C", a2)

    # Quebrar texto em linhas
    linhas = []
    linha  = []
    for palavra in texto.split():
        linha.append(palavra)
        if len(" ".join(linha)) > 55:
            linhas.append(" ".join(linha[:-1]))
            linha = [palavra]
    if linha:
        linhas.append(" ".join(linha))
    linhas = linhas[:4]

    texto_svg = ""
    for j, l in enumerate(linhas):
        y = 460 + j * 46
        texto_svg += '<text x="80" y="{}" font-size="26" fill="#f0f0f0" opacity="0.85" font-family="Arial,sans-serif">{}</text>\n'.format(y, hl.escape(l))

    tags_svg = ""
    for j, kw in enumerate(palavras[:4]):
        tx = 80 + j * 185
        tags_svg += '<rect x="{}" y="395" width="170" height="34" rx="17" fill="{}" opacity="0.25"/>'.format(tx, acc)
        tags_svg += '<text x="{}" y="417" font-size="15" fill="{}" text-anchor="middle" font-family="Arial,sans-serif">{}</text>\n'.format(tx+85, acc, hl.escape(kw))

    # Montar HTML sem f-strings
    parts = [
        '<!doctype html><html><head><meta charset="utf-8">',
        '<style>*{margin:0;padding:0;box-sizing:border-box}',
        'body{width:1280px;height:720px;overflow:hidden;background:' + bg + '}',
        'svg{position:absolute;top:0;left:0}</style></head><body>',
        '<svg width="1280" height="720" xmlns="http://www.w3.org/2000/svg">',
        '<defs>',
        '<linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">',
        '<stop offset="0%" style="stop-color:' + bg + ';stop-opacity:1"/>',
        '<stop offset="100%" style="stop-color:' + acc + '22;stop-opacity:1"/>',
        '</linearGradient>',
        '<linearGradient id="b" x1="0%" y1="0%" x2="100%" y2="0%">',
        '<stop offset="0%" style="stop-color:' + acc + ';stop-opacity:1"/>',
        '<stop offset="100%" style="stop-color:' + a2 + ';stop-opacity:1"/>',
        '</linearGradient></defs>',
        '<rect width="1280" height="720" fill="url(#g)"/>',
        shape,
        '<rect x="40" y="80" width="6" height="380" rx="3" fill="url(#b)" opacity="0.9"/>',
        '<text x="80" y="128" font-size="15" fill="' + acc + '" font-family="Arial,sans-serif" font-weight="bold" letter-spacing="4">CENA ' + str(i+1) + ' / ' + str(total) + '</text>',
        '<text x="80" y="210" font-size="56" font-family="serif">' + icone + '</text>',
        '<text x="150" y="210" font-size="32" fill="#f8f8f8" font-family="Arial,sans-serif" font-weight="bold">' + titulo + '</text>',
        '<line x1="80" y1="228" x2="720" y2="228" stroke="' + acc + '" stroke-width="1.5" opacity="0.4"/>',
        tags_svg,
        texto_svg,
        '<rect x="0" y="700" width="1280" height="20" fill="' + bg + '"/>',
        '<rect x="0" y="700" width="' + str(bar_w) + '" height="20" fill="url(#b)" opacity="0.85"/>',
        '<text x="10" y="715" font-size="12" fill="#f0f0f0" font-family="Arial,sans-serif">' + str(pct) + '%</text>',
        '</svg></body></html>',
    ]

    f.with_suffix(".html").write_text("".join(parts), encoding="utf-8")
    print("  Slide {}/{} OK".format(i+1, total))

print("Todos os slides gerados.")
