"""Writes plan.json for "The Donkey and the Ice" (sam's story, word for word).

    python examples/donkey_ice/make_plan.py bounce/clips/donkey_ice

Times are given as words: "@slip" is the first word of the beat that starts with "slip", "@the#2" the second "the",
"@fell+0.2" a little later.
"""
import json
import math
import re
import sys

LAKE, SHORE, SQUARE, CABIN = "frozen_lake", "lake_shore", "snow_village", "cabin"
M, D = "man", "d"
BEATS = []


def beat(text, set_, **k):
    words = [re.sub(r"[^a-z0-9']", "", w.lower()) for w in text.split()]

    def fix(v):
        if isinstance(v, str) and v.startswith("@"):
            m = re.match(r"@([a-z']+)(?:#(\d+))?([+-][\d.]+)?$", v)
            hits = [i for i, w in enumerate(words) if w.startswith(m.group(1))]
            return "w%d%s" % (hits[int(m.group(2) or 1) - 1], m.group(3) or "")
        if isinstance(v, dict):
            return {a: fix(b) for a, b in v.items()}
        if isinstance(v, (list, tuple)):
            return [fix(b) for b in v]
        return v
    BEATS.append(dict(text=text, set=set_, life=[0, 0], **fix(k)))


def shot(at, on, size="medium", az=0, height="chest", **k):
    return dict(at=at, on=on, size=size, az=az, world_az=True, height=height, **k)


def donkey(at, acts, talk=(), style="donkey", id=D, **k):
    return dict(id=id, style=style, at=at, acts=acts, talk=list(talk), **k)


def do(who, verb, at=0, **k):
    return dict(who=who, do=verb, at=at, **k)


def box(name, pos, size):
    return dict(name=name, pos=pos, size=size)


# 0 ------------------------------------------------------------------------------------------------ the hook
beat("One winter morning, a donkey and an old man came to a frozen lake.", LAKE,
     place={M: [-27.5, 2.8, -90]},
     turkeys=[donkey([-19, 0, -90], [[0, "run", -7.2, 0, 13], [0, "face", "proud"], [0.92, "slide", -4.9, 0, 0.7], [0.9, "face", "scared"],
                                     [0.95, "look", 0, -8], ["@old", "face", "normal"], ["@old", "turn", -62], ["@came", "look", 22, 0],
                                     ["@frozen", "look", -20, 0]])],
     do=[do(M, "run", 0, to=[-9.6, 2.2]), do(M, "face", 0, face="happy"), do(M, "turn", "@man", yaw=-50),
         do(M, "pose", "@frozen", pose={"rarm.swing": 95, "rarm.twist": -25}, face="joy")],
     shots=[shot(0, D, "medium", -62, "ground", follow=True), shot("@donkey", D, "medium", -38, punch="@donkey+0.25"),
            shot("@old", [M, D], "wide", -48), shot("@came+0.1", [M, D], "wide", -14), shot("@frozen", "prop:lake", "wide", 0, "high")],
     frames=[box("lake", [8, -22, 0], [34, 30, 9])], sfx=[["whoosh", 0, 0.6]])
# 1
beat("The village lay on the far side, its chimneys smoking.", LAKE,
     frames=[box("village", [14, -96, 0], [50, 8, 24]), box("chimneys", [16, -99, 8], [23, 6, 16])],
     shots=[shot(0, "prop:village", "wide", 0, amount=0.2), shot("@its", "prop:chimneys", "wide", 6, amount=0.2)])
# 2 + 3
beat("The donkey stepped out first. His legs went four ways at once and he landed hard on his belly.", LAKE,
     place={M: [-9.5, 2.0, -72]},
     turkeys=[donkey([-6.4, 0, -80], [[0, "face", "proud"], [0, "walk", -0.6, 0, 3.6], ["@his-0.05", "face", "scared"], ["@his-0.05", "slip", 2.3],
                                      ["@his-0.05", "slide", 5.0, -0.6, 2.4], ["@landed+0.05", "splat"], ["@landed+0.1", "slide", 8.2, -0.8, 1.5],
                                      ["@belly", "face", "flat"]])],
     do=[do(M, "wave", 0.2), do(M, "shock", "@landed+0.1"), do(M, "pose", "@belly", pose="facepalm", face="pain")],
          shots=[shot(0, D, "medium", -40, follow=True), shot("@out", D, "wide", -52, "ground"), shot("@his", D, "medium", -66, follow=True),
            shot("@four", D, "wide", -28, "high", follow=True), shot("@landed-0.15", D, "wide", -70, "ground", kick="@landed+0.17"),
            shot("@belly-0.1", D, "medium", -84, "chest", follow=True)],
     sfx=[["boing", "@his", 0.4]])
