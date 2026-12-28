"""An anime style fight with no talking: a boy with a fire scarf against a masked swordsman, on the roofs of a night city.

    .venv/bin/python tools/anime_fight.py --sheet sheet.jpg [from to step]     pictures all the way through
    .venv/bin/python tools/anime_fight.py --stills 0.6,12.3 dir
    .venv/bin/python tools/anime_fight.py --sound sound.wav
    .venv/bin/python tools/anime_fight.py out.mp4
    .venv/bin/python tools/anime_fight.py --thumbnail thumb.jpg

Everything is timed to the beat (160 a minute, B seconds each). PLAN lists the scenes with their length in beats and what
lands when: every event makes its own noise and shakes the picture. The last shot runs into the first, so it loops.
Characters, music and sounds are all made here. Flashes are kept rare and far apart on purpose."""
import os
import sys
from multiprocessing import Pool

import numpy as np
import skia
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anime_kit import *  # noqa: E402,F403
from anime_kit import P, POSE, Track, d  # noqa: E402
from short_kit import SR, Mix, Short  # noqa: E402

B = 0.375
# scene, beats, [(beat, what, strength)]
PLAN = [
    ("clash", 4, [(0, "whoosh", 1), (1.2, "big", 1)]),
    ("eyes", 4, [(0, "cut", 1), (1, "cut", 1)]),
    ("melee", 12, [(0, "whoosh", 1), (1, "hit", .5), (2, "swing", 1), (3, "hit", .6), (4, "swing", 1), (5, "hit", .8), (7, "hit", .9), (8, "hit", .5), (8.5, "hit", .4), (9, "hit", .5), (9.5, "hit", .5), (10.8, "big", 1)]),
    ("walls", 4, [(0, "whoosh", 1), (1, "crash", .8), (2, "crash", .8), (3, "crash", .9)]),
    ("skid", 4, [(0, "skid", .4), (2.65, "cut", 1)]),
    ("sword", 8, [(0.8, "blade", 1), (2, "slash", .5), (3, "slash", .5), (4, "slash", .7), (5.3, "crack", .5)]),
    ("skyfight", 8, [(0, "hit", .5), (1, "hit", .5), (2, "hit", .6), (3, "hit", .6), (4, "clang", .8), (6, "hit", .6), (6.5, "hit", .6), (7, "hit", .8)]),
    ("hammer", 4, [(0.4, "swing", 1), (1.2, "big", 1), (3.2, "boom", 1)]),
    ("crater", 4, []),
    ("doom", 4, [(0, "dark", 1)]),
    ("wake", 4, [(0.2, "heart", 1), (1.6, "heart", 1), (2.5, "ignite", .3)]),
    ("power", 8, [(2, "boom", .9), (2, "aura", 1), (4, "cut", 1)]),
    ("launch", 4, [(0, "whoosh", 1), (2.4, "boom", .9)]),
    ("barrage", 12, [(i * .5, "hit", .45) for i in range(1, 11)] + [(6, "big", 1), (8, "hit", 1), (10, "big", .9)]),
    ("charge", 6, [(0, "aura", .6), (3, "dark", .6)]),
    ("beams", 12, [(0, "beam", 1), (1, "boom", .7), (5.5, "cut", 1), (8, "ignite", .5), (11, "boom", 1)]),
    ("blast", 8, [(0, "blast", 1), (4, "wind", .5)]),
    ("dawn", 10, [(4.6, "chip", 1), (5.6, "chip", 1)]),
    ("threat", 12, [(1, "dread", .3), (2, "cut", .5), (3, "cut", .5), (5, "tear", .8), (7.5, "dread", .6)]),
    ("leap", 4, [(0, "aura", .4), (0.6, "whoosh", 1), (1.4, "whoosh", 1)]),
]
SHAKE = {"hit": 26, "big": 60, "crash": 46, "boom": 60, "blast": 70, "crack": 24, "clang": 36, "slash": 14, "skid": 12, "tear": 40, "dread": 16, "aura": 16, "ignite": 14, "beam": 26, "wind": 12}
FLOOR = 1350


