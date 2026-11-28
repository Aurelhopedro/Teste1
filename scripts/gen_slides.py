import os, json, pathlib, urllib.request, sys, html as hl

api_key = os.environ.get("GEMINI_API_KEY", "")
scenes = sorted(pathlib.Path("scenes").glob("scene_*.txt"))
total = len(scenes)

SYSTEM_PROMPT = """Es um designer especialista em videos educativos medicos de alta qualidade.
Para cada cena de um video narrado, crias uma pagina HTML 1280x720px completa e visualmente rica.

REGRAS OBRIGATORIAS:
1. Retorna APENAS o codigo HTML completo. Nenhum texto antes ou depois. Nenhum markdown.
2. A pagina tem EXATAMENTE 1280px de largura e 720px de altura. Sem scroll. Overflow hidden.
3. USA CSS animations (@keyframes) para dar vida aos elementos - entradas suaves, pulsos, brilhos.
4. USA SVG inline para: diagramas, graficos de barras, escalas, setas, moleculas, anatomia simplificada, fluxogramas.
5. NUNCA uses so texto num fundo. Cada slide deve ter pelo menos 3 elementos visuais distintos.
6. Fundo SEMPRE escuro (nunca branco).
7. Tipografia: titulos grandes (48-64px), subtitulos medios (24-32px), corpo pequeno (18-20px).
8. Cores vibrantes e contrastantes. Usa gradientes CSS.
9. Barra de progresso na base com a percentagem correta.
10. O slide deve EXPLICAR visualmente o conceito, nao apenas repetir o texto.

TIPOS DE ELEMENTOS QUE DEVES USAR (escolhe os mais adequados ao conteudo):
- Escala visual (ex: escala de pH com cores do vermelho ao azul)
- Diagrama de setas e fluxo (ex: processo respiratorio)
- Tabela comparativa visual com icones
- Grafico de barras SVG com valores reais
- Equacao destacada em caixa com glow
- Lista de passos numerados com icones coloridos
- Dois lados (normal vs anormal) com cores diferentes
- Anatomia simplificada em SVG (pulmao, coracao, rim)
- Timeline/linha do tempo
- Cards com icones grandes

PALETA DE CORES SUGERIDA (podes variar):
- Fundos: #0a0e1a, #0d1117, #0f0c29, #0a1628
- Destaques: #00d4ff, #7c3aed, #10b981, #f59e0b, #ef4444
- Texto: #f8fafc, #e2e8f0
- Gradientes: linear-gradient(135deg, #667eea 0%, #764ba2 100%)

EXEMPLO de estrutura minima:
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 1280px; height: 720px; overflow: hidden; background: #0a0e1a; font-family: 'Segoe UI', Arial, sans-serif; }
/* animacoes e estilos aqui */
</style>
</head>
<body>
<!-- conteudo visual rico aqui -->
</body>
</html>"""

def chamar_gemini(prompt):
    if not api_key:
        return None
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "maxOutputTokens": 8192,
            "temperature": 0.7
        }
    }).encode("utf-8")
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-2.0-flash:generateContent?key=" + api_key
    )
    req = urllib.request.Request(
        url, data=body,
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read())
        raw = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        # Remover blocos markdown se existirem
        if raw.startswith("```"):
            lines = raw.split("\n")
            # remover primeira e ultima linha se forem ```
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            raw = "\n".join(lines)
        return raw
    except Exception as e:
        print("  Erro Gemini: " + str(e))
        return None

