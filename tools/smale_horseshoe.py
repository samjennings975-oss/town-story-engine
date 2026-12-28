"""Smale's horseshoe: a serious maths Short with no narrator and no people, only pictures and a few words.

    .venv/bin/python tools/smale_horseshoe.py out.mp4             the whole video
    .venv/bin/python tools/smale_horseshoe.py --sheet sheet.jpg   one small picture for every 1.2 seconds
    .venv/bin/python tools/smale_horseshoe.py --thumbnail out.jpg
    .venv/bin/python tools/smale_horseshoe.py --check             tests the maths below with numbers

Everything drawn is calculated from one map f of the plane:
    stretch     a square, 3.33 times taller and 0.3 times as wide, without bending
    fold        bent into a U and laid back over the square, so it crosses it in a left strip and a right strip
    pictures    every pixel is traced backwards through the move (and part of a move), so repeated folds are exact
    neighbours  while two points stay in the same strip, their up-down distance grows 3.33 times a move
    dust        what stays in the square for n moves forwards and n backwards is 4^n rectangles, area (0.6 * 0.6)^n -> 0;
                what stays for ever is a Cantor set: uncountably many points, no area
    coin        every endless list of left / right belongs to a point that visits the strips in that order
                (a list running both ways, past and future, belongs to exactly one). here() builds the point from the list
Sources: S. Smale, "Differentiable dynamical systems", Bull. AMS 73 (1967); Smale, "Finding a horseshoe on the beaches of Rio",
Math. Intelligencer 20 (1998), for the year 1960; Wikipedia "Horseshoe map"; thatsmaths.com, 21 August 2025.
"""
import math
import os
import sys

import numpy as np
import skia
from numba import njit
from PIL import Image

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import short_kit as K
from piston_function import AMB, BG, GREY, ICE, MID, PI, ROSE, WHITE, Ink, arr, ease, fill, image, lerp, pen, serif, window

A, R, E = 0.30, 0.27, 0.12                                        # width of the strip, radius of the bend, how far the legs stick out
LEG, ARC = 1 + 2 * E, PI * R
LONG = 2 * LEG + ARC                                              # how long the square becomes
SOFT = 0.25                                                       # what is outside the square gets squashed, so it never flies away
TOP, LOW, CY = 350, 1420, 885                                     # the part of the screen used for pictures


# ------------------------------------------------------------------ the map
def along(y, m=1.0):
    """How far along the strip a height ends up; m from 0 (nothing yet) to 1 (fully stretched)."""
    y = np.asarray(y, float)
    out = np.where(y > 1, LONG + SOFT * (1 - np.exp(-LONG * np.maximum(y - 1, 0) / SOFT)),
                   np.where(y < 0, -SOFT * (1 - np.exp(LONG * np.minimum(y, 0) / SOFT)), LONG * y))
    return (1 - m) * y + m * out


def pose(k):
    """Part of a move, k from 0 to 1 -> stretch, width, leg position, foot height, scale of the bend, angle of the bend."""
    m, b = ease(k, 0, 0.55), ease(k, 0.42, 0.58)
    return m, lerp(1, A, m), lerp(0.5, 0.5 - R, b), -E * b, lerp(1 / LONG, 1, m), max(1e-4, PI * b)


def move(p, k=1.0):
    """Where points (n x 2) are after part k of a move."""
    m, w, cx, y0, q, th = pose(k)
    p = np.asarray(p, float)
    u, s = (p[..., 0] - 0.5) * w, along(p[..., 1], m)
    s1, rho = LEG * q, ARC * q / th
    ph, d = np.clip((s - s1) / rho, 0, th), np.maximum(0, s - s1 - ARC * q)
    r = rho - u
    x = cx + rho - r * np.cos(ph) + d * np.sin(th)
    y = y0 + s1 + r * np.sin(ph) + d * np.cos(th)
    return np.stack([np.where(s < s1, cx + u, x), np.where(s < s1, y0 + s, y)], -1)


