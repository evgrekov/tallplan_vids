# /// script
# dependencies = ["pillow", "opencv-python-headless", "numpy"]
# ///
"""UGC phone demo (1-to-1 remake of a "WHEN did X get this update??" app demo ref): the channel face's shocked selfie hook
(Omni) → a hand holding a phone with a chroma-green screen (Omni) where the real TallPlan screen recordings from 04_assets
are keyed in frame by frame (perspective-fit to the green area, the thumb stays on top), one Gemini TTS voice over it all,
a Snapchat-style caption bar for the whole video, then our packshot (G31, G24–G29: real screens only).

  uv run phone.py <work>/spec.json   -> <work>/final.mp4
  spec: caption, voice, style, hook {react, say}, demo {clips [...], parts [{say, screen, ss, src}]}
  First run (or a new line) only makes the voice and prints the timings the Omni clips must cover.
"""
import json, pathlib, subprocess, sys, wave
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "slides"))
from kit import W, H, MUSIC, font, gspeech
from assemble import packshot

ASSETS = MUSIC.parent.parent / "04_assets/Screenshots/iOS/promo"
spec_f = pathlib.Path(sys.argv[1]).resolve()
spec, d = json.loads(spec_f.read_text()), spec_f.parent
hook, demo = spec["hook"], spec["demo"]
lines = [hook["say"]] + [p["say"] for p in demo["parts"]]

# voice: one TTS per line (cached by text), 0.15 s air after each, the lines' lengths set every cut
pcm = []
for i, l in enumerate(lines):
    f = d / f"voice{i}.pcm"
    if not f.exists() or (d / f"voice{i}.txt").read_text() != l:
        print(f"🗣️  {l}", flush=True)
        f.write_bytes(gspeech(l, spec["style"], spec["voice"], spec.get("speed", 1.0))); (d / f"voice{i}.txt").write_text(l)
    pcm.append(f.read_bytes() + bytes(int(24000 * 0.15) * 2))
