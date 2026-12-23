"""SORRY COSTS A MEMORY: an "In this town" story in the grown-up cartoon look, for the same channel as dylan_lies.py.

    .venv/bin/python tools/sorry_memory.py --sheet sheet.jpg       every option is in the note at the top of tools/short_kit.py

Saying sorry undoes the last thing you did, and burns one memory. Finn saves his little sister with the biggest sorry of his life,
forgets her, and then says "Sorry, do I know you?", which undoes the last thing he did: saving her. Nobody is shown being hurt.

To reuse: polaroid() burns a photo away, car() can crumple and heal, umbrella(), street_night, hallway, raincoat (a child from head
to wellies, who can run), jumper, and Film.rain, whose drops can stop in the air and fall upwards.
"""
import math
import os
import sys

import numpy as np
import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import short_kit as K
import dylan_lies as D
import teen_look as T
import pendulum_video as V
from cartoon_look import G, curve, lines, oval, paint
from dylan_lies import down, mix, place, shade, words
from pendulum_video import ease, lerp

W, H, PI, INK, E = V.W, V.H, math.pi, T.INK, T.E
GOLD = 0xFFC861
RED, RED2 = 0xA8402C, 0x73281F                                    # the hair they both have
JUMP, JUMP2, STRIPE = 0x2F7F86, 0x1D5560, 0xF0E2C4
COAT, COAT2 = 0xF6C62E, 0xC48F1C

T.LOOKS["finn"] = dict(skin=0xF7D0B6, skin2=0xD39C86, hair=RED, hair2=RED2, shine=0xDB7A50, iris=0x4E8F5C, brow=0x73281F, wide=1.0)
T.LOOKS["maya"] = dict(T.LOOKS["finn"], wide=0.95)
T.STYLE.update(finn="swept", maya="pigtails")
T.GIRLS += ("maya",)
_back, _front = T.hair_back, T.hair_front


def hair_back(g, who):
    _back(g, who)
    if who == "maya":
        L = T.LOOKS[who]
        for sx in (-1, 1):
            g.shape(curve([(sx * 112, -84), (sx * 176, -104), (sx * 226, -30), (sx * 222, 70), (sx * 190, 150), (sx * 168, 84), (sx * 150, 20), (sx * 118, -30)]), L["hair"], E, L["hair2"], (-10, -10))
            g.line(curve([(sx * 150, -70), (sx * 190, 0), (sx * 190, 90)], False), 4, L["hair2"])
            g.shape(oval(sx * 126, -72, 22, 22), 0xF4F0E6, 5)


def hair_front(g, who, blow=0.0):
    _front(g, who, blow)
    L = T.LOOKS[who]
    if who not in ("finn", "maya"):
        return
    for x, y in ((-72, 34), (-56, 44), (-84, 46), (60, 36), (76, 46), (48, 46)):
        T.dot(g, x, y, 4.2, L["skin2"])
    if who == "finn":                                             # pushed up and over to one side
        g.shape(curve([(-114, 2), (-138, -80), (-124, -170), (-72, -218), (10, -250), (96, -232), (146, -178), (140, -80), (114, 2), (106, -50), (92, -96), (30, -108), (-30, -92), (-74, -120), (-100, -56)]), L["hair"], E, L["hair2"], (-12, -12))
        for p in ([(-70, -122), (-40, -180), (30, -222)], [(-20, -98), (20, -160), (92, -204)], [(40, -110), (84, -146), (126, -160)]):
            g.line(curve(p, False), 4.5, L["hair2"])
        g.shape(curve([(-96, -150), (-54, -200), (-34, -196), (-78, -140)]), L["shine"], 0)
    else:
        g.shape(curve([(-116, 10), (-134, -80), (-96, -180), (0, -206), (96, -180), (134, -80), (116, 10), (104, -48), (70, -70), (34, -66), (2, -104), (-30, -66), (-70, -70), (-104, -48)]), L["hair"], E, L["hair2"], (-12, -10))
        g.line(curve([(0, -204), (6, -160), (2, -106)], False), 4, L["hair2"])
        for sx in (-1, 1):
            g.line(curve([(sx * 30, -150), (sx * 80, -120), (sx * 108, -76)], False), 4, L["hair2"])
        g.shape(curve([(-88, -132), (-44, -172), (-30, -162), (-76, -118)]), L["shine"], 0)


T.hair_back, T.hair_front = hair_back, hair_front


# ------------------------------------------------------------------ clothes and things
def jumper(g, L, low=2300):
    T.arms(g, 186, 286, JUMP, JUMP2, low)
    body = [(58, 206), (116, 236), (178, 274), (182, 440), (162, 640), (176, 2300)]
    g.shape(np.array(T.mirror(body) + body, float), JUMP, E, JUMP2, (-26, 0), inside=lambda: g.shape(lines([(-260, 420), (260, 420), (260, 500), (-260, 500)]), STRIPE, 5))
    g.shape(curve([(-64, 190), (0, 226), (64, 190), (72, 226), (0, 272), (-72, 226)]), JUMP2, 5)


def arm(g, pts, col=JUMP, w=82):
    g.line(curve(pts, False), w, col, E)


def raincoat(run=None, reach=0.0, hold=False):
    """A child's yellow raincoat, legs and red wellies: her feet are about 900 below her head. run is a number that goes up as she runs."""
    def wear(g, L):
        for k, sx in enumerate((-1, 1)):
            a = 0.0 if run is None else 0.75 * math.sin(run + PI * k)
            up = 0 if run is None else 60 * max(0, math.cos(run + PI * k))
            with g.at(sx * 58, 640, rot=-a):
                g.shape(lines([(-30, 0), (30, 0), (28, 170 - up), (-28, 170 - up)]), 0x39426A, E)
                g.shape(curve([(-40, 130 - up), (40, 130 - up), (40, 250 - up), (24, 272 - up), (-74, 272 - up), (-78, 236 - up), (-40, 214 - up)]), 0xD8344A, E, 0x9A2034, (-8, -8))
        for sx in (-1, 1):
            if sx > 0 and hold:
                q = [(110, 270), (196, 380), (150, 440)]
            else:
                w = 0 if run is None else 90 * math.sin(run + (0 if sx > 0 else PI))
                q = [(sx * 110, 270), (sx * (168 + 60 * reach), lerp(400, 330, reach)), (sx * (178 + 150 * reach) + w, lerp(540, 300, reach))]
            g.line(curve(q, False), 74, COAT, E)
            g.shape(oval(q[-1][0], q[-1][1] + (0 if hold and sx > 0 else 20 * (1 - reach)), 34, 34), L["skin"], E)
        body = [(56, 200), (112, 232), (140, 290), (164, 460), (214, 690)]
        g.shape(np.array(T.mirror(body) + body, float), COAT, E, COAT2, (-26, 0), inside=lambda: g.line([(0, 240), (0, 700)], 5, INK))
        for y in (330, 440, 550):
            T.dot(g, 22, y, 11, INK)
        g.shape(curve([(-92, 190), (0, 236), (92, 190), (112, 250), (0, 306), (-112, 250)]), COAT, E, COAT2, (-8, -12))
    return wear


def umbrella(g, x, y, s, rot=0.0):
    """x, y is the hand that holds it."""
    with g.at(x, y, s, rot=rot):
        g.line([(0, 60), (0, -420)], 14, 0x3A3346, 4)
        g.line(curve([(0, 50), (4, 96), (36, 100), (44, 70)], False), 14, 0x3A3346, 4)
        rim = [(300 - 100 * k, -330 + (26 if k % 2 else 0)) for k in range(7)]
        g.shape(np.vstack([curve([(-300, -330), (-250, -480), (-120, -590), (0, -620), (120, -590), (250, -480), (300, -330)], False), curve(rim, False)]), 0xD8344A, 7, 0x9A2034, (-26, -14))
        for e in (-150, 0, 150):
            g.line(curve([(0, -616), (e * 0.8, -500), (e * 1.33 / 1.0 if e else 0, -330)], False), 5, 0x9A2034)
        g.line([(0, -618), (0, -650)], 12, 0x3A3346, 4)


def ball(g, x, y, r, rot):
    with g.at(x, y, r / 100, rot=rot):
        def spots():
            for k in range(6):
                a = k * PI * 2 / 5
                px, py = (0, 0) if k == 5 else (86 * math.cos(a), 86 * math.sin(a))
                g.shape(np.array([(px + 34 * math.cos(a0), py + 34 * math.sin(a0)) for a0 in np.arange(5) * PI * 2 / 5 + (PI / 5 if k == 5 else a)]), 0x22202E, 0)
        g.shape(oval(0, 0, 100, 100), 0xF6F4EE, 8, 0xBEBCCB, (-16, -16), inside=spots)


def car(g, x, y, s, crash=0.0, col=0x4C78B8, col2=0x2E4C80, spin=0.0):
    """A car facing left, wheels on y, about 900 long. crash folds its front up."""
    def fold(p):
        d = np.clip(-140 - p[:, 0], 0, None)
        q = p.copy()
        q[:, 0] += crash * (0.42 * d + 12 * np.sin(p[:, 1] * 0.06))* (d > 0)
        q[:, 1] += crash * (-0.20 * d + 26 * np.sin(d * 0.045)) * (d > 0) * (p[:, 1] < -70)
        return q
    with g.at(x, y, s), g.bend(fold):
        def n(p):
            return lines(p, 14)
        g.shape(n([(-190, -250), (-90, -372), (190, -372), (300, -250)]), col, 8, col2, (-14, -12))
        g.shape(n([(-150, -252), (-74, -346), (34, -346), (34, -252)]), 0xBFE0EE, 6, 0x8FB8CC, (-10, -8))
        g.shape(n([(60, -346), (176, -346), (256, -252), (60, -252)]), 0xBFE0EE, 6, 0x8FB8CC, (-10, -8))
        g.shape(n([(-440, -190), (-410, -236), (-190, -256), (330, -256), (430, -226), (446, -100), (430, -60), (-440, -60), (-456, -100)]), col, 8, col2, (-14, -34))
        g.line([(46, -250), (46, -80)], 5)
        g.line([(74, -200), (112, -200)], 10, 0xD8DCE8, 4)
        g.shape(n([(-450, -190), (-404, -200), (-396, -150), (-452, -142)]), 0xFFF0B8, 6)
        g.shape(n([(430, -200), (446, -200), (450, -150), (426, -150)]), 0xE04A4A, 5)
        g.shape(n([(-470, -100), (-380, -100), (-380, -64), (-470, -64)]), 0xB8BCCB, 6)
        for wx in (-280, 280):
            g.shape(oval(wx, -66, 74, 74), 0x22202E, 8)
            g.shape(oval(wx, -66, 40, 40), 0xC8CCD8, 5)
            for k in range(3):
                a = spin + k * PI / 3
                g.line([(wx - 36 * math.cos(a), -66 - 36 * math.sin(a)), (wx + 36 * math.cos(a), -66 + 36 * math.sin(a))], 5)


