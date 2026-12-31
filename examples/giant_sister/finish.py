"""The "extreme" finish for My Giant Little Sister: takes the plain drawn frames (bounce/clips/giant_sister/segs) and adds camera hits,
smears, speed lines, shock rings, dust, slamming captions, loud music and noises.

    .venv/bin/python examples/giant_sister/finish.py --unpack <folder with ls_00.mp4 ...>
    .venv/bin/python examples/giant_sister/finish.py --bakes                  (only the scene data, needed once after a plan change)
    .venv/bin/python examples/giant_sister/finish.py --sheet out.jpg [n per beat] [beats, e.g. 3,7]
    .venv/bin/python examples/giant_sister/finish.py --stills 1,40,90 dir     (frame numbers from 0)
    .venv/bin/python examples/giant_sister/finish.py --sound sound.wav
    .venv/bin/python examples/giant_sister/finish.py --thumb thumbnail.jpg
    .venv/bin/python examples/giant_sister/finish.py out.mp4

Growing, shrinking and giant footsteps are read from the plan, so their shakes and noises always sit on the picture."""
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
from anime_kit import ADD, H, SCREEN, W, clamp, dust, fill, glow, hit, pen, radial, ramp, rgb, rnd, shaded, shock, sparks  # noqa: E402
from short_kit import SR, Mix  # noqa: E402

