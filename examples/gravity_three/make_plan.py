"""Writes plan.json for "Gravity Stops at Three" (script: scripts/gravity-stops-at-three.md). See story.py for the keys.

    python examples/gravity_three/make_plan.py bounce/clips/gravity_three

Whenever gravity is off and it feels dangerous, the camera hangs upside down (roll 180): falling UP then looks like falling.
Screen right is -x. The clock: hands are props turned by roll, 6 degrees a minute, minus = forward."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "donkey_ice"))
import make_plan as D  # noqa: E402

BEATS, do = D.BEATS, D.do
BEATS.clear()
TOWN, LOUNGE = "clock_town", "gran_lounge"
ME, MAX = "ben", "kai"
END = 99


def beat(text, set_=TOWN, **k):
    D.beat(text, set_, **k)


def cam(at, *keys, on=None):
    return dict(at=at, on=on, keys=[list(k) for k in keys])


def prop(kind, pos, name=None, **k):
    return dict(prop=kind, pos=pos, name=name or kind, **k)


def clock(minute):
    """The two hands; minute = keys [t, degrees, ease]."""
    return ([prop("clock_minute", [0, -34.65, 54], "minute"), prop("clock_hour", [0, -34.75, 54], "hour")],
            {"minute": [[k[0], 0, -34.65, 54, 0, 0, k[1]] + list(k[2:]) for k in minute], "hour": [[0, 0, -34.75, 54, 0, 0, -90]]})


STUCK3, BEFORE = [[0, 0]], [[0, 6]]
JITTER = [x for i in range(60) for x in ([.1 * i, 0, "lin"], [.1 * i + .05, -2.2, "slam"])]
UP = {"arms.swing": 176, "arms.raise": 4}                                    # hands over the head
HUG = {"arms.swing": 88, "arms.raise": -24}
SIT = {"legs.swing": 88, "arms.swing": 30, "arms.raise": 12}
STAR = {"arms.swing": 60, "arms.raise": 62, "legs.swing": 12, "legs.raise": 22}


def face(who, f, at=0):
    return do(who, "face", at, face=f)


def gran_sofa(keys):
    """Gran strapped to her sofa: the sofa's keys, and gran's worked out from them (upright only)."""
    return {"sofa": keys, "gran": [[k[0], k[1], k[2] + .1, k[3] + 2.75] + k[4:] for k in keys]}


SOFA = prop("sofa_belt", [0, 0, 0], "sofa")

# 0 ------------------------------------------------------------------------------------------------ the hook
P, M = clock(STUCK3)
beat("I'm falling into the sky.", look="aerial", do=[face(ME, "scream")],
     props=P + [prop("car_red", [0, 0, 0], "a"), prop("bus", [0, 0, 0], "b"), prop("town_tree", [0, 0, 0], "c"), prop("car_blue", [0, 0, 0], "d")],
     move={**M, ME: [[0, 0, 0, 34, 0, -72, 0], ["@the", 0, 0, 62, 24, -84, 14, "g"], [1.9, 0, 0, 190, 60, -40, 60, "g"]],
           "a": [[0, 7, -7, 22, 30, 20, 10], [1.0, 8, -8, 52, 90, 50, 40, "g"], [1.9, 12, -4, 170, 160, 100, 90, "g"]], "b": [[0, -13, 6, 6, 60, 10, 0], [1.0, -13, 5, 40, 75, 30, 10, "g"], [1.9, -20, 6, 150, 100, 60, 30, "g"]],
           "c": [[0, -9, -12, 24, 0, 30, 20], [1.0, -9, -12, 50, 60, 60, 40, "g"], [1.9, -14, -9, 176, 120, 150, 60, "g"]], "d": [[0, 14, 12, 4, 0, 0, 20], [1.0, 13, 12, 30, 40, 40, 40, "g"], [1.9, 17, 10, 160, 90, 70, 90, "g"]]},
     limbs={ME: [[0, {"arms.swing": 84, "arms.raise": 26, "legs.swing": 14, "legs.raise": 20, "head.nod": 0}]]}, flail={ME: [0, END, 24]},
     cams=[cam(0, [0, 0.6, 2.4, 8.4, 0, 0, 0, -16, 88], ["@the", -0.6, 1.4, 5.6, 0, 0, 0, 10, 94, "smooth"], on=ME),
           cam("@the", [0, 2, 9, 47, 0, 0, 66, 176, 84], [1.8, 1, 7, 50, 0, 0, 90, 196, 78, "lin"])])
# 1
P, M = clock([[0, 6], ["@off", 6], ["@off+0.1", 0, "over"]])
CROWD = {"mom": [5.6, 2.6, 3.16], "fogg": [-5.4, 3.0, 3.16], "lily": [2.6, -1.8, 3.16], "theo": [-2.8, -2.2, 3.16], ME: [1.7, 4.6, 3.16], MAX: [-1.8, 4.4, 3.16]}
LIFT = {k: [["@three", *p, 20 - 9 * i, 0, 0], ["@o'clock+0.65", p[0] * 1.1, p[1], 7.6 + 1.7 * (i % 3), 60 - 40 * i, (-50, 40, 70, -80, -35, 30)[i], (30, -40, 20, 30, -30, 45)[i], "g"]] for i, (k, p) in enumerate(CROWD.items())}
beat("In this town, gravity switches off at three o'clock.", props=P + [prop("car_yellow", [0, 0, 0], "a"), prop("car_blue", [0, 0, 0], "b")],
     do=[face("mom", "happy"), face("mom", "shock", "@three+0.1"), face("fogg", "scream", "@three+0.1"), face("lily", "joy"), face("theo", "scream", "@three+0.1"), face(ME, "joy", "@three"), face(MAX, "joy", "@three")],
     move={**M, **LIFT, "a": [["@three", 10, -11, 0.06, 90, 0, 0], ["@o'clock+0.65", 9, -11, 8, 110, 24, 20, "g"]], "b": [["@three", -9, -16, 0.06, -90, 0, 0], ["@o'clock+0.65", -9, -16, 10, -60, -30, -20, "g"]]},
     limbs={k: [["@three+%.2f" % (.03 * i), STAR, .25]] for i, k in enumerate(CROWD)}, flail={k: ["@three", END, 26] for k in CROWD},
     cams=[cam(0, [0, -8, 21, 1.6, 0, -30, 27, -9, 88], ["@gravity-0.05", -3, 14, 3.0, 0, -34, 44, 5, 74, "smooth"]),
           cam("@gravity-0.04", [0, 5, -4, 42, 0, -35, 54, 12, 50], ["@off", 1.5, -14, 50, 0, -35, 54, 4, 48, "slam"], ["@three", 0.5, -15.5, 53, 0, -35, 55, -3, 46, "lin"]),
           cam("@three-0.02", [0, 0, 16, 1.4, 0, 0, 4.4, 7, 72], ["@o'clock+0.7", 0, 13.5, 1.0, 0, 0, 8.4, -9, 82, "smooth"])])
# 2
P, M = clock(STUCK3)
beat("Every day.", props=P, place={"pizza": [0, 0, 180]}, do=[face("pizza", "neutral"), do("pizza", "hold", 0, item="pizza_slice"), do("pizza", "eat", "@day-0.15", item="pizza_slice")],
     move={**M, "pizza": [[0, 0, 0, 8.6, -20, 0, 172], [1.2, 0, 0, 9.3, 14, 0, 190, "lin"]]}, limbs={"pizza": [[0, {"legs.swing": 14}]]},
     cams=[cam(0, [0, 0.6, 12.5, 6.8, 0, 0, 8.6, -5, 46], [1.0, 0.3, 9.6, 8.0, 0, 0, 8.9, 4, 44, "slam"])])
# 3
FLOAT = {"mom": (-6, -3, 9), "fogg": (6.4, -2, 13), "lily": (-2.6, -7, 17), "theo": (3.4, 1.5, 6.4), "zoe": (-4.0, 3.6, 5.0), MAX: (1.2, -4, 11), ME: (-0.8, 3.0, 11.6), "teacher": (7.6, -9, 21)}
P, M = clock(STUCK3)
beat("For ten seconds.", props=P + [prop("car_red", [0, 0, 0], "a"), prop("car_yellow", [0, 0, 0], "b"), prop("town_bench", [0, 0, 0], "c")],
     do=[face(k, ("joy", "scream", "shock", "joy")[i % 4]) for i, k in enumerate(FLOAT)],
     move={**M, **{k: [[0, *p, 40 * i, 50 * i, 35 * i], [1.4, p[0], p[1], p[2] + 1.6, 40 * i + 50, 50 * i + (50 if i % 2 else -45), 35 * i + 20, "lin"]] for i, (k, p) in enumerate(FLOAT.items())},
           "a": [[0, 11, -14, 15, 40, 40, 20], [1.4, 11, -14, 18, 70, 60, 30, "lin"]], "b": [[0, -11, -13, 20, -40, 20, 200], [1.4, -11, -13, 22, -70, 40, 220, "lin"]], "c": [[0, 6, 2, 11, 20, 30, 50], [1.4, 6, 2, 13, 60, 60, 80, "lin"]]},
     limbs={k: [[0, STAR]] for k in FLOAT}, flail={k: [-1, END, 24] for k in FLOAT},
     cams=[cam(0, [0, 3, 15.5, 0.8, 0, -4, 10.5, -14, 86], [1.3, -4, 14, 2.4, 0, -4, 12, 16, 88, "smooth"])])
# 4
P, M = clock([[0, 6], ["@two", 5.6], ["@two+0.06", 6.6, "slam"]])
beat("So at two fifty-nine, everybody grabs something.", props=P + [prop("lamp_post", [0, 1, .16], "l1"), prop("lamp_post", [-5.2, -2.6, .16], "l2"), prop("town_bench", [7.2, 0, .16], "bench")],
     place={ME: [7, 3.4, 90], MAX: [-7, 3.4, -90], "fogg": [-15, -2.4, -90], "mom": [16, 1.4, 90], "zoe": [8, -4, 60]},
     do=[do(ME, "run", "@everybody-0.1", to=[1.75, 0.5], stop=True), do(MAX, "run", "@everybody-0.1", to=[-1.75, 0.5], stop=True), do("fogg", "run", "@everybody-0.1", to=[-7, -2.4], stop=True),
         do("mom", "run", "@everybody-0.1", to=[9.0, 1.6], stop=True), do("zoe", "run", "@everybody", to=[-6, -5], stop=False),
         face(ME, "worried"), face(MAX, "worried"), face("fogg", "terror"), face("mom", "shock"), face("zoe", "scream")]
     + [do(ME, "turn", "@grabs+0.1", yaw=52), do(MAX, "turn", "@grabs+0.1", yaw=-52)] + [do(k, "pose", "@something-0.1", pose=HUG, face=f, keep=True) for k, f in ((ME, "grin"), (MAX, "grin"), ("fogg", "terror"), ("mom", "worried"))],
     move=M, cams=[cam(0, [0, -4, -12, 47, 0, -35, 54.5, -8, 56], ["@everybody-0.05", -1, -16, 52, 0, -35, 57, 4, 44, "slam"]),
                   cam("@everybody-0.04", [0, 5, 17, 1.2, 1, 0, 3.4, 10, 84], ["@grabs", 0, 15, 1.4, 0, 0, 3.6, -4, 78, "smooth"], ["@something+0.5", 0, 9.4, 3.0, 0, 1, 4.0, 5, 62, "in"])])
# 5
beat("My teacher hugs a tree.", props=[prop("town_tree", [0, 0, .1], "tree")], place={"teacher": [2.5, 0.4, 64]},
     do=[face("teacher", "love"), face("teacher", "shock", "@tree+0.1")],
     move={"teacher": [[0, 2.5, 0.5, 3.16, 60, 0, 0], ["@tree", 2.4, 0.5, 3.16, 60, 0, 0], ["@tree+0.22", 2.9, 0.6, 5.2, 72, 112, 0, "over"], ["@tree+0.9", 2.8, 0.6, 5.4, 72, 118, 0, "lin"]]},
     limbs={"teacher": [[0, {**HUG, "head.turn": -48}], ["@tree", {"arms.swing": 150, "arms.raise": -14, "head.nod": -20, "legs.swing": 10}, .15]]}, flail={"teacher": ["@tree+0.1", END, 9]},
     cams=[cam(0, [0, 3.6, 11.5, 2.2, 1.6, 0, 4.4, -8, 64], ["@tree", 3.0, 8.4, 3.4, 1.8, 0, 4.6, 3, 56, "smooth"], ["@tree+0.25", 3.4, 11.4, 3.0, 1.8, 0, 5.4, 10, 64, "slam"], ["@tree+0.9", 3.2, 10.8, 3.0, 1.8, 0, 5.4, 8, 62, "lin"])])
# 6
S0 = [[0, 0, -4, 0.02, 0, 0, 0]]
beat("My gran straps herself to the sofa.", LOUNGE, props=[prop("sofa", [0, -4, 0.02], "sofa bare", hide="@straps+0.05"), prop("sofa_belt", [0, -4, 0.02], "sofa", show="@straps+0.05")],
     do=[face("gran", "neutral"), face("gran", "smug", "@straps+0.1")], move=gran_sofa(S0),
     limbs={"gran": [[0, {**SIT, "arms.swing": 70, "arms.raise": 40}], ["@straps-0.08", {"arms.swing": 58, "arms.raise": -14}, .08], ["@sofa-0.1", {"arms.swing": 64, "arms.raise": 30, "head.nod": -6}, .1]]},
     cams=[cam(0, [0, -5, 9, 3.2, 0, -4, 3.0, -7, 60], ["@straps-0.03", -3.5, 6, 3.4, 0, -4, 3.0, 4, 56, "smooth"]),
           cam("@straps-0.02", [0, 0.6, 3.6, 5.4, 0, -3.4, 2.7, 8, 60], ["@to-0.05", 0.3, 2.2, 5.0, 0, -3.4, 2.6, -4, 54, "slam"]),
           cam("@to-0.04", [0, 0, 7.0, 2.0, 0, -4, 3.6, 0, 62], ["@sofa+0.4", 0, 4.4, 2.8, 0, -4, 4.0, 0, 56, "slam"])])
# 7
beat("The sofa isn't strapped", LOUNGE, props=[prop("sofa_belt", [0, -4, 0.02], "sofa")], do=[face("gran", "smug"), face("gran", "worried", "@strapped"), do("gran", "look", "@strapped+0.05", nod=16)],
     move=gran_sofa([[0, 0, -4, .02, 0, 0, 0], ["@isn't", 0, -4, .02, 0, 0, 0], [1.1, 0, -4, 3.2, 0, 0, 0, "g"]]), limbs={"gran": [[0, {**SIT, "arms.swing": 64, "arms.raise": 30}]]},
     cams=[cam(0, [0, 0, 11.5, 3.4, 0, -4, 4.6, 0, 58], [1.2, 0, 11.5, 3.4, 0, -4, 4.6, 0, 58, "lin"])])
# 8
FLY = [[0, 0, -22, 5, 0, 0, 0], ["@anything-0.06", 0, -22, 8, 0, 0, 0, "lin"], ["@anything+0.3", 0.5, -14, 20, 10, 0, 0, "lin"], ["@anything+0.95", -1, 1.5, 25, 24, 0, 0, "lin"]]
beat("to anything.", props=[prop("house_open", [0, -22, .1], "house"), prop("roof_a", [0, -22, 9.1], "ra"), prop("roof_b", [0, -22, 9.1], "rb"), SOFA], do=[face("gran", "scream")],
     move={**gran_sofa(FLY), "ra": [["@anything-0.06", 0, -22, 9.1, 0, 0, 0], ["@anything+0.6", 15, -19, 24, 40, 40, 150, "lin"], ["@anything+1", 20, -18, 30, 60, 60, 230, "lin"]],
           "rb": [["@anything-0.06", 0, -22, 9.1, 0, 0, 0], ["@anything+0.6", -15, -20, 26, -40, 30, -160, "lin"], ["@anything+1", -21, -19, 33, -60, 50, -240, "lin"]]},
     limbs={"gran": [[0, {**SIT, "arms.swing": 170, "arms.raise": -40}]]}, flail={"gran": [-1, END, 26]},
     cams=[cam(0, [0, 3, 6, 15, 0, -22, 9.5, -6, 62], ["@anything-0.06", 2, 4, 15.5, 0, -22, 10, -2, 56, "lin"], ["@anything+0.3", 1.5, 6, 20, 0.4, -14, 21.5, 8, 74, "slam"], ["@anything+0.95", 1, 13.5, 25.5, -0.6, 1, 27, -10, 72, "smooth"])])
# 9
DOWN = {"mom": [-4.6, 2.0, -14], "fogg": [4.8, 1.0, 12], ME: [0.2, 4.4, 0], MAX: [-1.6, -2.6, 0], "teacher": [7.0, -2.6, 20]}
beat("Ten seconds later, everyone lands,", place=DOWN, props=[prop("car_red", [0, 0, 0], "a"), SOFA],
     do=[do(k, "drop", "@%s" % t, height=26, time=.34, face=f) for k, t, f in (("mom", "everyone", "scream"), ("fogg", "everyone+0.12", "scream"), (MAX, "everyone+0.24", "dizzy"), (ME, "lands", "pain"), ("teacher", "lands+0.06", "dizzy"))] + [face("gran", "joy", "@lands")],
     move={"a": [["@everyone-0.12", 8.5, -13, 30, 60, 0, 30], ["@everyone+0.2", 8.5, -13, .1, 80, 0, 0, "g"]],
           **gran_sofa([["@lands-0.3", -8, -4.4, 26, -14, 0, 0], ["@lands+0.08", -8, -4.4, .16, -14, 0, 0, "g"]])}, limbs={"gran": [[0, SIT]]},
     cams=[cam(0, [0, 2, 10, 0.8, 0, -6, 14, 14, 86], ["@everyone-0.2", 0, 12, 1.2, 0, -4, 9, 5, 80, "in"], ["@everyone+0.1", 0, 14, 3.2, 0, 0, 3.6, -5, 72, "slam"], ["@lands", 0, 13.5, 3.6, 0, 0, 3.0, -3, 70, "lin"], ["@lands+0.5", 0, 14.5, 4.4, 0, 0, 2.6, 4, 72, "out"])])
# 10
P, M = clock([[0, 1]])
beat("and we all go home.", props=P + [prop("car_red", [9, -13, .1], "a", yaw=80)], place={ME: [1.5, -1, 0], MAX: [-1.6, -1.6, 0], "mom": [5.4, -4, 0], "fogg": [-5.6, -4.4, 0], "teacher": [-3.4, -7, 0], "lily": [3.6, -7.4, 0]},
     do=[do(k, "walk", 0, to=[p, 14], stop=False) for k, p in ((ME, 1.6), (MAX, -1.7), ("mom", 6), ("fogg", -6), ("teacher", -4), ("lily", 4))] + [face(k, "happy") for k in (ME, MAX, "mom", "teacher")] + [do(ME, "wave", "@all")],
     move=M, cams=[cam(0, [0, 0, 13.5, 2.2, 0, -4, 7.4, 6, 74], [1.6, 0, 24, 2.0, 0, 0, 8.0, -4, 68, "lin"])])
# 11
P, M = clock([[0, 0]] + [[k[0] + 1.1 if not isinstance(k[0], str) else k[0]] + k[1:] for k in JITTER])
beat("But today, the town clock got stuck.", look="dusk", props=P, move=M,
     cams=[cam(0, [0, 6, 16, 1.2, 0, -34, 30, -12, 82], ["@the", 2, 6, 2.0, 0, -34, 44, 4, 74, "smooth"]),
           cam("@the", [0, -7, -8, 40, 0, -35, 54, -16, 56], ["@got", -4, -15, 48, 0, -35, 54, -6, 50, "smooth"], ["@stuck", -3, -18, 51, 0, -35, 57, 3, 44, "slam"], ["@stuck+0.6", -2.6, -18.6, 52, 0, -35, 57.4, 5, 42, "lin"])])
# 12
P, M = clock(JITTER)
beat("On three.", look="dusk", props=P, move=M, cams=[cam(0, [0, 0, -9, 54, 0, -35, 54, 0, 52], ["@three-0.02", 0, -13, 54, 0, -35, 54, 0, 48, "in"], ["@three+0.12", -3.6, -22.5, 54.6, -5.2, -35, 54.6, 12, 50, "slam"], [1.3, -4.4, -23.3, 54.6, -5.4, -35, 54.6, 16, 47, "lin"])])
# 13
HOLD1 = {ME: [1.95, 1.2, 9.4], MAX: [-1.95, 1.2, 9.0]}
P, M = clock(JITTER)
DRIFTERS = {"fogg": (-7, -5, 3, 1.5), "lily": (6, -7, 2, .9), "mom": (9, -12, 1, .4)}
beat("Ten seconds went by. Then twenty.", look="dusk", props=P + [prop("lamp_post", [0, 1, .16], "lamp"), prop("town_bench", [0, 0, 0], "bench")],
     do=[face(ME, "grin"), face(MAX, "joy"), face(ME, "neutral", "@by"), face(MAX, "worried", "@by+0.1"), face(ME, "worried", "@twenty"), face(MAX, "terror", "@twenty"), do(ME, "look", "@twenty+0.05", turn=-30), face("fogg", "scream"), face("lily", "scream"), face("mom", "scream")],
     move={**M, **{k: [[0, *p, -14 if k == ME else 14, 0, 180], [2.6, *p, -20 if k == ME else 20, 0, 176, "lin"]] for k, p in HOLD1.items()},
           **{k: [[0, x, y, z, 30 * i, 30, 100 * i], [2.7, x, y, z + 16 + 9 * v, 30 * i + 90, 160, 100 * i + 40, "g"]] for i, (k, (x, y, z, v)) in enumerate(DRIFTERS.items())},
           "bench": [[0, 6, -2, 1, 0, 0, 0], [2.7, 6.5, -2, 22, 60, 80, 30, "g"]]},
     limbs={**{k: [[0, {**UP, "legs.swing": 8}]] for k in HOLD1}, **{k: [[0, STAR]] for k in DRIFTERS}}, flail={ME: [0, END, 5], MAX: [0, END, 6], **{k: [-1, END, 28] for k in DRIFTERS}},
     cams=[cam(0, [0, 4, 15.5, 4.0, 0, 0, 9.4, -9, 62], ["@then-0.05", 2.4, 13.5, 6.0, 0, 0, 9.6, 5, 60, "smooth"]),
           cam("@then", [0, -0.6, 13, 8.8, 0, 1, 8.8, 186, 58], ["@twenty+0.1", -0.3, 11.2, 8.4, 0, 1, 8.6, 176, 56, "slam"], ["@twenty+0.9", -0.2, 10.6, 8.4, 0, 1, 8.6, 173, 56, "lin"])])
# 14
T1 = [[0, 0, -2, .05, 0, 0, 0], ["@trees", 0, -2, .05, 0, 4, 3], ["@ripped-0.05", 0, -2, .5, 0, -4, -4], ["@ripped+0.15", 0, -2, 3.4, 4, 4, 4, "out"], ["@out+0.1", 0, -2, 8, 10, 8, 4, "lin"], ["@ground+0.5", 1, -2, 52, 50, 24, 8, "g"]]
beat("Then the trees ripped out of the ground.", look="dusk", props=[prop("town_tree", [0, 0, 0], "tree"), prop("town_tree2", [0, 0, 0], "t2"), prop("town_tree2", [0, 0, 0], "t3")],
     do=[face("teacher", "terror"), face("teacher", "scream", "@ripped")],
     move={"tree": T1, "teacher": [[k[0], k[1] + 2.9, k[2] + .7, k[3] + 5.2, 72, 112, 0] + k[7:] for k in T1],
           "t2": [["@ripped+0.1", 11, -9, .05, 0, 0, 0], ["@ground+0.5", 12, -9, 34, 70, 30, 20, "g"]], "t3": [["@out", -10, -7, .05, 0, 0, 0], ["@ground+0.5", -12, -7, 24, -60, -26, 14, "g"]]},
     limbs={"teacher": [[0, {"arms.swing": 150, "arms.raise": -14, "head.nod": -20, "head.turn": -34}]]}, flail={"teacher": [-1, END, 14]},
     cams=[cam(0, [0, 5, 9.5, 1.0, .8, -2, 5.0, -12, 72], ["@ripped-0.05", 4, 7.6, 0.8, .6, -2, 4.4, -4, 68, "smooth"], ["@ripped+0.2", 3.4, 8.6, 0.6, .6, -2, 5.6, 6, 80, "slam"], ["@out+0.08", 3.4, 9, 0.6, .6, -2, 9, 9, 82, "lin"]),
           cam("@out+0.09", [0, 5, 9, 1.0, 0.8, -2, 12, -10, 80], ["@ground+0.5", 3, 7, 0.8, 1, -2, 50, 14, 74, "in"])])
# 15
def carup(x, y, t, h, yaw, p, r):
    return [["@cars+%.2f" % t, x, y, .1, yaw, 0, 0], ["@up+0.35", x, y, h, yaw + 40, p, r, "g"]]


beat("The cars went up.", look="dusk", props=[prop("car_red", [0, 0, 0], "a"), prop("car_blue", [0, 0, 0], "b"), prop("car_yellow", [0, 0, 0], "c")],
     move={"a": carup(0.5, -2, 0, 22, 20, 60, 30), "b": carup(-8, -12, .1, 20, 90, -50, 40), "c": carup(9, -15, .16, 17, -80, 40, -50)},
     cams=[cam(0, [0, 3, 10, 0.6, 0, -4, 2.4, 12, 86], ["@up+0.3", 1.0, 8, 0.6, 0, -4, 16, -12, 92, "in"])])
# 16
beat("The school bus went up.", look="dusk", props=[prop("bus", [0, 0, 0], "bus")],
     move={"bus": [[0, 2, -12, .06, 28, 0, 0], ["@bus-0.2", 2, -12, .06, 28, 0, 0], ["@bus+0.1", 2, -12, 3, 28, 0, -16, "g"], ["@up", 2, -10, 17, 34, 6, -34, "lin"], ["@up+0.35", 1, -8, 40, 40, 10, -52, "lin"]]},
     cams=[cam(0, [0, -9, 17, 1.0, 2, -12, 7, -10, 82], ["@bus", -6, 17, 1.0, 2, -12, 9, 4, 84, "smooth"], ["@up+0.33", -3, 8, 0.8, 1, -9, 32, 14, 92, "in"])])
# 17
LAMP = prop("lamp_post", [0, 0, .16], "lamp")
B0 = [0.9, 0.9, 8.6]
beat("Then my best friend Max went up.", look="dusk", props=[LAMP],
     do=[face(ME, "terror"), face(MAX, "terror"), face(MAX, "scream", "@went"), face(ME, "scream", "@went")],
     move={ME: [[0, *B0, 0, 0, 180], [2.4, *B0, 0, 0, 176, "lin"]],
           MAX: [[0, 2.9, 1.2, 11.7, 0, 0, 180], ["@max", 2.95, 1.2, 11.75, 0, 0, 172, "lin"], ["@went-0.02", 3.0, 1.2, 12.0, 0, 0, 186, "smooth"], ["@up+0.95", 5, -2, 90, 30, 60, 220, "g"]]},
     limbs={ME: [[0, {"larm.swing": 176, "larm.raise": 6, "rarm.swing": 4, "rarm.raise": 34, "legs.swing": 8}], ["@went", {"rarm.raise": 60, "rarm.swing": 30}, .1]], MAX: [[0, {**UP, "arms.raise": -4}], ["@went", {"arms.swing": 150, "arms.raise": 20}, .15]]},
     flail={ME: [0, END, 5], MAX: [0, END, 9]},
     cams=[cam(0, [0, -4, 15, 13, 1.6, 0, 10.6, 188, 66], ["@friend", -1, 12.5, 11.5, 1.8, 0, 10.6, 176, 62, "smooth"]),
           cam("@friend", [0, 3.4, 6.6, 10.4, 2.4, 1.0, 9.9, 170, 56], ["@went-0.04", 3.0, 5.8, 10.2, 2.5, 1.0, 9.9, 182, 48, "in"]),
           cam("@went-0.03", [0, 2.6, 5.6, 7.0, 3.6, 0, 16, 190, 86], ["@up+0.95", 2.6, 5.0, 7.6, 4.6, -2, 60, 174, 66, "smooth"])])
# 18
beat("So I let go too.", look="dusk", props=[LAMP], do=[face(ME, "sad"), face(ME, "angry", "@let-0.1"), do(ME, "look", 0, turn=0, nod=0), face(ME, "scream", "@go+0.25")],
     move={ME: [[0, *B0, 0, 0, 180], ["@go", *B0, 0, 0, 180], ["@too+0.7", 2, 2, 42, 40, 40, 200, "g"]]},
     limbs={ME: [[0, {"larm.swing": 176, "larm.raise": 6, "rarm.swing": 10, "rarm.raise": 20, "legs.swing": 8}], ["@go-0.05", {"arms.swing": 120, "arms.raise": 50}, .12]]}, flail={ME: ["@go", END, 22]},
     cams=[cam(0, [0, 1.6, 6.4, 8.0, 0.9, 1, 7.2, 184, 46], ["@let-0.03", 1.3, 5.0, 7.8, 0.9, 1, 7.1, 178, 44, "smooth"]),
           cam("@let-0.02", [0, 2.6, 4.2, 6.2, 0.3, 0.6, 6.6, 168, 52], ["@go", 2.3, 3.8, 6.2, 0.3, 0.6, 6.6, 174, 46, "lin"]),
           cam("@go", [0, 4, 11, 4.0, 1, 1, 10, 192, 78], ["@too+0.6", 3, 8, 3.4, 1.6, 2, 34, 172, 84, "in"])])
# 19
beat("I fell past the roofs.", look="aerial", props=[prop("house_open", [8.5, -9, .1], "h1", yaw=24), prop("roof_a", [8.5, -9, 9.1], "r1", yaw=24), prop("roof_b", [8.5, -9, 9.1], "r2", yaw=24), prop("house_open", [-13, -14, .1], "h2", yaw=-16), prop("roof_a", [-13, -14, 9.1], "r3", yaw=-16), prop("roof_b", [-13, -14, 9.1], "r4", yaw=-16)],
     do=[face(ME, "scream")], move={ME: [[0, 0, 0, 4, 0, 10, 170], ["@past", 0, 0, 12, 40, 40, 200, "lin"], [1.35, 0, 0, 40, 100, 100, 240, "g"]]}, limbs={ME: [[0, STAR]]}, flail={ME: [-1, END, 34]},
     cams=[cam(0, [0, -4, 10, 5, 0, 0, 0, 190, 80], ["@roofs", -1, 9, 3, 0, 0, 1, 172, 84, "smooth"], [1.3, 1, 8, -4, 0, 0, 1, 160, 90, "in"], on=ME)])
# 20
FL = [(-4.6, -3, 7, 24), (4.8, -4, 9, -30), (-2.0, -6, 12, 40), (3.0, -3, 15, -14), (-6, -7, 17, 10), (0.8, -5, 19, -50), (7, -8, 13, 30), (-3.4, -4, 22, 0)]
P, M = clock(STUCK3)
beat("I fell past the birds.", look="aerial", props=P + [prop("bird", [x, y, 40 + z], "bird%d" % i, scale=1.25) for i, (x, y, z, _a) in enumerate(FL)], do=[face(ME, "scream"), face(ME, "shock", "@birds")],
     move={**M, ME: [[0, 0, 0, 36, 0, 60, 190], ["@past", 0, 0, 46, 60, 90, 230, "lin"], [1.4, 0, 0, 72, 160, 170, 260, "lin"]], **{"bird%d" % i: [[0, x, y, 40 + z, a, 0, 0], ["@past+%.2f" % (.06 * i), x, y, 40.6 + z, a, 0, 0], [1.4, x * 2.1, y * 1.2, 40 + z + 1, a + 200, 30, 40, "out"]] for i, (x, y, z, a) in enumerate(FL)}},
     limbs={ME: [[0, STAR]]}, flail={ME: [-1, END, 34]},
     cams=[cam(0, [0, 5, 11, 6, 0, 0, 3, 168, 82], ["@birds", 2, 11, 2, 0, 0, 2, 186, 82, "smooth"], [1.35, 0, 10, -5, 0, 0, 0, 196, 90, "in"], on=ME)])

# 21 ----------------------------------------------------------------------------------------------- the clock
HX, HY = 0.0, -33.5


def hang(minute, up, sway=0.0):
    """Where the body is when both hands hold the tip of the minute hand: [x, y, z, yaw, pitch, roll]. up = gravity is off."""
    import math
    a = math.radians(minute)
    x, z = 5.9 * math.sin(a), 54 + 5.9 * math.cos(a)
    q = math.radians((180 if up else 0) + sway)
    return [x - 2.1 * math.sin(q), HY, z - 2.1 * math.cos(q), 0, 0, math.degrees(q)]


def swing(base, m0, m1, up1, dur=.26, ease="over", n=9):
    """From one side of the hand to the other, turning round the fists."""
    a, b = (0, 180) if up1 else (180, 0)
    from math import radians, sin, cos
    out = []
    word, _, off = base.replace("-", "+-").partition("+")
    for i in range(1, n + 1):
        u = i / n
        e = u * u * (3 - 2 * u)
        if ease == "over":
            e = 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2
        m = radians(m0 + (m1 - m0) * min(1, u * 3))
        q = radians(a + (b - a) * e)
        out.append(["%s%+.3f" % (word, float(off or 0) + dur * u), 5.9 * sin(m) - 2.1 * sin(q), HY, 54 + 5.9 * cos(m) - 2.1 * cos(q), 0, 0, a + (b - a) * e, "lin"])
    return out


GRIP = {**UP, "legs.swing": 6}
FWD = -13
P, M = clock([[0, 0], ["@grabbed", 0], ["@grabbed+0.08", -2.5, "slam"], ["@grabbed+0.3", 0, "over"]])
beat("And I grabbed the hand of the clock.", look="aerial", props=P, do=[face(ME, "scream"), face(ME, "pain", "@grabbed"), face(ME, "terror", "@clock-0.2")],
     move={**M, ME: [[0, 3, -30.5, 38, 60, 60, 150], ["@grabbed", *hang(0, True), "lin"], ["@grabbed+0.09", 0, HY, 62.6, 0, 0, 186, "out"], ["@grabbed+0.3", *hang(0, True), "smooth"], ["@clock+0.7", *hang(0, True, 7), "smooth"]]},
     limbs={ME: [[0, STAR], ["@grabbed-0.1", GRIP, .1]]}, flail={ME: [-1, "@grabbed", 30]},
     cams=[cam(0, [0, 5, -18, 58, 0, -34, 52, 192, 78], ["@grabbed-0.05", 3, -20, 60, 0, -34, 60, 176, 70, "smooth"]),
           cam("@grabbed-0.04", [0, -3.4, -26, 60.4, 0, -34, 60.6, 166, 62], ["@hand", -2.6, -27.0, 60.6, 0, -34, 60.9, 178, 56, "slam"]),
           cam("@hand", [0, 1, -25, 62, 0, -34, 60, 182, 60], ["@clock+0.75", 7, -4, 50, 0, -35, 60, 168, 72, "smooth"])])
# 22
P, M = clock([[0, 0], ["@pushed", 0], ["@forward-0.04", -3, "lin"], ["@forward+0.1", FWD, "over"]])
beat("I pushed it forward.", look="aerial", props=P, do=[face(ME, "angry"), face(ME, "furious", "@pushed"), face(ME, "joy", "@forward+0.2")],
     move={**M, ME: [[0, *hang(0, True)], ["@pushed", *hang(0, True, -12)], ["@forward-0.04", *hang(-3, True, 16), "lin"], ["@forward+0.1", *hang(FWD, True, -10), "over"], [1.4, *hang(FWD, True), "smooth"]]}, limbs={ME: [[0, GRIP]]}, flail={ME: ["@pushed", END, 8]},
     cams=[cam(0, [0, 2.8, -25.4, 62.8, 0, -34, 61.6, 186, 54], ["@forward-0.04", 1.6, -27.4, 62.6, 0, -34, 61.6, 176, 48, "smooth"], ["@forward+0.1", 0.4, -23, 61, -0.6, -34, 60, 190, 62, "slam"], [1.3, 0, -22.6, 61, -0.6, -34, 60, 186, 62, "lin"])])
# 23
P, M = clock([[0, 0], ["@one+0.06", FWD, "over"]])
beat("One minute past three.", look="aerial", props=P, do=[face(ME, "worried")], move={**M, ME: [[0, *hang(FWD, True)], [1.4, *hang(FWD, True, 8)]]}, limbs={ME: [[0, GRIP]]}, flail={ME: [0, END, 6]},
     cams=[cam(0, [0, 0, -8, 55, 0, -35, 55.5, 0, 48], [1.3, 0, -12.5, 56, 0, -35, 56.5, -3, 46, "smooth"])])
# 24
P, M = clock([[0, FWD]])
beat("Gravity came back.", look="aerial", props=P, do=[face(ME, "shock"), face(ME, "scream", "@back")],
     move={**M, ME: [[0, *hang(FWD, True)], ["@back-0.1", *hang(FWD, True)]] + swing("@back-0.1", FWD, FWD, False, .34) + [["@back+0.8", *hang(FWD, False, 9)]]}, limbs={ME: [[0, GRIP]]}, flail={ME: ["@back", END, 16]},
     cams=[cam(0, [0, 2.6, -25, 61, -1, -34, 61.4, 184, 56], ["@back-0.1", 2, -25.4, 60.6, -1, -34, 61.2, 178, 50, "lin"], ["@back+0.2", 1.5, -20, 58, -1.4, -34, 58, -8, 70, "slam"], ["@back+0.8", 2, -18.5, 57.4, -1.2, -34, 57.6, 3, 70, "out"])])
# 25
beat("Then I looked up.", look="aerial", props=P, do=[face(ME, "worried"), do(ME, "look", "@looked", nod=-42), face(ME, "terror", "@up")], move={**M, ME: [[0, *hang(FWD, False)], [1.3, *hang(FWD, False, 5)]]}, limbs={ME: [[0, GRIP]]},
     cams=[cam(0, [0, -4.0, -27.5, 59.6, -1.5, -34, 58.6, -6, 54], ["@up+0.1", -3.2, -29.4, 60.6, -1.5, -34, 59.2, 5, 50, "slam"], [1.2, -3.1, -29.6, 60.7, -1.5, -34, 59.3, 6, 50, "lin"])])


# 26, 27, ... the town in the sky. Everyone is placed around the middle of the flying town.
AROUND = {MAX: (4, 12, -24, 40, 78, 20), "teacher": (-7.1, 9.7, -20.8, 72, 112, 0), "gran": (9, 6, -13.25, 0, 0, 0), "mom": (-3, 22, -14, 80, 60, 40), "fogg": (0, 2, -34, 10, 80, 0), "lily": (-12, 20, -30, 60, 40, 80)}
SKY = [prop("sky_town", [0, 0, 0], "town"), prop("town_tree", [0, 0, 0], "tree"), SOFA, prop("bus", [0, 0, 0], "bus")]


def fall(keys, spin=0, bus=False):
    """keys [t, height of the middle, ease] -> the whole flying town moving together."""
    def m(x, y, z, yaw, p, r):
        return [[k[0], x, y, k[1] + z, yaw + spin * i, p + spin * i, r] + list(k[2:]) for i, k in enumerate(keys)]
    o = {k: m(*v) for k, v in AROUND.items()}
    o["gran"] = [[k[0], 9, 6.1, k[1] - 13.25, 0, 0, 0] + list(k[2:]) for k in keys]
    o.update(town=[[k[0], 0, 0, k[1], 0, 0, 0] + list(k[2:]) for k in keys], tree=[[k[0], -10, 9, k[1] - 26, 0, 0, 0] + list(k[2:]) for k in keys],
             sofa=[[k[0], 9, 6, k[1] - 16, 0, 0, 0] + list(k[2:]) for k in keys], bus=[[k[0], 0, 0, k[1] + 900, 0, 0, 0] + list(k[2:]) for k in keys])
    return o


LIMB = {**{k: [[0, STAR]] for k in AROUND}, "teacher": [[0, {"arms.swing": 150, "arms.raise": -14, "head.nod": -20, "head.turn": -34}]], "gran": [[0, {**SIT, "arms.swing": 160, "arms.raise": -40}]]}
WILD = {k: [-1, END, 26] for k in AROUND}
SCREAM = [face(k, "scream") for k in AROUND]
beat("The whole town was a mile high.", look="aerial", props=SKY, do=[face(k, "worried") for k in AROUND], move=fall([[0, 210], [1.8, 214, "lin"]], 8), limbs=LIMB, flail={k: [-1, END, 10] for k in AROUND},
     cams=[cam(0, [0, 6, 40, 100, 0, 0, 196, -12, 62], ["@mile", 10, 60, 120, 0, 0, 204, 8, 66, "smooth"]),
           cam("@mile", [0, 52, 62, 262, 0, 0, 200, 14, 60], [1.75, 44, 66, 258, 0, -6, 176, -5, 66, "smooth"])])
beat("And now they were falling.", look="aerial", props=SKY, do=SCREAM, move=fall([[0, 210], ["@falling-0.05", 206, "lin"], ["@falling+0.75", 118, "g"]]), limbs=LIMB, flail=WILD,
     cams=[cam(0, [0, -1.0, 6.4, -6.5, 0, 0, 0.6, -10, 72], ["@falling-0.06", -1.4, 4.6, -5.0, 0, 0, 0.6, 6, 62, "smooth"], on=MAX),
           cam("@falling-0.05", [0, 3, 30, 92, 0, 0, 190, 12, 84], ["@falling+0.7", 2, 27, 80, 0, 0, 104, -10, 96, "in"])])


def tug(back, base, start=None):
    """Ben yanks the hand: back = to three o'clock (gravity off), else one past (gravity on)."""
    m0, m1 = (FWD, 0) if back else (0, FWD)
    return ([[0, m0], [base, m0], [base + "+0.09", m1, "over"]], [[0, *hang(m0, not back)], [base, *hang(m0, not back)]] + swing(base, m0, m1, back, .3))


