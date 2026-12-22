"""CARTOON LOOK, a 5 second test: thick wobbly outlines, squash and stretch, eyes that pop out. For funny "In this town" stories.

Words and scene from Fish Power (scripts/fish-power.md): Tyler holds his rod backwards, then something pulls.
How to run it: see tools/short_kit.py. Everything drawn here is our own design.

To reuse: G is the pencil. It takes lists of points, bends them (G.at moves and squashes, G.bend is any function) and only
then draws the outline, so lines stay the same thickness however far somebody stretches. tyler() is the character, with
moods, jaw, popping eyes and rubber arms; also frog(), worm(), fish(), rod(), splash(), puff(), bank() and deep().
"""
import math
import os
import sys
from contextlib import contextmanager

import numpy as np
import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import short_kit as K
import pendulum_video as V
from pendulum_video import ease, lerp

PI = math.pi
INK, WHITE = 0x1B1430, 0xFFFFFF
SKIN, SKIN2, HAIR, HAIR2 = 0xFFC9A0, 0xF0A47C, 0xFFD84A, 0xF0AC22
HOOD, HOOD2, TROU, TROU2 = 0x2F7BFF, 0x1D55CC, 0x454B78, 0x31355C
MOUTH, TONGUE = 0x7A1230, 0xFF6F7F


# ------------------------------------------------------------------ the pencil
def paint(col, w=0, a=1.0):
    p = skia.Paint(AntiAlias=True, Color=V.rgb(col, a) if a < 1 else 0xFF000000 | col)
    if w:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeJoin(skia.Paint.kRound_Join)
        p.setStrokeCap(skia.Paint.kRound_Cap)
    return p


def curve(pts, closed=True, n=10):
    """A smooth line through a few points."""
    p = np.asarray(pts, float)
    q = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([p[:1], p, p[-1:]])
    a, b, c, d = q[:-3], q[1:-2], q[2:-1], q[3:]
    u = (np.arange(n) / n)[None, :, None]
    a, b, c, d = (k[:, None] for k in (a, b, c, d))
    out = (0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)).reshape(-1, 2)
    return out if closed else np.vstack([out, p[-1:]])


def oval(x, y, rx, ry, n=48, rot=0.0):
    k = np.arange(n) * 2 * PI / n
    p = np.stack([rx * np.cos(k), ry * np.sin(k)], 1)
    c, s = math.cos(rot), math.sin(rot)
    return p @ np.array([[c, s], [-s, c]]) + (x, y)


def lines(pts, n=8):
    """Straight sides, cut into small pieces so that they can bend."""
    p = np.asarray(pts, float)
    u = (np.arange(n) / n)[None, :, None]
    return (p[:, None] * (1 - u) + np.roll(p, -1, 0)[:, None] * u).reshape(-1, 2)


class G:
    def __init__(self, c, t=0.0, wobble=2.0):
        self.c, self.stack, self.k = c, [], 1.0
        self.seed, self.wobble = int(t * 9) * 1.7, wobble          # the lines are "drawn again" nine times a second

    def map(self, pts):
        pts = np.atleast_2d(np.asarray(pts, float))
        for f in reversed(self.stack):
            pts = f(pts)
        return pts

    @contextmanager
    def bend(self, f, k=1.0):
        self.stack.append(f)
        old, self.k = self.k, self.k * k
        yield
        self.stack.pop()
        self.k = old

    def at(self, x, y, s=1.0, sx=1.0, sy=1.0, rot=0.0):
        co, si = math.cos(rot), math.sin(rot)
        m = np.array([[co, si], [-si, co]])
        return self.bend(lambda p: (p * (s * sx, s * sy)) @ m + (x, y), s)

    def path(self, pts, closed=True):
        p = self.map(pts)
        if self.wobble:
            q = p * 0.021 + self.seed
            p = p + self.wobble * np.stack([np.sin(q[:, 1] * 1.3 + 2 * np.sin(q[:, 0])), np.sin(q[:, 0] * 1.1 + 4)], 1)
        out = skia.Path()
        out.addPoly([skia.Point(float(a), float(b)) for a, b in p], closed)
        return out

    def shape(self, pts, col, edge=9, shade=None, off=(-16, -14), ecol=INK, inside=None):
        """A filled shape with an outline. shade is a darker colour on the side away from the light. inside() draws clipped to it."""
        c, p = self.c, self.path(pts)
        c.drawPath(p, paint(shade if shade is not None else col))
        if shade is not None or inside:
            c.save()
            c.clipPath(p, True)
            if shade is not None:
                q = skia.Path(p)
                q.offset(off[0] * self.k, off[1] * self.k)
                c.drawPath(q, paint(col))
            if inside:
                inside()
            c.restore()
        if edge:
            c.drawPath(p, paint(ecol, edge * self.k ** 0.6))

    def line(self, pts, w, col=INK, edge=0):
        p = self.path(pts, False)
        if edge:
            self.c.drawPath(p, paint(INK, w * self.k + 2 * edge * self.k ** 0.6))
        self.c.drawPath(p, paint(col, w * self.k))


def spring(t, stiff=22.0, damp=6.0):
    """0 to 1 with a bounce past the end, from t = 0."""
    return 0.0 if t <= 0 else 1 - math.exp(-damp * t) * math.cos(stiff * t)


