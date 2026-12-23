"""The simulations behind "Why Time Only Goes Forwards" (time_forwards.py). Results are kept in shorts_work/time_forwards/sims.

    .venv/bin/python tools/time_sims.py ink|balls|gravity|sky          (time_forwards.py runs the ones that are missing)
"""
import math
import os
import sys

import numpy as np
from numba import njit

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(os.path.dirname(HERE), "shorts_work", "time_forwards", "sims")
PI = math.pi

# ------------------------------------------------------------------ a drop of ink in water: a flat slice of a real fluid, 1 unit = 1 pixel, seconds
CELL, TOP, NX, NY, INK, INK_FPS, INK_SECS = 3.0, 180, 640, 262, 44000, 30, 20


@njit(fastmath=True, cache=True)
def _sample(f, x, y):
    ny, nx = f.shape
    x, y = min(max(x, 0.0), nx - 1.001), min(max(y, 0.0), ny - 1.001)
    i, j = int(x), int(y)
    a, b = x - i, y - j
    return (f[j, i] * (1 - a) + f[j, i + 1] * a) * (1 - b) + (f[j + 1, i] * (1 - a) + f[j + 1, i + 1] * a) * b


@njit(fastmath=True, cache=True)
def _carry(w, u, v, dt):
    ny, nx = w.shape
    out = np.empty_like(w)
    for j in range(ny):
        for i in range(nx):
            mx, my = i - 0.5 * dt * u[j, i], j - 0.5 * dt * v[j, i]
            out[j, i] = _sample(w, i - dt * _sample(u, mx, my), j - dt * _sample(v, mx, my))
    return out


@njit(fastmath=True, cache=True)
def _move(p, u, v, dt):
    ny, nx = u.shape
    for i in range(len(p)):
        x, y = p[i]
        mx, my = x + 0.5 * dt * _sample(u, x, y), y + 0.5 * dt * _sample(v, x, y)
        p[i, 0] = min(max(x + dt * _sample(u, mx, my), 0.0), nx - 1.01)
        p[i, 1] = min(max(y + dt * _sample(v, mx, my), 0.0), ny - 1.01)


@njit(fastmath=True, cache=True)
def _density(p, ny, nx):
    d = np.zeros((ny, nx))
    for i in range(len(p)):
        x, y = p[i]
        a, b = int(x), int(y)
        fx, fy = x - a, y - b
        d[b, a] += (1 - fx) * (1 - fy)
        d[b, a + 1] += fx * (1 - fy)
        d[b + 1, a] += (1 - fx) * fy
        d[b + 1, a + 1] += fx * fy
    return d


def ink():
    """Three slices, laid over each other, so that the cloud has some depth."""
    from multiprocessing import Pool
    with Pool(3) as pool:
        q = pool.map(_slice, ((11, 1.0, 1.0, 1.0, 1), (12, 0.9, 0.85, 0.25, 3), (17, 0.75, 1.0, 0.0, 4)))
    return {"p": np.concatenate(q, 1)}