def dog(g, x, y, s, wag=0.0, name="BISCUIT", gone=0.0, tilt=0.0):
    """Sitting down, his feet on y."""
    fur, fur2, ear = 0xC98A4A, 0x96602E, 0x7A4A28
    with g.at(x, y, s):
        g.line(curve([(120, -60), (200, -110), (230 + 30 * wag, -210)], False), 38, fur, E)
        g.shape(curve([(-90, -330), (90, -330), (150, -120), (150, 0), (-150, 0), (-150, -120)]), fur, E, fur2, (-20, -8))
        g.shape(curve([(-50, -300), (50, -300), (70, -120), (0, -60), (-70, -120)]), 0xF2E2C8, 0)
        for sx in (-1, 1):
            g.shape(curve([(sx * 30, -150), (sx * 92, -150), (sx * 96, -10), (sx * 104, 6), (sx * 20, 6), (sx * 28, -20)]), fur, E, fur2, (-8, -4))
        with g.at(0, -430, rot=tilt):
            g.shape(curve([(0, -130), (90, -110), (124, -10), (90, 90), (0, 120), (-90, 90), (-124, -10), (-90, -110)]), fur, E, fur2, (-14, -10))
            g.shape(curve([(0, -126), (26, -60), (62, 40), (0, 116), (-62, 40), (-26, -60)]), 0xF2E2C8, 0)
            for sx in (-1, 1):
                g.shape(curve([(sx * 70, -118), (sx * 140, -110), (sx * 176, 10), (sx * 150, 96), (sx * 112, 40)]), ear, E, 0x55321C, (-8, -8))
                T.dot(g, sx * 50, -14, 19, INK)
                T.dot(g, sx * 50 - 6, -21, 6, 0xFFFFFF)
                g.line(curve([(sx * 30, -54), (sx * 56, -66), (sx * 78, -50)], False), 7, fur2)
            g.shape(curve([(-30, 24), (30, 24), (16, 50), (0, 58), (-16, 50)]), INK, 4)
            g.line(curve([(-36, 78), (-16, 86), (0, 60), (16, 86), (36, 78)], False), 5)
            g.shape(curve([(-14, 84), (14, 84), (12, 118), (-12, 118)]), 0xE8707A, 4)
        g.line(curve([(-86, -326), (0, -292), (86, -326)], False), 26, 0xC8344A, 5)
        with g.at(0, -218, rot=0.05 * wag):
            g.shape(oval(0, 0, 92, 66), 0xE9C46A, 6, 0xB98A3A, (-8, -8))
            q = g.map([(0, 0)])[0]
            words(g.c, name, q[0], q[1], 34 * g.k, 0x5A3A20, a=1 - gone)
            words(g.c, "?", q[0], q[1], 92 * g.k, 0x8E2438, a=gone)


def cake(g, x, y, s, squash=1.0, candles=None, plate=True):
    """y is the plate."""
    with g.at(x, y, s, sy=squash, sx=1 / math.sqrt(squash)):
        if plate:
            g.shape(oval(0, 0, 230, 38), 0xF1F1F6, 7, 0xB4B6CC, (0, -8))
        for w, a, b in ((180, -4, -110), (130, -110, -190)):
            g.shape(curve([(-w, a - 10), (-w, b), (w, b), (w, a - 10), (0, a + 24)]), 0xF7B7C4, 7, 0xD98A9E, (-16, 0))
            g.shape(np.vstack([curve([(-w - 4, b + 12), (-w * 0.6, b - 26), (0, b - 34), (w * 0.6, b - 26), (w + 4, b + 12)], False), curve([(w, b + 24), (w * 0.7, b + 46), (w * 0.4, b + 18), (0, b + 52), (-w * 0.4, b + 20), (-w * 0.72, b + 50), (-w, b + 24)], False)]), 0xFFF6E8, 6, 0xDCCFC4, (-8, -6))
        for cx in (-80, -28, 28, 80):
            g.shape(oval(cx, -222, 19, 19), 0xD8344A, 5, 0x9A2034, (-4, -4))
        if candles:
            for cx, ch in zip((-34, 34), candles):
                q = g.map([(cx, -290)])[0]
                f = V.font("cap", 110 * g.k)
                g.c.drawString(ch, q[0] - f.measureText(ch) / 2, q[1] + 38 * g.k, f, V.pen(INK, 14 * g.k))
                g.c.drawString(ch, q[0] - f.measureText(ch) / 2, q[1] + 38 * g.k, f, paint(0x5FB8D8))
                g.shape(curve([(cx, -400), (cx + 13, -366), (cx, -350), (cx - 13, -366)]), 0xFFD27A, 4)


# ------------------------------------------------------------------ photos. Each one is drawn in the square from 40 to 1040 across, 200 to 1200 down
def sunny(c, sea=False):
    down(c, 0x6FC0EC, 0xEAF6E0, 100, 900)
    c.drawCircle(860, 340, 70, paint(0xFFF6C8))
    g = G(c, 0, 1)
    if sea:
        g.shape(lines([(-100, 700), (1200, 700), (1200, 960), (-100, 960)]), 0x3F96C4, 0)
        for x, y in ((120, 760), (420, 800), (760, 750), (930, 830), (240, 860)):
            g.line(curve([(x - 60, y), (x, y - 10), (x + 60, y)], False), 6, 0xBFE6F4)
        g.shape(curve([(-200, 920), (300, 900), (800, 930), (1300, 900), (1300, 1500), (-200, 1500)]), 0xF0D49A, 0)
    else:
        g.shape(curve([(-200, 820), (200, 760), (560, 800), (900, 750), (1300, 810), (1300, 1500), (-200, 1500)]), 0x7FBE5A, 0)
        for x in (90, 960):
            g.line([(x, 860), (x, 620)], 30, 0x7A5238)
            g.shape(oval(x, 560, 140, 120), 0x4F9A4A, 6, 0x357A3A, (-16, -16))
    return g


def ph_dog(c):
    g = sunny(c)
    T.person(g, "finn", 330, 640, 0.9, jumper, tilt=0.06, mood="smile", gaze=(0.7, 0.1), worry=0.2)
    dog(g, 750, 1190, 0.98)


def ph_birthday(c):
    down(c, 0x8A4A6A, 0x4A2A4E, 100, 1200)
    g = G(c, 0, 1)
    for k in range(9):
        x = 60 + 120 * k
        g.shape(np.array([(x - 44, 250 + 24 * math.sin(k)), (x + 44, 250 + 24 * math.sin(k + 0.6)), (x, 340)], float), (0xF2C230, 0x5FB8D8, 0xE8485A)[k % 3], 5)
    T.person(g, "mum", 250, 660, 0.85, T.top(0x4A7A8A, 0x305464), tilt=0.06, mood="smile", gaze=(0.8, 0.3), worry=0.2)
    T.person(g, "maya", 850, 780, 0.74, T.top(0xE0A84A, 0xB07E2E), tilt=-0.08, mood="smile", gaze=(-0.8, 0.2), worry=0.2, blush=0.5)

    def cone(q):
        q.shape(np.array([(-74, -196), (0, -380), (74, -200), (0, -180)], float), 0xE8485A, 6, 0xA82A40, (-12, 0))
        q.shape(oval(0, -384, 22, 22), 0xF2C230, 5)
    T.person(g, "finn", 550, 660, 0.88, jumper, mood="smile", gaze=(0, 0.6), worry=0.2, hat=cone)
    cake(g, 550, 1160, 1.0, candles="10")
    T.glow(c, 550, 800, 420, GOLD, 0.45)


def ph_beach(c):
    g = sunny(c, True)
    T.person(g, "finn", 350, 620, 0.95, T.top(0xE8704A, 0xB04A30), tilt=0.07, mood="smile", gaze=(0.5, 0.1), worry=0.2, blush=0.4)
    T.person(g, "maya", 710, 760, 0.82, T.top(0xF08AB0, 0xC05A84), tilt=-0.1, mood="smile", gaze=(-0.2, 0), worry=0.2, blush=0.6)
    with g.at(560, 1130, 0.9):
        for x in (-110, 0, 110):
            g.shape(lines([(x - 52, 60), (x - 40, -70), (x + 40, -70), (x + 52, 60)]), 0xE2BC6A, 6, 0xB98A3A, (-10, 0))
        g.line([(0, -70), (0, -180)], 7)
        g.shape(np.array([(0, -180), (74, -154), (0, -128)], float), 0xD8344A, 5)


def ph_us(c):
    g = sunny(c)
    T.person(g, "maya", 690, 760, 0.88, T.top(0xE0A84A, 0xB07E2E), tilt=-0.2, mood="smile", gaze=(-0.4, -0.2), worry=0.2, blush=0.7)
    T.person(g, "finn", 420, 620, 1.0, jumper, tilt=0.14, mood="smile", gaze=(0.6, 0.3), worry=0.2, blush=0.4)
    arm(g, [(560, 940), (720, 1010), (860, 990)])
    g.shape(oval(872, 984, 42, 38), T.LOOKS["finn"]["skin"], E)


def ph_mum(c):
    g = sunny(c)
    T.person(g, "mum", 640, 580, 1.0, T.top(0x7A4A6A, 0x54304A), tilt=-0.08, mood="smile", gaze=(-0.6, 0.3), worry=0.2)
    T.person(g, "finn", 380, 760, 0.86, jumper, tilt=0.1, mood="smile", worry=0.2)


def ph_nan(c):
    down(c, 0xA88A6A, 0x6A4A44, 100, 1200)
    g = G(c, 0, 1)
    T.person(g, "nan", 380, 640, 0.95, T.top(0x6A7AA8, 0x46527A), tilt=0.06, mood="smile", worry=0.2)
    T.person(g, "finn", 740, 720, 0.88, jumper, tilt=-0.08, mood="smile", gaze=(-0.6, 0), worry=0.2)


def ph_friends(c):
    down(c, 0xE8A86A, 0x8A5A7A, 100, 1200)
    g = G(c, 0, 1)
    T.person(g, "raj", 260, 660, 0.85, T.top(0x8A3A3A, 0x5A2428), tilt=0.08, mood="smile", worry=0.2)
    T.person(g, "ana", 840, 680, 0.85, T.top(0x9A5A3A, 0x6A3A28), tilt=-0.08, mood="smile", worry=0.2)
    T.person(g, "finn", 550, 620, 0.9, jumper, mood="forced", worry=0.1)


PHOTOS = dict(dog=ph_dog, birthday=ph_birthday, beach=ph_beach, us=ph_us, mum=ph_mum, nan=ph_nan, friends=ph_friends)
NOTES = dict(dog="me and Biscuit", birthday="I'm 10!", beach="best summer ever", us="me and Maya", mum="with Mum", nan="Nan's house", friends="us lot")
PW, PH = 480, 580


def photo(name, store={}):
    if name not in store:
        s = skia.Surface(PW, PH)
        c = s.getCanvas()
        c.clear(0xFFEDE7DA)
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(26, 26, 428, 428))
        c.translate(26, 26)
        c.scale(0.428, 0.428)
        c.translate(-40, -200)
        PHOTOS[name](c)
        c.restore()
        words(c, NOTES[name], PW / 2, 512, 46, 0x3A3F5C, -1.5, "txt")
        store[name] = s.toarray(colorType=skia.kRGBA_8888_ColorType)
    return store[name]