# ------------------------------------------------------------------ people and animals
def tyler(g, x, y, s=1.0, squash=1.0, lean=0.0, hands=((-150, -330), (150, -330)), behind=None, tilt=0.0, look=0.0, gaze=(0, 0), mood="grin",
          jaw=0.0, pop=0.0, popto=(0.6, -0.8), lids=0.0, hair=0.0, shoes=True, feet=((-62, 0), (62, 0)), brow=0.0, front=(True, True), sag=(70, 70)):
    """Feet at x, y; about 800 tall at s = 1. hands are in the picture's own places (not the body's), so arms stretch to reach them.
    lean slides the top of the body sideways like rubber. behind() is drawn between the far arms and the body."""
    wide = 1 / math.sqrt(squash)

    def rubber(p):
        h = np.clip(-p[:, 1], 0, None)
        return p + np.stack([lean / s * (h / 600) ** 1.5, 0 * h], 1)

    with g.at(x, y, s, wide, squash), g.bend(rubber):
        shoulder = [g.map([(sx * 78, -400)])[0] for sx in (-1, 1)]
        head = g.map([(0, -610)])[0]
        twist = math.atan2(*(g.map([(0, -640)])[0] - g.map([(0, -420)])[0])[::-1]) + PI / 2

    def arm(i):
        a, b = shoulder[i], np.asarray(hands[i], float)
        mid = (a + b) / 2 + (0, sag[i] * s)
        q = curve([a, mid, b], False, 14)
        old, g.k = g.k, s
        g.line(q, 58, HOOD if i == 0 else HOOD2, 9)
        d = q[-1] - q[-5]
        ang = math.atan2(d[1], d[0])
        g.k = old
        with g.at(b[0], b[1], s, rot=ang):
            g.shape(oval(-14, 0, 22, 39), HOOD, 8)
            g.shape(curve([(-4, -30), (30, -44), (62, -34), (76, -6), (66, 26), (32, 40), (-2, 28)]), SKIN, 8, SKIN2, (-6, -8))
            for k in (-14, 6):
                g.line([(40, k), (68, k + 2)], 6)

    for i in (0, 1):
        if not front[i]:
            arm(i)
    if behind:
        behind()
    with g.at(x, y, s, wide, squash), g.bend(rubber):
        for i, sx in enumerate((-1, 1)):
            fx, fy = feet[i]
            g.line(curve([(sx * 42, -200), (sx * 56 + (fx - sx * 62) * 0.5, -110 + fy * 0.5), (fx, fy - 38)], False), 58, TROU if sx < 0 else TROU2, 9)
            if shoes:
                shoe(g, fx, fy, sx)
            else:                                                 # striped socks
                g.shape(curve([(fx - 32, fy - 52), (fx + 32, fy - 52), (fx + 36 + 22 * sx, fy - 6), (fx + 22 * sx, fy + 6), (fx - 36 + 22 * sx, fy - 6)]), WHITE, 8,
                        inside=lambda: [g.line([(fx - 90, fy - k), (fx + 90, fy - k)], 9, 0xFF5A4F) for k in (14, 36)])
        body = curve([(-58, -452), (0, -462), (58, -452), (98, -390), (116, -270), (112, -178), (0, -160), (-112, -178), (-116, -270), (-98, -390)])

        def hoodie():
            g.shape(curve([(-62, -262), (62, -262), (84, -150), (-84, -150)]), HOOD2, 7)
            g.line([(-150, -184), (150, -184)], 7)
        g.shape(body, HOOD, 9, HOOD2, (-20, -8), inside=hoodie)
    with g.at(head[0], head[1] + 10 * s, s, wide, squash, twist + tilt):
        face(g, look, gaze, mood, jaw, pop, popto, lids, hair, brow, lambda: hoodline(g))
    for i in (0, 1):
        if front[i]:
            arm(i)


def shoe(g, x, y, side):
    g.shape(curve([(x - 40, y - 46), (x + 26, y - 50), (x + 44 + 34 * side, y - 26), (x + 40 + 36 * side, y + 6), (x, y + 10), (x - 44 + 30 * min(side, 0), y + 6), (x - 48 + 26 * min(side, 0), y - 22)]),
            0xFF5A4F, 9, 0xD13A3A, (-8, -12))
    g.line([(x - 40 + 30 * min(side, 0), y - 4), (x + 40 + 34 * max(side, 0), y - 4)], 10, WHITE)


def hoodline(g):
    g.shape(curve([(-110, 150), (0, 112), (110, 150), (96, 196), (0, 218), (-96, 196)]), HOOD2, 9)
    for sx in (-1, 1):
        g.line(curve([(sx * 34, 196), (sx * 42, 236), (sx * 36, 268)], False), 9, WHITE, 5)


def face(g, look, gaze, mood, jaw, pop, popto, lids, hair, brow, neck=None):
    j, f = jaw * 170, look * 44
    if neck:
        neck()
    up = hair * 90
    for sx in (-1, 1):
        g.shape(oval(sx * 164 - f * 0.4, 14, 36, 42), SKIN, 9, SKIN2, (-8, -8))
    # hair at the back, then the head
    g.shape(curve([(-176, 6), (-196, -90 - up * 0.3), (-120, -190), (0, -214), (124, -188), (196, -86 - up * 0.3), (174, 10), (0, 40)]), HAIR2, 9)
    g.shape(curve([(-150, -120), (0, -176), (150, -120), (172, 0), (156, 92 + j * 0.4), (92, 158 + j), (0, 176 + j), (-92, 158 + j), (-156, 92 + j * 0.4), (-172, 0)]), SKIN, 9, SKIN2, (-14, -10))
    for sx in (-1, 1):
        for a, b in ((0, 0), (24, 8), (6, 20)):
            c = g.map([(sx * 112 + f + a - 12, 62 + b)])[0]
            g.c.drawCircle(float(c[0]), float(c[1]), 5 * g.k, paint(0xD9834F))
    mouth(g, f, mood, j)
    def fringe():                                                 # behind the eyes once they have popped out
        g.shape(np.vstack([curve([(-178, -34), (-190, -120), (-138, -196)], False), curve([(-128, -206), (-150, -250 - up), (-96, -240 - up * 0.4), (-60, -262 - up * 0.7), (-20, -318 - up * 1.5), (62, -350 - up * 1.6), (124, -308 - up * 1.3), (112, -262 - up), (72, -282 - up * 1.1), (44, -246 - up * 0.3), (120, -232)], False),
                           curve([(140, -192), (190, -118), (178, -34)], False), curve([(146, -84), (128, -128), (66, -146), (-10, -128), (-74, -78), (-98, -72), (-92, -104), (-128, -84), (-150, -52)], False)]), HAIR, 9, HAIR2, (-6, -20))

    if pop > 0.12:
        fringe()
    # eyes: they stretch out of the head when pop is over 0
    d = np.array(popto, float) * pop * 150
    size = 1 + 0.45 * pop
    apart = 60 + 42 * pop
    if pop > 0.05:
        k = np.linspace(0, 1, 9)
        for sx in (-1, 1):
            g.line(np.stack([f + sx * (60 + 42 * pop * k) + d[0] * k, -36 + d[1] * k], 1), 74, WHITE, 9)
    for sx in (-1, 1):
        cx, cy = f + sx * apart + d[0], -36 + d[1]

        def inner(cx=cx, cy=cy, sx=sx):
            r = 25 * (1 - 0.62 * min(pop, 1))
            px, py = cx + gaze[0] * 26 - sx * 6, cy + gaze[1] * 34
            q = g.map([(px, py), (px - r * 0.35, py - r * 0.4)])
            g.c.drawCircle(float(q[0][0]), float(q[0][1]), r * g.k, paint(INK))
            g.c.drawCircle(float(q[1][0]), float(q[1][1]), r * 0.34 * g.k, paint(WHITE))
            if lids > 0:
                y = cy - 80 + 160 * lids
                g.shape(lines([(cx - 90, cy - 130), (cx + 90, cy - 130), (cx + 90, y), (cx - 90, y)]), SKIN2, 8)
            if pop > 0.3:                                         # little red veins
                for a in (2.4, 3.0, 3.7):
                    b = a if sx < 0 else PI - a
                    g.line([(cx + 60 * size * math.cos(b), cy + 74 * size * math.sin(b)), (cx + 38 * size * math.cos(b + 0.15), cy + 46 * size * math.sin(b + 0.15))], 5, 0xFF6A6A)
        g.shape(oval(cx, cy, 60 * size, 76 * size), WHITE, 9, 0xDDE6FF, (-9, -9), inside=inner)
    if pop < 0.3:
        g.shape(curve([(f - 26, 40), (f, 16), (f + 30, 36), (f + 24, 62), (f - 16, 64)]), SKIN2, 8)
    if pop <= 0.12:
        fringe()
    for sx in (-1, 1):
        ex, ey = f + sx * (apart + 2) + d[0], -134 + d[1] - 62 * pop - 26 * abs(brow)
        g.line(curve([(ex - 42, ey + sx * 14 * brow + 6), (ex, ey - 12), (ex + 42, ey - sx * 14 * brow + 6)], False), 17, 0xB06A10, 5)


