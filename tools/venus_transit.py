"""The Unluckiest Astronomer Ever: Guillaume Le Gentil and the transits of Venus of 1761 and 1769. A widescreen, 60 fps, 10 minute video.

How to run it: see tools/short_kit.py (--voice, --sheet, --stills, out.mp4, --thumbnail). Words: venus_script.py, approved by sam.
People, places and things: venus_draw.py. Scene tools (when, p, q, music): maths_duel.py. The turning globe: earth.py.

The history was checked against the pages listed under the script (claude.ai/artifact/Ugt9k2C9wCNCqzKbxWA7Ez), mainly
  americanscientist.org/node/2074            the voyages, the beef, the governor, the argument on the ship, the storm
  gerflint.fr/Base/Inde9/muthukumar.pdf      his own words about 1769, the shells, the court case, his marriage
  gerflint.fr/Base/Inde7/danino.pdf          the eclipse worked out with shells, clear skies in Manila, the retired list
  people.bu.edu/hudon/transit_jrasc_final.pdf    his quotes, how many people observed
The jokes on screen are made up, and so is the exact line of each voyage on the map between the places named in the sources.

Worked out with PyEphem: inner contact to inner contact in 1769 took 353.0 minutes from Vardo (Norway) and 329.7 from Tahiti; Venus left the Sun at
about 7:00 local time in Pondicherry, where the Sun rose with Venus already on it. The two lines on the Sun are drawn much further apart than they are.
"""
import math
import os
import sys

import numpy as np
import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wide_maths as WM  # noqa: E402,F401  (first: it sets the page size)
import duel_draw as D  # noqa: E402
import earth  # noqa: E402
import maths_duel as MD  # noqa: E402
import venus_draw as X  # noqa: E402
from archimedes_pi import box, label, path  # noqa: E402
from duel_draw import CREAM, GOLD, INK, LILAC, MINT, NIGHT, PAPER, PI, RED, STONE, YEL, glow, rays, rect  # noqa: E402
from maths_duel import bubble, confetti, shade, tag  # noqa: E402
from newton_leibniz import cross, hand, stamp  # noqa: E402
from pendulum_video import arrow, ease, fill, font, lerp, mix, pen, pop, text  # noqa: E402
from venus_draw import guy, lg  # noqa: E402
from venus_script import SCRIPT  # noqa: E402

MID, W, H = 960, 1920, 1080
IRON = 0x59627F
SOUND = {"Guillaume": "Geeyome", "Gentil": "Zhontee", "Chappe": "Shap", "Jean": "Zhon", "Lalande": "Lalond", "Jérôme": "Zherome"}
LENGTH = {"norway": 353.0, "tahiti": 329.7}                        # minutes
PLANETS = [("MERCURY", 0.387, 0xB8BCCB), ("VENUS", 0.723, 0xF1C98A), ("EARTH", 1.0, 0x4FA3E6), ("MARS", 1.524, 0xE8553D), ("JUPITER", 5.203, 0xD9A878), ("SATURN", 9.555, 0xE9CF94)]


def say(i, s):
    if i == "h12":                                                # said too fast, "Manila" comes out wrong
        return "Oh. And Manilla?"
    out = []
    for w in s.split():
        b = w.rstrip(",.?!")
        out.append(SOUND.get(b, b) + w[len(b):])
    return " ".join(out)


def big(c, s, x, y, size, col, k, rot=0.0):
    """Big words that pop up."""
    if k > 0.01:
        c.save()
        c.translate(x, y)
        c.rotate(rot)
        c.scale(k, k)
        label(c, s, 0, 0, size, col)
        c.restore()


def full(c, col):
    c.drawRect(rect(-300, -300, 2600, 1700), fill(col))


def zoom(c, k, x, y):
    c.translate(x, y)
    c.scale(k, k)
    c.translate(-x, -y)


def frame(c, k, ll, sx=960, sy=450):
    """Move the map so that the place ll is at (sx, sy), k times bigger."""
    x, y = X.at(ll)
    c.translate(sx, sy)
    c.scale(k, k)
    c.translate(-x, -y)


def rock(c, t, much=3.0):
    c.translate(MID, 900)
    c.rotate(much * math.sin(t * 1.3))
    c.translate(-MID, -900 + 14 * math.sin(t * 1.9))


def look_in(c, t, off, u, R=330, dot=1 / 22, wob=0.0):
    """What you see down a telescope: black, a round window, the Sun."""
    full(c, 0x05070F)
    c.save()
    p = skia.Path()
    p.addCircle(MID, 460, 430)
    c.clipPath(p, True)
    c.drawRect(rect(400, 0, 1200, 960), fill(0x241A2E))
    q = X.transit(c, MID + wob * math.sin(t * 2.1), 460 + wob * 0.7 * math.sin(t * 2.7), R, u, off, dot, t=t)
    c.restore()
    c.drawCircle(MID, 460, 430, pen(GOLD, 26))
    c.drawCircle(MID, 460, 446, pen(INK, 9))
    return q


