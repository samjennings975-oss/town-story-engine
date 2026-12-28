"""Alexander's horned sphere as a real 3D shape, and a small program that draws it with light and shadow.

The shape: a ball grows two horns that nearly meet. At every gap, each tip splits into two horns that curl round and nearly meet
again, linked with the two from the other side. That leaves a new, smaller gap in each pair, and the same thing happens there.
Every step is an exact copy of the last one, S times smaller, so one mesh (the "sprout") is used everywhere.

Used by horned_sphere.py. Growing is a smooth change of the same mesh: grow(mesh, g) with g from 0 (nothing) to 1.
"""
import math

import numpy as np
from numba import njit
from scipy.spatial import cKDTree

S = 0.38                                                          # how much smaller every step is
HALF = 1.5                                                        # half the width of a gap
R0 = 0.25                                                         # how thick a tip is, next to its gap
OFF = 0.5                                                         # how far the new gaps are from the middle of the old one
SLEEVE = 0.12                                                     # how far every sprout reaches back over the tip it grows from
BALL, BALL_Y = 1.95, -3.95                                        # the ball, seen from the middle of the first gap


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def hermite(P, T, n=160):
    """A smooth flat curve through the points P with the directions T, evenly spaced."""
    P, T, out = np.array(P, float), np.array(T, float), []
    s = np.linspace(0, 1, n, endpoint=False)[:, None]
    for a, b, u, v in zip(P, P[1:], T, T[1:]):
        out.append((2 * s**3 - 3 * s**2 + 1) * a + (s**3 - 2 * s**2 + s) * u + (3 * s**2 - 2 * s**3) * b + (s**3 - s**2) * v)
    C = np.concatenate(out + [P[-1:]])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    q = np.linspace(0, L[-1], 600)
    return np.stack([np.interp(q, L, C[:, k]) for k in range(2)], -1)


class Horn:
    """One curved horn in the plane z = 0, with its radius from start to tip."""

    def __init__(self, P, T, r0, r1, power=1.0):
        self.C = np.c_[hermite(P, T), np.zeros(600)]
        self.T = unit(np.gradient(self.C, axis=0))
        self.N = np.stack([-self.T[:, 1], self.T[:, 0], 0 * self.T[:, 0]], -1)
        self.r = r0 + (r1 - r0) * np.linspace(0, 1, 600) ** power
        self.tree = cKDTree(self.C)

    def at(self, u):
        x = np.clip(np.asarray(u, float), 0, 1) * 599
        i = np.minimum(x.astype(int), 598)
        f = (x - i)[..., None]
        mix = lambda A: A[i] * (1 - f) + A[i + 1] * f
        return mix(self.C), unit(mix(self.T)), unit(mix(self.N)), mix(self.r[:, None])[..., 0]

    def nearest(self, p, end=1.0):
        """Distance to the horn's surface, and how far along it is. end: how much of the horn there is."""
        _, i = self.tree.query(p, k=4)
        i = np.minimum(i, int(end * 599))
        d = np.linalg.norm(p[:, None] - self.C[i], axis=-1) - self.r[i]
        # between samples: slide along the tangent
        j = i[np.arange(len(p)), d.argmin(1)]
        a = ((p - self.C[j]) * self.T[j]).sum(-1)
        h = np.linalg.norm(self.C[1] - self.C[0])
        u = np.clip(j / 599 + np.clip(a / h, -1, 1) / 599, 0, end)
        c, _, _, r = self.at(u)
        return np.linalg.norm(p - c, axis=-1) - r, u


SPROUT = Horn([(-HALF, 0), (-1.2, 0.6), (-0.38, 1.03), (OFF, HALF * S)], [(0.5, 0.0), (0.3, 0.8), (1.2, 0.0), (0.0, -1.0)], R0 * 0.86, R0 * S, 0.8)
ROOT = Horn([(0.9, BALL_Y + 1.0), (2.62, -1.9), (2.75, -0.62), (HALF, 0)], [(2.0, 0.9), (0.85, 1.5), (-0.35, 1.45), (-1.5, 0.0)], 0.5, R0, 0.85)