def mouth(g, f, mood, j):
    if mood == "grin":                                            # smug, with a gap in the teeth
        def teeth():
            g.line([(f - 140, 106), (f + 140, 92)], 5, 0xB9C3E6)
            for x in (-62, -24, 50, 84):
                g.line([(f + x, 50), (f + x, 150)], 5, 0xB9C3E6)
            g.shape(lines([(f + 6, 60), (f + 30, 60), (f + 28, 108), (f + 8, 108)]), MOUTH, 0)
        g.shape(np.vstack([curve([(f - 104, 74), (f, 94), (f + 112, 58)], False), curve([(f + 112, 58), (f + 78, 122), (f + 6, 142), (f - 66, 124), (f - 104, 74)], False)]), WHITE, 9, inside=teeth)
        for x, y, r in ((-104, 74, -1), (112, 58, 1)):
            g.line(curve([(f + x - 8, y - 16), (f + x + 10 * r, y), (f + x + 6, y + 16)], False), 8)
    elif mood == "scream":
        h = 26 + j
        m = curve([(f - 70, 74), (f, 62), (f + 70, 74), (f + 94, 80 + h * 0.6), (f + 60, 92 + h), (f, 100 + h), (f - 60, 92 + h), (f - 94, 80 + h * 0.6)])

        def inner():
            g.shape(curve([(f - 80, 78 + h), (f - 34, 40 + h), (f, 56 + h), (f + 34, 40 + h), (f + 80, 78 + h), (f, 140 + h)]), TONGUE, 7)
            g.shape(oval(f, 98, 13, 24 + j * 0.12), TONGUE, 6)
            g.shape(lines([(f - 90, 40), (f + 90, 40), (f + 78, 84), (f + 34, 90), (f + 32, 78), (f + 10, 78), (f + 8, 92), (f - 78, 84)]), WHITE, 6)
        g.shape(m, MOUTH, 9, inside=inner)
    else:                                                         # "oh"
        g.shape(oval(f + 6, 106, 22, 18), MOUTH, 8)


def rod(g, tip, butt, bow=0.0, s=1.0):
    """Thin end at tip, fat handle with the reel at butt."""
    a, b = np.array(tip, float), np.array(butt, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]])
    k = np.linspace(0, 1, 24)[:, None]
    mid = a + (b - a) * k + n * bow * 4 * k * (1 - k)
    w = (4 + 11 * k) * s
    g.shape(np.vstack([mid + n * w, (mid - n * w)[::-1]]), 0xE5402F, 8, 0xA92424, (-3, -5))
    e = mid[-1] - mid[-3]
    with g.at(b[0], b[1], s, rot=math.atan2(e[1], e[0])):
        g.shape(curve([(-96, -22), (60, -30), (78, 0), (60, 30), (-96, 22)]), 0xE8B878, 9, 0xBF8648, (-4, -10))
        for x in (-50, -10, 30):
            g.line([(x, -24), (x, 24)], 6, 0x9A6632)
        g.shape(oval(-120, 44, 46, 46), 0xB8C4DC, 9, 0x7F8DB0, (-8, -10))
        g.shape(oval(-120, 44, 18, 18), 0xFFD84A, 7)
        g.line([(-120, 44), (-158, 82)], 10, 0x56607F, 5)
        g.shape(oval(-160, 84, 14, 14), 0xE5402F, 6)
        return g.map([(-120, 88)])[0]


def frog(g, x, y, s=1.0, look=(0.0, 0.0), lids=0.45, squash=1.0, gulp=0.0):
    with g.at(x, y, s, 1 / math.sqrt(squash), squash):
        for sx in (-1, 1):
            g.shape(curve([(sx * 50, -50), (sx * 104, -62), (sx * 112, -8), (sx * 128, 4), (sx * 50, 6)]), 0x56C13B, 9, 0x3A962A, (-6, -8))
        g.shape(curve([(-78, -108), (0, -122), (78, -108), (92, -50), (66, 2), (0, 8), (-66, 2), (-92, -50)]), 0x6BDC48, 9, 0x43A932, (-12, -8),
                inside=lambda: g.shape(oval(0, 0, 60, 58 + 10 * gulp), 0xE9F7A8, 0))
        g.line(curve([(-56, -72), (0, -66 + 6 * gulp), (56, -72)], False), 9)
        for sx in (-1, 1):
            ex, ey = sx * 46, -126

            def inner(ex=ex, ey=ey):
                q = g.map([(ex + look[0] * 16, ey + look[1] * 14)])[0]
                g.c.drawCircle(float(q[0]), float(q[1]), 13 * g.k, paint(INK))
                yy = ey - 44 + 88 * lids
                g.shape(lines([(ex - 60, ey - 70), (ex + 60, ey - 70), (ex + 60, yy), (ex - 60, yy)]), 0x56C13B, 7)
            g.shape(oval(ex, ey, 40, 42), WHITE, 9, inside=inner)


def worm(g, x, y, s, t, fear=0.0, gaze=(0, 0)):
    k = np.linspace(0, 1, 12)
    shake = 7 * fear * math.sin(t * 95)
    q = np.stack([x + s * (46 * np.sin(k * 5.2 + t * (5 + 2 * fear)) * (0.35 + k) + shake), y + s * 230 * (k - 0.35)], 1)
    old, g.k = g.k, s
    g.line(q, 62, 0xFF9DB0, 9)
    for a in (4, 6, 8, 10):
        d = q[a] - q[a - 1]
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * 27 * s
        g.line([q[a] - n, q[a] + n], 6, 0xD9647F)
    g.k = old
    with g.at(q[0][0], q[0][1] - 6 * s, s):
        big = 1 + 0.5 * fear
        for sx in (-1, 1):
            g.shape(oval(sx * 27 * big, -18, 28 * big, 34 * big), WHITE, 8)
            p = g.map([(sx * 24 * big + gaze[0] * 14, -16 + gaze[1] * 16)])[0]
            g.c.drawCircle(float(p[0]), float(p[1]), (12 - 5 * fear) * s, paint(INK))
        if fear < 0.5:
            g.line(curve([(-18, 34), (0, 42), (18, 34)], False), 7)
        else:
            g.shape(oval(0, 44, 13, 11), MOUTH, 7)


