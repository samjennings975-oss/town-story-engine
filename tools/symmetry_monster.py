"""Symmetry and the Monster: a 10 minute widescreen maths video in the serious look (1920x1080, narrated, no people).

    .venv/bin/python tools/symmetry_monster.py --voice                  record the narrator, print when each line is said
    .venv/bin/python tools/symmetry_monster.py --stills d6+4,g4 dir     a few frames
    .venv/bin/python tools/symmetry_monster.py --sheet sheet.jpg        every line and every silence, small
    .venv/bin/python tools/symmetry_monster.py out.mp4                  the whole video
    .venv/bin/python tools/symmetry_monster.py --thumbnail out.jpg

The words are in monster_script.py, the maths (with its checks) in monster_maths.py, the drawing tools in monster_draw.py.
    calculated     every turn of the square, cube and dodecahedron and what it shuffles; the colour tables; the 4, 8 and 24-dimensional
                   shadows (all 196,560 points); the tiled disc of the j-function and its numbers; 196,883 dots; 6,075 Earths
    illustration   the Monster itself (a cloud of 196,883 points with the 60 turns of a dodecahedron), the opening galaxy, the five moving
                   answers, the letter, the tower of pages, and the black and white grid (random squares, not one of its real moves)
Sources: Wikipedia (Monster group; Sporadic group; Classification of finite simple groups; Monstrous moonshine), EBSCO (Griess, by hand),
Jefferson Lab (1.33e50 atoms in the Earth), MathWorld (kissing numbers), National Academies "The Secret Life of Numbers" ch. 28 (Conway's
Saturday), St Andrews and R. Gardner (Galois), Numberphile (Conway's wish).
"""
import math
import os
import sys

import numpy as np
import skia

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import short_kit as K  # noqa: E402
import wide_kit as WK  # noqa: E402
import monster_draw as D  # noqa: E402
import monster_maths as M  # noqa: E402
from monster_draw import EIGHT, FIVE, MINT, VIO  # noqa: E402
from monster_script import SCRIPT  # noqa: E402
from numba import njit  # noqa: E402
from piston_function import AMB, BG, GREY, ICE, ROSE, WHITE, ease, fill, lerp, mix, pen, poly, serif, typeset, window  # noqa: E402

PI, MID, W, H = math.pi, 960, 1920, 1080
DATA = {}                                                         # shared by every process
CHAPTERS = {"b": "Eight moves", "c": "Moves that make moves", "d": "The atoms of symmetry", "e": "Written before a duel", "f": "The complete list",
            "g": "Twenty-four dimensions", "h": "The biggest one", "i": "Moonshine"}
N = 196883
BIG = "{:,}".format(M.MONSTER)
GROUPS = BIG.split(",")
SPORADIC = [("M_{11}", 7920), ("M_{12}", 95040), ("J_1", 175560), ("M_{22}", 443520), ("J_2", 604800), ("M_{23}", 10200960), ("HS", 44352000), ("J_3", 50232960), ("M_{24}", 244823040),
            ("McL", 898128000), ("He", 4030387200), ("Ru", 145926144000), ("Suz", 448345497600), ("O'N", 460815505920), ("Co_3", 495766656000), ("Co_2", 42305421312000),
            ("Fi_{22}", 64561751654400), ("HN", 273030912000000), ("Ly", 51765179004000000), ("Th", 90745943887872000), ("Fi_{23}", 4089470473293004800), ("Co_1", 4157776806543360000),
            ("J_4", 86775571046077562880), ("Fi_{24}'", 1.2552e24), ("B", 4.1548e33), ("M", 8.0802e53)]
PARIAHS = ("J_1", "J_3", "J_4", "O'N", "Ru", "Ly")
FIRST = ("M_{11}", "M_{12}", "M_{22}", "M_{23}", "M_{24}")


def rm(s):
    return s if s[0] in "JMB" and s[:3] != "McL" else r"\mathrm{%s}%s" % (s.split("_")[0], "_" + s.split("_")[1] if "_" in s else "")


def dots_size(q):
    return 9 + 0.62 * math.log10(q)


# ------------------------------------------------------------------ things worked out once
def monster_points():
    """An artist's Monster: two curling threads, copied by the 60 turns of the dodecahedron. 196,883 points, one for each dimension."""
    rng, out, n = np.random.default_rng(6), [], 3281
    for a in range(2):
        m = n // 2 + (a < n % 2)
        s = np.sort(rng.uniform(0, 1, m))
        d0, d1 = rng.normal(0, 1, (2, 3))
        d0 /= np.linalg.norm(d0)
        ax = np.cross(d0, d1)
        ax /= np.linalg.norm(ax)
        th = 0.8 * 2 * PI * s * (1 if a % 2 else -1)
        c, z = np.cos(th)[:, None], np.sin(th)[:, None]
        p = d0 * c + np.cross(ax, d0) * z + ax * (ax @ d0) * (1 - c) + ax * 0.55 * np.sin(3 * th)[:, None]
        p /= np.linalg.norm(p, axis=1, keepdims=True)
        out.append(p * (0.16 + 0.84 * s ** 0.7)[:, None] + rng.normal(0, 0.006, (m, 3)))
    b, G = np.concatenate(out), M.dodecahedron()[2]
    P = np.concatenate([b @ g.T for g in G] + [rng.normal(0, 0.03, (23, 3))])
    return P[np.argsort(np.linalg.norm(P, axis=1), kind="stable")].astype(np.float32)


def load():
    if DATA:
        return
    d, rng = DATA, np.random.default_rng(2)
    d["mon"] = monster_points()
    r = np.linalg.norm(d["mon"], axis=1)
    d["moncol"] = D.ramp(np.clip(r, 0, 1), (WHITE, AMB, ROSE, VIO, ICE))
    i = np.arange(N)
    u = np.sqrt((i + 0.5) / N)                                    # the opening galaxy, two arms
    th = 5.2 * np.log(0.06 + u) + PI * rng.integers(0, 2, N) + rng.normal(0, 0.34, N)
    d["gal"] = np.stack([1.55 * u * np.cos(th), rng.normal(0, 0.05, N) * (1.2 - u), 1.55 * u * np.sin(th)], -1).astype(np.float32)
    d["order"] = rng.permutation(N)
    g = i * PI * (3 - 5 ** 0.5)
    d["sun"] = np.stack([np.sqrt(i + 0.5) * np.cos(g), np.sqrt(i + 0.5) * np.sin(g)], -1).astype(np.float32)
    L = M.leech().astype(np.float32)[rng.permutation(196560)]
    B = [b.astype(np.float32) for b in M.shadow_planes()]
    d["leech"] = [L @ B[k].T for k in (2, 3, 0)]
    d["leechpx"] = 440 / max(np.linalg.norm(q, axis=1).max() for q in d["leech"])
    a = M.e8().astype(float)
    (b8, C8) = M.e8_plane()
    b7 = M.plane(C8, 7 / 30)
    d["e8"] = a @ b8.T, a @ b7.T
    ip = a @ a.T
    d["e8e"] = [(p, q) for p, q in zip(*np.nonzero(np.triu(ip == 4)))]
    d["T8"], G3 = M.table(M.dihedral(4)), M.cube_turns()
    d["cube"] = G3
    d["tables"] = [M.table(M.dihedral(12)), M.table(G3[0]), M.table(M.dodecahedron()[2])]
    d["puzzle"] = D.Puzzle()


def partial(n, i, k):
    """Move i of an n-sided shape, a part k of the way (a flip is seen as a card turning over)."""
    if i < n:
        a = 2 * PI * i / n
        a = (a - 2 * PI if a > PI + 1e-6 else a) * k
        return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    a = PI * (i - n) / n + PI / 2
    v = np.array([math.cos(a), math.sin(a)])
    return np.eye(2) - (1 - math.cos(PI * k)) * np.outer(v, v)


def shape(n, r=1.0, turn=None):
    a = 2 * PI * np.arange(n) / n + (PI / 4 if n == 4 else PI / 2 if turn is None else turn)
    return r * np.stack([np.cos(a), np.sin(a)], -1)


@njit(fastmath=True, cache=True)
def bits(out, cells):
    """A grid of random black and white squares; cells is how many fit in one pixel."""
    n = out.shape[0]
    for y in range(n):
        for x in range(n):
            u, v = (x - n / 2) * cells + 98441.3, (y - n / 2) * cells + 98441.7
            if cells < 1:
                i, j = int(u), int(v)
            else:
                i, j = x, y
            q = (i * 374761393 + j * 668265263) & 0xFFFFFFFF
            q = ((q ^ (q >> 13)) * 1274126177) & 0xFFFFFFFF
            b = ((q ^ (q >> 16)) >> 5) & 1
            if cells >= 1:
                f = 120 + (b - 0.5) * 190 / cells ** 0.6
            else:
                e = min(1.0, max(0.0, min(u - i, 1 - u + i, v - j, 1 - v + j) / cells - 0.5))
                g = 0.5 * min(1.0, max(0.0, (1 / cells - 5) / 14))
                f = (120 + (95 if b else -95)) * (1 - g * (1 - e))
            out[y, x, 0], out[y, x, 1], out[y, x, 2], out[y, x, 3] = f, f * 0.98, f * 0.93, 255


