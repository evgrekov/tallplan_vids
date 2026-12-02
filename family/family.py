# /// script
# dependencies = ["pillow"]
# ///
"""Comment reply with a stick-figure family (ref @how.tall.will.i.b, rules C-HTW), animated frame by frame: the comment card drops in,
the whole crooked family sways on a height scale from frame 1, each member hops on their line while the height tag counts up,
the mid-parental formula (dad + mom ± 5) ÷ 2 builds token by token, the kid at 18 grows out of the "?" slot with a live counter,
the big result pops with a punch zoom, a TallPlan-style prediction card springs up (and drops away on the outro), comforting outro + CTA, packshot.
No "app" in the spec = no TallPlan line, card or packshot (G31): it ends on the comment CTA. Saved sound + cartoon SFX under the voice.
No video or image generation: only TTS (~$0.01).

  uv run family.py <work>/spec.json   -> <work>/final.mp4   (idempotent: delete vo.json to redo the voice)
"""
import json, math, pathlib, sys
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "slides"))
from anim import W, H, voiceover, music, render, ease, back
from kit import font, ftin, figure, tallcard

SPEED, GROUND, PX = 1.1, 1180, 8.2  # PX = pixels per inch; 78 in reaches y≈540, under the comment card
PAPER, YELLOW, INK = "#FBFAF6", "#F7C500", "#222"
spec_f = pathlib.Path(sys.argv[1]).resolve()
spec, d = json.loads(spec_f.read_text()), spec_f.parent
fam, app, hats = spec["family"], spec.get("app"), spec.get("hats", False)
kid = next(m for m in fam if m.get("kid"))
dad, mom = (next(m["in"] for m in fam if m["who"] == w) for w in ("DAD", "MOM"))
plus = 5 if spec["sex"] == "boy" else -5
mid, rng = round((dad + mom + plus) / 2), spec["range"]
assert not app or abs(app["adult"] - mid) <= rng, "the app prediction must sit inside the formula range"

# 1) voice: intro, one line per member, formula, result, [app card, outro, tagline under the packshot] or [outro]
lines = [spec["intro"]] + [m["say"] for m in fam] + [spec["formula_say"], spec["result_say"]] + (
    [app["say"], spec["outro"], spec["tagline"]] if app else [spec["outro"]])
starts, dur, total = voiceover(d, lines, spec, SPEED)
music(d, spec["music"])
F, R = 1 + len(fam), 2 + len(fam)  # formula / result line
RES = starts[R] + 0.9  # the ghost has grown: the big number pops

# 2) static layers: paper + scale, the comment card, the TallPlan card
xs = [W * (0.17 + 0.69 * k / len(fam)) for k in range(len(fam) + 1)]  # last slot = the kid at 18
base = Image.new("RGB", (W, H), PAPER)
bd = ImageDraw.Draw(base)
for i in range(48, 79, 6):  # dashed line every 6 in, labelled on the left
    y = GROUND - i * PX
    for x0 in range(150, 1010, 28): bd.line((x0, y, x0 + 16, y), fill="#999", width=4)
    bd.text((62, y), ftin(i), font=font(32, 800), fill="#666", anchor="lm")
bd.line((120, GROUND, 1010, GROUND), fill=INK, width=8)

def tag(dr, x, y, text, color, size=44):
    dr.text((x, y), text, font=font(size, 900), fill=color, anchor="mm", stroke_width=5, stroke_fill=PAPER)

for k, m in enumerate(fam): tag(bd, xs[k], GROUND + 38, m["who"], m["color"], 36)
tag(bd, xs[-1], GROUND + 38, "AT 18", "#C99A00", 36)
c = spec["comment"]
card = Image.new("RGBA", (W, 200))
cd = ImageDraw.Draw(card)
cd.rounded_rectangle((90, 0, W - 90, 190), 34, fill="white", outline="#E2E2E2", width=3)
cd.ellipse((122, 32, 202, 112), fill="#9aa0a6")
cd.text((226, 50), c["user"], font=font(32, 700), fill="#777", anchor="lm")
cd.multiline_text((226, 80), c["text"], font=font(38, 800), fill="#111", spacing=8)
if app:
    tallcard(d / "app.png", app["adult"], kid["in"])
    tp = Image.open(d / "app.png").convert("RGBA")
