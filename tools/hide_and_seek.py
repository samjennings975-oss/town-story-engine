"""Hide and Seek: a 2D horror story Short that loops. How to run it: see tools/short_kit.py.

Noah gets as far as ninety before tea. The thing in the wardrobe carries on from ninety-one. At the end Mum starts again
at one, and the video goes back to ninety-one, in the same rhythm: every number comes with a tap of four long fingers.

Clues for people who watch twice: we first see Noah counting from inside the wardrobe, its fingers are out before the
children are down the stairs, and Mum's slippers are on backwards in the last shot.

Voices: the lively man tells the story, slower and softer. Mia, Noah, the thing in the wardrobe (Noah's own voice, made
wrong) and Mum come from audio_tools/creepy_voices.py.
"""
import hashlib
import math
import os
import sys

import numpy as np
import skia

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio_tools")]
import dont_wave_back as D
import pendulum_video as V
import short_kit as K
from babysitting_rules import fingers, mia_back, torch, write
from dont_wave_back import BROWN, INK, PAJ, RED, SKIN, bend, box, cam, clamp, curve, fill, glow, light, limb, pen, poly, rect, shape
from pendulum_thumbnail import headline
from pendulum_video import MID, PI, H, W, ease, lerp, mix, rgb
from short_kit import SR

PALE, NAIL, DEEP = 0xB9B4A6, 0x5E584E, 0x020306                   # the thing in the wardrobe
MIA_SKIN, MIA_TOP = 0xD79A6C, 0x9C6BD6
WOOD, WOOD2 = 0x7A5236, 0x68442C
NIGHT, DAY = (0.36, 0.40, 0.62), (1.0, 0.90, 0.74)
SICK = 0xB6E08A                                                   # the colour of its words


def pic2(c, name, draw, k=1.6):
    """Like D.pic, but sharp when the camera goes close."""
    def big(q):
        q.scale(k, k)
        draw(q)
    img = D.pic(name, big, int(W * k), int(H * k))
    c.drawImageRect(img, rect(0, 0, W, H), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kNone))


# ------------------------------------------------------------------ the thing
def lit_up(col):
    """The thing is always a little easier to see than the room it is in."""
    k = sum(D.LIGHT) / 3
    return mix(col, 0xFFFFFF, 0.55) if k < 0.7 else col


def grip(c, x, y, s, out=1.0, lift=(0, 0, 0, 0), side=1, root=-26):
    """Four long fingers come round an edge at x, one under the other from y. out: how far. lift: how raised each is."""
    if out < 0.02:
        return
    pale = lit_up(PALE)
    c.save()
    c.translate(x, y)
    c.scale(s * side, s)
    for i in range(4):
        n, up, yy = (104, 122, 116, 92)[i] * out, lift[i], i * 37
        pts = [(root, yy + 6), (4, yy - 7), (n * 0.5, yy - 12 - 9 * up), (n - 7 * up, yy + 5 - 31 * up)]
        flat = [(0, yy + 8), (n * 0.5, yy + 4), (n + 5, yy + 18 + 10 * up)]
        c.drawPath(curve(flat), pen(0x000000, 19, 0.38))
        c.drawPath(curve(pts), pen(INK, 29))
        c.drawPath(curve(pts), pen(pale, 18))
        c.drawCircle(n * 0.46, yy - 10 - 8 * up, 11, fill(mix(pale, 0xFFFFFF, 0.14)))
        c.drawLine(n * 0.40, yy - 14 - 8 * up, n * 0.40, yy - 5 - 8 * up, pen(mix(pale, INK, 0.45), 2.5))
        ex, ey = pts[3]
        c.drawLine(ex - 1, ey, ex + 15, ey + 3 - 5 * up, pen(INK, 17))
        c.drawLine(ex, ey, ex + 14, ey + 3 - 5 * up, pen(NAIL, 9))
    c.restore()


def leg_front(c, x, y, s, toes, up=0.0, cloth=True, slipper=False, col=PALE):
    """A bare leg from the floor up, seen from in front. toes: they point at us. If not, we see the heel, but the knee
    still faces us when it walks this way."""
    c.save()
    c.translate(x, y - up)
    c.scale(s, s)
    c.drawLine(0, -2400, 0, -60, pen(INK, 74))
    c.drawLine(0, -2400, 0, -60, pen(col, 56))
    dark = mix(col, INK, 0.45)
    if slipper:
        pink = 0xE58BB0
        if toes:
            box(c, -58, -74, 116, 78, pink, 34, 9)
            c.drawCircle(0, -52, 26, fill(0xFFF0F5))
        else:                                                     # the open back of a slipper, with her heel in it
            box(c, -60, -52, 120, 56, 0xE58BB0, 26, 9)
            shape(c, curve([(-30, -96), (-46, -34), (-30, -8), (30, -8), (46, -34), (30, -96)]), col, 8)
            c.drawLine(-10, -190, -8, -86, pen(dark, 5))
            c.drawLine(10, -190, 8, -86, pen(dark, 5))
            c.drawRoundRect(rect(-47, -20, 94, 24), 10, 10, fill(pink))
            c.drawRoundRect(rect(-47, -20, 94, 24), 10, 10, pen(INK, 7))
    elif toes:
        p = skia.Path()
        p.moveTo(-28, -96)
        p.cubicTo(-36, -40, -74, -24, -70, 0)
        p.lineTo(70, 0)
        p.cubicTo(74, -24, 36, -40, 28, -96)
        shape(c, p, col, 9)
        for i in range(5):
            r = 18 - 2.4 * i
            tx = -52 + i * 26.5
            c.drawCircle(tx, -8, r + 5, fill(INK))
            c.drawCircle(tx, -8, r, fill(col))
            c.drawOval(rect(tx - r * 0.55, -8 - r * 0.3, r * 1.1, r), fill(NAIL))
        for k in (-14, 0, 14):
            c.drawLine(k * 0.6, -84, k * 2, -34, pen(dark, 4))
    else:
        shape(c, curve([(-30, -130), (-26, -90), (-50, -40), (-36, 0), (36, 0), (50, -40), (26, -90), (30, -130)]), col, 9)
        c.drawRect(rect(-24, -140, 48, 40), fill(col))
        for k in (-1, 1):                                         # the cord above the heel, and cracks in it
            c.drawPath(curve([(k * 13, -230), (k * 9, -120), (k * 17, -66)]), pen(dark, 5))
            c.drawCircle(k * 34, -112, 11, fill(mix(col, INK, 0.2)))
        for k in (-22, -8, 7, 21):
            c.drawLine(k, -4, k * 0.8, -20 - abs(k) * 0.3, pen(dark, 4))
    if cloth:
        c.drawCircle(0, -396, 34, fill(mix(col, 0xFFFFFF, 0.10)))  # the knee
        c.drawArc(rect(-32, -426, 64, 60), 20, 140, False, pen(dark, 6))
    c.restore()


def leg_side(c, x, y, s, up=0.0, lean=0.0):
    """Walking to the right, with the toes pointing left. (x, y) is under the ankle."""
    c.save()
    c.translate(x, y - up)
    c.scale(s, s)
    c.rotate(lean * 0.4)
    p = curve([(lean * 9 + 10, -960), (lean * 5 + 34, -470), (lean * 3 + 20, -380), (4, -170), (0, -64)])
    c.drawPath(p, pen(INK, 80))
    c.drawPath(p, pen(PALE, 60))
    kx = lean * 4 + 34
    c.drawOval(rect(kx, -470, 34, 78), fill(INK))                 # the knee goes forwards. The foot does not.
    c.drawOval(rect(kx - 8, -464, 34, 66), fill(mix(PALE, 0xFFFFFF, 0.1)))
    f = skia.Path()
    f.moveTo(30, -84)
    f.cubicTo(60, -40, 56, 0, 30, 0)
    f.lineTo(-158, 0)
    f.cubicTo(-182, -4, -176, -34, -150, -38)
    f.cubicTo(-90, -48, -52, -70, -32, -100)
    shape(c, f, PALE, 10)
    c.drawPath(curve([(26, -120), (0, -96), (-28, -112)]), pen(PALE, 26))
    c.drawCircle(4, -66, 12, fill(mix(PALE, INK, 0.25)))
    for i in range(4):
        c.drawCircle(-168 + i * 20, -14 - i * 2, 15, fill(INK))
        c.drawCircle(-168 + i * 20, -14 - i * 2, 10.5, fill(PALE))
        c.drawOval(rect(-179 + i * 20, -23 - i * 2, 11, 8), fill(NAIL))
    for k in (0, 1, 2):
        c.drawLine(44 - k * 3, -12 - k * 12, 30 - k * 3, -15 - k * 12, pen(mix(PALE, INK, 0.5), 4))
    c.restore()


# ------------------------------------------------------------------ people
def noah_back(c, x, y, s, t=0.0):
    """Noah from behind, face in his arms."""
    b = 2.5 * math.sin(t * 2.2)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for k in (-1, 1):
        box(c, k * 34 - 29, -112, 58, 96, 0x4A5A86)
        box(c, k * 34 - 34, -26, 70, 26, 0xE8E4D8, 9)
        limb(c, [(k * 70, -236 + b), (k * 124, -290 + b), (k * 62, -330 + b)], 42, PAJ, None)
    box(c, -72, -262 + b, 144, 166, PAJ, 18)
    c.translate(0, -258 + b)
    box(c, -76, -132, 152, 132, BROWN, 34)
    shape(c, poly([(-78, -70), (-88, -128), (-56, -160), (-30, -150), (0, -170), (26, -152), (64, -162), (84, -124), (78, -70)]), BROWN, 5)
    c.drawRect(rect(-66, -120, 132, 60), fill(BROWN))
    c.restore()


def mum(c, x, y, s, t=0.0, back=False, left=(10, 6), right=(10, 6), mouth=0.0, tilt=0.0, wrong=False, still=False):
    """Mum standing on (x, y), about 590 tall at s = 1. wrong: her slippers are on backwards."""
    b = 0 if still else 2.5 * math.sin(t * 2)
    skin, hair, dress = 0xE8B088, 0x7A3E2A, 0x3E8C86
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for k in (-1, 1):
        c.drawLine(k * 34, -190, k * 34, -22, pen(INK, 46))
        c.drawLine(k * 34, -190, k * 34, -22, pen(skin, 33))
        if back != wrong:
            box(c, k * 34 - 26, -26, 52, 28, 0xB5688A, 10, 7)
        else:
            box(c, k * 34 - 34, -42, 68, 44, 0xE58BB0, 20, 7)
            c.drawCircle(k * 34, -32, 14, fill(0xFFF0F5))
    for side, (p, q) in ((-1, left), (1, right)):
        if p < 60:
            limb(c, bend(side * 84, -366 + b, side, p, q, 92, 92), 42, dress, skin)
    shape(c, poly([(-78, -400 + b), (78, -400 + b), (92, -270 + b), (124, -128), (-124, -128), (-92, -270 + b)]), dress, 8)
    if back:
        c.drawLine(-88, -286 + b, 88, -286 + b, pen(0xF3E6D0, 15))
        for k in (-1, 1):
            c.drawPath(curve([(0, -286 + b), (k * 42, -316 + b), (k * 44, -270 + b), (0, -286 + b)]), pen(0xF3E6D0, 11))
            c.drawLine(0, -286 + b, k * 22, -216 + b, pen(0xF3E6D0, 11))
    else:
        shape(c, poly([(-52, -384 + b), (52, -384 + b), (64, -280 + b), (88, -150), (-88, -150), (-64, -280 + b)]), 0xF3E6D0, 5)
        c.drawRoundRect(rect(-36, -250, 72, 52), 8, 8, pen(0xC9A98A, 6))
    for side, (p, q) in ((-1, left), (1, right)):
        if p >= 60:
            limb(c, bend(side * 84, -366 + b, side, p, q, 92, 92), 42, dress, skin)
    c.translate(0, -404 + b)
    c.rotate(tilt)
    c.drawCircle(0, -168, 44, fill(INK))
    c.drawCircle(0, -168, 36, fill(hair))
    box(c, -88, -152, 176, 160, hair, 46)
    if back:
        c.drawPath(curve([(-50, -130), (-20, -80), (-44, -10)]), pen(mix(hair, INK, 0.4), 5))
        c.drawPath(curve([(50, -130), (20, -80), (44, -10)]), pen(mix(hair, INK, 0.4), 5))
    else:
        box(c, -70, -132, 140, 132, skin, 34)
        shape(c, poly([(-74, -84), (-76, -124), (-40, -148), (44, -148), (76, -124), (74, -84), (40, -112), (-30, -106)]), hair, 5)
        for k in (-1, 1):
            c.drawCircle(k * 30, -64, 9, fill(INK))
            c.drawLine(k * 42, -88, k * 18, -90, pen(mix(hair, INK, 0.3), 6))
        if mouth > 0.1:
            c.drawOval(rect(-17, -36 - 14 * mouth, 34, 12 + 26 * mouth), fill(INK))
            c.drawOval(rect(-12, -32 - 12 * mouth, 24, 6 + 22 * mouth), fill(0x8A2430))
        else:
            c.drawArc(rect(-24, -54, 48, 32), 25, 130, False, pen(INK, 6))
    c.restore()


