"""Arnold's cat map: a serious maths Short with no narrator and no people. A cat is scrambled into static, and comes back.

    .venv/bin/python tools/cat_map.py out.mp4             the whole video
    .venv/bin/python tools/cat_map.py --sheet sheet.jpg   one small picture for every 1.1 seconds
    .venv/bin/python tools/cat_map.py --thumbnail out.jpg
    .venv/bin/python tools/cat_map.py --check             tests every claim made on the screen

Everything drawn is calculated:
    the map       (x, y) -> (2x + y, x + y) mod 1, on pixels mod N. V. Arnold and A. Avez, 1967 (Arnold drew a cat)
    as two moves  slide every column up by x, then slide every row right by y; that is how the picture flows between steps
    N = 360       every pixel is back after exactly 60 steps and not before; the length of every pixel's own loop divides 60
    the ghosts    at 12, 24, 36 and 48 steps the map is nearly the plain one, so faint copies of the cat show. Nothing is added
    the graph     steps needed for N = 2 to 1000, found by trying. Never more than 3N: Dyson and Falk, "Period of a discrete cat
                  mapping", American Mathematical Monthly 99 (1992)
A picture with infinitely fine detail would never come back (the map is mixing): it returns because pixels are finite.
The cat is drawn in cat_picture.py, so it is our own.
"""
import functools
import os
import sys

import numpy as np
import skia
from PIL import Image

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import short_kit as K
from cat_picture import cat
from piston_function import AMB, BG, GREY, ICE, MID, ROSE, WHITE, Ink, ease, fill, image, lerp, pen, serif, window

N, HOME = 360, 60
TOP, SIDE = 330, 1080                                             # the picture fills the width, 3 screen pixels to one of its own
WORDS, LOW = 225, 1500                                            # heights of the line above and the line below
MAP = r"(x,\,y)\ \to\ (2x+y,\ x+y)\ \mathrm{mod}\ 1"
NEAR = skia.SamplingOptions(skia.FilterMode.kNearest)
SMOOTH = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
Y, X = np.mgrid[0:N, 0:N]                                         # y counts upwards


# ------------------------------------------------------------------ the maths
def power(k, n):
    """The map done k times, mod n."""
    a, b, c, d = 1 % n, 0, 0, 1 % n
    for _ in range(k):
        a, b, c, d = (2 * a + c) % n, (2 * b + d) % n, (a + c) % n, (b + d) % n
    return a, b, c, d


def period(n):
    a, b, c, d, k = 2 % n, 1 % n, 1 % n, 1 % n, 1
    while (a, b, c, d) != (1 % n, 0, 0, 1 % n):
        a, b, c, d, k = (2 * a + c) % n, (2 * b + d) % n, (a + c) % n, (b + d) % n, k + 1
    return k


def loop(x, y, n=N):
    out = [(x, y)]
    while True:
        x, y = (2 * x + y) % n, (x + y) % n
        if (x, y) == out[0]:
            return out
        out.append((x, y))


@functools.lru_cache(1)
def original():
    return cat(N)[::-1]                                           # row 0 at the bottom


@functools.lru_cache(4)
def scrambled(k):
    a, b, c, d = power(k % HOME, N)                               # undoing [[a, b], [c, d]] is [[d, -b], [-c, a]]
    return original()[(a * Y - c * X) % N, (d * X - b * Y) % N]


def flowing(s):
    """The picture after s steps; between two whole numbers the columns are sliding up, then the rows right."""
    k = int(s + 1e-6)
    f, v = max(0.0, s - k), scrambled(k)
    if f > 1e-4:
        up, right = min(1, f * 2), max(0, f * 2 - 1)
        if right > 0:
            x = (X - np.rint(right * Y).astype(int)) % N          # last move first, as we look up where each pixel came from
            v = v[(Y - x) % N, x]
        else:
            v = v[(Y - np.rint(up * X).astype(int)) % N, X]
    return v