def fallback_slide(i, total, texto):
    """Slide de fallback rico caso o Gemini falhe"""
    pct = round((i + 1) / total * 100)
    bar_w = pct * 1280 // 100
    linhas = []
    linha = []
    for p in texto.split():
        linha.append(p)
        if len(" ".join(linha)) > 50:
            linhas.append(" ".join(linha[:-1]))
            linha = [p]
    if linha:
        linhas.append(" ".join(linha))

    texto_items = ""
    for j, l in enumerate(linhas[:6]):
        texto_items += (
            '<div style="background:rgba(0,212,255,0.08);border-left:3px solid #00d4ff;'
            'padding:10px 16px;margin-bottom:8px;border-radius:4px;font-size:19px;color:#e2e8f0;">'
            + hl.escape(l) + "</div>\n"
        )

    return (
        '<!doctype html><html><head><meta charset="utf-8"><style>'
        '* {margin:0;padding:0;box-sizing:border-box}'
        'body {width:1280px;height:720px;overflow:hidden;background:#0a0e1a;'
        'font-family:"Segoe UI",Arial,sans-serif;}'
        '@keyframes fadeIn {from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}'
        '.container {display:flex;height:100%;}'
        '.left {width:680px;padding:60px 50px;animation:fadeIn 0.8s ease;}'
        '.right {width:600px;display:flex;align-items:center;justify-content:center;}'
        '.badge {font-size:13px;letter-spacing:4px;color:#00d4ff;font-weight:700;margin-bottom:20px;}'
        '.title {font-size:38px;font-weight:800;color:#f8fafc;line-height:1.2;margin-bottom:30px;}'
        '.divider {width:60px;height:4px;background:linear-gradient(90deg,#00d4ff,#7c3aed);'
        'border-radius:2px;margin-bottom:28px;}'
        '.progress-bar {position:absolute;bottom:0;left:0;height:5px;background:#0d1117;width:100%;}'
        '.progress-fill {height:5px;background:linear-gradient(90deg,#00d4ff,#7c3aed);'
        'width:' + str(bar_w) + 'px;}'
        '.pct {position:absolute;bottom:10px;left:10px;font-size:12px;color:#64748b;}'
        '</style></head><body>'
        '<div class="container">'
        '<div class="left">'
        '<div class="badge">CENA ' + str(i+1) + ' / ' + str(total) + '</div>'
        '<div class="title">🔬 Conceito Chave</div>'
        '<div class="divider"></div>'
        + texto_items +
        '</div>'
        '<div class="right">'
        '<svg width="400" height="400" viewBox="0 0 400 400">'
        '<circle cx="200" cy="200" r="150" fill="none" stroke="#00d4ff" stroke-width="2" opacity="0.3"/>'
        '<circle cx="200" cy="200" r="100" fill="none" stroke="#7c3aed" stroke-width="2" opacity="0.4"/>'
        '<circle cx="200" cy="200" r="50" fill="#00d4ff" opacity="0.2"/>'
        '<text x="200" y="208" text-anchor="middle" font-size="40" fill="#00d4ff">🔬</text>'
        '</svg>'
        '</div>'
        '</div>'
        '<div class="progress-bar"><div class="progress-fill"></div></div>'
        '<div class="pct">' + str(pct) + '%</div>'
        '</body></html>'
    )

for i, f in enumerate(scenes):
    texto = f.read_text(encoding="utf-8").strip()
    pct = round((i + 1) / total * 100)
    print("Gerando slide {}/{}: {}...".format(i+1, total, texto[:50]))

    prompt = (
        SYSTEM_PROMPT + "\n\n"
        "---\n"
        "CENA " + str(i+1) + " DE " + str(total) + " | PROGRESSO: " + str(pct) + "%\n\n"
        "TEXTO NARRADO:\n" + texto + "\n\n"
        "Cria agora o HTML completo 1280x720px para esta cena. "
        "A barra de progresso deve mostrar " + str(pct) + "%. "
        "Foca em representar o conceito VISUALMENTE com SVG e CSS animations. "
        "Se houver valores numericos, faz graficos. "
        "Se houver comparacoes, faz dois lados. "
        "Se houver um processo, faz um fluxograma ou setas. "
        "RETORNA APENAS O HTML."
    )

    html = chamar_gemini(prompt)

    if html and "<!doctype" in html.lower():
        print("  OK: Gemini gerou " + str(len(html)) + " chars")
    else:
        print("  Fallback: usando slide local")
        html = fallback_slide(i, total, texto)

    f.with_suffix(".html").write_text(html, encoding="utf-8")

print("Todos os " + str(total) + " slides gerados.")
