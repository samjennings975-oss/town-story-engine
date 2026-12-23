"""The cartoon look, grown up: for more serious "In this town" stories aimed at young teenagers.

    python tools/teen_look.py prom out.jpg        two test pictures for sam's story about Dylan, who kills by lying
    python tools/teen_look.py woods out.jpg

Same pencil as cartoon_look.py (G), but real proportions, thinner lines, small eyes, dark colours, soft backgrounds, and light that
comes from somewhere: lit() tints a person and puts a bright edge down one side. All our own designs.
"""
import math
import sys
import os

import numpy as np
import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pendulum_video as V
from cartoon_look import G, curve, lines, oval, paint

W, H, PI = V.W, V.H, math.pi
INK = 0x12101F
E = 6                                                             # outline thickness

LOOKS = {
    "dylan": dict(skin=0xF0C3A4, skin2=0xC98F78, hair=0x3B2A2E, hair2=0x231A22, shine=0x6A4A48, iris=0x5E8C86, brow=0x231A22, wide=1.0),
    "ellie": dict(skin=0xF6CDB2, skin2=0xD39A84, hair=0xC9793F, hair2=0x8E4A2A, shine=0xEFA766, iris=0x4F86B8, brow=0x7E4326, wide=0.93),
    "sue": dict(skin=0xC98E68, skin2=0x97604A, hair=0x1E1C2E, hair2=0x121020, shine=0x4A4A78, iris=0x5A3A2A, brow=0x1A1626, wide=0.93),
    "mum": dict(skin=0xEFC0A2, skin2=0xC48C76, hair=0x5A3830, hair2=0x38211F, shine=0x8A5C4C, iris=0x5E8C86, brow=0x38211F, wide=0.95),
    "nan": dict(skin=0xF2CDB8, skin2=0xCB9A88, hair=0xD6D8E2, hair2=0xA2A6BA, shine=0xFFFFFF, iris=0x5F7890, brow=0xA2A6BA, wide=0.97),
    "gardener": dict(skin=0xD9A27C, skin2=0xA8704F, hair=0x9A958F, hair2=0x6C6864, shine=0xC6C2BC, iris=0x5A3A2A, brow=0x6C6864, wide=1.04),
    "tom": dict(skin=0x8A5A42, skin2=0x5F3A2E, hair=0x1C1820, hair2=0x100E16, shine=0x3C3850, iris=0x3A241A, brow=0x14101A, wide=1.02),
    "ana": dict(skin=0xE7B892, skin2=0xB98466, hair=0x7A4A2A, hair2=0x52301C, shine=0xB07A4C, iris=0x5A3A2A, brow=0x52301C, wide=0.93),
    "raj": dict(skin=0xB57F58, skin2=0x855640, hair=0x221E2A, hair2=0x14121C, shine=0x4A465C, iris=0x3A241A, brow=0x14121C, wide=1.0),
    "jen": dict(skin=0xF6D3BC, skin2=0xD0A08C, hair=0xE2BE72, hair2=0xAE8644, shine=0xF8E2A8, iris=0x5E8C86, brow=0x9A7438, wide=0.93),
    # the family in every_wish.py (gran's eyes go milky in "gran_blind")
    "jude": dict(skin=0xD9A07A, skin2=0xA66E54, hair=0x4A2C26, hair2=0x2E1A1A, shine=0x8A5642, iris=0x8A5A2A, brow=0x2E1A1A, wide=1.0),
    "rosie": dict(skin=0xE0A984, skin2=0xB0785C, hair=0x5A342A, hair2=0x3A2020, shine=0x9A6248, iris=0x8A5A2A, brow=0x3A2020, wide=1.0, kid=True),
    "jude_kid": dict(skin=0xD9A07A, skin2=0xA66E54, hair=0x4A2C26, hair2=0x2E1A1A, shine=0x8A5642, iris=0x8A5A2A, brow=0x2E1A1A, wide=1.0, kid=True),
    "tom_kid": dict(skin=0x8A5A42, skin2=0x5F3A2E, hair=0x1C1820, hair2=0x100E16, shine=0x3C3850, iris=0x3A241A, brow=0x14101A, wide=1.0, kid=True),
    "mam": dict(skin=0xD39A76, skin2=0xA06A52, hair=0x3E2622, hair2=0x271616, shine=0x7A4A3C, iris=0x6A4424, brow=0x271616, wide=0.95),
    "gran": dict(skin=0xDDAE90, skin2=0xB08068, hair=0xD9D6DE, hair2=0xA6A2B2, shine=0xFFFFFF, iris=0x6A4424, brow=0xA6A2B2, wide=0.97),
    "gran_blind": dict(skin=0xDDAE90, skin2=0xB08068, hair=0xD9D6DE, hair2=0xA6A2B2, shine=0xFFFFFF, iris=0xD4DEE8, brow=0xA6A2B2, wide=0.97, pupil=0xB6C4D4),
    "george": dict(skin=0xB9CBD8, skin2=0x8AA2B8, hair=0xE4ECF4, hair2=0xB4C4D8, shine=0xFFFFFF, iris=0x5F7890, brow=0xE4ECF4, wide=1.04),
}

STYLE = {"dylan": "mess", "ellie": "waves", "jen": "waves", "sue": "bob", "ana": "bob", "mum": "tied", "nan": "bun", "gardener": "short", "tom": "short", "raj": "short", "george": "none",
         "jude": "curls", "jude_kid": "curls", "tom_kid": "short", "rosie": "puffs", "mam": "curly", "gran": "bun", "gran_blind": "bun"}
GIRLS, OLD = ("ellie", "sue", "mum", "nan", "ana", "jen", "rosie", "mam", "gran", "gran_blind"), ("nan", "gardener", "george", "gran", "gran_blind")


def mirror(p):
    return [(-x, y) for x, y in reversed(p)]


def dot(g, x, y, r, col, a=1.0):
    q = g.map([(x, y)])[0]
    g.c.drawCircle(float(q[0]), float(q[1]), r * g.k, paint(col, 0, a))


def eye(g, x, y, side, L, gaze, open_, shut=False):
    """side -1 is on the left of the picture."""
    h = 17 * open_
    if shut:
        g.line(curve([(x - 27, y), (x, y + 9), (x + 27, y)], False), 7, INK)
        return
    inner, outer = (x - side * 27, y + 5), (x + side * 29, y - 2)
    up = [inner, (x - side * 12, y - h * 0.86), (x + side * 9, y - h), outer]
    low = [outer, (x + side * 12, y + h * 0.72), (x - side * 10, y + h * 0.72), inner]
    white = np.vstack([curve(up, False), curve(low, False)])

    def ball():
        ix, iy = x + gaze[0] * 13, y + gaze[1] * 8 - 1
        dot(g, ix, iy, 16, INK)
        dot(g, ix, iy, 13.5, L["iris"])
        dot(g, ix, iy, 7, L.get("pupil", INK))
        dot(g, ix - 5, iy - 6, 4.2, 0xFFFFFF)
    g.shape(white, 0xF1F1F6, 0, 0xB9BBD0, (0, 5), inside=ball)
    g.line(curve(up, False), 7.5, INK)
    g.line(curve([(x - side * 8, y + h * 0.8), (x + side * 14, y + h * 0.72)], False), 3, INK)
    g.line(curve([(x - side * 16, y - h - 9), (x + side * 8, y - h - 11), (x + side * 27, y - 13)], False), 3, L["skin2"])


