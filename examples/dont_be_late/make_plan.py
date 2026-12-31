"""Writes plan.json for "Don't Be Late" (the flashy "extreme" style). See story.py for cams, giant, grab and sizes.

    .venv/bin/python examples/dont_be_late/make_plan.py bounce/clips/dont_be_late
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", "bounce", "moves")]
import giant_moves as G  # noqa: E402

BEATS = []
YARD, DAY, RED, LIT = "giant_school", "day", "giant_sky", "giant_day"
ME, BRO = "me", "bro"


def beat(text, look, **k):
    words = [re.sub(r"[^a-z0-9']", "", w.lower()) for w in text.split()]

    def fix(v):
        if isinstance(v, str) and v.startswith("@"):
            m = re.match(r"@([a-z']+)(?:#(\d+))?([+-][\d.]+)?$", v)
            hits = [i for i, w in enumerate(words) if w == m.group(1)] or [i for i, w in enumerate(words) if w.startswith(m.group(1))]
            return "w%d%s" % (hits[int(m.group(2) or 1) - 1], m.group(3) or "")
        if isinstance(v, dict):
            return {a: fix(b) for a, b in v.items()}
        if isinstance(v, (list, tuple)):
            return [fix(b) for b in v]
        return v
    BEATS.append(dict(text=text, set=YARD, look=look, life=[0, 0], **fix(k)))


def cam(at, *keys, on=None, **k):
    return dict(at=at, on=on, keys=[list(q) for q in keys], **k)


def do(who, verb, at=0, **k):
    return dict(who=who, do=verb, at=at, **k)


def prop(kind, pos, name=None, **k):
    return dict(prop=kind, pos=pos, name=name or kind, **k)


def fly(who, *path, style="super", **k):
    return do(who, "soar", path[0][0], path=[list(p) for p in path], style=style, **k)


def reach(at, pose, limb, target):
    return G.reach(at, pose, limb, target)


def pose(p, *arms):
    out = dict(p)
    for a in arms:
        out.update(a)
    return out


def bell(*keys):
    """keys: [time, degrees]. The bell and its rope."""
    return [prop("school_bell", [25, -14, 9.95], "bell", path=[[t, 25, -14, 90, 9.95, a] for t, a in keys]), prop("bell_rope", [25, -13.2, 7.4], "rope", path=[[t, 25, -13.2, 90, 7.4 + abs(a) * .02, -a * .25] for t, a in keys])]


def ring(t0, n, big=48, gap=.2):
    """A hard ring from word t0: n swings, dying slowly."""
    m = re.match(r"(@[a-z']+(?:#\d+)?)([+-][\d.]+)?$", t0) if isinstance(t0, str) else None
    base, off = (m.group(1), float(m.group(2) or 0)) if m else (None, t0)
    return [[("%s%+.2f" % (base, off + q * gap)) if base else off + q * gap, big * (1 if q % 2 else -1) * .93 ** q] for q in range(n)]


GATE = [0, 47, 180]                          # the giant stands on the road, facing the school
UPLOOK = dict(lean=-6, nod=-34, jaw=62, brow=-24)
LOOM = dict(lean=26, nod=30, jaw=16, brow=-24, aRr=26, aLr=26)
ROAR = dict(lean=-8, nod=-10, jaw=60, aRr=62, aLr=62, aRs=30, aLs=30, aRe=62, aLe=62, brow=-30)
SHUT = dict(jaw=0, nod=6, brow=4)
SCARED = dict(pose={"arms.swing": [150, 150], "arms.raise": [-38, -38], "head.nod": -10}, face="scream", keep=True)
DANGLE = {"arms.swing": [30, 30], "arms.raise": [74, 74], "lleg.swing": 24, "rleg.swing": -24, "head.nod": -14}
PACK = {BRO: ["backpack:#e0322f", "hat:#e0322f"]}


def kick(who, t0, t1, rate=.12):
    """Legs and arms thrash."""
    out, t, q = [], t0, 0
    while t < t1:
        s = 1 if q % 2 else -1
        out.append(do(who, "pose", round(t, 2), pose={"arms.swing": [60 + 50 * s, 60 - 50 * s], "arms.raise": [66, 66], "lleg.swing": 34 * s, "rleg.swing": -34 * s, "head.nod": -12 + 6 * s}, keep=True, face="scream"))
        t, q = t + rate, q + 1
    return out


# 0 ---------------------------------------------------------------------------- the hook: the giant already has him
HANG = [4.6, -2.2, -2.4]                    # where someone dangles, measured from the hand
m0 = [-5.0, 44.5, 37]
A0 = reach(GATE, UPLOOK, "aR", [m0[0], m0[1], 48.5])
A1 = reach(GATE, UPLOOK, "aR", [m0[0], m0[1], 44.5])
HB = m0
beat("This giant is about to eat my little brother.", RED, wear=PACK, place={BRO: [0, 44, 180]}, do=kick(BRO, 0, 2.3),
     giant=dict(at=GATE, start=pose(UPLOOK, A0, dict(aLr=48, aLe=50, aLs=20)), moves=[[0, dict(jaw=84, nod=-38), 1.0, "smooth"], ["@little", A1, .8, "smooth"], ["@brother+0.3", dict(jaw=30), .2, "in"]]),
     grab=[dict(what=BRO, keys=[[0, "handR", HANG]])],
     cams=[cam(0, [0, 13, 8, 24, -1, 43, 38, 14, 82], ["@about", 8, 18, 38, -1, 43, 42, -7, 70, "out"]),
           cam("@about", [0, 7, 30, 58, 0, 43.5, 40, -16, 66], ["@little-0.03", 4.5, 33, 55, -.3, 43.5, 39.5, 12, 62, "in"]),
           cam("@little-0.03", [0, .6, -9.5, 2.2, 0, 0, 1.5, 8, 62], ["@brother", .2, -7.0, 2.0, 0, 0, 1.9, -6, 64, "slam"], ["@brother+0.6", 0, -6.2, 1.9, 0, 0, 1.9, -9, 66, "lin"], on=BRO)])
# 1 ---------------------------------------------------------------------------- the rule
RUN = {"zoe": (-3, 14), "theo": (3, 9), "nora": (0, 22), "kai": (5, 19)}
beat("In this town, when the school bell rings,", DAY, place={k: [x, y, 180] for k, (x, y) in RUN.items()},
     do=[do(k, "run", 0, to=[14 + x * .3, y - 26]) for k, (x, y) in RUN.items()] + [do(k, "face", 0, face="scream" if q % 2 else "worried") for q, k in enumerate(RUN)],
     props=bell(*ring(0, 14)),
     cams=[cam(0, [0, -34, 66, 46, 2, 0, 6, 22, 72], ["@when-0.04", 6, 30, 5, 8, -8, 7, -10, 84, "in"]),
           cam("@when-0.04", [0, 9.6, -13, 1.0, 5, 4, 3.6, 9, 76], ["@school+0.05", 10.6, -14.6, 1.2, 7, 0, 3.6, -5, 82]),
           cam("@school+0.05", [0, 24, -2.5, 4.2, 25, -14, 7.2, -12, 66], ["@bell+0.1", 25, -7.2, 5.0, 25, -14, 7.4, 9, 74, "slam"], ["@rings+0.6", 25.6, -6.6, 4.8, 25, -14, 7.4, 13, 80, "lin"])])
# 2
grabbed = [0, 9, 3]
D1 = pose(dict(lean=62, nod=-8, jaw=40, brow=-30, up=-1), dict(lRs=18, lRk=26, lLs=-12))
D1 = pose(D1, reach([0, 38, 180], D1, "aR", [0, 14, 5]))
D2 = pose(UPLOOK, reach([0, 38, 180], UPLOOK, "aR", [-5, 35.5, 46]))
beat("the giant eats whoever is still outside.", RED, place={"ben": [0, 13, 180]},
     do=[do("ben", "run", 0, to=[0, 6]), do("ben", "face", 0, face="scream")] + [d for d in kick("ben", 1.05, 2.1)],
     giant=dict(at=[0, 58, 180], start=pose(ROAR), steps=[[-.35, [.32], 0, 38]], moves=[["@eats-0.1", D1, .3, "out"], ["@whoever+0.3", D2, .38, "out"]]),
     grab=[dict(what="ben", wait=1, keys=[["@whoever+0.22", "handR", [0, 0, -2.6]], ["@still-0.05", "handR", HANG], ["@outside+0.32", "mouth", [0, 0, 0]]], hide="@outside+0.3")],
     cams=[cam(0, [0, 3.5, 3.5, 1.0, 0, 30, 20, -12, 92], ["@eats", 3.0, .5, 1.4, 0, 34, 25, 6, 96, "out"]),
           cam("@eats", [0, 7, -9, 2.0, 0, 13, 9, -16, 88], ["@whoever+0.2", 5, -5, 1.6, 0, 11, 6, 6, 84, "in"]),
           cam("@whoever+0.2", [0, 3, -9.5, 2.0, 0, 0, 1.0, 14, 66], ["@still+0.1", 1.5, -8.0, 1.0, 0, 0, .6, -12, 74, "out"], on="ben"),
           cam("@still+0.1", [0, 13, 9, 36, 0, 37, 38, 9, 60], ["@outside+0.3", 6, 15, 36, 0, 37, 37, -7, 60, "in"], ["@outside+0.7", 5, 11, 35, 0, 37, 36, -9, 62, "out"])])
BEATS[-1]["giant"]["moves"] += [["w6+0.24", dict(jaw=0, nod=4), .1, "in"]]
# 3 ---------------------------------------------------------------------------- Monday
M0 = [0, 66, 180]
CH = dict(lean=88, nod=26, jaw=84, brow=-28, up=-7.4, lRs=70, lRk=96, lLs=66, lLk=92, aRs=-30, aLs=-30, aRr=50, aLr=50)
beat("On Monday, he ate the postman.", LIT, place={"postman": [-20, 47, -90]},
     do=[do("postman", "walk", 0, to=[1.5, 47]), do("postman", "face", 0, face="happy"), do("postman", "hold", 0, item="letter"), do("postman", "face", "@ate-0.12", face="shock"), do("postman", "hide", "@postman+0.02")],
     giant=dict(at=M0, start=pose(CH, dict(lean=20, nod=30, jaw=70, up=12)), moves=[["@ate-0.16", CH, .36, "in"], ["@postman", dict(jaw=0), .07, "in"], ["@postman+0.45", dict(lean=0, nod=-10, up=0, lRs=0, lRk=0, lLs=0, lLk=0, brow=8, aRs=10, aLs=10), .45, "smooth"]]),
     props=[prop("letter", [1 + q * 1.3 - 3, 46, -3], "post%d" % q, path=[["@postman", 0, 46, 0, -3, 0], ["@postman+0.03", 1, 45, 20 * q, 1.5, 0], ["@postman+0.35", -5 + q * 2.6, 41 - q % 2 * 2, 160 * q, 7 + q % 3 * 1.4, 300],
                                                                      ["@postman+0.8", -6.5 + q * 3.2, 39 - q % 2 * 3, 260 * q, 5 + q % 3, 560], ["@postman+1.6", -7 + q * 3.4, 38, 330 * q, .3, 800]]) for q in range(6)],
     cams=[cam(0, [0, 5.5, -9.5, .6, 1, 0, 2.0, -7, 58], ["@ate-0.14", 4.0, -8.5, .5, .5, 0, 3.0, 6, 66], on="postman"),
           cam("@ate-0.14", [0, 21, 33, 1.6, 1, 48, 14, 12, 84], ["@postman+0.02", 17, 33.5, 1.4, 1, 47, 6, -6, 78, "in"], ["@postman+0.5", 18, 33, 2.0, 1, 47, 7, -9, 80, "slam"], ["@postman+1.1", 17, 31.6, 2.4, 0, 54, 24, -4, 88, "smooth"])])
# 4 ---------------------------------------------------------------------------- Tuesday
V0 = [0, 56, 180]
VP = dict(lean=52, nod=0, jaw=30, brow=-26, up=-3, lRs=30, lRk=44, lLs=30, lLk=44)
VLOW = pose(VP, reach(V0, VP, "aR", [-6.5, 41, 7]), reach(V0, VP, "aL", [6.5, 41, 7]))
VU = dict(lean=-8, nod=-42, jaw=96, brow=-26, up=0, lRs=0, lRk=0, lLs=0, lLk=0)
VHI = pose(VU, reach(V0, VU, "aR", [-5.5, 49, 50]), reach(V0, VU, "aL", [5.5, 49, 50]))
VIN = pose(VU, reach(V0, VU, "aR", [-6.5, 50, 42]), reach(V0, VU, "aL", [6.5, 50, 42]))
beat("On Tuesday, he ate the ice cream van.", LIT, place={},
     giant=dict(at=V0, start=pose(VP, dict(lean=10, nod=20, up=0, lRs=0, lRk=0, lLs=0, lLk=0)), moves=[["@tuesday+0.15", VLOW, .3, "out"], ["@he+0.02", VHI, .3, "out"], ["@the", VIN, .3, "in"], ["@van", dict(jaw=8, nod=-12), .1, "in"]]),
     props=[prop("ice_cream_van", [-52, 42, 0], "van")],
     grab=[dict(what="van", yaw=-90, keys=[[0, [-34, 42, 0]], ["@tuesday+0.4", [0, 42, 0]], ["@he+0.02", [0, 42, 0]], ["@he+0.3", [0, 49, 45], None, 0, .95], ["@the", [0, 49, 45], None, 0, .9], ["@van", "mouth", [0, 1, -5], 0, .62]], hide="@van+0.06")],
     cams=[cam(0, [0, 9, -9.4, 1.0, 1, 0, 5, 10, 84], ["@tuesday+0.4", 7, -10.4, 1.0, 0, 3, 8, -8, 94, "out"], on="van"),
           cam("@he-0.02", [0, 12, 32, 3, 0, 49, 14, -10, 96], ["@ate+0.05", 8, 27, 4, 0, 48, 37, 10, 92, "out"]),
           cam("@the-0.02", [0, -16, 34, 57, 0, 51, 42, 12, 74], ["@cream+0.1", -9, 40, 58, 0, 50, 41, -8, 78]),
           cam("@cream+0.1", [0, 8, 22, 36, 0, 49, 40, 7, 66], ["@van+0.08", 3, 28, 36, 0, 49, 39, -5, 66, "slam"], ["@van+0.4", 2, 27, 36, 0, 49, 38, -5, 64])])
# 5 the quiet joke: the van plays on inside him
BOP = [[.12 + q * .3, dict(tilt=5 * (1 if q % 2 else -1), size_head=1.035), .07, "out"] for q in range(8)] + [[.2 + q * .3, dict(size_head=1), .12, "smooth"] for q in range(8)]
beat("It was still playing music.", LIT, place={},
     giant=dict(at=[0, 50, 180], start=dict(lean=0, nod=2, jaw=0, brow=10, ez=-.5, aRs=4, aLs=4), moves=sorted(BOP + [["@playing", dict(ez=-1.0, ex=0), .15, "out"], ["@music+0.25", dict(ez=0, ex=.9), .12, "out"], ["@music+0.62", dict(ex=-.9), .12, "out"], ["@music+0.95", dict(ex=0, brow=14), .12, "out"]], key=lambda m: str(m[0]))),
     cams=[cam(0, [0, 0, 9, 36, 0, 40, 34, 0, 44], [3, 0, 11, 36, 0, 40, 34, 0, 42, "lin"], still=True)])
# 6 ---------------------------------------------------------------------------- nobody is late
KIDS = {"zoe": (10.5, 2), "theo": (17.5, 4), "nora": (13.6, 8), "kai": (9.4, 11), "ben": (17.6, 13), "mia": (13.4, 17)}
beat("So nobody is ever late.", DAY, place={k: [x, y, 180] for k, (x, y) in KIDS.items()},
     do=[do(k, "run", 0, to=[x, y - 40]) for k, (x, y) in KIDS.items()] + [do(k, "face", 0, face=f) for k, f in zip(KIDS, ("scream", "terror", "worried", "scream", "shock", "terror"))],
     cams=[cam(0, [0, 14, -18.6, .9, 13.5, 6, 3.4, -10, 92], ["@ever", 13.5, -18.8, .8, 13.5, 2, 3.2, 8, 98, "lin"]),
           cam("@ever", [0, 13.5, -4, 25, 13.5, -9, 0, 25, 72], ["@late+0.45", 14.5, -6, 19, 14, -14, 0, -5, 76, "in"])])
# 7 ---------------------------------------------------------------------------- except me: three near misses
SL = pose(dict(lean=70, nod=10, jaw=70, brow=-30, up=-4, lRs=46, lRk=62, lLs=40, lLk=60), {})
Y7 = [14, 21, 180]
HIT = pose(SL, reach(Y7, SL, "aR", [13, -6, 1.8]))
UPA = pose(SL, reach(Y7, SL, "aR", [9, 0, 26]))
CHO = dict(lean=92, nod=22, jaw=80, up=-8, lRs=72, lRk=98, lLs=68, lLk=94, aRs=-20, aRr=50, aRe=20)
beat("Except me. I'm late every single day.", LIT, place={ME: [14, 27.5, 180]}, wear={ME: ["backpack:#ffc531"]},
     do=[do(ME, "run", 0, to=[14, 12]), do(ME, "face", 0, face="worried"), do(ME, "face", "@late", face="scream"),
         fly(ME, ["@late-0.02", 14, 0, 2.0], ["@late+0.25", 14, -8, 4.2], ["@every+0.23", 14, -17.6, 1.4], ["@every+0.24", 14, 6, .3], ["@single+0.3", 14, -13, .3], ["@day-0.02", 14, -15, .3], ["@day", 14, 4, 3.0], ["@day+0.3", 14, -12, 4.4], ["@day+0.6", 14, -20, 2.4])],
     giant=dict(at=Y7, start=pose(UPA, dict(lean=40, up=-80)), moves=[["@late-0.04", UPA, .02, "lin"], ["@late+0.1", HIT, .2, "in"], ["@every+0.23", pose(CHO, dict(lean=60, up=0)), .01, "lin"], ["@every+0.24", CHO, .2, "in"], ["@single+0.16", dict(jaw=0), .07, "in"], ["@day-0.02", UPA, .01, "lin"], ["@day+0.05", HIT, .2, "in"]]),
     cams=[cam(0, [0, 3.2, -8.5, 1.0, 0, 0, 1.6, 12, 70], ["@me+0.3", 1.0, -6.4, 1.0, 0, 0, 1.2, -8, 78, "out"], on=ME),
           cam("@late-0.02", [0, 12.4, -19.0, 1.0, 14, 2, 6.5, -12, 98], ["@every+0.23", 13.2, -19.2, 1.4, 14, 0, 4.4, 8, 92, "out"]),
           cam("@every+0.23", [0, -3, -9, 1.4, 14, -3, 5, 9, 78], ["@day-0.02", 1, -14, 1.4, 14, -9, 4, -9, 82, "in"]),
           cam("@day-0.02", [0, 14, -22, 13, 14, 2, 4, 180 - 170, 86], ["@day+0.55", 14.8, -19.2, 8.6, 14, -4, 3, -12, 94, "out"])])
# 8 ---------------------------------------------------------------------------- today I made it
CLASS = {"zoe": [-26.5, -33.8, 180], "teacher": [-14.0, -37.0, 0], "theo": [-26.5, -28.4, 180], "nora": [-9.5, -28.2, 180]}
beat("But today, I made it. One second to spare.", DAY, place={ME: [-9.2, -32, 90], **CLASS}, wear={ME: ["backpack:#ffc531"]},
     do=[do(ME, "run", 0, to=[-18.5, -32]), do(ME, "turn", "@i-0.02", yaw=0), do(ME, "pose", "@made", pose="both_arms_up", face="joy", keep=True), do(ME, "face", 0, face="scream"), do("teacher", "pose", "@made", pose="arms_crossed", face="angry", keep=True),
         do("teacher", "look", 0, turn=20), do(ME, "pose", "@one", pose="hips", face="smug", keep=True)] + [do(k, "face", 0, face="shock") for k in ("zoe", "theo", "nora")],
     cams=[cam(0, [0, -22.5, -29.5, 1.6, -9, -32, 3.8, -10, 84], ["@i", -20, -26, 1.8, -17, -32, 3.6, 7, 80, "out"], ["@one-0.05", -18.4, -25.2, 2.2, -18.4, -32, 4.2, -6, 74, "slam"]),
           cam("@one-0.05", [0, 14, -4, 17, 14, -20, 20.2, -8, 50], ["@second+0.2", 14, -10.5, 19.4, 14, -20, 20.4, 5, 52, "slam"], ["@to", 14, -10, 19.4, 14, -20, 20.4, 7, 52]),
           cam("@to", [0, -18.0, -25.6, 4.6, -18.5, -32, 4.5, 6, 46], ["@spare+0.6", -18.3, -27.0, 4.8, -18.5, -32, 4.8, -4, 44, "slam"])])
# 9 ---------------------------------------------------------------------------- the window
beat("Then I looked out of the window. My little brother was still at the gate.", DAY, wear=PACK, place={ME: [-18, -22.6, 0], BRO: [0, 26.5, 180]},
     do=[do(ME, "face", 0, face="smug"), do(ME, "look", 0, turn=26), do(ME, "look", "@looked+0.1", turn=0, nod=0), do(ME, "face", "@window-0.05", face="terror"), do(ME, "pose", "@window-0.05", pose={"arms.swing": [150, 150], "arms.raise": [10, 10], "head.nod": -4}, keep=True),
         do(BRO, "wave", "@was"), do(BRO, "face", 0, face="joy"), do(BRO, "hop", "@still"), do(BRO, "wave", "@the#2-0.3"), do(BRO, "hop", "@gate-0.1")],
     cams=[cam(0, [0, -16, -10, 5.4, -18, -22, 5.6, 5, 62], ["@window-0.05", -17, -13.4, 5.2, -18, -22.6, 5.0, -3, 56]),
           cam("@window-0.05", [0, -18, -17.4, 5.2, -18, -22.6, 5.0, 8, 58], ["@my-0.05", -18, -18.6, 5.2, -18, -22.6, 5.1, -4, 56, "slam"]),
           cam("@my-0.05", [0, -18, -19.5, 7, -8, 20, 4, 10, 84], ["@little", -17.5, -18.5, 7, -4, 24, 4, 4, 70, "out"], ["@was+0.1", -1.2, 17.5, 2.2, 0, 26.5, 2.4, -7, 62, "smooth"], ["@gate+0.5", -.6, 19.5, 2.0, 0, 26.5, 2.3, 6, 56, "lin"])])
# 10 --------------------------------------------------------------------------- it rings, and the sky turns red
beat("The bell rang.", RED, wear=PACK, place={BRO: [0, 24, 180]},
     do=[do(BRO, "face", 0, face="joy"), do(BRO, "face", "@rang+0.45", face="shock"), do(BRO, "turn", "@rang+0.85", yaw=25), do(BRO, "face", "@rang+0.95", face="terror"), do(BRO, "look", "@rang+0.95", nod=-24)],
     props=bell([0, 0], ["@bell", -20], *ring("@bell+0.15", 14, 54, .17)),
     giant=dict(at=[0, 104, 180], start=pose(LOOM, dict(up=-46, lean=4, nod=10, jaw=8)), moves=[["@rang+0.75", dict(up=0), .75, "smooth"], ["@rang+1.1", dict(brow=-30, jaw=40), .3, "out"]]),
     cams=[cam(0, [0, 25, -5, 2.0, 25, -14, 7.2, 10, 70], ["@rang", 25, -8.0, 4.4, 25, -14, 7.4, -10, 84, "slam"], ["@rang+0.42", 25, -7.6, 4.4, 25, -14, 7.4, -14, 90, "lin"]),
           cam("@rang+0.42", [0, 1.4, 14.5, 1.0, 0, 26, 7, 6, 74], ["@rang+1.5", .8, 13.4, .8, 0, 30, 12, -5, 84, "lin"])])
# 11 --------------------------------------------------------------------------- boom boom boom
beat("Boom. Boom. Boom.", RED, wear=PACK, place={BRO: [0, 24, 0]},
     do=[do(BRO, "face", 0, face="terror"), do(BRO, "look", 0, nod=-26), do(BRO, "hop", "@boom+0.02"), do(BRO, "hop", "@boom#2+0.02"), do(BRO, "hop", "@boom#3+0.02"), do(BRO, "pose", "@boom#3+0.1", **SCARED)],
     giant=dict(at=[0, 100, 180], start=pose(LOOM, dict(lean=10, nod=14)), steps=[[-.55, ["@boom+0.02", "@boom#2+0.02", "@boom#3+0.02"], 0, 46]], moves=[["@boom#3-0.1", pose(LOOM, dict(lean=34, nod=26, jaw=34)), .5, "snap"]]),
     cams=[cam(0, [0, 14, 70, 1.0, -4, 86, 9, -14, 92], ["@boom#2-0.42", 13, 68, 1.2, -4, 82, 12, 9, 92, "out"]),
           cam("@boom#2-0.42", [0, 2.0, 15.5, 1.4, 0, 40, 14, 9, 78], ["@boom#3-0.36", 1.4, 14.5, 1.0, 0, 40, 17, -7, 86, "lin"]),
           cam("@boom#3-0.36", [0, 5, 13, .8, 0, 37, 22, -14, 94], ["@boom#3+0.25", 3, 18, .7, 0, 36, 25, 10, 98, "slam"], ["@boom#3+1.1", 2, 19, .7, 0, 34, 25, 13, 94, "lin"])])
# 12 --------------------------------------------------------------------------- the door
beat("The teacher locked the door.", RED, place={"teacher": [-9.4, -32, -90], ME: [-19, -28.5, -110]},
     do=[do("teacher", "face", 0, face="worried"), do("teacher", "pose", 0, pose={"arms.swing": [168, 168], "arms.raise": [4, 4]}, keep=True), do("teacher", "pose", "@locked-0.06", pose={"arms.swing": [62, 62], "torso.pitch": 14}, keep=True),
         do("teacher", "turn", "@door+0.12", yaw=20), do("teacher", "pose", "@door+0.16", pose="shrug", face="sus", keep=True), do(ME, "face", 0, face="shock"), do(ME, "pose", "@door+0.05", pose="hands_on_head", face="terror", keep=True)],
     props=[prop("door_bar", [-7.35, -32, 9], "bar", path=[[0, -7.35, -32, 0, 10.4], ["@locked-0.1", -7.35, -32, 0, 10.0], ["@locked+0.06", -7.35, -32, 0, 4.6], ["@locked+0.12", -7.35, -32, 0, 4.9], ["@locked+0.18", -7.35, -32, 0, 4.7]])]
     + [prop("padlock", [-7.5, y, 2.2 + 1.9 * (q % 2)], "lock%d" % q, show="@door%+.2f" % (-.12 + .13 * q)) for q, y in enumerate((-34, -33, -31, -30))],
     cams=[cam(0, [0, -15, -35.5, 2.0, -7.4, -32, 6, -9, 78], ["@locked+0.08", -13.0, -34.5, 2.4, -7.4, -32, 4.4, 6, 70, "slam"], ["@door-0.16", -12.8, -34.4, 2.4, -7.4, -32, 4.2, 7, 70, "lin"]),
           cam("@door-0.16", [0, -11.6, -36.6, 3.4, -7.2, -31.8, 3.4, 10, 62], ["@door+0.3", -14.2, -27.6, 3.4, -9.0, -32, 4.0, -6, 66, "out"], ["@door+0.9", -15, -27, 3.4, -9.6, -32, 4.2, -4, 68, "lin"])])
# 13 --------------------------------------------------------------------------- out of the window
beat("So I jumped out of the window.", RED, place={ME: [-18, -36.5, 0]},
     do=[do(ME, "run", 0, to=[-18, -26.5], stop=False), do(ME, "face", 0, face="angry"), fly(ME, ["@jumped-0.04", -18, -26.5, 1.0], ["@out-0.02", -18, -20.6, 3.6], ["@the-0.1", -17, -12, 5.4], ["@window+0.05", -15.5, -2, 2.6], ["@window+0.22", -15, 2, 0]), do(ME, "face", "@jumped", face="scream"),
         do(ME, "pose", "@window+0.26", pose={"torso.pitch": 30, "arms.swing": [-30, 60], "arms.raise": [30, 30], "head.nod": -26, "lleg.swing": 40, "rleg.swing": -30}, face="angry", keep=True)],
     cams=[cam(0, [0, -18.8, -39.0, 4.4, -18, -20, 5.6, 8, 84], ["@out-0.05", -18.4, -31.5, 3.2, -18, -18, 6.4, -10, 92, "in"]),
           cam("@out-0.05", [0, -14.5, -7.5, 1.0, -18, -20, 6.4, 13, 86], ["@the", -14.0, -5.5, .8, -17, -13, 6.0, -8, 92, "out"], ["@window+0.2", -12.0, 7.5, .9, -15.4, 0, 3.4, 9, 74, "smooth"], ["@window+0.7", -13.0, 7.2, .9, -15, 2, 3.0, 5, 66, "slam"])])
# 14 --------------------------------------------------------------------------- the bag
THROW0 = {"rarm.swing": 175, "rarm.raise": -10, "larm.swing": 50, "torso.pitch": -14, "head.nod": -8}
THROW1 = {"rarm.swing": 40, "rarm.raise": 0, "larm.swing": -30, "torso.pitch": 30, "head.nod": -26}
G14 = [0, 48, 180]
beat("I threw my bag at the giant. He ate it.", RED, wear=PACK, place={ME: [-6, 9, -8], BRO: [3.5, 25.5, 180]},
     do=[do(ME, "face", 0, face="angry"), do(ME, "pose", 0, pose=THROW0, keep=True), do(ME, "pose", "@my-0.02", pose=THROW1, face="scream", keep=True), do(BRO, "face", 0, face="terror"), do(BRO, "pose", 0, **SCARED), do(ME, "face", "@ate", face="shock"), do(ME, "pose", "@he+0.2", pose="neutral")],
     giant=dict(at=G14, start=pose(LOOM), moves=[["@at-0.15", dict(lean=2, nod=-4, jaw=70, brow=-10, ez=.4), .35, "out"], ["@ate-0.02", dict(jaw=0, nod=10), .08, "in"], ["@it", dict(nod=-6, brow=10), .18, "out"], ["@it+0.2", dict(nod=6), .15, "out"]]),
     props=[prop("school_bag", [-6, 9, 6], "bag")],
     grab=[dict(what="bag", spin=720, keys=[[0, [-7.4, 8.6, 6.4]], ["@my", [-7.2, 9.4, 6.6]], ["@ate", "mouth", [0, 0, 0], 7]], hide="@ate+0.02")],
     cams=[cam(0, [0, -11.5, 2.5, 1.2, -4, 24, 13, -9, 82], ["@bag", -9.5, 4.5, 1.6, -3, 28, 16, 8, 86, "out"]),
           cam("@bag", [0, 1.2, -5.5, -1.0, 0, 6, 1.4, 14, 84], ["@he-0.03", .6, -4.0, -.4, 0, 6, .6, -12, 88, "lin"], on="bag"),
           cam("@he-0.03", [0, 9, 20, 27, 0, 42, 33, 10, 66], ["@ate+0.05", 5, 24, 29, 0, 41, 33, -6, 64, "slam"], ["@it+0.5", 4, 23, 29, 0, 41, 33, -8, 62, "lin"])])
# 15 --------------------------------------------------------------------------- the bike
BK0 = {"arms.swing": [172, 172], "arms.raise": [-6, -6], "torso.pitch": -14}
BK1 = {"arms.swing": [58, 58], "torso.pitch": 32, "head.nod": -26}
beat("I threw a bike. He ate that too.", RED, place={ME: [6, 13, 6]},
     do=[do(ME, "face", 0, face="scream"), do(ME, "pose", 0, pose=BK0, keep=True), do(ME, "pose", "@a-0.06", pose=BK1, face="scream", keep=True), do(ME, "face", "@that", face="sus"), do(ME, "pose", "@that", pose="neutral")],
     giant=dict(at=G14, start=pose(LOOM, dict(lean=14, nod=12)), moves=[["@bike-0.1", dict(lean=6, nod=6, jaw=88, ez=0, brow=-20), .3, "out"], ["@ate-0.02", dict(jaw=0, nod=12), .08, "in"], ["@that", dict(nod=-4, jaw=14, brow=12), .12, "out"], ["@too-0.02", dict(jaw=0), .1, "in"], ["@too+0.18", dict(jaw=26, nod=-10), .1, "out"], ["@too+0.45", dict(jaw=2, nod=8, brow=-20), .15, "out"]]),
     props=[prop("bike", [6, 13, 7], "bike", scale=1.35)],
     grab=[dict(what="bike", spin=420, turn=200, keys=[[0, [6, 12.6, 6.8], None, 0, 1.35], ["@a-0.05", [6, 13.4, 7.0], None, 0, 1.35], ["@ate", "mouth", [0, 0, -1], 5, 1.35]], hide="@ate+0.02")],
     cams=[cam(0, [0, 11.5, 21, 1.0, 6, 13, 6.4, -12, 78], ["@a", 10.0, 20, .8, 6, 13, 6.6, 8, 84, "out"]),
           cam("@a", [0, 17, 6, 2, 3, 26, 15, 12, 80], ["@bike+0.12", 14, 9, 2, 0, 38, 27, -4, 84, "out"]),
           cam("@bike+0.12", [0, -.5, 3.6, 1.6, 2, -20, -11, -8, 92], ["@ate", -.4, 3.4, 1.4, 1.4, -20, -10, 8, 96, "lin"], on="giant:mouth"),
           cam("@ate", [0, -8, 20, 30, 0, 42, 33, -9, 66], ["@that", -4, 23, 31, 0, 41, 33, 6, 62, "slam"], ["@too+0.5", -3, 22, 31, 0, 41, 33, 8, 60, "lin"])])
# 16 --------------------------------------------------------------------------- he picks him up
G16 = [0, 48, 180]
PK = dict(lean=64, nod=-14, jaw=8, brow=-26, up=-2, lRs=26, lRk=38, lLs=22, lLk=36)
PK = pose(PK, reach(G16, PK, "aR", [0, 27.0, 5.2]))
PH = dict(lean=4, nod=4, jaw=6, brow=-24, up=0, lRs=0, lRk=0, lLs=0, lLk=0)
PH = pose(PH, reach(G16, PH, "aR", [-5, 29, 34.2]))
PO = dict(PH, jaw=98, nod=-6, lean=0)
beat("He picked up my brother by his backpack. And he opened his mouth.", RED, wear=PACK, place={BRO: [0, 25.2, 180]},
     do=[do(BRO, "face", 0, face="terror"), do(BRO, "pose", 0, pose="hands_on_head", keep=True)] + kick(BRO, .55, 3.9),
     giant=dict(at=G16, start=pose(LOOM, PK, dict(lean=52)), moves=[[0, PK, .22, "in"], ["@picked+0.12", PH, .55, "out"], ["@opened-0.05", PO, .75, "smooth"]]),
     grab=[dict(what=BRO, wait=1, keys=[["@picked+0.14", "handR", [0, 0, -2.2]], ["@picked+0.45", "handR", HANG]])],
     cams=[cam(0, [0, 5, 15, 1.0, 0, 26, 4, -10, 76], ["@picked+0.12", 3.5, 16.5, .9, 0, 26, 5, 8, 74, "slam"], ["@my", 4, 17, .8, 0, 30, 24, -8, 92, "out"]),
           cam("@my", [0, 2.2, -9.2, 2.4, 0, 0, 1.6, 10, 60], ["@by", 1.2, -7.8, 1.6, 0, 0, 1.6, -7, 60, "slam"], ["@backpack-0.1", -1.0, -7.4, 1.4, 0, 0, 1.6, -9, 60, "lin"], on=BRO),
           cam("@backpack-0.1", [0, 6.5, 5.5, 4.4, -.4, .6, .9, 12, 70], ["@and", 5.6, 4.9, 3.6, -.4, .6, 1.0, -4, 66, "slam"], on=BRO),
           cam("@and", [0, 11, 17, 34, 0, 38, 33, 8, 70], ["@opened+0.12", 9, 20, 34, 0, 38, 33, -7, 72, "out"]),
           cam("@opened+0.12", [0, 9, 13, 43, -1, 36, 34, 9, 72], ["@mouth+0.3", 6, 14, 42, -1, 36, 34, -7, 66, "lin"], ["@mouth+1.1", 3, 17, 40, -1, 36, 33.5, -12, 72, "in"])])
# 17 --------------------------------------------------------------------------- the rule
beat("That's when I remembered the rule. He eats whoever is outside.", RED, place={ME: [-4, 8, 0]},
     do=[do(ME, "face", 0, face="terror"), do(ME, "look", 0, nod=-16), do(ME, "face", "@remembered", face="shock"), do(ME, "look", "@remembered", nod=0), do(ME, "face", "@whoever", face="sus")],
     giant=dict(at=G16, start=PO, moves=[]),
     cams=[cam(0, [0, -3.2, 17, 4.2, -4, 8, 4.6, 7, 48], ["@remembered", -3.8, 13.0, 4.7, -4, 8, 4.8, -3, 44, "out"], ["@the-0.04", -3.9, 12.2, 4.8, -4, 8, 4.85, -5, 42, "lin"]),
           cam("@the-0.04", [0, -18, -21.5, 5.4, -18, -40, 6.6, -7, 74], ["@rule+0.1", -18, -24.6, 6.0, -18, -40, 6.5, 4, 72, "slam"], ["@he-0.05", -18, -25.2, 6.0, -18, -40, 6.5, 5, 70, "lin"]),
           cam("@he-0.05", [0, 8, 16, 30, 0, 44, 36, 6, 70], ["@whoever", 9, 14, 20, 0, 45, 22, -4, 72, "smooth"], ["@outside+0.1", 10, 20, 2, 0, 44, 3, 6, 74, "smooth"], ["@outside+0.6", 9, 23, 1.6, 0, 43, 2.6, 7, 70, "lin"])])
# 18 the quiet one
beat("And he was outside.", RED, wear=PACK, place={BRO: [0, 25, 180]},
     do=[do(BRO, "pose", 0, pose=DANGLE, face="sus", keep=True), do(BRO, "face", "@outside+0.4", face="shock")],
     giant=dict(at=G16, start=PO, moves=[["@was", dict(brow=0), .3, "smooth"], ["@outside+0.15", dict(ex=.9, brow=10), .12, "out"], ["@outside+0.55", dict(ex=-.9), .12, "out"], ["@outside+0.95", dict(ex=0, ez=-.6), .1, "out"]]),
     grab=[dict(what=BRO, keys=[[0, "handR", HANG]])],
     cams=[cam(0, [0, 0, -14, 9, 0, 40, 19, 0, 62], [2.4, 0, -12, 9, 0, 40, 19, 0, 62, "lin"], still=True)])
# 19 --------------------------------------------------------------------------- ring it again
beat("So I ran to the bell, and I rang it again.", RED, place={ME: [2, 4, -128]},
     do=[do(ME, "run", 0, to=[22.6, -11.8]), do(ME, "face", 0, face="angry"),
         fly(ME, ["@i#2-0.1", 22.6, -11.8, 0], ["@i#2+0.1", 25, -11.6, 3.2], ["@rang", 25, -11.7, 1.4], ["@rang+0.18", 25, -11.7, 3.4], ["@it+0.05", 25, -11.7, .8], ["@again+0.02", 25, -11.7, 3.2], ["@again+0.2", 25, -11.7, .8], ["@again+0.5", 25, -11.7, 3.0], ["@again+0.75", 25, -11.7, .8], ["@again+1.4", 25, -11.7, .8], style="push", yaw=8),
         do(ME, "face", "@rang", face="scream")],
     props=bell([0, 0], ["@i#2+0.1", 0], *ring("@rang-0.04", 14, 58, .17)),
     cams=[cam(0, [0, 5.2, -5.6, -1.6, -2, 3, 3.4, 11, 82], ["@bell", 4.0, -4.6, -1.8, -2, 3, 3.0, -9, 88, "out"], on=ME),
           cam("@bell", [0, 31, -1.5, 1.2, 19, -8.5, 4, -10, 84], ["@i#2", 30.5, -3.5, 1.0, 22.5, -12, 5.0, 8, 84, "out"]),
           cam("@i#2", [0, 27.5, -4.0, 1.0, 25, -13, 6.0, 12, 76], ["@rang+0.05", 26, -5.0, 1.2, 25, -13.4, 6.8, -8, 84, "slam"], ["@again-0.04", 25.5, -5.2, 1.4, 25, -13.6, 7.0, -12, 86, "lin"]),
           cam("@again-0.04", [0, 25, -6.0, 9.6, 25, -14, 7.4, 14, 78], ["@again+0.16", 25, -8.6, 6.4, 25, -14, 7.4, -10, 88, "slam"], ["@again+0.55", 25, -8.4, 6.2, 25, -14, 7.4, -15, 94, "lin"]),
           cam("@again+0.55", [0, 17, -16, 13.5, 6, 30, 20, -10, 70], ["@again+1.5", 15, -10, 14, 3, 36, 25, 6, 56, "in"])],
     giant=dict(at=G16, start=dict(PO, jaw=70), moves=[["@again+0.9", dict(jaw=20, brow=10, nod=0, turn=-14), .25, "out"]]))
# 20 --------------------------------------------------------------------------- he looks at his foot
PD = dict(lean=2, nod=2, jaw=22, brow=14, ez=.2)
PD = pose(PD, reach(G16, PD, "aR", [-7, 28.5, 33]))
LK = dict(lean=34, nod=40, jaw=10, brow=6, ez=-.8, aRr=30, aLr=30, aRs=-10, aLs=-10, aRe=30, aLe=30)
beat("The giant stopped. He looked down at his own foot.", RED, wear=PACK, place={BRO: [0, 25, 180], ME: [1.5, 17, 0]},
     do=[do(BRO, "pose", 0, pose=DANGLE, face="shock", keep=True), do(BRO, "face", "@stopped+0.2", face="scream"), do(ME, "face", 0, face="shock"), do(ME, "pose", "@stopped", pose="hold_forward", keep=True)],
     giant=dict(at=G16, start=PD, moves=[["@stopped", dict(pup=.55, brow=24, jaw=34), .08, "out"], ["@stopped+0.2", dict(aRe=20), .1, "out"], ["@he-0.03", pose(LK, dict(lean=20, nod=20)), .01, "lin"], ["@looked", LK, .45, "smooth"], ["@at+0.1", dict(gRf=26), .1, "out"], ["@his+0.1", dict(gRf=4), .1, "out"], ["@own+0.1", dict(gRf=26), .1, "out"], ["@foot", dict(gRf=0), .1, "out"], ["@foot+0.12", dict(jaw=46, brow=-26, pup=1.25, ez=-.4), .25, "snap"]]),
     grab=[dict(what=BRO, keys=[[0, "handR", HANG], ["@stopped+0.24", "handR", HANG], ["@stopped+0.62", [1.5, 19.2, 5.2]], [9, [1.5, 19.2, 5.2]]])],
     cams=[cam(0, [0, 5, 14, 31, 0, 40, 33.5, -6, 62], ["@stopped+0.08", 1.5, 21, 33, 0, 40, 34, 4, 60, "slam"], ["@stopped+0.24", 1.4, 20.8, 33, 0, 40, 34, 4, 60]),
           cam("@stopped+0.24", [0, 7, 9.5, 1.4, 1, 21, 13, 9, 84], ["@he-0.03", 6.0, 10.5, 1.4, 1.4, 19, 5, -5, 72, "out"]),
           cam("@he-0.03", [0, 10, 18, 8, 0, 40, 27, 8, 82], ["@down", 8, 20, 5, 0, 40, 24, -5, 86, "smooth"]),
           cam("@down", [0, -3.0, 30.0, 25.0, -4.6, 41, 0, 8, 70], ["@own", -4.2, 32, 15, -4.6, 41.5, 0, -6, 62, "in"], ["@foot-0.02", -4.2, 32.4, 14, -4.6, 41.5, 0, -8, 60, "lin"]),
           cam("@foot-0.02", [0, 2, 20, 4, 0, 34, 27, -10, 74], ["@foot+0.35", 0, 22, 6, 0, 33, 28, 7, 68, "slam"], ["@foot+0.9", 0, 23, 7, 0, 33, 28, 9, 64, "lin"])])
# 21 --------------------------------------------------------------------------- the bite
G21 = [0, 48, 180]
SIT = dict(up=-11.2, lean=16, nod=22, jaw=30, brow=-26, lLs=78, lLr=20, lLk=14, lRs=96, lRr=0, lRk=70, aLs=30, aLr=30, aLe=60, aRs=40, aRr=18, aRe=70)
BIG = 1.4                                    # his leg stretches, so his foot really reaches his mouth
BITE = dict(SIT, up=-10, lean=20, nod=24, jaw=92, brow=-30, size_legR=BIG, sign=0, gRf=-42)
AT21 = {"x": G21[0], "y": G21[1], "yaw": G21[2]}
mo = [round(float(v), 2) for v in G.points({**G.REST, **BITE, **AT21})["mouth"]]
_keep = dict(G.JOINTS), dict(G.POINTS)
for _d, _n in ((G.JOINTS, "kneeR"), (G.JOINTS, "footR"), (G.POINTS, "toesR")):
    _d[_n] = (_d[_n][0], tuple(q * BIG for q in _d[_n][1]))
BITE = pose(BITE, reach(G21, BITE, "lR", [mo[0] - .5, mo[1] - 3, mo[2] - 5]))
print("foot to mouth", G.points({**G.REST, **BITE, **AT21})["toesR"], mo)
G.JOINTS.update(_keep[0]), G.POINTS.update(_keep[1])
BITE = pose(BITE, reach(G21, BITE, "aR", [mo[0] - 7, mo[1] + 1, mo[2] - 7]), reach(G21, BITE, "aL", [mo[0] + 6, mo[1] + 1, mo[2] - 7]))
beat("And he took a bite.", RED, place={},
     giant=dict(at=G21, start=pose(LK, dict(jaw=30)), moves=[[0, SIT, .3, "in"], ["@took-0.05", BITE, .36, "smooth"], ["@bite", dict(jaw=14), .07, "in"], ["@bite+0.2", dict(brow=16, pup=.6), .1, "out"], ["@bite+0.45", dict(nod=30, jaw=22), .1, "out"], ["@bite+0.6", dict(nod=22, jaw=8), .1, "out"], ["@bite+0.8", dict(nod=30, jaw=18), .1, "out"]]),
     cams=[cam(0, [0, 16, 14, 2, 0, 44, 16, -10, 82], ["@took", 13, 17, 2.4, 0, 44, 13, 7, 80, "slam"]),
           cam("@took", [0, -15, 9, 13, mo[0], mo[1], mo[2] - 1, 12, 84], ["@bite", -11.5, 12, 15, mo[0], mo[1], mo[2], -7, 70, "in"], ["@bite+0.4", -11, 12, 15, mo[0], mo[1], mo[2] + 1, -10, 76, "slam"], ["@bite+1.2", -10, 12, 15, mo[0], mo[1], mo[2] + 1, -8, 73, "lin"])])
# 22 --------------------------------------------------------------------------- gulp gulp gulp gone
beat("Gulp. Gulp. Gulp. Gone.", RED, wear=PACK, place={ME: [-3, 19, 0], BRO: [1.6, 19, 0]},
     do=[do(k, "face", 0, face="shock") for k in (ME, BRO)] + [do(k, "hop", "@gulp#%d+0.05" % q) for k in (ME, BRO) for q in (1, 2, 3)] + [do(ME, "turn", "@gone+0.35", yaw=-60), do(BRO, "turn", "@gone+0.45", yaw=60), do(ME, "face", "@gone+0.35", face="sus"), do(BRO, "face", "@gone+0.45", face="sus")],
     giant=dict(at=G21, start=dict(BITE, jaw=30, brow=10), hide="@gone+0.05",
                moves=[["@gulp-0.08", dict(size_head=1.22, jaw=0, nod=-6, lean=6), .1, "out"], ["@gulp+0.02", dict(sign=1, size_legR=0, size_legL=0), .08, "in"], ["@gulp+0.1", dict(up=-14.6, size_head=1, aRs=20, aLs=20, aRr=60, aLr=60, aRe=30, aLe=30, brow=24), .2, "in"],
                       ["@gulp#2-0.3", dict(lean=30, nod=46, jaw=80, brow=-20), .24, "smooth"], ["@gulp#2", dict(size_head=1.25, jaw=0), .08, "in"], ["@gulp#2+0.03", dict(size_torso=0, size_armR=0, size_armL=0, lean=0, nod=0), .09, "in"], ["@gulp#2+0.12", dict(up=-29.6, size_head=1, brow=24, ex=.8), .16, "in"], ["@gulp#2+0.4", dict(ex=-.8), .1, "out"],
                       ["@gulp#3-0.26", dict(jaw=110, ex=0, brow=-26), .2, "smooth"], ["@gulp#3", dict(jaw=0, size_head=.62), .1, "in"], ["@gulp#3+0.3", dict(jaw=80), .14, "out"], ["@gone-0.25", dict(jaw=0, size_head=.3), .12, "in"], ["@gone-0.06", dict(size_head=0), .1, "in"]]),
     cams=[cam(0, [0, 0, 6, 6, 0, 44, 15, 5, 66], ["@gulp#2-0.32", 0, 8, 6, 0, 44, 13, -5, 64, "slam"]),
           cam("@gulp#2-0.32", [0, 7, 14, 3, 0, 45, 11, -9, 68], ["@gulp#3-0.28", 5, 17, 3, 0, 45, 8, 6, 60, "slam"]),
           cam("@gulp#3-0.28", [0, -4, 22, 2, 0, 44, 6, 9, 58], ["@gone-0.08", -2, 27, 2, 0, 44, 4, -6, 50, "in"]),
           cam("@gone-0.08", [0, -.6, 9.4, 2.4, -.6, 44, 7, 0, 66], ["@gone+1.2", -.6, 8.4, 2.6, -.6, 44, 7, 0, 66, "lin"], still=True)])
# 23 --------------------------------------------------------------------------- the van
beat("All that was left was one ice cream van. Still playing music.", DAY, wear=PACK, place={ME: [-3.2, 22, 0], BRO: [1.6, 22, 0]},
     do=[do(k, "face", 0, face="sus") for k in (ME, BRO)] + [do(k, "look", 0.1, nod=-22) for k in (ME, BRO)] + [do(k, "look", "@van", nod=0) for k in (ME, BRO)] + [do(k, "hop", "@ice+0.02") for k in (ME, BRO)] + [do(k, "face", "@ice", face="shock") for k in (ME, BRO)]
     + [do(ME, "turn", "@music+0.3", yaw=-55), do(BRO, "turn", "@music+0.4", yaw=55), do(ME, "face", "@music+0.6", face="happy"), do(BRO, "face", "@music+0.6", face="joy"), do(BRO, "hop", "@music+0.75")],
     props=[prop("ice_cream_van", [0, 41, 60], "van", path=[[0, 0, 41, -30, 70, -20], ["@one-0.1", 0, 41, -62, 40, 8], ["@ice", 0, 41, -78, 0, 0], ["@ice+0.1", 0, 41, -78, 1.4, 4], ["@ice+0.22", 0, 41, -78, 0, 0], ["@ice+0.3", 0, 41, -78, .4, -1.5], ["@ice+0.38", 0, 41, -78, 0, 0], [12, 0, 41, -78, 0, 0]])],
     cams=[cam(0, [0, -.8, 37, 1.6, -.8, 22, 5.0, 4, 58], ["@left+0.1", -.8, 34, 2.4, -.8, 22, 4.4, -4, 54]),
           cam("@left+0.1", [0, 9, 23, 1.0, 0, 41, 22, -12, 88], ["@ice", 7.5, 24, .9, 0, 41, 6, 6, 88, "in"], ["@van+0.3", 7, 25, 1.6, 0, 41, 6.5, 4, 78, "slam"]),
           cam("@still-0.03", [0, -.8, 9, 3.2, -.8, 41, 7.0, 0, 52], [6, -.8, 7.6, 3.2, -.8, 41, 7.0, 0, 52, "lin"], still=True)])
# 24 --------------------------------------------------------------------------- the end
LICK = [do(k, "eat", t, until=t2) for k, t, t2 in ((ME, "@never", "@late"), (BRO, "@late", "@because"))]
beat("Now I'm never late for school. Because now, I ring the bell.", DAY, wear={**PACK, ME: ["backpack:#ffc531"]}, place={ME: [-2.4, 27, 180], BRO: [1.8, 26, 180], "zoe": [-9, 24, 180], "theo": [8, 28, 180], "nora": [-5.5, 31, 180]},
     do=[do(ME, "carry", 0, to=[-2.4, 14]), do(BRO, "carry", 0, to=[1.8, 13]), do(ME, "hold", 0, item="ice_cream"), do(BRO, "hold", 0, item="ice_cream"), do(ME, "face", 0, face="smug"), do(BRO, "face", 0, face="joy"),
         do("zoe", "run", .1, to=[4, -14]), do("theo", "run", .3, to=[10, -14]), do("nora", "run", .5, to=[7, -14]), *[do(k, "face", 0, face="scream") for k in ("zoe", "theo", "nora")],
         fly(ME, ["@because-0.05", 23.4, -11.4, 0], ["@bell+1.7", 23.4, -11.4, 0], style="stand", yaw=14), do(ME, "pose", "@because", pose={"rarm.swing": 62, "rarm.raise": 14, "larm.swing": 0}, keep=True), do(ME, "pose", "@i", pose={"larm.swing": 168, "larm.raise": 6, "rarm.swing": 62, "rarm.raise": 14}, face="smug", keep=True), do(ME, "pose", "@ring", pose={"larm.swing": 96, "larm.raise": 0, "rarm.swing": 62, "rarm.raise": 14, "torso.pitch": 8}, face="evil", keep=True),
         do(ME, "face", "@bell+0.35", face="smug"), do(ME, "look", "@bell+0.3", nod=4, turn=10)],
     props=bell([0, 0], ["@ring", 0], *ring("@ring+0.06", 13, 50, .19)),
     cams=[cam(0, [0, 1.8, -8.6, -.6, 1.8, 0, .9, -7, 72], ["@late", 2.0, -9.6, -.8, 2.0, 0, 1.1, 5, 72, "slam"], ["@because-0.05", 2.0, -9.9, -.8, 2.0, 0, 1.2, 8, 72, "lin"], on=ME),
           cam("@because-0.05", [0, 23.0, -4.4, 4.0, 23.6, -11.4, 4.4, 6, 52], ["@i", 23.4, -5.6, 4.2, 23.8, -11.4, 4.5, -4, 50]),
           cam("@i", [0, 26.0, -3.2, 1.6, 24.6, -12, 6.0, 10, 80], ["@bell", 25.2, -4.6, 1.6, 24.6, -12, 6.4, -8, 86, "slam"], ["@bell+0.3", 25.0, -4.6, 1.6, 24.6, -12, 6.4, -9, 86, "lin"], ["@bell+0.75", 22.2, -5.6, 4.6, 23.7, -11.4, 4.5, 4, 54, "smooth"], ["@bell+1.9", 22.0, -5.8, 4.6, 23.7, -11.4, 4.55, 6, 50, "lin"])])

CAST = {ME: "jax", BRO: "jax", "postman": "fogg", "teacher": "teacher", **{k: k for k in ("zoe", "theo", "nora", "kai", "ben", "mia")}}
if __name__ == "__main__":
    json.dump(dict(cast=CAST, sizes={BRO: .72}, beats=BEATS), open(sys.argv[1] + "/plan.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
    print(len(BEATS), "beats")