FPS, CLIP, BEATS = story.FPS, story.DRAWN, story.PLAN.p["beats"]
START = [story.frames_of(b["_t0"], b["_t1"])[0] for b in BEATS] + [story.frames_of(BEATS[-1]["_t0"], BEATS[-1]["_t1"])[1]]
N, DUR = START[-1], START[-1] / FPS
SMOOTH = skia.SamplingOptions(skia.CubicResampler.Mitchell())
LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear)
FONT = skia.Typeface.MakeFromFile(os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf"))
SOFT = skia.Typeface.MakeFromFile(os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf"))


def w(i, word, d=0.0, n=0):
    """When a word of beat i is said, in seconds."""
    ws = [re.sub(r"[^a-z']", "", q.lower()) for q in BEATS[i]["text"].split()]
    return BEATS[i]["_wt"][[k for k, q in enumerate(ws) if q == word][n]] + d


def growing():
    """Every change of size in the plan: (when, beat, who, from, to)."""
    o = []
    for i, b in enumerate(BEATS):
        size = dict(b.get("sizes", {}))
        for d in sorted((d for d in b["do"] if d["do"] == "grow"), key=lambda d: story.plan_story._at(b, d["at"], START[i] / FPS)):
            a, s = size.get(d["who"], 1), d["to"]
            o.append((START[i] / FPS + story.plan_story._at(b, d["at"], START[i] / FPS), i, d["who"], a, s))
            size[d["who"]] = s
    return o


GROW = growing()
_bake = {}


def bake(i):
    if i not in _bake:
        _bake[i] = json.load(open("%s/segs/%d/bake.json" % (CLIP, i)))
    return _bake[i]


STEPS = [(START[i] / FPS + e["t"], i, e["actor"]) for i in range(len(BEATS)) if os.path.exists("%s/segs/%d/bake.json" % (CLIP, i)) for e in bake(i)["effects"] if e["kind"] == "stomp" and START[i] / FPS + e["t"] < START[i + 1] / FPS - .04]
ROOF, CEIL, KICK = w(3, "straight"), START[11] / FPS + .04, w(13, "kicked", .10)
SHOP1, SHOP2, SCHOOL = w(17, "smashed", .05), w(17, "shops", .03), w(18, "school", .02)
SPLAT, FREEZE, BACK = w(26, "landed"), w(25, "ever", .35), w(25, "ever", 1.05)
LOOK, MUM = w(30, "house", .47), w(30, "house", .95)
# when, what, strength, where in the 3D scene (a name = that actor's feet)
HITS = [(w(0, "feet", .10), "hit", .6, None), (w(2, "stood"), "stab", 1, (.55, 1.15, .1)), (ROOF, "boom", 1, (0, -9, 15)), (w(4, "homework", -.02), "hit", .5, None), (w(6, "shrink"), "land", .5, "dex"),
        (CEIL, "boom", 1, (0, -9, 15)), (w(12, "clouds"), "hit", .7, None), (KICK, "big", 1.0, (0, 20, 5)), (w(14, "stop"), "hit", .5, None), (w(16, "two"), "hit", .9, None),
        (SHOP1, "boom", .9, (-15, 14, 1)), (SHOP2, "big", .9, (15, 6, 1)), (SCHOOL, "big", 1.2, (0, 0, 1)), (w(20, "yelled"), "hit", .4, None), (w(24, "me"), "hit", .4, None),
        (w(26, "slipped"), "hit", .5, None), (SPLAT, "splat", 1, (1.5, 14, 74)), (w(30, "house", 1.27), "big", .8, None)]
SHAKE = dict(hit=26, stab=34, boom=54, land=44, big=80, splat=40, step=30, grow=22)
LOUD = {"two": 0xFFD21F, "hundred": 0xFFD21F, "fault": 0xFF3B30, "angrier": 0xFF3B30, "bigger": 0xFFD21F, "brick": 0xFF3B30, "roof": 0xFFD21F, "homework": 0xFF3B30, "laugh": 0x5CFFB0, "smallest": 0x33E1FF, "cake": 0xFF7AC0,
        "ceiling": 0xFFD21F, "clouds": 0x33E1FF, "kicked": 0xFF3B30, "bus": 0xFFD21F, "stop": 0xFF3B30, "angry": 0xFF3B30, "smashed": 0xFF3B30, "shops": 0xFFD21F, "school": 0xFFD21F, "cheered": 0x5CFFB0,
        "sorry": 0x33E1FF, "crumb": 0x33E1FF, "nose": 0xFFD21F, "huge": 0x33E1FF, "worst": 0xFF3B30, "dance": 0xFF7AC0, "slipped": 0xFF3B30, "giant": 0x8BEA3A, "bogey": 0x8BEA3A, "laughed": 0x5CFFB0, "shrank": 0x33E1FF, "perfect": 0x5CFFB0, "house": 0xFF3B30}
ROOMS = {2, 4, 7, 9, 10}                              # bright indoor walls: hold the whites back
QUIET = {5, 7, 9, 29}                                 # small plain captions, no effects: the silences make the loud parts loud
JOLTS = [(a, SHAKE[k] * g) for a, k, g, _ in HITS] + [(a, SHAKE["step"] * (.35 if i == 5 else 1)) for a, i, _ in STEPS] + [(a, SHAKE["grow"] * min(1.6, .5 + s / 12)) for a, i, _, r, s in GROW if s > r]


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
    fr = bake(i)["frames"][n]
    if isinstance(where, str):
        where = fr["actors"][where]["loc"][:2] + [.3] if isinstance(fr["actors"][where]["loc"], list) else (*fr["actors"][where]["loc"][:2], .3)
    return project(fr["cam"], where) if where else (W / 2, H / 2, 20)


GRADE = {}


def grade(kind):
    if kind not in GRADE:
        s = dict(day=1.24, night=1.15, sad=.75, room=1.2)[kind]
        lr, lg, lb = .3 * (1 - s), .59 * (1 - s), .11 * (1 - s)
        m = [lr + s, lg, lb, 0, 0, lr, lg + s, lb, 0, 0, lr, lg, lb + s, 0, 0, 0, 0, 0, 1, 0]
        x = np.linspace(0, 1, 256)
        c = x + .10 * np.sin(2 * np.pi * (x - .5)) * .8                                       # deeper darks, brighter lights
        r, g, b = (c * .92, c * .92, c * 1.03 + .02 * (1 - x)) if kind == "night" else (c * .9, c * .885, c * .875) if kind == "room" else (c * 1.03, c * 1.01, c)
        t = [[int(255 * clamp(v)) for v in q] for q in (r, g, b)]
        GRADE[kind] = skia.ColorFilters.Compose(skia.TableColorFilter.MakeARGB(list(range(256)), *t), skia.ColorFilters.Matrix(m))
    return GRADE[kind]


def jolt(t):
    x = y = r = z = 0
    for a, amp in JOLTS:
        u = t - a
        life = .7 if amp > 45 else .32
        if 0 <= u < life:
            q, f = amp * (1 - u / life) ** 2, int(u * 24 + .5)
            x, y, r = x + q * (rnd(f, a) * 2 - 1), y + q * (rnd(f, a, 2) * 2 - 1), r + q * .03 * (rnd(f, a, 3) * 2 - 1)
            z += amp / 500 * (1 - u / life) ** 3
    return max(-90, min(90, x)), max(-90, min(90, y)), r, min(z, .2)


CUTS = [(START[i] + math.ceil(c[0] * FPS - 1e-6), i) for i in range(len(BEATS)) for c in story.build(i).cuts]


def whip(n):
    """How much the camera is rushing: the pictures right after a cut, and right before one, smear."""
    k = 0.0
    for c, i in CUTS:
        if i in QUIET or c == 0 or abs(c / FPS - FREEZE) < .1 or abs(c / FPS - BACK) < .1 or abs(c / FPS - LOOK) < .1:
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


# caption heights on the 1920-high picture: beat -> height, or {shot number: height}, where the usual place would cover a face
USUAL = 1390
PLACE = {4: {1: 1540}, 7: {1: 1600}, 9: {0: 1640, 1: 1500}, 15: {0: 1640}, 16: {0: 1640}, 23: 1640, 24: {2: 1640}, 25: {1: 330, 2: 330}, 30: {0: 1570}}


def caption(c, t):
    i = max(j for j, b in enumerate(BEATS) if t >= b["_t0"] - 1e-6 or j == 0)
    b = BEATS[i]
    ws, ts = b["text"].split(), b["_wt"]
    k = [j for j, a in enumerate(ts) if t >= a - .02]
    if not k:
        return
    j = k[-1]
    word, u = re.sub(r'[.,?!"]', "", ws[j]), t - ts[j] + .02
    end = j == len(ws) - 1 or ts[j + 1] - ts[j] > .75
    if end and u > {5: .8, 9: .7, 30: .45}.get(i, .6):
        return
    y = PLACE.get(i, USUAL)
    if isinstance(y, dict):
        n = int(round(t * FPS))
        y = y.get(sum(1 for f, q in CUTS if q == i and f <= n) - 1, USUAL)
    if i in QUIET:                                         # the quiet jokes: small and plain
        text(c, word if word in ("I", "I'm") else word.lower(), 540, y, 128, 0xFFFFFF, face=SOFT)
        return
    col = LOUD.get(word.lower(), 0xFFFFFF)
    big = col != 0xFFFFFF
    pop = 1 + (.75 if big else .35) * (1 - clamp(u / .11)) ** 2 + (.02 * math.sin(t * 60) if big and u < .3 else 0)
    tilt = (-4 if j % 2 else 4) * (1 if big else .35)
    size = 215 if big else 158
    if i == 1 and word.lower() in ("bigger", "grow"):
        size = 270
    if i == 20 and word.lower() == "crumb":                # said by someone the size of one
        size = 90
    text(c, word.upper(), 540, y, size, col, tilt=tilt, k=pop, wide=820)


_page = {}


def page(name, a, b):
    if name not in _page:
        _page[name] = skia.Surface(a, b)
    return _page[name]


def raw(n):
    i = max(j for j in range(len(BEATS)) if START[j] <= n)
    p = "%s/segs/%d/frames/%04d.png" % (CLIP, i, n - START[i] + 1)
    return i, skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(p))


def picture(n):
    t, (i, im) = n / FPS, raw(n)
    k = n - START[i]
    pg = page("main", W, H)
    c = pg.getCanvas()
    c.resetMatrix()
    c.clear(0xFF000000)
    jx, jy, jr, jz = jolt(t)
    sm = whip(n)
    kind = "night" if i == 8 else "sad" if i == 5 or FREEZE <= t < BACK or i == 30 and t < MUM else "room" if i in ROOMS else "day"
    cx, cy = 540, 900
    c.save()
    c.translate(540 + jx, 960 + jy)
    c.rotate(jr)
    z = 1.045 + jz
    c.scale(z, z)
    c.translate(-540, -960)
    base = skia.Paint(ColorFilter=grade(kind), AntiAlias=True)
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
    # ---- each moment
    beat12 = int(t * 12)

    def lines(a, b, x=540, y=960, r=560, col=0xFFFFFF, k=60, al=.7):
        if a <= t < b:
            radial(c, x, y, r, col, beat12, k, al * min(1, (t - a) / .1))
    lines(0, w(0, "is"), y=900, r=640, al=.55)
    lines(w(0, "feet"), w(0, "and"), y=900, r=640, col=0xFFB0A0)
    lines(w(3, "through"), START[4] / FPS, y=900, r=620)
    lines(w(4, "homework"), START[5] / FPS, y=820, r=620, col=0xFFB0A0)
    lines(START[10] / FPS, w(12, "clouds"), y=760, r=600, k=70)
    lines(w(12, "clouds"), START[13] / FPS, y=860, r=660, col=0xFFB0A0)
    lines(KICK + .05, w(13, "into"), y=900, r=520, k=80, al=.85)
    lines(START[14] / FPS, w(14, "at"), y=900, r=640, col=0xFFB0A0)
    lines(w(15, "angry"), START[16] / FPS, y=760, r=600, col=0xFFB0A0)
    lines(w(16, "two"), START[17] / FPS, y=900, r=680, col=0xFFB0A0)
    lines(w(20, "sorry"), w(20, "sorry", .2), y=1000, r=560)
    lines(w(26, "slipped"), w(26, "and"), y=900, r=560)
    lines(MUM, DUR, y=700, r=620, col=0xFF9080, k=70, al=.8)
    for a, q, who, r0, r1 in GROW:                         # every growth spurt punches the air outwards
        v = t - a
        if q == i and r1 > r0 and 0 <= v < .45 and k < len(bake(i)["frames"]):
            lo = bake(i)["frames"][k]["actors"][who]["loc"]
            p = project(bake(i)["frames"][k]["cam"], (lo[0], lo[1], 2.6 * bake(i)["frames"][k]["actors"][who].get("size", 1)))
            if p:
                shock(c, clamp(p[0] / W) * W, clamp(p[1] / H) * H, v, 0xFFE9C8, 1500, 1, 0, .45)
        if q == i and r1 < r0 and 0 <= v < .3:
            radial(c, 540, 960, 620, 0x9FFFD8, beat12, 40, .5 * (1 - v / .3))
    if i == 24 and t > w(24, "took"):                      # the breath: air rushing up her nose
        g = spot(24, k, (0, 13, 79.6))
        a = ramp(t, w(24, "took"), w(24, "huge", .1))
        for q in range(54):
            s = (rnd(q, 1) + t * (1.5 + rnd(q, 5))) % 1
            an, r = rnd(q, 2) * 6.283, 1500 * (1 - s) ** 1.4 + 60
            x, y = g[0] + r * math.cos(an), g[1] + r * math.sin(an)
            c.drawLine(x, y, x + .22 * r * math.cos(an), y + .22 * r * math.sin(an), pen(0xFFFFFF, 3 + 6 * (1 - s), .75 * a * min(1, s * 4), SCREEN))
    if i == 20 and w(20, "i'm") - .02 <= t < w(20, "sorry", .2):    # his tiny shout
        for q in range(3):
            u = ((t - w(20, "i'm")) * 2.4 + q / 3) % 1
            g = spot(20, k, "me")
            if g:
                c.drawCircle(g[0], g[1] - 200, 160 + 500 * u, pen(0xFFFFFF, 10 * (1 - u) + 1, .7 * (1 - u)))
    if i == 27 and t < w(27, "shrank"):                    # the laugh shakes the sky
        for q in range(4):
            u = (t * 3 + q / 4) % 1
            c.drawCircle(540, 1000, 420 + 900 * u, pen(0xFFFFFF, 16 * (1 - u) + 2, .4 * (1 - u), SCREEN))
    if i == 28 or i == 27 and t > w(27, "down", .1):       # sparkles on the happy ending
        for q in range(16):
            s = (t * .9 + rnd(q, 3)) % 1
            x, y, r = rnd(q, 1) * W, 200 + rnd(q, 2) * 900 + 200 * s, 26 * math.sin(math.pi * s) * (.5 + rnd(q, 4))
            for a in (0, 1):
                c.drawLine(x - r * (1 - a), y - r * a, x + r * (1 - a), y + r * a, pen(0xFFF3B0, 6, .9 * math.sin(math.pi * s), ADD))
    v = t - w(13, "town", .15)
    if i == 13 and 0 <= v < .45:                           # the bus lands: a tiny twinkle in the distance
        g = spot(13, k, (14, 560, 330))
        for a in range(4):
            q, z_ = a * math.pi / 4, (130 if a % 2 == 0 else 60) * math.sin(math.pi * v / .45)
            c.drawLine(g[0] - z_ * math.cos(q), g[1] - z_ * math.sin(q), g[0] + z_ * math.cos(q), g[1] + z_ * math.sin(q), pen(0xFFFFFF, 9))
    for a, q, who in STEPS:                                # giant feet
        v = t - a
        if q == i and 0 <= v < .5 and i != 5:
            p = spot(i, k, who)
            if p and -300 < p[0] < W + 300 and 0 < p[1] < H + 200:
                dust(c, p[0], p[1], v, 8, int(a * 9), 900, 80, dur=.5, rise=40)
    for a, kind, g, where in HITS:
        v = t - a
        if START[i] / FPS - .02 <= a and 0 <= v < .6 and k < len(bake(i)["frames"]):
            p = spot(i, k, where)
            if not p or a >= START[i + 1] / FPS:
                continue
            if kind == "splat":
                for q in range(34):                        # bits of bogey fly at the screen
                    an, s = rnd(q, 1) * 6.283, 500 + 1500 * rnd(q, 2)
                    r = (18 + 50 * rnd(q, 3)) * (1 - v / .6)
                    x, y = p[0] + math.cos(an) * s * v, p[1] + math.sin(an) * s * v + 1500 * v * v
                    c.drawCircle(x, y, r + 6, fill(0x2F6B12))
                    c.drawCircle(x, y, r, fill(0x8BEA3A))
                    c.drawCircle(x - r * .3, y - r * .3, r * .3, fill(0xFFFFFF, .7))
                continue
            if where is None:                              # only a shake, a noise and a bloom
                continue
            if where:
                hit(c, p[0], p[1], v, 0xFFE0B0, 200 * g, int(a * 10))
            if kind in ("boom", "big", "land"):
                shock(c, p[0], p[1], v, 0xFFFFFF, 1500, .45, 0, .5)
                dust(c, p[0], p[1] + 40, v, 12, int(a * 9), 1100, 120, dur=.6, rise=90)
            if kind == "big":
                sparks(c, p[0], p[1], v, 40, 0xFFE9B0, 2400, 5, dur=.6)
    c.restore()
    # ---- light spills
    snap = pg.makeImageSnapshot()
    s = page("small", 270, 480).getCanvas()
    s.clear(0xFF000000)
    m = [3.2, 0, 0, 0, -2.5, 0, 3.2, 0, 0, -2.5, 0, 0, 3.2, 0, -2.5, 0, 0, 0, 1, 0]
    s.drawImageRect(snap, skia.Rect.MakeWH(270, 480), LINEAR, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(m), ImageFilter=skia.ImageFilters.Blur(8, 8)))
    c.drawImageRect(page("small", 270, 480).makeImageSnapshot(), skia.Rect.MakeWH(W, H), LINEAR, skia.Paint(BlendMode=ADD, Alphaf=.05 if kind == "room" else .12))
    c.drawPaint(shaded(skia.GradientShader.MakeRadial((540, 960), 1240, [0, 0, rgb(0x08030C, .6 if kind == "night" else .32)], [0, .55, 1])))
    if t >= MUM:                                           # Mum turns the whole picture red
        c.drawPaint(shaded(skia.GradientShader.MakeRadial((540, 900), 1300, [0, rgb(0xC01010, .1), rgb(0xC01010, .55)], [0, .5, 1]), a=ramp(t, MUM, MUM + .3)))
    for a, kind, g, _ in HITS:                             # a short warm bloom on the hardest hits, never full white
        if kind in ("big", "boom") and 0 <= t - a < .13:
            c.drawPaint(fill(0xFFF4DC, .34 * (1 - (t - a) / .13)))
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


