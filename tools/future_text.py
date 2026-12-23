"""ONE TEXT FROM YOUR FUTURE SELF: an "In this town" story in the grown-up cartoon look of dylan_lies.py, with the same deep voice.

    .venv/bin/python tools/future_text.py --sheet sheet.jpg       every option is in the note at the top of tools/short_kit.py

Everyone gets one text from their future self. Maya's says "Don't trust Mum". But Ben never got one, because he had no future, and
Mum's says Maya dies today. So Maya has no future either, and something else is texting her. The end has no words: the second text,
the gap in the boards, and who is under the street lamp.
Can be used again: phone (any messages), flip_phone, bubble, clock, boards, chains, cupcake, curls (Maya's hair), hold.
"""
import math
import os
import sys

import numpy as np
import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import short_kit as K
import teen_look as T
import dylan_lies as D
import pendulum_video as V
from cartoon_look import G, curve, lines, oval, paint
from dylan_lies import mix, place, shade, words
from pendulum_video import ease, lerp

W, H, PI, INK, E = V.W, V.H, math.pi, T.INK, T.E
BLUE = 0x7FCBFF                                                   # the light of a phone

T.LOOKS.update({
    "maya": dict(skin=0xD9A07C, skin2=0xA8705A, hair=0x2E1F2C, hair2=0x1A111C, shine=0x6E4A62, iris=0x6A4526, brow=0x1F141E, wide=0.93),
    "mira": dict(skin=0xD39A78, skin2=0xA06A54, hair=0x33232E, hair2=0x1E141E, shine=0x74586A, iris=0x6A4526, brow=0x1F141E, wide=0.95),
    "ben": dict(skin=0xF4D0B6, skin2=0xCB9A86, hair=0xB98A4A, hair2=0x86602E, shine=0xDDB777, iris=0x5F7890, brow=0x86602E, wide=0.98),
})
T.STYLE.update(maya="curls", mira="tied", ben="mess")
T.GIRLS += ("maya", "mira")
_back, _front = T.hair_back, T.hair_front


def bumps(path, r, n):
    """A cloudy edge that follows a line."""
    p = curve(path, False, 12)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    k = np.linspace(0, d[-1], n)
    return [(np.interp(a, d, p[:, 0]), np.interp(a, d, p[:, 1]), r * (0.85 + 0.3 * abs(math.sin(i * 2.3)))) for i, a in enumerate(k)]


def blob(g, balls, body, col, shade_, off=(-12, -10)):
    """Curly hair: one shape made of many round curls."""
    p = g.path(body)
    for x, y, r in balls:
        q = g.path(oval(x, y, r, r, 20))
        p = skia.Op(p, q, skia.PathOp.kUnion_PathOp) or p
    g.c.drawPath(p, paint(shade_))
    g.c.save()
    g.c.clipPath(p, True)
    q = skia.Path(p)
    q.offset(off[0] * g.k, off[1] * g.k)
    g.c.drawPath(q, paint(col))
    g.c.restore()
    g.c.drawPath(p, paint(INK, E * g.k ** 0.6))


def hair_back(g, who):
    if T.STYLE[who] != "curls":
        return _back(g, who)
    L = T.LOOKS[who]
    edge = bumps([(-120, 240), (-190, 150), (-180, 10), (-160, -110), (-90, -200), (0, -226), (90, -200), (160, -110), (180, 10), (190, 150), (120, 240)], 44, 21)
    blob(g, edge, curve([(0, -220), (150, -120), (180, 100), (110, 240), (-110, 240), (-180, 100), (-150, -120)]), L["hair2"], L["hair2"])


def hair_front(g, who, blow=0.0):
    if T.STYLE[who] != "curls":
        _front(g, who, blow)
        if who == "mira":                                         # a grey streak
            g.shape(curve([(14, -206), (62, -186), (112, -96), (104, -72), (56, -156), (6, -184)]), 0xB9B4C4, 0)
        return
    L = T.LOOKS[who]
    for sx in (-1, 1):
        side = bumps([(sx * 128, 170), (sx * 146, 60), (sx * 138, -50), (sx * 104, -130), (sx * 30, -168)], 36, 9)
        blob(g, side, curve([(sx * 20, -190), (sx * 130, -150), (sx * 160, -20), (sx * 146, 150), (sx * 122, 150), (sx * 122, 0), (sx * 104, -90), (sx * 30, -140)]), L["hair"], L["hair2"])
    for x, y, r in ((-120, -110, 15), (-70, -165, 17), (30, -180, 16), (98, -138, 15), (-146, 20, 14), (140, 30, 14), (134, 110, 13), (-138, 110, 13)):
        q = oval(x, y, r, r, 24)[4:20]
        g.line(q, 5, L["shine"])


T.hair_back, T.hair_front = hair_back, hair_front


# ------------------------------------------------------------------ phones and other things
def wrap(txt, f, wide):
    out, cur = [], ""
    for w in txt.split():
        if cur and f.measureText(cur + " " + w) > wide:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return out + [cur]


def rr(c, x, y, w, h, r, p):
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, p)


def bubble(c, x, y, txt, size=54, s=1.0, col=0x2F7BE8, wide=430, tail=True, left=False):
    """A text message. x, y is its middle (or its top left corner)."""
    if s <= 0:
        return 0
    f = V.font("txt", size)
    ls = wrap(txt, f, wide)
    w, h = max(f.measureText(q) for q in ls) + size * 1.1, len(ls) * size * 1.2 + size * 0.7
    c.save()
    if left:
        c.translate(x, y + h)
        c.scale(s, s)
        c.translate(0, -h)
    else:
        c.translate(x, y)
        c.scale(s, s)
        c.translate(-w / 2, -h / 2)
    if tail:
        c.drawPath(skia.Path().addPoly([skia.Point(size * 0.25, h - size * 0.9), skia.Point(-size * 0.28, h + size * 0.06), skia.Point(size * 0.95, h - 3)], True), paint(col))
    rr(c, 0, 0, w, h, size * 0.62, paint(col))
    for k, q in enumerate(ls):
        c.drawString(q, size * 0.55, size * 1.27 + k * size * 1.2, f, paint(0xFFFFFF))
    c.restore()
    return h


def phone(c, t, x, y, s, rot=0.0, name="Future You", msgs=(), clock="00:00", foot="You can't reply", footlit=0.0, buzz=0.0, empty=0.0, typing=0.0, hand=None, wall=(0x1A2350, 0x0C1028)):
    """A big phone. msgs is [(words, seconds since it came)]. buzz shakes it, empty shows "No messages". hand is a skin (a LOOKS entry)."""
    c.save()
    c.translate(x + buzz * 9 * math.sin(t * 95), y + buzz * 4 * math.sin(t * 71))
    c.rotate(rot + buzz * 0.9 * math.sin(t * 83))
    c.scale(s, s)
    g = G(c, 0, 0)
    if hand:
        g.line(curve([(420, 1400), (330, 900), (250, 560), (200, 300)], False), 250, hand["skin"], 8)
        g.line(curve([(452, 1400), (372, 900), (300, 560), (250, 300)], False), 150, hand["skin2"], 0)
        g.line(curve([(-210, 640), (-330, 480), (-345, 330)], False), 84, hand["skin"], 8)
    T.glow(c, 0, 0, 900, BLUE, 0.38)
    rr(c, -312, -572, 624, 1144, 84, paint(INK))
    rr(c, -304, -564, 608, 1128, 78, paint(0x2B2E44))
    rr(c, -286, -546, 572, 1092, 64, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -546), (0, 546)], [V.rgb(wall[0]), V.rgb(wall[1])])))
    rr(c, -70, -528, 140, 30, 15, paint(0x05060F))
    f = V.font("txt", 30)
    c.drawString(clock, -240, -498, f, paint(0xFFFFFF))
    rr(c, 186, -522, 52, 25, 7, paint(0xFFFFFF, 3))
    c.drawRect(skia.Rect.MakeXYWH(191, -517, 32, 15), paint(0xFFFFFF))
    c.drawCircle(0, -408, 48, paint(0x4A66B8))                    # who it is from
    c.drawCircle(0, -422, 17, paint(0xDCE8FF))
    c.save()
    c.clipPath(skia.Path().addCircle(0, -408, 48), True)
    c.drawOval(skia.Rect.MakeXYWH(-34, -398, 68, 70), paint(0xDCE8FF))
    c.restore()
    words(c, name, 0, -326, 42, 0xFFFFFF, font="txt")
    c.drawRect(skia.Rect.MakeXYWH(-286, -288, 572, 3), paint(0xFFFFFF, 0, 0.16))
    yy = -246
    for q, age in msgs:
        if age > 0:
            yy += bubble(c, -246, yy, q, 62, V.pop(age, 0, 0.3), 0x3478F0, 400, left=True) + 34
    if typing:
        rr(c, -246, yy, 170, 84, 40, paint(0x3A4470))
        for k in range(3):
            c.drawCircle(-202 + 41 * k, yy + 42 - 9 * max(0, math.sin(t * 9 - k)), 12, paint(0xDCE8FF))
    if empty:
        words(c, "No messages", 0, 60, 58, 0xAEB9E0, font="txt", a=empty)
    if foot:
        rr(c, -250, 440, 500, 72, 36, paint(mix(0xFFFFFF, 0xFF5A5A, footlit), 3, 0.35 + 0.65 * footlit))
        words(c, foot, 0, 476, 34, mix(0xAEB9E0, 0xFF8A8A, footlit), font="txt", a=0.6 + 0.4 * footlit)
    c.drawPath(skia.Path().addPoly([skia.Point(80, -546), skia.Point(220, -546), skia.Point(-180, 546), skia.Point(-286, 546), skia.Point(-286, 440)], True), paint(0xFFFFFF, 0, 0.035))
    if hand:
        for k, yf in enumerate((-20, 100, 218, 328)):             # fingers round the far side
            g.line(curve([(372, yf + 40), (330, yf + 8), (268 + 5 * (k % 2), yf)], False), 74, hand["skin"], 8)
        g.line(curve([(-352, 420), (-330, 300), (-262, 214)], False), 78, hand["skin"], 8)
        g.shape(curve([(-276, 196), (-252, 186), (-238, 204), (-252, 228), (-274, 226)]), 0xF6D8C8, 0)
    c.restore()