def fish(g, x, y, s, t, rot=0.0, sx=1.0, sy=1.0, smile=1.0, gaze=(0, 0), flap=0.0):
    """The biggest fish in 1000 years, nose up, facing us."""
    P1, P2, F1, F2 = 0xFF5FA2, 0xD4337C, 0xFFB52E, 0xE8821A
    with g.at(x, y, s, sx, sy, rot):
        for q in (-1, 1):
            f = flap * 30
            g.shape(curve([(q * 220, 90), (q * 400, 0 - f), (q * 470, 90 - f), (q * 420, 140 - f), (q * 450, 210 - f), (q * 370, 230), (q * 230, 210)]), F1, 11, F2, (-10, -16),
                    inside=lambda q=q, f=f: [g.line([(q * 240, 140 + k), (q * 450, 90 - f + 2 * k)], 7, F2) for k in (0, 40)])
        g.shape(np.array([(-120, -250), (-84, -372), (-30, -300), (14, -404), (54, -304), (120, -360), (130, -246)], float), F1, 11, F2, (-8, -20))

        def belly():
            g.shape(curve([(-170, 260), (0, 190), (170, 260), (200, 700), (-200, 700)]), 0xFFD9E8, 0)
            for a, b in ((-215, 330), (215, 330), (-235, 430), (235, 430), (-200, 230), (205, 235)):
                g.line(curve([(a - 24, b), (a, b + 22), (a + 24, b)], False), 9, P2)
            for a, b, r in ((-60, -215, 22), (20, -232, 15), (84, -200, 19)):
                g.shape(oval(a, b, r, r * 0.8), P2, 0)
        g.shape(curve([(0, -270), (150, -240), (250, -110), (285, 90), (270, 330), (200, 620), (-200, 620), (-270, 330), (-285, 90), (-250, -110), (-150, -240)]), P1, 11, P2, (-26, -10), inside=belly)
        for q in (-1, 1):
            def inner(q=q):
                p = g.map([(q * 118 + gaze[0] * 34 - q * 10, -70 + gaze[1] * 34)])[0]
                g.c.drawCircle(float(p[0]), float(p[1]), 30 * g.k, paint(INK))
                g.c.drawCircle(float(p[0]) - 9 * g.k, float(p[1]) - 11 * g.k, 10 * g.k, paint(WHITE))
                g.shape(lines([(q * 118 - 120, -230), (q * 118 + 120, -230), (q * 118 + 120, -104 + q * 6), (q * 118 - 120, -104 - q * 6)]), P2, 9)
            g.shape(oval(q * 118, -70, 92, 88), WHITE, 11, inside=inner)
        w = 150 + 40 * smile
        lip = np.vstack([curve([(-w, 70), (0, 110), (w, 70)], False), curve([(w, 70), (w * 0.6, 168), (0, 196), (-w * 0.6, 168), (-w, 70)], False)])

        def teeth():
            g.shape(lines([(-300, 0), (300, 0), (300, 128), (-300, 128)]), WHITE, 7)
            for a in range(-160, 200, 46):
                g.line([(a, 40), (a, 126)], 6)
        g.line(np.vstack([lip, lip[:1]]), 40, 0xE8283C, 10)
        g.shape(lip, MOUTH, 9, inside=teeth)


# ------------------------------------------------------------------ water, dust, places
def splash(g, x, y, t, s=1.0, n=13, seed=1):
    if not 0 <= t < 0.9:
        return
    r = np.random.default_rng(seed)
    grow = min(1, t / 0.12) * max(0, 1 - max(0, t - 0.3) / 0.45)
    if grow > 0.03:
        top = [(-230, 20)]
        for k in range(5):
            a = -200 + 100 * k
            top += [(a - 28, -60 * grow), (a + (k - 2) * 26, -(210 + 110 * (k % 2) + (120 if k == 2 else 0)) * grow), (a + 34, -70 * grow)]
        with g.at(x, y, s):
            g.shape(curve(top + [(230, 20), (0, 50)]), 0xDFF8FF, 9, 0x86D8FF, (-14, -10))
    for _ in range(n):
        vx, vy, z = r.uniform(-620, 620), r.uniform(-1500, -700), r.uniform(12, 34)
        px, py = x + s * vx * t, y + s * (vy * t + 1900 * t * t)
        if py < y + 40:
            a = math.atan2(vy + 3800 * t, vx)
            with g.at(px, py, s, rot=a):
                g.shape(curve([(z * 1.3, 0), (0, z * 0.8), (-z * 1.9, 0), (0, -z * 0.8)]), 0xBDEEFF, 7)


def puff(g, x, y, t, s=1.0, col=0xFFF6E0):
    if not 0 <= t < 0.55:
        return
    u = t / 0.55
    for k in range(7):
        a = PI * (1 + k / 6)
        r = (48 + 14 * (k % 3)) * s * (1 - u) ** 0.7
        if r > 4:
            g.shape(oval(x + math.cos(a) * s * (60 + 190 * u ** 0.5), y - 20 * s + math.sin(a) * s * (20 + 80 * u ** 0.5), r, r), col, 8, 0xE2CFA6, (-6, -8))


def cached(name, draw, store={}):
    if name not in store:
        s = skia.Surface(V.W + 240, V.H + 240)                    # a border all round, so that the camera can shake
        c = s.getCanvas()
        c.translate(120, 120)
        draw(c)
        store[name] = s.makeImageSnapshot()
    return store[name]


def sky(c, top, low, y=1100):
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, -120), (0, y)], [0xFF000000 | top, 0xFF000000 | low]))
    c.drawRect(skia.Rect.MakeLTRB(-120, -120, V.W + 120, V.H + 120), p)


def cloud(g, x, y, s):
    with g.at(x, y, s):
        g.shape(curve([(-190, 20), (-206, -36), (-140, -70), (-92, -130), (-10, -128), (30, -96), (92, -112), (140, -62), (200, -40), (190, 20), (0, 34)]), WHITE, 8, 0xC9EAFF, (-10, -18), ecol=0x5AA9E8)


