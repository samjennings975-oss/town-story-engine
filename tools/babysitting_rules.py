"""Rules for Babysitting: a 2D horror story Short that loops. How to run it: see tools/short_kit.py.

The last giggle and the first one are the same recording: the video ends in the middle of it (see LOOP), and anything
that rings on past the last frame is mixed into the first seconds, so a replay has no seam.

Clues for people who watch twice: the note on the fridge has only six rules and a folded bottom edge, the photo beside it
shows two parents and no baby, and something small is standing at the upstairs window when the car leaves.

Voices: the lively man, slower and softer. The baby and the mum come from audio_tools/creepy_voices.py.
Handwriting: Patrick Hand and Reenie Beanie (SIL Open Font License, in assets/fonts/hand).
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
from dont_wave_back import INK, RED, bend, box, cam, clamp, curve, fill, glow, light, limb, pen, pic, poly, rect, shape
from pendulum_thumbnail import headline
from pendulum_video import MID, PI, H, W, ease, lerp, mix, rgb
from short_kit import SR

SKIN, HAIR, TOP, LOW = 0xD79A6C, 0x231C2B, 0x9C6BD6, 0x3A3F58    # Mia
TINY = 0xB9B3B8                                                   # the hand
PAPER, BLUE = 0xF1E7C8, 0x27407A
LEDS = (0x4CE06A, 0x4CE06A, 0xE8D44A, 0xF08A3A, 0xFF4B3E)
NOTE = 935                                                        # how tall the note is, before it is unfolded
LOOP = 1.68                                                       # how far into the giggle the video starts again
RULES = [("1.", "If the baby laughs,", "LEAVE THE ROOM."), ("2.", "He can't walk. If you hear", "footsteps, stay still."),
         ("3.", "If he says your name,", "don't answer."), ("4.", "If the cot is empty,", "don't look for him."),
         ("5.", "Whatever happens,", "do NOT laugh back."), ("6.", "We will never", "come home early.")]
_hand = {}


def hand(name, size):
    if name not in _hand:
        f = {"neat": "patrickhand_PatrickHand-Regular.ttf", "shaky": "reeniebeanie_ReenieBeanie.ttf"}[name]
        _hand[name] = skia.FontMgr().makeFromFile(os.path.join(K.ROOT, "assets", "fonts", "hand", f))
    return skia.Font(_hand[name], size)


def write(c, s, x, y, size, col=BLUE, face="neat", a=1.0, bold=0.0, wobble=0.0):
    f = hand(face, size)
    p = fill(col, a)
    if bold:
        p.setStyle(skia.Paint.kStrokeAndFill_Style)
        p.setStrokeWidth(bold)
    if wobble:
        p.setPathEffect(skia.DiscretePathEffect.Make(size * 0.06, wobble))
    c.drawString(s, x, y, f, p)
    return f.measureText(s)


def torch(c, x, y, r, dark=0.95, on=1.0, warm=0.16, sy=1.0):
    """Everything is dark except a round patch of torchlight."""
    k = rgb(0x010206, dark)
    if on < 0.02:
        c.drawPaint(skia.Paint(Color=k))
        return
    sh = skia.GradientShader.MakeRadial((x, y), r, [rgb(0x010206, dark * (1 - on)), rgb(0x010206, dark * (1 - on)), rgb(0x010206, dark * (1 - 0.42 * on)), k], [0, 0.55, 0.78, 1], localMatrix=skia.Matrix().setScale(1, sy, x, y))
    c.drawPaint(skia.Paint(Shader=sh, Dither=True))
    glow(c, x, y, r, 0xFFE2A0, warm * on, sy)


def flick(t, times, long=0.07):
    """0 for a moment at each of these times, else 1."""
    return 0.0 if any(a <= t < a + long for a in times) else 1.0


# ------------------------------------------------------------------ Mia from behind, and hands
def mia_back(c, x, y, s, left=(8, 4), right=(8, 4), t=0.0, look=0.0):
    b = 2.5 * math.sin(t * 2.2)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for k in (-1, 1):
        box(c, k * 34 - 29, -112, 58, 96, LOW)
        box(c, k * 34 - 34, -26, 70, 26, 0x20222E, 9)
    for side, (p, q) in ((-1, left), (1, right)):
        limb(c, bend(side * 74, -232 + b, side, p, q), 42, TOP, SKIN)
    box(c, -72, -262 + b, 144, 166, TOP, 18)
    c.drawRect(rect(-69, -190 + b, 138, 24), fill(0xF2C94C))
    c.translate(look * 8, -262 + b)
    box(c, -92, -152, 184, 166, HAIR, 36)
    for i in range(5):
        c.drawPath(curve([(-60 + i * 30, -140), (-68 + i * 34, -60), (-64 + i * 32, 4)]), pen(0x3A3046, 5))
    c.restore()


def fingers(c, x, y, s, ang, n=4, col=SKIN, long=70, wide=30, thumb=0, edge=9, curl=0.0):
    """A blocky hand: the wrist at (x, y), fingers towards ang (0 is up)."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    w = n * wide * 0.94
    lines = [((-w / 2 + wide * (i + 0.47) * 0.94, -58), (-w / 2 + wide * (i + 0.47) * 0.94 + curl * 14, -58 - long * (1 - 0.13 * abs(i - (n - 1) / 2)) * (1 - 0.35 * curl))) for i in range(n)]
    if thumb:
        lines.append(((thumb * w * 0.38, -26), (thumb * (w * 0.5 + 30), -62)))
    for grow, colr in ((edge, INK), (0, col)):
        for a, b in lines:
            c.drawLine(*a, *b, pen(colr, wide - 5 + 2 * grow))
        c.drawRoundRect(rect(-w / 2 - grow, -72 - grow, w + 2 * grow, 80 + 2 * grow), 20, 20, fill(colr))
        c.drawRoundRect(rect(-w * 0.36 - grow, -10, w * 0.72 + 2 * grow, 60), 12, 12, fill(colr))
    for a, b in lines[:n - 1]:
        c.drawLine(a[0] + wide * 0.47, a[1] - 4, (a[0] + b[0]) / 2 + wide * 0.47, (a[1] + b[1]) / 2, pen(mix(col, INK, 0.55), 4))
    c.restore()


# ------------------------------------------------------------------ the note
def note(c, flap=0.0, seven=()):
    """The rules, 640 wide and NOTE tall, top left at (0, 0). flap: 0 folded up behind .. 1 folded down.
    seven: how well you can read each word of the last rule."""
    c.drawRect(rect(12, 16, 640, NOTE), fill(0, 0.3))
    c.drawRect(rect(0, 0, 640, NOTE), fill(PAPER))
    for i in range(15):
        c.drawLine(0, 128 + i * 54, 640, 128 + i * 54, pen(0x9DB3C9, 2.5, 0.55))
    c.drawLine(74, 0, 74, NOTE, pen(0xD98080, 3, 0.6))
    write(c, "RULES FOR BABYSITTING", 92, 84, 56, 0x20263A, bold=1.5)
    for i, (n, a, b) in enumerate(RULES):
        y = 168 + i * 118 + 44 * (i > 0)
        write(c, n, 22, y, 56, RED if i == 0 else BLUE, bold=1.5)
        write(c, a, 92, y, 50, BLUE)
        write(c, b, 92, y + 53, 50, BLUE, bold=1.6 if i == 0 else 0)
    c.drawRect(rect(0, 0, 640, NOTE), pen(INK, 5))
    h = 330
    if flap <= 0.5:                                               # still tucked up: a fold, and its shadow
        k = 1 - 2 * flap
        c.drawPath(poly([(0, NOTE), (640, NOTE), (640 - 8, NOTE - 52 * k), (8, NOTE - 44 * k)]), fill(mix(PAPER, 0x8A7C58, 0.35)))
        c.drawLine(8, NOTE - 44 * k, 632, NOTE - 52 * k, pen(INK, 4))
    else:
        k = 2 * flap - 1
        c.save()
        c.translate(0, NOTE)
        c.scale(1, k)
        c.drawRect(rect(0, 0, 640, h), fill(mix(PAPER, 0x8A7C58, 0.12 + 0.5 * (1 - k))))
        c.drawPath(poly([(640, h), (560, h), (640, h - 70)]), fill(mix(PAPER, 0x6A5C38, 0.5)))
        for x, y, r in ((470, 60, 34), (505, 95, 18), (90, 280, 26)):        # small dirty finger marks
            c.drawOval(rect(x - r, y - r * 1.2, 2 * r, 2.4 * r), fill(0x6A4A30, 0.16))
        write(c, "7.", 24, 128, 120, 0x15131C, "shaky", bold=2.5, wobble=1.2)
        x, y = 120, 128
        for i, (w, a) in enumerate(zip(("We", "don't", "have", "a", "baby."), seven)):
            if i == 2:
                x, y = 56, 262
            x += write(c, w, x, y, 140, 0x15131C, "shaky", a, bold=3.2, wobble=1.5) + 30
        c.drawRect(rect(0, 0, 640, h), pen(INK, 5))
        c.drawLine(0, 2, 640, 2, pen(0x6A5C38, 6, 0.7))
        c.restore()


SEVEN = [(200, 1035), (450, 1035), (180, 1165), (365, 1165), (520, 1165)]         # where the torch points for each word


# ------------------------------------------------------------------ the baby monitor
def led_row(c, x, y, s, level, dim=0.12):
    for i, col in enumerate(LEDS):
        k = clamp(level * 5.2 - i)
        glow(c, x + (i - 2) * 54 * s, y, 90 * s, col, 0.75 * k)
        c.drawCircle(x + (i - 2) * 54 * s, y, 15 * s, fill(INK))
        c.drawCircle(x + (i - 2) * 54 * s, y, 11 * s, fill(mix(mix(col, 0x0A0C10, 1 - dim), col, k)))


def night_vision(c, x, y, w, h, scene, t, snow=0.0, stamp="CAM 1"):
    """scene(c) draws 540 x 400 at (0, 0); it comes out green, with lines and snow."""
    c.save()
    c.clipRect(rect(x, y, w, h), True)
    green = skia.ColorFilters.Matrix([0.10, 0.18, 0.05, 0, 0.01, 0.42, 0.78, 0.20, 0, 0.03, 0.16, 0.30, 0.08, 0, 0.02, 0, 0, 0, 1, 0])
    c.saveLayer(rect(x, y, w, h), skia.Paint(ColorFilter=green))
    c.save()
    c.translate(x, y)
    c.scale(w / 540, h / 400)
    c.drawRect(rect(0, 0, 540, 400), fill(0x101418))
    scene(c)
    c.restore()
    if "snow" not in D._pics:
        g = np.random.default_rng(8).integers(0, 256, (240, 320), dtype=np.uint8)
        D._pics["snow"] = skia.Image.fromarray(np.dstack([g, g, g, np.full_like(g, 255)]), colorType=skia.kRGBA_8888_ColorType)
    f = int(t * 24)
    m = skia.Matrix.Scale(4 * w / 620, 3 * w / 620)
    m.postTranslate((f * 397) % 900, (f * 211) % 700)
    c.drawRect(rect(x, y, w, h), skia.Paint(Shader=D._pics["snow"].makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions(), m), Alphaf=clamp(0.10 + 0.85 * snow)))
    c.restore()
    for i in range(int(h / 9)):
        c.drawRect(rect(x, y + i * 9, w, 3), fill(0x001008, 0.33))
    band = (t * 0.45 % 1.3) * h - 0.15 * h
    c.drawRect(rect(x, y + band, w, h * 0.09), fill(0xB0FFC0, 0.07))
    f = V.font("txt", w * 0.045)
    c.drawString(stamp, x + w * 0.04, y + h * 0.10, f, fill(0xC8FFD0, 0.9))
    if t % 1 < 0.6:
        c.drawCircle(x + w * 0.93, y + h * 0.075, w * 0.014, fill(0xFF5040))
    glow(c, x + w / 2, y + h / 2, w * 0.7, 0x70FF90, 0.06)
    c.restore()


