"""A Number Too Big for the Universe: a long widescreen maths video about Graham's number, in the serious look.

    .venv/bin/python tools/graham_number.py --voice                  record the narrator, print when each line is said
    .venv/bin/python tools/graham_number.py --stills c3+4,f5 dir     a few frames
    .venv/bin/python tools/graham_number.py --sheet sheet.jpg        every line and every silence, small
    .venv/bin/python tools/graham_number.py out.mp4                  the whole video

The words are in graham_script.py. What is real and what is only an illustration:
    calculated     3^27, the digits of the towers (first and last), the height of the tower to the Sun, the dot colourings of the
                   cube in 3, 4 and 5 dimensions (every flat set of four corners is checked when the video starts), the wheel of 3s
    illustration   the stars and galaxies made of digits, the sizes on the climb to the Sun, the rings, the forest of trees
Sources: MathWorld and Wikipedia (Graham's number, Knuth's arrows), arXiv 2612.14694 (the bound of December 2026),
arXiv 2411.00015 (last digits), Harvey Friedman on the FOM list, March 2006 (TREE(3)).
"""
import decimal
import functools
import itertools
import math
import os
import random
import sys

import numpy as np
import skia

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import short_kit as K  # noqa: E402
import wide_kit as WK  # noqa: E402
from graham_script import SCRIPT  # noqa: E402
from piston_function import AMB, BG, GREY, ICE, ROSE, WHITE, Cam, ease, fill, lerp, mix, pen, poly, serif, typeset, window  # noqa: E402

PI, MID, W, H = math.pi, 960, 1920, 1080
RED, BLUE, VIOLET = 0xFF5E7A, 0x5FB4FF, 0xB78CFF
TRI = 3 ** 27
SUN_KM = TRI * 0.02 / 1000
DATA = {}
CHAPTERS = {"b": "Three threes", "c": "Out of room", "d": "Arrows", "e": "Four arrows", "f": "Sixty-four steps", "g": "Joining the dots", "h": "The last digit", "i": "Still near zero"}


# ------------------------------------------------------------------ numbers
def last_digits(height, n):
    """The last n digits of a tower of 3s. (Powers of 3 repeat every 10^n steps or sooner, so the end of the power is enough.)"""
    x = 3
    for _ in range(height - 1):
        x = pow(3, x, 10 ** n)
    return str(x).zfill(n)


def first_digits(n):
    """The first digits of a tower of four 3s, and of how many digits a tower of five has."""
    with decimal.localcontext() as c:
        c.prec = n + 40
        lg = decimal.Decimal(3).log10()
        q = TRI * lg
        lead = decimal.Decimal(10) ** (q - int(q))
        return str(lead).replace(".", "")[:n], str(lead * lg * 10).replace(".", "")[:n]


def corners(n):
    return np.array(list(itertools.product((-1, 1), repeat=n)), float)


def colouring(n, seed=1):
    """Colours every line between corners of an n-dimensional cube so that no four flat corners have six lines of one colour."""
    rnd, N = random.Random(seed), 2 ** n
    eid = {e: i for i, e in enumerate(itertools.combinations(range(N), 2))}
    P = corners(n)
    flat = []
    for q in itertools.combinations(range(N), 4):
        a, b, c, d = P[list(q)]
        if any(not v.any() for v in (a + b - c - d, a + c - b - d, a + d - b - c)):
            flat.append((q, [eid[e] for e in itertools.combinations(q, 2)]))
    col = [rnd.random() < 0.5 for _ in eid]
    same = lambda: [f for _, f in flat if len({col[e] for e in f}) == 1]
    bad = same()
    while bad:
        e = rnd.choice(rnd.choice(bad))
        col[e] = not col[e]
        bad = same()
    assert not same()
    return list(eid), col, [q for q, _ in flat]


# ------------------------------------------------------------------ pictures
def txt(ink, s, x, y, size, col=WHITE, a=1.0, align=0.5, glow=0.0):
    """Text that can grow smoothly, with a glow."""
    if a < 0.01 or size < 1:
        return
    f, k = serif(100), size / 100
    x -= f.measureText(s) * k * align
    glow *= min(1, max(0.35, 110 / size))
    for c, g in ((ink.c, 1), (ink.q, glow)):
        if g > 0:
            c.save()
            c.translate(x, y + size * 0.33)
            c.scale(k, k)
            c.drawString(s, 0, 0, f, fill(col, min(1, a * g)))
            c.restore()


def pts(ink, xy, r, col, a=1.0, glow=0.5):
    if a < 0.01 or not len(xy):
        return
    q = [skia.Point(float(x), float(y)) for x, y in xy]
    for c, rr, g in ((ink.c, r, 1), (ink.q, r * 2 + 1, glow)):
        if g > 0:
            c.drawPoints(skia.Canvas.PointMode.kPoints_PointMode, q, skia.Paint(Color=pen(col, 1, min(1, a * g)).getColor(), StrokeWidth=rr * 2, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True))


def halo(ink, x, y, r, col, a=1.0):
    """A soft round light."""
    if a < 0.01 or r < 1:
        return
    c = pen(col, 1).getColor() & 0xFFFFFF
    sh = skia.GradientShader.MakeRadial(skia.Point(x, y), r, [int(255 * min(1, a)) << 24 | c, int(90 * min(1, a)) << 24 | c, c], [0, 0.35, 1])
    ink.c.drawCircle(x, y, r, skia.Paint(Shader=sh, AntiAlias=True))


def power(ink, x, y, n, size, col=AMB, a=1.0, seen=None, digit="3", shrink=0.74, glow=0.5):
    """A power tower: n digits, each smaller and higher than the last. seen: how many are there so far. Gives the place of each."""
    out = []
    for i in range(n):
        s = size * shrink ** i
        k = 1 if seen is None else ease(seen, i, 1)
        txt(ink, digit, x, y - 60 * (1 - k), s, col, a * k, glow=glow)
        out.append((x, y, s))
        x += s * 0.47
        y -= s * 0.44
    return out


def stack(ink, x, base, n, h, col=AMB, a=1.0, digit="3", glow=0.4):
    """n equal digits on top of each other, each h high."""
    for i in range(n):
        txt(ink, digit, x, base - h * (i + 0.5), h * 1.36, col, a, glow=glow)


def commas(v):
    return "{:,}".format(round(v))


def arrows(n, last=3):
    return r"3\hspace{-0.12}" + r"\hspace{-0.30}".join([r"\uparrow"] * n) + r"\hspace{-0.12}" + str(last)


def tick(ink, x, y, s, col, a):
    ink.line([(x - s, y), (x - s * 0.25, y + s * 0.8), (x + s, y - s * 0.9)], col, 9, a, 0.8)


def cross(ink, x, y, s, col, a):
    ink.line([(x - s, y - s), (x + s, y + s)], col, 9, a, 0.8)
    ink.line([(x - s, y + s), (x + s, y - s)], col, 9, a, 0.8)


# ---- a cube made of 27 cubes made of 27 cubes...
PXC, STEP = 1200, 0.54
AXES = np.array([[0.866, 0.5], [-0.866, 0.5], [0, -1]])           # x and y come towards us, z goes up


def cube_steps(size):
    """Where the 27 parts of a cube go (screen), back ones first. size: width of a part."""
    k = size * STEP
    order = sorted(itertools.product((-1, 0, 1), repeat=3), key=lambda q: sum(q))
    return [(q, np.array(q) @ AXES * k) for q in order]


SPREAD = 4 * STEP + 1                                             # a cube of 27 is this many times wider than its parts


def make_cubes():
    tints = [AMB, 0xFFA066, ROSE, 0xD77BD6, VIOLET, 0x8FA6FF, ICE, 0xBFDCF0, 0xFFD592]
    out = []
    s = skia.Surface(PXC, PXC)
    c = s.getCanvas()
    c.clear(0)
    r = PXC * 0.32
    sh = skia.GradientShader.MakeRadial(skia.Point(PXC * 0.40, PXC * 0.36), r * 1.5, [0xFFFFF1D2, 0xFFFFC163, 0xFF9A5A1E], [0, 0.45, 1])
    c.drawCircle(PXC / 2, PXC / 2, r, skia.Paint(Shader=sh, AntiAlias=True))
    out.append(s.makeImageSnapshot())
    for lev in range(9):
        s = skia.Surface(PXC, PXC)
        c = s.getCanvas()
        c.clear(0)
        part = PXC / SPREAD
        img = out[-1]
        for q, p in cube_steps(part):
            shade = 0.79 + 0.27 * (sum(q) + 3) / 6
            g = 1 if lev < 2 else shade
            hue = [((tints[min(lev, 8)] >> k & 255) / (tints[max(0, lev - 1)] >> k & 255)) if lev else 1 for k in (16, 8, 0)]
            m = [0] * 20
            for i, v in enumerate(hue):
                m[i * 5 + i] = g * v
            m[18] = 1
            c.drawImageRect(img, skia.Rect.MakeXYWH(PXC / 2 + p[0] - part / 2, PXC / 2 + p[1] - part / 2, part, part),
                            skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(ColorFilter=skia.ColorFilters.Matrix(m)))
        out.append(s.makeImageSnapshot().withDefaultMipmaps())
    return out


def sprite(ink, img, x, y, w, a=1.0, glow=0.2):
    if a < 0.01:
        return
    r = skia.Rect.MakeXYWH(x - w / 2, y - w / 2, w, w)
    q = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    ink.c.drawImageRect(img, r, q, skia.Paint(Alphaf=min(1, a)))
    if glow:
        ink.q.drawImageRect(img, r, q, skia.Paint(Alphaf=min(1, a * glow)))


def grow(ink, x, y, w, z, a=1.0):
    """z = 0: one dot. z = 1: 27 dots. z = 9: all 3^27 of them. In between, we pull back while 26 copies turn up."""
    z = max(0, min(9, z))
    n = min(8, int(z))
    p = z - n
    img = DATA["cubes"][n]
    if p < 1e-4:
        return sprite(ink, img, x, y, w, a)
    k = ease(p, 0, 1)
    part = w * SPREAD ** (1 - k) / SPREAD
    if k > 0.995:
        return sprite(ink, DATA["cubes"][n + 1], x, y, w, a)
    home = (1, 1, 1)                                              # the one we were looking at sits at the front
    steps = cube_steps(part)
    off = dict(steps)[home] * (1 - k)
    for q, d in steps:
        far = 0.12 * (3 - sum(q))
        b = 1 if q == home else ease(p, 0.05 + far * 0.8, 0.35)
        px, py = x + d[0] - off[0], y + d[1] - off[1]
        if abs(px - x) < 1500 and abs(py - y) < 1000:
            sprite(ink, img, px, py, part, a * b, 0.2)
    if k > 0.8:                                                   # settle into the finished picture
        sprite(ink, DATA["cubes"][n + 1], x, y, part * SPREAD, a * (k - 0.8) / 0.195, 0.2)


# ---- cubes of any dimension
def turn(P, turns):
    P = P.copy()
    for i, j, q in turns:
        c, s = math.cos(q), math.sin(q)
        P[:, i], P[:, j] = P[:, i] * c - P[:, j] * s, P[:, i] * s + P[:, j] * c
    return P


def flat2d(P, x, y, size):
    """Perspective, one dimension at a time."""
    while P.shape[1] > 2:
        k = 1 / (1 - P[:, -1] * (0.17 if P.shape[1] == 3 else 0.24))
        P = P[:, :-1] * k[:, None]
    return np.stack([x + P[:, 0] * size, y - P[:, 1] * size], -1)