def house(g, x, y, s, wall, wall2, roof, roof2, tip=0.0):
    """Wonky, wider at the top."""
    e = 0x3B2A55
    with g.at(x, y, s):
        g.shape(lines([(-110 + tip, -230), (110 + tip, -230), (90, 0), (-90, 0)]), wall, 8, wall2, (-22, 0), ecol=e)
        g.shape(lines([(60 + tip, -330), (96 + tip, -330), (92 + tip, -230), (58 + tip, -230)]), 0xD8694F, 8, ecol=e)
        g.shape(curve([(-150 + tip, -214), (-70 + tip * 1.4, -310), (10 + tip * 2, -392), (80 + tip * 1.4, -310), (150 + tip, -214), (0 + tip, -232)]), roof, 8, roof2, (-16, -10), ecol=e)
        g.shape(lines([(-24, -96), (34, -96), (32, 0), (-24, 0)]), 0x8A4B2C, 7, ecol=e)
        for a in (-62, 58):
            g.shape(lines([(a - 26 + tip * .7, -196), (a + 26 + tip * .7, -196), (a + 22 + tip * .5, -138), (a - 22 + tip * .5, -138)]), 0xFFF2A0, 7, ecol=e)
            g.line([(a + tip * .6, -194), (a + tip * .6, -140)], 5, e)


def tree(g, x, y, s, col=0x38B54A, col2=0x23893C, lean=0):
    e = 0x14502F
    with g.at(x, y, s):
        g.shape(curve([(-22, 0), (-16, -90), (-20 + lean, -190), (20 + lean, -190), (18, -90), (28, 0)]), 0x9A5B33, 8, 0x70401F, (-8, 0), ecol=0x4A2816)
        g.shape(curve([(-120 + lean, -170), (-146 + lean, -250), (-84 + lean, -300), (-70 + lean, -380), (20 + lean, -404), (80 + lean, -340), (140 + lean, -290), (130 + lean, -190), (50 + lean, -150), (-50 + lean, -146)]), col, 9, col2, (-20, -20), ecol=e)


def bank(c):
    """The river bank with the town behind it."""
    g = G(c, 0, 1.5)
    sky(c, 0x1E9BFF, 0xB8F0FF)
    p = skia.Path()
    for k in range(12):                                           # big soft sun rays
        a = k * PI / 6 + 0.1
        p.moveTo(860, 250)
        p.lineTo(860 + 2200 * math.cos(a), 250 + 2200 * math.sin(a))
        p.lineTo(860 + 2200 * math.cos(a + 0.24), 250 + 2200 * math.sin(a + 0.24))
        p.close()
    c.drawPath(p, paint(WHITE, 0, 0.13))
    g.shape(oval(860, 250, 104, 104), 0xFFE45C, 9, 0xFFC02E, (-14, -14), ecol=0xE58A12)
    cloud(g, 230, 330, 1.1)
    cloud(g, 700, 520, 0.75)
    cloud(g, 1090, 640, 0.8)
    g.shape(curve([(-200, 1200), (-160, 900), (140, 800), (420, 900), (700, 830), (1000, 900), (1300, 830), (1300, 1300)]), 0x7ADB62, 9, 0x58C04E, (0, -30), ecol=0x2F8A3A)
    house(g, 60, 985, 0.95, 0xFFB3C7, 0xE98BA8, 0xE5402F, 0xB52A2A, -14)
    tree(g, 215, 990, 0.62)
    house(g, 742, 980, 0.86, 0xFFF0C2, 0xE6CB8A, 0x3E7BE0, 0x2B58B0, 16)
    tree(g, 600, 985, 0.55, 0x57C84A, 0x35A03A)
    house(g, 985, 1000, 1.05, 0xB9F0D8, 0x86CFB4, 0xFF9B2F, 0xD6741A, -10)
    tree(g, 860, 1010, 0.6)
    g.shape(curve([(-300, 1010), (100, 965), (600, 985), (1400, 1000), (1400, 2300), (-300, 2300)]), 0x62D14B, 9, ecol=0x2F8A3A)
    for x, y, col in ((90, 1090, 0xFF6FA5), (300, 1060, 0xFFFFFF), (560, 1070, 0xFFE14A), (70, 1220, 0xFFFFFF), (700, 1050, 0xFF6FA5), (250, 1180, 0xFFE14A), (620, 1240, 0xFF6FA5)):
        for a in range(5):
            c.drawCircle(x + 11 * math.cos(a * 1.257), y + 9 * math.sin(a * 1.257), 8, paint(col))
        c.drawCircle(x, y, 6, paint(0xE58A12))
    edge = [(1400, 1090), (1000, 1105), (800, 1150), (752, 1230), (770, 1330), (690, 1420), (470, 1490), (180, 1525), (-300, 1540)]
    g.shape(np.vstack([curve(edge, False), [(-300, 2300), (1400, 2300)]]), 0xD99A5B, 9, ecol=0x7A4A22)
    g.shape(np.vstack([curve([(x + 14, y + 44) for x, y in edge], False), [(-300, 2300), (1400, 2300)]]), 0x2FB4F5, 9, 0x1C93DE, (0, -260), ecol=0x0F5FA8)
    for x, y, s in ((60, 1330, 1), (330, 1440, 0.8), (690, 1130, 0.7), (560, 1400, 0.8)):
        with g.at(x, y, s):
            g.shape(np.array([(-34, 0), (-44, -40), (-18, -16), (-4, -58), (10, -16), (38, -44), (32, 0)], float), 0x3FAE36, 6, ecol=0x2A7A2B)


def ripples(g, t):
    for k, (x, y, w) in enumerate(((930, 1240, 60), (860, 1400, 70), (990, 1500, 60), (560, 1640, 90), (200, 1700, 80), (820, 1690, 90), (420, 1810, 90), (930, 1830, 70))):
        x += 16 * math.sin(t * 3 + k)
        g.line(curve([(x - w, y), (x - w / 2, y - 12), (x, y), (x + w / 2, y - 12), (x + w, y)], False), 9, 0xA9E8FF)


def deep(c):
    """Under the water."""
    sky(c, 0x7FE4FF, 0x0A2B7A, 1500)
    g = G(c, 0, 1.5)
    p = skia.Path()
    for x in (60, 330, 640, 900):
        p.addPoly([skia.Point(x, 420), skia.Point(x + 130, 420), skia.Point(x + 40, 1500), skia.Point(x - 230, 1500)], True)
    c.drawPath(p, paint(WHITE, 0, 0.12))
    for x, h, k in ((20, 620, 1), (110, 420, -1), (990, 660, -1), (1085, 480, 1), (900, 360, 1)):
        q = np.array([(x + k * 34 * math.sin(i * 1.1), 1960 - h * i / 7) for i in range(8)])
        g.line(curve(q, False), 46, 0x1D8F6B, 8)