# 4
beat("He crawled back to the bank, shook off the snow and said, \"Never again. Ice is the enemy.\"", LAKE,
     place={M: [-9.6, -2.6, -40]},
     turkeys=[donkey([1.6, 0.4, 80], [[0, "splat"], [0, "crawl", -5.6, 0.6, 3.6], [0, "face", "sad"], ["@shook-0.35", "stand"], ["@shook-0.35", "turn", 8],
                                      ["@shook", "shake", 0.7]], style="donkey:snow", hide="@shook+0.45"),
              donkey([-5.6, 0.6, 8], [["@shook", "shake", 0.95], ["@snow", "face", "angry"], ["@again", "nods", 0.6], ["@ice", "turn", -28],
                                      ["@enemy-0.25", "stomp"], ["@enemy", "look", 0, 10]], talk=[["@never", "@again+0.45"], ["@ice", "@enemy+0.5"]],
                     id="d2", show="@shook+0.45")],
     do=[do(M, "pose", 0.2, pose="hands_on_head", face="worried"), do(M, "face", "@snow", face="smug")],
     shots=[shot(0, D, "medium", 62, "ground", follow=True), shot("@bank", D, "wide", 30), shot("@shook-0.1", "d2", "medium", 6),
            shot("@said", ["d2", M], "wide", -10), shot("@never", "d2", "close", 10), shot("@ice", "d2", "close", -22, follow=True, punch="@enemy")])
# 5
beat("The old man stepped out next. He fell just as hard.", LAKE,
     place={M: [-5.6, 0, -84]},
     turkeys=[donkey([-9.0, -2.6, -60], [[0, "sit"], [0, "face", "flat"], ["@hard", "nods", 0.8]])],
     do=[do(M, "walk", 0, to=[2.6, 0]), do(M, "face", 0, face="happy"), do(M, "fall_back", "@fell-0.05")],
     shots=[shot(0, M, "medium", -52, follow=True), shot("@stepped+0.25", [M, D], "wide", -34), shot("@he-0.05", M, "medium", -68, "ground", kick="@fell+0.13"),
            shot("@as", M, "wide", -20, "high")],
     sfx=[["whoosh", "@fell-0.05", 0.6]])
# 6
beat("He lay there a moment, looking at the sky, then began to laugh.", LAKE,
     place={M: [1.2, 0, -90]}, lying={M: [1.2, 0, -90]},
     turkeys=[donkey([-7.6, 1.4, -78], [[0, "face", "flat"], ["@began", "look", 0, 6], ["@laugh", "face", "scared"]])],
     do=[do(M, "face", 0, face="dizzy"), do(M, "face", "@looking", face="neutral"), do(M, "face", "@began", face="grin"),
         do(M, "face", "@laugh", face="joy"), do(M, "laugh", "@began")],
     props=[dict(prop="ice_crack", pos=[0.6, 0, 0], scale=1.5)],
     shots=[shot(0, M, "medium", -90, "top"), shot("@looking", M, "close", -60, "top"), shot("@then", M, "wide", -20, "high"),
            shot("@laugh-0.15", [D, M], "wide", -28)])
# 7
beat("\"What's funny?\" said the donkey. \"You fell, same as me.\"", LAKE, not_shown={"fell": "he is sitting where he just fell"},
     place={M: [1.6, 0.4, 42]},
     turkeys=[donkey([-5.4, 0.2, -52], [[0, "face", "angry"], ["@what", "look", 0, 6], ["@said", "face", "flat"], ["@you", "face", "angry"],
                                        ["@same", "point"], ["@me", "look", 0, 0]], talk=[["@what", "@funny+0.4"], ["@you", "@me+0.35"]])],
     do=[do(M, "sit", 0, on="floor", face="joy"), do(M, "laugh", 0.5, big=0.6)],
     props=[dict(prop="ice_crack", pos=[0.6, 0, 0], scale=1.5)],
     shots=[shot(0, D, "close", -38), shot("@said", [D, M], "wide", -4), shot("@you", D, "medium", -34, punch="@same"),
            shot("@as", [D, M], "wide", 12)])
