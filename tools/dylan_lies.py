"""EVERY TIME YOU LIE, SOMEONE DIES: sam's "In this town" story in the grown-up cartoon look, ending on the question.

    .venv/bin/python tools/dylan_lies.py --sheet sheet.jpg       every option is in the note at the top of tools/short_kit.py

Story by sam, 2026-12-22, with sam's OK for the added small lies (homework, nan's cooking) and the prom rule. Sam chose to stop at
the question, and the deep voice. People and light come from teen_look.py; the places here can be used again: town (with its
bell and windows), snow, kitchen, garden, mower, bedroom, photo. Every death puts out one window in the town.
"""
import math
import os
import sys
from contextlib import contextmanager

import numpy as np
import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import short_kit as K
import teen_look as T
import pendulum_video as V
from cartoon_look import G, curve, lines, oval, paint
from pendulum_video import ease, lerp

W, H, PI, INK, E = V.W, V.H, math.pi, T.INK, T.E


def mix(a, b, u):
    return sum(int(lerp(a >> k & 255, b >> k & 255, min(1, max(0, u)))) << k for k in (16, 8, 0))


def blink(t, seed=0):
    """How open the eyes are: a quick blink every few seconds."""
    q = (t + seed * 1.37) % (2.9 + 0.5 * (seed % 3))
    return 1 - 0.92 * max(0.0, 1 - abs(q - 0.12) / 0.085)


def cached(name, draw, blur=0.0, store={}):
    """A picture of a place, kept, with room round the edges for the camera."""
    if name not in store:
        s = skia.Surface(W + 400, H + 400)
        c = s.getCanvas()
        c.translate(200, 200)
        draw(c)
        im = s.makeImageSnapshot()
        if blur:
            s = skia.Surface(W + 400, H + 400)
            s.getCanvas().drawImage(im, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur, blur, skia.TileMode.kClamp)))
            im = s.makeImageSnapshot()
        store[name] = im
    return store[name]


def place(c, name, draw, blur=0.0, x=0.0, y=0.0, z=1.0):
    c.save()
    c.translate(540, 900)
    c.scale(z, z)
    c.translate(-540 - x, -900 - y)
    c.drawImage(cached(name, draw, blur), -200, -200, skia.SamplingOptions(skia.FilterMode.kLinear))
    c.restore()


def down(c, top, low, y0=0, y1=H):
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [V.rgb(top), V.rgb(low)])))


def shade(c, col, a):
    if a > 0:
        c.save()
        c.resetMatrix()
        c.drawPaint(paint(col, 0, a))
        c.restore()


def words(c, txt, x, y, size, col, rot=0.0, font="cap", a=1.0):
    f = V.font(font, size)
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.drawString(txt, -f.measureText(txt) / 2, size * 0.36, f, paint(col, 0, a))
    c.restore()


# ------------------------------------------------------------------ places
WINDOWS = [(150, 1190), (236, 1190), (150, 1300), (460, 1220), (640, 1235), (842, 1170), (930, 1170), (842, 1290), (930, 1290), (330, 1130), (738, 1120)]


def house(g, x, y, w, h, wall, roof, rim=0xE58A6A):
    """x is the middle and y the ground."""
    g.shape(lines([(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y), (x - w / 2, y)]), wall, 5)
    g.shape(lines([(x + w * 0.2, y - h * 1.62), (x + w * 0.32, y - h * 1.62), (x + w * 0.32, y - h * 1.1), (x + w * 0.2, y - h * 1.1)]), roof, 5)
    g.shape(np.array([(x - w * 0.6, y - h * 0.97), (x, y - h * 1.6), (x + w * 0.6, y - h * 0.97)], float), roof, 5)
    g.line([(x - w * 0.57, y - h * 0.985), (x, y - h * 1.57)], 5, rim)


def town(c):
    down(c, 0x1B1740, 0xF08A5A, -100, 1150)
    r = np.random.default_rng(2)
    for _ in range(50):
        c.drawCircle(r.uniform(-200, 1280), r.uniform(-200, 480), r.uniform(1.2, 3.2), paint(0xFFF3DC, 0, r.uniform(0.3, 0.9)))
    g = G(c, 0, 1)
    for x, y, s in ((120, 700, 1.3), (900, 600, 1.0), (640, 830, 1.5)):   # long thin clouds
        g.shape(curve([(x - 260 * s, y), (x - 60 * s, y - 26 * s), (x + 120 * s, y - 12 * s), (x + 290 * s, y + 6), (x + 40 * s, y + 16 * s)]), 0x8A4A78, 0)
    g.shape(curve([(-300, 1180), (-100, 960), (240, 1010), (560, 930), (860, 1000), (1300, 930), (1400, 1300)]), 0x4A2E62, 0)
    for k in range(40):                                           # pines on the hill
        x, z = -200 + 38 * k, r.uniform(0.7, 1.3)
        y = 1040 + 26 * math.sin(k)
        g.shape(np.array([(x - 22 * z, y), (x, y - 110 * z), (x + 22 * z, y)], float), 0x35234F, 0)
    # the church, with an open place for the bell
    g.shape(lines([(424, 640), (656, 640), (668, 1260), (412, 1260)]), 0x3A2A58, 6, 0x271C42, (-30, 0))
    g.shape(np.array([(392, 646), (540, 250), (688, 646)], float), 0x2A1E46, 6, 0x1C1434, (-26, 0))
    g.line([(400, 636), (540, 262)], 6, 0xF0A070)
    g.line([(540, 252), (540, 160)], 11, 0x2A1E46, 3)
    g.line([(510, 194), (570, 194)], 11, 0x2A1E46, 3)
    g.shape(np.vstack([[(462, 890), (462, 740)], curve([(462, 740), (486, 690), (540, 668), (594, 690), (618, 740)], False), [(618, 740), (618, 890)]]), 0xF6A868, 6, 0xD9784E, (0, 40))
    g.line([(446, 892), (634, 892)], 14, 0x2A1E46, 3)
    g.shape(oval(540, 985, 42, 42), 0xFFE0A0, 6)
    g.line([(540, 985), (540, 957)], 5, INK)
    g.line([(540, 985), (560, 994)], 5, INK)
    for x, y, w, h, a, b in ((330, 1250, 170, 170, 0x43305E, 0x2A1E46), (738, 1250, 170, 180, 0x4A2F55, 0x301C40), (193, 1420, 270, 290, 0x54385F, 0x2F2048), (886, 1420, 270, 310, 0x3F3364, 0x281F48), (460, 1370, 190, 200, 0x5A3A58, 0x36223F), (640, 1370, 180, 190, 0x483560, 0x2C1E46)):
        house(g, x, y, w, h, a, b)
    g.shape(curve([(-300, 1400), (200, 1372), (540, 1384), (900, 1368), (1400, 1400), (1400, 2300), (-300, 2300)]), 0x261A3E, 0)
    g.shape(np.array([(430, 1372), (640, 1372), (1000, 2200), (60, 2200)], float), 0x3A2A52, 0)
    for k in range(5):
        y = 1420 + 34 * k * (1 + k * 0.4)
        g.line([(536, y), (536, y + 14 + 10 * k)], 6 + 2 * k, 0x7A5A78)
    for x, y in ((90, 1560), (990, 1570)):                        # street lamps
        g.line([(x, y), (x, y - 330)], 12, 0x1A1230)
        g.shape(lines([(x - 20, y - 380), (x + 20, y - 380), (x + 14, y - 328), (x - 14, y - 328)]), 0xFFE0A0, 5)


def bell(g, x, y, s, ang):
    with g.at(x, y, s, rot=ang):
        g.shape(oval(0, 128, 17, 20), 0x6E4A22, 5)
        g.shape(curve([(-18, 0), (18, 0), (44, 30), (52, 80), (74, 118), (0, 126), (-74, 118), (-52, 80), (-44, 30)]), 0xE0A840, 6, 0x9A6A20, (-12, -4))
        g.line(curve([(-58, 98), (0, 104), (58, 98)], False), 4, 0x9A6A20)
        g.shape(oval(0, -6, 15, 15), 0x6E4A22, 5)


