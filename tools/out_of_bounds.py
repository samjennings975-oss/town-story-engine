"""Out of Bounds: a one-minute 2D story Short in the PS2 look. Ellie falls through a wall into the unfinished world
under her town, and something down there is a copy of her. How to run it: see tools/short_kit.py.

The words were approved by sam. People and places come from invisible_button.py and memory_card.py. New here, for other
stories: wire() (anyone as see-through lines), drawn() (any picture as lines only), part_of() (split off an arm), void()
(the empty grey world), island() (the town seen from below), unfinished(), bar() (loading bar), fist() (hand with a spoon).
No logos, sounds, button signs or designs from real games.
"""
import math
import os
import sys

import numpy as np
import skia
from PIL import Image, ImageFilter

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import invisible_button as I
import memory_card as M
import ps2_look as P
import short_kit as K
from invisible_button import DAY, GOLD, WHITE, body, cam, corners, fade, show, still, table, tex, tiled
from ps2_look import PI, col, ease, fill, glow, keep, lerp, panel, pen, poly, put, rect, shadow, text

VOID = dict(light=(-0.2, -0.8, 0.6), warm=(0.62, 0.7, 0.86), cold=(0.2, 0.23, 0.32))
UNDER = dict(light=(0.1, 0.7, 0.7), warm=(0.62, 0.78, 0.95), cold=(0.12, 0.14, 0.22))
LINE = (150, 225, 255)
SIT = ((1.45, 1.45), (1.45, 1.45))
SKIN = (206, 158, 126)

# ------------------------------------------------------------------ faces: no face at all, and eyes without colour
_face = I.face


def face(c, mood):
    """"blank" is smooth skin. "eye0" has empty eyes, "eye9" is coloured in; a "o" on the end opens the mouth, a "g" grins."""
    if mood == "blank":
        for k in (-1, 1):
            c.drawOval(rect(64 + k * 24 - 17, 52, 34, 24), fill((150, 104, 84), 0.35, True))
        c.drawOval(rect(48, 96, 32, 12), fill((150, 104, 84), 0.2, True))
        return
    if not mood.startswith("eye"):
        return _face(c, mood)
    done = int(mood[3]) / 9
    P.face_paint(c, "calm")
    for k in (-1, 1):
        x = 64 + k * 24
        c.drawOval(rect(x - 14, 51, 28, 26), fill((244, 244, 244), 1, True))
        c.drawOval(rect(x - 14, 51, 28, 26), pen((40, 30, 34), 2.5, 1, True))
        c.drawCircle(x, 64, 7.5, pen((120, 120, 130), 1.6, 1, True))
        c.save()                                                  # the colour rises from the bottom
        c.clipRect(rect(x - 12, 76 - 26 * done, 24, 30))
        c.drawCircle(x, 64, 7.5, fill((70, 96, 84), 1, True))
        c.drawCircle(x, 64, 4, fill((12, 12, 14), 1, True))
        c.restore()
    if mood[-1] in "og":
        c.drawRect(rect(46, 98, 38, 16), fill(SKIN, 1, True))
        if mood[-1] == "o":
            c.drawOval(rect(53, 98, 22, 16), fill((52, 14, 20), 1, True))
        else:
            c.drawArc(rect(38, 74, 52, 38), 20, 140, False, pen((96, 34, 36), 4.5, 1, True))


I.face = face


# ------------------------------------------------------------------ things made of lines
def wire(c, b, x, y, s, yaw=0.0, roll=0.0, rgb=LINE, a=1.0, w=1.0, tris=None):
    """Someone as lines only."""
    q, _ = I.spot(b["p"], x, y, s, yaw, roll)
    n = b["n"] @ np.array([[math.cos(yaw), 0, math.sin(yaw)], [0, 1, 0], [-math.sin(yaw), 0, math.cos(yaw)]]).T
    tri = b["tri"] if tris is None else tris
    tri = tri[n[tri].mean(1)[:, 2] > -0.1]
    path = skia.Path()
    for i, j, k in tri:
        path.moveTo(*map(float, q[i]))
        path.lineTo(*map(float, q[j]))
        path.lineTo(*map(float, q[k]))
        path.close()
    c.drawPath(path, pen(rgb, w, a, True))


def part_of(b, k):
    """The triangles of one arm (k: 0 left of the picture, 1 right), and the rest."""
    def make():
        rest, up = (0.05, 0.16, 0.3), (1.5, 0.5, 0.9)
        p, q = body(b["who"], arms=(rest, rest)), body(b["who"], arms=(up, rest) if k == 0 else (rest, up))
        moved = np.abs(p["p"] - q["p"]).max(1) > 1e-6
        side = p["tri"][:, 0]
        first, last = np.flatnonzero(moved)[[0, -1]]
        return (side >= first) & (side <= last)
    m = keep(("arm", b["who"], k), make)
    return b["tri"][m], b["tri"][~m]


def drawn(name, im, ink=LINE, back=(13, 18, 30)):
    """A picture with only its lines left."""
    def make():
        a = im().toarray(colorType=skia.kRGBA_8888_ColorType)
        g = np.asarray(Image.fromarray(a[..., :3]).convert("L").filter(ImageFilter.GaussianBlur(1.1))).astype(np.float32)
        e = np.hypot(np.gradient(g, axis=0), np.gradient(g, axis=1))
        e = np.clip((e - 5) / 13, 0, 1)[..., None]
        rgb = np.array(back) * (1 - e) + np.array(ink) * e
        return P.image(np.dstack([rgb, a[..., 3]]))
    return keep(("drawn", name), make)


