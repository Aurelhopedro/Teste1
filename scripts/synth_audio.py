import pathlib, sys, unicodedata
import soundfile as sf
from kokoro_onnx import Kokoro

MODEL  = "/tmp/kokoro-models/kokoro-v1.0.onnx"
VOICES = "/tmp/kokoro-models/voices-v1.0.bin"
VOICE  = "pm_alex"
LANG   = "pt-br"

kokoro = Kokoro(MODEL, VOICES)

def sanitizar(texto):
    texto = unicodedata.normalize("NFC", texto)
    sub = {
        0x2018: "'",  0x2019: "'",  0x201C: '"',  0x201D: '"',
        0x2013: "-",  0x2014: "-",  0x00AD: "",   0x00A0: " ",
        0x2026: "...", 0x2022: "-",
    }
    return "".join(
        sub.get(ord(c), c) for c in texto
        if not (unicodedata.category(c).startswith("C") and c not in "\n\r\t")
        and ord(c) <= 0xFFFF
    )

cenas = sorted(pathlib.Path("scenes").glob("scene_*.txt"))
erros = []

for cena in cenas:
    texto = sanitizar(cena.read_text(encoding="utf-8"))
    wav = cena.with_suffix(".wav")
    print("Sintetizar: " + cena.name)
    try:
        samples, sr = kokoro.create(texto, voice=VOICE, speed=1.0, lang=LANG)
        sf.write(str(wav), samples, sr)
        print("  OK: " + str(wav.stat().st_size) + " bytes")
    except Exception as e:
        print("  ERRO: " + str(e), file=sys.stderr)
        erros.append(cena.name)

if erros:
    print("Falharam: " + str(erros), file=sys.stderr)
    sys.exit(1)

print("Todas as " + str(len(cenas)) + " cenas sintetizadas.")
