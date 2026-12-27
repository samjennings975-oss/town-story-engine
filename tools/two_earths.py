"""Two Earths collide: the physics behind the big crash in Avengers: Doomsday. A serious Short for the maths channel, 85 s.

    python tools/two_earths_sim.py                          the crash itself, once (about 10 minutes)
    python tools/two_earths.py out.mp4                      the video; --voice, --sheet, --stills, --thumbnail as in short_kit.py

All drawn here: no film clips, stills, music or logos. SPOILERS, so say so in the title.

The film (from plot summaries, filmcolossus.com and screenrant.com): 36 hours to impact, and one new planet at the end.
The sums: two Earths (M = 5.972e24 kg, R = 6371 km) start still and fall together with nothing but gravity.
    time to touch    t = integral from 2R to r0 of dr / sqrt(4GM(1/r - 1/r0)) = 36 h    ->  r0 = 222,000 km (Moon: 384,400 km)
    speed at touch   sqrt(4GM(1/2R - 1/r0)) = 10.86 km/s;  to get away from each other: sqrt(4GM/2R) = 11.19 km/s
    width in the sky seen from the nearest ground: 3.4 deg at the start (Moon 0.52), 22 deg at 1 h, 85 deg at 5 min
    tide             2GMR/d^3 is 420 times the Moon's at the start
    lighter          GM/(d-R)^2 - GM/d^2 = 0.29 g at 5 min (we are falling too, so only the difference is felt)
    energy           1/2 (M/2) v^2 = 1.8e32 J = 5.3 days of the whole Sun (3.83e26 W)
Slower than the escape speed means they merge: Leinhardt & Stewart 2012, arXiv 1106.6084.
The crash is a small simulation (two_earths_sim.py): 2.6% of the mass gets away. Its colours are made up from the heat, and the
far sides are made to glow and the merged ball to dim by hand.
Pictures only: the tide bulge is hugely exaggerated, the lava and the patchwork planet are made up, clouds are random.
Map: assets/maps (Natural Earth, public domain).
"""
import functools
import math
import os
import sys

import numpy as np
import skia
from numba import njit
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import short_kit as K
from piston_function import AMB, BG, GREY, ICE, MID, PI, ROSE, WHITE, arr, ease, fill, lerp, pen, rgb, window

# ------------------------------------------------------------------ the sums (km, seconds)
GM, R, MOON = 398600.4, 6371.0, 384400.0
D = 2 * R


def hours_to_touch(r0):
    f = lambda x: np.arccos(np.sqrt(x)) + np.sqrt(x * (1 - x))
    return math.sqrt(r0 ** 3 / (4 * GM)) * f(D / r0) / 3600


R0 = 222283.0                                                     # hours_to_touch(R0) = 36
_x = np.concatenate([np.linspace(D / R0, 1, 4000)])
_t = 36 - np.sqrt(R0 ** 3 / (4 * GM)) * (np.arccos(np.sqrt(_x)) + np.sqrt(_x * (1 - _x))) / 3600


def dist(h):
    """Kilometres between the two middles, h hours before they touch."""
    return float(np.interp(h, _t, _x)) * R0


def speed(d, r0=R0):
    return np.sqrt(np.maximum(0, 4 * GM * (1 / d - 1 / r0)))


def wide(h):
    """How many degrees wide it looks from the nearest ground."""
    return 2 * math.degrees(math.asin(min(1, R / (dist(h) - R))))


LIGHT = np.array([-0.55, 0.35, 0.76]) / np.linalg.norm([-0.55, 0.35, 0.76])


# ------------------------------------------------------------------ planets
def _noise(shape, seed, first=3, octaves=6, fall=0.55):
    """Bumpy noise wrapped round a ball, as a flat map, 0..1."""
    h, w = shape
    la, lo = np.meshgrid(PI / 2 - (np.arange(h) + 0.5) / h * PI, (np.arange(w) + 0.5) / w * 2 * PI - PI, indexing="ij")
    p = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    rng, out = np.random.default_rng(seed), 0
    for k in range(octaves):
        out = out + fall ** k * map_coordinates(rng.normal(0, 1, (24, 24, 24)), (p + 1) * first * 2 ** k / 2 + rng.uniform(0, 24, 3)[:, None, None], order=1, mode="grid-wrap")
    return ((out - out.min()) / (out.max() - out.min())).astype(np.float32)


