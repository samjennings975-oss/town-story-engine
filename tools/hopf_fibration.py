"""The Hopf fibration without a word spoken: a 1080x1920, 60 fps maths Short in the serious style, no people, no narrator.

    python tools/hopf_fibration.py out.mp4                     the whole video
    python tools/hopf_fibration.py --stills 2,9.5,20 dir       a few frames, by seconds
    python tools/hopf_fibration.py --thumbnail thumb.jpg
    python tools/hopf_fibration.py --check                     tests the maths the pictures claim

Every ring is calculated. A point of the 3-sphere (the surface of a ball in 4D) is a pair of complex numbers with
|z1|^2 + |z2|^2 = 1. Hopf's map h(z1, z2) = (2 z1 conj(z2), |z1|^2 - |z2|^2) sends it to a point of an ordinary sphere. Everything
that lands on one point of the sphere is a circle, {e^it (z1, z2)}. Stereographic projection carries the circles from 4D into our
space, where they stay circles, except the one through the projection point, which becomes a straight line. Any two of them are
linked exactly once, and together they fill the space (with one extra point at infinity) without touching.
In 4D all the rings are the same size, because each is a great circle.
Source: H. Hopf, "Ueber die Abbildungen der dreidimensionalen Sphaere auf die Kugelflaeche", Math. Annalen 104 (1931), 637-665.
"""
import math
import os
import sys

import numpy as np
import skia
from numba import njit

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import short_kit as K
from piston_function import AMB, BG, GREY, ICE, MID, PI, WHITE, Ink, arr, ease, fill, lerp, pen, rgb, serif, window

W, HH, SS = 1080, 1500, 2                                         # the rings are drawn twice as big, then shrunk, for smooth edges
SEG = 220                                                         # straight pieces in one ring
LIGHT = np.array([-0.45, 0.62, 0.64]) / np.linalg.norm([-0.45, 0.62, 0.64])
BALL_Y, BALL_R = 1232, 122


# ------------------------------------------------------------------ the maths
def fibres(n, seg=SEG):
    """The ring in space over each point n of the sphere: n x (seg + 1) x 3. Points are evenly spaced along each ring."""
    n = np.atleast_2d(n)
    eta, phi = np.arccos(np.clip(n[:, 2], -1, 1)) / 2, np.arctan2(n[:, 1], n[:, 0])
    a, b = np.cos(eta)[:, None], np.sin(eta)[:, None]
    k = np.sqrt(np.maximum(1 - b, 1e-5) / (1 + b))
    s = np.linspace(-PI, PI, seg + 1)[None]
    t = PI / 2 + 2 * np.arctan2(k * np.sin(s / 2), np.cos(s / 2))
    x4 = np.minimum(b * np.sin(t), 1 - 1e-7)
    return np.stack([a * np.cos(t + phi[:, None]), a * np.sin(t + phi[:, None]), b * np.cos(t)], -1) / (1 - x4)[..., None]


def hopf(p):
    """A point of space -> back up to the 3-sphere -> the point of the sphere it belongs to."""
    q = (p ** 2).sum(-1)
    x, x4 = 2 * p / (q + 1)[..., None], (q - 1) / (q + 1)
    z1, z2 = x[..., 0] + 1j * x[..., 1], x[..., 2] + 1j * x4
    w = 2 * z1 * np.conj(z2)
    return np.stack([w.real, w.imag, abs(z1) ** 2 - abs(z2) ** 2], -1)


def linking(P, Q):
    """Gauss's integral: how many times closed curve P goes round closed curve Q."""
    p, q, dp, dq = (P[1:] + P[:-1]) / 2, (Q[1:] + Q[:-1]) / 2, np.diff(P, axis=0), np.diff(Q, axis=0)
    r = p[:, None] - q[None]
    return (np.cross(dp[:, None], dq[None]) * r).sum(-1).__truediv__(np.linalg.norm(r, axis=-1) ** 3).sum() / (4 * PI)


