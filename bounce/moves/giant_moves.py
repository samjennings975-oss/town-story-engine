"""The giant's acting: poses and steps in time -> joint values per frame, and where its hands, feet and mouth are.

Pure python + numpy (no Blender). The body is drawn by render/giant.py from the same joint table.
A track: dict(at=[x, y, yaw], start={channel: value}, moves=[[t, {channel: value}, seconds, ease], ...],
              steps=[[t_start, [landing times], x1, y1], ...])
Channels (degrees unless said): lean (forward), roll, twist; nod (down), turn (to its left), tilt, jaw (open);
aRs/aLs arm swing forward, aRr/aLr arm out sideways, aRe/aLe elbow; lRs/lLs leg swing forward, lRr/lLr leg out, lRk/lLk knee;
gRf/gLf foot; brow (- angry, + worried); ex/ez pupils sideways / up (studs), pup pupil size, lid 0 open .. 1 shut; up: body height in studs;
size_* : legR legL armR armL torso head (1 = normal, 0 = gone); sign: the road sign; all: the whole giant.
"""
import math

import numpy as np

HIP = 15.0
# joint: (parent, place in the parent's space)
JOINTS = {
    "hips": (None, (0, 0, HIP)),
    "torso": ("hips", (0, 0, 0)),
    "neck": ("torso", (0, 1.0, 14.5)),
    "skull": ("neck", (0, -3.5, 4.5)),
    "jaw": ("neck", (0, -3.5, 4.5)),
    "armR": ("torso", (10.4, 0, 12.0)), "elbowR": ("armR", (0, 0, -9.5)),
    "armL": ("torso", (-10.4, 0, 12.0)), "elbowL": ("armL", (0, 0, -9.5)),
    "legR": ("hips", (4.4, 0, 0)), "kneeR": ("legR", (0, 0, -7.2)), "footR": ("kneeR", (0, 0, -6.0)),
    "legL": ("hips", (-4.4, 0, 0)), "kneeL": ("legL", (0, 0, -7.2)), "footL": ("kneeL", (0, 0, -6.0)),
}
POINTS = {"handR": ("elbowR", (0, 0.4, -12.5)), "handL": ("elbowL", (0, 0.4, -12.5)), "mouth": ("neck", (0, 5.5, 4.2)), "lips": ("neck", (0, 9.5, 4.0)),
          "toesR": ("footR", (0, 4.0, -1.0)), "toesL": ("footL", (0, 4.0, -1.0)), "face": ("neck", (0, 8, 8)), "belly": ("torso", (0, 8, 5))}
REST = dict(lean=6, roll=0, twist=0, nod=4, turn=0, tilt=0, jaw=3, aRs=8, aRr=14, aRe=22, aLs=8, aLr=14, aLe=22, lRs=0, lRr=4, lRk=0, lLs=0, lLr=4, lLk=0,
            gRf=0, gLf=0, brow=-14, ex=0, ez=0, pup=1, lid=0, up=0, size_legR=1, size_legL=1, size_armR=1, size_armL=1, size_torso=1, size_head=1, sign=1, all=1)


def angles(c):
    """Channels -> (x, y, z) degrees for each joint."""
    return {"hips": (0, c["roll"], c["twist"]), "torso": (-c["lean"], 0, 0), "neck": (-c["nod"], c["tilt"], c["turn"]),
            "skull": (0.42 * c["jaw"], 0, 0), "jaw": (-0.72 * c["jaw"], 0, 0),
            "armR": (c["aRs"], -c["aRr"], 0), "elbowR": (c["aRe"], 0, 0), "armL": (c["aLs"], c["aLr"], 0), "elbowL": (c["aLe"], 0, 0),
            "legR": (c["lRs"], -c["lRr"], 0), "kneeR": (-c["lRk"], 0, 0), "footR": (c["gRf"], 0, 0),
            "legL": (c["lLs"], c["lLr"], 0), "kneeL": (-c["lLk"], 0, 0), "footL": (c["gLf"], 0, 0)}


def _rot(e):
    x, y, z = (math.radians(v) for v in e)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
            @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))


def points(c):
    """World places of POINTS for full channels c (with x, y, yaw)."""
    a, M = angles(c), {}
    R0, p0 = _rot((0, 0, c["yaw"])), np.array([c["x"], c["y"], 0.0])
    for j, (par, off) in JOINTS.items():
        R, p = M[par] if par else (R0, p0)
        off = np.array(off, float) + (np.array([0, 0, c["up"]]) if par is None else 0)
        M[j] = (R @ _rot(a[j]), p + R @ (off * c["all"]))
    return {k: M[j][1] + M[j][0] @ (np.array(o) * c["all"]) for k, (j, o) in POINTS.items()}