def brow(g, x, y, side, col, worry, low):
    a = (x - side * 28, y - 4 - 13 * worry + low * 8)
    b, d = (x + side * 6, y - 13 + low * 3), (x + side * 36, y + 5 * worry)
    g.shape(np.vstack([curve([(a[0], a[1] - 6), (b[0], b[1] - 5), d], False), curve([d, (b[0], b[1] + 6), (a[0], a[1] + 8)], False)]), col, 0)


def head(g, who, gaze=(0, 0), mood="flat", worry=0.5, low=0.0, open_=1.0, turn=0.0, hood=False, shut=False, blush=0.0):
    """Middle of the head at 0, 0; about 320 tall. turn slides the face sideways, light comes from the left of the head."""
    L, f = LOOKS[who], turn * 22
    kid = L.get("kid")                                            # small children: a rounder face, bigger eyes, hardly any nose
    girl = who in GIRLS
    ch = 0.94 if girl else 1.0
    for sx in (-1, 1):
        if not hood and STYLE[who] != "bob":
            g.shape(curve([(sx * 106, -22), (sx * 130, -30), (sx * 130, 14), (sx * 106, 34)]), L["skin"], E, L["skin2"], (-5, -4))
    right = [(0, -168), (72, -150), (113, -60), (109, 22), (88 * ch, 86), (40 * ch, 136), (12, 150)]
    if kid:
        right = [(0, -168), (74, -150), (117, -60), (120, 22), (102, 80), (56, 116), (16, 126)]
    skull = curve(right + mirror(right[1:]))

    def shadows():
        g.shape(curve([(130, -180), (52 + f, -60), (74 + f, 20), (52 + f, 80), (18 + f, 170), (180, 170)]), L["skin2"], 0)
        g.shape(curve([(-130, -40), (-80, -74), (-20, -58), (40, -82), (130, -40), (130, -200), (-130, -200)]), L["skin2"], 0)   # under the fringe
        if blush:
            for sx in (-1, 1):
                q = g.map([(sx * 62 + f, 40)])[0]
                p = skia.Paint(Color=V.rgb(0xE0524E, 0.35 * blush), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12 * g.k))
                g.c.drawOval(skia.Rect.MakeXYWH(q[0] - 26 * g.k, q[1] - 12 * g.k, 52 * g.k, 24 * g.k), p)
    g.shape(skull, L["skin"], E, inside=shadows)
    for sx in (-1, 1):
        with g.at(f + sx * (52 if kid else 47), 6 if kid else -4, 1.3 if kid else 1.0):
            eye(g, 0, 0, sx, L, gaze, open_ * (1.12 if girl or kid else 1.0), shut)
        if girl and not shut and not kid:
            x = f + sx * 74
            g.line([(x, -8), (x + sx * 10, -17)], 5, INK)
            g.line([(x - sx * 6, -13), (x + sx * 2, -25)], 4, INK)
        brow(g, f + sx * 47, -46, sx, L["brow"], worry, low)
    n = f * 1.35
    if not kid:
        g.shape(curve([(n + 2, 18), (n + 15, 44), (n + 4, 52), (n - 4, 46)]), L["skin2"], 0)
    g.line(curve([(n - 9, 47), (n + 1, 53), (n + 12, 47)], False), 4, INK)
    m = f * 1.15
    if who in OLD:
        for sx in (-1, 1):
            g.line(curve([(m + sx * 34, 58), (m + sx * 48, 78), (m + sx * 46, 98)], False), 3.5, L["skin2"])
            g.line(curve([(f + sx * 26, 20), (f + sx * 46, 26), (f + sx * 66, 18)], False), 3.5, L["skin2"])
    if mood == "forced":                                          # all teeth and no joy
        g.shape(np.vstack([curve([(m - 40, 80), (m, 87), (m + 40, 79)], False), curve([(m + 40, 79), (m + 26, 104), (m, 109), (m - 26, 104), (m - 40, 80)], False)]), 0xF1F1F6, 5,
                inside=lambda: [g.line([(m - 50, 95), (m + 50, 94)], 3, 0x9A9CB4)] + [g.line([(m + k, 70), (m + k, 120)], 3, 0xB4B6CC) for k in (-22, -8, 8, 22)])
    elif mood == "wince":
        g.shape(curve([(m - 30, 90), (m, 84), (m + 30, 90), (m + 26, 104), (m, 100), (m - 26, 104)]), 0xF1F1F6, 5, inside=lambda: [g.line([(m + k, 70), (m + k, 120)], 3, 0x9A9CB4) for k in (-16, 0, 16)])
    elif mood == "smile":
        g.line(curve([(m - 34, 84), (m - 14, 96), (m + 14, 96), (m + 34, 82)], False), 5.5, INK)
        g.line(curve([(m - 12, 110), (m + 12, 110)], False), 4, L["skin2"])
    elif mood == "blow":                                          # blowing out a candle
        g.shape(oval(m, 92, 13, 14), 0x5A2030, 6)
        for sx in (-1, 1):
            g.line(curve([(m + sx * 25, 80), (m + sx * 30, 92), (m + sx * 25, 104)], False), 4, L["skin2"])
    elif mood == "laugh":
        g.shape(np.vstack([curve([(m - 42, 76), (m, 84), (m + 42, 76)], False), curve([(m + 42, 76), (m + 28, 112), (m, 124), (m - 28, 112), (m - 42, 76)], False)]), 0x6A2030, 5.5,
                inside=lambda: (g.shape(lines([(m - 50, 66), (m + 50, 66), (m + 40, 92), (m - 40, 92)]), 0xF1F1F6, 0), g.shape(oval(m, 124, 24, 14), 0xD8606A, 0)))
    elif mood == "part":                                          # about to speak
        g.shape(curve([(m - 25, 91), (m - 6, 85), (m + 4, 87), (m + 24, 90), (m + 12, 103), (m - 12, 104)]), 0x5A2030, 5,
                inside=lambda: g.shape(lines([(m - 20, 80), (m + 20, 80), (m + 17, 91), (m - 17, 91)]), 0xE8E6EE, 0))
        g.line(curve([(m - 12, 115), (m + 12, 115)], False), 4, L["skin2"])
    else:                                                         # flat, or turned down when sad
        d = 6 if mood == "sad" else 1
        g.line(curve([(m - 27, 91 + d), (m - 6, 89), (m + 6, 90), (m + 27, 90 + d)], False), 5.5, INK)
        g.line(curve([(m - 12, 106), (m + 12, 106)], False), 4, L["skin2"])


