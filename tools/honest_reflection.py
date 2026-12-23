"""HONEST REFLECTION: "In this town, your reflection does what you really want to do", in the same look as Dylan's story.

    .venv/bin/python tools/honest_reflection.py --sheet sheet.jpg       every option is in the note at the top of tools/short_kit.py

Maya's reflection keeps smiling at her best friend Zoe. The clue is in plain sight: Zoe's reflection is hidden every time (a sign,
a phone, the edge of the mirror) until the end. Everything seen in a mirror is colder, with streaks of light and a frame round it.
Can be used again: glass (a mirror), back (somebody from behind), scissors, suitcase, dog, and the places.
"""
import math
import os
import sys
from contextlib import contextmanager

import numpy as np
import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import short_kit as K
import teen_look as T
import pendulum_video as V
import dylan_lies as D
from cartoon_look import G, curve, lines, oval, paint
from dylan_lies import cached, down, mix, place, shade, words
from pendulum_video import ease, lerp

W, H, PI, INK, E = V.W, V.H, math.pi, T.INK, T.E

T.LOOKS.update({
    "maya": dict(skin=0xB97E5A, skin2=0x875240, hair=0x2A2030, hair2=0x18121E, shine=0x5C4A6C, iris=0x6A4326, brow=0x1C1420, wide=0.93),
    "zoe": dict(skin=0xF7D8C6, skin2=0xD2A594, hair=0xEAD9A6, hair2=0xB69C66, shine=0xFFF6D6, iris=0x6FA6C4, brow=0xA58A58, wide=0.93),
    "boy": dict(skin=0xE9B990, skin2=0xB98262, hair=0x6B3F26, hair2=0x442616, shine=0xA0683E, iris=0x4F7A5A, brow=0x442616, wide=0.98),
    "reed": dict(skin=0xEFC4A6, skin2=0xC2917A, hair=0x7E7468, hair2=0x565048, shine=0xAAA092, iris=0x5F7890, brow=0x565048, wide=1.03),
    "wife": dict(skin=0xF3C8AC, skin2=0xCB9680, hair=0xA8402E, hair2=0x702619, shine=0xDC7A5A, iris=0x4F8A6A, brow=0x702619, wide=0.94),
    "man": dict(skin=0x9A6848, skin2=0x6C4434, hair=0x201A20, hair2=0x120E14, shine=0x443C4C, iris=0x3A241A, brow=0x161016, wide=1.03),
})
T.STYLE.update(maya="waves", zoe="bob", boy="mess", reed="short", wife="tied", man="short")
T.GIRLS += ("maya", "zoe", "wife")

COLD, COLD_RIM = 0xB4D2DC, 0xA8E4F0                               # the light inside a mirror


# ------------------------------------------------------------------ clothes and things
def jumper(col, col2, collar=None, tie=None, long=True):
    """A plain long-sleeved top; with a white collar and a tie it is a school uniform."""
    def wear(g, L):
        w = 160 if L["wide"] < 0.97 else 186
        T.arms(g, w, 286, col, col2, low=2300 if long else 900, out=24)
        body = [(56, 206), (110, 236), (w - 10, 274), (w - 4, 440), (w - 26, 640), (w - 10, 2300)]
        g.shape(np.array(T.mirror(body) + body, float), col, E, col2, (-24, 0))
        if collar:
            g.shape(np.array([(-62, 196), (62, 196), (0, 380)], float), collar, 5)
            if tie:
                g.shape(np.array([(-15, 250), (15, 250), (20, 330), (0, 372), (-20, 330)], float), tie, 5)
            for sx in (-1, 1):
                g.shape(np.array([(sx * 50, 184), (sx * 76, 214), (sx * 44, 282), (0, 246)], float), collar, 5)
        else:
            g.shape(curve([(-60, 198), (60, 198), (66, 232), (0, 272), (-66, 232)]), col2, 5)
            g.shape(curve([(-46, 196), (46, 196), (30, 236), (0, 246), (-30, 236)]), L["skin2"], 0)
    return wear


def cape(g, L):
    """The sheet round your shoulders when somebody cuts your hair."""
    a, b = 0xD9D2E6, 0x9C93B8
    body = [(58, 200), (130, 236), (206, 300), (262, 520), (300, 900), (320, 2300)]
    g.shape(np.array(T.mirror(body) + body, float), a, E, b, (-30, 0),
            inside=lambda: [g.line(curve([(k * 40, 250), (k * 78, 560), (k * 96, 1300)], False), 5, b) for k in (-2, -1, 1, 2)])
    g.shape(curve([(-70, 196), (0, 250), (70, 196), (76, 226), (0, 288), (-76, 226)]), 0xF0ECF6, E, b, (-6, -6))


MAYA, ZOE = jumper(0xD49A2E, 0x96641C), jumper(0xA83248, 0x6C1C30)
GREY = jumper(0x4A5268, 0x30364A, 0xE8EAF2, 0x8E2438)


def back(g, who, x, y, s, col, col2):
    """Somebody from behind, for the edge of the picture."""
    L = T.LOOKS[who]
    with g.at(x, y, s * L["wide"]):
        T.neck(g, L)
        body = [(56, 196), (120, 236), (188, 286), (214, 500), (220, 2300)]
        g.shape(np.array(T.mirror(body) + body, float), col, E, col2, (-24, 0))
        if T.STYLE[who] == "waves":
            q = [(0, -206), (100, -186), (152, -90), (160, 40), (190, 170), (172, 300), (190, 400), (110, 430), (0, 390)]
        else:
            q = [(0, -204), (110, -178), (156, -80), (160, 40), (150, 150), (70, 172), (0, 166)]
        g.shape(curve(q + T.mirror(q[1:-1])), L["hair"], E, L["hair2"], (-18, -10))
        for k in (-2, -1, 1, 2):
            g.line(curve([(k * 14, -170), (k * 46, -40), (k * 50, 130)], False), 4, L["hair2"])
        g.shape(curve([(-98, -120), (-50, -160), (30, -164), (20, -140), (-44, -136), (-92, -94)]), L["shine"], 0)


def scissors(g, x, y, s=1.0, rot=0.0, gap=0.2):
    """Held at x, y; the points are upwards."""
    with g.at(x, y, s, rot=rot):
        for sx in (1, -1):
            with g.at(0, -40, rot=sx * gap):
                g.shape(np.array([(-13, 20), (13, 20), (11, -120), (sx * -9, -226), (-11, -120)], float), 0xD6DEEA, 5, 0x8E9AB2, (-7, 0))
                g.line([(sx * 5, 20), (sx * 14, 60)], 13, 0x8E2438, 4)
                q = np.vstack([oval(sx * 26, 92, 25, 34)] * 2)[:52]
                g.line(q, 13, 0x8E2438, 4)
        g.shape(oval(0, -40, 9, 9), 0x5A6478, 4)


def limb(g, pts, w, col):
    g.line(curve(pts, False), w, col, E)


def suitcase(g, x, y, s, lid=0.0):
    with g.at(x, y, s):
        for k, (dx, col) in enumerate(((-110, 0x4F8F86), (-40, 0xE0B050), (40, 0xC0506A), (112, 0x5A7AB8))):   # clothes poking out
            g.shape(curve([(dx - 50, 10), (dx - 34, -56 - 12 * (k % 2)), (dx + 20, -66), (dx + 50, 10)]), col, 5)
        g.shape(lines([(-200, 0), (200, 0), (200, 230), (-200, 230)]), 0x8A5532, E, 0x5E3620, (-14, -12))
        for dx in (-120, 120):
            g.shape(lines([(dx - 16, 0), (dx + 16, 0), (dx + 16, 230), (dx - 16, 230)]), 0x5E3620, 4)
        g.line(curve([(-50, 6), (-40, -34), (40, -34), (50, 6)], False), 16, 0x3A2216, 4)


