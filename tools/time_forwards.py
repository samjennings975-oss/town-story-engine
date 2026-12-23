"""Why Time Only Goes Forwards: a 10 and a half minute widescreen physics video in the serious look (1920x1080, narrated, no people).

    .venv/bin/python tools/time_forwards.py --voice                  record the narrator, print when each line is said
    .venv/bin/python tools/time_forwards.py --stills d6+4,g4 dir     a few frames
    .venv/bin/python tools/time_forwards.py --sheet sheet.jpg        every line and every silence, small
    .venv/bin/python tools/time_forwards.py out.mp4                  the whole video
    .venv/bin/python tools/time_forwards.py --thumbnail out.jpg

The words are in time_script.py, the simulations in time_sims.py.
    simulated      the ink (flat slices of a fluid), the 300 balls and both ways back, the matter clumping under gravity, the entropy line
                   (100 balls hopping between two halves), the four ball tally, the planet, the two ball collision
    calculated     16 arrangements, 2^100, 40 trillion years, molecules in a 0.05 ml drop, the ways to place the dots in "Entropy"
    illustration   the oldest light (random spots of about the right size), ice and water, the freezer bars, the deep dips, the brain,
                   the galaxies, the black holes
Sources: Stanford Encyclopedia of Philosophy (Thermodynamic Asymmetry in Time; Boltzmann's Work), Lebowitz arXiv 0709.0724 (gravity, Penrose's
number), Lineweaver and Egan 2008 (twenty photons), arXiv 1107.5086 (Sun and black hole), ESA (oldest light), Adams and Laughlin 1997 and PBS
Nova (the end), Discover (B mesons), Quanta (Boltzmann brains, dark energy).
"""
import math
import os
import sys

import numpy as np
import skia

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import short_kit as K  # noqa: E402
import wide_kit as WK  # noqa: E402
import monster_draw as D  # noqa: E402
import time_sims as T  # noqa: E402
from monster_draw import MINT, VIO  # noqa: E402
from piston_function import AMB, BG, GREY, ICE, ROSE, WHITE, ease, fill, image, lerp, mix, pen, poly, serif, window  # noqa: E402
from time_script import SCRIPT  # noqa: E402

PI, MID, W, H = math.pi, 960, 1920, 1080
DATA = {}                                                         # shared by every process
CHAPTERS = {"b": "The laws don't care", "c": "Counting", "d": "Entropy", "e": "Reverse everything", "f": "The hole in the argument", "g": "A lucky accident?",
            "h": "The smoothest thing ever", "i": "The end"}
WARM = 0xFF8A4C


def spiral(n, rng, arms=2):
    u = np.sqrt((np.arange(n) + 0.5) / n)
    th = 5.2 * np.log(0.06 + u) + 2 * PI / arms * rng.integers(0, arms, n) + rng.normal(0, 0.34, n)
    return np.stack([u * np.cos(th), rng.normal(0, 0.032, n) * (1.2 - u), u * np.sin(th)], -1).astype(np.float32)


def urn(steps, start, n=100, seed=1):
    """100 balls, each step one at random changes sides. log of the number of arrangements, 0 to 1."""
    rng, k, out = np.random.default_rng(seed), start, np.empty(steps)
    lg = np.array([math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) for i in range(n + 1)])
    for i in range(steps):
        out[i] = lg[k]
        k += 1 if rng.random() > k / n else -1
    return out / lg.max()


def load():
    if DATA:
        return
    d, rng = DATA, np.random.default_rng(2)
    d["ink"] = T.get("ink")["p"]
    d["inkcol"] = D.ramp(rng.uniform(0, 1, d["ink"].shape[1]) ** 1.5, (0xFF9A3C, AMB, 0xFFF0C8))
    d.update(T.get("balls"))
    g = T.get("gravity")
    d["grav"], c = g["x"], np.log(g["crowd"] + 1)
    d["crowd"] = np.clip((c - 0.7) / 4.2, 0, 1).astype(np.float32)
    d["gravcol"] = D.ramp(d["crowd"], (0x3A5C9E, 0x6C8FE0, VIO, WARM, AMB, 0xFFF6DC))
    d["loose"] = rng.uniform(-0.5, 0.5, (d["grav"].shape[1], 3)).astype(np.float32) / T.SIDE
    s = T.get("sky")
    v = np.clip(0.5 + 0.21 * s["v"], 0, 1)
    d["sky"] = [np.dstack([D.ramp(q.ravel(), (0x1D3F8F, 0x4E8FE0, 0xF3E6C4, 0xF09A3E, 0xB8371E)).reshape(q.shape + (3,)) * 255, 255 * s["edge"]]) for q in (v, np.full_like(v, 0.62))]
    d["gal"] = spiral(150000, rng)
    r = np.linalg.norm(d["gal"], axis=1)
    d["galcol"] = D.ramp(np.clip(r * 0.8 + rng.normal(0, 0.12, len(r)), 0, 1), (0xFFF0CC, AMB, WARM, VIO, ICE))
    d["die"] = rng.uniform(0, 1, len(r))
    d["mini"] = spiral(1500, rng)
    d["brain"], d["braincol"] = brain(rng)
    d["walk"] = rng.normal(0, 1, (d["ink"].shape[1], 2)).astype(np.float32)
    d["pick"] = rng.choice(d["grav"].shape[1], d["ink"].shape[1], False)
    d["climb"], d["flat"] = np.convolve(urn(1100, 0), np.ones(5) / 5, "valid"), urn(6000, 50, seed=5)
    k = rng.integers(0, 2, (4000, 4)).sum(1)
    d["tally"] = np.array([np.cumsum(k == i) for i in range(5)])


def brain(rng):
    """A made-up brain: folds are where a wavy function is near zero on two bulges, a small ball at the back and a stem."""
    n = 520000
    p = rng.normal(0, 1, (n, 3))
    p /= np.linalg.norm(p, axis=1, keepdims=True)
    f = np.zeros(n)
    for _ in range(26):
        k = rng.normal(0, 1, 3)
        k *= rng.uniform(15, 22) / np.linalg.norm(k)
        f += np.sin(p @ k + rng.uniform(0, 2 * PI))
    f /= 3.6
    keep = np.abs(f) < 0.13 + 0.03 * rng.normal(0, 1, n)
    q = p[keep] * (1.22, 0.86, 0.80) * (1 - 0.05 * (np.abs(f[keep])[:, None] < 0.05))
    q[:, 2] += np.where(q[:, 2] > 0, 0.055, -0.055)
    q[:, 1] = np.where(q[:, 1] < -0.32, -0.32 + (q[:, 1] + 0.32) * 0.45, q[:, 1])
    m = 15000
    c = rng.normal(0, 1, (m, 3))
    c /= np.linalg.norm(c, axis=1, keepdims=True)
    c = c[np.abs(np.sin(c[:, 1] * 17)) < 0.4] * (0.42, 0.27, 0.5) + (-0.72, -0.62, 0)
    a, u = rng.uniform(0, 2 * PI, 5000), rng.uniform(0, 1, 5000)
    st = np.stack([-0.30 - 0.16 * u + 0.13 * np.cos(a) * (1 - 0.4 * u), -0.50 - 0.62 * u, 0.13 * np.sin(a) * (1 - 0.4 * u)], -1)
    P = np.concatenate([q, c, st]).astype(np.float32)
    return P, D.ramp(np.clip(0.5 + 0.4 * P[:, 0] + 0.2 * P[:, 1], 0, 1), (VIO, ROSE, AMB, 0xFFF0C8))


def fold(x, a, b):
    """A straight path, bounced between two walls."""
    q = np.mod(np.asarray(x) - a, 2 * (b - a))
    return a + np.where(q > b - a, 2 * (b - a) - q, q)


