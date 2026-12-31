"""The finish for "Gravity Stops at Three": effects, captions, music and noises on the plain drawn frames. The general
parts (jolts, big words, cracked glass, colour) follow examples/zero_extreme/finish.py.

    .venv/bin/python examples/gravity_three/finish.py --stills 1,40,90 dir      (frame numbers from 0)
    .venv/bin/python examples/gravity_three/finish.py --sound sound.wav
    .venv/bin/python examples/gravity_three/finish.py out.mp4

Frames: segs/<beat>/frames/0001.png (a missing one is replaced by the nearest, handy for tests) and segs/<beat>/bake.json.
Bright flashes are at least 0.4 s apart, to stay gentle on people who are sensitive to flashing."""
import json
import math
import os
import re
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool

import numpy as np
import skia

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(ROOT, "tools")]
import anime_fight as AF  # noqa: E402
import story  # noqa: E402
from anime_kit import (ADD, H, SCREEN, W, clamp, debris, dust, fill, glow, hit, pen, poly, radial, ramp, rgb, rnd, shaded, shock, smooth, sparks)  # noqa: E402
from short_kit import SR, Mix  # noqa: E402

FPS, CLIP, BEATS = story.FPS, story.CLIP, story.PLAN.p["beats"]
START = [story.frames_of(b["_t0"], b["_t1"])[0] for b in BEATS] + [story.frames_of(BEATS[-1]["_t0"], BEATS[-1]["_t1"])[1]]
TAIL = 16                                               # after the bus lands on us: cracked glass, going dark
END, N = START[-1] / FPS, START[-1] + TAIL
DUR = N / FPS
T = [n / FPS for n in START]
SMOOTH = skia.SamplingOptions(skia.CubicResampler.Mitchell())
LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear)
FONT = skia.Typeface.MakeFromFile(os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf"))
SOFT = skia.Typeface.MakeFromFile(os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf"))
DUSK = set(range(11, 19))
CALM = {7, 23, 29, 33, 35, 37, 40}                      # no smear going into these: everything just stops
SKY, YEL, RED, GRN, WHITE = 0x33E1FF, 0xFFD21F, 0xFF3B30, 0x5CFFB0, 0xFFFFFF


def bare(q):
    return re.sub(r"[^a-z']", "", q.lower())


def w(i, word, d=0.0, n=0):
    """When a word of beat i is said, in seconds."""
    ws = [bare(q) for q in BEATS[i]["text"].split()]
    return BEATS[i]["_wt"][[k for k, q in enumerate(ws) if q == word][n]] + d


OFF, GRAB, BACK = w(1, "three"), w(21, "grabbed"), w(24, "back", .1)
TIP = (0, -33.5, 60)                                     # the tip of the clock hand
# when, what, strength, where in the 3D scene (a point or somebody's name)
HITS = [(OFF, "off", 1, (0, 0, 4)), (w(4, "two"), "stamp", .8, None), (w(5, "tree", .04), "yank", .8, "teacher"), (w(6, "straps"), "stamp", 1, None),
        (w(8, "anything", -.04), "boom", 1.1, (0, -22, 11)), (w(9, "everyone", -.0), "land", .6, (-4.6, 2, .3)), (w(9, "everyone", .2), "land", .8, (8.5, -13, .3)), (w(9, "lands", .02), "land", 1.1, (0.2, 4.4, .3)),
        (w(11, "stuck"), "clunk", 1, (0, -34.6, 60)), (w(12, "three"), "big", 1, (0, -34.6, 60)), (w(14, "ripped"), "rip", 1.2, (0, -2, .5)), (w(14, "out", .1), "rip", .6, (-10, -7, .5)),
        (w(15, "cars", .02), "yank", .9, (.5, -2, .5)), (w(15, "went"), "yank", .6, (-8, -12, .5)), (w(16, "bus"), "rip", 1, (2, -12, .5)), (w(17, "went"), "yank", 1.1, "kai"), (w(18, "go"), "yank", 1, "ben"),
        (w(20, "birds"), "puff", .8, "ben"), (GRAB, "big", 1.4, TIP), (w(22, "forward", .02), "clunk", 1.3, (0, -34, 60)), (BACK, "big", 1.3, (-1.4, -33.5, 58)), (w(26, "mile"), "off", 1, None),
        (w(27, "falling"), "boom", .7, None), (w(28, "hand", .06), "clunk", 1.2, TIP), (w(29, "stopped", .04), "stop", 1, None), (w(30, "forward", .05), "clunk", 1.2, TIP), (w(31, "dropped"), "yank", 1, None),
        (w(32, "back", .05), "clunk", 1.2, TIP), (w(33, "stopped", .04), "stop", 1, None), (w(34, "drop", .05), "clunk", 1.2, TIP), (w(35, "stop", .06), "stop", 1, None), (w(36, "drop", .05), "clunk", 1.2, TIP),
        (w(37, "stop", .06), "stop", 1, None), (w(38, "ground"), "land", .9, (0.2, 1.2, .3)), (w(39, "hero", -.03), "big", 1, (0, 1.4, 5)), (END - .02, "glass", 1.3, None)]
SHAKE = dict(off=50, hit=26, glass=80, boom=54, stamp=12, land=40, big=66, rip=50, yank=26, clunk=30, stop=14, puff=10)
BLOOM = ("big", "glass", "boom", "off")
INK = [GRAB]                                            # one black, white and red picture, at the catch
LOUD = {"falling": RED, "sky": SKY, "gravity": YEL, "off": RED, "three": YEL, "day": YEL, "ten": SKY, "2:59": YEL, "grabs": YEL, "tree": GRN, "straps": YEL, "anything": RED, "lands": YEL, "stuck": RED, "twenty": RED,
        "ripped": RED, "cars": YEL, "bus": YEL, "max": YEL, "go": RED, "roofs": SKY, "birds": SKY, "grabbed": YEL, "clock": YEL, "forward": GRN, "back": SKY, "up": SKY, "mile": YEL, "high": YEL, "pulled": YEL, "stopped": SKY,
        "dropped": RED, "drop": RED, "stop": SKY, "ground": GRN, "safe": GRN, "hero": YEL}
FALLS = {0: .8, 19: 1, 20: 1, 27: 1, 31: 1}               # beats with wind rushing past


@lru_cache(None)
def bake(i):
    return json.load(open("%s/segs/%d/bake.json" % (CLIP, i)))


def beat_at(n):
    return max(j for j in range(len(BEATS)) if START[j] <= n)


def cam_of(i, k):
    fr = bake(i)["frames"]
    return fr[min(k, len(fr) - 1)]["cam"]


def project(cam, p):
    """A 3D point -> x, y on the picture and how big one stud is there (None when it is behind the camera)."""
    pos, tg = np.array(cam["pos"]), np.array(cam["target"])
    f = (tg - pos) / np.linalg.norm(tg - pos)
    r = np.cross(f, (0, 0, 1))
    r /= np.linalg.norm(r) + 1e-9
    u, d = np.cross(r, f), np.array(p) - pos
    z = d @ f
    if z < 0.3:
        return None
    k = H / 2 / math.tan(math.radians(cam["fov"]) / 2) / z
    x, y, a = d @ r * k, d @ u * k, math.radians(cam["roll"])
    return W / 2 + x * math.cos(a) + y * math.sin(a), H / 2 - (-x * math.sin(a) + y * math.cos(a)), k


def head(act):
    """Where somebody's head is, however they are tumbling."""
    a, b, c = act["joints"]["Torso"]
    v = np.array((0, 0, 1.5))
    v = np.array((v[0], v[1] * math.cos(a) - v[2] * math.sin(a), v[1] * math.sin(a) + v[2] * math.cos(a)))
    v = np.array((v[0] * math.cos(b) + v[2] * math.sin(b), v[1], -v[0] * math.sin(b) + v[2] * math.cos(b)))
    g = c + act["yaw"]
    x, y, z = act["loc"]
    return x + v[0] * math.cos(g) - v[1] * math.sin(g), y + v[0] * math.sin(g) + v[1] * math.cos(g), z + 3 + v[2]


def spot(i, k, where):
    fr = bake(i)["frames"][min(k, len(bake(i)["frames"]) - 1)]
    if where is None:
        return 540, 960, 40
    if isinstance(where, str):
        if where not in fr["actors"]:
            return None
        x, y, z = fr["actors"][where]["loc"]
        where = (x, y, z + 3)
    return project(fr["cam"], where)


CUTS = sorted({(START[i] + math.ceil(c[0] * FPS - 1e-6), i) for i in range(len(BEATS)) for c in story.build(i).cuts})
SHOTS = [(a, b, i) for (a, i), (b, _) in zip(CUTS, CUTS[1:] + [(N, 0)])]
CLOCKS = {4, 11, 12, 23}
PLACES = {START[23]: 1500}                                              # {first frame of a shot: caption height}, when the choice below is not good


@lru_cache(None)
def height(n):
    """Captions sit where they cover the fewest faces, and stay there for the whole shot."""
    a, b, i = [s for s in SHOTS if s[0] <= n][-1]
    if a in PLACES:
        return PLACES[a]
    best = {}
    for y in (1390, 1270, 1500, 470, 340, 960):
        bad = {1390: 0, 1270: .05, 1500: .12, 470: .2, 340: .25, 960: .9}[y]
        for q in range(a, b, 3):
            k = min(q - START[i], len(bake(i)["frames"]) - 1)
            fr = bake(i)["frames"][k]
            pts = [(project(fr["cam"], head(v)), 1.0) for v in fr["actors"].values() if v.get("vis", True)]
            if i in CLOCKS:
                pts.append((project(fr["cam"], (0, -34.6, 54)), 5.0))
            for p, s in pts:
                if not p or not -100 < p[0] < W + 100:
                    continue
                r = s * p[2]
                over = min(y + 115, p[1] + r) - max(y - 115, p[1] - r)
                if over > 0 and r > 22:
                    bad += min(1, r / 140) * over / min(230, 2 * r) * 3 / (b - a)
        best[y] = bad
    return min(best, key=best.get)


GRADE = {}


def grade(kind):
    if kind not in GRADE:
        s = 1.04 if kind else 1.24
        lr, lg, lb = .3 * (1 - s), .59 * (1 - s), .11 * (1 - s)
        m = [lr + s, lg, lb, 0, 0, lr, lg + s, lb, 0, 0, lr, lg, lb + s, 0, 0, 0, 0, 0, 1, 0]
        x = np.linspace(0, 1, 256)
        c = x + .095 * np.sin(2 * np.pi * (x - .5))
        r, g, b = (c * 1.02, c * .95, c * .97 + .03 * (1 - x)) if kind else (c * 1.03, c * 1.01, c)
        t = [[int(255 * clamp(v)) for v in q] for q in (r, g, b)]
        GRADE[kind] = skia.ColorFilters.Compose(skia.TableColorFilter.MakeARGB(list(range(256)), *t), skia.ColorFilters.Matrix(m))
    return GRADE[kind]


def jolt(t):
    x = y = r = z = 0
    for a, k, g, _ in HITS:
        u, amp = t - a, SHAKE[k] * g
        life = .6 if amp > 45 else .3
        if 0 <= u < life:
            q, f = amp * (1 - u / life) ** 2, int(u * 24 + .5)
            x, y, r = x + q * (rnd(f, a) * 2 - 1), y + q * (rnd(f, a, 2) * 2 - 1), r + q * .03 * (rnd(f, a, 3) * 2 - 1)
            z += amp / 520 * (1 - u / life) ** 3
    return x, y, r, z


def whip(n):
    """How much the camera is rushing: the pictures right after a cut, and right before one, smear."""
    k = 0.0
    for c, i in CUTS:
        if i in CALM or c == 0:
            continue
        if 0 <= n - c < 3:
            k = max(k, (1, .55, .2)[n - c])
        if n - c == -1:
            k = max(k, .6)
    return k


def text(c, s, x, y, size, col, edge=0x08040F, tilt=0.0, k=1.0, a=1.0, face=None, wide=None):
    f = skia.Font(face or FONT, size)
    f.setSkewX(-.12 if face is None else 0)
    n = f.measureText(s)
    if wide and n > wide:
        f.setSize(size * wide / n)
        n = f.measureText(s)
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    k = min(k, 1010 / n) if k > 1 else k                  # never wider than the screen
    c.scale(k, k)
    b = skia.TextBlob.MakeFromString(s, f)
    q = f.getSize()
    c.drawTextBlob(b, -n / 2, q * .36 + q * .07, pen(edge, q * .3, a))
    c.drawTextBlob(b, -n / 2, q * .36, pen(edge, q * .22, a))
    c.drawTextBlob(b, -n / 2, q * .36, fill(col, a))
    if col != WHITE and face is None:                      # light on the top half of the coloured words
        c.clipRect(skia.Rect.MakeLTRB(-n, -q, n, -q * .02))
        c.drawTextBlob(b, -n / 2, q * .36, fill(WHITE, .28 * a))
    c.restore()


HOLD = {0: .5, 7: .3, 18: .8, 25: .6, 29: .9, 38: .7, 40: 1.2, 41: .5}


def caption(c, t):
    i = max(j for j, b in enumerate(BEATS) if t >= b["_t0"] - 1e-6 or j == 0)
    b = BEATS[i]
    ws, ts = b["text"].split(), b["_wt"]
    k = [j for j, a in enumerate(ts) if t >= a - .02]
    if not k:
        return
    j = k[-1]
    if bare(ws[j]) == "fiftynine":                         # "two fifty-nine" is one caption
        j -= 1
    word, u = re.sub(r"[.,?!\"]", "", ws[j]), t - ts[j] + .02
    if i == 4 and bare(word) == "two":
        word = "2:59"
    if j == len(ws) - 1 and u > HOLD.get(i, .6):
        return
    y = height(min(int(t * FPS + .5), N - 1))
    if i == 7 or i == 8 and j == 0 or i == 40 and t >= w(40, "where's") - .03:      # the quiet jokes: small and plain
        text(c, word.lower() if i < 40 or j != 4 else word, 540, y, 124, WHITE, face=SOFT)
        return
    col = LOUD.get(word.lower(), WHITE)
    if i in (39, 26) and word.lower() == "three" or i == 7:
        col = WHITE
    big = col != WHITE
    pop = 1 + (.7 if big else .35) * (1 - clamp(u / .11)) ** 2 + (.02 * math.sin(t * 60) if big and u < .3 else 0)
    tilt = (-4 if j % 2 else 4) * (1 if big else .35)
    text(c, word.upper(), 540, y, 215 if big else 158, col, tilt=tilt, k=pop, wide=900)


def timer(c, t):
    """Ten seconds running out, then ten seconds that don't stop."""
    if 3 == beat_at(int(t * FPS + .5)):
        u = clamp((t - T[3]) / (T[4] - T[3] - .1))
        s, col, k = "%.1f" % (10 * (1 - u)), WHITE if u < .7 else RED, clamp((t - T[3]) / .1)
    elif 13 == beat_at(int(t * FPS + .5)):
        a, b = w(13, "ten"), w(13, "twenty")
        v = 7 + 3 * ramp(t, T[13], a + .5) + 10 * ramp(t, a + .75, b + .1) + max(0, t - b - .1) * 1.6
        s, col, k = "%.1f" % v, WHITE if v < 10.05 else RED, clamp((t - T[13]) / .1)
    else:
        return
    k = 1.6 - .6 * smooth(k) + (.05 * abs(math.sin(t * 16)) if col == RED else 0)
    f = skia.Font(FONT, 150)
    x = 540 - f.measureText("00.0") / 2 * k
    c.save()
    c.translate(x, 250)
    c.scale(k, k)
    x = 0 if len(s) > 3 else 45
    for ch in s:                                           # every digit gets the same room, so nothing wobbles
        n = f.measureText("0" if ch != "." else ".")
        z = x + (n - f.measureText(ch)) / 2
        c.drawString(ch, z, 60, f, pen(0x08040F, 34))
        x += n
    x = 0 if len(s) > 3 else 45
    for ch in s:
        n = f.measureText("0" if ch != "." else ".")
        c.drawString(ch, x + (n - f.measureText(ch)) / 2, 54, f, fill(col))
        x += n
    c.restore()


def crack(c, a):
    """The bus went into the screen."""
    x0, y0 = 560, 860
    for ring_ in range(1, 6):
        pts = [(x0 + math.cos(q / 14 * 2 * math.pi + .3 * rnd(q, ring_)) * ring_ ** 1.5 * 100 * (.8 + .5 * rnd(q, ring_, 1)), y0 + math.sin(q / 14 * 2 * math.pi + .3 * rnd(q, ring_)) * ring_ ** 1.5 * 115 * (.8 + .5 * rnd(q, ring_, 1))) for q in range(14)]
        for q in range(14):
            if rnd(q, ring_, 5) < .62:
                c.drawLine(*pts[q], *pts[(q + 1) % 14], pen(WHITE, 8 - ring_ * .8, a * .9))
                c.drawPath(poly([(x0, y0), pts[q], pts[(q + 1) % 14]]), fill(WHITE, a * (.05 + .16 * rnd(q, ring_, 9))))
    for q in range(17):
        an, p = q / 17 * 2 * math.pi + .4 * rnd(q, 8), (x0, y0)
        for s in range(1, 8):
            an += .35 * (rnd(q, s) - .5)
            e = (p[0] + math.cos(an) * 170, p[1] + math.sin(an) * 170)
            c.drawLine(*p, *e, pen(WHITE, max(3, 15 - 2 * s), a))
            c.drawLine(p[0] + 4, p[1] + 5, e[0] + 4, e[1] + 5, pen(0x10131C, max(1, 5 - s), a * .5))
            p = e


_page = {}


def page(name, a, b):
    if name not in _page:
        _page[name] = skia.Surface(a, b)
    return _page[name]


@lru_cache(None)
def drawn(i):
    return np.array(sorted(int(f[:4]) for f in os.listdir("%s/segs/%d/frames" % (CLIP, i)) if f.endswith(".png")))


def raw(n):
    n = min(n, START[-1] - 1)
    i = beat_at(n)
    have = drawn(i)
    k = n - START[i] + 1
    k = k if k in have else have[have <= k][-1] if (have <= k).any() else have[0]
    return i, skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName("%s/segs/%d/frames/%04d.png" % (CLIP, i, k)))


def inked(n, i, im):
    """The plain picture turned into black, red and white ink, with lines rushing to the hand."""
    pg = page("ink", W, H)
    c = pg.getCanvas()
    c.drawImageRect(im, skia.Rect.MakeWH(W, H), SMOOTH)
    v = pg.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.uint16).sum(2)
    lo, hi = np.percentile(v, (38, 74))
    o = np.full((H, W, 4), 255, np.uint8)
    o[v < hi, :3], o[v < lo, :3] = (226, 28, 40), (10, 5, 16)
    c.drawImage(skia.Image.fromarray(o, colorType=skia.kRGBA_8888_ColorType), 0, 0)
    g = spot(i, n - START[i], TIP) or (540, 900)
    for q in range(70):
        a, r0 = rnd(q, n) * 6.283, 330 + 420 * rnd(q, 2)
        b, e = .012 + .02 * rnd(q, 3), 2300
        c.drawPath(poly([(g[0] + r0 * math.cos(a), g[1] + r0 * math.sin(a)), (g[0] + e * math.cos(a - b), g[1] + e * math.sin(a - b)), (g[0] + e * math.cos(a + b), g[1] + e * math.sin(a + b))]), fill((0x0A0510, WHITE)[q % 2]))
    return np.ascontiguousarray(pg.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3])


