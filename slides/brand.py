"""'How to find it' row for app slides: TallPlan icon + wordmark + store line (04_assets/Logo, G24). Shared by stretch/ and taller/."""
from PIL import Image, ImageDraw

LINE = "search it on the App Store"

def badge(im, y, logo, f, pill=None):
    """Row centered on the slide, top at y; `logo` = Drive 04_assets/Logo, `f` = font of the store line,
    `pill` = fill of a full-width rounded plate behind the row (when it sits on top of a screen)."""
    icon = Image.open(logo / "app-icon.png").convert("RGB").resize((140, 140), Image.LANCZOS)
    mask = Image.new("L", icon.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 140, 140], radius=32, fill=255)
    wm = Image.open(logo / "wordmark.png")
    wm = wm.resize((round(wm.width * 80 / wm.height), 80), Image.LANCZOS)
    w = 170 + max(wm.width, f.getlength(LINE))
    x = round((im.width - w) / 2)
    dr = ImageDraw.Draw(im)
    if pill: dr.rounded_rectangle([40, y - 30, im.width - 40, y + 170], radius=40, fill=pill)
    im.paste(icon, (x, y), mask)
    im.paste(wm, (x + 170, y - 8), wm)
    dr.text((x + 172, y + 128), LINE, font=f, fill="#DDDDDD", anchor="ls")
