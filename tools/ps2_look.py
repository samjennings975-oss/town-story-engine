"""A 2D story scene that looks like a lost PS2-era horror game: 1080x1920, 30 fps.

    python tools/ps2_look.py out.mp4 voice.wav            the 5-second look test
    python tools/ps2_look.py --stills 0.5,2,4.5 dir       a few frames as pictures

Needs: numpy, pillow, skia-python, soundfile, FFmpeg.

How the look is made: everything is drawn at 360x640 with hard edges and small blurry pictures as textures. People are
chunky many-sided shapes with a painted face. Then fog, 16-bit colour with a dot pattern, a mix of two half pictures
(like an old TV) and glow, and only then is it blown up to full size. No logos, sounds or button signs from real games.
"""
import math
import os
import subprocess
import sys

import numpy as np
import skia
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, SR = 360, 640, 30, 48000
VOICE_AT = 0.15
CUT1, CUT2, GONE, END = 1.1, 2.8, 4.25, 5.8                     # poster, Max's face, he vanishes, the end
LINE = "In this town, your missing poster goes up the day before you vanish."
FOG = (74, 90, 88)
LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear)
rng = np.random.default_rng(7)


# ------------------------------------------------------------------ small tools
def col(rgb, a=1.0):
    r, g, b = rgb
    return skia.Color(int(min(255, max(0, r))), int(min(255, max(0, g))), int(min(255, max(0, b))), int(255 * min(1, max(0, a))))


def fill(rgb, a=1.0, aa=False):
    return skia.Paint(Color=col(rgb, a), AntiAlias=aa)


def pen(rgb, w, a=1.0, aa=False):
    return skia.Paint(Color=col(rgb, a), AntiAlias=aa, Style=skia.Paint.kStroke_Style, StrokeWidth=w)


def rect(x, y, w, h):
    return skia.Rect.MakeXYWH(x, y, w, h)


def poly(*pts):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    return p


def lerp(a, b, u):
    return a + (b - a) * u


def ease(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def noise(w, h, cells, seed=0):
    """Soft blotches, 0 to 1, that repeat at the edges."""
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    for k, amp in ((1, 0.55), (2, 0.3), (4, 0.15)):
        g = r.random((cells * k, cells * k)).astype(np.float32)
        g = np.pad(g, 1, mode="wrap")
        big = np.asarray(Image.fromarray(g).resize((int(w * (cells * k + 2) / (cells * k)), int(h * (cells * k + 2) / (cells * k))), Image.BICUBIC))
        ox, oy = (big.shape[1] - w) // 2, (big.shape[0] - h) // 2
        out += amp * big[oy:oy + h, ox:ox + w]
    return np.clip(out, 0, 1)


def image(arr):
    """RGB or RGBA numbers -> a picture."""
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    if arr.shape[2] == 3:
        arr = np.dstack([arr, np.full(arr.shape[:2], 255, np.uint8)])
    return skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType, copy=True)


def speckle(rgb, w, h, cells, seed, amount=0.5, grain=10):
    n = noise(w, h, cells, seed)[..., None]
    g = np.random.default_rng(seed + 50).normal(0, grain, (h, w, 1))
    return np.array(rgb, np.float32) * (1 - amount / 2 + amount * n) + g


def paint_on(arr, draw):
    s = skia.Surface(arr.shape[1], arr.shape[0])
    c = s.getCanvas()
    c.drawImage(image(arr), 0, 0)
    draw(c)
    return s.makeImageSnapshot()


_kept = {}


def keep(name, make):
    if name not in _kept:
        _kept[name] = make()
    return _kept[name]


def put(c, im, x, y, w, h, a=1.0):
    c.drawImageRect(im, rect(x, y, w, h), LINEAR, skia.Paint(Color=col((0, 0, 0), a)))


def glow(c, x, y, r, rgb, a, sy=1.0):
    c.save()
    c.translate(x, y)
    c.scale(1, sy)
    c.drawCircle(0, 0, r, skia.Paint(BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeRadial(
        (0, 0), r, [col(rgb, a), col(rgb, a * 0.3), col(rgb, 0)], [0, 0.4, 1])))
    c.restore()