def burn_map(store={}):
    """0 where a photo catches fire first, 1 where it goes last."""
    if not store:
        r, f = np.random.default_rng(7), 0
        for n, a in ((5, 0.5), (13, 0.3), (40, 0.12)):
            q = skia.Image.fromarray(np.dstack([r.integers(0, 256, (n, n), np.uint8)] * 3 + [np.full((n, n), 255, np.uint8)]), colorType=skia.kRGBA_8888_ColorType)
            f = f + a * q.resize(PW, PH, skia.SamplingOptions(skia.CubicResampler.Mitchell())).toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0] / 255.0
        y, x = np.mgrid[0:PH, 0:PW]
        f = f + 0.9 * (x / PW * 0.5 + 1 - y / PH)
        store[0] = ((f - f.min()) / (f.max() - f.min())).astype(np.float32)
    return store[0]


def polaroid(c, name, x, y, size, rot=0.0, burn=0.0, t=0.0, shadow=0.5):
    """size is its width. burn 0 is whole and 1 is gone."""
    if burn >= 1:
        return
    a = photo(name)
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    k = size / PW
    c.scale(k, k)
    if burn > 0:
        f, b = burn_map(), burn * 1.12
        a, d = a.copy(), f - b
        a[..., :3] = (a[..., :3] * np.clip(d * 9, 0, 1)[..., None]).astype(np.uint8)
        hot = d < 0.035
        a[hot, :3] = (255, 150, 50)
        a[d < 0.014, :3] = (255, 232, 160)
        a[..., 3] = np.where(d < 0, 0, 255)
    elif shadow:
        c.drawRect(skia.Rect.MakeXYWH(-PW / 2 + 8, -PH / 2 + 14, PW, PH), skia.Paint(Color=V.rgb(0x04030A, shadow), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12)))
    c.drawImage(skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType), -PW / 2, -PH / 2, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(AntiAlias=True))
    if 0 < burn < 1:
        r = np.random.default_rng(3)
        gy = PH / 2 - PH * burn * 0.95
        T.glow(c, -60, gy, 330, 0xFF8A30, 0.55 * math.sin(PI * burn) ** 0.5)
        for q in range(34):                                       # sparks
            life = (t * r.uniform(0.6, 1.3) + r.random()) % 1
            sx, sy = r.uniform(-PW / 2, PW / 2) + 30 * math.sin(6 * life + q), gy + r.uniform(-70, 70) - 330 * life
            c.drawCircle(sx, sy, 5.5 * (1 - life) + 1, paint((0xFFB050, 0xFFE0A0, 0xFF7030)[q % 3], 0, 1 - life))
    c.restore()


# ------------------------------------------------------------------ places
def street_night(c):
    down(c, 0x0B1230, 0x34406E, -100, 1000)
    g = G(c, 0, 1)
    for k in range(9):
        x = -160 + 170 * k
        g.shape(oval(x, 760 + 30 * math.sin(k * 2), 150, 130), 0x18204A, 0)
    r = np.random.default_rng(4)
    for k, x in enumerate((-60, 270, 610, 950, 1260)):
        h = (330, 380, 340, 400, 340)[k]
        D.house(g, x, 980, 290, h, (0x2C3560, 0x353262, 0x2A3A60)[k % 3], 0x1A2046, 0x6F86C0)
        for wx, wy in ((-74, -h * 0.72), (74, -h * 0.72), (-74, -h * 0.3)):
            on = r.random() < 0.6
            g.shape(lines([(x + wx - 34, 980 + wy - 40), (x + wx + 34, 980 + wy - 40), (x + wx + 34, 980 + wy + 40), (x + wx - 34, 980 + wy + 40)]), 0xFFD27A if on else 0x141A3A, 5)
            g.line([(x + wx, 980 + wy - 40), (x + wx, 980 + wy + 40)], 4)
            if on:
                T.glow(c, x + wx, 980 + wy, 110, 0xFFB75A, 0.45)
        g.shape(lines([(x + 40, 860), (x + 108, 860), (x + 108, 980), (x + 40, 980)]), 0x5A2A3E, 5)
    g.shape(lines([(-300, 980), (1400, 980), (1400, 1100), (-300, 1100)]), 0x4A5684, 6, 0x36406A, (0, -30))
    for x in range(-280, 1400, 130):
        g.line([(x, 984), (x - 30, 1070)], 3, 0x2C3560)
    g.shape(lines([(-300, 1100), (1400, 1100), (1400, 2400), (-300, 2400)]), 0x1B2244, 6)
    for x in range(-260, 1400, 330):
        g.shape(lines([(x, 1400), (x + 170, 1400), (x + 150, 1424), (x - 24, 1424)]), 0x8F9AC4, 0)
    for x, col, w in ((250, 0xFFC070, 90), (430, 0x7FA2FF, 40), (690, 0xFFB75A, 36), (980, 0x7FA2FF, 50), (60, 0xFFB75A, 30)):   # wet road
        c.drawRect(skia.Rect.MakeXYWH(x - w, 1104, 2 * w, 640), skia.Paint(BlendMode=skia.BlendMode.kScreen, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26),
                   Shader=skia.GradientShader.MakeLinear([(0, 1104), (0, 1740)], [V.rgb(col, 0.42), V.rgb(col, 0)])))
    g.line([(250, 1060), (250, 470)], 16, 0x10142C)
    g.line(curve([(250, 480), (262, 430), (330, 420)], False), 14, 0x10142C)
    g.shape(lines([(300, 412), (376, 412), (366, 446), (310, 446)]), 0xFFE8B8, 5)
    T.glow(c, 338, 440, 330, 0xFFC070, 0.75)
    T.beam(c, 338, 440, 90, 590, 1080, 0xFFD49A, 0.35)


def road_day(c):
    down(c, 0x7FC0E6, 0xFBE8C8, -100, 950)
    g = G(c, 0, 1)
    for k, x in enumerate((40, 440, 860, 1240)):
        D.house(g, x, 960, 340, 330 + 40 * (k % 2), (0xE8C9A0, 0xC9D8B8, 0xE0B0A0)[k % 3], 0x9A5040, 0xFFE0B0)
        for wx in (-80, 80):
            g.shape(lines([(x + wx - 38, 720), (x + wx + 38, 720), (x + wx + 38, 810), (x + wx - 38, 810)]), 0x8FC8E4, 6)
    g.shape(lines([(-300, 960), (1400, 960), (1400, 1080), (-300, 1080)]), 0xC8C2BA, 6, 0xA09A98, (0, -30))
    g.shape(lines([(-300, 1080), (1400, 1080), (1400, 2400), (-300, 2400)]), 0x6A6E80, 6)
    for x in range(-260, 1400, 330):
        g.shape(lines([(x, 1420), (x + 170, 1420), (x + 150, 1444), (x - 24, 1444)]), 0xE8E6EE, 0)


def hallway(c, door=1.0):
    down(c, 0x6A4A44, 0x3E2A36)
    g = G(c, 0, 1)
    for x in range(-180, 1300, 70):
        c.drawRect(skia.Rect.MakeXYWH(x, -200, 30, 1500), paint(0x7E5A4C, 0, 0.35))
    g.shape(lines([(-200, 1240), (1400, 1240), (1400, 2300), (-200, 2300)]), 0x8A5A40, 6, 0x6A4232, (0, -900))
    for y in (1300, 1390, 1520, 1700):
        g.line([(-200, y), (1400, y)], 4, 0x5A3628)
    g.line([(-200, 1226), (1400, 1226)], 26, 0xE0D0BC, 5)
    g.shape(lines([(300, 250), (800, 250), (800, 1250), (300, 1250)]), 0xE0D0BC, 7)
    g.shape(lines([(340, 290), (760, 290), (760, 1250), (340, 1250)]), 0x141C40, 6, inside=lambda: (
        D.house(g, 440, 1010, 250, 240, 0x2C3560, 0x1A2046, 0x6F86C0), D.house(g, 690, 1010, 220, 280, 0x353262, 0x1A2046, 0x6F86C0), T.glow(c, 420, 880, 110, 0xFFB75A, 0.8),
        g.shape(lines([(300, 1010), (800, 1010), (800, 1300), (300, 1300)]), 0x2A3462, 5)))
    g.shape(np.array([(760, 290), (930, 230), (930, 1330), (760, 1250)], float), 0x8E2438, 7, 0x661628, (-14, 0))      # the open door
    g.shape(oval(900, 800, 13, 17), 0xE9C46A, 5)
    for x, y, col in ((110, 520, 0x5A7A9A), (1010, 480, 0x7A9A6A)):
        g.shape(lines([(x - 80, y - 100), (x + 80, y - 100), (x + 80, y + 100), (x - 80, y + 100)]), 0xD8A850, 7)
        g.shape(lines([(x - 60, y - 80), (x + 60, y - 80), (x + 60, y + 80), (x - 60, y + 80)]), col, 5)
    T.glow(c, 120, 60, 800, 0xFFC27A, 0.5)


def cork(c):
    down(c, 0x3A2A3E, 0x1E1628)
    r = np.random.default_rng(6)
    for _ in range(700):
        c.drawCircle(r.uniform(-200, 1280), r.uniform(-200, 2100), r.uniform(2, 6), paint(0x6A4A54, 0, 0.35))
    g = G(c, 0, 1)
    for y in (330, 760, 1190):
        g.line(curve([(-200, y - 30), (540, y + 24), (1300, y - 30)], False), 5, 0xB8A48A)


def dim_warm(c):
    down(c, 0x1A1028, 0x34182A)
    T.glow(c, 540, 850, 900, 0x9A4A2A, 0.6)


# ------------------------------------------------------------------ the video
def shards(seed=5, nx=6, ny=7):
    """The window, cut into pieces."""
    r = np.random.default_rng(seed)
    p = np.array([[(x + (r.uniform(-0.32, 0.32) if 0 < x < nx else 0), y + (r.uniform(-0.32, 0.32) if 0 < y < ny else 0)) for x in range(nx + 1)] for y in range(ny + 1)]) / (nx, ny)
    out = []
    for y in range(ny):
        for x in range(nx):
            a, b, c, d = p[y, x], p[y, x + 1], p[y + 1, x + 1], p[y + 1, x]
            out += [np.array([a, b, c]), np.array([a, c, d])] if r.random() < 0.5 else [np.array([a, b, d]), np.array([b, c, d])]
    return out, [(r.uniform(0.6, 1.6), r.uniform(-7, 7), r.uniform(0.5, 1.5)) for _ in out]


SHARDS = shards()