def dog(g, x, y, s, t):
    """All teeth, seen from the front."""
    snarl = 0.5 + 0.5 * math.sin(t * 23)
    fur, fur2 = 0x3E3440, 0x221C28
    with g.at(x, y, s):
        g.shape(curve([(-420, 900), (-380, 330), (-290, -10), (-150, -120), (150, -120), (290, -10), (380, 330), (420, 900)]), 0x1C121C, 0)
        for sx in (-1, 1):                                        # ears laid back
            g.shape(np.array([(sx * 90, -190), (sx * 176, -330), (sx * 206, -90)], float), fur, 7, fur2, (-14, -4))
        zig = [(-214, 40), (-250, 90), (-200, 110), (-222, 170), (-164, 180), (-150, 236), (-90, 220)]
        g.shape(np.array([(0, -230), (-110, -210), (-190, -110)] + zig + [(0, 260)] + T.mirror(zig) + [(190, -110), (110, -210)], float), fur, 7, fur2, (-16, -12))
        for sx in (-1, 1):
            g.shape(np.array([(sx * 48, -64), (sx * 142, -112), (sx * 128, -48), (sx * 72, -32)], float), 0xF6C84A, 6)
            T.dot(g, sx * 98, -68, 11, INK)
            g.line([(sx * 34, -72), (sx * 156, -140)], 20, fur2)
        g.shape(curve([(-126, 66), (-60, 20 - 8 * snarl), (0, 30), (60, 20 - 8 * snarl), (126, 66), (112, 178), (0, 214 + 8 * snarl), (-112, 178)]), 0x5A1020, 7)
        for k in range(-3, 4):                                    # teeth
            big = 1.7 if abs(k) == 2 else 1.0
            y0 = 42 + 3 * abs(k)
            g.shape(np.array([(k * 32 - 15, y0), (k * 32 + 15, y0), (k * 32, y0 + 38 * big)], float), 0xF4F0E4, 4)
            if abs(k) < 3:
                g.shape(np.array([(k * 34 - 14, 200 - 6 * abs(k)), (k * 34 + 14, 200 - 6 * abs(k)), (k * 34, 166 - 8 * (abs(k) == 2))], float), 0xF4F0E4, 4)
        g.shape(curve([(-104, 34), (-90, -10), (0, -44), (90, -10), (104, 34), (60, 20 - 8 * snarl), (0, 34), (-60, 20 - 8 * snarl)]), fur, 6, fur2, (-8, -8))
        for q in (0, 1):
            g.line(curve([(-60 - 20 * q, 0 - 16 * q), (0, -26 - 16 * q), (60 + 20 * q, 0 - 16 * q)], False), 4, fur2)
        g.shape(curve([(-42, -44), (0, -58), (42, -44), (20, -8), (0, 0), (-20, -8)]), 0x120E16, 6)


def crack(c, x, y, r, seed, a):
    """Broken glass spreading out from one spot; a is 0 to 1."""
    if a <= 0:
        return
    q = np.random.default_rng(seed)
    p = skia.Path()
    n = 11
    ends = []
    for k in range(n):
        ang, ln = 2 * PI * (k + q.uniform(-0.3, 0.3)) / n, r * a * q.uniform(0.6, 1.1)
        p.moveTo(x, y)
        for f in (0.35, 0.7, 1.0):
            an = ang + q.uniform(-0.16, 0.16)
            p.lineTo(x + math.cos(an) * ln * f, y + math.sin(an) * ln * f)
        ends.append((ang, ln))
    for f in (0.3, 0.55):
        for k in range(n):
            (a0, l0), (a1, l1) = ends[k], ends[(k + 1) % n]
            p.moveTo(x + math.cos(a0) * l0 * f, y + math.sin(a0) * l0 * f)
            p.lineTo(x + math.cos(a1) * l1 * f, y + math.sin(a1) * l1 * f)
    c.drawPath(p, paint(0x0A1420, 7, 0.55))
    c.drawPath(p, paint(0xF2FBFF, 3, 0.95))


def glass(c, x0, y0, x1, y1, draw, frame=0x7A5238, frame2=0x4E3220, r=24, w=30, cold=1.0):
    """A mirror. draw() is what is in it."""
    box = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r)
    c.save()
    c.clipRRect(box, True)
    draw()
    c.drawPaint(skia.Paint(Color=V.rgb(COLD), BlendMode=skia.BlendMode.kMultiply, Alphaf=0.75 * cold))
    wd = x1 - x0
    for f, k, a in ((0.10, 0.14, 0.13), (0.30, 0.05, 0.10), (0.78, 0.10, 0.09)):   # streaks of light
        p = skia.Path()
        X = x0 + f * wd
        p.addPoly([skia.Point(X + 0.3 * wd, y0), skia.Point(X + (0.3 + k) * wd, y0), skia.Point(X + (k - 0.25) * wd, y1), skia.Point(X - 0.25 * wd, y1)], True)
        c.drawPath(p, skia.Paint(AntiAlias=True, Color=V.rgb(0xDFF6FF, a), BlendMode=skia.BlendMode.kScreen))
    c.restore()
    for ww, col in ((w + 12, INK), (w, frame), (w * 0.3, frame2)):
        c.drawRRect(box, paint(col, ww))


# ------------------------------------------------------------------ places
def hallway(c):
    down(c, 0x6A4A58, 0x3A2838)
    g = G(c, 0, 1)
    for x in range(-180, 1300, 120):                              # striped wallpaper
        c.drawRect(skia.Rect.MakeXYWH(x, -200, 56, 1500), paint(0x7C5868, 0, 0.5))
    g.shape(lines([(-200, 1280), (1400, 1280), (1400, 1316), (-200, 1316)]), 0xE2D2C2, 5)
    g.shape(lines([(-200, 1316), (1400, 1316), (1400, 2300), (-200, 2300)]), 0x5A3A38, 0)
    for x in (40, 150, 260):                                      # coats on hooks
        g.line([(x, 470), (x, 510)], 12, 0xD8A850, 3)
        g.shape(curve([(x - 20, 510), (x + 20, 510), (x + 56, 640), (x + 50, 900), (x - 50, 900), (x - 56, 640)]), {40: 0x3E6A78, 150: 0x9A5A3A, 260: 0x5A4A7A}[x], E, 0x2A2438, (-14, -6))
    g.line([(-200, 470), (330, 470)], 16, 0xE2D2C2, 4)
    T.glow(c, 300, 120, 900, 0xFFD09A, 0.5)


def classroom(c):
    down(c, 0xB9C6B0, 0x8E9A8A)
    g = G(c, 0, 1)
    g.shape(lines([(-160, 260), (480, 260), (480, 780), (-160, 780)]), 0x2F5A4A, 14, 0x24463A, (-10, -10), 0x9A6A42)
    for k, txt in enumerate(("MONDAY", "3x + 7 = 22", "x = ?")):
        words(c, txt, 200, 360 + 120 * k, 62, 0xE8F2EA, -2, "txt", 0.8)
    g.shape(lines([(-200, 1240), (1400, 1240), (1400, 2300), (-200, 2300)]), 0x9A7048, 6, 0x74502F, (0, -900))
    T.glow(c, 760, 0, 900, 0xFFF3D0, 0.5)


def desks(c):
    """The other end of the classroom, as the mirror sees it."""
    down(c, 0xA6B8B0, 0x74867E)
    g = G(c, 0, 1)
    for x, col in ((-100, 0xD8A850), (190, 0xC0506A), (480, 0x5A7AB8), (770, 0x6A9A5A), (1060, 0xD8A850)):
        g.shape(lines([(x, 300), (x + 220, 300), (x + 220, 580), (x, 580)]), 0xF0EAD8, 5)
        g.shape(oval(x + 110, 430, 66, 66), col, 5)


def corridor(c):
    down(c, 0x9A8FB0, 0x5E5478)
    g = G(c, 0, 1)
    for k in range(-1, 8):                                        # lockers
        x = k * 180 - 30
        g.shape(lines([(x, 330), (x + 172, 330), (x + 172, 1560), (x, 1560)]), 0x4F7E8E, 6, 0x36596A, (-14, -8))
        for y in (410, 440, 470):
            g.line([(x + 40, y), (x + 132, y)], 7, 0x2A4654)
        g.shape(oval(x + 140, 900, 12, 20), 0xD6DEEA, 4)
    for x in (120, 540, 960):
        T.glow(c, x, 90, 420, 0xFFF0D0, 0.6)


def tiles(c, col=0x7FB0AC, grout=0x5E8C8A):
    down(c, col, mix(col, 0x203040, 0.45))
    for x in range(-200, 1400, 120):
        c.drawRect(skia.Rect.MakeXYWH(x, -200, 6, 2500), paint(grout, 0, 0.7))
    for y in range(-200, 2300, 120):
        c.drawRect(skia.Rect.MakeXYWH(-200, y, 1700, 6), paint(grout, 0, 0.7))


def stalls(c):
    tiles(c, 0x8FBAB2)
    g = G(c, 0, 1)
    for x in (-60, 330, 720):
        g.shape(lines([(x, 420), (x + 340, 420), (x + 340, 1700), (x, 1700)]), 0xC0785A, 7, 0x8E5240, (-14, 0))
        g.shape(oval(x + 296, 980, 15, 15), 0xE8DCC8, 5)
    T.glow(c, 540, 60, 760, 0xF0FFF6, 0.55)