# 28
P, M = clock((c := tug(True, "@hand"))[0])
beat("So I pulled the hand back.", look="aerial", props=P, do=[face(ME, "angry"), face(ME, "furious", "@pulled"), face(ME, "pain", "@hand")], move={**M, ME: c[1]}, limbs={ME: [[0, GRIP]]}, flail={ME: ["@pulled", END, 10]},
     cams=[cam(0, [0, -4.6, -25.6, 58, -1.4, -34, 58.6, 9, 60], ["@hand-0.02", -3.4, -26.6, 58.4, -1.4, -34, 59, -4, 52, "smooth"], ["@hand+0.1", 1, -20.5, 60, -0.3, -34, 60, 8, 64, "slam"], [1.5, 1, -20, 60, -0.3, -34, 60, 5, 64, "lin"])])
STOP = 100
beat("They stopped.", look="aerial", props=SKY, do=[face(k, "scream") for k in AROUND] + [face(k, "shock", "@stopped+0.1") for k in AROUND], move=fall([[0, 130], ["@stopped", 100, "lin"], ["@stopped+0.1", 97.6, "out"], ["@stopped+0.4", 100, "smooth"], [1.2, 100.4, "lin"]]), limbs=LIMB, flail={k: [-1, "@stopped", 28] for k in AROUND},
     cams=[cam(0, [0, 5, 32, 54, 0, 4, 84, -10, 88], ["@stopped", 4, 30, 52, 0, 4, 82, 4, 82, "lin"], ["@stopped+0.12", 3.4, 27, 56, 0, 6, 80, 0, 68, "slam"]),
           cam("@stopped+0.45", [0, 14.5, 17, 85, 9, 6, 86.4, 0, 48], [1.2, 14, 16, 85, 9, 6, 86.4, 0, 46, "lin"])])
