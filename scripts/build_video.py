import subprocess, pathlib, sys, os

wavs = sorted(pathlib.Path("scenes").glob("scene_*.wav"))
if not wavs:
    print("ERRO: Nenhum WAV encontrado!", file=sys.stderr)
    sys.exit(1)

# Gerar lista concat de imagens
lines = []
total_dur = 0.0
for wav in wavs:
    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(wav)
    ]).strip())
    total_dur += dur
    png = wav.with_suffix(".png").name
    lines.append("file 'scenes/" + png + "'")
    lines.append("duration " + "{:.3f}".format(dur))

# FFmpeg precisa de um ultimo file duplicado para o concat de imagens
lines.append("file 'scenes/" + wavs[-1].with_suffix(".png").name + "'")
pathlib.Path("concat.txt").write_text("\n".join(lines))

# Gerar lista concat de audio
pathlib.Path("audio_concat.txt").write_text(
    "".join("file '" + str(w.resolve()) + "'\n" for w in wavs)
)

print("Total: {:.1f}s ({} cenas)".format(total_dur, len(wavs)))

# Juntar audio
subprocess.run([
    "ffmpeg", "-y", "-f", "concat", "-safe", "0",
    "-i", "audio_concat.txt", "-c", "copy", "narration.wav"
], check=True)

# Montar video
subprocess.run([
    "ffmpeg", "-y",
    "-f", "concat", "-safe", "0", "-i", "concat.txt",
    "-i", "narration.wav",
    "-c:v", "libx264", "-preset", "medium", "-crf", "22",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "128k",
    "-shortest", "-movflags", "+faststart",
    "final.mp4"
], check=True)

size = pathlib.Path("final.mp4").stat().st_size
print("final.mp4: {:.1f} MB".format(size / 1e6))