def strands(g, L, ps, w=4):
    for p in ps:
        g.line(curve(p, False), w, L["hair2"])


def curls(pts, b):
    """A curly edge: every step along pts bulges out to the left of the way it is going."""
    p, u, out = np.asarray(pts, float), np.linspace(0, 1, 9)[:-1, None], []
    for a, z in zip(p[:-1], p[1:]):
        d = z - a
        n = np.array([d[1], -d[0]]) / math.hypot(*d)
        out.append(a + d * u + n * b * np.sin(PI * u) ** 0.7)
    return np.vstack(out + [p[-1:]])


def hair_back(g, who):
    L, style = LOOKS[who], STYLE[who]
    if style == "curly":                                          # long curls, down to the shoulders
        g.shape(curls([(-90, 250), (-150, 226), (-172, 150), (-168, 70), (-160, -10), (-152, -90), (-108, -162), (-40, -196), (40, -196), (108, -162), (152, -90), (160, -10), (168, 70), (172, 150), (150, 226), (90, 250), (0, 236), (-90, 250)], 24), L["hair2"], E)
    elif style == "puffs":                                        # two curly bunches
        for sx in (-1, 1):
            k = np.linspace(0, 2 * PI, 9)
            g.shape(curls(np.stack([sx * 142 + 56 * np.cos(k), -142 + 56 * np.sin(k)], 1), 20), L["hair"], E, L["hair2"], (-12, -10))
            g.shape(oval(sx * 104, -120, 20, 26, rot=sx * 0.7), 0xF2C230, 5)
    if style == "waves":
        g.shape(curve([(0, -206), (100, -186), (152, -90), (160, 40), (196, 170), (178, 300), (206, 400), (120, 430), (0, 380), (-120, 430), (-206, 400), (-178, 300), (-196, 170), (-160, 40), (-152, -90), (-100, -186)]),
                L["hair2"], E)
    elif style == "tied":                                         # a ponytail over one shoulder
        g.shape(curve([(60, -60), (140, -40), (168, 80), (158, 220), (112, 330), (90, 230), (104, 100)]), L["hair"], E, L["hair2"], (-10, -4))
    elif style == "bun":
        g.shape(oval(6, -226, 62, 52), L["hair"], E, L["hair2"], (-10, -10))
        g.line(curve([(-30, -240), (6, -210), (44, -236)], False), 4, L["hair2"])
    elif style == "bob":
        g.shape(curve([(0, -204), (110, -178), (156, -80), (160, 40), (150, 140), (70, 166), (-70, 166), (-150, 140), (-160, 40), (-156, -80), (-110, -178)]), L["hair2"], E)


def hair_front(g, who, blow=0.0):
    L, style = LOOKS[who], STYLE[who]
    if style in ("short", "tied", "bun"):
        low = {"short": -22, "tied": 34, "bun": 6}[style]
        g.shape(curve([(-114, low), (-136, -76), (-98, -182), (0, -210), (98, -182), (136, -76), (114, low), (106, -44), (86, -100), (30, -146), (-36, -120), (-94, -76), (-106, -40)]), L["hair"], E, L["hair2"], (-12, -10))
        for p in ([(20, -196), (64, -160), (108, -80)], [(10, -196), (-50, -160), (-112, -80)], [(-10, -200), (-84, -164), (-124, -70)]):
            g.line(curve(p, False), 4, L["hair2"])
        g.shape(curve([(-96, -132), (-44, -176), (-30, -166), (-84, -116)]), L["shine"], 0)
        if who == "nan":                                          # glasses
            for sx in (-1, 1):
                g.line(np.vstack([oval(sx * 47, 0, 40, 34), oval(sx * 47, 0, 40, 34)[:1]]), 5, 0x7A3A4A)
                g.line([(sx * 86, -4), (sx * 112, -14)], 5, 0x7A3A4A)
            g.line(curve([(-9, -4), (0, -9), (9, -4)], False), 5, 0x7A3A4A)
    elif style in ("curls", "curly", "puffs"):
        top = {"curls": 20, "curly": 8, "puffs": 0}[style]
        rim = [(-116, 8), (-134, -48), (-130, -104), (-96, -158 - top / 2), (-40, -186 - top), (24, -188 - top), (84, -168 - top / 2), (126, -112), (134, -54), (116, 8)]
        low = {"curls": [(104, -40), (66, -74), (18, -62), (-30, -78), (-74, -60), (-104, -40)], "curly": [(106, -30), (84, -84), (40, -118), (-10, -124), (-56, -90), (-102, -40)],
               "puffs": [(106, -44), (70, -84), (24, -78), (-24, -78), (-70, -84), (-106, -44)]}[style]
        g.shape(np.vstack([curls(rim, 20 if style != "puffs" else 9), curls(low, 15), [(-116, 8)]]), L["hair"], E, L["hair2"], (-12, -12))
        for x, y in ((-84, -134), (-30, -160), (34, -156), (88, -124), (4, -116), (-54, -106), (62, -104)):
            g.line(curve([(x - 20, y + 10), (x - 12, y - 10), (x + 10, y - 10), (x + 14, y + 8)], False), 4, L["hair2"])
        g.shape(curve([(-86, -150), (-50, -178), (-42, -164), (-78, -136)]), L["shine"], 0)
        g.shape(curve([(-12, -190), (20, -192), (18, -178), (-8, -176)]), L["shine"], 0)
    elif style == "mess":                                            # messy, falling over one eye
        out = np.vstack([curve([(-114, 6), (-134, -60), (-128, -136), (-84, -196)], False), [(-96, -226), (-44, -208), (-20, -240), (22, -212), (70, -232), (78, -196), (122, -186), (112, -160)],
                         curve([(134, -110), (132, -50), (114, 4)], False), [(102, -48), (92, -84), (74, -40), (58, -92), (20, -30), (12, -92), (-28, -22), (-34, -84), (-70, -34), (-76, -74), (-98, -46)]])
        g.shape(out, L["hair"], E, L["hair2"], (-14, -16))
        for p in ([(-60, -196), (-92, -140), (-94, -84)], [(-8, -204), (-40, -140), (-42, -90)], [(44, -200), (30, -140), (14, -98)], [(84, -176), (92, -130), (76, -76)]):
            g.line(curve(p, False), 4, INK)
        g.shape(curve([(-86, -166), (-40, -192), (-52, -164), (-92, -132)]), L["shine"], 0)
        g.shape(curve([(-10, -192), (26, -190), (14, -168), (-16, -164)]), L["shine"], 0)
    elif style == "waves":                                          # long waves with a middle parting
        for sx in (-1, 1):
            q = [(sx * 4, -190), (sx * 78, -188), (sx * 136, -110), (sx * 142, 0), (sx * 172, 120), (sx * 150, 230), (sx * 172, 340), (sx * 128, 380), (sx * 108, 270), (sx * 122, 160), (sx * 104, 60), (sx * 112, -20), (sx * 82, -96), (sx * 18, -146)]
            g.shape(curve(q), L["hair"], E, L["hair2"], (-12, -8))
            for p in ([(sx * 40, -176), (sx * 104, -110), (sx * 122, 0), (sx * 142, 110), (sx * 130, 220)], [(sx * 128, 60), (sx * 154, 150), (sx * 134, 260), (sx * 146, 340)]):
                g.line(curve(p, False), 4, L["hair2"])
            g.shape(curve([(sx * 74, -160), (sx * 116, -96), (sx * 108, -84), (sx * 62, -146)]), L["shine"], 0)
    elif style == "bob":                                            # a sharp bob with a straight fringe and a red clip
        g.shape(np.vstack([curve([(-108, 150), (-150, 128), (-158, 30), (-154, -80), (-104, -180), (0, -204), (104, -180), (154, -80), (158, 30), (150, 128), (108, 150)], False),
                           curve([(108, 150), (118, 40), (108, -50)], False), [(94, -58), (60, -46), (52, -62), (20, -46), (10, -62), (-26, -46), (-36, -62), (-70, -46), (-78, -60), (-108, -50)], curve([(-108, -50), (-118, 40), (-108, 150)], False)]),
                L["hair"], E, L["hair2"], (-14, -8))
        g.shape(curve([(-112, -128), (-50, -164), (40, -164), (30, -146), (-46, -144), (-108, -104)]), L["shine"], 0)
        if who == "sue":
            g.shape(lines([(92, -96), (136, -74), (130, -60), (86, -82)]), 0xD8344A, 4)


