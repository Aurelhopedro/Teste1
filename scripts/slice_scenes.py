import os, re, pathlib, unicodedata

def limpar(texto):
    texto = unicodedata.normalize("NFC", texto)
    sub = {
        0x0131: "i",  0x0130: "I",
        0x2018: "'",  0x2019: "'",  0x201A: "'",  0x201B: "'",
        0x201C: '"',  0x201D: '"',  0x201E: '"',  0x201F: '"',
        0x2013: "-",  0x2014: "-",  0x2015: "-",
        0x00AD: "",   0x00A0: " ",  0x2026: "...", 0x2022: "-",
    }
    return "".join(
        sub.get(ord(c), c) for c in texto
        if not (unicodedata.category(c).startswith("C") and c not in "\n\r\t")
        and ord(c) <= 0xFFFF
    )

raw = os.environ["GUIAO"]

# Substituir \n literal (texto "barra n") por newline real
raw = raw.replace("\\n", "\n")

text = limpar(raw)

# Tentar separar por linha em branco primeiro
scenes = [s.strip() for s in re.split(r"\n\s*\n", text) if s.strip()]

# Se so ficou 1 cena, tentar separar por frases longas (ponto final + maiuscula)
if len(scenes) <= 1 and len(text) > 200:
    # Separar em frases e agrupar de 2 em 2
    frases = re.split(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÀÂÊÔÃÕ])', text)
    if len(frases) > 1:
        # Agrupar frases em blocos de ~150 palavras
        scenes = []
        bloco = []
        contagem = 0
        for frase in frases:
            palavras = len(frase.split())
            bloco.append(frase)
            contagem += palavras
            if contagem >= 60:
                scenes.append(" ".join(bloco))
                bloco = []
                contagem = 0
        if bloco:
            scenes.append(" ".join(bloco))

# Fallback: texto unico
if not scenes:
    scenes = [text.strip()]

pathlib.Path("scenes").mkdir(exist_ok=True)

for i, s in enumerate(scenes):
    pathlib.Path("scenes/scene_{:03d}.txt".format(i)).write_text(s, encoding="utf-8")
    print("Cena {:03d} ({} palavras): {}".format(i, len(s.split()), s[:60]))

print("Total: {} cenas".format(len(scenes)))
pathlib.Path("scenes/total.txt").write_text(str(len(scenes)))