# 30
P, M = clock((c := tug(False, "@forward"))[0])
beat("Forward.", look="aerial", props=P, do=[face(ME, "furious"), face(ME, "scream", "@forward+0.1")], move={**M, ME: c[1]}, limbs={ME: [[0, GRIP]]}, flail={ME: [0, END, 12]},
     cams=[cam(0, [0, 5, -24, 57, -0.6, -34, 58, 12, 64], ["@forward+0.12", 4, -22, 56.4, -1, -34, 58, -6, 66, "slam"], [0.9, 3.6, -21, 56, -1, -34, 58, -8, 66, "lin"])])
beat("They dropped.", look="aerial", props=SKY, do=SCREAM, move=fall([[0, 100], ["@dropped-0.08", 100], ["@dropped+0.6", 66, "g"]]), limbs=LIMB, flail=WILD,
     cams=[cam(0, [0, 9.5, 15, 84, 8, 6, 86.4, -6, 60], ["@dropped-0.08", 9.4, 14, 84, 8, 6, 86.4, 3, 56, "lin"], ["@dropped+0.3", 9, 14, 75, 6, 6, 78, 12, 84, "smooth"], ["@dropped+0.6", 7, 15, 45, 4, 6, 56, -10, 92, "lin"])])
P, M = clock((c := tug(True, "@back"))[0])
beat("Back.", look="aerial", props=P, do=[face(ME, "furious"), face(ME, "pain", "@back+0.1")], move={**M, ME: c[1]}, limbs={ME: [[0, GRIP]]}, flail={ME: [0, END, 12]},
     cams=[cam(0, [0, -5.6, -23, 60, -0.8, -34, 59.4, -12, 66], ["@back+0.12", -4.4, -21, 61, -0.3, -34, 60, 6, 66, "slam"], [0.8, -4, -20.4, 61, -0.3, -34, 60, 8, 66, "lin"])])
