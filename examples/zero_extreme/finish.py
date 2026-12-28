"""The "extreme" finish for a 3D story: takes the plain drawn frames and adds camera hits, zoom blur, impact frames, fire
glow, speed lines, shock rings, cracked glass, big slamming captions, loud music and hits.

    .venv/bin/python examples/zero_extreme/finish.py --stills 1,40,90 dir      (frame numbers from 0)
    .venv/bin/python examples/zero_extreme/finish.py --sound sound.wav
    .venv/bin/python examples/zero_extreme/finish.py out.mp4

Effects are pinned to points in the 3D scene (project()), so a ring sits on the hand that made it. The full-picture
impact frames are at least 0.4 s apart, to stay gentle on people who are sensitive to flashing."""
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
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(ROOT, "tools")]
import anime_fight as AF  # noqa: E402
import story  # noqa: E402
from anime_kit import (ADD, FIRE, HOT, H, SCREEN, W, bolt, clamp, crescent, dust, fill, glow, hit, out, pen, poly, radial, ramp, rgb, rnd, shaded, shock, smooth, sparks, streaks)  # noqa: E402,F401
from short_kit import SR, Mix  # noqa: E402

FPS, CLIP, BEATS = story.FPS, story.CLIP, story.PLAN.p["beats"]
START = [story.frames_of(b["_t0"], b["_t1"])[0] for b in BEATS] + [story.frames_of(BEATS[-1]["_t0"], BEATS[-1]["_t1"])[1]]
N, DUR = START[-1], START[-1] / FPS
SMOOTH = skia.SamplingOptions(skia.CubicResampler.Mitchell())
LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear)
FONT = skia.Typeface.MakeFromFile(os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf"))
SOFT = skia.Typeface.MakeFromFile(os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf"))
NIGHT = {0, 5, 6, 7, 8}


def w(i, word, d=0.0, n=0):
    """When a word of beat i is said, in seconds."""
    ws = [re.sub(r"[^a-z']", "", q.lower()) for q in BEATS[i]["text"].split()]
    return BEATS[i]["_wt"][[k for k, q in enumerate(ws) if q == word][n]] + d


CATCH = BEATS[8]["_t0"] + 0.62
BUS = w(2, "buses", .30)
BOOM = w(3, "barrier", .02)
# when, what, strength, where in the 3D scene
HITS = [(w(1, "everyone", .02), "hit", .5, (2.4, .4, 7.5)), (w(2, "throws", .05), "hit", .6, (3, -5, 9)), (BUS, "glass", 1, None), (BOOM, "boom", 1, "gran"), (w(4, "zero"), "stamp", .5, None),
        (w(5, "fire"), "boom", .8, "meteor"), (w(6, "hero"), "land", .8, (-4.6, .4, .6)), (w(6, "came"), "land", .8, (4.6, 0, .6)), (w(6, "back"), "land", .9, (0, -4.6, .6)),
        (w(6, "down"), "land", 1.2, (0, 1.6, .8)), (w(7, "just", -.04), "cut", .5, None), (CATCH, "big", 1.6, (1.5, 1, 5.4)), (w(8, "zero", -.04), "cut", .5, None), (w(8, "digit", -.05), "big", 1.2, (1.5, 1, 5.4))]
SHAKE = dict(hit=26, glass=70, boom=54, stamp=10, land=44, cut=16, big=80)
INK = [CATCH]                                       # one black, white and red picture, at the catch
LOUD = {"three": 0xFFD21F, "live": 0xFF3B30, "everyone": 0xFFD21F, "superpower": 0x33E1FF, "buses": 0xFFD21F, "sound": 0x33E1FF, "barrier": 0x33E1FF, "fire": 0xFF6A1F, "every": 0xFFD21F, "hero": 0xFFD21F,
        "flew": 0x33E1FF, "up": 0x33E1FF, "down": 0xFF3B30, "just": 0xFFD21F, "me": 0xFF3B30, "last": 0x5CFFB0, "digit": 0x5CFFB0}
_bake = {}


def bake(i):
    if i not in _bake:
        _bake[i] = json.load(open("%s/segs/%d/bake.json" % (CLIP, i)))
    return _bake[i]


def project(cam, p):
    """A 3D point -> x, y on the picture and how big one stud is there (None when it is behind the camera)."""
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
    fr = b["frames"][n]
    if where == "meteor":
        q = next((p for p in b["props"] if p.get("prop") == "meteor"), None)
        if not q or any(t <= n / FPS and not v for t, v in q.get("vis", [])[-1:]):
            return None
        ks, t = q["path"], n / FPS
        k = [np.interp(t, [a[0] for a in ks], [a[j] if len(a) > j else d for a in ks]) for j, d in ((1, 0), (2, 0), (4, 0), (5, 0), (6, 1))]
        s, e = 9 * k[4], math.radians(k[3])
        p = project(fr["cam"], (k[0], k[1] - s * math.sin(e), k[2] + s * math.cos(e)))
        return p and p + (k[4],)
    if isinstance(where, str):
        x, y, z = fr["actors"][where]["loc"]
        where = (x, y, z + 1)
    return project(fr["cam"], where or (0, 0, 4))


GRADE = {}


def grade(night):
    if night not in GRADE:
        s = 1.28 if not night else 1.18
        lr, lg, lb = .3 * (1 - s), .59 * (1 - s), .11 * (1 - s)
        m = [lr + s, lg, lb, 0, 0, lr, lg + s, lb, 0, 0, lr, lg, lb + s, 0, 0, 0, 0, 0, 1, 0]
        x = np.linspace(0, 1, 256)
        c = x + .13 * np.sin(2 * np.pi * (x - .5)) * .8                                       # deeper darks, brighter lights
        r, g, b = (c * .95 + .014, c * .86, c * .9 + .018 * (1 - x)) if night else (c * 1.03, c * 1.01, c)
        t = [[int(255 * clamp(v)) for v in q] for q in (r, g, b)]
        GRADE[night] = skia.ColorFilters.Compose(skia.TableColorFilter.MakeARGB(list(range(256)), *t), skia.ColorFilters.Matrix(m))
    return GRADE[night]


def jolt(t):
    x = y = r = z = 0
    for a, k, g, _ in HITS:
        u, amp = t - a, SHAKE[k] * g
        life = .7 if amp > 45 else .32
        if 0 <= u < life:
            q, f = amp * (1 - u / life) ** 2, int(u * 24 + .5)
            x, y, r = x + q * (rnd(f, a) * 2 - 1), y + q * (rnd(f, a, 2) * 2 - 1), r + q * .03 * (rnd(f, a, 3) * 2 - 1)
            z += amp / 500 * (1 - u / life) ** 3
    return x, y, r, z


CUTS = [(START[i] + math.ceil(c[0] * FPS - 1e-6), i) for i in range(len(BEATS)) for c in story.build(i).cuts]


def whip(n):
    """How much the camera is rushing: the pictures right after a cut, and right before one, smear."""
    k = 0.0
    for c, i in CUTS:
        if i == 4 or c == 0:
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


def caption(c, t):
    i = max(j for j, b in enumerate(BEATS) if t >= b["_t0"] - 1e-6 or j == 0)
    b = BEATS[i]
    ws, ts = b["text"].split(), b["_wt"]
    k = [j for j, a in enumerate(ts) if t >= a - .02]
    if not k:
        return
    j = k[-1]
    word, u = re.sub(r"[.,?!]", "", ws[j]), t - ts[j] + .02
    hold = {4: .9, 7: .75, 8: 1.2}.get(i, .6)
    if j == len(ws) - 1 and u > hold:
        return
    if i == 4:                                             # the quiet joke: small and plain
        text(c, word.lower(), 540, 1400, 92, 0xFFFFFF, face=SOFT)
        return
    key = word.lower()
    col = LOUD.get(key, 0xFFFFFF)
    big = col != 0xFFFFFF
    pop = 1 + (.75 if big else .35) * (1 - clamp(u / .11)) ** 2 + (.02 * math.sin(t * 60) if big and u < .3 else 0)
    tilt = (-4 if j % 2 else 4) * (1 if big else .35)
    text(c, word.upper(), 540, 560 if i == 6 else 1390, 215 if big else 158, col, tilt=tilt, k=pop, wide=900)


def crack(c, u, a):
    """The bus went into the screen."""
    x0, y0 = 600, 820
    for ring_ in range(1, 6):
        pts = [(x0 + math.cos(q / 14 * 2 * math.pi + .3 * rnd(q, ring_)) * ring_ ** 1.5 * 100 * (.8 + .5 * rnd(q, ring_, 1)), y0 + math.sin(q / 14 * 2 * math.pi + .3 * rnd(q, ring_)) * ring_ ** 1.5 * 115 * (.8 + .5 * rnd(q, ring_, 1))) for q in range(14)]
        for q in range(14):
            if rnd(q, ring_, 5) < .62:
                c.drawLine(*pts[q], *pts[(q + 1) % 14], pen(0xFFFFFF, 8 - ring_ * .8, a * .9))
                c.drawPath(poly([(x0, y0), pts[q], pts[(q + 1) % 14]]), fill(0xFFFFFF, a * (.05 + .16 * rnd(q, ring_, 9))))
    for q in range(17):
        an, p = q / 17 * 2 * math.pi + .4 * rnd(q, 8), (x0, y0)
        for s in range(1, 8):
            an += .35 * (rnd(q, s) - .5)
            e = (p[0] + math.cos(an) * 170, p[1] + math.sin(an) * 170)
            c.drawLine(*p, *e, pen(0xFFFFFF, max(3, 15 - 2 * s), a))
            c.drawLine(p[0] + 4, p[1] + 5, e[0] + 4, e[1] + 5, pen(0x10131C, max(1, 5 - s), a * .5))
            p = e
    glow(c, x0, y0, 260, 0xFFFFFF, .5 * a, .1)


_page = {}


def page(name, a, b):
    if name not in _page:
        _page[name] = skia.Surface(a, b)
    return _page[name]


def raw(n):
    i = max(j for j in range(len(BEATS)) if START[j] <= n)
    p = "%s/segs/%d/frames/%04d.png" % (CLIP, i, n - START[i] + 1)
    return i, skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(p))


def inked(n, im):
    """The plain picture turned into black, red and white ink, with lines rushing to the hand."""
    i, k = raw(n)[0], n - max(s for s in START if s <= n)
    pg = page("ink", W, H)
    c = pg.getCanvas()
    c.drawImageRect(im, skia.Rect.MakeWH(W, H), SMOOTH)
    v = pg.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.uint16).sum(2)
    lo, hi = np.percentile(v, (38, 74))
    o = np.full((H, W, 4), 255, np.uint8)
    o[v < hi, :3], o[v < lo, :3] = (226, 28, 40), (10, 5, 16)
    c.drawImage(skia.Image.fromarray(o, colorType=skia.kRGBA_8888_ColorType), 0, 0)
    g = project(bake(i)["frames"][k]["cam"], (1.5, 1, 5.5))
    for q in range(70):
        a, r0 = rnd(q, n) * 6.283, 330 + 420 * rnd(q, 2)
        b, e = .012 + .02 * rnd(q, 3), 2300
        c.drawPath(poly([(g[0] + r0 * math.cos(a), g[1] + r0 * math.sin(a)), (g[0] + e * math.cos(a - b), g[1] + e * math.sin(a - b)), (g[0] + e * math.cos(a + b), g[1] + e * math.sin(a + b))]), fill((0x0A0510, 0xFFFFFF)[q % 2]))
    c.drawPath(poly([(g[0] + (230 if q % 2 else 90) * math.cos(q * math.pi / 11), g[1] + (230 if q % 2 else 90) * math.sin(q * math.pi / 11)) for q in range(22)]), fill(0xFFFFFF))
    return np.ascontiguousarray(pg.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3])


