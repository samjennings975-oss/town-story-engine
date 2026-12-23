"""EVERY WISH COMES TRUE: an "In this town" story in the grown-up cartoon look (the same style as dylan_lies.py).

    .venv/bin/python tools/every_wish.py --sheet sheet.jpg       every option is in the note at the top of tools/short_kit.py

Every wish comes true, but it is taken from someone you love. Mum wishes Jude better, and Rosie falls ill; Jude wishes Rosie
better, and Mum won't wake; Rosie reaches for the candle. The last picture has no words: Mum is back, and his chair is empty.
Can be used again: candle, flame, smoke, sparks and stream (wish light), dog, bed + ward (hospital), eye_test, table, and the family
in teen_look.py (jude, rosie, mam, gran).
"""
import math
import os
import sys
from contextlib import contextmanager

import numpy as np
import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dylan_lies as D
import short_kit as K
import teen_look as T
import pendulum_video as V
from cartoon_look import G, curve, lines, oval, paint
from dylan_lies import cached, down, mix, place, shade, words
from pendulum_video import ease, lerp

W, H, PI, INK, E = V.W, V.H, math.pi, T.INK, T.E
GOLD, FIRE = 0xFFD76A, 0xFFB45A

JUDE = T.jumper(0xC98A2E, 0x94601E)
JUDE_KID = T.jumper(0xC98A2E, 0x94601E, 122)
ROSIE = T.jumper(0xC84A5A, 0x90303F, 120, 0xF2D9B0)
ROSIE_UP = T.jumper(0xC84A5A, 0x90303F, 120, 0xF2D9B0, False)
JUDE_UP, MUM_UP = T.jumper(0xC98A2E, 0x94601E, arms=False), T.jumper(0x3F7A78, 0x2A5557, 160, arms=False)
MUM = T.jumper(0x3F7A78, 0x2A5557, 160)
GRAN = T.jumper(0x8A6A9A, 0x634A72, 162)
GRAN_UP = T.jumper(0x8A6A9A, 0x634A72, 162, arms=False)
GOWN = T.jumper(0xA9CFD2, 0x7FA6B0, 176)
GOWN_KID = T.jumper(0xA9CFD2, 0x7FA6B0, 114)
NIGHTIE = T.jumper(0x8C98C4, 0x66719C, 158)


# ------------------------------------------------------------------ candles and wishes
def flame(c, x, y, s, t, a=1.0):
    """x, y is the wick."""
    if a <= 0.02:
        return
    lean = 7 * math.sin(t * 7.3) + 4 * math.sin(t * 17)
    tall = (1 + 0.08 * math.sin(t * 13)) * a
    T.glow(c, x, y - 40 * s, 330 * s, FIRE, 0.75 * a)
    g = G(c, 0, 0)
    with g.at(x, y, s):
        for w, h, col in ((25, 104, 0xFF8A2E), (17, 76, 0xFFC94A), (9, 44, 0xFFF6D8)):
            g.shape(curve([(0, 8), (w * a, -h * 0.22), (w * 0.55 + lean * 0.4, -h * 0.62 * tall), (lean, -h * tall), (-w * 0.55 + lean * 0.4, -h * 0.62 * tall), (-w * a, -h * 0.22)]), col, 0)


def candle(g, x, y, s, h=230, col=0xD8344A, w=26):
    """x, y is the middle of the bottom. Returns where the wick is."""
    with g.at(x, y, s):
        def twist():
            for k in range(-1, int(h / 44) + 2):
                g.shape(np.array([(-w - 6, -44 * k), (w + 6, -44 * k - 36), (w + 6, -44 * k - 56), (-w - 6, -44 * k - 20)], float), col, 0)
        g.shape(lines([(-w, 0), (w, 0), (w, -h), (-w, -h)]), 0xF6EEE2, E, 0xC9BCB4, (-9, 0), inside=twist)
        g.shape(curve([(-w - 3, -h - 4), (0, -h - 12), (w + 3, -h - 4), (w + 4, -h + 26), (w - 8, -h + 58), (w - 16, -h + 22), (2, -h + 18), (-10, -h + 40), (-w + 2, -h + 20)]), 0xF6EEE2, 5)
        g.line([(0, -h - 8), (0, -h - 30)], 6, 0x2A2433, 0)
        q = g.map([(0, -h - 26)])[0]
    return float(q[0]), float(q[1])


def smoke(c, x, y, s, t, a=1.0):
    if t <= 0 or a <= 0:
        return
    for w, al in ((26, 0.10), (12, 0.20), (4, 0.42)):
        p = skia.Path()
        for k in range(30):
            q = k / 29
            if q > t * 0.9:
                break
            pt = (x + s * 46 * q ** 0.7 * math.sin(q * 8 - t * 2.6), y - 470 * s * q)
            p.moveTo(*pt) if k == 0 else p.lineTo(*pt)
        z = paint(0xD8DDF0, w * s, al * a * min(1, max(0, 2.6 - t * 0.6)))
        z.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, w * 0.35))
        c.drawPath(p, z)


def spark(c, x, y, r, a):
    T.glow(c, x, y, r * 6, GOLD, 0.5 * a)
    c.drawCircle(x, y, r, paint(0xFFF6D0, 0, min(1, a)))


def burst(c, x, y, t, n=60, power=1.0, seed=3):
    """The wish leaves the candle."""
    if not 0 < t < 2.2:
        return
    r = np.random.default_rng(seed)
    for _ in range(n):
        a, v, z = r.uniform(-PI, 0), r.uniform(250, 1150) * power, r.uniform(3, 9)
        q = 1 - math.exp(-2.2 * t)
        spark(c, x + math.cos(a) * v * q * 0.8 + 20 * math.sin(t * 5 + v), y + math.sin(a) * v * q - 60 * t, z * (1 - t / 2.4), 1 - t / 2.2)


def stream(c, a, b, u, t, bow=-260, n=64, seed=5):
    """Light being taken from a and given to b. u is how much of it has got going, 0 to 1."""
    r = np.random.default_rng(seed)
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + bow)
    for k in range(n):
        q, z, o = (k / n + t * 0.75) % 1, r.uniform(3, 8), r.normal(0, 26, 2)
        if q > u * 1.02 or u <= 0:
            continue
        i = 1 - q
        w = math.sin(PI * q) * 1.0 + 0.35
        spark(c, i * i * a[0] + 2 * i * q * m[0] + q * q * b[0] + o[0] * w, i * i * a[1] + 2 * i * q * m[1] + q * q * b[1] + o[1] * w, z, 0.5 + 0.5 * math.sin(PI * q))


@contextmanager
def faded(c, a):
    c.saveLayerAlpha(None, int(255 * min(1, max(0, a))))
    yield
    c.restore()


# ------------------------------------------------------------------ things
def dog(g, x, y, s, t, happy=True):
    """Biscuit, sitting down. x, y is the middle of his head."""
    f, f2, cr = 0xD9944A, 0xA8662E, 0xF6E4C4
    with g.at(x, y, s):
        a = 0.5 * math.sin(t * 15) if happy else 0.2
        with g.at(120, 420, rot=a * 0.6):
            g.line(curve([(0, 0), (70, -30), (104, -110)], False), 40, f, 6)
        g.shape(curve([(-70, 90), (70, 90), (126, 260), (150, 430), (110, 480), (-110, 480), (-150, 430), (-126, 260)]), f, E, f2, (-16, -4), inside=lambda: g.shape(oval(0, 250, 62, 140), cr, 0))
        for sx in (-1, 1):
            g.shape(curve([(sx * 22, 300), (sx * 74, 300), (sx * 78, 440), (sx * 88, 486), (sx * 18, 486), (sx * 26, 430)]), cr if sx < 0 else f, E, f2 if sx > 0 else 0xD6BE98, (-8, 0))
        g.shape(curve([(-86, 84), (0, 116), (86, 84), (90, 118), (0, 154), (-90, 118)]), 0xC8303E, 5, 0x8E2030, (-4, -6))
        g.shape(oval(0, 160, 25, 25), 0xF2C64A, 5)
        with g.at(0, 0, rot=0.06 * math.sin(t * 4)):
            g.shape(curve([(0, -130), (84, -110), (116, -30), (96, 60), (50, 112), (0, 122), (-50, 112), (-96, 60), (-116, -30), (-84, -110)]), f, E, f2, (-14, -6),
                    inside=lambda: g.shape(curve([(-16, -140), (16, -140), (26, -20), (74, 40), (60, 130), (-60, 130), (-74, 40), (-26, -20)]), cr, 0))
            for sx in (-1, 1):
                g.shape(curve([(sx * 62, -122), (sx * 116, -112), (sx * 156, -10), (sx * 146, 70), (sx * 104, 62), (sx * 96, -20)]), f2, E, 0x7A4620, (-8, -4))
                g.shape(oval(sx * 48, -22, 17, 20), INK, 0)
                g.shape(oval(sx * 48 - 5, -29, 6, 6), 0xFFFFFF, 0)
                g.line(curve([(sx * 30, -62), (sx * 48, -72), (sx * 66, -60)], False), 5, f2)
            if happy:
                g.shape(curve([(-18, 70), (18, 70), (20, 112), (0, 128), (-20, 112)]), 0xE8707A, 5)
            g.line(curve([(-44, 58), (-22, 76), (0, 62), (22, 76), (44, 58)], False), 5.5, INK)
            g.shape(curve([(-26, 16), (26, 16), (18, 40), (0, 52), (-18, 40)]), 0x2A2030, 4)