def town_live(c, t, out=(), swing=1.0):
    """The town with its windows lit. out is [(window number, how dark it has gone)]."""
    place(c, "town", town)
    g, gone = G(c, 0, 0), dict(out)
    for k, (x, y) in enumerate(WINDOWS):
        a = (0.92 + 0.08 * math.sin(t * 3 + k * 2)) * (1 - gone.get(k, 0))
        s = 26 if y > 1150 else 20
        g.shape(lines([(x - s, y - s * 1.2), (x + s, y - s * 1.2), (x + s, y + s * 1.2), (x - s, y + s * 1.2)]), mix(0x120C22, 0xFFD27A, a), 5)
        g.line([(x, y - s), (x, y + s)], 4)
        g.line([(x - s, y), (x + s, y)], 4)
        if a > 0.05:
            T.glow(c, x, y, 90, 0xFFB75A, 0.5 * a)
    for x in (90, 990):
        T.glow(c, x, 1206, 210, 0xFFC46B, 0.6)
    bell(G(c, t, 1), 540, 712, 1.0, 0.62 * swing * math.sin(t * 5.2 + 0.9))


def snow(c, t, n=170, seed=8, wind=60, keep=None):
    r = np.random.default_rng(seed)
    for _ in range(n):
        z = r.uniform(0.3, 1) ** 2
        x = (r.uniform(0, W) - wind * t * (0.5 + z) + 22 * math.sin(t * 1.4 + 9 * z)) % (W + 40) - 20
        y = (r.uniform(0, H) + t * (110 + 330 * z)) % (H + 40) - 20
        if keep and math.hypot((x - keep[0]) / keep[2], (y - keep[1]) / keep[3]) < 1:
            continue
        c.drawCircle(x, y, 2 + 8 * z, paint(0xF4F9FF, 0, 0.85 - 0.45 * z))


def woods(c):
    T.far_woods(c)
    T.big_tree(c)


def kitchen(c):
    down(c, 0x6A4238, 0x3A2430)
    g = G(c, 0, 1)
    for x in range(-180, 1300, 90):
        c.drawRect(skia.Rect.MakeXYWH(x, -200, 40, 1800), paint(0x7A4E40, 0, 0.35))
    g.shape(lines([(-200, 1180), (1400, 1180), (1400, 2200), (-200, 2200)]), 0x5A3A34, 6)
    for x, y in ((-60, 250), (110, 250), (960, 250)):             # cupboards
        g.shape(lines([(x, y), (x + 160, y), (x + 160, y + 330), (x, y + 330)]), 0x9A6A4A, 6, 0x744A36, (-10, -8))
        g.shape(oval(x + 134, y + 170, 8, 8), 0xE9C46A, 4)
    for x, h, col in ((20, 90, 0x3E7A78), (80, 60, 0xC9573F), (134, 76, 0xE0B050)):
        g.shape(curve([(x - 24, 700), (x - 26, 700 - h), (x + 26, 700 - h), (x + 24, 700)]), col, 5)
    g.shape(lines([(-200, 700), (250, 700), (250, 726), (-200, 726)]), 0x9A6A4A, 5)
    g.shape(lines([(420, 260), (860, 260), (860, 720), (420, 720)]), 0xE8DCC8, 6)
    g.shape(lines([(446, 286), (834, 286), (834, 694), (446, 694)]), 0x2A2450, 5, inside=lambda: (
        g.shape(curve([(400, 640), (640, 600), (880, 640), (880, 740), (400, 740)]), 0x4A5A86, 0), house(g, 640, 640, 180, 150, 0x43406E, 0x2A2850, 0x8FA9D0)))


def garden(c):
    down(c, 0x3FA0E8, 0xFFF0C0, -100, 1000)
    T.glow(c, 860, 170, 620, 0xFFF3B0, 1.0)
    c.drawCircle(860, 170, 92, paint(0xFFFBE0))
    g = G(c, 0, 1)
    house(g, 200, 930, 420, 330, 0xE8C9A0, 0xA8503C, 0xFFE0B0)
    for x in (110, 290):
        g.shape(lines([(x - 40, 690), (x + 40, 690), (x + 40, 790), (x - 40, 790)]), 0x7FC4E8, 6)
        g.line([(x, 690), (x, 790)], 5)
    g.shape(curve([(480, 940), (470, 800), (560, 740), (640, 790), (720, 720), (840, 770), (940, 730), (1080, 780), (1400, 740), (1400, 1000), (480, 1000)]), 0x3F8A3E, 6, 0x2A6A34, (-10, -26))
    for k in range(-3, 24):
        x = k * 58
        g.shape(np.array([(x, 1010), (x, 868), (x + 20, 840), (x + 40, 868), (x + 40, 1010)], float), 0xF4EEE0, 5, 0xC8BCA8, (-8, 0))
    g.line([(-200, 910), (1400, 910)], 16, 0xF4EEE0, 4)
    g.shape(lines([(-200, 990), (1400, 990), (1400, 2300), (-200, 2300)]), 0x6FBE4A, 0)
    for k in range(-5, 6):                                        # mown stripes
        if k % 2:
            c.drawPath(skia.Path().addPoly([skia.Point(540 + k * 90, 990), skia.Point(540 + k * 90 + 90, 990), skia.Point(540 + k * 330 + 330, 2300), skia.Point(540 + k * 330, 2300)], True), paint(0x84D05A))
    r = np.random.default_rng(5)
    for k in range(46):
        x, col = -150 + 30 * k, (0xE8485A, 0xF2C230, 0xF28AB8, 0xFFFFFF)[k % 4]
        y = 1000 + r.uniform(-10, 14)
        g.line([(x, y + 20), (x, y - 14)], 5, 0x2A6A34)
        c.drawCircle(x, y - 20, 12, paint(col))
        c.drawCircle(x, y - 20, 4, paint(0x7A4A20))


def mower(g, x, y, s, t):
    with g.at(x, y + 3 * math.sin(t * 60), s):
        g.line(curve([(-60, -110), (-190, -250), (-300, -390), (-350, -400)], False), 16, 0x3A3D50, 5)
        g.shape(curve([(-130, -46), (-120, -110), (-40, -132), (90, -124), (150, -70), (152, -24), (-130, -24)]), 0xD8344A, 7, 0x9A2034, (-10, -16))
        g.shape(curve([(-50, -130), (-44, -196), (56, -196), (62, -130)]), 0x4A4D62, 7, 0x2E3044, (-10, -8))
        g.shape(oval(6, -204, 34, 12), 0x8B90A6, 6)
        for wx, r in ((-94, 48), (108, 40)):
            g.shape(oval(wx, -34, r, r), 0x22202E, 7)
            g.shape(oval(wx, -34, r * 0.5, r * 0.5), 0xC8CCD8, 5)
            a = t * 9
            g.line([(wx - r * 0.4 * math.cos(a), -34 - r * 0.4 * math.sin(a)), (wx + r * 0.4 * math.cos(a), -34 + r * 0.4 * math.sin(a))], 5, INK)


def bedroom(c):
    down(c, 0x1C2348, 0x11142C)
    g = G(c, 0, 1)
    # the door, with the suit hanging on it
    g.shape(lines([(60, 180), (470, 180), (470, 1500), (60, 1500)]), 0x3C4068, 7, 0x2A2D50, (-16, 0))
    for y in (240, 860):
        g.shape(lines([(110, y), (420, y), (420, y + 540), (110, y + 540)]), 0x343860, 5)
    g.shape(oval(436, 900, 17, 17), 0xE9C46A, 5)
    # the window
    g.shape(lines([(640, 220), (1040, 220), (1040, 760), (640, 760)]), 0x6A7098, 7)
    g.shape(lines([(668, 248), (1012, 248), (1012, 732), (668, 732)]), 0x3A5A9A, 5, inside=lambda: (T.glow(c, 880, 380, 240, 0xCFE0FF, 0.7), c.drawCircle(880, 380, 48, paint(0xEAF2FF)), g.shape(curve([(640, 720), (760, 650), (900, 690), (1040, 640), (1040, 800), (640, 800)]), 0x1C2C5A, 0)))
    g.line([(840, 248), (840, 732)], 12, 0x6A7098, 3)
    g.line([(668, 490), (1012, 490)], 12, 0x6A7098, 3)
    beam = skia.Path().addPoly([skia.Point(668, 248), skia.Point(1012, 248), skia.Point(700, 1900), skia.Point(120, 1900)], True)
    c.drawPath(beam, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, Color=V.rgb(0x7FA2FF, 0.13), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)))


