"""Re-encode every final in a 01_ready format folder so files are technically new
(different encode, crop/scale, color, gop, audio, metadata) while content stays the same.

usage: python3 tools/renew.py <folder>   e.g. 7_muscle, "7 muscle" or muscle
in place: old <name>.mp4 -> _banned/<name>.mp4, renewed -> new_<name>.mp4
carousel folders (subfolder per post with PNG slides): same per subfolder, images get a still-image renew
"""
import json, random, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

READY = Path.home() / "Library/CloudStorage/GoogleDrive-evgrekov@gmail.com/My Drive/Projects/TT30/tallplan/01_ready"


def probe(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate", "-of", "json", str(f)],
                         capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    n, d = map(int, s["r_frame_rate"].split("/"))
    return s["width"], s["height"], n / d


def renew(src, dst):
    w, h, fps = probe(src)
    r = random.uniform
    z = r(1.01, 1.03)  # zoom-in crop, scaled back to original size
    vf = (f"crop=iw/{z:.4f}:ih/{z:.4f}:(iw-iw/{z:.4f})*{r(0.3, 0.7):.3f}:(ih-ih/{z:.4f})*{r(0.3, 0.7):.3f},"
          f"scale={w}:{h}:flags=lanczos,"
          f"eq=brightness={r(-0.015, 0.015):.4f}:contrast={r(0.98, 1.02):.4f}:saturation={r(0.97, 1.04):.4f},"
          f"noise=alls={random.randint(1, 3)}:allf=t")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000000Z")
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{random.randint(1, 3) / fps:.4f}", "-i", str(src),
           "-map", "0:v:0", "-map", "0:a?", "-map_metadata", "-1", "-map_chapters", "-1",
           "-vf", vf, "-c:v", "libx264", "-preset", random.choice(["medium", "slow", "fast"]),
           "-crf", str(random.randint(18, 22)), "-g", str(random.randint(48, 120)),
           "-bf", str(random.randint(2, 3)), "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-af", f"volume={r(-0.6, 0.6):.2f}dB", "-c:a", "aac", "-b:a", f"{random.choice([160, 176, 192])}k",
           "-ar", random.choice(["44100", "48000"]),
           "-metadata", f"creation_time={now}", "-movflags", "+faststart", str(dst)]
    subprocess.run(cmd, check=True)


def renew_img(src, dst):
    """Same idea for a still slide: slight crop-zoom back to size, color tweak, light noise, no metadata."""
    w, h, _ = probe(src)
    r = random.uniform
    z = r(1.008, 1.02)
    vf = (f"crop=iw/{z:.4f}:ih/{z:.4f}:(iw-iw/{z:.4f})*{r(0.3, 0.7):.3f}:(ih-ih/{z:.4f})*{r(0.3, 0.7):.3f},"
          f"scale={w}:{h}:flags=lanczos,"
          f"eq=brightness={r(-0.012, 0.012):.4f}:contrast={r(0.985, 1.015):.4f}:saturation={r(0.97, 1.04):.4f},"
          f"noise=alls={random.randint(1, 3)}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map_metadata", "-1", "-vf", vf,
                    "-frames:v", "1", "-update", "1", str(dst)], check=True)


def renew_dir(folder):
    """Renew every image in one folder (a carousel post): old -> _banned/<name>, renewed -> new_<name>."""
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg"))
    (folder / "_banned").mkdir(exist_ok=True)
    for f in files:
        old = folder / "_banned" / f.name
        assert not old.exists(), f"❌ {old} already exists"
        f.rename(old)
        renew_img(old, folder / f"new_{f.name.removeprefix('new_')}")
    print(f"✅ {folder.name}: {len(files)} images")


def main():
    name = "_".join(sys.argv[1:]).strip("/")  # "3 selfie" -> 3_selfie
    hits = [d for d in READY.iterdir() if d.is_dir() and (d.name == name or d.name.split("_", 1)[-1] == name)]
    assert len(hits) == 1, f"❌ folder '{name}' not found or ambiguous in 01_ready: {hits}"
    folder = hits[0]
    posts = sorted(d for d in folder.iterdir() if d.is_dir() and d.name != "_banned")
    if posts:  # carousel format: one subfolder of slides per post
        print(f"🖼 {folder.name}: {len(posts)} posts")
        for d in posts: renew_dir(d)
        return print(f"🏁 done: {folder}")
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in (".mp4", ".mov"))
    assert files, f"❌ no videos in {folder.name}"
    print(f"🎬 {folder.name}: {len(files)} videos")
    (folder / "_banned").mkdir(exist_ok=True)
    for i, f in enumerate(files, 1):
        old = folder / "_banned" / f.name
        assert not old.exists(), f"❌ {old.name} already exists"
        f.rename(old)  # move first: a new_* source would be overwritten by its own output
        renew(old, folder / f"new_{f.stem.removeprefix('new_')}.mp4")
        print(f"✅ [{i}/{len(files)}] {f.name}")
    print(f"🏁 done: {folder}")


if __name__ == "__main__":
    main()