def font(size, name="Liberation Sans", bold=True):
    f = skia.Font(skia.Typeface(name, skia.FontStyle.Bold() if bold else skia.FontStyle.Normal()), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    return f


def text(c, s, x, y, size, rgb=(235, 238, 228), a=1.0, name="Liberation Sans", bold=True, centre=False, shadow=True):
    f = keep(("font", size, name, bold), lambda: font(size, name, bold))
    if centre:
        x -= f.measureText(s) / 2
    if shadow:
        c.drawString(s, x + 1.5, y + 1.5, f, fill((0, 0, 0), a * 0.85, True))
    c.drawString(s, x, y, f, fill(rgb, a, True))


# ------------------------------------------------------------------ the chunky person
FACE = dict(x=0, y=0)                                             # where each skin lives in the 256x256 atlas
SKIN, HAIR, RED, JEAN = (206, 158, 126), (92, 60, 38), (168, 44, 40), (62, 78, 112)


def face_paint(c, mood):
    """The painted face, 128x128. Chin at the bottom."""
    for k in (-1, 1):                                             # shaded cheeks and eye sockets
        c.drawOval(rect(64 + k * 25 - 17, 52, 34, 24), fill((120, 76, 62), 0.45, True))
        c.drawOval(rect(64 + k * 36 - 12, 78, 24, 26), fill((190, 96, 84), 0.25, True))
    big = mood == "scared"
    for k in (-1, 1):
        x, y = 64 + k * 24, 64
        rx, ry = (13, 12.5) if big else (12, 8)
        c.drawOval(rect(x - rx, y - ry, 2 * rx, 2 * ry), fill((232, 230, 220), 1, True))
        r = 4.2 if big else 6
        look = 0 if mood != "side" else 4
        c.drawCircle(x + look, y + 0.5, r + 1.5, fill((70, 96, 84), 1, True))
        c.drawCircle(x + look, y + 0.5, r * 0.75, fill((12, 12, 14), 1, True))
        c.drawCircle(x + look - 2, y - 2, 1.6, fill((255, 255, 255), 1, True))
        c.drawArc(rect(x - rx, y - ry, 2 * rx, 2 * ry), 190, 160, False, pen((40, 24, 20), 3, 1, True))
        inner, outer = (40, 47) if big else (49, 49)
        c.drawLine(x + k * 15, outer, x - k * 11, inner, pen((62, 38, 24), 6, 1, True))
    c.drawPath(poly((60, 62), (68, 62), (73, 88), (55, 88)), fill((226, 178, 144), 0.6, True))
    c.drawLine(56, 89, 72, 89, pen((130, 82, 66), 3, 0.9, True))
    if big:
        c.drawOval(rect(54, 99, 20, 17), fill((60, 18, 20), 1, True))
        c.drawRect(rect(58, 100, 12, 3), fill((220, 214, 200), 1, True))
    elif mood == "smile":
        c.drawArc(rect(44, 86, 40, 24), 25, 130, False, pen((116, 48, 44), 4, 1, True))
    else:
        c.drawLine(53, 106, 75, 106, pen((116, 58, 50), 4, 1, True))


def atlas(mood):
    def make():
        a = np.zeros((256, 256, 3), np.float32)
        a[:128, :128] = speckle(SKIN, 128, 128, 4, 1, 0.18, 4)
        a[:128, 128:] = speckle(RED, 128, 128, 6, 2, 0.5, 9)
        a[128:, :128] = speckle(JEAN, 128, 128, 6, 3, 0.6, 10)
        streak = np.repeat(noise(128, 128, 10, 4)[:1], 128, 0)[..., None]
        a[128:, 128:192] = np.array(HAIR) * (0.55 + 0.9 * streak[:, :64])
        a[128:192, 192:] = speckle(SKIN, 64, 64, 3, 5, 0.2, 4)
        a[192:, 192:] = speckle((206, 204, 192), 64, 64, 3, 6, 0.4, 6)

        def draw(c):
            c.save()
            c.clipRect(rect(0, 0, 128, 128))
            face_paint(c, mood)
            c.restore()
            c.drawLine(192, 4, 192, 128, pen((90, 22, 22), 3, 1, True))          # zip, pocket, strings
            c.drawPath(poly((160, 84), (224, 84), (236, 116), (148, 116)), pen((92, 22, 22), 3, 1, True))
            for k in (-1, 1):
                c.drawLine(192 + k * 12, 0, 192 + k * 13, 40, pen((226, 220, 206), 3, 1, True))
            c.drawRect(rect(128, 118, 128, 10), fill((108, 26, 26), 0.8))
        return paint_on(a, draw)
    return keep(("atlas", mood), make)


ZONE = {"face": (2, 2, 124, 124), "red": (130, 2, 124, 124), "sleeve": (130, 42, 54, 38), "jean": (2, 130, 124, 124), "hair": (130, 130, 60, 124),
        "skin": (194, 130, 60, 60), "shoe": (194, 194, 60, 60)}


class Mesh:
    def __init__(self):
        self.p, self.n, self.uv, self.tri = [], [], [], []

    def loft(self, zone, pts, ru, rw, seg=8, front=False, caps=True, turn=0.5):
        """A tube through pts; ru and rw are its half width and half depth at each point. front: paint the picture
        straight on from the front, not wrapped round."""
        pts = [np.array(p, float) for p in pts]
        zx, zy, zw, zh = ZONE[zone]
        first = len(self.p)
        for i, p in enumerate(pts):
            d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
            d /= np.linalg.norm(d) + 1e-9
            u = np.array([1.0, 0, 0]) if abs(d[0]) < 0.8 else np.array([0, 1.0, 0])
            u = u - d * (u @ d)
            u /= np.linalg.norm(u)
            w = np.cross(d, u)
            if w[2] < 0:
                w = -w
            for k in range(seg + 1):
                th = 2 * PI * (k + turn) / seg
                cs, sn = math.cos(th), math.sin(th)
                self.p.append(p + u * ru[i] * cs + w * rw[i] * sn)
                self.n.append(u * cs + w * sn)
                v = i / (len(pts) - 1)
                a = (0.5 + 0.5 * cs * ru[i] / max(ru)) if front else abs(2 * k / seg - 1)
                self.uv.append((zx + zw * a, zy + zh * v))
        for i in range(len(pts) - 1):
            for k in range(seg):
                a, b = first + i * (seg + 1) + k, first + (i + 1) * (seg + 1) + k
                self.tri += [(a, a + 1, b), (a + 1, b + 1, b)]
        if caps:
            for i, q in ((0, 1), (len(pts) - 1, len(pts) - 2)):
                d = pts[i] - pts[q]
                d /= np.linalg.norm(d) + 1e-9
                base = len(self.p)
                self.p.append(pts[i])
                self.n.append(d)
                self.uv.append((zx + zw / 2, zy + zh * (0.04 if i == 0 else 0.96)))
                for k in range(seg):
                    a = first + i * (seg + 1) + k
                    self.tri.append((base, a, a + 1))


PI = math.pi


def person(walk=None, lean=0.0, head_yaw=0.0, head_nod=0.0, breath=0.0, arms=0.0):
    """A boy about 200 tall, feet at 0, up is minus, looking towards us. walk: how far through his step (turns)."""
    m = Mesh()
    s = math.sin(2 * PI * walk) if walk is not None else 0.0
    bob = -abs(math.cos(2 * PI * walk)) * 3 if walk is not None else 0.0
    for k in (-1, 1):
        a = 0.55 * s * k
        bendy = (0.75 * max(0, math.cos(2 * PI * walk) * k)) if walk is not None else 0.0
        hip = np.array([k * 11, -88 + bob, 0])
        knee = hip + 42 * np.array([0, math.cos(a), math.sin(a)])
        foot = knee + 40 * np.array([0, math.cos(a - bendy), math.sin(a - bendy)])
        m.loft("jean", [hip, (hip + knee) / 2, knee, foot], [12, 11.5, 9.5, 10.5], [13, 12, 10, 10.5], 6)
        m.loft("shoe", [foot + (0, 3, -9), foot + (0, 2, 2), foot + (0, 5, 17)], [8.5, 9.5, 8], [6, 7, 4], 6)
    b = bob + breath
    m.loft("red", [(0, -154 + b, 0), (0, -146 + b, 0), (0, -124 + b, 1), (0, -84 + bob, 0)], [13, 25, 25, 24], [11, 15, 17, 16], 8, front=True)
    m.loft("red", [(0, -161 + b, -9), (0, -152 + b, -13), (0, -138 + b, -15)], [14, 21, 13], [9, 13, 8], 8)
    for k in (-1, 1):
        a = -0.5 * s * k + arms
        sh = np.array([k * 27, -144 + b, 0])
        el = sh + 31 * np.array([k * 0.16, math.cos(a), math.sin(a)])
        ha = el + 29 * np.array([k * 0.03, math.cos(a + 0.35 + arms), math.sin(a + 0.35 + arms)])
        m.loft("sleeve", [sh + (-k * 5, -3, 0), sh, el, ha], [7, 9.5, 8.5, 8.5], [8, 10, 8.5, 8.5], 6)
        d = (ha - el) / np.linalg.norm(ha - el)
        m.loft("skin", [ha - d * 2, ha + d * 6, ha + d * 13], [5, 6.5, 4], [5, 6.5, 4], 6)
    m.loft("skin", [(0, -166 + b, 0), (0, -150 + b, 0)], [8.5, 9.5], [8.5, 9.5], 6)
    first = len(m.p)
    head(m)
    cy, sy, cn, sn = math.cos(head_yaw), math.sin(head_yaw), math.cos(head_nod), math.sin(head_nod)
    turn = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cn, sn], [0, -sn, cn]])
    for i in range(first, len(m.p)):
        m.p[i] = turn @ np.asarray(m.p[i]) + (0, -160 + b, 1)
        m.n[i] = turn @ np.asarray(m.n[i])
    p = np.array(m.p)
    p[:, 2] += -p[:, 1] * lean
    return p, np.array(m.n), m.uv, np.array(m.tri)


