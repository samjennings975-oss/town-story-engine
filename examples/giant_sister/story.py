"""My Giant Little Sister. Like every plan.json story, but beats bring their own film cameras ("cams"): free position, target, roll and lens,
keyed per moment, so the camera can rush, whip and fall. Used for the "extreme" style."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("TOWN_ROOT") or os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bounce", "tools"))
import plan_story  # noqa: E402

CLIP = HERE                                   # plan.json and timings.json live next to this file
DRAWN = os.path.join(ROOT, "bounce", "clips", "giant_sister")
FPS, SEGMENTS, frames_of, _build = plan_story.load(CLIP)
PLAN = plan_story.Plan(CLIP)
EASE = dict(lin=lambda u: u, out=lambda u: 1 - (1 - u) ** 3, slam=lambda u: 1 - (1 - u) ** 5, smooth=lambda u: u * u * (3 - 2 * u))
EASE["in"] = lambda u: u ** 3


class Rig:
    """keys: [t, px, py, pz, tx, ty, tz, roll, fov, (ease into this key)]. on: an actor everything is measured from."""

    def __init__(self, keys, on=None):
        self.keys, self.on = keys, on

    def sample(self, t):
        ks = self.keys
        v = list(ks[-1][1:9]) if t >= ks[-1][0] else list(ks[0][1:9])
        for a, b in zip(ks, ks[1:]):
            if a[0] <= t < b[0]:
                u = EASE[b[9] if len(b) > 9 else "smooth"]((t - a[0]) / (b[0] - a[0]))
                v = [p + (q - p) * u for p, q in zip(a[1:9], b[1:9])]
        for a in [self.on] if self.on else []:
            for i, ch in enumerate(("root.x", "root.y", "root.z")):
                o = a.value(ch, t)
                v[i] += o
                v[i + 3] += o
        # hand-held: never quite still
        v[0] += 0.05 * math.sin(t * 9.1)
        v[2] = max(0.3, v[2] + 0.05 * math.sin(t * 7.3 + 1))
        return dict(pos=tuple(v[:3]), target=tuple(v[3:6]), roll=v[6] + 0.5 * math.sin(t * 6.1), fov=v[7], sx=0.0, sy=0.0)


def build(index=None):                        # bounce/run.py draws beat number SEG
    i = int(os.environ.get("SEG", "0")) if index is None else index
    S = _build(i)
    b = PLAN.p["beats"][i]
    T0 = frames_of(b["_t0"], b["_t1"])[0] / FPS
    who = {a.name: a for a in S.actors}
    at = lambda v: plan_story._at(b, v, T0)  # noqa: E731
    S.cuts = []
    for c in b["cams"]:
        S.cuts.append((at(c["at"]), Rig([[at(k[0])] + k[1:] for k in c["keys"]], who.get(c.get("on")))))
    S.cuts[0] = (0.0, S.cuts[0][1])
    return S