# ------------------------------------------------------------------ places
def wardrobe(c, gap=0.0, out=0.0, lift=(0, 0, 0, 0), eye=0.0, look=0.0, hand_y=420):
    """430 wide and 970 tall, its top left corner at (0, 0). gap: how open the right door is."""
    box(c, 10, 940, 60, 44, WOOD2, 4, 8)
    box(c, 360, 940, 60, 44, WOOD2, 4, 8)
    box(c, 0, 0, 430, 950, WOOD, 6, 10)
    box(c, -18, -26, 466, 46, 0x8A6040, 8, 9)
    c.drawRect(rect(18, 34, 394, 880), fill(DEEP))
    if gap > 0.5:                                                 # empty hangers, and a hole where the back should be
        for i in range(3):
            hx = 262 + 46 * i
            c.drawPath(curve([(hx, 60), (hx + 6, 90), (hx - 28, 118), (hx + 34, 118), (hx + 6, 90)]), pen(0x2A2A34, 5))
    if eye > 0:
        ex = 215 + 90 * gap
        glow(c, ex, 252, 60, 0xDDE8C0, 0.25 * eye)
        c.save()
        c.clipRect(rect(217, 34, 180 * gap - 2, 880))
        c.drawOval(rect(ex - 20, 252 - 15 * eye, 40, 30 * eye), fill(0xE9ECD8))
        c.drawCircle(ex + 5 * look, 252, 5.5 * eye, fill(DEEP))
        c.restore()

    def door(x0, x1, g, knob):
        g *= 30
        a, b = (0, g) if knob == "l" else (g, 0)                  # the free edge comes towards us
        pts = [(x0, 34 - a), (x1, 34 - b), (x1, 914 + b), (x0, 914 + a)]
        shape(c, poly(pts), 0x8A5E3E, 8)
        w = x1 - x0
        for y0, y1 in ((0.05, 0.44), (0.52, 0.95)):
            q = [(x0 + w * u, lerp(lerp(34 - a, 34 - b, u), lerp(914 + a, 914 + b, u), v)) for u, v in ((0.16, y0), (0.84, y0), (0.84, y1), (0.16, y1))]
            shape(c, poly(q), 0x7A5236, 6)
            c.drawLine(q[0][0] + w * 0.06, q[0][1] + 14, q[3][0] + w * 0.06, q[3][1] - 14, pen(0x9A6E4A, 4))
        kx = lerp(x0, x1, 0.92 if knob == "l" else 0.08)
        c.drawCircle(kx, 474, 14, fill(INK))
        c.drawCircle(kx, 474, 9.5, fill(0xE0B34A))
    door(18, 215, 0, "l")
    x0 = 215 + 180 * gap
    door(x0, 412, gap, "r")
    grip(c, x0, hand_y, 0.86, out, lift)
    if out > 0:                                                   # the backs of the fingers are lost in the dark
        c.drawRect(rect(218, hand_y - 40, x0 - 221, 200), skia.Paint(Shader=skia.GradientShader.MakeLinear([(218, 0), (x0 - 3, 0)], [rgb(DEEP), rgb(DEEP, 0)])))


def bedroom_back(day):
    def go(c):
        with light(*(DAY if day else NIGHT)):
            D.down(c, -200, -200, 1500, 1540, 0x8FB4D8 if day else 0x7288B4, 0x7A9CC4 if day else 0x5A6C98)
            for i in range(14):
                c.drawLine(i * 96 - 60, -200, i * 96 - 60, 1310, pen(0x7FA3CA if day else 0x647AA6, 14))
            c.drawRect(rect(-200, 1300, 1500, 900), fill(0x9A7250))
            for i in range(-6, 16):
                c.drawLine(540 + (i - 4.5) * 120, 1312, 540 + (i - 4.5) * 270, 2100, pen(0x6E4E36, 6))
            c.drawRect(rect(-200, 1284, 1500, 30), fill(0xE8E4D8))
            c.drawLine(-200, 1314, 1300, 1314, pen(INK, 7))
            shape(c, curve([(330, 1420), (380, 1390), (700, 1380), (820, 1420), (860, 1500), (640, 1540), (400, 1530), (320, 1480), (330, 1420)]), 0xD98A9A, 8)
            box(c, 640, 330, 310, 380, 0xF0ECE0, 6, 10)
        sky = (0xBFE6FF, 0xFFE9B0) if day else (0x16264E, 0x3A5488)
        c.drawRect(rect(668, 358, 254, 324), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 358), (0, 682)], [rgb(sky[0]), rgb(sky[1])])))
        if not day:
            c.drawCircle(850, 440, 34, fill(0xEAF0FF))
            glow(c, 850, 440, 220, 0xBFD4FF, 0.5)
        with light(*(DAY if day else NIGHT)):
            c.drawLine(795, 358, 795, 682, pen(0xF0ECE0, 15))
            c.drawLine(668, 520, 922, 520, pen(0xF0ECE0, 15))
            for k, x in ((0, 610), (1, 900)):
                shape(c, poly([(x, 310), (x + 84, 310), (x + 84 - 26 * (k == 0), 740), (x + 26 * (k == 1), 740)]), 0xE9A23B, 7)
            box(c, 1000, 800, 70, 500, WOOD2, 12, 9)               # the head of the bed
            box(c, 545, 1000, 40, 300, WOOD2, 10, 9)
            c.drawRect(rect(570, 1170, 450, 128), fill(0x14121C))
            box(c, 566, 1100, 450, 74, 0x8A6040, 6, 8)
            box(c, 850, 990, 160, 90, 0xF4F2F0, 34, 8)
        if day:
            c.drawPath(poly([(668, 720), (922, 720), (760, 1560), (300, 1560)]), skia.Paint(Color=rgb(0xFFF0B0, 0.17), AntiAlias=True))
        else:
            c.drawPath(poly([(668, 720), (922, 720), (700, 1560), (300, 1560)]), skia.Paint(Color=rgb(0x9FC0FF, 0.10), AntiAlias=True))
    return go


def blanket(c, lump=0.0, top=930):
    """The blanket on the bed. lump: someone is sitting under it at x = 800, with it pulled up to y = top."""
    p = skia.Path()
    p.moveTo(556, 1226)
    p.lineTo(560, 1080)
    if lump > 0:
        y = lerp(1060, top, lump)
        p.cubicTo(600, 1050, 660, 1066, 700, y + 60)
        p.cubicTo(716, y, 740, y, 800, y)
        p.cubicTo(870, y, 890, y, 900, y + 70)
        p.cubicTo(916, 1060, 950, 1074, 990, 1080)
    else:
        p.cubicTo(640, 1044, 760, 1064, 850, 1050)
        p.quadTo(930, 1050, 990, 1084)
    p.lineTo(1000, 1196)
    p.quadTo(900, 1236, 800, 1210)
    p.quadTo(680, 1190, 556, 1226)
    p.close()
    shape(c, p, 0x4E8FA8, 9)
    for x in (640, 760, 880):
        c.drawPath(curve([(x, 1090), (x + 8, 1140), (x - 6, 1196)]), pen(0x3A7088, 6))
    for x, y in ((620, 1130), (706, 1160), (820, 1150), (930, 1130)):
        c.drawCircle(x, y, 9, fill(0xF2C94C))


def under_back(c):
    """Under the bed: floor, the dark at the back, the slats above."""
    D.down(c, -200, -200, 1500, 1120, 0x07090F, 0x0B0E18)
    with light(0.30, 0.33, 0.50):
        D.down(c, -200, 880, 1500, 1200, 0x4A3628, 0x9A7250)
        for i in range(-8, 18):
            c.drawLine(540 + (i - 4.5) * 70, 884, 540 + (i - 4.5) * 230, 2100, pen(0x3A281C, 6))
        for x, y, r in ((130, 1010, 34), (965, 960, 26), (880, 935, 16)):                      # dust
            c.drawOval(rect(x - r, y - r * 0.5, 2 * r, r), fill(0x8A8A96, 0.6))
        box(c, 86, 880, 120, 60, 0xC05A4A, 24, 7)                  # a lost sock
    with light(0.26, 0.28, 0.40):
        c.drawRect(rect(-200, -200, 1500, 560), fill(WOOD2))
        for i in range(5):
            c.drawRect(rect(-200, -160 + i * 110, 1500, 16), fill(0x2A1C14))


def fringe(c, y=360):
    with light(0.25, 0.32, 0.48):
        p = skia.Path()
        p.moveTo(-60, -200)
        p.lineTo(-60, y)
        for i in range(9):
            p.quadTo(0 + i * 140 - 10, y + 80 + 34 * math.sin(i * 2.3), 80 + i * 140, y + 10 + 18 * math.sin(i * 1.7))
        p.lineTo(1300, -200)
        p.close()
        shape(c, p, 0x4E8FA8, 11)
        for i in range(9):
            c.drawPath(curve([(40 + i * 130, y - 230), (54 + i * 130, y - 90), (36 + i * 130, y + 10)]), pen(0x3A7088, 8))


def pov_back(c):
    """The room, seen from under the bed."""
    with light(*NIGHT):
        D.down(c, -200, -200, 1500, 1260, 0x7288B4, 0x5A6C98)
        for i in range(14):
            c.drawLine(i * 96 - 60, -200, i * 96 - 60, 1060, pen(0x647AA6, 14))
        c.drawRect(rect(-200, 1050, 1500, 1100), fill(0x9A7250))
        for i in range(-10, 20):
            c.drawLine(540 + (i - 4.5) * 90, 1060, 540 + (i - 4.5) * 330, 2100, pen(0x6E4E36, 7))
        c.drawRect(rect(-200, 1030, 1500, 28), fill(0xE8E4D8))
        c.drawLine(-200, 1060, 1300, 1060, pen(INK, 7))
        box(c, 800, 200, 250, 862, 0xE8E4D8, 4, 9)
    with light(1, 0.84, 0.62):
        c.drawRect(rect(830, 230, 190, 830), fill(0xB98A5A))       # the landing light, through the open door
        c.drawRect(rect(830, 940, 190, 120), fill(0x8A6040))
    c.drawPath(poly([(830, 1062), (1020, 1062), (1080, 1500), (560, 1500)]), skia.Paint(Color=rgb(0xFFD08A, 0.17), AntiAlias=True))
    glow(c, 925, 760, 420, 0xFFC870, 0.28)


