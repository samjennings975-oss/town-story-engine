"""Essential singularities: a 44 second, 1080x1920, 60 fps maths Short in the serious style: no narrator and no people.

    .venv/bin/python tools/essential_singularity.py out.mp4      (all the other options: see tools/short_kit.py)
    .venv/bin/python tools/essential_singularity.py --check      checks the maths numerically

The story, all of it calculated, one pixel at a time (a phase portrait: hue is the angle of f(z), dark is small, pale is big):
    e^z near 0        zoom in and only one colour is left, because the values close in on 1
    e^(1/z) near 0    zoom in and every colour keeps pouring out. The circle |z| = r is sent to the curve
                      exp(e^(-i theta) / r), which looks like two spokes that spin faster and faster as r shrinks
    e^(1/z) = w       is solved by z = 1 / (ln w + 2 pi i k) for every whole number k. They sit on a circle through 0 of
                      diameter 1 / |ln |w||, and pile up at 0, so any window round 0 holds infinitely many
    w -> 0            the circle shrinks to the point itself, and at w = 0 there is no solution: 0 is the one value missed
    Picard's great theorem: in every punctured neighbourhood of an essential singularity a function takes every complex
                      value, with at most one exception, infinitely often
Bands too fine or too fast for the screen fade to their average colour, so there is no false pattern near the point.
Sources: Wikipedia, "Picard theorem" and "Essential singularity"; Wegert, "Visual Complex Functions" (phase portraits).
"""
import cmath
import math
import os
import sys

import numpy as np
import skia
from numba import njit

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import piston_function as A  # noqa: E402
import short_kit as K  # noqa: E402
from piston_function import AMB, BG, GREY, H, ICE, MID, PI, W, WHITE, ease, lerp, window  # noqa: E402

CX, CY, R = 540, 810, 430               # the window we zoom into
VX, VY, VR, VMAX = 540, 1435, 165, 2.6   # the little plane of values, out to |w| = VMAX
FULL = 1500                              # a window this big covers the screen
WHEEL = [0x5FB8FF, 0x8C86F5, 0xE070C8, 0xFF6C82, 0xFFA85C, 0xF2DC78, 0x7FD79A, 0x4CC9CF]
STEP = PI / 3                            # one square of the grid


def wheel(n=2048):
    c = np.array([A.arr(h) for h in WHEEL + WHEEL[:1]])
    x = np.linspace(0, len(WHEEL), n, endpoint=False)
    return np.stack([np.interp(x, np.arange(len(WHEEL) + 1), c[:, k]) for k in range(3)], -1).astype(np.float32)


HUES = wheel()


@njit(cache=True, fastmath=True)
def portrait(out, kind, cx, cy, px, rate, rad, dim, hues, mean):
    """Fills out (H, W, 4) with f near the middle, px pixels to a unit. kind 0: e^(1/z), 1: e^z, 2: w itself.
    rate is how much 1/L changes in a frame times L. Bands that are too fine or too quick become their average."""
    n, m = out.shape[0], out.shape[1]
    nh = hues.shape[0]
    for j in range(n):
        for i in range(m):
            x, y = (i + 0.5 - cx) / px, (cy - j - 0.5) / px
            r2 = x * x + y * y + 1e-12
            edge = rad - math.sqrt(r2) * px + 0.5
            if edge <= 0:
                out[j, i, 3] = 0
                continue
            if kind == 0:
                la, ar, g = x / r2, -y / r2, 1 / r2
                quick = rate / math.sqrt(r2)
            elif kind == 1:
                la, ar, g, quick = x, y, 1.0, 0.0
            else:
                la, ar, g, quick = 0.5 * math.log(r2), math.atan2(y, x), 1 / math.sqrt(r2), 0.0
            foot = g / px                                          # radians to a pixel
            keep = math.exp(-0.5 * (0.45 * foot) ** 2 - 0.5 * (0.4 * quick) ** 2)
            q = ar / (2 * math.pi)
            k = int((q - math.floor(q)) * nh) % nh
            s = math.tanh(la / 3)
            low = 1 + 0.72 * min(s, 0.0)
            pale = 0.42 * max(s, 0.0)
            # thin grid lines where the size or the angle passes a step
            line = 0.0
            for v in (la, ar):
                d = abs(v / STEP - math.floor(v / STEP + 0.5)) * STEP / foot
                line = max(line, 1.5 - d)
            wide = foot / STEP
            line = min(max(line, 0.0), 1.0) * 0.38 * max(0.0, 1 - 3.5 * wide) * math.exp(-(1.2 * quick) ** 2)
            for c in range(3):
                v = mean[c] + (hues[k, c] - mean[c]) * keep
                v = (v * low + (255 - v * low) * pale) * (1 - line) * dim
                out[j, i, c] = int(min(255.0, max(0.0, v)))
            out[j, i, 3] = int(255 * min(1.0, edge))


