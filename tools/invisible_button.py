"""The invisible button: a one-minute 2D story Short in the PS2 look, 1080x1920, 30 fps, with voice, music and sounds.

    python tools/invisible_button.py out.mp4 voice_dir              the whole video (voice_dir: one wav per line)
    python tools/invisible_button.py --stills never+1,bank dir voice_dir     a few frames as pictures (line id + seconds)
    python tools/invisible_button.py --thumbnail out.jpg

The words are in invisible_button_script.py, the voice is audio_tools/lively_man.py, and the drawing tools and the old
TV finish come from ps2_look.py (same installs). While Leo is invisible we see him as a faint blue ghost; the people in
the story do not. No logos or designs from real games, cars, shops or banks.
"""
import contextlib
import math
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import skia
from PIL import Image

import ps2_look as P
from invisible_button_script import SCRIPT, SHOWN
from ps2_look import FPS, H, LINEAR, PI, ROOT, SR, W, col, ease, fill, glow, image, keep, lerp, noise, paint_on, panel, pen, poly, put, rect, shadow, speckle, text

P.GONE = P.CUT1 = -99                                             # the look test's own picture tears
START = 0.12
RED, GREEN, GOLD, WHITE = (214, 52, 44), (96, 220, 130), (240, 200, 90), (238, 240, 232)


# ------------------------------------------------------------------ people
WHO = {
    "leo": dict(skin=(206, 158, 126), hair=(66, 44, 32), top=(44, 104, 190), legs=(74, 70, 66), style="spiky"),
    "mum": dict(skin=(212, 164, 134), hair=(128, 62, 34), top=(178, 84, 112), legs=(60, 64, 92), style="long"),
    "guard": dict(skin=(150, 104, 78), hair=(34, 28, 26), top=(50, 60, 92), legs=(40, 46, 66), style="cap"),
    "a": dict(skin=(224, 178, 146), hair=(196, 150, 72), top=(70, 140, 84), legs=(70, 82, 120), style="long"),
    "b": dict(skin=(126, 84, 62), hair=(30, 26, 26), top=(206, 142, 52), legs=(60, 60, 66), style="spiky"),
    "c": dict(skin=(206, 158, 126), hair=(120, 60, 36), top=(136, 72, 150), legs=(80, 66, 56), style="cap"),
}


def face(c, mood):
    if mood in ("calm", "side", "smile", "scared"):
        return P.face_paint(c, mood)
    P.face_paint(c, "scared" if mood == "shout" else "calm")
    skin = fill((206, 158, 126), 1, True)
    if mood == "grin":
        c.drawRect(rect(46, 96, 38, 18), skin)
        c.drawPath(poly((44, 94), (84, 94), (78, 110), (64, 116), (50, 110)), fill((74, 20, 24), 1, True))
        c.drawRect(rect(47, 95, 34, 6), fill((236, 232, 222)))
    elif mood == "sad":
        c.drawRect(rect(46, 98, 38, 16), skin)
        c.drawArc(rect(48, 102, 32, 20), 200, 140, False, pen((110, 50, 46), 4, 1, True))
        for k in (-1, 1):                                         # eyelids and tears
            c.drawRect(rect(64 + k * 24 - 14, 53, 28, 9), fill((186, 136, 108), 1, True))
            c.drawOval(rect(64 + k * 27 - 3, 74, 6, 11), fill((170, 214, 240), 0.9, True))
    elif mood == "shout":
        c.drawRect(rect(50, 96, 28, 22), skin)
        c.drawOval(rect(47, 94, 34, 28), fill((64, 16, 20), 1, True))
        c.drawRect(rect(53, 96, 22, 5), fill((232, 228, 216)))


def atlas(who, mood):
    k = WHO[who]

    def make():
        a = np.zeros((256, 256, 3), np.float32)
        a[:128, :128] = speckle((206, 158, 126), 128, 128, 4, 1, 0.18, 4)
        a[:128, 128:] = speckle(k["top"], 128, 128, 6, 2, 0.5, 9)
        a[128:, :128] = speckle(k["legs"], 128, 128, 6, 3, 0.6, 10)
        streak = np.repeat(noise(128, 128, 10, 4)[:1], 128, 0)[..., None]
        a[128:, 128:192] = np.array(k["hair"]) * (0.55 + 0.9 * streak[:, :64])
        a[128:192, 192:] = speckle(k["skin"], 64, 64, 3, 5, 0.2, 4)
        a[192:, 192:] = speckle((206, 204, 192), 64, 64, 3, 6, 0.4, 6)
        dark = tuple(v * 0.5 for v in k["top"])

        def draw(c):
            c.save()
            c.clipRect(rect(0, 0, 128, 128))
            face(c, mood)
            c.restore()
            if who == "guard":
                c.drawRect(rect(186, 0, 12, 100), fill((22, 24, 34)))
                c.drawPath(poly((214, 26), (228, 26), (226, 40), (221, 45), (216, 40)), fill((226, 190, 90)))
            elif who == "mum":                                    # an apron
                c.drawRect(rect(162, 34, 60, 94), fill((232, 224, 204)))
                c.drawRect(rect(176, 78, 32, 26), pen((170, 150, 130), 2))
            else:
                c.drawLine(192, 4, 192, 128, pen(dark, 3, 1, True))
                c.drawPath(poly((160, 84), (224, 84), (236, 116), (148, 116)), pen(dark, 3, 1, True))
                for q in (-1, 1):
                    c.drawLine(192 + q * 12, 0, 192 + q * 13, 40, pen((226, 220, 206), 3, 1, True))
            c.drawRect(rect(128, 118, 128, 10), fill(dark, 0.8))
        im = paint_on(a, draw)
        if k["skin"] == (206, 158, 126):
            return im
        arr = im.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.float32)
        ratio = np.array(k["skin"], np.float32) / np.array((206, 158, 126), np.float32)
        f = arr[:128, :128]
        white = (f.min(2, keepdims=True) > 190) * 1.0             # keep the whites of the eyes
        arr[:128, :128] = f * (ratio * (1 - white) + white)
        return image(arr)
    return keep(("who", who, mood), make)


def head(m, style):
    if style == "spiky":
        return P.head(m)
    m.loft("face", [(0, -52, -2), (0, -49, -1), (0, -38, 0), (0, -20, 0), (0, -8, 2), (0, 1, 4)],
           [15, 21, 25, 24.5, 19, 10], [15, 21, 24, 23, 19, 10], 12, front=True)
    for k in (-1, 1):
        m.loft("skin", [(k * 25, -31, -2), (k * 26, -24, -2), (k * 24, -17, -1)], [3, 4, 2], [4, 5, 3], 5)
    if style == "long":
        m.loft("hair", [(0, -62, -4), (0, -58, -4), (0, -49, -4), (0, -39, -8)], [12, 23, 29, 29], [12, 22, 28, 24], 10)
        m.loft("hair", [(0, -46, -13), (0, -24, -16), (0, 4, -17), (0, 22, -16)], [27, 30, 29, 18], [16, 16, 13, 6], 8)
        for k in (-1, 1):
            m.loft("hair", [(k * 25, -46, 4), (k * 29, -26, 2), (k * 28, -2, 0), (k * 24, 16, -2)], [6, 7, 7, 2], [10, 9, 8, 3], 6)
        m.loft("hair", [(4, -56, 16), (-14, -50, 22), (-24, -40, 14)], [6, 7, 3], [6, 6, 3], 5)
    else:
        m.loft("hair", [(0, -44, -10), (0, -26, -13), (0, -8, -12)], [27, 26, 18], [17, 15, 9], 8)
        m.loft("red", [(0, -64, -2), (0, -62, -2), (0, -52, -1), (0, -42, 0)], [14, 27, 30, 27], [14, 26, 29, 26], 10)
        m.loft("jean", [(0, -43, 22), (0, -41, 32), (0, -39, 40)], [22, 20, 12], [4, 3, 2], 8)


def body(who, arms=((0.05, 0.16, 0.3), (0.05, 0.16, 0.3)), legs=((0, 0), (0, 0)), yaw=0.0, nod=0.0, breath=0.0, bob=0.0, walk=None):
    """Someone about 200 tall, feet at 0, looking towards us. arms: (how far swung forward, how far out, elbow) for the
    left then the right of the picture; 3.1 forward is straight up. legs: (hip, knee); 1.45, 1.45 is sitting."""
    m = P.Mesh()
    if walk is not None:
        s = math.sin(2 * PI * walk)
        bob -= abs(math.cos(2 * PI * walk)) * 3
        legs = [(0.55 * s * k, 0.75 * max(0, math.cos(2 * PI * walk) * k)) for k in (-1, 1)]
        if arms is None:
            arms = [(-0.5 * s * k, 0.16, 0.35) for k in (-1, 1)]
    for k, (a, bend) in zip((-1, 1), legs):
        hip = np.array([k * 11, -88 + bob, 0])
        knee = hip + 42 * np.array([0, math.cos(a), math.sin(a)])
        foot = knee + 40 * np.array([0, math.cos(a - bend), math.sin(a - bend)])
        m.loft("jean", [hip, (hip + knee) / 2, knee, foot], [12, 11.5, 9.5, 10.5], [13, 12, 10, 10.5], 6)
        m.loft("shoe", [foot + (0, 3, -9), foot + (0, 2, 2), foot + (0, 5, 17)], [8.5, 9.5, 8], [6, 7, 4], 6)
    b = bob + breath
    m.loft("red", [(0, -154 + b, 0), (0, -146 + b, 0), (0, -124 + b, 1), (0, -84 + bob, 0)], [13, 25, 25, 24], [11, 15, 17, 16], 8, front=True)
    if who == "leo":
        m.loft("red", [(0, -161 + b, -9), (0, -152 + b, -13), (0, -138 + b, -15)], [14, 21, 13], [9, 13, 8], 8)
    hands = []
    for k, (a, out, el_) in zip((-1, 1), arms):
        def way(q, o):
            v = np.array([k * o, math.cos(q), math.sin(q)])
            return v / np.linalg.norm(v)
        sh = np.array([k * 27, -144 + b, 0])
        el = sh + 31 * way(a, out)
        ha = el + 29 * way(a + el_, out * 0.4)
        m.loft("sleeve", [sh + (-k * 5, -3, 0), sh, el, ha], [7, 9.5, 8.5, 8.5], [8, 10, 8.5, 8.5], 6)
        d = (ha - el) / np.linalg.norm(ha - el)
        m.loft("skin", [ha - d * 2, ha + d * 6, ha + d * 13], [5, 6.5, 4], [5, 6.5, 4], 6)
        hands.append(ha + d * 9)
    m.loft("skin", [(0, -166 + b, 0), (0, -150 + b, 0)], [8.5, 9.5], [8.5, 9.5], 6)
    first = len(m.p)
    head(m, WHO[who]["style"])
    cy, sy, cn, sn = math.cos(yaw), math.sin(yaw), math.cos(nod), math.sin(nod)
    turn = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cn, sn], [0, -sn, cn]])
    for i in range(first, len(m.p)):
        m.p[i] = turn @ np.asarray(m.p[i]) + (0, -160 + b, 1)
        m.n[i] = turn @ np.asarray(m.n[i])
    return dict(p=np.array(m.p), n=np.array(m.n), uv=m.uv, tri=np.array(m.tri), hands=hands, who=who)


def big_hand():
    """A pointing hand and sleeve, fingertip at 0, arm going down."""
    def make():
        m = P.Mesh()
        m.loft("sleeve", [(6, 300, 0), (5, 190, 0), (4, 104, 0), (4, 98, 0)], [44, 38, 32, 27], [40, 34, 28, 22], 8)
        m.loft("skin", [(4, 106, 0), (4, 88, 0), (3, 62, 0), (2, 44, 0)], [15, 23, 25, 20], [12, 15, 16, 12], 8)
        m.loft("skin", [(-10, 54, 2), (-8, 26, 3), (-3, 8, 3), (0, 0, 3)], [9, 8.5, 7.5, 4], [9, 8.5, 7.5, 4], 8)
        for i in range(3):
            x = 5 + i * 9
            m.loft("skin", [(x, 50, 6), (x + 1, 34 + i * 3, 13), (x + 1, 46 + i * 2, 24), (x, 60, 20)], [7, 7, 6.5, 5], [7, 7, 6.5, 5], 6)
        m.loft("skin", [(-20, 80, 6), (-26, 60, 14), (-14, 46, 22)], [8, 8, 5], [8, 8, 5], 6)
        return dict(p=np.array(m.p, float), n=np.array(m.n), uv=m.uv, tri=np.array(m.tri), hands=[], who="leo")
    return keep("big_hand", make)


