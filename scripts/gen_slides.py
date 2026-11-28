import os, json, pathlib, urllib.request, sys, html as hl

api_key = os.environ.get("GEMINI_API_KEY", "")
scenes = sorted(pathlib.Path("scenes").glob("scene_*.txt"))
total = len(scenes)

SYSTEM_PROMPT = (
    "Es um designer especialista em videos educativos medicos de ALTISSIMA qualidade.\n"
    "O resultado deve parecer um slide profissional da Khan Academy ou 3Blue1Brown.\n"
    "Para cada cena, crias uma pagina HTML 1280x720px completa e visualmente rica.\n\n"
    "REGRAS ABSOLUTAS:\n"
    "1. Retorna APENAS HTML. Sem texto antes ou depois. Sem markdown. Sem ```.\n"
    "2. body tem width:1280px; height:720px; overflow:hidden. NUNCA ultrapasses 720px de altura.\n"
    "3. Titulos: 52-68px. Texto de corpo: 24-28px MINIMO. Nao uses menos de 20px em nada.\n"
    "4. Usa CSS @keyframes: fadeIn, slideIn, pulse, glow. Faz os elementos entrarem com animacao.\n"
    "5. Usa SVG inline para elementos visuais: graficos, escalas, diagramas, setas, anatomia.\n"
    "6. Fundo escuro sempre. Cores vibrantes: #00d4ff, #7c3aed, #10b981, #f59e0b, #ef4444.\n"
    "7. Barra de progresso na base (height:6px).\n"
    "8. Divide o slide em 2 zonas: esquerda (texto+titulos) e direita (visual SVG).\n\n"
    "ELEMENTOS VISUAIS OBRIGATORIOS por tipo de conteudo:\n"
    "- Valores numericos (pH 7.4, PaCO2 40): escala horizontal colorida com marcador\n"
    "- Comparacao (normal vs anormal): dois cards lado a lado com cores diferentes\n"
    "- Processo/passos: fluxograma com setas SVG numerado\n"
    "- Conceito anatomico: SVG simplificado do orgao relevante\n"
    "- Formula/equacao: caixa com glow e fonte grande\n"
    "- Lista de criterios: cards empilhados com icones e numeros\n"
    "- Sem categoria clara: 3 cards grandes com icone + texto curto cada\n\n"
    "ESTRUTURA HTML MINIMA ESPERADA:\n"
    "<!doctype html><html><head><meta charset=\"utf-8\"><style>\n"
    "* { margin:0; padding:0; box-sizing:border-box; }\n"
    "body { width:1280px; height:720px; overflow:hidden; background:#0a0e1a; "
    "font-family:'Segoe UI',Arial,sans-serif; color:#f8fafc; }\n"
    "@keyframes fadeIn { from{opacity:0;transform:translateY(24px)} to{opacity:1;transform:translateY(0)} }\n"
    "/* mais estilos */\n"
    "</style></head><body>\n"
    "<!-- layout em flex: esquerda texto, direita SVG -->\n"
    "</body></html>"
)

