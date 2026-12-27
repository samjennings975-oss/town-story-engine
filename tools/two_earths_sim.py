"""Two Earths falling into each other: a small, simplified smoothed-particle simulation for two_earths.py.

    .venv/bin/python tools/two_earths_sim.py        about 10 minutes -> shorts_work/two_earths/crash.npz

Units: R = Earth's radius, M = Earth's mass, G = 1, so one unit of time is sqrt(R^3 / GM) = 805 s and one unit of speed 7.91 km/s.
Each planet is N equal blobs, an iron core (32% of the mass) under rock, held by its own gravity. The pressure is the Tillotson
formula (basalt and iron), the usual simple one for giant impacts. Head-on, with the speed they would have after falling from
rest, 222,000 km apart. Left out: strength of rock, melting itself (heat is only worked out as energy), spin, air and sea.
"""
import os
import sys
import time

import numpy as np
from numba import njit, prange

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "shorts_work", "two_earths", "crash.npz")
N = 9000
RE, ME, GN = 6.371e6, 5.972e24, 6.6743e-11
VU, RHOU = np.sqrt(GN * ME / RE), ME / RE ** 3
UU, PU, TU = VU ** 2, RHOU * VU ** 2, np.sqrt(RE ** 3 / GN / ME)
# Tillotson: rho0, a, b, A, B, E0, Eiv, Ecv (basalt; iron), SI -> our units
_T = np.array([[2700, .5, 1.5, 2.67e10, 2.67e10, 4.87e8, 4.72e6, 1.82e7], [7800, .5, 1.5, 1.28e11, 1.05e11, 9.5e6, 2.4e6, 8.67e6]])
TIL = _T / np.array([RHOU, 1, 1, PU, PU, UU, UU, UU])


@njit(cache=True, fastmath=True)
def eos(rho, u, m):
    r0, a, b, A, B, E0, Ei, Ec = m
    eta = rho / r0
    mu = eta - 1
    w = b / (u / (E0 * eta * eta) + 1)
    pc = (a + w) * rho * u + A * mu + B * mu * mu
    if eta >= 1 or u <= Ei:
        p = pc if eta >= 1 else max(pc, 0.0)
    else:
        z = 1 / eta - 1
        pe = a * rho * u + (w * rho * u + A * mu * np.exp(-5 * z)) * np.exp(-5 * z * z)
        p = pe if u >= Ec else ((u - Ei) * pe + (Ec - u) * pc) / (Ec - Ei)
        p = max(p, 0.0)
    c = np.sqrt(max(A / r0, 0.0) * 0.25 + max(p, 0.0) / rho * 1.8 + 0.5 * u)
    return p, c


@njit(cache=True, fastmath=True, parallel=True)
def gravity(x, m, eps):
    n = len(x)
    g = np.zeros((n, 3), np.float32)
    X, Y, Z = x[:, 0].copy(), x[:, 1].copy(), x[:, 2].copy()
    for i in prange(n):
        ax = ay = az = np.float32(0)
        xi, yi, zi = X[i], Y[i], Z[i]
        for j in range(n):
            dx, dy, dz = X[j] - xi, Y[j] - yi, Z[j] - zi
            q = np.float32(1) / np.sqrt(dx * dx + dy * dy + dz * dz + eps)
            q = q * q * q
            ax += dx * q
            ay += dy * q
            az += dz * q
        g[i, 0], g[i, 1], g[i, 2] = ax * m, ay * m, az * m
    return g


@njit(cache=True)
def cells(x, size):
    lo = np.array([x[:, k].min() for k in range(3)])
    nc = np.array([min(160, int((x[:, k].max() - lo[k]) / size) + 1) for k in range(3)])
    n = len(x)
    cid = np.empty(n, np.int64)
    ij = np.empty((n, 3), np.int64)
    count = np.zeros(nc[0] * nc[1] * nc[2] + 1, np.int64)
    for i in range(n):
        for k in range(3):
            ij[i, k] = min(nc[k] - 1, int((x[i, k] - lo[k]) / size))
        cid[i] = (ij[i, 0] * nc[1] + ij[i, 1]) * nc[2] + ij[i, 2]
        count[cid[i] + 1] += 1
    start = np.cumsum(count)
    fill = start.copy()
    order = np.empty(n, np.int64)
    for i in range(n):
        order[fill[cid[i]]] = i
        fill[cid[i]] += 1
    return ij, nc, start, order