dur = [len(b) / 48000 for b in pcm]
with wave.open(str(d / "voice.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(b"".join(pcm))
HOOK, DEMO = dur[0], sum(dur[1:])
print(f"⏱️  hook {HOOK:.1f}s, demo {DEMO:.1f}s (" + ", ".join(f"{x:.1f}" for x in dur[1:]) + ")", flush=True)
missing = [c for c in [hook["react"]] + demo["clips"] if not (d / c).exists()]
if missing: sys.exit(f"⏸️  make the Omni clips first: {missing}")

# caption bar (ref: Snapchat bar across the frame at 0.316 H, white text + emoji)
bar = Image.new("RGBA", (W, H)); dr = ImageDraw.Draw(bar)
cy, txt, emo = H * 0.316, spec["caption"].rstrip("😭"), spec["caption"].endswith("😭")
f = font(46, 500); tw = f.getlength(txt) + (56 if emo else 0)
assert tw <= W * 0.9 and cy - 44 >= 270, "caption bar off the safe zone (G20)"
dr.rectangle((0, cy - 44, W, cy + 44), fill=(0, 0, 0, 150))
dr.text((W / 2 - tw / 2, cy), txt, font=f, fill="white", anchor="lm")
if emo:  # Apple Color Emoji only renders at 160 px
    e = Image.new("RGBA", (180, 180)); ImageDraw.Draw(e).text((0, 0), "😭", font=ImageFont.truetype("/System/Library/Fonts/Apple Color Emoji.ttc", 160), embedded_color=True)
    bar.alpha_composite(e.crop(e.getbbox()).resize((50, 50)), (int(W / 2 + tw / 2 - 50), int(cy - 25)))
bar.save(d / "bar.png")

ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
# screen track: each part's recording slice sped to fit its line
ins = sum([["-ss", p["ss"], "-t", p["src"], "-i", ASSETS / p["screen"]] for p in demo["parts"]], [])
vf = "".join(f"[{i}]setpts=PTS*{dur[i + 1] / p['src']:.4f},fps=30,scale=660:1434,setsar=1,trim=0:{dur[i + 1]:.3f}[s{i}];" for i, p in enumerate(demo["parts"]))
ff(*ins, "-filter_complex", vf + "".join(f"[s{i}]" for i in range(len(demo["parts"]))) + f"concat=n={len(demo['parts'])}:v=1:a=0[v]", "-map", "[v]", "-an", d / "screen.mp4")
# phone background: Omni clips back to back (only scaled), cut to the demo length
n = len(demo["clips"])
ff(*sum([["-i", d / c] for c in demo["clips"]], []), "-filter_complex", "".join(f"[{i}]scale={W}:{H},setsar=1,fps=30[c{i}];" for i in range(n))
   + "".join(f"[c{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,trim=0:{DEMO:.3f}[v]", "-map", "[v]", d / "bg.mp4")

# key the green screen: perspective-fit each screen frame into the green quad, the alpha is the green itself (thumb stays on top)
def quad(mask):
    p = max(cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea).reshape(-1, 2)
    s, df = p.sum(1), np.diff(p, axis=1).ravel()  # diagonal extremes = the rounded screen's corners (polygon fits skew on rounded corners)
    return np.float32([p[s.argmin()], p[df.argmin()], p[s.argmax()], p[df.argmax()]])  # tl, tr, br, bl
bg, sc = cv2.VideoCapture(str(d / "bg.mp4")), cv2.VideoCapture(str(d / "screen.mp4"))
out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(d / "keyed.mp4")], stdin=subprocess.PIPE)
src = np.float32([[0, 0], [659, 0], [659, 1433], [0, 1433]])
k, last = 0, None
while True:
    ok, fr = bg.read()
    if not ok: break
    ok2, s = sc.read(); last = s if ok2 else last
    hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
    m = cv2.morphologyEx(cv2.inRange(hsv, (45, 110, 80), (78, 255, 255)), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))  # pure key green finds the screen, teal pool never keys
    if m.sum() > 255 * 5000:
        q = quad(m)
        q = (q - q.mean(0)) * 1.03 + q.mean(0)  # overscan past the shaded screen edge; the rounded corners stay bezel since only green is replaced
        warp = cv2.warpPerspective(last, cv2.getPerspectiveTransform(src, q.astype(np.float32)), (W, H))
        m = cv2.inRange(hsv, (35, 40, 30), (90, 255, 255)) & cv2.fillConvexPoly(np.zeros_like(m), q.astype(np.int32), 255)  # any green, but only inside the screen
        a = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)), (5, 5), 0)[..., None] / 255.0
        fr = (fr * (1 - a) + warp * 0.95 * a).astype(np.uint8)
        band = cv2.fillConvexPoly(np.zeros_like(m), ((q - q.mean(0)) * 1.08 + q.mean(0)).astype(np.int32), 255) > 0
        b, g, r = cv2.split(fr); g[band] = np.minimum(g, np.maximum(r, b))[band]; fr = cv2.merge((b, g, r))  # despill the green fringe at the screen edge
    out.stdin.write(fr.tobytes()); k += 1
    if k % 60 == 0: print(f"🎞️  keyed {k} frames", flush=True)
out.stdin.close(); out.wait()

# hook + keyed demo, caption bar on top, the voice, then the packshot on the held last frame
END = HOOK + DEMO + 1.8
ff("-t", f"{HOOK:.3f}", "-i", d / hook["react"], "-i", d / "keyed.mp4", "-loop", "1", "-i", d / "bar.png", "-i", d / "voice.wav",
   "-filter_complex", f"[0]scale={W}:{H},setsar=1,fps=30[h];[1]setsar=1[k];[h][k]concat=n=2:v=1:a=0,tpad=stop_mode=clone:stop_duration=1.8[c];"
   f"[c][2]overlay=enable='lt(t,{HOOK + DEMO:.2f})':shortest=1,format=yuv420p[v];[3]apad,atrim=0:{END:.2f},loudnorm=I=-14:TP=-1,aresample=48000[a]",
   "-map", "[v]", "-map", "[a]", "-t", f"{END:.2f}", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", d / "cut.mp4")
packshot(str(d / "cut.mp4"), HOOK + DEMO, str(d / "final.mp4"))
print(f"✅ {d / 'final.mp4'} · {END:.1f}s")