def head(m):
    """Chin at about (0, 0), 56 tall, with choppy hair."""
    m.loft("face", [(0, -52, -2), (0, -49, -1), (0, -38, 0), (0, -20, 0), (0, -8, 2), (0, 1, 4)],
           [15, 21, 25, 24.5, 19, 10], [15, 21, 24, 23, 19, 10], 12, front=True)
    for k in (-1, 1):
        m.loft("skin", [(k * 25, -31, -2), (k * 26, -24, -2), (k * 24, -17, -1)], [3, 4, 2], [4, 5, 3], 5)
    m.loft("hair", [(0, -60, -5), (0, -57, -5), (0, -48, -5), (0, -38, -8)], [12, 21, 28, 27.5], [12, 21, 27.5, 23], 10)
    m.loft("hair", [(0, -46, -12), (0, -30, -14), (0, -12, -13), (0, -4, -11)], [25, 26, 21, 13], [16, 16, 13, 8], 8)
    for x, y, z, dx, dy, dz, r in ((-17, -50, 15, -7, 12, 8, 8), (-6, -52, 19, -5, 14, 7, 8), (6, -52, 19, 1, 11, 8, 8), (17, -50, 15, 6, 13, 7, 8),
                                  (-12, -57, 4, -8, -12, 6, 10), (3, -59, 3, 3, -14, 7, 10), (15, -56, 0, 11, -9, 4, 10), (-22, -48, -4, -11, 2, -2, 9),
                                  (22, -47, -5, 11, 4, -3, 9), (0, -56, -14, 2, -9, -11, 11), (-24, -36, 2, -3, 14, 2, 6), (24, -36, 2, 3, 14, 2, 6)):
        a = np.array([x, y, z], float)
        m.loft("hair", [a, a + np.array([dx, dy, dz])], [r, 1], [r * 0.7, 1], 5)


