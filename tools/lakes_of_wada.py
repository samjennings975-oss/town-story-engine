"""The Lakes of Wada. A 48 second, 1080x1920, 60 fps maths Short in the serious style: no narrator and no people.

    .venv/bin/python tools/lakes_of_wada.py out.mp4             (all the other options: see tools/short_kit.py)
    .venv/bin/python tools/lakes_of_wada.py --check             checks the canals: waters never touch, land never splits

The canals are really dug, not painted. An island has the sea around it (water 0) and two lakes in it (waters 1 and 2).
Dig n belongs to water n mod 3, which grows branching dead-end canals through the land until every bit of land is within
some distance of that water. The distance shrinks by 3^(-1/3) each dig, so three digs make everything three times finer.
A canal is a tree joined to its own water in one place, so it can't cut the land in two, and it keeps well inside the
land, so it can't touch another water. To zoom in, a small window is blown up three times and the digging goes on there.
What is left after forever is exactly the shore, the same one for all three waters.
Everything is worked out once into shorts_work/lakes_of_wada/digs (about a minute), and kept until the digging code changes.

Newton's method for z^3 = 1: the starting points that end at each of the three answers also share one border (a Julia set
is the boundary of every basin). Those regions are in many pieces, unlike the lakes, so the video says "regions".
Sources: K. Yoneyama, "Theory of continuous set of points", Tohoku Math. J. 12 (1917), who credits Takeo Wada;
https://en.wikipedia.org/wiki/Lakes_of_Wada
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
from scipy.ndimage import distance_transform_edt, gaussian_filter, label, zoom

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import piston_function as A  # noqa: E402
import short_kit as K  # noqa: E402
from piston_function import AMB, BG, H, ICE, MID, ROSE, W, WHITE, ease, lerp  # noqa: E402

F32 = np.float32
CACHE = os.path.join(K.ROOT, "shorts_work", "lakes_of_wada", "digs")
GW, GH = 1404, 2448                                               # one grid: a screen and a bit round it
FIRST, SHRINK = 215.0, 3 ** (-1 / 3)                              # the first dig's distance in pixels, and how it shrinks
DIGS, LEVELS = 9, 9                                              # digs on the island, and how many times we then zoom by 3
WET = (0x2F8FE6, 0xFFB347, 0xF0507E)


# ------------------------------------------------------------------ digging
@nb.njit(cache=True)
def _reach(src, cost, parent):
    """Cheapest way to every land pixel from the pixels in src: Dijkstra with one bucket per whole cost. cost 0 is a wall."""
    h, w = cost.shape
    n, B = h * w, 8192
    best = np.full(n, 2 ** 30, np.int64)
    head = np.full(B, -1, np.int64)
    nxt, node = np.empty(8 * n, np.int32), np.empty(8 * n, np.int32)
    used = left = 0
    for i in range(n):
        if src.flat[i]:
            best[i], parent[i] = 0, -1
            nxt[used], node[used], head[0] = head[0], i, used
            used += 1
            left += 1
    d = 0
    while left:
        b = d % B
        while head[b] >= 0:
            e = head[b]
            head[b], i = nxt[e], node[e]
            left -= 1
            if best[i] != d:
                continue
            y, x = i // w, i % w
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    Y, X = y + dy, x + dx
                    if (dy or dx) and 0 <= Y < h and 0 <= X < w and cost[Y, X]:
                        j = Y * w + X
                        q = d + max(1, int(cost[Y, X] * (1.4142 if dy and dx else 1.0)))
                        if q < best[j] and used < 8 * n:
                            best[j], parent[j] = q, i
                            nxt[used], node[used], head[q % B] = head[q % B], j, used
                            used += 1
                            left += 1
        d += 1


@nb.njit(cache=True)
def _dig(order, parent, own, other, near, eps, cap, T):
    """Canals to the pixels in order that are still further than eps from this water. near is lowered to the distance to
    the new canals (right to about 6 px), T gets how far along its canal each pixel is."""
    h, w = own.shape
    done = np.zeros(h * w, np.bool_)
    arc = np.full(h * w, -1.0, np.float32)
    e = int(eps)
    count = 0
    for i0 in order:
        if done[i0]:
            continue
        path = []
        i = i0
        while i >= 0 and arc[i] < 0:
            path.append(i)
            i = parent[i]
        start = arc[i] if i >= 0 else 0.0
        path = path[::-1]
        for k in range(len(path)):                                # stop as soon as it is near enough: the others need a way past
            if math.hypot(path[k] // w - i0 // w, path[k] % w - i0 % w) < 0.85 * eps:
                path = path[:k + 1]
                break
        m = len(path)
        if i >= 0:
            path = [i] + path
            m += 1
        s = int(max(2, cap * 1.5))
        py, px = np.empty(m), np.empty(m)
        for k in range(m):                                        # round off the steps of the grid
            r = min(s, k, m - 1 - k, int(other[path[k] // w, path[k] % w]))   # but never through another water
            sy = sx = 0.0
            for q in range(k - r, k + r + 1):
                sy += path[q] // w
                sx += path[q] % w
            py[k], px[k] = sy / (2 * r + 1), sx / (2 * r + 1)
        a = start
        count += 1
        for k in range(m):
            if k:
                a += math.hypot(py[k] - py[k - 1], px[k] - px[k - 1])
            arc[path[k]] = a
            y, x = int(py[k] + 0.5), int(px[k] + 0.5)
            r = min(cap, 0.3 * other[y, x])
            if a > 4 * cap:
                r = min(r, 0.3 * max(own[y, x], 0.0))
            r = min(r, 0.35 + 0.12 * (m - k) + 0.25 * cap)        # a pointed end
            R = int(r + 6)
            for Y in range(max(0, y - R), min(h, y + R + 1)):
                for X in range(max(0, x - R), min(w, x + R + 1)):
                    z = math.hypot(Y - py[k], X - px[k]) - r
                    if z < near[Y, X]:
                        near[Y, X] = z
                    if z < 1.5 and a < T[Y, X]:
                        T[Y, X] = a
            if k % 3 == 0 or k == m - 1:
                for Y in range(max(0, y - e), min(h, y + e + 1)):
                    half = int(math.sqrt(max(0, eps * eps - (Y - y) ** 2)))
                    for X in range(max(0, x - half), min(w, x + half + 1)):
                        done[Y * w + X] = True
    return count


def tidy(phi):
    """Keep the exact distances near the shore, and measure the far ones again."""
    wet = phi < 0
    far = np.where(wet, -distance_transform_edt(wet) + 0.5, distance_transform_edt(~wet) - 0.5) if wet.any() else phi
    k = np.clip((np.abs(np.where(wet, far, phi)) - 3) / 2, 0, 1)    # (canals thinner than a pixel are not in far)
    return (phi * (1 - k) + far * k).astype(F32)


def doors(land, own, other):
    """In a close-up, a strip of land can have this water only outside the picture. The whole land is joined up, so a canal
    can always come along the strip from there: one way in for each such strip, at the widest place on the edge."""
    out = np.zeros(land.shape, bool)
    parts, n = label(land, np.ones((3, 3)))
    has = np.zeros(n + 1, bool)
    has[np.unique(parts[own < 2.5])] = True
    rim = np.zeros(land.shape, bool)
    rim[[0, -1]] = rim[:, [0, -1]] = True
    ys, xs = np.nonzero(rim & land)
    for k in np.argsort(-other[ys, xs]):
        p = parts[ys[k], xs[k]]
        if not has[p]:
            has[p] = out[ys[k], xs[k]] = True
    return out


def dig(phi, i, eps, seed):
    """Water i digs until all land is within eps of it. phi: signed distance to each water. Returns how far along, T."""
    own, other = phi[i], np.minimum(phi[(i + 1) % 3], phi[(i + 2) % 3])
    clear = np.minimum(other, np.maximum(own, eps * 0.5))
    land = (own > 0) & (other > 1.0)
    n = gaussian_filter(np.random.default_rng(seed).normal(0, 1, own.shape).astype(F32), max(2, eps * 0.16))
    cost = np.clip(14 * np.exp(0.7 * n / n.std()) * (1 + (0.7 * eps / np.maximum(clear, 0.5)) ** 2), 4, 5000)
    cost = np.where(land | (own <= 0), cost, 0).astype(np.int32)
    parent = np.full(own.size, -2, np.int64)
    _reach((own <= 0) | doors(land, own, other), cost, parent)
    want = np.flatnonzero((land & (own > eps)).ravel() & (parent >= 0))
    want = want[np.argsort(-own.ravel()[want], kind="stable")]
    T = np.full(own.shape, 1e9, F32)
    near = own.copy()
    count = _dig(want, parent, own, other, near, eps, eps * 0.17, T)
    phi[i] = tidy(near)
    return T, count


def places(phi, reach):
    """Good places to zoom in on, best first: land with some room, and all three waters close by."""
    Y, X = np.mgrid[:GH, :GW]
    r = np.hypot(X - GW / 2, Y - GH / 2)
    bad = np.max(phi, 0) - 2 * np.minimum(np.min(phi, 0), 4) + 0.01 * r
    bad[(np.min(phi, 0) < 0.4) | (r > reach)] = 1e6
    for _ in range(4):
        y, x = np.unravel_index(np.argmin(bad), bad.shape)
        yield x, y
        bad[np.hypot(X - x, Y - y) < reach / 4] = 1e6


def closer(job):
    """A cut-out (with 4 pixels to spare all round) three times bigger, dug three more times, and how much land in the
    middle has all three waters close by: room to go on zooming."""
    cut, k = job
    big = [3 * zoom(c, 3, order=3, grid_mode=True, mode="nearest")[12:-12, 12:-12] for c in cut]
    phi = np.stack([tidy(b) for b in big])
    for n in range(3):
        dig(phi, (DIGS + n) % 3, FIRST * SHRINK ** (DIGS - 3 + n), 100 * k + n)
    Y, X = np.mgrid[:GH, :GW]
    edge = np.minimum(np.minimum(X, GW - 1 - X), np.minimum(Y, GH - 1 - Y))
    phi = np.where((np.stack(big) < -5) & (-phi > edge), big, phi).astype(F32)   # the nearest shore may be outside the cut
    mid = np.hypot(X - GW / 2, Y - GH / 2) < 105
    return int((mid & (np.min(phi, 0) > 1.5) & (np.max(phi, 0) < 16)).sum()), phi


def island():
    Y, X = np.mgrid[:GH, :GW].astype(F32)
    x, y = X - GW / 2, Y - GH / 2 - 75
    a = np.arctan2(y, x)
    r = np.hypot(x / 455, y / 600)
    edge = 1 + 0.045 * np.sin(3 * a + 1) + 0.035 * np.sin(5 * a + 2.2) + 0.02 * np.sin(9 * a) + 0.012 * np.sin(17 * a + 1)

    def pond(cx, cy, rx, ry, p):
        b = np.arctan2(y - cy, x - cx)
        return np.hypot((x - cx) / rx, (y - cy) / ry) < 1 + 0.09 * np.sin(2 * b + p) + 0.06 * np.sin(3 * b + 2 * p) + 0.03 * np.sin(7 * b)
    phi = []
    for wet in (r > edge, pond(-95, -215, 118, 92, 1), pond(105, 190, 105, 120, 3)):
        z = np.where(wet, 0.5 - distance_transform_edt(wet), distance_transform_edt(~wet) - 0.5)
        phi.append(gaussian_filter(z, 1.5).astype(F32))
    return np.stack(phi)


def key():
    code = "".join(inspect.getsource(f) for f in (_reach.py_func, _dig.py_func, doors, tidy, dig, places, closer, island, work)) + repr((GW, GH, FIRST, DIGS, LEVELS))
    return hashlib.md5(code.encode()).hexdigest()[:8]


def work():
    """Dig everything, once. Island: the waters after every dig. Then one grid for each three times closer."""
    folder = os.path.join(CACHE, key())
    if os.path.exists(os.path.join(folder, "spots.npy")):
        return folder
    os.makedirs(folder, exist_ok=True)
    phi = island()
    np.save(folder + "/start.npy", phi.astype(np.float16))
    for n in range(DIGS):
        T, count = dig(phi, n % 3, FIRST * SHRINK ** n, n)
        long = T[T < 1e8].max()
        np.save(folder + "/phi%d.npy" % n, phi[n % 3].astype(np.float16))
        np.save(folder + "/T%d.npy" % n, np.minimum(T / long, 9).astype(np.float16))
        print("dig %d: %d canals, within %.1f px" % (n + 1, count, FIRST * SHRINK ** n), flush=True)
    np.save(folder + "/level0.npy", phi.astype(np.float16))
    spots = []
    with Pool(4) as pool:
        for k in range(1, LEVELS + 1):
            at = list(places(phi, 330 if k == 1 else 105))
            tries = pool.map(closer, [(phi[:, cy - GH // 6 - 4:cy + GH // 6 + 4, cx - GW // 6 - 4:cx + GW // 6 + 4], k) for cx, cy in at], 1)
            best = max(range(len(at)), key=lambda i: tries[i][0])
            spots.append(at[best])
            phi = tries[best][1]
            np.save(folder + "/level%d.npy" % k, np.clip(phi, -3000, 3000).astype(np.float16))
            print("zoom %d: good land %s" % (k, [q[0] for q in tries]), flush=True)
    np.save(folder + "/spots.npy", np.array(spots))
    return folder


@functools.lru_cache(None)
def got(name):
    return np.load(os.path.join(work(), name + ".npy")).astype(F32)


@functools.lru_cache(None)
def aims():
    """Where the final zoom point lies in every level's grid."""
    s, p = got("spots"), [np.array([GW / 2, GH / 2])]
    for k in range(LEVELS, 0, -1):
        w, h = GW // 3, GH // 3
        p.append((p[-1] + 0.5) / 3 - 0.5 + s[k - 1] - (w // 2, h // 2))
    return p[::-1]


# ------------------------------------------------------------------ the look
COL = np.stack([A.arr(c) for c in WET]).astype(F32)
LAND = np.array([9, 12, 20], F32)


@nb.njit(fastmath=True, cache=True)
def _shade(p0, p1, p2, col, land, out, Y, X):
    r, g, b = land[0], land[1], land[2]
    for i, p in ((0, p0), (1, p1), (2, p2)):
        k = min(max(0.55 - p, 0.0), 1.0)
        if k > 0:
            d = max(-p, 0.0)
            s = 0.26 + 0.44 * math.exp(-d / 46) + 0.42 * math.exp(-d / 9)
            r, g, b = r + (col[i, 0] * s - r) * k, g + (col[i, 1] * s - g) * k, b + (col[i, 2] * s - b) * k
    out[Y, X, 0], out[Y, X, 1], out[Y, X, 2], out[Y, X, 3] = min(r, 255), min(g, 255), min(b, 255), 255


@nb.njit(fastmath=True, cache=True)
def _at(p, y, x):
    h, w = p.shape
    y, x = min(max(y, 0.0), h - 1.001), min(max(x, 0.0), w - 1.001)
    i, j = int(y), int(x)
    v, u = y - i, x - j
    return (p[i, j] * (1 - u) + p[i, j + 1] * u) * (1 - v) + (p[i + 1, j] * (1 - u) + p[i + 1, j + 1] * u) * v


@nb.njit(fastmath=True, cache=True)
def _zoomed(a, b, ax, ay, bx, by, s, grow, caps, col, land, out):
    """Level a at s times its own size, with level b's finer canals widening as grow goes 0 to 1."""
    h, w = a.shape[1:]
    q = np.empty(3)
    for Y in range(out.shape[0]):
        for X in range(out.shape[1]):
            dx, dy = (X - out.shape[1] / 2) / s, (Y - out.shape[0] / 2) / s
            for i in range(3):
                q[i] = _at(a[i], ay + dy, ax + dx) * s
            if grow > 0:
                x, y = bx + 3 * dx, by + 3 * dy
                e = max(abs(x - w / 2) / (w / 2), abs(y - h / 2) / (h / 2))
                if e < 1:
                    g = grow * min(1.0, (1 - e) / 0.14)
                    for i in range(3):
                        z = (_at(b[i], y, x) + (1 - g) * caps[i]) * s / 3
                        if z < q[i]:
                            q[i] = z
            _shade(q[0], q[1], q[2], col, land, out, Y, X)


@nb.njit(fastmath=True, cache=True)
def _growing(phi, new, T, i, tau, x0, y0, col, land, out):
    q = np.empty(3)
    for Y in range(out.shape[0]):
        for X in range(out.shape[1]):
            for j in range(3):
                q[j] = phi[j, Y + y0, X + x0]
            if T[Y + y0, X + x0] <= tau and new[Y + y0, X + x0] < q[i]:
                q[i] = new[Y + y0, X + x0]
            _shade(q[0], q[1], q[2], col, land, out, Y, X)


def near_land(z):
    """The picture 3^z times closer than the island, as an array."""
    z = min(max(z, 0), LEVELS + 0.9)
    k = min(int(z), LEVELS)
    a, p = got("level%d" % k), aims()
    b = got("level%d" % (k + 1)) if k < LEVELS else a
    grow = ease(z - k, 0.35, 0.65) if k < LEVELS else 0
    caps = np.zeros(3, F32)
    for n in range(3):
        caps[(DIGS + n) % 3] = 0.17 * FIRST * SHRINK ** (DIGS - 3 + n) + 1.2
    q = p[k + 1] if k < LEVELS else p[k]
    # the first level starts centred on the island and slides over to the zoom point
    out = np.empty((H, W, 4), np.uint8)
    s = 3 ** (z - k)
    ax, ay, bx, by = p[k][0], p[k][1], q[0], q[1]
    if z < 1.3:
        m = (1 - ease(z, 0, 1.3)) / 3 ** z                        # in level 0 pixels
        ox, oy = (GW / 2 - p[0][0]) * m * 3 ** k, (GH / 2 - p[0][1]) * m * 3 ** k
        ax, ay, bx, by = ax + ox, ay + oy, bx + 3 * ox, by + 3 * oy
    _zoomed(a, b, ax, ay, bx, by, s, grow, caps, COL, LAND, out)
    return out


@nb.njit(fastmath=True, cache=True)
def newton(cx, cy, half, deep, col, out):
    h, w = out.shape[:2]
    r3 = math.sqrt(3) / 2
    for Y in range(h):
        for X in range(w):
            x, y = cx + (X - w / 2) / (w / 2) * half, cy - (Y - h / 2) / (w / 2) * half
            n, hit, e = 0, -1, 1.0
            while n < 90:
                a, b = x * x - y * y, 2 * x * y                   # z^2
                m = 3 * (a * a + b * b) + 1e-300
                x, y = (2 * x + 3 * a / m) / 3, (2 * y - 3 * b / m) / 3   # (2z + 1/z^2) / 3
                n += 1
                for i, (u, v) in enumerate(((1.0, 0.0), (-0.5, r3), (-0.5, -r3))):
                    e = (x - u) ** 2 + (y - v) ** 2
                    if e < 1e-4:
                        hit = i
                        break
                if hit >= 0:
                    break
            s = 0.0
            if hit >= 0:
                q = n + 1 - math.log2(max(math.log(e) / math.log(1e-4), 1.0))
                s = 0.24 + 0.80 * (1 - math.exp(-max(q - 2 - deep, 0) / 9)) - 0.12 * (0.5 + 0.5 * math.cos(2 * math.pi * q))
            for c in range(3):
                out[Y, X, c] = int(min(255.0, max(0.0, col[max(hit, 0), c] * s)))
            out[Y, X, 3] = 255


@functools.lru_cache(None)
def whirl():
    """A point that Newton's method sends round in a loop for ever, so it is on the border, and how much each step
    magnifies what is round it."""
    def step(z):
        return (2 * z + z ** -2) / 3
    z = -0.5984 + 0.1293j                                         # of the loops of three, the one with most to see round it
    for _ in range(20):                                           # solve step(step(step(z))) = z
        f, d = z, 1
        for _ in range(3):
            d *= (2 - 2 * f ** -3) / 3
            f = step(f)
        z -= (f - z) / (d - 1)
    return z, abs(d) ** (1 / 3)


@functools.lru_cache(None)
def countries():
    """An ordinary map: three countries that meet at one point."""
    Y, X = np.mgrid[:H, :W].astype(F32)
    n = [gaussian_filter(np.random.default_rng(s).normal(0, 1, (H, W)).astype(F32), 38) for s in (1, 2)]
    x, y = X - MID + 36 * n[0] / n[0].std(), Y - 930 + 36 * n[1] / n[1].std()
    a = np.degrees(np.arctan2(y, x)) % 360
    who = np.where((a > 210) & (a < 330), 0, np.where((a >= 330) | (a < 90), 1, 2))
    phi = np.stack([np.where(who == i, 2.2 - distance_transform_edt(who == i), distance_transform_edt(who != i) + 1.2) for i in range(3)])
    phi = np.stack([gaussian_filter(p, 2) for p in phi]).astype(F32)
    out = np.empty((H, W, 4), np.uint8)
    _growing(phi, phi[0], np.zeros((H, W), F32), 0, 0, 0, 0, COL, LAND, out)
    seam = phi[1] - phi[2]                                        # the border straight down from the corner
    way = []
    for yy in range(int(H * 0.86), 0, -4):
        row = np.flatnonzero(np.diff(np.sign(seam[yy])))
        row = row[phi[0, yy, row] > 3] if len(row) else row
        if not len(row):
            break
        way.append((row[np.argmin(abs(row - (way[-1][0] if way else MID)))], yy))
    way = np.array(way, float)
    way = np.stack([gaussian_filter(way[:, i], 4) for i in (0, 1)], -1)
    return out, way


def wet_in(img, x, y, r):
    """Which of the three waters are really inside a circle of the picture."""
    p = img[int(y - r):int(y + r), int(x - r):int(x + r), :3].astype(F32)
    Y, X = np.mgrid[:p.shape[0], :p.shape[1]]
    p = p[np.hypot(X - r, Y - r) < r - 2]
    p = p[p.max(1) > 45]
    n = p / np.linalg.norm(p, axis=1)[:, None]
    who = np.argmax(n @ (COL / np.linalg.norm(COL, axis=1)[:, None]).T, 1)
    return np.bincount(who, minlength=3) > 6


class Film(K.Serious):
    PLAN = [("hook", 4.0), ("map", 6.6), ("island", 15.6), ("zoom", 10.6), ("newton", 6.6), ("end", 4.6)]
    SCRIPT = [(n, "", 0) for n, _ in PLAN]
    SCENES = [(n, 0, n) for n, _ in PLAN]
    START = 0.0
    CRF, RATE = 20, 14
    MASTER = "loudnorm=I=-20:TP=-2,afade=t=out:st=46.6:d=1.4"
    # when each dig starts and ends, seconds into the island scene
    DIG = [(3.4, 6.0), (6.3, 8.3), (8.5, 10.3), (10.8, 11.7), (11.7, 12.4), (12.4, 13.0), (13.0, 13.5), (13.5, 13.9), (13.9, 14.3)]

    def __init__(self):
        work()
        super().__init__()
        self.clips = {}                                           # silence, nothing to mix in

    def speak(self):
        self.tails = {n: 0 for n, _ in self.PLAN}
        return {n: np.zeros(int(d * K.V.SR), np.float32) for n, d in self.PLAN}, {n: [] for n, _ in self.PLAN}

    def sounds(self, m):
        for when in ("map-0.2", "island-0.2", "newton-0.2", "end-0.2"):
            m.whoosh(when, 0.06)
        for n, (a, b) in enumerate(self.DIG):                     # each water has its own note while it digs
            hz = (220, 277.2, 329.6)[n % 3] * (1 + n // 3)
            for k in range(max(1, round((b - a) / 0.22))):
                m.add(m.film.when("island") + a + 0.22 * k, m.tone(hz * (1, 1.5, 2)[k % 3], 0.9, 5), 0.05)
        m.riser("zoom+0.2", "zoom+9.8", 0.035)
        for k, hz in enumerate((220, 277.2, 329.6, 440)):
            m.add(m.film.when("end+0.5") + 0.08 * k, m.tone(hz, 3.0, 1.4), 0.09)

    # ------------------------------------------------------------ pieces
    def fill(self, ink, arr, bloom=0.22):
        img = skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType)
        ink.c.drawImage(img, 0, 0)
        ink.q.drawImageRect(img, skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=bloom))

    def shadow(self, ink, y0, y1, a=0.88):
        """Dark behind words, fading out at the top and bottom."""
        if a < 0.01:
            return
        e, n = 110, y1 - y0 + 220
        for c in (ink.c, ink.q):
            c.drawRect(skia.Rect.MakeLTRB(0, y0 - e, W, y1 + e), skia.Paint(Shader=skia.GradientShader.MakeLinear(
                [(0, y0 - e), (0, y1 + e)], [A.rgb(BG, 0), A.rgb(BG, a), A.rgb(BG, a), A.rgb(BG, 0)], [0, e / n, 1 - e / n, 1])))

    def say(self, ink, t, rows):
        """rows: (from, to, line 1, line 2). One pair at a time, under the top of the screen."""
        self.shadow(ink, 250, 390, 0.88 * max(ease(t, a, 0.35) * (1 - ease(t, b - 0.3, 0.3)) for a, b, _, _ in rows))
        for a, b, one, two in rows:
            k = ease(t, a, 0.35) * (1 - ease(t, b - 0.3, 0.3))
            ink.text(one, MID, 270 if two else 320, 82, WHITE, k)
            if two:
                ink.text(two, MID, 382, 82, AMB, k)

    def lens(self, ink, arr, x, y, r, a=1.0, big=True):
        """A ring with three lights under it, lit for the waters that are really inside it."""
        for q, w, k in ((ink.c, 14, 0.75), (ink.c, 6, 1), (ink.q, 10, 0.35)):
            q.drawCircle(x, y, r, A.pen(BG if w == 14 else WHITE, w, k * a))
        inside = wet_in(arr, x, y, r)
        y1 = y + r + 62
        ink.c.drawRoundRect(skia.Rect.MakeLTRB(x - 104, y1 - 34, x + 104, y1 + 34), 34, 34, A.fill(BG, 0.86 * a))
        for i in range(3):
            if inside[i]:
                ink.dot(x + 62 * (i - 1), y1, 19, WET[i], a, 0.2)
            else:
                ink.c.drawCircle(x + 62 * (i - 1), y1, 17, A.pen(0x4A5570, 4, a))

    # ------------------------------------------------------------ scenes
    def hook(self, ink, u, t):
        self.fill(ink, near_land(3.1 + 0.85 * t))
        self.say(ink, t, [(-1, 2.0, "Three lakes.", ""), (2.0, 9, "Three lakes.", "One shoreline.")])

    def map(self, ink, u, t):
        arr, way = countries()
        self.fill(ink, arr)
        self.say(ink, t, [(0.1, 3.3, "A normal border", "has two sides."), (3.4, 9, "Three countries meet", "only at a corner.")])
        s = ease(t, 0.3, 3.8) * (len(way) - 1)
        i = min(int(s), len(way) - 2)
        x, y = way[i] + (way[i + 1] - way[i]) * (s - i)
        self.lens(ink, arr, x, y, 78, ease(t, 0.2, 0.4))

    def island(self, ink, u, t):
        n = sum(t >= a for a, _ in self.DIG) - 1                  # the dig going on now
        phi = [got("start")[i] for i in range(3)]
        for m in range(max(n, 0)):
            phi[m % 3] = got("phi%d" % m)
        out = np.empty((H, W, 4), np.uint8)
        i = max(n, 0)
        a, b = self.DIG[i]
        tau = -1 if n < 0 else 1.02 * min(1, (t - a) / (b - a))
        _growing(np.stack(phi), got("phi%d" % i), got("T%d" % i), i % 3, tau, (GW - W) // 2, (GH - H) // 2, COL, LAND, out)
        self.fill(ink, out)
        self.say(ink, t, [(0.1, 3.1, "An island with two lakes.", "The sea makes three."),
                            (3.3, 6.1, "Dig canals from the sea", "until it's near all the land."),
                            (6.2, 8.3, "Then from the first lake.", ""), (8.4, 10.5, "Then from the second.", ""),
                            (10.7, 13.0, "Again, but finer. Forever.", ""), (13.1, 16.5, "The waters never touch.", "")])
        for k, (x, y) in enumerate(((960, 500), (445, 820), (645, 1225))):
            q = ease(t, 0.7 + 0.5 * k, 0.35) * (1 - ease(t, 2.9, 0.3))
            ink.text("123"[k], x, y, 92, WHITE, q)

    def zoom(self, ink, u, t):
        z = (LEVELS - 0.4) * lerp(max(0, t - 0.7) / 9.9, ease(t, 0.7, 9.9), 0.35)
        arr = near_land(z)
        self.fill(ink, arr)
        self.say(ink, t, [(0.1, 2.9, "Dig forever: no land is left.", "Only shoreline."), (3.0, 5.6, "Pick a point on it.", ""),
                            (5.7, 12, "All three lakes are there,", "however far you zoom.")])
        self.lens(ink, arr, MID, H / 2, 120, ease(t, 3.0, 0.4))
        k = ease(t, 3.0, 0.4)
        if k > 0.01:
            s = "zoom × {:,}".format(int(float("%.2g" % 3 ** z)))
            ink.c.drawRoundRect(skia.Rect.MakeLTRB(MID - 230, 1445, MID + 230, 1535), 45, 45, A.fill(BG, 0.86 * k))
            ink.text(s, MID, 1490, 58, WHITE, k)

    def newton(self, ink, u, t):
        c, grow = whirl()
        z = 7.4 * lerp(max(0, t - 0.5) / 6.1, ease(t, 0.5, 6.1), 0.4)
        half = 1.5 * math.exp(-z)
        k = ease(z, 0, 1.8)
        out = np.empty((H, W, 4), np.uint8)
        newton(c.real * k, c.imag * k, half, z / math.log(grow), COL, out)
        self.fill(ink, out)
        a = ease(t, 0.2, 0.4)
        self.shadow(ink, 250, 390, 0.88 * a)
        one = 1 - ease(t, 3.3, 0.3)
        ink.text("Newton's method does it too.", MID, 270, 76, WHITE, a * one)
        ink.tex(r"z^3=1", MID, 388, 88, AMB, 1, a * one)
        ink.text("Three answers, three regions,", MID, 270, 76, WHITE, ease(t, 3.6, 0.35))
        ink.text("one shared border.", MID, 382, 82, AMB, ease(t, 3.6, 0.35))

    def end(self, ink, u, t):
        self.fill(ink, near_land(1.6 * max(0, (t - 1.6) / 3.0) ** 2))
        self.say(ink, t, [(0.1, 9, "The Lakes of Wada", "1917")])

    def thumbnail(self, out):
        self.now, ink = 0, A.Ink()
        ink.begin()
        self.fill(ink, near_land(1.0))
        self.shadow(ink, 740, 1090, 0.9)
        ink.end()
        for s, y, col in (("3 lakes", 890, WHITE), ("1 shore", 1090, AMB)):
            f = A.serif(230)
            x = MID - f.measureText(s) / 2
            ink.c.drawString(s, x, y, f, A.pen(BG, 26, 0.8))
            ink.c.drawString(s, x, y, f, A.fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 93)


def check():
    for k in range(LEVELS + 1):
        phi = got("level%d" % k)
        wet = phi < 0
        both = (wet.sum(0) > 1).sum()
        parts, n = label(wet.sum(0) == 0, np.ones((3, 3)))
        size = np.sort(np.bincount(parts.ravel())[1:])[::-1]
        print("level %2d: overlaps %d, land %.1f%% in %d parts (largest holds %.2f%%), furthest land from each water %s px" % (
            k, both, 100 * size.sum() / parts.size, n, 100 * size[0] / size.sum(), [round(float(np.percentile(phi[i][400:-400, 250:-250][wet.sum(0)[400:-400, 250:-250] == 0], 99.9)), 1) for i in range(3)]))


if __name__ == "__main__":
    check() if "--check" in sys.argv else Film.main()