def neck(g, L, w=46):
    g.shape(lines([(-w, 90), (w, 90), (w + 10, 214), (0, 262), (-w - 10, 214)]), L["skin"], E, inside=lambda: g.shape(curve([(-90, 80), (90, 80), (80, 176), (20, 196), (-50, 168)]), L["skin2"], 0))


def fist(g, x, y, L, rot=0.0, s=1.0):
    with g.at(x, y, s, rot=rot):
        g.shape(curve([(-40, -46), (22, -52), (46, -30), (48, 34), (26, 54), (-34, 50), (-48, 8)]), L["skin"], E, L["skin2"], (-8, -6))
        for k in (-24, 2, 28):
            g.line(curve([(-6, k), (22, k - 3), (46, k)], False), 4, INK)
        g.shape(curve([(-44, -30), (-18, -40), (18, -22), (14, -6), (-22, -10), (-46, 4)]), L["skin"], 5, L["skin2"], (-3, -6))


def person(g, who, x, y, s, wear, tilt=0.0, rot=0.0, hands=None, hat=None, **face):
    """x, y is the middle of the head. wear is one of the clothes below. hands() is drawn last, in the same places as the body."""
    L = LOOKS[who]
    low = 74 if L.get("kid") else 0                               # small children have hardly any neck
    with g.at(x, y, s * L["wide"], rot=rot):
        with g.at(0, low, rot=tilt):
            hair_back(g, who)
        if wear is hooded:
            hood_back(g)
        neck(g, L, 40 if who in GIRLS or L.get("kid") else 50)
        wear(g, L)
        with g.at(0, low, rot=tilt):
            head(g, who, hood=wear is hooded, **face)
            hair_front(g, who)
            if hat:
                hat(g)
        if wear is hooded:
            hood_front(g)
        if hands:
            hands(L)


def arms(g, w, top, col, col2, low=1500, out=26, sides=(-1, 1)):
    for sx in sides:
        g.shape(curve([(sx * (w - 58), top), (sx * (w - 6), top + 22), (sx * (w + out), top + 240), (sx * (w + out + 6), low), (sx * (w - 56), low), (sx * (w - 66), top + 240)]), col, E, col2, (-14, -4))


def suit(g, L):
    a, b, shirt = 0x27304E, 0x181D35, 0xDDE2EE
    arms(g, 188, 286, a, b, sides=(1,))
    body = [(52, 200), (120, 236), (178, 272), (182, 420), (158, 620), (172, 1500)]

    def front():
        g.shape(np.array([(-62, 180), (62, 180), (0, 560)], float), shirt, E, 0xA9B2CC, (-14, 0))
        g.shape(np.array([(-15, 268), (15, 268), (24, 420), (0, 520), (-20, 420)], float), 0x8E2438, 5, 0x5E1428, (-6, 0))
        g.shape(np.array([(-19, 240), (19, 240), (13, 276), (-13, 276)], float), 0x8E2438, 5)
        for sx in (-1, 1):
            g.shape(np.array([(sx * 52, 180), (sx * 132, 240), (sx * 116, 330), (sx * 128, 350), (0, 580), (sx * 22, 400)], float), 0x35406A if sx < 0 else a, E)
        g.line([(0, 580), (4, 1500)], E, INK)
        dot(g, 18, 640, 9, INK)
        g.shape(np.array([(-146, 398), (-136, 366), (-118, 380), (-104, 360), (-88, 398)], float), 0xDDE2EE, 5)
    g.shape(np.array(mirror(body) + body, float), a, E, b, (-26, 0), inside=front)
    for sx in (-1, 1):
        g.shape(np.array([(sx * 48, 176), (sx * 66, 206), (sx * 40, 262), (0, 240)], float), shirt, 5)


