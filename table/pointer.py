# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Realistic hand holding a pointer (jade chopstick) that drags the paper strip in table.py: Gemini image on magenta, keyed.
  uv run pointer.py <name> "<object>"   -> pointers/<name>.png (tip = top-left end; idempotent, delete raw to redo)
"""
import sys, pathlib
import numpy as np
from PIL import Image, ImageFilter
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "3d"))
import api

name, obj = sys.argv[1], sys.argv[2]
raw, out = HERE / f"pointers/{name}_raw.png", HERE / f"pointers/{name}.png"
raw.parent.mkdir(exist_ok=True)
if not raw.exists():
    print(f"🖼️  {name}: {obj}...")
    raw.write_bytes(api.data(api.gemini("gemini-3.1-flash-image", [{"text":
        f"Photorealistic close-up photo, top-down view: a real young man's right hand holding {obj} like a pen, "
        "the hand enters from the bottom-right corner of the frame and is cut by the frame edge, the stick points diagonally up-left "
        "with its thin tip near the top-left of the frame. Natural skin, soft daylight, realistic soft details. "
        "Isolated on a solid flat pure magenta #FF00FF background, no shadow, nothing else."}],
        responseModalities=["IMAGE"], imageConfig={"aspectRatio": "9:16"})))
a = np.array(Image.open(raw).convert("RGBA"))
r, g, b = (a[..., i].astype(int) for i in range(3))
a[..., 3] = np.where((r - g > 25) & (b - g > 25), 0, 255)  # magenta and its fringe → transparent (skin and jade never have b > g)
im = Image.fromarray(a)
im.putalpha(im.getchannel("A").filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(3)))  # drop specks, eat the edge halo
im.crop(im.getbbox()).save(out)
print(f"✅ {out} · 💰 ~${api.spent:.3f}")
