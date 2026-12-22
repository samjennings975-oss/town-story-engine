"""What is half factorial? A 38 second, 1080x1920, 60 fps maths Short in the serious style: no narrator and no people.

    .venv/bin/python tools/half_factorial.py out.mp4             (all the other options: see tools/short_kit.py)
    .venv/bin/python tools/half_factorial.py --check             adds the maths up numerically

The story, all of it calculated:
    0! 1! 2! 3! are dots; many curves pass through them, so what is the height at 1/2?
    Euler    x! = integral 0..inf of t^x e^-t dt. The area is 6, 2, 1 at x = 3, 2, 1 and 0.886 at 1/2
    t = s^2, then by parts:  (1/2)! = integral 0..inf of e^(-s^2) ds, which is half of the bell curve
    area x area = the volume under exp(-(x^2 + y^2)), the bell spun round. It equals a cylinder of radius 1, height 1: pi
    so (2 (1/2)!)^2 = pi, and (1/2)! = sqrt(pi) / 2 = 0.886227
The bell turns into the cylinder through exp(-r^(2p)) / (1/p)!, whose volume is pi for every p.
Sources: Euler's letters to Goldbach, 1729-30 (P. Davis, "Leonhard Euler's Integral", Amer. Math. Monthly 66, 1959);
the squared bell curve is Poisson's method (Wikipedia, "Gaussian integral").
"""
import math
import os
import sys

import numpy as np
import skia
from scipy.special import gamma

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import piston_function as A  # noqa: E402
import short_kit as K  # noqa: E402
from piston_function import AMB, BG, GREY, ICE, MID, PI, ROSE, WHITE, ease, lerp  # noqa: E402

HALF = r"\left(\frac{1}{2}\right)!"
ANSWER = math.sqrt(PI) / 2
# where a graph sits: x and y of its origin, then pixels per unit across and up
WIDE, LOW, ZOOM = (170, 1370, 245, 112), (170, 1430, 245, 66), (215, 1390, 620, 500)
AT_X = [(9.4, 3), (10.5, 3), (11.4, 2), (12.0, 2), (12.9, 1), (13.5, 1), (14.5, 0.5)]   # Euler's x, over the "curve" scene


def fact(x):
    return gamma(np.asarray(x, float) + 1)


def wild(x, k, t):
    """One of many curves that also pass through every dot."""
    return fact(x) * (1 + 0.34 * math.sin(1.7 * t + 1.9 * k) * np.sin(PI * x) + 0.16 * math.cos(1.3 * t + 2.3 * k) * np.sin(2 * PI * x))


def between(a, b, k):
    return tuple(lerp(p, q, k) for p, q in zip(a, b))