def specs(col=0x3A4FA0, lift=0.0, rot=0.0, x=0.0):
    def hat(g):
        with g.at(x, -4 - lift, rot=rot):
            for sx in (-1, 1):
                q = oval(sx * 53, 10, 50, 46)
                g.c.drawPath(g.path(q), paint(0xE4F2FF, 0, 0.38))
                g.line(np.vstack([q, q[:1]]), 11, col, 3)
                g.line([(sx * 102, 4), (sx * 120, -4)], 9, col, 3)
            g.line(curve([(-6, 4), (0, 0), (6, 4)], False), 9, col, 3)
    return hat


def holding(x, y, s, sleeve, w, left, right=None):
    """hands() for somebody drawn at x, y, s in a jumper with arms=False: both arms go to a place in the picture."""
    def draw(g, L):
        for sx, (px, py) in ((-1, left), (1, right or left)):
            hx, hy, kid = (px - x) / (s * L["wide"]) + sx * 16, (py - y) / s, w < 140
            low = max(hy + 30, 520 if kid else 640)
            g.line(curve([(sx * (w - 32), 312 if kid else 330), (sx * (w + 4), (312 + low) / 2), (sx * (w - 20), low), (hx + sx * 24, hy + 26)], False), 46 if kid else 72, sleeve, E)
    return draw


# ------------------------------------------------------------------ places
def night_town(c):
    D.town(c)
    c.drawPaint(skia.Paint(Color=V.rgb(0x4A5AA8), BlendMode=skia.BlendMode.kMultiply))
    for x, y in D.WINDOWS:
        T.glow(c, x, y, 70, 0xFFC46B, 0.9)


def ward(day):
    """A hospital room: window on the right, where the bed doesn't hide it."""
    def draw(c):
        down(c, *((0xCFE6E4, 0x9CC4C4) if day else (0x223A56, 0x16243C)))
        g = G(c, 0, 1)
        g.shape(lines([(-200, 700), (1300, 700), (1300, 728), (-200, 728)]), 0x7FB0B4 if day else 0x2E4A66, 0)
        g.shape(lines([(650, 130), (1010, 130), (1010, 560), (650, 560)]), 0xF1F1F6 if day else 0x54688C, 7)
        a, b = (0x8FD0F4, 0xFFF0C0) if day else (0x1A2A5C, 0x43609A)

        def sky():
            q = g.map([(650, 130), (1010, 560)])
            c.drawRect(skia.Rect.MakeLTRB(*q[0], *q[1]), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 130), (0, 560)], [V.rgb(a), V.rgb(b)])))
            T.glow(c, 880, 260, 260, 0xFFF3B0 if day else 0xCFE0FF, 0.9)
            c.drawCircle(880, 260, 46, paint(0xFFFBE0 if day else 0xEAF2FF))
            g.shape(curve([(600, 540), (740, 490), (900, 520), (1040, 480), (1040, 620), (600, 620)]), 0x6FA86A if day else 0x14204A, 0)
        g.shape(lines([(676, 156), (984, 156), (984, 534), (676, 534)]), a, 5, inside=sky)
        g.line([(830, 156), (830, 534)], 11, 0xF1F1F6 if day else 0x54688C, 3)
        for k in range(6):                                        # the curtain
            x = -40 + 46 * k
            g.shape(curve([(x, -60), (x + 50, -60), (x + 58, 700), (x + 48, 1500), (x + 2, 1500), (x + 8, 700)]), 0x8CC0BE if day else 0x2C4C62, 5, 0x6FA5A6 if day else 0x203A4E, (-14, 0))
        g.line([(-200, 60), (1300, 60)], 12, 0xB8C4CC if day else 0x4A5C78, 4)
        if day:
            T.beam(c, 880, 120, -100, 700, 1900, 0xFFF0C0, 0.6)
    return draw


def monitor(c, x, y, s, t, strong=1.0):
    g = G(c, 0, 1)
    with g.at(x, y, s):
        g.line([(0, 90), (0, 900)], 16, 0x8A98A8, 5)
        g.shape(lines([(-130, -100), (130, -100), (130, 100), (-130, 100)]), 0xC8D2DC, E, 0x94A2B2, (-10, -8))
        g.shape(lines([(-110, -80), (110, -80), (110, 80), (-110, 80)]), 0x0A1A22, 5)
        pts, head = [], (t * 0.55) % 1
        for k in range(90):
            q = k / 89
            b = (q * 2.0) % 1
            h = 0.0
            for m, w, a in ((0.42, 0.02, -0.25), (0.48, 0.018, 1.0), (0.54, 0.02, -0.4), (0.7, 0.05, 0.2)):
                h += a * math.exp(-((b - m) / w) ** 2)
            pts.append((-104 + 208 * q, 8 - 62 * strong * h))
        q = g.map(pts)
        for k in range(89):
            age = (head - k / 89) % 1
            c.drawLine(*map(float, q[k]), *map(float, q[k + 1]), paint(0x6BFF9A if strong > 0.5 else 0xFF6B5A, 6 * s, max(0.08, 1 - 1.25 * age)))
        T.glow(c, x, y, 220 * s, 0x6BFF9A if strong > 0.5 else 0xFF6B5A, 0.28)


def eye_test(c):
    down(c, 0xD8E6DC, 0xA9C4BC)
    g = G(c, 0, 1)
    g.shape(lines([(190, 90), (890, 90), (890, 1010), (190, 1010)]), 0xFBFAF2, 8, 0xC9CFC6, (-10, -10))
    for y, sz, txt in ((250, 200, "W"), (450, 140, "I S"), (610, 100, "H E S"), (740, 74, "C O M E"), (850, 54, "T R U E N O"), (935, 40, "W A S K M U M")):
        words(c, txt, 540, y, sz, 0x23212E)
    for x in (30, 1020):
        g.shape(lines([(x - 90, 200), (x + 90, 200), (x + 90, 660), (x - 90, 660)]), 0x9A7A5A, 6)
        for k in range(4):
            g.shape(oval(x, 260 + 110 * k, 62, 26), 0xE8DCC8, 5)
            words(c, "O O", x, 252 + 110 * k, 60, (0x3A4FA0, 0xA83A4A, 0x2A2433, 0x3E7A58)[k])


def hallway(c):
    """Coats on hooks, at night."""
    down(c, 0x2E2A4E, 0x17152E)
    g = G(c, 0, 1)
    for x in range(-200, 1300, 120):
        c.drawRect(skia.Rect.MakeXYWH(x, -200, 56, 2300), paint(0x3A3560, 0, 0.5))
    g.shape(lines([(-200, 300), (1300, 300), (1300, 372), (-200, 372)]), 0x6A4A42, 6, 0x4A3230, (0, -10))
    for x, a, b, ln in ((190, 0x4A5A7A, 0x323E58, 900), (900, 0x7A4A3A, 0x54302A, 760)):
        g.line(curve([(x, 330), (x + 26, 372), (x, 392)], False), 10, 0xC8A050, 4)
        g.shape(curve([(x - 40, 400), (x + 40, 400), (x + 130, 480), (x + 160, 400 + ln), (x, 430 + ln), (x - 160, 400 + ln), (x - 130, 480)]), a, E, b, (-24, 0))
        g.line([(x, 410), (x, 420 + ln)], 5)


def mums_coat(c, sway=0.0):
    g = G(c, 0, 1)
    with g.at(545, 330, rot=sway):
        g.line(curve([(0, 0), (28, 44), (0, 66)], False), 11, 0xC8A050, 4)
        g.shape(curve([(-52, 70), (52, 70), (190, 170), (236, 700), (250, 1300), (0, 1330), (-250, 1300), (-236, 700), (-190, 170)]), 0x3F7A78, E, 0x2A5557, (-34, 0))
        g.shape(np.array([(-52, 70), (0, 100), (-30, 330), (-130, 200)], float), 0x4E8F8C, E)
        g.shape(np.array([(52, 70), (0, 100), (30, 330), (130, 200)], float), 0x356A69, E)
        g.line([(0, 330), (0, 1320)], 5)
        for y in (430, 580, 730):
            T.dot(g, 26, y, 13, 0xE8C878)
        g.shape(lines([(-200, 760), (-56, 760), (-56, 800), (-200, 800)]), 0x356A69, 5)
        g.shape(lines([(60, 760), (210, 760), (210, 800), (60, 800)]), 0x356A69, 5)


