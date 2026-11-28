import pathlib, json, subprocess, sys

def run():
    wavs = sorted(pathlib.Path("cenas").glob("cena_*.wav"))
    for wav in wavs:
        nome = wav.stem
        out_json = wav.with_name(nome + "_words.json")
        print("Whisper: {}".format(wav.name))
        try:
            result = subprocess.run([
                "python3", "-m", "whisper_timestamped",
                str(wav),
                "--model", "tiny",
                "--language", "pt",
                "--output_format", "json",
                "--output_dir", str(wav.parent),
                "--verbose", "False"
            ], capture_output=True, text=True, timeout=120)

            # whisper_timestamped gera ficheiro .json com mesmo nome
            generated = wav.with_suffix(".json")
            if generated.exists():
                data = json.loads(generated.read_text())
                words = []
                for seg in data.get("segments", []):
                    for w in seg.get("words", []):
                        words.append({
                            "word": w.get("text","").strip(),
                            "start": w.get("start", 0),
                            "end": w.get("end", 0),
                        })
                out_json.write_text(json.dumps(words, ensure_ascii=False, indent=2))
                print("  {} palavras".format(len(words)))
            else:
                print("  AVISO: json nao gerado, usando fallback")
                out_json.write_text("[]")
        except Exception as e:
            print("  ERRO: {}".format(e))
            out_json.write_text("[]")

if __name__ == "__main__":
    run()