class Film(Short):
    FPS, CRF, RATE = 30, 19, 14
    MASTER = "loudnorm=I=-14:TP=-1.5:LRA=14"

    def __init__(self):
        self.name, self.clips, self.S, self.E, self.words, self.chunks = "anime_fight", {}, {}, {}, [], []
        self.cuts, self.events, t = [], [], 0.0
        for name, beats, ev in PLAN:
            self.S[name] = t
            self.cuts.append((t, t + beats * B, name))
            self.events += [(t + b * B, k, g) for b, k, g in ev]
            t += beats * B
        self.dur, self.now, self.before = t, 0.0, None

    def __getstate__(self):
        return {k: v for k, v in self.__dict__.items() if k != "page"}

    # ---- camera and finish
    def jolt(self):
        x = y = r = 0
        for a, k, g in self.events:
            u, amp = self.now - a, SHAKE.get(k, 0) * g
            life = 0.75 if amp > 45 else 0.32
            if amp and 0 <= u < life:
                q = amp * (1 - u / life) ** 2
                f = int(u * 30)
                x, y, r = x + q * (rnd(f, a) * 2 - 1), y + q * (rnd(f, a, 2) * 2 - 1), r + q * 0.025 * (rnd(f, a, 3) * 2 - 1)
        return x, y, r

    def cam(self, c, x=540, y=960, z=1.0, rot=0.0):
        jx, jy, jr = self.jolt()
        c.translate(540 + jx, 960 + jy)
        c.rotate(rot + jr)
        c.scale(z, z)
        c.translate(-x, -y)

    def ghosts(self, c, who, track, t, s, face, col, n=3, gap=0.035, ground=True, power=0):
        for i in range(n, 0, -1):
            p, x, y = track.at(max(0, t - i * gap))
            c.saveLayerAlpha(None, int(120 * (1 - i / (n + 1))))
            fighter(c, who, x, y, s, p, face, t, ground=ground, sil=col, power=power)
            c.restore()

    def picture(self, t):
        if not hasattr(self, "page"):
            self.page = skia.Surface(W, H)
        c = self.page.getCanvas()
        c.resetMatrix()
        c.clear(0xFF000000)
        self.now = t
        c.save()
        self.scene(c, t)
        c.restore()
        # bright things bleed light: done small, then laid back over the picture
        im = self.page.makeImageSnapshot()
        small = skia.Surface(270, 480)
        k = 4.0
        m = [k, 0, 0, 0, 1 - k, 0, k, 0, 0, 1 - k, 0, 0, k, 0, 1 - k, 0, 0, 0, 1, 0]
        small.getCanvas().drawImageRect(im, skia.Rect.MakeWH(270, 480), SMOOTH, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(m), ImageFilter=skia.ImageFilters.Blur(9, 9)))
        c.drawImageRect(small.makeImageSnapshot(), skia.Rect.MakeWH(W, H), SMOOTH, skia.Paint(BlendMode=ADD, Alphaf=0.42))
        c.drawPaint(shaded(skia.GradientShader.MakeRadial((540, 960), 1250, [0x00000000, 0x00000000, rgb(0x05020E, 0.55)], [0, 0.6, 1])))
        a = self.page.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
        for h, kind, g in self.events:
            u = t - h
            if kind == "big" and 0 <= u < 0.068:       # one impact frame pair: ink on paper
                v = a.astype(np.uint16).sum(2)
                o = np.full_like(a, 250)
                o[v > 250] = (225, 30, 50) if u < 0.034 else (90, 20, 160)
                o[v > 420] = (12, 6, 20)
                return np.ascontiguousarray(o)
            if SHAKE.get(kind, 0) * g > 30 and 0 <= u < 0.25:     # colours pull apart for a moment
                s = int(16 * (1 - u / 0.25))
                if s:
                    a = a.copy()
                    a[:, s:, 0], a[:, :-s, 2] = a[:, :-s, 0].copy(), a[:, s:, 2].copy()
        return np.ascontiguousarray(a)

    # ---- scenes: u runs 0 to 1, t is seconds
    def clash(self, c, u, t):
        h = 1.2 * B
        k = out(t / h, 1.6) if t < h else 1
        gap = lerp(430, 208, k)
        z = lerp(1.0, 1.12, k) if t < h else 1.22 + 0.1 * out((t - h) / 1.0)
        self.cam(c, 540, 960, z, -7 + 5 * u)
        sky(c, "night", True, t * 900, 0, 540, 900, 390)
        city(c, "night", 300, 260, 0)
        city(c, "night", 800, 300, 1)
        if t < h:
            streaks(c, 0, t, (0xFFC9A0, 0xFFFFFF), 26, 1, 5000, 0.35)
            for s, col in ((-1, FIRE), (1, VIO)):
                c.drawPath(poly([(540 + s * (gap - 40), 905), (540 + s * 1500, 820), (540 + s * 1500, 1080), (540 + s * (gap - 40), 1000)]), fill(col, 0.5, ADD, 24))
        else:
            v = t - h
            for i in range(3):
                shock(c, 540, 905, v - 0.09 * i, (0xFFFFFF, FIRE, VIO)[i], 1100, 1, 0, 0.8)
            radial(c, 540, 905, 330 + 200 * v, 0xFFFFFF, int(t * 15), 44, 0.5 * (1 - v))
            glow(c, 540, 905, 620, 0xFFB890, 0.8 * (1 - v * 0.6))
        push = 8 * sin(t * 70) if t > h else 0
        fighter(c, "hero", 540 - gap + push, 960, 3.5, POSE["fly"], 1, t, power=0.0, mood="yell")
        fighter(c, "rival", 540 + gap + push, 960, 3.5, turned("fly", 0), -1, t)
        if t > h:
            v = t - h
            star(c, 540, 905, 95 + 18 * sin(t * 60), int(t * 20), 0xFFFFFF, 0xFFB060, 13, t)
            sparks(c, 540, 905, v % 0.4, 26, 0xFFB060, 1900, int(v / 0.4))
            for i in range(4):
                bolt(c, (540, 905), (540 + cos(i * 1.7 + int(t * 15)) * 430, 905 + sin(i * 1.7 + int(t * 15)) * 430), (FIRE, VIO)[i % 2], int(t * 15) + i, 6)

    def eyes(self, c, u, t):
        jx, jy, _ = self.jolt()
        c.drawPaint(fill(0x1C0A2A))
        streaks(c, -0.17, t, (0x7A2A6A, 0x3A1A6A), 50, 2, 5000, 0.8, 1.5)
        a, b = out((t + 0.07) / 0.18, 3), out((t - B) / 0.18, 3)
        slip = 120 * (1 - u)
        for who, k, y0, y1, s, bg, ln in (("hero", a, (-60, 1010), (-60, 810), -1, (0x5A0E1C, 0xE0441C), 0xFFC38A), ("rival", b, (1010, 1990), (810, 1990), 1, (0x160A34, 0x5A22B8), 0xCDA8FF)):
            c.save()
            c.translate(s * (1 - k) * 1150 + jx, jy)
            band = poly([(-60, y0[0]), (1140, y1[0] if who == "rival" else y0[0]), (1140, y1[1]), (-60, y0[1])])
            c.clipPath(band, skia.ClipOp.kIntersect, True)
            c.drawPaint(shaded(vgrad(y0[0], y1[1], bg)))
            streaks(c, -0.17, t * -s, (ln, bg[1]), 46, 5 if s > 0 else 9, 4200, 0.45, 1.4)
            c.save()
            c.translate(540 + s * slip - 40 * s, 560 if who == "hero" else 1330)
            c.rotate(-9.5)
            z = 8.2 + 0.7 * u
            c.scale(z, z)
            face_front(c, who, t, "set", 0, 0.82 + 0.25 * out((t - 0.35 - (B if s > 0 else 0)) / 0.12), 1)
            c.restore()
            c.restore()
        if t > B:
            c.drawLine(-60, 1010 + jy, 1140, 810 + jy, pen(0xFFFFFF, 16 + 6 * sin(t * 50)))
            bolt(c, (-60, 1010), (1140, 810), 0xFFE0B0, int(t * 15), 7, 0.1)

    def melee(self, c, u, t):
        G = FLOOR
        flur = 8 * B <= t < 10 * B
        H_ = Track((0, "charge", 40, G), (0.02, "wind", 350, G, .3), (.31, "jab", 385, G, .09), (.62, "wind", 385, G, .1), (.71, "cross", 410, G, .08), (1.0, "block", 392, G, .1), (1.16, "block", 350, G, .2),
                   (1.4, "jump", 365, G - 300, .2), (1.8, "kick", 440, G - 250, .1), (2.12, "stance", 540, G, .2), (2.38, "wind", 560, G, .15), (2.56, "high", 575, G, .1), (2.86, "stance", 560, G, .12),
                   (3.76, "wind", 570, G, .12), (4.0, "gut", 585, G, .05), (4.36, "blown", -700, G - 330, .5))
        R_ = Track((0, "charge", 1060, G), (0.02, "stance", 735, G, .3), (.31, "block", 720, G, .1), (.66, "duck", 715, G, .1), (.98, "wind", 712, G, .08), (1.06, "cross", 690, G, .08), (1.38, "low", 690, G, .12),
                   (1.76, "block", 730, G, .1), (1.9, "block", 900, G, .35), (2.4, "wind", 905, G, .12), (2.56, "high", 890, G, .1), (2.86, "stance", 880, G, .12),
                   (3.76, "duck", 885, G, .1), (3.97, "kick", 890, G, .07), (4.42, "stance", 880, G, .2))
        hp, hx, hy = H_.at(t)
        rp, rx, ry = R_.at(t)
        if flur:
            seq = ("jab", "upper", "cross", "kick", "jab", "cross")
            i, v = divmod((t - 8 * B) / (B / 4), 1)
            i = int(i)
            hp = mix(POSE[seq[i % 6]], POSE[seq[(i + 1) % 6]], out(v * 2))
            rp = mix(POSE[seq[(i + 3) % 6]], POSE[seq[(i + 4) % 6]], out(v * 2))
            hx, rx = hx + 14 * sin(t * 40), rx + 14 * sin(t * 37)
        z = 1.2 + 0.1 * smooth(ramp(t, 2.9, 3.7)) + (0.35 * out((t - 4.02) / .08) * (1 - out((t - 4.4) / .2)))
        cx = (max(hx, 200) + rx) / 2
        if t > 4.36:
            cx = lerp(735, 640, out((t - 4.36) / .2))
        self.cam(c, cx, 985 if t < 4 else lerp(985, 1080, out((t - 4) / .1)), z, 3 * sin(t * 1.4))
        self.back(c, cx, 0)
        if 4.02 < t < 4.36 or flur:
            c.save()
            c.translate(cx - 540, 100)
            c.drawPaint(fill(0x0A0418, 0.5))
            radial(c, 540, 960, 420, 0xE4CCFF if t > 4 else 0xFFE0B0, int(t * 15), 60, 0.55)
            c.restore()
        roof(c, G)
        if not flur:
            self.ghosts(c, "hero", H_, t, 3.4, 1, FIRE)
            self.ghosts(c, "rival", R_, t, 3.4, -1, VIO)
        else:
            for i, (w, x, f, col) in enumerate((("hero", hx, 1, FIRE), ("rival", rx, -1, VIO)) * 2):
                c.saveLayerAlpha(None, 100)
                fighter(c, w, x, G, 3.4, POSE[("cross", "jab", "upper", "kick")[(int(t * 30) + i) % 4]], f, t, ground=True, sil=col)
                c.restore()
        blown = t > 4.36
        first = ("rival", "hero") if not (1.0 < t < 1.6 or 3.9 < t < 4.36) else ("hero", "rival")
        for w in first:
            if w == "hero":
                fighter(c, "hero", hx, hy, 3.4, hp, 1, t, 90 if blown else -90, 1 if not (.5 < t < .7) else .6, ground=not blown, mood="pain" if t > 4 else "yell" if .7 < t < .95 or 1.8 < t < 2.05 or flur else "set")
            else:
                fighter(c, "rival", rx, ry, 3.4, rp, -1, t, ground=True)
        if 1.42 < t < 1.75:
            crescent(c, 690, G - 110, 330, 180, ramp(t, 1.4, 1.72), VIO, 1, 0.16, 110)
        if 0.7 < t < 0.95:
            crescent(c, 470, G - 420, 300, -20, ramp(t, .69, .95), 0xFF9A50, 0.9, 0.16, 100)
        for beat, x, y, col, sz in ((1, 612, G - 395, FIRE, 120), (3, 450, G - 400, VIO, 135), (5, 700, G - 455, FIRE, 165), (7, 735, G - 480, 0xFFC890, 190), (10.8, 640, G - 330, VIO, 300)):
            hit(c, x, y, t - beat * B, col, sz, int(beat * 7))
        if flur:
            k = int((t - 8 * B) / (B / 4))
            v = (t - 8 * B) - k * B / 4
            hit(c, 735 + 90 * (rnd(k, 1) - .5), G - 330 - 170 * rnd(k, 2), v, (FIRE, VIO)[k % 2], 110, k)
        dust(c, 545, G, t - 2.14, 7, 3, 260, 60, dur=.6, rise=40)
        dust(c, 900, G, t - 1.92, 8, 5, 300, 65, dur=.7, rise=50)

    def back(self, c, cx, cy, kind="night", mx=0, slip=0):
        """Sky and towers that slide slower than the camera."""
        c.save()
        c.translate(cx - 540, cy)
        c.translate(540, 960)
        c.scale(1.15, 1.15)
        c.translate(-540, -960)
        sky(c, kind, True, cx + slip + self.now * 50, 0, 700 - (cx + slip) * 0.05 + mx, 560, 250)
        for k in (0, 1, 2):
            city(c, kind, 900 + cx + slip, 0, k, 40)
        c.restore()

    def walls(self, c, u, t):
        self.cam(c, 540, 960, 1.0, 6 * sin(t * 3))
        inside = int(t / B) % 2 == 1
        if inside:
            c.drawPaint(shaded(vgrad(300, 1700, (0x2A1B44, 0x6A3560, 0x2A1B44))))
            for i in range(5):
                x = (i * 420 + t * 4200) % 2100 - 420
                c.drawRect(skia.Rect.MakeXYWH(x, 420, 210, 26), fill(0xFFE0A8))
                c.drawRect(skia.Rect.MakeXYWH(x + 40, 1290, 250, 230), fill(0x1A1130))
                c.drawRect(skia.Rect.MakeXYWH(x + 90, 1170, 130, 110), fill(0x7CC8FF, .7))
            c.drawRect(skia.Rect.MakeLTRB(-200, 1500, 1300, 2100), fill(0x150D26))
        else:
            c.save()
            c.translate(-90, 0)
            sky(c, "night", True, -t * 3000, 0, 820, 480, 230)
            for k in (0, 1, 2):
                city(c, "night", 1800 - t * 4200, 0, k)
            c.restore()
        streaks(c, 0, t, (0xFFFFFF, 0xCDA8FF, 0xFFD0A0), 34, 2, 7000, 0.4)
        for i in range(1, 4):                                     # each wall slides in, then bursts as he goes through it
            v = t - i * B
            x = 250 + v * 4300
            if -0.12 < v < 0.25:
                gap = 300 if v > 0 else 0
                for y0, y1 in ((-300, 940 - gap), (940 + gap, 2300)):
                    c.drawRect(skia.Rect.MakeLTRB(x - 45, y0, x + 45, y1), fill(0x4A3A68))
                    c.drawRect(skia.Rect.MakeLTRB(x - 45, y0, x - 15, y1), fill(0x8F72A8))
                    c.drawRect(skia.Rect.MakeLTRB(x - 47, y0, x + 47, y1), pen(INK, 7))
            if v > 0:
                debris(c, 260 + v * 1500, 940, v, 26, i * 9, 1900, 95, (0x6A5688, 0x3A2C54, 0xA88CC0), 900, 0, 1.5, .7)
                for q in range(7):
                    smoke(c, 260 + v * 1900 + 170 * (rnd(q, i) - .5), 940 + 760 * (rnd(q, i, 1) - .5), 150 + 220 * v, q + i * 10, DUST, v / .6)
        x = 540 - 60 * sin(u * PI)
        fighter(c, "hero", x, 960 + 26 * sin(t * 21), 3.9, turned("blown", -14 * sin(t * 9) - 8), 1, t, 78, 1, mood="pain")
        for i in range(1, 4):
            hit(c, 330, 930, t - i * B, 0xFFE0C0, 230, i)

    def skid(self, c, u, t):
        G = 1420
        if t < 1.0:
            k = out(t / 0.95, 2.6)
            x = 1250 - 760 * k
            self.cam(c, 540, 1010, 1.12 + 0.12 * k, 5 - 5 * k)
            c.save()
            self.back(c, 540, 0, slip=(1 - k) * -900)
            c.restore()
            c.save()
            c.translate(0, 0)
            roof(c, G)
            tank(c, 170 + 500 * k - 300, G, 1.3)
            c.restore()
            for i in range(9):                                    # the dust he leaves on the way
                q = i / 9
                if k > q:
                    smoke(c, 1330 - 760 * q, G - 30 - 90 * (k - q), 60 + 110 * (k - q), i, DUST, (k - q) * 1.2)
            c.drawRect(skia.Rect.MakeLTRB(x + 30, G - 6, 1500, G + 8), fill(FIRE, .8, ADD, 6))
            fighter(c, "hero", x, G, 3.7, POSE["skid"], -1, t, 95 if k < .9 else -80, 1 - .4 * k, ground=True, mood="pain")
            hx = hands(POSE["skid"], x, G, 3.7, -1, True)[0][0]
            sparks(c, hx, G, (t * 1.0) % .12 + .02, 14 if k < .97 else 0, FIRE, 1500, int(t / .12), 0.1 - .5, .5)
        else:
            v = t - 1.0
            c.drawPaint(shaded(vgrad(0, 1920, (0x2A0F2E, 0x8A2030, 0xF0682A))))
            radial(c, 540, 960, 640, 0xFFD9A8, int(t * 12), 60, .5)
            c.translate(540, 990)
            c.rotate(-8)
            z = 6.6 + 1.5 * out(v / .5, 2)
            c.scale(z, z)
            face_front(c, "hero", t, "grin" if v > .2 else "set", 0, .85, 1, hurt=True)

    def sword(self, c, u, t):
        G = FLOOR
        if t < 2 * B - .02:                                       # the blade comes out
            self.cam(c, 540, 1000, 1.45 + .15 * u, -5)
            self.back(c, 760, 0, mx=-180)
            roof(c, G)
            k = out((t - .2) / .12)
            p = mix(POSE["draw"], POSE["cutup"], k)
            fighter(c, "rival", 610, G, 3.6, p, -1, t, -96, 1, ground=True)
            if t > .26:
                crescent(c, 560, G - 330, 420, 230, ramp(t, .24, .62), VIO, 1, .2, 170)
                sparks(c, 480, G - 640, t - .26, 14, PALE, 900, 3)
        elif t < 5.1 * B:                                         # three flying cuts, three dodges
            v = t - 2 * B
            H_ = Track((0, "stance", 330, G), (.05, "duck", 330, G, .1), (.34, "jump", 350, G - 430, .16), (.74, turned("jump", -200), 270, G - 480, .3), (1.0, "stance", 190, G, .14))
            R_ = Track((0, "cutup", 900, G), (.0, "cutdown", 890, G, .08), (.3, "cutup", 880, G, .08), (.68, "cutdown", 860, G, .08))
            self.cam(c, 540, 960, .98 + .08 * v, 4 - 6 * v)
            self.back(c, 540 + v * 60, 0)
            roof(c, G)
            self.ghosts(c, "hero", H_, v, 3.2, 1, FIRE, ground=False) if v > .3 else None
            hp, hx, hy = H_.at(v)
            for i, (y, r) in enumerate(((G - 560, 8), (G - 170, -6), (G - 400, 20))):
                q = v - i * B
                if 0 <= q < .5:
                    c.save()
                    c.translate(800 - q * 3600, y)
                    c.rotate(r)
                    c.scale(.75, 1)
                    crescent(c, 210, 0, 330, 180, .52, VIO, 1, .3, 120)
                    c.restore()
            fighter(c, "hero", hx, hy, 3.2, hp, 1, t, -90, 1, ground=hy == G or v < .34, mood="set")
            rp, rx, ry = R_.at(v)
            fighter(c, "rival", rx, ry, 3.2, rp, -1, t, ground=True)
            for i in range(3):
                crescent(c, 800, G - 330, 330, 180, ramp(v - i * B, -.02, .3), VIO, .9, .22, 150 * (-1 if i % 2 else 1))
        else:                                                     # and the tower behind him slides apart
            v = t - 5.1 * B
            self.cam(c, 540, 960, 1.12 - .1 * v, -2)
            sky(c, "night", True, t * 120, 0, 250, 420, 210)
            city(c, "night", 500, 0, 0)
            city(c, "night", 1000, 0, 1)
            slide = 480 * ramp(v, .16, 1.2) ** 1.8

            def tower():
                c.drawRect(skia.Rect.MakeLTRB(300, 480, 880, 2300), fill(0x1A1236))
                c.drawRect(skia.Rect.MakeLTRB(300, 480, 420, 2300), fill(0x5A3A78))
                for r in range(19):
                    for q in range(6):
                        c.drawRect(skia.Rect.MakeXYWH(450 + q * 68, 530 + r * 84, 42, 50), fill((0xFFC46A, 0x7CC8FF, 0x2C2150)[int(3 * rnd(r, q))], .85))
                c.drawRect(skia.Rect.MakeLTRB(300, 480, 880, 2300), pen(INK, 8))
            up, lo = [(-300, -600), (1500, -600), (1500, 860), (-300, 1320)], [(-300, 1320), (1500, 860), (1500, 2700), (-300, 2700)]
            c.save()
            c.clipPath(poly(lo), skia.ClipOp.kIntersect, True)
            tower()
            c.restore()
            c.save()
            c.translate(-slide, slide * .2556)
            c.rotate(-9 * ramp(v, .3, 1.2) ** 2, 300, 1160)
            c.clipPath(poly(up), skia.ClipOp.kIntersect, True)
            tower()
            c.restore()
            if v < .5:
                k = out(v / .1)
                c.drawLine(1400, 886, lerp(1400, -200, k), lerp(886, 1294, k), pen(VIO, 34 * (1 - v / .5), 1, ADD, 8))
                c.drawLine(1400, 886, lerp(1400, -200, k), lerp(886, 1294, k), pen(0xFFFFFF, 12 * (1 - v / .5)))
            for i in range(9):
                smoke(c, 300 - slide * .6 + i * 72, 1165 - i * 18 + 60 * v, 50 + 130 * ramp(v, .2, 1), i, DUST, ramp(v, .3, 1.3))
            debris(c, 420, 1120, v - .15, 24, 4, 700, 42)
            k = out((v - .1) / .5, 2)
            fighter(c, "hero", 720 - 190 * v, 700 - 270 * sin(PI * min(1, .25 + v * .75)), 1.9, turned("jump", -330 * k), -1, t, 60, mood="set")

    def skyfight(self, c, u, t):
        spot = [(250, 1450), (800, 1230), (300, 980), (760, 720), (540, 900), (540, 900), (300, 640), (780, 520), (520, 330), (520, 330)]
        when = [0, 1, 2, 3, 4, 5.4, 6, 6.5, 7, 8]
        b = t / B
        if 3.75 <= b < 5.5:                                       # caught close up: fist against blade
            v = t - 3.75 * B
            self.cam(c, 540, 930, 1.3 + .25 * v, 9 - 14 * v)
            c.save()
            c.translate(540, 930)
            c.scale(1.2, 1.2)
            c.translate(-540, -960)
            c.drawPaint(shaded(vgrad(200, 1800, (0x1A0B3C, 0x7A2A6A, 0xF06A3A))))
            streaks(c, 1.2, t, (0xFFFFFF, FIRE, VIO), 60, 7, 5200, .5)
            c.restore()
            k = 8 * sin(t * 66)
            fighter(c, "rival", 750 + k, 1010, 4.3, turned("guard", -8), -1, t, -60)
            fighter(c, "hero", 330 + k, 1010, 4.3, turned("cross", -12), 1, t, -60, mood="yell")
            star(c, 575, 760, 100 + 20 * sin(t * 50), int(t * 20), 0xFFFFFF, HOT, 12, t * 2)
            sparks(c, 575, 760, (v - .09) % .3, 34 if v > .09 else 0, HOT, 2100, int((v - .09) / .3))
            glow(c, 575, 760, 600, FIRE, .55)
            return
        self.cam(c, 540, 960 - 60 * u, 1.05, 4 * sin(t * 2))
        sky(c, "night", True, t * 400, 0, 560, 760, 420)
        city(c, "night", 300 + t * 60, 480, 0)
        city(c, "night", 700 + t * 90, 560, 1)

        def where(q, side):
            i = max(0, max(j for j in range(len(when)) if when[j] <= max(q, 0)))
            if i + 1 >= len(when):
                return spot[-1]
            v = (q - when[i]) / (when[i + 1] - when[i])
            e = v ** 1.5
            (x0, y0), (x1, y1) = spot[i], spot[i + 1]
            bow = sin(PI * v) * 330 * side * (1 if i % 2 else -1)
            return lerp(x0, x1, e) + bow * .8, lerp(y0, y1, e) + bow * .55
        for side, col in ((1, FIRE), (-1, VIO)):
            pts = [where(b - .055 * i, side) for i in range(30) if b - .055 * i > (0 if b < 4 else 5.5)]
            for i in range(len(pts) - 1):
                w = 46 * (1 - i / 30) ** 1.4
                c.drawLine(*pts[i], *pts[i + 1], pen(col, w * 1.9, .35, ADD))
                c.drawLine(*pts[i], *pts[i + 1], pen(blend(col, 0xFFFFFF, .25), w))
                c.drawLine(*pts[i], *pts[i + 1], pen(0xFFFFFF, w * .4))
            x, y = where(b, side)
            glow(c, x, y, 190, col, .9)
            x2, _ = where(b + .1, side)
            fighter(c, "hero" if side > 0 else "rival", x, y, 1.05, turned("fly", -20), 1 if x2 > x else -1, t, power=0)
        for i, w in enumerate(when[:-1]):
            if w not in (4, 5.4):
                hit(c, *spot[i], t - w * B, (FIRE, VIO)[i % 2], 190, i)
                shock(c, *spot[i], t - w * B - .03, (VIO, FIRE)[i % 2], 700, .45, 25 - 50 * (i % 2), .5)

    def hammer(self, c, u, t):
        h = 1.2 * B
        if t < 2.05 * B:
            z = 1.1 if t < h else 1.32
            self.cam(c, 540, 960, z, -6 + 14 * t)
            sky(c, "night", True, 0, 0, 540, 700, 470)
            if t > h:
                c.drawPaint(fill(0x0A0418, .55))
                radial(c, 560, 940, 300, PALE, int(t * 15), 60, .7)
            a = Track((0, "axeup", 700, 640), (h - .1, "axe", 700, 740, .1))
            p, x, y = a.at(t)
            if t < h + .2:
                crescent(c, 660, 700, 420, 200, ramp(t, h - .12, h + .2), VIO, 1, .2, -170)
            fall = max(0, t - h - .16)
            fighter(c, "hero", 470, 1090 + fall * 2600, 3.6, turned("blown" if t > h else "block", -30 if t > h else 0), 1, t, -90 if t < h else 170, mood="pain" if t > h else "set")
            fighter(c, "rival", x, y, 3.6, p, -1, t, 200)
            hit(c, 520, 890, t - h, VIO, 260, 5)
        elif t < 3.2 * B:                                         # down he goes
            v = (t - 2.05 * B) / (1.15 * B)
            self.cam(c, 540, 960, 1.05, -8)
            sky(c, "night", True, 0, 0, 800, 420, 220)
            for k in (0, 1, 2):
                city(c, "night", 400, 200 - 260 * v, k)
            x, y = lerp(900, 420, v ** 1.4), lerp(-100, 1500, v ** 1.4)
            c.drawPath(poly([(x - 60, y), (1100, -700), (1260, -640), (x + 60, y + 30)]), fill(VIO, .7, ADD, 14))
            c.drawPath(poly([(x - 34, y), (1140, -700), (1220, -660), (x + 34, y + 20)]), fill(0xFFFFFF, .9))
            ring(c, lerp(900, 420, .5), lerp(-100, 1500, .5), 260 * out((v - .55) * 2) if v > .55 else 0, PALE, 12, .3, -20, 1 - v)
            glow(c, x, y, 300, VIO, 1, .15)
            fighter(c, "hero", x, y, 1.3, turned("fall", -40), 1, t, 170)
        else:
            v = t - 3.2 * B
            self.cam(c, 540, 960, 1.05 + .05 * v, 0)
            sky(c, "night", True, 0, 0, 800, 420, 220)
            for k in (0, 1, 2):
                city(c, "night", 400, 0, k)
            glow(c, 430, 1520, 900, VIO, .8)
            for i in range(26):
                a = -PI * (i + .5) / 26
                r = 760 * out(v / .3, 3) * (.5 + .6 * rnd(i, 4))
                smoke(c, 430 + cos(a) * r, 1560 + sin(a) * r * .95, 130 + 210 * out(v / .3), i, DUST, v)
            shock(c, 430, 1530, v, PALE, 1300, .35, 0, .6)
            debris(c, 430, 1500, v + .06, 34, 8, 2500, 75)

    def pit(self, c, G=1330, kind="night"):
        """A crater, seen from inside: broken slabs either side of a scorched floor."""
        a, b, e = {"night": (0x31284E, 0x150F26, 0x8C62B0), "red": (0x4A1C30, 0x1E0A18, 0xFF8A4A), "dawn": (0x8078A0, 0x4A4568, 0xFFE8C4)}[kind]
        for s in (-1, 1):
            for i in range(6):
                x = 540 + s * (330 + i * 120)
                hh = 60 + i * i * 17 + 60 * rnd(i, s + 3)
                q = poly([(x - 95, G + 60), (x - 60 + s * 40, G - hh), (x + 50 + s * 50, G - hh - 30), (x + 110, G + 60)])
                c.drawPath(q, pen(INK, 7))
                c.drawPath(q, fill(blend(a, b, .15 + .5 * rnd(i, s + 5))))
                c.drawLine(x - 60 + s * 40, G - hh, x + 50 + s * 50, G - hh - 30, pen(e, 5))
        c.drawPath(poly([(-900, G + 20), (100, G - 10), (540, G + 6), (980, G - 10), (2000, G + 20), (2000, 3000), (-900, 3000)]), shaded(vgrad(G, G + 500, (a, b))))
        for i in range(14):
            g = (i + rnd(i, 2)) / 14 * PI
            p = [(540, G + 46)]
            for k in range(1, 5):
                p.append((540 + cos(g + .25 * (rnd(i, k) - .5)) * k * 190, G + 46 + sin(g) * k * 100))
            c.drawPath(poly(p, False), pen(b, 9 - i % 3 * 2))

    def crater(self, c, u, t):
        self.cam(c, 540, 1080, 1.25 + .14 * smooth(u), 2 - 2 * u)
        self.back(c, 540, 60, mx=-100)
        self.pit(c)
        fighter(c, "hero", 560, 1392, 3.2, dict(P(2, 6, (-14 - 3 * sin(t * 8), -4), (20, 44), (-6, -10), (20, 2)), rot=-88), 1, t, -60, .35, mood="pain", rima=.5)
        for i in range(12):
            smoke(c, 540 + 900 * (rnd(i, 3) - .5) + 60 * t, 1420 - 260 * rnd(i, 4) - 120 * t, 130 + 90 * rnd(i, 5), i, DUST, .45 + .5 * u, .55 * (1 - u * .8))
        for i in range(20):
            c.drawCircle(1080 * rnd(i, 7), 500 + 1000 * ((rnd(i, 8) - t * .12) % 1), 3 + 4 * rnd(i, 9), fill(HOT, .7, ADD))
        c.drawPaint(fill(0x05020E, .6 * (1 - ramp(t, 0, .4))))

    def doom(self, c, u, t):
        self.cam(c, 540, 960 - 50 * u, 1.0 + .1 * u, -3)
        sky(c, "red", True, t * 500, 0, 540, 1010, 360)
        city(c, "red", 200, 560, 0)
        r = 60 + 330 * smooth(u) ** 1.2
        y = 720 - r
        for i in range(22):                                       # everything loose is pulled in
            q = (rnd(i, 1) + t * .8) % 1
            a = rnd(i, 2) * 2 * PI
            rr = lerp(1000, r, q ** 1.5)
            rock(c, 540 + cos(a) * rr, y + sin(a) * rr, 26 * (1.1 - q) * (.5 + rnd(i, 3)), i, t * 5, rim=VIO)
        orb(c, 540, y, r, t, seed=2, bolts=7)
        fighter(c, "rival", 520, 1090, 3.0, POSE["raise"], 1, t, -80, 1)

    def wake(self, c, u, t):
        # one shut eye, a heartbeat, and it opens burning
        self.cam(c, 540, 960, 1, 0)
        o = 2.5 * B
        k = out((t - o) / .12)
        hot = out((t - o) / .4)
        c.drawPaint(fill(blend(0x1A0A1E, 0x7A1A12, hot)))
        c.save()
        c.translate(140, 990)
        c.rotate(-6)
        z = 15 + 1.2 * u + .35 * max(0, sin(t * 11)) * (t < o)
        c.scale(z, z)
        face_front(c, "hero", t * (.2 if t < o else 1), "calm" if t < o else "set", .42 * hot, max(.02, 1.05 * k), .9, hurt=True)
        c.restore()
        c.drawPaint(fill(0x0A0420, .5 * (1 - hot)))
        if t > o:
            glow(c, 510, 950, 900, FIRE, .22 * hot)
            for i in range(24):
                q = (rnd(i, 1) + t * 1.4) % 1
                c.drawCircle(1080 * rnd(i, 2) + 30 * sin(t * 9 + i), 1920 * (1 - q), 4 + 9 * rnd(i, 3), fill(HOT, 1 - q, ADD))
        k = 1 - ramp(t, 0, .25)
        c.drawPaint(fill(0, k))

    def power(self, c, u, t):
        h = 2 * B
        if 4 * B <= t < 5.7 * B:
            v = t - 4 * B
            self.cam(c, 540, 960, 1, 0)
            c.drawPaint(shaded(vgrad(0, 1920, (0xFFB84A, 0xFF6A1F, 0xB0201A))))
            radial(c, 540, 960, 560, 0xFFF6D0, int(t * 15), 70, .8)
            aura(c, 540, 2100, 2300, FIRE, t, .7, .36)
            c.save()
            c.translate(540 + 7 * sin(t * 90), 1060)
            z = 5.6 + 1.3 * v
            c.scale(z, z)
            face_front(c, "hero", t * 1.6, "yell", 1, 1.1, .8, light=0xFFFFFF, hurt=True)
            c.restore()
            return
        G, k = 1420, out((t - h) / .2)
        z = lerp(1.5, 1.0, k) if t < 4 * B else 1.05 + .1 * u
        self.cam(c, 540, lerp(1160, 1000, k), z, 0 if t < h else 1.5 * sin(t * 30))
        self.back(c, 540, 60, "red" if t > h else "night", -100)
        if t > h:
            v = t - h
            for w, col, a in ((330, FIRE, .4), (200, 0xFF9A3A, .4), (95, HOT, .4)):
                q = w * (out(v / .15) + .06 * sin(t * 55))
                c.drawPath(poly([(540 - q, G), (540 - q * .72, -600), (540 + q * .72, -600), (540 + q, G)]), fill(col, a * (1 if v < .8 else .8), ADD, 26))
        self.pit(c, G, "red" if t > h else "night")
        for i in range(24):                                       # stones lift off the ground
            q = max(0, t - .3 - .5 * rnd(i, 1))
            x = 540 + 1100 * (rnd(i, 2) - .5)
            rock(c, x + (x - 540) * .5 * max(0, t - h), G + 10 - (130 + 260 * rnd(i, 3)) * q ** 1.3 * (1 if t < h else 1.7), 12 + 40 * rnd(i, 4) ** 2, i, t * (rnd(i, 5) - .5) * 4, rim=FIRE)
        if t > h:
            aura(c, 540, G + 30, 1050, FIRE, t, 1)
        p = mix(POSE["hunch"], POSE["roar"], k)
        fighter(c, "hero", 540, G, 3.7, p, 1, t, -175 if t > h else -110, .5 + .5 * k, k, ground=True, mood="yell" if t > h else "set")
        if t > h:
            v = t - h
            aura(c, 540, G + 40, 620, FIRE, t, .3, .5)
            for i in range(3):
                shock(c, 540, G - 20, v - .12 * i, FIRE, 1500, .3, 0, .8)
            dust(c, 540, G, v, 14, 6, 900, 130, dur=1.1)
            for i in range(5):
                bolt(c, (540, G - 330), (540 + 520 * (rnd(int(t * 15), i) - .5) * 2, G - 900 * rnd(int(t * 15), i, 1)), HOT, int(t * 15) + i * 9, 5, .3, .8)

    def launch(self, c, u, t):
        h = 2.4 * B
        self.cam(c, 540, 960, 1.05 if t < h else 1.15, -10 + 8 * u)
        c.drawPaint(shaded(vgrad(0, 1920, (0x1A0634, 0x7A1F4A, 0xF0643A))))
        streaks(c, PI / 2, t, (HOT, 0xFFFFFF, VIO), 60, 4, 6500, .5)
        y = lerp(1750, 1010, out(t / h, 2)) if t < h else 1010 - 900 * (t - h) ** 1.5
        oy = lerp(-250, 480, t / h) if t < h else 480
        tip = y - 420
        if t < h:
            r = 430
            orb(c, 540, oy - 60, r, t, seed=4, bolts=7)
            press = ramp(t, h - .25, h)
            for i in range(7):
                bolt(c, (540, tip), (540 + 600 * (rnd(i, int(t * 15)) - .5), oy - 60 - r * rnd(i, 7)), HOT, i + int(t * 15), 9 * press + .1, .2, press)
        else:
            v = t - h
            glow(c, 540, 420, 1300, VIO, .9 * (1 - v))
            for i in range(14):                                   # the dark sphere breaks like glass
                a = i / 14 * 2 * PI
                q = 220 + 1500 * out(v / .7, 2) * (.6 + .6 * rnd(i, 3))
                c.save()
                c.translate(540 + cos(a) * q, 420 + sin(a) * q)
                c.rotate(math.degrees(a) + 400 * v * (rnd(i, 6) - .5))
                p = poly([(-150, -90 - 60 * rnd(i, 1)), (170, -30), (90, 130 * rnd(i, 2) + 30), (-130, 60)])
                c.drawPath(p, fill(0x12041F))
                c.drawPath(p, pen(VIO, 16))
                c.drawPath(p, pen(0xFFFFFF, 5))
                c.restore()
            for i in range(3):
                shock(c, 540, 420, v - .1 * i, (0xFFFFFF, VIO, FIRE)[i], 1500, 1, 0, .8)
            radial(c, 540, 500, 420, 0xFFFFFF, int(t * 15), 60, .7 * (1 - v))
        c.drawPath(poly([(540 - 150, y + 60), (540 - 40, 2300), (540 + 40, 2300), (540 + 150, y + 60)]), fill(HOT, .8, ADD, 30))
        c.save()
        c.translate(540, y - 40)
        c.scale(1, 1.25)
        aura(c, 0, 380, 900, FIRE, t, 1, .3)
        c.restore()
        fighter(c, "hero", 540 + 5 * sin(t * 80), y, 3.8, turned("fly", -84), 1, t, -90, 1, 1, mood="yell")
        star(c, 545, tip + 30, 70 + 60 * ramp(t, h - .3, h), int(t * 20), 0xFFFFFF, HOT, 12, t * 3)

    def barrage(self, c, u, t):
        b = t / B
        if b < 5.5:                                               # a hundred punches
            self.cam(c, 560, 940, 1.16 + .02 * b, -6 + 2 * b)
            c.drawPaint(shaded(vgrad(0, 1920, (0x35103E, 0xB8302E, 0xFFA23A))))
            streaks(c, -.1, -t, (HOT, 0xFFFFFF, 0xFF7A30), 60, 3, 6200, .55)
            k = int(b * 4)
            v = (b * 4) % 1
            jol = 14 * (1 - v) * (1 if k % 2 else -1)
            c.save()
            c.translate(345, 960)
            c.rotate(-72)
            aura(c, 0, 190, 980, FIRE, t, 1, .24)
            c.restore()
            fighter(c, "rival", 775 + jol + 8 * b, 985 - jol * .6, 3.9, turned(("reel", "blown", "reel", "gut")[k % 4], (k % 3 - 1) * 9), -1, t, 90)
            for i in range(9):                                    # every arm at once
                s = int(t * 30) * 9 + i
                a = 90 + 60 * (rnd(s, 1) - .5)
                q = P(26, 4, (a, a + 6 * (rnd(s, 2) - .5)), (92, 92), (-42, -58), (62, 0))
                fx, fy = hands(q, 345, 985, 3.9)[0]
                fx += 90 * rnd(s, 3)
                c.drawPath(poly([(400, 790), (fx - 60, fy - 44), (fx + 10, fy), (fx - 60, fy + 44)]), fill((FIRE, HOT)[i % 2], .35, ADD))
                c.drawPath(limb((fx - 70, fy), (fx, fy), 20, 27, 24), fill(blend(HOT, 0xFFFFFF, .5), .45 + .5 * rnd(s, 4)))
                c.drawPath(limb((fx - 70, fy), (fx, fy), 20, 27, 24), pen(0xB8331A, 4, .8))
            fighter(c, "hero", 345, 985, 3.9, mix(POSE["jab"], POSE["cross"], .5 - .5 * cos(b * 4 * PI)), 1, t, -90, 1, 1, mood="yell")
            hit(c, 690 + 90 * (rnd(k, 1) - .5), 760 + 260 * rnd(k, 2), v * B / 4, (HOT, FIRE)[k % 2], 150, k)
        elif b < 7.4:                                             # one straight at us
            v = t - 5.5 * B
            h = .5 * B
            self.cam(c, 540, 960, 1, 4)
            c.drawPaint(shaded(vgrad(0, 1920, (0xFFE08A, 0xFF7A20, 0x9A1420))))
            radial(c, 540, 960, 300, 0xFFFFFF, int(t * 15), 80, .9, 1.4)
            k = out(v / h, 1.5) if v < h else 1 + .16 * out((v - h) / .4)
            c.save()
            c.translate(540, 1000)
            c.save()
            c.translate(-190, -330 - 60 * k)
            c.scale(3.3, 3.3)
            face_front(c, "hero", t, "yell", 1, 1, .85)
            c.restore()
            self.fist(c, 90 * (1 - k), 120 * (1 - k) + 120, .15 + 1.0 * k, t)
            c.restore()
            if v > h:
                for i in range(2):
                    shock(c, 540, 1100, v - h - .1 * i, 0xFFFFFF, 1300, 1, 0, .5)
        elif b < 9.4:                                             # uppercut
            v = t - 7.4 * B
            h = .6 * B
            self.cam(c, 540, lerp(1050, 850, out((v - h) / .3)), 1.15, -5)
            self.back(c, 600, -100, "red")
            streaks(c, PI / 2, -t, (HOT, 0xFFFFFF), 30, 6, 6000, .4)
            up = max(0, v - h - .06)
            H_ = Track((0, "duck", 430, 1240), (h - .08, "upper", 470, 1060, .1), (h + .1, "upper", 470, 880, .4))
            p, x, y = H_.at(v)
            crescent(c, 470, 850, 420, 20, ramp(v, h - .1, h + .3), FIRE, 1, .25, -150)
            fighter(c, "rival", 690 + 120 * up, 1010 - 900 * out(up / .5, 2) * (up > 0), 3.6, turned("blown" if v > h else "gut", -40 if v > h else 0), -1, t, -20)
            aura(c, x, y + 290, 860, FIRE, t, 1, .3)
            fighter(c, "hero", x, y, 3.6, p, 1, t, -20, 1, 1, mood="yell")
            hit(c, 610, 720, v - h, HOT, 250, 3)
        else:                                                     # and a kick through the sky
            v = t - 9.4 * B
            h = .6 * B
            z = 1.1 if v < h else 1.3 - .25 * out((v - h - .2) / .4)
            self.cam(c, 560, 940, z, 6 - 8 * v)
            sky(c, "red", True, t * 300, 0, 560, 860, 430)
            city(c, "red", 500, 620, 0)
            if h < v < h + .3:
                c.drawPaint(fill(0x1A0414, .5))
                radial(c, 640, 900, 330, HOT, int(t * 15), 64, .75)
            H_ = Track((0, turned("jump", 200), 150, 900), (.05, turned("jump", 0), 400, 960, .16), (h - .07, "kick", 410, 960, .08))
            p, x, y = H_.at(v)
            go_ = max(0, v - h - .16)
            rx, ry = 760 + 2300 * go_, 960 - 500 * go_
            if go_:
                c.drawPath(poly([(740, 900), (rx, ry - 70), (rx, ry + 70)]), fill(VIO, .6, ADD, 20))
            fighter(c, "rival", rx, ry, 3.5, turned("gut" if v > h else "fall", 10), -1, t, 90)
            aura(c, x - 20, y + 290, 860, FIRE, t, 1, .3)
            fighter(c, "hero", x, y, 3.5, p, 1, t, -90, 1, 1, mood="yell")
            hit(c, 690, 890, v - h, HOT, 270, 8)
            if v > h + .28:                                       # far away, he hits something
                q = v - h - .28
                shock(c, 940, 640, q, PALE, 420, .5, -20, .6)
                glow(c, 940, 640, 420 * out(q / .15), VIO, .9)
                star(c, 940, 640, 90 * (1 - ramp(q, .1, .5)), int(t * 20), 0xFFFFFF, VIO)

    def fist(self, c, x, y, k, t):
        """A fist coming straight out of the screen."""
        c.save()
        c.translate(x, y)
        c.scale(k * 1.25, k * 1.25)
        c.rotate(-8)
        glow(c, 0, 0, 480, FIRE, .3, .3)
        b = Brush(c, 0xFFF3C0, 1, None, 6)
        b(poly([(-150, 60), (150, 60), (250, 560), (-60, 640)]), 0xF4EEE2, 0xD88A5A, 24)
        for i in range(4):
            c.drawLine(-140 + i * 18, 200 + i * 90, 190 + i * 16, 170 + i * 90, pen(0xB07A5A, 9))
        b(curve([(-215, -120), (-120, -205), (60, -215), (215, -150), (240, 40), (190, 170), (0, 205), (-190, 160), (-240, 20)]), 0xFFD9A8, 0xE8803A, 26)
        for i in range(4):
            q = -165 + i * 108
            b(curve([(q - 52, -160 + 8 * abs(i - 1.5)), (q, -196), (q + 52, -160 + 8 * abs(i - 1.5)), (q + 50, 10), (q, 40), (q - 50, 10)]), 0xFFE2B8, 0xF09048, 16)
        b(curve([(-205, 60), (-60, 34), (110, 60), (130, 130), (20, 160), (-190, 150)]), 0xFFD9A8, 0xE8803A, 18)
        c.restore()

    def charge(self, c, u, t):
        hero = t < 3 * B
        v = t if hero else t - 3 * B
        self.cam(c, 540, 960, 1.05 + .12 * v, 4 if hero else -4)
        G = 1450
        if hero:
            self.back(c, 420, 60, "red")
            self.pit(c, G, "red")
            aura(c, 540, G + 40, 1250, FIRE, t, 1, .42)
            q = P(24, -8, (-46, -6), (-20, 14), (-42, -56), (58, -2))
            fighter(c, "hero", 580, G, 4.2, q, 1, t, -160, 1, 1, ground=True, mood="yell")
            hx, hy = hands(q, 580, G, 4.2, 1, True)[1]
            col, s = FIRE, 1
        else:
            sky(c, "red", True, t * 500, 0, 540, 800, 460)
            for k in (0, 1):
                city(c, "red", 200, 700, k)
            aura(c, 560, 1500, 1300, VIO, t, .9, .42, 0xE4CCFF)
            q = P(-12, 10, (150, 140), (165, 150), (-26, -60), (30, -30), 0)
            fighter(c, "rival", 560, 1060, 4.0, q, -1, t, -100, 1)
            hx, hy = hands(q, 560, 1060, 4.0, -1)[1]
            col, s = VIO, -1
        r = 40 + 110 * out(v / 1.0, 2)
        for i in range(20):
            k = 1 - (rnd(i, 1) + t * 2.2) % 1
            a = rnd(i, 2) * 2 * PI
            c.drawLine(hx + cos(a) * k * 600, hy + sin(a) * k * 600, hx + cos(a) * (k + .13) * 600, hy + sin(a) * (k + .13) * 600, pen(col if i % 2 else 0xFFFFFF, 7 * (1 - k) + 2, 1 - k))
        glow(c, hx, hy, r * 4.5, col, 1, .1)
        c.drawCircle(hx, hy, r * (1 + .06 * sin(t * 70)), fill(col))
        c.drawCircle(hx, hy, r * .74, fill(0xFFFFFF))
        for i in range(4):
            bolt(c, (hx, hy), (hx + 330 * (rnd(int(t * 15), i) - .5) * 2, hy + 330 * (rnd(int(t * 15), i, 1) - .5) * 2), col, int(t * 15) + i, 6)
        ring(c, hx, hy, 900 * (1 - (v * 2.2) % 1), col, 7, 1, 0, .5)

    def beams(self, c, u, t):
        b = t / B
        if 5.5 <= b < 8:
            v = t - 5.5 * B
            who = "rival" if v < 1.25 * B else "hero"
            col, bg = (VIO, (0x12062E, 0x6A2AD0)) if who == "rival" else (FIRE, (0x5A0E1C, 0xFF7A20))
            self.cam(c, 540, 960, 1, 0)
            c.drawPaint(shaded(vgrad(0, 1920, bg)))
            radial(c, 540, 960, 600, 0xFFFFFF, int(t * 15), 60, .5)
            glow(c, 540, 100 if who == "hero" else 1850, 1300, col, 1, .1)
            c.translate(540 + 8 * sin(t * 88), 1010)
            c.rotate(5 if who == "hero" else -5)
            z = 7.2 + v
            c.scale(z, z)
            face_front(c, who, t * 1.6, "yell", 1 if who == "hero" else 0, 1.05, .8, light=col if who == "rival" else 0xFFFFFF, hurt=who == "hero")
            return
        # he is above, the boy below; where the beams meet slides down, then back up
        if b < 5.5:
            meet = lerp(800, 1000, smooth(ramp(b, 1.5, 5.4)))
        else:
            meet = lerp(1000, 200, ramp(b, 8, 11.2) ** 2.2)
        meet += 10 * sin(t * 60)
        kk = out(t / B, 2)
        self.cam(c, 540, 960, 1 + .05 * sin(t * 3), 3 * sin(t * 2.2))
        sky(c, "red", False)
        for k in (0, 1, 2):
            city(c, "red", 500 + 200 * k, 160, k)
        c.drawPaint(shaded(skia.GradientShader.MakeLinear([(0, meet - 700), (0, meet + 700)], [rgb(VIO, .5), rgb(0, 0), rgb(FIRE, .6)]), ADD))
        radial(c, 540, meet, 480, 0xFFFFFF, int(t * 15), 50, .3)
        G = 1800
        self.pit(c, G, "red")
        for i in range(16):
            q = (rnd(i, 1) + t * .9) % 1
            rock(c, 540 + 1050 * (rnd(i, 2) - .5), G - 1000 * q, 14 + 34 * rnd(i, 3), i, t * 4, rim=(FIRE, VIO)[q > .5])
        aura(c, 540, G + 30, 780, FIRE, t, 1)
        wide = 74 + (70 * smooth(ramp(b, 8, 9)) if b >= 8 else 0)
        start, end = G - 700, 500
        if kk < 1:
            m0, m1 = lerp(end, meet, kk), lerp(start, meet, kk)
        else:
            m0 = m1 = meet
        beam(c, (540, end), (540, m0), 80, t, VIO, 0xD9B8FF)
        beam(c, (540, start), (540, m1), wide, t, FIRE, HOT)
        fighter(c, "rival", 410, 235, 2.6, turned("cast", 78), 1, t, -100, 1)
        fighter(c, "hero", 535, G, 2.9, POSE["castup"], 1, t, -80, 1, 1, ground=True, mood="yell")
        for y, col in ((end - 20, VIO), (start + 10, FIRE)):
            glow(c, 540, y, 300, col, .9, .1)
            c.drawCircle(540, y, 74 + 8 * sin(t * 70), fill(0xFFFFFF))
        if b > 1:
            r = 170 + 40 * sin(t * 40) + (60 if b > 8 else 0)
            glow(c, 540, meet, 900, 0xFFD0B0, .8, .1)
            star(c, 540, meet, r * 1.5, int(t * 15), 0xFFFFFF, (FIRE, VIO)[int(t * 15) % 2], 15, t)
            c.drawCircle(540, meet, r, fill(0xFFFFFF))
            ring(c, 540, meet, 260 + 900 * ((t * 2) % 1), HOT, 14 * (1 - (t * 2) % 1) + 2, .4, 0, 1 - (t * 2) % 1)
            sparks(c, 540, meet, t % .3, 30, HOT, 2300, int(t / .3))
            for i in range(6):
                a = rnd(int(t * 15), i) * 2 * PI
                bolt(c, (540, meet), (540 + cos(a) * 640, meet + sin(a) * 500), (FIRE, VIO)[i % 2], int(t * 15) + i, 6)
        c.drawPaint(fill(0xFFF6E0, ramp(b, 11, 12) ** 1.5))

    def blast(self, c, u, t):
        if t < 4 * B:                                             # from space
            self.cam(c, 540, 960, 1.12 - .1 * out(u * 2), -8 + 6 * u)
            c.drawPaint(fill(0x04030F))
            for i in range(170):
                c.drawCircle(rnd(i, 1) * 1300 - 110, rnd(i, 2) * 2200 - 140, 1 + 3 * rnd(i, 3) ** 3, fill(0xFFFFFF, .3 + .7 * rnd(i, 4)))
            X, Y, R = 540, 2050, 1150
            glow(c, X, Y, R * 1.25, 0x3C8CFF, .8, .72)
            pl = skia.Path()
            pl.addCircle(X, Y, R)
            c.save()
            c.clipPath(pl, skia.ClipOp.kIntersect, True)
            c.drawPaint(shaded(vgrad(Y - R, Y - R + 1100, (0x4C8CE8, 0x1A3A8A, 0x0A1238))))
            for i in range(11):
                x, y, w = X + 1900 * (rnd(i, 11) - .5), Y - R + 80 + 1000 * rnd(i, 12), 160 + 280 * rnd(i, 13)
                c.drawPath(curve([(x + cos(k * .7) * w * (.6 + .6 * rnd(k, i)), y + sin(k * .7) * w * .4 * (.6 + .6 * rnd(k, i))) for k in range(9)]), fill(0x3E8A6A))
            for i in range(16):
                x, y = X + 1900 * (rnd(i, 21) - .5) + 40 * t, Y - R + 60 + 900 * rnd(i, 22)
                c.drawOval(skia.Rect.MakeXYWH(x, y, 260 + 200 * rnd(i, 23), 26), fill(0xFFFFFF, .75))
            k = out(t / 1.3, 2)
            c.drawOval(skia.Rect.MakeLTRB(X - 760 * k, Y - R + 60 - 220 * k, X + 760 * k, Y - R + 170 + 330 * k), pen(HOT, 26 * (1 - k) + 6, .9, ADD, 5))
            c.restore()
            yy = Y - R + 120
            glow(c, 540, yy, 1150 * k, FIRE, .95, .1)
            for q, col in ((1.0, 0xFF8A2A), (.82, HOT), (.62, 0xFFFFFF)):
                r = 400 * k * q
                dome = skia.Path()
                dome.addArc(skia.Rect.MakeLTRB(540 - r, yy - r * 1.05, 540 + r, yy + r * 1.05), 180, 180)
                dome.addArc(skia.Rect.MakeLTRB(540 - r, yy - r * .3, 540 + r, yy + r * .3), 0, 180)
                c.drawPath(dome, fill(col))
            q = 60 * k * (1 - .3 * u)
            c.drawPath(poly([(540 - q, yy), (540 - q * .2, -400), (540 + q * .2, -400), (540 + q, yy)]), fill(0xFFFFFF, .95, ADD, 12))
            c.drawPaint(fill(0xFFF6E0, 1 - ramp(t, 0, .35)))
        else:                                                     # and the wind of it reaching the city
            v = t - 4 * B
            self.cam(c, 540, 960, 1.05 + .06 * v, 0)
            sky(c, "dawn", False, t * 900)
            x = lerp(-300, 1900, v / 1.1)
            glow(c, x - 700, 1150, 1500, HOT, .8)
            for k in (0, 1, 2):
                c.save()
                c.skew(-.05 * sin(ramp(x, 200, 1300) * PI) * (k + 1), 0)
                c.translate(70 * sin(ramp(x, 200, 1300) * PI) * (k + 1), 0)
                city(c, "dawn", 600, 0, k)
                c.restore()
                for i in range(12):
                    smoke(c, x - 90 * i - 130 * rnd(i, k), 1330 + 230 * k - 150 * rnd(i, k, 2), 150 + 80 * rnd(i, k, 3), i + 20 * k, (0xB07A8A, 0xF0B49A, 0xFFF0D0), .2, .95)
            c.drawPaint(fill(0xFFF6E0, ramp(v, .9, 1.5) ** 2))

    def dawn(self, c, u, t):
        G = 1430
        if 4 * B <= t < 7.4 * B:                                  # the mask gives way
            v = t - 4 * B
            self.cam(c, 540, 960, 1, 0)
            sky(c, "dawn", False, t * 200)
            glow(c, 200, 500, 1200, 0xFFE8B0, .5)
            c.translate(540, 1000)
            c.rotate(5)
            z = 6.5 + .35 * v
            c.scale(z, z)
            face_front(c, "rival", t * .3, "shock" if v < .75 else "calm", 0, 1.12 if v < .75 else .85, .8 if v < .75 else 1, 1 - ramp(v, .1, 1.15) if v > .1 else 1, light=0xFFE3A8)
            return
        self.cam(c, 540, 1050, 1.2 - .06 * u, 0)
        c.save()
        c.translate(0, 60)
        sky(c, "dawn", True, t * 60, 0, 540, 1010, 190)
        for k in (0, 1):
            city(c, "dawn", 900, 120, k)
        c.restore()
        self.pit(c, G, "dawn")
        if t < 4 * B:
            fighter(c, "hero", 300, G + 40, 2.9, mix(POSE["tired"], P(20, 18, (6, 20), (24, 38), (-14, -18), (16, 2)), .5 + .5 * sin(t * 6)), -1, t * .5, -75, .6, max(0, .7 - t), ground=True, rima=.9)
            fighter(c, "rival", 790, G + 40, 2.9, mix(POSE["tired"], POSE["kneel"], out((t - 1.0) / .3)), 1, t * .5, -75, .6, ground=True)
        else:                                                     # a hand, instead of a fist
            v = t - 7.4 * B
            fighter(c, "rival", 740, G + 40, 3.0, dict(mix(POSE["kneel"], P(10, -26, (50, 88), (44, 60), (8, -88), (84, 0)), smooth((v - .35) / .35))), -1, t * .5, -75, .6, ground=True, mask=False)
            fighter(c, "hero", 370, G + 40, 3.0, mix(POSE["stand"], POSE["reach"], smooth(v / .35)), 1, t * .5, -75, .6, ground=True)
        for i in range(26):
            q = (rnd(i, 1) + t * .1) % 1
            c.drawCircle(1200 * rnd(i, 2) - 60 + 50 * sin(t + i), 1700 - 1300 * q, 3 + 5 * rnd(i, 3), fill(0xFFF3C8, .8 * sin(PI * q), ADD))
        c.drawPaint(fill(0xFFF6E0, 1 - ramp(t, 0, .5)))

    def threat(self, c, u, t):
        b, G = t / B, 1700
        if 2 <= b < 4:                                            # both look up
            who = "hero" if b < 3 else "rival"
            v = (b - 2) % 1 * B
            c.drawPaint(shaded(vgrad(0, 1920, (0x3A0A20, 0x8A1F30, 0x2A0A1E))))
            self.cam(c, 540, 960, 1, 0)
            c.translate(540, 1010)
            c.rotate(-4 if who == "hero" else 4)
            z = 6.8 + .8 * v
            c.scale(z, z)
            face_front(c, who, t, "shock", 0, 1.2, .5, 0, light=0xFF3A3A, hurt=who == "hero")
            return
        dark = smooth(ramp(b, .6, 1.8))
        self.cam(c, 540, 1080 - 120 * smooth(ramp(b, 4, 6)) if b >= 4 else 960, 1.22 - .19 * smooth(ramp(b, 4, 6)) if b >= 4 else 1.35, 0)
        if b < 2:
            c.save()
            c.translate(0, -60)
            sky(c, "dawn", True, 200, 0, 540, 1010, 190)
            for k in (0, 1):
                city(c, "dawn", 900, 120, k)
            c.translate(0, -170)
            self.pit(c, 1430 + 60, "dawn")
            q = out((b - 1.1) / .4)
            fighter(c, "rival", 740, 1470 + 60, 3.0, dict(mix(P(10, -26, (50, 88), (44, 60), (8, -88), (84, 0)), P(4, -44, (30, 60), (44, 60), (8, -88), (84, 0)), q)), -1, t * .5, -75, .6, ground=True, mask=False)
            fighter(c, "hero", 370, 1470 + 60, 3.0, mix(POSE["reach"], POSE["up"], q), 1, t * .5, -75, .6, ground=True)
            c.restore()
            c.drawPaint(fill(0x1A0420, .72 * dark))
            return
        # the sky tears open, and something looks in
        sky(c, "red", False, t * 200)
        o = out((b - 5) / 1.2, 2)
        ex, ey = 540, 640
        op = smooth(ramp(b, 7.3, 8.6))
        if o > 0:
            for i in range(16):
                a = i / 16 * 2 * PI + .2
                p = [(ex + cos(a) * 230, ey + sin(a) * 130)]
                for k in range(1, 6):
                    p.append((ex + cos(a + .22 * (rnd(i, k) - .5)) * (230 + 190 * k * o), ey + sin(a + .22 * (rnd(i, k) - .5)) * (130 + 200 * k * o)))
                c.drawPath(poly(p, False), pen(0xFF3040, 26, .5, ADD, 10))
                c.drawPath(poly(p, False), pen(0xFFE0D0, 7))
            n = 26
            hole = poly([(ex + cos(i / n * 2 * PI) * 520 * o * (.86 + .28 * rnd(i, 5)), ey + sin(i / n * 2 * PI) * (110 + 300 * o) * o * (.86 + .28 * rnd(i, 5))) for i in range(n)])
            c.drawPath(hole, pen(0xFF3040, 60, .8, ADD, 20))
            c.drawPath(hole, fill(0x07020C))
            c.save()
            c.clipPath(hole, skia.ClipOp.kIntersect, True)
            if op > 0:
                hh = 250 * op
                lid = skia.Path()
                lid.moveTo(ex - 430, ey + 10)
                lid.quadTo(ex, ey - hh * 1.9, ex + 430, ey - 10)
                lid.quadTo(ex, ey + hh * 1.7, ex - 430, ey + 10)
                glow(c, ex, ey, 760, 0xFF2030, .9 * op)
                c.save()
                c.clipPath(lid, skia.ClipOp.kIntersect, True)
                c.drawPaint(shaded(skia.GradientShader.MakeRadial((ex, ey), 430, [rgb(0xFFE070), rgb(0xFF4A20), rgb(0x6A0418)], [0, .45, 1])))
                look = 60 * smooth(ramp(b, 9, 9.5)) - 20
                for i in range(40):
                    a = i / 40 * 2 * PI
                    c.drawLine(ex + cos(a) * 60, ey + look + sin(a) * 60, ex + cos(a) * 235, ey + look + sin(a) * 235, pen(0x8A0A18, 6, .8))
                c.drawCircle(ex, ey + look, 238, pen(0x4A0210, 16))
                w = lerp(120, 34, smooth(ramp(b, 9, 9.6)))
                c.drawOval(skia.Rect.MakeLTRB(ex - w, ey + look - 205, ex + w, ey + look + 205), fill(0x07020C))
                c.drawCircle(ex - 90, ey + look - 90, 30, fill(0xFFF6E0))
                c.restore()
                c.drawPath(lid, pen(INK, 18))
            c.restore()
        c.drawPaint(shaded(skia.GradientShader.MakeRadial((ex, ey), 1500, [rgb(0xFF3030, .3 * op), rgb(0, 0)]), ADD))
        for k in (0, 1, 2):
            city(c, "red", 700 + 260 * k, 330, k)
        roof(c, G, kind="red")
        for x, w, f, m in ((430, "hero", 1, True), (650, "rival", -1, False)):
            fighter(c, w, x, G, 1.45, POSE["up"], f, t, -90 if w == "hero" else 90, .8, ground=True, mask=m, rima=1)
        for i in range(12):
            q = max(0, t - 5 * B - .1 * i)
            rock(c, 1080 * rnd(i, 3), G - 60 * q ** 1.5 * (1 + rnd(i, 4)), 8 + 14 * rnd(i, 5), i, t * 3, rim=0xFF4A30)

    def leap(self, c, u, t):
        h = .6 * B
        G = 1500
        if t < h + .2:
            self.cam(c, 540, 1000, 1.15 + .1 * u, 0)
            sky(c, "red", False, t * 200)
            glow(c, 540, 300, 900, 0xFF2030, .8)
            for k in (0, 1, 2):
                city(c, "red", 700 + 260 * k, 200, k)
            roof(c, G, kind="red")
            k = out((t - h) / .15, 2) if t > h else 0
            aura(c, 340, G + 30, 1000, FIRE, t, 1, .34)
            aura(c, 760, G + 30, 1000, VIO, t, 1, .34, 0xE4CCFF)
            for w, x, f in (("hero", 340, 1), ("rival", 760, -1)):
                fighter(c, w, x, G - 1500 * k, 3.1, POSE["hunch"] if not k else turned("fly", -70), f, t, -170, 1, 1 if w == "hero" else 0, ground=not k, mood="yell", mask=False)
            dust(c, 340, G, t - h, 8, 1, 300, 90, dur=.6)
            dust(c, 760, G, t - h, 8, 2, 300, 90, dur=.6)
        else:                                                     # side by side, up into the dark, which becomes the first shot
            v = (t - h - .2) / (4 * B - h - .2)
            self.cam(c, 540, 960, 1, 0)
            c.drawPaint(shaded(vgrad(0, 1920, (0x07020C, 0x4A0A22, 0xC23A2E))))
            glow(c, 540, 330, 900 + 700 * v, 0xFF2030, .9)
            streaks(c, PI / 2, t, (0xFFB0A0, FIRE, VIO), 60, 8, 7000, .55)
            y = lerp(1500, 760, out(v, 1.6))
            k = lerp(4.2, .8, smooth(v))
            for w, s, col, hot in (("hero", -1, FIRE, HOT), ("rival", 1, VIO, 0xE4CCFF)):
                x = 540 + s * lerp(290, 60, smooth(v))
                c.drawPath(poly([(x - 22 * k, y), (540 + s * 420 - 90, 2200), (540 + s * 420 + 90, 2200), (x + 22 * k, y)]), fill(col, .8, ADD, 22))
                aura(c, x, y + 130 * k, 270 * k, col, t, 1, .3, hot)
                fighter(c, w, x, y, k, turned("fly", -82), -s, t, -90, 1, 1 if w == "hero" else 0, mask=False, mood="yell")
            c.drawPaint(fill(0xFFF6E0, ramp(v, .82, 1) ** 2))

    # ---- sound
    def soundtrack(self, path, old=False):
        m = Mix(self)
        score(m, self)
        for t, kind, g in self.events:
            noise(m, t, kind, g)
        s = self.S
        m.riser(s["power"], s["power"] + 2 * B, .35)
        m.riser(s["doom"], s["doom"] + 4 * B, .12)
        m.riser(s["charge"], s["beams"], .22)
        m.riser(s["beams"] + 8 * B, s["blast"], .3)
        m.riser(s["leap"], self.dur - .05, .3)
        m.save(path)

    def sheet(self, out_, a=0, b=None, step=.25):
        ts = [float(q) for q in np.arange(a, b or self.dur, step)]
        with Pool(os.cpu_count()) as pool:
            ims = pool.map(self.small, ts, 4)
        cols = 12
        page = Image.new("RGB", (cols * 166, -(-len(ts) // cols) * 312), (20, 20, 24))
        dr = ImageDraw.Draw(page)
        for i, (t, im) in enumerate(zip(ts, ims)):
            x, y = i % cols * 166, i // cols * 312
            page.paste(im, (x, y + 14))
            dr.text((x + 3, y + 1), "%.2f %s" % (t, [q for q in self.cuts if q[0] <= t + 1e-6][-1][2]), fill=(255, 220, 120))
        page.save(out_, quality=88)

    def small(self, t):
        return Image.fromarray(self.picture(t)).resize((164, 292))


# ------------------------------------------------------------------ music and noises, all made from scratch
def band(s, lo, hi, soft=.35):
    f = np.fft.rfftfreq(len(s), 1 / SR)
    lf = np.log2(np.maximum(f, 1))
    g = 1 / (1 + np.exp(-(lf - np.log2(lo)) / soft * 2.2)) / (1 + np.exp((lf - np.log2(hi)) / soft * 2.2))
    return np.fft.irfft(np.fft.rfft(s) * g, len(s))


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def saw(f, n, ph=0.0):
    return 2 * ((np.arange(n) * f / SR + ph) % 1) - 1


_NOTES = {}


def note(kind, m, secs):
    """One note of an instrument, kept so it is only worked out once."""
    key = (kind, m, round(secs, 3))
    if key in _NOTES:
        return _NOTES[key]
    n = int((secs + .25) * SR)
    x = np.arange(n) / SR
    off = np.clip((secs + .06 - x) / .06, 0, 1)
    if kind == "gtr":                                             # a loud guitar chord: root, fifth, octave
        s = sum(saw(hz(m + k) * q, n, .3 * k) for k in (0, 7, 12) for q in (.996, 1.004)) / 4
        s = band(np.tanh(6 * band(s, 90, 5200)), 85, 3900) * np.minimum(1, x * 400) * off * np.exp(-x * .5)
    elif kind == "mute":                                          # the same, chugged
        s = sum(saw(hz(m + k) * q, n, .3 * k) for k in (0, 7) for q in (.996, 1.004)) / 3
        s = band(np.tanh(6 * band(s, 90, 2400) * np.exp(-x * 11)), 80, 2300) * np.minimum(1, x * 500) * off * np.exp(-x * 5)
    elif kind == "bass":
        s = band(np.tanh(2.5 * saw(hz(m), n)), 35, 700) * np.minimum(1, x * 300) * off
    elif kind == "lead":
        ph = np.cumsum(hz(m) * (1 + .006 * np.sin(2 * PI * 5.8 * x) * np.clip(x * 5 - .4, 0, 1))) / SR
        s = sum(2 * ((ph * q + r) % 1) - 1 for q, r in ((1, 0), (1.005, .4), (.995, .7), (2, .2)))
        s = band(np.tanh(1.4 * s), 260, 5200) * np.minimum(1, x * 120) * off
    elif kind == "str":
        s = band(sum(saw(hz(m) * q, n, r) for q, r in ((1, 0), (1.006, .3), (.994, .6))), 200, 4200) * np.minimum(1, x * 90) * np.exp(-x * 7) * off
    elif kind == "choir":
        att = np.minimum(1, x / .3) * np.clip((secs + .2 - x) / .3, 0, 1)
        raw = sum(saw(hz(m) * q, n, r) * (1 + .2 * np.sin(2 * PI * (4.6 + r) * x)) for q, r in ((1, 0), (1.007, .3), (.993, .6), (1.003, .8)))
        s = (band(raw, 500, 900, .18) * 1.6 + band(raw, 1000, 1500, .18) + .25 * band(raw, 2500, 3500, .2)) * att
    elif kind == "keys":
        s = sum(np.sin(2 * PI * hz(m) * k * (1 + .0004 * k * k) * x) * np.exp(-x * (1.3 + .9 * k)) / k ** 1.5 for k in range(1, 8)) * np.minimum(1, x * 400) * off
    elif kind == "brass":
        s = band(sum(saw(hz(m) * q, n, r) for q, r in ((1, 0), (1.004, .5), (.5, .2))), 45, 1300) * np.minimum(1, x / .15) * np.clip((secs + .2 - x) / .4, 0, 1)
        s = np.tanh(2.2 * s)
    s = (s / (np.abs(s).max() + 1e-9)).astype(np.float32)
    _NOTES[key] = s
    return s


def drums(rng):
    x = np.arange(int(.5 * SR)) / SR
    wn = rng.normal(0, 1, len(x))
    kit = {"kick": np.tanh(2.2 * np.sin(2 * PI * (48 * x + 6.5 * (1 - np.exp(-x * 32)))) * np.exp(-x * 9)) + .25 * wn * np.exp(-x * 300),
           "snare": .8 * band(wn, 900, 9000) * np.exp(-x * 17) + .7 * np.sin(2 * PI * (185 * x + 2 * (1 - np.exp(-x * 40)))) * np.exp(-x * 24),
           "hat": band(wn, 7000, 16000) * np.exp(-x * 55),
           "tom": np.sin(2 * PI * (82 * x + 5 * (1 - np.exp(-x * 18)))) * np.exp(-x * 7) + .15 * band(wn, 200, 1500) * np.exp(-x * 40)}
    y = np.arange(int(2 * SR)) / SR
    kit["crash"] = band(rng.normal(0, 1, len(y)), 3000, 15000) * np.exp(-y * 2.6)
    return {k: (v / np.abs(v).max()).astype(np.float32) for k, v in kit.items()}


def score(m, film):
    """D minor at 160: loud, silent when he falls, louder when he gets up, a piano at dawn, then dread."""
    S, end, kit = film.S, film.dur, drums(m.rng)

    def play(t, kind, midi, secs, g):
        m.add(t, note(kind, midi, secs), g, m.music)

    def hitd(t, k, g):
        m.add(t, kit[k], g, m.music)
    prog = [(38, (62, 65, 69)), (34, (58, 62, 65)), (41, (60, 65, 69)), (36, (60, 64, 67))]
    riff = "x.xxo.x.xxo.x.o."                                     # x is chugged, o rings, sixteen to a bar
    tune = [(0, 74, 3), (3, 77, 1), (4, 76, 2), (6, 72, 2), (8, 74, 3), (11, 70, 1), (12, 72, 2), (14, 69, 2), (16, 77, 3), (19, 81, 1), (20, 79, 2), (22, 77, 2), (24, 76, 3), (27, 77, 1), (28, 79, 2), (30, 76, 2)]

    def loud(a, b, level):
        n = int(round((b - a) / (B / 4)))
        for i in range(n):
            t, q, bar = a + i * B / 4, i % 16, i // 16
            root, ch = prog[(bar if level > 1 else bar // 2) % 4]
            if riff[q] == "x":
                play(t, "mute", root, B / 4, .15)
            elif riff[q] == "o":
                play(t, "gtr", root + (3 if q == 10 else 0), B / 2, .13)
            if q % 2 == 0:
                play(t, "bass", root - 12 + 12 * (q % 8 == 6), B / 2, .13)
                hitd(t, "hat", .06)
            if q in ((0, 3, 6, 10, 11) if level < 2 else (0, 2, 4, 6, 8, 10, 12, 14)):
                hitd(t, "kick", .34)
            if q in (4, 12):
                hitd(t, "snare", .27)
            if q == 0 and bar % (4 if level < 2 else 2) == 0:
                hitd(t, "crash", .15)
            if bar % 4 == 3 and q >= 12:
                hitd(t, "tom", .25)
            play(t, "str", ch[(0, 1, 2, 1)[q % 4]] + (12 if level > 0 else 0), B / 4, .045 if level < 2 else .05)
            if level > 0 and q == 0:
                for k in ch:
                    play(t, "choir", k, 4 * B, .04 if level < 2 else .06)
        if level > 1:
            for r in range(int((b - a) / (8 * B)) + 1):
                for p, k, ln in tune:
                    t = a + r * 8 * B + p * B / 4
                    if t + ln * B / 4 <= b + .01:
                        play(t, "lead", k, ln * B / 4 * .95, .075)
                        play(t + .75 * B, "lead", k, ln * B / 4 * .8, .018)
    loud(0, S["walls"], 0)
    loud(S["walls"], S["hammer"] + 1.2 * B, 1)
    for i in range(3):                                            # the fall: nothing but a low hum
        play(S["crater"] + 1.5 * i, "choir", 50, 1.5, .03)
        play(S["crater"] + 1.5 * i, "brass", 26, 1.5, .07 + .02 * i)
    a = S["power"]
    for i in range(32):
        u = i / 32
        hitd(a + i * B / 4, "snare" if i >= 8 else "tom", .08 + .2 * u)
        if i % 4 == 0:
            hitd(a + i * B / 4, "kick", .3)
    for i, k in enumerate((38, 41, 43, 45)):
        play(a + 2 * B * i, "gtr", k, 2 * B, .13)
        for q in (0, 7, 12, 15):
            play(a + 2 * B * i, "choir", k + 12 + q, 2 * B, .04 + .01 * i)
    loud(S["launch"], S["beams"] + 11 * B, 2)
    t0 = S["dawn"]
    for i, (q, ks) in enumerate(((0, (50, 69)), (1, (57,)), (2, (65, 77)), (3, (57, 76)), (4, (46, 74)), (5, (53,)), (6, (62, 72)), (7, (53, 74)), (8, (48, 67)), (9, (55, 69)))):
        for k in ks:
            play(t0 + q * B, "keys", k, 1.6, .15 if k > 63 else .1)
    for k in (62, 65, 69):
        play(t0, "choir", k, 8 * B, .015)
    a = S["threat"]
    for q, k, ln in ((1, 26, 3), (5, 27, 2.5), (7.5, 26, 2), (9.5, 32, 2.5)):
        play(a + q * B, "brass", k, ln * B, .22)
        play(a + q * B, "brass", k + 6, ln * B, .1)
        hitd(a + q * B, "tom", .4)
    for k in (62, 63, 68):
        play(a + 5 * B, "choir", k, 7 * B, .045)
    a = S["leap"]
    for i in range(16):
        hitd(a + i * B / 4, "tom" if i % 2 else "kick", .2 + .015 * i)
        play(a + i * B / 4, "mute", 38 + (i // 4) * 1, B / 4, .16)


def noise(m, t, kind, g):
    rng = m.rng

    def env(secs, dec):
        x = np.arange(int(secs * SR)) / SR
        return x, np.exp(-x * dec)

    def punch(q, low=62):
        x, e = env(.5, 11)
        s = 1.1 * np.sin(2 * PI * (low * x + 4.5 * (1 - np.exp(-x * 38)))) * e + 1.1 * band(rng.normal(0, 1, len(x)), 350, 5200) * np.exp(-x * 42)
        m.add(t, np.tanh(2.4 * s), .36 * q)

    def boom(q, secs=2.4):
        x, e = env(secs, 2.4 if secs < 3 else 1.3)
        s = 2.4 * band(rng.normal(0, 1, len(x)), 30, 380) * e + 1.2 * np.sin(2 * PI * (34 * x + 7 * (1 - np.exp(-x * 9)))) * e + .5 * band(rng.normal(0, 1, len(x)), 800, 6000) * np.exp(-x * 14)
        m.add(t, np.tanh(1.8 * s) * np.minimum(1, (secs - x) / .3), .55 * q)

    def metal(q, base=2100, dec=6):
        x, e = env(1.1, dec)
        m.add(t, sum(np.sin(2 * PI * base * k * x + k) * np.exp(-x * dec * k ** .5) for k in (1, 1.47, 2.09, 2.76, 3.9)) / 4, .16 * q)

    def swish(q, secs=.28, lo=500, hi=4500):
        m.add(t - .06, m.noise(secs, lo, hi), .26 * q)
    if kind == "hit":
        punch(.6 + .5 * g)
    elif kind == "big":
        swish(1)
        punch(1.3, 48)
        boom(.75, 1.5)
    elif kind in ("swing", "whoosh"):
        swish(1.1 * g, .28 if kind == "swing" else .6, 300)
    elif kind == "cut":
        swish(.7 * g, .2, 900, 7000)
        m.thud(t, .25 * g, 60)
    elif kind == "slash":
        swish(1.1, .24, 1500, 9000)
        metal(.6, 2600, 9)
    elif kind in ("blade", "clang"):
        metal(1.2, 1850, 4)
        swish(.8, .35, 1500, 9000)
        if kind == "clang":
            punch(1)
    elif kind in ("crash", "boom", "crack"):
        boom({"crash": .6, "boom": 1.0, "crack": .5}[kind], 1.2 if kind == "crash" else 2.4)
        for i in range(9):                                        # bits of wall
            x, e = env(.09, 50)
            m.add(t + .05 + .45 * rng.random(), band(rng.normal(0, 1, len(x)), 600, 4000) * e, .16 * rng.random())
    elif kind == "blast":
        boom(1.35, 5)
    elif kind == "skid":
        m.add(t, band(rng.normal(0, 1, int(1.0 * SR)), 900, 5000) * np.linspace(1, 0, int(1.0 * SR)) ** 1.5, .06)
    elif kind == "heart":
        m.heart(t, .75)
    elif kind in ("aura", "ignite", "dark", "beam", "wind"):
        secs = {"aura": 2.2, "ignite": .9, "dark": 1.5, "beam": 4.2, "wind": 1.5}[kind]
        n = int(secs * SR)
        x = np.arange(n) / SR
        e = np.minimum(1, x / .06) * np.minimum(1, (secs - x) / .4)
        roar = band(rng.normal(0, 1, n), 90, 1400) * (1 + .5 * np.sin(2 * PI * 13 * x))
        if kind in ("dark", "beam"):
            roar = roar + np.tanh(3 * (saw(55, n) + saw(55.7, n) + .6 * saw(82.3, n))) * (.6 if kind == "beam" else .9) * (.7 + .3 * np.sin(2 * PI * 9 * x))
        m.add(t, roar / np.abs(roar).max() * e, {"aura": .34, "ignite": .34, "dark": .24, "beam": .34, "wind": .3}[kind] * (.6 + .4 * g))
    elif kind == "chip":
        for i in range(6):
            m.add(t + .06 * i * rng.random(), m.tone(2400 + 1800 * rng.random(), .16, 30), .07)
    elif kind == "tear":
        boom(.9)
        x, e = env(1.6, 2.5)
        m.add(t, np.tanh(3 * band(rng.normal(0, 1, len(x)), 1200, 7000) * (np.sin(2 * PI * 23 * x) > -.2)) * e, .14)
        metal(.6, 700, 2.5)
    elif kind == "dread":
        m.thud(t, .7, 38)


def thumbnail(path):
    """The two of them face to face with fire and violet between, and two big words."""
    from pendulum_thumbnail import headline
    s = skia.Surface(W, H)
    c = s.getCanvas()
    for who, q, bg in (("hero", ((-40, -40), (640, -40), (440, 1960), (-40, 1960)), (0x5A0E1C, 0xFF7A20)), ("rival", ((640, -40), (1120, -40), (1120, 1960), (440, 1960)), (0x160A34, 0x7A34E0))):
        c.save()
        c.clipPath(poly(q), skia.ClipOp.kIntersect, True)
        c.drawPaint(shaded(vgrad(0, 1920, bg)))
        radial(c, 540, 960, 380, 0xFFFFFF, 3, 60, .5)
        hero = who == "hero"
        c.translate(255 if hero else 840, 1000)
        c.scale(6.2, 6.2)
        face_front(c, who, 1.0, "yell" if hero else "set", 1 if hero else 0, 1.05, .9, hurt=hero)
        c.restore()
    c.drawLine(640, -40, 440, 1960, pen(0xFFFFFF, 26))
    for i in range(5):
        bolt(c, (640, -40), (440, 1960), (HOT, VIO)[i % 2], i, 9, .16)
    headline(c, "NO WORDS.", 300, 900, 0xFFF6E0)
    headline(c, "JUST WAR.", 1600, 900, 0xFFC53D)
    s.makeImageSnapshot().save(path, skia.kJPEG)


def main():
    film, a = Film(), sys.argv[1:]
    if not a:
        return print(__doc__)
    if a[0] == "--sheet":
        film.sheet(a[1], *map(float, a[2:]))
    elif a[0] == "--stills":
        os.makedirs(a[2], exist_ok=True)
        for s in a[1].split(","):
            Image.fromarray(film.picture(float(s))).save(os.path.join(a[2], s + ".jpg"), quality=92)
    elif a[0] == "--sound":
        film.soundtrack(a[1])
    elif a[0] == "--thumbnail":
        thumbnail(a[1])
    else:
        film.video(a[0])


if __name__ == "__main__":
    main()
