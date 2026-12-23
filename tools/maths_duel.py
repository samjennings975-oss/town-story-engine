"""The Maths Duel That Got Nasty: Tartaglia, Cardano, Ferrari and the cubic equation. A widescreen, 60 fps, 10 minute video.

How to run it: see tools/short_kit.py (--voice, --sheet, --stills, out.mp4, --thumbnail). Words: duel_script.py, approved by sam.
People, places and things: duel_draw.py. The widescreen page: wide_maths.py.

The history was checked against the pages listed under the script (claude.ai/artifact/HFob1dEte3iW3YKz1BAsUX), mainly
  mathshistory.st-andrews.ac.uk     the biographies of Ferro, Tartaglia, Cardan, Ferrari and Bombelli, and "Tartaglia versus Cardan"
  old.maa.org/node/116639, maa.org/book/export/html/116630      the first contest, and the poem
  arxiv.org/pdf/1308.2181           Tony Rothman: the thirty banquets, the insults, what nobody really knows
The jokes on screen are made up. Nobody knows how Tartaglia found the method; the cubes only show why it works.

The maths is worked out here, not typed in. A cube of side u with a cube of side v cut from its corner leaves a cube of side x = u - v and three
slabs u by v by x, so x^3 + 3uv x = u^3 - v^3. For x^3 + 6x = 20 that needs uv = 2 and u^3 - v^3 = 20, which gives u = 1 + sqrt 3, v = sqrt 3 - 1.
"""
import math
import os
import sys
from decimal import Decimal, getcontext

import numpy as np
import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wide_maths as WM  # noqa: E402  (first: it sets the page size)
import duel_draw as D  # noqa: E402
from archimedes_pi import box, label, path  # noqa: E402
from duel_draw import CREAM, GOLD, INK, LILAC, MINT, NIGHT, PAPER, PI, RED, STONE, WOOD, YEL, glow, man, rays, rect  # noqa: E402
from duel_script import SCRIPT  # noqa: E402
from newton_leibniz import cross, hand, stamp  # noqa: E402
from newton_leibniz import bubble as _bubble  # noqa: E402
from pendulum_video import arrow, ease, fill, font, lerp, mix, pen, pop, text  # noqa: E402

MID, W, H = 960, 1920, 1080
SOUND = {"Tartaglia": "Tartahlia", "Tartaglia's": "Tartahlia's", "Niccolò": "Neekohlo", "Girolamo": "Jeerohlamo", "Cardano": "Cardahno", "Cardano's": "Cardahno's",
         "Scipione": "Shipyohnay", "Marquis": "Markwiss", "Lodovico": "Ludoveeco", "Bombelli": "Bom Belli", "Descartes": "Daycart"}
U = ((108 ** 0.5 + 10) ** (1 / 3))
VV = ((108 ** 0.5 - 10) ** (1 / 3))
assert abs(U - VV - 2) < 1e-12 and abs((2 + 1j) ** 3 - (2 + 11j)) < 1e-9 and 4 ** 3 == 15 * 4 + 4


def say(s):
    out = []
    for w in s.split():
        b = w.rstrip(",.?!")
        out.append(SOUND.get(b, b) + w[len(b):])
    return " ".join(out)


def root21():
    """The answer to x^3 + 6x = 21, to 60 places."""
    getcontext().prec = 64
    x = Decimal("2.05")
    for _ in range(9):
        x -= (x ** 3 + 6 * x - 21) / (3 * x * x + 6)
    return str(x)[:60]


R21 = root21()


# ------------------------------------------------------------------ writing maths, with roots
def width(items, size):
    w = 0.0
    for s, q in items:
        if s in ("√", "∛"):
            w += width(q, size) + size * 0.72
        else:
            i = 0
            while i < len(s):
                ch, sz = s[i], size
                if ch == "^":
                    i, ch, sz = i + 1, s[i + 1], size * 0.62
                w += font("it" if ch.isalpha() else "rm", sz).measureText(ch) + (size * 0.36 if ch in "=+−×" else 0)
                i += 1
    return w


def deep(items):
    return max([1 + deep(q) if s in ("√", "∛") else 0 for s, q in items] + [0])


def eq(c, items, x, y, size, a=1.0, k=1.0, align=0.5, edge=True):
    """items: (writing, colour) or ("√" or "∛", [items]). ^ raises the next letter."""
    if a <= 0.01 or k <= 0.01:
        return
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    for front in ((False, True) if edge else (True,)):
        _row(c, items, -width(items, size) * align, 0, size, a, front, CREAM)
    c.restore()


def _row(c, items, x, y, size, a, front, col):
    def paint(q):
        return fill(q, a) if front else pen(INK, size * 0.16, a)
    for s, q in items:
        if s in ("√", "∛"):
            d, w = deep(q), width(q, size)
            top, x0 = y - size * (0.56 + 0.15 * d), x + size * 0.46
            p = skia.Path()
            for i, pt in enumerate(((x + size * 0.02, y + size * 0.05), (x + size * 0.14, y - size * 0.04), (x + size * 0.28, y + size * 0.36), (x0, top), (x0 + w + size * 0.16, top))):
                p.lineTo(*pt) if i else p.moveTo(*pt)
            c.drawPath(p, pen(q[0][1] if front and isinstance(q[0][1], int) else CREAM if front else INK, size * (0.06 if front else 0.2), a))
            if s == "∛":
                c.drawString("3", x - size * 0.02, y - size * 0.18, font("rm", size * 0.42), fill(CREAM, a) if front else pen(INK, size * 0.12, a))
            _row(c, q, x0 + size * 0.06, y, size, a, front, col)
            x += w + size * 0.72
        else:
            i = 0
            while i < len(s):
                ch, sz, up = s[i], size, 0
                if ch == "^":
                    i, ch, sz, up = i + 1, s[i + 1], size * 0.62, size * 0.4
                f = font("it" if ch.isalpha() else "rm", sz)
                g = size * 0.18 if ch in "=+−×" else 0
                c.drawString(ch, x + g, y + size * 0.27 - up, f, paint(q))
                x += f.measureText(ch) + 2 * g
                i += 1


PUZ = [("x^3", MINT), (" + ", CREAM), ("6x", LILAC), (" = ", CREAM), ("20", YEL)]
ANSWER = [("x = ", CREAM), ("∛", [("√", [("108", YEL)]), ("+10", YEL)]), (" − ", CREAM), ("∛", [("√", [("108", RED)]), ("−10", RED)])]
INNER = lambda col: ("√", [("(q÷2)^2+(p÷3)^3", col)])
FULL = [("x = ", CREAM), ("∛", [INNER(YEL), ("+q÷2", YEL)]), (" − ", CREAM), ("∛", [INNER(RED), ("−q÷2", RED)])]


def bubble(c, x, y, w, h, s, k, size=80, tail=1):
    """A speech bubble that is always wide enough for its words."""
    _bubble(c, x, y, max(w, max(font("cap", size).measureText(q) for q in s.split("\n")) + 90), h, s, k, size, tail)


def fit(items, w):
    """The biggest size at which this maths is no wider than w."""
    return 100 * w / width(items, 100)


def confetti(c, t, a=1.0):
    for i in range(90):
        x = (i * 397) % 1960 - 20 + 30 * math.sin(t * 2 + i)
        y = (i * 211 + t * (260 + i % 7 * 40)) % 1150 - 40
        c.save()
        c.translate(x, y)
        c.rotate(t * 200 + i * 40)
        c.drawRect(rect(-11, -7, 22, 14), fill((YEL, RED, MINT, LILAC)[i % 4], a))
        c.restore()


def shade(c, a, col=INK):
    c.drawRect(rect(-200, -200, 2400, 1500), fill(col, a))


def tag(c, s, x, y, k, size=60, col=YEL, bg=NIGHT):
    """A caption strip for a place or a date."""
    if k < 0.01:
        return
    f = font("cap", size)
    w = f.measureText(s) + 70
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    box(c, -w / 2, -size * 0.8, w, size * 1.6, bg, 16)
    text(c, s, 0, 0, size, col, 1, "cap")
    c.restore()


def star(c, x, y, r, col):
    c.drawPath(path([(x + (r if i % 2 == 0 else r * 0.42) * math.sin(i * PI / 5), y - (r if i % 2 == 0 else r * 0.42) * math.cos(i * PI / 5)) for i in range(10)]), fill(col))


def crowd(c, y, s, t, x0, x1, n, seed=0, mood="ok", cheer=0.0, show=1.0):
    for i in range(n):
        k = min(1, max(0, show * n - i))
        if k <= 0:
            continue
        x = lerp(x0, x1, (i + 0.5) / n)
        who = "abcde"[(i * 3 + seed) % 5]
        hop = 26 * cheer * abs(math.sin(t * 7 + i * 1.3))
        up = 10 + 145 * cheer
        man(c, x, y + 420 * s * (1 - ease(k, 0, 1)) - hop, s, who, up, up, 0.5 * math.sin(t + i), mood, t + i, talk=(i % 3 == 0))


