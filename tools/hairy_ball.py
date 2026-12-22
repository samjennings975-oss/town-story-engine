"""The hairy ball theorem without a word spoken: a 1080x1920, 60 fps maths Short in the serious style, no people, no narrator.

    python tools/hairy_ball.py out.mp4                     the whole video
    python tools/hairy_ball.py --stills 2,9.5,20 dir       a few frames, by seconds
    python tools/hairy_ball.py --thumbnail thumb.jpg

The hair is calculated, not faked. Every hair follows the field
    V(x) = p x x + q - (q.x) x      with p = a - b, q = b x a       (a field that is zero exactly at a and b)
turned by any angle in the ball's surface, so the two bad spots can be moved about and pushed together. A hair lies down where
V is well away from zero and has to stand up close to a zero: that is the tuft.
Going once round a tuft and counting the turns of the hair gives its index. The indices add up to the Euler number:
2 on a ball, 0 on a doughnut (Poincare 1885, Hopf 1926). The hairy ball theorem: Poincare 1885, Brouwer 1912.
On Earth it is about the sideways (horizontal) wind, which must be zero somewhere. The wind drawn is an example, not a forecast.
Map: assets/maps (Natural Earth, public domain).
"""
import math
import os
import sys

import numpy as np
import skia
from numba import njit
from PIL import Image

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import short_kit as K
from piston_function import AMB, BG, GREY, ICE, MID, PI, ROSE, WHITE, arr, ease, fill, lerp, pen, serif, window

SS, BOX = 2, 1080                                                 # drawn twice as big, then shrunk, for smooth edges
CY, PX = 700, 375                                                 # the middle of the ball and its radius in the picture
LIGHT = np.array([-0.42, 0.62, 0.66]) / np.linalg.norm([-0.42, 0.62, 0.66])


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


# ------------------------------------------------------------------ drawing thousands of hairs, nearest on top
@njit(fastmath=True, cache=True)
def strands(rgb, zb, P, C, w0, w1, cx, cy, px):
    """P: n x k x 3 points (right, up, towards you), C: their colours. Thickness goes from w0 at the root to w1 at the tip."""
    H, W = zb.shape
    n, k = P.shape[:2]
    for i in range(n):
        for j in range(k - 1):
            ax, ay, bx, by = cx + px * P[i, j, 0], cy - px * P[i, j, 1], cx + px * P[i, j + 1, 0], cy - px * P[i, j + 1, 1]
            ra, rb = lerp_(w0, w1, j / (k - 1)), lerp_(w0, w1, (j + 1) / (k - 1))
            m = max(ra, rb)
            x0, x1 = max(0, int(min(ax, bx) - m)), min(W - 1, int(max(ax, bx) + m + 1))
            y0, y1 = max(0, int(min(ay, by) - m)), min(H - 1, int(max(ay, by) + m + 1))
            dx, dy = bx - ax, by - ay
            L = dx * dx + dy * dy + 1e-9
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    s = min(1.0, max(0.0, ((x - ax) * dx + (y - ay) * dy) / L))
                    r = ra + (rb - ra) * s
                    ex, ey = x - ax - s * dx, y - ay - s * dy
                    d = ex * ex + ey * ey
                    if d < r * r:
                        z = P[i, j, 2] + (P[i, j + 1, 2] - P[i, j, 2]) * s
                        if z > zb[y, x]:
                            zb[y, x] = z
                            e = 1 - 0.45 * d / (r * r)
                            for c in range(3):
                                rgb[y, x, c] = min(255.0, (C[i, j, c] + (C[i, j + 1, c] - C[i, j, c]) * s) * e)


@njit(cache=True)
def lerp_(a, b, k):
    return a + (b - a) * k


@njit(fastmath=True, cache=True)
def ball(rgb, zb, cx, cy, px, L, dark, lit):
    H, W = zb.shape
    for y in range(max(0, int(cy - px)), min(H, int(cy + px) + 2)):
        for x in range(max(0, int(cx - px)), min(W, int(cx + px) + 2)):
            X, Y = (x - cx) / px, (cy - y) / px
            r = X * X + Y * Y
            if r < 1:
                Z = math.sqrt(1 - r)
                zb[y, x] = Z
                s = max(0.0, X * L[0] + Y * L[1] + Z * L[2])
                for c in range(3):
                    rgb[y, x, c] = dark[c] + (lit[c] - dark[c]) * s


