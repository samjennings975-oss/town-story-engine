"""LOVE CLOCK: "In this town, when you fall in love, a clock appears above your head." In the grown-up cartoon look.

    .venv/bin/python tools/love_clock.py --sheet sheet.jpg       every option is in the note at the top of tools/short_kit.py

Theo thinks his clock counts down to losing Maya, so he keeps her safe all day. It was counting down to her losing him.
Same deep voice and look as dylan_lies.py. New things that can be used again: theo, maya, grandad and dad, clock (a glowing love
clock), umbrella, car, helmet, street (day or night), doorstep, park, bench, rain, ghost.
"""
import math
import os
import sys

import numpy as np
import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dylan_lies as D
import short_kit as K
import teen_look as T
import pendulum_video as V
from cartoon_look import G, curve, lines, oval, paint, spring
from dylan_lies import down, mix, place, shade, words
from pendulum_video import ease, lerp

W, H, PI, INK, E = V.W, V.H, math.pi, T.INK, T.E
GOLD, RED, GREY = 0xFFC861, 0xFF4B4B, 0x8F97B4

# ------------------------------------------------------------------ the new people
T.LOOKS.update(
    theo=dict(skin=0xC98F68, skin2=0x985F48, hair=0x33211F, hair2=0x1E1316, shine=0x6A4338, iris=0x6A4226, brow=0x22151A, wide=1.0),
    maya=dict(skin=0xF3C6A6, skin2=0xCB927C, hair=0x4A2A55, hair2=0x2E1838, shine=0x8A5A98, iris=0x3F8A6E, brow=0x3A2044, wide=0.93),
    grandad=dict(skin=0xC08762, skin2=0x8E5A46, hair=0xDADCE6, hair2=0xA2A6BA, shine=0xFFFFFF, iris=0x5A3A2A, brow=0xB4B8C8, wide=1.03),
    dad=dict(skin=0xBC825E, skin2=0x8A5642, hair=0x2A1C1E, hair2=0x181014, shine=0x5A3C36, iris=0x3A241A, brow=0x181014, wide=1.04))
T.STYLE.update(theo="curls", maya="buns", grandad="short", dad="short")
T.GIRLS += ("maya",)
T.OLD += ("grandad",)
CURLS = [(-112, -58, 34), (-118, -108, 38), (-92, -156, 42), (-46, -190, 44), (8, -202, 46), (60, -186, 44), (100, -148, 40), (120, -102, 36), (112, -56, 32),
         (-74, -98, 34), (-34, -112, 36), (10, -104, 34), (52, -114, 36), (84, -96, 30), (0, -150, 60), (-50, -146, 46), (54, -146, 46)]
_front, _back = T.hair_front, T.hair_back


def hair_front(g, who, blow=0.0):
    L = T.LOOKS[who]
    if T.STYLE[who] == "curls":
        for x, y, r in CURLS:
            g.shape(oval(x, y, r + 6, r + 6), INK, 0)
        for x, y, r in CURLS:
            g.shape(oval(x, y, r, r), L["hair"], 0, L["hair2"], (-7, -8))
        for x, y, r in CURLS[1:7] + CURLS[9:13]:
            g.line(curve([(x - r * 0.5, y + r * 0.1), (x - r * 0.1, y - r * 0.5), (x + r * 0.45, y - r * 0.1), (x + r * 0.1, y + r * 0.35)], False), 4, L["hair2"])
        for x, y in ((-84, -166), (-36, -204), (-108, -114)):
            g.line(curve([(x - 14, y + 8), (x, y - 8), (x + 16, y - 8)], False), 7, L["shine"])
    elif T.STYLE[who] == "buns":
        for sx in (-1, 1):
            g.shape(curve([(sx * 2, -206), (sx * 78, -192), (sx * 136, -112), (sx * 132, -20), (sx * 140, 70), (sx * 122, 128), (sx * 106, 60), (sx * 108, -30), (sx * 86, -92), (sx * 34, -132), (sx * 2, -146)]), L["hair"], E, L["hair2"], (-10, -8))
            g.line(curve([(sx * 22, -190), (sx * 78, -150), (sx * 114, -78)], False), 4, L["hair2"])
            g.line(curve([(sx * 16, -170), (sx * 58, -136), (sx * 98, -78)], False), 4, L["hair2"])
        g.shape(curve([(-104, -120), (-52, -172), (-38, -162), (-92, -104)]), L["shine"], 0)
        g.shape(curve([(-6, -150), (20, -140), (34, -92), (18, -58), (14, -96), (-4, -122)]), L["hair"], 5, L["hair2"], (-5, -3))
    else:
        _front(g, who, blow)


def hair_back(g, who):
    L = T.LOOKS[who]
    if T.STYLE[who] == "buns":
        for sx in (-1, 1):
            g.shape(oval(sx * 100, -212, 58, 56), L["hair"], E, L["hair2"], (-10, -10))
            g.line(curve([(sx * 100 - 34, -216), (sx * 100, -244), (sx * 100 + 30, -214), (sx * 100, -192)], False), 4, L["hair2"])
            g.line(curve([(sx * 100 - 40, -176), (sx * 92, -168), (sx * 100 + 20, -170)], False), 13, 0xF2B230, 4)
    else:
        _back(g, who)


T.hair_front, T.hair_back = hair_front, hair_back
THEO, MAYA = T.top(0x3E6E8E, 0x284A64, "coat"), T.top(0xE8A83A, 0xB4761E)


def laugh(g, tilt=0.0, k=1.0):
    """An open laughing mouth, over the normal one."""
    with g.at(0, 0, rot=tilt):
        g.shape(curve([(-42, 76), (0, 84), (42, 74), (34, 74 + 34 * k), (0, 82 + 42 * k), (-34, 76 + 34 * k)]), 0x6A2030, 5, inside=lambda: (
            g.shape(lines([(-50, 60), (50, 60), (40, 92), (-40, 92)]), 0xF1F1F6, 0), g.shape(oval(0, 128, 24, 18), 0xD8606A, 0)))


def helmet(g):
    g.shape(curve([(-142, -62), (-140, -160), (-78, -238), (0, -256), (78, -238), (140, -160), (142, -62), (0, -104)]), 0xD8344A, E, 0x9A2034, (-16, -10))
    for x in (-70, 0, 70):
        g.shape(oval(x, -186 + abs(x) * 0.25, 15, 34, rot=x * 0.004), 0x3A1420, 5)
    for sx in (-1, 1):
        g.line(curve([(sx * 128, -60), (sx * 112, 60), (sx * 40, 158)], False), 11, 0x2A2C3A, 3)


