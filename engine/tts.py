import pathlib, json, unicodedata, soundfile as sf
from kokoro_onnx import Kokoro

def sanitizar(t):
    t = unicodedata.normalize("NFC", t)
    sub = {0x2018:"'",0x2019:"'",0x201C:'"',0x201D:'"',0x2013:"-",0x2014:"-",0x00AD:"",0x00A0:" ",0x2026:"...",0x2022:"-"}
    return "".join(sub.get(ord(c),c) for c in t if not (unicodedata.category(c).startswith("C") and c not in "\n\r\t") and ord(c)<=0xFFFF)

def run():
    kokoro = Kokoro("/tmp/kokoro-models/kokoro-v1.0.onnx", "/tmp/kokoro-models/voices-v1.0.bin")
    meta = json.loads(pathlib.Path("cenas/meta.json").read_text())
    for m in meta:
        i = m["index"]
        samples, sr = kokoro.create(sanitizar(m["texto"]), voice="pm_alex", speed=1.0, lang="pt-br")
        wav = pathlib.Path("cenas/cena_{:03d}.wav".format(i))
        sf.write(str(wav), samples, sr)
        print("Audio cena {}: {} bytes".format(i+1, wav.stat().st_size))
    print("TTS concluido.")

if __name__ == "__main__":
    run()