def at(colat, lon):
    colat, lon = np.broadcast_arrays(np.asarray(colat, float), np.asarray(lon, float))
    return np.stack([np.sin(colat) * np.cos(lon), np.sin(colat) * np.sin(lon), np.cos(colat)], -1)


def tilt(n, ang, axis=0):
    c, s = math.cos(ang), math.sin(ang)
    i, j = (1, 2) if axis == 0 else (2, 0)
    m = n.copy()
    m[:, i], m[:, j] = c * n[:, i] - s * n[:, j], s * n[:, i] + c * n[:, j]
    return m


def colour(n):
    """Each point of the ball has its own colour: hue goes round, light to deep goes top to bottom (even steps to the eye, OKLCH)."""
    h = np.arctan2(n[:, 1], n[:, 0]) + 0.6
    L, C = 0.72 + 0.10 * n[:, 2], 0.135 * (0.35 + 0.65 * np.sqrt(np.clip(1 - n[:, 2] ** 2, 0, 1)))
    a, b = C * np.cos(h), C * np.sin(h)
    l, m, s = (L + 0.3963 * a + 0.2158 * b) ** 3, (L - 0.1056 * a - 0.0639 * b) ** 3, (L - 0.0895 * a - 1.2915 * b) ** 3
    v = np.stack([4.0767 * l - 3.3077 * m + 0.2310 * s, -1.2685 * l + 2.6098 * m - 0.3413 * s, -0.0042 * l - 0.7034 * m + 1.7076 * s], -1)
    v = np.clip(v, 0, 1)
    return 255 * np.where(v < 0.0031, 12.92 * v, 1.055 * v ** (1 / 2.4) - 0.055)