def hanging_suit(c, sway):
    g = G(c, 0, 1)
    with g.at(265, 330, 0.80, rot=sway):
        g.line(curve([(0, 100), (0, 30), (24, 0), (0, -28), (-22, -6)], False), 9, 0xB8BCCB, 4)
        with g.at(0, -70):
            T.suit(g, None)
        for sx in (-1,):
            g.shape(curve([(-130, 216), (-182, 236), (-214, 460), (-210, 1160), (-150, 1160), (-146, 460)]), 0x27304E, E, 0x181D35, (-14, -4))
    c.drawRect(skia.Rect.MakeXYWH(40, 1240, 450, 300), paint(0x2F3258))
    g.line([(40, 1240), (490, 1240)], 5)
    c.save()
    c.translate(330, 700)
    c.rotate(-7 + 40 * sway)
    c.drawRect(skia.Rect.MakeXYWH(-104, -66, 208, 132), paint(INK))
    c.drawRect(skia.Rect.MakeXYWH(-98, -60, 196, 120), paint(0xFFE3A8))
    words(c, "PROM", 0, -20, 50, 0x8E2438)
    words(c, "TOMORROW", 0, 32, 27, 0x3A2A52)
    c.restore()


def hall_banner(c):
    T.prom_hall(c)
    g = G(c, 0, 1)
    g.shape(curve([(130, 470), (540, 520), (950, 470), (962, 610), (540, 664), (118, 610)]), 0xE8DCC8, 7, 0xB9A896, (0, -12))
    words(c, "WHO DO YOU LOVE?", 540, 566, 74, 0x8E2438)