def show(c, body, x, y, s, yaw=0.0, mood="calm", light=(-0.5, -0.6, 0.6), warm=(1.05, 0.95, 0.72), cold=(0.30, 0.38, 0.44), fog=0.0, fogcol=FOG, roll=0.0):
    p, n, uv, tri = body
    cy, sy = math.cos(yaw), math.sin(yaw)
    R = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    p, n = p @ R.T, n @ R.T
    persp = 1 + p[:, 2] / 900
    q = p[:, :2] * persp[:, None] * s
    cr, sr = math.cos(roll), math.sin(roll)
    q = np.stack([q[:, 0] * cr - q[:, 1] * sr + x, q[:, 0] * sr + q[:, 1] * cr + y], 1)
    q = np.round(q * 2) / 2                                       # points snap a little, like on the old machines
    L = np.array(light) / np.linalg.norm(light)
    lit = np.clip(n @ L, 0, 1)[:, None] * np.array(warm) + np.array(cold) * (0.8 - 0.35 * n[:, 1:2])
    lit = np.clip(lit, 0, 1) * 255
    tri = tri[(n[tri].mean(1)[:, 2]) > -0.25]
    tri = tri[np.argsort(p[tri][:, :, 2].mean(1))]
    idx = tri.ravel()
    pos = [skia.Point(float(a), float(b)) for a, b in q[idx]]
    tex = [skia.Point(*uv[i]) for i in idx]
    shades = [skia.Color(int(r), int(g), int(b)) for r, g, b in lit[idx]]
    v = skia.Vertices(skia.Vertices.kTriangles_VertexMode, pos, tex, shades)
    c.drawVertices(v, skia.Paint(Shader=atlas(mood).makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, LINEAR)), skia.BlendMode.kModulate)
    if fog > 0:
        c.drawVertices(skia.Vertices(skia.Vertices.kTriangles_VertexMode, pos), fill(fogcol, fog), skia.BlendMode.kSrc)


def shadow(c, x, y, r):
    c.drawOval(rect(x - r, y - r * 0.2, 2 * r, r * 0.4), fill((6, 9, 10), 0.55))


# ------------------------------------------------------------------ the town
def wood():
    def make():
        lines = np.repeat(noise(96, 96, 14, 11)[:1], 96, 0)[..., None]
        return image(speckle((128, 104, 78), 96, 96, 4, 12, 0.5, 8) * (0.55 + 0.8 * lines))
    return keep("wood", make)


def house(lit, wall, seed):
    def make():
        a = speckle(wall, 112, 128, 4, seed, 0.7, 8)
        for y in range(40, 128, 5):
            a[y] *= 0.68

        def draw(c):
            c.drawPath(poly((0, 44), (56, 2), (112, 44)), fill((38, 40, 44)))
            c.drawPath(poly((0, 0), (56, 0), (0, 44)), skia.Paint(BlendMode=skia.BlendMode.kClear))
            c.drawPath(poly((112, 0), (56, 0), (112, 44)), skia.Paint(BlendMode=skia.BlendMode.kClear))
            for i, (x, y) in enumerate(((16, 54), (70, 54), (70, 92))):
                on = i == lit
                c.drawRect(rect(x - 2, y - 2, 28, 28), fill((58, 56, 52)))
                c.drawRect(rect(x, y, 24, 24), fill((238, 186, 96) if on else (22, 28, 32)))
                if on:
                    c.drawRect(rect(x, y, 6, 24), fill((180, 110, 60)))
                c.drawRect(rect(x + 11, y, 2, 24), fill((58, 56, 52)))
                c.drawRect(rect(x, y + 11, 24, 2), fill((58, 56, 52)))
            c.drawRect(rect(20, 90, 22, 38), fill((52, 34, 30)))
            c.drawCircle(38, 110, 1.6, fill((170, 150, 90)))
        return paint_on(a, draw)
    return keep(("house", lit, wall), make)


