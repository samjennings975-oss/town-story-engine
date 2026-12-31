"""Beats drawn on another machine -> the frames finish.py reads:  unpack.py FOLDER_WITH_gs_XX.mp4

Bakes every beat again (camera and heads for the effects), checks that no frame is missing and lists odd ones."""
import glob
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import draw_beats as D  # run as a script: this folder is on the path  # noqa: E402

story, anim = D.story, D.anim


def one(i):
    S = story.build(i)
    data = S.bake(story.FPS)
    n, d = len(data["frames"]), "%s/segs/%d" % (story.CLIP, i)
    shutil.rmtree(d + "/frames", ignore_errors=True)       # only our own unpacked frames
    os.makedirs(d + "/frames")
    anim.save(data, d + "/bake.json")
    src = "%s/gs_%02d.mp4" % (sys.argv[1], i)
    if not os.path.exists(src):
        return "beat %d: NOT HERE" % i
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-fps_mode", "passthrough", d + "/frames/%04d.png"], check=True)
    have = len(glob.glob(d + "/frames/*.png"))
    bad = D.broken(d + "/frames", min(n, have), {int(-(-t * story.FPS // 1)) for t, _ in S.cuts})
    return "beat %d: %d of %d frames%s%s" % (i, have, n, "" if have == n else "  WRONG", "  LOOK AT %s" % bad if bad else "")


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as p:
        r = list(p.map(one, range(len(story.SEGMENTS))))
    print("\n".join(q for q in r if "WRONG" in q or "LOOK" in q or "NOT" in q) or "all %d beats complete" % len(r))