# ------------------------------------------------------------------ the video
class Film(WM.WideMaths):
    SCRIPT = SCRIPT
    MUSIC = None
    SAY = {i: say(s) for i, s, _ in SCRIPT if say(s) != s}
    NUMBERS = {("fifteen", "thirtynine"): "1539", ("fifteen", "fifteen"): "1515", ("fifteen", "twentysix"): "1526", ("fifteen", "twelve"): "1512",
               ("fifteen", "thirtyfive"): "1535", ("fifteen", "fortythree"): "1543", ("fifteen", "fortyfive"): "1545", ("fifteen", "fortyeight"): "1548",
               ("two", "point", "seven", "three"): "2.73", ("nought", "point", "seven", "three"): "0.73", ("minus", "one", "hundred", "and", "twentyone"): "−121",
               ("x", "cubed"): "x³", ("fifteen", "x"): "15x"}
    SCENES = [
        ("a1", 0, "oath"), ("a2", -0.15, "slam"), ("a3", -0.15, "not_a_map"), ("a4", -0.15, "betrayal"), ("a4:year", -0.25, "insults"), ("a4:showdown", -0.3, "showdown"),
        ("a5", -0.15, "ghost"), ("a5", 5.3, "title"),
        ("b1", -0.2, "balance"), ("b3", -0.15, "square"), ("b4", -0.15, "cube_up"), ("b5", -0.15, "puzzle"), ("b6", -0.15, "guess"), ("b7", -0.15, "ugly"), ("b8", -0.15, "recipe"),
        ("c1", -0.2, "eureka"), ("c3", -0.15, "challenge"), ("c4", -0.15, "lists"), ("c4:win", -0.15, "win_lose"), ("c5", -0.15, "sleeve"), ("c6", -0.15, "candle_out"), ("c7", -0.15, "swagger"),
        ("d1", -0.2, "venice"), ("d2", -0.15, "stammer"), ("d3", -0.15, "sack"), ("d3:hid", -0.35, "hiding"), ("d4", -0.1, "bedside"), ("d4:left", -0.35, "grow"), ("d5", -0.15, "letters"), ("d6", -0.15, "chalk"),
        ("e1", -0.2, "poster"), ("e2", -0.15, "scrolls"), ("e3", -0.15, "trick"), ("e4", -0.15, "stuck"), ("e5", -0.15, "midnight"), ("e6", -0.1, "unfold"), ("e7", -0.15, "cubes"),
        ("e13", -0.15, "stamps"), ("e14", -0.15, "no_thanks"),
        ("f1", -0.2, "cardano"), ("f2", -0.15, "asks"), ("f3", -0.15, "nope"), ("f4", -0.15, "ribbon"), ("f5", -0.15, "throne"), ("f6", -0.15, "promise"), ("f7", -0.15, "hand_over"), ("f8", -0.15, "poem"),
        ("g1", -0.2, "sweeper"), ("g2", -0.15, "fourth"), ("g3", -0.15, "chained"), ("g4", -0.15, "dusty"), ("g5", -0.15, "faces"), ("g6", -0.15, "loophole"), ("g7", -0.15, "printing"),
        ("g8", -0.15, "credit"), ("g9", -0.15, "stare"),
        ("h1", -0.2, "round_two"), ("h2", -0.15, "door"), ("h3", -0.15, "pamphlets"), ("h4", -0.15, "barber"), ("h5", -0.15, "church"), ("h6", -0.15, "face_off"), ("h7", -0.15, "supper"),
        ("h8", -0.15, "gone"), ("h9", -0.15, "offers"), ("h10", -0.15, "textbook"),
        ("i1", -0.2, "behind"), ("i2", -0.15, "try_this"), ("i3", -0.15, "alarm"), ("i4", -0.15, "times_itself"), ("i5", -0.15, "all_fail"), ("i6", -0.15, "ask_him"), ("i7", -0.15, "useless"),
        ("i8", -0.15, "wading"), ("i9", -0.15, "off_the_page"), ("i10", -0.15, "two_halves"), ("i12", -0.15, "detour"),
        ("j1", -0.2, "sulk"), ("j2", -0.15, "plane"), ("j4", -0.15, "uses"), ("j5", -0.15, "relics"), ("j6", -0.15, "old_men"), ("j7", -0.15, "sides")]

    # ---- shorthand
    def p(self, at, d=0.35):
        """Pops up at a moment such as "a1:secret+0.2"."""
        return pop(self.now, self.when(at), d)

    def q(self, at, d=0.5):
        """Eases from 0 to 1, starting at a moment."""
        return ease(self.now, self.when(at), d)

    def when(self, s):
        """"line:word#2" is the second time a word is said; "line!" is the end of a line."""
        if isinstance(s, str):
            import re
            m = re.fullmatch(r"(\w+)(!|:([\w']+)(#(\d))?)?([+-][\d.]+)?", s)
            line, kind, word, _, n, more = m.groups()
            at = self.E[line] if kind == "!" else self.at(line, word, int(n) - 1 if n else 0) if word else self.S[line]
            return at + float(more or 0)
        return float(s)

    def scene(self, c, t):
        self.now = t
        a, b, f = [q for q in self.cuts if q[0] <= t + 1e-6][-1]
        z = (1.05 - 0.05 * ease(t, a, 0.35) if a > 0 else 1) + 0.018 * min(1, (t - a) / 10)
        c.translate(MID, 520)
        c.scale(z, z)
        c.translate(-MID, -520)
        getattr(self, f)(c, (t - a) / max(b - a, 1e-6), t - a)

    # ================================================== a. the secret
    def oath(self, c, u, t):
        N = self.now
        D.study(c, 0)
        near = self.q("a1:swear-0.4", 1.0)
        c.translate(MID, 560)
        c.scale(1 + 0.16 * near, 1 + 0.16 * near)
        c.translate(-MID - 40 * near, -560)
        D.table(c, 930, 800, 420, 120)
        D.flat_book(c, 930, 774, 1.15)
        D.candle(c, 1090, 780, 1.2, N)
        D.candle(c, 180, 250, 1.2, N)
        D.candle(c, 1720, 420, 1.0, N)
        slap = pop(t, 0.15, 0.3)
        up = self.p("a1:swear-0.25", 0.4)
        man(c, 640, 940, 1.5, "cardano", lerp(12, 158, up), lerp(130, 62, slap), 0.7, "ok" if N > self.when("a1:swear") else "smug", N, talk=N > self.when("a1:gospels"))
        tell = self.q("a1:told-0.2", 0.4) * (1 - self.q("a1:but", 0.4))
        man(c, 1330 - 60 * tell, 940, 1.5, "tartaglia", lerp(20, 60, tell), 14, -0.9, "squint", N, lean=-5 * tell, talk=tell > 0.5)
        glow(c, 1000, 330, 190 * tell, YEL, 0.5 * tell)
        label(c, "?", 1000, 330, 190, YEL, tell, max(0.01, tell))
        tag(c, "MILAN, 1539", 300, 120, self.p("a1:fifteen+0.1") * (1 - self.q("a1:swear-0.5", 0.3)), 62)
        k = self.p("a1:swear+0.15")
        bubble(c, 420, 190, 380, 150, "I SWEAR!", k * (1 - self.q("a1:never-0.2", 0.2)), 64, tail=0.8)
        k = self.p("a1:never")
        if k:
            stamp(c, "NEVER TO BE PUBLISHED", MID + 40, 250, 84, YEL, min(1, k), -3)

    def slam(self, c, u, t):
        N = self.now
        D.study(c, 1)
        hit = self.since("a2", "book") + 0.05
        sh = 16 * math.exp(-6 * max(0, hit)) * math.sin(hit * 60) if hit > 0 else 0
        c.translate(0, sh)
        man(c, 1430, 940, 1.6, "tartaglia", 20 + 80 * (hit > 0), 20 + 80 * (hit > 0), -0.7, "shock" if hit > 0 else "ok", N)
        man(c, 420, 940, 1.5, "cardano", 14, 14, 0.6, "smug", N)
        tag(c, "6 YEARS LATER", 960, 110, self.p("a2"), 64)
        D.table(c, 900, 850, 620, 100)
        y = lerp(-420, 640, min(1, max(0, (hit + 0.3) / 0.3)) ** 2)
        if hit > 0:
            rays(c, 900, 560, 800, N, YEL, 0.22 * math.exp(-hit))
        D.tome(c, 900, y - 60, 0.92, ["THE", "GREAT", "ART"], "CARDANO", -3)
        for i in range(12):
            if hit > 0:
                a = PI * (i + 0.5) / 12
                r = 330 + 260 * ease(hit, 0, 0.6)
                c.drawCircle(900 + r * math.cos(a), 830 - 0.35 * r * math.sin(a), 34 * (1 - ease(hit, 0, 0.7)), fill(CREAM, 0.6))

    def not_a_map(self, c, u, t):
        N = self.now
        go = self.q("a3:way-0.3", 0.5)
        k = 1 - go
        if k > 0.01:
            c.save()
            c.translate(0, 900 * go)
            mx = lerp(MID, 560, self.q("a3:weapon-0.9", 0.4))
            D.treasure_map(c, mx, 480 + 8 * math.sin(N * 2), 1.5 * pop(t, 0, 0.35))
            cross(c, mx, 480, 190, self.q("a3:map", 0.14), self.q("a3:map+0.14", 0.14))
            g = self.p("a3:weapon-0.6")
            D.cannon(c, 1310, 520, 1.5 * g)
            cross(c, 1340, 500, 190, self.q("a3:weapon", 0.14), self.q("a3:weapon+0.14", 0.14))
            c.restore()
        g = self.p("a3:solve-0.15", 0.4)
        if g > 0:
            rays(c, MID, 470, 1200, N, YEL, 0.12)
            glow(c, MID, 470, 620, YEL, 0.25)
            eq(c, PUZ, MID, 470, 250, 1, g)

    def betrayal(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x5A1F33))
        rays(c, MID, 480, 1500, N, RED, 0.16)
        tear = self.q("a4:betrayal", 0.35)
        for k in (-1, 1):
            c.save()
            c.translate(MID + k * 150 * tear, 470 + 60 * tear)
            c.rotate(k * 13 * tear)
            zig = [(0, -330 + 66 * i) for i in range(11)]
            pts = [((22 if i % 2 else -22), y) for i, (_, y) in enumerate(zig)]
            clip = path(pts + [(k * 700, 340), (k * 700, -340)])
            c.clipPath(clip, skia.ClipOp.kIntersect, True)
            D.page(c, 0, 0, 760, 600, col=0xF3E3B8)
            for i, s in enumerate(("I PROMISE", "NEVER TO", "TELL")):
                text(c, s, 0, -150 + 130 * i, 104, INK, 1, "cap")
            c.restore()
        label(c, "BETRAYAL", MID, 120, 130, RED, 1, self.p("a4:betrayal+0.1"))

    def insults(self, c, u, t):
        N = self.now
        D.town(c)
        man(c, 250, 960, 1.5, "tartaglia", 14, 95 + 40 * math.sin(N * 13), 0.6, "angry", N, talk=True)
        man(c, 1670, 960, 1.5, "ferrari", 95 + 40 * math.cos(N * 13), 14, -0.6, "angry", N, talk=True)
        for i in range(16):
            v = (t * 1.0 + i / 16 * 1.9) % 1.9 / 1.9
            d = 1 if i % 2 else -1
            x = MID - d * 640 + d * 1280 * v
            D.letter(c, x, 640 - 420 * math.sin(PI * v) + (i * 37) % 120 - 60, 0.8, t * 260 * d + i * 50)
        label(c, "18 MONTHS OF INSULTS", MID, 130, 96, YEL, 1, self.p("a4:year"))

    def showdown(self, c, u, t):
        N = self.now
        D.nave(c)
        k = self.q("a4:showdown-0.2", 0.6)
        man(c, 960, 800, 0.85, "governor", 30, 30, 0, "ok", N)
        man(c, lerp(-100, 480, k), 960, 1.6, "tartaglia", 20, 60, 0.8, "angry", N, walk=N * 9 if k < 1 else None)
        man(c, lerp(2020, 1440, k), 960, 1.6, "ferrari", 60, 20, -0.8, "smug", N, walk=N * 9 if k < 1 else None)
        g = self.p("a4:governor")
        if g:
            label(c, "THE GOVERNOR", MID, 330, 70, CREAM, 1, g)
            arrow(c, MID, 372, MID, 425, CREAM, 12, min(1, g))
        label(c, "VS", MID, 640, 190, YEL, 1, self.p("a4:church"))

    def ghost(self, c, u, t):
        N = self.now
        D.dark(c)
        k = self.p("a5:new-0.1", 0.5)
        bob = 20 * math.sin(N * 3)
        D.root_man(c, 900, 470 + bob + 500 * (1 - min(1, k)), 1.7, N, a=min(1, k))
        q = self.p("a5:nonsense-0.1")
        for i, (x, y, s) in enumerate(((330, 260, "NONSENSE!"), (1560, 330, "RUBBISH!"), (420, 690, "NOT A NUMBER!"))):
            label(c, s, x, y, 76, RED, 1, pop(self.now, self.when("a5:nonsense-0.3") + 0.22 * i, 0.3))

    def title(self, c, u, t):
        N = self.now
        D.town(c, True)
        shade(c, 0.45)
        rays(c, MID, 420, 1500, N * 0.6, YEL, 0.10)
        hit = 0.55
        for k in (-1, 1):
            a = lerp(110, 38, ease(t, 0.05, 0.5) ** 2) * k
            c.save()
            c.translate(MID + k * 230, 640)
            c.rotate(-a)
            D.feather(c, 0, 0, 1.45, 0, (0xE9F0FF, 0xFFE2D8)[k > 0])
            c.restore()
        if t > hit:
            glow(c, MID, 350, 420 * math.exp(-3 * (t - hit)) + 60, YEL, 0.9)
            for i in range(14):
                r, a = 480 * ease(t, hit, 0.6), i * 2 * PI / 14
                c.drawCircle(MID + r * math.cos(a), 350 + r * math.sin(a), 13 * (1 - ease(t, hit, 0.7)), fill(YEL))
        label(c, "THE MATHS DUEL", MID, 760, 170, CREAM, 1, pop(t, 0.75, 0.35))
        label(c, "THAT GOT NASTY", MID, 920, 138, RED, 1, pop(t, 1.1, 0.35))

    # ================================================== b. the puzzle
    def balance(self, c, u, t):
        N = self.now
        two, one, seven = self.p("b1:double"), self.p("b1:one"), self.p("b1:seven-0.2")
        less, half, lid = self.q("b2:away", 0.6), self.q("b2:halve", 0.7), self.q("b2:three-0.1", 0.4)
        if two < 0.01:
            D.crate(c, MID, 760, 2.0 * pop(t, 0.05, 0.4))
            label(c, "?", MID + 290, 420 + 14 * math.sin(N * 4), 210, YEL, 1, self.p("b1:thinking"))
            return
        end = self.q("b2:three-0.6", 0.6)
        tilt = -15 * (1 - ease(self.now, self.when("b1:seven"), 0.5)) + 3 * math.sin(N * 9) * math.exp(-2 * max(0, self.now - self.when("b1:seven")))
        c.save()
        c.translate(0, 1300 * end)

        def left(c):
            D.crate(c, -92, 0, 0.95 * min(1, two))
            if half < 1:
                c.save()
                c.translate(-700 * half, -300 * half)
                D.crate(c, 88, 0, 0.95 * two)
                c.restore()
            hint = self.p("b2:box") * (1 - self.q("b2:open", 0.3))
            if hint > 0.01:
                label(c, "?", 0, -215 + 12 * math.sin(N * 4), 130, YEL, 1, hint)
            if one > 0:
                D.coin(c, 190 - 60 * less + 200 * less, -36 - 560 * less - 200 * (1 - min(1, one)), 36, 1 - less)

        def right(c):
            for i in range(7):
                row = 0 if i < 4 else 1
                x, y = -120 + 78 * (i if row == 0 else i - 3.5), -38 - 70 * row
                gone = less if i == 6 else half if i in (3, 4, 5) else 0
                s = min(1, max(0, seven * 1.6 - i * 0.08))
                D.coin(c, x + 500 * gone, y - 460 * gone - 120 * (1 - s), 36, (1 - gone) * s)
        D.scales(c, MID, 870, tilt + 1.2 * math.sin(N * 1.6), left, right, 430)
        c.restore()
        if end > 0:
            D.crate(c, MID, 790, 2.1 * ease(end, 0.2, 0.8), lid, "x", "3")
        s = ["×2", "×2  +1", "×2  +1  =  7"][int(one > 0) + int(seven > 0)]
        if less < 0.01:
            label(c, s, MID, 110, 110, YEL, 1, 1)
        elif end < 0.5:
            label(c, "−1" if half < 0.01 else "−1   ÷2", MID, 110, 110, MINT, 1, 1)

    def square(self, c, u, t):
        N = self.now
        g = self.q("b3:multiply", 1.0)
        n, s = 3, 150
        x0, y0 = 480, 700
        lie = self.q("b3:babylon-0.5", 0.5)
        x0 = lerp(735, 330, lie)
        for i in range(n):
            for j in range(n):
                k = 1 if j == 0 else ease(g, (j - 1) * 0.4, 0.5)
                if j == 0:
                    k = pop(t, 0.1 * i, 0.3)
                if k > 0:
                    box(c, x0 + s * i, y0 - s * j * min(1, k) - s, s - 6, s - 6, mix(MINT, NIGHT, 0.12 * ((i + j) % 2)), 14)
        label(c, "3", x0 + 225, y0 + 60, 90, CREAM)
        if g > 0.5:
            label(c, "3", x0 - 60, y0 - 225, 90, CREAM, ease(g, 0.5, 0.4))
            label(c, "x²", x0 + 225, y0 - 540, 120, YEL, 1, self.p("b3:square-0.1"))
        if lie > 0:
            nod = 0.5 * math.sin(N * 7) * self.q("b3:crack", 0.3)
            x = lerp(2150, 1390, lie)
            man(c, x, 930, 1.55, "babylon", 60 + 14 * math.sin(N * 10), 30, -0.3 + nod * 0.3, "smug" if N > self.when("b3:crack") else "ok", N, lean=2 * nod, walk=N * 9 if lie < 1 else None)
            hx, hy = hand(x, 930, 1.55, -1, 60)
            D.tablet(c, hx - 40, hy - 40, 1.2, -8)
            tag(c, "1800 BC", 1560, 130, self.p("b3:four"), 76)

    def cube_up(self, c, u, t):
        N = self.now
        k = self.q("b4:multiply", 1.3)
        yaw = lerp(PI / 2 + 0.0001, 2.3, self.q("b4:multiply-0.2", 0.9))
        pitch = lerp(1.45, 0.5, self.q("b4:multiply-0.2", 0.9))
        n = 3
        items = []
        for i in range(n):
            for j in range(n):
                items.append(((i - 1.5, j - 1.5, -1.5), (0.96, 0.96, max(0.05, 3 * k)), MINT, 0, ([], [], [])))
        if k < 1:
            D.solids(c, items, 700, 520, 140, yaw, pitch)
        else:
            D.solids(c, [((-1.5, -1.5, -1.5), (3, 3, 3), MINT, 0, ([], [], []))], 700, 520, 140, yaw + 0.25 * math.sin((N - self.when("b4:multiply") - 1.3) * 0.9), pitch)
        label(c, "x³", 700, 130, 150, YEL, 1, self.p("b4:cubed-0.3"))
        go = self.q("b4:nightmare-0.6", 1.8)
        man(c, lerp(1390, 2200, go), 930, 1.55, "babylon", 14, 14, lerp(-0.7, 0.9, ease(go, 0, 0.15)), "shock" if k > 0.6 else "ok", N, walk=N * 8 if go > 0 else None)
        label(c, "NOPE.", 1420, 210, 110, RED, 1, self.p("b4:nightmare-0.2") * (1 - ease(go, 0.5, 0.3)))

    def puzzle(self, c, u, t):
        N = self.now
        y = 470
        k = self.p("b5:cube-0.1", 0.4)
        if k < 0.99:
            D.crate(c, MID, 700, 2.0 * pop(t, 0.05, 0.35) * (1 - min(1, k)))
        if k:
            D.solids(c, [((-1, -1, -1), (2, 2, 2), MINT, 0, ([], [], []))], 480, y, 125 * k, 2.3 + 0.1 * math.sin(N), 0.5)
        for i in range(6):
            s = pop(N, self.when("b5:six-0.1") + 0.09 * i, 0.3)
            if s:
                x = 890 + 78 * i
                box(c, x, y - 170 * s, 44, 340 * s, LILAC, 12)
                text(c, "x", x + 22, y, 40, INK, 1, "it")
        text(c, "+", 780, y, 130, CREAM, self.q("b5:plus", 0.2), "cap")
        text(c, "=", 1420, y, 130, CREAM, self.q("b5:makes", 0.2), "cap")
        label(c, "20", 1640, y, 200, YEL, 1, self.p("b5:twenty"))
        for w, i in (("cube", 0), ("plus", 1), ("six", 2), ("makes", 3), ("twenty", 4)):
            if N > self.when("b5:" + w):
                size = 150
                x = MID - width(PUZ, size) / 2 + width(PUZ[:i], size)
                eq(c, PUZ[i:i + 1], x, 800, size, 1, 1, 0)

    def guess(self, c, u, t):
        N = self.now
        eq(c, PUZ, MID, 130, 130)
        rows = (("one", "1", "1 + 6 = 7", "TOO SMALL", "small", RED), ("three", "3", "27 + 18 = 45", "TOO BIG", "big", RED), ("two", "2", "8 + 12 = 20", "YES!", "twenty", MINT))
        k = pop(t, 0.05, 0.35) * (1 - self.q("b6:one-0.2", 0.2))
        if k > 0.01:
            D.crate(c, MID, 740, 2.0 * k, 0, "?")
        for i, (w, n, s, verdict, vw, col) in enumerate(rows):
            y, k = 330 + 190 * i, self.p("b6:" + w + "-0.1")
            if not k:
                continue
            D.crate(c, 330, y + 84, 0.95 * k, 0, n)
            ks = self.q("b6:%s+0.15" % w if w != "two" else "b6:eight", 0.25)
            text(c, s, 860, y, 96, CREAM, ks, "cap")
            label(c, verdict, 1500, y, 92, col, 1, self.p("b6:" + vw))
        if N > self.when("b6:got"):
            glow(c, 1500, 710, 330, MINT, 0.4)
            label(c, "YES!", 1500, 710, 92 + 8 * math.sin(N * 9), MINT)

    def ugly(self, c, u, t):
        N = self.now
        flip = self.q("b7:twentyone-0.1", 0.4)
        items = PUZ[:4]
        size, w = 170, width(PUZ, 170)
        x = MID - w / 2
        eq(c, items, x, 250, size, 1, 1, 0)
        c.save()
        c.translate(x + width(items, size) + 85, 250)
        c.scale(1, max(0.03, abs(math.cos(PI * flip))))
        eq(c, [("20" if flip < 0.5 else "21", YEL if flip < 0.5 else RED)], 0, 0, size)
        c.restore()
        if flip < 0.5:
            D.crate(c, MID, 820, 1.9, 0, "2")
        else:
            run = max(0, N - self.when("b7:twentyone") - 0.3)
            n = int(min(len(R21), run * 26))
            f = font("cap", 170)
            D.crate(c, 240, 760, 1.4, 0, "?")
            off = max(0, 560 + f.measureText(R21[:n]) - 1500)
            c.save()
            c.clipRect(rect(380, 480, 1800, 260))
            for i, ch in enumerate(R21[:n]):
                xx = 420 + f.measureText(R21[:i])
                if xx < 2000:
                    c.drawString(ch, xx, 660 + 12 * math.sin(N * 6 + i * 0.5), f, pen(INK, 16))
                    c.drawString(ch, xx, 660 + 12 * math.sin(N * 6 + i * 0.5), f, fill((RED, YEL)[i < 1]))
            c.restore()
            text(c, "it never stops", 1150, 840, 64, CREAM, self.q("b7:trouble", 0.3))

    def recipe(self, c, u, t):
        N = self.now
        D.study(c, 1)
        turn = max(0, N - self.when("b8:turn")) * 4 * (N < self.when("b8:nobody")) + (self.when("b8:nobody") - self.when("b8:turn")) * 4 * (N >= self.when("b8:nobody"))
        fail = self.q("b8:thousands", 0.5)
        shake = self.q("b8:turn", 0.5) * (1 - self.q("b8:nobody", 0.5))
        put = self.when("b8:numbers-0.3")
        hx, hy = D.machine(c, 1080, 920, 1.55, N, turn, smoke=fail, slot="?" if N < self.when("b8:answer") else "..." if fail < 0.5 else "x_x", shake=shake)
        for i, s in enumerate(("6", "20")):
            v = min(1, max(0, (N - put - 0.35 * i) / 0.7))
            if 0 < v < 1:
                label(c, s, lerp(700 + 200 * i, 1080, v), 100 + 260 * v * v, 120, (LILAC, YEL)[i], 1, 1 - 0.4 * v)
        man(c, 560, 950, 1.4, "teacher", 14, 78 + 12 * math.sin(turn), 0.6, "shock" if fail > 0.5 else "ok", N)
        label(c, "RECIPE MACHINE", 1080, 110, 84, CREAM, 1, self.p("b8:recipe") * (1 - self.q("b8:thousands", 0.4)))
        label(c, "OUT OF ORDER", 1080, 110, 92, RED, 1, self.p("b8:nobody"))

    # ================================================== c. a secret weapon
    def eureka(self, c, u, t):
        N = self.now
        D.study(c, 2)
        stop = self.when("c2:no")
        party = self.p("c1:cracked", 0.4)
        frozen = N > stop
        T = min(N, stop)
        D.table(c, 1230, 800, 480, 130)
        D.candle(c, 1400, 780, 1.1, N)
        shut = self.q("c2:wrote", 0.4)
        shh = self.q("c2:no", 0.25)
        hop = 90 * abs(math.sin((T - self.when("c1:told")) * 7)) * (T > self.when("c1:told")) * (1 - shh)
        arms = lerp(24, 150, min(1, party)) * (1 - shh) + 30 * shh
        look = math.sin((N - stop) * 3.2) * shh
        write = N > self.when("c2:wrote")
        man(c, 820, 940 - hop, 1.6, "ferro", arms, arms if not write else 66 + 7 * math.sin(N * 18), look if frozen else 0.3, "shock" if frozen and N < stop + 0.6 else "smug" if frozen else "ok", N, talk=not frozen and T > self.when("c1:told"))
        c.save()
        c.translate(1230, 780)
        if not frozen or write:
            for k in (-1, 1):
                D.page(c, k * 74, -20, 140, 44, k * 4, lines=2)
        else:
            D.flat_book(c, 0, 0, 0.8, 0x34456E)
        c.restore()
        if N > self.when("c1:told"):
            confetti(c, T - self.when("c1:told"))
        bubble(c, 1290, 250, 560, 200, "EUREKA!", self.p("c1:told") * (1 - shh), 110, tail=-1)
        tag(c, "BOLOGNA, 1515-ISH", 360, 110, self.p("c1:fifteen+0.1") * (1 - self.q("c1:told-0.3", 0.3)), 58)
        tag(c, "SCIPIONE DEL FERRO", 820, 880, self.p("c1:scipione") * (1 - self.q("c1:told", 0.3)), 54)
        bubble(c, 1290, 290, 460, 170, "SHHHHH.", self.p("c2:friends-0.2") * (1 - shut), 88, tail=-1)
        for i in range(3):
            k = ease(N, self.when("c2:friends") + 0.2 * i, 0.4)
            if k:
                man(c, 150 + 150 * i - 500 * (1 - k), 960, 1.0, "bde"[i], 12, 12, 0.7, "shock", N)

    def challenge(self, c, u, t):
        N = self.now
        D.town(c)
        crowd(c, 850, 0.72, N, -40, 1960, 13, 1, show=2, cheer=0.5 * self.q("c3:public", 0.3))
        hit = N - self.when("c3:challenge") - 0.1
        sh = 10 * math.exp(-6 * hit) * math.sin(hit * 60) if hit > 0 else 0
        c.translate(0, sh)
        man(c, 430, 970, 1.6, "teacher", 14, lerp(20, 70, self.q("c3:challenge-0.2", 0.2)), 0.7, "angry", N)
        man(c, 1490, 970, 1.6, "b", 40, 20, -0.7, "angry", N)
        D.table(c, MID, 860, 520, 100)
        v = min(1, max(0, (hit + 0.35) / 0.35))
        if v > 0:
            gx, gy = lerp(690, MID, v), lerp(560, 818, v) - 180 * math.sin(PI * v)
            c.save()
            c.translate(gx, gy)
            c.rotate(-30 + 120 * (1 - v))
            for i in range(4):
                box(c, 20, -44 + 21 * i, 70, 19, 0xE9E2D0, 9)
            box(c, -50, -46, 80, 88, 0xE9E2D0, 16)
            c.restore()
        label(c, "MATHS CONTEST!", MID, 150, 130, YEL, 1, self.p("c3:public-0.2"))

    def lists(self, c, u, t):
        N = self.now
        D.town(c)
        shade(c, 0.35)
        man(c, 330, 970, 1.5, "teacher", 14, 75, 0.7, "angry", N)
        man(c, 1590, 970, 1.5, "b", 75, 14, -0.7, "angry", N)
        v = self.q("c4:list-0.2", 0.9)
        for k in (-1, 1):
            c.save()
            c.translate(MID - k * lerp(330, -210, v), 440 - 90 * k * math.sin(PI * v))
            D.scroll(c, 0, -290, 330, 520 * pop(t, 0.05, 0.4))
            for i in range(6):
                text(c, "%d." % (i + 1), -120, -230 + 80 * i, 40, 0x7A5A2A, pop(t, 0.2 + 0.05 * i, 0.2), "cap")
                c.drawLine(-80, -226 + 80 * i, 120 - 40 * (i % 3), -226 + 80 * i, pen(0x7A5A2A, 9, pop(t, 0.2 + 0.05 * i, 0.2)))
            c.restore()

    def win_lose(self, c, u, t):
        N = self.now
        lo = self.q("c4:lose-0.2", 0.35)
        c.save()
        c.clipRect(rect(-200, -200, lerp(2400, 1160, lo), 1500))
        c.translate(-480 * lo, 0)
        D.town(c)
        hop = 24 * abs(math.sin(N * 7))
        crowd(c, 990, 1.0, N, 560, 1360, 4, 2, cheer=0.9)
        man(c, 960, 640 - hop, 1.15, "teacher", 150, 150, 0, "ok", N, talk=True)
        confetti(c, N)
        label(c, "WIN!", MID, 130, 170, YEL, 1, self.p("c4:win"))
        c.restore()
        if lo > 0:
            c.save()
            c.clipRect(rect(lerp(2100, 960, lo), -200, 1400, 1500))
            c.save()
            c.translate(480, 0)
            D.town(c, True)
            c.restore()
            x = 1420 + 40 * math.sin(N * 0.8)
            man(c, x, 960, 1.4, "b", 152, 152, -0.6, "sad", N, walk=N * 6)
            c.save()
            c.translate(x, 330 + 7 * math.sin(N * 12))
            c.rotate(-4)
            D.table(c, 0, 0, 440, 100)
            c.restore()
            for i in range(40):
                v = (N * 1.6 + i * 0.137) % 1
                rx = 960 + (i * 97) % 1000
                c.drawLine(rx, 1100 * v, rx - 8, 1100 * v + 34, pen(0x9DB8E8, 5, 0.6))
            label(c, "NO JOB", 1440, 130, 140, RED, 1, self.p("c4:job"))
            c.restore()
            c.drawLine(lerp(2100, 960, lo), -100, lerp(2100, 960, lo), 1200, pen(INK, 18))

    def sleeve(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x2A2348))
        rays(c, 700, 540, 1500, N, LILAC, 0.10)
        k = self.q("c5:kept-0.2", 1.1)
        glow(c, lerp(600, 1500, k), 500, 420, YEL, 0.5)
        c.save()
        c.clipRect(rect(-200, 0, 1290, 1100))
        eq(c, PUZ, lerp(620, 1560, k), 505, lerp(170, 130, k), 1, pop(t, 0.05, 0.4))
        c.restore()
        arm = path([(1080, 330), (2300, 200), (2300, 900), (1080, 690)])
        c.drawPath(arm, fill(0x34456E))
        c.drawPath(arm, pen(INK, 12))
        for i in range(3):
            c.drawLine(1330 + 200 * i, 330 - 20 * i, 1300 + 210 * i, 660 + 30 * i, pen(0x26345A, 12))
        box(c, 1040, 300, 120, 420, CREAM, 24)
        if k > 0.6:
            glow(c, 1500, 510, 330, YEL, 0.35 * (k - 0.6) / 0.4 * (0.8 + 0.2 * math.sin(N * 5)))
        box(c, lerp(760, 830, k), 420, 300, 170, D.SKIN, 60)
        for i in range(4):
            box(c, lerp(640, 712, k), 402 + 50 * i, 190, 46, D.SKIN, 22)
        stamp(c, "SECRET WEAPON", 780, 200, 110, YEL, min(1, self.p("c5:secret")), -5)
        if self.now > self.when("c5:publish") - 0.2:
            z = 1 - self.q("c5:kept-0.1", 0.3)
            D.tome(c, 430, 800, 0.5 * z * self.p("c5:publish-0.2"), ["MY", "SECRET"], "", 5) if z > 0.02 else None
            cross(c, 430, 800, 120 * z, self.q("c5:publish", 0.14), self.q("c5:publish+0.14", 0.14)) if z > 0.02 else None

    def candle_out(self, c, u, t):
        N = self.now
        D.study(c, 3)
        out = self.q("c6:died-0.1", 0.4)
        shade(c, 0.35 * out)
        D.table(c, 520, 800, 520, 130)
        D.candle(c, 390, 778, 2.0, N, 1 - out)
        if out > 0:
            for i in range(6):
                v = ((N - self.when("c6:died")) * 0.5 + i / 6) % 1
                c.drawCircle(390 + 24 * math.sin(N * 2 + i), 560 - 300 * v, 8 + 18 * v, fill(0xB9BDCB, 0.5 * (1 - v)))
        c.save()
        c.translate(640, 778)
        D.flat_book(c, 0, 0, 0.9, 0x34456E)
        c.restore()
        text(c, "del Ferro, died 1526", 520, 900, 50, CREAM, self.q("c6:fifteen", 0.3) )
        go = self.q("c6:students", 1.5)
        x = lerp(2150, 1440, self.q("c6:one", 0.6))
        got = self.q("c6:weapon-0.3", 0.3)
        man(c, x, 950, 1.6, "fior", lerp(20, 85, go), 14, -0.7, "smug" if got > 0.5 else "ok", N)
        k = self.q("c6:one", 0.5)
        fx, fy = lerp(640, 1130, go), lerp(640, 500, go) - 120 * math.sin(PI * go)
        glow(c, fx, fy, 340 * k, YEL, 0.5 * k)
        eq(c, PUZ, fx, fy, 88, k)
        tag(c, "ANTONIO FIOR", 1440, 880, self.p("c6:antonio"), 56)

    def swagger(self, c, u, t):
        N = self.now
        c.save()
        c.translate(-60 * (t % 6.0) + 100, 0)
        D.town(c)
        c.restore()
        fight = N > self.when("c7:fight")
        x = MID
        man(c, x, 960, 1.7, "fior", 24 + 24 * math.sin(N * 6), 40 - 24 * math.sin(N * 6), 0.4 * math.sin(N * 3), "smug" if not fight else "angry", N, walk=N * 6, lean=3 * math.sin(N * 6))
        k = self.q("c7:secret", 0.4)
        hx, hy = hand(x, 960, 1.7, 1, 40 - 24 * math.sin(N * 6))
        glow(c, hx, hy - 40, 260 * k, YEL, 0.8 * k)
        w = self.p("c7:great") * (1 - self.q("c7:secret-0.2", 0.3))
        if w > 0:
            label(c, "NOT A GREAT MATHEMATICIAN", MID, 130, 96, CREAM, 1, w)
        label(c, "SECRET WEAPON", 1460, 360, 80, YEL, 1, self.p("c7:secret"))
        if k:
            arrow(c, 1420, 420, hx + 60, hy - 60, YEL, 14, k)
        bubble(c, 560, 260, 520, 180, "FIGHT ME!", self.p("c7:fight"), 96, tail=1)

    # ================================================== d. the stammerer
    def venice(self, c, u, t):
        N = self.now
        D.venice(c)
        gx = 1500 - 70 * t
        c.save()                                                  # a gondola
        c.translate(gx, 800 + 6 * math.sin(N * 2))
        hull = skia.Path()
        hull.moveTo(-260, -60)
        hull.quadTo(-230, 40, 0, 44)
        hull.quadTo(230, 40, 270, -110)
        hull.quadTo(200, -8, 0, -6)
        hull.quadTo(-180, -8, -260, -60)
        man(c, 60, 6, 0.62, "a", 40, 70, -0.4, t=N)
        c.drawPath(hull, fill(0x24243A))
        c.drawPath(hull, pen(INK, 8))
        c.drawLine(110, -120, 180, 70, pen(WOOD, 12))
        c.restore()
        c.drawRect(rect(-200, 880, 2400, 400), fill(0xC9B08A))
        c.drawLine(-200, 880, 2200, 880, pen(INK, 9))
        box(c, 200, 330, 520, 330, 0x23483C, 10)
        c.drawRect(rect(200, 330, 520, 330), pen(WOOD, 18))
        text(c, "7 × 8 = 56", 460, 430, 70, CREAM, 0.95)
        text(c, "a² + b² = c²", 460, 560, 66, CREAM, 0.95)
        for k in (-1, 1):
            c.drawLine(460 + k * 190, 670, 460 + k * 230, 900, pen(WOOD, 18))
        s = self.q("d1:called-0.5", 0.8)
        man(c, 860, 960, 1.5, "tartaglia", 50 + 8 * math.sin(N * 5), 16, lerp(-0.6, 0.8, s), "shock" if s > 0.9 else "ok", N, talk=s < 0.3)
        tag(c, "NICCOLÒ TARTAGLIA", 860, 170, self.p("d1:niccolò" if ("niccolò" in [w for w, _ in self.said["d1"]]) else "d1:tartaglia"), 66)
        c.save()                                                  # Fior's shadow
        c.translate(lerp(1900, 1420, self.q("d1", 1.4)), 0)
        c.saveLayerAlpha(None, 135)
        man(c, 0, 1010, 2.1, "fior", 30, 30, -0.6, "smug", N)
        c.drawRect(rect(-500, -300, 1100, 1500), skia.Paint(Color=skia.Color(8, 10, 30), BlendMode=skia.BlendMode.kSrcATop))
        c.restore()
        c.restore()

    def stammer(self, c, u, t):
        N = self.now
        word = "TARTAGLIA"
        f = font("cap", 210)
        T = self.when("d2:tartaglia") if any(w == "tartaglia" for w, _ in self.said["d2"]) else self.S["d2"]
        x = MID - f.measureText(word) / 2
        for i, ch in enumerate(word):
            q = N - T + 0.1 - 0.10 * i - (0.35 if i >= 3 else 0)
            k = pop(q, 0, 0.25)
            if k > 0:
                jit = 7 * math.sin(N * 50 + i * 2) * (math.sin(N * 5 + (i // 3)) > 0.3)
                label(c, ch, x + f.measureText(ch) / 2 + jit, 420, 210, YEL, 1, k)
            x += f.measureText(ch)
        text(c, "a nickname", MID, 250, 60, CREAM, self.q("d2:nickname", 0.3))
        k = self.p("d2:means")
        if k:
            label(c, "THE STAMMERER", MID, 660, 120, CREAM, 1, k)
            text(c, "real family name: probably Fontana", MID, 800, 50, STONE, self.q("d2:stammerer", 0.4))

    def sack(self, c, u, t):
        N = self.now
        D.brescia(c)
        for x, i in ((500, 0), (1330, 1), (1700, 2), (180, 3)):
            for j in range(9):
                v = (N * 0.16 + j / 9 + i * 0.2) % 1
                c.drawCircle(x + 90 * v + 22 * math.sin(j * 2 + N), 640 - 560 * v, 30 + 80 * v, fill(0x1C0F1E, 0.5 * (1 - v)))
            glow(c, x, 700, 210 + 20 * math.sin(N * 9 + i), 0xFFA040, 0.6)
        for i in range(12):
            x = (i * 170 + 60 * t) % 2200 - 100
            c.save()
            c.translate(x, 900 - 8 * abs(math.sin(N * 6 + i)))
            c.drawCircle(0, -92, 20, fill(0x0B0610))
            box(c, -22, -74, 44, 90, 0x0B0610, 8)
            c.drawLine(24, 0, 24, -220, pen(0x0B0610, 7))
            c.restore()
        tag(c, "BRESCIA, 1512", 360, 120, self.p("d3:fifteen+0.1"), 62)

    def hiding(self, c, u, t):
        N = self.now
        D.nave(c, 1)
        man(c, 1240, 950, 1.35, "boy", 20, 20, -0.7, "shock", N, kid=True, scar=False)
        box(c, 1010, -60, 170, 1100, 0x4C4E74, 6)
        s = self.q("d3:soldier's-0.5", 1.3)
        if s > 0:                                                 # only a shadow
            c.save()
            c.saveLayerAlpha(None, int(190 * s))
            c.translate(lerp(-100, 520, s), 0)
            man(c, 0, 1040, 2.2, "a", 14, 130, 0.5)
            c.drawPath(path([(-150, -20 + 80), (150, -20 + 80), (120, -110 + 80), (-120, -110 + 80)]), fill(INK))
            hx, hy = hand(0, 1040, 2.2, 1, 130)
            c.drawLine(hx, hy, hx + 210, hy - 330, pen(INK, 30))
            c.drawRect(rect(-700, -400, 1600, 1700), skia.Paint(Color=skia.Color(6, 7, 18), BlendMode=skia.BlendMode.kSrcATop))
            c.restore()
            c.restore()
        shade(c, self.q("d3:cut-0.25", 0.3), 0x050510)

    def bedside(self, c, u, t):
        N = self.now
        D.study(c, 3)
        shade(c, 0.45)
        glow(c, 620, 620, 700, 0xFFB347, 0.35)
        D.candle(c, 420, 800, 1.7, N)
        box(c, 360, 800, 130, 160, 0x5A3A28, 8)
        box(c, 1130, 640, 60, 320, 0x5A3A28, 10)
        box(c, 1720, 560, 60, 400, 0x5A3A28, 10)
        box(c, 1150, 780, 610, 110, 0x8A5A34, 10)
        c.save()                                                  # the boy, asleep with a bandage
        c.translate(1640, 770)
        c.rotate(90)
        c.scale(1.35, 1.35)
        D.face(c, "boy", 0, "sad", 0.0, 0, kid=True)
        c.drawLine(-52, -30, 52, -46, pen(INK, 30))
        c.drawLine(-52, -30, 52, -46, pen(0xF4F1E6, 20))
        c.restore()
        br = 5 * math.sin(N * 2)
        bl = skia.Path()
        bl.moveTo(1190, 800)
        bl.quadTo(1230, 660 - br, 1420, 668 - br)
        bl.quadTo(1590, 672, 1610, 800)
        bl.close()
        c.drawPath(bl, fill(0x4F6FA8))
        c.drawPath(bl, pen(INK, 9))
        man(c, 900, 960, 1.5, "mother", 14, 66 + 6 * math.sin(N * 1.6), 0.7, "sad" if u < 0.7 else "ok", N)

    def grow(self, c, u, t):
        N = self.now
        g = self.q("d4:left", 1.0)
        b = self.q("d4:scars", 1.3)
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x24304F))
        glow(c, MID, 520, 760, 0xFFB347, 0.22)
        c.save()
        c.translate(MID, 700)
        z = lerp(3.0, 3.9, g)
        c.scale(z, z)
        box(c, -90, -4, 180, 200, D.LOOKS["tartaglia"][0], 20)
        D.face(c, "tartaglia" if g > 0.5 else "boy", 0.3 * math.sin(N), "sad" if b < 0.8 else "ok", N, 0, talk=0 < N - self.when("d4:stammer") < 0.7, bush=b, hat=b > 0.75, kid=False)
        if g <= 0.5 or b < 0.5:
            c.drawLine(18, -34, 48, -20, pen(0xB5655A, 5))
            c.drawLine(28, -40, 34, -14, pen(0xB5655A, 4))
        c.restore()

    def letters(self, c, u, t):
        N = self.now
        D.study(c, 2)
        man(c, 330, 960, 1.45, "boy", 14, 70, 0.6, "sad" if N > self.when("d5:k") else "ok", N, kid=True)
        a, b = self.when("d5:learning"), self.when("d5:k")
        n = 0 if N < a else min(11, 1 + int(10.999 * (N - a) / (b - a)))
        gone = self.q("d5:k+0.7", 0.5)
        c.save()
        c.translate(0, -900 * gone)
        D.scroll(c, 1000, 110, 900, 560 * pop(t, 0.1, 0.4))
        for i in range(n):
            k = 1 if i < n - 1 else 1.12
            label(c, "ABCDEFGHIJK"[i], 640 + 145 * (i % 6), 260 + 220 * (i // 6), 150 * k, RED if i == 10 else MINT, 1)
        c.restore()
        broke = N > self.when("d5:pay")
        man(c, 1640, 960, 1.5, "teacher", 80 if broke else 40, 14, -0.7, "angry" if N > b else "ok", N, talk=not broke)
        hx, hy = hand(1640, 960, 1.5, -1, 80)
        left = max(0, 3 - int(max(0, N - self.when("d5:pay")) / 0.4))
        for i in range(left):
            D.coin(c, 700 + 90 * i, 850, 40)
        label(c, "NO MONEY, NO L", MID, 470, 130, RED, 1, self.p("d5:k+0.75"))

    def chalk(self, c, u, t):
        N = self.now
        D.study(c, 2)
        box(c, 640, 90, 1160, 680, 0x23483C, 10)
        c.drawRect(rect(640, 90, 1160, 680), pen(WOOD, 24))
        k2 = self.q("d6:mathematics-0.6", 0.5)
        n = int(max(0, N - self.S["d6"]) * 9)
        for i, ch in enumerate("LMNOPQRSTUVWXYZ"[:n]):
            text(c, ch, 760 + 230 * (i % 5), 220 + 200 * (i // 5), 130, CREAM, (1 - k2), "cap")
        if k2 > 0:
            for s, x, y, sz in (("3x + 5 = 20", 980, 210, 90), ("a²", 1530, 220, 130), ("1 + 2 + 3 + 4 = 10", 1360, 420, 80)):
                text(c, s, x, y, sz, CREAM, k2, "cap")
            eq(c, [("√", [("2", CREAM)])], 830, 420, 130, k2, edge=False)
            c.drawPath(path([(780, 710), (980, 710), (980, 560)]), pen(YEL, 9, k2))
            c.drawCircle(1230, 630, 90, pen(MINT, 9, k2))
            c.drawRect(rect(1450, 550, 160, 160), pen(LILAC, 9, k2))
        man(c, 420, 960, 1.6, "boy" if k2 < 0.5 else "tartaglia", 14, 92 + 20 * math.sin(N * 9), 0.7, "ok", N, kid=k2 < 0.5, bush=k2)

    # ================================================== e. thirty questions
    def poster(self, c, u, t):
        N = self.now
        D.town(c, True)
        shade(c, 0.35)
        rays(c, MID, 480, 1500, N, RED, 0.18)
        k = pop(t, 0.05, 0.35)
        food = self.q("e1:prize", 0.4)
        man(c, 360, 960, 1.7, "fior", 60, 60, 0.6, "smug", N)
        man(c, 1560, 960, 1.7, "tartaglia", 14, 14, -0.6, "squint", N, folded=True)
        label(c, "ROUND ONE", MID, 120, 150, YEL, 1, k)
        label(c, "FIOR", 330, 880, 90, CREAM, 1, pop(t, 0.3, 0.3))
        label(c, "TARTAGLIA", 1610, 880, 84, CREAM, 1, pop(t, 0.4, 0.3))
        if food < 0.5:
            label(c, "VS", MID, 420, 240, RED, 1 - food * 2, pop(t, 0.5, 0.3))
            text(c, "30 PROBLEMS EACH", MID, 640, 60, CREAM, self.q("e1:thirty", 0.3) * (1 - food * 2), "cap")
        i = 0
        for row in range(5):
            for j in range(8 - row):
                q = N - (self.when("e1:prize") + 0.028 * i)
                if q > 0:
                    D.dinner(c, MID + 96 * (j - (7 - row) / 2), 890 - 96 * row - 700 * (1 - min(1, q / 0.3)) ** 2, 0.62)
                i += 1
        label(c, "30 BANQUETS", MID, 270, 80, CREAM, 1, self.p("e1:banquets"))

    def scrolls(self, c, u, t):
        N = self.now
        D.study(c, 1)
        shade(c, 0.25)
        for x, who, at, items, col in ((520, "tartaglia", "e2:mixture-0.4", ["a triangle", "some wine", "two ships", "a circle", "three heirs", "a cube"], MINT),
                                       (1400, "fior", "e2:fior-0.1", ["a cube"] * 9, RED)):
            k = self.q(at, 0.6 if who == "tartaglia" else 2.4)
            label(c, "FROM " + who.upper(), x, 80, 64, CREAM, 1, self.p(at))
            D.scroll(c, x, 140, 520, (620 if who == "tartaglia" else 800) * k)
            c.save()
            c.clipRect(rect(x - 260, 160, 520, max(0, (620 if who == "tartaglia" else 800) * k - 16)))
            for i, s in enumerate(items):
                if who == "fior":
                    label(c, "CUBE", x + 40, 215 + 88 * i, 72, RED)
                    text(c, "%d." % (i + 1), x - 150, 215 + 88 * i, 50, 0x7A5A2A, 1, "cap")
                else:
                    text(c, s, x + 40, 220 + 98 * i, 56, 0x3A2A1A, 1, "txt")
                    text(c, "%d." % (i + 1), x - 190, 220 + 98 * i, 50, 0x7A5A2A, 1, "cap")
            c.restore()
        stamp(c, "×30", 1770, 560, 150, YEL, min(1, self.p("e2:thirty")), 8)

    def trick(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x3A1F4E))
        rays(c, MID, 700, 1600, N, YEL, 0.10)
        man(c, MID, 980, 1.8, "fior", 78 + 6 * math.sin(N * 8), 78 - 6 * math.sin(N * 8), 0, "smug", N)
        k = pop(t, 0.1, 0.5)
        for i in range(7):
            a = (i - 3) * 17 * k
            r = math.radians(a)
            for side in (-1, 1):
                hx, hy = hand(MID, 980, 1.8, side, 78)
                D.cards(c, hx + 150 * math.sin(r) + side * 20, hy - 150 * math.cos(r), 1.35, a, "x³")
        text(c, "ta-da!", 440, 220, 110, CREAM, self.q("e3:trick", 0.3))

    def stuck(self, c, u, t):
        N = self.now
        D.study(c, 3)
        D.table(c, 900, 800, 900, 150)
        D.candle(c, 560, 780, 1.4, N)
        man(c, 900, 1010, 1.6, "tartaglia", 128, 128, 0.35 * math.sin(N * 2), "sad", N)
        box(c, 440, 774, 930, 40, 0x7A4B2A, 10)
        n = int(4 + t * 4)
        for i in range(min(26, n)):
            x, y = 200 + (i * 151) % 1400, 950 + (i * 37) % 60
            r = 34
            c.drawCircle(x, y, r, fill(PAPER))
            c.drawCircle(x, y, r, pen(INK, 6))
            c.drawLine(x - 14, y - 8, x + 6, y + 4, pen(0xB9AD8E, 5))
            c.drawLine(x + 12, y - 14, x - 2, y + 14, pen(0xB9AD8E, 5))
        v = (t * 1.4) % 1
        c.save()
        c.translate(lerp(900, 1300, v), 640 - 260 * math.sin(PI * v) + 300 * v)
        c.rotate(400 * v)
        c.drawCircle(0, 0, 32, fill(PAPER))
        c.drawCircle(0, 0, 32, pen(INK, 6))
        c.restore()
        a, b = self.when("e4:deadline-0.2"), self.when("e4:eight")
        d = int(round(lerp(30, 8, min(1, max(0, (N - a) / (b - a))))))
        c.save()
        c.translate(1590, 380)
        box(c, -170, -200, 340, 400, PAPER, 12)
        box(c, -170, -200, 340, 96, RED, 12)
        text(c, "DAYS LEFT", 0, -152, 46, CREAM, 1, "cap")
        text(c, str(d), 0, 52, 190 * (1.12 - 0.12 * self.p("e4:eight")), INK if d > 8 else RED, 1, "cap")
        c.restore()
        if a < N < b:
            for i in range(3):
                v = (N * 2.5 + i / 3) % 1
                D.page(c, 1590 + 260 * v, 380 - 300 * v + 200 * v * v, 300, 280, 90 * v, 1 - v)
        label(c, "?", 700, 330 + 16 * math.sin(N * 3), 150, RED, 1, self.p("e4:stuck"))
        label(c, "?", 1120, 280 + 16 * math.cos(N * 3), 200, RED, 1, self.p("e4:stuck+0.15"))

    def midnight(self, c, u, t):
        N = self.now
        D.study(c, 3)
        lit = self.q("e5:gets-0.05", 0.25)
        shade(c, 0.62 * (1 - lit))
        if lit > 0:
            glow(c, 880, 420, 1100, YEL, 0.4 * lit)
            rays(c, 880, 400, 1500, N, YEL, 0.14 * lit)
        c.save()                                                  # a clock
        c.translate(1450, 270)
        c.drawCircle(0, 0, 150, fill(PAPER))
        c.drawCircle(0, 0, 150, pen(INK, 14))
        for i in range(12):
            q = i * PI / 6
            c.drawLine(118 * math.sin(q), -118 * math.cos(q), 134 * math.sin(q), -134 * math.cos(q), pen(INK, 9))
        q = lerp(-1.2, 0, self.q("e5", 2.2))
        c.drawLine(0, 0, 100 * math.sin(q), -100 * math.cos(q), pen(INK, 11))
        c.drawLine(0, 0, 66 * math.sin(q / 12), -66 * math.cos(q / 12), pen(INK, 15))
        c.restore()
        for i in range(9):
            D.candle(c, 130 + 210 * i, 960 + 26 * (i % 2), 1.35, N, 1 if i == 4 else lit)
        D.table(c, 880, 830, 760, 120)
        man(c, 880, 1000 - 60 * abs(math.sin((N - self.when("e5:gets")) * 7)) * lit * (N > self.when("e5:gets")), 1.6, "tartaglia", lerp(128, 160, lit), lerp(128, 160, lit), 0, "ok" if lit > 0.5 else "sad", N, talk=lit > 0.5)
        D.table(c, 880, 850, 760, 120)
        tag(c, "12 FEBRUARY 1535", 420, 120, self.p("e5:twelfth-0.1"), 58)

    def unfold(self, c, u, t):
        N = self.now
        k = self.q("e6:here's-0.2", 0.8)
        if k < 1:
            D.study(c, 3)
            glow(c, 880, 420, 1100, YEL, 0.4)
            man(c, MID, 1010, 1.6, "tartaglia", 60, 60, 0, "ok", N)
        w, h = lerp(420, 2400, k), lerp(300, 1500, k)
        y = lerp(640, 540, k)
        r = rect(MID - w / 2, y - h / 2, w, h)
        c.save()
        c.clipRect(r)
        self.paper(c)
        c.restore()
        c.drawRect(r, pen(CREAM, 12, 1 - k))
        for i in range(3):                                        # folds
            c.drawLine(MID - w / 2 + w * (i + 1) / 4, y - h / 2, MID - w / 2 + w * (i + 1) / 4, y + h / 2, pen(CREAM, 4, 0.5 * (1 - k)))
        label(c, "WHY IT WORKS", MID, 480, 170, YEL, 1, self.p("e6:why-0.1"))

    def cubes(self, c, u, t):
        """The big idea, from cutting the corner to the answer: one shape all the way through."""
        N = self.now
        cut, spin = self.q("e7:cut", 1.0), self.when("e7!")
        apart = self.q("e8:falls-0.2", 0.9)
        look = self.q("e9:look-0.2", 0.7)                         # shape to the left, puzzle at the top
        two = self.q("e10", 0.7)                                  # only the two cubes are left
        back = self.q("e12!+0.4", 1.2)                            # everything flies back together
        u0 = lerp(U, U + 0.4 * math.sin((N - self.when("e10")) * 1.7), two * (1 - self.q("e12:big-0.3", 0.5)))
        v0 = lerp(VV, VV + 0.22 * math.sin((N - self.when("e10")) * 2.3), two * (1 - self.q("e12:small-0.3", 0.5)))
        yaw = 2.3 + 0.32 * math.sin((N - spin) * 1.05) * ease(N, spin, 0.4) * (1 - 0.65 * apart)
        pitch = 0.52 + 0.1 * math.sin((N - spin) * 0.8) * ease(N, spin, 0.4)
        if two < 0.98 or back > 0.02:
            hide = two * (1 - back)
            e = lerp(apart * 0.85, 0, back)
            x, cx, cy, sc = 2.0, lerp(MID, MID, look), lerp(500, 590, look), lerp(150, 116, look) * pop(t, 0.05, 0.4)
            if back > 0:
                cx, cy, sc = MID, 440, 112
            o = -U / 2
            gone = cut if back < 0.02 else 0
            whole = apart < 0.01 and back < 0.02
            cols = (YEL,) * 4 if whole else (MINT, LILAC, LILAC, LILAC)
            hi = lambda w, w2: 0.5 + 0.5 * math.sin((N - self.when(w)) * 9) if self.when(w) < N < self.when(w2) else 0
            m = mix(cols[0], 0xFFFFFF, 0.5 * hi("e9:medium", "e9:three"))
            sl = mix(cols[1], 0xFFFFFF, 0.5 * hi("e9:slabs", "e10"))
            f = (1 - back) * apart
            items = [((o - f * 0.25, o - f * 0.25, o - f * 0.25), (x, x, x), m, 0, ([], [], [])),
                     ((o + x + e, o, o), (VV, x, U), sl, 0, ([], [], [x])), ((o, o + x + e, o), (U, VV, x), sl, 0, ([x], [], [])), ((o, o, o + x + e), (x, U, VV), sl, 0, ([], [x], []))]
            if whole and cut < 0.01:
                items = [((o, o, o), (U, U, U), YEL, 0, ([], [], []))]
            if (0.01 <= cut and back < 0.02 and apart < 0.5) or back > 0.02:
                far = cut * 1.5 if back < 0.02 else (1 - back) * 1.6
                items.append(((o + x + far, o + x + far, o + x + far), (VV,) * 3, RED, 0, ([], [], [])))
            if hide < 0.98:
                shape = lambda q: D.solids(q, items, cx, cy, sc, yaw, pitch)
                if hide > 0.01:
                    c.saveLayerAlpha(None, int(255 * (1 - hide)))
                    shape(c)
                    c.restore()
                else:
                    shape(c)
            if cut > 0.5 and apart < 0.02:
                label(c, "SMALL CUBE", 1500, 300, 66, RED, 1, self.p("e7:corner"))
            label(c, "BIG CUBE", 480, 230, 76, YEL, 1, self.p("e7:cube-0.1") * (1 - self.q("e7:cut-0.2", 0.3)))
        if 0.3 < apart and look < 0.02:
            label(c, "1 CUBE", 420, 260, 84, MINT, 1, self.p("e8:medium"))
            label(c, "3 SLABS", 1530, 260, 84, LILAC, 1, self.p("e8:three"))
        if look > 0 and back < 0.5:
            eq(c, PUZ, MID, lerp(-120, 120, look), 150, 1 - ease(back, 0, 0.4))
            size = 150
            x = lambda i: MID - width(PUZ, size) / 2 + width(PUZ[:i], size) + width(PUZ[i:i + 1], size) / 2
            for w, i, col in (("medium", 0, MINT), ("slabs", 2, LILAC)):
                k = self.q("e9:" + w, 0.35) * (1 - two)
                if k > 0:
                    c.drawRoundRect(rect(x(i) - width(PUZ[i:i + 1], size) / 2 - 22, 28, width(PUZ[i:i + 1], size) + 44, 184), 26, 26, pen(col, 11, k))
        if two > 0 and back < 0.98:
            a = two * (1 - back)
            known = self.q("e12:big-0.1", 0.3), self.q("e12:small-0.1", 0.3)
            join = self.q("e12:take-0.1", 0.9)
            c.saveLayerAlpha(None, int(255 * a)) if a < 0.99 else c.save()
            hide = self.q("e11:babylon-0.5", 0.5) * (1 - self.q("e12-0.2", 0.4))
            base = 700
            for s, x, col, val, k in ((u0, 460, YEL, U, known[0]), (v0, 1370 - 230 * hide, RED, VV, known[1])):
                sc = 105
                D.solids(c, [((-s / 2, -s / 2, 0), (s, s, s), col, 0, ([], [], []))], x, base - 50, sc, 2.3, 0.5)
                if k > 0.01:
                    label(c, "%.3f…" % (math.floor(val * 1000) / 1000), x, base + 100, 96, col, k)
                else:
                    label(c, "?", x, base + 100, 120, col)
            if N < self.when("e11"):
                label(c, "BIG − SMALL = 20", 1010, 420, 62, CREAM, 1, self.p("e10:twenty-0.2"))
            if N > self.when("e10:slabs-0.3") and N < self.when("e11:babylon"):
                label(c, "SLABS THE RIGHT SIZE", MID, 890, 66, LILAC, 1, self.p("e10:slabs"))
            if hide > 0:
                bx = lerp(2200, 1640, hide)
                man(c, bx, 1000, 1.4, "babylon", 62 + 14 * math.sin(N * 10), 20, -0.6, "smug", N)
                hx, hy = hand(bx, 1000, 1.4, -1, 62)
                D.tablet(c, hx - 30, hy - 40, 1.0, -8)
            if N > self.when("e12:take"):
                text(c, "−", 915, base + 100, 130, CREAM, join, "cap")
                k = self.p("e12:two#2" if [w for w, _ in self.said["e12"]].count("two") > 1 else "e12:two")
                if k:
                    text(c, "=", 1625, base + 100, 110, CREAM, 1, "cap")
                    D.crate(c, 1760, base + 160, 1.0 * k, min(1, k), "x", "2")
            c.restore()
        if back > 0.6:
            w0 = self.q("e12!+1.4", 1.8)
            size, mid = 104, MID - 110
            w = width(ANSWER, size)
            c.save()
            c.clipRect(rect(mid - w / 2 - 30, 600, (w + 60) * w0, 260))
            eq(c, ANSWER, mid, 760, size)
            c.restore()
            c.drawCircle(mid - w / 2 + w * w0, 760, 16 * (0 < w0 < 1), fill(YEL))
            label(c, "= 2", mid + w / 2 + 130, 760, 120, MINT, 1, self.p("e12!+3.3"))
            text(c, "the recipe", MID, 90, 70, CREAM, self.q("e12!+3.4", 0.4))

    def stamps(self, c, u, t):
        N = self.now
        D.study(c, 1)
        fi = self.q("e13:fior-0.3", 0.4)
        c.save()
        c.translate(-420 * fi, 0)
        n = min(30, int(max(0, N - self.S["e13"]) * 13))
        for i in range(30):
            x, y = 770 + 150 * (i % 6), 170 + 142 * (i // 6)
            D.page(c, x, y, 128, 122, lines=4)
            if i < n:
                k = pop(N, self.S["e13"] + (i + 1) / 13, 0.18)
                c.save()
                c.translate(x, y)
                c.rotate(-14)
                c.drawRoundRect(rect(-56, -24, 112, 48), 8, 8, fill(0x1F7A55))
                text(c, "DONE", 0, 0, 36, CREAM, 1, "cap")
                c.restore()
        man(c, 390, 960, 1.5, "tartaglia", 14, 70 + 40 * abs(math.sin(N * 20)) * (n < 30), 0.7, "smug" if n == 30 else "ok", N)
        c.restore()
        label(c, "UNDER 2 HOURS", 1090 - 420 * fi, 900, 90, YEL, 1, self.p("e13:two") * (1 - fi))
        if fi > 0:
            x = lerp(2200, 1560, fi)
            box(c, x - 300, -150, 800, 1400, 0x5A2B3A, 0)
            man(c, x, 1000, 1.6, "fior", 50, 50, 0, "shock", N, lean=2 * math.sin(N * 30))
            D.page(c, x, 820, 300, 220)
            text(c, "umm...", x, 820, 58, INK)
            for i in range(5):
                v = (N * 0.9 + i / 5) % 1
                c.drawOval(rect(x - 120 + 60 * i, 330 + 260 * v, 16, 26), fill(0x9DD4F2, 1 - v))

    def no_thanks(self, c, u, t):
        N = self.now
        D.town(c)
        go = max(0, N - self.when("e14:no") - 0.1)
        for i in range(30):
            row = i % 5
            x = 960 + (i // 5) * 170 + 430 * go * (1 + 0.1 * (i % 3))
            y = 900 - 105 * row
            if x < 2200:
                c.save()
                c.translate(x, y)
                D.dinner(c, 0, 0, 0.95)
                if row == 0 and go > 0:
                    c.drawCircle(-40, 26, 16, fill(INK))
                    c.drawCircle(40, 26, 16, fill(INK))
                c.restore()
        no = self.q("e14:no-0.1", 0.25)
        end = self.q("e14:beating", 0.4)
        man(c, 560, 960, 1.7, "tartaglia", 14, lerp(lerp(14, 95, no), 62, end), lerp(0.7, 0.0, end), "smug" if end > 0.5 else "ok", N)
        bubble(c, 830, 220, 560, 170, "NO THANK YOU", self.p("e14:no") * (1 - end), 72, tail=-1)
        if end > 0:
            hx, hy = hand(560, 960, 1.7, 1, 62)
            D.roll(c, hx + 24, hy - 46, 1.3 * end, -14)

    # ================================================== f. the promise
    def cardano(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x4B2550))
        rays(c, 700, 560, 1700, N, GOLD, 0.14)
        which = sum(N > self.when("f1:" + w) for w in ("doctor", "astrologer", "gambler"))
        cheat = N > self.when("f1:slashed-0.2")
        x = 640
        man(c, x, 1000, 1.9, "cardano", 100 if which == 2 else 50, 120 if cheat else 60, 0.3 * math.sin(N * 2), "angry" if cheat else "smug", N, hat=which != 2, talk=cheat)
        label(c, "GIROLAMO", 1390, 190, 110, CREAM, 1, self.p("f1:girolamo"))
        label(c, "CARDANO", 1390, 330, 170, YEL, 1, self.p("f1:cardano"))
        for i, (w, s, col) in enumerate((("doctor", "DOCTOR", MINT), ("astrologer", "ASTROLOGER", LILAC), ("gambler", "GAMBLER", RED))):
            label(c, s, 1390, 500 + 120 * i, 88, col, 1, self.p("f1:" + w))
        if which == 2:                                            # a hat full of stars
            p = path([(x - 120, 330), (x + 120, 330), (x + 10, 40)])
            c.drawPath(p, fill(0x2B2F7A))
            c.drawPath(p, pen(INK, 10))
            for i in range(5):
                star(c, x - 50 + (i * 53) % 90 * (1 - i / 6), 300 - 45 * i, 17, YEL)
        if which == 1:
            hx, hy = hand(x, 1000, 1.9, 1, 60)
            box(c, hx - 34, hy - 130, 68, 120, 0x9DE3C4, 20)
            box(c, hx - 18, hy - 160, 36, 36, 0xB98A55, 6)
        if which == 3:
            for i in range(26):
                q = N - self.when("f1:gambler") - 0.02 * i
                if q > 0:
                    a = i * 2.4
                    r = 200 + 620 * min(q, 6) / (0.6 + min(q, 6))
                    D.cards(c, x + r * math.cos(a), 560 + r * 0.7 * math.sin(a) + 60 * math.sin(N + i), 0.9, a * 60 + 60 * N, "♦♠"[i % 2])
        stamp(c, "CHEAT!", 1390, 800, 150, RED, min(1, self.p("f1:cheating-0.1")), -8)

    def asks(self, c, u, t):
        N = self.now
        D.study(c, 0)
        k = self.q("f2:asked-0.6", 0.6)
        man(c, 560, 970, 1.6, "cardano", 14, 66 + 7 * math.sin(N * 16), 0.5, "ok", N)
        D.table(c, 900, 860, 620, 100)
        D.candle(c, 1130, 840, 1.3, N)
        n = int(3 + 10 * u)
        for i in range(n):
            D.page(c, 880 + 6 * math.sin(i * 2), 830 - 12 * i, 230, 14, 0)
        hx, hy = hand(560, 970, 1.6, 1, 66)
        D.feather(c, hx + 40, hy + 40, 0.55, 20)
        tag(c, "MY BIG BOOK OF MATHS", 640, 120, self.p("f2:big") * (1 - k), 60)
        y = lerp(1500, 450, k)
        if k > 0:
            D.page(c, 1420, y, 640, 740, 3, col=PAPER)
            for i, s in enumerate(("Dear Tartaglia,", "", "Please may I have", "your secret?", "", "Lots of love,", "Cardano")):
                text(c, s, 1420, y - 270 + 88 * i, 58, 0x3A2A5A, self.q("f2:asked-0.3", 0.4) if i < 4 else self.q("f2:it#2" if [w for w, _ in self.said["f2"]].count("it") > 1 else "f2:asked+0.3", 0.3))

    def nope(self, c, u, t):
        N = self.now
        D.town(c)
        man(c, 260, 970, 1.5, "cardano", 14, 80, 0.7, "angry" if N > self.when("f3:insults-0.5") else "ok", N)
        man(c, 1660, 970, 1.5, "tartaglia", 80, 14, -0.7, "squint", N)
        for at, sz, yy in (("f3:no", 230, 420), ("f3:still-0.1", 420, 440)):
            go, k = self.when(at), None
            q = N - go
            v = min(1, max(0, (q + 0.8) / 0.7))
            if v > 0 and (at != "f3:no" or N < self.when("f3:cardano")):
                x = lerp(420, MID, v)
                D.letter(c, x, yy + 40 - 180 * math.sin(PI * v), 1.6 if sz < 300 else 2.3, 360 * (1 - v), ribbon=False)
                if q > 0:
                    stamp(c, "NO", MID, yy, sz, RED, min(1, pop(q, 0, 0.2)), -12)
        k = self.p("f3:insults-0.2") * (1 - self.q("f3:still-0.3", 0.2))
        bubble(c, 660, 280, 620, 210, "YOU ARE VERY\nARROGANT!", k, 70, tail=-1)

    def ribbon(self, c, u, t):
        N = self.now
        D.study(c, 2)
        man(c, 1330, 970, 1.7, "tartaglia", 74, 20, lerp(-0.7, 0.6, self.q("f4:marquis", 0.4)), "smug" if N > self.when("f4:powerful") else "squint", N)
        hx, hy = hand(1330, 970, 1.7, -1, 74)
        k = pop(t, 0.1, 0.5)
        glow(c, hx - 60, hy - 60, 420, GOLD, 0.45)
        D.letter(c, lerp(-300, hx - 70, min(1, k)), hy - 60, 1.9, -8 + 4 * math.sin(N * 3), ribbon=True)
        D.page(c, 470, 640, 520, 400, -5, col=0xE9DFC0)
        D.cannon(c, 460, 640, 1.15, -25 - 20 * self.q("f4:marquis", 0.6))
        q = self.q("f4:marquis", 0.8)
        for i in range(int(16 * q)):
            v = i / 16
            c.drawCircle(600 + 260 * v, 540 - 420 * v * (1 - v) * 1.5 - 20, 6, fill(0x3A2A5A))
        bubble(c, 640, 210, 700, 210, "COME AND STAY\nIN MILAN!", self.p("f4:come") * (1 - self.q("f4:meet", 0.25)), 80, tail=-1)
        bubble(c, 850, 210, 760, 210, "MEET MY FRIEND\nTHE MARQUIS!", self.p("f4:meet+0.1"), 78, tail=1)

    def throne(self, c, u, t):
        N = self.now
        D.palace(c)
        box(c, 820, 300, 280, 520, GOLD, 30)
        box(c, 850, 340, 220, 330, 0x7A2338, 20)
        box(c, 800, 640, 320, 90, GOLD, 12)
        for k in (-1, 1):
            box(c, MID + k * 170 - 26, 560, 52, 260, GOLD, 10)
        x = lerp(-150, 480, self.q("f5", 1.4))
        out = N > self.when("f5:marquis")
        man(c, x, 970, 1.5, "tartaglia", 20, 20, 0.7, "sad" if out else "ok", N, walk=N * 9 if x < 479 else None)
        for k in (-1, 1):
            hx, hy = hand(x, 970, 1.5, k, 20)
            box(c, hx - 66, hy + 20, 132, 100, 0x8A5A34, 12)
            c.drawArc(rect(hx - 26, hy - 4, 52, 50), 180, 180, False, pen(INK, 10))
        k = self.p("f5:out-0.3")
        if k:
            c.save()
            c.translate(MID, 470)
            c.rotate(6 * math.sin(N * 3))
            c.drawLine(0, -150, -120, -60, pen(CREAM, 7))
            c.drawLine(0, -150, 120, -60, pen(CREAM, 7))
            c.scale(k, k)
            box(c, -190, -62, 380, 150, PAPER, 14)
            text(c, "BACK SOON", 0, 14, 50, INK, 1, "cap")
            c.restore()
        g = self.q("f5:town-0.1", 0.4)
        if g:
            man(c, lerp(2150, 1540, g), 970, 1.5, "cardano", 60, 30, -0.6, "smug", N)

    def promise(self, c, u, t):
        N = self.now
        D.study(c, 0)
        shade(c, 0.12)
        D.table(c, 930, 800, 420, 120)
        D.flat_book(c, 930, 774, 1.15)
        D.candle(c, 1090, 780, 1.2, N)
        up = self.p("f6:swore-0.2", 0.4)
        man(c, 640, 940, 1.5, "cardano", lerp(12, 158, up), lerp(20, 62, min(1, up)), 0.7, "smug" if N < self.when("f6:account") else "ok", N, talk=N > self.when("f6:swore"))
        man(c, 1330, 940, 1.5, "tartaglia", 14, 14, -0.8, "squint", N, folded=True)
        a = self.q("f6:never-0.2", 0.4)
        shade(c, 0.4 * a)
        rows = [("NEVER TO PUBLISH IT", "f6:never", GOLD), ("ONLY IN SECRET CODE", "f6:write-0.3", GOLD)]
        for i, (s, at, col) in enumerate(rows):
            n = int(len(s) * min(1, max(0, (N - self.when(at)) / 0.9)))
            y = 220 + 170 * i
            if n:
                f = font("cap", 124)
                x = MID - f.measureText(s) / 2
                glow(c, MID, y, 700, GOLD, 0.16)
                for j, ch in enumerate(s[:n]):
                    code = i == 1 and N > self.when("f6:code") + 0.25 + 0.03 * j
                    if code and ch != " ":
                        g, cx = "ΔΨΩΞΦΠΛΣ"[(j * 5) % 8], x + f.measureText(ch) / 2
                        gf = font("rm", 140)
                        for q in (pen(INK, 20), fill(MINT)):
                            c.drawString(g, cx - gf.measureText(g) / 2, y + 44, gf, q)
                    else:
                        label(c, ch, x + f.measureText(ch) / 2, y, 124, col)
                    x += f.measureText(ch)
        bubble(c, 420, 190, 420, 160, "I SWEAR!", self.p("f6:swore") * (1 - a), 74, tail=0.8)

    def hand_over(self, c, u, t):
        N = self.now
        D.study(c, 0)
        k = self.q("f7:handed-0.2", 0.7)
        man(c, 560, 970, 1.7, "cardano", 20, lerp(20, 80, k), 0.8, "shock" if N > self.when("f7:poem") else "smug", N)
        man(c, 1400, 970, 1.7, "tartaglia", lerp(14, 80, k), 14, -0.7, "sad", N)
        x, y = lerp(1330, 990, k), lerp(800, 560, k)
        glow(c, x, y, 360, YEL, 0.5)
        c.save()
        c.translate(x, y)
        c.rotate(-14)
        box(c, -150, -34, 300, 68, 0xF3E3B8, 30)
        box(c, -22, -40, 44, 80, RED, 6)
        c.restore()
        label(c, "TOP SECRET", MID, 160, 130, YEL, 1, self.p("f7:secret") * (1 - self.q("f7:poem-0.3", 0.2)))
        q = self.p("f7:poem-0.1")
        label(c, "A POEM?", MID, 160, 170, LILAC, 1, q)
        if q:
            for i in range(8):
                v = (N * 0.5 + i / 8) % 1
                xx, yy = 300 + 190 * i, 520 - 330 * v
                c.drawOval(rect(xx - 20, yy - 14, 40, 28), fill((YEL, MINT, RED)[i % 3], math.sin(PI * v)))
                c.drawLine(xx + 17, yy, xx + 17, yy - 80, pen((YEL, MINT, RED)[i % 3], 8, math.sin(PI * v)))

    def poem(self, c, u, t):
        N = self.now
        D.study(c, 0)
        shade(c, 0.35)
        k = self.q("f8-0.1", 1.3)
        turn = self.q("f8!+0.5", 0.6)
        man(c, 300, 970, 1.5, "cardano", 14, 60 + 16 * math.sin(N * 9), 0.7, "shock", N, down=1)
        lines = ["Quando chel cubo", "con le cose appresso", "se agguaglia à qualche", "numero discreto,", "trovan dui altri", "differenti in esso..."]
        D.scroll(c, 1130, 40, 1080, 1300 * k)
        c.save()
        c.clipRect(rect(560, 60, 1140, 1240 * k))
        maths = [None, ("CUBE + 6 STICKS", 0x1F8F6A), None, ("= 20", 0xB0720A), None, ("BIG − SMALL = 20", 0xB8283A)]
        for i, s in enumerate(lines):
            q = ease(N, self.when("f8!") + 0.7 + 0.42 * i, 0.4)
            y = 150 + 112 * i
            text(c, s, 1130, y, 70, 0x3A2A1A, 1 - 0.93 * q, "txt")
            if maths[i] and q > 0:
                text(c, maths[i][0], 1130, y - 50, 92 * (0.8 + 0.2 * q), maths[i][1], q, "cap")
        for i in range(19):
            c.drawLine(800, 850 + 60 * i, 1460 - 90 * (i % 3), 850 + 60 * i, pen(0xA98A58, 9, 0.7))
        c.restore()
        n = min(25, int(max(0, N - self.S["f8"]) * 25 / max(0.4, self.when("f8:lines") - self.S["f8"] + 0.3)))
        if n and turn < 0.99:
            label(c, "%d LINES" % n, 300, 180, 84, YEL, 1 - turn)
        label(c, "IT RHYMES!", 310, 290, 74, RED, 1, self.p("f8:rhymes") * (1 - turn))

    # ================================================== g. the loophole
    def sweeper(self, c, u, t):
        N = self.now
        D.study(c, 1)
        box(c, 1050, 130, 720, 480, 0x23483C, 10)
        c.drawRect(rect(1050, 130, 720, 480), pen(WOOD, 24))
        fix = self.q("g1:fourteen-0.2", 0.3)
        text(c, "12 × 12 =", 1310, 290, 100, CREAM, 1, "cap")
        text(c, "142", 1650, 290, 100, CREAM if not fix else RED, 1 - fix, "cap")
        text(c, "144", 1650, 290, 100, MINT, self.q("g1:fourteen+0.2", 0.25), "cap")
        text(c, "x³ + 6x = 20", 1410, 460, 96, CREAM, 1, "cap")
        a, b = self.when("g1:fourteen-0.6"), self.when("g1:genius-0.4")
        write = a < N < b
        x = lerp(560, 1250, ease(N, a - 0.8, 0.8)) if N < b else lerp(1250, 1500, ease(N, b, 1.4))
        sw = math.sin(N * 7)
        man(c, x, 970, 1.35, "ferrari", 40 + 12 * sw if not write else 14, 40 - 12 * sw if not write else 130 + 8 * math.sin(N * 20), 0.6, "smug" if N > b else "ok", N, kid=True, walk=N * 7 if not write else None)
        if not write:
            hx, hy = x + 26 + 40 * sw, 760
            c.drawLine(hx, hy - 160, hx + 70 * sw, 960, pen(INK, 20))
            c.drawLine(hx, hy - 160, hx + 70 * sw, 960, pen(WOOD, 11))
            c.drawPath(path([(hx + 70 * sw - 20, 940), (hx + 70 * sw + 20, 940), (hx + 70 * sw + 60, 1010), (hx + 70 * sw - 60, 1010)]), fill(0xD9B36C))
            c.drawPath(path([(hx + 70 * sw - 20, 940), (hx + 70 * sw + 20, 940), (hx + 70 * sw + 60, 1010), (hx + 70 * sw - 60, 1010)]), pen(INK, 6))
        tag(c, "LODOVICO FERRARI, 14", 470, 130, self.p("g1:ferrari"), 58)
        gz = N > self.when("g1:genius")
        man(c, 180, 990, 1.5, "cardano", 20, 20, 0.7, "shock" if N > a else "ok", N)
        if gz:
            label(c, "GENIUS", 900, 700, 150, YEL, 1, self.p("g1:genius"))

    def fourth(self, c, u, t):
        N = self.now
        D.dark(c)
        w = self.q("g2:power-0.3", 0.9)
        glow(c, 1130, 480, 620, LILAC, 0.25 * w)
        D.tesseract(c, 1130, 480, 230, N * (0.6 + 0.4 * w), 1, w)
        label(c, "x³", 1620, 200, 150, MINT, 1 - w, self.p("g2:cubed-0.3")) if w < 0.99 else None
        label(c, "x⁴", 1640, 200, 210, YEL, 1, self.p("g2:four")) if N > self.when("g2:four") else None
        man(c, 330, 980, 1.7, "ferrari", 14, lerp(60, 120, w), 0.7, "smug" if w > 0.8 else "ok", N)
        tag(c, "AGE 18", 330, 160, self.p("g2:eighteen"), 80)
        label(c, "IMPOSSIBLE", 1130, 850, 100, RED, 1, self.p("g2:impossible") * (1 - self.q("g2:power", 0.3)))
        stamp(c, "SOLVED", 1130, 820, 130, MINT, min(1, self.p("g2:four+0.35")), -6)

    def chained(self, c, u, t):
        N = self.now
        D.town(c, True)
        shade(c, 0.25)
        for i in range(3):
            box(c, 120 - 60 * i, 780 + 80 * i, 620 + 120 * i, 90, 0x8C88A8, 6)
        man(c, 430, 880, 1.45, "ferrari", 128, 128, 0.2 * math.sin(N), "sad", N)
        k = pop(t, 0.1, 0.4)
        c.save()
        c.translate(1330, 460)
        c.scale(k, k)
        D.page(c, -190, 0, 420, 560, -5, col=PAPER)
        text(c, "x⁴", -200, -150, 130, 0x3A2A5A, 1, "cap")
        for i in range(4):
            c.drawLine(-340, -30 + 60 * i, -70 - 30 * (i % 2), -36 + 60 * i, pen(0xB9AD8E, 9))
        text(c, "by Ferrari", -190, 230, 46, 0x3A2A5A)
        D.page(c, 260, 20, 400, 540, 5, col=0xF3E3B8)
        for i, s in enumerate(("I SWEAR", "NEVER", "TO TELL")):
            text(c, s, 260, -130 + 100 * i, 70, 0x8A5A10, 1, "cap")
        q = self.q("g3:tartaglia's-0.2", 0.5)
        if q:
            D.chain(c, -430, -250, lerp(-430, 500, q), lerp(-250, 290, q), 0)
            D.chain(c, 500, -230, lerp(500, -430, q), lerp(-230, 270, q), 0)
        s = self.p("g3:publish-0.1")
        if s:
            D.padlock(c, 36, 10, 1.7 * s)
        c.restore()
        label(c, "SO CLOSE", 1330, 860, 100, RED, 1, self.p("g3:breaking"))

    def dusty(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x3A2A2E))
        for i in range(3):
            D.shelf(c, -100, 330 + 330 * i, 2200, 3 + 7 * i)
        shade(c, 0.45)
        k = self.p("g4:shown-0.2", 0.6)
        tag(c, "BOLOGNA, 1543", 360, 110, self.p("g4:fifteen+0.1"), 64)
        g = 1 - self.q("g4:shown-0.3", 0.4)
        if g > 0:
            x = lerp(-250, 760, self.q("g4", 1.8))
            man(c, x, 980, 1.5, "cardano", 30, 90, 0.7, "ok", N, walk=N * 8, a=g)
            man(c, x - 330, 980, 1.4, "ferrari", 30, 30, 0.7, "ok", N, walk=N * 8 + 1, a=g)
        if k > 0:
            glow(c, MID, 500, 760, GOLD, 0.35)
            c.save()
            c.translate(MID, 480)
            c.scale(k, k)
            D.tome(c, 0, 0, 1.3, ["DEL", "FERRO"], "", -3, 0x34456E)
            w = self.q("g4:belonged", 1.0)
            if w < 1:                                             # dust, wiped off from left to right
                c.save()
                c.rotate(-3)
                c.clipRect(rect(-280 + 560 * w, -380, 600, 800))
                box(c, -278, -364, 543, 715, 0x8C8478, 14)
                c.restore()
                for i in range(12):
                    v = (N * 1.3 + i / 12) % 1
                    if w > 0:
                        c.drawCircle(-280 + 560 * w + 120 * v, -200 + (i * 71) % 500 - 90 * v, 16 + 22 * v, fill(0xB9AFA0, 0.6 * (1 - v)))
                if w > 0:
                    box(c, -330 + 560 * w, -40 + 60 * math.sin(w * 12), 120, 130, D.SKIN, 40)
            c.restore()

    def faces(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x1A1428))
        glow(c, MID, 900, 1000, YEL, 0.75 + 0.08 * math.sin(N * 3))
        turn = self.q("g5:found-0.1", 0.8)
        for x, who, k in ((560, "cardano", 1), (1360, "ferrari", -1)):
            c.save()
            c.translate(x, 740)
            c.scale(4.0, 4.0)
            box(c, -96, -4, 192, 160, D.LOOKS[who][0], 20)
            c.rotate(k * 3 * turn)
            D.face(c, who, k * lerp(0.35, 1.4, turn), "shock", N, x, down=1 - turn)
            c.restore()
        c.save()
        c.translate(MID, 880)
        for k in (-1, 1):
            D.page(c, k * 250, 0, 480, 190, k * 5, lines=0)
        c.restore()
        eq(c, PUZ, MID, 850, 96, self.q("g5:same", 0.3))
        label(c, "30 YEARS EARLIER", MID, 100, 90, YEL, 1, self.p("g5:long"))

    def loophole(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x2A2348))
        D.page(c, MID, 440, 1500, 640, 0, col=0xF3E3B8)
        text(c, "I promise never to publish", MID, 260, 86, 0x5A3A1A)
        hole = self.q("g6:nobody-0.3", 0.6)
        text(c, "TARTAGLIA'S", MID, 420, 150, 0xA3213F, 1, "cap")
        text(c, "method.", MID, 580, 86, 0x5A3A1A)
        look = self.q("g6:tartaglia's-0.6", 0.5) * (1 - hole)
        if look > 0.01:                                           # a magnifying glass
            x, y = lerp(1900, 990 + 330 * math.sin((N - self.when("g6:tartaglia's")) * 1.4), look), 420
            c.save()
            cp = skia.Path()
            cp.addCircle(x, y, 190)
            c.clipPath(cp, skia.ClipOp.kIntersect, True)
            c.drawPaint(fill(0xFFF3CE))
            c.translate(x, y)
            c.scale(1.5, 1.5)
            c.translate(-x, -y)
            text(c, "TARTAGLIA'S", MID, 420, 150, 0xA3213F, 1, "cap")
            c.restore()
            c.drawCircle(x, y, 190, pen(INK, 36))
            c.drawCircle(x, y, 190, pen(GOLD, 20))
            c.drawLine(x + 140, y + 140, x + 300, y + 300, pen(INK, 58))
            c.drawLine(x + 140, y + 140, x + 300, y + 300, pen(WOOD, 40))
        if hole > 0:
            c.save()
            cp = skia.Path()
            hx, hy, hr = 1450, 600, 250 * pop(N, self.when("g6:nobody-0.3"), 0.5)
            pts = [(hx + hr * (1 + 0.09 * math.sin(i * 2.7)) * math.cos(i * PI / 12), hy + hr * (1 + 0.09 * math.cos(i * 3.9)) * math.sin(i * PI / 12)) for i in range(24)]
            c.drawPath(path(pts), fill(0x12102A))
            c.drawPath(path(pts), pen(0x8A5A34, 10))
            c.restore()
            out = pop(N, self.when("g6:anything-0.2"), 0.6)
            if out > 0:
                c.save()
                low = path(pts[:13] + [(hx - hr, -300), (hx + hr, -300)])
                c.clipPath(low, skia.ClipOp.kIntersect, True)
                man(c, hx, 850 + 300 * (1 - out) + 100, 1.25, "cardano", 150, 150, -0.3, "smug", N)
                c.restore()
            label(c, "LOOPHOLE!", 560, 850, 140, YEL, 1, self.p("g6:ferro's-0.4" if any(w == "ferro's" for w, _ in self.said["g6"]) else "g6:anything+0.4"))

    def printing(self, c, u, t):
        N = self.now
        D.shop(c)
        beat = (N * 2.2) % 1
        down = math.sin(PI * min(1, beat * 1.8)) ** 2
        D.press(c, 560, 940, 1.35, down)
        n = int(t * 5)
        for i in range(max(0, n - 26), n + 1):
            v = min(1, max(0, (t * 5 - i) / 3))
            x, y = lerp(760, 1080 + (i * 173) % 700, v), lerp(700, 930 - 44 * (i // 7) - (i % 3) * 6, v) - 320 * math.sin(PI * v)
            D.flat_book(c, x, y, 0.8, (0x7B2D5B, 0xA3423F, 0x3F6FA3)[i % 3])
        k = self.p("g7:great-0.1", 0.4)
        if k:
            rays(c, 1330, 440, 700, N, GOLD, 0.2)
            D.tome(c, 1330, 430, 1.0 * k, ["THE", "GREAT", "ART"], "1545", 3)
        man(c, 1720, 970, 1.3, "cardano", 120, 120, -0.4, "smug", N) if N > self.when("g7:fourth") else None

    def credit(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x5A3A5E))
        k = 1 + 1.5 * self.q("g8:tartaglia-0.1", 0.9)
        c.save()
        c.translate(MID, 520)
        c.scale(k, k)
        c.translate(-MID - 250 * (k - 1) / 1.5, -520 - 235 * (k - 1) / 1.5)
        for s in (-1, 1):
            D.page(c, MID + s * 370, 480, 720, 860, 0)
            for i in range(11 if s < 0 else 10):
                c.drawLine(MID + s * 370 - 270, 140 + 66 * i, MID + s * 370 + 270 - 70 * (i % 3), 140 + 66 * i, pen(0xB9AD8E, 9))
        text(c, "Thanks, Tartaglia!", MID + 370, 830, 42, 0xA3213F)
        c.restore()

    def stare(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(mix(0x3A2A4E, 0x8A1F1F, ease(u, 0.2, 0.8))))
        z = 3.6 + 0.7 * u
        c.save()
        c.translate(MID, 700)
        c.scale(z, z)
        box(c, -96, -4, 192, 200, D.LOOKS["tartaglia"][0], 20)
        D.face(c, "tartaglia", 0, "angry", 0.0, 0, smoke=ease(u, 0.25, 0.4))
        c.restore()
        if u > 0.3:
            glow(c, MID, 850, 330, 0xFF6A20, 0.35 * ease(u, 0.3, 0.4) * (0.8 + 0.2 * math.sin(N * 17)))

    # ================================================== h. the showdown
    def round_two(self, c, u, t):
        N = self.now
        D.shop(c)
        beat = (N * 3.0) % 1
        down = math.sin(PI * min(1, beat * 1.8)) ** 2
        c.translate(0, 7 * (down > 0.9))
        D.press(c, 1250, 950, 1.45, down)
        man(c, 640, 980, 1.6, "tartaglia", 14, 70 + 30 * down, 0.7, "angry", N, smoke=0.5)
        label(c, "ROUND TWO", MID, 130, 170, YEL, 1, pop(t, 0.05, 0.35))
        for i in range(12):
            v = (t * 0.7 + i / 12) % 1
            D.page(c, 1450 + 500 * v, 780 - 700 * math.sin(PI * v * 0.8), 130, 160, 300 * v, 1, lines=5)
        stamp(c, "HE BROKE HIS PROMISE!", 900, 760, 88, RED, min(1, self.p("h1:broken")), -5)

    def door(self, c, u, t):
        N = self.now
        D.town(c)
        c.drawRect(rect(1000, 60, 760, 820), fill(0xC97864))
        c.drawRect(rect(1000, 60, 760, 820), pen(INK, 9))
        op = self.q("h2:ferrari-0.35", 0.3)
        label(c, "CARDANO'S HOUSE", 1380, 160, 62, CREAM)
        c.drawRect(rect(1210, 260, 340, 620), fill(0x2A1A24))
        if op > 0:
            man(c, 1380, 940 + 30 * op, 1.4 + 0.12 * op, "ferrari", 66, 66, -0.7, "smug", N)
        dw = 340 * (1 - 0.86 * op)
        box(c, 1210, 260, dw, 620, 0x6B4326, 6)
        if op < 0.5:
            c.drawCircle(1500, 590, 16, fill(GOLD))
            box(c, 1300, 360, 160, 90, 0x5A3520, 6)
        man(c, 560, 970, 1.6, "tartaglia", 20, 118 + 26 * math.sin(N * 15) * (op < 0.5), 0.7, "shock" if op > 0.8 else "angry", N, talk=op < 0.3)
        bubble(c, 720, 200, 480, 180, "CARDANO!!", self.p("h2:fight") * (1 - op), 84, tail=-1)
        k = self.q("h2:didn't", 0.3) * (1 - self.q("h2:ferrari-0.4", 0.2))
        text(c, "...", 1380, 640, 140, CREAM, k, "cap")

    def pamphlets(self, c, u, t):
        N = self.now
        D.town(c)
        sn = self.q("h3:snake-0.15", 0.15) * (1 - self.q("h3!+0.1", 0.3))
        man(c, 330, 970, 1.6, "tartaglia", 14, 95 + 40 * math.sin(N * 12), 0.6, "angry", N, talk=True, head=(lambda q: D.snake_head(q, N)) if sn > 0.5 else None)
        man(c, 1590, 970, 1.6, "ferrari", 95 + 40 * math.cos(N * 12), 14, -0.6, "angry", N, talk=True)
        for i in range(14):
            d = 1 if i % 2 else -1
            v = (t * 0.8 + i / 14 * 2) % 2 / 2 * 1.15
            if v < 1:
                x = MID - d * 560 + d * 1120 * v
                y = 640 - 360 * math.sin(PI * v) + (i * 41) % 130 - 60
                D.page(c, x, y, 130, 164, 260 * v * d, lines=6)
        for i in range(4):
            v = (t * 1.7 + i / 4) % 1
            x = 470 if i % 2 else 1450
            c.drawCircle(x, 640, 60 * v, pen(YEL, 10, 1 - v))
        text(c, "12 printed letters, February 1547 to July 1548", MID, 130, 54, INK, self.q("h3:eighteen", 0.3) * (1 - self.q("h3:tartaglia-0.3", 0.3)))
        bubble(c, 1230, 220, 700, 210, "YOU HAVE THE HEAD\nOF A SNAKE!", self.p("h3:head-0.2"), 66, tail=1)

    def barber(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x8FC7D1))
        for i in range(-2, 22):
            c.drawRect(rect(i * 110, -200, 55, 1100), fill(0xA6D7DE))
        c.drawRect(rect(-200, 880, 2400, 400), fill(0x6A5140))
        sc = math.sin(N * 13)
        man(c, 960, 960, 1.6, "tartaglia", 52 + 10 * sc, 52 - 10 * sc, 0.2 * math.sin(N * 3), "smug", N, talk=True)
        box(c, 850, 560, 220, 330, 0xFFFFFF, 16)                  # apron
        for i in range(3):
            c.drawLine(870 + 80 * i, 570, 870 + 80 * i, 880, pen(0xD94A3D, 12))
        for x, who, k in ((640, "cardano", 1), (1280, "ferrari", -1)):
            c.save()
            c.translate(x, 820)
            c.scale(1.9, 1.9)
            c.rotate(k * 10 + 4 * sc)
            D.face(c, who, k * 0.4, "shock", N, x, hat=False)
            for i in range(9):
                c.drawCircle(-60 + 15 * i, -122 - 24 * math.sin(i * PI / 8) + 4 * math.sin(N * 9 + i), 25, pen(INK, 6))
            for i in range(9):
                c.drawCircle(-60 + 15 * i, -122 - 24 * math.sin(i * PI / 8) + 4 * math.sin(N * 9 + i), 25, fill(0xFFFFFF))
            c.restore()
        p = path([(360, 790), (1560, 790), (1470, 1130), (450, 1130)])
        c.drawPath(p, fill(0x9A6B42))
        c.drawPath(p, pen(INK, 12))
        for yy in (860, 1040):
            c.drawLine(380 + (yy - 790) * 0.26, yy, 1540 - (yy - 790) * 0.26, yy, pen(D.IRON, 24))
        for i in range(24):
            v = (N * 0.4 + i / 24) % 1
            c.drawCircle(400 + (i * 157) % 1150 + 14 * math.sin(N * 3 + i), 790 - 640 * v, 14 + (i * 7) % 22, pen(0xFFFFFF, 6, 0.9 * (1 - v)))
        label(c, "TWO FOR ONE!", MID, 130, 130, RED, 1, self.p("h4:once"))

    def church(self, c, u, t):
        N = self.now
        D.nave(c)
        man(c, MID, 760, 0.95, "governor", 24, 24, 0, "ok", N, a=self.q("h5:governor-0.4", 0.4))
        show = min(1, max(0, (N - self.when("h5:crowd") + 0.6) / 1.1))
        show = max(show, 0.3 * self.q("h5:church", 0.6))
        for r, (y, s) in enumerate(((840, 0.72), (940, 0.9), (1060, 1.1))):
            for x0, x1 in ((-40, 620), (1300, 1960)):
                crowd(c, y, s, N, x0, x1, 5, r + (x0 > 0), show=show * 1.2 - 0.1 * r)
        if N < self.when("h5:church"):
            shade(c, 0.3)
            for k in (-1, 1):                                     # bells
                c.save()
                c.translate(MID + k * 260, 40)
                c.rotate(24 * math.sin(N * 5 + (k > 0)))
                p = skia.Path()
                p.moveTo(-40, 60)
                p.cubicTo(-50, 220, -100, 250, -130, 300)
                p.lineTo(130, 300)
                p.cubicTo(100, 250, 50, 220, 40, 60)
                p.close()
                c.drawCircle(0, 310, 30, fill(INK))
                c.drawPath(p, fill(GOLD))
                c.drawPath(p, pen(INK, 11))
                c.restore()
        tag(c, "10 AUGUST 1548", MID, 460, self.p("h5:tenth-0.1") * (1 - self.q("h5:church", 0.3)), 100)
        k = self.p("h5:governor") if N > self.when("h5:governor") else 0
        if k:
            label(c, "THE GOVERNOR OF MILAN", MID, 330 - 40, 66, CREAM, 1, k)

    def face_off(self, c, u, t):
        N = self.now
        D.nave(c)
        crowd(c, 850, 0.7, 0 if N > self.when("h6!") + 0.4 else N, -40, 1960, 14, 1, show=2)
        shade(c, 0.22)
        hush = self.q("h6!+0.3", 1.2)
        z = 1 + 0.10 * hush
        c.translate(MID, 600)
        c.scale(z, z)
        c.translate(-MID, -600)
        a, b = self.q("h6-0.2", 1.6), self.q("h6:other-0.3", 1.4)
        man(c, lerp(-200, 520, a), 1000, 1.55, "tartaglia", 20, 20, 0.7, "angry", N, walk=N * 7 if a < 1 else None)
        man(c, lerp(2120, 1400, b), 1000, 1.55, "ferrari", 20, 20, -0.7, "smug", N, walk=N * 7 if b < 1 else None)
        show = 1 - hush
        label(c, "TARTAGLIA", 480, 130, 92, CREAM, show, self.p("h6:man"))
        tag(c, "about 48, far from calm", 480, 235, self.p("h6:late") * show, 46)
        label(c, "FERRARI", 1440, 130, 92, CREAM, show, self.p("h6:other"))
        tag(c, "26, home crowd", 1440, 235, self.p("h6:home") * show, 46)
        k = pop(N, self.when("h6!+2.6"), 0.25) * (1 - ease(N, self.when("h6!+3.7"), 0.3))
        bubble(c, 1130, 430, 300, 120, "*cough*", k, 56, tail=-1)

    def supper(self, c, u, t):
        N = self.now
        sun = self.q("h7:argued-0.3", 2.6)
        D.nave(c)
        c.drawCircle(1610, lerp(200, 640, sun), 74, fill(mix(0xFFD35A, 0xFF6A3A, sun)))
        shade(c, 0.42 * sun, 0x2A1238)
        man(c, 660, 980, 1.7, "tartaglia", 14 + 40 * (u > 0.35), 80, 0.4, "sad" if u > 0.6 else "angry", N, talk=N > self.when("h7:tartaglia"))
        man(c, 1330, 980, 1.7, "ferrari", 70 + 14 * math.sin(N * 6), 20, -0.6, "angry", N, talk=sun > 0)
        crowd(c, 1090, 0.95, N, -60, 1980, 11, 3, mood="angry", cheer=0.35 * self.q("h7:tartaglia", 0.3))
        q = self.p("h7:tartaglia") if N > self.when("h7:tartaglia") else 0
        if q and sun < 0.6:
            sq = 1 - 0.75 * self.q("h7:never-0.2", 0.5)
            bubble(c, 700, 220, 620 * max(0.5, sq), 220 * sq, "MY POINT IS" if sq > 0.8 else "MY P-", q, 80 * sq, tail=0.6)
            for i, (x, y) in enumerate(((300, 330), (1020, 340), (1300, 130), (340, 150))):
                label(c, ("BOO!", "BLAH!", "SIT DOWN!", "BLAH!")[i], x, y, 76, RED, 1, pop(N, self.when("h7:never-0.2") + 0.18 * i, 0.25))
        tag(c, "NO OFFICIAL RECORD", MID, 130, self.p("h7:no") * (1 - self.q("h7:tartaglia-0.2", 0.2)), 80)
        text(c, "still arguing...", 1000, 180, 80, CREAM, self.q("h7:single", 0.4))

    def gone(self, c, u, t):
        N = self.now
        k = self.q("h8:contest-0.3", 0.5)
        if k < 1:
            D.nave(c)
            crowd(c, 850, 0.7, N, -40, 1960, 14, 1, mood="shock", show=2)
            man(c, 1400, 1000, 1.7, "ferrari", 30, 30, -0.7, "shock", N)
            glow(c, 560, 940, 330, CREAM, 0.35)
            D.feather(c, 520, 960, 0.75, 74)
            label(c, "?", 560, 520, 220, YEL, 1, pop(t, 0.2, 0.4))
        if k > 0:
            c.saveLayerAlpha(None, int(255 * k))
            c.drawRect(rect(-200, -200, 2400, 1500), fill(0x141C40))
            for i in range(80):
                c.drawCircle((i * 379) % 1960, (i * 211) % 620, 2 + i % 3, fill(CREAM, 0.5 + 0.3 * math.sin(N * 2 + i)))
            glow(c, 1400, 240, 420, 0xFFF1C4, 0.4)
            c.drawCircle(1400, 240, 110, fill(0xFFF1C4))
            hill = skia.Path()
            hill.moveTo(-200, 760)
            hill.cubicTo(400, 560, 900, 820, 1400, 660)
            hill.quadTo(1800, 560, 2200, 700)
            hill.lineTo(2200, 1300)
            hill.lineTo(-200, 1300)
            c.drawPath(hill, fill(0x25315F))
            road = path([(700, 1200), (1200, 1200), (1010, 860), (1090, 720), (1070, 716), (960, 850)])
            c.drawPath(road, fill(0x5A6490))
            s = lerp(0.62, 0.2, u)
            man(c, lerp(960, 1070, u), lerp(1000, 740, u), s, "tartaglia", 20, 20, 0, "sad", N, walk=N * 6, lean=3 * math.sin(N * 3))
            c.restore()

    def offers(self, c, u, t):
        N = self.now
        D.town(c)
        rays(c, MID, 560, 1600, N, YEL, 0.2)
        confetti(c, N, 0.9)
        man(c, MID, 980, 1.8, "ferrari", 150 + 8 * math.sin(N * 6), 150 - 8 * math.sin(N * 6), 0.2 * math.sin(N * 3), "ok", N, talk=True)
        a = self.when("h9:job")
        if N > a:
            for i in range(26):
                v = ((N - a) * 0.75 + i / 26 * 1.0) % 1
                if N - a > i * 0.05:
                    D.letter(c, (i * 331) % 1800 + 60, -120 + 1250 * v, 0.85, 40 * math.sin(N * 2 + i))
        k = self.p("h9:emperor-0.2", 0.5)
        if k:
            c.save()
            c.translate(1500, 400)
            c.scale(k, k)
            glow(c, 0, 0, 380, GOLD, 0.6)
            D.letter(c, 0, 0, 2.6, -5, GOLD, True)
            p = path([(-110, -150), (-130, -290), (-60, -220), (0, -320), (60, -220), (130, -290), (110, -150)])
            c.drawPath(p, fill(GOLD))
            c.drawPath(p, pen(INK, 11))
            c.restore()
        label(c, "WINNER", 480, 160, 150, YEL, 1, self.p("h9:win") if any(w == "win" for w, _ in self.said["h9"]) else 1)

    def textbook(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x2F4F6F))
        D.page(c, MID, 480, 1420, 820, -1)
        text(c, "Chapter 7: Cubics", 620, 170, 56, 0x6B7390)
        rub = max(0, N - self.when("h10:cardano's") - 0.5)
        text(c, "CARDANO'S FORMULA", MID, 320, 104, INK, self.q("h10:cardano's-0.1", 0.25), "cap")
        c.save()
        dark = [("x = ", INK), ("∛", [("√", [("(q÷2)^2+(p÷3)^3", INK)]), ("+q÷2", INK)]), (" − ", INK), ("∛", [("√", [("(q÷2)^2+(p÷3)^3", INK)]), ("−q÷2", INK)])]
        c.translate(MID, 560)
        self.ink_eq(c, dark, fit(dark, 1300))
        c.restore()
        text(c, "for   x³ + px = q", MID, 730, 60, 0x6B7390)
        g = self.q("h10:usually", 0.8)
        x = 1480
        man(c, x, 1120 - 40 * math.sin(N * 2) + 200 * (1 - g), 1.7, "tartaglia", 118 + 16 * math.sin(N * 22) * (rub > 0), 20, -0.7, "angry", N, a=0.62 * g)
        hx, hy = hand(x, 1120 - 40 * math.sin(N * 2), 1.7, -1, 118 + 16 * math.sin(N * 22) * (rub > 0))
        if g > 0.5:
            box(c, hx - 46, hy - 40, 92, 56, 0xF29CB0, 12, 0.9)

    @staticmethod
    def ink_eq(c, items, size):
        """Dark maths on pale paper."""
        def go(items, x):
            for s, q in items:
                if s in ("√", "∛"):
                    d, w = deep(q), width(q, size)
                    top, x0 = -size * (0.56 + 0.15 * d), x + size * 0.46
                    p = skia.Path()
                    for i, pt in enumerate(((x + size * 0.02, size * 0.05), (x + size * 0.14, -size * 0.04), (x + size * 0.28, size * 0.36), (x0, top), (x0 + w + size * 0.16, top))):
                        p.lineTo(*pt) if i else p.moveTo(*pt)
                    c.drawPath(p, pen(INK, size * 0.06))
                    if s == "∛":
                        c.drawString("3", x - size * 0.02, -size * 0.18, font("rm", size * 0.42), fill(INK))
                    go(q, x0 + size * 0.06)
                    x += w + size * 0.72
                else:
                    _row(c, [(s, q)], x, 0, size, 1, True, INK)
                    x += width([(s, q)], size)
        go(items, -width(items, size) / 2)

    # ================================================== i. the impossible number
    def behind(self, c, u, t):
        N = self.now
        D.dark(c)
        k = self.q("i1:secret-0.2", 1.4)
        glow(c, MID, 480, 900, LILAC, 0.55 * k * (0.85 + 0.15 * math.sin(N * 4)))
        if k > 0:
            D.root_man(c, 1000, lerp(520, 270, k), 1.1, N, a=0.55 * k)
        eq(c, FULL, MID, 560, fit(FULL, 1700), 1, pop(t, 0.05, 0.5))

    def try_this(self, c, u, t):
        N = self.now
        P2 = [("x^3", MINT), (" = ", CREAM), ("15x", LILAC), (" + ", CREAM), ("4", YEL)]
        eq(c, P2, MID, 200, 200, 1, pop(t, 0.05, 0.4))
        k = self.p("i2+0.3") * lerp(1.5, 1.25, self.q("i2:answer-0.3", 0.4))
        if k:
            D.crate(c, lerp(MID, 330, self.q("i2:answer-0.3", 0.4)), 860, k, self.q("i2:four#2" if [w for w, _ in self.said["i2"]].count("four") > 1 else "i2:answer", 0.3), "x", "4")
        q = self.p("i2:sixtyfour-0.1")
        if q:
            label(c, "4×4×4 = 64", 1130, 500, 110, MINT, 1, q)
            label(c, "15×4 + 4 = 64", 1130, 680, 110, YEL, 1, self.p("i2:both-0.2"))
            r = self.p("i2:sides-0.1")
            if r:
                p = path([(1610, 590), (1660, 650), (1770, 500)], False)
                c.save()
                c.translate(1690, 580)
                c.scale(r, r)
                c.translate(-1690, -580)
                c.drawPath(p, pen(INK, 56))
                c.drawPath(p, pen(MINT, 36))
                c.restore()

    def alarm(self, c, u, t):
        N = self.now
        D.study(c, 1)
        al = self.q("i3:square-0.3", 0.3)
        shade(c, 0.3 * al, 0x7A0F1A)
        turn = max(0, min(N, self.when("i3:square")) - self.when("i3:recipe") + 0.3) * 6
        D.machine(c, 760, 940, 1.7, N, turn, smoke=0.7 * al, alarm=al, slot="!!!" if al else "4?", shake=self.q("i3:recipe-0.2", 0.3) * (1 - 0.6 * al))
        for i, s in enumerate(("15", "4")):
            v = min(1, max(0, (N - self.when("i3:put") - 0.3 * i) / 0.7))
            if 0 < v < 1:
                label(c, s, lerp(400 + 200 * i, 760, v), 60 + 220 * v * v, 120, (LILAC, YEL)[i], 1, 1 - 0.4 * v)
        k = self.q("i3:square-0.1", 0.7)
        if k > 0:
            x, y = lerp(1250, 1500, k), lerp(760, 340, k) - 120 * math.sin(PI * k)
            c.save()
            c.translate(x, y)
            c.rotate(-360 * (1 - k))
            glow(c, 0, 0, 380, RED, 0.5 * k)
            eq(c, [("√", [("−121", RED)])], 0, 0, 180 * k)
            c.restore()
        man(c, 1720, 1010, 1.2, "cardano", 120, 120, -0.6, "shock", N) if al > 0.5 else None

    def times_itself(self, c, u, t):
        N = self.now
        k0 = self.p("i4:asks-0.2")
        if k0 < 0.99:
            eq(c, [("√", [("−121", RED)]), (" ?", CREAM)], MID, 480, 300 * (1 - min(1, k0)), 1, pop(t, 0.05, 0.35))
        eq(c, [("√", [("?", YEL)])], 300, 170, 150, 1, k0)
        label(c, "what times itself makes this?", 1080, 170, 74, CREAM, 1, k0)
        k = self.p("i4:what-0.1") * (1 - self.q("i4:two-0.3", 0.2))
        if k > 0.01:
            label(c, "? × ?", MID, 530, 300, YEL, 1, k)
        for x, w, s, col in ((520, "i4:two-0.1", "2 × 2 = +4", MINT), (1400, "i4:minus-0.1", "−2 × −2 = +4", LILAC)):
            k = self.p(w)
            if not k:
                continue
            for i in range(2):
                for j in range(2):
                    q = pop(N, self.when(w) + 0.15 + 0.12 * (i + 2 * j), 0.3)
                    if q:
                        box(c, x - 150 + 154 * i + 75 * (1 - q), 330 + 154 * j + 75 * (1 - q), 148 * q, 148 * q, col, 14)
                        label(c, "+", x - 76 + 154 * i, 404 + 154 * j, 80, CREAM, 1, q)
            label(c, s, x, 760, 110, col, 1, k)

    def all_fail(self, c, u, t):
        N = self.now
        D.number_line(c, 560, unit=165)
        label(c, "WHO CAN MAKE −1?", MID, 170, 110, YEL, 1, pop(t, 0.05, 0.3))
        for n in range(-5, 6):
            x = MID + 165 * n
            q = N - self.S["i5"] - 0.35 - 0.13 * (n + 5)
            if q > 0:
                hop = 60 * math.sin(PI * min(1, q / 0.3))
                label(c, "+%d" % (n * n) if n else "0", x, 430 - hop, 66, MINT if n else CREAM)
                cross(c, x, 320 - hop, 34, min(1, max(0, (q - 0.2) / 0.1)), min(1, max(0, (q - 0.3) / 0.1)))
        k = self.p("i5:minus-0.1")
        if k:
            stamp(c, "NOBODY", MID, 790, 150, RED, min(1, k), -4)

    def ask_him(self, c, u, t):
        N = self.now
        D.town(c)
        v = min(1, max(0, (N - self.when("i6:wrote")) / 0.9))
        no = self.p("i6:expect-0.7", 0.3)
        man(c, 300, 980, 1.6, "cardano", 14, 80, 0.7, "shock" if no else "ok", N)
        man(c, 1620, 980, 1.6, "tartaglia", 80, 14, -0.7, "angry", N, smoke=0.6 * no)
        if N > self.when("i6:wrote"):
            D.letter(c, lerp(470, 1400, v), 560 - 300 * math.sin(PI * v), 1.4, 360 * v)
        eq(c, [("√", [("−121", RED)]), (" ?", CREAM)], 460, 230, 130, 1 - min(1, no), self.p("i6:spotted-0.1"))
        if no:
            stamp(c, "NO", MID, 470, 560, RED, min(1, no), -9)

    def useless(self, c, u, t):
        N = self.now
        D.study(c, 0)
        shade(c, 0.45)
        E = [("(5+", CREAM), ("√", [("−15", LILAC)]), (")", CREAM), (" × ", CREAM), ("(5−", CREAM), ("√", [("−15", LILAC)]), (")", CREAM)]
        eq(c, E, MID, 200, 130, 1, self.p("i7:small-0.2"))
        label(c, "= 40", MID, 390, 170, MINT, 1, self.p("i7:worked-0.1"))
        k = self.q("i7:useless-0.2", 0.4)
        s = self.q("i7:subtle", 0.4)
        man(c, 520, 1000, 1.6, "cardano", lerp(20, 74, k), lerp(20, 74, k), 0.5, "ok" if s < 0.5 else "smug", N, talk=s > 0.5)
        D.table(c, 1260, 900, 560, 90)
        if k < 0.5:
            for q in (-1, 1):
                D.page(c, 1260 + q * 130, 850, 250, 60, q * 5, lines=2)
        else:
            D.flat_book(c, 1260, 874, 1.2)
        bubble(c, 1130, 600, 760, 210, "CLEVER, AND\nTOTALLY USELESS", self.p("i7:useless-0.1"), 74, tail=-1)

    def wading(self, c, u, t):
        N = self.now
        c.save()
        c.translate(-26 * t, 0)
        D.swamp(c)
        c.restore()
        shade(c, 0.2)
        x = lerp(-150, 860, self.q("i8", 5.0) * 1.0)
        man(c, x, 1010 + 8 * math.sin(N * 5), 1.6, "bombelli", 40 + 10 * math.sin(N * 5), 88, 0.5, "ok" if N < self.when("i8:thought") else "smug", N, walk=N * 5, talk=N > self.when("i8:what"))
        hx, hy = hand(x, 1010, 1.6, 1, 88)
        glow(c, hx + 10, hy + 70, 460, 0xFFC860, 0.6)
        box(c, hx - 24, hy + 26, 68, 90, 0xFFD98A, 10)
        c.drawLine(hx, hy, hx + 10, hy + 26, pen(INK, 9))
        for i in range(14):                                       # mud in front of his boots
            c.drawOval(rect((i * 173 - 60 * t) % 2200 - 200, 940 + (i * 31) % 80, 280, 60), fill(0x3F5F42 if i % 2 else 0x32503A))
        tag(c, "RAFAEL BOMBELLI", 1400, 130, self.p("i8:rafael"), 70)
        text(c, "engineer, swamp drainer", 1400, 220, 50, CREAM, self.q("i8:helped", 0.3))
        bubble(c, 1390, 400, 760, 210, "WHAT IF WE JUST\nKEEP GOING?", self.p("i8:what"), 80, tail=-1)

    def off_the_page(self, c, u, t):
        N = self.now
        D.dark(c)
        c.save()
        c.clipRect(rect(-200, -200, 960, 1500))
        self.paper(c)
        c.restore()
        c.drawLine(760, -200, 760, 1300, pen(CREAM, 10))
        text(c, "NUMBERS WE KNOW", 380, 150, 58, CREAM, 1, "cap")
        c.drawLine(-100, 860, 760, 860, pen(CREAM, 12))
        g = max(0.0, min(1.0, (N - self.when("i9:number") + 0.2) / (self.E["i9"] - self.when("i9:number"))))
        pts = [(760 + 960 * v, 860 - 170 * v * v - 40 * math.sin(v * 9)) for v in np.linspace(0, 1, 80)]
        lead = int(79 * min(1, g * 1.0 + 0.12 * (g > 0)))
        for i in range(lead):
            c.drawLine(*pts[i], *pts[i + 1], pen(LILAC, 40, 0.25))
            c.drawLine(*pts[i], *pts[i + 1], pen(LILAC, 14))
        if g > 0:
            x, y = pts[int(79 * g * 0.92)]
        else:
            x, y = lerp(150, 740, self.q("i9", 1.5)), 860
        man(c, x, y - 4, 1.15, "bombelli", 60 + 20 * math.sin(N * 6), 88, 0.6, "ok", N, walk=N * 7)
        hx, hy = hand(x, y, 1.15, 1, 88)
        glow(c, hx, hy + 40, 360, 0xFFC860, 0.6)
        box(c, hx - 20, hy + 16, 54, 72, 0xFFD98A, 10)
        label(c, "?", 1560, 300 + 20 * math.sin(N * 2), 260, LILAC, 0.5 * (1 - ease(g, 0.4, 0.2)))
        eq(c, [("√", [("−1", LILAC)])], 1150, 150, 170, 1, self.p("i9:minus-0.1"))

    def two_halves(self, c, u, t):
        N = self.now
        D.dark(c)
        ox, oy, s = 420, 560, 230
        done = self.q("i11!+0.1", 0.6)
        glow(c, ox + 4 * s, oy, 300 + 1100 * ease(N, self.when("i11!"), 2.2), YEL, 0.35 * done)
        for r in range(4):
            v = ((N - self.when("i11!")) * 0.4 + r / 4) % 1
            if done:
                c.drawCircle(ox + 4 * s, oy, 900 * v, pen(YEL, 7, 0.5 * (1 - v) * done))
        D.number_line(c, oy, 120, 1860, ox, s, 0.9, 44, -1, 6)
        a, b = self.q("i10:two#2" if [w for w, _ in self.said["i10"]].count("two") > 1 else "i10:half", 0.5), self.q("i10:strange-0.1", 0.5)
        a2, b2 = self.q("i10:other", 0.5), self.q("i10:minus-0.1", 0.5)
        add = self.q("i11:add", 0.9)
        k0 = self.p("i10:splits-0.2")
        k1 = pop(t, 0.05, 0.35) * (1 - self.q("i10:half-0.4", 0.3))
        if k1 > 0.01:                                             # the recipe, coming apart in the middle
            v = self.q("i10:splits-0.1", 0.7)
            z = fit(FULL, 1500)
            eq(c, FULL[:2], MID - 750 - 90 * v, 230, z, min(1, k1), 1, 0)
            eq(c, FULL[2:], MID - 750 + width(FULL[:2], z) + 90 * v, 230, z, min(1, k1), 1, 0)
        if done < 0.3:
            eq(c, [("2 + ", CREAM), ("√", [("−1", MINT)])], 560, 130, 130, 1 - done * 3, max(0.01, min(k0, self.p("i10:half-0.2"))))
            eq(c, [("2 − ", CREAM), ("√", [("−1", RED)])], 1340, 130, 130, 1 - done * 3, max(0.01, self.p("i10:other")))
        if a:
            arrow(c, ox, oy, ox + 2 * s * a, oy - s * b, MINT, 18, 1)
            if b > 0:
                c.drawLine(ox + 2 * s, oy, ox + 2 * s, oy - s * b, pen(MINT, 7, 0.7 * (1 - add), (4, 18)))
        if a2:
            sx, sy = lerp(ox, ox + 2 * s, add), lerp(oy, oy - s, add)
            arrow(c, sx, sy, sx + 2 * s * a2, sy + s * b2, RED, 18, 1)
        cn = self.q("i11:cancel-0.1", 0.4)
        if 0 < cn and done < 0.9:
            label(c, "UP 1, DOWN 1 = NOTHING", ox + 2 * s + 300, 250, 62, LILAC, 1 - done, self.p("i11:cancel"))
        k = self.p("i11:four-0.05")
        if k:
            c.drawCircle(ox + 4 * s, oy, 26 + 6 * math.sin(N * 6), fill(YEL))
            c.drawCircle(ox + 4 * s, oy, 26 + 6 * math.sin(N * 6), pen(INK, 7))
            label(c, "4", ox + 4 * s, oy - 170, 260 + 60 * done, YEL, 1, k)
        m = self.q("i11!+2.4", 0.6)
        if m:
            c.saveLayerAlpha(None, int(255 * m))
            D.machine(c, 560, 1010, 0.95, N, N * 3, 0, 0, "4")
            v = ((N - self.when("i11!+2.9")) * 0.8) % 1
            if N > self.when("i11!+2.9"):
                label(c, "4", lerp(850, 1050, v), 930 - 120 * math.sin(PI * v), 100, YEL, math.sin(PI * v) ** 0.5 if 0 < v < 1 else 0)
            text(c, "the recipe works", 1520, 910, 66, CREAM, self.q("i11!+3.2", 0.5))
            c.restore()

    def detour(self, c, u, t):
        N = self.now
        D.dark(c)
        ox, s, y0 = 380, 270, 760
        D.number_line(c, y0, 100, 1860, ox, s, 1, 50, -1, 5)
        a, b = self.when("i12:road-0.1"), self.E["i12"] - 0.3
        g = max(0.0, min(1.0, (N - a) / (b - a)))
        pts = []
        for v in np.linspace(0, 1, 140):
            r = 175 * math.sin(PI * v) ** 4                       # one loop, on the way over
            x = ox + 4 * s * v - r * math.sin(4 * PI * v)
            y = y0 - 440 * math.sin(PI * v) + r * math.cos(4 * PI * v) * 0.8
            pts.append((x, y))
        n = int(139 * g)
        for i in range(n):
            f = 0.35 + 0.65 * i / 139
            c.drawLine(*pts[i], *pts[i + 1], pen(LILAC, 34, 0.18))
            c.drawLine(*pts[i], *pts[i + 1], pen(mix(LILAC, YEL, i / 139), 13, f))
        if 0 < g < 1:
            glow(c, *pts[n], 130, YEL, 0.9)
            c.drawCircle(*pts[n], 20, fill(YEL))
        c.drawCircle(ox, y0, 20, fill(CREAM))
        label(c, "START", ox, y0 - 60, 54, CREAM)
        k = self.p("i12:number-0.1")
        label(c, "4", ox + 4 * s, y0 - 110, 190, YEL, 1, k)
        if g > 0.3:
            text(c, "numbers that weren't supposed to exist", 960, 130, 56, LILAC, self.q("i12:numbers-0.1", 0.4))
            for i, (x, y) in enumerate(((420, 330), (930, 640), (1500, 330))):
                eq(c, [("√", [("−1", LILAC)])], x, y + 14 * math.sin(N * 2 + i), 90, 0.75 * self.q("i12:numbers", 0.5))

    # ================================================== j. where they live now
    def sulk(self, c, u, t):
        N = self.now
        D.study(c, 2)
        stick = N - self.when("j1:imaginary")
        man(c, 480, 990, 1.7, "descartes", 14, 84, 0.7, "smug", N)
        D.root_man(c, 1300, 560 + 10 * math.sin(N * 2) + 30 * (stick > 0), 1.7, N, "sad" if stick > 0 else "smug")
        v = min(1, max(0, (stick + 0.4) / 0.4))
        if v > 0:
            c.save()
            c.translate(lerp(760, 1340, v), lerp(640, 760, v))
            c.rotate(lerp(-40, -7, v))
            z = lerp(0.6, 1, v)
            c.scale(z, z)
            box(c, -330, -70, 660, 140, YEL, 16)
            text(c, "IMAGINARY", 0, 0, 96, INK, 1, "cap")
            c.restore()
        tag(c, "RENÉ DESCARTES", 480, 130, self.p("j1:descartes"), 64)
        text(c, "(not a compliment)", 1320, 130, 60, CREAM, self.q("j1:stuck-0.1", 0.3))

    OX, OY, UNIT = MID, 480, 170

    def plane(self, c, u, t):
        """The flat page of numbers, the quarter turns, and the wave they make."""
        N = self.now
        D.dark(c)
        up = self.q("j2:up-0.3", 0.7)
        dots = self.q("j2:up+0.4", 1.0)
        slide = self.q("j3!+0.5", 0.9)                            # makes room for the wave
        ox, oy, s = lerp(self.OX, 470, slide), self.OY, lerp(self.UNIT, 190, slide)
        lr = self.q("j2:left-0.3", 0.5) if N < self.when("j2:right") else 1
        ext = 5.2 if slide < 0.01 else lerp(5.2, 1.7, slide)
        if dots > 0:
            for i in range(-5, 6):
                for j in range(-2, 3):
                    k = max(0, min(1, dots * 2.2 - math.hypot(i, j) * 0.25)) * (1 - slide)
                    if k > 0:
                        c.drawCircle(ox + i * s, oy - j * s, 9 * k, fill(mix(MINT, LILAC, abs(j) / 2), 0.8 * k))
        c.drawLine(ox - ext * s, oy, ox + ext * s, oy, pen(MINT, 9))
        k = self.q("j2:point-0.1", 0.5) * (1 - up)
        if k > 0.01:                                              # a first hint of the new direction
            arrow(c, ox, oy, ox, oy - (1.5 + 0.12 * math.sin(N * 5)) * s * k, LILAC, 16, min(1, 3 * k))
        k = self.q("j2:ordinary", 0.3) * (1 - up)
        if k > 0.01:
            c.drawCircle(ox + 3.4 * s * math.sin((N - self.when("j2:ordinary")) * 2.2), oy, 20 * k, fill(MINT))
        if up > 0:
            c.drawLine(ox, oy + 2.4 * s * up, ox, oy - 2.4 * s * up, pen(LILAC, 9))
        for n in range(-4, 5):
            if n and abs(n) < ext:
                c.drawLine(ox + n * s, oy - 12, ox + n * s, oy + 12, pen(MINT, 6))
                text(c, str(n).replace("-", "−"), ox + n * s, oy + 46, 40, MINT, 1, "cap")
        if up > 0.8:
            for n in (-2, -1, 1, 2):
                text(c, {1: "i", 2: "2i", -1: "−i", -2: "−2i"}[n], ox + 46, oy - n * s, 44, LILAC, ease(up, 0.8, 0.2) * (1 - 0.6 * slide))
        text(c, "ORDINARY", 1560, oy - 70, 54, MINT, self.q("j2:ordinary", 0.3) * (1 - self.q("j3-0.2", 0.3)), "cap")
        text(c, "IMAGINARY", ox + 230, 90, 54, LILAC, self.q("j2:imaginary", 0.3) * (1 - self.q("j3-0.2", 0.3)), "cap")
        if N > self.S["j3"] - 0.1:
            a1 = self.q("j3:quarter-0.1", 0.7)
            a2 = self.q("j3:twice-0.1", 0.7)
            free = max(0, N - self.when("j3!+0.2"))
            ang = PI / 2 * (a1 + a2) + (0.55 * free + 0.30 * free * free if free < 4 else 0.55 * 4 + 0.3 * 16 + 2.95 * (free - 4))
            r = 1.0 * s
            c.drawCircle(ox, oy, r, pen(CREAM, 4, 0.35 * min(1, a1 + slide), (10, 14)))
            x, y = ox + r * math.cos(ang), oy - r * math.sin(ang)
            if free <= 0:
                c.drawArc(rect(ox - 0.55 * r, oy - 0.55 * r, 1.1 * r, 1.1 * r), 0, -math.degrees(ang), False, pen(YEL, 9, 0.8))
            arrow(c, ox, oy, x, y, YEL, 15)
            c.drawCircle(x, y, 17, fill(YEL))
            c.drawCircle(x, y, 17, pen(INK, 5))
            q = 1 - slide
            label(c, "1", ox + s, oy - 60, 74, YEL, q * (1 - a1))
            eq(c, [("1 × ", CREAM), ("√", [("−1", LILAC)])], 1500, 180, 100, q, self.p("j3:quarter-0.1"))
            eq(c, [("√", [("−1", LILAC)]), (" × ", CREAM), ("√", [("−1", LILAC)]), (" = ", CREAM), ("−1", YEL)], 440, 170, 74, q, self.p("j3:that's-0.1" if any(w == "that's" for w, _ in self.said["j3"]) else "j3:twice+0.6"))
            if slide > 0 and free > 0:                            # the height of the arrow, drawn out to the right
                x0 = 760
                p = skia.Path()
                m = 150
                for i in range(m + 1):
                    back = i / m * 4.2
                    f = free - back
                    if f < 0:
                        break
                    an = PI + (0.55 * f + 0.30 * f * f if f < 4 else 0.55 * 4 + 0.3 * 16 + 2.95 * (f - 4))
                    px, py = x0 + 270 * back, oy - r * math.sin(an)
                    p.lineTo(px, py) if i else p.moveTo(px, py)
                c.drawPath(p, pen(YEL, 34, 0.16 * slide))
                c.drawPath(p, pen(YEL, 13, slide))
                c.drawLine(x, y, x0, y, pen(CREAM, 5, 0.6 * slide, (8, 14)))
                c.drawCircle(x0, y, 15, fill(CREAM, slide))

    def uses(self, c, u, t):
        N = self.now
        D.dark(c)
        e, r, a = self.when("j4:electricity-0.4"), self.when("j4:radio-0.2"), self.when("j4:equation-0.9")
        if N < a:
            stage = 0 if N < e else 1 if N < r else 2
            f, amp = ((2.0, 150), (3.0, 170), (9.0, 130))[stage]
            col = (YEL, YEL, MINT)[stage]
            p = skia.Path()
            for i in range(301):
                x = -60 + 2040 * i / 300
                env = 1 if stage < 2 else 0.45 + 0.55 * math.sin(x * 0.006 - N * 2) ** 2
                y = 500 - amp * env * math.sin(x * 0.0035 * f - N * 7)
                p.lineTo(x, y) if i else p.moveTo(x, y)
            c.drawPath(p, pen(col, 40, 0.15))
            c.drawPath(p, pen(col, 14))
            if stage == 0:
                for i in range(3):
                    c.save()
                    c.translate(420 + 540 * i, 500)
                    c.rotate(N * 200 + 40 * i)
                    c.drawLine(0, 0, 120, 0, pen(CREAM, 10))
                    c.restore()
                    c.drawCircle(420 + 540 * i, 500, 120, pen(CREAM, 7, 0.6))
            if stage == 1:                                        # a lamp
                k = pop(N, e, 0.3)
                glow(c, MID, 470, 520 + 20 * math.sin(N * 9), 0xFFE9A0, 0.75)
                c.drawCircle(MID, 450, 150 * k, fill(0xFFF3C0))
                c.drawCircle(MID, 450, 150 * k, pen(INK, 12))
                box(c, MID - 60, 590, 120, 100, STONE, 14)
                label(c, "ELECTRICITY", MID, 830, 110, YEL, 1, k)
            if stage == 2:
                k = pop(N, r, 0.3)
                box(c, MID - 130, 250, 260, 460, 0x24304F, 40)
                box(c, MID - 108, 290, 216, 360, MINT, 16)
                for i in range(3):
                    v = (N * 0.9 + i / 3) % 1
                    for d in (180, 0):
                        c.drawArc(rect(MID - 140 - 360 * v, 480 - 140 - 360 * v, 280 + 720 * v, 280 + 720 * v), d - 35, 70, False, pen(MINT, 13, 1 - v))
                for i in range(4):
                    box(c, MID - 78 + 42 * i, 520 - 36 * i, 30, 60 + 36 * i, INK, 5)
                label(c, "RADIO SIGNALS", MID, 830, 110, MINT, 1, k)
        else:
            q = N - a
            glow(c, 560, 480, 460, LILAC, 0.3)
            rng = np.random.default_rng(5)
            n = 520
            rad, th, ph = np.abs(rng.normal(0, 1, n)), rng.uniform(0, 2 * PI, n), rng.uniform(0, 2 * PI, n)
            for i in range(n):                                    # a cloud, not a real orbital
                ang = th[i] + N * (0.9 / (0.4 + rad[i]))
                rr = 190 * rad[i] * min(1, q / 0.6)
                x, y = 560 + rr * math.cos(ang), 480 + rr * (0.5 + 0.5 * math.sin(ph[i])) * math.sin(ang)
                c.drawCircle(x, y, 5, fill(LILAC if i % 3 else CREAM, 0.7))
            c.drawCircle(560, 480, 34, fill(RED))
            c.drawCircle(560, 480, 34, pen(INK, 7))
            k = self.p("j4:equation-0.4", 0.4)
            pulse = 1 + 0.12 * math.sin(N * 6)
            if k:
                c.save()
                c.translate(1330, 470)
                c.scale(k, k)
                glow(c, -330, 0, 150 * pulse, YEL, 0.7)
                size = 150
                f = font("it", size)
                c.drawString("i", -350, 42, font("it", size * pulse), fill(YEL))
                c.drawString("h", -285, 42, font("it", 150), fill(CREAM))
                c.drawLine(-280, -48, -228, -66, pen(CREAM, 8))
                for yy, z in ((-62, "∂ψ"), (74, "∂t")):
                    c.drawString(z[0], -168, yy + 34, font("rm", 100), fill(CREAM))
                    c.drawString(z[1], -108, yy + 34, font("it", 100), fill(CREAM))
                c.drawLine(-178, 4, -20, 4, pen(CREAM, 9))
                c.drawString("=", 24, 42, font("rm", size), fill(CREAM))
                c.drawString("H", 180, 42, f, fill(CREAM))
                c.drawPath(path([(212, -88), (246, -118), (280, -88)], False), pen(CREAM, 9))
                c.drawString("ψ", 320, 42, f, fill(CREAM))
                c.restore()
                text(c, "there it is", 1040, 660, 60, YEL, self.q("j4:describes", 0.4))
                arrow(c, 1010, 620, 1000, 545, YEL, 10, self.q("j4:describes", 0.4))
            label(c, "ATOMS", 560, 860, 110, LILAC, 1, self.p("j4:atoms"))

    def relics(self, c, u, t):
        N = self.now
        D.dark(c)
        for i in range(-8, 9):
            for j in range(-4, 5):
                k = max(0, min(1, t * 0.7 - math.hypot(i, j) * 0.08))
                if k > 0:
                    c.drawCircle(MID + i * 130, 480 - j * 130, 10 * k, fill(mix(MINT, LILAC, abs(j) / 4), 0.6 * k))
        glow(c, MID, 480, 900 * ease(t, 0, 2), LILAC, 0.3)
        k = self.p("j5:notebook-0.2")
        D.tome(c, 420, 470, 0.85 * k, ["DEL", "FERRO"], "", -6, 0x34456E) if k else None
        k = self.p("j5:poem-0.1")
        if k:
            c.save()
            c.translate(MID, 480)
            c.scale(k, k)
            D.scroll(c, 0, -230, 330, 460)
            for i in range(8):
                c.drawLine(-120, -170 + 50 * i, 120 - 40 * (i % 3), -170 + 50 * i, pen(0xA98A58, 9))
            c.restore()
        k = self.p("j5:broken-0.1")
        if k:
            for q in (-1, 1):
                c.save()
                c.translate(1500 + q * 40, 480)
                c.scale(k, k)
                c.rotate(q * 9)
                pts = [((14 if i % 2 else -14), -240 + 48 * i) for i in range(11)]
                c.clipPath(path(pts + [(q * 400, 240), (q * 400, -240)]), skia.ClipOp.kIntersect, True)
                D.page(c, 0, 0, 360, 460, col=0xF3E3B8)
                for i, s in enumerate(("I", "PROMISE")):
                    text(c, s, 0, -60 + 90 * i, 66, 0xA3213F, 1, "cap")
                c.restore()

    def old_men(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x14163A))
        k = self.q("j6:best-0.3", 2.0)
        glow(c, MID, 330, 1100, LILAC, 0.35 * k)
        for i in range(-9, 10):
            for j in range(0, 7):
                q = max(0, min(1, k * 2.4 - math.hypot(i, j) * 0.13))
                if q > 0:
                    c.drawCircle(MID + i * 112, 740 - j * 112, (9 + 3 * math.sin(N * 3 + i + j)) * q, fill(mix(MINT, LILAC, j / 6), 0.85 * q))
        c.drawRect(rect(-200, 850, 2400, 400), fill(0x1F2350))
        c.drawLine(-200, 850, 2200, 850, pen(INK, 9))
        man(c, 640, 960, 1.55, "tartaglia", 14, 14, -0.7 + 1.2 * self.q("j6:understood-0.5", 0.8), "sad", N, folded=True)
        man(c, 1280, 960, 1.55, "cardano", 14, 14, 0.7 - 1.2 * self.q("j6:understood-0.5", 0.8), "smug" if N < self.when("j6:best") else "ok", N, folded=True)
        eq(c, FULL, MID, 215, fit(FULL, 1500), 1 - k, pop(t, 0.05, 0.4))
        tag(c, "CARDANO'S FORMULA", MID, 90, self.p("j6:cardano") * (1 - self.q("j6:best-0.3", 0.4)), 60)
        g = self.p("j6:part-0.1", 0.5)
        if g:
            D.root_man(c, MID - 50, 230 + 12 * math.sin(N * 2), 1.05 * min(1, g), N)

    def sides(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 1160, 1500), fill(0x1F5A48))
        c.drawRect(rect(960, -200, 1200, 1500), fill(0x5A2348))
        end = N - self.E["j7"]
        reach = ease(end, 0.5, 0.9)
        grab = ease(end, 2.0, 0.25)
        rays(c, 960, 700, 1600, N * 0.7, YEL, 0.06)
        lx = 540 + 90 * reach
        rx = 1380 - 90 * reach
        both = self.now > self.when("j7:tell")
        a, b = N > self.when("j7:tartaglia"), N < self.when("j7:or")
        man(c, lx, 990, 1.75, "tartaglia", 20, lerp(20, 78, reach), 0.7 if end > 0.4 else 0, "angry" if grab else "ok" if not end > 0.4 else "squint", N, talk=a and not both)
        man(c, rx, 990, 1.75, "cardano", lerp(20, 78, reach), 20, -0.7 if end > 0.4 else 0, "angry" if grab else "smug" if not b else "shock", N)
        label(c, "TEAM TARTAGLIA", 480, 150, 92, MINT, 1, self.p("j7:tell"))
        label(c, "TEAM CARDANO", 1440, 150, 92, LILAC, 1, self.p("j7:tell+0.15"))
        label(c, "THIEF?", 1440, 150, 130, RED, 1, self.p("j7:thief-0.1") * (1 - self.q("j7:or", 0.3)))
        q = self.p("j7:lock-0.1") * (1 - self.q("j7:tell-0.2", 0.3))
        if q > 0:
            D.padlock(c, 480, 170, 1.3 * q)
        k = pop(end, 0.2, 0.4)
        if k:
            D.roll(c, 960 + 26 * math.sin(N * 24) * grab, 640 + 6 * math.sin(N * 3), 2.0 * k, -10 + 14 * math.sin(N * 24) * grab)
        shade(c, ease(N, self.dur - 0.9, 0.7), 0x000000)

    # ================================================== music and noises
    BEDS = [("a1", "wigs"), ("b1", "plucky"), ("c1", "wigs"), ("d3", "calm"), ("d5", "wigs"), ("e5", "calm"), ("e7", "plucky"), ("e13", "wigs"), ("f6", "calm"), ("f7:poem", "wigs"),
            ("g4", "calm"), ("g7", "wigs"), ("h8", "calm"), ("h9", "wigs"), ("i1", "plucky"), ("i6", "wigs"), ("i8", "calm"), ("j1", "wigs"), ("j2", "calm"), ("j7", "wigs")]
    HUSH = [("a2:book-0.1", "a2:book+0.5"), ("c2-0.1", "c2:friends"), ("g9-0.1", "h1-0.2"), ("h6!+0.2", "h7-0.2"), ("i3:square-0.1", "i4-0.1"), ("j7!+2.0", "j7!+3.4")]

    def score(self, m):
        """A different kind of music for the jokes, the maths and the quiet parts, each fading into the next."""
        x = np.arange(len(m.music)) / 48000
        spans = [(self.when(a) - 0.2 if i else -9, self.when(self.BEDS[i + 1][0]) - 0.2 if i + 1 < len(self.BEDS) else self.dur + 9, k) for i, (a, k) in enumerate(self.BEDS)]
        total = np.zeros_like(m.music)
        for kind, gain in (("wigs", 1.0), ("plucky", 0.9), ("calm", 1.25)):
            m.music = np.zeros_like(total)
            m.bed(kind)
            gate = sum(np.clip((x - a) / 0.5, 0, 1) * np.clip((b - x) / 0.5 + 1, 0, 1) for a, b, k in spans if k == kind)
            total += (gain * m.music * np.clip(gate, 0, 1)).astype(np.float32)
        for a, b in self.HUSH:
            a, b = self.when(a), self.when(b)
            total *= np.clip(np.maximum(a - x, x - b) / 0.15, 0, 1).astype(np.float32)
        m.music = total

    def sounds(self, m):
        self.score(m)
        W_ = self.when
        P = lambda at, g=0.14: m.pops([W_(q) for q in at.split()], g)
        thud = lambda at, g=0.42: [m.thud(W_(q), g) for q in at.split()]
        S = lambda name, at, g=0.3: [m.sfx(W_(q), name, g) for q in at.split()]
        smooth = ("betrayal", "win_lose", "hiding", "grow", "bedside", "unfold", "stare", "gone", "sulk", "plane", "sides")
        for a, _, f in self.cuts[1:]:
            if f not in smooth:
                m.whoosh(a - 0.15, 0.07)
        bell = lambda at, hz, g=0.12, secs=2.0: m.add(W_(at), m.tone(hz, secs, 2.6, (1, 0.5, 0.3, 0.2)), g)
        # a
        S("hit_soft_1", "a1+0.2")
        P("a1:fifteen+0.1 a1:swear")
        thud("a1:never", 0.4)
        thud("a2:book-0.05 a5+5.85", 0.6)
        S("hit_soft_0", "a2:book-0.05", 0.4)
        m.whoosh(W_("a2:book-0.45"), 0.2)
        S("ui_error_0", "a3:map a3:weapon", 0.16)
        m.jingle(W_("a3:solve-0.1"), "good", 0.07)
        m.add(W_("a4:betrayal"), m.noise(0.4, 1500, 7000), 0.25)
        for i in range(9):
            m.add(W_("a4:year") + 0.3 * i, m.noise(0.2, 900, 5000), 0.06)
        thud("a4:showdown a4:church", 0.4)
        S("ui_question_1", "a5:new", 0.2)
        P("a5:nonsense-0.3 a5:nonsense-0.08 a5:nonsense+0.14")
        S("metal_1", "a5+5.8", 0.3)
        P("a5+6.05 a5+6.4", 0.2)
        # b
        P("b1:thinking b1:double b1:one")
        for i in range(7):
            m.add(W_("b1:seven-0.2") + 0.08 * i, m.tone(2300 + 60 * i, 0.3, 14), 0.04)
        S("metal_0", "b1:seven", 0.2)
        m.whoosh(W_("b2:away"), 0.12)
        m.whoosh(W_("b2:halve"), 0.12)
        S("door_open_0", "b2:three-0.1", 0.2)
        m.jingle(W_("b2:three"), "good", 0.07)
        for i in range(6):
            m.add(W_("b3:multiply") + 0.12 * i, m.tone(330 * 2 ** (i / 6), 0.2, 16), 0.09)
        P("b3:square")
        S("ui_toggle_1", "b3:crack", 0.2)
        m.riser("b4:multiply", W_("b4:multiply+1.2"), 0.06)
        thud("b4:cubed-0.3", 0.35)
        S("ui_error_2", "b4:nightmare-0.2", 0.18)
        P("b5:cube b5:plus b5:six b5:makes b5:twenty")
        S("ui_error_1", "b6:small b6:big", 0.15)
        P("b6:one b6:three b6:two")
        m.jingle(W_("b6:twenty"), "good", 0.09)
        S("ui_toggle_0", "b7:twentyone-0.05", 0.2)
        for i in range(28):
            m.add(W_("b7:twentyone+0.3") + i / 13, m.tone(900 + 90 * ((i * 7) % 5), 0.08, 40), 0.03)
        for i in range(9):
            m.add(W_("b8:turn") + 0.22 * i, m.tone(140 + 20 * (i % 2), 0.12, 25, (1, 0.6, 0.5)), 0.10)
        m.jingle(W_("b8:thousands"), "bad", 0.06)
        # c
        m.riser("c1:cracked-0.6", W_("c1:told"), 0.05)
        m.jingle(W_("c1:told"), "good", 0.1)
        m.add(W_("c1:told"), m.noise(0.9, 2000, 9000), 0.06)
        S("ui_scratch_2", "c2:no-0.05", 0.35)
        S("hit_soft_light_1", "c2:wrote-0.1", 0.2)
        S("punch_light_0", "c3:challenge+0.05", 0.4)
        P("c3:public c4+0.1 c4+0.2 c4+0.3")
        m.whoosh(W_("c4:list"), 0.14)
        m.jingle(W_("c4:win"), "good", 0.09)
        m.jingle(W_("c4:job"), "bad", 0.07)
        thud("c5:secret", 0.35)
        m.add(W_("c5:kept-0.1"), m.noise(0.8, 700, 4000), 0.10)
        m.add(W_("c6:died-0.1"), m.noise(0.5, 400, 2500), 0.14)
        bell("c6:weapon", 784, 0.08)
        S("step_concrete_1", "c7+0.3 c7+1.35 c7+2.4 c7+3.4", 0.14)
        S("step_concrete_3", "c7+0.8 c7+1.9 c7+2.9 c7+3.9", 0.14)
        thud("c7:fight", 0.45)
        # d
        thud("d1:tartaglia", 0.35)
        for i in range(9):
            m.add(self.S["d2"] + 0.0 + 0.10 * i + (0.35 if i > 2 else 0), m.tone(420 + 25 * i, 0.12, 22), 0.08)
        P("d2:stammerer")
        a, b = self.S["d3"] - 0.1, self.when("d4") - 0.1
        m.add(a, m.noise(b - a, 60, 500), 0.16)
        bell("d3+0.2", 98, 0.16, 4.0)
        bell("d3+3.0", 98, 0.13, 4.0)
        m.heart(W_("d3:hid"), 0.3)
        m.heart(W_("d3:hid+1.0"), 0.35)
        thud("d3:cut-0.2", 0.4)
        n = 11
        a, b = W_("d5:learning"), W_("d5:k")
        for i in range(n):
            m.add(lerp(a, b, i / 11), m.tone(330 * 2 ** (i / 12), 0.2, 16), 0.07)
        S("ui_error_1", "d5:k+0.7", 0.22)
        for i in range(15):
            m.add(self.S["d6"] + i / 9, m.noise(0.09, 2500, 8000), 0.07)
        P("d6:mathematics")
        # e
        thud("e1 e1+0.45", 0.5)
        S("metal_heavy_1", "e1", 0.25)
        for i in range(0, 30, 2):
            m.sfx(W_("e1:prize") + 0.028 * i + 0.25, "plate_%d" % (i % 5), 0.12)
        m.whoosh(W_("e2:mixture-0.4"), 0.1)
        for i in range(8):
            m.add(W_("e2:fior") + 0.26 * i, m.tone(300, 0.12, 20, (1, 0.6)), 0.08)
        thud("e2:thirty", 0.4)
        S("ui_question_0", "e3:trick", 0.2)
        for i in range(8):
            m.sfx(self.S["e4"] + 0.3 + 0.55 * i, "cloth_%d" % (i % 5), 0.10)
        m.pops([W_("e4:eight")], 0.16)
        for i in range(5):
            m.add(self.S["e5"] + 0.5 * i, m.tone(1500 - 300 * (i % 2), 0.06, 50), 0.07)
        bell("e5:gets-0.05", 523, 0.14)
        bell("e5:gets+0.1", 784, 0.12)
        bell("e5:gets+0.25", 1046, 0.12)
        m.add(W_("e6:here's-0.2"), m.noise(0.9, 800, 5000), 0.12)
        P("e6:why e7:cube")
        m.add(W_("e7:cut"), m.noise(0.6, 1500, 7000), 0.14)
        P("e7:corner")
        for i in range(4):
            m.add(W_("e8:falls") + 0.13 * i, m.tone((262, 330, 392, 523)[i], 0.7, 6), 0.11)
        P("e8:medium e8:three e9:medium e9:slabs e10:twenty e10:slabs")
        S("ui_toggle_1", "e11:babylon", 0.2)
        P("e12:big e12:small e12:take")
        m.jingle(W_("e12:two#2"), "good", 0.1)
        a = W_("e12!+0.4")
        m.riser(a, a + 1.2, 0.05)
        m.thud(a + 1.2, 0.35)
        for i in range(12):
            m.add(a + 1.1 + 0.15 * i, m.tone(392 * 2 ** ([0, 2, 4, 7, 9, 12][i % 6] / 12 + i // 6), 0.6, 7), 0.05)
        m.jingle(W_("e12!+3.3"), "good", 0.09)
        for i in range(30):
            m.add(self.S["e13"] + (i + 1) / 13, m.tone(150 + 5 * i, 0.1, 30, (1, 0.6, 0.4)), 0.11)
        m.jingle(W_("e13:fior-0.1"), "bad", 0.07)
        S("ui_error_2", "e14:no", 0.12)
        m.add(W_("e14:no"), m.noise(1.8, 90, 700), 0.12)
        P("e14:beating")
        # f
        P("f1:girolamo f1:cardano f1:doctor f1:astrologer f1:gambler")
        m.add(W_("f1:slashed-0.1"), m.noise(0.35, 1500, 8000), 0.2)
        thud("f1:cheating-0.05", 0.45)
        m.whoosh(W_("f2:asked-0.6"), 0.12)
        S("hit_soft_2", "f3:no f3:still-0.1", 0.4)
        thud("f3:no", 0.4)
        thud("f3:still-0.1", 0.6)
        m.jingle(W_("f4+0.2"), "new", 0.08)
        P("f4:come f4:meet")
        S("step_wood_1", "f5 f5+0.7 f5+1.3", 0.2)
        m.jingle(W_("f5:out-0.2"), "bad", 0.08)
        P("f6:swore")
        for at, k in (("f6:never", 19), ("f6:write-0.3", 19)):
            for i in range(k):
                m.add(W_(at) + 0.9 * i / k, m.tone(1200 + 40 * (i % 5), 0.05, 50), 0.03)
        m.whoosh(W_("f7:handed"), 0.1)
        S("ui_question_1", "f7:poem", 0.22)
        m.add(W_("f8-0.1"), m.noise(1.3, 700, 4000), 0.10)
        P("f8:rhymes")
        m.pops([W_("f8!+0.7") + 0.84 * i + 0.42 for i in range(3)], 0.14)
        # g
        for i in range(6):
            m.add(self.S["g1"] + 0.45 * i, m.noise(0.35, 1500, 6000), 0.05)
        P("g1:ferrari g1:fourteen")
        m.jingle(W_("g1:genius"), "good", 0.09)
        P("g2:eighteen g2:cubed")
        m.riser("g2:power-0.5", W_("g2:four"), 0.05)
        thud("g2:four+0.35", 0.4)
        m.add(W_("g3:tartaglia's-0.2"), m.noise(0.5, 1200, 5000), 0.1)
        S("metal_heavy_0", "g3:publish", 0.35)
        m.jingle(W_("g3:breaking"), "bad", 0.06)
        m.add(W_("g4:belonged"), m.noise(0.9, 900, 5000), 0.12)
        bell("g4:belonged+1.0", 392, 0.12)
        bell("g5:same", 587, 0.1)
        bell("g5:found", 784, 0.1)
        m.add(W_("g6:nobody-0.3"), m.noise(0.5, 1200, 6000), 0.2)
        P("g6:anything g6:ferro's-0.4", 0.18)
        a, b = self.S["g7"], self.E["g7"]
        for i in range(int((b - a) * 2.2)):
            m.sfx(a + i / 2.2 + 0.1, "wood_knock_%d" % (i % 5), 0.16)
        thud("g7:great", 0.4)
        m.whoosh(W_("g8:tartaglia"), 0.08)
        m.riser("g9", W_("g9!"), 0.09)
        # h
        thud("h1 h1+0.2", 0.5)
        a, b = self.S["h1"], self.E["h1"]
        for i in range(int((b - a) * 3)):
            m.sfx(a + i / 3 + 0.1, "wood_knock_%d" % (i % 5), 0.14)
        thud("h1:broken", 0.4)
        for i in range(9):
            m.sfx(self.S["h2"] + 0.42 * i, "wood_knock_%d" % (i % 5), 0.3)
        S("door_open_1", "h2:ferrari-0.35", 0.35)
        for i in range(12):
            m.add(self.S["h3"] + 0.5 * i, m.noise(0.22, 900, 5000), 0.06)
        m.add(W_("h3:snake-0.1"), m.noise(0.9, 3500, 9000), 0.10)
        for i in range(16):
            m.add(self.S["h4"] + 0.34 * i, m.tone(500 + 130 * (i * 3 % 5), 0.12, 20, slide=2.0), 0.05)
        P("h4:once", 0.18)
        for i in range(4):
            bell("h5+%.2f" % (0.6 * i), 196 if i % 2 else 233, 0.13, 2.6)
        a = W_("h5:crowd-0.6")
        m.add(a, m.noise(self.E["h5"] - a + 1, 200, 1200), 0.10)
        S("step_tile_1", "h6 h6+0.55 h6+1.1", 0.25)
        S("step_tile_3", "h6:other h6:other+0.55", 0.25)
        P("h6:man h6:other")
        S("cloth_2", "h6!+2.6", 0.2)
        m.thud(W_("h6!+1.2"), 0.35)
        a = W_("h7:tartaglia")
        m.add(a, m.noise(2.6, 250, 1500), 0.16)
        m.pops([W_("h7:never-0.2") + 0.18 * i for i in range(4)], 0.12)
        S("cloth_4", "h8+0.1", 0.12)
        S("ui_question_2", "h8+0.25", 0.15)
        m.jingle(W_("h9:win"), "good", 0.1)
        for i in range(12):
            m.add(W_("h9:job") + 0.2 * i, m.noise(0.2, 900, 5000), 0.05)
        m.jingle(W_("h9:emperor-0.1"), "new", 0.09)
        for i in range(10):
            m.add(W_("h10:cardano's+0.5") + 0.14 * i, m.noise(0.12, 1500, 6000), 0.05)
        # i
        bell("i1:secret", 196, 0.12, 3.5)
        P("i2+0.05 i2:answer i2:sixtyfour i2:both")
        m.jingle(W_("i2:sides"), "good", 0.08)
        P("i3:put i3:put+0.3")
        for i in range(8):
            m.add(W_("i3:recipe") + 0.16 * i, m.tone(140 + 20 * (i % 2), 0.1, 25, (1, 0.6, 0.5)), 0.08)
        for i in range(6):
            m.add(W_("i3:square-0.1") + 0.3 * i, m.tone(880 if i % 2 else 660, 0.28, 2, (1, 0.6, 0.4)), 0.07)
        P("i4:asks i4:two i4:minus")
        for i in range(11):
            m.add(self.S["i5"] + 0.5 + 0.13 * i, m.tone(200, 0.1, 25, (1, 0.7, 0.5)), 0.09)
        thud("i5:minus", 0.45)
        P("i6:spotted")
        m.whoosh(W_("i6:wrote"), 0.12)
        thud("i6:expect-0.7", 0.6)
        P("i7:small i7:worked i7:useless")
        for i in range(8):
            m.add(self.S["i8"] + 0.6 * i, m.noise(0.35, 200, 1200), 0.09)
        P("i8:rafael i8:what")
        m.riser("i9:number", self.E["i9"], 0.04)
        bell("i9:minus", 659, 0.08)
        for at, hz in (("i10:splits", 262), ("i10:half", 330), ("i10:strange", 440), ("i10:other", 330), ("i10:minus", 294), ("i11:add", 392), ("i11:cancel", 494), ("i11:four", 523)):
            m.add(W_(at), m.tone(hz, 1.4, 3), 0.11)
        for k, hz in enumerate((262, 330, 392, 523, 659, 784)):
            m.add(W_("i11:four") + 0.1 * k, m.tone(hz, 3.2, 1.3), 0.07)
        for i in range(5):
            m.pops([W_("i11!+2.9") + 1.25 * i + 0.5], 0.06) if i < 4 else None
        a, b = W_("i12:road"), self.E["i12"] - 0.3
        for i in range(22):
            v = i / 21
            m.add(lerp(a, b, v), m.tone(262 * 2 ** (round(16 * math.sin(PI * v) + 3 * math.sin(4 * PI * v)) / 12), 0.6, 7), 0.05)
        m.jingle(b, "good", 0.08)
        # j
        S("hit_soft_light_2", "j1:imaginary", 0.4)
        m.jingle(W_("j1:imaginary+0.2"), "bad", 0.06)
        for k, hz in enumerate((196, 294, 392, 587)):
            m.add(W_("j2:up") + 0.12 * k, m.tone(hz, 3.0, 1.2), 0.07)
        m.whoosh(W_("j3:quarter"), 0.10)
        m.whoosh(W_("j3:twice"), 0.10)
        m.add(W_("j3:quarter+0.6"), m.tone(392, 1.2, 4), 0.1)
        m.add(W_("j3:twice+0.6"), m.tone(523, 1.2, 4), 0.1)
        bell("j3!+0.5", 392, 0.08, 3.0)
        P("j4:electricity j4:radio j4:atoms j4:equation", 0.12)
        P("j5:notebook j5:poem j5:broken j6:cardano j6:part", 0.12)
        m.add(W_("j5:broken"), m.noise(0.35, 1500, 7000), 0.12)
        for k, hz in enumerate((262, 392, 523, 659)):
            m.add(W_("j6:best") + 0.15 * k, m.tone(hz, 3.0, 1.2), 0.06)
        thud("j7:thief", 0.35)
        S("metal_2", "j7:lock", 0.25)
        P("j7:tell j7:tell+0.15 j7!+0.2", 0.17)
        S("hit_soft_light_0", "j7!+2.0", 0.4)

    # ================================================== thumbnail
    def cover(self, c, u, t):
        c.drawRect(rect(-200, -200, 1160, 1500), fill(0x1F5A48))
        c.drawRect(rect(960, -200, 1200, 1500), fill(0x6B1F4E))
        rays(c, 960, 500, 1700, 0.3, YEL, 0.16)
        man(c, 330, 1330, 2.7, "tartaglia", 20, 74, 0.8, "angry", 0.1)
        man(c, 1590, 1330, 2.7, "cardano", 74, 20, -0.8, "smug", 0.1)
        glow(c, 960, 640, 460, YEL, 0.6)
        D.page(c, 960, 640, 560, 330, -5, col=0xF3E3B8)
        c.save()
        c.translate(960, 640)
        c.rotate(-5)
        self.ink_eq(c, [("x^3+6x=20", INK)], 98)
        c.restore()

    def thumbnail(self, out):
        s = skia.Surface(W * 2, H * 2)
        c = s.getCanvas()
        c.scale(2, 2)
        self.cover(c, 0, 0)
        for words, y, size, col in (("THE MATHS DUEL", 150, 190, CREAM), ("THAT GOT NASTY", 950, 170, YEL)):
            f = font("cap", size)
            x = 960 - f.measureText(words) / 2
            c.drawString(words, x, y + size * 0.36, f, pen(INK, 46))
            c.drawString(words, x, y + size * 0.36, f, fill(col))
        s.makeImageSnapshot().save(out, skia.kJPEG)


if __name__ == "__main__":
    Film.main()