class Film(D.Film):
    SCRIPT = [
        ("hook", "In this town, saying sorry undoes the last thing you did.", 0.45),
        ("cost", "But it costs you a memory.", 0.75),
        ("cake", "Drop your nan's cake? Say sorry, and it's back on the plate.", 0.50),
        ("dog", "But now you've forgotten your dog's name.", 0.70),
        ("bigger", "The bigger the mistake, the bigger the memory.", 0.60),
        ("accident", "And it works, even if you say it by accident.", 0.75),
        ("finn", "I'm Finn. I used to say it all the time.", 0.55),
        ("car", "I crashed my mum's car. Sorry.", 0.45),
        ("tenth", "There went my tenth birthday.", 0.50),
        ("phone", "I smashed my sister's phone. Sorry.", 0.45),
        ("beach", "There went our summer at the beach.", 0.80),
        ("shout", "Then last night, I shouted at my little sister, Maya.", 0.40),
        ("away", "I told her to go away. So she did.", 0.45),
        ("road", "She ran out in the rain. Straight into the road.", 0.55),
        ("heard", "I never saw the car. I only heard it.", 1.30),
        ("said", "So I said the biggest sorry of my life.", 0.90),
        ("rain", "And the rain went up. The car rolled back.", 0.45),
        ("safe", "And there was Maya. Safe.", 2.00),
        ("ask", "She smiled, and said, Finn, are you okay?", 0.60),
        ("know", "And I said, Sorry. Do I know you?", 1.70),
        ("undo", "Sorry undoes the last thing you did.", 0.70),
        ("last", "And the last thing I did, was save her.", 1.60),
    ]
    SAY = {"undo": "Sorry, un-does the last thing you did."}
    SCENES = [("hook", 0, "window")]
    CUTS = [("cost-0.15", "costs"), ("cake-0.3", "nans_cake"), ("dog-0.25", "forgot"), ("bigger-0.25", "wall"), ("accident-0.25", "oops"), ("finn-0.25", "me"), ("car-0.2", "crash"),
            ("tenth-0.12", "tenth"), ("phone-0.15", "phone"), ("beach-0.12", "beach"), ("shout-0.35", "shouting"), ("away-0.2", "go_away"), ("away:so-0.15", "gone"), ("road-0.15", "runs"),
            ("heard-0.2", "headlights"), ("END heard+0.12", "umbrella"), ("said-0.25", "biggest"), ("rain-0.2", "rain_up"), ("safe-0.2", "safe"), ("END safe+0.3", "us"),
            ("ask-0.2", "ask"), ("know-0.2", "know"), ("END know+0.25", "smile_goes"), ("undo-0.2", "pulled_back"), ("last-0.2", "blank"), ("last:was-0.12", "windscreen")]
    THUMB = ("know:know", "SORRY...", "DO I KNOW YOU?")

    def __init__(self):
        K.Maths.__init__(self)
        begin = [0.0] + [self.E[w[4:].split("+")[0]] + float(w.split("+")[1]) if w.startswith("END") else self.when(w) for w, _ in self.CUTS]
        assert begin == sorted(begin), begin
        self.cuts = list(zip(begin, begin[1:] + [self.dur], ["window"] + [f for _, f in self.CUTS]))
        self.cut = {f: a for a, _, f in self.cuts}
        self.black = self.E["last"] + 0.75
        # how fast the rain falls: 1 is normal, 0 hangs in the air, below 0 goes up
        x, k = np.arange(0, self.dur + 1, 0.01), self.at("rain", "rain")
        v = np.interp(x, [k - 0.5, k - 0.05, k + 0.35, self.E["rain"], self.S["safe"] + 0.1, self.E["safe"] + 0.4, self.S["ask"], self.at("know", "sorry") + 0.1, self.at("know", "sorry") + 0.5, self.S["undo"] - 0.3, self.at("undo", "last"), self.E["undo"] + 0.3, self.S["last"] + 0.2],
                      [1, 0, -1.1, -1.1, 0.12, 0.12, 0.6, 0.6, 0.05, 0.0, -1.0, -1.0, 1.25])
        self._rain = np.cumsum(v) * 0.01

    def rain(self, c, n=150, seed=3, col=0xCFE0FF, a=0.55, keep=None):
        p = float(np.interp(self.now, np.arange(len(self._rain)) * 0.01, self._rain))
        q = float(np.interp(self.now - 0.05, np.arange(len(self._rain)) * 0.01, self._rain))
        fast = min(1, abs(p - q) / 0.05)
        r = np.random.default_rng(seed)
        for _ in range(n):
            z = r.uniform(0.35, 1)
            y = (r.uniform(0, 2100) + p * 1900 * z) % 2100 - 90
            x = (r.uniform(0, 1300) - 0.12 * y) % 1240 - 80
            if keep and math.hypot((x - keep[0]) / keep[2], (y - keep[1]) / keep[3]) < 1:
                continue
            ln = lerp(7, 70 * z, fast)
            c.drawLine(x, y, x + 0.12 * ln, y - ln, paint(col, lerp(7, 4.5, fast) * z, a * z))

    def pulse(self, c, x, y, s, g=1.0):
        """The gold ring that goes out when somebody says sorry. s is how long ago."""
        if 0 < s < 0.9:
            q = 1 - (1 - s / 0.9) ** 2.2
            T.glow(c, x, y, 420 + 500 * q, GOLD, 0.5 * g * (1 - q))
            for w, k in ((44, 0.35), (12, 0.95)):
                c.drawCircle(x, y, 60 + 1250 * q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w * (1 - 0.5 * q), Color=V.rgb(GOLD, k * g * (1 - q)), BlendMode=skia.BlendMode.kScreen))

    def thumbnail(self, out):
        self.poster = True
        super().thumbnail(out)

    # ---- the rule
    def window(self, c, u, t):
        """A football comes through the window at us, stops in the air, and it all goes back."""
        un = self.at("hook", "undoes")
        out = 1 - (1 - min(1, (t + 0.10) / 0.95)) ** 2.4
        p = (out + 0.05 * max(0, t - 0.85)) * (1 - ease(t, un - 0.05, 1.05))
        with self.cam(c, 540, 860, lerp(1.0, 1.08, u), 3 + 5 * (1 - min(1, t * 1.6))):
            place(c, "garden", D.garden, 5)
            m = "wince" if p > 0.1 else "smile"
            self.who(c, "finn", 540, 800, 0.62, jumper, 0xFFF0D0, 0xFFF3B0, 1, 0.2, seed=1, mood=m, worry=lerp(0.2, 1.1, min(1, p * 3)), gaze=(0, 0))
            g = G(c, 0, 1)
            x0, y0, x1, y1 = 150, 330, 930, 1330
            wall = skia.Path()
            wall.addRect(skia.Rect.MakeLTRB(-300, -300, 1400, 2300))
            wall.addRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
            wall.setFillType(skia.PathFillType.kEvenOdd)
            c.save()
            c.clipPath(wall, True)
            place(c, "inside", lambda k: (down(k, 0x5A4058, 0x33243C), [k.drawRect(skia.Rect.MakeXYWH(q, -200, 34, 2400), paint(0x6E4E66, 0, 0.4)) for q in range(-190, 1300, 80)]))
            c.restore()
            for a, b, w in (((x0, y0), (x1, y0), 34), ((x0, y0), (x0, y1), 34), ((x1, y0), (x1, y1), 34)):
                g.line([a, b], w, 0xF0E6D6, 6)
            g.shape(lines([(x0 - 60, y1 - 10), (x1 + 60, y1 - 10), (x1 + 60, y1 + 44), (x0 - 60, y1 + 44)]), 0xF0E6D6, 6, 0xC4B6A8, (0, -14))
            polys, move = SHARDS
            cx, cy = 560, 800
            for q, (sp, rot, z) in sorted(zip(polys, move), key=lambda k: k[1][2]):
                pts = q * (x1 - x0 - 30, y1 - y0 - 40) + (x0 + 15, y0 + 15)
                mid = pts.mean(0)
                d = mid - (cx, cy)
                r = math.hypot(*d) + 40
                k = 1 + 1.5 * p * z
                a = rot * p * 0.5
                m2 = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
                pts2 = (pts - mid) @ m2 * k * (1, 1 - 0.5 * abs(math.sin(rot * p))) + mid + d / r * 620 * sp * p * (0.4 + 200 / r) + (0, 120 * p * p)
                pa = skia.Path()
                pa.addPoly([skia.Point(*map(float, w)) for w in pts2], True)
                c.drawPath(pa, paint(0xDCF2FF, 0, 0.16 + 0.42 * min(1, p * 2) * (0.5 + 0.5 * math.sin(rot * 3 + rot * p * 2))))
                if p > 0.004:
                    c.drawPath(pa, paint(0xFFFFFF, 3.5, min(1, 0.2 + p * 3)))
            if p < 0.004:
                for x in (300, 420):
                    c.drawLine(x, 1180, x + 330, 520, paint(0xFFFFFF, 16, 0.22))
            b = p
            ball(g, lerp(560, 620, b), lerp(800, 930, b), lerp(60, 200, b), 6 * b + 1)
        self.pulse(c, 540, 800, t - un + 0.05)

    def costs(self, c, u, t):
        """The photo leaves his head and burns. He doesn't notice."""
        q = ease(t, 0.0, 0.55)
        b = ease(self.since("cost", "memory"), -0.25, 1.0)
        with self.cam(c, 540, 860, lerp(1.0, 1.08, u)):
            place(c, "garden", D.garden, 9, 0, 0, 1.2)
            shade(c, 0x1A0C22, 0.45)
            self.who(c, "finn", 370, 930, 1.2, jumper, 0xF2D8D0, 0xFFB060, 1, 0.4, seed=5, mood="flat", worry=lerp(0.9, 0.35, b), gaze=(lerp(0.5, 0, b), lerp(-0.8, 0, b)), tilt=lerp(0, -0.06, b))
            polaroid(c, "mum", lerp(480, 740, q), lerp(720, 500, q) + 8 * math.sin(self.now * 2), lerp(120, 480, q), lerp(-30, 7, q) + 2 * math.sin(self.now * 1.7), b, self.now)

    def nans_cake(self, c, u, t):
        s = self.since("cake", "sorry")
        fall = min(1, max(0, t - 0.25) / 0.35) ** 2
        back = ease(self.since("cake", "back"), -0.55, 0.55)
        p = fall * (1 - back)
        with self.cam(c, 540, 900, lerp(1.0, 1.07, u), 3):
            place(c, "nan_room", D.nan_room, 3)
            sad = p > 0.5
            self.who(c, "nan", 280, 760, 0.98, T.top(0x6A7AA8, 0x46527A), 0xFFEBD0, 0xFFD9A0, -1, 0.3, seed=1, mood="sad" if sad else "smile", gaze=(0.5, 0.8 if sad else 0.2), turn=0.4, worry=1.0 if sad else 0.2, tilt=0.05)
            self.who(c, "tom", 800, 760, 1.02, T.top(0x4A6A5A, 0x30483C), 0xFFEBD0, 0xFFD9A0, -1, 0.3, seed=3, mood="part" if 0 < s < 0.45 else "wince" if sad else "smile", gaze=(-0.6, 0.6), turn=-0.4, worry=1.0 if sad else 0.2)
            g = G(c, self.now, 1.2)
            g.shape(lines([(-200, 1240), (1300, 1240), (1300, 2300), (-200, 2300)]), 0xD8C8B8, 7, 0xB09A8C, (0, -900))
            for x in range(-160, 1300, 120):
                c.drawRect(skia.Rect.MakeXYWH(x, 1246, 56, 900), paint(0xA8394A, 0, 0.28))
            g.shape(oval(540, 1300, 250, 42), 0xF1F1F6, 7, 0xB4B6CC, (0, -10))
            if p > 0.97:
                j = min(1, max(0, t - 0.6) / 0.25)
                g.shape(curve([(250, 1310), (330, 1250), (430, 1262), (520, 1220), (640, 1256), (740, 1240), (840, 1306), (760, 1350), (600, 1338), (480, 1366), (340, 1344)]), 0xFFF6E8, 7, 0xDCCFC4, (-10, -10))
                g.shape(curve([(380, 1290), (440, 1214), (560, 1196), (680, 1226), (720, 1296), (560, 1330)]), 0xF7B7C4, 7, 0xD98A9E, (-12, -10))
                for k, (x, y) in enumerate(((440, 1236), (610, 1214), (790, 1290), (300, 1290))):
                    g.shape(oval(x, y, 19, 19), 0xD8344A, 5)
            else:
                with g.at(540, 1300 - 330 * math.sin(PI * min(1, p * 1.0)) * (1 if back > 0 else 0.35), rot=PI * p):
                    cake(g, 0, 150 * p, 1.0, plate=False)
            for k in range(14):                                   # cream that flies off, and flies back
                a, q = k * 0.45 + 0.1, p if back > 0 else ease(t, 0.55, 0.4)
                if 0.02 < q:
                    c.drawCircle(540 + 420 * q * math.cos(a), 1240 - 360 * math.sin(PI * min(1, q) * 0.8) * abs(math.sin(a)) + 80 * q, 13, paint(0xFFF6E8 if k % 3 else 0xF7B7C4))
        self.pulse(c, 800, 850, s)

    def forgot(self, c, u, t):
        q = ease(self.since("dog", "forgotten"), 0.0, 0.7)
        with self.cam(c, 540, 900, lerp(1.0, 1.1, ease(u, 0, 1))):
            place(c, "garden", D.garden, 5)
            self.who(c, "tom", 300, 760, 1.02, T.top(0x4A6A5A, 0x30483C), 0xFFF0D0, 0xFFF3B0, 1, 0.3, seed=3, mood="smile" if q < 0.4 else "flat", gaze=(0.8, 0.7), turn=0.5, worry=lerp(0.2, 1.0, q), tilt=lerp(0, -0.09, q))
            dog(G(c, self.now, 1.2), 720, 1370, 1.12, math.sin(self.now * 14) * (1 - 0.8 * q), gone=q, tilt=0.16 * q)

    def wall(self, c, u, t):
        """A little photo burns on "mistake", and a huge one on "memory"."""
        a, b = ease(self.since("bigger", "mistake"), -0.3, 0.9), ease(self.since("bigger", "memory"), -0.1, 1.2)
        q = ease(self.since("bigger", "bigger", 1), -0.35, 0.6)
        with self.cam(c, 540, 850, lerp(1.0, 1.06, u)):
            place(c, "cork", cork, 0, 0, 0, lerp(1.0, 1.2, q))
            for k, (n, x, y, r) in enumerate((("nan", 200, 420, -5), ("dog", 540, 470, 3), ("friends", 890, 410, 6), ("beach", 190, 860, 4), ("birthday", 890, 850, -5), ("mum", 230, 1270, -3), ("friends", 860, 1280, 3))):
                polaroid(c, n, 540 + (x - 540) * (1 + 0.5 * q), 850 + (y - 850) * (1 + 0.3 * q), 270, r + 1.2 * math.sin(self.now * 1.6 + k), a if k == 1 else 0, self.now)
            polaroid(c, "us", 540, lerp(880, 830, q), lerp(290, 800, q), lerp(-3, 2, q), b * 0.98, self.now)

    def oops(self, c, u, t):
        s = self.since("accident", "accident")
        q = ease(s, 0.0, 0.16)
        with self.cam(c, 540, 880, lerp(1.0, 1.1, ease(u, 0, 1)), 2 + 4 * (0 < s < 0.4)):
            place(c, "road_day", road_day, 6, 0, 0, 1.2)
            g = G(c, 0, 1)
            g.line([(850, 1500), (850, 560)], 22, 0x8B90A6, 5)
            g.shape(lines([(660, 300), (1040, 300), (1040, 640), (660, 640)]), 0xF2C230, 8, 0xC4941C, (-10, -10))
            for w, y, z in (("THINK", 372, 84), ("BEFORE YOU", 462, 50), ("SORRY", 556, 84)):
                words(c, w, 850, y, z, INK)

            def clap(g2, L):
                y = lerp(560, 118, q)
                g2.line(curve([(170, 340), (270, 520), (190, lerp(640, 330, q)), (60, y + 40)], False), 78, 0x8A3A3A, E)
                with g2.at(22, y, 1.0, rot=-0.5):
                    g2.shape(oval(6, 6, 58, 44), L["skin"], E, L["skin2"], (-6, -6))
                    for k in (-22, -2, 18):
                        g2.line(curve([(-4, k), (-60, k - 6)], False), 22, L["skin"], 5)
            self.who(c, "raj", 400, 860, 1.24, T.top(0x8A3A3A, 0x5A2428), 0xFFF4E4, 0xFFF3B0, 1, 0.35, seed=2, mood="part", gaze=(0.6 * (1 - q), 0.0), worry=lerp(0.4, 1.3, q), open_=lerp(1.0, 1.35, q), hands=clap)
        self.pulse(c, 400, 960, s - 0.02, 0.8)

    # ---- Finn
    def me(self, c, u, t):
        """Every sorry lets another photo out of his head."""
        a = self.since("finn", "used")
        with self.cam(c, 540, 900, lerp(1.0, 1.07, u)):
            place(c, "town_blur", D.town, 7, 0, 150, 1.55)
            self.who(c, "finn", 540, 860, 1.16, jumper, 0xF2D2D0, 0xFFA066, -1, 0.6, wide=11, seed=2, mood="smile" if a < 0.9 else "flat", gaze=(0, 0) if a < 0.3 else (0.6 * math.sin(a * 4), -0.8), worry=0.4, tilt=0.04)
            for k, n in enumerate(("nan", "friends", "mum", "dog", "beach")):
                q = a + 0.15 - 0.27 * k
                if q > 0:
                    z = ease(q, 0, 0.7)
                    ex, ey = ((190, 420), (880, 380), (170, 860), (900, 830), (540, 270))[k]
                    polaroid(c, n, lerp(540, ex, z), lerp(700, ey, z), lerp(60, 250, z), (-14, 12, -8, 10, 3)[k], ease(q, 0.45, 0.9), self.now, 0.3)
        for k in range(3):
            self.pulse(c, 540, 900, a - 0.45 * k, 0.5)

    def crash(self, c, u, t):
        s = self.since("car", "sorry")
        hit = 0.32
        back = ease(s, 0.05, 0.6)
        k = ease(t, hit, 0.07) * (1 - back)
        x = lerp(1250, 700, min(1, t / hit) ** 1.3) if t < hit else 700 + 16 * math.exp(-6 * (t - hit)) + 300 * ease(s, 0.25, 0.55)
        with self.cam(c, 540, 960, lerp(1.0, 1.06, u), 2 + 16 * max(0, 1 - abs(t - hit - 0.12) / 0.25)):
            place(c, "road_day", road_day, 2)
            g = G(c, self.now, 1)
            lean = -0.22 * k
            c.drawOval(skia.Rect.MakeXYWH(x - 440, 1230, 900, 60), paint(0x1A1830, 0, 0.35))
            with g.at(330, 1230, rot=lean):                       # the lamp post
                g.line([(0, 0), (0, -760)], 24, 0x4A4D62, 5)
                g.line(curve([(0, -750), (10, -810), (90, -816)], False), 20, 0x4A4D62, 5)
                g.shape(lines([(60, -830), (150, -830), (140, -790), (70, -790)]), 0xFFE8B8, 5)
            car(g, x, 1270, 0.86, k, 0xC8443A, 0x8A2A2C, spin=-x / 60)
            for q in range(9):                                    # smoke
                f = (self.now * 0.7 + q / 9) % 1
                if k > 0.3:
                    c.drawCircle(400 + 60 * math.sin(q * 2 + 3 * f), 1000 - 380 * f, 40 + 90 * f, skia.Paint(Color=V.rgb(0xE8E6EE, 0.42 * (1 - f) * k), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))

            def hands(g2, L):                                     # both on his head
                if k > 0.3:
                    for sx in (-1, 1):
                        g2.line(curve([(sx * 168, 330), (sx * 290, 200), (sx * 220, 20), (sx * 130, -70)], False), 78, JUMP, E)
                        g2.shape(oval(sx * 118, -86, 48, 42), L["skin"], E, L["skin2"], (-6, -6))
            if t > hit:
                y = lerp(1700, 1500, ease(t, hit + 0.15, 0.3))
                self.who(c, "finn", 800, y - 720, 0.78, jumper, 0xFFF4E4, 0xFFF3B0, 1, 0.2, seed=2, hands=hands, mood="part" if 0 < s < 0.4 else "wince" if k > 0.3 else "smile", worry=1.1 if k > 0.3 else 0.2, gaze=(-0.8, 0.5))
        self.pulse(c, 800, 850, s)

    def burning(self, c, name, u, t, a, rot):
        with self.cam(c, 540, 860, lerp(1.0, 1.1, u)):
            place(c, "dim_warm", dim_warm)
            polaroid(c, name, 540, 850, lerp(840, 800, V.pop(t, 0, 0.2)), rot + 1.5 * math.sin(self.now * 1.4), ease(t, a, 1.25) * 0.97, self.now)

    def tenth(self, c, u, t):
        self.burning(c, "birthday", u, t, 0.55, -4)

    def beach(self, c, u, t):
        self.burning(c, "beach", u, t, 0.8, 4)

    def phone(self, c, u, t):
        s = self.since("phone", "sorry")
        sm = self.since("phone", "smashed")
        k = ease(sm, 0.0, 0.08) * (1 - ease(s, 0.08, 0.6))
        with self.cam(c, 540, 860, lerp(1.0, 1.1, u), 2 + 14 * (0 < sm < 0.2)):
            place(c, "hallway", hallway, 9, 0, 0, 1.2)
            g = G(c, self.now, 1)
            L = T.LOOKS["finn"]
            g.line(curve([(1150, 1950), (900, 1600), (720, 1330)], False), 210, JUMP, 7)
            g.line(curve([(800, 1450), (700, 1300), (600, 1160)], False), 170, L["skin"], 7)
            g.line(curve([(690, 1330), (440, 1400), (270, 1370)], False), 120, L["skin"], 7)
            with g.at(540, 800, rot=-0.07 + 0.02 * math.sin(self.now * 2)):
                g.shape(curve([(-262, -440), (0, -470), (262, -440), (276, 0), (262, 440), (0, 470), (-262, 440), (-276, 0)]), 0xF08AB0, 8, 0xC05A84, (-14, -10))
                scr = lines([(-222, -400), (222, -400), (222, 400), (-222, 400)])
                g.shape(scr, 0x2A2450, 6)
                c.save()
                c.clipPath(g.path(scr), True)
                c.save()
                c.concat(skia.Matrix().setAll(math.cos(-0.07), -math.sin(-0.07), 540, math.sin(-0.07), math.cos(-0.07), 800, 0, 0, 1))
                a = photo("beach")[26:454, 26:454]
                c.drawImageRect(skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType), skia.Rect.MakeXYWH(-400, -400, 800, 800), skia.SamplingOptions(skia.FilterMode.kLinear))
                words(c, "MAYA'S PHONE", 0, -330, 50, 0xFFFFFF)
                c.restore()
                r = np.random.default_rng(9)
                if k > 0.01:
                    c.drawPath(g.path(scr), paint(0x0A0818, 0, 0.45 * k))
                    for q in range(13):                           # cracks
                        an = q * PI * 2 / 13 + r.uniform(-0.15, 0.15)
                        pts, rr = [(60, -60)], 0
                        for _ in range(5):
                            rr += r.uniform(70, 150)
                            pts.append((60 + rr * k * math.cos(an + r.uniform(-0.12, 0.12)), -60 + rr * k * math.sin(an + r.uniform(-0.12, 0.12))))
                        g.line(pts, 6, 0xFFFFFF)
                    for rr in (90, 190, 310):
                        g.line([(60 + rr * k * math.cos(q * PI * 2 / 13) * (0.9 + 0.2 * (q % 2)), -60 + rr * k * math.sin(q * PI * 2 / 13) * (0.9 + 0.2 * (q % 2))) for q in range(14)], 4, 0xE8F4FF)
                c.restore()
                for y in (210, 300, 385):                         # fingers round the edge
                    g.line(curve([(330, y + 30), (282, y), (236, y + 4)], False), 58, L["skin"], 6)
            g.line(curve([(250, 1420), (236, 1280), (296, 1150)], False), 78, L["skin"], 7)
        self.pulse(c, 540, 800, s)

    # ---- last night
    def shout_mouth(self, k, turn=0.0):
        def draw(g):
            if k > 0.05:
                m = turn * 22 * 1.15
                g.shape(curve([(m - 34, 82), (m, 72), (m + 34, 82), (m + 28, 88 + 40 * k), (m, 94 + 48 * k), (m - 28, 88 + 40 * k)]), 0x5A2030, 5.5, inside=lambda: g.shape(lines([(m - 40, 66), (m + 40, 66), (m + 34, 91), (m - 34, 91)]), 0xF1F1F6, 0))
        return draw

    def shouting(self, c, u, t):
        q = self.since("shout", "shouted")
        k = ease(q, -0.1, 0.12) * (0.65 + 0.35 * math.sin(self.now * 17))
        with self.cam(c, lerp(540, 560, u), lerp(900, 930, u), lerp(1.0, 1.1, u), 2 + 5 * (q > 0) * (k > 0.4)):
            place(c, "hallway", hallway, 2)
            self.door_rain(c)

            def point(g, L):
                a = ease(q, -0.05, 0.15)
                if a > 0:
                    x, y = lerp(230, 262, a), lerp(520, 40, a)            # out of the door
                    g.line(curve([(158, 340), (lerp(250, 262, a), lerp(430, 250, a)), (x, y + 40)], False), 80, JUMP, E)
                    g.line([(x + 20, y - 24), (x + 112, y - 40)], 26, L["skin"], E)
                    T.fist(g, x, y, L, -0.15, 0.82)
            m = ease(self.since("shout", "little"), -0.2, 0.3)
            self.who(c, "maya", 800, lerp(1130, 1010, 1), 0.86, raincoat(), 0xFFE4C8, 0xFFC27A, -1, 0.4, seed=3, mood="sad", gaze=(-0.8, -0.6), turn=-0.6, worry=lerp(0.8, 1.2, m), tilt=0.05 + 0.03 * m)
            self.who(c, "finn", 310, 740, 1.08, jumper, 0xFFE4C8, 0xFFC27A, -1, 0.35, seed=2, hands=point, hat=self.shout_mouth(k, 0.6), mood="flat", low=1.0, worry=-0.7, gaze=(0.9, 0.5), turn=0.6, tilt=0.06 * k)

    def door_rain(self, c):
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(343, 293, 757, 1247))
        self.rain(c, 110, 5)
        c.restore()

    def go_away(self, c, u, t):
        with self.cam(c, 540, 880, lerp(1.0, 1.12, ease(u, 0, 1))):
            place(c, "hallway", hallway, 9, 0, 0, 1.2)
            q = min(1, max(0, t - 0.5) / 1.0)

            def tear(g):
                if q > 0:
                    with g.at(-50, 32 + 76 * q, 1.2):
                        g.shape(curve([(0, -16), (9, 4), (0, 13), (-9, 4)]), 0xCFE8FF, 3)
            self.who(c, "maya", 540, 860, 1.5, raincoat(), 0xFFE4C8, 0xFFC27A, -1, 0.4, wide=11, seed=2.2, hat=tear, mood="sad", gaze=(-0.2, lerp(-0.5, 0.5, ease(t, 1.0, 0.3))), worry=1.3, blush=0.6, tilt=0.04)

    def gone(self, c, u, t):
        """An empty doorway."""
        with self.cam(c, 550, lerp(860, 800, ease(u, 0, 1)), lerp(1.15, 1.45, ease(u, 0, 1))):
            place(c, "hallway", hallway)
            self.door_rain(c)
            g = G(c, self.now, 1)
            for k in range(3):                                    # one of her bobbles, and wet footprints
                g.shape(oval(480 + 40 * k, 1275 + 24 * k, 26, 9), 0x5A3628, 0)
            T.glow(c, 550, 1240, 380, 0x7FA2FF, 0.35, 0.2)

    def maya_full(self, c, x, y, s, wear, brolly=None, **face):
        """x, y is where her feet are."""
        def draw(k):
            g = G(k, self.now, 1)
            hy = y - 905 * s
            if brolly is not None:
                umbrella(g, x + 150 * s * 0.95, hy + 440 * s, s * 1.35, brolly)
            T.person(g, "maya", x, hy, s, wear, open_=max(0.06, face.pop("open_", 1.0) * D.blink(self.now, 2)), **face)
        T.lit(c, draw, face.pop("tint", 0xB4C2F0), face.pop("rim", 0xFFC070), face.pop("side", -1), 6, 0.0)

    def runs(self, c, u, t):
        """She runs off the pavement, and lights come round the corner."""
        q = ease(self.since("road", "straight"), -0.3, 1.2)
        x = lerp(120, 560, min(1, t / 1.6) * 0.55 + 0.45 * q)
        y = lerp(1080, 1300, q)
        s = lerp(0.40, 0.56, q)
        l = ease(self.since("road", "road"), -0.45, 0.6)
        with self.cam(c, lerp(400, 560, u), lerp(860, 960, u), lerp(1.25, 1.12, u), 4):
            place(c, "street_night", street_night)
            c.drawOval(skia.Rect.MakeXYWH(x - 170 * s, y - 16, 340 * s, 34), paint(0x05060F, 0, 0.5))
            self.maya_full(c, x, y - 18 * abs(math.sin(self.now * 9)), s, raincoat(self.now * 9 * 1.0, hold=True), 0.35, tint=mix(0xB4C2F0, 0xFFF6E0, l), rim=mix(0xFFC070, 0xFFFFFF, l), side=1 if l > 0.4 else -1, mood="sad", worry=1.2, gaze=(lerp(0.7, 1.0, l), 0.2), turn=0.7, tilt=0.08)
            if l > 0:
                self.lights(c, 1150, 1180, l)
            self.rain(c)

    def lights(self, c, x, y, a):
        """Headlights shining to the left."""
        T.glow(c, x, y, 700, 0xFFF4D0, 0.9 * a)
        p = skia.Path().addPoly([skia.Point(x, y - 30), skia.Point(x, y + 30), skia.Point(-300, y + 330), skia.Point(-300, y - 420)], True)
        c.drawPath(p, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 40), Shader=skia.GradientShader.MakeLinear([(x, y), (-300, y)], [V.rgb(0xFFF4D0, 0.75 * a), V.rgb(0xFFF4D0, 0.05 * a)])))

    def headlights(self, c, u, t):
        """We only see his face."""
        q = self.since("heard", "heard")
        l = ease(self.since("heard", "car"), -0.2, 1.1) * (1 - ease(q, 0.15, 0.1))
        w = max(0, 1 - abs(q - 0.12) / 0.16)
        with self.cam(c, 540, 880, lerp(1.0, 1.16, ease(u, 0, 1)), 2 + 14 * w):
            place(c, "hallway", hallway, 9, 0, 0, 1.2)
            shade(c, 0x05060F, 0.35)
            T.glow(c, lerp(1300, 700, l), 760, 900, 0xFFF4D0, 0.8 * l)
            self.who(c, "finn", 540, 850, 1.36, jumper, mix(0x9AA0C8, 0xFFFBEA, l), mix(0x7FA2FF, 0xFFFFFF, l), 1, 0.5, wide=lerp(8, 22, l), seed=2.6, hat=self.shout_mouth(ease(self.since("heard", "i", 1), 0, 0.3) * 0.8, 0.3), mood="part", worry=1.3,
                     open_=lerp(1.0, 1.3, l) if q < 0.1 else 0.1, shut=0.1 < q, gaze=(0.8, 0.1), turn=0.3)
            self.rain(c, 60, 9, a=0.3)
        shade(c, 0xFFFFFF, 0.85 * w)

    def umbrella(self, c, u, t):
        """Nothing is shown: just her umbrella, rocking in the headlights."""
        self.brolly(c, 0.0, 0.0, t)

    def brolly(self, c, up, back, t):
        with self.cam(c, 540, 1000, 1.12, 2):
            place(c, "street_night", street_night)
            g = G(c, self.now, 1)
            cx = 1210 + 700 * back
            c.drawOval(skia.Rect.MakeXYWH(cx - 440, 1250, 900, 60), paint(0x05060F, 0, 0.6))
            T.lit(c, lambda k: car(G(k, 0, 1), cx, 1290, 0.95, 0, 0x4A5A8A, 0x2A3660, spin=back * 9), 0xA8B4E0, 0x7FA2FF, -1, 6)
            self.lights(c, cx - 420, 1130, 0.9 * (1 - 0.7 * back))
            rock = 0.10 * math.sin(self.now * 3.2) * (1 - up)
            uy = lerp(1330, 560, up)
            c.drawOval(skia.Rect.MakeXYWH(230, 1290, 440, 60), paint(0x05060F, 0, 0.55 * (1 - up)))
            T.lit(c, lambda k: umbrella(G(k, self.now, 1), lerp(330, 250, up), uy, lerp(0.9, 0.75, up), lerp(2.05, 0.3 - 2 * PI * 0, up) + rock), 0xD8D4F0, 0xFFF4D0, 1, 8)
            self.rain(c)

    def biggest(self, c, u, t):
        """In the road, in the rain."""
        s = self.since("said", "sorry")
        with self.cam(c, 540, 900, lerp(1.0, 1.18, ease(u, 0, 1)), 3):
            place(c, "street_blur", street_night, 9, 0, 0, 1.25)
            shade(c, 0x05060F, 0.3)
            T.glow(c, 1150, 1000, 800, 0xFFF4D0, 0.45)

            def tears(g):
                for k, x in enumerate((-54, 52)):
                    q = (self.now * 0.9 + 0.5 * k) % 1
                    with g.at(x, 26 + 100 * q, 1.2):
                        g.shape(curve([(0, -16), (9, 4), (0, 13), (-9, 4)]), 0xCFE8FF, 3)
                self.shout_mouth(ease(s, -0.05, 0.12) * (1 - ease(s, 0.5, 0.3)) * 0.9)(g)
                for x, y in ((-100, -60), (30, -90), (96, -50)):  # wet hair stuck to his face
                    g.line(curve([(x, y - 40), (x + 6, y), (x - 4, y + 34)], False), 9, RED2)
            self.who(c, "finn", 540, 880, 1.42, jumper, 0xA4B0E4, 0xFFF4D0, 1, 0.55, wide=13, seed=1, hat=tears, mood="sad", worry=1.4, shut=s > -0.25, gaze=(0, 0.4), tilt=0.05 - 0.03 * math.sin(self.now * 9))
            self.rain(c, 170, 3, keep=(540, 900, 170, 200))
        self.pulse(c, 540, 1000, s, 1.3)
        self.pulse(c, 540, 1000, s - 0.18, 1.0)

    def rain_up(self, c, u, t):
        self.brolly(c, ease(self.since("rain", "car"), 0.15, 0.9), ease(self.since("rain", "car"), -0.1, 1.1), t)

    def safe(self, c, u, t):
        with self.cam(c, 420, lerp(860, 880, u), lerp(1.2, 1.4, ease(u, 0, 1))):
            place(c, "street_night", street_night)
            c.drawOval(skia.Rect.MakeXYWH(320, 1064, 220, 30), paint(0x05060F, 0, 0.5))
            T.glow(c, 420, 860, 420, GOLD, 0.45)
            self.maya_full(c, 420, 1085, 0.56, raincoat(hold=True), 0.08 + 0.03 * math.sin(self.now * 2), tint=0xF4E4E0, mood="smile", worry=0.5, gaze=(0, 0), blush=0.6)
            self.rain(c)

    def us(self, c, u, t):
        """The price. We see it, he doesn't."""
        with self.cam(c, 540, 860, lerp(1.0, 1.08, u)):
            place(c, "dim_warm", dim_warm)
            polaroid(c, "us", 540, 850, 820, -3 + 1.5 * math.sin(self.now * 1.4), ease(t, 0.35, 1.25), self.now)

    def maya_close(self, c, z, **face):
        """Under her umbrella."""
        with self.cam(c, 540, 880, z):
            place(c, "street_blur", street_night, 9, 0, 0, 1.25)
            T.glow(c, 200, 500, 620, 0xFFC070, 0.5)
            self.rain(c, 120, 3)
            T.lit(c, lambda k: umbrella(G(k, 0, 1), 850, 1290, 1.75, -0.12), 0xD8C4D8, 0xFFC070, -1, 8)
            self.who(c, "maya", 540, 890, 1.36, raincoat(), 0xE4D4E0, 0xFFC070, -1, 0.45, wide=11, seed=2, **face)

    def ask(self, c, u, t):
        k = self.since("ask", "finn")
        talk = 0 < k and self.now < self.E["ask"]
        self.maya_close(c, lerp(1.0, 1.08, u), mood="part" if talk and math.sin(self.now * 22) > -0.1 else "smile", gaze=(0, 0), worry=lerp(0.2, 0.7, ease(k, 0, 0.3)), blush=0.7, tilt=lerp(0, 0.09, ease(k, 0.1, 0.4)))

    def finn_close(self, c, z, **face):
        with self.cam(c, 540, 880, z):
            place(c, "street_blur", street_night, 9, 60, 0, 1.25)
            T.glow(c, 900, 500, 600, 0xFFC070, 0.4)

            def wet(g):
                for x, y in ((-100, -60), (30, -90), (96, -50)):
                    g.line(curve([(x, y - 40), (x + 6, y), (x - 4, y + 34)], False), 9, RED2)
            self.who(c, "finn", 540, 870, 1.42, jumper, 0xC4C4E8, 0xFFC070, 1, 0.5, wide=12, seed=1, hat=wet, **face)
            self.rain(c, 130, 6, keep=(540, 880, 170, 200))

    def know(self, c, u, t):
        """Polite, and nobody home."""
        s = self.since("know", "sorry")
        talk = self.now < self.E["know"] and (s > 0) and not (0.45 < s < self.at("know", "do") - self.at("know", "sorry"))
        self.finn_close(c, lerp(1.0, 1.10, ease(u, 0, 1)), mood="part" if talk and math.sin(self.now * 22) > -0.2 else "smile", worry=0.55, gaze=(0, 0.1), tilt=-0.08 * ease(s, 0.6, 0.4))
        self.pulse(c, 540, 980, s, 1.0)
        if getattr(self, "poster", False):
            polaroid(c, "us", 815, 1265, 400, 9, 0.34, self.now)

    def smile_goes(self, c, u, t):
        q = ease(t, 0.35, 0.35)
        self.maya_close(c, lerp(1.08, 1.24, ease(u, 0, 1)), mood="smile" if q < 0.5 else "sad", gaze=(0, 0), worry=lerp(0.4, 1.35, q), open_=lerp(1, 1.12, q), blush=0.7 * (1 - q))

    def pulled_back(self, c, u, t):
        """Sorry works on anything. The street takes her back, feet first."""
        q = ease(self.since("undo", "undoes"), 0.0, self.E["undo"] - self.at("undo", "undoes") + 0.5)
        x, y, s = lerp(400, 640, q), lerp(1085, 1300, q), lerp(0.46, 0.60, q)
        with self.cam(c, lerp(480, 580, q), lerp(880, 960, q), lerp(1.2, 1.14, q), 3):
            place(c, "street_night", street_night)
            shade(c, 0x05060F, 0.25 * q)
            c.drawOval(skia.Rect.MakeXYWH(x - 170 * s, y - 16, 340 * s, 34), paint(0x05060F, 0, 0.5))
            for k in range(3, 0, -1):                             # where she was a moment ago
                b = max(0, q - 0.07 * k)
                if q > 0.05:
                    T.glow(c, lerp(400, 640, b), lerp(1085, 1300, b) - 420 * s, 200, GOLD, 0.20)
            self.maya_full(c, x, y, s, raincoat(-self.now * 7 if q > 0.02 else None, reach=ease(q, 0.05, 0.3) * 0.9), None, tint=mix(0xE4D4E0, 0xFFF6E0, q), side=1 if q > 0.6 else -1, mood="sad" if q < 0.3 else "part", worry=1.4, gaze=(-0.8, 0.1), turn=-0.5, tilt=-0.10 * q, open_=1.15)
            T.lit(c, lambda k: umbrella(G(k, self.now, 1), x + 215 * s + 100 * q, y - 470 * s - 60 * q, s * 1.2, 0.42 + 0.9 * q), 0xC8C0E8, 0xFFC070, -1, 6)
            self.lights(c, 1190, 1180, 0.8 * ease(q, 0.6, 0.4))
            self.rain(c)
        shade(c, GOLD, 0.10 * math.sin(PI * min(1, q)))

    def blank(self, c, u, t):
        """He has no idea. The light comes back across his face."""
        l = ease(t, 0.5, 1.2)
        with self.cam(c, 540, 880, 1):
            self.finn_close(c, lerp(1.1, 1.2, u), mood="flat" if l > 0.3 else "smile", worry=lerp(0.5, 1.0, l), gaze=(lerp(0, 0.95, l), 0), turn=0.3 * l, open_=lerp(1, 1.15, l))
        T.glow(c, 1150, 860, 1100, 0xFFF4D0, 0.75 * l)

    def windscreen(self, c, u, t):
        """From inside the car. It stops before anything happens."""
        if self.now >= self.black:
            shade(c, 0x000000, 1.0)
            return
        q = min(1, t / (self.black - self.cut["windscreen"]))
        z = lerp(1.0, 2.1, q ** 2.2)
        with self.cam(c, 540, 1000, z, 3 + 6 * q):
            place(c, "ahead", ahead)
            T.glow(c, 540, 1130, 560, 0xFFF4D0, 0.75, 0.8)
            c.drawOval(skia.Rect.MakeXYWH(450, 1212, 180, 24), paint(0x05060F, 0, 0.5))
            self.maya_full(c, 540, 1225, 0.44, raincoat(reach=0.55), None, tint=0xFFF8E8, rim=0xFFFFFF, mood="part", worry=1.5, gaze=(0, 0), open_=1.3)
        self.rain(c, 120, 8, a=0.5)
        g = G(c, 0, 0)                                            # wipers, mirror and dashboard
        a = 0.55 + 0.55 * math.sin(self.now * 7)
        for x in (180, 640):
            g.line([(x, 1720), (x + 900 * math.sin(a - 0.75), 1720 - 900 * math.cos(a - 0.75))], 15, 0x05060F)
        g.shape(curve([(-200, 1700), (200, 1650), (540, 1636), (880, 1650), (1300, 1700), (1300, 2300), (-200, 2300)]), 0x090B18, 8)
        g.line([(-60, 1700), (90, -100)], 70, 0x090B18)
        g.line([(1140, 1700), (990, -100)], 70, 0x090B18)
        g.shape(curve([(380, 130), (540, 112), (700, 130), (706, 210), (540, 232), (374, 210)]), 0x090B18, 0)
        T.glow(c, 300, 1790, 190, 0x4FD0A0, 0.35, 0.4)
        shade(c, 0xFFFFFF, 0.75 * ease(q, 0.86, 0.14))

    # ------------------------------------------------------------------ sound
    def sounds(self, m):
        SR, S, E_, cut = K.SR, self.S, self.E, self.cut

        def sweep(a, secs, g):                                    # time running backwards: noise and a note that swell and stop
            u = np.linspace(0, 1, int(secs * SR))
            s = m.noise(secs, 500, 4000)
            s = s * u ** 1.5 * 1.6 + 0.35 * np.sin(2 * PI * (260 * u + 330 * u * u) * secs) * u ** 2
            m.add(a, s * np.minimum(1, (1 - u) * 40), g)

        def sorry(t, g=0.13, low=False):                          # a glassy chime
            for k, hz in enumerate((587.3, 880, 1174.7, 1760)):
                m.add(t + 0.035 * k, m.tone(hz * (0.5 if low else 1), 1.8, 2.6, (1, 0.2, 0.3)), g * (0.8 ** k))

        def fire(t, secs, g=0.10):
            n = int(secs * SR)
            r = np.random.default_rng(int(t * 10))
            s = m.noise(secs, 700, 6000) * 0.35
            for i in r.integers(0, max(1, n - 700), int(26 * secs)):
                s[i:i + 600] += r.uniform(0.3, 1) * r.normal(0, 1, 600) * np.exp(-np.arange(600) / 90)
            m.add(t, s, g)
            m.add(t, m.tone(196, 1.6, 2, (1, 0.5), -0.12), g * 0.5)

        def glass(t, g):
            r = np.random.default_rng(2)
            for k in range(26):
                m.add(t + abs(r.normal(0, 0.16)), m.tone(r.uniform(2200, 6500), 0.35, 16, (1, 0.4)), g * r.uniform(0.2, 0.7))
            m.add(t, m.noise(0.3, 2500, 9000), g)

        def engine(a, b, lo, hi, g, fall=0.12):
            u = np.arange(int((b - a) * SR)) / SR
            f = np.linspace(lo, hi, len(u))
            ph = np.cumsum(f) / SR
            s = np.tanh(2.5 * np.sin(2 * PI * ph) + np.sin(4 * PI * ph)) + 0.5 * m.noise(b - a, 150, 1200)[:len(u)]
            m.add(a, s * (u / u[-1]) ** 2 * np.minimum(1, (u[-1] - u) / fall), g)

        def horn(t, secs, g):
            u = np.arange(int(secs * SR)) / SR
            s = sum(np.tanh(2 * np.sin(2 * PI * f * u)) for f in (392, 494))
            m.add(t, s * np.minimum(1, u / 0.02) * np.minimum(1, (secs - u) / 0.02), g)

        def screech(t, secs, g):
            u = np.arange(int(secs * SR)) / SR
            s = np.tanh(2 * np.sin(2 * PI * np.cumsum(1500 + 220 * np.sin(2 * PI * 31 * u) - 300 * u / secs) / SR)) * 0.5 + m.noise(secs, 1200, 4500)[:len(u)]
            m.add(t, s * np.minimum(1, u / 0.03) * np.minimum(1, (secs - u) / 0.02), g)

        # the rule
        glass(0.0, 0.20)
        m.thud(0.0, 0.4, 90)
        un = self.at("hook", "undoes")
        sorry(un - 0.05)
        sweep(un - 0.05, 1.0, 0.13)
        m.sfx(un + 0.93, "ui_drop_1", 0.12)
        fire(self.at("cost", "memory") - 0.2, 1.1)
        m.sfx(S["cake"] + 0.27, "hit_soft_2", 0.32)
        m.sfx(S["cake"] + 0.3, "plate_1", 0.2)
        sorry(self.at("cake", "sorry"))
        sweep(self.at("cake", "back") - 0.55, 0.6, 0.12)
        m.sfx(self.at("cake", "back") + 0.03, "plate_2", 0.18)
        m.sfx(S["dog"] - 0.2, "bird_1", 0.08)
        m.add(self.at("dog", "forgotten"), m.tone(330, 0.7, 5, (1, 0.3), -0.25), 0.09)
        fire(self.at("bigger", "mistake") - 0.25, 0.8, 0.07)
        fire(self.at("bigger", "memory") - 0.3, 1.2, 0.14)
        m.thud(self.at("bigger", "bigger", 1) - 0.1, 0.35, 55)
        sorry(self.at("accident", "accident"), 0.11)
        m.sfx(self.at("accident", "accident") + 0.1, "hit_soft_light_1", 0.28)
        for k in range(3):
            sorry(self.at("finn", "used") + 0.45 * k, 0.06)
        fire(self.at("finn", "used") + 0.5, 1.4, 0.07)
        # the car, the phone
        a = cut["crash"]
        engine(a - 0.1, a + 0.34, 90, 130, 0.10, 0.02)
        for f, g in (("metal_heavy_1", 0.4), ("metal_2", 0.25)):
            m.sfx(a + 0.32, f, g)
        glass(a + 0.34, 0.09)
        m.thud(a + 0.32, 0.5, 60)
        sorry(self.at("car", "sorry"))
        sweep(self.at("car", "sorry") + 0.05, 0.6, 0.13)
        fire(cut["tenth"] + 0.5, 1.2)
        glass(self.at("phone", "smashed"), 0.10)
        m.sfx(self.at("phone", "smashed"), "hit_soft_light_3", 0.3)
        sorry(self.at("phone", "sorry"))
        sweep(self.at("phone", "sorry") + 0.05, 0.6, 0.13)
        fire(cut["beach"] + 0.75, 1.2)
        # rain, which stops and goes backwards when it does in the picture
        a, b = cut["shouting"], self.black
        n = int((b - a) * SR)
        rain = m.rng.normal(0, 1, n)
        sp, fr = np.fft.rfft(rain), np.fft.rfftfreq(n, 1 / SR)
        rain = np.fft.irfft(sp * np.exp(-((np.log2(np.maximum(fr, 1)) - 11.3) / 1.6) ** 2), n)
        rain /= np.abs(rain).max()
        x = a + np.arange(n) / SR
        inside = (x < cut["runs"]) | ((x > cut["headlights"]) & (x < cut["umbrella"]))
        speed = np.abs(np.gradient(self._rain, 0.01))
        vol = np.where(inside, 0.45, 1.0) * np.clip(np.interp(x, np.arange(len(speed)) * 0.01, speed), 0.08, 1.2) * np.minimum(1, (x - a) / 0.3)
        vol[(x > cut["us"]) & (x < cut["ask"])] *= 0.2
        m.add(a, rain * np.convolve(vol, np.ones(2400) / 2400, "same"), 0.20)
        m.thud(self.at("shout", "shouted"), 0.4, 60)
        m.sfx(self.at("away", "so") - 0.1, "door_close_1", 0.3)
        for k in range(9):
            m.sfx(cut["runs"] + 0.05 + 0.34 * k, "step_concrete_%d" % (k % 5), 0.17)
        engine(self.at("road", "road") - 0.6, self.at("heard", "heard") + 0.12, 60, 150, 0.13, 0.02)
        h = self.at("heard", "heard")
        horn(h - 0.62, 0.30, 0.05)
        screech(h - 0.30, 0.42, 0.11)
        m.thud(h + 0.12, 0.75, 45)
        m.heart(cut["umbrella"] + 0.25, 0.3)
        m.heart(cut["umbrella"] + 0.95, 0.3)
        s = self.at("said", "sorry")
        sorry(s, 0.2)
        sorry(s + 0.15, 0.16, True)
        m.thud(s, 0.55, 42)
        sweep(self.at("rain", "rain") - 0.05, E_["rain"] - self.at("rain", "rain") + 0.2, 0.17)
        sorry(self.at("safe", "safe") - 0.05, 0.08)
        fire(cut["us"] + 0.3, 1.3, 0.13)
        # the mistake
        sorry(self.at("know", "sorry"), 0.17)
        m.thud(self.at("know", "sorry") + 0.05, 0.4, 42)
        m.heart(cut["smile_goes"] + 0.3, 0.35)
        m.heart(cut["smile_goes"] + 1.0, 0.4)
        sweep(self.at("undo", "undoes"), E_["undo"] - self.at("undo", "undoes") + 0.45, 0.17)
        engine(S["last"] - 0.1, self.black, 60, 170, 0.20, 0.01)
        horn(self.black - 0.95, 0.30, 0.07)
        horn(self.black - 0.55, 0.55, 0.10)
        screech(self.black - 0.42, 0.42, 0.13)

        # slow piano in D minor. It stops with the car, comes back major for "safe", and drops out when he says it
        def pno(t, semi, g, secs=2.6):
            m.add(t, m.tone(220 * 2 ** (semi / 12), secs, 2.0, (1, 0.45, 0.2, 0.1, 0.05)), g, m.music)

        def play(t, stop, chords, bar, step, g=1.0):
            k = 0
            while t < stop - 0.2:
                ch, n = chords[k % len(chords)], min(bar + 0.9, stop + 0.4 - t)
                u = np.arange(int(n * SR)) / SR
                pad = sum(np.sin(2 * PI * 110 * 2 ** (q / 12) * e * u + i) + 0.35 * np.sin(4 * PI * 110 * 2 ** (q / 12) * e * u) for i, q in enumerate(ch) for e in (0.997, 1.003))
                m.add(t, pad * np.minimum(1, u / 0.6) * np.minimum(1, (n - u) / 0.4), 0.017 * g, m.music)
                pno(t, ch[0], 0.10 * g)
                for q in range(1, step):
                    if t + q * bar / step < stop:
                        pno(t + q * bar / step, (ch[1], ch[3], ch[2] + 12, ch[3], ch[1] + 12, ch[3], ch[2], ch[3])[(q - 1) % 8], 0.05 * g, 1.8)
                t, k = t + bar, k + 1
        sad = ((-7, 0, 5, 8), (-11, -4, 1, 5), (-4, 0, 3, 8), (-9, -2, 3, 7))
        play(0.4, cut["shouting"], sad, 2.4, 6)
        play(cut["shouting"], h, ((-7, 0, 5, 8), (-7, 1, 5, 8)), 2.0, 8, 1.0)
        play(cut["biggest"], self.at("rain", "rain"), ((-7, 0, 5, 8),), 3.0, 4, 0.8)
        play(self.at("rain", "rain"), self.at("know", "sorry"), ((-4, 0, 3, 8), (-11, -4, 1, 5), (-9, -2, 3, 7), (-7, 0, 5, 8)), 2.4, 8, 1.0)
        u = np.arange(int((self.black - cut["smile_goes"]) * SR)) / SR     # under the end, two low notes that rub
        m.add(cut["smile_goes"], sum(np.sin(2 * PI * f * u) for f in (55, 58.3, 82.4)) * (u / u[-1]) ** 1.2 * np.minimum(1, (u[-1] - u) / 0.01), 0.10, m.music)


