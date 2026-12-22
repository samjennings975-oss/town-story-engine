"""Writes plan.json for "Drawings Come Alive" (the staging is long and repetitive, so it is built here).
    python examples/drawings_alive/make_plan.py bounce/clips/drawings_alive"""
import json
import os
import random
import sys

beats = []


def beat(text, set_, place=None, do=(), creatures=(), shots=(), **kw):
    b = dict(text=text, set=set_, place=place or {}, do=[], turkeys=list(creatures), life=[0, 0], shots=[])
    for d in do:
        who, verb, at, *rest = d
        b["do"].append(dict(who=who, do=verb, at=at, **(rest[0] if rest else {})))
    for s in shots:
        at, on, size, az, *rest = s
        b["shots"].append(dict(dict(at=at, on=on, size=size, az=az, world_az=True, height="chest"), **(rest[0] if rest else {})))
    b.update(kw)
    beats.append(b)


def cr(id_, style, x, y, yaw=0, **kw):
    return dict(id=id_, style=style, at=[x, y, yaw], **kw)


def fr(name, x, y, z, sx, sy, sz):
    return dict(name=name, pos=[x, y, z], size=[sx, sy, sz])


def pr(prop, x, y, z=0.0, **kw):
    return dict(prop=prop, pos=[x, y, z], **kw)


HOLD = 99
NOTDRAWN = {"draw": "the living drawing itself is on screen", "drew": "the living drawing itself is on screen",
            "drawing": "the drawings are on screen"}
# the viewer's right is -x; yaw 0 faces the camera
# ---------------------------------------------------------------- hook
beat("In this town, whatever you draw comes alive.", "park", {"max": [7, 1.5, 90], "mia": [-9, -7, 0], "theo": [-25.5, -6, -30]},
     [("max", "run", 0, dict(to=[-22, 1.5])), ("max", "face", 0, dict(face="scream")),
      ("mia", "face", 0, dict(face="shock")), ("theo", "face", 0, dict(face="shock")),
      ("max", "turn", "w5-0.05", dict(yaw=-50)), ("max", "shock", "w5+0.15")],
     [cr("d", "doodle_dog", 11.4, 1.0, 90, walk=[[0, -16.2, 0.4], [1.62, -16.8, 1.6]], speed=17.5, scale=1.15, talk=[[0, "w3"], ["w5", "w7"]])],
     [(0, "max", "wide", 36, dict(follow=True)), ("w3", "max", "wide", 24, dict(follow=True)),
      ("w5", "prop:caught", "wide", 4, dict(punch="w6"))],
     frames=[fr("caught", -19.4, 1.2, 0, 8.4, 3, 5)], life=[0, 0], not_shown=NOTDRAWN,
     sfx=[["whoosh", 0, 0.6]])
beat("Max can't draw.", "park", {"max": [2.6, 0.5, -18]},
     [("max", "draw", 0, dict(item="pencil", until="w2+0.5")), ("max", "face", 0, dict(face="happy")),
      ("max", "face", "w2+0.4", dict(face="worried"))],
     [cr("d", "doodle_dog", -2.8, 0.2, 22)],
     [(0, "max", "medium", -10), ("w2+0.35", "prop:dog", "medium", 8, dict(punch="w2+0.5"))],
     frames=[fr("dog", -2.8, 0.4, 0, 4, 3, 4.3)], props=[pr("sketchbook", 5.6, 1.6, yaw=20)], life=[2, 1],
     signs=[dict(text="MAX", over="max", show=0, hide="w2", z=6.7)], sfx=[["boing", "w2+0.4", 0.5]])

DOG = lambda **k: cr("d", "doodle_dog", -2.8, 0.2, 22, **k)
DF = [fr("dog", -2.8, 0.4, 0, 4, 3, 4.3), fr("legs", -2.9, 0.6, 0, 3.4, 3, 2.6)]
HEAD = fr("head", -3.2, 1.6, 1.6, 2.6, 2.6, 2.8)
MAXP = {"max": [2.6, 0.5, -28]}
BOOK = [pr("sketchbook", 5.6, 1.6, yaw=20)]
beat("Why have I got five legs? I got carried away!", "park", MAXP,
     [("max", "face", 0, dict(face="worried")), ("max", "pose", "w6", dict(pose={"rarm.swing": 70, "larm.swing": 70, "rarm.raise": 40, "larm.raise": 40}, face="scream"))],
     [DOG(talk=[["w0", "w5+0.35"]])],
     [(0, "prop:dog", "medium", 12), ("w4-0.1", "prop:dog", "medium", 38, dict(height="ground")), ("w6", "max", "close", -12, dict(punch="w8"))],
     frames=DF, props=BOOK, life=[2, 1], not_shown={"carried": "'carried away' is a figure of speech"})