# ------------------------------------------------------------------ drawing the rings as solid tubes, nearest on top
@njit(fastmath=True, cache=True)
def tubes(rgb, zb, P, R, C, cx, cy, px, D, L, bg, f0, f1):
    """P: rings x points x 3 (right, up, towards you). D: how far away the camera is. Distance fades into the background."""
    H, W = zb.shape
    near = 1.3
    for i in range(P.shape[0]):
        for j in range(P.shape[1] - 1):
            za, zc = D - P[i, j, 2], D - P[i, j + 1, 2]
            if za < near or zc < near:
                continue
            wa, wb = 1 / za, 1 / zc
            ax, ay, bx, by = cx + px * D * P[i, j, 0] * wa, cy - px * D * P[i, j, 1] * wa, cx + px * D * P[i, j + 1, 0] * wb, cy - px * D * P[i, j + 1, 1] * wb
            ga, gb = min(1.0, (za - near) / 2.2), min(1.0, (zc - near) / 2.2)        # thinner as it passes the camera
            ra, rb = px * D * R[i, j] * wa * ga, px * D * R[i, j + 1] * wb * gb
            m = max(ra, rb) * 1.1
            if m < 0.3 or max(ax, bx) + m < 0 or min(ax, bx) - m > W or max(ay, by) + m < 0 or min(ay, by) - m > H:
                continue
            x0, x1 = max(0, int(min(ax, bx) - m)), min(W - 1, int(max(ax, bx) + m + 1))
            y0, y1 = max(0, int(min(ay, by) - m)), min(H - 1, int(max(ay, by) + m + 1))
            dx, dy = bx - ax, by - ay
            LL = dx * dx + dy * dy + 1e-9
            fog = min(1.0, max(0.0, (0.5 * (za + zc) - f0) / (f1 - f0)))
            fog = 1 - fog * fog * (3 - 2 * fog) * 0.96
            # the exact place each line of sight meets this piece: a tapering tube with a ball at each end, so there are no seams
            r0, r1 = R[i, j] * ga, R[i, j + 1] * gb
            Ax, Ay, Az = P[i, j, 0], P[i, j, 1], P[i, j, 2] - D
            Tx, Ty, Tz = P[i, j + 1, 0] - Ax, P[i, j + 1, 1] - Ay, P[i, j + 1, 2] - D - Az
            TT = Tx * Tx + Ty * Ty + Tz * Tz + 1e-12
            TA, AA = Tx * Ax + Ty * Ay + Tz * Az, Ax * Ax + Ay * Ay + Az * Az
            N = P.shape[1] - 1                                    # the ring's direction at both ends, for smooth shading
            g, f = (j - 1) % N, (j + 2) if j + 2 <= N else 1
            Ux, Uy, Uz = P[i, j + 1, 0] - P[i, g, 0], P[i, j + 1, 1] - P[i, g, 1], P[i, j + 1, 2] - P[i, g, 2]
            Vx, Vy, Vz = P[i, f, 0] - P[i, j, 0], P[i, f, 1] - P[i, j, 1], P[i, f, 2] - P[i, j, 2]
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    s = min(1.0, max(0.0, ((x - ax) * dx + (y - ay) * dy) / LL))
                    ex, ey = x - ax - s * dx, y - ay - s * dy
                    if ex * ex + ey * ey > 1.3 * m * m + 2:
                        continue
                    u, v = (x - cx) / (px * D), (cy - y) / (px * D)
                    uu, ua, ut = u * u + v * v + 1, u * Ax + v * Ay - Az, u * Tx + v * Ty - Tz
                    q, hit = 1e9, 0.0
                    al, be = r0 - (r1 - r0) * TA / TT, (r1 - r0) * ut / TT
                    a, b, c = uu - ut * ut / TT - be * be, ua - ut * TA / TT + al * be, AA - TA * TA / TT - al * al
                    h = b * b - a * c
                    if h >= 0 and a > 1e-9:
                        k = (b - math.sqrt(h)) / a
                        w = (k * ut - TA) / TT
                        if 0 <= w <= 1:
                            q, hit = k, w
                    if q > 1e8:
                        for e in (0.0, 1.0):
                            b = ua + e * ut
                            h = b * b - uu * (AA + 2 * e * TA + e * TT - (r0 + e * (r1 - r0)) ** 2)
                            if h >= 0:
                                k = (b - math.sqrt(h)) / uu
                                if k < q:
                                    q, hit = k, e
                    if q > 1e8 or q <= 0 or 1 / q <= zb[y, x]:
                        continue
                    zb[y, x] = 1 / q
                    nx, ny, nz = q * u - Ax - hit * Tx, q * v - Ay - hit * Ty, -q - Az - hit * Tz
                    gx, gy, gz = Ux + hit * (Vx - Ux), Uy + hit * (Vy - Uy), Uz + hit * (Vz - Uz)
                    k = (nx * gx + ny * gy + nz * gz) / (gx * gx + gy * gy + gz * gz + 1e-12)
                    nx, ny, nz = nx - k * gx, ny - k * gy, nz - k * gz
                    k = 1 / math.sqrt(nx * nx + ny * ny + nz * nz + 1e-12)
                    nx, ny, nz = nx * k, ny * k, nz * k
                    face = min(1.0, max(0.0, (nz - nx * u - ny * v) / math.sqrt(uu)))
                    lit = max(0.0, nx * L[0] + ny * L[1] + nz * L[2])
                    hl = max(0.0, nx * L[0] * 0.55 + ny * L[1] * 0.55 + nz * (L[2] + 1) * 0.55) ** 40
                    e = (0.24 + 0.88 * lit) * (0.30 + 0.70 * face)
                    for c3 in range(3):
                        rgb[y, x, c3] = bg[c3] + (min(255.0, C[i, c3] * e + 150 * hl) - bg[c3]) * fog


@njit(fastmath=True, cache=True)
def disc(rgb, zb, cam, cx, cy, px, D, col, a, rad):
    """A see-through soap film across the ring that lies flat (z = 0, radius 1)."""
    H, W = zb.shape
    for y in range(H):
        for x in range(W):
            u, v = (x - cx) / (px * D), (cy - y) / (px * D)
            # a point at depth q from the camera: right = u q, up = v q, towards = D - q; its height must be 0
            k = u * cam[0, 2] + v * cam[1, 2] - cam[2, 2]
            if abs(k) < 1e-6:
                continue
            q = -D * cam[2, 2] / k
            if q <= 0 or 1 / q < zb[y, x]:
                continue
            X = u * q * cam[0, 0] + v * q * cam[1, 0] + (D - q) * cam[2, 0]
            Y = u * q * cam[0, 1] + v * q * cam[1, 1] + (D - q) * cam[2, 1]
            r = math.sqrt(X * X + Y * Y)
            if r < rad:
                b = a * (0.55 + 0.45 * r * r)
                if zb[y, x] < 0:
                    zb[y, x] = 0
                    for c in range(3):
                        rgb[y, x, c] = 9
                for c in range(3):
                    rgb[y, x, c] += (col[c] - rgb[y, x, c]) * b


