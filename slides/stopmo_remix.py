# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Stop-motion remix with no image generation: a new topic on the table, hand, paper cutouts and lo-fi of an old stopmo folder
(Drive 03_work/slides/<src>). Gemini (text) plans the scenes only from those cutouts, Gemini TTS voices it, stopmo.py renders.
Packshot only with `ad` (G31), else it ends on a comment ask (G07). `skip=a,b` drops cutouts from the pool (girls, G33).
Usage: uv run stopmo_remix.py <src_folder> <folder> "<brief: topic, hook>" [ad] [skip=cut,cut]   (~$0.01, OpenAI $0)
"""
import json, shutil, subprocess, sys, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "3d"))
from api import gemini

WORK = pathlib.Path.home() / "Library/CloudStorage/GoogleDrive-evgrekov@gmail.com/My Drive/Projects/TT30/tallplan/03_work/slides"
VOICE = "Puck"  # Gemini TTS, upbeat male narrator
src, name, brief = sys.argv[1], sys.argv[2], sys.argv[3]
ad, d = "ad" in sys.argv[4:], HERE / sys.argv[2]
skip = {c for a in sys.argv[4:] if a.startswith("skip=") for c in a[5:].split(",")}
end = "Predict your height in TallPlan." if ad else "Comment your age and height below."
old = json.loads((HERE / src / "plan.json").read_text())
assert skip <= old["cuts"].keys(), f"❌ unknown cutouts in skip: {skip - old['cuts'].keys()}"
old["cuts"] = {k: v for k, v in old["cuts"].items() if k not in skip}
d.mkdir(exist_ok=True)
for f in ["table.png", "hand.png", "music.mp3", *(f"cut_{k}.png" for k in old["cuts"])]:
    if not (d / f).exists(): shutil.copy(WORK / src / f, d / f)

plan_f = d / "plan.json"
if not plan_f.exists():
    print(f"🧭 planning on {src} cutouts ({', '.join(old['cuts'])})...")
    prompt = (HERE / "stopmo.txt").read_text().replace('"Predict your height in TallPlan."', f'"{end}"') + f"""
REMIX: the paper cutouts already exist. "cuts" must be exactly this dict, unchanged; items may use only these names: {json.dumps(old["cuts"])}
Keep "surface": {json.dumps(old["surface"])}, "cut_style": {json.dumps(old["cut_style"])}, "openai_voice": "{old["openai_voice"]}".
The viewer and any person in the story is a boy / young man.{"" if ad else " Never mention TallPlan or any app."}
Brief for this ad: {brief}"""
    plan = json.loads(gemini("gemini-3.8-flash", [{"text": prompt}], responseMimeType="application/json")[0]["text"])
    bad = [it["cut"] for s in plan["scenes"] for it in s["items"] if "cut" in it and it["cut"] not in old["cuts"]]
    assert not bad, f"❌ plan uses cutouts outside {src}: {bad}"
    assert plan["scenes"][-1]["vo"] == end, f"❌ last line is not \"{end}\""
    plan |= {"cuts": old["cuts"], "surface": old["surface"], "cut_style": old["cut_style"], "tts_voice": VOICE, "ad": ad}
    plan_f.write_text(json.dumps(plan, indent=1))
subprocess.run(["uv", "run", HERE / "stopmo.py", name, "", d / "music.mp3"], check=True)