@functools.lru_cache(None)
def maps():
    land = np.asarray(Image.open(os.path.join(K.ROOT, "assets", "maps", "land.png"))).astype(np.float32) / 255
    h, w = land.shape
    lat = np.abs(np.linspace(90, -90, h))[:, None]
    n, dry = _noise((h, w), 3), _noise((h, w), 8, 2)
    green, sand, ice = arr(0x4E7A46), arr(0xB59A66), arr(0xE9F1F7)
    k = np.clip(1.3 - np.abs(lat - 24) / 13 + (dry - 0.5) * 3, 0, 1)[..., None]
    ground = (green * (1 - k) + sand * k) * (0.7 + 0.6 * n[..., None])
    snow = np.clip((lat - 62 + 24 * (n - 0.5)) / 8, 0, 1)[..., None]
    ground = ground * (1 - snow) + ice * snow
    sea = arr(0x123F78) * (0.8 + 0.4 * n[..., None])
    earth = sea + (ground - sea) * land[..., None]
    c = np.clip((_noise((h, w), 21, 4, 6, 0.62) - 0.53) * 5, 0, 1)[..., None] * 0.85
    earth = earth * (1 - c) + 245 * c
    # the patchwork planet: pieces of the map turned about
    rng = np.random.default_rng(5)
    la, lo = np.meshgrid(PI / 2 - (np.arange(h) + 0.5) / h * PI, (np.arange(w) + 0.5) / w * 2 * PI, indexing="ij")
    p = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1).astype(np.float32)
    s = rng.normal(0, 1, (34, 3))
    s /= np.linalg.norm(s, axis=1, keepdims=True)
    q = p @ s.T.astype(np.float32) + (_noise((h, w), 4)[..., None] - 0.5) * 0.05 * np.sin(np.arange(34))
    who = q.argmax(-1)
    top = np.sort(q, -1)
    seam = np.clip(1 - (top[..., -1] - top[..., -2]) / 0.014, 0, 1)[..., None]
    jump = rng.integers(0, w, 34)[who]
    ii, jj = np.meshgrid(np.arange(h), np.arange(w), indexing="ij")
    patch = earth[ii, (jj + jump) % w] * (1 - 0.75 * seam)
    f = 1 - np.abs(2 * _noise((h, w), 12, 5, 6, 0.6) - 1)            # bright cracks where the noise crosses the middle
    hot = np.clip((f - 0.72) / 0.26, 0, 1) ** 1.5
    lava = fire(0.16 + 0.8 * hot) * (0.55 + 0.6 * _noise((h, w), 30, 3)[..., None])
    grain = _noise((h, w), 40, 12, 4, 0.7)
    sun = fire(0.72 + 0.28 * grain)
    return {k: v.astype(np.float32) for k, v in dict(earth=earth, patch=patch, lava=lava, sun=sun).items()}


HEAT = [(0, (14, 9, 12)), (0.2, (70, 14, 10)), (0.45, (205, 48, 14)), (0.7, (255, 140, 30)), (0.88, (255, 214, 110)), (1, (255, 248, 225))]


def fire(k):
    k = np.clip(k, 0, 1)
    return np.stack([np.interp(k, [a for a, _ in HEAT], [c[i] for _, c in HEAT]) for i in range(3)], -1)


@njit(fastmath=True, cache=True)
def _globe(out, x0, y0, cx, cy, r, L, lon, tilt, tex, tex2, wipe, glow, air):
    h, w = tex.shape[:2]
    ct, st = math.cos(tilt), math.sin(tilt)
    for i in range(out.shape[0]):
        for j in range(out.shape[1]):
            X, Y = (x0 + j + 0.5 - cx) / r, (cy - y0 - i - 0.5) / r
            q = math.sqrt(X * X + Y * Y)
            al = min(1.0, max(0.0, (1 - q) * r + 0.5))
            R_ = G_ = B_ = 0.0
            if al > 0:
                Z = math.sqrt(max(0.0, 1 - q * q))
                s = max(0.0, X * L[0] + Y * L[1] + Z * L[2])
                y, z = Y * ct - Z * st, Y * st + Z * ct
                u = ((math.atan2(X, z) + lon) / (2 * PI) + 0.5) * w - 0.5
                v = min(h - 1.001, max(0.0, (0.5 - math.asin(max(-1.0, min(1.0, y))) / PI) * h - 0.5))
                a, b = int(v), int(math.floor(u))
                fu, fv = u - b, v - a
                t = tex2 if Y + 0.06 * math.sin(9 * X) + 0.03 * math.sin(23 * X + 1) > wipe else tex
                g = glow if t is tex or glow == 1 else 1.0
                lit = g * (0.45 + 0.55 * Z) + (1 - g) * (0.035 + 1.12 * s ** 0.8)
                c = [0.0, 0.0, 0.0]
                for k in range(3):
                    c[k] = ((t[a, b % w, k] * (1 - fu) + t[a, (b + 1) % w, k] * fu) * (1 - fv) + (t[a + 1, b % w, k] * (1 - fu) + t[a + 1, (b + 1) % w, k] * fu) * fv) * lit
                rim = (1 - Z) ** 3 * air * (0.12 + s) * (1 - g)
                R_, G_, B_ = min(255.0, c[0] + 90 * rim) * al, min(255.0, c[1] + 160 * rim) * al, min(255.0, c[2] + 255 * rim) * al
            if al < 1 and air > 0:                                # a thin line of air outside the edge
                e = math.exp(-max(0.0, q - 1) / 0.018) * (0.1 + max(0.0, X * L[0] + Y * L[1] + 0.25)) * 0.8 * air * (1 - al)
                R_, G_, B_ = R_ + 70 * e, G_ + 140 * e, B_ + 235 * e
                al = min(1.0, al + 0.6 * min(1.0, e))
            m = 255 * al
            out[i, j, 0], out[i, j, 1], out[i, j, 2], out[i, j, 3] = int(min(R_, m)), int(min(G_, m)), int(min(B_, m)), int(m)


def globe(ink, cx, cy, r, lon=0.0, tilt=0.35, tex="earth", tex2=None, wipe=2.0, glow=0.0, air=1.0, light=LIGHT, a=1.0):
    x0, x1, y0, y1 = max(0, int(cx - r * 1.12 - 2)), min(1080, int(cx + r * 1.12 + 3)), max(0, int(cy - r * 1.12 - 2)), min(1920, int(cy + r * 1.12 + 3))
    if x1 <= x0 or y1 <= y0 or a < 0.01:
        return
    out = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    m = maps()
    _globe(out, x0, y0, cx, cy, r, light, lon, tilt, m[tex], m[tex2 or tex], wipe, glow, air)
    im = skia.Image.fromarray(out, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType, copy=True)
    ink.c.drawImage(im, x0, y0, skia.SamplingOptions(), skia.Paint(Alphaf=a))
    ink.q.drawCircle(cx, cy, r, fill(0xFF5A14, 0.38 * a * glow) if glow else fill(BG, a))