def unfinished(c, name, im, edge, w=520, h=760, soft=90, cell=20, side=1):
    """Painted up to about x = edge, lines only after it, in squares."""
    put(c, im(), 0, 0, w, h)
    c.save()
    r = np.random.default_rng(8).random((h // cell + 1, w // cell + 1))
    path = skia.Path()
    for j, i in np.argwhere(side * (np.arange(w // cell + 1) * cell - edge) / soft + 0.5 > r):
        path.addRect(rect(i * cell, j * cell, cell, cell))
    c.clipPath(path)
    put(c, drawn(name, im), 0, 0, w, h)
    c.restore()


def tag(c, s, x, y, a=1.0, size=12, rgb=(255, 210, 110)):
    """A little builder's note floating in the air."""
    f = P.font(size)
    w = f.measureText(s) + 14
    c.drawRect(rect(x - w / 2, y - size - 3, w, size + 10), fill((10, 14, 24), 0.8 * a))
    c.drawRect(rect(x - w / 2, y - size - 3, w, size + 10), pen(rgb, 1.2, a))
    text(c, s, x, y + 1, size, rgb, a, centre=True, shadow=False)


def bar(c, y, pct, t, bad=False):
    """The loading bar, in screen places."""
    panel(c, 60, y, 240, 54)
    text(c, "LOADING ELLIE", 72, y + 21, 15, (220, 214, 180))
    text(c, "%d%%" % pct, 288 - P.font(20).measureText("%d%%" % pct), y + 23, 20, (255, 90, 66) if pct > 97 else WHITE)
    c.drawRect(rect(72, y + 31, 216, 13), fill((10, 14, 24)))
    c.drawRect(rect(74, y + 33, 212 * pct / 100, 9), fill((230, 60, 46) if pct > 97 else (90, 190, 255)))
    c.drawRect(rect(74 + 212 * pct / 100 - 6, y + 33, 6, 9), fill((255, 255, 255), 0.5 + 0.5 * math.sin(t * 12)))


# ------------------------------------------------------------------ places
def brick_street(c):
    put(c, still("townday", I.town_day), 0, 0, 520, 760)


def bricks(c, x, y, w, h, light=1.0):
    tiled(c, tex(tuple(int(v * light) for v in (158, 78, 60)), 5, 201, 0.5), x, y, w, h)
    for j in range(int(h / 17) + 1):
        c.drawRect(rect(x, y + j * 17, w, 2.4), fill((208, 188, 168), 0.65 * light))
        for i in range(-1, int(w / 38) + 2):
            xx = x + i * 38 + 19 * (j % 2)
            if x <= xx <= x + w - 2:
                c.drawRect(rect(xx, y + j * 17, 2.4, min(17, h - j * 17)), fill((208, 188, 168), 0.65 * light))


def void(horizon=400):
    """Black sky and a flat grey floor with builder's lines."""
    def make(c):
        c.clear(0xFF04060C)
        fade(c, 0, horizon - 120, 520, 120, ((40, 56, 84), 0), ((40, 56, 84), 0.45))
        fade(c, 0, horizon, 520, 760 - horizon, ((36, 42, 54), 1), ((104, 110, 122), 1))
        for i in range(-30, 31):
            c.drawLine(260 + i * 9, horizon, 260 + i * 95, 760, pen((160, 190, 214), 1.2, 0.35))
        for k in range(1, 26):
            y = horizon + 420 / k
            c.drawLine(0, y, 520, y, pen((160, 190, 214), 1.2, 0.4 * min(1, 9 / k)))
        fade(c, 0, horizon - 2, 520, 70, ((4, 6, 12), 1), ((4, 6, 12), 0))
    return still(("void", horizon), make)


def island():
    """The town cut out of the ground, 520 x 520; the street is at y 250."""
    def make(c):
        for i, (x, wall) in enumerate(((60, (168, 146, 122)), (170, (150, 162, 168)), (290, (176, 150, 128)), (370, (150, 150, 130)))):
            put(c, P.house(1, wall, 80 + i), x, 128 + 10 * (i % 2), 96, 112)
        for i, (x, wall) in enumerate(((18, (178, 150, 122)), (138, (150, 168, 172)), (268, (186, 164, 140)), (388, (170, 132, 118)))):
            put(c, P.house((0, 2, 1, 0)[i], wall, 90 + i), x, 128, 112, 124)
        for x in (10, 132, 254, 382, 506):
            c.drawRect(rect(x - 3, 216, 6, 36), fill((90, 66, 46)))
            for dx, dy, r in ((0, -18, 18), (-10, -4, 14), (10, -6, 14)):
                c.drawCircle(x + dx, 210 + dy, r, fill((70 + dy, 134 + dy, 66)))
        c.drawRect(rect(0, 250, 520, 8), fill((206, 202, 190)))
        c.drawRect(rect(0, 257, 520, 9), fill((72, 74, 80)))
        r = np.random.default_rng(5)
        pts = [(0, 264), (520, 264)] + [(520 - i * 26, 300 + 90 * math.sin(PI * i / 20) + r.uniform(0, 38)) for i in range(21)]
        q = poly(*pts)
        c.save()
        c.clipPath(q)
        tiled(c, tex((104, 76, 54), 5, 203, 0.7), 0, 260, 520, 200)
        fade(c, 0, 260, 520, 170, ((0, 0, 0), 0), ((4, 6, 12), 0.9))
        c.restore()
        for i in range(20):                                       # it is only a shell: lines hang out underneath
            (x0, y0), (x1, y1) = pts[2 + i], pts[3 + i]
            c.drawLine(x0, y0, x1, y1, pen(LINE, 1.6, 0.7, True))
            c.drawLine(x0, y0, x0, y0 + 14 + 26 * (i % 3), pen(LINE, 1.2, 0.4, True))
    return still("island", make, 520, 520)


def draw_island(c, x, y, s, a=1.0):
    """The middle of its street at (x, y)."""
    glow(c, x, y - 40 * s, 330 * s, (255, 206, 130), 0.45 * a)
    put(c, island(), x - 260 * s, y - 250 * s, 520 * s, 520 * s, a)


def home(c):
    """Her house, 520 x 760, standing on y 520."""
    tiled(c, tex((196, 176, 140), 4, 211, 0.35), 110, 250, 300, 270)
    for y in range(262, 520, 14):
        c.drawRect(rect(110, y, 300, 2), fill((120, 100, 76), 0.55))
    c.drawPath(poly((80, 256), (260, 126), (440, 256)), fill((150, 62, 52)))
    for i in range(1, 7):
        y = 126 + i * 19
        c.drawLine(260 - i * 26, y, 260 + i * 26, y, pen((96, 36, 32), 2.5))
    c.drawRect(rect(350, 142, 30, 70), fill((140, 76, 60)))
    c.drawRect(rect(74, 252, 372, 11), fill((236, 230, 214)))
    for x, y in ((136, 292), (324, 292), (324, 404)):
        c.drawRect(rect(x - 6, y - 6, 72, 72), fill((236, 230, 214)))
        fade(c, x, y, 60, 60, ((92, 130, 160), 1), ((190, 214, 220), 1))
        c.drawRect(rect(x + 28, y, 4, 60), fill((236, 230, 214)))
        c.drawRect(rect(x, y + 28, 60, 4), fill((236, 230, 214)))
    c.drawRect(rect(192, 372, 88, 148), fill((236, 230, 214)))
    c.drawRect(rect(200, 380, 72, 140), fill((60, 104, 140)))
    c.drawRect(rect(210, 394, 52, 44), pen((36, 70, 100), 3))
    c.drawCircle(262, 456, 4, fill(GOLD))
    c.drawRect(rect(180, 514, 112, 10), fill((170, 166, 158)))


def dead_tree(c, x, y, s, seed=1, lines=False):
    r = np.random.default_rng(seed)

    def limb(x0, y0, a, n, w):
        x1, y1 = x0 + n * math.sin(a), y0 - n * math.cos(a)
        c.drawLine(x0, y0, x1, y1, pen(LINE, 1.5, 0.9, True) if lines else pen((126, 132, 142), w, 1, True))
        if not lines:
            c.drawLine(x0 + w * 0.2, y0, x1 + w * 0.2, y1, pen((62, 68, 80), w * 0.45, 1, True))
        if n > 13 * s:
            for k in (-1, 1):
                limb(x1, y1, a + k * r.uniform(0.3, 0.75), n * r.uniform(0.62, 0.78), w * 0.62)
    limb(x, y, 0, 66 * s, 15 * s)


def grey_car(c, x, y, s, rgb=(150, 156, 166)):
    """A plain car, hovering: there are only holes where the wheels go. About 280 long, its bottom on y."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawPath(poly((-84, -62), (-52, -108), (40, -108), (82, -62)), fill([v * 0.8 for v in rgb]))
    for q in (poly((-68, -64), (-44, -100), (-8, -100), (-8, -64)), poly((0, -64), (0, -100), (36, -100), (66, -64))):
        c.drawPath(q, fill((24, 32, 46)))
    c.drawPath(poly((-138, -58), (-84, -66), (84, -66), (138, -50), (140, -8), (-138, -8)), fill(rgb))
    c.drawPath(poly((-138, -58), (-84, -66), (84, -66), (138, -50), (138, -42), (-138, -46)), fill([min(255, v * 1.25) for v in rgb]))
    c.drawRect(rect(-138, -18, 278, 11), fill([v * 0.5 for v in rgb]))
    for xx in range(-120, 130, 24):                               # nobody painted it: only the builder's squares
        c.drawLine(xx, -46, xx, -18, pen((255, 255, 255), 1, 0.3))
    c.drawLine(-138, -32, 138, -32, pen((255, 255, 255), 1, 0.3))
    c.drawLine(-4, -64, -4, -18, pen((60, 66, 78), 2))
    c.drawRect(rect(120, -46, 16, 10), fill((236, 236, 220)))
    for wx in (-82, 84):
        c.drawCircle(wx, -8, 32, fill((8, 11, 18)))
        for i in range(12):
            a = i * PI / 6
            c.drawArc(rect(wx - 27, -35, 54, 54), math.degrees(a), 16, False, pen(LINE, 1.8, 0.9, True))
    c.restore()


def tiles(c, t, gone, horizon=250, speed=3.0):
    """A floor running away from us. Tiles further than gone (1 near .. 12 far) have dropped away."""
    off = (t * speed) % 1
    for k in range(13, -1, -1):
        z0, z1 = max(0.5, k + off - 0.65), k + off + 0.35
        if z1 < 0.55:
            continue
        for i in range(-7, 7):
            j = ((i * 7 + (k - int(t * speed)) * 13) % 10) / 10
            fall = max(0, (z0 - gone - 2.0 * j) * 0.7)
            if fall > 1.6:
                continue
            q = [(260 + (i + dx) * 150 / z, horizon + 330 / z + 420 * fall ** 2 / z) for dx, z in ((0.03, z1), (0.97, z1), (0.97, z0 + 0.04), (0.03, z0 + 0.04))]
            v = max(0.15, 1 - z0 / 13) * (1 - 0.5 * min(1, fall))
            c.drawPath(poly(*q), fill([p * v for p in (112, 120, 136)]))
            c.drawPath(poly(*q), pen(LINE, 1.3, 0.55 * v, True))


def photo(c, x=212, y=128, w=80):
    """Mum and Ellie at the seaside, in a frame."""
    def make(k):
        fade(k, 0, 0, 200, 240, ((120, 176, 214), 1), ((226, 216, 170), 1))
        k.drawRect(rect(0, 120, 200, 50), fill((60, 130, 170)))
        k.drawRect(rect(0, 165, 200, 80), fill((226, 204, 146)))
        lit = dict(light=(-0.3, -0.3, 1), warm=(0.8, 0.76, 0.7), cold=(0.45, 0.44, 0.46))
        show(k, body("mum", arms=((0.2, 0.2, 0.4), (0.5, 0.5, 0.9))), 66, 356, 1.5, 0.25, "smile", **lit)
        show(k, body("ellie", arms=((0.6, 0.9, 0.6), (0.1, 0.2, 0.3))), 144, 336, 1.12, -0.2, "smile", **lit)
    h = w * 1.2
    c.drawRect(rect(x - 5, y - 3, w + 18, h + 18), fill((0, 0, 0), 0.35))
    c.drawRect(rect(x - 8, y - 8, w + 16, h + 16), fill((116, 78, 46)))
    c.drawRect(rect(x - 8, y - 8, w + 16, 3), fill((186, 140, 92)))
    put(c, still("photo", make, 200, 240), x, y, w, h)


def kitchen(c):
    I.kitchen(c)
    photo(c)


def day_kitchen(c, mum=None):
    put(c, still("daykitchen", kitchen), 0, 0, 520, 760)
    fade(c, 69, 129, 102, 112, ((120, 180, 230), 1), ((230, 236, 214), 1))
    c.drawRect(rect(118, 129, 4, 112), fill((236, 230, 212)))
    glow(c, 118, 190, 240, (255, 220, 150), 0.4)


def bare_kitchen():
    """The copy under the world: grey, no photo."""
    def make(c):
        put(c, still("kitchen", I.kitchen), 0, 0, 520, 760)
        k = [0.24, 0.4, 0.14, 0, 0]
        im = still("kitchen", I.kitchen)
        c.drawImage(im, 0, 0, P.LINEAR, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(k + k + [0.28, 0.46, 0.18, 0, 0.03] + [0, 0, 0, 1, 0])))
        c.drawRect(rect(0, 0, 520, 760), fill((10, 16, 34), 0.3))
    return still("barekitchen", make)


def under_kitchen(c, edge=300):
    unfinished(c, "barekitchen", bare_kitchen, edge)


def cereal(c, x, y):
    c.drawOval(rect(x - 34, y - 17, 68, 24), fill((236, 240, 244)))
    c.drawOval(rect(x - 29, y - 15, 58, 17), fill((250, 246, 230)))
    for i in range(7):
        c.drawCircle(x - 20 + i * 6.6, y - 8 + 4 * math.sin(i * 2.3), 3.3, fill((206, 146, 70)))
    c.drawPath(poly((x - 34, y - 5), (x + 34, y - 5), (x + 20, y + 15), (x - 20, y + 15)), fill((90, 150, 200)))


def other(c, x, y, s, mood="eye0", t=0.0, yaw=0.0, nod=0.0, stump=1.0, light=VOID, arm=1.0, **k):
    """The copy. Her arm on the right of the picture is missing; stump: how clearly its lines flicker."""
    b = body("ellie", arms=((0.95, 0.05, 0.75), (0.95, 0.05, 0.75)), nod=nod, breath=0.6 * math.sin(t * 1.5), **k)
    gone, rest = part_of(b, 1)
    show(c, {**b, "tri": rest}, x, y, s, yaw, mood, **light)
    if stump:
        wire(c, b, x, y, s, yaw, a=stump, tris=gone)


# ------------------------------------------------------------------ a fist round a spoon
def fist():
    def make():
        m = P.Mesh()
        m.loft("sleeve", [(26, 330, -14), (18, 200, -10), (8, 104, -4), (7, 98, -4)], [46, 41, 36, 30], [40, 36, 30, 24], 9)
        m.loft("skin", [(6, 106, -4), (4, 78, -4), (2, 44, -6), (0, 6, -8), (0, -22, -10)], [20, 27, 40, 43, 36], [15, 18, 19, 18, 12], 9)
        cut = [len(m.tri)]
        for i, (x, n) in enumerate(((-32, 0), (-11, 3), (10, 1), (30, -4))):
            m.loft("skin", [(x, -26 - n, 0), (x, -25 - n, 20), (x, -4, 31), (x, 18, 26), (x, 25, 12)], [8.5, 10.5, 11, 10, 7], [8, 10, 10, 9, 6], 8)
            cut.append(len(m.tri))
        m.loft("skin", [(-38, 52, 10), (-34, 34, 28), (-14, 28, 40), (4, 30, 40)], [12, 12, 10.5, 6], [12, 12, 10, 6], 8)
        b = dict(p=np.array(m.p, float), n=np.array(m.n), uv=m.uv, tri=np.array(m.tri), hands=[], who="ellie")
        lines = np.zeros(len(m.tri), bool)
        lines[cut[2]:cut[3]] = True                               # the third finger
        return b, b["tri"][lines], b["tri"][~lines]
    return keep("fist", make)


def spoon(c, x, y, s, a):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s)
    c.drawLine(-96, 0, 78, 0, pen((96, 104, 116), 11, 1, True))
    c.drawLine(-96, -2, 78, -2, pen((222, 228, 236), 6, 1, True))
    c.drawOval(rect(-158, -21, 72, 42), fill((108, 116, 128), 1, True))
    c.drawOval(rect(-155, -20, 66, 36), fill((214, 220, 228), 1, True))
    c.drawOval(rect(-146, -13, 48, 22), fill((160, 168, 180), 1, True))
    c.restore()


class Film(K.PS2):
    SCRIPT = [
        ("fell", "Ellie just fell out of the world.", 1.0),
        ("face", "And something down here has her face.", 1.7),
        ("nosky", "There was no sky. No sound.", 0.35),
        ("trees", "Just trees with no leaves, and cars with no wheels.", 0.35),
        ("house", "Then she saw her own house.", 0.9),
        ("door", "The door was drawn on, but it opened.", 0.75),
        ("inside", "Inside was her kitchen. Her chair.", 0.3),
        ("mum", "Her mum, with no face.", 1.1),
        ("other", "And at the table sat another Ellie.", 0.3),
        ("arm", "One arm was missing.", 0.25),
        ("eyes", "Her eyes weren't coloured in yet.", 0.6),
        ("supposed", "You're not supposed to see me until I'm finished.", 0.45, "ELLIE?"),
        ("what", "Finished for what?", 1.0, "ELLIE"),
        ("replace", "To replace you.", 2.0, "ELLIE?"),
        ("ran", "She ran for the wall.", 0.35),
        ("n99", "Ninety-nine percent.", 0.3),
        ("jumped", "She jumped.", 3.0),
        ("morning", "The next morning, Ellie came down for breakfast.", 0.3),
        ("smiled", "Mum smiled. Everything was normal.", 1.9),
        ("almost", "Almost.", 3.6),
    ]
    SHOWN = {"n99": "99%.", "jumped": "She jumped."}
    SCENES = [("fell", 0, "wall"), ("fell", 0.62, "fall"), ("face", -0.05, "waiting"), ("face", 2.05, "land"), ("nosky", -0.1, "empty"),
              ("trees", -0.1, "trees"), ("trees", 1.45, "cars"), ("house", -0.1, "sees_house"), ("door", -0.1, "door"),
              ("inside", -0.1, "inside"), ("inside", 1.45, "chair"), ("mum", -0.1, "mum_turns"), ("mum", 1.0, "blank"),
              ("other", -0.1, "at_table"), ("arm", -0.1, "arm"), ("eyes", -0.1, "eyes"), ("supposed", -0.1, "talks"),
              ("what", -0.1, "asks"), ("what", 1.15, "loading"), ("replace", -0.1, "replace"), ("replace", 1.75, "runs"),
              ("ran", 0.6, "to_wall"), ("n99", 0.75, "leap"), ("jumped", 1.75, "coloured"), ("jumped", 3.25, "black"),
              ("morning", -0.1, "morning"), ("smiled", -0.1, "mum_smile"), ("smiled", 1.0, "normal"), ("smiled", 2.55, "hand"),
              ("almost", 0.95, "knocks")]
    HUD = [("fell", "ELLIE", 1.0, "TOWN"), ("face", "ELLIE", 0.7, "? ? ?"), ("morning", "ELLIE", 1.0, "HOME")]
    TEARS = [("fell+0.5", 0.25), ("face+2.05", 0.15), ("replace+1.6", 0.2), ("jumped+3.2", 0.1), ("almost+0.85", 0.15), ("mum+0.95", 0.12)]
    NO_HUD = ("door", "knocks", "waiting", "blank", "eyes", "talks", "loading", "replace", "runs", "to_wall", "leap", "coloured", "black", "hand")
    MUSIC = "dark"
    QUIET = [(0, "fell+0.6"), ("nosky-0.1", "trees-0.1"), ("mum+0.95", "other-0.1"), ("jumped+0.75", 999)]
    THUMB = ("eyes", "SHE'S NOT", "FINISHED")

    # ---- falling
    def wall(self, c, u, t):
        q = t / 0.62
        with cam(c, 262, 366, lerp(1.22, 1.3, q)):
            brick_street(c)
            x, roll = lerp(248, 330, q ** 1.5), lerp(0.2, 0.85, q ** 1.4)
            shadow(c, 236, 548, 34)
            w = 1.5 + 0.8 * math.sin(t * 24)
            b = body("ellie", arms=((w, 0.9, 0.1), (0.3, 0.9, 0.4)), legs=((-0.2, 0), (0.1, 0)))
            show(c, b, x - 10, 546, 1.3, 0.15, "scared", roll=roll, **DAY)
            c.save()                                              # the bricks hide the part of her that is already through
            bricks(c, 306, 196, 300, 356)
            c.drawRect(rect(298, 184, 320, 15), fill((214, 204, 184)))
            c.drawRect(rect(298, 197, 320, 4), fill((0, 0, 0), 0.4))
            c.clipRect(rect(306, 199, 300, 350))
            wire(c, b, x - 10, 546, 1.3, 0.15, roll, a=0.95, w=1.3)
            for i in range(4):
                r = 260 * q - i * 34
                if r > 0:
                    c.drawOval(rect(306 - r * 0.7, 350 - r, r * 1.4, r * 2), pen(LINE, 3, 0.85 * (1 - q * 0.6), True))
            c.restore()

    def tumbling(self, c, x, y, s, t, light=VOID):
        a = 1.7 + 0.9 * math.sin(t * 9)
        b = body("ellie", arms=((a, 0.9, 0.2), (3.2 - a, 0.9, 0.2)), legs=((0.5 * math.sin(t * 8), 0.5), (-0.5 * math.sin(t * 8), 0.6)))
        r = 0.9 * math.sin(t * 2.1) - 0.3
        h = 105 * s                                               # turn round her middle, not her feet
        show(c, b, x - h * math.sin(r), y + h * math.cos(r), s, 0.5 * math.sin(t * 3), "scared", roll=r, **light)

    def fall(self, c, u, t):
        c.clear(0xFF03050B)
        s = 0.17 + 3.3 * math.exp(-t * 2.5)
        y = 170 + 420 * math.exp(-t * 4.2) - 230 * math.exp(-((t - 0.55) / 0.3) ** 2)
        glow(c, 180, 150, 260, (60, 90, 150), 0.25)
        draw_island(c, 180 + 6 * math.sin(t * 3), y, s)
        for i in range(34):                                       # rushing past
            x = 180 + 230 * math.sin(i * 2.4)
            yy = 640 - (i * 97.3 + t * (900 + 60 * (i % 5))) % 700
            c.drawLine(x, yy, x, yy + 34 + 5 * (i % 7), pen(LINE, 1.3, 0.4))
        self.tumbling(c, 180, lerp(330, 345, u), lerp(1.45, 1.0, ease(u)), t + 0.6)

    def waiting(self, c, u, t):
        c.clear(0xFF020308)
        glow(c, 292, 120, 90, (255, 206, 130), 0.4)
        draw_island(c, 292, 112, 0.1)
        self.tumbling(c, 288, lerp(150, 300, u), 0.3, t)
        c.drawLine(288, 40, 288, lerp(120, 260, u), pen(LINE, 1.2, 0.3))
        e = "eye0" if t < 1.45 else "eye0g"
        lit = min(1, t / 0.5)
        L = dict(light=(0.7, -0.4, 0.6), warm=tuple(v * lit for v in (0.6, 0.74, 0.95)), cold=tuple(v * lit for v in (0.1, 0.12, 0.2)))
        with cam(c, 180, 280, lerp(1.0, 1.1, u)):
            show(c, body("ellie", yaw=lerp(-0.9, 0.12, ease((t - 0.2) / 0.9)), nod=-0.05), 128, 890, 3.0, 0, e, **L)
        corners(c, 0.6, (170, 270), 330)

    def land(self, c, u, t):
        hit = 0.16
        k = max(0, 1 - (t - hit) * 2.4) if t > hit else 0
        with cam(c, 260, 400, 1.12, 9 * k, t):
            put(c, void(), 0, 0, 520, 760)
            y = lerp(200, 540, min(1, t / hit))
            shadow(c, 260, 544, 60 * min(1, t / hit))
            up = ease((t - 0.75) / 0.5)
            b = body("ellie", arms=((0.9 - 0.7 * up, 0.5, 0.3), (0.9 - 0.7 * up, 0.5, 0.3)), legs=((1.3 * (1 - up), 2.2 * (1 - up)), (1.2 * (1 - up), 2.1 * (1 - up))), nod=0.5 * (1 - up), yaw=0.4 * math.sin(t * 3) * up,
                     bob=52 * (1 - up))
            show(c, b, 260, y, 1.25, 0.25, "scared", **VOID)
            for i in range(14):
                a = i * PI / 7
                r = 180 * ease((t - hit) / 0.4)
                if t > hit and r < 178:
                    c.drawRect(rect(260 + r * math.cos(a), 540 + 0.25 * r * math.sin(a) - 14 * math.sin(PI * r / 180), 5, 5), fill((190, 200, 214)))
        if t > 0.35:
            def sign(k):
                panel(k, 26, 134, 308, 58)
                if (t * 2.8) % 1 < 0.72:
                    text(k, "AREA NOT FINISHED", 180, 172, 27, (255, 196, 80), centre=True)
            M.pop(c, t - 0.35, 163, sign)

    # ---- the unfinished town
    def empty(self, c, u, t):
        with cam(c, 260, lerp(420, 390, ease(u)), lerp(1.5, 1.0, ease(u))):
            put(c, void(), 0, 0, 520, 760)
            draw_island(c, 345, 288, 0.13, 0.9)
            shadow(c, 260, 522, 28)
            show(c, body("ellie", yaw=0.9 * math.sin(t * 2.2), nod=-0.25, breath=math.sin(t * 4)), 260, 520, 0.95, 0, "scared", **VOID)

    def trees(self, c, u, t):
        with cam(c, lerp(225, 285, u), 366, 1.08):
            put(c, void(), -20, 0, 560, 760)
            dead_tree(c, 90, 470, 0.95, 4)
            dead_tree(c, 240, 446, 0.6, 7, True)
            dead_tree(c, 440, 480, 1.1, 5)
            for x, y in ((90, 268), (440, 246)):
                tag(c, "LEAVES: TO DO", x, y)
            x = lerp(190, 285, u)
            shadow(c, x, 548, 30)
            show(c, body("ellie", walk=t * 1.3, arms=None, yaw=-0.7 * math.sin(t * 2.4)), x, 546, 1.15, 0.8, "scared", **VOID)

    def cars(self, c, u, t):
        with cam(c, lerp(245, 225, u), 400, lerp(1.0, 1.06, u)):
            put(c, void(), -20, 0, 560, 760)
            grey_car(c, 420, 452 + 3 * math.sin(t * 2 + 1), 0.6, (112, 120, 134))
            shadow(c, 272, 528, 150)
            grey_car(c, 272, 498 + 5 * math.sin(t * 2.4), 1.12)
            tag(c, "WHEELS: TO DO", 272, 352)
            x = lerp(100, 128, u)
            show(c, body("ellie", walk=t * 1.2, arms=None, nod=0.15), x, 574, 1.2, 0.9, "scared", **VOID)

    def sees_house(self, c, u, t):
        with cam(c, 236, lerp(368, 340, ease(u)), lerp(0.84, 0.94, ease(u)), 0, t):
            put(c, void(), -120, 0, 760, 760)
            c.drawRect(rect(-120, 758, 760, 120), fill((104, 110, 122)))
            glow(c, 190, 380, 260, (255, 206, 140), 0.25)
            home_im = lambda: still("home", home)  # noqa: E731
            unfinished(c, "home", home_im, 262, soft=40)
            tag(c, "PAINT: 50%", 372, 236)
            x = lerp(75, 104, ease(u * 1.5))
            shadow(c, x, 564, 32)
            show(c, body("ellie", walk=t * 1.4 if u < 0.6 else None, arms=None if u < 0.6 else ((0.1, 0.2, 0.3), (1.4, 0.4, 0.2))), x, 562, 1.15, 0.9, "scared", **VOID)

    def door(self, c, u, t):
        at = self.at("door", "it") - self.S["door"]
        o = ease((t - at + 0.05) / 1.0)
        with cam(c, 260, 320, lerp(1.02, 1.25, ease(u))):
            tiled(c, tex((132, 138, 150), 4, 221, 0.25), 0, 0, 520, 760)
            for i in range(0, 520, 52):
                c.drawLine(i, 0, i, 760, pen((255, 255, 255), 1, 0.16))
                c.drawLine(0, i * 1.5, 520, i * 1.5, pen((255, 255, 255), 1, 0.16))
            if o > 0:
                c.save()
                c.clipRect(rect(170, 130, 180, 400))
                put(c, bare_kitchen(), 60, 40, 400, 585)
                c.drawRect(rect(170, 130, 180, 400), fill((4, 6, 14), 0.55))
                c.restore()
            # the door swings on its left edge
            w, d = 180 * math.cos(o * 1.25), 46 * math.sin(o * 1.25)
            q = [(170, 130), (170 + w, 130 - d), (170 + w, 530 + d), (170, 530)]
            c.drawPath(poly(*q), fill([v * (1 - 0.35 * o) for v in (132, 138, 150)]))

            def at_(px, py):
                return 170 + w * px, lerp(130 - d * px, 530 + d * px, py)

            def scrawl(pts, k):
                jit = np.random.default_rng(k * 10 + int(t * 7)).uniform(-1.6, 1.6, (len(pts), 2))
                p = skia.Path()
                for i, (a, b) in enumerate(pts):
                    x, y = at_(a, b)
                    (p.lineTo if i else p.moveTo)(x + jit[i][0], y + jit[i][1])
                c.drawPath(p, pen((22, 26, 44), 5, 1, True))
            for k in range(2):
                e = 0.012 * k
                scrawl([(e, e), (1 - e, 0.004), (1, 1), (0.01, 1 - e), (0.004, 0)], k)
                scrawl([(0.2, 0.1), (0.8, 0.1 + e), (0.8, 0.4), (0.2 + e, 0.4), (0.2, 0.1)], 4 + k)
            scrawl([(0.86 + 0.05 * math.cos(a), 0.55 + 0.022 * math.sin(a)) for a in np.linspace(0, 6.6, 12)], 9)
            scrawl([(0.3, 0.6), (0.36, 0.72), (0.44, 0.6)], 11)
            scrawl([(0.5, 0.9), (0.62, 0.86)], 12)
            reach = ease(t / max(0.3, at))
            hx, hy = at_(0.84, 0.55)
            hand = dict(I.big_hand())
            hand["who"] = "ellie"
            if o < 0.9:
                show(c, hand, hx + 60 * (1 - reach), hy + 200 * (1 - reach), 0.95, 0, "calm", roll=-0.35, **VOID)
            if o > 0:
                glow(c, 260, 330, 240, (120, 170, 255), 0.3 * o)
            corners(c, 0.7, (260, 320), 380)

    def inside(self, c, u, t):
        with cam(c, lerp(225, 265, ease(u)), 340, 1.04):
            under_kitchen(c, 250)
            I.chair(c, 330, 530, 1.2)
            x = lerp(80, 170, ease(u))
            shadow(c, x, 560, 32)
            show(c, body("ellie", walk=t * 1.2, arms=None, yaw=0.5 * math.sin(t * 3)), x, 558, 1.25, 0.9, "scared", **VOID)
            corners(c, 0.65, (260, 340), 380)

    def chair(self, c, u, t):
        with cam(c, 270, 400, lerp(1.35, 1.6, ease(u))):
            under_kitchen(c, 250)
            shadow(c, 270, 520, 70)
            I.chair(c, 270, 520, 1.55)
            c.save()                                              # half of it is still lines
            c.clipRect(rect(272, 250, 100, 300))
            c.drawRect(rect(272, 280, 80, 240), fill((13, 18, 30)))
            for dx, dy, w, h in ((26, -150, 9, 150), (-34, -146, 69, 13), (-34, -120, 69, 13), (-34, -94, 69, 13), (-40, -62, 80, 12)):
                c.drawRect(rect(270 + dx * 1.55, 520 + dy * 1.55, w * 1.55, h * 1.55), pen(LINE, 1.8, 1, True))
            c.restore()
            text(c, "ELLIE", 268, 312, 17, (255, 236, 200), centre=True)
            corners(c, 0.7, (270, 400), 300)

    def mum_turns(self, c, u, t):
        with cam(c, 290, 330, lerp(1.0, 1.25, ease(u))):
            under_kitchen(c, 330)
            yaw = lerp(2.5, 0.35, ease((t - 0.25) / 0.85))
            shadow(c, 330, 530, 46)
            show(c, body("mum", arms=((0.7, 0.1, 0.8), (0.7, 0.1, 0.8))), 330, 528, 1.5, yaw, "blank", **VOID)
            corners(c, 0.7, (300, 320), 340)

    def blank(self, c, u, t):
        with cam(c, 260, 290, lerp(1.0, 1.28, ease(u))):
            c.save()
            c.translate(-130, -160)
            c.scale(1.5, 1.5)
            under_kitchen(c, 180)
            c.restore()
            c.drawRect(rect(-100, -100, 800, 900), fill((4, 6, 14), 0.5))
            show(c, body("mum", yaw=0.05), 260, 800, 2.75, 0, "blank", roll=0.16 * ease((t - 0.5) / 0.9) - 0.02, light=(-0.6, -0.4, 0.7), warm=(0.8, 0.84, 0.95), cold=(0.2, 0.22, 0.32))
            corners(c, 0.8, (260, 290), 320)

    def dinner(self, c, t, mood="eye0", nod=0.0, stump=0.0, yaw=0.0, mum=True):
        under_kitchen(c, 330)
        if mum:
            show(c, body("mum", breath=math.sin(t)), 374, 500, 1.35, -0.35, "blank", **VOID)
        I.chair(c, 250, 540, 1.3)
        other(c, 250, 540, 1.35, mood, t, yaw, nod, stump, legs=SIT)
        table(c, ())
        c.drawRect(rect(0, 418, 520, 90), skia.Paint(Color=col((120, 134, 176)), BlendMode=skia.BlendMode.kMultiply))

    def at_table(self, c, u, t):
        with cam(c, lerp(228, 238, u), 356, lerp(0.95, 1.06, ease(u))):
            self.dinner(c, t, nod=lerp(0.65, 0.0, ease((t - 0.7) / 0.7)))
            show(c, body("ellie", arms=((0.7, 0.3, 1.2), (0.7, 0.3, 1.2)), breath=1.2 * math.sin(t * 7)), 104, 590, 1.45, 0.95, "scared", **VOID)
            corners(c, 0.6, (240, 350), 380)

    def arm(self, c, u, t):
        flick = 0.95 if (t * 3.1) % 1 < 0.6 else 0.25
        with cam(c, lerp(258, 290, ease(u)), lerp(340, 354, ease(u)), lerp(1.75, 2.05, ease(u))):
            self.dinner(c, t, stump=flick, yaw=0.1)
            corners(c, 0.6, (285, 345), 230)

    def close(self, c, u, t, mood, z0=1.0, z1=1.15, roll=0.0, yaw=0.0, whole=False):
        with cam(c, 260, 290, lerp(z0, z1, ease(u))):
            c.save()
            c.translate(-130, -160)
            c.scale(1.5, 1.5)
            under_kitchen(c, 210)
            c.restore()
            c.drawRect(rect(-100, -100, 800, 900), fill((4, 6, 14), 0.5))
            b = body("ellie", yaw=yaw, breath=0.4 * math.sin(t * 1.5))
            gone, rest = part_of(b, 1)
            show(c, b if whole else {**b, "tri": rest}, 260, 800, 2.75, 0, mood, roll=roll, light=(-0.5, -0.4, 0.7), warm=(0.78, 0.84, 0.98), cold=(0.2, 0.23, 0.34))
            if not whole:
                wire(c, b, 260, 800, 2.75, 0, roll, a=0.5, tris=gone)
            corners(c, 0.75, (260, 290), 330)

    def eyes(self, c, u, t):
        self.close(c, u, t, "eye0", 1.05, 1.5)

    def talking(self, line, t):
        return self.S[line] < self.now < self.E[line] and (self.now * 6.5) % 1 < 0.55

    def talks(self, c, u, t):
        self.close(c, u, t, "eye0o" if self.talking("supposed", t) else "eye0", 1.0, 1.12, 0.14 * ease(t / 0.8), 0.06)

    def asks(self, c, u, t):
        with cam(c, 260, 290, lerp(1.0, 1.08, u), 1, t):
            c.save()
            c.translate(-130, -160)
            c.scale(1.5, 1.5)
            under_kitchen(c, 420)
            c.restore()
            c.drawRect(rect(-100, -100, 800, 900), fill((4, 6, 14), 0.4))
            show(c, body("ellie", breath=1.2 * math.sin(t * 7), yaw=-0.2, arms=((0.8, 0.2, 1.6), (0.8, 0.2, 1.6))), 260, 780, 2.6, 0, "scared" if self.talking("what", t) or t > 1.2 else "calm", **VOID)
            corners(c, 0.7, (260, 290), 340)

    def loading(self, c, u, t):
        with cam(c, 252, 322, 1.35):
            self.dinner(c, t, "eye0", 0.1, 0.8, mum=False)
            corners(c, 0.55, (252, 345), 300)
        M.pop(c, t, 118, lambda k: bar(k, 91, 97, t))

    def replace(self, c, u, t):
        done = self.now > self.E["replace"] + 0.05
        self.close(c, u, t, "eye0o" if self.talking("replace", t) else "eye0g" if done else "eye0", 0.96, 1.3, -0.1, -0.05)
        bar(c, 52, 98 if self.now > self.E["replace"] + 0.35 else 97, t)

    # ---- running
    def runs(self, c, u, t):
        c.clear(0xFF03050B)
        with cam(c, 260, 330, 1.0, 3, t):
            glow(c, 260, 236, 150, (90, 140, 230), 0.4)
            tiles(c, t, lerp(9, 1.2, u))
            put(c, still("home", home), 300, 170, 110, 161)
            other(c, 332, 300, 0.42, "eye0g", t, stump=0)
            x = 260 + 10 * math.sin(t * 5)
            shadow(c, x, 566, 44)
            s = math.sin(2 * PI * t * 2.6)
            show(c, body("ellie", walk=t * 2.6, arms=((-0.2 + 0.9 * s, 0.2, 1.4), (-0.2 - 0.9 * s, 0.2, 1.4)), nod=0.05), x, 566, lerp(1.35, 1.6, u), 0, "scared", **VOID)
        bar(c, 52, 98, t)

    def the_wall(self, c, x, lit=1.0):
        glow(c, x + 60, 330, 250, (255, 206, 130), 0.5 * lit)
        bricks(c, x, 130, 150, 392, 0.95)
        c.drawRect(rect(x - 8, 120, 166, 14), fill((206, 196, 178)))
        c.drawRect(rect(x, 130, 7, 392), fill((255, 226, 170), 0.7))

    def side(self, c, t, gone):
        """A strip of floor, seen from the side; it has dropped away left of gone."""
        for i in range(-1, 12):
            x = i * 52
            q = max(0, (gone - x) / 90)
            if q < 1.6:
                y = 522 + 300 * q * q
                c.drawPath(poly((x + 2, y), (x + 50, y), (x + 46, y + 26), (x + 6, y + 26)), fill((104, 112, 128)))
                c.drawPath(poly((x + 2, y), (x + 50, y), (x + 46, y + 26), (x + 6, y + 26)), pen(LINE, 1.4, 0.7, True))

    def to_wall(self, c, u, t):
        c.clear(0xFF03050B)
        x = lerp(70, 210, u)
        with cam(c, 270, 336, 1.0, 2, t):
            self.the_wall(c, lerp(430, 372, u))
            self.side(c, t, x - 90)
            s = math.sin(2 * PI * t * 2.6)
            show(c, body("ellie", walk=t * 2.6, arms=((-0.2 + 0.9 * s, 0.2, 1.4), (-0.2 - 0.9 * s, 0.2, 1.4))), x, 522, 1.3, 1.05, "scared", **VOID)
        bar(c, 52, 99 if self.now > self.S["n99"] else 98, t)

    def leap(self, c, u, t):
        c.clear(0xFF03050B)
        hit = self.S["jumped"] + 0.75 - self.S["n99"] - 0.75      # when she meets the bricks
        q = min(1, t / hit)
        after = max(0, t - hit)
        k = max(0, 1 - after * 3) if after else 0
        with cam(c, 262, 336, lerp(1.0, 1.06, q), 10 * k, t):
            self.the_wall(c, 372)
            self.side(c, t, lerp(120, 420, q))
            if q < 1:
                x, y, roll = lerp(170, 318, q ** 0.8), 522 - 74 * math.sin(PI * 0.62 * q), 0.35 * q
                b = body("ellie", arms=((1.7, 0.2, 0.1), (1.9, 0.2, 0.1)), legs=((0.7, 0.9), (-0.6, 0.5)))
                show(c, b, x, y, 1.3, 1.05, "scared", roll=roll, **VOID)
            else:                                                 # solid
                y = 452 + 10 * after + 260 * max(0, after - 0.5) ** 2
                b = body("ellie", arms=((2.4, 0.5, 0.2), (2.6, 0.5, 0.2)), legs=((0.3, 0.6), (-0.2, 0.4)), nod=-0.1)
                show(c, b, 318, y, 1.3, 0.75, "scared", roll=0.06, **VOID)
                for i in range(12):
                    a = PI * (0.6 + 0.8 * i / 11)
                    r = 30 + 260 * after
                    if after < 0.45:
                        c.drawRect(rect(366 + r * math.cos(a), 330 + r * math.sin(a), 7, 5), fill((190, 110, 90)))
        bar(c, 52, 100 if after > 0.55 else 99, t)

    def coloured(self, c, u, t):
        n = int(9 * ease((t - 0.1) / 0.75))
        self.close(c, u, t, "eye%d%s" % (n, "g" if t > 0.8 else ""), 1.0, 1.3, whole=t > 0.4)
        bar(c, 52, 100, t)

    def black(self, c, u, t):
        c.clear(0xFF000000)
        text(c, "ELLIE LOADED", 180, 292, 26, (120, 230, 150), min(1, t * 9), centre=True)

    # ---- the next morning
    def morning(self, c, u, t):
        with cam(c, 262, 340, lerp(1.0, 1.1, ease(u))):
            day_kitchen(c)
            show(c, body("mum", arms=((0.5, 0.2, 0.9), (0.6, 0.2, 1.0)), breath=math.sin(t * 3)), 372, 520, 1.45, -0.4, "smile", **DAY)
            x = lerp(20, 178, ease(t / 2.0))
            on = t < 1.9
            show(c, body("ellie", walk=t * 1.7 if on else None, arms=None if on else ((0.1, 0.2, 0.3), (0.1, 0.2, 0.3))), x, 548, 1.3, 0.8 if on else 0.3, "smile", **DAY)
            table(c, ())
            cereal(c, 190, 452)
            cereal(c, 350, 452)

    def mum_smile(self, c, u, t):
        with cam(c, 260, 300, lerp(1.0, 1.1, u)):
            put(c, still("daykitchen", kitchen), -130, -160, 780, 1140)
            glow(c, 90, 200, 300, (255, 220, 150), 0.5)
            show(c, body("mum", nod=0.08 * math.sin(t * 5)), 260, 800, 2.75, 0.1, "smile", **DAY)

    def breakfast(self, c, t, eat=True, ellie="smile", nod=0.0, yaw=0.0):
        day_kitchen(c)
        show(c, body("mum", arms=((0.95, 0.05, 0.9), (0.95, 0.05, 0.9)), legs=SIT, yaw=-0.3, breath=math.sin(t * 3)), 366, 530, 1.4, -0.2, "smile", **DAY)
        e = 0.35 * (0.5 + 0.5 * math.sin(t * 5)) if eat else 0
        show(c, body("ellie", arms=((0.95, 0.05, 0.75), (0.95 + e, 0.0, 0.9 + 1.4 * e)), legs=SIT, nod=nod, yaw=yaw), 170, 545, 1.35, 0.1, ellie, **DAY)
        table(c, ())
        cereal(c, 180, 456)
        cereal(c, 356, 456)

    def normal(self, c, u, t):
        with cam(c, 262, 350, lerp(1.0, 1.12, u)):
            self.breakfast(c, t)

    def hand(self, c, u, t):
        """The slow zoom; the third finger shows more and more."""
        b, lines, solid = fist()
        with cam(c, lerp(238, 268, ease(u)), lerp(318, 330, ease(u)), lerp(0.95, 1.75, ease(u))):
            put(c, still("daykitchen", kitchen), -260, -420, 1040, 1520)
            c.drawRect(rect(-200, -200, 1000, 1200), fill((255, 236, 200), 0.18))
            tiled(c, tex((186, 130, 84), 5, 231, 0.4), -200, 430, 960, 500)
            c.save()
            c.translate(108, 440)
            c.scale(2.3, 2.3)
            cereal(c, 0, 0)
            c.restore()
            y = 336 + 4 * math.sin(t * 2.2)
            show(c, {**b, "tri": solid}, 272, y, 1.35, 0, "calm", roll=-0.12, **DAY)
            spoon(c, 268, y - 2, 1.35, -8)
            front = solid[b["p"][solid][:, :, 2].mean(1) > 4]     # the fingers go in front of the spoon
            show(c, {**b, "tri": front}, 272, y, 1.35, 0, "calm", roll=-0.12, **DAY)
            q, _ = I.spot(b["p"][lines].reshape(-1, 3), 272, y, 1.35, 0, -0.12)
            x0, y0 = q.min(0)
            x1, y1 = q.max(0)
            c.drawOval(rect(x0 + 2, y0 + 2, x1 - x0 - 4, y1 - y0 - 4), fill((10, 16, 30), 0.88, True))
            wire(c, b, 272, y, 1.35, 0, -0.12, a=0.75 + 0.25 * math.sin(t * 9), w=1.5, tris=lines)
            glow(c, (x0 + x1) / 2, (y0 + y1) / 2, 60, LINE, 0.35 + 0.15 * math.sin(t * 9))

    KNOCKS = (0.75, 1.2, 1.65)

    def knocks(self, c, u, t):
        near = [t - k for k in self.KNOCKS if t >= k]
        hit = max(0, 1 - near[-1] * 5) if near else 0
        n = len(near)
        with cam(c, lerp(255, 250, u), lerp(340, 270, ease((t - 1.6) / 1.3)), lerp(1.05, 1.25, ease((t - 1.6) / 1.4)), 2.5 * hit, t):
            self.breakfast(c, t, eat=n == 0, ellie="smile" if n < 1 else "side" if n < 3 else "smile", yaw=lerp(0, 0.5, ease(near[0] / 0.3)) if near else 0)
            if n:                                                 # someone on the other side of the wall
                ripple = near[-1]
                c.save()
                c.clipRect(rect(180, 60, 160, 235))
                for i in range(3):
                    r = 200 * ripple - i * 22
                    if 0 < r < 170:
                        c.drawCircle(252, 178, r, pen(LINE, 2.4, max(0, 1 - ripple * 1.6), True))
                c.restore()
                c.save()
                c.translate(252, 128)
                c.rotate(6 * hit * (-1) ** n + (9 if n == 3 else 0) * ease(near[-1] / 0.2))
                c.translate(-252, -128)
                c.drawRect(rect(200, 116, 104, 126), fill((206, 178, 122)))
                photo(c)
                c.restore()
            if n == 3:                                            # two hands of lines press out of the wallpaper
                a = ease((near[-1] - 0.35) / 0.6)
                for k in (-1, 1):
                    self.palm(c, 252 + k * 66, 206, 0.62, k, a)
        if t > u and self.dur - self.now < 0.12:
            c.drawRect(rect(0, 0, 360, 640), fill((0, 0, 0)))

    def palm(self, c, x, y, s, k, a):
        c.save()
        c.translate(x, y)
        c.scale(s * k, s)
        p = pen(LINE, 2.6, a, True)
        c.drawOval(rect(-22, -18, 44, 50), p)
        for i, (dx, n) in enumerate(((-19, 34), (-7, 42), (6, 40), (18, 30))):
            c.drawRoundRect(rect(dx - 5, -18 - n, 11, n + 6), 5, 5, p)
        c.drawLine(-22, 10, -40, -10, p)
        c.drawLine(-40, -10, -33, -16, p)
        c.drawLine(-33, -16, -18, -2, p)
        c.restore()

    # ---- sounds
    def sounds(self, m):
        dark, m.music = m.music, np.zeros_like(m.music)           # the bouncy tune, only while everything is normal
        m.bed("game", [("fell+0.5", "morning-0.1"), ("smiled+2.5", 999)])
        m.music = dark + 0.8 * m.music
        super().sounds(m)
        m.sfx("fell+0.05", "ui_glitch_1", 0.25)
        m.sfx("fell+0.5", "ui_glitch_2", 0.35)
        m.add("fell+0.6", m.noise(2.0, 200, 1400), 0.2)
        m.add("fell+0.62", m.tone(700, 1.7, 0.6, (1, 0.4), -0.22), 0.05)
        m.heart("face+0.4", 0.3)
        m.scare("face+1.42", 0.12)
        m.thud("face+2.2", 0.6)
        m.sfx("face+2.2", "bodyfall_1", 0.4)
        m.sfx("face+2.42", "ui_error_2", 0.2)
        for i in range(4):
            m.sfx(self.S["trees"] + 0.35 * i, "step_concrete_%d" % i, 0.13)
            m.sfx(self.S["trees"] + 1.6 + 0.4 * i, "step_concrete_%d" % i, 0.12)
            m.sfx(self.S["inside"] + 0.35 * i, "step_tile_%d" % i, 0.13)
            m.sfx(self.S["morning"] + 0.3 * i, "step_tile_%d" % i, 0.12)
        for at in ("trees+0.3", "trees+1.7", "house+0.4"):
            m.sfx(at, "ui_pop_1", 0.1)
        for i in range(3):
            m.sfx(self.S["door"] + 0.15 + 0.3 * i, "ui_scratch_%d" % i, 0.09)
        m.sfx("door:opened", "door_open_0", 0.4)
        m.sfx("mum+0.1", "cloth_1", 0.2)
        m.scare("mum:no", 0.14)
        m.riser("arm", "eyes+0.1", 0.05)
        m.heart("eyes+1.2", 0.35)
        m.heart("eyes+2.0", 0.35)
        m.jingle("what+1.2", "new")
        m.sfx(self.E["replace"] + 0.35, "ui_error_1", 0.3)
        m.riser("replace+1.0", "jumped+0.75", 0.13)
        a, b = self.when("replace+1.75"), self.when("jumped-0.1")
        for i in range(int((b - a) / 0.19)):
            m.sfx(a + 0.19 * i, "step_concrete_%d" % (i % 5), 0.24)
            if i % 2:
                m.thud(a + 0.19 * i, 0.12, 90)
        m.sfx("n99", "ui_error_1", 0.3)
        m.whoosh("jumped-0.05", 0.25)
        m.thud("jumped+0.75", 0.75, 62)
        m.sfx("jumped+0.75", "punch_2", 0.5)
        m.jingle("jumped+1.3", "bad", 0.12)
        m.heart("jumped+1.95", 0.4)
        m.sfx("jumped+2.75", "ui_confirm_1", 0.2)
        for i, name in enumerate(("bird_0", "bird_2")):
            m.sfx(self.S["morning"] + 0.2 + 1.7 * i, name, 0.12)
        for d in (1.3, 2.0):
            m.sfx("smiled+%.1f" % d, "plate_1", 0.1)
        m.add("smiled+2.6", m.noise(2.6, 60, 240), 0.09)
        m.sfx("almost-0.9", "ui_glitch_0", 0.12)
        for i, k in enumerate(self.KNOCKS):
            m.sfx("almost+%.2f" % (0.95 + k), "wood_knock_%d" % i, 0.65)
            m.thud("almost+%.2f" % (0.95 + k), 0.3, 80)


if __name__ == "__main__":
    Film.main()