def wind(c, roll, t, a, n=34):
    """Long thin lines along the way things fall, whichever way up the camera is."""
    dx, dy = math.sin(math.radians(roll)), -math.cos(math.radians(roll))
    f = int(t * FPS + .5)
    for q in range(n):
        s, L = (rnd(q, f) - .5) * 1500, 260 + 620 * rnd(q, 2, f)
        if abs(s) < 250:                                   # leave the middle clear
            s += math.copysign(330, s)
        v = (rnd(q, 5, f) - .5) * 2300
        x, y = 540 - dy * s + dx * v, 960 + dx * s + dy * v
        c.drawLine(x, y, x + dx * L, y + dy * L, pen(WHITE, 2 + 6 * rnd(q, 6), a * (.35 + .4 * rnd(q, 7)), SCREEN))


def bits(c, roll, t, a, speed, n=30, col=0xFFF3D0):
    """Little bits of town drifting up when gravity is off."""
    dx, dy = math.sin(math.radians(roll)), -math.cos(math.radians(roll))
    for q in range(n):
        s = .5 + rnd(q, 3)
        v = (rnd(q, 1) * 2300 + t * speed * s) % 2300 - 1150
        u = (rnd(q, 2) - .5) * 1200 + 40 * math.sin(t * 1.7 * s + q)
        x, y, r = 540 - dy * u + dx * v, 960 + dx * u + dy * v, 4 + 9 * rnd(q, 4) ** 3
        c.drawRect(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), fill(col, a))