def flip_phone(c, x, y, s, rot, txt, on=1.0):
    """Mum's phone, more than twenty years old."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    g = G(c, 0, 0)
    a, b = 0x8E93A8, 0x5F6480
    g.shape(curve([(-262, 60), (262, 60), (270, 300), (240, 640), (0, 668), (-240, 640), (-270, 300)]), a, 8, b, (-16, -10))
    g.shape(oval(0, 170, 74, 54), b, 6, 0x43475E, (0, -8))
    for r_ in range(4):
        for q in range(3):
            g.shape(oval(-150 + 150 * q, 290 + 88 * r_, 58, 31), 0xD6DAE8, 5, 0xA6ABC0, (0, -7))
            words(c, "123456789*0#"[r_ * 3 + q], -150 + 150 * q, 290 + 88 * r_, 32, 0x3A3F5C, font="txt")
    g.shape(lines([(-276, -600), (276, -600), (276, 30), (-276, 30)]), a, 8, b, (-16, -10))
    g.shape(lines([(-262, 28), (262, 28), (262, 74), (-262, 74)]), b, 7)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(-236, -560, 472, 540))
    c.drawPaint(paint(mix(0x28302A, 0xB6D88A, on)))
    if on > 0.5:
        c.drawRect(skia.Rect.MakeXYWH(-236, -560, 472, 66), paint(0x3A5230))
        words(c, "FUTURE YOU", 0, -527, 36, 0xB6D88A, font="txt")
        f = V.font("txt", 57)
        for k, q in enumerate(txt):
            c.drawString(q, -212, -420 + 74 * k, f, paint(0x22321E))
        for k in range(0, 540, 6):
            c.drawRect(skia.Rect.MakeXYWH(-236, -560 + k, 472, 2), paint(0x22321E, 0, 0.10))
    c.restore()
    c.drawRect(skia.Rect.MakeXYWH(-236, -560, 472, 540), paint(INK, 7))
    c.restore()


def clock(g, x, y, r, hour, lit=0xFFE0A0):
    """hour is a number such as 11.98."""
    g.shape(oval(x, y, r, r), lit, r * 0.10)
    for k in range(12):
        a = k * PI / 6
        g.line([(x + r * 0.78 * math.sin(a), y - r * 0.78 * math.cos(a)), (x + r * 0.88 * math.sin(a), y - r * 0.88 * math.cos(a))], r * 0.055, INK)
    for a, ln, w in ((hour * PI / 6, 0.5, 0.11), (hour % 1 * 2 * PI, 0.74, 0.075)):
        g.line([(x, y), (x + r * ln * math.sin(a), y - r * ln * math.cos(a))], r * w, INK)
    g.shape(oval(x, y, r * 0.08, r * 0.08), INK, 0)


def bed_clock(c, x, y, s, txt):
    """A bedside clock with red numbers."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    g = G(c, 0, 0)
    g.shape(curve([(-180, -70), (0, -84), (180, -70), (196, 0), (184, 76), (0, 84), (-184, 76), (-196, 0)]), 0x232640, 7, 0x141628, (-8, -8))
    rr(c, -156, -52, 312, 108, 16, paint(0x0A0610))
    T.glow(c, 0, 0, 230, 0xFF3A3A, 0.4)
    words(c, txt, 0, 2, 92, 0xFF5A50, font="txt")
    c.restore()


def chains(g, y, t, x0=40, x1=760):
    """A chain across a door with a padlock on it."""
    for k in range(int((x1 - x0) / 34)):
        x = x0 + 34 * k
        q = oval(x, y + 40 * math.sin(PI * (x - x0) / (x1 - x0)), 21, 8 if k % 2 else 15)
        g.line(np.vstack([q, q[:1]]), 9, 0x9AA0B8, 4)
    with g.at((x0 + x1) / 2, y + 60, rot=0.10 * math.sin(t * 7) * math.exp(-t * 0.8)):
        g.line(curve([(-34, 20), (-34, -28), (0, -56), (34, -28), (34, 20)], False), 17, 0xB9C0D4, 5)
        g.shape(curve([(-62, 10), (62, 10), (68, 60), (56, 116), (-56, 116), (-68, 60)]), 0xE0A840, 7, 0x9A6A20, (-10, -8))
        g.shape(oval(0, 54, 12, 12), INK, 0)
        g.shape(lines([(-6, 56), (6, 56), (9, 90), (-9, 90)]), INK, 0)


def board(g, x, y, w, rot, h=88):
    with g.at(x, y, rot=rot):
        g.shape(np.array([(-w / 2, -h / 2 + 5), (w / 2 - 14, -h / 2), (w / 2, -6), (w / 2 - 10, h / 2), (-w / 2 + 8, h / 2 - 4), (-w / 2 - 9, 6)], float), 0x9A6E48, 7, 0x6E4A34, (0, -14))
        for q in (-0.2, 0.2):
            g.line(curve([(-w * 0.42, h * q), (-w * 0.1, h * q + 7), (w * 0.2, h * q - 5), (w * 0.42, h * q + 3)], False), 3, 0x6E4A34)
        for sx in (-1, 1):
            g.shape(oval(sx * (w / 2 - 38), 0, 10, 10), 0xC8CCD8, 4)


def cupcake(g, x, y, s, t, flame=1.0):
    with g.at(x, y, s):
        g.shape(lines([(-52, 20), (52, 20), (38, 100), (-38, 100)]), 0xC9573F, 6, 0x8E3A30, (-8, 0))
        for k in (-26, 0, 26):
            g.line([(k, 24), (k * 0.75, 98)], 4, 0x8E3A30)
        g.shape(curve([(-66, 26), (-62, -8), (-34, -30), (0, -46), (34, -30), (62, -8), (66, 26), (0, 36)]), 0xF6D8E4, 6, 0xD0A0B8, (-8, -8))
        g.line([(0, -40), (0, -96)], 11, 0x7FC4E8, 4)
        if flame:
            f = 4 * math.sin(t * 13)
            g.shape(curve([(-11, -108), (f, -144), (11, -108), (0, -98)]), 0xFFC861, 0)
            g.shape(curve([(-5, -108), (f * 0.6, -126), (5, -108), (0, -102)]), 0xFFFBE0, 0)


def hammer(g, x, y, s, rot):
    with g.at(x, y, s, rot=rot):
        g.line([(0, 90), (0, -190)], 24, 0xB07A4C, 6)
        g.shape(curve([(-84, -232), (-60, -226), (40, -232), (82, -222), (84, -176), (40, -166), (-40, -170), (-92, -196)]), 0x8B90A6, 7, 0x5A5F78, (-6, -10))


def hold(col=None, x=20, y=385, rot=-0.12, side=1, back=0x20243C):
    """hands for somebody holding a phone up in front of them. col is the colour of a sleeve."""
    def hands(g, L):
        g.line(curve([(side * 160, 420), (side * 222, 590), (side * 150, 690), (x + side * 46, y + 74)], False), 66, col or L["skin"], E)
        with g.at(x, y, rot=rot):
            g.shape(curve([(-66, -122), (0, -126), (66, -122), (72, 0), (66, 122), (0, 126), (-66, 122), (-72, 0)]), back, E, 0x12152A, (-6, -6))
            g.shape(oval(-36, -88, 13, 13), 0x4A5070, 3)
        T.fist(g, x + side * 34, y + 40, L, 0.0, 0.8)
    return hands


# ------------------------------------------------------------------ places
def night_town(c):
    D.town(c)
    c.drawPaint(skia.Paint(BlendMode=skia.BlendMode.kMultiply, Color=V.rgb(0x5068B8)))
    c.drawPaint(paint(0x3A4C90, 0, 0.22))
    T.glow(c, 860, 330, 330, 0xCFE0FF, 0.55)
    c.drawCircle(860, 330, 58, paint(0xEAF2FF))