def smin(a, b, k):
    k = np.maximum(k, 1e-6)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def sprout_field(p, g=1.0):
    q = p * [1, 1, 1]
    up, _ = SPROUT.nearest(q, g)
    dn, _ = SPROUT.nearest(q * [1, -1, 1], g)
    k = 0.30 * smooth(g / 0.35) * smooth((p[:, 0] + HALF) / 0.35)
    stub = np.linalg.norm(p - np.c_[np.minimum(p[:, 0], -HALF), 0 * p[:, :2]], axis=-1) - R0 - 0.003 - 0.04 * np.maximum(-HALF - p[:, 0], 0)
    return smin(stub, smin(up, dn, k), k)


def root_field(p, g=1.0):
    q = p * [1, 1, 1]
    q[:, 0] = np.abs(q[:, 0])
    d, _ = ROOT.nearest(q, g)
    return smin(np.linalg.norm(p - [0, BALL_Y, 0], axis=-1) - BALL, d, 0.42 * smooth(g / 0.4))


class Mesh:
    def __init__(self, field, lo, hi, h, horn, pivot, cap, mirror, open_x=None):
        from skimage.measure import marching_cubes
        ax = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]
        G = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
        F = field(G).reshape([len(a) for a in ax])
        V, T, _, _ = marching_cubes(F, 0.0)
        V = V * h + lo
        for _ in range(2):                                        # slide on to the exact surface
            e = 0.4 * h
            g = np.stack([(field(V + e * d) - field(V - e * d)) / (2 * e) for d in np.eye(3)], -1)
            step = np.clip(field(V), -h, h)[:, None] * unit(g)
            if open_x is not None:
                step[V[:, 0] <= open_x + 1e-5, 0] = 0
            V = V - step
        self.V, self.F = V, T[:, ::-1].astype(np.int32)
        self.N = normals(V, self.F, unit(g))
        edge = V[:, 0] <= (open_x if open_x is not None else -1e9) + 1e-5
        self.N[edge] = unit(self.N[edge] * [0, 1, 1])
        self.edge, self.field, self.h = edge, field, h
        a = V[self.F]
        if (np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]) * unit(g)[self.F[:, 0]]).sum() < 0:
            self.F, self.N = self.F[:, ::-1].copy(), -self.N
        self.N = self.polish(self.N)
        # where every point sits on its horn
        self.pivot, self.cap, self.horn, self.axis = np.array(pivot, float), cap, horn, mirror
        self.sg = np.where(V[:, mirror] >= 0, 1.0, -1.0)
        q = V.copy()
        q[:, mirror] *= self.sg
        _, self.u = horn.nearest(q)
        c, t, n, r = horn.at(self.u)
        o = q - c
        self.o, self.r, self.q = np.stack([(o * t).sum(-1), (o * n).sum(-1), o[:, 2]], -1), r, q

    def polish(self, N):
        """No facets."""
        for _ in range(3):
            m = N.copy()
            for k in range(3):
                np.add.at(m, self.F[:, k], N[self.F[:, (k + 1) % 3]])
            N = unit(m)
            N[self.edge] = unit(N[self.edge] * [0, 1, 1])
        return N

    def shorter(self, g):
        """The points and which way the surface faces, with the horns grown a part g of the way."""
        c, t, n, r = self.horn.at(self.u * g)
        o = self.o * (r / self.r)[:, None]
        p = c + o[:, :1] * t + o[:, 1:2] * n + o[:, 2:] * [0, 0, 1]
        still = self.u <= 0
        p[still] = self.q[still]
        p[:, self.axis] = np.maximum(p[:, self.axis], 0)
        p[:, self.axis] *= self.sg
        d = p - self.pivot
        L = np.linalg.norm(d, axis=-1, keepdims=True)
        p = np.where(L < self.cap, self.pivot + d / np.maximum(L, 1e-9) * self.cap, p)
        e = 0.01
        for _ in range(4):                                        # then exactly on to the shorter shape
            q = np.stack([self.field(p + e * d, g) - self.field(p - e * d, g) for d in np.eye(3)], -1)
            step = np.clip(self.field(p, g), -0.06, 0.06)[:, None] * unit(q)
            step[self.edge] *= [0, 1, 1]
            p = p - step
        return p.astype(np.float32), self.polish(normals(p, self.F, self.N)).astype(np.float32)

    def grow(self, g):
        """The same, looked up in the ready-made steps (self.steps, made by horned_sphere.py)."""
        if g >= 0.9999:
            return self.V, self.N
        x = g * (len(self.steps) - 1)
        i = int(x)
        (P, N), (Q, M) = self.steps[i], self.steps[i + 1]
        return P + (Q - P) * (x - i), unit(N + (M - N) * (x - i))