def orbit(M, e=0.55):
    E = M
    for _ in range(12):
        E = E - (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    return math.cos(E) - e, math.sqrt(1 - e * e) * math.sin(E)


class Film(WK.Wide):
    SCRIPT = SCRIPT
    MUSIC, START, CRF, RATE = "calm", 1.0, 20, 14
    SAY = {"f3": "Easy, water. There are far more ways to be water."}
    NUMBERS = {tuple(K.bare(w) for w in k.split()): v for k, v in {
        "eighteen seventies": "1870s", "eighteen seventy-six": "1876", "eighteen nineties": "1890s", "three hundred and eighty thousand": "380,000", "a hundred and twenty-three": "123"}.items()}

    @property
    def SCENES(self):
        out = [("a1", 0, "s_ink"), ("a3", -0.3, "s_dive")]
        for line, f in (("b1", "s_two"), ("b3", "s_planet"), ("b4", "s_laws"), ("b5", "s_many"), ("c1", "s_four"), ("c5", "s_hundred"), ("c7", "s_wait"), ("c8", "s_drop"), ("c9", "s_bloom"),
                        ("d1", "s_word"), ("d2", "s_ways"), ("d4", "s_stone"), ("d5", "s_climb"), ("d6", "s_freezer"), ("e1", "s_reverse"), ("e4", "s_nudge"), ("e5", "s_pair"), ("f1", "s_hole"),
                        ("f2", "s_ice"), ("f5", "s_three"), ("f6", "s_freak"), ("f7", "s_past"), ("f8", "s_chain"), ("f9", "s_fly"), ("g1", "s_flat"), ("g3", "s_dips"), ("g4", "s_brain"),
                        ("g5", "s_theory"), ("g6", "s_glow"), ("h1", "s_sky"), ("h3", "s_match"), ("h4", "s_pull"), ("h5", "s_boxes"), ("h6", "s_sun"), ("h7", "s_hole2"), ("h8", "s_penrose"),
                        ("h9", "s_zeros"), ("h10", "s_why"), ("i1", "s_line"), ("i2", "s_stars"), ("i3", "s_holes"), ("i4", "s_nothing"), ("i5", "s_same"), ("i6", "s_arrow"), ("i7", "s_final"), ("i9", "s_last")):
            if line[1:] == "1":
                out.append((line, -3.5, "s_card"))
            out.append((line, -0.5 if line[1:] == "1" else -0.3, f))
            if line == "h5":
                out.append(("h6", -12.9, "s_web"))
        return out

    # ------------------------------------------------------------------ small helpers
    def s_card(self, ink, u, t):
        nxt = min((k for k in CHAPTERS if self.S[k + "1"] > self.now - 0.6), key=lambda k: self.S[k + "1"])
        ink.text(CHAPTERS[nxt], MID, 480, 120, WHITE, ease(t, 0.3, 0.7))
        q = 320 * ease(t, 0.5, 1.4)
        ink.line([(MID - q, 590), (MID + q, 590)], AMB, 3, 0.9, 0.9)

    @staticmethod
    def big(ink, s, x, y, size, col=WHITE, a=1.0, align=0.5, glow=0.35):
        if a > 0.01:
            ink.text(s, x, y, size, col, a, align)
            f = serif(size)
            ink.q.drawString(s, x - f.measureText(s) * align, y + size * 0.33, f, fill(col, a * glow))

    @staticmethod
    def box(ink, x, y, w, h, a=1.0, col=WHITE, th=5, back=0.03, r=10):
        R = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
        ink.c.drawRRect(R, fill(col, back * a))
        ink.c.drawRRect(R, pen(col, th, a))
        ink.q.drawRRect(R, pen(col, th + 4, 0.35 * a))

    @staticmethod
    def floor(ink, y=870, a=1.0):
        """Nothing shows behind the words."""
        shade = skia.GradientShader.MakeLinear([skia.Point(0, y), skia.Point(0, 955)], [skia.Color(7, 11, 20, 0), skia.Color(7, 11, 20, int(255 * a))])
        ink.c.drawRect(skia.Rect.MakeXYWH(0, y, W, H - y), skia.Paint(Shader=shade))
        ink.q.drawRect(skia.Rect.MakeXYWH(0, 930, W, 150), fill(0, a))

    @staticmethod
    def play(ink, back, a):
        """The little sign on a film: >> or <<."""
        s = -1 if back else 1
        ink.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, 62, 345, 84), 42, 42), fill(BG, 0.72 * a))
        ink.q.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, 62, 345, 84), 42, 42), fill(0, 0.72 * a))
        for i in ((0, 1) if back else (0,)):
            x = 140 + 38 * i
            p = poly([(x - 16 * s, 82), (x - 16 * s, 126), (x + 18 * s, 104)], True)
            ink.c.drawPath(p, fill(WHITE, 0.8 * a))
            ink.q.drawPath(p, fill(WHITE, 0.3 * a))
        ink.text("backwards" if back else "forwards", 230 if back else 185, 104, 44, WHITE, 0.8 * a, 0)

    @staticmethod
    def glow(ink, x, y, r, col, a):
        if a > 0.004:
            s = skia.GradientShader.MakeRadial(skia.Point(x, y), r, [skia.Color(*(int(q) for q in D.arr(col)), int(255 * min(1, a) * z)) for z in (1, 0.72, 0.36, 0.13, 0.035, 0)], [0, 0.18, 0.38, 0.6, 0.8, 1])
            ink.c.drawCircle(x, y, r, skia.Paint(Shader=s, AntiAlias=True))

    # ---- ink
    @staticmethod
    def inkpos(tau):
        f = max(0.0, min(len(DATA["ink"]) - 1.001, tau * T.INK_FPS))
        i = int(f)
        p = DATA["ink"][i].astype(np.float32)
        p += (DATA["ink"][i + 1].astype(np.float32) - p) * (f - i)
        p = p / 32 + np.array([0, T.TOP], np.float32)
        if tau < 0:                                               # still above the water
            p[:, 1] += 420 * tau - 60 * tau * tau
        return p

    def water(self, ink, tau, a=1.0):
        x = np.linspace(0, W, 240)
        r = np.abs(x - MID)
        y = np.full(240, float(T.TOP))
        if tau > 0:
            front = 330 * tau
            y -= 20 * np.exp(-tau * 0.55) * np.exp(-((r - front) / 150) ** 2) * np.cos((r - front) / 26) + 34 * math.exp(-tau * 3.0) * math.cos(tau * 9) * np.exp(-(r / 60) ** 2)
        p = poly(list(zip(x, y)) + [(W, 975), (0, 975)], True)
        shade = skia.GradientShader.MakeLinear([skia.Point(0, T.TOP), skia.Point(0, 960)], [skia.Color(40, 90, 150, int(70 * a)), skia.Color(20, 50, 100, 0)])
        ink.c.drawPath(p, skia.Paint(Shader=shade, AntiAlias=True))
        ink.line(np.stack([x, y], -1), ICE, 3, 0.65 * a, 0.5)

    @staticmethod
    def dye(tau):
        return float(np.interp(tau, (0, 2.5, 10), (0.028, 0.085, 0.24)))      # thin threads need more light than a full drop

    def drop(self, ink, tau, a=1.0, surface=True):
        if surface:
            self.water(ink, tau, a)
        D.cloud(ink, self.inkpos(tau), DATA["inkcol"], self.dye(tau), a, 0.5, None, 0.9)
        self.floor(ink)

    def s_ink(self, ink, u, t):
        S, now = self.S, self.now
        flip = S["a2"] - 0.35
        if now < flip:
            tau = lerp(10.5, -0.75, ease(now, 0.0, flip) * 0.35 + 0.65 * max(0, min(1, now / flip)))
        else:
            tau = -0.75 + (now - flip) * 1.02
        self.drop(ink, tau, ease(now, 0, 1.2))
        self.play(ink, True, ease(now, S["a1"], 0.5) * (1 - ease(now, flip - 0.2, 0.3)))
        self.play(ink, False, ease(now, flip + 0.1, 0.3))

    def s_dive(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        stop = at("a4", "never") - 0.4
        tau = 5.8 - 0.30 * (min(now, stop) - S["a3"])
        z = math.exp(math.log(17) * ease(now, S["a3"] + 0.2, 5.0))
        one = 60123
        p = self.inkpos(tau)
        c = p[one]
        q = (p - c) * z + (lerp(c[0], MID, ease(z, 1, 3)), lerp(c[1], 480, ease(z, 1, 3)))
        dark = ease(now, E["a4"] + 0.1, 0.7)
        near = (q[:, 0] > -30) & (q[:, 0] < W + 30) & (q[:, 1] > -30) & (q[:, 1] < 960)
        k = ease(z, 2.5, 6)
        a = 1 - 0.86 * dark
        if z < 1.6:
            self.water(ink, tau, 1 - ease(z, 1, 0.5))
        D.cloud(ink, q[near], DATA["inkcol"][near], lerp(self.dye(tau), 0.55, k), a, 0.5, None, lerp(0.9, 5.0, k))
        if k > 0.3:
            v = (self.inkpos(tau - 0.1) - p)[near]
            r, s = q[near], np.hypot(*v.T)
            rng = np.random.default_rng(1)
            for i in rng.permutation(len(r))[:130]:
                n = 40 + min(44, 8 * s[i])
                d = v[i] / max(s[i], 1e-3) * n
                ink.arrow(*r[i], r[i][0] + d[0], r[i][1] + d[1], WHITE, 4, 0.95 * a * ease(k, 0.3, 0.7), 18, 0.3)
        self.floor(ink)
        self.play(ink, True, ease(now, at("a3", "backwards") - 0.2, 0.4) * (1 - ease(now, stop, 0.4)))
        self.big(ink, "Why Time Only Goes Forwards", MID, 470, 136, WHITE, ease(now, E["a4"] + 0.3, 1.0), glow=0.6)

    def s_bloom(self, ink, u, t):
        self.drop(ink, -0.5 + 0.62 * t)

    # ------------------------------------------------------------------ 2. the laws don't care
    @staticmethod
    def crash(tau, v=1.0, r=0.17, b=0.16):
        """Two equal balls. tau = 0: they touch."""
        d = math.sqrt(4 * r * r - b * b)
        p, q = np.array([-d / 2, b / 2]), np.array([d / 2, -b / 2])
        a, w = np.array([v, 0.0]), np.array([-v, 0.0])
        if tau > 0:
            n = (q - p) / (2 * r)
            k = (a - w) @ n
            a, w = a - k * n, w + k * n
        return p + a * tau, q + w * tau

    def pair(self, ink, tau, x, y, px, a=1.0, sign=1):
        for i, col in enumerate((AMB, ICE)):
            for j in range(9, 0, -1):
                p = self.crash(tau - 0.05 * j * sign)[i] * (px, -px)
                ink.c.drawCircle(x + p[0], y + p[1], 0.17 * px * (1 - 0.05 * j), fill(col, 0.05 * a))
            p = self.crash(tau)[i] * (px, -px)
            D.ball(ink, x + p[0], y + p[1], 0.17 * px, col, a, 0.45)

    def s_two(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        side = ease(now, S["b2"] - 0.3, 0.6)
        if side < 1:
            self.pair(ink, max(-1.45, (now - at("b1", "hit") - 0.1) * 1.1), MID, 460, 520, 1 - side)
        if side > 0:
            swap = ease(now, E["b2"] + 2.1, 0.9)
            tau = (now - S["b2"]) % 2.6 / 2.6 * 2.8 - 1.4
            for i, s in enumerate((1, -1)):
                x = lerp(490, 1430, i if swap <= 0 else (1 - swap if i else swap)) if swap else (490, 1430)[i]
                y = 440 - math.sin(PI * swap) * (120 if i else -120) * 0.6
                ink.c.save()
                ink.q.save()
                R = skia.Rect.MakeXYWH(x - 430, y - 300, 860, 600)
                ink.c.clipRect(R)
                ink.q.clipRect(R)
                self.pair(ink, tau * s, x, y, 330, side, s)
                ink.c.restore()
                ink.q.restore()
                self.box(ink, x - 430, y - 300, 860, 600, side, GREY, 4)
                self.big(ink, "AB"[i], x, y + 370, 90, WHITE, side)

    def s_planet(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        turn = at("b3", "backwards")
        w = 1.75
        s = now - turn
        M = -w * abs(s) if abs(s) > 0.5 else -w * (s * s + 0.25)   # slows down, stops and goes back
        a = ease(t, 0, 0.6)
        x0, y0, px = 900, 460, 430
        k = np.linspace(0, 2 * PI, 160)
        ink.line(np.stack([x0 + px * (np.cos(k) - 0.55), y0 - px * math.sqrt(1 - 0.55 ** 2) * np.sin(k)], -1), GREY, 2.5, 0.5 * a, 0.2)
        d = 1 if s < 0 else -1
        for j in range(40, 0, -1):
            m = M - 0.018 * j * d * min(1, abs(s) * 2)
            p = orbit(m)
            ink.dot(x0 + px * p[0], y0 - px * p[1], 10 * (1 - j / 42), ICE, 0.16 * a, 0.4)
        p = orbit(M)
        ink.dot(x0, y0, 40, AMB, a, 1.1)
        D.ball(ink, x0 + px * p[0], y0 - px * p[1], 24, ICE, a, 0.5)
        ink.tex(r"F=\frac{G\,m_1m_2}{r^2}", 1530, 450, 125, WHITE, ease(now, at("b3", "Newton's") - 0.4, 0.6), ease(now, at("b3", "Newton's") - 0.4, 1.2), glow=0.3)
        self.play(ink, True, ease(now, turn, 0.4))

    def s_laws(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        flip = at("b4", "care") - 0.1
        out = 1 - ease(now, at("b4", "exception") - 0.7, 0.7)
        a, k = ease(t, 0, 0.6) * out, ease(now, flip, 0.8)
        back = ease(now, flip + 1.4, 0.8)
        ink.tex(r"m\,\frac{d^2x}{dt^2}=F", MID, 420, 210, WHITE, a * max(1 - k, back), ease(t, 0.1, 1.3), glow=0.3)
        ink.tex(r"m\,\frac{d^2x}{(-dt)^2}=F", MID, 420, 210, WHITE, a * k * (1 - back), glow=0.3)
        ink.tex(r"t\;\rightarrow\;-t", MID, 700, 110, ROSE, ease(now, flip - 0.7, 0.5) * out, glow=0.5)
        self.big(ink, "nothing changes", MID, 830, 70, MINT, back * out)
        k = ease(now, at("b4", "exception") - 0.3, 1.8)
        if k > 0:                                                 # a track curling up, as in an old particle detector
            fade = 1 - ease(now, self.E["b4"] - 1.3, 1.2)
            for j, (sg, col, x0) in enumerate(((1, ROSE, 0.0), (-1, ICE, 0.0))):
                s = np.linspace(0, 1, 260)[:max(2, int(260 * k))]
                r = 300 * np.exp(-2.6 * s) * (1 if j == 0 else 0.8)
                th = 9 * s
                z = np.cumsum(np.exp(1j * th * np.exp(0.9 * s)) * r) * 0.016
                ink.line(np.stack([MID + sg * z.imag * 2.6, 800 - z.real * 3.1], -1), col, 5, 0.9 * fade, 0.7)
            ink.line([(MID, 900), (MID, 800)], WHITE, 3, 0.7 * fade, 0.5, (10, 12))

    def s_many(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        n = int(2 * math.exp(math.log(4500) * ease(now, at("b5", "With") - 0.8, E["b5"] - at("b5", "With") + 1.6)))
        rng = np.random.default_rng(4)
        p0, v = rng.uniform(0, 1, (9000, 2)), rng.normal(0, 1, (9000, 2))
        v[:2] = (0.9, 0.5), (-0.7, 0.6)
        r = lerp(46, 3.0, min(1, math.log(n / 2) / math.log(4500)) ** 0.6)
        x, y = fold(p0[:n, 0] * 1700 + v[:n, 0] * 190 * t, 120 + r, 1800 - r), fold(p0[:n, 1] * 740 + v[:n, 1] * 190 * t, 100 + r, 860 - r)
        a = ease(t, 0, 0.5)
        self.box(ink, 115, 95, 1690, 770, a, GREY, 4)
        k = ease(math.log(n), math.log(110), math.log(700 / 110))   # from separate dots to a cloud, without a jump in brightness
        if k < 1:
            for i in range(n):
                ink.dot(x[i], y[i], r, AMB if i % 2 == 0 else ICE, a * (1 - k), 0.4)
        if k > 0:
            c = np.where((np.arange(n) % 2 == 0)[:, None], D.arr(AMB) / 255, D.arr(ICE) / 255).astype(np.float32)
            D.cloud(ink, np.stack([x, y], -1), c, 1.8, a * k, 0.4, None, r * 0.75)

    # ------------------------------------------------------------------ 3. counting
    def halves(self, ink, x, y, w, h, a, mid=1.0):
        self.box(ink, x, y, w, h, a)
        ink.line([(x + w / 2, y + 6), (x + w / 2, y + h - 6)], GREY, 3, 0.8 * a * mid, 0.3, (14, 12))

    @staticmethod
    def bounce(n, t, x, y, w, h, r, speed, seed=3):
        rng = np.random.default_rng(seed)
        p, v = rng.uniform(0, 1, (n, 2)), rng.normal(0, 1, (n, 2))
        v = v / np.linalg.norm(v, axis=1, keepdims=True) * rng.uniform(0.7, 1.3, (n, 1)) * speed
        return np.stack([fold(x + r + p[:, 0] * (w - 2 * r) + v[:, 0] * t, x + r, x + w - r), fold(y + r + p[:, 1] * (h - 2 * r) + v[:, 1] * t, y + r, y + h - r)], -1)

    def s_four(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        FOUR = (AMB, ICE, ROSE, MINT)
        grid, last = ease(now, at("c2", "sixteen") - 0.8, 0.8), ease(now, S["c4"] - 0.3, 0.7)
        one = ease(t, 0, 0.6) * (1 - grid)
        if one > 0.01:
            self.halves(ink, 460, 170, 1000, 620, one)
            k = ease(now, S["c2"] - 0.1, 0.6)
            for i, p in enumerate(self.bounce(4, now, 460, 170, 1000, 620, 42, 330)):
                D.ball(ink, *p, 42 * k, FOUR[i], one * k, 0.4)
        g = grid * (1 - last)
        if g > 0.01:
            red, gold = ease(now, at("c3", "one") - 0.1, 0.4), ease(now, at("c3", "six") - 0.1, 0.4)
            order = sorted(range(16), key=lambda m: (-bin(m).count("1"), -m))
            for j, m in enumerate(order):
                x, y = 75 + 222 * (j % 8), 210 + 330 * (j // 8)
                b = g * ease(now, at("c2", "sixteen") - 0.6 + 0.07 * j, 0.4)
                n = bin(m).count("1")
                hit = red if n == 4 else gold if n == 2 else 0
                dim = 1 - (0.4 * gold if n == 4 else 0.65 * red * (1 - gold) if n == 2 else 0.65 * max(red, gold))
                self.box(ink, x, y, 200, 240, b * dim, mix(GREY, ROSE if n == 4 else AMB, hit), 4 + 3 * hit, 0.03 + 0.10 * hit)
                ink.line([(x + 100, y + 5), (x + 100, y + 235)], GREY, 2, 0.6 * b * dim, 0, (8, 8))
                for i in range(4):
                    left = m >> (3 - i) & 1
                    D.ball(ink, x + (50 if left else 150), y + 36 + 56 * i, 21, FOUR[i], b * dim, 0.25)
            self.big(ink, "all left: 1", 480, 850, 72, ROSE, g * red)
            self.big(ink, "even split: 6", 1420, 850, 72, AMB, g * gold)
        if last > 0:
            self.halves(ink, 130, 200, 860, 560, last)
            for i, p in enumerate(self.bounce(4, now * 1.5, 130, 200, 860, 560, 40, 420)):
                D.ball(ink, *p, 40, FOUR[i], last, 0.4)
            n = int(8 + 3900 * ease(now, S["c4"], E["c4"] - S["c4"]) ** 2)
            q = DATA["tally"][:, n] / n
            for i in range(5):
                x, h = 1130 + 145 * i, 1400 * q[4 - i]
                c = ROSE if i == 0 else AMB if i == 2 else ICE
                ink.c.drawRect(skia.Rect.MakeXYWH(x, 760 - h, 105, h), fill(c, 0.85 * last))
                ink.q.drawRect(skia.Rect.MakeXYWH(x, 760 - h, 105, h), fill(c, 0.35 * last))
                ink.text("%d" % (4 - i), x + 52, 805, 56, WHITE, last)
            ink.text("balls on the left", 1470, 875, 48, GREY, last)

    def spike(self, ink, x, y, w, h, a, k=1.0, red=0.0):
        c = np.array([math.comb(100, i) for i in range(101)], float)
        c /= c.max()
        b = w / 101
        for i in range(101):
            q = h * c[i] * k
            if q > 0.6:
                ink.c.drawRect(skia.Rect.MakeXYWH(x + (100 - i) * b, y - q, b - 2, q), fill(AMB, 0.9 * a))
                ink.q.drawRect(skia.Rect.MakeXYWH(x + (100 - i) * b, y - q, b - 2, q), fill(AMB, 0.4 * a))
        ink.line([(x, y), (x + w, y)], GREY, 3, a, 0.1)
        for s, q in (("100", 0), ("50", 0.5), ("0", 1)):
            ink.text(s, x + w * q, y + 42, 48, GREY, a)
        ink.text("balls on the left", x + w / 2, y + 98, 48, GREY, a)
        if red > 0:
            ink.arrow(x + 4, y - 120, x + 4, y - 14, ROSE, 5, red * a, 24)
            self.big(ink, "1 way", x + 4, y - 160, 60, ROSE, red * a)

    def s_hundred(self, ink, u, t):
        now, at, S = self.now, self.at, self.S
        up, num = ease(now, at("c5", "hundred") - 0.5, 0.9), ease(now, S["c6"] - 0.2, 0.8)
        y0 = lerp(200, 95, num)
        self.halves(ink, 130, y0, 860, 560, 1)
        r = lerp(40, 20, up)
        n = int(4 + 96 * up)
        for i, p in enumerate(self.bounce(100, now, 130, y0, 860, 560, r, 260)[:n]):
            D.ball(ink, *p, r, (AMB, ICE, ROSE, MINT)[i % 4], 1, 0.3)
        self.spike(ink, 1130, y0 + 530, 660, 480, up, ease(now, at("c5", "hundred"), 1.2), ease(now, at("c6", "one") - 0.2, 0.5))
        s = "1,267,650,600,228,229,401,496,703,205,376"
        k = ease(now, S["c6"] + 0.2, 4.0)
        f = serif(88)
        self.big(ink, s[:int(len(s) * k + 0.5)], MID - f.measureText(s) / 2, 850, 88, WHITE, num, 0)

    def s_wait(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        end = ease(now, E["c7"] + 0.5, 0.8)
        a = 1 - end
        k = ease(now, S["c7"] + 0.1, 0.5) * a
        self.big(ink, "1,000,000,000 shuffles a second", MID, 170, 84, ICE, k * (1 - ease(now, at("c7", "universe") - 0.3, 0.5)))
        b = at("c7", "forty") - 0.5
        q = k * (1 - ease(now, b - 0.4, 0.5))
        if q > 0.01:
            self.halves(ink, 530, 270, 860, 560, q)
            f = now * 9
            p = [self.bounce(100, 0, 530, 270, 860, 560, 20, 1, 50 + int(f) + j) for j in (0, 1)]
            for i, (v, w0) in enumerate(zip(*p)):
                D.ball(ink, *(v + (w0 - v) * ease(f % 1, 0, 0.8)), 20, (AMB, ICE, ROSE, MINT)[i % 4], q, 0.3)
        g = ease(now, at("c7", "universe") - 0.3, 0.6)
        s = max(0, now - b)
        full = 2910 * 34                                          # the age of the universe is 34 pixels wide
        w = min(full, 60 * s + 900 * s ** 2.6)
        pan = 0
        if s > 0:
            ink.c.drawRect(skia.Rect.MakeXYWH(140 - pan, 560, min(w, W), 90), fill(ROSE, 0.85 * a))
            ink.q.drawRect(skia.Rect.MakeXYWH(140 - pan, 560, min(w, W), 90), fill(ROSE, 0.4 * a))
            if w > W:
                for i in range(14):                               # it is still racing past the edge
                    x = W - ((now * 900 + i * 151) % 1900)
                    if x > 140:
                        ink.line([(W - x + 140, 575 + 60 * (i * 0.37 % 1)), (W - x + 220, 575 + 60 * (i * 0.37 % 1))], WHITE, 3, 0.35 * a, 0.3)
        self.big(ink, "waiting for all 100 on the left: 40 trillion years", 140, 735, 74, ROSE, ease(now, b, 0.5) * a, 0)
        ink.c.drawRect(skia.Rect.MakeXYWH(140, 330, 34, 90), fill(AMB, g * a))
        ink.q.drawRect(skia.Rect.MakeXYWH(140, 330, 34, 90), fill(AMB, 0.7 * g * a))
        self.big(ink, "age of the universe: 13.8 billion years", 210, 375, 74, AMB, g * a, 0)
        if end > 0:
            self.halves(ink, 130, 150, 860, 560, end)
            for i, p in enumerate(self.bounce(100, now * 2, 130, 150, 860, 560, 20, 260)):
                D.ball(ink, *p, 20, (AMB, ICE, ROSE, MINT)[i % 4], end, 0.3)
            self.spike(ink, 1130, 680, 660, 480, end)

    def s_drop(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        z = math.exp(-math.log(90) * ease(now, S["c8"] + 0.9, 3.2))
        x, y = 960, 470
        k = ease(now, at("c8", "One") - 0.5, 1.4)
        if z > 0.02:
            q = min(1, z * 14)
            self.halves(ink, x - 430 * z, y - 280 * z, 860 * z, 560 * z, q)
            if z > 0.1:
                for i, p in enumerate(self.bounce(100, now, -430, -280, 860, 560, 20, 260)):
                    D.ball(ink, x + p[0] * z, y + p[1] * z, 20 * z, (AMB, ICE, ROSE, MINT)[i % 4], 1, 0.3)
        if k > 0:                                                 # a drop, full of light
            rng = np.random.default_rng(3)
            n = 26000
            th, r = rng.uniform(0, 2 * PI, n), np.sqrt(rng.uniform(0, 1, n))
            X, Y = r * np.cos(th), r * np.sin(th)
            up = np.clip(-Y, 0, 1)
            X = X * (1 - 0.80 * up ** 1.5)
            Y = np.where(Y < 0, Y * 1.75, Y)
            zoom = lerp(6, 1, ease(now, at("c8", "One") - 0.9, 2.6)) * 235
            j = 0.012 * np.stack([np.sin(now * 3 + rng.uniform(0, 7, n)), np.cos(now * 2.6 + rng.uniform(0, 7, n))], -1)
            P = (np.stack([X, Y + 0.32], -1) + j) * zoom + (MID, 470)
            D.cloud(ink, P, np.broadcast_to(D.arr(ICE) / 255, (n, 3)).astype(np.float32), 0.75, k, 0.5, np.where(Y < 0, 1.75 * (1 - 0.80 * up ** 1.5), 1), 1.2)
            a = np.linspace(0, 2 * PI, 200)
            X, Y = np.cos(a), np.sin(a)
            X = X * (1 - 0.80 * np.clip(-Y, 0, 1) ** 1.5)
            Y = np.where(Y < 0, Y * 1.75, Y)
            ink.line(np.stack([X, Y + 0.32], -1) * zoom + (MID, 470), WHITE, 4, 0.9 * k, 0.6, close=True)
        self.big(ink, "1,670,000,000,000,000,000,000", MID, 875, 84, WHITE, ease(now, at("c8", "thousand") - 0.3, 0.6))
        self.floor(ink, 940)

    # ------------------------------------------------------------------ 4. entropy
    def s_word(self, ink, u, t):
        self.big(ink, "Entropy", MID, 470, 300, WHITE, ease(self.now, self.at("d1", "Entropy") - 0.25, 0.7), glow=0.6)

    def s_ways(self, ink, u, t):
        """60 dots on 84 places, or on 2,000: the places are drawn as they are counted."""
        now, at, S, E = self.now, self.at, self.S, self.E
        a = ease(t, 0, 0.6)
        if "ways" not in DATA:
            rng = np.random.default_rng(7)
            g = np.stack(np.meshgrid(np.arange(50), np.arange(40)), -1).reshape(-1, 2) - (24.5, 19.5)
            near = np.argsort((g ** 2).sum(1), kind="stable")[:84]
            out = []
            for places in (near, np.arange(2000)):
                st = [rng.choice(places, 60, False)]
                for _ in range(26):
                    s = st[-1].copy()
                    free = np.setdiff1d(places, s)
                    m = rng.choice(60, 20, False)
                    s[m] = rng.permutation(np.concatenate([free, s[m]]))[:20] if len(free) < 40 else rng.choice(free, 20, False)
                    st.append(s)
                out.append(np.array(st))
            DATA["ways"] = g, out, [round((math.lgamma(n + 1) - math.lgamma(61) - math.lgamma(n - 59)) / math.log(10)) for n in (84, 2000)]
        g, st, ways = DATA["ways"]
        beat = max(0.0, (now - at("d2", "rearrange") + 0.4) / 1.0)
        i, k = min(25, int(beat)), ease(beat % 1, 0.05, 0.7) if beat < 26 else 1
        for j, x in enumerate((490, 1430)):
            self.box(ink, x - 400, 110, 800, 640, a, GREY, 4)
            p, q = g[st[j][i]] * (15.4, 15.4), g[st[j][i + 1]] * (15.4, 15.4)
            for m in range(60):
                r = p[m] + (q[m] - p[m]) * k
                ink.dot(x + r[0], 430 + r[1], 7.4, AMB if (st[j][i][m] == st[j][i + 1][m]) else mix(0xFFF6DC, AMB, k), a, 0.6)
        b = [at("d3", "few") - 0.3, at("d3", "staggering") - 0.4]
        for j, x in enumerate((490, 1430)):
            v = ease(now, b[j], 0.5)
            n = ways[j] if j == 0 else int(lerp(1, ways[1], ease(now, b[1], 1.8)))
            ink.tex(r"\approx 10^{%d}\ \mathrm{ways}" % n, x, 840, 92, (ICE, WARM)[j], v, glow=0.3)
        self.big(ink, "low entropy", 490, 165, 60, ICE, ease(now, at("d3", "low") - 0.2, 0.5))
        self.big(ink, "high entropy", 1430, 60, 60, WARM, ease(now, at("d3", "high") - 0.2, 0.5))

    def s_stone(self, ink, u, t):
        now, at, S = self.now, self.at, self.S
        a = ease(t, 0, 0.8)
        if "stone" not in DATA:
            rng = np.random.default_rng(3)
            v = sum(np.kron(rng.normal(0, 1, (480 // s + 1, 1300 // s + 1)), np.ones((s, s)))[:480, :1300] * g for s, g in ((1, 5), (2, 4), (5, 2.2), (20, 1.2)))
            yy = np.linspace(1.15, 0.72, 480)[:, None]
            DATA["stone"] = np.clip((48 + v)[..., None] * yy[..., None] * (0.92, 0.98, 1.1), 0, 255).astype(np.uint8)
        R = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(310, 190, 1300, 480), 26, 26)
        ink.c.save()
        ink.c.clipRRect(R, True)
        ink.c.drawImage(image(DATA["stone"]), 310, 190, skia.SamplingOptions(), skia.Paint(Alphaf=a))
        ink.c.restore()
        ink.c.drawRRect(R, pen(0x8A93A6, 4, 0.7 * a))
        k = (now - S["d4"] - 1.6) / 4.0
        for dx, dy, c, al in ((3, 4, 0xB9C2D6, 0.55), (-2, -3, 0x000000, 0.9), (0, 0, 0x0C0F16, 1)):
            ink.tex(r"S = k\,\log\,W", MID + dx, 430 + dy, 215, c, al * a, k, glow=0)
        b = ease(now, at("d4", "carved") + 0.9, 0.6)
        for s, x, col in (("entropy", 440, AMB), ("the number of ways", 1440, ICE)):
            self.big(ink, s, x, 800, 72, col, b)
        ink.arrow(440, 755, 440, 545, AMB, 4, b, 20)
        ink.arrow(1440, 755, 1440, 545, ICE, 4, b, 20)

    def axes(self, ink, a, x0=260, x1=1700, y0=790, y1=150):
        ink.arrow(x0, y0, x1, y0, GREY, 4, a, 22, 0.2)
        ink.arrow(x0, y0, x0, y1, GREY, 4, a, 22, 0.2)
        ink.text("time", x1 - 40, y0 + 52, 56, GREY, a)
        ink.text("entropy", x0 - 20, y1 - 50, 56, GREY, a)

    def s_climb(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        self.axes(ink, ease(t, 0, 0.5))
        v = DATA["climb"][:700]
        k = max(2, int(700 * max(0, min(1, (now - S["d5"] - 0.2) / (E["d5"] - S["d5"])))))
        p = np.stack([262 + np.arange(k) * 2.0, 788 - 560 * v[:k]], -1)
        ink.line(p, AMB, 6, 1, 0.8)
        ink.dot(*p[-1], 13, WHITE, 1)

    # ---- ice: every dot has a place in a crystal and a place in the water (an illustration)
    @staticmethod
    def icedots():
        if "ice" not in DATA:
            rng, s = np.random.default_rng(12), 25.0
            g = np.array([((i + 0.5 * (j % 2)) * s, j * s * math.sqrt(3) / 2) for j in range(-9, 10) for i in range(-9, 10)])
            g = g[(np.abs(g[:, 0]) < 176) & (np.abs(g[:, 1]) < 176)]
            depth = np.max(np.abs(g), axis=1) / 176 * 0.55 + np.hypot(*g.T) / 250 * 0.45
            go = 1 - depth + rng.normal(0, 0.05, len(g))          # the outside melts first
            go = np.argsort(np.argsort(go)) / len(g)
            m = 520
            wet = np.stack([rng.uniform(-245, 245, len(g) + m), rng.uniform(-215, 265, len(g) + m)], -1)
            DATA["ice"] = g, go, wet, rng.uniform(0, 2 * PI, (len(g) + m, 6)), rng.uniform(0.5, 1.3, (len(g) + m, 6))
        return DATA["ice"]

    def glass(self, ink, x, y, k, melt, clock, a=1.0, warm=0.0):
        """melt 0: a whole cube. 1: all water."""
        g, go, wet, ph, w = self.icedots()
        n = len(g)
        ink.line([(x + q[0] * k, y + q[1] * k) for q in ((-300, -330), (-262, 300), (262, 300), (300, -330))], WHITE, 5 * k + 1, 0.8 * a, 0.35)
        ink.line([(x - 292 * k, y - 232 * k), (x + 292 * k, y - 232 * k)], ICE, 3, 0.45 * a, 0.3)
        c = clock
        sway = np.stack([np.sin(w[:, 0] * c + ph[:, 0]) + np.sin(1.7 * w[:, 1] * c + ph[:, 1]), np.sin(w[:, 2] * c + ph[:, 2]) + np.sin(1.6 * w[:, 3] * c + ph[:, 3])], -1)
        p = wet + 24 * sway
        out = np.clip((melt * 1.12 - go - 0.02) / 0.10, 0, 1)
        out = out * out * (3 - 2 * out)
        hx = g + (0, 88 - 0) + 1.6 * np.stack([np.sin(9 * w[:n, 4] * c + ph[:n, 4]), np.sin(9 * w[:n, 5] * c + ph[:n, 5])], -1)
        hx[:, 1] -= 60
        q = p.copy()
        q[:n] = hx + (p[:n] - hx) * out[:, None]
        # water keeps out of the crystal: dots there are pushed to its edge
        alive = go > melt * 1.12 - 0.02
        if alive.any():
            R = np.abs(hx[alive] - (0, 28)).max() + 12 if melt < 0.02 else np.percentile(np.hypot(*(hx[alive] - (0, 28)).T), 97) + 16
            d = q - (0, 28)
            r = (np.abs(d).max(1) if melt < 0.02 else np.hypot(*d.T)) + 1e-6
            free = np.ones(len(q), bool)
            free[:n] = out > 0.999
            hit = free & (r < R)
            q[hit] = (0, 28) + d[hit] / r[hit, None] * (R + (R - r[hit, None]) * 0.35)
        q[:, 0], q[:, 1] = np.clip(q[:, 0], -262, 262), np.clip(q[:, 1], -222, 288)
        P = q * k + (x, y)
        idx = {}
        if (out < 0.5).any():                                     # lines of the crystal
            near = DATA.get("bonds")
            if near is None:
                dd = np.hypot(*(g[:, None] - g[None]).transpose(2, 0, 1))
                near = DATA["bonds"] = np.argwhere(np.triu((dd > 1) & (dd < 26)))
            on = near[(out[near[:, 0]] < 0.05) & (out[near[:, 1]] < 0.05)]
            path = skia.Path()
            b = skia.PathBuilder()
            for i, j in on:
                b.moveTo(float(P[i, 0]), float(P[i, 1]))
                b.lineTo(float(P[j, 0]), float(P[j, 1]))
            path = b.detach()
            ink.c.drawPath(path, pen(WHITE, 2.2 * k, 0.55 * a))
            ink.q.drawPath(path, pen(ICE, 5 * k, 0.22 * a))
        frozen = np.concatenate([1 - out, np.zeros(len(q) - n)])[:, None]
        wetcol = D.arr(mix(0x4C8FE8, WARM, warm)) / 255
        col = (frozen * (D.arr(0xE8F6FF) / 255) + (1 - frozen) * wetcol).astype(np.float32)
        D.cloud(ink, P, col, 1.7, a, 0.45, None, 4.4 * k + 0.4)
        return idx

    def s_freezer(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        a = ease(t, 0, 0.6)
        k = ease(now, at("d6", "freezer") - 0.2, 3.4)
        heat = ease(now, at("d6", "pump") - 0.4, 3.0)
        self.glass(ink, 480, 480, 1.05, 1 - k, now, a)
        self.box(ink, 110, 95, 740, 770, a, ICE, 5, 0.02, 24)
        rng = np.random.default_rng(5)                            # heat leaves the box, and spreads out
        n = 420
        b, y0, v, w = rng.uniform(0, 1, n), rng.uniform(150, 810, n), rng.uniform(150, 420, n), rng.normal(0, 60, n)
        s = np.maximum(0, now - (at("d6", "pump") - 0.4) - 3.6 * b)
        x = 860 + rng.uniform(70, 390, n) * (1 - np.exp(-s * v / 240)) + 24 * np.sin(3 * s + 9 * b)
        P = np.stack([x, np.clip(y0 + w * np.sqrt(s) + 14 * np.cos(4 * s + 20 * b), 90, 880)], -1)[s > 0]
        D.cloud(ink, P, WARM, 1.6, a, 0.6, None, 4.4)
        for i, (name, col, v) in enumerate((("water", ICE, lerp(330, 150, k)), ("room", WARM, lerp(120, 460, heat)), ("total", WHITE, lerp(330, 150, k) + lerp(120, 460, heat)))):
            x = 1290 + 205 * i
            ink.c.drawRect(skia.Rect.MakeXYWH(x, 800 - v, 130, v), fill(col, 0.85 * a))
            ink.q.drawRect(skia.Rect.MakeXYWH(x, 800 - v, 130, v), fill(col, 0.3 * a))
            ink.text(name, x + 65, 850, 54, col, a)
        ink.text("entropy", 1560, 110, 60, GREY, a)

    # ------------------------------------------------------------------ 5. reverse everything
    def balls(self, ink, P, x, y, px, a=1.0, red=0.0, arrows=0.0, V=None, corner=1.0, tint=None):
        self.box(ink, x, y, px, px, a, WHITE, 4)
        c = DATA["corner"]
        ink.line([(x, y + px - c[1] * px), (x + c[0] * px, y + px - c[1] * px), (x + c[0] * px, y + px)], GREY, 3, 0.8 * a * corner, 0.3, (12, 10))
        r = 0.011 * px
        for i, p in enumerate(P):
            X, Y = x + p[0] * px, y + px - p[1] * px
            col = ROSE if i == 7 and red else (mix(AMB, tint[i], 1) if tint is not None else AMB)
            ink.dot(X, Y, r * (1 + 0.9 * red if i == 7 else 1), col, a, 0.4 + (red if i == 7 else 0))
            if arrows > 0.01 and V is not None:
                v = V[i] * (1, -1)
                ink.arrow(X, Y, X + v[0] * 0.055 * px * arrows, Y + v[1] * 0.055 * px * arrows, WHITE, 2.4, 0.75 * a * min(1, arrows * 1.5), 10, 0.15)

    @staticmethod
    def pick(run, k):
        k = max(0.0, min(len(run) - 1.001, k))
        i = int(k)
        return run[i] + (run[i + 1] - run[i]) * (k - i)

    @staticmethod
    def home(P):
        return int((P < DATA["corner"]).all(1).sum())

    def s_reverse(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        go, back = at("e1", "problem") - 0.6, E["e2"] + 0.15
        turn = at("e1", "flip") - 0.1
        f = 60 * (now - go) * (501 / 60) / max(0.1, turn - 0.4 - go)
        rev = now >= back
        P = self.pick(DATA["back"], 60 * (now - back)) if rev else self.pick(DATA["out"], f)
        k = ease(now, turn - 0.35, 0.5) * (1 - ease(now, back - 0.1, 0.4))
        q = ease(now, turn + 0.1, 0.9)                            # the arrows swing round
        V = DATA["vend"]
        if q < 1:
            an = PI * (1 - q)
            V = V @ np.array([[math.cos(an), math.sin(an)], [-math.sin(an), math.cos(an)]])
        side = ease(now, back - 0.8, 0.8)
        x = lerp(570, 250, side)
        self.balls(ink, P, x, 95, 780, ease(t, 0, 0.6), 0, k, V, tint=None)
        n = self.home(P)
        done = ease(now, S["e3"] - 0.6, 0.5)
        self.big(ink, "%d" % n, 1430, 400, 260, mix(WHITE, AMB, done), side * ease(now, back, 0.4), glow=0.3 + 0.5 * done)
        ink.text("of 300 back in the corner", 1430, 600, 66, GREY, side * ease(now, back, 0.4))
        c = DATA["corner"]
        self.glow(ink, x + c[0] * 390, 875 - c[1] * 390, 420, AMB, 0.25 * done)

    def s_nudge(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        back = E["e4"] + 0.15
        rev = now >= back
        P = self.pick(DATA["miss"], 60 * (now - back)) if rev else DATA["miss"][0]
        red = ease(now, at("e4", "one") - 0.2, 0.5)
        self.balls(ink, P, 250, 95, 780, 1, red, ease(t, 0, 0.5) * (1 - ease(now, back - 0.1, 0.4)), DATA["vend"])
        k = ease(now, at("e4", "millionth") - 0.4, 0.5) * (1 - ease(now, back - 0.1, 0.5))
        p = DATA["miss"][0][7]
        X, Y = 250 + p[0] * 780, 875 - p[1] * 780
        ink.path(skia.Path.Circle(X, Y, 44), ROSE, 4, red * (1 - ease(now, back, 0.4)))
        self.big(ink, "moved by", 1430, 300, 66, GREY, k, glow=0)
        self.big(ink, "0.000001", 1430, 430, 170, ROSE, k)
        self.big(ink, "of its width", 1430, 560, 66, GREY, k, glow=0)
        k = ease(now, back + 0.3, 0.5)
        self.big(ink, "%d" % self.home(P), 1430, 400, 260, WHITE, k)
        ink.text("of 300 back in the corner", 1430, 600, 66, GREY, k)

    def s_pair(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        mixed = ease(now, at("e5", "just") - 0.6, 3.0)
        for x, run, s, c in ((130, "back", "300 home", AMB), (1130, "miss", "%d home" % self.home(DATA["miss"][-1]), ROSE)):
            f = (len(DATA["back"]) - 1) * (1 - (0 if x == 130 else 0))
            self.balls(ink, self.pick(DATA[run], f), x, 100, 660, ease(t, 0, 0.6) * (1 - mixed * 0), 1 if x == 1130 else 0)
            self.big(ink, s, x + 330, 835, 84, c, ease(t, 0.2, 0.6))

    # ------------------------------------------------------------------ 6. the hole in the argument
    @staticmethod
    def rise():
        """The same climb, with the early part stretched so that now is still on the way up."""
        c = np.convolve(np.pad(DATA["climb"], (12, 12), "edge"), np.ones(25) / 25, "valid")
        return np.interp(250 * (np.arange(700) / 700) ** 3, np.arange(len(c)), c)

    def s_hole(self, ink, u, t):
        now, at, S = self.now, self.at, self.S
        self.axes(ink, 1)
        v = self.rise()[350:]
        x = 960 + np.arange(len(v)) * 2.0
        ink.line(np.stack([x, 788 - 560 * v], -1), AMB, 6, 1, 0.8)
        ink.dot(x[0], 788 - 560 * v[0], 13, WHITE)
        ink.text("now", 960, 845, 56, WHITE)
        ink.line([(960, 780), (960, 180)], GREY, 3, 0.6, 0.2, (12, 12))
        k = ease(now, at("f1", "Not") - 0.2, 0.7)
        R = skia.Rect.MakeXYWH(275, 180, 670, 600)
        ink.c.drawRect(R, fill(0x000000, 0.55 * k))
        self.big(ink, "?", 610, 480, 420, ROSE, k * (0.8 + 0.2 * math.sin(now * 3)))

    def clockline(self, ink, k, a, marks=("an hour ago", "now", "in an hour")):
        """k -1 .. 1 along the line under the glass."""
        ink.line([(460, 870), (1460, 870)], GREY, 3, a, 0.2)
        for i, s in enumerate(marks):
            ink.line([(460 + 500 * i, 858), (460 + 500 * i, 882)], GREY, 3, a, 0)
            ink.text(s, 460 + 500 * i, 925, 46, WHITE if abs(k - (i - 1)) < 0.3 else GREY, a)
        ink.dot(960 + 500 * k, 870, 13, AMB, a)

    def s_ice(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        a = ease(t, 0, 0.7)
        fwd = ease(now, S["f3"] - 0.2, 2.6)
        back = ease(now, S["f4"] - 0.5, 1.0)
        ago = ease(now, at("f4", "hour") - 0.9, 0.9)
        k = fwd * (1 - back) - ago
        gone = 1 - ago
        self.glass(ink, MID, 460, 1.12, 0.5 + 0.5 * fwd * (1 - back), now, a * (0.02 + 0.98 * gone))
        self.big(ink, "?", MID, 460, 420, ROSE, ago)
        self.clockline(ink, k, a)

    def s_three(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        a = ease(t, 0, 0.6)
        r, l = ease(now, at("f5", "counting") - 0.2, 0.8), ease(now, at("f5", "same") - 0.3, 0.8)
        big = window(now, S["f5"] - 1, at("f5", "But") - 0.1)
        self.glass(ink, MID, 420, 0.74, 0.5, now, a)
        self.glass(ink, 330, 420, 0.74, 0.12, now, big * a)
        self.glass(ink, 1590, 420, 0.74, 1, now, r)
        self.glass(ink, 330, 420, 0.74, 1, now + 40, l)
        ink.arrow(1215, 420, 1335, 420, AMB, 8, r, 34)
        ink.arrow(705, 420, 585, 420, AMB, 8, l, 34)
        for x, s, q in ((330, "an hour ago", max(big * a, l)), (MID, "now", a), (1590, "in an hour", r)):
            ink.text(s, x, 730, 60, WHITE, q)
        self.big(ink, "you", 330, 830, 66, ICE, big * a)
        self.big(ink, "counting", 330, 830, 66, AMB, l)
        self.big(ink, "counting", 1590, 830, 66, AMB, r)

    def s_freak(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        k = ease(now, at("f6", "most") - 0.4, E["f6"] - at("f6", "most") + 0.7)
        m = ease(now, E["f6"] + 1.8, 2.4)
        self.glass(ink, MID, 460, 1.12, 1 - 0.5 * k + 0.5 * m, now, 1, 0)
        self.clockline(ink, -1 + k + m, 1)

    def s_past(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        self.axes(ink, 1)
        v = self.rise()
        k = ease(now, at("f7", "fact") - 0.3, 0.7)
        x = 262 + np.arange(700) * 2.0
        n = int(700 * ease(now, at("f7", "Things") - 0.4, 2.6))
        q = 1 - ease(now, S["f7"] + 1.0, 0.8)
        ink.line(np.stack([1920 - x[349:], 788 - 560 * v[349:]], -1), ROSE, 5, q, 0.6, (16, 14))
        self.big(ink, "what the counting says", 590, 330, 62, ROSE, q)
        ink.line(np.stack([x[349:], 788 - 560 * v[349:]], -1), AMB, 6, 1, 0.8)
        if n > 1:
            m = min(n, 350)
            ink.line(np.stack([x[:m], 788 - 560 * v[:m]], -1), AMB, 6, 1, 0.8)
        self.glow(ink, x[0], 788 - 560 * v[0], 190, WHITE, 0.8 * k)
        ink.dot(x[0], 788 - 560 * v[0], 17, WHITE, k, 1.2)
        self.big(ink, "the past had low entropy", 300, 742, 60, WHITE, k, 0)
        ink.dot(960, 788 - 560 * v[349], 12, WHITE)
        ink.text("now", 960, 845, 56, WHITE)

    def s_chain(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        X = [210, 585, 960, 1335, 1710]
        on = [at("f8", "ice") - 0.2, at("f8", "freezer") - 0.2, at("f8", "power") - 0.3, at("f8", "sunlight") - 0.3, at("f8", "cloud") - 0.6]
        y = 450
        for i, (x, b) in enumerate(zip(X, on)):
            a = ease(now, b, 0.6)
            if a < 0.01:
                continue
            if i:
                ink.arrow(X[i - 1] + 135, y, x - 135, y, GREY, 5, a, 24, 0.2)
            if i == 0:
                g = self.icedots()[0] * 0.56 + (x, y)
                bonds = DATA.get("bonds")
                if bonds is None:
                    self.glass(ink, -900, -900, 0.1, 0, 0, 0.0)
                    bonds = DATA["bonds"]
                pb = skia.PathBuilder()
                for p, q in bonds:
                    pb.moveTo(float(g[p, 0]), float(g[p, 1]))
                    pb.lineTo(float(g[q, 0]), float(g[q, 1]))
                P = pb.detach()
                ink.c.drawPath(P, pen(ICE, 2, 0.8 * a))
                ink.q.drawPath(P, pen(ICE, 5, 0.25 * a))
                D.cloud(ink, g, 0xE8F6FF, 1.5, a, 0.4, None, 2.6)
            elif i == 1:
                self.box(ink, x - 85, y - 150, 170, 300, a, ICE, 6, 0.06, 18)
                ink.line([(x - 85, y - 45), (x + 85, y - 45)], ICE, 5, a)
                ink.line([(x + 58, y - 120), (x + 58, y - 72)], WHITE, 6, a, 0.4)
                ink.line([(x + 58, y - 15), (x + 58, y + 60)], WHITE, 6, a, 0.4)
                for q in range(3):
                    c, s = math.cos(PI * q / 3), math.sin(PI * q / 3)
                    ink.line([(x - 15 - 24 * c, y - 98 - 24 * s), (x - 15 + 24 * c, y - 98 + 24 * s)], WHITE, 4, a, 0.5)
            elif i == 2:                                          # a pylon
                for s in (-1, 1):
                    ink.line([(x + s * 70, y + 150), (x + s * 18, y - 60), (x, y - 150)], AMB, 5, a)
                    for q in range(4):
                        w0, w1 = 70 - 52 * q / 4, 70 - 52 * (q + 1) / 4
                        ink.line([(x - s * w0, y + 150 - 210 * q / 4), (x + s * w1, y + 150 - 210 * (q + 1) / 4)], AMB, 3.5, a, 0.4)
                for h, w in ((-95, 80), (-45, 100)):
                    ink.line([(x - w, y + h), (x + w, y + h)], AMB, 5, a)
                    for s in (-1, 1):
                        ink.line([(x + s * w, y + h), (x + s * w, y + h + 20)], WHITE, 4, a, 0.5)
            elif i == 3:
                self.glow(ink, x, y, 210, WARM, 0.5 * a)
                D.ball(ink, x, y, 100, AMB, a, 0.9)
            else:
                P = DATA["mini"]
                rng = np.random.default_rng(4)
                q = rng.normal(0, 1, (9000, 2)) * (62, 52)
                q += 26 * np.stack([np.sin(q[:, 1] / 30 + now * 0.4), np.cos(q[:, 0] / 26 - now * 0.3)], -1)
                D.cloud(ink, q + (x, y), D.ramp(np.clip(0.5 + q[:, 0] / 200, 0, 1), (VIO, ROSE, 0x6E9BFF)), 0.7, a, 0.6, None, 1.5)
            ink.text(("ice", "freezer", "power", "Sun", "cloud of gas")[i], x, 720, 60, WHITE, a)

    def s_fly(self, ink, u, t):
        now, S, E = self.now, self.S, self.E
        rng = np.random.default_rng(6)
        n = 16000
        p = rng.uniform(-1, 1, (n, 2)) * (2.4, 1.5)
        s = 0.35 * t + 0.10 * t * t
        z = (rng.uniform(0, 1, n) * 6 + s) % 6 + 0.12              # we go backwards: everything falls away from us
        P = p / z[:, None] * 700 + (MID, 470)
        w = np.clip(1.6 / z, 0.1, 2.5) * np.clip((6 - z) / 1.0, 0, 1)
        c = D.ramp(rng.uniform(0, 1, n), (ICE, WHITE, AMB, ROSE))
        a = ease(t, 0, 0.8)
        D.cloud(ink, P, c, 0.9, a, 0.5, w, 1.3)
        for i in range(26):
            q = rng.uniform(-1, 1, 2) * (3.2, 1.9)
            zz = (rng.uniform() * 6 + s) % 6 + 0.25
            r = 130 / zz
            if r > 3:
                M = (DATA["mini"] @ D.about(rng.normal(0, 1, 3), rng.uniform(0, 6)).T)[:, :2] * r + (q / zz * 700 + (MID, 470))
                D.cloud(ink, M, D.ramp(np.linspace(0, 1, 1500), (0xFFF0CC, AMB, VIO, ICE)), 0.8, a * min(1, (6.2 - zz) / 1.2), 0.5, None, 0.9)
        k = ease(now, E["f9"] - 3.2, 4.4)
        self.glow(ink, MID, 470, 60 + 1500 * k ** 2, WHITE, k)
        self.floor(ink, 880, 1 - ease(now, E["f9"], 0.6))

    # ------------------------------------------------------------------ 7. a lucky accident?
    @staticmethod
    def level(x, dips=()):
        """A run-down universe: flat, always trembling. dips: (where, how deep, how wide)."""
        f = DATA["flat"]
        v = 1 - np.interp(np.mod(x, 5000), np.arange(6000), f)
        y = 215 + 330 * v
        for c, d, w in dips:
            y = y + d * np.exp(-np.abs((x - c) / w) ** 1.5)
        return y

    def small(self, ink, x, y, r, a, seed=0, spin=0.4):
        rng = np.random.default_rng(seed)
        R = D.about((1, 0, 0), rng.uniform(0.6, 1.1)) @ D.about((0, 1, 0), self.now * spin + seed)
        D.cloud(ink, (DATA["mini"] @ R.T)[:, :2] * r + (x, y), D.ramp(np.linspace(0, 1, 1500), (0xFFF0CC, AMB, VIO, ICE)), 0.32 + 0.004 * r, a, 0.7, None, 1.1)

    def s_flat(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        a = ease(t, 0, 0.8)
        x = np.arange(0, W + 1, 3.0)
        hit = at("g2", "order") - 0.3
        cam = 150 * t + 0
        when = 150 * (hit - (S["g1"] - 0.5)) + 1000
        s = now - hit
        cam = cam if s < 0 else 150 * (hit - (S["g1"] - 0.5)) + 40 * (1 - math.exp(-s * 3))
        y = self.level(x + cam, ((when, 520, 170),))
        if s < 0:                                                 # it draws itself at a moving pen
            pen_x = min(W, 1000 + 0 * s)
            m = x <= pen_x
            x, y = x[m], y[m]
        else:
            m = x <= 1000 + 900 * ease(s, 0, 2.5) - 40 * (1 - math.exp(-s * 3))
            x, y = x[m], y[m]
        ink.line(np.stack([x, y], -1), ICE, 5, a, 0.8)
        ink.dot(x[-1], y[-1], 11, WHITE, a * (1 - ease(s, 2.0, 0.6)))
        ink.text("as run down as it can get", 90, 130, 56, GREY, a * ease(now, at("g2", "run") - 0.3, 0.6), 0)
        k = ease(now, at("g2", "we") - 0.5, 0.7)
        cx = when - cam
        self.small(ink, cx, 560, 105, k)
        self.big(ink, "us?", cx + 330, 600, 80, AMB, k)
        self.floor(ink, 900)

    def s_dips(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        k = ease(now, at("g3", "Small") - 0.3, 1.2)
        gone = ease(now, at("g3", "One") - 0.2, 1.6)
        x = np.arange(0, W + 1, 3.0)
        rows = [(250 + 236 * i, 0.0) for i in range(7)]
        big = (1420, 560 * (1 - gone), 190)
        one = (420, 230, 80)
        many = [(c, 230 * ease(now, at("g3", "far") - 0.2 + 0.22 * i, 0.8), 70) for i, c in enumerate((130, 700, 960, 1210, 1460, 1720))]
        y = self.level(x + 900, [big, (one[0], one[1] * k, one[2])] + [(c, d * (k if c < 1000 else gone), w) for c, d, w in many]) if False else None
        X = x
        y = self.level(X + 900) + big[1] * np.exp(-np.abs((X - big[0]) / big[2]) ** 1.5) + one[1] * k * np.exp(-np.abs((X - one[0]) / one[2]) ** 1.5)
        for c, d, w in many:
            y = np.maximum(y, self.level(X + 900) + d * (1 if c < 1000 else gone) * np.exp(-np.abs((X - c) / w) ** 1.5))
        ink.line(np.stack([X, y], -1), ICE, 5, 1, 0.8)
        rng = np.random.default_rng(2)
        for i in range(16):
            r, th = 125 * math.sqrt((i + 0.5) / 16), 2.4 * i
            self.small(ink, big[0] + r * math.cos(th), 520 + 1.35 * r * math.sin(th) - 200 * gone, 30, 1 - ease(gone, 0, 0.6), 10 + i)
        self.small(ink, 420, 340, 52, k, 1)
        for i, (c, d, w) in enumerate(many):
            self.small(ink, c, 340, 48, ease(d, 150, 80) * (1 if c < 1000 else gone), 40 + i)
        self.big(ink, "one galaxy", 420, 600, 66, AMB, k * (1 - gone))
        self.big(ink, "billions", 1420, 860, 66, ROSE, k * (1 - gone))
        self.floor(ink, 920)

    def s_brain(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        k = ease(now, at("g4", "brain") - 0.6, 1.2)
        x = np.arange(0, W + 1, 3.0)
        flat = 1 - k
        d = lerp(230, 90, ease(now, S["g4"], 4.0))
        y = self.level(x + 900) + d * np.exp(-np.abs((x - 960) / 60) ** 1.5) + d * 0.96 * np.exp(-np.abs((x - 420) / 60) ** 1.5) * flat + d * np.exp(-np.abs((x - 1500) / 60) ** 1.5) * flat
        ink.line(np.stack([x, y], -1), ICE, 5, flat, 0.8)
        f = now - (E["g4"] + 2.4)
        a = k if f < 0 else (0 if f > 1.9 else (0.9 if math.sin(f * 23) * math.sin(f * 9.1) > -0.25 else 0.15) * (1 - f / 2.1))
        rng = np.random.default_rng(3)
        st = rng.uniform(0, 1, (260, 2)) * (W, 900)
        D.cloud(ink, st, WHITE, 0.5, k, 0.2, None, 1.0)
        spin = now * 0.35
        P, z = D.seen(DATA["brain"], MID, 460, 330 * (0.2 + 0.8 * k), 5, (D.about((1, 0, 0), 0.2) @ D.about((0, 1, 0), spin)).astype(np.float32))
        D.cloud(ink, P, DATA["braincol"], 0.75, a, 0.7, np.clip(0.55 + 0.75 * z, 0.05, 1.6), 0.9)
        m = ease(now, at("g4", "memories") - 0.3, 0.6) * a
        i = (np.arange(60) * 977 + int(now * 6) * 131) % len(P)
        for q in P[i[:26]]:
            ink.dot(*q, 5, WHITE, m * (0.5 + 0.5 * math.sin(now * 11 + q[0])), 1.2)

    def s_theory(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        self.big(ink, "Boltzmann brain", MID, 400, 190, WHITE, ease(now, at("g5", "Boltzmann") - 0.2, 0.6) * (1 - ease(now, at("g5", "If") - 0.3, 0.6)), glow=0.5)
        k = ease(now, at("g5", "If") - 0.1, 0.6)
        self.box(ink, 360, 250, 1200, 360, k, GREY, 4, 0.04, 20)
        ink.text("this theory says:", MID, 340, 64, GREY, k)
        self.big(ink, "you are probably a floating brain", MID, 475, 78, WHITE, k)
        q = ease(now, at("g5", "sign") - 0.3, 0.8)
        ink.line([(400, 580), (400 + 1120 * q, 580 - 300 * q)], ROSE, 12, min(1, 4 * q), 0.9)
        self.big(ink, "something is wrong with the theory", MID, 755, 74, ROSE, ease(now, at("g5", "wrong") - 0.9, 0.6))

    def s_glow(self, ink, u, t):
        now, S = self.now, self.S
        k = ease(t, 0.1, 3.5)
        self.glow(ink, MID, 460, 200 + 520 * k, WHITE, 0.9 * k)
        self.big(ink, "", MID, 460, 60, BG, 1)

    # ------------------------------------------------------------------ 8. the smoothest thing ever
    def oval(self, ink, x, y, w, spots, a=1.0):
        p, q = DATA["sky"]
        v = q if spots <= 0 else p if spots >= 1 else q + (p - q) * spots
        m = image(v[..., :3], v[..., 3])
        R = skia.Rect.MakeXYWH(x - w / 2, y - w / 4, w, w / 2)
        ink.c.drawImageRect(m, R, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(Alphaf=a))
        ink.q.drawOval(R, fill(0xF0B060, 0.12 * a))

    def s_sky(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        flat = ease(now, at("h2", "perfectly") - 0.8, 1.0) * (1 - ease(now, at("h2", "hot") - 0.3, 2.2))
        a = ease(t, 0, 1.2)
        self.oval(ink, MID, 440, 1500, 1 - flat, a)
        self.big(ink, "differences: 1 part in 100,000", MID, 880, 68, AMB, ease(now, at("h2", "one") - 0.3, 0.6))
        self.big(ink, "when the universe was 380,000 years old", MID, 880, 68, WHITE, window(now, at("h1", "three") - 0.2, S["h2"] - 0.2))

    def mixed(self, ink, x, y, k, a, t):
        """A glass with the ink mixed all the way through."""
        rng = np.random.default_rng(9)
        n = 9000
        p = rng.uniform(-1, 1, (n, 2))
        q = p * (1, 0.88) + (0, 0.02)
        wd = lerp(292, 262, 0.5) + (292 - 262) * -q[:, 1] * 0.5
        P = np.stack([q[:, 0] * (wd - 8), q[:, 1] * 266 + 30], -1) + 5 * np.stack([np.sin(t + rng.uniform(0, 7, n)), np.cos(0.9 * t + rng.uniform(0, 7, n))], -1)
        D.cloud(ink, P * k + (x, y), AMB, 0.55, a, 0.4, None, 2.0)
        ink.line([(x + q[0] * k, y + q[1] * k) for q in ((-300, -330), (-262, 300), (262, 300), (300, -330))], WHITE, 5, 0.8 * a, 0.35)

    def s_match(self, ink, u, t):
        now, at, S = self.now, self.at, self.S
        self.oval(ink, 540, 440, 900, 0.10, 1)
        k = ease(now, at("h3", "ink") - 0.4, 0.7)
        self.mixed(ink, 1450, 450, 1.0, k, now)
        ink.tex("=", 1085, 440, 170, WHITE, ease(now, at("h3", "Shouldn't") - 0.4, 0.4) * (1 - ease(now, at("h3", "high") - 0.3, 0.4)))
        self.big(ink, "high entropy?", MID, 830, 88, ROSE, ease(now, at("h3", "high") - 0.3, 0.5))
        ink.tex("=", 1085, 440, 170, WHITE, ease(now, at("h3", "high") - 0.3, 0.4))

    @staticmethod
    def matter(f):
        f = max(0.0, min(len(DATA["grav"]) - 1.001, f))
        i = int(f)
        p, q = DATA["grav"][i].astype(np.float32), DATA["grav"][i + 1].astype(np.float32)
        d = q - p
        d -= np.round(d / 65535) * 65535
        return np.mod((p + d * (f - i)) / 65535 + DATA["loose"] * max(0.0, 1 - f / 70), 1) - 0.5

    def web(self, ink, f, spin, px, a=1.0, gain=1.0, light=None, x=MID, y=470, P=None):
        P = self.matter(f) if P is None else P
        P = P * 2
        light = max(0, min(1, (f - 35) / 60)) if light is None else light
        V = (D.about((1, 0, 0), 0.35) @ D.about((0, 1, 0), spin)).astype(np.float32)
        S, z = D.seen(P, x, y, px, 4.2, V)
        c = DATA["gravcol"] * light + (1 - light) * (D.arr(0x7C9BE0) / 255)
        w = np.exp(-(z / 0.6) ** 2) * (0.30 + light * 1.4 * DATA["crowd"] + 0.5 * (1 - light))
        D.cloud(ink, S, c.astype(np.float32), 0.42 * gain * (2.2 - light), a, 0.5, w.astype(np.float32))

    def s_pull(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        k = ease(now, at("h4", "Gravity") - 0.4, 0.7)
        f = 4 + 30 * ease(now, at("h4", "something") - 0.5, 5)
        self.web(ink, f, 0.03 * t - 0.2, 1180, ease(t, 0, 0.7) * (1 - 0.45 * k), 1.9)
        self.big(ink, "Gravity", MID, 470, 260, WHITE, k, glow=0.6)
        self.floor(ink)

    def s_boxes(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        g = max(0, min(1, (now - S["h5"] - 0.4) / (E["h5"] - S["h5"] + 0.5)))
        a = ease(t, 0, 0.5)
        rng = np.random.default_rng(12)
        n = 2600
        z, e = rng.normal(0, 1, (n, 2)), rng.uniform(-1, 1, (n, 2))
        z = z / np.linalg.norm(z, axis=1, keepdims=True) * np.sqrt(rng.uniform(0, 1, (n, 1))) * 0.16
        q = 1 - (1 - g) ** 2
        p = z + (e - z) * q + 0.02 * np.stack([np.sin(3 * now + rng.uniform(0, 7, n)), np.cos(3 * now + rng.uniform(0, 7, n))], -1) * (0.3 + q)
        D.cloud(ink, np.clip(p, -0.98, 0.98) * 330 + (490, 440), AMB, 0.9, a, 0.5, None, 2.4)
        P = self.matter(2 + 96 * g ** 0.8)
        m = np.abs(P[:, 2]) < 0.032
        D.cloud(ink, P[m][:, :2] * 660 + (1430, 440), (DATA["gravcol"][m] * 0.6 + 0.4 * D.arr(ICE) / 255).astype(np.float32), 0.62, a, 0.5, None, 1.1)
        for x, s, c in ((490, "ink", AMB), (1430, "gravity", ICE)):
            self.box(ink, x - 336, 104, 672, 672, a, GREY, 4)
            ink.text(s, x, 830, 64, c, a)
            h = 60 + 560 * (0.15 + 0.85 * (1 - (1 - g) ** 1.6))
            X = x - 420 if x < MID else x + 390
            ink.c.drawRect(skia.Rect.MakeXYWH(X, 776 - h, 34, h), fill(WHITE, 0.8 * a))
            ink.q.drawRect(skia.Rect.MakeXYWH(X, 776 - h, 34, h), fill(WHITE, 0.3 * a))
            ink.text("entropy", X + 17, 830, 40, GREY, a)

    def s_web(self, ink, u, t):
        f = 99 * (ease(t, 0.2, 10.5) * 0.5 + 0.5 * min(1, max(0, t / 11)))
        self.web(ink, f, 0.03 * t - 0.2, lerp(1180, 1080, ease(t, 0, 13)), ease(t, 0, 0.8), 2.1)
        self.floor(ink)

    def s_sun(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        a = ease(t, 0, 0.6)
        self.glow(ink, 120, 450, 560, WARM, 0.55 * a)
        D.ball(ink, 60, 450, 210, AMB, a, 0.9)
        x0, y0 = 1230, 450
        D.globe(ink, x0, y0, 170, round(0.25 * t, 3), a)

        def wave(p, d, length, wl, col, k, w):
            """A short packet of waves that travels in direction d."""
            s = np.linspace(-length / 2, length / 2, 70)
            q = np.array([-d[1], d[0]])
            pts = np.asarray(p) + s[:, None] * d + (np.exp(-(s / length * 3.2) ** 2) * np.sin(s / wl * 2 * PI))[:, None] * q * 22
            ink.line(pts, col, w, k, 0.8)
        go = at("h6", "packet") - 0.3
        for j in range(5):
            s = now - go - 2.3 * j
            if 0 < s:
                k = min(1, s / 1.5)
                if k < 1:
                    wave((280 + 760 * k, 450), np.array([1.0, 0]), 170, 26, 0xFFE08A, a * min(1, 6 * k, 8 * (1 - k)), 6)
                b = s - 1.4
                if 0 < b < 2.2 and now > at("h6", "twenty") - 0.9:
                    for i in range(20):
                        th = 2 * PI * (i + 0.5 * (j % 2)) / 20
                        d = np.array([math.cos(th), math.sin(th)])
                        r = 190 + 170 * b
                        p = (x0 + d[0] * r, y0 + d[1] * r)
                        if p[1] < 900:
                            wave(p, d, 130, 64, 0xF0604A, a * min(1, 4 * b) * max(0, 1 - (b / 2.2) ** 2), 5)
        n = ease(now, at("h6", "twenty") - 0.2, 0.5)
        self.big(ink, "1 in", 545, 330, 90, 0xFFE08A, a * ease(now, go, 0.5))
        self.big(ink, "20 out", 1750, 95, 84, 0xF0705C, n)
        self.floor(ink, 900)

    def s_hole2(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        k = ease(now, at("h7", "Turn") + 0.1, 1.8)
        a = ease(t, 0, 0.6)
        x, y = 560, 450
        self.hole(ink, x, y, 60, ease(k, 0.75, 0.25) * a)
        r = 250 * (1 - k) + 3
        self.glow(ink, x, y, r * 2.6, WARM, 0.6 * a * (1 - ease(k, 0.6, 0.4)))
        D.ball(ink, x, y, r, AMB, a * (1 - ease(k, 0.85, 0.15)), 0.9)
        e = int(lerp(58, 77, ease(now, at("h7", "jump") - 0.6, 1.6)))
        ink.text("entropy", 1350, 250, 66, GREY, a)
        ink.tex(r"10^{%d}" % e, 1350, 470, 300, mix(AMB, WHITE, (e - 58) / 19), a, glow=0.25 + 0.4 * (e - 58) / 19)

    def hole(self, ink, x, y, r, a, bright=1.0):
        """A black hole: a dark disc, a thin ring of light and a tilted disc of gas."""
        if a < 0.01:
            return
        rng = np.random.default_rng(3)
        n = 7000
        q, th = r * (1.7 + 2.6 * rng.uniform(0, 1, n) ** 1.6), rng.uniform(0, 2 * PI, n)
        th = th + self.now * 90 / q
        X, Y = q * np.cos(th), q * np.sin(th)
        w = (1.25 - 0.6 * X / (4.3 * r)) * np.clip(1.5 - q / (3.6 * r), 0.1, 1) * bright
        c = D.ramp(np.clip((q / r - 1.7) / 2.6, 0, 1), (0xFFF6DC, AMB, WARM, 0xB03A2A))
        P = np.stack([x + X, y + Y * 0.26], -1)
        back = Y < 0
        sz = max(0.9, r / 40)
        D.cloud(ink, P[back], c[back], 0.9, a, 0.6, w[back], sz)
        ink.c.drawCircle(x, y, r * 1.32, fill(0x000000, a))
        ink.q.drawCircle(x, y, r * 1.2, fill(0x000000, a))
        ink.path(skia.Path.Circle(x, y, r * 1.40), 0xFFE0A8, max(2, r * 0.07), a * bright, 0.7)
        D.cloud(ink, P[~back], c[~back], 0.9, a, 0.6, w[~back], sz)

    def s_penrose(self, ink, u, t):
        now, at, S = self.now, self.at, self.S
        n = [at("h8", "one") - 0.1, at("h8", "ten") - 0.1, at("h8", "ten", 1) - 0.2, at("h8", "123" if False else "twentythree") - 0.9]
        cloud = ease(t, 0, 0.8) * (1 - ease(now, n[0] - 0.4, 0.6))
        if cloud > 0:                                             # universes at random: nearly all clumped, in many ways
            rng = np.random.default_rng(8)
            for i in range(60):
                x, y = 165 + 177 * (i % 10), 120 + 132 * (i // 10)
                hit = ease(now, at("h8", "random") - 0.3, 0.4) * (int(now * 7) * 17 % 60 == i)
                ink.path(skia.Path.Circle(x, y, 50), AMB if hit else GREY, 3 + 3 * hit, cloud * (0.6 + 0.4 * hit), 0.4 + hit)
                c = rng.uniform(-0.5, 0.5, (rng.integers(2, 5), 2)) * 60
                p = c[rng.integers(0, len(c), 70)] + rng.normal(0, 1, (70, 2)) * rng.uniform(2, 6)
                p = p[np.hypot(*p.T) < 46]
                D.cloud(ink, p + (x, y), WHITE, 1.0, cloud, 0.3, None, 1.0) if False else [ink.c.drawCircle(x + float(q[0]), y + float(q[1]), 2.2, fill(WHITE, 0.8 * cloud)) for q in p]
        self.tower(ink, [ease(now, q, 0.5) for q in n], 1)

    def tower(self, ink, k, a, y=500):
        self.big(ink, "1 in", 450, y + 40, 200, WHITE, k[0] * a)
        self.big(ink, "10", 830, y + 40, 330, WHITE, k[1] * a)
        self.big(ink, "10", 1130, y - 130, 200, AMB, k[2] * a)
        self.big(ink, "123", 1350, y - 235, 125, ROSE, k[3] * a, glow=0.6)

    def s_zeros(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        go = at("h9", "Put") - 0.3
        k = ease(now, go, 0.8)
        self.tower(ink, [1] * 4, 1 - k)
        if k <= 0:
            return
        s = max(0, now - go)
        rng = np.random.default_rng(3)
        n = 900
        p, z0 = rng.uniform(-1, 1, (n, 2)) * (3.0, 1.7), rng.uniform(0, 1, n)
        z = (z0 * 8 + 0.9 * s + 0.12 * s * s) % 8 + 0.35           # pulling away through a sea of atoms
        f0 = serif(100)
        order = np.argsort(-z)
        for i in order:
            x, y = p[i] / z[i] * 620 + (MID, 460)
            r = 62 / z[i]
            if r < 4 or not (-60 < x < W + 60 and -60 < y < 960):
                continue
            a = k * min(1, (8.3 - z[i]) / 1.5) * min(1, (z[i] - 0.35) / 0.3)
            on = ease(s, 0.4 + 2.6 * (i % 100) / 100, 0.4)
            ink.c.drawCircle(x, y, r, pen(ICE, max(1.2, r * 0.09), 0.55 * a))
            if on > 0:
                ink.c.save()
                ink.c.translate(x, y + r * 0.62)
                ink.c.scale(r / 54, r / 54)
                ink.c.drawString("0", -f0.measureText("0") / 2, 0, f0, fill(AMB, a * on))
                ink.c.restore()
                ink.q.drawCircle(x, y, r * 0.8, fill(AMB, 0.25 * a * on))
        self.floor(ink, 880)

    def s_why(self, ink, u, t):
        self.tower(ink, [1] * 4, 1 - 0.75 * ease(self.now, self.E["h10"] - 2.0, 2.4))

    # ------------------------------------------------------------------ 9. the end
    def years(self, ink, e, a, x=MID, y=150, size=110):
        ink.tex(r"10^{%d}\ \mathrm{years}" % round(e), x, y, size, WHITE, a, glow=0.3)

    def line(self, ink, e, a, arrow=1.0, y=480):
        """Time as powers of ten: 10^0 on the left, 10^100 on the right."""
        ink.line([(180, y), (1740, y)], GREY, 5, a, 0.4)
        head = poly([(1775, y), (1725, y - 24), (1725, y + 24)], True)
        ink.c.drawPath(head, fill(WHITE, a * arrow))
        ink.q.drawPath(head, fill(WHITE, 0.6 * a * arrow))
        return 180 + 1500 * e / 100

    def s_line(self, ink, u, t):
        a = ease(t, 0, 0.7)
        x = self.line(ink, 10, a)
        self.glow(ink, x, 480, 130, AMB, 0.8 * a)
        ink.dot(x, 480, 15, AMB, a)
        self.big(ink, "now", x, 590, 76, AMB, a)
        k = ease(t, 0.8, 0.7)
        for e in (10, 40, 70, 100):
            X = 180 + 1500 * e / 100
            ink.line([(X, 462), (X, 498)], GREY, 4, k, 0.2)
            ink.tex("10^{%d}" % e, X, 380, 62, GREY, k)
        ink.text("years since the Big Bang", MID, 760, 60, GREY, k)

    def s_stars(self, ink, u, t):
        now, S, E = self.now, self.S, self.E
        k = max(0, min(1, (now - S["i2"] + 0.1) / (E["i2"] + 2.0 - S["i2"])))
        P, z = D.seen(DATA["gal"], MID, 500, 690, 4, (D.about((1, 0, 0), 0.62) @ D.about((0, 1, 0), 0.13 * now)).astype(np.float32))
        left = np.clip((DATA["die"] * 1.05 - k) / 0.05, 0, 1)
        col = DATA["galcol"] * (1 - 0.65 * k) + (D.arr(0xD04A2A) / 255) * 0.65 * k          # the last ones are small and red
        D.cloud(ink, P, col.astype(np.float32), 1.7, ease(t, 0, 0.8), 0.5, (left * np.clip(0.65 + 0.5 * z, 0.15, 1.3)).astype(np.float32))
        self.floor(ink)
        self.years(ink, lerp(10, 14, k), ease(t, 0, 0.6), 1560, 130, 90)

    HOLES = ((330, 300, 17, 0.0), (1530, 660, 20, 0.10), (720, 690, 23, 0.22), (1300, 260, 27, 0.36), (380, 640, 31, 0.5), (1000, 420, 52, 0.93))

    def s_holes(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        a = ease(t, 0, 0.8)
        b0, b1 = at("i3", "leak") - 0.4, E["i3"] + 7.0
        k = max(0, min(1, (now - b0) / (b1 - b0)))
        for i, (x, y, r, w) in enumerate(self.HOLES):
            end = b0 + 1.0 + (b1 - b0 - 1.0) * (w + (0.07 if w < 0.9 else 0.07))
            left = max(0, 1 - max(0, (now - b0) / (end - b0))) ** 0.33 if now > b0 else 1
            s = now - end
            if s < 0:
                if now > b0:                                      # the faint glow that carries it away
                    self.glow(ink, x, y, r * 7, ICE, (0.30 + 0.45 * (1 - left)) * ease(now, b0, 0.8))
                self.hole(ink, x, y, r * left + 0.5, a, 0.35 + 0.65 * (1 - ease(now, S["i3"] + 0.5, 6)) + 0.4 * (1 - left))
            elif s < 1.5:
                f = math.exp(-s * 3.2)
                self.glow(ink, x, y, r * 7, ICE, 0.75 * (1 - ease(s, 0, 0.6)))
                self.glow(ink, x, y, 60 + 420 * (1 - math.exp(-s * 5)), WHITE, 0.95 * f)
                ink.path(skia.Path.Circle(x, y, 20 + 300 * (1 - math.exp(-s * 2.4))), WHITE, 3, 0.7 * f)
        self.years(ink, lerp(14, 100, k), a, 1560, 130, 90)

    def nothing(self, n, seed, t, x, y, w, h):
        rng = np.random.default_rng(seed)
        g = np.stack(np.meshgrid(np.arange(8), np.arange(4)), -1).reshape(-1, 2)[:n]
        p = (g + 0.5 + rng.uniform(-0.3, 0.3, g.shape)) / (8, 4)
        v = rng.normal(0, 1, (n, 2)) * 0.022
        return np.stack([fold(x + (p[:, 0] + v[:, 0] * t) * w, x + 12, x + w - 12), fold(y + (p[:, 1] + v[:, 1] * t) * h, y + 12, y + h - 12)], -1)

    def s_nothing(self, ink, u, t):
        a = ease(t, 0, 1.0)
        for p in self.nothing(32, 5, t, 120, 90, 1680, 780):
            ink.dot(*p, 6, ICE, 0.65 * a, 0.7)

    def s_same(self, ink, u, t):
        a = ease(t, 0, 0.6)
        for i, x in enumerate((490, 1430)):
            self.box(ink, x - 430, 140, 860, 600, a, GREY, 4)
            for p in self.nothing(32, 5, 2.4 * (t if i == 0 else 9 - t), x - 430, 140, 860, 600):
                ink.dot(*p, 7, ICE, 0.85 * a, 0.7)
            self.big(ink, "AB"[i], x, 810, 90, WHITE, a)

    def s_arrow(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        gone = ease(now, at("i6", "direction") - 0.9, 1.6)
        self.line(ink, 0, ease(t, 0, 0.6), 1 - gone)
        x = 180 + 1500 * min(1, 0.1 + 0.9 * ease(t, 0, 8.5))
        ink.dot(x, 480, 15, AMB, ease(t, 0, 0.6))
        for i in range(14):                                       # little arrows all along it, which fade too
            X = 260 + 105 * i
            k = (1 - gone) * ease(t, 0.3, 0.7)
            ink.arrow(X, 560, X + 56, 560, ICE, 5, 0.8 * k, 22)
            ink.line([(X + 6, 560), (X + 50, 560)], GREY, 5, 0.6 * gone, 0.2)

    def s_final(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        fall = at("i8", "forwards") - 0.2
        tau = -0.31 + 0.006 * math.sin(3 * now) if now < fall else -0.31 + (now - fall) * 0.95
        m = ease(now, at("i8", "universe") - 0.4, 3.6)
        if m <= 0:
            self.drop(ink, tau, ease(t, 0, 0.6))
            return
        P = self.matter(97)
        Q, z = D.seen(P * 2, MID, 470, 1250, 4.2, (D.about((1, 0, 0), 0.35) @ D.about((0, 1, 0), 0.03 * t - 0.2)).astype(np.float32))
        self.water(ink, tau, 1 - m)
        i = DATA["pick"]
        one = self.inkpos(tau)
        one = one + (Q[i] - one) * m
        c = DATA["inkcol"] + (DATA["gravcol"][i] - DATA["inkcol"]) * m
        D.cloud(ink, one, c.astype(np.float32), lerp(self.dye(tau), 0.6, m), 1 - ease(m, 0.75, 0.25), 0.5, None, 0.9)
        b = ease(m, 0.45, 0.55)
        if b > 0:
            w = np.exp(-(z / 0.6) ** 2) * (0.30 + 1.4 * DATA["crowd"])
            D.cloud(ink, Q, DATA["gravcol"], 1.0, b, 0.5, w.astype(np.float32))
        self.floor(ink)

    def s_last(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        c = [at("i9", "spills") - 0.4, at("i9", "melts") - 0.4, at("i9", "fades") - 0.55, at("i9", "Big") - 0.25]
        out = 1 - ease(now, self.dur - 2.4, 2.0)
        k = [window(now, a, b, 0.5) for a, b in zip([c[0] - 9] + c[1:3], c[1:3] + [c[3]])]
        if k[0] > 0.01:
            self.drop(ink, 1.2 + 1.2 * t, k[0])
        if k[1] > 0.01:
            self.glass(ink, MID, 450, 1.15, 0.35 + 0.4 * ease(now, c[1], 3), now, k[1])
        if k[2] > 0.01:
            P, z = D.seen(DATA["gal"], MID, 480, 640, 4, (D.about((1, 0, 0), 0.62) @ D.about((0, 1, 0), 0.13 * now)).astype(np.float32))
            D.cloud(ink, P, DATA["galcol"], 0.8 * (1 - 0.6 * ease(now, c[2], 2.5)), k[2], 0.5)
        e = ease(now, c[3] - 0.35, 0.7)
        if e > 0:                                                 # the ink fills everything, and goes still
            tau, k = 3.4 + 1.0 * (now - c[3]), max(0, now - c[3] - 0.8)
            p = self.inkpos(tau) + DATA["walk"] * 150 * k ** 0.9   # each speck wanders off on its own, and the walls keep it in
            p = np.stack([fold(p[:, 0], 0, W), fold(p[:, 1], T.TOP + 5, 962)], -1)
            self.water(ink, 9, e * out)
            few = np.where(np.arange(len(p)) % 6 == 0, 1, 1 - 0.97 * ease(k, 0, 1.9)).astype(np.float32)      # fewer, softer specks: a fine grain turns to mush in a video file
            D.cloud(ink, p.astype(np.float32), DATA["inkcol"], lerp(self.dye(tau), 0.30, ease(k, 0, 2.5)), e * out, 0.5, few, lerp(0.9, 3.2, ease(k, 0, 2.5)))
            self.floor(ink)

    # ------------------------------------------------------------------ thumbnail
    def thumbnail(self, out):
        self.frame(1.0, False)
        ink = self.ink
        ink.begin()
        p = self.inkpos(4.4)
        p = (p - p.mean(0)) * 1.55 + (1400, 560)
        D.cloud(ink, p, DATA["inkcol"], 0.036, 1, 1.0, None, 2.6)
        ink.end()
        shade = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(1150, 0)], [skia.Color(5, 8, 16, 225), skia.Color(5, 8, 16, 0)], [0.4, 1])
        ink.c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=shade))
        for s, y, size, col in (("Why can't", 330, 215, WHITE), ("time", 580, 330, AMB), ("go back?", 830, 215, WHITE)):
            ink.c.drawString(s, 80, y, serif(size), pen(BG, 26, 0.85))
            ink.c.drawString(s, 80, y, serif(size), fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 93)

    # ------------------------------------------------------------------ sound
    def sounds(self, m):
        S, E, at = self.S, self.E, self.at
        x = np.arange(0, len(m.music), 480) / K.SR                # where nobody talks the music comes forward
        g = np.ones(len(x))
        for (i, *_), (j, *_) in zip(self.lines, self.lines[1:] + [("end",)]):
            b = S.get(j, self.dur + 3)
            if b - E[i] > 3:
                g = np.maximum(g, 1 + 1.7 * np.clip(np.minimum(x - E[i] - 0.2, b - x) / 1.2, 0, 1))
        thin = np.clip((x - E["i3"] - 1) / 5, 0, 1) * np.clip((S["i7"] + 1 - x) / 3, 0, 1)      # the end of everything is nearly silent
        g = g * (1 - 0.72 * thin)
        m.music *= np.interp(np.arange(len(m.music)), x * K.SR, g).astype(np.float32)
        for k in CHAPTERS:
            m.thud(S[k + "1"] - 3.3, 0.22, 52)
            m.add(S[k + "1"] - 3.3, m.tone(220, 3, 1.4, (1, 0.5, 0.2)), 0.07)
        scale = [p + 12 * o for o in range(3) for p in (0, 2, 3, 5, 7, 8, 10)]
        note = lambda t, n, g=0.05: m.add(t, m.tone(220 * 2 ** (scale[int(n) % 21] / 12), 0.9, 6, (1, 0.25, 0.06)), g)

        def plop(t, back=False, g=0.3):                           # a drop meets the water
            u = np.arange(int(0.35 * K.SR)) / K.SR
            s = np.sin(2 * PI * (420 * u + 900 * u * u)) * np.exp(-u * 16) * np.minimum(1, u / 0.004)
            m.add(t - (0.35 if back else 0), s[::-1] if back else s, g)
        flip = S["a2"] - 0.35
        plop(flip - 0.55, True)
        plop(flip + 0.75)
        plop(S["c9"] - 0.3 + 0.5 / 0.62)
        plop(at("i8", "forwards") - 0.2 + 0.2)
        m.riser(1.0, flip - 0.6, 0.05)
        hit = at("b1", "hit") + 0.1
        m.thud(hit, 0.3, 140)
        b = S["b2"]
        while b < E["b2"] + 4.3:
            m.thud(b + 1.3, 0.14, 140)
            b += 2.6
        for i in range(16):
            note(at("c2", "sixteen") - 0.6 + 0.07 * i, 2 + i, 0.035)
        note(at("c3", "one"), 14, 0.07)
        for i in range(6):
            note(at("c3", "six") + 0.08 * i, 4 + 2 * i, 0.05)
        m.riser(at("c7", "forty") - 0.5, at("c7", "forty") + 2.5, 0.07)
        m.thud(at("d1", "Entropy") - 0.1, 0.4, 44)
        i = 0
        while at("d2", "rearrange") - 0.3 + i < S["d4"] - 0.6:
            note(at("d2", "rearrange") - 0.3 + i, 3 + (i * 5) % 11, 0.028)
            i += 1
        for i in range(9):                                        # the chisel
            m.add(S["d4"] + 1.8 + 0.4 * i, m.noise(0.09, 1500, 7000), 0.10)
        for run, t0 in (("back", E["e2"] + 0.15), ("miss", E["e4"] + 0.15)):      # a note for every tenth ball that gets home
            was = 0
            for f in range(0, len(DATA[run]), 4):
                n = self.home(DATA[run][f])
                if n // 14 > was // 14:
                    note(t0 + f / 60, n // 14, 0.05)
                was = max(was, n)
        m.thud(E["e2"] + 8.5, 0.35, 60)
        m.add(E["e2"] + 8.5, m.tone(220, 3, 1.4, (1, 0.6, 0.3)), 0.10)
        m.add(E["e4"] + 8.5, m.tone(155.6, 3, 1.4, (1, 0.6, 0.3)), 0.08)
        for w in ("ice", "freezer", "power", "sunlight", "cloud"):
            note(at("f8", w), 4 + 2 * len(w) % 9, 0.06)
        m.riser(E["f9"] - 2.5, E["f9"] + 1.6, 0.08)
        m.thud(at("g4", "brain") - 0.1, 0.35, 44)
        m.thud(at("g5", "sign"), 0.3, 70)
        m.thud(at("h4", "Gravity") - 0.1, 0.45, 40)
        m.thud(at("h7", "Turn") + 1.8, 0.5, 38)
        m.thud(at("h8", "twentythree") - 0.5, 0.45, 44)
        b0, b1 = at("i3", "leak") - 0.4, E["i3"] + 7.0
        for _, _, r, w in self.HOLES:                             # every black hole that goes: a deep soft boom
            t = b0 + 1.0 + (b1 - b0 - 1.0) * (w + 0.07)
            m.thud(t, 0.30 if w < 0.9 else 0.55, 58 if w < 0.9 else 36)
            m.add(t, m.tone(880, 2.5, 2, (1, 0.3)), 0.03 if w < 0.9 else 0.06)

        def swell(a, b, g):                                       # chords that keep growing
            u = np.arange(int((b - a) * K.SR)) / K.SR
            for i, f in enumerate((55, 110, 164.8, 220, 329.6, 440)):
                m.add(a, np.sin(2 * PI * f * u) * np.clip(u / u[-1] * 6 - i, 0, 1) * np.clip((u[-1] - u) / 1.2, 0, 1), g)
        swell(E["h5"], S["h6"] - 0.1, 0.030)
        swell(at("i8", "universe") - 0.4, E["i8"] + 0.4, 0.022)
        swell(S["i9"], self.dur - 1.0, 0.024)
        u = np.arange(int((S["i7"] - E["i3"] - 6) * K.SR)) / K.SR   # one thin note
        m.add(E["i3"] + 6, np.sin(2 * PI * 660 * u) * np.clip(u / 3, 0, 1) * np.clip((u[-1] - u) / 3, 0, 1), 0.012)


if __name__ == "__main__":
    load()
    Film.main()
