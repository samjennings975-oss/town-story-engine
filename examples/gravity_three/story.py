"""plan.json beats with film cameras ("cams", as in examples/zero_extreme/story.py) and free movement for a town without gravity:

    "move":  {name: [[t, x, y, z, yaw, pitch, roll, ease], ...]}     an actor (z = middle of the body, 3.16 when standing) or a
                                                                     named prop (z = its bottom). ease: how it gets to this key
    "limbs": {actor: [[t, {channel: value}, seconds], ...]}          hands and legs straight on the channels
    "flail": {actor: [t0, t1, degrees]}                              arms and legs waving about
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("TOWN_ROOT") or os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "bounce", "tools"), os.path.join(ROOT, "bounce", "core")]
import plan_story  # noqa: E402

CLIP = os.path.join(ROOT, "bounce", "clips", "gravity_three")
if not os.path.exists(os.path.join(CLIP, "plan.json")):          # drawn on another machine: the copies next to this file
    CLIP = HERE
FPS, SEGMENTS, frames_of, _build = plan_story.load(CLIP)
PLAN = plan_story.Plan(CLIP)
EASE = dict(lin=lambda u: u, out=lambda u: 1 - (1 - u) ** 3, slam=lambda u: 1 - (1 - u) ** 5, smooth=lambda u: u * u * (3 - 2 * u), g=lambda u: u * u)
EASE["in"] = lambda u: u ** 3
EASE["over"] = lambda u: 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2             # goes a little too far and comes back


def glide(ks, t, n):
    """n values after the time of each key, eased."""
    if t <= ks[0][0]:
        return list(ks[0][1:n + 1])
    for a, b in zip(ks, ks[1:]):
        if t < b[0]:
            u = EASE[b[n + 1] if len(b) > n + 1 else "smooth"]((t - a[0]) / (b[0] - a[0]))
            return [p + (q - p) * u for p, q in zip(a[1:n + 1], b[1:n + 1])]
    return list(ks[-1][1:n + 1])


class Rig:
    """keys: [t, px, py, pz, tx, ty, tz, roll, fov, (ease into this key)]. on: an actor everything is measured from."""

    def __init__(self, keys, on=None):
        self.keys, self.on = keys, on

    def sample(self, t):
        v = glide(self.keys, t, 8)
        if self.on:
            for i, ch in enumerate(("root.x", "root.y", "root.z")):
                o = self.on.value(ch, t) + (MIDDLE if i == 2 and getattr(self.on, "drifts", False) else 0)
                v[i] += o
                v[i + 3] += o
        v[0] += 0.05 * math.sin(t * 9.1)                      # hand-held: never quite still
        v[2] = max(0.3, v[2] + 0.05 * math.sin(t * 7.3 + 1))
        return dict(pos=tuple(v[:3]), target=tuple(v[3:6]), roll=v[6] + 0.5 * math.sin(t * 6.1), fov=v[7], sx=0.0, sy=0.0)


MIDDLE = 3.0                                     # the engine counts height from the feet
BODY = ("root.x", "root.y", "root.z", "root.yaw", "torso.pitch", "torso.roll")


def drift(a, ks, dur):
    a.key(0, {"root.ground": 0.0}, "linear")
    a.nospring(list(BODY) + ["root.ground"], -1, 1e9)
    for i in range(int(dur * FPS) + 2):
        t = i / FPS
        v = glide(ks, t, 6)
        v[2] -= MIDDLE
        a.key(t, dict(zip(BODY, v)), "linear")
    a.drifts = True


def flail(a, t0, t1, amp):
    ph = sum(map(ord, a.name))

    @a.layer
    def fn(_a, t):
        k = max(0.0, min(1.0, (t - t0) / 0.15, (t1 - t) / 0.15)) * amp
        if k <= 0:
            return {}
        s = lambda f, p: math.sin(2 * math.pi * f * t + p + ph)  # noqa: E731
        return {"larm.swing": k * s(2.3, 0), "rarm.swing": k * s(2.6, 2), "larm.raise": .5 * k * s(1.9, 1), "rarm.raise": .5 * k * s(2.1, 4),
                "lleg.swing": .8 * k * s(2.4, 3), "rleg.swing": .8 * k * s(2.2, 5), "head.turn": .3 * k * s(1.3, 1)}


def build(index=None):                        # bounce/run.py draws beat number SEG
    i = int(os.environ.get("SEG", "0")) if index is None else index
    S = _build(i)
    b = PLAN.p["beats"][i]
    T0 = frames_of(b["_t0"], b["_t1"])[0] / FPS
    who = {a.name: a for a in S.actors}
    things = {p.get("name"): p for p in S.props}
    at = lambda v: plan_story._at(b, v, T0)  # noqa: E731
    for n, keys in b.get("move", {}).items():
        ks = [[at(k[0])] + k[1:] for k in keys]
        if n in who:
            drift(who[n], ks, S.duration)
            continue
        out = []
        for f in range(int(S.duration * FPS) + 2):
            x, y, z, yaw, pitch, roll = glide(ks, f / FPS, 6)
            out.append((f / FPS, x, y, yaw, z, pitch, things[n].get("scale", 1.0), roll))
        things[n]["path"] = out
    for n, keys in b.get("limbs", {}).items():
        for k in keys:
            t = at(k[0])
            if t < 0.03:
                who[n].key(-1, k[1])
                who[n].key(0, k[1])
            else:
                who[n].move(t, k[2] if len(k) > 2 else 0.12, k[1])
    for n, (t0, t1, amp) in b.get("flail", {}).items():
        flail(who[n], at(t0), at(t1), amp)
    S.cuts = []
    for c in b["cams"]:
        S.cuts.append((at(c["at"]), Rig([[at(k[0])] + k[1:] for k in c["keys"]], who.get(c.get("on")))))
    S.cuts[0] = (0.0, S.cuts[0][1])
    return S
