# /// script
# dependencies = ["pillow"]
# ///
"""UGC caption copy (1-to-1 remake of a ref clip): the channel face's raw Omni clip (only scaled) + one plain native-TikTok caption
in the middle of the frame for the whole video, the ref's own sound from 02_sources/music, no voice.

  uv run caption.py <work>/spec.json   -> <work>/final.mp4   (spec: react, caption, music, dur)
"""
import json, pathlib, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "slides"))
from kit import W, H, MUSIC, font

spec_f = pathlib.Path(sys.argv[1]).resolve()
spec, d = json.loads(spec_f.read_text()), spec_f.parent
T, lines = spec["dur"], spec["caption"].split("\n")
im = Image.new("RGBA", (W, H)); dr = ImageDraw.Draw(im)
y0 = H * 0.56 - 80 * (len(lines) - 1) / 2  # ref: caption block centered a bit below the middle
for k, l in enumerate(lines):
    assert font(60, 600).getlength(l) <= W * 0.8, f"wider than 80%: {l}"
    dr.text((W / 2, y0 + 80 * k), l, font=font(60, 600), fill="white", anchor="mm", stroke_width=3, stroke_fill="black")
assert y0 + 80 * (len(lines) - 1) + 35 <= H * 0.76, "caption below the safe zone (G20)"
im.save(d / "caption.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", str(T), "-i", d / spec["react"], "-loop", "1", "-i", d / "caption.png", "-i", MUSIC / spec["music"],
                "-filter_complex", f"[0]scale={W}:{H},setsar=1,fps=30[r];[r][1]overlay=shortest=1,format=yuv420p[v];"
                f"[2:a]atrim=0:{T},afade=t=out:st={T - 0.4:.2f}:d=0.4,aresample=48000[au]",
                "-map", "[v]", "-map", "[au]", "-t", str(T), "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", d / "final.mp4"], check=True)
print(f"✅ {d / 'final.mp4'} · {T}s")
