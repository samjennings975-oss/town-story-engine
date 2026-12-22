"""How Eratosthenes measured the Earth with a stick: a bright maths and history Short. How to run it: see tools/short_kit.py.

The angles, slices, shadows and distances on screen are worked out here, not typed in. The globe is drawn by earth.py.

History, checked against these:
  library, Beta, well, shadow      mathshistory.st-andrews.ac.uk/Biographies/Eratosthenes, en.wikipedia.org/wiki/Eratosthenes
  the 5,000 stadia                 nobody knows how they were measured. Often said to be paced out by professional walkers;
                                   kiwihellenist.blogspot.com/2023/06 argues they were travellers' estimates. The video says so on screen.
  how close                        the length of his stadion is disputed: 157.5 m gives 1.6% too small, the common 185 m gives 16% too
                                   big. So the script says "one popular guess", and both are on screen.
  Columbus                         spectrum.ieee.org/columbuss-geographical-miscalculations (he used al-Farghani's shorter degree, and
                                   read it in shorter miles: a world about 25% too small)
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import skia

import short_kit as K
from archimedes_pi import box, label, path, person, ship
from earth import DELTA, NILE, globe, place
from newton_leibniz import cross, eq, figure, floor, hand, stamp, wob
from pendulum_thumbnail import headline
from pendulum_video import ARM, CREAM, INK, MID, NIGHT, PI, arrow, ease, fill, lerp, mix, pen, pop, text

P = 0.36
YEL, RED, MINT, LILAC = ARM
SAND, SKIN, HAIR, TOGA, WOOD, WATER = 0xE0B96F, 0xD99B6C, 0x4A2E20, 0xF7F1E3, 0x8A5A34, 0x3FA9F5
ALEX, SYENE = (29.9, 31.2), (32.9, 24.1)
DEG = 7.2                                                         # the shadow's angle, a fiftieth of a circle
SLICES = round(360 / DEG)
WALKED = 5000                                                     # stadia from Alexandria to Syene
ROUND = WALKED * SLICES
REAL = 40008                                                      # km around the Earth through the poles
SHORT_ONE, LONG_ONE = ROUND * 0.1575, ROUND * 0.185               # his answer in km, for two lengths of the stadion


# ------------------------------------------------------------------ people and things
def greek(c, x, y, s, la=8, ra=8, look=0.0, mood="ok", face=1, t=0.0, talk=False, walk=0.0, trim=0xF08A3C, hair=HAIR, sweat=0.0, tilt=0.0):
    """Eratosthenes, or anyone else in a tunic, standing on (x, y), about 400 tall at s = 1. la, ra: the arms on the left and
    right, 0 hanging .. 180 up (hand() from newton_leibniz.py says where the hand is). walk: how far the legs swing, 0 .. 1."""
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(s * face, s)
    for k in (-1, 1):
        c.save()
        c.translate(k * 36, -120)
        c.rotate(30 * walk * k * math.sin(t * 9))
        box(c, -30, 0, 60, 120, SKIN)
        box(c, -34, 96, 72, 24, 0x7A4B2A, 6)
        c.restore()
    for side, ang in ((-1, la), (1, ra)):
        c.save()
        c.translate(side * 86, -254)
        c.rotate(-side * ang)
        box(c, -24, 50, 48, 86, SKIN, 14)
        box(c, -28, -16, 56, 76, TOGA)
        c.restore()
    skirt = path([(-78, -276), (78, -276), (84, -84), (-84, -84)])
    c.drawPath(skirt, fill(TOGA))
    c.drawPath(skirt, pen(INK, 6))
    c.drawRect(skia.Rect.MakeLTRB(-80, -106, 80, -90), fill(trim))
    sash = path([(78, -272), (28, -272), (-79, -168), (-80, -124), (-54, -124)])
    c.drawPath(sash, fill(trim))
    c.drawPath(sash, pen(INK, 5))
    c.translate(0, -276)
    c.rotate(look * 8)
    box(c, -58, -116, 116, 114, SKIN, 26)
    ex = look * 7
    for q, col in ((5, INK), (0, hair)):                          # curls and a beard
        for bx, by, r in [(-54, -104, 24), (-28, -124, 26), (4, -130, 27), (34, -122, 25), (56, -102, 22), (-62, -76, 16), (62, -76, 16)]:
            c.drawCircle(bx, by, r + q, fill(col))
        for bx, by, r in [(-48, -22, 17), (-30, 2, 20), (0, 12, 23), (30, 2, 20), (48, -22, 17)]:
            c.drawCircle(bx, by, r + q, fill(col))
    c.drawRect(skia.Rect.MakeLTRB(-50, -34, 50, 0), fill(hair))
    blink = (t * 0.37 + x * 0.001) % 1 > 0.965
    for k in (-1, 1):
        if blink or mood in ("smug", "tired"):
            c.drawLine(k * 24 - 9 + ex, -64, k * 24 + 9 + ex, -64, pen(INK, 7))
        else:
            c.drawCircle(k * 24 + ex, -64, 11 if mood == "shock" else 8, fill(INK))
        up, dn = {"angry": (-90, -76), "sad": (-82, -92), "tired": (-82, -90), "shock": (-98, -98)}.get(mood, (-86, -86))
        c.drawLine(k * 38 + ex, up, k * 12 + ex, dn, pen(hair, 8))
    if (talk and wob(t, 22) > 0) or mood in ("shock", "tired"):
        c.drawOval(skia.Rect.MakeXYWH(-13 + ex, -38, 26, 24), fill(0x7A2230))
        c.drawOval(skia.Rect.MakeXYWH(-13 + ex, -38, 26, 24), pen(INK, 5))
    elif mood in ("sad", "angry"):
        c.drawArc(skia.Rect.MakeXYWH(-16 + ex, -32, 32, 20), 200, 140, False, pen(CREAM, 6))
    else:
        c.drawArc(skia.Rect.MakeXYWH(-17 + ex, -46, 34, 26), 20, 140, False, pen(CREAM, 7))
    if sweat > 0:
        for i in range(4):
            u = (t * 1.4 + i * 0.27) % 1
            sg = 1 if i % 2 else -1
            c.drawCircle(sg * (62 + 50 * u), -110 - 50 * u + 130 * u * u, 9 * (1 - 0.5 * u), fill(0x9AD8FF, sweat * (1 - u)))
    c.restore()


def rod(c, x0, y0, x1, y1, w=16, glow=0.0):
    """The stick."""
    if glow > 0:
        for i in (5, 3):
            c.drawLine(x0, y0, x1, y1, pen(YEL, w * i * 0.8, 0.22 * glow))
    c.drawLine(x0, y0, x1, y1, pen(INK, w + 10))
    c.drawLine(x0, y0, x1, y1, pen(0xB47B47, w))


def sun(c, x, y, r, t, k=1.0):
    if k <= 0.01:
        return
    c.drawCircle(x, y, r * 1.9 * k, fill(YEL, 0.14))
    for i in range(12):
        a = i * PI / 6 + t * 0.5
        r0, r1 = r * 1.18 * k, r * (1.46 + 0.08 * wob(t, 5, i)) * k
        c.drawLine(x + r0 * math.cos(a), y + r0 * math.sin(a), x + r1 * math.cos(a), y + r1 * math.sin(a), pen(YEL, r * 0.13))
    c.drawCircle(x, y, r * k, fill(YEL))
    c.drawCircle(x, y, r * k, pen(0xF08A3C, r * 0.09))


def clock(c, x, y, r, t):
    c.drawCircle(x, y, r, fill(CREAM))
    c.drawCircle(x, y, r, pen(INK, 8))
    for i in range(12):
        a = i * PI / 6
        c.drawLine(x + r * 0.76 * math.sin(a), y - r * 0.76 * math.cos(a), x + r * 0.86 * math.sin(a), y - r * 0.86 * math.cos(a), pen(INK, 5))
    a = 0.05 * wob(t, 9)
    for ln, w in ((0.68, 7), (0.46, 11)):
        c.drawLine(x, y, x + r * ln * math.sin(a), y - r * ln * math.cos(a), pen(INK if w < 9 else RED, w))


def scroll(c, x, y, s=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    box(c, -62, -17, 124, 34, 0xFFF0CC, 10)
    c.drawRect(skia.Rect.MakeLTRB(-10, -16, 10, 16), fill(RED))
    for k in (-1, 1):
        box(c, k * 66 - 8, -22, 16, 44, WOOD, 5)
    c.restore()


def camel(c, x, y, s, t):
    """A camel walking right, very pleased with itself."""
    col, dark = 0xC98B4B, 0x8F5E2E
    c.save()
    c.translate(x, y + 5 * s * wob(t, 12))
    c.scale(s, s)
    for i, lx in enumerate((-100, -60, 70, 110)):
        c.save()
        c.translate(lx, -190)
        c.rotate(20 * wob(t, 9, i * PI * 0.5 + (PI if i % 2 else 0)))
        box(c, -15, 0, 30, 190, mix(col, dark, 0.5 if i % 2 else 0), 10)
        c.restore()
    p = skia.Path()
    p.moveTo(-150, -200)
    p.cubicTo(-160, -300, -110, -300, -80, -310)
    p.cubicTo(-60, -400, -10, -400, 5, -310)
    p.cubicTo(30, -400, 85, -400, 100, -300)
    p.cubicTo(150, -260, 180, -300, 190, -390)
    p.lineTo(236, -380)
    p.cubicTo(240, -260, 180, -180, 110, -170)
    p.lineTo(-120, -170)
    p.close()
    c.drawPath(p, fill(col))
    c.drawPath(p, pen(INK, 7))
    c.drawLine(-150, -240, -178, -160, pen(INK, 16))
    c.drawLine(-150, -240, -178, -160, pen(dark, 8))
    box(c, 176, -440, 130, 66, col, 26)
    box(c, 184, -462, 20, 34, col, 8)
    c.drawLine(222, -418, 246, -418, pen(INK, 7))
    c.drawArc(skia.Rect.MakeXYWH(248, -420, 46, 32), 20, 130, False, pen(INK, 6))
    c.restore()


def pyramid(c, x, y, w, a=1.0):
    h = w * 0.62
    c.drawPath(path([(x - w / 2, y), (x, y - h), (x + w / 2, y)]), fill(0xC99B55, a))
    c.drawPath(path([(x + w * 0.12, y), (x, y - h), (x + w / 2, y)]), fill(0x9C7238, a))
    c.drawPath(path([(x - w / 2, y), (x, y - h), (x + w / 2, y)]), pen(INK, 6, a))


def lighthouse(c, x, y, s, t):
    """The lighthouse of Alexandria."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for w, y0, y1 in ((150, 0, 230), (104, 230, 390), (66, 390, 480)):
        box(c, -w / 2, -y1, w, y1 - y0, 0xE9DFC8, 4)
        c.drawRect(skia.Rect.MakeLTRB(-9, -(y0 + y1) / 2 - 24, 9, -(y0 + y1) / 2 + 16), fill(INK))
    c.drawCircle(0, -510, 30 + 4 * wob(t, 13), fill(0xF08A3C))
    c.drawCircle(0, -505, 16 + 3 * wob(t, 17), fill(YEL))
    c.restore()


