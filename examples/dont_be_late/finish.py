"""The flashy finish for "Don't Be Late": drawn scenes in, finished Short out. Grew out of examples/zero_extreme/finish.py.

    .venv/bin/python examples/dont_be_late/finish.py --unpack /mnt/project-files dl_    (checks every drawn scene too)
    .venv/bin/python examples/dont_be_late/finish.py --stills 1,40,90 dir               (picture numbers from 0)
    .venv/bin/python examples/dont_be_late/finish.py --sheet out.jpg                    (two pictures per shot, small)
    .venv/bin/python examples/dont_be_late/finish.py --sound sound.wav
    .venv/bin/python examples/dont_be_late/finish.py out.mp4

Needs bounce/clips/dont_be_late/vo.wav next to plan.json and timings.json. All the sound is made here; the ice cream van
plays "Pop Goes the Weasel" (from the 1850s, free for anyone to use). Full-picture flashes stay at least 0.4 s apart."""
import glob
import json
import math
import os
import re
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
import skia

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(ROOT, "tools"), os.path.join(ROOT, "bounce", "core")]
import anim  # noqa: E402
import anime_fight as AF  # noqa: E402
import story  # noqa: E402
from anime_kit import (ADD, FIRE, H, HOT, SCREEN, W, clamp, dust, fill, glow, hit, pen, poly, radial, ramp, rgb, rnd, shaded, shock)  # noqa: E402
from short_kit import SR, Mix  # noqa: E402

FPS, CLIP, BEATS = story.FPS, story.CLIP, story.PLAN.p["beats"]
START = [story.frames_of(b["_t0"], b["_t1"])[0] for b in BEATS] + [story.frames_of(BEATS[-1]["_t0"], BEATS[-1]["_t1"])[1]]
N, DUR = START[-1], START[-1] / FPS
SMOOTH, LINEAR = skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.SamplingOptions(skia.FilterMode.kLinear)
FONT, SOFT = (skia.Typeface.MakeFromFile(os.path.join(ROOT, "assets", "fonts", f)) for f in ("Montserrat-900.ttf", "Fredoka-var.ttf"))
RED = {i for i, b in enumerate(BEATS) if b["look"] == "giant_sky"}


def w(i, word, d=0.0, n=0):
    """When a word of scene i is said, in seconds (n = 1: the second time)."""
    ws = [re.sub(r"[^a-z']", "", q.lower()) for q in BEATS[i]["text"].split()]
    return BEATS[i]["_wt"][[k for k, q in enumerate(ws) if q == word][n]] + d


BITE = w(21, "bite", .05)
GONE = w(22, "gone")
CHOMP = w(2, "outside", .33)
GLASS = w(13, "out", -.02)
VAN = w(23, "ice")
STILL = w(23, "still", -.05)
BOOMS = [w(11, "boom", .02, q) for q in range(3)]
GULPS = [w(22, "gulp", 0, q) for q in range(3)]
# when, what, strength, where: a person, "giant:mouth", a place in the scene, or nothing
HITS = [(w(0, "brother"), "hit", .6, None), (w(1, "bell"), "ring", .5, None), (w(2, "whoever", .2), "hit", .8, None), (CHOMP, "bite", 1, "giant:mouth"),
        (w(3, "postman", .02), "land", 1.1, (0, 47, 1)), (w(4, "he", .05), "hit", .6, None), (w(4, "van", .06), "bite", .9, "giant:mouth"),
        (w(7, "late", .24), "land", .9, (14, -4, 1)), (w(7, "single", .2), "bite", .6, None), (w(7, "day", .25), "land", 1, (14, -5, 1)),
        (w(8, "made"), "stamp", .8, None), (w(8, "one"), "stamp", .8, None), (w(9, "window", -.05), "stamp", 1.2, None), (w(10, "rang"), "ring", 1.2, None),
        *[(t, "boom", .8 + .15 * q, None) for q, t in enumerate(BOOMS)], (w(12, "locked", .06), "land", .8, None), (GLASS, "glass", .8, None), (w(13, "window", .22), "land", .7, (-15, 2, .3)),
        (w(14, "threw"), "hit", .3, None), (w(14, "ate"), "bite", .8, "giant:mouth"), (w(15, "threw"), "hit", .3, None), (w(15, "ate"), "bite", .45, "giant:mouth"),
        (w(16, "picked", .14), "hit", .7, None), (w(17, "rule"), "stamp", 1, None), (w(17, "outside", .1), "hit", .5, None), (w(19, "rang"), "ring", 1, None), (w(19, "again", .02), "ring", 1.2, None),
        (w(20, "stopped"), "stamp", .8, None), (w(20, "foot", .02), "stamp", .8, None), (BITE, "big", 1.4, "giant:mouth"), *[(t, "gulp", .9, None) for t in GULPS],
        (VAN, "land", 1.3, (0, 40, .4)), (w(24, "because"), "stamp", .5, None), (w(24, "ring"), "ring", .9, None)]