# ------------------------------------------------------------------ the video
class Film(K.Maths):
    SCRIPT = [
        ("town", "In this town, every time you lie, someone dies.", 0.69),
        ("name", "My name's Dylan.", 0.48),
        ("only", "And I'm the only one who lies.", 0.97),
        ("george", "Last winter, old man George was found frozen in the woods.", 0.55),
        ("cold", "Everyone blamed the cold.", 0.62),
        ("me", "But no. It was me.", 0.83),
        ("homework", "I told my mum I'd done my homework.", 1.39),
        ("garden", "In the summer, the town gardener had a heart attack.", 0.69),
        ("sun", "People said the sun got him.", 0.62),
        ("nan", "But I'd just told my nan I loved her cooking.", 1.39),
        ("secret", "It's my biggest secret. And tomorrow, it gets tested.", 0.69),
        ("stand", "At prom, you have to stand up and tell the whole town who you love.", 0.69),
        ("ellie", "My date is Ellie.", 0.55),
        ("sue", "But I like my friend Sue.", 0.62),
        ("never", "And I've never told anyone.", 1.18),
        ("lie", "So, do I lie, and let someone die?", 0.83),
        ("heart", "Or break Ellie's heart?", 4.40),
    ]
    SCENES = [("town", 0, "dusk"), ("name", -0.2, "street"), ("only", -0.12, "alone"), ("george", -0.3, "search"), ("cold", -0.15, "mourners"), ("me", -0.2, "guilty"), ("homework", -0.2, "mum"),
              ("garden", -0.4, "gardener"), ("garden", 0, "rolls_on"), ("sun", -0.2, "looking_down"), ("nan", -0.2, "stew"), ("secret", -0.3, "room"), ("stand", -0.2, "stage"),
              ("ellie", -0.2, "ellie"), ("sue", -0.15, "sue"), ("never", -0.15, "photo"), ("lie", -0.35, "choice"), ("lie", 0, "who_dies"), ("heart", -0.2, "hopeful"), ("heart", 0, "decide")]
    VOICE, VOICE_SPEED, MUSIC, NOW, INK, FPS, START, CAPTION_SIZE = "supertonic:6", 0.92, None, 0xFFC861, 0x0A0716, 30, 0.25, 84
    THUMB = ("me:me+0.3", "ONE LIE", "SOMEONE DIES")
    CRF, RATE = 21, 12

    def __init__(self):
        super().__init__()
        at = {"rolls_on": self.at("garden", "heart") - 0.12, "who_dies": self.at("lie", "let") - 0.1, "decide": self.E["heart"] + 0.3}
        begin = [at.get(f, a) for a, _, f in self.cuts]
        self.cuts = [(a, b, f) for a, b, (_, _, f) in zip(begin, begin[1:] + [self.dur], self.cuts)]
        self.black = self.dur - 0.85

    def paper(self, c):
        pass

    def __getstate__(self):
        return {k: v for k, v in super().__getstate__().items() if k != "_grain"}

    def after(self, c, t):
        """Dark corners and moving grain, under the captions."""
        c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((540, 860), 1240, [V.rgb(0x03040A, 0), V.rgb(0x03040A, 0), V.rgb(0x03040A, 0.6)], [0, 0.5, 1])))
        if not hasattr(self, "_grain"):
            r = np.random.default_rng(1)
            self._grain = []
            for _ in range(5):
                n = np.clip(r.normal(128, 26, (H // 2, W // 2)), 0, 255).astype(np.uint8)
                self._grain.append(skia.Image.fromarray(np.dstack([n, n, n, np.full_like(n, 255)]), colorType=skia.kRGBA_8888_ColorType))
        p = skia.Paint(BlendMode=skia.BlendMode.kOverlay, Alphaf=0.22)
        c.drawImageRect(self._grain[int(t * 12) % 5], skia.Rect.MakeWH(W, H), skia.SamplingOptions(), p)

    @contextmanager
    def cam(self, c, x=540, y=900, z=1.0, shake=2.0, roll=0.0):
        t = self.now
        c.save()
        c.translate(540 + shake * 1.6 * math.sin(t * 1.1), 900 + shake * 1.6 * math.cos(t * 0.83))
        c.rotate(roll + 0.12 * shake * math.sin(t * 0.7))
        c.scale(z, z)
        c.translate(-x, -y)
        yield
        c.restore()

    def who(self, c, name, x, y, s, wear, tint=0xFFFFFF, rim=None, side=-1, dim=0.6, blur=0.0, wide=9, below=1200, seed=0, open_=1.0, hands=None, wob=1.0, **face):
        """Somebody in the light, breathing and blinking."""
        t = self.now
        face["tilt"] = face.get("tilt", 0) + 0.014 * math.sin(t * 1.3 + seed)
        g_t = t

        def draw(k):
            g = G(k, g_t, wob)
            T.person(g, name, x, y + 5 * math.sin(t * 2.1 + seed), s, wear, open_=max(0.06, open_ * blink(t, seed)), hands=(lambda L: hands(g, L)) if hands else None, **face)
        T.lit(c, draw, tint, rim, side, wide, dim, blur, below)

    # ---- the town
    def dusk(self, c, u, t):
        """Starts on the swinging bell, pulls back to the whole town. One window goes out on "dies"."""
        z = lerp(3.3, 1.12, ease(t, 0.25, 1.9))
        dies = self.since("town", "dies")
        with self.cam(c, 540, lerp(800, 900, ease(t, 0.25, 1.9)), z, 1.5):
            town_live(c, self.now, [(0, ease(dies, 0.0, 0.08)), (1, ease(dies, 0.0, 0.08)), (2, ease(dies, 0.0, 0.08))])
            g = G(c, self.now, 1)
            for k in range(9):                                    # birds leave the tower
                q = t - 0.05 - 0.05 * k
                if q > 0:
                    x, y = 540 + (-1) ** k * (40 + (260 + 40 * k) * q), 760 - (170 + 30 * k) * q + 14 * k
                    f = 15 * math.sin(self.now * 22 + k)
                    g.line(curve([(x - 26, y - f), (x - 10, y - 6), (x, y + 4), (x + 10, y - 6), (x + 26, y - f)], False), 7, 0x140E26)
        shade(c, 0x05030C, 0.2 * ease(dies, 0.0, 0.1))

    def crowd_behind(self, c, dark, t):
        for k, (n, x, y, wear, m) in enumerate((("ana", 150, 850, T.top(0x9A5A3A, 0x6A3A28), "smile"), ("raj", 930, 830, T.top(0x5A6A4A, 0x3A4A34), "smile"), ("jen", 330, 800, T.top(0x4A6A8A, 0x304A66), "smile"), ("tom", 770, 790, T.top(0x7A4A5A, 0x54303E), "smile"))):
            self.who(c, n, x + (8 if x < 540 else -8) * t, y, 0.62, wear, mix(0xE0A8A8, 0x1C1838, dark), 0xFFA878 if dark < 0.5 else None, -1, 0.5, 2.5, 6, seed=k, mood=m, gaze=(0.4 * (1 if x < 540 else -1), 0), worry=0.3)

    def street(self, c, u, t):
        with self.cam(c, 540, 900, lerp(1.0, 1.05, u)):
            place(c, "town_blur", lambda k: (town(k)), 7, 0, 150, 1.55)
            for x, y in ((150, 1010), (330, 980), (930, 1000)):
                T.glow(c, x, y, 150, 0xFFB75A, 0.5)
            self.crowd_behind(c, 0, t)
            self.who(c, "dylan", 540, 790, 1.12, T.hooded_down, 0xF2D2D0, 0xFFA066, -1, 0.65, wide=11, seed=2, gaze=(lerp(-0.7, 0, ease(t, 0.35, 0.15)), lerp(0.5, 0, ease(t, 0.35, 0.15))), mood="flat", worry=0.6, turn=lerp(-0.4, 0, ease(t, 0.3, 0.3)))

    def alone(self, c, u, t):
        """Everyone behind him goes dark on "only"."""
        d = ease(self.since("only", "only"), -0.05, 0.18)
        with self.cam(c, 540, 850, lerp(1.24, 1.42, ease(u, 0, 1))):
            place(c, "town_blur", town, 7, 0, 150, 1.55)
            shade(c, 0x07051A, 0.72 * d)
            self.crowd_behind(c, d, t + 1)
            self.who(c, "dylan", 540, 790, 1.12, T.hooded_down, mix(0xF2D2D0, 0xD8C8E8, d), mix(0xFFA066, 0xFF5A4A, d), -1, 0.65, wide=11, seed=2.8, mood="flat", worry=0.75, low=0.3 * d,
                     gaze=(lerp(0, 0.6, ease(self.since("only", "lies"), 0.05, 0.12)), lerp(0, 0.3, ease(self.since("only", "lies"), 0.05, 0.12))))

    # ---- George
    def torch(self, c, x0, y0, x1, y1, w):
        p = skia.Path()
        a = math.atan2(y1 - y0, x1 - x0)
        n = (-math.sin(a) * w, math.cos(a) * w)
        p.addPoly([skia.Point(x0, y0), skia.Point(x1 + n[0], y1 + n[1]), skia.Point(x1 - n[0], y1 - n[1])], True)
        c.drawPath(p, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18), Shader=skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [V.rgb(0xFFE8B8, 0.75), V.rgb(0xFFE8B8, 0.10)])))
        T.glow(c, x1, y1, w * 1.7, 0xFFE8B8, 0.34)

    def search(self, c, u, t):
        """Torches sweep the dark woods, then find him."""
        f = self.since("george", "found")
        hit = ease(f, 0.0, 0.35)
        with self.cam(c, lerp(560, 330, ease(f, 0.1, 1.2)), lerp(900, 1010, ease(f, 0.1, 1.2)), lerp(1.04, 1.75, ease(f, 0.1, 1.2))):
            place(c, "woods", woods)
            T.lit(c, lambda k: T.george(G(k, self.now, 1)), mix(0x5A6A9A, 0xE6E6F4, hit), 0xFFE0A8, 1, 7)
            shade(c, 0x050A1E, 0.55 - 0.3 * hit)
            sx = lerp(860 - 260 * math.sin(t * 2.6), 250, hit)
            self.torch(c, 1010, 1760, sx, lerp(820, 1040, hit), 150)
            self.torch(c, 640, 1840, lerp(420 + 330 * math.sin(t * 2.1 + 1), 230, hit), lerp(760, 1060, hit), 130)
            g = G(c, self.now, 1)
            for x, s, q in ((1000, 1.5, 0), (640, 1.35, 2)):      # the people who are looking
                with g.at(x + 6 * math.sin(self.now * 5 + q), 1690, s):
                    g.shape(oval(0, -10, 50, 60), 0x060A18, 0)
                    g.shape(curve([(-56, -26), (0, -84), (56, -26), (0, -40)]), 0x060A18, 0)
                    g.shape(curve([(-24, 30), (24, 30), (120, 100), (140, 500), (-140, 500), (-120, 100)]), 0x060A18, 0)
        snow(c, self.now)

    def mourners(self, c, u, t):
        with self.cam(c, 540, 900, lerp(1.0, 1.07, u)):
            place(c, "far_woods", T.far_woods, 5)
            G(c, 0, 1).shape(curve([(-300, 1040), (300, 1010), (900, 1030), (1400, 1010), (1400, 2200), (-300, 2200)]), 0xA9BEDF, 0)
            for k, (n, x, y, s, col, hat, m, gz) in enumerate((("raj", 330, 800, 0.72, (0x4A3A5A, 0x30243E), None, "sad", (0.2, 0.7)), ("nan", 760, 810, 0.72, (0x5A4A6A, 0x3C304A), None, "sad", (-0.2, 0.7)),
                                                                 ("tom", 210, 930, 0.98, (0x3A4A6A, 0x26324A), T.beanie(0x2F6A6A, 0x1E4A4C), "sad", (0.5, 0.6)), ("mum", 868, 940, 0.98, (0x6A3A4A, 0x482632), T.beanie(0x9A5A3A, 0x6A3A28), "sad", (-0.5, 0.5)), ("gardener", 540, 880, 1.04, (0x3F5A44, 0x2A3E30), T.beanie(0x8E2438, 0x5E1428), "flat", (0, 0.5)))):
                self.who(c, n, x, y, s, T.top(*col, "coat"), 0xB4C2E4, 0xDCE8FF, -1 if x < 600 else 1, 0.5, 2 if k < 2 else 0, seed=k, hat=hat, mood=m, gaze=gz, worry=0.9, open_=0.8, tilt=0.05 * math.sin(k * 2) + (0.05 * math.sin(self.now * 5) if n == "gardener" else 0))
                b = (self.now * 0.5 + k * 0.23) % 1               # breath in the cold
                T.glow(c, x + 50 * b, y + 100 * s - 60 * b, 60 + 90 * b, 0xDCE8FA, 0.4 * (1 - b), 0.7)
        snow(c, self.now, 130, 5)

    def guilty(self, c, u, t):
        """The first picture sam saw: he looks at George, then at us on "me"."""
        me = ease(self.since("me", "me"), -0.15, 0.12)
        with self.cam(c, lerp(560, 650, ease(u, 0, 1)), lerp(900, 950, ease(u, 0, 1)), lerp(1.0, 1.22, ease(u, 0, 1))):
            place(c, "woods", woods)
            T.lit(c, lambda k: T.george(G(k, 0, 1)), 0xC4D4F2, 0xFFB765, 1, 7)
            g = G(c, 0, 1)
            T.glow(c, 420, 1320, 330, 0xFFA845, 0.56 + 0.06 * math.sin(self.now * 11))
            T.lantern(g, 420, 1330, 0.85)
            self.who(c, "dylan", 778, 1010, 1.42, T.hooded, 0xA9BCE6, 0xFFB266, -1, 0.55, wide=11, below=1300, seed=1.4, tilt=-0.03, gaze=(lerp(-0.95, 0, me), lerp(0.25, 0, me)), mood="flat", worry=0.9, turn=lerp(-0.45, 0, me))
            b = (self.now * 0.55) % 1
            T.glow(c, 660 - 90 * b, 1190 - 70 * b, 70 + 110 * b, 0xDCE8FA, 0.4 * (1 - b), 0.7)
        snow(c, self.now, 170, 8, keep=(560 + 200, 1000, 230, 280))

    def mum(self, c, u, t):
        """A blank page, a proud mum, and a light going out across the road."""
        end = t - (self.E["homework"] - self.S["homework"] + 0.2)
        with self.cam(c, 540, 900, lerp(1.0, 1.08, u)):
            place(c, "kitchen", kitchen, 2)
            a = 1 - ease(end, 0.05, 0.08)
            g = G(c, 0, 0)
            for x in (602, 676):
                g.shape(lines([(x - 15, 540), (x + 15, 540), (x + 15, 580), (x - 15, 580)]), mix(0x120C22, 0xFFD27A, a), 4)
                T.glow(c, x, 560, 80, 0xFFB75A, 0.6 * a)
            T.glow(c, 330, -40, 900, 0xFFC27A, 0.4)
            self.who(c, "mum", 262, 800, 0.98, T.top(0x7A4A6A, 0x54304A, "apron"), 0xFFE4C8, 0xFFC27A, -1, 0.4, seed=1, mood="smile", gaze=(0.8, 0.1), turn=0.7, worry=0.2, tilt=0.05)

            def book(g, L):
                with g.at(-6, 430, rot=-0.05 + 0.01 * math.sin(self.now * 3)):
                    g.shape(lines([(-190, -130), (190, -130), (190, 150), (-190, 150)]), 0x3E7A78, E, 0x2A5858, (-8, -8))
                    g.shape(lines([(-176, -116), (176, -116), (176, 136), (-176, 136)]), 0xF6F1E4, 4)
                    for k in range(5):
                        g.line([(-160, -36 + 36 * k), (160, -36 + 36 * k)], 3, 0xB4C8E0)
                    q = g.map([(0, -78)])[0]
                    words(g.c, "HOMEWORK", q[0], q[1], 42, 0x8E2438, -3)
                T.fist(g, -196, 450, L, 0.1, 0.8)
                with g.at(196, 440, sx=-1):
                    T.fist(g, 0, 0, L, 0.1, 0.8)
            look = ease(end, 0.12, 0.12)
            self.who(c, "dylan", 762, 830, 1.05, T.top(0x4A5A7A, 0x323E58), 0xFFE4C8, 0xFFC27A, -1, 0.35, seed=2, hands=book, mood="forced" if look < 0.5 else "flat", gaze=(lerp(-0.9, -0.5, look), lerp(0, -0.8, look)), turn=-0.5, worry=0.8)
        shade(c, 0x05030C, 0.35 * ease(end, 0.05, 0.08))

    # ---- the gardener
    def gardener(self, c, u, t):
        hurt = ease(t, (self.cuts[8][0] - self.cuts[7][0]) - 0.45, 0.2)
        with self.cam(c, 540, 900, lerp(1.0, 1.1, u)):
            place(c, "garden", garden, 5)

            def hands(g, L):
                y = lerp(560, 420, hurt)
                g.line(curve([(-160, 400), (-226, 540), (-150, 620), (-40, y + 20)], False), 74, L["skin"], E)
                T.fist(g, -10, y, L, -0.3, 1.0)
            self.who(c, "gardener", 540, 800, 1.14, T.top(0x4F7A4A, 0x35563A), 0xFFF0D0, 0xFFF3B0, 1, 0.3, seed=4.1, hands=hands, hat=T.straw_hat, mood="smile" if hurt < 0.4 else "wince", worry=lerp(0.1, 1, hurt), gaze=(lerp(-0.5, 0.1, hurt), 0.2),
                     open_=lerp(1, 0.55, hurt), tilt=lerp(-0.05, 0.09, hurt))
            g = G(c, 0, 1)
            for k in range(3):                                    # sweat
                q = (self.now * 0.9 + k * 0.33) % 1
                with g.at((446, 640, 424)[k], 770 + 130 * q, 1.1):
                    g.shape(curve([(0, -14), (9, 4), (0, 13), (-9, 4)]), 0xCFE8FF, 3)
        T.glow(c, 860, 150, 900, 0xFFF3B0, 0.35 + 0.05 * math.sin(self.now * 3))

    def rolls_on(self, c, u, t):
        """The mower carries on with nobody pushing it, and his hat comes down."""
        with self.cam(c, 540, 1000, 1.12):
            place(c, "garden", garden, 2.5)
            g = G(c, self.now, 1.5)
            x = lerp(250, 980, u)
            T.glow(c, x, 1330, 260, 0x1A3A1A, 0.0)
            c.drawOval(skia.Rect.MakeXYWH(x - 190, 1262, 400, 46), paint(0x2A5A2A, 0, 0.5))
            mower(g, x, 1290, 1.15, self.now)
            for k in range(12):                                   # cut grass
                q = (self.now * 2.2 + k / 12) % 1
                g.line([(x - 150 - 170 * q, 1270 - 190 * q + 240 * q * q + 20 * (k % 3)), (x - 166 - 170 * q, 1262 - 190 * q + 240 * q * q + 20 * (k % 3))], 6, 0x4F9A3A)
            f = min(1, t / 0.55)
            bounce = 60 * abs(math.sin(PI * min(1, max(0, t - 0.55) / 0.3))) if t > 0.55 else 0
            hy = lerp(480, 1240, f * f) - bounce
            c.drawOval(skia.Rect.MakeXYWH(230, 1282, 250, 34), paint(0x2A5A2A, 0, 0.5 * f))
            with g.at(355, hy + 60, 0.95, rot=(1 - f) * 2.6 + 0.12):
                T.straw_hat(g)
        T.glow(c, 860, 150, 900, 0xFFF3B0, 0.3)
        shade(c, 0x05030C, 0.35 * ease(u, 0.75, 0.25))

    def looking_down(self, c, u, t):
        """What he can see: faces round a blazing sun."""
        with self.cam(c, 540, 860, lerp(1.0, 1.05, u), 3, lerp(-3, 3, u)):
            down(c, 0x57AEEA, 0xCFEFFF)
            T.glow(c, 540, 800, 1100, 0xFFF3B0, 1.0)
            c.save()
            c.translate(540, 800)
            c.rotate(self.now * 14)
            p = skia.Path()
            for k in range(12):
                a = k * PI / 6
                p.addPoly([skia.Point(0, 0), skia.Point(1500 * math.cos(a), 1500 * math.sin(a)), skia.Point(1500 * math.cos(a + 0.2), 1500 * math.sin(a + 0.2))], True)
            c.drawPath(p, paint(0xFFFBE0, 0, 0.35))
            c.restore()
            c.drawCircle(540, 800, 120, paint(0xFFFDF0))
            away = ease(self.since("sun", "sun"), 0.1, 0.15)
            for k, (n, x, y, rot, wear, m) in enumerate((("tom", 215, 350, 2.42, T.top(0x7A4A5A, 0x54303E), "sad"), ("dylan", 865, 350, -2.42, T.hooded_down, "flat"), ("ana", 205, 1110, 0.75, T.top(0x9A5A3A, 0x6A3A28), "part"), ("raj", 880, 1110, -0.75, T.top(0x8A3A3A, 0x5A2428), "sad"))):
                d = n == "dylan"
                self.who(c, n, x, y, 0.98, wear, 0x9A86A8, 0xFFF0B0, 1 if x < 540 else -1, 0.0, seed=k, rot=rot, mood=m, worry=1.0, gaze=((0.9 * away, -0.3) if d else (0.0, -0.4)), turn=0.5 * away if d else 0)
            T.glow(c, 540, 800, 620, 0xFFF3B0, 0.42)

    def stew(self, c, u, t):
        end = t - (self.E["nan"] - self.S["nan"] + 0.2)
        gone = ease(end, 0.1, 0.12)
        with self.cam(c, 540, 900, lerp(1.0, 1.08, u)):
            place(c, "nan_room", nan_room, 3)
            self.who(c, "nan", 280, 780, 1.0, T.top(0x6A7AA8, 0x46527A), 0xFFEBD0, 0xFFD9A0, -1, 0.35, seed=1, mood="smile", gaze=(0.8, 0.15), turn=0.7, worry=0.3, tilt=0.04)

            def fork(g, L):
                up = 30 * math.sin(self.now * 3) * (1 - gone)
                g.line(curve([(150, 380), (226, 520), (160, 640), (70, 500 + up)], False), 70, L["skin"], E)
                with g.at(66, 470 + up, rot=-0.5):
                    g.line([(0, 60), (0, -120)], 11, 0xC8CCD8, 4)
                    for k in (-18, 0, 18):
                        g.line([(k, -118), (k, -170)], 6, 0xC8CCD8, 3)
                    g.line([(-20, -118), (20, -118)], 8, 0xC8CCD8, 3)
                    g.shape(curve([(-30, -170), (0, -196), (34, -172), (26, -140), (8, -104), (-4, -136), (-26, -138)]), 0x7A9A3A, 5, 0x52702A, (-6, -6))
                T.fist(g, 64, 500 + up, L, 0.2, 0.86)
            self.who(c, "dylan", 790, 800, 1.06, T.top(0xB0553F, 0x7A382C), 0xFFEBD0, 0xFFD9A0, -1, 0.35, seed=3, hands=fork, mood="forced" if gone < 0.5 else "sad", gaze=(lerp(-0.8, 0, gone), lerp(0.1, -0.1, gone)), turn=-0.4 * (1 - gone), worry=1.0)
            g = G(c, self.now, 1.5)
            g.shape(lines([(-200, 1330), (1300, 1330), (1300, 2300), (-200, 2300)]), 0xD8C8B8, 7, 0xB09A8C, (0, -900))
            for x in range(-160, 1300, 120):
                c.drawRect(skia.Rect.MakeXYWH(x, 1336, 56, 900), paint(0xA8394A, 0, 0.28))
            g.shape(oval(400, 1318, 262, 62), 0xF1F1F6, 7, 0xB4B6CC, (0, -12))
            g.shape(curve([(190, 1306), (250, 1240), (340, 1216), (420, 1196), (500, 1226), (570, 1254), (612, 1306), (400, 1346)]), 0x7A9A3A, 7, 0x52702A, (-16, -20))
            for k, (x, y) in enumerate(((300, 1270), (430, 1240), (520, 1284), (380, 1300))):
                r = 26 * ((self.now * 1.1 + k * 0.27) % 1)
                g.shape(oval(x, y, r + 2, r * 0.8 + 2), 0x9ABA4A, 4)
            g.shape(curve([(462, 1206), (520, 1150), (536, 1160), (490, 1222)]), 0xE8D8C8, 5)    # is that a bone?
            g.shape(oval(536, 1148, 17, 14), 0xE8D8C8, 5)
            for k in range(3):
                q = (self.now * 0.45 + k / 3) % 1
                T.glow(c, 330 + 90 * k + 24 * math.sin(q * 6 + k), 1200 - 330 * q, 80, 0xC8E08A, 0.30 * (1 - q))
        shade(c, 0x05030C, 0.38 * gone)

    # ---- the problem
    def room(self, c, u, t):
        """From his face to the suit on the door."""
        q = ease(self.since("secret", "tomorrow"), -0.35, 0.8)
        with self.cam(c, lerp(660, 300, q), lerp(900, 760, q), lerp(1.12, 1.55, q)):
            place(c, "bedroom", bedroom)
            T.lit(c, lambda k: hanging_suit(k, 0.02 * math.sin(self.now * 1.6)), 0xA8B4E0, 0x7FA2FF, 1, 6)
            self.who(c, "dylan", 800, 880, 1.15, T.top(0x55607A, 0x384058), 0x9FB0E4, 0xA8C4FF, 1, 0.6, seed=2.4, mood="sad", gaze=(lerp(0.1, -0.95, ease(q, 0, 0.4)), lerp(0.7, 0, ease(q, 0, 0.4))), worry=1.0, open_=0.9, turn=-0.5 * q, tilt=lerp(0.07, 0, q))
            r = np.random.default_rng(4)
            for _ in range(26):                                   # dust in the moonlight
                x, y = r.uniform(100, 1000), r.uniform(300, 1500)
                c.drawCircle(x + 20 * math.sin(self.now * 0.6 + y), (y - 16 * self.now) % 1500 + 100, r.uniform(1.5, 3.5), paint(0xCFE0FF, 0, 0.4))

    def crowd(self, c, y, s, col, seed, step, hands=False):
        c.save()
        c.translate(0, 5 * math.sin(self.now * 1.9 + seed))
        T.crowd(c, y, s, col, seed, step)
        c.restore()

    def stage(self, c, u, t):
        """An empty microphone, and everyone waiting."""
        with self.cam(c, 540, lerp(860, 920, ease(u, 0, 1)), lerp(1.0, 1.13, ease(u, 0, 1))):
            place(c, "hall_banner", hall_banner, 1.2)
            g = G(c, self.now, 1)
            g.shape(np.array([(120, 1170), (960, 1170), (1100, 1330), (-20, 1330)], float), 0x5A3450, 6, 0x3A2038, (0, -20))
            g.shape(lines([(-20, 1330), (1100, 1330), (1100, 1440), (-20, 1440)]), 0x2E1A34, 6)
            T.beam(c, 540, -200, 340, 740, 1300, 0xFFE3B0, 0.75)
            T.glow(c, 540, 1240, 260, 0xFFE3B0, 0.7, 0.24)
            g.line([(540, 1240), (540, 880)], 11, 0x2A2C3A, 4)
            g.shape(oval(540, 1246, 58, 15), 0x2A2C3A, 5)
            with g.at(540, 862, rot=0.25):
                g.shape(curve([(-12, 10), (12, 10), (15, 64), (-11, 64)]), 0x343748, 5)
                g.shape(oval(0, -6, 27, 31), 0x8B90A6, 5, 0x55596E, (-7, -7))
            self.crowd(c, 1420, 0.92, 0x140C26, 4, 122)
            self.crowd(c, 1610, 1.35, 0x080512, 9, 190)
        for k in range(3):
            a = (self.now * 0.7 + k * 0.4)
            T.glow(c, 540 + 480 * math.sin(a + k * 2), 500 + 90 * math.cos(a * 1.3), 150, (0xFF5F9E, 0x6F8BFF, 0xFFC46B)[k], 0.2)

    def ellie(self, c, u, t):
        with self.cam(c, 540, 900, lerp(1.0, 1.08, u)):
            place(c, "hall", T.prom_hall, 8, 40, 0, 1.1)
            w = ease(t, 0.35, 0.25)

            def wave(g, L):
                a = 0.28 * math.sin(self.now * 11)
                hx, hy = 236 + 24 * a, lerp(520, 150, w)
                g.line(curve([(150, 380), (222, 480), (236, 330 if w > 0.5 else 520), (hx, hy + 60)], False), 56, L["skin"], E)
                with g.at(hx, hy, 0.86, rot=a):
                    for k, (fx, ln) in enumerate(((-28, 56), (-9, 68), (10, 66), (28, 52))):
                        g.line([(fx, -10), (fx * 1.35, -10 - ln)], 19, L["skin"], 5)
                    g.line([(-26, 24), (-58, -8)], 19, L["skin"], 5)
                    g.shape(curve([(-38, -22), (0, -32), (38, -22), (34, 34), (0, 50), (-34, 34)]), L["skin"], 5, L["skin2"], (-6, -4))
                    g.shape(lines([(-34, -24), (34, -24), (30, 0), (-30, 0)]), L["skin"], 0)
            self.who(c, "ellie", 500, 830, 1.24, T.gown(0x4F8F86, 0x2E5F60), 0xF4DCE8, 0xFF8FB8, -1, 0.5, wide=11, seed=1, hands=wave, mood="smile", gaze=(0.0, 0.0), worry=0.3, blush=0.9, tilt=0.05)

    def sue(self, c, u, t):
        """She turns round, and time slows down a bit."""
        q = ease(t, 0.25, 0.5)
        with self.cam(c, 540, 880, lerp(1.0, 1.12, ease(u, 0, 1))):
            place(c, "town_blur2", town, 12, 0, 60, 1.5)
            r = np.random.default_rng(6)
            for k in range(22):
                T.glow(c, r.uniform(0, W), (r.uniform(200, 1500) - 26 * self.now) % 1500, r.uniform(20, 60), 0xFFC46B, 0.35 + 0.2 * math.sin(self.now * 2 + k))
            self.who(c, "sue", 550, 830, 1.26, T.gown(0x8C2338, 0x561428, (0x35405E, 0x232B44)), 0xFFE6D0, 0xFFC070, 1, 0.5, wide=11, seed=2, mood="smile" if q > 0.6 else "flat", gaze=(lerp(0.9, 0, q), lerp(0.2, 0, q)), worry=lerp(0.5, 0.25, q), turn=lerp(0.9, 0.05, q), tilt=lerp(0.08, -0.05, q), blush=0.7 * q)
        T.glow(c, 900, 500, 700, 0xFFC46B, 0.22)

    def photo(self, c, u, t):
        """The three of them. His thumb stops on Sue."""
        with self.cam(c, lerp(520, 640, ease(u, 0, 1)), lerp(860, 800, ease(u, 0, 1)), lerp(1.0, 1.26, ease(u, 0, 1)), 3):
            place(c, "bedroom_blur", bedroom, 14, 0, 0, 1.2)
            c.save()
            c.translate(540, 830)
            c.rotate(-4 + 0.8 * math.sin(self.now * 1.2))
            c.drawRoundRect(skia.Rect.MakeXYWH(-398, -450, 796, 940), 10, 10, paint(0x05060F, 0, 0.5))
            c.drawRoundRect(skia.Rect.MakeXYWH(-390, -460, 780, 930), 10, 10, paint(0xE4DED2))
            c.drawImageRect(cached("snap", snap), skia.Rect.MakeXYWH(200, 460, 1080, 1060), skia.Rect.MakeXYWH(-352, -424, 704, 691), skia.SamplingOptions(skia.FilterMode.kLinear))
            words(c, "best friends", -10, 350, 76, 0x3A3F5C, -2, "txt")
            d = ease(t, 0.5, 0.5)                                 # everyone but her fades
            c.drawRect(skia.Rect.MakeXYWH(-352, -424, 704, 691), skia.Paint(Shader=skia.GradientShader.MakeRadial((225, -80), 480, [V.rgb(0x070A1C, 0), V.rgb(0x070A1C, 0.15 * d), V.rgb(0x070A1C, 0.72 * d)], [0, 0.45, 1])))
            c.restore()

            def thumb(k):
                g = G(k, self.now, 1)
                L = T.LOOKS["dylan"]
                x, y = lerp(560, 800, ease(t, 0.3, 0.6)), lerp(1330, 1240, ease(t, 0.3, 0.6))
                g.line(curve([(1200, 1900), (1090, 1640), (x + 110, y + 190)], False), 190, L["skin"], 7)
                g.line(curve([(x + 130, y + 230), (x + 60, y + 110), (x, y)], False), 88, L["skin"], 7)
                g.line(curve([(x + 160, y + 250), (x + 66, y + 118), (x + 10, y + 16)], False), 76, L["skin"], 0)
                with g.at(x - 3, y - 4, rot=-0.5):
                    g.shape(curve([(-24, 10), (-20, -28), (0, -38), (20, -28), (24, 10), (0, 18)]), 0xFAD9C4, 5)
            T.lit(c, thumb, 0xA8B4E0, 0xA8C4FF, 1, 8)

    # ---- the prom
    def spotlit(self, c, back=True):
        place(c, "hall6", T.prom_hall, 6)
        T.beam(c, 540, -140, 130, 950, 1700, 0xFFE3B0, 0.50)

    def dylan_mic(self, c, **face):
        self.who(c, "dylan", 540, 740, 1.16, T.suit, 0xFFF0DC, 0xFFD48A, -1, 0.7, wide=10, below=1200, seed=1.9, hands=T.microphone, **face)
        q = (self.now * 0.45) % 1
        g = G(c, 0, 1)
        with g.at(438, 700 + 150 * q * q, 1.16):
            g.shape(curve([(0, -20), (9, 2), (0, 14), (-9, 2)]), 0xCFE8FF, 3)

    def choice(self, c, u, t):
        """The other picture sam saw: Ellie on one side, Sue on the other."""
        a = ease(t, 0.55, 0.12)
        with self.cam(c, 540, 900, lerp(1.0, 1.06, u)):
            self.spotlit(c)
            self.who(c, "ellie", 212, 870, 0.86, T.gown(0x4F8F86, 0x2E5F60), 0xC9B4DC, 0xFF8FB8, -1, 0.75, 1.2, 8, seed=1, tilt=0.07, gaze=(0.8, -0.1), mood="smile", worry=0.35, turn=0.8, blush=0.8)
            self.who(c, "sue", 872, 880, 0.86, T.gown(0x8C2338, 0x561428, (0x2C2B40, 0x1B1A2C)), 0xB9B4E4, 0x7FA2FF, 1, 0.75, 1.2, 8, seed=2, tilt=-0.05, gaze=(-0.55, 0.7), mood="sad", worry=1.0, open_=0.85, turn=-0.7)
            self.dylan_mic(c, gaze=(lerp(-0.95, 0.95, a), 0.12), mood="flat", worry=1.0, turn=lerp(-0.3, 0.3, a), tilt=lerp(-0.02, 0.02, a))
            self.crowd(c, 1800, 1.5, 0x05040E, 9, 210)

    def who_dies(self, c, u, t):
        """A light slides over the people he knows. Nobody else has any idea."""
        lx = lerp(60, 1010, ease(u, 0.02, 0.86))
        with self.cam(c, 540, 880, lerp(1.04, 1.1, u)):
            place(c, "hall10", T.prom_hall, 10, 0, -60, 1.15)
            shade(c, 0x080414, 0.55)
            for k, (n, x, y, s, wear, m) in enumerate((("raj", 360, 720, 0.8, T.top(0x8A3A3A, 0x5A2428), "smile"), ("ana", 730, 730, 0.8, T.top(0x9A5A3A, 0x6A3A28), "smile"),
                                                          ("mum", 180, 860, 1.06, T.top(0x7A4A6A, 0x54304A), "smile"), ("nan", 545, 900, 1.06, T.top(0x6A7AA8, 0x46527A), "smile"), ("tom", 905, 850, 1.06, T.top(0x4A6A5A, 0x30483C), "smile"))):
                a = max(0.0, 1 - abs(x - lx) / 280) ** 0.8
                self.who(c, n, x, y, s, wear, mix(0x6A5E9A, 0xFFF0DC, a), mix(0x6A4A9A, 0xFFD48A, a), -1, 0.6, 2.5 if k < 2 else 0, seed=k, mood=m, gaze=(0, -0.25), worry=0.3)
            T.beam(c, lx - 60, -200, lx - 230, lx + 190, 1500, 0xFFE3B0, 0.55)
            self.crowd(c, 1760, 1.5, 0x05040E, 6, 210)

    def hopeful(self, c, u, t):
        """Ellie's smile starts to go."""
        br = ease(self.since("heart", "heart"), -0.15, 0.3)
        with self.cam(c, 540, 860, lerp(1.0, 1.12, ease(u, 0, 1))):
            place(c, "hall", T.prom_hall, 8, 40, 0, 1.1)

            def draw_tear(g, L):
                if br > 0.3:
                    q = min(1, (br - 0.3) / 0.7)
                    with g.at(-52, 34 + 54 * q, 0.95):
                        g.shape(curve([(0, -16), (9, 4), (0, 13), (-9, 4)]), 0xCFE8FF, 3)
            self.who(c, "ellie", 540, 830, 1.42, T.gown(0x4F8F86, 0x2E5F60), mix(0xF4DCE8, 0xA8A0D8, br), mix(0xFF8FB8, 0x7F8BE0, br), -1, 0.6, wide=12, seed=2.2, hands=draw_tear, mood="smile" if br < 0.35 else "sad", gaze=(0, lerp(-0.1, 0.25, br)), worry=lerp(0.5, 1.15, br), blush=0.8, tilt=lerp(-0.04, 0.05, br))
        shade(c, 0x0A0820, 0.25 * br)

    def decide(self, c, u, t):
        """Left, right, then straight at us. He breathes in, and it stops."""
        a, b, d = ease(t, 0.30, 0.12), ease(t, 1.20, 0.12), ease(t, 2.10, 0.14)
        left, right = a * (1 - b), b * (1 - d)
        gone = self.now >= self.black
        with self.cam(c, 540, lerp(880, 790, ease(u, 0, 1)), lerp(1.12, 1.62, ease(t, 0, 3.0)), 3):
            self.spotlit(c)
            T.glow(c, 60, 800, 620, 0xFF5F8E, 0.75 * max(left, 0.35 * d))
            T.glow(c, 1020, 800, 620, 0x5F86FF, 0.75 * max(right, 0.35 * d))
            self.dylan_mic(c, gaze=(-0.95 * left + 0.95 * right, 0.05), mood="part" if t > 2.75 else "flat", worry=1.05, turn=-0.3 * left + 0.3 * right)
        for txt, x, on, col in (("LIE", 205, a, 0xFF8FB8), ("TRUTH", 850, b, 0x9FC0FF)):
            if on > 0.02:
                c.save()
                c.translate(x, 1330)
                s = 0.7 + 0.3 * V.pop(on, 0, 1)
                c.scale(s, s)
                f = V.font("cap", 104)
                wd = f.measureText(txt)
                c.drawString(txt, -wd / 2, 38, f, V.pen(self.INK, 20))
                c.drawString(txt, -wd / 2, 38, f, paint(col))
                c.restore()
        if gone:
            shade(c, 0x000000, 1.0)

    # ------------------------------------------------------------------ sound
    def sounds(self, m):
        SR = K.SR

        def ring(t, g=0.3, hz=196.0, secs=4.0):                   # a church bell
            u = np.arange(int(secs * SR)) / SR
            s = sum(a * np.sin(2 * PI * hz * r * u + k) * np.exp(-u * d) for k, (r, a, d) in enumerate(((0.5, 0.5, 0.7), (1, 0.8, 0.9), (1.19, 0.6, 1.2), (1.5, 0.4, 1.5), (2, 0.6, 1.7), (2.74, 0.3, 2.6), (3.76, 0.2, 4), (5.2, 0.12, 7))))
            m.add(t, s / 2.4 * np.minimum(1, u / 0.002) * np.minimum(1, (secs - u) / 0.3), g)

        def dies(t):                                              # a window goes out: a soft hit and a far bell
            m.thud(t, 0.5, 52)
            m.add(t, m.noise(0.25, 200, 900), 0.10)
            ring(m.film.when(t) + 0.06, 0.15, 147.0, 3.0)

        def pno(t, semi, g, secs=2.6):
            m.add(t, m.tone(220 * 2 ** (semi / 12), secs, 2.0, (1, 0.45, 0.2, 0.1, 0.05)), g, m.music)
        ring(0.0, 0.34)
        m.sfx(0.05, "cloth_1", 0.12)
        dies(self.at("town", "dies"))
        # a slow piano over low strings, in A minor; it gets busier at the prom and stops for the question
        stop, bar, t, k = self.E["heart"] + 0.25, 2.4, 0.5, 0
        chords = ((-12, 0, 3, 7), (-16, -4, 0, 3), (-9, -5, 0, 3), (-14, -2, 2, 5))
        while t < stop:
            ch = chords[k % 4]
            n = min(bar + 0.9, stop + 0.5 - t)
            u = np.arange(int(n * SR)) / SR
            pad = sum(np.sin(2 * PI * 110 * 2 ** (x / 12) * e * u + q) + 0.35 * np.sin(4 * PI * 110 * 2 ** (x / 12) * e * u) for q, x in enumerate(ch) for e in (0.997, 1.003))
            m.add(t, pad * np.minimum(1, u / 0.8) * np.minimum(1, (n - u) / 0.5), 0.017, m.music)
            pno(t, ch[0], 0.10)
            late = t > self.S["secret"]
            for q, x in enumerate((ch[1], ch[3], ch[2] + 12, ch[3]) if not late else (ch[1], ch[2], ch[3], ch[1] + 12, ch[3], ch[2] + 12, ch[3], ch[2])):
                b = t + q * bar / (8 if late else 4)
                if q and b < stop:
                    pno(b, x, 0.05, 1.8)
            if late:
                for q in range(2):
                    m.add(t + q * bar / 2, m.tone(55, 0.5, 9, (1, 0.3)), 0.20, m.music)
            t, k = t + bar, k + 1
        S, E = self.S, self.E
        m.whoosh(S["only"] - 0.12, 0.10)
        m.thud(self.at("only", "only"), 0.3, 60)
        m.sfx(S["george"] - 0.3, "amb_night", 0.10)
        for q in range(7):
            m.sfx(S["george"] - 0.2 + 0.42 * q, "step_grass_%d" % (q % 5), 0.12)
        m.thud(self.at("george", "found") + 0.15, 0.35, 58)
        wind = m.noise(E["me"] - S["george"] + 1.2, 250, 900)
        m.add(S["george"] - 0.3, wind, 0.06)
        m.thud(self.at("me", "me"), 0.4, 55)
        dies(E["homework"] + 0.05)
        m.sfx(S["garden"] - 0.4, "bird_1", 0.12)
        m.sfx(S["garden"] + 0.6, "bird_2", 0.10)
        a, b = self.cuts[8][0], self.cuts[9][0]                   # the mower
        u = np.arange(int((b - a + 0.1) * SR)) / SR
        eng = np.tanh(3 * np.sin(2 * PI * 62 * u + 2 * np.sin(2 * PI * 31 * u))) + 0.4 * m.rng.normal(0, 1, len(u))
        m.add(a, eng * np.minimum(1, u / 0.05) * np.minimum(1, (u[-1] - u) / 0.1), 0.045)
        m.heart(a - 0.5, 0.45)
        m.sfx(a + 0.55, "hit_soft_light_1", 0.25)
        dies(b - 0.45)
        for q in range(4):
            m.add(S["nan"] + 0.3 + 0.5 * q, m.tone(170 + 30 * (q % 3), 0.12, 24, (1, 0.2), 1.5), 0.10)
        m.sfx(S["nan"] + 0.1, "plate_1", 0.14)
        dies(E["nan"] + 0.05)
        m.whoosh(self.at("secret", "tomorrow") - 0.35, 0.10)
        for i in ("stand", "lie"):
            m.sfx(S[i] - 0.2, "amb_school_hall", 0.10)
        m.sfx(S["sue"] - 0.1, "cloth_2", 0.10)
        m.add(S["sue"] + 0.3, m.tone(1318.5, 1.4, 3, (1, 0, 0.2)), 0.04)
        m.riser("lie", self.cuts[17][1], 0.07)
        for q in range(5):                                        # his heart, and nothing else
            m.heart(E["heart"] + 0.35 + 0.72 * q, 0.34 + 0.04 * q)
        m.thud(self.cuts[-1][0] + 0.32, 0.3, 80)
        m.thud(self.cuts[-1][0] + 1.22, 0.3, 80)
        m.add(self.black - 0.55, m.noise(0.55, 900, 3500), 0.09)  # he breathes in
        ring(self.black, 0.40, 196.0, self.dur - self.black + 0.1)


