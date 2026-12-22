"""How Chaos Is Born: a 9 minute widescreen maths video in the serious look (1920x1080, narrated, no people).

    .venv/bin/python tools/chaos_born.py --voice                  record the narrator, print when each line is said
    .venv/bin/python tools/chaos_born.py --sims                   run the simulations (kept in shorts_work/chaos_born; about 25 minutes)
    .venv/bin/python tools/chaos_born.py --stills c3+4,f8 dir     a few frames
    .venv/bin/python tools/chaos_born.py --sheet sheet.jpg        every line and every silence, small
    .venv/bin/python tools/chaos_born.py out.mp4                  the whole video

The words are in chaos_script.py and the simulations in chaos_sims.py. What is calculated and what is only an illustration:
    calculated     all pendulums, the gap graph, rabbits, both branching diagrams and their split points, the Lorenz system and its
                   10,000 points, the three bodies, the flip-time picture and every step of the zoom
    illustration   the two "weather" lines (the 1963 Lorenz system, started from .506127 and .506, not his 1961 weather model), the
                   helium rolls and their rhythm, a year of temperatures, and the grid of 2,501 solar systems
Sources: APS News January 2003 and MIT Technology Review February 2011 (Lorenz); S. Wolfram, "Mitchell Feigenbaum" (2019);
R. May, Nature 1976 (rabbits); arXiv 2212.12339 (Poincare's prize and mistake); Laskar and Gastineau, Nature 2009, with Science News
and the authors' page (2,501 runs, 0.38 mm, about 1 in 100, one Venus collision).
"""
import functools
import math
import os
import sys

import matplotlib
import numpy as np
import skia
from numba import njit

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import short_kit as K  # noqa: E402
import wide_kit as WK  # noqa: E402
import chaos_sims as C  # noqa: E402
import order_chaos as O  # noqa: E402
from chaos_script import SCRIPT  # noqa: E402
from piston_function import AMB, BG, GREY, ICE, ROSE, WHITE, Cam, arr, ease, fill, image, lerp, mix, pen, poly, serif, typeset, window  # noqa: E402

PI, MID, W, H = math.pi, 960, 1920, 1080
WORK = os.path.join(K.ROOT, "shorts_work", "chaos_born")
DATA = {}                                                         # simulation results, shared by every process
R = math.radians
CHAPTERS = {"b": "One pendulum", "c": "One more joint", "d": "The rabbit equation", "e": "The hidden number", "f": "The butterfly", "g": "The planets", "h": "A million pendulums"}
VIEW = (2.6, 4.0, -0.04, 1.04)
FULL = 1.06 * PI                                                  # half the height of the first flip-time picture
TARGET, LEVELS, FLIPSECS = (1.4039, -1.0690), 8, 20.0             # an eye in the swirls beside the calm island
ASK = (R(120), R(60))


# ------------------------------------------------------------------ simulations that are kept
def kept(name, make):
    path = os.path.join(WORK, "sims", name + ".npy")
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        np.save(path, make())
    return np.load(path)


def centre(s):
    """Middle of the zoom at depth s (halvings): glides to TARGET early on. Every picture still lies inside the one before."""
    k = min(1.0, s / 1.6)
    k = k * k * (3 - 2 * k)
    return TARGET[0] * k, TARGET[1] * k


def key(k):
    return kept("flip_%.5f_%.5f_%d" % (*TARGET, k) if k else "flip_0", lambda: C.flip_view(*centre(k), FULL / 2 ** k, W, H, FLIPSECS, 0.01).astype(np.float32))


STOPS = [(0.0, 0x14305F), (0.22, 0x3F86C8), (0.38, 0xBFE6FF), (0.50, 0xFFF3DC), (0.64, 0xFFB648), (0.79, 0xF0507E), (0.90, 0xA94FE6), (1.0, 0x5B35B8)]


def flip_colours(F):
    v = np.clip(np.log(np.clip(F, 0.5, FLIPSECS) / 0.5) / math.log(FLIPSECS / 0.5), 0, 1)
    lut = np.stack([np.interp(np.linspace(0, 1, 1024), [s for s, _ in STOPS], [arr(c)[i] for _, c in STOPS]) for i in range(3)], -1)
    out = lut[(v * 1023).astype(int)]
    out[F > FLIPSECS] = arr(0x150C2B)
    out[F > 1e8] = arr(0x060912)
    return out.astype(np.uint8)


def lorenz_path():
    return C.lorenz(np.array([[1.0, 1.0, 1.0]]), 9000, 0.0025, 4)[1500:, 0]    # one row every 0.01


def cloud():
    p = lorenz_path()[1800] + np.random.default_rng(3).normal(0, 0.05, (10000, 3))
    return C.lorenz(p, 1100, 0.005, 8)                            # 1.2 units a second at 30 rows a second


def load(all_keys=True):
    if DATA:
        return
    D, r = DATA, R
    D["one"], D["one2"] = C.single(r(42), 60), C.single(r(44), 60)
    D["loops"] = [C.single(r(q), 2.6)[:int(240 * 2.45)] for q in (14, 28, 56, 70)]
    D["A"], D["B"] = C.double(r(120), r(120), 20), C.double(r(120) + r(0.001), r(120), 20)
    D["wild"] = C.double(r(140), r(100), 26)
    D["fifty"] = np.stack([C.double(r(120) + r(0.01) * i, r(120), 14) for i in range(50)])
    base = tips(D["A"])
    D["gaps"] = []
    for e in (1, 0.1, 0.01, 0.001):
        g = np.hypot(*(tips(C.double(r(120) + r(e), r(120), 20)) - base).T)
        D["gaps"].append((e, g, int(np.argmax(g > 0.5)) / 240))
    D["ask"] = C.double(*ASK, 12)
    D["askflip"] = float(np.argmax(np.abs(D["ask"]).max(1) > PI)) / 240
    D["path"], D["cloud"] = kept("path", lorenz_path), kept("cloud", cloud)
    DATA["white"] = C.lorenz(DATA["cloud"][0, 77:78].astype(float), 8900, 0.005, 1)[:, 0]    # one of them, drawn smoothly
    p = np.array([[5.06127, 5.0, 20.0], [5.06, 5.0, 20.0]])
    D["weather"] = C.lorenz(p, 2600, 0.0025, 4)[..., 0]
    D["three"] = kept("three", lambda: C.three_bodies(62, 6200))
    D["splits"] = kept("splits", lambda: np.array([
        C.splits(lambda q, x: q * x * (1 - x), lambda q, x: q * (1 - 2 * x), (2.6, 3.2), (3.3, 3.5), 6),
        C.splits(lambda q, x: q * math.sin(PI * x), lambda q, x: q * PI * math.cos(PI * x), (0.65, 0.75), (0.8, 0.845), 6)]))
    D["copy"] = O.framed(O.solve(3, 3.8290, 3.8450))
    if all_keys:
        D["keys"] = [flip_colours(key(k)) for k in range(LEVELS + 1)]
        D["F"] = key(0)
        D["pair"] = pair()


def pair():
    """Two dots next to each other in the last picture: one flips within seconds, the other takes minutes. Checked with a step five times finer."""
    def make():
        F, k = key(LEVELS - 1), LEVELS - 1
        cx, cy = centre(k)
        half = FULL / 2 ** k
        px = half / (H / 2)
        ok = (F[:, :-1] < 15) & (F[:, 1:] > FLIPSECS) & (F[:, 1:] < 1e8)
        ys, xs = np.nonzero(ok)
        for q in np.argsort(np.hypot(xs - W / 2, ys - H / 2)):
            a, b = cx + (xs[q] + 0.5 - W / 2) * px, cy - (ys[q] + 0.5 - H / 2) * px
            f = [float(C.flips(np.array([x]), np.array([b]), 300.0, 0.002)[0, 0]) for x in (a, a + px)]
            if f[0] < 15 and 60 < f[1] < 299:
                return np.array([a, b, px, *f, xs[q], ys[q]])
        raise SystemExit("no pair of neighbours found")
    return kept("pair_%.5f_%.5f" % TARGET, make)


def tips(q):
    return np.stack([np.sin(q[:, 0]) + np.sin(q[:, 1]), np.cos(q[:, 0]) + np.cos(q[:, 1])], -1)


def row(table, t, rate=240):
    """A row between two rows."""
    x = max(0.0, min(len(table) - 1.001, t * rate))
    i = int(x)
    return table[i] + (table[i + 1] - table[i]) * (x - i)


# ------------------------------------------------------------------ pictures
@functools.lru_cache(None)
def mono(size):
    return skia.Font(skia.FontMgr().makeFromFile(os.path.join(matplotlib.get_data_path(), "fonts", "ttf", "DejaVuSansMono.ttf")), size)


def typed(ink, s, x, y, size, col, a=1.0, glow=0.0):
    ink.c.drawString(s, x, y, mono(size), fill(col, a))
    if glow:
        ink.q.drawString(s, x, y, mono(size), fill(col, a * glow))