def load():
    if DATA:
        return
    D = DATA
    D["end"] = DATA_END
    D["towers"] = [last_digits(h, 12) for h in range(2, 14)]
    assert D["end"].endswith("262464195387") and D["towers"][1] == str(TRI)[-12:]
    D["four"], D["five"] = first_digits(6000)
    assert D["four"].startswith("12580142906274913178")
    D["cubes"] = make_cubes()
    D["col"] = {n: colouring(n, 5 - n + 1) for n in (3, 4, 5)}
    e, c, f = D["col"][3]
    assert (len(e), len(D["col"][4][0]), len(D["col"][5][0]), len(f)) == (28, 120, 496, 12)
    rng = np.random.default_rng(4)
    # digits near us, a galaxy of them, and a universe of galaxies
    n = 420
    v = rng.normal(0, 1, (n, 2))
    D["near"] = np.stack([v[:, 0] * 5.5, v[:, 1] * 3.2], -1), rng.integers(0, 10, n), rng.uniform(0.5, 1.2, n)
    r = np.abs(rng.normal(0, 0.42, 5200)) + 0.02
    arm = rng.integers(0, 3, 5200) * 2 * PI / 3
    th = arm + 5.2 * np.log(r + 0.12) + rng.normal(0, 0.28, 5200)
    g = np.stack([r * np.cos(th), r * np.sin(th) * 0.52], -1) + rng.normal(0, 0.012, (5200, 2))
    c, s = math.cos(-0.35), math.sin(-0.35)
    D["galaxy"] = g @ np.array([[c, s], [-s, c]])
    seeds = rng.normal(0, 1, (110, 3))
    seeds *= (rng.uniform(0, 1, 110) ** (1 / 3) / np.linalg.norm(seeds, axis=1))[:, None]
    P = []
    for _ in range(26000):                                         # threads between knots, inside a ball
        a, b = seeds[rng.integers(0, 110, 2)]
        if np.linalg.norm(a - b) < 0.42:
            P.append(lerp(a, b, rng.uniform()) + rng.normal(0, 0.014, 3))
    P = np.array(P)
    D["web"] = P[np.linalg.norm(P, axis=1) < 1][:, :2]
    D["forest"] = [(rng.uniform(-1, 1), rng.uniform(0, 1), int(rng.integers(3, 11)), int(q)) for q in rng.integers(0, 10 ** 6, 330)]


def tree_shape(n, seed):
    rnd = random.Random(seed)
    par = [None] + [rnd.randrange(max(0, i - 3), i) for i in range(1, n)]
    return par, [rnd.randrange(3) for _ in range(n)]


@functools.lru_cache(None)
def tree_layout(par):
    kids = {i: [j for j, p in enumerate(par) if p == i] for i in range(len(par))}
    pos, x = {}, [0.0]

    def go(i, d):
        if not kids[i]:
            pos[i] = (x[0], d)
            x[0] += 1
        else:
            for j in kids[i]:
                go(j, d + 1)
            pos[i] = (sum(pos[j][0] for j in kids[i]) / len(kids[i]), d)
    go(0, 0)
    m = (x[0] - 1) / 2
    return [(pos[i][0] - m, pos[i][1]) for i in range(len(par))]


TREE = (AMB, BLUE, ROSE)


def tree(ink, x, y, par, cols, s, a=1.0, seen=1.0, r=None, lit=(), glow=0.6):
    """Root at the bottom."""
    L = tree_layout(tuple(par))
    n, r = len(par), r or s * 0.22
    p = [(x + u * s, y - d * s) for u, d in L]
    for i in range(1, n):
        k = ease(seen * n, i, 1)
        q = p[par[i]]
        ink.line([q, (lerp(q[0], p[i][0], k), lerp(q[1], p[i][1], k))], WHITE if i in lit and par[i] in lit else GREY, max(1.5, r * (0.5 if i in lit and par[i] in lit else 0.3)), a * k, 0)
    for i in range(n):
        k = ease(seen * n, i, 0.8)
        ink.dot(*p[i], r * k, TREE[cols[i]], a * k, glow)
        if i in lit:
            ink.c.drawCircle(*p[i], r * 1.6, pen(WHITE, 4, a * k))


