# /// script
# dependencies = ["pillow"]
# ///
"""UGC caption copy (1-to-1 remake of a ref clip): the channel face's raw Omni shots (only scaled, hard cuts) + one plain
native-TikTok caption per shot, the ref's own sound from 02_sources/music, no voice.
  style "outline": white text, thin black outline, mid-frame (b07); "box": black text on a white rounded box low (b08).
  "app": true (G31): our packshot (real App Store card) after the last shot; no card over the shots (user, 2026-12-05).

  uv run caption.py <work>/spec.json   -> <work>/final.mp4   (spec: shots [{react, dur, caption}], style, music, app?)
"""
import json, pathlib, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "slides"))
from kit import W, H, MUSIC, font
from assemble import packshot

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
    else:  # ref: caption block centered a bit below the middle (spec "cy" / "size" for longer blocks)
        sz = spec.get("size", 60); f, lh = font(sz, 600), sz * 4 / 3
        y0 = H * spec.get("cy", 0.56) - lh * (len(lines) - 1) / 2
        for k, l in enumerate(lines):
            assert f.getlength(l) <= W * 0.8, f"wider than 80%: {l}"
            dr.text((W / 2, y0 + lh * k), l, font=f, fill="white", anchor="mm", stroke_width=3, stroke_fill="black")
        assert y0 + lh * (len(lines) - 1) + sz * 0.6 <= H * 0.76, "caption below the safe zone (G20)"
    im.save(out)

ins, vf = [], ""
for i, s in enumerate(shots):
    caption(s["caption"].split("\n"), d / f"cap{i}.png")
    ins += ["-t", str(s["dur"]), "-i", d / s["react"], "-loop", "1", "-t", str(s["dur"]), "-i", d / f"cap{i}.png"]
    hold = app and i == len(shots) - 1  # packshot sits on the held last frame, without its caption
    vf += (f"[{2 * i}]scale={W}:{H},setsar=1,fps=30" + (",tpad=stop_mode=clone:stop_duration=1.8" if hold else "")
           + f"[r{i}];[r{i}][{2 * i + 1}]overlay=" + ("eof_action=pass" if hold else "shortest=1") + f"[s{i}];")
n = 2 * len(shots)
vf += "".join(f"[s{i}]" for i in range(len(shots))) + f"concat=n={len(shots)}:v=1:a=0"
out = d / ("cut.mp4" if app else "final.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-stream_loop", "-1", "-i", MUSIC / spec["music"],
                "-filter_complex", vf + f",format=yuv420p[v];[{n}:a]atrim=0:{END},afade=t=out:st={END - 0.4:.2f}:d=0.4,aresample=48000[au]",
                "-map", "[v]", "-map", "[au]", "-t", f"{END:.2f}", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", out], check=True)
if app: packshot(str(out), T, str(d / "final.mp4"))
print(f"✅ {d / 'final.mp4'} · {END:.1f}s")