def palm(c, x, y, s, t):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    p = skia.Path()
    p.moveTo(0, 0)
    p.quadTo(-10, -160, 34, -300)
    c.drawPath(p, pen(INK, 40))
    c.drawPath(p, pen(WOOD, 28))
    for i in range(6):
        a = math.radians(-170 + 32 * i) + 0.05 * wob(t, 3, i)
        q = skia.Path()
        q.moveTo(34, -300)
        ex, ey = 34 + 190 * math.cos(a), -300 + 130 * math.sin(a) + 60
        q.quadTo(34 + 110 * math.cos(a), -330 + 120 * math.sin(a), ex, ey)
        q.quadTo(34 + 90 * math.cos(a), -285 + 90 * math.sin(a), 34, -300)
        c.drawPath(q, fill(0x2E9B5B))
        c.drawPath(q, pen(INK, 5))
    c.restore()


def door(c, x, y, s):
    """His front door, standing on (x, y), 700 tall at s = 1."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    box(c, -290, -760, 580, 760, 0xE9DFC8, 8)
    roof = path([(-340, -756), (0, -900), (340, -756)])
    c.drawPath(roof, fill(0xE9DFC8))
    c.drawPath(roof, pen(INK, 7))
    box(c, -215, -690, 430, 690, 0x2C6E8F, 8)
    for k in (-1, 1):
        c.drawLine(k * 160, -650, k * 160, -20, pen(0x1E4F69, 8))
    c.drawCircle(178, -300, 17, fill(YEL))
    c.drawCircle(178, -300, 17, pen(INK, 5))
    c.restore()


def capital(c, s, x, y, size, col, k=1.0, rot=0.0):
    if k <= 0.01:
        return
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    label(c, s, 0, 0, size, col, 1, k)
    c.restore()


def wedge(c, x, y, r, a0, a1, col, a):
    """A slice of a circle. Angles in degrees, clockwise from straight up."""
    p = skia.Path()
    p.moveTo(x, y)
    p.arcTo(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), a0 - 90, a1 - a0, False)
    p.close()
    c.drawPath(p, fill(col, a))


def note(c, s, y, a, size=42):
    text(c, s, MID, y, size, CREAM, a)


class Film(K.Maths):
    SCRIPT = [
        ("hook", "Over two thousand years ago, a man measured the entire planet.", 0.3),
        ("stick", "With a stick.", 0.8),
        ("this", "This is Eratosthenes.", P),
        ("lib", "He ran the most famous library in the world.", P),
        ("good", "He was brilliant at everything, but never quite the best at anything.", P),
        ("beta", "So people nicknamed him Beta.", P),
        ("two", "As in, number two.", 0.9),
        ("well", "One day he heard about a well in the south of Egypt.", P),
        ("noon", "At noon on the longest day of the year, sunlight went straight down to the bottom.", P),
        ("none", "No shadows at all.", 0.6),
        ("alex", "But in Alexandria, at the very same moment, a stick did have a shadow.", P),
        ("sun", "Same sun.", 0.25),
        ("time", "Same time.", 0.3),
        ("why", "So why?", 0.6),
        ("curve", "Because the ground is curved.", 1.0),
        ("angle", "He measured the angle of the shadow.", P),
        ("seven", "Seven point two degrees.", 0.5),
        ("centre", "And that's the same as the angle between the two cities, from the centre of the Earth.", 0.6),
        ("full", "A full circle is three hundred and sixty.", P),
        ("fifty", "So this slice fits exactly fifty times.", 0.9),
        ("walk", "Now he just needed the distance between the cities.", P),
        ("five", "About five thousand stadia.", 0.5),
        ("times", "Times fifty.", 0.4),
        ("total", "Two hundred and fifty thousand stadia, all the way around the world.", 0.8),
        ("unsure", "We're not sure how long his stadia were.", P),
        ("close", "But on one popular guess, he was within two percent.", 0.5),
        ("with", "With a stick, a shadow, and a well.", 0.8),
        ("col", "Seventeen hundred years later, Columbus trusted a smaller number.", P),
        ("crash", "And crashed into America.", 0.8),
        ("not", "Not bad for number two.", 0.5),
        ("end", "Like if he deserves an A!", 1.6),
    ]
    NUMBERS = {("seven", "point", "two"): "7.2", ("three", "hundred", "and", "sixty"): "360", ("five", "thousand"): "5,000",
               ("two", "hundred", "and", "fifty", "thousand"): "250,000"}
    SCENES = [("hook", 0, "pull_back"), ("stick", -0.12, "with_stick"), ("this", -0.25, "library"), ("good", -0.2, "second_best"),
              ("beta", -0.2, "name_door"), ("well", -0.2, "egypt"), ("noon", -0.2, "well"), ("alex", -0.2, "shadow"),
              ("sun", -0.12, "both"), ("curve", -0.15, "bend"), ("angle", -0.2, "measure"), ("centre", -0.2, "centre"),
              ("full", -0.2, "slices"), ("walk", -0.2, "walk"), ("times", -0.2, "multiply"), ("unsure", -0.2, "how_long"),
              ("close", -0.2, "compare"), ("with", -0.12, "three_things"), ("col", -0.2, "columbus"), ("not", -0.2, "name_door")]
    THUMB = ("stick+0.5", "WHOLE EARTH", "ONE STICK?!")

    def scene(self, c, t):                                        # every new scene pops in
        z = 0.94 + 0.06 * pop(t, max([q[0] for q in self.cuts if q[0] <= t + 1e-6]) if t > 1 else -9, 0.3)
        c.translate(MID, 800)
        c.scale(z, z)
        c.translate(-MID, -800)
        super().scene(c, t)

    # -------------------------------------------------------------- opening
    def stars(self, c, a):
        for i in range(60):
            x, y = (i * 397 + 31) % 1080, (i * 263 + 97) % 1340
            c.drawCircle(x, y, 2 + i % 4, fill(CREAM, a * (0.5 + 0.4 * wob(self.now, 3, i))))

    def pull_back(self, c, u, t):
        k = ease(t, 0.5, self.E["hook"] - 0.6)
        r = 9000 * (430 / 9000) ** k
        lat = lerp(ALEX[1] - 90, -28, ease(k, 0.45, 0.55))       # he starts on the skyline, then the world tips towards us
        fy = lerp(1130, 480, k)
        dx, dy, _ = place(0, 0, r, ALEX[0], lat, [ALEX])[0]
        self.stars(c, k)
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-200, -200, 1300, 1385))
        globe(c, MID - dx, fy - dy, r, ALEX[0], lat, edge=9, shade=k > 0.3)
        s = lerp(1.75, 0.3, ease(k, 0, 0.8))
        if k < 0.7:
            a = 1 - ease(k, 0.15, 0.35)
            pyramid(c, MID + 330 * lerp(1, 0.3, k), fy + 6, 330 * lerp(1, 0.15, k), a)
        up = 150 + 14 * wob(t, 7)
        hx, hy = hand(MID, fy, s, 1, up)
        greek(c, MID, fy, s, 30 + 20 * wob(t, 7), up, 0.2, "ok", t=t, talk=True)
        rod(c, hx - 20 * s, hy + 110 * s, hx + 38 * s, hy - 210 * s, max(6, 18 * s), 0.6 + 0.4 * wob(t, 6))
        c.restore()
        q = ease(t, self.at("hook", "measured") - self.S["hook"], 0.9)
        if q > 0:                                                 # a measuring line right round the world
            R = r + 48
            c.drawArc(skia.Rect.MakeXYWH(MID - dx - R, fy - dy - R, 2 * R, 2 * R), -70, 320 * q, False, pen(YEL, 10, q, (26, 20)))

    def with_stick(self, c, u, t):
        c.save()
        c.translate(780, 420)
        for i in range(14):
            c.rotate(360 / 14)
            c.drawPath(path([(0, 0), (-90, -1500), (90, -1500)]), fill(YEL, 0.10))
        c.restore()
        c.save()
        c.rotate(3 * wob(t, 2), MID, 700)
        globe(c, 300, 1420, 640, 25, 5)
        c.restore()
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-100, -100, 1200, 1390))
        k = pop(t, 0.0, 0.35)
        up = 143 + 5 * wob(t, 5)
        greek(c, 430, 1500, 2.4, 20, up, 0.5, "smug" if t > 0.7 else "ok", t=t)
        hx, hy = hand(430, 1500, 2.4, 1, up)
        rod(c, hx - 30, hy + 190, hx + 60, hy - 430 * k, 44, 1)
        c.restore()
        for i in range(5):
            a = t * 2 + i * 1.3
            c.drawCircle(hx + 30 + 190 * math.cos(a), hy - 150 + 280 * math.sin(a * 1.3), 9 + 5 * wob(t, 8, i), fill(CREAM))

    # -------------------------------------------------------------- the man
    def library(self, c, u, t):
        for col in range(5):                                      # pigeonholes full of scrolls
            for row in range(5):
                x, y = 20 + 212 * col, 130 + 200 * row
                box(c, x, y, 200, 190, 0x5B3A22, 6)
                c.drawRect(skia.Rect.MakeXYWH(x + 14, y + 14, 172, 162), fill(0x2E1C12))
                for i, (a, b) in enumerate(((46, 146), (100, 146), (154, 146), (73, 100), (127, 100), (100, 56))):
                    if (col * 7 + row * 5 + i) % 6:
                        c.drawCircle(x + a, y + b, 26, fill(0xFFF0CC))
                        c.drawCircle(x + a, y + b, 26, pen(INK, 5))
                        c.drawCircle(x + a, y + b, 10, pen(WOOD, 5))
        floor(c, 1140, 0xB99566)
        trip = self.at("this", "eratosthenes") - self.S["this"] + 0.15
        up = self.since("lib") + 0.1
        x = lerp(-150, 430, min(1, t / trip)) + 90 * ease(t, trip, 0.3)
        fall = ease(t, trip, 0.28) * (1 - ease(up, 0, 0.4))
        for i in range(24):                                       # the pile, and the ones he knocks into the air
            px, py = 560 + (i * 173) % 500, 1190 - 34 * (i // 7) - (i * 31) % 40
            w = max(0, t - trip - 0.02 * i)
            j = max(0, 420 * math.sin(min(PI, w * 2.6))) * (0.4 + (i * 37 % 60) / 60)
            scroll(c, px, py - j, 1.05, (i * 47) % 40 - 20 + 500 * min(1, w * 0.8) * (j > 0))
        lift = max(0, up)
        la, ra = (70 + 90 * fall, 70 + 90 * fall) if t < trip + 0.5 and up < 0 else (30, 60 + 60 * ease(up, 0.3, 0.4))
        greek(c, x, 1200 - 30 * fall, 1.35, la, ra, 0.4, "shock" if fall > 0.05 else "ok", t=t, walk=1 if t < trip else 0, tilt=82 * fall, talk=lift > 0)
        if lift > 0:
            hx, hy = hand(x, 1200, 1.35, 1, ra)
            scroll(c, hx, hy, 1.1, 60)
        n = pop(self.since("this", "eratosthenes"), 0, 0.35)
        if n > 0:
            c.drawRoundRect(skia.Rect.MakeXYWH(70, 215, 940, 230), 36, 36, fill(NIGHT, 0.9 * min(1, n)))
            label(c, "ERATOSTHENES", MID, 295, 118, YEL, 1, n)
            text(c, "about 276 to 194 BC", MID, 390, 58, CREAM, ease(self.since("this", "eratosthenes"), 0.3))
        q = pop(self.since("lib", "famous"), 0, 0.35)
        if q > 0:
            c.drawRoundRect(skia.Rect.MakeXYWH(150, 490, 780, 120), 30, 30, fill(NIGHT, 0.9 * min(1, q)))
            label(c, "LIBRARY OF ALEXANDRIA", MID, 550, 60, MINT, 1, q)

    def second_best(self, c, u, t):
        """Always on the second step of the podium, whoever is on the first."""
        floor(c, 1240, 0x26407A)
        box(c, 540, 800, 380, 445, YEL, 10)
        box(c, 160, 940, 380, 305, 0xC4C9D6, 10)
        label(c, "1", 730, 900, 150, CREAM)
        label(c, "2", 350, 1050, 150, CREAM)
        a = self.at("good", "but") - self.S["good"] + 0.2
        b = self.E["good"] - self.S["good"] + 0.4
        w = (b - a + 0.6) / 3
        i = 0 if t < a else min(2, int((t - a) / w))
        t0 = 0.05 if t < a else a + i * w
        hop = pop(t, t0, 0.3)
        if t < a:                                                 # good at all of it
            for j, (s, col) in enumerate((("MATHS", YEL), ("POETRY", RED), ("MAPS", MINT), ("STARS", LILAC), ("HISTORY", CREAM))):
                k = pop(t, 0.12 + 0.26 * j, 0.3)
                an = -PI * (0.98 - 0.24 * j)
                capital(c, s, MID + 370 * math.cos(an), 560 + 330 * math.sin(an) + 12 * wob(t, 3, j), 74, col, k, 5 * wob(t, 2, j))
            greek(c, 350, 940, 1.15, 150 + 10 * wob(t, 8), 150 - 10 * wob(t, 8), 0, "ok", t=t)
            return
        s, col = (("MATHS", YEL), ("POETRY", RED), ("STARS", LILAC))[i]
        capital(c, s, MID, 240, 150, col, hop)
        y = 800 - 260 * (1 - hop)
        if i == 0:
            person(c, 730, y, 1.05, arm=0.9 + 0.1 * wob(t, 6))
            label(c, "Archimedes", 730, 1190, 56, CREAM, 1, hop)
        else:
            greek(c, 730, y, 1.05, 150 + 14 * wob(t, 9), 150 - 14 * wob(t, 9), -0.3, "smug", t=t, trim=(RED, LILAC)[i - 1], hair=(0xB5651D, 0xBFBFC8)[i - 1])
        greek(c, 350, 940, 1.15, 8, 8, 0.8, ("ok", "sad", "angry")[i], t=t)

    def name_door(self, c, u, t):
        end = self.now > self.S["not"] - 0.3
        floor(c, 1180)
        door(c, 400, 1180, 1.12)
        by = 1180 - 440 * 1.12
        if not end:
            hit = pop(self.since("beta", "beta"), 0, 0.3)
            capital(c, "B", 400, by, 420, YEL, hit * (1 + 0.02 * wob(t, 8)), 4)
            sad = self.since("beta", "beta") > 0.25
            x1 = self.since("two")
            cross(c, 400, by, 190, ease(x1, 0.5, 0.18), ease(x1, 0.75, 0.18))
            act = 0 < x1 - 0.35 < 0.8
            greek(c, 860, 1230, 1.35, 118 + 22 * wob(t, 16) if act else 20, 20, -0.9, "angry" if sad else "ok", t=t)
            n = pop(self.since("two", "number"), 0, 0.3)
            label(c, "No. 2", 890, 420, 120, RED, 1, n)
            return
        capital(c, "B", 400, by, 420, YEL, 1, 4)
        cross(c, 400, by, 190, 1, 1)
        s = self.since("not", "two") - 0.1
        k = ease(s, 0, 0.7)
        if k > 0:                                                 # a huge A, one stroke after another
            box(c, 90, by - 390, 640, 800, NIGHT, 40, 0.92 * ease(s, 0, 0.15))
            strokes = [((160, by + 330), (410, by - 320)), ((410, by - 320), (660, by + 330)), ((255, by + 100), (565, by + 100))]
            for wd, col in ((104, INK), (72, MINT)):
                for i, (a, b) in enumerate(strokes):
                    q = min(1, max(0, k * 3 - i))
                    if q > 0:
                        c.drawLine(*a, lerp(a[0], b[0], q), lerp(a[1], b[1], q), pen(col, wd))
        ask = self.since("end")
        bounce = 60 * abs(wob(t, 7)) * (ask > 0)
        greek(c, 870, 1230 - bounce, 1.35, 125 + 25 * wob(t, 15) if 0 < s < 0.8 else 150 if ask > 0 else 30, 150 if ask > 0 else 20, -0.7,
              "ok" if s > 0 else "smug", t=t, talk=ask > 0)
        q = pop(self.since("end", "like"), 0, 0.35)
        if q > 0:                                                 # a thumbs up
            c.save()
            c.translate(870, 400)
            c.scale(q * (1 + 0.06 * wob(t, 9)), q * (1 + 0.06 * wob(t, 9)))
            c.rotate(-8 + 6 * wob(t, 5))
            c.drawCircle(0, 0, 150, fill(INK))
            c.drawCircle(0, 0, 138, fill(RED))
            box(c, -86, -14, 44, 96, CREAM, 8)
            p = path([(-30, -10), (6, -44), (14, -92), (44, -92), (50, -56), (40, -22), (86, -22), (90, 0), (76, 82), (-30, 82)])
            c.drawPath(p, fill(CREAM))
            c.drawPath(p, pen(INK, 7))
            c.restore()

    # -------------------------------------------------------------- the clue
    def egypt(self, c, u, t):
        """A map: the Nile runs from Syene in the south to Alexandria on the coast."""
        c.save()
        c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(60, 120, 1020, 1370), 50, 50), True)
        z = lerp(0.9, 1.0, ease(u, 0, 1))
        r = 5200 * z
        view = (31.3, 27.6)
        globe(c, MID, 730, r, *view, edge=0, shade=False)
        c.drawPaint(skia.Paint(Color=skia.ColorSetARGB(120, 0xE0, 0xB9, 0x6F)))
        for k, line in enumerate([NILE] + DELTA):
            p = path([q[:2] for q in place(MID, 730, r, *view, line)], False)
            for w, col in ((30, INK), (18, WATER)):
                c.drawPath(p, pen(col, w))
        (ax, ay, _), (sx, sy, _) = place(MID, 730, r, *view, [ALEX, SYENE])
        for w_, h_ in ((0, 0), (130, 25)):
            pyramid(c, 230 + w_, 700 + h_, 150)
        c.drawCircle(ax, ay, 20, fill(CREAM))
        c.drawCircle(ax, ay, 20, pen(INK, 7))
        label(c, "Alexandria", ax + 40, ay - 60, 62, CREAM)
        k = pop(self.since("well", "well"), 0, 0.4)
        if k > 0:
            for d in (0, 0.5):
                v = (t * 0.9 + d) % 1
                c.drawCircle(sx, sy, 20 + 100 * v, pen(RED, 8, 1 - v))
            c.drawCircle(sx, sy, 26 * k, fill(RED))
            c.drawCircle(sx, sy, 26 * k, pen(INK, 7))
            label(c, "SYENE", sx - 220, sy + 10, 96, YEL, 1, k)
            text(c, "today: Aswan", sx - 220, sy + 84, 46, CREAM, ease(self.since("well", "south"), 0))
        text(c, "EGYPT", 800, 800, 110, INK, 0.45 * ease(self.since("well", "egypt"), -0.1), "cap")
        c.restore()
        c.drawRoundRect(skia.Rect.MakeLTRB(60, 120, 1020, 1370), 50, 50, pen(CREAM, 10))

    def well(self, c, u, t):
        gy, xl, xr, bot, wy = 640, 330, 560, 1370, 1230
        none = self.since("none")
        noon = self.at("noon", "straight") - self.S["noon"]
        th = math.radians(62 * (1 - ease(t, 0.15, noon - 0.1)))
        sx, sy = (xl + xr) / 2 - 560 * math.sin(th), 720 - 520 * math.cos(th)
        c.drawRect(skia.Rect.MakeLTRB(-120, gy, 1200, bot), fill(SAND))
        for i in range(40):
            c.drawCircle((i * 311) % 1080, gy + 40 + (i * 197) % 680, 5 + i % 6, fill(0xB98F4A, 0.6))
        c.drawRect(skia.Rect.MakeLTRB(xl, gy, xr, bot), fill(0x1C1420))
        c.drawRect(skia.Rect.MakeLTRB(xl, wy, xr, bot), fill(mix(0x12304F, WATER, ease(t, noon - 0.15, 0.4))))
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(xl, gy, xr, bot))
        sh = (bot - gy) * math.tan(th)                            # the light goes exactly as deep as the sun's height lets it
        c.drawPath(path([(xl, gy), (xr, gy), (xr + sh, bot), (xl + sh, bot)]), fill(0xFFE9A0, 0.75))
        if t > noon - 0.1:
            for i in range(5):
                x = xl + 20 + 46 * i
                c.drawLine(x, wy + 26 + 10 * wob(t, 5, i), x + 30, wy + 26 + 10 * wob(t, 5, i), pen(0xFFFFFF, 8, 0.8))
        c.restore()
        for i in range(6):                                        # stones round the shaft
            for x in (xl - 46, xr):
                box(c, x, gy + 122 * i - 6, 46, 118, 0xA9A3B5 if i % 2 else 0x8C93A8, 8)
        for x in (xl - 60, xr - 10):
            box(c, x, gy - 86, 70, 90, 0xA9A3B5, 8)
        c.drawLine(-120, gy, xl - 60, gy, pen(0x8F6B30, 8))
        c.drawLine(xr + 60, gy, 1200, gy, pen(0x8F6B30, 8))
        for i in range(5):                                        # rays, all the same slant
            x = xl + 14 + (xr - xl - 28) * i / 4
            L = 330
            c.drawLine(x - L * math.sin(th), gy - 20 - L * math.cos(th), x, gy - 20, pen(YEL, 6, 0.55))
        sun(c, sx, max(sy, 230), 78, t)
        fx = 850
        greek(c, fx, gy + 4, 0.95, 40 if none < 0 else 130, 8 if none < 0 else 130, -0.8 if none < 0 else 0, "ok" if none < 0 else "shock", t=t)
        slen = 380 * math.tan(th)                                 # his shadow shrinks to nothing
        if slen > 8:
            c.drawLine(fx, gy + 12, min(1200, fx + slen), gy + 12, pen(INK, 20, 0.55))
        k = pop(self.since("noon", "longest"), 0, 0.35)
        if k > 0 and none < 0.05:
            label(c, "21 JUNE", 850, 860, 96, CREAM, 1, k)
            label(c, "NOON", 850, 960, 96, YEL, 1, k)
        if none > 0:
            stamp(c, "NO SHADOWS", 545, 930, 120, RED, ease(none, 0.05, 0.16), -8)

    def pole(self, c, x, y, h, deg, w=20):
        """A stick in the ground with its true shadow, when the sun is deg away from straight up."""
        s = h * math.tan(math.radians(deg))
        if deg:
            c.drawPath(path([(x - w / 2, y), (x + w / 2, y), (x + w / 2 - s, y + 26), (x - w / 2 - s, y + 26)]), fill(INK, 0.75))
            c.drawLine(x, y + 13, x - s, y + 13, pen(RED, 12))
        rod(c, x, y, x, y - h, w)
        return s

    def shadow(self, c, u, t):
        floor(c, 1130, SAND)
        c.drawRect(skia.Rect.MakeLTRB(-120, 1060, 1200, 1130), fill(0x2F6FC4))
        lighthouse(c, 190, 1090, 1.25, t)
        c.drawLine(-120, 1130, 1200, 1130, pen(0x8F6B30, 8))
        a = math.radians(DEG)
        x, y, h = 620, 1200, 640
        s = self.pole(c, x, y, h, DEG, 26)
        k = ease(self.since("alex", "moment"), -0.3)
        sun(c, x + 1000 * math.sin(a), y - 1000 * math.cos(a) + 20, 80, t)
        c.drawLine(x + 860 * math.sin(a), y - 860 * math.cos(a), x - s, y + 13, pen(YEL, 7, 0.8 * k, (20, 14)))
        g = self.since("alex", "shadow") + 0.1
        point = ease(self.since("alex", "stick"), 0)
        greek(c, 890, 1230, 1.1, 20 + 60 * point, 8, -0.8, "shock" if g > 0 else "ok", t=t)
        if g > 0:
            q = pop(g, 0, 0.35)
            c.drawOval(skia.Rect.MakeXYWH(x - s / 2 - 90 * q, y + 13 - 50 * q, 180 * q, 100 * q), pen(RED, 11))
            label(c, "SHADOW!", 390, 1300, 92, RED, 1, q)
        n = pop(self.since("alex", "alexandria"), 0, 0.35)
        label(c, "ALEXANDRIA", 330, 190, 90, YEL, 1, n)

    def both(self, c, u, t):
        """The two cities at the same moment, one above the other."""
        for i, (name, y, deg) in enumerate((("ALEXANDRIA", 700, DEG), ("SYENE", 1330, 0))):
            c.save()
            c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(50, y - 580, 1030, y + 30), 40, 40), True)
            c.drawRect(skia.Rect.MakeLTRB(0, y - 600, 1080, y + 60), fill(0x24528F if i else 0x2B5FA3))
            c.drawRect(skia.Rect.MakeLTRB(0, y - 90, 1080, y + 60), fill(SAND))
            a = math.radians(deg)
            self.pole(c, 540, y - 60, 330, deg, 22)
            hot = 1 + 0.16 * pop(self.since("sun", "sun"), 0) * (1 - ease(self.since("time"), 0))
            sun(c, 540 + 440 * math.sin(a), y - 60 - 440 * math.cos(a), 52 * hot, t)
            k = pop(self.since("time", "time"), -0.1, 0.35)
            if k > 0:
                clock(c, 850, y - 330, 100 * k, t)
            label(c, name, 260, y - 505, 54, YEL)
            c.restore()
            c.drawRoundRect(skia.Rect.MakeLTRB(50, y - 580, 1030, y + 30), 40, 40, pen(CREAM, 9))
        s = 330 * math.tan(math.radians(DEG))
        label(c, "shadow", 300, 655, 60, RED)
        arrow(c, 400, 655, 540 - s - 20, 655, RED, 9)
        label(c, "none", 330, 1285, 60, MINT)
        w = pop(self.since("why", "why"), -0.1, 0.35)
        if w > 0:
            capital(c, "?", MID, 720, 620, RED, w * (1 + 0.04 * wob(t, 9)), 8 * wob(t, 6))

    def bend(self, c, u, t):
        """Flat ground bends. The rays stay parallel, the sticks tip apart, and a shadow grows."""
        k = ease(self.since("curve", "ground"), -0.15, 1.5)
        kap = max(1e-6, k / 640)
        x0, y0, h, L = 760, 860, 250, 470                         # Syene stays right under the sun

        def on(s, up=0.0):                                        # a point s along the ground from Syene, up above it
            a = s * kap
            return x0 + math.sin(a) / kap + up * math.sin(a), y0 + (1 - math.cos(a)) / kap - up * math.cos(a)
        ground = [on(s) for s in range(-1500, 1101, 20) if abs(s * kap) < PI]
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-150, 0, 1230, 1385))
        shape = path(ground + [(ground[-1][0], 2400), (ground[0][0], 2400)]) if k < 0.85 else path(ground)
        c.drawPath(shape, fill(SAND))
        c.drawPath(path(ground, False), pen(CREAM, 12))
        for i in range(9):
            x = 60 + 120 * i
            off = (t * 260) % 60
            c.drawLine(x, 150, x, 560, pen(YEL, 7, 0.55, (34, 26)))
            c.drawPath(path([(x - 15, 520 + off * 0.3), (x + 15, 520 + off * 0.3), (x, 556 + off * 0.3)]), fill(YEL, 0.8))
        for s, name in ((-L, "Alexandria"), (0, "Syene")):
            tip = on(s, h)
            j = s                                                 # follow the ray at the tip down to the ground
            while j > s - 460 and on(j)[0] > tip[0]:
                j -= 2
            j2 = s
            while on(j2)[0] < tip[0] and j2 < s + 460:
                j2 += 2
            e = j if abs(j - s) > abs(j2 - s) else j2
            if abs(e - s) > 4:
                lo, hi = sorted((e, s))
                c.drawPath(path([on(lo + (hi - lo) * q / 20) for q in range(21)], False), pen(RED, 24))
                c.drawLine(*tip, *on(e), pen(YEL, 7, 0.9, (18, 12)))
            rod(c, *on(s), *tip, 22)
            bx, by = on(s, -75)
            c.save()
            c.translate(bx, by)
            c.rotate(math.degrees(s * kap))
            label(c, name, 0, 0, 56, CREAM)
            c.restore()
        c.restore()
        label(c, "FLAT?", MID, 1290, 110, RED, 1 - ease(k, 0.05, 0.2), pop(t, 0.05, 0.3))
        label(c, "CURVED!", MID, 1290, 120, MINT, 1, pop(self.since("curve", "curved"), 0, 0.35))
        note(c, "(bent extra far, so you can see it)", 105, ease(k, 0.6, 0.3))

    # -------------------------------------------------------------- the maths
    def measure(self, c, u, t):
        floor(c, 1180, SAND)
        a = math.radians(DEG)
        x, y, h = 640, 1230, 900
        s = h * math.tan(a)
        g = ease(self.since("angle", "angle"), -0.1, 0.4)
        c.drawPath(path([(x, y - h), (x, y), (x - s, y)]), fill(MINT, 0.3 * g))
        c.drawLine(x + 260 * math.sin(a), y - h - 260 * math.cos(a), x - s, y, pen(YEL, 10))
        c.drawLine(x, y, x - s, y, pen(RED, 24))
        rod(c, x, y, x, y - h, 26)
        k = 1 + 0.05 * wob(t, 8)
        if g > 0:                                                 # the angle at the tip, between the stick and the ray
            R = 430
            c.drawArc(skia.Rect.MakeXYWH(x - R, y - h - R, 2 * R, 2 * R), 90, DEG * g, False, pen(MINT, 18))
        n = pop(self.since("seven"), 0, 0.35)
        if n > 0:
            label(c, "%.1f°" % DEG, 890, 610, 160 * k, MINT, 1, n)
            arrow(c, 760, 690, x + 22, y - h + 405, MINT, 10, min(1, n))
        else:
            label(c, "?°", 890, 610, 160 * k, MINT, 1, pop(self.since("angle", "angle"), 0, 0.35))
        bend_ = 60 + 40 * ease(self.since("angle", "measured"), -0.1)
        greek(c, 280, 1240, 1.4, 20, bend_, 0.8, "ok", t=t, talk=False)
        hx, hy = hand(280, 1240, 1.4, 1, bend_)
        c.save()                                                  # a bronze protractor, because he likes to be sure
        c.translate(hx + 40, hy)
        c.rotate(6 * wob(t, 3))
        c.drawArc(skia.Rect.MakeXYWH(-95, -95, 190, 190), 180, 180, True, fill(0xC98B4B))
        c.drawArc(skia.Rect.MakeXYWH(-95, -95, 190, 190), 180, 180, True, pen(INK, 7))
        for i in range(1, 9):
            q = PI * i / 9
            c.drawLine(70 * math.cos(q), -70 * math.sin(q), 88 * math.cos(q), -88 * math.sin(q), pen(INK, 5))
        c.restore()

    def centre(self, c, u, t):
        """The true angle, drawn to scale: rays from the sun are parallel, so both angles match."""
        cx, cy, r, h = 640, 1330, 930, 230
        a = math.radians(DEG)
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-150, 0, 1230, 1385))
        c.drawCircle(cx, cy, r, fill(0x2B6A5B))
        c.drawCircle(cx, cy, r, pen(CREAM, 10))
        for i in range(-4, 4):
            x = cx - r * math.sin(a) + 119 * i
            c.drawLine(x, 90, x, cy - math.sqrt(max(0, r * r - (x - cx) ** 2)), pen(YEL, 6, 0.45, (24, 16)))
        bx, by = cx - r * math.sin(a), cy - r * math.cos(a)
        tx, ty = cx - (r + h) * math.sin(a), cy - (r + h) * math.cos(a)
        k1 = ease(t, 0.1, 0.35)
        k2 = ease(self.since("centre", "between"), -0.1, 0.6)
        k3 = pop(self.since("centre", "centre"), 0, 0.35)
        for q in ((bx, by), (cx, cy - r)):
            c.drawLine(cx, cy, lerp(q[0], cx, 1 - k2), lerp(q[1], cy, 1 - k2), pen(CREAM, 8, min(1, 2 * k2)))
        wedge(c, cx, cy, r * k2, -DEG, 0, MINT, 0.45)
        # at the tip of the stick: between the stick and the ray that skims past it
        R = 215
        p = path([(tx, ty)] + [(tx + R * math.sin(a * q / 12), ty + R * math.cos(a * q / 12)) for q in range(13)])
        c.drawLine(tx, 90, tx, cy - math.sqrt(r * r - (tx - cx) ** 2), pen(YEL, 9))
        rod(c, bx, by, tx, ty, 20)
        c.drawPath(p, fill(MINT, 0.75 * k1))
        rod(c, cx, cy - r, cx, cy - r - h, 20)
        c.drawCircle(cx, cy, 22, fill(CREAM))
        if k3 > 0:
            for d in (0, 0.5):
                v = (t * 0.9 + d) % 1
                c.drawCircle(cx, cy, 24 + 120 * v, pen(MINT, 9, 1 - v))
        c.restore()
        label(c, "%.1f°" % DEG, tx - 170, ty + 150, 110 * (1 + 0.04 * wob(t, 8)), MINT, 1, k1)
        label(c, "Alexandria", 270, by + 100, 58, CREAM, ease(self.since("centre", "two"), -0.1))
        label(c, "Syene", cx + 160, by + 100, 58, CREAM, ease(self.since("centre", "two"), 0.1))
        label(c, "%.1f°" % DEG, cx + 230, cy - 430, 150 * (1 + 0.04 * wob(t, 8)), MINT, 1, k3)
        label(c, "centre", cx + 190, cy - 10, 58, CREAM, 1, k3)

    def slices(self, c, u, t):
        cx, cy, r = MID, 700, 400
        globe(c, cx, cy, r, 25, 12)
        f = self.since("full")
        go = self.since("fifty") + 0.05
        end = self.at("fifty", "fifty") - self.S["fifty"] + 0.1
        ring = ease(f, 0.2, self.at("full", "sixty") - self.S["full"])
        if go < 0:
            c.drawArc(skia.Rect.MakeXYWH(cx - r - 50, cy - r - 50, 2 * r + 100, 2 * r + 100), -90, 360 * ring, False, pen(YEL, 22))
            wedge(c, cx, cy, r, -DEG, 0, MINT, 0.9)
            label(c, "%d°" % round(360 * ring), MID, 1235, 190, YEL)
            return
        n = max(1, min(SLICES, 1 + int((SLICES - 1) * ease(go, 0.1, end) + 1e-6)))
        for i in range(n):
            wedge(c, cx, cy, r + (26 if i == n - 1 and n < SLICES else 0), DEG * (i - 1), DEG * i, ARM[i % 4], 0.72)
        for i in range(n + 1 if n < SLICES else n):
            a = math.radians(DEG * (i - 1))
            c.drawLine(cx, cy, cx + r * math.sin(a), cy - r * math.cos(a), pen(INK, 4))
        c.drawCircle(cx, cy, r, pen(CREAM, 9))
        done = pop(go, end, 0.35)
        label(c, str(n), cx, cy, 330 * (1 + 0.12 * (done if n == SLICES else 0)), CREAM)
        eq(c, [("360", YEL), ("÷", CREAM), ("%.1f" % DEG, MINT), ("=", CREAM), (str(SLICES), CREAM)], MID, 1235, 130, 1, pop(go, 0.1, 0.35) if n < SLICES else 1)

    # -------------------------------------------------------------- the distance
    def walk(self, c, u, t):
        gy = 1120
        off = 260 * t
        for i in range(4):
            pyramid(c, (i * 420 + 200 - off * 0.25) % 1680 - 300, gy, 300 + 90 * (i % 2), 0.9)
        sun(c, 880, 300, 74, t)
        floor(c, gy, SAND)
        for i in range(9):
            c.drawCircle((i * 170 - off) % 1400 - 160, gy + 60 + (i * 71) % 170, 9, fill(0xB98F4A))
        five = self.since("five")
        total = self.at("five", "thousand") - self.S["walk"] + 0.35
        n = int(WALKED * min(1, max(0, (t - 0.1) / total)) ** 1.6)
        stopped = five > self.E["five"] - self.S["five"]
        camel(c, lerp(-420, 1300, min(1.2, max(0, t - 0.5) / 3.6)), gy + 30, 1.12, t)
        greek(c, 420, gy + 100, 1.45, 30 + 25 * wob(t, 9), 30 - 25 * wob(t, 9), 0.5, "tired" if t > 0.8 else "ok", t=t, walk=0 if stopped else 0.9, trim=0x5AA9E6,
              hair=0x2B1B12, sweat=1, tilt=8 + 3 * wob(t, 9))
        k = pop(t, 0.1, 0.3)
        box(c, 90, 180, 620, 220, INK, 40, min(1, k))
        text(c, format(n, ","), 400, 262, 130, YEL, min(1, k), "cap")
        text(c, "stadia walked", 400, 357, 48, CREAM, min(1, k))
        note(c, "(nobody knows how it was really measured)", 470, ease(five, -0.3), 40)

    def multiply(self, c, u, t):
        tot = self.since("total")
        spin = 25 - 14 * t
        cx, cy, r = MID, 935, 330
        globe(c, cx, cy, r, spin, 12)
        q = ease(self.since("total", "stadia"), -0.2, 2.2)
        if q > 0:
            R = r + 34
            c.drawArc(skia.Rect.MakeXYWH(cx - R, cy - R, 2 * R, 2 * R), -90, 360 * q, False, pen(YEL, 16))
        a = 360 * q
        c.save()
        c.rotate(a, cx, cy)
        greek(c, cx, cy - r - 40, 0.42, 30 + 20 * wob(t, 9), 30 - 20 * wob(t, 9), 0.4, "tired", t=t * 1.6, walk=1, trim=0x5AA9E6, hair=0x2B1B12, sweat=1)
        c.restore()
        k = 1 - ease(tot, -0.1, 0.2)
        eq(c, [("5,000", RED), ("×", CREAM), (str(SLICES), MINT)], MID, 205, 190, k, pop(t, 0.05, 0.3))
        b = pop(tot, 0.05, 0.4)
        label(c, format(ROUND, ","), MID, 200, 215, YEL, 1, b)
        label(c, "stadia", MID, 330, 74, CREAM, 1, b)

    # -------------------------------------------------------------- how close
    def how_long(self, c, u, t):
        floor(c, 1240, 0x26407A)
        text(c, "1 stadion =", MID, 170, 90, CREAM, 1, "cap")
        for i, (m, col) in enumerate(((157.5, YEL), (177, RED), (185, MINT), (192, LILAC), (210, CREAM))):
            k = pop(t, 0.15 + 0.22 * i, 0.35)
            if k <= 0:
                continue
            w = (m - 100) * 5.6 * k
            y = 280 + 100 * i
            box(c, 90, y - 34, w, 68, col, 8)
            for j in range(1, int(w / 40)):
                c.drawLine(90 + 40 * j, y + 32, 90 + 40 * j, y + 10, pen(INK, 5))
            label(c, "%g m?" % m, 90 + w + 140, y, 62, col, min(1, k))
        up = 62 + 8 * wob(t, 6)
        greek(c, MID, 1240, 1.15, up, up, 0.6 * wob(t, 3), "sad", t=t, talk=False)
        for k in (-1, 1):
            capital(c, "?", MID + k * 330, 1010 + 14 * wob(t, 5, k), 170, RED, pop(t, 0.5, 0.3), 10 * k)

    def compare(self, c, u, t):
        cx, cy, r = MID, 640, 410
        globe(c, cx, cy, r, 25 - 4 * t, 12, edge=0)
        c.drawCircle(cx, cy, r, pen(CREAM, 9))
        k = ease(self.since("close", "guess"), -0.4, 1.0)
        rr = r * SHORT_ONE / REAL
        c.drawArc(skia.Rect.MakeXYWH(cx - rr, cy - rr, 2 * rr, 2 * rr), -90, 360 * k, False, pen(RED, 9))
        p = pop(self.since("close", "two"), -0.1, 0.4)
        off = 100 * (SHORT_ONE / REAL - 1)
        label(c, "%.1f%% off!" % abs(off), cx, cy, 170 * (1 + 0.03 * wob(t, 8)), YEL, 1, p)
        label(c, "real: %s km" % format(REAL, ","), MID, 1130, 74, CREAM, 1, pop(t, 0.15, 0.3))
        label(c, "his: %s km" % format(round(SHORT_ONE), ","), MID, 1220, 74, RED, 1, pop(self.since("close", "guess"), 0, 0.3))
        note(c, "if 1 stadion = 157.5 m. With 185 m: %.0f%% too big" % (100 * (LONG_ONE / REAL - 1)), 1310, ease(self.since("close", "guess"), 0.3), 40)

    def three_things(self, c, u, t):
        for i, (w, x, y, col) in enumerate((("stick", 290, 420, YEL), ("shadow", 790, 420, RED), ("well", MID, 980, MINT))):
            k = pop(self.since("with", w), -0.12, 0.35) if i else pop(t, -0.1, 0.35)
            if k <= 0.01:
                continue
            c.save()
            c.translate(x, y + 8 * wob(t, 4, i))
            c.scale(k, k)
            c.rotate(3 * wob(t, 3, i))
            box(c, -215, -235, 430, 470, mix(NIGHT, col, 0.22), 40)
            c.drawRoundRect(skia.Rect.MakeXYWH(-215, -235, 430, 470), 40, 40, pen(col, 10))
            if w == "stick":
                rod(c, -20, 90, 30, -190, 26, 1)
            elif w == "shadow":
                c.drawRect(skia.Rect.MakeLTRB(-170, 40, 170, 100), fill(SAND))
                c.drawPath(path([(20, 66), (44, 66), (-110, 90), (-150, 90)]), fill(INK))
                rod(c, 32, 66, 32, -180, 22)
            else:
                box(c, -100, -30, 200, 130, 0xA9A3B5, 10)
                for j in range(3):
                    c.drawLine(-100 + 66 * j + 33, -30, -100 + 66 * j + 33, 35, pen(INK, 5))
                c.drawLine(-100, 35, 100, 35, pen(INK, 5))
                for s in (-1, 1):
                    c.drawLine(s * 82, -30, s * 82, -150, pen(WOOD, 16))
                roof = path([(-130, -140), (0, -215), (130, -140)])
                c.drawPath(roof, fill(RED))
                c.drawPath(roof, pen(INK, 7))
            label(c, w.upper(), 0, 170, 80, col)
            c.restore()

    # -------------------------------------------------------------- the punchline
    def columbus(self, c, u, t):
        hit = self.at("crash", "crashed") - self.S["col"] + 0.35
        w = max(0, t - hit)
        shake = 22 * math.exp(-5 * w) * wob(t, 60) if w else 0
        c.translate(shake, 0)
        k = pop(self.since("col", "smaller"), -0.1, 0.4) * (1 - ease(self.since("crash"), -0.2, 0.25))
        if k > 0.01:                                              # the world as it is, and the world as he hoped
            for x, f, s, col in ((300, 1, "REAL", CREAM), (800, 0.75, "HIS", RED)):
                globe(c, x, 380, 190 * f * k, -60 - 20 * t, 20, edge=7)
                label(c, s, x, 130, 72, col, 1, k)
            label(c, ">", 555, 380, 130, YEL, 1, k)
        n = pop(t, 0.05, 0.3) * (1 - ease(self.since("col", "trusted"), 0.0, 0.25))
        label(c, "1492", MID, 330, 260, YEL, 1, n)
        land = lerp(-620, 0, ease(self.since("crash"), -0.35, 0.7))
        sea = 1090
        bob = 12 * wob(t, 3) if not w else 0
        sx = lerp(900, 560, min(1, t / hit)) + 60 * math.exp(-4 * w) * math.sin(w * 9)
        tilt = (4 * wob(t, 3) if not w else 16 * (1 - math.exp(-6 * w)))
        c.save()
        c.translate(sx, sea - 40 + bob)
        c.rotate(tilt)
        c.scale(-2.0, 2.0)
        ship(c, 0, 0, 1)
        c.restore()
        a = math.radians(tilt)
        fly = max(0, 460 * w - 620 * w * w) if w else 0
        mx, my = sx + 150, sea - 105 + bob + 150 * math.sin(a) - fly
        c.save()
        c.rotate(tilt - (200 * min(w, 0.74) / 0.74 * 1.8 if fly > 0 else 0), mx, my - 120)
        figure(c, mx, my, 0.72, "sailor", 88 if not w else 150, 10 if not w else 150, -0.7, "smug" if not w else "shock", t=t, talk=not w)
        hat = path([(-86, -384), (86, -384), (60, -420), (30, -452), (-30, -452), (-60, -420)])
        c.translate(mx, my)
        c.scale(0.72, 0.72)
        c.drawPath(hat, fill(0x8E2F3A))
        c.drawPath(hat, pen(INK, 7))
        c.restore()
        if not w:
            q = pop(t, 0.25, 0.3)
            label(c, "Asia is this way!", 300, 800, 58, CREAM, 1, q)
            if q > 0.5:
                arrow(c, 460, 890, 180, 890, CREAM, 14)
        for i in range(3):                                        # waves
            y = sea + 70 * i
            p = skia.Path()
            p.moveTo(-150, 1376)
            for x in range(-150, 1231, 20):
                p.lineTo(x, y + 14 * math.sin(x / 55 - t * 4 + i * 1.7))
            p.lineTo(1230, 1376)
            p.close()
            c.drawPath(p, fill((0x2F6FC4, 0x2860B0, 0x20529B)[i]))
        c.save()
        c.translate(land, 0)
        isle = path([(-150, 1376), (-150, 960), (60, 950), (230, 1000), (330, 1110), (370, 1376)])
        c.drawPath(isle, fill(0x3DAE7C))
        c.drawPath(isle, pen(INK, 8))
        palm(c, 90, 960, 1.15, t)
        c.restore()
        if w:
            for i in range(9):
                an = i * 2 * PI / 9
                r0, r1 = 60 + 260 * w, 130 + 420 * w
                if w < 0.45:
                    c.drawLine(330 + r0 * math.cos(an), 1010 + r0 * math.sin(an), 330 + r1 * math.cos(an), 1010 + r1 * math.sin(an), pen(YEL, 14, 1 - w / 0.45))
        stamp(c, "AMERICA", MID, 300, 170, RED, ease(self.since("crash", "america"), 0, 0.16), -7)

    def thumbnail(self, out):                                     # the scene moves down, so the words don't cover the stick
        when, top, bottom = self.THUMB
        s = skia.Surface(2160, 3840)
        c = s.getCanvas()
        c.scale(2, 2)
        self.paper(c)
        c.translate(0, 190)
        self.with_stick(c, 0, self.when(when) - self.S["stick"])
        c.translate(0, -190)
        headline(c, top, 200, 940, CREAM)
        headline(c, bottom, 1580, 960, YEL)
        s.makeImageSnapshot().save(out, skia.kJPEG)

    # -------------------------------------------------------------- noises
    def sounds(self, m):
        S = self.S
        m.riser("hook+0.4", self.E["hook"], 0.07)
        for a, _, _ in self.cuts[1:]:
            m.whoosh(a - 0.2, 0.13)
        m.jingle("stick:stick", "good")
        m.thud("this:eratosthenes+0.35")
        m.pops([self.at("this", "eratosthenes") + 0.4 + 0.09 * i for i in range(6)], 0.10)
        m.pops([S["good"] + 0.12 + 0.26 * i for i in range(5)])
        for i in range(3):
            m.thud(self.at("good", "but") + 0.2 + i * (self.E["good"] - self.at("good", "but") + 0.8) / 3, 0.25, 90)
        m.thud("beta:beta")
        m.add("two+0.5", m.noise(0.2, 1500, 6000), 0.16)
        m.add("two+0.75", m.noise(0.2, 1500, 6000), 0.16)
        m.pops(["well:well"])
        m.riser("noon", "noon:straight", 0.05)
        m.jingle("noon:straight", "good", 0.07)
        m.thud("none+0.1")
        m.pops(["alex:alexandria", "alex:shadow", "sun:sun", "time:time"])
        m.thud("why:why", 0.35)
        m.add("curve:ground", m.tone(180, 1.4, 1.2, (1, 0.5, 0.3), 0.35), 0.13)
        m.jingle("curve:curved", "new")
        m.pops(["angle:angle", "seven", "centre", "centre:centre"])
        go, end = S["fifty"] - 0.05, self.at("fifty", "fifty") - S["fifty"] + 0.1
        last = 0
        for i in range(400):
            n = 1 + int((SLICES - 1) * ease(i * 0.01, 0.1, end) + 1e-6)
            if n != last:
                m.add(go + i * 0.01, m.tone(330 * 2 ** (n / 25), 0.07, 40), 0.10)
                last = n
        m.jingle(go + end + 0.1, "good")
        for i in range(int((S["times"] - S["walk"]) / 0.35)):
            m.add(S["walk"] + 0.35 * i, m.noise(0.13, 300, 1200), 0.13)
        m.pops(["five:thousand", "times", "times:fifty"])
        m.thud("total+0.1")
        m.pops([S["unsure"] - 0.05 + 0.22 * i for i in range(5)])
        m.pops(["close:guess"])
        m.jingle("close:two", "good")
        for w in ("stick", "shadow", "well"):
            m.thud("with:" + w, 0.3, 90)
        m.add("col", m.noise(3.0, 150, 700), 0.09)
        m.pops(["col:smaller"])
        m.thud("crash:crashed+0.35", 0.6, 50)
        m.add("crash:crashed+0.35", m.noise(0.5, 200, 4000), 0.3)
        m.thud("crash:america", 0.4)
        m.add("not:two", m.noise(0.7, 1500, 6000), 0.14)
        m.pops(["end:like"])
        m.jingle("end:a", "good", 0.12)


if __name__ == "__main__":
    Film.main()