# 8
beat("\"I did,\" said the old man.", LAKE, place={M: [1.6, 0.4, 24]},
     turkeys=[donkey([-5.4, -1.4, -60], [[0, "face", "flat"]])],
     do=[do(M, "sit", 0, on="floor", face="joy"), do(M, "nod", 0.5), do(M, "laugh", "@said", big=0.5)],
     shots=[shot(0, M, "medium", 14)])
# 9
beat("\"But I learned three things on the way down. I leaned too far back, my boots are wrong, and the ice held.\"", LAKE,
     place={M: [2.0, 0.6, 14]},
     turkeys=[donkey([-5.2, -1.6, -58], [[0, "face", "flat"], ["@leaned", "look", 0, -6], ["@ice", "face", "scared"]])],
     do=[do(M, "face", 0, face="joy"), do(M, "pose", "@three-0.1", pose={"rarm.swing": 150, "rarm.raise": -14, "head.tilt": 6}, hold=1.2),
         do(M, "pose", "@leaned", pose={"torso.pitch": -30, "arms.raise": [78, 78], "arms.swing": [30, 10], "head.nod": -12, "legs.swing": [-6, 14]},
            face="shock", hold=1.0),
         do(M, "pose", "@boots-0.2", pose={"rleg.swing": 62, "torso.pitch": -8, "head.nod": 22, "arms.raise": [34, 34]}, face="sus", hold=0.95),
         do(M, "jump", "@ice-0.1", height=1.5), do(M, "pose", "@held+0.1", pose="both_arms_up", face="joy", keep=True)],
     signs=[dict(text="1", over=M, show="@leaned", hide="@my-0.05", z=7.4, size=1.2), dict(text="2", over=M, show="@my", hide="@and", z=7.4, size=1.2),
            dict(text="3", over=M, show="@and", z=8.6, size=1.2)],
     frames=[box("boots", [2.0, 1.4, 0], [7.4, 3, 4.6])],
     props=[dict(prop="ice_crack", pos=[2.0, 0.6, 0], scale=1.5, show="@held+0.05")],
     shots=[shot(0, [D, M], "wide", 0), shot("@three-0.1", M, "medium", 8), shot("@leaned", M, "medium", 48), shot("@boots-0.1", "prop:boots", "medium", 52),
            shot("@wrong+0.1", M, "medium", 18), shot("@ice-0.1", M, "wide", 6, "ground", kick="@held+0.05")],
     sfx=[["sparkle", "@held+0.1", 0.5]])
# 10
beat("The donkey took the long road round the lake.", SHORE,
     turkeys=[donkey([-9, 0.4, -90], [[0, "face", "proud"], [0, "walk", 4.5, 0.4, 4.6], ["@long", "look", 28, 0], ["@round", "look", 0, 0]])],
     shots=[shot(0, D, "medium", -46, follow=True), shot("@long", D, "wide", -24, "high", follow=True)])
# 11
beat("The old man went home, rubbed his hip,", SQUARE, look="winter_dusk",
     place={M: [9.5, 1.5, 78]},
     do=[do(M, "walk", 0, to=[2.0, 2.4]), do(M, "face", 0, face="neutral"), do(M, "turn", "@rubbed-0.3", yaw=14),
         do(M, "pose", "@rubbed", pose={"rarm.raise": 24, "rarm.swing": -22, "rarm.twist": 20, "torso.roll": 9, "torso.pitch": 8, "head.tilt": -10}, face="pain", keep=True)],
     shots=[shot(0, M, "medium", 44, follow=True), shot("@rubbed-0.1", M, "medium", 4)])
