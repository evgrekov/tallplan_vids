# /// script
# dependencies = ["pillow"]
# ///
"""Reveal table (ref @todd.f.moir): a plain worksheet, a paper strip covers the answer column and slides down one row per voice line,
last row "You ??" asks for a comment, the tagline shows the real TallPlan prediction screen as the answer, then packshot + CTA.
"app": false ends on the "You ??" comment ask (no tagline, app screen or packshot, G31).
"pointer": "<name>" = a real hand (pointers/<name>.png, pointer.py) drags the strip, its tip on the strip corner. Voice: kit.say (Gemini "tts_voice" or OpenAI). No video generation.

  uv run table.py <work>/spec.json   -> <work>/final.mp4   (idempotent: delete a wav to redo that line)
"""
import json, pathlib, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE.parent / "slides"), str(HERE.parent / "muscle")]
from kit import say  # first: it puts 3d/ (api) on the path
import oai, api
from assemble import packshot

W, H, TOP, BOTTOM, X0, XM, X1 = 1080, 1920, 470, 1450, 110, 390, 970  # table stays inside the TikTok safe zone
APP_SCREEN = HERE.parent / "TallPlan 13:11/Screenshots/iOS/promo/ft/01-home.png"
spec_f = pathlib.Path(sys.argv[1]).resolve()
spec, d = json.loads(spec_f.read_text()), spec_f.parent
app_on = spec.get("app", True)
LOOK = {"classic": dict(bg="#FBFAF6", ink="#222", lw=4, wt=700, strip="#E9DCB8"),  # "design": worksheet look
        "paper": dict(bg="#E6E4DF", ink="#4A4A4A", lw=2, wt=500, strip="#FFFFFF")}[spec.get("design", "classic")]  # grey page, thin grid, white strip (ref @globaltables)

def font(size, wght=800):
    f = ImageFont.truetype(str(HERE.parent / "3d/fonts/Montserrat.ttf"), size); f.set_variation_by_axes([wght]); return f

# 1) voice lines back to back: intro, one per row (the row opens on its line), outro on the "You ??" row,
#    tagline = the answer to "??": the real TallPlan prediction screen slides up over the table, then the packshot
rows = spec["rows"] + [{"age": "YOU", "value": "??", "say": spec["outro"]}]
lines = [say(d, spec, n, x) for n, x in [("intro", spec["intro"])] + [(f"r{i:02d}", r["say"]) for i, r in enumerate(rows)] + [("tagline", spec["tagline"])] * app_on]
t, cues = 0.2, []
for f, dur in lines: cues.append((f, t)); t += dur + 0.15
ps = t + 0.5
T = ps + 1.8 if app_on else ps
app = cues[-1][1] if app_on else T  # no app: its slide-up never starts
opens = [c[1] for c in cues[1:1 + len(rows)]]

# 2) worksheet with every answer + the paper strip that hides them
rh = (BOTTOM - TOP) / (len(rows) + 1)
im = Image.new("RGB", (W, H), LOOK["bg"])
dr = ImageDraw.Draw(im)
dr.text((W / 2, 300), spec["title"], font=font(84, 900), fill="#111", anchor="mm")
flag = spec.get("flag") and Image.open(HERE / f"flags/{spec['flag']}.png").convert("RGB")  # real flag (Wikimedia, public domain), left of the subtitle
if flag: flag = flag.resize((round(flag.width * 52 / flag.height), 52), Image.LANCZOS)
fw = flag.width + 20 if flag else 0
sf = font(48, 600)
while sf.getlength(spec["subtitle"]) + fw > W * 0.8: sf = font(sf.size - 2, 600)  # G20: ≤80% width
sx = W / 2 + fw / 2
if flag:
    x0 = round(sx - sf.getlength(spec["subtitle"]) / 2 - fw)
    im.paste(flag, (x0, 359)); dr.rectangle((x0, 359, x0 + flag.width - 1, 359 + 51), outline="#222", width=2)
dr.text((sx, 385), spec["subtitle"], font=sf, fill=spec.get("subtitle_color", "#555"), anchor="mm")
if "note" in spec: dr.text((X0, BOTTOM + 34), spec["note"], font=font(26, 600), fill="#888", anchor="lm")  # data source footnote, under the age column (the paper strip covers the right one)
for i in range(len(rows) + 2): dr.line((X0, TOP + i * rh, X1, TOP + i * rh), fill=LOOK["ink"], width=LOOK["lw"])
for x in (X0, XM, X1): dr.line((x, TOP, x, BOTTOM), fill=LOOK["ink"], width=LOOK["lw"])
for i, (a, b) in enumerate([spec["header"]] + [(r["age"], r["value"]) for r in rows]):
    y, f = TOP + (i + 0.5) * rh, font(46 if i == 0 else 54, 900 if i == 0 else LOOK["wt"])
    red = "#D62828" if i == len(rows) else "#111"
    dr.text(((X0 + XM) / 2, y), str(a), font=f, fill=red, anchor="mm")
    dr.text(((XM + X1) / 2, y), str(b), font=f, fill=red, anchor="mm")