beat("They stopped.", look="aerial", props=SKY, do=[face(k, "scream") for k in AROUND] + [face(k, "sus", "@stopped+0.1") for k in AROUND], move=fall([[0, 82], ["@stopped", 60, "lin"], ["@stopped+0.1", 58, "out"], ["@stopped+0.4", 60, "smooth"], [1.0, 60.2, "lin"]]), limbs=LIMB, flail={k: [-1, "@stopped", 28] for k in AROUND},
     cams=[cam(0, [0, 6, 24, 30, 2, 9, 46, 10, 84], ["@stopped", 5, 22, 30, 2, 9, 37, -4, 80, "lin"], ["@stopped+0.12", 1.5, 22, 27, 2.4, 11, 36, 0, 62, "slam"], [1.0, 1.5, 21, 27, 2.4, 11, 36, 0, 60, "lin"])])
# 34
P, M = clock((c := tug(False, "@drop"))[0])
beat("Drop.", look="aerial", props=P, do=[face(ME, "scream")], move={**M, ME: c[1]}, limbs={ME: [[0, GRIP]]}, flail={ME: [0, END, 14]}, cams=[cam(0, [0, 3, -26, 60, -.6, -34, 59.4, 14, 66], ["@drop+0.12", 2, -23, 58.6, -.8, -34, 58, -8, 68, "slam"], [.7, 2, -22.6, 58, -.8, -34, 58, -10, 68, "lin"])])
beat("Stop.", look="aerial", props=SKY, do=[face(k, "shock") for k in AROUND], move=fall([[0, 50], ["@stop+0.05", 40, "lin"], ["@stop+0.15", 38.4, "out"], ["@stop+0.4", 40, "smooth"], [.8, 40, "lin"]]), limbs=LIMB, flail={k: [-1, "@stop", 28] for k in AROUND},
     cams=[cam(0, [0, -6, 26, 3, 0, 8, 22, -12, 84], ["@stop+0.05", -5, 24, 2, 0, 8, 17, 4, 78, "lin"], ["@stop+0.18", -4, 23, 3, 0, 8, 17, 0, 72, "slam"])])