def colour(w):
    """The colour of the value w, as in the portrait."""
    s = math.tanh(math.log(max(abs(w), 1e-9)) / 3)
    v = HUES[int((cmath.phase(w) / (2 * PI)) % 1 * len(HUES)) % len(HUES)] * (1 + 0.72 * min(s, 0))
    v = v + (255 - v) * 0.42 * max(s, 0)
    return (int(v[0]) << 16) | (int(v[1]) << 8) | int(v[2])


def track(t, keys):
    """Smooth steps between (time, value) pairs."""
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            x = max(0.0, (t - a) / (b - a))
            return lerp(p, q, x * x * (3 - 2 * x))
    return keys[-1][1]


# scene times
KEY, ORD, ESS, PICK, ZERO, THM, END = 4.8, 9.2, 13.4, 18.2, 29.4, 35.8, 44.0
W0 = 1.9 * cmath.exp(0.75j)              # the value we pick first


def depth(t):
    """1 / L for the e^(1/z) window, where L is half its width. It grows steadily, so the bands pour out steadily."""
    if t < KEY + 1:
        return 2.5 + 6.5 * t
    if t < PICK - 0.4:
        return 0.8 + 32 * ease(t, ESS + 0.5, 4.2)
    if t < THM:
        return track(t, [(PICK - 0.4, 32.8), (PICK + 0.6, 1.1), (PICK + 4.4, 1.1), (PICK + 8.0, 40), (PICK + 9.4, 40), (ZERO - 0.1, 2.6)])
    return track(t, [(THM, 2.6), (THM + 3.6, 28), (END, 2.5)])


def target(t):
    """ln w for the value we are looking for, followed without a jump."""
    turn = 2 * PI * track(t, [(PICK + 2.3, 0), (PICK + 4.3, 1)])
    ln, ar = math.log(abs(W0)), cmath.phase(W0) + turn
    if t > ZERO:
        ln = track(t, [(ZERO + 0.3, ln), (ZERO + 1.6, -1.4), (ZERO + 2.7, -4)])
        if t > ZERO + 2.7:                                        # then the circle's width goes steadily to nothing
            ln = -1 / max(1e-5, 0.25 * (1 - ease(t, ZERO + 2.7, 1.1)))
    return ln, ar