@njit(fastmath=True, cache=True)
def globe(rgb, zb, cx, cy, px, L, M, land, sea, ground, coast):
    H, W = zb.shape
    h, w = land.shape
    for y in range(max(0, int(cy - px)), min(H, int(cy + px) + 2)):
        for x in range(max(0, int(cx - px)), min(W, int(cx + px) + 2)):
            X, Y = (x - cx) / px, (cy - y) / px
            r = X * X + Y * Y
            if r < 1:
                Z = math.sqrt(1 - r)
                zb[y, x] = Z
                a, b, g = (M[0, 0] * X + M[1, 0] * Y + M[2, 0] * Z, M[0, 1] * X + M[1, 1] * Y + M[2, 1] * Z, M[0, 2] * X + M[1, 2] * Y + M[2, 2] * Z)
                u = (math.atan2(b, a) / (2 * PI) + 0.5) * w - 0.5
                v = min(h - 1.001, max(0.0, (0.5 - math.asin(max(-1.0, min(1.0, g))) / PI) * h - 0.5))
                i, j = int(v), int(math.floor(u))
                fu, fv = u - j, v - i
                q = ((land[i, j % w] * (1 - fu) + land[i, (j + 1) % w] * fu) * (1 - fv) + (land[i + 1, j % w] * (1 - fu) + land[i + 1, (j + 1) % w] * fu) * fv) / 255
                s = 0.35 + 0.65 * max(0.0, X * L[0] + Y * L[1] + Z * L[2])
                e = 4 * q * (1 - q)
                k = min(1.0, max(0.0, (q - 0.35) / 0.3))
                for c in range(3):
                    rgb[y, x, c] = (sea[c] + (ground[c] - sea[c]) * k) * s + coast[c] * e * 0.55 * s


@njit(fastmath=True, cache=True)
def triangles(rgb, zb, P, C, cx, cy, px):
    H, W = zb.shape
    for i in range(len(P)):
        ax, ay, bx, by, qx, qy = cx + px * P[i, 0, 0], cy - px * P[i, 0, 1], cx + px * P[i, 1, 0], cy - px * P[i, 1, 1], cx + px * P[i, 2, 0], cy - px * P[i, 2, 1]
        A = (bx - ax) * (qy - ay) - (by - ay) * (qx - ax)
        if abs(A) < 1e-6:
            continue
        for y in range(max(0, int(min(ay, by, qy))), min(H - 1, int(max(ay, by, qy)) + 1) + 1):
            for x in range(max(0, int(min(ax, bx, qx))), min(W - 1, int(max(ax, bx, qx)) + 1) + 1):
                u = ((x - ax) * (qy - ay) - (y - ay) * (qx - ax)) / A
                v = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / A
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6:
                    z = P[i, 0, 2] * (1 - u - v) + P[i, 1, 2] * u + P[i, 2, 2] * v
                    if z > zb[y, x]:
                        zb[y, x] = z
                        for c in range(3):
                            rgb[y, x, c] = C[i, c]


@njit(fastmath=True, cache=True)
def shrink(rgb, zb):
    """Twice-size picture -> normal size, with see-through edges (colours already multiplied by how solid they are)."""
    h, w = zb.shape[0] // 2, zb.shape[1] // 2
    out = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            n = 0
            r = g = b = 0.0
            for i in range(2):
                for j in range(2):
                    if zb[2 * y + i, 2 * x + j] > -8:
                        n += 1
                        r += rgb[2 * y + i, 2 * x + j, 0]
                        g += rgb[2 * y + i, 2 * x + j, 1]
                        b += rgb[2 * y + i, 2 * x + j, 2]
            if n:
                out[y, x, 0], out[y, x, 1], out[y, x, 2], out[y, x, 3] = int(r / 4), int(g / 4), int(b / 4), n * 255 // 4
    return out


