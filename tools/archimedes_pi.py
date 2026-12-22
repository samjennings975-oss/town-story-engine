"""How Archimedes trapped pi, with a little of his life: a 1080x1920, 60 fps Short with voice and sounds.

    python tools/archimedes_pi.py out.mp4                          the whole video
    python tools/archimedes_pi.py --stills trap+1,again+2 dir      a few frames as pictures, to check them

Drawing, voice and captions come from pendulum_video.py (same installs).

The maths is his: a circle is longer than any polygon inside it and shorter than any polygon around it. Start with
hexagons, double the sides four times to 96, and get 3 10/71 < pi < 3 1/7. He worked in fractions with a slightly
different doubling step (halving the angle, then Pythagoras); the video shows the modern version, and says so on screen.
The polygons and numbers on screen are worked out here, not typed in. Lower limits round down, upper limits round up.

History, checked against these:
  maths     Measurement of a Circle, proposition 3
  life      mathshistory.st-andrews.ac.uk/DSB/Archimedes.pdf (born about 287 BC; father the astronomer Phidias)
  machines  Polybius, Livy and Plutarch, so the script says "ancient writers say"
  death     math.nyu.edu/Archimedes/Death/Histories.html (the famous last words are only a legend, and the script says so)
"""
import math
import wave

import numpy as np
import skia

import pendulum_video as V
from pendulum_video import (ARM, CREAM, INK, MID, NIGHT, PI, SR, arrow, ease, fill, font, lerp, maths, mix, pen, pop, text)

P = 0.42
SCRIPT = [
    ("hook", "Over two thousand years ago, one man trapped pi.", 0.4),
    ("calc", "No calculator.", 0.25),
    ("deci", "No decimals.", 0.25),
    ("just", "Just straight lines.", 0.8),
    ("who", "Archimedes lived in Syracuse, on the island of Sicily.", P),
    ("dad", "His father studied the stars.", P),
    ("shapes", "Archimedes studied shapes.", 0.7),
    ("ask", "He wanted to know how many times a circle's width fits around its edge.", P),
    ("three", "Three times, and a little bit.", P),
    ("pi", "Today, we call that number pi.", 0.5),
    ("bit", "But how big is the little bit?", 0.7),
    ("ruler", "You can't measure a curve with a straight ruler.", P),
    ("inside", "So he drew a hexagon inside the circle.", P),
    ("tri", "It's six equal triangles, so every side is the same as the radius.", P),
    ("six", "Six around, two across, so that's three.", 0.5),
    ("short", "But the hexagon takes shortcuts, so pi must be bigger than three.", 0.6),
    ("outside", "Then he drew one outside the circle.", P),
    ("long", "That one's too long, at three point four six.", 0.5),
    ("trap", "Now pi is trapped.", 0.8),
    ("squeeze", "To squeeze the trap, he doubled the sides.", P),
    ("slice", "Take one slice, and split it down the middle.", P),
    ("height", "Pythagoras gives you this height.", 0.6),
    ("left", "Take it from the radius, and this tiny bit is left.", 0.6),
    ("again", "Pythagoras again, and that's your new side.", 0.9),
    ("twelve", "Twelve of those, and pi is bigger than three point one.", 0.6),
    ("same", "Do the same outside, and the trap gets tighter.", 0.6),
    ("go", "Then he kept going.", 0.35),
    ("n24", "Twenty four.", 0.45),
    ("n48", "Forty eight.", 0.45),
    ("n96", "Ninety six sides.", 1.3),
    ("hand", "All of it by hand.", 0.8),
    ("answer", "His answer was between three and ten seventy-firsts, and three and one seventh.", 0.6),
    ("both", "Both of those start with three point one four.", 1.0),
    ("rome", "Then Rome attacked his city.", P),
    ("claw", "Ancient writers say his machines lifted ships right out of the water.", 0.8),
    ("fell", "But in two twelve BC, Syracuse fell, and a Roman soldier killed him.", 0.6),
    ("legend", "Legend says his last words were, don't disturb my circles.", 1.1),
    ("end", "So, how many digits of pi do you know?", 2.0),
]

YEL, OUT, IN, LILAC = ARM
SAND, SKIN, BEARD, TOGA = 0xD9B36C, 0xE8B48A, 0xEDEDED, 0xF4EBDD
CY, R0 = 610, 330                                                 # the circle's usual place and size
LOW = [6 * 2 ** k * math.sin(PI / (6 * 2 ** k)) for k in range(5)]
HIGH = [6 * 2 ** k * math.tan(PI / (6 * 2 ** k)) for k in range(5)]
SICILY = [(15.65, 38.27), (15.23, 38.24), (14.75, 38.16), (14.02, 38.04), (13.72, 37.98), (13.36, 38.13), (13.08, 38.06),
          (12.73, 38.18), (12.50, 38.02), (12.43, 37.80), (12.58, 37.63), (13.08, 37.49), (13.55, 37.27), (13.94, 37.09),
          (14.25, 37.05), (14.50, 36.78), (14.85, 36.71), (15.13, 36.66), (15.15, 36.90), (15.31, 37.02), (15.20, 37.20),
          (15.10, 37.35), (15.09, 37.50), (15.21, 37.75), (15.32, 37.87), (15.56, 38.16)]


