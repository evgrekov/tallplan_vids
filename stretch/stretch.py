# /// script
# dependencies = ["pillow"]
# ///
"""25_stretch: silent saveable stretch carousel, after @wisdomibj hits (7.1M one move per slide, 5.5M cover + grids, 1.7M sleep checklists).
gpt-image draws text-free figures (spec "style" + each prompt), Pillow writes all text (TikTok Sans condensed heavy).
Slide kinds: "cover" (full-bleed image, title lines, pill, foot), "move" (N. TITLE, why, dose pill, one figure),
"grid" (title, 2x2 figures with labels, tip). 1080x1440 like the ref; sound = saved ref sound from Drive 02_sources/music.

  uv run stretch/stretch.py stretch/<id>/spec.json   -> <id>/NN.png + copies to Drive 01_ready/<spec "format">/<id>_<slug>/
"""
import json, pathlib, shutil, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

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
    prompt, out, size = job
    if not out.exists():
        oai.image(prompt, out, size=size)
        print(f"🎨 {out.name}")

def place(canvas, img, box, trim=False):
    """Paste img scaled to fit box (x0, y0, x1, y1), centered; trim cuts the empty white margins first."""
    im = Image.open(img).convert("RGB")
    if trim: im = im.crop(im.convert("L").point(lambda v: 255 * (v < 235)).getbbox())
    x0, y0, x1, y1 = box
    k = min((x1 - x0) / im.width, (y1 - y0) / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    canvas.paste(im, (round((x0 + x1 - im.width) / 2), round((y0 + y1 - im.height) / 2)))

def cover(s, d, i):
    """dark: full-bleed image under the text; light: white slide, figure placed below the text."""
    dark = s.get("dark")
    if dark:
        im = Image.open(d / f"img/{i:02d}.png").convert("RGB")
        im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS).crop((0, 0, W, H))
    else: im = Image.new("RGB", (W, H), "white")
    dr, ink = ImageDraw.Draw(im), "white" if dark else "black"
    y = 90
    if s.get("top"): y = lines(dr, [s["top"]], y, fit([s["top"]], 120, W * 0.8), "#D21F1F") + 10
    y = lines(dr, s["title"], y, fit(s["title"], 150, W * 0.84), ink, stroke=4 if dark else 0, gap=1.0) + 20
    if s.get("pill"): y = pill(dr, s["pill"], y, font(46, wdth=90), ACCENT)
    if not dark: place(im, d / f"img/{i:02d}.png", (60, y + 40, W - 60, H - 130), trim=True)  # gpt-image leaves empty white around the figures
    if s.get("foot"): dr.text((W / 2, H - 70), s["foot"], font=font(44, wdth=100, wght=500), fill=ink, anchor="mb",
                              stroke_width=2 if dark else 0, stroke_fill="black")
    return im

def move(s, d, i):
    im = Image.new("RGB", (W, H), "white")
    place(im, d / f"img/{i:02d}.png", (40, 420, W - 40, H - 20))
    dr = ImageDraw.Draw(im)
    y = lines(dr, [f"{s['n']}. {s['title']}"], 70, fit([f"{s['n']}. {s['title']}"], 130, W * 0.86), "black") + 10
    y = lines(dr, s["why"], y, font(44, wdth=100, wght=500), "#333333", gap=1.25) + 18
    pill(dr, s["dose"], y, font(44, wdth=90), ACCENT)
    return im

def grid(s, d, i):
    im = Image.new("RGB", (W, H), "#F4F4F4")
    dr = ImageDraw.Draw(im)
    lines(dr, [s["title"]], 60, fit([s["title"]], 110, W * 0.86), "black")
    for k, c in enumerate(s["cells"]):
        x0, y0 = 30 + (k % 2) * 520, 200 + (k // 2) * 545
        place(im, d / f"img/{i:02d}_{k}.png", (x0, y0, x0 + 500, y0 + 480))
        dr.text((x0 + 250, y0 + 490), c["label"].upper(), font=fit([c["label"].upper()], 40, 480, wdth=85), fill="black", anchor="mt")
    tf = font(36, wdth=100, wght=600)
    w = tf.getlength(s["tip"]) + 60
    dr.rounded_rectangle([(W - w) / 2, H - 120, (W + w) / 2, H - 50], radius=35, fill="white", outline="black", width=3)
    dr.text((W / 2, H - 85), s["tip"], font=tf, fill="black", anchor="mm")
    return im

spec_f = pathlib.Path(sys.argv[1]).resolve()
s, d = json.loads(spec_f.read_text()), spec_f.parent
(d / "img").mkdir(exist_ok=True)
jobs = []
for i, sl in enumerate(s["slides"], 1):
    if sl["kind"] == "grid":
        jobs += [(f"{s['style']} {c['prompt']}{NO_TEXT}", d / f"img/{i:02d}_{k}.png", "1024x1024") for k, c in enumerate(sl["cells"])]
    else:
        jobs.append((f"{sl.get('style', s['style'])} {sl['prompt']}{NO_TEXT}", d / f"img/{i:02d}.png",
                     "1024x1536" if sl["kind"] == "cover" else "1024x1024"))
print(f"🚀 {d.name}: {sum(not j[1].exists() for j in jobs)} images to draw")
with ThreadPoolExecutor(6) as ex: list(ex.map(gen, jobs))

dst = DRIVE / "01_ready" / s["format"] / f"{d.name}_{s['slug']}"
dst.mkdir(parents=True, exist_ok=True)
for i, sl in enumerate(s["slides"], 1):
    {"cover": cover, "move": move, "grid": grid}[sl["kind"]](sl, d, i).save(d / f"{i:02d}.png")
    shutil.copy(d / f"{i:02d}.png", dst)
snd = next((DRIVE / "02_sources/music").glob(f"{s['sound']}_*"))
shutil.copy(snd, dst / f"sound_{snd.name}")
print(f"✅ {dst.relative_to(DRIVE)}: {len(s['slides'])} slides, sound {snd.name}, OpenAI ${oai.spent:.3f}")