def gown(col, col2, jacket=None):
    def wear(g, L):
        for sx in (-1, 1):
            g.shape(curve([(sx * 104, 254), (sx * 158, 272), (sx * 180, 420), (sx * 176, 620), (sx * 170, 1000), (sx * 118, 1000), (sx * 124, 600), (sx * 118, 420)]), L["skin"], E, L["skin2"], (-10, -4))
        body = [(44, 206), (104, 238), (152, 264), (134, 420), (106, 560), (150, 700)]
        g.shape(np.array(mirror(body) + body, float), L["skin"], E, L["skin2"], (-16, 0))
        g.shape(lines([(-38, 180), (38, 180), (44, 240), (-44, 240)]), L["skin"], 0)
        dress = [(54, 240), (120, 246), (152, 268), (136, 420), (108, 560), (280, 1300)]
        g.shape(np.array(mirror(dress) + dress, float), col, E, col2, (-22, 0),
                inside=lambda: ([g.line(curve([(k * 40, 560), (k * 100, 1300)], False), 5, col2) for k in (-2, -1, 1, 2)], g.shape(lines([(-200, 540), (200, 540), (200, 584), (-200, 584)]), col2, 5)))
        for sx in (-1, 1):                                        # sleeves
            g.shape(curve([(sx * 96, 238), (sx * 150, 250), (sx * 196, 330), (sx * 186, 400), (sx * 122, 398), (sx * 112, 320)]), col, E, col2, (-10, -6))
        if jacket:
            a, b = jacket
            for sx in (-1, 1):
                g.shape(curve([(sx * 96, 232), (sx * 164, 256), (sx * 200, 420), (sx * 204, 640), (sx * 190, 1000), (sx * 118, 1000), (sx * 128, 620), (sx * 116, 420)]), a, E, b, (-12, -4))
                g.shape(np.array([(sx * 46, 202), (sx * 118, 236), (sx * 146, 300), (sx * 132, 560), (sx * 84, 570), (sx * 74, 380)], float), a, E, b, (-10, 0))
                g.line([(sx * 116, 330), (sx * 108, 556)], 3, b)
        else:
            g.line(curve([(-50, 214), (0, 262), (50, 214)], False), 4, 0xE9C46A)
            dot(g, 0, 264, 8, 0xE9C46A)
    return wear


def top(col, col2, kind="tee"):
    """A T-shirt, "coat" (with a scarf) or "apron"."""
    def wear(g, L):
        w = 158 if L["wide"] < 1 else 186
        if kind == "tee":
            for sx in (-1, 1):
                g.shape(curve([(sx * (w - 48), 330), (sx * (w + 10), 340), (sx * (w + 14), 620), (sx * (w + 8), 2300), (sx * (w - 50), 2300), (sx * (w - 52), 620)]), L["skin"], E, L["skin2"], (-12, -4))
        for sx in (-1, 1):
            low, drop = (470, 0) if kind == "tee" else (2300, 32)
            g.shape(curve([(sx * (w - 58), 270 + drop), (sx * (w - 8), 290 + drop), (sx * (w + 26), min(low, 1500) * 0.5 + 180), (sx * (w + 24), low), (sx * (w - 62), low), (sx * (w - 66), min(low, 1500) * 0.5 + 200)]), col, E, col2, (-14, -4))
        body = [(56, 206), (110, 236), (w - 10, 274), (w - 4, 440), (w - 26, 640), (w - 10, 2300)]
        g.shape(np.array(mirror(body) + body, float), col, E, col2, (-24, 0))
        if kind == "tee":
            g.shape(curve([(-58, 200), (58, 200), (34, 246), (0, 260), (-34, 246)]), L["skin2"], 5)
        elif kind == "coat":
            g.line([(0, 280), (0, 2300)], 5, INK)
            for y in (400, 540, 680):
                dot(g, 20, y, 10, INK)
            g.shape(curve([(-88, 190), (0, 226), (88, 190), (98, 248), (0, 290), (-98, 248)]), 0xA8394A, E, 0x74243A, (-8, -10))
            g.shape(curve([(20, 262), (74, 258), (84, 430), (30, 436)]), 0xA8394A, E, 0x74243A, (-8, -4))
        else:
            g.shape(np.array([(-70, 300), (70, 300), (110, 560), (130, 2300), (-130, 2300), (-110, 560)], float), 0xE8DCC8, E, 0xB9A896, (-14, 0))
            for sx in (-1, 1):
                g.line([(sx * 62, 304), (sx * 46, 204)], 13, 0xE8DCC8, 4)
    return wear


def jumper(col, col2, w=180, stripe=None, arms=True):
    """Long sleeves (arms=False when hands() draws them). w is half the shoulders: about 180 for a teenager, 160 for a woman, 116 for a small child."""
    def wear(g, L):
        kid = L.get("kid")
        if kid:                                                   # they are small enough for their feet to show
            for sx in (-1, 1):
                g.shape(curve([(sx * 4, 860), (sx * 70, 850), (sx * 108, 890), (sx * 104, 920), (sx * 4, 920)]), 0xF1F1F6, E, 0xB4B6CC, (-8, -8))
                g.shape(lines([(0, 560), (sx * (w - 14), 560), (sx * (w - 30), 870), (sx * 10, 870)]), 0x3E4A78, E, 0x2A335A, (-14, 0))
        elbow, low = (400, 570) if kid else (480, 1500)
        for sx in (-1, 1):
            if kid and arms:
                g.shape(oval(sx * (w + 2), 590, 29, 34), L["skin"], E, L["skin2"], (-6, -6))
            if arms:
                g.shape(curve([(sx * (w - 56), 272), (sx * (w - 8), 290), (sx * (w + 24), elbow - 20), (sx * (w + 24), low), (sx * (w - 34), low), (sx * (w - 44), elbow)]), col, E, col2, (-14, -4))
        body = [(54, 204), (w * 0.62, 232), (w - 10, 272), (w - 4, 440), (w - 12, 640)] + ([] if kid else [(w + 6, 2300)])

        def knit():
            if stripe:
                for y in (370, 450, 530):
                    g.shape(curve([(-w - 40, y), (0, y + 12), (w + 40, y), (w + 40, y + 34), (0, y + 46), (-w - 40, y + 34)]), stripe, 0)
        g.shape(np.array(mirror(body) + body, float), col, E, col2, (-24, 0), inside=knit)
        g.shape(curve([(-60, 192), (0, 222), (60, 192), (68, 232), (0, 268), (-68, 232)]), col, 5, col2, (-6, -8))
    return wear


def beanie(col, col2):
    def hat(g):
        g.shape(curve([(-132, -70), (-128, -150), (-70, -222), (0, -236), (70, -222), (128, -150), (132, -70), (0, -96)]), col, E, col2, (-14, -8))
        g.shape(curve([(-142, -66), (0, -112), (142, -66), (138, -28), (0, -70), (-138, -28)]), col2, E)
        g.shape(oval(0, -244, 30, 28), 0xE8E6EE, E, 0xB4B6CC, (-6, -6))
    return hat


def straw_hat(g):
    g.shape(curve([(-110, -96), (-98, -196), (-40, -232), (40, -232), (98, -196), (110, -96), (0, -120)]), 0xE2BC6A, E, 0xB4883E, (-14, -8))
    g.shape(curve([(-114, -104), (0, -138), (114, -104), (112, -76), (0, -110), (-112, -76)]), 0x8E2438, 5)
    g.shape(curve([(-222, -56), (-120, -100), (0, -116), (120, -100), (222, -56), (120, -58), (0, -76), (-120, -58)]), 0xE2BC6A, E, 0xB4883E, (-6, -10))


