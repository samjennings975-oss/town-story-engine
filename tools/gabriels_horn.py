"""Gabriel's Horn: a serious maths Short with no narrator and no people. The pictures and a few short words tell it.

How to run it: see tools/short_kit.py (there is no --voice step). Everything drawn is calculated:
    the horn        y = 1/x for x >= 1, spun round the x axis
    volume          pi * integral of 1/x^2 = pi (1 - 1/n) up to x = n, so exactly pi in all; the part beyond x = L holds pi / L
    surface area    2 pi * integral of (1/x) sqrt(1 + 1/x^4) = pi [asinh(x^2) - sqrt(1 + 1/x^4)], more than 2 pi ln(n), so no limit
    each 10 times   longer adds about 14.47 (2 pi ln 10) of area, but only a tenth of the volume added the time before
--check adds the integrals up numerically. Why it is not a contradiction: a coat of paint of one thickness would need endless
paint, but inside the horn the "coat" gets thinner for ever. Source: Torricelli, De solido hyperbolico acuto (1643).
"""
import math
import os
import sys

import numpy as np
import skia

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import short_kit as K
from piston_function import AMB, GREY, ICE, MID, PI, ROSE, W, WHITE, arr, ease, fill, lerp, poly, serif, window

FAR = 40.0                                                        # how far down the horn is drawn: thinner than the picture can show


def volume(n):
    return PI * (1 - 1 / n)


def area(n):
    f = lambda x: math.asinh(x * x) - math.sqrt(1 + x ** -4)
    return PI * (f(n) - f(1.0))


class Horn:
    """The horn seen from the side. o = middle of the mouth, p = pixels per unit, turn = which way the tail points (0 right,
    90 degrees down), el = how far we look into the mouth, spin = its own rotation."""

    def __init__(self, ink, o, p, turn=PI / 2, el=0.36, spin=0.0):
        self.ink, self.o, self.p, self.el, self.spin = ink, np.array(o, float), p, el, spin
        self.d = np.array([math.cos(turn), math.sin(turn)])
        self.n = np.array([-self.d[1], self.d[0]])

    def at(self, s, f, k=1.0):
        s, f = np.asarray(s, float)[..., None], np.asarray(f, float)[..., None]
        r = k / s
        return self.o + self.p * (((s - 1) * math.cos(self.el) + r * np.sin(f) * math.sin(self.el)) * self.d + r * np.cos(f) * self.n)

    def skin(self, s0, s1, f0, f1, col, a, glass=False, k=1.0):
        """One shaded piece of the surface between two lengths and two angles."""
        if a < 0.01 or s1 - s0 < 1e-4 or f1 - f0 < 1e-4:
            return
        ns, nf = 70, 33
        s, f = np.geomspace(s0, s1, ns), np.linspace(f0, f1, nf)
        P = self.at(s[:, None], f[None], k)
        side = np.abs(np.sin(f))
        if glass:
            al, c = 0.07 + 0.42 * (1 - side) ** 2, np.repeat(arr(col)[None], nf, 0)
        else:
            lit = np.clip(np.cos(f - 1.05), 0, 1) if f0 < PI - 1e-6 else 0.25 + 0 * f
            al = np.full(nf, 0.97)
            c = arr(col) * (0.26 + 0.70 * lit)[:, None] + 70 * (lit ** 14)[:, None]
        c = np.clip(c, 0, 255).astype(np.uint32)
        one = ((np.clip(al * a, 0, 1) * 255).astype(np.uint32) << 24) | (c[:, 0] << 16) | (c[:, 1] << 8) | c[:, 2]
        i, j = np.meshgrid(np.arange(ns - 1), np.arange(nf - 1), indexing="ij")
        q = (i * nf + j).ravel()
        idx = np.stack([q, q + 1, q + nf, q + 1, q + nf + 1, q + nf], -1).ravel()
        v = skia.Vertices(skia.Vertices.kTriangles_VertexMode, [skia.Point(x, y) for x, y in P.reshape(-1, 2).tolist()], None, np.tile(one, ns).tolist(), idx.tolist())
        self.ink.c.drawVertices(v, skia.Paint(AntiAlias=True), skia.BlendMode.kDst)

    def wires(self, front, a, lo=0.0, hi=2 * PI, col=ICE):
        """Rings, and lines along the horn that show it turning. lo..hi is the part already spun round."""
        w0, w1 = (0, PI) if front else (PI, 2 * PI)
        b = a * (0.62 if front else 0.24)
        full = hi - lo > 2 * PI - 1e-3
        x0, x1 = (w0, w1) if full else (max(w0, lo), min(w1, hi))
        if x1 > x0:
            f = np.linspace(x0, x1, 41)
            for s in 1.16 ** np.arange(1, 16):
                self.ink.line(self.at(np.full(41, s), f), col, 2, b * 0.8, 0.2)
        s = np.geomspace(1, FAR, 60)
        for i in range(12):
            f = (self.spin + i * PI / 6) % (2 * PI)
            if w0 <= f < w1 and (full or lo <= f <= hi or lo <= f + 2 * PI <= hi):
                self.ink.line(self.at(s, np.full(60, f)), col, 2, b * (0.35 + 0.65 * abs(math.sin(f))), 0.2)

    def draw(self, a=1.0, level=None, coat=None, a_coat=1.0):
        """level: full of paint from this far along. coat: painted on the outside this far along."""
        s, f = np.geomspace(1, FAR, 90), np.linspace(0, 2 * PI, 121)
        self.skin(1, FAR, PI, 2 * PI, ICE, a, True)
        self.wires(False, a)
        if level and level < FAR:
            self.skin(level, FAR, 0, PI, AMB, a, k=0.97)
            e = self.at(np.full(121, level), f, 0.97)
            self.ink.c.drawPath(poly(e, True), fill(0xFFD48C, a))
            self.ink.line(e, 0xFFF0CF, 2.5, a * 0.9, 0.5)
        if coat and coat > 1:
            self.skin(1, min(coat, FAR), 0, PI, ROSE, a * a_coat)
            if coat < FAR:
                self.ink.line(self.at(np.full(61, coat), f[:61]), WHITE, 4, a, 1)
        self.skin(1, FAR, 0, PI, ICE, a * (0.35 if coat else 1), True)
        self.wires(True, a * (0.45 if coat else 1))
        for g in (0, PI):
            self.ink.line(self.at(s, np.full(90, g)), ICE, 3.5, a, 0.7)
        self.ink.line(self.at(np.ones(121), f), ICE, 5, a, 1)


