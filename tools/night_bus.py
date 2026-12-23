"""Night Bus: a 2D horror story Short. How to run it: see tools/short_kit.py.

The first shot and "the next night" are the same drawing (Film.arrives). The first time, a woman sits by the door. The
second time that seat is empty, and Josh is at the window behind it.

Clues for people who watch twice: nobody is driving, only Josh ever blinks, the woman leaves only a damp shape on the seat once she has
passed her note on, and Josh's phone says who is waiting for him.

Places and people that can be used again: rider (anyone, from the front or the back), bus, cabin, pair, view (what goes
past the window), rain, palm, paper, phone, bell.
Voice: the lively man. Sounds are made here or come from assets/sfx. Handwriting: SIL Open Font License.
"""
import math
import os
import sys

import numpy as np
import skia

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio_tools")]
import babysitting_rules as B
import dont_wave_back as D
import pendulum_video as V
import short_kit as K
from dont_wave_back import INK, RED, box, cam, clamp, curve, fill, glow, light, limb, pen, pic, poly, rect, shape
from pendulum_thumbnail import headline
from pendulum_video import MID, PI, H, W, ease, lerp, mix, rgb
from short_kit import SR

AMBER, SEAT, PALE = 0xFFB02E, 0x2F4A86, 0xC3D2CC
TUBE = (0.84, 0.95, 0.88)                                         # the light inside the bus

JOSH = dict(skin=0xF0BE96, hair=0x3B2A22, style="messy", top=0x3D7CC9, hood=1)
WOMAN = dict(skin=0xE2C6B2, hair=0x191820, style="long", top=0x7A3344)
GIRL = dict(skin=0xE8B48C, hair=0xC9913A, style="pony", top=0xF2C230, hood=1)
MUM = dict(skin=0xF0BE96, hair=0x4A3328, style="bob", top=0x8E5FA8)
RIDERS = [
    dict(skin=0xDDB79A, hair=0x9A9AA2, style="bald", top=0x4A5148), dict(skin=0x9A6B4A, hair=0x1D1A1E, style="short", top=0x7A6A3A),
    dict(skin=0xE6C4A8, hair=0xB9B4B0, style="bun", top=0x5A6B7E), dict(skin=0xD9B08C, hair=0x6B3A22, style="long", top=0x3E5A4A),
    dict(skin=0xE9C9AE, hair=0x2A3550, style="cap", top=0x55555F), dict(skin=0x7C5238, hair=0x17151A, style="curly", top=0x8A4A3A),
    dict(skin=0xE3BE9E, hair=0x8A5A2E, style="bob", top=0x6A5A80), dict(skin=0xDCB494, hair=0x33261F, style="beard", top=0x3A4660),
    dict(skin=0xE8C8B0, hair=0xD8D4CC, style="short", top=0x6E4A3E), dict(skin=0xC08A62, hair=0x241C20, style="bun", top=0x7E3A52),
]


# ------------------------------------------------------------------ people
def face(c, p, look=0.0, up=0.0, mood="dead", pale=0.0, wet=0.0, tears=0.0, blink=False, wide=1.0, back=False, t=0.0, mouth=0.0):
    """A blocky head with its chin at (0, 0), 138 tall. Nobody with mood "dead" ever blinks."""
    skin, hair, st = mix(p["skin"], PALE, pale), mix(p["hair"], 0x0C1016, 0.45 * wet), p["style"]
    ex, ey = look * 13, up * 8
    if st == "bob":
        box(c, -92, -148, 184, 150, hair, 40)
    elif st == "pony":
        shape(c, curve([(60, -140), (150, -130), (128, -40), (112, 30), (92, -40), (70, -100)]), hair, 6)
    if st in ("bun", ):
        c.drawCircle(0, -164, 40, fill(INK))
        c.drawCircle(0, -164, 34, fill(hair))
    if back:                                                      # the back of the head: hair, and a bit of neck
        box(c, -74, -138, 148, 138, skin, 30)
        if st == "bald":
            box(c, -76, -84, 152, 50, hair, 20, 5)
        elif st == "cap":
            box(c, -80, -150, 160, 96, hair, 36)
            box(c, -34, -78, 68, 18, mix(hair, 0xFFFFFF, 0.3), 8, 4)
        elif st == "curly":
            for i in range(9):
                c.drawCircle(-76 + 19 * i, -96 - 52 * math.sin(PI * i / 8), 34, fill(INK))
            box(c, -86, -140, 172, 118, hair, 44, 0)
            for i in range(9):
                c.drawCircle(-76 + 19 * i, -96 - 52 * math.sin(PI * i / 8), 28, fill(hair))
        else:
            box(c, -84, -156, 168, {"long": 236, "bob": 160, "beard": 130, "messy": 136}.get(st, 124), hair, 40)
            for i in range(-2, 3):
                c.drawLine(i * 26, -132, i * 30, -62, pen(mix(hair, 0xFFFFFF, 0.13), 5))
        return
    box(c, -74, -138, 148, 138, skin, 30)
    if st == "beard":
        shape(c, poly([(-74, -66), (-74, -20), (-48, 2), (48, 2), (74, -20), (74, -66), (46, -44), (0, -50), (-46, -44)]), hair, 5)
    if st in ("messy", "short", "beard"):
        shape(c, poly([(-80, -78), (-86, -126), (-58, -158), (-24, -152), (6, -168), (34, -152), (66, -156), (86, -122), (80, -78), (62, -106), (26, -98), (-8, -112), (-48, -100)])
              if st == "messy" else poly([(-80, -86), (-82, -130), (-54, -154), (54, -154), (82, -130), (80, -86), (62, -112), (-62, -112)]), hair, 5)
    elif st == "bald":
        for k in (-1, 1):
            box(c, k * 76 - 10, -96, 20, 48, hair, 9, 5)
    elif st == "cap":
        box(c, -80, -156, 160, 52, hair, 28)
        box(c, -92, -116, 184, 20, mix(hair, INK, 0.3), 10, 5)
    elif st == "curly":
        for r, col in ((31, INK), (25, hair)):
            for i in range(8):
                c.drawCircle(-77 + 22 * i, -118 - 34 * math.sin(PI * i / 7), r, fill(col))
    else:                                                         # a parting
        shape(c, poly([(-80, -70), (-84, -130), (-48, -156), (48, -156), (84, -130), (80, -70), (64, -104), (14, -122), (-30, -106), (-62, -96)]), hair, 5)
    dead = mood == "dead"
    for k in (-1, 1):
        px, py = k * 32 + ex * 0.7, -62 + ey * 0.5
        if dead:                                                  # dark rings
            c.drawOval(rect(px - 25, py - 25, 50, 56), fill(mix(skin, 0x2A2440, 0.55), 0.75))
        if blink:
            c.drawLine(px - 15, py + 3, px + 15, py + 3, pen(INK, 7))
            continue
        big = dead or mood == "shock"
        rx, ry = (18.5, 22.5) if big else (15, 19)
        c.drawOval(rect(px - rx, py - ry, 2 * rx, 2 * ry), fill(0xFFFFFF))
        c.drawOval(rect(px - rx, py - ry, 2 * rx, 2 * ry), pen(INK, 4.5))
        r = 6.2 * wide if big else 9.5
        qx, qy = px + ex * (0.62 if dead else 0.42), py + ey * 0.6
        c.drawCircle(qx, qy, r, fill(INK))
        if not dead:
            c.drawCircle(qx - r * 0.35, qy - r * 0.4, r * 0.32, fill(0xFFFFFF))
        if tears > 0.01:
            c.drawArc(rect(px - rx, py - ry, 2 * rx, 2 * ry), 25, 130, False, pen(0x9FE0FF, 7, tears))
            v = clamp(tears * 1.2 - 0.2)
            c.drawLine(px + k * 3, py + 20, px + k * 7, py + 20 + 44 * v, pen(0xBFEaFF, 8, 0.85 * v))
            c.drawCircle(px + k * 7, py + 22 + 44 * v, 7, fill(0xD8F4FF, v))
    if not dead:
        inner, outer = {"shock": (-102, -96), "sad": (-100, -86)}.get(mood, (-92, -92))
        for k in (-1, 1):
            c.drawLine(k * 46 + ex * 0.6, outer, k * 18 + ex * 0.6, inner, pen(mix(hair, INK, 0.3), 7))
    mx = ex * 0.6
    if dead:
        c.drawLine(mx - 17, -22, mx + 17, -22, pen(INK, 6))
    elif mood == "shock":
        c.drawOval(rect(mx - 12, -34, 24, 22), fill(0x5A1620))
        c.drawOval(rect(mx - 12, -34, 24, 22), pen(INK, 5))
    elif mood == "sad":
        c.drawArc(rect(mx - 18, -30, 36, 22), 205, 130, False, pen(INK, 6))
    else:
        c.drawArc(rect(mx - (26 if mood == "smile" else 18), -48, 52 if mood == "smile" else 36, 30), 25, 130, False, pen(INK, 6))
    if wet > 0.01:                                                # strands stuck to the face, and drops
        for x0, x1, y1 in ((-62, -56, -18), (-44, -50, -72), (58, 62, -10), (40, 50, -64)):
            c.drawPath(curve([(x0, -122), (x0 + 4, (y1 - 122) / 2), (x1, y1)]), pen(hair, 8, wet))
        for i in range(5):
            v = (t * 0.5 + i * 0.37) % 1
            c.drawCircle((-62, -6, 5, 60, 65)[i], -110 + 108 * v * v, 5, fill(0xCFEcFF, 0.85 * wet * min(1, 6 * (1 - v))))


