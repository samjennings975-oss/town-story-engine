"""The simulations behind "How Chaos Is Born" (chaos_born.py). Everything is really calculated, with the classic RK4 method."""
import math

import numpy as np
from numba import njit, prange

G, PI = 9.81, math.pi


# ------------------------------------------------------------------ pendulums: arms of 1 m, equal point weights, no friction
@njit(fastmath=True, cache=True, inline="always")
def acc(a, b, w, v):
    d = a - b
    s, c = math.sin(d), math.cos(d)
    D = 2 * (1 + s * s)
    return ((-3 * G * math.sin(a) - G * math.sin(a - 2 * b) - 2 * s * (v * v + w * w * c)) / D,
            2 * s * (2 * w * w + 2 * G * math.cos(a) + v * v * c) / D)


@njit(fastmath=True, cache=True, inline="always")
def step(a, b, w, v, h):
    p1, q1 = acc(a, b, w, v)
    w2, v2 = w + h / 2 * p1, v + h / 2 * q1
    p2, q2 = acc(a + h / 2 * w, b + h / 2 * v, w2, v2)
    w3, v3 = w + h / 2 * p2, v + h / 2 * q2
    p3, q3 = acc(a + h / 2 * w2, b + h / 2 * v2, w3, v3)
    w4, v4 = w + h * p3, v + h * q3
    p4, q4 = acc(a + h * w3, b + h * v3, w4, v4)
    return (a + h / 6 * (w + 2 * w2 + 2 * w3 + w4), b + h / 6 * (v + 2 * v2 + 2 * v3 + v4),
            w + h / 6 * (p1 + 2 * p2 + 2 * p3 + p4), v + h / 6 * (q1 + 2 * q2 + 2 * q3 + q4))


@njit(cache=True)
def double(a, b, secs, rate=240, sub=8):
    """Angles (from hanging straight down) of both arms, let go at rest: rate rows a second."""
    n = int(secs * rate)
    out, w, v = np.empty((n, 2)), 0.0, 0.0
    for i in range(n):
        out[i] = a, b
        for _ in range(sub):
            a, b, w, v = step(a, b, w, v, 1 / rate / sub)
    return out


@njit(cache=True)
def single(a, secs, rate=240, sub=4):
    """Angle and speed of a plain pendulum."""
    n, w, h = int(secs * rate), 0.0, 1 / rate / sub
    out = np.empty((n, 2))
    for i in range(n):
        out[i] = a, w
        for _ in range(sub):
            k1, l1 = w, -G * math.sin(a)
            k2, l2 = w + h / 2 * l1, -G * math.sin(a + h / 2 * k1)
            k3, l3 = w + h / 2 * l2, -G * math.sin(a + h / 2 * k2)
            k4, l4 = w + h * l3, -G * math.sin(a + h * k3)
            a, w = a + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4), w + h / 6 * (l1 + 2 * l2 + 2 * l3 + l4)
    return out


@njit(parallel=True, fastmath=True, cache=True)
def flips(xs, ys, secs, h):
    """Seconds until either arm goes over the top, for every start (top arm x, bottom arm y). secs + 1 = never happened,
    1e9 = can't: 2 cos(a) + cos(b) > 1 leaves too little energy (raising the bottom arm over a hanging top arm costs that)."""
    out = np.empty((len(ys), len(xs)), np.float32)
    n = int(secs / h)
    for j in prange(len(ys)):
        for i in range(len(xs)):
            a, b, w, v = (xs[i] + PI) % (2 * PI) - PI, (ys[j] + PI) % (2 * PI) - PI, 0.0, 0.0
            t = secs + 1
            if 2 * math.cos(a) + math.cos(b) > 1:
                t = 1e9
            else:
                for k in range(n):
                    a, b, w, v = step(a, b, w, v, h)
                    if abs(a) > PI or abs(b) > PI:
                        t = k * h
                        break
            out[j, i] = t
    return out


def flip_view(cx, cy, half, w, h, secs, dt):
    """The picture w x h centred on a start, half = half its height in radians. Up is a bigger bottom angle."""
    xs = cx + (np.arange(w) + 0.5 - w / 2) / (h / 2) * half
    ys = cy - (np.arange(h) + 0.5 - h / 2) / (h / 2) * half
    return flips(xs, ys, secs, dt)


# ------------------------------------------------------------------ the Lorenz system: sigma 10, rho 28, beta 8/3
@njit(parallel=True, fastmath=True, cache=True)
def lorenz(p, frames, h, sub):
    """Moves every point of p (n x 3): frames x n x 3."""
    out = np.empty((frames, len(p), 3), np.float32)
    for i in prange(len(p)):
        s = p[i].astype(np.float64)
        for f in range(frames):
            out[f, i] = s
            for _ in range(sub):
                k = _lz(s)
                l = _lz(s + h / 2 * k)
                m = _lz(s + h / 2 * l)
                s = s + h / 6 * (k + 2 * l + 2 * m + _lz(s + h * m))
    return out


@njit(fastmath=True, cache=True)
def _lz(s):
    return np.array([10 * (s[1] - s[0]), s[0] * (28 - s[2]) - s[1], s[0] * s[1] - 8 / 3 * s[2]])


# ------------------------------------------------------------------ three bodies: Burrau's 3-4-5 problem, let go at rest
def three_bodies(secs, n):
    from scipy.integrate import solve_ivp
    m = np.array([3.0, 4, 5])

    def f(_, s):
        p, a = s[:6].reshape(3, 2), np.zeros((3, 2))
        for i in range(3):
            for j in range(3):
                if i != j:
                    d = p[j] - p[i]
                    a[i] += m[j] * d / (d @ d) ** 1.5
        return np.concatenate([s[6:], a.ravel()])
    s = solve_ivp(f, (0, secs), [1, 3, -2, -1, 1, -1] + [0] * 6, "DOP853", np.linspace(0, secs, n), rtol=1e-12, atol=1e-12)
    return s.y[:6].T.reshape(n, 3, 2)


# ------------------------------------------------------------------ one-line rules that split: rabbits, and a sine curve
def splits(f, df, first, second, count):
    """Where a rule x -> f(r, x) with its top at x = 0.5 starts to repeat every 2, 4, 8...: the slope of the 2^k step rule
    along its cycle is -1 there. df is the slope of f. first and second: between which r the first two splits are."""
    from scipy.optimize import brentq

    def slope(r, p):
        x = 0.5
        for _ in range(4096):
            x = f(r, x)
        for _ in range(40):                                       # the exact cycle, by Newton's method
            y, d = x, 1.0
            for _ in range(p):
                d *= df(r, y)
                y = f(r, y)
            x -= (y - x) / (d - 1)
        return d
    out = []
    for k in range(count):
        if k < 2:
            a, b = (first, second)[k]
        else:
            g = (out[-1] - out[-2]) / 4.669
            a, b = out[-1] + 0.7 * g, out[-1] + 1.2 * g
        out.append(brentq(lambda r: slope(r, 2 ** k) + 1, a, b, xtol=1e-13))
    return out