def road(c):
    T.down(c, 0x32508A, 0xF2B48A, -100, 1050)
    g = G(c, 0, 1)
    g.shape(curve([(-300, 1000), (-60, 800), (240, 860), (560, 770), (900, 850), (1400, 780), (1400, 1200), (-300, 1200)]), 0x4A5A86, 0)
    for k in range(18):
        x = -200 + 90 * k + 20 * math.sin(k * 3)
        g.shape(np.array([(x - 44, 1060), (x, 800 + 50 * math.sin(k * 2)), (x + 44, 1060)], float), 0x2F4A5A, 0)
    g.shape(lines([(-300, 1050), (1400, 1050), (1400, 2300), (-300, 2300)]), 0x4A4A62, 0)
    g.line([(-300, 1056), (1400, 1056)], 22, 0xB9B4C4, 5)
    for k in range(-2, 8):
        g.shape(np.array([(k * 240, 1300), (k * 240 + 130, 1300), (k * 240 + 100, 1334), (k * 240 - 40, 1334)], float), 0xE8D8A0, 0)


def bens_room(c):
    D.bedroom(c)
    g = G(c, 0, 1)
    for x, y, col, r in ((560, 330, 0x6A3A4A, -0.05), (250, 560, 0x3A6A5A, 0.04)):
        with g.at(x, y, rot=r):
            g.shape(lines([(-70, -100), (70, -100), (70, 100), (-70, 100)]), col, 5)


def hall(c):
    """Inside the front door."""
    T.down(c, 0x4A3A5A, 0x2A2038)
    g = G(c, 0, 1)
    for x in range(-180, 1300, 84):
        c.drawRect(skia.Rect.MakeXYWH(x, -200, 36, 1700), paint(0x5A4668, 0, 0.35))
    g.shape(lines([(-300, 1440), (1400, 1440), (1400, 2300), (-300, 2300)]), 0x3A2834, 6)
    g.shape(lines([(80, 150), (720, 150), (720, 1440), (80, 1440)]), 0x35284A, 7)
    g.shape(lines([(120, 190), (680, 190), (680, 1440), (120, 1440)]), 0x8E3A48, 7, 0x622838, (-18, 0))
    for x in (170, 420):
        for y, h in ((560, 330), (960, 400)):
            g.shape(lines([(x, y), (x + 210, y), (x + 210, y + h), (x, y + h)]), 0x7A3040, 6)
    g.shape(np.vstack([[(190, 480), (190, 380)], curve([(190, 380), (260, 270), (400, 236), (540, 270), (610, 380)], False), [(610, 380), (610, 480)]]), 0x9FC0F0, 7)
    for x in (300, 400, 500):
        g.line([(x, 480), (x, 256)], 7)
    g.shape(lines([(820, 420), (1010, 420), (1010, 680), (820, 680)]), 0xD8A850, 7)
    g.shape(lines([(840, 440), (990, 440), (990, 660), (840, 660)]), 0x5A7A9A, 5)
    g.shape(oval(915, 534, 34, 42), 0xD39A78, 5)


def mums_room(c):
    T.down(c, 0x2C2446, 0x171228)
    g = G(c, 0, 1)
    for x in range(-180, 1300, 96):
        c.drawRect(skia.Rect.MakeXYWH(x, -200, 44, 1700), paint(0x3A2E58, 0, 0.4))
    g.shape(lines([(620, 120), (1300, 120), (1300, 1500), (620, 1500)]), 0x5A3E3A, 7, 0x3E2A2C, (-16, 0))
    for x in (650, 900):
        g.shape(lines([(x, 170), (x + 220, 170), (x + 220, 1400), (x, 1400)]), 0x4E3434, 6)
        g.shape(oval(x + (190 if x < 800 else 30), 800, 15, 15), 0xE9C46A, 5)
    g.shape(oval(250, 420, 150, 200), 0xD8A850, 7)
    g.shape(oval(250, 420, 126, 176), 0x5A6A9A, 5, 0x43507E, (-20, -30))


def window_in(c):
    """A window from inside, at night, before the boards go up."""
    T.down(c, 0x3A3050, 0x201A30)
    g = G(c, 0, 1)
    for x in range(-180, 1300, 84):
        c.drawRect(skia.Rect.MakeXYWH(x, -200, 36, 2000), paint(0x4A3E62, 0, 0.35))
    g.shape(lines([(330, 170), (1010, 170), (1010, 990), (330, 990)]), 0x8A86A8, 7, 0x605C80, (-10, 0))
    g.shape(lines([(370, 210), (970, 210), (970, 950), (370, 950)]), 0x7FB4E8, 6, inside=lambda: (
        T.glow(c, 800, 300, 420, 0xFFF3D0, 0.8), g.shape(curve([(200, 860), (500, 760), (800, 830), (1200, 760), (1200, 1100), (200, 1100)]), 0x4A7A6A, 0), D.house(g, 560, 860, 200, 150, 0xC8A088, 0x8A4A48)))
    g.line([(670, 210), (670, 950)], 18, 0x8A86A8, 4)
    g.line([(370, 580), (970, 580)], 18, 0x8A86A8, 4)
    g.shape(lines([(300, 990), (1040, 990), (1040, 1030), (300, 1030)]), 0x8A86A8, 6)


def kitchen_shut(c):
    D.kitchen(c)
    for y, r in ((330, 0.05), (480, -0.05), (640, 0.03)):
        board(G(c, 0, 1), 640, y, 540, r, 104)


def outside(c):
    """The street under the window, with one lamp."""
    T.down(c, 0x070B20, 0x24305E, -100, 1100)
    g = G(c, 0, 1)
    for x, y, w, h in ((60, 1060, 300, 330), (420, 1040, 240, 270), (1010, 1060, 320, 360)):
        D.house(g, x, y, w, h, 0x141A38, 0x0C1028, 0x2A3868)
    g.shape(curve([(-300, 1050), (300, 1030), (900, 1040), (1400, 1030), (1400, 2300), (-300, 2300)]), 0x1A2248, 0)
    g.shape(np.array([(300, 1060), (820, 1060), (1300, 2300), (-200, 2300)], float), 0x232C56, 0)
    g.line([(790, 1290), (790, 420), (760, 380), (640, 372)], 17, 0x0A0E20, 3)
    g.shape(lines([(560, 366), (660, 366), (680, 410), (540, 410)]), 0x0A0E20, 4)
    T.beam(c, 610, 400, 330, 890, 1330, 0xFFE0A0, 0.62)
    T.glow(c, 610, 1290, 330, 0xFFE0A0, 0.55, 0.22)
    T.glow(c, 610, 405, 130, 0xFFE8B8, 0.9)