def curtain(c):
    down(c, 0x6A2E52, 0x34162E)
    for x in range(-200, 1400, 92):
        c.drawRect(skia.Rect.MakeXYWH(x, -200, 40, 2500), paint(0x8E4470, 0, 0.5))
        c.drawRect(skia.Rect.MakeXYWH(x + 50, -200, 16, 2500), paint(0x210C1E, 0, 0.4))
    T.glow(c, 760, 120, 760, 0xFFD9B0, 0.5)


def den(c):
    """Maya's bedroom at night, with little lights over the bed."""
    down(c, 0x3E2C5A, 0x20183A)
    g = G(c, 0, 1)
    g.shape(lines([(690, 250), (1040, 250), (1040, 760), (690, 760)]), 0x8A7AA8, 7)
    g.shape(lines([(716, 276), (1014, 276), (1014, 734), (716, 734)]), 0x24386E, 5, inside=lambda: (T.glow(c, 900, 420, 240, 0xCFE0FF, 0.7), c.drawCircle(900, 420, 46, paint(0xEAF2FF)), D.house(g, 800, 760, 190, 120, 0x1C2448, 0x141A38, 0x8FA9D0)))
    g.line([(865, 276), (865, 734)], 10, 0x8A7AA8, 3)
    for x, y, col, rot in ((110, 330, 0xC0506A, -0.05), (330, 390, 0x4F8F86, 0.06), (150, 640, 0xD49A2E, 0.04)):   # posters
        with g.at(x, y, rot=rot):
            g.shape(lines([(-90, -120), (90, -120), (90, 120), (-90, 120)]), col, 5, mix(col, INK, 0.4), (-10, -10))
            g.shape(oval(0, -10, 46, 46), mix(col, 0xFFFFFF, 0.55), 5)
    q = curve([(-220, 120), (100, 250), (420, 130), (760, 220), (1300, 90)], False, 10)
    g.line(q, 4, 0x14102A)
    for x, y in q[::3]:
        T.glow(c, x, y + 12, 80, 0xFFC46B, 0.8)
        c.drawCircle(x, y + 12, 9, paint(0xFFF0C4))
    g.shape(curve([(-200, 1240), (300, 1190), (900, 1200), (1400, 1240), (1400, 2300), (-200, 2300)]), 0x5A4A8A, 6, 0x3E3268, (0, -30))
    T.glow(c, 80, 900, 700, 0xFFB56B, 0.5)


def pair_photo(c):
    down(c, 0x7FC4E8, 0xE8F4D8, 0, 1100)
    g = G(c, 0, 1)
    g.shape(curve([(-300, 860), (100, 780), (420, 830), (800, 770), (1400, 840), (1400, 2200), (-300, 2200)]), 0x7FBE5A, 0)
    for x in (30, 1040):
        g.line([(x, 900), (x, 640)], 34, 0x7A5238)
        g.shape(oval(x, 560, 170, 150), 0x4F9A4A, 6, 0x357A3A, (-20, -20))
    T.person(g, "zoe", 350, 740, 1.08, ZOE, tilt=0.12, mood="smile", gaze=(0.2, 0), worry=0.2, blush=0.6)
    T.person(g, "maya", 710, 720, 1.08, MAYA, tilt=-0.12, mood="smile", gaze=(-0.2, 0), worry=0.2, blush=0.6)