SHAKE = dict(hit=26, glass=60, boom=64, stamp=10, land=44, bite=48, big=84, ring=30, gulp=30)
INK = [CHOMP, BITE]                                 # two pictures in black, white and red ink
LOUD = {q: c for c, s in {0xFF3B30: "eat eats ate late lunch outside boom bite gulp rang me", 0xFFD21F: "giant bell rings nobody every one second window gate locked jumped threw picked rule ring again monday tuesday stopped",
                          0x5CFFB0: "van postman made bike backpack foot never now", 0x33E1FF: "brother whoever mouth ran remembered"}.items() for q in s.split()}
QUIET = {5, 18}
# speed lines: scene, from, to, middle x, y, hole, strength
RUSH = [(0, 0, w(0, "about"), 540, 700, 560, .55), (0, w(0, "little"), 99, 540, 960, 640, .7), (2, w(2, "eats"), w(2, "whoever", .2), 540, 1000, 520, .6), (2, w(2, "outside"), 99, 540, 900, 560, .7),
        (3, w(3, "ate", -.12), w(3, "postman", .1), 540, 960, 480, .8), (4, w(4, "the"), 99, 540, 900, 560, .55), (7, w(7, "late"), 99, 540, 960, 560, .6), (9, w(9, "window"), w(9, "my", -.05), 540, 960, 560, .5),
        (11, BOOMS[2], 99, 540, 760, 600, .6), (13, 0, 99, 540, 860, 520, .6), (14, w(14, "bag"), w(14, "ate"), 540, 900, 500, .75), (15, w(15, "a"), w(15, "ate"), 540, 860, 520, .7),
        (16, w(16, "picked"), w(16, "my"), 540, 800, 520, .6), (16, w(16, "opened"), 99, 540, 820, 620, .6), (17, w(17, "remembered"), w(17, "the", 0), 540, 900, 520, .45), (19, 0, w(19, "again", .5), 540, 900, 540, .6),
        (21, w(21, "took"), 99, 540, 880, 600, .7)]
_bake = {}


def bake(i):
    """Where everybody and the camera are, picture by picture (worked out once, no drawing needed)."""
    if i not in _bake:
        p = "%s/segs/%d/bake.json" % (CLIP, i)
        if not os.path.exists(p) or os.path.getmtime(p) < os.path.getmtime(CLIP + "/plan.json"):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            anim.save(story.build(i).bake(FPS), p)
        _bake[i] = json.load(open(p))
    return _bake[i]


def project(cam, p):
    """A place in the scene -> x, y on the picture and how big one stud is there (None when it is behind the camera)."""
    pos, tg = np.array(cam["pos"]), np.array(cam["target"])
    f = (tg - pos) / np.linalg.norm(tg - pos)
    r = np.cross(f, (0, 0, 1))
    r /= np.linalg.norm(r)
    u, d = np.cross(r, f), np.array(p) - pos
    z = d @ f
    if z < 0.3:
        return None
    k = H / 2 / math.tan(math.radians(cam["fov"]) / 2) / z
    x, y, a = d @ r * k, d @ u * k, math.radians(cam["roll"])
    return W / 2 + x * math.cos(a) + y * math.sin(a), H / 2 - (-x * math.sin(a) + y * math.cos(a)), k


def spot(i, n, where):
    b = bake(i)
    n = min(n, len(b["frames"]) - 1)
    fr = b["frames"][n]
    if where is None:
        return None
    if isinstance(where, str):
        where = b["points"][n][where[6:]] if where.startswith("giant:") else fr["actors"][where]["loc"]
    return project(fr["cam"], where)


GRADE = {}


def grade(red):
    if red not in GRADE:
        s = 1.14
        lr, lg, lb = .3 * (1 - s), .59 * (1 - s), .11 * (1 - s)
        m = [lr + s, lg, lb, 0, 0, lr, lg + s, lb, 0, 0, lr, lg, lb + s, 0, 0, 0, 0, 0, 1, 0]
        x = np.linspace(0, 1, 256)
        c = x + .07 * np.sin(2 * np.pi * (x - .5))
        t = [[int(255 * clamp(v)) for v in q] for q in ((c * 1.02, c * .97, c * .97) if red else (c * 1.03, c * 1.01, c))]
        GRADE[red] = skia.ColorFilters.Compose(skia.TableColorFilter.MakeARGB(list(range(256)), *t), skia.ColorFilters.Matrix(m))
    return GRADE[red]


