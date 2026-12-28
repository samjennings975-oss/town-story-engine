"""Writes plan.json for "Zero": in this town everyone is born with superpowers, except me.

    python examples/superpowers/make_plan.py bounce/clips/superpowers

Times are given as words, as in examples/donkey_ice/make_plan.py: "@fly" is the first word of the beat that starts with
"fly", "@one#2" the second "one", "@zero+0.2" a little later.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "donkey_ice"))
import make_plan as D  # noqa: E402

BEATS = D.BEATS
BEATS.clear()
shot, do, box = D.shot, D.do, D.box
STREET, HOME, HALL, PLAY, FOOD, DOC = "school_front", "driveway", "school_hall", "playground", "cafeteria", "doctor_office"
NIGHT = "night_fire"
Z = "milo"
CAPES = {Z: ["cape:#d7263d"], "mom": ["cape:#2f6fe0"], "teacher": ["cape:#f2c230"], "kai": ["cape:#d7263d"], "nora": ["cape:#ffd23f"],
         "theo": ["cape:#ff7a1a"], "zoe": ["cape:#7a3fe0"], "gran": ["cape:#d7263d"]}


def beat(text, set_, life=(0, 0), **k):
    D.beat(text, set_, **k)
    BEATS[-1]["life"] = list(life)


def prop(kind, pos, **k):
    return dict(prop=kind, pos=pos, **k)


def rock(*keys, tilt=0, turn=0, scale=1.0, **k):
    """The meteor along [time, x, y, z of its lowest point]."""
    return prop("meteor", list(keys[0][1:4]), scale=scale, path=[[t, x, y, turn, z, tilt, scale] for t, x, y, z in keys], **k)


def fly(who, *path, at=None, **k):
    return do(who, "soar", path[0][0] if at is None else at, path=[list(p) for p in path], **k)


UP = {"rarm.swing": 172, "rarm.raise": -4, "larm.swing": 0, "larm.raise": 14, "head.nod": -8}
HOLD = dict(pose=UP, face="smug", keep=True)

# 0 ------------------------------------------------------------------------------------------------ the hook
beat("In this town, everyone is born with superpowers.", STREET, wear=CAPES,
     place={"zoe": [0, 0.6, 0], "kai": [-7, -22, 0], "nora": [8, -26, 0], "theo": [0, -34, 0]},
     do=[do("zoe", "pose", 0, pose="both_arms_up", face="joy", keep=True),
         fly("kai", [0, -4.8, -3, 7.0], [0.55, -2.9, 14, 6.6]), fly("nora", [0, 6.0, -11, 8.6], [0.85, 3.0, 14, 6.4]),
         fly("theo", ["@superpowers-0.25", 9, -14, 9], ["@superpowers+0.9", -11, -3, 13]), do("kai", "face", 0, face="joy"), do("nora", "face", 0, face="grin")],
     props=[prop("car", [0, 0.4, 4.9], yaw=12, path=[[0, 0, 0.4, 70, 7.2], [0.14, 0, 0.4, 130, 8.4], [0.28, 0, 0.4, 170, 7.4], [0.42, 0, 0.4, 192, 4.7], [0.5, 0, 0.4, 192, 4.9], ["@superpowers-0.2", 0, 0.4, 192, 4.9],
                                                       ["@superpowers+0.1", 0, 0.4, 260, 9.5], ["@superpowers+0.42", 0, 0.4, 372, 4.9]]),
            prop("baby_hero", [-12, 1.0, 5], yaw=-90, path=[[0, -20, 1.5, -62, 4.6], ["@everyone+0.1", -18.4, 1.5, -62, 4.6], ["@superpowers-0.2", -11.5, 3.2, -48, 5.2],
                                                              ["@superpowers+0.3", 14, 12, -50, 8]])],
     frames=[box("hero", [0, 0, 0.4], [6.5, 5, 9.4]), box("baby lane", [-14.8, 2.2, 3.7], [4.2, 3, 4.2])],
     shots=[shot(0, "prop:hero", 0.56, 8, "ground"), shot("@everyone+0.2", "prop:baby lane", 0.62, -10), shot("@superpowers-0.25", "prop:hero", 0.62, -14, "ground")],
     sfx=[["whoosh", 0, 0.8], ["thud", 0.42, 0.7], ["whoosh", "@everyone+0.2", 0.6], ["thud", "@superpowers+0.42", 0.6], ["sparkle", "@superpowers", 0.4]],
     fx=[["dust", 0.42, {"pos": [0, 0.6, 0.1], "n": 8}], ["dust", "@superpowers+0.42", {"pos": [0, 0.6, 0.1], "n": 8}]])
# 1
beat("Except me.", STREET, life=[2, 1], wear=CAPES, place={Z: [-3.5, 1, -90]},
     do=[fly(Z, [0, -3.4, 1, 3.4], ["@me-0.05", 0.4, 1, 0], ["@me+0.4", 2.6, 1, 0], splat="@me-0.05"), do(Z, "face", 0, face="joy")],
     shots=[shot(0, Z, "medium", -52, "ground", follow=True, kick="@me")])
# 2
beat("My mom can fly.", HOME, wear=CAPES, place={"mom": [0, -5, 0], Z: [3.4, -1.0, 14]},
     do=[fly("mom", [0, 0, -5, 1.5], [0.4, -0.6, -3.6, 7.5], ["@fly+0.5", -3.5, 5, 13]), do("mom", "face", 0, face="joy"), do(Z, "look", 0, nod=-24, turn=14),
         do(Z, "wave", 0.15)],
     frames=[box("both", [0.8, -2, 0], [7.6, 5, 12.5])],
     shots=[shot(0, "prop:both", 0.72, 4, "ground"), shot("@can+0.05", "mom", "medium", -10, "ground", follow=True)])
# 3
beat("My teacher lifts school buses.", STREET, life=[3, 1], place={"teacher": [0, -0.5, 0]},
     do=[do("teacher", "pose", 0, pose="both_arms_up", face="smug", keep=True), do("teacher", "face", "@buses", face="joy")],
     props=[prop("bus", [0, -17.5, 4.7], yaw=90, name="buses", path=[[0, 0, -17.5, 90, 4.5], ["@lifts", 0, -17.5, 90, 4.6], ["@lifts+0.2", 0, -17.5, 90, 5.4],
                                                                      ["@school+0.1", 0, -17.5, 90, 4.6], ["@buses", 0, -17.5, 90, 5.5], ["@buses+0.3", 0, -17.5, 90, 4.6]])],
     frames=[box("lift", [0, 0, 0], [8.8, 3, 14.5]), box("side", [0.4, -4, 0], [9, 9, 14])],
     shots=[shot(0, "prop:lift", 0.8, 0, "ground"), shot("@school-0.1", "prop:side", 0.62, -48, "ground")],
     sfx=[["metal_heavy", "@lifts", 0.35], ["metal_heavy", "@buses", 0.35]])
# 4
beat("Even my grandma runs faster than a car.", STREET, life=[0, 1], place={"gran": [-20, 0.8, -90]},
     do=[do("gran", "run", 0, to=[30, 0.8], plow=True), do("gran", "face", 0, face="joy")],
     props=[prop("car", [-10, -8.5, 0.1], yaw=-90, path=[[0, -13, -8.5, -90], [2.2, 14, -8.5, -90]])],
     shots=[shot(0, "gran", "medium", -52, "ground", follow=0.5), shot("@faster-0.05", "gran", 0.33, -30, "chest", follow=0.5)],
     sfx=[["whoosh", 0, 0.6], ["whoosh", "@faster", 0.7]])
# 5
beat("When I was born, the doctor's power machine gave me a zero.", DOC, not_shown={"gave": "the machine shows it a zero"}, place={"mom": [-6.6, -1.8, -28], "doctor": [4.6, -1.6, 24]},
     do=[do("mom", "face", 0, face="love"), do("mom", "look", 0, nod=14, turn=0), do("doctor", "face", 0, face="happy"), do("doctor", "look", "@power", turn=30),
         do("doctor", "pose", "@zero+0.12", pose="shrug", face="worried", keep=True), do("mom", "shock", "@zero+0.12")],
     props=[prop("workbench", [-3.6, 0.2, 0], name="table", yaw=0, scale=0.86), prop("baby", [-3.4, 0.3, 2.06], yaw=-14),
            prop("power_machine", [1.0, -0.4, 0], name="power machine", hide="@zero-0.05"),
            prop("power_machine_zero", [1.0, -0.4, 0], name="zero", show="@zero-0.05")],
     frames=[box("cot", [-4.4, -0.2, 1.4], [5.6, 2, 4.6]), box("dial", [0.2, 0, 2.2], [6.4, 2, 4.6]), box("all", [-0.6, -1, 0], [11.5, 3, 7])],
     shots=[shot(0, "prop:cot", 0.66, -10), shot("@doctor's-0.05", "prop:all", 0.37, 6), shot("@gave-0.05", "prop:dial", 0.62, 8, punch="@zero"),
            shot("@zero+0.3", "doctor", "close", 22)],
     sfx=[["ui_glitch", "@power", 0.4], ["ui_glitch", "@machine", 0.4], ["ui_error", "@zero", 0.7]])
# 6
beat("So at school, they called me Zero.", HALL, life=[1, 1],
     place={Z: [0, 1.6, 0], "jax": [-3.6, -0.8, -34], "tess": [3.6, -0.8, 34], "ben": [0.4, -3.0, 0]},
     do=[do(Z, "face", 0, face="sad"), do(Z, "look", 0, nod=10), do("jax", "point", "@they", xy=[0, 1.6], face="grin"), do("jax", "laugh", "@called"),
         do("tess", "point", "@called", xy=[0, 1.6], face="joy"), do("tess", "laugh", "@called+0.2"), do("ben", "face", 0, face="joy"), do("ben", "laugh", 0),
         do(Z, "pose", "@zero", pose="hands_on_face", face="cry", keep=True)],
     signs=[dict(text="ZERO", pos=[0, 1.2, 7.0], show="@zero", size=1.5, color="#ff5d5d", sfx="ui_drop")],
     frames=[box("gang", [0, -0.2, 0], [9.0, 4, 8])],
     shots=[shot(0, "prop:gang", 0.46, 0), shot("@called-0.05", "jax", "close", 8), shot("@me", "prop:gang", 0.62, 0, punch="@zero")])
# 7
beat("They picked me last for everything.", PLAY, look="day",
     place={Z: [0, 1.6, 0], "theo": [-3.6, 0.2, 0], "nora": [3.8, -0.2, 0], "kai": [-6.4, -0.8, -8], "lily": [6.4, -0.8, 8]},
     do=[do(k, "face", 0, face="joy") for k in ("theo", "nora", "kai", "lily")]
     + [fly("kai", ["@picked-0.1", -6.4, -0.8, 0], ["@picked+0.5", -7.6, -1.5, 18], style="push", yaw=0), fly("lily", ["@me-0.1", 6.4, -0.8, 0], ["@me+0.5", 7.6, -1.5, 18], style="push", yaw=0),
        fly("theo", ["@me+0.08", -3.6, 0.2, 0], ["@me+0.68", -4.2, -0.4, 18], style="push", yaw=0), fly("nora", ["@last+0.05", 3.8, -0.2, 0], ["@last+0.65", 4.2, -0.4, 18], style="push", yaw=0),
        do(Z, "face", 0, face="happy"), do(Z, "wave", 0.05), do(Z, "look", "@last", turn=20, nod=-16), do(Z, "face", "@last", face="worried"),
        do(Z, "pose", "@everything", pose={"arms.swing": [6, 6], "head.nod": 22, "torso.pitch": 10}, face="sad", keep=True)],
     props=[prop("soccer_ball", [1.8, 3.0, 0], name="ball")],
     frames=[box("team", [0, 0.6, 0], [10.4, 3, 8.5])],
     shots=[shot(0, "prop:team", 0.44, 0), shot("@everything-0.12", Z, "medium", 10)])
# 8
beat("Jax even floated my lunch away.", FOOD, place={"jax": [-3.6, -0.6, -42], Z: [2.2, 0.8, 26]},
     do=[do("jax", "pose", 0, pose={"rarm.swing": 118, "rarm.twist": -10, "larm.raise": 20, "head.nod": -8}, face="evil", keep=True),
         do(Z, "pose", 0, pose="hold_forward", face="shock", keep=True), do(Z, "pose", "@floated+0.1", pose="both_arms_up", face="shock", keep=True),
         do(Z, "jump", "@away-0.1", height=2.2)],
     props=[prop("tray", [1.4, 2.6, 3.2], name="lunch", scale=1.35, yaw=20, path=[[0, 1.3, 2.6, 20, 3.2], ["@floated-0.1", 1.3, 2.6, 20, 3.4], ["@floated+0.3", 0.8, 2.0, 50, 6.2],
                                                           ["@lunch+0.1", 0.2, 1.4, 90, 6.9], ["@away+0.35", -1.8, 0.6, 170, 8.2]])],
     frames=[box("steal", [-0.6, 0.4, 0], [8.0, 3, 9.6])],
     shots=[shot(0, "prop:steal", 0.62, 0), shot("@even+0.1", "jax", "close", -34), shot("@lunch-0.15", "prop:steal", 0.6, 2, "ground")],
     fx=[["sparkle", "@floated", {"pos": [0.9, 2.2, 6], "n": 5, "area": 1.4}], ["sparkle", "@away", {"pos": [-1, 1, 8], "n": 4, "area": 1.2}]],
     sfx=[["rise", "@floated-0.1", 0.6]])

# ------------------------------------------------------------------------------------------------ the meteor
SKY = box("sky", [0, -34, 0], [26, 4, 44])
# 9
beat("Then one night, a giant meteor came straight for our town.", STREET, look=NIGHT, place={Z: [0, 1.0, 8], "mom": [-3.4, 0.2, -6], "ben": [4.2, -0.8, 12]},
     do=[do(Z, "look", 0, nod=-26), do("mom", "look", 0.15, nod=-26), do("ben", "look", 0.1, nod=-26), do(Z, "face", 0, face="shock"), do("mom", "face", 0, face="worried"),
         do("ben", "shock", 0.3), do("mom", "run", "@straight-0.2", to=[-24, 0.6]), do("ben", "run", "@straight-0.1", to=[26, 0.4]), do("ben", "face", "@straight", face="scream"),
         do(Z, "pose", "@straight", pose="hands_on_head", face="terror", keep=True)],
     props=[rock([0, 26, -230, 150], ["@giant-0.1", 20, -170, 92], ["@our+0.7", 1, -58, 40], tilt=30, turn=10, scale=1.7)],
     frames=[SKY, box("street", [0, 1, -2], [8, 3, 15])],
     shots=[shot(0, [Z, "mom", "ben"], 0.4, 0), shot("@giant-0.1", "prop:sky", 0.8, 0, "ground"), shot("@straight-0.1", "prop:street", 0.8, 0, "ground")],
     sfx=[["rise", "@giant-0.2", 0.6], ["whoosh", "@giant", 0.8], ["whoosh", "@straight", 0.7]])
# 10
beat("Everyone flew up to stop it.", STREET, look=NIGHT, wear=CAPES,
     place={"mom": [-3.2, 0, 0], "teacher": [3.2, 0, 0], "kai": [-6.5, -2.5, 0], "zoe": [6.5, -2.5, 0], "theo": [0, -3.0, 0]},
     do=[do(k, "face", 0, face="angry") for k in ("mom", "teacher", "kai", "zoe", "theo")]
     + [fly("mom", [0.12, -3.2, 0, 0], [0.55, -3, -3, 13], ["@it+0.5", -2, -44, 36]), fly("teacher", [0.26, 3.2, 0, 0], [0.7, 3, -3, 13], ["@it+0.5", 5, -44, 35]),
        fly("kai", [0.36, -6.5, -2.5, 0], [0.85, -7, -6, 14], ["@it+0.5", -8, -46, 30]), fly("zoe", [0.46, 6.5, -2.5, 0], [0.95, 8, -6, 14], ["@it+0.5", 10, -46, 29]),
        fly("theo", [0.05, 0, -3, 0], [0.5, 0, -6, 15], ["@it+0.5", 1, -48, 29])],
     props=[rock([0, 2, -96, 58], ["@it+0.6", 1, -72, 44], tilt=30, turn=5, scale=1.7)],
     frames=[SKY, box("team", [0, -1, 0], [11.5, 3, 10])],
     shots=[shot(0, "prop:team", 0.62, 0, "ground"), shot("@up", "prop:sky", 0.8, 0, "ground")],
     sfx=[["whoosh", 0.1, 0.7], ["whoosh", 0.4, 0.7], ["whoosh", "@up", 0.7]])
# 11
beat("My mom pushed.", STREET, look=NIGHT, wear=CAPES, place={"mom": [0, -8, 0]},
     do=[fly("mom", [0, 0, -8.6, 42.3], [1.1, 0, -8.6, 38.3], style="push", yaw=0), do("mom", "face", 0, face="pain")],
     props=[rock([0, 0, -14, 46.4], [1.1, 0, -14, 42.4])],
     shots=[shot(0, "mom", 0.36, 14, "ground", follow=True)], sfx=[["hit_soft", 0.02, 0.8]], fx=[["impact", 0.05, {"pos": [0, -7.6, 47.4], "radius": 2.0}]])
# 12
beat("My teacher punched.", STREET, look=NIGHT, wear=CAPES, place={"teacher": [-13, -11.6, -56]},
     do=[fly("teacher", [0, -15, -10.5, 47], ["@punched-0.02", -10.4, -11.4, 46.4], ["@punched+0.5", -10.6, -11.4, 44.8], style="stand", yaw=-52),
         do("teacher", "pose", 0, pose={"rarm.swing": -40, "larm.swing": 60, "torso.twist": 22}, face="angry"),
         do("teacher", "pose", "@punched-0.1", pose={"rarm.swing": 96, "larm.swing": -30, "torso.twist": -6}, face="scream", keep=True)],
     props=[rock([0, 0, -13, 41], [1.2, 0, -13, 38.6])],
     frames=[box("fight", [-7.4, -11, 43.4], [10.5, 4, 11])],
     shots=[shot(0, "prop:fight", 0.6, 4, 44, kick="@punched")],
     sfx=[["whoosh", 0.1, 0.6], ["punch", "@punched", 1.0]], fx=[["impact", "@punched", {"pos": [-8.6, -9.8, 50.2], "radius": 2.6, "frames": 4, "n": 10}],
                                                                   ["dust", "@punched", {"pos": [-8.6, -9.8, 50.0], "n": 7, "size": 0.4}]])
# 13
beat("It didn't even slow down.", STREET, look=NIGHT, wear=CAPES, place={"mom": [-3, -8, 0], "teacher": [3, -8, 0]},
     do=[fly("mom", [0, -3, -7.6, 29.8], [1.4, -3, -7.6, 10.5], style="push", yaw=0), fly("teacher", [0, 3, -7.6, 29.8], [1.4, 3, -7.6, 10.5], style="push", yaw=0),
         do("mom", "face", 0, face="terror"), do("teacher", "face", 0, face="scream")],
     props=[rock([0, 0, -14, 34], [1.4, 0, -14, 14.7])],
     frames=[box("fall", [0, -9, 0], [19, 4, 44])],
     shots=[shot(0, "prop:fall", 0.78, 0, "ground"), shot("@slow-0.1", ["mom", "teacher"], "wide", 0, "ground", follow=True)],
     sfx=[["whoosh", 0, 0.8], ["whoosh", "@slow", 0.8]])
# 14
beat("One by one, they fell out of the sky.", STREET, look=NIGHT, wear=CAPES,
     place={"kai": [-4.7, -2.2, -4], "zoe": [4.7, -3.0, 4], "theo": [0.0, -6.8, 0], "teacher": [0.2, 0.2, 0]},
     do=[do("kai", "drop", "@one+0.08", height=24, time=0.6, face="scream"), do("zoe", "drop", "@one#2+0.08", height=24, time=0.6, face="scream"),
         do("teacher", "drop", "@fell", height=26, time=0.6, face="dizzy"), do("theo", "drop", "@sky", height=26, time=0.6, face="scream")],
     props=[rock([0, 4, -84, 46], [2.0, 2, -70, 36], tilt=30, turn=5, scale=1.5)],
     frames=[box("pile", [0, -1, 0], [10.6, 6, 10])],
     shots=[shot(0, "prop:pile", 0.46, 0, "chest", kick="@one+0.1"), shot("@they", "prop:pile", 0.7, -16, "high", kick="@fell")],
     sfx=[["whoosh", 0, 0.6], ["whoosh", "@they", 0.6]])
# 15
beat("Even my mom.", STREET, look=NIGHT, wear=CAPES, place={"mom": [-1.8, -3.0, 0], Z: [3.0, 0.2, 40]},
     do=[do(Z, "face", 0, face="worried"), do("mom", "drop", "@my", height=24, time=0.4, face="dizzy"), do(Z, "shock", "@my+0.05"), do(Z, "pose", "@mom+0.1", pose={"head.nod": 8, "arms.raise": [16, 16]}, face="teary", keep=True)],
     props=[rock([0, 4, -76, 42], [1.4, 3, -66, 34], tilt=30, turn=5, scale=1.5)],
     frames=[box("both", [0.2, -0.4, 0], [8.6, 4, 7.4])],
     shots=[shot(0, "prop:both", 0.48, 0, kick="@my"), shot("@mom+0.12", Z, "close", 30)])
# 16
beat("So the kid with no powers ran straight at it.", STREET, look=NIGHT, wear=CAPES, place={Z: [-20, 1.6, -90], "kai": [-6, -2.6, 0], "zoe": [7, -2.9, 0]},
     lying={"kai": [-6, -2.6, 70], "zoe": [7, -2.9, 110]},
     do=[do(Z, "face", 0, face="angry"), do(Z, "run", 0.1, to=[34, 1.6]), do("kai", "face", 0, face="dizzy"), do("zoe", "face", 0, face="dizzy")],
     props=[rock([0, 60, -46, 60], [2.2, 27, -14, 17], tilt=26, turn=-60, scale=1.3)],
     frames=[box("charge", [14, -3, -5], [16, 6, 31])],
     shots=[shot(0, Z, "close", -56, follow=0.5), shot("@with", Z, "medium", -48, "ground", follow=0.5), shot("@ran", "prop:charge", 0.75, -8, "ground")],
     sfx=[["whoosh", "@ran", 0.6], ["rise", "@ran", 0.5]])
# 17
beat("I put up one hand.", STREET, look=NIGHT, wear=CAPES, place={Z: [0, 1.0, 0]},
     do=[do(Z, "face", 0, face="angry"), do(Z, "look", 0, nod=-14), do(Z, "pose", "@one-0.05", pose=UP, face="angry", keep=True)],
     props=[rock([0, 1.2, -10, 30], [1.2, 1.2, -1.2, 13.5])],
     frames=[box("stand", [0.8, 0, -3.4], [9, 3, 20]), box("hand", [0.6, 1, 1.4], [6, 2, 5.2])],
     shots=[shot(0, "prop:stand", 0.8, 0, "ground"), shot("@one-0.08", "prop:hand", 0.7, 6, "ground")], sfx=[["whoosh", 0, 0.8]])
# 18
beat("And the meteor stopped.", STREET, look=NIGHT, wear=CAPES, place={Z: [0, 1.0, 0]},
     do=[do(Z, "pose", 0, pose=UP, face="pain", keep=True), do(Z, "face", "@stopped+0.35", face="shock")],
     props=[rock([0, 1.2, -1.2, 13.5], ["@stopped-0.05", 1.2, -1.2, 5.7], ["@stopped+0.05", 1.2, -1.2, 5.5], ["@stopped+0.2", 1.2, -1.2, 5.9]),
            prop("force_shield", [1.5, 1.0, 5.35], show="@stopped-0.05")],
     frames=[box("stand", [0.8, 0, -3.4], [12, 3, 22]), box("hand", [0.6, 1, 1.6], [6, 2, 5])],
     shots=[shot(0, "prop:stand", 0.75, 0, "ground", kick="@stopped"), shot("@stopped+0.38", "prop:hand", 0.7, -14, "ground")],
     sfx=[["thud", "@stopped-0.05", 1.0], ["metal_heavy", "@stopped-0.05", 0.8], ["punch", "@stopped-0.05", 0.9]],
     fx=[["dust", "@stopped-0.05", {"pos": [0, 1, 0.1], "n": 14, "spread": 6.5, "size": 0.9, "dur": 0.7}], ["impact", "@stopped-0.05", {"pos": [1.4, 1.6, 5.4], "radius": 3.4, "frames": 4, "n": 12}],
         ["flash", "@stopped-0.05", {"color": "#fff1c0", "half": 1.5, "peak": 0.6, "frames": 5}]])
# 19
beat("The whole town went silent.", STREET, look=NIGHT, wear={k: CAPES[k] for k in (Z, "mom", "teacher")},
     place={Z: [0, 1.0, 0], "mom": [-17, 0.6, -8], "teacher": [-13.2, 0.2, 4], "jax": [-20.8, 0.2, -10], "gran": [-15.1, -3.6, 0], "ben": [-18.9, -3.6, -4]},
     do=[do(Z, "pose", 0, keep=True, pose=UP, face="shock")] + [do(k, "face", 0, face="shock") for k in ("mom", "teacher", "jax", "gran", "ben")]
     + [do("mom", "pose", 0.2, pose="hands_on_head", face="shock", keep=True), do("jax", "look", 0.1, nod=-10), do(Z, "look", "@silent", turn=-26), do(Z, "face", "@silent", face="worried")],
     props=[rock([0, 1.2, -1.2, 5.9], [0.7, 1.2, -1.2, 6.05], [1.6, 1.2, -1.2, 5.9]), prop("force_shield", [1.5, 1.0, 5.35])],
     frames=[box("stand", [0.8, 0, -3.4], [14, 3, 22])],
     shots=[shot(0, ["mom", "teacher", "jax"], 0.42, 0), shot("@went", "prop:stand", 0.72, 10, "ground")])
# 20
MACH = dict(offset=[-3.6, -1.1])
beat("The doctor ran over with his old machine.", STREET, not_shown={"doctor": "he is there himself, out in the street"}, look=NIGHT, wear={Z: CAPES[Z]}, place={Z: [0, 1.0, -6], "doctor": [27, 0.9, 90]},
     do=[do(Z, "pose", 0, **HOLD), do(Z, "look", 0.3, turn=-30), do(Z, "face", 0, face="sus"), do("doctor", "run", 0, to=[8.2, 0.9], stop=True), do("doctor", "face", 0, face="shock"),
         do("doctor", "turn", "@machine", yaw=26), do("doctor", "face", "@machine", face="joy")],
     props=[rock([0, 1.2, -1.2, 5.9], [2, 1.2, -1.2, 6.0]), prop("force_shield", [1.5, 1.0, 5.35]),
            {"prop": "power_machine_zero", "name": "old machine", "pos": [23.4, 1.5, 0.16], "with": "doctor", **MACH}],
     frames=[box("meet", [4.2, 0.6, 0], [11.4, 3, 14])],
     shots=[shot(0, "doctor", 0.42, 40, follow=0.5), shot("@with", "prop:meet", 0.66, 0)], sfx=[["metal", 0.2, 0.3], ["metal", 0.6, 0.3], ["ui_glitch", "@machine", 0.4]])
# 21
NEAR = dict(props=[rock([0, 1.2, -1.2, 5.9], [2, 1.2, -1.2, 6.0]), prop("force_shield", [1.5, 1.0, 5.35]), prop("power_machine_zero", [4.6, -0.2, 0.16], name="screen")],
            wear={Z: CAPES[Z]}, look=NIGHT)
beat("\"The screen is too small,\" he said.", STREET, place={Z: [0, 1.0, -10], "doctor": [8.2, 0.9, 36]},
     do=[do(Z, "pose", 0, **HOLD), do(Z, "face", 0, face="sus"), do(Z, "look", 0, turn=-28), do("doctor", "point", 0.05, xy=[4.6, 1.8], face="talk"), do("doctor", "face", "@small", face="grin"),
         do("doctor", "nod", "@he")],
     frames=[box("dial", [4.6, -0.2, 3.2], [4.4, 1, 3.4])], shots=[shot(0, "prop:dial", 0.55, -6), shot("@too", "doctor", "medium", 22)], **NEAR)
# 22
beat("\"It only showed the last number.\"", STREET, place={Z: [0, 1.0, -10], "doctor": [8.2, 0.9, 30]},
     do=[do(Z, "pose", 0, **HOLD), do(Z, "face", 0, face="sus"), do(Z, "face", "@last", face="shock"), do(Z, "look", 0, turn=-24), do("doctor", "face", 0, face="talk"),
         do("doctor", "pose", "@last-0.1", pose="both_arms_up", face="joy", keep=True)],
     frames=[box("pair", [6.4, 1.2, 0], [7.4, 2, 7.2])], shots=[shot(0, "prop:pair", 0.6, 4), shot("@last-0.05", Z, "close", -8)], **NEAR)
# 23
beat("I wasn't a zero.", STREET, look=NIGHT, place={"doctor": [8.6, 0.0, 40]}, do=[do("doctor", "face", 0, face="shock")],
     props=[prop("power_machine_zero", [4.6, 1.5, 0.16], name="zero", path=[[k * 0.045, 4.6 + (0.09 if k % 2 else -0.09) * min(1, k / 8), 1.5, (k % 3 - 1) * 1.5, 0.16] for k in range(28)])],
     frames=[box("dial", [4.6, 1.5, 3.3], [4.0, 1, 3.0])], shots=[shot(0, "prop:dial", 0.5, 0, amount=0.5)],
     sfx=[["ui_glitch", 0.05, 0.5], ["ui_glitch", 0.4, 0.6], ["rise", 0.3, 0.7]])

# 24
beat("I was a billion.", STREET, look=NIGHT, wear={Z: ["cape:#ffc531"]}, place={Z: [0, 1.0, 0]},
     do=[do(Z, "pose", 0, **HOLD), do(Z, "face", 0, face="shock"), do(Z, "face", "@billion+0.4", face="smug")],
     props=[prop("power_machine_billion", [-16, 0.5, 0.16], name="billion", path=[[0, -16, 0.5, 0, 0.16, 0, 0.7], [0.12, -16, 0.5, 0, 0.16, 0, 1.12], [0.24, -16, 0.5, 0, 0.16, 0, 1.0]]),
            rock([0, 1.2, -1.2, 5.9], [2, 1.2, -1.2, 6.3]), prop("force_shield", [1.5, 1.0, 5.35]), prop("power_aura", [0, 1.0, 0.1], show="@billion+0.3")],
     frames=[box("digits", [-16, 0.5, 1.4], [8.6, 1, 7]), box("hero", [0.6, 1, -0.6], [8.4, 3, 9.4])],
     shots=[shot(0, "prop:digits", 0.42, 0, "ground"), shot("@billion+0.3", "prop:hero", 0.72, 0, "ground", punch="@billion+0.4")],
     sfx=[["ui_maximize", 0, 0.8], ["ding", 0.1, 0.8], ["sparkle", "@billion", 0.8], ["rise", "@billion+0.2", 0.7]],
     fx=[["sparkle", "@billion+0.35", {"pos": [-2.6, 0, 6.6], "n": 6, "area": 2.0, "size": 0.6}]])
# 25
beat("So I threw the meteor back into space.", STREET, look=NIGHT, wear={Z: ["cape:#ffc531"]}, place={Z: [0, 1.0, 0]},
     do=[do(Z, "pose", 0, pose={"rarm.swing": 172, "torso.pitch": 10, "head.nod": -14, "larm.raise": 24}, face="angry", keep=True),
         do(Z, "pose", "@threw", pose={"rarm.swing": 178, "larm.raise": 40, "torso.pitch": -8, "head.nod": -20}, face="scream", keep=True), do(Z, "jump", "@threw-0.12", height=2.5)],
     props=[rock([0, 1.2, -1.2, 5.9], ["@threw-0.05", 1.2, -1.2, 5.3], ["@threw+0.12", 1.2, -4, 24], ["@meteor+0.3", 2, -60, 62], ["@space+0.1", -4, -420, 300], hide="@space+0.2"),
            prop("force_shield", [1.5, 1.0, 5.35], hide="@threw+0.08"), prop("power_aura", [0, 1.0, 0.1])],
     frames=[SKY, box("throw", [0.6, 0, -3.4], [10, 3, 21])],
     shots=[shot(0, "prop:throw", 0.75, 0, "ground", kick="@threw"), shot("@meteor", "prop:sky", 0.8, 0, "ground")],
     sfx=[["whoosh", "@threw", 1.0], ["punch", "@threw", 0.8], ["whoosh", "@back", 0.6], ["ding", "@space+0.12", 0.9]],
     fx=[["dust", "@threw", {"pos": [0, 1, 0.1], "n": 14, "spread": 6, "size": 0.9}], ["sparkle", "@space+0.1", {"pos": [-3.2, -330, 240], "n": 1, "size": 26, "hold": 6}]])
# 26
TEAM = {"theo": [-4.0, 0.8, -40], "nora": [4.0, 0.8, 40], "kai": [-6.4, -3.4, -30], "lily": [6.4, -3.4, 30], "tess": [-2.4, -5.4, -8], "ben": [2.4, -5.4, 8]}
beat("Now I get picked first for everything.", PLAY, look="day", wear={Z: ["cape:#ffc531"]}, place={Z: [0, 1.4, 0], **TEAM},
     do=[do(Z, "fly", 0, h=4.6, dur=0.5), do(Z, "pose", 0, pose="hips", face="smug", keep=True), do(Z, "face", "@first", face="joy")]
     + [do(k, "point", 0.05 + 0.08 * i, xy=[0, 1.4], face="joy") for i, k in enumerate(TEAM)] + [do(k, "hop", "@first+%.2f" % (0.05 * i)) for i, k in enumerate(TEAM)],
     props=[prop("soccer_ball", [2.0, 3.4, 0], name="ball")], frames=[box("team", [0, 0, 0], [11, 4, 12])],
     shots=[shot(0, "prop:team", 0.58, 0), shot("@for-0.1", Z, "medium", 0, "ground")], sfx=[["ui_confirm", "@first", 0.5]])
# 27
beat("And Jax carries my lunch.", FOOD, wear={Z: ["cape:#ffc531"]}, place={"jax": [-3.0, 0.4, -10], Z: [2.6, 0.0, 14]},
     do=[do(Z, "pose", 0, pose="arms_crossed", face="smug", keep=True), do(Z, "fly", 0, h=1.0, dur=0.2), do("jax", "pose", 0, pose="hold_forward", face="sad", keep=True), do("jax", "face", "@lunch", face="cry"),
         do(Z, "nod", "@lunch")],
     props=[prop("tray", [-3.2, 2.1, 3.1], name="lunch", scale=1.35)],
     frames=[box("pair", [-0.3, 0.6, 0], [8.2, 3, 7.6])],
     shots=[shot(0, "prop:pair", 0.46, 0), shot("@my-0.05", "jax", "close", -4)], sfx=[["boing", "@lunch+0.1", 0.4]])

plan = dict(cast={Z: "milo", "mom": "mom", "teacher": "teacher", "gran": "grandma", "doctor": "doctor", **{k: k for k in ("jax", "tess", "ben", "kai", "nora", "theo", "zoe", "lily")}}, beats=BEATS)
for k in (17, 18, 21, 23, 24):     # words lower down: his face or the screen is in the middle
    BEATS[k]["caption_y"] = 0.8
if __name__ == "__main__":
    json.dump(plan, open(sys.argv[1] + "/plan.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
    print(len(BEATS), "beats")
