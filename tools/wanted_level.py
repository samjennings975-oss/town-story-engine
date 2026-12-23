"""Wanted Level: a one-minute 2D "In this town" story Short in the PS2 look (sam's approved script). How to run it: see short_kit.py.

In this town every lie puts a gold star above your head. Reusable: star, star_row, helicopter, beam, town (day, eve,
night), ice cream van, dog, gran, teacher, biscuit, corridor, rewind. The star, the town and every sound are our own; no
logos, sounds or designs from real games.
"""
import math
import os
import sys

import numpy as np
import skia

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import invisible_button as I
import memory_card as M
import ps2_look as P
import short_kit as K
from ps2_look import PI, ease, fill, glow, lerp, pen, poly, rect

GOLD, WHITE = I.GOLD, I.WHITE
LIT = dict(light=(0, -0.9, 0.5), warm=(1.05, 1.02, 0.92), cold=(0.42, 0.45, 0.55))               # under the spotlight
EDGE = dict(light=(0, -0.3, 0.6), warm=(0.62, 0.64, 0.74), cold=(0.26, 0.3, 0.44))                # the crowd around it

# ------------------------------------------------------------------ new people
I.WHO.update({
    "gran": dict(skin=(226, 186, 160), hair=(214, 214, 220), top=(150, 96, 164), legs=(96, 88, 104), style="bun"),
    "teacher": dict(skin=(196, 146, 114), hair=(44, 34, 32), top=(40, 116, 120), legs=(48, 48, 62), style="bun"),
    "dog": dict(skin=(60, 44, 36), hair=(176, 118, 62), top=(176, 118, 62), legs=(150, 98, 52), style="spiky"),
})
_face, _head = I.face, I.head


def specs(c):
    for k in (-1, 1):
        c.drawCircle(64 + k * 24, 64, 17, pen((40, 34, 40), 4, 1, True))
    c.drawLine(57, 62, 71, 62, pen((40, 34, 40), 4, 1, True))


def face(c, mood):
    if mood in ("cross specs", "calm specs"):
        _face(c, "angry" if mood == "cross specs" else "side")
        specs(c)
    elif mood in ("crumbs", "crumbs smile"):
        _face(c, "calm" if mood == "crumbs" else "smile")
        for x, y, r in ((46, 100, 3), (51, 110, 2.4), (58, 114, 3.2), (72, 113, 2.6), (80, 108, 3.4), (84, 99, 2.4), (66, 118, 2)):
            c.drawCircle(x, y, r + 1, fill((96, 56, 26), 1, True))
            c.drawCircle(x, y, r, fill((222, 162, 84), 1, True))
    else:
        _face(c, mood)


def head(m, style):
    if style != "bun":
        return _head(m, style)
    m.loft("face", [(0, -52, -2), (0, -49, -1), (0, -38, 0), (0, -20, 0), (0, -8, 2), (0, 1, 4)], [15, 21, 25, 24.5, 19, 10], [15, 21, 24, 23, 19, 10], 12, front=True)
    for k in (-1, 1):
        m.loft("skin", [(k * 25, -31, -2), (k * 26, -24, -2), (k * 24, -17, -1)], [3, 4, 2], [4, 5, 3], 5)
    m.loft("hair", [(0, -62, -4), (0, -58, -4), (0, -48, -4), (0, -40, -7)], [12, 23, 29, 28], [12, 22, 27.5, 24], 10)
    m.loft("hair", [(0, -46, -13), (0, -26, -15), (0, -8, -13)], [27, 28, 16], [16, 16, 9], 8)
    m.loft("hair", [(0, -78, -8), (0, -74, -8), (0, -64, -8), (0, -58, -8)], [5, 13, 14, 8], [5, 13, 14, 8], 8)


I.face, I.head = face, head
BASE_MOOD = {"gran": "cross specs", "teacher": "calm specs", "ben": "ben"}


