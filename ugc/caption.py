# /// script
# dependencies = ["pillow"]
# ///
"""UGC caption copy (1-to-1 remake of a ref clip): the channel face's raw Omni shots (only scaled, hard cuts) + one plain
native-TikTok caption per shot, the ref's own sound from 02_sources/music, no voice.
  style "outline": white text, thin black outline, mid-frame (b07); "box": black text on a white rounded box low (b08).
  "app" (G31): our real App Store card (3d/packshot.png) pops in small at app.at like the ref, then packshot.

  uv run caption.py <work>/spec.json   -> <work>/final.mp4   (spec: shots [{react, dur, caption}], style, music, app?)
"""
import json, pathlib, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "slides"))
from kit import W, H, MUSIC, font
from assemble import packshot
PACK = pathlib.Path(__file__).resolve().parent.parent / "3d/packshot.png"  # real TallPlan App Store card

spec_f = pathlib.Path(sys.argv[1]).resolve()
spec, d = json.loads(spec_f.read_text()), spec_f.parent
shots, app, box = spec["shots"], spec.get("app"), spec.get("style") == "box"
T = sum(s["dur"] for s in shots)
END = T + 1.8 if app else T

def caption(lines, out):
    im = Image.new("RGBA", (W, H)); dr = ImageDraw.Draw(im)
    if box:  # ref: one line, black on a white rounded box centered at 0.686 H
        f = font(74, 600); l = lines[0]; w = f.getlength(l)
        assert w <= W * 0.8, f"wider than 80%: {l}"
        cy = H * 0.686
        dr.rounded_rectangle((W / 2 - w / 2 - 46, cy - 90, W / 2 + w / 2 + 46, cy + 90), 44, fill="white")
        dr.text((W / 2, cy), l, font=f, fill="black", anchor="mm")
        assert cy + 90 <= H * 0.76, "caption below the safe zone (G20)"
    else:  # ref: caption block centered a bit below the middle
        y0 = H * 0.56 - 80 * (len(lines) - 1) / 2
        for k, l in enumerate(lines):
            assert font(60, 600).getlength(l) <= W * 0.8, f"wider than 80%: {l}"
            dr.text((W / 2, y0 + 80 * k), l, font=font(60, 600), fill="white", anchor="mm", stroke_width=3, stroke_fill="black")
        assert y0 + 80 * (len(lines) - 1) + 35 <= H * 0.76, "caption below the safe zone (G20)"
    im.save(out)

ins, vf = [], ""
for i, s in enumerate(shots):
    caption(s["caption"].split("\n"), d / f"cap{i}.png")
    ins += ["-t", str(s["dur"]), "-i", d / s["react"], "-loop", "1", "-t", str(s["dur"]), "-i", d / f"cap{i}.png"]
    vf += f"[{2 * i}]scale={W}:{H},setsar=1,fps=30[r{i}];[r{i}][{2 * i + 1}]overlay=shortest=1[s{i}];"
n = 2 * len(shots)
vf += "".join(f"[s{i}]" for i in range(len(shots))) + f"concat=n={len(shots)}:v=1:a=0"
if app:
    ins += ["-loop", "1", "-i", PACK]  # ref: the App Store card pops in small on the left, just above the caption box
    vf += f"[c];[{n}]scale=526:-2[k];[c][k]overlay=19:1231-h:enable='gte(t,{app['at']})':shortest=1,tpad=stop_mode=clone:stop_duration=1.8"
    n += 1
out = d / ("cut.mp4" if app else "final.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-stream_loop", "-1", "-i", MUSIC / spec["music"],
                "-filter_complex", vf + f",format=yuv420p[v];[{n}:a]atrim=0:{END},afade=t=out:st={END - 0.4:.2f}:d=0.4,aresample=48000[au]",
                "-map", "[v]", "-map", "[au]", "-t", f"{END:.2f}", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", out], check=True)
if app: packshot(str(out), T, str(d / "final.mp4"))
print(f"✅ {d / 'final.mp4'} · {END:.1f}s")
