"""plan.json with four extras, for "Don't Be Late":
  "cams"   free film cameras (bounce/camera/free_cam.py); "on": an actor, a prop, or "giant:mouth" / "giant:handR"
  "giant"  the giant's acting (bounce/moves/giant_moves.py); times may be words
  "grab"   things carried or thrown: {"what": actor or prop name, "keys": [[t, where, [dx, dy, dz], arc, size], ...], "spin", "yaw", "hide"},
           where = [x, y, z] or one of the giant's points ("handR", "mouth"), followed as it moves
  "sizes"  (whole plan) {"bro": 0.72}: a smaller copy of a character"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("TOWN_ROOT") or os.path.join(HERE, "..", "..")
sys.path[:0] = [os.path.join(ROOT, "bounce", "tools"), os.path.join(ROOT, "bounce", "moves"), os.path.join(ROOT, "bounce", "camera")]
import plan_story  # noqa: E402
import giant_moves as G  # noqa: E402
from free_cam import Rig  # noqa: E402

CLIP = os.path.join(ROOT, "bounce", "clips", "dont_be_late")
if not os.path.exists(os.path.join(CLIP, "plan.json")):        # on another computer: the files next to this one
    CLIP = HERE
FPS, SEGMENTS, frames_of, _build = plan_story.load(CLIP)
PLAN = plan_story.Plan(CLIP)
SIZES = PLAN.p.get("sizes", {})


def build(index=None):                        # bounce/run.py draws beat number SEG
    i = int(os.environ.get("SEG", "0")) if index is None else index
    S = _build(i)
    b = PLAN.p["beats"][i]
    T0 = frames_of(b["_t0"], b["_t1"])[0] / FPS
    who = {a.name: a for a in S.actors}
    n = int(round(S.duration * FPS)) + 1
    at = lambda v: plan_story._at(b, v, T0)  # noqa: E731
    # ---- the giant
    track, pts = [], []
    if b.get("giant"):
        g = dict(b["giant"])
        g["moves"] = [[at(m[0])] + list(m[1:]) for m in g.get("moves", [])]
        g["steps"] = [[at(s[0]), [at(q) for q in s[1]], s[2], s[3]] for s in g.get("steps", [])]
        track = [{k: round(float(v), 4) for k, v in G.at_time(g, f / FPS).items()} for f in range(n)]
        pts = [{k: [round(float(q), 3) for q in v] for k, v in G.points(c).items()} for c in track]
        gp = dict(kind="giant", name="giant", pos=(0, 0, 0), size=(20, 14, 44), track=track)
        if "hide" in g:
            gp["vis"] = [[0.0, True], [at(g["hide"]), False]]
        S.props.append(gp)
        for s in g["steps"]:
            for q, t in enumerate(s[1]):
                c = pts[min(n - 1, int(round(t * FPS)))]
                foot = c["toesR"] if c["toesR"][2] < c["toesL"][2] else c["toesL"]
                if 0 < t < S.duration:
                    S.effect(t, "dust", pos=(foot[0], foot[1], .2), n=16, spread=9.0, size=1.5)

    def point(where, t):
        return pts[max(0, min(n - 1, int(round(t * FPS))))][where] if isinstance(where, str) else where
    # ---- carried and thrown things
    moved = {}
    for q in b.get("grab", []):
        ks = [[at(k[0]), k[1], (k[2] if len(k) > 2 else None) or [0, 0, 0], k[3] if len(k) > 3 else 0, k[4] if len(k) > 4 else 1] for k in q["keys"]]
        out = []
        for f in range(n):
            t = f / FPS
            a = max((k for k in ks if k[0] <= t + 1e-6), key=lambda k: k[0], default=ks[0])
            z = min((k for k in ks if k[0] > t + 1e-6), key=lambda k: k[0], default=a)
            u = 0 if z is a else (t - a[0]) / (z[0] - a[0])
            pa, pz = point(a[1], t), point(z[1], t)
            p = [(pa[j] + a[2][j]) * (1 - u) + (pz[j] + z[2][j]) * u for j in range(3)]
            p[2] += z[3] * 4 * u * (1 - u)
            out.append(p + [a[4] + (z[4] - a[4]) * u])
        first = max(0, int(math.ceil(ks[0][0] * FPS - 1e-6))) if q.get("wait") else 0
        moved[q["what"]] = (first, out)
        if q["what"] not in who:
            pr = next(p for p in S.props if p.get("name") == q["what"])
            pr["path"] = [(f / FPS, o[0], o[1], q.get("yaw", 0) + q.get("turn", 0) * f / FPS, o[2], q.get("pitch", 0) + (q.get("spin", 0) * max(0, f / FPS - ks[0][0])), o[3]) for f, o in enumerate(out)]
            if "hide" in q:
                pr["vis"] = [[0.0, True], [at(q["hide"]), False]]
        elif "hide" in q:
            who[q["what"]].show(at(q["hide"]), False)
    # ---- small people, and people who are carried
    bake0 = S.bake

    def bake(fps=30):
        d = bake0(fps)
        for f, fr in enumerate(d["frames"]):
            for name, st in fr["actors"].items():
                k = SIZES.get(name, 1.0)
                if k != 1:
                    z0 = who[name].sample(f / fps)["root.z"]
                    st["loc"] = (st["loc"][0], st["loc"][1], z0 + (st["loc"][2] - z0) * k)
                if name in moved and f >= moved[name][0]:
                    st["loc"] = tuple(moved[name][1][min(f, n - 1)][:3])
        d["sizes"] = {a: k for a, k in SIZES.items() if a in who}
        d["points"] = pts[:len(d["frames"])]
        d["things"] = {w: v[1][:len(d["frames"])] for w, v in moved.items()}
        return d
    S.bake = bake

    def follow(on):
        if not on:
            return None
        if on.startswith("giant:"):
            return lambda t: point(on[6:], t)
        if on in moved:
            return lambda t: moved[on][1][max(0, min(n - 1, int(round(t * FPS))))][:3]
        return lambda t: tuple(who[on].value(c, t) for c in ("root.x", "root.y", "root.z"))
    S.cuts = [(at(c["at"]), Rig([[at(k[0])] + k[1:] for k in c["keys"]], follow(c.get("on")), c.get("still", False), c.get("floor", .3))) for c in b["cams"]]
    S.cuts[0] = (0.0, S.cuts[0][1])
    return S
