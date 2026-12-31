"""Small test pictures from every shot on one sheet: stills.py [beats 0,3-5] [where in each shot 0.2,0.8] out.jpg [WxH] [columns]"""
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(ROOT, "bounce", "core"), ROOT]
import story  # noqa: E402
import anim  # noqa: E402
import settings  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

beats, where, out = sys.argv[1:4]
res, cols = (sys.argv[4:] + ["270x480"])[0], int((sys.argv[5:] + ["10"])[0])
todo = []
for part in beats.split(","):
    lo, _, hi = part.partition("-")
    todo += range(int(lo), int(hi or lo) + 1)
tmp = tempfile.mkdtemp()


def one(i):
    S = story.build(i)
    data = S.bake(story.FPS)
    n = len(data["frames"])
    cuts = [int(round(t * story.FPS)) for t, _ in S.cuts] + [n]
    fr = sorted({1 + min(n - 1, a + int((b - a - 1) * float(u))) for a, b in zip(cuts, cuts[1:]) if b > a for u in where.split(",")})
    d = "%s/%d" % (tmp, i)
    os.makedirs(d)
    anim.save(data, d + "/bake.json")
    r = subprocess.run([settings.blender_exe(), "-b", "--python", os.path.join(ROOT, "bounce/render/blender_render.py"), "--", d + "/bake.json", d, "--res", res, "--samples", "2",
                        "--quality", os.environ.get("Q", "preview"), "--blur", "0", "--stills", ",".join(map(str, [fr[0]] + fr))], capture_output=True, text=True)
    if "RENDERED" not in r.stdout:
        print("beat", i, "failed", r.stdout[-1200:], r.stderr[-1500:])
        return []
    return [(i, f, "%s/%04d.png" % (d, f)) for f in fr]


with ThreadPoolExecutor(4) as p:
    shots = [s for g in p.map(one, todo) for s in g]
w, h = map(int, res.split("x"))
sheet = Image.new("RGB", (w * cols, h * -(-len(shots) // cols)))
for k, (i, f, p) in enumerate(shots):
    im = Image.open(p).convert("RGB")
    ImageDraw.Draw(im).text((6, 4), "%d  %.2f" % (i, (f - 1) / story.FPS), fill=(255, 0, 80), font_size=22)
    sheet.paste(im, (k % cols * w, k // cols * h))
sheet.save(out, quality=88)
print(out, len(shots))
