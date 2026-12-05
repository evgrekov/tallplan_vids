# /// script
# dependencies = ["pillow"]
# ///
"""UGC odds (ref @shon.taller 663K, rules C-FACE-1 + C-UGC): the channel face's raw Omni clip (only scaled), an odds list
"If you're X at N… → height at 18 (%)" over the top of the frame from frame 1, ref sound, no voice, no app (G31);
a "comment your age + height" line pops in for the end (G07).

  uv run odds.py <work>/spec.json   -> <work>/final.mp4   (<work>/react.mp4 = the Omni clip)
"""
import json, pathlib, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "slides"))
from kit import W, H, LIME, MUSIC, font

spec_f = pathlib.Path(sys.argv[1]).resolve()
spec, d = json.loads(spec_f.read_text()), spec_f.parent
T, CTA = spec["dur"], spec["cta_at"]

# list in the upper part (G20: from 270 px, ≤80% width), plain native-TikTok look: white, thin black outline
lines = [spec["hook"]] + [f"You'll be {h} at 18 ({p}%)" for h, p in spec["rows"]]
im = Image.new("RGBA", (W, H))
dr = ImageDraw.Draw(im)
for k, l in enumerate(lines):
    dr.text((W / 2, 330 + 92 * k + (24 if k else 0)), l, font=font(62 if k else 66, 700 if k else 800), fill="white", anchor="mm",
            stroke_width=5, stroke_fill="black")
assert max(font(66, 800).getlength(l) for l in lines) <= W * 0.8, "list wider than 80%"
im.save(d / "list.png")
cta, ct = Image.new("RGBA", (W, H)), "Comment your age + height"
assert font(54, 900).getlength(ct) <= W * 0.8, "CTA wider than 80%"
ImageDraw.Draw(cta).text((W / 2, 1410), ct, font=font(54, 900), fill=LIME, anchor="mm", stroke_width=6, stroke_fill="black")
cta.save(d / "cta.png")

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", d / spec["react"], "-loop", "1", "-i", d / "list.png", "-loop", "1", "-i", d / "cta.png",
                "-stream_loop", "-1", "-i", MUSIC / spec["music"],
                "-filter_complex", f"[0]scale={W}:{H},setsar=1,fps=30[r];[r][1]overlay=shortest=1[a];[a][2]overlay=enable='gte(t,{CTA})',format=yuv420p[v];"
                f"[3:a]afade=t=out:st={T - 0.5:.2f}:d=0.5,loudnorm=I=-12:TP=-1,aresample=48000[au]",
                "-map", "[v]", "-map", "[au]", "-t", str(T), "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", d / "final.mp4"], check=True)
print(f"✅ {d / 'final.mp4'} · {T}s")
