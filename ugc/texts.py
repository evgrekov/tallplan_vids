# /// script
# dependencies = ["pillow"]
# ///
"""UGC "Ridiculous Texts from my …" (1-to-1 remake of the mukbang texts ref): the channel face eats on camera (raw Omni clips back
to back, only scaled) while he reads a text chat out loud (one Gemini TTS voice); a white title on top and the current message
as an iMessage bubble (grey = them, blue = me) on a black card, each shown while its line is read. No app (G31 count).

  uv run texts.py <work>/spec.json   -> <work>/final.mp4
  spec: title, voice, style, clips [...], msgs [[them|me, text], ...]
  First run (or a new line) only makes the voice and prints how long the Omni clips must cover.
"""
import json, pathlib, subprocess, sys, textwrap, wave
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "slides"))
from kit import W, H, font, gspeech

spec_f = pathlib.Path(sys.argv[1]).resolve()
spec, d = json.loads(spec_f.read_text()), spec_f.parent
msgs = spec["msgs"]

# voice: one TTS per message (cached by text), 0.25 s air after each; the lines' lengths set when each bubble shows
pcm = []
for i, (_, t) in enumerate(msgs):
    f, tf = d / f"voice{i}.pcm", d / f"voice{i}.txt"
    if not f.exists() or tf.read_text() != f"{spec.get('speed', 1.0)} {t}":
        print(f"🗣️  {t}", flush=True)
        f.write_bytes(gspeech(t, spec["style"], spec["voice"], spec.get("speed", 1.0))); tf.write_text(f"{spec.get('speed', 1.0)} {t}")
    pcm.append(f.read_bytes() + bytes(int(24000 * 0.25) * 2))
dur = [len(b) / 48000 for b in pcm]
with wave.open(str(d / "voice.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(b"".join(pcm))
T = sum(dur) + 0.2
print(f"⏱️  {T:.1f}s (" + ", ".join(f"{x:.1f}" for x in dur) + ")", flush=True)
missing = [c for c in spec["clips"] if not (d / c).exists()]
if missing: sys.exit(f"⏸️  make the Omni clips first: {missing}")

# title (ref: two white lines up top) + one card per message (ref: black card, the bubble centered on it)
im = Image.new("RGBA", (W, H)); dr = ImageDraw.Draw(im)
for k, l in enumerate(spec["title"].split("\n")):
    assert font(72, 800).getlength(l) <= W * 0.8, f"title wider than 80%: {l}"
    dr.text((W / 2, 330 + 96 * k), l, font=font(72, 800), fill="white", anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0, 120))
im.save(d / "title.png")
f, lh = font(42, 500), 56
for i, (who, t) in enumerate(msgs):
    lines = textwrap.wrap(t, 26)
    bw = max(f.getlength(l) for l in lines) + 64; bh = lh * len(lines) + 40
    ch = bh + 110; cy = H * 0.76 - ch / 2  # as low as the safe zone allows (G20), so the mouth and the food stay visible
    c = Image.new("RGBA", (W, H)); cd = ImageDraw.Draw(c)
    cd.rectangle((150, cy - ch / 2, W - 150, cy + ch / 2), fill="black")
    cd.rounded_rectangle((W / 2 - bw / 2, cy - bh / 2, W / 2 + bw / 2, cy + bh / 2), 36, fill=(10, 132, 255) if who == "me" else (58, 58, 60))
    for k, l in enumerate(lines): cd.text((W / 2 - bw / 2 + 32, cy - bh / 2 + 20 + lh * k), l, font=f, fill="white")
    c.save(d / f"msg{i}.png")

n, at = len(spec["clips"]), [sum(dur[:i]) for i in range(len(msgs) + 1)]
ins = sum([["-i", d / c] for c in spec["clips"]], []) + ["-loop", "1", "-i", d / "title.png"] + sum([["-loop", "1", "-i", d / f"msg{i}.png"] for i in range(len(msgs))], [])
vf = ("".join(f"[{i}]scale={W}:{H},setsar=1,fps=30[c{i}];" for i in range(n)) + "".join(f"[c{i}]" for i in range(n))
      + f"concat=n={n}:v=1:a=0,trim=0:{T:.2f}[v0];[v0][{n}]overlay=shortest=1[v1];"
      + "".join(f"[v{i + 1}][{n + 1 + i}]overlay=enable='between(t,{at[i]:.2f},{(at[i + 1] if i < len(msgs) - 1 else T):.2f})':shortest=1[v{i + 2}];" for i in range(len(msgs))))
subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, ins), "-i", d / "voice.wav", "-filter_complex",
                vf + f"[v{len(msgs) + 1}]format=yuv420p[v];[{n + 1 + len(msgs)}:a]apad,atrim=0:{T:.2f},loudnorm=I=-14:TP=-1,aresample=48000[a]",
                "-map", "[v]", "-map", "[a]", "-t", f"{T:.2f}", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", d / "final.mp4"], check=True)
print(f"✅ {d / 'final.mp4'} · {T:.1f}s")