def street():
    """The still part of the street, wider than the screen so the camera can slide."""
    def make():
        s = skia.Surface(520, 760)
        c = s.getCanvas()
        c.drawRect(rect(0, 0, 520, 760), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 470)], [col((10, 16, 20)), col((40, 53, 54)), col(FOG)], [0, 0.6, 1])))
        for i, x in enumerate((-20, 90, 205, 330, 440)):          # a far row, nearly lost in the fog
            put(c, house(9, (84, 88, 84), 20 + i), x, 318 - 12 * (i % 2), 112, 140, 1)
            c.drawPath(poly((x, 360), (x + 56, 318 - 14), (x + 112, 360), (x + 112, 460), (x, 460)), fill(FOG, 0.72))
        put(c, house(0, (104, 108, 96), 31), -40, 178, 230, 288)
        put(c, house(9, (96, 84, 88), 32), 300, 196, 220, 270)
        c.drawRect(rect(0, 150, 520, 320), fill(FOG, 0.26))
        grass = image(speckle((52, 66, 44), 64, 64, 5, 41, 0.8, 9))
        path = image(speckle((112, 112, 104), 64, 64, 5, 42, 0.45, 8))
        road = image(speckle((52, 56, 58), 64, 64, 6, 43, 0.6, 10))
        for im, a, b in ((grass, 462, 492), (path, 492, 574), (road, 584, 760)):
            for x in range(0, 520, 96):
                put(c, im, x, a, 96, b - a)
        for x in range(-300, 900, 74):                            # paving lines run towards the middle of the picture
            c.drawLine(260 + (x - 260) * 0.72, 492, x, 574, pen((62, 64, 60), 2))
        c.drawRect(rect(0, 574, 520, 10), fill((132, 132, 122)))
        c.drawRect(rect(0, 582, 520, 4), fill((34, 36, 36)))
        for x in range(20, 520, 150):
            c.drawPath(poly((x + 12, 668), (x + 82, 668), (x + 76, 682), (x, 682)), fill((158, 150, 112), 0.7))
        c.drawRect(rect(0, 440, 520, 130), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 440), (0, 570)], [col(FOG, 0.6), col(FOG, 0)])))
        return s.makeImageSnapshot()
    return keep("street", make)


def poster():
    def make():
        w, h = 200, 270
        a = speckle((214, 204, 176), w, h, 4, 61, 0.28, 5)
        crease = np.abs(np.arange(h) - h * 0.52) < 1.2
        a[crease] *= 0.78
        a[:, 98:100] *= 0.86

        def draw(c):
            text(c, "MISSING", w / 2, 47, 43, (150, 24, 22), centre=True, shadow=False)
            c.drawRect(rect(38, 58, 124, 124), fill((30, 28, 28)))
            c.save()
            c.clipRect(rect(42, 62, 116, 116))
            c.drawRect(rect(42, 62, 116, 116), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 62), (0, 178)], [col((122, 146, 158)), col((76, 92, 104))])))
            show(c, person(), 100, 456, 1.72, 0.12, "smile", (-0.3, -0.4, 1), (0.8, 0.78, 0.74), (0.42, 0.42, 0.42))
            c.restore()
            text(c, "MAX, AGE 12", w / 2, 206, 21, (34, 30, 30), centre=True, shadow=False)
            text(c, "LAST SEEN:", w / 2, 230, 17, (34, 30, 30), centre=True, shadow=False)
            text(c, "TOMORROW", w / 2, 253, 24, (150, 24, 22), centre=True, shadow=False)
            for x in (12, w - 12):
                c.drawCircle(x, 11, 4, fill((70, 72, 74)))
        return paint_on(a, draw)
    return keep("poster", make)


def mist(c, t, a, y0=250, h=330, rgb=(150, 170, 164), speed=22):
    def make():
        thick = np.clip((noise(128, 64, 3, 71) - 0.35) * 1.9, 0, 1) * np.sin(np.linspace(0, PI, 64))[:, None]
        return image(np.dstack([np.full((64, 128, 3), 255.0), 255 * thick]))
    im = keep("mist", make)
    p = skia.Paint(Color=col((0, 0, 0), a), ColorFilter=skia.ColorFilters.Blend(col(rgb), skia.BlendMode.kModulate))
    for i, k in enumerate((1.0, -0.6)):
        w = 620
        off = (t * speed * k + 210 * i) % w
        for x in (off - w, off):
            c.drawImageRect(im, rect(x, y0 + 40 * i, w + 1, h), LINEAR, p)


# ------------------------------------------------------------------ the game screen on top
def panel(c, x, y, w, h, a=1.0):
    c.drawRect(rect(x, y, w, h), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y), (0, y + h)], [col((26, 44, 58), 0.86 * a), col((6, 10, 18), 0.9 * a)])))
    c.drawRect(rect(x + 1, y + 1, w - 2, h - 2), pen((150, 168, 166), 2, a))
    c.drawRect(rect(x + 4, y + 4, w - 8, h - 8), pen((62, 82, 88), 1, a))


def wrap(s, size, width):
    f, rows = font(size), [""]
    for w in s.split():
        if rows[-1] and f.measureText(rows[-1] + " " + w) > width:
            rows.append("")
        rows[-1] = (rows[-1] + " " + w).strip()
    return rows


def speech(c, t, voice_len):
    """The text box: letters appear as the narrator speaks."""
    panel(c, 18, 468, 306, 84)
    n = int(len(LINE) * min(1, max(0, (t - VOICE_AT + 0.05) / (voice_len * 0.97))))
    y = 494
    for row in keep("rows", lambda: wrap(LINE, 20, 282)):
        text(c, row[:n], 31, y, 20)
        n = max(0, n - len(row) - 1)
        y += 24
    if t > VOICE_AT + voice_len and (t * 3) % 1 < 0.6:
        c.drawPath(poly((300, 537), (312, 537), (306, 545)), fill((220, 226, 210)))