@njit(cache=True)
def _normals(V, F):
    N = np.zeros_like(V)
    for i in range(len(F)):
        a, b, c = F[i]
        x, y, z = V[b] - V[a], V[c] - V[a], 0
        n0, n1, n2 = x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]
        for k in (a, b, c):
            N[k, 0] += n0
            N[k, 1] += n1
            N[k, 2] += n2
    return N


def normals(V, F, old):
    N = _normals(V, F)
    L = np.linalg.norm(N, axis=-1, keepdims=True)
    return np.where(L > 1e-12, N / np.maximum(L, 1e-12), old)


def sprout_mesh(h):
    return Mesh(sprout_field, (-HALF - SLEEVE, -1.42, -0.42), (0.86, 1.42, 0.42), h, SPROUT, (-HALF, 0, 0), R0, 1, open_x=-HALF - SLEEVE)


def root_mesh(h):
    return Mesh(root_field, (-3.5, BALL_Y - BALL - 0.1, -BALL - 0.1), (3.5, 0.5, BALL + 0.1), h, ROOT, (0, BALL_Y, 0), BALL, 0)


# ------------------------------------------------------------------ where all the copies go
FLIP = np.array([[-1.0, 0, 0], [0, 0, 1], [0, 1, 0]])             # the horns from the other side: turned round, and on edge


def about_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


FIRST = (np.zeros(3), about_x(PI4 := math.pi / 4), 1.0)            # the first gap: middle, directions, size


def side(gap, s):
    c, R, k = gap
    return c, (R @ FLIP if s else R), k


def child(sprout, twist=math.pi / 4):
    """The gap that a sprout's two tips leave between them."""
    c, R, k = sprout
    Q = np.stack([[0, 1.0, 0], [0, 0, 1.0], [1.0, 0, 0]], -1) @ about_x(twist)
    return c + k * R @ np.array([OFF, 0, 0]), R @ Q, k * S


def point(node, p):
    c, R, k = node
    return c + k * (p @ R.T)


# ------------------------------------------------------------------ light: how much sky and lamp every point can see
SUN = unit([-0.55, 0.75, 0.62])


def _dirs(n, seed=0):
    k = np.arange(n) + 0.5
    r, a = np.sqrt(k / n), k * math.pi * (3 - math.sqrt(5)) + seed
    return np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - k / n)], -1)


def basis(n):
    a = np.where(np.abs(n[:, :1]) > 0.7, [[0, 1.0, 0]], [[1.0, 0, 0]])
    x = unit(np.cross(a, n))
    return x, np.cross(n, x)