class Film(K.Maths):
    SCRIPT = [
        ("rod", "I held my rod backwards.", 0.22),
        ("pull", "Then something pulled.", 2.0),
    ]
    SCENES = [("rod", 0, "wrong"), ("pull", -0.12, "below"), ("pull", 0, "tug"), ("pull", 0, "whoa")]
    MUSIC, NOW, INK, FPS, CAPTION_SIZE = None, 0xFFE14A, INK, 30, 104
    THUMB = ("pull:pulled+0.6", "WRONG END", "TYLER")
    TUG, GONE, LEAP = -0.02, 0.80, 1.18                           # seconds from the word "pulled"

    def __init__(self):
        super().__init__()
        p = self.at("pull", "pulled")
        self.chunks = [[w] for line in self.words for w in line]  # one word at a time, like the 3D stories
        b = [0.0, self.S["pull"] - 0.12, p + self.TUG, p + self.LEAP, self.dur]
        self.cuts = [(b[i], b[i + 1], q[2]) for i, q in enumerate(self.SCENES)]

    def paper(self, c):
        pass

    @contextmanager
    def cam(self, c, x, y, z, shake=0.0, roll=0.0):
        t = self.now
        c.save()
        c.translate(540 + shake * math.sin(t * 91), 900 + shake * math.cos(t * 77))
        c.rotate(roll)
        c.scale(z, z)
        c.translate(-x, -y)
        yield
        c.restore()

    def wrong(self, c, u, t):
        """Tyler lands on the bank and swings the rod out, fat end first, very pleased with himself."""
        g = G(c, self.now)
        back = self.since("rod", "backwards")
        with self.cam(c, lerp(540, 520, ease(t, 0, 1.6)), lerp(900, 885, ease(t, 0, 1.6)), lerp(1.0, 1.07, ease(t, 0, 1.6)), 9 * max(0, 1 - abs(t - 0.2) * 7)):
            c.drawImage(cached("bank", bank), -120, -120)
            ripples(g, self.now)
            y = 1335 - 190 * max(0, 1 - (t / 0.16) ** 2) if t < 0.16 else 1335
            if t < 0.16:
                sq = 1.22
            else:
                sq = lerp(0.62, 1.0, spring(t - 0.16, 21, 7))
            sq *= 1 + 0.018 * math.sin(self.now * 9)
            hop = max(0.0, math.sin(PI * min(1, max(0, back + 0.1) / 0.24)))  # a proud little bounce on the word
            y -= 46 * hop
            sq *= 1 + 0.09 * hop
            sw = spring(t - 0.30, 15, 5.5)                        # the rod swings over his shoulder
            ang = lerp(2.3, -0.60, sw) + 0.03 * math.sin(self.now * 7)
            hand = np.array([lerp(560, 196, min(1, sw)), y - 330 + 20 * (1 - sq) * 5])
            tip = hand - 62 * np.array([math.cos(ang), math.sin(ang)])
            butt = tip + 770 * np.array([math.cos(ang), math.sin(ang)])
            bob = np.array([905.0, 1345 + 9 * math.sin(self.now * 6)])

            def things():
                r = rod(g, tip, butt, 26 * math.sin(self.now * 13) * max(0, 1 - (t - 0.3) * 1.2), 1.12)
                if t > 0.45:
                    v = min(1, (t - 0.45) / 0.14)
                    e = r + (bob - r) * v
                    g.line(curve([r, (r + e) / 2 + (34, 20), e], False), 6, WHITE, 3)
                    bobber(g, *e, 0.95)
            puff(g, 430, 1345, t - 0.16, 1.3)
            tyler(g, 430, y, 1.0, sq, hands=(hand, (430 + 158, y - 262)), behind=things, front=(True, True), sag=(50, 96), look=lerp(0.5, -0.12, min(1, max(0, sw))),
                  gaze=(lerp(0.8, -0.1, ease(t, 0.5, 0.15)), 0.12), lids=lerp(0.0, 0.42, ease(t, 0.55, 0.12)), tilt=-0.10 * min(1, sw) + 0.03 * math.sin(self.now * 5), brow=lerp(0, -0.8, ease(back, -0.1, 0.12)), hair=max(0, 0.5 - t * 2))
            splash(g, 905, 1370, t - 0.59, 0.42, 7, 3)
            frog(g, 118, 1350, 0.9, (lerp(0.9, 0.0, ease(back, 0.12, 0.08)), lerp(-0.7, 0.1, ease(back, 0.12, 0.08))), lerp(0.12, 0.5, ease(back, 0.1, 0.1)), 1 + 0.02 * math.sin(self.now * 6))
            q = back - 0.02                                       # the tooth goes "ting"
            if 0 < q < 0.4:
                star(g, 338, y - 498, 96 * math.sin(PI * q / 0.4), q * 3)

    def below(self, c, u, t):
        """Down on the hook, the worm is having a nice time until two huge eyes open behind it."""
        g = G(c, self.now)
        s = self.since("pull", "something")
        near = ease(s, 0.0, 0.5)
        with self.cam(c, 540, 900, lerp(1.0, 1.13, u), 10 * near):
            c.drawImage(cached("deep", deep), -120, -120)
            wave = [(x, 330 + 16 * math.sin(x * 0.012 + self.now * 5)) for x in range(-160, 1300, 60)]
            g.shape(np.vstack([curve(wave, False), [(1300, -200), (-160, -200)]]), 0xBDF1FF, 10, ecol=0xFFFFFF)
            rise = lerp(1500, 960, near)
            with g.at(540, rise, 1.32):                           # only a shape in the dark, and its eyes
                c.saveLayerAlpha(None, int(255 * min(1, near * 1.6)))
                g.shape(curve([(-330, 700), (-360, 60), (-230, -220), (0, -300), (230, -220), (360, 60), (330, 700)]), 0x0A1F5C, 0)
                op = ease(s, 0.10, 0.12)
                if op > 0.02:
                    for q in (-1, 1):
                        def inner(q=q):
                            p = g.map([(q * 142 - q * 26, -92)])[0]
                            c.drawCircle(float(p[0]), float(p[1]), 24 * g.k, paint(INK))
                        g.shape(oval(q * 142, -92, 112, 100 * op), 0xFFF3B0, 10, inside=inner)
                sm = ease(s, 0.26, 0.12)
                if sm > 0.02:
                    lip = np.vstack([curve([(-250, 60), (0, 120), (250, 60)], False), curve([(250, 60), (130, 60 + 170 * sm), (0, 80 + 190 * sm), (-130, 60 + 170 * sm), (-250, 60)], False)])
                    g.shape(lip, WHITE, 10, inside=lambda: [g.line([(a, 40), (a, 330)], 7) for a in range(-200, 240, 50)] + [g.line(curve([(-250, 60 + 60 * sm), (0, 100 + 95 * sm), (250, 60 + 60 * sm)], False), 7)])
                c.restore()
            wx, wy = 540 + 12 * math.sin(self.now * 4), 690 - 30 * near
            g.line(curve([(wx, wy - 170), (wx - 4, wy - 20), (wx + 30, wy + 96), (wx + 112, wy + 96), (wx + 124, wy + 20)], False), 14, 0xC9D3E8, 6)
            g.line([(wx, -100), (wx, wy - 170)], 6, WHITE, 3)
            bobber(g, wx, 318 + 10 * math.sin(self.now * 6), 1.3)
            fear = ease(s, 0.18, 0.08)
            worm(g, wx, wy, 1.35, self.now, fear, (0, lerp(-0.2, 1.0, ease(s, 0.05, 0.08))))
            for k in range(9):
                yy = 1700 - ((self.now * (420 + 50 * (k % 3)) + k * 210) % 1300)
                g.shape(oval(130 + (k * 353) % 840 + 14 * math.sin(yy * 0.02), yy, 14 + 5 * (k % 3), 14 + 5 * (k % 3)), 0xBDF1FF, 6, ecol=WHITE)

    def tug(self, c, u, t):
        """Everything goes tight. He stretches like rubber, then leaves his shoes behind."""
        g = G(c, self.now, 2.5)
        a = t - (self.GONE - self.TUG)                            # over 0: gone
        hit = 1 - math.exp(-t * 9)
        far = lerp(0, 300, hit) + 90 * ease(t, 0.3, 0.5)
        shake = 7 + 10 * t if a < 0 else 24 * max(0, 1 - a * 4)
        with self.cam(c, 525, 890, 1.04, shake, lerp(0, 2.0, hit) if a < 0 else 0):
            c.drawImage(cached("bank", bank), -120, -120)
            ripples(g, self.now)
            jit = 5 * math.sin(self.now * 110)
            if a < 0:
                puff(g, 250, 1345, (t * 1.6) % 0.55, 0.6)
                if t < 0.32:
                    burst(g, 640, 700, t)
                hand = np.array([530 + far * 0.72 + jit, 1010 + 30 * hit])
                butt = hand + (250, 92)
                end = butt + (330, 330)

                def things():
                    pass
                tyler(g, 330, 1335, 1.0, lerp(0.86, 1.10, spring(t, 26, 6)) + 0.01 * jit / 5, lean=far * 0.72, hands=(hand + (-16, 30), hand + (26, -14)), behind=things, front=(True, True), sag=(24, 10),
                      look=0.30, gaze=(0.5, 0.35), mood="scream", jaw=min(1.25, spring(t - 0.03, 24, 7)), pop=max(0, 1.05 * spring(t - 0.02, 25, 6)), popto=(0.35, -0.95), hair=min(1, t * 9), tilt=-0.32 * hit)
                r = rod(g, hand - (70, 22), butt, -46 - jit, 1.1)
                g.line([r, end], 6, WHITE, 3)
                for i in (0, 1):                                  # knuckles over the rod
                    with g.at(hand[0] - 14 + 48 * i, hand[1] + 4 + 14 * i, 1.0, rot=0.3):
                        g.shape(curve([(-24, -32), (4, -38), (26, -28), (30, 12), (22, 36), (-6, 38), (-28, 28)]), SKIN, 8, SKIN2, (-5, -7))
                        for k in (-12, 8):
                            g.line([(-22, k), (12, k)], 6)
                for k in range(5):                                # sweat flies off
                    q = (self.now * 3.2 + k * 0.2) % 1
                    with g.at(330 + far * 0.5 - 120 - 190 * q, 640 + 60 * k - 170 * q + 200 * q * q, 0.9 * (1 - q * 0.6), rot=0.6):
                        g.shape(curve([(0, -26), (15, 6), (0, 20), (-15, 6)]), 0xBDEEFF, 6)
            else:
                puff(g, 330, 1300, a, 1.2)
                for i, (sx, sh) in enumerate(((-1, 268), (1, 392))):
                    with g.at(sh, 1335, 1.0, 1 + 0.25 * max(0, 1 - a * 5), 1 - 0.35 * max(0, 1 - a * 5) + 0.05 * math.sin(a * 40) * max(0, 1 - a * 3)):
                        shoe(g, 0, 0, sx)
                if a < 0.075:                                     # two drawings of nothing but speed
                    x0, x1 = 330 + 900 * a / 0.075 * 0.6, 1250
                    for col, y, w in ((HAIR, 660, 120), (SKIN, 790, 190), (WHITE, 740, 50), (HOOD, 960, 200), (TROU, 1130, 120)):
                        g.shape(curve([(x0 + abs(y - 850) * 0.8, y + 20), (x0 + 330, y - w / 2 + 40), (x1, y - w / 2 + 130), (x1, y + w / 2 + 130), (x0 + 330, y + w / 2 + 40)]), col, 9)
                for k in range(5):
                    if a < 0.24:
                        yy = 700 + 125 * k
                        g.line([(420 + 1500 * a, yy + 30), (1200, yy + 130)], 12 * (1 - a / 0.24) + 2, WHITE)
                splash(g, 1000, 1330, a - 0.07, 1.15, 14, 5)
            wide = min(1, t * 8)
            frog(g, 118, 1350, 0.9, (0.95 if a < 0.12 else lerp(0.95, 0, ease(a, 0.12, 0.06)), -0.4 * wide if a < 0.12 else 0.1), lerp(0.4, 0.0, wide), 1 + 0.12 * math.exp(-t * 7) * math.cos(t * 40), 1)

    def whoa(self, c, u, t):
        """Up comes the biggest fish in a thousand years, with Tyler stuck to its fin."""
        g = G(c, self.now)
        up = spring(t, 9.5, 5.0)
        y = lerp(2000, 885, up)
        with self.cam(c, 540, 900, lerp(1.12, 1.0, ease(t, 0, 0.35)), 20 * max(0, 1 - t * 2.2)):
            c.drawImage(cached("bank", bank), -120, -120)
            sp = max(-1.0, min(1.0, math.exp(-5 * t) * math.sin(9.5 * t + 0.6)))
            fish(g, 425, y, 1.22, self.now, 0.05 * math.sin(self.now * 5), 1 - 0.14 * sp, 1 + 0.20 * sp, ease(t, 0.45, 0.2), (lerp(0.0, 0.8, ease(t, 0.42, 0.12)), lerp(0.1, 0.0, ease(t, 0.42, 0.12))), math.sin(self.now * 16))
            # Tyler, hanging off the top fin by the rod
            sway = 0.16 * math.sin(self.now * 8)
            hx, hy = 862 + 26 * math.sin(self.now * 8), y - 520
            legs = 60 * math.sin(self.now * 24)

            def stick():
                r = rod(g, (hx + 150, hy + 34), (hx - 300, hy - 30), 26, 0.95)
                g.line(curve([r, (r[0] + 62, y - 160), (425 + 215, y + 92)], False), 6, WHITE, 3)
            tyler(g, hx + 50 * sway, hy + 690, 0.74, lerp(1.3, 1.0, ease(t, 0.1, 0.4)), hands=((hx - 118, hy + 14), (hx + 112, hy + 40)), behind=stick, sag=(-40, -40), look=-0.25, gaze=(-0.5, 0.2), mood="scream",
                  jaw=0.5 + 0.12 * math.sin(self.now * 40), pop=0.25 + 0.6 * math.exp(-t * 4), popto=(-0.1, -0.6), hair=0.6, shoes=False, feet=((-62 + legs, -20 - abs(legs) * 0.5), (62 + legs, -40 + abs(legs) * 0.5)), tilt=sway)
            # the front of the river, over the fish
            lip = [(x, 1395 + 20 * math.sin(x * 0.014 + self.now * 7)) for x in range(-160, 1300, 60)]
            g.shape(np.vstack([curve(lip, False), [(1300, 2200), (-160, 2200)]]), 0x2FB4F5, 10, ecol=0xDFF8FF)
            ripples(g, self.now)
            splash(g, 180, 1420, t - 0.02, 1.25, 13, 8)
            splash(g, 900, 1420, t - 0.05, 1.25, 13, 9)

    # ------------------------------------------------------------------ noises
    def sounds(self, m):
        SR = K.SR
        p = self.at("pull", "pulled")
        gone, leap = p + self.GONE, p + self.LEAP

        def slide(a, b, secs, wob=0.0, rate=9):                   # a slide whistle, or a spring if it wobbles
            u = np.arange(int(secs * SR)) / SR
            hz = a * (b / a) ** (u / secs) * (1 + wob * np.sin(2 * PI * rate * u) * np.exp(-u * 3))
            ph = 2 * PI * np.cumsum(hz) / SR
            return (np.sin(ph) + 0.25 * np.sin(2 * ph)) * np.minimum(1, u / 0.012) * np.minimum(1, (secs - u) / 0.05)

        def boing(t, hz=150, g=0.2):
            u = np.arange(int(0.65 * SR)) / SR
            ph = 2 * PI * np.cumsum(hz * (1 + 0.5 * np.sin(2 * PI * 13 * u) * np.exp(-u * 4)) * (1 + 0.5 * u)) / SR
            m.add(t, np.tanh(2 * np.sin(ph)) * np.exp(-u * 5), g)

        def water(t, g=0.3, secs=0.9):
            s = m.noise(secs, 350, 3500)
            m.add(t, s * np.exp(-np.linspace(0, 4, len(s))) * 2, g)
        # a bouncy oom-pah with a xylophone; it stops dead when something is down there
        stop, beat = self.at("pull", "something"), 60 / 168
        tune = [72, 76, 79, 76, 81, 79, 76, None, 74, 77, 79, 77, 76, 74, 72, None]
        for a, b in ((0.0, stop), (leap, self.dur)):
            k, t = 0, a
            while t < b - 0.05:
                if k % 2 == 0:
                    m.add(t, m.tone(130.8 if k % 4 == 0 else 98.0, 0.3, 11, (1, 0.5, 0.2)), 0.17, m.music)
                else:
                    for q in (329.6, 392.0, 523.3):
                        m.add(t, m.tone(q, 0.14, 26, (1, 0.3)), 0.035, m.music)
                if tune[k % 16]:
                    m.add(t, m.tone(440 * 2 ** ((tune[k % 16] - 69) / 12), 0.3, 15, (1, 0, 0.3)), 0.07, m.music)
                k, t = k + 1, t + beat / 2
        m.thud(0.16, 0.35, 90)
        boing(0.16, 170, 0.13)
        m.whoosh(0.30, 0.22)
        m.sfx(0.60, "ui_drop_1", 0.2)
        water(0.60, 0.10, 0.4)
        for f, d in ((2093, 0), (3136, 0.05)):                    # ting
            m.add(self.at("rod", "backwards") + 0.05 + d, m.tone(f, 0.7, 7, (1, 0.2)), 0.07)
        for k in range(4):
            m.add(self.S["pull"] - 0.05 + 0.13 * k, slide(300 + 60 * k, 620 + 80 * k, 0.07), 0.06)
        m.add(stop, slide(75, 58, p - stop, 0.05, 6), 0.32)       # something big
        m.add(stop + 0.12, m.tone(700, 0.12, 22), 0.12)
        m.thud(p + self.TUG, 0.5, 80)
        boing(p, 220, 0.16)
        m.add(p + 0.05, slide(260, 1150, self.GONE - 0.07, 0.03, 16), 0.09)
        m.sfx(gone, "ui_pop_1", 0.35)
        m.whoosh(gone - 0.08, 0.38)
        water(gone + 0.09, 0.26, 0.6)
        water(leap, 0.42, 1.1)
        m.thud(leap, 0.5, 55)
        for k, q in enumerate((392, 523.3, 659.3, 784)):           # ta-da
            m.add(leap + 0.30 + (0.09 if k else 0), m.tone(q, 0.6, 5, (1, 0.6, 0.4, 0.2)), 0.07)


def bobber(g, x, y, s=1.0):
    with g.at(x, y, s):
        g.line([(0, -58), (0, 40)], 9, INK)
        g.shape(oval(0, 0, 34, 34), 0xFF4438, 8, inside=lambda: g.shape(lines([(-60, 4), (60, 4), (60, 60), (-60, 60)]), WHITE, 7))


def star(g, x, y, r, rot=0.0):
    k = np.arange(8) * PI / 4 + rot
    rr = np.where(np.arange(8) % 2 == 0, r, r * 0.2)
    g.shape(np.stack([x + rr * np.cos(k), y + rr * np.sin(k)], 1), WHITE, 6, ecol=0xFFC02E)


def burst(g, x, y, t):
    """A jagged flash behind someone who has just had a shock."""
    n = 22
    k = np.arange(n) * 2 * PI / n + 0.1
    r = np.where(np.arange(n) % 2 == 0, 640, 400) * min(1, 0.5 + t * 6)
    g.shape(np.stack([x + r * np.cos(k), y + r * np.sin(k)], 1), 0xFFE14A, 12, 0xFF9B2F, (0, -30))


if __name__ == "__main__":
    Film.main()