def cot_scene(state, t):
    """What the camera over the cot sees. state: "asleep", "sat" (upright under the blanket) or "empty"."""
    def go(c):
        c.drawRect(rect(0, 0, 540, 400), fill(0x343A44))
        c.drawRect(rect(0, 300, 540, 100), fill(0x20242C))
        box(c, 70, 110, 400, 220, 0xE8E4DC, 14, 6)
        box(c, 92, 128, 356, 180, 0xB9B6B4, 10, 4)
        box(c, 120, 140, 130, 62, 0xF4F2F0, 24, 4)
        b = 3 * math.sin(t * 2)
        if state == "asleep":
            p = curve([(110, 306), (150, 218 - b), (235, 186 - b), (330, 206 - b), (430, 240), (440, 306)])
            shape(c, p, 0x8F98A8, 6)
            c.drawPath(curve([(190, 214), (240, 240), (300, 226)]), pen(0x5A6272, 5))
        elif state == "sat":
            p = skia.Path()
            p.moveTo(140, 308)
            p.cubicTo(180, 250, 190, 200, 206, 120)
            p.cubicTo(212, 52, 318, 52, 326, 120)
            p.cubicTo(340, 200, 360, 250, 404, 308)
            p.close()
            shape(c, p, 0xAAB2C0, 6)
            for x in (228, 268, 306):
                c.drawPath(curve([(x, 150), (x - 8, 220), (x - 14, 300)]), pen(0x69717F, 5))
            for k in (-1, 1):                                     # two hollows where the cloth goes in
                c.drawOval(rect(266 + k * 27 - 13, 96, 26, 30), fill(0x3A404C, 0.75))
        else:
            p = curve([(250, 306), (300, 262), (360, 282), (420, 258), (500, 330), (520, 400), (430, 392), (380, 330)])
            shape(c, p, 0x8F98A8, 6)                              # the blanket, dragged over the side
            c.drawOval(rect(140, 158, 90, 34), fill(0xC9C6C4))
        for i in range(9):
            c.drawLine(92 + i * 44.5, 250, 92 + i * 44.5, 336, pen(INK, 13))
            c.drawLine(92 + i * 44.5, 250, 92 + i * 44.5, 336, pen(0xF0ECE4, 8))
        box(c, 60, 236, 420, 18, 0xF0ECE4, 6, 5)
        box(c, 60, 328, 420, 18, 0xF0ECE4, 6, 5)
    return go