class Canvas3D:
    """One picture with depth. cam: 3 x 3, rows are right, up and towards you."""

    def __init__(self):
        self.rgb, self.z = np.zeros((BOX * SS, BOX * SS, 3), np.float32), np.zeros((BOX * SS, BOX * SS), np.float32)

    def begin(self, cam, px=PX):
        self.z.fill(-9)
        self.cam, self.px, self.m = cam, px * SS, BOX * SS / 2

    def show(self, ink, cy=CY, a=1.0):
        im = skia.Image.fromarray(shrink(self.rgb, self.z), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType, copy=True)
        ink.c.drawImage(im, MID - BOX / 2, cy - BOX / 2, skia.SamplingOptions(), skia.Paint(Alphaf=a))


def camera(az, el):
    f = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    r = np.array([-math.sin(az), math.cos(az), 0.0])
    return np.stack([r, np.cross(f, r), f])


# ------------------------------------------------------------------ the hair
def scatter(n):
    """n points spread evenly over the ball."""
    k = np.arange(n) + 0.5
    z, th = 1 - 2 * k / n, k * PI * (3 - math.sqrt(5))
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(th), r * np.sin(th), z], -1)


def comb_field(a, b, turn):
    """The field that is zero only at a and b. turn = 0: hair circles the tufts, turn = 90 degrees: it runs from one to the other."""
    p, q = a - b, np.cross(b, a)
    s = 1 / math.sqrt(p @ p + q @ q)
    p, q = (p * math.cos(turn) - q * math.sin(turn)) * s, (q * math.cos(turn) + p * math.sin(turn)) * s
    return lambda x: np.cross(p, x) + q - (x @ q)[..., None] * x


RNG = np.random.default_rng(7)
N = 13000
ROOTS = unit(scatter(N) + RNG.normal(0, 0.006, (N, 3)))
LEAN, LONG, SHADE, WOB = RNG.normal(0, 1, (N, 3)), RNG.uniform(0.78, 1.15, N), RNG.uniform(0.72, 1.12, N), RNG.uniform(0, 2 * PI, N)
STEPS = 6


def grow(root, normal, T, down, now, length, normal_at):
    """Each hair as a bent line. down 0..1: standing up .. combed flat along T. Loose hairs lean about and sway."""
    n = len(root)
    sway = 0.06 * np.stack([np.sin(now * 2.1 + WOB[:n]), np.cos(now * 1.7 + WOB[:n] * 1.3), np.sin(now * 1.3 + 2 * WOB[:n])], -1)
    loose = (LEAN[:n] * 0.17 + sway) * (1 - 0.8 * down)[:, None]
    P, p, nn = [root], root, normal
    h = (length * LONG[:n] / STEPS)[:, None]
    for k in range(STEPS):
        ang = down * lerp(0.95, 1.53, min(1, k / 2.5))
        t = T - (T * nn).sum(-1, keepdims=True) * nn
        d = unit(np.cos(ang)[:, None] * nn + np.sin(ang)[:, None] * unit(t) + loose * (0.4 + 0.25 * k))
        p = p + h * d
        P.append(p)
        nn = normal_at(p)
    return np.stack(P, 1)


def colours(P, normal, cam, tuft):
    """Blue hair with a sheen, dark at the roots, amber where it can't lie down. P is already turned to face the camera."""
    d = unit(np.diff(P, axis=1, append=2 * P[:, -1:] - P[:, -2:-1]))
    half = unit(LIGHT + np.array([0, 0, 1.0]))
    sheen = np.clip(1 - (d @ half) ** 2, 0, 1) ** 14
    lit = np.clip(normal @ cam.T @ LIGHT, 0, 1)[:, None]
    root = np.linspace(0, 1, P.shape[1])[None] ** 0.8
    k = tuft[:, None]
    br = (0.16 + 0.24 * k + (0.84 - 0.24 * k) * root) * (0.34 + 0.86 * lit) * SHADE[:len(P), None] * (1 + 0.25 * k)
    base = arr(0x4E9ADB) * (1 - tuft[:, None]) + arr(0xF79A34) * tuft[:, None]
    shine = arr(0xCDEBFF) * (1 - tuft[:, None]) + arr(0xFFE0A0) * tuft[:, None]
    return base[:, None] * br[..., None] + shine[:, None] * (sheen * lit * root * 0.62 * SHADE[:len(P), None])[..., None]