def hooded(g, L):
    a, b = 0x3C4A5E, 0x252F40
    arms(g, 212, 292, a, b, out=30)
    body = [(70, 196), (140, 232), (212, 272), (206, 440), (190, 640), (196, 1500)]
    g.shape(np.array(mirror(body) + body, float), a, E, b, (-30, 0), inside=lambda: g.line([(0, 250), (0, 1500)], 6, INK))


def hooded_down(g, L):
    """The same hoodie with its hood down."""
    a, b = 0x3C4A5E, 0x252F40
    g.shape(curve([(-126, 240), (-112, 160), (-60, 130), (60, 130), (112, 160), (126, 240), (0, 290)]), b, E)
    g.shape(lines([(-50, 90), (50, 90), (58, 230), (-58, 230)]), L["skin"], E, inside=lambda: g.shape(curve([(-90, 80), (90, 80), (80, 176), (20, 196), (-50, 168)]), L["skin2"], 0))
    arms(g, 188, 292, a, b, out=30)
    body = [(64, 206), (120, 232), (184, 272), (184, 440), (168, 640), (178, 1500)]
    g.shape(np.array(mirror(body) + body, float), a, E, b, (-28, 0), inside=lambda: g.line([(0, 250), (0, 1500)], 6, INK))
    g.shape(curve([(-70, 200), (-44, 236), (0, 262), (44, 236), (70, 200), (126, 226), (96, 290), (0, 330), (-96, 290), (-126, 226)]), a, E, b, (-8, -10))
    for sx in (-1, 1):
        g.line(curve([(sx * 34, 300), (sx * 40, 370), (sx * 34, 430)], False), 8, 0xB9C2D0, 4)


def hood_back(g):
    g.shape(curve([(0, -220), (120, -200), (170, -90), (168, 40), (130, 160), (0, 250), (-130, 160), (-168, 40), (-170, -90), (-120, -200)]), 0x151A28, 0)


def hood_front(g):
    a, b = 0x3C4A5E, 0x252F40
    rim = [(0, -196), (90, -178), (142, -90), (140, 30), (108, 120), (62, 188), (0, 226)]
    out = [(0, -258), (128, -230), (206, -110), (204, 50), (176, 170), (120, 236), (0, 300)]
    p = skia.Path()
    for q in (out, rim):
        k = g.map(curve(q + mirror(q[1:-1])))
        p.addPoly([skia.Point(float(u), float(v)) for u, v in k], True)
    p.setFillType(skia.PathFillType.kEvenOdd)
    g.c.drawPath(p, paint(a))
    g.c.save()
    g.c.clipPath(p, True)
    g.shape(curve([(60, -280), (170, -90), (150, 80), (90, 240), (0, 320), (320, 320), (320, -280)]), b, 0)
    g.line(curve([(-60, -250), (-168, -110), (-170, 50), (-130, 180)], False), 5, b)
    g.c.restore()
    g.c.drawPath(p, paint(INK, E * g.k ** 0.6))
    for sx in (-1, 1):
        g.line(curve([(sx * 40, 262), (sx * 46, 330), (sx * 40, 400)], False), 8, 0xB9C2D0, 4)


def microphone(g, L):
    """hands for somebody in a suit: one of them round a microphone."""
    g.line([(4, 300), (8, 900)], 15, 0x2A2C3A, 5)
    g.shape(curve([(-15, 236), (15, 236), (20, 320), (-14, 320)]), 0x343748, 5)
    g.shape(oval(0, 214, 31, 35), 0x8B90A6, E, 0x55596E, (-8, -8))
    for q in (-12, 2, 16):
        g.line([(-28, 214 + q), (28, 214 + q)], 3, 0x3A3D50)
    g.line(curve([(-142, 326), (-184, 470), (-192, 600), (-128, 606), (-52, 500)], False), 92, 0x27304E, E)
    g.line(curve([(-120, 596), (-150, 566)], False), 5, 0x181D35)
    with g.at(-46, 494, rot=-0.86):
        g.shape(lines([(-10, -44), (12, -44), (12, 44), (-10, 44)]), 0xDDE2EE, E)
    fist(g, 0, 466, L, 0.0, 1.0)


# ------------------------------------------------------------------ light
def layer(draw, big=1):
    s = skia.Surface(int(W * big), int(H * big))
    draw(s.getCanvas())
    return s.makeImageSnapshot()


def lit(c, draw, tint=0xFFFFFF, rim=None, side=-1, wide=9, dim=0.0, blur=0.0, below=None):
    """Draws somebody in coloured light. rim is a bright edge on one side. dim fades them down into the dark at the bottom."""
    m = c.getTotalMatrix()

    def moved(k):
        k.concat(m)
        draw(k)
    big = c.getBaseLayerSize().width() / W                        # 2 for a thumbnail
    im = layer(moved, big)
    wide, blur, below = wide * big, blur * big, (below or 1000) * big
    c.save()
    c.resetMatrix()
    p = skia.Paint(ColorFilter=skia.ColorFilters.Blend(0xFF000000 | tint, skia.BlendMode.kModulate))
    if blur:
        p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
    c.saveLayer(None, None)
    c.drawImage(im, 0, 0, skia.SamplingOptions(), p)
    if dim:
        q = skia.Paint(BlendMode=skia.BlendMode.kSrcATop, Shader=skia.GradientShader.MakeLinear([(0, below), (0, H * big)], [V.rgb(0x05060F, 0), V.rgb(0x05060F, dim)]))
        c.drawPaint(q)
    c.restore()
    if rim is not None:
        c.saveLayer(None, skia.Paint(BlendMode=skia.BlendMode.kScreen))
        c.drawImage(im, 0, 0, skia.SamplingOptions(), skia.Paint(ColorFilter=skia.ColorFilters.Blend(V.rgb(rim, 1.0), skia.BlendMode.kSrcIn), ImageFilter=skia.ImageFilters.Blur(blur, blur) if blur else None))
        c.drawImage(im, -side * wide, wide * 0.7, skia.SamplingOptions(), skia.Paint(BlendMode=skia.BlendMode.kDstOut, ImageFilter=skia.ImageFilters.Blur(1.5, 1.5)))
        c.restore()
    c.restore()


def glow(c, x, y, r, col, a, sy=1.0):
    c.save()
    c.translate(x, y)
    c.scale(1, sy)
    c.drawCircle(0, 0, r, skia.Paint(BlendMode=skia.BlendMode.kScreen, Shader=skia.GradientShader.MakeRadial((0, 0), r, [V.rgb(col, a), V.rgb(col, a * 0.35), V.rgb(col, 0)], [0, 0.4, 1])))
    c.restore()


def down(c, top, low, y0=0, y1=H):
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [V.rgb(top), V.rgb(low)])))


def beam(c, x, y, x0, x1, y1, col, a):
    p = skia.Path()
    p.addPoly([skia.Point(x - 14, y), skia.Point(x + 14, y), skia.Point(x1, y1), skia.Point(x0, y1)], True)
    c.drawPath(p, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22),
                             Shader=skia.GradientShader.MakeLinear([(0, y), (0, y1)], [V.rgb(col, a), V.rgb(col, 0)])))


