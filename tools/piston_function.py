"""The Bessel piston function, from a loudspeaker to a star: a 1080x1920, 60 fps maths Short in a serious style, no people.

    python tools/piston_function.py out.mp4                          the whole video
    python tools/piston_function.py --stills hook+1,zero+2 dir       a few frames as pictures, to check them

Needs: pip install skia-python kokoro-onnx soundfile matplotlib scipy numba "misaki[en]", and the free Kokoro voice.
The words are in piston_script.py.

Everything drawn is calculated, not faked:
    far field    D(theta) = 2 J1(x) / x,  x = k a sin(theta)          rigid disc in an infinite wall (Rayleigh)
    from         (1/pi) * integral over the unit disc of exp(i x r cos(phi)) r dr dphi = 2 J1(x) / x
    resistance   R / (rho c) = 1 - 2 J1(2ka) / (2ka)                  Rayleigh, Theory of Sound, section 302
    light        I = (2 J1(x) / x)^2, first dark ring x = 3.8317, sin(theta) = 1.22 wavelength / d     (Airy, 1835)
    sound field  the Rayleigh integral, summed over the disc for every point of the picture
Checked by numerical integration: the disc integral matches 2 J1(x)/x, and adding up D^2 over the half space gives R.
Sources: COMSOL "Baffled piston radiation"; Aarts and Janssen (R1 = 1 - 2J1(2ka)/(2ka)); Wikipedia "Airy disk".
"""
import argparse
import functools
import math
import os
import subprocess
import sys
import tempfile
import wave
import zlib
from itertools import combinations
from multiprocessing import Pool

import numpy as np
import skia
from numba import njit
from scipy.special import j0, j1

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "audio_tools")]
from pendulum_video import word_times  # noqa: E402
from piston_script import SCRIPT  # noqa: E402

W, H, FPS, SR, PI = 1080, 1920, 60, 24000, math.pi
SPEED = 0.80                    # a touch calmer than the usual 0.83
Z1 = 3.8317059702
MID, CAPY = 540, 1490
BG, ICE, AMB, ROSE, WHITE, GREY = 0x070B14, 0x86D3FF, 0xFFC163, 0xFF6C93, 0xEDF2FB, 0x8593AE
GOLD = 0xFFE3B0


def D(x):
    x = np.asarray(x, float)
    return np.where(np.abs(x) < 1e-6, 1.0, 2 * j1(x) / np.where(np.abs(x) < 1e-6, 1, x))


# ------------------------------------------------------------------ small helpers
def rgb(h, a=1.0):
    return skia.Color((h >> 16) & 255, (h >> 8) & 255, h & 255, int(255 * max(0, min(1, a))))


def mix(a, b, k):
    k = max(0.0, min(1.0, k))
    return sum(int(round(((a >> s) & 255) * (1 - k) + ((b >> s) & 255) * k)) << s for s in (16, 8, 0))


def arr(h):
    return np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], np.float32)


def ease(t, a, d=0.6):
    x = max(0.0, min(1.0, (t - a) / d))
    return x * x * x * (x * (6 * x - 15) + 10)


def lerp(a, b, k):
    return a + (b - a) * k


def window(t, a, b, d=0.45):
    return ease(t, a - d / 2, d) * (1 - ease(t, b - d / 2, d))