TABLE = np.linspace(-0.6, LONG + 0.6, 6001)
YS = np.concatenate([np.linspace(-3, 0, 6000, endpoint=False), np.linspace(0, 1, 50), np.linspace(1, 4, 6000)[1:]])


def undo_table(m):
    s = along(YS, m)
    keep = np.concatenate([[True], np.diff(np.maximum.accumulate(s)) > 1e-12])
    return np.interp(TABLE, s[keep], YS[keep], left=99, right=99)


FULL = undo_table(1.0)


@njit(cache=True, fastmath=True)
def back(X, Y, tab, w, cx, y0, q, th):
    """The point that this move puts at (X, Y); height 99 if there is none."""
    s1, rho = LEG * q, ARC * q / th
    u, s = X - cx, Y - y0
    if not (abs(u) <= w / 2 and s <= s1):
        dx, dy = X - cx - rho, Y - y0 - s1
        ph, r = math.atan2(dy, -dx), math.sqrt(dx * dx + dy * dy)
        u, s = rho - r, s1 + ph * rho
        if not (0 <= ph <= th and abs(u) <= w / 2):
            u = rho - (-dx * math.cos(th) + dy * math.sin(th))
            d = dx * math.sin(th) + dy * math.cos(th)
            s = s1 + th * rho + d
            if d < 0 or abs(u) > w / 2:
                return 0.0, 99.0
    i = (s + 0.6) / (LONG + 1.2) * 6000
    if i < 0 or i >= 6000:
        return 0.0, 99.0
    j = int(i)
    return u / w + 0.5, tab[j] + (tab[j + 1] - tab[j]) * (i - j)


@njit(cache=True, fastmath=True)
def paint(w, h, x0, y1, px, n, part, tab, full, fp, pp, pal, ss, grid):
    """The square after n moves and part of another, as a picture. x0, y1: the top left corner; px: pixels per unit."""
    out = np.zeros((h, w, 3), np.uint8)
    for j in range(h):
        for i in range(w):
            c0 = c1 = c2 = 0.0
            for a in range(ss):
                for b in range(ss):
                    X, Y = x0 + (i + (a + 0.5) / ss) / px, y1 - (j + (b + 0.5) / ss) / px
                    if part:
                        X, Y = back(X, Y, tab, *pp)
                    for _ in range(n):
                        if Y > 50:
                            break
                        X, Y = back(X, Y, full, *fp)
                    if 0 <= X <= 1 and 0 <= Y <= 1:
                        g = 0.30 + 0.70 * (4 * X * (1 - X)) ** 0.6
                        if grid > 0:                              # lines drawn on the square, which stretch with it
                            u, v = X * 8, Y * 8
                            if abs(u - round(u)) < 0.045 or abs(v - round(v)) < 0.02:
                                g *= 1 - 0.55 * grid
                        k = int(Y * 255)
                        c0 += pal[k, 0] * g
                        c1 += pal[k, 1] * g
                        c2 += pal[k, 2] * g
            q = 1.0 / (ss * ss)
            out[j, i, 0], out[j, i, 1], out[j, i, 2] = int(c0 * q), int(c1 * q), int(c2 * q)
    return out


def palette():
    v = np.linspace(0, 1, 256)[:, None]
    stops = [arr(0x4FA8FF), arr(ICE), arr(AMB), arr(ROSE)]
    at = [0, 0.33, 0.66, 1]
    return np.stack([np.interp(v[:, 0], at, [s[c] for s in stops]) for c in range(3)], -1)


PAL = palette()


def reach():
    """How low the picture gets after 0, 1, 2... moves (and how high it is)."""
    out = [(0.0, 1.0)]
    for _ in range(8):
        lo, hi = out[-1]
        out.append((-E + min(0, along(lo), LONG - along(hi)), 1 + E + R + A / 2))
    return out


REACH = reach()


