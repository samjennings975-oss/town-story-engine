"""Why Anything Is Conserved: an 11 minute widescreen maths video in the serious look (1920x1080, narrated, no people).

    .venv/bin/python tools/why_conserved.py --voice                  record the narrator, print when each line is said
    .venv/bin/python tools/why_conserved.py --stills d4+2,g4 dir     a few frames
    .venv/bin/python tools/why_conserved.py --sheet sheet.jpg        every line and every silence, small
    .venv/bin/python tools/why_conserved.py out.mp4                  the whole video
    .venv/bin/python tools/why_conserved.py --thumbnail out.jpg

The words are in conserved_script.py; wide_kit.py and monster_draw.py have the drawing tools.
    calculated     the bouncing ball and its bars, the gravity machine (883 kJ up, 981 kJ down), the swinging weights, the two charges, the
                   colliding balls and their total, the orbit and its equal areas, the spin of the squeezed ball, every path's score
                   (action), the shape of the electron energies, the pattern of light under the dials, the bar that keeps 1/1100
    illustration   sizes and distances in space, the wheel, the rock layers, the flashes in the tank (at the true rate, three an hour),
                   the little dial (it stands for the phase, which nobody can see), the galaxies
Sources are listed at the end of the script document: Quigg "A Century of Noether's Theorem", St Andrews (Noether), Feynman (least action),
Wikipedia (CMB, perpetual motion, Cowan-Reines), arXiv hep-ph/0506186 (Oklo), APS (Borexino), S. Carroll and T. Davis (cosmic energy).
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
from monster_draw import MINT, VIO  # noqa: E402
from conserved_script import SCRIPT  # noqa: E402
from piston_function import AMB, BG, GREY, ICE, ROSE, WHITE, ease, fill, lerp, mix, pen, poly, serif, window  # noqa: E402

PI, MID, W, H = math.pi, 960, 1920, 1080
DATA = {}                                                         # shared by every process
CHAPTERS = {"b": "How to build a free energy machine", "c": "The same, and the same again", "d": "Slide", "e": "Turn", "f": "The path nature picks", "g": "The proof",
            "h": "The missing energy", "i": "The hidden dial", "j": "Where the energy went"}
KINDS = (("slide", "momentum", AMB), ("turn", "angular momentum", ICE), ("wait", "energy", ROSE), ("dial", "electric charge", VIO))
T0, G0 = 2.0, 9.81                                                # the thrown ball: two seconds in the air, 6 m/s sideways
TT = np.linspace(0, T0, 241)
TRUE = np.stack([6 * TT, G0 * TT * (T0 - TT) / 2], -1)


def action(P):
    """The score of a path (n x 2, metres), for one kilogram: movement energy minus height energy, added up over time."""
    v = np.gradient(P, TT, axis=0)
    return float(np.trapezoid(0.5 * (v ** 2).sum(-1) - G0 * P[:, 1], TT))


def collide(n=46, secs=16.0, fps=60, r=26.0):
    """Balls that bounce off each other without loss, in a space that wraps round a little outside the picture. The total momentum is zero."""
    rng, B = np.random.default_rng(7), np.array([W + 160.0, 1010.0])
    R = r * rng.uniform(0.7, 1.7, n)
    m = R ** 2
    P = []
    while len(P) < n:
        p, i = rng.uniform(0, 1, 2) * B, len(P)
        if all(np.hypot(*((p - q + B / 2) % B - B / 2)) > R[i] + R[j] + 3 for j, q in enumerate(P)):
            P.append(p)
    P, Q = np.array(P), rng.normal(0, 1, (n, 2)) * 210 * np.sqrt(m[:, None] * m.mean())
    Q -= m[:, None] / m.sum() * Q.sum(0)
    V, out, tot, hit = Q / m[:, None], [], [], []
    for k in range(int(secs * fps)):
        for _ in range(4):
            P = (P + V / fps / 4) % B
            d = (P[:, None] - P[None] + B / 2) % B - B / 2
            s = np.hypot(d[..., 0], d[..., 1])
            for i, j in zip(*np.nonzero(np.triu(s < R[:, None] + R[None], 1))):
                u = d[i, j] / s[i, j]
                w = (V[i] - V[j]) @ u
                if w < 0:
                    J = 2 * w / (1 / m[i] + 1 / m[j])
                    V[i] -= J / m[i] * u
                    V[j] += J / m[j] * u
                    hit.append((k / fps, abs(w)))
        out.append(P - 80)
        tot.append((V * m[:, None]).sum(0))
    assert np.abs(tot).max() < 1e-6 * np.abs(V * m[:, None]).sum()
    return np.array(out, np.float32), R, hit


def beta(n, seed=3):
    """Energies of electrons from beta decay, as a part of the energy set free (the allowed shape for bismuth-210, 1.16 MeV)."""
    T = np.linspace(0, 1.16, 800)
    E, p = T + 0.511, np.sqrt((T + 0.511) ** 2 - 0.511 ** 2)
    f = p * E * (1.16 - T) ** 2
    c = np.cumsum(f)
    return np.interp(np.random.default_rng(seed).uniform(0, 1, n), c / c[-1], T / 1.16), T / 1.16, f / f.max()


def load():
    if DATA:
        return
    d, rng = DATA, np.random.default_rng(4)
    d["balls"], d["ballr"], d["hits"] = collide()
    d["paths"] = []
    s = [np.sin((k + 1) * PI * TT / T0) for k in range(4)]
    for i in range(110):
        c = rng.normal(0, 1, (4, 2)) / (np.arange(4)[:, None] + 1) ** 1.6 * (1.2, 1.7)
        d["paths"].append(sum(np.outer(s[k], c[k]) for k in range(4)))
    d["scores"] = np.array([action(TRUE + q) for q in d["paths"]])
    d["best"] = action(TRUE)
    assert d["scores"].min() > d["best"] and abs(action(TRUE + (1.3, 0)) - d["best"]) < 1e-9
    d["beta"], d["betax"], d["betay"] = beta(1400)
    d["stars"] = np.stack([rng.uniform(0, W, 260), rng.uniform(0, 930, 260), rng.uniform(0.6, 2.2, 260)], -1)
    d["old"] = np.stack([rng.uniform(0, 1, 90), rng.uniform(0.04, 0.84, 90), rng.uniform(0, 2 * PI, 90), rng.uniform(0.5, 1.5, 90)], -1)
    d["gal"] = np.stack([rng.uniform(-1, 1, 420) * 1500, rng.uniform(-1, 1, 420) * 800, rng.uniform(3, 10, 420), rng.uniform(0, PI, 420)], -1)
    d["sparks"] = rng.uniform(-1, 1, (400, 3)), rng.normal(0, 1, (400, 3))
    d["storm"] = np.stack([rng.uniform(-0.2, 1.2, 900), rng.uniform(-0.1, 1.0, 900), rng.uniform(0.5, 1.3, 900)], -1)
    th, z = rng.uniform(0, 2 * PI, 500), rng.uniform(-1, 1, 500)
    d["spots"] = np.stack([np.sqrt(1 - z * z) * np.cos(th), z, np.sqrt(1 - z * z) * np.sin(th)], -1)


def kepler(M, e):
    M = (M + PI) % (2 * PI) - PI
    E = M + 0.8 * math.sin(M)
    for _ in range(12):
        E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    return math.cos(E) - e, math.sqrt(1 - e * e) * math.sin(E)


def bounce(s, T=1.25):
    """A ball that never loses anything: height 0..1 at time s (starts at the top)."""
    q = (s / T + 1) % 2 - 1
    return 1 - q * q


# ------------------------------------------------------------------ the video
class Film(WK.Wide):
    SCRIPT = SCRIPT
    MUSIC, START, CRF, RATE = "calm", 1.0, 20, 14
    THUMB = None
    NUMBERS = {tuple(K.bare(w) for w in k.split()): v for k, v in {
        "seventeen seventy-five": "1775", "nineteen eighteen": "1918", "nineteen thirty": "1930", "nineteen twenties": "1920s", "ninety-nine point nine per cent": "99.9%",
        "ten per cent": "10%", "four hundred and eight": "408", "eleven hundred": "1,100"}.items()}

    @property
    def SCENES(self):
        out = [("a1", 0, "s_light")]
        for line, f in (("a2", "s_cube"), ("a3", "s_stretch"), ("a5", "s_school"), ("a6", "s_fold"), ("b1", "s_drop"), ("b3", "s_wheel"), ("b4", "s_tower"), ("c1", "s_symmetry"), ("c3", "s_lab"),
                        ("c6", "s_oklo"), ("c6+", "s_trio"), ("c7", "s_three"), ("d1", "s_charges"), ("d4+", "s_many"), ("d5", "s_hill"), ("e1", "s_spin"), ("e2", "s_orbit"), ("e3", "s_squeeze"),
                        ("e4", "s_moon"), ("f1", "s_1918"), ("f2", "s_notice"), ("f3", "s_paths"), ("f6", "s_works"), ("g1", "s_proof"), ("g7", "s_others"), ("g8", "s_result"), ("h1", "s_beta"),
                        ("h4", "s_storm"), ("i1", "s_electron"), ("i2", "s_dials"), ("i3", "s_charge"), ("i4", "s_tank"), ("i4+", "s_wind"), ("j1", "s_again"), ("j2", "s_grid"), ("j5", "s_views"),
                        ("j6", "s_einstein"), ("j7", "s_end")):
            if line[1:] == "1":
                out.append((line, -3.5, "s_card"))
            if line[-1] == "+":                                   # the silence after a line
                out.append((line[:-1], self.E[line[:-1]] - self.S[line[:-1]] + 0.4, f))
            else:
                out.append((line, -0.5 if line[1:] == "1" else -0.3, f))
        return out

    # ---- small helpers
    def s_card(self, ink, u, t):
        nxt = min((k for k in CHAPTERS if self.S[k + "1"] > self.now - 0.6), key=lambda k: self.S[k + "1"])
        ink.text(CHAPTERS[nxt], MID, 480, 120 if len(CHAPTERS[nxt]) < 30 else 104, WHITE, ease(t, 0.3, 0.7))
        q = 320 * ease(t, 0.5, 1.4)
        ink.line([(MID - q, 590), (MID + q, 590)], AMB, 3, 0.9, 0.9)

    @staticmethod
    def big(ink, s, x, y, size, col=WHITE, a=1.0, align=0.5, glow=0.35):
        if a > 0.01:
            ink.text(s, x, y, size, col, a, align)
            f = serif(size)
            ink.q.drawString(s, x - f.measureText(s) * align, y + size * 0.33, f, fill(col, a * glow))

    @staticmethod
    def ripple(ink, x, y, ang, lam, size, amp, col, a=1.0, w=4, ph=0.0, glow=0.7):
        """A little packet of light."""
        s = np.linspace(-1.75, 1.75, 130) * size
        v = amp * np.exp(-(s / size) ** 2) * np.cos(2 * PI * s / lam + ph)
        c, q = math.cos(ang), math.sin(ang)
        ink.line(np.stack([x + s * c - v * q, y + s * q + v * c], -1), col, w, a, glow)

    @staticmethod
    def bar(ink, x, y, w, h, k, col, a=1.0, frame=True):
        """A bar that stands on y, h tall when full."""
        if a < 0.01:
            return
        if frame:
            R = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2 - 8, y - h - 8, w + 16, h + 16), 12, 12)
            ink.c.drawRRect(R, fill(0x101A2C, 0.8 * a))
            ink.c.drawRRect(R, pen(GREY, 2.5, 0.8 * a))
        if k > 0.002:
            R = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, y - h * k, w, h * k), 6, 6)
            ink.c.drawRRect(R, fill(col, a))
            ink.q.drawRRect(R, fill(col, 0.35 * a))

    @staticmethod
    def stars(ink, a=1.0, now=0.0):
        for i, (x, y, r) in enumerate(DATA["stars"]):
            ink.c.drawCircle(x, y, r, fill(WHITE, a * (0.30 + 0.18 * math.sin(now * 1.3 + i))))

    @staticmethod
    def grid(ink, ox=0.0, oy=0.0, s=120.0, a=1.0, col=0x2B4A78, w=2):
        if a < 0.01:
            return
        for i in range(int(W / s) + 2):
            x = (ox % s) + (i - 1) * s
            ink.c.drawLine(x, 0, x, 930, pen(col, w, a))
        for i in range(int(930 / s) + 2):
            y = (oy % s) + (i - 1) * s
            if y <= 930:
                ink.c.drawLine(0, y, W, y, pen(col, w, a))

    @staticmethod
    def floor(ink):
        """Nothing shows behind the words."""
        shade = skia.GradientShader.MakeLinear([skia.Point(0, 850), skia.Point(0, 945)], [skia.Color(7, 11, 20, 0), skia.Color(7, 11, 20, 255)])
        ink.c.drawRect(skia.Rect.MakeXYWH(0, 850, W, 230), skia.Paint(Shader=shade))
        ink.q.drawRect(skia.Rect.MakeXYWH(0, 925, W, 160), fill(0))

    def pendulum(self, ink, x, y, L, s, rot=0.0, a=1.0, col=AMB, amp=0.55):
        """A swinging weight and the frame it hangs from. s is its own time, rot turns the whole thing (gravity and all)."""
        th = amp * math.cos(2 * PI * s / 2.0)
        R = np.array([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]])
        f = lambda *p: np.array(p) @ R.T + (x, y)
        ink.line([f(-L * 0.45, -L * 0.6), f(L * 0.45, -L * 0.6)], WHITE, 7, a, 0.4)
        u = np.linspace(-amp, amp, 30)
        ink.line([f(L * math.sin(q), -L * 0.6 + L * math.cos(q)) for q in u], GREY, 2.5, 0.5 * a, 0, (8, 10))
        b = f(L * math.sin(th), -L * 0.6 + L * math.cos(th))
        ink.line([f(0, -L * 0.6), b], WHITE, 4, a, 0.3)
        D.ball(ink, *b, L * 0.13, col, a, 0.5)

    def icon(self, ink, kind, x, y, r, col, a=1.0, s=0.0):
        if a < 0.01:
            return
        if kind == "slide":
            q = r * 0.55 * math.sin(s * 1.6)
            ink.line([(x - r, y + r * 0.62), (x + r, y + r * 0.62)], GREY, 3, 0.8 * a, 0)
            ink.arrow(x, y + r * 0.62, x + r, y + r * 0.62, col, 5, a, 22)
            ink.arrow(x, y + r * 0.62, x - r, y + r * 0.62, col, 5, a, 22)
            D.ball(ink, x + q, y - r * 0.05, r * 0.36, col, a, 0.5)
        elif kind == "turn":
            u = np.linspace(0, 1.65 * PI, 60) + s * 1.3
            p = np.stack([x + r * 0.8 * np.cos(u), y + r * 0.8 * np.sin(u)], -1)
            ink.line(p[:-3], col, 6, a, 0.8)
            ink.arrow(*p[-6], *p[-1], col, 5, a, 30)
            ink.dot(x, y, 7, WHITE, a, 0.5)
        elif kind == "wait":
            ink.path(skia.Path.Circle(x, y, r * 0.85), col, 6, a, 0.7)
            for i in range(12):
                c, q = math.cos(PI * i / 6), math.sin(PI * i / 6)
                ink.line([(x + r * 0.70 * c, y + r * 0.70 * q), (x + r * 0.77 * c, y + r * 0.77 * q)], WHITE, 3, 0.8 * a, 0)
            for l, v, w in ((0.42, s * 0.18, 6), (0.62, s * 2.16, 4)):
                ink.line([(x, y), (x + r * l * math.sin(v), y - r * l * math.cos(v))], WHITE, w, a, 0.4)
        else:
            self.dial(ink, x, y, r * 0.85, s * 1.5, col, a)

    @staticmethod
    def dial(ink, x, y, r, th, col, a=1.0, w=5):
        ink.path(skia.Path.Circle(x, y, r), col, w, a, 0.6)
        ink.line([(x, y), (x + r * 0.8 * math.cos(th), y - r * 0.8 * math.sin(th))], WHITE, w, a, 0.6)
        ink.dot(x, y, w * 1.1, WHITE, a, 0.4)

    def panel(self, ink, i, x, y, a=1.0, full=0.0, r=105, s=0.0, w=430, dead=0.0):
        """One symmetry and the box for its number."""
        kind, num, col = KINDS[i]
        col = mix(col, GREY, 0.8 * dead)
        self.icon(ink, kind, x, y, r, col, a, s)
        self.big(ink, kind if i < 3 else "dial", x, y + r + 48, r * 0.58, WHITE, a * (1 - 0.6 * dead))
        R = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, y + r + 110, w, 100), 16, 16)
        ink.c.drawRRect(R, fill(mix(BG, col, 0.22 * full * (1 - dead)), a))
        ink.c.drawRRect(R, pen(col, 4, a * lerp(0.6, 1, full)))
        ink.q.drawRRect(R, pen(col, 9, 0.6 * a * full * (1 - dead)))
        size = min(62, 62 * (w - 36) / serif(62).measureText(num))
        self.big(ink, num, x, y + r + 160, size, mix(WHITE, GREY, dead), a * full * (1 - 0.75 * dead))

    # ---- 1. the light that faded
    def s_light(self, ink, u, t):
        now, a = self.now, ease(self.now, 0.1, 1.6)
        g = skia.GradientShader.MakeRadial(skia.Point(MID, 440), 900, [skia.Color(255, 193, 99, int(46 * a)), skia.Color(255, 193, 99, 0)])
        ink.c.drawRect(skia.Rect.MakeWH(W, 945), skia.Paint(Shader=g))
        for i, (x, y, th, v) in enumerate(DATA["old"]):
            k = ease(now, 0.15 + 0.045 * i, 1.2)
            X = (x * 2400 + math.cos(th) * 90 * v * now) % 2400 - 240
            Y = (y * 1060 + math.sin(th) * 90 * v * now) % 1060 - 60
            self.ripple(ink, X, Y, th, 32 * v, 40 * v, 20, AMB, k * 0.85 * min(1, max(0, (930 - Y) / 80)), 3, -now * 7)
        self.floor(ink)

    def s_cube(self, ink, u, t):
        now, k = self.now, ease(self.since("a2", "four"), -0.6, 1.4)
        view = D.VIEWM @ D.about((0, 1, 0), 0.25 * t)
        a = ease(t, 0, 0.6)
        P, V = DATA["sparks"]
        Q = (P + V * 0.35 * t + 1) % 2 - 1
        S, z = D.seen(Q, MID, 440, 225, 5.0, view)
        n = int(400 * k)
        D.faces(ink, D.CUBE, D.CUBE_F, MID, 440, 225, ICE, 0.05 * a, view=view)
        for (x, y), q in zip(S[:n], z[:n]):
            ink.dot(x, y, 3.6 + 1.6 * q, AMB, a * (0.75 + 0.2 * q), 0.8)
        D.wire(ink, D.CUBE, D.CUBE_E, MID, 440, 225, WHITE, 5, a, 0.4, view=view)
        self.big(ink, "1 cm", 440, 440, 80, WHITE, a * ease(self.since("a2", "cubic"), -0.3, 0.5))
        self.big(ink, "about 400", 1570, 440, 110, AMB, a * k)

    def s_stretch(self, ink, u, t):
        now, S, at = self.now, self.S, self.at
        k = ease(now, S["a3"] + 0.6, self.E["a3"] - S["a3"] + 0.2)
        q = 1100 ** -k                                            # what is left of its energy
        lam = min(1500, 26 * (1 / q) ** 0.62)
        a = ease(t, 0, 0.5) * lerp(1, 0.25, ease(now, S["a4"], 1.5))
        s = np.linspace(110, 1390, 700)
        amp = lerp(95, 46, k)
        y = 440 + amp * np.exp(-((s - 750) / 440) ** 2) * np.cos(2 * PI * (s - 750) / lam - 5 * now * (26 / lam) ** 0.4)
        ink.line(np.stack([s, y], -1), mix(AMB, ROSE, k), lerp(6, 4, k), a * lerp(1, 0.75, k), lerp(1.0, 0.4, k))
        self.bar(ink, 1600, 760, 120, 600, q, mix(AMB, ROSE, k), ease(t, 0, 0.5))
        self.big(ink, "energy", 1600, 850, 62, WHITE, ease(t, 0, 0.5))
        self.big(ink, "%.1f%%" % (100 * q) if q > 0.0012 else "0.09%", 1755, 760 - 600 * q - (22 if q < 0.05 else 0), 52, AMB, ease(t, 0, 0.5))

    def s_school(self, ink, u, t):
        now, E, S = self.now, self.E, self.S
        out = 1 - ease(now, E["a5"] + 0.2, 0.7)
        f, x = serif(92), 0
        ws = "Energy cannot be created or destroyed.".split()
        tot = sum(f.measureText(w) for w in ws) + 28 * (len(ws) - 1)
        x = MID - tot / 2
        for i, w in enumerate(ws):
            k = ease(now, S["a5"] + 0.3 + 0.28 * i, 0.5) * out
            if i == 5 and now > S["a5"] + 2.6:
                k *= 0.62 + 0.38 * math.sin(now * 9) * math.sin(now * 5.3)
            self.big(ink, w, x, 440, 92, ROSE if i == 5 else WHITE, k, 0)
            x += f.measureText(w) + 28
        b = E["a5"] + 1.0
        k = ease(now, b, 1.2)
        self.big(ink, "Why Anything", MID, 370, 190, WHITE, k)
        self.big(ink, "Is Conserved", MID, 580, 190, AMB, ease(now, b + 0.5, 1.2), glow=0.6)
        q = 520 * ease(now, b + 1.0, 1.8)
        ink.line([(MID - q, 720), (MID + q, 720)], AMB, 3, 0.9 * k, 0.9)

    def s_fold(self, ink, u, t):
        now, S = self.now, self.S
        a, b = self.at("a6", "answer") - 0.2, self.at("a6", "Why") - 0.6
        k = ease(now, a, b - a)
        s = np.linspace(-1, 1, 400)
        r = 80
        flat = np.stack([MID + 800 * s, 440 + 46 * np.exp(-(s * 1.7) ** 2) * np.cos(6 * s - now)], -1)
        th = PI * s * 3 * k + 0.6 * now * k
        rad = r * (1 - 0.25 * (1 - s * s))
        curl = np.stack([MID + rad * np.cos(th), 440 + rad * np.sin(th)], -1)
        e = ease(now, b - 0.7, 0.9)
        ink.line(flat * (1 - k) + curl * k, mix(ROSE, AMB, k), 5, ease(t, 0, 0.6) * (1 - e), 0.7)
        D.ball(ink, MID, 440 + 6 * math.sin(now * 2) * e, r, AMB, e, 0.8)
        for i in range(3):                                        # a pulse going out
            q = (t * 0.5 + i / 3) % 1
            ink.path(skia.Path.Circle(MID, 440, r + 420 * q), AMB, 3, 0.4 * e * (1 - q) ** 2, 0.4)

    # ---- 2. the free energy machine
    def energy(self, ink, x, y, h, w, k, a, stack=0.0):
        """Height energy and speed energy. stack 0: side by side, 1: one on top of the other."""
        x1, x2 = x - w * 0.8 * (1 - stack), x + w * 0.8 * (1 - stack)
        self.bar(ink, x1, y, w, h, 0, ICE, a)
        self.bar(ink, x2, y, w, h, 0, AMB, a * (1 - stack))
        self.bar(ink, x1, y, w, h, k, ICE, a, False)
        if stack < 0.02:
            self.bar(ink, x2, y, w, h, 1 - k, AMB, a, False)
        elif 1 - k > 0.002:
            Y = y - h * k * stack
            R = skia.Rect.MakeXYWH(x2 - w / 2, Y - h * (1 - k), w, h * (1 - k))
            ink.c.drawRect(R, fill(AMB, a))
            ink.q.drawRect(R, fill(AMB, 0.35 * a))

    def s_drop(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        s = max(0, now - at("b1", "Drop") - 0.25)
        h = bounce(s)
        a = ease(t, 0, 0.5)
        y0, hh = 800, 600
        ink.line([(180, y0 + 46), (760, y0 + 46)], GREY, 4, a, 0.2)
        for i in range(1, 9):
            q = bounce(max(0, s - 0.028 * i))
            ink.dot(470, y0 - hh * q, 40 - 3 * i, AMB, 0.16 * a * (1 - i / 9), 0)
        D.ball(ink, 470, y0 - hh * h, 46, AMB, a, 0.5)
        st = ease(now, S["b2"] - 0.1, 0.9)
        self.energy(ink, lerp(1300, 980, st), 800, 600, 120, h, a, st)
        for i, (w, c) in enumerate((("height", ICE), ("speed", AMB))):
            self.big(ink, w, 1204 + 192 * i, 880, 62, c, a * (1 - st) * ease(now, at("b1", ("height", "speed")[i]) - 0.6, 0.5))
        if st > 0:
            n = 300                                               # the two bars over time
            T = now - S["b2"] + 0.1
            X = np.linspace(max(0, 1 - T / 4.6), 1, n)
            px = 1130 + 640 * X
            q = np.array([bounce(max(0, s - 4.6 * (1 - x))) for x in X])
            up, mid, lo = 800 - 600 * np.ones(n), 800 - 600 * q, 800 * np.ones(n)
            ink.c.drawPath(poly(np.concatenate([np.stack([px, lo], -1), np.stack([px, mid], -1)[::-1]]), True), fill(ICE, 0.45 * st))
            ink.c.drawPath(poly(np.concatenate([np.stack([px, mid], -1), np.stack([px, up], -1)[::-1]]), True), fill(AMB, 0.45 * st))
            ink.line(np.stack([px, mid], -1), WHITE, 3, 0.7 * st, 0.3)
            k = ease(now, at("b2", "same") - 0.2, 0.6)
            ink.line([(912, 200), (912 + 860 * k, 200)], WHITE, 7, k, 1.0)
            self.big(ink, "conserved", 1450, 130, 84, WHITE, ease(now, at("b2", "conserved") - 0.2, 0.5))
            self.big(ink, "height + speed", 1450, 880, 62, WHITE, st)

    def s_wheel(self, ink, u, t):
        now, S, at = self.now, self.S, self.at
        a = ease(t, 0, 0.6)
        T = at("b3", "stopped") - S["b3"]                         # it slows down and stops
        v = 1.1 * max(0, 1 - max(0, t) / T) ** 1.5
        th = 1.1 * T / 2.5 * (1 - max(0, 1 - max(0, t) / T) ** 2.5) + 0.25
        x, y, r = 640, 460, 330
        ink.path(skia.Path.Circle(x, y, r), AMB, 6, a, 0.7)
        ink.path(skia.Path.Circle(x, y, r * 0.86), AMB, 3, 0.7 * a, 0.4)
        ink.path(skia.Path.Circle(x, y, 26), AMB, 6, a, 0.7)
        n = 10
        for i in range(n):                                        # hinged arms that flop out on one side
            q = th + 2 * PI * i / n
            p = np.array([x + r * math.sin(q), y - r * math.cos(q)])
            ink.line([(x + 26 * math.sin(q), y - 26 * math.cos(q)), p], AMB, 3, 0.75 * a, 0.3)
            side = 0.5 + 0.5 * math.tanh(3.5 * math.sin(q - 0.25))
            g = q + lerp(-2.45, 0.25, side)
            e = p + 92 * np.array([math.sin(g), -math.cos(g)])
            ink.line([p, e], AMB, 6, a, 0.5)
            D.ball(ink, *e, 21, WHITE, a, 0.3)
        ink.line([(x - 150, 900), (x, y), (x + 150, 900)], GREY, 7, a, 0.2)
        k = ease(now, at("b3", "seventeen") - 0.2, 0.6)
        self.big(ink, "1775", 1400, 330, 230, WHITE, k)
        self.big(ink, "Paris Academy of Sciences", 1400, 510, 70, GREY, ease(now, at("b3", "Paris") - 0.2, 0.6))
        k = ease(now, at("b3", "stopped") - 0.2, 0.4)
        self.big(ink, "no more perpetual motion", 1400, 640, 74, ROSE, k)

    def machine(self):
        """daylight 0..1, height of the weight 0..1, tonne-lifts of energy left over, weak: how much weaker night is"""
        now, S, E, at = self.now, self.S, self.E, self.at
        day, h, gain = 1.0, 0.0, 0.0
        day -= ease(now, at("b5", "night") - 1.2, 1.4)
        up = ease(now, at("b5", "lift"), 2.4)
        day += ease(now, at("b5", "noon") - 0.9, 1.3)
        f = max(0, now - at("b5", "fall") + 0.1) / 0.75
        h = up * (1 - min(1, f * f)) if f > 0 else up
        gain = ease(now, at("b5", "back") - 0.2, 0.8)
        c0, c = E["b5"] + 0.3, 1.65
        for i in range(4):
            q = (now - c0) / c - i
            if 0 <= q < 1:
                day = 1 - ease(q, -0.04, 0.34) + ease(q, 0.40, 0.34)
                f = max(0, q - 0.70) / 0.2
                h = ease(q, 0.12, 0.4) * (1 - min(1, f * f))
            gain += ease(q, 0.86, 0.14) if q > 0 else 0
        z = S["b7"]                                               # the real world: the same cycle, and nothing left over
        if now > z:
            q = ((now - z) / 3.4) % 1
            day = 1 - ease(q, 0, 0.26) + ease(q, 0.42, 0.26)
            f = max(0, q - 0.66) / 0.17
            h = ease(q, 0.1, 0.38) * (1 - min(1, f * f))
        real = ease(now, at("b7", "Gravity") - 0.3, 0.8)
        weak = ease(now, at("b5", "ten") - 0.3, 0.6) * (1 - real)
        return day, h, gain * (1 - ease(now, at("b7", "doesn't") - 0.1, 1.2)), weak, real

    def s_tower(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        day, h, gain, weak, real = self.machine()
        a = ease(t, 0, 0.5)
        for i, (x, y, r) in enumerate(DATA["stars"]):
            if x < 1180 and y < 780:
                ink.c.drawCircle(x, y, r, fill(WHITE, a * (1 - day) * 0.6))
        sun, moon = max(0, 2 * day - 1), max(0, 1 - 2 * day)      # one goes down before the other comes up
        ink.c.save()
        ink.c.clipRect(skia.Rect.MakeWH(1180, 846))
        ink.dot(230, lerp(420, 190, sun), 78, AMB, a * sun, 0.6)
        D.ball(ink, 230, lerp(420, 190, moon), 62, 0xC9D3E6, a * moon, 0.4)
        ink.c.restore()
        ink.line([(90, 850), (1130, 850)], GREY, 5, a, 0.2)
        x0, x1, top = 640, 790, 170                               # the tower
        for x in (x0, x1):
            ink.line([(x, 850), (x, top)], WHITE, 6, 0.8 * a, 0.2)
        for i in range(8):
            y = 850 - i * 85
            ink.line([(x0, y), (x1, y - 85)], GREY, 3, 0.7 * a, 0)
            ink.line([(x1, y), (x0, y - 85)], GREY, 3, 0.7 * a, 0)
        ink.line([(x0 - 40, top), (980, top)], WHITE, 8, a, 0.3)
        y = lerp(790, 270, h)
        ink.line([(930, top), (930, y - 48)], GREY, 4, a, 0)
        R = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(930 - 62, y - 48, 124, 100), 12, 12)
        ink.c.drawRRect(R, fill(mix(BG, AMB, 0.55), a))
        ink.c.drawRRect(R, pen(AMB, 5, a))
        ink.q.drawRRect(R, pen(AMB, 8, 0.6 * a))
        ink.text("1 t", 930, y + 2, 58, WHITE, a)
        change = window(now, at("b4", "gravity") - 0.2, S["b5"] - 0.1) * 0.35 * math.sin((now - at("b4", "gravity")) * 7)
        g = 1 - 0.38 * weak * (1 - day) + change                  # the arrows overdraw the ten per cent so that it can be seen
        for i in range(4):
            X = 130 + 125 * i
            ink.arrow(X, 430, X, 430 + 230 * g, ICE, lerp(4, 9, (g - 0.4) / 0.6), a * 0.9, 34)
        ink.text("gravity", 317, 375, 56, ICE, a)
        k = ease(now, at("b5", "lift") - 0.6, 0.6)
        lift, fall = 883, 981
        up = h if h > 0.01 and now < at("b5", "fall") else 1
        first = ease(now, at("b5", "lift"), 2.4)
        got = ease(now, at("b5", "fall") + 0.3, 0.5)
        low = lerp(lift, fall, real)
        self.bar(ink, 1370, 640, 110, 430, 0.9 * first if real < 0.01 else low / fall, ICE, k)
        self.bar(ink, 1650, 640, 110, 430, got, AMB, k)
        self.big(ink, "paid", 1370, 700, 56, ICE, k)
        self.big(ink, "got back", 1650, 700, 56, AMB, k)
        if real < 0.5:
            self.big(ink, "%d kJ" % (lift * first), 1370, 150, 58, WHITE, k * (1 - 2 * real))
        else:
            self.big(ink, "981 kJ", 1370, 150, 58, WHITE, k * (2 * real - 1))
        self.big(ink, "%d kJ" % (fall * got), 1650, 150, 58, WHITE, k)
        k = ease(now, at("b5", "back") - 0.6, 0.6)                # what is left over goes into a battery
        R = skia.Rect.MakeXYWH(1290, 775, 440, 84)
        ink.c.drawRRect(skia.RRect.MakeRectXY(R, 14, 14), pen(WHITE, 5, k))
        ink.c.drawRect(skia.Rect.MakeXYWH(1734, 800, 14, 34), fill(WHITE, k))
        full = min(1, gain / 5)
        R = skia.Rect.MakeXYWH(1299, 784, 422 * full, 66)
        ink.c.drawRect(R, fill(MINT, k))
        ink.q.drawRect(R, fill(MINT, 0.4 * k))
        s = "left over: %d kJ" % round(98.1 * gain) if gain > 0.005 or real < 0.02 else "left over: nothing"
        if S["b6"] - 0.2 < now < at("b7", "doesn't") - 0.1:
            s = "98 kJ every day"
        self.big(ink, s, 1520, 900, 52, MINT if gain > 0.005 else WHITE, k)

    # ---- 3. the same, and the same again
    def s_symmetry(self, ink, u, t):
        now, S, at = self.now, self.S, self.at
        a = ease(t, 0, 0.5)
        side = ease(now, at("c2", "But") - 0.4, 0.9)
        th = PI / 2 * ease(now, at("c1", "Turn") - 0.1, 1.2) + 0.20 * ease(now, at("c2", "tiny") - 0.2, 0.5)
        c, s = math.cos(th), math.sin(th)
        x, r = lerp(MID, 530, side), 205
        q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * r
        off = ease(now, at("c2", "tiny") - 0.2, 0.5)
        ink.line(q + (x, 440), GREY, 3, 0.8 * a * off, 0, (12, 12), True)
        p = q @ np.array([[c, s], [-s, c]]) + (x, 440)
        ink.c.drawPath(poly(p, True), fill(WHITE, 0.10 * a))
        ink.line(p, mix(WHITE, ROSE, off), 7, a, 0.5, close=True)
        ink.dot(*p[0], 22, AMB, a)
        w = max(0, now - at("c2", "But"))
        ph = 0.5 * w + 2.2 * ease(now, at("c2", "any") - 0.2, 2.5)
        ink.c.drawCircle(1390, 440, 230, fill(ICE, 0.10 * side))
        ink.path(skia.Path.Circle(1390, 440, 230), ICE, 7, side, 0.7)
        ink.dot(1390 + 230 * math.cos(ph), 440 + 230 * math.sin(ph), 20, AMB, side)
        self.big(ink, "a smooth symmetry", 1390, 800, 84, ICE, ease(now, at("c2", "smooth") - 0.2, 0.5))

    def s_lab(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        k = ease(t, 0, 0.9)
        self.grid(ink, 0, 0, 120, 0.9 * k)
        ink.path(skia.Path.Circle(1390, 440, 230 + 1400 * ease(t, 0, 1.4)), ICE, 5, 1 - ease(t, 0.4, 1.0), 0.7)
        s = now - S["c3"]
        a = ease(now, S["c3"] + 0.6, 0.6)
        two = ease(now, at("c4", "over") - 0.4, 1.2)
        turn = ease(now, at("c5", "facing") - 0.3, 1.1)
        tom = ease(now, at("c5", "tomorrow") - 0.5, 0.8)
        self.pendulum(ink, 560, 440, 330, s, 0, a, AMB)
        x = lerp(560, 1360, two)
        self.pendulum(ink, x, 440, 330, s, -0.9 * turn * (1 - tom), two, ICE)
        if two < 1:
            ink.arrow(720, 860, lerp(760, 1200, two), 860, AMB, 6, window(two, 0.15, 0.9, 0.2), 30)
        for w, b, e in (("here", S["c4"], 1e9), ("there", at("c4", "over") + 0.3, S["c5"]), ("another way", at("c5", "facing") - 0.1, at("c5", "tomorrow") - 0.5), ("tomorrow", at("c5", "tomorrow") - 0.2, 1e9)):
            self.big(ink, w if w != "here" or tom < 0.5 else "today", 560 if w == "here" else 1360, 760, 80, AMB if w == "here" else ICE, window(now, b, e, 0.5))
        b = [at("c4", "same"), at("c5", "same"), at("c5", "same", 1)]
        for q in b:
            self.big(ink, "=", MID, 440, 230, WHITE, window(now, q - 0.2, q + 1.3, 0.4), glow=0.8)

    def s_oklo(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        a = ease(t, 0, 0.7)
        cols = (0x3A2A22, 0x54392A, 0x6B4A30, 0x47332C, 0x5E4433, 0x33272A, 0x4A3A3C)
        X = np.linspace(0, 1180, 80)
        ys = [330 + 88 * i + 26 * np.sin(X / 190 + i * 0.6) + 12 * np.sin(X / 73 + 2 * i) - 0.10 * X for i in range(8)]
        ink.c.saveLayer()
        for i in range(7):
            ink.c.drawPath(poly(np.concatenate([np.stack([X, ys[i]], -1), np.stack([X, np.minimum(ys[i + 1] + 3, 935)], -1)[::-1]]), True), fill(cols[i], 0.95 * a))
            ink.line(np.stack([X, np.minimum(ys[i], 935)], -1), 0x8A6A4C, 2.5, 0.6 * a, 0)
        ran = window(now, at("c6", "uranium") - 0.3, at("c6", "billion") + 2.4, 1.4)
        for i, (x, y) in enumerate(((300, 560), (460, 590), (640, 545), (820, 560))):
            p = 0.75 + 0.25 * math.sin(now * 3 + i)
            for r, q in ((85, 0.10), (55, 0.2), (28, 0.5)):
                ink.c.drawOval(skia.Rect.MakeLTRB(x - r * 1.5, y - r * 0.7, x + r * 1.5, y + r * 0.7), fill(MINT, a * q * lerp(0.35, p, ran)))
            ink.q.drawCircle(x, y, 90, fill(MINT, a * 0.7 * p * ran))
        self.big(ink, "Oklo", 250, 160, 120, WHITE, ease(now, at("c6", "Oklo") - 0.2, 0.5))
        shade = skia.GradientShader.MakeLinear([skia.Point(900, 0), skia.Point(1180, 0)], [skia.Color(0, 0, 0, 255), skia.Color(0, 0, 0, 0)])
        ink.c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), skia.Paint(Shader=shade, BlendMode=skia.BlendMode.kDstIn))
        ink.c.restore()
        roll = ease(now, at("c6", "left") - 0.3, E["c6"] - at("c6", "left") - 1.5)
        yrs = 1.8e9 * (1 - roll)
        k = ease(now, at("c6", "nearly") - 0.4, 0.6)
        self.big(ink, "%s" % format(int(yrs / 1e6) * 1000000, ","), 1540, 130, 100, AMB, k)
        self.big(ink, "years ago", 1540, 220, 60, GREY, k)
        k, x, y, r = ease(now, at("c6", "strength") - 0.6, 0.6), 1540, 640, 260
        u = np.linspace(PI, 2 * PI, 60)
        ink.line(np.stack([x + r * np.cos(u), y + r * np.sin(u)], -1), ICE, 7, k, 0.7)
        for i in range(21):
            q = PI + PI * i / 20
            l = 0.84 if i % 5 == 0 else 0.91
            ink.line([(x + r * l * math.cos(q), y + r * l * math.sin(q)), (x + r * 0.96 * math.cos(q), y + r * 0.96 * math.sin(q))], WHITE, 4 if i % 5 == 0 else 2.5, 0.8 * k, 0)
        ink.line([(x, y), (x, y - r * 0.78)], AMB, 8, k, 0.9)
        ink.dot(x, y, 16, AMB, k)
        self.big(ink, "strength of electricity", x, 720, 66, ICE, k)
        self.big(ink, "less than 1 part in 10,000,000", x, 830, 52, WHITE, ease(now, at("c6", "less") - 0.2, 0.5))

    def s_trio(self, ink, u, t):
        now = self.now
        self.grid(ink, 0, 0, 120, 0.6)
        for i, c in enumerate((AMB, ICE, ROSE)):
            a = ease(t, 0.2 + 0.4 * i, 0.6)
            x = 330 + 630 * i
            go = ease(t, 1.6 + 0.9 * i, 1.2)
            if i == 0:
                self.pendulum(ink, x + 110 * math.sin(0.9 * max(0, t - 1.6)) * go, 450, 290, t, 0, a, c)
            elif i == 1:
                self.pendulum(ink, x, 450, 290, t, 0.55 * max(0, t - 2.5) * go, a, c)
            else:
                self.pendulum(ink, x, 450, 290, t, 0, a * (1 - 0.65 * window(t, 3.4, 4.6, 0.6)), c)
                self.icon(ink, "wait", x + 210, 180, 80, c, a, 2.2 * t)

    def s_three(self, ink, u, t):
        now, at = self.now, self.at
        for i in range(3):
            a = ease(now, at("c7", ("Slide", "turn", "wait")[i]) - 0.25, 0.5)
            self.panel(ink, i, 380 + 580 * i, 330, a, 0, 130, now)
            k = ease(now, at("c7", "number") - 0.3, 0.5)
            self.big(ink, "?", 380 + 580 * i, 620, 84, KINDS[i][2], a * k)

    # ---- 4. slide
    def field(self, ink, x1, x2, y, a):
        """Real field lines of two equal charges."""
        key = ("field", int(round(x2 - x1)) // 6)
        if key not in DATA:
            d, out = key[1] * 6 / 2, []
            for s in (-1, 1):
                for i in range(18):
                    th = 2 * PI * (i + 0.5) / 18
                    p, line = np.array([s * d + 50 * math.cos(th), 50 * math.sin(th)]), []
                    for _ in range(140):
                        line.append(p)
                        r1, r2 = p - (-d, 0), p - (d, 0)
                        e = r1 / np.hypot(*r1) ** 3 + r2 / np.hypot(*r2) ** 3
                        p = p + 6 * e / np.hypot(*e)
                        if np.hypot(*p) > 560:
                            break
                    out.append(np.array(line))
            DATA[key] = out
        for l in DATA[key]:
            n = len(l)
            for j in range(4):
                q = l[n * j // 4:n * (j + 1) // 4 + 1]
                ink.line(q + ((x1 + x2) / 2, y), ICE, 2.5, 0.55 * a * (1 - j / 4.3), 0.25)

    def s_charges(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        a = ease(t, 0, 0.6)
        go = max(0, now - at("d4", "Whatever") + 0.1)             # they are let go
        snap = S["d4"] - 0.6                                      # they fade out, and come back in the middle
        wrong = ease(now, at("d3", "didn't") - 0.4, 0.4) if now < snap else 0
        a *= 1 - (1 - ease(abs(now - snap), 0.02, 0.4)) * (0 if now < S["d3"] or now > S["d4"] + 1 else 1)
        w = max(0, now - at("d3", "didn't"))
        slide = 230 * math.sin(1.1 * max(0, now - at("d2", "where") + 0.4)) * (1 - ease(now, S["d3"] - 0.6, 0.6)) if now < S["d3"] + 0.2 else 0
        run = 26 * w * w * wrong
        gap = 190 + 15 * go + 24 * max(0, go - 0.8)
        cx, y = MID + slide + run, 420
        self.grid(ink, 0, 0, 120, 0.8 * ease(t, 0, 0.6))
        fa = a * (1 - ease(go, 0.2, 1.0))
        self.field(ink, cx - 190, cx + 190, y, fa * (1 - 0.6 * wrong))
        L = 130 + 14 * go
        for s in (-1, 1):
            x = cx + s * gap
            col = (ICE, AMB)[s > 0]
            D.ball(ink, x, y, 48, col, a, 0.6)
            ink.text("+", x, y - 2, 76, BG, a)
            k = a * ease(now, at("d1", "pushing") - 0.2, 0.5)
            l = L * (1 if s > 0 else 1 - 0.65 * wrong)
            ink.arrow(x + s * 62, y, x + s * (62 + l), y, col, 9, k, 36, 0.8)
        k = ease(now, at("d2", "gap") - 0.4, 0.5) * (1 - ease(now, S["d3"], 0.5))
        for s in (-1, 1):
            ink.arrow(cx, y + 130, cx + s * 185, y + 130, WHITE, 4, k, 22, 0.3)
        self.big(ink, "gap", cx, y + 180, 64, WHITE, k)
        if wrong > 0.01:
            q = a * ease(now, at("d3", "reason") - 0.2, 0.4) * wrong
            ink.line([(cx - 330, y - 190), (cx + 430, y + 190)], ROSE, 12, q, 0.9)
            ink.line([(cx - 330, y + 190), (cx + 430, y - 190)], ROSE, 12, q, 0.9)
        k = ease(now, at("d3", "match") - 0.3, 0.4) * (1 - ease(now, at("d3", "didn't") - 0.3, 0.3))
        self.big(ink, "=", MID, y + 190, 170, WHITE, k, glow=0.8)
        k = ease(now, S["d4"] + 0.1, 0.5)                         # the sum of the two arrows
        ink.line([(MID, 660), (MID, 800)], GREY, 3, k, 0)
        ink.arrow(MID, 700, MID - 100 - 30 * go, 700, ICE, 8, k, 32, 0.7)
        ink.arrow(MID, 700, MID + 100 + 30 * go, 700, AMB, 8, k, 32, 0.7)
        self.big(ink, "total = 0", MID, 790, 70, WHITE, ease(now, at("d4", "total") - 0.3, 0.4) * (1 - ease(now, at("d4", "momentum") - 0.4, 0.4)))
        self.big(ink, "momentum", MID, 850, 110, AMB, ease(now, at("d4", "momentum") - 0.2, 0.5), glow=0.7)

    def s_many(self, ink, u, t):
        P = DATA["balls"][min(len(DATA["balls"]) - 1, max(0, int((t + 0.3) * 60)))]
        a = ease(t, 0, 0.5)
        for i, (x, y) in enumerate(P):
            D.ball(ink, x, y, DATA["ballr"][i], (AMB, ICE, ROSE, MINT, VIO)[i % 5], a, 0.35)
        self.floor(ink)
        R = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(MID - 290, 838, 580, 84), 14, 14)
        ink.c.drawRRect(R, fill(BG, 0.85 * a))
        ink.c.drawRRect(R, pen(AMB, 3, a))
        self.big(ink, "total momentum = 0", MID, 880, 54, AMB, a)

    def s_hill(self, ink, u, t):
        now, S, at = self.now, self.S, self.at
        a, k = ease(t, 0, 0.6), ease(now, at("d5", "Put") - 0.5, 0.9)
        X = np.linspace(0, W, 200)
        f = lambda x: 560 + k * 170 * np.tanh((x - 900) / 330)
        ink.line(np.stack([X, f(X) + 40], -1), WHITE, 6, a, 0.4)
        for i in range(1, 7):
            ink.line(np.stack([X, f(X) + 40 + 34 * i], -1), 0x2B4A78, 2.5, a * (1 - i / 7), 0)
        s = max(0, now - at("d5", "ball") + 0.3)                  # energy keeps the books: v^2 = v0^2 + 2 g (drop)
        x, v0, dt = 480.0, 60.0, 1 / 120
        v = v0
        for _ in range(int(s / dt)):
            v = math.sqrt(v0 ** 2 + 2 * 120 * max(0, float(f(x) - f(480.0))))
            sl = float(f(x + 1) - f(x))
            x += v / math.hypot(1, sl) * dt
        x = min(x, 2100)
        y = float(f(x))
        q = a * ease(now, at("d5", "ball") - 0.5, 0.4)
        D.ball(ink, x, y, 40, AMB, q, 0.5)
        ink.arrow(x + 52, y - 4, x + 52 + 0.75 * v, y - 4 + 0.75 * v * float(f(x + 1) - f(x)) * 0.9, AMB, 9, q, 36, 0.8)
        h = ease(now, at("d5", "here") - 0.2, 0.4)
        for lx, w, c in ((420, "here", ICE), (1460, "there", ROSE)):
            z = h if w == "here" else ease(now, at("d5", "there") - 0.2, 0.4)
            ink.line([(lx, float(f(lx)) - 60), (lx, 250)], c, 3, z * 0.8, 0.3, (10, 12))
            self.big(ink, w, lx, 200, 88, c, z)

    # ---- 5. turn
    def globe_lines(self, ink, x, y, r, th, col, a=1.0, tilt=0.35, n=12, w=3):
        """A ball with lines on it, so that its turning can be seen."""
        ct, st = math.cos(tilt), math.sin(tilt)
        L = np.linspace(-PI / 2, PI / 2, 40)
        for i in range(n):
            q = th + 2 * PI * i / n
            X, Y, Z = np.cos(L) * math.sin(q), np.sin(L), np.cos(L) * math.cos(q)
            Y2, Z2 = Y * ct - Z * st, Z * ct + Y * st
            p = np.stack([x + r * X, y - r * Y2], -1)[Z2 > 0]
            if len(p) > 1:
                ink.line(p, col, w, 0.7 * a, 0.25)

    def s_spin(self, ink, u, t):
        now, at = self.now, self.at
        side = ease(now, at("e1", "number") - 0.5, 0.9)
        a = ease(t, 0, 0.6)
        x = lerp(MID, 560, side)
        D.ball(ink, x, 440, 200, 0x3E6FB0, a, 0.3)
        self.globe_lines(ink, x, 440, 200, now * 1.5, ICE, a, 0.35, 14, 4)
        ink.line([(x, 440 - 188), (x, 440 - 330)], WHITE, 6, a, 0.6)
        ink.line([(x, 440 + 188 + 12), (x, 440 + 330)], WHITE, 6, a, 0.6)
        v = np.linspace(0.3, 2 * PI - 0.5, 60)
        p = np.stack([x + 290 * np.cos(v), 440 + 74 * np.sin(v)], -1)
        front = np.sin(v) > -0.25
        ink.line(p[front], AMB, 6, a * (1 - side), 0.7)
        for i in range(24):                                       # no direction is special
            q = 2 * PI * i / 24
            k = window(now, at("e1", "direction") - 0.6 + 0.03 * i, at("e1", "number") - 0.3, 0.5)
            ink.arrow(x + 360 * math.cos(q), 440 + 360 * math.sin(q), x + 440 * math.cos(q), 440 + 440 * math.sin(q), ICE, 4, 0.8 * k * (1 if 440 + 440 * math.sin(q) < 900 else 0.5), 20)
        self.panel(ink, 1, 1360, 320, side, ease(now, at("e1", "angular") - 0.2, 0.5), 130, now, 560)

    def s_orbit(self, ink, u, t):
        now, S, at = self.now, self.S, self.at
        a, e, A, P = ease(t, 0, 0.6), 0.6, 490, 8.0
        cx, cy = MID + e * A * 0.9, 415
        f = lambda M: np.array(kepler(M, e)) * (A, -A * 0.98) + (cx, cy)
        th = np.linspace(0, 2 * PI, 241)
        ink.line([f(q) for q in th], WHITE, 3, 0.7 * a, 0.3, close=True)
        M = 2 * PI * (now - S["e2"] + 0.2) / P
        n, b = 12, at("e2", "sweeps") - 0.6
        for i in range(n):                                        # slices swept in equal times
            k = ease(now, b + 0.28 * i, 0.4)
            if k > 0:
                pts = [(cx, cy)] + [f(q) for q in np.linspace(2 * PI * i / n, 2 * PI * (i + 1) / n, 14)]
                c = (AMB, ICE, ROSE, MINT, VIO, WHITE)[i % 6]
                ink.c.drawPath(poly(pts, True), fill(c, 0.30 * k * a))
                ink.line(pts, c, 2.5, 0.7 * k * a, 0.2, close=True)
        for i in range(1, 26):
            ink.dot(*f(M - 0.022 * i), 15 - 0.5 * i, ICE, 0.35 * a * (1 - i / 26), 0)
        ink.dot(cx, cy, 42, AMB, a, 1.4)
        D.ball(ink, *f(M), 24, ICE, a, 0.6)
        self.big(ink, "every slice has the same area", MID, 875, 60, WHITE, ease(now, at("e2", "same") - 0.3, 0.5))

    def s_squeeze(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        a, b = ease(t, 0, 0.6), at("e3", "Squeeze")
        k = ease(now, b - 0.1, at("e3", "thousand") - b)
        R = 7e5 * (12 / 7e5) ** k                                 # km
        rate = (7e5 / R) ** 2 / (27 * 86400)                      # turns a second if no spin escapes
        beams = ease(now, E["e3"] + 0.3, 1.0)
        self.stars(ink, a, now)
        x, y = lerp(600, MID, beams), 440
        r = 300 * (0.075) ** k
        th = 0.35 * t + 60 * max(0, k - 0.05) ** 3 + 9 * max(0, now - at("e3", "thousand"))
        D.ball(ink, x, y, r, mix(AMB, WHITE, 0.65 * k), a, 0.7 + 0.5 * k)
        if k < 0.75:
            self.globe_lines(ink, x, y, r, th, mix(0xFFE3B0, WHITE, k), a * (1 - ease(k, 0.4, 0.35)), 0.3, 14, 3.5)
        if k > 0.35:
            for i in range(4):
                q = r * (1.35 + 0.35 * i)
                ink.c.drawOval(skia.Rect.MakeLTRB(x - q, y - q * 0.3, x + q, y + q * 0.3), pen(ICE, 3, 0.55 * a * ease(k, 0.35, 0.4) * (1 - i / 4)))
        w = a * (1 - beams)
        self.big(ink, "1.4 million km wide" if k < 0.02 else "%s km wide" % format(int(round(2 * R, -int(math.log10(2 * R)) + 1)) if R > 60 else 24, ","), 1360, 330, 80, WHITE, w)
        if rate < 1:
            d = 1 / rate
            s = "one turn: 27 days" if d > 86400 * 26.9 else "one turn: %d days" % (d / 86400) if d > 2 * 86400 else "one turn: %d hours" % (d / 3600) if d > 7200 else "one turn: %d minutes" % (d / 60) if d > 120 else "one turn: %d seconds" % d
        else:
            s = "%s turns a second" % format(int(rate), ",")
        self.big(ink, s, 1360, 500, 88, AMB, w)
        if beams > 0:
            q = 2.3 * (now - E["e3"])
            for s in (0, PI):                                     # two sweeping beams, seen at a slant
                dx, dy, dz = math.cos(q + s), 0.32 * math.sin(q + s) - 0.35 * math.cos(s), math.sin(q + s)
                l = 1300 * (1 + 0.35 * dz)
                n = np.array([-dy, dx]) / math.hypot(dx, dy)
                for wd, al in ((0.17, 0.10), (0.10, 0.14), (0.045, 0.3)):
                    p = [(x, y), (x + l * dx + n[0] * l * wd, y + l * dy + n[1] * l * wd), (x + l * dx - n[0] * l * wd, y + l * dy - n[1] * l * wd)]
                    g = skia.GradientShader.MakeRadial(skia.Point(x, y), l * math.hypot(dx, dy) + 1, [skia.Color(170, 220, 255, int(255 * al * beams * (0.75 + 0.25 * dz))), skia.Color(170, 220, 255, 0)])
                    ink.c.drawPath(poly(p, True), skia.Paint(Shader=g, AntiAlias=True))
                    ink.q.drawPath(poly(p, True), skia.Paint(Shader=g, AntiAlias=True))
            D.ball(ink, x, y, r, WHITE, a, 1.2)
            self.floor(ink)

    def s_moon(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        a = ease(t, 0, 0.6)
        k = ease(now, at("e4", "picks") - 0.2, 5.0)
        self.stars(ink, a, now)
        x, y, R = 640, 420, 420 + 60 * k
        w = 0.35 * t - 0.5
        mx, my = x + R * math.cos(w), y - 0.55 * R * math.sin(w)
        ink.c.drawOval(skia.Rect.MakeLTRB(x - R, y - 0.55 * R, x + R, y + 0.55 * R), pen(GREY, 3, 0.8 * a))
        if k > 0:
            ink.c.drawOval(skia.Rect.MakeLTRB(x - 420, y - 231, x + 420, y + 231), pen(GREY, 2, 0.4 * a, (8, 10)))
        ink.c.save()                                              # the sea bulges towards the moon, dragged a little ahead
        ink.c.translate(x, y)
        ink.c.rotate(-math.degrees(math.atan2(0.55 * math.sin(w), math.cos(w))) - 8)
        ink.c.drawOval(skia.Rect.MakeLTRB(-172, -138, 172, 138), fill(ICE, 0.35 * a * ease(now, at("e4", "tides") - 0.3, 0.6)))
        ink.c.restore()
        spin = 1.2 * t - 0.02 * t * t
        D.globe(ink, x, y, 135, round(spin % (2 * PI), 3), a)
        D.ball(ink, mx, my, 38, 0xC9D3E6, a, 0.4)
        b = ease(now, S["e4"] + 0.6, 0.6)
        self.bar(ink, 1290, 720, 120, 480, 0.85 - 0.22 * k, ICE, b)
        self.bar(ink, 1690, 720, 120, 480, 0.40 + 0.22 * k, 0xC9D3E6, b)
        self.big(ink, "Earth's spin", 1290, 800, 56, ICE, b)
        self.big(ink, "Moon's orbit", 1690, 800, 56, 0xC9D3E6, b)
        self.big(ink, "+3.8 cm a year", 640, 830, 84, AMB, ease(now, at("e4", "four") - 0.4, 0.5))

    # ---- 6. the path nature picks
    def s_1918(self, ink, u, t):
        now, at = self.now, self.at
        d = ease(now, at("f1", "nineteen") - 0.5, 0.9)
        for i in range(3):
            self.panel(ink, i, 380 + 580 * i, lerp(330, 170, d), ease(t, 0.12 * i, 0.5), 1 if i < 2 else 0, lerp(130, 90, d), now)
            if i == 2:
                self.big(ink, "?", 380 + 580 * i, lerp(620, 420, d), 80, ROSE, ease(t, 0.3, 0.5))
        self.big(ink, "1918", MID, 620, 190, WHITE, d)
        self.big(ink, "Emmy Noether", MID, 800, 120, AMB, ease(now, at("f1", "Emmy") - 0.2, 0.6), glow=0.6)

    def s_notice(self, ink, u, t):
        now, at = self.now, self.at
        k = ease(t, 0, 0.9)
        y0 = lerp(140, 70, k)
        ink.c.save()
        ink.c.rotate(-1.2, MID, 450)
        R = skia.Rect.MakeXYWH(460, y0, 1000, 800)
        ink.c.drawRect(R, fill(0xE9DFC6, k))
        ink.q.drawRect(R, fill(0xE9DFC6, 0.10 * k))
        ink.c.drawRect(skia.Rect.MakeXYWH(490, y0 + 30, 940, 740), pen(0x4A3F2E, 3, k))
        DK = 0x2E261B
        ink.text("Lectures", MID, y0 + 110, 92, DK, k)
        ink.c.drawLine(760, y0 + 178, 1160, y0 + 178, pen(DK, 3, k))
        ink.text("Theory of Invariants", MID, y0 + 260, 76, DK, k)
        q = ease(now, at("f2", "man's") - 0.6, 0.7)
        if q > 0:
            ink.c.drawRect(skia.Rect.MakeXYWH(620, y0 + 368, 680 * q, 104), fill(AMB, 0.55))
        ink.text("Prof. Hilbert", MID, y0 + 420, 104, DK, k)
        ink.text("with the support of", MID, y0 + 540, 50, DK, 0.8 * k)
        f, w = serif(56), "Fraulein Dr. Noether"                  # this typeface has no letter with dots on it
        ink.text(w, MID, y0 + 620, 56, DK, k)
        x = MID - f.measureText(w) / 2 + f.measureText("Fr") + f.measureText("a") / 2
        for q in (-7, 6):
            ink.c.drawCircle(x + q, y0 + 603, 3.4, fill(DK, k))
        ink.c.restore()
        k = ease(now, at("f2", "salary") - 0.2, 0.4)
        self.big(ink, "salary", 1690, 400, 80, GREY, k)
        self.big(ink, "0", 1690, 530, 150, ROSE, k)

    def spot(self, P, x0=350, y0=800, px=101):
        return np.stack([x0 + P[..., 0] * px, y0 - P[..., 1] * px], -1)

    def s_paths(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        a = ease(t, 0, 0.5)
        v = ease(now, S["f5"] - 0.4, 1.0)                         # the valley of scores comes in on the right
        x0, y0, px = lerp(350, 90, v), 830, lerp(101, 76, v)
        spot = lambda P: self.spot(P, x0, y0, px)
        fan = ease(now, at("f3", "any") - 0.5, 1.6)
        paint = ease(now, at("f4", "score") - 0.4, 0.8)
        settle = max(0, now - E["f5"] - 0.4)
        sc = DATA["scores"]
        rank = np.clip((sc - DATA["best"]) / 26, 0, 1)
        f = lambda i: fan * ease(fan, 0.5 * i / 110, 0.5) * (math.cos(1.7 * settle + 0.3 * i * min(1, settle)) * math.exp(-0.42 * settle) if settle else 1)
        thin = 1 - ease(now, at("f5", "special") - 0.2, 0.6) * (1 - ease(settle, 0, 0.8))
        for i, q in enumerate(DATA["paths"]):
            k = f(i)
            c = mix(ICE, mix(VIO, ROSE, rank[i]), paint)
            ink.line(spot(TRUE + q * k)[::4], c, 2.2, a * fan * (0.42 if thin > 0.99 else lerp(0.10, 0.42, thin)) * lerp(1, 0.45, ease(settle, 4, 3)), 0.25)
        nud = 1.35 * math.sin(1.5 * (now - at("f5", "Nudge"))) * ease(now, at("f5", "Nudge") - 0.1, 0.4) * (1 - ease(settle, 0, 0.6))
        N = TRUE + np.outer(np.sin(PI * TT / T0), (0, nud))
        if abs(nud) > 0.01:
            ink.line(spot(N)[::3], WHITE, 4, 0.9, 0.5)
        th = ease(now, at("f3", "throw") + 0.1, 0.01)
        s = now - at("f3", "throw") - 0.1
        show = min(1, max(0, s / 1.5))
        n = max(2, int(show * 240))
        ink.line(spot(TRUE)[:n], AMB, 7, a * th, 1.0)
        j = int((show if s < 1.5 else (s / 2.4) % 1) * 240)
        D.ball(ink, *spot(TRUE)[j], 24, AMB, a, 0.8)
        for q in (0, -1):
            ink.dot(*spot(TRUE)[q], 10, WHITE, a, 0.5)
        for m, i in enumerate((4, 17, 31, 52)):                   # a few scores
            p = spot(TRUE + DATA["paths"][i])[(70, 110, 150, 185)[m]]
            k = window(now, at("f4", "score") - 0.2 + 0.25 * m, S["f5"] - 0.5)
            self.big(ink, "%.1f" % sc[i], p[0], p[1] - 10, 46, WHITE, k)
        self.big(ink, "%.1f" % DATA["best"], *(spot(TRUE)[120] + (0, 60)), 60, AMB, window(now, at("f4", "score") + 1.2, S["f5"] - 0.5))
        k = window(now, at("f4", "energy") - 0.3, S["f5"] - 0.6)
        self.big(ink, "action = movement - height, added up", MID, 80, 72, WHITE, k * ease(now, at("f4", "subtract") - 0.2, 0.6))
        if v > 0:
            cx, cy, wx, hy = 1470, 740, 330, 440                  # calculated: the score when the middle is nudged up or down
            z = np.linspace(-1.9, 1.9, 60)
            sq = lambda q: action(TRUE + np.outer(np.sin(PI * TT / T0), (0, q))) - DATA["best"]
            top = sq(1.9)
            m = np.array([sq(q) for q in z]) / top
            ink.arrow(cx - wx - 50, cy + 40, cx - wx - 50, cy - hy - 60, GREY, 4, v, 22, 0)
            ink.arrow(cx - wx - 50, cy + 40, cx + wx + 70, cy + 40, GREY, 4, v, 22, 0)
            self.big(ink, "score", cx - wx - 40, cy - hy - 100, 54, GREY, v)
            self.big(ink, "nudge", cx + wx, cy + 90, 54, GREY, v)
            ink.line(np.stack([cx + z / 1.9 * wx, cy - hy * m], -1), ICE, 6, v, 0.7)
            ink.dot(cx + nud / 1.9 * wx, cy - hy * sq(nud) / top, 20, WHITE if abs(nud) > 0.05 else AMB, v)
            k = ease(now, at("f5", "bottom") - 0.4, 0.6)
            ink.line([(cx - 130 * k, cy), (cx + 130 * k, cy)], AMB, 5, k * v, 0.9)

    def s_works(self, ink, u, t):
        now, at, S = self.now, self.at, self.S
        for i, (w, c) in enumerate((("balls", AMB), ("planets", ICE), ("light", WHITE), ("electricity", VIO))):
            k = ease(now, at("f6", w) - 0.35, 0.6)
            if k <= 0:
                continue
            x, y, s = 270 + 460 * i, 400, now - at("f6", w) + 0.4
            if i == 0:
                q = np.linspace(-1, 1, 60)
                ink.line(np.stack([x + 170 * q, y + 170 - 340 * (1 - q * q)], -1), c, 5, k, 0.8)
                z = (s * 0.6) % 2 - 1
                D.ball(ink, x + 170 * z, y + 170 - 340 * (1 - z * z), 20, c, k, 0.6)
            elif i == 1:
                f = lambda M: np.array(kepler(M, 0.5)) * (180, -180) + (x + 85, y)
                ink.line([f(q) for q in np.linspace(0, 2 * PI, 90)], c, 5, k, 0.7, close=True)
                ink.dot(x + 85, y, 22, AMB, k)
                D.ball(ink, *f(s * 2), 18, c, k, 0.6)
            elif i == 2:                                          # light bends at the water, on the quickest road
                ink.c.drawRect(skia.Rect.MakeXYWH(x - 185, y, 370, 190), fill(0x2F6FB0, 0.35 * k))
                b = math.asin(math.sin(0.9) / 1.33)
                p = [(x - 180 * math.tan(0.9) * 0.78, y - 140), (x, y), (x + 180 * math.tan(b), y + 180)]
                ink.line(p, AMB, 6, k, 1.2)
                z = (s * 0.7) % 1
                q = np.array(p[0]) * (1 - 2 * z) + np.array(p[1]) * 2 * z if z < 0.5 else np.array(p[1]) * (2 - 2 * z) + np.array(p[2]) * (2 * z - 1)
                ink.dot(*q, 12, WHITE, k)
            else:
                for j in range(12):
                    q = 2 * PI * j / 12
                    for m in range(3):
                        r = 45 + ((s * 0.5 + m / 3) % 1) * 130
                        ink.arrow(x + r * math.cos(q), y + r * math.sin(q), x + (r + 32) * math.cos(q), y + (r + 32) * math.sin(q), c, 3.5, k * (1 - (r - 45) / 140), 15)
                ink.dot(x, y, 26, c, k)
            self.big(ink, w, x, 700, 74, WHITE, k)

    # ---- 7. the proof
    def s_proof(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        a = ease(t, 0, 0.5)
        P = self.spot(TRUE, 300, 790, 95)
        sh = 190 * ease(now, at("g1", "slide") - 0.2, 1.2)
        split = ease(now, at("g3", "nudged") - 0.4, 0.8)
        ends = ease(now, at("g3", "moved") - 0.2, 0.6)
        free = ease(now, at("g4", "nothing") - 0.4, 0.8)
        walk = ease(now, S["g5"] - 0.2, 0.7)
        line = ease(now, S["g6"] - 0.3, 0.7)
        back = 1 - line
        ink.line([(180, 830), (1740, 830)], GREY, 3, 0.7 * a * back, 0)
        ink.line(P, AMB, 7, a * lerp(1, 0.55, split) * back, lerp(1, 0.4, split))
        ink.line(P + (sh, 0), mix(WHITE, ICE, split), 5, a * (sh > 1) * (1 - 0.75 * free) * (1 - walk) * back, 0.6)
        if sh > 1 and split < 1:
            for i in range(0, 241, 30):
                ink.arrow(P[i, 0], P[i, 1], P[i, 0] + sh, P[i, 1], WHITE, 3, 0.55 * (1 - split), 16, 0.2)
        sc = "%.1f" % DATA["best"]
        k = ease(now, S["g2"] - 0.1, 0.5) * (1 - split)
        self.big(ink, "score " + sc, 420, 200, 80, AMB, k)
        self.big(ink, "=", 960, 200, 100, WHITE, ease(now, at("g2", "can't") - 0.2, 0.4) * (1 - split))
        self.big(ink, "score " + sc, 1500, 200, 80, WHITE, ease(now, at("g2", "score") - 0.2, 0.5) * (1 - split))
        k = split * (1 - walk)
        for i in range(20, 225, 17):                              # the middle, nudged
            ink.arrow(P[i, 0], P[i, 1], P[i, 0] + sh, P[i, 1], ICE, 4, 0.8 * k * (1 - free), 18, 0.4)
        self.big(ink, "the middle", MID, 460, 80, ICE, k * (1 - free))
        self.big(ink, "the middle: 0", MID, 460, 80, ICE, k * free * 0.6)
        for i, w in ((0, "start"), (240, "finish")):
            q = ends * (1 - walk)
            ink.arrow(P[i, 0], P[i, 1], P[i, 0] + sh, P[i, 1], AMB, 11, q, 40, 1.1)
            self.big(ink, w, P[i, 0] + sh / 2 + (0 if i else -20), 890, 64, AMB, q)
        k = ease(now, at("g4", "cancel") - 0.3, 0.5) * (1 - walk)
        p = 1 + 0.08 * math.sin(6 * max(0, now - E["g4"])) * k
        self.big(ink, "start", 700, 190, 100 * p, AMB, k)
        self.big(ink, "=", 950, 190, 100, WHITE, k)
        self.big(ink, "finish", 1210, 190, 100 * p, AMB, k)
        if walk > 0:                                              # two places on the path, and the sideways momentum at each
            s = max(0, now - at("g5", "choose") + 0.4)
            i = int(120 - 120 * math.cos(0.75 * s))
            j = int(120 + 120 * math.cos(1.1 * s))
            i, j = max(0, min(240, i)), max(0, min(240, j))
            for q, c in ((i, AMB), (j, ICE)):
                ink.arrow(P[q, 0], P[q, 1], P[q, 0] + 190, P[q, 1], c, 10, walk * back, 38, 1.0)
                D.ball(ink, P[q, 0], P[q, 1], 24, c, walk * back, 0.8)
            k = ease(now, at("g5", "momentum") - 0.3, 0.5) * back
            self.big(ink, "sideways momentum: 6.0", 500, 190, 66, AMB, k)
            self.big(ink, "=", 960, 190, 100, WHITE, ease(now, at("g5", "finish") - 0.4, 0.4) * back)
            self.big(ink, "sideways momentum: 6.0", 1420, 190, 66, ICE, ease(now, at("g5", "finish") - 0.7, 0.5) * back)
        if line > 0:
            ink.arrow(330, 720, 330, 220, GREY, 4, line, 24, 0)
            ink.arrow(330, 720, 1620, 720, GREY, 4, line, 24, 0)
            self.big(ink, "momentum", 330, 160, 60, GREY, line)
            self.big(ink, "time", 1640, 780, 60, GREY, line)
            q = ease(now, S["g6"], 1.5)
            ink.line([(330, 450), (330 + 1240 * q, 450)], AMB, 10, line, 1.3)

    def s_others(self, ink, u, t):
        now, S, at = self.now, self.S, self.at
        w = ease(now, at("g7", "And", 1) - 0.2, 0.8)
        a = ease(t, 0, 0.5) * (1 - w)
        x, y = 560, 440
        if a > 0.01:                                              # a path round a star, turned about the star
            rot = 0.75 * ease(now, at("g7", "Turn") + 0.1, 1.6)
            M = np.linspace(-1.9, 1.9, 90)
            Q = np.array([kepler(q, 0.45) for q in M]) * (300, -300)
            for r, c, k in ((0, AMB, 0.6), (rot, WHITE, 1)):
                m = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
                ink.line(Q @ m + (x, y), c, 6, a * k, 0.7)
            ink.dot(x, y, 34, AMB, a, 1.2)
        self.panel(ink, 1, 1350, 300, a * ease(t, 0.3, 0.5), ease(now, at("g7", "spin") - 0.3, 0.5), 120, now, 560)
        if w > 0:
            P = self.spot(TRUE, 170, 700, 66)
            ink.line(P, AMB, 6, w, 0.8)
            late = ease(now, at("g7", "later") - 0.8, 0.8)
            s = now - at("g7", "shift")
            z = (s % 2.6) / 2.0
            D.ball(ink, *P[int(240 * min(1, max(0, z)))], 26, AMB, w * (1 if z <= 1 else 0.35), 0.7)
            z2 = z - 0.22 * late
            D.ball(ink, *P[int(240 * min(1, max(0, z2)))], 26, WHITE, w * late * (0.9 if 0 <= z2 <= 1 else 0.3), 0.5)
            self.big(ink, "a moment later", 566, 810, 68, WHITE, w * late)
            self.panel(ink, 2, 1350, 300, w, ease(now, at("g7", "energy") - 0.3, 0.5), 120, 2.4 * now, 560)

    def s_result(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        up = ease(now, S["g8"] + 0.1, 0.8)
        fin = ease(now, E["g8"] + 0.6, 1.2)
        for i in range(3):
            pulse = 1 + 0.05 * math.sin(2.0 * (now - E["g8"]) - 0.9 * i) * fin
            hot = 1 if i == 2 else lerp(0.35, 1, max(1 - up, fin))
            self.panel(ink, i, 380 + 580 * i, lerp(330, 270, up) + 60 * fin, ease(t, 0.1 * i, 0.5) * hot, 1, 130 * pulse, now * lerp(1, 1.6, fin), 460)
        self.big(ink, "today", 700, 790, 100, ROSE, ease(now, at("g8", "today") - 0.2, 0.4) * (1 - fin))
        self.big(ink, "=", 940, 790, 100, WHITE, ease(now, at("g8", "as") - 0.2, 0.4) * (1 - fin))
        self.big(ink, "yesterday", 1230, 790, 100, ROSE, ease(now, at("g8", "yesterday") - 0.2, 0.4) * (1 - fin))

    # ---- 8. the missing energy
    def decays(self):
        """When each electron comes out: one by one, then faster and faster."""
        if not hasattr(self, "_dec"):
            t0, out, t, g = self.S["h2"] + 0.1, [], self.S["h2"] + 0.1, 0.75
            while t < self.S["h4"] - 0.5 and len(out) < 1400:
                out.append(t)
                g = max(0.009, g * 0.86)
                t += g if t < self.S["h3"] - 0.2 else 0.32
            self._dec = np.array(out)
        return self._dec

    def s_beta(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        a = ease(t, 0, 0.6)
        p = ease(now, S["h3"] - 0.3, 0.8)                         # Pauli's idea
        hid = ease(now, at("h3", "invisible") - 0.5, 0.7)
        T, B = self.decays(), DATA["beta"]
        n = int(np.searchsorted(T, now))
        x, y = lerp(MID, 520, ease(now, S["h2"] - 0.7, 0.8)), 440
        rng = np.random.default_rng(5)
        ang = rng.uniform(0, 2 * PI, len(T) + 1)
        for i in range(max(0, n - 260), n):
            s = now - T[i]
            v = 330 + 520 * math.sqrt(B[i])
            if s * v > 1000:
                continue
            c, q = math.cos(ang[i]), math.sin(ang[i])
            X, Y = x + (70 + v * s) * c, y + (70 + v * s) * q
            f = max(0, 1 - s * v / 620) * min(1, max(0, (1030 - X) / 90)) * min(1, max(0, (900 - Y) / 60))
            if f > 0:
                ink.line([(X - 60 * c * B[i], Y - 60 * q * B[i]), (X, Y)], ICE, 3, 0.6 * f * a, 0.5)
                ink.dot(X, Y, 8, ICE, f * a)
            if hid > 0 and T[i] > S["h3"]:
                X, Y = x - (70 + 850 * s) * c, y - (70 + 850 * s) * q
                f = max(0, 1 - s * 850 / 620) * min(1, max(0, (1030 - X) / 90)) * min(1, max(0, (900 - Y) / 60))
                ink.c.drawCircle(X, Y, 15, pen(ROSE, 4, f * hid, (7, 7)))
                ink.q.drawCircle(X, Y, 15, pen(ROSE, 9, 0.6 * f * hid))
        sh = 5 * a * ease(now, at("h1", "atoms") - 0.3, 0.5)
        for i in range(30):                                       # the nucleus
            g = i * PI * (3 - 5 ** 0.5)
            r = 13 * math.sqrt(i + 0.5)
            D.ball(ink, x + r * math.cos(g) + sh * math.sin(now * 31 + i), y + r * math.sin(g) + sh * math.cos(now * 27 + 2 * i), 19, ROSE if i % 5 < 2 else AMB, a, 0.4)
        gx, gy, w, h = 1130, 760, 640, 520                        # how many electrons had how much energy
        k = ease(now, S["h2"] - 0.2, 0.6) * (1 - p)
        ink.arrow(gx, gy, gx + w + 60, gy, GREY, 4, k, 22, 0)
        ink.arrow(gx, gy, gx, gy - h - 40, GREY, 4, k, 22, 0)
        self.big(ink, "electron's energy", gx + w / 2, gy + 70, 56, ICE, k)
        if k > 0:
            m = np.histogram(B[:n], 26, (0, 1))[0]
            top = max(14, m.max() * 1.05)
            for i, q in enumerate(m):
                R = skia.Rect.MakeXYWH(gx + 6 + w * i / 26, gy - 3 - h * 0.92 * q / top, w / 26 - 5, h * 0.92 * q / top)
                ink.c.drawRect(R, fill(ICE, 0.75 * k))
                ink.q.drawRect(R, fill(ICE, 0.3 * k))
        X = gx + w
        ink.line([(X, gy), (X, gy - h)], AMB, 6, k, 0.9, (16, 14))
        self.big(ink, "what went in", X - 90, gy - h - 60, 54, AMB, k)
        q = window(now, at("h2", "missing") - 0.3, at("h2", "missing") + 5.0)
        i = max(0, n - 1)
        if p > 0:                                                 # electron + something = always the same
            b = B[i] if len(T) else 0.5
            e = ease(now, T[i], 0.18)
            b0 = B[i - 1]
            v = lerp(b0, b, e)
            self.bar(ink, 1450, 740, 190, 560, 0, ICE, p)
            self.bar(ink, 1450, 740, 190, 560, v, ICE, p, False)
            R = skia.Rect.MakeXYWH(1355, 180, 190, 560 * (1 - v))
            ink.c.drawRect(R, fill(ROSE, 0.30 * hid))
            ink.c.drawRect(R, pen(ROSE, 5, hid, (12, 10)))
            ink.line([(1300, 172), (1600, 172)], AMB, 6, p, 0.9)
            self.big(ink, "what went in", 1450, 120, 58, AMB, p)
            self.big(ink, "electron", 1450, 815, 62, ICE, p)
            self.big(ink, "?", 1450, 180 + 280 * (1 - v), 110, ROSE, hid * min(1, (1 - v) * 4))

    def s_storm(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        a = ease(t, 0, 0.8)
        name = ease(now, S["h5"] - 0.4, 0.8)
        rush = ease(now, at("h4", "trillions") - 0.8, 1.2)
        for x, y, v in DATA["storm"][:int(120 + 780 * rush)]:
            q = (x + 0.75 * v * t) % 1.4 - 0.2
            X, Y = q * W, y * 1000 + 0.22 * q * 500 - 80
            f = a * (0.13 + 0.16 * v) * min(1, max(0, (930 - Y) / 60)) * (1 - 0.7 * name)
            if f > 0:
                ink.line([(X - 110 * v, Y - 14 * v), (X, Y)], ROSE, 2, f, 0.3)
        x0, y0, w, h = 520, 200, 880, 520
        k = a * (1 - name)
        R = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, h), 40, 40)
        ink.c.drawRRect(R, fill(0x18406B, 0.42 * k))
        ink.c.drawRRect(R, pen(ICE, 6, k))
        ink.q.drawRRect(R, pen(ICE, 9, 0.5 * k))
        b = at("h4", "detector") - 0.2                            # one second here is ten minutes there
        flash = [q for q in (0.9, 2.6, 5.4, 6.5, 8.9, 11.3, 12.4) if b + q < now]
        for i, q in enumerate(flash):
            s = now - b - q
            X, Y = x0 + 120 + (i * 263) % (w - 240), y0 + 110 + (i * 181) % (h - 220)
            f = math.exp(-2.6 * s) * k
            ink.dot(X, Y, 12, WHITE, f, 4.0)
            ink.c.save()
            ink.c.clipRRect(R, True)
            for r in (70, 130, 210):
                ink.c.drawCircle(X, Y, r * min(1, s * 5) + 60 * s, pen(MINT, 4, 0.8 * f))
                ink.q.drawCircle(X, Y, r * min(1, s * 5) + 60 * s, pen(MINT, 12, 0.6 * f))
            ink.c.restore()
        mins = max(0, now - b) * 10
        k *= ease(now, b - 0.3, 0.5)
        self.big(ink, "%d h %02d min" % (mins // 60, mins % 60), 720, 830, 70, GREY, k)
        self.big(ink, "caught: %d" % len(flash), 1200, 830, 70, MINT, k)
        r = 130
        ink.c.drawCircle(MID, 390, r, fill(ROSE, 0.55 * ease(now, at("h5", "neutrino") - 0.2, 0.9)))
        ink.c.drawCircle(MID, 390, r, pen(ROSE, 7, name, (18, 16) if now < at("h5", "neutrino") + 0.3 else None))
        ink.q.drawCircle(MID, 390, r, fill(ROSE, 0.8 * ease(now, at("h5", "neutrino") - 0.2, 0.9)))
        self.big(ink, "neutrino", MID, 680, 160, WHITE, ease(now, at("h5", "neutrino") - 0.2, 0.6), glow=0.5)

    # ---- 9. the hidden dial
    def s_electron(self, ink, u, t):
        now, S, at = self.now, self.S, self.at
        a = ease(t, 0, 0.8)
        X = np.linspace(160, 1760, 500)
        env = np.exp(-((X - MID) / 380) ** 2)
        for i in range(7):
            z = (i - 3) / 3
            y = 440 + env * (130 * np.cos((X - MID) / 42 - 3.2 * now + 0.25 * i) * (1 - 0.35 * abs(z)) + 70 * z)
            ink.line(np.stack([X, y], -1), mix(ICE, VIO, abs(z)), 3, a * (0.85 - 0.5 * abs(z)) * (1 - 0.55 * ease(now, at("i1", "dial") - 0.8, 0.7)), 0.6)
        k = ease(now, at("i1", "carries") - 0.3, 0.7)
        ink.c.drawCircle(MID, 440, 170, fill(BG, 0.75 * k))
        self.dial(ink, MID, 440, 170 * (0.7 + 0.3 * k), 3.2 * now, VIO, k, 9)
        self.big(ink, "electron", MID, 780, 90, WHITE, ease(now, at("i1", "electron") - 0.2, 0.5))

    def dials(self, ink, a, turn, wind=0.0, rows=11, y0=70, y1=640, now=0.0):
        nx = 30
        for j in range(rows):
            for i in range(nx):
                x, y = 60 + 62.07 * i, y0 + (y1 - y0) * (j + 0.5) / rows
                r1, r2 = math.hypot(x - 760, y + 260), math.hypot(x - 1160, y + 260)
                f = np.exp(1j * r1 / 19) + np.exp(1j * r2 / 19)
                th = float(np.angle(f)) + turn + wind * 1.5 * math.sin(x / 210 - 1.7 * now + 0.6 * math.sin(y / 160 + now))
                m = 0.25 + 0.375 * abs(f)
                c = D.ramp(np.array([(th / (2 * PI)) % 1]), (AMB, ROSE, VIO, ICE, MINT, AMB))[0] * 255
                col = (int(c[0]) << 16) | (int(c[1]) << 8) | int(c[2])
                r = 23
                ink.c.drawCircle(x, y, r, pen(col, 2.4, 0.75 * a * m))
                ink.c.drawLine(x, y, x + r * 0.92 * math.cos(th), y - r * 0.92 * math.sin(th), pen(col, 4, a * m))
                ink.q.drawLine(x, y, x + r * math.cos(th), y - r * math.sin(th), pen(col, 10, 0.9 * a * m))

    def s_dials(self, ink, u, t):
        now, S, at = self.now, self.S, self.at
        a = ease(t, 0, 0.8)
        s = max(0, now - at("i2", "Turn") + 0.1)
        self.dials(ink, a, 1.7 * s * ease(s, 0, 0.8))
        k = a * ease(now, S["i2"] + 0.8, 0.8)                     # the light they make: worked out from the dials, and it never moves
        X = np.arange(0, W, 4.0) + 2
        f = np.abs(np.exp(1j * np.hypot(X - 760, 960) / 19) + np.exp(1j * np.hypot(X - 1160, 960) / 19)) ** 2 / 4
        px = np.zeros((1, len(X), 4), np.uint8)
        px[0, :, :3] = (f[:, None] * D.arr(WHITE)).astype(np.uint8)
        px[0, :, 3] = 255 * f
        m = skia.Image.fromarray(px.copy(), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
        R = skia.Rect.MakeXYWH(0, 710, W, 130)
        so = skia.SamplingOptions(skia.FilterMode.kLinear)
        ink.c.drawImageRect(m, R, so, skia.Paint(Alphaf=k))
        ink.q.drawImageRect(m, R, so, skia.Paint(Alphaf=0.35 * k))
        self.big(ink, "what an experiment sees: no change", MID, 895, 54, WHITE, ease(now, at("i2", "experiment") - 0.3, 0.5))

    def four(self, ink, now, a, y=300, dead=0.0, r=105):
        for i in range(4):
            self.panel(ink, i, 255 + 470 * i, y, a if np.isscalar(a) else a[i], 1, r, now, 410, dead if i == 2 else 0)

    def s_charge(self, ink, u, t):
        now, at = self.now, self.at
        for i in range(4):
            a = ease(t, 0.1 * i, 0.5) * (0.45 if i < 3 else 1)
            full = 1 if i < 3 else ease(now, at("i3", "electric") - 0.3, 0.5)
            self.panel(ink, i, 255 + 470 * i, 330, a, full, 115 if i < 3 else 125, now, 410)
            if i == 3:
                self.big(ink, "?", 255 + 470 * i, 330 + 125 + 160, 70, VIO, a * (1 - full) * ease(now, at("i3", "number") - 0.3, 0.4))

    def s_tank(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        a = ease(t, 0, 0.7)
        out = 1 - ease(now, at("i4", "die") - 0.6, 0.7)
        x, y, r = 600, 450, 330
        ink.path(skia.Path.Circle(x, y, r), ICE, 6, a * out, 0.6)
        ink.c.drawCircle(x, y, r, fill(0x18406B, 0.35 * a * out))
        for i in range(110):                                      # light sensors on the inside
            q, z = i * PI * (3 - 5 ** 0.5), 1 - 2 * (i + 0.5) / 110
            s = math.sqrt(1 - z * z)
            if s * math.cos(q) < 0.15:
                ink.c.drawCircle(x + r * 0.93 * s * math.sin(q), y - r * 0.93 * z, 9, fill(AMB, 0.55 * a * out))
        D.ball(ink, x + 8 * math.sin(2 * now), y + 8 * math.cos(1.7 * now), 34, VIO, a * out, 0.9)
        ink.text("-", x + 8 * math.sin(2 * now), y + 8 * math.cos(1.7 * now) - 6, 70, WHITE, a * out)
        k = ease(now, at("i4", "tank") - 0.3, 0.5) * out
        d = int(408 * ease(now, at("i4", "tank"), at("i4", "days") - at("i4", "tank") + 0.2))
        self.big(ink, "%d days" % d, 1370, 330, 150, WHITE, k)
        self.big(ink, "0 found", 1370, 560, 130, MINT, ease(now, at("i4", "no") - 0.3, 0.4) * out)
        k = ease(now, at("i4", "last") - 0.4, 0.6)
        num = "66,000,000,000,000,000,000,000,000,000"
        n = int(len(num) * ease(now, at("i4", "last") - 0.4, E["i4"] - at("i4", "last")))
        f = serif(96)
        self.big(ink, num[:n], MID - f.measureText(num) / 2, 420, 96, AMB, k, 0, 0.6)
        self.big(ink, "years", MID, 580, 110, WHITE, ease(now, E["i4"] - 0.7, 0.5))

    def s_wind(self, ink, u, t):
        self.dials(ink, ease(t, 0, 0.8), 0.7 * t, ease(t, 0.8, 1.5), 15, 60, 900, t)

    # ---- 10. where the energy went
    def s_again(self, ink, u, t):
        now = self.now
        s = np.linspace(-60, 1980, 500)
        y = 440 + 60 * np.exp(-((s - MID) / 700) ** 2) * np.cos(2 * PI * (s - MID) / 900 - 1.2 * now)
        ink.line(np.stack([s, y], -1), ROSE, 5, 0.85 * ease(t, 0, 0.8), 0.8)

    def s_grid(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        b, e = at("j3", "stretching") - 0.3, E["j3"] + 7.4
        k = max(0.0, min(1.0, (now - b) / (e - b)))
        k = ease(k, 0, 1) * 0.35 + 0.65 * k
        z = math.exp(k * math.log(1100))                          # 1,100 times bigger by the end
        a = ease(t, 0, 0.7)
        br = ease(now, at("j4", "broken") - 0.4, 0.8)
        for lvl in range(-1, 7):                                  # squares grow, and finer ones appear inside them
            s = 150.0 * z / 4 ** lvl
            if 60 < s < 5200:
                f = min(1, (s - 60) / 120) * min(1, max(0, (5200 - s) / 2500)) * (1 if k > 0 or lvl == 0 else 0)
                self.zoomgrid(ink, s, 0.75 * a * f * (1 - 0.6 * br))
        gal = DATA["gal"]
        q = ease(now, at("j3", "Space") - 0.2, 1.0)
        for i, (x, y, r, th) in enumerate(gal):
            q0 = (i * 0.6180339 + math.log(z) / math.log(25)) % 1  # when one has drifted out of sight, another starts far off
            zz = 0.11 * 25 ** q0
            X, Y = MID + x * zz, 440 + y * zz
            if -60 < X < W + 60 and -60 < Y < 925:
                f = q * a * min(1, q0 * 5) * min(1, max(0, (925 - Y) / 60)) * (1 - 0.92 * br)
                R = skia.Rect.MakeLTRB(-r * 1.5, -r * 0.55, r * 1.5, r * 0.55)
                ink.c.save()
                ink.c.translate(X, Y)
                ink.c.rotate(math.degrees(th))
                c = (WHITE, ICE, AMB, ROSE)[i % 4]
                ink.c.drawOval(R, fill(c, 0.5 * f))
                ink.c.drawCircle(0, 0, r * 0.4, fill(WHITE, 0.9 * f))
                ink.c.restore()
                ink.q.drawCircle(X, Y, r * 1.6, fill(c, 0.6 * f))
        lam = min(2600, 60 * z ** 0.55)
        s = np.linspace(-60, 1980, 600)
        y = 440 + lerp(75, 45, k) * np.exp(-((s - MID) / 620) ** 2) * np.cos(2 * PI * (s - MID) / lam - 1.5 * t)
        w = q * a * (1 - br)
        ink.line(np.stack([s, y], -1), mix(AMB, ROSE, k), 6, w, 1.0)
        n = ease(now, at("j3", "grown") - 0.3, 0.5) * (1 - ease(now, S["j4"] - 0.3, 0.5))
        self.big(ink, "× %s" % format(int(z), ","), 1640, 800, 120, WHITE, n, glow=0.6)
        for w, x in (("yesterday", 560), ("today", 1360)):
            self.big(ink, w, x, 440, 110, ROSE, window(now, at("j2", "today" if w == "today" else "yesterday") - 0.3, S["j3"] + 0.4))
        self.floor(ink)
        v = ease(now, S["j4"] - 0.2, 0.7)
        if v > 0:
            self.panel(ink, 2, MID, 290, v, 1, 150, now * (1 - 0.6 * br), 480, br)
            if br > 0:                                            # a crack through the clock
                p = [(MID - 40, 150), (MID + 18, 215), (MID - 26, 270), (MID + 34, 330), (MID - 8, 380), (MID + 30, 430)]
                m = 1 + int(br * 5)
                ink.line(p[:m + 1], BG, 14, 1, 0)
                ink.line(p[:m + 1], ROSE, 4, 1, 0.9)

    @staticmethod
    def zoomgrid(ink, s, a):
        if a < 0.01:
            return
        for i in range(-int(MID / s) - 1, int(MID / s) + 2):
            x = MID + i * s
            ink.c.drawLine(x, 0, x, 940, pen(0x3A66A8, 2.4, a))
        for i in range(-int(440 / s) - 1, int(500 / s) + 2):
            y = 440 + i * s
            ink.c.drawLine(0, y, W, y, pen(0x3A66A8, 2.4, a))

    def s_views(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        l, r = ease(now, at("j5", "Some") - 0.3, 0.6), ease(now, at("j5", "Others") - 0.3, 0.6)
        ink.line([(MID, 130), (MID, 780)], GREY, 3, ease(t, 0, 0.6), 0.2)
        for x, k in ((500, l), (1420, r)):
            s = np.linspace(-330, 330, 200)
            y = 330 + 60 * np.exp(-(s / 260) ** 2) * np.cos(2 * PI * s / 420 - 1.4 * now)
            ink.line(np.stack([x + s, y], -1), ROSE, 5, ease(t, 0, 0.6), 0.8)
        f = 1 - ease(now, at("j5", "thief") - 1.2, 0.8) * 0.35
        self.big(ink, "energy isn't", 500, 560, 84, WHITE, l * f)
        self.big(ink, "conserved", 500, 660, 84, WHITE, l * f)
        self.big(ink, "the total has", 1420, 560, 84, WHITE, r * f)
        self.big(ink, "no clear meaning", 1420, 660, 84, WHITE, r * f)
        self.big(ink, "nothing was stolen", MID, 860, 88, AMB, ease(now, at("j5", "thief") - 0.4, 0.5))

    def s_einstein(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        a = ease(t, 0, 0.6)
        q = ease(now, at("j6", "She") - 0.3, 0.9)
        y = lerp(440, 170, q)
        self.big(ink, "1915", lerp(MID, 330, q), lerp(250, 170, q), 130, GREY, a)
        ink.tex(r"G_{\mu\nu}=\frac{8\pi G}{c^4}\,T_{\mu\nu}", MID, y + 30 * (1 - q), 150 - 20 * q, WHITE, a * ease(now, at("j6", "Einstein") - 0.2, 0.6), ease(now, at("j6", "Einstein") - 0.2, 1.4), glow=0.5)
        self.big(ink, "energy?", MID, 670, 120, ROSE, window(now, at("j6", "puzzle") - 0.3, at("j6", "She") - 0.1) * (0.75 + 0.25 * math.sin(3 * now)))
        for i in range(4):
            k = ease(now, at("j6", "reason") + 0.1 + 0.4 * i, 0.7)
            x = 255 + 470 * i
            ink.line([(MID + (x - MID) * 0.25, 290), (lerp(MID + (x - MID) * 0.25, x, k), lerp(290, 400, k))], KINDS[i][2], 4, k, 0.8)
            self.panel(ink, i, x, 530, k, 1, 95, now, 410)

    def s_end(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        b = at("j8", "here") - 0.6
        near = 1 - ease(now, S["j8"] - 0.2, 0.9)
        out = ease(now, E["j8"] + 0.6, 6.0)
        dark = 1 - ease(now, self.dur - 2.0, 1.7)
        s = max(0, now - S["j7"] + 0.1)
        h = bounce(s)
        z = math.exp(-out * 3.0)
        a = ease(t, 0, 0.5) * dark
        g = ease(now, S["j8"] - 0.2, 0.9)
        if g > 0:
            for lvl in range(-3, 3):
                q = 190.0 * z * 4 ** -lvl * (1 + 0.05 * (now - S["j8"]))
                if 60 < q < 3000:
                    self.zoomgrid(ink, q, 0.6 * g * dark * min(1, (q - 60) / 120) * min(1, (3000 - q) / 1200))
            if out > 0:                                           # the old light comes back
                for i, (x, y, th, v) in enumerate(DATA["old"]):
                    k = ease(out, 0.2 + 0.4 * i / 90, 0.3) * dark
                    X = (x * 2400 + math.cos(th) * 60 * v * now) % 2400 - 240
                    Y = (y * 1060 + math.sin(th) * 60 * v * now) % 1060 - 60
                    self.ripple(ink, X, Y, th, 34 * v, 44 * v, 20, mix(AMB, ROSE, x), k * 0.8 * min(1, max(0, (930 - Y) / 80)), 3, -now * 4)
        by = lerp(440, 800 - 560 * h, near)
        bx, r = lerp(MID, 520, near), 46 * lerp(1.5, 1, near) * max(0.16, z)
        if near > 0:
            ink.line([(230, 846), (810, 846)], GREY, 4, a * near, 0.2)
            self.energy(ink, 1330, 800, 560, 150, h, a * near, 1)
            ink.line([(1230, 240), (1430, 240)], WHITE, 7, a * near, 1.0)
            self.big(ink, "height + speed", 1330, 870, 62, WHITE, a * near)
        for i, (w, c) in enumerate((("here", AMB), ("like", ICE), ("today", ROSE))):
            k = ease(now, at("j8", w) - 0.4, 0.6) * (1 - ease(out, 0.1, 0.25)) * dark
            q = -PI / 2 + 2 * PI * i / 3 + 0.12 * (now - S["j8"])
            self.icon(ink, KINDS[i][0], MID + 560 * math.cos(q), 440 + 270 * math.sin(q), 105, c, k, now)
        D.ball(ink, bx, by, r, AMB, a, 0.8 + 0.6 * out)
        if near <= 0:
            self.floor(ink)

    def thumbnail(self, out):
        self.frame(1.0, False)
        ink, self.now = self.ink, 7.0
        ink.begin()
        for i in range(12):                                       # squares that get wider, like space
            x = 1920 * (i / 11) ** 1.8
            ink.c.drawLine(x, 0, x, H, pen(0x3A66A8, 2.5, 0.45))
        for y in range(90, H, 180):
            ink.c.drawLine(0, y, W, y, pen(0x3A66A8, 2.5, 0.3))
        x = np.linspace(-20, W + 20, 1500)                        # light that stretches and fades
        k = (x + 20) / (W + 40)
        ph = 2 * PI * np.cumsum(1 / (34 * 26 ** k)) * (x[1] - x[0])
        p = np.stack([x, 895 + np.interp(k, (0, 1), (125, 55)) * np.sin(ph)], -1)
        for i in range(60):
            q = i / 59
            ink.line(p[i * 25:i * 25 + 26], mix(AMB, ROSE, q * 1.3), lerp(11, 7, q), lerp(1, 0.75, q), lerp(1.2, 0.5, q))
        self.bar(ink, 1700, 690, 210, 560, 0.02, ROSE)
        self.big(ink, "0.1%", 1350, 610, 190, ROSE, glow=0.7)
        ink.end()
        for s, y, size, col in (("Where did", 220, 190, WHITE), ("the energy", 420, 190, WHITE), ("go?", 680, 270, AMB)):
            ink.c.drawString(s, 90, y, serif(size), pen(BG, 30, 0.9))
            ink.c.drawString(s, 90, y, serif(size), fill(col))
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
        m.music *= np.interp(np.arange(len(m.music)), x * K.SR, g).astype(np.float32)
        for k in CHAPTERS:
            m.thud(S[k + "1"] - 3.3, 0.22, 52)
            m.add(S[k + "1"] - 3.3, m.tone(220, 3, 1.4, (1, 0.5, 0.2)), 0.07)
        scale = [p + 12 * o for o in range(3) for p in (0, 2, 3, 5, 7, 8, 10)]
        note = lambda t, n, g=0.05: m.add(t, m.tone(220 * 2 ** (scale[n % 21] / 12), 0.9, 6, (1, 0.25, 0.06)), g)
        for line, end in (("b1", S["b3"] - 0.4), ("j7", S["j8"] - 0.2)):       # the ball lands
            t = (at("b1", "Drop") + 0.25 if line == "b1" else S["j7"] - 0.1) + 1.25
            while t < end:
                m.thud(t, 0.20, 95)
                t += 2.5
        for i in range(4):                                        # the machine: the weight lands, the battery gets a note
            t = E["b5"] + 0.3 + 1.65 * i
            m.thud(t + 1.65 * 0.9, 0.28, 60)
            note(t + 1.65 * 0.94, 7 + 2 * i, 0.08)
        m.thud(at("b5", "fall") + 0.65, 0.35, 55)
        note(at("b5", "back"), 5, 0.08)
        for i, w in enumerate(("Slide", "turn", "wait")):
            note(at("c7", w) - 0.1, 7 + 2 * i, 0.07)
        for t, v in DATA["hits"]:                                 # every knock in the silence after "momentum"
            if t < S["d5"] - E["d4"] - 1.0:
                note(E["d4"] + 0.1 + t, 6 + int(v / 45) % 13, min(0.05, 0.012 + v / 14000))
        for t in (at("c1", "Turn") - 0.1, at("c4", "over") - 0.4, at("c5", "facing") - 0.3, at("d5", "Put") - 0.4, at("f3", "throw") + 0.1, at("g1", "slide") - 0.2, at("g7", "Turn") + 0.1):
            m.whoosh(t, 0.09)
        for w in ("balls", "planets", "light", "electricity"):
            note(at("f6", w) - 0.2, 7 + len(w), 0.06)
        for t in (at("d4", "momentum"), at("e1", "angular"), at("g7", "energy"), at("i3", "electric")):
            m.add(t - 0.2, m.tone(329.6, 1.8, 2.5, (1, 0.4, 0.15)), 0.08)
        T = self.decays()
        for i, t in enumerate(T[T < S["h2"] + 6.0]):
            if i < 22 or i % 6 == 0:
                m.add(t, m.tone(1200 + 900 * DATA["beta"][i], 0.05, 60), 0.035)
        b = at("h4", "detector") - 0.2
        for q in (0.9, 2.6, 5.4, 6.5, 8.9, 11.3, 12.4):
            if b + q < S["h5"] - 0.4:
                m.add(b + q, m.tone(880, 1.6, 3, (1, 0.4, 0.2)), 0.08)
        m.thud(at("j4", "broken") - 0.2, 0.45, 46)
        m.thud(E["a5"] + 1.0, 0.4, 44)
        m.add(E["a5"] + 1.0, m.tone(110, 5, 0.8, (1, 0.6, 0.3, 0.2)), 0.12)

        def swell(a, b, g):                                       # chords that keep growing
            u = np.arange(int((b - a) * K.SR)) / K.SR
            for i, f in enumerate((55, 110, 164.8, 220, 329.6, 440)):
                m.add(a, np.sin(2 * PI * f * u) * np.clip(u / u[-1] * 6 - i, 0, 1) * np.clip((u[-1] - u) / 1.2, 0, 1), g)
        swell(E["e3"], S["e4"] - 0.2, 0.022)
        swell(E["f5"], S["f6"] - 0.1, 0.022)
        swell(E["g8"], S["h1"] - 3.8, 0.026)
        swell(E["i4"], S["j1"] - 3.8, 0.022)
        swell(at("j3", "stretching"), S["j4"] - 0.2, 0.026)
        swell(E["j8"], self.dur - 0.5, 0.030)


if __name__ == "__main__":
    load()
    Film.main()