def stairs(day):
    def go(c):
        with light(*((1.0, 0.88, 0.7) if day else (0.34, 0.38, 0.58))):
            D.down(c, -200, -200, 1500, 2300, 0xD8C49A, 0xB79E78)
            for i in range(14):
                c.drawLine(i * 96 - 60, -200, i * 96 - 60, 1400, pen(0xCDB88C, 14))
            c.drawRect(rect(-200, 1370, 1500, 800), fill(0x9A7250))
            c.drawLine(-200, 1370, 1300, 1370, pen(INK, 8))
            box(c, 330, 90, 420, 500, 0x3A3040, 4, 9)
            for i in range(10):
                x, w, y = 330 - 16 * i, 420 + 32 * i, 560 + 80 * i
                c.drawRect(rect(x, y, w, 84), fill(0x8A6040))
                box(c, x - 6, y - 14, w + 12, 32, 0xB98A5A, 4, 7)
                box(c, x + w * 0.2, y - 16, w * 0.6, 100, 0xA8484A, 2, 5)
                c.drawLine(x + w * 0.2, y + 18, x + w * 0.8, y + 18, pen(0x7A2F33, 6))
            for k in (-1, 1):
                for i in range(6):
                    x, y = 540 + k * (232 + 30 * i), 640 + 146 * i
                    box(c, x - 9, y - 170, 18, 180, 0xF0ECE0, 4, 6)
                c.drawLine(540 + k * 214, 410, 540 + k * 396, 1200, pen(INK, 40))
                c.drawLine(540 + k * 214, 410, 540 + k * 396, 1200, pen(0x7A5236, 24))
                box(c, 540 + k * 400 - 28, 1130, 56, 260, 0x7A5236, 8, 9)
            for i, x in enumerate((90, 960)):
                box(c, x - 66, 420, 132, 160, 0xE0B34A, 4, 7)
                c.drawRect(rect(x - 48, 438, 96, 124), fill((0x7FA0B8, 0x9AB88A)[i]))
                c.drawCircle(x, 496, 24, fill(0xEDBE98))
                c.drawRoundRect(rect(x - 34, 522, 68, 40), 12, 12, fill((0xE9B73C, 0x9C6BD6)[i]))
        if not day:
            c.drawRect(rect(0, 0, W, 1000), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 380), (0, 900)], [rgb(DEEP, 0.96), rgb(DEEP, 0)])))
        else:
            glow(c, 540, 300, 900, 0xFFD890, 0.25)
    return go


def looking_down(c):
    """The top of the stairs, looking down at a lit doorway."""
    c.clear(rgb(0x05060B))
    with light(0.20, 0.23, 0.36):
        c.drawPath(poly([(-200, -200), (330, 420), (330, 900), (-200, 1900)]), fill(0xD8C49A))
        c.drawPath(poly([(1280, -200), (750, 420), (750, 900), (1280, 1900)]), fill(0xC4B088))
        c.drawPath(poly([(-200, -200), (330, 420), (750, 420), (1280, -200)]), fill(0x8A8078))
    with light(0.55, 0.45, 0.36):
        c.drawRect(rect(330, 420, 420, 480), fill(0xB79E78))
    with light(1, 0.86, 0.62):
        box(c, 412, 500, 256, 396, 0xE8E4D8, 3, 7)
        c.drawRect(rect(434, 522, 212, 374), fill(0xF0C880))
    with light(0.6, 0.5, 0.4):
        c.drawPath(poly([(330, 896), (750, 896), (790, 960), (290, 960)]), fill(0x9A7250))
    y, w, h = 950.0, 250.0, 22.0
    for i in range(9):
        k = 0.62 - 0.05 * i
        with light(k, k * 0.92, k * 0.95):
            c.drawPath(poly([(540 - w, y), (540 + w, y), (540 + w * 1.13, y + h * 1.7), (540 - w * 1.13, y + h * 1.7)]), fill(0xB98A5A))
            c.drawPath(poly([(540 - w * 0.55, y), (540 + w * 0.55, y), (540 + w * 0.62, y + h * 1.7), (540 - w * 0.62, y + h * 1.7)]), fill(0xA8484A))
            c.drawLine(540 - w * 1.13, y + h * 1.7, 540 + w * 1.13, y + h * 1.7, pen(INK, 5 + i * 1.5))
        y, w, h = y + h * 1.7, w * 1.13, h * 1.22
    c.drawPath(poly([(434, 896), (646, 896), (800, 1300), (280, 1300)]), skia.Paint(Color=rgb(0xFFD08A, 0.16), AntiAlias=True))
    glow(c, 540, 700, 480, 0xFFC870, 0.40)


def kitchen(night):
    def go(c):
        with light(*((0.92, 0.76, 0.56) if night else (1.0, 0.92, 0.78))):
            D.down(c, -200, -200, 1500, 1600, 0xF0E2BC, 0xDCC898)
            for i in range(14):
                for j in range(4):
                    c.drawRect(rect(i * 92 - 80, 690 + j * 76, 86, 70), fill(0xF6F0DC if (i + j) % 2 else 0xBFD8CC))
            c.drawRect(rect(-200, 1330, 1500, 900), fill(0xD8CDB8))
            for i in range(-6, 14):
                for j in range(6):
                    if (i + j) % 2:
                        c.drawPath(poly([(i * 130, 1330 + j * 80), (i * 130 + 130, 1330 + j * 80), (i * 130 + 118, 1410 + j * 80), (i * 130 - 12, 1410 + j * 80)]), fill(0x9A6A5A))
            c.drawLine(-200, 1330, 1300, 1330, pen(INK, 8))
            box(c, -40, 1020, 1180, 312, 0x7FA79A, 4, 9)
            box(c, -60, 980, 1220, 52, 0xF0ECE0, 6, 9)
            for x in (10, 220, 430, 640, 850):
                box(c, x, 1062, 186, 240, 0x92BBAE, 8, 6)
                c.drawCircle(x + 156, 1180, 11, fill(0xE0B34A))
            box(c, 330, 380, 420, 330, 0xF0ECE0, 6, 10)
            c.drawRect(rect(362, 412, 356, 266), fill(0x1A2A50 if night else 0xFFD9A0))
            c.drawLine(540, 412, 540, 678, pen(0xF0ECE0, 14))
            c.drawPath(curve([(600, 978), (600, 850), (560, 820), (520, 850), (520, 876)]), pen(INK, 30))
            c.drawPath(curve([(600, 978), (600, 850), (560, 820), (520, 850), (520, 876)]), pen(0xC6D2DA, 17))
            for i in range(4):                                    # plates in a rack
                box(c, 820 + i * 38, 880, 20, 100, 0xFFFFFF, 10, 6)
            box(c, 60, 860, 130, 122, 0xD9463E, 20, 8)
            c.drawPath(curve([(190, 890), (236, 900), (190, 950)]), pen(INK, 13))
        glow(c, 540, 300, 900, 0xFFD080, 0.25)
    return go


def tiles(c):
    with light(0.92, 0.76, 0.56):
        c.drawRect(rect(-200, -200, 1500, 2400), fill(0xD8CDB8))
        for i in range(-2, 9):
            for j in range(-2, 14):
                if (i + j) % 2:
                    c.drawRect(rect(i * 190 - 20, j * 190 - 60, 190, 190), fill(0x9A6A5A))
        for i in range(-2, 14):
            c.drawLine(-200, i * 190 - 60, 1300, i * 190 - 60, pen(0x6A5044, 6))
            c.drawLine(i * 190 - 20, -200, i * 190 - 20, 2200, pen(0x6A5044, 6))


def pillow_wall(c):
    """Behind Mia's face when she is in bed."""
    with light(*NIGHT):
        D.down(c, -200, -200, 1500, 2400, 0x7288B4, 0x4A5A86)
        box(c, 60, 640, 960, 900, WOOD2, 60, 12)
        for i in range(5):
            box(c, 130 + i * 168, 720, 120, 760, 0x573822, 20, 8)
        box(c, 130, 960, 820, 460, 0xD8DAE4, 120, 10)


def landing(c):
    """Mia's bedroom door, from inside, with the light on outside."""
    with light(*NIGHT):
        D.down(c, -200, -200, 1500, 1600, 0x7288B4, 0x5A6C98)
        for i in range(14):
            c.drawLine(i * 96 - 60, -200, i * 96 - 60, 1310, pen(0x647AA6, 14))
        c.drawRect(rect(-200, 1330, 1500, 900), fill(0x9A7250))
        for i in range(-8, 18):
            c.drawLine(540 + (i - 4.5) * 120, 1330, 540 + (i - 4.5) * 280, 2100, pen(0x6E4E36, 6))
        c.drawRect(rect(-200, 1304, 1500, 28), fill(0xE8E4D8))
        box(c, 270, 300, 540, 1034, 0xE8E4D8, 6, 10)
        box(c, 860, 520, 170, 210, 0xD9C9A0, 4, 7)
        shape(c, poly([(885, 690), (944, 580), (1005, 690)]), 0xD26A4F, 5)
    with light(1, 0.84, 0.62):
        c.drawRect(rect(312, 342, 456, 992), fill(0xC8995E))
        for i in range(5):
            c.drawLine(350 + i * 96, 342, 350 + i * 96, 1190, pen(0xB98A50, 12))
        c.drawPath(poly([(312, 1190), (768, 1190), (768, 1334), (312, 1334)]), fill(0x8A6040))
    glow(c, 540, 640, 640, 0xFFC870, 0.42)
    c.drawPath(poly([(312, 1334), (768, 1334), (980, 1900), (100, 1900)]), skia.Paint(Color=rgb(0xFFD08A, 0.20), AntiAlias=True))