# ------------------------------------------------------------------ the video
class Film(D.Film):
    SCRIPT = [
        ("rule", "In this town, everyone gets one text from their future self.", 0.50),
        ("night", "It comes at midnight, when you turn sixteen.", 0.42),
        ("once", "One text. And you can't reply.", 0.55),
        ("tom", "Tom's text said, wear the helmet.", 0.40),
        ("saved", "It saved his life.", 0.45),
        ("ana", "Ana's text said, buy the ticket. Now she's rich.", 0.60),
        ("ben", "But Ben never got one.", 0.60),
        ("gone", "A week later, he was gone.", 0.62),
        ("nofuture", "Because if you have no future, there's nobody to text you.", 0.85),
        ("maya", "Last night, Maya turned sixteen.", 0.45),
        ("hers", "And her text said, don't trust Mum.", 1.95),
        ("doors", "In the morning, every door was locked.", 0.42),
        ("nails", "And Mum was nailing the windows shut.", 0.50),
        ("smile", "She just smiled, and said, stay inside today.", 0.75),
        ("search", "So Maya searched Mum's room, and found her old phone.", 0.45),
        ("old", "It still had the text Mum got at sixteen.", 0.50),
        ("says", "It said, Maya dies on her sixteenth birthday. Don't let her out.", 0.90),
        ("saving", "Mum wasn't trapping her. She was saving her.", 0.85),
        ("wait", "But wait. If Maya dies today, she has no future.", 0.65),
        ("who", "So who sent her that text?", 0.95),
        ("two", "And nobody ever gets two.", 8.7),
    ]
    SCENES = [("rule", 0, "hook"), ("rule", 0, "phones_on"), ("night", -0.2, "midnight"), ("once", -0.2, "one_text"), ("tom", -0.2, "helmet"), ("saved", -0.2, "crash"), ("ana", -0.2, "ticket"),
              ("ben", -0.3, "waiting"), ("gone", -0.25, "faded"), ("nofuture", -0.25, "candles"), ("maya", -0.3, "birthday"), ("hers", -0.2, "her_text"), ("hers", 0, "doorway"),
              ("doors", -0.2, "locked"), ("nails", -0.2, "nailing"), ("smile", -0.2, "smile"), ("search", -0.25, "search"), ("search", 0, "found"), ("old", -0.2, "old_phone"), ("says", 0, "old_text"),
              ("saving", -0.3, "guard"), ("wait", -0.3, "no_future"), ("who", -0.25, "unknown"), ("two", -0.25, "nobody"), ("two", 0, "second"), ("two", 0, "gap"), ("two", 0, "lamp")]
    THUMB = ("hers:mum+1.6", "ONE TEXT", "Don't trust Mum.")

    def __init__(self):
        K.Maths.__init__(self)
        end = self.E["two"]
        self.buzz = end + 0.75                                    # the second text comes
        self.see = end + 5.55                                     # "I can see you."
        at = {"phones_on": self.at("rule", "one") - 0.12, "doorway": self.E["hers"] + 0.6, "found": self.at("search", "found") - 0.2, "second": self.buzz - 0.1, "gap": end + 2.65, "lamp": end + 3.9}
        begin = [at.get(f, a) for a, _, f in self.cuts]
        assert begin == sorted(begin)
        self.cuts = [(a, b, f) for a, b, (_, _, f) in zip(begin, begin[1:] + [self.dur], self.cuts)]
        self.black = self.dur - 0.70
        self.near = self.see + 1.45                               # and then it is much closer

    def lamp_glow(self, c, x, y, r=520, a=0.45):
        T.glow(c, x, y, r, BLUE, a * (0.95 + 0.05 * math.sin(self.now * 9)))

    # ---- the rule
    def hook(self, c, u, t):
        """A phone goes off in the dark, straight away."""
        with self.cam(c, 540, 860, lerp(1.0, 1.16, ease(t, 0, 2.4)), 3):
            place(c, "bedroom_blur", D.bedroom, 14, 0, 0, 1.2)
            shade(c, 0x05081C, 0.35)
            self.lamp_glow(c, 540, 820, 1000, 0.5)
            phone(c, self.now, 540, 790, 0.98, lerp(-7, -2, ease(t, 0, 1.2)), msgs=[("Hi. It's you.", t + 0.12), ("From the future.", t - 0.95)], buzz=max(math.exp(-t * 3), 0.9 * math.exp(-max(0, t - 0.95) * 5) * (t > 0.95)), foot=None, hand=T.LOOKS["maya"])

    WAVES = [3, 0, 9, 5, 1, 7, 10, 2, 6, 4, 8]

    def phones_on(self, c, u, t):
        """All over town, windows turn phone blue."""
        with self.cam(c, 540, 1000, lerp(1.45, 1.08, ease(t, 0, 2.2)), 2):
            place(c, "night_town", night_town)
            g = G(c, 0, 0)
            for k, (x, y) in enumerate(D.WINDOWS):
                q = t - 0.10 - 0.17 * self.WAVES[k]
                a, s = ease(q, 0, 0.08), 26 if y > 1150 else 20
                g.shape(lines([(x - s, y - s * 1.2), (x + s, y - s * 1.2), (x + s, y + s * 1.2), (x - s, y + s * 1.2)]), mix(0x0C1028, 0xA8E0FF, a), 5)
                g.line([(x, y - s), (x, y + s)], 4)
                g.line([(x - s, y), (x + s, y)], 4)
                if a:
                    T.glow(c, x, y, 130, BLUE, 0.7 * a)
                    rise = 90 * ease(q, 0, 0.5)
                    if q < 1.5:
                        bubble(c, x, y - 40 - rise, "1", 36, V.pop(q, 0, 0.25) * (1 - ease(q, 1.2, 0.3)), 0x3478F0)
            clock(g, 540, 985, 46, 12.0)

    def midnight(self, c, u, t):
        """The hands click on to twelve."""
        hit = self.at("night", "midnight") - self.cuts[2][0]
        h = 11.9 + (0.1 * ease(t, hit - 0.35, 0.35))
        with self.cam(c, 540, 985, lerp(3.3, 4.3, ease(u, 0, 1)), 1):
            place(c, "night_blur", night_town, 2)
            T.glow(c, 540, 985, 190, 0xFFE0A0, 0.7)
            clock(G(c, 0, 0), 540, 965, 104, h)
        q = self.since("night", "sixteen")
        if q > -0.05:
            k = V.pop(q, -0.05, 0.25)
            f = V.font("cap", max(1, 250 * k))
            for p in (V.pen(0x0A0716, 26), paint(0xFFC861)):
                c.drawString("16", 540 - f.measureText("16") / 2, 320, f, p)

    def one_text(self, c, u, t):
        r = ease(self.since("once", "can't"), 0, 0.15)
        with self.cam(c, 540, lerp(800, 1000, ease(self.since("once", "and"), -0.15, 0.5)), lerp(1.0, 1.35, ease(self.since("once", "and"), -0.15, 0.5)), 2):
            place(c, "bedroom_blur", D.bedroom, 14, 0, 0, 1.2)
            phone(c, self.now, 540, 800, 0.98, 2, msgs=[("...", t - 0.15)], footlit=r, buzz=0.5 * r * math.exp(-max(0, self.since("once", "reply")) * 8) * (self.since("once", "reply") > 0), hand=T.LOOKS["ana"])

    # ---- the others
    def helmet_hat(self, crack=0.0):
        def hat(g):
            g.shape(curve([(-146, -46), (-150, -130), (-96, -224), (0, -252), (96, -224), (150, -130), (146, -46), (0, -96)]), 0xD8344A, E, 0x9A2034, (-14, -8))
            for x in (-60, 0, 60):
                g.shape(curve([(x - 12, -196), (x, -222), (x + 12, -196), (x + 9, -132), (x - 9, -132)]), 0x3A1424, 4)
            if crack:
                g.line([(40, -246), (62, -206), (38, -176), (76, -140), (58, -96)], 9, INK)
            for sx in (-1, 1):
                g.line(curve([(sx * 128, -50), (sx * 112, 70), (sx * 30, 158)], False), 9, 0x22202E, 3)
        return hat

    def helmet(self, c, u, t):
        with self.cam(c, 540, 880, lerp(1.0, 1.08, u)):
            place(c, "road", road, 4)
            on = self.since("tom", "helmet")
            f = ease(on, -0.25, 0.22)
            self.who(c, "tom", 540, 860, 1.14, T.top(0x4A6A5A, 0x30483C), 0xFFE0CC, 0xFFC090, -1, 0.5, seed=1, hands=hold(), hat=self.helmet_hat() if f >= 1 else None, mood="smile" if on > 0 else "flat", gaze=(0, 0.1 if on > 0 else 0.8), worry=0.4)
            if 0 < f < 1:
                g = G(c, 0, 1)
                with g.at(540, lerp(420, 860, f), 1.16):
                    self.helmet_hat()(g)
            bubble(c, 560, 400, "Wear the helmet.", 66, V.pop(self.since("tom", "wear"), -0.1, 0.25), wide=700)

    def crash(self, c, u, t):
        """The bike is bent. The helmet is split. He isn't."""
        sh = 26 * math.exp(-t * 6)
        with self.cam(c, 540 + sh * math.sin(t * 60), 900 + sh * math.cos(t * 53), lerp(1.06, 1.14, u)):
            place(c, "road", road, 4)
            for x in (150, 400):                                  # headlights of the car that stopped
                T.glow(c, x, 1010, 300, 0xFFF3D0, 0.95)
                c.drawCircle(x, 1010, 32, paint(0xFFFDF0))
            self.who(c, "tom", 600, 880, 1.08, T.top(0x4A6A5A, 0x30483C), 0xE8D0D8, 0xFFE8C0, -1, 0.5, seed=1, tilt=0.10, hat=self.helmet_hat(1), mood="part", gaze=(-0.4, 0.5), worry=1.0)
            g = G(c, 0, 1)
            with g.at(290, 1250, 1.0, sx=1.0, sy=0.86, rot=0.3):  # a bent wheel, still turning
                q = oval(0, 0, 170, 170)
                q[:, 0] += 26 * np.sin(q[:, 1] / 50)
                for k in range(9):
                    a = k * PI / 9 + self.now * 3.2 * math.exp(-t * 0.5)
                    g.line([(-160 * math.cos(a), -160 * math.sin(a)), (160 * math.cos(a), 160 * math.sin(a))], 4, 0xB9C0D4)
                g.line(np.vstack([q, q[:1]]), 22, 0x22202E, 4)
                g.shape(oval(0, 0, 20, 20), 0x8B90A6, 5)
                g.line([(0, 0), (190, 90), (330, 40)], 20, 0x3E7A98, 5)

    def ticket(self, c, u, t):
        rich = self.since("ana", "now")
        with self.cam(c, 540, 880, lerp(1.0, 1.08, u)):
            place(c, "town_blur2", D.town, 12, 0, 60, 1.5)
            T.glow(c, 540, 800, 900, 0xFFD060, 0.6 * ease(rich, 0, 0.2))

            def hands(g, L):
                y = lerp(420, 370, ease(rich, 0, 0.2))
                g.line(curve([(-150, 400), (-216, 560), (-150, 660), (-40, y + 40)], False), 58, L["skin"], E)
                with g.at(24, y - 40, rot=0.10):
                    g.shape(lines([(-150, -74), (150, -74), (150, 74), (-150, 74)]), 0xFFE08A, E, 0xD8A84A, (-6, -8))
                    q = g.map([(0, -26), (0, 32)])
                    words(g.c, "LOTTO", q[0][0], q[0][1], 52, 0x8E2438, 6)
                    words(g.c, "7 21 30 42", q[1][0], q[1][1], 34, 0x3A2A52, 6, "txt")
                T.fist(g, -96, y + 14, L, 0.1, 0.8)
            self.who(c, "ana", 540, 850, 1.16, T.top(0xE0A84A, 0xB07E2E), 0xFFECD8, 0xFFD070, -1, 0.45, seed=2, hands=hands, mood="forced" if rich > 0 else "smile", worry=0.1, gaze=(0, 0.6 * (rich < 0)))
            bubble(c, 550, 400, "Buy the ticket.", 66, V.pop(self.since("ana", "buy"), -0.1, 0.25) * (1 - ease(rich, -0.1, 0.12)), wide=700)
            if rich > 0:
                r, g = np.random.default_rng(3), G(c, 0, 0)
                for k in range(46):                               # money
                    x0, sp, ph = r.uniform(0, W), r.uniform(700, 1200), r.uniform(0, 6)
                    y = -120 - r.uniform(0, 1500) + sp * rich * 1.5
                    with g.at(x0 + 50 * math.sin(self.now * 3 + ph), y, r.uniform(0.7, 1.15), sy=0.3 + 0.7 * abs(math.sin(self.now * 4 + ph)), rot=ph + 0.7 * math.sin(self.now * 2 + ph)):
                        g.shape(lines([(-62, -32), (62, -32), (62, 32), (-62, 32)]), 0x7FBE7A, 5, 0x4F8A54, (-4, -4))
                        g.shape(oval(0, 0, 17, 17), 0xD8F0C8, 3)

    def waiting(self, c, u, t):
        """Midnight goes past, and nothing comes."""
        late = self.since("ben", "never") > 0.1
        with self.cam(c, lerp(540, 580, u), 880, lerp(1.0, 1.1, u)):
            place(c, "bens_room", bens_room, 3)
            self.who(c, "ben", 640, 850, 1.16, T.top(0x4A5A7A, 0x323E58), 0x9FB4E4, BLUE, -1, 0.6, seed=3, hands=hold(), mood="sad" if late else "flat", gaze=(0, 0.75), worry=1.1, open_=0.9)
            self.lamp_glow(c, 650, 1280, 620, 0.42)
            bed_clock(c, 235, 1250, 1.02, "00:01" if late else "00:00")

    def faded(self, c, u, t):
        """The same friends, one of them less and less there."""
        q = ease(self.since("gone", "gone"), -0.30, 0.55)
        with self.cam(c, 540, 900, lerp(1.0, 1.10, u)):
            place(c, "town_blur", D.town, 7, 0, 150, 1.55)
            for k, (n, x, wear) in enumerate((("raj", 150, T.top(0x5A6A4A, 0x3A4A34)), ("jen", 930, T.top(0x4A6A8A, 0x304A66)))):
                self.who(c, n, x, 800, 0.78, wear, mix(0xE0A8A8, 0x7A7AB0, q), 0xFFA878, -1, 0.5, 2, 6, seed=k, mood="sad" if q > 0.5 else "smile", worry=0.3 + 0.7 * q, gaze=(0.8 * q * (1 if x < 540 else -1), 0.1))
            c.saveLayerAlpha(None, int(255 * (1 - q)))
            self.who(c, "ben", 540, 820, 1.12, T.top(0x4A5A7A, 0x323E58), 0xF2D2D0, 0xFFA066, -1, 0.5, seed=3, mood="flat", worry=0.9)
            c.restore()
            for k, (n, x, wear) in enumerate((("tom", 215, T.top(0x4A6A5A, 0x30483C)), ("ana", 875, T.top(0xE0A84A, 0xB07E2E)))):
                self.who(c, n, x, 940, 1.0, wear, mix(0xF2D2D0, 0x9A9AD0, q), 0xFFA066, -1, 0.5, 0, seed=k + 4, mood="sad" if q > 0.5 else "smile", worry=0.3 + 0.8 * q, gaze=(0.85 * q * (1 if x < 540 else -1), 0.1))
        shade(c, 0x0A0820, 0.35 * q)

    def candles(self, c, u, t):
        """His photo, candles, and a phone with nothing on it."""
        no = ease(self.since("nofuture", "nobody"), -0.15, 0.3)
        with self.cam(c, lerp(520, 590, no), lerp(820, 930, no), lerp(1.0, 1.2, no)):
            place(c, "night_blur9", night_town, 9, 0, 100, 1.3)
            g = G(c, 0, 1)
            g.shape(lines([(-300, 1180), (1400, 1180), (1400, 2300), (-300, 2300)]), 0x2A2A48, 7, 0x1A1A34, (0, -700))
            c.save()
            c.translate(350, 830)
            c.rotate(-4)
            c.drawRect(skia.Rect.MakeXYWH(-235, -310, 470, 620), paint(INK))
            c.drawRect(skia.Rect.MakeXYWH(-226, -301, 452, 602), paint(0xD8A850))
            c.clipRect(skia.Rect.MakeXYWH(-192, -266, 384, 532))
            c.drawPaint(paint(0x9FC4D8))
            k = G(c, 0, 1)
            T.person(k, "ben", 0, -20, 0.86, T.top(0x4A5A7A, 0x323E58), mood="smile", worry=0.2)
            c.drawPaint(paint(0x2A2A5A, 0, 0.30))
            c.restore()
            phone(c, self.now, 770, 1010, 0.46, 7, name="Ben", empty=1, clock="00:00", foot=None)
            for k, (x, h) in enumerate(((90, 130), (190, 90), (560, 110), (1000, 150), (480, 70))):
                y = 1330 + 24 * (k % 2)
                g.shape(lines([(x - 30, y - h), (x + 30, y - h), (x + 30, y), (x - 30, y)]), 0xE8DCC8, 6, 0xB9A896, (-10, 0))
                f = 5 * math.sin(self.now * 11 + k * 2)
                g.shape(curve([(x - 11, y - h - 16), (x + f, y - h - 60), (x + 11, y - h - 16), (x, y - h - 4)]), 0xFFC861, 0)
                T.glow(c, x, y - h - 24, 170 + 8 * f, 0xFFB050, 0.6)

    # ---- Maya
    def curly(self, c, x, y, s, wear=None, tint=0x9FB4E4, rim=BLUE, **k):
        self.who(c, "maya", x, y, s, wear or T.top(0xD8A03A, 0xA0702A), tint, rim, k.pop("side", -1), k.pop("dim", 0.6), seed=2.3, **k)

    def birthday(self, c, u, t):
        with self.cam(c, 540, 880, lerp(1.0, 1.09, u)):
            place(c, "bedroom3", D.bedroom, 4)
            g = G(c, 0, 1)
            g.line(curve([(-100, 150), (240, 260), (540, 280), (840, 260), (1180, 150)], False), 5, 0x0A0E20)
            for k, ch in enumerate("HAPPY 16"):
                if ch != " ":
                    x = 155 + 110 * k
                    y = 268 - 0.00042 * (x - 540) ** 2
                    g.shape(np.array([(x - 48, y - 6), (x + 48, y - 6), (x, y + 122)], float), (0xC9573F, 0x3E7A98, 0xD8A03A)[k % 3], 5)
                    words(c, ch, x, y + 34, 52, 0xFFF3DC)

            def hands(g, L):
                for sx in (-1, 1):
                    g.line(curve([(sx * 150, 420), (sx * 214, 580), (sx * 140, 660), (sx * 60, 500)], False), 58, L["skin"], E)
                cupcake(g, 0, 380, 1.1, self.now)
                T.fist(g, -58, 480, L, 0.2, 0.7)
                with g.at(58, 480, sx=-1):
                    T.fist(g, 0, 0, L, 0.2, 0.7)
            self.curly(c, 540, 830, 1.16, tint=0xE8C0B0, rim=0xFFC070, hands=hands, mood="smile", worry=0.3, gaze=(0, 0.4))
            T.glow(c, 540, 1200, 560, 0xFFB050, 0.5 + 0.05 * math.sin(self.now * 12))

    def her_text(self, c, u, t):
        d = self.since("hers", "don't")
        with self.cam(c, 540, lerp(820, 740, ease(d, 0, 0.7)), lerp(1.0, 1.22, ease(d, 0, 0.7)), 3):
            place(c, "bedroom_blur", D.bedroom, 14, 0, 0, 1.2)
            phone(c, self.now, 540, 800, 0.98, -3, msgs=[("Don't trust Mum.", d + 0.12)], foot=None, buzz=(d > -0.12) * math.exp(-max(0, d + 0.12) * 4), hand=T.LOOKS["maya"])

    def mum_shape(self, c, x, y, s, eyes=0.0):
        """Mum in a bright doorway, only an outline."""
        def draw(k):
            T.person(G(k, 0, 1), "mira", x, y, s, T.top(0x7A4A6A, 0x54304A), mood="smile", tilt=0.06)
        T.lit(c, draw, 0x120E22, 0xFFD090, 1, 6)

    def doorway(self, c, u, t):
        """She looks up. Somebody is standing behind her."""
        with self.cam(c, 540, 880, lerp(1.05, 1.16, u), 2):
            place(c, "bedroom3", D.bedroom, 4)
            c.drawRect(skia.Rect.MakeXYWH(60, 180, 410, 1320), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 180), (0, 1500)], [V.rgb(0xFFDCA0), V.rgb(0xC98850)])))
            G(c, 0, 1).line([(60, 1500), (60, 180), (470, 180), (470, 1500)], 14, 0x2A2D50, 4)
            self.mum_shape(c, 262, 560, 0.80)
            T.glow(c, 265, 700, 520, 0xFFD090, 0.35)
            self.curly(c, 720, 880, 1.22, hands=hold(), mood="part", worry=1.1, gaze=(lerp(0, -0.95, ease(t, 0.25, 0.12)), lerp(0.7, 0.0, ease(t, 0.25, 0.12))), turn=-0.3 * ease(t, 0.25, 0.2), open_=lerp(0.9, 1.15, ease(t, 0.25, 0.12)))
            self.lamp_glow(c, 730, 1330, 560, 0.4)

    # ---- the next day
    def locked(self, c, u, t):
        with self.cam(c, 540 + 5 * math.sin(self.now * 40) * (math.sin(self.now * 7) > 0.3), 860, lerp(1.0, 1.07, u)):
            place(c, "hall", hall)
            g = G(c, 0, 1)
            for k, y in enumerate((430, 700, 970)):
                q = t - 0.12 - 0.42 * k
                if q > 0:
                    with g.at(0, -140 * (1 - ease(q, 0, 0.12))):
                        chains(g, y, q)
            g.line(curve([(650, 850), (650, 820), (590, 818)], False), 20, 0xE9C46A, 5)
            self.curly(c, 845, 890, 1.04, tint=0xD8C8E0, rim=0x9FC0F0, mood="part", worry=1.1, gaze=(-0.9, 0.0), turn=-0.7, tilt=-0.05)

    def nailing(self, c, u, t):
        """A hit every half second, and one more board each time."""
        beat = (t + 0.28) / 0.56
        n, q = int(beat), beat % 1
        up = math.sin(PI * min(1, q / 0.75)) if q < 0.75 else 0
        shake = 9 * math.exp(-q * 9) if n else 0
        with self.cam(c, 540, 880 + shake, lerp(1.0, 1.08, u)):
            place(c, "window_in", window_in, 1.2)
            g = G(c, 0, 1)
            for k, (y, r) in enumerate(((300, 0.05), (860, -0.04), (480, -0.06), (680, 0.05))):
                if k <= n:
                    board(g, 670, y, 760, r, 112)

            def hands(g, L):
                a = lerp(0.95, -0.35, up)
                hx, hy = lerp(330, 250, up), lerp(60, -130, up)
                g.line(curve([(140, 360), (260, 330), (hx, hy)], False), 60, 0x7A4A6A, E)
                with g.at(hx, hy, rot=a):
                    hammer(g, 0, -10, 0.86, 0)
                T.fist(g, hx, hy, L, a, 0.8)
            self.who(c, "mira", 330, 860, 1.12, T.top(0x7A4A6A, 0x54304A), 0xD8CCE8, 0xBFDCFF, 1, 0.5, seed=1, hands=hands, mood="flat", worry=0.9, low=0.8, gaze=(0.85, -0.3), turn=0.6)

    def smile(self, c, u, t):
        """A very wide smile, with the hammer still in her hand."""
        s = self.since("smile", "smiled")
        with self.cam(c, 540, lerp(880, 800, ease(u, 0, 1)), lerp(1.0, 1.32, ease(u, 0, 1)), 1.5):
            place(c, "kitchen_shut", kitchen_shut, 4)
            shade(c, 0x0A0820, 0.35)

            def hands(g, L):
                g.line(curve([(150, 400), (220, 560), (190, 640), (150, 560)], False), 62, 0x7A4A6A, E)
                hammer(g, 150, 470, 0.9, 0.18)
                T.fist(g, 146, 520, L, 0.1, 0.8)
            self.who(c, "mira", 540, 830, 1.24, T.top(0x7A4A6A, 0x54304A, "apron"), 0xF0C8B8, 0xFF9A6A, -1, 0.6, seed=1, hands=hands, mood="forced" if s > 0.05 else "flat", worry=0.9, low=0.2, open_=1.1, gaze=(0, 0))

    def search(self, c, u, t):
        """A torch round Mum's room."""
        a = math.sin(t * 2.2)
        with self.cam(c, 540, 880, lerp(1.0, 1.08, u)):
            place(c, "mums_room", mums_room, 2)
            shade(c, 0x05081C, 0.35)

            def hands(g, L):
                g.line(curve([(-150, 410), (-214, 580), (-140, 660), (-60, 560)], False), 58, L["skin"], E)
                with g.at(-40, 520, rot=0.35 * a):
                    g.shape(lines([(-24, -30), (24, -30), (24, 90), (-24, 90)]), 0x3A3D50, E)
                    g.shape(lines([(-24, -30), (24, -30), (42, -84), (-42, -84)]), 0x55596E, E)
                    g.shape(oval(0, -86, 42, 13), 0xFFF6D8, 5)
                T.fist(g, -40, 550, L, 0, 0.8)
            self.curly(c, 500, 880, 1.14, tint=0xB0A8D8, rim=0xFFE8B8, hands=hands, mood="part", worry=1.0, gaze=(0.8 * a, -0.2), turn=0.5 * a)
            x, y = 460, 1380
            self.torch(c, x, y, 540 + 430 * a, 380, 170)

    def found(self, c, u, t):
        """A box at the back of the drawer. The screen still works."""
        with self.cam(c, 540, 900, lerp(1.0, 1.12, u)):
            place(c, "mums_room", mums_room, 5)
            shade(c, 0x05081C, 0.35)
            on = ease(t, 0.25, 0.15)
            self.curly(c, 540, 760, 1.08, tint=mix(0xA098C8, 0xD8F0B8, on), rim=mix(0xFFE8B8, 0xC8F08A, on), mood="part", worry=1.0, gaze=(0, 0.9), tilt=0.04)
            g = G(c, 0, 1)
            y = lerp(1190, 1080, ease(t, 0, 0.5))
            g.shape(lines([(150, 1190), (930, 1190), (990, 1290), (90, 1290)]), 0x2A1C22, 7)
            for x, r, col in ((250, -0.1, 0xE8DCC8), (820, 0.12, 0xD8C0A8)):       # old letters
                with g.at(x, 1220, rot=r):
                    g.shape(lines([(-90, -60), (90, -60), (90, 60), (-90, 60)]), col, 5)
            flip_phone(c, 540, y, 0.27, -5, ["1 saved", "message"], on)
            T.glow(c, 540, y - 60, 420, 0xC8F08A, 0.55 * on)
            L = T.LOOKS["maya"]
            for sx in (-1, 1):
                with g.at(540 + sx * 92, y + 96, 0.9, sx=-sx):
                    T.fist(g, 0, 0, L, 0.1, 0.85)
            g.shape(lines([(80, 1290), (1000, 1290), (1000, 2200), (80, 2200)]), 0x6E4A3E, 7, 0x4A3030, (0, -30))
            g.shape(lines([(130, 1340), (950, 1340), (950, 1600), (130, 1600)]), 0x5E3E36, 6)

    def old_phone(self, c, u, t):
        with self.cam(c, 540, lerp(840, 800, u), lerp(1.0, 1.1, u)):
            place(c, "mums_blur", mums_room, 14)
            shade(c, 0x05081C, 0.4)
            T.glow(c, 540, 560, 800, 0xC8F08A, 0.4)
            flip_phone(c, 540, 850, 0.98, -3, ["1 saved", "message", "", "Open?  " + ("<" if self.now * 2 % 1 < 0.5 else "")])

    LINES = [["Maya", "dies"], ["on", "her"], ["sixteenth"], ["birthday."], ["Don't", "let"], ["her", "out."]]

    def old_text(self, c, u, t):
        """The words come up as they are said."""
        out, seen = [], {}
        for ln in self.LINES:
            cur = []
            for w in ln:
                k = seen.get(K.bare(w), 0)
                seen[K.bare(w)] = k + 1
                if self.since("says", w, k) > -0.08:
                    cur.append(w)
            out.append(" ".join(cur))
        z = lerp(1.1, 1.36, ease(u, 0, 1))
        d = self.since("says", "dies")
        sh = 14 * math.exp(-d * 7) if d > 0 else 0
        with self.cam(c, 540 + sh * math.sin(t * 70), lerp(780, 640, ease(u, 0, 1)), z):
            place(c, "mums_blur", mums_room, 14)
            shade(c, 0x05081C, 0.4)
            T.glow(c, 540, 560, 800, 0xC8F08A, 0.4)
            flip_phone(c, 540, 850, 0.98, -3, out)

    def guard(self, c, u, t):
        """The same mum, the same locked door, but now we can see her face."""
        q = ease(self.since("saving", "she"), -0.2, 0.5)
        with self.cam(c, lerp(500, 560, q), lerp(880, 850, q), lerp(1.0, 1.25, q)):
            place(c, "hall", hall, 2.5)
            g = G(c, 0, 1)
            for y in (430, 700, 970):
                chains(g, y, 9)
            T.glow(c, 540, 700, 900, 0xFFC080, 0.4 * q)

            def hands(g, L):
                g.line(curve([(150, 400), (218, 560), (150, 650), (60, 440)], False), 62, 0x7A4A6A, E)
                with g.at(-6, 360, rot=-0.08):                    # a photo of Maya, held against her heart
                    g.shape(lines([(-110, -120), (110, -120), (110, 130), (-110, 130)]), 0xF1F1F6, E, 0xB4B6CC, (-6, -6))
                    g.shape(lines([(-92, -102), (92, -102), (92, 82), (-92, 82)]), 0x9FC4D8, 4)
                    with g.at(0, -6, 0.36):
                        T.hair_back(g, "maya")
                        T.head(g, "maya", mood="smile", worry=0.2)
                        T.hair_front(g, "maya")
                T.fist(g, 96, 430, L, 0.1, 0.8)
                if q > 0.3:                                       # a tear
                    f = (self.now * 0.55) % 1
                    with g.at(-52, 36 + 60 * f, 1.0):
                        g.shape(curve([(0, -16), (9, 4), (0, 13), (-9, 4)]), 0xCFE8FF, 3)
            self.who(c, "mira", 560, 830, 1.18, T.top(0x7A4A6A, 0x54304A), mix(0xA8A0D0, 0xFFE0C8, q), mix(0x9FC0F0, 0xFFC080, q), -1, 0.55, seed=1, hands=hands, mood="sad", worry=lerp(0.4, 1.3, q), low=0.6 * (1 - q), gaze=(0, lerp(0, 0.35, q)), open_=0.9)

    # ---- the problem
    def no_future(self, c, u, t):
        d = ease(self.since("wait", "no"), -0.1, 0.25)
        look = ease(self.since("wait", "if"), -0.1, 0.12)
        with self.cam(c, 540, 860, lerp(1.0, 1.35, ease(u, 0, 1))):
            place(c, "mums_room", mums_room, 6)
            shade(c, 0x04050F, 0.35 + 0.6 * d)
            c.saveLayerAlpha(None, int(255 * (1 - 0.72 * ease(self.since("wait", "future"), 0, 0.5))))
            self.curly(c, 540, 850, 1.24, tint=mix(0xD0C4E8, 0x8A9AD8, d), rim=mix(0xFFE8B8, 0x7F8BE0, d), mood="part", worry=1.15, gaze=(lerp(0.8, 0, look), lerp(-0.3, 0, look)), open_=1.15)
            c.restore()

    def unknown(self, c, u, t):
        """The name on the message stops pretending."""
        q = self.since("who", "who")
        n = "Future You" if q < 0.1 else "".join(ch if math.sin(k * 37 + int(self.now * 14) * 5.1) > (q - 0.1) * 1.8 - 1 else "?#%/"[(k + int(self.now * 14)) % 4] for k, ch in enumerate("Future You")) if q < 1.0 else "? ? ?"
        with self.cam(c, 540, lerp(800, 560, ease(u, 0, 1)), lerp(1.0, 1.45, ease(u, 0, 1)), 3):
            place(c, "mums_blur", mums_room, 14)
            shade(c, 0x05081C, 0.4)
            phone(c, self.now, 540, 800, 0.98, 2, name=n, msgs=[("Don't trust Mum.", 9)], clock="23:41", foot=None, buzz=0.25 * (0.1 < q < 1.0), hand=T.LOOKS["maya"], wall=(mix(0x1A2350, 0x4A1428, ease(q, 0.1, 0.8)), 0x0C1028))

    def window_boards(self, c):
        g = G(c, 0, 1)
        for y, r in ((300, 0.05), (860, -0.04), (480, -0.06), (680, 0.05)):
            board(g, 670, y, 760, r, 112)

    def nobody(self, c, u, t):
        with self.cam(c, 540, 870, lerp(1.0, 1.12, ease(u, 0, 1))):
            place(c, "window_in", window_in, 1.2)
            self.window_boards(c)
            shade(c, 0x05081C, 0.62)
            b = self.now > self.buzz - 0.3
            self.curly(c, 500, 860, 1.16, hands=hold(), mood="flat", worry=1.1, gaze=(0, 0.75 if b else 0.0))
            self.lamp_glow(c, 510, 1310, 600, 0.45)

    def second(self, c, u, t):
        q = self.now - self.buzz
        with self.cam(c, 540, lerp(820, 780, u), lerp(1.0, 1.2, ease(u, 0, 1)), 3):
            place(c, "mums_blur", mums_room, 14)
            shade(c, 0x05081C, 0.45)
            phone(c, self.now, 540, 800, 0.98, -2, name="? ? ?", msgs=[("Don't trust Mum.", 9), ("Come outside.", q)], clock="23:58", buzz=math.exp(-max(0, q) * 3.5), hand=T.LOOKS["maya"], wall=(0x4A1428, 0x0C1028))

    def gap(self, c, u, t):
        """Her eyes go to the window."""
        a = ease(t, 0.30, 0.13)
        with self.cam(c, 540, lerp(850, 830, u), lerp(1.45, 1.62, u), 2):
            place(c, "window_in", window_in, 3)
            self.window_boards(c)
            shade(c, 0x05081C, 0.66)
            self.curly(c, 520, 850, 1.16, mood="part", worry=1.25, open_=1.2, gaze=(0.95 * a, lerp(0.8, -0.1, a)), turn=0.5 * a)
            self.lamp_glow(c, 510, 1330, 560, 0.45)

    def lamp(self, c, u, t):
        """Between the boards: somebody under the street lamp, with her hair, and her face. Then right outside the glass."""
        q, close = self.now - self.see, self.now - self.near
        near = ease(t, 0.0, 1.5)
        with self.cam(c, lerp(560, 600, near), lerp(880, 860, near), lerp(1.0, 1.75, near), 1.5):
            place(c, "outside", outside)
            on = ease(q, -0.55, 0.1)                              # the phone lights up its face
            c.drawOval(skia.Rect.MakeXYWH(490, 1262, 240, 40), paint(0x05060F, 0, 0.6))

            def draw(k):
                g = G(k, 0, 1)
                T.person(g, "maya", 610, 830, 0.44, T.top(0xD8A03A, 0xA0702A), hands=lambda L: hold(x=0, y=430)(g, L), mood="forced" if on else "flat", worry=-0.2, open_=1.35, tilt=0.16, gaze=(0, 0))
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(0, 0, W, 1290))
            T.lit(c, draw, mix(0x0A0C1E, 0xB8D4F0, on), mix(0xFFE0A0, 0xCFF0FF, on), 1, 4)
            c.restore()
            T.glow(c, 612, 1000, 300, BLUE, 0.6 * on)
        if close > -0.16:                                         # the lamp goes out
            shade(c, 0x02030A, 1.0 if close < 0 else 0.8)
        if close >= 0:
            z = 2.05 + 0.25 * ease(close, 0, 0.8)
            T.lit(c, lambda k: T.person(G(k, self.now, 1), "maya", 540 + 5 * math.sin(self.now * 60), 850, z, T.top(0xD8A03A, 0xA0702A), mood="forced", worry=-0.35, open_=1.4, tilt=0.10, gaze=(0, 0)), 0x9FC0E4, 0xCFF0FF, 1, 12)
        g = G(c, 0, 1)                                            # we are looking out between two boards
        c.save()
        c.translate(0, 6 * math.sin(self.now * 1.4))
        T.lit(c, lambda k: [board(G(k, 0, 1), 540, 250, 1500, -0.05, 400), board(G(k, 0, 1), 540, 1560, 1500, 0.04, 420)], 0x4A4E7A)
        c.restore()
        if close < -0.16:
            bubble(c, 540, 1370, "I can see you.", 80, V.pop(q, 0, 0.22), wide=900, col=0x8E2438)
        if self.now >= self.black:
            shade(c, 0x000000, 1.0)

    def thumbnail(self, out):
        when, top, txt = self.THUMB
        s = skia.Surface(W * 2, H * 2)
        c = s.getCanvas()
        c.scale(2, 2)
        self.draw(c, self.when(when), False)
        K.headline(c, top, 300, 940, V.CREAM)
        bubble(c, 550, 1560, txt, 94, wide=1000, col=0x3478F0)
        s.makeImageSnapshot().save(out, skia.kJPEG)

    # ------------------------------------------------------------------ sound
    def sounds(self, m):
        SR, S, E_ = K.SR, self.S, self.E
        cut = {f: a for a, _, f in self.cuts}

        def buzz(t, g=0.30, n=2):                                 # a phone going off on a hard table, and a small chime
            t = m.film.when(t)
            for k in range(n):
                u = np.arange(int(0.16 * SR)) / SR
                s = np.tanh(2.5 * np.sin(2 * PI * 155 * u)) * (0.6 + 0.4 * np.sin(2 * PI * 31 * u)) * np.minimum(1, u / 0.01) * np.minimum(1, (0.16 - u) / 0.02)
                m.add(t + 0.22 * k, s, g * 0.55)
            m.add(t, m.tone(1046.5, 0.6, 7, (1, 0.2)), g * 0.4)
            m.add(t + 0.11, m.tone(1568, 0.8, 6, (1, 0.2)), g * 0.4)

        def bell(t, g=0.3, hz=196.0, secs=3.5):
            u = np.arange(int(secs * SR)) / SR
            s = sum(a * np.sin(2 * PI * hz * r * u + k) * np.exp(-u * d) for k, (r, a, d) in enumerate(((0.5, 0.5, 0.7), (1, 0.8, 0.9), (1.19, 0.6, 1.2), (1.5, 0.4, 1.5), (2, 0.6, 1.7), (2.74, 0.3, 2.6), (3.76, 0.2, 4), (5.2, 0.12, 7))))
            m.add(t, s / 2.4 * np.minimum(1, u / 0.002) * np.minimum(1, (secs - u) / 0.3), g)

        def pno(t, semi, g, secs=2.6):
            m.add(t, m.tone(220 * 2 ** (semi / 12), secs, 2.0, (1, 0.45, 0.2, 0.1, 0.05)), g, m.music)
        # a slow piano over low strings, in D minor; it holds its breath for Mum's text, and stops for good before the second one
        stop, bar, t, k = E_["who"] + 0.3, 2.4, 0.6, 0
        chords = ((-19, -7, -4, 0), (-23, -11, -4, 0), (-14, -2, 2, 5), (-12, -5, 0, 4))
        hush = (E_["hers"] - 0.4, S["doors"] - 0.1)
        while t < stop:
            ch, n = chords[k % 4], min(bar + 0.9, stop + 0.5 - t)
            u = np.arange(int(n * SR)) / SR
            pad = sum(np.sin(2 * PI * 110 * 2 ** (x / 12) * e * u + q) + 0.35 * np.sin(4 * PI * 110 * 2 ** (x / 12) * e * u) for q, x in enumerate(ch) for e in (0.997, 1.003))
            m.add(t, pad * np.minimum(1, u / 0.8) * np.minimum(1, (n - u) / 0.5), 0.017, m.music)
            pno(t, ch[0] + 12, 0.09)
            late = t > S["doors"]
            for q, x in enumerate((ch[1], ch[2], ch[3], ch[1] + 12, ch[3], ch[2] + 12, ch[3], ch[2]) if late else (ch[1], ch[3], ch[2] + 12, ch[3])):
                b = t + q * bar / (8 if late else 4)
                if q and b < stop:
                    pno(b, x + 12, 0.045, 1.8)
            if late:
                for q in range(2):
                    m.add(t + q * bar / 2, m.tone(55, 0.5, 9, (1, 0.3)), 0.20, m.music)
            t, k = t + bar, k + 1
        x = np.arange(len(m.music)) / SR
        m.music *= np.clip(np.maximum(hush[0] - x, x - hush[1]) / 0.08, 0.12, 1).astype(np.float32)

        buzz(0.0, 0.42)
        buzz(1.0, 0.25, 1)
        for q in range(11):
            m.add(cut["phones_on"] + 0.10 + 0.17 * q, m.tone(880 * 2 ** ([0, 3, 7, 10, 12][q % 5] / 12), 0.5, 9, (1, 0.2)), 0.05)
        for q in range(3):
            m.sfx(cut["midnight"] + 0.05 + 0.3 * q, "ui_toggle_1", 0.12)
        bell(self.at("night", "midnight"), 0.26)
        m.thud(self.at("night", "sixteen"), 0.3, 60)
        m.sfx(cut["one_text"] + 0.15, "ui_pop_1", 0.2)
        m.sfx(self.at("once", "can't"), "ui_error_1", 0.16)
        buzz(self.at("tom", "wear") - 0.1, 0.16, 1)
        m.sfx(self.at("tom", "helmet"), "hit_soft_light_1", 0.3)
        m.sfx(cut["crash"], "metal_heavy_1", 0.42)
        m.sfx(cut["crash"] + 0.05, "bodyfall_1", 0.3)
        for q in range(9):                                        # the wheel ticks as it slows
            m.add(cut["crash"] + 0.25 + 0.09 * q * (1 + 0.09 * q), m.tone(1900, 0.03, 60), 0.05)
        buzz(self.at("ana", "buy") - 0.1, 0.16, 1)
        m.jingle(self.at("ana", "now"), "good", 0.08)
        m.sfx(self.at("ana", "now"), "cloth_3", 0.15)
        for q in range(8):
            m.sfx(cut["waiting"] + 0.1 + 0.5 * q, "ui_toggle_2", 0.07) if cut["waiting"] + 0.5 * q < cut["faded"] else None
        m.add(self.at("gone", "gone") - 0.3, m.noise(0.9, 400, 3000), 0.09)
        m.thud(self.at("gone", "gone"), 0.32, 52)
        bell(S["nofuture"] - 0.1, 0.13, 147.0)
        m.add(S["maya"], m.tone(659.3, 1.2, 4, (1, 0, 0.3)), 0.04)
        m.add(S["maya"] + 0.35, m.tone(784, 1.2, 4, (1, 0, 0.3)), 0.04)
        buzz(self.at("hers", "don't") - 0.12, 0.34)
        m.sfx(cut["doorway"], "door_open_1", 0.28)
        m.thud(cut["doorway"] + 0.05, 0.45, 48)
        m.add(cut["doorway"], m.noise(1.1, 120, 500), 0.10)
        for q in range(3):
            m.sfx(cut["locked"] + 0.18 + 0.42 * q, "metal_%d" % (q + 1), 0.24)
        t = cut["nailing"] + 0.28
        while t < cut["smile"] - 0.05:
            m.sfx(t, "wood_knock_%d" % (int(t * 9) % 5), 0.42)
            m.sfx(t, "metal_2", 0.12)
            t += 0.56
        m.thud(self.at("smile", "smiled") + 0.05, 0.3, 46)
        for q in range(4):
            m.sfx(cut["search"] + 0.1 + 0.45 * q, "step_carpet_%d" % q, 0.16)
        m.sfx(cut["found"] - 0.05, "wood_knock_2", 0.22)
        m.add(cut["found"] + 0.25, m.tone(988, 0.12, 12, (1, 0.6)), 0.07)
        m.add(cut["found"] + 0.37, m.tone(1318.5, 0.3, 9, (1, 0.6)), 0.07)
        for sid, w, n in [("says", w, 0) for w in ("maya", "on", "sixteenth", "birthday", "don't", "let", "out")]:
            m.add(self.at(sid, w, n) - 0.08, m.tone(1480, 0.05, 40, (1, 0.6)), 0.06)
        m.thud(self.at("says", "dies"), 0.5, 46)
        bell(self.at("says", "dies"), 0.14, 147.0)
        m.whoosh(self.at("saving", "she") - 0.3, 0.08)
        m.thud(self.at("wait", "wait"), 0.3, 55)
        m.add(self.at("wait", "no") - 0.1, m.noise(1.0, 150, 700), 0.09)
        for q in range(5):
            m.sfx(self.at("who", "who") + 0.1 + 0.18 * q, "ui_glitch_%d" % (q % 4), 0.10)
        wind = m.noise(self.black - S["two"] + 1.5, 200, 700)     # only the wind is left
        m.add(S["two"] - 0.3, wind, 0.07)
        buzz(self.buzz, 0.50)
        t = self.buzz + 1.0
        while t < self.see - 0.7:
            m.heart(t, 0.40)
            t += 0.84
        m.add(self.see - 0.55, m.tone(311, 1.6, 1.2, (1, 0.8, 0.5, 0.3)) + m.tone(329.6, 1.6, 1.2, (1, 0.8, 0.5, 0.3)), 0.09)
        buzz(self.see, 0.50)
        m.riser(self.see + 0.1, self.near - 0.16, 0.14)
        m.scare(self.near, 0.34)
        m.thud(self.black, 0.6, 44)


if __name__ == "__main__":
    Film.main()