def hud(c, t, health=1.0):
    panel(c, 18, 66, 116, 42)
    text(c, "MAX", 27, 83, 14)
    c.drawRect(rect(27, 90, 98, 9), fill((20, 12, 12)))
    c.drawRect(rect(28, 91, 96 * health, 7), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 91), (0, 98)], [col((236, 92, 70)), col((120, 18, 20))])))
    text(c, "NIGHT 1", 335 - 78, 84, 16, (220, 214, 180))
    text(c, "11:58 PM" if t < CUT2 else "11:59 PM", 335 - 78, 103, 16)


# ------------------------------------------------------------------ the three shots
def flicker(t):
    return 0.35 if (0.42 < t < 0.47 or 0.55 < t < 0.6 or 2.05 < t < 2.1 or 3.47 < t < 3.53) else 1.0


def walk_up(c, t):
    f = flicker(t)
    u = t / CUT1
    c.save()
    z = 1.0 + 0.10 * ease(u)
    c.translate(215, 268)
    c.scale(z, z)
    c.translate(-215 - 12 * u, -300)
    put(c, street(), -50 - 12 * u, -70, 520, 760)
    glow(c, 206, 100, 200, (255, 214, 140), 0.45 * f)
    mist(c, t, 0.5, 210, 260)
    c.drawPath(poly((196, 96), (216, 96), (330, 470), (70, 470)), skia.Paint(BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeLinear(
        [(0, 96), (0, 470)], [col((255, 220, 150), 0.34 * f), col((255, 220, 150), 0.05 * f)])))
    glow(c, 200, 470, 150, (255, 214, 140), 0.30 * f, 0.2)
    metal = skia.Paint(Shader=skia.GradientShader.MakeLinear([(262, 0), (284, 0)], [col((116, 104, 84)), col((74, 66, 56)), col((28, 26, 26))]))
    shadow(c, 276, 476, 30)
    c.drawRect(rect(262, 70, 22, 406), metal)
    c.drawPath(poly((264, 76), (264, 86), (204, 92), (204, 84)), fill((50, 48, 44)))
    c.drawPath(poly((190, 84), (222, 84), (228, 97), (184, 97)), fill((42, 42, 40)))
    c.drawRect(rect(190, 97, 32, 4), fill((255, 236, 180), 0.3 + 0.7 * f))
    glow(c, 206, 100, 46, (255, 236, 180), 0.9 * f)
    c.save()
    c.translate(272, 268)
    c.rotate(-3 + 1.2 * math.sin(t * 9))
    put(c, poster(), -33, -44, 66, 89)
    c.restore()
    x = lerp(62, 158, min(1, u * 1.05))
    shadow(c, x, 474, 34)
    show(c, person(walk=t * 1.55, lean=0.03, head_yaw=-0.15, head_nod=-0.12), x, 470, 1.16, 0.95, "side", (0.35, -0.9, 0.45),
         (1.1 * f, 0.96 * f, 0.7 * f), (0.34, 0.42, 0.46), 0.05)
    mist(c, t + 3, 0.42, 370, 200, speed=40)
    c.restore()


def look_at_poster(c, t):
    u = (t - CUT1) / (CUT2 - CUT1)
    f = flicker(t)
    bump = max(0, 1 - (t - CUT1) * 7) * 5
    c.save()
    c.translate(180 + bump * math.sin(t * 90), 262)
    z = lerp(0.98, 1.12, ease(u))
    c.scale(z, z)
    put(c, street(), -560, -640, 1040, 1520)
    c.drawRect(rect(-400, -500, 800, 1100), fill((44, 56, 56), 0.35))
    for y in range(-3, 4):
        put(c, wood(), -92, y * 200, 184, 200)
    c.drawRect(rect(-92, -500, 184, 1100), skia.Paint(Shader=skia.GradientShader.MakeLinear([(-92, 0), (92, 0)], [col((0, 0, 0), 0.1), col((0, 0, 0), 0), col((0, 0, 0), 0.7)], [0, 0.35, 1])))
    c.rotate(lerp(-3.5, -1.5, u))
    c.drawRect(rect(-134, -180, 284, 382), fill((8, 8, 10), 0.5))
    put(c, poster(), -141, -190, 282, 380)
    k = 2 + 5 * math.sin(t * 7)                                   # the loose corner lifts in the wind
    c.drawPath(poly((141, 190 - 34 - k), (141, 191), (141 - 34 - k, 191)), fill((26, 22, 22)))
    c.drawPath(poly((141, 190 - 34 - k), (141 - 34 - k, 191), (141 - 28 - k * 0.6, 190 - 28 - k * 0.6)), fill((238, 230, 206)))
    c.restore()
    c.drawRect(rect(0, 0, W, H), skia.Paint(BlendMode=skia.BlendMode.kMultiply, Shader=skia.GradientShader.MakeRadial(
        (150, 210), 420, [col((255 * f, 240 * f, 200 * f)), col((150 * f, 146 * f, 130 * f)), col((22, 30, 36))], [0, 0.45, 1])))
    mist(c, t, 0.2, 380, 260)