class Film(K.Serious):
    # when each part starts, in seconds
    S = {"hook": 0.0, "curve": 4.6, "spin": 7.0, "turn": 9.0, "fill": 11.0, "coat": 18.0, "blocks": 26.0, "end": 33.6}
    dur = 38.5
    SCENES = [("hook", 0, "hook"), ("curve", 0, "horn"), ("blocks", 0, "blocks"), ("end", 0, "end")]
    THUMB = ("hook+3.2", "Fill it? Easy.", "Paint it? Never.")
    MASTER = "loudnorm=I=-19:TP=-2"                               # there is no voice, so the music stays quiet

    def __init__(self):                                           # no narrator: the times above take the place of a recording
        self.name, self.work = "gabriels_horn", self.WORK
        self.lines, self.clips, self.words, self.chunks, self.said = [(k, "", 0, "") for k in self.S], {}, [], [], {}
        t = list(self.S.values()) + [self.dur]
        self.E = dict(zip(self.S, t[1:]))
        self.now, self.no_words = 0.0, False
        begin = [self.S[i] + d for i, d, _ in self.SCENES]
        self.cuts = list(zip(begin, begin[1:] + [self.dur], [s for _, _, s in self.SCENES]))

    def frame(self, t, words=True):
        self.no_words = not words
        return super().frame(t, words)

    def caption(self, *_):
        pass

    def say(self, ink, words, y, a=0.0, b=99.0, size=72, col=WHITE, x=MID):
        """Words that are there from a to b seconds into the video."""
        if not self.no_words:
            ink.text(words, x, y, size, col, window(self.now, a, b, 0.5))

    def thumbnail(self, out):
        when, top, bottom = self.THUMB
        ink = self.frame(self.when(when), False)
        for words, y, col in ((top, 235, AMB), (bottom, 405, ROSE)):      # both above the horn, where nothing is behind them
            f = serif(150 if words is top else 132)
            ink.c.drawString(words, MID - f.measureText(words) / 2, y, f, fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 95)

    # -------------------------------------------------------------- filled in two seconds, never painted
    def hook(self, ink, u, t):
        level = math.exp(lerp(math.log(4.6), math.log(1.07), ease(t, -0.3, 2.2)))
        coat = math.exp(5.0 * ease(t, 2.2, 3.4))
        Horn(ink, (MID, 640), 335, PI / 2 + 0.035 * math.sin(t * 1.3), 0.36 + 0.03 * math.sin(t), 0.55 * t).draw(level=level, coat=coat if t > 2.2 else None)
        self.say(ink, "You can fill this horn with paint.", 235, -1, 99, 66, AMB)
        self.say(ink, "But you can never paint it.", 335, 2.15, 99, 66, ROSE)

    # -------------------------------------------------------------- one curve, spun, stood up, filled, then painted
    def horn(self, ink, u, t):
        T, S = self.now, self.S
        spin, up = ease(T, S["spin"], 1.7), ease(T, S["turn"], 1.6)
        away = ease(T, S["coat"] + 2.2, 4.5)
        room = ease(T, S["coat"] - 0.2, 1.1)                      # makes space for the long equation
        o = (lerp(lerp(330, 320, up), 235, room), lerp(930, 700, up))
        p = lerp(lerp(lerp(270, 255, up), 185, room), 110, away)
        h = Horn(ink, o, p, PI / 2 * up, 0.36 * ease(T, S["spin"] - 0.2, 1.2), 0.5 * max(0, T - S["spin"] - 1.6))
        # the graph
        g = ease(T, S["curve"] - 0.2, 0.5) * (1 - ease(T, S["turn"] - 0.4, 0.6))
        x0, y0 = o[0] - p, o[1]
        ink.line([(x0 - 30, y0), (W, y0)], GREY, 2.5, 0.8 * g, 0)
        ink.line([(x0, y0 - 1.55 * p), (x0, y0 + 40)], GREY, 2.5, 0.8 * g, 0)
        ink.line([(o[0], y0 - p), (o[0], y0)], GREY, 2, 0.8 * g * (1 - spin), 0, (3, 12))
        ink.text("1", o[0], y0 + 46, 46, WHITE, g * (1 - ease(T, S["spin"] - 0.2, 0.3)))
        ink.tex("y=\\dfrac{1}{x}", 700, y0 - 300, 120, WHITE, g, ease(T, S["curve"] + 0.5, 1.0), tint={"x": AMB}, glow=0.3)
        if spin < 1:                                              # the curve sweeps round
            s = np.geomspace(1, FAR, 120)
            f1 = PI + 2 * PI * spin
            if spin > 0:
                for a, b, front in ((PI, min(f1, 2 * PI), False), (2 * PI, f1, True)):
                    if b > a:
                        h.skin(1, FAR, a, b, ICE, 1, True)
                        ring = np.linspace(a, b, 41)
                        for q in 1.16 ** np.arange(0, 16):
                            ink.line(h.at(np.full(41, q), ring), ICE, 5 if q == 1 else 2, 1 if q == 1 else 0.5 if front else 0.22, 0.3)
            ink.line(h.at(s, np.full(120, PI)), ICE, 3.5, 1 if spin > 0 else 0, 0.7)
            n = max(2, int(120 * ease(T, S["curve"] - 0.1, 1.7)))
            ink.line(h.at(s, np.full(120, f1))[:n], WHITE if spin > 0 else ICE, 6, 1, 1)
        else:
            level = coat = None
            if T > S["fill"]:
                level = math.exp(math.log(30) * (1 - ease(T, S["fill"] + 0.9, 3.6) + ease(T, S["coat"] - 0.5, 1.1)))
            k = self.reach(T)
            if T > S["coat"] + 0.6:                               # the paint has drained away: now the outside
                level, coat = None, 10 ** k
            h.draw(level=level, coat=coat)
            self.sums(ink, T, level or 1, k)
        self.say(ink, "Take one curve.", 235, S["curve"] + 0.1, S["spin"] - 0.2)
        self.say(ink, "Spin it.", 235, S["spin"] + 0.1, S["turn"] - 0.1)
        self.say(ink, "Gabriel's horn. It never ends.", 235, S["turn"] + 0.2, S["fill"] - 0.1)

    def reach(self, t):
        """How far the outside is painted, as a power of ten."""
        return 6.0 * max(0, (t - self.S["coat"] - 0.7) / 6.4) ** 1.6

    def sums(self, ink, T, level, k):
        S = self.S
        x = 765
        # inside
        a = window(T, S["fill"] + 0.2, S["coat"] - 0.3)
        self.say(ink, "How much paint fills it?", 235, S["fill"] + 0.1, S["coat"] - 0.3, 72, AMB)
        ink.tex(r"V=\pi\int_1^{\infty}\dfrac{dx}{x^{2}}", x, 1010, 86, WHITE, a, ease(T, S["fill"] + 0.5, 1.3), tint={"x": AMB})
        full = ease(T, S["fill"] + 4.7, 0.5)
        ink.text("%.3f" % (PI / level), x, 1230, 110, AMB, a * (1 - full))
        ink.tex(r"=\pi", x, 1230, lerp(120, 170, full), AMB, a * full, glow=0.6)
        # outside
        a = window(T, S["coat"] + 0.2, S["blocks"] + 1)
        self.say(ink, "How much paint covers it?", 235, S["coat"] + 0.1, 99, 72, ROSE)
        ink.tex(r"A=2\pi\int_1^{\infty}\dfrac{1}{x}\,\sqrt{1+\dfrac{1}{x^{4}}}\;dx", 700, 960, 58, WHITE, a, ease(T, S["coat"] + 0.5, 1.4), tint={"x": ROSE})
        ink.tex(r">\;2\pi\int_1^{\infty}\dfrac{dx}{x}", 700, 1120, 64, WHITE, a, ease(T, S["coat"] + 2.4, 1.2), tint={"x": ROSE})
        end = ease(T, S["coat"] + 6.0, 0.5)
        ink.text("%.1f" % area(10 ** k), 700, 1310, 110, ROSE, a * (1 - end))
        ink.tex(r"=\infty", 700, 1310, lerp(120, 170, end), ROSE, a * end, glow=0.6)

    # -------------------------------------------------------------- ten times longer, again and again
    def decades(self, t):
        """The horn's length as a power of ten: three slow steps, then faster and faster."""
        n = sum(ease(t, a, 0.7) for a in (0.3, 1.6, 2.8))
        return n + 9 * max(0, (t - 3.7) / 3.4) ** 2

    def blocks(self, ink, u, t):
        k, base = self.decades(t), 1330
        total = area(10 ** k)
        px = min(46.0, 800 / max(total, 1))
        if t > 5.9:
            px = max(px, 800 / area(10 ** self.decades(5.9)))      # stop zooming out: it leaves the top of the picture
        for x, col, val in ((330, AMB, volume), (750, ROSE, area)):
            for i in range(int(math.ceil(k))):
                lo, hi = val(10.0 ** i), val(10 ** min(k, i + 1))
                y0, y1 = base - lo * px, base - hi * px
                if y0 - y1 < 0.4:
                    continue
                gap = min(3, (y0 - y1) * 0.2)
                r = skia.Rect.MakeLTRB(x - 135, y1 + gap, x + 135, y0)
                ink.c.drawRect(r, fill(col, 0.34))
                ink.q.drawRect(r, fill(col, 0.10))
                ink.line([(r.left(), r.top()), (r.right(), r.top()), (r.right(), r.bottom()), (r.left(), r.bottom())], col, 3, 0.95, 0.4, close=True)
        ink.line([(150, base), (930, base)], GREY, 3, 0.9, 0)
        y = base - PI * px
        ink.line([(165, y), (495, y)], WHITE, 2.5, 0.9, 0.2, (3, 11))
        ink.tex(r"\pi", 128, y - 8, 64, AMB)
        ink.text("%.4f" % volume(10 ** k), 330, y - 60, 62, AMB)
        ink.text("%.1f" % total, 750, base - total * px - 52, 74, ROSE)
        ink.text("fills it", 330, base + 52, 56, AMB)
        ink.text("covers it", 750, base + 52, 56, ROSE)
        a = 1 - ease(t, 5.7, 0.4)
        S = self.S["blocks"]
        self.say(ink, "Make it 10 times longer.", 235, S + 0.1, S + 1.4)
        self.say(ink, "Again.", 235, S + 1.55, S + 2.6)
        self.say(ink, "And again.", 235, S + 2.75, S + 5.7)
        ink.text("length", MID - 20, base + 145, 46, GREY, 1, 1)
        ink.tex(r"10^{%d}" % round(k), MID + 5, base + 138, 62, WHITE, align=0)

    # -------------------------------------------------------------- full to the brim, and a question
    def end(self, ink, u, t):
        T = self.now
        Horn(ink, (MID, lerp(690, 640, ease(t, 0, 5))), lerp(300, 335, ease(t, 0, 5)), PI / 2 + 0.035 * math.sin(t * 1.3 - 6.4), 0.36 + 0.05 * math.sin(t), 0.55 * t).draw(level=1.07)
        S = self.S["end"]
        self.say(ink, "It is full of paint.", 235, S + 0.1, 99, 72, AMB)
        self.say(ink, "So isn't the inside painted?", 335, S + 1.7, 99, 72)

    # -------------------------------------------------------------- soft bells, one rising note for the filling, an endless one for the painting
    def sounds(self, m):
        S = self.S
        bell = lambda t, k, g=0.09: m.add(t, m.tone(220 * 2 ** (k / 12), 3.0, 1.6, (1, 0.32, 0.1, 0.05)), g)
        for t, k in ((0.0, 12), (2.2, 15), (S["curve"] + 0.5, 12), (S["spin"], 14), (S["turn"] + 0.3, 19), (S["fill"] + 0.2, 12), (S["fill"] + 4.7, 24), (S["fill"] + 4.95, 19),
                     (S["coat"] + 0.2, 12), (S["coat"] + 6.0, 15), (S["blocks"] + 0.4, 12), (S["blocks"] + 1.7, 14), (S["blocks"] + 2.9, 15), (S["end"] + 0.1, 12), (S["end"] + 1.7, 19)):
            bell(t, k)
        m.whoosh(S["spin"] + 0.2, 0.07)
        m.whoosh(S["turn"] + 0.4, 0.07)
        u = np.arange(int(3.8 * K.SR)) / K.SR
        m.add(S["fill"] + 0.8, np.sin(2 * PI * (110 * u + 110 * u * u / 7.6)) * np.sin(PI * u / 3.8) ** 2, 0.06)
        # a note that seems to climb for ever: octaves that fade in at the bottom and out at the top
        d = 6.6
        for start in (S["coat"] + 0.7, S["blocks"] + 0.3):
            u = np.arange(int(d * K.SR)) / K.SR
            s = 0
            for i in range(5):
                o = (i + 0.24 * u) % 5
                f = 82.4 * 2 ** o
                s = s + np.sin(2 * PI * np.cumsum(f) / K.SR) * np.sin(PI * o / 5) ** 2 / (1 + o)
            m.add(start, s * np.minimum(1, u / 1.2) * np.minimum(1, (d - u) / 0.8), 0.055)


def check():
    x = np.geomspace(1, 1000, 400001)
    add = lambda y: float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))
    print("volume to 1000:", volume(1000), "added up:", add(PI / x ** 2))
    print("area to 1000:  ", area(1000), "added up:", add(2 * PI / x * np.sqrt(1 + x ** -4)), "2 pi ln:", 2 * PI * math.log(1000))


if __name__ == "__main__":
    check() if "--check" in sys.argv else Film.main()
