"""The Man Who Boiled Wee to Find Gold: Hennig Brand and the discovery of phosphorus. A widescreen, 60 fps, 10 minute video.

How to run it: see tools/short_kit.py (--voice, --sheet, --stills, out.mp4, --thumbnail). Words: phosphorus_script.py.
People, things and places: phosphorus_draw.py and duel_draw.py. It builds on maths_duel.py, which has the music, timing and small helpers.

The history was checked mainly against John Emsley's book on phosphorus (first chapter), Fritz Krafft's history of its discovery
(Angewandte Chemie, 1969) and Robert Boyle's own account of 1680. Shaky: the size of Brand's barrels, the exact year, and whether his wife
was ill. The jokes on screen are made up. The table of elements uses the columns and weights of Mendeleev's own table of 1871.
"""
import math
import os
import sys

import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wide_maths as WM  # noqa: E402,F401  (first: it sets the page size)
import duel_draw as D  # noqa: E402
import maths_duel as MD  # noqa: E402
import newton_leibniz as NL  # noqa: E402
import phosphorus_draw as P  # noqa: E402
from archimedes_pi import box, label, path  # noqa: E402
from duel_draw import CREAM, GOLD, INK, LILAC, MINT, PAPER, PI, RED, STONE, WOOD, YEL, rays, rect  # noqa: E402
from maths_duel import bubble, confetti, crowd, tag  # noqa: E402
from newton_leibniz import cross, hand, stamp  # noqa: E402
from pendulum_video import arrow, ease, fill, font, lerp, mix, pen, pop, text  # noqa: E402
from phosphorus_draw import GREEN, SKY, WEE, dim, glow, person  # noqa: E402
from phosphorus_script import SCRIPT  # noqa: E402

MID, W, H = 960, 1920, 1080

# Mendeleev's columns 1 to 7, two rows to a long period, with his weights of 1871
ROWS = [[("Li", "7"), ("Be", "9.4"), ("B", "11"), ("C", "12"), ("N", "14"), ("O", "16"), ("F", "19")],
        [("Na", "23"), ("Mg", "24"), ("Al", "27.3"), ("Si", "28"), ("P", "31"), ("S", "32"), ("Cl", "35.5")],
        [("K", "39"), ("Ca", "40"), ("Sc", "44"), ("Ti", "48"), ("V", "51"), ("Cr", "52"), ("Mn", "55")],
        [("Cu", "63"), ("Zn", "65"), ("Ga", "68"), ("Ge", "72"), ("As", "75"), ("Se", "78"), ("Br", "80")]]
GAPS = {"Sc": "45", "Ga": "69.7", "Ge": "72.6"}                    # not found yet: he guessed the weight above, this is what it turned out to be
COLS = (RED, 0xFF9F5A, YEL, 0xB8E07A, MINT, SKY, LILAC)


def shape(c, pts, col, w=8, close=True):
    p = path(pts, close)
    c.drawPath(p, fill(col))
    c.drawPath(p, pen(INK, w))


def pole(c, x0, y0, x1, y1, w=14, col=WOOD):
    c.drawLine(x0, y0, x1, y1, pen(INK, w + 12))
    c.drawLine(x0, y0, x1, y1, pen(col, w))


def silhouette(c, x, y, s, col, arm=8):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawPath(path([(-60, -270), (60, -270), (100, -10), (-100, -10)]), fill(col))
    for k in (-1, 1):
        c.save()
        c.translate(k * 66, -254)
        c.rotate(-k * (arm if k > 0 else 10))
        c.drawRoundRect(rect(-17, -10, 34, 140), 17, 17, fill(col))
        c.restore()
        c.drawRoundRect(rect(k * 34 - 26, -22, 52, 22), 8, 8, fill(col))
    c.drawRoundRect(rect(-48, -384, 96, 112), 40, 40, fill(col))
    c.drawCircle(0, -392, 34, fill(col))
    c.restore()


def chicken(c, x, y, s, t):
    c.save()
    c.translate(x, y + 5 * math.sin(t * 9))
    c.scale(s, s)
    for k in (-1, 1):
        c.drawLine(k * 24, 60, k * 24 + 6 * math.sin(t * 12 + k), 118, pen(0xF2A23A, 12))
    c.drawOval(rect(-90, -60, 180, 130), fill(0xFFFFFF))
    c.drawOval(rect(-90, -60, 180, 130), pen(INK, 8))
    shape(c, [(-80, -20), (-140, -80), (-110, 10)], 0xFFFFFF)
    for i in range(3):
        c.drawCircle(56 + 17 * i, -132 - 9 * (i == 1), 16, fill(RED))
    c.drawCircle(76, -86, 45, fill(0xFFFFFF))
    c.drawCircle(76, -86, 45, pen(INK, 8))
    shape(c, [(116, -96), (160, -80), (116, -66)], 0xF2A23A, 6)
    c.drawCircle(88, -96, 8, fill(INK))
    c.drawArc(rect(-50, -30, 80, 62), 10, 150, False, pen(INK, 7))
    c.restore()


def bird(c, x, y, t, col, flap=30, upside=False):
    c.save()
    c.translate(x, y)
    c.scale(1, -1 if upside else 1)
    c.drawOval(rect(-44, -26, 88, 52), fill(col))
    c.drawOval(rect(-44, -26, 88, 52), pen(INK, 6))
    shape(c, [(-14, -6), (22, -6), (4, -26 - flap * math.sin(t * 22))], mix(col, 0xFFFFFF, 0.25), 5)
    shape(c, [(42, -8), (66, 0), (42, 8)], YEL, 4)
    c.drawCircle(26, -8, 5, fill(CREAM))
    c.restore()