def _slice(job):
    seed, narrow, fall, push, rough = job
    from scipy.fft import dstn, idstn
    rng = np.random.default_rng(seed)
    a, r = rng.uniform(0, 2 * PI, INK), np.sqrt(rng.uniform(0, 1, INK))
    R = 46 / CELL
    p = np.stack([NX / 2 + R * r * np.cos(a), 17 + R * r * np.sin(a)], -1)
    tail = rng.uniform(0, 1, INK) < 0.16                          # a thin neck that the drop pulls in after it
    p[tail, 0] = NX / 2 + rng.normal(0, 2.2, tail.sum())
    p[tail, 1] = rng.uniform(1, 17, tail.sum())
    full = INK / (PI * R * R)
    kx, ky = PI * np.arange(1, NX - 1) / (NX - 1), PI * np.arange(1, NY - 1) / (NY - 1)
    lap = -(4 * np.sin(kx / 2)[None] ** 2 + 4 * np.sin(ky / 2)[:, None] ** 2)
    yy, xx = np.mgrid[0:NY, 0:NX].astype(float)
    g = np.exp(-(((xx - NX / 2) ** 2 + (yy - 17) ** 2) / R ** 2) ** 2)
    kick = 420 * push / CELL
    w = kick * (np.gradient(g, axis=1))                            # the drop comes in with some speed
    w += 2.6 * rough * rng.normal(0, 1, w.shape) * np.exp(-((xx - NX / 2) ** 2 + (yy - 20) ** 2) / 40 ** 2)
    sub, visc = 4, 2.2 / CELL ** 2
    dt = 1 / INK_FPS / sub
    out = np.empty((INK_FPS * INK_SECS, INK, 2), np.uint16)
    u = v = np.zeros((NY, NX))
    for f in range(len(out)):
        out[f, :, 0], out[f, :, 1] = (NX / 2 + (p[:, 0] - NX / 2) * narrow) * CELL * 32, p[:, 1] * CELL * 32
        for _ in range(sub):
            b = np.minimum(_density(p, NY, NX) / full, 1.5) * 760 * fall / CELL
            w += dt * np.gradient(b, axis=1)
            s = dstn(w[1:-1, 1:-1], 1)
            psi = np.zeros((NY, NX))
            psi[1:-1, 1:-1] = idstn(s * np.exp(visc * lap * dt) / -lap, 1)
            # w = dv/dx - du/dy, u = dpsi/dy, v = -dpsi/dx
            u, v = np.gradient(psi, axis=0), -np.gradient(psi, axis=1)
            w[1:-1, 1:-1] = idstn(s * np.exp(visc * lap * dt), 1)
            _move(p, u, v, dt)
            w = _carry(w, u, v, dt)
    return out


# ------------------------------------------------------------------ 300 balls that can be run backwards exactly (whole number arithmetic)
BALLS, WIDE, UNIT, STEPS, KEEP = 300, 0.022, 2.0 ** 44, 7000, 14


@njit(cache=True)
def _push(X, F):
    n, stiff, g = len(X), 4e4, 40
    head, nxt = -np.ones((g, g), np.int64), -np.ones(n, np.int64)
    x = X / UNIT
    F[:] = 0
    for i in range(n - 1, -1, -1):
        a, b = min(g - 1, max(0, int(x[i, 0] * g))), min(g - 1, max(0, int(x[i, 1] * g)))
        nxt[i] = head[a, b]
        head[a, b] = i
    for i in range(n):
        a, b = min(g - 1, max(0, int(x[i, 0] * g))), min(g - 1, max(0, int(x[i, 1] * g)))
        for p in range(max(0, a - 1), min(g, a + 2)):
            for q in range(max(0, b - 1), min(g, b + 2)):
                j = head[p, q]
                while j >= 0:
                    if j != i:
                        dx, dy = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1]
                        r = math.sqrt(dx * dx + dy * dy)
                        if r < WIDE:
                            k = stiff * (WIDE - r) / r
                            F[i, 0] += k * dx
                            F[i, 1] += k * dy
                    j = nxt[j]
        for c in range(2):
            F[i, c] += stiff * (max(0.0, WIDE / 2 - x[i, c]) - max(0.0, x[i, c] - 1 + WIDE / 2))