class Film(K.Serious):
    SCRIPT = [("all", "", 0)]
    SCENES = [("all", 0, "all")]
    START = 0.0
    MASTER = "loudnorm=I=-20:TP=-2,afade=t=out:st=42.6:d=1.4"

    def __init__(self):
        super().__init__()
        self.clips = {}                                           # silence, nothing to mix in

    def speak(self):
        self.tails = {"all": 0}
        return {"all": np.zeros(int(END * K.V.SR), np.float32)}, {"all": []}

    def sounds(self, m):
        for t in (KEY, ORD + 0.6, ESS, PICK, PICK + 4.6, THM):
            m.whoosh(t, 0.07)
        m.pops([PICK + 0.9 + 0.14 * k for k in range(8)], 0.09)
        m.add(ORD + 3.0, m.tone(329.6, 2.4, 2), 0.12)
        for k in range(12):                                       # round once, and every solution steps to the next
            m.add(PICK + 2.4 + 0.15 * k, m.tone(440 * 2 ** ([0, 3, 7, 10][k % 4] / 12), 0.6, 7), 0.035)
        u = m.tone(220, 1.2, 2.5, slide=-0.25)
        m.add(ZERO + 2.7, u, 0.1)
        m.thud(ZERO + 3.75, 0.2, 60)
        for k, hz in enumerate((220, 329.6, 440, 554.4)):
            m.add(THM + 0.8 + 0.08 * k, m.tone(hz, 3.5, 1.3), 0.09)

    def __getstate__(self):
        return {k: v for k, v in super().__getstate__().items() if k not in ("_buf", "_values")}

    # ------------------------------------------------------------ pieces
    def field(self, ink, kind, deep, rad, dim=1.0, a=1.0, rate=0.0, cy=CY, px=None):
        if a < 0.01:
            return
        if not hasattr(self, "_buf"):
            self._buf = np.zeros((H, W, 4), np.uint8)
        y0, y1 = max(0, int(cy - rad - 2)), min(H, int(cy + rad + 2))
        buf = self._buf[y0:y1]
        portrait(buf, kind, CX, cy - y0, (px or R) * deep, rate, rad, dim, HUES, HUES.mean(0))
        im = skia.Image.fromarray(np.ascontiguousarray(buf), skia.kRGBA_8888_ColorType, skia.kUnpremul_AlphaType)
        ink.c.drawImage(im, 0, y0, skia.SamplingOptions(), skia.Paint(Alphaf=a))
        if rad < 1000:
            ink.c.drawCircle(CX, cy, rad, A.pen(WHITE, 3, 0.75 * a))

    def heart(self, ink, a=1.0, s=1.0):
        """The point itself: a small hole, because the function has no value there."""
        ink.c.drawCircle(CX, CY, 10 * s, A.fill(BG, a))
        ink.c.drawCircle(CX, CY, 10 * s, A.pen(WHITE, 4 * s, a))

    def values(self, ink, a=1.0):
        if a < 0.01:
            return
        if not hasattr(self, "_values"):
            b = np.zeros((2 * VR + 4, 2 * VR + 4, 4), np.uint8)
            portrait(b, 2, VR + 2, VR + 2, VR / VMAX, 0.0, VR, 1.0, HUES, HUES.mean(0))
            self._values = skia.Image.fromarray(b, skia.kRGBA_8888_ColorType, skia.kUnpremul_AlphaType)
        ink.c.drawImage(self._values, VX - VR - 2, VY - VR - 2, skia.SamplingOptions(), skia.Paint(Alphaf=a))
        ink.c.drawCircle(VX, VY, VR, A.pen(WHITE, 3, 0.75 * a))
        ink.text("every", VX - VR - 40, VY - 30, 50, GREY, a, 1)
        ink.text("value", VX - VR - 40, VY + 30, 50, GREY, a, 1)

    def at(self, w):
        return VX + w.real * VR / VMAX, VY - w.imag * VR / VMAX

    def mark(self, ink, x, y, col, r=15, a=1.0):
        ink.c.drawCircle(x, y, r + 5, A.fill(BG, 0.8 * a))
        ink.c.drawCircle(x, y, r, A.fill(col, a))
        ink.c.drawCircle(x, y, r, A.pen(WHITE, 4, a))

    def clip(self, ink, x, y, r):
        for c in (ink.c, ink.q):
            c.save()
            c.clipPath(skia.Path.Circle(x, y, r), True)

    def unclip(self, ink):
        ink.c.restore()
        ink.q.restore()

    def say(self, ink, s, t, a, b, y=310, col=WHITE, size=66):
        ink.text(s, MID, y, size, col, window(t, a, b, 0.4))

    def shade(self, ink, a):
        """Darkens the top so words can be read over a full screen of colour."""
        g = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 620)], [A.rgb(BG, 0.94 * a), A.rgb(BG, 0.86 * a), A.rgb(BG, 0)], [0, 0.62, 1])
        ink.c.drawRect(skia.Rect.MakeWH(W, 620), skia.Paint(Shader=g))

    # ------------------------------------------------------------ the film
    def all(self, ink, u, t):
        if t < KEY + 1.0:
            self.hook(ink, t)
        if KEY + 0.4 < t < PICK - 0.35:
            self.compare(ink, t)
        if PICK - 0.35 <= t < THM + 0.6:
            self.solve(ink, t)
        if t >= THM:
            self.theorem(ink, t)

    def hook(self, ink, t):
        gone = ease(t, KEY, 0.9)
        self.field(ink, 0, depth(t), lerp(FULL, R, gone), 1, 1, 6.5 / 60 / depth(t))
        self.heart(ink)
        self.shade(ink, 1 - gone)
        ink.tex(r"f(z)=e^{1/z}", MID, 210, 120, WHITE, 1 - gone, tint={"z": AMB})
        ink.text("Zoom in on one point.", MID, 365, 70, WHITE, 1 - ease(t, 2.2, 0.4))
        ink.text("It never settles.", MID, 365, 70, AMB, window(t, 2.6, KEY))

    def compare(self, ink, t):
        a = ease(t, KEY + 0.5, 0.7)
        # an ordinary function
        o = a * (1 - ease(t, ESS - 0.25, 0.5))
        deep = 0.36 * 300 ** ease(t, ORD + 0.5, 2.6)
        self.field(ink, 1, deep, R, 1, o)
        self.values(ink, a)
        ink.tex(r"f(z)=e^{z}", MID, 190, 104, WHITE, o, tint={"z": AMB})
        self.say(ink, "Each colour is one value.", t, KEY + 1.0, ORD)
        self.say(ink, "Zoom in, and one colour is left.", t, ORD + 0.4, ESS - 0.2)
        ex = window(t, KEY + 1.3, ORD + 0.1)
        if ex > 0:                                                # a point, and the value it is sent to
            s = t - KEY - 1.3
            z = complex(0.85 * math.cos(1.5 * s + 0.6) - 0.35, 1.9 * math.sin(1.5 * s + 0.6))
            w = cmath.exp(z)
            x0, y0 = CX + z.real * R * 0.36, CY - z.imag * R * 0.36
            x1, y1 = self.at(w)
            ink.line([(x0, y0), (x1, y1)], WHITE, 3, 0.75 * ex, 0.3, (4, 14))
            self.mark(ink, x0, y0, colour(w), 20, ex)
            self.mark(ink, x1, y1, colour(w), 15, ex)
            ink.tex("z", x0 + 48, y0 - 30, 74, WHITE, ex)
            ink.tex("f(z)", VX + VR + 40, VY, 74, WHITE, ex, align=0)
        n = window(t, ORD + 0.3, ESS - 0.1)
        if n > 0:                                                 # where the whole window is sent: it closes in on 1
            th = np.linspace(0, 2 * PI, 200)
            w = np.exp(np.exp(1j * th) / deep)
            self.clip(ink, VX, VY, VR)
            ink.line(np.stack(self.at(w), -1), WHITE, 5, n, 0.7)
            self.unclip(ink)
            one = ease(t, ORD + 2.2, 0.5) * n
            self.mark(ink, *self.at(1 + 0j), colour(1 + 0j), 13, one)
            ink.tex(r"\rightarrow\,1", VX + VR + 40, VY, 80, WHITE, one, align=0)
        # an essential singularity
        e = ease(t, ESS - 0.25, 0.5)
        if e > 0:
            d, d0 = depth(t), depth(t - 1 / 60)
            self.field(ink, 0, d, R, 1, e, abs(d - d0) / d)
            self.heart(ink, e)
            ink.tex(r"f(z)=e^{1/z}", MID, 190, 104, WHITE, e, tint={"z": AMB})
            self.say(ink, "Zoom in, and every colour stays.", t, ESS + 0.4, PICK - 0.1)
            self.clip(ink, VX, VY, VR)
            for k in range(36, -1, -1):                           # where the edge of the window is sent, and has just been
                q = depth(max(ESS, t - k / 60))
                ln = np.linspace(-4, 1.2, 40)
                c = np.clip(ln / q, -1, 1)
                for sgn in (1, -1):
                    w = np.exp(ln - 1j * sgn * q * np.sqrt(1 - c * c))
                    ink.line(np.stack(self.at(w), -1), WHITE, 5 if k == 0 else 4, e * (1 if k == 0 else 0.16 * (1 - k / 37)), 0.5 if k == 0 else 0)
            self.unclip(ink)

    def solutions(self, ink, t, deep, a):
        """Every z in the window with e^(1/z) = w."""
        ln, ar = target(t)
        px = R * deep
        col = colour(cmath.exp(complex(max(ln, -12), ar)))
        col = A.mix(col, WHITE, 0.25)
        self.clip(ink, CX, CY, R)
        # 1 / (ln + i s) for every real s is a circle through 0
        s = np.sinh(np.linspace(-9, 9, 900))
        q = 1 / (ln + 1j * s) if abs(ln) > 1e-6 else -1j / np.where(s == 0, 1e-9, s)
        p = np.stack([CX + q.real * px, CY - q.imag * px], -1)
        p = np.clip(p, -4000, 6000)
        ink.line(p, WHITE, 3, 0.6 * a, 0.5)
        k = np.arange(-1500, 1501)
        z = 1 / (ln + 1j * (ar + 2 * PI * k))
        x, y = CX + z.real * px, CY - z.imag * px
        gap = np.abs(z) ** 2 * 2 * PI * px
        on = (np.hypot(x - CX, y - CY) < R + 30) & (gap > 3.2)
        born = PICK + 0.9
        for i in np.argsort(gap):                                 # the big ones go on top
            if on[i]:
                g = ease(t, born + 0.09 * min(12, abs(k[i])), 0.35)
                r = min(17, 0.3 * gap[i]) * g
                if r > 5:
                    self.mark(ink, x[i], y[i], col, r, a)
                elif r > 0.3:
                    ink.dot(x[i], y[i], r + 0.8, WHITE, a, 0.4)
        self.unclip(ink)

    def solve(self, ink, t):
        gone = 1 - ease(t, THM, 0.6)
        d, d0 = depth(min(t, THM - 0.01)), depth(min(t, THM - 0.01) - 1 / 60)
        self.field(ink, 0, d, R, lerp(1, 0.6, ease(t, PICK, 0.8)), 1, abs(d - d0) / d)
        ln, ar = target(t)
        none = ease(t, ZERO + 3.75, 0.25)
        self.solutions(ink, t, d, ease(t, PICK + 0.5, 0.4) * (1 - none))
        self.heart(ink)
        self.values(ink)
        w = cmath.exp(complex(max(ln, -300), ar))
        m = ease(t, PICK + 0.2, 0.4)
        x, y = self.at(w)
        for q in (0.0, 0.5):
            b = (t / 1.4 + q) % 1
            ink.c.drawCircle(x, y, 17 + 40 * b, A.pen(WHITE, 3, 0.8 * (1 - b) * m))
        self.mark(ink, x, y, colour(w), 17, m)
        ink.tex(r"w" if none < 0.5 else r"w=0", VX + VR + 40, VY, 84, AMB, m, align=0)
        ink.tex(r"e^{1/z}=w", MID, 190, 104, WHITE, (1 - ease(t, PICK + 4.4, 0.4)) * m, tint={"w": AMB, "z": WHITE})
        ink.tex(r"z=\frac{1}{\ln w+2\pi i k}", MID, 190, 96, WHITE, ease(t, PICK + 4.7, 0.4) * (1 - ease(t, ZERO, 0.4)), tint={"w": AMB, "k": ICE})
        ink.tex(r"e^{1/z}=0", MID, 190, 104, WHITE, ease(t, ZERO + 0.3, 0.4) * gone, tint={"0": AMB})
        self.say(ink, "Pick any value.", t, PICK + 0.2, PICK + 2.2)
        self.say(ink, "It is hit infinitely often.", t, PICK + 2.5, PICK + 5.0)
        self.say(ink, "Zoom in. Still infinitely often.", t, PICK + 5.3, ZERO - 0.1)
        self.say(ink, "Every value except one.", t, ZERO + 0.3, ZERO + 3.6)
        self.say(ink, "No solution.", t, ZERO + 3.9, THM + 0.1, col=AMB)

    def theorem(self, ink, t):
        a, clear = ease(t, THM, 0.9), ease(t, END - 1.3, 1.1)
        d, d0 = depth(t), depth(t - 1 / 60)
        self.field(ink, 0, d, lerp(R, FULL, a), lerp(lerp(0.6, 0.5, a), 1, clear), ease(t, THM, 0.5), abs(d - d0) / d)
        self.heart(ink)
        k, words, title = a * (1 - clear), 1 - ease(t, END - 1.5, 0.5), ease(t, END - 0.9, 0.6)
        ink.c.drawRect(skia.Rect.MakeWH(W, H), A.fill(BG, 0.15 * k))
        for i, (s, y, size, col) in enumerate((("Picard's great theorem", 330, 88, AMB), ("Near an essential singularity,", 490, 68, WHITE),
                                               ("a function takes every", 580, 68, WHITE), ("complex value infinitely often,", 670, 68, WHITE),
                                               ("with at most one exception.", 1010, 68, WHITE))):
            q = ease(t, THM + 0.6 + 0.65 * i, 0.6) * words
            if q > 0.01:
                f = A.serif(size)
                ink.c.drawString(s, MID - f.measureText(s) / 2, y + size * 0.33, f, A.pen(BG, 16, 0.75 * q))
                ink.text(s, MID, y, size, col, q)
        self.shade(ink, clear)
        ink.tex(r"f(z)=e^{1/z}", MID, 210, 120, WHITE, title, tint={"z": AMB})
        ink.text("Zoom in on one point.", MID, 365, 70, WHITE, title)

    def thumbnail(self, out):
        self.now, ink = 0, A.Ink()
        ink.begin()
        self.field(ink, 0, 13, FULL, 1, 1, 0, 960)
        for y0, y1 in ((0, 620), (1920, 1330)):
            g = skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, y1)], [A.rgb(BG, 0.95), A.rgb(BG, 0.85), A.rgb(BG, 0)], [0, 0.6, 1])
            ink.c.drawRect(skia.Rect.MakeLTRB(0, min(y0, y1), W, max(y0, y1)), skia.Paint(Shader=g))
        ink.c.drawCircle(CX, 960, 20, A.fill(BG))
        ink.c.drawCircle(CX, 960, 20, A.pen(WHITE, 8))
        ink.text("Every value.", MID, 230, 165, WHITE)
        ink.text("One point.", MID, 400, 165, AMB)
        ink.tex(r"e^{1/z}", MID, 1640, 260, WHITE, glow=0.3)
        ink.end()
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 95)