@njit(fastmath=True, cache=True)
def shrink(rgb, zb):
    """Twice-size picture -> normal size, with see-through edges."""
    h, w = zb.shape[0] // 2, zb.shape[1] // 2
    out = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            n = 0
            r = g = b = 0.0
            for i in range(2):
                for j in range(2):
                    if zb[2 * y + i, 2 * x + j] >= 0:
                        n += 1
                        r += rgb[2 * y + i, 2 * x + j, 0]
                        g += rgb[2 * y + i, 2 * x + j, 1]
                        b += rgb[2 * y + i, 2 * x + j, 2]
            if n:
                out[y, x, 0], out[y, x, 1], out[y, x, 2], out[y, x, 3] = int(r / 4), int(g / 4), int(b / 4), n * 255 // 4
    return out


def camera(az, el):
    f = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    r = np.array([-math.sin(az), math.cos(az), 0.0])
    return np.stack([r, np.cross(f, r), f])


# ------------------------------------------------------------------ which dots are used, and so which rings are seen
def evenly(n):
    k = np.arange(n) + 0.5
    return at(np.arccos(1 - 2 * k / n), k * PI * (3 - math.sqrt(5)))


def bands(colats, count, span=2 * PI, start=0.0):
    return np.concatenate([at(c, start + span * np.arange(max(6, int(count * math.sin(c)))) / max(6, int(count * math.sin(c)))) for c in colats])


OPEN = bands((0.62, 1.12, 1.62), 26)                              # the picture it starts and ends on
CIRCLE = 40
NEST = (0.42, 0.80, 1.20, 1.60, 2.02)
MANY = evenly(300)

ONE, TWO, LOOP, SLIDE, NESTED, ALL, FOUR, END, STOP = 3.4, 8.0, 13.4, 17.6, 23.0, 28.4, 33.6, 39.8, 45.0


