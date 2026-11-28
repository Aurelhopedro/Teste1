import os, re, json, pathlib, unicodedata, urllib.request

def limpar(t):
    t = unicodedata.normalize("NFC", t)
    sub = {0x2018:"'",0x2019:"'",0x201C:'"',0x201D:'"',0x2013:"-",0x2014:"-",0x00AD:"",0x00A0:" ",0x2026:"...",0x2022:"-"}
    return "".join(sub.get(ord(c),c) for c in t if not (unicodedata.category(c).startswith("C") and c not in "\n\r\t") and ord(c)<=0xFFFF)

PALETAS = {
    "intro":           {"bg":"#050d1a","ac":"#38bdf8","a2":"#5eead4","shape":"orb"},
    "desenvolvimento": {"bg":"#0a0a1a","ac":"#818cf8","a2":"#c084fc","shape":"hex"},
    "destaque":        {"bg":"#0f0a1a","ac":"#e879f9","a2":"#c084fc","shape":"tri"},
    "dados":           {"bg":"#071a0f","ac":"#34d399","a2":"#22d3ee","shape":"grid"},
    "exemplo":         {"bg":"#0a0f1a","ac":"#60a5fa","a2":"#818cf8","shape":"cross"},
    "conclusao":       {"bg":"#050d1a","ac":"#5eead4","a2":"#38bdf8","shape":"orb"},
}

def run(texto_raw, api_key=""):
    texto = limpar(texto_raw)
    paragrafos = [s.strip() for s in re.split(r"\n\s*\n", texto) if s.strip()]
    pathlib.Path("cenas").mkdir(exist_ok=True)
    meta = []

    for i, p in enumerate(paragrafos):
        info = None
        if api_key:
            try:
                prompt = ("Analisa este paragrafo de video e responde APENAS com JSON valido sem markdown:\n" + p + "\n\n"
                    + '{"titulo":"max 4 palavras","icone":"1 emoji","tipo":"intro|desenvolvimento|destaque|dados|exemplo|conclusao","palavras_chave":["t1","t2","t3"],"animacao":"fade|slide|zoom|pulse"}')
                body = json.dumps({"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"maxOutputTokens":200,"temperature":0.3}}).encode()
                url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=" + api_key
                req = urllib.request.Request(url, data=body, headers={"Content-Type":"application/json"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    data = json.loads(r.read())
                raw = data["candidates"][0]["content"]["parts"][0]["text"].strip().strip("`").replace("json\n","").strip()
                info = json.loads(raw)
                print("Cena {}: {} {} [{}]".format(i+1, info.get("tipo","?"), info.get("icone",""), info.get("titulo","")))
            except Exception as e:
                print("Gemini falhou cena {}: {}".format(i+1, e))
        if not info:
            info = {"titulo":p[:30],"icone":"✨","tipo":"desenvolvimento","palavras_chave":[],"animacao":"fade"}
        tipo = info.get("tipo","desenvolvimento")
        pal = PALETAS.get(tipo, PALETAS["desenvolvimento"])
        info.update(pal)
        info["texto"] = p
        info["index"] = i
        info["total"] = len(paragrafos)
        meta.append(info)
        pathlib.Path("cenas/cena_{:03d}.txt".format(i)).write_text(p, encoding="utf-8")

    pathlib.Path("cenas/meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    print("Planner: {} cenas".format(len(meta)))
    return meta

if __name__ == "__main__":
    texto = os.environ.get("TEXTO","")
    api_key = os.environ.get("GEMINI_API_KEY","")
    run(texto, api_key)
