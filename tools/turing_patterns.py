"""Turing patterns. A 36 second, 1080x1920, 60 fps maths Short in the serious style: no narrator and no people.

    .venv/bin/python tools/turing_patterns.py out.mp4            (all the other options: see tools/short_kit.py)

Every pattern is simulated, none is painted. The model is Gray-Scott, two chemicals u and v that spread and react:
    du/dt = Du lap(u) - u v^2 + f (1 - u)          f feeds u in
    dv/dt = Dv lap(v) + u v^2 - (f + k) v          k removes v
The simulations run once, on every core, into shorts_work/turing_patterns/sims, and are kept until SIMS changes.
In the map, f goes up the screen and k goes along it, starting from the line k = sqrt(f)/2 - f where patterns live.
The animal coats are the same equations in other colours: the cheetah has f and k that vary a little from place to place,
and the zebra and the fish start from short streaks and spread faster in one direction, which lines the stripes up.
Sources: A. Turing, "The Chemical Basis of Morphogenesis", Phil. Trans. R. Soc. B 237 (1952); J. Pearson, "Complex
Patterns in a Simple System", Science 261 (1993); S. Kondo and R. Asai, "A reaction-diffusion wave on the skin of the
marine angelfish Pomacanthus", Nature 376 (1995), who watched the stripes of living angelfish move as predicted.
"""
import functools
import hashlib
import inspect
import math
import os
import sys
from multiprocessing import Pool

import numba as nb
import numpy as np
import skia

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import piston_function as A  # noqa: E402
import short_kit as K  # noqa: E402
from piston_function import AMB, BG, GREY, H, ICE, MID, ROSE, W, WHITE, ease, lerp  # noqa: E402

F32 = np.float32
SIM_FPS = 30
CACHE = os.path.join(K.ROOT, "shorts_work", "turing_patterns", "sims")


# ------------------------------------------------------------------ the chemistry
@nb.njit(fastmath=True, error_model="numpy", cache=True)
def _row(a, b, u0, u1, u2, v0, v1, v2, f, k, ax):
    cx, cy, d, h, o, tiny = F32(0.2) + ax, F32(0.2) - ax, F32(0.05), F32(0.5), F32(1), F32(1e-12)
    for x in range(1, len(a) - 1):
        p, q = u1[x], v1[x]
        lu = cx * (u1[x - 1] + u1[x + 1]) + cy * (u0[x] + u2[x]) + d * (u0[x - 1] + u0[x + 1] + u2[x - 1] + u2[x + 1]) - p
        lv = cx * (v1[x - 1] + v1[x + 1]) + cy * (v0[x] + v2[x]) + d * (v0[x - 1] + v0[x + 1] + v2[x - 1] + v2[x + 1]) - q
        r = p * q * q
        a[x] = p + lu - r + f[x] * (o - p)
        b[x] = q + h * lv + r - (f[x] + k[x]) * q + tiny          # tiny keeps the numbers out of the slow, almost zero range


@nb.njit(cache=True)
def react(u, v, f, k, n, ax):
    """n steps of Gray-Scott with walls at the edges. ax > 0 spreads faster sideways, ax < 0 faster up and down."""
    a, b = u.copy(), v.copy()
    for _ in range(n):
        for z in (u, v):
            z[0], z[-1] = z[1], z[-2]
            z[:, 0], z[:, -1] = z[:, 1], z[:, -2]
        for y in range(1, u.shape[0] - 1):
            _row(a[y], b[y], u[y - 1], u[y], u[y + 1], v[y - 1], v[y], v[y + 1], f[y], k[y], ax)
        u, a, v, b = a, u, b, v
    return u, v


def smooth_noise(h, w, cell, seed):
    from scipy.ndimage import gaussian_filter
    z = gaussian_filter(np.random.default_rng(seed).normal(0, 1, (h, w)), cell)
    return z / z.std()


# the walk through the numbers: (seconds, f, k)
WALK = [(0, .030, .0620), (2.3, .030, .0620), (3.5, .042, .0605), (5.3, .042, .0605), (6.4, .039, .0579), (8.3, .039, .0579)]
NAMES = [(0.0, 2.6, "spots"), (3.6, 5.6, "stripes"), (6.5, 9, "holes")]