def moon(ink, x, y, r, a=1.0):
    ink.c.drawCircle(x, y, r, fill(0xC9CCD2, a))
    for dx, dy, q in ((-0.3, -0.25, 0.28), (0.25, 0.1, 0.2), (-0.1, 0.42, 0.16)):
        if r > 10:
            ink.c.drawCircle(x + dx * r, y + dy * r, q * r, fill(0x9A9FA9, a))


# ------------------------------------------------------------------ the crash (from two_earths_sim.py)
@functools.lru_cache(None)
def crash():
    z = np.load(os.path.join(K.ROOT, "shorts_work", "two_earths", "crash.npz"))
    x, u, t, first, r = z["x"], z["u"], z["t"], z["first"], float(z["r"])
    n = len(first) // 2
    q = np.linalg.norm(first, axis=1)
    d = first / q[:, None]
    # the same view as globe(): side view, z up, each planet with its own turn
    lon = np.arctan2(d[:, 0], -d[:, 1]) + np.where(np.arange(2 * n) < n, LON_A, LON_B)
    m = maps()["earth"]
    v = np.clip(((0.5 - np.arcsin(d[:, 2]) / PI) * m.shape[0]).astype(int), 0, m.shape[0] - 1)
    skin = m[v, (((lon / (2 * PI) + 0.5) % 1) * m.shape[1]).astype(int) % m.shape[1]]
    skin = np.where((q > 0.86 * r)[:, None], skin, arr(0x5A2A1C))
    gap = np.array([x[k, :n, 2].mean() - x[k, n:, 2].mean() for k in range(len(t))])
    hit = float(np.interp(0, -(gap[:40] - 2 * r), t[:40])) if gap[0] > 2 * r else 0.0
    u = u * float(z["uu"]) / 1e6
    # rock that has been hit hard stays molten, though spreading out cools it; and blobs far from the others are drawn smaller
    u = np.maximum(u, 0.45 * np.maximum.accumulate(u, 0))
    path = os.path.join(K.ROOT, "shorts_work", "two_earths", "crowd%d.npy" % len(t))
    if not os.path.exists(path):
        np.save(path[:-4] + "-%d.npy" % os.getpid(), np.array([cKDTree(p).query(p, 9, workers=-1)[0][:, -1] for p in x], np.float32))
        os.replace(path[:-4] + "-%d.npy" % os.getpid(), path)
    size = np.clip(1.25 - 1.6 * (np.load(path) - 0.1), 0.36, 1)
    return x, u, t, skin.astype(np.float32), hit, float(z["tu"]) / 3600, r, size


@njit(fastmath=True, cache=True)
def _splat(P, C, rs, z, col, wt):
    H, W = z.shape
    for step in range(2):
        for i in range(len(P)):
            r = rs[i]
            x, y, d = P[i, 0], P[i, 1], P[i, 2]
            for a in range(max(0, int(y - r)), min(H - 1, int(y + r) + 1) + 1):
                for b in range(max(0, int(x - r)), min(W - 1, int(x + r) + 1) + 1):
                    q = ((a - y) ** 2 + (b - x) ** 2) / (r * r)
                    if q < 1:
                        e = d + r * math.sqrt(1 - q)
                        if step == 0:
                            z[a, b] = max(z[a, b], e)
                        elif e > z[a, b] - 0.8 * r:
                            w = (1 - q) ** 2
                            wt[a, b] += w
                            for k in range(3):
                                col[a, b, k] += C[i, k] * w


@njit(fastmath=True, cache=True)
def _smooth(z, n, far):
    """Blur the depth, but not over cliffs, so the blobs melt into one surface."""
    H, W = z.shape
    for axis in range(2):
        o = z.copy()
        for a in range(H):
            for b in range(W):
                if o[a, b] < -1e8:
                    continue
                s = t = 0.0
                for k in range(-n, n + 1):
                    i, j = (a + k, b) if axis else (a, b + k)
                    if 0 <= i < H and 0 <= j < W and abs(o[i, j] - o[a, b]) < far:
                        w = 1 - (k / (n + 1)) ** 2
                        s += w * o[i, j]
                        t += w
                z[a, b] = s / t


@njit(fastmath=True, cache=True)
def _light(z, col, wt, L, out):
    H, W = z.shape
    for a in range(1, H - 1):
        for b in range(1, W - 1):
            if z[a, b] < -1e8:
                continue
            l, r_, u, d = z[a, b - 1], z[a, b + 1], z[a - 1, b], z[a + 1, b]
            edge = 0
            for v in (l, r_, u, d):
                edge += v < -1e8
            gx = (r_ - l) / 2 if l > -1e8 and r_ > -1e8 else 0.0
            gy = (d - u) / 2 if u > -1e8 and d > -1e8 else 0.0
            nn = 1 / math.sqrt(1 + gx * gx + gy * gy)
            s = max(0.0, (-gx * L[0] + gy * L[1] + L[2]) * nn)
            al = 1 - 0.25 * edge
            for k in range(3):
                out[a, b, k] = int(al * min(255.0, col[a, b, k] / wt[a, b] * (0.06 + 1.05 * s) + out[a, b, k] * (0.4 + 0.7 * s)))
            out[a, b, 3] = int(255 * al)