def armbands(g, L):
    """Bubble wrap and swimming armbands."""
    for sx in (-1, 1):
        g.shape(curve([(sx * 96, 330), (sx * 196, 322), (sx * 214, 400), (sx * 200, 470), (sx * 100, 466), (sx * 84, 400)]), 0xFF8A3A, E, 0xC8581E, (-12, -10))
        g.line([(sx * 112, 364), (sx * 180, 360)], 8, 0xFFD0A0)
    for y in range(500, 1000, 46):
        for x in range(-120, 130, 48):
            g.shape(oval(x + (24 if y // 46 % 2 else 0) - 12, y, 20, 20), 0xDCEBFA, 4, 0xA8C0DC, (-5, -5))


# ------------------------------------------------------------------ the clock
def heart(x, y, r):
    a = np.linspace(0, 2 * PI, 40, endpoint=False)
    return np.stack([x + r * np.sin(a) ** 3, y - r * (0.8125 * np.cos(a) - 0.3125 * np.cos(2 * a) - 0.125 * np.cos(3 * a) - 0.0625 * np.cos(4 * a))], 1)


def hms(s):
    s = max(0, int(math.ceil(s)))
    return "%02d:%02d:%02d" % (s // 3600, s // 60 % 60, s % 60)


def clock(c, x, y, s, big, col, t, on=1.0, sub="", full=1.0, a=1.0, beat=0.0):
    """A love clock. on goes from 0 to 1 as it pops in, full is how much of its ring is lit, t turns its hand."""
    if on <= 0 or a <= 0:
        return
    s *= on * (1 + 0.06 * beat)
    T.glow(c, x, y, 330 * s, col, (0.55 + 0.25 * beat) * a)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.saveLayerAlpha(None, int(255 * a))
    c.drawCircle(0, 0, 148, paint(0x0E0A1E, 0, 0.86))
    c.drawCircle(0, 0, 148, paint(INK, 22))
    c.drawCircle(0, 0, 148, paint(col, 10))
    for k in range(60):
        q = k * PI / 30
        r, w = (112 if k % 5 == 0 else 122), (7 if k % 5 == 0 else 4)
        c.drawLine(r * math.sin(q), -r * math.cos(q), 134 * math.sin(q), -134 * math.cos(q), paint(col if k / 60 < full else 0x3A3654, w))
    q = -(math.floor(t) + spring(t % 1, 40, 14)) * PI / 30         # the hand ticks backwards
    c.drawLine(0, 0, 104 * math.sin(q), -104 * math.cos(q), paint(col, 5, 0.55))
    if big:
        f = V.font("cap", 100)
        f = V.font("cap", min(92, 100 * 212 / f.measureText(big)))
        yy = -14 if sub else 0
        c.drawString(big, -f.measureText(big) / 2, yy + f.getSize() * 0.36, f, V.pen(0x0E0A1E, 14))
        c.drawString(big, -f.measureText(big) / 2, yy + f.getSize() * 0.36, f, paint(0xFFF6E4))
    else:                                                         # only a heart: nobody has read it yet
        g = G(c, 0, 0)
        g.shape(heart(0, 2, 62 * (1 + 0.2 * beat)), col, 6)
    if sub:
        words(c, sub, 0, 48, 34, col)
    p = skia.Path()
    p.addPoly([skia.Point(float(u), float(v)) for u, v in heart(0, -156, 38 * (1 + 0.25 * beat))], True)
    c.drawPath(p, paint(INK, 14))
    c.drawPath(p, paint(col))
    c.restore()
    c.restore()


def tick(t):
    """A little beat once a second."""
    return math.exp(-7 * (t % 1))


# ------------------------------------------------------------------ things
def umbrella(g, x, y, s, rot, open_=1.0, col=0x2F6E8A, col2=0x1C4660):
    """x, y is where it is held."""
    with g.at(x, y, s, rot=rot):
        g.line([(0, 60), (0, -960)], 13, 0x3A3346, 4)
        g.line(curve([(0, 50), (2, 110), (-34, 118), (-40, 84)], False), 17, 0x8A5A38, 4)
        w, top, low = lerp(46, 400, open_), -960, lerp(-420, -650, open_)
        edge = [(w * (1 - 2 * k / 5), low) for k in range(6)]
        bottom = [edge[0]]
        for a, b in zip(edge, edge[1:]):
            bottom += [((a[0] + b[0]) / 2, low - 34 * open_), b]
        rim = curve([(-w, low), (-w * 0.86, lerp(low - 200, low - 150, open_)), (-w * 0.5, lerp(-800, -900, open_)), (0, top), (w * 0.5, lerp(-800, -900, open_)), (w * 0.86, lerp(low - 200, low - 150, open_)), (w, low)], False)
        g.shape(np.vstack([rim, bottom[1:-1]]), col, 7, col2, (-26, -12))
        for k in (1, 2, 3, 4):
            ex = edge[k][0]
            g.line(curve([(0, top), (ex * 0.86, (top + low) / 2 - 40), (ex, low)], False), 5, INK)


def grip(g, L, x=168, y=470):
    """An arm that comes round to hold the umbrella."""
    g.line(curve([(150, 380), (214, 520), (196, 580), (x + 6, y + 30)], False), 74, 0x284A64, E)
    T.fist(g, x, y, L, -0.1, 0.9)


def car(g, x, y, s, col=0xC8404A, col2=0x8A2434):
    with g.at(x, y, s):
        g.shape(curve([(-330, -60), (-326, -150), (-230, -176), (-130, -290), (90, -292), (200, -178), (316, -150), (336, -60), (300, -36), (-300, -36)]), col, 8, col2, (-10, -26))
        g.shape(curve([(-176, -180), (-108, -262), (-24, -266), (-24, -180)]), 0xA8D8F0, 6, 0x6AA0C4, (-8, -8))
        g.shape(curve([(4, -180), (4, -266), (76, -262), (148, -180)]), 0xA8D8F0, 6, 0x6AA0C4, (-8, -8))
        g.line([(-10, -170), (-10, -50)], 5, INK)
        g.line([(18, -146), (54, -146)], 9, INK)
        g.shape(oval(308, -122, 20, 18), 0xFFF0B0, 5)
        for wx in (-196, 196):
            g.shape(oval(wx, -38, 66, 66), 0x22202E, 7)
            g.shape(oval(wx, -38, 32, 32), 0xC8CCD8, 5)


def cross(c, x, y, s, t):
    """A big red X that slams down at t = 0."""
    if t <= 0:
        return
    k = lerp(2.2, 1.0, ease(t, 0, 0.12)) * s
    c.save()
    c.translate(x, y)
    c.rotate(-6)
    c.scale(k, k)
    for w, col in ((74, INK), (52, 0xF0343E)):
        c.drawLine(-190, -190, 190, 190, paint(col, w))
        c.drawLine(190, -190, -190, 190, paint(col, w))
    c.restore()


def rain(c, t, n=150, seed=4, a=0.4):
    r = np.random.default_rng(seed)
    for _ in range(n):
        z = r.uniform(0.4, 1)
        x, y = r.uniform(-60, W + 100), (r.uniform(0, H) + t * 1900 * z) % (H + 160) - 80
        c.drawLine(x, y, x - 9 * z, y + 74 * z, paint(0xC8D8F4, 4 * z, a * z))


def flowers(g, x, y, s):
    with g.at(x, y, s):
        for k, (dx, dy, col) in enumerate(((-58, -150, 0xF2E8F0), (-14, -186, 0xE8586A), (40, -160, 0xF2B230), (70, -116, 0xF2E8F0), (4, -128, 0xE88AB0), (-40, -104, 0xE8586A))):
            g.line([(0, 0), (dx, dy)], 7, 0x3A7A4A, 3)
        for dx, dy, col in ((-58, -150, 0xF2E8F0), (-14, -186, 0xE8586A), (40, -160, 0xF2B230), (70, -116, 0xF2E8F0), (4, -128, 0xE88AB0), (-40, -104, 0xE8586A)):
            for q in range(5):
                g.shape(oval(dx + 17 * math.cos(q * 1.257), dy + 17 * math.sin(q * 1.257), 14, 14), col, 3)
            g.shape(oval(dx, dy, 10, 10), 0xFFE08A, 3)
        g.shape(np.array([(-66, -96), (72, -92), (26, 40), (-20, 40)], float), 0xE4D8C4, 6, 0xB4A48E, (-12, 0))
        g.line([(-36, -10), (42, -10)], 13, 0xE8586A, 4)


# ------------------------------------------------------------------ places
def street(night=False):
    def draw(c):
        if night:
            down(c, 0x0C0F2C, 0x3A3266, -100, 900)
        else:
            down(c, 0x58B4EC, 0xE4F4F0, -100, 900)
            T.glow(c, 860, 180, 560, 0xFFF3B0, 0.9)
        r = np.random.default_rng(3)
        for _ in range(60 if night else 0):
            c.drawCircle(r.uniform(-200, 1280), r.uniform(-200, 560), r.uniform(1.2, 3.4), paint(0xFFF3DC, 0, r.uniform(0.3, 0.9)))
        g = G(c, 0, 1)
        for x, y, z in (() if night else ((180, 260, 1.0), (640, 380, 0.7), (1080, 330, 0.9))):
            g.shape(curve([(x - 130 * z, y), (x - 80 * z, y - 50 * z), (x, y - 74 * z), (x + 70 * z, y - 44 * z), (x + 140 * z, y), (x, y + 14 * z)]), 0xFFFFFF, 0)
        day = ((-60, 0xE8C9A0, 0xA8503C), (225, 0xD8909A, 0x6A4A6E), (520, 0xB8D0C0, 0x3E6E78), (815, 0xF0DCA8, 0xB8603C), (1110, 0xC0B4DC, 0x54487E))
        for k, (x, wall, roof) in enumerate(day):
            wall, roof = (mix(wall, 0x1C1840, 0.72), mix(roof, 0x14102E, 0.72)) if night else (wall, roof)
            h = 330 + 40 * (k % 2)
            D.house(g, x, 960, 250, h, wall, roof, 0x6A5A9A if night else 0xFFE8C0)
            for dx, dy in ((-62, 90), (62, 90), (-62, 210)):
                lit = night and (k + dx + dy) % 3 != 0
                g.shape(lines([(x + dx - 32, 960 - h + dy - 36), (x + dx + 32, 960 - h + dy - 36), (x + dx + 32, 960 - h + dy + 36), (x + dx - 32, 960 - h + dy + 36)]), (0xFFD27A if lit else 0x1A1838) if night else 0x8FD0EC, 5)
                if lit:
                    T.glow(c, x + dx, 960 - h + dy, 90, 0xFFB75A, 0.4)
            g.shape(lines([(x + 34, 850), (x + 92, 850), (x + 92, 960), (x + 34, 960)]), roof, 5)
        g.shape(lines([(-300, 955), (1400, 955), (1400, 1030), (-300, 1030)]), 0x4A4870 if night else 0xD8D0C8, 5)
        g.shape(lines([(-300, 1030), (1400, 1030), (1400, 1330), (-300, 1330)]), 0x201E3A if night else 0x6A6E80, 5)
        for x in range(-260, 1400, 230):
            g.shape(lines([(x, 1168), (x + 120, 1168), (x + 112, 1186), (x - 8, 1186)]), 0x8A86A8 if night else 0xF4F0E0, 0)
        g.shape(lines([(-300, 1330), (1400, 1330), (1400, 1362), (-300, 1362)]), 0x6A6890 if night else 0xF0EAE0, 5)
        g.shape(lines([(-300, 1362), (1400, 1362), (1400, 2300), (-300, 2300)]), 0x3A3860 if night else 0xC8C0BA, 0)
        for k in range(-6, 7):
            g.line([(540 + k * 170, 1362), (540 + k * 420, 2300)], 4, 0x2A2848 if night else 0xA8A09C)
        g.line([(-300, 1540), (1400, 1540)], 4, 0x2A2848 if night else 0xA8A09C)
    return draw


def doorstep(c):
    down(c, 0x3A2A54, 0x241A3A)
    g = G(c, 0, 1)
    r = np.random.default_rng(5)
    for row in range(32):                                         # bricks
        for k in range(-3, 13):
            g.shape(lines([(k * 110 + 55 * (row % 2) + 4, row * 46 - 120), (k * 110 + 55 * (row % 2) + 104, row * 46 - 120), (k * 110 + 55 * (row % 2) + 104, row * 46 - 82), (k * 110 + 55 * (row % 2) + 4, row * 46 - 82)]), mix(0x6A3E52, 0x4A2C48, r.uniform(0, 1)), 0)
    g.shape(lines([(60, 280), (560, 280), (560, 1500), (60, 1500)]), 0xE4DCE0, 7, 0xA8A0B8, (-14, 0))
    g.shape(lines([(100, 320), (520, 320), (520, 1500), (100, 1500)]), 0x2F7A72, 7, 0x1E5450, (-16, 0))
    for x in (140, 330):
        g.shape(lines([(x, 370), (x + 150, 370), (x + 150, 640), (x, 640)]), 0xFFD890, 6)
        g.shape(lines([(x, 760), (x + 150, 760), (x + 150, 1300), (x, 1300)]), 0x286860, 5)
    g.shape(oval(484, 860, 18, 18), 0xE9C46A, 5)
    words(c, "27", 310, 700, 60, 0xE9C46A)
    g.line([(700, 330), (700, 390)], 10, 0x1A1230)
    g.shape(lines([(664, 390), (736, 390), (722, 480), (678, 480)]), 0xFFE6A8, 6)
    g.shape(lines([(-300, 1500), (1400, 1500), (1400, 2300), (-300, 2300)]), 0x4A4468, 6)


def park(c):
    down(c, 0x6A3A7A, 0xFFB86A, -100, 1000)
    T.glow(c, 560, 840, 760, 0xFFE0A0, 1.0)
    c.drawCircle(560, 840, 120, paint(0xFFF4D0))
    g = G(c, 0, 1)
    g.shape(curve([(-300, 940), (100, 860), (460, 920), (820, 850), (1400, 930), (1400, 1300), (-300, 1300)]), 0x7A4A72, 0)
    for x, s in ((60, 1.2), (1010, 1.4)):
        g.line([(x, 1200), (x, 760)], 40 * s, 0x3A2444)
        for dx, dy, q in ((0, 0, 200), (-120, 80, 140), (120, 70, 150)):
            g.shape(oval(x + dx, 640 + dy, q * s, q * 0.8 * s), 0x4E2E5E, 0, 0x3A2250, (-30, -30))
    g.shape(curve([(-300, 1130), (540, 1090), (1400, 1130), (1400, 2300), (-300, 2300)]), 0x5E4A5A, 0, 0x4A3650, (0, -500))


def steps(c):
    down(c, 0xCFE2EA, 0xA8C0CC)
    g = G(c, 0, 1)
    for x in (30, 940):
        g.shape(lines([(x - 80, -200), (x + 110, -200), (x + 110, 900), (x - 80, 900)]), 0xE8E0D4, 6, 0xB8AEA4, (-26, 0))
    for k in range(9):
        y, w = 460 + 104 * k, 340 + 48 * k
        g.shape(lines([(540 - w, y), (540 + w, y), (540 + w + 10, y + 40), (540 - w - 10, y + 40)]), 0xF0EAE0, 5)
        g.shape(lines([(540 - w - 10, y + 40), (540 + w + 10, y + 40), (540 + w + 10, y + 104), (540 - w - 10, y + 104)]), 0xB8B0AC, 5)
    g.shape(lines([(-300, 1396), (1400, 1396), (1400, 2300), (-300, 2300)]), 0xC8C0BA, 6)


def bench(g, y=1130):
    for k in range(3):
        g.shape(lines([(-100, y + 78 * k), (1180, y + 78 * k), (1180, y + 58 + 78 * k), (-100, y + 58 + 78 * k)]), 0x8A5A44, 6, 0x5E3A34, (0, -14))


# ------------------------------------------------------------------ the video
class Film(D.Film):
    SCRIPT = [
        ("town", "In this town, when you fall in love, a clock appears above your head.", 0.45),
        ("rule", "It counts down to the second you lose each other.", 0.65),
        ("grand", "My grandparents got sixty-one years.", 0.45),
        ("mum", "My mum and dad got nine.", 0.75),
        ("maya", "And last night, I fell for Maya.", 0.75),
        ("mine", "My clock said twenty-four hours.", 0.95),
        ("hide", "So I hid it under an umbrella. I had one day to keep her alive.", 0.55),
        ("no", "No cars. No stairs. I even cut her grapes in half.", 0.65),
        ("weird", "She said it was the weirdest date of her life.", 0.45),
        ("best", "And the best.", 0.75),
        ("minute", "With one minute left, I got her to her front door. Safe.", 1.15),
        ("back", "Then a clock appeared above her head. She loved me back.", 0.65),
        ("ten", "It said ten seconds.", 0.75),
        ("step", "I was so happy, I took a step back.", 5.2),
        ("scared", "All day, I was so scared of losing her.", 0.85),
        ("end", "I never thought she'd be the one losing me.", 3.6),
    ]
    SHOTS = [("town", "all_over_town"), ("town:clock-0.35", "couple"), ("rule-0.1", "counting"), ("rule:lose-0.3", "lose"), ("grand-0.2", "grandparents"), ("mum-0.2", "parents"),
             ("maya-0.25", "maya"), ("mine-0.25", "mine"), ("hide-0.25", "hide"), ("hide:one-0.35", "hazards"), ("no-0.15", "no_cars"), ("no:stairs-0.35", "no_stairs"), ("no:even-0.3", "grapes"),
             ("weird-0.25", "weird"), ("best-0.2", "best"), ("minute-0.25", "one_minute"), ("minute:got-0.35", "door"), ("back-0.25", "her_clock"), ("back:loved-0.3", "loved"), ("ten-0.25", "ten_seconds"),
             ("step-0.3", "step"), ("step:back+0.75", "her_face"), ("step:back+2.1", "lights"), ("step:back+3.1", "last_second"), ("scared-0.45", "empty_road"), ("end-0.2", "ghost")]
    SCENES = [("town", 0, "all_over_town")]
    THUMB = ("mine:hours+0.35", "FALL IN LOVE", "LOSE THEM")
    poster = False                                                # True moves the picture down, under the thumbnail's top words

    def __init__(self):
        K.Maths.__init__(self)
        begin = [0.0] + [self.when(a) for a, _ in self.SHOTS[1:]]
        assert begin == sorted(begin)
        self.cuts = [(a, b, f) for a, b, (_, f) in zip(begin, begin[1:] + [self.dur], self.SHOTS)]
        self.ten = self.at("ten", "ten")
        self.zero = self.ten + 7.0                                # ten seconds, played a little fast
        self.black = self.dur - 0.5

    def thumbnail(self, out):
        self.poster = True
        super().thumbnail(out)

    def left(self):
        """Seconds on the clock in the last scenes."""
        return 10 * (1 - (self.now - self.ten) / (self.zero - self.ten))

    def over(self, c, x, y, s, big, col=GOLD, on=1.0, sub="", full=1.0, a=1.0):
        """A love clock bobbing over somebody."""
        clock(c, x, y + 7 * math.sin(self.now * 1.8 + x), s, big, col, self.now, on, sub, full, a, tick(self.now))

    def theo(self, c, x, y, s, tint=0xFFFFFF, rim=None, side=-1, **k):
        self.who(c, "theo", x, y, s, k.pop("wear", THEO), tint, rim, side, **k)

    def maya_(self, c, x, y, s, tint=0xFFFFFF, rim=None, side=1, **k):
        self.who(c, "maya", x, y, s, k.pop("wear", MAYA), tint, rim, side, **k)

    # ---- the rule
    def all_over_town(self, c, u, t):
        """Starts right on a ticking clock, and falls back to a whole town of them."""
        z = lerp(3.4, 1.06, ease(t, 0.05, 1.5))
        with self.cam(c, 540, lerp(700, 900, ease(t, 0.05, 1.5)), z, 1.5):
            place(c, "town", D.town)
            G_ = G(c, 0, 0)
            for x, y in D.WINDOWS:
                s = 26 if y > 1150 else 20
                G_.shape(lines([(x - s, y - s * 1.2), (x + s, y - s * 1.2), (x + s, y + s * 1.2), (x - s, y + s * 1.2)]), 0xFFD27A, 5)
            D.bell(G(c, self.now, 1), 540, 712, 1.0, 0.1 * math.sin(self.now * 3))
            for k, (x, y, s, big, sub, col) in enumerate(((160, 960, 0.62, "31", "YEARS", GOLD), (905, 900, 0.62, "8", "YEARS", GOLD), (330, 760, 0.42, "54", "YEARS", GOLD), (770, 690, 0.42, "3", "DAYS", RED),
                                                            (130, 640, 0.34, "12", "YEARS", GOLD), (950, 610, 0.34, "70", "YEARS", GOLD), (330, 1190, 0.66, "2", "YEARS", GOLD), (740, 1170, 0.66, "46", "YEARS", GOLD))):
                self.over(c, x, y - 60 * ease(t, 0.1 * k, 1.6) + 60, s, big, col, spring(t - 0.12 - 0.07 * k, 20, 7), sub)
            self.over(c, 540, 700, 0.9, "61", GOLD, 1.0, "YEARS")

    def couple(self, c, u, t):
        """Two people look at each other, and up they come."""
        q = self.since("town", "appears")
        with self.cam(c, 540, 860, lerp(1.0, 1.08, u)):
            place(c, "town_blur", D.town, 7, 0, 150, 1.55)
            on = spring(q + 0.1, 20, 7)
            for n, x, sx, wear in (("raj", 292, 1, T.top(0x5A6A4A, 0x3A4A34)), ("ana", 790, -1, T.top(0xB0553F, 0x7A382C))):
                up = ease(q, 0.15, 0.2)
                self.who(c, n, x, 860, 0.98, wear, 0xF2D2D0, GOLD if on > 0.3 else 0xFFA066, sx * -1, 0.6, seed=x, mood="smile", gaze=(sx * 0.8 * (1 - up), -0.9 * up), turn=0.7 * sx, blush=0.9, worry=0.3, tilt=0.05 * sx)
                self.over(c, x, 430, 0.95, "5", GOLD, on, "YEARS")

    def counting(self, c, u, t):
        """Years pour away."""
        with self.cam(c, 540, 860, lerp(1.0, 1.25, u), 4):
            place(c, "town_blur3", D.town, 14, 0, 150, 1.7)
            shade(c, 0x0A0716, 0.45)
            n = 5 * (1 - ease(u, 0.02, 1.0)) * 365
            big, sub = (str(int(n // 365)), "YEARS") if n >= 730 else (str(max(1, int(n))), "DAYS")
            clock(c, 540, 800, 2.5, big, mix(GOLD, RED, u ** 2), self.now * 9, 1, sub, 1 - 0.97 * u, 1, tick(self.now * 4))

    def lose(self, c, u, t):
        """And then there is one of them."""
        q = self.since("rule", "lose")
        gone = ease(q, 0.05, 0.45)
        with self.cam(c, 540, 860, lerp(1.04, 1.12, u)):
            place(c, "town_blur", D.town, 7, 0, 150, 1.55)
            shade(c, 0x0A0820, 0.45 * gone)
            c.saveLayerAlpha(None, int(255 * (1 - gone)))
            self.who(c, "raj", 292, 860 - 30 * gone, 0.98, T.top(0x5A6A4A, 0x3A4A34), 0xF2D2D0, GOLD, -1, 0.6, seed=1, mood="smile", gaze=(0.8, 0), turn=0.7, worry=0.4)
            c.restore()
            self.who(c, "ana", 790, 860, 0.98, T.top(0xB0553F, 0x7A382C), mix(0xF2D2D0, 0x9A98C8, gone), mix(0xFFA066, 0x7F8BE0, gone), 1, 0.6, seed=2, mood="smile" if gone < 0.5 else "sad", gaze=(-0.8, 0.1), turn=-0.7, worry=lerp(0.3, 1.1, gone))
            for x in (292, 790):
                self.over(c, x, 430, 0.95, "0" if gone > 0.4 else "1", mix(RED, GREY, gone), 1, "SECONDS" if gone > 0.4 else "SECOND", 0.02 * (1 - gone), 1 if x > 500 else 1 - gone)

    def grandparents(self, c, u, t):
        with self.cam(c, 540, 860, lerp(1.0, 1.08, u)):
            place(c, "nan_room", D.nan_room, 3)
            self.who(c, "grandad", 318, 870, 0.98, T.top(0x6A8A5A, 0x486440, "coat"), 0xFFEBD0, GOLD, -1, 0.35, seed=1, mood="smile", gaze=(0.8, 0), turn=0.6, worry=0.2, tilt=0.09)
            self.who(c, "nan", 752, 890, 0.98, T.top(0x9A6A9A, 0x6E466E), 0xFFEBD0, GOLD, 1, 0.35, seed=3, mood="smile", gaze=(-0.8, 0), turn=-0.6, worry=0.2, tilt=-0.10, blush=0.6)
            for x in (300, 780):
                self.over(c, x, 440, 0.95, "61", GOLD, spring(t - 0.05, 20, 8), "YEARS")

    def parents(self, c, u, t):
        """Nine years go by, and the other chair is empty."""
        q = self.since("mum", "nine")
        gone = ease(q, 0.1, 0.5)
        n = max(0, 9 - int(9 * ease(q, -0.25, 0.7) + 0.01))
        with self.cam(c, 540, 860, lerp(1.0, 1.08, u)):
            place(c, "kitchen", D.kitchen, 2)
            shade(c, 0x0A0820, 0.35 * gone)
            c.saveLayerAlpha(None, int(255 * (1 - gone)))
            self.who(c, "dad", 760, 860, 1.0, T.top(0x4A5A7A, 0x323E58), 0xFFE4C8, 0xFFC27A, 1, 0.4, seed=2, mood="flat", gaze=(0.7, 0.2), turn=0.5, worry=0.7)
            c.restore()
            self.who(c, "mum", 300, 870, 1.0, T.top(0x7A4A6A, 0x54304A), mix(0xFFE4C8, 0x9A98C8, gone), mix(0xFFC27A, 0x7F8BE0, gone), -1, 0.4, seed=1, mood="flat" if gone < 0.5 else "sad", gaze=(0.7, lerp(0, 0.4, gone)), turn=0.5, worry=lerp(0.6, 1.1, gone))
            for x in (300, 760):
                self.over(c, x, 430, 0.95, str(n), mix(GOLD, GREY, gone), 1, "YEARS", n / 9, 1 if x < 500 else 1 - gone)

    # ---- last night
    def night_bench(self, c, z=1.35):
        place(c, "town_blur2", D.town, 12, 0, 60, 1.5)
        shade(c, 0x100C2E, 0.35)
        r = np.random.default_rng(6)
        for k in range(16):
            T.glow(c, r.uniform(0, W), r.uniform(150, 1000), r.uniform(20, 56), GOLD, 0.35 + 0.2 * math.sin(self.now * 2 + k))
        bench(G(c, 0, 1))

    def maya(self, c, u, t):
        """She laughs, and that is that."""
        q = ease(self.since("maya", "fell"), -0.2, 0.3)
        with self.cam(c, 540, 860, lerp(1.0, 1.14, ease(u, 0, 1))):
            self.night_bench(c)
            ti = 0.07 * math.sin(self.now * 9) * (1 - 0.6 * q) - 0.05
            self.maya_(c, 540, 850, 1.3, 0xFFE2DC, GOLD, -1, seed=1, mood="smile", shut=q < 0.5, gaze=(-0.2, 0), blush=0.9, worry=0.25, tilt=ti, turn=-0.15,
                       hands=lambda g, L: laugh(g, ti, 0.75 + 0.25 * math.sin(self.now * 18)) if q < 0.5 else None)
        T.glow(c, 540, 700, 800, 0xFF9AB0, 0.28 * q)

    def mine(self, c, u, t):
        q = self.since("mine", "clock")
        big = hms(86400 - max(1, 4 * (self.since("mine", "hours") - 0.3)))
        red = ease(self.since("mine", "twenty-four"), 0, 0.3)
        col = mix(GOLD, RED, red)
        with self.cam(c, 540, 650 if self.poster else lerp(840, 760, u), lerp(1.0, 1.12, u), 3):
            self.night_bench(c)
            up = ease(q, 0.05, 0.15)
            self.theo(c, 540, 930, 1.22, mix(0xE8D0D8, 0xE8B4B8, red), mix(0xFFA066, col, up), -1, seed=2, mood="smile" if red < 0.5 else "part", gaze=(0, -1.0 * up), worry=lerp(0.4, 1.15, red), blush=0.7 * (1 - red), low=0)
            late = self.since("mine", "hours") > 0.55
            self.over(c, 540, 440, 1.38, big if late else "24", col, spring(q + 0.1, 20, 7), "" if late else "HOURS")

    # ---- the day
    def hide(self, c, u, t):
        """A lovely sunny day for an umbrella."""
        o = spring(self.since("hide", "umbrella") + 0.12, 16, 7)
        with self.cam(c, lerp(480, 540, u), 860, lerp(1.1, 1.0, u)):
            place(c, "street_day", street(), 4)
            if o < 0.6:
                self.over(c, 330, 440, 0.95, "16", RED, 1 - o, "HOURS")
            T.glow(c, 330, 330, 420, RED, 0.5 + 0.2 * tick(self.now))
            umbrella(G(c, self.now, 1), 498, 1290, 0.98, -0.16, o)
            m = ease(t, 0.9, 0.5)
            self.maya_(c, lerp(1300, 850, m), 900, 1.0, 0xFFF6E8, 0xFFF3B0, 1, seed=3, dim=0.3, mood="flat", gaze=(-0.6, -0.8), turn=-0.6, worry=0.35, tilt=0.07)
            self.theo(c, 335, 870, 1.0, 0xFFE8DC, 0xFFF3B0, -1, dim=0.3, seed=1, mood="forced", gaze=(0.9 * m, -0.6 * (1 - m)), worry=1.0, turn=0.4 * m, hands=lambda g, L: grip(g, L))

    def hazards(self, c, u, t):
        """What he sees when he looks at her: everything that could go wrong."""
        with self.cam(c, lerp(500, 560, u), 880, 1.04):
            place(c, "street_day", street(), 2)
            g = G(c, self.now, 1)
            with g.at(195, 520 + 6 * math.sin(self.now * 8), 1.0, rot=0.22 + 0.05 * math.sin(self.now * 8)):    # a flower pot about to go
                g.shape(np.array([(-52, -40), (52, -40), (38, 50), (-38, 50)], float), 0xC8683A, 6, 0x8E4424, (-10, 0))
                g.shape(lines([(-60, -58), (60, -58), (60, -34), (-60, -34)]), 0xC8683A, 6)
                g.line([(0, -58), (0, -120)], 8, 0x3A7A4A, 3)
                g.shape(oval(0, -134, 26, 26), 0xF2B230, 5)
            g.line([(90, 586), (300, 586)], 16, 0xE4DCD0, 5)
            bx, by = 860 + 40 * math.sin(self.now * 7), 600 + 30 * math.cos(self.now * 9)    # a bee
            for q in (-1, 1):
                g.shape(oval(bx + 12 * q, by - 34, 16, 26, rot=0.4 * q), 0xE8F4FF, 4)
            g.shape(oval(bx, by, 40, 28), 0xF2C230, 6, inside=lambda: [g.line([(bx + k, by - 40), (bx + k, by + 40)], 11, INK) for k in (-12, 14)])
            car(g, lerp(1500, 960, ease(u, 0, 0.55)), 1130, 0.62, 0x5A7AC8, 0x38508E)
            self.maya_(c, 540, 860 + 12 * abs(math.sin(self.now * 6)), 1.0, 0xFFF6E8, 0xFFF3B0, 1, seed=3, dim=0.3, mood="smile", gaze=(0.3, -0.2), worry=0.1, tilt=0.06 * math.sin(self.now * 6))
            with g.at(250, 1290, 1.0):                            # a banana skin
                for r in (-1.0, 0.0, 1.0):
                    with g.at(0, 0, rot=r):
                        g.shape(curve([(-16, -20), (16, -20), (22, 30), (4, 84), (-14, 40)]), 0xF6D84A, 6, 0xC8A424, (-5, 0))
            for k, (x, y, r) in enumerate(((195, 500, 128), (bx, by, 96), (250, 1310, 122), (905, 1060, 170))):
                q = t - 0.12 - 0.22 * k
                if q > 0:
                    r *= lerp(1.8, 1.0, ease(q, 0, 0.16))
                    for a in range(4):
                        for w, col in ((22, INK), (12, 0xFF3A44)):
                            c.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), a * 90 + 14 + 30 * self.now, 62, False, paint(col, w))
                    words(c, "!", x + r * 0.95, y - r * 0.85, 92, INK)
                    words(c, "!", x + r * 0.95, y - r * 0.85, 78, 0xFF3A44)

    def no_cars(self, c, u, t):
        with self.cam(c, 540, 900, lerp(1.0, 1.05, u), 2 + 6 * math.exp(-8 * max(0, self.since("no", "cars") - 0.1))):
            place(c, "street_day", street(), 2)
            car(G(c, self.now, 1.5), 540, 1290, 1.42)
            self.theo(c, 850, 830, 0.86, 0xFFE8DC, 0xFFF3B0, -1, dim=0.3, seed=1, mood="flat", gaze=(-0.8, 0.5), worry=0.9, turn=-0.5, low=1)
            cross(c, 480, 1070, 1.25, self.since("no", "cars") - 0.05)

    def no_stairs(self, c, u, t):
        with self.cam(c, 540, 900, lerp(1.0, 1.05, u), 2 + 6 * math.exp(-8 * max(0, self.since("no", "stairs") - 0.1))):
            place(c, "steps", steps, 2)
            cross(c, 540, 700, 1.5, self.since("no", "stairs") - 0.05)
            self.maya_(c, 235, 1060, 0.86, 0xFFF6E8, None, 1, dim=0.3, seed=3, mood="flat", gaze=(0.9, 0), worry=0.2, turn=0.6, tilt=-0.05)
            self.theo(c, 850, 1040, 0.88, 0xFFE8DC, None, -1, dim=0.3, seed=1, mood="flat", gaze=(-0.4, -0.3), worry=0.3, low=1.2, turn=-0.4)

    def grapes(self, c, u, t):
        """This is a serious business."""
        with self.cam(c, 540, 900, lerp(1.0, 1.1, u)):
            place(c, "garden", D.garden, 5)

            def knife(g, L):
                y = 520 + 26 * abs(math.sin(self.now * 6))
                g.line(curve([(-150, 380), (-222, 520), (-150, 640), (-70, y)], False), 74, 0x284A64, E)
                with g.at(-80, y, rot=-0.9):
                    g.shape(curve([(-12, 0), (12, 0), (16, -120), (0, -160), (-12, -120)]), 0xE8ECF4, 5, 0xA8B0C4, (-6, 0))
                T.fist(g, -66, y + 10, L, -0.3, 0.86)
            self.maya_(c, 285, 850, 1.0, 0xFFF6E8, 0xFFF3B0, 1, seed=3, dim=0.3, mood="flat", gaze=(0.8, 0.5), worry=0.1, turn=0.6, low=-0.4, tilt=0.06)
            self.theo(c, 770, 850, 1.02, 0xFFE8DC, 0xFFF3B0, -1, seed=1.6, dim=0.3, hands=knife, mood="flat", gaze=(-0.6, 0.95), worry=0.2, low=1.5, turn=-0.4, tilt=-0.07)
            g = G(c, 0, 1)
            g.shape(lines([(-200, 1300), (1300, 1300), (1300, 2300), (-200, 2300)]), 0xF4EEE4, 7, 0xC8B8B0, (0, -900))
            for x in range(-160, 1300, 120):
                c.drawRect(skia.Rect.MakeXYWH(x, 1306, 56, 900), paint(0x4A8AC8, 0, 0.3))
            g.shape(oval(500, 1296, 300, 62), 0xFFFFFF, 7, 0xB4B6CC, (0, -12))
            for k in range(11):
                x, y = 300 + 40 * k, 1276 + 18 * (k % 2)
                g.shape(oval(x, y, 30, 24), 0x8AC24A, 5, 0x5E9430, (-6, -6))
                g.shape(oval(x, y - 6, 22, 12), 0xD8F0A0, 0)
                g.shape(oval(x, y - 6, 4, 6), 0x7A5A38, 0)

    def weird(self, c, u, t):
        with self.cam(c, 540, 860, lerp(1.0, 1.06, u)):
            place(c, "park", park, 3)
            T.glow(c, 780, 330, 420, RED, 0.45 + 0.2 * tick(self.now))
            umbrella(G(c, self.now, 1), 940, 1300, 0.98, -0.16)
            bench(G(c, 0, 1), 1180)
            self.maya_(c, 280, 870, 1.02, 0xF6D0C4, 0xFFC070, 1, seed=3, hat=helmet, hands=lambda g, L: armbands(g, L), mood="flat", gaze=(0.0, 0.0), worry=0.15, low=-0.3, open_=0.78)
            self.theo(c, 780, 880, 1.0, 0xEEC4BC, 0xFFC070, -1, seed=1, mood="forced", gaze=(-0.8, 0), worry=1.0, turn=-0.4, hands=lambda g, L: grip(g, L))

    def best(self, c, u, t):
        with self.cam(c, 540, 860, lerp(1.0, 1.1, ease(u, 0, 1))):
            place(c, "park2", park, 9, 0, 0, 1.25)
            q = ease(t, 0.15, 0.3)
            self.maya_(c, 540, 870, 1.38, 0xFFDCCC, 0xFFD080, 1, seed=1.5, hat=helmet, hands=lambda g, L: armbands(g, L), mood="smile", gaze=(lerp(0.9, 0.0, q), 0), blush=1.0, worry=0.35, turn=lerp(0.5, 0.05, q), tilt=0.06 * q)
        T.glow(c, 860, 500, 800, GOLD, 0.25)

    # ---- the door
    def one_minute(self, c, u, t):
        with self.cam(c, 540, 820, lerp(1.0, 1.12, u), 6):
            place(c, "street_night", street(True), 6, 260 * u, 0, 1.15)
            b = 16 * abs(math.sin(self.now * 10))
            self.theo(c, 540, 930 - b, 1.2, 0xC4B4DC, RED, -1, seed=2, mood="wince", gaze=(0.7, 0), worry=1.2, turn=0.4, tilt=0.04 * math.sin(self.now * 10))
            self.over(c, 540, 445 - b, 1.36, str(math.ceil(60 - t)), RED, 1, "SECONDS", 1 - t / 60)

    def door(self, c, u, t):
        safe = self.since("minute", "safe")
        with self.cam(c, 540, 860, lerp(1.0, 1.06, u)):
            place(c, "doorstep", doorstep, 2)
            T.glow(c, 700, 430, 640, 0xFFD890, 0.6)
            self.maya_(c, 310, 880, 1.02, 0xF4D8D0, 0xFFD890, 1, seed=1, mood="smile", gaze=(0.7, 0), turn=0.5, worry=0.3, blush=0.5)
            q = ease(safe, 0.0, 0.3)
            self.theo(c, 780, 850 + 22 * q, 1.02, 0xE4C4D0, 0xFFD890, -1, seed=2.4, mood="smile" if q > 0.5 else "flat", shut=0.1 < safe < 0.75, gaze=(-0.7, 0), turn=-0.4, worry=lerp(1.1, 0.5, q))
            self.over(c, 790, 420, 0.98, str(math.ceil(30 - 4 * t)), RED, 1, "SECONDS", 0.4 - 0.05 * t)

    def her_clock(self, c, u, t):
        q = self.since("back", "appeared")
        up = ease(q, 0.1, 0.2)
        with self.cam(c, 540, lerp(860, 800, u), lerp(1.0, 1.08, u)):
            place(c, "doorstep2", doorstep, 8, 0, 0, 1.2)
            T.glow(c, 800, 430, 640, 0xFFD890, 0.5)
            self.maya_(c, 540, 920, 1.24, 0xF6DCD4, GOLD, 1, seed=1.2, mood="smile" if up < 0.5 else "part", gaze=(0.5 * (1 - up), -1.0 * up), worry=lerp(0.3, 0.7, up), turn=0.3 * (1 - up), blush=0.9)
            self.over(c, 540, 420, 1.3, "", GOLD, spring(q + 0.08, 20, 7))

    def loved(self, c, u, t):
        with self.cam(c, 540, 860, lerp(1.0, 1.1, u)):
            place(c, "street_night2", street(True), 7, 0, 0, 1.15)
            q = ease(self.since("back", "loved"), 0.0, 0.25)
            self.theo(c, 540, 900, 1.3, 0xFFDCD0, GOLD, -1, seed=1.7, mood="smile" if q > 0.4 else "part", gaze=(-0.2, -0.35 * (1 - q)), worry=0.75, blush=q)
            r = np.random.default_rng(7)
            for k in range(14):                                   # gold sparks from her clock
                p = (self.now * 0.35 + k / 14) % 1
                x, y = r.uniform(60, 1020), 1500 - 1500 * p
                T.glow(c, x + 30 * math.sin(self.now * 2 + k), y, 34, GOLD, 0.8 * math.sin(PI * p))
        T.glow(c, 60, 600, 700, GOLD, 0.4)

    def ten_seconds(self, c, u, t):
        """Nobody but us is reading it."""
        q = ease(self.since("ten", "ten"), -0.1, 0.12)
        n = min(10, max(0, math.ceil(self.left())))
        with self.cam(c, 540, lerp(860, 800, q), lerp(1.0, 1.15, ease(t, 0.1, 1.2)), 3):
            place(c, "doorstep2", doorstep, 8, 0, 0, 1.2)
            self.maya_(c, 540, 980, 1.2, mix(0xF6DCD4, 0xE8A8B0, q), mix(GOLD, RED, q), 1, seed=1.2, mood="smile", gaze=(0.3, 0), worry=0.4, blush=0.9)
            self.over(c, 540, 490, 1.4, str(n), mix(GOLD, RED, q), 1, "SECONDS", n / 60)

    def step(self, c, u, t):
        """One step, off the kerb."""
        b = ease(self.since("step", "took"), 0.0, 1.0)
        n = str(max(0, math.ceil(self.left())))
        with self.cam(c, 540, lerp(880, 930, b), lerp(1.0, 1.06, u)):
            place(c, "street_night", street(True), 1)
            s = lerp(1.18, 0.6, b)
            y = lerp(900, 720, b) - 14 * math.sin(PI * min(1, 2 * b % 1.0001))
            foot = y + 965 * s
            c.drawOval(skia.Rect.MakeXYWH(540 - 230 * s, foot - 26 * s, 460 * s, 60 * s), paint(0x0A0818, 0, 0.55))

            def legs(k):
                g = G(k, self.now, 1)
                with g.at(540, y, s):
                    for sx in (-1, 1):
                        g.shape(lines([(sx * 16, 560), (sx * 128, 560), (sx * 112, 920), (sx * 30, 920)]), 0x2A3048, E, 0x1A1E32, (-12, 0))
                        g.shape(curve([(sx * 22, 905), (sx * 110, 905), (sx * 142, 950), (sx * 120, 972), (sx * 20, 972)]), 0xD8D4E0, E, 0x9A96AC, (-6, -6))
            T.lit(c, legs, 0xE8D0DC, GOLD, -1, 7)
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(-300, -300, 1400, y + 640 * s))
            self.theo(c, 540, y, s, 0xE8D0DC, GOLD, -1, seed=1.7, dim=0.2, mood="smile", gaze=(-0.1, 0.05), worry=0.7, blush=1, shut=0.0 < self.since("step", "happy") < 0.5, hands=lambda g, L: laugh(g, 0, 0.7))
            c.restore()
            G(c, 0, 0).line([(540 - 214 * s, y + 640 * s), (540 + 214 * s, y + 640 * s)], 7 * s + 2)
            self.over(c, 540, y - 445 * s, 1.15 * s, n, RED, 1, "SECONDS", max(0, self.left()) / 60)
            T.glow(c, 1080, 1100, 900, 0xFFF4D8, 0.35 * ease(b, 0.7, 0.3))

    def her_face(self, c, u, t):
        """Her smile goes, and the light on her face gets brighter."""
        q = ease(u, 0.35, 0.3)
        with self.cam(c, 540, 860, lerp(1.0, 1.16, ease(u, 0, 1)), 2 + 5 * q):
            place(c, "doorstep2", doorstep, 8, 0, 0, 1.2)
            shade(c, 0xFFF4D8, 0.22 * u)
            self.maya_(c, 540, 870, 1.36, mix(0xF6DCD4, 0xFFF8F0, u), mix(GOLD, 0xFFFFFF, u), 1, seed=2.2, mood="smile" if q < 0.4 else "part", gaze=(0.95 * q, 0), worry=lerp(0.3, 1.3, q), open_=lerp(1, 1.25, q), turn=0.45 * q, blush=0.8 * (1 - q))
        T.glow(c, 1100, 850, 1000, 0xFFF4D8, 0.7 * u)

    def lights(self, c, u, t):
        with self.cam(c, 540, 860, lerp(1.1, 1.22, u), 5):
            place(c, "street_night2", street(True), 7, 0, 0, 1.15)
            q = ease(t, 0.18, 0.14)
            for y in (700, 960):
                T.glow(c, 1080, y, lerp(300, 1100, u), 0xFFF8E4, 0.95)
            self.theo(c, 480, 880, 1.3, mix(0xE8D0DC, 0xFFFFFF, u), 0xFFFFFF, 1, wide=lerp(8, 26, u), seed=1.7, dim=0.3, mood="smile" if q < 0.5 else "part", gaze=(0.95 * q, 0), turn=0.6 * q, worry=lerp(0.6, 1.0, q), open_=lerp(1, 1.2, q))
        shade(c, 0xFFF8E8, 0.45 * u * u)

    def last_second(self, c, u, t):
        """The clock, by itself."""
        if self.now >= self.zero:
            shade(c, 0x000000, 1)
            return
        with self.cam(c, 540, 860, lerp(1.0, 1.35, u), 8):
            shade(c, 0x140810, 1)
            T.glow(c, 540, 800, 900, 0xFFF4E0, 0.3 + 0.5 * u)
            clock(c, 540, 800, 2.5, str(math.ceil(self.left())), RED, self.now * 1.43, 1, "SECOND" if self.left() <= 1 else "SECONDS", max(0, self.left()) / 60, 1, tick((self.now - self.ten) * 10 / 7))

    # ---- after
    def empty_road(self, c, u, t):
        """Rain, his umbrella, and flowers by the lamp post."""
        with self.cam(c, lerp(500, 580, u), 960, lerp(1.08, 1.16, u)):
            place(c, "street_night", street(True), 1)
            shade(c, 0x2A3450, 0.4)
            g = G(c, 0, 1)
            g.line([(850, 1480), (850, 120)], 24, 0x1A1630, 5)
            g.line(curve([(850, 140), (840, 70), (760, 60), (720, 84)], False), 18, 0x1A1630, 5)
            g.shape(curve([(670, 110), (690, 78), (750, 78), (770, 110)]), 0xFFE6A8, 6)
            T.beam(c, 720, 100, 420, 1060, 1500, 0xFFE3B0, 0.4)
            T.glow(c, 720, 110, 260, 0xFFD890, 0.8)
            c.drawOval(skia.Rect.MakeXYWH(170, 1200, 560, 60), paint(0x0A0818, 0, 0.5))
            umbrella(g, 800, 985, 0.62, -1.95 + 0.05 * math.sin(self.now * 1.4))
            flowers(g, 800, 1378, 1.0)
            flowers(g, 915, 1388, 0.82)
        rain(c, self.now)

    def ghost(self, c, u, t):
        """She is under his umbrella. He never left."""
        q = ease(self.since("end", "one"), -0.1, 0.9)
        with self.cam(c, lerp(400, 560, ease(u, 0.0, 0.55)), 860, lerp(1.22, 1.0, ease(u, 0.0, 0.55))):
            place(c, "street_night", street(True), 5)
            shade(c, 0x2A3450, 0.4)
            T.glow(c, 540, 300, 800, 0xAFC4F4, 0.25)
            umbrella(G(c, self.now, 1), 498, 1300, 0.98, -0.16)
            look = ease(t, self.E["end"] - self.S["end"] + 1.35, 0.5)

            def hand(g, L):
                g.line(curve([(140, 390), (216, 530), (200, 590), (186, 500)], False), 70, 0xB4761E, E)
                T.fist(g, 180, 470, L, -0.1, 0.84)
                p = (self.now * 0.55) % 1
                with g.at(-66, 30 + 78 * p, 0.95):
                    g.shape(curve([(0, -16), (9, 4), (0, 13), (-9, 4)]), 0xCFE8FF, 3)
            self.maya_(c, 335, 880, 1.02, 0xAEB4DC, 0xAFC4F4, -1, wear=T.top(0xE8A83A, 0xB4761E, "coat"), seed=1.2, mood="sad", gaze=(0.8 * look, lerp(0.8, 0.0, look)), open_=lerp(0.75, 1, look), worry=1.15, turn=0.5 * look, tilt=lerp(0.07, 0, look), hands=hand)
            if q > 0:
                c.saveLayerAlpha(None, int(190 * q))
                self.theo(c, 790, 860 + 8 * math.sin(self.now * 1.2), 1.04, 0xA8D0FF, 0xE8F4FF, -1, seed=2, wide=13, dim=0.0, mood="sad", gaze=(-0.85, 0.05), worry=1.1, turn=-0.5)
                c.restore()
                T.glow(c, 790, 900, 520, 0x8FBCFF, 0.35 * q)
                clock(c, 800, 405, 0.95, "0", GREY, 0, 1, "SECONDS", 0, 0.85 * q)
        rain(c, self.now, 130)
        shade(c, 0x000000, ease(self.now, self.black, 0.35))

    # ------------------------------------------------------------------ sound
    def sounds(self, m):
        SR, S, EE = K.SR, self.S, self.E
        cut = {f: a for a, _, f in self.cuts}

        def pno(t, semi, g, secs=2.6):
            m.add(t, m.tone(220 * 2 ** (semi / 12), secs, 2.0, (1, 0.45, 0.2, 0.1, 0.05)), g, m.music)

        def chord(t, ch, n, g=0.017):
            u = np.arange(int(n * SR)) / SR
            pad = sum(np.sin(2 * PI * 110 * 2 ** (x / 12) * e * u + q) + 0.35 * np.sin(4 * PI * 110 * 2 ** (x / 12) * e * u) for q, x in enumerate(ch) for e in (0.997, 1.003))
            m.add(t, pad * np.minimum(1, u / 0.6) * np.minimum(1, (n - u) / 0.5), g, m.music)

        def tock(t, g=0.10, hi=True):
            m.add(t, m.tone(1900 if hi else 1450, 0.06, 90, (1, 0.6, 0.3)), g)
            m.add(t, m.noise(0.03, 1500, 6000), g * 0.6)

        def chime(t, g=0.10):                                     # a clock appears
            for k, x in enumerate((12, 19, 24, 28)):
                m.add(m.film.when(t) + 0.05 * k, m.tone(220 * 2 ** (x / 12), 1.6, 3, (1, 0, 0.25)), g)
        for k in range(2):
            chime(0.1 + 0.25 * k, 0.05)
        m.whoosh(0.05, 0.12)
        chime(self.at("town", "appears") - 0.1)
        for k in range(16):
            tock(cut["counting"] + 0.05 + 0.1 * k, 0.07, k % 2)
        m.thud(self.at("rule", "lose"), 0.4, 52)
        m.thud(self.at("mum", "nine") + 0.2, 0.35, 52)
        chime(self.at("mine", "clock") - 0.1)
        m.thud(self.at("mine", "twenty-four"), 0.45, 48)
        m.whoosh(self.at("hide", "umbrella") - 0.15, 0.22)
        m.sfx(self.at("hide", "umbrella") - 0.05, "cloth_1", 0.25)
        m.sfx(S["hide"] - 0.2, "bird_1", 0.10)
        for k in range(4):
            m.sfx(cut["hazards"] + 0.12 + 0.22 * k, "ui_error_0", 0.09)
        for w in ("cars", "stairs"):
            m.thud(self.at("no", w) + 0.13, 0.5, 75)
            m.sfx(self.at("no", w) + 0.10, "punch_light_1", 0.2)
        for k in range(3):
            m.sfx(cut["grapes"] + 0.3 + 0.52 * k, "wood_knock_1", 0.14)
        m.sfx(cut["weird"] + 0.1, "bird_2", 0.09)
        for k in range(7):
            m.sfx(cut["one_minute"] + 0.31 * k / 1.0, "step_concrete_%d" % (k % 5), 0.16)
        chime(self.at("back", "appeared") - 0.08, 0.12)
        # the clock ticks through his last night, and through the last ten seconds
        for k in range(4):
            tock(cut["mine"] + 0.6 + 0.5 * k, 0.10, k % 2)
        for k in range(10):
            tock(self.ten + 0.7 * k, 0.12 + 0.02 * k, k % 2)
            if k > 2:
                m.heart(self.ten + 0.7 * k + 0.1, 0.18 + 0.035 * k)
        a, b = self.at("step", "back"), self.zero                 # an engine gets closer; the horn; then nothing at all
        u = np.arange(int((b - a) * SR)) / SR
        w = u / u[-1]
        eng = np.tanh(3 * np.sin(2 * PI * 70 * (u + 0.05 * u * u) + 2 * np.sin(2 * PI * 35 * u))) + 0.7 * m.rng.normal(0, 1, len(u))
        m.add(a, eng * w ** 2.6 * np.minimum(1, (u[-1] - u) / 0.01), 0.16)
        u = np.arange(int((b - cut["lights"] - 0.1) * SR)) / SR
        horn = sum(np.tanh(2 * np.sin(2 * PI * f * u)) for f in (349, 440)) / 2
        m.add(cut["lights"] + 0.1, horn * np.minimum(1, u / 0.03) * np.minimum(1, (u[-1] - u) / 0.01) * (0.4 + 0.6 * u / u[-1]), 0.15)
        m.thud(self.zero + 0.02, 0.5, 40)
        n = self.dur - cut["empty_road"]                          # rain
        u = np.arange(int(n * SR)) / SR
        wet = np.convolve(m.rng.normal(0, 1, len(u)), np.ones(5) / 5, "same") - 0.5 * np.convolve(m.rng.normal(0, 1, len(u)), np.ones(60) / 60, "same")
        m.add(cut["empty_road"], wet * np.minimum(1, u / 0.5) * np.minimum(1, (n - u) / 0.4), 0.05)
        # music: warm piano for the love parts, plucky for the silly day, one held note for the end
        warm, sad = ((-12, 0, 4, 7), (-5, 2, 7, 11), (-3, 0, 4, 9), (-7, 0, 5, 9)), ((-3, 0, 4, 9), (-7, 0, 5, 9), (-12, 0, 4, 7), (-5, 2, 7, 11))
        for t0, t1, chs, bar in ((0.3, cut["lose"], warm, 2.0), (cut["lose"], cut["maya"], sad, 2.3), (cut["maya"], self.at("mine", "twenty-four"), warm, 2.0), (self.at("mine", "twenty-four"), cut["hide"], sad, 2.4),
                                 (cut["weird"], cut["one_minute"], warm, 2.0), (cut["her_clock"], self.at("ten", "ten"), warm, 2.0), (S["scared"] - 0.3, self.dur - 0.6, sad, 2.6)):
            t, k = t0, 0
            while t < t1 - 0.3:
                ch, n = chs[k % 4], min(bar, t1 - t)
                chord(t, ch, n + 0.5)
                pno(t, ch[0], 0.10)
                for q, x in enumerate((ch[1], ch[3], ch[2] + 12, ch[3], ch[1] + 12, ch[3])):
                    if q and q * bar / 6 < n:
                        pno(t + q * bar / 6, x, 0.05, 1.8)
                t, k = t + bar, k + 1
        t, k = cut["hide"] + 0.1, 0
        while t < cut["weird"] - 0.1:                             # pizzicato tiptoe
            x = (0, 7, 4, 7, -5, 7, 2, 7)[k % 8]
            m.add(t, m.tone(220 * 2 ** (x / 12), 0.35, 14, (1, 0.5, 0.2)), 0.085, m.music)
            t, k = t + 0.25, k + 1
        t, k = cut["one_minute"], 0
        while t < cut["door"] + 0.1:
            m.add(t, m.tone(55 * (1.06 if k % 4 == 3 else 1), 0.25, 12, (1, 0.5, 0.2)), 0.22, m.music)
            t, k = t + 0.2, k + 1


if __name__ == "__main__":
    Film.main()