tokens = [f"({dad}", "+", str(mom), f"{'+' if plus > 0 else '−'} 5)", "÷ 2", f"= {mid} in"]
ff = font(56, 800)
x0 = W / 2 - ff.getlength(" ".join(tokens)) / 2
tx = [x0 + ff.getlength(" ".join(tokens[:j]) + " " * bool(j)) for j in range(len(tokens))]  # fixed token positions

# 3) one frame per 1/30 s
def frame(t):
    fr = base.copy()
    dr = ImageDraw.Draw(fr)
    fr.paste(card, (0, round(280 - 300 * (1 - back(t / 0.45)))), card)  # the comment drops in
    for k, m in enumerate(fam):
        u = t - starts[1 + k]  # time since this member is named
        hop = 46 * math.sin(math.pi * min(max(u / 0.38, 0), 1))
        x = xs[k] + 5 * math.sin(t * 2.4 + k * 1.7)  # idle sway
        top = figure(fr, x, GROUND - hop, m["in"] * PX, m["color"], k, hats)
        if u >= 0:
            tag(dr, x, top - (m["in"] * PX * 0.07 + 30 if hats else 34), ftin(round(36 + (m["in"] - 36) * ease(u / 0.5))), m["color"], round(44 * min(1.25, back(u / 0.3))) or 1)
    u = t - starts[F]
    for j, tk in enumerate(tokens):  # the formula builds token by token over its line
        p = (u - j * dur[F] / len(tokens) * 0.85) / 0.25
        if p > 0: dr.text((tx[j], 1282), tk, font=ff, fill="#C99A00" if j == len(tokens) - 1 else "#111", anchor="lm")
    u = t - starts[R]
    if u < 0:  # empty "kid at 18" slot, pulsing
        dr.text((xs[-1], GROUND - 300), "?", font=font(round(250 + 14 * math.sin(t * 6)), 900), fill=YELLOW, anchor="mm", stroke_width=8, stroke_fill=INK)
    else:  # the kid at 18 grows out of the slot with a live counter
        g = 36 + (mid - 36) * ease(u / 0.9)
        ghost = Image.new("RGBA", (W, H))
        gtop = figure(ghost, xs[-1], GROUND - 40 * math.sin(math.pi * min(max((t - RES) / 0.4, 0), 1)), g * PX, (247, 197, 0, 190), 99, hats)
        fr.paste(ghost, (0, 0), ghost)
        tag(dr, xs[-1], gtop - 34, ftin(round(g)), "#C99A00")
        s = back((t - RES) / 0.35)
        if s > 0.02:
            dr.text((W / 2 - 40, 1380), ftin(mid), font=font(round(150 * s), 900), fill=YELLOW, anchor="mm", stroke_width=8, stroke_fill="#111")
            dr.text((W / 2 + 190, 1395), f"± {rng} in", font=font(48, 800), fill="#111", anchor="lm")
    if app and starts[R + 1] <= t:  # the TallPlan card springs up on its line and drops away on the outro
        y = 560 + 1400 * (1 - back((t - starts[R + 1]) / 0.45)) + 1400 * ease((t - starts[R + 2]) / 0.4)
        if y < H: fr.paste(tp, ((W - tp.width) // 2, round(y)), tp)
    z = 1 + 0.03 * t / total + 0.07 * math.exp(-((t - RES) * 5) ** 2)  # slow push + a punch on the result
    return fr.resize((W, H), Image.BILINEAR, box=(W / 2 * (1 - 1 / z), H * 0.42 * (1 - 1 / z), W - W / 2 * (1 - 1 / z), H - H * 0.58 * (1 - 1 / z)))

hits = [(0.05, "whoosh")] + [(starts[1 + k], "pop") for k in range(len(fam))] + [(starts[F], "whoosh"), (starts[R], "rise"), (RES, "ding")]
if app: hits += [(starts[R + 1], "whoosh"), (starts[R + 2], "whoosh")]
render(d, total, frame, hits, starts[-1] if app else None)
