# /// script
# dependencies = ["pillow"]
# ///
"""23_taller (basketball) and 24_celebs (US actors, singers, creators): 1-to-1 copy of @heightprediction2025 (731K-3.2M) 'Are you taller than <X>?' 2-slide photo carousel.
Real photos as they are (no 9:16 crop, TikTok adds the bars) + native TikTok text: TikTok Sans, white, thin black outline.
Slide 1: the question mid-frame. Slide 2: another photo + rows '12 years: 7’0 (213cm)'.
"app": true (G31, every 4th post): slide 3 = the real TallPlan home screen (04_assets, ft) + the same native text
+ the icon/wordmark/App Store row (slides/brand.py) so viewers know what to search.
A photo is "slug/1.jpg" or {"f": "slug/1.jpg", "crop": [x0, y0, x1, y1], "ty": 0.75} (shares of the photo):
the crop makes the face big enough to tell who it is, "ty" moves the text centre off the face (default 0.5).
Heights: spec "anchors" {age: inches} are documented points (sources in the spec); ages between them are linear,
ages outside them follow the CDC 50th-pct share of adult height (as slides/kit.py PCT).

  uv run taller/taller.py taller/<id>/spec.json   -> <id>/01.png, 02.png + copies to Drive 01_ready/<spec "format">/<id>_<slug>/
"""
import json, pathlib, re, shutil, sys, unicodedata
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "slides"))
import brand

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

def photo(path, crop=None):
    im = Image.open(DRIVE / path).convert("RGB")
    if crop: im = im.crop([round(v * im.size[k % 2]) for k, v in enumerate(crop)])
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
(one, ty1), (two, ty2) = [(photo("02_sources/brands/" + p["f"], p.get("crop")), p.get("ty", 0.5))
                          for p in ({"f": x} if isinstance(x, str) else x for x in s["photos"])]
text(one, ["Are you taller than", s["name"] + "?"], one.height * ty1, 0.62)
anchors = {int(a): v["in"] for a, v in s["anchors"].items()}
rows = [row(a, height(anchors, a)) for a in range(s["ages"][0], s["ages"][1] + 1)]
text(two, rows, two.height * ty2, 0.7)
slides = [one, two]
if s.get("app"):  # numbers on the screen (5'11 now, 6'3 adult) are not named in the text (G26)
    app = photo("04_assets/Screenshots/iOS/promo/ft/01-home.png")
    text(app, ["Are YOU taller than him?", "I checked mine in tallplan"], app.height * 0.76, 0.72)
    brand.badge(app, round(app.height * 0.84), DRIVE / "04_assets/Logo", font(36), pill="#0B0B0B")  # covers the checklist rows, not the text
    slides.append(app)
dst = DRIVE / "01_ready" / s["format"] / f"{d.name}_{re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', s['name']).encode('ascii', 'ignore').decode().lower())}"
dst.mkdir(parents=True, exist_ok=True)
for i, im in enumerate(slides, 1):
    im.save(d / f"{i:02d}.png"); shutil.copy(d / f"{i:02d}.png", dst)
snd = next((DRIVE / "02_sources/music").glob(f"{s['sound']}_*"))
shutil.copy(snd, dst / f"sound_{snd.name}")
print(f"✅ {dst.relative_to(DRIVE)}: {len(slides)} slides, sound {snd.name}")