def digits(n):
    """The first n digits of pi (Machin's formula in whole numbers)."""
    one = 10 ** (n + 10)

    def atan(x):
        s = k = one // x
        i, sg = 3, -1
        while k:
            k //= x * x
            s += sg * (k // i)
            i, sg = i + 2, -sg
        return s
    return str(4 * (4 * atan(5) - atan(239)))[:n]


DIG = digits(150)


def pt(cx, cy, r, a):
    return cx + r * math.cos(a), cy - r * math.sin(a)


def path(pts, close=True):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def split(p):
    k = min(3, int(p))
    return 6 * 2 ** k, min(1.0, p - k), k


def inner(cx, cy, r, p):
    """The polygon inside. p counts doublings: 0 = 6 sides, 1 = 12 ... The middle of each side gets pushed out to the circle."""
    n, f, k = split(p)
    d, a0 = PI / n, PI / 2 + (PI / 6 if k == 0 else 0)
    return [pt(cx, cy, r if j % 2 == 0 else r * lerp(math.cos(d), 1, f), a0 + j * d) for j in range(2 * n)]


def outer(cx, cy, r, p):
    """The polygon outside. Each doubling slices the corners off along the sides that are already there."""
    n, f, _ = split(p)
    d = lerp(PI / n, PI / n / 2, f)
    return [pt(cx, cy, r / math.cos(d), PI / 2 + 2 * PI * j / n + s * d) for j in range(n) for s in (-1, 1)]


def value(tab, p):
    k = min(3, int(p))
    return lerp(tab[k], tab[k + 1], min(1.0, p - k))


def down(v):
    return "%.4f" % (math.floor(v * 1e4 + 1e-6) / 1e4)


def up(v):
    return "%.4f" % (math.ceil(v * 1e4 - 1e-6) / 1e4)


def label(c, s, x, y, size, col, a=1.0, k=1.0):
    """Writing with a dark edge, readable on top of lines."""
    if a <= 0.01 or k <= 0.01:
        return
    f = font("cap", size * k)
    x -= f.measureText(s) / 2
    c.drawString(s, x, y + size * k * 0.36, f, pen(INK, 14 * k, a))
    c.drawString(s, x, y + size * k * 0.36, f, fill(col, a))


def box(c, x, y, w, h, col, r=10, a=1.0):
    rc = skia.Rect.MakeXYWH(x, y, w, h)
    c.drawRoundRect(rc, r, r, fill(col, a))
    c.drawRoundRect(rc, r, r, pen(INK, 6, a))


def person(c, x, y, s, soldier=False, arm=0.0, look=0.0, sad=False, face=1):
    """A blocky figure standing on (x, y), about 400 tall at s = 1. arm: 0 hanging down .. 1 straight out."""
    c.save()
    c.translate(x, y)
    c.scale(s * face, s)
    main, trim = (0xC0392B, 0xB9C0CC) if soldier else (TOGA, 0x9A6BD8)
    for k in (-1, 1):
        box(c, k * 38 - 34, -120, 68, 120, SKIN)
        box(c, k * 38 - 36, -26, 72, 26, 0x7A4B2A, 6)
    c.save()                                                      # far arm
    c.translate(-88, -262)
    box(c, -30, -8, 56, 140, SKIN)
    c.restore()
    box(c, -76, -276, 152, 176, main)
    if soldier:
        box(c, -76, -276, 152, 104, trim)
        for k in range(4):
            box(c, -72 + 37 * k, -122, 32, 48, 0x7A4B2A, 4)
    else:
        p = path([(-73, -273), (-24, -273), (73, -150), (73, -103), (52, -103)])
        c.drawPath(p, fill(trim))
        c.drawPath(p, pen(INK, 4))
    c.save()                                                      # near arm
    c.translate(88, -256)
    c.rotate(-82 * arm)
    box(c, -28, -14, 56, 146, SKIN)
    if soldier:
        c.drawLine(0, 126, 0, 250, pen(INK, 30))
        c.drawLine(0, 126, 0, 250, pen(0xDDE3EC, 18))
        c.drawLine(-30, 142, 30, 142, pen(YEL, 14))
    else:
        c.drawLine(0, 116, 0, 300, pen(0x7A4B2A, 13))
    c.restore()
    c.translate(0, -276)
    c.rotate(look * 12)
    box(c, -58, -116, 116, 114, SKIN, 26)
    if soldier:
        c.drawPath(path([(-70, -152), (-52, -186), (52, -186), (70, -152), (70, -128), (-70, -128)]), fill(0xC0392B))
        box(c, -66, -138, 132, 58, trim, 16)
        box(c, -66, -96, 26, 66, trim, 6)
        box(c, 40, -96, 26, 66, trim, 6)
        c.drawLine(-28, -78, -8, -70, pen(INK, 7))
        c.drawLine(28, -78, 8, -70, pen(INK, 7))
    else:
        c.drawPath(path([(-56, -62), (-34, -46), (34, -46), (56, -62), (52, 14), (0, 44), (-52, 14)]), fill(BEARD))
        c.drawPath(path([(-56, -62), (-34, -46), (34, -46), (56, -62), (52, 14), (0, 44), (-52, 14)]), pen(INK, 5))
        for k in (-1, 1):
            box(c, k * 56 - 14, -100, 28, 52, BEARD, 12)
            c.drawLine(k * 34, -86 + (0 if sad else 4), k * 12, -92 if sad else -84, pen(BEARD, 10))
    for k in (-1, 1):
        c.drawCircle(k * 22, -62, 8, fill(INK))
    if not soldier:
        c.drawArc(skia.Rect.MakeXYWH(-16, -34, 32, 22), 200 if sad else 20, 140, False, pen(INK, 6))
    c.restore()


def ship(c, x, y, s, tilt=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(s, s)
    c.drawLine(0, -20, 0, -230, pen(0x7A4B2A, 14))
    sail = path([(-92, -218), (92, -218), (78, -84), (-78, -84)])
    c.drawPath(sail, fill(0xD94A3D))
    c.drawPath(sail, pen(INK, 6))
    c.drawLine(-44, -150, 44, -150, pen(CREAM, 12))
    for k in range(5):
        c.drawLine(-90 + 42 * k, 20, -112 + 42 * k, 74, pen(0xB98A55, 8))
    hull = path([(-160, -34), (150, -34), (196, -78), (178, 10), (128, 48), (-118, 48), (-150, 10)])
    c.drawPath(hull, fill(0x9A6234))
    c.drawPath(hull, pen(INK, 7))
    c.drawLine(-146, -8, 172, -8, pen(YEL, 8))
    c.restore()


class Film(V.Film):
    def __init__(self, cache):
        self.clips, wd = V.speak(cache)
        self.S, self.E, self.words, t = {}, {}, [], 0.12
        for sid, _txt, gap in SCRIPT:
            d = len(self.clips[sid]) / SR - V.TAIL[sid]
            self.S[sid], self.E[sid] = t, t + d
            self.words.append([(w, t + a, t + b) for w, a, b in wd[sid]])
            t += d + gap
        self.W = {sid: [w[1] for w in ws] for (sid, _, _), ws in zip(SCRIPT, self.words)}
        self.dur = t
        self.chunks = self.chunk()
        self.bg = self.background()

    def draw(self, c, t):
        S = self.S
        c.drawImage(self.bg, 0, 0)
        cuts = [("who", self.hook), ("dad", self.map), ("ask", self.man), ("ruler", self.wrap), ("answer", self.trap),
                ("rome", self.answer), ("fell", self.siege), ("end", self.sand)]
        for k, (sid, scene) in enumerate(cuts):
            if t < S[sid] - 0.2:
                break
        else:
            sid, scene = None, self.last
        start = S[cuts[k - 1][0]] - 0.2 if sid and k else S["end"] - 0.2 if sid is None else -9
        z = 0.93 + 0.07 * pop(t, start, 0.3)                      # every new scene pops in
        c.save()
        c.translate(MID, 800)
        c.scale(z, z)
        c.translate(-MID, -800)
        scene(c, t)
        c.restore()
        self.caption(c, t)

    # -------------------------------------------------------------- opening
    def hook(self, c, t):
        S, Wd = self.S, self.W
        slam = pop(t, 0.0, 0.75)
        p = 0 if t < S["just"] else 2.0 * ease(t, S["just"] + 0.1, 1.3)
        beat = 1 + 0.02 * math.sin(t * 6)
        spin = 0.9 * (1 - ease(t, 0, 0.9))
        c.save()
        c.translate(MID, CY)
        c.rotate(math.degrees(spin))
        c.translate(-MID, -CY)
        c.drawPath(path(outer(MID, CY, R0 * lerp(2.1, 1.0, slam), p)), pen(OUT, 16))
        c.drawPath(path(inner(MID, CY, R0 * lerp(0.25, 1.0, slam), p)), pen(IN, 16))
        c.restore()
        c.drawCircle(MID, CY, R0, pen(CREAM, 9))
        hide = ease(t, S["calc"] - 0.15, 0.2) * (1 - ease(t, S["just"] - 0.1, 0.2))
        maths(c, "π", MID, CY + 10, 400 * beat, YEL, 1 - hide)
        k1 = pop(t, S["calc"], 0.3) * (1 - ease(t, S["deci"] - 0.12, 0.12))
        if k1 > 0.01:
            c.save()
            c.translate(MID, CY)
            c.scale(k1, k1)
            box(c, -115, -160, 230, 320, 0x3A4C86, 26)
            box(c, -88, -132, 176, 70, IN, 10)
            for i in range(9):
                box(c, -88 + 62 * (i % 3), -36 + 60 * (i // 3), 52, 48, CREAM if i != 8 else OUT, 10)
            c.restore()
            self.cross(c, t, Wd["calc"][1])
        k2 = pop(t, S["deci"], 0.3) * (1 - ease(t, S["just"] - 0.12, 0.12))
        if k2 > 0.01:
            label(c, "3.14159…", MID, CY, 118, CREAM, 1, k2)
            self.cross(c, t, Wd["deci"][1])

    def cross(self, c, t, at):
        a, b = ease(t, at, 0.12), ease(t, at + 0.1, 0.12)
        for k, sg in ((a, 1), (b, -1)):
            if k > 0:
                for col, w in ((INK, 44), (OUT, 28)):
                    c.drawLine(MID - 190 * sg, CY - 190, MID - 190 * sg + 380 * sg * k, CY - 190 + 380 * k, pen(col, w))

    def map(self, c, t):
        S, Wd = self.S, self.W
        pts = [(MID + (lo - 14.04) * 0.793 * 330, 640 - (la - 37.45) * 330) for lo, la in SICILY]
        k = ease(t, S["who"] - 0.1, 1.2)
        for i in range(4):
            y = 330 + 210 * i
            p = skia.Path()
            p.moveTo(60, y)
            for x in range(60, 1021, 20):
                p.lineTo(x, y + 9 * math.sin(x / 36 + t * 2 + i))
            c.drawPath(p, pen(0x3B66B8, 6, 0.5))
        land = path(pts)
        c.drawPath(land, fill(0x2F9E77, k))
        c.drawPath(land, pen(CREAM, 9, k))
        label(c, "SICILY", 500, 545, 92, CREAM, ease(t, Wd["who"][-1], 0.25))
        q = pop(t, Wd["who"][3], 0.4)
        x, y = pts[19]
        if q > 0:
            for d in (0, 0.5):
                u = ((t * 0.9 + d) % 1)
                c.drawCircle(x, y, 20 + 80 * u, pen(OUT, 7, 1 - u))
            c.drawCircle(x, y, 22 * q, fill(OUT))
            c.drawCircle(x, y, 22 * q, pen(INK, 6))
            label(c, "SYRACUSE", 800, 990, 66, YEL, 1, q)
            c.drawLine(x, y + 30, 850, 945, pen(YEL, 6, min(1, q)))
        text(c, "about 287–212 BC", MID, 1190, 72, CREAM, ease(t, Wd["who"][4], 0.4), "cap")

    def man(self, c, t):
        S, Wd = self.S, self.W
        rng = np.random.default_rng(3)
        g = ease(t, S["shapes"] - 0.1, 0.4)
        c.drawRect(skia.Rect.MakeXYWH(-90, 1200, 1260, 150), fill(SAND))
        for i in range(46):
            x, y, r, ph = rng.uniform(40, 1040), rng.uniform(120, 760), rng.uniform(3, 8), rng.uniform(0, 6)
            k = pop(t, S["dad"] - 0.1 + 0.012 * i, 0.3)
            c.drawCircle(x, y, r * k, fill(CREAM, (0.55 + 0.45 * math.sin(t * 4 + ph)) * (1 - 0.75 * g)))
        u = ease(t, Wd["dad"][3], 0.9) * (1 - g)                  # a constellation joins up on "the stars"
        con = [(190, 420), (330, 300), (480, 360), (610, 250), (790, 300), (900, 190)]
        for i in range(5):
            f = max(0, min(1, u * 5 - i))
            if f > 0:
                a, b = con[i], con[i + 1]
                c.drawLine(*a, lerp(a[0], b[0], f), lerp(a[1], b[1], f), pen(YEL, 6, 1 - g))
        for x, y in con:
            c.drawCircle(x, y, 13 * pop(t, S["dad"], 0.3), fill(YEL, 1 - g))
        kinds = [(205, 420, IN), (540, 330, YEL), (875, 420, OUT)]
        for i, (x, y, col) in enumerate(kinds):
            k = pop(t, S["shapes"] + 0.16 * i, 0.4)
            if k < 0.01:
                continue
            c.save()
            c.translate(x, y + 14 * math.sin(t * 2.4 + i * 2))
            c.scale(k, k)
            if i == 0:
                c.drawPath(path([pt(0, 0, 130, PI / 2 + 2 * PI * j / 3 + 0.2 * math.sin(t)) for j in range(3)]), pen(col, 13))
            elif i == 1:                                          # the sphere in a cylinder he wanted on his grave
                c.drawCircle(0, 0, 118, fill(col, 0.3))
                c.drawCircle(0, 0, 118, pen(col, 11))
                c.drawOval(skia.Rect.MakeXYWH(-118, -30, 236, 60), pen(col, 6, 0.7))
                for yy in (-118, 118):
                    c.drawOval(skia.Rect.MakeXYWH(-122, yy - 28, 244, 56), pen(CREAM, 8))
                for xx in (-122, 122):
                    c.drawLine(xx, -118, xx, 118, pen(CREAM, 8))
            else:
                c.drawPath(path([pt(0, 0, 125, 2 * PI * j / 6 + 0.3 * t) for j in range(6)]), pen(col, 13))
            c.restore()
        person(c, 520, 1240, 1.45, arm=0.15 + 1.35 * g + 0.05 * math.sin(t * 5), look=-0.4 + 0.8 * g)

    def wrap(self, c, t):
        """The width of the circle, bent around its edge: three times, and 0.14 of one more."""
        S, Wd = self.S, self.W
        cx, cy, r = MID, 620, 300
        c.drawCircle(cx, cy, r, pen(CREAM, 9, 0.9))
        w = ease(t, Wd["ask"][9], 0.4)
        if w > 0:
            c.drawLine(cx - r, cy, cx - r + 2 * r * w, cy, pen(YEL, 18))
            label(c, "width", cx, cy - 52, 52, YEL, w)
        cols = [YEL, IN, LILAC]
        starts = [Wd["ask"][10], Wd["ask"][11] + 0.15, Wd["ask"][13]]
        for i in range(3):
            g = ease(t, starts[i], 0.18)
            if g <= 0:
                continue
            f = ease(t, starts[i] + 0.1, 0.6)                     # curl a straight bar onto the circle
            a0, kap = PI / 2 - 2 * i, max(f, 1e-4)
            x, y = pt(cx, cy, r, a0)
            pts = []
            for s in np.linspace(0, 2 * g, 40):
                u, v = math.sin(kap * s) / kap, (1 - math.cos(kap * s)) / kap      # along the edge, then inwards
                tx, ty, nx, ny = math.sin(a0), math.cos(a0), -math.cos(a0), math.sin(a0)
                pts.append((x + r * (u * tx + v * nx), y + r * (u * ty + v * ny)))
            p = pen(cols[i], 26)
            p.setStrokeCap(skia.Paint.kButt_Cap)
            c.drawPath(path(pts, False), p)
            n = pop(t, max(S["three"] + 0.13 * i, starts[i] + 0.7), 0.3)
            label(c, str(i + 1), *pt(cx, cy, r + 78, a0 - 1), 84, cols[i], 1, n)
        k = ease(t, Wd["three"][2], 0.3)
        if k > 0:
            hot = 1 + 0.5 * ease(t, S["bit"], 0.2) * (0.5 + 0.5 * math.sin(t * 10))
            a0, a1 = PI / 2 - 6, PI / 2 - 2 * PI
            p = pen(OUT, 26 * hot)
            p.setStrokeCap(skia.Paint.kButt_Cap)
            c.drawPath(path([pt(cx, cy, r, lerp(a0, lerp(a0, a1, k), q)) for q in np.linspace(0, 1, 12)], False), p)
            x, y = pt(cx, cy, r + 84, (a0 + a1) / 2)
            label(c, "?", x, y, 110 * hot ** 0.5, OUT, 1, pop(t, Wd["three"][2], 0.3))
        q = pop(t, S["pi"], 0.35)
        if q > 0:
            y = 1190
            maths(c, "π", 230, y, 170, YEL, 1, q)
            maths(c, "=", 370, y, 110, CREAM, ease(t, S["pi"] + 0.15, 0.2))
            m = pop(t, S["pi"] + 0.25, 0.3)
            label(c, "around", 640, y - 55, 74, CREAM, 1, m)
            c.drawLine(640 - 190 * m, y, 640 + 190 * m, y, pen(CREAM, 8))
            label(c, "across", 640, y + 55, 74, YEL, 1, m)

    # -------------------------------------------------------------- the trap
    def trap(self, c, t):
        S, Wd = self.S, self.W
        zoom = ease(t, S["slice"] - 0.1, 0.7) * (1 - ease(t, S["twelve"] - 0.35, 0.6))
        cx, cy, r = MID, lerp(CY, 1000, zoom), lerp(R0, 600, zoom)
        pin = ease(t, Wd["twelve"][0] + 0.1, 0.6)
        pout = ease(t, Wd["same"][3], 0.6)
        for k in ("n24", "n48", "n96"):
            pin += ease(t, S[k], 0.5)
            pout += ease(t, S[k], 0.5)
        close = ease(t, S["n96"] + 1.15, 1.1)                     # right in on the edge, where 96 sides still don't quite touch
        if close > 0:
            m = 100 ** close
            top = lerp(CY - R0, CY, close)
            r = R0 * m
            cy = top + r
            c.save()                                              # turn a corner of the outside shape to the middle
            c.rotate(math.degrees(PI / 96) * close, cx, cy)
        kin, kout = ease(t, Wd["inside"][4], 0.7), ease(t, Wd["outside"][3], 0.7)
        show = 1 - zoom
        lw = lerp(11, 8, close)
        if t < S["inside"]:
            self.ruler(c, t, cx, cy, r)
        # the six triangles
        ktri = ease(t, S["tri"], 0.3) * (1 - ease(t, S["short"] - 0.1, 0.4))
        if ktri > 0:
            v = [pt(cx, cy, r, PI / 2 + PI / 6 + j * PI / 3) for j in range(6)]
            for j in range(6):
                q = pop(t, S["tri"] + 0.12 * j, 0.3) * ktri
                if q > 0.01:
                    c.drawPath(path([(cx, cy), v[j], v[(j + 1) % 6]]), fill([YEL, IN, LILAC][j % 3], 0.22 * min(1, q)))
                    c.drawLine(cx, cy, *v[j], pen(CREAM, 6, 0.8 * min(1, q)))
            q = ease(t, Wd["tri"][-1] - 0.1, 0.25) * ktri
            c.drawLine(cx, cy, *v[4], pen(YEL, 16, q))
            c.drawLine(*v[3], *v[4], pen(YEL, 16, q))
            x, y = (cx + v[4][0]) / 2, (cy + v[4][1]) / 2
            label(c, "1", x + 34, y - 22, 60, YEL, q)
            label(c, "1", cx, v[3][1] - 38, 60, YEL, q)
            for j in range(6):                                    # count the sides
                q = pop(t, S["six"] + 0.07 * j, 0.25) * (1 - ease(t, S["short"] - 0.1, 0.3))
                label(c, "1", *pt(cx, cy, r + 55, PI / 2 - j * PI / 3), 66, IN, 1, q)
            q = ease(t, Wd["six"][2], 0.3) * (1 - ease(t, S["short"] - 0.1, 0.3))
            if q > 0:
                c.drawLine(cx - r * q, cy, cx + r * q, cy, pen(YEL, 16))
                label(c, "2", cx, cy - 6, 80, YEL, q)
        # shortcuts: the slivers the hexagon misses
        ksh = ease(t, Wd["short"][3], 0.3) * (1 - ease(t, S["outside"], 0.4))
        if ksh > 0:
            p = skia.Path()
            p.addCircle(cx, cy, r)
            q = skia.Op(p, path(inner(cx, cy, r, 0)), skia.PathOp.kDifference_PathOp)
            c.drawPath(q, fill(YEL, ksh * (0.5 + 0.2 * math.sin(t * 9))))
        if kout > 0:
            o = outer(cx, cy, r, pout)
            s = lerp(1.35, 1, kout)
            o = [(cx + (x - cx) * s, cy + (y - cy) * s) for x, y in o] if s != 1 else o
            c.drawPath(path(o), pen(OUT, lw, kout * show))
        if show > 0.01:
            c.drawCircle(cx, cy, r, pen(CREAM, lw - 2, show))
        if zoom > 0:                                              # only the piece of circle above the slice
            c.drawArc(skia.Rect.MakeXYWH(cx - r, cy - r, 2 * r, 2 * r), -128, 76, False, pen(CREAM, lw - 2, zoom))
        if kin > 0:
            i = [(cx + (x - cx) * lerp(0.2, 1, kin), cy + (y - cy) * lerp(0.2, 1, kin)) for x, y in inner(cx, cy, r, pin)] if kin < 1 else inner(cx, cy, r, pin)
            c.drawPath(path(i), pen(IN, lw, kin * show))
        if close > 0:
            c.restore()
        if t > S["outside"] and zoom < 0.5 and close == 0:
            maths(c, "π", cx, cy + 6, 230 * (1 + 0.04 * math.sin(t * 8) * ease(t, S["trap"], 0.2)), YEL,
                  ease(t, S["trap"], 0.3) * (1 - 2 * zoom))
        if zoom > 0:
            self.slice(c, t, cx, cy, r, zoom)
        if close > 0:
            q = ease(close, 0.75, 0.25)
            label(c, "zoomed in 100 times", MID, 330, 62, CREAM, q)
            for s, x, yy, col in (("outside", 860, CY - 85, OUT), ("circle", 200, CY - 85, CREAM), ("inside", 860, CY + 90, IN)):
                label(c, s, x, yy, 56, col, q)
        self.pills(c, t, pin)
        self.gauge(c, t, pin, pout, show)

    def ruler(self, c, t, cx, cy, r):
        k = pop(t, self.W["ruler"][-1] - 0.25, 0.4)
        if k <= 0.01:
            return
        a = 0.10 * math.sin(t * 5)
        c.save()
        c.translate(cx, cy - r)
        c.rotate(math.degrees(a))
        c.scale(k, k)
        c.translate(0, -44)
        box(c, -330, -40, 660, 80, YEL, 8)
        for i in range(21):
            c.drawLine(-310 + 31 * i, 38, -310 + 31 * i, 38 - (34 if i % 5 == 0 else 18), pen(INK, 5))
        c.restore()

    def slice(self, c, t, cx, cy, r, z):
        """One sixth of the hexagon, radius 1. Half a side, then Pythagoras twice."""
        Wd, S = self.W, self.S
        h = r * math.cos(PI / 6)
        A, B, M, T = pt(cx, cy, r, PI / 2 + PI / 6), pt(cx, cy, r, PI / 3), (cx, cy - h), (cx, cy - r)
        cut = ease(t, Wd["slice"][5], 0.5)
        hh, le, ne = ease(t, Wd["height"][-1] - 0.15, 0.35), ease(t, Wd["left"][6], 0.35), ease(t, Wd["again"][2], 0.4)
        c.drawPath(path([(cx, cy), A, B]), fill(IN, 0.16 * z))
        for q in (A, B):
            c.drawLine(cx, cy, *q, pen(CREAM, 9, z))
        c.drawLine(*A, *B, pen(IN, 13, z))
        if cut > 0:
            c.drawLine(cx, cy, cx, cy - r * cut, pen(CREAM, 6, 0.8 * z, (4, 18)))
        tri = hh * (1 - le)
        c.drawPath(path([(cx, cy), A, M]), fill(YEL, 0.25 * tri))
        c.drawPath(path([A, M, T]), fill(OUT, 0.55 * ne))
        if hh > 0:
            c.drawLine(cx, cy, cx, cy - h * hh, pen(YEL, 14, z))
        if le > 0:
            c.drawLine(cx, cy - h, cx, cy - h - (r - h) * le, pen(LILAC, 16, z))
        if ne > 0:
            for q in (A, B):
                c.drawLine(*q, lerp(q[0], T[0], ne), lerp(q[1], T[1], ne), pen(OUT, 15, z))
        zz = ease(z, 0.8, 0.2)
        label(c, "1", (cx + A[0]) / 2 - 42, (cy + A[1]) / 2 + 20, 62, CREAM, zz)
        label(c, "0.5", (A[0] + cx) / 2, M[1] + 46, 54, IN, zz * cut)
        label(c, "0.866", cx + 125, cy - h * 0.55, 60, YEL, zz * hh)
        label(c, "0.134", cx + 108, M[1] - 30, 50, LILAC, zz * le)
        label(c, "0.518", A[0] + 60, T[1] - 8, 60, OUT, zz * ne)
        rows = [(hh, "1² − 0.5²", "0.866", YEL, True), (le, "1 − 0.866", "0.134", LILAC, False), (ne, "0.5² + 0.134²", "0.518", OUT, True)]
        for i, (k, s, v, col, root) in enumerate(rows):
            if k > 0:
                self.sum(c, s, v, 1108 + 92 * i, col, k * zz, root)
        text(c, "same idea, in today's decimals (he used fractions)", MID, 262, 34, CREAM, 0.75 * zz * hh)

    def sum(self, c, s, v, y, col, a, root):
        size = 60
        f = font("txt", size)
        w, x = f.measureText(s), 200
        if root:
            p = path([(x - 52, y + 4), (x - 38, y - 4), (x - 24, y + 28), (x - 8, y - 38), (x + w + 10, y - 38)], False)
            c.drawPath(p, pen(CREAM, 6, a))
        c.drawString(s, x, y + size * 0.36, f, fill(CREAM, a))
        text(c, "=", 690, y, size, CREAM, a)
        text(c, v, 830, y, size, col, a, "cap")

    def pills(self, c, t, p):
        S = self.S
        a = ease(t, S["squeeze"] + 0.2, 0.4)
        on = int(round(p))
        for i in range(5):
            x = MID + (i - 2) * 172
            rc = skia.Rect.MakeXYWH(x - 74, 128, 148, 64)
            c.drawRoundRect(rc, 32, 32, fill(IN if i == on else INK, a * (1 if i == on else 0.75)))
            text(c, str(6 * 2 ** i), x, 160, 38, INK if i == on else CREAM, a * (1 if i == on else 0.6), "cap")
        text(c, "sides", MID, 216, 32, CREAM, 0.8 * a * (1 - ease(t, S["slice"], 0.3) * (1 - ease(t, S["twelve"], 0.3))))

    def gauge(self, c, t, pin, pout, show):
        """Pi on a number line between two walls that close in, with the limits written underneath."""
        S, Wd = self.S, self.W
        a = ease(t, Wd["six"][-1] - 0.2, 0.3) * show
        if a <= 0.01:
            return
        lo, hi = value(LOW, pin), value(HIGH, pout)
        kh = pop(t, Wd["long"][3], 0.35)
        y, x0, x1 = 1130, 130, 950

        def X(v):
            return x0 + (v - 2.96) / 0.54 * (x1 - x0)
        c.drawLine(x0, y, x1, y, pen(CREAM, 6, 0.45 * a))
        for i in range(6):
            c.drawLine(X(3 + i / 10), y - 12, X(3 + i / 10), y + 12, pen(CREAM, 5, 0.45 * a))
        if kh > 0:
            c.drawRect(skia.Rect.MakeLTRB(X(lo), y - 26, X(hi), y + 26), fill(YEL, 0.35 * a * min(1, kh)))
        bang = 1 + 0.35 * max(0, 1 - abs(t - S["trap"] - 0.45) / 0.25)
        c.drawRect(skia.Rect.MakeLTRB(X(lo) - 20, y - 44 * bang, X(lo), y + 44 * bang), fill(IN, a))
        if kh > 0:
            c.drawRect(skia.Rect.MakeLTRB(X(hi), y - 44 * kh * bang, X(hi) + 20, y + 44 * kh * bang), fill(OUT, a))
        ys = 1265
        k0 = pop(t, Wd["short"][5], 0.35)
        three = t < S["twelve"] - 0.2
        first = 1 - ease(t, S["short"], 0.3)
        text(c, "6 ÷ 2 = 3", MID, ys, 100, IN, a * first, "cap")
        if k0 > 0:
            label(c, "3" if three else down(lo), 235, ys, 86, IN, a, k0)
            maths(c, "<", 432, ys, 90, CREAM, a, k0)
            maths(c, "π", MID, ys, 130, YEL, a, k0)
        if kh > 0:
            maths(c, "<", 648, ys, 90, CREAM, a, kh)
            label(c, "3.46" if three else up(hi), 845, ys, 86, OUT, a, kh)

    def answer(self, c, t):
        S, Wd = self.S, self.W
        T = Wd["answer"]
        sm = ease(t, S["both"] - 0.1, 0.4)

        def mixed(x, y, n, d, col, k):
            if k <= 0.01:
                return
            c.save()
            c.translate(x, y)
            c.scale(k, k)
            label(c, "3", -75, 0, 190, col)
            label(c, n, 70, -62, 92, col)
            c.drawLine(8, 0, 132, 0, pen(INK, 22))
            c.drawLine(8, 0, 132, 0, pen(col, 11))
            label(c, d, 70, 62, 92, col)
            c.restore()
        y = 520
        mixed(195, y, "10", "71", IN, pop(t, T[4], 0.4))
        mixed(885, y, "1", "7", OUT, pop(t, T[8], 0.4))
        k = pop(t, S["answer"], 0.4)
        maths(c, "<", 405, y, 120, CREAM, 1, k)
        maths(c, "π", MID, y, 240 * (1 + 0.03 * math.sin(t * 5)), YEL, 1, k)
        maths(c, "<", 680, y, 120, CREAM, 1, k)
        f = font("cap", 128)
        for i, (v, col, kk) in enumerate(((223 / 71, IN, T[5]), (PI, YEL, S["both"] + 0.25), (22 / 7, OUT, T[10]))):
            q = ease(t, kk, 0.3)
            yy = 850 + 165 * i
            s = "%.10f" % v
            w = f.measureText("3.140845…")
            c.save()
            c.translate(MID - w / 2, yy)
            hl = ease(t, Wd["both"][-4], 0.25)
            wide = f.measureText("3.14")
            c.drawRoundRect(skia.Rect.MakeXYWH(-16, -68, wide + 20, 136), 22, 22, fill(YEL, 0.95 * hl * q))
            c.drawString("3.14", 0, 46, f, fill(mix(col, INK, hl), q))
            c.drawString(s[4:8] + "…", wide, 46, f, fill(col, q * (1 - 0.45 * hl)))
            c.restore()

    # -------------------------------------------------------------- the end of his life
    def siege(self, c, t):
        S, Wd = self.S, self.W
        sea = 1010
        c.drawCircle(850, 300, 80, fill(CREAM, 0.9))
        c.drawCircle(815, 280, 74, fill(NIGHT))
        for i, (x, d) in enumerate(((880, 0.0), (1010, 0.25))):   # ships further back
            ship(c, x + 420 * (1 - ease(t, S["rome"] + d, 1.6)), sea - 70 - 30 * i + 6 * math.sin(t * 2 + i), 0.55, 2 * math.sin(t * 1.6 + i))
        up_ = ease(t, Wd["claw"][5] - 0.1, 1.5)
        shake = math.sin(t * 7) * 5 * up_
        sx = 700 + 520 * (1 - ease(t, S["rome"], 1.7))
        sy = sea - 10 + 8 * math.sin(t * 2.2) * (1 - up_) - 330 * up_
        tilt = -34 * up_ + shake
        ha = ease(t, S["claw"], 0.5)                              # the arm swings out over the wall
        px, py = 250, 500
        ex, ey = lerp(330, 700, ha), lerp(250, 330, ha)
        for col, w in ((INK, 44), (0x9A6234, 30)):
            c.drawLine(px - (ex - px) * 0.45, py - (ey - py) * 0.45, ex, ey, pen(col, w))
        ship(c, sx, sy, 1.0, tilt)
        grab = ease(t, Wd["claw"][3], 0.5)
        tx, ty = lerp(ex, sx + 40, up_), lerp(ey + 90, sy - 250 * math.cos(math.radians(tilt)) + 20, grab)
        if ha > 0.2:
            c.drawLine(ex, ey, tx, ty, pen(CREAM, 8))
            for k in (-1, 1):
                p = path([(tx, ty - 6), (tx + k * 52, ty + 24), (tx + k * 40, ty + 76)], False)
                c.drawPath(p, pen(INK, 26))
                c.drawPath(p, pen(0xB9C0CC, 14))
        rng = np.random.default_rng(1)
        if up_ > 0.1:
            for i in range(16):
                u = (t * 1.5 + rng.uniform()) % 1
                x = sx + rng.uniform(-140, 140)
                c.drawCircle(x, lerp(sy + 60, sea + 20, u * u), 9 * (1 - 0.5 * u), fill(0x8CC4FF, 0.9))
        for j, col in enumerate((0x2C5FB3, 0x24509A, 0x1C417F)):  # sea
            p = skia.Path()
            p.moveTo(-100, 1360)
            for x in range(-100, 1181, 20):
                p.lineTo(x, sea + 26 + 62 * j + 14 * math.sin(x / 60 + t * (2.4 - 0.5 * j) + j * 2))
            p.lineTo(1180, 1360)
            p.close()
            c.drawPath(p, fill(col))
        for row in range(9):                                      # city wall, in front of the water
            for q in range(4):
                x = -60 + 110 * q - (55 if row % 2 else 0)
                c.drawRoundRect(skia.Rect.MakeXYWH(x, 566 + 88 * row, 104, 82), 6, 6, fill(mix(SAND, 0x9A7A45, 0.25 * ((row * 3 + q) % 3))))
        for q in range(4):
            box(c, -60 + 104 * q, 500, 66, 72, SAND, 6)
        person(c, 110, 566, 0.62, arm=0.4 + 0.9 * ha, look=0.3)
        label(c, "SYRACUSE", 185, 1290, 50, CREAM, 1)

    def sand(self, c, t):
        """Archimedes at his circles, and a soldier's shadow."""
        S, Wd = self.S, self.W
        leg = ease(t, S["legend"] - 0.2, 0.6)
        c.drawRect(skia.Rect.MakeXYWH(-90, 940, 1260, 420), fill(SAND))
        c.drawRect(skia.Rect.MakeXYWH(-90, 940, 1260, 420), pen(0xB8924E, 8))
        cx, cy = 540, 1140
        d = ease(t, S["fell"] - 0.1, 1.6)
        for i, (x, r) in enumerate(((cx, 260), (cx - 90, 120), (cx + 130, 90))):
            rc = skia.Rect.MakeXYWH(x - r, cy - r * 0.55, 2 * r, r * 1.1)
            c.drawArc(rc, -90, 360 * max(0, min(1, d * 1.6 - 0.25 * i)), False, pen(0x7A5524, 13))
        hx = math.sqrt(3) / 2
        if d > 0.8:
            c.drawPath(path([(cx + 260 * u, cy + 143 * v) for u, v in ((0, -1), (hx, -0.5), (hx, 0.5), (0, 1), (-hx, 0.5), (-hx, -0.5))]), pen(0x7A5524, 9, ease(d, 0.8, 0.2)))
        come = ease(t, Wd["fell"][7], 1.0)
        if come > 0:
            c.drawPath(path([(1180, 960), (1180, 1340), (1180 - 760 * come, 1290), (1180 - 830 * come, 1140), (1180 - 760 * come, 1010)]), fill(INK, 0.38 * come))
            person(c, 1210 - 370 * come, 960, 1.3, soldier=True, arm=0.25, face=-1)
        person(c, 250, 960, 1.3, arm=0.35 + 0.45 * leg + 0.04 * math.sin(t * 5) * (1 - leg), look=0.6 * (1 - leg), sad=come > 0.5)
        text(c, "212 BC", MID, 290, 150, YEL, ease(t, Wd["fell"][2], 0.3) * (1 - leg), "cap")
        if leg > 0:
            c.drawRect(skia.Rect.MakeXYWH(-90, -100, 1260, 1460), fill(INK, 0.35 * leg))
            q = pop(t, Wd["legend"][6], 0.4)
            if q > 0.01:
                c.save()
                c.translate(400, 250)
                c.scale(q, q)
                p = skia.Path()
                p.addRoundRect(skia.Rect.MakeXYWH(-330, -120, 780, 220), 44, 44)
                p = skia.Op(p, path([(-120, 80), (-30, 80), (-110, 175)]), skia.PathOp.kUnion_PathOp)
                c.drawPath(p, fill(CREAM))
                c.drawPath(p, pen(INK, 9))
                text(c, "Don't disturb", 60, -52, 82, INK, 1, "cap")
                text(c, "my circles.", 60, 42, 82, INK, 1, "cap")
                c.restore()
            text(c, "(probably just a legend)", MID, 1322, 44, CREAM, 0.9 * leg)

    def last(self, c, t):
        """The digits of pi wind out from the circle."""
        t0 = self.S["end"] - 0.2
        cx, cy = MID, 690
        c.drawCircle(cx, cy, 190, pen(CREAM, 9))
        maths(c, "π", cx, cy + 8, 250 * (1 + 0.04 * math.sin(t * 6)), YEL, 1, pop(t, t0, 0.4))
        s = DIG[0] + "." + DIG[1:]
        ang, turn, u = 0.0, 0.16 * (t - t0), (t - t0) * 42
        for i, ch in enumerate(s):
            r = 250 + 68 * ang / (2 * PI)
            a = PI / 2 - ang - turn
            k = pop(u, i, 6)
            x, y = pt(cx, cy, r, a)
            if k > 0.01:
                c.save()
                c.translate(x, y)
                c.rotate(90 - math.degrees(a))
                col = YEL if i < 4 else [CREAM, IN, LILAC, OUT][(i // 10) % 4]
                text(c, ch, 0, 0, 58 * k, col, 1, "cap")
                c.restore()
            ang += (28 if ch == "." or i == 0 else 46) / r

    # -------------------------------------------------------------- sound
    def sound(self, out):
        n = int(self.dur * SR)
        vo, fx, music = (np.zeros(n + 5 * SR, np.float32) for _ in range(3))
        S, Wd = self.S, self.W
        rng = np.random.default_rng(4)

        def add(buf, t, s, g):
            i = max(0, int(t * SR))
            s = s[:len(buf) - i]
            buf[i:i + len(s)] += s * g

        def tone(f, d, decay, shape=(1, 0.35, 0.12)):
            u = np.arange(int(d * SR)) / SR
            s = sum(g * np.sin(2 * PI * f * (k + 1) * u) * np.exp(-decay * (k + 1) * u) for k, g in enumerate(shape))
            return (s * np.minimum(1, u / 0.004) * np.minimum(1, (d - u) / 0.02)).astype(np.float32)

        def noise(d, lo, hi):
            """Soft noise between two pitches, swelling and fading: whooshes, water, waves."""
            m = int(d * SR)
            sp = np.fft.rfft(rng.normal(0, 1, m))
            fr = np.fft.rfftfreq(m, 1 / SR)
            s = np.fft.irfft(sp * np.exp(-((np.log2(np.maximum(fr, 1)) - np.log2(math.sqrt(lo * hi))) / np.log2(hi / lo)) ** 2 * 2), m)
            s *= np.sin(PI * np.linspace(0, 1, m)) ** 2
            return (s / np.abs(s).max()).astype(np.float32)

        def thud(f=70):
            u = np.arange(int(0.6 * SR)) / SR
            return (np.sin(2 * PI * f * (u + 0.03 * (1 - np.exp(-u * 30)))) * np.exp(-u * 9)).astype(np.float32)

        for sid, s in self.clips.items():
            add(vo, S[sid], s / np.sqrt(np.mean(s ** 2)) * 0.12, 1)
        penta = [0, 3, 5, 7, 10]

        def note(k):
            return 220 * 2 ** ((penta[k % 5] + 12 * (k // 5)) / 12)
        for sid in ("who", "dad", "ask", "ruler", "slice", "twelve", "answer", "rome", "fell", "end"):
            add(fx, S[sid] - 0.4, noise(0.5, 300, 2500), 0.16)
        add(fx, S["n96"] + 1.2, noise(1.2, 200, 1800), 0.2)
        T = Wd
        pops = [[T["calc"][0], T["deci"][0], S["just"] + 0.2], [T["who"][3], T["who"][-1], *[S["shapes"] + 0.16 * i for i in range(3)]],
                [T["ask"][10], T["ask"][11] + 0.15, T["ask"][13], T["three"][2], S["pi"]],
                [S["tri"] + 0.12 * j for j in range(6)], [S["six"] + 0.07 * j for j in range(6)] + [T["six"][2], T["six"][-1]],
                [T["short"][5], T["long"][3]], [T["height"][-1], T["left"][6], T["again"][2], S["twelve"] + 0.2, T["same"][3]],
                [S["n24"], S["n48"], S["n96"]], [T["answer"][4], T["answer"][8], T["both"][-4]], [T["legend"][6]]]
        for g in pops:
            for k, t in enumerate(g):
                add(fx, t, tone(note(5 + k), 0.5, 9), 0.2)
        for t in (0.35, T["calc"][1], T["deci"][1], S["trap"] + 0.4, S["n96"] + 0.35):
            add(fx, t, thud(), 0.4)
        for k in range(3):                                        # war drums, a splash, then waves
            add(fx, S["rome"] + 0.5 * k, thud(55), 0.4)
        add(fx, T["claw"][5] - 0.1, noise(1.4, 400, 5000), 0.2)
        add(fx, S["rome"], noise(S["fell"] - S["rome"], 150, 900), 0.09)
        add(fx, T["fell"][7] + 0.5, thud(48), 0.5)
        for i in range(90):                                       # the digits tick out
            if i * 0.048 < self.dur - S["end"] - 0.6:
                add(fx, S["end"] - 0.2 + i * 0.048, tone(note(10 + i % 5), 0.08, 40), 0.05)
        beat, k, t = 0.25, 0, 0.0
        calm = [(0, 7, 12, 15), (-4, 3, 8, 15), (-2, 5, 10, 14), (-5, 2, 7, 14)]
        dark = [(0, 7, 12, 15), (-4, 3, 8, 12), (-7, 0, 5, 8), (-5, 2, 7, 11)]
        while t < self.dur - 1.0:
            war, sad = S["rome"] - 0.3 < t < S["fell"] - 0.2, S["fell"] - 0.2 <= t < S["end"] - 0.3
            ch = (dark if war or sad else calm)[(k // 16) % 4]
            semi = ch[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + (12 if k % 8 == 3 and not war else -12 if war else 0)
            if not sad or k % 4 == 0:
                add(music, t, tone(220 * 2 ** (semi / 12), 1.2, 4.5, (1, 0.25, 0.05)), 0.09 if war else 0.075)
            if k % 16 == 0:
                u = np.arange(int(4.2 * SR)) / SR
                pad = sum(np.sin(2 * PI * 110 * 2 ** (x / 12) * u * d) for x in ch[:3] for d in (0.998, 1.002))
                add(music, t, (pad * np.minimum(1, u / 0.7) * np.minimum(1, (4.2 - u) / 0.7)).astype(np.float32), 0.012)
            k, t = k + 1, t + beat
        env = np.convolve((np.abs(vo) > 0.02).astype(np.float32)[::100], np.ones(60) / 60, "same")
        duck = 1 - 0.45 * np.clip(np.repeat(env, 100)[:len(vo)] * 2, 0, 1)
        mixd = np.tanh(vo + fx * 0.7 + music * duck)[:n]
        mixd[-SR // 2:] *= np.linspace(1, 0, SR // 2)
        with wave.open(out, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((mixd * 0.9 * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    V.SCRIPT, V.Film = SCRIPT, Film
    V.main()