# 12
beat("and spent the evening by the fire fixing two old blades to his boots.", CABIN,
     place={M: [0, -2.6, 0]},
     do=[do(M, "sit", 0, on="stool", face="neutral"), do(M, "hold", 0.45, item="hammer", face="smug"), do(M, "loop", "@fire", kind="scrub", until="@boots"),
         do(M, "face", "@boots", face="joy")],
     props=[dict(prop="workbench", pos=[0, -0.2, 0]), dict(prop="boot", name="left boot", pos=[1.3, -0.2, 2.4], yaw=70, hide="@blades"),
            dict(prop="skate_blade", name="old blades", pos=[-0.1, 0.3, 2.4], yaw=62, hide="@blades"),
            dict(prop="boot_skate", name="boots", pos=[1.3, -0.1, 2.4], yaw=66, show="@blades"), dict(prop="boot_skate", name="boot", pos=[-1.3, -0.1, 2.4], yaw=74)],
     frames=[box("room", [-1.8, -4, 0], [7.5, 4, 7]), box("bench", [0.2, -0.1, 2.3], [4.6, 2.0, 1.8])],
     shots=[shot(0, "prop:room", "medium", -14), shot("@fire", M, "medium", -36), shot("@fixing", "prop:bench", "wide", -14, amount=0.2),
            shot("@boots", M, "medium", -26)],
     sfx=[["wood_knock", "@fixing", 0.5], ["wood_knock", "@two", 0.5], ["metal", "@blades", 0.5], ["wood_knock", "@to", 0.4]])


# 13, 14: falling over and over
def falls(text, spots, cuts, times):
    """The same man in several places, one fall per shot, each seen from the side."""
    names = ["m%d" % i for i in range(len(spots))]
    acts, shots, signs, frames = [], [], [], []
    for i, (n, (x, y, yaw), c, t) in enumerate(zip(names, spots, cuts, times)):
        back = i % 2 == 0
        acts += [do(n, "fall_back" if back else "fall", t, face="shock")]
        if i:
            acts += [do(n, "show", c)]
        if i + 1 < len(spots):
            acts += [do(n, "hide", cuts[i + 1])]
        a, d = math.radians(yaw), -1.6 if back else 1.6                       # framed on the patch of ice he lands on
        frames.append(box("fall %d" % (i + 1), [x - math.sin(a) * d, y + math.cos(a) * d, 0], [8.4, 8.4, 6]))
        shots.append(shot(c, "prop:fall %d" % (i + 1), "medium", yaw + (58 if i % 4 < 2 else -58), "chest", kick=t))
        signs.append(dict(text=str(i + 1), over=n, show=t, z=6.4, size=1.0, sfx="ui_drop", **({"hide": cuts[i + 1]} if i + 1 < len(spots) else {})))
    beat(text, LAKE, place={n: list(s) for n, s in zip(names, spots)}, do=acts, shots=shots, signs=signs, frames=frames,
         wear={n: ["scarf", "skates"] for n in names})


falls("The next day he fell four times.", [(4, 0, -62), (20, -8, -50), (36, 2, 60), (22, -26, 54)], [0, "@he-0.05", "@four-0.1", "@times-0.05"],
      ["@next", "@he+0.2", "@four+0.05", "@times+0.2"])
falls("The day after, twice.", [(10, -14, -60), (28, -10, -56)], [0, "@twice-0.12"], ["@after-0.05", "@twice+0.2"])
# 15
SK = {M: ["scarf", "skates"]}
beat("By the end of the week he was crossing the lake in long, easy curves,", LAKE, wear=SK,
     place={M: [20, -58, 60]},
     do=[do(M, "skate", 0, path=[[6, -50], [2, -40], [12, -32], [20, -25], [18, -18], [9, -12], [7, -5], [11, 2]]), do(M, "face", 0, face="joy")],
     frames=[box("curves", [13, -30, 0], [22, 30, 6])],
     shots=[shot(0, M, "wide", 0, follow=True), shot("@crossing", "prop:curves", "wide", 0, "high"), shot("@long", M, "medium", -12, follow=True),
            shot("@curves-0.1", M, "wide", 8, "ground", follow=True)])