P, M = clock((c := tug(False, "@drop"))[0])
beat("Drop.", look="aerial", props=P, do=[face(ME, "scream")], move={**M, ME: c[1]}, limbs={ME: [[0, GRIP]]}, flail={ME: [0, END, 14]}, cams=[cam(0, [0, -4, -25, 57, -.6, -34, 59.4, -14, 66], ["@drop+0.12", -3, -22, 58, -.8, -34, 58, 9, 68, "slam"], [.7, -3, -21.6, 58, -.8, -34, 58, 11, 68, "lin"])])
# 37  a hand above the road
LOW = {"mom": [-4.6, 2.4, -10], "fogg": [4.8, -1.4, 20], MAX: [0.2, 1.2, 0], "teacher": [6.6, 0.6, 24], "lily": [-2.6, -2.2, 0]}
NEAR = {k: (p[0], p[1], (-16, 18, 0, 24, -20)[i], 70, 0) for i, (k, p) in enumerate(LOW.items())}
CARS = [prop("car_red", [0, 0, 0], "a"), prop("car_blue", [0, 0, 0], "b"), SOFA]
SO = [-9.4, 0.4]
beat("Stop.", props=CARS, do=[face(k, "scream") for k in LOW] + [face(k, "shock", "@stop+0.1") for k in LOW] + [face("gran", "shock")],
     move={**{k: [[0, x, y, 12 + z / 60, yw, p, r], ["@stop+0.05", x, y, 2.6, yw, p, r, "lin"], ["@stop+0.12", x, y, 1.9, yw, p, r, "out"], [.7, x, y, 2.5, yw, p, r, "smooth"]] for z, (k, (x, y, yw, p, r)) in enumerate(NEAR.items())},
           "a": [[0, 9, -12, 11, 70, 10, 0], ["@stop+0.05", 9, -12, 1.4, 70, 6, 0, "lin"], [.7, 9, -12, 1.6, 70, 6, 0]], "b": [[0, -8, -14, 13, 110, -8, 0], ["@stop+0.05", -8, -14, 1.8, 110, -5, 0, "lin"], [.7, -8, -14, 2, 110, -5, 0]],
           **gran_sofa([[0, *SO, 11, -20, 0, 0], ["@stop+0.05", *SO, 1.4, -20, 0, 0, "lin"], [.7, *SO, 1.6, -20, 0, 0]])},
     limbs={**{k: [[0, {**STAR, "head.nod": -58}]] for k in LOW}, "gran": [[0, SIT]]}, flail={k: [-1, "@stop", 30] for k in LOW},
     cams=[cam(0, [0, 3, 15, 2.4, 0, 0, 7, -10, 78], ["@stop+0.05", 2, 14, 3.0, 0, 0, 2.6, 4, 72, "lin"], ["@stop+0.16", 1, 12.5, 3.6, 0, 0, 2.6, 0, 66, "slam"])])