def blobs(ink, tm, px, cy=720, turn=0.0, up=0.0, cool=1.0, a=1.0):
    """The simulated crash at time tm (its own units). px: pixels for one Earth radius."""
    x, u, t, skin, t0, _, r, size = crash()
    k = int(np.clip(np.searchsorted(t, tm) - 1, 0, len(t) - 2))
    f = np.clip((tm - t[k]) / (t[k + 1] - t[k]), 0, 1)
    X, U = x[k] * (1 - f) + x[k + 1] * f, u[k] * (1 - f) + u[k + 1] * f
    c, s = math.cos(turn), math.sin(turn)
    w, h, q = 540, 900, px / 2
    X = X - np.median(X, 0)
    e, near, high = q * (c * X[:, 0] + s * X[:, 1]), q * (s * X[:, 0] - c * X[:, 1]), q * X[:, 2]
    P = np.stack([w / 2 + e, h / 2 - high * math.cos(up) + near * math.sin(up), near * math.cos(up) + high * math.sin(up)], -1)
    heat = np.maximum(np.clip((U - 1.6) / 20, 0, 1) ** 0.6, 0.3 * ease(tm, t0 + 0.9, 1.5) * (0.75 + 0.5 * LUMPS))   # the last skin chars and glows
    heat = heat * cool
    cold = skin * np.clip(1 - heat * 2.6, 0, 1)[:, None]
    glow = fire(heat * 0.98) * np.clip(heat * 3, 0, 1)[:, None]
    z, both, wt = np.full((h, w), -1e9, np.float32), np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)
    rad = max(1.6, 0.083 * q)
    rs = (rad * (size[k] * (1 - f) + size[k + 1] * f)).astype(np.float32)
    _splat(P.astype(np.float32), cold.astype(np.float32), rs, z, both, wt)
    hot, w2 = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)
    _splat(P.astype(np.float32), glow.astype(np.float32), rs, z, hot, w2)
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = np.clip(hot / np.maximum(w2, 1e-3)[..., None], 0, 255)
    for _ in range(2):
        _smooth(z, max(2, int(rad * 0.9)), rad * 1.6)
    _light(z, both, np.maximum(wt, 1e-3), LIGHT, out)
    out[out[..., 3] == 0] = 0
    out[..., :3] = np.minimum(out[..., :3], out[..., 3:])
    im = skia.Image.fromarray(out, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType, copy=True)
    box = skia.Rect.MakeXYWH(0, cy - 900, 1080, 1800)
    ink.c.drawImageRect(im, box, skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint(Alphaf=a))
    out[..., :3] = np.where(w2[..., None] > 0, np.clip(hot / np.maximum(w2, 1e-3)[..., None], 0, 255) * 0.3, 0).astype(np.uint8)
    im = skia.Image.fromarray(out, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType, copy=True)
    ink.q.drawImageRect(im, box, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=a))


# ------------------------------------------------------------------ the video
LUMPS = np.random.default_rng(6).uniform(0, 1, 18000)
LON_A, LON_B = 0.35, -1.75                                         # Africa and Europe on one, the Americas on the other
STARS = np.random.default_rng(2).uniform(0, 1, (170, 4))


