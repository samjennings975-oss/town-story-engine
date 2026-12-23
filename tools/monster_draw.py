"""Drawing tools made for "Symmetry and the Monster": clouds of hundreds of thousands of glowing points, a globe, glass shapes that turn
through their symmetries, a twisting puzzle cube, shaded balls, and the tiled disc of the j-function. They draw on the Ink of piston_function.py."""
import functools
import itertools
import math
import os

import numpy as np
import skia
from numba import njit
from PIL import Image

import short_kit as K
from piston_function import AMB, BG, GREY, ICE, ROSE, WHITE, arr, ease, fill, lerp, mix, pen, poly

PI, W, H, MID = math.pi, 1920, 1080, 960
VIO, MINT = 0xB08CFF, 0x7FE8B8
FIVE = (AMB, ICE, ROSE, MINT, VIO)
EIGHT = (WHITE, 0xFFC163, 0xFF9A5C, 0xFF6C93, 0xB08CFF, 0x6E9BFF, 0x5FD6E8, 0x7FE8B8)


# ------------------------------------------------------------------ clouds of points
@njit(fastmath=True, cache=True)
def _splat(buf, x, y, c, w):
    h, wd = buf.shape[0], buf.shape[1]
    for i in range(len(x)):
        a, b = x[i], y[i]
        if a < 1 or b < 1 or a >= wd - 2 or b >= h - 2:
            continue
        ix, iy = int(a), int(b)
        fx, fy = a - ix, b - iy
        for dy, wy in ((0, 1 - fy), (1, fy)):
            for dx, wx in ((0, 1 - fx), (1, fx)):
                k = wx * wy * w[i]
                for q in range(3):
                    buf[iy + dy, ix + dx, q] += c[i, q] * k


@njit(fastmath=True, cache=True)
def _soft(buf, x, y, c, w, size):
    """Like _splat, but every point is a soft round spot."""
    h, wd, r = buf.shape[0], buf.shape[1], int(2 * size + 1)
    for i in range(len(x)):
        a, b = x[i], y[i]
        if a < r + 1 or b < r + 1 or a >= wd - r - 2 or b >= h - r - 2:
            continue
        ix, iy = int(a + 0.5), int(b + 0.5)
        for v in range(iy - r, iy + r + 1):
            for u in range(ix - r, ix + r + 1):
                k = w[i] * math.exp(-((u - a) ** 2 + (v - b) ** 2) / (size * size))
                for q in range(3):
                    buf[v, u, q] += c[i, q] * k


@njit(fastmath=True, cache=True)
def _develop(buf, gain, out):
    for y in range(buf.shape[0]):
        for x in range(buf.shape[1]):
            r, g, b = buf[y, x, 0], buf[y, x, 1], buf[y, x, 2]
            if r + g + b <= 1e-5:
                out[y, x] = 0
                continue
            m = max(r, g, b)
            hot = max(0.0, m * gain - 1.2) * 0.10                 # the brightest spots turn white
            r, g, b = (255 * (1 - math.exp(-gain * r - hot)), 255 * (1 - math.exp(-gain * g - hot)), 255 * (1 - math.exp(-gain * b - hot)))
            out[y, x, 0], out[y, x, 1], out[y, x, 2], out[y, x, 3] = r, g, b, max(r, g, b)


_buf = {}