beat("And one ear? I ran out of paper!", "park", MAXP,
     [("max", "face", 0, dict(face="worried")), ("max", "shock", "w3")],
     [DOG(talk=[["w0", "w2+0.45"]])],
     [(0, "prop:head", "medium", 14), ("w3", "max", "medium", -20, dict(punch="w7"))],
     frames=DF + [HEAD], props=BOOK, life=[2, 1],
     not_shown={"ran": "said as an excuse: 'ran out of paper'", "run": "excuse"})
beat("Whoever drew you wasn't great either. What?", "park", MAXP,
     [("max", "face", 0, dict(face="neutral")), ("max", "face", "w3", dict(face="sus")), ("max", "face", "w6", dict(face="shock")),
      ("max", "look", "w3", dict(turn=-12))],
     [DOG(talk=[["w0", "w5+0.4"]])],
     [(0, ["max", "prop:dog"], "medium", 0), ("w3", "prop:head", "medium", 10), ("w5+0.45", "max", "close", -14, dict(punch="w6"))],
     frames=DF + [HEAD], props=BOOK, life=[2, 1], not_shown=NOTDRAWN)
beat("Nothing.", "park", {"max": [3.7, -0.6, -30]},
     [("max", "face", 0, dict(face="sus")), ("max", "face", "w0+1.35", dict(face="scream")), ("max", "shock", "w0+1.6")],
     [cr("d", "doodle_dog", -2.8, 0.2, 22, talk=[["w0", "w0+0.7"]], hide="w0+1.0"),
      cr("e", "doodle_dog:pee", 0.0, 1.0, 180, show="w0+1.0")],
     [(0, "prop:head", "medium", 12), ("w0+1.0", ["max", "prop:peeing"], "medium", 0, dict(punch="w0+1.7"))],
     frames=DF + [HEAD, fr("peeing", -1.4, 1, 0, 7, 3, 4.2)], life=[2, 1],
     props=[pr("sketchbook", -3.1, 1.4, yaw=8), pr("pee_arc", -0.9, 0.9, yaw=180, show="w0+1.2"),
            dict(pr("pee_puddle", -3.1, 1.6, 0.28), show="w0+1.4", path=[["w0+1.4", -3.1, 1.6, 0, 0.28, 0, 0.2], ["w0+2.6", -3.1, 1.6, 0, 0.28, 0, 1.0]])],
     sfx=[["pee", "w0+1.2", 0.5]])
# ---------------------------------------------------------------- school
SCHOOL = pr("toon_school", 0, -28, name="school")
beat("At school, the best drawing makes the rules.", "school_yard",
     {"kyle": [0, 0, 0], "mia": [5.2, -1.5, -20], "theo": [-5.2, -1.5, 20], "zoe": [9.5, -3.5, -35], "milo": [-9.5, -3.5, 35]},
     [(w, "hold", 0, dict(item="sketchpad", face="happy", hold=HOLD)) for w in ("mia", "theo", "zoe", "milo")] +
     [("kyle", "walk", 0, dict(to=[0, 2.5])), ("kyle", "hold", "w3", dict(item="dragon_drawing", face="smug", hold=HOLD)),
      ("mia", "face", "w4", dict(face="shock")), ("theo", "face", "w4", dict(face="shock"))],
     [], [(0, ["mia", "kyle", "theo"], "wide", 0), ("w4", "kyle", "medium", -12, dict(punch="w7"))],
     props=[SCHOOL], life=[2, 1], not_shown=NOTDRAWN, signs=[dict(text="BEST DRAWING", pos=[0, 2.5, 7.2], show="w4", size=0.45)], sfx=[["ding", "w4", 0.6]])
beat("And Kyle took art lessons.", "school_yard", {"kyle": [0, 1.0, 10], "max": [4.6, -1.0, -35]},
     [("kyle", "draw", 0, dict(item="pencil", until="w4+0.3")), ("kyle", "face", 0, dict(face="smug")), ("max", "face", 0, dict(face="worried"))],
     [], [(0, "kyle", "close", 8), ("w3", ["kyle", "max"], "medium", -10)], props=[SCHOOL], life=[2, 1],
     signs=[dict(text="KYLE", over="kyle", show=0, hide="w3", z=6.7)])