# ------------------------------------------------------------------ the video
class Film(WK.Wide):
    SCRIPT = SCRIPT
    MUSIC, START, CRF, RATE = "calm", 1.0, 19, 14
    NUMBERS = {tuple(k.split()): v for k, v in {
        "nineteen seventysix": "1976", "nineteen seventyone": "1971", "nineteen seventyseven": "1977", "twenty twentysix": "2026", "a hundred and fifteen thousand": "115,000",
        "a hundred and twenty": "120", "four hundred and ninetysix": "496"}.items()}
    SPOTS = (("a1", "s_open"), ("a3", "s_seven"), ("a4", "s_title"), ("b1", "s_repeat"), ("b4", "s_tower"), ("b6", "s_cubes"), ("c1", "s_four"), ("c2", "s_digits"), ("c3", "s_years"), ("c4", "s_five"), ("c5", "s_atoms"),
             ("c6", "s_universe"), ("d1", "s_arrow"), ("d2", "s_rows"), ("d4", "s_three"), ("d5", "s_climb"), ("d7", "s_ruler"), ("e1", "s_chain"), ("e4", "s_flight"), ("e6", "s_dot"), ("f1", "s_each"), ("f2", "s_pour"),
             ("f4", "s_layers"), ("f5", "s_rings"), ("f7", "s_deep"), ("g1", "s_square"), ("g4", "s_cube"), ("g7", "s_dial"), ("g8", "s_line"), ("h1", "s_wheel"), ("h5", "s_lock"), ("i1", "s_one_more"), ("i2", "s_trees"),
             ("i5", "s_forest"), ("i7", "s_numbers"))

    @property
    def SCENES(self):
        out = []
        for line, f in self.SPOTS:
            first = line[1:] == "1" and line != "a1"
            if first:
                out.append((line, -3.5, "s_card"))
            out.append((line, -0.5 if first else -0.3, f))
        return out

    def s_card(self, ink, u, t):
        nxt = min((k for k in CHAPTERS if self.S[k + "1"] > self.now - 0.6), key=lambda k: self.S[k + "1"])
        ink.text(CHAPTERS[nxt], MID, 480, 120, WHITE, ease(t, 0.3, 0.7))
        q = 320 * ease(t, 0.5, 1.4)
        ink.line([(MID - q, 590), (MID + q, 590)], AMB, 3, 0.9, 0.9)

    def words_on(self, ink, t):
        """Darkens the bottom of the picture so the words can always be read."""
        k = max((window(t, self.S[i], self.E[i] + 0.3, 0.4) for i, *_ in self.lines if self.S[i] - 1 < t < self.E[i] + 1), default=0)
        sh = skia.GradientShader.MakeLinear([skia.Point(0, 890), skia.Point(0, 985)], [0x00060A13, 0xE0060A13])
        ink.c.drawRect(skia.Rect.MakeXYWH(0, 890, W, H - 890), skia.Paint(Shader=sh, Alphaf=k))
        super().words_on(ink, t)

    # ---- 1. the number
    def space(self, ink, z, a=1.0):
        """Digits, then a galaxy of digits, then a universe of galaxies. z: how many times (in powers of e) we have pulled back."""
        x0, y0 = MID, 470
        P, d, size = DATA["near"]
        s = 230 * math.exp(-z)
        k = a * (1 - ease(z, 2.2, 1.6))
        if k > 0.01:
            for (x, y), q, w in zip(P, d, size):
                X, Y, S = x0 + x * s, y0 + y * s, 90 * w * s / 230
                if -80 < X < W + 80 and -80 < Y < H + 80 and S > 2:
                    txt(ink, str(q), X, Y, S, mix(ICE, AMB, (w - 0.5) / 0.7), k * min(1, S / 9) * 0.9, glow=0.4)
        s = 14000 * math.exp(-z)
        k = a * ease(z, 0.7, 1.4) * (1 - ease(z, 6.0, 1.2))
        if k > 0.01:
            q = DATA["galaxy"] * s + (x0, y0)
            m = (np.abs(q[:, 0] - x0) < 1000) & (np.abs(q[:, 1] - y0) < 640)
            hot = np.arange(len(q)) % 5 == 0
            pts(ink, q[m & ~hot], max(0.8, min(2.4, s / 260)), ICE, 0.75 * k, 0.25)
            pts(ink, q[m & hot], max(1.0, min(3.2, s / 200)), AMB, 0.9 * k, 0.5)
            halo(ink, x0, y0, 0.2 * s, 0xFFE6B8, 0.55 * k * (1 - ease(s, 2500, 5000)))
        s = 250000 * math.exp(-z)
        k = a * ease(z, 4.6, 1.2)
        if k > 0.01:
            q = DATA["web"] * s + (x0, y0)
            m = (np.abs(q[:, 0] - x0) < 1000) & (np.abs(q[:, 1] - y0) < 640)
            r = max(0.5, min(2.6, s / 260))
            pts(ink, q[m][::2], r, VIOLET, 0.6 * k, 0.3)
            pts(ink, q[m][1::2], r, ICE, 0.75 * k, 0.3)
            ink.c.drawCircle(x0, y0, s * 1.04, pen(GREY, 2, 0.5 * k * ease(-s, -900, 300)))

    def s_open(self, ink, u, t):
        S, E, now = self.S, self.E, self.now
        run = ease(now, S["a1"] + 1.2, 3.2)
        out = 1 - ease(now, self.at("a2", "atom") - 0.6, 1.4)
        if out > 0:
            x = 3000 * max(0, now - S["a1"] - 1.0) ** 1.5 * 0.12
            for side in (-1, 1):
                for i in range(1, 60):
                    d = i * 74 + (x % 74)
                    if d > 1000 or i * 74 > 2400 * run:
                        break
                    q = DATA["four"][(i + int(x // 74) * side + 500) % 5000]
                    txt(ink, q, MID + side * d, 470, 120, WHITE, out * (1 - d / 1150) * 0.8, glow=0.25)
            txt(ink, "7", MID, 470, lerp(330, 120, run), AMB, ease(now, 0.15, 0.7) * out, glow=0.8)
        k = ease(now, self.at("a2", "digit") - 0.2, 1.6)
        if k > 0:
            b = self.at("a2", "every") - 0.2
            z = 11.2 * max(0, (now - b) / (E["a2"] + 4.7 - b)) ** 0.85
            self.space(ink, z, k)

    def s_seven(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        stop, D = at("a3", "digit.") + 0.2, DATA["end"]
        left = max(0, stop - now)
        shift = 60 * left ** 1.6
        gold = ease(now, at("a3", "seven.") - 0.35, 0.5)
        for i in range(24):
            n = i + int(shift)
            x = 1600 - (i - shift % 1) * 92
            if -80 < x < W + 80:
                last = i == 0 and shift < 0.02
                blur = min(1, left * 1.2)
                for j in range(3 if blur > 0.1 else 1):
                    txt(ink, D[-1 - n % 390], x - j * 26 * blur, 470, 150, mix(WHITE, AMB, gold) if last else WHITE,
                        ease(t, 0, 0.6) * (0.35 + 0.35 * (j == 0)) * (1 - i / 26) if not last else 1, glow=0.9 * gold if last else 0.1)
        if gold:
            q = 1 + 0.25 * math.sin(min(1, (now - at("a3", "seven.") + 0.35) / 0.6) * PI)
            txt(ink, "7", 1600, 470, 150 * q, AMB, gold, glow=1)
            ink.line([(1555, 575), (1645, 575)], AMB, 6, gold, 1)

    def s_title(self, ink, u, t):
        S, E, now = self.S, self.E, self.now
        k = ease(now, self.at("a4", "Graham's") - 0.3, 1.0)
        out = 1 - ease(now, self.at("a4", "start") - 0.4, 0.7)
        pts(ink, DATA["web"][::3] * 900 + (MID, 460), 1.3, VIOLET, 0.35 * k * out, 0.2)
        txt(ink, "A Number Too Big", MID, 380, 170, WHITE, k * out, glow=0.15)
        txt(ink, "for the Universe", MID, 580, 170, AMB, ease(now, self.at("a4", "Graham's") + 0.3, 1.0) * out, glow=0.4)
        q = ease(now, self.at("a4", "three") - 0.15, 0.5)
        txt(ink, "3 × 3", MID, 470, lerp(200, 260, ease(now, self.at("a4", "three"), 5)), AMB, q, glow=0.7)

    # ---- 2. three threes
    def s_repeat(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        x, y, d = MID, 560, 150
        rep = ease(now, at("b1", "repeat") - 0.1, 0.8)
        two, three = at("b2", "Repeat"), S["b3"] - 0.1
        cube = ease(now, at("b3", "three", 2) - 0.2, 0.9)
        flat = 1 - ease(now, at("b3", "three", 2) - 0.3, 0.5)
        sq = ease(now, at("b2", "multiplying.") - 0.3, 0.9)
        for j in range(3):                                        # a dot, three dots, nine dots
            for i in range(3):
                a = (1 if j == 1 else sq) * (1 if i == 1 else ease(rep, 0, 0.3)) * flat * ease(t, 0, 0.6)
                ink.dot(x + (i - 1) * d * rep, y + (j - 1) * d * (sq if j != 1 else 0), 42, AMB, a, 0.25)
        if cube > 0:
            grow(ink, x, y, 620, 1.0, cube)
        b2, b3 = S["b2"] - 0.2, S["b3"] - 0.1
        fold = ease(now, at("b2", "multiplying.") - 0.2, 0.7)
        k = window(now, b2, b3 + 0.2, 0.4)
        txt(ink, "3 + 3 + 3", MID, 190, 150, WHITE, k * (1 - fold))
        txt(ink, "3 × 3" + (" = 9" if now > at("b2", "nine.") - 0.1 else ""), MID, 190, 150, WHITE, k * fold)
        fold = ease(now, at("b3", "powers.") - 0.2, 0.7)
        k = ease(now, b3 + 0.2, 0.4)
        txt(ink, "3 × 3 × 3", MID, 190, 150, WHITE, k * (1 - fold))
        if fold > 0:
            power(ink, MID - 130, 200, 2, 170, WHITE, k * fold, glow=0.2)
            txt(ink, "= 27", MID + 20, 200, 150, WHITE, k * ease(now, at("b3", "twenty-seven.") - 0.2, 0.4), 0)

    def s_tower(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        seen = 1 + 2 * ease(now, at("b4", "powers?") - 0.3, 1.9)
        f = ease(now, at("b5", "twenty-seven.") - 0.3, 0.8)       # the top two become 27
        x, y, s = 760, 560, 420
        P = power(ink, x, y, 3, s, AMB, 0, glow=0)
        for i, (px, py, ps) in enumerate(P):
            k = ease(seen, i, 1)
            hot = 0.5 if i == 0 else 0.6
            if i == 0:
                txt(ink, "3", px, py, ps, AMB, ease(t, 0, 0.5), glow=hot)
            else:
                lift = window(now, at("b5", "Three") - 0.1, at("b5", "So"), 0.4)
                txt(ink, "3", px, py - 70 * (1 - k), ps * (1 + 0.08 * lift), mix(AMB, WHITE, lift), k * (1 - f), glow=hot + 0.4 * lift)
        txt(ink, "27", P[1][0] + 60, P[1][1], 250, WHITE, f, glow=0.5)
        down = window(now, at("b5", "top") - 0.2, at("b5", "Three"), 0.4)
        ink.arrow(1330, 190, 1330, 190 + 420 * ease(now, at("b5", "top") - 0.1, 1.0), ICE, 5, down, 28)

    def s_cubes(self, ink, u, t):
        S, E, now = self.S, self.E, self.now
        go, stop = E["b6"] - 0.9, S["b7"] - 0.5
        z = 1 + 8 * max(0, min(1, (now - go) / (stop - go)))
        side = ease(now, S["b7"] - 0.3, 1.0)
        grow(ink, lerp(590, 570, side), 480, 800, z, ease(t, 0, 0.6))
        sh = skia.GradientShader.MakeLinear([skia.Point(960, 0), skia.Point(1130, 0)], [0x00060A13, 0xEE060A13])
        ink.c.drawRect(skia.Rect.MakeXYWH(960, 0, W - 960, H), skia.Paint(Shader=sh, Alphaf=ease(t, 0, 0.6)))
        n = 27 ** z if z < 9 else TRI
        power(ink, 1270, 330, 3, 190, AMB, side, glow=0.6)
        s = commas(n) if z < 9 else commas(TRI)
        txt(ink, s, 1430, lerp(480, 560, side), lerp(110, 104, side) if len(s) > 9 else 130, WHITE, ease(t, 0.2, 0.6), glow=0.2)
        ink.text("dots", 1430, lerp(590, 660, side), 60, GREY, ease(t, 0.2, 0.6))

    # ---- 3. out of room
    def s_four(self, ink, u, t):
        now = self.now
        drop = ease(now, self.at("c1", "three") - 0.45, 0.6)
        power(ink, 760, 600, 4, 400, AMB, ease(t, 0, 0.5), 3 + drop)

    def page(self, ink, D, off, size, top, bot, a, col=WHITE, x0=90, x1=1830):
        """Rows and rows of digits rolling upwards."""
        f = serif(size)
        w = f.measureText("0")
        n, h = int((x1 - x0) / w), size * 1.22
        first = int(off)
        for r in range(int((bot - top) / h) + 2):
            y = top + (r - off % 1) * h
            k = min(1, max(0, (y - top) / 90), max(0, (bot - y) / 90)) if off > 0.01 or r else 1
            if 0.02 < k <= 1:
                i = (first + r) * n % (len(D) - n)
                ink.c.drawString(D[i:i + n], x0, y + size, f, fill(col, a * k))
        return n

    def s_digits(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        k = ease(now, S["c2"] + 0.2, 0.7)
        power(ink, 110, 190, 4, 130, AMB, ease(t, 0, 0.4), glow=0.5)
        long = max(0, now - at("c2", "long") + 0.6)
        self.page(ink, DATA["four"], 0.55 * long ** 2.1, 62, 250, 930, 0.75 * k)
        q = ease(now, at("c2", "three") - 0.4, 0.6)
        txt(ink, "3,638,334,640,025 digits long", 1110, 165, 110, WHITE, q, glow=0.3)

    def s_years(self, ink, u, t):
        now, at = self.now, self.at
        x0, x1, y = 1760, 160, 560
        g = ease(t, 0, 0.8)
        X = lambda yr: lerp(x0, x1, yr / 115292)
        ink.line([(x0, y), (lerp(x0, x1, g), y)], GREY, 4, 0.7, 0)
        go = at("c3", "without") - 0.2
        k = ease(now, go, at("c3", "years.") - go)
        for yr, s, dy, al in ((0, "today", 80, 0.5), (4500, "the pyramids", -130, 0.5), (20000, "the coldest part of the ice age", 80, 0.8), (115000, "the last ice age begins", 80, 0.05)):
            v = ease(k, yr / 115292 - 0.02, 0.05) if yr else g
            ink.line([(X(yr), y - 22), (X(yr), y + 22)], WHITE, 5, v, 0.4)
            if yr == 4500:
                ink.line([(X(yr), y - 22), (X(yr), y - 95)], GREY, 2.5, v * 0.7, 0)
                ink.line([(X(yr) - 55, y - 170), (X(yr), y - 260), (X(yr) + 55, y - 170)], AMB, 4, v, 0.6, close=True)
            ink.text(s, X(yr), y + dy, 46, WHITE, v, al)
        ink.line([(x0, y), (X(115292 * k), y)], AMB, 8, 1, 0.8)
        ink.dot(X(115292 * k), y, 17, AMB, g)
        txt(ink, commas(round(115292 * k, -2) if k < 1 else 115000) + " years", MID, 250, 150, WHITE, g, glow=0.2)
        i = int(max(0, now - self.S["c3"]))
        txt(ink, DATA["four"][i], MID, 800, 130 * (1 + 0.2 * max(0, 1 - 4 * ((now - self.S["c3"]) % 1))), ICE, g, glow=0.6)

    def s_five(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        drop = ease(now, at("c4", "fifth") - 0.1, 0.6)
        up = ease(now, at("c4", "Now") - 0.2, 0.8)
        power(ink, lerp(740, 110, up), lerp(620, 190, up), 5, lerp(400, 130, up), AMB, ease(t, 0, 0.4), 4 + drop)
        q = ease(now, at("c4", "number") - 0.3, 0.6)
        ink.text("the number of digits is", 520, 165, 86, WHITE, q, 0)
        self.page(ink, DATA["five"], 0.9 * max(0, now - at("c4", "number")) ** 2, 62, 250, 930, 0.75 * q, AMB)

    def s_atoms(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        ink.text("atoms in the universe we can see", MID, 200, 72, GREY, ease(t, 0.1, 0.6))
        n = int(81 * ease(now, at("c5", "one") - 0.1, at("c5", "after") - at("c5", "one") + 0.4))
        s = "1" + "0" * 80
        for r in range(2):
            q = s[r * 41:min(n, (r + 1) * 41)]
            if q:
                txt(ink, q, 960 - serif(80).measureText("0" * 41) / 2, 420 + r * 115, 80, WHITE, 1, 0, 0.3)
        txt(ink, "81 digits", MID, 760, 130, AMB, ease(now, at("c5", "eighty-one") - 0.3, 0.5), glow=0.6)

    def s_universe(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        small = ease(now, at("c7", "barely") - 0.4, 3.2)
        r = lerp(360, 5, small)
        x, y = lerp(1330, 1330, small), lerp(480, 480, small)
        a = ease(t, 0, 0.7)
        pts(ink, DATA["web"][::2] * r + (x, y), max(0.7, r / 240), VIOLET, 0.7 * a, 0.4)
        pts(ink, DATA["web"][1::2] * r + (x, y), max(0.7, r / 240), ICE, 0.8 * a, 0.4)
        ink.c.drawCircle(x, y, r * 1.05, pen(WHITE, 2.5, 0.6 * a))
        ink.text("the whole universe we can see", x, y + r + 60, 46, GREY, a)
        out = ease(now, at("c6", "universe.") - 0.2, 0.5)
        k = 1 - ease(now, at("c7", "barely") - 0.2, 1.0)
        power(ink, 250, 620, 5, 330, AMB, a * k, glow=0.6)
        if k < 1:                                                 # the tower never stops
            q = (1 - k)
            for i in range(26):
                txt(ink, "3", 520, 900 - i * 105 + (now * 60) % 105, 140, AMB, q * min(1, max(0, (900 - i * 105 + 60) / 300)) if i else 0, glow=0.5)
        halo(ink, x, y, r * 1.6, ROSE, 0.25 * out * k)

    # ---- 4. arrows
    def s_arrow(self, ink, u, t):
        now, at = self.now, self.at
        k = ease(now, at("d1", "Arrows.") - 0.35, 0.8)
        if k < 1:
            self.page(ink, DATA["four"], 0.45 * t, 62, 30, 930, 0.3 * ease(t, 0, 0.5) * (1 - k))
        ink.arrow(MID, 720, MID, 720 - 500 * k, AMB, 20, min(1, k * 3), 90, 0.7)

    def s_rows(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        big = ease(now, S["d3"] - 0.4, 0.8)
        rows = ((at("d2", "One"), arrows(1), 2, 210), (at("d2", "Two"), arrows(2), 3, 480), (at("d2", "tall"), arrows(2, 4), 4, 760))
        for i, (b, m, n, y) in enumerate(rows):
            k = ease(now, b - 0.2, 0.7)
            a = k * (1 - big if i != 1 else 1)
            Y = lerp(y, 380, big) if i == 1 else y
            hot = i > 0 and now > at("d2", "second")
            ink.tex(m, lerp(560, 330, big) if i == 1 else 560, Y, 170, WHITE, a, k * 1.2)
            ink.text("=", lerp(900, 640, big) if i == 1 else 900, Y, 120, GREY, a)
            power(ink, lerp(1080, 760, big) if i == 1 else 1080, Y + 25, n, 170, AMB, a, glow=0.5)
            if hot and i > 0:
                g = ease(now, at("d2", "second") + 0.1, 0.5) * a * (1 - big)
                gs, wide, *_ = typeset(m)
                ink.c.drawCircle(560 + (gs[-1][2] + 25 - wide / 2) * 1.7, Y - 5, 72, pen(ICE, 5, g))
                ink.text("%d high" % n, 1420, Y, 66, ICE, g * ease(now, at("d2", "tall") - 0.2, 0.5), 0)
        q = ease(now, at("d3", "seven") - 0.2, 0.7)
        ink.text("=", 1130, 380, 120, GREY, q)
        txt(ink, commas(TRI), MID, 660, 190, WHITE, q, glow=0.3)

    def s_three(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        k = ease(now, S["d4"], 0.6)
        ink.tex(arrows(3), 480, 400, 200, WHITE, k, 1.3 * k)
        ink.text("one tower of threes,", 480, 620, 66, GREY, ease(now, at("d4", "single") - 0.2, 0.5))
        q = ease(now, at("d4", "seven") - 0.2, 0.6)
        txt(ink, commas(TRI), 480, 715, 96, AMB, q, glow=0.4)
        ink.text("threes tall", 480, 810, 66, GREY, q)
        b = at("d4", "single") - 0.4
        n = 26 * max(0, now - b)
        h = lerp(150, 34, ease(now, b, 3.5))
        for i in range(int(min(n, 40))):
            y = 900 - h * (i + 0.5)
            if y > -80:
                txt(ink, "3", 1370, y, h * 1.36, AMB, min(1, (y + 80) / 300), glow=0.4)

    def height(self, t):
        """Kilometres above the ground, t = 0..1 of the climb."""
        return 10 ** lerp(-3.4, math.log10(SUN_KM), t)

    def s_climb(self, ink, u, t):
        S, E, now = self.S, self.E, self.now
        go, stop = E["d5"] - 0.6, S["d6"] + 0.2
        q = max(0, min(1, (now - go) / (stop - go)))
        km = self.height(q ** 0.92) if q > 0 else 0
        lg = math.log10(max(km, 1e-6))
        sky = (1 - ease(lg, 0.7, 1.2)) * ease(t, 0, 0.8)
        if sky > 0.01:
            sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 950)], [0xFF16386B, 0xFF4F86BD])
            ink.c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh, Alphaf=0.85 * sky))
        rng = np.random.default_rng(2)
        far = ease(lg, 1.2, 1.4)
        if far > 0:                                               # stars
            xy = rng.uniform(0, 1, (500, 2)) * (W, 960)
            pts(ink, xy, 1.3, WHITE, 0.55 * far, 0.1)
        # clouds go past between 0.3 and 12 km
        for i in range(46):
            at_ = lerp(-0.7, 1.05, i / 45)
            y = 470 + (lg - at_) * 2300
            if -300 < y < 1300:
                x = rng.uniform(-100, 2000)
                x = (x + 563 * i) % 2100 - 90
                for j in range(15):
                    rr = 70 + 75 * abs(math.sin(j * 2.3 + i)) * math.sin(PI * (j + 1) / 16)
                    cx, cy = x + (j - 7) * 34, y - 0.35 * rr + 12 * math.sin(j * 1.7 + i)
                    v = 0.17 * sky
                    sh = skia.GradientShader.MakeRadial(skia.Point(cx, cy), rr, [int(255 * v) << 24 | 0xE4EEFA, int(130 * v) << 24 | 0xE4EEFA, 0xE4EEFA], [0, 0.55, 1])
                    ink.c.drawCircle(cx, cy, rr, skia.Paint(Shader=sh, AntiAlias=True))
        ground = 930 + max(0, lg + 3.4) * 420
        if ground < 1300:
            ink.c.drawRect(skia.Rect.MakeXYWH(0, ground, W, 900), fill(0x10231C, ease(t, 0, 0.6)))
            ink.line([(0, ground), (W, ground)], 0x6FBF8F, 5, ease(t, 0, 0.6), 0.5)
        # the Earth below us, shrinking
        e = ease(lg, 1.3, 0.9)
        earth = 0
        if e > 0 and lg < 7.2:
            R = min(9000, 6371 / max(km, 1) * 900) + 5
            earth = lerp(880, 760, ease(lg, 1.6, 3)) + 330 * (1 - e) + 330 * ease(lg, 5.9, 1.2)
            y = earth + R
            a = e * (1 - ease(lg, 6.6, 0.8))
            sh = skia.GradientShader.MakeRadial(skia.Point(MID - R * 0.3, y - R * 0.35), R * 1.3, [0xFF7CC4FF, 0xFF2A6FB8, 0xFF081C3C], [0, 0.45, 1])
            ink.c.drawCircle(MID, y, R, skia.Paint(Shader=sh, AntiAlias=True, Alphaf=a))
            ink.q.drawCircle(MID, y, R + 6, pen(ICE, 14, 0.5 * a))
        # the Moon drifts by
        m = lg - math.log10(384400)
        if abs(m) < 1.0:
            r = 95 * math.exp(-abs(m) * 0.9)
            y = 420 + m * 900
            sh = skia.GradientShader.MakeRadial(skia.Point(1420 - 30, y - 30), r * 1.5, [0xFFE8E8EC, 0xFF9A9DA8, 0xFF3C404C], [0, 0.5, 1])
            ink.c.drawCircle(1420, y, r, skia.Paint(Shader=sh, AntiAlias=True))
            ink.text("the Moon", 1420 + r + 30, y, 46, GREY, 1, 0)
        # the Sun
        s = ease(lg, 6.6, SUN_KM and math.log10(SUN_KM) - 6.6)
        sun = lerp(-500, 200, s)
        if s > 0:
            flick = 1 + 0.015 * math.sin(now * 5)
            halo(ink, MID, sun, 1000 * s * flick, 0xFF8A2C, 0.45 * s)
            halo(ink, MID, sun, 520 * s * flick, 0xFFB95A, 0.8 * s)
            ink.dot(MID, sun, 215 * s, 0xFFE3A0, 1, 0.12)
        # the tower: threes, then a streak
        speed = 0 if q <= 0 else min(1, (lg + 3.4) / 2.4)
        roll = 95 * 9 * max(0, now - go) ** 1.5
        a = ease(t, 0, 0.5)
        solid = ease(lg, -1.2, 1.6)
        top = sun + 205 * s if s > 0 else -100
        base = min(1080, ground, earth if earth else 1e9)
        w = lerp(34, 5, ease(lg, 0.5, 4))
        if solid > 0:
            ink.line([(MID, base), (MID, top)], AMB, w, 0.75 * solid * a, 0.35)
        k = a * (1 - ease(lg, 0.3, 1.8))
        size = lerp(130, 60, ease(lg, 0, 3))
        for i in range(-1, 24):
            y = ground - size * 0.73 * (i + 0.5) if roll < 1 else 1000 - size * 0.73 * (i + 0.5) + roll % (size * 0.73)
            if -90 < y < min(ground - 20, 1140) and k > 0.02:
                txt(ink, "3", MID, y, size, AMB, k, glow=0.4 * (1 - 0.8 * speed))
                for j in range(1, int(4 * speed) + 1):
                    txt(ink, "3", MID, y + j * 9 * speed, size, AMB, k * 0.22, glow=0)
        side = ease(now, go + 0.2, 0.5)
        if km < 0.001 or km < 1:
            s_ = "%.0f m" % (km * 1000) if km >= 0.01 else "%.1f m" % (km * 1000)
        else:
            s_ = commas(km if q < 1 else SUN_KM) + " km"
        txt(ink, s_, 130, 700, 110 if len(s_) < 15 else 92, WHITE, side, 0, 0.3)
        ink.text("2 cm", 1130, 850, 60, WHITE, ease(t, 0.6, 0.5) * (1 - side), 0)
        ink.line([(1095, ground - 95), (1095, ground)], WHITE, 4, ease(t, 0.6, 0.5) * (1 - side), 0.3)
        txt(ink, "the Sun", 1330, 430, 120, AMB, ease(now, self.at("d6", "Sun.") - 0.3, 0.5), 0, 0.5)

    def s_ruler(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        h = 150
        fall = 1 - ease(t, 0, 1.7)
        dy = -3400 * fall ** 2
        g = 900 - dy * 0.5
        ink.line([(0, g), (W, g)], 0x6FBF8F, 5, 1, 0.5)
        fifth = ease(now, at("d7", "fifth") - 0.2, 0.6)
        for i in range(-14, 26):
            y = 900 - h * (i + 0.5) + (dy % h if fall > 0.01 else 0)
            if -90 < y < g - 20 and (i >= 0 or fall > 0.01):
                past = fifth if i >= 5 else 0
                txt(ink, "3", MID, y, h * 1.36, mix(AMB, 0x4A5268, past * 0.8), 1, glow=0.4 * (1 - past))
        r = ease(now, at("d7", "ten") - 0.4, 0.8)
        x = 1180
        ink.line([(x, 900), (x, 900 - 5 * h * r)], WHITE, 5, 1, 0.4)
        for i in range(11):
            k = ease(r, i / 11, 0.08)
            ink.line([(x, 900 - i * h / 2), (x + (44 if i % 5 == 0 else 24), 900 - i * h / 2)], WHITE, 4, k, 0.2)
        txt(ink, "10 cm", x + 80, 150, 110, WHITE, ease(r, 0.8, 0.2), 0, 0.4)
        ink.text("out of universe", 780, 150, 72, ROSE, fifth, 1)
        ink.line([(800, 150), (900, 150)], ROSE, 4, fifth, 0.6)

    # ---- 5. four arrows
    def s_chain(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        k = ease(t, 0.1, 0.8)
        up = ease(now, S["e2"] - 0.4, 0.8)
        ink.tex(arrows(4), MID, lerp(450, 90, up), lerp(260, 110, up), WHITE, k, 1.3 * k)
        base = 730
        ink.line([(60, base), (1860, base)], GREY, 2.5, 0.5 * up, 0)
        a = ease(now, at("e2", "three") - 0.2, 0.5)
        txt(ink, "3", 170, base + 75, 110, AMB, a, glow=0.5)
        ink.text("start", 170, base + 160, 44, GREY, a)
        b = ease(now, at("e2", "tower") - 0.2, 1.2)
        for i in range(3):
            txt(ink, "3", 640, base - 95 * (i + 0.5), 125, AMB, ease(b, i / 4, 0.4), glow=0.5)
        self.hop(ink, 200, base + 20, 560, base - 140, ease(now, at("e2", "tower") - 0.3, 0.7))
        c = ease(now, at("e2", "seven") - 0.3, 0.6)
        txt(ink, commas(TRI), 640, base + 75, 74, AMB, c, glow=0.5)
        ink.text("3 high", 740, base - 150, 50, ICE, b, 0)
        d = ease(now, at("e3", "height") - 0.4, 0.9)
        self.hop(ink, 880, base + 20, 1320, base - 230, d)
        top = lerp(base, 210, ease(now, at("e3", "tower.") - 0.8, 1.6))
        if d > 0:
            sun = ease(now, at("e3", "Sun.") - 0.5, 0.8)
            n = int((base - top) / 24)
            for i in range(n):
                txt(ink, "3", 1380, base - 24 * (i + 0.5), 32, AMB, 1, glow=0.4)
            halo(ink, 1380, 210, 190 * sun, 0xFFB14D, 0.9 * sun)
            ink.dot(1380, 210, 46 * sun, 0xFFF3CF, sun, 0.8)
            ink.text(commas(TRI), 1440, 470, 50, ICE, d, 0)
            ink.text("high", 1440, 530, 50, ICE, d, 0)

    def hop(self, ink, x0, y0, x1, y1, k, a=1.0):
        """An answer jumps along to become the next height."""
        if k <= 0:
            return
        q = np.linspace(0, 1, 40)[:max(2, int(40 * k)), None]
        P = (1 - q) ** 2 * np.array([x0, y0]) + 2 * q * (1 - q) * np.array([x0 + 0.12 * (x1 - x0), y1]) + q ** 2 * np.array([x1, y1])
        ink.line(P, ICE, 5, a, 0.7)
        if k > 0.95:
            ink.arrow(x1 - 24, y1, x1, y1, ICE, 5, a, 26)

    def s_flight(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        fly = max(0, now - at("e4", "next.") + 0.5)
        slow = ease(now, S["e5"] - 0.2, 1.5)
        T = S["e5"] - at("e4", "next.") + 0.5
        f = lambda s: 0.25 * s + 0.16 * s ** 2.1
        cam = f(min(fly, T)) + max(0, fly - T) * 1.2
        vx, vy, a = 1500, 560, ease(t, 0, 0.7)
        ink.line([(vx, vy), (-900, 1500)], GREY, 2.5, 0.35 * a, 0)
        first = int(cam)
        for i in range(first + 90, first - 1, -1):
            z = i - cam + 0.55
            if z < 0.12:
                continue
            k = 1 / z
            x, y = vx - 900 * k, vy + 230 * k
            if x < -700:
                continue
            fog = min(1, 7 / z) * min(1, (z - 0.12) * 5) * a
            is_sun = i == 1 or (slow > 0 and i == first + 3 + (0 if fly < T else 0) and False)
            ink.line([(x, y), (x, -60)], AMB, max(1.2, 26 * k), fog, 0.35 if z < 14 else 0.2)
            if 18 * k > 3:
                for j in range(int(min(60, 12 / k + 4))):
                    yy = y - 70 * k * (j + 0.5)
                    if yy < -60:
                        break
                    txt(ink, "3", x, yy, 92 * k, AMB, fog, glow=0.2)
            ink.dot(x, y, 9 * k + 1, WHITE, fog, 0.5)
            zz = z + 1                                            # the answer flies on to the next one
            x2, y2 = vx - 900 / zz, vy + 230 / zz
            q = np.linspace(0, 1, 16)
            hop = np.stack([x + (x2 - x) * q, y + (y2 - y) * q + np.sin(q * PI) * 90 * k], -1)
            ink.line(hop, ICE, max(1, 7 * k), fog * 0.8, 0.5)
        halo(ink, vx, vy, 130, 0xFFE2B0, 0.6 * a * ease(now, S["e4"] + 3, 3))
        q = ease(now, at("e5", "answer") - 0.3, 0.6)
        if q > 0:
            ink.c.drawRect(skia.Rect.MakeWH(W, H), fill(BG, 0.88 * q))
            ink.text("number of steps", 560, 300, 84, GREY, q)
            ink.text("=", 560, 430, 100, GREY, q)
            ink.text("the answer to this tower", 560, 560, 84, WHITE, q)
            ink.arrow(1040, 560, 1270, 560, WHITE, 5, q, 28)
            for i in range(int(25)):
                txt(ink, "3", 1400, 880 - 26 * (i + 0.5), 35, AMB, q, glow=0.5)
            halo(ink, 1400, 200, 220, 0xFFB14D, 0.9 * q)
            ink.dot(1400, 200, 52, 0xFFF3CF, q, 0.8)

    def s_dot(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        k = ease(now, S["e6"], 1.7)
        rng = np.random.default_rng(8)
        if k < 1:
            for i in range(60):
                x, h = rng.uniform(100, 1820), rng.uniform(300, 1000)
                q = ease(k, rng.uniform(0, 0.4), 0.6)
                X = lerp(x, MID, q)
                ink.line([(X, lerp(900, 480, q)), (X, lerp(900 - h, 480, q))], AMB, 4, (1 - q) * ease(t, 0, 0.4), 0.7)
        beat = 1 + 0.06 * math.sin(now * 3)
        halo(ink, MID, 480, 170 * k * beat, AMB, 0.6 * k)
        ink.dot(MID, 480, 30 * k, 0xFFE9C4, 1 if k > 0 else 0, 0.8)
        g = ease(now, at("e6", "g") - 0.2, 0.6)
        ink.tex("g_1", MID, 700, 170, AMB, g)
        away = ease(now, S["e7"], 8)
        ink.text("not even close", MID, 210, 80, GREY, ease(now, at("e7", "even") - 0.2, 0.6))

    # ---- 6. sixty-four steps
    def s_each(self, ink, u, t):
        now, at = self.now, self.at
        for i, (w, n) in enumerate((("One", 0), ("Two", 0), ("Three", 0), ("Four", 0))):
            k = ease(now, at("f1", w, n) - 0.2, 0.6)
            y = 180 + i * 200
            ink.tex(arrows(i + 1), 470, y, 150, WHITE, k, 1.3 * k)
            ink.text("=", 860, y, 100, GREY, k)
            if i == 0:
                txt(ink, "27", 980, y, 120, AMB, k, 0, 0.5)
            elif i == 1:
                txt(ink, commas(TRI), 980, y, 100, AMB, k, 0, 0.5)
            elif i == 2:
                halo(ink, 1600, y, 110, 0xFFB14D, k)
                ink.dot(1600, y, 34, 0xFFF3CF, k, 0.8)
                ink.line([(980, y), (lerp(980, 1570, k), y)], AMB, 9, k, 0.9)
            else:
                ink.tex("g_1", 1040, y, 140, AMB, k)

    def s_pour(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        k = ease(now, at("f2", "two,") - 0.3, 0.7)
        go = at("f3", "arrows.") - 0.5
        p = max(0, now - go)
        out = 1 - ease(now, go, 0.5)
        ink.tex("g_2=" + arrows(5), MID, 460, 220, WHITE, ease(now, S["f2"] + 0.3, 0.5) * out)
        x = ease(now, at("f2", "don't") - 0.1, 0.4) * out
        ink.line([(560, 620), (lerp(560, 1440, x), lerp(620, 300, x))], ROSE, 12, x, 0.8)
        n = int(3 * p + 26 * p ** 2.4)
        if p > 0:
            rows = 1 + 2 * int(min(4, p * 1.5))
            s = 120
            col = 0
            for r in sorted(range(-4, 5), key=abs):
                for c in range(17):
                    if col >= n:
                        break
                    x, y = 208 + c * 94, 470 + r * 104
                    kk = ease(n - col, 0, 6)
                    if -60 < y < 960:
                        ink.arrow(x, y + 38, x, y - 38 * kk, mix(AMB, ROSE, abs(r) / 5), 7, 0.95, 30, 0.35)
                    col += 1
            txt(ink, "3", 100, 470, 170, WHITE, 1, glow=0.3)
            txt(ink, "3", 1820, 470, 170, WHITE, 1, glow=0.3)
            q = ease(now, S["f3"] + 2.0, 0.6)
            ink.c.drawRoundRect(skia.Rect.MakeXYWH(MID - 330, 370, 660, 200), 30, 30, fill(BG, 0.88 * q))
            ink.tex(r"g_1\ \mathrm{arrows}", MID, 470, 130, AMB, q)

    def s_layers(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        begin = (S["f4"] - 2, S["f4"] - 1.8, at("f4", "three") - 0.2, at("f4", "four") - 0.2)
        roll = ease(now, S["f4"] + 3.4, 1.6) * 0
        for i in range(4):
            k = ease(now, begin[i], 0.7)
            y = 830 - i * 225
            if i == 0:
                ink.tex("g_1=" + arrows(4), MID, y, 110, AMB, k * ease(t, 0, 0.5))
                continue
            w = 330 + i * 100
            ink.tex("g_%d=3" % (i + 1), MID - w - 20, y, 96, WHITE, k, align=1.0)
            txt(ink, "3", MID + w + 45, y, 110, WHITE, k)
            m = 13 + i * 5
            for j in range(m):
                x = lerp(MID - w + 20, MID + w - 20, j / (m - 1))
                a = k * ease(now, begin[i] + 0.02 * abs(j - m / 2), 0.4)
                ink.arrow(x, y + 34, x, y - 34, mix(AMB, ROSE, i / 4), 5, a, 24, 0.3)
            b = y + 62
            ink.line([(MID - w, b), (MID - w, b + 18), (MID + w, b + 18), (MID + w, b)], ICE, 3.5, k, 0.3)
            ink.line([(MID, b + 18), (MID, b + 40)], ICE, 3.5, k, 0.3)
            ink.tex(r"g_%d\ \mathrm{arrows}" % i, MID + 60, b + 52, 52, ICE, k, align=0)

    def rings(self, ink, n, a=1.0, R=400, x=MID, y=475, label=True):
        """n rings of arrows, the newest one at radius R. n may be a fraction."""
        top = int(math.ceil(n))
        ratio = 1.30
        for i in range(top, max(0, top - 19), -1):
            r = R * ratio ** (i - n)
            if r < 5:
                break
            new = ease(n - i + 1, 0, 0.8)
            m = 48 if r > 60 else 24
            col = mix(mix(AMB, ROSE, 0.5 - 0.5 * math.cos(i * 0.55)), VIOLET, 0.5 - 0.5 * math.cos(i * 0.21))
            h = r * 0.115
            tw = i * 0.13 + self.now * 0.05 * (1 if i % 2 else -1)
            th = np.arange(m) / m * 2 * PI + tw
            c, s = np.cos(th), np.sin(th)
            p = skia.Path()
            for u, v in zip(c, s):
                q = lambda d, e: (x + u * (r + d) - v * e, y + v * (r + d) + u * e)
                p.moveTo(*q(-h * 0.9, 0))
                p.lineTo(*q(h * 0.9, 0))
                p.moveTo(*q(h * 0.35, -h * 0.4))
                p.lineTo(*q(h * 0.9, 0))
                p.lineTo(*q(h * 0.35, h * 0.4))
            ink.path(p, col, max(1, r * 0.013), a * new, 0.4 if r > 60 else 0.6)
            ink.c.drawCircle(x, y, r * 0.88, pen(col, max(0.8, r * 0.004), 0.5 * a * new))
        halo(ink, x, y, 40, 0xFFF0D0, a)

    def s_rings(self, ink, u, t):
        S, E, now = self.S, self.E, self.now
        go, stop = E["f5"] - 0.7, S["f6"] - 1.0
        q = max(0, min(1, (now - go) / (stop - go)))
        n = lerp(4, 64, 0.35 * q + 0.65 * q ** 2 if q < 1 else 1) if q < 1 else 64
        n = 4 + 60 * (0.25 * q + 0.75 * (3 * q ** 2 - 2 * q ** 3))
        k = ease(t, 0, 0.6)
        end = ease(now, self.at("f6", "Graham's") - 0.3, 0.8)
        self.rings(ink, n, k * (1 - 0.45 * end), lerp(360, 400, end), lerp(820, MID, end))
        i = min(64, int(n + 0.2))
        ink.tex("g_{%d}" % i, 1580, 470, 230, AMB, k * (1 - end), align=0.5)
        if end > 0:
            sh = skia.GradientShader.MakeRadial(skia.Point(MID, 475), 420, [0xF0060A13, 0xD0060A13, 0x00060A13], [0, 0.6, 1])
            ink.c.drawCircle(MID, 475, 420, skia.Paint(Shader=sh, Alphaf=end))
            ink.tex("g_{64}", MID, 430, 260, AMB, end, glow=0.2)
            ink.text("Graham's number", MID, 640, 76, WHITE, end)

    def s_deep(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        P = (("Graham's number", 150, S["f7"] - 0.2), ("how many digits it has", 118, at("f7", "digits") - 0.4), ("how many digits that number has", 92, at("f7", "digits", 1) - 0.4))
        y = 190
        for i, (s, z, b) in enumerate(P):
            k = ease(now, b, 0.6)
            txt(ink, s, MID, y, z, WHITE if i else AMB, k * (1 - 0.12 * i), glow=0.15)
            c = ease(now, b + 0.9, 0.4)
            w = serif(100).measureText(s) * z / 200
            ink.line([(MID - w, y + 6), (lerp(MID - w, MID + w, c), y + 6)], ROSE, 6, 0.8 * c, 0.6)
            y += z * 1.35
        for i in range(12):
            z = 72 * 0.8 ** i
            txt(ink, "how many digits that one has", MID, y, z, WHITE, ease(now, S["f7"] + 7.9 + i * 0.28, 0.5) * 0.75 * 0.86 ** i)
            y += z * 1.35

    # ---- 7. joining the dots
    @staticmethod
    def lines_of(ink, xy, eid, col, w, a, seen=1.0, only=None, dots=9, glow=0.45):
        """The coloured lines of a cube, all red ones in one go and all blue ones in another."""
        m = int(len(eid) * seen + 0.999)
        for c, hexa in ((False, BLUE), (True, RED)):
            p = skia.Path()
            for (i, j), q in list(zip(eid, col))[:m]:
                if q == c and (only is None or (i in only and j in only)):
                    p.moveTo(*map(float, xy[i]))
                    p.lineTo(*map(float, xy[j]))
            ink.path(p, hexa, w, a, glow)
        pts(ink, xy if only is None else xy[list(only)], dots, WHITE, a, 0.4)

    def s_square(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        xy = np.array([(680, 720), (680, 160), (1240, 720), (1240, 160)], float)
        eid = list(itertools.combinations(range(4), 2))
        grey = ease(now, S["g2"] + 0.9, 2.2)
        paint = ease(now, at("g2", "colour") - 0.1, 1.6)
        bad = window(now, at("g3", "all") - 0.4, at("g3", "easy.") - 0.7, 0.35)
        ok = ease(now, at("g3", "easy.") - 0.4, 0.5)
        col = [True, False, True, False, True, False]
        for n, ((i, j), c) in enumerate(zip(eid, col)):
            k = ease(grey, n / 7, 0.2)
            q = ease(paint, n / 7, 0.2)
            hexa = mix(mix(GREY, RED if c else BLUE, q), RED, bad)
            a, b = xy[i], xy[j]
            ink.line([a, a + (b - a) * k], hexa, 9, 1 if k else 0, 0.7 * q)
        for i, p in enumerate(xy):
            ink.dot(*p, 24, WHITE, ease(now, S["g1"] + 0.2 + 0.25 * i, 0.4), 0.5)
        cross(ink, 1530, 440, 80, RED, bad)
        tick(ink, 1530, 440, 90, 0x7FE0A0, ok)

    def s_cube(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        g6 = S["g6"]
        four = ease(now, E["g5"] - 0.8, 2.6)
        five = ease(now, at("g6", "five,") - 0.4, 1.8)
        n = 3 if four <= 0 else 4 if five <= 0 else 5
        eid, col, flat = DATA["col"][n]
        P = corners(n)
        if n == 4:
            P[:, 3] *= four
        if n == 5:
            P[:, 4] *= five
        s = now - S["g4"]
        spin = [(0, 2, 0.45 * s), (1, 2, 0.42)]
        w = max(0, now - E["g5"] - 0.8)
        if n >= 4:
            spin = [(0, 3, 0.36 * w), (2, 3, 0.23 * w)] + ([(1, 4, 0.33 * max(0, now - at("g6", "five,")))] if n == 5 else []) + spin
        # turn first in the high dimensions, then in ours
        P = turn(P, spin)
        size = {3: 262, 4: lerp(262, 225, four), 5: lerp(225, 180, five)}[n]
        xy = flat2d(P, lerp(780, MID - 120, 0), 475, size)
        a = ease(t, 0, 0.6)
        draw = ease(now, S["g4"] + 0.2, 2.6)
        look = None
        if n == 3:
            q = (now - at("g4", "four") + 0.1) / 0.42
            if 0 <= q and now < E["g4"] + 0.3:
                look = flat[int(q) % len(flat)]
        if n == 4 and four < 1:                                   # the new lines grow as the two cubes come apart
            self.lines_of(ink, xy, eid, col, 4.5, a * (0.25 + 0.75 * four), 1, None, 9)
        else:
            self.lines_of(ink, xy, eid, col, {3: 6, 4: 3.6, 5: 2}[n], a * ((0.16 if look else 1) if n < 5 else 0.35 + 0.45 * five), draw, None, {3: 14, 4: 10, 5: 7}[n], {3: 0.5, 4: 0.4, 5: 0.25}[n])
        if look:
            self.lines_of(ink, xy, eid, col, 11, a, 1, set(look), 18, 0.8)
        names = {3: ("3 dimensions", 28 * draw), 4: ("4 dimensions", lerp(28, 120, four)), 5: ("5 dimensions", lerp(120, 496, five))}[n]
        x = 1590
        ink.text(names[0], x, 300, 74, WHITE, a)
        txt(ink, "%d" % round(names[1]), x, 450, 170, AMB, a, glow=0.5)
        ink.text("lines", x, 570, 64, GREY, a)
        for b, e in ((at("g4", "still") - 0.3, E["g5"]), (at("g6", "still") - 0.3, at("g6", "five,") - 0.3), (at("g6", "still", 1) - 0.3, 1e9)):
            k = ease(now, b, 0.4) * (1 - ease(now, e, 0.4))
            tick(ink, x, 730, 62, 0x7FE0A0, k)

    def s_dial(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        roll = 5 + 26 * ease(t, 0.3, 4.2) ** 1.5
        a = ease(t, 0, 0.5)
        for i in range(3, 60):
            d = i - roll
            if abs(d) < 6:
                k = math.exp(-abs(d) * 0.5)
                txt(ink, str(i) if i < 20 + 40 * 0 or i < 28 else "?", MID + d * 260 * (1 - 0.03 * abs(d)), 470, 70 + 190 * k, mix(GREY, AMB if i < 28 else ROSE, k), a * min(1, k * 1.8), glow=0.5 * k)
        ink.text("dimensions", MID, 720, 72, GREY, a)
        ink.line([(MID - 170, 640), (MID + 170, 640)], AMB, 4, a, 0.6)

    def s_line(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        y, x0 = 560, 190
        g = ease(t, 0, 1.0)
        far = ease(now, at("g9", "bigger") - 0.6, 2.2)            # pull back to make room for the bigger one
        back = ease(now, at("g12", "brought") - 0.2, 2.6)
        thirteen = window(now, S["g11"] - 0.3, S["g12"] - 0.1, 0.5)
        base = 1 - thirteen
        first = lerp(1610, 640, far)
        near = 330
        ink.line([(x0, y), (lerp(x0, 1840, g), y)], GREY, 5, 0.7 * base, 0)
        ink.text("dimensions", 1840, y + 60, 42, GREY, g * base, 1)
        end = lerp(first, 1610, far)
        lab = ease(now, at("g8", "number") - 0.4, 0.6)
        mark = lambda x, col, a: (ink.line([(x, y - 60), (x, y + 60)], col, 7, a, 0.8))
        # between the two marks, nobody knows
        lo = ease(now, at("g10", "thirteen.") - 0.6, 0.6)
        span = lerp(lerp(first, 1610, far), 452, back)
        many = max(2, int((span - near) / 24))
        for i in range(many):
            x = lerp(near if lo else x0, span, (i + 0.5) / many)
            ink.dot(x, y, 7, WHITE, 0.9 * base * ease(now, at("g10", "Nobody") - 0.2, 0.6) * (0.6 + 0.4 * math.sin(now * 5 + i * 0.7)), 0.3)
        ink.line([(x0, y), (lerp(x0, near, lo), y)], 0x7FE0A0, 9, lo * base, 0.7)
        if lo:
            mark(near, 0x7FE0A0, lo * base)
            ink.text("13", near, y - 110, 80, 0x7FE0A0, lo * base)
        can = ease(now, S["g8"] + 1.0, 0.6) * base                # a cube that can be done, and a square that can't be avoided
        eid, col, _ = DATA["col"][3]
        self.lines_of(ink, flat2d(turn(corners(3), [(0, 2, 0.5 * t), (1, 2, 0.42)]), 330, 240, 92), eid, col, 3, can * (1 - ease(now, at("g10", "least") - 0.4, 0.5)), 1, None, 6)
        cant = ease(now, at("g8", "always") - 0.2, 0.6) * (1 - ease(now, at("g8", "number") - 0.6, 0.5)) * base
        q4 = np.array([(1500, 350), (1500, 130), (1720, 350), (1720, 130)], float)
        self.lines_of(ink, q4, list(itertools.combinations(range(4), 2)), [True] * 6, 7, cant, 1, None, 14, 0.7)
        ink.text("Scientific American, 1977", 1610, y - 200, 50, WHITE, window(now, at("g9", "printed") - 0.4, S["g10"] + 0.3) * base)
        ink.text("you can win", x0 - 30, y + 150, 54, 0x7FE0A0, ease(now, S["g8"] + 1.0, 0.6) * base, 0)
        lose = ease(now, at("g8", "always") - 0.2, 0.6)
        ink.text("you always lose", 1840, y + 150, 54, RED, lose * base, 1)
        fade = 1 - 0.7 * back
        mark(first, AMB, lab * base * fade)
        ink.text("1971 proof", first, y - 110, 66, AMB, lab * base * (1 - ease(back, 0, 0.5)))
        if far > 0:
            k = ease(now, at("g9", "bigger") + 0.2, 0.7) * base * fade
            mark(1610, ROSE, k)
            ink.text("Graham's number", 1610, y - 110, 60, ROSE, k)
        if back > 0:
            mark(span, ICE, back)
            ink.text("December 2026", span + 20, y - 110, 54, ICE, back, 0)
            tw = ease(now, at("g12", "tower") - 0.3, 1.2)
            for i in range(16):
                txt(ink, "2", 1230, 505 - 28 * (i + 0.5) + 0 * i, 38, ICE, ease(tw, i / 20, 0.2), glow=0.5)
            ink.text("a tower of sixteen 2s", 1290, 270, 54, ICE, tw, 0)
        q = thirteen
        if q > 0.01:
            txt(ink, "13", 420, 470, 170, 0x7FE0A0, q, glow=0.6)
            ink.text("or", 740, 470, 70, GREY, q)
            self.rings(ink, 64, q, 340, 1340, 475)

    # ---- 8. the last digit
    def wheel(self, ink, x, y, R, turn_, a, lit=None):
        """Four places: 3, 9, 7, 1. The hand points at place turn_ (0 is the 3)."""
        ink.c.drawCircle(x, y, R, pen(GREY, 3, 0.6 * a))
        for i, d in enumerate("3971"):
            th = -PI / 2 + i * PI / 2
            near = max(0, 1 - 2 * abs((turn_ - i + 2) % 4 - 2))
            txt(ink, d, x + R * 1.28 * math.cos(th), y + R * 1.28 * math.sin(th), 120 + 30 * near, mix(WHITE, AMB, near), a * (0.5 + 0.5 * near), glow=0.9 * near)
        th = -PI / 2 + turn_ * PI / 2
        ink.arrow(x, y, x + R * 0.86 * math.cos(th), y + R * 0.86 * math.sin(th), AMB, 8, a, 34)
        ink.dot(x, y, 13, AMB, a, 0.5)

    def s_wheel(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        q = 1 - ease(now, S["h2"] - 0.3, 0.6)
        txt(ink, "7", 1500, 470, 330, AMB, q * ease(t, 0, 0.7), glow=0.8)
        for i in range(16):
            txt(ink, "?", 1330 - i * 95, 490, 130, GREY, q * ease(now, at("h1", "never") - 1.0 + 0.05 * i, 0.4) * (1 - i / 17))
        times = [at("h2", w, n) for n in (0, 1) for w in ("Three,", "nine,", "seven,", "one.")]
        g = ease(now, S["h2"], 0.6)
        tower_ = ease(now, S["h4"] - 0.3, 0.8)
        for i in range(8):                                        # the powers, with their last digits lit
            k = ease(now, S["h2"] + 0.35 + 0.12 * i, 0.4) * (1 - ease(now, S["h3"] + 0.6, 0.8))
            x, y = 300 + 420 * (i // 4), 200 + 175 * (i % 4)
            v = str(3 ** (i + 1))
            lit = ease(now, times[i] - 0.1, 0.25)
            w = serif(100).measureText("0") * 1.1
            txt(ink, v[:-1], x + 150 - w * 1.0, y, 110, WHITE, 0.75 * k, 1.0)
            txt(ink, v[-1], x + 150, y, 110, mix(WHITE, AMB, lit), k, 1.0, 0.9 * lit)
        n = sum(ease(now, b - 0.12, 0.25) for b in times[1:])
        if now > S["h3"] - 0.2:
            spin = max(0, now - S["h3"] - 0.4)
            stop = at("h3", "stops.") - 0.2 - S["h3"] - 0.4
            f = min(1, spin / max(0.1, stop))
            n = 7 + 23 * (1 - (1 - f) ** 2) + 0.0
        marks = (at("h4", "gigantic") - 0.5, at("h4", "tower") + 1.0, at("h4", "always") - 0.6, at("h4", "always") + 1.0)
        high = 2 + sum(now > m for m in marks)
        if now > S["h4"] - 0.3:                                   # 30 = the seven. Each new tower: a spin, and back to the seven
            n = 30 + sum(8 * ease(now, m, 1.1) for m in marks)
        if g > 0:
            self.wheel(ink, 1400, 470, 230, n, g)
        if tower_ > 0:
            power(ink, 260, 700, high, 330, AMB, tower_, min(high, high - 1 + ease(now, ([S["h4"]] + list(marks))[high - 2] - 0.1, 0.5)), glow=0.6)

    def s_lock(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        T, a = DATA["towers"], ease(t, 0, 0.5)
        page = 1 - ease(now, E["h5"] + 0.2, 0.8)
        begin = S["h5"] + 0.2
        gap = (E["h5"] - begin - 0.6) / 8
        for i in range(8):                                        # taller towers: the ends agree more and more
            k = ease(now, begin + i * gap, 0.4) * page
            if k <= 0:
                continue
            y = 130 + i * 100
            ink.text("%d high" % (i + 2), 420, y, 60, GREY, k, 1)
            row = T[i] if i else "27"
            same = 0
            while same < len(row) and row[-1 - same] == DATA["end"][-1 - same]:
                same += 1
            if i:
                txt(ink, "...", 560, y, 80, GREY, k * 0.7)
            for j, ch in enumerate(reversed(row)):
                txt(ink, ch, 1500 - j * 72, y, 92, AMB if j < same else WHITE, k * (1 if j < same else 0.45), glow=0.8 if j < same else 0)
        q = ease(now, E["h5"] + 0.6, 0.7)
        if q > 0:
            f = ease(now, at("h6", "first") - 1.2, 0.8)
            whole = q
            for j in range(26):
                x = 1720 - j * 66
                q = whole * (1 - f * (x < 430))                   # makes room for the first digit
                b = self.lock_time(j)
                hit = ease(now, b, 0.12)
                flash = max(0, 1 - max(0, now - b) / 0.5) if now > b else 0
                last = ease(now, S["h6"] + 0.2, 1.0)
                if hit >= 1:
                    txt(ink, DATA["end"][-1 - j], x, 470, 112 + 30 * flash, mix(AMB, WHITE, flash), q, glow=0.7 + 0.5 * flash)
                else:
                    c = int(now * 24 + j * 7) * 7 % 10
                    txt(ink, str(c), x, 470 + 16 * math.sin(now * 40 + j), 112, GREY, 0.45 * q)
            if f:
                txt(ink, "?", 130, 470, 200, ROSE, f, glow=0.9)
                txt(ink, "...", 310, 470, 120, GREY, f)

    def lock_time(self, j):
        b, e = self.E["h5"] + 1.2, self.S["h6"] - 0.4
        return b + (e - b) * (j / 26) ** 0.92

    # ---- 9. still near zero
    def s_one_more(self, ink, u, t):
        now, at = self.now, self.at
        ink.tex("g_{64}", lerp(MID, 760, ease(now, at("i1", "add") - 0.4, 0.6)), 470, 300, AMB, ease(t, 0, 0.6), glow=0.25)
        k = ease(now, at("i1", "add") - 0.1, 0.5)
        txt(ink, "+ 1", 1230, 470, 270, WHITE, k, glow=0.4)

    def s_trees(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        k = 1 - ease(now, at("i2", "Here's") - 0.2, 0.6)
        if k > 0.01:                                              # Graham's number shrinks beside something far bigger
            small = ease(now, S["i2"] - 0.1, 3.2)
            big = 6 * math.exp(5.2 * ease(now, S["i2"] + 0.5, 3.6))
            ink.c.drawCircle(1150 + 0.35 * big, 470, big, pen(ROSE, 7, k))
            halo(ink, 1150 + 0.35 * big, 470, big * 1.25, ROSE, 0.35 * k)
            ink.dot(420, 470, lerp(110, 7, small), AMB, k, 0.5)
            ink.tex("g_{64}", 420, lerp(660, 560, small), lerp(130, 80, small), AMB, k)
            txt(ink, "?", 1330, 470, 300, ROSE, k * ease(now, S["i2"] + 2.2, 0.8), glow=0.5)
        a = 1 - ease(now, S["i3"] - 0.4, 0.5)
        if a > 0.01:
            for i, (n, sd) in enumerate(((4, 3), (7, 11), (6, 24), (5, 8))):
                k = ease(now, at("i2", "draw") - 0.3 + 0.55 * i, 1.6)
                par, cols = tree_shape(n, sd)
                if k > 0:
                    tree(ink, 330 + i * 420, 720, par, cols, 120, a * ease(k, 0, 0.1), k, 27)
        b = ease(now, S["i3"] - 0.1, 0.4) * (1 - ease(now, S["i4"] - 0.4, 0.5))
        if b > 0.01:
            ghost = [([None], [0]), ([None, 0], [1, 1]), ([None, 0, 0], [2, 1, 2])]
            for i, (w, d) in enumerate((("one", 0), ("two,", 0), ("on.", 0))):
                k = ease(now, at("i3", w) - 0.3, 0.6)
                tree(ink, 300 + i * 340, 640, *ghost[i], 150, b * k, k, 32, glow=0.5)
                ink.text(str(i + 1), 300 + i * 340, 780, 60, GREY, b * k)
            k = ease(now, at("i3", "never") - 0.5, 1.4)
            lit = ease(now, at("i3", "hiding") - 0.3, 0.4)
            tree(ink, 1440, 640, [None, 0, 1, 1], [2, 1, 1, 2], 150, b * ease(k, 0, 0.1), k, 32, lit=(1, 2) if lit > 0.5 else (), glow=0.5)
            ink.text("4", 1440, 780, 60, GREY, b * k)
            if lit:
                ink.c.drawCircle(640, 565, 150, pen(WHITE, 4, b * lit, (14, 12)))
                cross(ink, 1700, 440, 62, RED, b * ease(now, at("i3", "hiding") + 0.4, 0.4))
        c = ease(now, S["i4"] - 0.1, 0.5)
        if c > 0:
            ink.text("1 colour", 500, 170, 72, WHITE, c)
            tree(ink, 500, 640, [None], [0], 150, c, 1, 40)
            txt(ink, "1 turn", 500, 800, 110, AMB, ease(now, at("i4", "one", 1) - 0.2, 0.4), glow=0.5)
            d = ease(now, at("i4", "two") - 0.3, 0.5)
            ink.text("2 colours", 1340, 170, 72, WHITE, d)
            for i, (p, q) in enumerate((([None], [0]), ([None, 0], [1, 1]), ([None], [1]))):
                tree(ink, 1080 + 260 * i, 640, p, q, 170, ease(now, at("i4", "two") + 0.1 + 0.35 * i, 0.4), 1, 40)
            txt(ink, "3 turns", 1340, 800, 110, AMB, ease(now, at("i4", "three") - 0.2, 0.4), glow=0.5)

    def s_forest(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        shrink = ease(now, S["i6"] + 0.1, 1.7)
        a = ease(t, 0, 0.5)
        go = at("i5", "long") - 0.3
        z = 1 - shrink
        X, Y = MID, 560
        if shrink < 0.995:
            for i, (x, d, n, sd) in enumerate(sorted(DATA["forest"], key=lambda q: -q[1])):
                b = go + 6.5 * ((sd % 1000) / 1000) ** 0.75
                k = ease(now, b, 1.3)
                if k <= 0:
                    continue
                s = lerp(66, 13, d) * z
                px = X + (x * lerp(1150, 1000, d)) * z
                py = lerp(Y, lerp(1010, 330, d ** 0.7), z)
                par, cols = tree_shape(n, sd)
                tree(ink, px, py, par, cols, s, a * lerp(1, 0.4, d) * min(1, 2 * z), k, max(1.2, s * 0.24), glow=0.10 if d < 0.4 else 0)
        k = ease(now, at("i5", "colours,") - 0.6, 0.5) * (1 - shrink)
        q = ease(now, go, 1.0)
        for i in range(3):
            ink.dot(MID - 130 + 130 * i, 520, 36, TREE[i], k * (1 - q), 0.6)
        txt(ink, "TREE(3)", MID, lerp(300, 150, q), 170, WHITE, k, glow=0.5)
        if shrink > 0:
            self.axis(ink, shrink)
            ink.dot(X, Y, 15, AMB, shrink, 1)
            ink.text("TREE(3)", X, Y - 90, 66, AMB, shrink)

    def axis(self, ink, a, x0=150, y=560):
        ink.arrow(x0, y, x0 + 1660 * a, y, GREY, 5, 0.9 * min(1, a * 2), 30, 0)
        ink.line([(x0, y - 30), (x0, y + 30)], WHITE, 6, a, 0.3)
        ink.text("0", x0, y + 85, 70, WHITE, a)

    def s_numbers(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        y, x0 = 560, 150
        pic = ease(now, S["i8"] - 0.2, 0.5) * (1 - ease(now, S["i9"] - 0.2, 0.6))
        base = 1 - pic
        slide = ease(now, S["i9"] + 0.3, 4.6)
        fin = 1 - ease(now, self.dur - 3.0, 2.6)
        if base > 0.01:
            a = base * fin
            ink.arrow(x0, y, 1810, y, GREY, 5, 0.9 * a, 30, 0)
            ink.line([(x0, y - 30), (x0, y + 30)], WHITE, 6, a, 0.3)
            ink.text("0", x0, y + 85, 70, WHITE, a)
            if now < S["i8"] + 0.5:
                x = MID
                lo, hi = ease(now, at("i7", "below") - 0.8, 0.9), ease(now, at("i7", "Above") - 0.1, 1.6)
                ink.dot(x, y, 15, AMB, a)
                ink.text("any number", x, y - 90, 66, AMB, a)
                ink.line([(x0, y), (lerp(x0, x, lo), y)], ICE, 11, a * lo, 0.8)
                ink.line([(x, y), (lerp(x, 1800, hi), y)], ROSE, 11, a * hi, 0.8)
                for i in range(9):
                    v = (i / 9 + now * 0.35) % 1
                    ink.arrow(x + 60 + 760 * v, y - 60, x + 105 + 760 * v, y - 60, ROSE, 6, a * hi * math.sin(v * PI), 24)
                ink.text("only so many", (x0 + x) / 2, y + 85, 56, ICE, a * lo)
                ink.text("without end", (1800 + x) / 2, y + 85, 56, ROSE, a * hi)
            else:                                                 # everything we built slides home
                for i, (s, tex) in enumerate((("3 × 3", None), ("the Sun tower", None), (None, "g_1"), (None, "g_{64}"), ("TREE(3)", None))):
                    x = lerp(430 + 310 * i, x0, ease(now, S["i9"] + 0.5 + 0.45 * i, 2.6))
                    near = ease(-(x - x0), -170, 160)
                    k = a * ease(now, S["i9"] - 0.1, 0.5)
                    ink.dot(x, y, 13, AMB, k, 0.9)
                    if tex:
                        ink.tex(tex, x, y - 85, 80, AMB, k * (1 - near))
                    else:
                        ink.text(s, x, y - 85, 54, AMB, k * (1 - near))
                halo(ink, x0, y, 150, AMB, 0.8 * a * ease(now, S["i9"] + 4.4, 1.0))
        if pic > 0:
            b = [S["i8"] - 0.3, at("i8", "atoms,") - 0.6, at("i8", "universe.") - 0.8, 1e9]
            k = [pic * window(now, b[i], b[i + 1], 0.4) for i in range(3)]
            if k[0] > 0.01:
                halo(ink, MID, 210, 420, 0xFFB14D, 0.8 * k[0])
                ink.dot(MID, 210, 110, 0xFFE3A0, k[0], 0.2)
                for i in range(16):
                    txt(ink, "3", MID, 930 - i * 40 + (now * 160) % 40, 54, AMB, k[0], glow=0.4)
            if k[1] > 0.01:
                self.space(ink, 4.2 + 0.5 * (now - b[1]), k[1])
            if k[2] > 0.01:
                self.rings(ink, 64, k[2], 390 + 25 * (now - b[2]))

    # ---- the picture for YouTube
    def thumbnail(self, out):
        self.frame(self.when("b7"), False)                        # makes the ink
        ink = self.ink
        ink.begin()
        self.now = 3.0
        self.rings(ink, 64, 1, 460, 1430, 540)
        sh = skia.GradientShader.MakeRadial(skia.Point(1430, 540), 330, [0xFF060A13, 0xE8060A13, 0x00060A13], [0, 0.6, 1])
        ink.c.drawCircle(1430, 540, 330, skia.Paint(Shader=sh))
        ink.end()
        ink.c.drawCircle(1430, 540, 215, fill(BG))
        ink.tex("g_{64}", 1430, 530, 330, AMB, 1, glow=0)
        for s, y, size, col in (("TOO BIG", 400, 190, WHITE), ("for the", 580, 140, WHITE), ("UNIVERSE", 780, 168, AMB)):
            ink.c.drawString(s, 70, y, serif(size), pen(BG, 26, 0.9))
            ink.c.drawString(s, 70, y, serif(size), fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 93)

    # ---- sound
    def sounds(self, m):
        S, E, at = self.S, self.E, self.at
        x = np.arange(0, len(m.music), 480) / K.SR                # where nobody talks the music comes forward
        g = np.ones(len(x))
        for (i, *_), (j, *_) in zip(self.lines, self.lines[1:] + [("end",)]):
            b = S.get(j, self.dur + 3)
            if b - E[i] > 3:
                g = np.maximum(g, 1 + 1.7 * np.clip(np.minimum(x - E[i] - 0.2, b - x) / 1.2, 0, 1))
        hush = S["f6"] - 0.9                                      # silence for Graham's number
        g *= 1 - np.clip((x - hush) / 0.3, 0, 1) * np.clip((S["f7"] + 1.5 - x) / 1.5, 0, 1)
        m.music *= np.interp(np.arange(len(m.music)), x * K.SR, g).astype(np.float32)
        note = lambda t, hz, v, secs=0.9, d=6: m.add(t, m.tone(hz, secs, d, (1, 0.3, 0.08)), v)
        for k in CHAPTERS:
            m.thud(S[k + "1"] - 3.3, 0.22, 52)
            m.add(S[k + "1"] - 3.3, m.tone(220, 3, 1.4, (1, 0.5, 0.2)), 0.07)
        penta = [220 * 2 ** (p / 12) for p in (0, 3, 5, 7, 10, 12, 15, 17, 19, 22, 24, 27, 29, 31, 34, 36)]

        def swell(a, b, v=0.030, roots=(55, 110, 164.8, 220, 329.6, 440)):
            u = np.arange(int((b - a) * K.SR)) / K.SR
            for i, f in enumerate(roots):
                m.add(a, np.sin(2 * PI * f * u) * np.clip(u / u[-1] * len(roots) - i, 0, 1) * np.clip((u[-1] - u) / 0.6, 0, 1), v)
        note(at("a3", "seven.") - 0.1, 440, 0.12, 2, 2)
        m.whoosh(at("a2", "every") - 0.2, 0.10)
        go, stop = E["b6"] - 0.9, S["b7"] - 0.5                    # each time the cube grows
        for i in range(8):
            note(go + (stop - go) * i / 8 + 0.15, penta[i + 1], 0.09, 1.6, 3)
        swell(go, stop, 0.018)
        for line, w in (("c1", "three"), ("c4", "fifth")):
            m.thud(at(line, w) + 0.05, 0.30, 60)
        for i in range(int(S["c4"] - S["c3"])):
            note(S["c3"] + i, 660, 0.022, 0.15, 30)
        m.whoosh(at("d1", "Arrows.") - 0.35, 0.10)
        a, b = E["d5"] - 0.6, S["d6"] + 0.2                        # the climb
        m.whoosh(a, 0.12)
        swell(a, b, 0.030)
        m.riser(a + 5, b, 0.10)
        m.thud(b, 0.5, 46)
        m.add(b, m.tone(110, 4, 1.0, (1, 0.6, 0.3, 0.2)), 0.12)
        m.whoosh(S["d7"] - 0.2, 0.16)
        m.thud(S["d7"] + 1.4, 0.3, 55)
        for i, t in enumerate((at("e2", "tower"), at("e3", "height"))):
            note(t, penta[2 + 2 * i], 0.06)
        a = at("e4", "next.") - 0.5
        for i in range(1, 60):                                    # a note for every tower that passes
            t = next((q / 50 for q in range(1, 700) if 0.25 * q / 50 + 0.16 * (q / 50) ** 2.1 >= i), None)
            if t and a + t < S["e5"]:
                note(a + t, penta[i % 12], 0.045, 0.6, 8)
        m.riser(E["e4"] + 1, S["e5"], 0.06)
        m.thud(S["e6"] + 1.5, 0.35, 50)
        note(at("e6", "g"), 330, 0.08, 2, 2)
        m.whoosh(at("f3", "arrows.") - 0.5, 0.14)
        for i in range(26):
            note(at("f3", "arrows.") - 0.4 + 0.085 * i, penta[i % 16] * 2, 0.018, 0.3, 14)
        a, b = E["f5"] - 0.7, S["f6"] - 1.0                        # sixty-four rings
        old = 4
        for q in np.linspace(0, 1, 2000):
            n = int(4 + 60 * (0.25 * q + 0.75 * (3 * q ** 2 - 2 * q ** 3)))
            if n > old:
                old = n
                note(a + (b - a) * q, penta[n % 16], 0.040, 0.7, 7)
        swell(a, b, 0.034)
        m.riser(b - 8, b, 0.12)
        m.add(at("f6", "Graham's") - 0.3, m.tone(110, 5, 0.8, (1, 0.6, 0.3, 0.2)), 0.12)
        m.whoosh(E["g5"] - 0.8, 0.12)
        swell(E["g5"] + 0.5, S["g6"], 0.016)
        m.thud(S["g11"], 0.3, 60)
        m.whoosh(at("g12", "brought"), 0.12)
        for n in (0, 1):
            for i, w in enumerate(("Three,", "nine,", "seven,", "one.")):
                note(at("h2", w, n) - 0.05, (262, 330, 392, 440)[i], 0.05)
        for j in range(26):
            note(self.lock_time(j), penta[int(DATA_END[-1 - j])] * 2, 0.075, 0.9, 5)
        for i in range(60):
            note(at("i5", "long") + 6.5 * (i / 60) ** 0.75, penta[(i * 7) % 16] * 2, 0.014, 0.5, 9)
        m.add(S["i9"] + 5.0, m.tone(110, 6, 0.7, (1, 0.6, 0.3, 0.2)), 0.12)
        note(S["i9"] + 5.0, 440, 0.08, 4, 1.2)


DATA_END = last_digits(420, 400)


if __name__ == "__main__":
    if "--voice" not in sys.argv:
        load()
    Film.main()