# ------------------------------------------------------------------ the video
class Film(WK.Wide):
    SCRIPT = SCRIPT
    MUSIC, START, CRF, RATE = "calm", 1.0, 20, 14
    THUMB = None
    NUMBERS = {tuple(K.bare(w) for w in k.split()): v for k, v in {
        "one hundred and ninety-six thousand, eight hundred and eighty-three": "196,883", "one hundred and ninety-six thousand, eight hundred and eighty-four": "196,884",
        "one hundred and ninety-six thousand, five hundred and sixty": "196,560", "eighteen thirty-two": "1832", "nineteen seventy-three": "1973", "nineteen seventy-eight": "1978",
        "nineteen ninety-two": "1992", "nineteen sixties": "1960s", "nineteen eighty": "1980", "twenty twenty": "2020", "eighteen hundreds": "1800s"}.items()}

    def __init__(self):
        super().__init__()
        S, E, at = self.S, self.E, self.at
        G, _, P = M.cube_turns()
        walk = D.tour(G, PI / 2, 24, 1)
        t0, t1 = S["c6"] + 1.0, S["c8"] - 0.1                     # slow turns while it is explained, then all 24
        slow = list(np.linspace(t0, t1 - 1.6, 9))
        fast = list(np.linspace(t1, E["c8"] + 5.8, 23))
        self.cube = D.Turner(G, P, walk[:10] + walk, slow + [t1 - 0.62] + fast, [0.75] * 9 + [0.5] + [0.36] * 23)
        V, Ed, G, L, P = M.dodecahedron()
        self.F12 = self.pentagons(V, Ed)
        walk = D.tour(G, 2 * PI / 5, 26, 4)
        times = list(np.arange(S["d5"] + 5.0, S["d6"] + 1.8, 1.7)) + list(np.arange(at("d6", "Each"), E["d6"] + 7.2, 0.95))
        self.dod = D.Turner(G, P, walk[:len(times) + 1], times, 0.8)
        times = list(np.arange(S["e3"] + 3.6, E["e4"] + 0.5, 1.1))
        self.five = D.Turner(G, P, D.tour(G, 2 * PI / 5, len(times) + 1, 9), times, 0.95)
        rng = np.random.default_rng(5)
        self.pages = [(S["f1"] + 0.2 + 7.2 * (i / 150) ** 0.7, rng.uniform(-14, 14), rng.uniform(-0.05, 0.05)) for i in range(150)]
        self.rest = rng.permutation([i for i, (n, _) in enumerate(SPORADIC) if n not in FIRST])

    @staticmethod
    def pentagons(V, Ed):
        ic = [np.array(q, float) for a in (1, -1) for b in (1, -1) for q in ((0, a * M.PHI, b), (a * M.PHI, b, 0), (b, 0, a * M.PHI))]
        out = []
        for n in ic:
            f = list(np.argsort(-(V @ n))[:5])
            u = V[f[0]] - n * (V[f[0]] @ n) / (n @ n)
            v = np.cross(n, u) / np.linalg.norm(n)
            out.append(sorted(f, key=lambda i: math.atan2(V[i] @ v, V[i] @ u)))
        return out

    @property
    def SCENES(self):
        out = [("a1", 0, "s_open")]
        for line, f in (("a5", "s_unfold"), ("b1", "s_square"), ("b6", "s_shapes"), ("c1", "s_two"), ("c4", "s_table"), ("c6", "s_cube"), ("d1", "s_thirty"), ("d2", "s_hexagon"), ("d3", "s_puzzle"),
                        ("d5", "s_dodeca"), ("e1", "s_formula"), ("e3", "s_answers"), ("e5", "s_letter"), ("e6", "s_list"), ("f1", "s_pages"), ("f2", "s_atoms"), ("g1", "s_balls"), ("g2", "s_address"),
                        ("g3", "s_shadow"), ("g4", "s_leech"), ("g5", "s_calendar"), ("g6", "s_conway"), ("h1", "s_far"), ("h3", "s_size"), ("h5", "s_dims"), ("h7", "s_bits"), ("h8", "s_family"),
                        ("i1", "s_numbers"), ("i2", "s_disc"), ("i3", "s_plus"), ("i5", "s_bridge"), ("i9", "s_end")):
            if line[1:] == "1":
                out.append((line, -3.5, "s_card"))
            out.append((line, -0.5 if line[1:] == "1" else -0.3, f))
        return out

    # ---- small helpers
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

    def monster(self, ink, x, y, px, a=1.0, gain=1.0, n=N, spin=None, tilt=0.42, P=None, tint=None, glow=0.5, size=0):
        P = DATA["mon"] if P is None else P
        spin = self.now * 0.16 if spin is None else spin
        P, c = P[:n], DATA["moncol"][:n]
        if tint is not None:
            c = c * 0.35 + D.arr(tint) / 255 * 0.65
        S, z = D.seen(P, x, y, px, 4, (D.about((1, 0, 0), tilt) @ D.about((0, 1, 0), spin)).astype(np.float32))
        D.cloud(ink, S, c.astype(np.float32), gain, a, glow, np.clip(0.65 + 0.5 * z, 0.15, 1.3), size)

    def square(self, ink, m, x, y, r, a=1.0, gold=0.0, col=WHITE, w=6):
        """A square moved by the 2x2 matrix m, with one gold corner."""
        p = shape(4) @ np.asarray(m).T * (r, -r) * math.sqrt(2) + (x, y)
        ink.c.drawPath(poly(p, True), fill(col, 0.10 * a))
        ink.line(p, col, w, a, 0.5, close=True)
        if gold > 0.01:
            ink.dot(*p[0], r * 0.115 + 3, AMB, a * gold)

    def number(self, ink, x, y, size, a, shown=1.0, cols=6, col=WHITE, glow=0.3):
        """The Monster's 54 digits, in rows of groups, written from the left."""
        f = serif(size)
        cell = f.measureText("000,") + size * 0.12
        rows = [GROUPS[i:i + cols] for i in range(0, 18, cols)]
        n = shown * 54
        for j, row in enumerate(rows):
            for i, g in enumerate(row):
                k = (j * cols + i) * 3
                s = g[:max(0, min(3, int(n - k)))]
                if s:
                    s += "," if len(s) == 3 and k + 3 < 54 else ""
                    self.big(ink, s, x + (i - len(row) / 2) * cell, y + (j - (len(rows) - 1) / 2) * size * 1.25, size, col, a, 0, glow)

    def swap(self, ink, col, before, after, k, x, y, gap, r, a=1.0, label=None, cards=False):
        """A row of things that change places. before[i]: where thing i was, after[i]: where it goes."""
        for i, c in enumerate(col):
            p, q = before[i], after[i]
            X = x + (lerp(p, q, k) - (len(col) - 1) / 2) * gap
            Y = y - math.sin(PI * k) * (q - p) * gap * 0.24
            if cards:
                R = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(X - r * 0.72, Y - r, r * 1.44, r * 2), r * 0.16, r * 0.16)
                ink.c.drawRRect(R, fill(mix(BG, c, 0.24), a))
                ink.c.drawRRect(R, pen(c, 5, a))
                ink.q.drawRRect(R, pen(c, 9, 0.35 * a))
                ink.text(str(i + 1), X, Y, r * 1.1, c, a)
            else:
                ink.dot(X, Y, r, c, a, 0.6)

    # ---- 1. the Monster
    def s_open(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        grow = ease(now, -1.0, 3.3)
        n = int(math.exp(lerp(0, math.log(N), grow)))
        side, back = ease(now, S["a2"] - 0.2, 1.2), ease(now, S["a3"] - 0.3, 1.0)
        knot = ease(now, S["a4"] + 0.2, 2.4)
        P = DATA["gal"]
        if knot > 0:
            P = P + (DATA["mon"] - P) * knot
        dim = lerp(1, 0.32, side) * lerp(1, 1.3, back)
        dim = lerp(dim, 1, knot)
        title = ease(now, E["a4"] + 1.3, 1.2)
        if grow < 1:                                              # the points come out of one gold point
            ink.dot(MID, 480, 13 * (1 - grow), AMB, 1)
            P = P * (0.04 + 0.96 * grow)
            pick = DATA["order"][:n]
            Sx, z = D.seen(P[pick], MID, 480, 430, 4, (D.about((1, 0, 0), 0.62) @ D.about((0, 1, 0), now * 0.16)).astype(np.float32))
            q, depth = ease(grow, 0.45, 0.45), np.clip(0.65 + 0.5 * z, 0.15, 1.3)
            D.cloud(ink, Sx, DATA["moncol"][pick], 1.5, 1 - q, 0.6, depth, max(0.9, 3.4 * (1 - grow)))
            D.cloud(ink, Sx, DATA["moncol"][pick], 1.0, q, 0.5, depth)
        else:
            self.monster(ink, MID, 480, lerp(430, 415, knot), dim * (1 - 0.5 * title), 1.0, tilt=lerp(0.62, 0.42, knot), P=P)
        k = side * (1 - back)
        D.globe(ink, 500, 470, 290, round(2.2 + 0.12 * t, 3), k)
        self.number(ink, 1330, 470, 92, k, ease(now, S["a2"] + 0.3, E["a2"] - S["a2"]), 3)
        k = window(now, at("a3", "one") - 0.2, S["a4"] + 0.2)
        self.big(ink, "196,883", MID, 440, 330, WHITE, k)
        ink.text("dimensions", MID, 690, 90, AMB, k * ease(now, at("a3", "dimensions") - 0.2, 0.5))
        self.big(ink, "Symmetry and the Monster", MID, 470, 150, WHITE, title, glow=0.6)

    def s_unfold(self, ink, u, t):
        now, at = self.now, self.at
        k = ease(now, at("a5", "starting") - 0.4, 1.5)
        if k < 1:
            self.monster(ink, MID, 480, 415 * (1 - k) + 2, 1 - 0.6 * k, 1.0 / (1 + 6 * k))
        q = ease(now, at("a5", "square") - 0.35, 1.0)
        ink.dot(MID, 480, 12, AMB, k * (1 - q))
        if q > 0:
            a = (1 - q) * PI * 0.75
            self.square(ink, q * np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]), MID, 480, 220, 1)

    # ---- 2. eight moves
    def s_square(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        dark = ease(now, at("b1", "eyes") + 0.25, 0.4) * (1 - ease(now, at("b2", "them") - 0.1, 0.45))
        gold = ease(now, S["b3"] + 0.7, 0.5) * (1 - ease(now, at("b3", "exactly") - 0.2, 0.7))
        turn = ease(now, at("b3", "quarter") - 0.1, 1.2)
        small = ease(now, S["b4"] - 0.2, 0.9)
        self.square(ink, partial(4, 1, turn), MID, lerp(480, 330, small), lerp(220, 170, small), (1 - dark) * ease(t, 0, 0.6) * (1 - ease(now, at("b4", "quarter") - 0.4, 0.5)), gold)
        self.big(ink, "symmetry", MID, 840, 96, AMB, window(now, at("b3", "symmetry") - 0.1, S["b4"] - 0.3))
        if small > 0:
            f = at("b4", "four")
            on = [S["b5"] + 0.1, at("b4", "quarter") - 0.2, at("b4", "half") - 0.2, at("b4", "three") - 0.2] + [f - 0.1 + 0.45 * i for i in range(4)]
            for i in range(8):
                a = ease(now, on[i], 0.5)
                if a <= 0:
                    continue
                x, y = 330 + 420 * (i % 4), 270 + 380 * (i // 4)
                s = max(0.0, now - on[i] - 0.4)
                k = ease(s, 0, 1.0) if s < 2.6 else ease(s - 2.6 - 0.2 * i, 0, 1.0)
                if i:
                    self.square(ink, np.eye(2), x, y, 92, 0.22 * a, 0, GREY, 3)
                if i > 3:                                         # the mirror line
                    b = PI * (i - 4) / 4
                    d = 165 * np.array([math.cos(b), -math.sin(b)])
                    ink.line([(x - d[0], y - d[1]), (x + d[0], y + d[1])], ROSE, 3.5, a, 0.9, (14, 12))
                self.square(ink, partial(4, i, k), x, y, 92, a, 1, EIGHT[i], 5)
                c = ease(now, at("b5", "eight") - 0.7 + 0.08 * i, 0.4)
                self.big(ink, str(i + 1), x - 165, y - 105, 60, WHITE, c)

    def s_shapes(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        out = 1 - ease(now, E["b6"] + 0.5, 0.6)
        for x, w, n in ((400, "triangle", "6"), (960, "snowflake", "12"), (1520, "circle", "∞")):
            b = at("b6", w) - 0.3
            k = ease(now, b, 0.6) * out
            if k <= 0:
                continue
            s = now - b
            if n == "6":
                a = 2 * PI / 3 * (int(s / 1.4) + ease(s % 1.4, 0.3, 0.8))
                p = shape(3, 190, PI / 2 + a) * (1, -1) + (x, 430)
                ink.c.drawPath(poly(p, True), fill(AMB, 0.1 * k))
                ink.line(p, AMB, 6, k, 0.6, close=True)
            elif n == "12":
                a = PI / 3 * (int(s / 1.4) + ease(s % 1.4, 0.3, 0.8))
                for i in range(6):
                    q = a + PI / 3 * i
                    d, e = np.array([math.cos(q), math.sin(q)]), np.array([-math.sin(q), math.cos(q)])
                    c = np.array([x, 420])
                    ink.line([c, c + 200 * d], ICE, 6, k, 0.6)
                    for r, l in ((70, 40), (115, 58), (160, 34)):
                        for z in (1, -1):
                            ink.line([c + r * d, c + (r + l * 0.6) * d + z * l * 0.8 * e], ICE, 5, k, 0.5)
            else:
                ink.c.drawCircle(x, 420, 190, fill(ROSE, 0.1 * k))
                ink.path(skia.Path.Circle(x, 420, 190), ROSE, 6, k)
                ink.dot(x + 190 * math.cos(s * 1.8), 420 + 190 * math.sin(s * 1.8), 14, WHITE, k)
            if n == "∞":
                ink.tex(r"\infty", x, 760, 130, WHITE, k * ease(now, at("b6", "never"), 0.4), glow=0.3)
            else:
                self.big(ink, n, x, 760, 120, WHITE, k * ease(now, at("b6", "six" if n == "6" else "twelve") - 0.1, 0.4))
        for i in range(12):                                       # more and more sides
            n = i + 3
            k = ease(now, E["b6"] + 1.0 + 0.17 * i, 0.5)
            if k <= 0:
                continue
            x, y = 235 + 290 * (i % 6), 240 + 400 * (i // 6)
            s = max(0, now - E["b6"] - 2.6)
            a = 2 * PI / n * (int(s / 1.0) + ease(s % 1.0, 0.15, 0.7)) if s else 0
            c = EIGHT[1 + i % 7]
            p = shape(n, 110, PI / 2 - a) * (1, -1) + (x, y)
            ink.c.drawPath(poly(p, True), fill(c, 0.10 * k))
            ink.line(p, c, 5, k, 0.6, close=True)
            ink.dot(*p[0], 10, WHITE, k)
            self.big(ink, str(2 * n), x, y + 185, 64, WHITE, k)

    # ---- 3. moves that make moves
    def s_two(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        G, T = M.dihedral(4), DATA["T8"]
        two = ease(now, S["c3"] - 0.2, 0.7)
        if two < 1:
            steps = [(at("c1", "turn") - 0.1, 1), (at("c1", "flip") - 0.2, 4)]
            b = at("c2", "land")
            for i, m in enumerate((3, 6, 2, 7)):
                steps.append((b + 0.1 + 1.0 * i, m))
            state, m, k, pairs = 0, 0, 1.0, []
            for i, (b, mv) in enumerate(steps):
                if now >= b:
                    if i:
                        state = int(T[m, state])
                    m, k = mv, ease(now, b, 0.75)
            cur = partial(4, m, k) @ G[state]
            self.square(ink, cur, MID, 330, 185, (1 - two) * ease(t, 0, 0.5), 1)
            here = int(T[m, state]) if k > 0.98 else -1
            row = ease(now, S["c2"] - 0.2, 0.6) * (1 - two)
            for i in range(8):
                hit = row * (1 if i == here else 0)
                x = 225 + 210 * i
                if hit:
                    ink.c.drawCircle(x, 780, 88, fill(AMB, 0.16 * hit))
                    ink.q.drawCircle(x, 780, 95, fill(AMB, 0.35 * hit))
                self.square(ink, G[i], x, 780, 52, row * (0.45 + 0.55 * hit), 1, WHITE if hit else EIGHT[i], 4)
        if two > 0:
            for x, A, c in ((560, (("turn", 0, 1), ("flip", 0, 4)), AMB), (1360, (("flip", 1, 4), ("turn", 1, 1)), ICE)):
                m = np.eye(2)
                for j, (w, n, mv) in enumerate(A):
                    b = at("c3", w, n) - 0.15
                    k = ease(now, b, 0.7)
                    m = partial(4, mv, k) @ m
                    self.big(ink, w, x + (-130 if j == 0 else 130), 800, 74, c, two * ease(now, b, 0.3))
                    if j:
                        ink.arrow(x - 45, 800, x + 45, 800, GREY, 4, two * ease(now, b, 0.3), glow=0)
                self.square(ink, m, x, 420, 210, two, 1, WHITE, 7)
            k = ease(now, E["c3"] - 0.7, 0.4)
            ink.tex(r"\neq", MID, 420, 170, ROSE, k, glow=0.6)

    def grid(self, ink, T, x, y, size, a, upto=1.0, cols=None):
        """A colour table. T[i, j] is the move that comes out."""
        n = len(T)
        key = ("grid", n, id(T))
        if key not in DATA:
            pal = D.ramp(np.arange(n) / n, (AMB, ROSE, VIO, 0x4C7CE8, 0x46C8D8, MINT, 0xE8E27A, AMB)) if n > 8 else np.stack([D.arr(c) / 255 for c in EIGHT])
            DATA[key] = (np.clip(pal[T] * 255 * 0.92, 0, 255)).astype(np.uint8)
        c, h = DATA[key], size / n
        if upto >= 1:
            p = np.empty((n, n, 4), np.uint8)
            p[..., :3], p[..., 3] = c, 255
            m = skia.Image.fromarray(p, colorType=skia.kRGBA_8888_ColorType)
            R = skia.Rect.MakeXYWH(x, y, size, size)
            ink.c.drawImageRect(m, R, skia.SamplingOptions(), skia.Paint(Alphaf=a))
            ink.q.drawImageRect(m, R, skia.SamplingOptions(), skia.Paint(Alphaf=0.28 * a))
            if n <= 24:
                for i in range(n + 1):
                    ink.line([(x + i * h, y), (x + i * h, y + size)], BG, 4 if n == 8 else 2, a, 0)
                    ink.line([(x, y + i * h), (x + size, y + i * h)], BG, 4 if n == 8 else 2, a, 0)
            return
        for q in range(n * n):
            k = ease(upto * n * n, q, 2.0)
            if k > 0:
                i, j = divmod(q, n)
                s = h * (0.5 + 0.5 * k) - 4
                X, Y = x + (j + 0.5) * h, y + (i + 0.5) * h
                col = (int(c[i, j, 0]) << 16) | (int(c[i, j, 1]) << 8) | int(c[i, j, 2])
                ink.c.drawRect(skia.Rect.MakeXYWH(X - s / 2, Y - s / 2, s, s), fill(col, k * a))
                ink.q.drawRect(skia.Rect.MakeXYWH(X - s / 2, Y - s / 2, s, s), fill(col, (0.28 + 0.6 * (1 - ease(upto * n * n, q + 2, 5))) * k * a))

    def s_table(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        G = M.dihedral(4)
        more = ease(now, E["c4"] + 1.9, 1.0) * (1 - ease(now, S["c5"] - 0.5, 0.8))
        five = ease(now, S["c5"] - 0.5, 0.8)
        a, x, y, size = 1 - more, lerp(640, 960, five), 160, 720
        if a > 0.01:
            up = (now - S["c4"] - 0.8) / (E["c4"] - S["c4"] - 0.3)
            self.grid(ink, DATA["T8"], x, y, size, a, up)
            for i in range(8):
                k = ease(now, S["c4"] + 0.1 + 0.08 * i, 0.4) * a * (1 - five)
                self.square(ink, G[i], x + (i + 0.5) * 90, 105, 24, k, 1, EIGHT[i], 3)
                self.square(ink, G[i], x - 55, y + (i + 0.5) * 90, 24, k, 1, EIGHT[i], 3)
        if five > 0:
            k = five * (1 - ease(now, at("c5", "pattern") - 0.2, 1.2))
            s = now - S["c5"]
            m = int(s / 1.2) % 7 + 1
            self.square(ink, partial(4, m, ease(s % 1.2, 0.1, 0.9)), 480, 420, 190, k, 1, WHITE, 7)
            self.big(ink, "a group", 480, 800, 120, AMB, window(now, at("c5", "group") - 0.2, at("c5", "pattern") + 0.3))
        if more > 0.01:
            for i, (T, s) in enumerate(zip(DATA["tables"], ("12-sided shape: 24", "cube: 24", "dodecahedron: 60"))):
                k = more * ease(now, E["c4"] + 2.1 + 0.45 * i, 0.7)
                self.grid(ink, T, 110 + 590 * i, 190, 520, k)
                ink.text(s, 370 + 590 * i, 790, 56, WHITE, k)

    def glass_cube(self, ink, R, x, y, px, a, lines=0.0, w=6):
        P = D.CUBE @ R.T
        D.faces(ink, P, D.CUBE_F, x, y, px, ICE, 0.05 * a)
        D.wire(ink, P, D.CUBE_E, x, y, px, WHITE, w, a, 0.4)
        ds = DATA["cube"][1] @ R.T
        for i, d in enumerate(ds):
            if lines > 0:
                k = ease(lines, 0.2 * i, 0.4)
                s, _ = D.seen(np.array([-d, d]) * k, x, y, px)
                ink.line(s, FIVE[i], w + 3, a * min(1, 3 * k), 0.8)
                for q in s:
                    ink.dot(*q, w * 1.7, FIVE[i], a * min(1, 3 * k), 0.6)

    def s_cube(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        R, p, q, k, n = self.cube.at(now)
        side = ease(now, at("c7", "shuffles") - 0.6, 1.0)
        last = ease(now, S["c8"] - 0.3, 0.6)
        self.glass_cube(ink, R, lerp(MID, 560, side), 460, 205, ease(t, 0, 0.6), (now - at("c7", "draw") + 0.1) / 1.6)
        self.swap(ink, FIVE[:4], p, q, k, 1330, 460, 150, 44, side * (1 - last))
        self.swap(ink, FIVE[:4], p, q, k, 1330, 460, 205, 110, last, cards=True)
        c = ease(now, at("c6", "twentyfour") - 0.1, 0.4) * (1 - ease(now, S["c7"] - 0.2, 0.5))
        self.big(ink, "24", 1500, 460, 230, AMB, c)
        c = ease(now, at("c7", "exactly") - 0.2, 0.4) * (1 - last)
        ink.tex(r"4\times 3\times 2\times 1=24", 1330, 740, 100, WHITE, c, ease(now, at("c7", "exactly") - 0.2, 1.2))
        done = max(0, min(24, n - 9))
        self.big(ink, "%d" % done, 1330, 790, 130, AMB, last * ease(now, S["c8"], 0.4))

    # ---- 4. the atoms of symmetry
    def s_thirty(self, ink, u, t):
        now, at, E = self.now, self.at, self.E
        a = at("d1", "Thirty") - 0.2
        k, c = ease(now, a, 0.5), ease(now, at("d1", "two") - 0.5, 0.8)
        early = 1 - ease(now, a - 0.2, 0.5)
        for i, (n, f) in enumerate(((12, r"3\times 4"), (35, r"5\times 7"), (18, r"2\times 9"))):
            q = ease(now, self.S["d1"] + 0.1 + 0.35 * i, 0.5) * early
            self.big(ink, str(n), 400 + 560 * i, 330, 150, WHITE, q)
            ink.tex(f, 400 + 560 * i, 560, 100, ICE, q * ease(now, self.S["d1"] + 0.8 + 0.35 * i, 0.5))
        glow = ease(now, at("d1", "prime") - 0.3, 0.5)
        rng = np.random.default_rng(1)
        for i in range(30):                                       # thirty dots go into 2, 3 and 5
            x0, y0 = MID + (i % 6 - 2.5) * 78, 600 + (i // 6 - 2) * 62
            g = 0 if i < 2 else 1 if i < 5 else 2 if i < 10 else 3
            if g < 3:
                m, j = ((2, i), (3, i - 2), (5, i - 5))[g]
                p = shape(m, 62 + 7 * m, -PI / 2) + ((400, 960, 1520)[g], 700)
                x1, y1, v = *p[j], 1
            else:
                x1, y1, v = x0 + rng.normal(0, 60), y0 + rng.normal(0, 60), 1 - ease(c, 0.1, 0.7)
            col = (AMB, ICE, ROSE, GREY)[g]
            ink.dot(lerp(x0, x1, c), lerp(y0, y1, c), 17, mix(WHITE, col, c), k * v, 0.5 + 0.5 * glow)
        self.big(ink, "30", MID, 260, 250, WHITE, k * (1 - c))
        for i, (n, w) in enumerate((("2", "two"), ("3", "three"), ("5", "five"))):
            self.big(ink, n, 400 + 560 * i, 360, 280, (AMB, ICE, ROSE)[i], ease(now, at("d1", w) - 0.2, 0.4), glow=0.2 + 0.7 * glow)
            if i:
                ink.tex(r"\times", 120 + 560 * i, 360, 130, GREY, ease(now, at("d1", "times", i - 1) - 0.1, 0.4))
        self.big(ink, "prime", MID, 880, 80, WHITE, 0)

    def s_hexagon(self, ink, u, t):
        now, at, S = self.now, self.at, self.S
        s = max(0.0, now - at("d2", "hexagon") - 0.2) / 0.95
        n, k = int(s), ease(s % 1, 0.1, 0.7)
        apart = ease(now, at("d2", "made") - 0.3, 1.0)
        a = ease(t, 0, 0.5)

        def ring(m, x, col, alpha, r, name):
            if alpha < 0.01:
                return
            p = shape(m, r, PI / 2) * (1, -1) + (x, 430)
            if m > 2:
                ink.c.drawPath(poly(p, True), fill(col, 0.10 * alpha))
            ink.line(p, col, 7, alpha, 0.6, close=m > 2)
            for q in p:
                ink.dot(*q, 11, col, alpha, 0.3)
            w = PI / 2 - 2 * PI / m * ((n % m) + k)
            rr = r * (1 if m < 3 else math.cos(PI / m) / math.cos(((w - PI / 2) % (2 * PI / m)) - PI / m))
            X, Y = x + rr * math.cos(w), 430 - rr * math.sin(w)
            if m == 2:
                X, Y = x + 0.55 * r * math.cos(w), 430 - r * math.sin(w)
            ink.dot(X, Y, 24, WHITE, alpha)
            self.big(ink, name, x, 790, 90, col, alpha)
        ring(6, lerp(MID, 420, apart), AMB, a, 230, "6 turns")
        ink.tex("=", 790, 430, 150, GREY, apart)
        ring(2, 1040, ICE, ease(now, at("d2", "two") - 0.3, 0.5), 170, "2")
        ink.tex(r"\times", 1260, 430, 130, GREY, ease(now, at("d2", "three") - 0.5, 0.5))
        ring(3, 1530, ROSE, ease(now, at("d2", "three") - 0.3, 0.5), 190, "3")

    def s_puzzle(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        P = DATA["puzzle"]
        s = max(0, t - 0.4) / 0.62
        b = at("d3", "underneath")
        burst = ease(now, b - 0.1, 1.3)
        n = int(min(s, (b - self.when("d3") + 0.2) / 0.62))
        k = ease(s - n, 0.05, 0.8) if s < n + 1 else 1.0
        num = ease(now, at("d3", "fortythree") - 0.2, 0.5) * (1 - ease(now, b - 0.2, 0.5))
        x = lerp(MID, 480, ease(now, at("d3", "fortythree") - 0.6, 0.9) * (1 - burst))
        if burst < 1:
            P.draw(ink, min(n, 38), k, t * 0.45, x, 460, 118, (1 - ease(burst, 0.45, 0.5)) * ease(t, 0, 0.4), 1.3 * burst)
        for i, g in enumerate(("43,252,003,", "274,489,856,000")):
            self.big(ink, g, 1300, 400 + 140 * i, 118, WHITE, num)
        if burst > 0:                                             # 12 twos, 7 threes and two big ones
            L = [(255 + 128 * i, 120, 46, "2", ICE) for i in range(12)] + [(576 + 128 * i, 285, 50, "3", AMB) for i in range(7)] + [(640, 650, 150, "20,160", ROSE), (1280, 640, 185, "239,500,800", VIO)]
            free = ease(now, S["d4"] - 0.2, 1.5)
            glow = ease(now, at("d4", "atoms") - 0.2, 0.6)
            for i, (X, Y, r, s, c) in enumerate(L):
                q = ease(burst, 0.25 + 0.02 * i, 0.55)
                if q <= 0:
                    continue
                X, Y = lerp(MID, X, q), lerp(460, Y, q)
                X += free * 10 * math.sin(now * 0.9 + i * 2.1)
                Y += free * 10 * math.sin(now * 1.1 + i * 1.3)
                ink.c.drawCircle(X, Y, r, fill(c, 0.16 * q))
                ink.path(skia.Path.Circle(X, Y, r), c, 4, q, 0.5 + 0.4 * glow)
                self.big(ink, s, X, Y, r * 0.95 if len(s) == 1 else r * (0.52 if len(s) < 8 else 0.36), WHITE, q)
                if glow > 0 and r > 100:
                    for j in range(3):
                        ink.c.save()
                        ink.c.translate(X, Y)
                        ink.c.rotate(60 * j + 12 * now)
                        ink.c.drawOval(skia.Rect.MakeLTRB(-r * 1.32, -r * 0.42, r * 1.32, r * 0.42), pen(c, 2.5, 0.6 * glow))
                        w = now * 2.4 + j * 2
                        ink.c.drawCircle(r * 1.32 * math.cos(w), r * 0.42 * math.sin(w), 9, fill(WHITE, glow))
                        ink.c.restore()

    def solid(self, ink, R, x, y, px, a, cubes=0.0, w=5, glow=0.4, col=WHITE):
        V, Ed, _, L, _ = M.dodecahedron()
        P = V @ R.T
        D.faces(ink, P, self.F12, x, y, px, ICE, 0.045 * a)
        for i in range(5):
            k = ease(cubes, i, 0.8)
            if k > 0:
                D.wire(ink, P, L[i], x, y, px, FIVE[i], w * 1.1, a * k, 0.5, back=0.5)
        D.wire(ink, P, Ed, x, y, px, col, w * (1 - 0.35 * min(1, cubes / 5)), a * (1 - 0.45 * min(1, cubes / 5)), glow)

    def s_dodeca(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        R, p, q, k, n = self.dod.at(now)
        a = ease(now, at("d5", "take") - 0.4, 0.8)
        cubes = max(0.0, (now - at("d6", "hide")) / 0.42) * (1 - ease(now, S["d7"] - 0.3, 0.8))
        side = ease(now, at("d6", "Each") - 0.8, 0.9) * (1 - ease(now, S["d7"] - 0.3, 0.9))
        if a < 1:                                                 # the tiny pieces first
            for i in range(19):
                ink.path(skia.Path.Circle(300 + 73 * i, 480 + 30 * math.sin(now + i), 26), ICE if i < 12 else AMB, 3.5, 1 - a)
                self.big(ink, "2" if i < 12 else "3", 300 + 73 * i, 480 + 30 * math.sin(now + i), 34, WHITE, 1 - a)
        whole = ease(now, at("d7", "atom") - 0.4, 0.5)
        crack = window(now, at("d7", "break") - 0.4, at("d7", "one") + 0.2)
        x = lerp(MID, 620, side)
        jolt = crack * 7
        x, y = x + jolt * math.sin(now * 71), 460 + jolt * math.sin(now * 83)
        self.solid(ink, R, x, y, 205, a, cubes, 6, 0.4 + 0.8 * whole, mix(WHITE, AMB, whole))
        self.big(ink, "60", 1500, 460, 230, AMB, window(now, at("d5", "sixty") - 0.2, S["d6"] - 0.2))
        self.swap(ink, FIVE, p, q, k, 1410, 460, 155, 46, ease(side, 0.7, 0.3))
        if crack > 0:
            V, Ed = M.dodecahedron()[:2]
            s, z = D.seen(V @ R.T, x, y, 205)
            for j, (i, e) in enumerate(Ed):
                f = (now * 3 + j * 0.37) % 1
                ink.line([s[i] + (s[e] - s[i]) * f * 0.8, s[i] + (s[e] - s[i]) * min(1, f * 0.8 + 0.25)], ROSE, 9, crack, 1.2)
        for w, X, Y in (("two", 330, 250), ("three", 1590, 330), ("five", 1540, 740)):    # they bounce off
            b = at("d7", w) - 0.2
            if now > b:
                s = now - b
                v = ease(s, 0, 0.9)
                f = lerp(1.0, 0.62, min(1, s / 0.55)) if s < 0.55 else lerp(0.62, 1.05, 1 - math.exp(-(s - 0.55) * 2.6))
                self.big(ink, {"two": "2", "three": "3", "five": "5"}[w], MID + (X - MID) * f, 460 + (Y - 460) * f, 170, ICE, v * (1 - ease(now, at("d7", "stays") + 0.3, 0.8)))
        if whole > 0:
            for j in range(3):
                for c, g in ((ink.c, 1), (ink.q, 0.6)):
                    c.save()
                    c.translate(MID, 460)
                    c.rotate(60 * j + 10 * now)
                    c.drawOval(skia.Rect.MakeLTRB(-470, -130, 470, 130), pen(AMB, 3.5, 0.7 * whole * g))
                    w = now * 2.2 + j * 2
                    c.drawCircle(470 * math.cos(w), 130 * math.sin(w), 14, fill(WHITE, whole * g))
                    c.restore()

    # ---- 5. written before a duel
    def s_formula(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        k = ease(now, S["e2"] - 0.6, 1.0)
        R = self.dod.at(self.S["e1"] - 5)[0] @ D.about((0, 1, 0), 0.3 * t)
        self.solid(ink, R, lerp(MID, 1735, k), lerp(460, 160, k), lerp(200, 52, k), 1, 0, lerp(6, 2.5, k), 0.7, AMB)
        rows = (("squared", "x^2", r"x=\frac{-b\pm\sqrt{b^2-4ac}}{2a}", 78, 0), ("cubed", "x^3", r"x=\sqrt[3]{-\frac{q}{2}+\sqrt{\frac{q^2}{4}+\frac{p^3}{27}}}+\sqrt[3]{-\frac{q}{2}-\sqrt{\frac{q^2}{4}+\frac{p^3}{27}}}", 64, 0),
                ("fourth", "x^4", r"x=\frac{1}{2}\left(\sqrt{2m}\pm\sqrt{-2p-2m\mp\frac{2q}{\sqrt{2m}}}\right)", 64, 0), ("fifth", "x^5", "", 0, 0))
        for i, (w, p, f, size, _) in enumerate(rows):
            b = at("e2", w) - 0.5
            y = (170, 395, 625, 835)[i]
            a = ease(now, b, 0.5)
            ink.tex(p, 250, y, 120, ROSE if i == 3 else AMB, a, glow=0.3)
            if f:
                ink.tex(f, 420, y, size, WHITE, a, ease(now, b, 1.6), align=0)
            else:
                ink.c.drawRoundRect(skia.Rect.MakeXYWH(420, y - 75, 900, 150), 18, 18, pen(ROSE, 4, a, (18, 14)))
                self.big(ink, "?", 870, y, 120, ROSE, a * (0.65 + 0.35 * math.sin(now * 4)), glow=0.7)

    def s_answers(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        R, p, q, k, n = self.five.at(now)
        a = ease(t, 0.2, 0.6)
        move = ease(now, S["e4"] - 0.3, 1.0)
        cx, cy, sc = lerp(MID, 1400, move), 460, lerp(1, 0.9, move)
        ink.arrow(cx - 420 * sc, cy, cx + 420 * sc, cy, GREY, 2.5, 0.6 * a, glow=0)
        ink.arrow(cx, cy + 400 * sc, cx, cy - 400 * sc, GREY, 2.5, 0.6 * a, glow=0)
        z = np.array([(1.17, 0), (0.18, 1.08), (-0.76, 0.35), (-0.76, -0.35), (0.18, -1.08)])    # the answers of x^5 - x - 1 = 0
        z = z * (290, -290) * sc + (cx, cy)
        for i in range(5):
            A, B = z[p[i]], z[q[i]]
            c = (A + B) / 2 + np.array([-(B - A)[1], (B - A)[0]]) * 0.35
            f = lambda s: (1 - s) ** 2 * A + 2 * s * (1 - s) * c + s * s * B
            if p[i] != q[i] and k < 1:
                ink.line([f(s) for s in np.linspace(max(0, k - 0.45), k, 14)], FIVE[i], 6, a * 0.8, 0.8)
            ink.dot(*f(k), 25, FIVE[i], a)
        ink.tex("x^5-x-1=0", cx - 290 * sc, 110, 76, WHITE, a * (1 - move) * ease(now, at("e3", "answers") - 1.0, 0.5))
        c = window(now, at("e3", "formula") - 0.3, S["e4"] - 0.2)
        for i, (s, col) in enumerate((("2", ICE), ("3", AMB), ("5", ROSE))):
            v = c * ease(now, at("e3", "prime") - 0.9 + 0.2 * i, 0.4)
            ink.path(skia.Path.Circle(1620, 260 + 200 * i, 70), col, 5, v)
            self.big(ink, s, 1620, 260 + 200 * i, 90, WHITE, v)
        w = window(now, at("e3", "shuffled") - 0.2, at("e3", "formula") - 0.2)
        self.big(ink, "a group", 420, 780, 100, AMB, w * ease(now, at("e3", "group") - 0.2, 0.4))
        if move > 0:
            self.solid(ink, R, 520, 440, 185, move, 5.8, 6)
            b = at("e4", "no") - 0.2
            v = ease(now, b, 0.4)
            if v > 0:
                ink.c.drawRoundRect(skia.Rect.MakeXYWH(560, 730, 800, 150), 18, 18, fill(BG, 0.85 * v))
                ink.c.drawRoundRect(skia.Rect.MakeXYWH(560, 730, 800, 150), 18, 18, pen(ROSE, 5, v))
                ink.tex(r"x^5:\ \mathrm{no\ formula}", MID, 805, 100, ROSE, v, glow=0.5)

    def s_letter(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        lit = ease(t, 0, 1.0) * (1 - ease(now, E["e5"] + 1.6, 0.5))
        fl = 1 + 0.05 * math.sin(now * 13) + 0.04 * math.sin(now * 7.3)
        dim = lerp(0.12, 1, lit)
        page = skia.Path.Polygon([skia.Point(330, 60), skia.Point(1210, 90), skia.Point(1180, 930), skia.Point(290, 905)], True)
        g = skia.GradientShader.MakeRadial(skia.Point(1420, 420), 1250 * fl, [skia.Color(232, 178, 104), skia.Color(120, 78, 42), skia.Color(30, 20, 18)], [0, 0.45, 1])
        ink.c.drawPath(page, skia.Paint(Shader=g, AntiAlias=True, Alphaf=dim))
        ink.c.save()
        ink.c.rotate(1.6, 330, 60)
        ink.text("29 May 1832", 1150, 150, 62, 0x1C100A, dim, 1)
        n = (now - S["e5"] - 0.3) / (E["e5"] - S["e5"] + 1.2) * 13
        for j in range(13):                                       # handwriting: loops with gaps between the words
            if n <= j:
                break
            rng = np.random.default_rng(40 + j)
            x = np.linspace(0, 1, 420)
            x = x[x < min(1, n - j)]
            wide = 700 if j in (0, 12) else 790
            w = 0.5 + 0.5 * np.sin(x * 95 + rng.uniform(0, 6)) * np.sin(x * 31 + j)
            y = 11 * np.sin(x * wide / 3.4 + 2 * np.sin(x * 40)) * (0.45 + 0.8 * w) - 9 * (np.sin(x * 57 + j) > 0.86)
            X = 365 + x * wide + 5 * np.cos(x * wide / 3.4)
            gaps = np.cumsum(rng.uniform(0.05, 0.14, 14))
            keep = np.abs(x[:, None] - gaps[None]).min(1) > 0.009
            for s in np.split(np.arange(len(x)), np.flatnonzero(np.diff(keep.astype(int))) + 1):
                if len(s) > 2 and keep[s[0]]:
                    ink.line(np.stack([X[s], 240 + 52 * j + y[s]], -1), 0x22120A, 3.2, dim, 0)
        ink.c.restore()
        ink.c.drawRoundRect(skia.Rect.MakeXYWH(1400, 520, 110, 400), 14, 14, skia.Paint(AntiAlias=True, Alphaf=dim, Shader=skia.GradientShader.MakeLinear([skia.Point(0, 520), skia.Point(0, 920)], [skia.Color(255, 226, 176), skia.Color(110, 74, 48)])))
        ink.line([(1455, 522), (1455, 488)], 0x2A1A12, 6, max(dim, 0.5), 0)
        if lit > 0.01:
            h, s = 150 * fl, 8 * math.sin(now * 5)
            for q, col in ((1.0, 0xFF9A3C), (0.66, 0xFFD27A), (0.36, 0xFFF6DC)):
                p = skia.PathBuilder()
                p.moveTo(1455 + s, 500 - h * q)
                p.cubicTo(1455 + 62 * q, 500 - h * 0.35 * q, 1455 + 44 * q, 504, 1455, 504)
                p.cubicTo(1455 - 44 * q, 504, 1455 - 62 * q, 500 - h * 0.35 * q, 1455 + s, 500 - h * q)
                p = p.detach()
                ink.c.drawPath(p, fill(col, lit))
                ink.q.drawPath(p, fill(col, lit))
            ink.q.drawCircle(1455, 430, 230 * fl, fill(0xFF9A3C, 0.22 * lit))
        else:                                                     # smoke
            s = now - E["e5"] - 2.1
            y = np.linspace(0, min(420, 170 * s), 60)
            ink.line(np.stack([1455 + (6 + y * 0.10) * np.sin(y / 38 - now * 2.4), 485 - y], -1), GREY, 9, 0.35 * (1 - ease(s, 1.2, 1.6)), 0.3)

    def s_list(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        a = ease(t, 0, 0.5) * (1 - ease(now, at("e6", "gave") - 0.2, 0.6))
        k = ease(now, S["e6"] + 0.5, 2.2)
        self.big(ink, "%d" % round(lerp(1832, 1846, k)), MID, 420, 330, WHITE, a)
        ink.line([(460, 700), (460 + 1000 * k, 700)], AMB, 6, a, 0.9)
        for i in range(15):
            ink.line([(460 + 1000 * i / 14, 680), (460 + 1000 * i / 14, 720)], AMB, 4, a * ease(k * 14, i - 0.5, 0.5), 0.6)
        b = at("e6", "gave") + 0.1
        rows = [[0, 17], [0, 1] + list(range(12, 18)), [0, 1] + list(range(12, 18))] + [list(range(18))] * 4
        for j, r in enumerate(rows):
            for i in r:
                q = ease(now, b + 0.05 * i + 0.13 * j, 0.5)
                R = skia.Rect.MakeXYWH(150 + 91 * i, 130 + 100 * j, 80, 88)
                ink.c.drawRoundRect(R, 8, 8, pen(ICE, 3, 0.85 * q))
                ink.q.drawRoundRect(R, 8, 8, pen(ICE, 6, 0.4 * q * (1 + 0.6 * math.sin(now * 3 - i * 0.5 - j * 0.4))))
        self.big(ink, "?", 1005, 215, 150, AMB, ease(now, at("e6", "can") - 0.2, 0.5), glow=0.7)

    # ---- 6. the complete list
    def s_pages(self, ink, u, t):
        now, at = self.now, self.at
        for i, (b, dx, tilt) in enumerate(self.pages):
            s = now - b
            if s < 0:
                continue
            Y = 890 - 4.4 * i
            fall = max(0.0, 1 - s / 0.55)
            y, x = Y - 900 * fall ** 1.6, MID + dx * 0.5 + 160 * fall * math.sin(i * 2.4 + s * 5)
            w, d = 250, 74
            c, q = math.cos(tilt + fall * math.sin(i)), math.sin(tilt + fall * math.sin(i))
            p = np.array([(-w, 0), (0, -d), (w, 0), (0, d)]) @ np.array([[c, q * 0.4], [-q * 0.4, c]]) + (x, y)
            ink.c.drawPath(poly(p, True), fill(mix(0x9FB4D8, WHITE, 0.3 + 0.7 * ((i * 7) % 5) / 4)))
            ink.c.drawPath(poly(p, True), pen(BG, 1.6, 0.8))
            if i == len(self.pages) - 1 or now < self.pages[i + 1][0] + 0.3:
                ink.q.drawPath(poly(p, True), fill(ICE, 0.35))
        self.big(ink, "about 100", 380, 380, 110, AMB, ease(now, at("f1", "hundred") - 0.3, 0.5))
        ink.text("authors", 380, 500, 80, WHITE, ease(now, at("f1", "authors") - 0.3, 0.5))
        self.big(ink, "10,000s", 1560, 380, 110, AMB, ease(now, at("f1", "tens") - 0.2, 0.5))
        ink.text("of pages", 1560, 500, 80, WHITE, ease(now, at("f1", "pages") - 0.3, 0.5))

    def atom(self, ink, i, x, y, a, lit=1.0, scale=1.0, name=True, col=None):
        n, q = SPORADIC[i]
        r = dots_size(q) * scale
        c = col or (AMB if n in FIRST else mix(ICE, ROSE, min(1, math.log10(q) / 34)))
        ink.dot(x, y, r, mix(0x33415F, c, lit), a, 0.15 + 0.7 * lit)
        if name:
            ink.tex(rm(n), x, y + 62 * scale, 44 * scale, WHITE, a * (0.35 + 0.65 * lit))

    def s_atoms(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        dim = ease(now, S["f4"] - 0.2, 0.8) * (1 - ease(now, E["f5"], 1.0))
        fin = ease(now, E["f5"] + 0.6, 5.5)
        ink.c.save()
        ink.q.save()
        for c in (ink.c, ink.q):                                  # a slow drift over the finished table
            c.translate(MID, 480)
            c.scale(1 + 0.10 * fin, 1 + 0.10 * fin)
            c.translate(-MID - 70 * fin, -480)
        left = lerp(400, 0, ease(now, S["f3"] - 0.3, 1.0))
        for i in range(18):
            k = ease(now, S["f2"] + 0.2 + 0.09 * i, 0.5)
            up = (now - S["f2"] - 0.2 - 0.09 * i) * 260
            x, c = left + 95 + 57 * i, EIGHT[1 + i % 7]
            for j in range(20):
                y = 930 - 50 * j + (now * 34) % 50
                if 930 - y < up and y < 945:
                    v = min(1, (y + 40) / 260) * min(1, (950 - y) / 50)
                    R = skia.Rect.MakeXYWH(x - 21, y - 40, 42, 38)
                    ink.c.drawRoundRect(R, 7, 7, fill(c, 0.75 * k * v * (1 - 0.75 * dim)))
                    ink.q.drawRoundRect(R, 7, 7, fill(c, 0.22 * k * v * (1 - 0.75 * dim)))
        b = at("f3", "exactly") - 0.6
        for i in range(26):
            k = ease(now, b + 0.055 * i, 0.4)
            x, y = 1235 + 118 * (i % 6), 130 + 165 * (i // 6)
            if i >= 24:
                x = 1400 + 280 * (i - 24)
            first = SPORADIC[i][0] in FIRST
            lit = 1 - ease(now, S["f4"] - 0.2, 0.6)
            if first:
                lit = max(lit, ease(now, at("f4", "five") - 0.3 + 0.12 * i / 3, 0.4))
            else:
                lit = max(lit, ease(now, S["f5"] + 0.3 + 4.2 * list(self.rest).index(i) / 21, 0.3))
            self.atom(ink, i, x, y, k, lit)
        ink.c.restore()
        ink.q.restore()
        k = window(now, at("f4", "Then") - 0.3, E["f5"] + 0.6)
        if k > 0:                                                 # the long dark stretch
            p = ease(now, at("f4", "Then"), E["f4"] - at("f4", "Then") + 0.3)
            ink.c.drawRoundRect(skia.Rect.MakeXYWH(70, 395, 1060, 190), 20, 20, fill(BG, 0.92 * k))
            ink.line([(150, 460), (1050, 460)], GREY, 4, 0.6 * k, 0)
            ink.line([(150, 460), (150 + 900 * p, 460)], AMB, 6, k, 0.7)
            ink.dot(150 + 900 * p, 460, 14, WHITE, k)
            ink.text("1861", 150, 530, 56, WHITE, k)
            ink.text("1965", 1050, 530, 56, WHITE, k * ease(p, 0.85, 0.15))

    # ---- 7. twenty-four dimensions
    def s_balls(self, ink, u, t):
        now, at = self.now, self.at
        flip = ease(now, at("g1", "ball") - 0.5, 0.7)
        a = (1 - flip) * ease(now, at("g1", "Around") - 0.6, 0.6)
        r = 118
        if now < at("g1", "Around") + 0.2:                        # a heap of balls first
            k = (1 - ease(now, at("g1", "Around") - 0.6, 0.6)) * ease(t, 0, 0.5)
            n = 0
            for lay in range(4):
                for i in range(4 - lay):
                    for j in range(4 - lay - i):
                        q = ease(now, self.S["g1"] + 0.2 + 0.09 * n, 0.45)
                        n += 1
                        D.ball(ink, MID + (i - (3 - lay) / 2 + j * 0.5) * 172, 700 - lay * 135 - 30 * (3 - lay - i - j) - 500 * (1 - q), 86, EIGHT[1 + lay], k * q)
        if a > 0:
            for i in range(6):
                k = ease(now, at("g1", "fit") - 0.2 + 0.16 * i, 0.6)
                w = PI / 3 * i + 0.12 * now
                d = lerp(900, 2 * r, k)
                x, y = MID + d * math.cos(w), 460 + d * math.sin(w)
                ink.c.drawCircle(x, y, r - 2, fill(ICE, 0.22 * a * k))
                ink.path(skia.Path.Circle(x, y, r - 4), ICE, 6, a * k)
                self.big(ink, str(i + 1), x, y, 90, WHITE, a * k)
            ink.c.drawCircle(MID, 460, r - 2, fill(AMB, 0.3 * a))
            ink.path(skia.Path.Circle(MID, 460, r - 4), AMB, 7, a)
        if flip > 0:
            V = D.VIEWM @ D.about((0, 1, 0), 0.35 * t)
            P = np.concatenate([[(0, 0, 0)], D.twelve()])
            for i in range(1, 13):
                P[i] *= lerp(4.0, 1, ease(now, at("g1", "fit", 1) - 0.5 + 0.09 * i, 0.6))
            S, z = D.seen(P, MID, 460, 112, 13, V)
            for i in np.argsort(z):
                D.ball(ink, *S[i], 112 * 13 / (13 - z[i]), AMB if i == 0 else ICE, flip * (1 if i == 0 else ease(now, at("g1", "fit", 1) - 0.5 + 0.09 * i, 0.4)))
            self.big(ink, "12", 1560, 460, 230, WHITE, ease(now, at("g1", "twelve") - 0.1, 0.4))

    def s_address(self, ink, u, t):
        S, now, at = self.S, self.now, self.at
        digits = "3 1 4 1 5 9 2 6 5 3 5 8 9 7 9 3 2 3 8 4 6 2 6 4".split()
        two, three = ease(now, at("g2", "Two") - 0.4, 0.5), ease(now, at("g2", "three", 1) - 0.4, 0.8)
        a = 1 - two
        n = 1 + int(23 * min(1, max(0, (now - S["g2"] - 0.5) / (at("g2", "Two") - S["g2"] - 1.4))))
        if a > 0:
            size = 200 if n < 5 else lerp(200, 92, ease(n, 4, 8))
            rows = [digits[:n]] if n <= 12 else [digits[:12], digits[12:n]]
            for j, r in enumerate(rows):
                s = ("(" if j == 0 else "") + ", ".join(r) + ("," if j == 0 and len(rows) > 1 else ")")
                self.big(ink, s, MID, 420 + 140 * (j - (len(rows) - 1) / 2), size, WHITE, a)
            self.big(ink, "%d number%s" % (n, "" if n == 1 else "s"), MID, 720, 80, AMB, a)
        if two > 0:
            # a map that folds down into the floor of a room
            tilt = lerp(PI / 2, 0.42, three)
            V = D.about((1, 0, 0), tilt) @ D.about((0, 1, 0), lerp(0, -0.55, three) + 0.08 * (now - S["g2"] - 5) * three)
            f = lambda p: D.seen(np.array(p, float) - (2, 0.9 * three, 2), 1240, 460, 135, 14, V)[0]
            for i in range(5):
                ink.line(f([(i, 0, 0), (i, 0, 4)]), ICE, 3, 0.6 * two, 0.2)
                ink.line(f([(0, 0, i), (4, 0, i)]), ICE, 3, 0.6 * two, 0.2)
            z = 2.6 * three
            foot, top = f([(3, 0, 3), (3, z, 3)])
            for p in ((0, 0), (4, 0), (0, 4), (4, 4)):
                ink.line(f([(p[0], 0, p[1]), (p[0], 3.4 * three, p[1])]), ICE, 3, 0.6 * three, 0.2)
            ink.line(f([(0, 3.4, 0), (4, 3.4, 0), (4, 3.4, 4), (0, 3.4, 4)]), ICE, 3, 0.6 * three, 0.2, close=True)
            ink.line([foot, top], ROSE, 6, three)
            ink.line(f([(0, 0, 3), (3, 0, 3), (3, 0, 4)]), AMB, 6, two)
            ink.dot(*top, 20, WHITE, two)
            self.big(ink, "(3, 1)", 480, 460, 170, AMB, two * (1 - three))
            self.big(ink, "(3, 1, 4)", 480, 460, 170, AMB, three)

    def s_shadow(self, ink, u, t):
        S, E, now = self.S, self.E, self.now
        k = ease(now, E["g3"] - 0.1, 0.8)
        if k < 1:
            R = np.eye(4)
            for (i, j), w in (((0, 3), 0.75 * t), ((1, 2), 0.4 * t)):
                Q = np.eye(4)
                Q[i, i] = Q[j, j] = math.cos(w)
                Q[i, j], Q[j, i] = -math.sin(w), math.sin(w)
                R = Q @ R
            P = D.TESS @ R.T
            p = P[:, :3] * (3.4 / (3.4 - P[:, 3:]))
            D.faces(ink, p, [], MID, 450, 150, ICE, 0)
            D.wire(ink, p, D.TESS_E, MID, 450, 165, ICE, 6, (1 - k) * ease(t, 0, 0.5), 0.7, dist=9)
            s, z = D.seen(p, MID, 450, 165, 9)
            for q in s:
                ink.dot(*q, 11, WHITE, 1 - k)
            ink.text("4 dimensions", MID, 900, 64, GREY, (1 - k) * ease(t, 0.4, 0.5))
        if k > 0:
            s = now - E["g3"]
            a8, a7 = DATA["e8"]
            m = 0.5 - 0.5 * math.cos(2 * PI * min(1, max(0, (s - 3.0) / 4.4)))    # out of the ringed view and back
            P = a8 * math.cos(m * 0.6) + a7 * math.sin(m * 0.6)
            w = 0.13 * s
            P = P @ np.array([[math.cos(w), math.sin(w)], [-math.sin(w), math.cos(w)]]) * 178 + (MID, 470)
            r = np.linalg.norm(a8, axis=1)
            draw = ease(s, 0.2, 2.2)
            paths = {}
            for i, (p, q) in enumerate(DATA["e8e"]):
                if (i * 7919) % 6720 < 6720 * draw:
                    b = int(min(4, (r[p] + r[q]) / 2 / 2.3 * 5))
                    pb = paths.setdefault(b, skia.PathBuilder())
                    pb.moveTo(*map(float, P[p]))
                    pb.lineTo(*map(float, P[q]))
            for b, pb in paths.items():
                c = (WHITE, AMB, ROSE, VIO, ICE)[b]
                p = pb.detach()
                ink.c.drawPath(p, pen(c, 1.1, 0.17 * k))
                ink.q.drawPath(p, pen(c, 4, 0.02 * k))
            for i, q in enumerate(P):
                ink.dot(*q, 7, (WHITE, AMB, ROSE, VIO, ICE)[int(min(4, r[i] / 2.3 * 5))], k * ease(s, 0.004 * i, 0.4), 0.7)
            ink.text("8 dimensions", 250, 830, 60, GREY, k)
            self.big(ink, "240 points", 250, 910, 60, WHITE, k)

    def leech(self, ink, x, y, k, a, n=196560, turn=0.0, stage=0.0, size=1.7, gain=0.13):
        """The shadow, k times its usual size. stage 0, 1, 2: three views with 12-fold symmetry, and everything between."""
        i = min(1, int(stage))
        w = (stage - i) * PI / 2
        P = DATA["leech"][i][:n] * math.cos(w) + DATA["leech"][i + 1][:n] * math.sin(w)
        r = np.linalg.norm(P, axis=1) * DATA["leechpx"] / 440
        c, s = math.cos(turn), math.sin(turn)
        P = (P @ np.array([[c, s], [-s, c]], np.float32)) * (DATA["leechpx"] * k) + np.array([x, y], np.float32)
        D.cloud(ink, P, D.ramp(np.clip(r * 1.25, 0, 1), (WHITE, AMB, ROSE, VIO, ICE)), gain, a, 0.5, None, size)

    def s_leech(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        e = E["g4"]
        ink.text("24 dimensions", 250, 830, 60, GREY, ease(t, 0.3, 0.5))
        b = S["g4"] + 0.1
        g = min(1, max(0, (now - b) / (at("g4", "others") - b)))
        n = round(math.exp(lerp(math.log(24), math.log(196560), ease(g, 0, 1)))) if g > 0 else 0
        stage = ease(now, e + 1.0, 4.4) + ease(now, e + 6.6, 4.4)
        if n:
            few = 1 - ease(n, 2000, 90000)
            self.leech(ink, MID, 480, 1 + 0.05 * ease(now, e, 11), 1, n, 0.05 * t, stage, 1.7 + 1.6 * few, 0.13 + 0.45 * few)
        self.big(ink, "{:,}".format(n), 250, 910, 64, WHITE, ease(now, b, 0.5))

    def s_calendar(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        wed, sat, hit = ease(now, at("g5", "Wednesday") - 0.2, 0.5), ease(now, at("g5", "Saturdays") - 0.2, 0.5), at("g5", "one") - 0.2
        done = ease(now, hit + 0.5, 1.0)
        for d, name in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")):
            y = 130 + 110 * d
            on = wed if d == 2 else sat if d == 5 else 0
            ink.text(name, 170, y, 52, mix(GREY, AMB if d == 5 else ICE, on), ease(t, 0, 0.5), 1)
            for w in range(16):
                k = ease(t, 0.02 * w + 0.03 * d, 0.4)
                x = 250 + 100 * w
                one = d == 5 and w == 0
                f = on * (1 if one else 1 - 0.8 * done)
                R = skia.Rect.MakeXYWH(x - 42, y - 44, 84, 88)
                ink.c.drawRoundRect(R, 10, 10, fill(AMB if d == 5 else ICE, 0.35 * f * k))
                ink.c.drawRoundRect(R, 10, 10, pen(mix(0x3A4867, AMB if d == 5 else ICE, f), 3, k))
                if f:
                    ink.q.drawRoundRect(R, 10, 10, fill(AMB if d == 5 else ICE, 0.25 * f * k))
        k = ease(now, hit, 0.25)
        x, y = 250, 680
        ink.line([(x - 40, y - 42), (x - 40 + 80 * k, y - 42 + 84 * k)], ROSE, 13, k, 1.2)
        k = ease(now, hit + 0.22, 0.25)
        ink.line([(x + 40, y - 42), (x + 40 - 80 * k, y - 42 + 84 * k)], ROSE, 13, k, 1.2)

    def s_conway(self, ink, u, t):
        now, at = self.now, self.at
        self.leech(ink, MID, 400, 0.9, 0.35, turn=0.05 * t, stage=0.0)
        s = "{:,}".format(M.CONWAY)
        k = ease(now, self.S["g6"] + 0.1, 1.6)
        ink.c.drawRect(skia.Rect.MakeXYWH(0, 300, W, 200), fill(BG, 0.45 * k))
        self.big(ink, s[:int(len(s) * k)], 960 - serif(150).measureText(s) / 2, 400, 150, WHITE, 1, 0)
        b = at("g6", "inside") - 0.3
        for i in range(26):
            q = ease(now, b + 0.02 * i, 0.4)
            hot = SPORADIC[i][0] == "Co_1"
            lit = ease(now, at("g6", "one") - 0.1, 0.5)
            self.atom(ink, i, 135 + 66 * i, 790, q, (1.0 if hot else 0.0) * lit, 1.0 + (0.7 * lit if hot else 0), hot and lit > 0, AMB if hot else None)

    # ---- 8. the biggest one
    def s_far(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        far = ease(now, at("h1", "signs") - 0.6, 3.0)
        self.monster(ink, MID, 470, lerp(560, 640, ease(t, 0, 12)), 0.55 * far * (1 - 0.35 * ease(now, S["h2"], 1)), 0.30, tint=0x3A5C9C, glow=0.6, size=1.3)
        num = ease(now, at("h2", "work") - 0.3, 0.5)
        for i in range(25):
            x, y = 330 + 158 * (i % 9) + (79 * (i // 9 % 2)), 290 + 180 * (i // 9)
            self.atom(ink, i, x, y + 8 * math.sin(now + i), ease(t, 0.02 * i, 0.5) * (1 - num), 1, 1.0, False)
        self.number(ink, MID, 450, 118, num, max(0.0, (now - at("h2", "work")) / (E["h2"] - at("h2", "work") + 0.5)) * 0.6)

    def s_size(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        up = ease(now, at("h3", "Give") - 0.4, 0.9)
        whole = ease(now, S["h4"] - 0.3, 0.9)
        b = at("h3", "atom") - 0.4
        a = ease(now, b, 0.6) * (1 - whole)
        if a > 0:
            z = ease(now, at("h3", "six") - 1.2, 5.2)
            pitch = math.exp(lerp(math.log(900), math.log(13.2), z))
            nx, ny = 135, 45                                      # 135 x 45 = 6,075
            img = D.globe_image(250, round(2.2 + 0.1 * (now - b), 2) if z < 0.35 else 2.6)
            r = pitch * 0.42 if pitch < 640 else 270
            path = skia.PathBuilder()
            flat = 1 - ease(r, 6, 9)                                  # tiny ones are plain dots
            small = r < 15
            for j in range(ny):
                y = 630 + (j - 22) * pitch
                if not -r < y < H + r:
                    continue
                for i in range(nx):
                    x = MID + (i - 67) * pitch
                    if -r < x < W + r:
                        if small:
                            path.addCircle(x, y, r)
                        if flat < 1:
                            ink.c.drawImageRect(img, skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(Alphaf=a))
            if small:
                p = path.detach()
                ink.c.drawPath(p, fill(0x3F74B8, a * flat))
                ink.q.drawPath(p, fill(0x3C78C8, 0.4 * a * flat))
            shade = skia.GradientShader.MakeLinear([skia.Point(0, 935), skia.Point(0, 975)], [skia.Color(7, 11, 20, 0), skia.Color(7, 11, 20, 255)])
            ink.c.drawRect(skia.Rect.MakeXYWH(0, 935, W, 145), skia.Paint(Shader=shade, Alphaf=a))
            ink.q.drawRect(skia.Rect.MakeXYWH(0, 950, W, 130), fill(0, a))
            c = ease(now, E["h3"] - 0.4, 0.6) * a
            if c > 0:
                ink.c.drawRoundRect(skia.Rect.MakeXYWH(560, 545, 800, 170), 24, 24, fill(BG, 0.88 * c))
                self.big(ink, "about 6,000 Earths", MID, 630, 86, AMB, c)
        if up > 0 and a > 0:
            ink.c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 330), fill(BG, 0.86 * up * a))
            ink.q.drawRect(skia.Rect.MakeXYWH(0, 0, W, 330), fill(0, 0.86 * up * a))
        jolt = 6 * window(now, at("h4", "broken") - 0.3, at("h4", "broken") + 0.5, 0.3)
        self.number(ink, MID + jolt * math.sin(now * 70), lerp(lerp(450, 165, up), 450, whole), lerp(lerp(118, 76, up), 118, whole), 1,
                    0.6 + 0.4 * ease(now, S["h3"] - 0.2, 2.2), col=mix(WHITE, AMB, whole), glow=0.3 + 0.6 * whole)
        if whole > 0:
            k = ease(now, at("h4", "atom") - 0.2, 0.6)
            for j in range(3):
                for c, g in ((ink.c, 1), (ink.q, 0.6)):
                    c.save()
                    c.translate(MID, 450)
                    c.rotate((-14, 0, 14)[j])
                    c.drawOval(skia.Rect.MakeLTRB(-930, -300, 930, 300), pen(AMB, 3, 0.4 * k * g))
                    w = now * 1.5 + j * 2
                    c.drawCircle(930 * math.cos(w), 300 * math.sin(w), 14, fill(WHITE, k * g))
                    c.restore()

    def s_dims(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        keys = [(0, 2), (at("h5", "smallest") - 0.4, 2), (at("h5", "smallest") + 0.5, 3), (at("h5", "Monster") - 0.4, 3), (at("h5", "Monster") + 0.8, 24), (at("h5", "one") - 0.6, 24), (E["h5"] + 5.0, N), (1e9, N)]
        for (a, p), (b, q) in zip(keys, keys[1:]):
            if a <= now < b:
                k = min(1, (now - a) / (b - a))
                f = math.exp(lerp(math.log(p), math.log(q), k * k * (3 - 2 * k)))
        n = int(round(f))
        sq = ease(now, at("h5", "square") - 0.4, 0.5) * (1 - ease(now, at("h5", "smallest") - 0.4, 0.5))
        self.square(ink, np.eye(2), 560, 430, 170, sq)
        dots = ease(now, at("h5", "two") - 0.3, 0.5)
        lock = ease(now, at("h6", "built") - 0.6, 3.0)
        r = math.sqrt(f)
        sp = 400 / (r + 0.35)
        x0 = lerp(MID, 1330, sq) if now < at("h5", "smallest") else MID
        many = ease(n, 700, 800)
        if many < 1:
            P = DATA["sun"][:n + 1] * min(sp, 190) + (x0, lerp(460, 470, ease(n, 24, 600)))
            for i, q in enumerate(P[:n]):
                ink.dot(*q, max(2.4, min(20, sp * 0.33)), mix(AMB, ICE, i / max(1, n)) if n > 3 else (AMB, ICE, ROSE)[i], dots * (1 - many), 0.6)
        if many > 0:
            P, w = DATA["sun"][:n] * sp, 0.02 * (now - E["h5"])
            c, s = math.cos(w), math.sin(w)
            P = P @ np.array([[c, s], [-s, c]], np.float32)
            col = DATA["moncol"][(np.arange(n) * ((N - 1) / max(1, n - 1))).astype(int)]
            if lock > 0:
                Q, z = D.seen(DATA["mon"], 0, 0, 415, 4, (D.about((1, 0, 0), 0.42) @ D.about((0, 1, 0), now * 0.16)).astype(np.float32))
                P = P + (Q - P) * lock
            size = max(0.0, min(3.2, sp * 0.30))
            soft = ease(size, 0.55, 0.6)
            D.cloud(ink, P + (MID, 470), col, lerp(max(1.1, 1.3 * sp * sp), 1.0, lock), 1 - soft, 0.5)
            D.cloud(ink, P + (MID, 470), col, 1.6, soft * many, 0.5, None, max(size, 0.5))
        self.big(ink, "{:,}".format(n), 260, 850, 90, WHITE, dots * (1 - sq))
        ink.text("dimensions", 260, 925, 54, GREY, dots * (1 - sq))
        self.big(ink, "2", 1330, 700, 130, WHITE, sq * dots)

    def s_bits(self, ink, u, t):
        now, S, E, at = self.now, self.S, self.E, self.at
        z = ease(now, S["h7"] + 0.9, 4.4)
        cells = math.exp(lerp(math.log(196882 / 820), math.log(1 / 46), z))
        out = np.zeros((820, 820, 4), np.uint8)
        bits(out, cells)
        m = skia.Image.fromarray(out, colorType=skia.kRGBA_8888_ColorType)
        a = ease(t, 0, 0.6)
        ink.c.drawImage(m, 170, 60, skia.SamplingOptions(), skia.Paint(Alphaf=a))
        ink.path(skia.Path.Rect(skia.Rect.MakeXYWH(170, 60, 820, 820)), ICE, 4, a, 0.6)
        self.big(ink, "one move", 1450, 270, 110, WHITE, a)
        ink.tex(r"196{,}882\times 196{,}882", 1450, 450, 96, ICE, ease(now, at("h7", "single") - 0.2, 0.5))
        self.big(ink, "over 4 GB", 1450, 640, 130, AMB, ease(now, at("h7", "four") - 0.2, 0.5))

    def s_family(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        fam = [i for i, (n, _) in enumerate(SPORADIC) if n not in PARIAHS and n != "M"]
        par = [i for i, (n, _) in enumerate(SPORADIC) if n in PARIAHS]
        out = ease(now, at("h8", "six") - 0.3, 0.6)
        self.monster(ink, MID, 460, 175, ease(t, 0, 0.8), 0.8)
        pos = []
        for j, i in enumerate(fam):
            w = 2 * PI * j / 19 + 0.05 * t
            f = 1.0 if j % 2 else 0.70
            k = ease(now, S["h8"] + 0.2 + 0.11 * j, 0.8)
            pos.append((MID + 640 * f * math.cos(w) * lerp(1.7, 1, k), 430 + 345 * f * math.sin(w) * lerp(1.7, 1, k), k, i, w))
        order = sorted(pos, key=lambda p: p[4] % (2 * PI))
        web = ease(now, at("h8", "happy") - 1.0, 1.0)
        for p, q in zip(order, order[1:] + order[:1]):
            ink.line([p[:2], q[:2]], AMB, 2, 0.45 * web * (1 - 0.5 * out), 0.3)
        for x, y, k, i, _ in pos:
            d = math.hypot(x - MID, y - 460)
            ink.line([(x, y), (MID + (x - MID) * 165 / d, 460 + (y - 460) * 165 / d)], AMB, 2.5, 0.5 * k * (1 - 0.4 * out), 0.4)
        for x, y, k, i, _ in pos:
            self.atom(ink, i, x, y, k, 1 - 0.35 * out, 0.95)
        self.big(ink, "the happy family", MID, 905, 70, AMB, window(now, at("h8", "happy") - 0.3, at("h8", "six") - 0.1))
        for j, i in enumerate(par):
            x, y = (110, 1810)[j % 2] + 14 * math.sin(now * 0.7 + j), (150, 440, 730)[j // 2] + 18 * math.sin(now * 0.9 + 2 * j)
            self.atom(ink, i, x, y, out, 1, 1.25, True, ROSE)
        self.big(ink, "the pariahs", MID, 905, 70, ROSE, ease(now, at("h8", "pariahs") - 0.4, 0.5))

    # ---- 9. moonshine
    def s_numbers(self, ink, u, t):
        now, at, S = self.now, self.at, self.S
        hot = ease(now, at("i1", "noticed") - 0.2, 0.8)
        f = serif(84)
        ws = ["1", "744", "196,884", "21,493,760", "864,299,970", "..."]
        x = MID - (sum(f.measureText(w) for w in ws) + 5 * 66) / 2
        for i, w in enumerate(ws):
            k = ease(now, S["i1"] + 0.3 + 0.55 * i, 0.6)
            self.big(ink, w, x, 460, 84, mix(WHITE, AMB, hot) if i == 2 else WHITE, k * (1 if i == 2 else 1 - 0.6 * hot), 0, 0.2 + (0.9 * hot if i == 2 else 0))
            if i == 2:
                ink.line([(x, 540), (x + f.measureText(w) * hot, 540)], AMB, 5, hot, 0.9)
            x += f.measureText(w) + 66

    def s_disc(self, ink, u, t):
        S, E, now = self.S, self.E, self.now
        z = ease(now, E["i2"] - 0.3, 8.6)
        half = math.exp(lerp(math.log(1.05), math.log(0.007), z))
        w = 2 * PI * 0.618034 * 0.5
        d = (1 - 0.30 * half) * ease(z, 0, 0.35)
        D.disc(ink, (0, 0, W, 960), (d * math.cos(w), d * math.sin(w)), half, (0, 0), 0.0, ease(t, 0, 1.0), sub=2)
        shade = skia.GradientShader.MakeLinear([skia.Point(0, 860), skia.Point(0, 960)], [skia.Color(7, 11, 20, 0), skia.Color(7, 11, 20, 255)])
        ink.c.drawRect(skia.Rect.MakeXYWH(0, 860, W, 101), skia.Paint(Shader=shade))

    def s_plus(self, ink, u, t):
        now, at, S, E = self.now, self.at, self.S, self.E
        up = ease(now, S["i4"] - 0.2, 0.9)
        y = lerp(450, 260, up)
        self.big(ink, "196,884", lerp(MID, 530, ease(now, at("i3", "Monster's") - 0.6, 0.8)), y, lerp(260, 170, ease(now, at("i3", "Monster's") - 0.6, 0.8)), WHITE, ease(now, at("i3", "one") - 0.3, 0.5))
        k = ease(now, at("i3", "Monster's") - 0.1, 0.5)
        ink.tex("=", 900, y, 130, GREY, k)
        self.big(ink, "196,883", 1270, y, 170, AMB, k)
        self.big(ink, "+ 1", 1720, y, 170, ICE, ease(now, at("i3", "plus") - 0.1, 0.4))
        a = ease(now, at("i4", "next") - 0.3, 0.5)
        x, f = 90, serif(98)
        for i, (w, c) in enumerate((("21,493,760", WHITE), ("=", GREY), ("21,296,876", AMB), ("+", GREY), ("196,883", AMB), ("+", GREY), ("1", ICE))):
            self.big(ink, w, x, 620, 98, c, a if i == 0 else ease(now, at("i4", "built") - 0.3 + 0.2 * i, 0.4), 0)
            x += f.measureText(w) + 34

    def s_bridge(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        alone = ease(now, S["i7"] + 1.2, 2.6)
        q = ease(now, at("i6", "did") - 0.4, 1.2) * (1 - ease(now, S["i7"] + 1.6, 1.6))
        one = ease(now, at("i8", "died", 0) - 1.2, E["i8"] - at("i8", "died", 0) + 1.4)
        x = lerp(470, MID, alone)
        a = ease(t, 0, 0.8)
        n = N if one <= 0 else max(1, int(math.exp(lerp(math.log(N), 0, one))))
        spin = 0.16 * now
        if one <= 0:
            self.monster(ink, x, 460, lerp(330, 415, alone), a, 1.0, spin=spin)
        elif n > 3:
            self.few(ink, n, x, spin, one)
        ink.dot(x, 460, 11, AMB, ease(one, 0.55, 0.4))
        d = ease(now, at("i5", "Norton") - 0.4, 1.2) * (1 - alone)
        if d > 0:
            D.disc(ink, (1090, 100, 720, 720), (0, 0), 1.02, (0.42 * math.sin(0.35 * t), 0.30 * math.cos(0.27 * t) - 0.3), -spin, d, 0.35, 2)
        L = 810, 1100
        thin = window(now, at("i5", "link") - 0.6, S["i7"] + 1.6, 1.0)
        no = window(now, at("i5", "couldn't") - 0.2, at("i6", "did") - 0.3)
        ink.line([(L[0], 460), (lerp(L[0], L[1], ease(now, at("i5", "link") - 0.6, 1.0)), 460)], WHITE, 3, thin * (1 - 0.6 * no * (0.5 + 0.5 * math.sin(now * 15))), 0.7, (12, 14) if q < 0.05 else None)
        if q > 0:
            X = np.linspace(L[0], L[0] + (L[1] - L[0]) * q, 70)
            env = np.sin(PI * (X - L[0]) / (L[1] - L[0]))
            for i in range(9):                                    # strings
                y = 460 + env * (11 * (i - 4) + 22 * np.sin(X / 34 - now * 5 + i * 0.7) * math.sin(now * 3 + i))
                ink.line(np.stack([X, y], -1), mix(AMB, ICE, i / 8), 3.5, 0.9 * q * thin, 1.1)

    def few(self, ink, n, x, spin, one):
        i = DATA["order"][:n]
        S, z = D.seen(DATA["mon"][i], x, 460, 415, 4, (D.about((1, 0, 0), 0.42) @ D.about((0, 1, 0), spin)).astype(np.float32))
        q, w = ease(one, 0.05, 0.4), np.clip(0.65 + 0.5 * z, 0.15, 1.3)
        D.cloud(ink, S, DATA["moncol"][i], 1.0, 1 - q, 0.5, w)
        D.cloud(ink, S, DATA["moncol"][i], 1.2, q, 0.5, w, 1.5)

    def s_end(self, ink, u, t):
        S, E, now, at = self.S, self.E, self.now, self.at
        rise = ease(now, S["i10"] + 0.2, 7.2) * 4
        out = 1 - ease(now, self.dur - 2.2, 1.9)
        y = lambda k: 470 + (rise - k) * 1000
        see = lambda k: abs(rise - k) < 0.98
        def floor():                                              # nothing shows behind the words
            shade = skia.GradientShader.MakeLinear([skia.Point(0, 850), skia.Point(0, 950)], [skia.Color(7, 11, 20, 0), skia.Color(7, 11, 20, 255)])
            ink.c.drawRect(skia.Rect.MakeXYWH(0, 850, W, 230), skia.Paint(Shader=shade))
            ink.q.drawRect(skia.Rect.MakeXYWH(0, 925, W, 160), fill(0))
        if see(0):
            self.square(ink, partial(4, 1, ease(now, at("i9", "quarter") - 0.1, 1.2)), MID, y(0), 220, ease(t, 0, 0.7) * out, 0, WHITE, 7)
        if see(1):
            self.glass_cube(ink, D.about((0.3, 1, 0), now * 0.6), MID, y(1), 200, out, 0)
        if see(2):
            self.solid(ink, D.about((0.2, 1, 0.1), now * 0.5), MID, y(2), 200, out, 5.8, 6)
        if see(3):
            self.leech(ink, MID, y(3), 0.95, out, turn=0.1 * t)
        if see(4):
            self.monster(ink, MID, y(4), lerp(415, 440, ease(now, E["i10"], 8)), out, 1.05)
        if 0.02 < rise < 3.98:
            floor()

    def thumbnail(self, out):
        self.frame(1.0, False)
        ink, self.now = self.ink, 7.0
        ink.begin()
        self.monster(ink, 1390, 540, 560, 1, 1.5, size=1.1, glow=0.7)
        ink.end()
        shade = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(1150, 0)], [skia.Color(5, 8, 16, 235), skia.Color(5, 8, 16, 0)], [0.45, 1])
        ink.c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=shade))
        for s, y, size, col in (("The", 270, 190, WHITE), ("Monster", 560, 300, AMB), ("196,883 dimensions", 780, 122, WHITE)):
            ink.c.drawString(s, 80, y, serif(size), pen(BG, 26, 0.85))
            ink.c.drawString(s, 80, y, serif(size), fill(col))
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
        for i, t in enumerate(self.cube.times):                   # every turn of the cube is a note, from what it shuffles
            p = self.cube.perms[self.cube.walk[i + 1]]
            note(t + 0.1, 3 + 4 * p[0] + p[1], 0.03 if i < 10 else 0.075)
        for i, t in enumerate(self.dod.times):
            p = self.dod.perms[self.dod.walk[i + 1]]
            note(t + 0.2, 2 + 3 * p[0] + p[1], 0.07)
        for i in range(12):
            note(E["b6"] + 1.0 + 0.17 * i, 2 + i, 0.05)
        for i, w in enumerate(("quarter", "half", "three")):
            note(at("b4", w) - 0.1, 4 + i)
        for i in range(4):
            note(at("b4", "four") + 0.45 * i, 7 + i)
        for i in range(6):
            note(at("g1", "fit") + 0.16 * i, 5 + i)
        for i in range(12):
            note(at("g1", "fit", 1) - 0.2 + 0.09 * i, 5 + i, 0.04)
        for i in range(21):
            note(S["f5"] + 0.3 + 4.2 * i / 21, i, 0.04)
        for t in (at("b3", "quarter") - 0.1, at("c1", "turn") - 0.1, at("c1", "flip") - 0.2, at("d3", "underneath"), at("i9", "quarter") - 0.1):
            m.whoosh(t, 0.09)
        for w in ("two", "three", "five"):
            m.thud(at("d7", w) + 0.35, 0.3, 85)
        m.thud(at("g5", "one"), 0.35, 70)
        m.thud(at("h4", "broken"), 0.4, 48)
        m.thud(S["a4"] + 1.6, 0.4, 44)
        m.add(E["a4"] + 1.3, m.tone(110, 5, 0.8, (1, 0.6, 0.3, 0.2)), 0.10)
        m.add(E["e5"] + 1.55, m.noise(0.7, 400, 5000), 0.10)      # the candle

        def swell(a, b, g):                                       # chords that keep growing
            u = np.arange(int((b - a) * K.SR)) / K.SR
            for i, f in enumerate((55, 110, 164.8, 220, 329.6, 440)):
                m.add(a, np.sin(2 * PI * f * u) * np.clip(u / u[-1] * 6 - i, 0, 1) * np.clip((u[-1] - u) / 1.2, 0, 1), g)
        swell(E["g4"], S["g5"] - 0.2, 0.026)
        swell(at("h5", "one"), at("h6", "built") + 1.6, 0.022)
        swell(E["i2"], S["i3"] - 0.1, 0.022)
        swell(S["i10"], self.dur - 1.0, 0.030)
        m.thud(S["i10"] + 6.6, 0.5, 44)
        m.add(S["i10"] + 6.6, m.tone(110, 5, 0.8, (1, 0.6, 0.3, 0.2)), 0.14)


if __name__ == "__main__":
    load()
    Film.main()