def feathers(c, x, y, v):
    for q in range(26):
        an, sp = rnd(q, 31) * 6.283, 500 + 1100 * rnd(q, 32)
        d = sp * (1 - math.exp(-3.2 * v)) / 3.2 * 1.6
        c.save()
        c.translate(x + math.cos(an) * d + 40 * math.sin(6 * v + q), y + math.sin(an) * d)
        c.rotate(rnd(q, 33) * 360 + v * 300 * (rnd(q, 34) - .5))
        s = 16 + 26 * rnd(q, 35)
        c.drawOval(skia.Rect.MakeXYWH(-s, -s * .28, 2 * s, s * .56), pen(0x20242C, 5, .8))
        c.drawOval(skia.Rect.MakeXYWH(-s, -s * .28, 2 * s, s * .56), fill((WHITE, 0xE8ECF2)[q % 2]))
        c.drawLine(-s * 1.2, 0, s * .8, 0, pen(0xAEB6C2, 3))
        c.restore()


EARTH = (0x5B4030, 0x3E2B20, 0x7A5A44)
SAND = (0x6A5446, 0xA88E78, 0xDCC7B0)


def picture(n):
    t, (i, im) = n / FPS, raw(n)
    if any(0 <= t - a < 2 / FPS - .01 for a in INK):
        return inked(n, i, im)
    k, over = n - START[i], n >= START[-1]
    cam = cam_of(i, k)
    pg = page("main", W, H)
    c = pg.getCanvas()
    c.resetMatrix()
    c.clear(0xFF000000)
    jx, jy, jr, jz = jolt(t)
    sm = whip(n)
    c.save()
    c.translate(540 + jx, 960 + jy)
    c.rotate(jr)
    z = 1.045 + jz
    c.scale(z, z)
    c.translate(-540, -960)
    base = skia.Paint(ColorFilter=grade(i in DUSK), AntiAlias=True)
    c.drawImageRect(im, skia.Rect.MakeWH(W, H), SMOOTH, base)
    if sm > .05:                                           # rushing: the picture smears out from the middle
        for q in range(1, 9):
            f = 1 + .013 * q * sm
            c.save()
            c.translate(540, 900)
            c.scale(f, f)
            c.translate(-540, -900)
            base.setAlphaf(1 / (q + 1))
            c.drawImageRect(im, skia.Rect.MakeWH(W, H), LINEAR, base)
            c.restore()
    roll, tick = cam["roll"], int(t * 12)
    # ---- what the air does
    if i in FALLS:
        wind(c, roll, t, FALLS[i] * (ramp(t, w(27, "falling", -.05), w(27, "falling", .15)) if i == 27 else ramp(t, w(31, "dropped", -.05), w(31, "dropped", .12)) if i == 31 else 1))
    if i == 17 and t > w(17, "went"):
        wind(c, roll, t, .8)
    if i == 18 and t > w(18, "go"):
        wind(c, roll, t, .8 * ramp(t, w(18, "go"), w(18, "go", .3)))
    if i in (2, 3) or i == 1 and t > OFF:
        bits(c, roll, t, .75, 420, 26)
    if i in DUSK and i > 12:
        bits(c, roll, t, .7, 700, 34, 0xFFC48A)
    if i in DUSK:                                          # the light goes bad
        c.drawPaint(shaded(skia.GradientShader.MakeLinear([(0, 0), (0, H)], [rgb(0x8A2A6A, .16), rgb(0x502060, .05), rgb(0xFF7A2A, .10)], [0, .5, 1]), SCREEN))
    # ---- rushing lines on single moments
    if i == 0 and t < w(0, "the"):
        radial(c, 540, 960, 620, WHITE, tick, 50, .55)
    if i == 8 and t > w(8, "anything", .1):
        radial(c, 540, 900, 560, WHITE, tick, 56, .7)
    if i == 12 and t > w(12, "three"):
        radial(c, 540, 960, 620, 0xFFB0A0, tick, 56, .6)
    if i == 21 and t < GRAB:
        radial(c, 540, 900, 460, WHITE, tick, 60, .75)
    if i == 26 and w(26, "mile") < t < w(26, "high", .1):
        radial(c, 540, 900, 700, WHITE, tick, 50, .5)
    if i in (22, 30, 32, 34, 36):
        q = w(i, BEATS[i]["text"].split()[-1].strip(".").lower())
        if t > q:
            radial(c, 540, 900, 640, (YEL, WHITE)[tick % 2], tick, 46, .55 * (1 - ramp(t, q + .25, q + .6)))
    if i == 39 and t > w(39, "hero", -.03):                 # sunbeams behind nobody in particular: he thinks he is a hero
        for q in range(14):
            a = q * math.pi / 7 + t * .5
            c.drawPath(poly([(540, 760), (540 + 2200 * math.cos(a), 760 + 2200 * math.sin(a)), (540 + 2200 * math.cos(a + .17), 760 + 2200 * math.sin(a + .17))]), fill(0xFFE27A, .16, SCREEN))
    if i == 41 and t > T[41] + 1.4:
        radial(c, 540, 860, 760 - 260 * ramp(t, T[41] + 1.4, END), WHITE, tick, 60, .7)
    # ---- each hit
    for a, kind, g, where in HITS:
        v = t - a
        if not 0 <= v < .9 or over or a < T[i] - .3:
            continue
        p = spot(i, k, where)
        if not p or not -400 < p[0] < 1480 or not -500 < p[1] < 2400:
            continue
        x, y, _ = p
        if kind == "off":
            for q in range(3):
                shock(c, x, y, v - .08 * q, (WHITE, 0x9FE8FF, SKY)[q], 1700, 1, 0, .7)
        elif kind == "boom":
            for q in range(2):
                shock(c, x, y, v - .08 * q, (WHITE, 0xFFE0B0)[q], 1300, 1, 0, .55)
            hit(c, x, y, v, 0xFFE0B0, 220 * g, 3)
            debris(c, x, y, v, 34, 5, 2300, 34, (0xB4533C, 0x7E3626, 0xD98A6E), 900, -math.pi / 2, 2.4, .9)
        elif kind == "rip":
            dust(c, x, y, v, 12, int(a * 9), 640 * g, 130, SAND, .8, 200)
            debris(c, x, y, v, 34, int(a * 7), 2100 * g, 36, EARTH, 1200, -math.pi / 2, 1.1, .9)
            shock(c, x, y, v, WHITE, 900 * g, .35, 0, .4)
        elif kind == "land":
            hit(c, x, y, v, 0xFFE0B0, 150 * g, int(a * 10))
            dust(c, x, y + 30, v, 6, int(a * 9), 700 * g, 48, SAND, .45, 20)
            shock(c, x, y, v, WHITE, 1000 * g, .35, 0, .4)
        elif kind == "yank":
            shock(c, x, y, v, WHITE, 760 * g, 1, 0, .4)
            if where:
                sparks(c, x, y, v, 18, WHITE, 1500, int(a * 11))
            if where and not isinstance(where, str):
                dust(c, x, y, v, 8, int(a * 9), 500 * g, 100, SAND, .6, 120)
        elif kind == "puff":
            feathers(c, x, y, v)
        elif kind == "clunk":
            hit(c, x, y, v, YEL, 120 * g, int(a * 10))
            sparks(c, x, y, v, 34, 0xFFC040, 1900 * g, int(a * 13), dur=.6)
            shock(c, x, y, v, YEL, 1000 * g, 1, 0, .45)
        elif kind == "stop":                               # everything holds its breath: one ring going inwards
            if v < .3:
                r = 1150 * (1 - v / .3) ** 2 + 60
                c.drawCircle(540, 960, r, pen(SKY, 26 * (1 - v / .3) + 3, .8 * (1 - v / .3)))
        elif kind == "big":
            for q in range(3):
                shock(c, x, y, v - .08 * q, (WHITE, YEL, WHITE)[q], 1500 * g, 1, 0, .6)
            hit(c, x, y, v, YEL, 200 * g, 7)
            sparks(c, x, y, v, 46, 0xFFD774, 2300, 5, dur=.7)
    if i == 20 and t > w(20, "birds"):
        feathers(c, 540, 900, t - w(20, "birds"))
    c.restore()
    if i in (7, 40):                               # flat and silent
        c.drawPaint(fill(0x20242C, .14 if i == 7 or t > w(40, "where's") else 0))
    if over:                                               # the glass breaks and it goes dark
        u = (n - START[-1]) / TAIL
        crack(c, 1)
        c.drawPaint(fill(0x05060A, .25 + .75 * smooth(clamp(u * 1.5 - .45))))
    # ---- light spills
    snap = pg.makeImageSnapshot()
    s = page("small", 270, 480).getCanvas()
    s.clear(0xFF000000)
    m = [3.2, 0, 0, 0, -2.5, 0, 3.2, 0, 0, -2.5, 0, 0, 3.2, 0, -2.5, 0, 0, 0, 1, 0]
    s.drawImageRect(snap, skia.Rect.MakeWH(270, 480), LINEAR, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(m), ImageFilter=skia.ImageFilters.Blur(8, 8)))
    c.drawImageRect(page("small", 270, 480).makeImageSnapshot(), skia.Rect.MakeWH(W, H), LINEAR, skia.Paint(BlendMode=ADD, Alphaf=.13))
    c.drawPaint(shaded(skia.GradientShader.MakeRadial((540, 960), 1240, [0, 0, rgb(0x08030C, .5 if i in DUSK else .3)], [0, .55, 1])))
    for a, kind, g, _ in HITS:                             # a short white bloom on the hardest hits, never full white
        if kind in BLOOM and 0 <= t - a < .13:
            c.drawPaint(fill(0xFFF4DC, .4 * (1 - (t - a) / .13)))
    if not over:
        timer(c, t)
        caption(c, t)
    a = pg.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
    for q, kind, g, _ in HITS:                             # the colours pull apart for a moment
        u = t - q
        if SHAKE[kind] * g > 34 and 0 <= u < .22:
            s_ = int(16 * (1 - u / .22))
            if s_:
                a = a.copy()
                a[:, s_:, 0], a[:, :-s_, 2] = a[:, :-s_, 0].copy(), a[:, s_:, 2].copy()
    return np.ascontiguousarray(a)


