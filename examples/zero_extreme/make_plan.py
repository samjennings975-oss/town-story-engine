"""The "extreme" style sample: the "Zero" story told in 20 seconds. Writes plan.json (see story.py for "cams").

    python examples/zero_extreme/make_plan.py bounce/clips/zero_extreme
"""
import importlib.util
import json
import os
import sys

_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "superpowers", "make_plan.py")
_spec = importlib.util.spec_from_file_location("superpowers_plan", _f)
Z = importlib.util.module_from_spec(_spec)
sys.path.insert(0, os.path.join(os.path.dirname(_f), "..", "donkey_ice"))
_spec.loader.exec_module(Z)

BEATS = Z.BEATS
BEATS.clear()
beat, do, prop, rock, fly = Z.beat, Z.do, Z.prop, Z.rock, Z.fly
CAPES, NIGHT, STREET, UP = Z.CAPES, Z.NIGHT, Z.STREET, Z.UP
ME = Z.Z


def cam(at, *keys, on=None):
    return dict(at=at, on=on, keys=[list(k) for k in keys])


TERROR = [do(ME, "face", 0, face="terror"), do(ME, "pose", 0, pose={"arms.swing": [20, 20], "arms.raise": [62, 62], "head.nod": -14}, face="terror", keep=True)]

# 0  the meteor is already coming down on frame 1
beat("I have three seconds to live.", STREET, look=NIGHT, wear=CAPES, place={ME: [0, 1, 0]}, do=TERROR + [do(ME, "look", "@to-0.1", nod=-58)],
     props=[rock([0, -1.5, -34, 17], [1.0, -0.5, -31, 10], tilt=24, scale=2.0, hide="@to")],
     cams=[cam(0, [0, 1.6, 8.6, 0.7, -0.4, -6, 8.5, -12, 92], [0.62, 1.2, 6.6, 0.6, -0.3, -6, 8.0, -4, 96, "out"]),
           cam("@three+0.12", [0, 0.5, 6.8, 5.0, 0, 1, 4.6, 7, 46], ["@seconds+0.3", 0.2, 5.2, 4.8, 0, 1, 4.6, 12, 44, "slam"]),
           cam("@to", [0, 0, 16, 46, 0, 1, 3, 40, 70], ["@live+0.55", 0, 4.6, 8.6, 0, 1, 4.4, -8, 62, "in"])])
# 1
beat("In this town, everyone is born with a superpower.", STREET, wear=CAPES,
     place={"mom": [0, -50, 0], "zoe": [0, 0, 0], "kai": [-6, -8, 0], "nora": [6, -10, 0], "theo": [2, -14, 0]},
     do=[fly("mom", [0, -13.6, -20, 13], [0.62, -11.4, 5.4, 3.4], [1.0, -8, 40, 6]), do("mom", "face", 0, face="joy"),
         do("zoe", "pose", 0, pose="both_arms_up", face="joy", keep=True),
         fly("kai", ["@born", -5, -6, 0], ["@with", -4, -2, 9], ["@superpower+0.1", -1.6, 4, 30]), fly("nora", ["@is", 7, -9, 0], ["@with+0.1", 5, -3, 10], ["@superpower+0.2", 2.2, 3, 30]),
         fly("theo", ["@with", 1, -14, 0], ["@superpower-0.1", 1, -7, 11], ["@superpower+0.4", 0.4, 4, 32])],
     props=[prop("car", [0, 0.4, 4.9], yaw=30, path=[[0, 0, 0.4, 30, 4.9], ["@everyone-0.05", 0, 0.4, 30, 4.7], ["@everyone+0.2", 0, 0.4, 150, 12, 160], ["@is+0.05", 0, 0.4, 300, 13, 300], ["@born+0.1", 0, 0.4, 390, 4.9, 360], [9, 0, 0.4, 390, 4.9, 360]])],
     cams=[cam(0, [0, -11, 11, 1.6, -13, -20, 10.5, 12, 80], [0.75, -11, 9.6, 1.8, -12.2, -8, 6.0, -14, 90, "in"]),
           cam("@everyone-0.12", [0, 5.5, 8.5, 0.6, 0, 0, 6.2, -14, 82], ["@with-0.06", -3.6, 7.2, 0.6, 0, 0, 6.6, 9, 86, "out"]),
           cam("@with-0.05", [0, 0, 6.5, 31, 0, -4, 2, 0, 74], ["@superpower+0.6", 0, 5.5, 35, 0, -4, 2, 34, 80, "lin"])])