def cloud(ink, P, col, gain, a=1.0, glow=0.5, weight=None, size=0):
    """P: n x 2 places on the screen. col: n x 3 (0 to 255) or one colour."""
    if a < 0.004 or not len(P):
        return
    if not _buf:
        _buf["a"], _buf["b"] = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 4), np.uint8)
    b, out = _buf["a"], _buf["b"]
    b[:] = 0
    P = np.asarray(P, np.float32)
    c = np.broadcast_to(arr(col) / 255, (len(P), 3)).astype(np.float32) if np.isscalar(col) else col
    w = np.ones(len(P), np.float32) if weight is None else np.asarray(weight, np.float32)
    if size:
        _soft(b, P[:, 0], P[:, 1], c, w, size)
    else:
        _splat(b, P[:, 0], P[:, 1], c, w)
    _develop(b, gain * a, out)
    img = skia.Image.fromarray(out.copy(), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    ink.c.drawImage(img, 0, 0)
    if glow:
        ink.q.drawImage(img, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(Alphaf=min(1, glow)))


def ramp(k, stops):
    """0..1 -> colours (0..1), n x 3."""
    p = np.linspace(0, 1, len(stops))
    return np.stack([np.interp(k, p, [arr(s)[i] / 255 for s in stops]) for i in range(3)], -1).astype(np.float32)


# ------------------------------------------------------------------ the globe (map: assets/maps, Natural Earth, public domain)
@njit(fastmath=True, cache=True)
def _globe(out, px, spin, land):
    h, w = land.shape
    n = out.shape[0]
    for y in range(n):
        for x in range(n):
            X, Y = (x + 0.5 - n / 2) / px, (n / 2 - y - 0.5) / px
            r = X * X + Y * Y
            if r >= 1:
                continue
            Z = math.sqrt(1 - r)
            t = 0.35
            Y2, Z2 = Y * math.cos(t) + Z * math.sin(t), Z * math.cos(t) - Y * math.sin(t)
            u = (math.atan2(X, Z2) + spin) / (2 * math.pi) * w
            v = min(h - 1.001, max(0.0, (0.5 - math.asin(max(-1.0, min(1.0, Y2))) / math.pi) * h - 0.5))
            i, j = int(v), int(math.floor(u))
            fu, fv = u - j, v - i
            q = ((land[i, j % w] * (1 - fu) + land[i, (j + 1) % w] * fu) * (1 - fv) + (land[i + 1, j % w] * (1 - fu) + land[i + 1, (j + 1) % w] * fu) * fv) / 255
            s = 0.12 + 0.88 * max(0.0, -0.5 * X + 0.45 * Y + 0.74 * Z)
            e, k = 4 * q * (1 - q), min(1.0, max(0.0, (q - 0.35) / 0.3))
            al = min(1.0, (1 - math.sqrt(r)) * px)
            rim = (1 - Z) ** 3 * 0.7
            for c, (sea, ground, coast) in enumerate(((16, 70, 156), (52, 120, 196), (104, 132, 230))):
                out[y, x, c] = min(255.0, ((sea + (ground - sea) * k) * s + coast * e * 0.5 * s + coast * rim)) * al
            out[y, x, 3] = 255 * al


@functools.lru_cache(None)
def land():
    return np.asarray(Image.open(os.path.join(K.ROOT, "assets", "maps", "land.png")).convert("L")).astype(np.float32)


@functools.lru_cache(8)
def globe_image(px, spin):
    out = np.zeros((2 * int(px) + 4,) * 2 + (4,), np.uint8)
    _globe(out, px, spin, land())
    return skia.Image.fromarray(out, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)


def globe(ink, x, y, px, spin, a=1.0):
    if a > 0.01:
        m = globe_image(px, spin)
        ink.c.drawImage(m, x - m.width() / 2, y - m.height() / 2, skia.SamplingOptions(), skia.Paint(Alphaf=a))
        ink.q.drawCircle(x, y, px, fill(0x3C78C8, 0.25 * a))


# ------------------------------------------------------------------ turning
def about(axis, ang):
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis)
    c, s, q = math.cos(ang), math.sin(ang), 1 - math.cos(ang)
    return np.array([[c + x * x * q, x * y * q - z * s, x * z * q + y * s], [y * x * q + z * s, c + y * y * q, y * z * q - x * s], [z * x * q - y * s, z * y * q + x * s, c + z * z * q]])