def reach(at, pose, limb, target, point=None):
    """Channel values that bring a hand ("aR", "aL") or foot ("lR", "lL") to a place in the world, for a given pose."""
    from scipy.optimize import minimize
    point = point or {"aR": "handR", "aL": "handL", "lR": "toesR", "lL": "toesL"}[limb]
    ks = [limb + "s", limb + "r", limb + ("e" if limb[0] == "a" else "k")]
    base = dict(REST, **pose, x=at[0], y=at[1], yaw=at[2])
    rest = [base[k] for k in ks]

    def cost(v):
        c = dict(base, **dict(zip(ks, v)))
        d = points(c)[point] - np.array(target, float)
        e = max(0, -v[2]) + max(0, v[2] - 140)
        return float(d @ d) + 1e-4 * sum((a - b) ** 2 for a, b in zip(v, rest)) + e * e + max(0, -30 - v[1]) ** 2
    best = min((minimize(cost, s, method="Nelder-Mead", options=dict(maxiter=1500, xatol=.05, fatol=.005)) for s in ([60, 10, 40], [120, 0, 90], [20, 20, 20])), key=lambda r: r.fun)
    return {k: round(float(v), 1) for k, v in zip(ks, best.x)}


def _ease(kind, u):
    u = min(1.0, max(0.0, u))
    if kind == "lin":
        return u
    if kind == "in":
        return u ** 3
    if kind == "out":
        return 1 - (1 - u) ** 3
    if kind == "smooth":
        return u * u * (3 - 2 * u)
    return 1 - (1 - u) ** 3 * math.cos(u * 5.2)                      # "snap": goes a little too far and comes back


def at_time(tr, t):
    c = dict(REST, **tr.get("start", {}))
    x, y, yaw = tr["at"]
    for m in sorted(tr.get("moves", []), key=lambda m: m[0]):
        t0, vals, dur = m[0], m[1], m[2] if len(m) > 2 else .25
        if t >= t0:
            e = _ease(m[3] if len(m) > 3 else "snap", (t - t0) / max(1e-3, dur))
            for k, v in vals.items():
                if k == "yaw":
                    yaw += (v - yaw) * e
                else:
                    c[k] += (v - c[k]) * e
    foot = 0
    for t0, lands, x1, y1 in tr.get("steps", []):                    # one leg swings through while the other pushes back
        ts, n = [t0] + list(lands), len(lands)
        if t >= ts[-1]:
            x, y, k, u = x1, y1, n, 0.0
            fade = max(0.0, 1 - (t - ts[-1]) / .5)
        elif t > t0:
            k = max(i for i in range(n) if t >= ts[i])
            u = (t - ts[k]) / (ts[k + 1] - ts[k])
            s, fade = (k + _ease("smooth", u)) / n, 1.0
            x, y = x + (x1 - x) * s, y + (y1 - y) * s
        else:
            foot += n
            continue
        A = 25.0
        lead, back = ("R", "L") if (k + foot) % 2 == 0 else ("L", "R")   # lead: the leg that is swinging now
        v = -1 + 2 * _ease("smooth", u)
        first = 0.0 if k == 0 else 1.0
        sw = A * v if v > 0 else A * v * first
        st = -A * v if v > 0 else -A * v * first
        c["l%ss" % lead] += sw * fade
        c["l%ss" % back] += st * fade
        c["l%sk" % lead] += 62 * math.sin(math.pi * u) ** 1.2
        c["g%sf" % lead] += (18 * math.sin(math.pi * u) - sw * .5) * fade
        c["g%sf" % back] += -st * .5 * fade
        c["up"] += (-15 * (1 - math.cos(math.radians(A * v))) * .8 + 1.1 * math.sin(math.pi * u)) * fade * (first if v < 0 else 1)
        sg = 1 if lead == "R" else -1
        c["roll"] += -sg * 5 * math.sin(math.pi * u)
        c["aRs"] += (-1 if lead == "R" else 1) * 16 * v * fade * (first if v < 0 else 1)
        c["aLs"] += (1 if lead == "R" else -1) * 16 * v * fade * (first if v < 0 else 1)
        c["lean"] += 5 * math.sin(math.pi * u)
        c["nod"] += 5 * (1 - u) ** 3 if k else 0
        foot += n
    # never quite still: breathing
    c["up"] += .12 * math.sin(t * 3.1) * c["size_torso"]
    c["aRr"] += 1.5 * math.sin(t * 2.3)
    c["aLr"] += 1.5 * math.sin(t * 2.3 + .6)
    c["x"], c["y"], c["yaw"] = x, y, yaw
    return c
