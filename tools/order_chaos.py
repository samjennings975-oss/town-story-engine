"""Order into chaos, the logistic map: a 37 s serious maths Short with no narrator and no people, only pictures and notes.

    .venv/bin/python tools/order_chaos.py out.mp4             the whole video
    .venv/bin/python tools/order_chaos.py --sheet sheet.jpg   one small picture for every 1.2 seconds
    .venv/bin/python tools/order_chaos.py --thumbnail out.jpg

Everything drawn is calculated:
    the rule      x[n+1] = r x[n] (1 - x[n])          R. May, "Simple mathematical models with very complicated dynamics", Nature 1976
    top graph     one run of the rule while r is slowly turned up, with a small push at each split (BUMPS); every step is also a note (higher x, higher note)
    diagram       for every r, the values the rule visits after it has settled; blue = order, rose = chaos (Lyapunov exponent)
    splits        2 values from r = 3, 4 from 3.4495, 8 from 3.5441, chaos from 3.5699
    the zoom      into the small copy in the 3-window, then the copy inside that copy (period 3, then 9). solve() finds for where
                  each one starts to split and where it ends, so the last picture lines up with the first and the Short loops
"""
import os
import sys

import numpy as np
import skia
from numba import njit
from PIL import Image
from scipy.optimize import brentq

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import short_kit as K
from piston_function import AMB, BG, GREY, ICE, MID, ROSE, WHITE, Ink, arr, ease, fill, image, lerp, pen, serif, typeset, window

RULE = r"x_{n+1}=r\,x_n\,(1-x_n)"
STEP = 1 / 6                                                      # seconds between two years
FIRST = 4.8                                                       # when the first year is counted
KNOB = [(0, 2.6), (8.0, 2.6), (9.6, 2.8), (10.6, 2.8), (11.6, 3.2), (13.8, 3.2), (14.8, 3.5), (17.2, 3.5), (17.9, 3.555), (20.4, 3.555),
        (22.6, 3.9), (23.6, 3.9), (25.2, 4.0)]                    # (seconds, r)
BUMPS = [(3.12, -0.10), (3.48, 0.03), (3.5545, 0.008)]            # a settled run sits exactly on the old pattern, so one small push per split
BIG, SMALL = (0, 420, 1080, 1340), (90, 935, 990, 1400)           # where the diagram sits: left, top, right, bottom
VIEW = (2.6, 4.0, -0.04, 1.04)                                    # r from, r to, x from, x to


def knob(t):
    for (a, p), (b, q) in zip(KNOB, KNOB[1:]):
        if t < b:
            return lerp(p, q, ease(t, a, b - a))
    return KNOB[-1][1]


# ------------------------------------------------------------------ the maths
@njit(cache=True)
def turn(r, x, n):
    """n steps from x, and the slope of that n-step rule."""
    d = 1.0
    for _ in range(n):
        d *= r * (1 - 2 * x)
        x = r * x * (1 - x)
    return x, d


@njit(cache=True)
def visits(ra, rb, xa, xb, w, h, steps):
    """How often each x is visited, for every column's r, and how chaotic that column is."""
    out, lya = np.zeros((h, w), np.float32), np.zeros(w, np.float32)
    k = h / (xb - xa)
    for i in range(w):
        r, x, s, seen = ra + (rb - ra) * (i + 0.5) / w, 0.5, 0.0, 0
        for _ in range(3000):
            x = r * x * (1 - x)
        for n in range(steps):
            x = r * x * (1 - x)
            if n < 3000:
                s += np.log(abs(r * (1 - 2 * x)) + 1e-9)
            y = (xb - x) * k - 0.5
            if 0 <= y < h - 1:
                j = int(y)
                out[j, i] += 1 - (y - j)
                out[j + 1, i] += y - j
                seen += 1
        lya[i] = s / 3000
        if seen:
            out[:, i] *= h / seen                                 # 1 = spread evenly over the column
    return out, lya


