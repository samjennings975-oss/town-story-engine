"""Small stills of the beats on one sheet: look.py <beats, e.g. 0,3-5> [where in each shot, e.g. 0.1,0.9] [out.jpg] [WxH]"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
import story  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

sys.path[:0] = [os.path.join(story.ROOT, "bounce", "core"), story.ROOT]
import anim  # noqa: E402
import settings  # noqa: E402

todo = []
for p in sys.argv[1].split(","):
    a, _, b = p.partition("-")
    todo += range(int(a), int(b or a) + 1)
at = [float(v) for v in (sys.argv[2] if len(sys.argv) > 2 else "0.1,0.95").split(",")]
res = sys.argv[4] if len(sys.argv) > 4 else "270x480"
T = "/tmp/giant_look"


def one(i):
    S = story.build(i)
    data = S.bake(story.FPS)
    n = len(data["frames"])
    cuts = sorted(int(round(t * story.FPS)) for t, _ in S.cuts) + [n]
    fr = sorted({min(n, 1 + c0 + int((c1 - c0 - 1) * u)) for c0, c1 in zip(cuts, cuts[1:]) if c1 > c0 for u in at})
    os.makedirs(T, exist_ok=True)
    anim.save(data, "%s/%d.json" % (T, i))
    r = subprocess.run([settings.blender_exe(), "-b", "--python", os.path.join(story.ROOT, "bounce/render/blender_render.py"), "--", "%s/%d.json" % (T, i), "%s/%d" % (T, i), "--res", res, "--samples", "2", "--quality", "preview",
                        "--blur", "0", "--stills", ",".join(map(str, fr))], capture_output=True, text=True)
    if "RENDERED" not in r.stdout:
        print("beat", i, "failed", r.stdout[-700:], r.stderr[-1800:])
        return []
    return [(i, f, "%s/%d/%04d.png" % (T, i, f)) for f in fr]


with ThreadPoolExecutor(4) as ex:
    got = [s for g in ex.map(one, todo) for s in g]
w, h = map(int, res.split("x"))
cols = min(len(got), 9)
sheet = Image.new("RGB", (w * cols, h * -(-len(got) // cols)))
for k, (i, f, p) in enumerate(got):
    im = Image.open(p).convert("RGB")
    ImageDraw.Draw(im).text((4, 4), "%d: %d" % (i, f), fill=(255, 0, 90), font_size=20)
    sheet.paste(im, (k % cols * w, k // cols * h))
sheet.save(sys.argv[3] if len(sys.argv) > 3 else "/tmp/look.jpg", quality=88)