# 2  the bus comes through the screen
beat("My teacher throws buses.", STREET, wear=CAPES, place={"teacher": [0, -5, 0]},
     do=[do("teacher", "pose", 0, pose="both_arms_up", face="angry", keep=True),
         do("teacher", "pose", "@throws+0.1", pose={"arms.swing": [84, 84], "torso.pitch": 26, "head.nod": -20}, face="scream", keep=True)],
     props=[prop("bus", [0, -5, 4.8], yaw=90, name="buses", path=[[0, 0, -5, 4, 4.7], ["@throws-0.05", 0, -6, -4, 5.6], ["@throws+0.12", 0, -4, 10, 7.4, -8], ["@buses", 1, 6.0, 35, 8.4, -40], ["@buses+0.25", 2, 15, 70, 5.5, -90], ["@buses+0.32", 2, 19, 80, 4.6, -110]])],
     cams=[cam(0, [0, -7, 17, 3.4, 0, -5, 6.4, -12, 76], ["@throws", 1.0, 18.5, 3.2, 0, -5, 6.4, 5, 70, "out"], ["@buses+0.3", 1.6, 21, 4.0, 0.8, -3, 6.4, 14, 88, "in"])])
# 3
beat("My gran breaks the sound barrier.", STREET, life=[0, 1], wear=CAPES, place={"gran": [-34, 0.8, -90]},
     do=[do("gran", "run", 0, to=[60, 0.8], plow=True), do("gran", "face", 0, face="joy")],
     props=[prop("car", [-14, -5.2, 0.1], yaw=-90, path=[[0, -26, -5.2, -90, 0.1], [0.9, -16, -5.2, -90, 0.1], [1.05, -13, -6.0, -60, 5, 60], [1.4, -9, -9, 60, 11, 260], [1.9, -5, -15, 200, 0.4, 540], [9, -5, -15, 200, 0.4, 540]], name="car")],
     cams=[cam(0, [0, 7.4, 1.6, 1.0, 0, 0, 3.5, 12, 84], ["@breaks-0.05", 5.2, 1.0, 1.5, 0, 0, 3.8, -6, 78, "out"], on="gran"),
           cam("@breaks-0.04", [0, 1.5, 9.5, 1.2, 0, -1, 3.2, -10, 74], ["@sound+0.1", -1.0, 7.5, 1.4, 0, -1, 3.4, 6, 70, "out"], ["@barrier", -5.5, 6.5, 1.6, 0.6, -1, 3.4, 13, 92, "in"], ["@barrier+0.9", -9, 5.5, 2.2, 2, -1, 3.4, 8, 98, "out"], on="gran")])
