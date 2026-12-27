"""Finish a video whose beats were drawn on another computer (silent mp4 per beat).

    python bounce/tools/finish_beats.py bounce/clips/<name> <folder with the mp4s> <prefix, e.g. sp_> [--music-db 16 ...]

Unpacks <prefix>00.mp4 ... into the clip, checks the frame counts, repairs the first frame of each beat (it is drawn
with default faces: frame 2 is used instead), then runs story_render.py --only-post (sound, captions, final mix).
"""
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "core"), os.path.dirname(HERE)]
import anim  # noqa: E402
import plan_story  # noqa: E402

clip, src, prefix = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
fps, segs, frames_of, build = plan_story.load(clip)


def one(i):
    d = os.path.join(clip, "segs", str(i))
    fr = os.path.join(d, "frames")
    shutil.rmtree(fr, ignore_errors=True)
    os.makedirs(fr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(src, "%s%02d.mp4" % (prefix, i)), "-fps_mode", "passthrough", os.path.join(fr, "%04d.png")], check=True)
    f0, f1 = frames_of(segs[i][1], segs[i][2])
    n = len(os.listdir(fr))
    shutil.copyfile(os.path.join(fr, "0002.png"), os.path.join(fr, "0001.png"))
    return None if n == f1 - f0 else "beat %d has %d frames, expected %d" % (i, n, f1 - f0)


for i in range(len(segs)):
    os.makedirs(os.path.join(clip, "segs", str(i)), exist_ok=True)
    anim.save(build(i).bake(fps), os.path.join(clip, "segs", str(i), "bake.json"))
missing = [i for i in range(len(segs)) if not os.path.exists(os.path.join(src, "%s%02d.mp4" % (prefix, i)))]
if missing:
    sys.exit("still missing beats: %s" % missing)
with ThreadPoolExecutor(3) as ex:
    bad = [m for m in ex.map(one, range(len(segs))) if m]
if bad:
    sys.exit("\n".join(bad))
sys.exit(subprocess.run([sys.executable, os.path.join(HERE, "story_render.py"), clip, "--only-post"] + sys.argv[4:]).returncode)
