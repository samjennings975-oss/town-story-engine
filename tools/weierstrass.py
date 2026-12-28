"""The Weierstrass function, a line with no smooth point: a 40 s serious maths Short with no narrator and no people.

    .venv/bin/python tools/weierstrass.py out.mp4             the whole video
    .venv/bin/python tools/weierstrass.py --sheet sheet.jpg   one small picture for every 1.2 seconds
    .venv/bin/python tools/weierstrass.py --thumbnail out.jpg
    .venv/bin/python tools/weierstrass.py --check             tests the maths with exact fractions and 60 digits

Everything drawn is calculated:
    the curve     W(x) = sum of (1/2)^n cos(3^n pi x), n = 0, 1, 2, ...      so a = 1/2, b = 3
    unbroken      the heights add up to at most 1 + 1/2 + 1/4 + ... = 2, so the sum is continuous
    no slope      ab = 1.5. Weierstrass (18 July 1872, Berlin Academy) needed b odd and ab > 1 + 3 pi/2; Hardy (1916) proved that
                  ab >= 1 is enough for no finite slope at any point
    slope scene   at x = 1/2 the slope q(h) of the line to the point h away obeys q(h) = -pi (about) - 1.5 q(3h): three times closer
                  means it flips and gets steeper
    the zoom      into the same x = 1/2. 9/2 is 1/2 plus whole turns, so every 9 times wider and 4 times taller the picture comes back.
                  The first frame and the last are the same place in that cycle, so the Short loops. A step is 3 wide and 2 tall.
Sources: Hardy, "Weierstrass's non-differentiable function", Trans. AMS 17 (1916); Wikipedia "Weierstrass function".
"""
import os
import sys
from fractions import Fraction

import numpy as np
import skia
from PIL import Image

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import short_kit as K
from piston_function import AMB, BG, GREY, ICE, MID, ROSE, WHITE, Ink, ease, fill, lerp, pen, poly, rgb, serif, window

SUM = r"W(x)=\sum_{n=0}^{\infty}\frac{1}{2^n}\,\cos(3^n\pi x)"
HALF = Fraction(1, 2)
CY, WIDE, TALL = 850, 540, 185                                    # middle of the picture; pixels for one unit of x and of W at the start
LEVEL, PACE = 14, 1.45                                            # how many times 3 the zoom ends at (even: see above), and steps a second
TERMS = 34
X = np.arange(-6, K.V.W + 6.1, 0.5) - MID                         # where the curve is worked out: every half pixel


def curve(at, level, x=X, weights=None):
    """Height in pixels above the middle, for pixels x from the middle, zoomed in 3^level wide and 2^level tall round the point at."""
    y = np.zeros(len(x))
    for n in range(TERMS):
        wave = 2 * WIDE * 3.0 ** (level - n)                      # pixels in one wave; too fine to see fades out
        w = ease(wave, 2.5, 6.5) * (1 if weights is None else weights[n] if n < len(weights) else 0)
        if w > 0:
            p = np.pi * float(at * 3 ** n % 2)
            y += w * 2.0 ** (level - n) * (np.cos(p + 2 * np.pi * x / wave) - np.cos(p))
    return y * TALL


def slope(h, at=HALF):
    """The slope of the straight line from the point at to the point h further on."""
    return sum(0.5 ** n * (np.cos(np.pi * (float(at * 3 ** n % 2) + 3.0 ** n * h)) - np.cos(np.pi * float(at * 3 ** n % 2))) for n in range(50)) / h


def smooth(x):
    return np.sin(1.5 * x + 0.5) + 0.35 * np.sin(3.4 * x)