# ------------------------------------------------------------------ the doughnut
TR, Tr = 0.92, 0.4


def torus(u, v):
    n = np.stack([np.cos(v) * np.cos(u), np.cos(v) * np.sin(u), np.sin(v)], -1)
    return np.stack([TR * np.cos(u), TR * np.sin(u), 0 * u], -1) + Tr * n, n


def torus_normal(p):
    r = np.hypot(p[:, 0], p[:, 1])[:, None]
    c = np.concatenate([p[:, :2] / r * TR, 0 * r], 1)
    return unit(p - c)


def _torus_roots(n=12000):
    u, v, k = RNG.uniform(0, 2 * PI, 3 * n), RNG.uniform(0, 2 * PI, 3 * n), RNG.uniform(0, 1, 3 * n)
    ok = k < (TR + Tr * np.cos(v)) / (TR + Tr)
    return u[ok][:n], v[ok][:n]


TU, TV = _torus_roots()


def _torus_mesh():
    u, v = np.meshgrid(np.linspace(0, 2 * PI, 97), np.linspace(0, 2 * PI, 49), indexing="ij")
    P, n = torus(u, v)
    q = lambda A: np.concatenate([np.stack([A[:-1, :-1], A[1:, :-1], A[1:, 1:]], 2).reshape(-1, 3, 3), np.stack([A[:-1, :-1], A[1:, 1:], A[:-1, 1:]], 2).reshape(-1, 3, 3)])
    return q(P), q(n).mean(1)


# ------------------------------------------------------------------ the wind
def lonlat(lon, lat):
    lon, lat = math.radians(lon), math.radians(lat)
    return np.array([math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)])


CALM = lonlat(-34, 27)                                            # where the example wind stops: the middle of the Atlantic
WIND = comb_field(CALM, lonlat(120, -38), 0.42)
AGE, FLOW = 150, 0.011


def _wind_paths(n=3200):
    """Specks carried by the wind: where each one is after every step."""
    p = unit(scatter(n) + RNG.normal(0, 0.02, (n, 3)))
    out = [p]
    for _ in range(AGE):
        p = unit(p + FLOW * WIND(p))
        out.append(p)
    return np.stack(out, 1), RNG.uniform(0, 1, n)


# ------------------------------------------------------------------ the video
FUZZ, COMB, WALK1, AGAIN, PUSH, WALK2, TOTAL, RING, EARTH, END, STOP = 0, 2.6, 7.7, 11.6, 15.6, 18.2, 22.0, 24.9, 29.0, 34.2, 39.6
EL = 0.92                                                         # how high the camera is once it has seen the tuft on top