def ahead(c):
    """The road from the driver's seat."""
    down(c, 0x080D24, 0x26305A, -100, 1000)
    g = G(c, 0, 1)
    for x, w, h, k in ((-20, 300, 420, 0), (230, 190, 260, 1), (860, 190, 270, 2), (1110, 300, 430, 0)):
        D.house(g, x, 1020, w, h, (0x2C3560, 0x353262, 0x2A3A60)[k], 0x1A2046, 0x6F86C0)
        g.shape(lines([(x - 26, 1020 - h * 0.7), (x + 26, 1020 - h * 0.7), (x + 26, 1020 - h * 0.45), (x - 26, 1020 - h * 0.45)]), 0xFFD27A, 5)
        T.glow(c, x, 1020 - h * 0.6, 120, 0xFFB75A, 0.5)
    g.shape(lines([(-300, 1010), (1400, 1010), (1400, 2300), (-300, 2300)]), 0x36406A, 5)
    g.shape(np.array([(440, 1010), (640, 1010), (1700, 2300), (-620, 2300)], float), 0x1B2244, 6)
    for y in (1040, 1090, 1170, 1300, 1500):
        z = (y - 1000) / 100
        g.shape(np.array([(540 - 4 * z, y), (540 + 4 * z, y), (540 + 7 * z, y + 26 * z), (540 - 7 * z, y + 26 * z)], float), 0x8F9AC4, 0)
    p = skia.Path().addPoly([skia.Point(300, 2000), skia.Point(780, 2000), skia.Point(760, 1040), skia.Point(320, 1040)], True)
    c.drawPath(p, skia.Paint(BlendMode=skia.BlendMode.kScreen, Color=V.rgb(0xFFF4D0, 0.35), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 60)))


if __name__ == "__main__":
    Film.main()