def light(V, F, P, N, size, sky=28, lamp=16):
    """V, F: everything that blocks light. P, N, size: the points to light and how big things are there."""
    from embreex import rtcore_scene
    from embreex.mesh_construction import TriangleMesh
    sc = rtcore_scene.EmbreeScene()
    TriangleMesh(sc, V.astype(np.float32), F.astype(np.int32))
    x, y = basis(N)
    o = (P + N * (0.012 * size)[:, None]).astype(np.float32)
    ao, sun = np.zeros(len(P), np.float32), np.zeros(len(P), np.float32)
    far = (3.0 * size).astype(np.float32)
    for d in _dirs(sky):
        w = d[0] * x + d[1] * y + d[2] * N
        t = np.asarray(sc.run(o, w.astype(np.float32), dists=far, query="DISTANCE"))
        ao += np.minimum(1, np.clip(np.nan_to_num(t, nan=1e9), 0, 1e9) / far)
    bx, by = basis(SUN[None])
    for d in _dirs(lamp, 1.0):
        w = unit(SUN + 0.2 * (d[0] * bx + d[1] * by))[0]
        ok = N @ w > 0
        if ok.any():
            t = np.asarray(sc.run(o[ok], np.broadcast_to(w, (int(ok.sum()), 3)).astype(np.float32).copy(), dists=1.3 * far[ok], query="DISTANCE"))
            sun[ok] += smooth((np.clip(np.nan_to_num(t, nan=1e9), 0, 1e9) / far[ok] - 0.45) / 0.6)         # things far away, for its size, throw no shadow
    return ao / sky, sun / lamp


@njit(cache=True)
def soften(L, F, good, times):
    """Evens out the light over neighbouring points. Points that are not good (hidden inside the next horn) copy the ones that are."""
    n = len(L)
    w = good.astype(np.float32)
    for _ in range(times):
        M, k = L * w.reshape(n, 1), w.copy()
        for i in range(len(F)):
            for j in range(3):
                a, b = F[i, j], F[i, (j + 1) % 3]
                M[a] += L[b] * w[b]
                k[a] += w[b]
        for a in range(n):
            if k[a] > 0:
                L[a] = M[a] / k[a]
                w[a] = 1.0
    return L


# ------------------------------------------------------------------ drawing
@njit(fastmath=True, cache=True)
def raster(zb, tid, ba, X, F, near):
    """X: x, y on the picture and 1 / distance. Keeps the nearest triangle at every dot."""
    H, W = zb.shape
    for i in range(len(F)):
        a, b, c = F[i]
        wa, wb, wc = X[a, 2], X[b, 2], X[c, 2]
        if wa <= 0 or wb <= 0 or wc <= 0 or wa > near or wb > near or wc > near:
            continue
        ax, ay, bx, by, qx, qy = X[a, 0], X[a, 1], X[b, 0], X[b, 1], X[c, 0], X[c, 1]
        A = (bx - ax) * (qy - ay) - (by - ay) * (qx - ax)
        if A >= 0:                                                # faces away (y points down)
            continue
        x0, x1 = max(0, int(math.ceil(min(ax, bx, qx)))), min(W - 1, int(math.floor(max(ax, bx, qx))))
        y0, y1 = max(0, int(math.ceil(min(ay, by, qy)))), min(H - 1, int(math.floor(max(ay, by, qy))))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((x - ax) * (qy - ay) - (y - ay) * (qx - ax)) / A
                v = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / A
                if u >= -1e-5 and v >= -1e-5 and u + v <= 1.00001:
                    z = wa * (1 - u - v) + wb * u + wc * v
                    if z > zb[y, x]:
                        zb[y, x] = z
                        tid[y, x] = i
                        ba[y, x, 0] = u
                        ba[y, x, 1] = v


