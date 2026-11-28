import pathlib, urllib.request, sys

BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
files = {
    "kokoro-v1.0.onnx": BASE + "/kokoro-v1.0.onnx",
    "voices-v1.0.bin":  BASE + "/voices-v1.0.bin",
}
dst = pathlib.Path("/tmp/kokoro-models")
dst.mkdir(parents=True, exist_ok=True)

for name, url in files.items():
    out = dst / name
    if out.exists() and out.stat().st_size > 1_000_000:
        print("Cache OK: " + name)
        continue
    print("A descarregar " + name + " ...")
    try:
        urllib.request.urlretrieve(url, out)
        print("  OK: " + str(round(out.stat().st_size / 1e6, 1)) + " MB")
    except Exception as e:
        print("ERRO: " + str(e), file=sys.stderr)
        sys.exit(1)

print("Modelos prontos.")