def device(c, x, y, s, t, level, scene=None, snow=0.0, stamp="CAM 1"):
    """The parents' end of the baby monitor, 700 wide, centred on (x, y)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawLine(250, -300, 290, -480, pen(INK, 40))
    c.drawLine(250, -300, 290, -480, pen(0xC9CCD6, 24))
    box(c, -350, -320, 700, 640, 0xE4E6EE, 70, 11)
    box(c, -310, -282, 620, 450, 0x15171E, 34, 8)
    if scene:
        night_vision(c, -290, -262, 580, 410, scene, t, snow, stamp)
    for i in range(4):
        c.drawLine(-280, 208 + i * 24, -170, 208 + i * 24, pen(0x6C7080, 9))
    led_row(c, 20, 242, 1.15, level)
    c.drawCircle(260, 242, 34, fill(INK))
    c.drawCircle(260, 242, 26, fill(0xF08FB0))
    c.restore()


# ------------------------------------------------------------------ places
def fridge(c):
    """The fridge door, close."""
    D.down(c, 0, 0, W, H, 0xC6D2DA, 0x97A7B5)
    c.drawRect(rect(0, 0, 60, H), fill(0x3C4652))
    c.drawLine(62, 0, 62, H, pen(INK, 9))
    box(c, 92, 180, 44, 760, 0xEEF2F5, 20, 8)
    c.drawRect(rect(0, 1580, W, 14), fill(INK))
    c.save()                                                      # the photo: two people. Only two.
    c.translate(895, 330)
    c.rotate(6)
    box(c, -110, -130, 220, 250, 0xF7F3E8, 4, 6)
    c.drawRect(rect(-92, -112, 184, 176), fill(0x7FA0B8))
    for x, col, hair, tall in ((-42, 0x44607A, 0x4A3324, 0), (40, 0xB5505A, 0x8A5A30, 14)):
        c.drawRoundRect(rect(x - 36, -10 + tall, 72, 74 - tall), 12, 12, fill(col))
        c.drawRoundRect(rect(x - 26, -74 + tall, 52, 60), 14, 14, fill(0xEDBE98))
        c.drawRoundRect(rect(x - 30, -84 + tall, 60, 24), 10, 10, fill(hair))
        for k in (-1, 1):
            c.drawCircle(x + k * 10, -44 + tall, 3.6, fill(INK))
        c.drawArc(rect(x - 10, -44 + tall, 20, 16), 20, 140, False, pen(INK, 3))
    write(c, "just us two", -78, 104, 38, 0x40384A)
    c.restore()
    c.drawCircle(895, 208, 18, fill(INK))
    c.drawCircle(895, 208, 13, fill(0xF2C94C))
    c.save()
    c.translate(226, 460)
    c.rotate(-1.5)
    note(c)
    c.restore()
    for x, col in ((330, 0xD9463E), (760, 0x3E8ED9)):
        c.drawCircle(x, 462, 31, fill(INK))
        c.drawCircle(x, 462, 24, fill(col))
        c.drawCircle(x - 8, 454, 7, fill(0xFFFFFF, 0.8))


def big_house(c):
    with light(0.22, 0.28, 0.46):
        D.down(c, -200, -200, 1500, 1500, 0x3E5684, 0x9AA8C4)
    glow(c, 840, 330, 330, 0xCFE0FF, 0.5)
    c.drawCircle(840, 330, 62, fill(0xE9F0FF))
    c.drawCircle(822, 318, 11, fill(0xC6D2EA))
    c.drawCircle(858, 346, 15, fill(0xC6D2EA))
    with light(0.13, 0.15, 0.27):
        D.bare_tree(c, 90, 1240, 2.2, 5)
        D.bare_tree(c, 1010, 1240, 2.4, 8)
    with light(0.24, 0.28, 0.45):
        box(c, 700, 330, 74, 240, 0x7A4A40, 3, 7)
        box(c, 230, 600, 620, 660, 0x9A98A8, 3, 9)
        for i in range(1, 22):
            c.drawLine(236, 600 + i * 30, 844, 600 + i * 30, pen(0x757385, 3))
        shape(c, poly([(180, 604), (540, 330), (900, 604)]), 0x4B4657, 10)
        shape(c, poly([(360, 1010), (390, 950), (690, 950), (720, 1010)]), 0x4B4657, 8)
        for x in (380, 684):
            box(c, x, 1010, 18, 250, 0xD8D2C2, 2, 6)
        c.drawCircle(540, 490, 52, fill(INK))
        c.drawCircle(540, 490, 42, fill(0x10131C))
        box(c, 480, 1040, 120, 220, 0x6A2C2A, 4, 8)
        c.drawCircle(578, 1156, 8, fill(0xE0B34A))
        c.drawRect(rect(-200, 1256, 1500, 900), fill(0x4F7A4C))
        c.drawPath(poly([(480, 1260), (600, 1260), (800, 1960), (280, 1960)]), fill(0xA59B8C))
        c.drawPath(poly([(-200, 1400), (1300, 1400), (1300, 1620), (-200, 1620)]), fill(0x4A4D58))
        for i in range(8):
            c.drawRect(rect(-100 + i * 180, 1504, 90, 10), fill(0xD8D8CC))
    for x, y, lit_ in ((290, 660, 0), (680, 660, 1), (270, 1010, 2), (740, 1010, 0)):
        with light(0.3, 0.34, 0.5):
            box(c, x - 12, y - 12, 134, 184, 0xD8D2C2, 4, 7)
        c.drawRect(rect(x, y, 110, 160), fill({0: 0x0A0D16, 1: 0x3A4C6E, 2: 0xF0C468}[lit_]))
        if lit_ == 2:
            glow(c, x + 55, y + 80, 230, 0xFFC860, 0.4)
        c.drawLine(x + 55, y, x + 55, y + 160, pen(0x1A1D28, 7))
        c.drawLine(x, y + 80, x + 110, y + 80, pen(0x1A1D28, 7))


def car(c, x, y, s, t):
    c.save()
    c.translate(x, y + 2.5 * math.sin(t * 40))
    c.scale(s, s)
    c.drawPath(poly([(250, -70), (1000, -190), (1000, 60), (250, -30)]), skia.Paint(Shader=skia.GradientShader.MakeLinear([(250, 0), (900, 0)], [rgb(0xFFF0C0, 0.55), rgb(0xFFF0C0, 0)]), AntiAlias=True))
    with light(0.4, 0.42, 0.55):
        shape(c, poly([(-160, -108), (-100, -190), (90, -190), (160, -108)]), 0x3C6E9A, 9)
        shape(c, poly([(-84, -112), (-62, -170), (60, -170), (100, -112)]), 0x1A2230, 6)
        box(c, -240, -110, 490, 96, 0x3C6E9A, 26, 9)
    for wx in (-140, 150):
        c.drawCircle(wx, -14, 48, fill(INK))
        c.drawCircle(wx, -14, 22, fill(0x7A7F8C))
        for i in range(4):
            a = t * 22 + i * PI / 2
            c.drawLine(wx, -14, wx + 20 * math.cos(a), -14 + 20 * math.sin(a), pen(INK, 5))
    glow(c, -240, -72, 210, 0xFF3020, 0.75)
    box(c, -246, -90, 22, 34, 0xFF5040, 5, 4)
    glow(c, 244, -66, 90, 0xFFF4D0, 0.9)
    c.restore()


def kitchen(warm):
    def go(c):
        with light(*((0.95, 0.80, 0.62) if warm else (0.30, 0.33, 0.48))):
            D.down(c, -200, -200, 1500, 1700, 0x8FA79A, 0x6F877C)
            for i in range(12):
                c.drawLine(i * 110 - 60, -200, i * 110 - 60, 1330, pen(0x7C9488, 5))
            box(c, 60, 470, 440, 380, 0xEDE6D2, 4, 9)                          # window
            c.drawRect(rect(92, 502, 376, 316), fill(INK))
            c.drawRect(rect(-200, 1330, 1500, 900), fill(0x8A6A4C))
            for i in range(-3, 12):
                for j in range(5):
                    if (i + j) % 2:
                        c.drawPath(poly([(i * 150 + 0, 1330 + j * 70), (i * 150 + 150, 1330 + j * 70), (i * 150 + 142, 1400 + j * 70), (i * 150 - 8, 1400 + j * 70)]), fill(0x75583E))
            box(c, -40, 1000, 640, 340, 0xC9BFA6, 4, 9)                        # cupboards
            box(c, -60, 960, 690, 50, 0x5B4334, 6, 9)
            for x in (20, 215, 410):
                box(c, x, 1040, 165, 270, 0xB8AD92, 5, 6)
                c.drawCircle(x + 140, 1170, 10, fill(0x5B4334))
            box(c, 660, 380, 400, 960, 0xC6D2DA, 26, 10)                       # fridge
            c.drawLine(664, 640, 1056, 640, pen(INK, 7))
            box(c, 690, 690, 24, 250, 0xEEF2F5, 10, 6)
            c.save()
            c.translate(790, 690)
            c.scale(0.3, 0.3)
            note(c)
            c.restore()
            c.save()
            c.translate(950, 500)
            c.scale(0.45, 0.45)
            box(c, -110, -130, 220, 250, 0xF7F3E8, 4, 8)
            c.drawRect(rect(-92, -112, 184, 176), fill(0x7FA0B8))
            for x, col in ((-42, 0x44607A), (40, 0xB5505A)):
                c.drawRoundRect(rect(x - 36, -10, 72, 74), 12, 12, fill(col))
                c.drawRoundRect(rect(x - 26, -74, 52, 60), 14, 14, fill(0xEDBE98))
            c.restore()
        c.drawRect(rect(92, 502, 376, 316), skia.Paint(BlendMode=skia.BlendMode.kClear))
        with light(*((0.95, 0.80, 0.62) if warm else (0.30, 0.33, 0.48))):
            c.drawLine(280, 502, 280, 818, pen(0xEDE6D2, 16))
        if warm:
            glow(c, 540, 300, 900, 0xFFC870, 0.22)
    return go


def outside(c, x, t):
    """The road through the kitchen window, with two red lights getting smaller."""
    c.save()
    c.clipRect(rect(92, 502, 376, 316))
    D.down(c, 92, 502, 376, 200, 0x0C1428, 0x24365C)
    c.drawRect(rect(92, 690, 376, 130), fill(0x0D1420))
    c.drawPath(poly([(200, 820), (400, 820), (330, 690), (316, 690)]), fill(0x252B3A))
    k = 1 - 0.93 * x
    cx, cy = lerp(300, 323, x), lerp(806, 692, x)
    for q in (-1, 1):
        glow(c, cx + q * 62 * k, cy - 26 * k, 26 + 60 * k, 0xFF3020, 0.9)
        c.drawCircle(cx + q * 62 * k, cy - 26 * k, 2 + 10 * k, fill(0xFF7060))
    c.restore()


def nursery(c):
    with light(0.26, 0.30, 0.48):
        D.down(c, -200, -200, 1500, 1700, 0x6E7CA6, 0x4F5C86)
        for i in range(8):
            for j in range(9):
                x, y = 40 + i * 145 + 70 * (j % 2), 120 + j * 140
                c.drawCircle(x, y, 11, fill(0x8E9CC6))
        c.drawRect(rect(-200, 1330, 1500, 900), fill(0x5B4334))
        for i in range(-3, 12):
            c.drawLine(540 + (i - 4) * 130, 1330, 540 + (i - 4) * 300, 2100, pen(0x38281F, 6))
        box(c, 60, 400, 260, 380, 0xD8D2C2, 5, 9)
    c.drawRect(rect(84, 424, 212, 332), fill(0x5C7CC0))
    glow(c, 190, 590, 460, 0x9FC0FF, 0.35)
    with light(0.3, 0.34, 0.5):
        c.drawLine(190, 424, 190, 756, pen(0xD8D2C2, 15))
        c.drawLine(84, 590, 296, 590, pen(0xD8D2C2, 15))
        box(c, 900, 1090, 130, 150, 0x9A6A40, 50, 8)              # a bear on the floor, facing the wall
        c.drawCircle(965, 1070, 62, fill(INK))
        c.drawCircle(965, 1070, 54, fill(0x9A6A40))
        for k in (-1, 1):
            c.drawCircle(965 + k * 46, 1020, 24, fill(INK))
            c.drawCircle(965 + k * 46, 1020, 17, fill(0x9A6A40))
    c.drawPath(poly([(84, 1330), (380, 1330), (760, 1700), (330, 1700)]), skia.Paint(Color=rgb(0x9FC0FF, 0.16), AntiAlias=True))


def cot_front(c):
    with light(0.42, 0.45, 0.62):
        for x in (232, 814):
            box(c, x, 840, 40, 520, 0xEDE6D8, 14, 9)
        for i in range(9):
            box(c, 296 + i * 59, 900, 20, 340, 0xEDE6D8, 8, 7)
        box(c, 240, 876, 606, 34, 0xEDE6D8, 14, 9)
        box(c, 240, 1230, 606, 40, 0xEDE6D8, 12, 9)


def living(c):
    """A room with the floor above it cut open: nothing up there but black."""
    c.drawRect(rect(-200, -200, 1500, 700), fill(0x04050A))
    with light(0.42, 0.36, 0.40):
        D.down(c, -200, 500, 1500, 840, 0x9A7F74, 0x7A625C)
        for i in range(14):
            c.drawLine(i * 90 - 60, 520, i * 90 - 60, 1330, pen(0x866C63, 14))
        c.drawRect(rect(-200, 1330, 1500, 900), fill(0x5B4334))
        for i in range(5):
            c.drawLine(-200, 1370 + i * 90, 1300, 1370 + i * 90, pen(0x40302A, 6))
        box(c, 40, 1060, 330, 280, 0x44607A, 40, 9)               # sofa
        box(c, 0, 1130, 90, 215, 0x3A5268, 30, 9)
        box(c, 800, 700, 190, 240, 0x6A4A34, 4, 9)                # an old portrait
        c.drawRect(rect(824, 724, 142, 192), fill(0x20242E))
        c.drawOval(rect(858, 750, 74, 96), fill(0x9A8A80))
        c.drawRoundRect(rect(842, 840, 106, 76), 30, 30, fill(0x3A3040))
    glow(c, 540, 860, 640, 0xFFB860, 0.20)


def table(c):
    with light(0.30, 0.28, 0.36):
        D.down(c, -200, -200, 1500, 1500, 0x54506A, 0x34303F)
        c.drawRect(rect(-200, 1130, 1500, 1200), fill(0x7A5236))
        for i in range(6):
            c.drawLine(-200, 1180 + i * i * 22, 1300, 1180 + i * i * 22, pen(0x5C3C26, 6))
        c.drawLine(-200, 1130, 1300, 1130, pen(INK, 10))


def plain_dark(c):
    with light(0.2, 0.22, 0.34):
        D.down(c, -200, -200, 1500, 2400, 0x6A7898, 0x3A4258)
        box(c, 100, 420, 330, 1300, 0x39435A, 5, 10)
        c.drawRect(rect(124, 446, 282, 1300), fill(0x05060C))      # an open door behind her


def door_close(c):
    with light(0.42, 0.42, 0.52):
        c.drawRect(rect(-200, -200, 1500, 2400), fill(0x8C3F3A))
        for x in (-60, 760):
            box(c, x, 120, 420 if x > 0 else 380, 1500, 0x7A332F, 10, 12)
        for i in range(20):
            c.drawLine(395 + (i * 53) % 330, 0, 390 + (i * 53) % 330, 1920, pen(0x7C3632, 4))
        box(c, 430, 480, 220, 760, 0xC9993A, 40, 14)
        for y in (540, 1180):
            c.drawCircle(540, y, 22, fill(INK))
            c.drawCircle(540, y, 16, fill(0x9A7328))
            c.drawLine(530, y - 6, 550, y + 6, pen(INK, 5))
        c.drawCircle(540, 1000, 34, fill(INK))
        c.drawPath(poly([(524, 1010), (556, 1010), (570, 1100), (510, 1100)]), fill(INK))


# ------------------------------------------------------------------ the video
class Film(K.Horror):
    SCRIPT = [
        ("one", "Rule one.", 0.3),
        ("laughs", "If the baby laughs, leave the room.", 1.1),
        ("night", "It was Mia's first night babysitting.", 0.45),
        ("seven", "There were seven rules on the fridge.", 0.5),
        ("joke", "She thought they were a joke.", 1.15),
        ("two", "Rule two.", 0.3),
        ("walk", "He can't walk.", 0.5),
        ("steps", "If you hear footsteps, stay still.", 4.7),
        ("three", "Rule three.", 0.3),
        ("name", "If he says your name, don't answer.", 1.5),
        ("mia", "Mia.", 1.5, "baby"),
        ("never", "She never told anyone in that house her name.", 1.3),
        ("four", "Rule four.", 0.3),
        ("cot", "If the cot is empty, don't look for him.", 2.0),
        ("you", "He's looking for you.", 1.7),
        ("five", "Rule five.", 0.3),
        ("back", "Whatever happens, do not laugh back.", 6.7),
        ("mum", "Mia! We're home early! Let us in!", 0.8, "mum"),
        ("six", "Rule six.", 0.3),
        ("early", "We will never come home early.", 3.6),
        ("saw", "Then she saw rule seven.", 2.3),
        ("none", "We don't have a baby.", 8.0),
    ]
    START = 1.25
    SAY = {"none": "We don't, have a baby."}                      # without the comma it ends in "babies"
    MUSIC = None
    MASTER = "volume=2.5dB,alimiter=limit=0.84:level=0"
    WHO = {"baby": 0x8CFFA0, "mum": 0xFFC2D8}
    TORCH_ON = 0.62
    SCENES = [
        ("one", 0, "hook"), ("night", -0.4, "house"), ("seven", -0.2, "reads"), ("joke", -0.15, "joke"),
        ("two", -0.12, "cot"), ("steps", -0.2, "above"),
        ("three", -0.12, "monitor"), ("never", -0.75, "stares"), ("never", 2.0, "monitor"),
        ("four", -0.12, "monitor"), ("cot", 1.45, "holding"), ("cot", 2.65, "screen"), ("you", -0.1, "stalk"),
        ("five", -0.12, "corridor"), ("back", 2.95, "ear"), ("mum", -1.25, "door"), ("six", -0.1, "backs"), ("early", 2.55, "handle"),
        ("saw", -1.0, "unfold"), ("none", 2.05, "looks"), ("none", 3.45, "tiny"),
    ]

    def __init__(self):
        super().__init__()
        S, E = self.S, self.E
        # the pauses are where things happen, so scenes and sounds share these times
        fix = {"holding": self.at("cot", "don't") - 0.1, "screen": E["cot"] + 0.35, "ear": E["back"] + 0.75, "handle": E["early"] + 0.75,
               "looks": E["none"] + 0.95, "tiny": E["none"] + 2.35}
        self.thuds = [E["steps"] + 0.75 + 0.95 * i for i in range(3)]
        self.breath = E["back"] + 1.25                            # the giggle at her ear
        self.slip = E["back"] + 2.75                              # her own laugh gets out
        self.clap = self.slip + 0.62
        self.bangs = [S["mum"] - 1.15 + 0.3 * i for i in range(3)]
        self.offs = [S["five"] + 0.75 + (E["back"] + 0.35 - S["five"] - 0.75) * (i / 5) ** 0.85 for i in range(6)]
        self.turned = E["early"] + 1.05
        self.flap = S["saw"] + 0.55
        self.slams = [S[k] - 0.1 for k in ("two", "three", "four", "five")] + [self.bangs[0]]
        self.hold = E["none"] + 2.35                              # we see the tiny hand
        self.squeeze = self.hold + 1.5
        self.out = self.hold + 2.35                               # the torch dies
        self.dur = self.out + 0.75 + LOOP
        self.gigs = self.dur - LOOP
        self.jumps = [S["you"] + d for d in (0.42, 0.95, 1.45, 1.9)]
        self.sat = S["mia"] - 0.42                                # it sits up
        begin = [fix.get(f, a) for a, _, f in self.cuts]
        # the second time we see the monitor: her name
        begin[8] = self.at("never", "house") - 0.55
        if begin != sorted(begin):
            raise SystemExit("scenes out of order: %s" % [(round(a, 1), f) for a, (_, _, f) in zip(begin, self.cuts)])
        self.cuts = list(zip(begin, begin[1:] + [self.dur], [q[2] for q in self.cuts]))
        out = []
        for ch in self.chunks:                                    # "Mia!" is a caption of its own
            cur = []
            for w in ch:
                cur.append(w)
                if w[0][-1] == "!":
                    out.append(cur)
                    cur = []
            out += [cur] if cur else []
        self.chunks = [q for q in out if not S["none"] - 0.05 <= q[0][1] <= E["none"]]       # rule seven is read off the paper
        import creepy_voices as C
        self.extra = {}
        path = os.path.join(self.work, "voice", "giggles.npz")
        if not os.path.exists(path):
            g, at = C.giggle(((5, 500, 0.75), (7, 560, 1.0), (4, 470, 0.6)))
            e, _ = C.giggle(((5, 430, 0.9),), 6.2, 1.36, 7)
            n, _ = C.giggle(((3, 330, 1.0),), 5.0, 1.12, 5, False)
            np.savez(path, main=g, ear=e, slip=n)
        z = np.load(path)
        for k in z.files:
            s = z[k]
            env = np.sqrt(np.convolve(s ** 2, np.ones(600) / 600, "same"))[::200]
            self.extra[k] = (s, env / env.max())
        self.talk = {}
        for sid, s in self.clips.items():
            env = np.sqrt(np.convolve(s ** 2, np.ones(1200) / 1200, "same"))[::200]
            self.talk[sid] = env / env.max()

    def speak(self):
        """The narrator as always; the baby and the mum in their own voices."""
        every = self.lines
        self.lines = [q for q in every if not q[3]]
        clips, words = super().speak()
        self.lines = every
        for sid, text, _, who in every:
            if not who:
                continue
            path = os.path.join(self.work, "voice", "%s-%s.npz" % (sid, hashlib.md5((text + who).encode()).hexdigest()[:10]))
            if not os.path.exists(path):
                import creepy_voices as C
                import lively_man
                s, low = (C.baby("Mia"), np.zeros(1)) if who == "baby" else C.mum(text)
                tok = lively_man._load()[0].tokenizer
                np.savez(path, s=s, low=low, ph=[len(tok.phonemize(w.strip(",.?!"), "en-us")) for w in text.split()])
            z = np.load(path)
            clips[sid], self.tails[sid] = z["s"], 0
            ws = text.split()
            words[sid] = [(w, a, b) for w, (_, a, b) in zip(ws, V.word_times([w.replace("!", ",").replace(".", ",") for w in ws], z["ph"], z["s"]))]
            if who == "mum":
                self.low = z["low"]
        return clips, words

    # ---- how loud something is right now, 0 to 1
    def giggling(self, t):
        q = t - self.gigs if t > self.dur / 2 else t + LOOP
        e = self.extra["main"][1]
        return float(e[int(q * 120)]) if 0 <= q < len(e) / 120 else 0.0

    def loud(self, name, t, start):
        e = self.extra[name][1] if name in self.extra else self.talk[name]
        q = int((t - start) * 120)
        return float(e[q]) if 0 <= q < len(e) else 0.0

    # ---- over the pictures
    def after(self, c, t):
        self.tally(c, t)
        self.slam(c, t)
        D.Film.finish(self, c, t)

    def tally(self, c, t):
        """Seven boxes at the top: which rules have come true."""
        a0 = self.at("seven", "seven") - 0.05
        if t < a0 or t >= self.out:
            return
        for i in range(7):
            k = V.pop(t, a0 + 0.07 * i, 0.25)
            if k <= 0:
                continue
            done = [0] + self.slams + [self.at("saw", "seven")]
            on, later = t >= done[i] + (0.62 if 0 < i < 6 else 0), i < 6 and t >= done[i + 1]
            bump = 1 + 0.5 * math.exp(-max(0, t - done[i] - 0.62) * 9) * (on and i > 0)
            c.save()
            c.translate(MID + (i - 3) * 98, 215)
            c.scale(k * bump, k * bump)
            live = on and not later
            c.drawRoundRect(rect(-39, -39, 78, 78), 14, 14, fill(0x05070D, 0.72))
            c.drawRoundRect(rect(-39, -39, 78, 78), 14, 14, pen(RED if live else 0x8A8FA0, 6 if live else 3.5, 1 if on else 0.6))
            f = V.font("cap", 46)
            s = "?" if i == 6 and not on else str(i + 1)
            c.drawString(s, -f.measureText(s) / 2, 17, f, fill(RED if live else 0xF4F1E6, 1 if live else 0.75 if on else 0.4))
            if later:
                c.drawLine(-26, 26, 26, -26, pen(RED, 7, 0.9))
            c.restore()

    def slam(self, c, t):
        for i, a in enumerate(self.slams):
            q = t - a
            if not 0 <= q < 0.8:
                continue
            go = ease(q, 0.52, 0.26)
            s = lerp(lerp(3.2, 1, min(1, q / 0.1) ** 0.6), 0.05, go)
            hit = 26 * math.exp(-max(0, q - 0.1) * 12) * (q > 0.09)
            c.drawPaint(skia.Paint(Color=rgb(0x010206, 0.62 * (1 - go))))
            c.save()
            c.translate(lerp(MID, MID + (i - 2) * 98, go) + hit * math.sin(q * 130), lerp(800, 215, go) + hit * math.cos(q * 117))
            c.scale(s, s)
            c.rotate(-5 * (1 - go))
            f = V.font("cap", 980)
            w = str(i + 2)
            x = -f.measureText(w) / 2
            c.drawString(w, x, 350, f, V.pen(0x020308, 60))
            c.drawString(w, x, 350, f, V.fill(RED))
            c.restore()

    def caption(self, c, t):
        who = [q[3] for q in self.lines if self.S[q[0]] - 0.05 <= t < self.E[q[0]] + 0.45 and q[3]]
        self.NOW = self.WHO[who[0]] if who else type(self).NOW
        super().caption(c, t)

    # ---------------------------------------------------------- the hook, and the dark it loops through
    def dark(self, c, t):
        """Black, except for the little lights on the baby monitor, which hear the giggle."""
        k = self.giggling(t)
        c.clear(rgb(0x020308))
        c.save()
        c.translate(540, 860)
        for col, w in ((0x1A2230, 7), (0x2C3A4C, 3)):
            c.drawRoundRect(rect(-300, -270, 600, 540), 60, 60, pen(col, w))
            c.drawRoundRect(rect(-262, -236, 524, 370), 28, 28, pen(col, w))
        c.drawLine(214, -274, 250, -420, pen(0x1A2230, 18))
        glow(c, 0, 205, 520, 0x4CE06A, 0.10 + 0.24 * k)
        led_row(c, 0, 205, 1.45, 0.20 + 0.8 * k)
        c.restore()

    def hook(self, c, u, t):
        if t < self.TORCH_ON:
            return self.dark(c, t)
        q = t - self.TORCH_ON
        S = self.S
        leave = self.at("laughs", "leave")
        on = 0.25 if 0.05 < q < 0.10 else 1.0
        on *= flick(t, (self.E["laughs"] + 0.45, self.E["laughs"] + 0.6), 0.06)
        find = ease(q, 0.0, 0.3)
        punch = V.pop(t, leave - 0.05, 0.3)
        z = 1.60 + 0.02 * q + 0.08 * punch
        with cam(c, lerp(560, 545, punch), lerp(640, 662, punch), z, t, 7 * math.exp(-max(0, t - leave) * 8) * (t > leave)):
            c.drawImage(pic("fridge", fridge), 0, 0, skia.SamplingOptions(skia.CubicResampler.Mitchell()))
            c.save()
            c.translate(226, 460)
            c.rotate(-1.5)
            for i in range(3):                                    # scribbled under LEAVE THE ROOM, again and again
                k = clamp((t - leave - 0.12 * i) / 0.2)
                if k > 0:
                    y = 233 + i * 9
                    c.drawPath(curve([(88, y), (88 + 170 * k, y - 7 + 6 * i), (88 + 372 * k, y + 2)]), pen(RED, 7))
            c.restore()
            r = lerp(300, 390, find) + 20 * punch
            wob = 14 * math.sin(t * 2.3), 6 * math.sin(t * 3.1)
            torch(c, lerp(860, 500, find) + wob[0], lerp(430, 602, find) + wob[1], r, 0.975, on, 0.16, 0.51)

    # ---------------------------------------------------------- the job
    def house(self, c, u, t):
        go = clamp((t - 0.15) / 2.0) ** 1.7
        with cam(c, 540, lerp(900, 850, u), 1.05 + 0.1 * u, t):
            c.drawImage(pic("house", big_house), 0, 0)
            k = ease(t, 1.1, 0.7)                                 # he can't walk, or stand
            if k > 0:
                c.save()
                c.clipRect(rect(680, 660, 110, 160))
                c.drawOval(rect(712, 752, 46, 50), fill(0x05070D, k))
                c.drawRoundRect(rect(708, 794, 54, 60), 18, 18, fill(0x05070D, k))
                c.restore()
                c.drawLine(735, 660, 735, 820, pen(0x1A1D28, 7))
                c.drawLine(680, 740, 790, 740, pen(0x1A1D28, 7))
            with light(0.55, 0.52, 0.6):                          # Mia waves them off
                D.kid(c, 540, 1262, 0.42, "mia", (8, 4), (120, 172 + 20 * math.sin(t * 9)), self.now, look=0.6, mood="smile")
            glow(c, 540, 1080, 260, 0xFFC860, 0.32)
            car(c, lerp(430, 1900, go), 1478, 1.0, self.now)
            for i in range(5):                                    # dust off the tyres
                q = clamp((t - 0.2 - 0.1 * i) / 0.9)
                if 0 < q < 1:
                    glow(c, lerp(230, 330, i / 4) - 90 * q, 1470 - 40 * q, 60 + 110 * q, 0x9AA0B4, 0.35 * (1 - q), 0.6)

    def room(self, c, t, mia, warm=1.0, car_=1.0, level=0.18):
        outside(c, car_, t)
        c.drawImage(pic("kitchen", kitchen(True)), 0, 0)
        with light(0.9, 0.78, 0.66):
            device(c, 160, 895, 0.21, t, level, cot_scene("asleep", t))
        mia()

    def reads(self, c, u, t):
        word = self.at("seven", "seven")
        with cam(c, lerp(520, 640, ease(u, 0.1, 0.8)), 960, lerp(1.04, 1.24, ease(u, 0.1, 0.9)), self.now):
            def mia():
                with light(0.95, 0.85, 0.74):
                    D.kid(c, 560, 1440, 1.55, "mia", (10, 8), (54, 118 + 4 * math.sin(self.now * 5)), self.now, look=0.95, up=-0.35 + 0.5 * math.sin(u * 5), mood="ok")
            self.room(c, self.now, mia, car_=clamp(t / 2.1) ** 0.6)
            k = ease(self.now, word, 0.25) * (1 - ease(self.now, word + 0.9, 0.5))
            glow(c, 886, 820, 260, 0xFFF2B0, 0.55 * k)

    def joke(self, c, u, t):
        said = self.now > self.at("joke", "joke") - 0.05
        with cam(c, 560, 930, lerp(1.75, 1.95, u), self.now):
            def mia():
                with light(0.95, 0.85, 0.74):
                    sh = ease(t, 0.35, 0.3) * (1 - ease(self.now, self.at("joke", "joke") + 0.3, 0.3))
                    D.kid(c, 560, 1440 - 12 * sh, 1.55, "mia", (30 * sh + 10, 105 * sh + 8), (30 * sh + 10, 105 * sh + 8), self.now, mood="smile", look=0.7 * (1 - ease(t, 0.3, 0.3)),
                          mouth=0.75 * abs(math.sin(self.now * 16)) if said and self.now < self.at("joke", "joke") + 0.7 else 0, tilt=5 * sh)
            self.room(c, self.now, mia, level=0.2)
        late = self.now - self.E["joke"] - 0.35                   # the bulb doesn't think so
        if late > 0 and (math.sin(late * 47) > 0.2 or late > 0.55):
            c.drawPaint(skia.Paint(Color=rgb(0x010206, 0.75)))

    # ---------------------------------------------------------- rule two
    def cot(self, c, u, t):
        n = self.now
        with cam(c, 540, lerp(900, 1000, u), lerp(1.1, 1.42, u), n):
            c.drawImage(pic("nursery", nursery), 0, 0)
            a = math.sin(n * 0.8)
            with light(0.42, 0.45, 0.62):                         # the mobile over the cot
                c.drawLine(540, -100, 540, 520, pen(INK, 7))
                c.drawLine(540 - 190 * abs(math.cos(n * 0.5)) - 20, 524 + 8 * a, 540 + 190 * abs(math.cos(n * 0.5)) + 20, 524 - 8 * a, pen(0xEDE6D8, 12))
                for i in range(4):
                    x = 540 + 200 * math.cos(n * 0.5 + i * PI / 2)
                    y = 640 + 26 * (i % 2)
                    c.drawLine(x, 526, x, y, pen(0xBFC4D4, 3))
                    s = 30 + 9 * math.sin(n * 0.5 + i * PI / 2)
                    pts = [(x + (s if j % 2 == 0 else s * 0.45) * math.sin(j * PI / 5), y + 24 - (s if j % 2 == 0 else s * 0.45) * math.cos(j * PI / 5)) for j in range(10)]
                    shape(c, poly(pts), 0xE8C860, 5)
            with light(0.36, 0.40, 0.58):
                box(c, 258, 1130, 570, 110, 0xE4E2E8, 14, 8)
                b = 11 * math.sin(n * 2.0)
                shape(c, curve([(330, 1200), (370, 1076 - b), (470, 1012 - b), (580, 1050 - b), (690, 1110), (740, 1200)]), 0x89A3DA, 9)
                c.drawPath(curve([(430, 1060 - b), (500, 1110), (600, 1092)]), pen(0x5C79B8, 7))
            c.drawImage(pic("cot", cot_front), 0, 0)
        torch(c, 540, 830, 1000, 0.6, 1, 0)

    def above(self, c, u, t):
        n = self.now
        hit = [n - a for a in self.thuds if n > a]
        last = hit[-1] if hit else 9
        jolt = 12 * math.exp(-last * 11)
        xs = (930, 735, 540)
        near = ease(n, self.thuds[2] + 0.5, 1.8)
        scared = n > self.at("steps", "footsteps")
        with cam(c, 540, lerp(840, 900, near), 1.03 + 0.05 * u + 0.35 * near, n, jolt):
            c.drawImage(pic("living", living), 0, 0)
            sw = 15 * math.sin(n * 5) * math.exp(-last * 1.3) if hit else 1.5 * math.sin(n * 1.5)
            c.save()                                              # the lamp
            c.translate(250, 520)
            c.rotate(sw)
            c.drawLine(0, 0, 0, 150, pen(INK, 9))
            glow(c, 0, 220, 420, 0xFFC870, 0.42 * (1 - 0.7 * math.exp(-last * 9)))
            with light(0.8, 0.7, 0.6):
                shape(c, poly([(-84, 226), (-46, 140), (46, 140), (84, 226)]), 0xD9A35A, 8)
            c.restore()
            with light(0.62, 0.55, 0.58):
                D.kid(c, 540, 1420, 1.5, "mia", (10, 5), (10, 5), n * (0.15 if scared else 1), mood="shock" if scared else "ok", up=-1.0 if scared else 0, look=lerp(0.9, 0, ease(n, self.thuds[0], self.thuds[2] - self.thuds[0])) if hit else 0.3,
                      wide=0.75, pale=0.35 * ease(n, self.thuds[0], 2))
            with light(0.5, 0.42, 0.42):                          # the floorboards of the room above
                for i in range(-2, 13):
                    x = i * 98 - 10
                    dip = sum(24 * math.exp(-(n - a) * 6) * max(0, 1 - abs(x + 46 - xx) / 150) for a, xx in zip(self.thuds, xs) if n > a)
                    box(c, x, 470 + dip, 94, 46, 0x8A6A4C, 4, 7)
            for a, xx in zip(self.thuds, xs):                     # and what is standing on them: only the dust it kicks up
                q = n - a
                if q > 0:
                    for i in range(16):
                        r = (i * 0.618) % 1
                        y = 522 + (420 + 500 * r) * max(0, q - 0.1 * r) ** 1.4
                        if y < 1330:
                            c.drawCircle(xx - 70 + 140 * ((i * 0.37) % 1) + 8 * math.sin(q * 5 + i), y, 3 + 4 * r, fill(0xD8C8B0, clamp(0.85 - 0.3 * q)))
                    glow(c, xx, 540, 150, 0xD8C8B0, 0.35 * math.exp(-q * 2.5), 0.4)
                    for k in (-1, 1):                             # two very small footprints
                        c.drawOval(rect(xx + k * 24 - 13, 440 - (k > 0) * 7, 26, 15), fill(0x8FA0C0, 0.55 * math.exp(-q * 0.8)))

    # ---------------------------------------------------------- rule three
    def monitor(self, c, u, t):
        n, S = self.now, self.S
        four = n > S["four"] - 0.2
        if four:
            state = "empty" if n > S["cot"] - 0.15 else "asleep"
            snow = clamp(1 - abs(n - S["cot"] + 0.15) / 0.2) + 0.06
            z, y = lerp(1.05, 1.3, u), 800
        else:
            state = "sat" if n > self.sat else "asleep"
            snow = 0.05 + clamp(1.3 - abs(n - self.sat) / 0.2, 0, 1) + (0.25 if S["name"] < n < self.sat and math.sin(n * 23) > 0.8 else 0)
            z, y = 1.0 + 0.10 * u + 0.16 * ease(n, S["mia"] - 0.3, 0.5), 850
        level = 0.17 + 0.83 * self.loud("mia", n, S["mia"]) + (0.25 * abs(math.sin(n * 31)) if snow > 0.2 else 0)
        buzz = 8 * self.loud("mia", n, S["mia"])
        with cam(c, 540, y, z, n, buzz):
            c.drawImage(pic("table", table), 0, 0)
            c.drawOval(rect(150, 1130, 780, 90), fill(0x05060A, 0.6))
            glow(c, 540, 830, 760, 0x58FF80, 0.12 + 0.12 * level)
            with light(0.55, 0.62, 0.62):
                device(c, 540, 860, 1.08, n, level, cot_scene(state, n), min(1, snow))
            glow(c, 540, 1240, 460, 0x58FF80, 0.12, 0.25)

    def face(self, c, t, z, green=0.0, **q):
        """Mia, close, in the dark."""
        n = self.now
        with cam(c, 540, 930, z, n):
            c.drawImage(pic("plain", plain_dark), 0, 0)
            with light(*((0.42, 0.72, 0.50) if green else (0.62, 0.60, 0.66))):
                D.kid(c, 560, 1830, 2.7, "mia", q.pop("left", (8, 4)), q.pop("right", (8, 4)), n, legs=False, **q)
            if green:
                glow(c, 560, 1560, 900, 0x58FF80, 0.22)

    def stares(self, c, u, t):
        k = ease(t, 0.3, 2.4)
        self.face(c, t, 1.18 + 0.12 * t, 1, mood="shock", up=0.7 * (1 - ease(t, 2.0, 0.3)), wide=lerp(1.15, 0.55, k), pale=0.5 * k)

    # ---------------------------------------------------------- rule four
    def holding(self, c, u, t):
        n = self.now
        with cam(c, 540, 900, 1.04 + 0.08 * u, n):
            c.drawImage(pic("plain", plain_dark), 0, 0)
            with light(0.42, 0.70, 0.52):
                D.kid(c, 560, 1560, 1.95, "mia", (30, -70), (30, -70), n, mood="shock", look=0.95 * math.sin(t * 5.2), up=-0.1, wide=0.8, pale=0.3)
                box(c, 440, 1150, 240, 220, 0xC9CCD6, 26, 9)      # the back of the monitor
                c.drawLine(650, 1150, 664, 1070, pen(INK, 26))
                c.drawLine(650, 1150, 664, 1070, pen(0xC9CCD6, 15))
                for k in (-1, 1):
                    c.drawCircle(560 + k * 122, 1262, 38, fill(INK))
                    c.drawCircle(560 + k * 122, 1262, 30, fill(SKIN))
            glow(c, 560, 1080, 560, 0x58FF80, 0.30)

    def behind(self, step, reach=0.0):
        """Mia from behind in the kitchen, from very low down. step: how close it has got."""
        def go(c):
            c.save()
            z = (0.40, 0.50, 0.63, 0.80, 0.98)[step]
            c.translate(270 - 560 * z, 74 - 800 * z)
            c.scale(z, z)
            c.drawImage(pic("kitchen_dark", kitchen(False)), 0, 0)
            with light(0.8, 0.8, 0.9):
                mia_back(c, 560, 1440, 1.55, (24, -20), (24, -20), 0.3)
            c.restore()
            if reach > 0:                                         # something small, reaching
                y = lerp(470, 300, reach)
                c.drawLine(176, 470, 214, y + 30, pen(INK, 62))
                c.drawLine(176, 470, 214, y + 30, pen(0xE4E4EC, 48))
                fingers(c, 216, y + 24, 0.72, 14, 4, 0xF4F4FA, 46, 26, 1, 8)
        return go

    def screen(self, c, u, t):
        """The picture jumps to another camera."""
        n = self.now
        k = ease(t, 0.55, 0.9)
        kitchen_ = t > 0.42
        with cam(c, 540, 800, lerp(1.12, 1.42, k), n, 5 * (0.3 < t < 0.6)):
            c.drawImage(pic("table", table), 0, 0)
            glow(c, 540, 830, 760, 0x58FF80, 0.2)
            with light(0.55, 0.62, 0.62):
                device(c, 540, 860, 1.08, n, 0.2 + 0.5 * (0.2 < t < 0.6), self.behind(0) if kitchen_ else cot_scene("empty", n), clamp(1.3 - abs(t - 0.42) / 0.16), "CAM 2" if kitchen_ else "CAM 1")

    def stalk(self, c, u, t):
        """The whole screen is the camera now, and it is walking."""
        n = self.now
        step = sum(n > a for a in self.jumps)
        since = min([abs(n - a) for a in self.jumps] + [t + 0.05])
        reach = ease(n, self.jumps[3] + 0.15, 0.6)
        bob = 7 * math.sin(n * 9)
        c.save()
        c.translate(0, bob)
        night_vision(c, -180, 320, 1440, 1066, self.behind(step, reach), n, clamp(1.2 - since / 0.1) * 0.9, "")
        c.restore()
        c.drawRect(rect(0, 0, W, 330 + bob), fill(0x020604))
        c.drawRect(rect(0, 1380 + bob, W, 600), fill(0x020604))
        f = V.font("txt", 40)
        c.drawString("CAM 2", 70, 400, f, fill(0xC8FFD0, 0.9))
        c.drawString("KITCHEN", 820, 400, f, fill(0xC8FFD0, 0.9))

    # ---------------------------------------------------------- rule five
    def corridor(self, c, u, t):
        n = self.now
        lit = [n < a for a in self.offs]                          # room 0 is the far end
        fall = min([n - a for a in self.offs if n >= a] + [9])
        vx, vy = 540, 760

        def ring(k):                                              # the walls k rooms away: left, top, right, bottom
            s = 1.32 * 0.62 ** k
            return vx - 520 * s, vy - 620 * s, vx + 520 * s, vy + 640 * s
        with cam(c, 540, 860, 1.04 + 0.04 * u, n, 5 * math.exp(-fall * 14)):
            c.clear(rgb(0x020308))
            for i in range(6):
                k = 5 - i                                         # draw from the far end
                far, near = ring(k + 1), ring(k)
                on = lit[i]
                q = 0 if on else math.exp(-max(0, n - self.offs[i]) * 12)
                lum = (1.0 if on else 0.035 + 0.35 * q)
                hum_ = 1 - 0.12 * (math.sin(n * 37 + i * 2) > 0.9)
                with light(1.0 * lum * hum_, 0.82 * lum * hum_, 0.58 * lum * hum_):
                    if k == 5:
                        c.drawRect(skia.Rect(*far), fill(0x6A5A50))
                        c.drawRect(rect(vx - 22, far[3] - 62, 44, 62), fill(0x2A2024))
                    c.drawPath(poly([(far[0], far[1]), (near[0], near[1]), (near[2], near[1]), (far[2], far[1])]), fill(0xB9A894))
                    c.drawPath(poly([(far[0], far[3]), (near[0], near[3]), (near[2], near[3]), (far[2], far[3])]), fill(0x7A5236))
                    for a, b in ((0, 1), (2, 1)):
                        c.drawPath(poly([(far[a], far[1]), (near[a], near[1]), (near[a], near[3]), (far[a], far[3])]), fill(0x8E8290 if a else 0x9A8E9A))
                        x1, x2 = lerp(far[a], near[a], 0.28), lerp(far[a], near[a], 0.72)            # a door on each side
                        t1, t2 = lerp(far[1], near[1], 0.28), lerp(far[1], near[1], 0.72)
                        b1, b2 = lerp(far[3], near[3], 0.28), lerp(far[3], near[3], 0.72)
                        c.drawPath(poly([(x1, lerp(t1, b1, 0.32)), (x2, lerp(t2, b2, 0.32)), (x2, b2), (x1, b1)]), fill(0x5A3F3C))
                    w = max(2, 9 * 0.62 ** k)
                    for x in (0, 2):
                        c.drawLine(far[x], far[1], near[x], near[1], pen(INK, w))
                        c.drawLine(far[x], far[3], near[x], near[3], pen(INK, w))
                    c.drawRect(skia.Rect(*far), pen(INK, w))
                ly, s = lerp(far[1], near[1], 0.5), 0.62 ** k
                if on or q > 0.05:
                    glow(c, vx, ly + 60 * s, 520 * s, 0xFFC870, 0.5 * (1 if on else q))
                c.drawLine(vx, ly, vx, ly + 52 * s, pen(INK, 9 * s))
                c.drawOval(rect(vx - 44 * s, ly + 40 * s, 88 * s, 50 * s), fill(0xFFF0C0 if on else 0x15161E))
                if k == 0:                                        # the floor she is standing on
                    with light(lum * hum_, 0.82 * lum * hum_, 0.58 * lum * hum_):
                        c.drawRect(rect(-200, near[3], 1500, 600), fill(0x7A5236))
            near = lit[5]
            with light(*((0.75, 0.66, 0.60) if near else (0.14, 0.16, 0.26))):
                mia_back(c, 540, 1530, 1.45, (10, 6), (10, 6), n)
        if not near and n > self.offs[5] + 0.3:                   # her torch
            k = flick(n, (self.offs[5] + 0.36,), 0.05)
            glow(c, 540, 700, 330, 0xFFE2A0, 0.35 * k)

    def ear(self, c, u, t):
        n = self.now
        g = self.loud("ear", n, self.breath)
        s = self.loud("slip", n, self.slip)
        shut = ease(n, self.clap - 0.06, 0.09)
        heard = ease(n, self.breath, 0.12)
        slips = self.slip - 0.25 < n < self.clap
        look = -0.95 * heard * (1 - ease(n, self.slip - 0.5, 0.2)) - 0.95 * ease(n, self.clap + 0.75, 0.7)
        z = 1.05 + 0.03 * t + 0.32 * ease(n, self.clap + 0.2, 1.8)
        with cam(c, 555, 830, z, n if n < self.clap else self.clap, 5 * g):
            c.drawImage(pic("plain", plain_dark), 0, 0)
            c.drawPaint(skia.Paint(Color=rgb(0x010206, 0.55)))
            with light(0.92, 0.80, 0.66):
                D.kid(c, 560, 1830, 2.7, "mia", (8, 4), (8, 4), n if n < self.clap else self.clap, legs=False, mood="forced" if slips else "shock", mouth=0.35 + 0.65 * s if slips else 0, look=look, wide=0.62, pale=0.45)
                if shut > 0:
                    y = lerp(1420, 1070, shut)
                    for k in (-1, 1):
                        limb(c, [(560 + k * 235, 1500), (560 + k * 205, y + 190), (560 + k * 70, y + 26)], 112, TOP, None, 13)
                    fingers(c, 560 + 96, y + 46, 1.25, -72, 4, mix(SKIN, 0xC9D3CF, 0.3), 62, 34, 0, 9)
                    fingers(c, 560 - 96, y + 30, 1.25, 72, 4, mix(SKIN, 0xC9D3CF, 0.3), 62, 34, 0, 9)
        torch(c, 555, 860, 830, 0.95, 1, 0.10)
        glow(c, 250 - 50 * g, 900, 60 + 130 * g, 0xCFE0FF, 0.34 * g, 0.6)                            # cold breath, at her ear

    # ---------------------------------------------------------- rule six
    def shadow(self, c, n):
        """Whoever is outside is too tall: the head is at the little window over the door."""
        with light(0.5, 0.65, 1.0):
            box(c, 306, 300, 468, 196, 0x8FA9C9, 70, 9)
        c.save()
        c.clipRRect(skia.RRect.MakeRectXY(rect(312, 306, 456, 184), 64, 64), True)
        glow(c, 540, 380, 330, 0x9FC0FF, 0.5)
        k, dark = ease(n, self.bangs[0], 0.12), 0x05060C
        c.translate(540, 446)
        c.scale(k, 1)
        c.drawRoundRect(rect(-150, 14, 300, 120), 46, 46, fill(dark))
        c.drawRect(rect(-19, -20, 38, 50), fill(dark))
        c.rotate(24 * ease(n, self.at("mum", "let") - 0.1, 0.5))
        c.drawOval(rect(-47, -128, 94, 126), fill(dark))
        for q in (-1, 1):                                         # her hair
            c.drawPath(curve([(0, -124), (q * 46, -110), (q * 56, -60), (q * 60, -14)]), pen(dark, 22))
        c.restore()

    def door(self, c, u, t):
        n = self.now
        hit = [n - a for a in self.bangs if n > a]
        jolt = 26 * math.exp(-(hit[-1] if hit else 9) * 11)
        z = 1.04 + 0.05 * ease(n, self.S["mum"], 2.2)
        with cam(c, 540 + jolt * 0.6, 840, z, n, jolt):
            c.drawImage(pic("hall", D.hall), 0, 0)
            self.shadow(c, n)
            for i in range(10):                                   # dust out of the frame
                q = hit[-1] if hit else 9
                if q < 0.8:
                    c.drawCircle(250 + i * 64, 250 + 700 * q * q + 40 * (i % 3), 5, fill(0xD8C8B0, 0.8 - q))
        torch(c, 540 + 20 * math.sin(n * 7), 800 + 14 * math.sin(n * 9), 760, 0.93, 1)

    def backs(self, c, u, t):
        n = self.now
        k = ease(u, 0.05, 0.95)
        with cam(c, 540, 850, 1.12 - 0.08 * k, n):
            c.drawImage(pic("hall", D.hall), 0, 0)
            self.shadow(c, n)
        torch(c, 540, 660, 700, 0.93, 1)
        walk = abs(math.sin(t * 5))
        with light(0.42, 0.42, 0.55):
            mia_back(c, 540 + 10 * math.sin(t * 5), lerp(1560, 1840, k) - 12 * walk, lerp(1.45, 2.25, k), (16, 10), (34, 110), n)

    def handle(self, c, u, t):
        n = self.now
        q = n - self.turned
        a = 0 if q < 0 else 34 * ease(q, 0, 1.1) + 1.5 * math.sin(n * 31) * (q < 1.1)
        with cam(c, 540, 830, 1.05 + 0.16 * u, n, 2.0 * (q > 0)):
            c.drawImage(pic("doorclose", door_close), 0, 0)
            c.drawPath(poly([(560, 840), (840, 960), (840, 1010), (560, 900)]), fill(0, 0.3))
            c.save()
            c.translate(540, 780)
            c.rotate(a)
            with light(0.8, 0.72, 0.6):
                box(c, -40, -42, 370, 84, 0xE0B34A, 40, 13)
                c.drawLine(0, -20, 280, -20, pen(0xFFE9A8, 11))
            c.restore()
            with light(0.8, 0.72, 0.6):
                c.drawCircle(540, 780, 74, fill(INK))
                c.drawCircle(540, 780, 61, fill(0xC9993A))
                c.drawCircle(524, 762, 18, fill(0xFFE9A8))
        torch(c, 560 + 14 * math.sin(n * 8), 800, 620, 0.96, 1, 0.12)

    # ---------------------------------------------------------- rule seven
    def unfold(self, c, u, t):
        n, S, E = self.now, self.S, self.E
        words = [self.at("none", w) for w in ("we", "don't", "have", "a", "baby")]
        flap = ease(n, self.flap, 0.7)
        down_ = ease(n, self.flap - 0.1, 0.9)
        grab = 1 - ease(t, 0, 0.35)
        k = sum(n >= a - 0.05 for a in words)
        all_ = ease(n, E["none"] + 0.12, 0.35)
        # the torch: on the list, stutters, dies, then finds the words one at a time
        gone = E["saw"] + 0.55
        if n < gone:
            x, y, r = lerp(320, 250, down_), lerp(600, 715, down_), lerp(470, 395, down_)     # the new part stays in the dark
            on = flick(n, (E["saw"] + 0.1, E["saw"] + 0.3, E["saw"] + 0.42), 0.07)
        elif k == 0:
            x, y, r, on = 200, 1035, 200, 0.0
            if words[0] - 0.75 < n < words[0] - 0.68:
                on = 0.35
        else:
            x, y = SEVEN[k - 1]
            q = n - words[k - 1] + 0.05
            on = 0.2 if q < 0.035 else 1.0
            r = (150, 205, 185, 105, 225)[k - 1]
            x, y, r = lerp(x, 320, all_), lerp(y, 1100, all_), lerp(r, 520, all_)
        near = ease(n, gone, 0.05)
        cy = lerp(lerp(540, 875, down_), 1100, near)
        z = lerp(1.28, 1.42 + 0.05 * (n - gone) if n > gone else 1.42, near)
        dx, dy = D.drift(n, 7)
        c.clear(rgb(0x06070C))
        c.save()
        c.translate(MID + dx, 850 + dy + 900 * grab)
        c.rotate(1.2 * math.sin(n * 1.3) - 2)
        c.scale(z, z)
        c.translate(-320, -cy)
        note(c, flap, seven=[1.0 if i < k else 0.0 for i in range(5)])
        for side in (-1, 1):                                      # her thumbs
            fingers(c, 320 + side * 372, 970 + 20 * side, 0.95, -side * 66, 1, mix(SKIN, 0xC9D3CF, 0.3), 70, 60, 0, 9)
        torch(c, x + 5 * math.sin(n * 8), y, r, 0.985, on, 0.13)
        c.restore()

    def looks(self, c, u, t):
        n = self.now
        d = ease(t, 0.35, 0.8)
        with cam(c, 550, lerp(830, 950, ease(t, 0.7, 0.7)), 1.12 + 0.06 * t, n):
            c.drawImage(pic("plain", plain_dark), 0, 0)
            c.drawPaint(skia.Paint(Color=rgb(0x010206, 0.55)))
            with light(0.92, 0.80, 0.66):
                D.kid(c, 560, 1830, 2.7, "mia", (8, 4), (8, 4), n, legs=False, mood="shock", look=0.75 * d, up=1.0 * d, wide=lerp(0.9, 0.6, d), pale=0.6, tilt=5 * d)
        torch(c, 555, 860, 820, 0.95, 1, 0.10)

    def tiny(self, c, u, t):
        """Down her sleeve, to her hand, and to the one that is holding it."""
        n = self.now
        if n >= self.out:
            return self.dark(c, n)
        d = ease(t, 0.0, 1.1)
        sq = math.exp(-abs(n - self.squeeze - 0.15) * 7)          # it squeezes
        on = flick(n, (self.out - 0.42, self.out - 0.2), 0.07)
        c.clear(rgb(0x05060B))
        dx, dy = D.drift(n, 7)
        z = 1.12 + 0.05 * t
        c.save()
        c.translate(MID + dx, 860 + dy)
        c.scale(z, z)
        c.translate(-560, -lerp(420, 830, d))
        with light(0.9, 0.8, 0.68):
            box(c, 40, -500, 330, 2600, LOW, 30, 14)                                                # her side
            box(c, 20, -500, 350, 1090, TOP, 40, 14)
            c.drawRect(rect(27, 150, 336, 110), fill(0xF2C94C))
            tw = 2.5 * math.sin(n * 17)
            limb(c, [(470, -400), (500, 100), (520 + tw, 520)], 150, TOP, None, 14)
            box(c, 436 + tw, 505, 170, 56, 0x7F52B8, 20, 12)
            fingers(c, 522 + tw, 590, 1.55, 180, 4, SKIN, 74, 34, -1, 9)
        with light(0.86, 0.84, 0.88):                              # up out of the dark: a very small arm
            p = curve([(1000, 1330), (850, 1130), (690 + tw, 900)])
            c.drawPath(p, pen(INK, 106))
            c.drawPath(p, pen(0xE9E6EC, 80))
            c.drawPath(curve([(760, 1010), (735, 965), (690 + tw, 900)]), pen(INK, 88))
            c.drawPath(curve([(760, 1010), (735, 965), (690 + tw, 900)]), pen(TINY, 64))
            c.drawLine(716, 1010, 806, 958, pen(INK, 44))
            c.drawLine(716, 1010, 806, 958, pen(0xE9E6EC, 26))
            hx, hy = 640 + tw, 838
            c.drawCircle(hx + 14, hy + 22, 62, fill(INK))
            c.drawCircle(hx + 14, hy + 22, 51, fill(TINY))
            for i in range(4):                                    # four little fingers, right round two of hers
                y = hy - 34 + i * 31
                x2 = hx - lerp(128, 142, sq) + 10 * abs(i - 1.5)
                q = curve([(hx + 14, y + 10), (hx - 60, y - 8 - 7 * sq), (x2, y + 6)])
                c.drawPath(q, pen(INK, 43))
            for i in range(4):
                y = hy - 34 + i * 31
                x2 = hx - lerp(128, 142, sq) + 10 * abs(i - 1.5)
                q = curve([(hx + 14, y + 10), (hx - 60, y - 8 - 7 * sq), (x2, y + 6)])
                c.drawPath(q, pen(TINY, 27))
                c.drawOval(rect(x2 - 9, y - 1, 17, 14), fill(0x6A6470))                               # dirty nails
        torch(c, 570, lerp(430, 830, d), 520, 0.975, on, 0.14)
        c.restore()

    # ---------------------------------------------------------- sound
    def soundtrack(self, path, old=False):
        import soundfile as sf
        from scipy.signal import butter, fftconvolve, resample_poly, sosfilt
        S, E, n = self.S, self.E, int(self.dur * SR)
        m = K.Mix(self)                                           # only for its noises
        rng = np.random.default_rng(11)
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

        def up(s, loud=0.12):                                     # speech at 24 kHz -> 48 kHz at an even loudness
            s = resample_poly(s.astype(np.float64), 2, 1)
            return s / np.sqrt(np.mean(s[np.abs(s) > 0.02 * np.abs(s).max()] ** 2)) * loud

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
            d = b - a
            x = strings(notes, d, bend) * np.linspace(0, 1, int(d * SR)) ** 3
            x += 0.5 * band(rng.normal(0, 1, len(x)), 400, 3000) * np.linspace(0, 1, len(x)) ** 4
            x[-200:] *= np.linspace(1, 0, 200)
            both(a, x, g)

        def shriek(t, g, d=2.0):
            u = np.arange(int(d * SR)) / SR
            both(t, strings([466, 494, 523, 740, 784], d, 0.05) * np.minimum(1, u / 0.01) * np.exp(-u * 2.4), g)
            both(t, boom(d, 38), g * 1.5)

        def static(t, d, g, pan=0.0):
            x = band(rng.normal(0, 1, int(d * SR)), 900, 6000) * (0.4 + 0.6 * np.repeat(rng.random(int(d * 90) + 2), SR // 90)[:int(d * SR)])
            k = min(300, len(x) // 3)
            x[:k] *= np.linspace(0, 1, k)
            x[-k:] *= np.linspace(1, 0, k)
            both(t, x, g, pan, 0.15)

        def click(t, g=0.5, k=0.8):
            both(t, slow("ui_toggle_1", k), g, 0.15, 0.25)
            both(t + 0.012, slow("metal_2", 0.5), g * 0.25, 0.15, 0.2)

        def heart(t, g):
            u = np.arange(int(0.35 * SR)) / SR
            b = np.sin(2 * PI * (46 * u + 0.9 * (1 - np.exp(-u * 40)))) * np.exp(-u * 13)
            put(fx, t, b, g)
            put(fx, t + 0.26, b, g * 0.7)

        # voices
        for sid, _, _, who in self.lines:
            s = up(self.clips[sid])
            if who == "baby":                                     # through the monitor's little speaker
                s = np.tanh(band(s, 420, 3300, 3) * 7) * 0.15
                put(voice, S[sid], s, 1.7)
                put(wet, S[sid], s, 0.30)
                put(voice, S[sid] + 0.004, s, 0.2, -0.8)
            elif who == "mum":                                    # through a thick door, and not alone
                deep = up(self.low)
                deep = deep * np.linspace(0.25, 1.0, len(deep))
                k = min(len(s), len(deep))
                s = low(s[:k] * 1.15 + deep[:k] * 0.55, 2100)
                put(voice, S[sid], s, 1.2)
                put(wet, S[sid], s, 0.5)
            else:
                g = 0.88 if sid in ("saw", "none") else 1.0
                put(voice, S[sid], low(s, 5400, 1), g)
                put(wet, S[sid], low(s, 3000), 0.05)

        # the giggle that joins the end to the start
        g = up(self.extra["main"][0], 0.13)
        put(voice, self.gigs, band(g, 250, 7500, 1), 1.15, 0.12)
        put(wet, self.gigs, g, 0.42)

        # the air in the house: goes round without a join
        tone = m.file("amb_house")
        tone = np.tile(tone, (n + SR) // len(tone) + 1)[:n + SR]
        loop = tone[:n].copy()
        fade = np.linspace(0, 1, SR)
        loop[:SR] = loop[:SR] * fade ** 0.5 + tone[n:n + SR] * (1 - fade) ** 0.5
        for k in range(2):
            air[:n, k] += (np.roll(loop, k * 7919) * 0.05).astype(np.float32)
        u = np.arange(n) / SR
        hum = sum(np.sin(2 * PI * f * u + 1.5 * np.sin(2 * PI * r * u)) * q for f, r, q in ((55, 0.07, 1), (55.7, 0.05, 1), (82.6, 0.09, 0.5), (116.5, 0.11, 0.35), (164, 0.06, 0.16)))
        marks = [(0, 0), (self.TORCH_ON, 0), (S["one"], 0.7), (E["laughs"], 1.0), (S["night"] - 0.4, 0.3), (E["joke"], 0.2), (E["joke"] + 0.4, 0.8), (S["two"], 0.7), (E["steps"], 0.5),
                 (self.thuds[0] - 0.2, 0.0), (self.thuds[2] + 0.3, 0.0), (S["three"] - 0.3, 0.9), (S["name"], 0.5), (self.sat, 0.0), (E["mia"] + 0.2, 0.0), (S["never"], 0.7), (E["never"], 1.0),
                 (S["cot"], 0.6), (S["you"], 1.0), (self.jumps[3], 1.4), (S["five"], 0.7), (self.offs[5], 1.0), (self.offs[5] + 0.05, 0.0), (self.bangs[0], 0.0), (E["mum"], 0.6), (S["early"], 0.7),
                 (self.turned, 0.6), (S["saw"] - 1.0, 1.2), (S["saw"], 0.5), (E["saw"] + 0.55, 0.4), (E["saw"] + 0.6, 0.0), (E["none"] + 0.3, 0.0), (self.hold, 0.7), (self.out - 0.02, 1.2), (self.out, 0), (self.dur, 0)]
        lvl = np.interp(u, *zip(*marks))
        air[:n] += (hum * lvl * 0.05)[:, None].astype(np.float32)

        # a music box: first sweet, then missing notes
        tune = [0, 7, 3, 7, 8, 7, 3, None, -2, 5, 2, 5, 7, 5, 2, None, -4, 3, 0, 3, 6, 3, 0, None]
        for a, b, g, beat in ((S["night"] - 0.3, E["joke"] + 0.4, 0.055, 0.30), (S["two"] + 0.8, S["steps"] + 1.2, 0.04, 0.46), (S["never"], E["never"] - 0.3, 0.028, 0.5)):
            k, t = 0, a
            while t < b:
                if tune[k % 24] is not None:
                    both(t, m.tone(1046.5 * 2 ** (tune[k % 24] / 12) * (1 + rng.uniform(-0.005, 0.005)), 1.8, 3.2, (1, 0, 0.35, 0, 0.12)), g, 0.3 * math.sin(k), 0.5)
                k, t = k + 1, t + beat

        # the hook
        click(self.TORCH_ON, 0.7)
        both(self.TORCH_ON + 0.03, boom(1.2, 40), 0.35)
        leave = self.at("laughs", "leave")
        for i in range(3):
            both(leave + 0.12 * i, slow("ui_scratch_%d" % (i + 1), 1.2), 0.22, 0.2)
        both(leave - 0.05, boom(1.6, 38), 0.6)
        rise(leave, S["night"] - 0.42, 0.10)
        for d in (0.45, 0.6):
            click(E["laughs"] + d, 0.22, 0.6)
        # the car
        v = np.arange(int(2.6 * SR)) / SR
        revs = low(np.sign(np.sin(2 * PI * (46 * v + 13 * v ** 2))) + rng.normal(0, 0.8, len(v)), 520) * np.minimum(1, v / 0.1) * np.exp(-np.maximum(0, v - 0.7) * 1.5)
        for q, side in ((np.linspace(1, 0.15, len(v)), -0.5), (np.linspace(0.2, 1, len(v)), 0.9)):
            both(S["night"] - 0.35, revs / np.abs(revs).max() * q, 0.24, side)
        skid = band(rng.normal(0, 1, int(0.6 * SR)), 900, 2600) * np.sin(PI * np.linspace(0, 1, int(0.6 * SR))) ** 2
        both(S["night"] - 0.3, skid, 0.09, -0.2)
        a0 = self.at("seven", "seven") - 0.05
        for i in range(7):
            both(a0 + 0.07 * i, m.tone(523 * 2 ** ([0, 2, 3, 5, 7, 8, 11][i] / 12), 0.5, 10), 0.09, -0.6 + 0.2 * i)
        for i in range(9):
            if rng.random() < 0.7:
                static(E["joke"] + 0.35 + 0.06 * i, 0.04, 0.10)
        click(E["joke"] + 0.9, 0.4, 0.6)
        # the numbers
        for i, a in enumerate(self.slams):
            both(a - 0.02, m.noise(0.22, 300, 2500), 0.10)
            both(a + 0.09, boom(1.5, 36 - i), 0.95)
            both(a + 0.09, slow("metal_heavy_%d" % i, 0.75), 0.42)
            put(fx, a + 0.62, m.tone(392 * 2 ** (i / 12), 0.4, 12), 0.05)
        # two: footsteps overhead, from the right to straight above
        for a, pan, g in zip(self.thuds, (0.85, 0.45, 0.0), (0.75, 0.9, 1.1)):
            both(a, low(boom(0.6, 58), 400), g, pan, 0.5)
            both(a, low(slow("step_wood_2", 0.55), 900), g * 0.95, pan, 0.5)
            both(a + 0.10, slow("wood_knock_3", 2.0) * 0.6, 0.07, pan)
            both(a + 0.15, m.noise(0.7, 2500, 7000), 0.018, pan)
        for i in range(3):
            heart(self.thuds[2] + 0.75 + 0.62 * i, 0.32 + 0.05 * i)
        # three
        for a, d, g in ((S["three"] + 0.7, 0.25, 0.07), (S["name"] + 0.5, 0.18, 0.06), (E["name"] + 0.35, 0.3, 0.09), (self.sat - 0.18, 0.46, 0.18), (E["mia"] + 0.05, 0.22, 0.10)):
            static(a, d, g)
        both(E["mia"] + 0.12, boom(2.2, 34), 0.75)
        both(E["mia"] + 0.12, strings([587, 622, 659], 2.6) * np.sin(PI * np.linspace(0, 1, int(2.6 * SR)) ** 0.5) ** 2, 0.05)
        t, gap = S["never"], 0.85
        while t < S["four"] - 0.4:
            heart(t, 0.36)
            t, gap = t + gap, gap * 0.95
        # four
        static(S["cot"] - 0.36, 0.42, 0.16)
        both(S["cot"] + 0.02, strings([466, 494], 1.6, -0.2) * np.exp(-np.arange(int(1.6 * SR)) / SR * 2.2), 0.07)
        static(E["cot"] + 0.35 + 0.24, 0.38, 0.22)
        both(E["cot"] + 0.8, boom(1.8, 36), 0.5)
        for i, a in enumerate(self.jumps):
            static(a - 0.07, 0.17, 0.17 + 0.03 * i, (-0.6, 0.6, -0.4, 0)[i])
            both(a, low(slow("step_wood_%d" % i, 0.8), 1500), 0.40 + 0.12 * i, (-0.6, 0.6, -0.4, 0)[i])
        rise(self.jumps[0], S["five"] - 0.14, 0.17)
        # five: clunk, clunk, clunk
        for i, a in enumerate(self.offs):
            near = (i + 1) / 6
            both(a, slow("metal_heavy_%d" % (i % 5), 0.65), 0.16 + 0.42 * near, 0.35 * (-1) ** i * near, 0.8 - 0.5 * near)
            both(a, boom(0.7, 50), 0.12 + 0.45 * near)
        click(self.offs[5] + 0.32, 0.4)
        ear = up(self.extra["ear"][0], 0.13)
        breath = band(rng.normal(0, 1, len(ear)), 600, 4000) * np.convolve(np.abs(ear), np.ones(1200) / 1200, "same")
        put(voice, self.breath, ear + breath * 0.8, 1.05, -1.0)                                      # in the left ear only
        slip = up(self.extra["slip"][0], 0.10)
        put(voice, self.slip, slip, 0.85, 0.1)
        put(wet, self.slip, slip, 0.12)
        both(self.clap, slow("hit_soft_1", 0.9), 0.5, 0, 0)
        # six
        for i, a in enumerate(self.bangs):
            both(a, slow("door_close_1", 0.75), 1.0, 0, 0.6)
            both(a, slow("wood_knock_2", 0.55), 1.0, 0, 0.6)
            both(a, boom(0.8, 52), 1.1)
            both(a + 0.02, slow("metal_1", 0.9), 0.22, 0.4)
        shriek(self.bangs[0], 0.34, 1.6)
        for i in range(6):
            both(S["six"] + 0.35 + 0.52 * i, low(slow("step_wood_%d" % (i % 5), 1.0), 2500), 0.16, 0.1)
        for i in range(7):
            both(self.turned + 0.15 * i, slow("metal_%d" % (i % 5), 0.5 + 0.03 * i), 0.10 + 0.012 * i, 0.2)
        d = 1.15
        v = np.arange(int(d * SR)) / SR
        creak = band(np.sign(np.sin(2 * PI * np.cumsum(38 + 30 * np.sin(PI * v / d) + 9 * rng.normal(0, 1, len(v)).cumsum() / 900) / SR)), 500, 2400) * np.sin(PI * v / d)
        both(self.turned, creak / np.abs(creak).max(), 0.11, 0.2)
        rise(E["early"] + 0.1, S["saw"] - 1.0, 0.20)
        # seven
        for a, g in ((S["saw"] - 0.95, 0.30), (self.flap, 0.34), (self.flap + 0.22, 0.24)):
            q = band(rng.normal(0, 1, int(0.35 * SR)), 1800, 8000) * np.repeat(rng.random(40) ** 3, int(0.35 * SR) // 40 + 1)[:int(0.35 * SR)] * np.linspace(1, 0, int(0.35 * SR))
            both(a, q / np.abs(q).max(), g * 0.7, 0.1, 0.2)
        for d in (0.1, 0.3, 0.42, 0.55):
            click(E["saw"] + d, 0.26, 0.6)
        click(self.at("none", "we") - 0.75, 0.16, 0.6)
        for i, w in enumerate(("we", "don't", "have", "a", "baby")):
            both(self.at("none", w) - 0.05, slow("ui_toggle_1", 0.6), 0.14)
        both(self.at("none", "baby") + 0.05, boom(3.0, 32), 1.0)
        # what is holding her hand
        for i in range(4):
            heart(E["none"] + 0.95 + 0.85 * i, 0.30 + 0.05 * i)
        thin = strings([1174, 1245], 2.6) * np.linspace(0, 1, int(2.6 * SR)) ** 2
        thin[-300:] *= np.linspace(1, 0, 300)
        both(self.out - 2.6, thin, 0.05)
        both(self.hold + 0.75, boom(2.4, 34), 0.8)
        both(self.squeeze, slow("cloth_2", 0.7), 0.30, 0.3)
        for d in (0.42, 0.2):
            click(self.out - d, 0.25, 0.6)
        click(self.out, 0.75)

        # a big empty house: noise dying away, a different one in each ear
        k = int(1.7 * SR)
        room = np.stack([low(rng.normal(0, 1, k), 3800) * np.exp(-np.arange(k) / SR * 3.6) for _ in range(2)], 1)
        room /= np.sqrt((room ** 2).sum(0))
        tail = np.stack([fftconvolve(wet[:, i], room[:, i])[:size] for i in range(2)], 1)

        # dead silence: after she covers her mouth, and before the words of rule seven
        sec = np.arange(size) / SR
        for a, b in ((self.clap + 0.22, self.bangs[0]), (self.offs[5] + 0.7, self.breath)):
            gate = np.clip(np.maximum(a - sec, sec - b) / 0.10 + (sec >= b), 0, 1)[:, None]
            tail, fx, air = tail * gate, fx * gate, air * gate
        cut = np.clip((self.out - sec) / 0.05, 0, 1) + (sec > self.out + 0.55)                        # the torch takes the noise with it
        fx, tail = fx * np.clip(1 - (sec >= self.out + 0.35) * (sec < self.out + 0.5), 0, 1)[:, None], tail * np.clip(cut + 0.35, 0, 1)[:, None]
        env = np.convolve((np.abs(voice).max(1) > 0.02).astype(np.float32)[::200], np.ones(60) / 60, "same")
        duck = (1 - 0.35 * np.clip(np.repeat(env, 200)[:size] * 2, 0, 1))[:, None]
        mixd = voice * 1.15 + (fx * 0.62 + air + tail * 0.8) * duck
        ring = mixd[:n].copy()
        ring[:size - n] += mixd[n:]                               # what rings on after the end is heard at the start
        sf.write(path, np.tanh(ring * 1.05) * 0.9, SR)

    def thumbnail(self, out):
        s = skia.Surface(W * 2, H * 2)
        c = s.getCanvas()
        c.scale(2, 2)
        c.clear(rgb(0x04050A))
        self.now = self.clap + 0.5
        c.save()
        c.translate(540, 900)
        c.scale(1.32, 1.32)
        c.translate(-555, -930)
        self.ear(c, 0, 0.3)
        c.restore()
        glow(c, 540, 1040, 640, 0xFFE2A0, 0.20)
        with light(0.95, 0.92, 0.95):                              # four tiny fingers on her shoulder
            for i in range(4):
                x = 122 + i * 50
                q = curve([(x - 8, 1266), (x, 1290), (x + 6, 1366 - 10 * abs(i - 1.5))])
                c.drawPath(q, pen(INK, 58))
            for i in range(4):
                x = 122 + i * 50
                q = curve([(x - 8, 1266), (x, 1290), (x + 6, 1366 - 10 * abs(i - 1.5))])
                c.drawPath(q, pen(TINY, 38))
                c.drawOval(rect(x - 6, 1360 - 10 * abs(i - 1.5), 24, 19), fill(0x6A6470))
        D.Film.finish(None, c, 0)
        headline(c, "DON'T", 330, 640, 0xFFF6DF)
        headline(c, "LAUGH BACK", 1600, 960, RED)
        s.makeImageSnapshot().save(out, skia.kJPEG)


if __name__ == "__main__":
    Film.main()
