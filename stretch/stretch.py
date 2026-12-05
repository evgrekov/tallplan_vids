# /// script
# dependencies = ["pillow"]
# ///
"""25_stretch: silent saveable stretch carousel, after @wisdomibj hits (7.1M one move per slide, 5.5M cover + grids, 1.7M sleep checklists).
gpt-image draws text-free figures (spec "style" + each prompt), Pillow writes all text (TikTok Sans condensed heavy).
Slide kinds: "cover" (full-bleed image, title lines, pill, foot), "move" (N. TITLE, why, dose pill, one figure),
"grid" (title, 2x2 figures with labels, tip), "app" (real TallPlan screen from 04_assets, G24/G31). 1080x1440 like the ref;
sound = saved ref sound from Drive 02_sources/music. Spec/slide "theme" {bg, ink, sub, band} recolors (band = title on a color strip);
spec "ref": N draws slide N first and every other figure as an edit of it (same person in a photo carousel).

  uv run stretch/stretch.py stretch/<id>/spec.json   -> <id>/NN.png + copies to Drive 01_ready/<spec "format">/<id>_<slug>/
"""
import json, pathlib, shutil, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "slides"))
import oai

DRIVE = next((pathlib.Path.home() / "Library/CloudStorage").glob("GoogleDrive-*/My Drive/Projects/TT30/tallplan"))
W, H = 1080, 1440
ACCENT = "#F07A12"
NO_TEXT = " Absolutely no text, letters, numbers, labels or watermarks anywhere in the image."

def font(size, wdth=75, wght=900):
    f = ImageFont.truetype(str(ROOT / "3d/fonts/TikTokSans.ttf"), size)
    f.set_variation_by_axes([36, wdth, wght, 0])
    return f

def fit(lines, size, width, **kw):
    """Font that fits the longest line into `width` px, at most `size`."""
    f = font(100, **kw)
    return font(min(size, int(100 * width / max(f.getlength(l) for l in lines))), **kw)

def lines(dr, ls, y, f, fill, stroke=0, gap=1.1):
    """Centered lines from top y; returns the bottom y."""
    for l in ls:
        dr.text((W / 2, y), l, font=f, fill=fill, anchor="mt", stroke_width=stroke, stroke_fill="black")
        y += f.size * gap
    return y

def pill(dr, text, y, f, bg, fg="white"):
    w = f.getlength(text) + f.size * 1.2
    dr.rounded_rectangle([(W - w) / 2, y, (W + w) / 2, y + f.size * 1.6], radius=f.size * 0.8, fill=bg)
    dr.text((W / 2, y + f.size * 0.8), text, font=f, fill=fg, anchor="mm")
    return y + f.size * 1.6

def gen(job):
    prompt, out, size, ref = job
    if not out.exists():
        oai.edit(prompt, [ref], out, size=size) if ref else oai.image(prompt, out, size=size)
        print(f"🎨 {out.name}")

def place(canvas, img, box, trim=False, radius=0):
    """Paste img scaled to fit box (x0, y0, x1, y1), centered; trim cuts the empty margins (corner color) first."""
    im = Image.open(img).convert("RGB")
    if trim: im = im.crop(ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((5, 5)))).convert("L").point(lambda v: 255 * (v > 24)).getbbox())
    x0, y0, x1, y1 = box
    k = min((x1 - x0) / im.width, (y1 - y0) / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, *im.size], radius=radius, fill=255)
    canvas.paste(im, (round((x0 + x1 - im.width) / 2), round((y0 + y1 - im.height) / 2)), mask)

def header(dr, ls, y, f, t, stroke=0):
    """Title lines from y, on a full-width band strip if the theme has one; returns the bottom y."""
    if t.get("band"):
        dr.rectangle([0, 0, W, y + len(ls) * f.size * 1.05 + 40], fill=t["band"])
        return lines(dr, ls, y, f, "white", gap=1.05) + 70
    return lines(dr, ls, y, f, t["ink"], stroke=stroke, gap=1.05)

def cover(sl, d, i, t):
    """dark: full-bleed image under the text; light: plain slide, figure placed below the text."""
    dark = sl.get("dark")
    if dark:
        im = Image.open(d / f"img/{i:02d}.png").convert("RGB")
        im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS).crop((0, 0, W, H))
    else: im = Image.new("RGB", (W, H), t["bg"])
    dr, ink = ImageDraw.Draw(im), "white" if dark else t["ink"]
    y = 90
    if sl.get("top"): y = lines(dr, [sl["top"]], y, fit([sl["top"]], 120, W * 0.8), "#D21F1F") + 10
    y = header(dr, sl["title"], y, fit(sl["title"], 150, W * 0.84), {**t, "ink": ink}, stroke=4 if dark else 0) + 20
    if sl.get("pill"): y = pill(dr, sl["pill"], y, font(46, wdth=90), t["accent"])
    if not dark: place(im, d / f"img/{i:02d}.png", (60, y + 40, W - 60, H - 130), trim=True, radius=t.get("radius", 0))  # gpt-image leaves empty white around the figures
    if sl.get("foot"): dr.text((W / 2, H - 70), sl["foot"], font=font(44, wdth=100, wght=500), fill=ink, anchor="mb",
                               stroke_width=2 if dark else 0, stroke_fill="black")
    return im

