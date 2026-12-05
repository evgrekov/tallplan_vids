# /// script
# dependencies = ["pillow"]
# ///
"""23_taller: 1-to-1 copy of @heightprediction2025 (731K-3.2M) 'Are you taller than <X>?' 2-slide photo carousel.
Real photos as they are (no 9:16 crop, TikTok adds the bars) + native TikTok text: TikTok Sans, white, thin black outline.
Slide 1: the question mid-frame. Slide 2: another photo + rows '12 years: 7’0 (213cm)'.
Heights: spec "anchors" {age: inches} are documented points (sources in the spec); ages between them are linear,
ages outside them follow the CDC 50th-pct share of adult height (as slides/kit.py PCT).

  uv run taller/taller.py taller/<id>/spec.json   -> <id>/01.png, 02.png + copies to Drive 01_ready/23_taller/<id>_<slug>/
"""
import json, pathlib, re, shutil, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
DRIVE = next((pathlib.Path.home() / "Library/CloudStorage").glob("GoogleDrive-*/My Drive/Projects/TT30/tallplan"))
W = 1080
PCT = {10: 78, 11: 81, 12: 84, 13: 88, 14: 92, 15: 96, 16: 98, 17: 99, 18: 100}  # % of adult height, CDC boys 50th pct; 18+ = 100

def height(anchors, a):
    pct = lambda x: PCT.get(x, 100)
    ks = sorted(anchors)
    if a <= ks[0]: return anchors[ks[0]] * pct(a) / pct(ks[0])
    if a >= ks[-1]: return anchors[ks[-1]] * pct(a) / pct(ks[-1])
    lo = max(k for k in ks if k <= a); hi = min(k for k in ks if k >= a)
    return anchors[lo] if lo == hi else anchors[lo] + (anchors[hi] - anchors[lo]) * (a - lo) / (hi - lo)

def row(a, inches):
    h = round(inches * 2) / 2
    ft, i = divmod(h, 12)
    return f"{a} years: {int(ft)}’{i:g} ({round(inches * 2.54)}cm)"

def font(size):
    f = ImageFont.truetype(str(ROOT / "3d/fonts/TikTokSans.ttf"), size)
    f.set_variation_by_axes([36, 100, 600, 0])  # opsz, wdth, wght, slnt
    return f

def photo(name):
    im = Image.open(DRIVE / "02_sources/brands" / name).convert("RGB")
    return im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)

def text(im, lines, cy, width):
    """Lines centered on cy; the longest line takes `width` of the slide, shrunk if the block is taller than 85% of it."""
    probe = font(100); size = int(min(100 * W * width / max(probe.getlength(l) for l in lines), im.height * 0.85 / 1.2 / len(lines)))
    f, lh = font(size), size * 1.2
    dr = ImageDraw.Draw(im)
    for k, l in enumerate(lines):
        dr.text((W / 2, cy + (k - (len(lines) - 1) / 2) * lh), l, font=f, fill="white", anchor="mm",
                stroke_width=max(2, size // 22), stroke_fill="black")

spec_f = pathlib.Path(sys.argv[1]).resolve()
s, d = json.loads(spec_f.read_text()), spec_f.parent
one = photo(s["photos"][0]); text(one, ["Are you taller than", s["name"] + "?"], one.height / 2, 0.62)
two = photo(s["photos"][1])
anchors = {int(a): v["in"] for a, v in s["anchors"].items()}
rows = [row(a, height(anchors, a)) for a in range(s["ages"][0], s["ages"][1] + 1)]
text(two, rows, two.height / 2, 0.7)
dst = DRIVE / "01_ready/23_taller" / f"{d.name}_{re.sub(r'[^a-z0-9]+', '-', s['name'].lower())}"
dst.mkdir(parents=True, exist_ok=True)
for i, im in enumerate((one, two), 1):
    im.save(d / f"{i:02d}.png"); shutil.copy(d / f"{i:02d}.png", dst)
snd = next((DRIVE / "02_sources/music").glob(f"{s['sound']}_*"))
shutil.copy(snd, dst / f"sound_{snd.name}")
print(f"✅ {dst.relative_to(DRIVE)}: 01.png {one.size}, 02.png {two.size}, sound {snd.name}")