beat("Meet Inferno. I rule the school now.", "school_yard", {"kyle": [3.4, 1.0, -14], "max": [-4.4, 0.0, 20]},
     [("kyle", "face", 0, dict(face="evil")), ("kyle", "pose", "w1", dict(pose={"rarm.raise": 95, "larm.raise": 95}, face="grin", hold=1.8)),
      ("max", "face", 0, dict(face="worried")), ("max", "face", "w1", dict(face="terror")), ("max", "shock", "w1+0.3"),
      ("kyle", "turn", "w6+1.0", dict(yaw=40)), ("kyle", "face", "w6+1.0", dict(face="shock"))],
     [cr("i", "dragon", 0, -39, scale=3.0, z_keys=[["w1-0.2", -28], ["w1+0.45", 1.5], ["w1+0.7", 0]],
         talk=[["w1", "w1+0.9"], ["w6+0.3", "w6+3.4"]],
         pitch_keys=[["w6+0.3", 0], ["w6+0.65", -34], ["w6+1.0", 4], ["w6+1.35", -36], ["w6+1.7", 4], ["w6+2.05", -38], ["w6+2.4", 0]])],
     [(0, "kyle", "medium", -6), ("w1-0.15", "prop:big", "medium", 0, dict(punch="w1+0.4")),
      ("w2+0.1", "kyle", "close", -10), ("w6+0.25", "prop:lunch", "medium", 6, dict(punch="w6+0.65")), ("w6+1.95", "prop:lunch", "medium", -14, dict(punch="w6+2.05"))],
     frames=[fr("big", 0, -30, 0, 16, 4, 24), fr("lunch", 0, -28, 0, 15, 8, 20)],
     props=[pr("toon_school", 0, -28, name="school", hide="w6+0.65"), pr("toon_school_bit", 0, -28, show="w6+0.65", hide="w6+1.35"),
            pr("toon_school_bit2", 0, -28, show="w6+1.35", hide="w6+2.05"), pr("school_rubble", 0, -28, show="w6+2.05")],
     sfx=[["dragon_roar", "w1", 0.9], ["crunch", "w6+0.65", 1.0], ["crunch", "w6+1.35", 1.0], ["crunch", "w6+2.05", 1.0], ["burp", "w6+2.7", 0.8]])
beat("…I ruled the school.", "school_yard", {"kyle": [0, 1.0, 0], "max": [-4.6, -1.0, 24]},
     [("kyle", "face", 0, dict(face="blank")), ("max", "face", 0, dict(face="shock")), ("kyle", "face", "w3+0.7", dict(face="teary"))],
     [cr("i", "dragon", 1.5, -39, scale=3.0)],
     [(0, "kyle", "close", -8, dict(move="push")), ("w3+0.3", ["kyle", "max"], "wide", 8)],
     props=[pr("school_rubble", 0, -28, name="school")], lead=0.15, sfx=[["wood_knock", "w3+0.8", 0.5]])
# ---------------------------------------------------------------- the army
rng = random.Random(5)
RUB = pr("school_rubble", 0, -28)
army = [(x + rng.uniform(-0.4, 0.4), y + rng.uniform(-0.4, 0.4)) for y in (-3.5, -6.5, -9.5, -12.5) for x in (-7.2, -3.6, 0, 3.6, 7.2)]
beat("I have no elbows, sir.", "school_yard", {"max": [3.4, 1.5, -20]},
     [("max", "draw", 0, dict(item="pencil", until=1.0)), ("max", "face", 0, dict(face="furious")), ("max", "face", 1.2, dict(face="joy")),
      ("max", "face", "w3", dict(face="worried"))],
     [cr("s%d" % i, "stickman:%d" % (i % 4), x, y, rng.uniform(-14, 14), show=round(1.0 + 0.03 * i, 2)) for i, (x, y) in enumerate(army)] +
     [cr("hero", "stickman:1", -1.4, 1.8, 24, show=1.0, talk=[["w0", "w4"]])],
     [(0, "max", "medium", -14), (0.95, ["max", "prop:army"], "wide", 0, dict(height="high", punch=1.2)),
      ("w0", "prop:hero", "medium", 10), ("w3+0.35", "max", "close", -10)],
     frames=[fr("army", 0, -5, 0, 14, 10, 5), fr("hero", -1.4, 1.8, 0, 3.6, 1, 5)], props=[RUB], lead=1.75,
     sfx=[["ui_scratch", 0.1, 0.7], ["ui_scratch", 0.5, 0.7], ["pop", 1.0, 0.8], ["pop", 1.2, 0.7], ["pop", 1.4, 0.6]])