@njit(fastmath=True, cache=True)
def shade(zb, tid, ba, F, N, A, C, sun, half, out, mid, fog):
    """N: which way each point faces (right, up, towards you). A: sky, lamp, glow. C: colour 0..255. Twice-size -> normal size."""
    h, w = zb.shape[0] // 2, zb.shape[1] // 2
    n = np.zeros(3)
    q = np.zeros(6)
    for y in range(h):
        for x in range(w):
            cnt, r0, r1, r2 = 0, 0.0, 0.0, 0.0
            for i in range(2):
                for j in range(2):
                    t = tid[2 * y + i, 2 * x + j]
                    if t < 0:
                        continue
                    cnt += 1
                    a, b, c = F[t]
                    u, v = ba[2 * y + i, 2 * x + j, 0], ba[2 * y + i, 2 * x + j, 1]
                    e = 1 - u - v
                    for k in range(3):
                        n[k] = N[a, k] * e + N[b, k] * u + N[c, k] * v
                        q[k] = A[a, k] * e + A[b, k] * u + A[c, k] * v
                        q[3 + k] = C[a, k] * e + C[b, k] * u + C[c, k] * v
                    L = 1 / math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2 + 1e-12)
                    n0, n1, n2 = n[0] * L, n[1] * L, n[2] * L
                    sky, lamp, glow = q[0], q[1], q[2]
                    s = max(0.0, n0 * sun[0] + n1 * sun[1] + n2 * sun[2]) * lamp
                    d = max(0.0, n0 * half[0] + n1 * half[1] + n2 * half[2])
                    spec = d ** 60 * 80 * lamp + d ** 10 * 10 * lamp
                    rim = (1 - max(0.0, n2)) ** 3
                    up = 0.75 + 0.25 * n1
                    amb = sky * sky * up
                    f = min(1.0, max(fog, (1 + 0.55 * (zb[2 * y + i, 2 * x + j] / mid - 1) * 2)))   # further away: a little darker
                    m = (0.24 * amb + 0.86 * s) * (1 - glow) + glow * (0.55 + 0.6 * max(0.0, n2))
                    r0 += min(255.0, (q[3] * m + spec * (1 - glow) + rim * sky * 40 * (1 - glow)) * f + 5)
                    r1 += min(255.0, (q[4] * m + spec * (1 - glow) + rim * sky * 78 * (1 - glow)) * f + 9)
                    r2 += min(255.0, (q[5] * m + spec * (1 - glow) + rim * sky * 120 * (1 - glow)) * f + 17)
            if cnt:
                out[y, x, 0], out[y, x, 1], out[y, x, 2], out[y, x, 3] = int(r0 / 4), int(r1 / 4), int(r2 / 4), cnt * 255 // 4
            else:
                out[y, x, 0] = out[y, x, 1] = out[y, x, 2] = out[y, x, 3] = 0


class View:
    """A picture with depth, w x h, drawn twice as big and shrunk."""

    def __init__(self, w=1080, h=1350):
        self.w, self.h = w, h
        self.z, self.t = np.zeros((2 * h, 2 * w), np.float32), np.zeros((2 * h, 2 * w), np.int32)
        self.b, self.out = np.zeros((2 * h, 2 * w, 2), np.float32), np.zeros((h, w, 4), np.uint8)

    def aim(self, middle, cam, px, dist=9.0, cy=None):
        """middle: the point in the centre. cam: rows right, up, towards you. px: dots per unit. dist: how far off, in units of 300 / px."""
        self.mid, self.cam, self.px, self.D = np.asarray(middle, float), cam, px, dist * 150 / px
        self.cy = self.h / 2 if cy is None else cy

    def project(self, P):
        q = (P - self.mid) @ self.cam.T
        w = 1 / np.maximum(self.D - q[:, 2], 1e-9 * self.D)
        k = 2 * self.px * self.D * w
        return np.stack([self.w + q[:, 0] * k, 2 * self.cy - q[:, 1] * k, np.where(self.D - q[:, 2] > 0, w * self.D, -1)], -1).astype(np.float32)

    def draw(self, V, N, F, A, C, fog=0.35):
        self.z.fill(0)
        self.t.fill(-1)
        raster(self.z, self.t, self.b, self.project(V), F, 6.0)
        n = (N @ self.cam.T).astype(np.float32)
        s = self.cam @ SUN
        half = unit(s + [0, 0, 1])
        shade(self.z, self.t, self.b, F, n, A.astype(np.float32), C.astype(np.float32), s.astype(np.float32), half.astype(np.float32), self.out, 1.0, fog)
        return self.out


def camera(az, el, roll=0.0):
    """Looking at the shape from az to the side and el above. The shape stands up along y."""
    f = np.array([math.cos(el) * math.sin(az), math.sin(el), math.cos(el) * math.cos(az)])
    r = np.array([math.cos(az), 0.0, -math.sin(az)])
    u = np.cross(f, r)
    c, s = math.cos(roll), math.sin(roll)
    return np.stack([c * r + s * u, -s * r + c * u, f])