class Film(K.Serious):
    START = STOP
    MASTER = "loudnorm=I=-20:TP=-2"                               # quiet: there is no voice to sit under

    def __init__(self):
        super().__init__()
        self.dur = STOP
        self.cuts = [(0, STOP, "film")]

    def __getstate__(self):
        return {k: v for k, v in super().__getstate__().items() if k not in ("rgb3", "z3")}

    # ---- words
    def say(self, ink, a, b, s, y=1450, size=66, col=WHITE):
        k = window(self.now, a + 0.25, b - 0.05, 0.4) if a > 0 else 1 - ease(self.now, b - 0.25, 0.4)
        ink.text(s, MID, y, min(size, size * 960 / serif(size).measureText(s)), col, k)

    # ---- the dots at this moment: places on the ball, colours, thickness 0..1
    def dots(self, t):
        sets = []

        def use(n, w, col=None, thick=1.0):
            w = np.broadcast_to(np.asarray(w, float), (len(n),))
            if w.max() > 0.02:
                sets.append((n, colour(n) if col is None else col, w, np.full(len(n), thick)))
        wave = lambda n, a, d=0.5, spread=0.9: np.array([ease(t, a + spread * i / max(1, n - 1), d) for i in range(n)])
        # the start and the end are the same picture, rolling
        if t < ONE + 1.6 or t > END - 1.4:
            n = tilt(OPEN, 2 * PI * 4 * t / STOP)
            w = 1 - wave(len(n), ONE - 0.5) if t < END - 1.4 else wave(len(n), END - 0.6)
            use(n, w, colour(OPEN), 1.15)
        # one dot, which walks up to the top of the ball
        k = ease(t, ONE + 1.7, 2.6)
        az = 2 * PI * t / STOP + 0.5                                # the camera's place, so the dots stay on the side we see
        a = at(1.15 * (1 - k), az + 1.5 - 0.5 * ease(t, ONE + 0.4, 2.8))[None]
        use(a, ease(t, ONE - 0.1, 0.8) * (1 - ease(t, LOOP - 0.3, 0.6)), arr(ICE)[None].astype(float), 1.9)
        # a second dot, wandering all over
        s = max(0, t - TWO - 1.0)
        b = at(1.25 - 0.42 * math.sin(s * 1.5), az + 1.15 * math.cos(s * 0.9))[None]
        self.b = b
        use(b, ease(t, TWO, 0.8) * (1 - ease(t, LOOP - 0.3, 0.6)), arr(AMB)[None].astype(float), 1.9)
        # a circle of dots, slid up and down the ball
        c = 1.2 - 0.80 * window(t, SLIDE + 0.9, SLIDE + 2.7, 1.5) + 0.75 * window(t, SLIDE + 2.7, SLIDE + 4.7, 1.5)
        lon = 2 * PI * np.arange(CIRCLE) / CIRCLE
        n = at(c, lon)
        gap = np.where(lon < 4.05, 1.0, 1 - ease(t, NESTED - 0.2, 0.9))    # opens up so the ones inside can be seen
        use(n, wave(CIRCLE, LOOP, 0.4, 2.0) * gap * (1 - ease(t, ALL + 0.3, 0.9)), None, 1.0)
        for q, c in enumerate(NEST):
            if c != 1.2:
                n = bands((c,), 40, 4.05)
                use(n, wave(len(n), NESTED + 0.6 + 0.75 * [2, 0, 9, 1, 3][q], 0.4, 0.7) * (1 - ease(t, ALL + 0.3, 0.9)))
        # dots everywhere, then the ball is rolled, which is a turn of the 4D ball
        r = 2 * PI * 0.75 * ease(t, FOUR + 0.2, END - FOUR + 0.6)
        w = wave(len(MANY), ALL + 0.2, 0.5, 2.4) * (1 - wave(len(MANY), END - 0.6, 0.5, 0.7))
        use(tilt(MANY, r), w, colour(MANY), 0.72)
        return [np.concatenate(q) for q in zip(*sets)]

    def film(self, ink, u, t):
        t = self.now
        big = max(1 - ease(t, ONE - 0.5, 1.6), ease(t, END - 0.8, 1.6))         # start and end fill the screen
        az = 2 * PI * t / STOP + 0.5
        el = 0.50 + 0.10 * math.sin(2 * PI * t / STOP) + 0.12 * window(t, TWO, LOOP, 1.5)
        zoom = 1 - 0.30 * window(t, SLIDE + 2.7, SLIDE + 4.7, 1.7) + 0.05 * window(t, NESTED + 1, FOUR, 2) + 0.55 * window(t, ONE + 0.3, LOOP - 0.3, 1.8) + 0.15 * window(t, LOOP, SLIDE + 1, 1.8)
        px, cy = lerp(172 * zoom, 205, big), lerp(590, 700, big)
        cam = camera(az, el)
        n, col, w, thick = self.dots(t)
        self.rings(ink, cam, n[w > 0.02], col[w > 0.02], (w * thick)[w > 0.02], px, cy, film=ease(t, TWO + 0.9, 0.8) * (1 - ease(t, LOOP - 0.6, 0.6)))
        # the bottom goes dark, for the ball and the words
        y0, y1 = lerp(985, 1080, big), lerp(1105, 1290, big)
        ink.c.drawRect(skia.Rect.MakeLTRB(0, y0, W, 1920), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [rgb(BG, 0), rgb(BG, 1)])))
        if big < 0.99:
            self.ball(ink, cam, n, col, w, thick, 1 - big)
        # where the second ring goes through the first
        k = ease(t, TWO + 1.5, 0.5) * (1 - ease(t, LOOP - 0.7, 0.5))
        if k > 0:
            e, f = math.acos(self.b[0, 2]) / 2, math.atan2(self.b[0, 1], self.b[0, 0])
            r = math.cos(e) / (1 + math.sin(e))                   # its one point inside the unit circle at height 0 (t = -90 degrees)
            q = cam @ np.array([r * math.sin(f), -r * math.cos(f), 0])
            m = px * self.D / (self.D - q[2])
            x, y = MID + m * q[0], cy - m * q[1]
            ink.c.drawCircle(x, y, 44, pen(WHITE, 5, k))
            ink.q.drawCircle(x, y, 44, pen(WHITE, 12, 0.6 * k))
        self.lettering(ink)

    D = 6.0

    def rings(self, ink, cam, n, col, w, px, cy, film=0.0, D=None):
        if not hasattr(self, "z3"):
            self.rgb3, self.z3 = np.zeros((HH * SS, W * SS, 3), np.float32), np.zeros((HH * SS, W * SS), np.float32)
        self.z3.fill(-1)
        P = fibres(n)
        far = (1 + (P ** 2).sum(-1)) / 2                          # how much the projection swells things here
        R = 0.034 * np.minimum(far, 5) ** 0.45 * w[:, None]
        D, bg = self.D, arr(BG) * 1.4
        P = (P @ cam.T).astype(np.float32)
        tubes(self.rgb3, self.z3, P, R.astype(np.float32), col.astype(np.float32), W * SS / 2, cy * SS, px * SS, D, LIGHT, bg, D - 0.8, D + 5.5)
        if film > 0.01:
            disc(self.rgb3, self.z3, cam, W * SS / 2, cy * SS, px * SS, D, arr(ICE), 0.26 * film, film)
        a = shrink(self.rgb3, self.z3)
        ink.c.drawImage(skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType, copy=False), 0, 0)
        ink.q.save()
        ink.q.scale(4, 4)
        s = np.ascontiguousarray(a[::4, ::4])
        ink.q.drawImage(skia.Image.fromarray(s, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType, copy=False), 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=0.20))
        ink.q.restore()

    def ball(self, ink, cam, n, col, w, thick, a):
        ink.push(a) if a < 0.99 else None
        c, R = ink.c, BALL_R
        g = skia.GradientShader.MakeRadial((MID - 0.4 * R, BALL_Y - 0.5 * R), 1.7 * R, [rgb(0x223552), rgb(0x0C1526)])
        c.drawCircle(MID, BALL_Y, R, skia.Paint(Shader=g, AntiAlias=True))
        c.drawCircle(MID, BALL_Y, R, pen(ICE, 2, 0.45))
        th = np.linspace(0, 2 * PI, 73)
        for L in [at(q, th) for q in (PI / 4, PI / 2, 3 * PI / 4)] + [at(th, q) for q in np.arange(4) * PI / 4]:
            q = L @ cam.T
            for i in range(72):
                if q[i, 2] > 0:
                    c.drawLine(MID + R * q[i, 0], BALL_Y - R * q[i, 1], MID + R * q[i + 1, 0], BALL_Y - R * q[i + 1, 1], pen(ICE, 1.2, 0.16))
        q = n @ cam.T
        for i in np.argsort(q[:, 2]):
            if w[i] < 0.03:
                continue
            front = 0.22 + 0.78 * float(np.clip(q[i, 2] * 5 + 0.5, 0, 1))
            r = (4.2 + 3.6 * min(1.9, thick[i])) * float(w[i])
            k = (int(col[i, 0]) << 16) | (int(col[i, 1]) << 8) | int(col[i, 2])
            ink.dot(MID + R * q[i, 0], BALL_Y - R * q[i, 1], r, k, front, 0.35 if len(n) < 8 else 0)
        if a < 0.99:
            ink.pop()

    def lettering(self, ink):
        t, A = self.now, 1450
        self.say(ink, 0, ONE - 0.1, "Every ring here is linked", 1360, 78)
        self.say(ink, 0, ONE - 0.1, "to every other ring.", 1450, 78)
        self.say(ink, ONE + 0.4, TWO, "One dot on the ball is one ring.")
        self.say(ink, TWO, LOOP, "Two dots: two rings, always linked.")
        self.say(ink, LOOP, SLIDE, "A circle of dots makes a doughnut.")
        self.say(ink, SLIDE, NESTED, "Slide the circle...")
        self.say(ink, NESTED, ALL, "Doughnuts inside doughnuts.")
        self.say(ink, ALL, FOUR, "Every dot: the rings fill all of space.", A - 28)
        self.say(ink, ALL + 1.2, FOUR, "No two ever touch.", A + 52, 58, AMB)
        self.say(ink, FOUR, END, "This is the surface of a 4D ball, turning.", A - 28)
        self.say(ink, FOUR + 1.8, END, "In 4D, all the rings are the same size.", A + 52, 58, AMB)
        k = 1 - ease(t, STOP - 0.75, 0.45)
        ink.tex(r"S^1\ \hookrightarrow\ S^3\ \longrightarrow\ S^2", MID, 1330, 96, WHITE, k, ease(t, END + 0.7, 1.2))
        self.say(ink, END + 0.5, STOP - 0.55, "The Hopf fibration, 1931", 1450, 70, AMB)

    # ---- sound: calm music, soft notes when something lands
    def sounds(self, m):
        for t in (ONE - 0.2, SLIDE + 0.5, SLIDE + 2.2, ALL + 0.4, FOUR + 0.6, END - 0.3):
            m.whoosh(t, 0.08)
        notes = [(ONE + 0.3, 523.3), (ONE + 3.6, 659.3), (TWO + 0.3, 659.3), (TWO + 1.6, 784), (NESTED + 0.7, 523.3), (NESTED + 1.4, 587.3), (NESTED + 2.1, 659.3), (NESTED + 2.9, 784),
                 (END + 0.8, 523.3), (END + 1.2, 659.3), (END + 1.6, 784)]
        notes += [(LOOP + 0.1 + 0.4 * i, 523.3 * 2 ** (s / 12)) for i, s in enumerate((0, 2, 4, 7, 9, 12))]
        for t, hz in notes:
            m.add(t, m.tone(hz, 1.6, 3.2, (1, 0.3, 0.1)), 0.09)

    def thumbnail(self, out):
        ink, self.now = Ink(), 0.0
        ink.begin()
        self.rings(ink, camera(0.9, 0.62), OPEN, colour(OPEN), np.full(len(OPEN), 1.3), 205, 900)
        ink.end()
        for s, y, size, col in (("All linked.", 235, 190, WHITE), ("None touching.", 1640, 140, AMB)):
            f = serif(size)
            x = MID - f.measureText(s) / 2
            ink.c.drawString(s, x, y, f, pen(BG, 26, 0.8))
            ink.c.drawString(s, x, y, f, fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 95)


def check():
    rng = np.random.default_rng(3)
    n = rng.normal(size=(60, 3))
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    n = n[n[:, 2] > -0.97]                                        # near the bottom rings are huge: true, but slow to add up
    P = fibres(n, 700)
    print("every point of a ring maps back to its dot, worst error", np.abs(hopf(P) - n[:, None]).max())
    lk, gap = [], []
    for i in range(0, len(n) - 1):
        for j in (i + 1, (i + 7) % len(n)):
            if j != i and n[i] @ n[j] < 0.97:
                lk.append(linking(P[i], P[j]))
                gap.append(np.linalg.norm(P[i][:, None] - P[j][None], axis=-1).min())
    print("linking numbers of %d pairs: %.3f to %.3f" % (len(lk), min(lk), max(lk)), " closest two rings come: %.3f" % min(gap))
    c = P[:, :-1].mean(1, keepdims=True)
    r = np.linalg.norm(P - c, axis=-1)
    print("they are true circles, worst error", (np.ptp(r, axis=1) / r.mean(1)).max())


if __name__ == "__main__":
    check() if "--check" in sys.argv else Film.main()