im.save(d / "sheet.png")
cw, ch = X1 - XM - 4, int(BOTTOM - TOP - rh) + 80
cover = Image.new("RGBA", (cw + 40, ch + 40))
ImageDraw.Draw(cover).rectangle((14, 22, cw + 14, ch + 22), fill=(0, 0, 0, 90))
cover = cover.filter(ImageFilter.GaussianBlur(8))
ImageDraw.Draw(cover).rectangle((10, 10, cw + 10, ch + 10), fill=LOOK["strip"])
cover.save(d / "cover.png")
if "pointer" in spec:  # hand + its soft shadow; the tip is the top-left end of the stick
    hand = Image.open(HERE / f"pointers/{spec['pointer']}.png")
    hand = hand.resize((round(hand.width * 1400 / hand.height), 1400), Image.LANCZOS)  # same size whatever the crop
    pt = Image.new("RGBA", (hand.width + 60, hand.height + 60))
    pt.paste((0, 0, 0, 80), (22, 30), hand.getchannel("A")); pt = pt.filter(ImageFilter.GaussianBlur(12)); pt.alpha_composite(hand)
    pt.save(d / "pointer.png")
shot = Image.open(APP_SCREEN).convert("RGB").crop((40, 370, 1280, 1200)).resize((900, 602), Image.LANCZOS)  # "As an adult 6'3"" card
mask = Image.new("L", shot.size); ImageDraw.Draw(mask).rounded_rectangle((0, 0, *shot.size), 44, fill=255)
card = Image.new("RGBA", (shot.width + 60, shot.height + 60))
ImageDraw.Draw(card).rounded_rectangle((30, 42, shot.width + 30, shot.height + 42), 44, fill=(0, 0, 0, 120))
card = card.filter(ImageFilter.GaussianBlur(14)); card.paste(shot, (30, 30), mask)
card.save(d / "app.png")

# 3) video: the strip slides one row down (0.25 s ease) on each row's line; audio: lines placed on the timeline
y = f"{TOP + rh + 2 - 10}+{rh:.2f}*(" + "+".join(f"clip((t-{o:.2f})/0.25,0,1)" for o in opens) + ")"
pin = ["-loop", "1", "-framerate", "30", "-i", d / "pointer.png"] if "pointer" in spec else []
mix = ";".join(f"[{i + 3 + bool(pin)}:a]adelay={int(s * 1000)}|{int(s * 1000)},apad[a{i}]" for i, (_, s) in enumerate(cues))
mix += ";" + "".join(f"[a{i}]" for i in range(len(cues))) + f"amix=inputs={len(cues)}:normalize=0,atrim=0:{T:.2f},loudnorm=I=-14:TP=-1.5,aresample=48000[aout]"
cut = str(d / "cut.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", f"{T:.2f}", "-i", d / "sheet.png", "-loop", "1", "-framerate", "30", "-i", d / "cover.png",
                "-loop", "1", "-framerate", "30", "-i", d / "app.png", *pin, *[x for f, _ in cues for x in ("-i", f)],
                "-filter_complex", f"[0][1]overlay=x={XM + 2 - 10}:y='{y}':shortest=1[s];" +
                (f"[s][3]overlay=x='{XM + 10}+6*sin(t*1.7)':y='{y}+14+4*sin(t*2.3)':enable='lt(t,{app:.2f})':shortest=1[q];" if pin else "") +
                f"[{'q' if pin else 's'}][2]overlay=x=(W-w)/2:y='640+1400*(1-clip((t-{app:.2f})/0.35,0,1))':enable='gte(t,{app:.2f})':shortest=1,fade=t=out:st={ps - 0.5:.2f}:d=0.5,format=yuv420p[v];{mix}",
                "-map", "[v]", "-map", "[aout]", "-t", f"{T:.2f}", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", cut], check=True)
packshot(cut, ps, str(d / "final.mp4")) if app_on else pathlib.Path(cut).replace(d / "final.mp4")
print(f"✅ {d / 'final.mp4'} · {T:.1f}s · 💰 Google TTS ~${api.spent:.3f} · OpenAI TTS ~${oai.spent:.3f}")