class Film(K.Serious):
    # no narrator: each part is only a name and how many seconds it lasts
    SCRIPT = [("hook", "", 4.4), ("normal", "", 6.2), ("build", "", 10.1), ("slope", "", 7.4), ("zoom", "", 11.6)]
    SCENES = [(q[0], 0, q[0]) for q in SCRIPT]
    START, MASTER, CRF, RATE = 0.0, "loudnorm=I=-19:TP=-2", 19, 18
    ADDS = [2.4, 4.0, 5.1, 5.9, 6.5, 7.0, 7.4]                    # when wave 2, 3, ... joins, in the build scene
    HOPS = [1.3 + 0.95 * k for k in range(6)]                     # when the second point jumps three times closer

    def speak(self):
        self.tails = {q[0]: 0 for q in self.lines}
        return {q[0]: np.zeros(0) for q in self.lines}, {q[0]: [] for q in self.lines}

    def __init__(self):
        super().__init__()
        self.clips = {}

    # ------------------------------------------------------------ drawing
    def plot(self, ink, y, cy=CY, col=ICE, a=1.0, w=3.2, glow=0.5, under=0.30, x=X):
        """A curve with a soft light under it."""
        pts = np.stack([MID + x, cy - y], -1)
        if under > 0:
            p = poly(np.concatenate([pts, [(pts[-1, 0], 1400), (pts[0, 0], 1400)]]), True)
            top = max(300, float(pts[:, 1].min()))
            ink.c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
                [skia.Point(0, top), skia.Point(0, 1390)], [rgb(col, under * a), rgb(col, 0)])))
        ink.line(pts, col, w, a, glow)

    def grid(self, ink, level, step, tall, cy=CY, a=1.0):
        """Lines that spread out as we zoom, with new ones in between, so the zoom can be felt."""
        for m in range(int(level) - 1, int(level) + 3):
            s = 3.0 ** (level - m)
            k = a * 0.45 * ease(s, 0.25, 1.0) * (1 - 0.4 * ease(s, 3, 6))
            for size, turn, base in ((WIDE * s, 0, step), (TALL * tall ** (level - m), 1, tall)):
                if k < 0.01 or size < 30:
                    continue
                n = int(1000 / size) + 1
                for j in range(-n, n + 1):
                    if j % base == 0 and s < 3 and j:             # already drawn by the coarser lines
                        continue
                    d = j * size
                    if turn and abs(d) < 520:
                        ink.c.drawLine(0, cy + d, 1080, cy + d, pen(GREY, 1.6, k * (1 - abs(d) / 520)))
                    elif not turn and abs(d) < 545:
                        ink.c.drawLine(MID + d, cy - 520, MID + d, cy + 520, skia.Paint(AntiAlias=True, StrokeWidth=1.6, Style=skia.Paint.kStroke_Style,
                                       Shader=skia.GradientShader.MakeLinear([skia.Point(0, cy - 520), skia.Point(0, cy + 520)],
                                                                             [rgb(GREY, 0), rgb(GREY, k), rgb(GREY, 0)])))

    def say(self, ink, s, a, y=290, size=72, col=WHITE):
        ink.text(s, MID, y, min(size, 960 / max(1, serif(size).measureText(s)) * size), col, a)

    def zoomed(self, ink, level, dot=1.0):
        self.grid(ink, level, 3, 2)
        self.plot(ink, curve(HALF, level))
        ink.dot(MID, CY, 9, AMB, dot, 1.2)

    def opening(self, ink, a):
        self.say(ink, "However far you zoom in,", a)
        self.say(ink, "this line is never smooth.", a, 380)

    # ------------------------------------------------------------ the scenes
    def hook(self, ink, u, t):
        self.zoomed(ink, LEVEL + PACE * t)
        self.opening(ink, 1)

    def normal(self, ink, u, t):
        z = 6.6 * ease(t, 0.9, 3.0)
        self.grid(ink, z, 3, 3)
        k, x0 = 230 * 3 ** z, 0.45
        y = (smooth(x0 + X / k) - smooth(x0)) * k
        self.plot(ink, y)
        q = (smooth(x0 + 1e-5) - smooth(x0 - 1e-5)) / 2e-5
        s = ease(t, 3.9, 0.8) * 440
        c = 1 / np.hypot(1, q)
        ink.line([(MID - s * c, CY + s * c * q), (MID + s * c, CY - s * c * q)], AMB, 6, 1, 0.9)
        ink.dot(MID, CY, 11, AMB, ease(t, 0.2, 0.4), 1.2)
        self.say(ink, "Zoom in on a normal curve", window(t, 0.35, 30))
        self.say(ink, "and it turns into a straight line.", ease(t, 2.2, 0.5), 380)
        ink.text("{:,.0f}×".format(3 ** z), MID, 1475, 84, AMB, ease(t, 0.8, 0.4) * (1 - ease(t, 3.7, 0.4)))
        self.say(ink, "That line is its slope.", ease(t, 4.2, 0.5), 1475, 72, AMB)

    def build(self, ink, u, t):
        joined = [ease(t, a, 0.55) for a in self.ADDS]
        rest = ease(t, 7.7, 0.9)                                  # all the others at once
        w = [ease(t, -0.2, 0.3)] + joined + [rest] * (TERMS - 8)
        self.grid(ink, 0, 3, 2, a=1)
        self.plot(ink, curve(HALF, 0, weights=w))
        for n, a in enumerate(self.ADDS[:4], 1):                  # the next wave comes up from below and joins in
            wait = 0.9 if n < 3 else 0.6
            show = ease(t, a - wait, 0.35) * (1 - ease(t, a + 0.2, 0.4))
            if show > 0.01:
                y = 0.5 ** n * TALL * np.cos(3 ** n * np.pi * (0.5 + X / WIDE))
                self.plot(ink, y, lerp(1330, CY, ease(t, a - 0.1, 0.6)), AMB, show, 3.2, 0.6, 0)
        self.say(ink, "Start with one wave.", window(t, 0.2, 1.5))
        self.say(ink, "Add one 3× faster, half as tall.", window(t, 1.7, 3.2))
        self.say(ink, "And again.", window(t, 3.4, 4.5))
        self.say(ink, "And again.", window(t, 4.7, 6.6))
        self.say(ink, "Forever.", ease(t, 7.2, 0.5))
        ink.tex(SUM, MID, 1510, 84, WHITE, ease(t, 7.7, 0.3), ease(t, 7.7, 1.2), glow=0.2)

    def gap(self, t):
        """How many times three closer the second point is."""
        return sum(ease(t, a, 0.6) for a in self.HOPS)

    def slope(self, ink, u, t):
        g = self.gap(t)
        z = 0.82 * g
        self.grid(ink, z, 3, 2)
        self.plot(ink, curve(HALF, z), a=0.75)
        h = 0.5 * 3.0 ** -g
        q = slope(h)
        px, py = h * WIDE * 3 ** z, q * h * TALL * 2 ** z
        a = ease(t, 0.3, 0.5)
        d = 470 / np.hypot(px, py)
        ink.line([(MID - px * d, CY + py * d), (MID + px * d, CY - py * d)], AMB, 5, a, 0.8)
        ink.dot(MID, CY, 11, AMB, 1, 1.2)
        ink.dot(MID + px, CY - py, 11, WHITE, a, 1.0)
        self.say(ink, "So what is the slope here?", window(t, 0.3, 1.9))
        self.say(ink, "Get closer, and it flips.", window(t, 2.4, 4.4))
        self.say(ink, "Steeper every time.", window(t, 4.9, 30))
        ink.text("slope", MID, 1430, 46, GREY, a)
        ink.text(("+" if q > 0 else "−") + "%.1f" % abs(q), MID, 1515, 96, AMB if q > 0 else ROSE, a)

    def level(self, t):
        """The zoom starts gently, then runs at a steady pace and ends exactly on LEVEL."""
        end, soft = self.SCRIPT[-1][2], 1.2
        go = end - LEVEL / PACE - soft / 2
        s = t - go
        return 0.0 if s < 0 else PACE * s * s / (2 * soft) if s < soft else PACE * (s - soft / 2)

    def zoom(self, ink, u, t):
        z, end = self.level(t), self.SCRIPT[-1][2]
        self.zoomed(ink, z)
        bye = 1 - ease(t, end - 1.1, 0.45)
        self.say(ink, "Zoom in on this one.", window(t, 0.2, 2.4))
        self.say(ink, "Still jagged.", window(t, 2.7, 4.9))
        self.say(ink, "One unbroken line,", ease(t, 5.3, 0.5) * bye)
        self.say(ink, "with no slope anywhere.", ease(t, 6.5, 0.5) * bye, 380)
        ink.text("{:,.0f}×".format(3 ** z), MID, 1455, 84, AMB, ease(t, 0.9, 0.4) * bye)
        ink.text("Karl Weierstrass, 1872", MID, 1560, 50, GREY, ease(t, 7.4, 0.5) * bye)
        self.opening(ink, ease(t, end - 0.6, 0.5))

    # ------------------------------------------------------------ sound
    def bell(self, m, t, step, g=0.05):
        """A note that is always one higher than the last, yet never gets high: the zoom, as a sound."""
        scale = [0, 3, 5, 7, 10]
        semi = scale[step % 5]
        s = sum(np.exp(-((semi + 12 * o - 18) / 13) ** 2) * m.tone(110 * 2 ** ((semi + 12 * o) / 12), 1.4, 3.5, (1, 0.2, 0.05)) for o in range(4))
        m.add(t, s, g)

    def sounds(self, m):
        S = self.S
        for k in range(int(4.4 * PACE) + 1):
            self.bell(m, k / PACE, LEVEL + k, 0.06)
        end = self.dur
        for k in range(1, LEVEL + 1):
            self.bell(m, end - (LEVEL - k) / PACE - (0.05 if k == LEVEL else 0), k, 0.06)
        m.add(S["normal"] + 0.9, m.noise(3.0, 150, 900), 0.05)
        m.add(S["normal"] + 4.0, m.tone(440, 1.4, 3, (1, 0.3, 0.1)), 0.09)
        m.add(S["build"] + 0.1, m.tone(220, 1.6, 2.5, (1, 0.1)), 0.10)
        for k, a in enumerate(self.ADDS):
            m.add(S["build"] + a + 0.35, m.tone(220 * 2 ** ([3, 7, 12, 15, 19, 24, 27][k] / 12), 1.3, 3.5, (1, 0.3, 0.1)), 0.10)
        m.add(S["build"] + 7.3, m.noise(1.8, 300, 3500), 0.06)
        for k, a in enumerate(self.HOPS):                         # up, down, up, down, further apart each time
            semi = (3 + 2 * k) * (1 if slope(0.5 * 3.0 ** -(k + 1)) > 0 else -1)
            m.add(S["slope"] + a + 0.2, m.tone(330 * 2 ** (semi / 12), 0.9, 5, (1, 0.35, 0.12)), 0.11)

    # ------------------------------------------------------------ checks
    def sheet(self, out):
        ts = np.append(np.arange(0, self.dur, 1.2), self.dur - 1 / 60)
        page = Image.new("RGB", (9 * 270, -(-len(ts) // 9) * 480))
        for i, t in enumerate(ts):
            page.paste(Image.fromarray(self.picture(float(t))).resize((266, 473)), (i % 9 * 270, i // 9 * 480))
        page.save(out, quality=88)

    def thumbnail(self, out):
        ink = Ink()
        ink.begin()
        self.grid(ink, 0, 3, 2, cy=1000)
        self.plot(ink, curve(HALF, LEVEL + 0.35) * 1.15, cy=1000, w=5, glow=0.8)
        ink.dot(MID, 1000, 14, AMB, 1, 1.4)
        ink.end()
        for s, y, size, col in (("Never", 260, 220, WHITE), ("smooth", 450, 220, AMB)):
            f = serif(size)
            x = MID - f.measureText(s) / 2
            ink.c.drawString(s, x, y, f, pen(BG, 24, 0.8))
            ink.c.drawString(s, x, y, f, fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 93)


def check():
    from mpmath import cos, mp, mpf, pi
    mp.dps = 60
    w = lambda x: sum(mpf(1) / 2 ** n * cos(pi * mpf(3) ** n * x) for n in range(110))
    for k in range(7):
        h = mpf("0.5") / 3 ** k
        true = (w(mpf(1) / 2 + h) - w(mpf(1) / 2)) / h
        print("closer by 3^%d: slope %+9.3f, drawn %+9.3f" % (k, true, slope(float(h))))
        assert abs(true - slope(float(h))) < 1e-6 * abs(true) + 1e-6
    for level in (0, 7, 14):                                      # the drawn curve against the true one, in pixels
        x = np.arange(-500, 501, 125.0)
        true = [float((w(mpf(1) / 2 + mpf(float(v)) / WIDE / mpf(3) ** level) - w(mpf(1) / 2)) * 2 ** level * TALL) for v in x]
        print("level %2d: furthest from the true curve %.1f px" % (level, np.abs(curve(HALF, level, x) - true).max()))
    a, b = curve(HALF, LEVEL), curve(HALF, LEVEL + 2)
    print("one cycle deeper moves the picture by at most %.1f px" % np.abs(a - b).max())


if __name__ == "__main__":
    check() if "--check" in sys.argv else Film.main()