def finish(s, dark=0.62, grain=5, seed=1):
    """Dark corners and a little grain."""
    s.getCanvas().drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((540, 860), 1240, [V.rgb(0x03040A, 0), V.rgb(0x03040A, 0), V.rgb(0x03040A, dark)], [0, 0.5, 1])))
    a = s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.int16)
    n = np.random.default_rng(seed).normal(0, grain, (H // 2, W // 2, 1)).astype(np.int16).repeat(2, 0).repeat(2, 1)
    return np.clip(a + n, 0, 255).astype(np.uint8)


def crowd(c, y, s, col, seed, step=120):
    r = np.random.default_rng(seed)
    g = G(c, 0, 1)
    for x in range(-60, 1160, step):
        x, k = x + r.uniform(-24, 24), s * r.uniform(0.88, 1.12)
        with g.at(x, y + r.uniform(-26, 26), k):
            g.shape(oval(0, -10, 50, 62), col, 0)
            if r.random() < 0.5:
                g.shape(curve([(-62, 0), (-46, -62), (0, -80), (46, -62), (62, 0), (68, 84), (-68, 84)]), col, 0)
            g.shape(curve([(-20, 30), (20, 30), (110, 90), (130, 420), (-130, 420), (-110, 90)]), col, 0)


def prom_hall(c):
    down(c, 0x120C2C, 0x4A1E4E, 0, 1500)
    for x in range(-40, 1120, 64):                            # curtain folds
        c.drawRect(skia.Rect.MakeXYWH(x, 0, 30, 1300), paint(0x0C0822, 0, 0.35))
    g = G(c, 0, 0)
    for y0, sag, off in ((150, 120, 0), (250, 150, 50)):      # strings of bulbs
        q = curve([(-60, y0), (240, y0 + sag), (540, y0 + 20), (840, y0 + sag), (1140, y0)], False, 12)
        g.line(q, 4, 0x0A0718)
        for x, y in q[::4]:
            glow(c, x, y + 12, 62, 0xFFC46B, 0.8)
            c.drawCircle(x, y + 12, 9, paint(0xFFF0C4))
    r = np.random.default_rng(3)
    for _ in range(38):                                       # out of focus lights
        glow(c, r.uniform(0, W), r.uniform(420, 1150), r.uniform(16, 46), [0xFF5F9E, 0x6F8BFF, 0xFFC46B][r.integers(3)], r.uniform(0.15, 0.45))
    crowd(c, 1010, 0.62, 0x1B1236, 4, 92)
    crowd(c, 1130, 0.85, 0x110B26, 5, 128)


def trees(c, seed, n, w0, col, base):
    r = np.random.default_rng(seed)
    g = G(c, 0, 1)
    for i in range(n):
        x, w = (i + r.uniform(0.1, 0.9)) * W / n, w0 * r.uniform(0.7, 1.3)
        lean = r.uniform(-30, 30)
        g.shape(np.array([(x - w, base + 30), (x - w * 0.55 + lean, -40), (x + w * 0.55 + lean, -40), (x + w, base + 30)], float), col, 0)
        for _ in range(5):                                    # bare branches
            y, d, ln = r.uniform(80, base * 0.62), r.choice([-1, 1]), w * r.uniform(3, 6)
            q = [(x + lean * 0.4, y), (x + d * ln * 0.55, y - ln * 0.35), (x + d * ln, y - ln * 0.9)]
            g.line(curve(q, False), w * 0.32, col)
            g.line(curve([q[1], (q[1][0] + d * ln * 0.35, q[1][1] - ln * 0.05)], False), w * 0.18, col)


def far_woods(c):
    down(c, 0x0E1B3C, 0x7E9CC4, 0, 1050)
    glow(c, 640, 330, 420, 0xCFE0FF, 0.5)
    c.drawCircle(640, 330, 74, paint(0xEAF2FF))
    for k, (n, w, col, base) in enumerate(((13, 13, 0x5B78A6, 980), (9, 22, 0x3A5280, 1010), (6, 36, 0x1F3158, 1050))):
        trees(c, 20 + k, n, w, col, base)
        glow(c, 540, base - 20, 900, 0x9DB9E0, 0.28, 0.3)


def big_tree(c):
    """Snowy ground, and the tree that George is sitting against."""
    g = G(c, 0, 1)
    g.shape(curve([(-200, 1050), (200, 1010), (560, 1040), (1300, 1000), (1300, 2200), (-200, 2200)]), 0xC4D6EE, 0, 0x8FA9D0, (0, -200))
    # the big tree that George is sitting against
    g.shape(np.vstack([curve([(96, 1190), (138, 1060), (128, 700), (150, 300), (130, -60)], False), curve([(330, -60), (322, 300), (338, 700), (340, 1060), (404, 1190)], False)]), 0x2A2C46, 7, 0x171A30, (-26, 0))
    for x, a, b in ((170, 200, 420), (210, 480, 700), (262, 120, 330), (290, 560, 760), (190, 740, 860)):
        g.line(curve([(x, a), (x + 9, (a + b) / 2), (x - 4, b)], False), 5, 0x12142A)
    for q in ([(150, 420), (60, 340), (-40, 190)], [(326, 330), (430, 220), (470, 60)]):
        g.line(curve(q, False), 34, 0x2A2C46, 6)
        g.line(curve([(x, y - 16) for x, y in q], False), 12, 0xE6EFFB)


# ------------------------------------------------------------------ the two pictures
def prom():
    s = skia.Surface(W, H)
    c = s.getCanvas()

    im = layer(prom_hall)
    c.drawImage(im, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(6, 6, skia.TileMode.kClamp)))
    beam(c, 540, -40, 130, 950, 1700, 0xFFE3B0, 0.50)
    lit(c, lambda k: person(G(k, 0, 1), "ellie", 212, 870, 0.86, gown(0x4F8F86, 0x2E5F60), tilt=0.07, rot=0.02, gaze=(0.8, -0.1), mood="smile", worry=0.35, turn=0.8, blush=0.8),
        0xC9B4DC, 0xFF8FB8, -1, 8, 0.75, 1.2)
    lit(c, lambda k: person(G(k, 0, 1), "sue", 872, 880, 0.86, gown(0x8C2338, 0x561428, (0x2C2B40, 0x1B1A2C)), tilt=-0.05, rot=-0.02, gaze=(-0.55, 0.7), mood="sad", worry=1.0, open_=0.8, turn=-0.7),
        0xB9B4E4, 0x7FA2FF, 1, 8, 0.75, 1.2)

    def dylan(k):
        g = G(k, 0, 1)

        person(g, "dylan", 540, 740, 1.16, suit, tilt=0.02, gaze=(0.95, 0.12), mood="part", worry=1.0, turn=0.25, open_=1.06, hands=lambda L: microphone(g, L))
        with g.at(540, 740, 1.16):                                # one drop of sweat
            g.shape(curve([(-88, -34), (-79, -12), (-88, 0), (-97, -12)]), 0xCFE8FF, 3)
    lit(c, dylan, 0xFFF0DC, 0xFFD48A, -1, 10, 0.7, below=1200)
    glow(c, 540, 330, 520, 0xFFD9A0, 0.22)
    crowd(c, 1800, 1.5, 0x05040E, 9, 210)
    return finish(s)


def woods():
    s = skia.Surface(W, H)
    c = s.getCanvas()

    c.drawImage(layer(far_woods), 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(3, 3, skia.TileMode.kClamp)))
    big_tree(c)
    g = G(c, 0, 1)
    lit(c, lambda k: george(G(k, 0, 1)), 0xC4D4F2, 0xFFB765, 1, 7)
    g.shape(oval(420, 1372, 62, 13), 0x7F99C4, 0)
    g.shape(curve([(20, 1420), (90, 1366), (180, 1376), (240, 1364), (310, 1376), (380, 1368), (470, 1420), (240, 1440)]), 0xBACDE8, 0)
    glow(c, 420, 1320, 330, 0xFFA845, 0.62)
    lantern(g, 420, 1330, 0.85)
    for k in range(7):                                            # footprints that lead away, towards us
        x, y, z = 300 - 10 * k + (28 if k % 2 else -28), 1440 + 62 * k, 0.6 + 0.13 * k
        g.shape(oval(x, y, 19 * z, 11 * z + 5), 0x7F99C4, 0)
    # Dylan, close to us, not looking at it
    lit(c, lambda k: person(G(k, 0, 1), "dylan", 778, 1010, 1.42, hooded, tilt=-0.03, gaze=(-0.95, 0.25), mood="flat", worry=0.9, turn=-0.45, open_=0.95),
        0xA9BCE6, 0xFFB266, -1, 11, 0.55, below=1300)
    glow(c, 672, 1190, 120, 0xDCE8FA, 0.34, 0.6)                  # his breath
    glow(c, 590, 1160, 80, 0xDCE8FA, 0.24, 0.6)
    r = np.random.default_rng(8)
    for k in range(230):                                          # snow
        z = r.uniform(0.3, 1) ** 2
        x, y = r.uniform(0, W), r.uniform(0, H)
        if math.hypot((x - 778) / 190, (y - 1040) / 230) < 1:     # never on his face
            continue
        c.drawCircle(x, y, 2 + 9 * z, skia.Paint(AntiAlias=True, Color=V.rgb(0xF4F9FF, 0.85 - 0.45 * z), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.5 + 3 * z)))
    return finish(s, 0.7)