def pointing(who, t=0.0, side=1):
    """An arm held straight out in front (turn the body to aim it). side: 1 is the arm on the right of the picture."""
    k = round(1.5 + 0.06 * math.sin(t), 2)
    a = [(0.05, 0.16, 0.3)] * 2
    a[(side + 1) // 2] = (k, 0.0, 0.0)
    return P.keep(("point", who, k, side), lambda: I.body(who, arms=tuple(a)))


def sprint(who, t, **k):
    if who == "max":
        return M.run(t, **k)
    s = math.sin(2 * PI * t)
    return I.body(who, walk=t, arms=((-0.2 + 0.9 * s, 0.2, 1.4), (-0.2 - 0.9 * s, 0.2, 1.4)), **k)


def dog(t):
    """Running towards us (turn it for a side view), about 75 tall."""
    m = P.Mesh()
    b = -5 * abs(math.sin(2 * PI * t))
    m.loft("hair", [(0, -44 + b, -34), (0, -46 + b, -26), (0, -46 + b, 0), (0, -48 + b, 24), (0, -50 + b, 32)], [8, 14, 14, 16, 10], [8, 13, 13, 16, 10], 8)
    for z, ph in ((-24, 0), (24, 0.5)):
        for k in (-1, 1):
            a = 0.9 * math.sin(2 * PI * (t + ph + 0.06 * k))
            top = np.array([k * 8, -38 + b, z])
            knee = top + 18 * np.array([0, math.cos(a), math.sin(a)])
            m.loft("hair", [top, knee, knee + 18 * np.array([0, math.cos(a * 0.4), math.sin(a * 0.4)])], [7, 5, 5], [8, 5, 5], 6)
    m.loft("hair", [(0, -52 + b, 26), (0, -66 + b, 38), (0, -76 + b, 44)], [10, 11, 9], [11, 11, 9], 8)
    m.loft("hair", [(0, -76 + b, 32), (0, -74 + b, 42), (0, -72 + b, 56), (0, -69 + b, 70)], [9, 14, 11, 6], [9, 13, 10, 6], 8)
    m.loft("skin", [(0, -71 + b, 68), (0, -71 + b, 75)], [5, 3], [5, 3], 6)
    m.loft("shoe", [(0, -61 + b, 52), (0, -58 + b, 66)], [6, 3], [2, 2], 6)
    for k in (-1, 1):
        m.loft("skin", [(k * 11, -84 + b, 38), (k * 17, -74 + b, 38), (k * 17, -60 + b, 40)], [4, 6, 3], [5, 6, 3], 5)
        m.loft("skin", [(k * 9, -78 + b, 54), (k * 11, -76 + b, 56)], [3, 2], [3, 2], 5)
    w = 14 * math.sin(t * 14)
    m.loft("hair", [(0, -52 + b, -32), (w * 0.5, -66 + b, -46), (w, -80 + b, -52)], [5, 4, 2], [5, 4, 2], 5)
    return dict(p=np.array(m.p, float), n=np.array(m.n), uv=m.uv, tri=np.array(m.tri), hands=[], who="dog")


# ------------------------------------------------------------------ the stars
def star(c, x, y, r, spin=0.0, on=1.0, a=1.0):
    """A chunky gold star with cut faces. on: 1 is shining, 0 is dead and grey."""
    if r <= 0.5 or a <= 0:
        return
    if on > 0:
        glow(c, x, y, r * 2.5, (255, 190, 50), 0.55 * on * a)
    c.save()
    c.translate(x, y)
    w = math.cos(spin)
    c.scale(max(0.16, abs(w)), 1)

    def tone(v):
        g = [70 * v, 74 * v, 84 * v]
        return [min(255, lerp(p, q * v, on)) for p, q in zip(g, (255, 196, 44))]
    pt = [((r if i % 2 == 0 else r * 0.5) * math.sin(i * PI / 5), -(r if i % 2 == 0 else r * 0.5) * math.cos(i * PI / 5)) for i in range(10)]
    c.drawPath(poly(*pt), pen((60, 32, 6), r * 0.36, a, True))
    for i in range(10):
        lit = (1.18 if i % 2 else 0.74) + 0.16 * (pt[i][1] < 0)
        c.drawPath(poly((0, 0), pt[i], pt[(i + 1) % 10]), fill(tone(lit), a, True))
    c.drawPath(poly(*pt), pen(tone(1.35), max(1.2, r * 0.07), a, True))
    c.restore()


def star_row(c, x, y, r, ages, now, off=(), gap=2.25, arc=0.0):
    """Stars side by side above (x, y). ages: seconds since each one landed; off: seconds since each one went out."""
    size = sum(ease(a / 0.14 + 0.4) if a > -0.06 else 0 for a in ages)
    for i, a in enumerate(ages):
        if a < -0.06:
            continue
        k = i - (size - 1) / 2
        sx, sy = x + k * gap * r, y + arc * r * k * k * 0.16 + 0.1 * r * math.sin(now * 3 + i)
        land = min(1, max(0, (a + 0.06) / 0.14))
        gone = off[i] if i < len(off) else -1
        if gone > 0:
            sy += 90 * gone * gone * r / 20
            star(c, sx, sy, r * (1 - 0.3 * min(1, gone)), 0.5 * gone, 0, 1 - gone / 0.8)
            if gone < 0.25:
                c.drawCircle(sx, sy, r * (1 + 5 * gone), pen((255, 230, 150), 2.5, 1 - 4 * gone, True))
            continue
        star(c, sx, sy - 40 * (1 - land), r * lerp(4.2, 1, land ** 0.6) * (1 + 0.25 * max(0, 1 - abs(a - 0.13) * 12)), 0.55 * math.sin(now * 2.2 + i * 0.7), 1, 0.4 + 0.6 * land)
        if 0.05 < a < 0.4:
            q = (a - 0.05) / 0.35
            c.drawCircle(sx, sy, r * (1.2 + 3 * q), pen((255, 240, 180), 4 * (1 - q), 1 - q, True))
            for j in range(8):
                d = r * (1.4 + 3.2 * q)
                c.drawRect(rect(sx + d * math.cos(j * PI / 4 + 0.3) - 2, sy + d * math.sin(j * PI / 4 + 0.3) - 2, 4, 4), fill((255, 236, 150), 1 - q))


def hit(ages):
    """How hard the picture should shake just now."""
    return max([max(0, 1 - a * 5) for a in ages if a >= 0.05] + [0])


# ------------------------------------------------------------------ places and things
def town(mode):
    """The street: "day", "eve" or "night" (windows lit)."""
    def draw(c):
        M.sky(c, mode)
        night = mode == "night"
        for i, (x, wall) in enumerate(((-30, (178, 150, 122)), (140, (150, 168, 172)), (320, (186, 164, 140)))):
            P.put(c, P.house([0, 2, 1][i] if mode != "day" else 9, tuple(v // 2 for v in wall) if night else wall, 160 + i), x, 170 + 14 * (i % 2), 190, 280)
        for x in (120, 312, 500):
            c.drawRect(rect(x - 5, 380, 10, 80), fill((90, 66, 46)))
            for dx, dy, r in ((0, -40, 36), (-22, -14, 28), (22, -16, 28)):
                c.drawCircle(x + dx, 372 + dy, r, fill((26 + dy // 6, 50 + dy // 3, 44) if night and dy < -20 else (30, 58, 48) if night else (66 + dy // 3, 128 + dy, 62)))
        I.tiled(c, I.tex((92, 140, 68), 6, 61, 0.6), 0, 440, 520, 24)
        I.tiled(c, I.tex((160, 156, 146), 5, 62, 0.4), 0, 462, 520, 26)
        c.drawRect(rect(0, 486, 520, 6), fill((206, 202, 190)))
        I.tiled(c, I.tex((72, 74, 80), 6, 63, 0.5), 0, 492, 520, 270)
        for x in range(10, 520, 130):
            c.drawPath(poly((x + 12, 652), (x + 82, 652), (x + 76, 664), (x, 664)), fill((226, 218, 176)))
        if mode != "day":
            tint = skia.Paint(Color=P.col((78, 92, 150) if night else (222, 158, 140)), BlendMode=skia.BlendMode.kMultiply)
            if night:
                c.drawRect(rect(0, 372, 520, 390), tint)
                for x, y in ((-3, 288), (290, 382), (439, 288)):
                    glow(c, x + 20, y + 26, 60, (255, 180, 80), 0.35)
            else:
                c.drawRect(rect(0, 170, 520, 590), tint)
    return I.still(("wanted town", mode), draw)


def helicopter(c, x, y, s, t, lamp=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(3 * math.sin(t * 1.7))
    c.scale(s, s)
    c.drawPath(poly((40, -20), (150, -30), (150, -18), (40, 6)), fill((34, 48, 78)))
    c.drawPath(poly((138, -56), (156, -56), (152, -16), (142, -16)), fill((46, 66, 106)))
    c.drawOval(rect(130, -44, 38, 38), fill((190, 200, 214), 0.25 + 0.15 * math.sin(t * 40)))
    c.drawPath(poly((-66, -4), (-52, -34), (-14, -46), (34, -42), (58, -16), (46, 18), (-40, 22), (-62, 12)), fill((44, 64, 104)))
    c.drawPath(poly((-66, -4), (-62, 12), (-40, 22), (46, 18), (54, 0)), fill((28, 40, 68)))
    c.drawPath(poly((-62, -4), (-49, -30), (-18, -40), (-18, -4)), fill((150, 200, 224)))
    c.drawPath(poly((-10, -38), (18, -38), (22, -10), (-10, -8)), fill((110, 156, 186)))
    P.text(c, "POLICE", 4, 11, 17, WHITE, centre=True, shadow=False)
    for x0 in (-34, 30):
        c.drawLine(x0, 20, x0 - 4, 36, pen((90, 100, 116), 4))
    c.drawLine(-62, 36, 54, 36, pen((120, 130, 146), 5))
    c.drawRect(rect(-4, -60, 8, 18), fill((90, 100, 116)))
    k = abs(math.cos(t * 34))
    c.drawOval(rect(-150, -68, 300, 14), fill((200, 210, 224), 0.22))
    c.drawLine(-150 * k, -61, 150 * k, -61, pen((190, 200, 214), 4, 0.9))
    red = (t * 2) % 1 < 0.5
    c.drawCircle(150, -58, 4, fill((255, 60, 50) if red else (90, 20, 20)))
    if red:
        glow(c, 150, -58, 40, (255, 50, 40), 0.9)
    c.drawCircle(-6, 30, 10, fill((250, 250, 230) if lamp > 0 else (90, 96, 104)))
    if lamp > 0:
        glow(c, -6, 32, 60, (255, 250, 220), lamp)
    c.restore()


def beam(c, x0, y0, x1, y1, r, a):
    """A searchlight from (x0, y0) to a pool of light on the ground."""
    if a <= 0:
        return
    sh = skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [P.col((236, 244, 255), 0.62 * a), P.col((200, 220, 255), 0.2 * a)])
    p = poly((x0 - 5, y0), (x0 + 5, y0), (x1 + r, y1), (x1 - r, y1))
    c.drawPath(p, skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kPlus))
    c.drawOval(rect(x1 - r, y1 - r * 0.24, 2 * r, r * 0.48), skia.Paint(Color=P.col((226, 236, 255), 0.4 * a), BlendMode=skia.BlendMode.kPlus))


def van(c, x, y, s, t):
    """An ice cream van, facing right."""
    c.save()
    c.translate(x, y - 3 * abs(math.sin(t * 13)))
    c.scale(s, s)
    c.rotate(1.6 * math.sin(t * 13))
    c.drawOval(rect(-130, -8, 262, 18), fill((0, 0, 0), 0.5))
    c.drawPath(poly((-126, -150), (62, -150), (70, -14), (-126, -14)), fill((246, 226, 232)))
    c.drawPath(poly((62, -134), (92, -92), (128, -72), (130, -14), (62, -14)), fill((240, 120, 160)))
    c.drawPath(poly((68, -122), (86, -90), (68, -88)), fill((150, 200, 224)))
    c.drawRect(rect(-126, -56, 194, 42), fill((240, 120, 160)))
    c.drawRect(rect(-96, -128, 112, 56), fill((70, 60, 84)))
    for i in range(8):
        c.drawRect(rect(-100 + i * 15, -136, 15, 15), fill((250, 250, 250) if i % 2 else (90, 190, 210)))
    c.drawRect(rect(-102, -74, 124, 7), fill((206, 190, 200)))
    P.text(c, "ICES", 3, -26, 28, WHITE, centre=True)
    c.drawPath(poly((-44, -196), (-14, -196), (-29, -148)), fill((214, 156, 88)))       # the big cone on the roof
    for dx, dy, r in ((-12, 0, 13), (12, 0, 13), (0, -13, 14)):
        c.drawCircle(-29 + dx * 0.8, -204 + dy, r, fill((255, 246, 230), 1, True))
    c.drawCircle(-29, -230, 5, fill((220, 40, 50), 1, True))
    for wx in (-80, 86):
        c.drawCircle(wx, -18, 25, fill((60, 40, 50)))
        I.wheel(c, wx, -18, 21, t * 14)
    glow(c, 130, -50, 36, (255, 250, 220), 0.8)
    c.restore()


def biscuit(c, x, y, r, a=0.0, bite=True):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.saveLayer(None, None)
    c.drawCircle(4, 6, r, fill((0, 0, 0), 0.4, True))
    c.drawCircle(0, 0, r, fill((168, 106, 48), 1, True))
    c.drawCircle(-r * 0.04, -r * 0.05, r * 0.92, fill((222, 164, 92), 1, True))
    rnd = np.random.default_rng(5)
    for i in range(40):
        q, d = rnd.random() * 2 * PI, r * 0.86 * math.sqrt(rnd.random())
        c.drawCircle(d * math.cos(q), d * math.sin(q), r * 0.03, fill((186, 126, 62), 0.8, True))
    for i in range(11):
        q, d = i * 2.4, r * (0.12 + 0.065 * i)
        c.drawRect(rect(d * math.cos(q) - r * 0.09, d * math.sin(q) - r * 0.07, r * 0.19, r * 0.15), fill((74, 40, 26), 1, True))
    if bite:
        for q in (-1.05, -0.72, -0.4):
            c.drawCircle(r * 1.02 * math.cos(q), r * 1.02 * math.sin(q), r * 0.3, skia.Paint(BlendMode=skia.BlendMode.kClear, AntiAlias=True))
    c.restore()
    c.restore()


def tin(c, x, y, s=1.0, empty=True):
    """The biscuit tin, open, with only crumbs left."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawRect(rect(-40, -44, 80, 44), fill((52, 110, 170)))
    c.drawRect(rect(20, -44, 20, 44), fill((34, 76, 124)))
    c.drawRect(rect(-40, -34, 80, 22), fill((240, 226, 190)))
    I.words(c, "BISCUITS", 0, -18, 15, (150, 50, 40))
    c.drawOval(rect(-40, -54, 80, 20), fill((196, 206, 214)))
    c.drawOval(rect(-34, -51, 68, 14), fill((40, 48, 58)))
    c.restore()


def morning(c):
    """The kitchen in the morning."""
    P.put(c, I.still("kitchen", I.kitchen), 0, 0, 520, 760)
    I.fade(c, 69, 129, 49, 112, ((120, 184, 232), 1), ((224, 238, 230), 1))
    I.fade(c, 122, 129, 49, 112, ((120, 184, 232), 1), ((224, 238, 230), 1))
    for x in (52, 156):
        c.drawPath(poly((x, 112), (x + 34, 112), (x + 26, 254), (x + 4, 254)), fill((176, 66, 58)))
    glow(c, 120, 200, 220, (255, 230, 170), 0.3)


def corridor(c):
    I.tiled(c, I.tex((190, 204, 196), 4, 141, 0.25), 0, 0, 520, 450)
    c.drawRect(rect(0, 330, 520, 120), fill((74, 120, 128)))
    c.drawRect(rect(0, 324, 520, 8), fill((44, 78, 86)))
    I.floor(c, 446, (150, 150, 142), 142)
    for i, x in enumerate((20, 78)):                              # lockers
        c.drawRect(rect(x, 176, 54, 272), fill((206, 150, 60) if i else (196, 138, 52)))
        for j in range(4):
            c.drawRect(rect(x + 12, 194 + j * 9, 30, 4), fill((110, 74, 26)))
        c.drawRect(rect(x + 42, 304, 5, 18), fill((90, 60, 24)))
    c.drawRect(rect(206, 104, 200, 346), fill((236, 230, 212)))
    c.drawRect(rect(218, 116, 176, 334), fill((150, 84, 58)))
    c.drawRect(rect(236, 330, 140, 96), pen((112, 58, 38), 4))
    c.drawRect(rect(252, 62, 108, 32), fill((36, 62, 104)))
    P.text(c, "CLASS 7B", 306, 85, 20, WHITE, centre=True)
    c.drawRect(rect(240, 136, 132, 164), fill((236, 230, 212)))


def padlock(c, x, y, s):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawArc(rect(-17, -40, 34, 44), 180, 180, False, pen((170, 178, 186), 9, 1, True))
    c.drawRect(rect(-26, -18, 52, 42), fill((222, 170, 50)))
    c.drawRect(rect(12, -18, 14, 42), fill((160, 112, 24)))
    c.drawCircle(0, -2, 6, fill((50, 36, 12), 1, True))
    c.drawRect(rect(-2.5, 0, 5, 14), fill((50, 36, 12)))
    c.restore()


def bubble(c, s, x, y, size=17, tail=1):
    w = P.font(size).measureText(s) + 24
    c.drawPath(poly((x + tail * 10, y + 12), (x + tail * 34, y + 12), (x + tail * 36, y + 36)), fill((250, 250, 244)))
    c.drawRoundRect(rect(x - w / 2, y - 20, w, 38), 10, 10, fill((250, 250, 244), 1, True))
    I.words(c, s, x, y + 6, size, (30, 30, 40))


def phone(c, p, a=0.0):
    c.save()
    c.translate(*p)
    c.rotate(a)
    c.drawRect(rect(-8, -17, 16, 32), fill((20, 22, 28)))
    c.drawRect(rect(-6, -14, 12, 24), fill((130, 220, 250)))
    c.restore()


def blue(c, t, a=1.0):
    """Police lights sweeping over the whole picture."""
    on = int(t * 7) % 2
    glow(c, 20 if on else 340, 300, 330, (40, 90, 255) if on else (255, 40, 50), 0.4 * a)


CROWD = [                                                         # who, x, y, size, where they turn
    ("c", 150, 512, 0.74, 1.05), ("a", 372, 512, 0.74, -1.05), ("teacher", 186, 502, 0.7, 0.9), ("b", 336, 502, 0.7, -0.9),
    ("ben", 122, 548, 0.92, 1.0), ("ellie", 402, 548, 0.92, -1.0), ("guard", 104, 604, 1.16, 1.05), ("gran", 412, 604, 1.12, -1.05),
]


# ------------------------------------------------------------------ the film
class Film(K.PS2):
    SCRIPT = [
        ("wanted", "This boy is the most wanted person in town.", 0.25),
        ("lie", "And all he did was lie about a biscuit.", 1.75),
        ("ask", "Max, did you eat the last biscuit?", 0.35, "MUM"),
        ("no", "No.", 0.95, "MAX"),
        ("star", "A star appeared above his head.", 0.25),
        ("stared", "Mum stared at it.", 0.4),
        ("what", "What's that?", 0.3, "MUM"),
        ("nothing", "Nothing!", 1.0, "MAX"),
        ("rule", "In this town, every lie gives you a star.", 0.3),
        ("see", "And everyone can see them.", 0.4),
        ("two", "At two stars, his teacher locked the classroom door.", 0.55),
        ("fine", "I'm fine!", 0.95, "MAX"),
        ("three", "Three stars.", 0.25),
        ("friend", "His best friend called the police.", 0.45),
        ("wasnt", "It wasn't me!", 0.95, "MAX"),
        ("four", "Four stars.", 0.25),
        ("chase", "Now the whole street was chasing him.", 2.0),
        ("scared", "I'm not scared!", 1.0, "MAX"),
        ("five", "Five.", 1.9),
        ("way", "There was only one way out.", 1.0),
        ("ate", "I ate the biscuit.", 1.1, "MAX"),
        ("out", "One by one, the stars went out.", 0.5),
        ("home", "Everyone went home.", 0.4),
        ("hug", "Mum hugged him tight.", 1.0),
        ("dad", "Mum, when is Dad coming back?", 0.8, "MAX"),
        ("soon", "Soon, love.", 3.9, "MUM"),
    ]
    LIES = ("no", "nothing", "fine", "wasnt", "scared")
    SCENES = [
        ("wanted", 0, "opening"), ("wanted", 1.75, "pointers"), ("lie", 0, "caught"), ("lie", 1.5, "crime"), ("lie", 2.75, "rewind"),
        ("ask", -0.1, "kitchen"), ("no", -0.1, "no"), ("star", -0.05, "above"), ("stared", -0.05, "stare"), ("what", -0.05, "what"), ("nothing", -0.1, "nothing"),
        ("rule", -0.1, "onmyway"), ("see", -0.1, "see"), ("two", -0.1, "door"), ("fine", -0.1, "fine"), ("three", -0.1, "three"), ("friend", -0.05, "friend"),
        ("wasnt", -0.1, "wasnt"), ("four", -0.1, "four"), ("chase", -0.05, "chase"), ("chase", 1.6, "parade"), ("scared", -0.1, "scared"),
        ("five", -0.1, "five"), ("way", -0.1, "way"), ("ate", -0.3, "ate"), ("out", -0.2, "out"), ("home", -0.1, "home"), ("hug", -0.1, "hug"), ("dad", -0.1, "dad"),
        ("soon", -0.15, "soon"), ("soon", 2.35, "look"), ("soon", 4.0, "black"),
    ]
    BANNERS = [("ask-1.2", 1.3, "EARLIER", "THAT DAY", "new"), ("four+0.15", 1.2, "WANTED", "FOUR STARS", "bad"), ("home+0.2", 1.4, "WANTED LEVEL", "CLEARED", "good")]
    TEARS = [(0, 0.1), ("lie+2.7", 0.2), ("five-0.15", 0.15)]
    QUIET = [("scared+0.9", 999)]
    NO_HUD = ("opening", "pointers", "caught", "crime", "rewind", "onmyway", "five", "way", "ate", "out", "hug", "dad", "soon", "look", "black")
    SLAMS = (0.3, 0.55, 0.8, 1.05, 1.3)                           # the five stars of the opening picture

    # ---- helpers
    def ages(self, n=5):
        """Seconds since each lie was punished."""
        return [self.now - self.E[i] - 0.2 for i in self.LIES[:n]]

    def outs(self):
        return [self.now - self.S["out"] - 0.1 - 0.42 * i for i in range(5)][::-1]

    def box(self, c, t):
        self.now = t
        scene = [q for q in self.cuts if q[0] <= t + 1e-6][-1][2]
        if scene not in self.NO_HUD:
            I.panel(c, 18, 66, 96, 42)
            P.text(c, "MAX", 30, 94, 21)
            I.panel(c, 196, 66, 146, 42)
            for i, a in enumerate(self.ages()):
                x = 215 + i * 27
                star(c, x, 88, 10, 0, 0, 0.7)
                if a > 0 and self.outs()[i] < 0:
                    star(c, x, 88, 11 * (1 + 1.2 * max(0, 1 - a * 4)), 0, 1)
        super().box(c, t)

    def standoff(self, c, z, x, y, ages, shake=0.0, off=(), gone=0.0, light=1.0, moods="scared", zoomed=True):
        """The big picture: Max in the light with the whole town pointing. gone: how far everyone has walked home."""
        t = self.now
        hx, hy = 262 + 9 * math.sin(t * 1.3) - 330 * gone * gone, 160 + 5 * math.sin(t * 2.1) - 160 * gone
        with I.cam(c, x, y, z, 5 * shake, t):
            P.put(c, town("night"), 0, 0, 520, 760)
            c.drawRect(rect(0, 0, 520, 760), fill((4, 8, 26), 0.32))
            lamp = light * (0.92 + 0.08 * math.sin(t * 30))
            for who, px, py, s, yaw in CROWD[:6]:
                self.one(c, who, px, py, s, yaw, gone, t)
            beam(c, hx - 6, hy + 34 * 0.8, 262, 560, 84, lamp)
            I.shadow(c, 260, 562, 34)
            up = 2.75 + 0.05 * math.sin(t * 17)
            arms = ((up, 0.55, 0.15), (up, 0.55, 0.15)) if light > 0.05 else ((0.1, 0.2, 0.2), (0.1, 0.2, 0.2))
            I.show(c, M.mx(arms=arms, breath=math.sin(t * 6)), 260, 560, 1.04, 0, moods, **(LIT if light > 0.05 else EDGE))
            helicopter(c, hx, hy, 0.8, t, lamp)
            for who, px, py, s, yaw in CROWD[6:]:
                self.one(c, who, px, py, s, yaw, gone, t)
            star_row(c, 260, 288, 17, ages, t, off, 2.15, 0.9)
            I.corners(c, 0.6, (260, 380), 400)

    def one(self, c, who, x, y, s, yaw, gone, t):
        mood = BASE_MOOD.get(who, "angry")
        if gone:
            k = 1 if yaw < 0 else -1
            x += k * 210 * gone
            I.shadow(c, x, y + 2, 28 * s)
            I.show(c, I.body(who, arms=None, walk=t * 1.5 + x / 90), x, y, s, k * 1.3, "calm" if who != "gran" else "calm specs", **EDGE)
        else:
            I.shadow(c, x, y + 2, 28 * s)
            I.show(c, pointing(who, t * 9 + x, 1 if yaw < 0 else -1), x, y, s, yaw, mood, **EDGE)

    # ---- the hook
    def opening(self, c, u, t):
        ages = [t - a for a in self.SLAMS]
        k = hit(ages)
        self.standoff(c, lerp(1.0, 1.1, ease(u)) + 0.05 * k, 260, 368, ages, k)
        blue(c, t, 0.5)

    def pointers(self, c, u, t):
        with I.cam(c, lerp(196, 372, ease(u * 1.15)), 330, 1.0, 1.0, t):
            P.put(c, town("night"), -70, -120, 660, 965)
            c.drawRect(rect(-200, -200, 1000, 1000), fill((4, 8, 26), 0.3))
            glow(c, 260, 420, 330, (190, 214, 255), 0.35)
            for who, x, y, s in (("ellie", 66, 560, 1.3), ("teacher", 160, 560, 1.4), ("guard", 214, 622, 1.65), ("gran", 356, 630, 1.75)):
                I.show(c, pointing(who, t * 12 + x, -1), x, y, s, 0.85, BASE_MOOD.get(who, "angry"), light=(0, -0.2, 1), warm=(0.8, 0.84, 0.95), cold=(0.3, 0.34, 0.48))
            blue(c, t, 0.3)
            I.corners(c, 0.6, (lerp(196, 372, ease(u * 1.15)), 330), 380)

    def caught(self, c, u, t, z=(1.0, 1.1), mood="scared", arms=True, off=(), light=1.0, look=0.35):
        with I.cam(c, 260, 330, lerp(z[0], z[1], ease(u)), 0.8, t):
            P.put(c, town("night"), -130, -260, 780, 1140)
            c.drawRect(rect(-200, -200, 1000, 1200), fill((4, 8, 26), 0.42))
            beam(c, 260, -60, 260, 860, 250, 0.9 * light)
            up = 2.8 + 0.04 * math.sin(t * 19)
            b = M.mx(yaw=look * math.sin(t * 3.4), breath=math.sin(t * 7), arms=((up, 0.6, 0.1), (up, 0.6, 0.1)) if arms else ((0.05, 0.16, 0.2), (0.05, 0.16, 0.2)))
            lit = {k: tuple(lerp(p, q, light) for p, q in zip(EDGE[k], LIT[k])) for k in LIT}
            I.show(c, b, 260, 790, 2.05, 0, mood, **{**lit, "light": (0, -0.5, 0.8)})
            star_row(c, 260, 262, 25, [9] * 5, self.now, off, 2.2, 0.8)
            I.corners(c, 0.65, (260, 340), 340)

    def crime(self, c, u, t):
        I.fade(c, 0, 0, 360, 640, ((30, 36, 62), 1), ((8, 10, 22), 1))
        for i in range(12):
            a = i * PI / 6 + t * 0.35
            c.drawPath(poly((180, 270), (180 + 600 * math.cos(a), 270 + 600 * math.sin(a)), (180 + 600 * math.cos(a + 0.26), 270 + 600 * math.sin(a + 0.26))), fill((255, 200, 80), 0.09))
        s = 1 + 1.6 * (1 - ease(t / 0.16))
        glow(c, 180, 270, 210, (255, 180, 70), 0.4)
        biscuit(c, 180, 270, 92 * s, -12 + 10 * math.sin(t * 2))
        P.text(c, "THE CRIME", 180, 142, 36, (255, 96, 76), centre=True)
        c.drawRect(rect(112, 382, 136, 34), fill((240, 230, 196)))
        I.words(c, "EVIDENCE 1", 180, 406, 20, (50, 40, 34))

    def rewind(self, c, u, t):
        keep_, shots = self.now, (("parade", 1.4), ("chase", 0.8), ("four", 0.5), ("door", 1.6), ("above", 0.9))
        k = min(len(shots) - 1, int(u * len(shots)))
        name, at = shots[k]
        a, b, _ = [q for q in self.cuts if q[2] == name][0]
        at = min(at, b - a) - (t % 0.3)
        self.now = a + at
        c.save()
        getattr(self, name)(c, at / (b - a), at)
        c.restore()
        self.now = keep_
        c.drawRect(rect(0, 0, 360, 640), fill((90, 120, 200), 0.18))
        for i in range(5):
            y = (i * 143 - t * 900) % 660
            c.drawRect(rect(0, y, 360, 7), fill((235, 240, 255), 0.5))
            c.drawRect(rect(0, y + 9, 360, 3), fill((20, 24, 50), 0.6))
        for i in range(2):
            x = 40 + i * 30
            c.drawPath(poly((x, 134), (x + 28, 116), (x + 28, 152)), fill(WHITE, 1 if (t * 5) % 1 < 0.7 else 0.35))
        P.text(c, "REWIND", 112, 145, 28)

    # ---- one star, two stars
    def pair(self, c, mum_arms, max_arms, mum_mood, max_mood, z=1.0, x=260, y=345, tin_=True, nod=0.0):
        t = self.now
        with I.cam(c, x, y, z, 4 * hit(self.ages(2)), t):
            morning(c)
            for px in (170, 356):
                I.shadow(c, px, 552, 40)
            b = I.body("mum", arms=mum_arms, breath=math.sin(t * 4), nod=0.1)
            I.show(c, b, 362, 550, 1.42, -0.62, mum_mood, **I.DAY)
            if tin_:
                p = I.hand_at(b, 0, 362, 550, 1.42, -0.62)
                tin(c, p[0] + 4, p[1] + 10, 0.95)
            I.show(c, M.mx(arms=max_arms, breath=math.sin(t * 5), nod=nod), 166, 552, 1.14, 0.55, max_mood, **I.DAY)
            star_row(c, 166, 552 - 1.14 * 262, 21, self.ages(2), t)

    def kitchen(self, c, u, t):
        self.pair(c, ((1.35, 0.0, 0.3), (0.5, 0.5, 1.6)), ((-0.35, 0.05, -0.2), (-0.35, 0.05, -0.2)), "angry" if t > 0.5 else "calm", "crumbs", lerp(1.0, 1.1, ease(u)))

    def close(self, c, bg, mood, t, n, lit=I.DAY, arms=((0.05, 0.16, 0.2), (0.05, 0.16, 0.2)), z=1.0, yaw=0.0, nod=0.0, glow_=0.3):
        """Max from the chest up, with room for the stars above him."""
        ages = self.ages(n)
        k = hit(ages)
        with I.cam(c, 260, 330, z + 0.04 * k, 6 * k, t):
            bg(c)
            I.show(c, M.mx(arms=arms, yaw=yaw, nod=nod, breath=math.sin(t * 6)), 260, 790, 2.05, 0, mood, **lit)
            star_row(c, 260, 258, 30 if n < 4 else 27, ages, self.now, (), 2.2, 0.8)
            if ages[-1] > 0:
                glow(c, 260, 300, 260, (255, 200, 80), glow_)

    def big(self, im):
        def bg(c):
            P.put(c, im, -130, -230, 780, 1140)
        return bg

    def big_morning(self, c):
        c.save()
        c.translate(-130, -200)
        c.scale(1.5, 1.5)
        morning(c)
        c.restore()

    def no(self, c, u, t):
        landed = self.ages(1)[0] > 0
        self.close(c, self.big_morning, "scared" if landed else "crumbs smile", t, 1, yaw=0.1 * math.sin(t * 6), nod=-0.12 if landed else 0)

    def above(self, c, u, t):
        self.pair(c, ((0.3, 0.1, 0.6), (0.3, 0.3, 0.6)), ((0.7, 0.6, 1.0), (0.7, 0.6, 1.0)), "scared", "scared", lerp(1.05, 1.22, ease(u)), 235, 320, True, -0.35)

    def stare(self, c, u, t):
        with I.cam(c, 260, 300, lerp(1.0, 1.14, ease(u))):
            self.big_morning(c)
            I.show(c, I.body("mum", yaw=-0.25, nod=0.05, breath=math.sin(t * 3)), 270, 800, 2.6, 0, "scared" if u < 0.55 else "side", light=(-0.8, -0.4, 0.6), warm=(1.05, 0.92, 0.6), cold=(0.46, 0.45, 0.46))
            star(c, 152, 218, 32, 0.6 * math.sin(self.now * 2.2))
            I.corners(c, 0.4, (260, 300), 360)

    def what(self, c, u, t):
        self.pair(c, ((1.9 + 0.05 * math.sin(t * 20), 0.0, 0.0), (0.5, 0.5, 1.6)), ((0.2, 0.2, 0.4), (0.2, 0.2, 0.4)), "angry", "side", 1.15, 250, 335, False)

    def nothing(self, c, u, t):
        a = 2.9 + 0.2 * math.sin(t * 22)
        done = self.ages(2)[1] > 0
        self.close(c, self.big_morning, "scared" if done else "grin", t, 2, arms=((0.3, 0.3, 0.5), (0.3, 0.3, 0.5)) if done else ((a, 0.35, 0.5), (a, 0.35, 0.5)), yaw=0.15 * math.sin(t * 9), nod=-0.15 if done else 0)

    # ---- the rule
    def onmyway(self, c, u, t):
        """Somebody else's lie: he is still at home in his bedroom."""
        a = self.since("rule", "lie") - 0.15
        with I.cam(c, 250, 335, lerp(1.0, 1.1, ease(u)), 5 * hit([a]), t):
            P.put(c, I.still("bedroom", I.bedroom), 0, 0, 520, 760)
            c.drawRect(rect(0, 0, 520, 760), skia.Paint(Color=P.col((90, 80, 70)), BlendMode=skia.BlendMode.kPlus))
            I.fade(c, 48, 98, 45, 104, ((120, 184, 232), 1), ((224, 238, 230), 1))
            I.fade(c, 97, 98, 45, 104, ((120, 184, 232), 1), ((224, 238, 230), 1))
            b = I.body("b", arms=((0.1, 0.3, 0.5), (2.5, 0.25, 1.5)), legs=((1.45, 1.45), (1.45, 1.45)), breath=math.sin(t * 4))
            I.show(c, b, 250, 530, 1.4, 0, "smile" if a < 0 else "scared", **I.DAY)
            phone(c, I.hand_at(b, 1, 250, 530, 1.4) + (3, -4), 12)
            star_row(c, 250, 530 - 1.4 * 268, 25, [a], t)
        if t > 0.35:
            M.pop(c, t - 0.35, 130, lambda k: bubble(k, "I'M ON MY WAY!", 88, 146, 15))

    def see(self, c, u, t):
        with I.cam(c, 260, 352, lerp(0.98, 1.12, ease(u))):
            P.put(c, town("day"), 0, 0, 520, 760)
            for who, x, y, s, yaw in (("teacher", 152, 505, 0.85, 0.6), ("c", 372, 505, 0.85, -0.6), ("a", 116, 556, 1.12, 0.7), ("gran", 404, 556, 1.08, -0.7)):
                I.shadow(c, x, y + 2, 30 * s)
                arms = ((0.05, 0.16, 0.3), (0.05, 0.16, 0.3)) if u < 0.45 else ((1.5, 0.1, 1.4), (0.05, 0.16, 0.3))
                I.show(c, I.body(who, arms=arms, yaw=0.3 * (1 if yaw > 0 else -1)), x, y, s, yaw, "calm specs" if who in ("gran", "teacher") else "scared", **I.DAY)
            y = lerp(530, 580, u)
            I.shadow(c, 260, y + 2, 34)
            I.show(c, M.mx(arms=None, walk=t * 1.7, yaw=0.45 * math.sin(t * 3)), 260, y, lerp(1.0, 1.22, u), 0, "side", **I.DAY)
            star_row(c, 260, y - lerp(1.0, 1.22, u) * 262, 21, self.ages(2), self.now)

    def door(self, c, u, t):
        locked = self.since("two", "locked")
        with I.cam(c, lerp(238, 258, ease(u)), 318, lerp(1.0, 1.12, ease(u)), 6 * max(0, 1 - abs(locked - 0.05) * 6), t):
            P.put(c, I.still("corridor", corridor), 0, 0, 520, 760)
            c.save()
            c.clipRect(rect(248, 144, 116, 148))
            I.fade(c, 248, 144, 116, 148, ((236, 226, 190), 1), ((190, 176, 140), 1))
            c.drawRect(rect(256, 150, 60, 40), fill((40, 84, 66)))
            I.show(c, I.body("teacher", arms=((0.2, 0.1, 0.3), (0.9, 0.1, 0.9)), yaw=-0.2, breath=math.sin(t * 4)), 310, 472, 1.32, -0.25, "calm specs" if locked < 0 else "cross specs", **I.DAY)
            c.drawPath(poly((248, 292), (296, 144), (312, 144), (264, 292)), fill((255, 255, 255), 0.18))
            c.restore()
            c.drawCircle(378, 322, 8, fill((226, 200, 120), 1, True))
            if locked > 0:
                padlock(c, 368, 330, 1.25 * (1 + 1.5 * (1 - ease(locked / 0.12))))
            I.shadow(c, 158, 562, 40)
            I.show(c, M.mx(arms=((0.1, 0.2, 0.3), (0.1 + 1.3 * ease((locked - 0.4) / 0.2), 0.1, 0.3)), breath=math.sin(t * 5)), 158, 560, 1.26, 0.75, "calm" if locked < 0 else "scared", **I.DAY)
            star_row(c, 158, 560 - 1.26 * 260, 21, self.ages(2), self.now)

    def fine(self, c, u, t):
        done = self.ages(3)[2] > 0
        self.close(c, self.big(I.still("corridor", corridor)), "scared" if done else "grin", t, 3, arms=((0.9, 0.6, 1.4), (0.9, 0.6, 1.4)) if not done else ((0.2, 0.2, 0.4), (0.2, 0.2, 0.4)), nod=-0.15 if done else 0.04 * math.sin(t * 12))

    # ---- three and four
    def three(self, c, u, t):
        with I.cam(c, 260, 350, lerp(1.0, 1.12, ease(u))):
            P.put(c, town("day"), 0, 0, 520, 760)
            for who, x, yaw in (("a", 130, 0.7), ("c", 392, -0.7)):
                k = 1 if x > 260 else -1
                I.shadow(c, x + k * 26 * u, 532, 28)
                I.show(c, I.body(who, arms=((1.2, 0.3, 0.8), (1.2, 0.3, 0.8)), walk=t * 1.5), x + k * 26 * u, 530, 1.0, yaw, "scared", **I.DAY)
            I.shadow(c, 260, 562, 36)
            I.show(c, M.mx(yaw=0.5 * math.sin(t * 4), breath=math.sin(t * 5)), 260, 560, 1.2, 0, "scared", **I.DAY)
            star_row(c, 260, 560 - 1.2 * 262, 21, self.ages(3), self.now)

    def friend(self, c, u, t):
        with I.cam(c, 260, 335, lerp(1.0, 1.1, ease(u))):
            P.put(c, town("eve"), -60, -110, 650, 950)
            I.shadow(c, 118, 500, 18)
            I.show(c, M.mx(arms=None, walk=t * 1.2), 118, 498, 0.62, -0.7, "calm", **M.EVENING)
            star_row(c, 118, 498 - 0.62 * 270, 13, self.ages(3), self.now)
            b = I.body("ben", arms=((0.2, 0.2, 0.4), (2.4, 0.3, 1.6)), yaw=-0.45 + 0.3 * math.sin(t * 3), breath=math.sin(t * 6))
            I.show(c, b, 300, 690, 1.75, -0.1, "ben" if t < 0.4 else "scared", **M.EVENING)
            phone(c, I.hand_at(b, 1, 300, 690, 1.75, -0.1) + (4, -6), 14)
            M.bin_(c, 300, 640, 1.5)
        if t > 0.5:
            def call(k):
                I.panel(k, 196, 124, 146, 52)
                P.text(k, "CALLING 999", 269, 147, 17, centre=True)
                P.text(k, "POLICE" + "." * (int(t * 6) % 4), 238, 168, 15, (120, 190, 255))
            M.pop(c, t - 0.5, 150, call)

    def wasnt(self, c, u, t):
        done = self.ages(4)[3] > 0
        w = 1.0 + 0.4 * math.sin(t * 16)
        self.close(c, self.big(town("eve")), "scared" if done else "shout", t, 4, M.EVENING, ((w, 0.8, 0.9), (2.0 - w, 0.8, 0.9)) if not done else ((0.3, 0.3, 0.6), (0.3, 0.3, 0.6)), yaw=0.25 * math.sin(t * 11), nod=-0.12 if done else 0)
        blue(c, t, min(1, t))

    def four(self, c, u, t):
        with I.cam(c, 260, 360, lerp(0.95, 1.06, ease(u)), 3, t):
            P.put(c, town("eve"), 0, 0, 520, 760)
            x = lerp(620, 392, ease(t / 0.4))
            c.save()
            c.translate(2 * x, 0)
            c.scale(-1, 1)
            I.police_side(c, x, 540, 0.95, -t * 12, t)
            c.restore()
            I.shadow(c, 168, 572, 36)
            I.show(c, M.mx(arms=((1.2, 0.7, 0.6), (1.2, 0.7, 0.6)), breath=math.sin(t * 7)), 168, 570, 1.2, 0.5, "scared", **M.EVENING)
            star_row(c, 176, 570 - 1.2 * 262, 19, self.ages(4), self.now)
            blue(c, t, 0.8)

    def chase(self, c, u, t):
        with I.cam(c, 260 + 4 * math.sin(t * 19), 345, lerp(1.0, 1.1, u), 3, t):
            k = 1 + 0.25 * ((t * 1.4) % 1)
            P.put(c, town("eve"), 260 - 300 * k, 380 - 440 * k, 600 * k, 877 * k)
            for i, (who, x, y, s) in enumerate((("c", 142, 500, 0.86), ("teacher", 380, 500, 0.86), ("a", 212, 490, 0.8), ("b", 318, 490, 0.8), ("guard", 110, 545, 1.05), ("gran", 412, 545, 1.02), ("ellie", 176, 530, 0.95), ("ben", 350, 530, 0.95))):
                I.show(c, sprint(who, t * 2.7 + i * 0.37), x + 5 * math.sin(t * 9 + i), y, s, 0, BASE_MOOD.get(who, "angry") if who != "ben" else "angry", **M.EVENING)
            I.show(c, dog(t * 2.4), 178, 592, 1.15, 0.15, "calm", **M.EVENING)
            I.shadow(c, 266, 600, 44)
            I.show(c, sprint("max", t * 3.1), 266, 596, 1.36, 0.05 * math.sin(t * 19), "scared", **M.EVENING)
            star_row(c, 266, 596 - 1.36 * 262, 21, self.ages(4), self.now)
            blue(c, t, 0.8)

    def parade(self, c, u, t):
        x = lerp(290, -470, ease(u * 1.05))
        with I.cam(c, x, 385, 0.86, 2, t):
            off = (t * 420) % 520
            c.drawRect(rect(-1200, 700, 2400, 300), fill((58, 46, 50)))
            for k in range(-3, 3):
                P.put(c, town("eve"), k * 520 - off, 0, 521, 760)
            y = 566
            for k, (who, px, s) in enumerate((("guard", 96, 1.1), ("gran", 10, 1.05))):
                I.shadow(c, px, y + 2, 34)
                I.show(c, sprint(who, t * 2.8 + 0.4 * k), px, y, s, 1.15, BASE_MOOD.get(who, "angry"), roll=0.1, **M.EVENING)
            for k, px in enumerate((206, 160)):
                I.shadow(c, px, y + 14, 34)
                I.show(c, dog(t * 2.6 + 0.35 * k), px, y + 12, 1.0, 1.2, "calm", **M.EVENING)
            I.police_side(c, -200, y + 6, 1.05, t * 14, t)
            van(c, -500, y + 8, 1.15, t)
            I.shadow(c, 330, y + 2, 40)
            I.show(c, sprint("max", t * 3.1), 330, y, 1.2, 1.15, "scared", roll=0.13, **M.EVENING)
            star_row(c, 336, y - 1.2 * 264, 19, self.ages(4), self.now)
            for i in range(9):
                c.drawRect(rect(x + (i * 197 - t * 2200) % 700 - 350, 200 + i * 40, 90, 2), fill((255, 240, 220), 0.35))

    def scared(self, c, u, t):
        ages = self.ages(5)
        on = ease((ages[4] + 0.3) / 0.2)
        dark = ease(t / 0.5)

        def bg(k):
            P.put(k, town("night"), -160 - 30 * u, -270, 840 + 60 * u, 1220)
            beam(k, 260, -60, 260, 860, 250, 0.9 * on)
        run = M.run(t * 3.1)
        with I.cam(c, 260 + 5 * math.sin(t * 19) * (1 - on), 330, 1.0 + 0.05 * hit(ages), 7 * hit(ages) + 1.5, t):
            bg(c)
            dim = dict(light=(0.2, -0.6, 0.7), warm=(0.66, 0.68, 0.86), cold=(0.36, 0.4, 0.54))
            lit = {k: tuple(lerp(p, q, on) for p, q in zip(dim[k], LIT[k])) for k in LIT}
            b = run if ages[4] < -0.25 else M.mx(arms=((2.75, 0.6, 0.1), (2.75, 0.6, 0.1)), nod=-0.12, breath=math.sin(t * 7))
            I.show(c, b, 260, 790, 2.05, 0.05 * math.sin(t * 19) * (1 - on), "shout" if ages[4] < -0.2 else "scared", **{**lit, "light": (0, -0.5, 0.8)})
            star_row(c, 260, 260, 25, ages, self.now, (), 2.2, 0.8)
        blue(c, t, 0.7 * dark)

    # ---- the way out
    def five(self, c, u, t):
        self.standoff(c, lerp(1.0, 1.14, ease(u)), 260, 368, [9] * 5)

    def way(self, c, u, t):
        self.caught(c, u, t, (1.0, 1.14), "scared", True, look=0.6)

    def ate(self, c, u, t):
        with I.cam(c, 260, 300, lerp(1.0, 1.12, ease(u))):
            P.put(c, town("night"), -200, -360, 900, 1315)
            c.drawRect(rect(-200, -200, 1000, 1200), fill((4, 8, 26), 0.42))
            beam(c, 260, -160, 260, 860, 280, 0.9)
            I.show(c, M.mx(nod=0.1 * ease(t / 0.4), breath=1.2 * math.sin(t * 5)), 260, 800, 2.7, 0, "sad", **{**LIT, "light": (0, -0.4, 0.9)})
            I.corners(c, 0.7, (260, 300), 330)

    def out(self, c, u, t):
        off = self.outs()
        left = sum(o < 0 for o in off)
        light = lerp(1, 0.0, ease((off[0] + 0.1) / 0.3))
        self.caught(c, u, t, (1.0, 1.06), "sad" if left > 2 else "calm" if left else "smile", False, off, light, 0.0)
        glow(c, 180, 300, 300, (255, 190, 110), 0.18 * (1 - light))

    def home(self, c, u, t):
        self.standoff(c, 1.0, 260, 368, (), gone=max(0.001, 0.9 * u ** 1.3), light=0, moods="smile")

    WARM = dict(light=(0.3, -0.5, 0.8), warm=(0.95, 0.78, 0.58), cold=(0.36, 0.38, 0.5))

    def lamp_street(self, c):
        P.put(c, town("night"), -90, -160, 700, 1023)
        c.drawRect(rect(428, 80, 9, 500), fill((44, 48, 60)))
        c.drawPath(poly((412, 84), (452, 84), (444, 58), (420, 58)), fill((255, 224, 150)))
        glow(c, 432, 78, 330, (255, 190, 100), 0.5)

    def hug(self, c, u, t):
        with I.cam(c, 262, 345, lerp(1.0, 1.16, ease(u))):
            self.lamp_street(c)
            j = ease(t / 0.45)
            mx, px = lerp(400, 306, j), lerp(190, 226, j)
            I.shadow(c, 264, 572, 74)
            sway = 0.03 * math.sin(t * 3)
            I.show(c, M.mx(arms=((1.1 * j, 0.1, 0.4), (1.1 * j, 0.1, 0.4)), nod=0.1), px, 572, 1.2, 1.15, "smile", roll=sway, **self.WARM)
            I.show(c, I.body("mum", arms=((0.85 * j + 0.1, 0.15, 1.0 * j), (0.8 * j + 0.1, 0.0, 1.1 * j)), nod=0.35), mx, 574, 1.5, -1.0, "smile", roll=sway - 0.1 * j, **self.WARM)
            I.corners(c, 0.5, (262, 340), 400)

    def together(self, c, t, x, y, z, mum="smile", mnod=0.15, arms=((0.1, 0.2, 0.3), (0.1, 0.2, 0.3))):
        with I.cam(c, x, y, z):
            self.lamp_street(c)
            I.shadow(c, 176, 572, 36)
            I.shadow(c, 340, 574, 42)
            I.show(c, I.body("mum", arms=arms, nod=mnod, breath=math.sin(t * 3)), 340, 574, 1.5, -0.6, mum, **self.WARM)
            I.show(c, M.mx(nod=-0.32, breath=math.sin(t * 4)), 176, 572, 1.2, 0.65, "calm", **self.WARM)
            I.corners(c, 0.5, (262, 340), 400)

    def dad(self, c, u, t):
        self.together(c, t, lerp(256, 236, ease(u)), lerp(345, 335, u), lerp(1.0, 1.22, ease(u)), "smile" if self.since("dad", "Dad") < 0.25 else "side")

    def mum_star(self):
        return self.now - self.E["soon"] - 0.75

    def soon(self, c, u, t):
        a = self.mum_star()
        with I.cam(c, 260, 330, lerp(1.0, 1.05, ease(u)) + 0.04 * hit([a]), 4 * hit([a]), t):
            self.lamp_street(c)
            I.show(c, I.body("mum", breath=math.sin(t * 3), yaw=-0.1, nod=0.08), 260, 800, 2.05, -0.1, "smile" if a < 0.12 else "scared" if a < 0.5 else "sad", **self.WARM)
            star_row(c, 256, 240, 34, [a], self.now)
            I.corners(c, 0.55, (260, 320), 360)

    def look(self, c, u, t):
        g = ease(t / 0.4)
        with I.cam(c, 260, 300, lerp(1.0, 1.2, ease(u))):
            self.lamp_street(c)
            I.show(c, M.mx(nod=-0.35 * g, yaw=0.25 * g, breath=math.sin(t * 3)), 250, 800, 2.7, 0.1, "calm" if t < 0.7 else "sad", light=(0.6, -0.7, 0.6), warm=(1.05, 0.9, 0.5), cold=(0.32, 0.34, 0.46))
            glow(c, 430, 120, 260, (255, 200, 70), 0.55 * g)
            I.corners(c, 0.7, (260, 300), 330)

    def black(self, c, u, t):
        c.drawRect(rect(0, 0, 360, 640), fill((0, 0, 0)))

    # ---- noises
    def sounds(self, m):
        super().sounds(m)
        SR = K.SR

        def ding(t, k, g=0.2):
            f = 1046.5 * 2 ** (k / 12)
            m.add(t, m.tone(f, 1.1, 4.5, (1, 0.5, 0.3, 0.2)), g)
            m.add(self.when(t) + 0.07, m.tone(f * 1.5, 1.3, 4, (1, 0.4, 0.25)), g)

        def chopper(a, b, g):
            a, b = self.when(a), self.when(b)
            u = np.arange(int((b - a) * SR)) / SR
            s = m.rng.normal(0, 1, len(u))
            s = np.convolve(s, np.ones(60) / 60, "same") * 5
            m.add(a, s * (0.12 + np.maximum(0, np.sin(2 * PI * 11.5 * u)) ** 3) * np.minimum(1, u / 0.05) * np.minimum(1, (b - a - u) / 0.5), g)

        def siren(a, b, g, rise=False):
            a, b = self.when(a), self.when(b)
            u = np.arange(int((b - a) * SR)) / SR
            f = 640 + 190 * np.sin(2 * PI * 0.8 * u)
            s = np.tanh(2 * np.sin(2 * PI * np.cumsum(f) / SR))
            env = np.minimum(1, u / (0.9 if rise else 0.1)) * np.minimum(1, (b - a - u) / 0.4)
            m.add(a, s * env, g)

        def bark(t, g=0.2):
            u = np.arange(int(0.17 * SR)) / SR
            s = np.tanh(3 * np.sin(2 * PI * (420 * u - 700 * u * u))) + 0.5 * m.noise(0.17, 500, 2500)[:len(u)]
            m.add(t, s * np.sin(PI * u / 0.17) ** 0.7, g)

        for k, a in enumerate(self.SLAMS):
            ding(a, 2 * k, 0.13)
            m.thud(a, 0.4)
        chopper(0, "lie+1.5", 0.32)
        siren(0, "lie+1.4", 0.022)
        m.thud("lie+1.55", 0.45)
        for k in range(5):
            m.sfx(self.when("lie+2.75") + 0.2 * k, "ui_scratch_%d" % (k % 5), 0.16)
        m.whoosh("lie+2.7", 0.2)
        for k, i in enumerate(self.LIES):
            ding(self.E[i] + 0.2, 2 * k)
            m.thud(self.E[i] + 0.22, 0.32)
        ding("rule:lie+0.15", -3, 0.12)
        m.sfx("rule+0.35", "ui_pop_1", 0.2)
        m.sfx("what", "ui_question_1", 0.12)
        for k in range(3):
            m.sfx(self.when("see") + 0.45 * k, "step_concrete_%d" % k, 0.2)
        m.sfx("two:locked", "metal_heavy_1", 0.4)
        m.sfx("two:locked+0.08", "door_close_1", 0.3)
        for k in range(3):
            m.sfx(self.when("two:locked") + 0.55 + 0.16 * k, "wood_knock_%d" % k, 0.3)
        for k in range(3):
            m.add(self.when("friend") + 0.5 + 0.13 * k, m.tone(1200, 0.09, 6, (1, 0.6)), 0.09)
        siren("wasnt", "scared+0.8", 0.05, True)
        m.sfx("four+0.05", "whoosh_1", 0.3)
        for k in range(int((self.when("scared+0.9") - self.when("chase")) / 0.17)):
            m.sfx(self.when("chase") + 0.17 * k, "step_concrete_%d" % (k % 5), 0.16)
        for d in (0.9, 1.12, 1.75, 1.95, 2.3):
            bark(self.when("chase") + d)
        for k, n in enumerate((0, 4, 7, 12, 11, 7, 9, 5, 4, 7, 0)):     # the van's own little tune
            m.add(self.when("chase") + 2.5 + 0.14 * k, m.tone(1046.5 * 2 ** (n / 12), 0.4, 7, (1, 0, 0.4)), 0.08)
        chopper("scared+0.2", "five", 0.32)
        m.thud("five-0.1", 0.45)
        chopper("five", "ate", 0.05)
        for k in range(3):
            m.heart(self.when("way") + 0.95 * k, 0.32)
        for k in range(5):
            t = self.when("out") + 0.1 + 0.42 * k
            m.add(t, m.tone(1318.5 * 2 ** (-2 * k / 12), 0.5, 7, (1, 0.3), -0.5), 0.12)
            m.add(t, m.noise(0.3, 1500, 6000), 0.05)
        chopper("home-0.1", "hug", 0.1)
        for k, (n, d) in enumerate(((0, 0), (4, 0.4), (7, 0.8), (12, 1.2), (11, 1.8), (7, 2.2), (9, 2.6), (4, 3.2), (5, 3.8), (0, 4.4))):     # soft bells for the hug
            t = self.when("hug") - 0.3 + d
            if t < self.when("dad:Dad"):
                m.add(t, m.tone(523.25 * 2 ** (n / 12), 1.8, 2.6, (1, 0.25, 0.08)), 0.07)
        m.sfx("hug+0.3", "cloth_1", 0.3)
        t = self.E["soon"] + 0.75
        ding(t, 0, 0.24)
        m.thud(t, 0.3)
        m.thud("soon+4.0", 0.5, 44)

    def thumbnail(self, out):
        self.now, self.before = self.when("lie+0.6"), None
        super().thumbnail(out)

    THUMB = ("lie+0.6", "MOST WANTED", "1 BISCUIT")


if __name__ == "__main__":
    Film.main()