def bed(c, film, who, wear, x=600, tint=0xFFFFFF, rim=None, side=1, home=False, seed=1, draw_hands=None, y=720, s=1.0, **face):
    """Somebody in bed, seen from its foot. Draw anyone standing beside it first."""
    g = G(c, 0, 1)
    if home:
        g.shape(curve([(x - 400, 1300), (x - 400, 470), (x - 250, 390), (x, 350), (x + 250, 390), (x + 400, 470), (x + 400, 1300)]), mix(0x8A5A3E, 0x3A2E50, 0.35), 8, mix(0x5E3A2C, 0x241C38, 0.35), (-18, -10))
    else:
        for yy in (420, 520, 620):
            g.line([(x - 360, yy), (x + 360, yy)], 16, 0xB9C6D0, 5)
        for sx in (-1, 1):
            g.line([(x + sx * 366, 380), (x + sx * 366, 1300)], 26, 0xC9D6DE, 6)

    def soft(k):
        q = G(k, 0, 1)
        q.shape(curve([(x - 330, 640), (x - 290, 520), (x - 100, 545), (x + 100, 545), (x + 290, 520), (x + 330, 640), (x + 340, 860), (x + 280, 960), (x, 930), (x - 280, 960), (x - 340, 860)]), 0xF4F2F6, 7, 0xC4C8DC, (-14, -18))
        q.line(curve([(x - 290, 560), (x - 230, 620), (x - 220, 690)], False), 4, 0xB4B8D0)
        q.line(curve([(x + 280, 900), (x + 220, 850), (x + 200, 800)], False), 4, 0xB4B8D0)
    T.lit(c, soft, tint, None)
    film.who(c, who, x, y, s, wear, tint, rim, side, 0.0, seed=seed, **face)
    breathe = 7 * math.sin(film.now * 2.0 + seed)

    def cover(k):
        q = G(k, 0, 1)
        a, b = (0x7A6AA8, 0x54487E) if home else (0x7FB6C6, 0x5A8CA2)
        q.shape(curve([(x - 370, 1090 + breathe), (x - 150, 1050 + breathe), (x, 1040 + breathe), (x + 150, 1050 + breathe), (x + 370, 1090 + breathe), (x + 470, 1500), (x + 760, 3600), (x - 760, 3600), (x - 470, 1500)]), a, 7, b, (-26, -10))
        q.shape(curve([(x - 374, 1080 + breathe), (x - 150, 1036 + breathe), (x, 1026 + breathe), (x + 150, 1036 + breathe), (x + 374, 1080 + breathe), (x + 396, 1170 + breathe), (x, 1120 + breathe), (x - 396, 1170 + breathe)]), 0xF4F2F6, 7, 0xC4C8DC, (-6, -16))
        for p in ([(x - 220, 1230), (x - 260, 1500), (x - 240, 1900)], [(x + 60, 1200), (x + 90, 1500), (x + 60, 1900)], [(x + 270, 1260), (x + 330, 1560), (x + 340, 1900)]):
            q.line(curve(p, False), 5, b)
    T.lit(c, cover, tint, None, dim=0.6, below=1250)


def table(c, y=1230, col=0x7A4E3A, col2=0x54342C):
    g = G(c, 0, 1)
    g.shape(np.array([(-60, y), (1140, y), (1300, y + 1000), (-220, y + 1000)], float), col, 7)
    for k in range(5):
        g.line([(60 + 240 * k, y + 8), (-60 + 300 * k, y + 700)], 4, col2)


def cake(c, g, x, y, s, t, melt, lit=1.0):
    """melt goes from 0 to 1: how far the candles have burnt down."""
    with g.at(x, y, s):
        g.shape(oval(0, 10, 330, 56), 0xF1F1F6, 7, 0xB4B6CC, (0, -12))
        g.shape(np.vstack([curve([(-260, -210), (-262, -90), (-250, 0)], False), curve([(-250, 0), (0, 42), (250, 0)], False), curve([(250, 0), (262, -90), (260, -210)], False)]), 0x8A4E3A, 7, 0x5E3228, (-24, 0))
        g.shape(curve([(-262, -216), (-130, -262), (0, -270), (130, -262), (262, -216), (264, -150), (226, -100), (190, -150), (140, -130), (96, -76), (50, -136), (-6, -126), (-60, -70), (-104, -132), (-160, -120), (-206, -84), (-262, -150)]), 0xF6D3DC, 7, 0xD69AAE, (-14, -12))
        g.shape(oval(0, -212, 246, 46), 0xFBE4EA, 0)
    tips = []
    for k, dx in enumerate((-160, -80, 0, 80, 160)):
        h = lerp(170, 26, min(1, melt * (1 + 0.12 * math.sin(k * 5))))
        yy = y - s * (212 + 18 * math.cos(dx / 110) - 14)
        with g.at(x + s * dx, yy):
            g.shape(oval(0, 0, 20 + 26 * melt, 7 + 6 * melt), 0xF6EEE2, 4)
        tips.append(candle(g, x + s * dx, yy, s * 0.8, h, (0xD8344A, 0x3A7AC8, 0xE0A030, 0x4A9A5A, 0x9A4AA8)[k], 15))
    for k, (a, b) in enumerate(tips):
        flame(c, a, b, 0.62 * s, t + k * 0.7, lit)