def suitcase(c, x, y, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawArc(rect(-30, -116, 60, 56), 180, 180, False, pen(INK, 14))
    box(c, -80, -90, 160, 100, 0x9A5A36, 12)
    for k in (-1, 1):
        c.drawRect(rect(k * 48 - 7, -87, 14, 94), fill(GOLD))
    c.restore()


def coat(c, x, y, s, rot=0.0):
    """The velvet coat with nobody in it, hanging from (x, y)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rotate(rot)
    shape(c, [(-66, 0), (66, 0), (120, 310), (-120, 310)], 0x5B2A78)
    for k in (-1, 1):
        box(c, k * 96 - 28, 12, 56, 180, 0x5B2A78, 18)
        c.drawLine(k * 16, 10, k * 30, 300, pen(GOLD, 8))
    c.restore()


def doorway(c, x, y, s):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    box(c, -150, -480, 300, 480, 0x4A3022, 8)
    c.drawRect(rect(-128, -458, 256, 458), fill(0x1A1420))
    c.restore()


def door(c, x, y, s, gap=0.0, col=0x7A4B2A):
    """A front door standing on (x, y), its hinge on the left; gap: how far open."""
    c.save()
    c.translate(x - 128 * s, y)
    c.scale(s * (1 - 0.8 * gap), s)
    box(c, 0, -458, 256, 458, col, 6)
    for i in range(2):
        c.drawRoundRect(rect(34, -420 + 210 * i, 188, 170), 8, 8, pen(mix(col, INK, 0.4), 9))
    c.drawCircle(222, -226, 15, fill(GOLD))
    c.drawCircle(222, -226, 15, pen(INK, 5))
    c.restore()


def note(c, x, y, w, h, rows, k=1.0, rot=0.0):
    """A piece of paper with big words on it. rows: (words, size, colour)."""
    if k <= 0.01:
        return
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    c.rotate(rot)
    D.page(c, 0, 0, w, h)
    for i, (s, size, col) in enumerate(rows):
        text(c, s, 0, -h / 2 + h * (i + 0.7) / (len(rows) + 0.4), size, col, 1, "cap")
    c.restore()


def moth(c, x, y, t):
    f = abs(math.sin(t * 20))
    for k in (0, 1):
        c.drawOval(rect(x - 34 * f * (1 - k), y - 16, 34 * f, 32), fill(0xCFC7B0))
        c.drawOval(rect(x - 34 * f * (1 - k), y - 16, 34 * f, 32), pen(INK, 4))
    c.drawLine(x, y - 14, x, y + 14, pen(INK, 9))


def street(c, sky=0, y=820, col=None):
    P.hamburg(c, sky)
    c.drawRect(rect(-200, y, 2400, 500), fill(col if col else (0xB59A78, 0x3A3658, 0x140A10)[sky]))
    c.drawLine(-200, y, 2200, y, pen(INK, 8))


def ground(c, y=846, col=0x241A34):
    """A dark floor in front of the dark places, so that people stand on something."""
    c.drawRect(rect(-200, y, 2400, 500), fill(col))


class Film(MD.Film):
    SCRIPT = SCRIPT
    SAY = {"g7": "By now it had a name, phosphorus. It's Greek, and it means light-bearer."}    # after a full stop the voice says Vosphorus
    NUMBERS = {("sixteen", "sixtynine"): "1669", ("sixteen", "thirty"): "1630", ("sixteen", "seventyfive"): "1675", ("sixteen", "seventysix"): "1676", ("sixteen", "eightyone"): "1681",
               ("seventeen", "seventytwo"): "1772", ("eighteen", "thirty"): "1830", ("eighteen", "eightyeight"): "1888", ("nineteen", "seventyfour"): "1974",
               ("fourteen", "hundred"): "1,400"}
    SCENES = [
        ("a1", 0, "boiling"), ("a2", -0.15, "first_glow"), ("a3", -0.15, "shines"), ("a4", -0.15, "kings"), ("a4:light", -0.35, "strike"), ("a4:destroy", -0.45, "jaw"), ("a4:right", -0.4, "inside_you"),
        ("a5", -0.15, "gold_bucket"), ("a5!", 0.15, "title"),
        ("b1", -0.2, "doctor"), ("b2", -0.15, "alchemy"), ("b3", -0.15, "four_cards"), ("b4", -0.15, "yellow"), ("b5", -0.15, "recipe_book"), ("b6", -0.15, "broke"), ("b6:he", -0.2, "wedding"), ("b7", -0.15, "chimney"),
        ("c1", -0.2, "stink"), ("c2", -0.15, "for_nothing"), ("c3", -0.15, "boil_down"), ("c4", -0.15, "drops"), ("c5", -0.15, "cold_fire"), ("c6", -0.15, "fire_card"), ("c6!", 0.3, "dance"),
        ("c7", -0.15, "five_barrels"), ("c8", -0.15, "eleven_years"), ("c9", -0.15, "salt"),
        ("d1", -0.2, "tell_world"), ("d3", -0.15, "no_gold"), ("d4", -0.15, "nosy"), ("d5", -0.15, "wont_say"), ("d5:so", -0.2, "guess_what"), ("d6", -0.15, "coin_eyes"), ("d7", -0.15, "coach"), ("d7:sat", -0.35, "deal"),
        ("d9", -0.15, "its_him"), ("d10", -0.15, "wife_ill"), ("d11", -0.15, "sold"), ("d12", -0.15, "one_clue"),
        ("e1", -0.2, "cart"), ("e2", -0.15, "berlin"), ("e3", -0.15, "glow_worm"), ("e4", -0.15, "tour"), ("e4:london", -0.4, "london"), ("e5", -0.15, "almond"), ("e6", -0.15, "hero"),
        ("f1", -0.2, "leibniz"), ("f2", -0.15, "wanted"), ("f3", -0.15, "letters_in"), ("f4", -0.15, "report"), ("f5", -0.15, "soldiers"), ("f6", -0.15, "salute"), ("f7", -0.15, "fog"),
        ("f8", -0.15, "treasure"), ("f9", -0.15, "hole"), ("f9:hand", -0.5, "bar"), ("f9!", 0.3, "walk_home"),
        ("g1", -0.2, "cracked"), ("g2", -0.15, "body_part"), ("g4", -0.15, "teenager"), ("g4:went", -0.25, "godfrey"), ("g5", -0.15, "hotter"), ("g6", -0.15, "business"), ("g7", -0.15, "greek_name"),
        ("h1", -0.2, "dust"), ("h2", -0.15, "weighs_more"), ("h3", -0.15, "log"), ("h4", -0.15, "grabbing"), ("h5", -0.15, "card_burns"), ("h6", -0.15, "simpler"), ("h7", -0.15, "ring"), ("h8", -0.15, "found"),
        ("h8:people", -0.2, "cave"), ("h9", -0.15, "statue"),
        ("i1", -0.2, "mendeleev"), ("i2", -0.15, "table"), ("i5", -0.15, "protons"), ("i6", -0.15, "never_gold"), ("i8", -0.15, "why_glow"),
        ("j1", -0.2, "match"), ("j2", -0.15, "easy_fire"), ("j2:but", -0.35, "fumes"), ("j3", -0.15, "walkout"), ("j4", -0.15, "matchbox"), ("j5", -0.15, "red_sky"),
        ("k1", -0.2, "in_you"), ("k3", -0.15, "dna"), ("k4", -0.15, "farm"), ("k5", -0.15, "guess"), ("k7", -0.15, "giant_star"), ("k8", -0.15, "cas_a"), ("k9", -0.15, "empty"), ("k11", -0.15, "tell_or_sell")]

    # ================================================== a. the glow
    def boiling(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        rich = self.q("a1:rich-0.3", 0.4)
        for i, (x, y, s) in enumerate(((150, 900, 1.15), (370, 930, 1.25), (1790, 910, 1.2))):
            P.barrel(c, x, y, s, stink=0.8, t=N + i)
        P.pot(c, 860, 960, 1.35, N)
        a = 78 + 16 * math.sin(N * 3.2)
        person(c, 1330, 950, 1.65, "brand", a, 14, -0.7, "ok" if rich < 0.5 else "smug", N, peg=True)
        hx, hy = hand(1330, 950, 1.65, -1, a)
        pole(c, hx + 10, hy - 70, 880 + 80 * math.sin(N * 3.2), 520, 17)
        tag(c, "HAMBURG, 1669", 330, 110, self.p("a1:hamburg+0.1"), 64)
        if rich > 0:
            for x, y, r in ((1470, 310, 14), (1520, 260, 22)):
                c.drawCircle(x, y, r * rich, fill(PAPER))
                c.drawCircle(x, y, r * rich, pen(INK, 5))
            box(c, 1520, 50, 330 * rich, 180, PAPER, 70)
            P.gold_bar(c, 1685, 190, 0.8 * rich, N)

    def first_glow(self, c, u, t):
        N = self.now
        at = self.when("a2:this")
        P.lab(c, 1)
        gold = self.p("a2:gold-0.1") * (1 - self.q("a2:what-0.1", 0.3))
        dark = self.q("a2:gets-0.5", 0.6)
        lit = self.q("a2:this", 0.25)
        big = self.q("a2:this+0.4", 2.2)
        P.pot(c, 480, 960, 1.2, N, fire=1 - dark, boil=1 - dark)
        D.table(c, 1010, 820, 420, 130)
        dim(c, 0.82 * dark * (1 - 0.45 * big))
        glow(c, 1010, 740, 1500 * big, GREEN, 0.42 * big)
        person(c, 1440, 950, 1.65, "brand", lerp(14, 60, lit), lerp(14, 60, lit), -0.8, "shock" if lit > 0.3 else "ok", N, peg=lit < 0.3, green=0.75 * lit)
        dim(c, 0.6 * dark * (1 - lit))
        v = min(1, max(0, (N - at + 0.45) / 0.45))
        if 0 < v < 1:
            P.drop(c, 1010, lerp(120, 730, v * v), 26, GREEN)
            glow(c, 1010, lerp(120, 730, v * v), 130, GREEN, 0.8)
        P.jar(c, 1010, 794, 1.35, N, lit, lit > 0)
        if gold > 0.01:
            P.gold_bar(c, 1010, 420, 1.7 * gold, N)

    def shines(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        after = N - self.when("a3:bursts")
        fl = ease(after, 0, 0.15) * (1 - ease(after, 1.3, 0.5))
        dim(c, 0.55 * (1 - 0.6 * fl))
        glow(c, 720, 700, 1200, GREEN, 0.4)
        person(c, 1290, 960, 1.7, "brand", 60, 24, -0.8, "shock" if after > 0 else "ok", N, green=0.6, soot=ease(after, 0.3, 0.3),
               smoke=ease(after, 1.0, 0.5))
        D.table(c, 720, 860, 620, 130)
        P.jar(c, 720, 834, 1.5, N)
        P.flames(c, 720, 600, 2.6, N, 0.5, fl)
        label(c, "NEVER SEEN BEFORE", MID, 120, 110, GREEN, 1, self.p("a3:nobody"))

    def kings(self, c, u, t):
        N = self.now
        P.court(c, 1)
        ground(c)
        glow(c, 960, 620, 1200, GREEN, 0.45)
        person(c, 1330, 950, 1.7, "king", 70, 60, -0.7, "shock", N, green=0.4, crown=True)
        person(c, 560, 950, 1.55, "kraft", 14, 78, 0.7, "smug", N, green=0.3)
        hx, hy = hand(560, 950, 1.55, 1, 78)
        P.jar(c, hx + 40, hy + 40, 1.3, N)

    def strike(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x120A0E))
        k = ease(t, 0.15, 0.25)
        glow(c, 960, 400, 1100 * k, 0xFF9A3D, 0.6)
        P.matchstick(c, 960, 430, 1.9, N, k, -6)

    def jaw(self, c, u, t):
        N = self.now
        P.factory(c)
        dim(c, 0.35)
        glow(c, 960, 640, 560, 0x8FC7A0, 0.35)
        person(c, 960, 1010, 2.0, "worker", 168, 12, -0.2, "sad", N)
        dim(c, 0.35)

    def inside_you(self, c, u, t):
        N = self.now
        k = self.q("a4:inside-0.1", 0.35)
        c.drawRect(rect(-200, -200, 2400, 1500), fill(mix(0x2F6FC0, 0x07121C, k)))
        rays(c, MID, 500, 1500, N, CREAM, 0.08)
        if k < 1:
            person(c, MID, 960, 1.95, "modern", 40, 40, 0, "ok", N, a=1 - k)
        if k > 0:
            P.skeleton(c, MID, 960, 1.95, N, k)
        label(c, "YOU", 1500, 300, 150, YEL, 1, pop(t, 0.2))
        arrow(c, 1390, 370, 1210, 480, YEL, 18, ease(t, 0.3, 0.2))

    def gold_bucket(self, c, u, t):
        N = self.now
        P.lab(c, 0)
        look, g = self.q("a5:looked-0.2", 0.4), self.q("a5:gold", 0.4)
        person(c, 700, 950, 1.7, "brand", 14, lerp(20, 70, look), 0.7, "squint", N, peg=True, lean=8 * look)
        P.bucket(c, 1220, 950, 2.4, shine=0.5 * g, t=N)
        for i in range(6):
            P.sparkle(c, 1080 + 56 * i, 540 - 50 * (i % 3) - 20 * math.sin(N * 3 + i), 34 * max(0, math.sin(N * 4 + i * 1.3)) * g, YEL)

    def title(self, c, u, t):
        N = self.now
        P.hamburg(c, 1)
        dim(c, 0.45)
        glow(c, MID, 480, 1000, GREEN, 0.25)
        for s, y, size, col, at in (("THE MAN WHO", 150, 120, CREAM, 0.1), ("BOILED WEE", 330, 220, WEE, 0.4), ("TO FIND", 520, 110, CREAM, 0.9)):
            label(c, s, MID, y, size, col, 1, pop(t, at, 0.35))
        k = pop(t, 1.3, 0.4)
        if k:
            f = font("cap", 250)
            g, o, ld = (f.measureText(q) for q in ("G", "O", "LD"))
            x = MID - (g + o + ld) / 2
            label(c, "G", x + g / 2 - 8, 740, 250, GOLD, 1, k)
            label(c, "LD", x + g + o + ld / 2 + 8, 740, 250, GOLD, 1, k)
            P.bucket(c, x + g + o / 2, 836, 1.12 * k, GOLD)
            glow(c, x + g + o / 2, 700, 200, GREEN, 0.5 + 0.2 * math.sin(N * 4))

    # ================================================== b. why wee?
    def doctor(self, c, u, t):
        N = self.now
        street(c, 0, 850)
        box(c, 1000, -60, 1100, 916, 0xD9A05A, 6)
        doorway(c, 1230, 856, 1.25)
        door(c, 1230, 856, 1.25)
        s = self.p("b1:there's")
        c.save()
        c.translate(1650, 130)
        c.rotate(3 * math.sin(N * 1.7))
        for k in (-1, 1):
            c.drawLine(k * 150, -60, k * 150, 60, pen(INK, 9))
        box(c, -240, 60, 480, 230, 0x23483C, 14)
        text(c, "DOCTOR", -12, 128, 84, CREAM, 1, "cap")
        text(c, "BRAND", 0, 222, 84, GOLD, 1, "cap")
        label(c, "*", 212, 126, 130, RED, 1, s)
        c.restore()
        person(c, 600, 950, 1.75, "brand", 14, lerp(14, 74, min(1, self.p("b1:doctor-0.2"))), 0.5, "smug" if s < 0.1 else "squint", N, talk=s < 0.1)
        note(c, 1660, 620, 480, 210, [("* NEVER FINISHED", 42, RED), ("THE TRAINING", 42, RED)], self.p("b1:finished-0.2"), -3)

    def alchemy(self, c, u, t):
        N = self.now
        P.lab(c, 0)
        person(c, 420, 950, 1.7, "brand", 40 + 9 * math.sin(N * 3), 30, 0.7, "ok", N, talk=t < 2)
        k = self.p("b2:alchemists-0.2")
        if k <= 0:
            label(c, "ALCHEMY", 1180, 300, 170, YEL, 1, self.p("b2:alchemy"))
            return
        for x, y, r in ((610, 330, 18), (680, 280, 28)):
            c.drawCircle(x, y, r, fill(PAPER))
            c.drawCircle(x, y, r, pen(INK, 6))
        c.save()
        c.translate(1230, 440)
        c.scale(k, k)
        c.translate(-1230, -440)
        box(c, 730, 90, 1000, 670, PAPER, 130)
        turn = self.q("b2:gold-0.35", 0.35)
        sx = lerp(950, 1270, self.q("b2:turn-0.2", 0.7))
        glow(c, 1400, 390, 260 * turn, YEL, 0.5)
        P.spoon(c, 1400, 400, 1.2, turn, 0)
        r = self.p("b2:philosopher's")
        if r:
            glow(c, sx, 420, 190, 0xFF5A7A, 0.6)
            shape(c, [(sx + 74 * r * math.cos(i * PI / 3 + 0.3), 420 + 74 * r * math.sin(i * PI / 3 + 0.3)) for i in range(6)], 0xE0375A)
            c.drawLine(sx - 24, 386, sx + 6, 376, pen(0xFFC9D4, 10))
        text(c, "THE PHILOSOPHER'S STONE", 1230, 190, 52, 0xB02A48, self.q("b2:philosopher's", 0.3), "cap")
        text(c, "CHEAP METAL" if turn < 0.5 else "GOLD!", 1400, 690, 58, INK, self.q("b2:cheap", 0.3), "cap")
        c.restore()

    def four_cards(self, c, u, t):
        N = self.now
        P.lab(c, 0)
        many = self.q("b3:most-0.2", 0.4)
        if many < 1:
            k = self.p("b3:nobody-0.3") * (1 - many)
            person(c, 500, 950, 1.6, "brand", 14, 100, 0.5, "smug", N, a=1 - many)
            hx, hy = hand(500, 950, 1.6, 1, 100)
            if k > 0.01:
                chicken(c, hx + 120, hy - 60, 1.35 * k, N)
                label(c, "WHAT IS", 1500, 110, 84, YEL, 1, k)
                label(c, "THIS MADE OF?", 1500, 205, 84, YEL, 1, k)
            person(c, 1420, 950, 1.4, "b", 60 + 10 * math.sin(N * 5), 60 + 10 * math.sin(N * 5), 0, "shock", N, a=1 - many)
        if many > 0:
            for i, w in enumerate(("earth", "air", "fire", "water")):
                f = ease(N, self.when("b3:" + w) - 0.22, 0.3)
                P.card(c, 330 + 420 * i, 470 + 700 * (1 - many) + 8 * math.sin(N * 2 + i), 1.6, w, 2 * math.sin(N + i), 2 * f - 1, t=N)

    def yellow(self, c, u, t):
        N = self.now
        P.lab(c, 0)
        w, g, idea = self.p("b4:wee-0.2"), self.p("b4:gold-0.15"), self.p("b4!-0.35")
        look = -0.8 if N < self.when("b4:gold") - 0.2 else 0.8 if not idea else 0
        person(c, MID, 960, 1.7, "brand", 30, 30, look, "smug" if idea else "ok", N)
        D.table(c, MID, 860, 1500, 130)
        if w:
            c.save()
            c.translate(440, 834)
            c.scale(1.9 * w, 1.9 * w)
            c.drawRoundRect(rect(-58, -100, 116, 98), 22, 22, fill(WEE))
            c.drawRoundRect(rect(-58, -138, 116, 138), 26, 26, pen(INK, 7))
            c.drawLine(-36, -106, -36, -48, pen(0xFFFFFF, 9, 0.7))
            box(c, -40, -168, 80, 34, 0xB07A48, 8)
            c.restore()
        if g:
            P.gold_bar(c, 1450, 834, 1.5 * g, N)
        label(c, "YELLOW", 440, 360, 100, WEE, 1, self.p("b4:yellow"))
        label(c, "YELLOW", 1450, 540, 100, GOLD, 1, self.p("b4:yellow#2"))
        if idea:
            D.candle(c, MID, 230, 1.3 * idea, N)

    def recipe_book(self, c, u, t):
        N = self.now
        P.lab(c, 0)
        k = pop(t, 0.1, 0.4)
        c.save()
        c.translate(720, 470)
        c.scale(k, k)
        box(c, -570, -370, 1140, 760, 0x6B3A2A, 18)
        for e in (-540, 6):
            box(c, e, -346, 534, 706, PAPER, 8)
        text(c, "RECIPES", -272, -230, 92, INK, 1, "cap")
        text(c, "1630", -272, -110, 110, RED, self.q("b5:sixteen", 0.3), "cap")
        for i in range(6):
            c.drawLine(-470, 52 * i, -90 - 60 * (i % 3), 52 * i, pen(0xC9BB98, 11))
        text(c, "HOW TO MAKE", 272, -266, 48, INK, 1, "cap")
        text(c, "SILVER", 272, -176, 100, 0x7C8296, self.q("b5:silver-0.2", 0.3), "cap")
        w = min(1, self.p("b5:wee-0.2"))
        for i, n in enumerate(("+ wee", "+ alum", "+ saltpetre")):
            text(c, n, 80, -60 + 84 * i, 58, 0x7A5A2A, w, "cap", 0)
        P.drop(c, 350, -56, 30, WEE, w)
        c.restore()
        stamp(c, "DOESN'T WORK", 760, 610, 110, RED, min(1, self.p("b5:didn't", 0.25)), -9)
        idea = self.p("b5:ideas-0.2")
        person(c, 1590, 950, 1.5, "brand", 20, 20 + 110 * min(1, idea), -0.6, "smug" if idea else "ok", N)
        if idea:
            D.candle(c, 1590, 230, 1.3 * idea, N)

    def broke(self, c, u, t):
        N = self.now
        P.lab(c, 0)
        person(c, 560, 950, 1.7, "brand", 60, 60, 0.6, "sad" if N < self.when("b6:method") else "smug", N)
        P.chest(c, 1240, 930, 1.6, 0.0)
        moth(c, 1240 + 60 * math.sin(N * 2), 400 + 40 * math.sin(N * 3), N)
        label(c, "MONEY: 0", 1240, 200, 120, RED, 1, self.p("b6:money"))

    def wedding(self, c, u, t):
        N = self.now
        D.nave(c)
        confetti(c, N)
        person(c, 460, 950, 1.65, "wife1", 14, 30, 0.6, "ok", N)
        person(c, 850, 950, 1.65, "brand", 30, 14, 0.8, "smug", N)
        P.chest(c, 1420, 930, 1.6 * self.p("b6:married-0.1"), 1.0, True)
        for i in range(5):
            v = (N * 0.5 + i / 5) % 1
            P.heart(c, 1180 + 110 * i, 460 - 260 * v, 24 + 6 * (i % 2), RED, 1 - v)

    def chimney(self, c, u, t):
        N = self.now
        P.lab(c, 0)
        box(c, 760, -140, 400, 700, 0x6A5148, 6)                  # a chimney over a fireplace
        for i in range(8):
            for j in range(4):
                c.drawRoundRect(rect(778 + 94 * j, -90 + 80 * i, 80, 64), 8, 8, pen(0x4A362F, 6))
        box(c, 700, 540, 520, 60, 0x8A6E5A, 8)
        box(c, 760, 600, 400, 270, 0x1E1518, 4)
        P.flames(c, 960, 868, 1.7, N)
        two = self.q("b7:then-0.2", 0.5)
        for i in range(16):
            v = (N * 0.55 + i / 16) % 1
            q = min(1, v * 1.7)
            c.save()
            c.translate(lerp(500, 960, q) + 26 * math.sin(i * 2 + N * 3) * q, 720 - 900 * max(0, v - 0.45) * 1.8 - 90 * math.sin(PI * q))
            c.scale(max(0.15, abs(math.cos(N * 6 + i))), 1)
            D.coin(c, 0, 0, 27, 1 - 0.7 * v)
            c.restore()
        P.chest(c, 440, 930, 1.15, 1 - 0.95 * self.q("b7:first", 2.0) + 0.95 * self.q("b7:started", 0.4))
        person(c, 180, 950, 1.35, "brand", 14, 50 + 20 * math.sin(N * 5), 0.7, "ok", N)
        if two > 0:
            put = self.q("b7:started-0.1", 0.5)
            x = lerp(2150, 1530, two)
            person(c, x, 950, 1.7, "margaretha", 14, 14, -0.7 if put < 0.5 else 0, "ok" if put < 0.3 else "squint", N, walk=N * 9 if two < 1 else None)
            suitcase(c, x + 190, lerp(860, 945, put), 1.1)
            tag(c, "MARGARETHA", 1540, 110, self.p("b7:margaretha"), 64)
            P.barrel(c, 1290, 930, 1.0, stink=1, t=N)

    # ================================================== c. cold fire
    def stink(self, c, u, t):
        N = self.now
        street(c, 0, 800)
        bad = self.q("c1:let", 1.4)
        person(c, 230, 950, 1.55, "brand", 14, lerp(14, 85, self.q("c1:collected-0.3", 0.3)), 0.6, "smug", N, peg=bad > 0.2)
        for i in range(7):
            P.barrel(c, 600 + 210 * i, 900 + 24 * (i % 2), 1.15 * self.p("c1:collected%+.2f" % (0.07 * i - 0.25), 0.3), stink=bad, t=N + i)
        for i in range(4):
            note(c, 760 + 300 * i, 170, 210, 190, [("DAY", 40, INK), (str((1, 3, 6, 10)[i]), 96, RED)], self.p("c1:days%+.2f" % (0.16 * i - 0.2)), 4 * math.sin(i * 2))
        v = N - self.when("c1:really") + 0.1                      # a passing bird
        if v > -1.5:
            fall = max(0, v)
            bird(c, 1300 - 260 * max(0, -v) + 130 * max(0, fall - 1.1), min(870, 420 + 900 * fall * fall), N, 0x3A4468, 30 if v < 0 else 6, 0 < fall < 0.95)

    def for_nothing(self, c, u, t):
        N = self.now
        P.lab(c, 0)
        for i in range(3):
            P.barrel(c, 220 + 270 * i, 930, 1.3, stink=1, t=N + i)
        k = self.p("c2:fresh-0.15")
        if k:
            P.bucket(c, 1040, 930, 1.6 * k)
            label(c, "FRESH", 1040, 540, 76, MINT, 1, k)
        z = 1 + 0.10 * self.q("c2:he", 1.6)
        person(c, 1480, 960, 1.7 * z, "margaretha", 14, 14, 0 if N > self.when("c2:he") else -0.7, "squint", N, folded=True)
        stamp(c, "NOT NEEDED", 600, 300, 120, RED, min(1, self.p("c2:nothing-0.2", 0.25)), -8)

    def boil_down(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        syr, hot = self.q("c3:syrup-0.9", 1.0), self.q("c3:hotter-0.2", 2.2)
        col = mix(mix(WEE, 0xA8641E, syr), 0x241A1C, self.q("c3:left-0.4", 0.8))
        c.save()
        c.translate(5 * hot * math.sin(N * 50), 0)
        P.pot(c, 860, 960, 1.6, N, 1 - 0.3 * syr, col, 1 + 0.5 * hot, hot)
        c.restore()
        person(c, 1520, 950, 1.5, "brand", 60 + 20 * hot, 30, -0.7, "ok" if hot < 0.5 else "shock", N, peg=True)
        c.drawCircle(270, 270, 150, fill(PAPER))                  # a spinning clock
        c.drawCircle(270, 270, 150, pen(INK, 12))
        for i in range(12):
            a = i * PI / 6
            c.drawLine(270 + 118 * math.sin(a), 270 + 118 * math.cos(a), 270 + 134 * math.sin(a), 270 + 134 * math.cos(a), pen(INK, 9))
        q = t * 2 + 14 * hot
        c.drawLine(270, 270, 270 + 76 * math.sin(q / 12), 270 - 76 * math.cos(q / 12), pen(INK, 15))
        c.drawLine(270, 270, 270 + 112 * math.sin(q), 270 - 112 * math.cos(q), pen(RED, 10))
        if N > self.when("c3:hotter"):
            label(c, "HOTTER!", 1430, 130, 130, RED, 1, self.p("c3:hotter") * (1 + 0.06 * math.sin(N * 20)))
        elif N > self.when("c3:cooked"):
            label(c, "BLACK SLUDGE", 1430, 130, 110, YEL, 1, self.p("c3:left-0.3"))
        else:
            label(c, "THICK SYRUP", 1430, 130, 110, YEL, 1, self.p("c3:syrup-0.3"))

    def drops(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        dim(c, 0.4)
        P.flames(c, 520, 930, 1.5, N, 1.0)
        neck = skia.Path()                                        # a big glass flask with a long bent neck
        neck.moveTo(500, 520)
        neck.cubicTo(560, 260, 900, 330, 1130, 560)
        c.drawPath(neck, pen(INK, 92))
        c.drawPath(neck, pen(0x6E8FA0, 76))
        c.drawCircle(520, 640, 200, fill(0x6E8FA0))
        c.drawCircle(520, 640, 200, pen(INK, 9))
        ball = skia.Path()
        ball.addCircle(520, 640, 194)
        c.save()
        c.clipPath(ball, True)
        c.drawRect(rect(300, 720, 440, 200), fill(0x241A1C))
        c.restore()
        go = self.q("c4:white-0.4", 0.6)
        for i in range(26):
            v = (N * 0.45 + i / 26) % 1
            if v < 0.3:
                x, y = 520 + 90 * math.sin(i * 2.3), 700 - 500 * v
            else:
                q = (v - 0.3) / 0.7
                x, y = ((1 - q) ** 3 * a + 3 * (1 - q) ** 2 * q * b + 3 * (1 - q) * q * q * d + q ** 3 * e for a, b, d, e in ((500, 560, 900, 1130), (520, 260, 330, 560)))
            c.drawCircle(x, y, 26 + 8 * math.sin(i), fill(0xFFFFFF, 0.5 * go))
        g = self.q("c4:glowing-0.3", 0.3)
        D.table(c, 1150, 880, 380, 80)
        if g > 0:
            for i in range(3):
                v = (N * 1.3 + i / 3) % 1
                P.drop(c, 1140, 600 + 170 * v * v, 17, GREEN, g)
                glow(c, 1140, 600 + 170 * v * v, 90, GREEN, 0.6 * g)
        P.jar(c, 1140, 854, 1.2, N, g, g > 0.5)
        person(c, 1600, 950, 1.5, "brand", 50, 50, -0.8, "shock", N, green=0.6 * g)
        note(c, 1610, 150, 560, 230, [("DON'T TRY THIS.", 54, RED), ("Poisonous, and", 42, INK), ("it catches fire", 42, INK)], self.p("c4+0.2"), 2)

    def cold_fire(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        dim(c, 0.5)
        glow(c, 960, 520, 1300, GREEN, 0.4)
        person(c, 960, 1000, 1.8, "brand", 160, 160, 0.4 * math.sin(N * 0.9), "ok", N, green=0.6)
        P.jar(c, 960 + 40 * math.sin(N * 0.9), 262 + 8 * math.sin(N * 2), 1.25, N)
        label(c, "COLD FIRE", 360, 460, 100, GREEN, 1, self.p("c5:cold"))
        k = self.p("c5:couldn't-0.1")
        if k:                                                     # a thermometer that does nothing
            c.save()
            c.translate(1560, 600)
            c.scale(k * 1.2, k * 1.2)
            box(c, -30, -300, 60, 320, PAPER, 30)
            c.drawCircle(0, 40, 54, fill(SKY))
            c.drawCircle(0, 40, 54, pen(INK, 8))
            c.drawLine(0, 30, 0, -40, pen(SKY, 26))
            for i in range(6):
                c.drawLine(8, -70 - 38 * i, 26, -70 - 38 * i, pen(INK, 6))
            c.restore()
            label(c, "NOT HOT", 1560, 790, 84, SKY, 1, k)

    def fire_card(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        dim(c, 0.45)
        glow(c, 960, 700, 1100, GREEN, 0.4)
        D.table(c, 960, 880, 520, 90)
        person(c, 430, 950, 1.7, "brand", 14, 80, 0.8, "shock" if N < self.when("c6:one") else "smug", N, green=0.6, talk=True)
        P.jar(c, 960, 854, 1.8, N)
        for i, w in enumerate(("earth", "air", "water")):
            k = self.p("c6:four%+.2f" % (0.1 * i - 0.2))
            if k:
                P.card(c, 1340 + 215 * i, 360, 0.85 * k, w, 4 * (i - 1), 1, t=N)
        v = self.q("c6:fire-0.3", 0.8)
        P.card(c, lerp(1500, 960, v), lerp(-250, 270, v) + 8 * math.sin(N * 2), 1.3, "fire", 360 * (1 - v), t=N)

    def dance(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        dim(c, 0.62)
        px = 960 + 420 * math.sin(t * 1.35)
        ang = 105 + 55 * math.sin(t * 5.4)

        def at(s):                                                # where his right hand is
            x = 960 + 420 * math.sin(s * 1.35)
            return hand(x, 960 - 50 * abs(math.sin(s * 5)), 1.6, 1, 105 + 55 * math.sin(s * 5.4))
        for i in range(60, 0, -1):
            if t - i * 0.03 > 0:
                a, b = at(t - (i - 1) * 0.03), at(t - i * 0.03)
                c.drawLine(*a, *b, pen(GREEN, 22 * (1 - i / 60) + 2, 0.75 * (1 - i / 60)))
                if i % 4 == 0:
                    glow(c, *b, 110, GREEN, 0.4 * (1 - i / 60))
        person(c, px, 960 - 50 * abs(math.sin(t * 5)), 1.6, "brand", 60 + 50 * math.sin(t * 5.4), ang, 0.8 * math.sin(t * 2), "ok", N, green=0.6, walk=t * 9, talk=True)
        x, y = at(t)
        P.jar(c, x, y + 60, 0.9, N)

    def five_barrels(self, c, u, t):
        N = self.now
        P.lab(c, 0)
        if N < self.when("c7:five") - 0.3:
            person(c, MID, 950, 1.6, "brand", 60, 60, 0, "ok", N, peg=True)
            label(c, "HOW MUCH WEE?", MID, 130, 130, WEE, 1, self.p("c7:much"))
        for i in range(5):
            k = self.p("c7:five%+.2f" % (0.1 * i - 0.25), 0.3)
            if k:
                P.barrel(c, 190 + 245 * i, 930, 1.4 * k, stink=0.6, t=N + i)
                label(c, str(i + 1), 190 + 245 * i, 440, 84, YEL, 1, k)
        label(c, "=", 1440, 760, 150, CREAM, 1, self.p("c7:one-0.1"))
        v = min(1, max(0, (N - self.when("c7:lump") + 0.35) / 0.35))
        if v > 0:
            P.lump(c, 1660, lerp(200, 850, v * v), 34, N)
            arrow(c, 1660, 540, 1660, 740, GREEN, 16, self.q("c7:lump+0.1", 0.2))
            label(c, "THAT'S IT", 1660, 480, 80, GREEN, 1, self.p("c7:lump+0.05"))

    def eleven_years(self, c, u, t):
        N = self.now
        street(c, 0, 800, 0x7FAE4E)
        grow = self.q("c8:eleven-0.6", 1.0)
        box(c, 420, 150, 560, 820, 0x8A5A34, 10)                  # an outside toilet
        shape(c, [(370, 170), (1030, 170), (930, 40), (470, 40)], 0x6B3A2A)
        c.drawRect(rect(480, 210, 440, 720), fill(0x2A1C18))
        person(c, 700, 1010, 1.6, "d", 14, 14, 0.4 * math.sin(N * 0.7), "sad" if grow > 0.4 else "ok", N, bush=0.3 + 0.9 * grow)
        box(c, 460, 700, 480, 270, 0xA9703F, 8)
        for i in range(1, 4):
            c.drawLine(460 + 120 * i, 704, 460 + 120 * i, 966, pen(0x7A4B2A, 7))
        P.drop(c, 700, 830, 44)
        one, el = self.p("c8:one-0.1"), self.p("c8:eleven-0.1")
        if one:                                                   # calendar pages flying off
            for i in range(7):
                v = (N * 0.8 + i / 7) % 1
                D.page(c, 1480 + 420 * v, 420 - 300 * v + 60 * i % 90, 90, 100, 200 * v + 40 * i, 1 - v, lines=3)
        note(c, 1440, 480, 460, 420, [("11", 200, RED), ("YEARS?", 84, INK)] if el else [("1", 200, RED), ("YEAR?", 84, INK)], el or one, -3)
        k = self.p("c8:nobody's+0.1") * (1 - self.q("c8:one-0.3", 0.2))
        if k > 0.01:
            for i, s in enumerate((0.7, 1.15, 1.7)):
                P.barrel(c, 1200 + 240 * i, 930, s * k)
            label(c, "?", 1440, 300, 200, YEL, 1, k)

    def salt(self, c, u, t):
        N = self.now
        P.hamburg(c, 1)
        box(c, -240, -200, 1240, 1100, 0x6A5A6E, 6)
        for i in range(9):
            for j in range(8):
                if (i * 5 + j * 3) % 4 == 0:
                    c.drawRoundRect(rect(-200 + 150 * j, -80 + 110 * i, 130, 60), 10, 10, pen(0x51445A, 7))
        c.drawRect(rect(-240, 890, 2500, 400), fill(0x3A3450))
        c.drawLine(-240, 890, 2300, 890, pen(INK, 9))
        tip = self.q("c9:throwing-0.4", 0.5)
        c.drawRect(rect(420, 130, 460, 440), fill(0xF2B45A))
        c.save()
        c.clipRect(rect(420, 130, 1200, 440))
        person(c, 640, 810, 1.35, "brand", 14, lerp(60, 88, tip), 0.7, "ok" if N < self.when("c9:most") else "shock", N)
        c.restore()
        c.drawRect(rect(420, 130, 460, 440), pen(0x4A2F22, 18))
        box(c, 392, 560, 516, 44, 0x8A6E5A, 6)
        hx, hy = hand(640, 810, 1.35, 1, lerp(60, 88, tip))
        c.save()
        c.translate(hx + 60, hy)
        c.rotate(118 * tip)
        P.bucket(c, 0, 50, 0.9, full=tip < 0.4)
        c.restore()
        fell = self.q("c9:throwing", 1.4)
        if 0 < fell < 1:
            for i in range(60):
                v = (N * 1.5 + i * 0.137) % 1
                c.drawCircle(hx + 160 + 40 * math.sin(i * 2.7) + 110 * v, hy + 60 + (420 - 230 * fell) * v * v, 9 + i % 3 * 3, fill(0xF3F0E4))
        x = hx + 270
        p = skia.Path()
        p.moveTo(x - 240, 896)
        p.quadTo(x, 896 - 300 * (0.35 + 0.65 * fell), x + 240, 896)
        p.close()
        g = self.q("c9:most", 0.6)
        glow(c, x, 800, 620, GREEN, 0.7 * g)
        c.drawPath(p, fill(mix(0xF3F0E4, GREEN, 0.6 * g)))
        c.drawPath(p, pen(INK, 8))
        k = self.p("c9:good-0.1")
        if k:
            label(c, "IT WAS IN HERE!", 1390, 330, 104, GREEN, 1, k)
            arrow(c, 1390, 410, x + 40, 690 + 12 * math.sin(N * 6), GREEN, 20, min(1, k))

    # ================================================== d. the knock at the door
    def tell_world(self, c, u, t):
        N = self.now
        P.hamburg(c, 0)
        box(c, 420, -200, 1080, 1400, 0xD98E62, 6)
        shut = self.q("d2+0.1", 0.35)
        c.drawRect(rect(620, 160, 680, 560), fill(0x3A2A33))
        if shut < 1:
            a = 14 + 90 * self.q("d1:tell-0.3", 0.4)
            c.save()
            c.clipRect(rect(620, 160, 680, 540))
            person(c, 960, 960, 1.65, "brand", a, a, 0, "ok", N, talk=N > self.when("d1:tell"))
            c.restore()
        w = 60 + 280 * shut
        for x in (620, 1300 - w):
            box(c, x, 160, w, 540, 0x3E9E6E, 6)
            for i in range(9):
                c.drawLine(x + 12, 200 + 56 * i, x + w - 12, 200 + 56 * i, pen(0x2A6E4C, 8))
        c.drawRect(rect(620, 160, 680, 540), pen(0x5A3420, 20))
        box(c, 590, 700, 740, 50, 0x8A5A34, 6)
        bubble(c, 370, 230, 480, 190, "HEY WORLD!", self.p("d1:tell") * (1 - shut), 78, tail=1)
        a = N - self.when("d2:six") + 0.5
        if a >= 0:
            label(c, str(1669 + min(6, int(a / 0.2))), MID, 420, 230, YEL, 1, 1 + 0.1 * math.exp(-8 * (a % 0.2)))
        elif shut >= 1:
            label(c, "SHHH.", MID, 420, 180, CREAM, 1, self.p("d2:nobody-0.1"))

    def no_gold(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        glow(c, 860, 640, 800, GREEN, 0.3)
        D.table(c, 880, 860, 620, 100)
        broke = self.q("d3:money-0.7", 0.5)
        hit = abs(math.sin(t * 5)) * (1 - broke)
        P.spoon(c, 1090, 800, 0.9, 0, 82)
        person(c, 400, 950, 1.6, "brand", 14, 72 + 24 * hit, 0.7, "sad" if broke > 0.5 else "smug" if N < self.when("d3:didn't") else "angry", N, green=0.4)
        P.jar(c, 850 + 40 * hit, 834 - 110 * hit, 1.15, N)
        k = self.p("d3:gold") * (1 - broke)
        if k > 0.01:
            label(c, "GOLD?", 1090, 300, 150, GOLD, 1, k)
            if broke <= 0:
                cross(c, 1090, 300, 170, self.q("d3:didn't-0.1", 0.14), self.q("d3:didn't+0.04", 0.14))
        if broke > 0:
            P.chest(c, lerp(2200, 1530, broke), 930, 1.5, 0.05)
            moth(c, 1530 + 80 * math.sin(N * 2.1), 420 + 50 * math.sin(N * 3), N)
            label(c, "1675", 1530, 200, 140, YEL, 1, self.p("d3:sixteen"))

    def nosy(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        glow(c, 900, 620, 1000, GREEN, 0.35)
        come, close = self.q("d4:chemist-0.3", 0.7), self.q("d4:wanted-0.2", 0.7)
        person(c, 400, 950, 1.65, "brand", 14, 60, 0.8, "smug" if close < 0.5 else "squint", N, green=0.4)
        person(c, lerp(2200, lerp(1500, 1260, close), come), 960, 1.65, "kunckel", 30, 14, -0.9, "ok" if close < 0.5 else "shock", N, green=0.3 + 0.3 * close, walk=N * 9 if come < 1 else None, lean=-9 * close,
               talk=close > 0.8)
        D.table(c, 880, 880, 460, 90)
        P.jar(c, 880, 854, 1.9, N)
        tag(c, "JOHANN KUNCKEL, CHEMIST", 1300, 110, self.p("d4:johann"), 58)
        for i in range(3):
            label(c, "HOW?", 770 + 25 * i, 470 - 110 * i, 80 + 8 * i, YEL, 1, self.p("d4:how%+.2f" % (0.2 * i)))

    def wont_say(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        person(c, 620, 950, 1.65, "brand", 14, 14, 0.8, "squint", N, folded=True)
        person(c, 1330, 950, 1.65, "kunckel", 60, 60, -0.8, "sad", N, talk=True)
        label(c, "NO.", 620, 140, 170, RED, 1, self.p("d5:wouldn't-0.1"))

    def guess_what(self, c, u, t):
        N = self.now
        D.study(c, 2)
        c.save()
        c.translate(MID, 460 + 900 * (1 - ease(t, 0, 0.35)))
        c.rotate(-2)
        D.page(c, 0, 0, 1080, 830)
        text(c, "Dear Kraft,", -470, -340, 60, INK, 1, "cap", 0)
        s = self.p("d5:told-0.3")
        if s:
            c.save()
            c.translate(0, -190)
            c.scale(s, s)
            text(c, "GUESS WHAT", 0, -40, 130, RED, 1, "cap")
            text(c, "I SAW!!!", 0, 90, 130, RED, 1, "cap")
            c.restore()
        P.jar(c, 0, 290, 1.6, N, self.q("d5:told", 0.4))
        for i, (x, y) in enumerate(((-340, 90), (330, 120), (-300, 230), (360, 250))):
            k = self.q("d5:all%+.2f" % (0.1 * i), 0.2)
            if k:
                P.heart(c, x, y + 8 * math.sin(N * 4 + i), 34 * k, RED)
        text(c, "Your best friend, Kunckel", 470, 362, 46, INK, self.q("d5:all", 0.3), "cap", 1.0)
        c.restore()
        D.feather(c, 1500 + 30 * math.sin(N * 9), 640 + 14 * math.cos(N * 14), 1.2, 25)

    def coin_eyes(self, c, u, t):
        N = self.now
        P.court(c, 0)
        k = pop(t, 0.55, 0.3)
        glow(c, MID, 420, 800 * min(1, k), YEL, 0.35)
        person(c, MID, 1230, 2.6, "kraft", 40, 40, 0, "ok" if k < 0.5 else "shock", N)
        if k:
            for e in (-1, 1):
                c.save()
                c.translate(MID + e * 62, 1230 - 2.6 * 336)
                c.scale(max(0.1, abs(math.cos(N * 5))), 1)
                D.coin(c, 0, 0, 56 * k)
                c.restore()
        D.letter(c, MID, 840, 2.0, 0)

    def coach(self, c, u, t):
        N = self.now
        c.save()                                                  # the town goes past: every other copy is a mirror image, so the edges meet
        off = (N * 700) % 3840
        for i in range(-1, 4):
            x = 1920 * i - off + 1920
            if -1920 < x < 1920:
                c.save()
                c.translate(x + (1920 if i % 2 else 0), 0)
                c.scale(-1 if i % 2 else 1, 1)
                c.clipRect(rect(0, -200, 1920, 1500))
                P.hamburg(c, 1)
                c.restore()
        c.restore()
        c.drawRect(rect(-200, 800, 2400, 500), fill(0x2A2A44))
        for i in range(12):
            x = 2100 - (N * 1700 + i * 210) % 2300
            c.drawLine(x, 900 + 13 * (i % 5), x + 130, 900 + 13 * (i % 5), pen(0x59627F, 9))
        b = 10 * math.sin(N * 16)
        pole(c, 1000, 730 + b, 1360, 700)
        for h in range(2):
            col = 0x7A4B2A if h else 0x5F3B22
            c.save()
            c.translate(1390 + 150 * h, 700 + 14 * math.sin(N * 14 + h))
            for q in range(4):
                lx, a = -90 + 60 * q, 34 * math.sin(N * 14 + q * 1.7 + h)
                pole(c, lx, 40, lx + a, 170, 22, mix(col, INK, 0.25))
            box(c, -130, -60, 260, 120, col, 50)
            shape(c, [(70, -40), (130, -190), (190, -170), (130, 20)], col, 7)
            box(c, 120, -210, 130, 62, col, 26)
            c.drawCircle(178, -186, 7, fill(INK))
            c.restore()
        box(c, 500, 330 + b, 540, 410, 0x8C2F3F, 40)
        box(c, 600, 380 + b, 340, 240, 0xFFD98A, 14)
        c.save()
        c.clipRect(rect(604, 384 + b, 332, 232))
        person(c, 770, 850 + b, 1.0, "kraft", 14, 14, 0.8, "smug", N)
        c.restore()
        for x in (600, 940):
            c.drawCircle(x, 800, 92, pen(INK, 34))
            c.drawCircle(x, 800, 92, pen(WOOD, 19))
            for i in range(4):
                q = i * PI / 4 + N * 15
                c.drawLine(x - 88 * math.cos(q), 800 - 88 * math.sin(q), x + 88 * math.cos(q), 800 + 88 * math.sin(q), pen(WOOD, 11))
        tag(c, "TO HAMBURG", 420, 130, self.p("d7:hamburg-0.2"), 70)
        bubble(c, 1360, 220, 760, 170, "DON'T TELL KUNCKEL", self.p("d7:didn't-0.1"), 60, tail=-1)

    def deal(self, c, u, t):
        N = self.now
        knock = self.when("d8:knock")
        cold = N > knock
        P.lab(c, 1)
        D.candle(c, 960, 700, 1.1, N)
        person(c, 470, 950, 1.65, "kraft", 14, 66, 0 if cold else 0.8, "shock" if cold else "smug", 0 if cold else N, talk=not cold)
        person(c, 1450, 950, 1.65, "brand", 60, 14, 0 if cold else -0.8, "shock" if cold else "ok", 0 if cold else N, green=0.2)
        D.table(c, 960, 840, 760, 120)
        P.jar(c, 1200, 814, 1.2, N)
        x = lerp(700, 800, self.q("d7:deal-0.4", 0.6))            # a bag of coins
        c.drawCircle(x, 758, 58, fill(0x9A6B3E))
        c.drawCircle(x, 758, 58, pen(INK, 7))
        shape(c, [(x - 34, 712), (x + 34, 712), (x + 50, 670), (x - 50, 670)], 0x9A6B3E, 7)
        D.coin(c, x, 764, 26)
        for i, (kx, ky, r) in enumerate(((690, 90, -6), (980, 260, 3), (1270, 100, 7))):
            s = pop(N, knock + 0.02 + 0.3 * i, 0.16)
            if s:
                c.save()
                c.translate(kx, ky)
                c.rotate(r)
                label(c, "KNOCK", 0, 0, 112, YEL, 1, s)
                c.restore()

    def its_him(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        doorway(c, 960, 960, 1.75)
        c.save()
        c.clipRect(rect(960 - 224, 160, 448, 800))
        c.drawRect(rect(700, 100, 560, 900), fill(0x24356E))
        person(c, 1010, 990, 1.55, "kunckel", 14, 150 + 18 * math.sin(N * 14), -0.2, "ok", N, talk=True)
        c.restore()
        door(c, 960, 960, 1.75, ease(t, 0.05, 0.4))
        person(c, 260, 950, 1.6, "kraft", 14, 14, 0.8, "shock", 0)
        person(c, 1680, 950, 1.6, "brand", 14, 14, -0.8, "shock", 0)
        bubble(c, 1450, 130, 380, 160, "HELLO!", self.p("d9:kunckel-0.1"), 78, tail=-1)

    def front(self, c, x, s=1.35):
        """Outside Brand's house at night, with the door at x."""
        P.hamburg(c, 1)
        box(c, 900, -200, 1300, 1080, 0x7A5A62, 6)
        c.drawRect(rect(-200, 856, 2400, 500), fill(0x4A4260))
        c.drawLine(-200, 856, 2200, 856, pen(INK, 9))
        doorway(c, x, 866, s)
        door(c, x, 866, s)

    def wife_ill(self, c, u, t):
        N = self.now
        self.front(c, 1150)
        c.drawRect(rect(1440, 230, 420, 380), fill(0xFFD98A))
        ill = self.q("d10:wife-0.35", 1.9)
        if ill > 0:
            c.save()
            c.clipRect(rect(1440, 230, 420, 380))
            x = lerp(1330, 1620, ill)
            person(c, x, 830, 1.3, "margaretha", 14, 100, 0.5, "smug", N, walk=N * 7 if ill < 1 else None, talk=True)
            hx, hy = hand(x, 830, 1.3, 1, 100)
            P.pie(c, hx + 10, hy - 10, 0.9)
            c.restore()
        c.drawRect(rect(1440, 230, 420, 380), pen(0x4A2F22, 20))
        c.drawLine(1650, 230, 1650, 610, pen(0x4A2F22, 8))
        person(c, 820, 960, 1.65, "brand", 40 + 14 * math.sin(N * 8), 40, -0.7, "ok" if ill < 0.1 else "shock", N, talk=N < self.when("d10:or") - 0.4)
        person(c, 330, 960, 1.65, "kunckel", 14, 20, 0.8, "ok" if ill < 0.6 else "squint", N)
        bubble(c, 640, 130, 700, 170, "MY WIFE IS ILL!", self.p("d10:wife"), 76, tail=1)

    def sold(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        dim(c, 0.3)
        glow(c, 960, 560, 800, GREEN, 0.3)
        k = self.q("d11:sold-0.4", 0.4)
        sh = 12 * math.sin(N * 14) * k * (N < self.when("d11:for"))
        a = 14 + 70 * k
        person(c, 620, 960, 1.7, "kraft", 14, a + sh, 0.8, "smug", N)
        person(c, 1300, 960, 1.7, "brand", a + sh, 14, -0.8, "ok", N)
        stamp(c, "SOLD", MID, 130, 150, RED, min(1, self.p("d11:sold", 0.25)), -8)
        label(c, "200 THALERS", MID, 810, 120, GOLD, 1, self.p("d11:two-0.1"))

    def one_clue(self, c, u, t):
        N = self.now
        self.front(c, 1640)
        got = N > self.when("d12:wee") - 0.1
        us = N > self.when("d12:wee") + 0.7                       # he looks at us
        person(c, 520, 960, 1.75, "kunckel", 14, 60, 0 if us else 0.5, "squint" if us else "shock" if got else "ok", N, down=0 if us else 0.8)
        c.save()
        c.translate(1060, 500)
        k = pop(t, 0.1)
        c.scale(k, k)
        c.rotate(5)
        D.page(c, 0, 0, 460, 560)
        text(c, "CLUES", 0, -190, 84, INK, 1, "cap")
        c.drawLine(-150, -130, 150, -130, pen(INK, 8))
        text(c, "1.", -170, 0, 96, INK, 1, "cap", 0)
        text(c, "WEE", 60, 0, 110, 0xB08A10, self.q("d12:wee-0.15", 0.2), "cap")
        text(c, "2.", -170, 150, 96, INK, 1, "cap", 0)
        c.restore()

    # ================================================== e. the greatest show in Europe
    def cart(self, c, u, t):
        N = self.now
        D.town(c)
        cl = self.q("e1:better-0.2", 0.5)
        for x in (880, 1460):
            c.drawCircle(x, 850, 86, fill(WOOD))
            c.drawCircle(x, 850, 86, pen(INK, 14))
            for i in range(4):
                q = i * PI / 4
                c.drawLine(x - 80 * math.cos(q), 850 - 80 * math.sin(q), x + 80 * math.cos(q), 850 + 80 * math.sin(q), pen(INK, 9))
        for k in (-1, 1):
            c.drawLine(1170 + k * 430, 300, 1170 + k * 430, 600, pen(INK, 22))
        box(c, 720, 560, 900, 260, 0xC2352E, 14)
        for i in range(9):
            c.drawRect(rect(724 + 100 * i, 566, 50, 248), fill(0xFFF1D0))
        P.jar(c, 1170, 562, 1.1, N, cl)
        box(c, 660, 60, 1020, 250, 0x2A1E4A, 20)
        text(c, "KRAFT'S AMAZING", 1170, 136, 78, CREAM, 1, "cap")
        text(c, "PERPETUAL FIRE", 1170, 236, 92, GREEN, 1, "cap")
        for i in range(24):
            for y in (76, 294):
                c.drawCircle(690 + 41.5 * i, y, 9, fill(YEL if (i + int(N * 6)) % 2 else 0x8A6A20))
        if cl < 1:                                                # the cloth comes off
            c.save()
            c.translate(1500 * cl, -300 * cl)
            c.rotate(16 * cl)
            shape(c, [(620, 40), (1720, 40), (1760, 860), (580, 860)], 0x4F6A9E, 9)
            for i in range(5):
                c.drawLine(760 + 200 * i, 60, 740 + 210 * i, 840, pen(0x3A5080, 12))
            k = self.p("e1:gold")
            label(c, "GOLD? NO.", 1170, 420, 150, YEL, 1, k)
            c.restore()
        person(c, 400, 960, 1.65, "kraft", 14, lerp(80, 140, cl), 0.6, "smug", N, talk=True)
        k = self.p("e1:tickets-0.1")
        if k:
            for i in range(5):
                c.save()
                c.translate(860 + 190 * i, 690 - 60 * abs(math.sin(N * 5 + i)))
                c.rotate(12 * math.sin(i * 3 + N * 3))
                c.scale(k, k)
                box(c, -92, -46, 184, 92, YEL, 12)
                text(c, "TICKET", 0, 0, 42, INK, 1, "cap")
                c.restore()

    def berlin(self, c, u, t):
        N = self.now
        end = self.E["e2"]
        folk = ("a", "duke", "c", "general", "wife1", "b", "d")
        out = [self.q("e2:every%+.2f" % (0.17 * i), 0.12) for i in range(9)]
        dark = sum(out) / 9
        g, big = ease(N, end + 0.5, 0.35), ease(N, end + 0.8, 2.8)
        P.court(c, 0)
        if dark < 1:
            for i, w in enumerate(folk):
                person(c, 200 + 255 * i, 980, 1.2, w, 14, 14, 0.4 * math.sin(N + i), "ok", N + i)
            for i in range(9):
                D.candle(c, 160 + 200 * i, 330 + 50 * (i % 2), 1.0, N, 1 - out[i])
        dim(c, 0.25 + 0.75 * dark - 0.3 * big)
        tag(c, "BERLIN, 24 APRIL 1676", 500, 110, self.p("e2+0.1") * (1 - self.q("e2:whole-0.2", 0.3)), 60)
        label(c, "9 PM", 1560, 110, 150, YEL, 1, self.p("e2:nine-0.1") * (1 - self.q("e2:whole-0.2", 0.3)))
        if g > 0:
            glow(c, 960, 560, 300 + 1300 * big, GREEN, 0.6 * g)
            if big > 0:
                person(c, 960, 830, 1.25, "kraft", 14, 140, 0, "smug", N, green=0.5, a=big)
            hx, hy = hand(960, 830, 1.25, 1, 140)
            P.jar(c, lerp(960, hx, big), lerp(560, hy + 20, big), 1.3, N, g)
            for i, w in enumerate(folk):
                if i == 3:
                    continue
                x = 130 + 277 * i
                k = 1 if x < 960 else -1
                if big > 0.35:
                    person(c, x, 1230, 1.5, w, 14, 14, 0.8 * k, "shock", N, green=0.5, a=ease(big, 0.35, 0.4))
                e = pop(N, end + 1.0 + 0.1 * i, 0.25) * (1 - ease(big, 0.45, 0.3))
                if e > 0.01:
                    for q in (-1, 1):                             # eyes in the dark
                        c.drawCircle(x + 34 * q, 725, 22 * e, fill(0xEFFFF4))
                        c.drawCircle(x + 34 * q + 8 * k, 720, 10 * e, fill(INK))

    def glow_worm(self, c, u, t):
        N = self.now
        P.court(c, 1)
        ground(c)
        done = self.q("e3:nothing-0.2", 0.4)
        k = pop(t, 0.1) * (1 - done)
        if k > 0.01:                                              # no light bulbs yet
            c.save()
            c.translate(MID, 430)
            c.scale(k * 1.5, k * 1.5)
            box(c, -44, 110, 88, 90, STONE, 10)
            c.drawCircle(0, 0, 130, fill(0xF4E9B0))
            c.drawCircle(0, 0, 130, pen(INK, 10))
            for q in (-1, 1):
                c.drawLine(q * 30, 120, q * 24, -10, pen(INK, 8))
            c.drawPath(path([(-24, -10), (-8, 24), (8, -20), (24, -10)], False), pen(RED, 8))
            c.restore()
            if done <= 0:
                cross(c, MID, 460, 260, self.q("e3:electric-0.1", 0.15), self.q("e3:electric+0.05", 0.15))
        if done > 0:
            P.jar(c, 560, 850, 2.5 * done, N)
            box(c, -200, 846, 2400, 60, 0x7A2338, 4)
            c.drawRect(rect(-200, 902, 2400, 500), fill(0x4A1626))
            w = self.p("e3:perhaps-0.1")
            if w:
                sad = N > self.when("e3:glowworm") + 0.55
                c.save()
                c.translate(1230, 846 + 260 * (1 - w))
                c.scale(2.3, 2.3)
                glow(c, 200, -40, 80 if sad else 130, GREEN, 0.4 if sad else 0.8)
                for i in range(6, -1, -1):
                    r = 40 - 2 * i
                    y = -r - 10 * abs(math.sin(N * 3 + i * 0.7))
                    c.drawCircle(34 * i, y, r, fill(GREEN if i > 4 else 0x9A7446))
                    c.drawCircle(34 * i, y, r, pen(INK, 6))
                d = 5 if sad else -5
                for e in (-28, 0):
                    c.drawCircle(e, -58, 13, fill(0xFFFFFF))
                    c.drawCircle(e, -58, 13, pen(INK, 4))
                    c.drawCircle(e + d, -57, 6, fill(INK))
                c.drawArc(rect(-26, -30 if sad else -40, 26, 18), 200 if sad else 20, 140, False, pen(INK, 5))
                c.restore()
                bubble(c, 1250, 420, 400, 150, "OH." if sad else "OOH!", w, 80, tail=0.4)

    def tour(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x3E86A3))
        for i in range(40):
            c.drawArc(rect((i * 379) % 2000 - 40, (i * 211) % 1000, 60, 24), 200, 140, False, pen(0x7FC0D6, 6))
        land, isl = skia.Path(), skia.Path()
        land.moveTo(700, -200)
        land.cubicTo(620, 60, 760, 180, 700, 330)
        land.cubicTo(560, 420, 640, 560, 520, 700)
        land.cubicTo(420, 800, 520, 1000, 600, 1300)
        land.lineTo(2300, 1300)
        land.lineTo(2300, -200)
        land.close()
        isl.moveTo(120, 120)
        isl.cubicTo(330, 80, 260, 330, 400, 430)
        isl.cubicTo(520, 560, 330, 700, 60, 690)
        isl.cubicTo(140, 540, 20, 420, 120, 120)
        for p, col in ((land, 0xE3D3A0), (isl, 0xB8D08A)):
            c.drawPath(p, fill(col))
            c.drawPath(p, pen(INK, 10))
        pts = [("BERLIN", 1560, 400), ("HANOVER", 1200, 500), ("AMSTERDAM", 800, 480), ("LONDON", 300, 580)]
        v = min(2.999, 3 * ease(t, 0.1, 2.6))
        for i in range(3):
            q = min(1, max(0, v - i))
            if q > 0:
                c.drawLine(*pts[i][1:], lerp(pts[i][1], pts[i + 1][1], q), lerp(pts[i][2], pts[i + 1][2], q), pen(RED, 12, 1, (28, 24)))
        for s, x, y in pts:
            c.drawCircle(x, y, 17, fill(RED))
            c.drawCircle(x, y, 17, pen(INK, 6))
            label(c, s, x, y + 68, 58, CREAM)
        i = int(v)
        x, y = (lerp(pts[i][k], pts[i + 1][k], v - i) for k in (1, 2))
        P.jar(c, x, y - 14 * abs(math.sin(N * 9)), 1.1, N)

    def london(self, c, u, t):
        N = self.now
        P.court(c, 1)
        ground(c)
        b = self.q("e4:great-0.2", 0.4)
        glow(c, 960, 600, 1200, GREEN, 0.45)
        person(c, 1480, 950, 1.6, "king", 70, 14, -0.7, "shock", N, green=0.4, crown=True)
        person(c, 960, 950, 1.5, "kraft", 14, 145, 0.3 * math.sin(N * 2), "smug", N, green=0.3, talk=True)
        hx, hy = hand(960, 950, 1.5, 1, 145)
        P.jar(c, hx, hy + 20, 1.1, N)
        person(c, lerp(-300, 440, b), 950, 1.6, "boyle", 14, 60, 0.7, "shock", N, green=0.4, walk=N * 9 if b < 1 else None)
        tag(c, "KING CHARLES II", 1500, 110, self.p("e4:charles"), 60)
        tag(c, "ROBERT BOYLE", 430, 110, self.p("e4:robert"), 60)

    def almond(self, c, u, t):
        N = self.now
        P.court(c, 1)
        ground(c)
        glow(c, 960, 500, 1000, GREEN, 0.3)
        for k in (-1, 1):
            x = 960 + k * 620
            person(c, x, 950, 1.65, "soldier", 14, 14, -k * 0.2, "squint", N + k)
            pole(c, x + k * 200, 980, x + k * 200, 200)
            shape(c, [(x + k * 200 - 30, 210), (x + k * 200, 100), (x + k * 200 + 30, 210)], STONE, 6)
        box(c, 760, 740, 400, 240, 0xC9B08A, 6)
        corners = [(660, 740), (720, 600), (1200, 600), (1260, 740)]
        shape(c, corners, 0xA3213F, 10)
        for x, y in corners:
            c.drawCircle(x, y, 20, fill(GOLD))
            c.drawCircle(x, y, 20, pen(INK, 6))
        P.lump(c, 960, 596, 28, N)
        k = self.p("e5:almond-0.1")
        if k:
            arrow(c, 960, 330, 960, 500, YEL, 16, min(1, k))
            label(c, "THIS BIG", 960, 260, 100, YEL, 1, k)

    def hero(self, c, u, t):
        N = self.now
        D.town(c)
        person(c, 860, 840 - 24 * abs(math.sin(N * 6)), 1.3, "kraft", 150, 150, 0, "ok", N, talk=True)
        crowd(c, 990, 0.95, N, 240, 1480, 5, 2, cheer=0.9)
        confetti(c, N)
        label(c, "THE INVENTOR!", 860, 100, 120, YEL, 1, self.p("e6:invented-0.2"))
        k = self.p("e6:himself-0.3")
        if k:
            c.save()
            c.translate(1620, 640)
            c.scale(k, k)
            q = skia.Path()
            q.addCircle(0, 0, 230)
            c.save()
            c.clipPath(q, True)
            c.drawRect(rect(-240, -240, 480, 480), fill(0x2A2A44))
            P.pot(c, -60, 190, 0.6, N)
            person(c, 110, 210, 0.8, "brand", 60, 14, -0.5, "sad", N, peg=True)
            c.restore()
            c.drawCircle(0, 0, 230, pen(CREAM, 14))
            c.restore()
            tag(c, "MEANWHILE...", 1620, 360, k, 54)

    # ================================================== f. enter Leibniz
    def leibniz(self, c, u, t):
        N = self.now
        D.study(c, 1)
        g = self.q("f1:yes-0.2", 0.4)
        if g > 0:
            glow(c, 1430, 560, 480, SKY, 0.3 * g)
            c.saveLayerAlpha(None, int(150 * g))
            NL.figure(c, 1430, 900 - 14 * math.sin(N * 3), 1.5, "newton", 14, 130 + 25 * math.sin(N * 18), -0.7, "angry", t=N, talk=True)
            c.restore()
        NL.figure(c, lerp(-300, 860, ease(t, 0, 0.7)), 960, 1.6, "leibniz", 14, 60, 0.5 if g < 0.5 else 0.8, "ok" if g < 0.5 else "smug", t=N)
        tag(c, "GOTTFRIED LEIBNIZ", 860, 110, self.p("f1:gottfried"), 66)
        k = self.p("f1:calculus")
        if k:
            NL.ess(c, 360, 520, 200 * k, 70, 1, YEL, 26)

    def wanted(self, c, u, t):
        N = self.now
        street(c, 0, 850)
        box(c, 560, 40, 800, 860, 0x8A5A34, 12)
        D.page(c, 960, 460, 700, 770)
        for s, z, col, a, y in (("ALCHEMIST", 96, INK, "f2+0.1", 170), ("WANTED", 130, RED, "f2+0.1", 290), ("IN HANOVER", 60, INK, "f2:hanover-0.2", 410), ("10 THALERS", 84, INK, "f2:ten-0.1", 530),
                                ("A MONTH", 56, INK, "f2:month-0.1", 620), ("+ FREE WEE", 84, 0xB08A10, "f2:plenty-0.1", 745)):
            k = self.p(a)
            if k:
                text(c, s, 960, y, z * k, col, 1, "cap")
        for x in (640, 1280):
            c.drawCircle(x, 100, 15, fill(RED))
            c.drawCircle(x, 100, 15, pen(INK, 5))
        NL.figure(c, 270, 960, 1.4, "leibniz", 14, 95, 0.7, "ok", t=N, talk=True)
        go = self.q("f2:brand-0.3", 0.6)
        person(c, lerp(2200, 1650, go), 950, 1.55, "brand", 40, 14, -0.7, "ok" if N < self.when("f2:plenty") else "shock", N, walk=N * 9 if go < 1 else None)

    def letters_in(self, c, u, t):
        N = self.now
        D.study(c, 1)
        hit = [self.when(q) for q in ("f3:more", "f3:margaretha", "f3:more#2")]
        NL.figure(c, 420, 950, 1.55, "leibniz", 30, 40, 0.8, "ok" if N < hit[1] else "shock", t=N)
        D.table(c, 1180, 880, 1100, 90)
        for i, (x, s) in enumerate(((760, 0.9), (1010, 1.5), (1470, 3.3))):
            v = min(1, max(0, (N - hit[i] + 0.35) / 0.35))
            if v > 0:
                D.letter(c, x, lerp(-300, 850 - 58 * s, v * v), s, 4 * math.sin(i * 2 + 1) * (1 - 0.4 * (i == 2)))
        for s, x, y, z, col, at in (("MORE MONEY", 860, 440, 66, CREAM, "f3:more"), ("MORE MONEY!", 940, 320, 80, YEL, "f3:wanted#2"), ("MORE!!!", 1560, 220, 120, RED, "f3:more#2")):
            label(c, s, x, y, z, col, 1, self.p(at))

    def report(self, c, u, t):
        N = self.now
        D.study(c, 0)
        D.page(c, 1180, 470, 1120, 840)
        text(c, "SCHOOL REPORT", 1180, 130, 84, INK, 1, "cap")
        text(c, "Name: H. Brand", 1180, 225, 52, 0x7A5A2A, 1, "cap")
        for i, (s, v, col, a) in enumerate((("LISTENS TO", "ANYONE", RED, "f4:easily"), ("JUDGEMENT", "POOR", RED, "f4:poor"), ("TIDY LIFE", "NO", RED, "f4:disorderly"), ("COOKING WEE", "A+", 0x1D8A5A, "f4:skilled"))):
            y = 360 + 130 * i
            text(c, s, 690, y, 62, INK, 1, "cap", 0)
            c.drawLine(690, y + 52, 1670, y + 52, pen(0xC9BB98, 6))
            k = self.p(a)
            if k:
                text(c, v, 1670, y, 82 * k, col, 1, "cap", 1.0)
        NL.figure(c, 300, 960, 1.5, "leibniz", 14, 74 + 8 * math.sin(N * 12), 0.7, "ok", t=N, talk=True)

    def soldiers(self, c, u, t):
        N = self.now
        D.town(c)
        k = self.q("f5:soldiers-0.9", 0.8)
        if k < 1:                                                 # the plan
            NL.figure(c, 420 - 1200 * k, 950, 1.5, "leibniz", 14, 80, 0.7, "ok", t=N, talk=True)
            person(c, 1500 + 1200 * k, 950, 1.5, "duke", 60, 14, -0.7, "smug", N)
            h = min(1, self.p("f5:huge-0.15"))
            c.saveLayerAlpha(None, int(255 * (1 - k)))
            P.barrel(c, 960, 950, 0.6 + 2.0 * h)
            c.restore()
        label(c, "HUGE!", MID, 160, 200, YEL, 1, self.p("f5:huge-0.1") * (1 - self.q("f5:with", 0.3)))
        for i in range(6):
            x = 190 + 310 * i + 2100 * (1 - k)
            person(c, x, 950, 1.35, "soldier", 14, 30, 0, "squint" if i != 3 else "shock", N + i, walk=N * 8 if k < 1 else None)
            hx, hy = hand(x, 950, 1.35, 1, 30)
            P.bucket(c, hx + 6, hy + 150, 0.75)
        tag(c, "THE SOLDIERS", MID, 130, self.p("f5:soldiers"), 70)

    def salute(self, c, u, t):
        N = self.now
        D.town(c)
        pole(c, 1540, 960, 1540, 90, 13)
        edge = [(1548 + 24 * i, 110 + 12 * math.sin(N * 5 - i * 0.6)) for i in range(13)]
        shape(c, edge + [(x, y + 180) for x, y in reversed(edge)], CREAM)
        P.drop(c, 1690, 210, 40)
        person(c, 620, 960, 1.75, "general", 14, lerp(14, 150, self.q("f6:army-0.2", 0.25)), 0.6, "squint", N)
        box(c, 1050, 800, 340, 160, STONE, 8)
        P.barrel(c, 1220, 800, 1.6)
        for i in range(5):
            P.sparkle(c, 1050 + 85 * i, 320 + 60 * (i % 2), 26 * max(0, math.sin(N * 4 + i)), YEL)

    def fog(self, c, u, t):
        N = self.now
        street(c, 0, 800, 0x9AA08A)
        v = self.q("f7:argued-0.2", 3.0)
        cross_ = N > self.when("f7:argued")
        back = self.p("f7:almost")
        if not back:
            person(c, lerp(600, 1500, v), 950 - 60 * v, lerp(1.6, 1.0, v), "brand", 14, lerp(80, 30, v), 0.8, "angry" if cross_ else "ok", N, walk=N * 7 if v > 0 else None, talk=cross_ and v < 0.5)
        if not cross_:
            hx, hy = hand(600, 950, 1.6, 1, 80)
            P.jar(c, hx + 40, hy + 50, 1.2, N)
        else:
            bubble(c, 900, 190, 480, 170, "PAY ME!", 1 - self.q("f7:faded-0.2", 0.2), 90, tail=0.5)
        f = self.q("f7:faded-0.6", 1.4)
        if f > 0:
            for i in range(34):
                c.drawCircle(900 + 190 * (i % 7) + 50 * math.sin(N * 0.6 + i), 330 + 160 * (i // 7) + 40 * math.sin(i * 2.4), 130 + 30 * (i % 4), fill(0xE4E8EC, 0.5 * f))
        if back:
            person(c, lerp(2350, 1740, min(1, back)), 1080, 2.1, "brand", 14, 14, -0.8, "smug", N, lean=-16)
            label(c, "ALMOST.", 760, 420, 170, YEL, 1, back)

    def watchers(self, c, N, mood, show=1.0, cheer=0.0):
        for y, s, n, seed in ((650, 0.36, 22, 0), (735, 0.48, 17, 1)):
            crowd(c, y, s, N, -60, 1980, n, seed, mood, cheer=cheer, show=show)

    def treasure(self, c, u, t):
        N = self.now
        P.field(c)
        come = self.q("f8:thousands-0.4", 0.9)
        if come > 0:
            self.watchers(c, N, "ok", come, 0.4 * come)
        st = self.q("f8:magic-0.4", 0.3)
        x, way = 960 + 330 * math.sin(t * 0.9), 1 if math.cos(t * 0.9) > 0 else -1
        person(c, x, 950, 1.5, "velvet", 60, 60, 0.8 * way, "ok", N, walk=N * 7, down=0.8)
        if st > 0:
            y = 640 + 16 * math.sin(N * 15)
            for w, col in ((28, INK), (15, YEL)):
                for q in (-1, 1):
                    c.drawLine(x + q * 150, 720, x, y + 20, pen(col, w, st))
                c.drawLine(x, y + 20, x + 230 * way, y - 10, pen(col, w, st))
            for i in range(4):
                P.sparkle(c, x + (250 + 40 * i) * way, y - 20 - 40 * (i % 2), 30 * max(0, math.sin(N * 6 + i)), 0xFFFFFF)
        tag(c, "10 YEARS LATER", 960, 110, self.p("f8:ten-0.1") * (1 - self.q("f8:dig-0.3", 0.3)), 70)
        k = self.p("f8:treasure-0.2") * (1 - self.q("f8:he#2-0.2", 0.3))
        if k > 0.01:
            D.treasure_map(c, 1520, 270, 1.15 * k)
        label(c, "MAGIC STICK", 960, 130, 110, YEL, 1, self.p("f8:magic") * (1 - self.q("f8:and-0.2", 0.3)))

    def hole(self, c, u, t):
        N = self.now
        P.field(c)
        self.watchers(c, N, "sad")
        shape(c, [(1290, 900), (1400, 760), (1540, 900)], 0x8A6238)
        c.drawOval(rect(620, 800, 680, 150), fill(0x3A2A1E))
        c.drawOval(rect(620, 800, 680, 150), pen(INK, 9))
        person(c, 450, 960, 1.55, "velvet", 60, 60, 0.6, "sad", N)
        mad = self.q("f9:couldn't-0.2", 0.4)
        for i in range(2):
            person(c, lerp(2200 + 260 * i, 1440 + 300 * i, mad), 960, 1.5, "digger", 14 + 100 * abs(math.sin(N * 6 + i)) * mad, 14, -0.8, "angry", N + i, talk=True)
        label(c, "NOTHING.", 960, 200, 170, RED, 1, self.p("f9:nothing-0.1"))

    def bar(self, c, u, t):
        N = self.now
        D.wall(c, 0x4A2B22, 0x7A4B32, 0x5A3822)
        for i in range(3):
            P.bottles(c, 1450, 210 + 140 * i, 900, 3 + i)
        off = self.q("f9:velvet-0.2", 0.8)
        person(c, 1450, 940, 1.55, "barman", 60, 14, -0.7, "squint", N)
        box(c, 1060, 660, 1100, 400, 0x7A4B2A, 8)
        box(c, 1030, 630, 1160, 50, 0x9A6236, 8)
        for i in range(3):
            box(c, 1580 + 110 * i, 550, 66, 84, WEE, 10)
            c.drawOval(rect(1574 + 110 * i, 532, 78, 36), fill(0xFFFFFF))
            c.drawOval(rect(1574 + 110 * i, 532, 78, 36), pen(INK, 5))
        person(c, 460, 950, 1.65, "velvet" if off < 0.15 else "shirt", 14, 14 + 74 * off, 0.7, "sad", N)
        if off >= 0.15:
            coat(c, lerp(600, 1110, ease(off, 0.15, 0.85)), 440, 0.95, 8 * math.sin(N * 3))
        note(c, 900, 220, 400, 270, [("BAR BILL", 62, INK), ("A LOT", 96, RED)], self.p("f9:velvet+0.7"), -4)

    def walk_home(self, c, u, t):
        N = self.now
        street(c, 1, 800, 0x2A2A44)
        x = 520 + 190 * t
        g = ease(t, 1.2, 1.0)
        person(c, x, 950, 1.5, "shirt", 20, 20, 0.5, "sad", N, walk=t * 6, down=0.8)
        glow(c, x + 56, 720, 260, GREEN, 0.55 * g * (0.85 + 0.15 * math.sin(N * 4)))
        glow(c, x + 56, 720, 40, CREAM, 0.6 * g)

    # ================================================== g. everyone wants the recipe
    def cracked(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        ok = N - self.when("g1:cracked") + 0.15
        won = ok > 0.3
        for i in range(8):
            P.barrel(c, 120 + 240 * i, 760 + 20 * (i % 2), 0.95, stink=0.7, t=N + i)
        g = ease(ok, 0, 0.25)
        person(c, 860, 960 - 40 * abs(math.sin(N * 8)) * won, 1.6, "kunckel", 150 if won else 30, 150 if won else 74 + 14 * math.sin(N * 6), 0.5 * math.sin(N * 5) if won else 0.7, "smug" if ok > 0 else "squint", N,
               peg=ok < 0, soot=1, green=0.4 * g, lean=8 * math.sin(N * 8) * won)
        D.table(c, 1330, 890, 380, 80)
        if ok < 0:
            for i in range(5):
                v = (N * 0.7 + i / 5) % 1
                c.drawCircle(1330 + 40 * math.sin(i * 2 + N), 700 - 260 * v, 24 + 40 * v, fill(0x59627F, 0.8 * (1 - v)))
        P.jar(c, 1330, 864, 1.5, N, g, ok > 0)
        n = N - self.when("g1:kept") + 0.2
        if n > 0 and ok < 0:
            label(c, "TRY %d" % (int(n / 0.28) * 7 + 1), 860, 120, 120, CREAM)
        label(c, "GOT IT!", 860, 120, 160, GREEN, 1, pop(ok, 0.05))

    def body_part(self, c, u, t):
        N = self.now
        D.study(c, 2)
        D.page(c, 1230, 460, 640, 860)
        c.save()
        c.translate(1230, 860)
        c.scale(1.75, 1.75)
        for x, y, w, h, q in ((-62, -110, 52, 110, 14), (10, -110, 52, 110, 14), (-140, -272, 54, 170, 22), (86, -272, 54, 170, 22), (-78, -276, 156, 178, 24), (-58, -400, 116, 114, 30)):
            c.drawRoundRect(rect(x, y, w, h), q, q, fill(0xE9C8A0))
            c.drawRoundRect(rect(x, y, w, h), q, q, pen(0x7A5A2A, 5))
        for k in (-1, 1):
            c.drawCircle(k * 22, -346, 6, fill(0x7A5A2A))
            for i in range(3):
                c.drawCircle(k * 36 - 14 + 14 * i, -6, 6, fill(0x7A5A2A))
        c.restore()
        end = N - self.when("g3:which") - 0.25
        spots = [(1230, 150, "HAIR?"), (1340, 830, "TOENAILS?"), (1230, 280, "NOSE?"), (1430, 560, "ELBOW?")]
        a = N - self.when("g2:something") + 0.2
        if end > 0:
            label(c, "!", 1230, 640, 250, RED, 1, pop(end, 0))
            label(c, "OH NO.", 1710, 300, 80, RED)
        elif a > 0:
            q = a / 0.55
            i = int(q) % 4
            f = ease(q - int(q), 0.55, 0.45)
            x, y = lerp(spots[i][0], spots[(i + 1) % 4][0], f), lerp(spots[i][1], spots[(i + 1) % 4][1], f)
            label(c, "?", x, y - 50 * math.sin(PI * f), 190, RED)
            label(c, spots[i][2], 1710, 300, 62, YEL)
        person(c, 480, 960, 1.65, "boyle", 14, 20 if end > 0 else 60, 0 if end > 0 else 0.7, "ok" if end <= 0 else "shock" if end < 0.7 else "sad", N)
        tag(c, "ROBERT BOYLE, LONDON", 480, 110, self.p("g2:robert"), 56)

    def teenager(self, c, u, t):
        N = self.now
        D.study(c, 2)
        person(c, 1340, 960, 1.65, "boyle", 60, 14, -0.7, "ok", N, talk=True)
        person(c, 640, 960, 1.6, "godfrey", 14, 14 + 130 * min(1, self.p("g4:ambrose")), 0.5, "ok", N)
        label(c, "AGE 19", 640, 270, 90, YEL, 1, self.p("g4:teenager"))
        tag(c, "AMBROSE GODFREY", 640, 110, self.p("g4:ambrose"), 64)

    def godfrey(self, c, u, t):
        N = self.now
        street(c, 0, 820)
        go, back = self.q("g4:hamburg-0.7", 0.9), self.q("g4:came-0.2", 0.4)
        x = lerp(-200, 700, go)
        person(c, x, 960, 1.6, "godfrey", 14, 20, 0.6, "ok" if back < 0.5 else "smug", N, peg=True, walk=N * 9 if go < 1 else None)
        hx, hy = hand(x, 960, 1.6, -1, 14)
        suitcase(c, hx - 10, hy + 100, 1.0)
        person(c, 1430, 960, 1.6, "brand", 30, 14, -0.7, "ok", N, talk=True, peg=True)
        bubble(c, 1080, 170, 640, 190, "PSST. TOP TIP...", self.p("g4:missing-0.2"), 72, tail=0.8)

    def hotter(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        k = self.q("g5:hotter-0.1", 0.3)
        c.translate(6 * k * math.sin(N * 50), 0)
        P.pot(c, 960, 960, 1.5, N, 0.7, 0x241A1C, 0.7 + k, k)
        for x in (560, 1360):
            P.flames(c, x, 960, 2.0, N, k, k)
        person(c, 230, 950, 1.5, "godfrey", 14, 70, 0.7, "shock" if k > 0.5 else "ok", N)
        glow(c, 960, 420, 600, GREEN, 0.5 * k)
        label(c, "HOTTER!", 960, 190, 230, RED, 1, self.p("g5:hotter") * (1 + 0.04 * math.sin(N * 25)))

    def business(self, c, u, t):
        N = self.now
        P.shopfront(c)
        rich, q = self.q("g6:rich-0.2", 0.4), self.q("g6:buyers-0.3", 0.7)
        for i in range(3):
            P.jar(c, 420 + 170 * i, 640, 1.1, N + i)
        box(c, 310, 640, 560, 40, 0x7A4B2A, 6)
        for i, w in enumerate(("duke", "c", "king", "d")):
            if q > 0:
                person(c, 1030 + 250 * i + 1100 * (1 - q), 970, 1.3, w, 14, 14, -0.7, "ok", N + i, walk=N * 8 if q < 1 else None, crown=w == "king")
        note(c, 590, 330, 480, 200, [("50 SHILLINGS", 56, INK), ("AN OUNCE", 56, RED)], self.p("g6:fifty-0.1") * (1 - rich), -3)
        person(c, 160, 970, 1.4, "godfrey", 14 + 110 * rich, 14 + 110 * rich, 0.4, "ok" if rich < 0.5 else "smug", N)
        for i in range(60):
            k = min(1, max(0, rich * 60 - i))
            if k > 0:
                D.coin(c, 340 + 46 * (i % 12) + 20 * (i // 12 % 2), 950 - 42 * (i // 12) - 700 * (1 - k), 28)

    def greek_name(self, c, u, t):
        N = self.now
        P.space(c)
        n = N - self.when("g7:phosphorus") + 0.1
        word = "PHOSPHORUS"
        glow(c, MID, 380, 1000 * ease(n, 0, 0.8), GREEN, 0.35)
        f = font("cap", 220)
        x0, a, b = MID - f.measureText(word) / 2, f.measureText("PHOS"), f.measureText(word)
        for i, ch in enumerate(word):
            k = ease(n, 0.06 * i, 0.15)
            if k > 0:
                x = x0 + f.measureText(word[:i])
                c.drawString(ch, x, 450, f, pen(INK, 20, k))
                c.drawString(ch, x, 450, f, fill(mix(GREEN, 0xFFFFFF, 0.3 + 0.3 * math.sin(N * 4 + i)), k))
        if n < 0:
            label(c, "?", MID, 400, 330, CREAM, 1, 1 + 0.05 * math.sin(N * 6))
        for x, w, s, at, col in ((x0 + a / 2, a, "LIGHT", "g7:means", YEL), (x0 + (a + b) / 2, b - a, "BEARER", "g7:means+0.25", MINT)):
            k = self.p(at)
            if k:
                c.drawLine(x - w / 2 + 14, 520, x + w / 2 - 14, 520, pen(col, 14))
                label(c, s, x, 640, 120, col, 1, k)

    # ================================================== h. what Brand really found
    def dust(self, c, u, t):
        N = self.now
        D.study(c, 3)
        fr, blow = self.q("h1:frenchman-0.3", 0.5), self.q("h1:scales-0.7", 0.3)
        D.scales(c, 1240, 890, 4 * math.sin(N * 1.3), lambda c: None, lambda c: None, 400)
        for i in range(36):                                       # dust and a cobweb
            c.drawCircle(1240 + 440 * math.sin(i * 2.4), 370 + 14 * (i % 40), 36 + 9 * (i % 4), fill(0xB9BDC9, 0.22 * (1 - blow)))
        for i in range(40):
            v = (N - self.when("h1:scales") + 0.6 + i * 0.013) * 1.1
            if 0 < v < 1.3:
                c.drawCircle(720 + 900 * v + 30 * math.sin(i * 3), 420 + (i * 53) % 330 - 100 * v, 14 + 34 * v, fill(0xC9CDD8, max(0, 0.6 - 0.46 * v)))
        if fr > 0:
            person(c, lerp(-300, 460, fr), 960, 1.65, "lavoisier", 14, 30, 0.7, "ok", N, talk=0 < blow < 1, walk=N * 9 if fr < 1 else None)
        else:
            label(c, "?", 460, 520, 300, CREAM, 1, 1 + 0.05 * math.sin(N * 5))
        label(c, str(int(lerp(1669, 1772, self.q("h1:hundred-0.4", 0.9)))), 460, 150, 180, YEL)

    def weighs_more(self, c, u, t):
        N = self.now
        D.study(c, 3)
        burn = self.q("h2:burned-0.2", 0.3) * (1 - self.q("h2:afterwards-0.3", 0.4))
        done, more = self.q("h2:afterwards-0.1", 0.4), self.q("h2:more-0.35", 0.6)
        tilt = -13 * more - 2 * math.sin(N * 8) * math.exp(-2 * max(0, N - self.when("h2:more"))) * more

        def left(c):
            if done < 0.5:
                P.lump(c, 0, -34, 38, N, 1)
            else:
                shape(c, [(-120, 0), (-60, -66), (10, -92), (70, -56), (120, 0)], 0xFFFFFF, 7)
            P.flames(c, 0, -40, 1.0, N, 0.6, burn)

        def right(c):
            box(c, -24, -122, 48, 36, GOLD, 8)
            box(c, -60, -90, 120, 90, GOLD, 10)
        D.scales(c, 1200, 900, tilt, left, right, 430)
        person(c, 330, 960, 1.6, "lavoisier", 14, 40, 0.7, "ok" if more < 0.3 else "shock", N)
        tag(c, "ANTOINE LAVOISIER, 1772", 470, 110, self.p("h2:antoine-0.1"), 56)
        label(c, "HEAVIER?!", 1440, 110, 110, RED, 1, self.p("h2:more"))

    def log(self, c, u, t):
        N = self.now
        D.study(c, 1)
        if N < self.when("h3:burn") - 0.1:
            person(c, MID, 960, 1.75, "lavoisier", 50, 50, 0.3 * math.sin(N * 3), "shock", N)
            label(c, "?", 1380, 330, 260, YEL, 1, pop(t, 0.1))
            return
        b = self.q("h3:log-0.1", 1.4)
        x = 520
        D.table(c, 960, 870, 1500, 110)
        if b < 1:
            y, h = 706 + 60 * b, 160 * (1 - 0.8 * b)
            box(c, x - 200, y, 400, h, 0x7A4B2A, 60)
            if b < 0.5:
                c.drawOval(rect(x + 130, y + 4, 70, h - 8), fill(0xD9A66B))
                c.drawOval(rect(x + 130, y + 4, 70, h - 8), pen(INK, 7))
            P.flames(c, x, 780, 2.2, N, 0, math.sin(PI * min(1, b + 0.1)))
        if b > 0.7:
            shape(c, [(x - 110, 846), (x - 30, 800), (x + 40, 810), (x + 110, 846)], 0x6A6E7C, 7)
        label(c, "LESS", x, 540, 130, SKY, 1, self.p("h3:less"))
        k = self.p("h3:so-0.1")
        if k:
            shape(c, [(1400 + a * k, 846 - h * k) for a, h in ((-220, 0), (-110, 130), (20, 180), (140, 100), (220, 0))], 0xFFFFFF, 9)
            label(c, "MORE", 1400, 540, 130, GREEN, 1, k)
            label(c, "+ ?", 1400, 330, 200, YEL, 1, self.p("h3:extra"))

    def grabbing(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x14243F))
        a = self.when("h4:grabbing") - 0.3
        for i in range(46):                                       # the air going past: most of it is not oxygen
            x, y = (i * 379 + N * 60 * (1 + i % 3)) % 2150 - 100, (i * 211) % 900 + 12 * math.sin(N * 2 + i)
            for k in (0, 1):
                P.ball(c, x + 34 * k, y, 22, 0x6F86B8, 0.55)
        for i in range(4):
            q = i * PI / 2 + PI / 4 + 0.06 * math.sin(N * 3)
            px, py = 960 + 330 * math.cos(q), 480 + 270 * math.sin(q)
            for j in range(3):
                s = a + 0.176 * (i + 4 * j)
                v = ease(N, s, 0.6)
                w = q + (j - 1) * 1.1
                tx, ty = px + 142 * math.cos(w), py + 142 * math.sin(w)
                glow(c, tx, ty, 190, 0xFFB347, math.exp(-5 * (N - s - 0.55)) if N > s + 0.55 else 0)
                if v > 0:
                    ox, oy = lerp(960 + 1300 * math.cos(w + 0.4), tx, v), lerp(480 + 900 * math.sin(w + 0.4), ty, v)
                    P.ball(c, ox, oy, 52, RED)
                    text(c, "O", ox, oy, 54, INK, 1, "cap")
            P.ball(c, px, py, 88, GREEN)
            text(c, "P", px, py, 92, INK, 1, "cap")
        label(c, "OXYGEN", 1620, 480, 90, RED, 1, self.p("h4:oxygen-0.1"))
        label(c, "PHOSPHORUS", 310, 480, 60, GREEN, 1, self.p("h4:burning"))

    def card_burns(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        b = self.q("h5:fire-0.05", 1.6)
        e = self.p("h5:isn't")
        for i, (w, x) in enumerate((("earth", 270), ("air", 640), ("water", 1640))):
            x += 5 * math.sin(N * 30 + i) * min(1, e)
            P.card(c, x, 480, 1.35, w, 2 * math.sin(N + i), t=N)
            if e:
                for k in (-34, 34):                               # nervous eyes
                    c.drawCircle(x + k, 330, 24 * e, fill(0xFFFFFF))
                    c.drawCircle(x + k, 330, 24 * e, pen(INK, 6))
                    c.drawCircle(x + k + 9 * (1 if i < 2 else -1), 334, 9 * e, fill(INK))
        if b < 1:
            c.save()
            c.clipRect(rect(850, 480 - 280 + 520 * b, 580, 1000))
            P.card(c, 1140, 480, 1.7, "fire", 0, t=N)
            c.restore()
            P.flames(c, 1140, 480 - 200 + 500 * b, 2.6, N, 0.2, min(1, 8 * b) * (1 - ease(b, 0.85, 0.15)))
        else:
            for i in range(14):
                v = ((N - self.when("h5:fire")) * 0.5 + i / 14) % 1
                c.drawCircle(1140 + 90 * math.sin(i * 2.1 + N), 740 - 500 * v, 8 + 16 * v, fill(0x8C90A0, 0.6 * (1 - v)))
        label(c, "NOT AN ELEMENT", 1140, 850, 90, RED, 1, self.p("h5:element") * (1 - self.q("h5:it's-0.1", 0.2)))
        label(c, "IT HAPPENS", 1140, 480, 80, YEL, 1, self.p("h5:happens-0.2"))

    def simpler(self, c, u, t):
        N = self.now
        D.study(c, 1)
        br, g = self.q("h6:break-0.4", 0.6), self.q("h6:break+0.1", 0.9)
        person(c, 270, 960, 1.6, "lavoisier", 14, 90, 0.6, "ok", N, talk=True)
        for x, big, bc, small, sc, w in ((800, "O", RED, "H", SKY, "water"), (1200, "N", 0x6F86B8, "O", RED, "air")):
            if br < 1:                                            # the card falls and what it is made of flies apart
                P.card(c, x, 460 + 900 * br * br, 1.35, w, 50 * br * (1 if x > 1000 else -1), t=N)
            k = ease(br, 0.2, 0.8)
            if k > 0:
                P.ball(c, x, 420 + 130 * g, 82 * k, bc)
                text(c, big, x, 420 + 130 * g, 86 * k, INK, 1, "cap")
                for e in (-1, 1):
                    P.ball(c, x + e * (78 + 60 * g), 350 - 130 * g, 50 * k, sc)
                    text(c, small, x + e * (78 + 60 * g), 350 - 130 * g, 52 * k, INK, 1, "cap")
        out = self.q("h6:anything-0.2", 0.9)
        P.card(c, 1600 + 900 * out * out, 460, 1.35, "earth", 8 * math.sin(N * 12) * (out > 0), t=N)
        label(c, "CAN'T BREAK IT DOWN = ELEMENT", 1190, 830, 72, YEL, 1, self.p("h6:simpler-0.4"))

    def ring(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x2A1E4A))
        crowd(c, 560, 0.55, N, -40, 1960, 15, 2, cheer=0.6)
        shape(c, [(260, 640), (1660, 640), (1900, 1000), (20, 1000)], 0xD9E3F2, 10)
        for y, col in ((390, RED), (470, CREAM), (550, SKY)):
            pole(c, 260, y, 1660, y, 11, col)
        for x in (260, 1660):
            box(c, x - 24, 350, 48, 300, RED, 8)
        h1, h2, h3, end = (self.when("h7:" + w) for w in ("cook", "squash", "dissolve", "it's"))
        sq = math.exp(-4 * (N - h2)) if N > h2 else 0
        glow(c, 960, 680, 400, GREEN, 0.5)
        c.save()
        c.translate(960, 850)
        c.scale(1 + 0.5 * sq, 1 - 0.55 * sq)
        P.ball(c, 0, -130, 130, GREEN, 1, True, N, "ok")
        c.restore()
        P.flames(c, 960, 860, 2.0, N, 0.3, ease(N, h1 - 0.1, 0.2) * (1 - ease(N, h1 + 0.65, 0.2)))
        v = ease(N, h2 - 0.3, 0.3) * (1 - ease(N, h2 + 0.3, 0.4))
        if v > 0:
            y = lerp(-260, 620, v)
            pole(c, 960, y - 60, 960, y - 700, 30)
            box(c, 790, y - 70, 340, 160, STONE, 16)
        v = ease(N, h3 - 0.2, 0.3) * (1 - ease(N, h3 + 0.9, 0.3))
        if v > 0:
            for i in range(24):
                P.drop(c, 960 + 130 * math.sin(i * 2.7), 180 + 420 * ((N * 1.4 + i / 24) % 1), 20, 0xB8E04A, v)
        if N < self.when("h7:you"):
            label(c, "PASSED!", MID, 150, 170, GREEN, 1, self.p("h7:passed"))
        elif N > end:
            label(c, "STILL PHOSPHORUS", MID, 150, 140, GREEN, 1, self.p("h7:it's"))
        else:
            label(c, "ROUND %d" % (1 if N < h2 - 0.3 else 2 if N < h3 - 0.2 else 3), MID, 150, 140, YEL)

    def found(self, c, u, t):
        N = self.now
        P.space(c)
        glow(c, MID, 420, 800, GREEN, 0.5)
        P.element(c, MID, 420, 3.2 * pop(t, 0.05), "P", "31", GREEN)
        label(c, "AN ELEMENT", MID, 790, 130, YEL, 1, self.p("h8:element"))

    def cave(self, c, u, t):
        N = self.now
        D.wall(c, 0x6B4A34, 0xA9794A, 0x4A3424)
        for i in range(26):
            c.drawOval(rect(-200 + (i * 211) % 2200, -100 + (i * 131) % 860, 260, 130), fill(0x8A5F3A, 0.35))
        art = 0x5A1F14
        P.gold_bar(c, 500, 440, 1.2, N)
        shape(c, [(860, 440), (1050, 300), (1110, 410), (940, 490)], 0x7C8296, 9)
        text(c, "GOLD", 490, 520, 70, art, 1, "cap")
        text(c, "IRON", 990, 550, 70, art, 1, "cap")
        for i in range(6):                                        # stick people and two hands
            x = 200 + 170 * i
            c.drawCircle(x, 650, 20, fill(art))
            c.drawLine(x, 660, x, 740, pen(art, 12))
            for k in (-1, 1):
                c.drawLine(x, 740, x + k * 22, 800, pen(art, 11))
                c.drawLine(x, 684, x + k * 34, 650 + 14 * math.sin(N * 6 + i), pen(art, 11))
        for hx, hy in ((1480, 220), (1710, 320)):
            c.drawCircle(hx, hy, 46, fill(art))
            for i in range(5):
                q = -PI / 2 + (i - 2) * 0.5
                c.drawLine(hx, hy, hx + 92 * math.cos(q), hy + 92 * math.sin(q), pen(art, 19))
        k = self.p("h8:nobody-0.1")
        if k:
            label(c, "FOUND BY:", 1510, 560, 100, CREAM, 1, k)
            for i in range(9):                                    # smudged out
                c.drawOval(rect(1290 + 46 * i, 670 + 12 * (i % 3), 90, 60), fill(art, 0.65))
            label(c, "?", 1510, 705, 150, YEL, 1, self.p("h8:who"))

    def statue(self, c, u, t):
        N = self.now
        street(c, 0, 840)
        rays(c, 960, 480, 1400, N * 0.6, YEL, 0.2)
        off = self.q("h9:discoverer's-0.4", 0.5)
        box(c, 640, 700, 640, 260, STONE, 8)
        text(c, "HENNIG BRAND", 960, 780, 70, INK, off, "cap")
        text(c, "FIRST!", 960, 875, 80, 0x8A5A10, off, "cap")
        gold = skia.ColorFilters.Matrix([0.45, 0.45, 0.2, 0, 0.18, 0.36, 0.38, 0.16, 0, 0.08, 0.10, 0.12, 0.06, 0, 0.0, 0, 0, 0, 1, 0])
        c.saveLayer(None, skia.Paint(ColorFilter=gold))
        person(c, 960, 702, 1.2, "brand", 14, 150, 0, "smug", 0)
        hx, hy = hand(960, 702, 1.2, 1, 150)
        P.bucket(c, hx + 10, hy + 20, 0.9)
        c.restore()
        if off < 1:                                               # the cloth over it
            shape(c, [(x + 900 * off, y - 900 * off + 8 * math.sin(N * 3 + x)) for x, y in ((830, 190), (1010, 170), (1070, 90), (1210, 100), (1260, 690), (690, 690))], 0x4F6A9E, 9)
        v = self.q("h9:it's-0.2", 0.7)
        if v > 0:                                                 # a pigeon
            bird(c, lerp(-60, 960, v), lerp(60, 205, v) - 60 * math.sin(PI * v), N, 0x9AA3BC, 30 if v < 1 else 5)

    # ================================================== i. the table with holes in it
    def mendeleev(self, c, u, t):
        N = self.now
        D.study(c, 0)
        toss = min(1, self.p("i1:sixtythree-0.2"))
        person(c, 960, 960, 1.65, "mendeleev", 30 + 110 * toss, 30 + 110 * toss, 0.4 * math.sin(N * 3) * toss, "ok" if N < self.when("i1:no") else "shock", N)
        v = N - self.when("i1:sixtythree") + 0.2
        if v > 0:
            for i, (s, w, col) in enumerate((e[0], e[1], COLS[j]) for r in ROWS for j, e in enumerate(r) if e[0] not in GAPS):
                q, r, k = i * 2.399 + 0.3 * v, 380 + 420 * ((i * 7) % 5) / 5, ease(v, 0.02 * i, 0.6)
                c.save()
                c.translate(960 + 1.15 * r * math.cos(q) * k, 480 + 0.55 * r * math.sin(q) * k + 60 * (1 - k))
                c.rotate(40 * math.sin(v * 2 + i))
                P.element(c, 0, 0, 0.72, s, w, col)
                c.restore()
            label(c, "63 ELEMENTS", 960, 110, 110, YEL, 1, self.p("i1:elements"))
        else:
            label(c, str(int(lerp(1669, 1869, self.q("i1:two", 1.4)))), 330, 190, 170, YEL)
            tag(c, "DMITRI MENDELEEV", 960, 130, self.p("i1:dmitri"), 66)

    def table(self, c, u, t):
        """One long line, folded into rows, then the gaps, then what filled them."""
        N = self.now
        end = self.E["i2"]
        cell, x0, y0 = 158, 960 - 3 * 158, 190
        run = 3000 * ease(N, self.when("i2:saw") - 0.2, end - self.when("i2:saw"))
        for r, row in enumerate(ROWS):
            f = ease(N, end - 0.2 + 0.75 * r, 0.9)
            for q, (s, w) in enumerate(row):
                i, tx, ty = 7 * r + q, x0 + cell * q, y0 + cell * r
                x, y = lerp(380 + 172 * i - run, tx, f), lerp(470, ty, f) - 120 * math.sin(PI * f)
                on = pop(N, self.when("i2:lined") - 0.25 + 0.05 * i, 0.3)
                if x < -200 or x > 2150 or on <= 0:
                    continue
                b = N - (end + 3.7) - 0.32 * q                    # each column flashes in turn
                lit = math.sin(PI * b / 0.45) if f >= 1 and 0 < b < 0.45 else 0
                if s not in GAPS:
                    if lit:
                        glow(c, x, y, 170, CREAM, 0.6 * lit)
                    P.element(c, x, y - 12 * lit, on, s, w, mix(COLS[q], 0xFFFFFF, 0.45 * lit))
                    continue
                show = self.q("i3:gap-0.3", 0.4)
                c.drawRoundRect(rect(x - 70, y - 70, 140, 140), 16, 16, fill(0x0A1530, 0.75 * f))
                c.drawRoundRect(rect(x - 70, y - 70, 140, 140), 16, 16, pen(YEL, 6 + 3 * math.sin(N * 6) * show, f * (0.45 + 0.55 * show), (18, 14)))
                if show:
                    glow(c, x, y, 150, YEL, 0.3 * show)
                    text(c, "?", x, y - 16, 74, YEL, show, "cap")
                    text(c, w, x, y + 44, 36, YEL, self.q("i3:predicted", 0.3))
                at = self.when({"Ga": "i4:gallium", "Ge": "i4:germanium", "Sc": "i4!-0.3"}[s])
                v = min(1, max(0, (N - at + 0.3) / 0.3))
                if v > 0:
                    glow(c, x, y, 260 * v, CREAM, 0.7 * math.exp(-2 * max(0, N - at)))
                    P.element(c, x, lerp(-200, y, v * v), 1.0, s, GAPS[s], COLS[q])
        if N > self.when("i4") - 0.1:
            for s, a, b, y, at in (("GALLIUM", "68", "69.7", 210, "i4:gallium+0.15"), ("GERMANIUM", "72", "72.6", 560, "i4:germanium+0.15")):
                k = self.p(at)
                if k:
                    c.save()
                    c.translate(1720, y)
                    c.scale(k, k)
                    label(c, s, 0, 0, 48, CREAM)
                    label(c, "his guess: " + a, 0, 76, 44, YEL)
                    label(c, "found: " + b, 0, 140, 44, MINT)
                    c.restore()
        elif N > self.when("i3") - 0.1:
            person(c, 1790, 960, 1.2, "mendeleev", 80, 14, -0.7, "smug" if N > self.when("i3:predicted") else "ok", N, talk=True)
            label(c, "SOMETHING'S", 225, 300, 50, YEL, 1, self.p("i3:something's-0.1"))
            label(c, "MISSING", 225, 370, 66, YEL, 1, self.p("i3:missing-0.1"))

    def protons(self, c, u, t):
        N = self.now
        P.space(c)
        one, two, ff = self.when("i5:one") - 0.1, self.when("i5:two") - 0.1, self.when("i5:fifteen") - 0.2
        if N < one:
            z = ease(N, self.when("i5:tiny") - 0.6, 1.0)
            P.atom(c, 960, 460, lerp(9, 24, z), 15, t, 1, (2, 8, 5), lerp(100, 165, z), RED)
            k = self.p("i5:centre-0.2")
            if k:
                label(c, "TINY CENTRE", 1560, 170, 80, YEL, 1, k)
                arrow(c, 1400, 220, 1040, 420, YEL, 14, min(1, k))
            label(c, "PROTONS", 330, 760, 100, RED, 1, self.p("i5:protons"))
            return
        n, name, col, at, r = (1, "HYDROGEN", SKY, one, 150) if N < two else (2, "HELIUM", LILAC, two, 125) if N < ff else (15, "PHOSPHORUS", GREEN, ff, 78)
        glow(c, 620, 470, 700, col, 0.35)
        for i, (px, py) in enumerate(P.nucleus(n)):
            k = min(1, pop(N - at, 0.045 * i, 0.25))
            if k > 0:
                x, y = 620 + px * r * 1.25, 470 + py * r * 1.25 - 300 * (1 - k)
                P.ball(c, x, y, r, RED)
                text(c, "+", x, y, r, INK, 1, "cap")
        label(c, str(min(n, int((N - at) / 0.05) + 1)), 1400, 380, 380, col)
        label(c, name, 1400, 660, 110, CREAM, 1, pop(N - at, 0.05))

    def never_gold(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        g, no = self.p("i6:gold-0.1"), N > self.when("i7:never")
        P.pot(c, 700, 960, 1.1, N)
        person(c, 1130, 950, 1.45, "brand", 74 + 14 * math.sin(N * 3), 14, 0.0 if no else 0.2, "ok" if not no else "shock" if N < self.when("i7:nothing") else "sad", N, peg=not no)
        if no:                                                    # the peg falls off
            v = N - self.when("i7:never")
            c.save()
            c.translate(1130 + 60 * v, 500 + 500 * v * v)
            c.rotate(300 * v)
            for x in (-9, 1):
                box(c, x, -22, 8, 44, 0xE0B06A, 2)
            c.restore()
        P.atom(c, 330 + 7 * math.sin(N * 20) * (N > self.when("i6:boiling") and not no), 250, 24, 15, N, 1, (), 0, GREEN)
        label(c, "15", 570, 180, 170, GREEN)
        if g:
            P.atom(c, 1680, 250, 19 * g, 79, N, 1, (), 0, GOLD)
            label(c, "79", 1390, 180, 170, GOLD, 1, g)
            label(c, "GOLD", 1680, 500, 90, GOLD, 1, g)
        k = self.p("i7:never")
        if k:
            arrow(c, 740, 180, 1210, 180, CREAM, 18, min(1, k))
            cross(c, 970, 180, 90, self.q("i7:chance-0.1", 0.14), self.q("i7:chance+0.04", 0.14))

    def why_glow(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        dim(c, 0.72)
        late = self.q("i8:details-0.2", 0.5)
        x0, y0 = lerp(960, 600, late), 480
        glow(c, x0, y0, 760, GREEN, 0.55 + 0.05 * math.sin(N * 5))
        for j in range(4):
            for i in range(5):
                x, y = x0 + 95 * (i - 2.25 + 0.5 * (j % 2)), y0 - 126 + 84 * j
                P.ball(c, x, y, 50, GREEN)
                text(c, "P", x, y, 50, INK, 1, "cap")
        for i in range(12):                                       # oxygen lands, and each time there is a flash
            s = N / 1.7 + i * 5 / 12
            q, w = s % 1, (i * 2.399 + int(s) * 1.1) % (2 * PI)
            v = min(1, q / 0.7)
            x, y = x0 + lerp(1000, 290, v) * math.cos(w), y0 + lerp(760, 210, v) * math.sin(w)
            for e in (-1, 1):
                P.ball(c, x + 17 * e, y, 27, RED, 1 - ease(q, 0.8, 0.2))
            glow(c, x, y, 240, 0xD8FFE8, math.exp(-9 * (q - 0.7)) if q > 0.7 else 0)
        label(c, "+ OXYGEN", 960, 110, 100, RED, 1, self.p("i8:oxygen") * (1 - late))
        if late > 0:
            label(c, str(int(lerp(1669, 1974, ease(N, self.when("i8:details"), 1.8)))), 1440, 380, 260, YEL, 1, late)
            label(c, "305 YEARS LATER", 1440, 600, 84, CREAM, 1, self.p("i8:nineteen"))

    # ================================================== j. the light and the dark
    def match(self, c, u, t):
        N = self.now
        k = self.q("j1:end-0.1", 0.25)
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x1E1220))
        rays(c, MID, 430, 1500, N, 0xFF9A3D, 0.05 + 0.1 * k)
        glow(c, 960, 380, 1300 * k, 0xFF9A3D, 0.6)
        P.matchstick(c, lerp(500, 960, self.q("j1:somebody", 1.6)), 430, 1.8, N, k, -4)
        label(c, "1830", 330, 170, 170, YEL, 1, self.p("j1:eighteen"))
        for i in range(18):
            v = (N - self.when("j1:end")) * 1.4 + i * 0.05
            if 0 < v < 1:
                c.drawCircle(960 + 460 * v * math.cos(i * 0.35), 430 + 322 * v * math.sin(i * 0.35), 9 * (1 - v), fill(YEL))

    def easy_fire(self, c, u, t):
        N = self.now
        D.town(c, True)
        for i, w in enumerate("acdbe"):
            x = 250 + 355 * i
            person(c, x, 960, 1.35, w, 14, 150, 0.5, "ok", N + i)
            hx, hy = hand(x, 960, 1.35, 1, 150)
            P.matchstick(c, hx + 6, hy - 90, 0.45, N + i, pop(t, 0.12 * i, 0.3))

    def fumes(self, c, u, t):
        N = self.now
        P.factory(c)
        for r in range(2):
            y, s = ((720, 0.85), (930, 1.25))[r]
            for i in range(6 - r):
                silhouette(c, 180 + (320, 390)[r] * i, y, s, (0x1C1B28, 0x0C0C15)[r], 60 + 12 * math.sin(N * 4 + i))
            c.drawRect(rect(-200, y - 110 * s, 2400, 130 * s + 200 * r), fill((0x24222F, 0x15151F)[r]))
            for i in range(24):
                x = 60 + 84 * i
                c.drawLine(x, y - 110 * s, x, y - 140 * s, pen((0x8A7456, 0xC9A26B)[r], 7 * s))
                c.drawCircle(x, y - 142 * s, 6 * s, fill(0xB8E0B0))
        for i in range(30):
            v = (N * 0.14 + i / 30) % 1
            c.drawCircle((i * 379) % 2000 + 60 * math.sin(N * 0.5 + i), 860 - 640 * v, 60 + 90 * v, fill(0xB8D8BE, 0.13 * math.sin(PI * v)))
        k = self.q("j2:rotted-0.8", 0.8)
        if k > 0:
            dim(c, 0.6 * k)
            c.saveLayerAlpha(None, int(255 * k))
            silhouette(c, 960, 1080, 2.0, 0x08080F, 200)          # a hand to the jaw
            glow(c, 1000, 400, 150, GREEN, 0.4 * (0.8 + 0.2 * math.sin(N * 3)))
            c.restore()

    def walkout(self, c, u, t):
        N = self.now
        P.factory(c)
        out, win = self.q("j3:walked-0.3", 0.5), self.q("j3:won-0.2", 0.3)
        glow(c, 1500, 500, 1400 * out, 0xFFC27A, 0.55)
        up = (self.when("j3") + 0.2, self.when("j3:about"), self.when("j3:women"))
        for i in range(12):
            stand = ease(N, up[0 if i == 5 else 1 if i % 3 == 0 else 2] + 0.06 * i, 0.3)
            x = (100 + 165 * i + 140 * max(0, N - self.when("j3:walked")) + 200) % 2300 - 200
            person(c, x, 960 - 30 * (i % 2) + 130 * (1 - stand) - 14 * abs(math.sin(N * 7 + i)) * out, 1.15, "worker" if i % 2 else "worker2", 14, 14 + 136 * (i % 2) * max(win, out * (i % 3 == 0)), 0.5,
                   "ok" if win > 0.5 else "angry", N + i, walk=N * 7 if out > 0 else None, talk=out > 0)
        k = self.p("j3:better-0.3")
        if k:
            y = 250 + 10 * math.sin(N * 5)
            for x in (500, 1420):
                pole(c, x, y, x, 560, 13)
            c.save()
            c.translate(960, y)
            c.scale(k, 1)
            box(c, -520, -100, 1040, 210, 0xA3213F, 10)
            text(c, "WE WON!" if win > 0 else "TREAT US FAIRLY", 0, 4, 100, CREAM, 1, "cap")
            c.restore()
        else:
            label(c, "LONDON, 1888", 960, 150, 110, YEL, 1, self.p("j3:eighteen"))
            label(c, "1,400 WALKED OUT", 960, 290, 100, CREAM, 1, self.p("j3:walked-0.1"))

    def matchbox(self, c, u, t):
        N = self.now
        swap, turn = self.q("j4:box-0.4", 0.4), self.q("j4:side-0.4", 0.6)
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0x24406E))
        rays(c, MID, 480, 1500, N * 0.5, CREAM, 0.06)
        if swap < 1:
            c.save()
            c.translate(0, -1000 * swap)
            P.matchstick(c, 960, 330, 1.5, N, 0)
            stamp(c, "BANNED", 960, 470, 200, RED, min(1, self.p("j4:banned-0.1", 0.25)), -9)
            c.restore()
        if swap <= 0:
            return
        y, yaw, pitch, z = 440 + 900 * (1 - swap), lerp(0.45, 0.5, turn), lerp(1.0, 0.5, turn), 165
        D.solids(c, [((-2.1, -1.35, -0.55), (4.2, 2.7, 1.1), 0xD9483A, 0, ([], [], []))], 960, y, z, yaw, pitch)
        cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)

        def flat(px, py, pz):
            return 960 + z * (px * cy + py * sy), y - z * (pz * cp - (px * sy - py * cy) * sp)
        strip = [flat(-1.9, -1.35, 0.32), flat(1.9, -1.35, 0.32), flat(1.9, -1.35, -0.32), flat(-1.9, -1.35, -0.32)]
        shape(c, strip, 0x4A2226, 6)
        o, ex, ey = flat(0, 0, 0.55), flat(1, 0, 0.55), flat(0, -1, 0.55)
        m = skia.Matrix()
        m.setAll((ex[0] - o[0]) / 100, (ey[0] - o[0]) / 100, o[0], (ex[1] - o[1]) / 100, (ey[1] - o[1]) / 100, o[1], 0, 0, 1)
        c.save()                                                  # words lying on the top
        c.concat(m)
        text(c, "SAFETY", 0, -44, 92, CREAM, 1, "cap")
        text(c, "MATCHES", 0, 52, 72, YEL, 1, "cap")
        c.restore()
        k = self.p("j4:side-0.1")
        if k:
            qx, qy = ((strip[0][i] + strip[2][i]) / 2 for i in (0, 1))
            label(c, "IT'S HERE", 330, 830, 96, GREEN, 1, k)
            arrow(c, 600, 820, qx - 60, qy + 50, GREEN, 18, min(1, k))
        n = self.p("j4:not-0.1")
        if n:
            P.matchstick(c, 1700, 330, 1.1, N, 0, 12)
            label(c, "NOT HERE", 1640, 180, 80, RED, 1, n)

    def red_sky(self, c, u, t):
        N = self.now
        end, r = self.E["j5"], self.q("j5:they-0.4", 0.8)
        P.hamburg(c, 1)
        if r > 0:
            c.saveLayerAlpha(None, int(255 * r))
            P.hamburg(c, 2)
            c.restore()
        for i in range(24):                                       # smoke, very slow
            v = (N * 0.05 + i / 24) % 1
            c.drawCircle((i * 379) % 2100 - 60 + 40 * math.sin(N * 0.3 + i), 640 - 620 * v, 90 + 120 * v, fill(0x140A10, 0.22 * r * math.sin(PI * v)))
        dim(c, 0.97 * ease(N, end + 0.6, 1.4), 0x04050C)
        g = ease(N, end + 1.6, 1.2)
        if g > 0:
            P.lump(c, 960, 520, 16 * g, N, g)

    # ================================================== k. you're full of it
    def in_you(self, c, u, t):
        N = self.now
        P.space(c)
        have = self.when("k1:you've")
        k, b = self.q("k1:you've-0.1", 0.6), self.q("k2:bones-0.3", 0.5)
        if k < 1:
            z = (90 + 120 * min(1, self.p("k1:side-0.3")) + 10 * math.sin(N * 7)) * (1 - k)
            glow(c, MID, 480, 700, GREEN, 0.5 * (1 - k))
            P.heart(c, MID, 480, max(1, z), GREEN)
        if k > 0:
            P.skeleton(c, 960, 960, 1.95 * k, N, 0.25 + 0.75 * b, 0.55)
        q = self.p("k1:quarters")
        if q and N < self.when("k2") - 0.1:
            label(c, "750 GRAMS", 1500, 330, 120, GREEN, 1, q)
        for i, (px, py) in enumerate(((330, 260), (430, 640), (1560, 300), (1470, 680))):
            a = self.p("k2:locked%+.2f" % (0.12 * i - 0.2))
            if a and N > have:
                for j in range(4):
                    w = j * PI / 2 + 0.6 + 0.4 * N
                    P.ball(c, px + 84 * a * math.cos(w), py + 84 * a * math.sin(w), 42 * a, RED)
                P.ball(c, px, py, 62 * a, GREEN)
                text(c, "P", px, py, 64 * a, INK, 1, "cap")

    def dna(self, c, u, t):
        N = self.now
        end = self.E["k3"]
        P.space(c)
        e = self.q("k3:molecule-0.4", 0.5) * (1 - ease(N, end, 0.4))
        fly = ease(N, end + 0.2, 4.6)
        c.save()
        c.translate(960 - 330 * e, 470)
        c.rotate(12 + 60 * ease(N, end, 1.6))
        c.scale(1 + 1.6 * fly, 1 + 1.6 * fly)
        P.helix(c, 0, 220 * fly, 1500, 210, N, ease(t, 0, 1.0) + 0.02, 1.0, 2.6)
        c.restore()
        k = self.p("k3:backbone") * (1 - e)
        if k > 0.01 and N < end:
            label(c, "P = PHOSPHORUS", 1520, 200, 74, GREEN, 1, k)
        if e > 0:
            label(c, "ENERGY", 1500, 130, 100, YEL, 1, self.p("k3:energy-0.1") * e)
            for i in range(7):                                    # little batteries
                v = (N * 0.35 + i / 7) % 1
                x, y = 1080 + 900 * v, 260 + (i * 173) % 560 + 20 * math.sin(N * 3 + i)
                box(c, x + 58, y - 14, 14, 28, STONE, 4, e)
                box(c, x - 60, y - 32, 120, 64, 0x2F3A5E, 12, e)
                for j in range(3):
                    c.drawRect(rect(x - 46 + 33 * j, y - 18, 24, 36), fill(GREEN, e))

    def farm(self, c, u, t):
        N = self.now
        P.field(c)
        g, rock = self.q("k4:spread-0.2", 1.3), 1 - self.q("k4:and-0.25", 0.5)
        x = 2100 * g
        if rock < 1:
            person(c, x, 690, 0.95, "digger", 14, 90 + 20 * math.sin(N * 8), 0.6, "ok", N, walk=N * 8)
            c.drawRect(rect(-200, 680, 2400, 700), fill(0x8A6238))
            for i in range(12):
                for j in range(3):
                    px, py = 70 + 165 * i + 60 * (j % 2), 790 + 90 * j
                    k = 0.25 + 0.75 * ease(x, px, 200)
                    c.drawLine(px, py, px, py - 95 * k, pen(mix(0xA8A04A, 0x3F8F3A, k), 13))
                    for e in (0, 1):
                        c.drawOval(rect(px + (4 if e else -48 * k), py - 74 * k, 44 * k, 22 * k), fill(mix(0xB8AE5A, 0x5FBF4A, k)))
            if 0 < g < 1:
                for i in range(60):
                    v = (N * 1.2 + i * 0.137) % 1
                    c.drawCircle(x + 80 - 260 * v + 60 * math.sin(i), 480 + 330 * v, 7, fill(GREEN))
        if rock > 0:
            c.save()
            c.translate(2200 * (1 - rock), 0)
            c.drawRect(rect(-200, 860, 2600, 400), fill(0xCFC5AA))
            shape(c, [(980, 1200), (1020, 260), (1250, 160), (1500, 220), (1750, 120), (2300, 180), (2300, 1200)], 0xE9E2D0, 10)
            for i in range(5):
                c.drawLine(1050 + 12 * i, 330 + 150 * i, 2200, 290 + 150 * i, pen(0xCFC5AA, 14))
            sw = 10 * math.sin(N * 4)                             # a digger
            box(c, 340, 540, 210, 170, YEL, 16)
            box(c, 370, 565, 120, 90, SKY, 8)
            box(c, 300, 700, 400, 120, YEL, 16)
            box(c, 270, 810, 460, 90, 0x2A2F45, 44)
            for w, col in ((58, INK), (42, 0xE0A92A)):
                c.drawLine(620, 700, 800, 430 + 2 * sw, pen(col, w))
                c.drawLine(800, 430 + 2 * sw, 1010, 600 + 5 * sw, pen(col, w))
            shape(c, [(950, 590 + 5 * sw), (1090, 570 + 5 * sw), (1070, 700 + 5 * sw), (970, 690 + 5 * sw)], D.IRON, 9)
            for i in range(8):
                v = (N * 1.3 + i / 8) % 1
                c.drawCircle(1060 + 40 * math.sin(i * 3), 700 + 160 * v, 17 - 6 * v, fill(0xBDB292))
            label(c, "PHOSPHATE ROCK", 1510, 470, 72, GREEN, 1, self.p("k4:dig-0.4"))
            c.restore()

    def guess(self, c, u, t):
        N = self.now
        c.drawRect(rect(-200, -200, 2400, 1500), fill(0xCFE3EE))
        for i in range(19):
            c.drawLine(120 * i - 60, -200, 120 * i - 60, 820, pen(0xB5CEDC, 5))
            if i < 8:
                c.drawLine(-200, 120 * i, 2200, 120 * i, pen(0xB5CEDC, 5))
        c.drawRect(rect(-200, 820, 2400, 500), fill(0x8FAFC2))
        r = 1 - self.q("k5:so-0.3", 0.4)
        if r > 0:                                                 # the rock runs down
            z = 520 * (1 - 0.8 * self.q("k5:won't-0.3", 1.0))
            p = path([(960 - z, 880), (960 - 0.7 * z, 880 - 0.7 * z), (960 - 0.1 * z, 880 - z), (960 + 0.6 * z, 880 - 0.8 * z), (960 + z, 880)])
            c.drawPath(p, fill(0xE9E2D0, r))
            c.drawPath(p, pen(INK, 10, r))
        v, out = self.q("k5:scientists-0.3", 0.6), self.p("k6:wee-0.1")
        x = lerp(-300, 900, v)
        if out <= 0:
            if v > 0:
                P.bucket(c, x - 215, 830, 1.2)                    # hidden, badly
                person(c, x, 960, 1.75, "scientist", 30, 14, 0.4, "smug", N, walk=N * 8 if v < 1 else None)
                label(c, "?", 1450, 400, 330, 0x2F6FC0, 1, self.p("k5:guess-0.3") * (1 + 0.05 * math.sin(N * 8)))
            return
        rays(c, 900, 260, 1300, N, 0xFFB020, 0.3)
        person(c, 900, 990, 1.45, "scientist", 155, 155, 0, "ok", N, talk=True)
        P.bucket(c, 900, 360, 1.7 * out, shine=0.6, t=N)
        confetti(c, N)
        label(c, "WEE!", 1500, 400, 220, WEE, 1, out)
        c.saveLayerAlpha(None, 170)                               # Brand's ghost
        person(c, 330, 900 + 14 * math.sin(N * 4), 1.4, "brand", 150, 150, 0.4, "ok", N, talk=True, green=0.5)
        c.restore()

    def giant_star(self, c, u, t):
        N = self.now
        P.space(c)
        at = self.when("k7:explode") - 0.15
        if N > at:
            P.bang(c, 960, 460, 1150, N, ease(N, at, 1.5))
            c.drawRect(rect(-300, -300, 2600, 1800), fill(0xFFFFFF, max(0, 1 - (N - at) / 0.3)))
            return
        r = 210 + 170 * self.q("k7:made-0.2", 0.6) + 8 * math.sin(N * 3)
        x, y = 960 + 9 * self.q("k7:thrown", 1.0) * math.sin(N * 50), 460
        glow(c, x, y, r * 2.4, 0xFF7A3D, 0.7)
        c.drawCircle(x, y, r, fill(0xFF9A4A))
        for i in range(26):
            q, d = i * 2.399 + 0.1 * N, r * math.sqrt((i + 0.5) / 26) * 0.92
            c.drawCircle(x + d * math.cos(q), y + d * math.sin(q), 26 + 12 * math.sin(N * 2 + i), fill(0xFFD27A, 0.45))
        g = self.q("k7:phosphorus", 0.5)
        for i in range(16):
            q, d = i * 2.399 + 0.5 * N, 150 * math.sqrt((i + 0.5) / 16)
            if g > 0:
                P.ball(c, x + d * math.cos(q), y + d * math.sin(q), 24, GREEN, g)
        label(c, "GIANT STAR", 380, 130, 90, YEL, 1, self.p("k7:giant"))

    def cas_a(self, c, u, t):
        N = self.now
        z = self.q("k8:light-0.3", 1.0)
        P.space(c)
        if z > 0:
            c.save()
            c.translate(0, 900 * (1 - z))
            street(c, 1, 850)
            c.restore()
        P.cassiopeia(c, lerp(960, 1010, z), lerp(420, 190, z), lerp(400, 170, z), N)
        label(c, "CASSIOPEIA A", 960, 860, 90, YEL, 1, self.p("k8:cassiopeia") * (1 - z))
        label(c, "1681", 1420, 160, 150, YEL, 1, self.p("k8:sixteen"))
        b = self.q("k8:brand-0.4", 0.5)
        if b > 0:
            person(c, lerp(-300, 460, b), 960, 1.6, "brand", 14, 78 + 9 * math.sin(N * 20), 0.4, "angry", N, talk=True, down=0.8, walk=N * 9 if b < 1 else None)
            D.table(c, 870, 850, 420, 120, 0x7A4B2A)
            note(c, 870, 690, 330, 270, [("PAY ME", 70, RED), ("NOW!", 70, RED)], self.p("k8:arguing-0.3"), -5)

    def empty(self, c, u, t):
        N = self.now
        P.lab(c, 1)
        g = self.q("k10:priceless-0.8", 1.8)
        dim(c, 0.25)
        P.pot(c, 480, 960, 1.2, N, 0.2, 0x241A1C, 0, boil=0)
        c.drawLine(1440, 440, 1560, 440, pen(STONE, 20))          # the velvet coat on its hook
        coat(c, 1500, 446, 1.15, 1.5 * math.sin(N))
        D.table(c, 1000, 850, 420, 110)
        away = 1 - self.q("k9:he#2-0.2", 0.4)
        for s, y, at in (("BORN: ?", 330, "k9:born-0.1"), ("DIED: ?", 470, "k9:died-0.1")):
            k = self.p(at) * away
            if k > 0.01:
                label(c, s, 960, y, 110, CREAM, 1, k)
        P.jar(c, 1000, 824, 1.4, N, g)
        glow(c, 1000, 740, 1500 * g, GREEN, 0.4 * g)

    def tell_or_sell(self, c, u, t):
        N = self.now
        kn = self.E["k11"] + 1.7
        P.lab(c, 1)
        glow(c, 960, 700, 900, GREEN, 0.3)
        a, b = self.p("k11:tell-0.1"), self.p("k11:sell-0.1")
        for x, s, sub, col, k in ((390, "TELL", "THE WORLD", MINT, a), (1530, "SELL", "THE SECRET", RED, b)):
            if k:
                c.save()
                c.translate(x, 420)
                c.scale(k, k)
                pole(c, 0, 100, 0, 560, 22)
                box(c, -300, -170, 600, 300, col, 20)
                text(c, s, 0, -50, 170, INK, 1, "cap")
                text(c, sub, 0, 72, 66, INK, 1, "cap")
                c.restore()
        hit = N > kn
        person(c, 960, 960, 1.6, "brand", 14, 14, 0 if hit or not a else 0.8 * math.sin(N * 2.2) if b else -0.8, "shock" if hit else "ok", 0 if hit else N, green=0.3, talk=N > kn + 1.35)
        P.jar(c, 960, 860, 0.9, N)
        for i, x in enumerate((560, 960, 1360)):
            s = pop(N, kn + 0.3 * i, 0.16)
            if s and N < kn + 1.3:
                label(c, "KNOCK", x, (120, 80, 130)[i], 120, YEL, 1, s)
        bubble(c, 960, 130, 760, 190, "MY WIFE IS ILL!", pop(N, kn + 1.35, 0.25), 84, tail=0.3)
        dim(c, ease(N, self.dur - 0.7, 0.55), 0x000000)

    # ================================================== music and noises
    BEDS = [("a1", "wigs"), ("a2:this-0.2", "calm"), ("a5", "wigs"), ("c4", "calm"), ("c7", "wigs"), ("e2:every", "calm"), ("e4", "wigs"), ("f9!+0.2", "calm"), ("g1", "wigs"), ("g7", "calm"),
            ("h1", "plucky"), ("h9", "wigs"), ("i1", "plucky"), ("i8", "calm"), ("j1", "plucky"), ("j2:but-0.3", "calm"), ("k5", "wigs"), ("k7", "calm"), ("k11", "wigs")]
    HUSH = [("a2:gets-0.2", "a2:this"), ("d8:knock-0.1", "d9"), ("e2:out", "e2!+0.6"), ("k11!+1.6", "k11!+3.0")]

    def sounds(self, m):
        self.score(m)
        W_ = self.when

        def pops(at, g=0.14):
            m.pops([W_(q) for q in at.split()], g)

        def thud(at, g=0.42):
            m.thud(W_(at), g)

        def fx(name, at, g=0.3):
            for q in at.split():
                m.sfx(W_(q), name, g)

        def bell(at, hz, g=0.12, secs=2.0):
            m.add(W_(at), m.tone(hz, secs, 2.6, (1, 0.5, 0.3, 0.2)), g)

        def burn(at, secs, g=0.12):
            m.add(W_(at), m.noise(secs, 300, 2600), g)

        def bubbles(a, b, g=0.05):
            a, b, i = W_(a), W_(b), 0
            while a < b:
                m.add(a, m.tone(170 + 60 * ((i * 7) % 5), 0.09, 26, (1, 0.2), slide=2.5), g)
                a, i = a + 0.11 + 0.05 * ((i * 3) % 4), i + 1

        def shine(at, g=0.10):
            for k, hz in enumerate((523, 784, 1046, 1568)):
                m.add(W_(at) + 0.09 * k, m.tone(hz, 2.4, 2), g * 0.7)

        def notes(at, step, hz, scale, n, secs, decay, g):
            for i in range(n):
                m.add(W_(at) + step * i, m.tone(hz * 2 ** (scale[i % len(scale)] / 12), secs, decay), g)
        smooth = ("first_glow", "dance", "walk_home", "fumes", "red_sky", "in_you", "dna", "giant_star", "cas_a", "empty", "title", "berlin", "why_glow")
        for a, _, f in self.cuts[1:]:
            if f not in smooth:
                m.whoosh(a - 0.15, 0.07)
        # a
        bubbles("a1", "a2:what")
        pops("a1:hamburg+0.1 a1:rich-0.2 a2:gold")
        m.add(W_("a2:this-0.4"), m.tone(1400, 0.3, 9, slide=-1.2), 0.1)
        shine("a2:this", 0.16)
        burn("a3:bursts-0.05", 1.4, 0.3)
        pops("a3:nobody")
        burn("a4:light-0.15", 0.7, 0.2)
        bell("a4:destroy-0.3", 98, 0.16, 3.0)
        shine("a4:inside")
        pops("a5:gold a5!+0.25 a5!+0.55 a5!+1.05", 0.18)
        fx("metal_1", "a5!+1.45", 0.4)
        thud("a5!+1.45", 0.5)
        # b
        pops("b1:doctor b1:there's b2:alchemy b2:philosopher's b2:cheap")
        fx("ui_error_1", "b1:finished-0.1", 0.15)
        m.jingle(W_("b2:gold"), "good", 0.09)
        for i in range(4):                                        # a chicken
            m.add(W_("b3:nobody") + 0.35 * i, m.tone(620 + 90 * (i % 2), 0.12, 22, (1, 0.7, 0.4), slide=1.0), 0.08)
        for i, w in enumerate(("earth", "air", "fire", "water")):
            fx("cloth_%d" % i, "b3:%s-0.2" % w, 0.2)
        pops("b3:earth b3:air b3:fire b3:water b4:wee b4:yellow b4:gold b4:yellow#2")
        bell("b4!-0.3", 1046, 0.1)
        pops("b5:sixteen b5:wee b5:silver")
        thud("b5:didn't", 0.5)
        bell("b5:ideas-0.2", 1046, 0.1)
        m.jingle(W_("b6:money"), "bad", 0.06)
        for i in range(4):
            bell("b6:he%+.2f" % (0.4 * i - 0.1), 523 if i % 2 else 659, 0.11, 1.8)
        fx("metal_0", "b6:married", 0.25)
        for i in range(14):
            m.add(self.S["b7"] + 0.27 * i, m.tone(2300 + 70 * (i % 4), 0.25, 14), 0.03)
        fx("step_wood_1", "b7:then b7:then+0.35", 0.22)
        fx("hit_soft_1", "b7:started+0.35", 0.35)
        pops("b7:margaretha")
        # c
        pops(" ".join("c1:collected%+.2f" % (0.07 * i - 0.2) for i in range(7)), 0.09)
        pops("c1:days-0.2 c1:days-0.04 c1:days+0.12 c1:days+0.28", 0.1)
        m.add(W_("c1:really"), m.tone(1300, 0.9, 1.5, (1, 0.1), slide=-0.5), 0.08)
        fx("bodyfall_1", "c1:really+0.6", 0.3)
        pops("c2:fresh")
        thud("c2:nothing-0.1", 0.55)
        bubbles("c3", "c4", 0.06)
        burn("c3:hotter-0.2", self.E["c3"] - W_("c3:hotter") + 0.6, 0.16)
        pops("c3:syrup c3:left")
        m.add(W_("c4:white"), m.noise(1.8, 1500, 6000), 0.07)
        for i in range(4):
            m.add(W_("c4:glowing") + 0.26 * i, m.tone(1046 + 130 * i, 0.4, 9, slide=0.4), 0.08)
        shine("c5:cold", 0.12)
        pops("c5:couldn't")
        m.whoosh(W_("c6:fire-0.2"), 0.12)
        bell("c6:fire+0.45", 784, 0.12)
        pops("c6:four-0.2 c6:four-0.1 c6:four")
        notes("c6!+0.4", 0.3, 1046, (0, 4, 7, 12, 9, 7, 4, 2), 13, 0.8, 5, 0.06)
        pops(" ".join("c7:five%+.2f" % (0.1 * i - 0.2) for i in range(5)))
        m.add(W_("c7:lump"), m.tone(1568, 0.9, 6), 0.16)
        pops("c7:much c8:nobody's c8:one")
        thud("c8:eleven", 0.35)
        m.add(W_("c9:throwing"), m.noise(1.4, 700, 4000), 0.14)
        shine("c9:most", 0.1)
        fx("ui_error_2", "c9:good", 0.18)
        # d
        pops("d1:tell")
        fx("wood_knock_2", "d2+0.4", 0.5)
        for i in range(7):
            m.add(W_("d2:six-0.5") + 0.2 * i, m.tone(440 + 40 * i, 0.1, 30), 0.07)
        for i in range(6):
            m.add(self.S["d3"] + 0.6 * i + 0.2, m.tone(1900, 0.12, 30), 0.05)
        m.jingle(W_("d3:didn't"), "bad", 0.08)
        pops("d4:johann d4:how d4:how+0.2 d4:how+0.4 d5:told")
        thud("d5:wouldn't", 0.4)
        fx("ui_scratch_1", "d5:wrote d5:friend", 0.12)
        for i in range(2):
            m.add(self.S["d6"] + 0.55 + 0.12 * i, m.tone(2100 + 500 * i, 0.5, 8), 0.1)
        a = self.S["d7"]
        for i in range(int((W_("d7:sat-0.4") - a) / 0.14)):       # hooves
            if i % 4 != 3:
                m.sfx(a + 0.14 * i, "wood_knock_%d" % (i % 3), 0.12)
        m.add(W_("d7:deal-0.1"), m.tone(2300, 0.3, 12), 0.07)
        for i in range(3):
            for at in ("d8:knock", "k11!+1.7"):
                m.sfx(W_(at) + 0.3 * i, "wood_knock_%d" % i, 0.95)
        fx("door_open_1", "d9-0.1", 0.4)
        pops("d9:kunckel d10:wife")
        fx("door_close_1", "d10-0.05", 0.35)
        fx("ui_question_1", "d10:or", 0.16)
        thud("d11:sold", 0.6)
        for i in range(6):
            m.add(W_("d11:two") + 0.07 * i, m.tone(2200 + 90 * i, 0.3, 13), 0.05)
        fx("ui_scratch_2", "d12:wee-0.1", 0.2)
        m.jingle(W_("d12:wee+0.7"), "bad", 0.07)
        # e
        m.add(W_("e1:better-0.2"), m.noise(0.6, 700, 4000), 0.2)
        m.jingle(W_("e1:better+0.3"), "good", 0.09)
        pops("e1:tickets e1:tickets+0.12 e1:tickets+0.24 e2+0.1 e2:nine")
        for i in range(9):
            m.add(W_("e2:every") + 0.17 * i, m.noise(0.14, 500, 2600), 0.12)
        fx("cloth_2", "e2!+0.15", 0.15)
        shine("e2!+0.5", 0.2)
        m.add(W_("e2!+1.1"), m.noise(1.6, 400, 2200), 0.12)
        fx("ui_error_0", "e3:electric", 0.15)
        pops("e3:perhaps")
        fx("ui_question_2", "e3:glowworm+0.55", 0.16)
        pops("e4:toured e4:courts e4:charles e4:robert e5:almond e6:invented")
        m.add(W_("e6"), m.noise(2.6, 300, 2200), 0.12)
        pops("e6:himself")
        # f
        pops("f1:gottfried f1:calculus f2+0.1 f2:hanover f2:ten f2:month f2:plenty")
        fx("hit_soft_0", "f3:more", 0.3)
        fx("hit_soft_2", "f3:margaretha", 0.5)
        thud("f3:margaretha", 0.35)
        thud("f3:more#2", 0.75)
        fx("ui_error_1", "f4:easily f4:poor f4:disorderly", 0.13)
        m.jingle(W_("f4:skilled"), "good", 0.09)
        thud("f5:huge", 0.45)
        for i in range(7):
            m.sfx(W_("f5:soldiers-0.9") + 0.28 * i, "step_concrete_%d" % (i % 3), 0.3)
        m.jingle(W_("f6:army"), "good", 0.08)
        pops("f7:almost", 0.2)
        pops("f8:ten f8:treasure f8:magic")
        m.add(W_("f8:thousands-0.3"), m.noise(self.E["f8"] - W_("f8:thousands") + 0.6, 250, 1500), 0.11)
        m.jingle(W_("f9:nothing"), "bad", 0.09)
        fx("cloth_3", "f9:velvet", 0.35)
        pops("f9:velvet+0.7")
        for i in range(8):
            m.sfx(W_("f9!+0.4") + 0.52 * i, "step_concrete_%d" % (i % 3), 0.16)
        # g
        bubbles("g1", "g1:cracked-0.2", 0.04)
        for i in range(5):
            m.add(W_("g1:kept") + 0.28 * i, m.tone(300 + 20 * i, 0.1, 25, (1, 0.6)), 0.07)
        shine("g1:cracked", 0.12)
        m.jingle(W_("g1:cracked"), "good", 0.09)
        pops("g2:robert")
        for i in range(6):
            m.add(W_("g2:something-0.2") + 0.55 * i, m.tone(400 + 80 * (i % 4), 0.15, 16, slide=1.0), 0.1)
        thud("g3:which+0.25", 0.5)
        pops("g4:ambrose g4:teenager g4:missing")
        fx("step_concrete_1", "g4:hamburg-0.6 g4:hamburg-0.25 g4:hamburg+0.1", 0.2)
        burn("g5:hotter-0.1", 1.6, 0.34)
        thud("g5:hotter", 0.4)
        pops("g6:fifty")
        for i in range(24):
            m.add(W_("g6:rich-0.2") + 0.05 * i, m.tone(2000 + 80 * (i % 7), 0.22, 14), 0.035)
        notes("g7:phosphorus", 0.06, 523, (0, 2, 4, 7, 9, 12, 14, 16, 19, 21), 10, 1.0, 5, 0.07)
        pops("g7:means g7:means+0.25")
        # h
        m.add(W_("h1:scales-0.6"), m.noise(0.9, 500, 3000), 0.18)
        burn("h2:burned-0.1", 1.3, 0.15)
        pops("h2:antoine h2:more")
        fx("metal_0", "h2:more", 0.25)
        burn("h3:log", 1.5, 0.16)
        pops("h3:less h3:so h3:extra h4:burning h4:oxygen")
        notes("h4:grabbing+0.25", 0.176, 330, (0, 2, 4, 7, 9, 12), 12, 0.3, 12, 0.09)
        burn("h5:fire", 1.7, 0.2)
        pops("h5:isn't h5:happens")
        fx("hit_soft_3", "h6:break", 0.4)
        pops("h6:break+0.2 h6:break+0.5 h6:simpler")
        bell("h7:passed", 880, 0.14)
        bell("h7:cook-0.1", 988, 0.1, 1.0)
        burn("h7:cook", 0.8, 0.2)
        fx("metal_heavy_1", "h7:squash", 0.4)
        thud("h7:squash", 0.6)
        bubbles("h7:dissolve", "h7:dissolve+0.9", 0.08)
        m.jingle(W_("h7:it's"), "good", 0.1)
        pops("h8:element h8:nobody h8:who")
        thud("h9:discoverer's", 0.5)
        m.jingle(W_("h9:it's"), "good", 0.08)
        # i
        for i in range(10):
            m.add(self.S["i1"] + 0.2 + 0.1 * i, m.tone(500 + 30 * i, 0.07, 40), 0.05)
        m.add(W_("i1:sixtythree"), m.noise(0.9, 900, 5000), 0.16)
        pops("i1:dmitri i1:elements")
        notes("i2:lined-0.2", 0.05, 262, (0, 2, 4, 5, 7, 9, 11), 25, 0.3, 12, 0.05)
        for r in range(4):
            m.whoosh(W_("i2!-0.1") + 0.75 * r, 0.1)
            m.thud(W_("i2!+0.6") + 0.75 * r, 0.25)
        notes("i2!+3.8", 0.32, 392, (0, 2, 4, 5, 7, 9, 12), 7, 1.4, 3.5, 0.12)
        pops("i3:gap i3:something's i3:predicted")
        fx("ui_question_0", "i3:gap", 0.15)
        for at, hz in (("i4:gallium", 659), ("i4:germanium", 880)):
            fx("hit_soft_1", at, 0.4)
            bell(at, hz, 0.13)
        pops("i5:protons i5:hydrogen i5:helium")
        notes("i5:fifteen-0.2", 0.045, 330, tuple(range(15)), 15, 0.2, 16, 0.07)
        pops("i6:gold")
        bubbles("i6:boiling", "i7:never", 0.05)
        fx("ui_error_0", "i7:chance", 0.18)
        fx("hit_soft_0", "i7:never+0.9", 0.3)
        notes("i8:glow", 0.55, 1046, (0, 4, 7, 2, 9), 10, 1.2, 4, 0.04)
        bell("i8:nineteen", 784, 0.1)
        # j
        pops("j1:eighteen")
        burn("j1:end-0.15", 1.3, 0.34)
        burn("j2", 1.0, 0.16)
        bell("j2:rotted-0.4", 110, 0.16, 4.0)
        for i in range(12):
            m.sfx(W_("j3:walked") + 0.33 * i, "step_concrete_%d" % (i % 3), 0.22)
        pops("j3:eighteen j3:better")
        m.jingle(W_("j3:won"), "good", 0.09)
        thud("j4:banned", 0.55)
        pops("j4:side j4:not")
        m.add(W_("j5:they-0.3"), m.noise(self.E["j5"] - W_("j5:they") + 2.2, 50, 300), 0.14)
        bell("j5:hamburg-0.2", 98, 0.13, 4.5)
        bell("j5:discovered", 98, 0.11, 4.5)
        shine("j5!+1.8", 0.1)
        # k
        m.heart(W_("k1:side-0.3"), 0.3)
        m.heart(W_("k1:side+0.7"), 0.3)
        shine("k1:you've", 0.1)
        pops("k1:quarters k2:locked-0.2 k2:locked-0.08 k2:locked+0.04 k2:locked+0.16")
        shine("k2:bones", 0.08)
        pops("k3:backbone k3:energy")
        notes("k3!+0.2", 0.3, 392, (0, 4, 7, 11, 12, 11, 7, 4), 16, 1.2, 3.5, 0.06)
        fx("metal_heavy_2", "k4:dig", 0.2)
        pops("k4:dig")
        m.add(W_("k4:spread"), m.noise(1.3, 1200, 5000), 0.08)
        fx("step_tile_1", "k5:scientists-0.2 k5:scientists+0.15 k5:scientists+0.5", 0.2)
        pops("k5:guess")
        m.riser(W_("k5!"), W_("k6:wee-0.05"), 0.06)
        m.jingle(W_("k6:wee"), "good", 0.13)
        thud("k6:wee", 0.4)
        pops("k7:giant k7:phosphorus")
        m.riser(W_("k7:thrown"), W_("k7:explode-0.15"), 0.08)
        m.thud(W_("k7:explode-0.15"), 0.9)
        m.add(W_("k7:explode-0.15"), m.noise(2.6, 60, 900), 0.4)
        bell("k8:cassiopeia", 659, 0.09, 3.0)
        pops("k8:sixteen")
        fx("ui_scratch_1", "k8:arguing k8:pay", 0.14)
        bell("k9:born", 330, 0.08, 3.0)
        bell("k9:died", 262, 0.08, 3.0)
        shine("k10:priceless", 0.14)
        pops("k11:tell k11:sell", 0.17)
        pops("k11!+3.05", 0.2)

    # ================================================== thumbnail
    def cover(self, c, u, t):
        P.lab(c, 1)
        glow(c, 1300, 560, 1300, GREEN, 0.6)
        person(c, 600, 1330, 2.6, "brand", 20, 74, 0.8, "shock", 0.1, peg=True, green=0.25)
        P.bucket(c, 1380, 860, 2.6, STONE)
        P.lump(c, 1380, 440, 84, 0.2)
        for i in range(9):
            P.sparkle(c, 1090 + 72 * i, 270 + 80 * ((i * 3) % 4), 34, 0xE4FFEE)

    def thumbnail(self, out):
        s = skia.Surface(W * 2, H * 2)
        c = s.getCanvas()
        c.scale(2, 2)
        self.now = 0.0
        self.cover(c, 0, 0)
        for words, y, size, col in (("HE BOILED WEE", 130, 200, WEE), ("AND FOUND THIS", 965, 170, GREEN)):
            f = font("cap", size)
            x = 960 - f.measureText(words) / 2
            c.drawString(words, x, y + size * 0.36, f, pen(INK, 46))
            c.drawString(words, x, y + size * 0.36, f, fill(col))
        s.makeImageSnapshot().save(out, skia.kJPEG)


if __name__ == "__main__":
    Film.main()
