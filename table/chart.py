# /// script
# dependencies = ["pillow"]
# ///
"""Save-this chart (ref @lifewithsheamor "Height conversion chart", 228K): one static white card in a flickering red/blue neon frame,
pill label + red script word + green bold title + blue-header table, a music bed from a saved ref sound, ~10 s. No voice, no video generation.
  uv run chart.py <work>/spec.json   -> <work>/final.mp4
spec: pill, script, title, header [a, b], rows [[a, b], ...], note (source), footer (optional app line, G31), music (Drive 02_sources/music file), start (s)
"""
import json, pathlib, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = pathlib.Path(__file__).parent
MUSIC = pathlib.Path.home() / "Library/CloudStorage/GoogleDrive-evgrekov@gmail.com/My Drive/Projects/TT30/tallplan/02_sources/music"
W, H, X0, XM, X1, T = 1080, 1920, 130, 540, 950, 10
CX0, CY0, CX1, CY1 = 50, 90, W - 50, 1620  # white card; dark page around it carries the neon glow
spec_f = pathlib.Path(sys.argv[1]).resolve()
spec, d = json.loads(spec_f.read_text()), spec_f.parent

def font(size, wght=800):
    f = ImageFont.truetype(str(HERE.parent / "3d/fonts/Montserrat.ttf"), size); f.set_variation_by_axes([wght]); return f

# 1) white card: pill, script word, title, table (kept inside the TikTok safe zone)
im = Image.new("RGB", (W, H), "#0B0B14")
dr = ImageDraw.Draw(im)
dr.rectangle((CX0, CY0, CX1, CY1), fill="white")
pf = font(50, 700)
pw = pf.getlength(spec["pill"]) / 2 + 40
dr.rectangle((W / 2 - pw, 150, W / 2 + pw, 240), fill="#A9CBF5")
dr.text((W / 2, 195), spec["pill"], font=pf, fill="#1F2B4D", anchor="mm")
dr.text((W / 2, 320), spec["script"], font=ImageFont.truetype("/System/Library/Fonts/Supplemental/Brush Script.ttf", 140), fill="#E0303A", anchor="mm")
tf = font(92, 900)
while tf.getlength(spec["title"]) > W * 0.82: tf = font(tf.size - 2, 900)
dr.text((W / 2, 430), spec["title"], font=tf, fill="#1DB954", anchor="mm", stroke_width=3, stroke_fill="#0E7A35")
top, bottom = 510, 1440 - 50 * ("footer" in spec)
rh = (bottom - top) / (len(spec["rows"]) + 1)
dr.rectangle((X0, top, X1, top + rh), fill="#8DB8F2")
for i in range(len(spec["rows"]) + 2): dr.line((X0, top + i * rh, X1, top + i * rh), fill="#2C4F9E", width=3)
for x in (X0, XM, X1): dr.line((x, top, x, bottom), fill="#2C4F9E", width=3)
rf = font(min(52, int(rh * 0.58)), 600)
while max(rf.getlength(b) for _, b in spec["rows"]) > X1 - XM - 30: rf = font(rf.size - 2, 600)  # longest value fits its cell
for i, (a, b) in enumerate([spec["header"]] + spec["rows"]):
    f = font(rf.size, 900) if i == 0 else rf
    y = top + (i + 0.5) * rh
    dr.text(((X0 + XM) / 2, y), a, font=f, fill="#111", anchor="mm")
    dr.text(((XM + X1) / 2, y), b, font=f, fill="#111", anchor="mm")
dr.text((W / 2, bottom + 40), spec["note"], font=font(26, 600), fill="#888", anchor="mm")
if "footer" in spec: dr.text((W / 2, bottom + 95), spec["footer"], font=font(38, 800), fill="#E0303A", anchor="mm")
im.save(d / "card.png")

# 2) neon frame, two states (red bright / blue bright) that flicker over the card
def neon(red, blue):
    g = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(g)
    gd.line([(CX1, CY0), (CX0, CY0), (CX0, CY1)], fill=(255, 30, 50, red), width=34)
    gd.line([(CX1, CY0), (CX1, CY1), (CX0, CY1)], fill=(40, 110, 255, blue), width=34)
    out = Image.alpha_composite(g.filter(ImageFilter.GaussianBlur(28)), g.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(out).rectangle((CX0, CY0, CX1, CY1), outline=(255, 255, 255, 220), width=4)  # white-hot core
    return out
neon(255, 110).save(d / "neon_a.png"); neon(110, 255).save(d / "neon_b.png")

# 3) card + flicker + music
song = MUSIC / spec["music"]
subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", "30", "-t", str(T), "-i", d / "card.png",
                "-loop", "1", "-framerate", "30", "-i", d / "neon_a.png", "-loop", "1", "-framerate", "30", "-i", d / "neon_b.png",
                "-ss", str(spec.get("start", 0)), "-i", song,
                "-filter_complex", "[0][1]overlay=enable='lt(mod(t,0.8),0.4)':shortest=1[x];[x][2]overlay=enable='gte(mod(t,0.8),0.4)':shortest=1,format=yuv420p[v];"
                f"[3:a]afade=t=out:st={T - 1}:d=1[a]",
                "-map", "[v]", "-map", "[a]", "-t", str(T), "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-shortest", d / "final.mp4"], check=True)
print(f"✅ {d / 'final.mp4'} · {T}s · 💰 $0")
