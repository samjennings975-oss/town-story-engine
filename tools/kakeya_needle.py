"""The Kakeya needle: turn a needle round in as little space as you like. A 1080x1920, 60 fps maths Short in the serious
style: no narrator and no people.

    .venv/bin/python tools/kakeya_needle.py out.mp4             (all the other options: see tools/short_kit.py)
    .venv/bin/python tools/kakeya_needle.py --check             measures every shape numerically

The story, all of it calculated, for a needle of length 1:
    spinning about its middle sweeps a circle of area pi/4; Kakeya's three-cornered deltoid needs only pi/8
    an equilateral triangle of height 1 (area 1/sqrt(3)) lets it turn 60 degrees. Cut the triangle into 2^n slices and slide
    them over each other (a "Perron tree"). No slice is turned, so no direction is lost, but the area falls to 2/(n+2) of the
    triangle with the slides used here (off() below; measured in --check, not quoted from a book)
    between two slices the needle moves to a parallel line d away: along itself (free), a tiny turn at distance H, back down,
    and the same turn back. The two turns sweep atan(d/H) in all, as little as you like (Pal's joins)
    three trees make the half turn: area under 2 sqrt(3)/(n+2) plus the joins, so there is no smallest area. It is never 0.
Sources: Besicovitch, Math. Zeitschrift 27 (1928); Wikipedia "Kakeya set" (Pal's joins, Perron tree, no needle set has
measure 0); MathWorld "Kakeya Needle Problem".
"""
import functools
import math
import os
import sys

import numpy as np
import skia

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import piston_function as A  # noqa: E402
import short_kit as K  # noqa: E402
from piston_function import AMB, GREY, ICE, MID, PI, ROSE, WHITE, ease, lerp, mix  # noqa: E402

BASE = 2 / math.sqrt(3)                                           # the triangle: height 1, sides and base this long
TRI = BASE / 2                                                    # its area
VIOLET = 0xB79BFF
WHEEL = [ICE, VIOLET, ROSE, AMB, ICE]                             # a colour for every direction, the same again after half a turn


def hue(k):
    k = (k % 1) * 4
    return mix(WHEEL[int(k)], WHEEL[int(k) + 1], k - int(k))


# ------------------------------------------------------------------ the maths
@functools.lru_cache(None)
def off(n):
    """How far each of the 2^n slices slides, as a share of the triangle's base."""
    i, s = np.arange(2 ** n), np.zeros(2 ** n)
    for j in range(n):                                            # pair up blocks of 2^j slices: the right one moves left
        s -= (j + 2) / (n + 2) * 2 ** (j - n) * ((i >> j) & 1)
    return s


def slices(x):
    """The slides part way between two cuts: x = 2.5 is half way from 4 slices to 8. Centred on 0."""
    n = max(0, math.ceil(x - 1e-9))
    s = off(n) if n == x or n == 0 else lerp(np.repeat(off(n - 1), 2), off(n), x - (n - 1))
    return n, s - (s[0] + s[-1]) / 2 - 0.5


def corners(x):
    """The slices as triangles, N x 3 x 2: base left, base right, tip. y is up."""
    n, s = slices(x)
    b = np.arange(2 ** n + 1) / 2 ** n
    z = np.zeros(2 ** n)
    return np.stack([np.stack([(s + b[:-1]) * BASE, z], -1), np.stack([(s + b[1:]) * BASE, z], -1), np.stack([(s + 0.5) * BASE, z + 1], -1)], 1)


def spin(p, a):
    return p @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])


def measure(tri, rows=700):
    """The area covered by triangles, counting overlaps once: add up the lengths of many level cuts through them."""
    y0, y1 = tri[..., 1].min(), tri[..., 1].max()
    y, total = y0 + (np.arange(rows) + 0.5) / rows * (y1 - y0), 0.0
    a, b = tri, np.roll(tri, -1, 1)
    for v in y:
        with np.errstate(divide="ignore", invalid="ignore"):
            k = (v - a[..., 1]) / (b[..., 1] - a[..., 1])
            x = np.where((k >= 0) & (k <= 1), a[..., 0] + k * (b[..., 0] - a[..., 0]), np.nan)
        x = x[~np.isnan(x).all(1)]
        lo, hi = np.nanmin(x, 1), np.nanmax(x, 1)
        o = np.argsort(lo)
        lo, hi = lo[o], np.maximum.accumulate(hi[o])
        total += hi[-1] - lo[0] - np.maximum(0, lo[1:] - hi[:-1]).sum()
    return total * (y1 - y0) / rows