def rider(c, x, y, s, p, turn=1.0, tilt=0.0, body=True, arms=((8, 2), (8, 2)), **q):
    """Head and shoulders, chin at (x, y). turn: 0 is the back of the head, 1 is the face."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if p["style"] == "long" and turn >= 0.5:                      # long hair falls behind the shoulders
        box(c, -96, -150, 192, 300, mix(p["hair"], 0x0C1016, 0.45 * q.get("wet", 0)), 40)
    if body:
        top = mix(p["top"], 0x10141E, 0.35 * q.get("wet", 0))
        if p.get("hood"):
            box(c, -78, -26, 156, 60, mix(top, INK, 0.25), 28)
        for k, (a, b) in ((-1, arms[0]), (1, arms[1])):
            limb(c, D.bend(k * 76, 36, k, a, b), 46, top)
        box(c, -76, 2, 152, 200, top, 22)
        if turn > 0.5:
            c.drawLine(0, 12, 0, 196, pen(mix(top, INK, 0.4), 5))
            if p.get("hood"):
                for k in (-1, 1):
                    c.drawLine(k * 20, 14, k * 23, 66, pen(0xF1ECE0, 6))
    c.rotate(tilt)
    c.save()
    c.scale(max(0.12, abs(math.cos(PI * turn))), 1)
    face(c, p, back=turn < 0.5, **q)
    c.restore()
    c.restore()


def big(c, name, draw, k=2):
    """A still picture kept at twice the size, so the camera can go close."""
    def go(q):
        q.scale(k, k)
        draw(q)
    im = pic(name, go, W * k, H * k)
    c.drawImageRect(im, rect(0, 0, W, H), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kNone))


def rain(c, t, a=0.4, n=130, slant=0.12, seed=1, fast=2300, size=1.0):
    r = np.random.default_rng(seed).random((n, 4))
    for x, y, v, w in r:
        sp = fast * (0.75 + 0.5 * v)
        L = 70 * size * (0.6 + v)
        yy = (y * 2300 + t * sp) % 2300 - 200
        xx = x * 1500 - 210 - slant * (yy - 900)
        c.drawLine(xx, yy, xx - slant * L, yy + L, pen(0xBFD4F2, (1.5 + 2 * w) * size, a * (0.4 + 0.6 * w)))


def splashes(c, t, y0, y1, n=46, a=0.5):
    for i, (x, y, p) in enumerate(np.random.default_rng(6).random((n, 3))):
        q = (t * 2.6 + p) % 1
        k = int(t * 2.6 + p)
        xx, yy = (x + 0.383 * k) % 1 * W, y0 + (y1 - y0) * ((y + 0.618 * k) % 1)
        c.drawOval(rect(xx - 22 * q, yy - 6 * q, 44 * q, 12 * q), pen(0xBFD4F2, 2.5, a * (1 - q)))


def led(c, x, y, s, txt, col=AMBER, w=430, a=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    box(c, -w / 2, -64, w, 128, 0x0B0B0F, 14, 9)
    glow(c, 0, 0, w * 0.75, col, 0.28 * a, 0.5)
    if ":" in txt:
        D.digits(c, 0, 0, 82, txt, a, col)
    else:
        f = V.font("cap", 70)
        f.setScaleX(min(1, (w - 50) / f.measureText(txt)))
        c.drawString(txt, -f.measureText(txt) / 2, 25, f, skia.Paint(Color=rgb(col, a), AntiAlias=True))
    for i in range(int(w / 9)):                                   # the dots
        c.drawLine(-w / 2 + 8 + i * 9, -56, -w / 2 + 8 + i * 9, 56, pen(0x0B0B0F, 2, 0.55))
    c.restore()


# ------------------------------------------------------------------ the bus, from the pavement
BUS, BUSY = 1.15, 227                                              # its size on the screen, and where its roof is
LEN, PITCH, DOOR = 3130, 276, 1550                                # its front is at x = 0; the door's middle
WIN = [290 + PITCH * i for i in range(4)] + [1736 + PITCH * i for i in range(5)]


def bus_body(c):
    """Everything but the glass. 3200 x 1000, the roof at y = 40, the road at y = 900."""
    c.translate(20, 0)
    with light(0.62, 0.62, 0.72):
        p = skia.Path()
        p.addRoundRect(rect(0, 40, LEN, 780), 70, 70)
        shape(c, p, 0xB4262C, 11)
        c.drawRect(rect(8, 560, LEN - 16, 34), fill(0xEDE3CC))
        c.drawRect(rect(8, 96, LEN - 16, 12), fill(0x7E161C))
        c.drawRect(rect(10, 770, LEN - 20, 44), fill(0x2B2A33))
        for x in (560, 1990, 2600):
            box(c, x, 640, 230, 96, 0x9E1F26, 8, 5)
        for x in WIN:
            box(c, x - 14, 146, 268, 388, 0x1A1B24, 34, 0)
        box(c, 36, 146, 226, 420, 0x1A1B24, 40, 0)
        for x in (420, 2420):
            c.drawArc(rect(x - 128, 690, 256, 256), 180, 180, True, fill(INK))
        box(c, 1382, 128, 336, 690, 0x1A1B24, 16, 8)
    clear = skia.Paint(BlendMode=skia.BlendMode.kClear, AntiAlias=True)
    for x in WIN:
        c.drawRoundRect(rect(x, 160, 240, 360), 24, 24, clear)
    c.drawRoundRect(rect(50, 160, 198, 392), 30, 30, clear)
    c.drawRect(rect(1398, 146, 304, 660), clear)


def bus(c, x, y, s, t, seats, doors=0.0, roll=0.0, look=None, on=1.0, inside=None):
    """seats: who is at each of the 9 windows, (person, extra) or None. doors: 0 shut, 1 open. look(screen x) aims the eyes."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    lamp = [k * on for k in (0.98, 1.0, 0.86)]
    with light(*lamp):
        c.drawRect(rect(40, 150, LEN - 90, 640), fill(0xD9DCC0))
        c.drawRect(rect(40, 150, LEN - 90, 26), fill(0xFFFFF0))
        c.drawRect(rect(50, 160, 198, 392), fill(0x4A4C48))        # the driver's seat, and nobody in it
        box(c, 130, 330, 110, 260, 0x2A2C38, 22, 6)
        c.drawOval(rect(44, 440, 60, 120), pen(INK, 12))
    for i, wx in enumerate(WIN):
        sx = x + s * (wx + 120)
        if not -260 < sx < W + 260:
            continue
        c.save()
        c.clipRect(rect(wx, 160, 240, 360))
        far = RIDERS[(i * 7 + 3) % 10]
        with light(*[k * 0.62 for k in lamp]):                     # the row behind
            rider(c, wx + 206, 380, 0.92, far, look=look(sx) if look else 0, pale=0.6)
        if seats[i]:
            who, q = seats[i]
            with light(*lamp):
                rider(c, wx + 106, 452, 1.42, who, look=look(sx) if look else 0, t=t, **{"pale": 0.55, **q})
        c.restore()
    c.save()                                                      # what is behind the doors
    c.clipRect(rect(1398, 146, 304, 660))
    with light(*lamp):
        c.drawRect(rect(1398, 146, 304, 520), fill(0xC9CDB4))
        for j in range(3):
            c.drawRect(rect(1398, 640 + j * 56, 304, 56), fill((0x8A8C86, 0x74766F, 0x5C5E5A)[j]))
            c.drawRect(rect(1398, 640 + j * 56, 304, 9), fill(0xE8C22E))
        c.drawLine(1480, 146, 1480, 700, pen(INK, 24))
        c.drawLine(1480, 146, 1480, 700, pen(0xF0C22E, 14))
        if inside:
            inside(c)
    c.restore()
    c.drawImage(pic("bus", bus_body, 3200, 1000), -20, 0)
    for k in (0, 1):                                              # two door leaves, folding away
        w = 152 * (1 - 0.86 * doors)
        x0 = 1398 if k == 0 else 1702 - w
        with light(0.62, 0.62, 0.72):
            if doors > 0.6:
                box(c, x0, 146, w, 660, 0x7E161C)
            else:
                c.drawRect(rect(x0, 146, w, 660), pen(0x7E161C, 26))
                c.drawRect(rect(x0, 590, w, 216), fill(0x7E161C))
                c.drawRect(rect(x0, 146, w, 660), pen(INK, 8))
                c.drawRect(rect(x0 + 12, 158, max(0, w - 24), 420), fill(0xBFD8E8, 0.13))
    for wx in WIN + [30]:                                         # light on the glass
        c.drawPath(poly([(wx + 30, 520), (wx + 110, 160), (wx + 150, 160), (wx + 70, 520)]), skia.Paint(Color=rgb(0xE8F4FF, 0.10), AntiAlias=True))
    led(c, DOOR, 88, 0.72, "LAST BUS", w=440, a=on)
    for wx in (420, 2420):
        c.drawCircle(wx, 820, 104, fill(INK))
        c.drawCircle(wx, 820, 56, fill(0x3A3D48))
        for i in range(5):
            a = roll + i * 2 * PI / 5
            c.drawCircle(wx + 34 * math.cos(a), 820 + 34 * math.sin(a), 8, fill(0x8A8E9A))
    glow(c, 6, 690, 260, 0xFFF0C0, 0.9 * on)
    c.drawRoundRect(rect(-4, 650, 40, 74), 14, 14, skia.Paint(Color=rgb(0xFFFBE6, on), AntiAlias=True))
    c.drawPath(poly([(0, 660), (0, 720), (-1000, 940), (-1000, 640)]), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 0), (-900, 0)], [rgb(0xFFF0C0, 0.45 * on), rgb(0xFFF0C0, 0)])))
    c.restore()


def night_road(c):
    D.down(c, 0, 0, W, 1240, 0x05070F, 0x16203A)
    with light(0.13, 0.17, 0.30):
        for x, h in ((-60, 520), (180, 700), (430, 460), (700, 640), (930, 540)):
            box(c, x, 1230 - h - 260, 236, h + 260, 0x8A93A6, 3, 7)
            for i in range(3):
                for j in range(6):
                    c.drawRect(rect(x + 30 + i * 66, 1000 - h + j * 96, 38, 56), fill(0x2C3448))
    for x, y in ((276, 396), (796, 552)):
        c.drawRect(rect(x, y, 38, 56), fill(0xE8B860, 0.5))
    D.down(c, 0, 1180, W, 250, 0x10141F, 0x1B2030)
    c.drawRect(rect(0, 1424, W, 16), fill(0x5A6070))
    D.down(c, 0, 1440, W, 480, 0x2A2F3E, 0x12151F)
    for i in range(-3, 9):
        c.drawLine(MID + (i - 2.5) * 190, 1440, MID + (i - 2.5) * 330, 1920, pen(0x0C0F18, 5))
    c.drawLine(0, 1580, W, 1580, pen(0x0C0F18, 5))