def axis_angle(M):
    ang = math.acos(max(-1, min(1, (np.trace(M) - 1) / 2)))
    if ang < 1e-6:
        return np.array([0, 0, 1.0]), 0.0
    if ang > PI - 1e-4:
        S = (M + np.eye(3)) / 2
        i = int(np.argmax(np.diag(S)))
        return S[i] / np.linalg.norm(S[i]), ang
    return np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]) / (2 * math.sin(ang)), ang


class Turner:
    """A solid that goes from one of its symmetries to the next. walk: which ones, times: when each turn starts."""

    def __init__(self, G, perms, walk, times, secs):
        self.G, self.perms, self.walk, self.times, self.secs = G, perms, walk, times, secs

    def at(self, t):
        """rotation matrix, shuffle before, shuffle after, how far between them, how many turns done"""
        n = sum(q <= t for q in self.times)
        a, b = self.walk[max(0, n - 1)], self.walk[min(n, len(self.walk) - 1)] if n else self.walk[0]
        k = ease(t, self.times[n - 1], self.secs[n - 1] if isinstance(self.secs, list) else self.secs) if n else 0
        ax, ang = axis_angle(self.G[b] @ self.G[a].T)
        return about(ax, ang * k) @ self.G[a], self.perms[a], self.perms[b], k, n


def tour(G, angle, count, seed=0):
    """A walk that starts at "do nothing", never repeats, and always turns by the given angle."""
    n, rng = len(G), np.random.default_rng(seed)
    near = [[j for j in range(n) if abs(axis_angle(G[j] @ G[i].T)[1] - angle) < 1e-3] for i in range(n)]
    start = int(np.argmin([np.abs(M - np.eye(3)).max() for M in G]))
    near = [list(rng.permutation(q)) for q in near]
    path, seen = [start], {start}

    def go():
        if len(path) == count:
            return True
        for j in sorted((j for j in near[path[-1]] if j not in seen), key=lambda j: sum(q not in seen for q in near[j])):
            path.append(j)
            seen.add(j)
            if go():
                return True
            seen.remove(path.pop())
        return False
    assert go()
    return [int(q) for q in path]


VIEWM = about((1, 0, 0), 0.42) @ about((0, 1, 0), -0.5)           # x right, y up, z towards us


def seen(P, x, y, px, dist=5.0, view=VIEWM):
    """3D points -> screen places and depth (big is near)."""
    q = np.asarray(P) @ view.T
    k = px * dist / (dist - q[..., 2])
    return np.stack([x + q[..., 0] * k, y - q[..., 1] * k], -1), q[..., 2]


def wire(ink, P, edges, x, y, px, col, w=5, a=1.0, glow=0.5, dist=5.0, back=0.35, view=VIEWM):
    S, z = seen(P, x, y, px, dist, view)
    zz = np.abs(z).max() + 1e-6
    for i, j in sorted(edges, key=lambda e: z[e[0]] + z[e[1]]):
        k = 0.5 + 0.25 * (z[i] + z[j]) / zz
        ink.line([S[i], S[j]], col, w * (0.6 + 0.6 * k), a * lerp(back, 1, k), glow)


def faces(ink, P, F, x, y, px, col, a, dist=5.0, view=VIEWM):
    S, z = seen(P, x, y, px, dist, view)
    for f in F:
        ink.c.drawPath(poly(S[f], True), fill(col, a))


CUBE = np.array(list(itertools.product((-1, 1), repeat=3)), float)
CUBE_E = [(i, j) for i in range(8) for j in range(i) if np.abs(CUBE[i] - CUBE[j]).sum() == 2]
CUBE_F = [[i for i in q] for q in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5))]
TESS = np.array(list(itertools.product((-1, 1), repeat=4)), float)
TESS_E = [(i, j) for i in range(16) for j in range(i) if np.abs(TESS[i] - TESS[j]).sum() == 2]