def diagram(view, w, h, steps, level=0.0):
    """The diagram as a glowing picture on black. level: how many copies deep, as chaos is 3 times slower in each one."""
    v, lya = visits(*view, w, h, steps)
    a = 1 - np.exp(-0.75 * v)
    a = np.maximum(a, 0.9 * np.maximum(np.roll(a, 1, 0), np.roll(a, -1, 0)) * (v.max(0) > 40))
    a[:, 1:-1] = 0.2 * (a[:, :-2] + a[:, 2:]) + 0.6 * a[:, 1:-1]
    lya = np.convolve(np.pad(np.clip(lya * 3 ** level, -0.5, 0.7), 4, "edge"), np.ones(9) / 9, "valid")
    k = np.clip(lya / 0.45 + 0.1, 0, 1)[:, None]
    col = arr(ICE) * (1 - k) + arr(ROSE) * k
    a *= np.clip(np.minimum(np.arange(h), np.arange(h)[::-1]) / 30, 0, 1)[:, None]
    hot = np.clip(a - 0.72, 0, 1)[..., None]
    return image(np.clip(a[..., None] * col * 0.95 + hot * 150, 0, 255).astype(np.uint8))


def solve(p, lo, hi):
    """r of the split and of the end, and the x range, of a period p copy. Found by plain search, then exact."""
    def pull(r):
        x = 0.5
        for _ in range(3000):
            x, _ = turn(r, x, p)
        return turn(r, x, p)
    rs = np.linspace(lo, hi, 3000)
    sup = [brentq(lambda r: turn(r, 0.5, p)[0] - 0.5, a, b, xtol=1e-15) for a, b in zip(rs, rs[1:])
           if (turn(a, 0.5, p)[0] - 0.5) * (turn(b, 0.5, p)[0] - 0.5) < 0]
    c = sup[0]                                                    # the middle of the window: 0.5 comes back to itself
    a, b = c, hi
    for _ in range(60):                                           # split: the last r where one cycle still pulls everything in
        m = (a + b) / 2
        x, d = pull(m)
        a, b = (m, b) if abs(turn(m, x, p)[0] - x) < 1e-7 and -1 < d <= 1e-6 else (a, m)
    split = a
    size = split - c
    f = lambda r: turn(r, 0.5, 3 * p)[0] - turn(r, 0.5, 2 * p)[0]
    rs = np.linspace(split + 1.2 * size, split + 6 * size, 6000)
    end = [brentq(f, u, v, xtol=1e-16) for u, v in zip(rs, rs[1:]) if f(u) * f(v) < 0]
    good = []
    for e in end:                                                 # the end is where that point is an unstable fixed point
        y, d = turn(e, turn(e, 0.5, 2 * p)[0], p)
        if d > 1.5:
            good.append(e)
    e = good[0]
    q = sorted((turn(e, 0.5, p)[0], turn(e, 0.5, 2 * p)[0]))
    return split, e, q[0], q[1]


def framed(c):
    """The view that shows a copy the way VIEW shows the whole diagram (which splits at 3, ends at 4 and fills 0 to 1)."""
    split, end, lo, hi = c
    g = lambda r: split + (r - 3) * (end - split)
    e = lambda x: lo + x * (hi - lo)
    return g(VIEW[0]), g(VIEW[1]), e(VIEW[2]), e(VIEW[3])


def between(a, b, s):
    """Zoom from view a to view b at a steady rate, about the point that stays still."""
    out = []
    for i in (0, 2):
        q = (b[i + 1] - b[i]) / (a[i + 1] - a[i])
        p = (b[i] - q * a[i]) / (1 - q)
        out += [p + q ** s * (a[i] - p), p + q ** s * (a[i + 1] - p)]
    return tuple(out)