def spot(q, x, y, s, yaw=0.0, roll=0.0):
    """Where points of a body land in the picture."""
    q = np.atleast_2d(q)
    cy, sy, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(roll), math.sin(roll)
    q = q @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]).T
    r = q[:, :2] * (1 + q[:, 2] / 900)[:, None] * s
    return np.stack([r[:, 0] * cr - r[:, 1] * sr + x, r[:, 0] * sr + r[:, 1] * cr + y], 1), q[:, 2]


DAY = dict(light=(-0.4, -0.7, 0.7), warm=(0.85, 0.82, 0.74), cold=(0.44, 0.47, 0.52))
DIM = dict(light=(0.3, -0.7, 0.6), warm=(0.85, 0.66, 0.42), cold=(0.24, 0.26, 0.32))


def show(c, b, x, y, s, yaw=0.0, mood="calm", light=(-0.5, -0.6, 0.6), warm=(1.05, 0.95, 0.72), cold=(0.30, 0.38, 0.44), roll=0.0, ghost=0.0):
    """ghost: 0 is solid; above that he is see-through, and higher is easier to see."""
    q, z = spot(b["p"], x, y, s, yaw, roll)
    q = np.round(q * 2) / 2                                       # points snap a little, like on the old machines
    cy, sy = math.cos(yaw), math.sin(yaw)
    n = b["n"] @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]).T
    L = np.array(light) / np.linalg.norm(light)
    lit = np.clip(n @ L, 0, 1)[:, None] * np.array(warm) + np.array(cold) * (0.8 - 0.35 * n[:, 1:2])
    lit = np.clip(lit, 0, 1) * 255
    tri = b["tri"]
    tri = tri[(n[tri].mean(1)[:, 2]) > (-0.05 if ghost else -0.25)]
    idx = tri[np.argsort(z[tri].mean(1))].ravel()
    pos = [skia.Point(float(a), float(v)) for a, v in q[idx]]
    tex = [skia.Point(*b["uv"][i]) for i in idx]
    kind = skia.Vertices.kTriangles_VertexMode
    if ghost:
        c.saveLayer(None, skia.Paint(Color=col((0, 0, 0), min(1, 0.42 * ghost)), ColorFilter=skia.ColorFilters.Blend(col((120, 190, 240), 0.35), skia.BlendMode.kSrcATop)))
    v = skia.Vertices(kind, pos, tex, [skia.Color(int(r), int(g), int(k)) for r, g, k in lit[idx]])
    c.drawVertices(v, skia.Paint(Shader=atlas(b["who"], mood).makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, LINEAR)), skia.BlendMode.kModulate)
    if ghost:
        c.restore()
        c.saveLayer(None, skia.Paint(BlendMode=skia.BlendMode.kPlus))
        rim = np.clip(1.05 - np.abs(n[:, 2]), 0, 1)[:, None] ** 2.2 * np.array((90, 190, 255)) * min(1.2, 0.9 * ghost)
        rim = np.clip(rim, 0, 255)
        c.drawVertices(skia.Vertices(kind, pos, colors=[skia.Color(int(r), int(g), int(k)) for r, g, k in rim[idx]]), skia.Paint(), skia.BlendMode.kDst)
        c.restore()


def hand_at(b, k, x, y, s, yaw=0.0):
    return spot(b["hands"][k], x, y, s, yaw)[0][0]


# ------------------------------------------------------------------ building blocks
@contextlib.contextmanager
def cam(c, x, y, z, shake=0.0, t=0.0, turn=0.0):
    """Look at (x, y): it lands a bit above the middle, clear of the text box."""
    c.save()
    c.translate(180 + shake * math.sin(t * 61), 280 + shake * math.cos(t * 53))
    c.scale(z, z)
    c.rotate(turn)
    c.translate(-x, -y)
    yield
    c.restore()


def still(name, draw, w=520, h=760):
    def make():
        s = skia.Surface(w, h)
        draw(s.getCanvas())
        return s.makeImageSnapshot()
    return keep(("still", name), make)


def tex(rgb, cells=5, seed=1, amount=0.5, grain=9):
    return keep(("tex", rgb, cells, seed, amount), lambda: image(speckle(rgb, 96, 96, cells, seed, amount, grain)))


def tiled(c, im, x, y, w, h):
    c.drawRect(rect(x, y, w, h), skia.Paint(Shader=im.makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, LINEAR)))


def fade(c, x, y, w, h, a, b, across=False, mode=skia.BlendMode.kSrcOver):
    """a, b: (colour, how solid)."""
    ends = [(x, y), (x + w, y)] if across else [(x, y), (x, y + h)]
    c.drawRect(rect(x, y, w, h), skia.Paint(BlendMode=mode, Shader=skia.GradientShader.MakeLinear(ends, [col(*a), col(*b)])))


def corners(c, a=0.7, at=(180, 260), r=420, rgb=(0, 0, 0)):
    c.drawRect(rect(-400, -400, 1400, 1700), skia.Paint(Shader=skia.GradientShader.MakeRadial(at, r, [col(rgb, 0), col(rgb, 0), col(rgb, a)], [0, 0.4, 1])))


def block(c, x, y, w, h, rgb, deep=14, seed=9):
    """A box seen from a little above: y is the top of its front."""
    c.drawPath(poly((x + deep, y - deep), (x + w - deep, y - deep), (x + w, y), (x, y)), fill([min(255, v * 1.25) for v in rgb]))
    tiled(c, tex(tuple(rgb), 4, seed, 0.4), x, y, w, h)
    fade(c, x, y, w, h, ((0, 0, 0), 0), ((0, 0, 0), 0.45))


def boards(c, x, y, w, h, rgb, seed=3, wide=34):
    def make():
        lines = np.repeat(noise(96, 96, 14, seed)[:1], 96, 0)[..., None]
        return image(speckle(rgb, 96, 96, 4, seed + 1, 0.5, 8) * (0.6 + 0.7 * lines))
    tiled(c, keep(("boards", rgb, seed), make), x, y, w, h)
    for i in range(int(w / wide) + 1):
        c.drawRect(rect(x + i * wide, y, 2, h), fill((14, 10, 8), 0.75))
        c.drawRect(rect(x + i * wide + 2, y, 1, h), fill((255, 230, 190), 0.12))


def floor(c, y, rgb, seed=5, lines=True, h=320):
    tiled(c, tex(rgb, 5, seed, 0.45), 0, y, 520, h)
    if lines:
        for i in range(-12, 24):
            c.drawLine(260 + (i * 46 - 240) * 0.62, y, 260 + (i * 46 - 240) * 1.9, y + h, pen((0, 0, 0), 2, 0.3))
        yy, step = y, 12
        while yy < y + h:
            c.drawLine(0, yy, 520, yy, pen((0, 0, 0), 1.5, 0.25))
            yy += step
            step *= 1.45
    fade(c, 0, y, 520, 60, ((0, 0, 0), 0.4), ((0, 0, 0), 0))


def words(c, s, x, y, size, rgb, a=1.0, face_="Liberation Sans"):
    text(c, s, x, y, size, rgb, a, face_, centre=True, shadow=False)