# 38
beat("All the way to the ground.", props=CARS, place=LOW, do=[face(k, "worried") for k in LOW] + [do(k, "fall", "@ground+%.2f" % (.03 * i), face="dizzy") for i, k in enumerate(("mom", "fogg", "lily", "teacher", MAX))] + [face("gran", "worried"), face("gran", "joy", "@ground")],
     move={"a": [["@ground-0.12", 9, -12, 1.6, 70, 6, 0], ["@ground", 9, -12, .1, 70, 0, 0, "g"]], "b": [["@ground-0.12", -8, -14, 2, 110, -5, 0], ["@ground", -8, -14, .1, 110, 0, 0, "g"]], **gran_sofa([["@ground-0.12", *SO, 1.6, -20, 0, 0], ["@ground", *SO, .16, -20, 0, 0, "g"]])}, limbs={"gran": [[0, SIT]]},
     cams=[cam(0, [0, 5, 14, 3.4, 0, 0, 3.2, 6, 64], ["@ground-0.05", 1, 13, 3.2, 0, 0, 3.0, -2, 60, "smooth"], ["@ground+0.1", 0.6, 14, 4.0, 0, 0, 2.4, 5, 68, "slam"], ["@ground+0.7", 0.4, 14.4, 4.4, 0, 0, 2.2, 3, 68, "lin"])])