def jolt(t):
    x = y = r = z = 0
    for a, k, g, _ in HITS:
        u, amp = t - a, SHAKE[k] * g
        life = .6 if amp > 45 else .32
        if 0 <= u < life:
            q, f = amp * (1 - u / life) ** 2, int(u * 24 + .5)
            x, y, r = x + q * (rnd(f, a) * 2 - 1), y + q * (rnd(f, a, 2) * 2 - 1), r + q * .03 * (rnd(f, a, 3) * 2 - 1)
            z += amp / 500 * (1 - u / life) ** 3
    return x, y, r, z


CUTS = [(START[i] + math.ceil(story.plan_story._at(BEATS[i], c["at"], START[i] / FPS) * FPS - 1e-6) if q else START[i], i, bool(c.get("still"))) for i in range(len(BEATS)) for q, c in enumerate(BEATS[i]["cams"])]


def whip(n):
    """How much the camera is rushing: the pictures right after a cut, and right before one, smear."""
    k = 0.0
    for c, i, still in CUTS:
        if still or c == 0:
            continue
        if 0 <= n - c < 3:
            k = max(k, (1, .55, .2)[n - c])
        if n - c == -1:
            k = max(k, .6)
    return k


def text(c, s, x, y, size, col, edge=0x08040F, tilt=0.0, k=1.0, a=1.0, face=None, wide=None):
    f = skia.Font(face or FONT, size)
    f.setSkewX(-.12 if face is None else 0)
    f.setEmbolden(face is SOFT)
    n = f.measureText(s)
    if wide and n > wide:
        f.setSize(size * wide / n)
        n = f.measureText(s)
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(k, k)
    b = skia.TextBlob.MakeFromString(s, f)
    q = f.getSize()
    c.drawTextBlob(b, -n / 2, q * .36 + q * .07, pen(edge, q * .3, a))
    c.drawTextBlob(b, -n / 2, q * .36, pen(edge, q * .22, a))
    c.drawTextBlob(b, -n / 2, q * .36, fill(col, a))
    if col != 0xFFFFFF:                                    # light on the top half of the coloured words
        c.clipRect(skia.Rect.MakeLTRB(-n, -q, n, -q * .02))
        c.drawTextBlob(b, -n / 2, q * .36, fill(0xFFFFFF, .28 * a))
    c.restore()


# captions that would cover a face go somewhere else: (scene, from this word number, height)
PLACES = [(8, 7, 1560), (9, 3, 1600), (9, 7, 1420), (17, 2, 1620), (17, 4, 1420), (7, 0, 1560), (7, 3, 1420), (16, 4, 1560), (16, 7, 1420), (19, 10, 1580)]


def caption(c, t):
    i = max(j for j, b in enumerate(BEATS) if t >= b["_t0"] - 1e-6 or j == 0)
    b = BEATS[i]
    ws, ts = b["text"].split(), b["_wt"]
    k = [j for j, a in enumerate(ts) if t >= a - .02]
    if not k:
        return
    j = k[-1]
    word, u = re.sub(r"[.,?!]", "", ws[j]), t - ts[j] + .02
    hold = {5: 1.1, 18: 1.0, 22: 1.3, 23: 1.2}.get(i, .7)
    if (j == len(ws) - 1 or ws[j][-1] in ".") and u > hold:
        return
    y = 1420
    for q, j0, v in PLACES:
        if q == i and j >= j0:
            y = v
    if i in QUIET or i == 22 and j == 3 or i == 23 and t >= STILL:      # the quiet jokes: small and plain
        text(c, word.lower(), 540, y, 96, 0xFFFFFF, face=SOFT)
        return
    col = LOUD.get(word.lower(), 0xFFFFFF)
    big = col != 0xFFFFFF
    pop = 1 + (.75 if big else .35) * (1 - clamp(u / .11)) ** 2 + (.02 * math.sin(t * 60) if big and u < .3 else 0)
    pop = min(pop, 1040 / min(900, skia.Font(FONT, 215 if big else 158).measureText(word.upper())))
    text(c, word.upper(), 540, y, (250 if i in (11, 22) else 215) if big else 158, col, tilt=(-4 if j % 2 else 4) * (1 if big else .35), k=pop, wide=900)


def note_(c, x, y, s, col, tilt, a):
    """A music note."""
    for q, (p, cc) in enumerate(((s * .3, 0x08040F), (0, col))):
        f = pen(cc, s * .16 + p, a)
        c.save()
        c.translate(x, y)
        c.rotate(tilt)
        c.drawLine(s * .3, 0, s * .3, -s * 1.25, f)
        c.drawLine(s * .3, -s * 1.25, s * .85, -s * .85, f)
        c.rotate(-20)
        c.drawOval(skia.Rect.MakeLTRB(-s * .42 - p / 2, -s * .3 - p / 2, s * .42 + p / 2, s * .3 + p / 2), fill(cc, a))
        c.restore()