def stop_pole(c, x, y, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawLine(0, 0, 0, -760, pen(INK, 30))
    c.drawLine(0, 0, 0, -760, pen(0x8A909E, 17))
    box(c, -88, -800, 176, 176, 0xE9E4D6, 14, 8)
    box(c, -76, -788, 152, 82, RED, 8, 0)
    f = V.font("cap", 46)
    for w, yy, col in (("BUS", -730, 0xFFFFFF), ("STOP", -650, 0x20222E)):
        c.drawString(w, -f.measureText(w) / 2, yy, f, fill(col))
    c.restore()


# ------------------------------------------------------------------ inside the bus, down the aisle
EYE = 640
ROWS = [1.30, 0.94, 0.68, 0.49, 0.355]
PLACE = (-318, -156, 156, 318)
CAST = [[3, 0, 5, 2], [4, 6, 1, 9], [8, 2, 7, 3], [1, 5, 0, 6], [9, 7, 4, 8]]


def shell(front):
    """The empty bus. front: looking towards the windscreen."""
    def go(c):
        def at(x, y, s):
            return MID + x * s, EYE + y * s
        c.clear(rgb(0x04050A))
        n, f = 2.3, 0.26
        with light(*TUBE):
            for (x0, y0), (x1, y1), col in (((-440, -560), (440, -560), 0xC9CDC4), ((-440, 760), (440, 760), 0x565B66)):
                c.drawPath(poly([at(x0, y0, n), at(x1, y1, n), at(x1, y1, f), at(x0, y0, f)]), fill(col))
            for k in (-1, 1):
                c.drawPath(poly([at(k * 440, -560, n), at(k * 440, 760, n), at(k * 440, 760, f), at(k * 440, -560, f)]), fill(0xA9B0A8))
                c.drawPath(poly([at(k * 440, 200, n), at(k * 440, 760, n), at(k * 440, 760, f), at(k * 440, 200, f)]), fill(0x7F2A30))
                s = n
                while s > f * 1.2:                                # windows, black with night
                    a, b = s, s * 0.80
                    c.drawPath(poly([at(k * 440, -360, a), at(k * 440, 170, a), at(k * 440, 170, b), at(k * 440, -360, b)]), fill(0x0A1222))
                    c.drawPath(poly([at(k * 440, -360, a), at(k * 440, 170, a), at(k * 440, 170, b), at(k * 440, -360, b)]), pen(INK, 5 * a))
                    s *= 0.72
                c.drawLine(*at(k * 440, -560, n), *at(k * 440, -560, f), pen(INK, 5))
                c.drawPath(poly([at(k * 120, -555, n), at(k * 210, -555, n), at(k * 210, -555, f), at(k * 120, -555, f)]), fill(0xFFFFFF))
            c.drawPath(poly([at(-70, 758, n), at(70, 758, n), at(70, 758, f), at(-70, 758, f)]), fill(0x3E424C))
            x0, y0 = at(-440, -560, f)
            x1, y1 = at(440, 760, f)
            c.drawRect(rect(x0, y0, x1 - x0, y1 - y0), fill(0x8F968E))
            a, b = at(-380, -420, f), at(380, 210, f)
            c.drawRect(rect(*a, b[0] - a[0], b[1] - a[1]), fill(0x0A1222))
            c.drawRect(rect(*a, b[0] - a[0], b[1] - a[1]), pen(INK, 4))
            if front:                                             # nobody is driving
                box(c, *at(120, 60, f), 200 * f, 420 * f, 0x23252F, 8, 3)
                c.drawOval(rect(*at(130, 130, f), 180 * f, 90 * f), pen(INK, 4))
        for k in (-1, 1):
            for s in (1.6, 1.1, 0.78, 0.55, 0.4):
                glow(c, MID + k * 165 * s, EYE - 540 * s, 330 * s, 0xE8FFF0, 0.32)
    return go


def seat_back(c, s, side):
    x = MID + side * 237 * s
    c.save()
    c.translate(x, EYE + 480 * s)
    c.scale(s, s)
    box(c, -172, 34, 344, 620, SEAT, 34, 8)
    for i in range(5):
        for j in range(6):
            c.drawCircle(-130 + i * 65, 100 + j * 70, 9, fill((0xE8B83A, 0xB4262C)[(i + j) % 2]))
    c.drawLine(-120, 20, 120, 20, pen(INK, 32))
    c.drawLine(-120, 20, 120, 20, pen(0xE8B83A, 20))
    c.restore()


def cabin_rows(c, rows, turn=1.0, swap=None, t=0.0, look=0.0):
    """swap: {(row, place): (person or None, extra)}. turn: a number, or a function of (row, place)."""
    for r in sorted(rows, reverse=True):
        s = ROWS[r]
        dim = 0.55 + 0.45 * min(1, s)
        for side in (-1, 1):
            for j in ((0, 1) if side < 0 else (3, 2)):
                who, q = (swap or {}).get((r, j), (RIDERS[CAST[r][j]], {}))
                if who:
                    with light(*[k * dim for k in TUBE]):
                        rider(c, MID + PLACE[j] * s, EYE + (480 + (CAST[r][j] % 3) * 9) * s, s, who, turn(r, j) if callable(turn) else turn, t=t,
                              **{"pale": 0.55, "look": look, **q})
            with light(*[k * dim * 0.85 for k in TUBE]):
                seat_back(c, s, side)


def straps(c, t, a=1.0):
    for s in (0.42, 0.6, 0.86):
        for k in (-1, 1):
            c.save()
            c.translate(MID + k * 92 * s, EYE - 556 * s)
            c.scale(s, s)
            c.rotate(6 * a * math.sin(t * 2.2 + s * 3))
            c.drawLine(0, 0, 0, 120, pen(INK, 15))
            c.drawLine(0, 0, 0, 120, pen(0x5A5E6A, 8))
            c.drawPath(poly([(0, 118), (34, 178), (-34, 178)]), pen(INK, 22))
            c.drawPath(poly([(0, 118), (34, 178), (-34, 178)]), pen(0xE8B83A, 12))
            c.restore()


# ------------------------------------------------------------------ inside the bus, the seat Josh takes
def pair_back(c):
    with light(*[k * 0.62 for k in TUBE]):
        D.down(c, 0, 0, W, 900, 0xB9BFB6, 0x8A9189)
        c.drawRect(rect(0, 96, W, 42), fill(0xFFFFFF))
        for x, i in ((110, 4), (330, 2), (560, 8), (790, 7)):
            rider(c, x, 540, 0.86, RIDERS[i], pale=0.6)
        box(c, -60, 560, 520, 500, SEAT, 40, 9)
        box(c, 470, 560, 440, 500, SEAT, 40, 9)
        for x, i in ((215, 9), (690, 5)):
            rider(c, x, 650, 1.12, RIDERS[i], pale=0.6)
    glow(c, 480, 116, 640, 0xE8FFF0, 0.4, 0.5)
    with light(*[k * 0.86 for k in TUBE]):
        for x in (96, 524):
            box(c, x, 690, 420, 1300, SEAT, 54, 11)
            for i in range(6):
                for j in range(9):
                    c.drawCircle(x + 50 + i * 64, 760 + j * 80, 9, fill((0xE8B83A, 0xB4262C)[(i + j) % 2]))
        c.drawPath(poly([(948, 0), (W, 0), (W, H), (948, H)]), fill(0xA9B0A8))
        c.drawPath(poly([(948, 1010), (W, 1090), (W, H), (948, H)]), fill(0x7F2A30))
        c.drawLine(948, 0, 948, H, pen(INK, 9))
    c.drawPath(poly([(976, 250), (W + 20, 180), (W + 20, 1050), (976, 960)]), fill(0x0A1222))
    c.drawPath(poly([(976, 250), (W + 20, 180), (W + 20, 1050), (976, 960)]), pen(INK, 14))


def pair(c, t, josh=None, other=None, who=WOMAN):
    """Josh by the aisle, and whoever is by the window."""
    big(c, "pair", pair_back)
    c.save()                                                      # street lights going past
    c.clipPath(poly([(983, 258), (W, 190), (W, 1040), (983, 952)]))
    v = (t * 0.9) % 1
    glow(c, 960 + 200 * v, 430, 150, 0xFFC870, 0.7 * math.sin(PI * v))
    for i in range(9):
        y = 260 + (i * 97 + t * (60 + 13 * i)) % 760
        c.drawLine(990 + i * 10, y, 986 + i * 10, y + 34, pen(0xBFD4F2, 4, 0.5))
    c.restore()
    with light(*TUBE):
        b = 2 * math.sin(t * 2.1)
        if other is not None:
            rider(c, 735, 1010, 1.95, who, t=t, **{"pale": 0.6, "wet": 1.0, "arms": ((6, -14), (6, -14)), **other})
        if josh is not None:
            josh = dict(josh)
            dy = josh.pop("dy", 0)
            rider(c, 306, 1030 + b * (josh.get("mood") != "dead") + dy, 1.95, JOSH, t=t, **josh)


# ------------------------------------------------------------------ out of the window
def home(c, x, w, h, wall, roof, door, lit=False):
    """A terraced house standing at y = 1080."""
    y = 1080
    box(c, x + w * 0.74, y - h - 170, w * 0.12, 150, 0x7A4A40, 3, 6)
    box(c, x, y - h, w, h, wall, 2, 7)
    for i in range(1, int(h / 30)):
        c.drawLine(x + 5, y - h + i * 30, x + w - 5, y - h + i * 30, pen(mix(wall, INK, 0.22), 3))
    shape(c, poly([(x - 16, y - h), (x + 40, y - h - 120), (x + w - 40, y - h - 120), (x + w + 16, y - h)]), roof, 7)
    for k in (0.12, 0.58):
        box(c, x + w * k, y - h + 50, w * 0.28, 130, 0xE4DECF, 4, 6)
        c.drawRect(rect(x + w * k + 11, y - h + 61, w * 0.28 - 22, 108), fill(0x20283C))
    box(c, x + w * 0.10, y - 225, w * 0.24, 225, door, 4, 7)
    c.drawCircle(x + w * 0.29, y - 108, 7, fill(0xE8C22E))
    if not lit:
        box(c, x + w * 0.46, y - 230, w * 0.44, 160, 0xE4DECF, 4, 7)
        c.drawRect(rect(x + w * 0.46 + 13, y - 217, w * 0.44 - 26, 134), fill(0x20283C))


HOUSES = [(1250, 400, 520, 0x9FA9A3, 0x4B4657, 0x6D3F3A), (1690, 420, 560, 0xB79E86, 0x5A3F3C, 0x3F5A6B), (2150, 390, 500, 0x93A0B5, 0x3E475C, 0x55613F), (2580, 420, 540, 0xA88C8C, 0x4B4657, 0x3A4A7A)]
MUMS = 3080                                                       # where Josh's house starts
MORE = [(3640, 400, 530, 0x9FA9A3, 0x4B4657, 0x6D3F3A), (-900, 420, 560, 0xB79E86, 0x5A3F3C, 0x3F5A6B), (-1340, 400, 520, 0x93A0B5, 0x3E475C, 0x55613F)]


def mums_window(c, x, y, w, h, t, near=False):
    """The one lit window, and who is in it."""
    glow(c, x + w / 2, y + h / 2, w * 1.5, 0xFFC860, 0.55)
    box(c, x - w * 0.05, y - w * 0.05, w * 1.1, h + w * 0.1, 0xF4EBD6, 5, w * 0.022)
    c.save()
    c.clipRect(rect(x, y, w, h))
    D.down(c, x, y, w, h, 0xFFDF9A, 0xF0B050)
    s = w / 620
    box(c, x + w * 0.08, y + h * 0.10, w * 0.20, h * 0.26, 0xB5703A, 4, 5 * s)
    c.drawCircle(x + w * 0.83, y + h * 0.22, 52 * s, fill(INK))                # the clock says quarter to one
    c.drawCircle(x + w * 0.83, y + h * 0.22, 43 * s, fill(0xFFF8E4))
    for a, n in ((22, 22), (270, 34)):
        a = math.radians(a)
        c.drawLine(x + w * 0.83, y + h * 0.22, x + w * 0.83 + n * s * math.sin(a), y + h * 0.22 - n * s * math.cos(a), pen(INK, 7 * s))
    with light(1.0, 0.9, 0.78):
        rider(c, x + w * 0.5, y + h * 0.66, 1.55 * s, MUM, mood="sad", look=0.75 * math.sin(t * 0.9), up=-0.1, blink=(t * 0.4) % 1 > 0.95, t=t, arms=((30, 158), (8, 2)))
        px, py = D.bend(-76, 36, -1, 30, 158)[-1]
        B.fingers(c, x + w * 0.5 + px * 1.55 * s, y + h * 0.66 + py * 1.55 * s, 0.62 * s, 6, 4, MUM["skin"], 60, 30, 1, 9)
    for k, a in ((0, 1), (1, -1)):                                # curtains, held open
        xx = x + k * w
        shape(c, curve([(xx, y), (xx + a * w * 0.16, y), (xx + a * w * 0.12, y + h * 0.5), (xx + a * w * 0.04, y + h), (xx, y + h)]), 0xC25A4A, 6 * s)
    c.restore()
    if near:
        c.drawLine(x, y + h, x + w, y + h, pen(INK, 12))


def glass(c, t, speed=1.0, a=0.55):
    """Rain on the inside view of a window: drops that sit, and drops that run."""
    r = np.random.default_rng(12).random((74, 3))
    for x, y, z in r:
        q = 3 + 7 * z
        c.drawCircle(110 + 860 * x, 250 + 1020 * y, q, fill(0xCFE2FF, 0.16 * a / 0.55))
        c.drawCircle(110 + 860 * x - q * 0.3, 250 + 1020 * y - q * 0.3, q * 0.35, fill(0xFFFFFF, 0.6 * a))
    for i in range(16):
        v = (t * (0.35 + 0.05 * (i % 5)) + i * 0.377) % 1
        x = 130 + (i * 263) % 840
        y = 230 + 1080 * v
        x2 = x - 60 * speed * v
        c.drawPath(curve([(x2 + 26 * speed, y - 130), (x2 + 12 * speed + 5, y - 60), (x2, y)]), pen(0xCFE2FF, 4, 0.3 * a / 0.55))
        c.drawCircle(x2, y, 8, fill(0xE8F2FF, a))


def frame(c):
    """The wall of the bus around a window 100..980 x 230..1300."""
    with light(*[k * 0.5 for k in TUBE]):
        c.drawRect(rect(-100, -100, W + 200, H + 200), fill(0xA9B0A8))
        c.drawRect(rect(-100, 1420, W + 200, 700), fill(0x7F2A30))
        c.drawLine(-100, 1420, W + 100, 1420, pen(INK, 10))
        c.drawRoundRect(rect(66, 196, 948, 1138), 74, 74, fill(INK))
        c.drawRoundRect(rect(78, 208, 924, 1114), 64, 64, fill(0x2A2C36))
        c.drawRoundRect(rect(96, 226, 888, 1078), 52, 52, fill(INK))
    c.drawRoundRect(rect(102, 232, 876, 1066), 48, 48, skia.Paint(BlendMode=skia.BlendMode.kClear, AntiAlias=True))


def view(c, t, pos, reflect=None):
    """The street through the window. pos is how far the bus has gone; the stop is at 0, Josh's house at MUMS."""
    D.down(c, 0, 200, W, 900, 0x070B18, 0x223052)
    c.save()
    c.translate(MID - pos * 0.35, 0)
    with light(0.11, 0.15, 0.27):
        for i in range(-3, 12):
            D.bare_tree(c, i * 260, 1080, 1.9 + 0.4 * (i % 3), i % 4 + 3)
    c.restore()
    c.save()
    c.translate(MID - pos, 0)
    with light(0.21, 0.26, 0.42):
        c.drawRect(rect(pos - 900, 1076, 1800, 60), fill(0x9A9AA0))
        c.drawRect(rect(pos - 900, 1136, 1800, 14), fill(0xC4C4C6))
        c.drawRect(rect(pos - 900, 1150, 1800, 300), fill(0x4A4D58))
        for q in HOUSES + MORE:
            if abs(q[0] + q[1] / 2 - pos) < 900:
                home(c, *q)
    if abs(MUMS + 230 - pos) < 950:
        with light(0.34, 0.38, 0.52):
            home(c, MUMS, 470, 560, 0xC7B08A, 0x6A3A34, 0x2F6FB0, True)
        mums_window(c, MUMS + 210, 838, 224, 176, t)
        glow(c, MUMS + 100, 820, 120, 0xFFC860, 0.6)
        c.drawPath(poly([(MUMS + 215, 1078), (MUMS + 430, 1078), (MUMS + 520, 1300), (MUMS + 130, 1300)]), fill(0xFFC860, 0.18))
    if abs(pos) < 900:                                            # his stop
        glow(c, 0, 830, 560, 0xCFE4FF, 0.35)
        with light(0.62, 0.66, 0.78):
            box(c, -330, 690, 480, 34, 0x3A5268, 10, 8)
            for x in (-316, 120):
                box(c, x, 720, 18, 400, 0x3A5268, 3, 6)
            c.drawRect(rect(-298, 726, 418, 300), fill(0x9FC4E0, 0.20))
            box(c, -270, 1000, 340, 26, 0x8A5A3A, 5, 6)
        with light(0.95, 0.95, 0.95):
            stop_pole(c, 250, 1130, 0.78)
    if abs(1130 - pos) < 900:                                     # his street
        with light(0.85, 0.85, 0.9):
            for x in (1010, 1236):
                box(c, x, 900, 18, 190, 0x20222E, 2, 5)
            box(c, 975, 820, 316, 104, 0xF1EFE6, 6, 8)
            f = V.font("cap", 48)
            c.drawString("ELM ROAD", 1133 - f.measureText("ELM ROAD") / 2, 890, f, fill(0x15161E))
    c.restore()
    for i in range(-2, 9):                                        # lamp posts, nearer, going faster
        x = MID + (i * 900 + 560 - pos) * 1.45
        if -300 < x < W + 300:
            c.drawLine(x, 1330, x, 330, pen(INK, 34))
            c.drawLine(x, 1330, x, 330, pen(0x2C3140, 22))
            glow(c, x - 80, 330, 300, 0xFFD080, 0.7)
            c.drawLine(x, 330, x - 90, 316, pen(0x2C3140, 18))
    rain(c, t, 0.35, 70, 0.5, 5, 1800)
    if reflect:
        c.saveLayerAlpha(rect(0, 0, W, H), 74)
        reflect()
        c.restore()
    glass(c, t)
    c.drawImage(pic("frame", frame), 0, 0)


# ------------------------------------------------------------------ close things
def palm(c, x, y, s, ang, skin, sleeve, close=0.0, thumb=1):
    """An open hand, palm up. close: how far the fingers have folded in."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for g, col in ((10, INK), (0, sleeve)):
        c.drawRoundRect(rect(-70 - g, 90 - g, 140 + 2 * g, 900), 26, 26, fill(col))
    for g, col in ((10, INK), (0, skin)):
        c.drawLine(thumb * 62, 10, thumb * 128, -58, pen(col, 40 + 2 * g))
        for i in range(4):
            n = (92, 116, 108, 80)[i if thumb < 0 else 3 - i] * (1 - 0.45 * close)
            c.drawLine(-60 + 40 * i, -70, -64 + 43 * i, -70 - n, pen(col, 35 + 2 * g))
        c.drawRoundRect(rect(-80 - g, -92 - g, 160 + 2 * g, 196 + 2 * g), 42, 42, fill(col))
    line = pen(mix(skin, INK, 0.35), 5)
    c.drawPath(curve([(-60, -40), (-10, -30), (52, -62)]), line)
    c.drawPath(curve([(-62, -6), (-6, 2), (44, -26)]), line)
    c.drawPath(curve([(thumb * 40, -30), (thumb * 6, 14), (thumb * 14, 84)]), line)
    for i in range(3):
        c.drawLine(-40 + 40 * i, -92, -42 + 42 * i, -130, pen(mix(skin, INK, 0.5), 4))
    c.restore()


def cold_hand(c, x, y, s, ang, skin, sleeve, t=0.0, wet=1.0):
    """A hand from above, fingers first, pressing down on something."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.save()
    c.translate(0, 80)
    for g, col in ((10, INK), (0, sleeve)):
        c.drawRoundRect(rect(-76 - g, 0 - g, 152 + 2 * g, 1500), 26, 26, fill(col))
    c.restore()
    B.fingers(c, 0, 62, 1.45, 0, 4, skin, 74, 31, -1, 8)
    for i in range(4):                                            # nails
        c.drawOval(rect(-76 + 42 * i, -126 - 14 * (1.5 - abs(i - 1.5)), 24, 28), fill(mix(skin, 0x4A5A86, 0.55)))
    for i in range(6):
        c.drawCircle(-60 + 25 * i, -40 + (i * 53) % 90, 7, fill(0xE4F4FF, 0.75 * wet))
    c.restore()


def folded(c, x, y, s, ang):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.drawRect(rect(-76, -50, 164, 116), fill(0, 0.3))
    box(c, -82, -58, 164, 116, B.PAPER, 4, 7)
    c.drawLine(-82, 0, 82, -4, pen(0xA89C78, 5))
    c.drawOval(rect(10, 4, 60, 44), fill(0x8FA0B4, 0.4))
    c.restore()


def paper(c, t, lines, open_, skin, ink=0x1B2450, size=104, face_="shaky", sleeve=0x3D7CC9, bold=3.0, seen=None):
    """A wet note, unfolded and held up in two hands. lines: (words, size)."""
    D.down(c, 0, 0, W, H, 0x0B0F1A, 0x05060B)
    glow(c, 540, 700, 900, 0xD8FFE8, 0.16)
    dx, dy = D.drift(t, 7)
    c.save()
    c.translate(540 + dx, 760 + dy + 700 * (1 - ease(open_, 0, 0.45)) ** 2)
    c.rotate(-2 + 1.2 * math.sin(t * 1.4))
    c.scale(1 + 0.02 * open_, 1 + 0.02 * open_)
    for k in (-1, 1):
        limb(c, [(k * 560, 900), (k * 455, 330)], 170, sleeve, None, 12)
    h = lerp(0.12, 1, ease(open_, 0.3, 0.5))
    c.save()
    c.scale(1, h)
    c.drawRect(rect(-400, -390, 830, 820), fill(0, 0.35))
    c.drawRect(rect(-415, -405, 830, 810), fill(mix(B.PAPER, 0xD8E4E0, 0.3)))
    for i in range(11):
        c.drawLine(-415, -310 + 66 * i, 415, -310 + 66 * i, pen(0x9DB3C9, 3, 0.5))
    for x, y, r in ((270, -300, 90), (-330, 250, 110), (190, 300, 70), (-120, -350, 50)):         # wet patches
        c.drawOval(rect(x - r, y - r * 0.8, 2 * r, 1.6 * r), fill(0x7F92A8, 0.22))
        c.drawOval(rect(x - r, y - r * 0.8, 2 * r, 1.6 * r), pen(0x7F92A8, 4, 0.25))
    c.drawLine(-415, 0, 415, 0, pen(0xA89C78, 5, 0.7))
    lines = [(w, min(z, z * 740 / B.hand(face_, z).measureText(w))) for w, z in lines]
    total = sum(q[1] for q in lines) * 1.12
    y = -total / 2
    for i, (w, sz) in enumerate(lines):
        y += sz * 1.12
        x = -B.hand(face_, sz).measureText(w) / 2
        B.write(c, w, x + 5, y - sz * 0.22 + 7, sz, mix(ink, 0x7F92A8, 0.6), face_, 0.35, bold)         # the ink has run
        B.write(c, w, x, y - sz * 0.22, sz, ink, face_, 1.0, bold)
        for j in range(3):
            xx = x + (0.2 + 0.3 * j) * -2 * x
            c.drawLine(xx, y - sz * 0.2, xx + 3, y - sz * 0.2 + 26 + 13 * ((i + j) % 3), pen(ink, 4, 0.35))
    c.drawRect(rect(-415, -405, 830, 810), pen(INK, 8))
    c.restore()
    for k in (-1, 1):
        B.fingers(c, k * 462, 255 * h + 30, 1.15, -k * 62, 1, skin, 76, 64, 0, 9)
    c.restore()


def phone(c, t, k):
    """Josh's phone. k: how many messages have come up."""
    D.down(c, 0, 0, W, H, 0x10182A, 0x05070D)
    glow(c, 540, 760, 900, 0x9FC8FF, 0.25)
    dx, dy = D.drift(t, 6)
    c.save()
    c.translate(540 + dx, 760 + dy)
    c.rotate(-3)
    limb(c, [(330, 1100), (270, 520)], 220, JOSH["top"], None, 12)
    for i in range(3):
        c.drawLine(-330, 130 + 88 * i, -270, 130 + 88 * i, pen(INK, 88))
        c.drawLine(-330, 130 + 88 * i, -270, 130 + 88 * i, pen(JOSH["skin"], 70))
    box(c, -306, -520, 612, 1080, 0x14161E, 70, 12)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(rect(-280, -494, 560, 1028), 50, 50), True)
    c.drawRect(rect(-280, -494, 560, 1028), fill(0xEAF1F8))
    c.drawRect(rect(-280, -494, 560, 176), fill(0x4A78C8))
    f = V.font("cap", 40)
    c.drawString("12:43", -248, -440, f, fill(0xFFFFFF))
    f = V.font("cap", 62)
    c.drawString("Mum", -f.measureText("Mum") / 2, -350, f, fill(0xFFFFFF))
    for i, (w, me, y) in enumerate((("Where are you love?", 0, -270), ("Last bus. 10 mins x", 1, -100), ("I'll wait up x", 0, 70))):
        p = V.pop(k, i, 0.25)
        if p <= 0:
            continue
        f = V.font("txt", 41)
        n = f.measureText(w) + 56
        x = 256 - n if me else -256
        c.save()
        c.translate(x + (n if me else 0), y + 60)
        c.scale(p, p)
        c.translate(-x - (n if me else 0), -y - 60)
        c.drawRoundRect(rect(x, y, n, 122), 42, 42, fill(0x4AA85A if me else 0xFFFFFF))
        c.drawString(w, x + 28, y + 76, f, fill(0xFFFFFF if me else 0x20222E))
        c.restore()
    c.restore()
    c.drawLine(320, 420, 150, 250, pen(INK, 108))
    c.drawLine(320, 420, 150, 250, pen(JOSH["skin"], 88))
    c.restore()