def check():
    rng = np.random.default_rng(0)
    worst = 0
    for _ in range(2000):
        w = complex(*rng.normal(0, 3, 2))
        k = int(rng.integers(-500, 500))
        z = 1 / (cmath.log(w) + 2j * PI * k)
        worst = max(worst, abs(cmath.exp(1 / z) - w) / abs(w))
        d = 1 / cmath.log(w).real
        worst = max(worst, abs(abs(z - d / 2) - abs(d) / 2) / max(1, abs(d)))
    print("solutions put back in, and distance from their circle: worst error %.1e" % worst)
    for L in (1, 0.1, 0.01, 0.001):
        k = np.arange(-10 ** 6, 10 ** 6 + 1)
        n = np.count_nonzero(np.abs(1 / (cmath.log(W0) + 2j * PI * k)) < L)
        print("window %-6g holds %d of the 2000001 solutions tried (%d are outside)" % (L, n, len(k) - n))
    out = np.zeros((1, 1, 4), np.uint8)                          # one pixel at z = 0.3 + 0.4i against colour()
    portrait(out, 0, 0.5 - 300, 0.5 + 400, 1000.0, 0.0, 1e6, 1.0, HUES, HUES.mean(0))
    c = colour(cmath.exp(1 / (0.3 + 0.4j)))
    print("a pixel of the portrait", out[0, 0, :3], "should be", [(c >> s) & 255 for s in (16, 8, 0)])
    print("smallest |e^(1/z)| on |z| = 0.01: %.1e, small but never 0" % math.exp(-100))


if __name__ == "__main__":
    check() if "--check" in sys.argv else Film.main()