# 39
P, M = clock([[0, FWD]])
RING = {MAX: [-3.4, 2.6, -24], "mom": [3.7, 2.4, 26], "teacher": [-6.4, 0, -36], "gran": [6.6, -0.4, 36], "fogg": [-3.4, -3.2, -10], "lily": [3.2, -3.4, 12], "zoe": [0, -4.6, 0]}
beat("Everyone was safe. I was a hero.", props=P, place={ME: [0, 1.4, 0], **RING},
     do=[do(k, "jump", "@everyone+%.2f" % (.05 + .07 * i), height=1.6) for i, k in enumerate(RING)] + [do(k, "pose", 0.05, pose="both_arms_up", face="joy", keep=True) for k in RING]
     + [do(k, "hop", "@was#2%+.2f" % (.06 * i)) for i, k in enumerate(RING)] + [face(ME, "happy"), do(ME, "pose", "@hero-0.05", pose={"rarm.swing": 172, "larm.swing": -10, "larm.raise": 40, "head.nod": -8}, face="smug", keep=True)],
     move=M, fx=[["sparkle", "@hero", {"pos": [0, 1.4, 7.6], "n": 8, "area": 3.5}]],
     cams=[cam(0, [0, 6, 11.5, 1.0, 0, 0, 5.0, 10, 84], ["@i-0.03", -1, 12, 1.2, 0, 0, 5.4, -4, 82, "smooth"]),
           cam("@i-0.02", [0, 0.6, 12, 0.9, 0, 1, 5.4, -9, 66], ["@hero", 0.3, 8.8, 1.2, 0, 1, 5.4, 4, 66, "slam"], ["@hero+0.8", 0.2, 8.2, 1.2, 0, 1, 5.4, 7, 66, "lin"])])