def rod(ink, ang, x, y, L, col, a=1.0, w=6, r=15, glow=0.6):
    """A pendulum with one or two arms."""
    pts = [(x, y)]
    for q in ang:
        pts.append((pts[-1][0] + L * math.sin(q), pts[-1][1] + L * math.cos(q)))
    ink.line(pts, col, w, a, glow * 0.6)
    ink.c.drawCircle(x, y, w * 0.9, fill(GREY, a))
    for p in pts[1:]:
        ink.dot(*p, r, col, a, glow)
    return pts


def trail(ink, pts, col, a=1.0, w=3.5, tail=0.0, glow=0.5, step=14):
    """A line that fades towards its old end. tail: how bright the oldest part stays. col may be a function of 0..1."""
    n = len(pts)
    for i in range(0, n - 1, step):
        k = min(1, (i + step) / n)
        c = col(k) if callable(col) else col
        ink.line(pts[i:i + step + 1], c, w, a * (tail + (1 - tail) * k ** 1.6), glow)


def show(ink, img, box, a=1.0, upto=1.0, glow=0.5):
    O.Film.show(None, ink, img, box, a, upto, glow)


def light(v):
    """A picture on black -> one where black is see-through, so it can fade without a dark box around it."""
    b = np.empty(v.shape[:2] + (4,), np.uint8)
    b[..., :3], b[..., 3] = v, v.max(-1)
    return skia.Image.fromarray(b, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)


@functools.lru_cache(4)
def rabbits(view, w, h, steps, deep=0.0):
    return light(O.diagram(view, w, h, steps, deep).toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3])


@njit(cache=True)
def _sines(ra, rb, xa, xb, w, h, steps):
    out = np.zeros((h, w), np.float32)
    for i in range(w):
        r, x = ra + (rb - ra) * (i + 0.5) / w, 0.5
        for _ in range(3000):
            x = r * math.sin(math.pi * x)
        for _ in range(steps):
            x = r * math.sin(math.pi * x)
            j = int((xb - x) / (xb - xa) * h)
            if 0 <= j < h:
                out[j, i] += h / steps
    return out


@functools.lru_cache(2)
def sines(view, w, h, steps):
    v = 1 - np.exp(-0.75 * _sines(*view, w, h, steps))
    v = np.maximum(v, 0.6 * np.maximum(np.roll(v, 1, 0), np.roll(v, -1, 0)))
    return light(np.clip(v[..., None] * arr(AMB), 0, 255).astype(np.uint8))


NEXT = r"\mathrm{next}=r\times x\times(1-x)"
MOTION = (r"2\ddot{\theta}_1+\ddot{\theta}_2\cos(\theta_1-\theta_2)+\dot{\theta}_2^{\,2}\sin(\theta_1-\theta_2)+2g\sin\theta_1=0",
          r"\ddot{\theta}_2+\ddot{\theta}_1\cos(\theta_1-\theta_2)-\dot{\theta}_1^{\,2}\sin(\theta_1-\theta_2)+g\sin\theta_2=0")
LORENZ = (r"\dot{x}=10\,(y-x)", r"\dot{y}=x\,(28-z)-y", r"\dot{z}=x\,y-\frac{8}{3}\,z")