@njit(cache=True)
def _run(X, V):
    h, F, out = 2e-4, np.empty(X.shape), np.empty((STEPS // KEEP + 1,) + X.shape, np.float32)
    X, V = X.copy(), V.copy()
    out[0] = X / UNIT
    _push(X, F)
    for s in range(STEPS):
        for i in range(len(X)):
            for c in range(2):
                V[i, c] += np.int64(np.rint(F[i, c] * h / 2 * UNIT))
                X[i, c] += np.int64(np.rint(V[i, c] * h))
        _push(X, F)
        for i in range(len(X)):
            for c in range(2):
                V[i, c] += np.int64(np.rint(F[i, c] * h / 2 * UNIT))
        if (s + 1) % KEEP == 0:
            out[(s + 1) // KEEP] = X / UNIT
    return X, V, out


def balls():
    rng = np.random.default_rng(3)
    g = np.stack(np.meshgrid(np.arange(18), np.arange(17)), -1).reshape(-1, 2)[:BALLS]
    x = 0.02 + g * 0.0235 + rng.uniform(-.001, .001, (BALLS, 2))
    v = rng.normal(0, .6, (BALLS, 2))
    X, V = (np.rint(q * UNIT).astype(np.int64) for q in (x, v))
    A, B, out = _run(X, V)
    C, _, back = _run(A, -B)
    assert (C == X).all(), "the way back is not exact"
    A2 = A.copy()
    A2[7, 0] += int(1e-6 * WIDE * UNIT)
    D, _, miss = _run(A2, -B)
    corner = ((X / UNIT).max(0) + WIDE)
    print("exact way back: %d of %d home; one ball moved by a millionth of its width: %d missed" % (BALLS, BALLS, (((D / UNIT) > corner).any(1)).sum()))
    return {"out": out, "back": back, "miss": miss, "v": (V / UNIT).astype(np.float32), "vend": (B / UNIT).astype(np.float32), "corner": corner}


# ------------------------------------------------------------------ gravity: 884,736 lumps of matter in a growing universe, forces on a 192 cube grid
SIDE, MESH, GFRAMES = 96, 192, 100


@njit(fastmath=True, cache=True)
def _deposit(x, m):
    d = np.zeros((m, m, m), np.float32)
    for i in range(len(x)):
        a, b, c = x[i, 0] * m, x[i, 1] * m, x[i, 2] * m
        i0, j0, k0 = int(a), int(b), int(c)
        fx, fy, fz = a - i0, b - j0, c - k0
        for p in range(2):
            for q in range(2):
                for r in range(2):
                    d[(i0 + p) % m, (j0 + q) % m, (k0 + r) % m] += (fx if p else 1 - fx) * (fy if q else 1 - fy) * (fz if r else 1 - fz)
    return d


@njit(fastmath=True, cache=True)
def _kick(x, p, f, h):
    m = f.shape[0]
    for i in range(len(x)):
        a, b, c = x[i, 0] * m, x[i, 1] * m, x[i, 2] * m
        i0, j0, k0 = int(a), int(b), int(c)
        fx, fy, fz = a - i0, b - j0, c - k0
        s = np.zeros(3)
        for u in range(2):
            for v in range(2):
                for w in range(2):
                    k = (fx if u else 1 - fx) * (fy if v else 1 - fy) * (fz if w else 1 - fz)
                    I, J, L = (i0 + u) % m, (j0 + v) % m, (k0 + w) % m
                    s[0] += k * (f[(I - 1) % m, J, L] - f[(I + 1) % m, J, L])
                    s[1] += k * (f[I, (J - 1) % m, L] - f[I, (J + 1) % m, L])
                    s[2] += k * (f[I, J, (L - 1) % m] - f[I, J, (L + 1) % m])
        for q in range(3):
            p[i, q] += h * s[q] * m / 2


def gravity():
    from scipy.fft import irfftn, rfftn
    n, rng = SIDE, np.random.default_rng(8)
    k1 = 2 * PI * np.fft.fftfreq(n, 1 / n)
    kx, ky, kz = np.meshgrid(k1, k1, 2 * PI * np.fft.rfftfreq(n, 1 / n), indexing="ij")
    k = np.sqrt(kx ** 2 + ky ** 2 + kz ** 2)
    k[0, 0, 0] = 1
    d = rfftn(rng.normal(0, 1, (n, n, n))) * np.sqrt(k / (1 + (k / 11) ** 2) ** 1.55) * np.exp(-(k / (2 * PI * 38)) ** 2)      # big lumps matter most, like the real thing
    d[0, 0, 0] = 0
    S = np.stack([irfftn(1j * q / k ** 2 * d, (n, n, n)) for q in (kx, ky, kz)], -1).reshape(-1, 3)
    S *= 0.052 / np.sqrt((S ** 2).sum(-1).mean())
    q = (np.stack(np.meshgrid(*[(np.arange(n) + 0.5) / n] * 3, indexing="ij"), -1)).reshape(-1, 3)
    # a universe of matter only: dx/da = p a^-1.5, dp/da = -grad(psi) a^-0.5, laplacian(psi) = 1.5 (density - 1)
    m, a = MESH, 0.02
    q += rng.uniform(-0.5, 0.5, q.shape) * 0.35 / n
    x, p = (q + a * S) % 1, a ** 1.5 * S
    k1 = 2 * PI * np.fft.fftfreq(m, 1 / m)
    K2 = (k1[:, None, None] ** 2 + k1[None, :, None] ** 2 + (2 * PI * np.fft.rfftfreq(m, 1 / m))[None, None] ** 2).astype(np.float32)
    K2[0, 0, 0] = 1
    steps = np.linspace(a ** 0.5, 1, GFRAMES) ** 2
    out = np.empty((GFRAMES, n ** 3, 3), np.uint16)
    for f in range(GFRAMES):
        out[f] = (x * 65535).astype(np.uint16)
        if f == GFRAMES - 1:
            break
        h = steps[f + 1] - steps[f]
        x = (x + p * steps[f] ** -1.5 * h / 2) % 1
        mid = steps[f] + h / 2
        rho = _deposit(x, m) * (m / n) ** 3 - 1
        psi = irfftn(-1.5 * rfftn(rho, workers=3) / K2, (m, m, m), workers=3).astype(np.float32)
        _kick(x, p, psi, h * mid ** -0.5)
        x = (x + p * steps[f + 1] ** -1.5 * h / 2) % 1
    last = _deposit(x, m) * (m / n) ** 3                           # how crowded it ends up around each lump: the colour
    i = (x * m).astype(int) % m
    return {"x": out, "crowd": last[i[:, 0], i[:, 1], i[:, 2]].astype(np.float32)}


# ------------------------------------------------------------------ the oldest light: a made-up sky with about the right size of spots (not Planck's data)
def sky():
    from scipy.fft import irfftn, rfftn
    from scipy.ndimage import map_coordinates
    n, R, rng = 256, 100.0, np.random.default_rng(21)
    k1 = 2 * PI * np.fft.fftfreq(n)
    k = np.sqrt(k1[:, None, None] ** 2 + k1[None, :, None] ** 2 + (2 * PI * np.fft.rfftfreq(n))[None, None] ** 2)
    l = np.maximum(k * R, 1.0)
    power = 1 / l ** 3 * (1 + 5.0 * np.exp(-((l - 200) / 75) ** 2)) * np.exp(-(l / 330) ** 4)
    f = irfftn(rfftn(rng.normal(0, 1, (n, n, n)).astype(np.float32)) * np.sqrt(power), (n, n, n))
    h, w = 800, 1600
    yy, xx = np.mgrid[0:h, 0:w]
    X, Y = (xx + 0.5 - w / 2) / (w / 2), (h / 2 - yy - 0.5) / (h / 2)
    ok = X ** 2 + Y ** 2 < 1
    th = np.arcsin(np.clip(Y, -1, 1))
    lat = np.arcsin(np.clip((2 * th + np.sin(2 * th)) / PI, -1, 1))
    lon = PI * X / np.maximum(np.cos(th), 1e-6)
    c = [R * np.cos(lat) * np.cos(lon) + n / 2, R * np.cos(lat) * np.sin(lon) + n / 2, R * np.sin(lat) + n / 2]
    v = map_coordinates(f, [q.ravel() for q in c], order=1, mode="wrap").reshape(h, w)
    v = (v - v[ok].mean()) / v[ok].std()
    return {"v": np.where(ok, v, 0).astype(np.float32), "edge": np.clip((1 - np.sqrt(X ** 2 + Y ** 2)) * h / 2, 0, 1).astype(np.float32)}


def get(name):
    path = os.path.join(FOLDER, name + ".npz")
    if not os.path.exists(path):
        os.makedirs(FOLDER, exist_ok=True)
        np.savez(path, **{"ink": ink, "balls": balls, "gravity": gravity, "sky": sky}[name]())
    z = np.load(path)
    return {k: z[k] for k in z.files}


if __name__ == "__main__":
    for name in sys.argv[1:]:
        get(name)
