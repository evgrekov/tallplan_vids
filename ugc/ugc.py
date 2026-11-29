# /// script
# dependencies = ["pillow"]
# ///
"""UGC reaction + app reveal (rule C-UGC-1, ref: GoTall UGC 674K): ~2.5 s of the channel face reacting in disbelief with a ≤4-word hook,
then real TallPlan screens from 04_assets (recordings or stills, in order) held up on a blurred backdrop with a slight hand shake, ref sound, no voice, packshot.
The reaction clip is a raw 360p Omni generation (ugc/<x>/react.txt), only scaled: no added grain or filters (they read as fake).
No-app variant (G31): spec "card" instead of "screens" — the answer as text over the frozen, blurred last reaction frame + comment CTA (G07), no packshot.

  uv run ugc.py <work>/spec.json   -> <work>/final.mp4
"""
import json, pathlib, subprocess, sys
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "slides"))
from kit import W, H, LIME, MUSIC, font
from assemble import packshot

ASSETS = MUSIC.parent.parent / "04_assets/Screenshots/iOS/promo"
spec_f = pathlib.Path(sys.argv[1]).resolve()
spec, d = json.loads(spec_f.read_text()), spec_f.parent
r, card = spec["react"], spec.get("card")
screens = [] if card else spec["screens"]
PS = r["dur"] + (card["dur"] if card else sum(s["dur"] for s in screens))  # packshot (or the end) when the last screen ends
T = PS + (0.4 if card else 1.8)
n = len(screens)

def fit(text, size, wght, width):
    return next(font(s, wght) for s in range(size, 30, -2) if max(font(s, wght).getlength(l) for l in text.split("\n")) <= width)

# hook above the face (G01 ≤4 words, G20: below 270 px, ≤80% width)
hook = Image.new("RGBA", (W, H))
ImageDraw.Draw(hook).multiline_text((W / 2, 420), spec["hook"], font=fit(spec["hook"], 92, 800, W * 0.8), fill="white", anchor="mm", align="center",
                                    spacing=12, stroke_width=8, stroke_fill="black")
hook.save(d / "hook.png")

if card:  # answer lines in the middle, the CTA in lime under them, all inside 270 px .. 0.76 H
    im = Image.new("RGBA", (W, H))
    dr = ImageDraw.Draw(im)
    body = "\n".join(card["lines"])
    dr.multiline_text((W / 2, 820), body, font=fit(body, 84, 900, W * 0.8), fill="white", anchor="mm", align="center", spacing=26,
                      stroke_width=8, stroke_fill="black")
    dr.multiline_text((W / 2, 1300), card["cta"], font=fit(card["cta"], 64, 900, W * 0.8), fill=LIME, anchor="mm", align="center", spacing=14,
                      stroke_width=7, stroke_fill="black")
    im.save(d / "card.png")
    ins = ["-ss", str(r["ss"] + r["dur"] - 0.05), "-t", "0.05", "-i", d / r["file"], "-loop", "1", "-i", d / "card.png"]
    tail = (f"[1]scale={W}:{H},setsar=1,fps=30,tpad=stop_mode=clone:stop_duration={card['dur']},boxblur=30,eq=brightness=-0.3[bg];"
            f"[bg][2]overlay=shortest=1,trim=duration={card['dur']}[b];")
else:
    ins = sum([["-loop", "1", "-t", str(s["dur"]), "-i", ASSETS / s["file"]] if s["file"].endswith(".png")
               else ["-ss", str(s.get("ss", 0)), "-t", str(s["dur"]), "-i", ASSETS / s["file"]] for s in screens], [])
    tail = ("".join(f"[{i + 1}]scale=1320:2868,setsar=1,fps=30[c{i}];" for i in range(n))
            + "".join(f"[c{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,split[s1][s2];[s1]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40,eq=brightness=-0.2[bg];"
            f"[s2]scale=-2:{int(H * 0.9)}[ph];[bg][ph]overlay=x='(W-w)/2+6*sin(2.1*t)':y='(H-h)/2+8*sin(1.7*t)',setsar=1[b];")
k = 2 if card else n  # inputs between the reaction and the hook: frozen frame + card, or the screens

cut = str(d / "cut.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(r["ss"]), "-t", str(r["dur"]), "-i", d / r["file"], *ins,
                "-loop", "1", "-i", d / "hook.png", "-stream_loop", "-1", "-i", MUSIC / spec["music"],
                "-filter_complex", f"[0]scale={W}:{H},setsar=1,fps=30[r];[r][{k + 1}]overlay=shortest=1[a];" + tail
                + f"[a][b]concat=n=2:v=1:a=0,tpad=stop_mode=clone:stop_duration={T - PS:.2f},"
                + (f"fade=t=out:st={T - 0.4:.2f}:d=0.4," if card else "") + "format=yuv420p[v];"
                f"[{k + 2}:a]afade=t=out:st={T - 0.6:.2f}:d=0.6,loudnorm=I=-12:TP=-1,aresample=48000[au]",
                "-map", "[v]", "-map", "[au]", "-t", f"{T:.2f}", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", cut],
               check=True)
if card: pathlib.Path(cut).replace(d / "final.mp4")
else: packshot(cut, PS, str(d / "final.mp4"))
print(f"✅ {d / 'final.mp4'} · {T:.1f}s")