# 40
beat("Then my teacher said, \"Where's the school bus?\"", props=P, place={"teacher": [0, 1, 0], ME: [3.2, -1.6, 14], MAX: [-3.2, -1.8, -14]},
     do=[face("teacher", "neutral"), do("teacher", "look", "@said", turn=26), do("teacher", "look", "@where's", turn=0), face("teacher", "talk", "@where's"), do("teacher", "pose", "@bus-0.05", pose="shrug", face="worried", keep=True), face(ME, "happy"), face(MAX, "joy"), face(ME, "neutral", "@bus+0.15"), face(MAX, "neutral", "@bus+0.25")],
     move=M, cams=[cam(0, [0, 0.4, 14, 3.6, 0, 0, 4.0, 0, 52], ["@where's-0.03", 0.4, 13.4, 3.6, 0, 0, 4.0, 0, 52, "lin"]), cam("@where's-0.02", [0, 0, 7.4, 4.4, 0, 1, 4.4, 0, 48], [2.8, 0, 6.8, 4.4, 0, 1, 4.4, 0, 46, "lin"])])
# 41
LOOK = {ME: [1.5, 2.2, 0], MAX: [-1.6, 2.0, 0], "teacher": [4.4, .4, 8], "gran": [-4.6, .2, -8], "mom": [.2, -1.6, 0]}
beat("And we all looked up.", props=P + [prop("bus", [0, 0, 0], "bus")], place=LOOK,
     do=[face(k, "neutral") for k in LOOK] + [do(k, "look", "@looked+%.2f" % (.05 * i), nod=-46) for i, k in enumerate(LOOK)] + [face(k, "worried", "@up") for k in LOOK] + [face(k, "terror", "@up+0.8") for k in LOOK],
     move={**M, "bus": [[0, 0, -6, 330, 70, 30, 14], ["@up+0.4", 0, -4, 250, 74, 30, 14, "lin"], [2.62, 0, 1, 9.5, 84, 56, 8, "g"]]},
     cams=[cam(0, [0, 0, 11.5, 3.2, 0, 1, 4.4, 0, 60], ["@up+0.35", 0, 9.4, 2.8, 0, 1, 4.7, 0, 58, "smooth"]),
           cam("@up+0.36", [0, 0, 10, 1.2, 0, 0, 22, -8, 92], [2.7, 0, 8, 0.9, 0, 0, 20, 8, 96, "in"])])

if __name__ == "__main__":
    cast = {k: k for k in ("ben", "kai", "mom", "teacher", "fogg", "lily", "theo", "zoe")} | {"gran": "grandma", "pizza": "pizza_guy"}
    for b in BEATS:                                       # everybody who moves needs a place
        names = set(b.get("move", {})) & set(cast)
        for n in names - set(b.get("place", {})):
            b.setdefault("place", {})[n] = [*b["move"][n][0][1:3], 0]
    json.dump(dict(cast=cast, beats=BEATS), open(sys.argv[1] + "/plan.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
    print(len(BEATS), "beats")
