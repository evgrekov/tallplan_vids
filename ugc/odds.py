# /// script
# dependencies = ["pillow"]
# ///
"""UGC odds (ref @shon.taller 663K, rules C-FACE-1 + C-UGC): the channel face's raw Omni clip (only scaled), an odds list
"If you're X at N… → height at 18 (%)" over the top of the frame from frame 1, ref sound, no voice.
"kind": "pattern" (ref @generationalglowuptiktok 604K): "growth pattern to <final height>" title up top + "Age N – height" rows in two columns low.
No app: a "comment your age + height" line pops in for the end (G07).
"app" (G31, every 4th video): a lime bridge line instead of the CTA, then real TallPlan screens from 04_assets held up on a
blurred backdrop with a slight hand shake (G06, G24–G29: numbers in the list must match the screen, G26), then packshot.

  uv run odds.py <work>/spec.json   -> <work>/final.mp4   (<work>/react.mp4 = the Omni clip)
"""
import json, pathlib, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "slides"))
from kit import W, H, LIME, MUSIC, font
from assemble import packshot

ASSETS = MUSIC.parent.parent / "04_assets/Screenshots/iOS/promo"
spec_f = pathlib.Path(sys.argv[1]).resolve()
spec, d = json.loads(spec_f.read_text()), spec_f.parent
T, CTA, app = spec["dur"], spec["cta_at"], spec.get("app")
screens = app["screens"] if app else []
PS = T + sum(s["dur"] for s in screens)  # packshot starts when the last screen ends
END = PS + 1.8 if app else T

# text (G20: from 270 px, ≤80% width, nothing below 0.76 H), plain native-TikTok look: white, thin black outline
im = Image.new("RGBA", (W, H))
dr = ImageDraw.Draw(im)
def txt(xy, l, size, wght=800):
    assert font(size, wght).getlength(l) <= W * 0.8, f"wider than 80%: {l}"
    dr.text(xy, l, font=font(size, wght), fill="white", anchor="mm", stroke_width=5, stroke_fill="black")
if spec.get("kind") == "pattern":  # ref @generationalglowuptiktok 604K: path to one final height; title up top, ages in two columns low
    rows = [f"Age {a} – {h}" for a, h in spec["rows"]]
    half = (len(rows) + 1) // 2
    for k, l in enumerate(spec["hook"].split("\n")): txt((W / 2, 380 + 84 * k), l, 70)
    for k, l in enumerate(rows): txt((W * (0.3 if k < half else 0.7), 1210 + 66 * (k % half)), l, 54)
    assert max(font(54, 800).getlength(l) for l in rows) <= W * 0.38 and 1210 + 66 * (half - 1) + 30 <= H * 0.76, "columns off the safe zone"
    cy = 1120
else:  # @shon.taller odds list in the upper part
    cy = 1410
    for k, l in enumerate([spec["hook"]] + [f"You'll be {h} at 18 ({p}%)" for h, p in spec["rows"]]): txt((W / 2, 330 + 92 * k + (24 if k else 0)), l, 62 if k else 66, 700 if k else 800)
im.save(d / "list.png")
cta, ct = Image.new("RGBA", (W, H)), app["bridge"] if app else "Comment your age + height"
assert font(54, 900).getlength(ct) <= W * 0.8, "bottom line wider than 80%"
ImageDraw.Draw(cta).text((W / 2, cy), ct, font=font(54, 900), fill=LIME, anchor="mm", stroke_width=6, stroke_fill="black")
cta.save(d / "cta.png")

ins = sum([["-loop", "1", "-t", str(s["dur"]), "-i", ASSETS / s["file"]] if s["file"].endswith(".png")
           else ["-ss", str(s.get("ss", 0)), "-t", str(s["dur"]), "-i", ASSETS / s["file"]] for s in screens], [])
n, m = len(screens), len(screens) + 3  # input index of the music
head = f"[0]scale={W}:{H},setsar=1,fps=30[r];[r][1]overlay=shortest=1[l];[l][2]overlay=enable='gte(t,{CTA})':shortest=1"
vf = (head + ",format=yuv420p[v];" if not app else head + "[a];"
      + "".join(f"[{i + 3}]scale=1320:2868,setsar=1,fps=30[c{i}];" for i in range(n)) + "".join(f"[c{i}]" for i in range(n))
      + f"concat=n={n}:v=1:a=0,split[s1][s2];[s1]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40,eq=brightness=-0.2[bg];"
      f"[s2]scale=-2:{int(H * 0.9)}[ph];[bg][ph]overlay=x='(W-w)/2+6*sin(2.1*t)':y='(H-h)/2+8*sin(1.7*t)',setsar=1[b];"
      f"[a][b]concat=n=2:v=1:a=0,tpad=stop_mode=clone:stop_duration={END - PS:.2f},format=yuv420p[v];")
out = d / ("cut.mp4" if app else "final.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", str(T), "-i", d / spec["react"], "-loop", "1", "-i", d / "list.png", "-loop", "1", "-i", d / "cta.png",
                *ins, "-stream_loop", "-1", "-i", MUSIC / spec["music"],
                "-filter_complex", vf + f"[{m}:a]afade=t=out:st={END - 0.5:.2f}:d=0.5,loudnorm=I=-12:TP=-1,aresample=48000[au]",
                "-map", "[v]", "-map", "[au]", "-t", f"{END:.2f}", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", out], check=True)
if app: packshot(str(out), PS, str(d / "final.mp4"))
print(f"✅ {d / 'final.mp4'} · {END:.1f}s")