def move(sl, d, i, t):
    im = Image.new("RGB", (W, H), t["bg"])
    dr, title = ImageDraw.Draw(im), f"{sl['n']}. {sl['title']}"
    y = header(dr, [title], 70, fit([title], 130, W * 0.86), t) + 10
    y = lines(dr, sl["why"], y, font(44, wdth=100, wght=500), t["sub"], gap=1.25) + 18
    y = pill(dr, sl["dose"], y, font(44, wdth=90), t["accent"])
    place(im, d / f"img/{i:02d}.png", (40, max(y + 30, 420), W - 40, H - 20), radius=t.get("radius", 0))
    return im

def grid(sl, d, i, t):
    im = Image.new("RGB", (W, H), t.get("cell_bg", "#F4F4F4"))
    dr = ImageDraw.Draw(im)
    lines(dr, [sl["title"]], 60, fit([sl["title"]], 110, W * 0.86), t["ink"])
    for k, c in enumerate(sl["cells"]):
        x0, y0 = 30 + (k % 2) * 520, 200 + (k // 2) * 545
        place(im, d / f"img/{i:02d}_{k}.png", (x0, y0, x0 + 500, y0 + 480), radius=t.get("radius", 0))
        dr.text((x0 + 250, y0 + 490), c["label"].upper(), font=fit([c["label"].upper()], 40, 480, wdth=85), fill=t["ink"], anchor="mt")
    tf = font(36, wdth=100, wght=600)
    w = tf.getlength(sl["tip"]) + 60
    dr.rounded_rectangle([(W - w) / 2, H - 120, (W + w) / 2, H - 50], radius=35, outline=t["ink"], width=3)
    dr.text((W / 2, H - 85), sl["tip"], font=tf, fill=t["ink"], anchor="mm")
    return im

def app(sl, d, i, t):
    im = Image.new("RGB", (W, H), "#0B0B0B")
    dr = ImageDraw.Draw(im)
    y = lines(dr, sl["title"], 80, fit(sl["title"], 110, W * 0.84), "white", gap=1.05) + 30
    place(im, DRIVE / "04_assets/Screenshots/iOS/promo" / sl["file"], (0, y, W, H - 250), radius=40)
    # how to find it: app icon + wordmark + store line (04_assets/Logo, G24)
    logo = DRIVE / "04_assets/Logo"
    wm = Image.open(logo / "wordmark.png"); wm = wm.resize((round(wm.width * 80 / wm.height), 80), Image.LANCZOS)
    line, lf = "search it on the App Store", font(36, wdth=100, wght=500)
    x = round((W - 140 - 30 - max(wm.width, lf.getlength(line))) / 2)
    place(im, logo / "app-icon.png", (x, H - 220, x + 140, H - 80), radius=32)
    im.paste(wm, (x + 170, H - 228), wm)
    dr.text((x + 172, H - 92), line, font=lf, fill="#DDDDDD", anchor="ls")
    return im

spec_f = pathlib.Path(sys.argv[1]).resolve()
s, d = json.loads(spec_f.read_text()), spec_f.parent
(d / "img").mkdir(exist_ok=True)
ref = d / f"img/{s['ref']:02d}.png" if s.get("ref") else None
jobs = []
for i, sl in enumerate(s["slides"], 1):
    if sl["kind"] == "grid":
        jobs += [(f"{s['style']} {c['prompt']}{NO_TEXT}", d / f"img/{i:02d}_{k}.png", "1024x1024", ref) for k, c in enumerate(sl["cells"])]
    elif sl["kind"] != "app":
        out = d / f"img/{i:02d}.png"
        jobs.append((f"{sl.get('style', s['style'])} {sl['prompt']}{NO_TEXT}", out, "1024x1536" if sl["kind"] == "cover" else "1024x1024",
                     None if out == ref else ref))
print(f"🚀 {d.name}: {sum(not j[1].exists() for j in jobs)} images to draw")
for j in jobs:  # the reference figure has to exist before the edits
    if j[1] == ref: gen(j)
with ThreadPoolExecutor(6) as ex: list(ex.map(gen, jobs))

dst = DRIVE / "01_ready" / s["format"] / f"{d.name}_{s['slug']}"
dst.mkdir(parents=True, exist_ok=True)
for i, sl in enumerate(s["slides"], 1):
    t = {"bg": "white", "ink": "black", "sub": "#333333", "accent": ACCENT, **s.get("theme", {}), **sl.get("theme", {})}
    {"cover": cover, "move": move, "grid": grid, "app": app}[sl["kind"]](sl, d, i, t).save(d / f"{i:02d}.png")
    shutil.copy(d / f"{i:02d}.png", dst)
snd = next((DRIVE / "02_sources/music").glob(f"{s['sound']}_*"))
shutil.copy(snd, dst / f"sound_{snd.name}")
print(f"✅ {dst.relative_to(DRIVE)}: {len(s['slides'])} slides, sound {snd.name}, OpenAI ${oai.spent:.3f}")