topple = []
for i, (x, y) in enumerate(army):
    t = 0.75 + 0.07 * (i % 5) + 0.12 * (i // 5)
    topple.append(cr("s%d" % i, "stickman:%d" % (i % 4), x, y, 0, walk=[["w0+0.15", x * 1.02, y + 4.5]], speed=5.5,
                     pitch_keys=[["w0+%.2f" % t, 0], ["w0+%.2f" % (t + 0.28), -80 if i % 3 else 82], ["w0+%.2f" % (t + 0.38), -72 if i % 3 else 76],
                                 ["w0+%.2f" % (t + 0.48), -86 if i % 3 else 86]]))
beat("Attack!", "school_yard", {"max": [8.4, 3.0, 0]},
     [("max", "point", 0, dict(xy=[0, 14], face="scream")), ("max", "face", "w0+1.1", dict(face="shock"))] ,
     topple + [cr("roll", "stickman:roll", 13, -0.6, 90, z=1.2, walk=[["w0+1.5", -13, -0.6]], speed=17,
                  pitch_keys=[["w0+1.5", 0], ["w0+3.1", -1500]])],
     [(0, "max", "close", 0, dict(punch="w0")), ("w0+0.55", "prop:army", "wide", 0, dict(height="high")),
      ("w0+1.45", "prop:rollway", "wide", 0, dict(height="high")), ("w0+2.6", "max", "close", -10)],
     frames=[fr("army", 0, -3, 0, 15, 10, 5), fr("rollway", 0, 1.8, 0, 9, 0.4, 5)], props=[RUB],
     sfx=[["bodyfall", "w0+%.2f" % (0.95 + 0.13 * k), 0.5] for k in range(6)] + [["wood_knock", "w0+%.2f" % (0.9 + 0.11 * k), 0.4] for k in range(7)] + [["boing", "w0+1.8", 0.5]])
heap = [cr("s%d" % i, "stickman:%d" % (i % 4), x, y + 1, rng.uniform(-60, 60), pitch_keys=[[0, -86 if i % 3 else 86]]) for i, (x, y) in enumerate(army)
        if abs(x) > 2.5 or y < -5]
beat("Tell my wife… I also have no wife.", "school_yard", {"max": [2.9, 0.6, -22]},
     [("max", "face", 0, dict(face="sad")), ("max", "look", 0, dict(nod=8)), ("max", "face", "w3", dict(face="sus")), ("max", "nod", "w7+0.5")],
     heap + [cr("hero", "stickman:1", -1.6, 1.2, 14, pitch_keys=[[0, 28], ["w3", 34], ["w7+0.35", 34], ["w7+0.7", 88]])],
     [(0, ["max", "prop:hero"], "medium", 0), ("w2+0.35", "prop:face", "medium", 8, dict(move="push")), ("w7+0.25", ["max", "prop:hero"], "wide", -6)],
     frames=[fr("hero", -1.6, 0.6, 0, 3.6, 2, 4.4), fr("face", -1.5, -0.6, 1.4, 2.8, 1, 3.0)], props=[RUB], sfx=[["sad", "w3-0.4", 0.35], ["bodyfall", "w7+0.6", 0.6]])
# ---------------------------------------------------------------- all is lost
INF = lambda **k: cr("i", k.pop("style", "dragon"), k.pop("x", 1.5), k.pop("y", -13), scale=2.3, **k)
DOG2 = lambda **k: cr("d", "doodle_dog", -3.4, 1.0, 22, **k)
DF2 = [fr("dog", -3.4, 1.2, 0, 4, 3, 4.3), fr("inf", 1.5, -11, 0, 9, 4, 20),
       fr("head", -3.8, 2.4, 1.6, 2.6, 2.6, 2.8)]
beat("Draw something good. I can't!", "school_yard", {"max": [2.4, 1.0, -8]},
     [("max", "hold", 0, dict(item="pencil", until=0.85, face="terror")), ("max", "hold", 0.86, dict(item="pencil_stub", face="shock", hold=HOLD)),
      ("max", "backwards", 0.0, dict(dist=1.5, dur=0.6)) if False else ("max", "face", 0, dict(face="terror")),
      ("max", "face", "w0", dict(face="worried")), ("max", "face", "w3", dict(face="sob"))],
     [INF(talk=[[0, 1.2]], pitch_keys=[[0, 6], [0.5, -16], [1.4, -12]]), DOG2(talk=[["w0", "w2+0.5"]])],
     [(0, "prop:inf", "medium", 0), (0.8, "max", "close", -10, dict(punch=0.87)), ("w0", "prop:dog", "medium", 12),
      ("w3", "max", "close", -14, dict(punch="w4"))],
     frames=DF2, props=[RUB], lead=1.6, sfx=[["dragon_roar", 0, 0.8], ["snap", 0.86, 1.0]], not_shown={"draw": "he can't: that is the line"})
beat("Then draw something bad. Really bad.", "school_yard", {"max": [2.4, 1.0, -20]},
     [("max", "hold", 0, dict(item="pencil_stub", until="w5+0.4", face="worried", hold=HOLD)), ("max", "face", "w4", dict(face="sus")),
      ("max", "face", "w5+0.4", dict(face="evil")), ("max", "draw", "w5+0.6", dict(item="pencil_stub"))],
     [INF(), DOG2(talk=[["w0", "w3+0.5"], ["w4", "w5+0.5"]])],
     [(0, "prop:dog", "medium", 10), ("w3", ["max", "prop:dog"], "wide", 0), ("w4", "prop:head", "medium", 8), ("w5+0.5", "max", "medium", -12)],
     frames=DF2, props=[RUB], sfx=[["ui_scratch", "w5+0.6", 0.8], ["ui_scratch", "w5+1.0", 0.8], ["ui_scratch", "w5+1.4", 0.8]])
# ---------------------------------------------------------------- the comeback
CAT = (-2.4, 1.6)
CF = [fr("cat", CAT[0], CAT[1] + 0.3, 0, 3.6, 2.4, 3.9)]
beat("AAAAAAAAAAAH! …Hello.", "school_yard", {"max": [2.8, 0.6, -18]},
     [("max", "hold", 0, dict(item="cat_drawing", until=0.6, face="evil", hold=HOLD)), ("max", "face", "w0", dict(face="shock")), ("max", "face", "w1", dict(face="sus")),
      ("max", "face", "w1+2.6", dict(face="joy"))],
     [cr("c", "potato_cat:scream", *CAT, 10, show="w0", hide="w1-0.25", hover=0.12, scale_keys=[["w0", 0.2], ["w0+0.15", 1.15], ["w0+0.3", 1]], scale=1.1),
      cr("c2", "potato_cat", *CAT, 10, show="w1-0.25", scale=1.1),
      INF(hide="w1+1.15"), INF(style="dragon:cry", show="w1+1.15", talk=[["w1+1.2", "w1+3.4"]], z_keys=[["w1+2.4", 0], ["w1+3.7", 42]])],
     [(0, "max", "medium", -8), ("w0-0.05", "prop:cat", "medium", 6, dict(punch="w0+0.1", punch_amount=0.25)), ("w0+1.1", "prop:cat", "close", 14, dict(punch="w0+1.4")),
      ("w1-0.2", "prop:cat", "medium", 0, dict(move="hold")), ("w1+1.0", "prop:crying", "medium", 0, dict(height="ground")), ("w1+2.45", ["max", "prop:cat"], "wide", 0, dict(height="ground"))],
     frames=CF + [fr("crying", 1.5, -10.5, 9.0, 8, 4, 12)], props=[RUB], lead=0.7,
     sfx=[["pop", "w0", 0.8], ["dragon_sob", "w1+1.2", 0.9], ["whoosh", "w1+2.5", 0.7]])
beat("What IS that? I don't know!", "school_yard", {"max": [2.8, 0.6, -10], "kyle": [7.6, 0.0, -30]},
     [("kyle", "point", 0, dict(xy=[CAT[0], CAT[1]], face="terror")), ("max", "face", 0, dict(face="worried")),
      ("max", "pose", "w3", dict(pose={"rarm.raise": 60, "larm.raise": 60, "rarm.swing": 40, "larm.swing": 40}, face="scream"))],
     [cr("c2", "potato_cat", *CAT, 25, scale=1.1)],
     [(0, "kyle", "medium", -6, dict(punch="w1")), ("w3", "max", "close", -6)], frames=CF, props=[RUB])
beat("NEITHER DO I! AAAAAAAH!", "school_yard", {"max": [2.8, 0.6, -18], "kyle": [7.6, 0.0, -30]},
     [("max", "face", 0, dict(face="shock")), ("kyle", "face", 0, dict(face="terror")),
      ("max", "hold", "w3+0.9", dict(item="eraser", face="evil", hold=HOLD))],
     [cr("c2", "potato_cat", *CAT, 10, scale=1.1, hide="w0+0.1"), cr("c", "potato_cat:scream", *CAT, 10, show="w0+0.1", hover=0.12, scale=1.1)],
     [(0, "prop:cat", "medium", 8), ("w3", "prop:cat", "close", 0, dict(punch="w3+0.1", punch_amount=0.25)), ("w3+0.8", "max", "medium", -10, dict(punch="w3+1.0"))],
     frames=CF, props=[RUB], sfx=[["ding", "w3+0.95", 0.5]])
# ---------------------------------------------------------------- the twist
beat("Wait…", "school_yard", {"max": [2.6, 1.0, 72]},
     [("max", "hold", 0, dict(item="eraser", until=1.6, face="evil", hold=HOLD)), ("max", "walk", 0, dict(to=[0.5, 1.3])),
      ("max", "loop", 0.75, dict(kind="scrub", until=1.4)), ("max", "erase", 1.45), ("max", "turn", 1.4, dict(yaw=0)),
      ("max", "face", 1.62, dict(face="shock")),
      ("max", "face", "w0+0.8", dict(face="terror"))],
     [cr("c", "potato_cat:scream", -3.6, -0.8, 0, hover=0.1, scale=1.1, walk=[[1.3, -13, 0]], speed=9)],
     [(0, ["max", "prop:cat"], "medium", 34), (1.35, "max", "medium", -4, dict(punch=1.5)), ("w0+0.5", "max", "close", -4, dict(punch="w0+0.8"))],
     frames=[fr("cat", -3.6, -0.6, 0, 3.6, 2.4, 3.9)], props=[RUB], lead=1.7, sfx=[["ui_scratch", 0.8, 0.8], ["ui_scratch", 1.1, 0.8], ["sparkle", 1.45, 0.5]])
beat("Mum, this one came out wrong.", "paper_world", {"max": [0, 0, 0]},
     [("max", "erase", 0), ("max", "face", 0, dict(face="shock")), ("max", "look", 0.5, dict(nod=-30)), ("max", "face", 0.7, dict(face="terror")),
      ("max", "shock", "w5+0.9")],
     [cr("d", "doodle_dog", -4.4, -0.8, 14)],
     [(0, "max", "medium", 0, dict(height="high")), (0.75, "prop:world", "medium", 0, dict(move="pull", amount=0.4)), ("w0+0.7", "prop:hand", "medium", -8, dict(height="ground")),
      ("w5+0.35", "max", "medium", 0, dict(height="high")), ("w5+1.25", "prop:drop", "medium", 0)],
     frames=[fr("world", 0, -3, 0, 20, 2, 26), fr("hand", 3.5, -4, 1, 12, 4, 22), fr("drop", 0, -1, 0, 8, 3, 14)],
     props=[dict(pr("giant_pencil", 4, -6, 5), hide="w5+0.3", path=[[0, 4, -6, 0, 7], ["w0", 4, -6, 0, 5], ["w2", 3.4, -6, 4, 6], ["w5", 4, -6, 0, 5]]),
            dict(pr("giant_eraser", 0, 0, 30), show="w5+0.3", path=[["w5+0.3", 0, 0, 0, 30], ["w5+1.1", 0, 0, 0, 13], ["w5+1.7", 0, 0, 0, 11], ["w5+2.15", 0, 0, 0, 0]])],
     lead=1.7, sfx=[["rise", 0.75, 0.5], ["whoosh", "w5+1.75", 0.9], ["hit_soft", "w5+2.1", 1.0]])
beat("Told you that kid couldn't draw. Aaaaaah.", "void_black", {}, [], [],
     [(0, dict(x=0, y=0), "medium", 0), ("w2", dict(x=0, y=0), "medium", 0), ("w5", dict(x=0, y=0), "medium", 0), ("w6+0.2", dict(x=0, y=0), "medium", 0)],
     lead=0.0, not_shown={"draw": "black screen: only voices", "couldn't": "black"})

plan = dict(cast=dict(max="ben", kyle="kyle", mia="mia", theo="theo", zoe="zoe", milo="milo"), beats=beats)
out = sys.argv[1]
json.dump(plan, open(os.path.join(out, "plan.json"), "w", encoding="utf8"), indent=1, ensure_ascii=False)
print(len(beats), "beats")