def clock(h):
    s = int(round(h * 3600))
    return "%d:%02d:%02d" % (s // 3600, s // 60 % 60, s % 60)


class Film(K.Serious):
    SCRIPT = [
        ("hook", "In Avengers: Doomsday, two Earths will collide in thirty-six hours.", 0.45),
        ("how", "So how close is the other one already?", 0.55),
        ("clock", "Let gravity do all the work, and run the clock backwards.", 0.9),
        ("answer", "Two hundred and twenty-two thousand kilometres.", 0.5),
        ("moon", "That is closer than the Moon.", 0.7),
        ("day", "On day one, it looks six times wider than the Moon,", 0.15),
        ("tide", "and pulls on our oceans four hundred times harder.", 0.7),
        ("hour", "One hour left. It is now forty-three Moons wide.", 0.7),
        ("five", "Five minutes left. It stretches across half the sky.", 0.5),
        ("light", "If it is right above you, you feel almost a third lighter, because it is pulling you up.", 0.6),
        ("touch", "Then they touch, at nearly eleven kilometres every second.", 1.1),
        ("sun", "That crash carries as much energy as the Sun gives out in five days.", 0.5),
        ("melt", "Enough to melt both planets.", 0.7),
        ("shatter", "But they don't shatter into space.", 0.45),
        ("escape", "To escape each other, the pieces need just over eleven kilometres a second.", 0.45),
        ("under", "Falling from this close, they arrive just under it.", 0.6),
        ("wins", "So gravity wins, and two Earths become one.", 1.0),
        ("film", "In the film, the crash ends with one new planet.", 0.45),
        ("agrees", "Physics agrees.", 0.5),
        ("lava", "It would just be made of lava.", 1.8),
    ]
    SCENES = [("hook", 0, "hook"), ("clock", -0.15, "back"), ("day", -0.15, "day"), ("tide", -0.05, "tide"), ("hour", -0.2, "sky"),
              ("light", -0.1, "light"), ("touch", -0.15, "crash"), ("sun", -0.1, "sun"), ("melt", -0.1, "melt"), ("escape", -0.15, "graph"),
              ("wins", -0.15, "wins"), ("film", -0.15, "end")]
    NUMBERS = {("thirtysix",): "36", ("two", "hundred", "and", "twentytwo", "thousand"): "222,000", ("fortythree",): "43",
               ("four", "hundred", "times"): "400 times"}
    QUIET = [("touch:touch-0.7", "touch:touch+2.2")]
    THUMB = ("touch:touch+1.45", "If Earth hit Earth", "what physics says")
    plain = False                                                 # the thumbnail leaves the speed out

    def __init__(self):
        super().__init__()
        maps(), crash()                                           # made once, then shared by every process

    def thumbnail(self, out):
        self.plain = True
        super().thumbnail(out)

    def stars(self, ink, a=1.0, low=1920, drift=0.0):
        for x, y, b, p in STARS:
            y = y * 1920
            if y < low:
                ink.c.drawCircle((x * 1080 + drift) % 1080, y, 0.9 + 1.5 * b ** 3, fill(WHITE, a * (0.16 + 0.45 * b * (0.75 + 0.25 * math.sin(self.now * 2 + 9 * p)))))

    def counter(self, ink, s, a=1.0, col=AMB, y=205, size=112):
        ink.text(s, MID, y, size, col, a)

    # ---- 0 s: they rush together, then the question
    def hook(self, ink, u, t):
        now = self.now
        self.stars(ink)
        hit, q = self.at("hook", "collide") + 0.25, ease(now, self.S["how"] - 0.15, 1.1)
        k = min(1, max(0, (now + 0.6) / (hit + 0.6))) ** 1.7
        r = lerp(lerp(205, 262, k), 88, q)
        half = lerp(lerp(440, 268, k), 420, q)
        cy = lerp(735, 765, k)
        shake = 5 * k ** 6 * (1 - q)
        dx = shake * math.sin(now * 61)
        globe(ink, MID + dx, cy - half, r, LON_A + now * 0.13)
        globe(ink, MID - dx, cy + half, r, LON_B + now * 0.13)
        ink.text("Spoilers: Avengers: Doomsday", MID, 1412, 42, GREY, window(now, -1, self.at("hook", "thirtysix") - 0.2))
        a = ease(now, self.at("hook", "thirtysix") - 0.1, 0.3)
        self.counter(ink, clock(max(0, 36 - max(0, now - self.at("hook", "thirtysix")) / 3600 * 1.0)), a * (1 - q))
        if q > 0.3:
            b = ease(now, self.at("how", "close") - 0.2, 0.6)
            top, bot = cy - half + r + 14, cy + half - r - 14
            m = (top + bot) / 2
            ink.arrow(MID, m - 80, MID, lerp(m - 80, top, b), AMB, 5, b, 24)
            ink.arrow(MID, m + 80, MID, lerp(m + 80, bot, b), AMB, 5, b, 24)
            ink.text("? km", MID, m, 110, AMB, b)

    # ---- 9 s: the clock runs backwards, to scale
    def back(self, ink, u, t):
        now = self.now
        self.stars(ink, 0.8)
        a, b = self.at("clock", "run") - 0.1, self.S["answer"] + 0.25
        h = 36 * min(1, max(0, (now - a) / (b - a))) ** 1.6
        d = dist(h)
        far = ease(now, self.S["moon"] - 0.1, 1.3)
        s = min(150 / R, lerp(840 / R0, 850 / MOON, far))
        s = min(s, 840 / d) if far == 0 else s
        x = lerp(MID, 330, ease(now, b - 0.6, 0.9))
        bot = min(1240, 790 + d * s / 2)
        top = bot - d * s
        # the Moon's path, a circle round us
        if far > 0.01:
            rm, k = MOON * s, ease(now, self.S["moon"] + 0.1, 0.9)
            th = np.linspace(-PI / 2 - 1.2 * k, -PI / 2 + 1.2 * k, 90)
            ink.line(np.stack([x + rm * np.cos(th), bot + rm * np.sin(th)], -1), GREY, 3, 0.9 * k, 0.2, [12, 14])
            mx = x + rm * math.sin(0.55)
            my = bot - rm * math.cos(0.55)
            moon(ink, mx, my, max(9, 1737 * s), k)
            ink.text("Moon", mx + 26, my - 4, 54, WHITE, k, 0)
            ink.text("384,000 km", mx + 26, my + 50, 44, GREY, k, 0)
        globe(ink, x, bot, max(R * s, 12), LON_B - h * 0.262)
        globe(ink, x, top, max(R * s, 12), LON_A - h * 0.262)
        k = ease(now, self.S["answer"] - 0.05, 0.5)
        if k > 0.01:
            m = (top + bot) / 2
            g = max(R * s, 12) + 12
            ink.arrow(x, m, x, top + g, AMB, 5, k, 22)
            ink.arrow(x, m, x, bot - g, AMB, 5, k, 22)
            ink.text("222,000 km", x + 38, m + 60 * far, lerp(108, 84, far), AMB, k, 0)
        ink.tex(r"t=\int_{2R}^{r_0}\frac{dr}{\sqrt{4GM\left(\frac{1}{r}-\frac{1}{r_0}\right)}}", MID, 190, 74, WHITE, ease(now, self.S["clock"] + 0.2, 0.3) * (1 - far),
                ease(now, self.S["clock"] + 0.2, 1.6), {"t": AMB})
        ink.text("%d h %02d min before" % (int(h), int(h * 60) % 60), MID, 1345, 62, AMB, window(now, a - 0.1, self.S["moon"]))
        ink.text("Drawn to scale", MID, 1345, 44, GREY, ease(now, self.S["moon"] + 0.2, 0.5))

    # ---- standing on the ground
    def ground(self, ink, y=1300, a=1.0):
        x = np.linspace(-20, 1100, 120)
        hill = lambda p, q, h: y + h - 34 * np.sin(x / 170 + p) - 16 * np.sin(x / 61 + q)
        for p, q, h, col in ((0.4, 1, 0, 0x101A2C), (2.2, 3, 60, 0x0A111F)):
            path = skia.Path()
            path.addPoly([skia.Point(-20, 1960)] + [skia.Point(float(i), float(j)) for i, j in zip(x, hill(p, q, h))] + [skia.Point(1100, 1960)], True)
            ink.c.drawPath(path, fill(col, a))
            ink.q.drawPath(path, fill(0, a))

    def day(self, ink, u, t):
        now, px = self.now, 100.0                                 # pixels for one degree
        self.stars(ink, 1, 1290)
        w = wide(35.9)
        rr, cx, cy = w * px / 2, 620, 690
        globe(ink, cx, cy, rr, LON_A + 0.6)
        moon(ink, 215, cy, 0.52 * px / 2)
        ink.text("Moon", 215, cy + 82, 50, WHITE, ease(t, 0.3, 0.4))
        ink.text("the other Earth", cx, cy + rr + 66, 50, WHITE, ease(t, 0.3, 0.4))
        k = self.since("day", "six")
        for i in range(6):
            q = ease(k, -0.15 + 0.1 * i, 0.25)
            x = cx - rr + (i + 0.5) * 0.52 * px + (rr - 3 * 0.52 * px)
            if q > 0.01:
                ink.line(np.stack([x + 25 * np.cos(np.linspace(0, 6.284, 40)), cy + 25 * np.sin(np.linspace(0, 6.284, 40))], -1), AMB, 4.5, q, 0.5)
        ink.text("6.5\u00d7 wider", MID, 330, 92, AMB, ease(k, 0.1, 0.4))
        self.ground(ink)
        ink.text("Day 1", MID, 190, 78, GREY, ease(t, 0, 0.4))

    def tide(self, ink, u, t):
        now, cy, r = self.now, 900, 205
        self.stars(ink, 0.8)
        k = ease(now, self.at("tide", "pulls") - 0.1, 1.7)
        n = math.exp(math.log(420) * k)
        b = 0.02 + 0.34 * k                                       # hugely exaggerated
        bob = 1 + 0.02 * math.sin(now * 3)
        th = np.linspace(0, 2 * PI, 160)
        e = r * (1.03 + b * bob * np.sin(th) ** 2)
        pts = np.stack([MID + e * np.cos(th), cy + e * np.sin(th)], -1)
        path = skia.Path()
        path.addPoly([skia.Point(float(x), float(y)) for x, y in pts], True)
        ink.c.drawPath(path, fill(0x2E7CC4, 0.55))
        ink.line(pts, ICE, 4, 0.95, 0.7, None, True)
        globe(ink, MID, cy, r, LON_B)
        globe(ink, MID, 330, 74, LON_A)
        for i in (-1, 0, 1):
            x, l = MID + 74 * i, (30 + 120 * k) * (1 - 0.25 * abs(i))
            y = cy - r * (1.08 + (1 - 0.12 * abs(i)) * b)
            ink.arrow(x, y, x, y - l, AMB, 5, 0.9, 20)
            y = cy + r * (1.08 + (1 - 0.12 * abs(i)) * b)
            ink.arrow(x, y, x, y + l * 0.8, AMB, 5, 0.9, 20)
        ink.text("Moon\u2019s tide \u00d7", MID + 90, 1368, 62, WHITE, 1, 1)
        ink.text("%d" % round(n), MID + 112, 1368, 96, AMB, 1, 0)

    def sky(self, ink, u, t):
        now = self.now
        five = self.S["five"]
        h = lerp(3.5, 1.0, ease(now, self.S["hour"] - 0.2, 1.3)) if now < five - 0.2 else math.exp(lerp(0, math.log(1 / 12), ease(now, five - 0.2, 1.5)))
        px = lerp(23.5, 11.6, ease(now, five - 0.2, 1.5))
        w = wide(h)
        rr, cy = w * px / 2, lerp(740, 715, ease(now, five - 0.2, 1.5))
        self.stars(ink, 1, 1290)
        globe(ink, MID, cy, rr, LON_A + 0.6 + now * 0.02)
        k, n = self.since("hour", "fortythree"), 43
        a = 1 - ease(now, five - 0.35, 0.3)
        for i in range(n):
            q = ease(k, -0.1 + 0.022 * i, 0.15) * a
            if q > 0.01:
                ink.dot(MID - rr + (i + 0.5) * 2 * rr / n, cy, rr / n * 0.86, AMB, q, 0.5)
        ink.text("43 Moons", MID, cy + rr + 78, 84, AMB, ease(k, 0.7, 0.4) * a)
        # half the sky, as a protractor from horizon to horizon
        q = ease(now, self.at("five", "half") - 0.35, 0.5)
        self.ground(ink)
        self.counter(ink, clock(h - (now - self.S["hour"] - 1.1) / 3600 * (h == 1) - (now - five - 1.3) / 3600 * (now > five + 1.3)), y=165)
        if q > 0.01:
            ox, oy, rp = MID, 1395, 205
            path = skia.Path()
            path.moveTo(ox, oy)
            path.arcTo(skia.Rect.MakeLTRB(ox - rp, oy - rp, ox + rp, oy + rp), -90 - 42.5 * q, 85 * q, False)
            path.close()
            ink.c.drawPath(path, fill(BG, 0.55 * q))
            ink.c.drawPath(path, fill(AMB, 0.34 * q))
            th = np.linspace(PI, 2 * PI, 70)
            ink.line(np.stack([ox + rp * np.cos(th), oy + rp * np.sin(th)], -1), WHITE, 5, q, 0.3)
            ink.line([(ox - rp, oy), (ox + rp, oy)], WHITE, 5, q, 0.3)
            for s in (-1, 1):
                e = math.radians(42.5 * s * q)
                ink.line([(ox, oy), (ox + rp * math.sin(e), oy - rp * math.cos(e))], AMB, 5, q)
            ink.text("85\u00b0", ox, oy - 130, 68, WHITE, q)
            ink.text("of 180\u00b0", ox + rp + 24, oy - 34, 50, GREY, q, 0)

    # ---- 39 s: scales
    def light(self, ink, u, t):
        now = self.now
        globe(ink, MID, -560, 1000, LON_A + 0.2 + now * 0.01, -1.0, light=np.array([-0.4, -0.45, 0.35]))
        self.ground(ink, 1235)
        k = ease(now, self.at("light", "feel") - 0.1, 1.6)
        lift = 0.293 * k
        y = 1065 - 7 * k
        ink.c.drawRoundRect(skia.Rect.MakeLTRB(300, y + 95, 780, y + 122), 10, 10, fill(0xB8C2D6))
        ink.c.drawRoundRect(skia.Rect.MakeLTRB(350, 1186, 730, 1290), 16, 16, fill(0x1B2740))
        ink.c.drawRoundRect(skia.Rect.MakeLTRB(350, 1186, 730, 1290), 16, 16, pen(0xB8C2D6, 4))
        ink.c.drawRect(skia.Rect.MakeLTRB(520, y + 120, 560, 1190), fill(0x8593AE))
        ink.text("%.1f kg" % (10 * (1 - lift)), MID, 1238, 76, AMB)
        ink.c.drawRoundRect(skia.Rect.MakeLTRB(440, y - 95, 640, y + 95), 18, 18, fill(0x33507E))
        ink.c.drawRoundRect(skia.Rect.MakeLTRB(440, y - 95, 640, y + 95), 18, 18, pen(ICE, 4))
        ink.text("10 kg", MID, y, 62, WHITE)
        q = ease(t, 0.3, 0.5)
        ink.arrow(230, y - 150, 230, y - 150 + 240 * q, ICE, 9, q, 34)
        ink.text("our Earth", 230, y - 190, 48, ICE, q)
        p = ease(now, self.at("light", "feel") - 0.1, 0.7)
        up = max(p, 0.01) * 240 * 0.293
        big = 1 + 0.12 * ease(now, self.at("light", "pulling") - 0.1, 0.4)
        ink.arrow(880, y + 40, 880, y + 40 - up, AMB, 9, p, 34)
        ink.text("other Earth", 880, y - 75, 48 * big, AMB, p)
        ink.text("5 minutes left", MID, 560, 66, WHITE, window(t, 0.2, 9))

    # ---- 45 s: the crash
    def crash(self, ink, u, t):
        now, hit = self.now, self.at("touch", "touch") + 0.12
        _, _, _, _, t0, _, r, _ = crash()
        px = 268 / r * lerp(1, 0.66, ease(now, hit + 0.2, 3))
        shake = 16 * math.exp(-3 * max(0, now - hit)) * (now > hit)
        ink.c.save()
        ink.c.translate(shake * math.sin(now * 71), shake * math.cos(now * 57))
        self.stars(ink)
        if now < hit:
            half = 268 + 150 * (hit - now) + 60 * (hit - now) ** 2
            globe(ink, MID, 720 - half, 268, LON_A, 0.0)
            globe(ink, MID, 720 + half, 268, LON_B, 0.0)
        else:
            blobs(ink, t0 + 0.02 + 0.42 * (now - hit), px, 720 + 50 * ease(now, hit + 0.4, 2), up=0.5 * ease(now, hit + 0.4, 2.6))
        ink.c.restore()
        f = math.exp(-5 * (now - hit)) if now >= hit else 0
        if f > 0.01:
            ink.c.drawRect(skia.Rect.MakeWH(1080, 1920), fill(0xFFF3DC, 0.9 * f))
        if self.plain:
            return
        k = self.since("touch", "nearly")
        v = 10.86 * ease(k, -0.1, 1.0)
        ink.text("%.1f km/s" % v, MID, 205, 118, AMB, ease(k, -0.1, 0.3))
        ink.text("39,000 km/h", MID, 305, 56, GREY, ease(k, 1.0, 0.4))

    def sun(self, ink, u, t):
        now, cy = self.now, 620
        self.stars(ink, 0.7)
        globe(ink, MID, cy, 235, now * 0.1, 0.2, "sun", glow=1.0, air=0.0)
        ink.q.drawCircle(MID, cy, 285, fill(0xFF9A2E, 0.5))
        k = self.since("sun", "five")
        s = self.since("sun", "sun")
        for i in range(5):
            q = ease(s, 0.15 + (max(0.1, self.at("sun", "five") - self.at("sun", "sun") - 0.1)) * i / 4, 0.35)
            a0 = -90 + 72 * i + 4
            rr = 330
            path = skia.Path()
            path.addArc(skia.Rect.MakeLTRB(MID - rr, cy - rr, MID + rr, cy + rr), a0, 64)
            ink.path(path, GREY, 12, 0.35, 0)
            path = skia.Path()
            path.addArc(skia.Rect.MakeLTRB(MID - rr, cy - rr, MID + rr, cy + rr), a0, 64 * max(q, 0.001))
            ink.path(path, AMB, 14, q, 0.7)
            e = math.radians(a0 + 32)
            ink.text("%d" % (i + 1), MID + 392 * math.cos(e), cy + 392 * math.sin(e), 58, AMB, q)
        ink.text("5 days of sunlight", MID, 160, 80, AMB, ease(k, 0, 0.4))
        ink.tex(r"E=\frac{1}{2}\cdot\frac{M}{2}\cdot v^2\approx1.8\times10^{32}\ \mathrm{J}", MID, 1230, 78, WHITE, 1, ease(t, 0.2, 2.2), {"v": AMB, "E": ROSE})

    def run(self, now):
        """Seconds of video -> time in the crash, for the later pieces: melting, throwing out, falling back."""
        t0 = crash()[4]
        a, b = self.S["melt"], self.S["escape"]
        if now < self.S["under"]:
            return lerp(t0 + 1.0, t0 + 4.2, (now - a) / (b - a))
        a, b = self.S["wins"] - 0.2, self.S["film"]
        return lerp(t0 + 4.2, crash()[2][-1] - 0.1, min(1, max(0, (now - a) / (b - a))) ** 1.25)

    def stamp(self, ink, tm, a=1.0):
        m = max(0, (tm - crash()[4]) * crash()[5] * 60)
        ink.text("%d h %02d min after" % (m // 60, m % 60), MID, 1345, 56, GREY, a)

    def melt(self, ink, u, t):
        now, tm = self.now, self.run(self.now)
        self.stars(ink)
        blobs(ink, tm, lerp(300, 205, ease(now, self.S["melt"], 4.5)), 740, 0.12 * t, 0.5)
        self.stamp(ink, tm)

    # ---- 62 s: just too slow to get away
    def graph(self, ink, u, t):
        now = self.now
        x0, x1, y0, y1 = 190, 990, 1210, 420
        X = lambda km: x0 + (x1 - x0) * km / 1e6
        Y = lambda v: y0 + (y1 - y0) * (v - 9.6) / 1.9
        k = ease(t, 0, 0.8)
        ink.line([(x0, y0), (lerp(x0, x1, k), y0)], GREY, 4, 0.9, 0)
        ink.line([(x0, y0), (x0, lerp(y0, y1 - 40, k))], GREY, 4, 0.9, 0)
        for v in (10, 10.5, 11):
            ink.line([(x0 - 10, Y(v)), (x0 + 10, Y(v))], GREY, 4, k, 0)
            ink.text("%g" % v, x0 - 24, Y(v), 46, GREY, k, 1)
        for d in (2, 4, 6, 8):
            ink.line([(X(d * 1e5), y0 - 10), (X(d * 1e5), y0 + 10)], GREY, 4, k, 0)
            ink.text("%d00,000" % d, X(d * 1e5), y0 + 46, 38, GREY, k)
        ink.text("starting distance (km)", (x0 + x1) / 2, y0 + 108, 48, WHITE, k)
        ink.text("Speed when they touch (km/s)", MID, 200, 60, WHITE, k)
        esc, q = float(speed(D, 1e30)), ease(now, self.at("escape", "need") - 0.2, 1.1)
        ink.line([(x0, Y(esc)), (lerp(x0, x1, q), Y(esc))], ROSE, 6, q, 0.8, [22, 16])
        ink.text("to escape: 11.2 km/s", x1, Y(esc) - 48, 62, ROSE, ease(now, self.at("escape", "eleven") - 0.2, 0.4), 1)
        q = ease(now, self.S["under"] - 0.1, 2.0)
        km = np.linspace(48000, lerp(48000, 1e6, q), 300)
        v = speed(D, km)
        ok = v > 9.6
        ink.line(np.stack([X(km[ok]), Y(v[ok])], -1), ICE, 7, 1 if q > 0 else 0, 0.8)
        p = ease(now, self.at("under", "arrive") - 0.1, 0.4)
        px, py = X(R0), Y(float(speed(D)))
        ink.line([(px, y0), (px, py)], AMB, 4, p, 0.4, [10, 12])
        ink.dot(px, py, 15 * p, AMB, p)
        ink.text("we start here: 10.9 km/s", px + 34, py + 62, 58, AMB, p, 0)

    def wins(self, ink, u, t):
        now, tm = self.now, self.run(self.now)
        self.stars(ink)
        blobs(ink, tm, 190, 740, 0.4 + 0.12 * t, lerp(0.5, 0.3, u), lerp(1, 0.66, ease(now, self.S["wins"] + 0.4, 2.2)))
        b = ease(now, self.at("wins", "one") - 0.4, 0.4)
        self.stamp(ink, tm, 1 - b)
        ink.text("simulated: 97% stays together", MID, 1345, 60, WHITE, b)
        k = ease(now, self.at("wins", "two") - 0.1, 0.4)
        ink.text("1 + 1 = 1", MID, 205, 128, AMB, k)

    def end(self, ink, u, t):
        now = self.now
        self.stars(ink)
        w = lerp(1.15, -1.15, ease(now, self.at("lava", "just") - 0.1, 1.5))
        r = 345 * (1 + 0.02 * ease(now, self.S["lava"], 4))
        hot = now > self.S["agrees"]
        globe(ink, MID, 720, r, 0.6 + 0.16 * t, 0.3, "patch", "lava", w)
        k = ease(now, self.at("lava", "just") - 0.1, 1.5)
        ink.q.drawCircle(MID, 720, r * 1.02, fill(0xFF5A14, 0.42 * k * hot))
        ink.text("in the film", MID, 235, 76, GREY, window(now, self.S["film"], self.S["agrees"] + 0.1))
        ink.text("in physics", MID, 235, 76, AMB, ease(now, self.at("lava", "just") - 0.1, 0.5))

    def sounds(self, m):
        hit = self.when("touch:touch") + 0.12
        m.riser(0.1, self.when("hook:collide") + 0.3, 0.1)
        m.whoosh("how-0.1", 0.14)
        m.riser("clock:run", "answer", 0.07)
        m.thud("answer+0.1", 0.3)
        m.pops([self.when("day:six") + 0.1 * i for i in range(6)], 0.07)
        m.whoosh("hour-0.2", 0.12)
        m.whoosh("five-0.2", 0.16)
        u = np.arange(int((hit - self.when("light")) * K.SR)) / K.SR    # a low rumble that grows until they touch
        m.add("light", np.sin(2 * PI * 41 * u + 2 * np.sin(2 * PI * 0.7 * u)) * (u / u[-1]) ** 2, 0.2)
        m.add(hit, m.noise(4.5, 30, 260)[int(1.9 * K.SR):] * np.exp(-np.arange(int(4.5 * K.SR) - int(1.9 * K.SR)) / K.SR * 1.3), 0.75)
        m.thud(hit, 0.8, 42)
        m.thud(hit + 0.05, 0.5, 63)
        m.pops([self.when("sun:sun") + 0.15 + 0.2 * i for i in range(5)], 0.08)
        m.thud("melt", 0.25, 45)
        m.whoosh("escape-0.15", 0.1)
        m.thud("wins:one", 0.4, 48)
        m.add("lava:just", m.noise(2.8, 60, 500), 0.16)


if __name__ == "__main__":
    Film.main()