# ------------------------------------------------------------------ the video
class Film(WK.Wide):
    SCRIPT = SCRIPT
    MUSIC, START, CRF, RATE = "calm", 1.0, 19, 14
    THUMB = None
    NUMBERS = {tuple(k.split()): v for k, v in {
        "nineteen seventyfive": "1975", "nineteen sixtyone": "1961", "eighteen eightynine": "1889", "two thousand and nine": "2009",
        "two thousand five hundred and one": "2,501", "ten thousand": "10,000", "four point six six nine": "4.669",
        "point five oh six one two seven": ".506127", "point five oh six": ".506", "three point five seven": "3.57", "three point five": "3.5", "three point two": "3.2"}.items()}

    def __init__(self):
        super().__init__()
        S, at = self.S, self.at
        # ---- the rabbits: the years, and r for each of them
        self.knob = [(0, 2.0), (S["d6"] + 0.2, 2.0), (at("d6", "two") + 0.5, 3.2), (at("d7", "three") + 0.1, 3.2), (at("d7", "five,"), 3.5), (at("d7", "eight") - 0.5, 3.5), (at("d7", "eight"), 3.555),
                     (at("d7", "sixteen") - 0.5, 3.555), (at("d7", "sixteen"), 3.5665), (at("d8", "breaks") - 0.2, 3.5665), (at("d8", "breaks") + 1.2, 3.9), (1e9, 3.9)]
        t, x, self.years, bump = at("d5", "climbs"), 0.04, [], [(3.05, 0.06), (3.46, 0.03), (3.5545, 0.008), (3.566, 0.003)]
        while t < S["d10"] + 1:
            r = self.r(t)
            self.years.append((t, x, r))
            x = r * x * (1 - x)
            if bump and r > bump[0][0]:
                x += bump.pop(0)[1]
            t += 0.34 if t < S["d6"] else 1.05 if S["d9"] < t else 1 / 6
        rng = np.random.default_rng(5)
        q = rng.uniform(-1, 1, (4000, 2))
        self.isle = q[np.hypot(q[:, 0], q[:, 1]) < 0.86 * self.coast(np.arctan2(q[:, 1], q[:, 0]))][:420]
        n = [0.0]
        for _ in range(730):
            n.append(0.72 * n[-1] + rng.normal(0, 2.5))
        self.temps = 11 - 8 * np.cos(2 * PI * np.arange(731) / 365) + np.array(n)

    @staticmethod
    def coast(th):
        return 0.86 + 0.07 * np.sin(3 * th + 1) + 0.05 * np.sin(5 * th) + 0.03 * np.sin(9 * th + 2)

    def r(self, t):
        for (a, p), (b, q) in zip(self.knob, self.knob[1:]):
            if t < b:
                return lerp(p, q, ease(t, a, b - a))

    @property
    def SCENES(self):
        S, E = self.S, self.E
        out = [("a1", 0, "s_open")]

        def go(line, *more):
            out.append((line, -3.5 if line[1:] == "1" else -0.3, more[0]))
            if line[1:] == "1":
                out[-1] = (line, -3.5, "s_card")
                out.append((line, -0.5, more[0]))
        for line, f in (("b1", "s_one"), ("c1", "s_two"), ("c4", "s_gap"), ("c7", "s_def"), ("d1", "s_isle"), ("d5", "s_years"), ("d10", "s_diagram"), ("e1", "s_splits"), ("e4", "s_same"),
                        ("e5", "s_helium"), ("e6", "s_constant"), ("f1", "s_print"), ("f4", "s_weather"), ("f6", "s_equations"), ("f7", "s_lorenz"), ("f9", "s_cloud"), ("f12", "s_season"),
                        ("g1", "s_planets"), ("g2", "s_three"), ("g4", "s_grid"), ("h1", "s_ask"), ("h2", "s_square"), ("h8", "s_end")):
            go(line, f)
        return out

    def s_card(self, ink, u, t):
        nxt = min((k for k in CHAPTERS if self.S[k + "1"] > self.now - 0.6), key=lambda k: self.S[k + "1"])
        ink.text(CHAPTERS[nxt], MID, 480, 120, WHITE, ease(t, 0.3, 0.7))
        q = 320 * ease(t, 0.5, 1.4)
        ink.line([(MID - q, 590), (MID + q, 590)], AMB, 3, 0.9, 0.9)

    # ---- 1. two pendulums
    def duo(self, ink, t, drop, a=1.0, freeze=1e9, z=1.0, clock=True):
        """The gold and the blue pendulum, z times closer, let go at drop."""
        A, B = DATA["A"], DATA["B"]
        s = max(0.0, min(t, freeze) - drop)
        L, x, y = 205, MID, 440
        p, q = row(A, s), row(B, s)
        if z > 1.001:
            ex, ey = x + L * math.sin(p[0]), y + L * math.cos(p[0])
            k = min(1, math.log(z) / math.log(8))
            cx, cy = lerp(ex, MID, k), lerp(ey, 480, k)
            f = lambda u, v: (cx + (u - ex) * z, cy + (v - ey) * z)
            for ang, col in ((q, ICE), (p, AMB)):
                pts = [f(x, y)]
                bx, by = x + L * math.sin(ang[0]), y + L * math.cos(ang[0])
                pts += [f(bx, by), f(bx + L * math.sin(ang[1]), by + L * math.cos(ang[1]))]
                pts = [(pts[1][0] + (u - pts[1][0]) * min(1, 4000 / max(1, math.hypot(u - pts[1][0], v - pts[1][1]))), pts[1][1] + (v - pts[1][1]) * min(1, 4000 / max(1, math.hypot(u - pts[1][0], v - pts[1][1])))) for u, v in pts]
                ink.line(pts, col, 6, a, 0.4)
                ink.dot(*pts[1], 15, col, a)
            return
        if s > 0:
            n = int(s * 240)
            for T, col in ((B, ICE), (A, AMB)):
                w = tips(T[:n:3]) * L + (x, y)
                trail(ink, w, col, a, 3, 0.22, 0.45)
        rod(ink, q, x, y, L, ICE, a)
        rod(ink, p, x, y, L, AMB, a)
        if clock and s > 0:
            ink.text("%.1f s" % s, 1700, 130, 64, GREY, a)

    def s_open(self, ink, u, t):
        S, E, now = self.S, self.E, self.now
        near = ease(now, S["a2"] + 0.2, 2.9) - ease(now, E["a2"] + 0.35, 1.3)
        z = math.exp(near * math.log(26000))
        title = ease(now, E["a4"] + 0.5, 1.2)
        self.duo(ink, now, S["a3"] + 0.55, ease(t, -0.8, 1.6) * (1 - 0.72 * title), S["a4"] - 0.1, z)
        if near > 0.05:
            k = ease(now, S["a2"] + 2.3, 0.6) * (1 - ease(now, E["a2"] + 0.3, 0.4))
            ink.text("0.001°", MID, 250, 110, WHITE, k)
            ink.text("{:,.0f}× closer".format(round(z, -2) if z > 200 else z), 1620, 850, 54, GREY, window(now, S["a2"] + 0.9, S["a3"] - 0.4))
        ink.text("How Chaos Is Born", MID, 470, 170, WHITE, title)

    # ---- 2. one pendulum
    def s_one(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        x, y, L = lerp(MID, 500, ease(now, S["b3"] - 0.4, 1.2)), 150, 420
        go, again = at("b2", "go,") + 0.1, at("b6", "higher.") + 0.3
        out = 1 - ease(now, E["b7"] - 0.2, 1.2)
        swap = 1 - window(now, S["b6"] - 0.35, S["b6"] + 0.1, 0.35)
        if now < S["b6"] - 0.12:
            s = now - go
            p = row(DATA["one"], s) if s > 0 else (R(42) * ease(now, at("b2", "side,") - 0.7, 1.1), 0)
            rod(ink, p[:1], x, y, L, AMB, out * swap, 7, 24)
            twin = None
        else:
            s = max(0.0, now - again)
            p, twin = row(DATA["one"], s), row(DATA["one2"], s)
            rod(ink, twin[:1], x, y, L, ICE, out * swap, 7, 24)
            rod(ink, p[:1], x, y, L, AMB, out * swap, 7, 24)
        k = ease(now, go + 0.2, 0.6) * (1 - ease(now, S["b3"] - 0.5, 0.6))
        if k > 0:                                                 # every pass through the middle is a tick
            a = DATA["one"][:max(1, int(s * 240)), 0]
            ink.line([(260, 850), (1660, 850)], GREY, 2.5, 0.6 * k, 0)
            for q in np.flatnonzero(a[:-1] * a[1:] < 0) / 240:
                ink.line([(260 + q * 170, 815), (260 + q * 170, 850)], AMB, 5, k * ease(s, q, 0.15), 0.9)
        for i, (word, val) in enumerate((("where", "angle   %+.0f°" % math.degrees(p[0])), ("fast", "speed   %+.1f" % p[1]))):
            ink.text(val, 390, 760 + 80 * i, 60, WHITE, ease(now, at("b3", word), 0.5) * (1 - ease(now, S["b5"], 0.8)), 0)
        # ---- the picture of angle and speed
        g = ease(now, S["b4"], 0.9) * out
        if g > 0:
            cx, cy, sx, sy = 1330, 470, 250, 73
            f = lambda q: np.stack([cx + q[:, 0] * sx, cy - q[:, 1] * sy], -1)
            ink.arrow(cx - 400 * g, cy, cx + 400 * g, cy, GREY, 2.5, 0.8 * g, glow=0)
            ink.arrow(cx, cy + 370 * g, cx, cy - 370 * g, GREY, 2.5, 0.8 * g, glow=0)
            ink.text("angle", cx + 390, cy + 45, 50, WHITE, g * ease(now, at("b4", "angle."), 0.4), 1)
            ink.text("speed", cx + 28, cy - 350, 50, WHITE, g * ease(now, at("b4", "speed."), 0.4), 0)
            more = ease(now, at("b5", "again."), 1.2)
            for i, l in enumerate(DATA["loops"]):
                ink.line(f(l), mix(ICE, 0x4C6FB0, i / 4), 3, 0.55 * more * g * ease(now, at("b5", "again.") + 0.25 * i, 0.8) * (1 - 0.6 * ease(now, S["b6"], 0.8)), 0.4)
            for T, col, v in ((DATA["one2"], ICE, twin), (DATA["one"], AMB, p)):
                if v is None:
                    continue
                n = int(max(0, s) * 240)
                b = int(max(0, n - 520, (S["b4"] + 1.0 - go) * 240 if twin is None else 0))
                if n > b + 4:
                    ink.line(f(T[b:n:4]), col, 5, g * swap, 0.8)
                ink.dot(cx + v[0] * sx, cy - v[1] * sy, 14, col, g * swap)

    # ---- 3. one more joint
    def s_two(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        x, y, L = MID, 440, 205
        join = ease(now, at("c1", "second") - 0.2, 0.8)
        go, many = E["c2"] + 0.5, at("c3", "fifty") - 0.2
        lift = ease(now, at("c2", "same") + 1.2, 1.6)
        first = 1 - ease(now, many - 0.3, 0.5)
        if first > 0.01:
            if now < go:
                p = R(140) * lift, R(100) * lift
                rod(ink, p[:1], x, y, L, AMB, first)
                e = x + L * math.sin(p[0]), y + L * math.cos(p[0])
                if join > 0:
                    rod(ink, p[1:], lerp(1500, e[0], join), e[1], L, AMB, first * join)
            else:
                n = int((now - go) * 240)
                w = tips(DATA["wild"][:n:3]) * L + (x, y)
                trail(ink, w, lambda k: mix(ROSE, AMB, k), first, 3.5, 0.25, 0.6)
                rod(ink, row(DATA["wild"], now - go), x, y, L, AMB, first)
        k = ease(now, S["c2"] + 0.4, 2.2)
        small = ease(now, E["c2"] - 0.4, 1.0)
        for i, m in enumerate(MOTION):
            ink.tex(m, lerp(MID, 1430, small), lerp(100 + 95 * i, 70 + 45 * i, small), lerp(58, 29, small), WHITE, (1 - 0.45 * small) * first, k - 0.25 * i * (1 - k))
        q = ease(now, many, 0.6)
        if q > 0:
            s = max(0.0, now - E["c3"] - 0.35)
            for i, T in enumerate(DATA["fifty"]):
                c = i / 49
                col = mix(ICE, 0xB78CFF, c * 3) if c < 1 / 3 else mix(0xB78CFF, ROSE, c * 3 - 1) if c < 2 / 3 else mix(ROSE, AMB, c * 3 - 2)
                n = int(s * 240)
                if n > 8:
                    ink.line(tips(T[max(0, n - 90):n:6]) * L + (x, y), col, 2.5, 0.5 * q, 0.4)
                rod(ink, row(T, s), x, y, L, col, 0.62 * q, 3, 8, 0.35)
            ink.text("50 pendulums, 0.01° apart", MID, 905, 46, GREY, q)

    def s_gap(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        x0, y0, px, py = 260, 820, 118, 390
        g = ease(t, 0, 1.0)
        ink.arrow(x0, y0, x0 + 1420 * g, y0, GREY, 2.5, 0.8, glow=0)
        ink.arrow(x0, y0, x0, y0 - 720 * g, GREY, 2.5, 0.8, glow=0)
        ink.text("time", x0 + 1410, y0 + 46, 42, GREY, g, 1)
        ink.text("gap", x0 - 22, y0 - 690, 50, GREY, g, 1)
        starts = (S["c4"] + 1.2, at("c4", "ten") - 0.3, at("c5", "get") - 0.2, at("c5", "get") + 0.9)
        for i, ((e, G, hit), b) in enumerate(zip(DATA["gaps"], starts)):
            k = ease(now, b, 1.8)
            if k <= 0:
                continue
            col = (ROSE, AMB, WHITE, ICE)[i]
            n = int(np.argmax(G > 1.65))
            m = max(2, int(n * k))
            ink.line(np.stack([x0 + np.arange(0, m, 4) / 240 * px, y0 - G[:m:4] * py], -1), col, 5, 1, 0.7)
            lab = ease(now, b + 1.2, 0.5)
            ink.text("%g°" % e, x0 + n / 240 * px + (14 if i != 1 else -14), y0 - 1.72 * py, 46, col, lab, 0.0 if i != 1 else 1.0)
            ink.line([(x0 + hit * px, y0), (x0 + hit * px, y0 - 0.5 * py)], col, 2.5, 0.6 * lab, 0, (6, 10))
            ink.text("%.1f s" % hit, x0 + hit * px + (-34 if i == 1 else 34 if i == 2 else 0), y0 + 44, 38, col, lab * (1 if i > 0 else 1))
        hope = window(now, at("c5", "ten"), at("c5", "get"), 0.5)
        ink.arrow(1100, 420, 1640, 420, AMB, 4, hope, 26)
        ink.text("hoped for: 68 s", 1370, 370, 54, AMB, hope)
        k = ease(now, S["c6"] - 0.1, 0.5)
        if k > 0:                                                 # the last pair, live beside its curve
            s = (now - S["c6"]) / (E["c6"] - S["c6"] + 0.3) * 10.2
            s = min(max(0, s), 10.4)
            G = DATA["gaps"][3][1]
            ink.dot(x0 + s * px, y0 - min(1.65, row(G, s)) * py, 15, WHITE, k)
            p, q = row(DATA["A"], s), row(DATA["B"], s)
            a = rod(ink, q, 560, 330, 100, ICE, k, 4, 9)
            b = rod(ink, p, 560, 330, 100, AMB, k, 4, 9)
            ink.line([a[2], b[2]], WHITE, 3, k, 0.8)

    def s_def(self, ink, u, t):
        now, at = self.now, self.at
        ink.text("Chaos", MID, 210, 170, AMB, ease(now, at("c7", "chaos.") - 0.2, 0.6))
        for i, (w, s) in enumerate((("rules", "Fixed rules."), ("random,", "No randomness."), ("say", "No long-range prediction."))):
            k = ease(now, at("c7", w) - 0.2, 0.7)
            ink.text(s, MID, 440 + 135 * i, 90, WHITE, k)

    # ---- 4. rabbits
    def s_isle(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        k = ease(now, S["d1"] + 1.0, 1.6)                         # the pendulum folds away
        gone = 1 - ease(now, S["d2"] - 0.5, 0.5)
        L = 205 * (1 - k)
        rod(ink, row(DATA["wild"], t + 3), MID, 440, L, AMB, gone, 6 * (1 - k) + 0.5, 15)
        ink.tex(r"\times", MID, 440, 330, AMB, ease(now, at("d1", "multiplication.") - 0.2, 0.5) * gone * k, glow=0.5)
        a = ease(now, S["d2"] - 0.2, 0.8) * (1 - ease(now, S["d3"] - 0.3, 0.7))
        if a > 0.01:
            x = lerp(0.35, 0, ease(now, at("d2", "zero", 1) - 0.1, 0.7))
            x = lerp(x, 1, ease(now, at("d2", "one", 1) - 0.2, 1.5))
            th = np.linspace(0, 2 * PI, 181)
            c = self.coast(th)
            ink.line(np.stack([760 + 500 * c * np.cos(th), 460 + 370 * c * np.sin(th)], -1), ICE, 4, a, 0.6, close=True)
            for i, (p, q) in enumerate(self.isle[:int(round(x * 420))]):
                hop = abs(math.sin(now * 5 + i * 2.4)) * 7
                ink.dot(760 + 500 * p, 460 + 370 * q - hop, 7, WHITE, a, 0)
            b = a * ease(now, at("d2", "number") - 0.3, 0.5)
            ink.line([(1480, 800), (1480, 140)], GREY, 34, 0.25 * b, 0)
            if x > 0.005:
                ink.line([(1480, 800), (1480, 800 - 660 * x)], AMB, 34, b, 0.6)
            ink.text("0", 1540, 800, 60, WHITE, b, 0)
            ink.text("1", 1540, 140, 60, WHITE, b, 0)
            if 0.06 < x < 0.94:
                ink.text("%.2f" % x, 1540, 800 - 660 * x, 60, AMB, b, 0)
        e = ease(now, S["d3"] - 0.1, 0.5)
        if e > 0:
            size, y = 170, 420
            gs, w, _, _ = typeset(NEXT)
            q, x0 = size / 100, MID - w * size / 200
            px = lambda i: x0 + gs[i][2] * q
            up = lambda w, line="d3": ease(now, at(line, w) - 0.2, 0.6)
            shown = [0.42 * ease(now, S["d3"], 0.8), 0.30 * up("babies,"), 0.35 * up("room")]
            ink.tex(NEXT, MID, y, size, WHITE, 1, sum(shown), {"r": AMB})
            for i, d, side, words, col, v in ((1, 60, -1, "next year's rabbits", WHITE, e), (7, 40, 1, "rabbits to have babies", ICE, up("babies,")), (10, 130, -1, "room left", ICE, up("room")),
                                              (5, 34, 1, "how fast they breed", AMB, up("fast", "d4"))):
                v *= 1 - (0.75 * ease(now, S["d4"], 0.6) if i != 5 else 0)
                if i == 7:
                    v *= 1 - ease(now, S["d4"], 0.4)
                X = px(i) + d
                ink.line([(X, y + side * 110), (X, y + side * (110 + 60 * v))], col, 3, 0.7 * v, 0.3)
                ink.text(words, X, y + side * 215, 58, col, v)
            self.slider(ink, 2.0 + 1.9 * (0.5 - 0.5 * math.cos(max(0, now - at("d4", "only")) * 1.7)) * (1 - ease(now, E["d4"], 0.5)), 820, ease(now, at("d4", "only") - 0.3, 0.6))

    def slider(self, ink, r, y, a):
        x0, x1 = 560, 1360
        x = lerp(x0, x1, (r - 1.8) / 2.2)
        ink.line([(x0, y), (x1, y)], GREY, 5, 0.6 * a, 0)
        ink.line([(x0, y), (x, y)], AMB, 5, a, 0.5)
        ink.dot(x, y, 18, AMB, a)
        ink.tex("r=%.2f" % r, x1 + 150, y, 66, AMB, a)

    def s_years(self, ink, u, t):
        S, now, Y = self.S, self.now, self.years
        g, x0, x1, top, bot, gap = ease(t, 0, 0.7), 170, 1790, 190, 740, 38
        ink.line([(x0, bot + 10), (x1, bot + 10)], GREY, 2.5, 0.6 * g, 0)
        ink.line([(x0, bot + 10), (x0, top - 20)], GREY, 2.5, 0.6 * g, 0)
        ink.text("1", x0 - 30, top, 44, GREY, g)
        ink.text("0", x0 - 30, bot, 44, GREY, g)
        ink.text("years", x1, bot + 48, 42, GREY, g, 1)
        self.slider(ink, self.r(now), 880, g)
        d9 = ease(now, S["d9"] - 0.3, 0.5)
        ink.tex(NEXT, MID, 95, 76, WHITE, g * (1 - d9), tint={"r": AMB})
        n = max([i for i, y in enumerate(Y) if y[0] <= now], default=-1)
        if n < 0:
            return
        k = min(1, (now - Y[n][0]) / (Y[n + 1][0] - Y[n][0])) if n + 1 < len(Y) else 0
        head = min(x1 - 30, x0 + 30 + (n + k) * gap)
        at = lambda i: (head - (n + k - i) * gap, lerp(bot, top, Y[i][1]))
        first = max(0, n - 42)
        pts = [at(i) for i in range(first, n + 1)]
        pts = [p for p in pts if p[0] > x0 + 6]
        nxt = at(n + 1) if n + 1 < len(Y) else pts[-1]
        ink.line(pts + [(lerp(pts[-1][0], nxt[0], k), lerp(pts[-1][1], nxt[1], k))], ICE, 2.5, 0.45, 0.35)
        for j, p in enumerate(reversed(pts)):
            new = max(0, 1 - (j + k) / 2)
            ink.dot(*p, 8 + 6 * new, WHITE if new > 0.5 else ICE, 1, 0.5 + 0.6 * new)
        if d9 > 0 and n > 0:
            x, r = Y[n - 1][1], Y[n - 1][2]
            ink.tex(r"%.1f\times %.3f\times(1-%.3f)=%.3f" % (r, x, x, Y[n][1]), MID, 95, 84, WHITE, d9, 0.45 + 0.6 * ease(k, 0, 0.35))

    def s_diagram(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        box = (90, 70, 1830, 920)
        sweep = ease(now, at("d10", "draw") - 0.1, 5.0)
        near, wind = (3.38, 4.0, -0.02, 1.02), (3.80, 3.872, -0.021, 1.021)
        v = O.between(VIEW, near, ease(now, S["d10"] + 7.0, 5.5))
        if now > S["d11"] + 2.0:
            v = O.between(near, wind, ease(now, S["d11"] + 2.2, 3.2))
        if now > S["d12"]:
            v = O.between(wind, DATA["copy"], ease(now, S["d12"] + 0.4, 6.0))
        still = v in (VIEW, near, wind, DATA["copy"])
        deep = math.log((VIEW[1] - VIEW[0]) / (v[1] - v[0]), 3)
        copy = 1.0 * ease(now, S["d12"] + 0.4, 6.0)
        img = rabbits(v, box[2] - box[0], box[3] - box[1], 26000, round(copy, 2) * 1.0)
        show(ink, img, box, 1, sweep if sweep < 1 else 1)
        if sweep < 1:
            x = lerp(box[0], box[2], sweep)
            ink.line([(x, box[1]), (x, box[3])], AMB, 3, 0.8, 0.8)
            ink.tex("r=%.2f" % lerp(VIEW[0], VIEW[1], sweep), min(1700, x + 130), 100, 64, AMB, ease(sweep, 0.01, 0.03))
        ink.text("order", 480, 780, 60, ICE, window(now, S["d10"] + 2.5, S["d10"] + 7.2))
        ink.text("chaos", 1450, 860, 60, ROSE, window(now, S["d10"] + 5.0, S["d10"] + 7.2))
        w = window(now, S["d11"] + 5.6, S["d12"] + 0.4)
        ink.tex("r=3.83", 1085, 330, 80, AMB, w)
        if now > S["d12"]:
            q = ease(now, S["d12"] + 0.1, 0.5) * (1 - ease(now, S["d12"] + 3.2, 0.7))
            c = DATA["copy"]
            X = [box[0] + (g - v[0]) / (v[1] - v[0]) * (box[2] - box[0]) for g in c[:2]]
            Yy = [box[3] - (g - v[2]) / (v[3] - v[2]) * (box[3] - box[1]) for g in c[2:]]
            ink.line([(X[0], Yy[0]), (X[1], Yy[0]), (X[1], Yy[1]), (X[0], Yy[1])], AMB, 3.5, q, 0.8, close=True)

    # ---- 5. the hidden number
    def s_splits(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        view, box = (2.9, 3.6, 0.3, 0.93), (110, 60, 1810, 560)
        show(ink, rabbits(view, 1700, 500, 60000), box, ease(t, 0, 0.8))
        sp = DATA["splits"][0]
        X = [box[0] + (s - view[0]) / (view[1] - view[0]) * 1700 for s in sp]
        for i in range(4):
            k = ease(now, S["e1"] + 2.4 + 0.5 * i, 0.5)
            ink.line([(X[i], 80), (X[i], 80 + 560 * k)], AMB, 2.5, 0.8 * k, 0.5)
            if i < 3:
                ink.text(("3", "3.449", "3.544")[i], X[i] - 12, 595, 42, AMB, k, 1)
        for i in range(3):
            k = ease(now, S["e2"] + 0.2 + 0.6 * i, 0.8)
            ink.line([(X[i], 630), (lerp(X[i], X[i + 1], k), 630)], (ICE, WHITE, ROSE)[i], 12, k, 0.8)
        d = np.diff(sp)
        for i in range(4):
            k = ease(now, S["e3"] - 0.2 + 0.75 * i, 0.6)
            ink.tex(r"%.5f\div %.5f=" % (d[i], d[i + 1]), 960, 710 + 66 * i, 52, WHITE, k, align=1)
            ink.tex("%.3f" % (d[i] / d[i + 1]), 985, 710 + 66 * i, 52, AMB, k, align=0)

    def s_same(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        k = ease(now, at("e4", "different") - 0.6, 2.2)
        show(ink, rabbits((2.8, 4.0, 0, 1), 760, 480, 60000), (120, 170, 880, 650), ease(t, 0, 0.7))
        show(ink, sines((0.69, 1.0, 0, 1), 760, 480, 8000), (1040, 170, 1800, 650), 1, k)
        ink.tex(r"r\,x\,(1-x)", 500, 95, 80, ICE)
        ink.tex(r"r\,\sin(\pi x)", 1420, 95, 80, AMB, ease(now, at("e4", "different") - 0.6, 0.5))
        for x, sp, col, b in ((500, DATA["splits"][0], ICE, S["e4"]), (1420, DATA["splits"][1], AMB, at("e4", "got") - 0.4)):
            d = np.diff(sp)
            ink.tex("%.2f" % (d[-2] / d[-1]), x, 790, 150, col, ease(now, b, 0.7), glow=0.4)

    def rolls(self, ink, box, t, a, rows=1, n=4, count=260):
        """Warm fluid rising and cool fluid sinking, going round in rolls."""
        l, top, r, b = box
        rng = np.random.default_rng(8)
        w, h = (r - l) / n, b - top
        ink.line([(l, b), (r, b)], ROSE, 7, a, 0.9)
        ink.line([(l, top), (r, top)], ICE, 7, a, 0.9)
        for i in range(count):
            j, rho, ph = i % n, math.sqrt(rng.uniform(0.02, 1)), rng.uniform(0, 2 * PI)
            q = ph + t * 1.5 * (1 if j % 2 else -1)
            for s in range(4):
                z = q - s * 0.10 * (1 if j % 2 else -1)
                x, y = l + w * (j + 0.5) + 0.46 * w * rho * math.cos(z), (top + b) / 2 + 0.44 * h * rho * math.sin(z)
                heat = 0.5 + 0.5 * (math.cos(z) * (-1 if j % 2 else 1) * -1 * 0.6 + 0.6 * math.sin(z)) * rho
                ink.dot(x, y, 5.5 - s, mix(ICE, ROSE, heat), a * (0.9 - 0.22 * s), 0.35 if s == 0 else 0)

    def s_helium(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        a = ease(t, 0, 0.8)
        self.rolls(ink, (360, 90, 1560, 480), now, a)
        two, four = ease(now, at("e5", "helium") - 0.2, 0.5), ease(now, at("e5", "flow") + 0.3, 0.5)
        x = np.linspace(0, 1, 900)
        T = now * 2.2 - (1 - x) * 12
        n = np.floor(T)
        start2, start4 = (at("e5", "experiment,") - 0.2) * 2.2, (at("e5", "flow") - 0.9) * 2.2
        amp = 0.72 + (n > start2) * np.where(n % 2 == 0, 0.24, -0.24) + (n > start4) * np.where(n % 4 < 2, 0.10, -0.10) * np.where(n % 2 == 0, 0.8, 1)
        ink.line(np.stack([160 + 1600 * x, 850 - 270 * amp * np.sin(PI * (T % 1)) ** 2], -1), AMB, 5, a, 0.7)
        for s, b, e in (("one beat", S["e5"] + 0.5, start2 / 2.2), ("two beats", start2 / 2.2 + 0.3, start4 / 2.2), ("four beats", start4 / 2.2 + 0.3, 1e9)):
            ink.text(s, 160, 900, 50, GREY, window(now, b, e), 0)

    def s_constant(self, ink, u, t):
        now, at = self.now, self.at
        for y, s, name, b, col in ((330, "4.669201609", "chaos", self.S["e6"], AMB), (660, "3.141592653", "circles", at("e6", "circles") - 0.5, ICE)):
            n = min(len(s), int(max(0, now - b) * 7))
            ink.tex(s[:n] + r"\ldots" if n == len(s) else s[:max(1, n)], 560, y, 190, col, ease(now, b, 0.3), align=0, glow=0.5)
            ink.text(name, 480, y + 10, 80, WHITE, ease(now, b, 0.6), 1)

    # ---- 6. the butterfly
    def s_print(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        rng = np.random.default_rng(12)
        big = ease(now, S["f3"] - 0.4, 0.9)
        n = int(max(0, t - 0.2) * 34)
        if big < 1:
            k = 0
            for i in range(9):
                for j in range(7):
                    s = " .%03d" % rng.integers(60, 990) if (i, j) != (4, 3) else " .506"
                    m = max(0, min(5, n - k))
                    k += 5
                    if m:
                        hot = (i, j) == (4, 3)
                        q = ease(now, at("f2", "number") - 0.3, 0.6)
                        typed(ink, s[:m], 330 + j * 185, 170 + i * 82, 48, mix(WHITE, AMB, q) if hot else WHITE, (0.55 + 0.45 * q if hot else 0.55 - 0.35 * q) * (1 - big), q if hot else 0)
        if big > 0:
            stored = ease(now, S["f3"] + 0.4, 0.5)
            ink.text("stored", 520, 330, 60, GREY, stored, 1)
            typed(ink, "0.506", 580, 375, 170, WHITE, stored)
            typed(ink, "127", 580 + mono(170).measureText("0.506"), 375, 170, ROSE, ease(now, at("f3", "one") - 0.1, 0.5), 0.8)
            v = ease(now, at("f3", "printout") - 0.2, 0.5)
            ink.text("printed", 520, 630, 60, GREY, v, 1)
            typed(ink, "0.506", 580, 675, 170, AMB, v, 0.3)

    def s_weather(self, ink, u, t):
        S, E, now = self.S, self.E, self.now
        w = DATA["weather"]
        k = min(1, max(0, (now - S["f4"] - 0.3) / (E["f5"] - S["f4"] - 0.6)))
        n = max(2, int(k * 2400))
        f = lambda y: np.stack([140 + np.arange(0, n, 3) / 2400 * 1640, 530 - y[:n:3] * 17], -1)
        ink.line([(140, 530), (1780, 530)], GREY, 2, 0.4, 0)
        for y, col in ((w[:, 1], AMB), (w[:, 0], ICE)):
            p = f(y)
            ink.line(p, col, 5, 1, 0.6)
            ink.dot(*p[-1], 12, col)
        ink.text("started from 0.506127", 150, 100, 50, ICE, ease(t, 0.3, 0.5), 0)
        ink.text("started from 0.506", 150, 170, 50, AMB, ease(t, 0.3, 0.5), 0)

    def s_equations(self, ink, u, t):
        self.rolls(ink, (120, 230, 860, 730), self.now, ease(t, 0, 0.8), n=2, count=200)
        ink.text("cool", 490, 170, 50, ICE)
        ink.text("warm", 490, 800, 50, ROSE)
        for i, s in enumerate(LORENZ):
            ink.tex(s, 1040, 270 + 200 * i, 100, WHITE, 1, ease(self.now, self.at("f6", "three") - 0.6 + 0.7 * i, 1.3), {"x": AMB, "y": ICE, "z": ROSE}, 0)

    def wing(self, p):
        """Colour along the butterfly: from blue on one wing to rose on the other."""
        return mix(ICE, ROSE, 0.5 + p[0] / 26)

    def s_lorenz(self, ink, u, t):
        S, E, now = self.S, self.E, self.now
        P = DATA["path"]
        n = int(np.interp(now, [S["f7"], E["f7"], E["f7"] + 5, E["f8"] + 1.5], [40, 420, 1700, 7300]))
        close = ease(now, S["f8"] - 0.6, 6.0)
        cam = Cam(-1.35 + 0.085 * t, lerp(0.18, 0.34, close), lerp(17.5, 47, close), MID + 0 * close, 480, 5.0, 26, 25)
        q, _ = cam(P[max(0, n - 6000):n])
        q = q + np.array([-150, -40]) * close
        c = P[max(0, n - 6000):n]
        for i in range(0, len(q) - 1, 20):
            new = max(0, 1 - (len(q) - i) / 260)
            ink.line(q[i:i + 21], self.wing(c[i]), 2.4 + 2.5 * new, 0.5 + 0.5 * new, 0.3 + 0.7 * new)
        ink.dot(*q[-1], 11, WHITE)
        a = 1 - ease(now, E["f7"] + 2.5, 1)
        for i, (k, col) in enumerate((("x", AMB), ("y", ICE), ("z", ROSE))):
            ink.tex("%s=%.1f" % (k, P[n - 1][i]), 150, 330 + 110 * i, 76, col, a * ease(t, 0.3 + 0.2 * i, 0.4), align=0)

    def s_cloud(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        go = E["f9"] + 0.2
        s = max(0.0, now - go) * 30
        cam = Cam(-1.2 + 0.05 * t, 0.2, 17.5, MID, 480, 5.0, 26, 25)
        shape = ease(now, S["f11"] + 1.8, 1.5)
        L, _ = cam(DATA["path"][:5000])
        for i in range(0, len(L) - 1, 40):
            ink.line(L[i:i + 41], self.wing(DATA["path"][i]), 1.6 + 0.6 * shape, 0.13 + 0.55 * shape, 0.16 * shape)
        G, i = DATA["cloud"], int(min(s, len(DATA["cloud"]) - 2))
        p = lerp(G[i], G[i + 1], min(1, s - i)) if i < len(G) - 2 else G[-1]
        one = ease(now, S["f10"] + 0.2, 0.6) * (1 - shape)
        q, _ = cam(p)
        pts = [skia.Point(float(x), float(y)) for x, y in q]
        dim = (1 - 0.72 * one) * (1 - 0.6 * shape)
        for c, w, a in ((ink.c, 3.4, 0.85), (ink.q, 9, 0.10 if s > 150 else 0.3)):
            c.drawPoints(skia.Canvas.PointMode.kPoints_PointMode, pts, pen(AMB, w, a * dim))
        if s < 160:
            ink.dot(*q.mean(0), 7, AMB, 1 - s / 160)
        if one > 0.01:
            j = int(min(s, 1099) * 8)
            h, _ = cam(DATA["white"][max(0, j - 360):j + 1])
            trail(ink, h, WHITE, one, 4, step=12)
            ink.dot(*h[-1], 13, WHITE, one)

    def s_season(self, ink, u, t):
        now, at, T = self.now, self.at, self.temps
        k = ease(t, 0, 3.2)
        n = max(3, int(731 * k))
        f = lambda y: np.stack([150 + np.arange(len(y)) / 730 * 1620, 640 - (y - 8) * 19], -1)
        s = ease(now, at("f12", "summer") - 0.8, 1.6)
        ink.line(f(T[:n]), ICE, 3, 0.95 - 0.6 * s, 0.4)
        if s > 0:
            smooth = 11 - 8 * np.cos(2 * PI * np.arange(731) / 365)
            ink.line(f(smooth)[:max(2, int(731 * s))], AMB, 8, 1, 1)
        q = window(now, at("f12", "rain") - 0.3, at("f12", "summer") - 0.4)
        x, y = f(T)[520]
        ink.line([(x, 180), (x, 860)], WHITE, 3, q, 0.4, (10, 12))
        ink.text("rain?", x, 130, 70, WHITE, q)
        for d, w, c in ((182, "summer", AMB), (365, "winter", ICE), (547, "summer", AMB)):
            ink.text(w, 150 + d / 730 * 1620, 800 if w == "winter" else 210, 60, c, ease(now, at("f12", w) - 0.2, 0.5))

    # ---- 7. the planets
    PLANETS = [("Mercury", .387, .241, 0xC9B8A8, 6), ("Venus", .723, .615, 0xFFE0A0, 9), ("Earth", 1, 1, 0x86D3FF, 9), ("Mars", 1.524, 1.881, 0xFF7E5C, 7), ("Jupiter", 5.2, 11.86, 0xFFC99A, 19),
               ("Saturn", 9.58, 29.4, 0xFFE3B0, 16), ("Uranus", 19.2, 84, 0xA8F0F0, 12), ("Neptune", 30.05, 164.8, 0x6C8CFF, 12)]

    def s_planets(self, ink, u, t):
        g = ease(t, 0, 1.2)
        ink.dot(MID, 480, 15, 0xFFE9B0)
        for i, (_, a, T, col, r) in enumerate(self.PLANETS):
            q, th = 78 * math.sqrt(a) * lerp(0.9, 1, g), 1.3 * i + 2 * PI * t / (T * 4)
            ink.c.drawCircle(MID, 480, q, pen(GREY, 1.8, 0.6 * g))
            arc = th - np.linspace(0, min(1.4, 5 / (T * 4)), 24)
            trail(ink, np.stack([MID + q * np.cos(arc[::-1]), 480 + q * np.sin(arc[::-1])], -1), col, g, 3, step=4)
            ink.dot(MID + q * math.cos(th), 480 + q * math.sin(th), r, col, g)

    def s_three(self, ink, u, t):
        T, S, E, now = DATA["three"], self.S, self.E, self.now
        k = (now - S["g2"]) / (E["g3"] + 1.0 - S["g2"])
        n = max(3, int(5900 * min(1, max(0, k))))
        z = 118
        for i, (col, r) in enumerate(((ICE, 13), (AMB, 16), (ROSE, 18))):
            p = T[:n, i] * (z, -z) + (MID, 470)
            trail(ink, p[max(0, n - 2600)::3], col, 1, 3, 0.12, 0.5, step=16)
            ink.dot(*p[-1], r, col)

    def s_grid(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        nx, ny, cw, ch = 61, 41, 30, 22                           # 61 x 41 = 2,501
        z = math.exp(lerp(math.log(34), 0, ease(now, at("g4", "two", 2 if self.count("g4", "two") > 2 else 1) - 0.2, 3.2)))
        zz = ease(now, at("g5", "one", 1 if self.count("g5", "one") > 1 else 0) - 0.4, 1.4)
        rng = np.random.default_rng(21)
        bad = {int(q): rng.uniform(0.2, 0.9) for q in rng.choice(nx * ny, 25, replace=False)}
        years = min(1, max(0, (now - E["g4"] - 0.2) / 4.6))
        phase = rng.uniform(0, 2 * PI, nx * ny)
        c0 = (nx * ny) // 2
        bad.pop(c0, None)
        dim = (1 - zz) * (1 - 0.72 * window(now, at("g4", "mercury's") - 0.2, E["g4"] + 0.2))
        paths, far = {}, skia.PathBuilder()
        if dim > 0.01:
            for q in range(nx * ny):
                x, y = (q % nx - 30) * cw * z + MID, (q // nx - 20) * ch * z + 470
                if not (-60 * z < x < W + 60 * z and -60 * z < y < H + 60 * z):
                    continue
                e = 0.2
                hot = q in bad and years > bad[q]
                if hot:
                    e = 0.2 + 0.65 * ease(years, bad[q], 0.12)
                col = ROSE if hot else ICE
                sun, orb, dot = paths.setdefault(col, (skia.PathBuilder(), skia.PathBuilder(), skia.PathBuilder()))
                r = 5.6 * z
                far.addCircle(x, y, 10.4 * z)
                b, th = r * math.sqrt(1 - e * e), phase[q] + now * 3
                orb.addOval(skia.Rect.MakeLTRB(x - r - e * r, y - b, x + r - e * r, y + b))
                sun.addCircle(x, y, 1.7 * z ** 0.8)
                dot.addCircle(x - e * r + r * math.cos(th), y + b * math.sin(th), 1.8 * z ** 0.55)
            ink.path(far.detach(), 0xFFE0A0, 1.0 * z ** 0.25, dim * lerp(0.28, 0.5, min(1, z / 20)), 0)
            for col, (sun, orb, dot) in paths.items():
                hot = col == ROSE
                ink.path(orb.detach(), col, (2.4 if hot else 1.1) * z ** 0.25, dim * (1 if hot else 0.8), 0.9 if hot else 0.15)
                ink.c.drawPath(sun.detach(), fill(0xFFE9B0, dim * 0.9))
                ink.c.drawPath(dot.detach(), fill(WHITE, dim))
        ink.text("0.38 mm", MID, 470, 190, WHITE, window(now, at("g4", "half") - 0.4, E["g4"] + 0.3))
        k = ease(now, E["g4"] + 0.1, 0.4) * (1 - zz)
        if now < S["g5"] - 0.2:
            ink.text("%.1f billion years" % (5 * years), MID, 985, 60, AMB, k)
        if zz > 0:                                                # one system, close up
            e = lerp(0.2, 0.875, ease(now, at("g5", "one", 1 if self.count("g5", "one") > 1 else 0) + 0.3, 2.4))
            au, cx, cy = 560, MID, 480
            v, m = 0.723 * au, 0.387 * au
            b = m * math.sqrt(1 - e * e)
            hit = E["g5"] - 0.15
            ink.dot(cx, cy, 24, 0xFFE9B0, zz)
            ink.c.drawCircle(cx, cy, v, pen(0xFFE0A0, 3, 0.7 * zz))
            ink.path(skia.Path.Oval(skia.Rect.MakeLTRB(cx - m - e * m, cy - b, cx + m - e * m, cy + b)), ROSE, 4, zz, 0.7)
            s = min(0, now - hit)
            tv, tm = PI + s * 1.0, PI + s * 2.55
            if now < hit:
                ink.dot(cx + v * math.cos(tv), cy + v * math.sin(tv), 20, 0xFFE0A0, zz)
                ink.dot(cx - e * m + m * math.cos(tm), cy + b * math.sin(tm), 13, WHITE, zz)
            else:
                q = now - hit
                for i in range(3):
                    ink.c.drawCircle(cx - v, cy, 30 + 320 * (1 - math.exp(-q * (2.4 - 0.6 * i))), pen(AMB, 5 - i, max(0, 1 - q / (1.2 + 0.4 * i))))
                ink.dot(cx - v, cy, 34 + 60 * math.exp(-q * 3), 0xFFE9B0, max(0.0, 1 - q / 2.6), 1.6)
            ink.text("Venus", cx + v * 0.74 + 30, cy - v * 0.74, 50, 0xFFE0A0, zz, 0)
            ink.text("Mercury", cx + 60, cy + 70, 50, ROSE, zz, 0)

    def count(self, line, word):
        return sum(w == word for w, _ in self.said[line])

    # ---- 8. a million pendulums
    def s_ask(self, ink, u, t):
        E, now, at = self.E, self.now, self.at
        go, f = at("h1", "go") + 0.2, DATA["askflip"]
        s = max(0, now - go)
        x, y, L = MID, 440, 205
        n = int(min(s, f + 1.2) * 240)
        if n > 6:
            trail(ink, tips(DATA["ask"][:n:3]) * L + (x, y), AMB, 1, 3, 0.1)
        rod(ink, row(DATA["ask"], min(s, f + 1.2)), x, y, L, AMB, ease(t, 0, 0.7))
        done = ease(s, f, 0.25)
        ink.text("%.2f s" % min(s, f), 1620, 440, 120, mix(WHITE, ROSE, done), ease(now, go - 0.3, 0.4))
        ink.text("flipped", 1620, 560, 70, ROSE, done)
        ink.c.drawCircle(x, y, 2 * L, pen(GREY, 1.5, 0.25))

    def view(self):
        """How deep the zoom is (halvings), and how big the first picture sits on the screen."""
        S, E, now = self.S, self.E, self.now
        top = LEVELS - 1
        x = min(1, max(0, (now - S["h5"] - 0.7) / (S["h6"] - 0.6 - S["h5"] - 0.7)))
        deep = top * (x + 0.10 * (math.sin(2 * PI * x - PI / 2) + 1) / 2 * (1 - x))
        if now > S["h7"] - 0.5:
            deep = top + 0.9 * ease(now, S["h7"] - 0.2, 2.6)
            deep *= 1 - ease(now, E["h7"] - 0.1, 2.0)
        return deep, lerp(0.80, 1, ease(deep, 0, 0.8))

    def picture_of_flips(self, ink, deep, size, a=1.0, keys=None):
        k = min(int(deep), LEVELS)
        cy = lerp(475, 540, (size - 0.8) / 0.2)
        c, half = centre(deep), FULL / 2 ** deep
        for j, seen in ((k - 1, a), (k, a), (k + 1, a * min(1, (deep - k) * 3))):
            if not 0 <= j <= LEVELS or seen <= 0:
                continue
            img = self.flip_image(j) if keys is None else keys
            if keys is not None and j > 0:
                continue
            cc, hh = centre(j), FULL / 2 ** j
            q = H / 2 * size / half
            x, y, w, h = MID + (cc[0] - c[0]) * q, cy - (cc[1] - c[1]) * q, hh * q * W / H, hh * q
            ink.c.save()
            e, x0, y0 = PI * q, MID - c[0] * q, cy + c[1] * q     # only one square of starts: angles repeat outside it
            ink.c.clipRect(skia.Rect.MakeLTRB(x0 - e, y0 - e, x0 + e, y0 + e))
            ink.c.drawImageRect(img, skia.Rect.MakeLTRB(x - w, y - h, x + w, y + h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kNone),
                                skia.Paint(Color=skia.Color(255, 255, 255, int(255 * seen))))
            ink.c.restore()

    def flip_image(self, j):
        c = self.__dict__.setdefault("_flips", {})
        if j not in c:
            b = np.full((H, W, 4), 255, np.uint8)
            b[..., :3] = DATA["keys"][j]
            if j:                                                 # soft edges, so the sharper picture melts into the one behind it
                yy, xx = np.mgrid[0:H, 0:W]
                e = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / 60
                e = np.clip(e, 0, 1)
                b[..., 3] = 255 * e
            c[j] = skia.Image.fromarray(b, colorType=skia.kRGBA_8888_ColorType)
        return c[j]

    def __getstate__(self):
        return {k: v for k, v in super().__getstate__().items() if k != "_flips"}

    def s_square(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        e = PI * H / 2 * 0.8 / FULL
        cy = 475
        deep, size = self.view()
        frame = (1 - ease(deep, 0, 0.3)) * ease(t, 0, 0.8)
        P = lambda a, b: (MID + a / PI * e, cy - b / PI * e)
        h2 = 1 - ease(now, S["h3"] - 0.2, 0.5)
        ink.line([(MID - e, cy - e), (MID + e, cy - e), (MID + e, cy + e), (MID - e, cy + e)], GREY, 2.5, 0.7 * frame, 0, close=True)
        if h2 > 0:                                                # one start, moved about
            a = R(120) * math.sin(max(0, now - at("h2", "left")) * 1.6) * (1 - ease(now, at("h2", "up") - 0.6, 0.6))
            b = R(130) * math.sin(max(0, now - at("h2", "up")) * 1.6)
            x, y = P(a, b)
            ink.line([(MID - e, y), (MID + e, y)], ICE, 2, 0.35 * h2, 0)
            ink.line([(x, cy - e), (x, cy + e)], AMB, 2, 0.35 * h2, 0)
            ink.dot(x, y, 13, WHITE, h2)
            p = rod(ink, (a, b), 1640, 440, 125, GREY, h2, 7, 13)
            ink.line(p[:2], AMB, 7, h2, 0.6)
            ink.line(p[1:], ICE, 7, h2, 0.6)
        ink.text("top arm", MID + e, cy + e + 34, 40, AMB, frame * ease(now, at("h2", "top"), 0.4) * h2, 1)
        ink.text("bottom arm", MID - e - 20, cy - e + 20, 40, ICE, frame * ease(now, at("h2", "bottom"), 0.4) * h2, 1)
        small = ease(now, at("h3", "million") - 1.3, 1.5)
        grid = ease(now, S["h3"] - 0.3, 0.8) * (1 - ease(small, 0.55, 0.45))
        if grid > 0.01:
            T = DATA["mini"]
            n = 13
            s = max(0, now - S["h3"] - 0.6)
            for i in range(n):
                for j in range(n):
                    x, y = P((i + 0.5) / n * 2 * PI - PI, (j + 0.5) / n * 2 * PI - PI)
                    rod(ink, row(T[i * n + j], s, 120), x, y, 15 * (1 - small) + 0.5, ICE, grid, 2.4, 4, 0.25)
        go = at("h3", "million") - 0.3
        if now > go:
            tau = 0.7 * math.exp(max(0, now - go) / (E["h3"] + 7.0 - go) * math.log(FLIPSECS / 0.7))
            if tau < FLIPSECS:
                c = np.where((DATA["F"] < tau)[..., None], DATA["keys"][0], arr(0x121B33).astype(np.uint8))
                self.picture_of_flips(ink, 0, 0.8, ease(now, go, 0.6), image(c))
                ink.text("%.1f s" % tau, MID + e + 60, 860, 70, WHITE, ease(now, go + 0.3, 0.4), 0)
            else:
                back = ease(now, S["h6"] - 0.1, 0.6) * (1 - ease(now, S["h7"] - 0.5, 0.5))
                self.picture_of_flips(ink, deep, size)
                ink.c.drawRect(skia.Rect.MakeWH(W, H), fill(BG, 0.68 * back))
                if back > 0:
                    self.neighbours(ink, back)
            leg = ease(now, go + 1.0, 0.6) * frame * (now < S["h7"])
            for i in range(120):
                q = np.interp(i / 119, [s for s, _ in STOPS], range(len(STOPS)))
                j = min(int(q), len(STOPS) - 2)
                ink.c.drawRect(skia.Rect.MakeXYWH(MID + e + 60 + i * 2.6, 200, 3.2, 26), fill(mix(STOPS[j][1], STOPS[j + 1][1], q - j), leg))
            ink.text("flips fast", MID + e + 60, 265, 36, GREY, leg, 0)
            ink.text("slowly", MID + e + 372, 265, 36, GREY, leg, 1)
        isle = ease(now, at("h4", "calm") - 0.2, 1.2) * frame * (now < S["h7"])
        if isle > 0:                                              # 2 cos(a) + cos(b) = 1
            b = np.linspace(-PI, PI, 200)
            a = np.arccos((1 - np.cos(b)) / 2)
            pts = [P(*q) for q in np.concatenate([np.stack([a, b], -1), np.stack([-a, b], -1)[::-1]])]
            ink.line(pts[:max(2, int(400 * isle))], WHITE, 4, min(1, isle * 2), 0.8)
            ink.text("never flips", MID, cy, 56, WHITE, ease(now, at("h4", "ever.") - 0.8, 0.6) * frame)
        z = window(now, S["h5"] + 2.2, S["h6"] - 0.5)
        if z > 0:
            ink.text("{:,.0f}×".format(2 ** deep), 1730, 985, 70, WHITE, z)

    def neighbours(self, ink, k):
        S, now = self.S, self.now
        P = DATA["pair"]
        for i, (x, col) in enumerate(((560, AMB), (1360, ICE))):
            T, f = DATA["pairs"][i], P[3 + i]
            s = 2.5 * max(0, now - S["h6"] - 0.5)                   # 2.5 times faster than real
            # the picture of the two dots themselves
            ink.c.drawRect(skia.Rect.MakeXYWH(MID - 62 + 62 * i, 90, 60, 60), fill(int(flip_hex(f)), k))
            ink.c.drawRect(skia.Rect.MakeXYWH(MID - 62 + 62 * i, 90, 60, 60), pen(col, 3, k))
            ink.line([(MID - 32 + 62 * i, 160), (x, 290)], col, 2.5, 0.7 * k, 0.3)
            n = int(min(s, 60) * 240)
            if n > 8:
                trail(ink, tips(T[max(0, n - 500):n:4]) * 140 + (x, 560), col, k, 3)
            rod(ink, row(T, s), x, 560, 140, col, k, 6, 13)
            ink.text("flips after %.1f s" % f if f < 60 else "flips after %d min %d s" % (f // 60, f % 60), x, 890, 54, col, k * (ease(now, self.at("h6", "seconds.") - 0.3, 0.5) if i == 0 else ease(now, self.at("h6", "neighbour") + 0.5, 0.5)))

    def s_end(self, ink, u, t):
        S, now = self.S, self.now
        self.duo(ink, now, S["h9"] + 0.1, ease(t, 0, 0.8) * (1 - ease(now, self.dur - 2.4, 2.0)))
        ink.text("0.001°", 1700, 220, 64, WHITE, window(now, self.at("h8", "one") - 0.2, S["h9"] + 1.5))

    def thumbnail(self, out):
        self.frame(self.when("h5"), False)                        # makes the ink
        ink = self.ink
        ink.begin()
        self.picture_of_flips(ink, 2.05, 1.0)
        shade = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(1200, 0)], [skia.Color(5, 8, 16, 245), skia.Color(5, 8, 16, 0)], [0.5, 1])
        ink.c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=shade))
        for s, y, size, col in (("How", 260, 190, WHITE), ("Chaos", 560, 390, AMB), ("Is Born", 800, 210, WHITE)):
            ink.c.drawString(s, 90, y, serif(size), pen(BG, 24, 0.8))
            ink.c.drawString(s, 90, y, serif(size), fill(col))
        ink.end()
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 93)

    # ---- sound
    def sounds(self, m):
        S, E = self.S, self.E
        x = np.arange(0, len(m.music), 480) / K.SR                # where nobody talks the music comes forward
        g = np.ones(len(x))
        for (i, *_), (j, *_) in zip(self.lines, self.lines[1:] + [("end",)]):
            b = S.get(j, self.dur + 3)
            if b - E[i] > 3:
                g = np.maximum(g, 1 + 1.7 * np.clip(np.minimum(x - E[i] - 0.2, b - x) / 1.2, 0, 1))
        m.music *= np.interp(np.arange(len(m.music)), x * K.SR, g).astype(np.float32)
        for k in CHAPTERS:
            m.thud(S[k + "1"] - 3.3, 0.22, 52)
            m.add(S[k + "1"] - 3.3, m.tone(220, 3, 1.4, (1, 0.5, 0.2)), 0.07)
        for t, x, _ in self.years:                                # every year is a note
            if t < S["d10"] - 0.2:
                scale = [p + 12 * o for o in range(4) for p in (0, 2, 3, 5, 7, 8, 10)]
                loud = 0.085 if E["d8"] < t < S["d9"] else 0.028
                m.add(t, m.tone(220 * 2 ** (scale[int(np.clip(round(x * 21), 0, 21))] / 12), 0.7, 7, (1, 0.25, 0.06)), loud)
        for t in (S["a3"] + 0.55, E["c2"] + 0.5, E["c3"] + 0.35, E["f9"] + 0.2, S["h9"] + 0.1):
            m.whoosh(t, 0.10)
        m.riser(S["h5"] + 6, S["h6"] - 0.5, 0.10)
        u = np.arange(int((S["h6"] - S["h5"]) * K.SR)) / K.SR     # the zoom: chords that keep growing
        T = u[-1]
        for i, f in enumerate((55, 110, 164.8, 220, 329.6, 440)):
            m.add(S["h5"] + 0.5, np.sin(2 * PI * f * u) * np.clip(u / T * 6 - i, 0, 1) * np.clip((T - u) / 1.2, 0, 1), 0.030)
        m.riser(E["f9"], E["f9"] + 6, 0.05)
        hit = E["g5"] - 0.15
        m.thud(hit, 0.6, 44)
        m.add(hit, m.noise(2.2, 60, 500), 0.12)
        m.add(E["h10"] + 0.3, m.tone(110, 5, 0.8, (1, 0.6, 0.3, 0.2)), 0.12)


def flip_hex(f):
    c = flip_colours(np.array([[f]]))[0, 0]
    return (int(c[0]) << 16) | (int(c[1]) << 8) | int(c[2])


def load_more():
    """The small pendulums of chapter 8, and the two neighbours."""
    n = 13
    DATA["mini"] = np.stack([C.double((i + 0.5) / n * 2 * PI - PI, (j + 0.5) / n * 2 * PI - PI, 14, 120, 12) for i in range(n) for j in range(n)])
    if "pair" in DATA:
        a, b, px = DATA["pair"][:3]
        DATA["pairs"] = [C.double(x, b, 25, 240, 4) for x in (a, a + px)]


if __name__ == "__main__":
    if "--sims" in sys.argv:
        for k in range(LEVELS + 1):
            key(k)
            print("picture", k, "of", LEVELS, flush=True)
        print(pair())
    else:
        if "--voice" not in sys.argv:
            load(os.environ.get("KEYS") != "0")
            load_more()
        Film.main()