def walk(t):
    ts = [p[0] for p in WALK]
    return tuple(float(np.interp(t, ts, [p[i] for p in WALK])) for i in (1, 2))


def map_fk(h, w):
    f = np.repeat(np.linspace(0.080, 0.014, h)[:, None], w, 1)
    return f, np.sqrt(f) / 2 - f + np.linspace(-0.0030, 0.0066, w)[None]


#        rows, columns, seconds, seeds, f, k, sideways, steps before the first frame, step rate (steps a second) over the scene
SIMS = {"coral": (480, 270, 5.0, 1, .0545, .0620, 0, 1300, (1200, 4800)),
        "walk": (480, 270, 8.3, 90, .030, .0620, 0, 350, (1500, 2300)),
        "map": (640, 360, 5.0, 420, None, None, 0, 200, (900, 3000)),
        "cheetah": (320, 180, 2.8, 26, .030, .0615, 0, 120, (900, 2600)),
        "zebra": (240, 135, 2.8, 14, .042, .0605, -0.15, 120, (900, 2600)),
        "fish": (200, 270, 7.4, 40, .042, .0605, 0.15, 120, (900, 2300))}


def simulate(name):
    h, w, secs, seeds, f0, k0, ax, warm, (r0, r1) = SIMS[name]
    rng = np.random.default_rng(5)
    u, v = np.ones((h, w), F32), np.zeros((h, w), F32)
    Y, X = np.mgrid[:h, :w]
    for x, y in [(w / 2, h / 2)] if seeds == 1 else rng.uniform(0, 1, (seeds, 2)) * (w, h):
        r = np.hypot((X - x) / (4 if ax > 0 else 1), (Y - y) / (4 if ax < 0 else 1)) < 6 - 2 * (ax != 0)
        u[r], v[r] = 0.4, 0.5
    f, k = map_fk(h, w) if f0 is None else (np.full((h, w), f0), np.full((h, w), k0))
    if name == "cheetah":
        f, k = f + 0.0035 * smooth_noise(h, w, 9, 1), k + 0.0005 * smooth_noise(h, w, 7, 2)
    n = int(secs * SIM_FPS) + 2
    out = np.empty((n, h, w), np.float16)
    for i in range(n):
        if name == "walk":
            a, b = walk(i / SIM_FPS)
            f, k = np.full((h, w), a), np.full((h, w), b)
        steps = warm if i == 0 else round(lerp(r0, r1, i / n) / SIM_FPS)
        u, v = react(u, v, f.astype(F32), k.astype(F32), steps, F32(ax))
        out[i] = v
    return out