def slide(f0, f1, secs, wob=0.0):
    """A whistle gliding from one height to another."""
    x = np.arange(int(secs * SR)) / SR
    f = f0 * (f1 / f0) ** (x / secs) * (1 + wob * np.sin(2 * np.pi * 9 * x))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, x * 60) * np.minimum(1, (secs - x) * 30)


def sound(path):
    import soundfile as sf
    from scipy.signal import resample_poly
    m = Mix(Sound())
    kit = AF.drums(m.rng)
    B_ = 60 / 150
    T = [s / FPS for s in START]

    def play(t, kind, midi, secs, g):
        m.add(t, AF.note(kind, midi, secs), g, m.music)

    def loud(a, b, level):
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

    def tiptoe(a, b, roots=(50, 45), g=1.0, step=.2):      # sneaking about: plucks and a tick
        for i in range(int((b - a) / step)):
            t, r = a + i * step, roots[i // 8 % len(roots)]
            m.add(t, m.tone(440 * 2 ** ((r + (0, 3, 7, 3, 8, 7, 3, 2)[i % 8] - 69) / 12), .3, 12, (1, .5, .2)), .16 * g, m.music)
            if i % 2 == 0:
                play(t, "bass", r - 12, step, .06 * g)
                m.add(t, kit["hat"], .05 * g, m.music)

    def oompah(a, b):                                      # the worst dance ever
        tune = (76, 79, 76, 72, 74, 77, 74, 71)
        for i in range(int((b - a) / .16)):
            t = a + i * .16
            if i % 2 == 0:
                play(t, "bass", (36, 43)[i // 2 % 2], .14, .2)
                m.add(t, kit["kick"], .22, m.music)
            else:
                for n_ in (60, 64, 67):
                    play(t, "str", n_, .1, .05)
                m.add(t, kit["snare"], .1, m.music)
            m.add(t, m.tone(440 * 2 ** ((tune[i % 8] - 69) / 12), .2, 10, (1, .1, .5)), .16, m.music)

    def climb(a, b):                                       # up and up
        n = int((b - a) / (B_ / 2))
        for i in range(n):
            t, r = a + i * B_ / 2, 50 + i * 12 // max(1, n)
            for n_ in (r, r + 7, r + 12):
                play(t, "str", n_, B_ / 3, .07)
            play(t, "bass", r - 24, B_ / 3, .12)
            m.add(t, kit["tom" if i % 4 == 3 else "hat"], .12, m.music)
            if i % 4 == 0:
                m.add(t, kit["kick"], .3, m.music)
    # ---- music, with holes in it: every silence sets up the next loud part
    play(0, "brass", 26, T[1], .28)
    play(0, "choir", 62, T[1], .06)
    play(0, "choir", 63, T[1], .05)
    m.riser(1.2, T[1], .26)
    loud(T[1], T[2] - .08, 1)
    tiptoe(T[2], w(2, "stood", -.05), g=1.3)
    loud(ROOF, T[4] - .05, 2)
    tiptoe(T[4], w(4, "homework", -.05), (48, 53), 1.2)
    loud(T[6], w(6, "you", -.15), 1)
    tiptoe(T[7], T[8] - .05, (53, 48), 1.0, .24)
    tiptoe(T[8], w(8, "my", -.05), (45, 41), 1.3)
    a = w(9, "fridge", .5)
    m.riser(a + .3, T[10], .42)
    loud(T[10], w(13, "then", -.02), 2)
    m.riser(w(13, "then"), KICK, .3)
    loud(KICK + .02, T[14] - .05, 2)
    loud(T[14], T[16] - .05, 1)
    play(T[16], "brass", 26, w(16, "two") - T[16], .22)
    loud(w(16, "two"), T[20] - .05, 2)
    play(T[20], "brass", 28, w(20, "but") - T[20], .22)
    for n_ in (62, 65):
        play(w(20, "but"), "choir", n_, T[21] - w(20, "but"), .07)
    climb(T[21], T[24] - .1)
    for q in range(3):
        m.heart(T[24] + .1 + .62 * q, .6)
    m.riser(w(24, "took"), T[25], .3)
    oompah(w(25, "did"), FREEZE - .02)
    oompah(BACK, T[26])
    play(w(26, "and"), "brass", 26, SPLAT - w(26, "and"), .18)
    loud(T[27], w(27, "down", .1), 1)
    for k_, n_ in enumerate((72, 76, 79, 84, 79, 84, 88, 84) * 3):   # everything is perfect
        t = T[28] + .19 * k_
        if t < T[29] - .15:
            m.add(t, m.tone(440 * 2 ** ((n_ - 69) / 12), .6, 6, (1, .3, .1)), .11, m.music)
            if k_ % 4 == 0:
                for q in (60, 64, 67):
                    play(t, "str", q, .3, .05)
    a = MUM
    play(a, "brass", 26, DUR - a, .28)
    play(a, "gtr", 38, DUR - a, .22)
    for n_ in (62, 63, 68):
        play(a, "choir", n_, DUR - a, .08)
    m.add(a, kit["crash"], .3, m.music)
    # ---- noises
    for a, i, who in STEPS:
        g = .3 if i == 5 else 1
        m.thud(a, .75 * g, 42)
        AF.noise(m, a, "crash", .5 * g) if g == 1 else None
    for a, i, who, r0, r1 in GROW:
        if r1 > r0:                                         # bigger: a rubbery swoop up and a deep hit
            m.add(a, slide(90, 260 if r1 < 6 else 180, .28), .28)
            m.thud(a + .05, min(.8, .3 + r1 / 24), 70 - min(30, 2 * r1))
        else:
            m.add(a, slide(900 if r1 > 5 else 1300, 340, .2), .16)
    for t, kind, g, _ in HITS:
        for n_ in dict(hit=("whoosh", "hit"), stab=(), boom=("boom", "whoosh"), land=("hit", "crash"), big=("big", "boom"), splat=())[kind]:
            AF.noise(m, t, n_, min(1.3, g))
    m.sfx(w(2, "stood"), "wood_knock_1", .5)                # the brick
    m.add(w(2, "stood"), m.tone(2600, .5, 9), .2)
    m.sfx(w(4, "marked"), "ui_scratch_0", .3)
    m.sfx(T[5] - .08, "ui_scratch_1", .4)                   # the music trips over
    m.add(T[5] + .1, m.noise(T[6] - T[5] - .1, 200, 900), .05)
    m.sfx(w(6, "shrink"), "bodyfall_1", .5)
    m.sfx(w(6, "laugh"), "ui_confirm_1", .25)
    m.sfx(w(8, "slice"), "ui_pop_1", .4)                    # gulp
    m.add(w(8, "of"), slide(420, 160, .16), .3)
    m.sfx(w(9, "opened"), "door_open_0", .5)
    x = np.arange(int(1.6 * SR)) / SR
    m.add(w(9, "opened", .2), sum(np.sin(2 * np.pi * 50 * k * x) / k for k in (1, 2, 4)) * np.minimum(1, x * 6) * np.minimum(1, (1.6 - x) * 6), .06)   # the fridge hums
    m.add(w(13, "bus", .05), slide(1500, 300, .9), .12)     # the bus falls away
    m.sfx(w(13, "town", .15), "ui_drop_0", .2)
    for q, (t, x_) in enumerate([(ROOF, 0), (CEIL, 0), (SHOP1, 0), (SHOP2, 0), (SCHOOL, 0), (SCHOOL + .15, 0)]):   # wood, glass and plates
        for j in range(7):
            m.sfx(t + .03 + .5 * rnd(q, j) ** 1.5, ("wood_knock_%d" % (j % 5), "plate_%d" % (j % 5))[j % 2], .16)
    for q in range(26):                                     # kids cheering: little rising squeaks
        m.add(w(19, "cheered") + .7 * rnd(q, 1), slide(500 + 500 * rnd(q, 2), 900 + 600 * rnd(q, 3), .16, .03), .025)
    for q, t in enumerate(np.arange(w(21, "climbed"), w(23, "end"), .2)):
        m.sfx(t, "cloth_%d" % (q % 6), .22)
    m.add(w(24, "took"), m.noise(T[25] - w(24, "took") + .1, 250, 3500), .5)          # the breath
    m.sfx(FREEZE - .02, "ui_scratch_2", .4)
    for q in range(2):                                      # nobody laughs: a cricket
        for j in range(3):
            m.add(FREEZE + .14 + .3 * q + .05 * j, m.tone(4300, .04, 30, (1,)), .1)
    m.add(w(26, "slipped"), slide(1500, 330, max(.3, SPLAT - w(26, "slipped"))), .2)  # falling
    n = int(.45 * SR)                                       # splat
    x = np.arange(n) / SR
    m.add(SPLAT, np.tanh(3 * AF.band(m.rng.normal(0, 1, n), 120, 1500) * np.exp(-x * 14)) + .8 * np.sin(2 * np.pi * (90 * x + 60 * x * x)) * np.exp(-x * 10), .7)
    for q in range(4):
        m.add(SPLAT + .1 + .11 * q, slide(200 + 60 * q, 420 + 40 * q, .09), .2)
    m.sfx(w(26, "bogey"), "ui_question_0", .15)
    for q, t in enumerate(np.arange(T[27], w(27, "back"), .17)):   # the giant laugh, felt more than heard
        m.thud(t, .42, 60 - 3 * (q % 4))
    m.sfx(w(28, "bought"), "ui_pop_2", .35)
    m.jingle(w(28, "perfect"), "good", .12)
    m.sfx(w(29, "came", -.1), "bus_pass", .001)
    m.sfx(w(29, "home"), "door_close_1", .45)
    for q in range(3):
        m.sfx(w(29, "then") + .3 * q, "step_concrete_%d" % q, .3)
    m.sfx(T[30] - .06, "ui_scratch_3", .001)
    m.sfx(LOOK, "plate_3", .3)
    m.riser(LOOK, MUM, .3)
    for c, i in CUTS:
        if i not in QUIET and c and i != 25:
            m.add(c / FPS - .08, m.noise(.24, 700, 6000), .13)
    vo, sr = sf.read(CLIP + "/vo.wav", dtype="float32")
    vo = resample_poly(vo, SR, sr)
    vo = np.tanh(vo / np.sqrt(np.mean(vo[np.abs(vo) > .02] ** 2)) * .19 * 1.15)[:len(m.vo)]
    m.vo[:len(vo)] = vo
    env = np.convolve((np.abs(m.vo) > .02).astype(np.float32)[::200], np.ones(40) / 40, "same")
    duck = 1 - .5 * np.clip(np.repeat(env, 200)[:len(m.vo)] * 2, 0, 1)
    o = np.tanh(m.vo * 1.25 + m.fx * .62 * (.62 + .38 * duck) + m.music * .8 * duck)[:int(DUR * SR)]
    o[-SR // 8:] *= np.linspace(1, 0, SR // 8)
    sf.write(path, o * .9, SR)
    sf.write(path[:-4] + "_voice.wav", m.vo[:len(o)], SR)


def loudness(path):
    """How loud a sound file is overall. One fixed gain keeps the quiet moments quiet (loudnorm would lift them)."""
    r = subprocess.run(["ffmpeg", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])


def thumbnail(path, n=None):
    """The boy on her nose, with a few huge words."""
    im = raw(START[23] + 42 if n is None else n)[1]
    pg = skia.Surface(W, H)
    c = pg.getCanvas()
    c.save()
    c.translate(540, 900)
    c.scale(1.1, 1.1)
    c.translate(-540, -840)
    c.drawImageRect(im, skia.Rect.MakeWH(W, H), SMOOTH, skia.Paint(ColorFilter=grade("day")))
    c.restore()
    radial(c, 540, 860, 760, 0xFFFFFF, 3, 60, .8)
    c.drawPaint(shaded(skia.GradientShader.MakeRadial((540, 900), 1200, [0, 0, rgb(0x200010, .6)], [0, .6, 1])))
    text(c, "MY SISTER IS", 540, 190, 150, 0xFFFFFF, tilt=-3, wide=960)
    text(c, "200 FEET", 540, 1560, 270, 0xFFD21F, tilt=-4, wide=1000)
    text(c, "TALL!", 540, 1770, 200, 0xFF3B30, tilt=-4, wide=1000)
    from PIL import Image
    Image.fromarray(pg.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]).save(path, quality=92)


def part(job):
    a, b, path = job
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-threads", "1", "-preset", "fast", "-crf", "18",
                          "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for n in range(a, b):
        p.stdin.write(picture(n).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    return path


def unpack(src):
    """The beats drawn on the laptop -> frames, after checking that none is missing, short or broken."""
    import shutil
    from concurrent.futures import ThreadPoolExecutor

    def one(i):
        d = "%s/segs/%d/frames" % (CLIP, i)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "%s/ls_%02d.mp4" % (src, i), "-fps_mode", "passthrough", "-compression_level", "1", d + "/%04d.png"], check=True)
        n = len(os.listdir(d))
        return None if n == START[i + 1] - START[i] else "beat %d has %d frames, expected %d" % (i, n, START[i + 1] - START[i])
    with ThreadPoolExecutor(3) as ex:
        print("\n".join(m for m in ex.map(one, range(len(BEATS))) if m) or "all beats complete")


def bakes():
    sys.path.insert(0, os.path.join(ROOT, "bounce", "core"))
    import anim
    for i in range(len(BEATS)):
        os.makedirs("%s/segs/%d" % (CLIP, i), exist_ok=True)
        anim.save(story.build(i).bake(FPS), "%s/segs/%d/bake.json" % (CLIP, i))


def sheet_one(n):
    from PIL import Image, ImageDraw
    im = Image.fromarray(picture(n)).resize((216, 384))
    i = max(j for j in range(len(BEATS)) if START[j] <= n)
    ImageDraw.Draw(im).text((4, 4), "%d: %d" % (i, n), fill=(255, 0, 90), font_size=18)
    return im


def sheet(path, per=3, only=None):
    from PIL import Image
    ns = []
    for i in only or range(len(BEATS)):                     # the middle of a spread of words
        a, b = START[i], START[i + 1]
        ns += sorted({a + int((b - a) * (q + .5) / per) for q in range(per)})
    with Pool(4) as pool:
        ims = pool.map(sheet_one, ns, 2)
    cols = 12
    o = Image.new("RGB", (216 * cols, 384 * -(-len(ims) // cols)))
    for q, im in enumerate(ims):
        o.paste(im, (q % cols * 216, q // cols * 384))
    o.save(path, quality=88)


if __name__ == "__main__":
    if sys.argv[1] == "--unpack":
        unpack(sys.argv[2])
    elif sys.argv[1] == "--bakes":
        bakes()
    elif sys.argv[1] == "--sheet":
        sheet(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3, [int(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else None)
    elif sys.argv[1] == "--stills":
        from PIL import Image
        os.makedirs(sys.argv[3], exist_ok=True)
        for n in map(int, sys.argv[2].split(",")):
            Image.fromarray(picture(n)).save("%s/%04d.png" % (sys.argv[3], n))
    elif sys.argv[1] == "--thumb":
        thumbnail(sys.argv[2])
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
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp + "/list.txt", "-i", tmp + "/sound.wav", "-c:v", "copy", "-af", "volume=%.2fdB,alimiter=limit=0.84:level=false:attack=2:release=60" % (-14 - loudness(tmp + "/sound.wav")), "-ar", "48000", "-c:a", "aac",
                        "-b:a", "256k", "-movflags", "+faststart", o], check=True)
        print("done", o, round(DUR, 2), "s")