# 16
beat("while the donkey was still plodding along the shore.", SHORE, wear={M: SK[M], "m0": SK[M]},
     place={M: [-10.5, -9, -90], "m0": [-15, -9.5, -90]},
     turkeys=[donkey([-5, 0.6, -90], [[0, "face", "flat"], [0, "plod", 5, 0.6, 2.6], ["@still", "look", 34, 4], ["@along", "look", 0, 8]])],
     do=[do(M, "skate", 0, path=[[-6, -8.5], [-1.5, -9], [2, -9]], until="@still"), do(M, "face", 0, face="joy"), do(M, "hide", "@still"),
         do("m0", "show", "@still"), do("m0", "face", 0, face="joy"), do("m0", "skate", "@still", path=[[-8, -9], [-1, -10.5], [5, -9], [12, -10]])],
     shots=[shot(0, D, "wide", -26, follow=True), shot("@still", D, "wide", -34, follow=True)])
# 17
beat("\"Weren't you afraid of falling again?\" the donkey called.", SHORE, wear=SK, frames=[box("rump", [-5.8, 1.2, 0], [3, 3, 4])], not_shown={"falling": "they talk about it; the falls are shown earlier"},
     place={M: [15, -17, 48]},
     turkeys=[donkey([-3.4, 0.4, -58], [[0, "face", "scared"], ["@falling", "point"], ["@donkey", "face", "flat"], ["@donkey", "look", 10, 0]],
                     talk=[["@weren't", "@again+0.45"]])],
     do=[do(M, "skate", 0, path=[[11, -13], [7, -10], [4.2, -7.4]], ease_out=True, until="@called"), do(M, "face", 0, face="joy"), do(M, "turn", "@called", yaw=30)],
     shots=[shot(0, D, "close", -40), shot("@falling", [D, M, "prop:rump"], "wide", -10), shot("@donkey", D, "medium", -34)])
# 18
beat("\"Of course,\" the old man called back. \"But you remembered the fall, and I remembered the ice.\"", SHORE, wear=SK, frames=[box("rump", [-5.8, 1.2, 0], [3, 3, 4])], not_shown={"fall": "he remembers it; shown earlier"},
     place={M: [4.2, -7.4, 26]},
     turkeys=[donkey([-4.6, 0.6, -50], [[0, "face", "normal"], ["@you", "face", "sad"], ["@fall", "look", 0, 18]])],
     do=[do(M, "face", 0, face="joy"), do(M, "nod", 0.3), do(M, "wave", "@called", side="r"), do(M, "pose", "@you", pose={"rarm.swing": 86, "rarm.twist": 18}, face="smug", hold=0.9),
         do(M, "skate", "@and-0.1", path=[[8, -8.8], [15, -10.8], [23, -9.2], [31, -11]], ease_in=True), do(M, "face", "@and", face="joy")],
     shots=[shot(0, M, "close", 14), shot("@called-0.1", [D, M, "prop:rump"], "wide", 0), shot("@you-0.1", M, "medium", 20), shot("@fall-0.35", D, "medium", -34),
            shot("@and-0.05", M, "medium", -60, follow=True), shot("@remembered#2", M, "wide", -52, follow=True)])
# 19
FOLK = {"mom": [-6.4, -1.4, -62], "ben": [-10.2, -4.4, -66], "nora": [-3.7, -6.4, -30], "theo": [6.6, -1.6, 62], "gran": [10.2, -4.2, 66], "kai": [3.9, -6.6, 28]}
WARM = {"mom": ["scarf:#f2c230"], "ben": ["scarf:#2f6fb0", "hat:#2f6fb0"], "nora": ["scarf:#ffffff", "hat:#a8577e"], "theo": ["scarf:#e0592a"],
        "gran": ["scarf:#7a3fa0"], "kai": ["scarf:#d7263d", "hat:#d7263d"]}