def lantern(g, x, y, s):
    with g.at(x, y, s, rot=0.2):
        g.line(curve([(-26, -54), (0, -96), (26, -54)], False), 6, 0x2A2433)
        g.shape(lines([(-30, -46), (30, -46), (34, 34), (-34, 34)]), 0xFFD27A, 6)
        g.shape(curve([(0, -26), (15, 6), (0, 26), (-15, 6)]), 0xFFF6D8, 0)
        g.shape(lines([(-36, -60), (36, -60), (32, -42), (-32, -42)]), 0x3A3346, 6)
        g.shape(lines([(-40, 30), (40, 30), (40, 48), (-40, 48)]), 0x3A3346, 6)


def george(g):
    """Old George, sitting against his tree, covered in frost, eyes shut."""
    L = LOOKS["george"]
    coat, coat2 = 0x6B5F6E, 0x463F54
    with g.at(240, 960, 0.62):
        g.shape(curve([(0, 120), (120, 150), (188, 260), (206, 440), (180, 570), (0, 590), (-180, 570), (-206, 440), (-188, 260), (-120, 150)]), coat, 7, coat2, (-20, -8))
        for sx in (-1, 1):                                        # knees pulled up
            g.shape(curve([(sx * 14, 400), (sx * 70, 330), (sx * 134, 376), (sx * 146, 480), (sx * 140, 610), (sx * 44, 610), (sx * 34, 500)]), 0x4A4F68, 7, 0x30344A, (-12, -6))
            g.shape(curve([(sx * 36, 590), (sx * 140, 584), (sx * 168, 650), (sx * 150, 690), (sx * 30, 690)]), 0x2B2838, 7)
            g.shape(curve([(sx * 28, 386), (sx * 70, 324), (sx * 124, 362), (sx * 100, 366), (sx * 70, 352)]), 0xEAF2FC, 5)
        for sx in (1, -1):                                        # arms wrapped round them
            g.line(curve([(sx * 150, 250), (sx * 196, 400), (sx * 130, 462), (sx * 6, 456)], False), 66, coat, 7)
            g.shape(oval(sx * 26, 458, 40, 34), 0x39425E, 7)
        for sx in (-1, 1):                                        # snow that has settled on him
            g.shape(curve([(sx * 194, 300), (sx * 168, 190), (sx * 90, 134), (sx * 50, 150), (sx * 116, 190), (sx * 156, 250)]), 0xEAF2FC, 5)
        with g.at(8, 10, rot=0.16):
            head(g, "george", mood="flat", worry=0.5, shut=True)
            g.shape(curve([(-112, 20), (-76, 66), (-30, 70), (0, 62), (30, 70), (76, 66), (112, 20), (112, 110), (66, 190), (0, 232), (-66, 190), (-112, 110)]), L["hair"], 7, L["hair2"], (-12, -12))
            g.line(curve([(-26, 104), (0, 98), (26, 104)], False), 7, INK)
            for q in ([(-60, 110), (-44, 170)], [(56, 112), (40, 176)], [(0, 140), (0, 206)]):
                g.line(q, 5, L["hair2"])
            g.shape(curve([(-134, -52), (-128, -140), (-60, -196), (40, -200), (124, -146), (134, -52), (0, -78)]), 0x5A4A52, 7, 0x3B313E, (-14, -10))
            g.shape(curve([(-150, -44), (0, -86), (150, -44), (120, -26), (0, -54), (-120, -26)]), 0x4A3D48, 7)
            g.shape(curve([(-124, -140), (-60, -206), (40, -210), (118, -152), (60, -164), (-40, -162)]), 0xF2F7FF, 6)


PICTURES = {"prom": prom, "woods": woods}

if __name__ == "__main__":
    skia.Image.fromarray(np.dstack([PICTURES[sys.argv[1]](), np.full((H, W, 1), 255, np.uint8)]), colorType=skia.kRGBA_8888_ColorType).save(sys.argv[2], skia.kJPEG, 93)