def picture(n):
    t, (i, im) = n / FPS, raw(n)
    if any(0 <= t - a < 2 / FPS - .01 for a in INK):
        return inked(n, im)
    k, night = n - START[i], i in NIGHT
    cam = bake(i)["frames"][k]["cam"]
    pg = page("main", W, H)
    c = pg.getCanvas()
    c.resetMatrix()
    c.clear(0xFF000000)
    jx, jy, jr, jz = jolt(t)
    sm = whip(n)
    met = spot(i, k, "meteor") if night else None
    cx, cy = 540, 900
    c.save()
    c.translate(540 + jx, 960 + jy)
    c.rotate(jr)
    z = 1.045 + jz
    c.scale(z, z)
    c.translate(-540, -960)
    base = skia.Paint(ColorFilter=grade(night), AntiAlias=True)
    c.drawImageRect(im, skia.Rect.MakeWH(W, H), SMOOTH, base)
    if sm > .05:                                           # rushing: the picture smears out from the middle
        for q in range(1, 9):
            f = 1 + .013 * q * sm
            c.save()
            c.translate(cx, cy)
            c.scale(f, f)
            c.translate(-cx, -cy)
            base.setAlphaf(1 / (q + 1))
            c.drawImageRect(im, skia.Rect.MakeWH(W, H), LINEAR, base)
            c.restore()
    # ---- fire in the sky
    if met:
        mx, my, mk, ms = met
        R = 9 * ms * mk
        a = .24 + .04 * math.sin(t * 31) + .05 * math.sin(t * 47)
        near = clamp(1.3 - R / 1500)
        glow(c, mx, my, min(2600, R * 3.2), 0xFF4A10, a * (.35 + .65 * near) * (.45 if i == 8 and t > CATCH else 1), .04)
        glow(c, mx, my, min(1500, R * 1.9), HOT, .07 * near, .1)
    if night:
        c.drawPaint(shaded(skia.GradientShader.MakeLinear([(0, 0), (0, H)], [rgb(0xB01C10, .30), rgb(0x701038, .09), rgb(0xFF5A14, .03)], [0, .5, 1]), SCREEN))
        for q in range(46):                                # sparks drifting up
            s = .5 + rnd(q, 3)
            y = (rnd(q, 1) * 2100 - t * 520 * s) % 2100 - 90
            x = rnd(q, 2) * 1180 - 50 + 50 * math.sin(t * 2.2 * s + q)
            r = 3 + 6 * rnd(q, 4) ** 3
            c.drawLine(x, y, x + 6 * math.sin(t + q), y + 26 * s, pen((HOT, FIRE)[q % 2], r, .85, ADD))
            glow(c, x, y, r * 6, FIRE, .3)
    # ---- each moment
    if i == 0 and t < w(0, "three", .12):
        radial(c, 540, 1000, 560, 0xFFB070, int(t * 12), 46, .55)
    if i == 0 and t > w(0, "to"):
        radial(c, 540, 960, 620 - 220 * ramp(t, w(0, "to"), 1.7), 0xFFC080, int(t * 12), 64, .75)
    if i == 1 and k < 18:
        radial(c, 560, 760, 520, 0xFFFFFF, int(t * 12), 54, .7 * ramp(k, 2, 10))
    if i == 1 and t > w(1, "with", -.05):
        radial(c, 540, 960, 520, 0xFFFFFF, int(t * 12), 60, .75)
    if i == 2 and t > w(2, "throws", .08):
        radial(c, 560, 800, 480, 0xFFFFFF, int(t * 12), 66, .8)
    if i == 3:
        g = spot(3, k, "gran")
        if g:
            for q in range(26):                            # wind off grandma
                y, L = rnd(q, int(t * 12)) * H, 240 + 520 * rnd(q, 2, int(t * 12))
                x = rnd(q, 5, int(t * 12)) * 1300 - 200
                c.drawLine(x, y, x + L, y + L * .06, pen(0xFFFFFF, 2 + 5 * rnd(q, 6), .5, SCREEN))
            v = t - BOOM
            if 0 <= v < .6:
                for q in range(3):
                    shock(c, g[0], g[1], v - .07 * q, (0xFFFFFF, 0x9FE8FF, 0xFFFFFF)[q], 1500, .92, 12, .55)
                glow(c, g[0], g[1], 760, 0xBFF0FF, .8 * (1 - v / .6))
    if i == 5 and t > w(5, "every"):
        radial(c, 540, 700, 560, 0xFFC890, int(t * 12), 54, .6)
    if i == 7:
        radial(c, 540, 860, 600, 0xFF9050, int(t * 12), 48, .5)
        if t > w(7, "just"):                               # lightning runs off him
            for q in range(5):
                an = rnd(q, int(t * 12)) * 6.28
                p = (540 + 300 * math.cos(an), 900 + 340 * math.sin(an))
                bolt(c, p, (540 + 760 * math.cos(an + .3), 900 + 960 * math.sin(an + .3)), HOT, int(t * 12) + q, 7, .2, .95)
    if i == 8:
        g = project(cam, (1.5, 1, 5.5))
        v = t - CATCH
        if v < 0:
            radial(c, 620, 1050, 500, 0xFFB070, int(t * 12), 70, .85)
        elif g and t < w(8, "zero", -.05) or t > w(8, "digit", -.06):
            v = v if t < w(8, "zero") else t - w(8, "digit", -.05)
            if v < .8:
                for q in range(4):
                    shock(c, g[0], g[1], v - .08 * q, (0xFFFFFF, HOT, FIRE, 0xFFFFFF)[q], 1700, .8 if q % 2 else 1, 0, .7)
                hit(c, g[0], g[1], v, FIRE, 420, 7)
                sparks(c, g[0], g[1], v, 60, HOT, 2600, 5, dur=.75)
            for q in range(6):
                an = rnd(q, int(t * 12), 4) * 6.28
                bolt(c, (g[0], g[1]), (g[0] + 640 * math.cos(an), g[1] + 700 * math.sin(an)), (HOT, 0xFFFFFF)[q % 2], int(t * 12) * 9 + q, 7, .2, .9 * clamp(1.6 - v))
            if v > .1:
                radial(c, g[0], g[1], 640, 0xFFD774, int(t * 12), 50, .45)
    for a, kind, g, where in HITS:
        v = t - a
        if kind in ("land", "hit") and 0 <= v < .5:
            p = spot(i, k, where)
            if p:
                hit(c, p[0], p[1], v, 0xFFE0B0 if kind == "land" else 0xFFFFFF, 170 * g, int(a * 10))
                if kind == "land":
                    dust(c, p[0], p[1] + 30, v, 9, int(a * 9), 900, 85, dur=.5, rise=40)
                    shock(c, p[0], p[1], v, 0xFFFFFF, 1000, .35, 0, .4)
    c.restore()
    if i == 2 and t >= BUS or i == 3 and k < 7:            # the glass breaks, then the next shot is behind it for a moment
        crack(c, t - BUS, 1 if i == 2 else 1 - k / 7)
    if i == 4:                                             # everything goes flat and silent
        c.drawPaint(fill(0x20242C, .16))
    # ---- light spills
    snap = pg.makeImageSnapshot()
    s = page("small", 270, 480).getCanvas()
    s.clear(0xFF000000)
    m = [3.2, 0, 0, 0, -2.3, 0, 3.2, 0, 0, -2.3, 0, 0, 3.2, 0, -2.3, 0, 0, 0, 1, 0]
    s.drawImageRect(snap, skia.Rect.MakeWH(270, 480), LINEAR, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(m), ImageFilter=skia.ImageFilters.Blur(8, 8)))
    c.drawImageRect(page("small", 270, 480).makeImageSnapshot(), skia.Rect.MakeWH(W, H), LINEAR, skia.Paint(BlendMode=ADD, Alphaf=.3 if night else .16))
    c.drawPaint(shaded(skia.GradientShader.MakeRadial((540, 960), 1240, [0, 0, rgb(0x08030C, .62 if night else .35)], [0, .55, 1])))
    for a, kind, g, _ in HITS:                             # a short white bloom on the hardest hits, never full white
        if kind in ("big", "glass", "boom") and 0 <= t - a < .13:
            c.drawPaint(fill(0xFFF4DC, .42 * (1 - (t - a) / .13)))
    caption(c, t)
    a = pg.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
    for q, kind, g, _ in HITS:                             # the colours pull apart for a moment
        u = t - q
        if SHAKE[kind] * g > 30 and 0 <= u < .25:
            s_ = int(18 * (1 - u / .25))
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
    f = Sound()
    m = Mix(f)
    kit = AF.drums(m.rng)
    B_ = 60 / 150

    def play(t, kind, midi, secs, g):
        m.add(t, AF.note(kind, midi, secs), g, m.music)

    def beat_(a, b, level):
        riff, prog = "x.xxo.x.xxo.x.o.", [(38, (62, 65, 69)), (34, (58, 62, 65)), (41, (60, 65, 69)), (36, (60, 64, 67))]
        for i in range(int((b - a) / (B_ / 4))):
            t, q = a + i * B_ / 4, i % 16
            root, ch = prog[i // 16 % 4]
            if riff[q] == "x":
                play(t, "mute", root, B_ / 4, .15)
            elif riff[q] == "o":
                play(t, "gtr", root, B_ / 2, .13)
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
    T = [b["_t0"] for b in BEATS] + [DUR]
    play(0, "brass", 26, 1.6, .28)                          # dread, then the drop on "In this town"
    play(0, "choir", 62, 1.6, .06)
    play(0, "choir", 63, 1.6, .05)
    m.riser(.2, T[1], .3)
    beat_(T[1], T[4] - .12, 1)
    beat_(T[5], T[7] - .12, 2)
    for q in range(4):                                      # only a heartbeat before the catch
        m.heart(T[7] + .02 + q * .42, .7)
    m.riser(T[7], CATCH, .42)
    play(CATCH + .55, "choir", 50, 2.2, .06)
    play(CATCH + .55, "choir", 57, 2.2, .05)
    m.riser(w(8, "turns"), w(8, "digit", -.05), .22)
    a = w(8, "digit", -.05)
    play(a, "gtr", 38, DUR - a, .2)
    play(a, "brass", 26, DUR - a, .24)
    for n_ in (62, 65, 69, 74):
        play(a, "choir", n_, DUR - a, .07)
    m.add(a, kit["crash"], .3, m.music)
    # noises
    AF.noise(m, 0.02, "aura", .8)
    m.whoosh(0, .3)
    m.sfx(w(4, "me", .28), "ui_error_2", .001)
    for t, kind, g, _ in HITS:
        for n_ in dict(hit=("whoosh", "hit"), glass=("crash", "hit"), boom=("boom", "whoosh"), stamp=(), land=("hit", "crash"), cut=("cut",), big=("big", "boom"))[kind]:
            AF.noise(m, t, n_, min(1.3, g))
    for q in range(16):                                     # glass
        m.add(BUS + .02 + .5 * rnd(q, 1) ** 2, m.tone(2200 + 3400 * rnd(q, 2), .22, 24), .09)
    m.sfx(w(4, "zero"), "ui_error_0", .32)
    m.sfx(T[4] - .1, "ui_scratch_1", .4)                    # the music trips over
    for q in range(3):                                      # counting up to a billion
        m.pops([w(8, "zero") + .055 * j + .3 * q for j in range(5)], .1)
    m.sfx(w(8, "digit"), "ui_maximize_0", .3)
    for c, i in CUTS:
        if i != 4 and c:
            m.add(c / FPS - .08, m.noise(.24, 700, 6000), .15)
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


def part(job):
    a, b, path = job
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-threads", "1", "-preset", "fast", "-crf", "18",
                          "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for n in range(a, b):
        p.stdin.write(picture(n).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    return path


if __name__ == "__main__":
    if sys.argv[1] == "--stills":
        from PIL import Image
        os.makedirs(sys.argv[3], exist_ok=True)
        for n in map(int, sys.argv[2].split(",")):
            Image.fromarray(picture(n)).save("%s/%04d.png" % (sys.argv[3], n))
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
