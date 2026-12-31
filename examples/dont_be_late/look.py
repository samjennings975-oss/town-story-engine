"""Quick stills of a few beats: look.py out.jpg [--beats 0,3] [--at .15,.8] [--res 270x480]   (three beats at a time)"""
import argparse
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

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--beats", default="0-%d" % (len(story.SEGMENTS) - 1))
ap.add_argument("--at", default=".15,.85")
ap.add_argument("--res", default="270x480")
ap.add_argument("--cols", type=int, default=8)
a = ap.parse_args()
todo = []
for p in a.beats.split(","):
    lo, _, hi = p.partition("-")
    todo += range(int(lo), int(hi or lo) + 1)
tmp = tempfile.mkdtemp()


def one(i):
    S = story.build(i)
    d = S.bake(story.FPS)
    n = len(d["frames"])
    cuts = [int(round(t * story.FPS)) for t, _ in S.cuts] + [n]
    fr = sorted({max(1, min(n, 1 + c + int((e - c - 1) * float(u)))) for c, e in zip(cuts, cuts[1:]) for u in a.at.split(",")})
    anim.save(d, "%s/%d.json" % (tmp, i))
    r = subprocess.run([settings.blender_exe(), "-b", "--python", os.path.join(ROOT, "bounce/render/blender_render.py"), "--", "%s/%d.json" % (tmp, i), "%s/%d" % (tmp, i), "--res", a.res,
                        "--samples", "2", "--quality", "preview", "--blur", "0", "--stills", ",".join(map(str, [fr[0]] + fr))], capture_output=True, text=True)
    if "RENDERED" not in r.stdout:
        print("beat", i, "failed", r.stdout[-600:], r.stderr[-1500:])
        return []
    return [(i, f, "%s/%d/%04d.png" % (tmp, i, f)) for f in fr]


with ThreadPoolExecutor(4) as ex:
    shots = [s for q in ex.map(one, todo) for s in q]
w, h = map(int, a.res.split("x"))
sheet = Image.new("RGB", (w * a.cols, h * -(-len(shots) // a.cols)))
for k, (i, f, p) in enumerate(shots):
    im = Image.open(p).convert("RGB")
    ImageDraw.Draw(im).text((5, 5), "b%d f%d" % (i, f), fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0), font_size=20)
    sheet.paste(im, (k % a.cols * w, k // a.cols * h))
sheet.save(a.out, quality=88)
print(len(shots), "stills")