def notes(c, t, t0, x, y, spread=300):
    for q in range(14):
        u = t - t0 - q * .3
        if 0 <= u < 1.5:
            sx = -1 if q % 2 else 1
            note_(c, x + sx * (60 + spread * u * (.5 + .5 * rnd(q, 1))), y - 330 * u + 30 * math.sin(u * 7 + q), 62 * min(1, u * 7), (0xFF6FB5, 0xFFD21F, 0x33E1FF)[q % 3], 14 * math.sin(u * 6 + q), min(1, (1.5 - u) * 3))


def shards(c, t):
    """The window he jumped through."""
    for q in range(46):
        a, v = rnd(q, 1) * 6.283, 500 + 1700 * rnd(q, 2)
        x, y = 540 + math.cos(a) * v * t, 760 + math.sin(a) * v * t + 1500 * t * t
        s, r = 26 + 95 * rnd(q, 3) ** 2 * (1 + t), rnd(q, 4) * 6 + t * (rnd(q, 5) - .5) * 16
        p = [(x + s * m * math.cos(r + d), y + s * m * math.sin(r + d)) for d, m in ((0, 1), (2.0 + rnd(q, 6), .8), (4.1, .6 + .5 * rnd(q, 7)))]
        al = clamp(3 - t * 4)
        c.drawPath(poly(p), fill((0xE9FBFF, 0xBDEBFF, 0xFFFFFF)[q % 3], .62 * al))
        c.drawPath(poly(p), pen(0xFFFFFF, 4, al))


_page = {}


def page(name, a, b):
    if name not in _page:
        _page[name] = skia.Surface(a, b)
    return _page[name]


_have = {}


def raw(n):
    """The drawn picture (while testing with only some of them: the nearest one there is)."""
    i = max(j for j in range(len(BEATS)) if START[j] <= n)
    if i not in _have:
        _have[i] = {int(os.path.basename(p)[:4]): p for p in glob.glob("%s/segs/%d/frames/*.*" % (CLIP, i))}
    k = n - START[i] + 1
    p = _have[i].get(k) or _have[i][min(_have[i], key=lambda q: abs(q - k))]
    return i, skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(p))


def inked(n, im, t0):
    """The plain picture turned into black, red and white ink, with lines rushing to the bite."""
    i, k = raw(n)[0], n - max(s for s in START if s <= n)
    pg = page("ink", W, H)
    c = pg.getCanvas()
    c.drawImageRect(im, skia.Rect.MakeWH(W, H), SMOOTH)
    v = pg.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.uint16).sum(2)
    lo, hi = np.percentile(v, (38, 74))
    o = np.full((H, W, 4), 255, np.uint8)
    o[v < hi, :3], o[v < lo, :3] = (226, 28, 40), (10, 5, 16)
    c.drawImage(skia.Image.fromarray(o, colorType=skia.kRGBA_8888_ColorType), 0, 0)
    g = spot(i, k, "giant:mouth") or (540, 960, 1)
    for q in range(70):
        a, r0 = rnd(q, n) * 6.283, 480 + 420 * rnd(q, 2)
        b, e = .012 + .02 * rnd(q, 3), 2300
        c.drawPath(poly([(g[0] + r0 * math.cos(a), g[1] + r0 * math.sin(a)), (g[0] + e * math.cos(a - b), g[1] + e * math.sin(a - b)), (g[0] + e * math.cos(a + b), g[1] + e * math.sin(a + b))]), fill((0x0A0510, 0xFFFFFF)[q % 2]))
    return np.ascontiguousarray(pg.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3])


