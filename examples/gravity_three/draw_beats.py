"""Draws whole beats and checks every frame. Run it again to redraw only what is missing or broken.

    python examples/gravity_three/draw_beats.py OUT_FOLDER [beats 0-41] [WxH 1080x1920] [final|preview] [Blenders at once 2] [samples 16]

-> OUT_FOLDER/00/0001.png ... and OUT_FOLDER/frames.json (how many frames each beat has). settings.json "gpu_backend" is used."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(ROOT, "bounce", "core"), ROOT]
import story  # noqa: E402
import anim  # noqa: E402
import settings  # noqa: E402

a = sys.argv[1:] + ["", "0-%d" % (len(story.SEGMENTS) - 1), "1080x1920", "final", "2", "16"][len(sys.argv) - 1:]
OUT, RES, QUALITY, SAMPLES = os.path.abspath(a[0]), a[2], a[3], a[5]
gpu = settings.load().get("gpu_backend")


def light(p):
    try:
        return np.asarray(Image.open(p).convert("RGB").resize((27, 48)), np.float32)
    except Exception:
        return None


def broken(d, n, cuts):
    """Frames that are missing, black, or unlike both neighbours while those agree with each other."""
    v, bad = [light("%s/%04d.png" % (d, i + 1)) for i in range(n)], []
    for i, p in enumerate(v):
        if p is None or p.mean() < 6 or p.std() < 2:
            bad.append(i + 1)
        elif 0 < i < n - 1 and v[i - 1] is not None and v[i + 1] is not None and i not in cuts and i + 1 not in cuts:
            q = np.abs(v[i - 1] - v[i + 1]).mean()
            if min(np.abs(p - v[i - 1]).mean(), np.abs(p - v[i + 1]).mean()) > 18 + 1.6 * q:
                bad.append(i + 1)
    return bad


def one(i):
    S = story.build(i)
    data = S.bake(story.FPS)
    n, d = len(data["frames"]), "%s/%02d" % (OUT, i)
    for who, v in data["frames"][0]["actors"].items():     # the bake gives the very first frame no face: use the next one's
        if v.get("face") is None and n > 1:
            v["face"] = data["frames"][1]["actors"][who].get("face")
    cuts = {int(np.ceil(t * story.FPS - 1e-6)) for t, _ in S.cuts}
    os.makedirs(d, exist_ok=True)
    anim.save(data, d + ".json")
    for turn in range(3):
        todo = broken(d, n, cuts)
        if not todo:
            break
        for f in todo:
            if os.path.exists("%s/%04d.png" % (d, f)):
                os.remove("%s/%04d.png" % (d, f))
        # the first frame of a run is drawn twice: the first time its faces are wrong
        r = subprocess.run([settings.blender_exe()] + (["--gpu-backend", gpu] if gpu else []) + ["-b", "--python", os.path.join(ROOT, "bounce", "render", "blender_render.py"), "--", d + ".json", d,
                            "--res", RES, "--samples", SAMPLES, "--quality", QUALITY, "--blur", "0", "--stills", ",".join(map(str, [todo[0]] + todo))], capture_output=True, text=True)
        if "RENDERED" not in r.stdout:
            print("beat", i, r.stdout[-600:], r.stderr[-600:], flush=True)
    left = broken(d, n, cuts)
    print("beat %02d: %d frames%s" % (i, n, ", LOOK AT " + str(left) if left else ", all good"), flush=True)
    return i, n


if __name__ == "__main__":
    lo, _, hi = a[1].partition("-")
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(int(a[4])) as p:
        r = dict(p.map(one, range(int(lo), int(hi or lo) + 1)))
    json.dump(r, open(OUT + "/frames.json", "w"))
    print("ALL DRAWN", sum(r.values()), "frames")