beat("Every winter after that, the donkey told everyone how dangerous the lake was.", SQUARE, wear=WARM,
     place={k: list(v) for k, v in FOLK.items()},
     turkeys=[donkey([0, 0, 0], [[0, "face", "angry"], [0.1, "stomp"], ["@donkey", "turn", 24], ["@told", "turn", -24], ["@told", "stomp"],
                                 ["@dangerous-0.1", "face", "scared"], ["@dangerous-0.1", "rear", 1.1], ["@was", "face", "angry"]],
                     talk=[[0, "@was+0.6"]], style="donkey:scarf")],
     props=[dict(prop="danger_sign", name="danger sign", pos=[0.4, -6.6, 0], yaw=-4)],
     do=[do(k, "face", 0, face="neutral") for k in FOLK] + [do(k, "shock", "@dangerous") for k in ("mom", "theo", "nora", "kai")]
     + [do("ben", "face", "@dangerous", face="scream"), do("gran", "pose", "@dangerous", pose="hands_on_head", face="terror")],
     signs=[dict(text="WINTER 2", pos=[0, -3.4, 8.9], show=0, hide="@after-0.05", size=0.9), dict(text="WINTER 3", pos=[0, -3.4, 8.9], show="@after", hide="@donkey-0.05", size=0.9),
            dict(text="WINTER 4", pos=[0, -3.4, 8.9], show="@donkey", hide="@everyone", size=0.9)],
     shots=[shot(0, D, "wide", 8), shot("@donkey-0.05", ["mom", D, "theo"], "wide", 0), shot("@told", D, "medium", -22),
            shot("@dangerous-0.15", D, "wide", 6, "ground", punch="@dangerous+0.15"), shot("@lake-0.15", ["nora", "kai", D], "wide", -8)])
# 20
beat("He was right, too.", SQUARE, wear=WARM, place={"ben": [-7.4, -3.4, -50], "gran": [7.4, -3.6, 48]},
     turkeys=[donkey([0, 0, 4], [[0, "face", "proud"], ["@right", "nods", 1.0]], style="donkey:scarf")],
     props=[dict(prop="danger_sign", name="danger sign", pos=[2.4, -6.6, 0], yaw=-4)],
     do=[do("ben", "nod", 0.3), do("gran", "nod", 0.5)],
     shots=[shot(0, D, "close", 6)])
# 21
beat("He just never found out it was also the shortest way home, and the most beautiful.", LAKE, look="winter_dusk", wear=SK,
     place={M: [0, -6, -160]},
     turkeys=[donkey([-6.6, -3, 12], [[0, "face", "flat"], [0, "plod", -8.4, 5, 2.8]], style="donkey:scarf", hide="@also-0.05")],
     do=[do(M, "skate", 0, path=[[4, -12], [9, -21], [6, -31], [12, -42], [10, -54], [14, -66]]), do(M, "face", 0, face="joy")],
     frames=[box("way home", [9, -44, 0], [22, 40, 10]), box("sunset", [12, -84, 0], [38, 10, 26])],
     shots=[shot(0, D, "medium", -14, follow=True), shot("@also-0.05", "prop:way home", "wide", 0, "high"), shot("@and", "prop:sunset", "wide", 0, amount=0.2)])
# 22
beat("The donkey learns to avoid the ice.", SHORE, look="winter_dusk",
     turkeys=[donkey([-6.5, 0.8, -90], [[0, "face", "flat"], [0, "plod", 3, 0.8, 2.8], ["@avoid", "look", 30, 0], ["@ice", "face", "angry"], ["@ice+0.1", "look", -12, 0]],
                     style="donkey:scarf")],
     props=[dict(prop="danger_sign", name="danger sign", pos=[2.6, -3.4, 0], yaw=8)],
     shots=[shot(0, D, "wide", -30, follow=True), shot("@avoid-0.1", D, "medium", -44, follow=True)])
# 23
beat("The wise man learns to skate.", LAKE, look="winter_dusk", wear=SK,
     place={M: [22, -34, 60]},
     do=[do(M, "skate", 0, path=[[14, -31], [6, -26], [5, -19], [13, -14], [15, -8], [8, -3], [7, 3]]), do(M, "face", 0, face="joy")],
     shots=[shot(0, M, "medium", 26, follow=True), shot("@learns", M, "wide", 0, "high", follow=True), shot("@skate", M, "wide", 4, "ground", follow=True)],
     sfx=[["sparkle", "@skate", 0.5]])

plan = dict(cast=dict(man="oldman", mom="mom", ben="ben", nora="nora", theo="theo", gran="grandma", kai="kai", **{"m%d" % i: "oldman" for i in range(4)}),
            wear={"man": ["scarf", "boots"]}, beats=BEATS)
if __name__ == "__main__":
    json.dump(plan, open(sys.argv[1] + "/plan.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
    print(len(BEATS), "beats")