class Film(MD.Film):
    SCRIPT = SCRIPT
    SAY = {i: say(i, s) for i, s, _ in SCRIPT if say(i, s) != s}
    NUMBERS = {("seventeen", "sixtynine"): "1769", ("seventeen", "sixtyone"): "1761", ("seventeen", "sixtyeight"): "1768", ("seventeen", "seventyone"): "1771",
               ("seventeen", "sixteen"): "1716", ("seventeen", "sixty"): "1760", ("seventeen", "hundreds"): "1700s", ("twenty", "twelve"): "2012",
               ("twenty", "one", "seventeen"): "2117", ("a", "hundred", "and", "five"): "105", ("nought", "point", "seven"): "0.7",
               ("a", "hundred", "and", "fiftythree"): "153", ("a", "hundred", "and", "twenty"): "120", ("a", "hundred", "and", "fifty"): "150"}
    SCENES = [
        ("a1", 0, "polish"), ("a2", -0.15, "nine_years"), ("a2:stuck", -0.35, "war"), ("a2:blown", -0.2, "blown"), ("a2:flattened", -0.25, "flattened"),
        ("a3", -0.15, "crossing"), ("a4", -0.15, "sunny_may"), ("a5", -0.15, "looks_up"), ("a5", 2.5, "title"),
        ("b1", -0.2, "tape"), ("b2", -0.15, "guesses"), ("b3", -0.15, "orbits"), ("b6", -0.15, "thumbs_up"), ("b8", -0.15, "two_eyes"),
        ("c1", -0.2, "line_up"), ("c1:see", -0.2, "six_hours"), ("c2", -0.15, "tracks"), ("c3", -0.15, "race"), ("c4", -0.15, "parts"),
        ("c7", -0.15, "halley"), ("c8", -0.15, "future"), ("c9", -0.15, "pairs"), ("c10", -0.15, "tickets"),
        ("d1", -0.2, "everyone"), ("d2", -0.15, "sent"), ("d2:thirtyfour", -0.45, "stats"), ("d3", -0.15, "bye"), ("d4", -0.15, "surrounded"), ("d5", -0.15, "waiting"),
        ("d6", -0.15, "wrong_way"), ("d7", -0.15, "news"), ("d8", -0.15, "slide"),
        ("e1", -0.2, "calm_sea"), ("e2", -0.15, "sees_it"), ("e3", -0.15, "when_where"), ("e4", -0.15, "sick_clock"), ("e5", -0.15, "worthless"), ("e5!", 0.3, "alone"),
        ("e6", -0.15, "go_home"), ("e8", -0.15, "stays"),
        ("f1", -0.2, "coast"), ("f1:studied", -0.25, "winds"), ("f1:collected", -0.25, "shells"), ("f2", -0.15, "beef"), ("f3", -0.15, "double"), ("f4", -0.15, "best_spot"),
        ("f5", -0.15, "governor"), ("f6", -0.15, "from_paris"), ("f7", -0.15, "remember"), ("f8", -0.15, "argument"), ("f9", -0.15, "wheel"),
        ("g1", -0.2, "tangle"), ("g2", -0.15, "builds"), ("g3", -0.15, "red_arm"), ("g4", -0.15, "lamp"), ("g5", -0.15, "eclipse"), ("g6", -0.15, "lesson"),
        ("g7", -0.15, "jupiter"), ("g8", -0.15, "ready"),
        ("h1", -0.2, "wakes"), ("h2", -0.15, "covered"), ("h3", -0.15, "plank"), ("h4", -0.15, "behind_it"), ("h5", -0.15, "storm"), ("h6", -0.25, "waiting_grey"), ("h8", -0.2, "slips_off"),
        ("h8", 2.2, "stands"), ("h9", -0.15, "lovely"), ("h10", -0.15, "fate"), ("h11", -0.15, "pen_drops"), ("h12", -0.2, "oh"), ("h12:manila", 0.35, "manila"),
        ("i1", -0.2, "crawls"), ("i2", -0.15, "big_wave"), ("i3", -0.15, "new_year"), ("i4", -0.15, "the_spanish"), ("i5", -0.15, "home"),
        ("j1", -0.2, "knocks"), ("j2", -0.15, "tug"), ("j3", -0.15, "alive"), ("j4", -0.15, "pockets"), ("j5", -0.15, "court"), ("j6", -0.15, "only_shells"), ("j7", -0.15, "retired"),
        ("j8", -0.15, "place_back"), ("j8:married", -0.3, "wedding"), ("j8:wrote", -0.3, "books"), ("j9", -0.15, "pond"),
        ("k1", -0.2, "zoom_out"), ("k3", -0.15, "tahiti"), ("k4", -0.15, "chappe"), ("k5", -0.15, "hat_off"), ("k6", -0.15, "together"), ("k7", -0.15, "ink_drop"), ("k8", -0.15, "answer"),
        ("k9!", 0.25, "scale"), ("k10", -0.15, "two_percent"), ("k11", -0.15, "far_star"), ("k12", -0.15, "next_one"), ("k13", -0.15, "ending")]

    # ================================================== a. one morning in June
    def polish(self, c, u, t):
        N = self.now
        X.pondi(c, "predawn", 0.0)
        X.stars(c, 90, 3, 0.9 - 0.5 * u, 560, N)
        c.save()
        zoom(c, 1 + 0.12 * ease(t, 2, 7), 900, 620)
        X.scope(c, 1000, 930, 2.1, -32)
        rub = 14 * math.sin(N * 11) * (1 - self.q("a1:standing-0.4", 0.4))
        lg(c, 640, 940, 1.35, 10, 74 + rub, 0.8, "ok" if N < self.when("a1:standing") else "smug", N)
        hx, hy = hand(640, 940, 1.35, 1, 74 + rub)
        box(c, hx - 20, hy - 26, 60, 44, 0xFFFFFF, 10)
        c.restore()
        tag(c, "INDIA, 4 JUNE 1769", 460, 100, self.p("a1+0.15") * (1 - self.q("a1:french", 0.3)), 66)
        tag(c, "GUILLAUME LE GENTIL", 500, 100, self.p("a1:guillaume"), 66, MINT)

    def nine_years(self, c, u, t):
        zoom(c, 1.25, *X.at((62, 5)))
        X.atlas(c)
        v = ease(t, 0.1, 2.2) * len(X.TANGLE)
        for i, r in enumerate(X.TANGLE):
            X.route(c, r, v - i)
        shade(c, 0.35)
        big(c, "%d YEAR%s" % (n := max(1, min(9, round(9 * self.q("a2:been", 1.6)))), "S" if n > 1 else ""), 960, 440, 280, YEL, pop(t, 0.05, 0.3))

    def war(self, c, u, t):
        N = self.now
        X.sky(c, "dusk")
        X.waves(c, N, 700, "dusk")
        lg(c, MID, 960, 1.35, 150, 150, 0.4 * math.sin(N * 9), "shock", N)
        for k, x in ((1, 260), (-1, 1660)):
            c.save()
            c.translate(x, 640)
            c.scale(k * 1.7, 1.7)
            D.cannon(c, 0, 0, 1, -12)
            c.restore()
            q = (t * 1.6 + (0.4 if k > 0 else 0)) % 1
            for i in range(6):
                c.drawCircle(x + k * (350 + 260 * q * (0.4 + i / 6)), 570 - 40 * i * q, 40 + 70 * q, fill(0xD8DCE8, 0.85 * (1 - q)))
            c.drawCircle(x + k * (340 + 900 * q), 560 - 260 * math.sin(PI * q), 34, fill(INK))

    def blown(self, c, u, t):
        N = self.now
        X.sky(c, "storm")
        X.waves(c, N * 1.6, 700, "storm", 34)
        for i in range(12):
            q = (t * 1.2 + i * 0.137) % 1
            c.drawLine(-300 + 2500 * q, 90 + 62 * i, -60 + 2500 * q, 90 + 62 * i, pen(CREAM, 8, 0.6))
        c.save()
        c.translate(300 + 900 * u, 560 - 120 * math.sin(PI * u))
        c.rotate(330 * u - 10)
        X.frigate(c, 0, 90, 1.1)
        c.restore()

    def flattened(self, c, u, t):
        N = self.now
        full(c, 0x5A1F33)
        rays(c, MID, 480, 1500, N, RED, 0.2)
        fall = ease(self.since("a2", "plate"), -0.25, 0.3)
        sq = 1 - 0.62 * fall
        c.save()
        c.translate(MID, 940)
        c.scale(1 + 0.5 * fall, sq)
        lg(c, 0, 0, 1.4, 150, 150, 0, "shock", N)
        c.restore()
        X.steak(c, MID, lerp(-300, 560, fall ** 2), 1.75, N, rot=4 * math.sin(N * 5) * fall)

    def crossing(self, c, u, t):
        N = self.now
        full(c, 0x14122E)
        X.stars(c, 110, 5, 0.7, 1000, N)
        rays(c, MID, 480, 1700, N * 0.4, YEL, 0.10)
        X.transit(c, MID, 480, 400, ease(self.now, self.when("a3:venus") - 0.6, self.E["a3"] - self.when("a3:venus") + 1), dot=1 / 20, t=N)
        k = self.p("a3:happen")
        n = round(105 * self.q("a3:happen", self.when("a3:hundred") - self.when("a3:happen") + 0.5))
        big(c, "NEXT ONE: %d YEARS" % n, MID, 800, 130, YEL, k)
        big(c, "VENUS", MID, 90, 100, CREAM, self.p("a3:venus") * (1 - self.q("a3:happen-0.2", 0.2)))

    def sunny_may(self, c, u, t):
        X.pondi(c, "day")
        day = min(31, 1 + int(t * 14))
        X.calendar(c, MID, 480, 1.75, "MAY", "", (t * 14) % 1 if day < 31 else 0, lambda q: (X.sun(q, 0, 40, 62, face=1), text(q, str(day), 124, 150, 54, INK, 1, "cap")))
        for i in range(5):
            X.sun(c, 250 + 1420 * (i / 4), 150 + 30 * abs(i - 2), 52 * pop(t, 0.15 + 0.2 * i, 0.3), beams=0)

    def looks_up(self, c, u, t):
        N = self.now
        X.pondi(c, "predawn", 0.0)
        X.scope(c, 1000, 930, 2.1, -32)
        up = self.q("a5:looks", 0.4)
        lg(c, 690 - 10 * up, 940, 1.35, 10, 60, 0.8, "ok", N, lean=8 * up)
        zoom_up = ease(t, 1.2, 1.2)
        shade(c, 0.6 * zoom_up)

    def title(self, c, u, t):
        N = self.now
        X.sky(c, "predawn")
        X.stars(c, 80, 3, 0.4, 900, N)
        y = lerp(900, 560, ease(t, 0, 0.5))
        X.cloud(c, MID, y, 2.7, N, "smug")
        for s, yy, size, col, d in (("THE UNLUCKIEST", 120, 170, CREAM, 0.8), ("ASTRONOMER EVER", 850, 170, YEL, 1.1)):
            big(c, s, MID, yy, size, col, pop(t, d, 0.35))

    # ================================================== b. how far is the Sun?
    def tape(self, c, u, t):
        N = self.now
        X.pondi(c, "day", 0.0, False)
        X.sun(c, 1560, 260, 170, N, beams=1)
        out = self.q("b1:far-0.6", 0.9)
        lg(c, 560, 940, 1.4, 14, lerp(20, 128, out), 0.8, "ok" if u < 0.9 else "sad", N, lean=6 * out)
        hx, hy = hand(560, 940, 1.4, 1, lerp(20, 128, out))
        c.save()
        c.translate(hx, hy)
        c.rotate(-32)
        c.drawRect(rect(0, -16, 330 * out, 32), fill(YEL))
        c.drawRect(rect(0, -16, 330 * out, 32), pen(INK, 6))
        for i in range(int(330 * out // 30)):
            c.drawLine(30 * i, -16, 30 * i, -2, pen(INK, 5))
        box(c, -44, -40, 74, 76, RED, 16)
        c.restore()
        k = self.p("b1:sun")
        big(c, "HOW FAR?", 1030, 640, 150, YEL, k)

    def guesses(self, c, u, t):
        N = self.now
        D.study(c, 1)
        for i, (who, s, at) in enumerate((("wig1", "FAR", "b2:there"), ("wig2", "VERY FAR", "b2:were"), ("wig3", "FURTHER!", "b2:guesses"))):
            x, k = 420 + 540 * i, self.p(at)
            sulk = N > self.when("b2:nobody")
            guy(c, x, 950, 1.3, who, 150, 150, (0.9, 0.9 * math.sin(N * 3), -0.9)[i] if sulk else 0, "angry" if sulk else "smug", N + i)
            if k > 0.01:
                c.save()
                c.translate(x, 330)
                c.scale(k, k)
                c.rotate(3 - 3 * i)
                box(c, -230, -90, 460, 180, PAPER, 14)
                text(c, s, 0, 0, 80, INK, 1, "cap")
                c.restore()

    def orbits(self, c, u, t):
        N = self.now
        c.translate(0, -30)
        full(c, 0x0C1233)
        X.stars(c, 130, 9, 0.6, 1100, N)
        ox, oy, R = 700, 500, 330
        found = self.q("b5:one", 0.5)
        for i, (name, r, col) in enumerate(PLANETS[:4]):
            k = ease(t, 0.3 + 0.3 * i, 0.6)
            rx, ry = R * r * k, R * r * k * 0.82
            c.drawOval(rect(ox - rx, oy - ry, 2 * rx, 2 * ry), pen(CREAM, 4, 0.35 + 0.4 * found))
            q = 0.55 * N / r ** 1.5 + i * 1.9
            if name == "EARTH":
                q = 0.0
            if name == "VENUS":
                q = -0.9
            px, py = ox + rx * math.cos(q), oy + ry * math.sin(q)
            if name == "EARTH":
                c.drawLine(ox, oy, px, py, pen(MINT, 10, self.q("b3:earth", 0.4)))
            elif name == "VENUS":
                c.drawLine(ox, oy, px, py, pen(YEL, 10, self.q("b3:venus", 0.4)))
            else:
                c.drawLine(ox, oy, px, py, pen(LILAC, 8, self.q("b5:all-0.1", 0.4)))
            s = 26 if i else 18
            c.drawCircle(px, py, s, fill(col))
            c.drawCircle(px, py, s, pen(INK, 6))
        X.sun(c, ox, oy, 62, N)
        big(c, "1 STEP", ox + 200, oy + 48, 62, MINT, self.p("b3:one"))
        big(c, "0.7", ox + 40, oy - 190, 74, YEL, self.p("b3:nought"))
        k = self.p("b3:map")
        if k > 0.01:
            c.save()
            c.translate(1560, 360)
            c.scale(k, k)
            box(c, -260, -170, 520, 340, PAPER, 16)
            text(c, "MAP SCALE", 0, -110, 60, INK, 1, "cap")
            c.drawLine(-170, 10, 170, 10, pen(INK, 14))
            for q in (-170, 170):
                c.drawLine(q, -20, q, 40, pen(INK, 14))
            w = 1 + 0.12 * math.sin(N * 9) * (self.when("b4:long") < N < self.E["b4"])
            text(c, "1 STEP = ???", 0, 104, 64 * w, 0xA3213F, 1, "cap")
            c.restore()
        big(c, "FIND ONE,", 1560, 660, 92, CREAM, self.p("b5:one"))
        big(c, "GET THEM ALL", 1545, 760, 80, MINT, self.p("b5:all-0.1"))

    def thumbs_up(self, c, u, t):
        N = self.now
        X.sky(c, "day")
        c.drawRect(rect(-300, 640, 2600, 700), fill(0x6FBF73))
        c.drawLine(-300, 640, 2300, 640, pen(0x3E7F4B, 8))
        X.palm(c, MID - 35, 700, 0.62, 0)
        near = 0.0
        a7 = self.S["b7"]
        swap = self.when("b6:swap")
        if N < self.when("b6:close"):
            side, both = 0, True
        elif N < swap:
            side, both = -1, False
        else:
            side, both = (1 if int((N - swap) / 0.62) % 2 == 0 else -1), False
        if N > a7:
            near = ease(N, self.when("b7:closer") - 0.4, 1.6) - 0.9 * ease(N, self.when("b7:tells") - 0.3, 0.8)
        jump = lerp(130, 330, max(0, near))
        up = self.q("b6:thumb-0.4", 0.5)
        X.thumb(c, MID - side * jump, lerp(1500, 640, up), lerp(0.95, 1.65, max(0, near)))
        for k in (-1, 1):
            X.eye(c, MID + k * 720, 170, 1.35, 1 if both or side == k else 0)
        text(c, "LEFT EYE", MID - 720, 300, 50, INK, 1, "cap")
        text(c, "RIGHT EYE", MID + 720, 300, 50, INK, 1, "cap")
        big(c, "TRY IT!", MID, 110, 130, YEL, pop(N, self.E["b6"] + 0.3, 0.3) * (1 - ease(N, a7 - 0.2, 0.2)))
        k = self.p("b7:bigger-0.1") * (1 - self.q("b7:tells-0.3", 0.3))
        big(c, "CLOSE = BIG JUMP", MID, 110, 110, YEL, k)
        k = self.p("b7:tells")
        big(c, "FAR = SMALL JUMP", MID, 110, 110, YEL, k)
        if N > a7:
            arrow(c, MID, 860, MID - jump, 860, RED, 14)
            arrow(c, MID, 860, MID + jump, 860, RED, 14)

    def two_eyes(self, c, u, t):
        N = self.now
        full(c, 0x0C1233)
        X.stars(c, 150, 2, 0.7, 1100, N)
        go = self.q("b8:opposite-0.6", 0.8)
        close = self.p("b8+0.1") * (1 - self.q("b8:two-0.3", 0.3))
        earth.globe(c, 480, 480, 330, 60 + 4 * t, 10)
        if close > 0.01:
            for k in (-1, 1):
                X.eye(c, 480 + 60 * k, 420, 0.5 * close)
        if go > 0:
            for k, col in ((-1, RED), (1, MINT)):
                yy = 480 + k * 270 * go
                X.eye(c, 610, yy, 0.95, look=1)
                c.drawLine(710, yy, lerp(710, 1360, go), lerp(yy, 480, go), pen(col, 9))
        v = self.q("b8:venus-0.35", 0.5)
        if v < 1:
            X.thumb(c, 1420, 500, 0.9 * self.p("b8:thumb-0.2") * (1 - v) + 0.001)
        if v > 0:
            r = 130 * pop(N, self.when("b8:venus") - 0.3, 0.5)
            glow(c, 1420, 480, r * 2, 0xF1C98A, 0.4)
            c.drawCircle(1420, 480, r, fill(0xF1C98A))
            c.drawArc(rect(1420 - r * 0.7, 480 - r * 0.5, r * 1.2, r * 0.5), 200, 110, False, pen(0xD9A060, 14))
            c.drawArc(rect(1420 - r * 0.6, 480, r * 1.3, r * 0.5), 20, 110, False, pen(0xD9A060, 14))
            c.drawCircle(1420, 480, r, pen(INK, 9))
            big(c, "VENUS", 1420, 700, 110, YEL, self.p("b8:venus"))

    # ================================================== c. a dot on the Sun
    def line_up(self, c, u, t):
        N = self.now
        full(c, 0x0C1233)
        X.stars(c, 130, 7, 0.6, 1100, N)
        X.sun(c, 330, 470, 240, N, beams=1)
        k = self.q("c1:passes", 1.3)
        vx, vy = 1040, lerp(-80, 470, k)
        c.drawLine(560, 470, 1600, 470, pen(YEL, 7, 0.8 * ease(k, 0.85, 0.15), (22, 20)))
        c.drawCircle(vx, vy, 74, fill(0xF1C98A))
        c.drawCircle(vx, vy, 74, pen(INK, 9))
        earth.globe(c, 1640, 470, 110, 60 + 10 * t, 10, edge=6)
        for s, x, y, at in (("SUN", 330, 780, 0.3), ("VENUS", 1040, 640, 1.8), ("EARTH", 1640, 680, 0.5)):
            big(c, s, x, y, 84, CREAM, pop(t, at, 0.3))

    def six_hours(self, c, u, t):
        N = self.now
        full(c, 0x14122E)
        a, b = self.when("c1:crawling") - 0.4, self.when("c1:called")
        v = lerp(0.06, 0.94, ease(N, a, b - a))
        X.transit(c, 780, 470, 400, v, dot=1 / 26, t=N)
        X.clock(c, 1500, 360, 170, 6 + 6 * ease(N, a, b - a))
        big(c, "%d HOURS" % round(6 * ease(N, a, b - a)), 1500, 650, 100, CREAM, self.p("c1:six-0.4"))
        k = self.p("c1:transit-0.1")
        if k:
            stamp(c, "A TRANSIT", 700, 640, 135, YEL, min(1, k), -5)

    def rig(self, c, yaw, pitch, y=470, scale=430):
        full(c, 0x0C1233)
        X.stars(c, 130, 7, 0.5, 1100, self.now)
        return X.Line3(930, y, scale, yaw, pitch)

    def tracks(self, c, u, t):
        N = self.now
        s = self.rig(c, 0.95 - 0.1 * u, 0.14)
        s.disc(c)
        go = {1: self.q("c2:crosses-0.2", 1.6), -1: self.q("c2:crosses#2-0.2", 1.6)}
        for k in (1, -1):
            seen = self.q("c2:north-0.3" if k == 1 else "c2:south-0.3", 0.6)
            s.tracks(c, go[k], k)
            h = s.half(1)                                          # one Venus: both lines of sight always pass through it
            south = self.q("c2:south-0.3", 0.6) > 0
            m = s.half(-1) if south else h
            s.sights(c, seen, max(-m, min(m, lerp(-h, h, go[-1] if south else go[1]))), k)
        big(c, "NORTH", 330, 180, 90, RED, self.p("c2:north"))
        big(c, "SOUTH", 330, 760, 90, MINT, self.p("c2:south"))
        text(c, "not to scale", 1000, 860, 40, CREAM, 0.6)

    def two_lines(self, c, x, y, R, u, dot=1 / 22, sep=0.22):
        """The two tracks on the Sun, one above the other. u: how much time has passed, 1 when the longer one is done."""
        X.sun(c, x, y, R, self.now)
        h0 = X.chord(R, 0.34 * R)
        out = []
        for off, col in ((-0.34, RED), (-0.34 - sep * 1.4, MINT)):
            h = X.chord(R, off * R)
            v = min(1, u * h0 / h)
            yy, px = y + off * R, x - h + 2 * h * v
            c.drawLine(x - h, yy, x + h, yy, pen(INK, 5, 0.35))
            c.drawLine(x - h, yy, px, yy, pen(INK, 17))
            c.drawLine(x - h, yy, px, yy, pen(col, 10))
            c.drawCircle(px, yy, R * dot, fill(INK))
            out.append((v * h / h0, v >= 1, px, yy))
        return out

    def race(self, c, u, t):
        N = self.now
        full(c, 0x14122E)
        g = ease(N, self.when("c3:longer") - 0.2, 0.01) * min(1, max(0, (N - self.when("c3:longer")) / 4.6))
        q = self.two_lines(c, 620, 500, 420, g)
        for i, (v, done, _, _) in enumerate(q):
            y, col = (620, 250)[i], (RED, MINT)[i]
            X.stopwatch(c, 1250, y, 120, v * 0.9, col)
            big(c, ("LONGER LINE", "SHORTER LINE")[i], 1630, y - 34, 62, col, pop(t, 0.3 + 0.2 * i))
            big(c, ("MORE TIME", "LESS TIME")[i], 1630, y + 44, 70, CREAM, pop(N, self.when("c3:time") + 0.2 * i) if done or i == 0 else 0)
        k = self.p("c3:clock-0.1")
        if k:
            stamp(c, "JUST A GOOD CLOCK", 820, 800, 110, YEL, min(1, k), -3)

    def parts(self, c, u, t):
        """c4, c5, c6 and the quiet turn after them, all in one 3D picture."""
        N = self.now
        end = ease(N, self.E["c6"] + 0.2, 1.0)
        yaw = 0.32 + 0.35 * self.q("c5:dot-0.4", 1.5) + 0.62 * ease(N, self.E["c6"], 5.2) - 0.3 * self.q("c6-0.2", 1.2)
        s = self.rig(c, yaw, 0.12 + 0.12 * end, 440)
        s.disc(c)
        far = self.q("c5:move-0.2", 0.8)
        s.tracks(c, self.q("c5:dot-0.3", 1.0))
        along = 0.3 * math.sin((N - self.E["c6"]) * 0.9) if N > self.E["c6"] else 0
        s.sights(c, max(0.001, far), along)
        gap = self.p("c4:two-0.3") * (1 - self.q("c5-0.1", 0.3))
        if gap > 0:
            for a, b, col, w in ((0.1, 0.95, MINT, "1"), (1.05, 3.5, YEL, "2½")):
                n = 2.45 if a > 1 else 1
                for i in range(math.ceil(n)):
                    x0, x1 = a + i * (b - a) / n, min(b, a + (i + 0.94) * (b - a) / n)
                    s.line(c, (x0, 0, -0.30), (x1, 0, -0.30), INK, 30, gap)
                    s.line(c, (x0, 0, -0.30), (x1, 0, -0.30), col, 18, gap)
                mx, my, _ = s.to(((a + b) / 2, 0, -0.30))
                label(c, w, mx, my + 90, 120, col, gap)
        k = self.p("c5:thousand") * (1 - self.q("c6-0.1", 0.2))
        if k > 0.01:
            x, y, _ = s.to((0, 0, -0.42))
            big(c, "1,000 km", x + 40, y, 84, CREAM, k)
        k = self.p("c5:thousand#2") * (1 - end)
        if k > 0.01:
            a, b = s.to(s.land(1)), s.to(s.land(-1))
            zz = [s.to((3.5, 0.66, s.land(q)[2])) for q in (1, -1)]
            c.drawLine(zz[0][0], zz[0][1], zz[1][0], zz[1][1], pen(INK, 26))
            c.drawLine(zz[0][0], zz[0][1], zz[1][0], zz[1][1], pen(CREAM, 14))
            big(c, "2,500 km", (a[0] + b[0]) / 2 - 330, 130, 84, CREAM, k * (1 - self.q("c6-0.1", 0.2)))
        r = self.q("c6:ruler-0.3", 0.6) * (1 - end)
        if r > 0:                                                 # the known gap, laid end to end across the Sun
            step = s.land(-1)[2] - s.land(1)[2]
            n = 2 * s.SUNR / step
            for i in range(math.ceil(n)):
                z0, z1 = -s.SUNR + i * step, min(s.SUNR, -s.SUNR + (i + 0.95) * step)
                if r * n > i:
                    s.line(c, (3.5, 0, z0), (3.5, 0, z1), INK, 34)
                    s.line(c, (3.5, 0, z0), (3.5, 0, z1), CREAM if i % 2 else RED, 22)
        for w, at, yy in (("HOW BIG IT IS", "c6:big", 640), ("+ HOW BIG IT LOOKS", "c6:looks", 730), ("= HOW FAR AWAY", "c6:far", 820)):
            big(c, w, 640, yy, 76, YEL if w[0] == "=" else CREAM, self.p(at) * (1 - end))
        text(c, "not to scale", 1640, 880, 40, CREAM, 0.6)

    def halley(self, c, u, t):
        N = self.now
        D.study(c, 3)
        for i in range(10):                                        # a comet at the window
            c.drawCircle(1010 - 12 * i, 230 + 5 * i, 15 - i, fill(0xBFE6FF, 1 - i / 10))
        D.table(c, 1340, 820, 560, 130)
        sad = N > self.when("c7:fortyfive")
        guy(c, 620, 950, 1.5, "halley", 20, lerp(30, 100, self.q("c7:next", 0.5)), 0.5, "sad" if sad else "ok", N, talk="ok" and not sad and N > self.when("c7:published"), down=0.6 * sad)
        n = 1716 + round(45 * self.q("c7:next", self.when("c7:years") - self.when("c7:next")))
        X.calendar(c, 1340, 480, 1.6, "YEAR", str(n), (t * 7) % 1 if 1716 < n < 1761 else 0)
        tag(c, "EDMOND HALLEY", 620, 110, self.p("c7:halley"), 66, YEL)
        big(c, "AGE: %d" % (60 + n - 1716), 620, 240, 84, CREAM if n < 1740 else RED, self.p("c7:sixty"))

    def future(self, c, u, t):
        N = self.now
        D.study(c, 3)
        guy(c, 480, 950, 1.5, "halley", 20, lerp(70, 100, self.q("c8:do", 0.4)), 0.7, "sad" if N < self.when("c8:begged") else "ok", N, talk=N > self.when("c8:begged"))
        go = self.q("c8:future+0.4", 1.3)
        x, y = lerp(1040, 2100, go), 500 - 260 * math.sin(PI * go * 0.6)
        c.save()
        c.translate(x, y)
        c.rotate(-6 + 20 * go)
        k = pop(N, self.when("c8:begged") - 0.4, 0.4)
        c.scale(k, k)
        for i in range(4):
            c.drawLine(-360 - 70 * i, -60 + 40 * i, -300, -60 + 40 * i, pen(CREAM, 8, go * (1 - go) * 3))
        box(c, -300, -170, 600, 340, PAPER, 16)
        c.drawLine(-296, -166, 0, 40, pen(0xB9AD8E, 7))
        c.drawLine(296, -166, 0, 40, pen(0xB9AD8E, 7))
        box(c, -250, 40, 500, 100, PAPER, 8)
        text(c, "TO THE FUTURE", 0, 90, 56, 0xA3213F, 1, "cap")
        c.drawCircle(0, -10, 44, fill(RED))
        c.drawCircle(0, -10, 44, pen(INK, 6))
        c.restore()

    YEARS = [(1631, 0), (1639, 0), (1761, 1), (1769, 1), (1874, 0), (1882, 0), (2004, 0), (2012, 0), (2117, 2), (2125, 0)]

    def timeline(self, c, lo, hi, show, hot=(), y=480):
        sx = lambda q: 120 + 1680 * (q - lo) / (hi - lo)
        c.drawLine(-200, y, 2120, y, pen(CREAM, 9))
        for q in range(int(lo // 50 * 50), int(hi) + 60, 50):
            c.drawLine(sx(q), y - 16, sx(q), y + 16, pen(CREAM, 6))
            text(c, str(q), sx(q), y + 56, 38, CREAM, 0.7, "cap")
        for i, (q, _) in enumerate(self.YEARS):
            k = show(q)
            if k > 0:
                on = q in hot
                glow(c, sx(q), y, 90 * k, YEL, 0.7 * on)
                c.drawCircle(sx(q), y, 26 * k, fill(INK))
                c.drawCircle(sx(q), y, 19 * k, fill(YEL if on else RED))
        return sx

    def pairs(self, c, u, t):
        N = self.now
        full(c, 0x14163A)
        near = self.q("c9:next-0.3", 1.0)
        lo, hi = lerp(1600, 1735, near), lerp(1900, 1795, near)
        a = self.when("c9:pairs")
        sx = self.timeline(c, lo, hi, lambda q: pop(N, a - 0.3 + 0.12 * [y for y, _ in self.YEARS].index(q), 0.3), (1761, 1769) if near > 0.5 else ())
        k = self.p("c9:eight")
        if near < 0.5 and k > 0.01:
            for p, q in ((1631, 1639), (1761, 1769), (1874, 1882)):
                big(c, "8 YEARS", (sx(p) + sx(q)) / 2, 360, 54, YEL, k)
        k = self.p("c9:nothing") * (1 - near)
        if k > 0.01:
            for p, q in ((1639, 1761), (1769, 1874)):
                arrow(c, (sx(p) + sx(q)) / 2, 660, sx(p) + 30, 660, LILAC, 8, k)
                arrow(c, (sx(p) + sx(q)) / 2, 660, sx(q) - 30, 660, LILAC, 8, k)
                big(c, "NOTHING", (sx(p) + sx(q)) / 2, 740, 70, LILAC, k)
        for q, at in ((1761, "c9:sixtyone"), (1769, "c9:sixtynine")):
            big(c, str(q), sx(q) + (90 if q == 1769 else -90), 330, 120, YEL, self.p(at + "-0.4"))

    def tickets(self, c, u, t):
        N = self.now
        full(c, 0x1F2A6B)
        rays(c, MID, 500, 1500, N, YEL, 0.12)
        lg(c, MID, 960, 1.6, 112, 112, 0, "ok" if u < 0.7 else "smug", N)
        for k, y_ in ((-1, "1761"), (1, "1769")):
            fall = pop(t, 0.15 + 0.3 * (k > 0), 0.5)
            hx, hy = hand(MID, 960, 1.6, k, 112)
            X.ticket(c, hx + k * 150, lerp(-200, hy - 60, fall), 1.15, y_, 8 * k + 3 * math.sin(N * 3 + k))
        big(c, "TWO CHANCES", MID, 130, 150, YEL, self.p("c10:two"))

    # ================================================== d. what could go wrong?
    def globe_people(self, c, x, y, r, lon, lat, k, n=62, seed=2, tele=True):
        rng = np.random.default_rng(seed)
        north = rng.random(n) < 0.75
        pts = [(rng.uniform(-10, 60) if q and rng.random() < 0.6 else rng.uniform(-180, 180), rng.uniform(30, 68) if q else rng.uniform(-35, 25)) for q in north]
        for i, (px, py, on) in enumerate(earth.place(x, y, r, lon, lat, pts)):
            z = min(1, max(0, k * n - i))
            if on and z > 0:
                dx, dy = px - x, py - y
                q = math.atan2(dy, dx)
                e = 26 * pop(z, 0, 1)
                if tele:
                    c.drawLine(px, py, px + e * math.cos(q), py + e * math.sin(q), pen(INK, 17))
                    c.drawLine(px, py, px + e * math.cos(q), py + e * math.sin(q), pen(GOLD, 9))
                else:
                    glow(c, px, py, 40, YEL, 0.8 * z)
                    c.drawCircle(px, py, 8 * z, fill(0xFFF1C4))

    def everyone(self, c, u, t):
        N = self.now
        full(c, 0x0C1233)
        X.stars(c, 140, 4, 0.6, 1100, N)
        lon = 20 + 18 * t
        earth.globe(c, 700, 480, 390, lon, 22)
        self.globe_people(c, 700, 480, 390, lon, 22, self.q("d1:more-0.3", 1.6))
        big(c, "1761", 1450, 260, 200, YEL, self.p("d1:seventeen"))
        n = round(120 * self.q("d1:more-0.2", 1.6))
        big(c, "%d+" % n, 1450, 500, 220, CREAM, self.p("d1:more"))
        big(c, "OBSERVERS", 1450, 670, 100, CREAM, self.p("d1:observers"))

    def sent(self, c, u, t):
        go = self.q("d2:pondicherry-0.4", 1.0)
        frame(c, 1 + 0.25 * go, (38, 22))
        X.atlas(c)
        X.pin(c, X.FRANCE, "FRANCE", self.p("d2:france"), 80, -46)
        a, b = X.at(X.FRANCE), X.at(X.PONDI)
        if go > 0:
            x1, y1 = lerp(a[0], b[0], go), lerp(a[1], b[1], go)
            arrow(c, *a, x1, y1, YEL, 12)
        X.pin(c, X.PONDI, "PONDICHERRY", self.p("d2:pondicherry"), 130, 50, YEL, 56)

    def stats(self, c, u, t):
        N = self.now
        full(c, 0x1A2558)
        rays(c, 520, 560, 1500, N * 0.6, MINT, 0.10)
        c.drawOval(rect(280, 890, 480, 70), fill(INK, 0.5))
        lg(c, 520, 930, 1.75, 16, lerp(16, 150, self.q("d2:good", 0.3) * (1 - self.q("d2:already", 0.3))), 0.3 * math.sin(N), "smug" if N > self.when("d2:good") else "ok", N)
        box(c, 930, 120, 860, 720, NIGHT, 28)
        text(c, "LE GENTIL", 1360, 200, 100, YEL, 1, "cap")
        text(c, "AGE 34", 1360, 292, 62, CREAM, 1, "cap")
        for i, (n, v, at, col) in enumerate((("SKILL", 0.9, "d2:good", MINT), ("PATIENCE", 1.0, "d2:good+0.35", LILAC), ("LUCK", 0.0, "d2:good+0.8", RED))):
            y, k = 400 + 110 * i, ease(N, self.when(at), 0.5)
            text(c, n, 990, y, 58, CREAM, 1, "cap", 0)
            box(c, 1340, y - 30, 390, 60, INK, 12)
            if v * k > 0.02:
                box(c, 1340, y - 30, 390 * v * k, 60, col, 12)
        if N > self.when("d2:already"):
            text(c, "LOADING" + "." * (int(t * 3) % 4), 1535, 620, 40, RED, 1, "cap")
        g = self.p("d2:galaxy")
        if g:                                                      # Andromeda and its little companion
            c.save()
            c.translate(1360, 750)
            c.scale(g, g)
            c.save()
            c.rotate(-18)
            for i in range(6):
                c.drawOval(rect(-250 + 38 * i, -44 + 6 * i, 500 - 76 * i, 88 - 12 * i), fill(mix(LILAC, CREAM, i / 5), 0.22))
            c.restore()
            glow(c, 70, 60, 46, YEL, 0.9)
            c.drawCircle(70, 60, 15, fill(CREAM))
            arrow(c, 210, 70, 100, 62, YEL, 9)
            text(c, "HIS!", 262, 70, 50, YEL, 1, "cap")
            c.restore()

    def bye(self, c, u, t):
        N = self.now
        X.sky(c, "day")
        x = lerp(450, 900, ease(t, 0, 7))
        X.frigate(c, x, 720 + 8 * math.sin(N * 1.6), 1.45, 1.5 * math.sin(N * 1.6), crew=lambda q: lg(q, -200, -40, 0.32, 14, 140 + 25 * math.sin(N * 9), -0.5, "ok", N))
        X.waves(c, N, 740)
        tag(c, "MARCH 1760", 340, 110, self.p("d3:march"), 66)
        big(c, "14 MONTHS EARLY", 1540, 110, 66, YEL, self.p("d3:fourteen"))
        X.cloud(c, 1620, 360, 0.62 * pop(N, self.when("d3:what"), 0.4) + 1e-3, N, "happy", wave=1)

    def surrounded(self, c, u, t):
        N = self.now
        z = self.q("d4:surrounded-1.2", 0.8)
        frame(c, lerp(1, 1.5, z), (lerp(45, 68, z), lerp(5, -2, z)))
        X.atlas(c)
        go = ease(N, self.S["d4"] + 0.4, self.when("d4:mauritius") - self.S["d4"])
        x, y, _ = X.route(c, X.R1, go)
        X.pin(c, X.MAUR, "MAURITIUS", self.p("d4:mauritius"), 150, 14)
        X.pin(c, X.PONDI, "PONDICHERRY", 1, 0, -92 if z else -50)
        px, py = X.at(X.PONDI)
        for i in range(8):
            k = pop(N, self.when("d4:british") + 0.08 * i, 0.3)
            if k > 0:
                q = i * PI / 4 + 0.2 * math.sin(N)
                X.frigate(c, px + 62 * math.cos(q), py + 12 + 50 * math.sin(q), 0.085 * k, flag="uk")
        X.frigate(c, x, y + 8, 0.16, 5 * math.sin(N * 4))
        k = self.p("d4:war") * (1 - self.q("d4:when", 0.3))
        if k > 0.01:
            stamp(c, "WAR!", *X.at((40, 20)), 220, RED, min(1, k), -8)

    def waiting(self, c, u, t):
        N = self.now
        run = N > self.when("d5:finally")
        X.beach(c, "day", 1)
        for i in range(3):                                         # suns go over: time passes
            q = (t * 0.9 + i / 3) % 1
            if not run:
                X.sun(c, -100 + 2100 * q, 420 - 330 * math.sin(PI * q), 60, N)
        X.trunk(c, 700, 930, 1.5)
        if not run:
            lg(c, 700, 830, 1.2, 60, 20, 0.6 * math.sin(N * 0.8), "sad" if t > 1.2 else "ok", N)
            m = 1 + int(8 * self.q("d5:waited-0.2", 1.6) * 0.999)
            big(c, "MONTH %d" % m, 700, 190, 130, YEL, pop(t, 0.1))
        else:
            q = N - self.when("d5:finally")
            X.frigate(c, 1360, 660, 0.95, 2 * math.sin(N * 2))
            for i in range(3):
                x = -60 + i * 700
                c.drawLine(x, 676, x + 480, 676, pen(0x8FE0E6, 7))
            lg(c, lerp(760, 1240, ease(q, 0.2, 2.2)), 930 - 40 * ease(q, 0.6, 2), 1.2 - 0.25 * ease(q, 0.6, 2), 120, 150, 0.8, "ok", N, walk=q * 13)
            big(c, "LESS THAN 3 MONTHS LEFT", MID, 130, 100, RED, self.p("d5:less"))

    def wrong_way(self, c, u, t):
        N = self.now
        frame(c, 1.6, (62, 5))
        X.atlas(c)
        X.pin(c, X.MAUR, "MAURITIUS", 1, 90, 8, size=30)
        X.pin(c, X.PONDI, "PONDICHERRY", 1, 40, -34, YEL, 30)
        x, y, _ = X.route(c, X.R2, 0.80 * ease(N, self.S["d6"], self.E["d6"] - self.S["d6"]))
        X.camel(c, *X.at((52, 21.5)), 0.30, N)
        X.frigate(c, x, y + 10, 0.13, 14 * math.sin(N * 5))
        for i in range(9):
            q = (t * 0.7 + i * 0.29) % 1
            a, b = X.at((58 + 3 * i, 2 + 14 * q + (i % 3) * 3))
            c.drawLine(a, b, a - 14, b - 26, pen(CREAM, 5, 0.8 * math.sin(PI * q)))
        k = self.p("d6:arabia-0.1")
        bubble(c, X.at((52, 21.5))[0] - 8, X.at((60, 34))[1] - 18, 100, 40, "?", k * 0.55, 60, 1)

    def news(self, c, u, t):
        N = self.now
        X.sky(c, "day")
        c.drawPath(path([(1250, 720), (1500, 560), (1750, 610), (2200, 540), (2200, 720)]), fill(0x5DA868))
        X.frigate(c, 520, 730 + 8 * math.sin(N * 1.6), 1.6, 1.5 * math.sin(N * 1.6), crew=lambda q: lg(q, 120, -30, 0.34, 14, 14, 0.8, "ok" if N < self.when("d7:taken") else "shock", N))
        X.waves(c, N, 750)
        bx, by = 1400, 850 + 8 * math.sin(N * 2)
        shrug = self.q("d7:taken", 0.3)
        guy(c, bx, by + 30, 0.9, "pilot2", lerp(150, 70, shrug), lerp(150, 70, shrug), -0.6, "ok" if not shrug else "sad", N, talk=N > self.when("d7:news"))
        p = path([(bx - 190, by - 60), (bx + 190, by - 60), (bx + 130, by + 40), (bx - 130, by + 40)])
        c.drawPath(p, fill(0x8A5430))
        c.drawPath(p, pen(INK, 8))
        bubble(c, 1380, 280, 560, 170, "IT'S GONE!", self.p("d7:british-0.1"), 84, -1)
        tag(c, "INDIA! 2 WEEKS TO GO", 470, 90, pop(t, 0.2) * (1 - self.q("d7:british-0.2", 0.2)), 60)

    def slide(self, c, u, t):
        N = self.now
        X.sky(c, "day")
        c.drawRect(rect(-300, 760, 2600, 700), fill(0x1F7FB0))
        ang = 13 * ease(t, 0.4, 1.0)
        c.save()
        c.translate(MID, 850)
        c.rotate(ang)
        c.translate(-MID, -850)
        X.waves(c, N, 640)
        X.deck(c, N)
        guy(c, 330, 900, 1.35, "captain", 90, 90, -0.6, "ok", N)
        c.save()
        c.translate(190, 700)
        c.rotate(-200 * ease(t, 0.2, 1.6))
        for i in range(8):
            q = i * PI / 4
            c.drawLine(0, 0, 150 * math.cos(q), 150 * math.sin(q), pen(INK, 22))
            c.drawLine(0, 0, 150 * math.cos(q), 150 * math.sin(q), pen(0x8A5A34, 12))
        c.drawCircle(0, 0, 112, pen(INK, 32))
        c.drawCircle(0, 0, 112, pen(0x8A5A34, 20))
        c.restore()
        X.trunk(c, 1000 + 640 * ease(t, 0.7, 2.6), 910, 1.0)
        lg(c, 800 + 640 * ease(t, 0.8, 2.6), 900, 1.35, 30, 30, -0.5, "sad", N)
        c.restore()

    # ================================================== e. the best view in the world
    def calm_sea(self, c, u, t):
        N = self.now
        X.sky(c, "day")
        k = self.q("e1:sky-0.2", 0.4)
        X.sun(c, 1560, 230, 130 + 30 * k, N, face=1, beams=k)
        X.frigate(c, 760, 700 + 10 * math.sin(N * 1.4), 1.25, 2.5 * math.sin(N * 1.4))
        X.waves(c, N, 720)
        tag(c, "6 JUNE 1761", 380, 110, self.p("e1:sixth") * (1 - self.q("e1:perfectly-0.2", 0.2)), 72)
        big(c, "NOT A CLOUD", 470, 120, 110, YEL, self.p("e1:perfectly"))

    def sees_it(self, c, u, t):
        N = self.now
        if N < self.when("e2:he") - 0.1:
            look_in(c, N, 0.6, lerp(0.35, 0.55, u), wob=34)
        else:
            X.sky(c, "day")
            c.save()
            rock(c, N, 2.5)
            X.waves(c, N, 620)
            X.deck(c, N)
            X.scope(c, 1060, 900, 1.9, -30)
            lg(c, 700, 900, 1.5, 120, 60, 0.7, "shock", N)
            c.restore()

    def when_where(self, c, u, t):
        N = self.now
        full(c, 0x1F2A6B)
        lg(c, MID, 960, 1.5, 100, 100, 0.8 * math.sin(N * 2), "sad" if N > self.when("e3:where") else "ok", N)
        for x, s, at in ((430, "WHEN", "e3:when"), (1490, "WHERE", "e3:where")):
            k = self.p(at + "-0.1")
            if k > 0.01:
                c.save()
                c.translate(x, 430)
                c.scale(k, k)
                box(c, -250, -190, 500, 380, PAPER, 18)
                text(c, s, 0, -110, 110, INK, 1, "cap")
                box(c, -190, -20, 380, 150, 0xFFFFFF, 10)
                if int(N * 2.4) % 2:
                    c.drawLine(-160, 10, -160, 100, pen(INK, 7))
                c.restore()

    def sick_clock(self, c, u, t):
        N = self.now
        X.sky(c, "day")
        rock(c, N * 1.4, 7)
        X.waves(c, N, 620)
        X.deck(c, N)
        sick = self.q("e4:rolling-0.2", 0.5)
        lean = 28 * self.q("e4:no-0.2", 0.4)
        c.save()
        c.translate(1050 + 200 * sick, 900)
        c.rotate(lerp(12 * math.sin(N * 3), lean, ease(lean, 0, 28)))
        X.pendulum_clock(c, 0, 0, 1.35, N, 24, sick)
        c.restore()
        if lean > 20:
            for i in range(14):
                q = ((N * 1.5) + i / 14) % 1
                c.drawCircle(1590 + 150 * q + 8 * math.sin(i * 3), 480 + 520 * q * q, 13, fill(0x9ACB6B if i % 3 else YEL))
        lg(c, 620, 900, 1.4, 20, 60 + 20 * math.sin(N * 3), 0.7, "ok" if not lean else "shock", N)

    def worthless(self, c, u, t):
        N = self.now
        X.sky(c, "day")
        c.save()
        rock(c, N, 2)
        X.waves(c, N, 640)
        X.deck(c, N)
        c.restore()
        c.save()
        c.translate(MID, 440)
        c.rotate(-2)
        box(c, -480, -330, 960, 640, PAPER, 16)
        text(c, "WHEN?", -420, -190, 100, INK, 1, "cap", 0)
        text(c, "WHERE?", -420, 30, 100, INK, 1, "cap", 0)
        for s, y, at in (("morning-ish", -190, "e5:wrote"), ("sea", 30, "e5:anyway")):
            n = int(max(0, N - self.when(at)) * 14)
            text(c, s[:n], 20 if y < 0 else 60, y, 68, 0x2F6FC0, 1, "txt", 0)
        c.restore()
        k = self.p("e5:worthless-0.1", 0.25)
        if k:
            stamp(c, "NOPE", MID, 500, 330, RED, min(1, k), -12)

    def alone(self, c, u, t):
        N = self.now
        X.sky(c, "dusk")
        X.transit(c, 1300, 330, 150, 0.7 + 0.32 * u, 0.6, 1 / 14, False, N)
        c.save()
        rock(c, N * 0.7, 2)
        X.waves(c, N, 640, "dusk")
        X.deck(c, N, tone="dusk")
        X.scope(c, 900, 900, 1.7, lerp(-30, 40, ease(u, 0.45, 0.3)))
        lg(c, 580, 900, 1.45, 10, 40, 0.6, "ok" if u < 0.35 else "sad", N, down=ease(u, 0.5, 0.2))
        c.restore()

    def go_home(self, c, u, t):
        N = self.now
        X.beach(c, "day", 0)
        k = self.p("e7:eight-0.1")
        X.signpost(c, 1080, 940, 1.35, "HOME", "8 YEARS" if k > 0 else None)
        side = N > self.when("e7")
        lg(c, 330 if not side else 400, 950, 1.35, 14, 20, 0.7, "ok", N, down=0)
        if N > self.when("e7:years"):
            big(c, "THAT'S FINE.", 440, 170, 110, CREAM, self.p("e7:years+0.1"))
        big(c, "ONLY!", 1500, 200, 110, YEL, self.p("e7:only"))

    def stays(self, c, u, t):
        N = self.now
        X.beach(c, "day", 1)
        X.trunk(c, 900, 940, 1.6)
        sit = ease(t, 0.3, 0.3)
        lg(c, 900, lerp(780, 830, sit), 1.3, 20, 20, 0, "smug" if t > 1 else "ok", N)
        X.crab(c, 1300, 960, 0.9, N)

    # ================================================== f. eight years to kill
    def coast(self, c, u, t):
        N = self.now
        frame(c, 4.0, (46, -18))
        X.atlas(c)
        pts = [(49.3, -12), (50.2, -15.5), (49.6, -17), (48.6, -20), (47.4, -24.8)]
        k = self.q("f1:mapped-0.1", 1.3)
        xs = np.interp(np.linspace(0, k, 40), np.linspace(0, 1, 5), [X.at(p)[0] for p in pts])
        ys = np.interp(np.linspace(0, k, 40), np.linspace(0, 1, 5), [X.at(p)[1] for p in pts])
        c.drawPath(path(list(zip(xs, ys)), False), pen(RED, 4))
        x, y = xs[-1], ys[-1]
        D.feather(c, x, y, 0.13, 30)
        text(c, "MADAGASCAR", X.at((46.4, -19))[0], X.at((46.4, -19))[1], 13, 0x5A3A2A, 1, "cap")
        big(c, "WHAT DO YOU DO", *X.at((42, -13.5)), 15, YEL, pop(t, 0.1) * (1 - self.q("f1:mapped-0.2", 0.2)))
        big(c, "FOR 8 YEARS?", *X.at((42, -15.5)), 15, YEL, pop(t, 0.3) * (1 - self.q("f1:mapped-0.2", 0.2)))

    def winds(self, c, u, t):
        N = self.now
        X.beach(c, "day", 2)
        tide = 60 * math.sin(t * 2)
        c.drawRect(rect(-300, 740 + tide, 2600, 40), fill(0x8FE0E6, 0.7))
        lg(c, 1000, 960, 1.4, 20, 150, 0.5, "ok", N, lean=-8)
        hx, hy = hand(1000, 960, 1.4, 1, 150)
        for i in range(12):                                        # a ribbon in the wind
            c.drawLine(hx + 24 * i, hy - 40 + 16 * math.sin(i * 0.7 - N * 10), hx + 24 * (i + 1), hy - 40 + 16 * math.sin((i + 1) * 0.7 - N * 10), pen(RED, 16))
        for i in range(7):
            q = (t * 0.8 + i * 0.23) % 1
            c.drawLine(-200 + 2300 * q, 120 + 70 * i, 40 + 2300 * q, 120 + 70 * i, pen(CREAM, 7, 0.7))
        big(c, "WIND: YES", 1520, 300, 78, CREAM, self.p("f1:winds-0.1"))
        big(c, "TIDE: ALSO YES", 1520, 410, 78, CREAM, self.p("f1:tides-0.1"))

    def shells(self, c, u, t):
        N = self.now
        X.beach(c, "day", 2)
        n = int(6 + 70 * ease(t, 0, 2.6))
        lg(c, 900, 960, 1.4, 150, 150, 0.4 * math.sin(N * 5), "ok" if n < 60 else "shock", N)
        X.heap(c, 900, 970, n, 1.65)
        X.heap(c, 1560, 960, n // 2, 1.3)

    def beef(self, c, u, t):
        N = self.now
        D.study(c, 2)
        ill = self.q("f2:reaction-0.4", 0.4)
        D.table(c, 980, 880, 520, 90)
        if ill < 1:
            X.steak(c, 980, 780, 0.85, N)
        else:
            guy(c, 1480, 950, 1.5, "doctor", 100, 20, -0.8, "ok", N, talk=N > self.when("f2:drained"))
            hx, hy = hand(1480, 950, 1.5, -1, 100)
            p = path([(hx - 150, hy - 20), (hx + 90, hy - 20), (hx + 55, hy + 170), (hx - 115, hy + 170)])
            c.drawPath(p, fill(STONE))
            c.drawPath(p, pen(INK, 9))
        lg(c, 480, 950, 1.5, 14, lerp(80, 50, ill), 0.7, "shock" if ill else "ok", N, green=ill, lean=8 * ill * math.sin(N * 7) * 0.4)
        big(c, "MMM!", 520, 160, 120, YEL, self.p("f2:beef") * (1 - ill))
        big(c, "NOT MMM", 520, 160, 120, RED, ill * self.p("f2:reaction"))

    def double(self, c, u, t):
        N = self.now
        D.study(c, 2)
        two = self.q("f3:two-0.5", 0.6) * 1.0
        off = 210 * two * (1 + 0.06 * math.sin(N * 3))
        for k in ((0,) if two < 0.02 else (-1, 1)):
            if k == 1:
                c.saveLayerAlpha(None, 165)
            guy(c, 1100 + k * off * 1.5, 950, 1.5, "doctor", 90, 20, -0.5, "ok", N)
            hx, hy = hand(1100 + k * off * 1.5, 950, 1.5, -1, 90)
            p = path([(hx - 110, hy - 10), (hx + 60, hy - 10), (hx + 35, hy + 130), (hx - 85, hy + 130)])
            c.drawPath(p, fill(STONE))
            c.drawPath(p, pen(INK, 9))
            X.sun(c, 960 + k * off * 0.7, 280, 90, N)
            if k == 1:
                c.restore()
        lg(c, 330, 950, 1.5, 20, 40, 0.6, "squint", N, green=0.4 * (1 - u))
        k = self.p("f3:except")
        big(c, "TWO DOCTORS   TWO SUNS", MID + 100, 90, 78, CREAM, self.p("f3:everything") * (1 - self.q("f3:except-0.1", 0.2)))
        big(c, "ZERO TRANSITS", MID + 60, 90, 120, RED, k)

    def chair(self, c, x, y, s, back=0x2F9E8F):
        c.save()
        c.translate(x, y)
        c.scale(s, s)
        for a, b in (((-120, 0), (90, -150)), ((120, 0), (-60, -130))):
            c.drawLine(*a, *b, pen(INK, 26))
            c.drawLine(*a, *b, pen(0xD9A860, 15))
        p = path([(-150, -330), (-90, -350), (-40, -140), (110, -120), (105, -80), (-80, -90)])
        c.drawPath(p, fill(back))
        c.drawPath(p, pen(INK, 9))
        c.restore()

    def best_spot(self, c, u, t):
        N = self.now
        X.beach(c, "day", 1)
        X.sun(c, 420, 190, 100, N, face=1, beams=0.6)
        self.chair(c, 700, 940, 1.3)
        lg(c, 720, 905, 1.25, 30, 130, 0.5, "smug", N)
        k = self.p("f4:early-0.4")
        X.calendar(c, 1290, 560, 1.15 * pop(t, 0.6), "AUGUST", "1766")
        tag(c, "MANILA", MID, 100, self.p("f4:manila"), 90)
        big(c, "3 YEARS EARLY!", 1330, 260, 110, YEL, k)

    def governor(self, c, u, t):
        N = self.now
        D.palace(c)
        lg(c, 520, 950, 1.4, 14, 60, 0.7, "ok" if N < self.when("f5:fake") else "shock", N)
        no = N > self.when("f5:decided")
        guy(c, 1330, 940, 1.6, "don", 96, 20, 0.9 * math.sin(N * 7) if no else -0.4, "angry" if N > self.when("f5:didn't") else "ok", N)
        hx, hy = hand(1330, 940, 1.6, -1, 96)
        c.save()
        c.translate(hx - 40, hy - 60)
        c.rotate(180 + 4 * math.sin(N * 3))                         # upside down
        box(c, -130, -170, 260, 330, PAPER, 8)
        text(c, "VERY", 0, -110, 52, INK, 1, "cap")
        text(c, "REAL", 0, -50, 52, INK, 1, "cap")
        for i in range(3):
            c.drawLine(-90, 10 + 40 * i, 90, 10 + 40 * i, pen(0xB9AD8E, 9))
        c.restore()
        k = self.p("f5:fake-0.1", 0.25)
        if k:
            stamp(c, "FAKE!", 960, 230, 230, RED, min(1, k), -8)

    def from_paris(self, c, u, t):
        N = self.now
        X.beach(c, "day", 1)
        X.sun(c, 420, 170, 90, N, face=1)
        read = self.q("f6:academy-0.5", 0.5)
        lg(c, 480, 950, 1.45, 14, 80, 0.7 if N < self.E["f6"] - 0.8 else -0.6, "ok" if N < self.when("f6:prefer") else "sad", N, down=0.7)
        if read < 1:
            k = pop(t, 0.2, 0.4)
            x, y = lerp(2100, 1050, ease(t, 0, 0.8)), 480 - 160 * math.sin(PI * ease(t, 0, 0.8))
            D.letter(c, x, y, 2.4 * k * (1 - read) + 0.001, -8 + 6 * math.sin(N * 3))
        if read > 0:
            c.save()
            c.translate(1220, 450)
            c.scale(read, read)
            c.rotate(-2)
            box(c, -400, -310, 800, 620, PAPER, 14)
            for i, (s, at) in enumerate((("NICE BEACH.", "f6:academy"), ("GO TO", "f6:prefer"), ("PONDICHERRY.", "f6:pondicherry"))):
                text(c, s, 0, -200 + 120 * i, 92 if i < 2 else 86, INK if i < 2 else 0xA3213F, self.q(at, 0.2), "cap")
            text(c, "THE ACADEMY, PARIS", 0, 230, 46, 0x6B6478, 1, "cap")
            c.restore()

    def remember(self, c, u, t):
        N = self.now
        X.beach(c, "day", 1)
        X.sun(c, 1100, 160, 90, N, face=1)
        X.frigate(c, lerp(900, 250, u), 690, lerp(0.95, 0.6, u), 2 * math.sin(N * 2), face=-1)
        c.drawLine(-200, 706, 1500, 706, pen(0x8FE0E6, 9))
        self.chair(c, 1250, 950, 1.1)
        big(c, "REMEMBER ME", MID, 420, 190, YEL, self.p("f7:remember"), -3 + 2 * math.sin(N * 2))
        k = self.p("f7:remember+0.5")
        big(c, "(MANILA)", MID, 560, 80, CREAM, k)

    def argument(self, c, u, t):
        N = self.now
        X.sky(c, "dusk")
        c.save()
        rock(c, N, 1.5)
        X.waves(c, N, 640, "dusk")
        X.deck(c, N)
        off = self.when("f8:stormed")
        for i, (who, dx) in enumerate((("captain", 420), ("pilot", 960), ("pilot2", 1500))):
            shut = N > off + 0.42 * i + 0.35
            X.shut_door(c, dx, 850, 1.0)
            if N < off:
                guy(c, 560 + 400 * i, 960, 1.35, who, 60 + 70 * abs(math.sin(N * 6 + i)), 60 + 70 * abs(math.sin(N * 5 + 2 * i)), (0.9, 0.9 * math.sin(N * 6), -0.9)[i], "angry", N + 0.13 * i, talk=True)
            elif not shut:
                q = (N - off) / (0.42 * i + 0.35)
                guy(c, lerp(560 + 400 * i, dx, q), lerp(960, 860, q), lerp(1.35, 1.1, q), who, 20, 20, 0, "angry", N, walk=N * 14)
            else:
                big(c, "SLAM!", dx, 230 + 40 * (i % 2), 130, RED, pop(N, off + 0.42 * i + 0.35, 0.2), -8 + 8 * i)
        c.restore()
        if N < off:
            for i in range(3):
                bubble(c, 560 + 400 * i, 210, 260, 130, ("LEFT!", "RIGHT!", "NO!")[i], pop(N, self.when("f8:big") + 0.2 * i, 0.25), 74, (1, 1, -1)[i])

    def wheel(self, c, u, t):
        N = self.now
        X.sky(c, "dusk")
        rock(c, N * 1.5, 3)
        X.waves(c, N * 1.3, 640, "dusk", 26)
        for x in (100, 1640):
            p = path([(x - 120, 900), (x - 40, 470), (x + 60, 400), (x + 200, 900)])
            c.drawPath(p, fill(0x4A4258))
            c.drawPath(p, pen(INK, 8))
        X.deck(c, N)
        guy(c, MID, 920, 1.6, "sailor", 74 + 8 * math.sin(N * 5), 74 - 8 * math.sin(N * 5), 0.8 * math.sin(N * 4), "shock", N)
        c.save()
        c.translate(MID, 690)
        c.rotate(30 * math.sin(N * 3))
        for i in range(8):
            q = i * PI / 4
            c.drawLine(0, 0, 185 * math.cos(q), 185 * math.sin(q), pen(INK, 24))
            c.drawLine(0, 0, 185 * math.cos(q), 185 * math.sin(q), pen(0x8A5A34, 13))
        c.drawCircle(0, 0, 135, pen(INK, 36))
        c.drawCircle(0, 0, 135, pen(0xA5683C, 23))
        c.restore()
        big(c, "HELP", MID, 120, 130, CREAM, pop(t, 1.1))

    # ================================================== g. everything is ready
    def tangle(self, c, u, t):
        N = self.now
        z = self.q("g1:walked-0.4", 0.8)
        frame(c, 1 + 0.12 * z, (57, 3))
        X.atlas(c)
        v = ease(N, self.S["g1"], self.when("g1:walked") - self.S["g1"]) * len(X.TANGLE)
        x = y = 0
        for i, r in enumerate(X.TANGLE):
            if v > i:
                x, y, _ = X.route(c, r, v - i)
        X.frigate(c, x, y + 8, 0.16, 6 * math.sin(N * 6))
        k = self.p("g1:pondicherry-0.3")
        if k:
            px, py = X.at(X.PONDI)
            c.drawLine(px, py, px, py - 120 * k, pen(INK, 14))
            c.drawPath(path([(px, py - 120 * k), (px + 90, py - 95 * k), (px, py - 66 * k)]), fill(YEL))
            c.drawPath(path([(px, py - 120 * k), (px + 90, py - 95 * k), (px, py - 66 * k)]), pen(INK, 6))
        big(c, "AT LAST!", 1330, 250, 110, YEL, k)
        big(c, "TRAVEL TIME: 8 YEARS", 1010, 770, 110, CREAM, self.p("g1:eight-0.1"))

    def builds(self, c, u, t):
        N = self.now
        X.pondi(c, "day", 0.0, False)
        up = self.q("g2:observatory-0.6", 1.8)
        X.tower(c, 1180, 860, 1.35, 0, up)
        boom = N > self.when("g2:gunpowder") - 0.3
        guy(c, 330, 950, 1.3, "law", 20, 100 if not boom else 20, 0.7, "ok", N, talk=N < self.when("g2:built"))
        lg(c, 640, 950, 1.3, 14 if not boom else 80, 20 if not boom else 80, 0.6, "shock" if boom else "ok", N, down=0.9 if boom else 0, walk=N * 3 if boom else None)
        if boom:
            k = self.p("g2:gunpowder-0.2")
            for i in range(3):
                c.save()
                c.translate(1040 + 140 * i, 840)
                c.scale(k, k)
                box(c, -50, -110, 100, 110, 0x7A4B2A, 24)
                for yy in (-90, -30):
                    c.drawLine(-48, yy, 48, yy, pen(IRON, 10))
                text(c, "BOOM", 0, -58, 28, CREAM, 1, "cap")
                c.restore()
        big(c, "MORE THAN A YEAR EARLY", MID, 100, 90, YEL, self.p("g2:year") * (1 - self.q("g2:governor", 0.3)))

    def red_arm(self, c, u, t):
        N = self.now
        X.pondi(c, "day")
        out = self.q("g3:they-0.2", 0.6)
        x = lerp(2300, 1400, out)
        X.scope(c, x - 250, 640, 1.7, -14, bow=True, legs=False)
        box(c, x - 60, 330, 70, 90, D.SKIN, 26)
        box(c, x, 316, 70, 118, CREAM, 12)
        box(c, x + 60, 300, 1200, 150, 0xC8102E, 14)
        for i in range(3):
            c.drawCircle(x + 110 + 60 * i, 420, 11, fill(GOLD))
        lg(c, 560, 950, 1.5, 20 + 60 * out, 20 + 60 * out, 0.7, "shock" if out > 0.5 and u < 0.8 else "ok", N)
        big(c, "WE HAD A SPARE!", 600, 120, 90, CREAM, self.p("g3:telescope"))

    def lamps(self, c):
        X.room(c, True, 0.25)
        glow(c, MID, 700, 700, 0xFFB347, 0.35)

    def floor_mat(self, c, y=900):
        c.drawPath(path([(340, y - 90), (1580, y - 90), (1740, y + 90), (180, y + 90)]), fill(0xA5402E))
        c.drawPath(path([(340, y - 90), (1580, y - 90), (1740, y + 90), (180, y + 90)]), pen(INK, 8))
        c.drawPath(path([(390, y - 70), (1530, y - 70), (1660, y + 70), (260, y + 70)]), pen(GOLD, 7))

    def leaves(self, c, x, y, s, k=1.0):
        """A palm-leaf book."""
        for i in range(5):
            c.save()
            c.translate(x, y - 12 * i)
            c.rotate((i - 2) * 9 * k)
            c.scale(s, s)
            box(c, -170, -20, 340, 40, mix(0xE3C68A, 0xA98A58, i / 6), 14)
            for j in range(9):
                c.drawLine(-140 + 32 * j, -4, -124 + 32 * j, 4, pen(0x6B4A25, 4))
            c.restore()

    def lamp(self, c, u, t):
        N = self.now
        self.lamps(c)
        self.floor_mat(c)
        guy(c, 560, 930, 1.45, "teacher2", 20, 70, 0.7, "ok", N, talk=True)
        lg(c, 1380, 930, 1.45, 60, 20, -0.7, "ok", N)
        self.leaves(c, 960, 720 + 6 * math.sin(N * 2), 1.25, pop(t, 0.1, 0.6))
        D.candle(c, 960, 930, 1.3, N)

    def eclipse(self, c, u, t):
        N = self.now
        self.lamps(c)
        X.stars(c, 20, 1, 0.0, 100, N)
        a, b = self.when("g5:worked"), self.when("g5:fortyfive")
        go = max(0, min(1, (N - a) / (b - a)))
        c.drawRoundRect(rect(690, 80, 1130, 340), 30, 30, fill(0x0B1230))
        c.drawRoundRect(rect(690, 80, 1130, 340), 30, 30, pen(INK, 9))
        for i in range(5):                                         # the Moon goes dark in step with the shells
            q = max(0, min(1, go * 5 - i))
            if q > 0:
                X.moon(c, 810 + 222 * i, 250, 84 * pop(q, 0, 0.5), (0, 0.45, 1, 0.45, 0)[i] if i < 3 else 0)
                if i == 3:
                    c.save()
                    c.translate(2 * (810 + 222 * 3), 0)
                    c.scale(-1, 1)
                    X.moon(c, 810 + 222 * 3, 250, 84, 0.45)
                    c.restore()
        self.floor_mat(c)
        guy(c, 380, 930, 1.45, "teacher2", 20, 60 + 14 * math.sin(N * 9) * (go < 1), 0.6, "ok" if go < 1 else "smug", N, down=0.8 * (go < 1))
        n = int(go * 30)
        for i in range(n):
            X.shell(c, 690 + 92 * (i % 10), 610 + 84 * (i // 10), 0.8, 1 + 2 * (i % 3), 0)
        big(c, "UNDER 45 MINUTES", 1130, 880, 84, YEL, self.p("g5:fortyfive"))
        k = self.p("g5:agreed", 0.3)
        if k:
            stamp(c, "MATCHES EUROPE", 1250, 250, 110, MINT, min(1, k), -6)

    def lesson(self, c, u, t):
        N = self.now
        self.lamps(c)
        self.floor_mat(c)
        fix = self.q("g6:lessons", 0.5)
        lg(c, 700, 930, 1.45, 20, 62, 0.6, "sad" if u > 0.3 else "ok", N, down=0.7)
        guy(c, 1500, 930, 1.45, "teacher2", lerp(20, 64, fix), 20, -0.7, "ok", N)
        for i in range(14):
            X.shell(c, 840 + 80 * (i % 7), 760 + 84 * (i // 7), 0.8, 1 + 2 * (i % 3), 0)
        X.shell(c, lerp(1190, 1240, fix), lerp(650, 676, fix) - 60 * math.sin(PI * fix), 0.95, 0, lerp(40, 0, fix))
        X.calendar(c, 1120, 300, 1.15, "LESSON", str(1 + int(33 * ease(t, 0.3, 2.4))), (t * 8) % 1 if t < 2.6 else 0)

    def jupiter(self, c, u, t):
        N = self.now
        X.pondi(c, "night")
        X.stars(c, 200, 6, 1, 600, N)
        X.scope(c, 900, 930, 2.0, -34)
        lg(c, 560, 940, 1.35, 20, 60, 0.7, "ok", N, lean=5)
        guy(c, 1190, 940, 1.35, "law", 20, 130, 0.3, "ok", N, talk=N > self.when("g7:governor"))
        k = self.p("g7:jupiter's-0.5")
        if k:
            c.save()
            c.translate(1660, 240)
            c.scale(k, k)
            c.drawCircle(0, 0, 190, fill(0x05070F))
            c.drawCircle(0, 0, 190, pen(GOLD, 14))
            c.save()
            p = skia.Path()
            p.addCircle(0, 0, 84)
            c.clipPath(p, True)
            c.drawCircle(0, 0, 84, fill(0xE9CFA6))
            for y, h in ((-50, 16), (-18, 20), (22, 14), (50, 18)):
                c.drawRect(rect(-100, y, 200, h), fill(0xB9805A))
            c.restore()
            c.drawCircle(140, -10, 11, fill(CREAM))
            c.restore()
        tag(c, "THE NIGHT BEFORE", 420, 100, self.p("g7:evening") * (1 - self.q("g7:he", 0.3)), 64)

    def ready(self, c, u, t):
        N = self.now
        X.room(c, True)
        lg(c, 420, 950, 1.5, 20, 70, 0.6, "smug", N)
        D.table(c, 1150, 760, 1100, 200)
        for i in range(7):
            k = pop(N, self.S["g8"] + 0.12 * i, 0.25)
            if k > 0:
                D.feather(c, 740 + 130 * i, 728, 0.75 * k, 0)
        for s, at, y, col in (("9 YEARS", "g8:nine", 120, CREAM), ("1 WAR", "g8:one", 220, CREAM), ("1 STEAK", "g8:one#2", 320, CREAM)):
            big(c, s, 1150, y, 100, col, self.p(at))
        k = self.p("g8:ready-0.1", 0.25)
        if k:
            stamp(c, "READY!", 1150, 560, 230, MINT, min(1, k), -6)

    # ================================================== h. the cloud
    def in_bed(self, c, N, eyes, look=0.0):
        X.bed(c, 860, 900, 1.6)
        c.save()
        c.translate(410, 738)
        c.rotate(-90)
        c.scale(1.45, 1.45)
        D.face(c, "legentil", look, "shock" if eyes else "ok", 0.1 if eyes else 0.0, 0)
        if not eyes:
            for k in (-1, 1):
                box(c, k * 24 - 17, -74, 34, 28, D.SKIN, 4)
                c.drawArc(rect(k * 24 - 14, -70, 28, 16), 10, 160, False, pen(INK, 6))
        p = path([(-62, -108), (62, -108), (20, -230)])
        c.drawPath(p, fill(0xE9DFC9))
        c.drawPath(p, pen(INK, 6))
        c.restore()
        box(c, 420, 640, 1040, 130, 0x3F6FA3, 40)
        for i in range(6):
            c.drawLine(560 + 150 * i, 646, 560 + 150 * i, 764, pen(0x6F9AC9, 12))

    def wakes(self, c, u, t):
        N = self.now
        X.room(c, True, 0.45)
        sway = self.q("h1:wind-0.2", 0.6)
        c.save()
        c.clipRect(rect(1440, 140, 220, 320))
        c.translate(1530, 520)
        X.palm(c, 0, 0, 0.7, -0.6 * sway + 0.08 * math.sin(N * 6) * sway, 0.5)
        c.restore()
        self.in_bed(c, N, N > self.when("h1:woke") - 0.1)
        X.clock(c, 1080, 300, 130, 2)
        big(c, "2 A.M.", 700, 300, 120, CREAM, pop(t, 0.2))
        if N < self.when("h1:woke") - 0.1:
            for i in range(3):
                q = (t * 0.6 + i / 3) % 1
                text(c, "z", 520 + 90 * q, 600 - 200 * q, 60 + 50 * q, CREAM, 1 - q, "cap")

    def covered(self, c, u, t):
        N = self.now
        X.pondi(c, "storm", -0.3)
        shade(c, 0.45)
        for i in range(9):
            X.cloud(c, 60 + 240 * i, 130 + 90 * (i % 3), 1.35, N + i, "smug" if i in (2, 5) else None, 0x7A8296)
        lg(c, 800, 950, 1.5, 14, 20, 0.0, "sad" if t > 1 else "ok", N, hat=False)
        big(c, "STARS: 0", 1300, 560, 130, CREAM, self.p("h2:covered-0.2"))

    def plank(self, c, u, t):
        N = self.now
        X.room(c, True, 0.45)
        b = 14 * math.exp(-4 * t) * math.sin(t * 24)
        c.translate(0, b)
        self.in_bed(c, N, True, 0.2 * math.sin(N * 2))
        X.clock(c, 1080, 300, 130, 2.6 + 2 * u)

    def behind_it(self, c, u, t):
        N = self.now
        X.sky(c, "predawn")
        a, b = self.when("h4:come"), self.when("h4:already") + 0.4
        y = lerp(900, 380, ease(N, a - 0.4, b - a + 0.4))
        v = lerp(0.76, 0.92, u) + 0.12 * self.q("h4:left-0.4", 1.0)
        X.transit(c, 660, y, 300, v, dot=1 / 16, t=N)
        c.drawRect(rect(-300, 800, 2600, 600), fill(0x3B3A52))
        c.drawLine(-300, 800, 2300, 800, pen(INK, 8))
        X.palm(c, 200, 830, 0.8, 0.1, 0.5)
        X.clock(c, 1440, 330, 170, lerp(5.7, 7.0, self.q("h4:catch", self.when("h4:seven") - self.when("h4:catch"))))
        big(c, "CATCH THIS", 1440, 610, 100, YEL, self.p("h4:catch"))
        big(c, "MOMENT", 1440, 715, 100, YEL, self.p("h4:moment"))
        k = self.q("h4:catch", 0.4)
        if k:
            c.drawCircle(660 + X.chord(300, 192), y - 192, 60 + 8 * math.sin(N * 6), pen(RED, 11, k))

    def gale(self, c, N, dens=26):
        for i in range(dens):
            q = (N * (0.9 + 0.07 * (i % 5)) + i * 0.137) % 1
            x, y = -300 + 2600 * q, 60 + (i * 173) % 900
            c.drawLine(x, y, x + 150, y + 10, pen(0xE3C68A if i % 3 else CREAM, 7, 0.6))
            c.drawCircle(x + 60, y + 40, 6, fill(0xC9A86A, 0.8))

    def storm(self, c, u, t):
        N = self.now
        X.pondi(c, "storm", 0.45)
        for i in range(8):
            X.cloud(c, 40 + 270 * i, 120 + 60 * (i % 2), 1.4, N + i, None, 0x7A8296)
        X.scope(c, 900, 940, 2.0, -30 + 5 * math.sin(N * 13))
        lg(c, 760, 950, 1.45, 80, 100, 0.6, "shock", N, hat=False, lean=10 + 3 * math.sin(N * 11))
        q = ease(t, 0.6, 1.8)
        c.save()
        c.translate(lerp(800, 2100, q), 420 - 200 * math.sin(PI * q))
        c.rotate(700 * q)
        c.scale(1.4, 1.4)
        c.translate(0, 135)
        X.tricorne(c)
        c.restore()
        q = ease(t, 1.7, 1.8)
        c.save()
        c.translate(lerp(400, 2200, q), 900 - 260 * math.sin(PI * q))
        c.rotate(560 * q)
        self.chair(c, 0, 0, 0.9)
        c.restore()
        self.gale(c, N)

    def waiting_grey(self, c, u, t):
        N = self.now
        X.pondi(c, "storm", 0.45)
        for i in range(8):
            X.cloud(c, 40 + 270 * i, 120 + 60 * (i % 2), 1.4, N + i, None, 0x7A8296)
        X.scope(c, 760, 940, 2.0, -30 + 2 * math.sin(N * 13))
        lg(c, 460, 950, 1.45, 14, 60, 0.7, "sad", N, hat=False, lean=5)
        self.gale(c, N, 16)
        h = 6 if N < self.S["h7"] else 6.5
        z = 1 + 0.15 * (1 - ease(N, self.S["h6"] if h == 6 else self.S["h7"], 0.3))
        X.clock(c, 1430, 470, 240 * z, h)

    def slips_off(self, c, u, t):
        N = self.now
        full(c, 0x14122E)
        X.transit(c, 480, 480, 340, lerp(0.93, 1.03, ease(t, 0.2, 1.8)), dot=1 / 12, t=N)
        c.save()
        c.clipRect(rect(960, -300, 1400, 1700))
        c.translate(560, 0)
        X.pondi(c, "storm", 0.45, False)
        for i in range(8):
            X.cloud(c, 160 + 230 * i, 130 + 60 * (i % 2), 1.4, N + i, None, 0x7A8296)
        lg(c, 880, 950, 1.5, 14, 14, -0.4, "sad", N, hat=False)
        c.restore()
        c.drawRect(rect(950, -300, 20, 1700), fill(INK))
        X.clock(c, 1690, 240, 130, 7)
        big(c, "BEHIND THE CLOUD", 480, 60, 66, CREAM, pop(t, 0.1))
        big(c, "BYE", 480 + 330, 200, 100, RED, pop(t, 1.5))

    def stands(self, c, u, t):
        N = self.now
        X.pondi(c, "storm", 0.2)
        for i in range(8):
            X.cloud(c, 40 + 270 * i, 120 + 60 * (i % 2), 1.4, N + i, "smug" if i == 4 else None, 0x7A8296)
        zoom(c, 1 + 0.35 * ease(u, 0, 1), 760, 640)
        X.scope(c, 1090, 940, 2.0, -30)
        lg(c, 760, 950, 1.45, 8, 8, 0, "sad", 0.1, hat=False)
        self.gale(c, N * 0.6, 8)

    def lovely(self, c, u, t):
        N = self.now
        X.pondi(c, "day")
        k = ease(t, 0.3, 1.2)
        for i in range(6):
            X.cloud(c, lerp(200 + 300 * i, -500 if i < 3 else 2400, k), 150, 1.3, N, "happy" if i == 3 else None, mix(0x7A8296, 0xF4F6FB, k), wave=(i == 3))
        X.sun(c, 1120, 200, 130 * k + 1, N, face=1, beams=k)
        lg(c, 760, 950, 1.5, 8, 8, 0, "squint" if N > self.when("h9:lovely") else "sad", 0.1, hat=False)
        X.bird(c, 950, 700, 1.3, N)
        c.drawLine(560 + 340, 716, 1080, 716, pen(INK, 14))
        c.drawLine(560 + 340, 716, 1080, 716, pen(0x7A4B2A, 7))
        for i in range(3):
            q = (t * 0.8 + i / 3) % 1
            text(c, "LA", 1040 + 90 * q + 30 * i, 600 - 130 * q, 56, YEL, 1 - q, "cap")
        X.clock(c, 300, 230, 130, 7.5)

    def fate(self, c, u, t):
        N = self.now
        if N < self.when("h10:travelled") - 0.5:
            full(c, 0x2A1F3A)
            c.save()
            c.translate(MID, 460)
            c.rotate(-1.5)
            box(c, -780, -330, 1560, 640, PAPER, 14)
            s = ["That is the fate", "that often awaits", "astronomers."]
            n = int(max(0, N - self.S["h10"]) / (self.when("h10:he") - self.S["h10"]) * 46)
            x = y = 0
            for i, q in enumerate(s):
                got = q[:max(0, n)]
                n -= len(q)
                text(c, got, -640, -170 + 160 * i, 124, 0x2A3A66, 1, "txt", 0)
                if got:
                    x, y = -640 + font("txt", 124).measureText(got), -150 + 160 * i
            D.feather(c, x + 10, y + 30, 0.8, 24 + 5 * math.sin(N * 18))
            c.restore()
        else:
            q = N - self.when("h10:travelled") + 0.5
            z = ease(N, self.when("h10:look") - 0.3, 0.8)
            frame(c, 1 + 2.0 * z, (lerp(50, 79.8, z), lerp(3, 11.9, z)))
            X.atlas(c)
            v = ease(q, 0, 2.6) * len(X.TANGLE)
            for i, r in enumerate(X.TANGLE):
                X.route(c, r, v - i)
            X.pin(c, X.PONDI, "", 1)
            px, py = X.at(X.PONDI)
            X.cloud(c, px, py, 0.32 * pop(N, self.when("h10:cloud") - 0.35, 0.3) + 1e-3, N, "smug")
            big(c, "10,000 LEAGUES", 960, 250, 110, YEL, self.p("h10:ten") * (1 - z))

    def pen_drops(self, c, u, t):
        N = self.now
        X.room(c, False, 0.35)
        D.table(c, 1020, 800, 760, 170)
        D.page(c, 1060, 768, 330, 14)
        lg(c, 620, 950, 1.55, 14, 66, 0.6, "sad", N, down=1.0, hat=False)
        hx, hy = hand(620, 950, 1.55, 1, 66)
        a = self.when("h11:pen")
        cyc = max(0, N - a) % 1.5
        drop = ease(cyc, 0.25, 0.3) ** 2 if N > a and cyc < 1.1 else 0
        c.save()
        D.feather(c, lerp(hx + 30, hx + 120, drop), lerp(hy + 40, 762, drop), 0.75, lerp(24, 88, drop))
        c.restore()

    def oh(self, c, u, t):
        N = self.now
        X.sky(c, "night")
        X.stars(c, 120, 4, 0.6, 1000, N)
        big(c, "REMEMBER ME", MID, 470, 220, YEL, pop(t, 0.1, 0.35), -3 + 2 * math.sin(N * 2))

    def manila(self, c, u, t):
        N = self.now
        X.beach(c, "day", 1)
        X.transit(c, 700, 260, 170, 0.5 + 0.12 * u, dot=1 / 14, trail=False, t=N)
        self.chair(c, 1000, 940, 1.35)
        X.crab(c, 1420, 960, 1.0, N)
        X.bird(c, 1000 - 130, 500, 0.8, N)
        tag(c, "MANILA, SAME MORNING", 1330, 110, pop(t, 0.3), 66)
        big(c, "CLOUDS: 0", 1330, 260, 120, RED, pop(t, 1.3))

    # ================================================== i. the long way home
    def crawls(self, c, u, t):
        N = self.now
        X.beach(c, "dusk", 2)
        go = ease(N, self.when("i1:ill"), 2.6)
        X.frigate(c, lerp(1420, 2300, go), 700, 1.0, 2 * math.sin(N * 2))
        c.drawLine(900, 716, 2200, 716, pen(0x9FA8D0, 9))
        ill = self.q("i1:fever-0.3", 0.4)
        c.save()
        x = lerp(420, 760, u)
        c.translate(x, lerp(950, 830, ill))
        c.rotate(80 * ill)
        lg(c, 0, 0, 1.35, 20, lerp(20, 165, ill), 0.4, "ok" if ill < 0.5 else "sad", N, green=ill)
        c.restore()
        big(c, "HOME!", 480, 170, 130, CREAM, self.p("i1:home") * (1 - self.q("i1:so", 0.2)))
        big(c, "WAIT", 1200, 520, 110, CREAM, self.p("i1:ship"))
        for s, at, y in (("FEVER", "i1:fever", 150), ("DYSENTERY", "i1:dysentery", 270)):
            big(c, s, 1200, y, 110, RED, self.p(at))

    def big_wave(self, c, u, t):
        N = self.now
        a = self.when("i2:storm") - 0.3
        if N < a:
            frame(c, 1.6, (66, -6))
            X.atlas(c)
            X.pin(c, X.PONDI, "PONDICHERRY", 1, 40, -34, size=30)
            X.pin(c, X.MAUR, "MAURITIUS", 1, 130, 14, size=34)
            v = self.q("i2:got-0.2", 1.4)
            x, y, _ = X.route(c, X.R7, v, MINT)
            if N > self.when("i2:november") - 0.2:
                x, y, _ = X.route(c, X.R8, 0.5 * ease(N, self.when("i2:november"), a - self.when("i2:november")), MINT)
            X.frigate(c, x, y + 6, 0.12, 6 * math.sin(N * 5))
            return
        q = N - a
        X.sky(c, "storm")
        for i in range(5):
            X.cloud(c, 100 + 420 * i, 90, 1.5, N + i, None, 0x5F677C)
        k = ease(q, 0, 1.6)
        p = skia.Path()                                            # one enormous wave
        x0 = lerp(2100, 1150, k)
        p.moveTo(x0 - 260, 1200)
        p.cubicTo(x0 + 60, 900, x0 + 120, 420, x0 - 170, 250)
        p.cubicTo(x0 + 200, 110, x0 + 620, 300, x0 + 1000, 1200)
        p.close()
        c.drawPath(p, fill(0x2A4A6E))
        c.drawPath(p, pen(0x9FC4E0, 16))
        for i in range(8):
            c.drawCircle(x0 - 180 + 46 * i, 246 - 20 * math.sin(i * 0.5) + 8 * math.sin(N * 6 + i), 34, fill(CREAM, 0.9))
        X.frigate(c, 760, 760 + 30 * math.sin(N * 3), 1.0, -18 + 12 * math.sin(N * 3))
        X.waves(c, N * 2, 780, "storm", 34, 5)
        fx = lerp(-200, 420, ease(q, 0.3, 1.6))
        c.save()
        c.translate(fx, 900 + 26 * math.sin(N * 3 + 1))
        c.rotate(10 * math.sin(N * 3))
        lg(c, 0, -70, 0.95, 130, 130, 0.5, "shock", N)
        X.trunk(c, 0, 20, 1.2)
        c.restore()

    def new_year(self, c, u, t):
        N = self.now
        X.beach(c, "day", 1)
        k = pop(t, 0.2, 0.4)
        c.save()
        c.translate(MID, 150)
        c.scale(k, k)
        box(c, -620, -85, 1240, 170, 0xA3213F, 16)
        text(c, "HAPPY NEW YEAR 1771", 0, 0, 96, YEL, 1, "cap")
        c.restore()
        back = N > self.when("i3:back") - 0.1
        lg(c, 760, 950, 1.45, 20, 20, 0.6, "sad" if back else "ok", N, hat=False)
        X.trunk(c, 420, 950, 1.3)
        X.crab(c, 1180, 960, 1.35, N)
        if not back:
            confetti(c, N)
        big(c, "MAURITIUS. AGAIN.", MID, 302, 84, CREAM, self.p("i3:back"))
        bubble(c, 1290, 640, 300, 130, "YOU!", self.p("i3:mauritius"), 84, -1)

    def the_spanish(self, c, u, t):
        N = self.now
        X.sky(c, "day")
        X.frigate(c, 1500, 700, 1.2, 1.5 * math.sin(N * 1.6), "es")
        X.waves(c, N, 700, rows=3)
        c.drawRect(rect(-300, 840, 2600, 500), fill(0xB9824E))
        c.drawLine(-300, 840, 2300, 840, pen(INK, 8))
        yes = N > self.when("i4:yes") - 0.1
        lg(c, 480, 950, 1.4, 14, 60, 0.7, "ok" if not yes else "shock", N, hat=False)
        guy(c, 1060, 950, 1.45, "spaniard", 96, 150 if yes else 20, -0.6, "ok", N)
        hx, hy = hand(1060, 950, 1.45, -1, 96)
        c.save()
        c.translate(hx - 30, hy - 40)
        flip = 180 * (1 - self.q("i4:spanish-0.3", 0.5))
        c.rotate(flip)
        box(c, -110, -150, 220, 290, PAPER, 8)
        text(c, "VERY", 0, -96, 46, INK, 1, "cap")
        text(c, "REAL", 0, -42, 46, INK, 1, "cap")
        for i in range(2):
            c.drawLine(-70, 20 + 40 * i, 70, 20 + 40 * i, pen(0xB9AD8E, 9))
        c.restore()
        big(c, "YES. THE SPANISH.", MID, 130, 130, YEL, self.p("i4:yes"))

    def home(self, c, u, t):
        N = self.now
        X.snow(c)
        x = lerp(120, 1090, ease(N, self.S["i5"], self.when("i5:after") - self.S["i5"]))
        y = float(np.interp(x, [0, 400, 760, 1100, 1500], [885, 850, 745, 690, 740])) + 10
        there = N > self.when("i5:after") - 0.2
        lg(c, x, y, 0.85, 150 if there else 20, 150 if there else 40, 0.5, "ok", N, walk=None if there else N * 8, hat=False)
        c.save()
        c.translate(1420, 730)
        X.signpost(c, 0, 40, 0.72, None, "FRANCE")
        c.restore()
        for i in range(60):
            c.drawCircle((i * 397 + 40 * math.sin(N + i)) % 2000 - 40, (i * 211 + N * 90) % 1100, 5 + i % 3, fill(0xFFFFFF, 0.9))
        for s, at, xx in (("11 YEARS", "i5:eleven", 420), ("6 MONTHS", "i5:six", 960), ("13 DAYS", "i5:thirteen", 1490)):
            big(c, s, xx, 150, 88, YEL, self.p(at + "-0.05"))

    # ================================================== j. the late Le Gentil
    def street(self, c):
        D.town(c)

    def knocks(self, c, u, t):
        N = self.now
        self.street(c)
        X.shut_door(c, 1120, 900, 1.45, True)
        kn = 70 + 22 * abs(math.sin(t * 9)) if t < 1.3 else 60
        dead = N > self.when("j1:dead") - 0.05
        lg(c, 700, 950, 1.5, 14, kn, 0.7 if not dead else 0.0, "ok" if not dead else "shock", N, hat=False)
        if t < 1.3:
            big(c, "KNOCK KNOCK", 660, 200, 110, CREAM, pop(t, 0.1))
        k = self.p("j1:dead-0.05", 0.25)
        if k:
            c.save()
            c.translate(1120, 200)
            c.scale(k, k)
            box(c, -430, -110, 860, 220, 0x15151F, 10)
            text(c, "R.I.P. LE GENTIL", 0, 0, 94, CREAM, 1, "cap")
            c.restore()

    def tug(self, c, u, t):
        N = self.now
        D.study(c, 1)
        freeze = N > self.when("j2:everything")
        q = 0 if freeze else 26 * math.sin(N * 9)
        for x, who, la, ra, k in ((420, "aunt", 20, 88, 1), (1500, "nephew", 88, 20, -1)):
            guy(c, x + q, 950, 1.45, who, la, ra, 0.8 * k if not freeze else 0, "shock" if freeze else "angry", 0.1 if freeze else N, lean=-9 * k * (not freeze))
        X.armchair(c, 960 + q, 900 - (0 if freeze else 40), 1.55)
        for i, (s, at) in enumerate((("MINE!", "j2:trying"), ("NO, MINE!", "j2:share"))):
            bubble(c, 480 + 940 * i, 190, 320, 140, s, self.p(at) * (1 - self.q("j2:everything", 0.15)), 84, 1 if i == 0 else -1)
        big(c, "UM.", MID, 200, 170, CREAM, self.p("j2:everything+0.3"))

    def alive(self, c, u, t):
        N = self.now
        self.street(c)
        ta = self.q("j3:being-0.6", 0.35)
        self_crowd = 1.0 if ta > 0.5 else 0.0
        for i in range(8):
            who = "abcde"[i % 5]
            x = 150 + 235 * i
            if 2 < i < 5:
                continue
            D.man(c, x, 900 - 26 * self_crowd * abs(math.sin(N * 7 + i)), 1.05, who, 10 + 140 * self_crowd, 10 + 140 * self_crowd, 0.8 if i < 3 else -0.8, "ok" if self_crowd else "shock", N + i)
        lg(c, 960, 960, 1.6, lerp(14, 100, ta), lerp(14, 100, ta), 0, "smug" if ta > 0.5 else "ok", N, hat=False)
        faint = ease(N, self.when("j3:being") + 0.1, 0.5)
        c.save()
        c.translate(1500, 990)
        c.rotate(84 * faint)
        guy(c, 0, 0, 1.15, "aunt", 20, 20, -0.5, "shock", 0.1)
        c.restore()
        big(c, "TA-DA!", MID, 130, 170, YEL, self.p("j3:being-0.3"))

    def pockets(self, c, u, t):
        N = self.now
        D.study(c, 2)
        out = self.q("j4:stolen-0.5", 0.35)
        lg(c, 480, 950, 1.5, 20, 40, 0.7, "squint" if out else "ok", N, hat=False)
        guy(c, 1350, 950, 1.55, "agent", 40, 40, 0.6 * math.sin(N * 3) if out else -0.6, "smug" if N > self.E["j4"] else "sad" if out else "ok", N, talk=N > self.when("j4:said"))
        if out:
            for k in (-1, 1):
                p = path([(1350 + k * 90, 750), (1350 + k * (90 + 100 * out), 770), (1350 + k * (90 + 80 * out), 850), (1350 + k * 90, 830)])
                c.drawPath(p, fill(0xFFFFFF))
                c.drawPath(p, pen(INK, 7))
        bubble(c, 1260, 200, 620, 160, "ALL STOLEN. TRAGIC.", self.p("j4:stolen-0.2"), 76, 1)
        q = N - self.when("j4:stolen") - 0.3
        if q > 0:                                                  # something clinks
            for i in range(3):
                z = max(0, q - 0.12 * i)
                D.coin(c, 1500 + 60 * i + 50 * z, min(930, 760 + 700 * z * z), 28)
            big(c, "clink", 1640, 780, 60, YEL, pop(q, 0.45, 0.2))

    def court(self, c, u, t):
        N = self.now
        D.palace(c)
        guy(c, 960, 760, 1.5, "judge", 30, lerp(150, 60, self.q("j5:lost-0.15", 0.12)), 0, "angry", N, talk=N > self.when("j5:court"))
        box(c, 640, 560, 640, 330, 0x6B4326, 12)
        box(c, 600, 530, 720, 50, 0x8A5A34, 10)
        hx, hy = hand(960, 760, 1.5, 1, lerp(150, 60, self.q("j5:lost-0.15", 0.12)))
        c.save()
        c.translate(hx, hy)
        c.rotate(lerp(-30, 60, self.q("j5:lost-0.15", 0.12)))
        c.drawLine(0, 40, 0, -90, pen(INK, 26))
        c.drawLine(0, 40, 0, -90, pen(0x8A5A34, 14))
        box(c, -60, -140, 120, 62, 0x7A4B2A, 10)
        c.restore()
        lost = N > self.when("j5:lost") - 0.05
        lg(c, 330, 950, 1.4, 20, 50, 0.7, "shock" if lost else "ok", N, hat=False)
        guy(c, 1620, 950, 1.4, "agent", 20, 20, -0.6, "smug", N)
        big(c, "BANG!", 1420, 330, 150, RED, self.p("j5:lost-0.05", 0.2) * (1 - self.q("j5:so", 0.2)), 8)
        k = self.q("j5:so", 1.8)
        if k > 0:
            D.scroll(c, 560, 180, 330, 640 * k)
            c.save()
            c.clipRect(rect(380, 180, 360, 640 * k))
            text(c, "BILL", 560, 250, 84, 0xA3213F, 1, "cap")
            for i, s in enumerate(("JUDGE", "OTHER JUDGE", "CHAIRS", "GAVEL", "LOSING")):
                text(c, s, 560, 350 + 88 * i, 42, INK, 1, "cap")
                c.drawLine(420, 392 + 88 * i, 700, 392 + 88 * i, pen(0xB9AD8E, 5))
            c.restore()

    def only_shells(self, c, u, t):
        N = self.now
        X.room(c, False, 0.3)
        box(c, 1010, 640, 460, 290, 0xB87A44, 10)
        for i in range(1, 4):
            c.drawLine(1012, 640 + 72 * i, 1468, 640 + 72 * i, pen(0x8A5A34, 7))
        box(c, 1000, 616, 480, 40, 0xC98A50, 8)
        text(c, "SHELLS", 1240, 790, 90, 0x5A3A2A, 1, "cap")
        w = N > self.when("j6:only")
        lg(c, 640, 950, 1.6, 14, 80, 0.6, "sad", N if not w else N, down=0.6, hat=False)
        hx, hy = hand(640, 950, 1.6, 1, 80)
        X.shell(c, hx + 20, hy - 50, 1.25 * self.p("j6:vanished"), 0)
        if w:
            q = (t * 0.7) % 1
            c.drawCircle(640 + 70, 560 + 150 * q, 11, fill(0x8FD3FF, 1 - q))
        big(c, "“ONLY SHELLS”", 1330, 200, 110, CREAM, self.p("j6:only"))

    def retired(self, c, u, t):
        N = self.now
        D.study(c, 1)
        X.armchair(c, 1180, 920, 1.75, 0x2F6FC0)
        X.cat(c, 1180, 640, 1.35, N)
        lg(c, 560, 950, 1.5, 14, 14, 0.8, "sad" if N > self.when("j7:retired") else "ok", N, hat=False)
        tag(c, "ACADEMY OF SCIENCES", MID, 90, pop(t, 0.2), 66)
        k = self.p("j7:retired-0.1", 0.25)
        if k:
            stamp(c, "RETIRED", 1180, 330, 170, RED, min(1, k), -7)
        big(c, "z", 1010 + 14 * math.sin(N * 2), 480, 70, CREAM, 0.7 + 0.2 * math.sin(N * 2))

    def place_back(self, c, u, t):
        N = self.now
        D.study(c, 1)
        rays(c, 1100, 560, 1300, N, YEL, 0.14)
        sat = self.q("j8:got-0.3", 0.5)
        X.armchair(c, 1100, 930, 1.75, 0x2F6FC0)
        if sat < 1:
            lg(c, 520, 950, 1.5, 60 + 60 * abs(math.sin(N * 5)), 60 + 60 * abs(math.cos(N * 5)), 0.7, "angry" if N > self.when("j8:complained") - 0.4 else "ok", N, talk=N > self.when("j8:complained") - 0.4, hat=False)
        else:
            lg(c, 1100, 860, 1.4, 60, 60, 0, "smug", N)
        X.cat(c, lerp(1180, 1560, sat), lerp(640, 950, sat), 1.35, N, sat < 0.5)
        big(c, "MY CHAIR!", 1100, 130, 130, YEL, self.p("j8:place"))

    def wedding(self, c, u, t):
        N = self.now
        D.nave(c)
        baby = self.q("j8:daughter-0.3", 0.4)
        lg(c, 740, 960, 1.55, 14, 60, 0.6, "ok", N)
        guy(c, 1160, 960, 1.55, "bride", 60, 14, -0.6, "ok", N)
        if baby < 0.1:
            confetti(c, N)
        k = self.p("j8:married")
        for s, x, y in ((1.0, 950, 330), (0.6, 800, 220), (0.6, 1100, 230)):
            p = skia.Path()
            z = 80 * s * k * (1 + 0.08 * math.sin(N * 6))
            p.moveTo(x, y + z)
            p.cubicTo(x - 1.7 * z, y - 0.2 * z, x - 0.8 * z, y - 1.3 * z, x, y - 0.35 * z)
            p.cubicTo(x + 0.8 * z, y - 1.3 * z, x + 1.7 * z, y - 0.2 * z, x, y + z)
            c.drawPath(p, fill(RED))
            c.drawPath(p, pen(INK, 7))
        if baby > 0:
            c.save()
            c.translate(950, 960)
            c.scale(baby, baby)
            c.rotate(7 * math.sin(N * 3))
            c.drawArc(rect(-160, -110, 320, 120), 20, 140, False, pen(INK, 26))
            box(c, -140, -150, 280, 110, 0xC98A50, 24)
            c.drawCircle(-60, -166, 44, fill(D.SKIN))
            c.drawCircle(-60, -166, 44, pen(INK, 6))
            for q in (-1, 1):
                c.drawCircle(-60 + 15 * q, -166, 5, fill(INK))
            c.drawArc(rect(-72, -164, 24, 18), 20, 140, False, pen(INK, 5))
            box(c, -30, -190, 160, 70, 0xFF9DB0, 24)
            c.restore()

    def books(self, c, u, t):
        N = self.now
        self.street(c)
        x = lerp(420, 860, u)
        r = N * 5
        lg(c, x - 330, 950, 1.45, 20, 62, 0.6, "smug", N, walk=N * 8)
        c.drawLine(x - 210, 700, x + 60, 820, pen(INK, 26))
        c.drawLine(x - 210, 700, x + 60, 820, pen(0x8A5A34, 14))
        p = path([(x - 40, 740), (x + 520, 740), (x + 420, 870), (x + 60, 870)])
        for i, (bx, col, n) in enumerate(((x + 130, 0x7B2D5B, "1"), (x + 360, 0x2F6FC0, "2"))):
            D.tome(c, bx, 510 + 6 * math.sin(N * 8 + i), 0.82, ["MY", "TRIP"], n, -4 + 7 * i, col)
        c.drawPath(p, fill(0x7A4B2A))
        c.drawPath(p, pen(INK, 9))
        c.drawCircle(x + 400, 890, 62, fill(0x8A5A34))
        c.drawCircle(x + 400, 890, 62, pen(INK, 10))
        for i in range(4):
            q = r + i * PI / 4
            c.drawLine(x + 400 - 54 * math.cos(q), 890 - 54 * math.sin(q), x + 400 + 54 * math.cos(q), 890 + 54 * math.sin(q), pen(INK, 7))
        k = pop(t, 0.6)
        if k:
            c.save()
            c.translate(1500, 200)
            c.scale(k, k)
            box(c, -340, -90, 680, 180, NIGHT, 24)
            text(c, "LUCK", -290, 0, 74, CREAM, 1, "cap", 0)
            box(c, -40, -34, 330, 68, INK, 12)
            box(c, -40, -34, 20 + 80 * ease(t, 1.0, 1.0), 68, MINT, 12)
            c.restore()

    def pond(self, c, u, t):
        N = self.now
        a = self.when("j9:mostly") - 0.2
        if N > a:
            X.room(c, False)
            X.armchair(c, 860, 940, 1.7)
            lg(c, 860, 870, 1.4, 30, 70, 0.2, "smug", N, hat=False)
            hx, hy = hand(860, 870, 1.4, 1, 70)
            box(c, hx - 6, hy - 60, 60, 60, CREAM, 10)
            D.window(c, 1430, 130, 240, 340, 0x59627A, stars=False)
            for i in range(14):
                q = (N * 1.4 + i * 0.21) % 1
                c.drawLine(1450 + (i * 53) % 200, 150 + 300 * q, 1444 + (i * 53) % 200, 176 + 300 * q, pen(0x9FC4E0, 5))
            X.cat(c, 1290, 950, 1.1, N)
            return
        X.sky(c, "day")
        c.drawRect(rect(-300, 640, 2600, 700), fill(0x6FBF73))
        c.drawOval(rect(560, 690, 860, 170), fill(0x3F9FC9))
        c.drawOval(rect(560, 690, 860, 170), pen(INK, 8))
        X.duck(c, 900, 780, 1.1, N)
        X.duck(c, 1100, 790, 0.8, N + 1)
        q = ease(t, 0.7, 2.6)
        x, y = lerp(330, 1000, q), lerp(860, 1010, math.sin(PI * min(1, q) * 0.5))
        lg(c, x, min(y, 1000), 1.35, 20, 20, 0.8, "squint", N, walk=N * 7 if t > 0.7 else None)
        big(c, "NOPE", 420, 200, 130, RED, pop(t, 0.5) * (1 - ease(t, 1.9, 0.3)))
        big(c, "+21 YEARS", 1300, 200, 130, YEL, self.p("j9:twentyone"))

    # ================================================== k. did it work?
    def zoom_out(self, c, u, t):
        N = self.now
        a = self.when("k1:but") - 0.3
        if N < a:
            X.pondi(c, "storm", 0.2)
            X.cloud(c, 760, 170, 1.7, N, "smug", 0xB8BECC)
            lg(c, 760, 950, 1.45, 14, 60, 0.3, "sad", N, hat=False)
            return
        full(c, 0x0C1233)
        X.stars(c, 140, 4, 0.6, 1100, N)
        z = ease(N, a, 1.0)
        r = lerp(1500, 390, z)
        lon = 79.8 - 24 * (N - a)
        y = 480
        earth.globe(c, lerp(MID, 700, z), y, r, lon, 15)
        self.globe_people(c, lerp(MID, 700, z), y, r, lon, 15, self.q("k2:over-0.3", 1.6), 63, 5, False)
        big(c, "1769", 1450, 230, 200, YEL, self.p("k2:seventeen"))
        big(c, "100+ OBSERVERS", 1490, 450, 80, CREAM, self.p("k2:hundred"))
        big(c, "60+ PLACES", 1490, 580, 80, CREAM, self.p("k2:sixty"))

    def tahiti(self, c, u, t):
        N = self.now
        X.beach(c, "day", 1)
        X.sun(c, 420, 180, 110, N, face=1, beams=0.7)
        self.chair(c, 760, 940, 1.35, 0xC8102E)
        guy(c, 785, 905, 1.3, "cook", 30, 130, 0.5, "smug", N)
        X.frigate(c, 1250, 640, 0.5, 2 * math.sin(N * 2), "uk")
        c.drawLine(1050, 648, 1460, 648, pen(0x8FE0E6, 9))
        tag(c, "CAPTAIN COOK, TAHITI", MID + 150, 90, self.p("k3:cook"), 66)
        big(c, "CLOUDS: 0", 1130, 260, 110, YEL, self.p("k3:cloud"))
        k = self.p("k3:day")
        if k:                                                      # far away, someone's eye twitches
            c.save()
            c.translate(1560, 620)
            c.scale(k, k)
            c.drawCircle(0, 0, 190, fill(0x59627A))
            c.save()
            p = skia.Path()
            p.addCircle(0, 0, 190)
            c.clipPath(p, True)
            c.save()
            c.translate(0, 120)
            c.scale(1.7, 1.7)
            X.head("legentil", 0.2, "squint", N, 0)(c)
            c.restore()
            c.restore()
            c.drawCircle(0, 0, 190, pen(CREAM, 12))
            tw = abs(math.sin(N * 22))
            c.drawLine(74, -30 - 10 * tw, 100, -44 - 14 * tw, pen(RED, 8))
            c.drawLine(80, 0, 112, 0, pen(RED, 8))
            c.restore()

    def chappe(self, c, u, t):
        N = self.now
        X.beach(c, "dusk", 2)
        X.sun(c, 1300, lerp(330, 520, u), 170, N)
        c.drawRect(rect(-300, 560, 2600, 30), fill(0x7A3F5E, 0.4))
        gone = self.q("k4:disease", 1.0)
        X.scope(c, 960, 940, 2.0, -26)
        if gone < 1:
            guy(c, 640, 950, 1.45, "chappe", 14, 60, 0.7, "ok", N, a=1 - gone)
        tag(c, "JEAN CHAPPE, MEXICO", 480, 110, self.p("k4:mexico") * (1 - gone), 64)
        shade(c, 0.35 * gone)

    def hat_off(self, c, u, t):
        N = self.now
        X.sky(c, "dusk")
        X.stars(c, 60, 4, 0.5 * u, 500, N)
        c.drawRect(rect(-300, 850, 2600, 500), fill(0x3A2E4A))
        off = ease(N, self.when("k5:wasn't") - 0.1, 0.6)
        arm = lerp(160, 70, off)
        lg(c, MID, 960, 1.7, 14, arm, 0, "sad" if off > 0.5 else "ok", N, down=off, hat=off < 0.05)
        if off >= 0.05:
            hx, hy = hand(MID, 960, 1.7, 1, arm)
            c.save()
            c.translate(hx, hy + 20)
            c.scale(1.5, 1.5)
            c.rotate(-60 * off)
            c.translate(0, 130)
            X.tricorne(c)
            c.restore()

    def together(self, c, u, t):
        N = self.now
        full(c, 0x14122E)
        a, b = self.when("k6:norway") - 0.5, self.when("k6:twentythree")
        g = max(0, min(1, (N - a) / (b - a)))
        self.two_lines(c, 640, 490, 400, g, sep=0.20)
        for i, (nm, mins, at) in enumerate((("NORWAY", LENGTH["norway"], "k6:norway"), ("TAHITI", LENGTH["tahiti"], "k6:tahiti"))):
            y, col = (590, 240)[i], (RED, MINT)[i]
            k = self.p(at) if i == 0 else max(self.p("k6:norway+0.3"), 0)
            m = round(min(mins, LENGTH["norway"] * g))
            if k > 0.01:
                X.stopwatch(c, 1190, y, 105, m / 360, col)
                big(c, nm, 1580, y - 50, 80, col, k)
                big(c, "%dh %02dm" % (m // 60, m % 60), 1580, y + 45, 84, CREAM, k)
        k = self.p("k6:twentythree")
        if k:
            stamp(c, "23 MINUTES APART", 1240, 800, 104, YEL, min(1, k), -3)
        text(c, "gap between the lines drawn much bigger", 640, 60, 36, CREAM, 0.7)

    def ink_drop(self, c, u, t):
        N = self.now
        full(c, 0x05070F)
        # very close up: the edge of the Sun is nearly straight, and Venus is just inside it
        c.save()
        X.sun(c, 760, 1750, 1500, N)
        k = self.q("k7:edge", 1.0)
        st = self.q("k7:stretch-0.2", 0.6) * (1 - self.q("k7:exact", 0.5))
        r, y0 = 170, 250
        cy = y0 + r + lerp(230, 26, k) + 22 * st
        c.drawCircle(760, cy, r, fill(0x0A0A16))
        if st > 0:
            p = skia.Path()
            w = 70 * st
            p.moveTo(760 - w * 1.5, y0 - 12)
            p.quadTo(760 - w * 0.55, y0 + 26, 760 - w * 0.95, cy - r * 0.86)
            p.lineTo(760 + w * 0.95, cy - r * 0.86)
            p.quadTo(760 + w * 0.55, y0 + 26, 760 + w * 1.5, y0 - 12)
            p.close()
            c.drawPath(p, fill(0x0A0A16))
        c.restore()
        big(c, "VENUS", 760, cy, 72, CREAM, pop(t, 0.6))
        big(c, "EDGE OF THE SUN", 300, 150, 54, YEL, self.p("k7:edge"))
        for i, (who, at, s) in enumerate((("wig1", "k7:nobody", "NOW!"), ("wig3", "k7:exact", "NO, NOW!"))):
            x = 1290 + 390 * i
            kk = self.p(at + "-0.2")
            guy(c, x, 960, 1.05, who, 20 if i == 0 else 60, 60 if i == 0 else 20, -0.5, "ok" if kk < 0.5 else "angry", N + i, talk=kk > 0.5)
            bubble(c, x - 10, 330 + 120 * (i == 0), 250, 120, s, kk, 66, -1 if i == 0 else 1)

    def answer(self, c, u, t):
        N = self.now
        real = self.q("k9:just-0.1", 0.8)
        full(c, 0x0C1233)
        X.stars(c, 130, 7, 0.6, 1100, N)
        num_at = self.when("k8:hundred")
        early = 1 - ease(N, num_at - 0.5, 0.4)
        if early > 0:                                              # each piece from the start clicks into place
            for i, x in enumerate((330, 800, 1330)):
                k = pop(N, self.S["k8"] + 0.15 + 0.45 * i, 0.35) * early
                if k > 0.01:
                    c.save()
                    c.translate(x, 430)
                    c.scale(k, k)
                    box(c, -200, -200, 400, 400, NIGHT, 26)
                    if i == 0:
                        c.save()
                        c.clipRect(rect(-196, -196, 392, 392))
                        X.thumb(c, 40 * math.sin(N * 5), 30, 0.75)
                        c.restore()
                    elif i == 1:
                        earth.globe(c, 0, 0, 130, 60, 10, edge=5)
                        X.eye(c, 40, -100, 0.7)
                        X.eye(c, 40, 100, 0.7)
                    else:
                        X.sun(c, 0, 0, 150)
                        for j in range(5):
                            c.drawLine(0, -140 + 58 * j, 0, -92 + 58 * j, pen(INK, 36))
                            c.drawLine(0, -140 + 58 * j, 0, -92 + 58 * j, pen(RED if j % 2 else CREAM, 24))
                    c.restore()
            guy(c, 1700, 960, 1.35, "wig2", 20, 20, -0.7, "smug", N, talk=True)
            tag(c, "JÉRÔME LALANDE, 1771", 900, 90, self.p("k8:lalande") * early, 66)
        else:
            X.sun(c, 260, 330, 150, N, beams=1)
            earth.globe(c, 1660, 330, 84, 60 + 8 * t, 10, edge=6)
            q = ease(N, num_at - 0.1, 0.7)
            c.drawLine(420, 330, lerp(420, 1560, q), 330, pen(MINT if real > 0.5 else YEL, 14))
            v = lerp(153, 149.6, real)
            big(c, ("%.1f" % v if real > 0 else "153"), 960, 560, 300, MINT if real > 0.5 else YEL, pop(N, num_at, 0.35))
            big(c, "MILLION KILOMETRES", 960, 770, 110, CREAM, self.p("k8:million"))
            big(c, "LALANDE" if real < 0.5 else "THE REAL ANSWER", 960, 200, 80, CREAM, pop(N, num_at, 0.35))

    def scale(self, c, u, t):
        N = self.now
        full(c, 0x0A0F2C)
        X.stars(c, 170, 11, 0.7, 1100, N)
        # the page zooms out from Earth to Saturn; every distance is the measured ratio times 149.6 million km
        far = lerp(1.25, 10.3, ease(t, 1.3, 3.2))
        x0, y = 170, 470
        px = 1600 / far
        X.sun(c, x0 - 60, y, 130 - 85 * ease(far, 1.4, 4), N, beams=1)
        for i, (nm, r, col) in enumerate(PLANETS):
            x = x0 + px * r
            on = pop(t, (0.9, 0.6, 0.0, 1.9, 2.8, 3.6)[i], 0.4)
            if x > 2050 or on <= 0:
                continue
            c.drawArc(rect(x0 - 60 - (x - x0 + 60), y - (x - x0 + 60), 2 * (x - x0 + 60), 2 * (x - x0 + 60)), -60, 120, False, pen(CREAM, 4, 0.35))
            s = (22, 34, 36, 27, 70, 58)[i] * on * lerp(1, 0.8 if i > 3 else 0.45, ease(far, 2, 6))
            up = i % 2 == 0
            crowded = i < 4 and far > 4
            if nm == "SATURN":
                c.drawOval(rect(x - s * 1.9, y - s * 0.45, s * 3.8, s * 0.9), pen(0xF3E3B8, 9))
            c.drawCircle(x, y, s, fill(col))
            c.drawCircle(x, y, s, pen(INK, 5))
            if not crowded or nm == "EARTH":
                yy = y + (-1 if up else 1) * 170
                c.drawLine(x, y + (-1 if up else 1) * (s + 8), x, yy + (50 if up else -50), pen(CREAM, 4, 0.6))
                big(c, nm, x, yy - (50 if up else 0), 50, col, on)
                big(c, "{:,.0f} million km".format(149.6 * r), x, yy + (0 if up else 52), 38, CREAM, on)
        c.drawLine(x0 + 40, y, lerp(x0 + 40, x0 + px, ease(t, 0, 0.8)), y, pen(YEL, 7, 1 - 0.6 * ease(t, 1.5, 1)))

    def two_percent(self, c, u, t):
        N = self.now
        full(c, 0x1F2A6B)
        rays(c, MID, 420, 1500, N, YEL, 0.10)
        big(c, "OFF BY", MID, 110, 100, CREAM, pop(t, 0.1))
        big(c, "2%", MID, 290, 300, YEL, self.p("k10:two"))
        k = self.p("k10:wooden")
        if k:
            X.frigate(c, 400, 850, 0.8 * k, 3 * math.sin(N * 2))
        k = self.p("k10:pendulum")
        if k:
            X.pendulum_clock(c, 960, 890, 0.78 * k, N)
        k = self.p("k10:eyes-0.3")
        if k:
            for q in (-1, 1):
                X.eye(c, 1480 + 125 * q, 700, 1.15 * k, 1 if (N * 0.8) % 1 < 0.92 else 0, 0.8 * math.sin(N * 2))

    def far_star(self, c, u, t):
        N = self.now
        full(c, 0x070A20)
        X.stars(c, 200, 8, 0.8, 1100, N)
        many = self.q("k11:that's-0.2", 0.8)
        if many < 1:
            a = self.when("k11:planet")
            q = max(0, N - a) / 2.3 % 1.35
            v = min(1, q)
            depth = 0.0
            x, y, R = 640, 430, 220 * (1 - many)
            r = R * 0.16
            px = x - 1.6 * R + 3.2 * R * v
            dist = abs(px - x)
            depth = max(0, min(1, (R + r - dist) / (2 * r))) if R > 1 else 0
            glow(c, x, y, R * (2.1 - 0.35 * depth), 0xBFD8FF, 0.75 - 0.2 * depth)
            c.drawCircle(x, y, R, fill(mix(0xE4EEFF, 0x9FB4DC, 0.45 * depth)))
            if N > a:
                c.drawCircle(px, y - 40, r, fill(INK))
                c.drawCircle(px, y - 40, r, pen(0x5C6FA8, 4))
            if N > a:                                              # the brightness as it happens
                box(c, 1080, 230, 720, 400, NIGHT, 22)
                text(c, "BRIGHTNESS", 1440, 290, 54, CREAM, 1, "cap")
                pts = []
                for i in range(int(120 * v) + 2):
                    w = i / 120
                    dd = abs(-1.6 + 3.2 * w)
                    dip = max(0, min(1, (1.16 - dd) / 0.32))
                    pts.append((1130 + 620 * w, 400 + 130 * dip))
                c.drawPath(path(pts, False), pen(YEL, 12))
                c.drawCircle(*pts[-1], 16, fill(YEL))
        if many > 0:
            for i in range(230):
                x, y = 40 + (i * 397) % 1860, 40 + (i * 233) % 860
                b = max(0, math.sin(N * 1.7 + i * 1.3)) ** 14
                k = ease(many * 1.6 - (i % 23) / 40, 0, 0.6)
                s = (9 + i % 7) * k
                glow(c, x, y, s * 3.4 * (1 - 0.6 * b), (0xBFD8FF, YEL, 0xFFB9A0)[i % 3], 0.6)
                c.drawCircle(x, y, s, fill(mix((0xE4EEFF, 0xFFF1C4, 0xFFD9C9)[i % 3], INK, 0.55 * b)))
            big(c, "THOUSANDS OF NEW WORLDS", MID, 460, 104, YEL, self.p("k11:thousands"))

    def next_one(self, c, u, t):
        N = self.now
        full(c, 0x14163A)
        go = self.q("k12:next-0.2", 1.6)
        lo = lerp(1985, 2005, go)
        hi = lerp(2035, 2135, go)
        sx = self.timeline(c, lo, hi, lambda q: 1, (2012,) if N < self.when("k12:next") else (2117,))
        big(c, "2012", sx(2012), 330, 130, YEL if go < 0.5 else CREAM, self.p("k12:twenty-0.1"))
        if go > 0.7:
            big(c, "DECEMBER", sx(2117) - 60, 230, 84, YEL, self.p("k12:december"))
            big(c, "2117", sx(2117) - 40, 350, 170, YEL, self.p("k12:seventeen-0.6"))
        k = self.p("k12:december")
        if k > 0.01:
            arrow(c, sx(2014), 660, sx(2114), 660, LILAC, 10, k)
            big(c, "A BIT OF A WAIT", (sx(2012) + sx(2117)) / 2, 750, 100, LILAC, k)

    def ending(self, c, u, t):
        N = self.now
        end = N - self.E["k13"]
        X.pondi(c, "day")
        k = 1 - ease(end, 0.1, 0.5)
        if k > 0:
            c.save()
            c.translate(0, 900 * (1 - k))
            X.signpost(c, 960, 940, 1.4 * pop(t, 0.1, 0.4) + 1e-3, "HOME", "8 YEARS")
            c.restore()
            lg(c, 960 - 440, 960, 1.4, 14, 14 + 60 * self.q("k13:tell", 0.3), 0.8 * math.sin(N * 1.6) if N < self.when("k13:tell") else 0, "ok", N)
            big(c, "WAIT?", 1560, 760, 130, YEL, self.p("k13:waited"))
            big(c, "GO HOME?", 330, 180, 90, CREAM, self.p("k13:home"))
        if end > 0.4:
            q = end - 0.4
            self.chair(c, 760, 950, 1.4 * pop(q, 0, 0.4) + 1e-3)
            if q > 0.7:
                lg(c, 785, 915, 1.35, 20, 60, 0.7 if q > 3.0 else 0, "smug" if q < 3.0 else "squint", N)
            kk = pop(q, 0.4)
            X.calendar(c, 330, 520, 1.1 * kk + 1e-3, "BACK IN", "2117")
            X.cloud(c, lerp(2200, 1220, ease(q, 1.6, 1.3)), 740, 1.1, N, "happy", bag=True)
            shade(c, ease(N, self.dur - 0.8, 0.7), 0x000000)

    # ================================================== music and noises
    BEDS = [("a1", "wigs"), ("b1", "plucky"), ("c7", "wigs"), ("c9", "plucky"), ("d1", "wigs"), ("e1", "calm"), ("e3", "wigs"), ("f1", "plucky"), ("f5", "wigs"),
            ("g4", "calm"), ("g8", "wigs"), ("h1", "calm"), ("i1", "wigs"), ("k1", "plucky"), ("k4", "calm"), ("k6", "plucky"), ("k8", "calm"), ("k13", "wigs")]
    HUSH = [("a5!-0.1", "a5!+1.9"), ("d8-0.1", "d8!+0.2"), ("e5:worthless-0.1", "e5!+0.6"), ("e8-0.1", "f1-0.3"), ("h5!+0.1", "h9-0.1"), ("h11:pen-0.2", "h12-0.1"), ("h12:manila-0.1", "h12:manila+0.3"), ("j1:dead-0.1", "j2-0.1"), ("j2:everything", "j3-0.2")]

    def sounds(self, m):
        self.score(m)
        W_ = self.when
        P = lambda at, g=0.14: m.pops([W_(q) for q in at.split()], g)
        thud = lambda at, g=0.42: [m.thud(W_(q), g) for q in at.split()]
        S = lambda name, at, g=0.3: [m.sfx(W_(q), name, g) for q in at.split()]
        good = lambda at, g=0.07: [m.jingle(W_(q), "good", g) for q in at.split()]
        bell = lambda at, hz, g=0.12, secs=2.0: m.add(W_(at), m.tone(hz, secs, 2.6, (1, 0.5, 0.3, 0.2)), g)
        ticks = lambda a, b, step, g=0.05: [m.add(x, m.tone(1500 if i % 2 else 1200, 0.05, 60), g) for i, x in enumerate(np.arange(W_(a), W_(b), step))]
        flips = lambda a, b, step: [m.add(x, m.noise(0.12, 900, 5000), 0.06) for x in np.arange(W_(a), W_(b), step)]

        def wind(a, b, g):
            """Wind, or the sea, for as long as the scene lasts, coming and going."""
            a, b = W_(a), W_(b)
            n = m.noise(b - a, 200, 900)
            x = np.arange(len(n)) / 48000
            m.add(a, n * (0.65 + 0.35 * np.sin(x * 1.9)) * np.clip(np.minimum(x, (b - a) - x) / 0.5, 0, 1), g)

        smooth = ("looks_up", "alone", "behind_it", "stands", "slips_off", "chappe", "hat_off", "oh", "scale", "plank")
        for a, _, f in self.cuts[1:]:
            if f not in smooth:
                m.whoosh(a - 0.15, 0.06)
        # a
        S("cloth_1", "a1+0.6 a1+1.7 a1+2.9 a1+4.2 a1+5.5", 0.12)
        P("a1+0.15 a1:guillaume a2+0.1")
        thud("a2:stuck-0.2 a2:stuck+0.35 a2:stuck+0.9", 0.45)
        m.whoosh(W_("a2:blown"), 0.25)
        S("plate_2", "a2:plate+0.05", 0.4)
        S("bodyfall_1", "a2:plate+0.05", 0.4)
        P("a3:venus a3:happen")
        ticks("a3:happen", "a3!-0.2", 0.09, 0.03)
        flips("a4", "a4!", 0.12)
        thud("a5!+1.35", 0.5)
        S("ui_question_1", "a5!+1.4", 0.18)
        thud("a5+3.35 a5+3.65", 0.5)
        good("a5+3.7", 0.08)
        # b
        m.add(W_("b1:far-0.5"), m.noise(0.8, 1500, 6000), 0.1)
        S("ui_error_0", "b1:sun+0.3", 0.14)
        P("b2:there b2:were b2:guesses b3:earth b3:one b3:venus b3:nought b3:map")
        S("ui_question_0", "b4:long", 0.16)
        P("b5:one b5:all-0.1 b5:all+0.02 b5:all+0.14")
        S("cloth_2", "b6:thumb-0.3", 0.2)
        S("ui_toggle_0", "b6:close b6:swap b6:swap+0.62 b6:swap+1.24 b6:swap+1.86 b6:swap+2.48 b6:swap+3.1 b6:swap+3.72", 0.16)
        P("b7:bigger-0.1 b7:tells b8+0.1 b8:opposite-0.3 b8:venus-0.3")
        good("b8:venus", 0.06)
        # c
        m.riser(W_("c1:passes"), W_("c1:passes+1.3"), 0.07)
        P("c1+0.3 c1+0.5 c1:passes+1.2")
        ticks("c1:crawling-0.4", "c1:called-0.1", 0.25)
        thud("c1:transit c3:clock", 0.45)
        P("c2:north c2:crosses c2:south c2:crosses#2 c3+0.3 c3+0.5")
        ticks("c3:longer-0.2", "c3!-0.1", 0.25)
        P("c4:two-0.3 c4:two+0.2 c5:thousand c5:thousand#2 c6:big c6:looks c6:far")
        S("wood_knock_2", "c6:ruler-0.2 c6:ruler+0.1", 0.25)
        m.riser(W_("c6!+0.3"), W_("c6!+3.6"), 0.08)
        bell("c6!+3.6", 880, 0.08)
        P("c7:halley c7:sixty")
        flips("c7:next", "c7:years", 0.14)
        S("ui_error_2", "c7:fortyfive+0.5", 0.14)
        P("c8:begged-0.4")
        m.whoosh(W_("c8:future+0.5"), 0.2)
        P("c9:pairs-0.3 c9:pairs-0.15 c9:pairs c9:eight c9:nothing c9:sixtyone-0.4 c9:sixtynine-0.4")
        good("c10:two", 0.08)
        S("ui_confirm_1", "c10+0.2 c10+0.5", 0.2)
        # d
        P("d1:seventeen d1:more d1:observers d2:france d2:pondicherry")
        S("ui_confirm_0", "d2:good d2:good+0.35", 0.2)
        S("ui_error_1", "d2:good+0.95", 0.2)
        good("d2:galaxy", 0.06)
        wind("d3", "d3!", 0.05)
        P("d3:march d3:fourteen")
        S("ui_pop_2", "d3:what", 0.3)
        thud("d4:war", 0.5)
        P("d4:mauritius " + " ".join("d4:british+%.2f" % (0.08 * i) for i in range(8)), 0.1)
        flips("d5+0.2", "d5:waited+1.3", 0.2)
        bell("d5:finally-0.1", 1300, 0.14)
        bell("d5:finally+0.2", 1300, 0.14)
        S("step_grass_1", "d5:finally+0.5 d5:finally+0.9 d5:finally+1.3", 0.2)
        m.whoosh(W_("d6:wrong"), 0.22)
        S("ui_question_2", "d6:arabia", 0.2)
        P("d7+0.2")
        S("ui_error_0", "d7:british-0.1", 0.2)
        m.add(W_("d8+0.4"), m.tone(130, 1.4, 1.2, (1, 0.6, 0.5, 0.3), 0.3), 0.12)
        m.add(W_("d8+0.8"), m.noise(1.8, 500, 2600), 0.10)
        S("wood_knock_4", "d8!+0.2", 0.4)
        # e
        wind("e1", "e2:he-0.2", 0.04)
        P("e1:sixth e1:perfectly")
        good("e2:he-0.1", 0.07)
        P("e3:when e3:where")
        S("wood_knock_0", "e4+0.3 e4+1.3 e4+2.3 e4+3.3", 0.2)
        m.add(W_("e4:no"), m.noise(1.2, 300, 1500), 0.12)
        S("ui_scratch_0", "e5:wrote e5:wrote+0.3 e5:anyway", 0.12)
        thud("e5:worthless", 0.6)
        wind("e5!+0.3", "e6-0.1", 0.10)
        S("metal_0", "e5!+2.9", 0.12)
        P("e6+0.3 e7:years+0.1 e7:only")
        S("wood_knock_1", "e7:eight-0.1", 0.35)
        S("wood_knock_3", "e8+0.6", 0.35)
        # f
        S("ui_scratch_1", "f1:mapped f1:mapped+0.5 f1:mapped+1.0", 0.12)
        wind("f1:studied-0.2", "f1:collected-0.2", 0.14)
        m.pops([W_("f1:collected") + 0.09 * i for i in range(26)], 0.08)
        P("f2:beef")
        S("ui_error_3", "f2:reaction-0.3", 0.2)
        S("metal_1", "f2:drained", 0.2)
        m.add(W_("f3:two-0.4"), m.tone(420, 1.2, 1.5, (1, 0.3), 0.5), 0.08)
        thud("f3:except", 0.4)
        good("f4:manila", 0.06)
        P("f4:early-0.4")
        thud("f5:fake", 0.55)
        m.whoosh(W_("f6+0.2"), 0.16)
        P("f6:academy f6:prefer f6:pondicherry")
        S("ui_error_1", "f6:pondicherry+0.3", 0.12)
        thud("f7:remember", 0.45)
        S("ui_error_4", "f8:big f8:big+0.2 f8:big+0.4", 0.12)
        for i in range(3):
            S("door_close_%d" % i, "f8:stormed+%.2f" % (0.42 * i + 0.35), 0.6)
            thud("f8:stormed+%.2f" % (0.42 * i + 0.35), 0.45)
        wind("f9", "f9!", 0.10)
        S("ui_error_0", "f9+1.1", 0.14)
        # g
        thud("g1:pondicherry-0.3", 0.35)
        good("g1:eight-0.1", 0.07)
        for i in range(9):
            S("wood_knock_%d" % (i % 5), "g2:observatory%+.2f" % (-0.6 + 0.2 * i), 0.22)
        S("ui_error_2", "g2:gunpowder", 0.2)
        S("step_grass_0", "g2:gunpowder+0.5 g2:gunpowder+0.9", 0.12)
        P("g3:they g3:telescope")
        S("cloth_4", "g4+0.2", 0.25)
        a, b = W_("g5:worked"), W_("g5:fortyfive")
        for i in range(30):
            m.add(a + (b - a) * i / 30, m.tone(1900 + 90 * (i % 5), 0.05, 70), 0.10)
        P("g5:fortyfive")
        thud("g5:agreed", 0.4)
        flips("g6+0.3", "g6+2.7", 0.14)
        S("ui_toggle_2", "g6:lessons+0.4", 0.2)
        P("g7:evening g7:jupiter's-0.5")
        bell("g7:jupiter's-0.4", 990, 0.06)
        m.pops([W_("g8") + 0.12 * i for i in range(7)], 0.12)
        P("g8:nine g8:one g8:one#2")
        thud("g8:ready", 0.5)
        good("g8:ready", 0.08)
        # h
        wind("h1:wind-0.2", "h4-0.1", 0.12)
        P("h1+0.2 h2:covered-0.2")
        S("cloth_0", "h3+0.1", 0.35)
        S("wood_knock_2", "h3+0.1", 0.3)
        ticks("h4:catch-0.2", "h4!", 0.5, 0.07)
        wind("h5", "h8+2.2", 0.30)
        wind("h8+2.2", "h9", 0.10)
        m.whoosh(W_("h5+0.7"), 0.25)
        m.whoosh(W_("h5+1.8"), 0.25)
        for q, n in (("h6", 1), ("h7", 1), ("h8", 1)):
            for i in range(n):
                bell(q + "-0.1", 440, 0.2, 2.6)
        S("ui_drop_1", "h8+1.6", 0.2)
        for i in range(6):
            S("bird_%d" % (i % 4), "h9+%.1f" % (1.0 + 1.1 * i), 0.14)
        good("h9+0.4", 0.05)
        S("ui_scratch_2", " ".join("h10+%.1f" % (0.3 + 0.5 * i) for i in range(7)), 0.10)
        P("h10:ten")
        S("ui_pop_1", "h10:cloud-0.3", 0.35)
        S("wood_knock_1", "h11:pen+0.55 h11:pen+2.05", 0.35)
        thud("h12+0.1", 0.5)
        S("bird_1", "h12:manila+0.8 h12:manila+2.2", 0.18)
        P("h12:manila+0.65 h12:manila+1.65")
        # i
        S("ui_error_1", "i1:fever i1:dysentery", 0.14)
        S("bodyfall_2", "i1:fever+0.05", 0.35)
        bell("i1:ship-0.1", 700, 0.10)
        P("i2:mauritius")
        wind("i2:storm-0.3", "i3-0.1", 0.35)
        thud("i2:storm+1.2", 0.5)
        good("i3+0.2", 0.09)
        S("ui_error_2", "i3:back", 0.16)
        P("i3:mauritius i4:yes")
        S("cloth_3", "i4:spanish-0.2", 0.2)
        P("i5:eleven i5:six i5:thirteen", 0.2)
        good("i5:thirteen+0.4", 0.08)
        # j
        S("wood_knock_0", "j1+0.1 j1+0.45 j1+0.8", 0.45)
        thud("j1:dead", 0.6)
        bell("j1:dead", 196, 0.16, 3.0)
        S("cloth_5", "j2+0.3 j2+0.9 j2+1.5 j2+2.1 j2+2.7", 0.2)
        P("j2:trying j2:share")
        good("j3:being-0.4", 0.10)
        S("bodyfall_3", "j3:being+0.5", 0.45)
        P("j4:stolen-0.2")
        S("metal_2", "j4:stolen+0.75 j4:stolen+0.87 j4:stolen+0.99", 0.2)
        S("wood_knock_4", "j5:lost", 0.7)
        thud("j5:lost", 0.5)
        flips("j5:so", "j5:so+1.8", 0.15)
        P("j6:vanished j6:only")
        thud("j7:retired", 0.45)
        S("wood_knock_3", "j8:got", 0.3)
        good("j8:place j8:married", 0.08)
        P("j8:married j8:daughter j8:wrote+0.3")
        S("ui_error_0", "j9+0.5", 0.12)
        P("j9:twentyone")
        # k
        m.riser(W_("k1:but-0.3"), W_("k1:but+0.7"), 0.08)
        m.pops([W_("k2:over") + 0.05 * i for i in range(26)], 0.05)
        P("k2:seventeen k2:hundred k2:sixty k3:cook k3:cloud")
        S("ui_error_1", "k3:day+0.2", 0.16)
        wind("k4", "k6-0.1", 0.05)
        ticks("k6:norway-0.4", "k6:twentythree", 0.25)
        P("k6:norway k6:tahiti")
        thud("k6:twentythree", 0.45)
        m.add(W_("k7:stretch-0.2"), m.tone(300, 0.9, 1.5, (1, 0.4), -0.4), 0.10)
        S("ui_error_3", "k7:nobody-0.2 k7:exact-0.2", 0.12)
        S("ui_confirm_1", "k8+0.2 k8+0.65 k8+1.1", 0.2)
        thud("k8:hundred", 0.6)
        good("k8:million", 0.09)
        m.riser(W_("k9!+0.3"), W_("k9!+4.6"), 0.07)
        for i, q in enumerate((0.0, 0.6, 0.9, 1.9, 2.8, 3.6)):
            bell("k9!+%.2f" % (0.3 + q), (392, 494, 587, 659, 784, 988)[i], 0.10, 2.4)
        P("k10:two k10:wooden k10:pendulum k10:eyes-0.3")
        bell("k11:planet+0.5", 660, 0.06)
        good("k11:thousands", 0.07)
        P("k12:twenty k12:december")
        S("wood_knock_1", "k13+0.2", 0.35)
        P("k13:waited k13:home")
        S("wood_knock_3", "k13!+0.5", 0.3)
        S("ui_pop_0", "k13!+3.2", 0.35)

    # ================================================== the thumbnail
    def cover(self, c, u, t):
        X.sky(c, "predawn")
        rays(c, 1330, 420, 1700, 0.3, YEL, 0.22)
        c.drawRect(rect(-300, 900, 2600, 400), fill(0x2A2440))
        X.sun(c, 1330, 520, 360, 0.4)
        X.scope(c, 830, 1240, 2.3, -28)
        lg(c, 430, 1310, 2.3, 20, 74, 0.8, "shock", 0.1)
        X.cloud(c, 1390, 590, 2.35, 0.1, "smug")

    def thumbnail(self, out):
        s = skia.Surface(W * 2, H * 2)
        c = s.getCanvas()
        c.scale(2, 2)
        self.cover(c, 0, 0)
        for words, x, y, size, col in (("UNLUCKIEST", 960, 120, 200, YEL), ("ASTRONOMER EVER", 960, 975, 158, CREAM)):
            f = font("cap", size)
            x -= f.measureText(words) / 2
            c.drawString(words, x, y + size * 0.36, f, pen(INK, 46))
            c.drawString(words, x, y + size * 0.36, f, fill(col))
        s.makeImageSnapshot().save(out, skia.kJPEG)


if __name__ == "__main__":
    Film.main()