# ------------------------------------------------------------------ the video
class Film(K.Serious):
    # no narrator: each part is only a name and how many seconds it lasts
    SCRIPT = [("hook", "", 3.0), ("rule", "", 5.0), ("one", "", 3.0), ("two", "", 3.2), ("four", "", 3.2), ("eight", "", 3.2), ("chaos", "", 4.6),
              ("whole", "", 1.6), ("zoom", "", 4.2), ("again", "", 5.5)]
    SCENES = [("hook", 0, "film")]
    START, MASTER, CRF, RATE = 0.0, "loudnorm=I=-19:TP=-2", 19, 16

    def speak(self):
        self.tails = {q[0]: 0 for q in self.lines}
        return {q[0]: np.zeros(0) for q in self.lines}, {q[0]: [] for q in self.lines}

    def __init__(self):
        super().__init__()
        self.clips = {}
        whole = solve(3, 3.8290, 3.8450)
        near = lambda r: whole[0] + (r - 3) * (whole[1] - whole[0])  # where the copy's own 3-window should be
        self.one = framed(whole)
        self.two = framed(solve(9, near(3.78), near(3.86)))
        n = int((self.dur - FIRST) / STEP) + 2
        self.years, bumps = [0.1], list(BUMPS)
        for k in range(n):
            r = min(3.995, knob(FIRST + k * STEP))
            x = r * self.years[-1] * (1 - self.years[-1])
            if bumps and r > bumps[0][0]:
                x += bumps.pop(0)[1]
            self.years.append(x)

    def __getstate__(self):
        return {k: v for k, v in super().__getstate__().items() if k != "_whole"}

    def whole(self):
        if not hasattr(self, "_whole"):
            self._whole = diagram(VIEW, 1080, 920, 60000)
        return self._whole

    def show(self, ink, img, box, a=1.0, upto=1.0, glow=0.5):
        l, t, r, b = box
        for c, g in ((ink.c, 1), (ink.q, glow)):
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(l, t, l + (r - l) * upto, b))
            p = skia.Paint(BlendMode=skia.BlendMode.kPlus, Color=skia.Color(255, 255, 255, int(255 * a * g)))
            c.drawImageRect(img, skia.Rect.MakeLTRB(*box), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p)
            c.restore()

    def film(self, ink, u, t):
        S = self.S
        # ---- the rule itself moves through the whole video
        a, b = ease(t, 2.7, 0.9), ease(t, 7.3, 0.9)
        y, size = lerp(lerp(1475, 640, a), 235, b), lerp(lerp(100, 112, a), 92, b)
        gone, back = 1 - ease(t, S["whole"] - 0.5, 0.5), ease(t, self.dur - 1.5, 0.9)
        tint = {"r": AMB}
        ink.tex(RULE, MID, y, size, WHITE, gone, lerp(0.45, 1, ease(t, -0.2, 1.4)), tint)
        ink.tex(RULE, MID, 1475, 100, WHITE, back, 1, tint)
        # ---- hook: the whole diagram, with a light running through it
        h = 1 - ease(t, 2.5, 0.6)
        if h > 0.01:
            self.show(ink, self.whole(), BIG, h)
            self.runner(ink, BIG, lerp(2.75, 3.99, min(1, t / 2.5)), h, None)
        ink.text("One tiny equation draws this.", MID, 290, 74, WHITE, h)
        ink.text("One tiny equation draws this.", MID, 290, 74, WHITE, back)
        self.meaning(ink, t)
        if FIRST - 0.6 < t < S["whole"] + 1.2:
            self.graphs(ink, t)
        if t > S["whole"]:
            self.dive(ink, t)

    def runner(self, ink, box, r, a, values):
        """The line at one r, with dots on the values the rule visits there."""
        l, t, rr, b = box
        x = l + (r - VIEW[0]) / (VIEW[1] - VIEW[0]) * (rr - l)
        at = lambda v: b - (v - VIEW[2]) / (VIEW[3] - VIEW[2]) * (b - t)
        ink.line([(x, t), (x, b)], AMB, 2.5, 0.55 * a, 0.5)
        if values is None:
            v, values = turn(min(r, 3.995), 0.5, 2000)[0], []
            for _ in range(16):
                v = r * v * (1 - v)
                values.append((v, 0.9))
        for v, k in values:
            ink.dot(x, at(v), 7, AMB, a * k, 0.8)

    def meaning(self, ink, t):
        """What each part of the rule stands for."""
        out = 1 - ease(t, 7.0, 0.5)
        if t < 2.9 or out <= 0:
            return
        gs, w, _, _ = typeset(RULE)
        k, x0 = 1.12, MID - w * 1.12 / 2
        eq = [i for i, g in enumerate(gs) if g[1] == typeset("=")[0][0][1]][0]
        px = lambda i: x0 + gs[i][2] * k
        ink.text("Rabbits, year after year", MID, 290, 74, WHITE, ease(t, 3.2, 0.5) * out)
        spots = [((px(0) + px(eq)) / 2 - 8, -1, "next year", WHITE), (px(eq + 1) + 26, 1, "growth", AMB), (px(eq + 2) + 48, -1, "this year", WHITE),
                 ((px(eq + 4) + x0 + w * k) / 2, 1, "room left", WHITE)]
        for i, (x, up, s, col) in enumerate(spots):
            q = ease(t, 3.7 + 0.45 * i, 0.5) * out
            ink.line([(x, 640 + up * 82), (x, 640 + up * (82 + 50 * q))], col, 2.5, 0.6 * q, 0.3)
            ink.text(s, x, 640 + up * 168, 54, col, q)

    def graphs(self, ink, t):
        S, r = self.S, knob(t)
        a = ease(t, FIRST - 0.5, 0.6) * (1 - ease(t, S["whole"] - 0.2, 0.6))
        b = ease(t, S["one"] - 0.6, 0.7)
        # ---- the run, one dot a year
        top, bot = lerp(960, 430, b), lerp(1360, 800, b)
        now = (t - FIRST) / STEP
        l, right, gap = 90, 990, 900 / 26
        head = min(right - 14, l + max(0, now) * gap)
        ink.line([(l, bot + 8), (right, bot + 8)], GREY, 2.5, 0.6 * a, 0)
        ink.line([(l, bot + 8), (l, top - 10)], GREY, 2.5, 0.6 * a, 0)
        ink.text("years", right, bot + 36, 38, GREY, a, 1)
        ink.text("rabbits", l, top - 44, 38, GREY, a, 0)
        n = int(max(0, now))
        pts = []
        for i in range(max(0, n - 27), n + 1):
            x = head - (now - i) * gap
            if x > l + 4:
                pts.append((x, lerp(bot, top, self.years[i]), i))
        k = now - n
        if now > 0:                                               # the line grows towards the next year
            nxt = (head, lerp(bot, top, lerp(self.years[n], self.years[n + 1], k)))
            ink.line([(x, y) for x, y, _ in pts] + [nxt], ICE, 3, 0.55 * a, 0.4)
            for x, y, i in pts:
                new = max(0, 1 - (now - i) / 2)
                ink.dot(x, y, 7 + 6 * new, K.V.CREAM if new > 0.5 else ICE, a, 0.6 + 0.6 * new)
        # ---- the diagram, painted as r goes up
        if t > S["one"] - 0.6:
            box = tuple(lerp(p, q, ease(t, S["whole"], 1.0)) for p, q in zip(SMALL, BIG))
            f = (r - VIEW[0]) / (VIEW[1] - VIEW[0])
            line = b * (1 - ease(t, S["whole"] - 0.1, 0.5))
            if t < S["whole"]:
                self.show(ink, self.whole(), box, b, f)
            ink.line([(box[0], box[3]), (box[2], box[3])], GREY, 2.5, 0.6 * line, 0)
            ink.line([(box[0], box[3]), (box[0], box[1])], GREY, 2.5, 0.6 * line, 0)
            seen = [(self.years[i], 1 - (now - i) / 17) for i in range(max(0, n - 16), n + 1)]
            self.runner(ink, box, r, line, seen)
            x = box[0] + f * (box[2] - box[0])
            ink.tex("r=%.2f" % r, min(max(x, 190), 890), box[1] - 24, 58, AMB, line)
        for name, words in (("one", "The population settles."), ("two", "More growth: it flips between 2."), ("four", "Then 4."), ("eight", "Then 8."), ("chaos", "Then chaos.")):
            c = S[name] + (0.4 if name != "one" else 0.2)
            end = {"one": "two", "two": "four", "four": "eight", "eight": "chaos", "chaos": "whole"}[name]
            ink.text(words, MID, 1490, 72, ROSE if name == "chaos" else WHITE, window(t, c, S[end] + (0.1 if end != "whole" else 0)))

    def view(self, t):
        z1, z2 = self.S["zoom"], self.S["again"]
        if t < z2:
            return between(VIEW, self.one, ease(t, z1, 3.5))
        return between(self.one, self.two, ease(t, z2, 3.6))

    def dive(self, ink, t):
        S = self.S
        v = self.view(t)
        deep = (VIEW[1] - VIEW[0]) / (v[1] - v[0])
        box = tuple(lerp(p, q, ease(t, S["whole"], 1.0)) for p, q in zip(SMALL, BIG))
        img = self.whole() if t <= S["zoom"] else diagram(v, 1080, 920, int(min(110000, 40000 * (1 + np.log10(deep)))), 2 * np.log(deep) / np.log((VIEW[1] - VIEW[0]) / (self.two[1] - self.two[0])))
        self.show(ink, img, box)
        goal, when = (self.one, S["whole"] + 0.9) if t < S["again"] - 0.45 else (self.two, S["again"] - 0.4)
        k = 1080 / (v[1] - v[0]), 920 / (v[3] - v[2])             # the frame we are about to fly into
        l, r = ((g - v[0]) * k[0] for g in goal[:2])
        lo, up = (1340 - (g - v[2]) * k[1] for g in goal[2:])
        q = ease(t, when, 0.35) * (1 - ease((r - l) / 1080, 0.35, 0.5))
        ink.line([(l, lo), (r, lo), (r, up), (l, up)], AMB, 3.5, q, 0.8, close=True)
        ink.text("Zoom in.", MID, 290, 74, WHITE, window(t, S["whole"] + 0.7, S["zoom"] + 2.0))
        ink.text("The same picture, inside itself.", MID, 290, 70, WHITE, window(t, S["zoom"] + 2.3, S["again"] + 0.6))
        ink.text("And again.", MID, 290, 74, WHITE, window(t, S["again"] + 0.9, self.dur - 1.6))
        ink.text("{:,.0f}×".format(deep), MID, 1475, 84, AMB, ease(t, S["zoom"] + 0.3, 0.4) * (1 - ease(t, self.dur - 1.9, 0.4)))

    def sounds(self, m):
        """Every year is a note, so order and chaos can be heard: one note, then two, four, eight, then no pattern."""
        scale = [p + 12 * o for o in range(4) for p in (0, 2, 3, 5, 7, 8, 10)]
        for k, x in enumerate(self.years):
            t = FIRST + k * STEP
            if t > self.S["whole"] + 0.2:
                break
            semi = scale[int(np.clip(round((x - 0.1) / 0.87 * 20), 0, 20))]
            m.add(t, m.tone(220 * 2 ** (semi / 12), 0.7, 7, (1, 0.25, 0.06)), 0.07 * min(1, 0.4 + k / 10))
        for z in ("zoom", "again"):
            m.add(self.S[z] + 0.4, m.noise(3.0, 150, 900), 0.05)
        m.add(self.S["whole"], m.noise(1.4, 200, 1500), 0.05)

    def sheet(self, out):
        ts = np.arange(0, self.dur, 1.2)
        page = Image.new("RGB", (8 * 270, -(-len(ts) // 8) * 480))
        for i, t in enumerate(ts):
            page.paste(Image.fromarray(self.picture(float(t))).resize((266, 473)), (i % 8 * 270, i // 8 * 480))
        page.save(out, quality=88)

    def thumbnail(self, out):
        ink = Ink()
        self.now = 0
        ink.begin()
        self.show(ink, diagram((2.75, 4.0, -0.03, 1.03), 1080, 1000, 150000), (0, 470, 1080, 1470), glow=0.8)
        ink.tex(RULE, MID, 1640, 112, WHITE, tint={"r": AMB}, glow=0.35)
        ink.end()
        for s, y, size, col in (("Order", 235, 190, ICE), ("into chaos", 405, 170, ROSE)):
            f = serif(size)
            x = MID - f.measureText(s) / 2
            ink.c.drawString(s, x, y, f, pen(BG, 24, 0.8))
            ink.c.drawString(s, x, y, f, fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 93)


if __name__ == "__main__":
    Film.main()