class Film(K.Serious):
    # (scene, "", seconds): nothing is said, so each "line" is only a length of time
    PLAN = [("hook", 3.2), ("curve", 17.0), ("bell", 5.2), ("solid", 7.0), ("answer", 6.2)]
    SCRIPT = [(n, "", 0) for n, _ in PLAN]
    SCENES = [(n, 0, n) for n, _ in PLAN]
    START = 0.0
    MASTER = "loudnorm=I=-20:TP=-2,afade=t=out:st=36.8:d=1.8"

    def __init__(self):
        super().__init__()
        self.clips = {}                                           # silence, nothing to mix in

    def speak(self):
        self.tails = {n: 0 for n, _ in self.PLAN}
        return {n: np.zeros(int(d * K.V.SR), np.float32) for n, d in self.PLAN}, {n: [] for n, _ in self.PLAN}

    def sounds(self, m):
        m.pops(["curve+0.3", "curve+1.1", "curve+2.0", "curve+3.3"], 0.13)
        for t, hz in ((9.5, 523.3), (11.4, 392), (12.9, 329.6), (14.5, 440)):
            m.add("curve+%s" % t, m.tone(hz, 2.2, 2.2), 0.13)
        for when in ("curve+8.5", "bell+0.8", "bell+2.4", "solid+0.2", "solid+3.4"):
            m.whoosh(when, 0.07)
        for k, hz in enumerate((220, 329.6, 440, 554.4, 659.3)):
            m.add(m.film.when("answer+1.9") + 0.07 * k, m.tone(hz, 3.5, 1.3), 0.1)

    # ------------------------------------------------------------ pieces
    def axes(self, ink, v, a=1.0, half=0.0):
        ox, oy, ux, uy = v
        ink.line([(ox - 50, oy), (min(1010, ox + 3.3 * ux), oy)], GREY, 2.5, 0.8 * a, 0)
        ink.line([(ox, oy + 20), (ox, max(oy - 6.3 * uy, oy - 740))], GREY, 2.5, 0.8 * a, 0)
        for n in range(4):
            if ox + n * ux < 1000:
                ink.text(str(n), ox + n * ux, oy + 48, 46, GREY, a)
        if half > 0:
            ink.tex(r"\frac{1}{2}", ox + ux / 2, oy + 62, 62, AMB, a * half)

    def plot(self, ink, v, x, y, col, w, a=1.0, glow=0.9):
        ox, oy, ux, uy = v
        p = np.stack([ox + x * ux, oy - y * uy], -1)
        ink.line(p[(p[:, 0] < 1015) & (p[:, 1] > oy - 740)], col, w, a, glow)

    def dots(self, ink, v, size=lambda n: 1.0, a=1.0):
        ox, oy, ux, uy = v
        for n in range(4):
            if ox + n * ux < 1015 and size(n) > 0:
                ink.dot(ox + n * ux, oy - float(fact(n)) * uy, 13 * size(n), WHITE, a)

    def crowd(self, ink, v, t, a, calm=0.0):
        x = np.linspace(0, 3.05, 260)
        for k in range(7):
            y = wild(x, k, t) * (1 - calm) + fact(x) * calm
            self.plot(ink, v, x, y, ICE if k % 2 else ROSE, 3, a * 0.6, 0.35)

    def area(self, ink, pts, base, a=1.0, col=ICE):
        p = np.asarray(pts)
        ink.c.drawPath(A.poly(np.concatenate([[(p[0, 0], base)], p, [(p[-1, 0], base)]]), True), A.fill(col, 0.26 * a))
        ink.line(p, col, 5.5, a, 0.9)

    # ------------------------------------------------------------ scenes
    def hook(self, ink, u, t):
        self.axes(ink, ZOOM, 0.9, 1)
        self.crowd(ink, ZOOM, t * 1.5 + 0.6, 1)
        self.dots(ink, ZOOM)
        ox, oy, ux, uy = ZOOM
        ink.line([(ox + ux / 2, oy), (ox + ux / 2, oy - 720)], AMB, 3, 0.8, 0.5, (4, 16))
        ink.tex(HALF + r"\,=", MID - 80, 440, 190, WHITE, glow=0.3)
        ink.tex(r"?", MID + 290, 440, 210 + 16 * math.sin(t * 5), AMB, glow=0.6)

    def curve(self, ink, u, t):
        move = ease(t, 8.3, 1.1)
        v = between(WIDE, LOW, move)
        ox, oy, ux, uy = v
        born = {1: 0.3, 2: 1.1, 3: 2.0, 0: 3.3}
        ask = ease(t, 4.9, 0.6)
        # whole numbers: a stack of blocks for each
        for n, b in born.items():
            k, a, f = ease(t, b, 0.7), 1 - ease(t, 4.9, 0.6), int(round(float(fact(n))))
            x, h = ox + n * ux, f * uy * k
            if a > 0.01 and k > 0:
                ink.c.drawRect(skia.Rect.MakeLTRB(x - 42, oy - h, x + 42, oy), A.fill(ICE, 0.2 * a))
                for q in range(1, f + 1):
                    if q * uy <= h + 1:
                        ink.line([(x - 42, oy - q * uy), (x + 42, oy - q * uy)], ICE, 2.5, 0.75 * a, 0.3)
        self.axes(ink, v, 1, ask)
        lines = {0: r"0!=1", 1: r"1!=1", 2: r"2!=2\times 1=2", 3: r"3!=3\times 2\times 1=6"}
        for n, s in lines.items():
            ink.tex(s, 215, 270 + 105 * n, 74, WHITE, 1 - ease(t, 4.8, 0.5), ease(t, born[n], 0.8), align=0)
        # in between: many curves
        crowd = ease(t, 5.2, 0.9) * (1 - ease(t, 9.0, 0.7))
        self.crowd(ink, v, t, crowd, ease(t, 8.4, 1.0))
        if ask:
            ink.line([(ox + ux / 2, oy), (ox + ux / 2, oy - (6.2 * uy) * ask)], AMB, 3, 0.8 * ask, 0.5, (4, 16))
        k = ask * (1 - ease(t, 8.1, 0.5))
        ink.text("Many curves fit the dots.", MID, 330, 72, WHITE, k)
        ink.text("Which one is right?", MID, 435, 72, AMB, k * ease(t, 6.3, 0.6))
        # Euler's area
        e = ease(t, 8.7, 0.7)
        if e > 0:
            x = float(np.interp(t, [p[0] for p in AT_X], [p[1] for p in AT_X]))
            for (a, p), (b, q) in zip(AT_X, AT_X[1:]):
                if a <= t < b:
                    x = lerp(p, q, ease(t, a, b - a))
            ink.tex(r"x!=\int_0^\infty t^x e^{-t}\,dt", MID, 275, 108, WHITE, 1, ease(t, 8.7, 1.4), tint={"x": AMB})
            bx, by, sx, sy = 120, 850, 92, 285
            s = np.linspace(0, 9.6 * ease(t, 9.0, 0.9) + 1e-3, 400) + 1e-9
            ink.line([(bx - 20, by), (1020, by)], GREY, 2.5, 0.8 * e, 0)
            self.area(ink, np.stack([bx + s * sx, by - sy * s ** x * np.exp(-s)], -1), by, e)
            r = ease(t, 9.4, 0.5)
            ink.tex(r"x=%s" % (("%.2f" % x) if abs(x - round(x)) > 1e-3 and x != 0.5 else "%g" % x), 625, 450, 68, AMB, r, align=0, tint={"x": AMB})
            big = float(fact(x))
            near = abs(big - round(big)) < 1e-3
            ink.text("area = " + ("%d" % round(big) if near else "%.3f" % big), 625, 545, 68, ICE, r, align=0)
            # the area is the height of the curve
            q = np.linspace(x, 3, 200)
            self.plot(ink, v, q, fact(q), ICE, 6, r)
            px, py = ox + x * ux, oy - big * uy
            ink.line([(px, oy), (px, py)], ICE, 7, 0.9 * r, 0.7)
        self.dots(ink, v, lambda n: ease(t, born[n] + 0.4, 0.4))
        if e > 0:
            ink.dot(px, py, 17, AMB, r)
            ink.tex(HALF, ox + ux / 2 + 25, oy - 4.1 * uy, 76, AMB, ease(t, 14.7, 0.6), align=0.0)
            ink.text("= 0.886...", ox + ux / 2 + 185, oy - 4.1 * uy, 62, AMB, ease(t, 14.9, 0.6), align=0)

    def bell(self, ink, u, t):
        k, wide, flat = ease(t, 0.8, 1.2), ease(t, 2.4, 1.1), ease(t, 4.2, 0.9)
        ox, by = lerp(120, MID, wide), 1010
        sx, sy = lerp(150, 235, flat), lerp(430, 235, flat)
        end = lerp(lerp(6, 3, ease(t, 1.5, 0.6)), 2.2, flat)
        s = np.linspace(0, end, 400) + 1e-9
        y = lerp(np.sqrt(s) * np.exp(-s), np.exp(-s * s), k)      # the area stays the same all the way
        ink.line([(60, by), (1020, by)], GREY, 2.5, 0.8 * (1 - flat), 0)
        self.area(ink, np.stack([ox + s * sx, by - y * sy], -1), by)
        if wide > 0:
            self.area(ink, np.stack([ox - s[::-1] * sx * wide, by - y[::-1] * sy], -1), by, wide)
        half = r"\left(\frac{1}{2}\right)!=\int_0^\infty "
        ink.tex(half + r"\sqrt{t}\,e^{-t}\,dt", MID, 340, 104, WHITE, 1 - ease(t, 0.8, 0.5))
        ink.tex(half + r"e^{-s^2}\,ds", MID, 340, 104, WHITE, ease(t, 1.2, 0.5) * (1 - ease(t, 2.3, 0.4)))
        ink.tex(r"2\left(\frac{1}{2}\right)!=\int_{-\infty}^{\infty} e^{-s^2}\,ds", MID, 340, 100, WHITE, ease(t, 2.7, 0.5))
        ink.text("same area, new shape", MID, 1130, 62, GREY, ease(t, 0.7, 0.5) * (1 - ease(t, 2.3, 0.4)))
        ink.text("the whole bell curve", MID, 1130, 62, GREY, ease(t, 2.7, 0.5) * (1 - flat))

    def solid(self, ink, u, t):
        up, m = ease(t, 0.1, 1.8), ease(t, 3.4, 1.6)
        p = 14 ** m
        cam = A.Cam(0.4 + 0.22 * t, lerp(0.02, 0.5, up), 235, cy=lerp(1010, 960, up), R=2.2, dist=5)
        A.surface(ink, lambda r: np.exp(-np.minimum(r ** (2 * p), 50)) / gamma(1 + 1 / p), 2.2, cam,
                  lambda z, r: A.arr(0x35507E) * (1 - np.clip(z, 0, 1)[:, None]) + A.arr(ICE) * np.clip(z, 0, 1)[:, None], rings=22, lw=2.6)
        e = ease(t, 0.7, 0.9) * (1 - ease(t, 3.2, 0.4))
        ink.text("spin the bell", MID, 330, 72, WHITE, ease(t, 0.1, 0.5) * (1 - ease(t, 3.2, 0.4)))
        ink.tex(r"(\mathrm{bell\ area})^2=\mathrm{volume}", MID, 465, 92, WHITE, e)
        k = ease(t, 4.7, 0.5)
        ink.text("same volume as a cylinder", MID, 330, 72, WHITE, ease(t, 3.5, 0.5))
        if k > 0:
            th = cam.r[:2]                                        # the radius lies across the view
            c0, c1 = cam(np.array([[0, 0, 1.0], [th[0], th[1], 1.0]]))[0]
            d0, d1 = cam(np.array([[-1.12 * th[0], -1.12 * th[1], 0], [-1.12 * th[0], -1.12 * th[1], 1.0]]))[0]
            ink.line([c0, c1], AMB, 6, k, 0.8)
            ink.line([d0, d1], AMB, 6, k, 0.8)
            ink.dot(*c0, 8, AMB, k)
            ink.c.drawCircle((c0[0] + c1[0]) / 2, c0[1] - 38, 30, A.fill(BG, 0.7 * k))
            ink.text("1", (c0[0] + c1[0]) / 2, c0[1] - 38, 60, AMB, k)
            ink.text("1", d0[0] - 34, (d0[1] + d1[1]) / 2, 60, AMB, k)
        ink.tex(r"\pi\times 1^2\times 1=\pi", MID, 475, 104, AMB, 1, ease(t, 5.0, 0.8), glow=0.3)

    def answer(self, ink, u, t):
        gone = 1 - ease(t, 1.5, 0.45)
        ink.tex(r"\left(2\left(\frac{1}{2}\right)!\right)^2=\pi", MID, 430, 130, WHITE, gone, 1, tint={r"\pi": AMB})
        ink.tex(HALF + r"\,=\,\frac{\sqrt{\pi}}{2}", MID, 430, 178, WHITE, 1, ease(t, 1.8, 1.0), tint={r"\pi": AMB}, glow=0.35)
        v = between(LOW, ZOOM, ease(t, 0.1, 1.9))
        ox, oy, ux, uy = v
        self.axes(ink, v, 1, 1)
        x = np.linspace(0, 3, 500)
        self.plot(ink, v, x, fact(x), ICE, 6)
        px, py = ox + ux / 2, oy - ANSWER * uy
        ink.line([(px, oy), (px, py)], AMB, 5, 0.9, 0.7)
        self.dots(ink, v)
        ring = (t - 2.0) % 1.6 / 1.6
        if t > 2.0:
            ink.c.drawCircle(px, py, 17 + 55 * ring, A.pen(AMB, 3, 0.8 * (1 - ring)))
        ink.dot(px, py, 18, AMB)
        ink.text("0.886227...", px + 28, (py + oy) / 2, 66, AMB, ease(t, 2.3, 0.6), align=0)

    def thumbnail(self, out):
        self.now, ink = 0, A.Ink()
        ink.begin()
        v = (190, 1500, 700, 560)
        self.axes(ink, v, 1, 0)
        x = np.linspace(0, 1.17, 300)
        self.plot(ink, v, x, fact(x), ICE, 13)
        self.dots(ink, v, lambda n: 2.0)
        px, py = 190 + 350, 1500 - ANSWER * 560
        ink.line([(px, 1500), (px, py)], AMB, 10, 1, 0.9)
        ink.dot(px, py, 34, AMB)
        ink.tex(r"\frac{1}{2}", px, 1600, 120, AMB)
        ink.tex(HALF + r"\,=", MID - 90, 560, 270, WHITE, glow=0.35)
        ink.tex("?", MID + 390, 560, 330, AMB, glow=0.7)
        ink.end()
        f = A.serif(118)
        s = "Half factorial"
        ink.c.drawString(s, MID - f.measureText(s) / 2, 290, f, A.fill(WHITE))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 95)


def check():
    from scipy.integrate import quad
    for x in (3, 2, 1, 0.5):
        print("x = %-4g area %.6f, x! %.6f" % (x, quad(lambda s: s ** x * math.exp(-s), 0, 60)[0], fact(x)))
    print("half the bell %.6f, sqrt(pi)/2 %.6f" % (quad(lambda s: math.exp(-s * s), 0, 30)[0], ANSWER))
    for p in (1, 2, 5, 14):
        print("p = %-3g volume / pi %.6f" % (p, quad(lambda r: 2 * r * math.exp(-min(r ** (2 * p), 700)) / gamma(1 + 1 / p), 0, 8, points=[1])[0]))


if __name__ == "__main__":
    check() if "--check" in sys.argv else Film.main()