def star(x):
    return np.concatenate([spin(corners(x), q * 2 * PI / 3) for q in (0, 1, 2)])


def deltoid(s):
    return np.stack([2 * np.cos(s) + np.cos(2 * s), 2 * np.sin(s) - np.sin(2 * s)], -1) / 4


def tree_needle(n, f):
    """The needle pointing in direction f (0..1 across the 60 degrees), inside whichever slice holds it."""
    _, s = slices(n)
    i = min(2 ** n - 1, int(f * 2 ** n))
    tip, foot = np.array([(s[i] + 0.5) * BASE, 1.0]), np.array([(s[i] + f) * BASE, 0.0])
    return tip, tip + (foot - tip) / np.linalg.norm(foot - tip)


# ------------------------------------------------------------------ the video
JOIN = 3, 4                                                       # of 8 slices, the two either side of the upright cut
CUTS = [(4.3, 1.5), (6.2, 1.2), (7.7, 1.0), (8.9, 0.8), (9.8, 0.7), (10.6, 0.6), (11.3, 0.5), (11.9, 0.5), (12.5, 0.5), (13.1, 0.5)]
RUNS = [(3.3, 3.0), (8.5, 8.0)]                                  # when the needle sets off, and how far up it turns


class Film(K.Serious):
    PLAN = [("hook", 5.2), ("deltoid", 6.6), ("cut", 16.0), ("jump", 13.8), ("star", 12.4)]
    SCRIPT = [(n, "", 0) for n, _ in PLAN]
    SCENES = [(n, 0, n) for n, _ in PLAN]
    START = 0.0
    MASTER = "loudnorm=I=-20:TP=-2,afade=t=out:st=52.4:d=1.6"

    def __init__(self):
        super().__init__()
        self.clips = {}                                           # silence, nothing to mix in
        self.tree_x = np.linspace(0, 10, 81)
        self.tree_a = [measure(corners(x), 160) for x in self.tree_x]
        self.star_x = np.linspace(3, 10, 57)
        self.star_a = [measure(star(x), 300) for x in self.star_x]

    def speak(self):
        self.tails = {n: 0 for n, _ in self.PLAN}
        return {n: np.zeros(int(d * K.V.SR), np.float32) for n, d in self.PLAN}, {n: [] for n, _ in self.PLAN}

    def sounds(self, m):
        m.pops([m.film.when("cut+%s" % (a + d * 0.6)) for a, d in CUTS], 0.12)
        for when in ("deltoid+0.1", "cut+0.1", "jump+3.4", "jump+5.5", "jump+8.6", "jump+10.6", "star+0.2"):
            m.whoosh(when, 0.07)
        for t in (4.8, 6.9, 10.0, 12.0):
            m.add("jump+%s" % t, m.tone(523.3, 1.6, 3), 0.1)
        for k, hz in enumerate((220, 329.6, 440, 554.4, 659.3)):
            m.add(m.film.when("star+7.4") + 0.07 * k, m.tone(hz, 3.5, 1.3), 0.1)

    # ------------------------------------------------------------ pieces
    def needle(self, ink, p, q, a=1.0, w=9):
        ink.line([p, q], WHITE, w, a, 1.0)

    def swept(self, ink, pts, col=ICE, a=1.0):
        ink.c.drawPath(A.poly(pts, True), A.fill(col, 0.24 * a))

    def size(self, ink, value, a=1.0, y=1330, label="area"):
        """The area as a number, and as a bar where the circle's area is the full width."""
        ink.text("%s  %.3f" % (label, value), MID, y, 78, WHITE, a)
        x, w = 230, 620
        ink.line([(x, y + 80), (x + w, y + 80)], GREY, 6, 0.35 * a, 0)
        ink.line([(x, y + 80), (x + max(2, w * value / (PI / 4)), y + 80)], AMB, 9, a, 0.7)

    def head(self, ink, t, a, b, one, two=None, later=1.2, col=AMB):
        k = 1 - ease(t, b, 0.45)
        ink.text(one, MID, 300, 74, WHITE, k * ease(t, a, 0.5))
        if two:
            ink.text(two, MID, 405, 74, col, k * ease(t, a + later, 0.5))

    def shards(self, ink, tri, x, turn=0.0, a=1.0):
        """Slices in pixels, coloured by the direction they hold."""
        n, dense = len(tri), min(1, x / 10)
        fa, la, lw = lerp(0.34, 0.08, dense ** 0.6) * a, lerp(0.85, 0.18, dense ** 0.6) * a, lerp(3, 1.1, dense)
        gl = lerp(0.35, 0.06, dense ** 0.5)
        for i, t in enumerate(tri):
            col, p = hue(turn + (i + 0.5) / n / 3), A.poly(t, True)
            ink.c.drawPath(p, A.fill(col, fa))
            ink.c.drawPath(p, A.pen(col, lw, la))
            if n <= 32 or i % (n // 32) == 0:
                ink.q.drawPath(p, A.pen(col, 5, gl * a))

    # ------------------------------------------------------------ scenes
    def hook(self, ink, u, t):
        cy, r = 850, 330
        th = min(PI, 0.35 + max(0, t) * 1.05) if t < 2.7 else PI
        ang = 0.35 + t * 1.05 if t > 0 else 0.35
        for side in (0, PI):
            s = np.linspace(0, th, 90) + side
            self.swept(ink, np.concatenate([[(MID, cy)], np.stack([MID + r * np.cos(s), cy - r * np.sin(s)], -1)]))
            ink.line(np.stack([MID + r * np.cos(s), cy - r * np.sin(s)], -1), ICE, 4, 0.8, 0.5)
        d = np.array([math.cos(ang), -math.sin(ang)]) * r
        self.needle(ink, (MID - d[0], cy - d[1]), (MID + d[0], cy + d[1]))
        ink.text("Turn a needle around.", MID, 300, 80, WHITE)
        ink.text("How little space can it use?", MID, 410, 74, AMB, ease(t, 1.3, 0.5))
        self.size(ink, th / 4)

    def deltoid(self, ink, u, t):
        k, cy, sc = ease(t, 0.0, 1.0), 850, lerp(660, 610, ease(t, 0.0, 1.0))
        s = np.linspace(0, 2 * PI, 400)
        shape = deltoid(s) * k + 0.5 * np.stack([np.cos(s), np.sin(s)], -1) * (1 - k)
        turn = lambda p: np.stack([MID - p[..., 1] * sc, cy + 115 * k - p[..., 0] * sc], -1)
        self.swept(ink, turn(shape))
        ink.line(turn(shape), ICE, 5, 0.9, 0.7, close=True)
        g = 0.5 + 1.0 * t
        p, q = turn(deltoid(np.array([g, g + PI])))
        self.needle(ink, p, q, ease(t, 0.8, 0.4))
        self.head(ink, t, 0.3, 4.4, "Half the space still works.", "Is this the smallest?", 1.7)
        self.head(ink, t, 4.8, 9, "Not even close.")
        self.size(ink, measure_ring(shape))

    def cut(self, ink, u, t):
        x = sum(ease(t, a, d) for a, d in CUTS)
        n, sc, by = math.ceil(x - 1e-9), 690, 1190
        px = lambda p: np.stack([MID + p[..., 0] * sc, by - p[..., 1] * sc], -1)
        self.shards(ink, px(corners(x)), x)
        w = 1 - ease(t, 3.6, 0.5)
        if w > 0:
            f = 0.5 - 0.5 * math.cos(PI * min(1, max(0, (t - 0.5) / 2.9)))
            p, q = px(np.array(tree_needle(0, min(f, 0.9999))))
            self.needle(ink, p, q, w)
        self.head(ink, t, 0.3, 3.7, "In this triangle, it can", "turn a third of the way.", 0.15, WHITE)
        self.head(ink, t, 4.2, 9.2, "Slice the triangle.", "Slide the slices together.", 0.9)
        self.head(ink, t, 9.6, 99, "Nothing is turned, so every", "direction is still in there.", 0.2, WHITE)
        self.size(ink, float(np.interp(x, self.tree_x, self.tree_a)))
        ink.text("%d slices" % 2 ** n, MID, 1500, 62, GREY, ease(t, 4.3, 0.5))

    def jump(self, ink, u, t):
        tri, (i, j) = corners(3), JOIN
        x1, x2 = tri[i, 2, 0], tri[j, 2, 0]                       # the upright edges of the two slices
        d = x1 - x2
        k, H = 0, 1.3
        for a, h in RUNS:
            if t > a:
                k, H = t - a, lerp(H, h, ease(t, a, 1.5))
                far = h
        go = ease(t, RUNS[0][0], 1.5)
        sc, by = min(690, 900 / H), lerp(1190, 1395, go)
        cx = lerp(0, (x1 + x2) / 2, ease(t, RUNS[0][0], 1.2))
        px = lambda p: np.stack([MID + (np.asarray(p)[..., 0] - cx) * sc, by - np.asarray(p)[..., 1] * sc], -1)
        dim = lerp(1, 0.55, ease(t, 2.8, 0.6))
        self.shards(ink, px(tri), 3, 0, dim)
        run = t > RUNS[0][0]
        if not run:                                               # swing inside each slice, then hop to the next
            z = min(3.9999, max(0, t - 0.1) / 0.47)
            f = (int(z) + ease(z - int(z), 0, 0.85)) / 8
            p, q = px(np.array(tree_needle(3, min(f, 0.49999) if z < 3.99 else 0.49999)))
            if 2.0 < t:
                g = ease(t, 2.0, 0.4)
                for x in (x1, x2):
                    ink.line(px([(x, 0), (x, 1.04)]), AMB, 3, g, 0.5, (4, 14))
                a, b = px([(x1 - 0.03, 0.8), (x2 + 0.03, 0.8)])   # where it has to get to
                ink.line(px([(x2, 0), (x2, 1)]), AMB, 9, 0.75 * g, 0.8)
                ink.arrow(*a, *b, AMB, 6, g, 30)
        else:
            g = math.atan2(d, far)
            ink.line(px([(x1, 0), (x1, lerp(1, far, ease(k, 0.1, 1.3)))]), AMB, 3, 0.8, 0.4, (4, 14))
            ink.line(px([(x1, far), (x2, 0)]), AMB, 3, 0.8 * ease(k, 1.4, 0.4), 0.4, (4, 14))
            up, one, down, two = ease(k, 0.1, 1.3), ease(k, 1.5, 0.6), ease(k, 2.2, 1.2), ease(k, 3.5, 0.6)
            e = np.array([math.sin(g), math.cos(g)])              # along the slanted line, upwards
            top = np.array([x1, lerp(1, far, up)])
            if down <= 0:
                h = g * one
                p, q = top, top - np.array([math.sin(h), math.cos(h)])
            else:
                foot = np.array([x1, far]) - e * lerp(1, math.hypot(d, far), down)
                h = g * (1 - two)
                q, p = foot, foot + np.array([math.sin(h), math.cos(h)])
            for part, c, start, sgn in ((one, np.array([x1, far]), 0.0, -1), (two, np.array([x2, 0.0]), g, 1)):
                if part > 0:                                      # the only area it uses: two thin wedges
                    s = np.linspace(0, part, 20) * g
                    s = s if sgn < 0 else g - s
                    w = np.concatenate([[c], c + sgn * np.stack([np.sin(s), np.cos(s)], -1)])
                    ink.c.drawPath(A.poly(px(w), True), A.fill(ROSE, 0.85))
                    ink.line(px(w), ROSE, 2.5, 1, 1.0, close=True)
            p, q = px(p), px(q)
            self.size(ink, g * (one + two) / 2, ease(k, 0.6, 0.4), 1490, "extra area")
        self.needle(ink, p, q)
        self.head(ink, t, 0.15, 3.0, "But to change slices,", "the needle has to jump.", 0.9)
        self.head(ink, t, 3.4, 8.1, "Sliding along itself is free.", "Only the tiny turns cost.", 1.5, ROSE)
        self.head(ink, t, 8.6, 99, "Go further away, and", "the turns get even smaller.", 0.4, ROSE)

    def star(self, ink, u, t):
        out, x = ease(t, 0.2, 1.6), 3 + 7 * ease(t, 2.4, 3.8)
        gone = 1 - ease(t, 11.3, 0.7)
        cy, sc, tri = lerp(1190, 885, out), lerp(690, 395, ease(t, 0, 1.2)), corners(x)
        for q in range(3):
            p = spin(tri, -q * 2 * PI / 3 * out - 0.12 * max(0, t - 1))
            self.shards(ink, np.stack([MID + p[..., 0] * sc, cy - p[..., 1] * sc], -1), x, q / 3, gone * (1 if q == 0 else out))
        n = 10 if t < 7.4 else int(round(10 * 100 ** ease(t, 7.4, 1.6)))
        self.head(ink, t, 0.4, 4.3, "Three of these", "make the whole turn.", 0.3, WHITE)
        self.head(ink, t, 4.8, 7.0, "Now keep slicing.")
        self.head(ink, t, 7.4, 11.3, "As small as you like.", "But never zero.", 2.1)
        b = ease(t, 7.0, 0.5)
        self.size(ink, float(np.interp(x, self.star_x, self.star_a)), ease(t, 1.2, 0.5) * (1 - b), 1400)
        ink.text("%d slices" % (3 * 2 ** math.ceil(x - 1e-9)), MID, 1555, 62, GREY, ease(t, 1.2, 0.5) * (1 - b))
        ink.text("area below  %.4f" % (2 * math.sqrt(3) / (n + 2)), MID, 1420, 78, WHITE, b * gone)
        ink.tex(r"3\times 2^{%d}\ \mathrm{slices}" % n, MID, 1545, 70, GREY, b * gone)
        if t > 11.6:                                              # back to the first picture, so it loops
            ink.push(ease(t, 11.6, 0.7))
            self.hook(ink, 0, 0)
            ink.pop()

    def thumbnail(self, out):
        self.now, ink = 0, A.Ink()
        ink.begin()
        tri = corners(6)
        for q in range(3):
            p = spin(tri, -q * 2 * PI / 3)
            self.shards(ink, np.stack([MID + p[..., 0] * 560, 1010 - p[..., 1] * 560], -1), 6, q / 3)
        self.needle(ink, (MID - 270, 1440), (MID + 270, 1440), 1, 16)
        ink.end()
        for s, y, col, size in (("Turn a needle in", 250, WHITE, 124), ("almost no space", 385, AMB, 136), ("The Kakeya needle", 1600, WHITE, 96)):
            f = A.serif(size)
            ink.c.drawString(s, MID - f.measureText(s) / 2, y, f, A.fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 95)


def measure_ring(p):
    x, y = p[:, 0], p[:, 1]
    return abs(np.dot(x[:-1], y[1:]) - np.dot(x[1:], y[:-1])) / 2


def check():
    s = np.linspace(0, 2 * PI, 4001)
    print("deltoid area %.5f, pi/8 %.5f" % (measure_ring(deltoid(s)), PI / 8))
    p, q = deltoid(s), deltoid(s + PI)
    print("needle in it: length %.6f to %.6f" % (np.linalg.norm(p - q, axis=1).min(), np.linalg.norm(p - q, axis=1).max()))
    dense, worst = deltoid(np.linspace(0, 2 * PI, 721)), 0         # is every point of every needle inside?
    from matplotlib.path import Path
    for a, b in zip(p[::40], q[::40]):
        m = a + (b - a) * np.linspace(0.01, 0.99, 60)[:, None]
        worst += (~Path(dense * 1.0005).contains_points(m)).sum()
    print("needle points outside it: %d" % worst)
    for n in range(0, 11):
        print("n = %-2d tree / triangle %.4f, 2/(n+2) %.4f, three trees %.4f, at most %.4f" % (n, measure(corners(n)) / TRI, 2 / (n + 2), measure(star(n)), 2 * math.sqrt(3) / (n + 2)))
    for n in (3, 10):
        a = np.array([np.arctan2(*(p - q)) for p, q in (tree_needle(n, f) for f in np.linspace(0, 0.99999, 5000))])
        print("n = %d: directions %.2f to %.2f degrees, biggest gap %.4f" % (n, *np.degrees([a.min(), a.max()]), np.degrees(np.abs(np.diff(np.sort(a))).max())))
    x = corners(3)[:, 2, 0]
    for _, h in RUNS:
        print("join: d %.4f, H %g, two turns sweep %.4f" % (x[3] - x[4], h, math.atan2(x[3] - x[4], h)))


if __name__ == "__main__":
    check() if "--check" in sys.argv else Film.main()
