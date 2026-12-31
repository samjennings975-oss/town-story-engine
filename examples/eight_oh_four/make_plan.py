"""Writes plan.json for "8:04": everyone on Earth disappeared, except me.

    python examples/eight_oh_four/make_plan.py bounce/clips/eight_oh_four

Times are given as words, as in examples/donkey_ice/make_plan.py ("@gone+0.2").
Colour tells the story: red for the flash, grey for the world he is alone in, warm for the world with everybody in it.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "donkey_ice"))
import make_plan as D  # noqa: E402

BEATS = D.BEATS
BEATS.clear()
shot, do, box = D.shot, D.do, D.box
STREET, HOME, HALL, PARK, KITCHEN, COUNTER, HILL, ROOM = "school_front", "driveway", "school_hall", "park", "kitchen", "kitchen_counter", "radio_hill", "radio_room"
RED, GREY, HGREY, RGREY, WARM, DAYROOM = "red_sky", "lonely", "hall_lonely", "room_lonely", "room", "studio_day"
L, M = "leo", "mum"


def beat(text, set_, life=(0, 0), **k):
    D.beat(text, set_, **k)
    BEATS[-1]["life"] = list(life)


def prop(kind, pos, **k):
    return dict(prop=kind, pos=pos, **k)


def ring(t0, t1, x, y, r0, r1, z=0.2, kind="red_ring", **k):
    """A circle growing from radius r0 to r1."""
    return prop(kind, [x, y, z], path=[[t0, x, y, 0, z, 0, r0], [t1, x, y, 0, z, 0, r1]], show=t0, hide=t1, **k)


def notes(t0, t1, x, y, z, n=4, every=0.55, side=1):
    """Music notes floating up out of a radio, one after the other (t0 in seconds from the start of the beat)."""
    out = []
    for i in range(n):
        a = t0 + i * every
        if a >= t1 - 0.1:
            break
        b = a + 1.7
        path = [[a + u * 1.7, x + side * (0.5 + 1.5 * u) + 0.35 * (-1) ** (i + j), y + 0.4 * u, 12 * (-1) ** j, z + 3.0 * u, 0, 0.55 + 0.45 * min(1, u * 3)] for j, u in enumerate((0, 0.25, 0.5, 0.75, 1.0))]
        out.append(prop("music_note", [x, y, z], name="note%d" % i, path=path, show=a, hide=min(b, t1)))
    return out


def shake(kind, x, y, z, yaw, t0, t1, amt=0.05, **k):
    n = int((t1 - t0) / 0.08)
    return prop(kind, [x, y, z], yaw=yaw, path=[[0, x, y, yaw, z]] + [[t0 + i * 0.08, x, y, yaw + (1.6 if i % 2 else -1.6), z + (amt if i % 2 else 0)] for i in range(n)] + [[t1, x, y, yaw, z]], **k)


# 0 ---------------------------------------------------------------------------------------------- the hook: red sky
KIDS = {"jax": [-6.0, -6.5, -80], "tess": [5.6, -2.0, 80], "ben": [-4.4, 1.0, -20], "kai": [6.0, -11, 70], "nora": [-13, -6.5, -70], "teacher": [5.4, 1.0, 10]}
beat("At 8:04, the sky turned red,", STREET, look=RED, place={L: [0, 2.6, 0], **KIDS},
     do=[do("jax", "run", 0, to=[22, -6.5]), do("tess", "run", 0, to=[-20, -2.0]), do("ben", "shock", 0.1), do("kai", "run", 0, to=[-20, -11]), do("nora", "run", 0, to=[16, -6.5]),
         do("teacher", "pose", 0, pose="hands_on_head", face="scream", keep=True), do(L, "face", 0, face="shock"), do(L, "look", 0, nod=-18), do(L, "look", "@turned", turn=24, nod=-10), do(L, "face", "@red", face="terror")]
     + [do(k, "face", 0, face=f) for k, f in (("jax", "scream"), ("tess", "terror"), ("ben", "scream"), ("kai", "terror"), ("nora", "scream"))],
     signs=[dict(text="8:04", pos=[0, -6, 13.2], show=0.0, size=2.6, color="#ff3b30", sfx="ui_error")],
     props=[ring(0, 1.1, 0, -60, 6, 60, name="glow1"), ring("@turned", "@red+0.6", 0, -60, 4, 62, name="glow2")],
     frames=[box("street", [0, -1, 0], [12, 5, 14.5])],
     shots=[shot(0, "prop:street", 0.74, 0, "ground"), shot("@turned-0.05", L, "medium", 14, "ground")],
     sfx=[["thud", 0, 0.9], ["rise", 0, 0.8], ["whoosh", 0.05, 0.8]], fx=[["flash", 0, {"color": "#ff3020", "half": 3, "peak": 0.55, "frames": 8}]])
# 1
CROWD = {"tess": [-4.8, 0.6, -30], "ben": [-2.9, -4.4, 10], "teacher": [2.9, -4.4, -10], "kai": [4.8, 0.6, 30], "nora": [-7.6, -4.8, -20], "jax": [7.6, -4.8, 30]}
GONE = [("nora", "@everyone+0.05"), ("jax", "@everyone+0.22"), ("tess", "@on"), ("kai", "@earth"), ("ben", "@disappeared"), ("teacher", "@disappeared+0.24")]
beat("and everyone on Earth disappeared.", STREET, look=RED, place={L: [0, 1.6, 0], **CROWD},
     do=[do(L, "face", 0, face="shock"), do(L, "look", "@everyone", turn=40), do(L, "look", "@on", turn=-40), do(L, "look", "@disappeared", turn=36), do(L, "pose", "@disappeared+0.3", pose="hands_on_head", face="terror", keep=True)]
     + [do(k, "shock", 0) for k in CROWD] + [do(k, "vanish", t) for k, t in GONE],
     props=[prop("soccer_ball", [6.8, 1.4, 0], name="ball", path=[[0, 4.6, 2.6, 0, 2.2], ["@earth", 4.6, 2.6, 0, 2.2], ["@earth+0.22", 4.5, 2.7, 0, 0], ["@earth+0.36", 4.3, 2.8, 0, 0.7], ["@earth+0.5", 4.1, 2.9, 0, 0], ["@earth+1.3", 3.2, 3.2, 0, 0]])],
     frames=[box("row", [0, -0.5, 0], [13.5, 5, 9])],
     shots=[shot(0, "prop:row", 0.5, 0, "chest", amount=0.5)],
     fx=[["flash", t, {"color": "#ff5030", "half": 1, "peak": 0.3, "frames": 3}] for _k, t in GONE], sfx=[["hit_soft", t, 0.7] for _k, t in GONE])
# 2
beat("Everyone except me.", STREET, look=GREY, place={L: [0, 1.0, 0]},
     do=[do(L, "face", 0, face="worried"), do(L, "look", 0.1, turn=45), do(L, "look", "@except", turn=-45), do(L, "look", "@me", turn=0, nod=6), do(L, "face", "@me", face="shock")],
     props=[prop("soccer_ball", [4.2, 2.4, 0], name="ball")], frames=[box("all alone", [0, -4, 0], [26, 10, 22])],
     shots=[shot(0, L, "medium", -10), shot("@except", "prop:all alone", 0.62, 12, "high", amount=0.4)])
# 3
beat("My mum was waving me off to school.", HOME, place={M: [3.0, -6.5, 10], L: [-2.2, -3.0, 0]},
     do=[do(M, "wave", 0, face="joy"), do(M, "wave", 0.8, face="joy"), do(L, "walk", 0.1, to=[-2.4, 0.6]), do(L, "face", 0, face="happy"), do(L, "wave", "@waving")],
     frames=[box("both", [0.2, -4, 0], [9.6, 6, 8.4])],
     shots=[shot(0, M, "medium", 8), shot("@waving-0.05", "prop:both", 0.46, 4, "chest")])
# 4
SPOT = {M: [2.6, -1.6, 14], L: [-2.8, 0.4, -14]}
PAIR = [box("both", [0, -0.6, 0], [9.0, 4, 8])]
beat("One flash,", HOME, look=RED, place=SPOT,
     do=[do(M, "wave", 0, face="happy"), do(L, "wave", 0, face="happy"), do(M, "face", "@flash", face="shock"), do(L, "face", "@flash", face="shock"), do(M, "vanish", "@flash+0.3")],
     props=[ring(0, "@flash+0.55", 0, -40, 3, 60, name="ring")], frames=PAIR, shots=[shot(0, "prop:both", 0.48, 0, kick="@flash+0.1")],
     fx=[["flash", "@flash+0.25", {"color": "#ff2a18", "half": 3, "peak": 1.0, "frames": 10}]], sfx=[["rise", 0, 0.7], ["thud", "@flash+0.2", 1.0]])
# 5
beat("and she was gone.", HOME, look=GREY, place={L: SPOT[L]},
     do=[do(L, "face", 0, face="shock"), do(L, "turn", "@she", yaw=-70), do(L, "pose", "@gone+0.05", pose={"rarm.swing": 70, "larm.swing": 8, "head.nod": 4}, face="teary", keep=True)],
     frames=PAIR, shots=[shot(0, "prop:both", 0.48, 0), shot("@gone-0.05", L, "close", -34)],
     fx=[["sparkle", 0.02, {"pos": [2.6, -1.6, 2.6], "n": 5, "area": 1.4}]])
# 6
BUS = shake("bus", 0, -26, 0.1, 90, 0, 2.6, 0.12, name="bus")
beat("The school bus was still running.", STREET, look=GREY, place={L: [-13.0, 1.2, -90]},
     do=[do(L, "run", 0, to=[-4.8, -0.6], stop=True), do(L, "face", 0, face="worried"), do(L, "wave", "@still"), do(L, "face", "@running", face="shock")],
     props=[BUS], frames=[box("bus front", [-1.2, -4, 0], [17, 8, 12.5])], shots=[shot(0, "prop:bus front", 0.6, 0, "ground"), shot("@still-0.05", "prop:bus front", 0.66, -16, "ground")],
     fx=[["dust", t, {"pos": [3.4, -9.5, 0.4], "n": 5, "spread": 2.0, "size": 0.6}] for t in (0.1, 0.5, 0.9, 1.3)], sfx=[["metal_heavy", 0.05, 0.25], ["metal", 0.5, 0.2], ["metal", 1.0, 0.2]])
# 7
beat("Nobody was driving it.", STREET, look=GREY, place={L: [4.6, 0.4, 40]},
     do=[do(L, "face", 0, face="shock"), do(L, "backwards", "@driving", dist=3.0, dur=0.9)], props=[BUS],
     frames=[box("windscreen", [0, -10, 3.4], [8.6, 4, 8.4]), box("pair", [2.4, -4, 0], [13.0, 8, 12])],
     shots=[shot(0, "prop:windscreen", 0.55, 0, amount=0.6), shot("@driving", "prop:pair", 0.62, 10, "ground")], sfx=[["metal", 0.1, 0.2], ["metal", 0.7, 0.2]])
# 8
beat("I ran to school. Empty.", HALL, look=HGREY, place={L: [-12, 1.0, -90]},
     do=[do(L, "run", 0, to=[1.0, 1.0], stop=True), do(L, "face", 0, face="worried"), do(L, "turn", "@empty-0.05", yaw=0), do(L, "pose", "@empty", pose="hands_on_head", face="shock", keep=True)],
     frames=[box("hall", [0, 0, 0], [22, 8, 14])], shots=[shot(0, L, 0.44, -40, follow=0.5), shot("@empty-0.08", "prop:hall", 0.62, 34, "high")], sfx=[["thud", "@empty", 0.35]])
# 9
beat("I ran to the park. Empty.", PARK, look=GREY, place={L: [13, 0.6, 90]},
     do=[do(L, "run", 0, to=[-1.4, 1.4], stop=True), do(L, "face", 0, face="worried"), do(L, "turn", "@empty-0.05", yaw=0), do(L, "face", "@empty", face="teary"), do(L, "look", "@empty", nod=12)],
     props=[prop("swing_set", [4.4, -7.0, 0], name="swings")], frames=[box("wide park", [1.6, -5, 0], [17, 8, 13])],
     shots=[shot(0, L, 0.44, 40, follow=0.5), shot("@empty-0.08", "prop:wide park", 0.62, 0, "chest")], sfx=[["thud", "@empty", 0.35]])
# 10
SHOUT = {"arms.swing": [24, 24], "arms.raise": [52, 52], "head.nod": -16, "torso.pitch": -9}
beat("I shouted until my voice broke.", STREET, look=GREY, place={L: [0, 0.6, 0]},
     do=[do(L, "pose", 0, pose=SHOUT, face="scream", keep=True), do(L, "look", "@until", turn=34, nod=-12), do(L, "pose", "@voice", pose=SHOUT, face="scream", keep=True), do(L, "face", "@broke", face="cry")],
     frames=[box("road", [0, -4, 0], [30, 12, 24])], shots=[shot(0, L, "close", 0, "ground", kick=0.1), shot("@until", L, "medium", -30), shot("@voice+0.1", "prop:road", 0.7, -14, "high")])
# 11
beat("Nobody shouted back.", STREET, look=GREY, place={L: [0, 0.6, 0]}, do=[do(L, "sit", 0.05, on="floor", face="sad"), do(L, "face", "@back", face="cry")],
     frames=[box("whole street", [0, -4, 0], [42, 20, 34])], shots=[shot(0, "prop:whole street", 0.7, 0, "high", move="pull", amount=0.5), shot("@back+0.2", L, "medium", 16)])

# ---------------------------------------------------------------------------------------------- the days
def day(text, pos, **k):
    return dict(text=text, pos=pos, size=1.25, color="#ffd23f", sfx="ui_drop", **k)


# 12
beat("Day one, I ate cake for breakfast", KITCHEN, look=RGREY, not_shown={"breakfast": "the cake is his breakfast"}, place={L: [0, 1.0, 0]}, signs=[day("DAY 1", [0, -3.6, 8.6], show=0, hide="@cake-0.05")],
     do=[do(L, "face", 0, face="joy"), do(L, "eat", "@ate-0.1"), do(L, "face", "@cake", face="joy")],
     props=[prop("cake", [0, 0, 3.0], name="cake", scale=1.15, path=[[0, 2.5, 1.0, 0, 3.0], [0.1, 2.5, 1.0, 0, 3.0]])],
     frames=[box("feast", [0.9, 0.6, 0.6], [6.6, 3, 8.6])], shots=[shot(0, "prop:feast", 0.62, 0), shot("@cake-0.05", L, "close", 12)])
# 13
beat("and rode my bike through the school.", HALL, look=HGREY, place={L: [-16, 0.8, -90]},
     do=[do(L, "ride", 0, to=[14, 0.8]), do(L, "face", 0, face="joy")], shots=[shot(0, L, "wide", -42, "chest", follow=True), shot("@through", L, 0.42, -50, "ground", follow=0.5)],
     sfx=[["whoosh", 0, 0.5], ["whoosh", "@through", 0.5]])
# 14
beat("Day ten, I missed being told off.", HALL, look=HGREY, place={L: [-2.0, 0.6, -30], "teacher": [3.4, -0.4, 38]}, signs=[day("DAY 10", [0.6, -2.6, 8.4], show=0, hide="@off-0.05")],
     do=[do("teacher", "point", 0, xy=[-2.0, 1.4], face="angry"), do("teacher", "face", 0, face="angry"), do(L, "face", 0, face="happy"), do(L, "look", 0, turn=10), do("teacher", "vanish", "@told+0.05"),
         do(L, "face", "@told+0.1", face="sad"), do(L, "look", "@off", nod=16)],
     frames=[box("telling", [0.6, 0, 0], [9.0, 4, 9.6])], shots=[shot(0, "prop:telling", 0.6, 0), shot("@off-0.05", L, "medium", 4)])
# 15
SET = [prop("place_setting", [-1.75, -0.7, 3.0], name="plates", yaw=0), prop("place_setting", [1.75, -0.7, 3.0], name="mum's plate", yaw=0)]
beat("Day one hundred, I set the table for two,", KITCHEN, look=RGREY, place={L: [0.0, 1.5, 0]}, signs=[day("DAY 100", [0, -3.6, 8.6], show=0)], not_shown={"table": "the kitchen has it"},
     do=[do(L, "face", 0, face="worried"), do(L, "turn", "@set-0.1", yaw=-60), do(L, "pose", "@set", pose={"rarm.swing": 72, "larm.swing": 60, "head.nod": 14}, keep=True), do(L, "turn", "@two-0.1", yaw=0), do(L, "face", "@two", face="happy")],
     props=[SET[0], dict(SET[1], path=[[0, 1.6, 2.2, 0, 3.6], ["@set", 1.6, 2.2, 0, 3.6], ["@set+0.35", 1.75, -0.4, 0, 3.0]])],
     frames=[box("laid", [0, 0.2, 0], [8.4, 4, 9.6])], shots=[shot(0, "prop:laid", 0.6, 0), shot("@table", "prop:laid", 0.56, 8, "high")], sfx=[["plate", "@table", 0.5]])
# 16
beat("and talked to Mum's empty chair.", KITCHEN, look=RGREY, place={L: [-3.9, -1.2, -62]}, not_shown={"chair": "part of the kitchen"},
     do=[do(L, "sit", 0, on="chair1", face="talk"), do(L, "face", 0.3, face="happy"), do(L, "face", "@empty+0.1", face="sad"), do(L, "look", "@chair+0.25", nod=20)],
     props=SET, frames=[box("for two", [0, -1, 0], [11.5, 4, 8.6])], shots=[shot(0, L, "medium", -14), shot("@mum's-0.05", "prop:for two", 0.5, 0, move="pull", amount=0.25)])

# ---------------------------------------------------------------------------------------------- the radio
RAD, CLK = (-1.4, -7.9, 3.65), (-4.7, -7.9, 3.65)
# 17
beat("But every morning, at exactly 8:04,", COUNTER, look=RGREY, place={L: [3.4, -3.8, 60]},
     do=[do(L, "face", 0, face="sad"), do(L, "look", "@exactly", turn=20), do(L, "face", "@exactly", face="sus")],
     props=[prop("clock_803", list(CLK), name="old clock", hide="@exactly+0.62"), prop("clock_804", list(CLK), name="clock", show="@exactly+0.62"), prop("old_radio", list(RAD), name="radio", yaw=-6)],
     frames=[box("counter", [-3.0, -8, 3.4], [6.6, 2, 4.4])], shots=[shot(0, "prop:counter", 0.42, 0, amount=0.3), shot("@exactly-0.05", "prop:clock", 0.3, 6, punch="@exactly+0.62")],
     sfx=[["ui_toggle", "@morning", 0.4], ["ui_toggle", "@exactly", 0.4], ["ui_confirm", "@exactly+0.62", 0.7]])
# 18
beat("our old radio switched itself on.", COUNTER, look=RGREY, place={L: [2.6, -5.0, 50]},
     do=[do(L, "face", 0, face="sus"), do(L, "shock", "@switched+0.1"), do(L, "backwards", "@on", dist=0.8, dur=0.5)],
     props=[prop("clock_804", list(CLK), name="clock"), prop("old_radio", list(RAD), name="off", yaw=-6, hide="@switched+0.05"),
            shake("old_radio_on", *RAD, -6, 1.0, 1.6, 0.06, name="radio", show="@switched+0.05")],
     frames=[box("pair", [0.6, -6, 0.4], [9.6, 5, 8.4])], shots=[shot(0, "prop:off", 0.34, -8), shot("@switched-0.05", "prop:radio", 0.36, -8, punch="@switched+0.05"), shot("@on-0.05", "prop:pair", 0.55, -6)],
     sfx=[["ui_glitch", "@switched+0.05", 0.7], ["ui_toggle", "@switched+0.05", 0.8]])
# 19
beat("And it played one sad song.", COUNTER, look=RGREY, place={L: [2.6, -4.6, 34]},
     do=[do(L, "face", 0, face="shock"), do(L, "face", "@one", face="teary"), do(L, "look", "@sad", turn=16, nod=10)],
     props=[prop("clock_804", list(CLK), name="clock"), prop("old_radio_on", list(RAD), name="radio", yaw=-6)] + notes(0, 9, -1.6, -7.2, 5.4, 6, 0.4, -0.6),
     frames=[box("pair", [0.4, -6, 0.6], [7.6, 5, 8.6])], shots=[shot(0, "prop:pair", 0.58, -4, amount=0.4), shot("@sad-0.05", L, "close", 22)])
# 20
beat("Mum's favourite.", COUNTER, look=WARM, place={M: [2.0, 3.2, 62], L: [-2.0, 3.2, -62]},
     do=[do(M, "face", 0, face="joy"), do(L, "face", 0, face="joy"), do(L, "hop", 0.25), do(M, "hop", 0.6), do(L, "hop", 0.95), do(M, "hop", 1.3), do(L, "pose", 0.05, pose="both_arms_up", face="joy", keep=True)],
     props=[prop("old_radio_on", list(RAD), name="radio", yaw=-6)] + notes(0, 9, -1.4, -6.6, 6.0, 6, 0.3, -1) + notes(0.15, 9, -1.0, -6.6, 6.0, 6, 0.4, 1),
     frames=[box("dance", [0, 2, 0], [8.4, 4, 9.0])], shots=[shot(0, "prop:dance", 0.6, 0), shot("@favourite+0.75", M, "medium", 20)],
     fx=[["flash", 0, {"color": "#fff0d0", "half": 2, "peak": 0.5, "frames": 6}]])
# 21
beat("Radios don't play themselves.", COUNTER, look=RGREY, place={L: [1.6, -4.4, 50]},
     do=[do(L, "face", 0, face="sus"), do(L, "pose", 0.05, pose="arms_crossed", face="sus", keep=True), do(L, "face", "@themselves", face="shock")],
     props=[prop("clock_804", list(CLK), name="clock"), prop("old_radio_on", list(RAD), name="radios", yaw=-6)] + notes(0, 9, -1.6, -7.2, 5.4, 4, 0.45, -0.6),
     frames=[box("pair", [-0.4, -6, 1.0], [6.8, 5, 7.4])], shots=[shot(0, "prop:pair", 0.58, 2), shot("@themselves-0.05", L, "close", 26)])
# 22
def rings(x, y, z, t0=0.0, n=5, every=0.45, r=26, dur=1.5):
    return [ring(t0 + i * every, t0 + i * every + dur, x, y, 0.6, r, z=z, kind="signal_ring", name="signal%d" % i) for i in range(n)]


beat("Somebody was out there.", HILL, place={L: [-52, 20, 0]}, do=[do(L, "hide", 0)], props=rings(30, -14.5, 74),
     frames=[box("tower", [25, -14, 12], [34, 6, 74])], shots=[shot(0, "prop:tower", 0.86, -6, "ground", amount=0.4)], sfx=[["ui_glitch", 0.1, 0.4], ["rise", 0.1, 0.5]])
BOX = prop("old_radio_on", [0, 0, 1.9], name="radio", scale=0.9, yaw=0, offset=[1.75, 0.25], **{"with": L})
# 23
beat("So on day 365, I followed the signal.", STREET, look=GREY, place={L: [-13, 1.0, -90]}, signs=[day("DAY 365", [-3.2, -3.4, 9.0], show="@day", hide="@i-0.05")],
     props=[BOX], do=[do(L, "carry", 0, to=[17, 1.0]), do(L, "face", 0, face="angry"), do(L, "face", "@followed", face="angry")],
     shots=[shot(0, L, "wide", -22, follow=0.5), shot("@followed-0.05", L, 0.46, -40, "ground", follow=0.5)])
# 24
beat("Past the empty houses.", HOME, look=GREY, place={L: [-15, 24, -90]},
     props=[BOX], do=[do(L, "carry", 0, to=[8, 24]), do(L, "face", 0, face="angry")], shots=[shot(0, L, 0.36, -26, "chest", follow=0.5)])
# 25
SLOPE = [-40, 0, 8, 12]
beat("Up the hill.", HILL, slope=SLOPE, place={L: [-12.5, 0.4, -90]}, props=[BOX], do=[do(L, "carry", 0, to=[2, 0.4]), do(L, "face", 0, face="pain")], frames=[box("climb", [-8.5, 0, 7.0], [15, 4, 11])], shots=[shot(0, "prop:climb", 0.55, -4, "chest")])
# 26
beat("All the way to the radio tower.", HILL, slope=SLOPE, place={L: [7, 1.0, -90]},
     do=[do(L, "carry", 0, to=[13.5, 1.0], stop=True), do(L, "face", 0, face="shock"), do(L, "look", "@radio", turn=20, nod=-26)], props=[BOX] + rings(30, -14.5, 74, 0.2),
     frames=[box("the tower", [22, -8, 12], [36, 12, 74])], shots=[shot(0, L, 0.42, -20, "ground", follow=0.5), shot("@way+0.1", "prop:the tower", 0.88, 0, "ground", amount=0.3)], sfx=[["rise", "@way", 0.5]])

# ---------------------------------------------------------------------------------------------- inside the tower
MIC, DCLK, DRAD, AIR = [-4.5, 1.1, 3.0], [-4.6, -8.3, 6.6], [-5.3, -0.9, 3.0], [3.0, -8.4, 9.3]


def studio(on=True, mic=True, radio=True, clock=True, **k):
    out = [prop("on_air" if on else "on_air_off", AIR, name="on air")]
    if mic:
        out.append(prop("desk_mic", MIC, name="mic", yaw=-60, scale=1.25))
    if radio:
        out.append(prop("old_radio_on" if on else "old_radio", DRAD, name="radio", yaw=-38, scale=1.15))
    if clock:
        out.append(prop("clock_804", DCLK, name="clock", yaw=0, scale=1.15))
    return out


# 27
beat("8:04. The song started.", ROOM, place={L: [-0.6, -0.4, 40]},
     do=[do(L, "face", 0, face="worried"), do(L, "look", 0, turn=14), do(L, "shock", "@song"), do(L, "face", "@started", face="joy")],
     props=[prop("on_air_off", AIR, name="air off", hide="@the"), prop("on_air", AIR, name="on air", show="@the"), prop("desk_mic", MIC, name="mic", yaw=-60, scale=1.25), prop("clock_804", DCLK, name="clock", yaw=0, scale=1.15),
            prop("old_radio", DRAD, name="off", yaw=-38, scale=1.15, hide="@the"), prop("old_radio_on", DRAD, name="radio", yaw=-38, scale=1.15, show="@the")] + notes(1.2, 9, -5.0, -0.4, 5.2, 5, 0.3, 0.8),
     frames=[box("desk", [-2.8, -1, 2.4], [7.2, 4, 7.0])], shots=[shot(0, "prop:clock", 0.2, 6, amount=0.5), shot("@the-0.05", "prop:desk", 0.56, 0), shot("@started+0.3", L, "medium", 22)], sfx=[["ui_confirm", 0.02, 0.6], ["ui_toggle", "@the", 0.7]])
# 28
beat("But this time, it stopped.", ROOM, place={L: [-0.6, -0.4, 40]},
     do=[do(L, "face", 0, face="happy"), do(L, "face", "@stopped", face="shock"), do(L, "look", "@stopped", turn=18, nod=10)],
     props=studio() + notes(0, 1.0, -5.0, -0.4, 5.2, 3, 0.25, 0.8), frames=[box("desk", [-2.8, -1, 2.4], [7.2, 4, 7.0])],
     shots=[shot(0, "prop:desk", 0.54, 0), shot("@stopped-0.05", L, "close", 26)], sfx=[["ui_scratch", "@stopped", 0.9]])
# 29
beat("And I heard a voice.", ROOM, place={L: [-0.6, -0.4, 52]},
     do=[do(L, "face", 0, face="shock"), do(L, "walk", 0.05, to=[-2.4, 0.2], stop=True), do(L, "look", "@voice", turn=12, nod=14)],
     props=studio(), frames=[box("lean", [-3.4, -0.6, 2.2], [6.2, 4, 6.0])], shots=[shot(0, "prop:lean", 0.5, 4, amount=0.6)])
# 30
beat("This song is for my son, Leo.", ROOM, place={L: [-2.2, 0.2, 48]},
     do=[do(L, "face", 0, face="shock"), do(L, "look", 0, turn=10, nod=12), do(L, "face", "@son", face="teary"), do(L, "look", "@leo", turn=0, nod=-4), do(L, "face", "@leo+0.1", face="shock")],
     props=studio() + [ring(0.05 + 0.5 * i, 0.05 + 0.5 * i + 0.9, -5.0, 0.0, 0.3, 2.4, z=4.1, kind="signal_ring", name="wave%d" % i) for i in range(2)],
     frames=[box("speaker", [-5.2, -0.6, 2.8], [4.4, 2, 3.6])], shots=[shot(0, "prop:speaker", 0.4, -14, amount=0.4), shot("@my-0.05", L, "close", 26, amount=0.5)])
# 31
beat("One year ago today, there was a red flash,", ROOM, look=DAYROOM, place={M: [-1.2, 0.2, 40]},
     do=[do(M, "pose", 0, pose="hold_forward", face="sad", keep=True), do(M, "face", 0, face="sad"), do(M, "face", "@red", face="teary"), do(M, "look", "@today", nod=8)],
     props=studio(radio=False, clock=False) + [prop("missing_poster", [-2.0, 2.0, 1.5], name="poster", yaw=14, scale=0.85)], frames=[box("mum on air", [-2.4, 0, 1.6], [6.6, 3, 6.4])],
     shots=[shot(0, "prop:mum on air", 0.52, 2, amount=0.4), shot("@was-0.05", M, "close", 24)], fx=[["flash", 0, {"color": "#fff0d0", "half": 2, "peak": 0.45, "frames": 6}]])
# 32
beat("and he disappeared.", ROOM, look=DAYROOM, place={M: [-1.2, 0.2, 20]}, do=[do(M, "pose", 0, pose="hold_forward", face="cry", keep=True), do(M, "look", 0.1, nod=18)],
     props=studio(radio=False, clock=False) + [prop("missing_poster", [-1.7, 2.2, 2.2], name="poster", yaw=6, scale=1.25)], frames=[box("sheet", [-1.7, 2.0, 2.0], [3.2, 1, 3.6])],
     shots=[shot(0, "prop:sheet", 0.48, 6, amount=0.5)])
# 33
beat("That's when I realised.", ROOM, place={L: [-2.2, 0.2, 10]}, do=[do(L, "face", 0, face="shock"), do(L, "look", 0, turn=0, nod=0), do(L, "face", "@realised", face="terror")], props=studio(), shots=[shot(0, L, "close", 8, amount=1.0)], sfx=[["rise", 0, 0.7]])
# 34
TOWN = {"jax": [-4.8, 0.6, -20], "tess": [-2.7, -4.6, 0], "ben": [4.8, 0.6, 20], "kai": [2.7, -4.6, 0], "nora": [-8.2, -4.8, -10], "teacher": [8.2, -4.8, 0]}
beat("The world never ended.", STREET, look="day", place={L: [0, 1.6, 0], **TOWN}, life=[3, 1],
     do=[do(L, "face", 0, face="shock"), do(L, "hide", "@never-0.1"), do("jax", "wave", 0, face="joy"), do("tess", "laugh", 0), do("ben", "hop", 0.3), do("kai", "wave", 0.3, face="joy"), do("nora", "hop", 0.7), do("teacher", "wave", 0.5)]
     + [do(k, "face", 0, face="joy") for k in TOWN],
     props=[prop("soccer_ball", [4.2, 2.4, 0], name="ball", path=[[0, 4.2, 2.4, 0, 0], [0.5, 1.0, 2.6, 0, 2.2], [1.0, -2.4, 2.4, 0, 0], [1.6, -5.4, 2.0, 0, 1.5]])],
     frames=[box("row", [0, -0.5, 0], [13.5, 5, 9])], shots=[shot(0, "prop:row", 0.5, 0, "chest", move="pull", amount=0.6)], fx=[["flash", 0, {"color": "#ffffff", "half": 3, "peak": 0.8, "frames": 9}]], sfx=[["thud", 0, 0.7], ["whoosh", 0, 0.7]])
# 35
beat("Everyone was still there.", PARK, look="day", life=[4, 2], place={"ben": [-4.4, -2.4, -20], "zoe": [4.6, -2.4, 20], M: [0.2, 1.6, 0]},
     do=[do("ben", "face", 0, face="joy"), do("ben", "wave", 0.1, face="joy"), do("zoe", "face", 0, face="joy"), do("zoe", "hop", 0.2), do("zoe", "hop", 0.7), do(M, "face", 0, face="sad"), do(M, "pose", 0, pose="hold_forward", face="sad", keep=True)],
     props=[prop("missing_poster", [0.2, 3.5, 1.25], name="poster", yaw=0, scale=0.95)], frames=[box("day out", [0, 0.6, 0], [10.2, 4, 8.6]), box("her", [0.2, 2.4, 1.6], [4.0, 2, 5.2])],
     shots=[shot(0, "prop:day out", 0.52, 0), shot("@still+0.1", "prop:her", 0.52, 0, amount=0.5)])
# 36
beat("I was the one", HOME, look=RED, place=SPOT,
     do=[do(M, "wave", 0, face="happy"), do(L, "wave", 0, face="happy"), do(M, "face", "@the", face="shock"), do(L, "face", "@the", face="shock"), do(L, "vanish", "@one+0.12")],
     props=[ring(0, "@one+0.3", 0, -40, 3, 60, name="ring")], frames=PAIR, shots=[shot(0, "prop:both", 0.48, 0, kick="@one")],
     fx=[["flash", "@one+0.08", {"color": "#ff2a18", "half": 3, "peak": 1.0, "frames": 10}]], sfx=[["rise", 0, 0.7], ["thud", "@one+0.05", 1.0]])
# 37
beat("who disappeared.", HOME, look="day", place={M: SPOT[M]},
     do=[do(M, "face", 0, face="shock"), do(M, "turn", 0.1, yaw=60), do(M, "run", 0.35, to=[-1.6, 0.6], stop=True), do(M, "turn", "@disappeared+0.7", yaw=0), do(M, "pose", "@disappeared+0.8", pose="hands_on_face", face="cry", keep=True)],
     frames=PAIR, shots=[shot(0, "prop:both", 0.48, 0), shot("@disappeared+0.72", M, "medium", 8)], fx=[["sparkle", 0.02, {"pos": [-2.8, 0.4, 2.6], "n": 5, "area": 1.4}]])
# 38
TALK = {"rarm.swing": 86, "rarm.twist": 12, "larm.swing": 6, "head.nod": 6}
beat("I grabbed the microphone. \"Mum?\"", ROOM, place={L: [0.0, 0.8, 60]},
     do=[do(L, "face", 0, face="shock"), do(L, "run", 0, to=[-2.2, 0.8], stop=True), do(L, "hold", "@microphone-0.1", item="hand_mic"), do(L, "turn", "@microphone", yaw=16), do(L, "pose", "@microphone+0.1", pose=TALK, face="teary", keep=True), do(L, "face", "@mum", face="talk"), do(L, "face", "@mum+0.5", face="teary"), do(L, "face", "@microphone", face="teary")],
     props=studio(mic=False) + [prop("desk_mic", MIC, name="microphone", yaw=-60, scale=1.25, hide="@microphone-0.1")],
     frames=[box("reach", [-2.6, 0.2, 1.4], [6.8, 3, 6.4])], shots=[shot(0, "prop:reach", 0.52, 2, kick="@microphone-0.1"), shot("@mum-0.12", L, "close", 12, amount=0.6)], sfx=[["metal", "@microphone-0.1", 0.6]])
# 39
beat("The radio went quiet.", ROOM, place={L: [-0.3, 0.4, 34]}, do=[do(L, "hold", 0, item="hand_mic"), do(L, "pose", 0.03, pose=TALK, face="teary", keep=True), do(L, "face", "@quiet", face="worried")],
     props=[prop("on_air_off", AIR, name="on air"), prop("clock_804", DCLK, name="clock", yaw=0, scale=1.15), prop("old_radio_on", DRAD, name="radio", yaw=-38, scale=1.15, hide="@quiet"), prop("old_radio", DRAD, name="off", yaw=-38, scale=1.15, show="@quiet")],
     frames=[box("silence", [-2.6, -0.4, 1.6], [7.4, 4, 6.4])], shots=[shot(0, "prop:radio", 0.3, -20, amount=0.3), shot("@quiet+0.15", "prop:silence", 0.5, 4)], sfx=[["ui_toggle", "@quiet", 0.8]])
# 40
beat("And then...", ROOM, place={L: [0.2, 0.4, 0]}, do=[do(L, "face", 0, face="sad"), do(L, "look", 0.1, nod=20), do(L, "look", 1.55, nod=-4, turn=20), do(L, "face", 1.55, face="shock")],
     props=[prop("on_air_off", AIR, name="air off", hide=1.5), prop("on_air", AIR, name="on air", show=1.5), prop("old_radio", DRAD, name="off", yaw=-38, scale=1.15, hide=1.5), prop("old_radio_on", DRAD, name="radio", yaw=-38, scale=1.15, show=1.5)],
     frames=[box("alone", [-1.6, -2, 0], [13, 6, 11.5])], shots=[shot(0, "prop:alone", 0.6, 0, move="push", amount=0.8), shot(1.45, "prop:radio", 0.32, -20)], sfx=[["ui_glitch", 1.5, 0.7], ["ui_toggle", 1.5, 0.8]])
# 41
beat("\"Leo?\"", ROOM, look=DAYROOM, place={M: [-2.0, 0.6, 16]}, do=[do(M, "look", 0, nod=16), do(M, "face", 0, face="sad"), do(M, "look", 0.08, nod=-4), do(M, "shock", 0.08), do(M, "face", 0.75, face="teary")],
     props=studio(radio=False, clock=False), shots=[shot(0, M, "close", 14, amount=0.9)])

NAMES = {L: "red", M: "mom", "teacher": "teacher", **{k: k for k in ("jax", "tess", "ben", "kai", "nora", "zoe")}}
plan = dict(cast=NAMES, beats=BEATS)
for k in (1, 2, 5, 8, 12, 15, 17, 19, 24, 27, 38, 40, 41):       # words lower down: a face or a clock is in the middle
    BEATS[k]["caption_y"] = 0.8
for k in (31, 32, 35):              # words at the top: the poster fills the rest
    BEATS[k]["caption_y"] = 0.15
if __name__ == "__main__":
    json.dump(plan, open(sys.argv[1] + "/plan.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
    print(len(BEATS), "beats")