def pen(col, w, a=1.0, dash=None):
    p = skia.Paint(Color=rgb(col, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                   StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    if dash:
        p.setPathEffect(skia.DashPathEffect.Make(dash, 0))
    return p


def fill(col, a=1.0):
    return skia.Paint(Color=rgb(col, a), AntiAlias=True)


def poly(pts, close=False):
    return skia.Path.Polygon([skia.Point(float(x), float(y)) for x, y in pts], close)


# ------------------------------------------------------------------ typeset maths (Computer Modern, the TeX typeface)
@functools.lru_cache(None)
def typeset(tex):
    """TeX -> [(path, key, x)], width, height, depth at size 100. key names the glyph so it can be coloured."""
    import matplotlib
    from matplotlib.font_manager import FontProperties
    from matplotlib.ft2font import LoadFlags
    from matplotlib.mathtext import MathTextParser
    matplotlib.rcParams["mathtext.fontset"] = "cm"
    w, h, d, glyphs, rects = MathTextParser("path").parse("$" + tex + "$", dpi=72, prop=FontProperties(size=100))
    out = []
    for font, size, num, index, ox, oy in glyphs:
        font.set_size(size * 10, 72)
        font.load_glyph(index, flags=LoadFlags.NO_HINTING)
        v, codes = font.get_path()
        v = np.asarray(v) / 10
        p, i = skia.PathBuilder(), 0
        q = [(ox + x, -(oy + y)) for x, y in v]
        while i < len(codes):
            c = codes[i]
            if c == 1:
                p.moveTo(*q[i])
            elif c == 2:
                p.lineTo(*q[i])
            elif c == 3:
                p.quadTo(*q[i], *q[i + 1])
                i += 1
            elif c == 4:
                p.cubicTo(*q[i], *q[i + 1], *q[i + 2])
                i += 2
            elif c == 79:
                p.close()
            i += 1
        out.append((p.detach(), (font.family_name, num), ox))
    for x, y, rw, rh in rects:
        out.append((skia.Path.Rect(skia.Rect.MakeXYWH(x, -y - rh, rw, rh)), "bar", x))
    return out, w, h, d


@functools.lru_cache(None)
def glyph_key(tex):
    return typeset(tex)[0][0][1]


class Ink:
    """Draws on the picture and, for anything that glows, on a quarter-size copy that is blurred and added at the end."""

    def __init__(self):
        self.s, self.g = skia.Surface(W, H), skia.Surface(W // 4, H // 4)
        self.c, self.q = self.s.getCanvas(), self.g.getCanvas()
        self.q.scale(0.25, 0.25)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.hypot((xx - MID) / 900, (yy - 760) / 1300)
        v = (1.55 - 0.85 * np.clip(r, 0, 1) ** 1.2)[..., None] * arr(BG) + np.random.default_rng(1).uniform(-0.9, 0.9, (H, W, 1))
        self.bg = image(np.clip(v, 0, 255))

    def begin(self):
        self.c.drawImage(self.bg, 0, 0)
        self.q.clear(0xFF000000)

    def end(self):
        p = skia.Paint(BlendMode=skia.BlendMode.kPlus, ImageFilter=skia.ImageFilters.Blur(5, 5))
        self.g2 = getattr(self, "g2", None) or skia.Surface(W // 4, H // 4)
        self.g2.getCanvas().clear(0xFF000000)
        self.g2.getCanvas().drawImage(self.g.makeImageSnapshot(), 0, 0, skia.SamplingOptions(), p)
        self.c.drawImageRect(self.g2.makeImageSnapshot(), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear),
                             skia.Paint(BlendMode=skia.BlendMode.kPlus))

    def push(self, a):
        for c in (self.c, self.q):
            c.saveLayerAlpha(None, int(255 * max(0, min(1, a))))

    def pop(self):
        self.c.restore()
        self.q.restore()

    def path(self, p, col, w, a=1.0, glow=0.6, dash=None):
        if a < 0.01:
            return
        self.c.drawPath(p, pen(col, w, a, dash))
        if glow > 0:
            self.q.drawPath(p, pen(col, w + 5, a * glow))

    def line(self, pts, col, w, a=1.0, glow=0.6, dash=None, close=False):
        if len(pts) > 1 and a >= 0.01:
            self.path(poly(pts, close), col, w, a, glow, dash)

    def dot(self, x, y, r, col, a=1.0, glow=1.0):
        self.c.drawCircle(x, y, r, fill(col, a))
        if glow > 0:
            self.q.drawCircle(x, y, r * 1.9, fill(col, a * glow))

    def tex(self, s, x, y, size, col=WHITE, a=1.0, show=1.0, tint=None, align=0.5, glow=0.12, dim=None):
        """Maths centred on y. show 0..1 writes it on from the left. tint {'x': colour}. dim (first, last, alpha) fades glyphs."""
        if a < 0.01 or show <= 0:
            return
        gs, w, h, d = typeset(s)
        k = size / 100
        keys = {glyph_key(n): c for n, c in (tint or {}).items()}
        for c, gl in ((self.c, 1), (self.q, glow)):
            if gl <= 0:
                continue
            c.save()
            c.translate(x - w * k * align, y + (h - 2 * d) * k / 2)
            c.scale(k, k)
            for i, (p, key, gx) in enumerate(gs):
                b = ease(show * 1.35, gx / max(w, 1), 0.35)
                if dim and dim[0] <= i <= dim[1]:
                    b *= dim[2]
                if b > 0.01:
                    c.drawPath(p, fill(keys.get(key, col), a * b * gl))
            c.restore()

    def text(self, s, x, y, size, col=GREY, a=1.0, align=0.5):
        if a > 0.01:
            f = serif(size)
            self.c.drawString(s, x - f.measureText(s) * align, y + size * 0.33, f, fill(col, a))

    def arrow(self, x0, y0, x1, y1, col, w, a=1.0, head=16, glow=0.6):
        d = math.hypot(x1 - x0, y1 - y0)
        if d < 2:
            return
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        hd = min(head, d * 0.7)
        self.line([(x0, y0), (x1 - ux * hd * 0.7, y1 - uy * hd * 0.7)], col, w, a, glow)
        self.c.drawPath(poly([(x1, y1), (x1 - ux * hd - uy * hd * 0.42, y1 - uy * hd + ux * hd * 0.42),
                              (x1 - ux * hd + uy * hd * 0.42, y1 - uy * hd - ux * hd * 0.42)], True), fill(col, a))


@functools.lru_cache(None)
def serif(size):
    f = skia.Font(skia.FontMgr().makeFromFile(os.path.join(ROOT, "assets", "fonts", "katex", "KaTeX_Main-Regular.ttf")), size)
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    return f


def image(v, alpha=None):
    """float or uint8 H x W x 3 picture -> skia image."""
    b = np.empty(v.shape[:2] + (4,), np.uint8)
    b[..., :3] = v
    b[..., 3] = 255 if alpha is None else alpha
    return skia.Image.fromarray(b, colorType=skia.kRGBA_8888_ColorType)


CUBIC = skia.SamplingOptions(skia.CubicResampler.Mitchell())


# ------------------------------------------------------------------ 3D
class Cam:
    """Looks at (0, 0, cz) from azimuth az and height el (radians). z is up. px = pixels per unit at the centre."""

    def __init__(self, az, el, px, cx=MID, cy=700, dist=4.2, cz=0.0, R=1.0):
        self.f = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
        self.r = np.array([-math.sin(az), math.cos(az), 0.0])
        self.u = np.cross(self.f, self.r)
        self.d, self.px, self.cx, self.cy, self.o = dist * R, px, cx, cy, np.array([0, 0, cz])

    def __call__(self, p):
        p = np.asarray(p, float) - self.o
        z = p @ self.f
        k = self.px * self.d / (self.d - z)
        return np.stack([self.cx + (p @ self.r) * k, self.cy - (p @ self.u) * k], -1), z


def surface(ink, h, R, cam, shade, a=1.0, solid=0.9, rings=26, spokes=30, wire=1.0, lw=2.2):
    """The surface z = h(r) for r <= R. shade(z, r) -> 0..1 brightness and colour array. Lines behind a hill are hidden."""
    nr, nt = 64, 96
    r = np.linspace(0, R, nr) + 1e-9
    th = np.linspace(0, 2 * PI, nt + 1)[:-1]
    z = h(r)
    P = np.stack([r[:, None] * np.cos(th), r[:, None] * np.sin(th), np.repeat(z[:, None], nt, 1)], -1)
    S, dep = cam(P)
    col = shade(z, r)
    i, j = np.meshgrid(np.arange(nr - 1), np.arange(nt), indexing="ij")
    A, B = i * nt + j, i * nt + (j + 1) % nt
    C, E = A + nt, B + nt
    dq = dep.reshape(-1)[np.stack([A, B, C, E])].mean(0).ravel()
    order = np.argsort(dq)
    idx = np.stack([A, B, C, B, E, C], -1).reshape(-1, 6)[order].ravel()
    base = arr(BG) * 1.3
    # light from the camera's side gives the hill its shape
    dz = np.gradient(z, r)
    n = np.stack([-dz[:, None] * np.cos(th), -dz[:, None] * np.sin(th), np.ones((nr, nt))], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    lit = np.clip(n @ (cam.f * 0.55 + cam.r * 0.5 + np.array([0, 0, 0.45])), 0, 1)
    edge = np.clip((R - r) / (0.16 * R), 0, 1)[:, None]
    vc = base + (col[:, None, :] * 0.42 - base * 0.3) * (0.18 + 0.82 * lit[..., None])
    vc = np.clip(vc, 0, 255).astype(np.uint32).reshape(-1, 3)
    al = (np.repeat(edge, nt, 1).ravel() * 255 * solid * a).astype(np.uint32)
    cols = ((al << 24) | (vc[:, 0] << 16) | (vc[:, 1] << 8) | vc[:, 2]).tolist()
    pts = [skia.Point(x, y) for x, y in S.reshape(-1, 2).tolist()]
    v = skia.Vertices(skia.Vertices.kTriangles_VertexMode, pts, None, cols, idx.tolist())
    ink.c.drawVertices(v, skia.Paint(AntiAlias=True), skia.BlendMode.kDst)
    if wire <= 0.01:
        return
    lr = np.linspace(R / rings, R, rings)
    t = np.linspace(0, 2 * PI, 145)
    L1 = np.stack([lr[:, None] * np.cos(t), lr[:, None] * np.sin(t), np.repeat(h(lr)[:, None], 145, 1)], -1)
    rr = np.linspace(0, R, 97) + 1e-9
    ta = np.linspace(0, 2 * PI, spokes + 1)[:-1]
    L2 = np.stack([np.cos(ta)[:, None] * rr, np.sin(ta)[:, None] * rr, np.repeat(h(rr)[None], spokes, 0)], -1)
    tabr = np.linspace(0, R, 400)
    tabz = h(tabr + 1e-9)
    for L, strong in ((L1, 1.0), (L2, 0.42)):
        eye = cam.f * cam.d + cam.o
        s = (np.linspace(0.015, 0.62, 34) ** 1.25)[:, None, None, None]
        q = L[None] + (eye - L)[None] * s
        rq = np.hypot(q[..., 0], q[..., 1])
        hid = ((np.interp(rq, tabr, tabz) - q[..., 2]) * (rq < R)).max(0)
        vis = np.clip(1 - hid / 0.02 / max(1e-3, np.ptp(tabz) + 0.05), 0, 1)
        S, _ = cam(L)
        n, m = L.shape[:2]
        step = 6
        for q in range(n):
            for b in range(0, m - 1, step):
                k = slice(b, min(m, b + step + 1))
                vv = float(vis[q, k].mean())
                rad = float(np.hypot(*L[q, b + (step // 2 if b + step // 2 < m else 0), :2]))
                fade = min(1, max(0, (R * 1.03 - rad) / (0.25 * R)))
                if strong < 1 and rad < R * 0.07:
                    continue
                al = a * wire * vv * fade * strong
                if al < 0.02:
                    continue
                cc = shade(np.array([float(L[q, b, 2])]), np.array([rad]))[0]
                c = (int(min(255, cc[0])) << 16) | (int(min(255, cc[1])) << 8) | int(min(255, cc[2]))
                ink.line(S[q, k], c, lw, al * 0.9, 0.26)


def sound_shade(z, r):
    """Blue above zero, rose below."""
    k = np.clip(np.abs(z) / 0.16, 0, 1)[:, None] ** 0.7
    c = np.where((z >= 0)[:, None], arr(ICE), arr(ROSE))
    return arr(0x35507E) * (1 - k) + c * k


def light_shade(z, r):
    k = np.clip(np.abs(z) / 0.05, 0, 1)[:, None] ** 0.6
    return arr(0x4A3F3A) * (1 - k) + arr(GOLD) * k


# ------------------------------------------------------------------ the sound field (Rayleigh integral)
A_PX, NX, NY, CELL = 62, 135, 226, 4


@njit(fastmath=True, cache=True)
def _field(ka, x, y, px, py, wt, eps):
    re, im = np.zeros((len(y), len(x)), np.float32), np.zeros((len(y), len(x)), np.float32)
    for i in range(len(y)):
        for j in range(len(x)):
            a = b = 0.0
            for s in range(len(px)):
                d = math.sqrt((x[j] - px[s]) ** 2 + py[s] ** 2 + y[i] ** 2 + eps)
                a += wt[s] * math.cos(ka * d) / d
                b += wt[s] * math.sin(ka * d) / d
            re[i, j], im[i, j] = a, b
    return re, im


@functools.lru_cache(4)
def field(ka):
    n, m = 13, 22
    r = (np.arange(n) + 0.5) / n
    f = (np.arange(m) + 0.5) / m * PI
    px, py = (r[:, None] * np.cos(f)).ravel(), (r[:, None] * np.sin(f)).ravel()
    wt = np.repeat(r, m) / (n * m) * 2 * PI
    x, y = (np.arange(NX) + 0.5) * CELL / A_PX, (np.arange(NY) + 0.5) * CELL / A_PX
    # half the disc, both sides of the picture's middle: use the mirror
    re, im = _field(ka, x, y, np.concatenate([px]), py, wt, 0.006)
    d = np.sqrt(x[None] ** 2 + y[:, None] ** 2 + 0.6)
    g = d ** 0.62 * 0.62 * (1 + 0.25 * min(ka, 4)) / 1.6       # evens out the fading with distance, so the shape can be seen
    p = (re + 1j * im) * g
    return np.concatenate([p[:, ::-1], p], 1)[::-1]


def field_image(ka, phase, a=1.0):
    p = np.tanh((field(ka) * np.exp(-1j * phase)).real * 1.25)
    yy = np.arange(p.shape[0])[:, None] / p.shape[0]
    p = p * np.clip(yy / 0.2, 0, 1)
    al = np.abs(p)[..., None] ** 1.15 * 0.82 * a
    col = np.where(p[..., None] > 0, arr(ICE), arr(ROSE) * 0.9)
    return image(col * al, (al[..., 0] * 255).astype(np.uint8))


def airy_image(n, half, stars, k=1.0):
    """The Airy pattern, n x n pixels covering -half..half in x. stars = [(x position, brightness)]. Rings are brightened to be seen."""
    g = (np.arange(n) + 0.5) / n * 2 * half - half
    X, Y = np.meshgrid(g, g)
    I = sum(b * np.interp(np.hypot(X - s, Y), RTAB, ITAB) for s, b in stars)
    v = np.clip(I, 0, 1.6) ** 0.38
    e = np.clip((half - np.hypot(X, Y)) / (0.3 * half), 0, 1)
    v = (v * e * e * (3 - 2 * e))[..., None]
    c = arr(0xC98A4A) * np.clip(v * 2.2, 0, 1) * (1 - v) + arr(GOLD) * v + 60 * np.clip(v - 0.75, 0, 1)
    return image(np.clip(c, 0, 255) * k, np.clip(v[..., 0] * 330 * k, 0, 255).astype(np.uint8))


RTAB = np.linspace(0, 60, 6001)
ITAB = D(RTAB) ** 2


# ------------------------------------------------------------------ voice
def speak(cache):
    clips, words = {}, {}
    os.makedirs(cache, exist_ok=True)
    for sid, text, _ in SCRIPT:
        path = os.path.join(cache, "%s-%08x.npz" % (sid, zlib.crc32(("%s|%s" % (text, SPEED)).encode())))
        if not os.path.exists(path):
            import lively_man
            s, tail = lively_man.sentence(text, SPEED)
            g2p = lively_man._load()[1]
            ph = [len(g2p(w.strip(",.?"))[0].replace("ˈ", "").replace("ˌ", "")) for w in text.split()]
            np.savez(path, s=s, ph=ph, tail=tail)
        z = np.load(path)
        clips[sid], words[sid] = (z["s"], int(z["tail"])), word_times(text.split(), z["ph"], z["s"])
    return clips, words


# ------------------------------------------------------------------ the video
class Film:
    def __init__(self, cache):
        self.clips, wd = speak(cache)
        self.S, self.E, self.words, t = {}, {}, [], 0.35
        for sid, _t, gap in SCRIPT:
            s, tail = self.clips[sid]
            d = (len(s) - tail) / SR
            self.S[sid], self.E[sid] = t, t + d
            self.words.append([(w, t + a, t + b) for w, a, b in wd[sid]])
            t += d + gap
        self.W = {sid: [w[1] for w in ws] for (sid, _, _), ws in zip(SCRIPT, self.words)}
        self.dur = t
        self.chunks = []
        for ws in self.words:
            cur = []
            for w in ws:
                cur.append(w)
                if w[0][-1] in ",.?":
                    self.chunks += self.split(cur)
                    cur = []
        # the pitch sweep of the beam scene, with its phase added up so the waves never jump
        S = self.S
        self.sweep = (self.W["high"][0] + 0.2, S["power"] - 1.6)
        self.pt = np.arange(0, self.dur + 1, 1 / 240)
        self.phase = np.cumsum([1.6 + 0.62 * self.ka(x) for x in self.pt]) / 240 * 2.3

    @staticmethod
    def split(ws):
        """One phrase into caption lines of up to 25 letters, as even as possible, so no word is left on its own."""
        size = lambda q: len(" ".join(w[0] for w in q))
        n = math.ceil(size(ws) / 25)
        best = min(((max(size(ws[i:j]) for i, j in zip((0,) + c, c + (len(ws),))), c) for c in combinations(range(1, len(ws)), n - 1)))[1]
        return [ws[i:j] for i, j in zip((0,) + best, best + (len(ws),))]

    def ka(self, t):
        a, b = self.sweep
        return round(lerp(1.0, 9.0, ease(t, a, b - a)), 3)

    def ph(self, t):
        return float(np.interp(t, self.pt, self.phase))

    def draw(self, ink, t):
        S = self.S
        cuts = [("hook", 0), ("side2d", S["points"]), ("rays", S["far"]), ("disc", S["add"]), ("graph", S["ahead"]), ("key", S["key"]),
                ("beam", S["low"]), ("power", S["power"]), ("light", S["light"]), ("star", S["star"]), ("end", S["end"]), (None, self.dur + 9)]
        ink.begin()
        for (n, a), (_, b) in zip(cuts, cuts[1:]):
            a, b = a - 0.3, b - 0.3
            k = window(t, a, b, 0.5) if n != "hook" else 1 - ease(t, b - 0.25, 0.5)
            if n == "end":
                k = ease(t, a - 0.25, 0.5)
            if k > 0.004:
                if k < 0.995:
                    ink.push(k)
                getattr(self, "s_" + n)(ink, t)
                if k < 0.995:
                    ink.pop()
        ink.end()
        self.caption(ink, t)
        black = max(1 - ease(t, -0.35, 0.45), ease(t, self.dur - 0.25, 0.25) * 0.6)
        if black > 0.01:
            ink.c.drawColor(rgb(BG, black))

    def caption(self, ink, t):
        cur = None
        for k, ch in enumerate(self.chunks):
            nxt = self.chunks[k + 1][0][1] if k + 1 < len(self.chunks) else 1e9
            if ch[0][1] - 0.06 <= t < min(nxt - 0.06, ch[-1][2] + 0.5):
                cur = ch
        if not cur:
            return
        size, f = 72, serif(72)
        ws = [w[0].rstrip(".") for w in cur]
        gap = f.measureText(" ")
        wid = [f.measureText(w) for w in ws]
        tot = sum(wid) + gap * (len(ws) - 1)
        s = min(1, 960 / tot)
        ink.c.save()
        ink.c.translate(MID, CAPY)
        ink.c.scale(s, s)
        x = -tot / 2
        for w, wd, q in zip(ws, wid, cur):
            ink.c.drawString(w, x, size * 0.33, f, pen(BG, 14, 0.8))
            ink.c.drawString(w, x, size * 0.33, f, fill(WHITE, 0.42 + 0.58 * ease(t, q[1] - 0.08, 0.14)))
            x += wd + gap
        ink.c.restore()

    # -------------------------------------------------------------- 3D opening: the function, which flattens into the disc
    def s_hook(self, ink, t):
        S, Wd = self.S, self.W
        flat = ease(t, S["disc"] - 0.55, 1.1)
        side = ease(t, self.E["speaker"] - 0.5, 1.6)
        az = 0.5 + 0.16 * t
        el = lerp(lerp(0.62, 0.42, ease(t, 0, 5)), lerp(0.42, 0.0, side), flat)
        if flat < 1:
            R = 15.0
            cam = Cam(az, el, 31 * lerp(0.94, 1.06, ease(t, 0, 6)), cy=lerp(810, 820, flat), R=R, cz=2.0 * (1 - flat))
            k = (1 - flat) * (0.2 + 0.8 * ease(t, -0.35, 1.5))
            surface(ink, lambda r: 9.2 * k * D(r), R, cam, lambda z, r: sound_shade(z / 9.2, r), a=1 - ease(t, S["disc"] - 0.1, 0.6))
        b = 1 - ease(t, S["disc"] - 0.6, 0.4)
        ink.tex(r"\dfrac{2\,J_1(x)}{x}", MID, 1255, 104, a=b, show=ease(t, 0.5, 1.4) * 1.0, tint={"x": AMB})
        a = ease(t, S["disc"] - 0.3, 0.7)
        if a > 0.01:
            self.piston3d(ink, t, Cam(az, el, lerp(300, A_PX, side), cy=lerp(820, 1240, side), dist=7), a, side)

    def piston3d(self, ink, t, cam, a, side=0.0, light=0.0):
        S = self.S
        move = ease(t, self.W["disc"][8] - 0.2, 0.6) * (1 - light)
        z = 0.13 * math.sin((t - self.W["disc"][8]) * 5.0) * move * (1 - side)
        g = np.arange(-9, 9.01, 0.5)
        wall = a * ease(t, self.W["disc"][4] - 0.2, 0.8)
        u = np.linspace(-9, 9, 37)
        for v in g:
            for P in (np.stack([u, np.full(37, v), 0 * u], -1), np.stack([np.full(37, v), u, 0 * u], -1)):
                Q, dep = cam(P)
                for b in range(0, 36, 3):
                    r = math.hypot(P[b + 1, 0], P[b + 1, 1])
                    k = max(0, 1 - r / 7.5)
                    if k > 0.02 and dep[b:b + 4].max() < 5.5:
                        ink.line(Q[b:b + 4], 0x4C6797, 1.5, wall * k * 0.55 * (1 - 0.6 * side), 0)
        th = np.linspace(0, 2 * PI, 121)
        ring = np.stack([np.cos(th), np.sin(th), 0 * th], -1)
        hole = cam(ring * 1.05)[0]
        top = cam(ring + [0, 0, z])[0]
        ink.c.drawPath(poly(hole, True), fill(0x03050A, a))
        ink.line(hole, GREY, 2, a * 0.8, 0)
        if light:
            return
        # the disc: its side, then its face
        low = cam(ring + [0, 0, min(0, z) - 0.02])[0]
        for b in range(0, 120, 5):
            ink.line([low[b], top[b]], ICE, 1.5, a * 0.35 * min(1, abs(z) * 12), 0)
        ink.c.drawPath(poly(top, True), fill(0x16304D, a * 0.96))
        for q in (0.25, 0.5, 0.75):
            ink.line(cam(ring * [q, q, 1] + [0, 0, z])[0], ICE, 1.4, a * 0.4 * (1 - side), 0)
        ink.line(top, ICE, 4, a, 0.9)
        # waves leaving it, once it is a loudspeaker
        k0 = S["speaker"]
        for n in range(8):
            q = t - k0 - 0.1 - n * 0.63
            if 0 < q < 3.2:
                R = 0.35 + 1.15 * q
                al = a * (1 - q / 3.2) ** 1.4 * min(1, q * 3) * (1 - side) * 0.8
                f = np.linspace(0, PI, 61)
                for w in (0, PI / 3, 2 * PI / 3):
                    ink.line(cam(np.stack([R * np.cos(f) * math.cos(w), R * np.cos(f) * math.sin(w), R * np.sin(f)], -1))[0], ICE, 2, al * 0.6, 0.4)
                ink.line(cam(np.stack([R * np.cos(th), R * np.sin(th), 0 * th], -1))[0], ICE, 2.4, al, 0.4)

    # -------------------------------------------------------------- the disc from the side, and its real sound field
    def baseline(self, ink, y, half, a=1.0, wob=0.0):
        ink.line([(0, y), (MID - half - 5, y)], GREY, 2.5, 0.6 * a, 0)
        ink.line([(MID + half + 5, y), (W, y)], GREY, 2.5, 0.6 * a, 0)
        ink.line([(MID - half, y + wob), (MID + half, y + wob)], ICE, 7, a, 1)

    def s_side2d(self, ink, t):
        S, y0 = self.S, 1240
        t0 = S["points"]
        k = ease(t, self.W["points"][6] - 0.2, 1.4)
        if k > 0:
            im = field_image(7.0, (t - t0) * 7.0 * 1.55, k)
            ink.c.drawImageRect(im, skia.Rect.MakeXYWH(0, y0 - NY * CELL, W, NY * CELL), CUBIC)
        for i in range(7):
            x = MID + (i - 3) / 3 * A_PX * 0.92
            b = t0 + 0.12 * i
            ink.dot(x, y0, 7 * ease(t, b - 0.1, 0.3), WHITE)
            for n in range(9):
                r = (t - b - n * 0.58) * 155
                if 0 < r < 900:
                    ink.c.drawArc(skia.Rect.MakeXYWH(x - r, y0 - r, 2 * r, 2 * r), 180, 180, False,
                                  pen(ICE, 2, 0.75 * (1 - r / 900) ** 1.2 * (1 - k)))
        self.baseline(ink, y0, A_PX)

    # -------------------------------------------------------------- far away: parallel rays, one path longer than the next
    def s_rays(self, ink, t):
        Wd, y0, a = self.W, 1190, 290
        th = 0.62 * ease(t, Wd["far"][4] - 0.5, 1.2)
        s, c = math.sin(th), math.cos(th)
        ink.line([(MID, y0), (MID, y0 - 900)], GREY, 2, 0.55 * ease(t, Wd["far"][3] - 0.6, 0.5), 0, (3, 14))
        lam, xs = 175.0, np.linspace(-a, a, 9)
        out = ease(t, self.S["far"] - 0.4, 0.9)
        ph = t * 5.2
        q = np.linspace(0, 1, 150)
        for i, x in enumerate(xs):
            L = 1000 * out
            u = q * L
            w = 13 * np.sin(2 * PI * u / lam - ph) * np.clip(u / 60, 0, 1)
            fade = 0.75
            P = np.stack([MID + x + u * s + w * c, y0 - u * c + w * s], -1)
            for b in range(0, 149, 12):
                ink.line(P[b:b + 13], ICE, 2.6, fade * (1 - b / 160), 0.45)
            n0 = (ph / (2 * PI) + 0.25) % 1
            for n in range(6):
                v = (n + n0) * lam
                if 30 < v < L:
                    ink.dot(MID + x + v * s + 13 * c, y0 - v * c + 13 * s, 6, WHITE, 1 - v / 1050, 0.7)
        # the front, square to the rays, through the right-hand edge: the middle's wave has a sin(theta) further to go
        k = ease(t, Wd["far"][5] - 0.1, 0.7)
        if k > 0:
            ex, ey = MID + a, y0
            ink.line([(ex + 40 * c, ey + 40 * s), (ex + 40 * c - (640 * c) * k, ey + 40 * s - 640 * s * k)], WHITE, 3, 0.9 * k, 0.4)
            d = a * s * k
            ink.line([(MID, y0), (MID + d * s, y0 - d * c)], AMB, 8, k, 1)
            for q in (0, 45, 90, 135):
                ink.c.drawCircle(MID + d * s + 30 + q, y0 - d * c - 62, 36, fill(BG, 0.55 * k))
            ink.tex(r"a\,\sin\theta", MID + d * s + 26, y0 - d * c - 62, 60, AMB, k, align=0.1)
        if th > 0.05:
            r = 330
            f = np.linspace(0, th, 24)
            ink.line(np.stack([MID + r * np.sin(f), y0 - r * np.cos(f)], -1), AMB, 4, 1, 0.8)
            ink.c.drawCircle(MID + 395 * math.sin(th / 2), y0 - 395 * math.cos(th / 2), 46, fill(BG, 0.75))
            ink.tex(r"\theta", MID + 395 * math.sin(th / 2), y0 - 395 * math.cos(th / 2), 74, AMB, ease(th, 0.1, 0.3))
        self.baseline(ink, y0, a)
        ink.tex(r"a", MID + a / 2, y0 + 58, 60, WHITE, k)
        ink.line([(MID, y0 + 24), (MID + a, y0 + 24)], GREY, 2, k, 0)

    # -------------------------------------------------------------- the integral: stripes on the disc -> rings -> J1
    def s_disc(self, ink, t):
        S, Wd = self.S, self.W
        K, R, cy, n = 11.0, 290, 510, 290
        t_ring, t_j0, t_rings, t_j1, t_res = S["ring"], Wd["jzero"][4] - 0.2, Wd["rings"][2] - 0.2, S["jone"], S["result"]
        gone = ease(t, t_res - 0.3, 0.7)
        g = ((np.arange(n) + 0.5) / n * 2 - 1) * 1.02
        X, Y = np.meshgrid(g, g)
        rr = np.hypot(X, Y)
        rd = 0.66
        wave_ = np.cos(K * X - (t - S["add"]) * 2.4 * (1 - ease(t, t_ring - 0.5, 0.6)))
        if t > t_ring - 0.5:
            wave_ = np.cos(K * X)
        rsum = ease(t, t_rings, S["jone"] - t_rings - 0.1) * 1.02
        done = np.clip((rsum - rr) / 0.02, 0, 1) if t > t_rings else 0.0
        # the one ring blends from stripes to a single shade: its average, J0
        kr = ease(t, t_j0, 0.7)
        band = np.clip((0.075 - np.abs(rr - rd)) / 0.012, 0, 1) * ease(t, t_ring - 0.1, 0.4)
        p = wave_ * (1 - kr * band) + j0(K * rr) * 2.2 * kr * band
        p = p * (1 - done) + j0(K * rr) * 1.35 * done
        on = 0.62 * (1 - 0.72 * ease(t, t_ring - 0.1, 0.4))
        on = on + (0.95 - on) * np.maximum(band * (1 - ease(t, t_j1, 0.4)), done)
        appear = np.clip((ease(t, S["add"] - 0.2, 1.3) * 1.1 - rr) / 0.08, 0, 1)
        al = np.clip(np.abs(p), 0, 1) ** 0.9 * on * np.clip((1 - rr) / 0.012, 0, 1) * appear * (1 - gone)
        col = np.where(p[..., None] > 0, arr(ICE), arr(ROSE))
        ink.c.drawImageRect(image(col * al[..., None], (al * 255).astype(np.uint8)), skia.Rect.MakeXYWH(MID - R * 1.02, cy - R * 1.02, 2.04 * R, 2.04 * R), CUBIC)
        a = 1 - gone
        f = np.linspace(0, 2 * PI, 121)
        ink.line(np.stack([MID + R * np.cos(f), cy + R * np.sin(f)], -1), ICE, 3.5, a, 0.8)
        # walk round the ring
        kw = ease(t, t_ring - 0.1, 0.4) * (1 - ease(t, t_j0 + 0.1, 0.6))
        if kw > 0:
            e = 2 * PI * ease(t, t_ring + 0.1, t_j0 - t_ring - 0.2)
            f = np.linspace(0, e, 100)
            ink.line(np.stack([MID + R * rd * np.cos(f), cy - R * rd * np.sin(f)], -1), AMB, 4, kw, 0.9)
            ink.dot(MID + R * rd * math.cos(e), cy - R * rd * math.sin(e), 11, AMB, kw)
        if t > t_rings:
            ink.c.drawCircle(MID, cy, R * min(1, rsum), pen(AMB, 4, a * (1 - ease(t, t_j1, 0.4))))
        # equations
        ey, tint = 965, {r"\theta": AMB}
        full = r"\int_0^{a}\int_0^{2\pi} e^{\,i k r \sin\theta\,\cos\varphi}\;d\varphi\;\,r\,dr"
        ka_ = 1 - ease(t, t_ring - 0.2, 0.4)
        ink.tex(full, MID, ey, 80, a=ka_, show=ease(t, Wd["add"][1], 1.6), tint=tint)
        def row(left, right, size, m, b, show):
            """An equation whose right-hand side writes itself on while the left-hand side makes room for it."""
            k = lerp(80, size, m) / 100
            wl, wr = typeset(left)[1] * k, typeset(right)[1] * size / 100
            gap = 0.22 * size
            x = lerp(MID - wl / 2, MID - (wl + gap + wr) / 2, m)
            c = {**tint, "J": ICE}
            ink.tex(left, x, ey, 100 * k, a=b, tint=c, align=0)
            ink.tex(right, x + wl + gap, ey, size, a=b, show=show, tint=c, align=0)
        b = window(t, t_ring, t_rings - 0.05, 0.4)
        row(r"\int_0^{2\pi} e^{\,i k r \sin\theta\,\cos\varphi}\;d\varphi", r"=\,2\pi\,J_0(k r \sin\theta)", 64, ease(t, t_j0 - 0.4, 0.6), b, ease(t, t_j0, 0.9))
        b = window(t, t_rings, t_res - 0.25, 0.4)
        row(r"\int_0^{a} J_0(k r \sin\theta)\;r\,dr", r"=\,a^2\,\dfrac{J_1(k a \sin\theta)}{k a \sin\theta}", 62, ease(t, t_j1 - 0.3, 0.6), b, ease(t, t_j1 + 0.1, 0.9))
        # J0, traced as the ring grows
        pa = ease(t, t_j0 + 0.2, 0.6) * a
        if pa > 0:
            x0, x1, y0, hh = 190, 890, 1265, 110
            ink.line([(x0, y0), (x1, y0)], GREY, 2, 0.7 * pa, 0)
            ink.line([(x0, y0 - hh - 20), (x0, y0 + hh * 0.6)], GREY, 2, 0.7 * pa, 0)
            u = np.linspace(0, 1, 160)
            Q = np.stack([x0 + u * (x1 - x0), y0 - hh * j0(K * u)], -1)
            ink.line(Q[:max(2, int(160 * ease(t, t_j0 + 0.2, 1.0)))], ICE, 3.5, pa, 0.7)
            ink.tex(r"J_0", x0 - 62, y0 - hh + 10, 54, ICE, pa)
            q = min(1, rsum) if t > t_rings else rd
            for v in np.arange(0, q, 0.012) if t > t_rings else []:
                ink.line([(x0 + v * (x1 - x0), y0), (x0 + v * (x1 - x0), y0 - hh * float(j0(K * v)))], AMB, 3, 0.33 * pa, 0)
            ink.dot(x0 + q * (x1 - x0), y0 - hh * float(j0(K * q)), 10, AMB, pa)
            ink.text("center", x0 + 8, y0 + 98, 36, GREY, pa, 0)
            ink.text("edge", x1, y0 + 98, 36, GREY, pa)
        if gone > 0:
            self.big_eq(ink, t, t_res - 0.1, ease(t, S["ahead"] - 0.35, 0.8))

    def big_eq(self, ink, t, t0, k):
        """The piston function; k moves it from the middle to the top of the graph."""
        ink.tex(r"D(\theta)\;=\;\dfrac{2\,J_1(x)}{x}", MID if k == 0 else lerp(MID, 330, k), lerp(690, 235, k), lerp(140, 70, k), show=ease(t, t0, 1.1),
                tint={"x": AMB, r"\theta": AMB, "J": ICE}, glow=0.3)
        ink.tex(r"x\;=\;k\,a\,\sin\theta", *((MID, 960, 92) if k < 0.5 else (800, 235, 62)), a=abs(2 * k - 1), show=ease(t, t0 + 0.7, 0.9), tint={"x": AMB, r"\theta": AMB})

    # -------------------------------------------------------------- the graph, and the little arrows that add up to it
    def xval(self, t):
        S, Wd = self.S, self.W
        x = 1.9 * ease(t, S["side"], S["zero"] - S["side"] - 0.3)
        x = lerp(x, Z1, ease(t, S["zero"] - 0.2, self.E["zero"] - S["zero"] - 0.2))
        return lerp(x, 13.0, ease(t, self.E["silence"] + 0.35, 1.7))

    def s_graph(self, ink, t):
        S, Wd = self.S, self.W
        self.big_eq(ink, t, -9, ease(t, S["ahead"] - 0.35, 0.8))
        a = ease(t, S["ahead"] - 0.1, 0.7)
        x = self.xval(t)
        # arrows, head to tail: each is the wave from one strip of the disc
        n = 30
        e = np.sin(np.linspace(-PI / 2, PI / 2, 1601))
        w = 2 / PI * np.sqrt(np.clip(1 - e ** 2, 0, None)) * np.gradient(e)
        cum = np.concatenate([[0], np.cumsum(w * np.exp(1j * x * e))])
        nod = cum[np.linspace(0, 1601, n + 1).astype(int)]
        sx, sy, L = 270, 690, 560
        P = np.stack([sx + L * nod.real, sy + L * nod.imag], -1)
        ink.text("every arrow is one strip of the disc", MID, 600, 40, GREY, a * (1 - ease(t, S["side"] - 0.2, 0.5)))
        grow = ease(t, S["ahead"], 1.6) * n
        for i in range(n):
            if i < grow:
                ink.arrow(*P[i], *P[i + 1], ICE, 4, a * min(1, grow - i), 15, 0.6)
        ink.dot(sx, sy, 7, WHITE, a, 0.4)
        d = float(D(x))
        ink.line([(sx, sy + 46), (sx + L * d, sy + 46)], AMB, 7, a * ease(t, S["ahead"] + 1.5, 0.5), 0.9)
        ink.dot(sx + L * d, sy + 46, 9, AMB, a * ease(t, S["ahead"] + 1.5, 0.5))
        ink.text("total", sx + L * d / 2, sy + 92, 42, AMB, a * ease(t, S["ahead"] + 1.5, 0.5) * (1 - ease(x, 4, 1)))
        # graph
        x0, x1, y0, hh, xm = 130, 980, 1230, 330, 13.0
        fx = lambda v: x0 + v / xm * (x1 - x0)
        ink.line([(x0, y0), (x1 + 20, y0)], GREY, 2.5, 0.8 * a, 0)
        ink.line([(x0, y0 - hh - 40), (x0, y0 + 110)], GREY, 2.5, 0.8 * a, 0)
        ink.tex("x", x1 + 24, y0 + 44, 54, AMB, a)
        ink.text("1", x0 - 32, y0 - hh, 44, WHITE, a)
        ink.text("0", x0 - 32, y0, 44, WHITE, a)
        u = np.linspace(0, max(x, 0.01), max(3, int(x * 26)))
        Y = D(u)
        for sgn, col in ((1, ICE), (-1, ROSE)):
            m = Y * sgn > 0
            q = np.split(np.arange(len(u)), np.flatnonzero(np.diff(m)) + 1)
            for part in q:
                if m[part[0]]:
                    ext = np.append(part, part[-1] + 1) if part[-1] + 1 < len(u) else part
                    ink.line(np.stack([fx(u[ext]), y0 - hh * Y[ext]], -1), col, 5, a, 0.9)
        k = ease(t, self.E["zero"] - 0.5, 0.5) * a
        if k > 0:
            q = 1 + 0.6 * ease(t, S["silence"], 1.2)
            ink.c.drawCircle(fx(Z1), y0, 26 * q, pen(AMB, 3, k * (1 - ease(t, S["silence"], 1.2) * 0.75)))
            ink.text("3.83", fx(Z1), y0 + 62, 56, AMB, k)
        ink.dot(fx(x), y0 - hh * d, 12, WHITE, a)

    # -------------------------------------------------------------- k a: the rim unrolled, measured in wavelengths
    def s_key(self, ink, t):
        S, Wd = self.S, self.W
        R, Lh = 146, PI * 146
        k = ease(t, Wd["key"][8] - 0.1, 1.5)
        a = ease(t, S["key"] - 0.2, 0.5)
        y0 = 760
        cv = (1 - k) / R
        s = np.linspace(-Lh, Lh, 401)
        ang = s * cv
        if cv > 1e-6:
            X, Y = np.sin(ang) / cv, (1 - np.cos(ang)) / cv
        else:
            X, Y = s, 0 * s
        P = np.stack([MID + X, y0 - Y], -1)
        N = np.stack([-np.sin(ang), -np.cos(ang)], -1)
        if k < 0.9:
            ink.c.drawCircle(MID, y0 - R, R, fill(0x16304D, 0.9 * a * (1 - ease(k, 0, 0.35))))
            ink.line([(MID, y0 - R), (MID + R, y0 - R)], WHITE, 3, a * (1 - ease(k, 0, 0.3)), 0)
            ink.tex("a", MID + R / 2, y0 - R - 38, 60, WHITE, a * (1 - ease(k, 0, 0.3)))
        ink.line(P, ICE, 5, a, 0.9)
        m = ease(t, Wd["key"][13] - 0.5, 0.7)
        ka = lerp(2.0, 6.0, ease(t, Wd["key"][13] - 0.2, 1.9))
        if m > 0:
            Q = P + N * (62 * m * np.sin((s + Lh) / (2 * Lh) * 2 * PI * ka))[:, None]
            ink.line(Q, AMB, 4, m, 0.8)
            for i in range(int(ka) + 1):
                v = -Lh + 2 * Lh * i / ka
                if v <= Lh + 1:
                    ink.line([(MID + v, y0 + 84), (MID + v, y0 + 112)], GREY, 3, m, 0)
            ink.line([(MID - Lh, y0 + 98), (MID - Lh + 2 * Lh / ka, y0 + 98)], AMB, 4, m, 0.6)
            ink.tex(r"\lambda", MID - Lh + Lh / ka, y0 + 150, 64, AMB, m)
        ink.tex(r"k\,a\;=\;\dfrac{2\pi a}{\lambda}", MID, 1130, 112, a=a, show=ease(t, Wd["key"][5] - 0.4, 1.6), tint={r"\lambda": AMB})
        if m > 0:
            ink.tex(r"k\,a = %.1f" % ka, MID, 330, 96, AMB, m, glow=0.4)

    # -------------------------------------------------------------- the beam
    def s_beam(self, ink, t):
        S, y0 = self.S, 1240
        ka = self.ka(t)
        im = field_image(ka, self.ph(t), 0.9 * ease(t, S["low"] - 0.4, 0.8))
        ink.c.drawImageRect(im, skia.Rect.MakeXYWH(0, y0 - NY * CELL, W, NY * CELL), CUBIC)
        th = np.linspace(-PI / 2, PI / 2, 361)
        r = 640 * np.abs(D(ka * np.sin(th)))
        k = ease(t, S["low"] + 0.3, 1.0)
        ink.line(np.stack([MID + k * r * np.sin(th), y0 - k * r * np.cos(th)], -1), AMB, 5, k, 0.9)
        if ka > Z1 + 0.02:
            q = math.asin(Z1 / ka)
            b = ease(ka, 4.2, 2)
            for s in (-1, 1):
                L = min(640, 470 / math.sin(q))
                ink.line([(MID + s * 90 * math.sin(q), y0 - 90 * math.cos(q)), (MID + s * L * math.sin(q), y0 - L * math.cos(q))], WHITE, 3, b * 0.9, 0.3, (4, 14))
                g = ease(t, self.W["high"][11] - 0.1, 0.5)
                ink.text("silent", MID + s * (L * math.sin(q) + 20), y0 - L * math.cos(q) - 38, 46, WHITE, g)
        self.baseline(ink, y0, A_PX, wob=4 * math.sin(self.ph(t)))
        ink.tex(r"k\,a = %.1f" % ka, MID, 235, 100, AMB, ease(t, S["low"] - 0.1, 0.5), glow=0.4)
        ink.text("low note" if ka < 2.5 else "high note" if ka > 6 else "", MID, 325, 46, GREY,
                 (1 - ease(ka, 1.8, 0.7)) + ease(ka, 6, 1))

    # -------------------------------------------------------------- how well it grips the air
    def s_power(self, ink, t):
        S, Wd = self.S, self.W
        Rf = lambda v: 1 - D(2 * np.asarray(v, float))
        a = ease(t, S["power"] - 0.2, 0.6)
        ink.tex(r"\dfrac{R}{\rho\,c}\;=\;1-\dfrac{2\,J_1(2ka)}{2ka}", MID, 260, 92, a=a, show=ease(t, S["power"] + 0.2, 1.5), tint={"J": ICE})
        v = lerp(6.0 * ease(t, Wd["power"][3], 2.6), 0.35, ease(t, S["small"] - 0.2, 1.3))
        v = lerp(v, 2.6, ease(t, Wd["bass"][5] - 0.4, 1.3))
        g = float(Rf(v))
        # the disc against one fixed wavelength
        y, lam = 720, 330.0
        rad = max(6, v * lam / (2 * PI))
        rad_ = min(rad, 330)
        for n in range(7):
            q = ((t * 0.55 + n / 7) % 1)
            r = rad_ * 0.3 + q * 260
            box = skia.Rect.MakeXYWH(MID - r - rad_ * 0.6, y - r, 2 * r + rad_ * 1.2, 2 * r)
            p = pen(ICE, 3, a * min(1, g) * (1 - q) ** 1.3 * min(1, q * 6))
            ink.c.drawArc(box, 180, 180, False, p)
        ink.line([(0, y), (MID - rad_ - 5, y)], GREY, 2.5, 0.6 * a, 0)
        ink.line([(MID + rad_ + 5, y), (W, y)], GREY, 2.5, 0.6 * a, 0)
        ink.line([(MID - rad_, y + 5 * math.sin(t * 7)), (MID + rad_, y + 5 * math.sin(t * 7))], ICE, 8, a, 1)
        ink.line([(MID - lam / 2, y + 70), (MID + lam / 2, y + 70)], AMB, 3, a, 0.4)
        for s in (-1, 1):
            ink.line([(MID + s * lam / 2, y + 56), (MID + s * lam / 2, y + 84)], AMB, 3, a, 0)
        ink.tex(r"\lambda", MID, y + 122, 60, AMB, a)
        # graph
        x0, x1, y0, hh, xm = 150, 960, 1265, 255, 6.0
        ink.line([(x0, y0), (x1 + 20, y0)], GREY, 2.5, 0.8 * a, 0)
        ink.line([(x0, y0 - hh * 1.22), (x0, y0)], GREY, 2.5, 0.8 * a, 0)
        ink.line([(x0, y0 - hh), (x1, y0 - hh)], GREY, 2, 0.5 * a, 0, (3, 12))
        ink.text("1", x0 - 32, y0 - hh, 44, WHITE, a)
        ink.text("0", x0 - 32, y0, 44, WHITE, a)
        ink.text("grip on the air", x0 + 24, y0 - hh * 1.3, 40, GREY, a, 0)
        ink.tex("k a", x1 - 6, y0 + 46, 54, WHITE, a)
        u = np.linspace(0, 6, 240)[:max(3, int(240 * ease(t, Wd["power"][3], 2.6)))]
        ink.line(np.stack([x0 + u / xm * (x1 - x0), y0 - hh * Rf(u)], -1), ICE, 5, a, 0.9)
        ink.line([(x0 + v / xm * (x1 - x0), y0), (x0 + v / xm * (x1 - x0), y0 - hh * g)], AMB, 4, a, 0.6)
        ink.dot(x0 + v / xm * (x1 - x0), y0 - hh * g, 12, WHITE, a)

    # -------------------------------------------------------------- light through the same disc, then the function squared
    HALF = 15.0

    def s_light(self, ink, t):
        S, Wd = self.S, self.W
        t2 = S["square"]
        a = 1 - ease(t, t2 - 0.5, 0.6)
        if a > 0.01:
            az, el = 0.4 + 0.14 * (t - S["light"]), 0.4
            cam = Cam(az, el, 230, cy=880, dist=7)
            self.piston3d(ink, t, cam, a, light=1)
            k = ease(t, S["light"] + 0.2, 1.0)
            th = np.linspace(0, 2 * PI, 121)
            for rr, n in ((0.0, 1), (0.34, 6), (0.68, 11), (0.95, 16)):
                for i in range(n):
                    f = 2 * PI * i / n + rr
                    x, y = rr * math.cos(f), rr * math.sin(f)
                    P = cam(np.array([[x, y, z] for z in np.linspace(3.4, 3.4 - 3.4 * k, 9)]))[0]
                    for b in range(8):
                        ink.line(P[b:b + 2], GOLD, 2.2, a * 0.55 * min(1, (b + 1) / 5), 0.4)
                    for m in range(3):
                        z = 3.4 - ((t * 0.9 + m / 3 + 0.37 * i) % 1) * 3.4
                        if z > 3.4 - 3.4 * k:
                            q = cam(np.array([x, y, z]))[0]
                            ink.dot(q[0], q[1], 3.5, WHITE, a * 0.9 * (1 - z / 3.9), 0.8)
            ink.line(cam(np.stack([np.cos(th), np.sin(th), 0 * th], -1))[0], GOLD, 5, a * ease(t, Wd["light"][7] - 0.2, 0.6), 1)
            q0, q1 = cam(np.array([cam.r * -1.05, cam.r * 1.05]))[0]
            b = a * ease(t, Wd["light"][10] - 0.2, 0.5)
            ink.line([(q0[0], 1090), (q1[0], 1090)], GOLD, 3, b, 0.3)
            for q in (q0, q1):
                ink.line([(q[0], 1074), (q[0], 1106)], GOLD, 3, b, 0)
            ink.tex("d", MID, 1140, 66, GOLD, b)
        b = ease(t, t2 - 0.25, 0.6)
        if b > 0.01:
            sq = ease(t, t2 + 0.15, 1.1)
            up = ease(t, Wd["square"][4] - 0.35, S["star"] - Wd["square"][4] - 0.1)
            el = lerp(0.5, PI / 2 - 0.0005, up)
            cam = Cam(0.7 + 0.12 * (t - t2), el, 33, cy=lerp(860, 720, up), R=self.HALF, cz=2 * (1 - up))
            hz = 9.2 * (1 - 0.65 * up)
            pic = ease(up, 0.72, 0.28)
            surface(ink, lambda r: hz * lerp(D(r), D(r) ** 2, sq), self.HALF, cam,
                    lambda z, r: lerp(sound_shade(z / hz, r), light_shade(z / hz, r), sq), a=b * (1 - pic))
            if pic > 0:
                self.airy(ink, [(0, 1)], pic)
            e = b * (1 - ease(up, 0.75, 0.2))
            ink.tex(r"\dfrac{2\,J_1(x)}{x}", MID, 1255, 104, a=e * (1 - ease(t, t2 + 0.1, 0.4)), tint={"x": AMB})
            ink.tex(r"\left(\dfrac{2\,J_1(x)}{x}\right)^{2}", MID, 1255, 104, a=e * ease(t, t2 + 0.25, 0.4), tint={"x": AMB})

    def airy(self, ink, stars, k, zoom=1.0):
        im = airy_image(560, self.HALF / zoom, stars, k)
        s = 33 * self.HALF
        r = skia.Rect.MakeXYWH(MID - s, 720 - s, 2 * s, 2 * s)
        ink.c.drawImageRect(im, r, CUBIC)
        ink.q.drawImageRect(im, r, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=0.35))

    def s_star(self, ink, t):
        S, Wd = self.S, self.W
        z = lerp(1.0, 1.65, ease(t, S["star"], S["limit"] - S["star"]))
        t2 = S["two"]
        px = 33 * z
        go = ease(t, t2 - 0.3, 0.8)
        # two stars: slide apart, then together until they are one blob
        sep = 1.9 * Z1 * go
        sep = lerp(sep, 0.42 * Z1, ease(t, Wd["two"][5] - 0.2, S["end"] - Wd["two"][5] - 0.9))
        stars = [(0, 1)] if go <= 0 else [(-sep / 2, 1 - 0.45 * go), (sep / 2, 0.55 * go + 1e-6)]
        if go > 0 and go < 1:                              # one star splits smoothly into two equal ones
            stars = [(-sep / 2, lerp(0.5, 0.72, go)), (sep / 2, lerp(0.5, 0.72, go))]
        elif go >= 1:
            stars = [(-sep / 2, 0.72), (sep / 2, 0.72)]
        self.airy(ink, stars, 1.0, z)
        k = window(t, S["limit"] + 0.5, t2 - 0.3, 0.6)
        if k > 0:
            f = np.linspace(-PI / 2, -PI / 2 + 2 * PI * ease(t, S["limit"] + 0.4, 1.3), 120)
            ink.line(np.stack([MID + Z1 * px * np.cos(f), 720 + Z1 * px * np.sin(f)], -1), AMB, 4, k, 0)       # no glow: it would fill in the dark ring
            b = k * ease(t, Wd["limit"][8] - 0.3, 0.5)
            ink.line([(MID, 720), (MID + Z1 * px, 720)], AMB, 3, b, 0.4)
            ink.c.drawCircle(MID, 720, 6, fill(BG, b))
            ink.tex(r"x = 3.83", MID, 300, 88, AMB, b, glow=0.4)
        c = ease(t, Wd["limit"][8] + 0.2, 0.7)
        ink.tex(r"\sin\theta\;=\;1.22\,\dfrac{\lambda}{d}", MID, 1265, 92, a=c, tint={r"\theta": AMB, r"\lambda": AMB})
        n = window(t, Wd["airy"][5], S["limit"] - 0.2, 0.5)
        ink.text("Airy pattern, 1835", MID, 1255, 50, WHITE, n)
        ink.text("(faint rings brightened)", MID, 1318, 38, GREY, n)

    # -------------------------------------------------------------- back to where it began
    def s_end(self, ink, t):
        S = self.S
        u = t - self.dur
        k = ease(t, S["end"] - 0.5, 1.6)
        cam = Cam(0.5 + 0.16 * u, lerp(1.2, 0.62, k), 31 * 0.94, cy=860, R=15.0, cz=2.0)
        c = ease(t, self.W["end"][3], 1.2)
        surface(ink, lambda r: 9.2 * k * D(r), 15.0, cam, lambda z, r: lerp(light_shade(z / 9.2, r), sound_shade(z / 9.2, r), c))
        ink.tex(r"\dfrac{2\,J_1(x)}{x}", MID, 1255, 104, a=1, show=ease(t, self.W["end"][5] - 0.4, 1.2), tint={"x": AMB})

    # -------------------------------------------------------------- sound: voice, slow chords, bells, and a tone that climbs with the beam
    def sound(self, path):
        n = int(self.dur * SR)
        vo, fx, mu = (np.zeros(n + 12 * SR, np.float32) for _ in range(3))
        S, Wd = self.S, self.W

        def add(buf, t, s, g):
            i = max(0, int(t * SR))
            buf[i:i + len(s)] += s[:len(buf) - i] * g

        def bell(f, d=2.6, decay=1.9):
            u = np.arange(int(d * SR)) / SR
            s = sum(g * np.sin(2 * PI * f * m * u) * np.exp(-decay * m ** 0.8 * u) for m, g in ((1, 1), (2, 0.32), (3, 0.1), (4.02, 0.05)))
            return (s * np.minimum(1, u / 0.008) * np.minimum(1, (d - u) / 0.1)).astype(np.float32)

        def pad(fs, d):
            u = np.arange(int(d * SR)) / SR
            s = sum(np.sin(2 * PI * f * e * u + q) + 0.28 * np.sin(4 * PI * f * e * u) for q, f in enumerate(fs) for e in (0.9985, 1.0015))
            return (s * np.sin(PI * np.clip(u / d, 0, 1)) ** 0.8).astype(np.float32)

        for sid, (s, _tail) in self.clips.items():
            add(vo, S[sid], s / np.sqrt(np.mean(s ** 2)) * 0.12, 1)
        chords = [(-12, 0, 7, 14), (-16, 3, 8, 12), (-9, 3, 7, 10), (-14, 2, 5, 10)]          # Am(9)  F  C  G
        N = lambda k: 220 * 2 ** (k / 12)
        t, i = 0.0, 0
        rng = np.random.default_rng(7)
        while t < self.dur - 2:
            ch = chords[i % 4]
            add(mu, t - 0.8 if t else 0, pad([N(k) for k in ch], 7.6), 0.0105)
            for b in range(6):
                k = ch[[1, 3, 2, 3, 1, 2][b]] + (12 if b in (1, 4) else 0)
                add(mu, t + b * 1.0 + rng.uniform(0, 0.02), bell(N(k)), 0.036)
            t, i = t + 6.0, i + 1
        for t, k in ((0.5, 12), (Wd["far"][4], 14), (Wd["jzero"][6], 15), (S["jone"] + 0.4, 19), (S["result"], 24), (S["result"] + 0.7, 19), (S["key"] + 1.6, 12),
                     (S["square"] + 0.2, 19), (S["star"] - 0.2, 24), (Wd["limit"][8], 19), (Wd["end"][7], 12), (Wd["end"][7] + 0.35, 19)):
            add(fx, t, bell(N(k), 3.2, 1.5), 0.075)
        # the pitch really rises while the beam narrows
        a, b = S["low"] - 0.2, S["power"] - 0.4
        u = np.arange(int((b - a) * SR)) / SR
        f = 90 * np.interp(a + u, self.pt, [self.ka(x) for x in self.pt])
        ph = 2 * PI * np.cumsum(f) / SR
        env = np.minimum(1, u / 0.8) * np.minimum(1, (b - a - u) / 0.7) * (90 / f) ** 0.35
        add(fx, a, ((np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * env).astype(np.float32), 0.03)
        # and everything stops when the waves cancel
        T = np.arange(len(mu)) / SR
        hush = np.interp(T, [self.E["zero"] - 0.5, self.E["zero"] + 0.1, self.E["silence"] + 0.8, self.E["silence"] + 2.0], [1, 0, 0, 1])
        loud = np.convolve((np.abs(vo) > 0.02).astype(np.float32)[::100], np.ones(80) / 80, "same")
        duck = 1 - 0.4 * np.clip(np.repeat(loud, 100)[:len(vo)] * 2, 0, 1)
        out = np.tanh(vo + (fx * 0.9 + mu * duck) * hush)[:n]
        out[-SR:] *= np.linspace(1, 0, SR)
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((out * 0.9 * 32767).astype("<i2").tobytes())


def render_part(job):
    cache, a, b, path = job
    film, ink = Film(cache), Ink()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-threads", "1", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for k in range(a, b):
        film.draw(ink, k / FPS)
        p.stdin.write(ink.s.toarray(colorType=skia.kBGRA_8888_ColorType).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--stills", help="times in seconds, or name+seconds, separated by commas")
    ap.add_argument("--cache", default=os.path.join(tempfile.gettempdir(), "piston_voice"))
    a = ap.parse_args()
    film = Film(a.cache)
    print("length %.1f s" % film.dur, {k: round(v, 1) for k, v in film.S.items()})
    if a.stills:
        os.makedirs(a.out, exist_ok=True)
        ink = Ink()
        for t in a.stills.split(","):
            t = film.S[t.split("+")[0]] + float((t + "+0").split("+")[1]) if t[0].isalpha() else float(t)
            film.draw(ink, t)
            ink.s.makeImageSnapshot().save(os.path.join(a.out, "%06.2f.jpg" % t), skia.kJPEG)
        return
    n, parts = int(film.dur * FPS), 8 * (os.cpu_count() or 2)
    with tempfile.TemporaryDirectory() as tmp:
        cuts = [n * i // parts for i in range(parts + 1)]
        jobs = [(a.cache, cuts[i], cuts[i + 1], os.path.join(tmp, "%03d.mp4" % i)) for i in range(parts)]
        with Pool() as pool:
            for i, _ in enumerate(pool.imap(render_part, jobs, 1)):
                print("part %d of %d" % (i + 1, parts), flush=True)
        with open(os.path.join(tmp, "list.txt"), "w") as f:
            f.writelines("file '%s'\n" % j[3] for j in jobs)
        film.sound(os.path.join(tmp, "a.wav"))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-i", os.path.join(tmp, "a.wav"),
                        "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], check=True)
    print("done ->", a.out)


if __name__ == "__main__":
    main()