# ------------------------------------------------------------------ the shed and the button
def tin(c, x, y, rgb, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawRect(rect(-18, -40, 36, 40), skia.Paint(Shader=skia.GradientShader.MakeLinear([(-18, 0), (18, 0)], [col((188, 192, 194)), col((226, 230, 230)), col((76, 80, 84))], [0, 0.3, 1])))
    c.drawRect(rect(-18, -31, 36, 21), fill(rgb))
    c.drawRect(rect(6, -31, 12, 21), fill((0, 0, 0), 0.3))
    c.drawOval(rect(-18, -45, 36, 10), fill((206, 210, 210)))
    c.drawOval(rect(-13, -43, 26, 6), fill((110, 114, 118)))
    c.drawPath(poly((-12, -31), (-4, -31), (-6, -20), (-10, -20)), fill([v * 1.2 for v in rgb]))
    c.restore()


def shed_wall(c):
    boards(c, 0, 0, 520, 470, (118, 88, 60))
    boards(c, 0, 470, 520, 290, (84, 66, 50), 6, 52)
    c.drawRect(rect(40, 60, 90, 90), fill((44, 32, 24)))          # window
    fade(c, 47, 67, 76, 76, ((70, 90, 130), 1), ((214, 128, 92), 1))
    c.drawRect(rect(83, 67, 4, 76), fill((44, 32, 24)))
    c.drawRect(rect(47, 103, 76, 4), fill((44, 32, 24)))
    metal = (132, 136, 138)
    c.drawRect(rect(404, 60, 7, 210), fill((150, 112, 70)))       # rake
    c.drawRect(rect(376, 262, 62, 8), fill(metal))
    for i in range(7):
        c.drawRect(rect(377 + i * 9, 268, 4, 22), fill(metal))
    c.drawPath(poly((448, 90), (468, 90), (478, 220), (452, 214)), fill(metal))     # saw
    c.drawRect(rect(440, 66, 34, 28), fill((150, 60, 44)))
    c.drawRect(rect(90, 330, 330, 12), fill((150, 116, 78)))      # shelf
    c.drawRect(rect(90, 342, 330, 7), fill((58, 42, 30)))
    for x in (110, 392):
        c.drawPath(poly((x, 349), (x + 10, 349), (x + 10, 376)), fill((60, 46, 34)))
    fade(c, 0, 0, 520, 760, ((255, 196, 120), 0.12), ((10, 8, 14), 0.55))


TINS = ((122, (52, 110, 170)), (164, (196, 160, 60)), (346, (76, 140, 84)), (388, (170, 80, 60)))


def dome(c, x, y, r, press, on):
    """The big red button. on: how much it glows."""
    c.drawOval(rect(x - r * 1.35, y - r * 0.95, r * 2.7, r * 2.1), fill((36, 38, 42)))
    c.drawOval(rect(x - r * 1.25, y - r * 0.98, r * 2.5, r * 1.95), skia.Paint(Shader=skia.GradientShader.MakeLinear([(x - r, y - r), (x + r, y + r)], [col((206, 208, 206)), col((70, 74, 78))])))
    up = r * 0.42 * (1 - press)
    c.drawOval(rect(x - r, y - r * 0.72, r * 2, r * 1.5), fill((96, 12, 14)))
    c.drawRect(rect(x - r, y - up, r * 2, up), fill((130, 18, 18)))
    c.drawOval(rect(x - r, y - r * 0.75 - up, r * 2, r * 1.5), skia.Paint(Shader=skia.GradientShader.MakeRadial(
        (x - r * 0.3, y - r * 0.4 - up), r * 1.5, [col((255, 130 + 80 * on, 110 + 60 * on)), col((222, 34, 30)), col((120, 10, 14))], [0, 0.4, 1])))
    c.drawOval(rect(x - r * 0.55, y - r * 0.6 - up, r * 0.7, r * 0.34), fill((255, 230, 220), 0.6))
    glow(c, x, y - up, r * 3.2, (255, 40, 30), 0.2 + 0.4 * on)


def button_wall(c, press=0.0, on=0.5, clean=0.0):
    """Close up: the sign (its bottom half under dust until it is wiped) and the button. The middle is x 260."""
    put(c, still("planks", lambda k: (boards(k, 0, 0, 520, 760, (112, 84, 58), 8, 74), fade(k, 0, 0, 520, 760, ((0, 0, 0), 0.1), ((0, 0, 0), 0.6)))), 0, -40, 520, 800)

    def sign(k):
        k.drawRect(rect(6, 8, 254, 168), fill((0, 0, 0), 0.5))
        tiled(k, tex((206, 198, 170), 4, 21, 0.3, 6), 0, 0, 254, 168)
        k.save()
        k.clipRect(rect(0, 0, 254, 168))
        for i in range(-2, 28):                                   # yellow and black edge
            q = poly((i * 24, 0), (i * 24 + 12, 0), (i * 24 - 2, 12), (i * 24 - 14, 12))
            k.drawPath(q, fill((26, 24, 24)))
        k.restore()
        words(k, "DO NOT PRESS", 127, 57, 30, (176, 26, 24))
        k.drawRect(rect(18, 70, 218, 2), fill((60, 50, 44), 0.6))
        words(k, "THERE IS NO", 127, 109, 31, (32, 28, 28))
        words(k, "WAY BACK", 127, 146, 36, (32, 28, 28))
        for x in (12, 242):
            for y in (22, 158):
                k.drawCircle(x, y, 4, fill((104, 106, 108)))
    put(c, still("sign", sign, 262, 178), 133, 122, 262, 178)

    def dust():
        n = noise(262, 106, 5, 31)
        yy, xx = np.mgrid[0:106, 0:262]
        edge = np.clip(np.minimum(np.minimum(xx, 254 - xx) / 14, np.minimum(yy, 98 - yy) / 12), 0, 1)
        a = np.clip(edge * 1.6 + n - 0.6, 0, 1) * 255
        return np.dstack([speckle((112, 94, 74), 262, 106, 6, 32, 0.55, 9), a])
    d = keep("dustn", dust)
    if clean < 1:
        a = d.copy()
        xx = np.arange(262)[None, :] + 14 * np.sin(np.arange(106)[:, None] / 9)
        a[..., 3] *= np.clip((xx - clean * 300 + 12) / 22, 0, 1)
        put(c, image(a), 133, 192, 262, 106)
    dome(c, 260, 388, 56, press, on)


def poke(c, x, y, s=1.0, roll=-0.35, ghost=0.0, **k):
    show(c, big_hand(), x, y, s, 0, "calm", roll=roll, ghost=ghost, **{**DIM, **k})


def garden(dark):
    def draw(c):
        if dark:
            fade(c, 0, 0, 520, 470, ((22, 24, 52), 1), ((190, 96, 84), 1))
        else:
            fade(c, 0, 0, 520, 470, ((84, 146, 214), 1), ((206, 226, 226), 1))
            for i, (x, y) in enumerate(((60, 130), (330, 90), (470, 170))):
                for j in range(4):
                    c.drawOval(rect(x + j * 24 - 40, y - (j % 2) * 12, 60, 28), fill((250, 250, 246), 0.8))
        for i in range(9):
            c.drawCircle(i * 68 - 10, 330 + 12 * (i % 3), 52, fill((52, 88, 56) if not dark else (22, 30, 36)))
        boards(c, 0, 336, 520, 130, (150, 112, 74), 14, 26)
        c.drawRect(rect(0, 356, 520, 7), fill((96, 70, 46)))
        tiled(c, tex((84, 132, 60), 6, 15, 0.7), 0, 460, 520, 300)
        fade(c, 0, 460, 520, 300, ((0, 0, 0), 0.25), ((0, 0, 0), 0))
        # the shed
        boards(c, 270, 220, 190, 256, (136, 98, 64), 17, 24)
        c.drawPath(poly((250, 226), (365, 140), (480, 226)), fill((58, 50, 50)))
        c.drawPath(poly((276, 224), (365, 160), (454, 224)), fill((112, 80, 54)))
        c.drawRect(rect(318, 276, 94, 200), fill((36, 26, 20)))
        boards(c, 323, 281, 84, 195, (110, 76, 48), 18, 21)
        c.drawCircle(396, 380, 4, fill((200, 180, 120)))
        for x, y, r in ((40, 470, 16), (76, 478, 13), (236, 474, 14), (484, 478, 15)):
            for j in range(5):
                a = j * 1.26
                c.drawCircle(x + math.cos(a) * r * 0.5, y - r + math.sin(a) * r * 0.5, r * 0.35, fill((226, 90 + 25 * (x % 4), 110)))
            c.drawRect(rect(x - 1, y - r, 3, r + 10), fill((50, 100, 48)))
        if dark:
            c.drawRect(rect(0, 0, 520, 760), skia.Paint(Color=col((118, 104, 152)), BlendMode=skia.BlendMode.kMultiply))
    return still(("garden", dark), draw)


# ------------------------------------------------------------------ town places
def bank_front(c):
    fade(c, 0, 0, 520, 470, ((92, 150, 210), 1), ((214, 226, 220), 1))
    tiled(c, tex((198, 188, 164), 4, 51, 0.3), 40, 170, 440, 300)
    c.drawPath(poly((20, 176), (260, 66), (500, 176)), fill((176, 166, 142)))
    c.drawPath(poly((62, 168), (260, 82), (458, 168)), fill((206, 198, 176)))
    c.drawRect(rect(20, 174, 480, 14), fill((226, 218, 196)))
    c.drawRect(rect(150, 192, 220, 46), fill((40, 48, 58)))
    text(c, "BANK", 260, 230, 42, GOLD, centre=True)
    for x in (60, 128, 372, 440):
        c.drawRect(rect(x - 6, 188, 44, 10), fill((226, 218, 196)))
        c.drawRect(rect(x, 198, 32, 264), skia.Paint(Shader=skia.GradientShader.MakeLinear([(x, 0), (x + 32, 0)], [col((232, 226, 206)), col((206, 198, 174)), col((108, 102, 90))], [0, 0.4, 1])))
        c.drawRect(rect(x - 6, 456, 44, 14), fill((214, 206, 184)))
    c.drawRect(rect(184, 256, 152, 214), fill((54, 46, 40)))
    fade(c, 190, 262, 140, 208, ((255, 220, 150), 1), ((120, 84, 50), 1))
    tiled(c, tex((132, 130, 124), 5, 52), 0, 470, 520, 296)
    for i in range(4):
        c.drawRect(rect(150 - i * 22, 470 + i * 14, 220 + i * 44, 14), fill((196 - i * 10, 190 - i * 10, 172 - i * 10)))
        c.drawRect(rect(150 - i * 22, 481 + i * 14, 220 + i * 44, 3), fill((90, 86, 78)))


def bank_inside(c):
    tiled(c, tex((176, 170, 150), 4, 53, 0.35), 0, 0, 520, 440)
    c.drawRect(rect(0, 60, 520, 8), fill((150, 112, 60)))
    floor(c, 430, (150, 140, 122), 54)
    c.drawCircle(150, 290, 128, fill((66, 70, 76)))               # the open vault
    c.drawCircle(150, 290, 112, fill((20, 18, 18)))
    glow(c, 150, 300, 150, (255, 206, 90), 0.8)
    for j in range(5):
        for i in range(6 - j):
            x, y = 86 + i * 23 + j * 11, 372 - j * 16
            c.drawPath(poly((x + 4, y - 14), (x + 18, y - 14), (x + 22, y), (x, y)), fill((236 - 8 * (i % 2), 186, 66)))
            c.drawLine(x + 4, y - 14, x + 18, y - 14, pen((255, 240, 170), 2))
    for i in range(12):
        a = i * PI / 6
        c.drawCircle(150 + 120 * math.cos(a), 290 + 120 * math.sin(a), 5, fill((160, 164, 168)))
    c.drawPath(poly((282, 170), (316, 190), (316, 396), (282, 412)), fill((96, 102, 108)))        # its door, swung out
    c.drawRect(rect(330, 168, 110, 34), fill((40, 48, 58)))
    text(c, "VAULT", 385, 193, 24, GOLD, centre=True)


def town_day(c):
    fade(c, 0, 0, 520, 470, ((80, 142, 212), 1), ((226, 226, 206), 1))
    for i, (x, wall) in enumerate(((-30, (178, 150, 122)), (140, (150, 168, 172)), (320, (186, 164, 140)))):
        put(c, P.house(9, wall, 60 + i), x, 170 + 14 * (i % 2), 190, 280)
    for x in (120, 312, 500):
        c.drawRect(rect(x - 5, 380, 10, 80), fill((90, 66, 46)))
        for dx, dy, r in ((0, -40, 36), (-22, -14, 28), (22, -16, 28)):
            c.drawCircle(x + dx, 372 + dy, r, fill((66 + dy // 3, 128 + dy, 62)))
    tiled(c, tex((92, 140, 68), 6, 61, 0.6), 0, 440, 520, 24)
    tiled(c, tex((160, 156, 146), 5, 62, 0.4), 0, 462, 520, 26)
    c.drawRect(rect(0, 486, 520, 6), fill((206, 202, 190)))
    tiled(c, tex((72, 74, 80), 6, 63, 0.5), 0, 492, 520, 270)
    for x in range(10, 520, 130):
        c.drawPath(poly((x + 12, 612), (x + 82, 612), (x + 76, 624), (x, 624)), fill((226, 218, 176)))


def wheel(c, x, y, r, a):
    c.drawCircle(x, y, r, fill((18, 18, 20)))
    c.drawCircle(x, y, r * 0.66, fill((170, 174, 180)))
    for i in range(5):
        q = a + i * 2 * PI / 5
        c.drawLine(x, y, x + r * 0.6 * math.cos(q), y + r * 0.6 * math.sin(q), pen((50, 52, 58), r * 0.16))
    c.drawCircle(x, y, r * 0.18, fill((70, 72, 78)))


def supercar(c, x, y, s, spin=0.0, lights=0.0, driver=None):
    """Facing right, wheels on y, about 280 long. An invented car."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawOval(rect(-140, -8, 284, 18), fill((0, 0, 0), 0.5))
    c.drawPath(poly((-62, -62), (-24, -88), (30, -88), (74, -58)), fill((28, 34, 44)))
    c.drawPath(poly((-18, -84), (26, -84), (62, -60), (-18, -60)), fill((96, 130, 156)))
    if driver:
        driver(c)
    c.drawPath(poly((10, -84), (26, -84), (44, -72), (30, -60), (4, -60)), fill((220, 236, 244), 0.35))
    c.drawPath(poly((-66, -60), (-24, -92), (32, -92), (28, -86), (-20, -86), (-52, -60)), fill((196, 26, 32)))
    c.drawPath(poly((-136, -60), (-60, -64), (78, -60), (138, -36), (140, -14), (-138, -14)), fill((214, 30, 34)))
    c.drawPath(poly((-136, -60), (-60, -64), (78, -60), (138, -36), (-130, -48)), fill((250, 84, 70)))
    c.drawPath(poly((-138, -26), (140, -24), (140, -12), (-138, -12)), fill((104, 12, 20)))
    c.drawPath(poly((-60, -46), (-20, -42), (-34, -24), (-58, -26)), fill((40, 10, 14)))
    c.drawPath(poly((-140, -82), (-98, -80), (-98, -74), (-140, -75)), fill((40, 14, 18)))
    c.drawRect(rect(-124, -78, 6, 20), fill((40, 14, 18)))
    c.drawPath(poly((104, -48), (134, -36), (132, -30), (108, -38)), fill((255, 250, 220) if lights else (200, 206, 206)))
    c.drawRect(rect(-138, -44, 8, 12), fill((255, 90, 60)))
    c.drawLine(-14, -60, -20, -18, pen((110, 12, 20), 2))
    for wx in (-86, 88):
        c.drawCircle(wx, -20, 27, fill((30, 8, 12)))
        wheel(c, wx, -20, 23, spin)
    if lights:
        glow(c, 124, -38, 40, (255, 246, 200), 0.9 * lights)
        c.drawPath(poly((126, -42), (330, -90), (330, 10), (126, -30)), skia.Paint(BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeLinear(
            [(126, 0), (330, 0)], [col((255, 246, 200), 0.4 * lights), col((255, 246, 200), 0)])))
    c.restore()


def police_side(c, x, y, s, spin, t):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawOval(rect(-124, -8, 250, 18), fill((0, 0, 0), 0.5))
    c.drawPath(poly((-78, -66), (-54, -106), (26, -106), (64, -66)), fill((226, 228, 230)))
    c.drawPath(poly((-66, -68), (-48, -100), (-14, -100), (-14, -68)), fill((60, 84, 104)))
    c.drawPath(poly((-8, -68), (-8, -100), (22, -100), (50, -68)), fill((60, 84, 104)))
    c.drawPath(poly((-122, -66), (72, -68), (122, -52), (124, -14), (-122, -14)), fill((222, 224, 228)))
    for i in range(12):
        for j in range(2):
            c.drawRect(rect(-118 + i * 20, -50 + j * 11, 20, 11), fill((30, 74, 170) if (i + j) % 2 else (240, 220, 60)))
    c.drawRect(rect(-122, -22, 246, 8), fill((90, 94, 100)))
    for wx in (-76, 78):
        c.drawCircle(wx, -18, 25, fill((26, 28, 32)))
        wheel(c, wx, -18, 21, spin)
    on = int(t * 9) % 2
    for k in (0, 1):
        c.drawRect(rect(-34 + k * 20, -116, 20, 10), fill((110, 160, 255) if on == k else (30, 50, 120)))
    glow(c, -24 + 20 * on, -112, 90, (60, 120, 255), 0.9)
    glow(c, 122, -42, 34, (255, 250, 220), 0.8)
    c.restore()


def supercar_front(c, x, y, s, t):
    """Coming at us, with an empty driver's seat and a wheel that turns by itself."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawOval(rect(-140, -12, 280, 30), fill((0, 0, 0), 0.6))
    for k in (-1, 1):
        c.drawRect(rect(k * 104 - 20, -44, 40, 48), fill((16, 16, 18)))
    c.drawPath(poly((-84, -176), (84, -176), (122, -92), (-122, -92)), fill((190, 24, 30)))
    c.drawPath(poly((-76, -168), (76, -168), (106, -98), (-106, -98)), fill((30, 36, 44)))
    for k in (-1, 1):                                             # two empty seats
        c.drawPath(poly((k * 44 - 26, -98), (k * 42 - 22, -140), (k * 42 + 22, -140), (k * 44 + 26, -98)), fill((132, 96, 66)))
        c.drawPath(poly((k * 42 - 12, -142), (k * 41 - 10, -158), (k * 41 + 10, -158), (k * 42 + 12, -142)), fill((150, 110, 76)))
        c.drawLine(k * 43, -138, k * 44, -100, pen((90, 62, 44), 2))
    a = 0.9 * math.sin(t * 5)
    c.save()
    c.translate(-46, -104)
    c.scale(1, 0.72)
    c.rotate(math.degrees(a))
    c.drawCircle(0, 0, 25, pen((14, 14, 16), 7))
    c.drawCircle(0, 0, 25, pen((120, 124, 130), 1.5))
    for q in (0, 2.3, 3.98):
        c.drawLine(0, 0, 24 * math.sin(q + PI), 24 * math.cos(q + PI) * -1, pen((14, 14, 16), 6))
    c.drawCircle(0, 0, 7, fill((180, 40, 40)))
    c.restore()
    c.drawPath(poly((-40, -168), (-10, -168), (-50, -98), (-84, -98)), fill((220, 236, 250), 0.13))
    c.drawPath(poly((-122, -94), (122, -94), (140, -58), (-140, -58)), fill((246, 70, 60)))
    c.drawPath(poly((-46, -94), (46, -94), (30, -58), (-30, -58)), fill((255, 108, 88)))
    c.drawPath(poly((-140, -58), (140, -58), (136, -18), (-136, -18)), fill((204, 26, 32)))
    c.drawPath(poly((-60, -44), (60, -44), (48, -22), (-48, -22)), fill((26, 10, 12)))
    for k in (-1, 1):
        c.drawPath(poly((k * 132, -60), (k * 78, -52), (k * 84, -42), (k * 130, -44)), fill((255, 252, 226)))
        glow(c, k * 106, -50, 56, (255, 246, 206), 0.9)
        c.drawPath(poly((k * 122, -44), (k * 76, -38), (k * 84, -22), (k * 122, -24)), fill((26, 10, 12)))
        c.drawPath(poly((k * 122, -108), (k * 146, -112), (k * 146, -96), (k * 124, -96)), fill((180, 24, 30)))
    c.drawRect(rect(-32, -40, 64, 15), fill((240, 236, 200)))
    words(c, "L30 GO", 0, -28, 14, (24, 24, 24))
    c.restore()


def game_shop(c):
    tiled(c, tex((54, 62, 110), 4, 71, 0.4), 0, 0, 520, 440)
    floor(c, 430, (92, 92, 112), 72)
    c.drawRect(rect(150, 166, 220, 42), fill((18, 18, 34)))
    text(c, "GAME SHOP", 260, 198, 32, (120, 240, 230), centre=True)
    r = np.random.default_rng(4)
    for j in range(3):
        y = 236 + j * 66
        for side in (20, 372):
            c.drawRect(rect(side, y, 128, 7), fill((176, 180, 190)))
            for i in range(7):
                rgb = [int(v) for v in r.integers(60, 230, 3)]
                c.drawRect(rect(side + 4 + i * 17, y - 40, 14, 40), fill(rgb))
                c.drawRect(rect(side + 6 + i * 17, y - 34, 10, 12), fill((240, 240, 235), 0.7))


def console_box(c, x, y, s, a=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s)
    c.drawPath(poly((-50, -44), (-38, -58), (62, -58), (50, -44)), fill((250, 250, 252)))
    c.drawPath(poly((50, -44), (62, -58), (62, 28), (50, 44)), fill((120, 130, 160)))
    c.drawRect(rect(-50, -44, 100, 88), fill((226, 230, 238)))
    c.drawRect(rect(-50, -44, 100, 20), fill((40, 70, 170)))
    words(c, "BRAND NEW", 0, -29, 14, WHITE)
    c.drawPath(poly((-30, -14), (-14, -18), (-8, 20), (-24, 20)), fill((34, 36, 48)))             # an invented console
    c.drawPath(poly((-24, -14), (-18, -15), (-13, 20), (-19, 20)), fill((90, 220, 230)))
    words(c, "5", 20, 21, 50, (40, 70, 170))
    words(c, "CONSOLE", 0, 38, 13, (40, 44, 60))
    c.restore()


def gamepad(c, x, y, s, a=0.0, on=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s)
    c.drawPath(poly((-34, -16), (34, -16), (46, 0), (52, 30), (40, 36), (22, 16), (-22, 16), (-40, 36), (-52, 30), (-46, 0)), fill((206, 210, 220)))
    c.drawPath(poly((-46, 0), (-52, 30), (-40, 36), (-22, 16), (22, 16), (40, 36), (52, 30), (46, 0), (30, 9), (-30, 9)), fill((140, 146, 162)))
    c.drawRect(rect(-33, -9, 5, 15), fill((40, 42, 52)))
    c.drawRect(rect(-38, -4, 15, 5), fill((40, 42, 52)))
    for i, rgb in enumerate(((250, 200, 60), (90, 210, 130), (240, 110, 150), (100, 170, 250))):
        c.drawCircle(30 + 6.5 * math.cos(i * PI / 2), -1 + 6.5 * math.sin(i * PI / 2), 3, fill(rgb))
    for k in (-1, 1):
        c.drawCircle(k * 13, 9, 7, fill((50, 52, 62)))
        c.drawCircle(k * 13, 8, 5, fill((92, 96, 110)))
    c.drawRect(rect(-8, -12, 16, 4), fill((90, 230, 240), 0.3 + 0.7 * on))
    if on:
        glow(c, 0, -10, 40, (80, 220, 250), 0.5 * on)
    c.restore()


def money_bag(c, x, y, s, a=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s)
    c.drawPath(poly((-10, -34), (10, -34), (30, -8), (34, 18), (22, 34), (-22, 34), (-34, 18), (-30, -8)), fill((168, 132, 84)))
    c.drawPath(poly((10, -34), (30, -8), (34, 18), (22, 34), (6, 34), (16, 6)), fill((112, 84, 52)))
    c.drawPath(poly((-16, -50), (16, -50), (9, -34), (-9, -34)), fill((190, 152, 100)))
    c.drawRect(rect(-12, -37, 24, 6), fill((90, 50, 30)))
    words(c, "£", -2, 20, 38, (54, 38, 22))
    c.restore()


def note(c, x, y, a, s=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s * (0.35 + 0.65 * abs(math.cos(a / 40))))
    c.drawRect(rect(-14, -7, 28, 14), fill((110, 176, 116)))
    c.drawRect(rect(-11, -5, 22, 10), pen((214, 236, 204), 1.5))
    c.drawCircle(0, 0, 3.5, fill((214, 236, 204)))
    c.restore()


def bedroom(c):
    tiled(c, tex((62, 66, 112), 4, 81, 0.4), 0, 0, 520, 450)
    floor(c, 446, (84, 64, 54), 82)
    c.drawRect(rect(40, 90, 110, 120), fill((30, 28, 40)))
    fade(c, 48, 98, 94, 104, ((10, 14, 40), 1), ((44, 56, 100), 1))
    c.drawCircle(112, 130, 13, fill((236, 236, 210)))
    c.drawRect(rect(93, 98, 4, 104), fill((30, 28, 40)))
    c.drawRect(rect(90, 300, 340, 90), fill((84, 58, 42)))        # the bed
    c.drawPath(poly((110, 370), (410, 370), (460, 470), (60, 470)), fill((60, 110, 170)))
    c.drawRect(rect(60, 468, 400, 70), fill((44, 80, 130)))
    c.drawRect(rect(290, 340, 110, 38), fill((214, 214, 220)))


def kitchen(c):
    tiled(c, tex((206, 178, 122), 4, 91, 0.25), 0, 0, 520, 450)
    for i in range(0, 520, 26):
        c.drawRect(rect(i, 0, 9, 450), fill((222, 200, 150), 0.35))
    c.drawRect(rect(60, 120, 120, 130), fill((236, 230, 212)))
    fade(c, 69, 129, 102, 112, ((36, 44, 90), 1), ((206, 110, 90), 1))
    c.drawRect(rect(118, 129, 4, 112), fill((236, 230, 212)))
    for x in (52, 156):
        c.drawPath(poly((x, 112), (x + 34, 112), (x + 26, 254), (x + 4, 254)), fill((176, 66, 58)))
    for x in (340, 416):
        c.drawRect(rect(x, 90, 72, 104), fill((120, 146, 132)))
        c.drawRect(rect(x + 7, 98, 58, 88), pen((82, 104, 94), 2))
        c.drawCircle(x + 60, 176, 3, fill((230, 220, 180)))
    c.drawRect(rect(320, 296, 200, 12), fill((226, 220, 204)))
    c.drawRect(rect(320, 308, 200, 140), fill((112, 138, 124)))
    c.drawRect(rect(350, 262, 46, 34), fill((190, 196, 200)))     # a pan
    c.drawRect(rect(394, 270, 30, 6), fill((60, 60, 64)))
    floor(c, 446, (150, 118, 86), 92)


def table(c, plates=(180, 340)):
    c.drawPath(poly((70, 424), (450, 424), (510, 486), (10, 486)), fill((172, 116, 72)))
    c.drawPath(poly((70, 424), (450, 424), (456, 430), (64, 430)), fill((206, 150, 98)))
    boards(c, 10, 486, 500, 20, (120, 78, 48), 93, 60)
    for x in plates:
        plate(c, x, 456)


def plate(c, x, y, food=True, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawOval(rect(-42, -13, 84, 28), fill((120, 80, 50), 0.6))
    c.drawOval(rect(-42, -16, 84, 27), fill((236, 238, 240)))
    c.drawOval(rect(-30, -12, 60, 18), fill((206, 210, 214)))
    if food:
        for i, (dx, dy) in enumerate(((-14, -6), (-6, -9), (4, -8), (-10, -2), (0, -3))):     # peas, sausage, mash
            c.drawCircle(dx - 6, dy, 3.6, fill((92, 170, 70)))
        c.drawOval(rect(2, -14, 26, 13), fill((240, 220, 150)))
        c.drawPath(poly((-12, -2), (16, -5), (19, 1), (-9, 5)), fill((150, 78, 46)))
    c.restore()


def chair(c, x, y, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    wood = (112, 72, 44)
    for dx in (-34, 26):
        c.drawRect(rect(dx, -150, 9, 150), fill(wood))
    for dy in (-146, -120, -94):
        c.drawRect(rect(-34, dy, 69, 13), fill((144, 96, 60)))
    c.drawRect(rect(-40, -62, 80, 12), fill((156, 104, 64)))
    c.restore()


# ------------------------------------------------------------------ the shots: (canvas, u: 0 to 1 through it, t: seconds into it)
def s_button(c, u, t):
    b = 0.5 + 0.5 * math.sin(t * 9)
    with cam(c, 260, lerp(300, 330, ease(u)), lerp(1.0, 1.28, u), 1.2, t):
        button_wall(c, 0, b)
        y = 334 + 150 * (1 - ease(t / 0.5)) + 14 * math.sin(t * 7) + 40
        poke(c, 268 + 3 * math.sin(t * 31), y, 1.0, -0.4)
        corners(c, 0.8, (260, 330), 360)


def s_shed(c, u, t):
    b = 0.5 + 0.5 * math.sin(t * 9)
    with cam(c, lerp(300, 350, ease(u)), 330, lerp(1.0, 1.5, ease(u))):
        put(c, garden(True), 0, 0, 520, 760)
        for i in range(5):                                        # red light through the cracks
            x = 324 + i * 21
            c.drawRect(rect(x - 1, 282, 3, 192), fill((255, 60, 40), 0.35 + 0.6 * b))
        c.drawRect(rect(318, 276, 94, 5), fill((255, 60, 40), 0.35 + 0.6 * b))
        glow(c, 365, 380, 190, (255, 50, 36), 0.35 + 0.4 * b)
        corners(c, 0.6, (350, 330), 380)


def s_found(c, u, t):
    slide = ease((t - 0.45) / 0.45)
    with cam(c, lerp(250, 262, u), 320, lerp(1.0, 1.35, ease(u))):
        put(c, still("shed", shed_wall), 0, 0, 520, 760)
        c.drawRect(rect(226, 262, 68, 66), fill((70, 74, 78)))
        c.drawRect(rect(229, 265, 62, 60), fill((120, 124, 126)))
        dome(c, 260, 302, 19, 0, slide * (0.6 + 0.4 * math.sin(t * 10)))
        for x, rgb in TINS:
            tin(c, x, 330, rgb)
        tin(c, 236 - 26 * slide, 330, (214, 214, 206), 1.1)
        tin(c, 284 + 24 * slide, 330, (130, 74, 150), 1.1)
        b = body("leo", arms=((0.1, 0.2, 0.3), (1.9 + 0.2 * slide, 0.05, 0.3)), yaw=0.1 * math.sin(t * 2))
        x = 226
        show(c, b, x, 540, 1.0, PI - 0.35, "calm", **DIM)
        glow(c, 260, 60, 220, (255, 206, 130), 0.4)
        corners(c, 0.75, (260, 300), 380)


def s_leo_face(c, u, t):
    b = 0.5 + 0.5 * math.sin(t * 9)
    with cam(c, 260, 300, lerp(1.0, 1.12, u)):
        put(c, still("shed", shed_wall), -130, -160, 780, 1140)
        c.drawRect(rect(0, 0, 520, 760), fill((10, 6, 10), 0.35))
        show(c, body("leo", yaw=0.12, nod=-0.05, breath=math.sin(t * 5)), 260, 820, 2.9, -0.1, "grin" if u > 0.35 else "smile", light=(0.2, 0.5, 0.8), warm=(0.7 + 0.3 * b, 0.4, 0.34), cold=(0.4, 0.38, 0.46))
        corners(c, 0.7, (260, 300), 330)


def s_sign(c, u, t):
    with cam(c, 260, lerp(236, 216, u), lerp(1.12, 1.26, u)):
        button_wall(c, 0, 0.5 + 0.5 * math.sin(t * 9))
        corners(c, 0.75, (260, 220), 330)


def s_press(c, u, t):
    down = ease((t - 0.35) / 0.12) if t < 0.95 else 1 - ease((t - 0.95) / 0.3)
    hit = max(0, 1 - abs(t - 0.5) * 5)
    with cam(c, 260, 350, 1.25 + 0.12 * hit, 6 * hit, t):
        button_wall(c, down, 0.4 + 0.6 * down)
        y = lerp(410, 340, ease(t / 0.3)) + 26 * down
        poke(c, 262, y, 1.05, -0.35)
        corners(c, 0.75, (260, 330), 330)
    if t > 0.45:
        c.drawRect(rect(0, 0, W, H), fill((255, 90, 70), 0.75 * max(0, 1 - (t - 0.45) * 3)))


def s_vanish(c, u, t):
    g = ease((t - 0.35) / 0.55)
    flick = t < 0.95 and int(t * 30) % 5 < 2
    with cam(c, 260, 300, lerp(1.0, 1.1, u), 2.5 * (1 - g), t):
        put(c, still("shed", shed_wall), 0, 0, 520, 760)
        for x, rgb in TINS:
            tin(c, x, 330, rgb)
        dome(c, 260, 302, 19, 0, 0.6)
        b = body("leo", arms=((1.0, 0.35, 0.9), (1.0, 0.35, 0.9)), nod=0.25 if t < 1.0 else 0, breath=math.sin(t * 8))
        show(c, b, 260, 560, 1.75, 0, "scared", ghost=0 if (g < 0.5) != flick else 1.1, **DIM)
        if 0.3 < t < 1.1:
            for i in range(26):
                a = i * 2.4
                r = 40 + 150 * (t - 0.3) * (1 + (i % 5) / 5)
                c.drawRect(rect(260 + r * math.cos(a), 380 + 1.3 * r * math.sin(a), 5, 5), fill((130, 220, 255), 1.2 - t))
        corners(c, 0.7, (260, 320), 380)


def s_jump(c, u, t):
    j = abs(math.sin(t * 4.2))
    with cam(c, 240, 330, lerp(1.12, 1.0, u)):
        put(c, garden(False), 0, 0, 520, 760)
        shadow(c, 190, 520, 40 - 14 * j)
        up = 2.7 + 0.25 * math.sin(t * 17)
        show(c, body("leo", arms=((up, 0.5, 0.1), (up, 0.5, 0.1)), legs=((0.5 * j, 1.0 * j), (0.2 * j, 1.2 * j))), 190, 518 - 74 * j, 1.35, 0.25 * math.sin(t * 3), "grin", ghost=1.35, **DAY)


def s_bank(c, u, t):
    door = ease((t - 0.55) / 0.35)
    with cam(c, 260, lerp(300, 330, u), lerp(1.0, 1.25, ease(u))):
        put(c, still("bank", bank_front), 0, 0, 520, 760)
        for k in (-1, 1):
            w = 70 * (1 - 0.75 * door)
            x = 260 + k * 70
            c.drawPath(poly((x, 262), (x - k * w, 262 + 14 * door), (x - k * w, 470 + 12 * door), (x, 470)), fill((94, 62, 40)))
            c.drawPath(poly((x - k * 8, 276), (x - k * w * 0.85, 276 + 12 * door), (x - k * w * 0.85, 360), (x - k * 8, 360)), fill((150, 186, 200)))
            c.drawRect(rect(x - k * w * 0.85 - 2, 376, 4, 34), fill(GOLD))
        a = ease(u)
        show(c, body("leo", arms=None, walk=t * 1.7), lerp(180, 256, a), lerp(590, 500, a), lerp(1.45, 0.98, a), PI - 0.35 * (1 - a), "calm", ghost=1.4, **DAY)


def s_float(c, u, t):
    with cam(c, lerp(245, 275, u), 310, 1.08):
        put(c, still("bankin", bank_inside), 0, 0, 520, 760)
        x = lerp(120, 330, u)
        y = 386 + 7 * math.sin(t * 8)
        look = lerp(-1.0, 0.35, u)
        shadow(c, 410, 512, 38)
        show(c, body("guard", yaw=look * 0.75, breath=math.sin(t * 6), arms=((0.1, 0.2, 0.3), (0.1, 0.2, 0.3))), 410, 510, 1.3, look * 0.25, "scared", **DAY)
        b = body("leo", arms=((1.3, 0.05, 0.3), (1.3, 0.05, 0.3)), walk=t * 1.6)
        show(c, b, x - 34, 520, 1.3, 1.1, "grin", ghost=0.7, **DAY)
        money_bag(c, x + 26, y, 1.15, 6 * math.sin(t * 7))
        for i in range(5):
            q = t - i * 0.25
            if q > 0:
                note(c, lerp(120, 330, i * 0.25 / 2) + 20 + 16 * math.sin(q * 5 + i), min(530, 410 + 90 * q), q * 190 + i * 40)
        shadow(c, x + 20, 520, 26)


def s_guard(c, u, t):
    with cam(c, 260, 300, 1.05):
        put(c, still("bankin", bank_inside), -420, -160, 940, 1370)
        c.drawRect(rect(0, 0, 520, 760), fill((40, 36, 30), 0.25))
        look = lerp(-0.7, 0.75, ease(u))
        show(c, body("guard", yaw=look, breath=math.sin(t * 7)), 262, 800, 2.8, look * 0.15, "scared", **DAY)
        x = lerp(80, 440, ease(u))
        money_bag(c, x, 404 + 10 * math.sin(t * 9), 1.9, 8 * math.sin(t * 6))
        for i in range(4):
            note(c, x - 60 - 40 * i, 400 + 26 * i + 60 * t, t * 200 + i * 70, 1.6)


def s_car(c, u, t):
    go = max(0, t - 1.45)
    x = 250 + 900 * go * go
    on = 1.0 if t > 0.95 else 0
    with cam(c, 262, 400, lerp(1.0, 1.12, ease(u)), 1.5 * on, t):
        put(c, still("town", town_day), 0, 0, 520, 760)
        inside = t > 0.8

        def driver(k):
            if inside:
                k.save()
                k.clipRect(rect(-60, -92, 130, 34))
                show(k, body("leo", yaw=0), 4, 60, 0.62, 0.9, "grin", ghost=1.6, **DAY)
                k.restore()
        if go:
            for i in range(9):
                c.drawCircle(130 + 24 * i - 60 * go, 556 - 6 * (i % 3), 16 + 40 * go, fill((220, 220, 220), max(0, 0.6 - go)))
        supercar(c, x, 566, 1.12, t * 3 * on + go * 40, on, driver)
        if not inside:
            q = t / 0.8
            show(c, body("leo", arms=((2.4, 0.4, 0.2), (2.4, 0.4, 0.2)), legs=((1.0 * q, 1.2 * q), (0.4 * q, 1.0 * q))),
                 lerp(150, 240, q), lerp(556, 530, q) - 70 * math.sin(q * PI), lerp(1.05, 0.8, q), 0.8, "grin", ghost=1.4, **DAY)
        if t < 1.3:
            for i, (sx, sy) in enumerate(((150, 490), (330, 500), (270, 462))):          # it sparkles
                a = max(0, math.sin(t * 8 + i * 2))
                c.drawPath(poly((sx, sy - 15 * a), (sx + 3, sy - 3), (sx + 15 * a, sy), (sx + 3, sy + 3), (sx, sy + 15 * a), (sx - 3, sy + 3), (sx - 15 * a, sy), (sx - 3, sy - 3)), fill((255, 255, 240), a))


def s_chase(c, u, t):
    with cam(c, 260, 410, 1.05, 2.0, t):
        im = still("town", town_day)
        off = (t * 900) % 520
        for k in (0, 1, -1):
            put(c, im, k * 520 - off + 40, 0, 521, 760)
        for i in range(10):
            y = 200 + i * 34
            c.drawRect(rect((i * 197 - t * 2600) % 700 - 100, y, 110, 2), fill((255, 255, 255), 0.4))
        police_side(c, lerp(20, 134, ease(u)), 536, 0.74, t * 40, t)
        supercar(c, lerp(300, 326, u) + 8 * math.sin(t * 5), 584, 0.86, t * 40, 1.0)


def s_empty(c, u, t):
    with cam(c, 260, 370, lerp(1.0, 1.2, ease(u)), 2.2, t):
        fade(c, 0, -100, 520, 420, ((80, 142, 212), 1), ((226, 226, 206), 1))
        for k in (-1, 1):                                         # houses rush by
            for i in range(5):
                z = ((i + 1 - (t * 1.6) % 1) / 5) ** 1.0
                s = 0.25 / max(0.12, z)
                x = 260 + k * 190 * s * 1.15
                put(c, P.house(9, (178, 150, 122) if i % 2 else (150, 168, 172), 60 + i % 2), x - 75 * s, 318 - 170 * s, 150 * s, 190 * s)
        tiled(c, tex((92, 140, 68), 6, 61, 0.6), 0, 316, 520, 450)
        c.drawPath(poly((238, 316), (282, 316), (620, 780), (-100, 780)), fill((76, 78, 84)))
        for i in range(7):
            z = ((i + (t * 5) % 1) / 7) ** 2
            y = 316 + 460 * z
            h = 5 + 70 * z
            c.drawPath(poly((260 - 1 - 7 * z, y), (260 + 1 + 7 * z, y), (260 + 2 + 9 * z, y + h), (260 - 2 - 9 * z, y + h)), fill((236, 230, 190)))
        on = int(t * 9) % 2
        for k in (-1, 1):                                         # police close behind
            x = 260 + k * 142
            c.drawPath(poly((x - 36, 330), (x + 36, 330), (x + 48, 372), (x - 48, 372)), fill((60, 84, 104)))
            c.drawRect(rect(x - 54, 370, 108, 44), fill((226, 228, 232)))
            c.drawRect(rect(x - 54, 390, 108, 10), fill((30, 74, 170)))
            c.drawRect(rect(x - 20, 320, 40, 10), fill((110, 160, 255) if (on > 0) == (k > 0) else (30, 50, 120)))
            if (on > 0) == (k > 0):
                glow(c, x, 322, 120, (60, 120, 255), 1)
            for q in (-1, 1):
                glow(c, x + q * 42, 384, 24, (255, 250, 220), 0.9)
        supercar_front(c, 260 + 8 * math.sin(t * 5), 484, 1.22, t)


def s_shop(c, u, t):
    lift = ease((t - 0.5) / 0.6)
    away = ease((t - 1.35) / 0.8)
    with cam(c, 260, 324, lerp(1.0, 1.06, ease(u))):
        put(c, still("shop", game_shop), 0, 0, 520, 760)
        block(c, 206, 430, 108, 100, (150, 154, 170), 12)
        glow(c, 260, 360, 150, (140, 240, 255), 0.5)
        x, y = 260 + 200 * away, 380 - 46 * lift + 5 * math.sin(t * 7) * lift
        b = body("leo", arms=((1.35 + 0.35 * lift, 0.05, 0.2), (1.35 + 0.35 * lift, 0.05, 0.2)), walk=t * 1.6 if away else None)
        gx = lerp(110, 196, ease(t / 0.5)) + 200 * away
        show(c, b, gx, 540, 1.3, 1.1, "grin", ghost=1.3, **DAY)
        console_box(c, x, y, 0.98, 5 * math.sin(t * 5) * lift)


def s_queue(c, u, t):
    with cam(c, 260, 330, 1.02):
        put(c, still("shop", game_shop), 0, 0, 520, 760)
        c.drawRect(rect(100, 226, 120, 34), fill((226, 60, 50)))
        text(c, "QUEUE HERE", 160, 249, 17, WHITE, centre=True)
        x = lerp(40, 500, u)
        for i, who in enumerate(("a", "guard", "b", "c")):
            if who == "guard":
                continue
            px = (90, 0, 215, 340)[i]
            near = max(0, 1 - abs(x - px) / 110)
            shadow(c, px, 520, 34)
            show(c, body(who, yaw=0.25 * near if x < px else 0.35 * near, nod=-0.35 * near, breath=math.sin(t * 3 + i)), px, 518, 1.12, 0.65, "scared" if near > 0.15 or x > px else "calm", **DAY)
        block(c, 420, 440, 120, 130, (170, 70, 60), 14)
        console_box(c, x, 236 + 12 * math.sin(t * 6), 0.9, 6 * math.sin(t * 4))
        show(c, body("leo", arms=((3.0, 0.1, 0.1), (3.0, 0.1, 0.1)), walk=t * 1.9), x, 548, 1.3, 1.2, "grin", ghost=0.75, **DAY)


def tv_light(t):
    return 0.7 + 0.3 * math.sin(t * 13) * math.sin(t * 7.3)


def s_night(c, u, t):
    f = tv_light(t)
    with cam(c, 260, 330, lerp(1.0, 1.25, u)):
        put(c, still("bed", bedroom), 0, 0, 520, 760)
        c.drawRect(rect(0, 0, 520, 760), fill((6, 8, 26), 0.45))
        for i, (x, y) in enumerate(((96, 470), (124, 492), (74, 500))):
            money_bag(c, x, y, 0.95, (i - 1) * 6)
        b = body("leo", arms=((1.0, 0.0, 0.5), (1.0, 0.0, 0.5)), legs=((1.45, 1.45), (1.45, 1.45)), nod=0.05 * math.sin(t * 6), bob=2 * math.sin(t * 7))
        show(c, b, 262, 552, 1.45, 0.06 * math.sin(t * 3), "grin", light=(0, 0.3, 1), warm=(0.5 * f, 0.8 * f, 1.0 * f), cold=(0.2, 0.24, 0.36), ghost=1.5)
        gamepad(c, 262 + 3 * math.sin(t * 9), 404 + 4 * math.sin(t * 11), 1.05, 7 * math.sin(t * 8))
        glow(c, 260, 560, 330, (70, 150, 255), 0.42 * f)
        c.drawRect(rect(298, 206, 104, 40), fill((16, 16, 20)))
        text(c, "4:12 AM" if u < 0.55 else "6:58 AM", 350, 234, 23, (255, 90, 70), centre=True)
        corners(c, 0.75, (260, 360), 380)


def s_mum(c, u, t):
    with cam(c, 270, 330, lerp(1.0, 1.14, u)):
        put(c, still("kitchen", kitchen), 0, 0, 520, 760)
        open_ = (t * 3.2) % 1 < 0.6
        show(c, body("mum", arms=((0.1, 0.25, 0.4), (2.0, 0.15, 0.9)), yaw=-0.2 + 0.1 * math.sin(t * 3), breath=1.5 * math.sin(t * 7)), 260, 530, 1.55, -0.15, "shout" if open_ else "smile", **DAY)
        table(c)
        for i in range(2):
            c.drawOval(rect(174 + i * 160 + 5 * math.sin(t * 3 + i), 400 - (t * 26 + i * 9) % 40, 12, 26), fill((255, 255, 255), 0.22))
        glow(c, 260, 60, 260, (255, 210, 130), 0.35)


def s_again(c, u, t):
    k = max(0, 1 - abs(t - 1.35) * 5)
    down = ease((t - 1.2) / 0.12) if t < 1.7 else 1 - ease((t - 1.7) / 0.25)
    with cam(c, 260, 350, lerp(1.1, 1.25, u), 4 * k, t):
        button_wall(c, down, 0.3 + 0.5 * down)
        poke(c, 262, lerp(470, 344, ease(t / 0.7)) + 24 * down, 1.05, -0.35, ghost=1.5)
        corners(c, 0.75, (260, 330), 330)


def s_nothing(c, u, t):
    with cam(c, 260, 300, lerp(1.05, 1.14, u)):
        put(c, still("shed", shed_wall), 0, 0, 520, 760)
        for x, rgb in TINS:
            tin(c, x, 330, rgb)
        dome(c, 260, 302, 19, 0, 0.1)
        show(c, body("leo", arms=((1.0, 0.35, 0.9), (1.0, 0.35, 0.9)), nod=0.3 - 0.35 * ease((t - 0.6) / 0.3), breath=math.sin(t * 7)), 260, 560, 1.75, 0, "scared", ghost=1.5, **DIM)
        c.drawRect(rect(0, 0, 520, 760), fill((10, 16, 34), 0.3))
        corners(c, 0.8, (260, 320), 360)


def s_hundred(c, u, t):
    n = min(100, 2 + int(98 * ease(u / 0.85)))
    p = 0.5 + 0.5 * math.sin(t * 44)
    if u > 0.9:
        p = 0
    with cam(c, 260, 350, 1.25 + 0.05 * u, 3.5 * (u < 0.9), t):
        button_wall(c, p, 0.3)
        poke(c, 262, 344 + 24 * p, 1.05, -0.35, ghost=1.5)
        corners(c, 0.75, (260, 330), 330)
    text(c, "x%d" % n, 180, 180, 78, (255, 226, 110), centre=True)


def s_wipe(c, u, t):
    w = ease((t - 0.7) / 1.1)
    with cam(c, 260, lerp(240, 236, u), lerp(1.1, 1.26, ease(u))):
        button_wall(c, 0, 0.12, w)
        if t < 2.4:
            y = 238 + 16 * math.sin(t * 16) + 130 * (1 - ease(t / 0.6)) + 260 * ease((t - 1.9) / 0.4)
            poke(c, 126 + 285 * w, y, 1.05, -0.5, ghost=1.6)
        if 0.7 < t < 2.4:
            for i in range(22):
                q = (t * 1.3 + i * 0.137) % 1
                c.drawRect(rect(140 + 285 * w * ((i * 7 % 10) / 10), 270 + 130 * q + 10 * math.sin(i), 4, 4), fill((150, 130, 104), 0.8 * (1 - q)))
        corners(c, 0.8, (260, 230), 330)


def s_noway(c, u, t):
    with cam(c, 260, lerp(236, 252, ease(u)), lerp(1.26, 1.52, ease(u * 1.2)), 0.6, t):
        button_wall(c, 0, 0.05, 1)
        corners(c, 0.92, (260, 246), 250)


def s_fail(c, u, t):
    beat = max(0, math.sin(t * 2 * PI * 1.8)) ** 3
    with cam(c, 260, 300, lerp(1.0, 1.35, ease(u)), 1.0, t):
        put(c, still("shed", shed_wall), -130, -160, 780, 1140)
        c.drawRect(rect(0, 0, 520, 760), fill((6, 10, 24), 0.62))
        show(c, body("leo", breath=1.5 * math.sin(t * 9)), 260, 820, 2.9, 0, "scared", light=(0, -0.4, 0.8), warm=(0.7, 0.8, 0.95), cold=(0.34, 0.4, 0.5), ghost=1.75)
    corners(c, 0.35 + 0.35 * beat, (180, 280), 340, (140, 0, 0))


def s_scream(c, u, t):
    with cam(c, 262, 310, lerp(1.05, 1.18, u), 1.5, t):
        put(c, still("kitchen", kitchen), 0, 0, 520, 760)
        show(c, body("mum", yaw=-0.1, breath=math.sin(t * 2), arms=((0.3, 0.1, 0.8), (0.3, 0.1, 0.8))), 350, 530, 1.5, -0.25, "calm", **DAY)
        table(c, (180, 350))
        w = 2.5 + 0.5 * math.sin(t * 19)
        show(c, body("leo", arms=((w, 0.55, 0.2), (5.6 - w, 0.55, 0.2)), yaw=0.2, bob=-6 * abs(math.sin(t * 9))), 172, 545, 1.55, 0.6, "shout", ghost=1.7, **DAY)


def s_through(c, u, t):
    with cam(c, 260, 296, lerp(1.0, 1.14, ease(u))):
        put(c, still("kitchen", kitchen), -200, -170, 900, 1310)
        c.drawRect(rect(0, 0, 520, 760), fill((40, 26, 20), 0.3))
        look = 0.35 * math.sin(t * 1.7)
        show(c, body("mum", yaw=look, breath=math.sin(t * 2)), 290, 760, 2.55, 0, "sad" if u > 0.55 else "calm", **DAY)
        show(c, body("leo", breath=math.sin(t * 5), nod=0.3 * ease((u - 0.4) / 0.4)), 128, 800, 2.35, PI - 0.5, "calm", ghost=1.2, **DAY)
        corners(c, 0.5, (260, 300), 340)


def leo_poster():
    def make():
        a = speckle((206, 200, 180), 200, 270, 4, 61, 0.4, 5)
        a[139:141] *= 0.75
        a[:, 98:100] *= 0.84

        def draw(c):
            words(c, "MISSING", 100, 47, 43, (164, 70, 64))
            c.drawRect(rect(38, 58, 124, 124), fill((60, 58, 58)))
            c.save()
            c.clipRect(rect(42, 62, 116, 116))
            fade(c, 42, 62, 116, 116, ((150, 168, 176), 1), ((106, 120, 130), 1))
            show(c, body("leo"), 100, 456, 1.72, 0.12, "smile", (-0.3, -0.4, 1), (0.8, 0.78, 0.74), (0.5, 0.5, 0.5))
            c.restore()
            words(c, "LEO, AGE 12", 100, 206, 21, (60, 56, 56))
            words(c, "LAST SEEN:", 100, 229, 16, (60, 56, 56))
            words(c, "GARDEN SHED", 100, 253, 23, (164, 70, 64))
            c.drawRect(rect(0, 0, 200, 270), fill((214, 214, 200), 0.18))
            for x in (12, 188):
                c.drawCircle(x, 11, 4, fill((70, 72, 74)))
        return paint_on(a, draw)
    return keep("leo_poster", make)


def s_year(c, u, t):
    with cam(c, 260, 290, lerp(1.0, 1.12, u)):
        put(c, P.street(), -300, -300, 1040, 1520)
        c.drawRect(rect(0, 0, 520, 760), fill((34, 46, 54), 0.4))
        for y in range(-1, 5):
            put(c, P.wood(), 172, y * 190, 176, 190)
        fade(c, 172, -100, 176, 900, ((0, 0, 0), 0.1), ((0, 0, 0), 0.65), True)
        c.save()
        c.translate(260, 276)
        c.rotate(-3 + 0.8 * math.sin(t * 4))
        c.drawRect(rect(-126, -166, 266, 350), fill((0, 0, 0), 0.45))
        put(c, leo_poster(), -130, -175, 260, 351)
        c.restore()
        corners(c, 0.75, (260, 270), 360)
    for i in range(70):                                           # rain
        x = (i * 83.7 + t * 60) % 400 - 20
        y = (i * 131.3 + t * (900 + 20 * (i % 7))) % 700 - 40
        c.drawLine(x, y, x - 4, y + 24, pen((190, 210, 224), 1.3, 0.4))


def s_plate(c, u, t):
    down = ease((t - 0.35) / 0.7)
    with cam(c, 262, 330, lerp(1.0, 1.16, ease(u))):
        put(c, still("kitchen", kitchen), 0, 0, 520, 760)
        c.drawRect(rect(0, 0, 520, 760), skia.Paint(Color=col((92, 96, 150)), BlendMode=skia.BlendMode.kMultiply))
        chair(c, 160, 540, 1.35)
        lean = 1.1 - 0.25 * ease((t - 1.1) / 0.5)
        b = body("mum", arms=((lean, 0.0, 0.35), (0.3, 0.1, 0.6)), yaw=-0.5, nod=0.28, breath=math.sin(t * 2))
        show(c, b, 366, 530, 1.5, -0.85, "sad", **DIM)
        show(c, body("leo", nod=0.4, breath=math.sin(t * 2), legs=((1.45, 1.45), (1.45, 1.45)), arms=((0.8, 0.1, 0.9), (0.8, 0.1, 0.9))), 160, 556, 1.3, 0.35, "sad", ghost=1.25, **DIM)
        table(c, (366,))
        x, y = lerp(268, 176, down), lerp(396, 456, down)
        plate(c, x, y)
        glow(c, 260, 380, 240, (255, 190, 110), 0.3)
        c.drawRect(rect(256, 414, 10, 34), fill((236, 230, 214)))
        c.drawPath(poly((261, 392), (266, 404), (261, 414), (256, 404)), fill((255, 210, 100)))
        glow(c, 261, 402, 60 + 5 * math.sin(t * 17), (255, 190, 90), 0.8)
        corners(c, 0.8, (240, 360), 370)


def dark_room(c):
    tiled(c, tex((46, 48, 70), 4, 95, 0.4), 0, 0, 520, 450)
    floor(c, 446, (60, 50, 52), 96)
    c.drawRect(rect(90, 372, 340, 90), fill((44, 32, 30)))
    c.drawRect(rect(90, 366, 340, 8), fill((90, 66, 54)))
    c.drawRect(rect(120, 150, 280, 200), fill((14, 14, 18)))
    c.drawRect(rect(236, 350, 48, 18), fill((14, 14, 18)))


def screen(c, msg, t, wave=False):
    """The TV: what the game says, and the reflection of someone."""
    fade(c, 130, 160, 260, 180, ((24, 40, 90), 1), ((10, 16, 44), 1))
    for i in range(6):
        y = 164 + (i * 32 + t * 30) % 172
        c.drawRect(rect(130, y, 260, 2), fill((90, 150, 230), 0.25))
    for i, (s, size, rgb) in enumerate(msg):
        text(c, s, 260, 236 + i * 44, size, rgb, centre=True)


def s_own(c, u, t):
    move = 1.75
    up = ease((t - move - 0.2) / 0.9)
    jit = 1.0 if move < t < move + 0.3 else 0
    f = tv_light(t)
    with cam(c, 260, lerp(350, 380, ease(u)), lerp(1.0, 1.35, ease(u))):
        put(c, still("dark", dark_room), 0, 0, 520, 760)
        if t < move:
            screen(c, [("PAUSED", 38, WHITE)], t)
        else:
            screen(c, [("PLAYER 2", 34, GOLD), ("CONNECTING...", 22, WHITE)], t)
        glow(c, 260, 260, 320, (60, 110, 230), 0.4 * f)
        c.drawPath(poly((170, 476), (350, 476), (384, 520), (136, 520)), fill((74, 56, 48)))
        c.drawRect(rect(136, 520, 248, 12), fill((44, 32, 28)))
        shadow(c, 260, 500, 48 - 14 * up)
        gamepad(c, 260 + jit * 5 * math.sin(t * 90), 482 - 96 * up + 5 * math.sin(t * 5) * up, 1.05, jit * 9 * math.sin(t * 70) + 9 * up * math.sin(t * 3), 1.0 if t > move else 0.0)
        corners(c, 0.85, (260, 380), 360)


def s_hi(c, u, t):
    f = tv_light(t)
    with cam(c, 260, 300, lerp(1.22, 1.32, ease(u))):
        put(c, still("dark", dark_room), 0, 0, 520, 760)
        screen(c, [], t)
        c.save()
        c.clipRect(rect(130, 160, 260, 180))
        w = 2.75
        show(c, body("leo", arms=((0.1, 0.2, 0.3), (w, 0.35 + 0.3 * math.sin(t * 11), 0.15))), 236, 480, 1.35, 0.1, "smile", light=(0, 0, 1), warm=(0.8, 0.9, 1), cold=(0.4, 0.45, 0.6), ghost=1.7)
        c.restore()
        text(c, "PLAYER 2: LEO", 260, 328, 24, GOLD, centre=True)
        glow(c, 260, 260, 300, (60, 110, 230), 0.35 * f)
        gamepad(c, 260 + 3 * math.sin(t * 4), 410 + 5 * math.sin(t * 5), 1.15, 8 * math.sin(t * 6))
        corners(c, 0.8, (260, 320), 340)


SHOTS = [                                                         # (line, seconds after the line starts, shot)
    ("never", -1, s_button), ("never", 1.55, s_shed), ("found", 0, s_found), ("sign", -0.05, s_sign), ("sign", 1.35, s_leo_face), ("so", 0, s_press),
    ("gone", -0.1, s_vanish), ("best", 0, s_jump), ("bank", 0, s_bank), ("guard", 0, s_float), ("guard", 1.35, s_guard), ("car", 0, s_car),
    ("cops", 0, s_chase), ("cops", 1.2, s_empty), ("ps5", 0, s_shop), ("queue", 0, s_queue), ("night", 0, s_night), ("mum", 0, s_mum),
    ("again", 0, s_again), ("nothing", -0.1, s_nothing), ("hundred", 0, s_hundred), ("dust", 0, s_wipe), ("noway", 0, s_noway), ("noway", 1.45, s_fail),
    ("scream", 0, s_scream), ("hear", 0, s_through), ("year", 0, s_year), ("plate", 0, s_plate), ("own", 0, s_own), ("hi", -0.05, s_hi),
]


# ------------------------------------------------------------------ when everything happens
class Plan:
    def __init__(self, voice_dir):
        import soundfile as sf
        self.voice, self.at, self.len = {}, {}, {}
        t = START
        for sid, _, gap in SCRIPT:
            a, sr = sf.read(os.path.join(voice_dir, sid + ".wav"), dtype="float32")
            self.voice[sid] = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a).astype(np.float32)
            self.at[sid], self.len[sid] = t, len(a) / sr
            t += len(a) / sr + gap
        self.end = t
        starts = [max(0, self.at[i] + d) for i, d, _ in SHOTS]
        self.shots = list(zip(starts, starts[1:] + [self.end], [s for _, _, s in SHOTS]))

    def when(self, s):
        a, _, b = s.partition("+")
        return self.at[a] + float(b or 0)


BANNERS = [("best", 0.15, 2.1, "NEW POWER", "INVISIBLE", GREEN), ("bank", 0.1, 1.4, "MISSION 1", "ROB THE BANK", GOLD), ("guard", 1.45, 1.05, "MISSION COMPLETE", "+ £1,000,000", GREEN),
           ("car", 0.1, 1.5, "MISSION 2", "STEAL THE CAR", GOLD), ("ps5", 0.1, 1.6, "MISSION 3", "GET THE PS5", GOLD), ("night", 0.1, 1.6, "MISSION COMPLETE", "BEST DAY EVER", GREEN),
           ("again", 0.1, 2.0, "MISSION 4", "TURN BACK", GOLD), ("noway", 1.75, 1.0, "MISSION 4", "FAILED", RED)]


def hud(c, t, p):
    a = p.at
    if t < a["gone"] + 0.4:
        v = 1.0
    else:
        v = 1 - ease((t - a["gone"] - 0.4) / 0.6)
    pulse = t > a["again"] and t < a["year"] and (t * 3) % 1 < 0.5
    panel(c, 18, 66, 128, 42)
    text(c, "LEO", 27, 83, 14)
    text(c, "VISIBLE %d%%" % round(v * 100), 62, 83, 11, (255, 110, 90) if pulse else (170, 214, 240))
    c.drawRect(rect(27, 90, 110, 9), fill((90, 20, 20) if pulse else (14, 18, 26)))
    if v > 0:
        fade(c, 28, 91, 108 * v, 7, ((110, 210, 255), 1), ((24, 80, 160), 1))
    panel(c, 226, 66, 116, 42)
    if a["bank"] <= t < a["mum"]:
        cash = 1000000 * ease((t - a["guard"] - 0.6) / 1.8)
        s = "£{:,}".format(int(cash))
        f = keep("cashf", lambda: P.font(18))
        text(c, s, 333 - f.measureText(s), 85, 18, (150, 240, 160))
        if t > a["cops"]:
            s = "SUSPECTS: 0"
            text(c, s, 334 - keep("susf", lambda: P.font(12)).measureText(s), 101, 12, (240, 220, 170))
    else:
        s = "DAY 1" if t < a["mum"] else "DAY 2" if t < a["year"] else "DAY 366"
        text(c, s, 334 - keep("cashf", lambda: P.font(18)).measureText(s), 94, 18, (220, 214, 180))


def banner(c, t, p):
    for sid, d, long, top, main, rgb in BANNERS:
        q = t - p.at[sid] - d
        if 0 < q < long:
            a = min(ease(q / 0.14), ease((long - q) / 0.14))
            y, dx = {"car": 128, "guard": 120}.get(sid, 388), 60 * (1 - a) * (1 if q < long / 2 else -1)
            c.drawRect(rect(0, y, W, 66), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (W, 0)], [col((0, 0, 0), 0.2 * a), col((8, 8, 14), 0.88 * a), col((0, 0, 0), 0.2 * a)])))
            for yy in (y, y + 64):
                c.drawRect(rect(0, yy, W, 2), fill(rgb, a))
            text(c, top, 180 + dx, y + 20, 14, (222, 214, 180), a, centre=True)
            text(c, main, 180 - dx, y + 53, 32, rgb if rgb != GOLD else WHITE, a, "Liberation Serif", centre=True)


def speech(c, t, p):
    now = None
    for sid, said, _ in SCRIPT:
        if t >= p.at[sid] - 0.05:
            now = sid, SHOWN.get(sid, said)
    if not now:
        return
    sid, line = now
    rows = keep(("rows", sid), lambda: P.wrap(line, 20, 282))
    panel(c, 18, 474, 306, 36 + 24 * len(rows) if len(rows) > 1 else 50)
    n = int(len(line) * min(1, max(0, (t - p.at[sid] + 0.08) / (p.len[sid] * 0.92))))
    y = 505 if len(rows) == 1 else 502
    for row in rows:
        text(c, row[:n], 31, y, 20)
        n = max(0, n - len(row) - 1)
        y += 24


def draw(c, t, p):
    c.clear(col((0, 0, 0)))
    for a, b, f in p.shots:
        if a <= t < b or (f is p.shots[-1][2] and t >= a):
            f(c, (t - a) / (b - a), t - a)
            if f not in (s_button, s_sign, s_press, s_again, s_hundred, s_wipe, s_noway, s_year, s_own):
                hud(c, t, p)
            break
    banner(c, t, p)
    speech(c, t, p)


def small(t, p):
    s = keep("smalls", lambda: skia.Surface(W, H))
    draw(s.getCanvas(), t, p)
    return s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].copy()


def tear(b, t, p):
    a = p.at
    hits = ((a["so"] + 0.45, 0.12), (a["gone"] + 0.25, 0.6), (a["noway"] + 1.45, 0.25), (a["own"] + 1.75, 0.3), (p.end - 0.1, 0.2))
    if any(x <= t < x + d for x, d in hits):
        r = np.random.default_rng(int(t * 30))
        for _ in range(7):
            y, h = int(r.integers(0, 430)), int(r.integers(4, 36))
            b[y:y + h] = np.roll(b[y:y + h], int(r.integers(-40, 40)), 1)
    return b


def frame(i, p, before=None):
    t = i / FPS
    now = small(t, p)
    if before is None:
        before = small(max(0, t - 1 / FPS), p)
    return P.big(tear(P.old_tv(now, before, t), t, p)), now


# ------------------------------------------------------------------ sound: all made here, or from assets/sfx
def sound(p, out):
    import soundfile as sf
    n = int(p.end * SR)
    music, fx, voice = (np.zeros(n + SR * 3, np.float32) for _ in range(3))
    r = np.random.default_rng(1)
    a = p.at

    def load(name):
        s, sr = sf.read(os.path.join(ROOT, "assets", "sfx", name + ".wav"), dtype="float32", always_2d=True)
        s = s.mean(1)
        return np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s).astype(np.float32)

    def add(s, at, g, to=fx):
        i = max(0, int(at * SR))
        s = s[:len(to) - i]
        to[i:i + len(s)] += g * s / (np.abs(s).max() + 1e-9)

    def secs(d):
        return np.arange(int(d * SR)) / SR

    def tone(fs, dur, decay, shape=np.sin, soft=300):
        x = secs(dur)
        return sum(shape(2 * PI * f * x) for f in fs) * np.exp(-x * decay) * np.minimum(1, x * soft)

    def square(x):
        return np.tanh(3 * np.sin(x))

    def crunchy(s, k=3):
        return np.round(np.repeat(s[::k], k)[:len(s)] * 90) / 90

    def slide(f0, f1, dur, decay=3):
        x = secs(dur)
        return np.sin(2 * PI * np.cumsum(f0 * (f1 / f0) ** (x / dur)) / SR) * np.exp(-x * decay) * np.minimum(1, x * 200)

    def hush(d, up=1.0, k=6):
        s = np.convolve(r.normal(0, 1, int(d * SR)), np.ones(k) / k, "same")
        return s * np.linspace(0, 1, len(s)) ** up

    def note_(m):
        return 440 * 2 ** ((m - 69) / 12)

    def drone(t0, t1, g, fs=(49, 73.4, 77.8, 146.8)):
        x = secs(t1 - t0)
        s = sum(np.sin(2 * PI * f * x + 2 * math.sin(i) * np.sin(2 * PI * 0.21 * x)) / (i + 1) for i, f in enumerate(fs))
        add(crunchy(s * np.minimum(1, x * 3) * np.minimum(1, (t1 - t0 - x) * 4)), t0, g, music)

    # 1. the shed: uneasy
    drone(0, a["gone"], 0.13)
    t = 0.0
    while t < a["so"] + 0.3:
        add(tone((52,), 0.25, 20), t, 0.22, music)
        add(crunchy(tone((988,), 0.12, 30)), t + 0.35, 0.03, music)
        t += 0.7
    rise = secs(a["best"] - a["gone"] - 0.5)
    add(crunchy(sum(np.sin(2 * PI * f * rise) for f in (440, 554.4, 659.3, 880)) * (rise / rise[-1]) ** 1.5), a["gone"] + 0.5, 0.07, music)
    # 2. the fun part: a bouncy tune
    beat, t0, stop = 60 / 126, a["best"], a["mum"]
    kick, snare, hat = slide(150, 45, 0.22, 14), hush(0.16, 0, 2) * np.exp(-secs(0.16) * 26), np.diff(r.normal(0, 1, 2400)) * np.exp(-np.arange(2399) / 420)
    roots, chords = (45, 41, 48, 43), ((57, 60, 64), (57, 60, 65), (55, 60, 64), (55, 59, 62))
    hook = (76, None, 74, 76, None, 72, None, 69, 72, None, 74, None, 76, 74, 72, None)
    i = 0
    while t0 + i * beat / 4 < stop - 0.1:
        at, bar, q = t0 + i * beat / 4, (i // 16) % 4, i % 16
        if q % 4 == 0:
            add(kick, at, 0.30, music)
        if q in (4, 12):
            add(snare, at, 0.15, music)
        if q % 2 == 0:
            add(hat, at, 0.05 if q % 4 else 0.03, music)
        if q in (0, 3, 6, 8, 11, 14):
            add(crunchy(tone((note_(roots[bar] - 12 + (12 if q in (6, 14) else 0)),), 0.2, 9, square)), at, 0.15, music)
        if q in (2, 6, 10, 13):
            add(crunchy(tone([note_(m) for m in chords[bar]], 0.14, 14, square)), at, 0.055, music)
        if i >= 32 and hook[q]:
            add(crunchy(tone((note_(hook[q]),), 0.22, 10, square)), at, 0.045, music)
        i += 1
    # 3. it goes wrong
    drone(a["mum"] + 0.9, a["nothing"] - 0.1, 0.09)
    drone(a["hundred"], a["noway"], 0.13, (55, 58.3, 82.4, 110))
    add(hush(a["noway"] - a["dust"], 3), a["dust"], 0.09)
    add(slide(70, 32, 2.4, 1.4), a["noway"] - 0.02, 0.55)
    add(crunchy(tone((233.1, 246.9, 349.2, 370), 2.4, 1.6)), a["noway"], 0.13)
    t = a["noway"] + 1.45
    while t < a["scream"]:
        add(tone((50,), 0.22, 20), t, 0.34)
        add(tone((46,), 0.22, 20), t + 0.16, 0.22)
        t += 0.55
    # 4. the sad part: slow soft notes
    x = secs(a["own"] - a["scream"])
    pad = np.zeros(len(x))
    for k, ch in enumerate(((57, 60, 64), (53, 57, 60), (50, 57, 65), (52, 56, 59))):
        c0, step = k * len(x) / SR / 4, len(x) / SR / 4
        env = np.clip((x - c0 + 0.3) / 0.5, 0, 1) * np.clip((c0 + step + 0.3 - x) / 0.5, 0, 1)
        pad += env * sum(np.sin(2 * PI * note_(m) * x) + 0.4 * np.sin(2 * PI * note_(m) * 1.004 * x) for m in ch)
        for j, m in enumerate((ch[0], ch[1], ch[2], ch[1] + 12)):
            add(tone((note_(m + 12), note_(m + 24) * 1.001), 1.4, 3.2), a["scream"] + c0 + j * step / 4, 0.075, music)
    add(pad, a["scream"], 0.10, music)
    drone(a["own"], p.end, 0.10)

    # sounds
    add(load("cloth_1"), 0.05, 0.18)
    add(load("metal_1"), a["found"] + 0.45, 0.16)
    add(load("metal_3"), a["found"] + 0.62, 0.13)

    def press(at, g=0.5):
        add(load("ui_toggle_1"), at, g)
        add(load("metal_heavy_1"), at, g * 0.4)
    press(a["so"] + 0.4)
    add(slide(60, 35, 0.8, 5), a["so"] + 0.42, 0.45)
    add(crunchy(slide(300, 2400, 0.9, 2) * (0.6 + 0.4 * np.sin(2 * PI * 23 * secs(0.9)))), a["gone"] + 0.2, 0.13)
    for k in range(6):
        add(tone((1200 + 260 * k,), 0.4, 9), a["gone"] + 0.45 + k * 0.05, 0.06)
    for k in range(3):
        add(load("step_grass_%d" % k), a["best"] + 0.72 * (k + 1), 0.2)
    for sid, d, long, top, main, rgb in BANNERS:                  # the game's own jingles, made up here
        seq = (659.3, 880, 1318.5) if rgb == GREEN else (392, 523.3) if rgb == GOLD else (311.1, 233.1, 155.6)
        for k, f in enumerate(seq):
            add(crunchy(tone((f, f * 2.01), 0.5, 7)), a[sid] + d + k * 0.09, 0.09)
        add(load("whoosh_1"), a[sid] + d - 0.05, 0.10)
    add(load("door_open_0"), a["bank"] + 0.5, 0.3)
    for k in range(4):
        add(load("step_tile_%d" % k), a["guard"] + 0.1 + k * 0.31, 0.12)
    for k in range(10):
        add(tone((2100 + 90 * (k % 3), 3170), 0.12, 32), a["guard"] + 0.6 + k * 0.14, 0.035)

    def engine(at, d, f0, f1, g):
        x = secs(d)
        ph = 2 * PI * np.cumsum(np.linspace(f0, f1, len(x)) * (1 + 0.02 * np.sin(2 * PI * 9 * x))) / SR
        s = np.tanh(2 * (np.sin(ph) + 0.6 * np.sin(ph / 2) + 0.5 * np.sin(2.01 * ph))) + 0.1 * r.normal(0, 1, len(x))
        add(crunchy(s * np.minimum(1, x * 12) * np.minimum(1, (d - x) * 8), 4), at, g)
    add(load("door_close_1"), a["car"] + 0.75, 0.25)
    engine(a["car"] + 0.95, 0.5, 70, 100, 0.13)
    engine(a["car"] + 1.45, a["cops"] - a["car"] - 1.45, 90, 280, 0.2)
    add(hush(0.7, 0.3, 2), a["car"] + 1.45, 0.07)
    L = a["ps5"] - a["cops"]
    engine(a["cops"], L, 190, 240, 0.09)
    x = secs(L)
    siren = np.where((x * 2.4) % 1 < 0.5, 660, 880)
    add(crunchy(np.tanh(2 * np.sin(2 * PI * np.cumsum(siren) / SR)) * np.minimum(1, (L - x) * 5)), a["cops"], 0.055)
    add(load("ui_pop_1"), a["ps5"] + 0.5, 0.3)
    for k in range(3):
        add(load("ui_question_%d" % k), a["queue"] + 0.2 + k * 0.4, 0.13)
    for k in range(12):
        add(load("ui_toggle_%d" % (k % 4)), a["night"] + 0.08 + k * 0.13, 0.07)
    add(load("plate_1"), a["mum"] + 0.3, 0.2)
    press(a["again"] + 1.22)
    add(load("ui_error_1"), a["nothing"] - 0.12, 0.25)
    d = p.len["hundred"]
    for k in range(int(d * 14)):
        add(load("ui_toggle_1"), a["hundred"] + k / 14, 0.16)
    for k in range(4):
        add(load("cloth_%d" % k), a["dust"] + 0.7 + k * 0.28, 0.3)
    add(load("amb_house"), a["scream"], 0.05)
    x = secs(a["plate"] - a["year"])
    add(np.convolve(r.normal(0, 1, len(x)), np.ones(3) / 3, "same") * np.minimum(1, x * 6) * np.minimum(1, (x[-1] - x) * 6), a["year"], 0.07)
    add(load("plate_2"), a["plate"] + 1.0, 0.28)
    at = a["own"] + 1.75
    x = secs(0.3)
    add(crunchy(np.tanh(3 * np.sin(2 * PI * 62 * x)) * (np.sin(2 * PI * 13 * x) > -0.3)), at, 0.26)
    add(slide(220, 660, 1.0, 1), at + 0.2, 0.07)
    for k, f in enumerate((523.3, 784, 1046.5)):
        add(crunchy(tone((f, f * 2.01), 0.8, 5)), a["hi"] + 0.05 + k * 0.1, 0.11)

    for sid, _, _ in SCRIPT:
        s = p.voice[sid]
        i = int(a[sid] * SR)
        voice[i:i + len(s)] += s
    env = np.abs(voice)
    k = SR // 8
    env = np.convolve(env[::48], np.ones(k // 48) / (k // 48), "same").repeat(48)[:len(voice)]
    env = np.pad(env, (0, len(voice) - len(env)))
    duck = 1 - 0.5 * np.clip(env / (0.25 * env.max()), 0, 1)     # the music steps back while he talks
    m = (music * 0.8 + fx * 0.85) * duck + voice / np.abs(voice).max() * 0.85
    m = m[:n]
    m[-SR // 12:] *= np.linspace(1, 0, SR // 12)
    sf.write(out, m / max(1, np.abs(m).max() * 1.05), SR)


# ------------------------------------------------------------------ making the video
def part(job):
    k, first, last, voice_dir, path = job
    p = Plan(voice_dir)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-threads", "1",
                           "-crf", "20", "-preset", "fast", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    before = None
    for i in range(first, last):
        f, before = frame(i, p, before)
        ff.stdin.write(f.tobytes())
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("ffmpeg failed on part %d" % k)
    return path


def thumbnail(out):
    s = skia.Surface(W, H)
    c = s.getCanvas()
    with cam(c, 260, 330, 1.12):
        put(c, still("shed", shed_wall), -130, -160, 780, 1140)
        c.drawRect(rect(0, 0, 520, 760), fill((10, 6, 14), 0.4))
        glow(c, 260, 330, 330, (90, 190, 255), 0.55)
        b = body("leo", arms=((1.25, 0.3, 0.5), (1.25, 0.3, 0.5)))
        lit = dict(light=(0, 0.4, 0.8), warm=(0.9, 0.62, 0.5), cold=(0.4, 0.44, 0.54))
        for k in (0, 1):                                          # one half of him is already gone
            c.save()
            c.clipRect(rect(-100, -200, 360, 1000) if k == 0 else rect(260, -200, 500, 1000))
            show(c, b, 260, 760, 2.35, 0, "scared", ghost=2.0 * k, **lit)
            c.restore()
        for i in range(60):
            a = (i * 37) % 100 / 100
            c.drawRect(rect(258 + 110 * a * a, 230 + (i * 53) % 290, 7 - 4 * a, 7 - 4 * a), fill((150, 225, 255), 1 - 0.6 * a))
        dome(c, 260, 500, 52, 0, 0.8)
    fade(c, 0, 0, W, 210, ((0, 0, 0), 0.8), ((0, 0, 0), 0))
    small_ = s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].copy()
    big = skia.Surface(1080, 1920)
    k = big.getCanvas()
    k.drawImage(image(P.big(P.old_tv(small_, small_, 1))), 0, 0)
    for line, y, size, rgb in (("DON'T PRESS", 300, 146, WHITE), ("THIS BUTTON", 460, 146, (255, 84, 66))):
        f = skia.Font(skia.Typeface("Liberation Sans", skia.FontStyle.Bold()), size)
        x = 540 - f.measureText(line) / 2
        k.drawString(line, x, y, f, skia.Paint(Color=col((0, 0, 0)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=26, StrokeJoin=skia.Paint.kRound_Join))
        k.drawString(line, x, y, f, fill(rgb, 1, True))
    Image.fromarray(big.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]).save(out, quality=93)


def main():
    if sys.argv[1] == "--thumbnail":
        return thumbnail(sys.argv[2])
    if sys.argv[1] == "--stills":
        p = Plan(sys.argv[4])
        os.makedirs(sys.argv[3], exist_ok=True)
        for s in sys.argv[2].split(","):
            Image.fromarray(frame(int(p.when(s) * FPS), p)[0]).save(os.path.join(sys.argv[3], s + ".jpg"))
        return
    out, voice_dir = sys.argv[1:3]
    p = Plan(voice_dir)
    n, k = int(p.end * FPS), os.cpu_count()
    cuts = [n * i // k for i in range(k + 1)]
    jobs = [(i, cuts[i], cuts[i + 1], voice_dir, "%s.%d.mp4" % (out, i)) for i in range(k)]
    with ProcessPoolExecutor(k) as pool:
        parts = pool.map(part, jobs)
        sound(p, out + ".wav")
        parts = list(parts)
    with open(out + ".txt", "w") as f:
        f.writelines("file '%s'\n" % os.path.abspath(x) for x in parts)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-i", out + ".wav", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    for x in parts + [out + ".txt", out + ".wav"]:
        os.remove(x)
    print("%.1f s -> %s" % (p.end, out))


if __name__ == "__main__":
    main()