def bell_wall(c):
    with light(*[k * 0.72 for k in TUBE]):
        D.down(c, 0, 0, W, H, 0xA9B0A8, 0x6E756E)
        c.drawRect(rect(0, 180, 330, 1060), fill(0x0A1222))
        c.drawRect(rect(0, 180, 330, 1060), pen(INK, 14))
        c.drawRect(rect(0, 1330, W, 700), fill(0x7F2A30))
        c.drawLine(0, 1330, W, 1330, pen(INK, 10))
        c.drawLine(600, -50, 600, H + 50, pen(INK, 108))
        c.drawLine(600, -50, 600, H + 50, pen(0xF0C22E, 84))
        c.drawLine(578, -50, 578, H + 50, pen(0xFFE68A, 14))
        box(c, 470, 520, 260, 360, 0xC22A2E, 46, 12)
        f = V.font("cap", 62)
        c.drawString("STOP", 600 - f.measureText("STOP") / 2, 610, f, fill(0xFFFFFF))


def bell(c, press, lit=0.0):
    big(c, "bell", bell_wall)
    if lit:
        glow(c, 600, 740, 560, 0xFF5040, 0.7 * lit)
    with light(*TUBE):
        c.drawCircle(600, 750, 92, fill(INK))
        c.drawCircle(600, 750 + 8 * press, 78, fill(mix(0xE9E4D6, 0xFF6A50, lit)))
        c.drawArc(rect(540, 690 + 8 * press, 120, 120), 200, 90, False, pen(0xFFFFFF, 8, 0.8))