# ------------------------------------------------------------------ a twisting puzzle cube, in our own colours
class Puzzle:
    COL = (ROSE, 0xFF9A5C, WHITE, AMB, MINT, ICE)

    def __init__(self, moves=40, seed=3):
        rng = np.random.default_rng(seed)
        self.C = np.array(list(itertools.product((-1, 0, 1), repeat=3)), float)
        self.states, last = [(self.C.copy(), np.repeat(np.eye(3)[None], 27, 0))], -1
        self.moves = []
        for _ in range(moves):
            ax = int(rng.choice([q for q in range(3) if q != last]))
            m = (ax, int(rng.choice((-1, 1))), int(rng.choice((-1, 1))))
            last = ax
            self.moves.append(m)
            self.states.append(self.turn(self.states[-1], m, 1.0))

    @staticmethod
    def turn(state, m, k):
        C, R = state
        M = about(np.eye(3)[m[0]], m[2] * k * PI / 2)
        on = np.abs(C[:, m[0]] - m[1]) < 0.1
        C2, R2 = C.copy(), R.copy()
        C2[on], R2[on] = C[on] @ M.T, M @ R[on]
        return C2, R2

    def draw(self, ink, n, k, spin, x, y, px, a=1.0, burst=0.0):
        """After n moves and a part k of the next one. burst pushes the little cubes apart."""
        C, R = self.turn(self.states[n], self.moves[n], k)
        view = VIEWM @ about((0, 1, 0), spin)
        depth = (C @ view.T)[:, 2]
        for i in np.argsort(depth):
            for ax, s in itertools.product(range(3), (-1, 1)):
                nrm = np.zeros(3)
                nrm[ax] = s
                u, v = np.eye(3)[(ax + 1) % 3], np.eye(3)[(ax + 2) % 3]
                c = C[i] * (1 + burst)
                q = np.array([nrm * 0.5 + (p * u + r * v) * 0.5 for p, r in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) @ R[i].T + c
                S, z = seen(q, x, y, px, 11, view)
                if (S[1, 0] - S[0, 0]) * (S[2, 1] - S[0, 1]) - (S[1, 1] - S[0, 1]) * (S[2, 0] - S[0, 0]) > 0 if s > 0 else (S[1, 0] - S[0, 0]) * (S[2, 1] - S[0, 1]) - (S[1, 1] - S[0, 1]) * (S[2, 0] - S[0, 0]) < 0:
                    continue
                ink.c.drawPath(poly(S, True), fill(0x05070D, a))
                if self.C[i][ax] == s:
                    m = S.mean(0)
                    lit = 0.62 + 0.38 * max(0, float((view @ R[i] @ nrm) @ np.array([-0.35, 0.65, 0.68])))
                    col = mix(0, self.COL[2 * ax + (s > 0)], lit)
                    p = poly(m + (S - m) * 0.80, True)
                    ink.c.drawPath(p, fill(col, a))
                    ink.c.drawPath(p, pen(col, px * 0.07, a))
                    ink.q.drawPath(p, fill(col, 0.12 * a))


# ------------------------------------------------------------------ shaded balls
def ball(ink, x, y, r, col, a=1.0, glow=0.15):
    if a < 0.01 or r < 0.5:
        return
    g = skia.GradientShader.MakeTwoPointConical(skia.Point(x - r * 0.35, y - r * 0.4), r * 0.05, skia.Point(x, y), r, [skia.Color(*(int(q) for q in arr(mix(col, WHITE, 0.55)))), skia.Color(*(int(q) for q in arr(col))), skia.Color(*(int(q) for q in arr(mix(col, BG, 0.78))))], [0, 0.45, 1])
    ink.c.drawCircle(x, y, r, skia.Paint(Shader=g, AntiAlias=True, Alphaf=a))
    if glow:
        ink.q.drawCircle(x, y, r, fill(col, a * glow))


def twelve():
    """Where 12 balls sit when they all touch one in the middle (distance 2 for balls of size 1)."""
    return np.array([v for v in itertools.product((-1, 0, 1), repeat=3) if sum(map(abs, v)) == 2], float) * math.sqrt(2)


# ------------------------------------------------------------------ the disc tiled by the j-function
@njit(fastmath=True, cache=True)
def _tiles(out, cr, ci, half, a, b, th, warm, cool, line, sub):
    """Every spot of the disc is moved to the top half plane and folded back into one tile. Colour: which way round the folded tile is, and how deep.
    cr, ci, half: the window. (a, b): a slide of the whole disc (Moebius), th: a turn."""
    h, w = out.shape[0], out.shape[1]
    px = 2 * half / h
    ct, st = math.cos(th), math.sin(th)
    for y in range(h):
        for x in range(w):
            R = G = B = A = 0.0
            for s in range(sub):
                ox, oy = (0.25 + 0.5 * (s % 2), 0.25 + 0.5 * (s // 2)) if sub > 1 else (0.5, 0.5)
                zr, zi = cr + (x + ox - w / 2) * px, ci - (y + oy - h / 2) * px
                rr = zr * zr + zi * zi
                if rr >= 0.999999:
                    continue
                zr, zi = zr * ct - zi * st, zr * st + zi * ct
                nr, ni, dr, di = zr + a, zi + b, 1 + a * zr + b * zi, a * zi - b * zr
                d = dr * dr + di * di
                zr, zi = (nr * dr + ni * di) / d, (ni * dr - nr * di) / d
                # disc -> half plane, the middle of the disc goes to i:  i (1 + z) / (1 - z)
                d = (1 - zr) ** 2 + zi * zi
                p, q = -2 * zi / d, (1 - zr * zr - zi * zi) / d
                n = 0
                for _ in range(60):
                    p -= math.floor(p + 0.5)
                    m = p * p + q * q
                    if m >= 1:
                        break
                    p, q = -p / m, q / m
                    n += 1
                flip = p > 0
                # hyperbolic distance to the nearest side of the half tile -> thickness on the screen
                e1 = abs(p) / q
                e2 = (0.5 - abs(p)) / q
                e3 = (p * p + q * q - 1) / (2 * q)
                e = min(e1, e2, e3)
                dens = 2 / (1 - min(rr, 0.9999999)) * px          # hyperbolic size of a pixel
                wide = 0.5 / q / dens                             # how many pixels wide this half tile is
                l = max(0.0, 1 - e / max(0.014, 1.1 * dens)) * min(1.0, 0.35 / dens) * min(1.0, wide / 14)
                k = 0.30 + 0.70 * math.exp(-0.16 * n)
                far = min(1.0, 0.8 / dens) * min(1.0, wide / 3)
                sh = (0.42 + 0.4 * min(1.0, q / 2.2)) * k
                c0 = warm if flip else cool
                f = sh * far + 0.36 * k * (1 - far)
                R += c0[0] * f * (1 - l) + line[0] * l
                G += c0[1] * f * (1 - l) + line[1] * l
                B += c0[2] * f * (1 - l) + line[2] * l
                A += 1
            if A:
                out[y, x, 0], out[y, x, 1], out[y, x, 2], out[y, x, 3] = min(255.0, R / sub), min(255.0, G / sub), min(255.0, B / sub), 255 * A / sub


def disc(ink, box, c=(0.0, 0.0), half=1.02, slide=(0.0, 0.0), th=0.0, a=1.0, glow=0.35, sub=1):
    """The tiled disc in box = (left, top, width, height)."""
    if a < 0.01:
        return
    out = np.zeros((box[3], box[2], 4), np.uint8)
    _tiles(out, c[0], c[1], half, slide[0], slide[1], th, arr(0xE8973A).astype(float), arr(0x24528F).astype(float), arr(0xFFF1D6).astype(float), sub)
    m = skia.Image.fromarray(out, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    ink.c.drawImage(m, box[0], box[1], skia.SamplingOptions(), skia.Paint(Alphaf=a))
    if glow:
        ink.q.drawImage(m, box[0], box[1], skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(Alphaf=glow * a))