def split_line(n=400, f=0.040, k=0.060, secs=8.5, rate=1150):
    """The same equations along a line: one bump splits again and again. Gives u and v for every frame."""
    u, v = np.ones(n), np.zeros(n)
    v[n // 2 - 6:n // 2 + 6], u[n // 2 - 6:n // 2 + 6] = 0.5, 0.4
    out = []
    for i in range(int(secs * SIM_FPS) + 2):
        for _ in range(30 if i == 0 else rate // SIM_FPS):
            U, Q = np.pad(u, 1, "edge"), np.pad(v, 1, "edge")
            r = u * v * v
            u, v = u + 0.3 * (U[:-2] + U[2:] - 2 * u) - r + f * (1 - u), v + 0.15 * (Q[:-2] + Q[2:] - 2 * v) + r - (f + k) * v
        out.append((u, v))
    return np.array(out, F32)


def _make(name):
    path = sim_path(name)
    if not os.path.exists(path):
        np.save(path + ".tmp.npy", split_line() if name == "line" else simulate(name))
        os.replace(path + ".tmp.npy", path)


def sim_path(name):
    code = "" if name == "line" else inspect.getsource(simulate) + repr(SIMS[name]) + (repr(WALK) if name == "walk" else "") + (inspect.getsource(map_fk) if name == "map" else "")
    return os.path.join(CACHE, "%s-%s.npy" % (name, hashlib.md5((code or inspect.getsource(split_line)).encode()).hexdigest()[:8]))


def sims():
    os.makedirs(CACHE, exist_ok=True)
    todo = [n for n in ("walk", "map", "fish", "coral", "line", "cheetah", "zebra") if not os.path.exists(sim_path(n))]
    if todo:
        react(np.ones((4, 4), F32), np.ones((4, 4), F32), np.ones((4, 4), F32), np.ones((4, 4), F32), 1, F32(0))
        with Pool(os.cpu_count()) as pool:
            pool.map(_make, todo, 1)


@functools.lru_cache(None)
def frames(name):
    return np.load(sim_path(name), mmap_mode="r")


def at(name, t):
    """The simulation t seconds into its scene."""
    fr = frames(name)
    x = min(max(t, 0) * SIM_FPS, len(fr) - 1.001)
    i = int(x)
    return (fr[i].astype(F32) * F32(1 - (x - i)) + fr[i + 1].astype(F32) * F32(x - i))


# ------------------------------------------------------------------ the look
def ramp(*stops):
    """(v, colour) stops -> 256 colours for v from 0 to 0.42."""
    x = np.linspace(0, 1, 256)
    return np.stack([np.interp(x, [s[0] for s in stops], [A.arr(s[1])[i] for s in stops]) for i in range(3)], -1).astype(F32)


COOL = ramp((0, 0x060A16), (0.18, 0x0E1C46), (0.42, 0x2C62B8), (0.72, 0x86D3FF), (1, 0xF2FBFF))
WARM = ramp((0, 0x0A0713), (0.18, 0x3A1140), (0.42, 0xC23B6E), (0.72, 0xFFB35C), (1, 0xFFF4DC))
CHEETAH = ramp((0, 0xE2A95A), (0.22, 0xD99C4C), (0.42, 0x4A2B18), (1, 0x160D09))
ZEBRA = ramp((0, 0xF3EFE6), (0.3, 0xE9E3D6), (0.5, 0x2A2628), (1, 0x0D0C10))
FISH = ramp((0, 0x123A9C), (0.3, 0x1B55C8), (0.5, 0xFFC93A), (1, 0xFFE88A))


@nb.njit(fastmath=True, cache=True)
def light(v, s, lut0, lut1, relief, out):
    """Blow the grid up s times with smooth cubic curves, and light it from the top left like a raised surface."""
    h, w = v.shape
    B, G = np.empty((s, 4), F32), np.empty((s, 4), F32)
    for i in range(s):
        x = (i + 0.5) / s - 0.5
        x += 1 if x < 0 else 0
        B[i] = np.array([(1 - x) ** 3, 3 * x ** 3 - 6 * x * x + 4, -3 * x ** 3 + 3 * x * x + 3 * x + 1, x ** 3], F32) / 6
        G[i] = np.array([-(1 - x) ** 2, 3 * x * x - 4 * x, -3 * x * x + 2 * x + 1, x * x], F32) / 2
    a, g = np.empty(w, F32), np.empty(w, F32)
    for Y in range(h * s):
        i = Y % s
        y = Y // s - (1 if (i + 0.5) / s < 0.5 else 0)
        y0, y1, y2, y3 = max(y - 1, 0), max(y, 0), min(y + 1, h - 1), min(y + 2, h - 1)
        for x in range(w):
            a[x] = B[i, 0] * v[y0, x] + B[i, 1] * v[y1, x] + B[i, 2] * v[y2, x] + B[i, 3] * v[y3, x]
            g[x] = G[i, 0] * v[y0, x] + G[i, 1] * v[y1, x] + G[i, 2] * v[y2, x] + G[i, 3] * v[y3, x]
        for X in range(w * s):
            j = X % s
            x = X // s - (1 if (j + 0.5) / s < 0.5 else 0)
            x0, x1, x2, x3 = max(x - 1, 0), max(x, 0), min(x + 1, w - 1), min(x + 2, w - 1)
            z = B[j, 0] * a[x0] + B[j, 1] * a[x1] + B[j, 2] * a[x2] + B[j, 3] * a[x3]
            gx = relief * (G[j, 0] * a[x0] + G[j, 1] * a[x1] + G[j, 2] * a[x2] + G[j, 3] * a[x3])
            gy = relief * (B[j, 0] * g[x0] + B[j, 1] * g[x1] + B[j, 2] * g[x2] + B[j, 3] * g[x3])
            n = 1 / math.sqrt(1 + gx * gx + gy * gy)
            d = (0.45 * gx + 0.6 * gy + 0.66) * n
            shade, shine = 0.45 + 0.83 * max(d, 0), 90 * max(d, 0) ** 24 * min(1, z * 5) * min(1, relief / 8)
            q = min(max(z / 0.42, 0), 1) * 254.99
            c = int(q)
            q -= c
            m = X / (w * s)
            for e in range(3):
                p = (lut0[c, e] * (1 - q) + lut0[c + 1, e] * q) * (1 - m) + (lut1[c, e] * (1 - q) + lut1[c + 1, e] * q) * m
                out[Y, X, e] = int(min(255, p * shade + shine))
            out[Y, X, 3] = 255
    return out


def pattern(name, t, s, lut0, lut1=None, relief=9.0):
    v = at(name, t)
    out = np.empty((v.shape[0] * s, v.shape[1] * s, 4), np.uint8)
    light(v, s, lut0, lut0 if lut1 is None else lut1, F32(relief), out)
    return skia.Image.fromarray(out, colorType=skia.kRGBA_8888_ColorType)


def fish_body():
    """A marine angelfish swimming right, about 1000 wide, centred on 0, 0."""
    p = skia.Path()
    p.moveTo(468, 40)
    p.cubicTo(440, -30, 350, -190, 190, -255)
    p.cubicTo(40, -330, -170, -350, -330, -330)                   # dorsal fin
    p.cubicTo(-300, -250, -300, -150, -335, -75)
    p.lineTo(-335, 75)
    p.cubicTo(-300, 160, -300, 250, -320, 330)                    # anal fin
    p.cubicTo(-170, 345, 40, 325, 180, 262)
    p.cubicTo(330, 200, 430, 130, 468, 75)
    p.close()
    return p


def fish_tail():
    p = skia.Path()
    p.moveTo(-325, -72)
    p.cubicTo(-390, -95, -450, -165, -500, -170)
    p.cubicTo(-478, -60, -478, 60, -500, 170)
    p.cubicTo(-450, 165, -390, 95, -325, 72)
    p.close()
    return p


class Film(K.Serious):
    # (scene, "", seconds): nothing is said, so each "line" is only a length of time
    PLAN = [("hook", 4.6), ("rule", 7.8), ("walk", 8.0), ("atlas", 4.5), ("cheetah", 2.1), ("zebra", 2.1), ("fish", 6.7)]
    SCRIPT = [(n, "", 0) for n, _ in PLAN]
    SCENES = [(n, 0, n) for n, _ in PLAN]
    START = 0.0
    MASTER = "loudnorm=I=-20:TP=-2,afade=t=out:st=34.0:d=1.8"

    def __init__(self):
        sims()
        super().__init__()
        self.clips = {}                                           # silence, nothing to mix in

    def speak(self):
        self.tails = {n: 0 for n, _ in self.PLAN}
        return {n: np.zeros(int(d * K.V.SR), np.float32) for n, d in self.PLAN}, {n: [] for n, _ in self.PLAN}

    def sounds(self, m):
        for when in ("rule-0.2", "walk-0.2", "walk+2.4", "walk+5.3", "atlas-0.2", "cheetah-0.2", "zebra-0.2", "fish-0.2"):
            m.whoosh(when, 0.06)
        m.pops(["rule+2.2", "rule+3.5", "rule+4.8"], 0.12)
        for k, hz in enumerate((220, 329.6, 440, 554.4, 659.3)):
            m.add(m.film.when("fish+4.0") + 0.07 * k, m.tone(hz, 3.0, 1.4), 0.09)

    # ------------------------------------------------------------ pieces
    def fill(self, ink, img, a=1.0, zoom=1.0, bloom=0.3):
        """A pattern over the whole picture, with some of its light in the glow."""
        w, h = W * zoom, H * zoom
        r = skia.Rect.MakeXYWH((W - w) / 2, (H - h) / 2, w, h)
        for c, k in ((ink.c, a), (ink.q, a * bloom)):
            if k > 0:
                c.drawImageRect(img, r, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=k))

    def shadow(self, ink, y0, y1, a=0.86):
        """Dark behind words, fading out at the top and bottom."""
        e = 110
        for c in (ink.c, ink.q):
            c.drawRect(skia.Rect.MakeLTRB(0, y0 - e, W, y1 + e), skia.Paint(Shader=skia.GradientShader.MakeLinear(
                [(0, y0 - e), (0, y1 + e)], [A.rgb(BG, 0), A.rgb(BG, a), A.rgb(BG, a), A.rgb(BG, 0)], [0, e / (y1 - y0 + 2 * e), 1 - e / (y1 - y0 + 2 * e), 1])))

    # ------------------------------------------------------------ scenes
    def hook(self, ink, u, t):
        self.fill(ink, pattern("coral", t, 4, COOL), zoom=lerp(1.9, 1.0, ease(t, 0, 4.2)))
        self.shadow(ink, 290, 370, 0.75)
        ink.text("Nobody drew this.", MID, 330, 104, WHITE, 1 - ease(t, 1.9, 0.35))
        ink.text("It drew itself.", MID, 330, 104, AMB, ease(t, 2.3, 0.45))

    def rule(self, ink, u, t):
        eq = [(r"\frac{\partial u}{\partial t}=D_u\nabla^2 u-uv^2+f(1-u)", 440), (r"\frac{\partial v}{\partial t}=D_v\nabla^2 v+uv^2-(f+k)v", 640)]
        ink.text("Two chemicals.", MID, 265, 84, WHITE, ease(t, 0.1, 0.4))
        for i, (s, y) in enumerate(eq):
            ink.tex(s, MID, y, 78, WHITE, 1, ease(t, 0.5 + 0.35 * i, 1.2), tint={"u": ICE, "v": AMB})
        for when, word, x in ((2.2, "spread,", 235), (3.5, "react,", 485), (4.8, "feed and fade.", 800)):
            ink.text(word, x, 800, 70, ROSE, ease(t, when, 0.4))
        fr = frames("line")
        x = min(t * SIM_FPS, len(fr) - 1.001)
        q = fr[int(x)] * (1 - x % 1) + fr[int(x) + 1] * (x % 1)
        y0, X = 1420, np.linspace(60, 1020, q.shape[1])
        ink.line([(60, y0), (1020, y0)], GREY, 2.5, 0.7, 0)
        for v, col, high in ((q[0], ICE, 430), (q[1], AMB, 900)):
            p = np.stack([X, y0 - high * v], -1)
            ink.c.drawPath(A.poly(np.concatenate([[(60, y0)], p, [(1020, y0)]]), True), A.fill(col, 0.13))
            ink.line(p, col, 5, 1, 0.9)

    def walk(self, ink, u, t):
        self.fill(ink, pattern("walk", t, 4, COOL, WARM))
        f, k = walk(t)
        self.shadow(ink, 250, 530)
        ink.text("Change two numbers.", MID, 270, 80, WHITE, ease(t, 0.2, 0.4))
        going = any(a < t < b for a, b in ((2.3, 3.5), (5.3, 6.4)))
        ink.tex(r"f=%.4f\quad k=%.4f" % (f, k), MID, 382, 84, AMB if going else ICE, ease(t, 0.5, 0.4))
        for a, b, name in NAMES:
            ink.text(name, MID, 500, 92, WHITE, ease(t, a + 0.5 * (a == 0), 0.3) * (1 - ease(t, b - 0.1, 0.3)))

    def atlas(self, ink, u, t):
        self.fill(ink, pattern("map", t, 3, WARM, COOL, 7))
        self.shadow(ink, 250, 390)
        ink.text("Every pattern, one rule.", MID, 270, 84, WHITE, ease(t, 0.2, 0.4))
        a = ease(t, 0.7, 0.5)
        ink.tex(r"k\rightarrow", MID + 130, 390, 84, ICE, a)
        ink.tex(r"f\uparrow", MID - 130, 390, 84, AMB, a)

    def coat(self, ink, t, name, s, lut):
        self.fill(ink, pattern(name, t, s, lut, relief=2.2), bloom=0)
        self.shadow(ink, 290, 370, 0.8)
        ink.text(name, MID, 330, 116, WHITE)

    def cheetah(self, ink, u, t):
        self.coat(ink, t + 0.2, "cheetah", 6, CHEETAH)

    def zebra(self, ink, u, t):
        self.coat(ink, t + 0.2, "zebra", 8, ZEBRA)

    def swimmer(self, ink, t, y, size=1.0):
        img = pattern("fish", t, 4, FISH, relief=2.5)
        body, tail = fish_body(), fish_tail()
        c = ink.c
        for q in (ink.c, ink.q):
            q.save()
            q.translate(MID + 10 * math.sin(t * 1.3), y + 14 * math.sin(t * 1.9))
            q.rotate(1.6 * math.sin(t * 1.9 + 1))
            q.scale(size, size)
        c.save()
        c.translate(-325, 0)                                      # the tail beats
        c.scale(1 + 0.13 * math.sin(t * 5), 1)
        c.translate(325, 0)
        c.drawPath(tail, A.fill(0xFFC93A))
        for k in (-2, -1, 0, 1, 2):
            c.drawLine(-345, 18 * k, -482, 52 * k, A.pen(0xD98E1E, 4, 0.8))
        c.drawPath(tail, A.pen(0xFFE88A, 5))
        c.restore()
        c.save()
        c.clipPath(body, True)
        c.drawImageRect(img, skia.Rect.MakeXYWH(-540, -400, 1080, 800), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint())
        face = skia.Path()                                        # the plain face
        face.moveTo(270, -400)
        face.cubicTo(200, -150, 205, 150, 280, 400)
        face.lineTo(560, 400)
        face.lineTo(560, -400)
        face.close()
        c.drawPath(face, A.fill(0x2A66D0))
        band = skia.Path()                                        # the dark band over the eye
        band.moveTo(262, -260)
        band.cubicTo(300, -120, 330, -20, 290, 120)
        band.lineTo(352, 110)
        band.cubicTo(405, 0, 390, -110, 350, -260)
        band.close()
        c.drawPath(band, A.fill(0x0A1436))
        c.drawPath(face, A.pen(0x8FC4FF, 7))
        c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((60, -60), 560, [A.rgb(0, 0), A.rgb(0, 0), A.rgb(0, 0.55)], [0, 0.5, 1])))
        c.restore()
        c.drawCircle(343, -38, 27, A.fill(0xFFC93A))
        c.drawCircle(345, -38, 17, A.fill(0x05070F))
        c.drawCircle(351, -45, 6, A.fill(WHITE))
        fin = skia.Path()
        fin.moveTo(175, 70)
        fin.cubicTo(110, 60 + 25 * math.sin(t * 4), 40, 95 + 45 * math.sin(t * 4), 25, 150 + 40 * math.sin(t * 4))
        fin.cubicTo(80, 185, 150, 165, 180, 125)
        fin.close()
        c.drawPath(fin, A.fill(0x8FC4FF, 0.75))
        c.drawPath(fin, A.pen(WHITE, 3, 0.7))
        for q, k in ((ink.c, 1), (ink.q, 0.8)):
            q.drawPath(body, A.pen(0x8FD0FF, 6 if q is ink.c else 14, k))
            q.restore()

    def fish(self, ink, u, t):
        self.swimmer(ink, t, 930)
        ink.text("angelfish", MID, 330, 116, WHITE, 1 - ease(t, 1.7, 0.35))
        a = ease(t, 2.1, 0.45) * (1 - ease(t, 3.8, 0.35))
        ink.text("On a real one,", MID, 280, 84, WHITE, a)
        ink.text("the stripes move too.", MID, 385, 84, AMB, a)
        b = ease(t, 4.2, 0.5)
        ink.text("Alan Turing", MID, 280, 104, WHITE, b)
        ink.text("had the idea in 1952.", MID, 395, 84, AMB, b)

    def thumbnail(self, out):
        self.now, ink = 0, A.Ink()
        ink.begin()
        self.fill(ink, pattern("coral", 4.6, 4, WARM, COOL))
        self.shadow(ink, 740, 1090, 0.9)
        ink.end()
        for s, y, col in (("It drew", 890, WHITE), ("itself.", 1090, AMB)):
            f = A.serif(230)
            x = MID - f.measureText(s) / 2
            ink.c.drawString(s, x, y, f, A.pen(BG, 26, 0.8))
            ink.c.drawString(s, x, y, f, A.fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 93)


if __name__ == "__main__":
    Film.main()