def chamar_gemini(prompt):
    if not api_key:
        return None
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"maxOutputTokens": 8192, "temperature": 0.7}
    }).encode("utf-8")
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-2.0-flash:generateContent?key=" + api_key
    )
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = json.loads(resp.read())
        raw = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        # Remover blocos markdown
        if raw.startswith("```"):
            lines = raw.split("\n")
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
    pct = round((i + 1) / total * 100)
    bar_w = pct * 1280 // 100

    # Partir texto em frases
    import re
    frases = re.split(r'(?<=[.!?])\s+', texto)
    frases = [f.strip() for f in frases if f.strip()][:5]

    items_html = ""
    for j, frase in enumerate(frases):
        cores = ["#00d4ff", "#7c3aed", "#10b981", "#f59e0b", "#ef4444"]
        cor = cores[j % len(cores)]
        items_html += (
            '<div style="display:flex;align-items:flex-start;gap:16px;margin-bottom:18px;">'
            '<div style="min-width:36px;height:36px;border-radius:50%;background:' + cor + '22;'
            'border:2px solid ' + cor + ';display:flex;align-items:center;justify-content:center;'
            'font-size:18px;font-weight:800;color:' + cor + ';">' + str(j+1) + '</div>'
            '<div style="font-size:22px;color:#e2e8f0;line-height:1.5;padding-top:4px;">' + hl.escape(frase) + '</div>'
            '</div>\n'
        )

    return (
        '<!doctype html><html><head><meta charset="utf-8"><style>'
        '*{margin:0;padding:0;box-sizing:border-box}'
        'body{width:1280px;height:720px;overflow:hidden;background:#0a0e1a;'
        'font-family:"Segoe UI",Arial,sans-serif;color:#f8fafc;display:flex;}'
        '@keyframes fadeIn{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:translateY(0)}}'
        '@keyframes pulse{0%,100%{opacity:0.6}50%{opacity:1}}'
        '.left{width:700px;padding:60px 50px;animation:fadeIn 0.8s ease;display:flex;flex-direction:column;justify-content:center;}'
        '.right{flex:1;display:flex;align-items:center;justify-content:center;}'
        '.badge{font-size:14px;letter-spacing:5px;color:#00d4ff;font-weight:700;margin-bottom:16px;}'
        '.title{font-size:46px;font-weight:800;line-height:1.2;margin-bottom:12px;'
        'background:linear-gradient(135deg,#00d4ff,#7c3aed);-webkit-background-clip:text;-webkit-text-fill-color:transparent;}'
        '.divider{width:80px;height:5px;background:linear-gradient(90deg,#00d4ff,#7c3aed);border-radius:3px;margin-bottom:28px;}'
        '.progress{position:absolute;bottom:0;left:0;width:100%;height:6px;background:#1e293b;}'
        '.bar{height:6px;background:linear-gradient(90deg,#00d4ff,#7c3aed);width:' + str(bar_w) + 'px;}'
        '.pct{position:absolute;bottom:14px;right:20px;font-size:14px;color:#475569;font-weight:600;}'
        '</style></head><body>'
        '<div class="left">'
        '<div class="badge">CENA ' + str(i+1) + ' DE ' + str(total) + '</div>'
        '<div class="title">Conceito Chave</div>'
        '<div class="divider"></div>'
        + items_html +
        '</div>'
        '<div class="right">'
        '<svg width="440" height="440" viewBox="0 0 440 440">'
        '<circle cx="220" cy="220" r="180" fill="none" stroke="#00d4ff" stroke-width="1.5" opacity="0.2" stroke-dasharray="8 6"/>'
        '<circle cx="220" cy="220" r="130" fill="none" stroke="#7c3aed" stroke-width="2" opacity="0.3"/>'
        '<circle cx="220" cy="220" r="80" fill="#00d4ff" opacity="0.08"/>'
        '<circle cx="220" cy="220" r="80" fill="none" stroke="#00d4ff" stroke-width="2" opacity="0.5"/>'
        '<text x="220" y="200" text-anchor="middle" font-size="56" fill="#00d4ff" opacity="0.9">🧠</text>'
        '<text x="220" y="260" text-anchor="middle" font-size="20" fill="#94a3b8" font-family="Arial">Analise Clinica</text>'
        '</svg>'
        '</div>'
        '<div class="progress"><div class="bar"></div></div>'
        '<div class="pct">' + str(pct) + '%</div>'
        '</body></html>'
    )

for i, f in enumerate(scenes):
    texto = f.read_text(encoding="utf-8").strip()
    pct = round((i + 1) / total * 100)
    print("Gerando slide {}/{}: {}...".format(i+1, total, texto[:60]))

    prompt = (
        SYSTEM_PROMPT + "\n\n"
        "---\n"
        "CENA " + str(i+1) + " DE " + str(total) + " | PROGRESSO: " + str(pct) + "%\n\n"
        "TEXTO NARRADO DESTA CENA:\n" + texto + "\n\n"
        "INSTRUCOES:\n"
        "- Identifica o tipo de conteudo e usa o elemento visual adequado (escala, fluxograma, cards, etc)\n"
        "- Texto de corpo MINIMO 24px\n"
        "- Barra de progresso em " + str(pct) + "%\n"
        "- Nao repitas o texto palavra por palavra. Resume em titulos curtos e usa SVG para explicar.\n"
        "- RETORNA APENAS O HTML COMPLETO."
    )

    html = chamar_gemini(prompt)

    if html and "<!doctype" in html.lower():
        print("  Gemini OK: " + str(len(html)) + " chars")
    else:
        print("  Fallback slide " + str(i+1))
        html = fallback_slide(i, total, texto)

    f.with_suffix(".html").write_text(html, encoding="utf-8")
    print("  Guardado: scene_{:03d}.html".format(i))

print("Todos os " + str(total) + " slides gerados.")