def nan_room(c):
    down(c, 0x7A6A58, 0x4A3A3A)
    g = G(c, 0, 1)
    for x in range(-180, 1300, 110):                              # flowery wallpaper
        for y in range(-150, 1300, 130):
            q = x + (55 if (y // 130) % 2 else 0)
            for k in range(5):
                c.drawCircle(q + 11 * math.cos(k * 1.257), y + 11 * math.sin(k * 1.257), 8, paint(0xA88A7A, 0, 0.6))
            c.drawCircle(q, y, 6, paint(0xE0C08A, 0, 0.7))
    for x, y, w, h, col in ((110, 330, 190, 230, 0x5A7A9A), (590, 260, 230, 180, 0x7A9A6A), (930, 340, 170, 220, 0x9A6A7A)):
        g.shape(lines([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]), 0xD8A850, 7)
        g.shape(lines([(x - w / 2 + 20, y - h / 2 + 20), (x + w / 2 - 20, y - h / 2 + 20), (x + w / 2 - 20, y + h / 2 - 20), (x - w / 2 + 20, y + h / 2 - 20)]), col, 5)
        g.shape(oval(x, y - 6, 26, 32), 0xF2CDB8, 5)
        g.shape(curve([(x - 50, y + h / 2 - 20), (x - 30, y + 36), (x + 30, y + 36), (x + 50, y + h / 2 - 20)]), 0x3A3F5C, 5)
    T.glow(c, 540, 60, 900, 0xFFD9A0, 0.5)


def snap(c):
    """What is in the photo: Ellie, Dylan and Sue in the sunshine. The part from 260 to 1320 down is used."""
    down(c, 0x7FC4E8, 0xE8F4D8, 0, 1100)
    g = G(c, 0, 1)
    g.shape(curve([(-300, 860), (100, 780), (420, 830), (800, 770), (1400, 840), (1400, 2200), (-300, 2200)]), 0x7FBE5A, 0)
    for x in (60, 1000):
        g.line([(x, 900), (x, 640)], 34, 0x7A5238)
        g.shape(oval(x, 560, 170, 150), 0x4F9A4A, 6, 0x357A3A, (-20, -20))
    T.person(g, "ellie", 230, 740, 0.92, T.top(0xE0A84A, 0xB07E2E), tilt=0.08, mood="smile", gaze=(0, 0), worry=0.2, blush=0.5)
    T.person(g, "sue", 850, 740, 0.92, T.top(0x8C2338, 0x561428), tilt=-0.10, mood="smile", gaze=(-0.6, 0), worry=0.2, turn=-0.4, blush=0.5)
    T.person(g, "dylan", 540, 690, 1.0, T.hooded_down, tilt=0.06, mood="smile", gaze=(0.95, 0.1), worry=0.3, turn=0.4)


if __name__ == "__main__":
    Film.main()