def picture(n):
    t, (i, im) = n / FPS, raw(n)
    for a in INK:
        if 0 <= t - a < 2 / FPS - .01:
            return inked(n, im, a)
    k, red = n - START[i], i in RED
    calm = i in QUIET or i == 22 and t > GONE - .02 or i == 23 and t > STILL
    pg = page("main", W, H)
    c = pg.getCanvas()
    c.resetMatrix()
    c.clear(0xFF000000)
    jx, jy, jr, jz = jolt(t)
    sm = whip(n)
    c.save()
    c.translate(540 + jx, 960 + jy)
    c.rotate(jr)
    z = 1.0 if calm else 1.045 + jz
    c.scale(z, z)
    c.translate(-540, -960)
    base = skia.Paint(ColorFilter=grade(red), AntiAlias=True)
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
    if red and not calm:                                   # embers drifting up under the red sky
        for q in range(30):
            s = .5 + rnd(q, 3)
            y = (rnd(q, 1) * 2100 - t * 420 * s) % 2100 - 90
            x = rnd(q, 2) * 1180 - 50 + 50 * math.sin(t * 2.2 * s + q)
            r = 3 + 5 * rnd(q, 4) ** 3
            c.drawLine(x, y, x + 6 * math.sin(t + q), y + 24 * s, pen((HOT, FIRE)[q % 2], r, .8, ADD))
            glow(c, x, y, r * 6, FIRE, .26)
    for q, a, b, x, y, r0, s in RUSH:
        if q == i and a <= t < b:
            radial(c, x, y, r0, 0xFFD9B0 if red else 0xFFFFFF, int(t * 12), 54, s)
    for a, kind, g, where in HITS:
        v = t - a
        if not 0 <= v < .6 or a < START[i] / FPS - .3:
            continue
        p = spot(i, k, where) or (540, 820 if kind == "ring" else 960, 20)
        if kind in ("bite", "big"):
            hit(c, p[0], p[1], v, 0xFFE27A, 230 * g, int(a * 10))
            shock(c, p[0], p[1], v, 0xFFFFFF, 1300 * g, .9, 0, .5)
        elif kind == "land" and where:
            dust(c, p[0], p[1] + 30, v, 11, int(a * 9), 900 * g, 95, dur=.55, rise=50)
            shock(c, p[0], p[1], v, 0xFFFFFF, 1100 * g, .35, 0, .45)
        elif kind == "gulp":
            shock(c, 540, 900, v, 0xB6FF6A, 1100, .9, 0, .4)
    for a, i_, m_ in RINGS:                                # rings of sound off the bell
        if i_ == i:
            for q in range(m_):
                v = t - a - q * .17
                if 0 <= v < .5:
                    b_ = project(bake(i)["frames"][min(k, len(bake(i)["frames"]) - 1)]["cam"], (25, -14, 7.6)) or (540, 700)
                    shock(c, b_[0], b_[1], v, (0xFFE27A, 0xFFFFFF)[q % 2], 1250, .95, 0, .5)
    if 0 <= t - GLASS < .75:
        shards(c, t - GLASS)
    if i == 5:
        p = spot(5, k, "giant:mouth") or (540, 900, 1)
        notes(c, t, START[5] / FPS + .12, p[0], p[1] - 40, 260)
    if i == 23 and t > VAN + .3:
        notes(c, t, VAN + .35, 560, 820, 240)
    c.restore()
    # ---- light spills
    snap = pg.makeImageSnapshot()
    s = page("small", 270, 480).getCanvas()
    s.clear(0xFF000000)
    m = [3.2, 0, 0, 0, -2.4, 0, 3.2, 0, 0, -2.4, 0, 0, 3.2, 0, -2.4, 0, 0, 0, 1, 0]
    s.drawImageRect(snap, skia.Rect.MakeWH(270, 480), LINEAR, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(m), ImageFilter=skia.ImageFilters.Blur(8, 8)))
    c.drawImageRect(page("small", 270, 480).makeImageSnapshot(), skia.Rect.MakeWH(W, H), LINEAR, skia.Paint(BlendMode=ADD, Alphaf=.2 if red else .12))
    if not calm:
        c.drawPaint(shaded(skia.GradientShader.MakeRadial((540, 960), 1240, [0, 0, rgb(0x08030C, .5 if red else .28)], [0, .55, 1])))
    for a, kind, g, _ in HITS:                             # a short white bloom on the hardest hits, never full white
        if kind in ("big", "glass", "boom") and 0 <= t - a < .13:
            c.drawPaint(fill(0xFFF4DC, .3 * (1 - (t - a) / .13)))
    caption(c, t)
    a = pg.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
    for q, kind, g, _ in HITS:                             # the colours pull apart for a moment
        u = t - q
        if SHAKE[kind] * g > 30 and 0 <= u < .25:
            s_ = int(16 * (1 - u / .25))
            if s_:
                a = a.copy()
                a[:, s_:, 0], a[:, :-s_, 2] = a[:, :-s_, 0].copy(), a[:, s_:, 2].copy()
    return np.ascontiguousarray(a)


RINGS = [(w(1, "school", .1), 1, 9), (w(10, "bell", .15), 10, 5), (w(19, "rang"), 19, 9), (w(24, "ring", .06), 24, 6)]


# ------------------------------------------------------------------ sound
class Sound:
    def __init__(self):
        self.dur, self.clips, self.S = DUR, {}, {}

    def when(self, t):
        return float(t)