# ------------------------------------------------------------------ the video
class Film(D.Film):
    SCRIPT = [
        ("hook", "In this town, every wish comes true.", 0.42),
        ("but", "But it's taken from someone you love.", 0.85),
        ("dog", "When I was six, I wished for a dog.", 0.45),
        ("gone", "The next day, my best friend's dog was gone.", 0.75),
        ("specs", "When I was ten, I wished I didn't need glasses.", 0.45),
        ("nan", "The next day, my nan went blind.", 0.95),
        ("nobody", "So now, nobody makes a wish.", 0.45),
        ("cake", "On birthdays, we just watch the candles burn.", 0.75),
        ("sick", "Then last winter, I got sick.", 0.45),
        ("doctor", "The doctors said I wouldn't last the night.", 0.70),
        ("fine", "But in the morning, I was fine.", 0.40),
        ("miracle", "Everyone called it a miracle.", 0.70),
        ("rosie", "Then my little sister collapsed.", 0.55),
        ("same", "Same illness. Same bed.", 0.80),
        ("candle", "That night, I found a candle in Mum's coat.", 0.60),
        ("mum", "She'd made a wish for me.", 0.50),
        ("taken", "And it was taken from Rosie.", 0.90),
        ("lit", "I couldn't lose her. So I lit it again.", 1.15),
        ("ran", "By morning, Rosie was running around, laughing.", 0.60),
        ("wake", "But Mum wouldn't wake up.", 1.10),
        ("told", "I told Rosie everything. And she reached for the candle.", 0.60),
        ("back", "Don't worry, she said. I'll wish Mum back.", 0.85),
        ("last", "And then I remembered who Rosie loves the most.", 4.60),
    ]
    SCENES = []
    CUTS = [("hook", "blow"), ("but-0.15", "someone"), ("dog-0.25", "biscuit"), ("gone-0.15", "lost"), ("specs-0.25", "chart"), ("nan-0.15", "blind"), ("nobody-0.3", "party"), ("cake+0.5", "burn"),
            ("sick-0.25", "ill"), ("doctor-0.15", "bad_news"), ("fine-0.2", "better"), ("miracle-0.1", "cheer"), ("rosie-0.2", "teddy"), ("same-0.2", "same_bed"), ("candle-0.25", "coat"),
            ("candle:candle-0.15", "found"), ("mum-0.2", "mums_wish"), ("taken-0.2", "from_rosie"), ("lit-0.25", "match"), ("ran-0.25", "laughing"), ("wake-0.2", "asleep"), ("told-0.3", "tell"),
            ("told:reached-0.2", "reach"), ("back-0.2", "sweet"), ("last-0.2", "realise"), ("last:loves-0.12", "loves")]
    THUMB = ("back:wish", "ONE WISH", "WHO PAYS?")

    def __init__(self):
        K.Maths.__init__(self)
        end = self.E["last"]
        self.puff = end + 0.55                                    # she blows it out
        self.wide = self.puff + 1.0                               # and this is what is left
        self.black = self.dur - 0.35
        marks = [(self.when(a), f) for a, f in self.CUTS] + [(self.wide, "empty_chair")]
        self.cuts = [(max(0.0, a) if k else 0.0, b, f) for k, ((a, f), b) in enumerate(zip(marks, [m[0] for m in marks[1:]] + [self.dur]))]
        assert all(a < b for a, b, _ in self.cuts), self.cuts

    # ---- how it works
    def blow(self, c, u, t):
        """The first frame is a flame and a face. He blows it out on "wish", and the wish flies off over the town."""
        out = self.since("hook", "wish") - 0.12
        puff, lit = ease(out, -0.30, 0.16), 1 - ease(out, -0.05, 0.10)
        with self.cam(c, 540, 900, lerp(1.22, 1.0, ease(t, 0.0, 1.6)), 2):
            place(c, "night_blur", night_town, 7, 0, 40, 1.3)
            warm = max(0.12, lit)
            smile = out > 0.4
            self.who(c, "jude", 540, 690 + 24 * puff * (1 - ease(out, 0.25, 0.3)), 1.25, JUDE_UP, mix(0x7A86C4, 0xFFE2C0, max(warm, 0.8 * ease(out, 0.0, 0.2) * (1 - ease(out, 0.4, 1.4)))), 0xFFB45A if lit > 0.4 else 0x8FA6FF, 1, 0.55, wide=11, seed=2, hands=holding(540, 690, 1.25, 0xC98A2E, 180, (540, 1310)),
                     mood="smile" if smile else "blow" if puff > 0.3 else "flat", gaze=(0, 0.8 * (1 - ease(out, 0.35, 0.2)) - 0.35 * ease(out, 0.35, 0.2)), worry=0.4)
            g = G(c, self.now, 1)
            x, y = candle(g, 540, 1350, 1.15, 210)
            T.fist(g, 540, 1310, T.LOOKS["jude"], 0.0, 1.15)
            flame(c, x + 26 * puff * lit, y, 1.25, self.now, lit)
            smoke(c, x, y - 8, 1.0, out)
            burst(c, x, y - 40, out, 90, 1.25)

    def someone(self, c, u, t):
        """It leaves Mum, and he gets it."""
        k = ease(self.since("but", "taken"), -0.1, 0.35)
        dark = ease(self.since("but", "someone"), -0.05, 0.9)
        with self.cam(c, 540, 880, lerp(1.0, 1.08, u)):
            place(c, "night_blur", night_town, 7, 0, 40, 1.3)
            T.glow(c, 760, 900, 620, GOLD, 0.35 * k)
            with faded(c, 1 - 0.82 * dark):
                self.who(c, "mam", 300, 740, 1.0, MUM, mix(0xE8D8E4, 0x46507E, dark), 0x8FA6FF, -1, 0.6, wide=8, seed=1, mood="smile" if k < 0.3 else "sad", worry=lerp(0.3, 1.0, k), gaze=(0.7 * (1 - k), 0.1), turn=0.3 * (1 - k))
            self.who(c, "jude", 760, 800, 1.1, JUDE, mix(0x9AA4DC, 0xFFE8C0, k), mix(0x8FA6FF, GOLD, k), -1, 0.55, wide=11, seed=2, mood="smile" if dark < 0.75 else "flat", worry=lerp(0.3, 1.0, dark), gaze=(lerp(0, -0.9, ease(dark, 0.6, 0.3)), 0), turn=-0.4 * ease(dark, 0.6, 0.3))
            stream(c, (300, 900), (760, 1010), k * (1 - ease(dark, 0.85, 0.15)), self.now)
        shade(c, 0x05030C, 0.18 * dark)

    # ---- two wishes
    def biscuit(self, c, u, t):
        with self.cam(c, 540, 930, lerp(1.0, 1.08, u)):
            place(c, "garden", D.garden, 5)
            pop = V.pop(self.since("dog", "wished"), -0.05, 0.4)
            self.who(c, "jude_kid", 330, 740, 1.0, JUDE_KID, 0xFFF4E0, 0xFFF3B0, 1, 0.25, seed=2, mood="laugh" if pop > 0.3 else "smile", gaze=(0.75 * min(1, pop), 0.25), turn=0.4 * min(1, pop), worry=0.25, blush=0.6, tilt=0.06 * pop)
            if pop > 0.02:
                T.lit(c, lambda k: dog(G(k, self.now, 1), 735, 1360 - 420 * pop, 1.12, self.now), 0xFFF4E0, 0xFFF3B0, 1, 9, 0.2)
            burst(c, 735, 1000, self.since("dog", "wished"), 60, 0.8)
        T.glow(c, 860, 150, 900, 0xFFF3B0, 0.3)

    def lost(self, c, u, t):
        """Same dog, same collar."""
        with self.cam(c, 540, lerp(880, 960, ease(u, 0, 1)), lerp(1.0, 1.16, ease(u, 0, 1))):
            place(c, "town_blur", D.town, 7, 0, 150, 1.55)

            def poster(g, L):
                for sx in (-1, 1):
                    g.line(curve([(sx * 92, 312), (sx * 140, 420), (sx * 176, 550)], False), 46, 0x4A6A9A, E)
                with g.at(0, 500, 0.86, rot=-0.04 + 0.012 * math.sin(self.now * 3)):
                    g.shape(lines([(-190, -250), (190, -250), (190, 250), (-190, 250)]), 0xF6F1E4, E, 0xC9BCA8, (-8, -8))
                    q = g.map([(0, -196), (0, 206)])
                    words(g.c, "LOST", q[0][0], q[0][1], 82 * g.k, 0xC8303E, -2.3)
                    g.shape(lines([(-150, -140), (150, -140), (150, 160), (-150, 160)]), 0x8FC4E0, 5, inside=lambda: dog(g, 0, 0, 0.8, 0, False))
                    words(g.c, "BISCUIT", q[1][0], q[1][1], 58 * g.k, 0x23212E, -2.3)
                for sx in (-1, 1):
                    with g.at(sx * 172, 540, sx=-sx):
                        T.fist(g, 0, 0, L, 0.1, 0.72)
            self.who(c, "tom_kid", 540, 560, 1.14, T.jumper(0x4A6A9A, 0x324A70, 124, arms=False), 0xE8C8D8, 0xFFA066, -1, 0.3, seed=3, hands=poster, mood="sad", worry=1.15, gaze=(0, 0.1), open_=0.9)
            g = G(c, 0, 1)
            q = (self.now * 0.6) % 1
            with g.at(472, 690 + 90 * q, 1.2):
                g.shape(curve([(0, -14), (9, 4), (0, 13), (-9, 4)]), 0xCFE8FF, 3)

    def chart(self, c, u, t):
        """The letters come into focus as the glasses fly off."""
        f = self.since("specs", "need")
        k = ease(f, -0.05, 0.3)
        with self.cam(c, 540, 900, lerp(1.0, 1.06, u)):
            place(c, "chart_blur", eye_test, 16)
            if k > 0:
                with faded(c, k):
                    place(c, "chart", eye_test)
            up = max(0.0, f)
            hat = specs(lift=0 if f < 0 else 900 * up - 700 * up * up, rot=6 * up, x=520 * up)
            self.who(c, "jude_kid", 540, 960, 1.2, JUDE_KID, 0xF4F0E8, 0xFFF3C0, -1, 0.35, seed=4, hat=hat, mood="flat" if f < 0 else "laugh", worry=lerp(0.9, 0.1, k), open_=lerp(0.55, 1.12, k), gaze=(0, lerp(0, -0.35, k)), tilt=0.05 * k)
            burst(c, 540, 1040, f, 60, 0.8, 6)

    def blind(self, c, u, t):
        k = ease(self.since("nan", "went"), 0.05, 0.5)
        with self.cam(c, 540, 860, lerp(1.0, 1.2, ease(u, 0, 1))):
            place(c, "nan_room", D.nan_room, 4)

            def hand(g, L):
                r = ease(k, 0.5, 0.5)
                x, y = 200 + 20 * math.sin(self.now * 3), lerp(600, 330, r) + 14 * math.sin(self.now * 4.3)
                g.line(curve([(-132, 330), (-176, 560), (-166, 1300)], False), 74, 0x8A6A9A, E)
                g.line(curve([(130, 330), (176, 520), (x + 10, y + 70)], False), 66, 0x8A6A9A, E)
                with g.at(x, y, 0.86, rot=0.1):
                    for fx, ln in ((-28, 56), (-9, 68), (10, 66), (28, 52)):
                        g.line([(fx, -10), (fx * 1.5, -10 - ln)], 19, L["skin"], 5)
                    g.line([(-26, 24), (-62, -4)], 19, L["skin"], 5)
                    g.shape(curve([(-38, -22), (0, -32), (38, -22), (34, 34), (0, 50), (-34, 34)]), L["skin"], 5, L["skin2"], (-6, -4))
                    g.shape(lines([(-34, -24), (34, -24), (30, 0), (-30, 0)]), L["skin"], 0)
            face = dict(mood="smile" if k < 0.3 else "part", worry=lerp(0.2, 1.1, k), gaze=(0.1 * math.sin(self.now), lerp(0.1, -0.15, k)))
            args = (500, 780, 1.24, GRAN_UP, mix(0xFFEBD0, 0x9AA0C4, k), 0xFFD9A0, -1, 0.45)
            self.who(c, "gran" if k < 0.45 else "gran_blind", *args, seed=1.2, hands=hand, **face)
            stream(c, (430, 780), (-60, 420), ease(self.since("nan", "went"), 0, 0.3) * (1 - ease(t, 2.6, 0.4)), self.now, -160, 40)
        r = lerp(1500, 520, k)                                    # the dark closes in
        c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((540, 800), r, [V.rgb(0x03030A, 0), V.rgb(0x03030A, 0.25 * k), V.rgb(0x03030A, 0.92 * k)], [0, 0.55, 1])))

    # ---- nobody wishes
    def party(self, c, u, t):
        """Paper hats, five candles, and nobody smiling."""
        with self.cam(c, 540, 930, lerp(1.0, 1.05, u)):
            place(c, "kitchen", D.kitchen, 4)
            shade(c, 0x0A0818, 0.55)

            def hat(col):
                return lambda g: (g.shape(np.array([(-74, -170), (0, -350), (74, -170), (0, -150)], float), col, E, mix(col, 0, 0.3), (-16, 0)), g.shape(oval(0, -350, 22, 22), 0xF6EEE2, 5))
            for n, x, y, s, wear, col, sd in (("jude", 405, 700, 0.80, JUDE, 0x4A9A5A, 3), ("rosie", 672, 850, 0.72, ROSIE, 0xE0A030, 4), ("gran_blind", 150, 800, 0.76, GRAN, 0x9A4AA8, 1), ("mam", 928, 770, 0.78, MUM, 0x3A7AC8, 2)):
                self.who(c, n, x, y, s, wear, 0xE8BC9C, FIRE, -1 if x > 540 else 1, 0.4, seed=sd, hat=hat(col), mood="flat", worry=0.8, gaze=(0 if n == "gran_blind" else (540 - x) / 420, 0.9), below=1100)
            table(c, 1290)
            cake(c, G(c, self.now, 1), 540, 1390, 0.74, self.now, 0.12)
        T.glow(c, 540, 1120, 800, FIRE, 0.28 + 0.03 * math.sin(self.now * 9))

    def burn(self, c, u, t):
        with self.cam(c, 540, 1050, lerp(1.0, 1.1, u)):
            place(c, "kitchen_far", D.kitchen, 18)
            shade(c, 0x0A0818, 0.68)
            table(c, 1290)
            cake(c, G(c, self.now, 1), 540, 1370, 1.35, self.now, lerp(0.15, 1.0, ease(u, 0, 0.95)))

    # ---- ill
    def ill(self, c, u, t):
        with self.cam(c, 540, 900, lerp(1.0, 1.08, u)):
            place(c, "ward_night", ward(False), 2)
            monitor(c, 160, 480, 0.95, self.now, 0.35)
            self.who(c, "mam", 175, 850, 0.86, MUM, 0x8FA0D0, 0x8FB4FF, 1, 0.6, seed=1, mood="sad", worry=1.1, gaze=(0.9, 0.1), turn=0.6, tilt=0.06)
            bed(c, self, "jude", GOWN, 620, 0xA9B8DC, 0xA8C4FF, 1, seed=2, mood="sad", worry=1.0, open_=0.42, gaze=(-0.3, 0.5), tilt=0.09)
            g = G(c, 0, 1)
            for k in range(3):
                q = (self.now * 0.5 + k * 0.33) % 1
                with g.at((560, 690, 640)[k], 640 + 110 * q, 0.9):
                    g.shape(curve([(0, -14), (9, 4), (0, 13), (-9, 4)]), 0xCFE8FF, 3)

    def bad_news(self, c, u, t):
        """The doctor shakes their head, and Mum hears it."""
        with self.cam(c, 540, 880, lerp(1.0, 1.08, u)):
            place(c, "ward_night", ward(False), 6, 60, 0, 1.1)

            def coat(g, L):
                T.jumper(0xE4E9F2, 0xA9B4CC, 182)(g, L)
                g.shape(np.array([(-54, 200), (54, 200), (0, 420)], float), 0x5A8CA2, 5)
                for sx in (-1, 1):
                    g.shape(np.array([(sx * 50, 196), (sx * 112, 240), (sx * 92, 330), (0, 470)], float), 0xF4F6FA, 5)
                    g.line(curve([(sx * 60, 206), (sx * 76, 330), (sx * 30, 470)], False), 9, 0x2A2C3A, 3)
                g.shape(oval(30, 490, 22, 22), 0xB8BCCB, 5)
            sh = 0.75 * math.sin(max(0, t - 0.5) * 5.4) * (1 - ease(t, 2.0, 0.5))
            self.who(c, "raj", 760, 690, 1.06, coat, 0xA9B8DC, 0xA8C4FF, 1, 0.5, seed=3, mood="sad", worry=0.9, gaze=(-0.7, 0.3), turn=-0.4 + sh, open_=0.85)
            k = ease(self.since("doctor", "last"), 0, 0.3)
            self.who(c, "mam", 300, 830, 1.12, MUM, 0x9FAEDA, 0x8FB4FF, -1, 0.6, seed=1, mood="part" if k < 0.5 else "sad", worry=1.15, gaze=(lerp(0.8, 0, k), lerp(-0.3, 0.5, k)), turn=0.4 * (1 - k), open_=lerp(1.1, 0.75, k), tilt=0.06 * k)

    def better(self, c, u, t):
        up = V.pop(t, 0.15, 0.45)
        with self.cam(c, 540, 900, lerp(1.06, 1.0, ease(u, 0, 1))):
            place(c, "ward_day", ward(True), 2)
            monitor(c, 160, 480, 0.95, self.now, 1.0)
            bed(c, self, "jude", GOWN, 600, 0xFFF6E4, 0xFFF3B0, 1, seed=2, y=lerp(720, 680, up), mood="flat" if up < 0.5 else "smile", worry=lerp(0.8, 0.5, up), open_=lerp(0.2, 1.1, up), gaze=(-0.2, 0.0), tilt=0.05 * (1 - up))
        T.glow(c, 880, 260, 1000, 0xFFF3B0, 0.4)
        shade(c, 0xFFFFFF, 0.7 * (1 - ease(t, 0, 0.35)))

    def cheer(self, c, u, t):
        """Everyone is so happy that nobody looks at Rosie."""
        k = ease(self.since("miracle", "miracle"), 0.0, 0.25)
        with self.cam(c, lerp(540, 760, ease(k, 0, 1)), lerp(900, 1010, k), lerp(1.0, 1.45, k)):
            place(c, "ward_day", ward(True), 6, 60, 0, 1.1)
            hop = 16 * abs(math.sin(self.now * 6)) * (1 - 0.6 * k)
            for n, x, y, s, wear, sd in (("gran_blind", 170, 760, 0.9, GRAN, 1), ("raj", 610, 640, 0.86, T.jumper(0xE4E9F2, 0xA9B4CC, 182), 2)):
                self.who(c, n, x, y - hop * 0.5, s, wear, 0xFFF6E4, 0xFFF3B0, 1, 0.3, 2, seed=sd, mood="laugh" if n == "raj" else "smile", worry=0.3, gaze=(0, 0.1))
            self.who(c, "mam", 290, 830, 1.0, MUM, 0xFFF6E4, 0xFFF3B0, 1, 0.3, 0, seed=4, mood="smile", worry=1.0, gaze=(0.8, 0), turn=0.5, tilt=0.12)
            self.who(c, "jude", 520, 850 - hop, 1.02, JUDE, 0xFFF6E4, 0xFFF3B0, 1, 0.3, seed=5, mood="laugh", worry=0.3, gaze=(-0.2, 0))
            self.who(c, "rosie", 830, 1010 + 14 * k, 0.94, ROSIE, mix(0xFFF6E4, 0xB4C0D0, k), 0xFFF3B0, 1, 0.3, seed=6, mood="smile" if k < 0.4 else "sad", worry=lerp(0.3, 1.1, k), open_=lerp(1, 0.5, k), tilt=0.14 * k, gaze=(-0.4 * (1 - k), 0.5 * k))
            c.translate(0, 0)
        shade(c, 0x10203A, 0.22 * k)

    def teddy(self, c, u, t):
        """We only see what she was holding."""
        fall = self.since("rosie", "collapsed")
        with self.cam(c, 540, 1000, lerp(1.05, 1.16, u), 2 + 9 * max(0, 1 - abs(fall - 0.38) * 5)):
            place(c, "kitchen_floor", D.kitchen, 5, 0, 150, 1.1)
            g = G(c, self.now, 1)
            c.drawRect(skia.Rect.MakeXYWH(-200, 1040, 1500, 1200), paint(0x7A6458))
            for k in range(-4, 9):
                g.line([(540 + (k * 170 - 340) * 0.7, 1040), (540 + (k * 170 - 340) * 2.0, 2100)], 4, 0x5E4A44)
            for y in (1040, 1130, 1260, 1450, 1720):
                g.line([(-200, y), (1300, y)], 4, 0x5E4A44)
            if fall < 0.18:
                d = ease(fall, -0.7, 0.8)
                self.who(c, "rosie", 540 + 30 * math.sin(self.now * 3), 760 + 900 * max(0, fall + 0.15) ** 1.5, 0.95, ROSIE, mix(0xE8D8D0, 0xA8B4C8, d), 0xFFC27A, -1, 0.2, seed=2, mood="part", worry=1.15, open_=lerp(0.8, 0.12, d), tilt=0.24 * d, rot=0.10 * d, gaze=(0, -0.5 * d))
                with g.at(540 + 116 + 30 * math.sin(self.now * 3), 1395 + 900 * max(0, fall + 0.15) ** 1.5, 0.62, rot=0.15):
                    bear(g)
            else:
                q = min(1, (fall - 0.0) / 0.38)
                y = lerp(620, 1262, q * q) - (52 * math.sin(PI * min(1, (fall - 0.38) / 0.26)) if fall > 0.38 else 0)
                c.drawOval(skia.Rect.MakeXYWH(390, 1300, 310, 44), paint(0x2A1C24, 0, 0.5 * q))
                with g.at(540, y, 1.15, rot=1.25 * min(1, fall / 0.6) + 0.1):
                    bear(g)
        shade(c, 0x05030C, 0.4 * ease(fall, 0.35, 0.1))

    def same_bed(self, c, u, t):
        """The same picture as before, with her in it."""
        with self.cam(c, 540, 900, lerp(1.0, 1.08, u)):
            place(c, "ward_night", ward(False), 2)
            monitor(c, 160, 480, 0.95, self.now, 0.35)
            self.who(c, "jude", 175, 800, 0.9, JUDE, 0x8FA0D0, 0x8FB4FF, 1, 0.6, seed=1, mood="sad", worry=1.15, gaze=(0.9, 0.2), turn=0.6, tilt=0.06)
            bed(c, self, "rosie", GOWN_KID, 620, 0xA9B8DC, 0xA8C4FF, 1, seed=2, y=770, s=0.9, mood="sad", worry=1.0, open_=0.4, gaze=(-0.3, 0.5), tilt=0.09)

    # ---- the candle
    def coat(self, c, u, t):
        with self.cam(c, 540, 1000, lerp(1.0, 1.35, ease(u, 0, 1))):
            place(c, "hallway", hallway, 3)
            T.lit(c, lambda k: mums_coat(k, 0.02 * math.sin(self.now * 2.2)), 0xA9B4E4, 0xA8C4FF, 1, 9, 0.5)

            def arm(k):
                g, L = G(k, self.now, 1), T.LOOKS["jude"]
                q = ease(t, 0.0, 0.7)
                x, y = lerp(1100, 730, q), lerp(1420, 1130, q)
                g.line(curve([(1300, 1900), (1130, 1560), (x + 60, y + 90)], False), 150, 0xC98A2E, 7)
                T.fist(g, x, y + 20, L, -0.7, 1.9)
            T.lit(c, arm, 0xA9B4E4, 0xA8C4FF, 1, 8)
            g = G(c, 0, 1)                                        # the pocket goes over his fingers
            T.lit(c, lambda k: G(k, 0, 1).shape(lines([(596, 1100), (770, 1100), (764, 1290), (606, 1290)]), 0x356A69, 6), 0xA9B4E4)
        T.glow(c, 540, 300, 800, 0x7FA2FF, 0.18)

    def found(self, c, u, t):
        """Already half burnt."""
        with self.cam(c, 540, 860, lerp(1.0, 1.12, ease(u, 0, 1)), 3):
            place(c, "hallway_blur", hallway, 16)
            T.glow(c, 540, 700, 640, 0xA8C4FF, 0.30)

            def hand(k):
                g, L = G(k, self.now, 1), T.LOOKS["jude"]
                r = 26 * (1 - V.pop(t, 0, 0.35))
                with g.at(540, 900 + 6 * r, rot=0.16 + 0.02 * math.sin(self.now * 1.7)):
                    g.line(curve([(150, 1000), (80, 520), (10, 200)], False), 210, 0xC98A2E, 7)
                    candle(g, 0, 60, 2.3, 170, w=27)
                    T.fist(g, 6, 70, L, -0.1, 2.5)
            T.lit(c, hand, 0xC4CCEE, 0xA8C4FF, 1, 9, 0.5, below=1350)

    def mums_wish(self, c, u, t):
        """The night he nearly died: Mum, by his bed."""
        out = self.since("mum", "for")
        lit = 1 - ease(out, 0, 0.1)
        with self.cam(c, 540, 880, lerp(1.0, 1.1, u)):
            place(c, "ward_night", ward(False), 7, 40, 0, 1.1)
            with faded(c, 0.9):
                c.save()
                c.translate(860, 420)
                c.scale(0.56, 0.56)
                bed(c, self, "jude", GOWN, 0, 0x8898C8, 0xA8C4FF, 1, seed=3, shut=True, mood="sad", worry=0.8, tilt=0.12)
                c.restore()
            self.who(c, "mam", 400, 690, 1.2, MUM_UP, mix(0x8C9ACC, 0xFFDCB8, lit), mix(0x8FB4FF, FIRE, lit), 1, 0.55, wide=11, seed=1, hands=holding(400, 690, 1.2, 0x3F7A78, 160, (440, 1275)), mood="blow" if -0.3 < out < 0.35 else "sad", worry=1.15, shut=out < 0.5, gaze=(0.2, 0.6))
            g = G(c, self.now, 1)
            x, y = candle(g, 440, 1320, 1.15, 210)
            T.fist(g, 440, 1270, T.LOOKS["mam"], 0.0, 1.15)
            flame(c, x + 10, y, 1.1, self.now, lit)
            smoke(c, x, y, 0.9, out)
            burst(c, x, y, out, 70, 1.1, 8)
        shade(c, 0xFFE8B8, 0.05)

    def from_rosie(self, c, u, t):
        """Down the road, his little sister is asleep. The light goes out of her."""
        k = ease(self.since("taken", "taken"), -0.15, 0.4)
        d = ease(self.since("taken", "rosie"), 0, 0.4)
        with self.cam(c, 540, lerp(900, 830, ease(u, 0, 1)), lerp(1.0, 1.18, ease(u, 0, 1))):
            place(c, "bedroom", D.bedroom, 6)
            tint = mix(0xD0C4EC, 0x7484B0, d)
            bed(c, self, "rosie", GOWN_KID, 540, tint, mix(0xFFD9A0, 0x7F9ADF, d), -1, True, seed=2, y=770, s=0.9, shut=True, mood="smile" if d < 0.4 else "sad", worry=lerp(0.2, 0.9, d), tilt=0.05)
            stream(c, (540, 860), (1120, 260), k, self.now, -200, 80)
            T.glow(c, 540, 860, 420, GOLD, 0.45 * k * (1 - d))

    def match(self, c, u, t):
        """A match in the dark, then the candle, then his wish."""
        on, catch = ease(self.since("lit", "so"), -0.1, 0.12), ease(self.since("lit", "lit"), 0.0, 0.2)
        out = t - (self.cuts[18][1] - self.cuts[18][0]) + 0.75
        lit = 1 - ease(out, 0, 0.1)
        light = max(on * 0.6, catch) * lit
        with self.cam(c, 540, 870, lerp(1.0, 1.14, ease(u, 0, 1))):
            place(c, "bedroom", D.bedroom, 8)
            shade(c, 0x05060F, 0.45)
            wick = 1320 - 1.15 * 196
            q, back = ease(self.since("lit", "lit"), -0.35, 0.35), ease(self.since("lit", "again"), 0, 0.3)
            mx, my = lerp(800, 574, q) + 200 * back, lerp(960, wick - 6, q) + 420 * back
            far = (mx + 100, my + 118) if out < -0.4 else (540, 1290)
            self.who(c, "jude", 540, 690, 1.24, JUDE_UP, mix(0x5E6EA8, 0xFFDCB4, light), mix(0x7F9ADF, FIRE, light), 1, 0.55, wide=11, seed=2.2, hands=holding(540, 690, 1.24, 0xC98A2E, 180, (540, 1290), far), mood="blow" if -0.32 < out < 0.3 else "sad", worry=1.15, gaze=(0.1, 0.75), shut=-0.9 < out < -0.0 and out < -0.32)
            g = G(c, self.now, 1)
            x, y = candle(g, 540, 1320, 1.15, 170)
            T.fist(g, 540, 1290, T.LOOKS["jude"], 0.0, 1.15)
            if out < -0.4:                                        # the match
                g.line([(mx, my), (mx + 90, my + 90)], 12, 0xE8D0A0, 4)
                T.fist(g, mx + 100, my + 118, T.LOOKS["jude"], 0.3, 1.0)
                flame(c, mx, my, 0.6, self.now + 1, on)
            flame(c, x, y, 1.15, self.now, catch * lit)
            smoke(c, x, y, 0.9, out)
            burst(c, x, y, out, 70, 1.1, 9)

    # ---- the price
    def laughing(self, c, u, t):
        with self.cam(c, 540, 900, 1.0, 3):
            place(c, "kitchen_day", kitchen_day, 5, 60 * math.sin(self.now * 1.5), 0, 1.12)
            q = self.now * 7.5
            z = lerp(0.62, 1.22, ease(u, 0, 0.9))
            x, y = lerp(760, 520, ease(u, 0, 0.9)), lerp(860, 640, ease(u, 0, 0.9)) - 46 * z * abs(math.sin(q))

            def arms_up(g, L):
                for sx in (-1, 1):
                    a = 40 * math.sin(q * 2 + sx)
                    g.line(curve([(sx * 92, 310), (sx * 180, 300 + a * 0.4), (sx * 216, 190 + a)], False), 54, 0xC84A5A, E)
                    T.fist(g, sx * 222, 160 + a, L, 0, 0.62)
            self.who(c, "rosie", x, y, z, ROSIE_UP, 0xFFF6E4, 0xFFF3B0, 1, 0.15, wide=10, seed=2, hands=arms_up, mood="laugh", worry=0.2, blush=0.8, tilt=0.14 * math.sin(q), rot=0.06 * math.sin(q), gaze=(0, 0))
        T.glow(c, 640, 480, 1000, 0xFFF3B0, 0.35)

    def asleep(self, c, u, t):
        k = ease(self.since("wake", "wake"), 0, 0.5)
        with self.cam(c, 540, 880, lerp(1.0, 1.15, ease(u, 0, 1))):
            place(c, "bedroom", D.bedroom, 6)
            c.drawPaint(paint(0xB8C4D4, 0, 0.16))
            bed(c, self, "mam", NIGHTIE, 600, mix(0xD4D8E8, 0x93A2C6, k), 0xB8CCFF, -1, True, seed=0, shut=True, mood="flat", worry=0.35, tilt=-0.12)

            def arm(kk):
                g, L = G(kk, self.now, 1), T.LOOKS["jude"]
                j = 12 * math.sin(self.now * 17) * (1 - k)
                g.line(curve([(-120, 1500), (60, 1320), (300 + j, 1130)], False), 116, 0xC98A2E, 7)
                T.fist(g, 356 + j, 1080, L, -0.5, 1.35)
            T.lit(c, arm, 0xB4BEDC, 0xB8CCFF, -1, 8)
        shade(c, 0x05060F, 0.3 * k)

    # ---- the last wish
    def night_kitchen(self, c, blur=4):
        place(c, "kitchen", D.kitchen, blur)
        shade(c, 0x080A20, 0.62)

    def seats(self, c):
        for x in (235, 850):
            T.lit(c, lambda k: chair(G(k, 0, 1), x, 0.96), 0xA08CA8, FIRE, 1 if x < 540 else -1, 6, 0.3)

    def tell(self, c, u, t):
        with self.cam(c, 540, 930, lerp(1.0, 1.06, u)):
            self.night_kitchen(c)
            self.seats(c)
            self.who(c, "jude", 245, 780, 1.0, JUDE, 0xA9A4CC, 0x8FA6FF, -1, 0.5, seed=1, mood="part" if math.sin(self.now * 13) > 0 else "sad", worry=1.15, gaze=(0.9, 0.3), turn=0.5)
            self.who(c, "rosie", 840, 890, 0.92, ROSIE, 0xA9A4CC, 0x8FA6FF, 1, 0.5, seed=2, mood="flat", worry=0.9, gaze=(-0.9, -0.25), turn=-0.5)
            table(c, 1290)
            candle(G(c, self.now, 1), 540, 1420, 1.05, 130)
        T.glow(c, 640, 480, 700, 0x8FA6FF, 0.16)

    def reach(self, c, u, t):
        """Her small hand takes it."""
        q = ease(t, 0.1, 0.5)
        up = ease(t, 0.85, 0.5)
        with self.cam(c, 540, 1080, lerp(1.1, 1.22, u)):
            self.night_kitchen(c, 14)
            table(c, 1230)
            candle(G(c, self.now, 1), 500, 1390 - 150 * up, 1.9, 130, w=27)

            def arm(k):
                g, L = G(k, self.now, 1), T.LOOKS["rosie"]
                x, y = lerp(1150, 512, q), lerp(1430, 1335, q) - 150 * up
                g.line(curve([(1400, 1700), (1120, 1560), (x + 70, y + 60)], False), 124, 0xC84A5A, 7)
                T.fist(g, x, y, L, -0.25, 1.5)
            T.lit(c, arm, 0xBAB2DC, 0x8FA6FF, 1, 8)

    def sweet(self, c, u, t):
        """She thinks she is helping."""
        on = ease(self.since("back", "wish"), -0.25, 0.2)
        with self.cam(c, 540, 880, lerp(1.0, 1.14, ease(u, 0, 1))):
            self.night_kitchen(c, 9)
            self.who(c, "rosie", 540, 640, 1.42, ROSIE_UP, mix(0x8A8CC4, 0xFFE0BC, on), mix(0x8FA6FF, FIRE, on), 1, 0.5, wide=11, seed=2.6, hands=holding(540, 640, 1.42, 0xC84A5A, 120, (540, 1330)), mood="smile", worry=0.55, gaze=(-0.15, -0.05), blush=0.7, tilt=-0.06)
            g = G(c, self.now, 1)
            x, y = candle(g, 540, 1345, 1.2, 130)
            T.fist(g, 540, 1330, T.LOOKS["rosie"], 0.0, 0.95)
            flame(c, x, y, 1.15, self.now, on)

    def realise(self, c, u, t):
        with self.cam(c, 540, lerp(860, 780, ease(u, 0, 1)), lerp(1.05, 1.45, ease(u, 0, 1))):
            self.night_kitchen(c, 9)
            k = ease(self.since("last", "remembered"), 0.1, 0.25)
            self.who(c, "jude", 540, 760, 1.3, JUDE, 0xFFD6AC, FIRE, 1, 0.55, wide=11, seed=2.2, mood="flat" if k < 0.5 else "part", worry=1.15, open_=lerp(0.95, 1.25, k), gaze=(0, lerp(0.7, 0, k)))
            for sx in (-1, 1):                                    # the flame, in his eyes
                flame(c, 540 + sx * 61 - 5, 766 + 12 * lerp(0.7, 0, k), 0.10, self.now)
        T.glow(c, 540, 1500, 900, FIRE, 0.42 + 0.06 * math.sin(self.now * 11))

    def loves(self, c, u, t):
        """She looks at him the whole time. Then she shuts her eyes and blows."""
        out = self.now - self.puff
        lit = 1 - ease(out, 0, 0.09)
        with self.cam(c, 540, 880, lerp(1.0, 1.22, ease(t, 0, 3.2)), 2):
            self.night_kitchen(c, 9)
            self.who(c, "rosie", 540, 640, 1.42, ROSIE_UP, mix(0x2A2C4A, 0xFFE0BC, lit), FIRE if lit > 0.3 else 0x4A5A9A, 1, 0.5, wide=11, seed=1.0, hands=holding(540, 640, 1.42, 0xC84A5A, 120, (540, 1330)), mood="blow" if out > -0.30 else "smile", worry=0.5, gaze=(0, -0.05), shut=out > -0.85, blush=0.7 * lit)
            g = G(c, self.now, 1)
            x, y = candle(g, 540, 1345, 1.2, 130)
            T.fist(g, 540, 1330, T.LOOKS["rosie"], 0.0, 0.95)
            flame(c, x, y, 1.15, self.now, lit)
            shade(c, 0x020208, 0.86 * (1 - lit))
            smoke(c, x, y, 1.0, out)
            burst(c, x, y, out, 60, 1.1, 11)
        shade(c, 0x000000, ease(out, 0.55, 0.3))

    def empty_chair(self, c, u, t):
        """Mum is back. Rosie looks round at his chair."""
        see = ease(t, 1.15, 0.25)
        with self.cam(c, 540, 930, lerp(1.0, 1.07, u)):
            self.night_kitchen(c)
            T.glow(c, 640, 480, 620, 0x8FA6FF, 0.35)
            self.who(c, "mam", 545, 700, 0.8, NIGHTIE, 0x9AA6DC, 0x8FA6FF, 1, 0.5, 0.8, seed=1, mood="flat", worry=0.9, gaze=(lerp(0.4, -0.8, see), 0.2), turn=lerp(0.2, -0.4, see))
            self.seats(c)
            self.who(c, "rosie", 840, 890, 0.92, ROSIE, 0xB0ACD8, 0x8FA6FF, 1, 0.5, seed=2, mood="smile" if see < 0.5 else "part", worry=lerp(0.3, 1.15, see), gaze=(lerp(-0.5, -0.95, see), -0.1 * (1 - see) + 0.1), turn=lerp(-0.2, -0.6, see))
            table(c, 1290)
            x, y = candle(G(c, self.now, 1), 540, 1420, 1.05, 110)
            smoke(c, x, y, 0.9, 1.2 + t)
        shade(c, 0x000000, 1 - ease(t, 0, 0.35))
        if self.now >= self.black:
            shade(c, 0x000000, 1.0)

    # ------------------------------------------------------------------ sound
    def sounds(self, m):
        SR, S, E_ = K.SR, self.S, self.E

        def box(t, semi, g=0.055, secs=2.2):                      # a music box
            m.add(t, m.tone(440 * 2 ** (semi / 12), secs, 2.6, (1, 0, 0.3, 0, 0.1)), g, m.music)

        def puff(t, g=0.16):                                      # a breath, then the wish
            m.add(t - 0.30, m.noise(0.5, 700, 3200), g)
            for k in range(9):
                m.add(t + 0.05 + 0.07 * k, m.tone(1318.5 * 2 ** ([0, 3, 7, 10, 12, 15, 19, 22, 24][k] / 12), 1.2, 4, (1, 0, 0.2)), 0.030)

        def taken(t, g=0.10):                                     # the same bells, going down, and a low hit
            for k in range(7):
                m.add(t + 0.09 * k, m.tone(1318.5 * 2 ** (-[0, 3, 5, 8, 12, 15, 20][k] / 12), 1.3, 3.5, (1, 0.2, 0.2)), 0.034)
            m.thud(t + 0.1, 0.45, 52)

        def strike(t):
            m.add(t, m.noise(0.55, 1800, 7000), 0.16)
        puff(self.at("hook", "wish") - 0.12)
        taken(self.at("but", "taken"))
        # a slow waltz on a music box in A minor, with low strings; it stops when he works it out
        stop, beat, t, k = self.at("last", "remembered"), 0.62, 0.0, 0
        chords = ((-12, 0, 3, 7), (-16, -4, 0, 3), (-19, -7, -4, 0), (-17, -5, -1, 2))
        tune = (12, 15, 14, 12, 7, 8, 12, 10, 8, 7, 5, 2, 12, 15, 19, 17, 15, 14, 12, 8, 5, 7, 11, 14)
        while t < stop:
            ch, q = chords[(k // 3) % 4], k % 3
            if q == 0:
                n = min(beat * 3 + 0.9, max(0.6, stop + 0.6 - t))
                u = np.arange(int(n * SR)) / SR
                pad = sum(np.sin(2 * PI * 220 * 2 ** (x / 12) * e * u + i) + 0.3 * np.sin(4 * PI * 220 * 2 ** (x / 12) * e * u) for i, x in enumerate(ch) for e in (0.997, 1.003))
                m.add(t, pad * np.minimum(1, u / 0.7) * np.minimum(1, (n - u) / 0.5), 0.015, m.music)
                m.add(t, m.tone(220 * 2 ** (ch[0] / 12), 1.6, 2.4, (1, 0.4, 0.15)), 0.09, m.music)
            else:
                box(t, ch[1 + q] , 0.022, 1.2)
            if (k // 12) % 2 or k % 3 == 0:
                box(t, tune[k % 24], 0.045)
            t, k = t + beat, k + 1
        m.sfx(S["dog"] - 0.2, "bird_1", 0.10)
        puff(self.at("dog", "wished") - 0.05, 0.0)
        for q in (0.55, 0.85):                                    # two small barks
            u = np.arange(int(0.16 * SR)) / SR
            f = 420 + 260 * np.sin(PI * u / 0.16)
            s = np.tanh(4 * np.sin(2 * PI * np.cumsum(f) / SR)) * np.sin(PI * u / 0.16) ** 0.6 + 0.35 * m.rng.normal(0, 1, len(u)) * np.sin(PI * u / 0.16)
            m.add(E_["dog"] - 0.55 + q, np.convolve(s, np.ones(12) / 12, "same"), 0.10)
        m.thud(self.at("gone", "gone"), 0.4, 55)
        puff(self.at("specs", "need"), 0.0)
        m.sfx(self.at("specs", "need") + 1.05, "ui_drop_1", 0.12)
        taken(self.at("nan", "went") + 0.1)
        fire = m.noise(E_["cake"] - S["nobody"] + 1.0, 300, 1400)
        m.add(S["nobody"] - 0.2, fire, 0.03)
        for i in ("sick", "same"):                                # a slow heart machine
            for q in range(3):
                m.add(S[i] + 0.1 + 0.95 * q, m.tone(880, 0.14, 4, (1, 0.1)), 0.05)
        m.heart(self.at("doctor", "last"), 0.4)
        m.heart(E_["doctor"] + 0.1, 0.3)
        for q in range(2):
            m.add(S["fine"] + 0.1 + 0.6 * q, m.tone(988, 0.14, 4, (1, 0.1)), 0.05)
        m.sfx(S["fine"], "bird_2", 0.12)
        a = self.at("rosie", "collapsed")
        m.sfx(a + 0.20, "bodyfall_1", 0.42)
        m.sfx(a + 0.38, "cloth_2", 0.2)
        m.sfx(S["candle"] + 0.1, "cloth_1", 0.24)
        m.thud(self.at("candle", "candle"), 0.3, 60)
        puff(self.at("mum", "for"))
        taken(self.at("taken", "taken"))
        strike(self.at("lit", "so") - 0.12)
        puff(self.cuts[18][1] - 0.75)
        for q in range(7):
            m.sfx(S["ran"] - 0.1 + 0.42 * q, "step_wood_%d" % (q % 5), 0.20)
        m.thud(self.at("wake", "wake"), 0.5, 50)
        m.sfx(self.at("told", "reached") + 0.3, "cloth_3", 0.14)
        strike(self.at("back", "wish") - 0.3)
        for q in range(4):
            m.heart(stop + 0.15 + 0.78 * q, 0.34 + 0.05 * q)
        m.add(self.puff - 0.95, m.noise(0.6, 900, 3500), 0.07)    # she breathes in
        puff(self.puff, 0.22)
        for q, x in enumerate((12, 15, 14, 12, 7)):               # what is left of the tune
            box(self.wide + 0.35 + 0.42 * q, x, 0.05, 1.6)
        m.thud(self.wide + 1.2, 0.42, 48)


def bear(g):
    f, f2 = 0xB98452, 0x8A5C38
    for sx in (-1, 1):
        g.shape(oval(sx * 74, 96, 38, 52, rot=-sx * 0.5), f, E, f2, (-8, -6))
        g.shape(oval(sx * 92, -6, 32, 50, rot=sx * 0.8), f, E, f2, (-8, -6))
    g.shape(oval(0, 40, 84, 92), f, E, f2, (-12, -8), inside=lambda: g.shape(oval(0, 52, 48, 56), 0xE8CDA0, 0))
    for sx in (-1, 1):
        g.shape(oval(sx * 62, -152, 30, 30), f, E, f2, (-6, -6))
    g.shape(oval(0, -92, 86, 78), f, E, f2, (-12, -8))
    g.shape(oval(0, -66, 38, 30), 0xE8CDA0, 4)
    g.shape(oval(0, -80, 14, 10), INK, 0)
    for sx in (-1, 1):
        g.shape(oval(sx * 34, -104, 9, 10), INK, 0)
    g.shape(curve([(-40, -14), (0, 0), (40, -14), (36, 14), (0, 4), (-36, 14)]), 0xC8303E, 5)


def chair(g, x, s):
    with g.at(x, 860, s):
        for sx in (-1, 1):
            g.line([(sx * 130, 0), (sx * 140, 700)], 30, 0x8A5A3E, 6)
        g.shape(curve([(-160, -10), (0, -56), (160, -10), (156, 60), (0, 24), (-156, 60)]), 0x9A6646, E, 0x6E4632, (-8, -8))
        for y in (130, 250):
            g.shape(curve([(-130, y), (0, y - 26), (130, y), (130, y + 40), (0, y + 16), (-130, y + 40)]), 0x9A6646, E, 0x6E4632, (-6, -6))


def kitchen_day(c):
    D.kitchen(c)
    c.drawPaint(skia.Paint(Color=V.rgb(0xD8B48C), BlendMode=skia.BlendMode.kPlus, Alphaf=0.45))
    c.drawRect(skia.Rect.MakeXYWH(446, 286, 388, 408), paint(0x9AD8F6))
    T.glow(c, 700, 420, 500, 0xFFF3B0, 1.0)
    g = G(c, 0, 1)
    g.line([(640, 286), (640, 694)], 12, 0xE8DCC8, 3)
    g.line([(446, 490), (834, 490)], 12, 0xE8DCC8, 3)
    T.beam(c, 640, 260, 100, 1000, 1900, 0xFFF0C0, 0.5)


if __name__ == "__main__":
    Film.main()