def turn_round(c, t):
    u = (t - CUT2) / (END - CUT2)
    f = flicker(t)
    d = t - CUT2
    here = t < GONE or (t < GONE + 0.36 and int(t * 30) % 4 < 2)
    c.save()
    shake = 1.2 + 3.5 * max(0, 1 - abs(t - GONE) * 4)
    c.translate(180 + shake * math.sin(t * 61), 300 + shake * math.cos(t * 53))
    z = lerp(1.18, 1.36, ease(u))
    c.scale(z, z)
    c.translate(-180, -300)
    put(c, street(), -120, -90, 520, 760)
    c.drawRect(rect(-100, -100, 600, 900), fill((40, 52, 54), 0.42))
    glow(c, 60, 60, 220, (255, 214, 140), 0.3 * f)
    # the other Max comes closer whenever the light goes
    step = 0 if t < 3.5 else (1 if t < GONE + 0.2 else 2)
    gx, gy, gs = ((268, 432, 0.8), (262, 462, 1.05), (196, 640, 2.05))[step]
    shadow(c, gx, gy, 26 * gs)
    show(c, person(arms=0.02, breath=math.sin(t * 2)), gx, gy, gs, -0.12, "calm", (0, -1, 0.1), (0.1, 0.1, 0.1), (0.08, 0.09, 0.1),
         0.5 if step == 0 else 0.3, (30, 40, 42), roll=0.05 * math.sin(t * 1.3))
    if d > 0.2:
        for k in (-1, 1):
            ex, ey = gx + (k * 10.5 - 2) * gs, gy - 186 * gs
            glow(c, ex, ey, 9 * gs, (230, 255, 240), 0.55)
            c.drawCircle(ex, ey, 1.9 * gs, fill((240, 255, 246)))
    mist(c, t, 0.45, 230, 300)
    if here:
        yaw = lerp(0.75, -0.02, ease(d / 0.45)) - 0.5 * ease((t - 3.55) / 0.25)
        q = math.sin(t * 47) * 0.8
        show(c, person(head_yaw=yaw * 0.6, breath=1.2 * math.sin(t * 9)), 124 + q, 834, 3.05, yaw * 0.6, "scared", (-0.6, -0.5, 0.75),
             (1.1 * f, 0.96 * f, 0.72 * f), (0.30, 0.38, 0.43), 0.0 if t < GONE else 0.55, (170, 220, 210))
    c.restore()
    mist(c, t + 5, 0.25, 420, 240, speed=50)
    beat = max(0, math.sin((t - CUT2) * 2 * PI * 1.9)) ** 3
    c.drawRect(rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial((180, 300), 400, [col((120, 0, 0), 0), col((120, 0, 0), 0.05), col((120, 4, 4), 0.35 + 0.25 * beat)], [0, 0.55, 1])))


def draw(c, t, voice_len):
    c.clear(col((0, 0, 0)))
    (walk_up if t < CUT1 else look_at_poster if t < CUT2 else turn_round)(c, t)
    if not CUT1 <= t < CUT2:                                      # nothing covers the poster
        hud(c, t, 1.0 if t < CUT2 else (0.45 if t < GONE else 0.0))
    speech(c, t, voice_len)
    p = t - GONE - 0.42
    if p > 0:                                                     # the mission message slides in
        a = ease(p / 0.16)
        y = 344 - 26 * (1 - a)
        c.drawRect(rect(0, y, W, 86), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (W, 0)], [col((0, 0, 0), 0.1 * a), col((8, 4, 6), 0.9 * a), col((0, 0, 0), 0.1 * a)])))
        for yy in (y, y + 84):
            c.drawRect(rect(0, yy, W, 2), fill((196, 60, 48), a))
        text(c, "NEW OBJECTIVE", 180, y + 27, 17, (222, 208, 160), a, centre=True)
        text(c, "FIND MAX", 180, y + 68, 42, (240, 236, 224), a, "Liberation Serif", centre=True)


