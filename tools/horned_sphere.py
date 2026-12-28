"""Alexander's horned sphere without a word spoken: a 1080x1920, 60 fps maths Short in the serious style, no people, no narrator.

    python tools/horned_sphere.py out.mp4                  the whole video
    python tools/horned_sphere.py --stills 2,9.5,20 dir    a few frames, by seconds
    python tools/horned_sphere.py --thumbnail thumb.jpg

Needs two more packages than shorts_setup.sh installs: uv pip install --python .venv/bin/python embreex scikit-image

The shape is real 3D (horned_shape.py), with 10 generations of horns where the camera goes. The light on it is calculated once
and kept in shorts_work/horned_sphere (about three minutes the first time).

The maths, checked (J. W. Alexander, "An example of a simply connected surface bounding a region which is not simply
connected", PNAS 10, 1924, 8-10; Wikipedia "Alexander horned sphere"):
- The limit is a true sphere: a ball bent without tearing, that never touches itself. The horns close in on a Cantor set of points.
- Outside it is not like the outside of a ball: a loop round a horn can't be shrunk to a point (pi_1 is not trivial).
- After any finite number of steps the shape is still an ordinary ball outside too, so a way off exists. Only the limit traps it.
- The loop may slide over the whole tangle to the other horn, and it does so here. That is allowed; coming off is not.
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
import skia

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import horned_shape as H
import short_kit as K
from piston_function import AMB, BG, ICE, MID, PI, WHITE, arr, ease, fill, lerp, mix, pen, serif, window

LAST, DEEP, KEYS, STEPS = 10, 6, 9, 32                                       # generations of horns; how deep away from the camera's path; steps of light and of growing
MESHES = {"root": 0.045, 0: 0.018, 1: 0.035, 2: 0.06, 3: 0.09}
HUES = np.array([arr(x) for x in (0x2F6FB0, 0x4C9BD8, 0x86CDF0, 0xCFE6F5, 0xB3A4EE, 0x6C78DC)], float)   # one for every generation, then round again
WORK = os.path.join(K.ROOT, "shorts_work", "horned_sphere")


# ------------------------------------------------------------------ all the copies, and the light on them
def tree():
    """[(generation, how far from the camera's path, place)]. The camera's path always takes the first side."""
    out, todo = [], [(H.FIRST, 0, True)]
    for lev in range(1, LAST + 1):
        new = []
        for gap, lead, on in todo:
            for s in (0, 1):
                on2 = on and s == 0
                lead2 = lev if on2 else lead
                n = H.side(gap, s)
                if lev - lead2 <= DEEP:
                    out.append((lev, lev - lead2, n))
                    new.append((H.child(n), lead2, on2))
        todo = new
    return out


class Shape:
    def __init__(self):
        path = os.path.join(WORK, "shape.npy")
        self.nodes = [(0, 0, (np.zeros(3), np.eye(3), 1.0))] + tree()
        if not os.path.exists(path):
            os.makedirs(WORK, exist_ok=True)
            print("making the shape and its light (once)...", flush=True)
            self.mesh = {k: H.root_mesh(h) if k == "root" else H.sprout_mesh(h) for k, h in MESHES.items()}
            Shape.now = self
            jobs = [(k, i) for k in MESHES for i in range(STEPS)]
            with Pool(4) as pool:
                got = pool.map(_shorter, jobs, 1)
            for j, m in enumerate(self.mesh.values()):
                m.steps = got[j * STEPS:(j + 1) * STEPS] + [(m.V.astype(np.float32), m.N.astype(np.float32))]
            with Pool(4) as pool:
                got = pool.map(_bake, [(g, k) for g in range(LAST + 1) for k in range(KEYS)], 1)
            keep = {q: v for q, v in zip([(g, k) for g in range(LAST + 1) for k in range(KEYS)], got)}
            np.save(path, np.array([{"mesh": self.mesh, "light": keep}], object), allow_pickle=True)
        d = np.load(path, allow_pickle=True)[0]
        self.mesh, self.lit = d["mesh"], d["light"]
        self.mine = [np.arange(1)]
        for m in self.mesh.values():
            f = H.smooth(m.u * 2.6)[:, None]
            m.blend = np.where(m.u[:, None] <= 0, 0, f)
        self.cache = {}

    def kind(self, i):
        lev, d, _ = self.nodes[i]
        return "root" if lev == 0 else 0 if d <= 1 and lev <= LAST - 1 else 1 if d == 2 else 2 if d == 3 else 3

    def grown(self, kind, g):
        key = (kind, round(g, 5))
        if key not in self.cache:
            if len(self.cache) > 12:
                self.cache.clear()
            self.cache[key] = self.mesh[kind].grow(g)
        return self.cache[key]

    @staticmethod
    def baked(stage, lev):
        """Which nodes get new light while generation `stage` grows."""
        return lev >= stage - 2 or stage <= 3

    def bake(self, stage, key):
        g = key / (KEYS - 1)
        Vs, Ns, Fs, Z, want, o, spans = [], [], [], [], [], 0, []
        for i, (lev, _, n) in enumerate(self.nodes):
            if lev > stage:
                continue
            m = self.mesh[self.kind(i)]
            P, N = m.grow(g if lev == stage else 1.0)
            Vs.append(H.point(n, P))
            Ns.append(N @ n[1].T)
            Fs.append(m.F + o)
            Z.append(np.full(len(P), n[2]))
            want.append(np.full(len(P), self.baked(stage, lev)))
            if self.baked(stage, lev):
                spans.append((i, len(P)))
            o += len(P)
        V, N, F, Z, want = map(np.concatenate, (Vs, Ns, Fs, Z, want))
        ao, sun = H.light(V, F, V[want], N[want], Z[want])
        L = np.stack([ao, sun], -1).astype(np.float32)
        out, a = {}, 0
        for i, k in spans:
            m, lev = self.mesh[self.kind(i)], self.nodes[i][0]
            inside = (m.u > 0.99) & (lev < stage) & (m.o[:, 0] > -0.02)
            out[i] = np.round(H.soften(L[a:a + k].copy(), m.F, ~inside, 5 if self.kind(i) in ("root", 0) else 2) * 255).astype(np.uint8)
            a += k
        return out

    def light(self, i, stage, g):
        lev = self.nodes[i][0]
        if not self.baked(stage, lev):
            stage, g = max(3, lev + 2), 1.0
        x = g * (KEYS - 1)
        a = min(int(x), KEYS - 2)
        A, B = self.lit[(stage, a)][i], self.lit[(stage, a + 1)][i]
        return (A * (1 - (x - a)) + B * (x - a)) / 255

    def draw(self, view, G, extra=(), fog=0.35):
        """G: 0 a plain ball, 1 two horns, 2 split once, ... LAST + 1 everything. extra: [(points, faces out, triangles, colour)]."""
        G = min(max(G, 0), LAST + 1 - 1e-6)
        stage = int(G)
        g = G - stage
        g = g * g * (3 - 2 * g)
        if stage and g < 1e-4:
            stage, g = stage - 1, 1.0
        X, Nn, F, A, C, o = [], [], [], [], [], 0
        for i, (lev, _, n) in enumerate(self.nodes):
            if lev > stage:
                break
            size = n[2]
            if lev:
                x, y, w = view.project(n[0][None])[0] / [2, 2, 1]
                r = 1.75 * size * view.px * abs(w)
                if r < 0.5 or w < 0 and size * 3 < view.D or w > 0 and (x < -r or x > view.w + r or y < -r or y > view.h + r):
                    continue
            m = self.mesh[self.kind(i)]
            P, N = self.grown(self.kind(i), g if lev == stage else 1.0)
            X.append(H.point(n, P))
            Nn.append(N @ n[1].T)
            F.append(m.F + o)
            o += len(P)
            q = self.light(i, stage, g)
            A.append(np.c_[q, np.zeros(len(q))])
            c0, c1 = HUES[max(lev - 1, 0) % len(HUES)], HUES[lev % len(HUES)]
            C.append(c0 + (c1 - c0) * (m.blend if lev else 0 * m.blend))
        for P, N, T, col in extra:
            X.append(P)
            Nn.append(N)
            F.append((T + o).astype(np.int32))
            o += len(P)
            A.append(np.tile([1.0, 1, 1], (len(P), 1)))
            C.append(np.tile(arr(col).astype(float), (len(P), 1)))
        X, Nn, F, A, C = map(np.concatenate, (X, Nn, F, A, C))
        return view.draw(X, Nn, F, A, C, fog)


def _shorter(job):
    return Shape.now.mesh[job[0]].shorter(job[1] / STEPS)


def _bake(job):
    return Shape.now.bake(*job)


# ------------------------------------------------------------------ the string
def string(centre, axis, r, now, thick=0.055, n=110, k=12):
    """A closed loop of string round the line through centre along axis."""
    axis = H.unit(axis)
    x, y = (q[0] for q in H.basis(axis[None]))
    a = np.arange(n) * 2 * PI / n
    R = r * (1 + 0.012 * np.sin(3 * a + now * 2))
    lift = 0.03 * min(r, 1) * np.sin(2 * a + now * 1.6)
    ring = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y
    P = centre + R[:, None] * ring + lift[:, None] * axis
    b = np.arange(k) * 2 * PI / k
    thick = min(thick, r * 0.6 + 0.004)
    N = np.cos(b)[None, :, None] * ring[:, None] + np.sin(b)[None, :, None] * axis
    V = (P[:, None] + thick * N).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n), np.arange(k), indexing="ij")
    q = lambda u, v: (u % n) * k + v % k
    T = np.concatenate([np.stack([q(i, j), q(i + 1, j), q(i + 1, j + 1)], -1).reshape(-1, 3), np.stack([q(i, j), q(i + 1, j + 1), q(i, j + 1)], -1).reshape(-1, 3)])
    N = N.reshape(-1, 3)
    f = np.cross(V[T[0, 1]] - V[T[0, 0]], V[T[0, 2]] - V[T[0, 0]])
    return V, N, T if f @ N[T[0, 0]] > 0 else T[:, ::-1], AMB


def round_tangle():
    """How wide a loop has to be to pass over the first pair of links, for every x from -1.5 to 1.5."""
    m = H.sprout_mesh(0.06)
    P = np.concatenate([H.point(H.side(H.FIRST, s), m.V) for s in (0, 1)])
    x, r = np.linspace(-H.HALF, H.HALF, 121), np.hypot(P[:, 1], P[:, 2])
    w = np.array([r[np.abs(P[:, 0] - q) < 0.16].max() for q in x]) + 0.10
    w = np.convolve(np.pad(w, 6, "edge"), np.ones(13) / 13, "valid")
    return x, w


# ------------------------------------------------------------------ the video
HOOK, BACK, BALL, HORNS, SPLIT, AGAIN, MORE, EVER, OUT, STILL = 0, 3.3, 5.3, 6.5, 8.7, 11.4, 13.4, 15.2, 21.4, 23.9
LOOP1, LOOP2, LOOP3, SNAG, NEVER, FINITE, END, STOP = 26.4, 30.0, 34.0, 36.6, 39.2, 41.6, 45.6, 50.4
WHOLE, MIDDLE = 139, np.array([0, -2.3, 0])
CY = 660
AZ, EL = 0.75, 0.3                                                # from here the camera's path is clear all the way in


def knots(t, *pairs):
    """Smooth steps: (when, how long, new value)... after a first value."""
    v = pairs[0]
    for a, d, w in pairs[1:]:
        v = v + (w - v) * ease(t, a, d)
    return v


class Film(K.Serious):
    START = STOP
    MASTER = "loudnorm=I=-20:TP=-2"                               # quiet: there is no voice to sit under
    CRF, RATE = 18, 16

    def __init__(self):
        super().__init__()
        self.dur = STOP
        self.cuts = [(HOOK, LOOP1, "build"), (LOOP1, LOOP2, "loop_ball"), (LOOP2, LOOP3, "loop_horns"), (LOOP3, STOP, "loop_all")]
        self.shape = Shape()
        self.wide = round_tangle()
        p = H.FIRST
        for _ in range(40):
            p = H.child(H.side(p, 0))
        self.limit = p[0]

    def __getstate__(self):
        return {k: v for k, v in super().__getstate__().items() if k not in ("view", "shape")}

    def __setstate__(self, d):
        self.__dict__.update(d)

    def show(self, ink, G, mid, az, el, px, extra=(), cy=CY):
        if not hasattr(self, "shape"):
            self.shape = Shape()
        if not hasattr(self, "view"):
            self.view = H.View(1080, 1920)
        self.view.aim(mid, H.camera(az, el), px, cy=cy)
        im = skia.Image.fromarray(self.shape.draw(self.view, G, extra), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType, copy=True)
        ink.c.drawImage(im, 0, 0)
        for V, N, T, col in extra:                                # the string glows
            q = self.view.project(V[::12]) / [2, 2, 1]
            ink.q.drawPath(K_poly(q[:, :2]), pen(col, 13, 0.32))

    def say(self, ink, a, b, s, y=1430, size=72, col=WHITE):
        k = window(self.now, a + 0.15, b - 0.05, 0.35) if a > 0 else 1 - ease(self.now, b - 0.3, 0.35)
        if k < 0.01:
            return
        f = serif(size)
        size = min(size, size * 960 / f.measureText(s))
        ink.text(s, MID, y, size, col, k)

    def shadow(self, ink, k):
        """Darkens the bottom, so words can be read over the horns."""
        if k > 0.01:
            c = lambda a: skia.Color4f.FromColor((int(255 * a) << 24) | BG)
            g = skia.GradientShader.MakeLinear([(0, 1130), (0, 1400)], [c(0), c(0.86 * k)])
            ink.c.drawRect(skia.Rect.MakeLTRB(0, 1130, 1080, 1920), skia.Paint(Shader=g))

    # ---- what it is, how it is made, and how deep it goes
    def build(self, ink, u, t):
        G = LAST + 1 if t < BACK else lerp(8.0, 0.0, min(1, (t - BACK) / 1.8) ** 0.8)
        if t > BALL:
            G = ease(t, HORNS, 1.7) + ease(t, SPLIT + 0.5, 1.7) + ease(t, AGAIN, 1.6) + ease(t, MORE, 1.4)
            if t > EVER - 0.2:
                G += np.clip((t - EVER + 0.1) / 0.8, 0, LAST - 3)
        depth = knots(t, -1.0, (SPLIT - 0.1, 1.5, 0.0), (AGAIN - 0.2, 1.7, 0.85), (MORE - 0.2, 1.5, 1.8))
        if t > EVER - 0.5:
            x = t - EVER + 0.5                                    # speeds up, then a steady dive
            depth += 1.12 * (x * x / 2 if x < 1 else x - 0.5)
        far = ease(t, OUT, 2.1)
        close = min(1, depth + 1)
        full = depth >= 0
        px = WHOLE * (330 / WHOLE) ** (depth + 1) if not full else 330 * H.S ** -depth
        # towards the first gap, then towards the one point the camera falls into
        mid = MIDDLE * (1 - close) + self.limit * (1 - H.S ** max(0, depth)) if not full else self.limit * (1 - H.S ** depth)
        if far > 0:
            px = math.exp(lerp(math.log(px), math.log(WHOLE), far))
            k = min(1, max(0, math.log(px / WHOLE) / math.log(330 / WHOLE)))
            mid = self.limit * (1 - 330 / px) if px > 330 else MIDDLE * (1 - k)      # the same way back as it came in
        az = knots(t, 0.0, (SPLIT - 0.2, 2.4, AZ), (OUT + 0.4, 2.0, 0.15)) + (-0.42 + 0.115 * t) * (1 - ease(t, BALL, 3.2)) + 0.12 * max(0, t - OUT - 1.0)
        el = knots(t, 0.16, (SPLIT, 2.0, EL), (OUT + 0.3, 1.8, 0.16))
        px *= 1 + 0.09 * ease(t, -1.5, 5) * (1 - ease(t, BACK, 1.6))
        self.show(ink, G if t < OUT else LAST + 1, mid, az, el, px, cy=lerp(CY, 700, close * (1 - far)))
        self.shadow(ink, ease(t, SPLIT, 1.5) * (1 - ease(t, OUT + 1.3, 0.8)))
        self.say(ink, 0, BACK + 0.2, "This is a sphere.", size=92)
        self.say(ink, BACK + 0.3, BALL + 0.1, "Watch how it is made.")
        self.say(ink, BALL, HORNS, "Start with a ball.")
        self.say(ink, HORNS, SPLIT, "Pull out two horns.")
        self.say(ink, SPLIT, AGAIN - 0.1, "Split each tip, and almost link them.")
        self.say(ink, AGAIN - 0.1, MORE - 0.1, "Do it again.")
        self.say(ink, MORE - 0.1, EVER, "And again.")
        self.say(ink, EVER, OUT + 0.2, "Forever.", col=AMB, size=84)
        self.say(ink, OUT + 0.5, STILL, "It never tears. It never touches itself.")
        self.say(ink, STILL, LOOP1 + 0.2, "So it is still a sphere.")
        # how many tips there are now
        n = int(np.clip(math.floor(G + 0.35), 1, LAST + 1))
        ink.tex(r"%s\ \mathrm{tips}" % format(2 ** n, ",").replace(",", "{,}"), MID, 1545, 58, mix(WHITE, ICE, 0.7), window(t, HORNS + 0.7, EVER + 5.2, 0.4))

    # ---- a loop of string round a plain ball
    def loop_ball(self, ink, u, t):
        c = np.array([0, H.BALL_Y, 0])
        k = ease(t, 0.7, 2.1)
        a = lerp(-0.12, PI / 2, k)                                # up the ball, always just touching it
        tilt = H.unit([0.16 * (1 - k), 1, 0.10 * (1 - k)])
        r = max(0.0, (H.BALL + 0.06) * math.cos(a)) * (1 - ease(t, 2.5, 0.4))
        off = 0.25 * ease(t, 2.2, 0.7)
        s = [string(c + tilt * ((H.BALL + 0.06) * math.sin(a) + off), tilt, r, self.now)] if r > 0.012 else []
        self.show(ink, 0, c + [0, 0.25, 0], 0.3 + 0.05 * t, 0.34, 190, s)
        self.say(ink, LOOP1, LOOP2 + 0.1, "On a ball, any loop slips off.")

    def on_horn(self, u, left=False, room=0.10):
        """Round a big horn, a part u of the way to its tip."""
        c, T, _, r = (q[0] for q in H.ROOT.at(np.array([u])))
        m = np.array([-1.0 if left else 1.0, 1, 1])
        return c * m, T * m, r + room

    # ---- round one of two horns: off through the gap
    def loop_horns(self, ink, u, t):
        k = ease(t, 0.6, 1.7)
        c, T, r = self.on_horn(lerp(0.42, 1.0, k))
        g = ease(t, 2.0, 1.1)
        c = c + np.array([-1.45, 0, 0]) * g
        r *= 1 - ease(t, 2.35, 0.75)
        s = [string(c, T, r, self.now)] if r > 0.012 else []
        self.show(ink, 1, MIDDLE, 0.22 + 0.05 * t, 0.2, WHOLE, s)
        self.say(ink, LOOP2, LOOP3 + 0.1, "Two horns: it slips out through the gap.")

    # ---- round a horn of the real thing: it can go across, never off
    def track(self, x):
        """x: 0.. 1 up the right horn, 1 .. 2 over the tangle, 2 .. 3 down the left horn."""
        w = lambda q: float(np.interp(q, *self.wide))
        if x <= 1 or x >= 2:
            left = x >= 2
            v = x if not left else 3 - x
            c, T, r = self.on_horn(lerp(0.42, 1.0, v), left)
            k = float(H.smooth((v - 0.93) / 0.07))
            return c, T * (-1 if left else 1), lerp(r, w(H.HALF), k)
        q = lerp(H.HALF, -H.HALF, x - 1)
        return np.array([q, 0, 0]), np.array([-1.0, 0, 0]), w(q)

    def loop_all(self, ink, u, t):
        s = self.now
        pull = 0.06 * (window(s, SNAG - 0.55, SNAG + 0.35, 0.3) + window(s, SNAG + 0.55, SNAG + 1.35, 0.3) + window(s, SNAG + 1.6, SNAG + 2.2, 0.25))
        x = knots(s, 0.0, (LOOP3 + 0.6, 1.8, 0.89)) + pull
        x = x + ease(s, NEVER, 2.6) * (2.45 - 0.89) - ease(s, FINITE + 0.9, 3.0) * 1.95
        close = ease(s, LOOP3 + 1.4, 1.6) * (1 - ease(s, FINITE + 1.0, 2.2))
        px = WHOLE * (212 / WHOLE) ** close
        mid = MIDDLE * (1 - close) + np.array([0, -0.75, 0]) * close
        # by the end the camera is back where the video began
        az = knots(s, 0.22 + 0.05 * t, (END - 0.6, STOP - END + 0.6, -0.42 - 0.02))
        gone = ease(s, STOP - 1.3, 0.8)                            # the string fades out for the last picture
        c, T, r = self.track(x)
        rope = [string(c, T, r, s, 0.055 * (1 - gone) + 1e-4)] if gone < 0.98 else []
        self.show(ink, LAST + 1, mid, az, knots(s, 0.2, (END - 0.4, 2.0, 0.16)), px * (1 + 0.09 * ease(s, END + 1, STOP - END) * 0.35), rope)
        self.shadow(ink, close)
        self.say(ink, LOOP3, SNAG - 0.1, "Now every horn, forever.")
        self.say(ink, SNAG - 0.1, NEVER, "The gap never opens. It snags.", col=AMB)
        self.say(ink, NEVER, FINITE, "It can cross over, but never come off.")
        self.say(ink, FINITE, FINITE + 2.0, "Stop at any step: there is a way out.")
        self.say(ink, FINITE + 2.0, END, "Never stop: there isn't.", col=AMB)
        k = window(s, END + 0.3, STOP - 0.35, 0.4)
        ink.tex(r"\pi_1(\mathrm{outside})\ \neq\ 0", MID, 1360, 74, AMB, k, ease(s, END + 0.3, 1.0))
        self.say(ink, END + 0.6, STOP - 0.3, "Alexander's horned sphere, 1924", 1480, 60)

    # ---- sound: calm music, soft notes when something happens
    def sounds(self, m):
        m.whoosh(BACK + 0.1, 0.10)
        m.whoosh(BACK + 1.0, 0.08)
        m.whoosh(OUT + 0.3, 0.12)
        m.whoosh(NEVER + 0.6, 0.07)
        notes = [(HORNS + 1.0, 392), (SPLIT + 1.6, 523.3), (AGAIN + 0.9, 587.3), (MORE + 0.8, 659.3)]
        notes += [(EVER + 0.4 + 0.8 * i, 784 * 2 ** (q / 12)) for i, q in enumerate((0, 2, 5, 7, 9, 12, 14))]
        notes += [(STILL + 0.4, 523.3), (LOOP1 + 2.7, 784), (LOOP2 + 2.8, 784), (END + 0.8, 659.3)]
        for t, hz in notes:
            m.add(t, m.tone(hz, 1.6, 3.2, (1, 0.3, 0.1)), 0.09)
        for t in (SNAG - 0.35, SNAG + 0.75, SNAG + 1.8):
            m.thud(t, 0.20, 95)

    def thumbnail(self, out):
        import piston_function as A
        ink = A.Ink()
        self.now = 1.0
        ink.begin()
        c, T, r = self.track(1.32)
        self.show(ink, LAST + 1, np.array([0, -2.2, 0]), 0.35, 0.22, 148, [string(c, T, r + 0.02, 1, 0.085)], cy=1050)
        ink.end()
        for s, y, size, col in (("This is", 215, 170, WHITE), ("a sphere.", 390, 190, WHITE), ("The string is stuck.", 1690, 104, AMB)):
            f = serif(size)
            x = MID - f.measureText(s) / 2
            ink.c.drawString(s, x, y, f, pen(BG, 26, 0.8))
            ink.c.drawString(s, x, y, f, fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 95)


def K_poly(p):
    from piston_function import poly
    return poly([(float(a), float(b)) for a, b in p], True)


if __name__ == "__main__":
    Film.main()