@njit(cache=True, fastmath=True)
def W(r, h):
    q = r / h
    s = 1 / (np.pi * h ** 3)
    if q < 1:
        return s * (1 - 1.5 * q * q + 0.75 * q ** 3), s / h * (-3 * q + 2.25 * q * q)
    if q < 2:
        return s * 0.25 * (2 - q) ** 3, -s / h * 0.75 * (2 - q) ** 2
    return 0.0, 0.0


@njit(cache=True, fastmath=True, parallel=True)
def density(x, h, m, ij, nc, start, order):
    n = len(x)
    rho = np.zeros(n)
    for i in prange(n):
        s = 0.0
        for a in range(max(0, ij[i, 0] - 1), min(nc[0], ij[i, 0] + 2)):
            for b in range(max(0, ij[i, 1] - 1), min(nc[1], ij[i, 1] + 2)):
                for c in range(max(0, ij[i, 2] - 1), min(nc[2], ij[i, 2] + 2)):
                    k = (a * nc[1] + b) * nc[2] + c
                    for q in range(start[k], start[k + 1]):
                        j = order[q]
                        r = np.sqrt((x[i, 0] - x[j, 0]) ** 2 + (x[i, 1] - x[j, 1]) ** 2 + (x[i, 2] - x[j, 2]) ** 2)
                        s += W(r, 0.5 * (h[i] + h[j]))[0]
        rho[i] = s * m
    return rho


@njit(cache=True, fastmath=True, parallel=True)
def push(x, v, h, rho, P, cs, m, ij, nc, start, order):
    n = len(x)
    acc, du, vs = np.zeros((n, 3)), np.zeros(n), np.zeros(n)
    for i in prange(n):
        ax = ay = az = e = 0.0
        top = cs[i]
        for a in range(max(0, ij[i, 0] - 1), min(nc[0], ij[i, 0] + 2)):
            for b in range(max(0, ij[i, 1] - 1), min(nc[1], ij[i, 1] + 2)):
                for c in range(max(0, ij[i, 2] - 1), min(nc[2], ij[i, 2] + 2)):
                    k = (a * nc[1] + b) * nc[2] + c
                    for q in range(start[k], start[k + 1]):
                        j = order[q]
                        if j == i:
                            continue
                        dx, dy, dz = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
                        r = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
                        hh = 0.5 * (h[i] + h[j])
                        if r >= 2 * hh:
                            continue
                        d = W(r, hh)[1] / r
                        ux, uy, uz = v[i, 0] - v[j, 0], v[i, 1] - v[j, 1], v[i, 2] - v[j, 2]
                        vr = ux * dx + uy * dy + uz * dz
                        visc = 0.0
                        if vr < 0:
                            mu = hh * vr / (r * r + 0.01 * hh * hh)
                            cb = 0.5 * (cs[i] + cs[j])
                            visc = (-1.5 * cb * mu + 3.0 * mu * mu) / (0.5 * (rho[i] + rho[j]))
                            top = max(top, cb - 2 * mu)
                        f = P[i] / rho[i] ** 2 + P[j] / rho[j] ** 2 + visc
                        ax -= m * f * d * dx
                        ay -= m * f * d * dy
                        az -= m * f * d * dz
                        e += 0.5 * m * f * d * vr
        acc[i, 0], acc[i, 1], acc[i, 2], du[i], vs[i] = ax, ay, az, e, top
    return acc, du, vs


@njit(cache=True)
def pressures(rho, u, mat, til):
    P, c = np.empty(len(rho)), np.empty(len(rho))
    for i in range(len(rho)):
        P[i], c[i] = eos(rho[i], u[i], til[mat[i]])
    return P, c


class Blobs:
    def __init__(self, x, v, u, mat, m):
        self.x, self.v, self.u, self.mat, self.m = x, v, u, mat, m
        self.h, self.t = np.full(len(x), 0.11), 0.0
        self.forces()

    def forces(self):
        for _ in range(2):
            grid = cells(self.x, 2 * self.h.max())
            self.rho = density(self.x, self.h, self.m, *grid)
            self.h = np.clip(1.25 * (self.m / self.rho) ** (1 / 3), 0.04, 0.17)
        P, c = pressures(self.rho, self.u, self.mat, TIL)
        self.a, self.du, vs = push(self.x, self.v, self.h, self.rho, P, c, self.m, *grid)
        self.a += gravity(self.x.astype(np.float32), np.float32(self.m), np.float32(0.05 ** 2))
        self.dt = 0.3 * (self.h / vs).min()

    def step(self, damp=0.0, cold=None):
        dt = min(self.dt, 0.02)
        self.v += 0.5 * dt * self.a
        self.u += 0.5 * dt * self.du
        self.x += dt * self.v
        self.v += 0.5 * dt * self.a                                # a guess, for the thickness of the fluid
        self.u = np.maximum(self.u + 0.5 * dt * self.du, 0.001)
        old, odu, v0 = self.a, self.du, self.v.copy()
        self.forces()
        self.v = v0 + 0.5 * dt * (self.a - old)
        self.u = np.maximum(self.u + 0.5 * dt * (self.du - odu), 0.001)
        if damp:
            self.v *= 1 - damp
            self.u[:] = cold
        self.t += dt

    def energy(self):
        return 0.5 * self.m * (self.v ** 2).sum() + self.m * self.u.sum()