# ------------------------------------------------------------------ the video
class Film(K.Horror):
    SCRIPT = [
        ("n91", "Ninety-one.", 0.55, "it"),
        ("n92", "Ninety-two.", 0.6, "it"),
        ("hour", "We stopped playing an hour ago.", 0.35),
        ("still", "Something is still counting.", 2.0),
        ("play", "Mia and her little brother Noah were playing hide and seek.", 0.3),
        ("count", "Noah was counting.", 1.95),
        ("tea", "Then Mum shouted that tea was ready, and they both ran downstairs.", 0.4),
        ("over", "Game over.", 1.7),
        ("bed", "But at bedtime, Mia heard Noah's voice in her wardrobe.", 0.6),
        ("n93", "Ninety-three.", 0.5, "it"),
        ("n94", "Ninety-four.", 0.6, "it"),
        ("go", "Noah, go to bed.", 0.7, "mia"),
        ("am", "I am in bed.", 1.7, "noah"),
        ("n95", "Ninety-five.", 0.6, "it"),
        ("grab", "Mia grabbed him, and they slid under the bed.", 0.7),
        ("n98", "Ninety-eight.", 0.5, "it"),
        ("n99", "Ninety-nine.", 3.0, "it"),
        ("ready", "Ready or not.", 0.9, "it"),
        ("open", "The wardrobe opened.", 0.55),
        ("feet", "Two bare feet stepped out.", 0.45),
        ("back", "They were on backwards.", 0.7),
        ("stop", "They stopped next to the bed.", 3.9),
        ("away", "Then they walked away.", 0.35),
        ("down", "Down the stairs.", 0.35),
        ("kitchen", "Into the kitchen, where Mum was.", 3.2),
        ("wait", "They waited.", 0.7),
        ("heard", "And then, at last, they heard her.", 0.6),
        ("kids", "Kids? You can come out now.", 0.8, "mum"),
        ("crawl", "Noah started to crawl out.", 0.3),
        ("pull", "Mia pulled him back.", 0.35),
        ("talk", "Because Mum was still talking.", 0.8),
        ("one", "One.", 0.8, "mum"),
        ("two", "Two.", 0.8, "mum"),
        ("three", "Three.", 1.0, "mum"),
    ]
    START = 0.35
    MUSIC = None
    MASTER = "volume=2.5dB,alimiter=limit=0.84:level=0"
    WHO = {"it": SICK, "mia": 0xD9B0FF, "noah": 0xFFD45E, "mum": 0xFFC2D8}
    SCENES = [("n91", 0, "hook")]
    BIG = {"n91": "91", "n92": "92", "n93": "93", "n94": "94", "n95": "95", "n98": "98", "n99": "99", "one": "1", "two": "2", "three": "3"}
    # recordings made in one go and cut up, so that they sound like one person counting
    TOGETHER = [("n91", "n92"), ("n93", "n94", "n95"), ("n98", "n99"), ("ready",), ("kids",), ("one", "two", "three"), ("go",), ("am",)]

    def __init__(self):
        super().__init__()
        S, E, at = self.S, self.E, self.at
        self.taps = [S[k] + 0.12 for k in ("n91", "n92", "n93", "n94", "n95", "n98", "n99")] + [S["still"] + 0.3, S["still"] + 1.3]
        self.title = E["still"] + 0.35
        self.noahs = [E["count"] + d for d in (0.47, 0.92, 1.37)]                 # 88, 89, 90
        self.creak = E["over"] + 0.25                             # the door opens a little, on its own
        self.dusk = E["over"] + 0.85
        self.turn = E["am"] + 0.45                                # Mia understands
        self.gone = E["n99"] + 1.75                               # the fingers go back in
        self.swing = S["open"] + 0.1
        self.steps = [S["feet"] + 0.35, S["feet"] + 1.15]
        self.walk = [S["back"] + 0.05 + 0.55 * i for i in range(4)]
        self.halt = [S["stop"] - 0.05, S["stop"] + 0.55]
        self.cover = E["stop"] + 0.45
        self.knock = [E["stop"] + 2.15 + 0.55 * i for i in range(3)]
        self.leave = [S["away"] + 0.1 + 0.5 * i for i in range(3)]
        self.stair = [S["down"] - 0.1 + 0.42 * i for i in range(4)]
        self.smash = E["kitchen"] + 1.15
        self.cut = E["three"] + 0.22
        self.dur = self.cut + 0.62
        shots = [
            (0, "hook"), (S["hour"] - 0.2, "in_bed"), (S["still"] - 0.1, "crack"), (self.title, "game"), (at("play", "were") - 0.05, "hides"), (S["count"] - 0.2, "inside"),
            (S["tea"] - 0.15, "tea"), (at("tea", "both") - 0.1, "run"), (S["over"] - 0.2, "left"),
            (S["bed"] - 0.15, "in_bed"), (at("bed", "voice") - 0.25, "listens"), (S["n93"] - 0.3, "crack"), (S["go"] - 0.2, "tells"), (S["am"] - 0.25, "doorway"), (self.turn, "tells"),
            (S["n95"] - 0.2, "eye"), (S["grab"] - 0.15, "grab"), (at("grab", "slid") - 0.2, "under"), (S["n98"] - 0.2, "pov"), (E["n99"] + 0.55, "under"), (self.gone - 0.35, "pov"),
            (S["ready"] - 0.15, "dark"), (S["open"] - 0.15, "pov"), (S["back"] - 0.15, "side"), (S["stop"] - 0.15, "pov"), (self.cover - 0.1, "under"), (self.knock[0] - 0.5, "pov"),
            (S["down"] - 0.2, "night_stairs"), (S["kitchen"] - 0.15, "sink"), (self.smash - 0.3, "plate"), (S["wait"] - 0.75, "under"), (S["kids"] - 0.2, "below"),
            (S["crawl"] - 0.25, "under"), (S["talk"] - 0.1, "knows"), (S["one"] - 0.15, "below"), (S["two"] - 0.15, "below"), (S["three"] - 0.15, "slippers"), (self.cut, "black")]
        begin = [a for a, _ in shots]
        if begin != sorted(begin):
            raise SystemExit("scenes out of order: %s" % [(round(a, 1), f) for a, f in shots])
        self.cuts = list(zip(begin, begin[1:] + [self.dur], [f for _, f in shots]))
        big = [(S[k] - 0.05, E[k]) for k in self.BIG]             # these are drawn as big numbers
        self.chunks = [q for q in self.chunks if not any(a <= q[0][1] <= b for a, b in big)]
        self.mouths = {}
        for sid, s in self.clips.items():
            env = np.sqrt(np.convolve(s ** 2, np.ones(1200) / 1200, "same"))[::200]
            self.mouths[sid] = env / env.max()

    def speak(self):
        """The narrator as always; everyone else in their own voice."""
        every = self.lines
        text = {q[0]: q[1] for q in every}
        who = {q[0]: q[3] for q in every}
        self.lines = [q for q in every if not q[3]]
        clips, words = super().speak()
        self.lines, self.deep = every, {}
        for ids in self.TOGETHER:
            say = " ".join(text[i] for i in ids)
            path = os.path.join(self.work, "voice", "%s-%s.npz" % (ids[0], hashlib.md5((say + who[ids[0]] + "4").encode()).hexdigest()[:10]))
            if not os.path.exists(path):
                import creepy_voices as C
                import hear
                import lively_man
                w = who[ids[0]]
                if w in ("mia", "noah"):
                    s = C.child(say, w)
                    pair = (s, np.zeros_like(s))
                else:
                    pair = C.wrong(say, 1.38) if w == "it" else C.mum(say, 1.45 if len(ids) == 3 else 1.12)
                cut = C.apart(pair[0], len(ids), pair[1:])
                tok = lively_man._load()[0].tokenizer
                keep = {}
                for i, (s, low) in zip(ids, cut):
                    keep.update({i: s, i + "_low": low, i + "_ph": [len(tok.phonemize(x.strip(",.?!"), "en-us")) for x in text[i].split()]})
                hear.check([(i, keep[i], V.SR, text[i]) for i in ids])
                np.savez(path, **keep)
            z = np.load(path)
            for i in ids:
                clips[i], self.deep[i], self.tails[i] = z[i], z[i + "_low"], 0
                ws = text[i].split()
                words[i] = [(w, a, b) for w, (_, a, b) in zip(ws, V.word_times([w.replace("?", ",").replace(".", ",") for w in ws], z[i + "_ph"], z[i]))]
        return clips, words

    # ---- small helpers
    def talking(self, sid):
        q = int((self.now - self.S[sid]) * 120)
        return float(self.mouths[sid][q]) if 0 <= q < len(self.mouths[sid]) else 0.0

    def lift(self, n, still=False):
        """How raised each finger is: they drum once with every number."""
        out = []
        for i in range(4):
            k = 0.0
            for a in self.taps:
                q = n - (a + 0.085 * i)
                if -0.26 < q < 0:
                    k = max(k, math.sin(PI * (q + 0.26) / 0.26) ** 0.8)
            out.append(k)
        return out

    def after(self, c, t):
        D.Film.finish(self, c, t)
        n = self.now
        for sid, w in self.BIG.items():
            a = self.S[sid] - 0.02
            if a <= n < min(self.E[sid] + 0.42, self.cut):
                self.number(c, w, n - a, SICK if sid[0] == "n" else 0xFFC2D8 if sid != "three" else RED)
        if self.noahs[0] <= n < self.S["tea"] - 0.15:
            i = sum(n >= a for a in self.noahs) - 1
            self.number(c, str(88 + i), n - self.noahs[i], 0xFFF6DF, 0)
        if self.title <= n < self.S["play"] - 0.1:
            k = V.pop(n, self.title + 0.05, 0.25)
            c.save()
            c.translate(MID, 760)
            c.scale(k, k)
            for w, y in (("ONE HOUR", 0), ("EARLIER", 150)):
                f = V.font("cap", 158)
                x = -f.measureText(w) / 2
                c.drawString(w, x, y, f, V.pen(0x020308, 34))
                c.drawString(w, x, y, f, V.fill(0xFFF6DF))
            c.restore()

    def number(self, c, w, q, col, shake=1.0):
        s = 1 + 0.5 * math.exp(-q * 16)
        c.save()
        c.translate(MID + 4 * shake * math.sin(q * 57), V.CAPY + 60 + 4 * shake * math.cos(q * 47))
        c.scale(s, s)
        c.rotate(-3)
        import babysitting_rules as B
        f = B.hand("shaky", 380)
        x = -f.measureText(w) / 2
        for colr, wd in ((0x020308, 44), (col, 9)):
            p = skia.Paint(Color=rgb(colr), AntiAlias=True, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=wd, StrokeJoin=skia.Paint.kRound_Join)
            if shake:
                p.setPathEffect(skia.DiscretePathEffect.Make(16, 2.2, int(q * 12)))
            c.drawString(w, x, 70, f, p)
        c.restore()

    def caption(self, c, t):
        who = [q[3] for q in self.lines if self.S[q[0]] - 0.05 <= t < self.E[q[0]] + 0.45 and q[3]]
        self.NOW = self.WHO[who[0]] if who else type(self).NOW
        super().caption(c, t)

    # ---------------------------------------------------------- the bedroom
    def bedroom(self, c, day, gap, out, eye=0.0, people=None, lump=0.0, top=930, look=0.0, behind=None):
        pic2(c, "bedroom%d" % day, bedroom_back(day))
        if behind:
            behind()
        with light(*(DAY if day else NIGHT)):
            c.save()
            c.translate(80, 330)
            wardrobe(c, gap, out, self.lift(self.now), eye, look)
            c.restore()
        if people:
            people()
        with light(*(DAY if day else [k * 1.15 for k in NIGHT])):
            blanket(c, lump, top)

    def hook(self, c, u, t):
        """The first thing anyone sees: a dark wardrobe, open a crack, and four fingers tapping."""
        n = self.now
        z = lerp(2.55, 2.95, u)
        with cam(c, 372, 800, z, n):
            self.bedroom(c, 0, 0.17, 1)
            glow(c, 330, 790, 300, 0xA8C4FF, 0.26)
        torch(c, 560, 830, 1050, 0.6, 1, 0, 1.0)

    def crack(self, c, u, t):
        n = self.now
        first = n < self.S["play"]
        z = (3.1 if first else 2.8) + 0.3 * u
        with cam(c, 380, 800 if first else 780, z, n):
            self.bedroom(c, 0, 0.17 + (0 if first else 0.03), 1)
            glow(c, 330, 790, 260, 0xA8C4FF, 0.20)
        torch(c, 540, 830, 1000, 0.62, 1, 0, 1.0)

    def eye(self, c, u, t):
        """Ninety-five: the door is open further, and it is looking at them."""
        n = self.now
        with cam(c, 390, lerp(730, 700, u), 2.35 + 0.2 * u, n):
            self.bedroom(c, 0, 0.26 + 0.05 * u, 1, ease(t, 0.55, 0.12), look=1 if t > 0.9 else 0)
            glow(c, 330, 760, 260, 0xA8C4FF, 0.18)
        torch(c, 540, 830, 1000, 0.62, 1, 0, 1.0)

    def in_bed(self, c, u, t):
        n = self.now
        later = n > self.S["play"]                                # bedtime, before she hears it
        asleep = later and n < self.at("bed", "mia")

        def mia():
            with light(0.42, 0.44, 0.62):
                D.kid(c, 800, 1128, 0.92, "mia", t=n, legs=False, mood="closed" if asleep else "shock", look=0 if asleep else -1, tilt=-4 if asleep else -2, wide=0.8, up=0)
        with cam(c, lerp(545, 520, u), lerp(860, 850, u), 1.04 + 0.06 * u, n):
            self.bedroom(c, 0, 0.10 if later else 0.17, 0.75 if later else 1, people=mia, lump=1, top=900 if not asleep else 920)
            if not asleep:                                        # she holds the blanket up to her chin
                with light(0.42, 0.44, 0.62):
                    for k in (-1, 1):
                        c.drawCircle(800 + k * 46, 908, 19, fill(INK))
                        c.drawCircle(800 + k * 46, 908, 14, fill(MIA_SKIN))
        torch(c, 540, 860, 1150, 0.4, 1, 0)

    def mia_face(self, c, t, **q):
        n = self.now
        z = q.pop("z", 1.1)
        with cam(c, 540, 900, z, n):
            pic2(c, "pillow", pillow_wall, 1.2)
            with light(0.62, 0.62, 0.80):
                D.kid(c, 540, 1800, 2.6, "mia", t=n, legs=False, **q)
                p = curve([(-60, 1420), (120, 1330), (300, 1300), (540, 1320), (780, 1300), (960, 1330), (1140, 1420), (1140, 2100), (-60, 2100)])
                p.close()
                with light(0.42, 0.48, 0.68):
                    shape(c, p, 0x4E8FA8, 13)
                    for x in (200, 420, 690, 900):
                        c.drawPath(curve([(x, 1350), (x + 14, 1480), (x - 10, 1700)]), pen(0x3A7088, 9))
        torch(c, 540, 900, 1150, 0.4, 1, 0)

    def listens(self, c, u, t):
        self.mia_face(c, t, z=1.08 + 0.08 * u, mood="ok" if t < 0.5 else "sad", look=lerp(0.1, -1, ease(t, 0.35, 0.25)), up=-0.1, tilt=lerp(0, -7, ease(t, 0.35, 0.3)))

    def tells(self, c, u, t):
        """She tells him off. Then she hears where he is."""
        n = self.now
        if n < self.S["am"]:
            self.mia_face(c, t, z=1.10, mood="ok", mouth=self.talking("go"), look=-0.85, tilt=-3)
        else:                                                     # her eyes go back to the wardrobe
            k = ease(t, 0.35, 0.55)
            self.mia_face(c, t, z=1.12 + 0.14 * t, mood="shock", look=lerp(0.95, -1, k), wide=lerp(1.15, 0.5, k), pale=0.55 * k)

    # ---------------------------------------------------------- one hour earlier
    def game(self, c, u, t, near=False):
        n = self.now
        k = ease(n, self.S["play"] - 0.2, 0.3)
        x = lerp(560, 760, clamp((n - self.S["play"]) / 1.9))
        hide = ease(n, self.at("play", "hide") - 0.25, 0.4) if near else 0
        hop = abs(math.sin(n * 9)) * 16 * (0 < (n - self.S["play"]) < 1.9)

        def mia():
            if hide >= 0.999:
                return
            c.save()
            if hide > 0:
                c.clipRect(rect(0, 0, W, 1098))
            with light(*DAY):
                D.kid(c, x + 40 * hide, 1318 - hop + 330 * hide, 0.95, "mia", (30, 60 + 20 * math.sin(n * 9)), (30, 60 - 20 * math.sin(n * 9)), n, mood="smile", look=0.9 if not hide else -0.8, up=0.1 * k)
            c.restore()

        def noah():
            with light(*DAY):
                noah_back(c, 292, 1372, 0.98, n)
        cx, cz = (lerp(500, 720, ease(u, 0.0, 0.5)), 1.32) if near else (540, 1.03 + 0.03 * t)
        with cam(c, cx, 930, cz, n):
            self.bedroom(c, 1, 0.03, 0, behind=mia)
            noah()
            if near and hide > 0.9:                               # the top of her head, and two eyes
                with light(*DAY):
                    peek = 60 * ease(n, self.at("play", "hide") + 0.45, 0.3)
                    c.save()
                    c.clipRect(rect(585, 700, 420, 358))
                    D.head(c, 740, 1150 - peek, 0.95, "mia", look=-0.8, up=-0.2, mood="smile", t=n)
                    c.restore()

    def hides(self, c, u, t):
        self.game(c, u, t, True)

    def inside(self, c, u, t):
        """Noah counting, seen from inside the wardrobe."""
        n = self.now
        with cam(c, 540, 860, 1.05 + 0.09 * u, n * 0.7):
            pic2(c, "bedroom1", bedroom_back(1))
            with light(*DAY):
                c.save()
                c.translate(-60, 0)
                blanket(c)
                c.restore()
                D.kid(c, 545, 1700, 2.15, "noah", (-20, 200), (-20, 200), n, legs=False, mood="closed", mouth=0.55 * max(0, math.sin((n - self.noahs[0]) * 11)) if n > self.noahs[0] else 0, tilt=2 * math.sin(n * 2))
                b = 5 * math.sin(n * 2.2)
                for k in (-1, 1):                                  # his hands over his eyes
                    limb(c, [(545 + k * 165, 1215), (545 + k * 238, 1120), (545 + k * 120, 1000 + b)], 88, PAJ, None, 11)
                    fingers(c, 545 + k * 128, 1000 + b, 0.98, -k * 72, 4, SKIN, 58, 32, 0, 9)
            dark = 0x0A0608
            for k in (-1, 1):                                      # the two doors, black against the light
                x = 540 + k * 300
                c.drawRect(rect(x if k > 0 else x - 900, -200, 900, 2400), fill(dark))
                c.drawLine(x, -200, x, 2200, pen(0xE0A060, 6))
                glow(c, x, 860, 120, 0xFFC880, 0.18, 6)
            k = ease(t, 0.9, 0.5)                                  # and we are not alone in here
            with light(0.20, 0.18, 0.20):
                grip(c, 240, 620, 1.4, 0.75 * k, self.fiddle(n), root=-90)

    def fiddle(self, n):
        return [0.8 * max(0, math.sin((n - self.noahs[0]) * 11.4 - i * 0.9)) ** 3 for i in range(4)]

    def tea(self, c, u, t):
        n = self.now
        shout = self.at("tea", "shouted") - 0.1
        m = abs(math.sin((n - shout) * 9)) * (shout < n < shout + 1.5)
        with cam(c, 540, 930, 1.08 + 0.05 * u, n):
            pic2(c, "kitchen0", kitchen(False), 1.2)
            with light(1.0, 0.92, 0.78):
                mum(c, 480, 1440, 1.32, n, left=(10, 6), right=(70, 222), mouth=m, tilt=-5 * (m > 0.05))
                box(c, 610, 1190, 560, 40, 0xB98A5A, 8, 9)          # the table, and tea
                box(c, 700, 1230, 40, 280, 0x8A6040, 4, 8)
                for x, col in ((740, 0xD9463E), (930, 0xF2C94C)):
                    box(c, x - 84, 1166, 168, 28, 0xFFFFFF, 14, 7)
                    shape(c, curve([(x - 58, 1166), (x - 40, 1120), (x, 1106), (x + 42, 1122), (x + 58, 1166)]), col, 7)
                    for i in range(2):
                        q = (n * 0.7 + i * 0.5) % 1
                        c.drawPath(curve([(x - 18 + 36 * i, 1090 - 90 * q), (x - 6 + 36 * i, 1060 - 90 * q), (x - 24 + 36 * i, 1030 - 90 * q)]), pen(0xFFFFFF, 9, 0.6 * (1 - q)))
                if m > 0.02:
                    for i in range(3):
                        a = math.radians(-60 + 28 * i)
                        r = 190 + 40 * m
                        c.drawLine(480 + r * math.sin(a) - 40, 800 - r * math.cos(a), 480 + (r + 70) * math.sin(a) - 40, 800 - (r + 70) * math.cos(a), pen(0xD9463E, 13))

    def run(self, c, u, t):
        n = self.now
        with cam(c, 540, 860, 1.04 + 0.04 * u, n, 2.5):
            pic2(c, "stairs1", stairs(1), 1.2)
            with light(1.0, 0.9, 0.74):
                for who, d, dx in (("noah", 0.30, 62), ("mia", 0.0, -62)):
                    k = clamp((t - 0.05 + (0.3 - d) * 0.6) / 1.5) ** 1.3
                    s = lerp(0.62, 1.62, k)
                    y = lerp(640, 1560, k)
                    hop = abs(math.sin(n * 13 + d * 9)) * 34 * s
                    a = 40 * math.sin(n * 13 + d * 9)
                    D.kid(c, 540 + dx * s * 1.6, y - hop, s, who, (62, 120 + a), (62, 120 - a) if who == "noah" else (34, 60 - a), n, mood="smile", mouth=0.7)

    def left(self, c, u, t):
        """The warm room, empty. Then the light goes, and the door opens on its own."""
        n = self.now
        k = ease(n, self.dusk, 0.8)
        gap = 0.03 + 0.12 * ease(n, self.creak, 1.2)
        out = ease(n, self.dusk + 0.25, 0.5)
        with cam(c, lerp(540, 400, ease(u, 0.3, 0.7)), lerp(900, 830, ease(u, 0.3, 0.7)), lerp(1.04, 1.5, ease(u, 0.25, 0.75)), n):
            self.bedroom(c, 1, gap, out)
            if k > 0:
                c.saveLayerAlpha(None, int(255 * k))
                self.bedroom(c, 0, gap, out)
                c.restore()

    # ---------------------------------------------------------- I am in bed
    def doorway(self, c, u, t, noah=True):
        n = self.now
        with cam(c, 540, 880, 1.05 + 0.10 * u, n):
            pic2(c, "landing", landing, 1.2)
            if noah:
                with light(0.86, 0.74, 0.62):
                    shape(c, curve([(640, 1130), (700, 1120), (716, 1250), (760, 1400), (690, 1430), (612, 1410), (628, 1250), (640, 1130)]), 0x4E8FA8, 9)
                    c.drawPath(curve([(662, 1180), (676, 1290), (668, 1390)]), pen(0x3A7088, 7))
                    D.kid(c, 545, 1390, 1.62, "noah", (8, 4), (20, 14), n * 0.7, mood="sad", mouth=self.talking("am"), look=0, up=-0.1, tilt=4)

    def grab(self, c, u, t):
        n = self.now
        go = ease(n, self.at("grab", "grabbed") + 0.12, 0.16)
        off = ease(n, self.at("grab", "him") + 0.10, 0.32)
        inn = ease(t, 0.0, 0.30)
        with cam(c, 540, 880, 1.10, n, 6 * go * (1 - off)):
            pic2(c, "landing", landing, 1.2)
            x = -900 * off
            with light(0.80, 0.72, 0.68):
                D.kid(c, 600 - 60 * go + x, 1400 - 20 * go, 1.55, "noah", (62, 100) if go > 0.5 else (8, 4), (70, 130) if go > 0.5 else (12, 6), n, mood="shock", look=-0.9 * go, tilt=9 * go, wide=0.8)
                D.kid(c, lerp(-260, 285, inn) + x, 1440 - 24 * abs(math.sin(t * 14)) * (inn < 1), 1.62, "mia", (30, 40), (76, lerp(60, 92, go)), n, mood="shock", look=0.9 * (1 - off), tilt=-6 * go, wide=0.8)
            if off > 0.05:                                         # gone
                for i in range(7):
                    y = 760 + i * 95
                    c.drawLine(200 - 60 * i % 170, y, lerp(200, 760, off) + 40 * (i % 3), y, pen(0xCFE0FF, 7, 0.55 * (1 - off * 0.6)))

    # ---------------------------------------------------------- under the bed
    def kids_under(self, c, n, slide=0.0, cover=0.0, noah=None, mia=None, crawl=0.0, yank=0.0):
        noah, mia = noah or {}, mia or {}
        fwd = crawl * (1 - yank)
        nx, ny, ns = lerp(742, 790, fwd) + slide * 900 - 40 * yank, lerp(1192, 1290, fwd), lerp(1.62, 2.0, fwd)
        mx, my, ms = 352 + slide * 1300, 1200, 1.80
        with light(0.62, 0.66, 0.86):
            box(c, nx - 150, ny - 80, 330, 170, mix(PAJ, 0, 0.2), 70, 11)
            for k in (-1, 1):
                w = 34 * math.sin(n * 9) * (0 < crawl < 1)
                limb(c, [(nx + k * 130, ny + 20), (nx + k * 168, ny + 100), (nx + k * 92, ny + 128 + k * w)], 62, PAJ, SKIN, 9)
            D.head(c, nx, ny, ns, "noah", t=n, **{"mood": "shock", "wide": 0.7, "pale": 0.25, **noah})
            box(c, mx - 175, my - 90, 350, 190, mix(MIA_TOP, 0, 0.2), 74, 11)
            limb(c, [(mx - 140, my + 20), (mx - 178, my + 110), (mx - 90, my + 140)], 66, MIA_TOP, MIA_SKIN, 9)
            D.head(c, mx, my, ms, "mia", t=n, **{"mood": "shock", "wide": 0.7, "pale": 0.25, **mia})
            if cover > 0:                                          # her hand goes over his mouth
                hx, hy = lerp(mx + 120, nx - 96, cover), lerp(my + 130, ny - 12, cover)
                limb(c, [(mx + 140, my + 30), (lerp(mx + 170, nx - 190, 0.6), my + 118), (hx, hy)], 68, MIA_TOP, None, 9)
                fingers(c, hx, hy, 0.88, 88, 4, MIA_SKIN, 72, 32, 0, 9)
            elif yank > 0 or crawl > 0.3:
                r = max(yank, ease(crawl, 0.5, 0.5))
                hx, hy = lerp(mx + 130, nx - 150, r), lerp(my + 130, ny + 82, r)
                limb(c, [(mx + 140, my + 30), (mx + 190, my + 120), (hx, hy)], 68, MIA_TOP, None, 9)
                fingers(c, hx, hy, 0.85, 84, 4, MIA_SKIN, 56, 32, 0, 9)
            else:
                limb(c, [(mx + 140, my + 20), (mx + 176, my + 110), (mx + 86, my + 140)], 66, MIA_TOP, MIA_SKIN, 9)

    def under(self, c, u, t):
        n, S, E = self.now, self.S, self.E
        q, z, x, y, shake = {}, 1.22 + 0.05 * u, 545, 1030, 0
        if n < S["n98"]:                                          # sliding in
            q = dict(slide=1 - ease(t, 0.05, 0.42), mia={"look": -0.4}, noah={"look": -0.7})
        elif n < S["ready"]:                                      # listening, for too long
            q = dict(mia={"look": lerp(-0.2, 0.2, u), "up": -0.3}, noah={"look": -0.9 * ease(t, 0.3, 0.3)})
            z = 1.24 + 0.10 * u
        elif n < S["away"]:
            k = ease(n, self.cover, 0.22)
            q = dict(cover=k, mia={"look": 0.5 * (1 - ease(t, 0.7, 0.2)), "up": -1.0 * ease(t, 0.7, 0.3)}, noah={"wide": 0.5, "look": -0.8 * (1 - k), "up": -1.0 * ease(t, 0.9, 0.3), "tears": ease(t, 0.8, 0.8)})
            z, x = 1.26 + 0.12 * u, 575
        elif n < S["crawl"] - 0.3:
            heard = ease(n, self.at("heard", "heard") - 0.1, 0.3)
            if heard > 0.5:
                q = dict(mia={"mood": "relief", "look": 0.4, "wide": 1}, noah={"mood": "smile", "tears": 0.8, "look": -0.2, "wide": 1})
            else:                                                 # both jump at the smash, then wait
                q = dict(mia={"look": 0.8 * math.sin(n * 1.3)}, noah={"mood": "squeeze" if t < 0.6 else "shock", "tears": 0.8})
            z = 1.22 + 0.09 * u
        else:
            c1, y1 = ease(n, S["crawl"] + 0.45, 1.0), ease(n, S["pull"] + 0.2, 0.16)
            q = dict(crawl=c1, yank=y1, noah={"mood": "smile" if y1 < 0.3 else "shock", "look": 0.1 if y1 < 0.3 else -0.9, "wide": 0.8, "tears": 0.5}, mia={"mood": "relief" if c1 < 0.5 else "shock", "look": 0.6, "wide": 0.6})
            shake = 9 * math.exp(-max(0, n - S["pull"] - 0.25) * 9) * (n > S["pull"] + 0.25)
            z = 1.20
        with cam(c, x, y, z, n, shake):
            pic2(c, "under", under_back, 1.2)
            self.kids_under(c, n, **q)
            pic2(c, "fringe", fringe, 1.2)
            if n < S["n98"]:
                for i in range(12):                               # dust
                    r = (i * 0.618) % 1
                    c.drawCircle(120 + 860 * r + 90 * t * (r - 0.5), 1270 - 150 * t * ((i * 0.37) % 1), 6 + 5 * r, fill(0x9AA0B4, clamp(0.6 - 0.35 * t)))
        torch(c, 540, 1010, 1000, 0.6, 1, 0, 0.95)

    def knows(self, c, u, t):
        """Mia has heard it before."""
        n = self.now
        with cam(c, 540, 1040, 1.16 + 0.16 * u, n):
            pic2(c, "under", under_back, 1.2)
            with light(0.66, 0.68, 0.88):
                box(c, 190, 1220, 700, 420, mix(MIA_TOP, 0, 0.2), 150, 14)
                D.head(c, 540, 1300, 3.1, "mia", t=n, mood="shock", look=lerp(0.3, -0.3, ease(t, 0.5, 0.4)), up=-0.2, wide=lerp(1.0, 0.45, ease(t, 0.3, 1.2)), pale=0.6 * ease(t, 0.2, 1.2))
            pic2(c, "fringe", fringe, 1.2)
        torch(c, 540, 1050, 1000, 0.6, 1, 0)

    def pov(self, c, u, t):
        """What they can see from under the bed."""
        n, S, E = self.now, self.S, self.E
        gap = 0.17 if n < S["ready"] else 0.95 * ease(n, self.swing, 1.0)
        out = 1 - ease(n, self.gone, 0.7) if n < S["ready"] else 0
        after = n > S["stop"] - 0.3
        gone = n > S["away"] - 0.2
        z, x, y = 1.05 + 0.06 * u, 540, 880
        if n < S["ready"]:
            z, x = 1.22 + 0.12 * u, 500
        with cam(c, x, y, z, n, 5 * max([math.exp(-(n - a) * 12) for a in self.halt + self.steps if n > a] + [0])):
            pic2(c, "pov", pov_back, 1.4)
            with light(*NIGHT):
                c.save()
                c.translate(200, 1082 - 984 * 1.2)
                c.scale(1.2, 1.2)
                wardrobe(c, 0.95 if after else gap, out, self.lift(n), hand_y=690)
                c.restore()
            dim = light(0.70, 0.74, 0.86)
            if S["open"] < n < S["back"] - 0.1:                   # out of the dark, one foot at a time. Heels first.
                with dim:
                    for i, a in enumerate(self.steps):
                        k = ease(n, a - 0.35, 0.35)
                        if k > 0:
                            c.save()
                            if k < 0.9:
                                c.clipRect(rect(430, -200, 260, 1262 + 60 * k))
                            glow(c, 505 + 105 * i, lerp(1040, 1140, k), 70, 0, 0.6 * k, 0.2)
                            leg_front(c, 505 + 105 * i, lerp(1036, 1140, k), 0.80, False, 40 * math.sin(PI * k))
                            c.restore()
            elif after and not gone:                              # right beside the bed
                with dim:
                    for i, a in enumerate(self.halt):
                        k = ease(n, a - 0.4, 0.4)
                        if k > 0:
                            glow(c, 420 + 220 * i, 1345, 130, 0, 0.7 * k, 0.2)
                            leg_front(c, 420 + 220 * i, lerp(1240, 1345, k), 1.35, False, 60 * math.sin(PI * k))
            elif gone:                                            # walking off: now the toes point at us
                step = sum(n >= a for a in self.leave)
                last = max([a for a in self.leave if n >= a] + [n - 9])
                far = (step + ease(n, last + 0.1, 0.35)) / 4
                px, py, ps = lerp(520, 905, far), lerp(1330, 1085, far), lerp(1.25, 0.62, far)
                with dim:
                    for i in (0, 1):
                        lifted = 34 * ps * math.sin(PI * clamp((n - last - 0.05) / 0.4)) * (step % 2 == i)
                        leg_front(c, px + (i * 2 - 1) * 78 * ps, py, ps, True, lifted, cloth=False)
            pic2(c, "fringe", fringe, 1.2)
            if self.knock[0] - 0.45 < n < S["away"]:              # its hand comes down on the edge of the bed, and drums
                k = ease(n, self.knock[0] - 0.42, 0.3) * (1 - ease(n, self.knock[2] + 0.5, 0.25))
                lift = [max([math.sin(PI * clamp((n - a - 0.06 * i + 0.2) / 0.2)) for a in self.knock]) for i in range(4)]
                c.save()
                c.translate(620, 330)
                c.rotate(90)
                with light(0.62, 0.66, 0.78):
                    grip(c, 0, -100, 1.75, k, lift, root=-260)
                c.restore()
            c.drawRect(rect(-100, 1700, 1300, 400), fill(DEEP))
        torch(c, 540, 900, 1100, 0.42, 1, 0, 1.0)

    def dark(self, c, u, t):
        """Ready or not: only the crack, and nothing holding the door."""
        n = self.now
        with cam(c, 395, 640, 2.9 + 0.35 * u, n):
            self.bedroom(c, 0, 0.20, 0, ease(n, self.S["ready"] + 0.02, 0.1), look=0.2)
        torch(c, 540, 830, 900, 0.7, 1, 0)

    def side(self, c, u, t):
        n = self.now
        with cam(c, 540, 900, 1.05 + 0.05 * u, n, 5 * max([math.exp(-(n - a) * 14) for a in self.walk if n > a] + [0])):
            pic2(c, "side", self.side_back, 1.2)
            with light(0.74, 0.78, 0.92):
                for i in (1, 0):                                  # far leg, then near leg
                    # each leg moves on its own two steps: planted, swung through, planted
                    pos, up, lean = 210 + 190 * i, 0.0, 0.0
                    for j, a in enumerate(self.walk):
                        if j % 2 == i:
                            k = ease(n, a - 0.42, 0.42)
                            pos += 300 * k
                            up = max(up, 70 * math.sin(PI * k))
                            lean += 10 * math.sin(PI * k)
                    yy = 1330 - 34 * i
                    glow(c, pos - 40, yy, 170, 0, 0.65, 0.12)
                    leg_side(c, pos, yy, 1.32 - 0.06 * i, up, lean)
        torch(c, 540, 1010, 1100, 0.45, 1, 0)

    @staticmethod
    def side_back(c):
        with light(*NIGHT):
            D.down(c, -200, -200, 1500, 1360, 0x7288B4, 0x5A6C98)
            for i in range(14):
                c.drawLine(i * 96 - 60, -200, i * 96 - 60, 1170, pen(0x647AA6, 14))
            c.drawRect(rect(-200, 1160, 1500, 1000), fill(0x9A7250))
            for i in range(6):
                c.drawLine(-200, 1200 + i * i * 20 + i * 34, 1300, 1200 + i * i * 20 + i * 34, pen(0x6E4E36, 7))
            c.drawRect(rect(-200, 1134, 1500, 34), fill(0xE8E4D8))
            c.drawLine(-200, 1170, 1300, 1170, pen(INK, 7))
            box(c, -120, -100, 330, 1290, WOOD, 6, 12)              # the wardrobe it came out of
            c.drawRect(rect(-90, -60, 262, 1200), fill(DEEP))

    # ---------------------------------------------------------- downstairs
    def night_stairs(self, c, u, t):
        n = self.now
        step = sum(n >= a for a in self.stair)
        last = max([a for a in self.stair if n >= a] + [n - 9])
        with cam(c, 540, 900, 1.05 + 0.05 * u, n, 4 * math.exp(-(n - last) * 12)):
            pic2(c, "stairs0", stairs(0), 1.2)
            with light(0.72, 0.76, 0.90):
                for i in (0, 1):
                    mine = [j for j in range(step) if j % 2 == i]
                    r = (mine[-1] + 1 if mine else i - 1) + 2 * (ease(n, last + 0.04, 0.36) if step % 2 == i and step > 0 else 0)
                    r = clamp(r, 0, 5)
                    y, s = 640 + 80 * (r + 2.2), 0.72 + 0.055 * r
                    leg_front(c, 540 + (i * 2 - 1) * 72, y, s, False, 20 * math.sin(PI * clamp((n - last) / 0.4)) * (step % 2 == i))
            c.drawRect(rect(0, 0, W, 900), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 420), (0, 800)], [rgb(DEEP, 1), rgb(DEEP, 0)])))
        torch(c, 540, 1000, 1000, 0.5, 1, 0)

    def sink(self, c, u, t):
        n = self.now
        k = ease(n, self.at("kitchen", "where"), 1.6)
        with cam(c, 540, 900, 1.05 + 0.13 * u, n):
            pic2(c, "kitchen1", kitchen(True), 1.2)
            c.drawLine(520, 880, 520 + 2 * math.sin(n * 30), 985, pen(0xBFE4F4, 13, 0.85))
            rub = 6 * math.sin(n * 7)
            with light(0.92, 0.76, 0.56):
                box(c, 758 + rub, 796, 132, 132, 0xFFFFFF, 66, 8)
                c.drawCircle(824 + rub, 862, 40, pen(0x6FA8D8, 6))
                mum(c, 540, 1450, 1.36, n, back=True, left=(30, -50), right=(46, 140 + rub), tilt=2 * math.sin(n * 1.6))
            c.saveLayerAlpha(None, int(190 * k))                   # a shadow comes up the wall behind her
            with light(1, 1, 1):
                D.tall_man(c, lerp(1040, 800, k), 1900, 1.5, 128, 1.05, n, -14, rim=DEEP, col=DEEP, skin=DEEP)
            c.restore()

    def plate(self, c, u, t):
        """The plate hits the floor. The light goes out. Then nothing."""
        n = self.now
        q = n - self.smash
        out = q > 0.62 and not 0.70 < q < 0.76
        with cam(c, 540, 860, 1.05 + 0.03 * t, n, 20 * math.exp(-q * 9) if q > 0 else 0):
            pic2(c, "tiles", tiles, 1.0)
            with light(0.92, 0.76, 0.56):
                if q < 0:
                    s = 1 + 3.2 * (-q / 0.3)
                    c.save()
                    c.translate(540, 820)
                    c.rotate(300 * q)
                    c.scale(s, s * 0.9)
                    c.drawCircle(0, 0, 176, fill(INK))
                    c.drawCircle(0, 0, 166, fill(0xFFFFFF))
                    c.drawCircle(0, 0, 112, pen(0x6FA8D8, 9))
                    c.restore()
                else:
                    rng = np.random.default_rng(6)
                    k = 1 - math.exp(-q * 7)
                    for i in range(17):
                        a, r, w = i * 2 * PI / 17 + rng.uniform(-0.15, 0.15), rng.uniform(120, 440), rng.uniform(34, 92)
                        x, y = 540 + (70 + r * k) * math.cos(a), 820 + (70 + r * k) * math.sin(a)
                        c.save()
                        c.translate(x, y)
                        c.rotate(math.degrees(a) + rng.uniform(-60, 60) * k)
                        shape(c, poly([(-w * 0.7, -w * 0.4), (w * 0.2, -w * 0.6), (w * 0.8, 0), (0, w * 0.6)]), 0xFFFFFF, 7)
                        c.drawLine(-w * 0.3, -w * 0.2, w * 0.3, w * 0.1, pen(0x6FA8D8, 7))
                        c.restore()
            if q > 0.2:                                           # one of her slippers, on its side
                kk = ease(q, 0.2, 0.18)
                with light(0.92, 0.76, 0.56):
                    c.save()
                    c.translate(lerp(1180, 800, kk), 1130)
                    c.rotate(64)
                    box(c, -62, -112, 124, 224, 0xE58BB0, 56, 9)
                    box(c, -44, 0, 88, 96, 0xB5688A, 38, 6)
                    c.drawCircle(0, -56, 27, fill(0xFFF0F5))
                    c.restore()
            if out:
                c.drawRect(rect(-200, -200, 1500, 2400), skia.Paint(Color=rgb(0x030510, 0.68)))
        torch(c, 540, 860, 950, 0.7, 1, 0)

    def below(self, c, u, t):
        """Down the stairs. She only stands there. Nobody sees her move."""
        n, S = self.now, self.S
        i = 0 if n < S["one"] - 0.3 else 1 if n < S["two"] - 0.2 else 2
        x, y, s = ((540, 936, 0.62), (540, 1010, 0.80), (540, 1300, 1.62))[i]
        tilt = 16 * ease(n, self.at("kids", "now"), 0.5) if i == 0 else 20
        with cam(c, 540, 850, (1.12, 1.3, 1.08)[i] + 0.10 * u, n):
            pic2(c, "below", looking_down, 1.4)
            if i == 2:
                glow(c, 540, 1300, 300, 0, 0.8, 0.2)
            with light(*((0.13, 0.11, 0.13) if i < 2 else (0.11, 0.10, 0.13))):
                mum(c, x, y, s, 0, tilt=tilt, still=True, wrong=True, left=(4, 0), right=(4, 0))
            if i == 2:                                            # two small lights where her eyes are
                a = math.radians(tilt)
                for k in (-1, 1):
                    ex, ey = k * 30, -64
                    c.drawCircle(x + s * (ex * math.cos(a) - ey * math.sin(a)), y + s * (-404 + ex * math.sin(a) + ey * math.cos(a)), 5, fill(0xF4F1E0))
        torch(c, 540, 860, 1000, 0.6, 1, 0)

    def slippers(self, c, u, t):
        """Three. In the bedroom, beside the bed, the wrong way round."""
        n = self.now
        with cam(c, 540, 930, 1.12 + 0.12 * u, n, 14 * math.exp(-t * 9)):
            pic2(c, "pov", pov_back, 1.4)
            with light(*NIGHT):
                c.save()
                c.translate(200, 1082 - 984 * 1.2)
                c.scale(1.2, 1.2)
                wardrobe(c, 0.95)
                c.restore()
            with light(0.66, 0.62, 0.70):
                for k in (-1, 1):
                    glow(c, 540 + k * 118, 1340, 150, 0, 0.7, 0.2)
                    leg_front(c, 540 + k * 118, 1335, 1.42, False, slipper=True, col=0xE8B088)
                shape(c, poly([(270, -200), (810, -200), (850, 720), (230, 720)]), 0x3E8C86, 11)
                shape(c, poly([(350, -200), (730, -200), (752, 640), (328, 640)]), 0xF3E6D0, 8)
                c.drawRoundRect(rect(440, 500, 200, 110), 14, 14, pen(0xC9A98A, 8))
            pic2(c, "fringe", fringe, 1.2)
        torch(c, 540, 1010, 1050, 0.45, 1, 0)

    def black(self, c, u, t):
        c.clear(rgb(0x020308))

    # ---------------------------------------------------------- sound
    def soundtrack(self, path, old=False):
        import soundfile as sf
        from scipy.signal import butter, fftconvolve, resample_poly, sosfilt
        S, E, n = self.S, self.E, int(self.dur * SR)
        m = K.Mix(self)
        rng = np.random.default_rng(12)
        size = n + 8 * SR
        voice, fx, wet, air = (np.zeros((size, 2), np.float32) for _ in range(4))

        def put(buf, t, s, g, pan=0.0):
            """pan: -1 left ear, 1 right ear."""
            i = int(round((t % self.dur) * SR))
            s = s[:size - i]
            for k, side in enumerate((math.cos((pan + 1) * PI / 4), math.sin((pan + 1) * PI / 4))):
                buf[i:i + len(s), k] += (s * g * side * 1.414).astype(np.float32)

        def both(t, s, g, pan=0.0, echo=0.35):
            put(fx, t, s, g, pan)
            put(wet, t, s, g * echo, pan)

        def band(x, lo, hi, order=2):
            return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)

        def low(x, hz, order=2):
            return sosfilt(butter(order, hz, "low", fs=SR, output="sos"), x)

        def slow(name, k):
            return resample_poly(m.file(name), int(100 * k), 100)

        def up(s, loud=0.12, by=None):
            s, by = resample_poly(s.astype(np.float64), 2, 1), s if by is None else by
            return s / np.sqrt(np.mean(by[np.abs(by) > 0.02 * np.abs(by).max()] ** 2)) * loud

        def boom(d=1.4, hz=42):
            u = np.arange(int(d * SR)) / SR
            return np.sin(2 * PI * (hz * u + 2.4 * (1 - np.exp(-u * 20)))) * np.exp(-u * 3.4)

        def strings(notes, d, bend=0.0):
            u = np.arange(int(d * SR)) / SR
            x = np.zeros(len(u))
            for f in notes:
                for det in (-0.006, 0, 0.007):
                    ph = f * (1 + det) * (u + bend * u * u / (2 * d)) + 0.02 * np.sin(2 * PI * 5.3 * u + f)
                    x += sum(np.sin(2 * PI * k * ph + k * f) / k for k in range(1, 8))
            return x / np.abs(x).max()

        def rise(a, b, g, notes=(233, 247, 370), bend=0.6):
            x = strings(notes, b - a, bend)
            v = np.linspace(0, 1, len(x))
            x = x * v ** 3 + 0.5 * band(rng.normal(0, 1, len(x)), 400, 3000) * v ** 4
            x[-200:] *= np.linspace(1, 0, 200)
            both(a, x, g)

        def heart(t, g):
            u = np.arange(int(0.35 * SR)) / SR
            b = np.sin(2 * PI * (46 * u + 0.9 * (1 - np.exp(-u * 40)))) * np.exp(-u * 13)
            put(fx, t, b, g)
            put(fx, t + 0.26, b, g * 0.7)

        def creak(t, d, g, pan=0.0, hz=38):
            v = np.arange(int(d * SR)) / SR
            x = band(np.sign(np.sin(2 * PI * np.cumsum(hz + 30 * np.sin(PI * v / d) + 9 * rng.normal(0, 1, len(v)).cumsum() / 900) / SR)), 450, 2300) * np.sin(PI * v / d) ** 0.7
            both(t, x / np.abs(x).max(), g, pan)

        def drum(t, g, pan=0.0, near=1.0):
            """Four long nails on wood."""
            for i in range(4):
                x = slow("wood_knock_%d" % (i + 1), 0.62 + 0.05 * i)
                both(t + 0.085 * i, low(x, 1500 + 5000 * near), g * (0.8, 0.9, 0.85, 1.1)[i], pan, 0.45)
                both(t + 0.085 * i, slow("ui_toggle_%d" % (i % 4), 0.7), g * 0.18 * near, pan, 0.2)

        def bare(t, g, pan=0.0, k=0):
            """A bare foot on floorboards."""
            slap = band(rng.normal(0, 1, int(0.09 * SR)), 300, 2600) * np.exp(-np.arange(int(0.09 * SR)) / SR * 55)
            both(t, slap / np.abs(slap).max(), g * 0.35, pan, 0.3)
            both(t, low(slow("step_wood_%d" % (k % 5), 0.6), 1100), g, pan, 0.5)
            both(t, low(boom(0.5, 56), 300), g * 0.7, pan, 0.3)

        # voices
        for sid, _, _, who in self.lines:
            s = up(self.clips[sid])
            deep = up(self.deep[sid], 0.12) if who in ("it", "mum") else None
            if who == "it":                                       # inside a wooden box, until it opens
                near = sid == "ready"
                s = s + deep[:len(s)] * (0.55 if near else 0.30) if len(deep) >= len(s) else s
                s = s if near else low(s, 2600) + 0.5 * band(s, 250, 520)
                put(voice, S[sid], s, 1.12 if near else 1.0, 0 if near else -0.12)
                put(wet, S[sid], s, 0.10 if near else 0.30)
            elif who == "mum":
                k = min(len(s), len(deep))
                n_ = {"kids": 0, "one": 1, "two": 2, "three": 3}[sid]                     # further up the stairs each time
                s = low(s[:k] + deep[:k] * (0.10, 0.30, 0.50, 0.85)[n_] * np.linspace(0.4, 1, k), (2600, 2400, 3600, 9000)[n_])
                put(voice, S[sid], s, (0.95, 0.90, 1.0, 1.25)[n_])
                put(wet, S[sid], s, (0.65, 0.60, 0.40, 0.08)[n_])
            elif who:
                put(voice, S[sid], s, 1.0, 0.25 if who == "noah" else 0)
                put(wet, S[sid], s, 0.18 if who == "noah" else 0.07)
            else:
                put(voice, S[sid], low(s, 5400, 1), 1.0)
                put(wet, S[sid], low(s, 3000), 0.05)

        # the air in the house
        tone = m.file("amb_house")
        tone = np.tile(tone, (n + SR) // len(tone) + 1)[:n + SR]
        loop, fade = tone[:n].copy(), np.linspace(0, 1, SR)
        loop[:SR] = loop[:SR] * fade ** 0.5 + tone[n:n + SR] * (1 - fade) ** 0.5
        for k in range(2):
            air[:n, k] += (np.roll(loop, k * 7919) * 0.05).astype(np.float32)
        u = np.arange(n) / SR
        hum = sum(np.sin(2 * PI * f * u + 1.5 * np.sin(2 * PI * r * u)) * q for f, r, q in ((55, 0.07, 1), (55.7, 0.05, 1), (82.6, 0.09, 0.5), (116.5, 0.11, 0.35), (164, 0.06, 0.16)))
        marks = [(0, 0.5), (S["hour"], 0.8), (self.title - 0.05, 1.3), (self.title, 0), (self.creak, 0), (self.dusk + 0.8, 0.8), (S["n93"], 0.5), (E["am"], 0.4), (E["am"] + 0.1, 0.1), (S["n95"], 0.9), (S["grab"], 1.2),
                 (S["n98"], 0.6), (E["n99"], 0.7), (E["n99"] + 0.15, 0), (S["open"], 0), (S["back"], 0.9), (S["stop"], 1.2), (E["stop"] + 0.3, 0.5), (self.knock[0], 0.2), (S["away"], 0.5), (S["kitchen"], 0.8),
                 (self.smash - 0.02, 1.3), (self.smash, 0), (S["heard"], 0), (S["kids"], 0.15), (S["pull"], 0.4), (S["one"], 0.8), (S["three"], 1.4), (self.cut - 0.01, 1.6), (self.cut, 0), (self.dur - 0.3, 0), (self.dur, 0.5)]
        air[:n] += (hum * np.interp(u, *zip(*marks)) * 0.05)[:, None].astype(np.float32)

        # it taps with every number
        for a in self.taps:
            drum(a, 0.42 if a < self.title else 0.36, -0.15)
        both(E["n92"] + 0.1, boom(1.8, 36), 0.5)
        both(S["still"], strings([587, 622], 2.4) * np.sin(PI * np.linspace(0, 1, int(2.4 * SR))) ** 2, 0.045)
        rise(S["still"], self.title - 0.02, 0.13)

        # one hour earlier: a music box and birds
        both(self.title, m.noise(0.4, 400, 3000), 0.10)
        both(self.title + 0.05, m.tone(1046, 1.5, 4), 0.10)
        for i in range(2):
            both(self.title + 0.7 + 2.4 * i, m.file("bird_%d" % i), 0.05, 0.6)
        tune, k, t = [0, 4, 7, 12, 11, 7, 4, 7, 5, 9, 12, 9, 7, 4, 2, None], 0, self.title + 0.15
        while t < E["over"] + 1.6:
            late = t > S["over"]                                  # then it runs down
            if tune[k % 16] is not None:
                f = 1046.5 * 2 ** (tune[k % 16] / 12) * (1 - (0.05 * (t - S["over"]) if late else 0))
                both(t, m.tone(f, 1.6, 3.4, (1, 0, 0.35, 0, 0.12)), 0.042, 0.3 * math.sin(k), 0.45)
            k, t = k + 1, t + 0.24 * (1 + (0.55 * (t - S["over"]) if late else 0))
        for i in range(7):
            both(S["play"] + 0.15 + 0.35 * i, m.file("step_carpet_%d" % (i % 5)), 0.13, -0.2 + 0.12 * i, 0.1)
        both(self.at("play", "hide") - 0.1, m.file("cloth_1"), 0.2, 0.4, 0.1)
        for i, a in enumerate(self.noahs):
            both(a, m.tone(392 * 2 ** (i / 12), 0.35, 11), 0.10)
        both(self.at("tea", "shouted") - 0.05, m.file("plate_0"), 0.12, 0.4)
        for i in range(13):
            both(self.at("tea", "both") + 0.115 * i + 0.02 * rng.random(), low(m.file("step_wood_%d" % (i % 5)), 3500), 0.20 + 0.012 * i, rng.uniform(-0.3, 0.3), 0.25)
        creak(self.creak, 1.3, 0.12, -0.2)

        # night
        both(self.dusk + 0.6, boom(2.2, 36), 0.6)
        for i in range(3):
            heart(S["go"] - 0.0 + 0.9 * i + (E["am"] + 0.2 - S["go"] if i else -9) if i else E["am"] + 0.2, 0.36 + 0.04 * i)
        v = int(2.2 * SR)
        both(E["am"] + 0.12, strings([466, 494, 523, 740], 2.2, 0.05) * np.minimum(1, np.arange(v) / 600) * np.exp(-np.arange(v) / SR * 2.0), 0.17)
        both(E["am"] + 0.12, boom(2.2, 34), 0.85)
        both(S["n95"] + 0.35, strings([1174, 1245], 1.4) * np.linspace(0, 1, int(1.4 * SR)) ** 2, 0.05)
        both(self.at("grab", "grabbed") + 0.1, m.noise(0.4, 400, 3000), 0.22, -0.2)
        both(self.at("grab", "grabbed") + 0.15, m.file("cloth_3"), 0.3)
        for i in range(4):
            both(self.at("grab", "him") + 0.1 + 0.1 * i, low(m.file("step_carpet_%d" % i), 3000), 0.35, -0.3)
        both(self.at("grab", "slid") - 0.1, band(rng.normal(0, 1, int(0.55 * SR)), 250, 1500) * np.sin(PI * np.linspace(0, 1, int(0.55 * SR))), 0.12, 0.3)
        both(self.at("grab", "slid") + 0.35, low(m.file("bodyfall_1"), 1800), 0.4)
        for i in range(3):
            heart(S["n98"] - 0.5 + 0.95 * i, 0.30)

        # the wardrobe opens
        both(self.gone + 0.1, band(rng.normal(0, 1, int(0.7 * SR)), 1500, 6000) * np.sin(PI * np.linspace(0, 1, int(0.7 * SR))) ** 2, 0.018, -0.2)
        both(E["ready"] + 0.05, boom(2.0, 34), 0.9)
        creak(self.swing, 1.35, 0.24, -0.1, 30)
        for i, a in enumerate(self.steps):
            bare(a, 0.75, -0.1, i)
        for i, a in enumerate(self.walk):
            bare(a, 0.85, -0.3 + 0.2 * i, i + 1)
        for i, a in enumerate(self.halt):
            bare(a, 1.1, 0, i + 2)
        rise(S["back"], E["stop"] + 0.1, 0.17)
        both(self.cover + 0.1, m.file("cloth_4"), 0.16, 0.2, 0.05)
        for i in range(2):
            heart(self.cover + 0.35 + 0.7 * i, 0.42)
        for i, a in enumerate(self.knock):                        # on the bed, right above them
            drum(a, 0.5, 0.15, 0.4)
        for i, a in enumerate(self.leave):
            bare(a + 0.4, 0.8 - 0.17 * i, 0.15 + 0.2 * i, i)
        for i, a in enumerate(self.stair):
            bare(a, 0.55 - 0.05 * i, 0.3, i)
            both(a + 0.05, low(slow("wood_knock_3", 2.0), 1500), 0.07, 0.3)

        # the kitchen
        d = self.smash - S["kitchen"] + 0.1
        water = band(rng.normal(0, 1, int(d * SR)), 700, 5000) * np.minimum(1, np.arange(int(d * SR)) / 4000)
        both(S["kitchen"] - 0.1, water, 0.022, 0.1, 0.2)
        k, t = 0, S["kitchen"] - 0.1                               # she hums
        for note, long in ((0, 0.4), (4, 0.4), (7, 0.7), (5, 0.35), (4, 0.35), (2, 0.8)):
            v = np.arange(int(long * SR)) / SR
            x = sum(np.sin(2 * PI * 294 * 2 ** (note / 12) * h * v + 0.12 * np.sin(2 * PI * 5.5 * v)) / h ** 2.2 for h in (1, 2, 3)) * np.sin(PI * v / long) ** 0.4
            both(t, x, 0.032, 0, 0.5)
            t += long
        rise(self.at("kitchen", "where"), self.smash - 0.3, 0.13, (110, 117, 175))
        for i, g in enumerate((1.0, 0.7, 0.6, 0.45, 0.35)):
            both(self.smash + (0, 0.02, 0.09, 0.2, 0.37)[i], slow("plate_%d" % i, (0.8, 1.0, 0.9, 1.1, 0.95)[i]), g, (0, -0.3, 0.4, -0.5, 0.2)[i], 0.6)
        for i in range(16):
            both(self.smash + 0.02 + 0.45 * rng.random() ** 1.6, m.tone(rng.uniform(2400, 6200), 0.35, 16, (1, 0.5, 0.3)), 0.07, rng.uniform(-0.7, 0.7), 0.4)
        both(self.smash, boom(0.8, 60), 0.6)
        both(self.smash + 0.62, slow("ui_toggle_1", 0.6), 0.4)

        # Mum
        both(S["kids"] - 0.1, m.tone(523, 1.6, 2.5), 0.02)
        both(S["pull"] + 0.22, m.file("cloth_2"), 0.35, 0.1, 0.1)
        both(S["pull"] + 0.25, m.noise(0.25, 300, 2000), 0.12)
        for i in range(3):
            heart(S["talk"] + 0.1 + 0.8 * i, 0.34 + 0.04 * i)
        for i, k in enumerate(("one", "two", "three")):           # with the same four taps
            drum(S[k] + 0.12, (0.20, 0.32, 0.55)[i], 0, (0.1, 0.3, 1)[i])
            both(S[k] - 0.05, boom(1.6, 40 - 3 * i), (0.5, 0.75, 1.1)[i])
        both(S["two"] - 0.05, strings([466, 494, 523], 1.2) * np.exp(-np.arange(int(1.2 * SR)) / SR * 3), 0.10)
        rise(S["two"], S["three"] - 0.1, 0.12)
        v = np.arange(int(1.4 * SR)) / SR
        both(S["three"] - 0.05, strings([466, 494, 523, 740, 784], 1.4, 0.05) * np.minimum(1, v / 0.01) * np.exp(-v * 1.2), 0.26)

        k = int(1.7 * SR)                                         # the size of the house
        room = np.stack([low(rng.normal(0, 1, k), 3800) * np.exp(-np.arange(k) / SR * 3.6) for _ in range(2)], 1)
        room /= np.sqrt((room ** 2).sum(0))
        tail = np.stack([fftconvolve(wet[:, i], room[:, i])[:size] for i in range(2)], 1)

        # dead silence: after ninety-nine, after the plate, and when the picture goes
        sec = np.arange(size) / SR
        for a, b in ((E["n99"] + 1.0, S["ready"] - 0.02), (self.smash + 1.25, S["wait"] - 0.1), (self.cut, self.dur - 0.12)):
            gate = np.clip(np.maximum(a - sec, sec - b) / 0.10 + (sec >= b), 0.06, 1)[:, None]
            tail, fx, air = tail * gate, fx * gate, air * gate
        env = np.convolve((np.abs(voice).max(1) > 0.02).astype(np.float32)[::200], np.ones(60) / 60, "same")
        duck = (1 - 0.35 * np.clip(np.repeat(env, 200)[:size] * 2, 0, 1))[:, None]
        mixd = voice * 1.15 + (fx * 0.62 + air + tail * 0.8) * duck
        ring = mixd[:n].copy()
        ring[:size - n] += mixd[n:]
        sf.write(path, np.tanh(ring * 1.05) * 0.9, SR)

    def thumbnail(self, out):
        s = skia.Surface(W * 2, H * 2)
        c = s.getCanvas()
        c.scale(2, 2)
        c.clear(rgb(0x04050A))
        self.now = self.S["n95"] + 0.1
        c.save()
        c.translate(540, 960)
        c.scale(3.0, 3.0)
        c.translate(-395, -722)
        self.bedroom(c, 0, 0.36, 1, 1.0, look=0.3)
        glow(c, 350, 720, 230, 0xA8C4FF, 0.30)
        gap = rect(300, 100, 56, 1200)                            # the glow must not light up the inside
        c.drawRect(gap, fill(DEEP))
        grip(c, 80 + 215 + 180 * 0.36, 750, 0.86, 1, self.lift(self.now), root=-48)
        c.drawRect(gap, skia.Paint(Shader=skia.GradientShader.MakeLinear([(300, 0), (356, 0)], [rgb(DEEP), rgb(DEEP, 0)])))
        ex, ey = 80 + 215 + 90 * 0.36, 330 + 252                  # the eye, bright enough to see on a phone
        glow(c, ex, ey, 70, 0xE8F0C8, 0.45)
        c.drawOval(rect(ex - 22, ey - 17, 44, 34), fill(0xF6F6E4))
        c.drawCircle(ex + 2, ey, 6, fill(DEEP))
        c.restore()
        D.Film.finish(None, c, 0)
        headline(c, "IT'S STILL", 330, 900, 0xFFF6DF)
        headline(c, "COUNTING", 1620, 960, RED)
        s.makeImageSnapshot().save(out, skia.kJPEG)


if __name__ == "__main__":
    Film.main()