# ------------------------------------------------------------------ the video
class Film(K.Horror):
    SCRIPT = [
        ("full", "If the last bus is full, and nobody blinks, don't sit down.", 0.75),
        ("sat", "Josh sat down.", 2.5),
        ("time", "It was twelve forty three.", 0.45),
        ("home", "He just wanted to get home.", 0.75),
        ("talk", "Nobody was talking.", 0.4),
        ("phone", "Nobody was on their phone.", 0.8),
        ("wet", "The woman next to him was soaking wet.", 0.7),
        ("rain", "But it had only just started raining.", 2.3),
        ("stop", "Then he saw his stop.", 0.45),
        ("reach", "He reached for the bell.", 0.7),
        ("hand", "A cold hand pushed a note into his palm.", 4.4),
        ("watch", "Josh watched his stop go by.", 0.55),
        ("street", "Then his street.", 0.6),
        ("house", "Then his house.", 0.7),
        ("mum", "His mum was at the window, waiting.", 1.1),
        ("help", "He couldn't help it.", 0.6),
        ("rang", "He rang the bell.", 2.3),
        ("turned", "Every head turned.", 3.0),
        ("out", "The lights went out.", 4.3),
        ("next", "The next night, at twelve forty three, a girl got on the last bus.", 0.45),
        ("again", "It was full.", 0.5),
        ("one", "But there was one seat, next to a boy.", 0.6),
        ("stare", "He was staring straight ahead.", 0.5),
        ("blink", "He wasn't blinking.", 0.9),
        ("push", "And very slowly, he pushed a note into her hand.", 7.1),
    ]
    NUMBERS = {("twelve", "forty", "three"): "12:43"}
    SAY = {"watch": "Josh watched hiz stop go by."}
    START = 0.8
    QUIET = [("sat-0.1", "sat+0.9"), ("rang:bell+0.1", "out:out+3.4"), ("push:hand+0.9", "push:hand+1.6")]
    THUMB = None
    SCENES = [
        ("full", 0, "arrives"), ("sat", -0.12, "sits"), ("sat", 1.75, "leaves"),
        ("time", -0.15, "clock"), ("home", -0.1, "home"), ("talk", -0.15, "talk"),
        ("wet", -0.12, "wet"), ("rain", 2.3, "drip"),
        ("stop", -0.15, "sees"), ("reach", -0.12, "reaches"), ("hand", -0.15, "given"), ("hand", 3.0, "reads"),
        ("watch", -0.15, "passes"), ("mum", 0.75, "waiting"), ("help", -0.1, "aches"), ("rang", -0.12, "rings"),
        ("turned", -0.95, "heads"), ("turned", 2.6, "beside"), ("out", -0.12, "dark"),
        ("next", -0.45, "arrives"), ("again", -0.12, "full_again"), ("one", -0.12, "one_seat"), ("stare", -0.12, "stares"),
        ("push", -0.12, "gives"), ("push", 4.0, "reads2"), ("push", 7.0, "ends"),
    ]

    def __init__(self):
        super().__init__()
        S, E = self.S, self.E
        fix = {"leaves": E["sat"] + 0.75, "drip": E["rain"] + 0.15, "reads": E["hand"] + 0.9, "beside": E["turned"] + 1.45,
               "reads2": E["push"] + 0.95, "ends": E["push"] + 4.0}
        begin = [fix.get(f, a) for a, _, f in self.cuts]
        if begin != sorted(begin):
            raise SystemExit("scenes out of order: %s" % [(round(a, 1), f) for a, (_, _, f) in zip(begin, self.cuts)])
        self.cuts = list(zip(begin, begin[1:] + [self.dur], [q[2] for q in self.cuts]))
        self.go = {f: a for a, _, f in reversed(self.cuts)}       # when each scene starts
        self.next = [a for a, _, f in self.cuts if f == "arrives"][1]
        self.hiss = [self.at("full", "don't") - 0.35, self.next + 2.35]
        self.shut = E["sat"] + 0.8
        self.ding = self.at("rang", "bell")
        self.snap = self.at("turned", "turned") - 0.02
        self.black = self.at("out", "out") + 0.05
        self.back = self.black + 1.35
        self.last = self.go["ends"] + 2.5                         # the doors shut

    @staticmethod
    def alive(t):
        return (t * 0.42 + 0.3) % 1 > 0.955

    # ---------------------------------------------------------- outside
    def arrives(self, c, u, t):
        second = self.now > self.S["out"]
        hiss = self.hiss[second]
        q = self.now - (self.next if second else 0.0)
        stay = MID - DOOR * BUS
        go = 1 - (1 - clamp(q / 2.2)) ** 2.6
        x = lerp(stay + 1400, stay, go)
        doors = ease(self.now, hiss, 0.45)
        on = lerp(0.55, 1, ease(q, 0.0, 0.3)) if not second else 1
        near = ease(self.now, hiss + 0.3, 2.0)
        with cam(c, 540, 860, 1.03 + 0.13 * near, self.now, 3 * (1 - go)):
            c.drawImage(pic("road", night_road), 0, 0)
            seats = [(RIDERS[i], {}) for i in (3, 8, 5, 2, 7, 6, 1, 9, 0)]
            seats[3] = (JOSH, {"pale": 0.6, "wet": 0.8}) if second else (WOMAN, {"wet": 1.0, "pale": 0.65})
            bus(c, x, BUSY, BUS, self.now, seats, doors, -x / (104 * BUS), look=lambda sx: clamp((540 - sx) / 330, -1, 1), on=on)
            for i in range(-1, 12):                               # the windows, on the wet road
                xx = x + BUS * (290 + PITCH * i)
                if -300 < xx < W + 100:
                    c.drawRect(rect(xx, 1262, 250, 170), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 1262), (0, 1430)], [rgb(0xF4F0C8, 0.34 * on), rgb(0xF4F0C8, 0.03)])))
            if doors > 0:                                         # the light falls out of the door
                c.drawPath(poly([(372, 1160), (708, 1160), (860, 1800), (240, 1800)]), skia.Paint(AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22),
                           Shader=skia.GradientShader.MakeLinear([(0, 1190), (0, 1800)], [rgb(0xF4F0C8, 0.5 * doors), rgb(0xF4F0C8, 0.02)])))
            splashes(c, self.now, 1280, 1800)
            who = GIRL if second else JOSH
            step = ease(self.now, self.at("next", "got") - 0.1, 1.1) if second else 0.35 * near
            with light(*[lerp(0.36, 0.72, doors * k) for k in (1, 0.98, 0.85)]):
                self.from_behind(c, lerp(300 if not second else 330, 540, step), lerp(1590, 1300, step), lerp(1.28, 0.98, step), who, self.now, step * (step < 1))
            rain(c, self.now, 0.5, 120)
        if not second and self.now < 0.25:
            c.drawPaint(skia.Paint(Color=rgb(0x010206, 0.35 * (1 - self.now / 0.25))))

    @staticmethod
    def from_behind(c, x, y, s, p, t, walk=0.0):
        """Someone standing with their back to us, feet at (x, y)."""
        c.save()
        c.translate(x, y)
        c.scale(s, s)
        for k in (-1, 1):
            lift = 26 * max(0, k * math.sin(t * 9)) * (walk > 0)
            box(c, k * 34 - 29, -112 - lift, 58, 96, 0x38405C)
            box(c, k * 34 - 34, -26 - lift, 70, 26, 0xE8E4D8, 9)
        c.translate(0, -262)
        for k in (-1, 1):
            limb(c, D.bend(k * 74, 30, k, 8, 4), 42, p["top"], p["skin"])
        box(c, -72, 0, 144, 166, p["top"], 18)
        c.translate(0, 2.5 * math.sin(t * 2.2))
        face(c, p, back=True)
        box(c, -70, -8, 140, 66, mix(p["top"], INK, 0.18), 32)    # hood, down
        c.restore()

    def leaves(self, c, u, t):
        """The doors shut and they all go past, still looking at you."""
        q = self.now - self.shut
        doors = 1 - ease(q, 0.0, 0.3)
        go = clamp((q - 0.45) / 1.6) ** 1.9
        x = MID - DOOR * BUS - 1900 * go
        with cam(c, 540, 850, 1.10, self.now, 14 * math.exp(-abs(q - 0.3) * 14)):
            c.drawImage(pic("road", night_road), 0, 0)
            seats = [(RIDERS[i], {}) for i in (3, 8, 5, 2, 7, 6, 1, 9, 0)]
            seats[3] = (WOMAN, {"wet": 1.0, "pale": 0.65})
            seats[4] = (JOSH, {"pale": 0.0, "mood": "ok", "blink": self.alive(self.now), "tilt": 3})
            bus(c, x, BUSY, BUS, self.now, seats, doors, -x / (104 * BUS), look=lambda sx: clamp((540 - sx) / 330, -1, 1))
            for i in range(-1, 12):
                xx = x + BUS * (290 + PITCH * i)
                if -300 < xx < W + 100:
                    c.drawRect(rect(xx, 1262, 250, 170), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 1262), (0, 1430)], [rgb(0xF4F0C8, 0.34), rgb(0xF4F0C8, 0.03)])))
            splashes(c, self.now, 1280, 1800)
            for i in range(12):                                   # spray off the back wheel
                v = (self.now * 2.4 + i / 12) % 1
                wx = x + BUS * 2420
                if go > 0.01:
                    c.drawCircle(wx + 90 + 190 * v, 1240 - 120 * v + 190 * v * v, 7 * (1 - v) + 2, fill(0xCFE2FF, 0.6 * (1 - v)))
            rain(c, self.now, 0.5, 120)

    # ---------------------------------------------------------- he sits down
    def two(self, c, x, y, z, josh, other=None, who=WOMAN, shake=0.0, t=None):
        with cam(c, x, y, z, self.now, shake):
            pair(c, self.now if t is None else t, josh, other, who)

    def sits(self, c, u, t):
        d = ease(t, 0.0, 0.42)
        b = math.exp(-max(0, t - 0.42) * 7) * math.cos(max(0, t - 0.42) * 22) * (t > 0.42)
        self.two(c, 520, 880, 1.03 + 0.07 * u, dict(mood="ok", dy=-430 * (1 - d) + 24 * b, look=0.8 * ease(t, 0.75, 0.3), blink=self.alive(self.now) or 0.42 < t < 0.52), {}, shake=5 * abs(b))

    def clock(self, c, u, t):
        with cam(c, 540, lerp(760, 700, u), lerp(1.05, 1.22, u), self.now):
            big(c, "shell1", shell(True))
            big(c, "backs", lambda q: cabin_rows(q, range(5), 0.0))
            straps(c, self.now)
            k = self.now > self.at("time", "twelve") - 0.05
            c.drawLine(400, 60, 400, 300, pen(INK, 12))
            c.drawLine(680, 60, 680, 300, pen(INK, 12))
            led(c, 540, 330, 1.15 * (1 + 0.12 * math.exp(-max(0, self.since("time", "twelve")) * 6) * k), "12:43", w=420)

    def home(self, c, u, t):
        phone(c, self.now, 1 + max(0, (t - 0.35) / 0.25) if t < 0.95 else 2 + (t - 0.95) / 0.25)

    def rear(self, c, josh, other, t):
        """Looking back at everyone: Josh in the second row."""
        big(c, "shell0", shell(False))
        big(c, "far", lambda q: cabin_rows(q, (2, 3, 4)))
        cabin_rows(c, (1, ), 1.0, {(1, 1): (JOSH, josh), (1, 0): other}, self.now)
        big(c, "near", lambda q: cabin_rows(q, (0, )))
        straps(c, self.now)

    def talk(self, c, u, t):
        n = self.now
        ph = self.now > self.S["phone"] - 0.1
        look = 0.95 * math.sin(clamp(t / 1.5) * 2 * PI) if not ph else -0.8 * ease(n, self.S["phone"], 0.4) + 1.7 * ease(n, self.at("phone", "phone"), 0.4)
        with cam(c, lerp(540, 470, u), lerp(860, 1000, u), lerp(1.03, 1.42, ease(u, 0, 1)), n):
            self.rear(c, dict(mood="ok", look=look, up=0, pale=0, blink=self.alive(n), tilt=2 * look), (WOMAN, dict(wet=1.0)), t)

    def wet(self, c, u, t):
        n = self.now
        rn = n > self.S["rain"] - 0.1
        up = ease(t, 0.15, 0.4)
        z = lerp(1.05, 1.24, ease(u, 0, 1))
        self.two(c, lerp(520, 640, u), lerp(870, 850, u), z, dict(mood="shock" if rn else "ok", look=0.95 * up, wide=1.2, blink=self.alive(n), tilt=2 * up), {})

    def drip(self, c, u, t):
        """Her sleeve, and the floor."""
        n = self.now
        with cam(c, 540, lerp(700, 860, ease(u, 0, 0.8)), 1.12 + 0.06 * u, n):
            with light(*[k * 0.62 for k in TUBE]):
                D.down(c, 0, 0, W, 1000, 0x2F4A86, 0x1E2F5A)
                D.down(c, 0, 1000, W, 920, 0x6A6E78, 0x3C404A)
                c.drawLine(0, 1000, W, 1000, pen(INK, 12))
                for i in range(9):
                    c.drawLine(540 + (i - 4) * 150, 1000, 540 + (i - 4) * 260, 1920, pen(0x4A4E58, 7))
            w = 190 + 330 * ease(t, 0, 2.4)                        # the puddle grows
            c.drawOval(rect(540 - w, 1190 - w * 0.24, 2 * w, w * 0.48), fill(0x16203A))
            c.drawOval(rect(540 - w, 1190 - w * 0.24, 2 * w, w * 0.48), pen(0x9FC0E8, 5, 0.6))
            glow(c, 470, 1180, w * 0.7, 0xE8FFF0, 0.22, 0.24)
            hx, hy = 540, 640
            for i in range(3):
                q = (t * 1.35 + i / 3) % 1
                x0 = hx - 46 + 44 * i
                if q < 0.42:
                    c.drawCircle(x0, hy + 178 + 8 * q, 13 * q / 0.42, fill(0xD8F0FF, 0.95))
                else:
                    v = (q - 0.42) / 0.3
                    if v < 1:
                        c.drawOval(rect(x0 - 9, hy + 180 + 370 * v * v - 16, 18, 32), fill(0xD8F0FF, 0.95))
                    else:
                        v = (q - 0.72) / 0.28
                        c.drawOval(rect(x0 - 110 * v, 1190 - 26 * v, 220 * v, 52 * v), pen(0xD8F0FF, 6, 1 - v))
            with light(*[k * 0.9 for k in TUBE]):
                B.fingers(c, hx, hy + 6, 1.5, 180, 4, mix(WOMAN["skin"], PALE, 0.65), 78, 32, 1, 9)
                sl = mix(WOMAN["top"], 0x10141E, 0.35)
                box(c, hx - 104, -700, 208, 1310, sl, 26, 14)
                box(c, hx - 112, hy - 96, 224, 66, mix(sl, INK, 0.3), 20, 12)
                for i in range(5):
                    y = (i * 211 + n * 190) % 640 - 30
                    c.drawLine(hx - 78 + 38 * i, y, hx - 78 + 38 * i, y + 46, pen(0xCFE6FF, 7, 0.55))

    # ---------------------------------------------------------- his stop
    def mirror(self, c, **q):
        def go():
            with light(0.9, 1.0, 0.95):
                rider(c, 330, 1130, 2.1, JOSH, t=self.now, **q)
        return go

    def sees(self, c, u, t):
        with cam(c, 540, 800, 1.06 + 0.05 * u, self.now):
            view(c, self.now, lerp(-980, -40, ease(u, 0, 1) * 0.6 + 0.4 * u), self.mirror(c, mood="smile" if u > 0.35 else "ok", look=0.8))

    def reaches(self, c, u, t):
        n = self.now
        k = ease(t, 0.1, 1.0)
        with cam(c, 560, 830, 1.06 + 0.08 * u, n):
            bell(c, 0)
            with light(*TUBE):
                x, y = lerp(980, 720, k), lerp(1560, 960, k)
                limb(c, [(1180, 1900), (x + 60, y + 190)], 150, JOSH["top"], None, 13)
                B.fingers(c, x + 20, y + 110, 1.4, -26, 1, JOSH["skin"], 104, 44, 0, 9)
                B.fingers(c, x + 40, y + 120, 1.25, -26, 3, JOSH["skin"], 22, 40, 0, 9)

    def given(self, c, u, t):
        n = self.now
        hit = self.at("hand", "pushed")
        k = ease(n, self.at("hand", "cold") - 0.1, hit - self.at("hand", "cold") + 0.2)
        off = ease(n, self.at("hand", "palm") + 0.25, 0.7)
        self.exchange(c, u, t, k, off, n - hit - 0.1, WOMAN, JOSH, 1.0)

    def exchange(self, c, u, t, k, off, press, giver, taker, close):
        """giver's cold hand puts a folded note in taker's palm."""
        n = self.now
        jolt = 10 * math.exp(-press * 9) if press > 0 else 0
        with cam(c, 540, 860, 1.05 + 0.10 * u, n, jolt):
            with light(*[q * 0.5 for q in TUBE]):
                D.down(c, 0, 0, W, H, 0x33457A, 0x1C2440)
                for x in (40, 580):
                    box(c, x, 1020, 460, 1100, 0x2C3350, 70, 12)
            glow(c, 540, 800, 800, 0xE8FFF0, 0.20)
            sl = mix(giver["top"], 0x10141E, 0.35)
            with light(*TUBE):
                palm(c, 500, 980, 1.75, -8, taker["skin"], taker["top"], 0.55 * off * close)
                x, y = lerp(1300, 590, k) + 560 * off, lerp(-120, 740, k) - 640 * off
                nx, ny = (x - 84, y + 104) if off <= 0 else (506, 844)
                folded(c, nx, ny, 1.25, -14)
                cold_hand(c, x, y, 1.25, 215, mix(giver["skin"], PALE, 0.7), sl, n)
            for i in range(5):                                    # drops off the cuff
                q = (n * 1.7 + i * 0.21) % 1
                c.drawCircle(x + 60 + 40 * i, y - 60 + 420 * q * q, 7, fill(0xD8F0FF, 0.8 * (1 - q)))

    NOTE1 = [("DON'T RING IT.", 172), ("THEY ONLY NOTICE", 122), ("YOU WHEN YOU", 128), ("GET OFF.", 172)]
    NOTE2 = [("TELL MY MUM", 158), ("I'M SORRY", 172), ("I'M LATE.", 190)]

    def reads(self, c, u, t):
        paper(c, self.now, self.NOTE1, t, JOSH["skin"], sleeve=JOSH["top"])

    def reads2(self, c, u, t):
        paper(c, self.now, self.NOTE2, t, GIRL["skin"], sleeve=GIRL["top"], ink=0x20407A, bold=3.5)

    # ---------------------------------------------------------- it all goes past
    def passes(self, c, u, t):
        n, S = self.now, self.S
        keys = [(self.go["passes"], -420), (S["watch"] + 0.5, -120), (self.E["watch"], 420), (S["street"] + 0.35, 1090), (self.E["street"] + 0.25, 1330),
                (S["house"] + 0.1, 2700), (self.at("house", "house") + 0.1, 3210), (self.go["waiting"], 3300)]
        p = float(np.interp(n, *zip(*keys)))
        w = 0.12                                                  # rounded corners in time
        p = (p + float(np.interp(n - w, *zip(*keys))) + float(np.interp(n + w, *zip(*keys)))) / 3
        z = 1.05 + 0.32 * ease(n, S["house"], 1.6)
        with cam(c, 540, lerp(800, 880, ease(n, S["house"], 1.6)), z, n):
            view(c, n, p, self.mirror(c, mood="sad", look=clamp((MID - 330) / 400), blink=self.alive(n)))

    def waiting(self, c, u, t):
        n = self.now
        x = lerp(330, 130, u)
        with cam(c, 540, 800, 1.04, n):
            with light(0.34, 0.38, 0.52):
                c.drawRect(rect(-100, 0, W + 200, H), fill(0xC7B08A))
                for i in range(40):
                    c.drawLine(-100, i * 48, W + 100, i * 48, pen(0x9A8464, 5))
                    for j in range(9):
                        xx = (j * 150 + 75 * (i % 2) + x) % 1300 - 100
                        c.drawLine(xx, i * 48, xx, i * 48 + 48, pen(0x9A8464, 4))
            mums_window(c, x, 380, 680, 700, n, True)
            rain(c, n, 0.4, 70, 0.3, 5)
            glass(c, n, 0.6, 0.7)
            c.drawImage(pic("frame", frame), 0, 0)

    def aches(self, c, u, t):
        self.two(c, 330, 850, 1.55 + 0.15 * u, dict(mood="sad", look=0.9 - 1.7 * ease(t, 0.8, 0.3), tears=ease(t, 0.1, 1.0), blink=0.72 < t < 0.8), {})

    def rings(self, c, u, t):
        n = self.now
        k = ease(n, self.S["rang"], self.ding - self.S["rang"])
        press = clamp((n - self.ding + 0.06) / 0.06)
        after = n - self.ding
        with cam(c, 590, 790, 1.18 + 0.05 * u, n, 5 * math.exp(-max(0, after) * 12) * (after > 0)):
            bell(c, press, (0.65 + 0.35 * math.exp(-after * 3)) if after > 0 else 0)
            if after > 0:
                for i in range(2):
                    r = 110 + 520 * clamp(after * 1.3 - 0.18 * i)
                    c.drawCircle(600, 750, r, pen(0xFFE0D0, 8, 0.6 * (1 - (r - 110) / 520)))
            with light(*TUBE):
                x, y = lerp(980, 655, k), lerp(1560, 985 - 10 * press, k)
                limb(c, [(1180, 1900), (x + 60, y + 190)], 150, JOSH["top"], None, 13)
                B.fingers(c, x + 20, y + 110, 1.4, -26, 1, JOSH["skin"], 104, 44, 0, 9)
                B.fingers(c, x + 40, y + 120, 1.25, -26, 3, JOSH["skin"], 22, 40, 0, 9)

    # ---------------------------------------------------------- every head
    def heads(self, c, u, t):
        n = self.now
        q = n - self.snap
        v = clamp(q / 0.13)
        z = 1.04 + 0.03 * t + (0.16 * (1 - math.exp(-max(0, q) * 1.3)) + 0.06 * math.exp(-q * 9) if q > 0 else 0)
        with cam(c, 540, lerp(800, 860, clamp(q)), z, n if q < 0 else self.snap):
            big(c, "shell1", shell(True))
            if v <= 0:
                big(c, "backs", lambda k: cabin_rows(k, range(5), 0.0))
            elif v >= 1:
                big(c, "faces", lambda k: cabin_rows(k, range(5), 1.0))
            else:
                cabin_rows(c, range(5), v)
            straps(c, n if q < 0 else self.snap, 0.6)
            c.drawLine(400, 60, 400, 200, pen(INK, 12))
            c.drawLine(680, 60, 680, 200, pen(INK, 12))
            led(c, 540, 230, 1.0, "STOPPING", RED, 460)

    def beside(self, c, u, t):
        """And the one next to him."""
        with cam(c, 540, 830, 1.05 + 0.10 * ease(u, 0, 1), self.snap):
            big(c, "pair", pair_back)
            c.drawPaint(skia.Paint(Color=rgb(0x010206, 0.45)))
            with light(*TUBE):
                rider(c, 540, 1290, 3.9, WOMAN, pale=0.65, wet=1.0, t=self.now, wide=0.8, look=0, tilt=4)

    def dark(self, c, u, t):
        n = self.now
        if n < self.black:
            f = 0.55 if B.flick(n, (self.S["out"] + 0.15, self.S["out"] + 0.42, self.black - 0.12), 0.06) < 1 else 0
            self.two(c, 400, 860, 1.12 + 0.05 * t, dict(mood="shock", look=0, wide=0.7, pale=0.35), dict(look=-1.0), t=self.snap)
            c.drawPaint(skia.Paint(Color=rgb(0x010206, f)))
            return
        q = n - self.back
        on = q >= 0 and not (0.06 < q < 0.16 or 0.24 < q < 0.42)
        if not on:
            c.clear(rgb(0x010206))
            return
        self.two(c, 390, 860, 1.12 + 0.20 * ease(q, 0.5, 2.4), dict(mood="dead", pale=0.6, wet=1.0, wide=0.9), None)
        with cam(c, 390, 860, 1.12 + 0.20 * ease(q, 0.5, 2.4), n):  # all that is left of her
            stain = skia.Path()
            stain.addRoundRect(rect(605, 735, 260, 300), 90, 90)
            stain.addRoundRect(rect(560, 985, 350, 900), 100, 100)
            stain = skia.Op(stain, stain, skia.PathOp.kUnion_PathOp)
            c.drawPath(stain, skia.Paint(Color=rgb(0x070C1C, 0.62), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)))
            for i in range(9):                                    # and it is still running down
                v = (n * 0.22 + i * 0.37) % 1
                x, y = 600 + i * 34, 900 + 480 * v
                c.drawLine(x, y - 46, x, y, pen(0xBFD8F2, 5, 0.35))
                c.drawCircle(x, y, 6, fill(0xE4F2FF, 0.7))

    # ---------------------------------------------------------- the next night
    def full_again(self, c, u, t):
        with cam(c, 540, 880, 1.03 + 0.10 * u, self.now):
            self.rear(c, dict(pale=0.6, wet=1.0), (None, {}), t)

    def one_seat(self, c, u, t):
        n = self.now
        d = ease(n, self.at("one", "seat") + 0.25, 0.45)
        girl = None if d <= 0 else dict(mood="ok", pale=0, wet=0, look=-0.7 * ease(n, self.at("one", "boy") - 0.1, 0.3), blink=self.alive(n), tilt=-2)
        with cam(c, 540, 870, 1.04 + 0.07 * u, n):
            big(c, "pair", pair_back)
            with light(*TUBE):
                if girl:
                    rider(c, 735, 1010 - 560 * (1 - d), 1.95, GIRL, t=n, **girl)
                rider(c, 306, 1030, 1.95, JOSH, t=n, pale=0.6, wet=1.0)

    def stares(self, c, u, t):
        k = ease(self.now, self.S["blink"] - 0.05, 0.12)
        with cam(c, lerp(400, 540, k), 830, 1.12 + 0.05 * u + 0.04 * k, self.now):
            if k < 0.5:
                pair(c, self.now, dict(mood="dead", pale=0.6, wet=1.0), dict(mood="ok", pale=0, wet=0, look=-0.9, tilt=-3, blink=self.alive(self.now)), GIRL)
            else:
                big(c, "pair", pair_back)
                c.drawPaint(skia.Paint(Color=rgb(0x010206, 0.45)))
                with light(*TUBE):
                    rider(c, 540, 1290, 3.7, JOSH, pale=0.6, wet=1.0, t=self.now, wide=0.85)

    def gives(self, c, u, t):
        n = self.now
        a = self.at("push", "slowly") - 0.2
        k = ease(n, a, self.at("push", "hand") - a)
        off = ease(n, self.E["push"] + 0.25, 0.9)
        self.exchange(c, u, t, k, off, -1, JOSH, GIRL, 1.0)

    def ends(self, c, u, t):
        """He never moves. But he can still cry."""
        n = self.now
        if n >= self.last + 0.14:
            c.clear(rgb(0x010206))
            return
        with cam(c, 540, 840, 1.10 + 0.05 * t, n, 0):
            big(c, "pair", pair_back)
            c.drawPaint(skia.Paint(Color=rgb(0x010206, 0.5)))
            with light(*TUBE):
                rider(c, 540, 1290, 3.7, JOSH, pale=0.6, wet=1.0, t=n, wide=0.85, tears=ease(t, 0.25, 1.4))

    # ---------------------------------------------------------- sound
    def sounds(self, m):
        from scipy.signal import butter, sosfilt
        S, E, n = self.S, self.E, m.n
        T = np.arange(n) / SR
        inside = [(self.go["sits"], self.go["leaves"]), (self.go["clock"], self.next), (self.go["full_again"], self.dur)]
        inn = np.zeros(n)
        for a, b in inside:
            inn = np.maximum(inn, ((T >= a) & (T < b)).astype(float))
        live = 1.0 - ((T > self.snap) & (T < self.back)) * 1.0
        live *= T < self.last + 0.1

        def band(x, lo, hi):
            return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
        nz = m.rng.normal(0, 1, n)
        wet = band(nz, 700, 7500) * (0.85 + 0.15 * np.interp(T, np.arange(0, self.dur + 1, 0.3), m.rng.random(int((self.dur + 1) / 0.3) + 1)))
        dull = band(nz, 120, 900)
        m.add(0, (wet * (1 - inn) + 0.10 * wet * inn) * live, 0.040)
        m.add(0, dull * inn * live, 0.045)
        moving = np.interp(T, [0, 2.0, 2.4, self.go["leaves"] + 0.6, self.go["leaves"] + 1.6, self.ding + 0.6, self.ding + 1.6, self.back, self.back + 1, self.next, self.next + 2, self.next + 2.4],
                           [1, 0.5, 0.25, 0.25, 1, 1, 0.3, 0.3, 0.7, 0.9, 0.5, 0.25])
        ph = 2 * PI * np.cumsum(34 + 16 * moving) / SR            # the engine
        eng = np.tanh(1.6 * (np.sin(ph) + 0.6 * np.sin(2 * ph + 0.4) + 0.35 * np.sin(3.02 * ph))) * (0.8 + 0.2 * np.sin(2 * PI * 7.3 * T))
        m.add(0, eng * (0.4 + 0.6 * moving) * live, 0.055)

        def hiss(t, g=0.2, d=0.7):
            u = np.linspace(0, 1, int(d * SR))
            m.add(t, band(m.rng.normal(0, 1, len(u)), 1800, 9000) * np.minimum(1, u * 25) * (1 - u) ** 1.6, g)

        def brakes(t, g=0.05):
            u = np.arange(int(0.8 * SR)) / SR
            m.add(t, np.sin(2 * PI * (2150 * u - 260 * u * u) + 2 * np.sin(2 * PI * 31 * u)) * np.sin(PI * u / 0.8) ** 2, g)

        def slam(t, g=0.4):
            hiss(t - 0.32, 0.13, 0.4)
            m.sfx(t, "door_close_2", g)
            m.sfx(t, "metal_heavy_1", g * 0.5)
            m.thud(t, g, 55)
        for t0, h in ((0, self.hiss[0]), (self.next, self.hiss[1])):
            brakes(t0 + 1.35)
            hiss(h)
            m.sfx(h + 0.15, "door_open_0", 0.18)
        m.thud(self.go["sits"] + 0.42, 0.3, 60)
        m.sfx(self.go["sits"] + 0.38, "cloth_2", 0.3)
        slam(self.shut + 0.3, 0.36)
        for k in range(2):
            m.add(self.go["home"] + 0.35 + 0.6 * k, m.tone(1175 * (1 + 0.335 * k), 0.4, 11, (1, 0.3)), 0.07)

        def drip(t, g=0.2):
            u = np.arange(int(0.16 * SR)) / SR
            m.add(t, np.sin(2 * PI * (620 * u + 3600 * u * u)) * np.exp(-u * 26) * np.minimum(1, u * 700), g)
        t = S["wet"]
        while t < self.go["drip"]:
            drip(t, 0.06)
            t += 0.83
        for i in range(3):
            q = (0.72 - i / 3) % 1 / 1.35
            while self.go["drip"] + q < self.go["sees"]:
                drip(self.go["drip"] + q, 0.24)
                q += 1 / 1.35
        m.riser("reach", self.at("hand", "pushed"), 0.07)
        m.thud(self.at("hand", "pushed") + 0.1, 0.45, 50)
        m.sfx(self.at("hand", "pushed") + 0.05, "cloth_4", 0.3)
        for a in (self.go["reads"], self.go["reads2"]):
            m.sfx(a + 0.25, "ui_scratch_1", 0.10)
            m.sfx(a + 0.3, "cloth_1", 0.22)
        t = self.go["reads"] + 0.6
        while t < S["watch"]:
            m.heart(t, 0.3)
            t += 1.0
        for x in (S["watch"] + 0.7, S["street"] + 0.3, S["house"] + 0.1):
            m.whoosh(x, 0.07)
        t = S["help"]
        while t < self.ding - 0.4:
            m.heart(t, 0.36)
            t += 0.72
        for k, f in enumerate((1318.5, 1046.5)):                  # ding, and then nothing
            m.add(self.ding + 0.24 * k, m.tone(f, 2.2, 2.6, (1, 0.05, 0.45, 0, 0.2)), 0.26)
        brakes(self.ding + 0.75, 0.035)
        for d in (0.0, 0.02, 0.045):                              # every neck in the bus
            m.sfx(self.snap + d, "cloth_%d" % int(d * 100 + 0.5), 0.34)
        m.sfx(self.snap + 0.05, "wood_knock_1", 0.30)
        m.thud(self.snap + 0.06, 0.6, 40)
        self.whine(m, self.snap + 0.5, self.black, 0.012)
        m.heart(self.go["beside"] + 0.25, 0.4)
        m.heart(self.go["beside"] + 1.05, 0.4)
        m.sfx(self.black, "metal_heavy_3", 0.5)
        m.thud(self.black, 0.7, 38)
        m.sfx(self.black + 0.85, "cloth_3", 0.10)
        for d in (0.0, 0.16, 0.42):                               # the tubes come back on
            m.sfx(self.back + d, "ui_toggle_1", 0.35)
            u = np.arange(int(0.14 * SR)) / SR
            m.add(self.back + d, np.sign(np.sin(2 * PI * 100 * u)) * np.exp(-u * 20), 0.05)
        m.sfx(self.at("push", "hand") - 0.1, "cloth_2", 0.22)
        m.riser(S["push"] + 0.4, self.at("push", "hand"), 0.05)
        t = self.go["reads2"] + 0.7
        for k, f in enumerate((440, 523.3, 659.3, 587.3, 523.3, 440)):        # the music box, sad now
            m.add(t + 0.62 * k, m.tone(2 * f, 2.4, 1.8, (1, 0, 0.35, 0, 0.1)), 0.05)
        slam(self.last, 0.5)

    @staticmethod
    def whine(m, a, b, g):
        """The ringing in your ears."""
        u = np.arange(int((b - a) * SR)) / SR
        m.add(a, np.sin(2 * PI * 5200 * u) * np.minimum(1, u / 1.2), g)

    # ---------------------------------------------------------- thumbnail
    def thumbnail(self, out):
        s = skia.Surface(W * 2, H * 2)
        c = s.getCanvas()
        c.scale(2, 2)
        c.save()
        c.translate(540, 860)
        c.scale(1.1, 1.1)
        c.translate(-540, -900)
        big(c, "shell0", shell(False))
        cabin_rows(c, range(1, 5))
        c.restore()
        c.drawPaint(skia.Paint(Color=rgb(0x010206, 0.25)))
        with light(1, 1, 0.95):
            rider(c, 540, 1420, 3.1, WOMAN, pale=0.65, wet=1.0, t=0.4, wide=0.8)
        D.Film.finish(None, c, 0)
        headline(c, "DON'T", 300, 640, 0xFFF6DF)
        headline(c, "SIT DOWN", 1690, 960, RED)
        s.makeImageSnapshot().save(out, skia.kJPEG)


if __name__ == "__main__":
    Film.main()
