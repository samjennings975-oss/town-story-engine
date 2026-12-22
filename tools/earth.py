"""A turning globe for any 2D Short: globe(c, x, y, r, lon, lat) draws the Earth seen from above (lon, lat).

place() says where a town lands on it. Land outlines: Natural Earth 1:110m (public domain), kept in assets/earth/land.json.
"""
import json
import math
import os

import numpy as np
import skia

from pendulum_video import CREAM, INK, fill, mix, pen, rgb

SEA, LAND = 0x2F6FC4, 0x3DAE7C
NILE = [(30.4, 20), (31.4, 21.8), (32.9, 23.5), (32.9, 24.1), (32.55, 25.3), (32.7, 26.1), (31.9, 26.4), (31.2, 27.2), (30.75, 28.1),
        (31.1, 29.2), (31.2, 30.1)]
DELTA = [[(31.2, 30.1), (30.8, 30.7), (30.4, 31.4)], [(31.2, 30.1), (31.4, 30.8), (31.8, 31.5)]]
_rings = None


def _land():
    """Every coast as points no more than 2 degrees apart, ready to be turned."""
    global _rings
    if _rings is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "earth", "land.json")
        with open(path) as f:
            raw = json.load(f)["rings"]
        _rings = []
        for r in raw:
            out = []
            for a, b in zip(r, r[1:] + r[:1]):
                n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / 2)) if abs(b[0] - a[0]) < 180 else 1
                out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
            _rings.append(_vec(np.array(out)))
    return _rings


def _vec(ll):
    lo, la = np.radians(ll[..., 0]), np.radians(ll[..., 1])
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)


def _view(lon, lat):
    """Rows: right, up and towards us."""
    o, a = math.radians(lon), math.radians(lat)
    return np.array([[-math.sin(o), math.cos(o), 0], [-math.sin(a) * math.cos(o), -math.sin(a) * math.sin(o), math.cos(a)],
                     [math.cos(a) * math.cos(o), math.cos(a) * math.sin(o), math.sin(a)]])


def place(x, y, r, lon, lat, points):
    """[(lon, lat), ...] -> [(x, y, True if it is on our side), ...] for a globe drawn with the same numbers."""
    p = _vec(np.array(points, float)) @ _view(lon, lat).T
    return [(x + r * a, y - r * b, z > 0) for a, b, z in p]


def globe(c, x, y, r, lon, lat, a=1.0, edge=9, shade=True):
    c.drawCircle(x, y, r, fill(SEA, a))
    c.save()
    disc = skia.Path()
    disc.addCircle(x, y, r)
    c.clipPath(disc, True)
    m, p = _view(lon, lat).T, skia.Path()
    for v in _land():
        q = v @ m
        if (q[:, 2] <= 0).all():
            continue
        hid = q[:, 2] < 0                                         # points round the back slide out to the rim
        xy = q[:, :2].copy()
        xy[hid] *= 1.02 / np.maximum(np.hypot(*xy[hid].T), 1e-6)[:, None]
        p.addPoly([skia.Point(float(x + r * u), float(y - r * w)) for u, w in xy], True)
    c.drawPath(p, fill(LAND, a))
    c.drawPath(p, pen(mix(LAND, INK, 0.5), 4, a))
    if shade:
        c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((x - r * 0.35, y - r * 0.4), r * 1.5, [rgb(0xFFFFFF, 0.16 * a), rgb(INK, 0), rgb(INK, 0.5 * a)], [0, 0.45, 1])))
    c.restore()
    if edge:
        c.drawCircle(x, y, r, pen(CREAM, edge, a))