# 4  everything stops
beat("Me? I scored zero.", STREET, place={ME: [-1.6, 1, 0]},
     do=[do(ME, "face", 0, face="neutral"), do(ME, "face", "@zero", face="worried"), do(ME, "look", "@scored", turn=-28, nod=6), do(ME, "look", "@zero+0.3", turn=0, nod=4)],
     props=[prop("power_machine_zero", [3.2, -0.2, 0.1], yaw=6, name="zero")],
     cams=[cam(0, [0, 0.7, 19, 3.6, 0.8, 0, 3.6, 0, 50], [3, 0.7, 18.2, 3.6, 0.8, 0, 3.6, 0, 50, "lin"]),
           cam("@zero-0.02", [0, 3.2, 8.2, 3.5, 3.2, 0, 3.4, -5, 48], ["@zero+0.2", 3.2, 5.6, 3.4, 3.2, 0, 3.4, 4, 48, "slam"], ["@zero+0.6", 3.2, 5.4, 3.4, 3.2, 0, 3.4, 5, 48]),
           cam("@zero+0.48", [0, -1.6, 6.4, 4.9, -1.6, 1, 4.6, 0, 48], ["@zero+1.1", -1.6, 6.0, 4.9, -1.6, 1, 4.6, 0, 46, "lin"])])
# 5  the drop
TEAM = {"mom": [-2.6, 0, 0], "teacher": [2.6, -0.6, 0], "kai": [-6.2, -2.6, 0], "zoe": [6.2, -2.6, 0], "theo": [0, -4.2, 0]}
beat("So when the sky caught fire, every hero flew up.", STREET, look=NIGHT, wear=CAPES, place=TEAM,
     do=[do(k, "face", 0, face="angry") for k in TEAM] + [do(k, "look", 0, nod=-20) for k in TEAM]
     + [fly(k, ["@every+%.2f" % (.05 + .11 * i), *p[:2], 0], ["@hero+%.2f" % (.12 + .1 * i), p[0] * .9, p[1] + 1, 13], ["@up+0.3", p[0] * .55, -2 + i, 40 - 2.4 * i]) for i, (k, p) in enumerate(TEAM.items())],
     props=[rock([0, 18, -110, 90], ["@fire", 5, -62, 40], ["@up+0.4", 2, -44, 30], tilt=30, turn=8, scale=3.0)],
     cams=[cam(0, [0, -2, 20, 1.2, 0, -10, 6, 16, 78], ["@sky", -1, 18, 0.9, 3, -40, 34, -6, 88, "out"], ["@every", 0, 15, 0.8, 3, -40, 32, -12, 74, "lin"]),
           cam("@every", [0, 0.4, 9.5, 0.5, 0, -1, 5.0, 9, 86], ["@flew", 0.2, 8.4, 0.5, 0, -2, 11.5, -9, 94, "in"]),
           cam("@flew", [0, 0, 7, 45, 0, -4, 0, -20, 66], ["@up+0.42", 0, 5, 49, 0, -4, 0, 18, 74, "lin"])])
# 6  bam, bam, bam
beat("Every hero came back down.", STREET, look=NIGHT, wear=CAPES,
     place={"kai": [-4.6, 0.4, -8], "zoe": [4.6, 0.0, 8], "teacher": [0, -4.6, 0], "mom": [0, 1.6, 0]},
     do=[do("kai", "drop", "@hero", height=30, time=0.26, face="scream"), do("zoe", "drop", "@came", height=30, time=0.26, face="scream"),
         do("teacher", "drop", "@back", height=30, time=0.24, face="dizzy"), do("mom", "drop", "@down", height=30, time=0.24, face="dizzy")],
     props=[rock([0, 4, -58, 30], [2.0, 2, -42, 20], tilt=30, turn=5, scale=2.4)],
     cams=[cam(0, [0, -8.6, 14.5, 1.6, -4.6, 0, 8.0, 14, 74], ["@hero", -8.2, 13.6, 1.8, -4.6, 1, 3.4, 9, 62, "slam"], ["@came-0.12", -7.8, 12.8, 2.0, -4.6, 1, 2.8, 6, 60]),
           cam("@came-0.12", [0, 9.0, 14.0, 1.8, 4.6, 0, 6.0, -15, 72], ["@back-0.1", 8.2, 12.6, 2.0, 4.6, 1, 2.8, -8, 60, "slam"]),
           cam("@back-0.1", [0, 0, 18, 7.0, 0, -1, 4.4, 8, 66], ["@down-0.12", 0, 17, 6.6, 0, -1, 4.2, 3, 66, "slam"], ["@down+0.8", 0, 15.5, 4.6, 0, -2, 6.2, -7, 76, "out"])])