class Film(K.Serious):
    START = STOP
    MASTER = "loudnorm=I=-20:TP=-2"                               # quiet: there is no voice to sit under

    def __init__(self):
        super().__init__()
        self.dur = STOP
        self.cuts = [(FUZZ, RING, "hair"), (RING, EARTH, "doughnut"), (EARTH, END, "earth"), (END, STOP, "end")]
        self.path, self.phase = _wind_paths()
        self.land = np.asarray(Image.open(os.path.join(K.ROOT, "assets", "maps", "land.png"))).astype(np.float32)
        self.mesh = _torus_mesh()

    def __getstate__(self):
        return {k: v for k, v in super().__getstate__().items() if k != "c3"}

    def three(self, cam, px=PX):
        if not hasattr(self, "c3"):
            self.c3 = Canvas3D()
        self.c3.begin(cam, px)
        return self.c3

    # ---- words
    def say(self, ink, a, b, s, y=1450, size=66, col=WHITE):
        k = window(self.now, a + 0.2, b - 0.1, 0.4) if a > 0 else 1 - ease(self.now, b - 0.3, 0.4)
        f = serif(size)
        size = min(size, size * 960 / f.measureText(s))
        ink.text(s, MID, y, size, col, k)

    # ---- the hairy ball
    def head(self, ink, cam, a, b, turn, comb, tight=0.24, px=PX, alpha=1.0, cy=CY):
        """comb: 0..1 for every hair."""
        c = self.three(cam, px)
        ball(c.rgb, c.z, c.m, c.m, c.px, LIGHT, arr(0x050A14), arr(0x16365A))
        seen = ROOTS @ cam[2] > -0.42
        V = comb_field(a, b, turn)(ROOTS)
        near = np.arccos(np.clip(np.maximum(ROOTS @ a, ROOTS @ b), -1, 1))
        flat = 1 - np.exp(-(near / tight) ** 2)
        down = comb * flat
        P = grow(ROOTS, ROOTS, unit(V), down, self.now, (0.215 * (1 + 0.35 * comb * (1 - flat))), unit)[seen] @ cam.T
        C = colours(P, ROOTS[seen], cam, (comb * (1 - flat) ** 0.8)[seen])
        strands(c.rgb, c.z, P.astype(np.float32), C.astype(np.float32), 2.7, 0.9, c.m, c.m, c.px)
        c.show(ink, cy, alpha)

    def spot(self, cam, p, lift=1.0, px=PX, cy=CY):
        q = cam @ p * lift
        return MID + px * q[0], cy - px * q[1], q[2]

    def ring(self, ink, cam, p, r, col, a, lift=1.12, upto=1.0, px=PX, cy=CY, w=5):
        """A circle on the ball round the point p."""
        e1 = unit(cam[0] - (cam[0] @ p) * p)
        e2 = np.cross(p, e1)
        f = np.linspace(0, 2 * PI * upto, 90)[:, None]
        Q = (math.cos(r) * p + math.sin(r) * (np.cos(f) * e1 + np.sin(f) * e2)) * lift @ cam.T
        ink.line(np.stack([MID + px * Q[:, 0], cy - px * Q[:, 1]], -1), col, w, a, 0.9)

    def walk(self, ink, cam, a, b, turn, r, t0, secs, turns, show):
        """Go once round the point a, and count how often the hair's direction turns."""
        k = ease(self.now, t0, secs)
        e1 = unit(cam[0] - (cam[0] @ a) * a)
        e2 = np.cross(a, e1)
        f = np.linspace(0, 2 * PI * k, 200)[:, None]
        X = math.cos(r) * a + math.sin(r) * (np.cos(f) * e1 + np.sin(f) * e2)
        V = comb_field(a, b, turn)(X)
        ang = np.unwrap(np.arctan2(V @ e2, V @ e1))
        self.ring(ink, cam, a, r, WHITE, 0.3 * show, 1.13, w=3)
        self.ring(ink, cam, a, r, AMB, show, 1.13, k, w=6)
        x, v = X[-1], unit(V[-1])
        x0, y0, _ = self.spot(cam, x, 1.13)
        x1, y1, _ = self.spot(cam, x * 1.13 + v * 0.34)
        ink.arrow(x0, y0, x1, y1, BG, 20, show * 0.55, 46, 0)
        ink.arrow(x0, y0, x1, y1, WHITE, 9, show, 38, 1)
        ink.dot(x0, y0, 13, AMB, show)
        # the same arrow on a dial
        dx, dy, R = MID - 150, 1278, 92
        ink.c.drawCircle(dx, dy, R, pen(GREY, 3, 0.7 * show))
        s = np.linspace(ang[0], ang[-1], 160)
        rad = 48 + 30 * (s - ang[0]) / (2 * PI * turns)
        ink.line(np.stack([dx + rad * np.cos(s), dy - rad * np.sin(s)], -1), AMB, 6, show, 0.9)
        ink.arrow(dx, dy, dx + (R - 6) * math.cos(ang[-1]), dy - (R - 6) * math.sin(ang[-1]), WHITE, 7, show, 30, 0.8)
        n = (ang[-1] - ang[0]) / (2 * PI)
        whole = int(n + 0.02)
        ink.text("%d turn%s" % (whole, "" if whole == 1 else "s"), dx + 135, dy, 84, mix_amb(n - whole if whole < turns else 1), show, 0)
        return k

    def hair(self, ink, u, t):
        now = self.now
        el = lerp(0.24, EL, ease(now, COMB + 1.6, 2.6))
        az = lerp(0.35, 0.95, ease(now, -1.5, 9))
        cam = camera(az, el)
        # the comb goes round once, pushing the hair to the right
        lam = np.mod(np.arctan2(ROOTS[:, 1], ROOTS[:, 0]) - 0.35 + 2.0, 2 * PI)
        front = lerp(-0.4, 2 * PI + 0.4, ((now - COMB) / 2.9)) if now > COMB else -0.4
        comb = np.clip((front - lam) / 0.4, 0, 1)
        comb = comb * comb * (3 - 2 * comb)
        # the two tufts: first on opposite sides, then slid to the front, then pushed into one
        cam1 = camera(0.95, EL)
        world = lambda x, y: unit(np.array([x, y, math.sqrt(max(0, 1 - x * x - y * y))])) @ cam1
        north, mid = np.array([0, 0, 1.0]), world(0.0, 0.34)
        s1, s2 = ease(now, AGAIN + 0.1, 2.2), ease(now, PUSH, 1.9)
        side = lambda s: unit(north * (1 - s1) + world(-0.52, 0.36) * s1) if s < 0 else slide(-north, world(0.52, 0.32), s1)
        a, b = side(-1), side(1)
        a, b = unit(a * (1 - s2) + mid * s2 + 1e-3 * cam1[0]), unit(b * (1 - s2) + mid * s2 - 1e-3 * cam1[0])
        turn = lerp(0, PI / 2, s1)
        self.head(ink, cam, a, b, turn, comb, tight=lerp(0.24, 0.3, s2))
        if COMB - 0.2 < now < COMB + 3.0:                          # the comb itself, a bright line on the ball
            th = np.linspace(-PI / 2, PI / 2, 80)
            g = front - 2.0 + 0.35
            Q = 1.2 * np.stack([np.cos(th) * math.cos(g), np.cos(th) * math.sin(g), np.sin(th)], -1) @ cam.T
            ok = Q[:, 2] > 0
            if ok.sum() > 2:
                ink.line(np.stack([MID + PX * Q[ok, 0], CY - PX * Q[ok, 1]], -1), WHITE, 6, window(now, COMB, COMB + 2.7, 0.4) * min(1, Q[:, 2].max() * 2), 1)
        # what it all means
        self.say(ink, 0, COMB + 0.3, "Can you comb a hairy ball flat?", 1330, 74)
        self.say(ink, COMB + 0.4, 5.6, "Try it.", 1330, 74)
        self.say(ink, 5.6, WALK1, "This tuft won't lie down.", 1330, 74, AMB)
        k = window(now, 5.9, WALK1 - 0.1, 0.4)
        self.ring(ink, cam, north, 0.30 + 0.05 * math.sin(now * 6), AMB, k, 1.15)
        k = window(now, WALK1 + 0.2, AGAIN - 0.1, 0.4)
        if k > 0:
            self.walk(ink, cam, north, -north, 0, 0.5, WALK1 + 0.5, 2.3, 1, k)
            self.say(ink, WALK1, AGAIN, "Walk around it: the hair turns once.")
        k = window(now, AGAIN + 2.0, PUSH + 1.2, 0.4)
        if k > 0:
            for p, d in ((a, -1), (b, 1)):
                x, y, _ = self.spot(cam, p, 1.1)
                self.ring(ink, cam, p, 0.27, AMB, k * (1 - s2), 1.12)
                ink.tex("+1", lerp(MID + d * 150, MID + d * 90, s2), 1270, 100, AMB, k)
        self.say(ink, AGAIN, PUSH, "There's another one underneath.")
        self.say(ink, PUSH, WALK2, "Push them together...")
        k = window(now, WALK2 + 0.2, TOTAL - 0.1, 0.4)
        if k > 0:
            self.walk(ink, cam, unit(a + b), unit(a + b + 1e-3 * cam1[0]), turn, 0.55, WALK2 + 0.5, 2.3, 2, k)
            self.say(ink, WALK2, TOTAL, "One tuft, but now it turns twice.")
        k = ease(now, TOTAL + 0.2, 0.5)
        ink.tex(r"\sum\ \mathrm{turns}\ =\ \chi(\mathrm{ball})\ =\ 2", MID, 1270, 84, WHITE, k, ease(now, TOTAL + 0.2, 1.1), tint={"2": AMB})
        self.say(ink, TOTAL, RING + 0.3, "On a ball, the total is always 2.")

    # ---- the doughnut has no such problem
    def doughnut(self, ink, u, t):
        cam = camera(0.4 + 0.22 * t, lerp(0.72, 0.86, ease(t, 0, 4)))
        c = self.three(cam, 335)
        P, n = self.mesh
        lit = np.clip(n @ cam.T @ LIGHT, 0, 1)[:, None]
        triangles(c.rgb, c.z, (P @ cam.T).astype(np.float32), (arr(0x050A14) * (1 - lit) + arr(0x16365A) * lit).astype(np.float32), c.m, c.m, c.px)
        X, nn = torus(TU, TV)
        T = np.stack([-np.sin(TU), np.cos(TU), 0 * TU], -1)
        f = np.clip((lerp(-0.4, 2 * PI + 0.4, (t - 0.3) / 2.2) - np.mod(TU + 1.2, 2 * PI)) / 0.4, 0, 1)
        f = f * f * (3 - 2 * f)
        seen = nn @ cam[2] > -0.45
        P = grow(X, nn, T, f, self.now, 0.19, torus_normal)[seen] @ cam.T
        C = colours(P, nn[seen], cam, np.zeros(int(seen.sum())))
        strands(c.rgb, c.z, P.astype(np.float32), C.astype(np.float32), 2.6, 0.9, c.m, c.m, c.px)
        c.show(ink)
        ink.tex(r"\chi(\mathrm{doughnut})\ =\ 0", MID, 1270, 84, WHITE, 1, ease(t, 1.5, 1.0), tint={"0": ICE})
        self.say(ink, RING + 0.1, EARTH + 0.2, "A doughnut combs flat. No tufts.")

    # ---- the wind on Earth
    def earth(self, ink, u, t):
        az = math.radians(-34) + lerp(-1.15, 0.12, ease(t, -0.8, 3.4))
        cam, cy = camera(az, 0.36), CY
        px = 420 * lerp(1, 1.12, ease(t, 1.6, 3))
        c = self.three(cam, px)
        globe(c.rgb, c.z, c.m, c.m, c.px, LIGHT, cam, self.land, arr(0x0B1B33), arr(0x33506B), arr(0x9CC4E6))
        s = (self.phase + t / 2.6) % 1.0                           # how old each speck is, 0..1
        head = s * AGE
        tail = np.clip(head[:, None] - np.linspace(30, 0, 7) * np.minimum(1, s * 5)[:, None], 0, AGE)
        i = np.minimum(tail.astype(int), AGE - 1)
        n = np.arange(len(s))[:, None]
        P = self.path[n, i] + (self.path[n, i + 1] - self.path[n, i]) * (tail - i)[..., None]
        speed = np.linalg.norm(WIND(P[:, -1]), axis=-1)
        P = P @ cam.T * 1.008
        seen = P[:, -1, 2] > 0.02
        k = np.sin(PI * s) ** 0.6 * (0.35 + 0.65 * np.clip(P[:, -1, 2] * 2, 0, 1))
        col = arr(0x2F6FA8) + (arr(0xE4F5FF) - arr(0x2F6FA8)) * np.clip(speed, 0, 1)[:, None]
        C = (col * k[:, None])[:, None] * np.linspace(0.25, 1, 7)[None, :, None] + arr(0x14283F) * np.linspace(1, 0.3, 7)[None, :, None]
        strands(c.rgb, c.z, P[seen].astype(np.float32), C[seen].astype(np.float32), 1.0, 2.6, c.m, c.m, c.px)
        c.show(ink, cy)
        ink.c.drawCircle(MID, cy, px + 1, pen(ICE, 2.5, 0.5))
        ink.q.drawCircle(MID, cy, px, pen(ICE, 9, 0.35))
        k = ease(t, 2.3, 0.5)
        self.ring(ink, cam, CALM, lerp(0.34, 0.12, ease(t, 2.3, 0.7)) + 0.012 * math.sin(self.now * 6), AMB, k, 1.01, px=px, cy=cy)
        x, y, _ = self.spot(cam, CALM, 1.01, px, cy)
        ink.dot(x, y, 9 * k, AMB, k)
        self.say(ink, EARTH, EARTH + 2.3, "Wind is hair on the Earth.")
        ink.tex(r"\mathrm{sideways\ wind}\ =\ 0", MID, 1270, 84, AMB, k, ease(t, 2.4, 0.9))
        self.say(ink, EARTH + 2.3, END + 0.2, "So right now, somewhere, it is still.")

    # ---- the theorem, and the ball springs back to how it started
    def end(self, ink, u, t):
        up = ease(t, STOP - END - 1.25, 0.9)
        cam = camera(0.35 - 0.12 * (STOP - self.now) * 0.5, 0.24)
        p = unit(np.array([0.12, 0.2, 1.0])) @ cam
        lag = 0.25 * (ROOTS @ cam[0] + 1) / 2
        comb = 1 - np.clip(up * 1.25 - lag, 0, 1)
        self.head(ink, cam, unit(p + 1e-3 * cam[0]), unit(p - 1e-3 * cam[0]), 0.9 + 0.55 * t * (1 - 0.3 * up), comb, tight=0.3)
        k = 1 - ease(t, STOP - END - 0.8, 0.6)
        ink.tex(r"\mathbf{v}\ \mathrm{continuous},\quad\mathbf{v}(x)\cdot x\,=\,0\ \ \mathrm{on}\ S^2", MID, 1225, 58, WHITE, k, ease(t, 0.3, 1.1))
        ink.tex(r"\Longrightarrow\ \ \mathbf{v}(p)\,=\,0\quad\mathrm{for\ some}\ p", MID, 1330, 64, AMB, k, ease(t, 1.3, 1.1))
        self.say(ink, END + 0.1, STOP - 0.6, "The hairy ball theorem", 1460, 74)

    # ---- sound: calm music, soft notes when something lands
    def sounds(self, m):
        m.whoosh(COMB + 0.3, 0.10)
        m.whoosh(COMB + 1.6, 0.08)
        m.whoosh(RING + 0.7, 0.08)
        m.whoosh(STOP - 1.3, 0.10)
        for t, hz in ((5.8, 523.3), (WALK1 + 2.6, 659.3), (AGAIN + 2.0, 523.3), (AGAIN + 2.25, 659.3), (PUSH + 1.6, 440), (WALK2 + 1.7, 659.3), (WALK2 + 2.6, 784),
                      (TOTAL + 0.9, 880), (RING + 2.4, 784), (EARTH + 2.4, 523.3), (END + 1.5, 659.3)):
            m.add(t, m.tone(hz, 1.6, 3.2, (1, 0.3, 0.1)), 0.10)

    def thumbnail(self, out):
        ink = self.ink = K_ink()
        self.now = 7.0
        ink.begin()
        cam = camera(0.95, 0.62)
        z = np.array([0, 0, 1.0])
        self.head(ink, cam, z, -z, 0, np.ones(N), 0.3, 440, cy=1010)
        self.ring(ink, cam, z, 0.42, AMB, 1, 1.13, px=440, cy=1010, w=9)
        ink.end()
        for s, y, size, col in (("You can't", 225, 190, WHITE), ("comb this.", 405, 190, WHITE), ("Maths proves it.", 1610, 128, AMB)):
            f = serif(size)
            x = MID - f.measureText(s) / 2
            ink.c.drawString(s, x, y, f, pen(BG, 26, 0.8))
            ink.c.drawString(s, x, y, f, fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 95)


def K_ink():
    import piston_function as A
    return A.Ink()


def mix_amb(k):
    from piston_function import mix
    return mix(WHITE, AMB, k)


def slide(a, b, k):
    """From a to b round the ball."""
    w = math.acos(max(-1, min(1, float(a @ b))))
    return unit(a * math.sin((1 - k) * w) + b * math.sin(k * w)) if w > 1e-4 else b


if __name__ == "__main__":
    Film.main()