# ------------------------------------------------------------------ the old TV
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16
DITHER = (np.tile(BAYER, (H // 4, W // 4))[..., None] * 8).astype(np.uint8)


def old_tv(now, before, t):
    """One small frame -> what the TV shows, still small."""
    a = now.copy()
    a[1::2] = before[1::2] // 2 + now[1::2] // 2                  # odd lines lag behind
    a = np.minimum(a.astype(np.uint16) + DITHER, 255).astype(np.uint8) & 0xF8
    im = Image.fromarray(a)
    soft = np.asarray(im.resize((W // 8, H // 8), Image.BOX).resize((W, H), Image.BICUBIC)).astype(np.uint16)
    b = a.astype(np.uint16)
    b = b + (soft * soft >> 10)                                   # bright things glow
    b[:, 1:, 0] = (b[:, 1:, 0] + b[:, :-1, 0]) // 2               # colours smear sideways
    b[:, :-1, 2] = (b[:, :-1, 2] + b[:, 1:, 2]) // 2
    b = np.minimum(b, 255).astype(np.uint8)
    if GONE - 0.05 < t < GONE + 0.4 or abs(t - CUT1) < 0.05:      # the picture tears
        r = np.random.default_rng(int(t * 30))
        for _ in range(7):
            y, h = int(r.integers(0, H - 40)), int(r.integers(4, 36))
            b[y:y + h] = np.roll(b[y:y + h], int(r.integers(-40, 40)), 1)
    return b


def overlay():
    def make():
        y = np.arange(1920)
        line = np.where(y % 6 < 3, 0, 34)[:, None] * np.ones((1, 1080))
        yy, xx = np.mgrid[0:1920, 0:1080]
        v = np.hypot((xx - 540) / 760, (yy - 900) / 1300)
        a = np.clip(line + 130 * np.clip(v - 0.62, 0, 1), 0, 200)
        return image(np.dstack([np.zeros((1920, 1080, 3)), a]))
    return keep("overlay", make)


def big(small):
    s = keep("bigs", lambda: skia.Surface(1080, 1920))
    c = s.getCanvas()
    c.drawImageRect(image(small), rect(0, 0, 1080, 1920), LINEAR)
    c.drawImage(overlay(), 0, 0)
    return s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]


def small_frame(t, voice_len):
    s = keep("smalls", lambda: skia.Surface(W, H))
    draw(s.getCanvas(), t, voice_len)
    return s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].copy()


# ------------------------------------------------------------------ sound
def sound(voice, out):
    import soundfile as sf
    n = int(END * SR)
    mixd = np.zeros(n + SR * 2, np.float32)
    tt = np.arange(n) / SR
    r = np.random.default_rng(1)

    def load(name):
        a, sr = sf.read(os.path.join(ROOT, "assets", "sfx", name + ".wav"), dtype="float32", always_2d=True)
        a = a.mean(1)
        return np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a).astype(np.float32)

    def add(a, at, g):
        i = int(at * SR)
        a = a[:len(mixd) - i]
        mixd[i:i + len(a)] += g * a / (np.abs(a).max() + 1e-9)

    def tone(fs, dur, decay, shape=np.sin):
        x = np.arange(int(dur * SR)) / SR
        return sum(shape(2 * PI * f * x) for f in fs) * np.exp(-x * decay) * np.minimum(1, x * 300)

    def crunchy(a, k=3):                                          # low-quality samples, like the old sound chips
        return np.round(np.repeat(a[::k], k)[:len(a)] * 90) / 90

    drone = sum(np.sin(2 * PI * f * tt + 2 * math.sin(i) * np.sin(2 * PI * 0.21 * tt)) / (i + 1) for i, f in enumerate((49, 73.4, 77.8, 146.8)))
    add(crunchy(drone * np.minimum(1, tt * 3)), 0, 0.10)
    night = load("amb_night")
    add(np.resize(night, n), 0, 0.05)
    for i in range(3):
        add(crunchy(load("step_concrete_%d" % i)), 0.08 + i * 0.323, 0.26)
    add(crunchy(tone((233.1, 246.9, 349.2, 370), 1.6, 2.6)), CUT1, 0.20)         # cold, sour chord on the poster
    add(load("cloth_1"), CUT1 + 0.1, 0.12)
    for i in range(6):                                            # heart
        at = CUT2 + i * 0.526
        for j, g in ((0, 0.30), (0.15, 0.2)):
            x = np.arange(int(0.2 * SR)) / SR
            add(np.sin(2 * PI * (52 * x + 1.2 * (1 - np.exp(-x * 40)))) * np.exp(-x * 22), at + j, g if at < GONE else g * 0.4)
    up = np.arange(int((GONE - CUT2) * SR)) / ((GONE - CUT2) * SR)
    add(r.normal(0, 1, len(up)) * up ** 4, CUT2, 0.12)
    static = r.normal(0, 1, int(0.38 * SR)) * (np.repeat(r.random(38), int(0.01 * SR) + 1)[:int(0.38 * SR)] > 0.35)
    add(crunchy(static, 6), GONE, 0.17)
    add(tone((41.2, 61.7), 1.2, 3), GONE, 0.34)
    for i, f in enumerate((587.3, 440, 311.1)):                   # the mission sound, made up here
        add(crunchy(tone((f, f * 2.01), 0.9, 5)), GONE + 0.42 + i * 0.11, 0.13)
    v, sr = sf.read(voice, dtype="float32")
    v = np.interp(np.arange(0, len(v), sr / SR), np.arange(len(v)), v)
    add(v, VOICE_AT, 0.85)
    m = mixd[:n]
    m[-SR // 12:] *= np.linspace(1, 0, SR // 12)
    sf.write(out, m / max(1, np.abs(m).max() * 1.05), SR)


def main():
    if sys.argv[1] == "--stills":
        os.makedirs(sys.argv[3], exist_ok=True)
        for s in sys.argv[2].split(","):
            t = float(s)
            f = old_tv(small_frame(t, 4.0), small_frame(max(0, t - 1 / FPS), 4.0), t)
            Image.fromarray(big(f)).save(os.path.join(sys.argv[3], "%05.2f.png" % t))
        return
    import soundfile as sf
    out, voice = sys.argv[1:3]
    voice_len = sf.info(voice).duration
    wav = out + ".wav"
    sound(voice, wav)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-i", wav,
                           "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                           "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
    before = None
    for i in range(int(END * FPS)):
        now = small_frame(i / FPS, voice_len)
        ff.stdin.write(big(old_tv(now, now if before is None else before, i / FPS)).tobytes())
        before = now
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg failed")
    os.remove(wav)


if __name__ == "__main__":
    main()