# 7
beat("Now it's just me.", STREET, look=NIGHT, wear=CAPES, place={ME: [0, 1, 180]},
     do=[do(ME, "face", 0, face="angry"), do(ME, "look", 0, nod=-16), do(ME, "turn", "@just-0.12", yaw=0)],
     props=[rock([0, 2, -48, 26], [1.3, 0.6, -30, 13], tilt=26, turn=4, scale=2.4)],
     cams=[cam(0, [0, -1.6, 7.6, 1.0, 0.2, -10, 9.5, 8, 80], ["@just-0.05", -0.8, 5.8, 0.9, 0.2, -10, 9.5, -2, 86, "smooth"]),
           cam("@just-0.04", [0, 0, 8.4, 3.4, 0, 1, 4.3, -10, 52], ["@me", 0.1, 4.9, 4.0, 0, 1, 4.65, 5, 50, "slam"], ["@me+0.5", 0.1, 4.6, 4.0, 0, 1, 4.65, 8, 50])])
# 8  the catch, then the last digit
beat("Turns out, zero was only the last digit.", STREET, look=NIGHT, wear={ME: ["cape:#ffc531"]}, lead=2.45, place={ME: [0, 1, 0]},
     not_shown={"zero": "the machine counts up to a billion"},
     do=[do(ME, "pose", 0, pose=UP, face="scream", keep=True), do(ME, "face", 1.15, face="shock"), do(ME, "face", "@turns", face="smug")],
     props=[rock([0, 1.2, -10, 30], [0.62, 1.2, -1.2, 5.6], [0.7, 1.2, -1.2, 5.3], [0.9, 1.2, -1.2, 5.9], [9, 1.2, -1.2, 6.3], scale=1.15), prop("force_shield", [1.5, 1.0, 5.35], show=0.6),
            prop("power_machine_billion", [-16, 0.5, 0.16], name="digit"), prop("power_aura", [0, 1.0, 0.1], show="@turns")],
     cams=[cam(0, [0, 9.5, 14, 1.2, 0.6, 0, 13, -14, 84], [0.6, 7.5, 12.5, 0.9, 0.8, 0, 6.0, -6, 80, "in"], [0.95, 7.2, 12, 0.9, 0.8, 0, 5.8, -5, 78, "out"]),
           cam(0.96, [0, 1.8, 6.0, 1.4, 1.0, 1, 5.0, 14, 74], ["@turns-0.4", 0.4, 9.0, 0.9, 0.7, 0.6, 6.0, 3, 84, "smooth"], ["@zero-0.05", 0.2, 10.4, 0.7, 0.7, 0.4, 6.6, 0, 86, "smooth"]),
           cam("@zero-0.04", [0, -16, 8.4, 4.4, -16, 0, 4.9, -5, 70], ["@last", -16, 11.6, 3.8, -16, 0, 4.6, 3, 70, "lin"], ["@digit-0.06", -16, 12.2, 3.6, -16, 0, 4.5, 4, 70, "lin"]),
           cam("@digit-0.05", [0, 0.8, 13.6, 0.9, 0.4, 0, 7.2, -12, 92], ["@digit+0.4", 0.5, 8.2, 1.0, 0.4, 1, 5.6, 5, 80, "slam"], ["@digit+2", 0.4, 6.8, 1.3, 0.3, 1, 5.2, 8, 76, "lin"])])

if __name__ == "__main__":
    cast = {ME: "milo", "mom": "mom", "teacher": "teacher", "gran": "grandma", **{k: k for k in ("kai", "nora", "theo", "zoe")}}
    json.dump(dict(cast=cast, beats=BEATS), open(sys.argv[1] + "/plan.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
    print(len(BEATS), "beats")