# ------------------------------------------------------------------ the video
class Film(D.Film):
    SCRIPT = [
        ("town", "In this town, your reflection does what you really want to do.", 0.62),
        ("reed", "Mr Reed looks wide awake.", 0.28),
        ("asleep", "His reflection is fast asleep.", 0.55),
        ("couple", "The couple next door look so in love.", 0.28),
        ("suitcase", "Her reflection is packing a suitcase.", 0.62),
        ("rule", "So there's one rule. Never say what you saw.", 0.75),
        ("maya", "Then Maya's reflection started smiling at her best friend, Zoe.", 0.62),
        ("not", "Maya wasn't smiling.", 0.83),
        ("tue", "On Tuesday, it moved closer.", 0.62),
        ("thu", "On Thursday, it grabbed Zoe's wrist.", 0.83),
        ("love", "Maya loved Zoe. She'd never hurt her.", 0.35),
        ("lie", "But reflections don't lie.", 0.69),
        ("cover", "So she covered every mirror in the house.", 0.69),
        ("cut", "Tonight, Zoe came over to cut her hair.", 0.48),
        ("sheet", "And she pulled off the sheet.", 0.90),
        ("still", "Maya's reflection was still smiling. But it looked scared.", 0.55),
        ("dog", "It was the way you smile at a dog that's about to bite.", 0.75),
        ("look", "So Maya looked at Zoe's reflection.", 2.35),
        ("never", "It was never trying to hurt Zoe.", 0.42),
        ("hold", "It was holding her back.", 0.80),
        ("word", "Then it mouthed one word.", 0.55),
        ("run", "Run.", 0.95),
        ("end", "Nearly done, said Zoe. Keep still.", 2.3),
    ]
    SAY = {"reed": "Mister Reed looks wide awake.", "maya": "Then Maya's reflection started smiling at her best friend, Zoey.", "cut": "Tonight, Zoey came over to cut her hair.", "end": "Nearly done, said Zoey. Keep still."}
    SCENES = [("town", 0, "scream"), ("reed", -0.2, "teacher"), ("couple", -0.2, "in_love"), ("suitcase", -0.15, "packing"), ("rule", -0.3, "hush"),
              ("maya", -0.3, "friends"), ("maya", 0, "washroom"), ("not", -0.2, "not_smiling"), ("tue", -0.3, "bus"), ("thu", -0.3, "wrist"),
              ("love", -0.3, "photo"), ("cover", -0.25, "covering"), ("cut", -0.25, "haircut"), ("sheet", 0, "unveil"), ("still", -0.2, "scared"), ("dog", -0.2, "growl"),
              ("look", -0.25, "eyes_up"), ("look", 0, "reveal"), ("never", -0.15, "replay"), ("hold", -0.15, "replay_wrist"), ("word", -0.2, "mouths"), ("end", -0.3, "keep_still")]
    lift = 0.0                                                    # moves the bedroom mirror down, for the thumbnail
    THUMB = ("look:reflection+1.6", "DON'T LOOK", "AT HER REFLECTION")

    def __init__(self):
        K.Maths.__init__(self)
        at = {"washroom": self.at("maya", "reflection") - 0.05, "unveil": self.at("sheet", "pulled") - 0.05, "reveal": self.E["look"] + 0.30}
        begin = [at.get(f, a) for a, _, f in self.cuts]
        self.cuts = [(a, b, f) for a, b, (_, _, f) in zip(begin, begin[1:] + [self.dur], self.cuts)]
        self.black = self.dur - 0.75

    def mir(self, c, *a, **k):
        """Somebody inside a mirror."""
        k.setdefault("rim", COLD_RIM)
        k.setdefault("tint", 0xE4EEF4)
        self.who(c, *a, **k)

    # ---- the town's secrets
    def scream(self, c, u, t):
        """A polite boy, and what he would rather be doing."""
        go = ease(t, 0.12, 0.16)
        hits = [h for h in (0.30, 0.78, 1.20, 2.35, 2.80) if t >= h]
        jolt = 26 * math.exp(-9 * (t - hits[-1])) if hits else 0
        punch = max([0] + [1 - abs(t - h) / 0.16 for h in (0.30, 0.78, 1.20, 2.35, 2.80)])
        with self.cam(c, 560 + jolt * math.sin(t * 90), 900 + jolt * math.cos(t * 70), lerp(1.0, 1.10, ease(u, 0.1, 0.9))):
            place(c, "hallway", hallway, 3)

            def inside():
                place(c, "hallway_m", hallway, 9, 200, 0, 1.2)

                def fists(g, L):
                    if go > 0.05:
                        for sx in (-1, 1):
                            hx, hy = sx * lerp(200, 158, punch), lerp(330, lerp(330, 250, punch), go)
                            limb(g, [(sx * 150, 360), (sx * 252, 470), (hx + sx * 14, hy + 60)], 86, 0x4A5268)
                            with g.at(hx, hy, lerp(1.0, 1.25, punch), sx=sx):
                                T.fist(g, 0, 0, L)
                self.mir(c, "boy", 770, lerp(880, 850, go), lerp(0.92, 1.12 + 0.07 * punch, go), GREY, seed=2, hands=fists, mood="scream" if go > 0.4 else "smile", worry=lerp(0.2, -0.3, go), low=0.9 * go,
                         open_=lerp(1, 1.15, go), tilt=0.05 * go * math.sin(t * 19), turn=-0.4 * (1 - go))
            glass(c, 500, 300, 1040, 1420, inside)
            for k, h in enumerate((0.30, 0.78, 2.35)):
                c.save()
                c.clipRect(skia.Rect.MakeLTRB(515, 315, 1025, 1405))
                crack(c, (600, 940, 700)[k], (1110, 1100, 620)[k], (300, 280, 330)[k], 3 + k, ease(t, h, 0.07))
                c.restore()
            self.who(c, "boy", 232, 890, 0.98, GREY, 0xFFE8D4, 0xFFC890, -1, 0.45, seed=2, mood="smile", worry=0.25, turn=0.35, gaze=(lerp(0.75, 0.1, ease(t, 1.5, 0.2)), 0))

    def teacher(self, c, u, t):
        q = ease(self.since("asleep"), -0.25, 0.5)
        with self.cam(c, lerp(430, 700, q), lerp(880, 900, q), lerp(1.12, 1.24, q)):
            place(c, "classroom", classroom, 2.5)

            def inside():
                place(c, "desks", desks, 5)
                b = 5 * math.sin(self.now * 2.2)
                self.mir(c, "reed", 770, 960 + b, 0.98, jumper(0x5A6A4A, 0x3A4630, 0xE8EAF2, 0x3E5A9A), seed=1, shut=True, mood="part", worry=0.6, tilt=0.55, turn=0.2)
                g = G(c, self.now, 1)
                limb(g, [(560, 1300), (680, 1170), (860, 1140)], 84, 0x5A6A4A)   # his arm, for a pillow
                T.fist(g, 890, 1136, T.LOOKS["reed"], 0.2, 0.75)
                for k, col in enumerate((0xC0506A, 0x5A7AB8, 0xD8A850)):
                    g.shape(lines([(570 + 12 * k, 1190 + 46 * k), (1020 - 8 * k, 1190 + 46 * k), (1020 - 8 * k, 1236 + 46 * k), (570 + 12 * k, 1236 + 46 * k)]), col, 5)
                for k in range(3):
                    z = (self.now * 0.5 + k / 3) % 1
                    words(c, "Z", 880 + 90 * z + 14 * math.sin(6 * z + k), 760 - 330 * z, 46 + 60 * z, 0xF4FBFF, 12, a=min(1, 4 * z, 3 * (1 - z)))
            glass(c, 510, 310, 1040, 1330, inside, 0xE8E2D2, 0xB4AC98)

            def mug(g, L):
                limb(g, [(-150, 400), (-190, 560), (-60, 500)], 80, 0x5A6A4A)
                g.shape(lines([(-52, 380), (50, 380), (44, 510), (-46, 510)]), 0xF0EAD8, E, 0xB9B09A, (-10, 0))
                T.fist(g, -40, 456, L, 0, 0.8)
            self.who(c, "reed", 250, 860, 1.02, jumper(0x5A6A4A, 0x3A4630, 0xE8EAF2, 0x3E5A9A), 0xFFF4E4, 0xFFF0C8, 1, 0.3, seed=2, hands=mug, mood="forced", worry=0.1, open_=1.22, turn=0.2, gaze=(0.1, 0))

    def in_love(self, c, u, t):
        with self.cam(c, 540, 880, lerp(1.0, 1.08, u)):
            place(c, "hallway2", hallway, 6, -160, 0, 1.15)
            self.who(c, "man", 345, 800, 1.14, jumper(0x3E6A78, 0x284854), 0xFFE8D4, 0xFFC890, -1, 0.4, seed=1, mood="smile", tilt=0.14, turn=0.45, gaze=(0.7, 0.1), worry=0.2, blush=0.4)
            self.who(c, "wife", 735, 850, 1.10, jumper(0x6A8A5A, 0x46603C), 0xFFE8D4, 0xFFC890, 1, 0.4, seed=2, mood="smile", tilt=-0.16, turn=-0.45, gaze=(-0.7, -0.1), worry=0.2, blush=0.6)

    def packing(self, c, u, t):
        """He is still cuddling. She has her coat on."""
        go = ease(u, 0.72, 0.28)
        with self.cam(c, 540, 880, lerp(1.06, 1.0, ease(u, 0, 0.5))):
            place(c, "hallway3", hallway, 4)

            def inside():
                place(c, "hallway_m2", hallway, 7, 120, 0, 1.2)
                self.mir(c, "man", 330, 780, 1.0, jumper(0x3E6A78, 0x284854), seed=1, mood="smile", tilt=0.14, turn=0.45, gaze=(0.6, 0.1), worry=0.2)
                self.mir(c, "wife", 700 + 420 * go, 770 + 12 * abs(math.sin(t * 9)) * (1 if go else 0), 1.06, T.top(0x8A3A4A, 0x5A2430, "coat"), seed=2, mood="flat", worry=-0.2, low=0.8, tilt=lerp(0.05, 0.1, go), turn=lerp(-0.1, 0.8, go), gaze=(lerp(0, 0.9, go), lerp(0.8, 0, ease(u, 0.4, 0.15))))
                g = G(c, self.now, 1)
                push = 14 * max(0, math.sin(t * 11)) * (1 - go)
                suitcase(g, 700 + 420 * go, 1180 - 40 * go + push, 1.15)
                for sx in (-1, 1):
                    T.fist(g, 700 + 420 * go + sx * 88, 1140 - 40 * go + push, T.LOOKS["wife"], 0, 0.8)
                k = min(1, t / 0.45)                              # the last jumper goes in
                if k < 1:
                    with g.at(lerp(520, 690, k), lerp(1180, 1140, k) - 130 * math.sin(PI * k), 1, rot=5 * k):
                        g.shape(curve([(-80, -40), (0, -60), (80, -40), (70, 50), (-70, 50)]), 0x5A7AB8, E)
            glass(c, 90, 240, 990, 1560, inside, 0xC08A3A, 0x7E5620, 60, 40)

    def hush(self, c, u, t):
        """Everybody looks calm. The shop window behind them knows better."""
        with self.cam(c, 540, 880, lerp(1.0, 1.08, ease(u, 0, 1))):
            place(c, "town_blur", D.town, 7, 0, 150, 1.55)
            see = ease(self.since("rule", "never"), -0.1, 0.4)

            def inside():
                place(c, "town_blur3", D.town, 14, 0, -100, 1.4)
                sob = 10 * math.sin(t * 17)
                self.mir(c, "gardener", 180, 480 + sob, 0.66, T.top(0x3F5A44, 0x2A3E30), seed=1, mood="scream", worry=1.1, shut=True, tilt=0.12)
                self.mir(c, "mum", 540, 460, 0.68, T.top(0x7A4A6A, 0x54304A), seed=2, mood="scream", worry=-0.3, low=1, tilt=0.05 * math.sin(t * 15))
                self.mir(c, "tom", 900, 490, 0.66, T.top(0x3A4A6A, 0x26324A), seed=3, mood="sad", worry=1.1, tilt=-0.2, gaze=(0, 0.8))
            glass(c, 30, 200, 1050, 850, inside, 0x3A2A58, 0x271C42, 10, 34)

            def finger(g, L):
                y = lerp(620, 190, ease(t, 0.25, 0.4))
                limb(g, [(-150, 420), (-250, 640), (-60, y + 130)], 84, 0x7A4A6A)
                g.line([(-6, y + 10), (-2, y - 84)], 32, L["skin"], E)
                T.fist(g, -16, y + 40, L, -0.2, 0.9)
            self.who(c, "gardener", 165, 1000, 0.94, T.top(0x3F5A44, 0x2A3E30), 0xD8C0D0, 0xFFA066, -1, 0.6, seed=1, mood="flat", gaze=(lerp(0, 0.8, see), 0.1), worry=0.6)
            self.who(c, "tom", 915, 1000, 0.94, T.top(0x3A4A6A, 0x26324A), 0xD8C0D0, 0xFFA066, 1, 0.6, seed=3, mood="flat", gaze=(lerp(0, -0.8, see), 0.1), worry=0.6)
            self.who(c, "mum", 540, 960, 1.12, T.top(0x7A4A6A, 0x54304A), 0xF2D2D0, 0xFFA066, -1, 0.6, seed=2, hands=finger, mood="flat", worry=0.3, low=0.4)

    # ---- Maya and Zoe
    def friends(self, c, u, t):
        with self.cam(c, 540, 880, lerp(1.06, 1.12, u)):
            place(c, "corridor", corridor, 6)
            self.who(c, "zoe", 340, 830, 1.12, ZOE, 0xFFF0E8, 0xFFE8C8, -1, 0.4, seed=1, mood="smile", tilt=0.1, turn=0.3, gaze=(0.6, 0), worry=0.2, blush=0.5)
            self.who(c, "maya", 740, 800, 1.12, MAYA, 0xFFF0E8, 0xFFE8C8, 1, 0.4, seed=2, mood="smile", tilt=-0.08, turn=-0.2, gaze=(-0.4, 0), worry=0.2, blush=0.5)

    def basins(self, c, smile, sign, bare=0.0):
        """Two girls washing their hands. sign is what is stuck on the mirror over Zoe's face."""
        place(c, "tiles", tiles, 2)

        def inside():
            place(c, "stalls", stalls, 4)
            if bare:
                self.mir(c, "zoe", 320, 700, 0.98, ZOE, seed=1, mood="flat", worry=-0.35, low=0.8, open_=1.15, gaze=(0.1, -0.05))
                g = G(c, self.now, 1)
                limb(g, [(190, 1010), (120, 1160), (190, 1010)], 74, 0xA83248)
                scissors(g, 150, 960, 0.9, -0.12, 0.10 + 0.06 * math.sin(self.now * 9))
                T.fist(g, 152, 1000, T.LOOKS["zoe"], 0, 0.8)
            else:
                self.mir(c, "zoe", 320, 700, 0.98, ZOE, seed=1, mood="flat")
            self.mir(c, "maya", lerp(760, 735, smile), 690, 1.0, MAYA, seed=2, mood="forced" if smile > 0.5 else "flat", worry=lerp(0.5, 0.25, smile), open_=lerp(1, 1.18, smile), turn=-0.75 * smile, gaze=(-0.95 * smile, 0.05), tilt=0.07 * smile)
        glass(c, 60, 260, 1020, 1210, inside, 0xD6DEEA, 0x8E9AB2, 16, 26)
        if sign:
            c.save()
            c.translate(318, 690)
            c.rotate(-3)
            c.drawRect(skia.Rect.MakeXYWH(-172, -210, 344, 420), paint(INK))
            c.drawRect(skia.Rect.MakeXYWH(-166, -204, 332, 408), paint(0xFFF4C8))
            for k, (w, z) in enumerate((("NOW", 66), ("WASH", 84), ("YOUR", 66), ("HANDS", 80))):
                words(c, w, 0, -130 + 88 * k, z, 0x2F5A7A)
            for x in (-150, 150):
                c.save()
                c.translate(x, -200)
                c.rotate(45 if x > 0 else -45)
                c.drawRect(skia.Rect.MakeXYWH(-40, -14, 80, 28), paint(0xDDE8F0, 0, 0.8))
                c.restore()
            c.restore()
        T.lit(c, lambda k: [back(G(k, self.now, 1), "zoe", 270, 1270 + 5 * math.sin(self.now * 2), 1.06, 0xA83248, 0x6C1C30), back(G(k, self.now, 1), "maya", 800, 1250 + 5 * math.sin(self.now * 2 + 1), 1.06, 0xD49A2E, 0x96641C)], 0x7E8CA6, 0xC8F0F0, -1, 8, 0.6, 1.6, 1500)

    def washroom(self, c, u, t):
        q = ease(self.since("maya", "smiling"), -0.35, 0.3)
        with self.cam(c, lerp(540, 610, ease(u, 0.2, 0.8)), lerp(900, 830, ease(u, 0.2, 0.8)), lerp(1.0, 1.22, ease(u, 0.2, 0.8))):
            self.basins(c, q, True)
        shade(c, 0x041018, 0.25 * q)

    def not_smiling(self, c, u, t):
        with self.cam(c, 540, 860, lerp(1.08, 1.2, ease(u, 0, 1))):
            place(c, "stalls_b", stalls, 9, 0, 0, 1.2)
            shade(c, 0x06121C, 0.4)
            q = ease(t, 0.75, 0.12)
            self.who(c, "maya", 540, 830, 1.5, MAYA, 0xDCE8E8, 0xC8F0F0, -1, 0.6, wide=12, seed=2.2, mood="flat", worry=1.0, open_=1.12, gaze=(0.95 * q, 0), turn=0.35 * q)

    def bus(self, c, u, t):
        """Zoe is on her phone. Every street lamp that goes by, Maya's reflection is nearer."""
        m = self.since("tue", "moved")
        near = sum(ease(m, d, 0.05) for d in (-0.05, 0.40, 0.85)) / 3
        with self.cam(c, 540, lerp(900, 850, u), lerp(1.02, 1.15, ease(u, 0, 1)), 5):
            down(c, 0x2A3350, 0x161B30)

            def inside():
                down(c, 0x0C1530, 0x1C2A4E, 0, 1300)
                r = np.random.default_rng(3)
                for k in range(16):                               # the town going past
                    z = r.uniform(0.4, 1.4)
                    x = (r.uniform(0, 1500) - 900 * z * self.now) % 1700 - 300
                    c.drawOval(skia.Rect.MakeXYWH(x, r.uniform(330, 1050), 220 * z, 16 * z), skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, Color=V.rgb((0xFFC46B, 0xFF7F6B, 0x8FB4FF)[k % 3], 0.5), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8)))

                def phone(g, L):
                    for sx in (-1, 1):
                        limb(g, [(sx * 150, 380), (sx * 190, 420), (sx * 100, 110)], 76, 0xA83248)
                    g.shape(lines([(-92, -150), (92, -150), (92, 150), (-92, 150)]), 0x20222E, 7, 0x12141C, (-8, -8))
                    g.shape(oval(-52, -106, 17, 17), 0x4A5268, 4)
                    for sx in (-1, 1):
                        with g.at(sx * 98, 60, 0.8, sx=-sx):
                            T.fist(g, 0, 0, L)
                T.glow(c, 330, 760, 420, 0x7FB4FF, 0.35)
                self.mir(c, "zoe", 320, 790, 1.06, ZOE, seed=1, hands=phone, mood="flat", tilt=0.0)
                self.mir(c, "maya", lerp(880, 600, near), lerp(800, 740, near), lerp(0.94, 1.16, near), MAYA, seed=2, mood="forced", worry=0.2, open_=1.18, turn=-0.8, gaze=(-0.95, 0.05), tilt=lerp(0.02, -0.12, near))
                lamp = (self.now * 1.2) % 1
                T.glow(c, 1500 - 2000 * lamp, 520, 420, 0xFFD9A0, 0.55)
            glass(c, 40, 250, 1040, 1240, inside, 0x4A5268, 0x2A3044, 90, 46, 0.7)
            T.lit(c, lambda k: [back(G(k, self.now, 1), "zoe", 270, 1300, 1.0, 0xA83248, 0x6C1C30), back(G(k, self.now, 1), "maya", 850, 1290, 1.0, 0xD49A2E, 0x96641C)], 0x6A78A0, 0x9FC0FF, -1, 8, 0.6, 1.6, 1500)
            shade(c, 0x02040C, 0.45 * max(max(0, 1 - abs(m - d) / 0.07) for d in (-0.05, 0.40, 0.85)))

    def grip(self, c, all_of_it, pull, got=1.0):
        """In the changing room mirror. Only the replay shows what is in Zoe's hand."""
        shake = pull * math.sin(self.now * 31)

        def inside():
            place(c, "curtain", curtain, 3)
            self.mir(c, "maya", 690, 640, 1.22, MAYA, seed=2, mood="forced", worry=lerp(0.15, 1.1, all_of_it), low=0.3 * (1 - all_of_it), open_=1.18, turn=-0.6, gaze=(-0.9, 0.35 * all_of_it), tilt=0.06)

            def arm(k):
                g = G(k, self.now, 1)
                with g.at(shake, 0.6 * shake):
                    scissors(g, 470, 1400, 1.15, PI + -0.35, 0.10 + 0.05 * math.sin(self.now * 8))
                    limb(g, [(330, 960), (400, 1130), (440, 1300)], 66, T.LOOKS["zoe"]["skin"])
                    limb(g, [(-120, 600), (160, 740), (346, 1000)], 118, 0xA83248)
                    T.fist(g, 455, 1350, T.LOOKS["zoe"], -0.3, 0.95)
                    dx, dy = 330 * (1 - got), 150 * (1 - got)
                    limb(g, [(860, 1010), (800, 1260), (600 + 0.7 * dx, 1230 + 0.5 * dy), (440 + dx, 1150 + dy)], 92, 0xD49A2E)
                    with g.at(405 + dx, 1130 + dy, 1.0, sx=-1):
                        T.fist(g, 0, 0, T.LOOKS["maya"], 0.25, 1.05)
            T.lit(c, arm, 0xE4EEF4, COLD_RIM, -1, 8)
        glass(c, 50, 220, 1030, 1290 if all_of_it < 0.5 else 1900, inside, 0xC08A3A, 0x7E5620, 20, 40)
        if all_of_it < 0.5:                                       # the shelf under the mirror
            g = G(c, 0, 1)
            g.shape(lines([(-60, 1296), (1140, 1296), (1140, 1360), (-60, 1360)]), 0x8A5532, E, 0x5E3620, (0, -16))
            g.shape(lines([(-60, 1360), (1140, 1360), (1140, 2100), (-60, 2100)]), 0x4E2440, 0)

    def wrist(self, c, u, t):
        q = ease(self.since("thu", "grabbed"), -0.1, 0.12)
        with self.cam(c, 540, lerp(840, 960, q), lerp(1.04, 1.22, q) + 0.03 * u, 2 + 3 * q):
            down(c, 0x5A2E4C, 0x34162E)
            self.grip(c, 0.0, 4 * q, ease(q, 0.3, 0.7))

    def photo(self, c, u, t):
        """A happy photo, until something smiles in the glass."""
        q = ease(self.since("lie", "reflections"), -0.1, 0.5)
        with self.cam(c, 540, lerp(840, 820, u), lerp(1.0, 1.16, ease(u, 0, 1)), 3, -2):
            place(c, "den_b", den, 14, 0, 0, 1.2)
            c.drawRoundRect(skia.Rect.MakeXYWH(120, 400, 860, 960), 14, 14, paint(0x05060F, 0, 0.5))

            def inside():
                c.drawImageRect(cached("pair", pair_photo), skia.Rect.MakeXYWH(290, 560, 900, 1000), skia.Rect.MakeXYWH(130, 380, 820, 911), skia.SamplingOptions(skia.FilterMode.kLinear))
                shade(c, 0x040814, 0.80 * q)
                if q > 0.02:
                    c.saveLayerAlpha(None, int(255 * q))
                    self.mir(c, "maya", 540, 800, 1.45, MAYA, seed=2.3, tint=0xA8C4D8, mood="forced", worry=0.15, low=0.3, open_=1.2, gaze=(0, 0))
                    c.restore()
            glass(c, 150, 400, 930, 1240, inside, 0xC08A3A, 0x7E5620, 12, 54, 0.25 + 0.5 * q)

    def covering(self, c, u, t):
        """A sheet comes down over the last mirror, and she is still smiling as it does."""
        f = ease(self.since("cover", "covered"), 0.0, 0.42)
        with self.cam(c, 540, 880, lerp(1.0, 1.07, u)):
            place(c, "den", den, 4)

            def inside():
                place(c, "den_m", den, 9, 200, 0, 1.3)
                self.mir(c, "maya", 690, 760, 1.12, MAYA, seed=2, mood="forced", worry=0.3, open_=1.15, turn=-0.3, gaze=(-0.4, 0.1))
            glass(c, 420, 280, 980, 1500, inside, 0x8A5532, 0x5E3620, 40, 36)
            g = G(c, self.now, 1.5)
            low = lerp(-200, 1590, f)
            sheet = np.vstack([[(372, low - 1360), (1028, low - 1360)], [(1040, low - 700)], curve([(1052, low), (940, low + 34), (840, low - 6), (700, low + 40), (560, low - 4), (450, low + 30), (352, low)], False), [(362, low - 700)]])
            g.shape(np.array(sheet, float), 0xD9D2E6, E, 0x9C93B8, (-24, 0), inside=lambda: [g.line(curve([(700 + k * 60, low - 1360), (700 + k * 84, low - 700), (700 + k * 92, low + 40)], False), 7, 0xB0A7C8) for k in range(-3, 4)])
            r = ease(self.since("cover", "covered"), 0.55, 0.3)

            def hand(gg, L):
                limb(gg, [(150, 390), (240, 520), (lerp(230, 330, 1 - r), lerp(140, 420, r))], 84, 0xD49A2E)
                T.fist(gg, lerp(330, 240, r), lerp(60, 430, r), L, 0.2, 0.9)
            self.who(c, "maya", 235, 900, 1.02, MAYA, 0xE0CCE8, 0xFFC27A, -1, 0.5, seed=1, hands=hand, mood="flat", worry=1.0, turn=0.5, gaze=(0.8, -0.1), open_=1.05)

    # ---- tonight
    def room_real(self, c, maya, zoe, snip, cam=(540, 880, 1.0), up=0.0):
        """The real room: Zoe behind Maya, busy with the scissors."""
        with self.cam(c, *cam):
            place(c, "den", den, 4)
            T.glow(c, 80, 900, 800, 0xFFB56B, 0.35)
            self.who(c, "zoe", 650, 560, 1.02, ZOE, 0xFFE6D6, 0xFFC27A, -1, 0.4, seed=1, **zoe)
            self.who(c, "maya", 470, 920, 1.22, cape, 0xFFE6D6, 0xFFC27A, -1, 0.4, seed=2, **maya)

            def arm(k):
                g = G(k, self.now, 1)
                x, y = 830 + 96 * up, 1000 - 200 * up
                scissors(g, x - 40, y - 40, 0.92, lerp(-0.62, -0.12, up), 0.08 + 0.24 * snip)
                limb(g, [(806, 850), (930 + 70 * up, 1080 - 90 * up), (x + 40, y + 46)], 92, 0xA83248)
                T.fist(g, x - 8, y, T.LOOKS["zoe"], -0.4, 0.86)
            T.lit(c, arm, 0xFFE6D6, 0xFFC27A, -1, 7)
            g = G(c, self.now, 0.5)
            for k in range(5):                                    # bits of hair
                q = (self.now * 0.8 + k * 0.2) % 1
                x = 700 + 26 * k + 24 * math.sin(5 * q + k)
                g.line(curve([(x, 1010 + 560 * q), (x + 14, 1028 + 560 * q), (x + 8, 1050 + 560 * q)], False), 7, 0x2A2030)

    def snips(self, t, every=0.62):
        return abs(math.sin(PI * t / every))

    def haircut(self, c, u, t):
        self.room_real(c, dict(mood="smile", worry=0.7, gaze=(0.0, 0.0)), dict(mood="smile", worry=0.15, gaze=(-0.3, 0.8), tilt=-0.06, blush=0.5), self.snips(t), (540, lerp(860, 900, u), lerp(1.0, 1.08, u)))

    def big_mirror(self, c, scare=0.0, zoe_on=0.0, mood="forced", z=1.0, x=540.0, y=880.0, rag=1.0, shake=2.0, pull=0.0, tears=0.0):
        """What the bedroom mirror shows. rag is the corner of the sheet that still hides Zoe."""
        with self.cam(c, x, y - self.lift, z, shake):
            down(c, 0x2A1E44, 0x181028)

            def inside():
                place(c, "den_m2", den, 6, 60, 0, 1.12)
                shade(c, 0x040818, 0.35 + 0.2 * zoe_on)
                self.mir(c, "zoe", 610, 520, 1.12, ZOE, seed=1, tint=0xD4E2EC, mood="flat", worry=-0.4, low=0.9, open_=1.18, gaze=(-0.05 if zoe_on < 0.9 else 0.0, 0.1), tilt=0.0)
                j = pull * math.sin(self.now * 31)

                def arm(k):                                       # her arm is up, and somebody has hold of it
                    g = G(k, self.now, 1)
                    with g.at(j, 0.6 * j):
                        scissors(g, 880, 470, 1.1, -0.22, 0.09 + 0.05 * math.sin(self.now * 7))
                        limb(g, [(866, 640), (884, 560)], 60, T.LOOKS["zoe"]["skin"])
                        limb(g, [(770, 850), (930, 900), (868, 660)], 96, 0xA83248)
                        T.fist(g, 882, 510, T.LOOKS["zoe"], 0, 0.86)
                self_arm = lambda k: self.grab(k, j)              # noqa: E731
                T.lit(c, arm, 0xD4E2EC, COLD_RIM, 1, 7)
                if zoe_on > 0:
                    T.lit(c, self_arm, 0xE4EEF4, COLD_RIM, -1, 7)

                def drops(g, L):
                    if scare > 0.3:
                        q = (self.now * 0.7) % 1
                        with g.at(-92, -50 + 120 * q * q):
                            g.shape(curve([(0, -18), (9, 4), (0, 13), (-9, 4)]), 0xDDF2FF, 3)
                    if tears > 0:
                        q = min(1, tears)
                        with g.at(58, 34 + 60 * q, 1.0):
                            g.shape(curve([(0, -16), (9, 4), (0, 13), (-9, 4)]), 0xDDF2FF, 3)
                self.mir(c, "maya", 440 + 0.4 * j, 950, 1.26, cape, seed=2, hands=drops, mood=mood, worry=lerp(0.2, 1.2, scare), open_=lerp(1.12, 1.22, scare), gaze=(0, 0), tilt=0.02 * scare * math.sin(self.now * 26))
            glass(c, 40, 150, 1040, 1800, inside, 0x8A5532, 0x5E3620, 40, 40)
            if rag > 0:                                           # the sheet, caught on the corner
                g = G(c, self.now, 1.5)
                k = 1 - rag
                with g.at(60 + 900 * k, 100 + 2000 * k * k, rot=1.0 * k):
                    g.shape(np.vstack([[(240, -260), (1100, -260)], curve([(1100, 800), (980, 900), (900, 790), (780, 660), (640, 640), (500, 560), (380, 500), (250, 330)], False)]), 0xD9D2E6, E, 0x9C93B8, (-24, -20),
                            inside=lambda: [g.line(curve([(980, -100), (980 - 90 * q, 300), (1000 - 150 * q, 900)], False), 7, 0xB0A7C8) for q in range(0, 6)])

    def grab(self, k, j):
        g = G(k, self.now, 1)
        limb(g, [(560, 1420), (760, 1240), (850, 1010), (868, 700)], 78, 0xD49A2E)
        with g.at(866 + j, 634 + 0.6 * j, 1.0):
            T.fist(g, 0, 0, T.LOOKS["maya"], 0.1, 0.86)

    def unveil(self, c, u, t):
        """The whole picture is sheet, then it is dragged away."""
        self.big_mirror(c, 0.15, 0, z=lerp(1.12, 1.24, u), x=470, y=960)
        f = ease(t, 0.05, 0.5) ** 1.6
        if f < 1:
            c.save()
            c.translate(-300 * f, 2300 * f)
            c.rotate(-14 * f)
            c.drawRect(skia.Rect.MakeXYWH(-400, -400, 1900, 2600), paint(0xD9D2E6))
            g = G(c, self.now, 3)
            for q in range(-5, 7):
                g.line(curve([(540 + 90 * q, -400), (540 + 130 * q + 40 * math.sin(q), 900), (540 + 170 * q, 2200)], False), 16, 0xB4ABCC)
                g.line(curve([(580 + 90 * q, -400), (580 + 130 * q + 40 * math.sin(q), 900), (580 + 170 * q, 2200)], False), 7, 0xF0ECF6)
            g.line([(-400, -396), (1500, -396)], 14, INK)
            c.restore()

    def scared(self, c, u, t):
        q = ease(self.since("still", "but"), -0.1, 0.5)
        self.big_mirror(c, q, 0, z=lerp(1.35, 1.72, ease(u, 0, 1)), x=lerp(470, 450, u), y=960, tears=ease(self.since("still", "scared"), 0.0, 0.7))
        shade(c, 0x041018, 0.15 * q)

    def growl(self, c, u, t):
        with self.cam(c, 540, 860, lerp(1.0, 1.16, ease(u, 0, 1)), 4):
            down(c, 0x2A0E1C, 0x0C0610, 0, 1500)
            T.glow(c, 540, 760, 900, 0xC03A3A, 0.45)
            lunge = ease(self.since("dog", "bite"), -0.1, 0.12)

            def draw(k):
                dog(G(k, self.now, 2), 610, 720 - 20 * lunge, 1.75 + 0.35 * lunge, self.now)
            T.lit(c, draw, 0xE8B4B4, 0xFF6A5A, 1, 10, 0.6, below=1200)
            self.who(c, "boy", 215, 1160, 0.86, T.top(0x4A6A8A, 0x304A66), 0xE0B4C0, 0xFF8A6A, 1, 0.5, seed=1, mood="forced", worry=1.2, open_=1.15, turn=0.5, gaze=(0.8, -0.5), tilt=-0.06)

    def eyes_up(self, c, u, t):
        """The real Maya. Her eyes go up, a little at a time."""
        q = ease(u, 0.25, 0.6)
        with self.cam(c, 540, lerp(880, 840, u), lerp(1.1, 1.32, ease(u, 0, 1)), 1.5):
            place(c, "den_b", den, 14, 0, 0, 1.2)
            shade(c, 0x05030C, 0.35)
            self.who(c, "zoe", 690, 380, 1.5, ZOE, 0x5A4A6A, 0xFFC27A, -1, 0.7, blur=7, seed=1, mood="smile")
            self.who(c, "maya", 540, 880, 1.6, cape, 0xF2D8D8, 0xFFC27A, -1, 0.5, wide=12, seed=2.6, mood="flat", worry=1.1, open_=1.15, gaze=(0.35 * q, lerp(0.3, -0.85, q)))

    def reveal(self, c, u, t):
        """The last of the sheet slides off, and there she is."""
        off = ease(t, 0.0, 0.42)
        q = ease(t, 0.45, 1.3)
        self.big_mirror(c, 1.0, ease(t, 0.3, 0.2), z=lerp(1.04, 1.42, q), x=lerp(540, 650, q), y=lerp(860, 640, q), rag=1 - off, shake=3, pull=3 * ease(t, 0.5, 0.3), tears=1)
        shade(c, 0x000308, 0.5 * max(0, 1 - abs(t - 0.42) / 0.05))

    def replay(self, c, u, t):
        """The school mirror again, without the sign."""
        with self.cam(c, lerp(480, 420, u), lerp(800, 760, u), lerp(1.2, 1.4, ease(u, 0, 1)), 4):
            self.basins(c, 1.0, False, 1.0)
        shade(c, 0x041018, 0.30)
        shade(c, 0xFFFFFF, 0.7 * (1 - ease(t, 0, 0.16)))

    def replay_wrist(self, c, u, t):
        with self.cam(c, lerp(560, 500, u), lerp(1080, 1130, ease(u, 0, 1)), lerp(1.0, 1.14, ease(u, 0, 1)), 4):
            down(c, 0x5A2E4C, 0x34162E)
            self.grip(c, 1.0, 5)
        shade(c, 0x041018, 0.22)
        shade(c, 0xFFFFFF, 0.7 * (1 - ease(t, 0, 0.16)))

    def mouths(self, c, u, t):
        """Two shapes with its mouth: "r-un"."""
        a = self.since("run")
        self.big_mirror(c, 1.0, 1, mood="forced" if a < -0.35 else "oo" if a < 0.12 else "part", z=lerp(1.55, 2.05, ease(u, 0, 1)), x=450, y=lerp(960, 970, u), rag=0, pull=3, tears=1)
        shade(c, 0x041018, 0.12)

    def keep_still(self, c, u, t):
        """The real room again, warm and friendly. Now Maya is the one with that smile."""
        q = ease(self.since("end", "keep"), 0.0, 1.6)
        self.room_real(c, dict(mood="forced", worry=1.2, open_=1.2, gaze=(0, 0)), dict(mood="smile", worry=lerp(0.15, -0.3, q), low=0.6 * q, gaze=(lerp(-0.3, 0, q), lerp(0.8, 0, q)), tilt=-0.06, blush=0.5 * (1 - q)),
                       self.snips(t) if q < 0.05 else lerp(self.snips(t) * (1 - q), 0.75, q), (lerp(540, 560, u), lerp(880, 800, ease(u, 0, 1)), lerp(1.02, 1.28, ease(u, 0, 1))), q)
        shade(c, 0x040814, 0.4 * q)
        if self.now >= self.black:
            shade(c, 0x000000, 1.0)

    def thumbnail(self, out):
        """The words go above and below the mirror's important parts, so the scissors can be seen."""
        self.lift = 215
        s = skia.Surface(W * 2, H * 2)
        c = s.getCanvas()
        c.scale(2, 2)
        self.draw(c, self.when(self.THUMB[0]), False)
        for txt, y, col in ((self.THUMB[1], 235, V.CREAM), (self.THUMB[2], 1690, self.NOW)):
            K.headline(c, txt, y, 960, col)
        s.makeImageSnapshot().save(out, skia.kJPEG)
        self.secret(c)                                            # and one that does not give the ending away
        for txt, y, col in (("SHE ISN'T", 245, V.CREAM), ("SMILING", 1690, self.NOW)):
            K.headline(c, txt, y, 960, col)
        root, ext = os.path.splitext(out)
        s.makeImageSnapshot().save(root + "-no-spoiler" + ext, skia.kJPEG)

    def secret(self, c):
        """Maya, worried, beside a mirror that is not."""
        self.now = 1.0
        c.save()
        place(c, "den", den, 4)
        shade(c, 0x05030C, 0.25)

        def inside():
            place(c, "den_m", den, 9, 200, 0, 1.3)
            shade(c, 0x040818, 0.45)
            self.mir(c, "maya", 765, 880, 1.42, MAYA, seed=2, wide=12, mood="forced", worry=0.0, low=0.5, open_=1.2, turn=-0.3, gaze=(-0.7, 0))
        glass(c, 500, 390, 1040, 1800, inside, 0xC08A3A, 0x7E5620, 40, 40)
        self.who(c, "maya", 245, 900, 1.36, MAYA, 0xFFE6D6, 0xFFC27A, -1, 0.5, wide=12, seed=2, mood="sad", worry=1.2, open_=1.15, turn=0.45, gaze=(0.95, 0))
        c.restore()
        self.after(c, 1.0)

    # ------------------------------------------------------------------ sound
    def sounds(self, m):
        SR, S, E_ = K.SR, self.S, self.E
        cut = {f: a for a, _, f in self.cuts}

        def pno(t, semi, g, secs=2.6):
            m.add(t, m.tone(220 * 2 ** (semi / 12), secs, 2.0, (1, 0.45, 0.2, 0.1, 0.05)), g, m.music)

        def shimmer(t, g=0.05):                                   # whenever we look into a mirror
            for k, f in enumerate((1318.5, 1396.9, 2093)):
                m.add(t + 0.05 * k, m.tone(f, 1.6, 2.6, (1, 0, 0.25)), g)

        def snip(t, g=0.10):
            for d, f in ((0, 3200), (0.07, 4600)):
                m.add(t + d, m.noise(0.05, f, f * 2), g)
                m.add(t + d, m.tone(f, 0.12, 40, (1, 0.5)), g * 0.35)

        def smash(t, g):
            m.thud(t, g, 62)
            m.sfx(t, "hit_soft_2", g * 0.6)
            m.add(t + 0.01, m.noise(0.22, 3000, 9000), g * 0.35)
            for f in (2637, 3520, 4435):
                m.add(t + 0.02, m.tone(f, 0.4, 14, (1, 0.4)), g * 0.10)
        for h, g in ((0.30, 0.55), (0.78, 0.45), (1.20, 0.38), (2.35, 0.32), (2.80, 0.26)):
            smash(h, g)
        # a slow piano over low strings, in E minor; stops dead for the reveal, and comes back thin and wrong
        stop, bar, t, k = cut["reveal"] - 0.55, 2.4, 0.5, 0
        chords = ((-17, -5, 2, 7), (-21, -9, -2, 3), (-19, -7, 0, 5), (-18, -6, 1, 6))
        while t < stop:
            ch = chords[k % 4]
            n = min(bar + 0.9, stop + 0.4 - t)
            u = np.arange(int(n * SR)) / SR
            pad = sum(np.sin(2 * PI * 110 * 2 ** ((x + 12 * (x < -12)) / 12) * e * u + q) for q, x in enumerate(ch) for e in (0.996, 1.004))
            m.add(t, pad * np.minimum(1, u / 0.8) * np.minimum(1, (n - u) / 0.3), 0.019, m.music)
            pno(t, ch[0] + 12, 0.10)
            late = t > S["cut"]
            for q, x in enumerate((ch[1], ch[3], ch[2] + 12, ch[3]) if not late else (ch[1], ch[2], ch[3], ch[1] + 12, ch[3], ch[2] + 12, ch[3], ch[2])):
                b = t + q * bar / (8 if late else 4)
                if q and b < stop:
                    pno(b, x + 12, 0.045, 1.8)
            t, k = t + bar, k + 1
        shimmer(S["asleep"] - 0.1)
        for q in range(2):                                        # snoring
            m.add(S["asleep"] + 0.1 + 1.0 * q, m.noise(0.8, 90, 260), 0.10)
        m.sfx(cut["teacher"], "amb_school_hall", 0.07)
        shimmer(cut["packing"])
        for q in range(4):
            m.sfx(cut["packing"] + 0.1 + 0.42 * q, "cloth_%d" % q, 0.16)
        m.sfx(self.cuts[4][0] - 0.35, "step_wood_1", 0.2)
        m.sfx(self.cuts[4][0] - 0.1, "door_close_1", 0.16)
        m.add(cut["hush"], m.noise(3.0, 200, 800), 0.05)
        m.add(S["rule"] + 0.05, m.noise(0.5, 3500, 8000), 0.05)   # shh
        m.sfx(cut["friends"], "amb_school_hall", 0.12)
        shimmer(cut["washroom"], 0.07)
        w = m.noise(cut["not_smiling"] - cut["washroom"] + 0.6, 900, 5000)
        m.add(cut["washroom"] - 0.1, w, 0.05)                     # the taps
        m.thud(self.at("maya", "smiling") - 0.1, 0.35, 55)
        for q in range(3):
            m.add(cut["not_smiling"] + 0.4 + 0.6 * q, m.tone(1100 + 90 * q, 0.12, 30, (1, 0.2), 2.0), 0.08)
        L = cut["wrist"] - cut["bus"]                             # the bus
        u = np.arange(int(L * SR)) / SR
        m.add(cut["bus"], (np.sin(2 * PI * 48 * u + np.sin(2 * PI * 24 * u)) + 0.5 * m.noise(L, 60, 300)) * np.minimum(1, u / 0.15) * np.minimum(1, (L - u) / 0.15), 0.10)
        for q, d in enumerate((-0.05, 0.40, 0.85)):
            m.thud(self.at("tue", "moved") + d, 0.32 + 0.06 * q, 58)
            m.add(self.at("tue", "moved") + d, m.tone(1396.9 + 80 * q, 0.7, 6, (1, 0, 0.3)), 0.05)
        shimmer(cut["wrist"])
        g0 = self.at("thu", "grabbed")
        m.sfx(g0, "punch_light_1", 0.35)
        m.thud(g0, 0.45, 55)
        m.whoosh(self.at("lie", "reflections") - 0.2, 0.10)
        m.thud(self.at("lie", "lie"), 0.35, 52)
        shimmer(self.at("lie", "reflections"), 0.06)
        c0 = self.at("cover", "covered")
        m.whoosh(c0, 0.18)
        m.sfx(c0 + 0.3, "cloth_4", 0.25)
        q = cut["haircut"]
        while q < cut["unveil"] - 0.2:
            snip(q + 0.1)
            q += 0.62
        m.whoosh(cut["unveil"] + 0.05, 0.28)
        m.sfx(cut["unveil"] + 0.05, "cloth_2", 0.35)
        shimmer(cut["unveil"] + 0.45, 0.07)
        for q in range(4):
            m.heart(cut["scared"] + 0.2 + 0.9 * q, 0.26)
        L = cut["eyes_up"] - cut["growl"]                         # the dog
        u = np.arange(int(L * SR)) / SR
        gr = np.tanh(4 * np.sin(2 * PI * 58 * u + 1.5 * np.sin(2 * PI * 7 * u))) * (0.6 + 0.4 * np.sign(np.sin(2 * PI * 27 * u))) + 0.7 * m.noise(L, 90, 500)
        m.add(cut["growl"], gr * np.minimum(1, u / 0.3) * np.minimum(1, (L - u) / 0.08) * (0.5 + 0.5 * u / L), 0.10)
        m.thud(self.at("dog", "bite"), 0.4, 60)
        m.riser(S["look"], cut["reveal"] + 0.02, 0.09)
        r = cut["reveal"]
        m.sfx(r + 0.02, "cloth_3", 0.3)
        m.scare(r + 0.42, 0.22)
        for q in range(9):
            m.heart(r + 1.1 + 0.62 * q, 0.30)
        for a in (cut["replay"], cut["replay_wrist"]):
            m.add(a, m.noise(0.3, 2500, 9000), 0.10)
            m.thud(a, 0.4, 56)
        t, end = cut["replay"], self.black                        # two high notes that don't belong together
        n = end - t
        u = np.arange(int(n * SR)) / SR
        m.add(t, (np.sin(2 * PI * 659.3 * u) + np.sin(2 * PI * 698.5 * u) + 1.6 * np.sin(2 * PI * 82.4 * u) + np.sin(2 * PI * 87.3 * u)) * np.minimum(1, u / 1.5) * np.minimum(1, (n - u) / 0.02), 0.020, m.music)
        m.thud(S["run"], 0.45, 50)
        q = cut["keep_still"]
        while q < self.at("end", "keep"):
            snip(q + 0.1)
            q += 0.62
        for q in range(4):
            m.heart(E_["end"] + 0.1 + 0.42 * q, 0.30 + 0.05 * q)
        snip(self.black, 0.45)


if __name__ == "__main__":
    Film.main()