def camera(n, k, still=False):
    """x, y in the middle of the screen, and pixels per unit, so that the picture always fits. still: leaves room for the bend from the start."""
    lo, hi = REACH[n]
    g = np.stack(np.meshgrid(np.linspace(0, 1, 5), np.linspace(lo, hi, 160)), -1).reshape(-1, 2)
    p = move(g, k) if k > 0 else g
    a, b = np.minimum(p.min(0), 0), np.maximum(p.max(0), 1)
    if still:
        a[1], b[1] = min(a[1], -E), max(b[1], REACH[1][1])
    return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, min(620, 960 / (b[0] - a[0]), 1040 / (b[1] - a[1]))


def shape(n, k, cam, ss=2, grid=0.0):
    x, y, px = cam
    pp, tab = pose(k), undo_table(pose(k)[0])
    return light(paint(1080, LOW - TOP, x - 540 / px, y + (CY - TOP) / px, px, n, k > 0, tab, FULL, pose(1)[1:], pp[1:], PAL, ss, grid))


# ------------------------------------------------------------------ points that never leave
def here(past, future):
    """The point whose last visits were past (newest first) and whose next ones are future: 0 = left strip, 1 = right."""
    x = y = 0.5
    for c in reversed(past):
        x = 0.5 - R + (x - 0.5) * A if c == 0 else 0.5 + R - (x - 0.5) * A
    for c in reversed(future):
        y = (y + E) / LONG if c == 0 else 1 - (y + E) / LONG
    return np.array([x, y])


def spans(n, up):
    """The 2^n pieces of the side (up) or the bottom of the square that are still there after n rounds."""
    v = np.array([[0.0, 1.0]])
    for _ in range(n):
        v = np.concatenate([(v + E) / LONG, 1 - (v[:, ::-1] + E) / LONG]) if up else np.concatenate([0.5 - R + (v - 0.5) * A, 0.5 + R - (v[:, ::-1] - 0.5) * A])
    return v


def cover(n, up, size):
    """How much of each pixel along a side those pieces cover."""
    e, out = np.arange(size + 1) / size, np.zeros(size + 1)
    for a, b in spans(n, up):
        out += np.clip(e, a, b) - a
    return np.diff(out) * size


BITS = [int(c) for c in "01101001100010111010011001011010"]      # the coin: 0 heads, 1 tails
TOSS = 6                                                          # which of them is the first toss shown
NEAR = [1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0]                 # the path of the first neighbour
GAP = 0.0005


def light(v):
    """A picture that only adds light: black is see-through, so scenes can fade over each other."""
    return image(v, v.max(-1))


# ------------------------------------------------------------------ the video
def part(draw):
    """A scene whose words are gone before the next scene's words come."""
    def scene(self, ink, u, t):
        a, b = next((a, b) for a, b, f in self.cuts if f == draw.__name__)
        self.words_a = (ease(self.now, a, 0.28) if a > 0 else 1) * (1 - ease(self.now, b - 0.3, 0.28) if b < self.dur else 1)
        draw(self, ink, u, t)
    return scene


