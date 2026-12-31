"""Writes plan.json for "My Giant Little Sister" (see story.py for "cams").

    .venv/bin/python examples/giant_sister/make_plan.py

Giants are normal actors at a bigger size: at size 18 she stands 95 studs tall, her shoes are 18 studs wide, her nose is at
about y +13, z 80 and her sleeve runs from z 36 to 72.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "donkey_ice"))
import make_plan as D  # noqa: E402

BEATS = D.BEATS
BEATS.clear()
beat, do = D.beat, D.do
TOWN, ROOM, HALL = "giant_town", "kitchen_counter", "school_hall"
SIS, ME, BIG = "sis", "me", 18
NOSE = {SIS: ["nose:#f3c3a2", "short_fringe"]}


def cam(at, *keys, on=None):
    return dict(at=at, on=on, keys=[list(k) for k in keys])


def prop(kind, pos, **k):
    return dict(prop=kind, pos=pos, **k)


def face(who, *keys):
    return [do(who, "face", t, face=f) for t, f in keys]


def pose(who, at, p, f=None, **k):
    return do(who, "pose", at, pose=p, face=f, keep=True, **k)


def soar(who, *path, style="stand", yaw=None, **k):
    return do(who, "soar", path[0][0], path=[list(p) for p in path], style=style, **({} if yaw is None else {"yaw": yaw}), **k)


def later(at, d):
    """"@word+0.1", 0.2 -> "@word+0.30"."""
    m = re.match(r"(@?[a-z0-9'#]+)([+-][\d.]+)?$", at)
    return "%s%+.2f" % (m.group(1), float(m.group(2) or 0) + d)


def squash(kind, x, y, at, yaw=0, **k):
    """A building that is flat a moment after `at`."""
    return prop(kind, [x, y, 0], yaw=yaw, path=[[0, x, y, yaw, 0, 0, 1, 1], [at, x, y, yaw, 0, 0, 1, 1], [later(at, .05), x, y, yaw, 0, 0, 1.12, .35], [later(at, .12), x, y, yaw, 0, 0, 1.2, .07]], **k)


def burst(x, y, z, at, big=1.6, up=16, dur=.9, kind="roof_bits"):
    """Lumps of building flying out."""
    return prop(kind, [x, y, z], show=at, hide=later(at, dur),
                path=[[at, x, y, 0, z, 0, .25], [later(at, .12), x, y, 40, z + up * .6, 20, big * .7], [later(at, dur * .55), x, y, 80, z + up, 60, big * 1.15], [later(at, dur), x, y, 120, z + up * .2, 110, big * 1.7]])


RAGE = {"arms.swing": [-20, -20], "arms.raise": [38, 38], "torso.pitch": 10, "head.nod": 4}
CLAW = {"arms.swing": [120, 120], "arms.raise": [22, 22], "torso.pitch": 8}
UPARMS = {"arms.swing": [168, 168], "arms.raise": [-20, -20], "head.nod": -16}

# 0 ------------------------------------------------------------------------------------------ the giant is already here
beat("My little sister is two hundred feet tall, and it's all my fault.", TOWN, wear=NOSE, sizes={SIS: BIG, ME: .62},
     place={SIS: [0, -44, 0], ME: [5, 12, 0]},
     do=[do(SIS, "tramp", 0, to=[0, -8], step=.62, phase=.30), do(SIS, "pose", 0, pose={"torso.pitch": 6, "head.nod": 14}, face="rage", keep=True), do(ME, "run", 0, to=[4, 52]), *face(ME, (0, "scream"), ("@and", "sorry")),
         do(ME, "look", "@it's+0.05", turn=34, nod=-10), do(ME, "look", "@my#2", turn=0, nod=4)],
     props=[prop("car", [-13, 30, .1], yaw=20), prop("bus", [-19, 14, .1], yaw=82)],
     cams=[cam(0, [0, 1.2, 8.4, .9, 0, -9, 7.0, 10, 86], [.75, -.4, 7.0, .8, 0, -9, 9.0, -6, 92, "out"], on=ME),
           cam("@is", [0, 14, 60, 1.6, 0, -24, 24, -10, 80], ["@hundred", 12, 58, 1.4, 0, -20, 50, 4, 88, "slam"], ["@feet", 11, 56, 1.4, 0, -18, 54, 8, 90, "lin"]),
           cam("@feet", [0, -19, 50, 74, 0, 4, 80, 8, 70], ["@tall+0.25", -9, 42, 77, 0, 4, 80, -5, 62, "slam"], on=SIS),
           cam("@and", [0, .5, 4.6, .8, 0, 0, 3.3, 9, 88], ["@fault+0.4", .2, 3.5, 1.0, 0, 0, 3.0, -5, 84, "smooth"], on=ME)])
# 1 ------------------------------------------------------------------------------------------ the rule
beat("In this town, the angrier you get, the bigger you grow.", TOWN, place={"jax": [0, 0, 0], "kai": [3.4, 4, 115], "tess": [-3.2, -5, -10]},
     do=[*face("jax", (0, "frown"), ("@angrier", "mad"), ("@bigger", "rage")), *face("kai", (0, "joy"), ("@get", "shock"), ("@bigger", "scream")), *face("tess", (0, "grin"), ("@get", "terror")), do("kai", "point", 0, xy=[0, 0]), do("kai", "laugh", 0, until="@you"),
         pose("jax", 0, {"arms.swing": [8, 8], "arms.raise": [10, 10], "head.nod": 6}), do("jax", "tremble", 0, amount=1.5), pose("jax", "@angrier", RAGE), do("jax", "grow", "@angrier", to=2.0, dur=.25), do("jax", "grow", "@get", to=3.6, dur=.25), do("jax", "grow", "@bigger", to=8, dur=.3),
         pose("jax", "@grow", CLAW, "rage"), do("jax", "grow", "@grow-0.05", to=15, dur=.35), do("kai", "run", "@you#2", to=[4, 70])],
     cams=[cam(0, [0, -1.5, 13, 2.2, .8, 0, 3.8, -9, 58], ["@angrier-0.05", -1.0, 10.5, 2.0, .6, 0, 4.0, 4, 56, "out"], ["@angrier+0.2", -1, 15, 1.8, .4, 0, 6.4, -5, 66, "slam"], ["@get+0.25", 0, 22, 1.6, 0, 0, 11, 7, 72, "slam"]),
           cam("@bigger-0.05", [0, 6, 30, 1.0, 0, 0, 18, -11, 82], ["@you#2", 5, 38, 1.0, 0, 0, 23, -5, 84, "out"], ["@grow+0.35", 2, 56, 1.4, 1, 0, 42, 7, 90, "slam"])])
# 2 ------------------------------------------------------------------------------------------ dad
beat("My dad stood on a toy brick.", ROOM, place={"dad": [0, 1.0, 0]}, flying={"dad": .02},
     do=[pose("dad", 0, {"rleg.swing": 48, "torso.pitch": -4}, "happy"), pose("dad", "@stood-0.08", {"rleg.swing": 0, "torso.pitch": 0}, "happy"), do("dad", "fly", "@stood", h=.5, dur=.04),
         *face("dad", ("@a", "blank"), ("@brick", "rage")), do("dad", "tremble", "@toy", amount=1.6), pose("dad", "@brick", CLAW), do("dad", "grow", "@brick+0.05", to=1.55, dur=.3), do("dad", "grow", "@brick+0.36", to=2.1, dur=.3)],
     props=[prop("toy_brick", [.55, 1.15, 0], yaw=86, name="toy brick")],
     cams=[cam(0, [0, 2.6, 5.4, .5, .4, 1.1, 1.0, 12, 52], ["@on", 2.0, 4.0, .45, .5, 1.1, .5, -6, 46, "slam"]),
           cam("@on+0.1", [0, 0, 6.4, 5.0, 0, 1, 5.2, 0, 44], ["@brick-0.05", 0, 5.2, 5.0, 0, 1, 5.2, 0, 38, "lin"]),
           cam("@brick-0.02", [0, .8, 7.8, .9, 0, 1, 5.6, 12, 80], ["@brick+0.6", 0, 8.4, .7, 0, 1, 7.0, -9, 92, "out"])])
# 3
beat("He went straight through the roof.", TOWN, place={"dad": [0, -9, 0], "mom": [15, 9, 150]}, sizes={"dad": 1.6},
     do=[pose("dad", 0, UPARMS, "rage"), do("dad", "grow", "@straight-0.1", to=6.4, dur=.5), do("mom", "shock", "@straight"), *face("mom", (0, "shock"), ("@through", "scream")), do("mom", "look", 0, nod=-20)],
     props=[prop("town_house", [0, 0, 0], name="house"), prop("town_roof", [0, 0, 14], name="roof", path=[[0, 0, 0, 0, 14], ["@straight", 0, 0, 0, 14.0], ["@straight+0.1", 0, -1, 2, 19, 4], ["@straight+0.55", -5, -8, 30, 52, 60], ["@roof+0.5", -14, -26, 70, 78, 170]]),
            burst(0, -9, 15, "@straight", 1.5, 14, 1.1), prop("car", [-17, 10, .1], yaw=70)],
     cams=[cam(0, [0, 13, 27, 2.0, 0, -6, 8, -8, 72], ["@straight", 12, 25, 2.0, 0, -6, 11, -4, 68, "smooth"], ["@straight+0.35", 11, 33, 1.6, 0, -8, 25, 9, 90, "slam"]),
           cam("@the", [0, -7, 9, 45, 0, -9, 27, 14, 78], ["@roof+0.4", -4, 11, 42, 0, -9, 29, -4, 72, "out"])])
# 4 ------------------------------------------------------------------------------------------ the teacher
KIDS = {ME: [2.5, 1, 180], "nora": [-2.5, 1, 180], "theo": [7.5, 1, 180], "rosa": [-7.5, 1, 180]}
beat("My teacher marked our homework.", "classroom", not_shown={}, place={"teacher": [0, -8.2, 0], **KIDS}, sizes={ME: .62, "nora": .85, "theo": .85, "rosa": .85},
     do=[*face("teacher", (0, "frown"), ("@homework", "rage")), do("teacher", "look", 0, nod=22), pose("teacher", 0, {"rarm.swing": 62, "rarm.twist": -10, "torso.pitch": 12, "head.nod": 16}), pose("teacher", "@marked", {"rarm.swing": 48, "rarm.twist": 12, "torso.pitch": 14, "head.nod": 16}),
         pose("teacher", "@homework", CLAW), do("teacher", "tremble", "@our", amount=1.6), do("teacher", "grow", "@homework+0.05", to=1.7, dur=.3)],
     props=[prop("test_paper", [.2, -4.9, 2.87], yaw=8, name="homework")],
     cams=[cam(0, [0, 2.2, -1.6, 6.6, .2, -5.0, 2.9, 16, 56], ["@marked+0.2", 1.0, -2.2, 6.0, .2, -5.0, 2.9, 4, 48, "out"]),
           cam("@our", [0, 1.4, -1.8, 3.5, 0, -8.2, 5.0, -8, 62], ["@homework+0.4", .4, -1.4, 3.3, 0, -8.2, 6.4, 7, 82, "slam"])])
# 5  quiet joke
beat("We don't have a classroom any more.", "classroom_ruin", place={"teacher": [-3, -44, 0], **{k: [v[0], v[1], 0] for k, v in KIDS.items()}}, sizes={"teacher": 10, ME: .62, "nora": .85, "theo": .85, "rosa": .85},
     do=[do("teacher", "tramp", 0, to=[8, -58], step=.7), *face("teacher", (0, "rage")), *face(ME, (0, "blank")), *face("nora", (0, "blank")), *face("theo", (0, "shock")), *face("rosa", (0, "blank")), do(ME, "look", "@have", turn=30, nod=-14), do(ME, "look", "@any", turn=0, nod=0)],
     cams=[cam(0, [0, 2.4, 8.6, 2.4, 2.0, 1, 2.2, 0, 44], ["@have", 2.2, 9.4, 2.6, 1.8, 1, 2.6, 0, 44, "lin"]),
           cam("@a", [0, 1.2, 15, 3.4, .5, -4, 6, 0, 60], ["@any", .6, 24, 5.0, -1, -20, 20, -4, 76, "slam"], ["@more+0.6", .4, 26, 5.6, -1, -20, 21, -5, 78, "lin"])])
# 6 ------------------------------------------------------------------------------------------ the way back
beat("And there's only one way to shrink. You have to laugh.", TOWN, place={"dad": [0, -20, 0], "dex": [-9, 16, -90]}, sizes={"dad": 10},
     do=[pose("dad", 0, CLAW, "rage"), do("dad", "tremble", 0, until="@to", amount=1.0), do("dex", "run", "@only", to=[-1, 16]), do("dex", "fall", "@shrink", face="dizzy"), *face("dex", (0, "joy"), ("@shrink", "dizzy")),
         *face("dad", ("@shrink+0.1", "blank"), ("@have", "grin"), ("@laugh", "joy")), do("dad", "look", "@one", nod=26), pose("dad", "@to#2", {"arms.swing": [40, 40], "arms.raise": [16, 16], "torso.pitch": -6}, "joy"),
         do("dad", "laugh", "@to#2"), do("dad", "grow", "@laugh", to=5, dur=.28), do("dad", "grow", "@laugh+0.32", to=1.0, dur=.4)],
     props=[prop("cookie", [1.2, 16.2, .1])],
     cams=[cam(0, [0, 9, 25, 1.4, 0, -20, 27, 8, 88], ["@one", 8, 23, 1.4, 0, -20, 30, -4, 88, "out"]),
           cam("@one", [0, 1, 26, 1.6, -5, 16, 2.6, -8, 62], ["@shrink", 2, 25, 1.3, 1.5, 16, 1.6, 6, 58, "out"]),
           cam("@you", [0, 0, 34, 24, 0, -20, 43, 0, 64], ["@laugh", 0, 26, 30, 0, -20, 44, 6, 60, "smooth"], ["@laugh+0.4", 0, 8, 12, 0, -20, 16, -8, 70, "smooth"], ["@laugh+0.85", 0, -10.5, 4.0, 0, -20, 3.7, 0, 52, "out"])])
# 7  the quiet one
beat("Me? I never get angry. So I'm the smallest kid in school.", HALL, place={ME: [0, 2, 0], "theo": [-3.0, -.6, -18], "nora": [3.0, -.6, 18], "kai": [-5.8, 1.0, -40], "tess": [5.8, 1.0, 40], "rosa": [0, -2.4, 0]}, sizes={ME: .45, "theo": 1.12, "nora": 1.06, "kai": 1.15, "tess": 1.05, "rosa": 1.1},
     do=[*face(ME, (0, "happy"), ("@smallest", "neutral"), ("@school", "smug")), do(ME, "wave", "@never"), *[do(k, "look", "@so" if k != "rosa" else 0, nod=30) for k in ("theo", "nora", "kai", "tess", "rosa")], *face("theo", (0, "grin")), *face("nora", (0, "happy")), *face("kai", (0, "grin")), *face("tess", (0, "smug")), *face("rosa", (0, "shock"))],
     cams=[cam(0, [0, .3, 6.6, 1.9, 0, 2, 1.75, 0, 42], ["@angry+0.3", .2, 5.6, 1.9, 0, 2, 1.8, 0, 40, "lin"]),
           cam("@so", [0, 0, 6.4, 1.2, 0, 1, 1.9, 0, 50], ["@smallest+0.2", 0, 12.4, 1.2, 0, 0, 3.5, 0, 58, "slam"], ["@school+0.6", 0, 12.0, 1.2, 0, 0, 3.5, 0, 57, "lin"])])
# 8 ------------------------------------------------------------------------------------------ the crime
beat("But last night, I ate the last slice of my sister's birthday cake.", "kitchen", look="studio_dark", place={ME: [0, -1.4, 0]}, sizes={ME: .62}, flying={ME: 4.84},
     do=[*face(ME, (0, "sus"), ("@ate", "grin"), ("@of", "joy"), ("@birthday", "smug")), do(ME, "look", 0, turn=16), do(ME, "look", "@night", turn=-16), do(ME, "look", "@ate-0.1", turn=0, nod=12),
         pose(ME, "@ate-0.1", {"arms.swing": [84, 84], "torso.pitch": 14}), pose(ME, "@slice", {"arms.swing": [150, 150], "torso.pitch": -8, "head.nod": -22}), pose(ME, "@sister's", "hips")],
     props=[prop("cake_slice", [0, .1, 3.0], name="last slice", yaw=180, scale=.8, path=[[0, 0, .1, 180, 3.0, 0, .8], ["@the", 0, .1, 180, 3.0, 0, .8], ["@slice", 0, -.35, 180, 4.6, 16, .7], ["@slice+0.18", 0, -.9, 180, 5.3, 30, .32], ["@of+0.1", 0, -1.1, 180, 5.4, 30, .02]], hide="@of+0.12"),
            prop("cake_crumbs", [0, .1, 3.0], show="@of+0.12", scale=.8, name="cake")],
     cams=[cam(0, [0, -4.6, 5.6, 5.2, 0, -1, 4.2, 9, 58], ["@night+0.2", -3.4, 4.8, 4.9, 0, -1, 4.3, 3, 54, "out"]),
           cam("@i", [0, 1.4, 3.6, 3.5, 0, -.9, 4.7, -9, 62], ["@slice+0.15", .5, 2.6, 3.7, 0, -1, 5.0, 4, 60, "smooth"]),
           cam("@my", [0, 0, 5.6, 6.6, 0, -.8, 4.9, 0, 52], ["@cake+0.4", 0, 4.6, 6.4, 0, -.9, 5.1, 0, 50, "lin"])])
# 9 ------------------------------------------------------------------------------------------ the silence
beat("This morning, she opened the fridge.", ROOM, wear=NOSE, place={SIS: [0, 4.6, 180]}, sizes={SIS: .8},
     do=[*face(SIS, (0, "joy"), ("@fridge+0.35", "blank"), ("@fridge+1.05", "mad")), do(SIS, "look", "@fridge+0.3", nod=20), do(SIS, "look", "@fridge+1.0", nod=0), do(SIS, "tremble", "@fridge+1.0", amount=1.5)],
     props=[prop("fridge_shell", [0, 0, 0], name="fridge"), prop("cake_crumbs", [.1, .5, 2.28], name="plate"), prop("fridge_door", [-2.45, 1.95, 0], name="door", path=[[0, -2.45, 1.95, 0], ["@opened", -2.45, 1.95, 0], ["@opened+0.3", -2.45, 1.95, 100], ["@opened+0.5", -2.45, 1.95, 112]])],
     cams=[cam(0, [0, 0, -5.2, 4.1, 0, 3, 3.75, 0, 66], ["@fridge+0.5", 0, -4.7, 4.1, 0, 3, 3.7, 0, 64, "lin"]),
           cam("@fridge+0.52", [0, 0, 1.9, 3.9, 0, 4.6, 3.65, 0, 44], ["@fridge+1.05", 0, 2.3, 3.8, 0, 4.6, 3.65, 0, 40, "lin"], ["@fridge+1.6", 0, 2.9, 3.75, 0, 4.6, 3.72, 6, 48, "in"])])
# 10 ----------------------------------------------------------------------------------------- up
beat("She went through", ROOM, wear=NOSE, place={SIS: [0, 0, 0]}, sizes={SIS: .8},
     do=[pose(SIS, 0, UPARMS, "rage"), do(SIS, "grow", 0, to=1.7, dur=.25), do(SIS, "grow", "@through-0.08", to=3.0, dur=.3), do(SIS, "tremble", 0)],
     cams=[cam(0, [0, 1.6, 8.6, .8, 0, 0, 4.0, -12, 84], ["@through", .8, 8.8, .7, 0, 0, 7.4, 8, 96, "out"])])
# 11
beat("the ceiling.", TOWN, wear=NOSE, place={SIS: [0, -9, 0]}, sizes={SIS: 2.2},
     do=[pose(SIS, 0, UPARMS, "rage"), do(SIS, "grow", 0, to=6, dur=.4)],
     props=[prop("town_house", [0, 0, 0], name="house"), prop("town_roof", [0, 0, 15], name="ceiling", path=[[0, 0, 0, 0, 15], [.12, 0, 0, 4, 22, 8], [.5, 6, -4, 50, 48, 90], [1.0, 16, -12, 90, 62, 200]]), burst(0, -9, 15, "w0", 1.6, 16, .9)],
     cams=[cam(0, [0, -8, 22, 1.8, 0, -8, 16, -12, 88], [.5, -10, 28, 1.6, 0, -8, 24, 6, 94, "slam"])])
# 12
beat("She went through the clouds.", TOWN, wear=NOSE, place={SIS: [0, -9, 0]}, sizes={SIS: 6},
     do=[pose(SIS, 0, CLAW, "rage"), do(SIS, "grow", 0, to=11, dur=.3), do(SIS, "grow", "@through", to=BIG, dur=.5), do(SIS, "tremble", "@clouds")],
     props=[prop("town_house", [0, 0, 0], name="house"), *[prop("cloud", [x, y, z], name="clouds", path=[[0, x, y, 0, z], ["@the", x, y, 0, z], ["@clouds+0.3", x * 1.25, y + 3, 6, z - 1], [9, x * 1.3, y + 4, 8, z - 1]]) for x, y, z in ((-23, 9, 72), (24, 11, 77), (-6, 17, 62), (0, -34, 70), (-52, -20, 82), (54, -24, 78))]],
     cams=[cam(0, [0, 16, 58, 16, 0, -9, 30, 8, 76], ["@through", 14, 60, 34, 0, -9, 44, -4, 80, "out"], ["@the+0.05", 9, 58, 76, 0, -9, 72, -9, 80, "slam"]),
           cam("@clouds-0.05", [0, -16, 52, 66, 0, -4, 77, 12, 74], ["@clouds+0.5", -9, 40, 70, 0, -4, 79, -4, 70, "slam"])])
# 13
beat("Then she kicked a bus into the next town.", TOWN, wear=NOSE, place={SIS: [-9, 0, 0]}, sizes={SIS: BIG},
     do=[*face(SIS, (0, "mad"), ("@kicked", "rage"), ("@next", "smug")), do(SIS, "kick", "@kicked+0.10"), do(SIS, "look", 0, nod=16)],
     props=[prop("bus", [0, 20, .1], yaw=0, name="bus", path=[[0, 0, 20, 0, .1], ["@kicked+0.08", 0, 20, 0, .1], ["@kicked+0.2", 0, 34, 14, 14, -20], ["@bus", 2, 62, 50, 34, -110], ["@bus+0.05", 2, 66, 54, 36, -120],
                                                               ["@into+0.2", 8, 170, 160, 104, -420], ["@next", 12, 330, 250, 124, -640], ["@town+0.15", 14, 560, 330, 62, -1000], [9, 14, 570, 330, 40, -1000]])],
     cams=[cam(0, [0, 13, 47, 1.6, -2, 6, 12, 10, 84], ["@kicked", 11, 44, 1.4, -2, 6, 14, -4, 80, "out"], ["@bus+0.02", 10, 50, 1.4, 2, 40, 20, -14, 96, "in"]),
           cam("@bus+0.06", [0, 13, -62, 101, 5, 130, 78, -10, 66], ["@town+0.3", 14, -52, 103, 10, 300, 74, 4, 52, "smooth"])])
# 14 ----------------------------------------------------------------------------------------- the mayor
beat("The mayor shouted at her to stop.", TOWN, wear=NOSE, place={SIS: [0, 0, 0], "mayor": [9, 28, 148]}, sizes={SIS: BIG},
     do=[*face(SIS, (0, "mad")), do(SIS, "look", 0, nod=30, turn=-6), do("mayor", "hold", 0, item="hand_mic"), *face("mayor", (0, "scream")), do("mayor", "look", 0, nod=-10), do("mayor", "tremble", 0, amount=1.4), pose("mayor", "@stop", {"larm.swing": 150, "larm.raise": 30})],
     cams=[cam(0, [0, 4.5, 20.5, 2.4, 9, 28, 4.4, 9, 66], ["@shouted+0.2", 5.6, 22.2, 3.0, 9, 28, 5.0, -5, 60, "out"]),
           cam("@at", [0, 22, 58, 2.0, 4, 6, 40, -10, 88], ["@to", 20, 55, 2.0, 4, 6, 44, -4, 86, "out"]),
           cam("@stop-0.05", [0, -5, 22, 74, 7, 28, 0, 14, 58], ["@stop+0.35", 0, 25, 40, 8.6, 28, 1, -4, 25, "slam"])])
# 15
beat("But shouting made him angry.", TOWN, place={"mayor": [0, 4, 0]},
     do=[*face("mayor", (0, "scream"), ("@made", "frown"), ("@him", "mad"), ("@angry", "rage")), do("mayor", "tremble", "@made", amount=1.8), pose("mayor", "@him", RAGE), pose("mayor", "@angry", CLAW),
         do("mayor", "grow", "@him", to=2.4, dur=.25), do("mayor", "grow", "@angry", to=9, dur=.4)],
     cams=[cam(0, [0, 1.6, 9.0, 4.2, 0, 4, 4.8, -8, 56], ["@made+0.1", .4, 8.2, 4.6, 0, 4, 4.9, 3, 48, "out"], ["@him+0.2", .3, 13, 2.0, 0, 4, 9, 6, 72, "slam"]),
           cam("@angry-0.04", [0, -5, 22, 1.2, 0, 4, 12, 14, 84], ["@angry+0.5", -3, 30, 1.0, 0, 4, 30, -7, 96, "slam"])])
# 16
beat("So now there were two of them.", TOWN, wear=NOSE, place={SIS: [-21, -8, -14], "mayor": [21, -8, 14], "tess": [-3, 74, 0], "ben2": [4, 78, 0]}, sizes={SIS: BIG, "mayor": 16.5},
     do=[pose(SIS, 0, RAGE, "rage"), pose("mayor", 0, RAGE, "rage"), do(SIS, "tremble", 0, amount=.6), do("mayor", "tremble", 0, amount=.6), do("tess", "run", "@there", to=[-4, 120]), do("ben2", "run", "@were", to=[4, 120]), *face("tess", (0, "scream")), *face("ben2", (0, "scream"))],
     cams=[cam(0, [0, 6, 100, 1.4, 0, 0, 40, -8, 74], ["@two", 1, 94, 1.4, 0, 0, 46, 2, 78, "smooth"]),
           cam("@two-0.03", [0, 0, 108, 84, 0, -4, 74, 0, 58], ["@them+0.4", 0, 84, 84, 0, -4, 74, 5, 60, "slam"])])
# 17 ----------------------------------------------------------------------------------------- smash
beat("They smashed the shops.", TOWN, wear=NOSE, place={SIS: [-15, 6, 0], "mayor": [15, -2, 0]}, sizes={SIS: 16, "mayor": 15},
     do=[pose(SIS, 0, UPARMS, "rage"), pose("mayor", 0, UPARMS, "rage"), soar(SIS, [0, -15, -10, 46], ["@smashed-0.12", -15, 5, 40], ["@smashed+0.06", -15, 6, 0]), soar("mayor", [0, 15, -14, 60], ["@shops-0.16", 15, -3, 42], ["@shops+0.04", 15, -2, 0])],
     props=[squash("town_shop_toys", -15, 16, "@smashed+0.05", name="shops"), squash("town_shop_burger", 15, 8, "@shops+0.03", name="shop"), burst(-15, 8, 4, "@smashed+0.05", 1.7, 20, .9), burst(15, 0, 4, "@shops+0.03", 1.8, 22, .9)],
     cams=[cam(0, [0, -4, 50, 2.0, -13, 8, 24, 10, 86], ["@smashed", -6, 48, 1.8, -14, 8, 24, 4, 84], ["@smashed+0.35", -8, 45, 1.8, -14, 8, 28, -7, 90, "slam"]),
           cam("@shops-0.12", [0, 6, 50, 2.0, 12, 0, 30, -10, 88], ["@shops+0.4", 9, 40, 1.8, 14, 0, 30, 8, 92, "slam"])])
# 18
beat("They smashed the school.", TOWN, wear=NOSE, place={SIS: [-14, -12, 0], "mayor": [14, -14, 0]}, sizes={SIS: 15, "mayor": 14},
     do=[pose(SIS, 0, UPARMS, "rage"), pose("mayor", 0, UPARMS, "rage"), soar(SIS, [0, -14, -22, 60], ["@school-0.18", -14, -13, 48], ["@school+0.02", -14, -12, 0]), soar("mayor", [0, 14, -24, 72], ["@school-0.12", 14, -15, 56], ["@school+0.10", 14, -14, 0])],
     props=[squash("town_school", 0, 0, "@school+0.02", name="school"), burst(-14, -10, 6, "@school+0.02", 2.2, 26, 1.0), burst(14, -10, 6, "@school+0.1", 2.2, 26, 1.0)],
     cams=[cam(0, [0, 20, 56, 2.0, 0, -6, 17, -9, 80], ["@school-0.06", 10, 58, 2.0, 0, -6, 24, 4, 82, "out"], ["@school+0.45", 2, 54, 2.0, 0, -8, 32, -6, 92, "slam"])])
# 19
CHEER = {"nora": [-3.6, 40, 8], "theo": [3.6, 40, -8], "kai": [-6.6, 36, 14], "rosa": [6.6, 36, -14], "jax": [0, 37, 0], "tess": [-9.6, 34, 12]}
beat("All the kids cheered.", TOWN, wear=NOSE, place={SIS: [-22, -22, -8], "mayor": [22, -24, 8], **CHEER}, sizes={SIS: 15, "mayor": 14, "nora": .85, "theo": .85, "kai": .85, "rosa": .85, "jax": .9, "tess": .75},
     do=[pose(SIS, 0, CLAW, "rage"), pose("mayor", 0, CLAW, "rage"), do(SIS, "tremble", 0, amount=.6)]
     + [pose(k, .03 * i, "both_arms_up", ("joy", "grin")[i % 2]) for i, k in enumerate(CHEER)] + [do(k, "hop", .05 + .06 * i + .42 * j) for i, k in enumerate(CHEER) for j in range(2)],
     props=[prop("town_rubble", [0, 4, 0], name="rubble", scale=1.8), prop("homework", [-3, 38, 7], path=[[0, -3, 38, 0, 5, 0], [1.4, -5, 39, 200, 9, 300]]), prop("homework", [3, 38, 7], path=[[0, 3, 38, 0, 4, 0], [1.4, 6, 40, 260, 10, 200]])],
     cams=[cam(0, [0, -3, 51, 1.2, 0, 36, 5.4, -10, 78], ["@cheered", 1.5, 49.4, 1.3, 0, 36, 5.6, 6, 74, "out"], ["@cheered+0.6", 2.4, 50, 1.4, 0, 36, 6.4, 9, 78, "lin"])])
# 20 ----------------------------------------------------------------------------------------- sorry
beat("I yelled, \"I'm sorry!\" But she couldn't hear me. I was the size of a crumb.", TOWN, wear=NOSE, place={SIS: [0, 0, 0], ME: [7, 24, 0]}, sizes={SIS: BIG, ME: .62},
     do=[pose(SIS, 0, RAGE, "rage"), do(SIS, "look", "@she", turn=-14, nod=0), do(SIS, "look", "@hear", turn=14), *face(SIS, ("@she", "mad")), pose(ME, 0, {"arms.swing": [140, 140], "arms.twist": [30, 30], "head.nod": -24}, "scream"), do(ME, "tremble", 0, until="@sorry+0.3", amount=1.6),
         do(ME, "turn", "@me+0.1", yaw=180), pose(ME, "@i", {"arms.raise": [44, 44], "arms.swing": [0, 0], "head.nod": -20}, "sorry")],
     cams=[cam(0, [0, 6.2, 29.4, 1.0, 7, 22, 3.8, 10, 72], ["@i'm", 6.6, 28.6, 1.2, 7, 22, 3.6, -5, 66, "out"], ["@sorry+0.2", 8.4, 33, .7, 5, 12, 17, 4, 92, "slam"]),
           cam("@but", [0, 27, 36, 84, 0, 2, 80, 6, 62], ["@me+0.2", 10, 42, 84, 0, 2, 80, -4, 60, "smooth"]),
           cam("@i#3", [0, 11, 30, 8, 7, 24, 1, 0, 50], ["@size", 11, 36, 46, 7, 19, 4, 5, 56, "slam"], ["@crumb+0.4", 10, 38, 66, 6, 17, 4, 9, 56, "out"])])
# 21 ----------------------------------------------------------------------------------------- the climb
ST = dict(still=[SIS], wear=NOSE)
beat("So I climbed. Up her shoe.", TOWN, place={SIS: [0, 0, 0], ME: [9, 10.2, 180]}, sizes={SIS: BIG, ME: .8}, **ST,
     do=[*face(SIS, (0, "mad")), soar(ME, [0, 9, 17, .1], ["@i", 9, 11, .1], ["@climbed", 9, 9.9, 1.2], ["@up", 9, 9.7, 5], ["@shoe+0.35", 9, 9.7, 13.5], yaw=180), do(ME, "climb", "@i"), *face(ME, (0, "mad"))],
     cams=[cam(0, [0, 22, 19, 1.4, 8, 9, 5, 9, 72], ["@climbed+0.3", 20, 17, 2.4, 8, 9, 5, -3, 66, "out"]),
           cam("@up", [0, 13.5, 21, 1.0, 8, 9.5, 11, -10, 78], ["@shoe+0.35", 12.5, 18, 2.0, 8, 9.5, 15, 6, 76, "smooth"])])
# 22
beat("Up her sleeve.", TOWN, place={SIS: [0, 0, 0], ME: [27, 9.8, 180]}, sizes={SIS: BIG, ME: .8}, **ST,
     do=[*face(SIS, (0, "mad")), soar(ME, [0, 27, 9.7, 50], [1.0, 27, 9.7, 62], yaw=180), do(ME, "climb", 0)],
     cams=[cam(0, [0, 42, 20, 64, 25, 9, 55, 10, 70], [.95, 40, 19, 70, 25, 9, 61, -6, 64, "out"])])
# 23
NX, NY, NZ = 0, 13.6, 81.3                                                          # the end of her nose (top)
beat("All the way to the end of her nose.", TOWN, place={SIS: [0, 0, 0], ME: [NX, NY, 180]}, sizes={SIS: BIG, ME: .8}, **ST,
     do=[*face(SIS, (0, "mad"), ("@nose", "crosseyed")), soar(ME, [0, 6.5, 11.4, 72], ["@end-0.05", 5.0, 11.4, 80.5], ["@end+0.08", 3.4, 12.6, 83.6], ["@her", NX, NY, NZ], yaw=180), do(ME, "climb", 0, until="@end"), pose(ME, "@her", "hips"), soar(ME, ["@nose", NX, NY, NZ], ["@nose+0.1", NX, NY, NZ + 1.2], ["@nose+0.2", NX, NY, NZ], yaw=0), *face(ME, (0, "mad"), ("@nose", "smug"))],
     cams=[cam(0, [0, 20, 30, 74, 3, 10, 78, -9, 62], ["@to", 15, 32, 78, 3, 10, 80, 4, 58, "out"]),
           cam("@end-0.05", [0, -8, 30, 88, 1, 11, 81, 8, 52], ["@nose+0.4", -2.5, 36, 84, 0, 11, 81.4, -3, 50, "out"])])
# 24 ----------------------------------------------------------------------------------------- face to face
beat("She looked at me. She took a huge breath.", TOWN, place={SIS: [0, 0, 0], ME: [NX, NY, 0]}, sizes={SIS: BIG, ME: .8}, flying={ME: NZ / .8}, **ST,
     do=[*face(SIS, (0, "crosseyed"), ("@took", "crossmad"), ("@breath", "crosseyed")), *face(ME, (0, "smug"), ("@me", "worried"), ("@huge", "terror")), do(ME, "turn", "@looked", yaw=118), pose(ME, "@huge", {"arms.swing": [70, 110], "arms.raise": [50, 50], "torso.pitch": 24}), do(ME, "tremble", "@huge", amount=2.4)],
     cams=[cam(0, [0, 0, 44, 83, 0, 10, 82, 0, 46], ["@at", 0, 40, 83, 0, 10, 82, 0, 44, "lin"]),
           cam("@me-0.04", [0, -9.5, 16.5, 83.6, 1.5, 12.6, 83.0, -6, 48], ["@she#2-0.1", -8.6, 16.2, 83.6, 1.5, 12.6, 83.0, 2, 46, "lin"]),
           cam("@she#2", [0, -15, 27, 79, 0, 11, 81, 8, 58], ["@huge", -12, 27, 79, 0, 11, 81, 3, 54, "out"], ["@breath+0.7", -9, 23, 79.6, 0, 11, 81, -8, 58, "in"])])
# 25  the dance
beat("And I did my worst dance ever.", TOWN, place={SIS: [0, 0, 0], ME: [NX, NY, 0]}, sizes={SIS: BIG, ME: .8}, flying={ME: NZ / .8}, **ST,
     do=[*face(SIS, (0, "crossmad"), ("@dance+0.2", "crosseyed")), *face(ME, (0, "sorry"), ("@did", "joy"), ("@ever+0.7", "grin")), do(ME, "dance", "@did")],
     cams=[cam(0, [0, 1.4, 22, 84.6, 0, NY, 83.6, 10, 46], ["@worst", .4, 21, 84.2, 0, NY, 83.4, -4, 44, "out"]),
           cam("@dance", [0, -6, 25, 81, 0, 12, 83.0, -12, 58], ["@ever", -4, 27, 80.5, 0, 12, 82.6, 4, 60, "out"]),
           cam("@ever+0.35", [0, 0, 39, 84, 0, 10, 82, 0, 46], ["@ever+1.0", 0, 37, 84, 0, 10, 82, 0, 45, "lin"]),
           cam("@ever+1.05", [0, 5, 21, 86, 0, NY, 83.2, 12, 52], ["@ever+1.8", 2, 20, 85, 0, NY, 83.2, -9, 48, "smooth"])])
# 26  the bogey
BX, BY, BZ = 1.5, 13.3, 77.6                                                        # hanging out of her nostril
beat("Then I slipped, and landed in a giant bogey.", TOWN, place={SIS: [0, 0, 0], ME: [NX, NY, 0]}, sizes={SIS: BIG, ME: .8}, **ST,
     do=[*face(SIS, (0, "crosseyed"), ("@landed", "blank"), ("@bogey+0.3", "crosseyed")), *face(ME, (0, "joy"), ("@slipped", "scream"), ("@landed", "dizzy"), ("@bogey", "sorry")),
         soar(ME, [0, NX, NY, NZ], ["@slipped", NX, NY, NZ], ["@slipped+0.18", 1.2, NY + 2.6, NZ + 1.6], ["@and", 1.4, NY + 3.4, NZ - 1], ["@landed", BX, BY + 2.5, BZ - 5.2], ["@landed+0.15", BX, BY + 2.4, BZ - 6.0], ["@landed+0.35", BX, BY + 2.4, BZ - 5.1], ["@giant", BX, BY + 2.4, BZ - 5.4], yaw=0),
         pose(ME, "@slipped", {"arms.swing": [150, 40], "arms.raise": [50, 60], "lleg.swing": 60, "rleg.swing": -20, "torso.roll": 34}), pose(ME, "@landed", {"arms.swing": [20, 20], "arms.raise": [78, 78], "lleg.raise": 26, "rleg.raise": 26, "torso.roll": 10})],
     props=[prop("giant_bogey", [BX, BY, BZ], name="bogey", path=[[0, BX, BY, 0, BZ, 0, 1], ["@landed", BX, BY, 0, BZ, 0, 1], ["@landed+0.12", BX, BY, 0, BZ, 0, 1, 1.35], ["@landed+0.3", BX, BY, 0, BZ, 0, 1, .9], ["@landed+0.45", BX, BY, 0, BZ, 0, 1, 1.1], [9, BX, BY, 0, BZ, 0, 1, 1.05]]),
            prop("bogey_splat", [BX, BY + 2, BZ - 3], show="@landed", hide="@landed+0.6", path=[["@landed", BX, BY + 2, 0, BZ - 3, 0, .5], ["@landed+0.25", BX, BY + 3, 0, BZ - 3, 0, 2.2], ["@landed+0.6", BX, BY + 4, 0, BZ - 7, 0, 3.2]])],
     cams=[cam(0, [0, -3, 23, 85, .4, NY, 83, 8, 52], ["@slipped+0.1", -3, 22, 83, .6, NY + 1, 83, -9, 56, "out"], ["@and", -4, 24, 77, 1, NY + 2, 80, -14, 66, "smooth"]),
           cam("@landed-0.1", [0, 5, 27, 71, BX, 14, 74.5, 12, 62], ["@landed+0.25", 3, 25, 72.6, BX, 14, 74.6, -5, 54, "slam"], ["@bogey", 2.4, 24, 73, BX, 14, 74.8, -3, 50, "lin"]),
           cam("@bogey-0.04", [0, 1.4, 21, 74, BX, 14, 74.6, 6, 44], ["@bogey+0.35", 1.4, 22, 74.4, BX, 13, 75.6, 0, 46, "out"], ["@bogey+1.2", .8, 37, 80, .6, 10, 79.6, 0, 48, "smooth"])])
# 27  the laugh
beat("She laughed so hard, she shrank all the way back down.", TOWN, wear=NOSE, place={SIS: [0, 0, 0], ME: [3.1, .4, 12]}, sizes={SIS: BIG, ME: .62},
     do=[pose(SIS, 0, {"arms.swing": [50, 50], "arms.raise": [22, 22], "torso.pitch": -8, "head.nod": -10}, "joy"), do(SIS, "laugh", 0, until="@back"), do(ME, "hide", 0), do(ME, "show", "@shrank"),
         do(SIS, "grow", "@shrank", to=12, dur=.22), do(SIS, "grow", "@all", to=6, dur=.22), do(SIS, "grow", "@way", to=2.4, dur=.2), do(SIS, "grow", "@down-0.05", to=.8, dur=.25), pose(SIS, "@back", {"arms.swing": [66, 66], "arms.twist": [40, 40], "torso.pitch": 12}, "joy"), do(SIS, "laugh", "@down"),
         *face(ME, (0, "dizzy"), ("@down+0.45", "happy")), pose(ME, 0, {"arms.raise": [30, 30]})],
     props=[prop("bogey_splat", [3.1, .7, 1.9], scale=.36, show="@shrank", name="slime"), prop("town_rubble", [-30, -26, 0]), prop("town_rubble", [26, -34, 0])],
     cams=[cam(0, [0, 10, 40, 72, 0, 4, 80, -9, 64], ["@hard", -8, 38, 74, 0, 4, 80, 8, 60, "smooth"]),
           cam("@she#2", [0, 16, 116, 46, 0, 0, 50, 8, 60], ["@all", 10, 72, 26, 0, 0, 32, -4, 62, "smooth"], ["@back", 4, 24, 4, 1, 0, 6, 4, 62, "smooth"], ["@down+0.3", 1.5, 11.6, 2.8, 1.5, 0, 2.7, 0, 50, "out"], ["@down+1", 1.5, 11, 2.8, 1.5, 0, 2.7, 0, 49, "lin"])])
# 28 ----------------------------------------------------------------------------------------- perfect
beat("I even bought her a new cake. Everything was perfect.", TOWN, wear=NOSE, place={SIS: [-1.75, -1.2, -8], ME: [1.6, -1.0, 8]}, sizes={SIS: .8, ME: .62},
     do=[*face(SIS, (0, "shock"), ("@new", "love"), ("@perfect", "joy")), *face(ME, (0, "happy"), ("@everything", "joy")), do(SIS, "hop", "@cake"), pose(SIS, "@new", "both_arms_up"), pose(ME, 0, {"rarm.swing": 60, "larm.swing": 60}), pose(ME, "@everything", "both_arms_up"), do(SIS, "hop", "@perfect"), do(ME, "hop", "@perfect+0.1")],
     props=[prop("workbench", [0, 1.2, 0], scale=.5, name="table"), prop("cake", [0, 1.2, 1.2], name="cake", path=[[0, 0, 1.2, 0, 1.2, 0, .1], ["@bought", 0, 1.2, 0, 1.2, 0, .1], ["@bought+0.12", 0, 1.2, 30, 1.2, 0, .72], ["@bought+0.25", 0, 1.2, 50, 1.2, 0, .56], [9, 0, 1.2, 120, 1.2, 0, .56]])],
     cams=[cam(0, [0, 1.0, 12.4, 2.2, 0, 0, 2.6, -7, 52], ["@cake+0.3", -.4, 10.6, 2.4, 0, 0, 2.5, 4, 48, "out"]),
           cam("@everything", [0, 0, 13, 3.0, 0, 0, 3.0, 0, 46], ["@perfect+0.6", 0, 11, 3.0, 0, 0, 2.9, 0, 46, "lin"])])
# 29 ----------------------------------------------------------------------------------------- mum
beat("Then Mum came home,", TOWN, place={"mom": [0, 30, 180]},
     do=[do("mom", "walk", 0, to=[0, 24]), *face("mom", (0, "happy"), ("@home+0.15", "blank"))],
     cams=[cam(0, [0, -1.8, 17.4, 4.6, 0, 27, 4.4, 5, 50], ["@home+0.4", -.4, 18.4, 4.8, 0, 26, 4.8, 0, 46, "lin"])])
# 30
beat("and saw the house.", TOWN, wear=NOSE, place={"mom": [0, 38, 180], SIS: [-2.0, 12, 0], ME: [1.9, 12.4, 0]}, sizes={SIS: .8, ME: .62},
     do=[*face(SIS, (0, "joy"), ("@house+0.6", "terror")), *face(ME, (0, "happy"), ("@house+0.6", "terror")), pose(SIS, 0, "wave"), pose(SIS, "@house+0.6", {"arms.raise": [12, 12], "head.nod": -24}), pose(ME, 0, {"arms.swing": [70, 70]}), do(ME, "look", "@house+0.62", nod=-30),
         *face("mom", (0, "blank"), ("@house+0.55", "mad"), ("@house+1.0", "rage")), do("mom", "tremble", "@house+0.45", amount=1.6), pose("mom", "@house+1.0", CLAW), do("mom", "grow", "@house+0.95", to=3, dur=.25), do("mom", "grow", "@house+1.25", to=11, dur=.5)],
     props=[prop("town_house", [0, -2, 0], name="house", path=[[0, 0, -2, 0, -2.0, 7, 1, .62], [9, 0, -2, 0, -2.0, 7, 1, .62]]), prop("town_rubble", [-11, 3, 0], scale=.7), prop("town_rubble", [12, 2, 0], scale=.7), prop("town_roof", [15, 10, 2], name="roof", path=[[0, 17, 8, 40, 5, 72], [9, 17, 8, 40, 5, 72]]), prop("cake", [1.9, 13.6, 1.9], scale=.6)],
     cams=[cam(0, [0, 0, 22, 4.0, 0, 6, 3.6, 0, 50], ["@house", 0, 44, 9.6, 0, 6, 4.6, 0, 44, "slam"], ["@house+0.45", 0, 45, 9.8, 0, 6, 4.6, 0, 44, "lin"]),
           cam("@house+0.47", [0, 0, 32.4, 4.4, 0, 38, 4.9, 0, 44], ["@house+0.95", 0, 33, 4.6, 0, 38, 4.8, 0, 38, "lin"]),
           cam("@house+0.97", [0, 0, 6.6, 2.2, 0, 38, 14, 12, 80], ["@house+1.7", 0, 5.0, 1.6, 0, 38, 32, -6, 84, "slam"])])

CAST = {SIS: "zoe", ME: "ben", "ben2": "remy", "dad": "dad", "mom": "mom", "teacher": "teacher", "mayor": "mayor", **{k: k for k in ("jax", "kai", "tess", "fogg", "nora", "theo", "rosa", "dex")}}
if __name__ == "__main__":
    json.dump(dict(cast=CAST, belly=False, beats=BEATS), open(HERE + "/plan.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
    open(HERE + "/script.txt", "w", encoding="utf8").write(" ".join(b["text"] for b in BEATS) + "\n")
    print(len(BEATS), "beats")
