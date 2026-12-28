"""Draws the beats of the sample in chunks, three Blenders at once: draw.py [WxH]  -> segs/<beat>/frames"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(ROOT, "bounce", "core"), ROOT]
import story  # noqa: E402
import anim  # noqa: E402
import settings  # noqa: E402

RES, CHUNK = (sys.argv[1:] or ["720x1280"])[0], 24
jobs = []
for s in range(len(story.SEGMENTS)):
    data = story.build(s).bake(story.FPS)
    d = os.path.join(story.CLIP, "segs", str(s))
    anim.save(data, d + "/bake.json")
    n = len(data["frames"])
    jobs += [(s, d, list(range(a, min(n, a + CHUNK) + (1 if a + CHUNK >= n else 0)))) for a in range(1, n + 1, CHUNK)]


def one(j):
    s, d, fs = j
    fs = [f for f in fs if not os.path.exists("%s/frames/%04d.png" % (d, f))]
    if not fs:
        return
    # the first frame of a run is drawn twice: the first time it has the wrong faces
    r = subprocess.run([settings.blender_exe(), "-b", "--python", os.path.join(ROOT, "bounce/render/blender_render.py"), "--", d + "/bake.json", d + "/frames", "--res", RES,
                        "--samples", "4", "--quality", "preview", "--blur", "0", "--stills", ",".join(map(str, [fs[0]] + fs))], capture_output=True, text=True)
    print(s, fs[0], fs[-1], "ok" if "RENDERED" in r.stdout else r.stdout[-800:] + r.stderr[-800:], flush=True)


with ThreadPoolExecutor(3) as p:
    list(p.map(one, jobs))
print("ALL DRAWN", flush=True)