def order(k):
    """How far apart two neighbours can still be found, 0 (static) to 1 (the cat): the shortest vector of the map's lattice."""
    a, b, c, d = power(k % HOME, N)
    near = min(np.hypot((a * i + b * j + N // 2) % N - N // 2, (c * i + d * j + N // 2) % N - N // 2) * np.hypot(i, j)
               for i in range(-6, 7) for j in range(-6, 7) if i or j)
    return float(np.clip(1 - np.log(near) / np.log(60), 0, 1))


# ------------------------------------------------------------------ when each step happens
def times(start, first, secs):
    """[(when it begins, how long it takes, which step it completes)] and the time after the last. secs(k) -> (move, rest)."""
    out, t = [], start
    for k in range(first, HOME + 1):
        q = secs(k)
        if q is None:
            break
        out.append((t, q[0], k))
        t += sum(q)
    return out, t


def at(steps, t):
    s = steps[0][2] - 1
    for a, d, k in steps:
        if t >= a:
            s = k - 1 + ease(t, a, d)
    return s


def run_speed(k):
    ghost = (k + 6) % 12 - 6                                      # -1 is the step before a ghost
    if k > 55:
        return {56: (0.24, 0), 57: (0.30, 0), 58: (0.38, 0), 59: (0.5, 0.05), 60: (0.8, 0)}[k]
    if ghost == 0:
        return (0.42, 1.25) if k == 12 else (0.25, 0.30)
    if k in (11, 13):
        return 0.3, 0
    return (0.16 if abs(ghost) < 3 else 0.105), 0


class Film(K.Serious):
    # no narrator: each part is only a name and how many seconds it lasts
    SCRIPT = [("hook", "", 3.6), ("rule", "", 7.6), ("again", "", 5.6), ("loops", "", 8.6), ("run", "", 12.2), ("home", "", 2.8), ("graph", "", 5.8), ("end", "", 1.0)]
    SCENES = [("hook", 0, "film")]
    START, MASTER, CRF, RATE = 0.0, "loudnorm=I=-19:TP=-2", 20, 22

    def speak(self):
        self.tails = {q[0]: 0 for q in self.lines}
        return {q[0]: np.zeros(0) for q in self.lines}, {q[0]: [] for q in self.lines}

    def __init__(self):
        self.runs, stop = times(0, 8, run_speed)
        self.SCRIPT = [(a, b, stop + 0.1 if a == "run" else c) for a, b, c in self.SCRIPT]
        super().__init__()
        self.clips = {}
        self.runs, _ = times(self.S["run"] + 0.1, 8, run_speed)
        self.hooks, _ = times(0.45, 1, lambda k: (0.42 - 0.03 * k, 0) if k < 8 else None)
        self.more, _ = times(self.S["again"] + 0.1, 2, lambda k: {2: (0.75, 0.2), 3: (0.65, 0.15), 4: (0.5, 0.1), 5: (0.4, 0.05), 6: (0.35, 0), 7: (0.35, 0)}.get(k))
        self.found = [(n, period(n)) for n in range(2, 1001)]
        self.trails = [(loop(144, 216), AMB), (loop(200, 120), ICE), (loop(97, 251), ROSE)]

    # ---- pictures
    def show(self, ink, v, a=1.0, glow=0.10):
        img = image(v[::-1])
        for c, g in ((ink.c, 1), (ink.q, glow)):
            c.drawImageRect(img, skia.Rect.MakeXYWH(0, TOP, SIDE, SIDE), NEAR if g == 1 else SMOOTH, skia.Paint(Color=skia.Color(255, 255, 255, int(255 * a * g))))

    def count(self, ink, k, a=1.0, col=WHITE):
        ink.text("%d" % k, MID, LOW + 12, 150, col, a)
        ink.text("scramble" if k == 1 else "scrambles", MID, LOW + 118, 56, GREY, a)

    def film(self, ink, u, t):
        S = self.S
        fade = lambda name, d=0.45: ease(t, S[name] - d / 2, d)
        # ---- the hook, and the last second, which turns into the first
        h, e = 1 - fade("rule"), fade("end", 0.8)
        for a, back in ((h, False), (e, True)):
            if a > 0:
                s = 0 if back else at(self.hooks, t)
                if not back:
                    self.show(ink, flowing(s), a)
                ink.text("Scramble this cat 60 times…", MID, WORDS, 76, WHITE, a)
                ink.text("…and it comes back.", MID, LOW + 20, 76, AMB, a if back else a * ease(t, 2.0, 0.5))
        if S["rule"] - 0.3 < t < S["again"] + 0.1:
            self.rule(ink, t - S["rule"], fade("rule"))
        if S["again"] <= t < S["loops"] + 0.3:
            s = at(self.more, t)
            out = 1 - fade("loops")
            self.show(ink, flowing(s))
            self.count(ink, int(s + 0.5), out)
            ink.text("Do it again.", MID, WORDS, 80, WHITE, window(t, S["again"] + 0.2, S["again"] + 2.6))
            ink.text("It looks like random static.", MID, WORDS, 76, WHITE, ease(t, S["again"] + 3.3, 0.5) * out)
        if S["loops"] - 0.3 < t < S["run"] + 0.3:
            self.loops(ink, t - S["loops"], fade("loops"), 1 - fade("run"))
        if t >= S["run"] - 0.25 and t < S["graph"] + 0.3:
            s = at(self.runs, t)
            out = 1 - fade("graph")
            if t >= S["run"]:
                self.show(ink, flowing(s), out)
            k = int(s + 0.5)
            home = ease(t, S["home"] - 0.15, 0.4)
            self.count(ink, k, fade("run") * out, K.V.CREAM if k < 60 else AMB)
            g = self.runs[4]                                      # step 12
            ink.text("Now watch.", MID, WORDS, 80, WHITE, window(t, S["run"], g[0] + 0.1))
            ink.text("Ghosts of the cat.", MID, WORDS, 80, WHITE, window(t, g[0] + 0.45, g[0] + 2.1))
            ink.text("Every pixel is home.", MID, WORDS, 80, WHITE, home * out)
        elif t >= S["graph"] + 0.3 and e > 0:
            self.show(ink, original(), e)
        if S["graph"] - 0.3 < t and e < 1:
            self.graph(ink, t - S["graph"], fade("graph") * (1 - e))

    def rule(self, ink, t, a):
        """Lean it up, lean it right, cut along the squares, stack the pieces."""
        z = ease(t, 0.1, 0.8) * (1 - ease(t, 6.1, 0.9))           # 1 = zoomed out
        size = lerp(SIDE, 330, z)
        ox, oy = lerp(0, 45, z), lerp(TOP + SIDE, 1200, z)
        up, right = ease(t, 1.0, 0.9), ease(t, 1.9, 1.0)
        cut, apart, back = ease(t, 3.3, 0.5), ease(t, 3.6, 0.5), ease(t, 4.7, 1.1)
        apart *= 1 - back
        img = self.smooth()
        # picture (x right, y up, 0 to 1) -> screen, by (x, y) -> (x, y + up x) -> (x + right y, y)
        m = skia.Matrix.MakeAll(size * (1 + right * up), size * right, ox, -size * up, -size, oy, 0, 0, 1)
        pre = skia.Matrix.MakeAll(1 / N, 0, 0, 0, -1 / N, 1, 0, 0, 1)
        q = skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, int(255 * a)))
        if t > 6.98:
            self.show(ink, scrambled(1), a)
        else:
            whole = cut <= 0
            for i, j in [(0, 0)] if whole else [(2, 1), (1, 1), (1, 0), (0, 0)]:
                for c in (ink.c,):
                    c.save()
                    if not whole:
                        c.translate((-i * back + (i - 1) * 0.05 * apart) * size, (j * back - (j - 0.5) * 0.12 * apart) * size)
                        c.clipRect(skia.Rect.MakeLTRB(ox + i * size, oy - (j + 1) * size, ox + (i + 1) * size, oy - j * size), False)
                    c.concat(m)
                    c.concat(pre)
                    c.drawImage(img, 0, 0, SMOOTH if z > 0.02 else NEAR, q)
                    c.restore()
        # the squares it is cut along
        g = ease(t, 0.7, 0.5) * (1 - ease(t, 5.7, 0.5)) * a
        for i in range(3):
            for j in range(2):
                k = g * (0.9 if (i, j) == (0, 0) else max(0.25, 0.9 * window(t, 3.3, 4.7)) * (1 - back))
                x, y = ox + i * size, oy - j * size
                if k > 0.01:
                    ink.line([(x, y), (x + size, y), (x + size, y - size), (x, y - size)], AMB if (i, j) == (0, 0) or cut > 0 else GREY, 3, k, 0.5, close=True)
        for words, b, c in (("Stretch.", 0.5, 3.2), ("Cut.", 3.35, 4.6), ("Put it back together.", 4.75, 7.5)):
            ink.text(words, MID, WORDS, 84, WHITE, window(t, b, c, 0.35) * a)
        ink.tex(MAP, MID, LOW + 20, 66, WHITE, a * ease(t, 1.2, 0.4) * (1 - ease(t, 7.1, 0.4)), ease(t, 1.2, 1.6))

    def smooth(self):
        if not hasattr(self, "_cat"):
            self._cat = image(original()[::-1])
        return self._cat

    def __getstate__(self):
        return {k: v for k, v in super().__getstate__().items() if k != "_cat"}

    def loops(self, ink, t, a, out):
        """Three pixels hop from place to place until each is back where it began."""
        self.show(ink, scrambled(7), 1, 0.05)
        shade = 0.80 * a * out
        ink.c.drawRect(skia.Rect.MakeXYWH(0, TOP, SIDE, SIDE), fill(BG, shade))
        place = lambda p: ((p[0] + 0.5) * SIDE / N, TOP + SIDE - (p[1] + 0.5) * SIDE / N)
        q = a * out
        for (path, col), (b, hop) in zip(self.trails, self.HOPS):
            s = min(len(path), max(0.0, (t - b) / hop))
            k = int(s)
            f = ease(s - k, 0, 0.8)
            seen = ease(t, b - 0.35, 0.3) * q
            if seen < 0.01:
                continue
            pts = [place(path[i % len(path)]) for i in range(k + 1)]
            nxt = place(path[(k + 1) % len(path)]) if k < len(path) else pts[-1]
            head = tuple(lerp(p, r, f) for p, r in zip(pts[-1], nxt))
            thin = len(path) > 20
            ink.line(pts + [head], col, 2 if thin else 3.5, seen * (0.45 if thin else 0.8), 0.4)
            for x, y in pts:
                ink.dot(x, y, 5 if thin else 8, col, seen, 0.4)
            done = ease(t, b + hop * len(path), 0.3)
            x, y = pts[0]
            ink.c.drawRect(skia.Rect.MakeXYWH(x - 17, y - 17, 34, 34), pen(WHITE, 4, seen))
            ink.dot(*head, 13 + 10 * done * (1 - ease(t, b + hop * len(path) + 0.3, 0.6)), WHITE, seen, 1)
        ink.text("Follow one pixel.", MID, WORDS, 80, WHITE, window(t, 0.35, 3.1) * q)
        ink.text("Every pixel runs in a loop.", MID, WORDS, 76, WHITE, window(t, 3.4, 6.5) * q)
        ink.text("Every loop fits into 60.", MID, WORDS, 80, WHITE, ease(t, 6.6, 0.4) * q)
        for i, ((path, col), (b, hop)) in enumerate(zip(self.trails, self.HOPS)):
            k = int(min(len(path), max(0, (t - b) / hop)))
            ink.text("%d" % k, 220 + 320 * i, LOW, 120, col, ease(t, b - 0.35, 0.3) * q)
            ink.text("hops", 220 + 320 * i, LOW + 92, 50, GREY, ease(t, b - 0.35, 0.3) * q)
    HOPS = [(0.8, 0.23), (3.4, 0.16), (4.6, 0.034)]               # when each one sets off, and seconds per hop

    def graph(self, ink, t, a):
        l, r, top, bot = 150, 1000, 480, 1330
        px, py = lambda n: l + n / 1000 * (r - l), lambda p: bot - p / 1600 * (bot - top)
        ink.line([(l, top), (l, bot), (r, bot)], GREY, 2.5, 0.7 * a, 0)
        for v in (500, 1000):
            ink.text("%d" % v, px(v), bot + 38, 38, GREY, a)
        for v in (500, 1000, 1500):
            ink.text("%d" % v, l - 16, py(v), 38, GREY, a, 1)
        ink.text("width of the picture, in pixels", (l + r) / 2, bot + 92, 44, GREY, a)
        ink.text("scrambles to come back", l + 26, top - 50, 44, GREY, a, 0)
        x = 1000 * ease(t, 0.3, 2.6)
        for n, p in self.found:
            if n < x:
                ink.dot(px(n), py(p), 3.4, ICE, a * (0.95 if x - n > 25 else 1), 0.5)
        k = ease(t, 2.9, 0.4) * a
        for n, col, y in ((360, AMB, 1500), (361, ROSE, 1590)):
            k = ease(t, 2.9 if n == 360 else 3.9, 0.4) * a
            p = dict(self.found)[n]
            ink.dot(px(n), py(p), 11, col, k, 1)
            ink.text("%d pixels wide:  %d scrambles" % (n, p), MID, y, 64, col, k)
        ink.text("Change the size, change the number.", MID, WORDS, 62, WHITE, a * ease(t, 0.2, 0.4))

    # ---- sound: a note for every step, high and clear when the cat shows, low and soft in the static
    def sounds(self, m):
        S = self.S
        scale = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]

        def note(t, k, g):
            o = order(k)
            m.add(t, m.tone(130.8 * 2 ** (scale[int(round(o * 10))] / 12) * 2, 0.9, 6, (1, 0.3, 0.08)), g * (0.45 + 0.55 * o))
        for steps, g in ((self.hooks, 0.10), (self.more, 0.11), (self.runs, 0.09)):
            for t, d, k in steps:
                note(t + d * 0.6, k, g)
        for t, g in ((S["rule"] + 1.0, 0.07), (S["rule"] + 1.9, 0.07), (S["rule"] + 4.8, 0.08), (S["again"] + 0.1, 0.05)):
            m.whoosh(t, g)
        m.add(S["rule"] + 3.4, m.tone(1568, 0.25, 22, (1, 0.5, 0.4)), 0.07)
        for i, ((path, _), (b, hop)) in enumerate(zip(self.trails, self.HOPS)):
            for k in range(len(path) + 1):
                if i < 2 or k % 3 == 0:
                    m.add(S["loops"] + b + k * hop, m.tone(261.6 * 2 ** (scale[2 * i + (path[k % len(path)][1] * 5 // N)] / 12), 0.4, 11), 0.075 if i < 2 else 0.045)
        for f in (261.6, 329.6, 392.0, 523.3, 784.0):
            m.add(S["home"] - 0.1, m.tone(f, 3.2, 1.5, (1, 0.3, 0.1)), 0.075)
        for n, t in ((360, 2.9), (361, 3.9)):
            m.add(S["graph"] + t, m.tone(523.3 if n == 360 else 440, 0.9, 5), 0.1)
        m.add(S["graph"] + 0.3, m.noise(2.6, 400, 3000), 0.03)

    def sheet(self, out):
        ts = np.arange(0, self.dur, 1.1)
        page = Image.new("RGB", (10 * 216, -(-len(ts) // 10) * 384))
        for i, t in enumerate(ts):
            page.paste(Image.fromarray(self.picture(float(t))).resize((212, 377)), (i % 10 * 216, i // 10 * 384))
        page.save(out, quality=88)

    def thumbnail(self, out):
        ink = Ink()
        ink.begin()
        v = scrambled(0).copy()
        side = X + 0.25 * (Y - N / 2) > N * 0.5
        v[side] = scrambled(7)[side]
        self.show(ink, v, 1, 0.3)
        x = lambda y: (N * 0.5 - 0.25 * (y - N / 2)) * 3
        ink.line([(x(0), TOP + SIDE), (x(N), TOP)], WHITE, 7, 1, 0.8)
        ink.end()
        for s, y, size, col in (("Scrambled", 245, 185, WHITE), ("It comes back", 1610, 160, AMB)):
            f = serif(size)
            x0 = MID - f.measureText(s) / 2
            ink.c.drawString(s, x0, y, f, pen(BG, 24, 0.8))
            ink.c.drawString(s, x0, y, f, fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 93)


def check():
    ident = np.array([scrambled(k + 1)[(X + Y) % N, (2 * X + Y) % N] == scrambled(k)[Y, X] for k in range(HOME)])
    assert ident.all(), "each picture is the map of the one before"
    a, b, c, d = power(HOME, N)
    assert (a, b, c, d) == (1, 0, 0, 1) and all(power(k, N) != (1, 0, 0, 1) for k in range(1, HOME))
    v = original()
    for _ in range(HOME):                                         # by hand, without the shortcut above
        w = np.empty_like(v)
        w[(X + Y) % N, (2 * X + Y) % N] = v
        v = w
    assert (v == original()).all()
    assert all((flowing(k + 0.99999) == scrambled(k + 1)).all() for k in range(HOME)), "the flow ends on the next step"
    seen = np.zeros((N, N), bool)
    lengths = {}
    for y in range(N):
        for x in range(N):
            if not seen[y, x]:
                p = loop(x, y)
                for q in p:
                    seen[q[1], q[0]] = True
                lengths[len(p)] = lengths.get(len(p), 0) + 1
    assert all(HOME % n == 0 for n in lengths)
    f = Film()
    assert all(p <= 3 * n for n, p in f.found)
    print("all true. loops by length:", dict(sorted(lengths.items())), "shown:", [len(p) for p, _ in f.trails], "361:", period(361))


if __name__ == "__main__":
    check() if "--check" in sys.argv else Film.main()