# "Pop Goes the Weasel": (note, how long) in thirds of a beat
WEASEL = [(60, 2), (60, 1), (62, 2), (62, 1), (64, 1), (67, 1), (64, 1), (60, 2), (55, 1), (60, 2), (60, 1), (62, 2), (62, 1), (64, 3), (60, 2), (55, 1),
          (60, 2), (60, 1), (62, 2), (62, 1), (64, 1), (67, 1), (64, 1), (60, 3), (69, 3), (62, 2), (65, 1), (64, 3), (60, 3)]


def van_tune(m, a, b, g, gap=.135, muffled=False, first=0):
    """The ice cream van: tinkly bells, a little out of tune. Muffled: it plays on inside his belly."""
    n = int((b - a) * SR)
    o, t = np.zeros(n + 2 * SR, np.float32), 0.0
    for q, (k, d) in enumerate((WEASEL * 3)[first:]):
        if t > b - a:
            break
        f = 440 * 2 ** ((k + 24 - 69) / 12) * (1 + .004 * math.sin(q * 2.1))
        s = m.tone(f, .9, 5, (1, .05, .45, 0, .2, .12)) + .3 * m.tone(f * 1.006, .9, 5, (1, .1, .3))
        i = int(t * SR)
        o[i:i + len(s)] += s[:len(o) - i]
        t += d * gap
    o = o[:n]
    if muffled:
        x = np.arange(n) / SR
        o = AF.band(np.tanh(o * 1.5), 90, 900) * 1.8 * (1 + .25 * np.sin(2 * np.pi * 3.3 * x))
    o[-SR // 20:] *= np.linspace(1, 0, SR // 20)
    m.add(a, o, g)


def bell_hit(m, t, g, f=560):
    x = np.arange(int(1.6 * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * k * x + k) * np.exp(-x * d) for k, a, d in ((.5, .5, 2), (1, 1, 3), (1.2, .6, 4), (1.5, .5, 5), (2, .7, 6), (2.67, .4, 9), (3.8, .3, 14), (5.4, .25, 22)))
    m.add(t, np.tanh(s * .8) + .4 * m.rng.normal(0, 1, len(x)) * np.exp(-x * 240), g)


def crunch(m, t, g):
    """Teeth coming together."""
    AF.noise(m, t, "hit", g)
    x = np.arange(int(.12 * SR)) / SR
    for q in range(6):
        m.add(t + .02 + .035 * q + .02 * rnd(q, t), AF.band(m.rng.normal(0, 1, len(x)), 700, 5200) * np.exp(-x * 42), .3 * g * (1 - q * .1))
    m.thud(t, .5 * g, 46)


def gulp(m, t, g, f=300):
    x = np.arange(int(.34 * SR)) / SR
    p = 2 * np.pi * np.cumsum(f * np.exp(-x * 7) + 90 + 260 * np.exp(-((x - .2) / .035) ** 2)) / SR
    s = np.sin(p) + .4 * np.sin(2 * p)
    m.add(t, np.tanh(1.6 * s) * np.minimum(1, x * 90) * np.minimum(1, (.34 - x) / .06), g)


def burp(m, t, g):
    x = np.arange(int(.75 * SR)) / SR
    f = 72 + 22 * np.sin(np.pi * x / .75) + 6 * np.sin(2 * np.pi * 17 * x)
    p = np.cumsum(f) / SR
    s = 2 * (p % 1) - 1
    s = AF.band(s * (1 + .8 * np.sin(2 * np.pi * 27 * x)) + .25 * m.rng.normal(0, 1, len(x)), 90, 1100)
    m.add(t, np.tanh(2.6 * s / np.abs(s).max()) * np.minimum(1, x * 30) * np.minimum(1, (.75 - x) / .25), g)


def sound(path):
    import soundfile as sf
    from scipy.signal import resample_poly
    m = Mix(Sound())
    kit = AF.drums(m.rng)
    B_ = 60 / 150
    T = [s / FPS for s in START]

    def play(t, kind, midi, secs, g):
        m.add(t, AF.note(kind, midi, secs), g, m.music)

    def band_(a, b, level=1):
        riff, prog = "x.xxo.x.xxo.x.o.", [(38, (62, 65, 69)), (34, (58, 62, 65)), (41, (60, 65, 69)), (36, (60, 64, 67))]
        for i in range(int((b - a) / (B_ / 4))):
            t, q = a + i * B_ / 4, i % 16
            root, ch = prog[i // 16 % 4]
            if riff[q] in "xo":
                play(t, "mute" if riff[q] == "x" else "gtr", root, B_ / (4 if riff[q] == "x" else 2), .15 if riff[q] == "x" else .13)
            if q % 2 == 0:
                play(t, "bass", root - 12, B_ / 2, .15)
                m.add(t, kit["hat"], .07, m.music)
            if q in ((0, 3, 6, 10, 11) if level < 2 else (0, 2, 6, 8, 10, 14)):
                m.add(t, kit["kick"], .4, m.music)
            if q in (4, 12):
                m.add(t, kit["snare"], .3, m.music)
            if i % 32 == 0:
                m.add(t, kit["crash"], .16, m.music)
            play(t, "str", ch[(0, 1, 2, 1)[q % 4]] + 12, B_ / 4, .045)
            if level > 1 and q == 0:
                for n_ in ch:
                    play(t, "choir", n_, 4 * B_, .06)

    def dread(a, secs, g=1.0):
        play(a, "brass", 26, secs, .26 * g)
        for n_ in (62, 63):
            play(a, "choir", n_, secs, .055 * g)
    dread(0, T[1])
    m.riser(.2, T[1], .3)
    band_(T[1], CHOMP - .04)
    band_(T[3], T[4] - .06)
    for q in range(int((T[5] - T[4]) / B_)):                # Tuesday: only a beat under the van's tune
        m.add(T[4] + q * B_, kit["kick"], .3, m.music)
        m.add(T[4] + (q + .5) * B_, kit["hat"], .1, m.music)
    band_(T[6], w(8, "one") - .08)
    for q in range(6):                                      # one second to spare
        m.add(w(8, "one") + q * .24, m.tone(1900 if q % 2 else 2500, .06, 90), .16)
    for n_ in (62, 65, 69):
        play(T[9], "choir", n_, T[10] - T[9], .035)
    m.riser(w(9, "my"), T[10], .1)
    dread(w(10, "rang", .3), T[12] - w(10, "rang", .3), .9)
    band_(T[12], w(17, "the", -.04), 2)
    m.riser(w(17, "he"), T[18] - .05, .4)
    band_(T[19], w(19, "again", .5), 2)
    dread(T[20], T[21] - T[20], .7)
    for q in range(5):
        m.heart(T[20] + .5 + q * .6, .5)
    m.riser(T[21], BITE, .45)
    for q, t in enumerate(GULPS):
        play(t, "gtr", (38, 41, 45)[q], .5, .2)
        m.add(t, kit["kick"], .5, m.music)
        m.add(t, kit["crash"], .14, m.music)
    band_(T[24], w(24, "ring") - .02)
    a = w(24, "ring")
    play(a, "gtr", 38, DUR - a, .2)
    play(a, "brass", 26, DUR - a, .2)
    for n_ in (62, 65, 69, 74):
        play(a, "choir", n_, DUR - a, .06)
    m.add(a, kit["crash"], .3, m.music)
    # ---- the van
    van_tune(m, T[4] + .02, w(4, "van", .06), .2)
    van_tune(m, T[5] + .05, T[6], .5, muffled=True, first=8)
    van_tune(m, VAN + .3, T[24], .26, gap=.15)
    # ---- bells
    for t0, n_, g in ((w(1, "school", -.2), 12, .24), (w(10, "bell", .15), 12, .32), (w(19, "rang", -.04), 14, .34), (w(24, "ring", .06), 13, .32)):
        for q in range(n_):
            bell_hit(m, t0 + q * .175, g * .95 ** q, 560 if q % 2 else 548)
    # ---- noises
    for t, kind, g, _ in HITS:
        if kind in ("bite", "big"):
            crunch(m, t, min(1.3, .9 * g))
            if kind == "big":
                AF.noise(m, t, "big", 1.3)
        else:
            for n_ in dict(hit=("whoosh", "hit"), glass=("crash", "hit"), boom=("boom",), stamp=("cut",), land=("hit", "crash"), ring=(), gulp=())[kind]:
                AF.noise(m, t, n_, min(1.3, g))
    for q, t in enumerate(GULPS):
        gulp(m, t, .55, 330 - 60 * q)
    gulp(m, w(4, "van", .45), .4, 260)
    m.add(GONE - .06, m.tone(700, .1, 40), .35)              # pop
    burp(m, w(15, "too", .18), .5)
    for q in range(26):                                      # glass
        m.add(GLASS + .01 + .6 * rnd(q, 1) ** 2, m.tone(2200 + 3600 * rnd(q, 2), .22, 22), .09)
    for q in range(4):
        m.add(w(12, "door", -.12 + .13 * q), m.tone(1700 + 200 * q, .09, 45, (1, .7, .5)), .22)
    for a, b in ((T[22] + GONE - T[22] + .1, T[23]), (T[18], T[19]), (T[23], VAN)):     # a lonely wind
        m.add(a, m.noise(b - a, 200, 1100), .1)
    m.add(T[23] + .3, m.tone(1500, max(.3, VAN - T[23] - .35), .4, (1, .2), slide=-.3), .1)      # something falling
    for c, i, still in CUTS:
        if c and not still:
            m.add(c / FPS - .08, m.noise(.24, 700, 6000), .13)
    vo, sr = sf.read(CLIP + "/vo.wav", dtype="float32")
    vo = resample_poly(vo, SR, sr)
    vo = np.tanh(vo / np.sqrt(np.mean(vo[np.abs(vo) > .02] ** 2)) * .19 * 1.15)
    m.vo[:len(vo)] = vo[:len(m.vo)]
    env = np.convolve((np.abs(m.vo) > .02).astype(np.float32)[::200], np.ones(40) / 40, "same")
    duck = 1 - .5 * np.clip(np.repeat(env, 200)[:len(m.vo)] * 2, 0, 1)
    o = np.tanh(m.vo * 1.25 + m.fx * .62 * (.62 + .38 * duck) + m.music * .8 * duck)[:int(DUR * SR)]
    o[-SR // 8:] *= np.linspace(1, 0, SR // 8)
    sf.write(path, o * .9, SR)
    sf.write(path[:-4] + "_voice.wav", m.vo[:len(o)], SR)
    return m


# ------------------------------------------------------------------ in and out
def unpack(job):
    i, src = job
    d = "%s/segs/%d/frames" % (CLIP, i)
    os.makedirs(d, exist_ok=True)
    for p in glob.glob(d + "/*"):
        os.remove(p)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-qscale:v", "1", "-qmin", "1", d + "/%04d.jpg"], check=True)
    bake(i)
    fs = sorted(glob.glob(d + "/*.jpg"))
    want = START[i + 1] - START[i]
    small = [np.asarray(skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(p)).resize(54, 96).toarray()[..., :3], np.float32) for p in fs]
    means = [s.mean() for s in small]
    cuts = {c - START[i] for c, j, _ in CUTS if j == i}
    odd = ["%d dark" % (k + 1) for k, v in enumerate(means) if v < 18] + ["%d bright" % (k + 1) for k, v in enumerate(means) if v > 235]
    # a glitch is one picture unlike both neighbours, which look like each other
    for k in range(1, len(small) - 1):
        d1, d2, d3 = (np.abs(small[x] - small[y]).mean() for x, y in ((k - 1, k), (k, k + 1), (k - 1, k + 1)))
        if min(d1, d2) > 22 and d3 < .5 * min(d1, d2) and k not in cuts and k + 1 not in cuts:
            odd.append("%d jumps" % (k + 1))
    return i, len(fs), want, odd


def part(job):
    a, b, path = job
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-threads", "1", "-preset", "fast", "-crf", "18",
                          "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for n in range(a, b):
        p.stdin.write(picture(n).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    return path


def small(n):
    from PIL import Image, ImageDraw
    im = Image.fromarray(picture(n)).resize((198, 352))
    i = max(j for j in range(len(BEATS)) if START[j] <= n)
    ImageDraw.Draw(im).text((4, 4), "s%d  %d" % (i, n), fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0), font_size=18)
    return im


if __name__ == "__main__":
    if sys.argv[1] == "--unpack":
        jobs = [(i, "%s/%s%02d.mp4" % (sys.argv[2].rstrip("/"), sys.argv[3], i)) for i in range(len(BEATS)) if len(sys.argv) < 5 or str(i) in sys.argv[4].split(",")]
        with Pool(4) as pool:
            for i, got, want, odd in pool.imap(unpack, jobs):
                print("scene %d: %d pictures%s %s" % (i, got, "" if got == want else " BUT %d WANTED" % want, ", ".join(odd)), flush=True)
    elif sys.argv[1] == "--stills":
        from PIL import Image
        os.makedirs(sys.argv[3], exist_ok=True)
        for n in map(int, sys.argv[2].split(",")):
            Image.fromarray(picture(n)).save("%s/%04d.png" % (sys.argv[3], n))
    elif sys.argv[1] == "--sheet":
        from PIL import Image
        ends = [c for c, _, _ in CUTS] + [N]
        ns = sorted({int(a + (b - a) * u) for a, b in zip(ends, ends[1:]) for u in (.3, .8)})
        with Pool(4) as pool:
            ims = pool.map(small, ns)
        o = Image.new("RGB", (198 * 10, 352 * -(-len(ims) // 10)))
        for k, im in enumerate(ims):
            o.paste(im, (k % 10 * 198, k // 10 * 352))
        half = -(-len(ims) // 20) * 352
        o.crop((0, 0, 1980, half)).save(sys.argv[2][:-4] + "_1.jpg", quality=86)
        o.crop((0, half, 1980, o.height)).save(sys.argv[2][:-4] + "_2.jpg", quality=86)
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
