# /// script
# dependencies = ["pillow"]
# ///
"""Facts remix with no image generation: a new topic on the art of an old facts folder (its character, poses, icons + photos of all facts folders).
Gemini (text) plans the scenes from that image pool, the images are copied in, Gemini TTS voices it, facts.py renders. Packshot only with `ad`.
Usage: uv run facts_remix.py <src_folder> <folder> "<topic>" "<facts>" <sound_id> [ad]   (~$0.01, OpenAI $0)
"""
import json, shutil, subprocess, sys, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "3d"))
from api import gemini

src, d, topic, facts, sound = HERE / sys.argv[1], HERE / sys.argv[2], *sys.argv[3:6]
ad = sys.argv[6:] == ["ad"]
d.mkdir(exist_ok=True)
old = json.loads((src / "plan.json").read_text())
figs = {f"F{i}_{j}": (src / f"fig{i}_{j}.png", f["pose"]) for i, s in enumerate(old["scenes"]) if s["kind"] == "figure" for j, f in enumerate(s["figures"])}
icons = {f"I{i}_{j}": (src / f"icon{i}_{j}.png", c["prompt"]) for i, s in enumerate(old["scenes"]) if s["kind"] == "figure" for j, c in enumerate(s["icons"])}
photos = {f"P{p.parent.name[5:]}_{i}": (p.parent / f"photo{i}.png", s["photo"]) for p in HERE.glob("facts*/plan.json")
          for i, s in enumerate(json.loads(p.read_text())["scenes"]) if s["kind"] == "photo" and (p.parent / f"photo{i}.png").exists()}
pool = figs | icons | photos

plan_f = d / "plan.json"
if not plan_f.exists():
    print(f"🧭 planning {topic} on {src.name} art ({len(figs)} figures, {len(icons)} icons, {len(photos)} photos)...")
    ls = lambda p: "\n".join(f"{k}: {v[1]}" for k, v in p.items())
    ending = ('vo "And there\'s way more inside our app. Predict your height in TallPlan.", kind "figure", one happy figure (a phone in hand fits), no heights.' if ad else
              'vo "Follow for more height facts!", kind "figure", one happy figure without a phone, no heights. Never mention any app.')
    prompt = ((HERE / "facts_remix.txt").read_text().replace("{topic}", topic).replace("{facts}", facts).replace("{ending}", ending)
              .replace("{figs}", ls(figs)).replace("{icons}", ls(icons)).replace("{photos}", ls(photos))
              .replace("{palette}", ", ".join(sorted({s["bg"] for s in old["scenes"] if s["kind"] == "figure"}))))
    plan = json.loads(gemini("gemini-3.8-flash", [{"text": prompt}], responseMimeType="application/json")[0]["text"])
    bad = [u for s in plan["scenes"] for u in [s.get("use")] + [x["use"] for x in s.get("figures", []) + s.get("icons", [])] if u and u not in pool]
    assert not bad, f"❌ plan uses images outside the pool: {bad}"
    for i, s in enumerate(plan["scenes"]):  # copy the chosen images under the names facts.py expects, keep their prompts
        if s["kind"] == "photo":
            shutil.copy(pool[s["use"]][0], d / f"photo{i}.png"); s["photo"] = pool[s["use"]][1]
            continue
        for j, f in enumerate(s["figures"]): shutil.copy(pool[f["use"]][0], d / f"fig{i}_{j}.png"); f["pose"] = pool[f["use"]][1]
        for j, c in enumerate(s["icons"]): shutil.copy(pool[c["use"]][0], d / f"icon{i}_{j}.png"); c["prompt"] = pool[c["use"]][1]
    plan |= {"ad": ad, "character": old["character"], "source": src.name}
    for n in ("sheet.png", "reference.mp4"): shutil.copy(src / n, d / n)  # facts.py skips the character sheet and the download
    plan_f.write_text(json.dumps(plan, indent=1))

subprocess.run(["uv", "run", "-q", HERE / "facts.py", "-", d.name, topic, facts, sound, ""], check=True, cwd=HERE)