class Film(K.Serious):
    # no narrator: each part is only a name and how many seconds it lasts
    SCRIPT = [("hook", "", 2.7), ("square", "", 6.0), ("again", "", 6.2), ("near", "", 9.8), ("dust", "", 9.6), ("coin", "", 9.4), ("end", "", 5.4)]
    SCENES = [(q[0], 0, q[0]) for q in SCRIPT]
    START, MASTER, CRF, RATE = 0.0, "loudnorm=I=-19:TP=-2", 14, 18
    MOVE = 1.95                                                   # seconds for one slow move
    FIRST = 0.60                                                  # the video starts part way through its third fold
    STEP, STEPS, WAIT = 1.05, 6, 1.7                              # neighbours: seconds a move, moves, seconds before the first
    LEVELS = [2.9, 3.9, 4.8, 5.6, 6.3]                            # dust: when it goes from n to n + 1
    FLIP, FLIPS, CALM = 0.62, 10, 1.3                             # coin: seconds a toss, tosses, seconds before the first

    def speak(self):
        self.tails = {q[0]: 0 for q in self.lines}
        return {q[0]: np.zeros(0) for q in self.lines}, {q[0]: [] for q in self.lines}

    def __init__(self):
        super().__init__()
        self.clips = {}

    # ---- drawing
    def show(self, ink, img, a=1.0, glow=0.35, box=None):
        box = box or (0, TOP, 1080, LOW)
        for c, g in ((ink.c, 1), (ink.q, glow)):
            p = skia.Paint(BlendMode=skia.BlendMode.kPlus, Color=skia.Color(255, 255, 255, int(255 * a * g)))
            c.drawImageRect(img, skia.Rect.MakeLTRB(*box), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p)

    def at_screen(self, p, cam):
        return MID + (p[0] - cam[0]) * cam[2], CY - (p[1] - cam[1]) * cam[2]

    def frame_of(self, ink, cam, a=0.8, col=WHITE):
        q = [self.at_screen(p, cam) for p in ((0, 0), (1, 0), (1, 1), (0, 1))]
        ink.line(q, col, 3, a, 0.3, close=True)

    def moves(self, ink, n, k, a=1.0, glow=0.35, grid=0.0, edge=0.8):
        cam = camera(n, k)
        self.show(ink, shape(n, k, cam, 3 if n >= 2 else 2, grid), a, glow)
        self.frame_of(ink, cam, edge)
        return cam

    def say(self, ink, s, a, y=270, size=74, col=WHITE):
        ink.text(s, MID, y, size, col, a * self.words_a)

    # ---- scenes
    @part
    def hook(self, ink, u, t):
        self.moves(ink, 2, min(1, self.FIRST + t / self.MOVE), edge=0.35)
        self.say(ink, "This is how chaos is made.", 1)

    @part
    def square(self, ink, u, t):
        k = min(1, max(0, (t - 1.0) / 2.9))
        self.moves(ink, 0, k, grid=1)
        self.say(ink, "Take a square.", 1 - ease(t, 0.9, 0.3))
        self.say(ink, "Stretch it.", window(t, 1.25, 2.4, 0.3))
        self.say(ink, "Fold it.", window(t, 2.55, 4.0, 0.3))
        self.say(ink, "Smale’s horseshoe", ease(t, 4.15, 0.4), size=80, col=AMB)
        self.say(ink, "Rio de Janeiro, 1960", ease(t, 4.45, 0.4), 1490, 56, GREY)

    @part
    def again(self, ink, u, t):
        d, n = 1.75, 1
        k = max(0, t - 0.15) / d
        n += min(2, int(k))
        k = min(1, k - (n - 1))
        self.moves(ink, n, k, grid=1 - ease(t, 0, 1.2))
        self.say(ink, "Do it again.", 1 - ease(t, d, 0.3))
        self.say(ink, "And again.", window(t, d + 0.3, 2 * d + 0.05, 0.3))
        self.say(ink, "And again.", ease(t, 2 * d + 0.3, 0.3))

    def pair(self, i):
        """The two neighbours after i moves."""
        a = here([0, 1, 1, 0], NEAR)
        b = a + [0.0, GAP]
        for _ in range(i):
            a, b = move(a), move(b)
        return a, b

    @part
    def near(self, ink, u, t):
        k = max(0, t - self.WAIT) / self.STEP
        i = min(self.STEPS, int(k))
        part = k - i if i < self.STEPS else 0
        k, new = ease(part, 0, 0.82), ease(part, 0.82, 0.18)      # the move, then the next square fades in
        cam = camera(0, k, True)
        self.show(ink, shape(0, k, cam), 0.34 * (1 - new), 0.15)
        if new > 0:
            self.show(ink, shape(0, 0, cam), 0.34 * new, 0.15)
        self.frame_of(ink, cam)
        a, b = self.pair(i)
        a, b = self.at_screen(move(a, k) if k else a, cam), self.at_screen(move(b, k) if k else b, cam)
        for p, col in ((a, AMB), (b, WHITE)):
            ink.dot(*p, 15, col, 1, 1)
        far = GAP * LONG ** i if i < self.STEPS else None
        self.say(ink, "Two points, almost touching.", 1 - ease(t, self.WAIT + 0.4, 0.4))
        end = self.WAIT + self.STEP * self.STEPS
        self.say(ink, "Every fold pulls them apart.", window(t, self.WAIT + 1.1, end - 0.1))
        self.say(ink, "Now they’re strangers.", ease(t, end + 0.15, 0.4))
        if far:
            ink.text("distance %s" % ("%.4f" % far if far < 0.01 else "%.3f" % far), MID, 1490, 62, AMB, 1 - ease(t, end - 0.35, 0.3))

    @part
    def dust(self, ink, u, t):
        # ---- the horseshoe, then only the part that lies on the square
        cam = camera(0, 1)
        z = ease(t, 1.5, 0.9)
        big = 860
        now = (lerp(cam[0], 0.5, z), lerp(cam[1], 0.5, z), lerp(cam[2], big, z))
        if t < 2.0:
            img = shape(0, 1, now)
            self.show(ink, img, 1 - ease(t, 0.9, 0.7))
            l, tp = self.at_screen((0, 1), now)
            r, b = self.at_screen((1, 0), now)
        side = big
        l, tp = self.at_screen((0, 1), now)
        r, b = self.at_screen((1, 0), now)
        if t > 0.4:
            q = ease(t, 0.9, 0.7)
            stage = [(1, 0), (1, 1)] + [(n, n) for n in range(2, 7)]
            whens = [2.0] + self.LEVELS
            i = sum(t >= w for w in whens)
            f = lambda j: cover(stage[j][1], True, side)[::-1, None] * cover(stage[j][0], False, side)[None]
            m = f(i)
            shade = PAL[np.clip(np.linspace(255, 0, side), 0, 255).astype(int)][:, None]
            pic = np.minimum(1, m * (0.8, 0.85, 0.95, 1.2, 1.9, 4.0, 9.0)[i])[..., None] * shade
            if i and t - whens[i - 1] < 0.7:                      # what is thrown out flashes, then goes
                lost = np.clip(f(i - 1) - m, 0, 1) * (1 - ease(t, whens[i - 1], 0.65))
                pic = pic + lost[..., None] * (0.6 * shade + 60)
            self.show(ink, light(np.clip(pic, 0, 255).astype(np.uint8)), q, 0.5 + 0.1 * i, (l, tp, r, b))
            count = 4 ** (i if i else 0)
            if i:
                a = ease(t, whens[i - 1] + 0.1, 0.25) * (1 - ease(t, 7.3, 0.4))
                if i < len(whens):
                    a *= 1 - ease(t, whens[i] - 0.1, 0.15)
                ink.text("{:,} pieces".format(count), MID, 1490, 66, AMB, a)
        self.frame_of(ink, now, lerp(0.8, 0.35, z))
        self.say(ink, "Throw out every point", 1 - ease(t, 6.9, 0.4), 235, 66)
        self.say(ink, "that ever leaves the square.", 1 - ease(t, 6.9, 0.4), 318, 66)
        self.say(ink, "Infinitely many points survive.", ease(t, 7.4, 0.4), 270, 70)
        self.say(ink, "Total area: zero.", ease(t, 8.0, 0.4), 1490, 70, AMB)

    @part
    def coin(self, ink, u, t):
        cam = (0.5, 0.46, 640)
        k = (t - self.CALM) / self.FLIP
        i = int(np.clip(math.floor(k), -1, self.FLIPS - 1))       # the toss being shown now
        q = ease(k - i, 0.30, 0.55) if i >= 0 else 0              # the coin first, then the point goes there
        spot = lambda j: here(BITS[:TOSS + j][::-1], BITS[TOSS + j:])
        now = BITS[TOSS + i] if i >= 0 else None
        for side, x, col, s in ((0, 0.5 - R, ICE, "heads"), (1, 0.5 + R, ROSE, "tails")):
            l, tp = self.at_screen((x - A / 2, 1), cam)
            r, b = self.at_screen((x + A / 2, 0), cam)
            lit = 0.13 + (0.22 * q if side == now else 0) + (0.22 * (1 - q) if i > 0 and side == BITS[TOSS + i - 1] else 0)
            ink.c.drawRect(skia.Rect.MakeLTRB(l, tp, r, b), fill(col, lit))
            ink.text(s, (l + r) / 2, b + 52, 56, col)
        self.frame_of(ink, cam, 0.6)
        a, b = (self.at_screen(spot(j), cam) for j in (max(0, i), i + 1 if i >= 0 else 0))
        hop = lambda v: (lerp(a[0], b[0], v), lerp(a[1], b[1], v) - 90 * math.sin(PI * v))
        if 0 < q < 1:
            ink.line([hop(v) for v in np.linspace(max(0, q - 0.45), q, 20)], AMB, 5, 0.55, 0.6)
        ink.dot(*hop(q), 16, AMB, 1, 1)
        # ---- the row of tosses
        for j in range(self.FLIPS):
            age = t - self.CALM - j * self.FLIP
            if age < 0:
                continue
            x, turn = MID + (j - (self.FLIPS - 1) / 2) * 98, math.cos(3 * PI * (1 - ease(age, 0, 0.3)))
            col, a = (ICE, "H") if BITS[TOSS + j] == 0 else (ROSE, "T"), ease(age, -0.05, 0.12)
            for c in (ink.c, ink.q):
                c.save()
                c.translate(x, 400)
                c.scale(max(0.06, abs(turn)), 1)
            ink.c.drawCircle(0, 0, 41, fill(BG, a))
            ink.c.drawCircle(0, 0, 41, fill(col[0], 0.2 * a))
            ink.c.drawCircle(0, 0, 41, pen(col[0], 4, a))
            ink.text(col[1], 0, 0, 52, WHITE, a)
            for c in (ink.c, ink.q):
                c.restore()
        self.say(ink, "Now toss a coin.", 1 - ease(t, 2.6, 0.3))
        self.say(ink, "One point follows every toss.", window(t, 3.1, 5.9, 0.35), size=72)
        self.say(ink, "Any tosses. Forever.", ease(t, 6.1, 0.4))
        self.say(ink, "Some point is already on that path.", ease(t, 7.2, 0.5), 1490, 58, AMB)

    @part
    def end(self, ink, u, t):
        # ---- two quick folds and part of the third, which is the first picture of the video
        total = self.dur - self.S["end"]
        k = max(0, t - 0.3) / (total - 0.3) * (2 + self.FIRST)
        n = min(2, int(k))
        self.moves(ink, n, min(k - n, self.FIRST if n == 2 else 1), edge=lerp(0.8, 0.35, ease(t, total - 1.2, 1.1)))
        self.say(ink, "No luck. No randomness.", window(t, 0.3, 2.3, 0.4))
        self.say(ink, "Just stretch and fold.", window(t, 2.6, total - 0.55, 0.4))
        self.say(ink, "This is how chaos is made.", ease(t, total - 0.4, 0.38))

    # ---- sound
    def sounds(self, m):
        S = self.S

        def fold(t, d, g=1.0):
            m.add(t, m.noise(0.6 * d, 180, 1100), 0.05 * g)
            m.add(t + 0.42 * d, m.noise(0.6 * d, 90, 500), 0.07 * g)
            m.thud(t + 0.95 * d, 0.16 * g, 58)
        m.thud((1 - self.FIRST) * self.MOVE, 0.18, 58)
        fold(S["square"] + 1.0, 2.9)
        for j in range(3):
            fold(S["again"] + 0.15 + 1.75 * j, 1.75)
        note = lambda s, d=0.9: m.tone(220 * 2 ** (s / 12), d, 5, (1, 0.25, 0.06))
        for j in range(self.STEPS):                               # two notes that drift apart
            t = S["near"] + self.WAIT + (j + 0.9) * self.STEP
            fold(t - 0.9 * self.STEP, self.STEP, 0.6)
            m.add(t, note(12), 0.055)
            m.add(t, note([12, 12, 14, 15, 19, 24][j]), 0.055)
        for j, t in enumerate([2.0] + self.LEVELS):
            m.add(S["dust"] + t, m.noise(0.5, 700, 4000), 0.035)
            m.add(S["dust"] + t, note(12 + [0, 3, 7, 10, 12, 15][j]), 0.07)
        for j in range(self.FLIPS):
            t = S["coin"] + self.CALM + j * self.FLIP
            m.add(t + 0.02, m.tone(2100, 0.12, 40, (1, 0.5)), 0.03)
            m.add(t + 0.45, note(7 if BITS[TOSS + j] == 0 else 15), 0.085)
        d = (self.dur - S["end"] - 0.3) / (2 + self.FIRST)
        for j in range(2):
            fold(S["end"] + 0.3 + j * d, d, 0.8)

    def sheet(self, out):
        ts = np.arange(0, self.dur, 1.2)
        page = Image.new("RGB", (10 * 200, -(-len(ts) // 10) * 356))
        for i, t in enumerate(ts):
            page.paste(Image.fromarray(self.picture(float(t))).resize((196, 350)), (i % 10 * 200, i // 10 * 356))
        page.save(out, quality=90)

    def thumbnail(self, out):
        ink = Ink()
        ink.begin()
        self.show(ink, shape(3, 0, (0.5, 0.71, 620), 4), glow=0.6, box=(-60, 340, 1140, 340 + 1200 * (LOW - TOP) / 1080))
        ink.end()
        for s, y, size, col in (("Chaos", 260, 230, WHITE), ("in one move", 1740, 175, AMB)):
            f = serif(size)
            x = MID - f.measureText(s) / 2
            ink.c.drawString(s, x, y, f, pen(BG, 24, 0.8))
            ink.c.drawString(s, x, y, f, fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG, 93)


def check():
    r = np.random.default_rng(1)
    for k in (0.2, 0.5, 0.6, 0.8, 1.0):                           # back() undoes move()
        p = np.stack([r.uniform(0.01, 0.99, 4000), r.uniform(-0.3, 1.5, 4000)], -1)
        tab, pp = undo_table(pose(k)[0]), pose(k)[1:]
        q = np.array([back(x, y, tab, *pp) for x, y in move(p, k)])
        bad = np.abs(q - p).max(1)
        print("part %.1f of a move: undone to within %.1e (worst inside the square %.1e)" % (k, np.median(bad), bad[(p[:, 1] > 0) & (p[:, 1] < 1)].max()))
    p = r.uniform(0, 1, (400000, 2))
    q, alive = p, np.ones(len(p), bool)
    for n in range(1, 6):
        q = move(q)
        inside = ((q >= 0) & (q <= 1)).all(1)
        print("still in the square after %d moves: %.4f, should be %.4f; came back after leaving: %d" % (n, (alive & inside).mean(), (2 / LONG) ** n, (inside & ~alive).sum()))
        alive &= inside
    worst = 0
    for j in range(TOSS, len(BITS) - 12):
        a, b = move(here(BITS[:j][::-1], BITS[j:])), here(BITS[:j + 1][::-1], BITS[j + 1:])
        worst = max(worst, np.abs(a - b).max())
        assert (b[0] > 0.5) == (BITS[j] == 1)
    print("coin: each point moves to the next one to within %.1e, always into the right strip" % worst)
    f = Film()
    for i in range(f.STEPS + 1):
        a, b = f.pair(i)
        print("neighbours after %d: %s %s distance %.4f (drawn %.4f)" % (i, a.round(3), b.round(3), np.hypot(*(a - b)), GAP * LONG ** i))
    print("dust, area after n rounds:", [round(float((spans(n, 0)[:, 1] - spans(n, 0)[:, 0]).sum() * (spans(n, 1)[:, 1] - spans(n, 1)[:, 0]).sum()), 5) for n in range(7)])


if __name__ == "__main__":
    check() if "--check" in sys.argv else Film.main()
