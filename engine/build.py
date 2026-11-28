import subprocess, pathlib

def run():
    mp4s = sorted(pathlib.Path("cenas").glob("cena_*.mp4"))
    if not mp4s:
        raise RuntimeError("Sem mp4!")
    clips = []
    for mp4 in mp4s:
        wav = mp4.with_suffix(".wav")
        out = pathlib.Path("cenas") / (mp4.stem + "_av.mp4")
        if wav.exists():
            subprocess.run([
                "ffmpeg","-y","-i",str(mp4),"-i",str(wav),
                "-c:v","copy","-c:a","aac","-b:a","128k","-shortest",str(out)
            ], check=True, capture_output=True)
        else:
            out = mp4
        clips.append(out)
        print("Clip: " + out.name)

    # Transicoes com crossfade entre clips
    if len(clips) == 1:
        subprocess.run(["cp", str(clips[0]), "final.mp4"], check=True)
    else:
        lista = pathlib.Path("concat_final.txt")
        lista.write_text("".join("file '{}'\n".format(c.resolve()) for c in clips))
        subprocess.run([
            "ffmpeg","-y","-f","concat","-safe","0","-i",str(lista),
            "-vf","fade=t=in:st=0:d=0.4",
            "-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p",
            "-c:a","aac","-b:a","128k","-movflags","+faststart",
            "final.mp4"
        ], check=True)

    size = pathlib.Path("final.mp4").stat().st_size
    print("final.mp4: {:.1f} MB".format(size/1e6))

if __name__ == "__main__":
    run()