def planet():
    s = (4 / 3 * np.pi / N) ** (1 / 3) * 2 ** (1 / 6)              # close packed, then the middle N points
    k = np.arange(-24, 25)
    g = np.stack(np.meshgrid(k, k, k), -1).reshape(-1, 3)
    g = g[g.sum(1) % 2 == 0] * s / 2 ** 0.5 + np.array([0.013, 0.021, 0.008])
    r = np.linalg.norm(g, axis=1)
    x = g[np.argsort(r)[:N]]
    x = x * 0.97
    mat = np.zeros(N, np.int64)
    mat[:int(0.32 * N)] = 1
    b = Blobs(x.copy(), np.zeros((N, 3)), np.full(N, 0.02), mat, 1 / N)
    t0 = time.time()
    for i in range(500):
        b.step(0.06 if i < 380 else 0.02, 0.02)
        if i % 100 == 99:
            r = np.linalg.norm(b.x, axis=1)
            print("settling", i + 1, "radius %.3f" % np.percentile(r, 99), "speed %.4f" % np.sqrt((b.v ** 2).mean() * 3), "%.0f s" % (time.time() - t0), flush=True)
    return b


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    p = planet()
    r99 = np.percentile(np.linalg.norm(p.x, axis=1), 99.5)
    D0, start = 222283e3 / RE, 2 * r99 + 0.5
    v = np.sqrt(2 * 2 * (1 / start - 1 / D0))                       # speed towards each other after falling from rest
    print("planet radius", r99, "relative speed at start %.2f km/s" % (v * VU / 1e3))
    turn = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]])
    A, B = p.x - p.x.mean(0), (p.x - p.x.mean(0)) @ turn
    x = np.concatenate([A + [0, 0, start / 2], B - [0, 0, start / 2]])
    vel = np.zeros_like(x)
    vel[:N, 2], vel[N:, 2] = -v / 2, v / 2
    b = Blobs(x, vel, np.full(2 * N, 0.02), np.concatenate([p.mat, p.mat]), 1 / N)
    X, U, T, nxt, t0 = [], [], [], 0.0, time.time()
    end = float(sys.argv[1]) if len(sys.argv) > 1 else 26.0          # 26 units = 5.8 hours
    k = 0
    while b.t < end:
        if b.t >= nxt:
            X.append(b.x.astype(np.float32)); U.append(b.u.astype(np.float32)); T.append(b.t)
            nxt += 0.04 if b.t < 5 else 0.1
        b.step()
        k += 1
        if k % 100 == 0:
            print("step %d t=%.2f dt=%.4f %.0f s" % (k, b.t, b.dt, time.time() - t0), flush=True)
            np.savez(OUT, x=np.array(X), u=np.array(U), t=np.array(T), r=r99, first=np.concatenate([A, B]).astype(np.float32), tu=TU, uu=UU)
    np.savez(OUT, x=np.array(X), u=np.array(U), t=np.array(T), r=r99, first=np.concatenate([A, B]).astype(np.float32), tu=TU, uu=UU)
    # what is bound to the lump in the middle?
    c = np.median(b.x, axis=0)
    r = np.linalg.norm(b.x - c, axis=1)
    order = np.argsort(r)
    inside = np.empty(len(r)); inside[order] = np.arange(1, len(r) + 1) * b.m
    vv = b.v - np.average(b.v[order[:N]], axis=0)
    esc = 0.5 * (vv ** 2).sum(1) - inside / r > 0
    print("escaping: %.2f%% of the mass" % (100 * esc.mean()), "median u MJ/kg %.1f" % (np.median(b.u) * UU / 1e6), "half-mass radius", np.median(r), "90%%: %.2f" % np.percentile(r, 90))


if __name__ == "__main__":
    main()