# ------------------------------------------------------------------ sound
class Sound:
    def __init__(self):
        self.dur, self.clips, self.S = DUR, {}, {}

    def when(self, t):
        return float(t)


def sound(path):
    import soundfile as sf
    from scipy.signal import resample_poly
    m = Mix(Sound())
    kit = AF.drums(m.rng)
    B_ = 60 / 160

    def play(t, kind, midi, secs, g):
        m.add(t, AF.note(kind, midi, secs), g, m.music)

    def beat_(a, b, level, first=0):
        """Drums, chugging guitar and strings from a to b; level 2 adds a choir, a tune and harder drums."""
        riff, prog = "x.xx.xo.x.xx.oo.", [(40, (64, 67, 71)), (36, (60, 64, 67)), (43, (59, 62, 67)), (38, (62, 66, 69))]
        tune = [76, None, None, 79, None, 78, 76, None, 74, None, None, 76, None, 71, None, None]
        s = B_ / 4
        for q_ in range(int((b - a) / s + .5)):
            t, q, i = a + q_ * s, (q_ + first) % 16, q_ + first
            root, ch = prog[i // 16 % 4]
            if riff[q] == "x":
                play(t, "mute", root, s, .15)
            elif riff[q] == "o":
                play(t, "gtr", root, 2 * s, .13)
            if q % 2 == 0:
                play(t, "bass", root - 12, 2 * s, .15)
                m.add(t, kit["hat"], .07, m.music)
            if q in ((0, 3, 6, 10, 11) if level < 2 else (0, 2, 6, 8, 10, 14)):
                m.add(t, kit["kick"], .4, m.music)
            if q in (4, 12):
                m.add(t, kit["snare"], .3, m.music)
            if q_ % 32 == 0:
                m.add(t, kit["crash"], .17, m.music)
            play(t, "str", ch[(0, 1, 2, 1)[q % 4]] + 12, s, .045)
            if level > 1:
                if q == 0:
                    for n_ in ch:
                        play(t, "choir", n_, 16 * s, .055)
                if tune[q]:
                    play(t, "lead", tune[q] - (0, 0, 2, 2)[i // 16 % 4], 2.4 * s, .045)

    def tick(t, g=.3, hi=0):
        m.add(t, m.tone(2300 if hi else 1700, .06, 60), g)
        m.add(t, m.tone(420, .07, 50), g * .8)

    def bell(t, g=.4, base=196):
        for k, q in ((1, 1), (2.0, .6), (2.4, .45), (3.0, .3), (4.5, .25), (5.3, .15)):
            m.add(t, m.tone(base * k, 2.6, 1.3 * k ** .5, (1,)), g * q * .5)

    def slide(a, b, f0, f1, g):
        """A whistle going from one note to another."""
        u = np.arange(int((b - a) * SR)) / SR
        f = f0 * (f1 / f0) ** (u / (b - a))
        m.add(a, (np.sin(2 * np.pi * np.cumsum(f) / SR) + .25 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, u / .05) * np.minimum(1, (b - a - u) / .03), g)

    def pad(notes, a, b, g):
        for n_ in notes:
            play(a, "choir", n_, b - a, g)
    # ---- music: loud, with holes for the jokes and the scary moments
    play(0, "brass", 28, 1.7, .28)
    pad((64, 65), 0, 1.6, .055)
    m.riser(.1, T[1], .3)
    beat_(T[1], T[7] - .04, 1)
    beat_(w(8, "anything", -.04), T[10] + .02, 2)
    for q, n_ in enumerate((76, 79, 83, 79, 76, 79, 83, 88)):         # home time: little bells
        m.add(T[10] + .1 + q * .15, m.tone(440 * 2 ** ((n_ - 69) / 12), .8, 5), .10, m.music)
    pad((40, 41), T[11], T[14], .07)                                  # the clock sticks: a sick low hum
    play(w(11, "stuck"), "brass", 28, 1.0, .22)
    play(w(12, "three"), "brass", 27, 1.4, .30)
    pad((63, 64), T[13], T[14], .04)
    m.riser(T[13] + .2, T[14] + .02, .34)
    beat_(T[14], T[17] + .02, 2)
    beat_(T[17] + .02, w(17, "went", .1), 1, 8)
    m.riser(T[17] + .3, w(17, "went"), .2)
    pad((52, 59, 64, 67), w(17, "up", .3), w(18, "go"), .055)         # he is gone
    beat_(T[19], T[22] - .02, 2)
    m.riser(T[22], w(22, "forward", .02), .24)
    pad((40, 47), T[23], BACK - .1, .06)
    play(BACK, "brass", 28, 1.0, .3)
    pad((64, 65), T[25], w(26, "mile"), .045)
    m.riser(T[26], w(26, "mile"), .26)
    play(w(26, "mile"), "brass", 28, 1.5, .3)
    pad((52, 59, 64, 67, 71), w(26, "mile"), w(27, "falling"), .07)
    beat_(w(27, "falling", -.02), w(29, "stopped", .03), 2)
    for a, b, s in ((30, 31, 0), (31, 33, 4), (34, 35, 0), (36, 37, 8)):     # the music starts and stops with the town
        beat_(T[a], w(b, "stopped" if b == 33 else "stop", .04) if b in (33, 35, 37) else T[b], 2, s)
    pad((64, 67, 71), T[38], w(38, "ground", .1), .05)
    beat_(T[39], T[40] - .06, 2)
    m.riser(T[41] + .9, END, .36)
    # ---- the clock
    for k in range(4):
        tick(T[1] + .69 + k * .32, .26, k % 2)
    bell(OFF, .5)
    for k in range(2):
        tick(T[4] + .08 + k * .3, .3, k % 2)
    for k in range(3):
        tick(T[11] + .2 + k * .42, .34, k % 2)
    for k in range(34):                                    # stuck: the same tick over and over
        t = w(11, "stuck", .15) + .125 * k
        if t < T[14] - .1:
            tick(t, .13 + .10 * (t > T[13]), 1)
    bell(w(12, "three"), .7, 147)
    for k in range(3):
        m.heart(T[13] + .25 + k * .8, .6)
    tick(w(23, "one"), .4)
    tick(w(23, "minute", .1), .4, 1)
    tick(w(23, "three"), .5)
    # ---- noises
    AF.noise(m, 0.02, "wind", 1)
    slide(OFF - .02, OFF + .7, 130, 620, .18)                # gravity goes: everything slides up
    slide(BACK - .05, BACK + .55, 620, 90, .22)
    kinds = dict(off=("boom", "whoosh"), hit=("hit",), glass=("big", "crash"), boom=("boom", "crash", "whoosh"), stamp=("cut",), land=("hit",), big=("big", "boom"), rip=("tear", "boom"), yank=("whoosh", "hit"),
                 clunk=("clang",), stop=("cut",), puff=("whoosh",))
    for t, kind, g, _ in HITS:
        for n_ in kinds[kind]:
            AF.noise(m, t, n_, min(1.2, g) * (.55 if kind == "rip" and g < 1 else 1))
        if kind == "clunk":
            m.sfx(t, "metal_heavy_%d" % (int(t * 10) % 5), .4)
            for k in range(4):
                tick(t + .05 + .05 * k, .2, k % 2)
        if kind == "land":
            m.sfx(t, "bodyfall_%d" % (int(t * 10) % 5), .4)
    for k, t in enumerate((w(2, "every"), w(2, "day", .1))):
        m.sfx(t, "ui_pop_%d" % (k + 1), .25)                  # bite
    m.sfx(w(6, "straps"), "metal_1", .4)
    m.sfx(w(6, "to"), "cloth_2", .5)
    slide(w(7, "isn't"), T[8] - .02, 300, 420, .05)         # the sofa leaves, very quietly
    m.sfx(w(7, "strapped"), "wood_knock_1", .12)
    m.sfx(T[7] - .06, "ui_scratch_1", .35)
    m.sfx(w(11, "stuck", -.02), "metal_heavy_2", .5)
    m.sfx(w(15, "cars", .05), "metal_2", .3)
    m.sfx(w(16, "bus", -.15), "metal_heavy_4", .35)
    for t in (T[19], T[20], w(27, "falling"), w(31, "dropped")):
        AF.noise(m, t, "wind", .9)
    for k in range(4):
        m.sfx(w(20, "birds") + .12 * k - .1, "bird_%d" % k, .3)
    for i in (29, 33, 35, 37):                              # how silly the quiet is: one tiny creak
        m.sfx(HITS[[k for k, h in enumerate(HITS) if h[1] == "stop"][(29, 33, 35, 37).index(i)]][0] + .3, "wood_knock_%d" % (i % 5), .1)
    for k in range(5):
        m.sfx(w(38, "ground", .03 * k), "hit_soft_%d" % k, .35)
    m.sfx(w(39, "hero"), "ui_maximize_0", .3)
    m.pops([w(39, "safe") + .06 * k for k in range(6)], .1)
    m.sfx(w(40, "where's") - .3, "ui_scratch_2", .32)
    m.sfx(w(40, "bus", .7), "bird_1", .12)
    slide(w(41, "up", .25), END - .02, 2100, 420, .16)       # something is coming
    for q in range(18):                                     # glass
        m.add(END + .02 + .45 * rnd(q, 1) ** 2, m.tone(2200 + 3400 * rnd(q, 2), .22, 24), .09)
    for c, i in CUTS:
        if i not in CALM and c:
            m.add(c / FPS - .08, m.noise(.24, 700, 6000), .11)
    # ---- complete silence where it is funnier
    x = np.arange(len(m.music)) / SR
    for a, b in ((T[7] - .04, w(8, "anything", -.05)), (w(17, "went", .1), w(17, "up", .3)), (w(29, "stopped", .04), T[30]), (w(33, "stopped", .04), T[34]), (w(35, "stop", .05), T[36]), (w(37, "stop", .05), T[38]), (T[40] + .02, T[41] + .8), (END, DUR)):
        m.music *= np.clip(np.maximum(a - x, x - b) / .03 + 1, 0, 1).astype(np.float32)
    vo, sr = sf.read(CLIP + "/vo.wav", dtype="float32")
    vo = resample_poly(vo, SR, sr)
    vo = np.tanh(vo / np.sqrt(np.mean(vo[np.abs(vo) > .02] ** 2)) * .19 * 1.15)
    m.vo[:len(vo)] = vo[:len(m.vo)]
    env = np.convolve((np.abs(m.vo) > .02).astype(np.float32)[::200], np.ones(40) / 40, "same")
    duck = 1 - .5 * np.clip(np.repeat(env, 200)[:len(m.vo)] * 2, 0, 1)
    o = np.tanh(m.vo * 1.25 + m.fx * .58 * (.35 + .65 * duck) + m.music * .75 * duck)[:int(DUR * SR)]
    o[-SR // 8:] *= np.linspace(1, 0, SR // 8)
    sf.write(path, o * .9, SR)
    sf.write(path[:-4] + "_voice.wav", m.vo[:len(o)], SR)
    sf.write(path[:-4] + "_rest.wav", (np.tanh(m.fx * .58 * (.35 + .65 * duck) + m.music * .75 * duck))[:len(o)], SR)


def part(job):
    a, b, path = job
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-threads", "1", "-preset", "fast", "-crf", "18",
                          "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for n in range(a, b):
        p.stdin.write(picture(n).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    return path


def still(job):
    from PIL import Image
    Image.fromarray(picture(job[0])).save("%s/%04d.png" % (job[1], job[0]))


if __name__ == "__main__":
    if sys.argv[1] == "--stills":
        os.makedirs(sys.argv[3], exist_ok=True)
        with Pool(4) as pool:
            pool.map(still, [(int(n), sys.argv[3]) for n in sys.argv[2].split(",")])
    elif sys.argv[1] == "--sound":
        sound(sys.argv[2])
    else:
        o = sys.argv[1]
        tmp = o + ".parts"
        os.makedirs(tmp, exist_ok=True)
        step = 32
        with Pool(4) as pool:
            r = pool.map_async(part, [(a, min(N, a + step), "%s/%04d.mp4" % (tmp, a)) for a in range(0, N, step)], 1)
            sound(tmp + "/sound.wav")
            files = r.get()
        open(tmp + "/list.txt", "w").write("".join("file '%s'\n" % os.path.abspath(f) for f in files))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp + "/list.txt", "-i", tmp + "/sound.wav", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac",
                        "-b:a", "256k", "-movflags", "+faststart", o], check=True)
        print("done", o, round(DUR, 2), "s")
