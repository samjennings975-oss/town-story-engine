"""Newton against Leibniz, and how the two of them found calculus: a 1080x1920, 60 fps Short with voice and sounds.

    python tools/newton_leibniz.py out.mp4                          the whole video
    python tools/newton_leibniz.py --stills grow+1,ess+2 dir        a few frames as pictures, to check them

Drawing, voice and captions come from pendulum_video.py (same installs). Python 3.12, because of misaki.

The maths on screen is worked out here, not typed in: the strip areas, the slopes and the growing area are all real.
It uses today's symbols (dx, and "goes to nothing"); Newton wrote the tiny step as o.

History, checked against these:
  plague years, few people told    mathshistory.st-andrews.ac.uk/DSB/Newton.pdf (first calculus work in print 1693 and 1704)
  apple                            blog.oup.com/2014/07/ten-myths-about-isaac-newton (he watched one fall; it did not hit him)
  needle beside the eye            cam.ac.uk "Footprints of the Lion", astronomy.com December 2019
  long S, 29 October 1675          mathshistory.st-andrews.ac.uk/Miller/mathsym/calculus
  the coded letter, 24 Oct 1676    math.purdue.edu/~eremenko/dvi/newton.pdf (the letter counts below match the Latin sentence)
  published 1684, funeral          mathshistory.st-andrews.ac.uk/Biographies/Leibniz
  Newton wrote the report          same page; published early 1713
  and reviewed it anonymously      maths.tcd.ie/pub/HistMath/People/Newton/CommerciumAccount
  each found it on his own         en.wikipedia.org/wiki/Leibniz-Newton_calculus_controversy ("the modern consensus")
"""
import math
import wave

import numpy as np
import skia

import pendulum_video as V
from archimedes_pi import box, label, path
from pendulum_video import (CREAM, INK, MID, NIGHT, PI, SR, arrow, ease, fill, font, lerp, mix, pen, pop, text)

P=0.36
SCRIPT = [
    ("two", "Two men discovered the same maths.", 0.3),
    ("fight", "Then they spent years fighting over who got there first.", 0.45),
    ("vs", "This is Newton, versus Leibniz.", 0.7),
    ("speed", "It starts with a simple problem.", P),
    ("fall", "Drop an apple, and it gets faster every moment.", P),
    ("myth", "No, it didn't land on Newton's head. That's a myth.", 0.5),
    ("now", "But how fast is it going, right now?", P),
    ("freeze", "Freeze time, and it moves zero distance, in zero seconds.", P),
    ("zero", "And zero over zero makes no sense.", 0.7),
    ("plague", "In sixteen sixty five, plague shut Cambridge University, so Isaac Newton went home.", P),
    ("think", "He was twenty two, bored, and about to change maths forever.", 0.5),
    ("square", "Take a square, with sides of length x.", P),
    ("grow", "Now grow it by a tiny amount.", P),
    ("strips", "You gain two thin strips, and one tiny corner.", P),
    ("twox", "Each strip is x long, so together, that's two x.", P),
    ("corner", "And the corner? It shrinks away to nothing.", P),
    ("deriv", "That's a derivative. How fast something changes, at one exact moment.", 0.5),
    ("slope", "On a graph, it's how steep the curve is at a single point.", 1.0),
    ("tell", "So, did Newton tell the world?", 0.35),
    ("nope", "Nope.", 0.35),
    ("hid", "He showed a few friends, and barely published it for decades.", P),
    ("busy", "He was busy pushing a blunt needle in beside his own eyeball, to see what colours it made.", 0.3),
    ("dont", "Please don't do that.", 0.7),
    ("paris", "Meanwhile, in Paris, a diplomat with magnificent hair was working on a different problem.", P),
    ("gott", "Gottfried Leibniz wanted the area under a curve.", P),
    ("slice", "He sliced it into thin strips.", P),
    ("thin", "Thinner, and thinner, until the gaps disappear.", P),
    ("add", "Then he added them all up.", P),
    ("ess", "He needed a symbol for sum, so he took the letter S, and stretched it.", 0.5),
    ("integral", "That's an integral.", 0.8),
    ("magic", "And here's the magic.", P),
    ("opp", "Both men saw that these two problems are opposites.", P),
    ("sweep", "Slide along the curve, and the area grows.", P),
    ("rate", "How fast does it grow? Exactly as fast as the curve is high.", 0.5),
    ("undo", "So one undoes the other, and that is calculus.", 1.0),
    ("letter", "In sixteen seventy six, Newton wrote to Leibniz about his discovery, in secret code.", P),
    ("code", "It was a Latin sentence, with all the letters counted up.", P),
    ("helpful", "Very helpful, Isaac.", 0.6),
    ("pub", "Eight years later, Leibniz published first.", P),
    ("thief", "Newton's friends called him a thief.", P),
    ("royal", "So Leibniz complained to the Royal Society.", P),
    ("pres", "Its president? Isaac Newton.", 0.45),
    ("report", "Its report said Newton was first. The secret author? Isaac Newton.", 0.45),
    ("review", "Then came an anonymous review, praising the report. Also Isaac Newton.", 0.8),
    ("died", "Leibniz died in seventeen sixteen, and his only mourner was his secretary.", 0.6),
    ("own", "But today, most historians agree they both found it on their own.", P),
    ("first", "Newton found it first. Leibniz published it first.", P),
    ("won", "And it's his symbols that we still use today.", 0.5),
    ("use", "Together, they gave us the maths behind rockets, weather forecasts, and video games.", 0.6),
    ("end", "So, whose side are you on?", 1.8),
]

YEL, RED, MINT, LILAC = V.ARM                                     # red is Newton's colour, mint is Leibniz's
SKIN, WOOD, PAPER, GRASS, STONE = 0xF0BE96, 0x8A5A34, 0xFFF6DF, 0x2F9E77, 0x8C93A8
NUMBERS = {("sixteen", "sixty", "five"): "1665", ("twenty", "two"): "22", ("sixteen", "seventy", "six"): "1676",
           ("seventeen", "sixteen"): "1716"}                      # said as words, shown as numbers
CODE = ["6a", "2c", "d", "æ", "13e", "2f", "7i", "3l", "9n", "4o", "4q", "2r", "4s", "9t", "12v", "x"]
LATIN = ["Data æquatione quotcunque", "fluentes quantitates", "involvente fluxiones", "invenire et vice versa"]


def bare(w):
    return w.strip(",.?!").lower()


def wob(t, f=2.0, ph=0.0):
    return math.sin(t * f + ph)


# ------------------------------------------------------------------ writing maths
def eq(c, parts, x, y, size, a=1.0, k=1.0, align=0.5):
    """Maths from (writing, colour) pairs: letters lean, digits stand up, ^2 is a small raised 2, ~ is an integral sign."""
    if a <= 0.01 or k <= 0.01:
        return
    gs, w = [], 0.0
    for s, col in parts:
        i = 0
        while i < len(s):
            ch, up, sz = s[i], 0, size
            if ch == "^":
                i, ch, up, sz = i + 1, s[i + 1], size * 0.42, size * 0.62
            if ch == "~":
                gs.append((ch, None, sz, w + size * 0.25, 0, col))
                w += size * 0.56
            else:
                f = font("it" if ch.isalpha() else "rm", sz)
                g = size * 0.18 if ch in "=+÷−×" else 0
                gs.append((ch, f, sz, w + g, up, col))
                w += f.measureText(ch) + 2 * g
            i += 1
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    for ch, f, sz, gx, up, col in gs:
        if f:
            c.drawString(ch, gx - w * align, size * 0.27 - up, f, fill(col, a))
        else:
            ess(c, gx - w * align, 0, size * 0.62, size * 0.2, 1, col, size * 0.075, a)
    c.restore()


def frac(c, top, bot, x, y, size, a=1.0, k=1.0):
    if a <= 0.01 or k <= 0.01:
        return
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    eq(c, top, 0, -size * 0.62, size, a)
    eq(c, bot, 0, size * 0.62, size, a)
    c.drawLine(-size * 0.62, 0, size * 0.62, 0, pen(CREAM, size * 0.07, a))
    c.restore()


def ess(c, x, y, h, w, k, col, thick, a=1.0):
    """The letter S (k = 0) pulled into an integral sign (k = 1). h and w are half its height and half its width."""
    b, d = w * (1 - k), lerp(0.62, 0.84, k)
    p = skia.Path()
    p.moveTo(x + w, y - h * d)
    p.cubicTo(x + w * 0.8, y - h * 1.08, x - b * 1.05, y - h * 1.12, x - b, y - h * 0.5)
    p.cubicTo(x - b, y - h * 0.08, x + b, y + h * 0.08, x + b, y + h * 0.5)
    p.cubicTo(x + b * 1.05, y + h * 1.12, x - w * 0.8, y + h * 1.08, x - w, y + h * d)
    c.drawPath(p, pen(col, thick, a))


# ------------------------------------------------------------------ people
def hand(x, y, s, side, ang, face=1):
    r = math.radians(ang)
    return x + s * face * side * (86 + 128 * math.sin(r)), y + s * (-254 + 128 * math.cos(r))


def figure(c, x, y, s, who, la=8, ra=8, look=0.0, mood="ok", face=1, hair=1.0, t=0.0, talk=False, disguise=0.0):
    """A blocky figure standing on (x, y), about 400 tall at s = 1. who: newton, leibniz, or anyone else (a helper).
    la, ra: the arm on the left and right of the picture, 0 hanging .. 90 straight out .. 180 up."""
    coat, trim, hcol, hedge = {"newton": (0xB23A3A, YEL, 0xC4C9D6, 0x7F869B), "leibniz": (0x1F8069, YEL, 0x33241F, 0x7A5C4C)}.get(
        who, (0x55608A, CREAM, 0x8A5A34, 0x5A3820))
    c.save()
    c.translate(x, y)
    c.scale(s * face, s)
    for k in (-1, 1):
        box(c, k * 36 - 30, -112, 60, 60, coat, 4)
        box(c, k * 36 - 26, -62, 52, 46, CREAM, 4)
        box(c, k * 36 - 36, -24, 72, 24, 0x2A2F45, 6)
        c.drawRect(skia.Rect.MakeXYWH(k * 36 - 11, -20, 22, 12), fill(YEL))
    c.save()                                                      # hair behind the head
    c.translate(0, -276)
    c.rotate(look * 8)
    if who == "leibniz":
        rng = np.random.default_rng(2)
        blobs = [(sx * (62 + 26 * hair * math.sin(PI * u)), lerp(-120, 66 + 40 * (hair - 1), u), 34 * hair ** 0.7) for sx in (-1, 1) for u in np.linspace(0, 1, 7)]
        blobs += [(xx * hair ** 0.6, -132 - 26 * hair + abs(xx) * 0.35, 36 * hair ** 0.7) for xx in (-62, -30, 0, 30, 62)]
        for bx, by, r in blobs:
            c.drawCircle(bx + 2 * wob(t, 3, by), by, r + 5, fill(hedge))
        for bx, by, r in blobs:
            c.drawCircle(bx + 2 * wob(t, 3, by), by, r, fill(hcol))
        for bx, by, r in blobs:
            c.drawArc(skia.Rect.MakeXYWH(bx - r * 0.55, by - r * 0.55, r * 1.1, r * 1.1), rng.uniform(150, 210), 130, False, pen(hedge, 5))
    elif who == "newton":
        p = path([(-60, -122), (60, -122), (86, -60), (98, 44), (60, 58), (-60, 58), (-98, 44), (-86, -60)])
        c.drawPath(p, fill(hcol))
        c.drawPath(p, pen(hedge, 6))
    else:
        box(c, -64, -126, 128, 100, hcol, 24)
    c.restore()
    for side, ang in ((-1, la), (1, ra)):
        c.save()
        c.translate(side * 86, -254)
        c.rotate(-side * ang)
        box(c, -24, 78, 48, 58, SKIN, 14)
        box(c, -30, 74, 60, 26, CREAM, 6)
        box(c, -28, -16, 56, 100, coat)
        c.restore()
    box(c, -78, -276, 156, 178, coat)
    c.drawRect(skia.Rect.MakeXYWH(-24, -272, 48, 170), fill(mix(coat, INK, 0.35)))
    for i in range(4):
        c.drawCircle(-36, -222 + 34 * i, 6, fill(trim))
    if who in ("newton", "leibniz"):
        for w_, h_, yy in ((34, 60, -272), (24, 40, -226)):
            q = path([(-w_ * 0.5, yy), (w_ * 0.5, yy), (w_, yy + h_), (-w_, yy + h_)])
            c.drawPath(q, fill(CREAM))
            c.drawPath(q, pen(STONE, 4))
    c.translate(0, -276)
    c.rotate(look * 8)
    box(c, -58, -116, 116, 114, SKIN, 26)
    if who == "newton":                                           # parted in the middle, falling past the cheeks
        for k in (-1, 1):
            p = path([(0, -124), (k * 60, -118), (k * 84, -50), (k * 88, 34), (k * 58, 40), (k * 50, -40), (k * 36, -86)])
            c.drawPath(p, fill(hcol))
            c.drawPath(p, pen(hedge, 5))
    elif who == "leibniz":
        for k in (-1, 1):
            for u in range(4):
                r = 24 * hair ** 0.6
                c.drawCircle(k * (62 + 4 * u), -104 + 40 * u, r + 4, fill(hedge))
                c.drawCircle(k * (62 + 4 * u), -104 + 40 * u, r, fill(hcol))
        for xx in (-34, 0, 34):
            c.drawCircle(xx, -118, 23, fill(hedge))
            c.drawCircle(xx, -118, 19, fill(hcol))
    else:
        c.drawRect(skia.Rect.MakeXYWH(-52, -114, 104, 20), fill(hcol))
    ex = look * 7
    blink = (t * 0.37 + x * 0.001) % 1 > 0.965
    for k in (-1, 1):
        if blink or mood == "smug":
            c.drawLine(k * 24 - 9 + ex, -60, k * 24 + 9 + ex, -60, pen(INK, 7))
        else:
            c.drawCircle(k * 24 + ex, -60, 11 if mood == "shock" else 8, fill(INK))
        up, dn = {"angry": (-84, -72), "sad": (-78, -88), "shock": (-94, -94), "smug": (-82, -78)}.get(mood, (-82, -82))
        c.drawLine(k * 38 + ex, up, k * 12 + ex, dn, pen(hedge if who != "leibniz" else hcol, 7))
    open_ = talk and wob(t, 22) > 0
    if open_ or mood == "shock":
        c.drawOval(skia.Rect.MakeXYWH(-13 + ex, -36, 26, 24), fill(0x7A2230))
        c.drawOval(skia.Rect.MakeXYWH(-13 + ex, -36, 26, 24), pen(INK, 5))
    elif mood in ("sad", "angry"):
        c.drawArc(skia.Rect.MakeXYWH(-16 + ex, -30, 32, 22), 200, 140, False, pen(INK, 6))
    else:
        c.drawArc(skia.Rect.MakeXYWH(-17 + ex, -44, 34, 26), 20, 140, False, pen(INK, 6))
    if disguise > 0.01:                                           # joke glasses, nose and moustache
        c.translate(0, -54 - 260 * (1 - disguise))
        c.rotate(200 * (1 - disguise))
        for k in (-1, 1):
            c.drawCircle(k * 27, -4, 23, fill(0xFFFFFF, 0.35))
            c.drawCircle(k * 27, -4, 23, pen(INK, 9))
            p = skia.Path()
            p.moveTo(0, 26)
            p.cubicTo(k * 20, 12, k * 46, 20, k * 58, 36)
            p.cubicTo(k * 40, 48, k * 16, 46, 0, 34)
            c.drawPath(p, fill(INK))
        c.drawOval(skia.Rect.MakeXYWH(-13, 0, 26, 32), fill(0xE58F6B))
        c.drawOval(skia.Rect.MakeXYWH(-13, 0, 26, 32), pen(INK, 4))
    c.restore()


def floor(c, y, col=GRASS):
    c.drawRect(skia.Rect.MakeLTRB(-120, y, 1200, 1370), fill(col))
    c.drawLine(-120, y, 1200, y, pen(mix(col, INK, 0.45), 8))


def bubble(c, x, y, w, h, s, k, size=80, tail=1, col=INK, bg=PAPER):
    """A speech bubble round (x, y); the tail points down, to the right (1) or the left (-1)."""
    if k <= 0.01:
        return
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    p = skia.Path()
    p.addRoundRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 40, 40)
    p = skia.Op(p, path([(tail * w * 0.1, h / 2 - 20), (tail * w * 0.3, h / 2 - 20), (tail * w * 0.34, h / 2 + 62)]), skia.PathOp.kUnion_PathOp)
    c.drawPath(p, fill(bg))
    c.drawPath(p, pen(INK, 9))
    rows = s.split("\n")
    for i, r in enumerate(rows):
        text(c, r, 0, (i - (len(rows) - 1) / 2) * size * 1.08, size, col, 1, "cap")
    c.restore()


def apple(c, x, y, r, a=1.0, spin=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(spin)
    for col, q in ((INK, 7), (0xE5383B, 0)):
        for k in (-1, 1):
            c.drawOval(skia.Rect.MakeXYWH(k * r * 0.34 - r * 0.68 - q, -r * 0.86 - q, r * 1.36 + 2 * q, r * 1.8 + 2 * q), fill(col, a))
    c.drawLine(0, -r * 0.7, r * 0.12, -r * 1.25, pen(WOOD, r * 0.17, a))
    leaf = skia.Path()
    leaf.moveTo(r * 0.1, -r * 1.0)
    leaf.quadTo(r * 0.5, -r * 1.55, r * 0.95, -r * 1.2)
    leaf.quadTo(r * 0.5, -r * 0.8, r * 0.1, -r * 1.0)
    c.drawPath(leaf, fill(MINT, a))
    c.drawCircle(-r * 0.45, -r * 0.35, r * 0.17, fill(0xFFFFFF, 0.6 * a))
    c.restore()


def tree(c, x, y, s, t):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    trunk = path([(-46, 0), (46, 0), (30, -330), (-30, -330)])
    c.drawPath(trunk, fill(WOOD))
    c.drawPath(trunk, pen(INK, 7))
    leaves = [(-150, -400, 120), (150, -400, 120), (0, -350, 120), (-80, -520, 130), (90, -520, 130), (0, -600, 110)]
    for q, col in ((8, INK), (0, 0x2E8B57)):
        for i, (a, b, r) in enumerate(leaves):
            c.drawCircle(a + 5 * wob(t, 1.6, i), b, r + q, fill(col))
    for i, (a, b) in enumerate(((-170, -420), (-60, -560), (60, -420), (110, -560), (190, -380), (-20, -650))):
        apple(c, a + 5 * wob(t, 1.6, i), b, 24)
    c.restore()


def quill(c, x, y, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawLine(0, 0, 60, -120, pen(INK, 9))
    p = skia.Path()
    p.moveTo(22, -44)
    p.quadTo(20, -150, 100, -200)
    p.quadTo(112, -110, 40, -58)
    c.drawPath(p, fill(0xFFFFFF))
    c.drawPath(p, pen(INK, 5))
    c.restore()


def sheet(c, x, y, w, h, a=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    box(c, -w / 2, -h / 2, w, h, PAPER, 12, a)
    c.restore()


def cross(c, x, y, r, k1, k2):
    for k, sg in ((k1, 1), (k2, -1)):
        if k > 0:
            for col, w in ((INK, 46), (RED, 30)):
                c.drawLine(x - r * sg, y - r, x - r * sg + 2 * r * sg * k, y - r + 2 * r * k, pen(col, w))


def stamp(c, s, x, y, size, col, k, rot=-10):
    """A rubber stamp slamming down."""
    if k <= 0.01:
        return
    f = font("cap", size)
    w = f.measureText(s)
    z = 1 + 1.6 * (1 - k)
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(z, z)
    rc = skia.Rect.MakeXYWH(-w / 2 - 34, -size * 0.72, w + 68, size * 1.44)
    c.drawRoundRect(rc, 20, 20, fill(NIGHT, 0.88 * k))
    c.drawRoundRect(rc, 20, 20, pen(col, 13, k))
    text(c, s, 0, 0, size, col, k, "cap")
    c.restore()


class Film(V.Film):
    def __init__(self, cache):
        self.clips, wd = V.speak(cache)
        self.S, self.E, self.words, self.said, t = {}, {}, [], {}, 0.12
        for sid, _txt, gap in SCRIPT:
            d = len(self.clips[sid]) / SR - V.TAIL[sid]
            self.S[sid], self.E[sid] = t, t + d
            ws = [(w, t + a, t + b) for w, a, b in wd[sid]]
            self.said[sid] = [(bare(w), a) for w, a, b in ws]
            self.words.append(self.shown(ws))
            t += d + gap
        self.dur = t
        self.chunks = self.chunk()
        self.bg = self.background()
        self.scenes = [("two", self.tug), ("speed", self.fall), ("now", self.frozen), ("plague", self.plague), ("square", self.grow),
                       ("slope", self.slope), ("tell", self.hide), ("busy", self.needle), ("paris", self.paris), ("gott", self.strips),
                       ("ess", self.long_s), ("magic", self.opposites), ("undo", self.undo), ("letter", self.letter), ("pub", self.publish),
                       ("royal", self.society), ("died", self.grave), ("own", self.summit), ("won", self.symbols), ("use", self.today),
                       ("end", self.tug)]

    @staticmethod
    def shown(ws):
        out, i = [], 0
        while i < len(ws):
            for key, num in NUMBERS.items():
                if tuple(bare(w[0]) for w in ws[i:i + len(key)]) == key:
                    last = ws[i + len(key) - 1]
                    out.append((num + (last[0][-1] if last[0][-1] in ",.?" else ""), ws[i][1], last[2]))
                    i += len(key)
                    break
            else:
                out.append(ws[i])
                i += 1
        return out

    def at(self, sid, word, n=0):
        """When a word of a sentence is said (n = 1 for the second time it comes up)."""
        return [a for w, a in self.said[sid] if w == word][n]

    def draw(self, c, t):
        c.drawImage(self.bg, 0, 0)
        k = max(i for i, (sid, _) in enumerate(self.scenes) if i == 0 or t >= self.S[sid] - 0.2)
        start = self.S[self.scenes[k][0]] - 0.2 if k else -9
        z = 0.93 + 0.07 * pop(t, start, 0.3)
        c.save()
        c.translate(MID, 800)
        c.scale(z, z)
        c.translate(-MID, -800)
        self.scenes[k][1](c, t)
        c.restore()
        self.caption(c, t)

    # -------------------------------------------------------------- opening and ending
    def tug(self, c, t):
        """A tug of war over calculus. It opens the video, and comes back for the last question."""
        S = self.S
        end = t > S["end"] - 0.3
        vs = S["end"] if end else S["vs"]
        intro = 1 if end else pop(t, -0.12, 0.6)
        mad = end or t > S["fight"] - 0.1
        k = pop(t, vs - 0.1, 0.4)
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-120, 60, 1200, 1370))
        c.drawPath(path([(-120, 0), (620, 0), (460, 1400), (-120, 1400)]), fill(RED, 0.20 * min(1, k)))
        c.drawPath(path([(1200, 0), (620, 0), (460, 1400), (1200, 1400)]), fill(MINT, 0.20 * min(1, k)))
        c.restore()
        floor(c, 1150, 0x26407A)
        pull = (70 * wob(t, 3.1) if mad else 14 * wob(t, 2)) * (1 - 0.6 * min(1, k))
        xn, xl = 215 + pull * 0.6 - 700 * (1 - intro), 865 + pull * 0.6 + 700 * (1 - intro)
        hn, hl = hand(xn, 1150, 1.12, 1, 78), hand(xl, 1150, 1.12, -1, 78)
        for col, w in ((INK, 24), (0xC9A26B, 14)):
            c.drawLine(hn[0] - 60, hn[1] + 10, hl[0] + 60, hl[1] + 10, pen(col, w))
        lean = 9 if mad else 0
        for x, who, ln in ((xn, "newton", -lean), (xl, "leibniz", lean)):
            c.save()
            c.rotate(ln * (1 + 0.2 * wob(t, 6)), x, 1150)
            if who == "newton":
                figure(c, x, 1150, 1.12, who, 60, 78, 0.7, "angry" if mad else "ok", t=t, talk=mad and not k)
            else:
                figure(c, x, 1150, 1.12, who, 78, 60, -0.7, "angry" if mad else "ok", t=t + 0.13, talk=mad and not k)
            c.restore()
        drop = 1 if end else pop(t, 0.0, 0.55)
        cx, cy = MID + pull, lerp(-200, 560, drop) + 10 * wob(t, 2.4)
        c.save()
        c.translate(cx, cy)
        c.rotate(3 * wob(t, 3.1) * (2 if mad else 1))
        c.scale(0.8, 0.8)
        box(c, -235, -175, 470, 350, 0x17306B, 36)
        ess(c, -130, 0, 125, 40, 1, YEL, 17)
        frac(c, [("dy", MINT)], [("dx", RED)], 70, 0, 135)
        c.restore()
        for sg in (-1, 1):
            c.drawLine(cx + sg * 75, cy + 145, cx + sg * 60, hn[1] + 8, pen(0xC9A26B, 9, min(1, drop)))
        if mad and not k:                                         # dust under their feet
            for i in range(10):
                u = (t * 1.7 + i * 0.37) % 1
                sg = 1 if i % 2 else -1
                c.drawCircle((xl if sg > 0 else xn) + sg * (20 + 120 * u), 1150 - 60 * u, 10 + 20 * u, fill(CREAM, 0.35 * (1 - u)))
        if k > 0:
            a = pop(t, self.at("vs", "newton") if not end else vs, 0.35)
            b = pop(t, self.at("vs", "leibniz") if not end else vs + 0.15, 0.35)
            label(c, "NEWTON", 245, 270, 88, RED, 1, a)
            label(c, "LEIBNIZ", 835, 270, 88, MINT, 1, b)
            v = pop(t, self.at("vs", "versus") if not end else vs + 0.1, 0.3)
            label(c, "VS", MID, 270, 70, YEL, 1, v)
            if end:
                q = pop(t, self.at("end", "side"), 0.35)
                label(c, "TEAM", 245, 180, 64, CREAM, 1, q)
                label(c, "TEAM", 835, 180, 64, CREAM, 1, q)
            else:
                text(c, "1642–1727", 245, 360, 46, CREAM, ease(t, vs + 0.9, 0.3))
                text(c, "1646–1716", 835, 360, 46, CREAM, ease(t, vs + 1.3, 0.3))

    # -------------------------------------------------------------- the problem
    def fall(self, c, t):
        S = self.S
        floor(c, 1180)
        c.save()
        tree(c, 700, 1180, 1.28, t)
        c.restore()
        drop, T, y0, y1 = self.at("fall", "drop"), 1.55, 730, 1150
        myth = t > S["myth"] - 0.1
        if not myth:
            u = min(1, max(0, (t - drop) / T))
            figure(c, 200, 1180, 1.05, "newton", 8, 8 + 62 * ease(t, drop + 0.2, 0.5), 0.8, "shock" if 0.05 < u < 1 else "ok", t=t)
            # equal ticks of time, growing gaps
            for i in range(1, 7):
                q = i / 6
                if u >= q:
                    yy = lerp(y0, y1, q * q)
                    c.drawCircle(505, yy, 15, pen(YEL, 5, 0.9))
                    c.drawLine(505 - 70, yy, 505 - 28, yy, pen(YEL, 6))
            yy = lerp(y0, y1, u * u)
            if u > 0.05:
                for j in range(3):
                    c.drawLine(505 + 22 * (j - 1), yy - 44, 505 + 22 * (j - 1), yy - 44 - 130 * u, pen(CREAM, 6, 0.6 * (u < 1)))
            apple(c, 505, yy, 34)
            v = 9.8 * u * 0.9
            q = pop(t, drop, 0.3)
            if q > 0:
                box(c, 60, 215, 360, 150, INK, 30, min(1, q))
                text(c, "%.1f m/s" % v, 240, 292, 74, YEL, min(1, q), "cap")
        else:
            hit, no = self.at("myth", "land") - 0.05, self.at("myth", "that's")
            u = min(1, max(0, (t - S["myth"]) / max(0.2, hit - S["myth"])))
            hx, hy = 330, 1180 - 392 * 1.05 - 30
            figure(c, hx, 1180, 1.05, "newton", 20 + 100 * (u >= 1), 20 + 100 * (u >= 1), 0, "shock" if u >= 1 else "ok", t=t)
            w = max(0, t - hit)
            ax, ay = hx + 420 * w, lerp(330, hy, u * u) - 620 * w + 1500 * w * w
            if ay < 1160 or w < 0.3:
                apple(c, ax, ay, 40, spin=400 * w)
            if 0 < w < 0.4:
                for i in range(8):
                    an = i * PI / 4
                    r0, r1 = 40 + 160 * w, 80 + 260 * w
                    c.drawLine(hx + r0 * math.cos(an), hy + 20 + r0 * math.sin(an), hx + r1 * math.cos(an), hy + 20 + r1 * math.sin(an), pen(YEL, 10, 1 - w / 0.4))
            stamp(c, "MYTH", MID, 560, 210, RED, ease(t, self.at("myth", "myth") - 0.05, 0.16))
            text(c, "he watched one fall, though", MID, 760, 50, CREAM, ease(t, self.at("myth", "myth") + 0.25, 0.25))

    def frozen(self, c, t):
        S = self.S
        fr = S["freeze"]
        run = min(t, fr) - S["now"] + 0.2
        off = 900 * run + 260 * run * run
        cold = ease(t, fr - 0.05, 0.25)
        for i in range(16):                                       # air rushing up past the apple
            x = 90 + (i * 397) % 900
            y = (i * 263 - off * 1.3) % 1240 + 100
            c.drawLine(x, y, x, y + lerp(190, 60, cold), pen(mix(CREAM, 0x9AD8FF, cold), 7, 0.35))
        apple(c, MID, 480 + 8 * wob(t, 17) * (1 - cold), 150)
        if cold > 0:
            c.drawRoundRect(skia.Rect.MakeXYWH(MID - 260, 210, 520, 520), 44, 44, fill(0x9AD8FF, 0.28 * cold))
            c.drawRoundRect(skia.Rect.MakeXYWH(MID - 260, 210, 520, 520), 44, 44, pen(0xD8F1FF, 12, cold))
            for dx, dy in ((-190, 90), (-150, 130), (150, 380)):
                c.drawLine(MID + dx, 210 + dy, MID + dx + 60, 210 + dy - 60, pen(0xFFFFFF, 12, 0.7 * cold))
        q = pop(t, S["now"] + 0.1, 0.3)
        spd = "%.1f m/s" % (6 + 9.8 * run * 0.6) if t < fr else "?"
        g = 1 - ease(t, S["freeze"] + 0.6, 0.3)
        label(c, spd if t < self.at("now", "right") else "? m/s", MID, 890, 130, YEL, g, q)
        z1, z2 = pop(t, self.at("freeze", "distance"), 0.35), pop(t, self.at("freeze", "seconds"), 0.35)
        za = ease(t, S["zero"] - 0.1, 0.4)
        label(c, "0 metres", MID - 190 * za, 880, 116, YEL, 1, z1)
        label(c, "0 seconds", MID - 190 * za, 1060, 116, MINT, 1, z2)
        if z2 > 0:
            c.drawLine(MID - 190 * za - 330 * min(1, z2), 970, MID - 190 * za + 330 * min(1, z2), 970, pen(CREAM, 12))
        n = pop(t, self.at("zero", "makes") - 0.1, 0.35)
        if n > 0:
            c.save()
            c.rotate(9 * wob(t, 9), 870, 970)
            label(c, "= ???", 870, 970, 120, RED, 1, n)
            c.restore()

    # -------------------------------------------------------------- Newton's half
    def plague(self, c, t):
        S = self.S
        home = ease(t, self.at("plague", "isaac") - 0.1, 0.9)
        c.save()
        c.translate(-1150 * home, 0)
        floor(c, 1150, 0x3A5A48)
        c.drawRect(skia.Rect.MakeLTRB(1200, 1150, 2400, 1370), fill(0x3A5A48))
        for x in (120, 700):                                      # a college gate
            box(c, x, 520, 190, 630, 0xC9A97A, 6)
            for i in range(4):
                box(c, x + 8 + 46 * i, 470, 34, 56, 0xC9A97A, 4)
            c.drawPath(path([(x + 65, 760), (x + 65, 680), (x + 95, 640), (x + 125, 680), (x + 125, 760)]), fill(INK))
        box(c, 300, 600, 410, 550, 0xB99566, 6)
        p = skia.Path()
        p.moveTo(385, 1150)
        p.lineTo(385, 860)
        p.quadTo(505, 690, 625, 860)
        p.lineTo(625, 1150)
        p.close()
        c.drawPath(p, fill(0x5A3A22))
        c.drawPath(p, pen(INK, 9))
        c.drawLine(505, 780, 505, 1150, pen(INK, 7))
        text(c, "CAMBRIDGE", 505, 650, 52, INK, 1, "cap")
        stamp(c, "CLOSED", 505, 960, 120, RED, ease(t, self.at("plague", "shut"), 0.15))
        q = pop(t, self.at("plague", "plague"), 0.3)
        for i in range(9):                                        # cartoon germs
            x, y = 90 + (i * 337) % 900, 330 + (i * 173) % 300
            r = (26 + 8 * (i % 3)) * q
            x, y = x + 26 * wob(t, 1.7, i), y + 26 * wob(t, 2.1, 2 * i)
            for j in range(8):
                an = j * PI / 4 + t
                c.drawLine(x, y, x + 1.45 * r * math.cos(an), y + 1.45 * r * math.sin(an), pen(0x9BE15D, 8, min(1, q)))
            c.drawCircle(x, y, r, fill(0x9BE15D, min(1, q)))
            for sg in (-1, 1):
                c.drawCircle(x + sg * r * 0.33, y - r * 0.1, r * 0.14, fill(INK, min(1, q)))
        # his mother's farmhouse at Woolsthorpe
        hx = 1500
        box(c, hx, 760, 480, 390, 0xBFB6A2, 6)
        roof = path([(hx - 50, 770), (hx + 90, 560), (hx + 390, 560), (hx + 530, 770)])
        c.drawPath(roof, fill(0x8E4B3A))
        c.drawPath(roof, pen(INK, 8))
        box(c, hx + 330, 500, 66, 110, 0x9A8F7C, 4)
        box(c, hx + 195, 940, 100, 210, WOOD, 6)
        for wx in (60, 340):
            for wy in (820, 980):
                box(c, hx + wx, wy, 84, 90, YEL, 4)
        c.restore()
        text(c, "1665", MID, 235, 170, YEL, pop(t, self.at("plague", "sixteen"), 0.3) * (1 - ease(t, S["think"] - 0.1, 0.2)), "cap")
        th = t > S["think"] - 0.2
        walk = 0 if th or home >= 1 else home > 0
        fx = lerp(-160, 230, ease(t, self.at("plague", "isaac") - 0.2, 1.1))
        figure(c, fx, 1190 - (abs(wob(t, 13)) * 18 if walk else 0), 1.2, "newton", 25 + 22 * wob(t, 13) if walk else 12,
               25 - 22 * wob(t, 13) if walk else 12 + 140 * ease(t, self.at("think", "change") - 0.1, 0.3), 0.4,
               "smug" if th and t < self.at("think", "change") - 0.1 else "ok", t=t)
        if th:
            label(c, "22", 230, 520, 170, YEL, 1, pop(t, self.at("think", "twenty"), 0.3) * (1 - ease(t, self.at("think", "bored") - 0.1, 0.15)))
            zz = t - self.at("think", "bored")
            if 0 < zz and t < self.at("think", "change"):
                for i in range(3):
                    label(c, "z", 330 + 50 * i, 640 - 70 * i + 12 * wob(t, 4, i), 60 + 26 * i, CREAM, 1, pop(zz, 0.1 * i, 0.25))
            q = pop(t, self.at("think", "change") - 0.05, 0.35)
            if q > 0:
                x, y = 400, 560
                for i in range(10):
                    an = i * PI / 5 + t
                    c.drawLine(x + 105 * q * math.cos(an), y + 105 * q * math.sin(an), x + 150 * q * math.cos(an), y + 150 * q * math.sin(an), pen(YEL, 10))
                c.drawCircle(x, y, 78 * q, fill(YEL))
                c.drawCircle(x, y, 78 * q, pen(INK, 8))
                box(c, x - 32 * q, y + 66 * q, 64 * q, 44 * q, STONE, 8)
                frac(c, [("dy", INK)], [("dx", INK)], x, y - 4, 52, 1, q)

    def grow(self, c, t):
        """x squared as a real square. A slightly bigger square adds two strips and a corner."""
        S = self.S
        X, cx, top = 460, 190, 860
        g = ease(t, self.at("grow", "grow"), 0.7)
        full, co = 96, ease(t, self.at("corner", "shrinks") - 0.1, 1.1)
        d = full * g * lerp(1, 0.16, co)
        k = pop(t, S["square"], 0.45)
        sep = 34 * ease(t, S["strips"], 0.4) * (1 - ease(t, S["corner"] + 0.3, 0.5))
        x0, y1 = cx, top                                          # bottom left corner of the square
        c.save()
        c.translate(x0, y1)
        c.scale(k, k)
        box(c, 0, -X, X, X, 0x2F56B0, 6)
        if d > 1:
            a = ease(t, S["strips"] - 0.05, 0.3)
            col = mix(0x2F56B0, YEL, max(a, 0.55))
            box(c, X + sep, -X, d, X, col, 4)
            box(c, 0, -X - d - sep, X, d, col, 4)
            tiny = ease(t, self.at("strips", "corner") - 0.1, 0.3)
            blink = 1 + 0.12 * wob(t, 12) * (S["corner"] - 0.1 < t < self.at("corner", "shrinks"))
            dd = d * lerp(1, 0.0, co) * blink
            if dd > 1:
                box(c, X + sep, -X - d - sep + (d - dd), dd, dd, mix(col, RED, tiny), 4)
        c.restore()
        eq(c, [("x^2", CREAM)], x0 + X / 2, y1 - X / 2, 170, ease(t, S["square"] + 0.5, 0.3) * k)
        s1 = ease(t, self.at("square", "sides"), 0.3)
        eq(c, [("x", CREAM)], x0 + X / 2, y1 + 56, 90, s1)
        eq(c, [("x", CREAM)], x0 - 56, y1 - X / 2, 90, s1)
        s2 = ease(t, self.at("grow", "tiny"), 0.3)
        eq(c, [("dx", YEL)], x0 + X + sep + d / 2 + 6, y1 + 56, 70, s2)
        eq(c, [("dx", YEL)], x0 - 62, y1 - X - sep - d / 2, 70, s2)
        w = [ease(t, self.at("twox", "each") + 0.25 * i, 0.3) for i in (0, 1)]
        eq(c, [("x", INK)], x0 + X + sep + d / 2, y1 - X / 2, 84, w[0] * (1 - min(1, 3 * co)))
        eq(c, [("x", INK)], x0 + X / 2, y1 - X - sep - d / 2, 84, w[1] * (1 - min(1, 3 * co)))
        # the sum underneath
        y = 1060
        r1 = ease(t, S["strips"] + 0.2, 0.3) * (1 - ease(t, S["deriv"] - 0.2, 0.3))
        rc = r1 * ease(t, self.at("strips", "corner"), 0.3) * (1 - 0.8 * co)
        text(c, "new area", MID, y - 34, 44, CREAM, 0.8 * r1)
        eq(c, [("x×dx", YEL), ("+", CREAM), ("x×dx", YEL)], 440, y + 50, 88, r1)
        eq(c, [("+", CREAM), ("dx^2", RED)], 845, y + 50, 88, rc)
        two = pop(t, self.at("twox", "two"), 0.35) * (1 - ease(t, S["deriv"] - 0.2, 0.2))
        if two > 0:
            eq(c, [("= 2x", MINT), ("×dx", YEL)], MID, y + 185, 130, 1, two)
        v = pop(t, S["deriv"], 0.4)
        if v > 0:
            frac(c, [("d(x^2)", CREAM)], [("dx", YEL)], 350, 1130, 105, 1, v)
            eq(c, [("= 2x", MINT)], 680, 1130, 190, 1, v * (1 + 0.04 * wob(t, 7)))
            label(c, "DERIVATIVE", MID, 235, 104, YEL, 1, pop(t, self.at("deriv", "derivative"), 0.35))

    def graph(self, c, x0, y0, sx, sy, f, a, b, col, w=12, k=1.0, al=1.0):
        """A curve with its axes. Returns the function that turns (x, y) into a place on the picture."""
        def P_(x, y):
            return x0 + sx * x, y0 - sy * y
        c.drawLine(x0 - 30, y0, x0 + sx * b + 50, y0, pen(CREAM, 7, 0.8 * al))
        c.drawLine(x0, y0 + 30, x0, y0 - sy * f(b) - 50, pen(CREAM, 7, 0.8 * al))
        if k > 0.01:
            c.drawPath(path([P_(x, f(x)) for x in np.linspace(a, lerp(a, b, k), 80)], False), pen(col, w, al))
        return P_

    def slope(self, c, t):
        """Two points on y = x squared slide together, then the touching line rolls along the curve."""
        S = self.S

        def f(x):
            return x * x
        Q = self.graph(c, 170, 1060, 330, 128, f, 0, 2.3, 0x8CB4FF, 14, ease(t, S["slope"] - 0.15, 0.7))
        join = ease(t, self.at("slope", "how") - 0.1, 1.5)
        roll = ease(t, self.at("slope", "single") + 0.2, 1.7)
        x = 1.0 + 0.95 * math.sin(roll * PI * 1.0) * (1 if roll < 1 else 0)
        h = 1.15 * (1 - join) + 1e-3
        sl = (f(x + h) - f(x)) / h
        q = ease(t, S["slope"] + 0.3, 0.3)
        d = 430 / math.hypot(330, 128 * sl)
        ax, ay = Q(x - d, f(x) - sl * d)
        bx, by = Q(x + d * (1.25 if join < 1 else 1), f(x) + sl * d * (1.25 if join < 1 else 1))
        c.drawLine(ax, ay, bx, by, pen(YEL, 13, q))
        if join < 0.98:
            p, r = Q(x + h, f(x)), Q(x + h, f(x + h))
            c.drawLine(*Q(x, f(x)), *p, pen(CREAM, 6, q * (1 - join), (4, 16)))
            c.drawLine(*p, *r, pen(CREAM, 6, q * (1 - join), (4, 16)))
            c.drawCircle(*r, 24, fill(INK, q))
            c.drawCircle(*r, 19, fill(RED, q))
        c.drawCircle(*Q(x, f(x)), 28 + 6 * wob(t, 8) * (join > 0.98), fill(INK, q))
        c.drawCircle(*Q(x, f(x)), 22, fill(YEL, q))
        eq(c, [("y = x^2", 0x8CB4FF)], 330, 330, 100, ease(t, S["slope"], 0.4))
        label(c, "steepness", MID, 1165, 50, CREAM, q)
        label(c, "%.2f" % sl, MID, 1255, 120, MINT if join > 0.98 else YEL, q)
        if join > 0.98:
            eq(c, [("= 2x", MINT)], 850, 1250, 90, ease(t, self.at("slope", "single") + 0.1, 0.3))

    def hide(self, c, t):
        S = self.S
        no, hid = S["nope"] - 0.05, S["hid"]
        floor(c, 1160, 0x5A3E2B)
        for i in range(5):                                        # panelled wall
            c.drawRect(skia.Rect.MakeXYWH(-100 + 260 * i, 420, 240, 740), pen(0x2B4786, 8))
        k = ease(t, no + 0.05, 0.45)
        cx, cy = 760, 1160
        lid = lerp(-62, 0, ease(t, no + 0.45, 0.15))
        paper_y = lerp(690, 1050, k * k)
        px = lerp(470, cx, ease(t, no, 0.4))
        if k < 1:
            c.save()
            c.translate(px, paper_y - 160 * math.sin(PI * k))
            c.rotate(-8 + 40 * k + 4 * wob(t, 5) * (1 - k))
            c.scale(lerp(1, 0.6, k), lerp(1, 0.6, k))
            box(c, -120, -150, 240, 300, PAPER, 10)
            frac(c, [("dy", INK)], [("dx", INK)], 0, -30, 80)
            text(c, "SECRET", 0, 112, 40, RED, 1, "cap")
            c.restore()
        c.save()
        c.translate(cx - 180, cy - 210)
        c.rotate(lid)
        box(c, -10, -60, 380, 64, 0x7A4A28, 18)
        c.restore()
        box(c, cx - 190, cy - 210, 380, 210, WOOD, 10)
        for q in (-120, 120):
            c.drawRect(skia.Rect.MakeXYWH(cx + q - 16, cy - 207, 32, 204), fill(0x4A2E1A))
        jump = pop(t, no + 0.55, 0.3)
        if jump > 0:
            c.save()
            c.translate(cx, cy - 130)
            c.scale(jump, jump)
            c.drawArc(skia.Rect.MakeXYWH(-34, -70, 68, 80), 180, 180, False, pen(STONE, 14))
            box(c, -52, -32, 104, 84, YEL, 12)
            c.drawCircle(0, 4, 12, fill(INK))
            c.drawLine(0, 6, 0, 28, pen(INK, 9))
            c.restore()
        crowd = 1 - ease(t, no - 0.1, 0.2)
        if t > hid:                                               # years go by, dust settles, webs grow
            u = ease(t, hid + 0.7, self.E["hid"] - hid - 0.5)
            yr = int(round(lerp(1666, 1704, u)))
            label(c, str(yr), MID, 300, 190, YEL, 1, pop(t, hid + 0.4, 0.3))
            for i in range(5):
                an = math.radians(8 + 18 * i)
                c.drawLine(cx + 190, cy - 210, cx + 190 + 190 * u * math.cos(an) * 1, cy - 210 + 190 * u * math.sin(an) * 1.0, pen(CREAM, 4, 0.7 * u))
            for r in (60, 110, 160):
                c.drawPath(path([(cx + 190 + r * u * math.cos(math.radians(8 + 18 * i)), cy - 210 + r * u * math.sin(math.radians(8 + 18 * i))) for i in range(5)], False), pen(CREAM, 4, 0.7 * u))
            for i in range(26):
                c.drawCircle(cx - 170 + (i * 83) % 350, cy - 272 - (i * 7) % 12, 11 * u, fill(0xB8BED0, 0.85))
        up = 90 * (1 - ease(t, no, 0.3))
        figure(c, 290, 1160, 1.35, "newton", 12, 12 + up + 30 * k * (1 - ease(t, no + 0.7, 0.3)), 0.8 if t > no else -0.1,
               "smug" if t > no + 0.4 else "ok", t=t, talk=S["tell"] < t < no and crowd > 0.9)
        label(c, "NOPE", MID, 330, 230, RED, 1, pop(t, no, 0.25) * (1 - ease(t, hid, 0.2)))
        q = pop(t, self.at("tell", "world"), 0.3) * crowd
        label(c, "tell them?", 700, 330, 90, CREAM, 1, q)

    def needle(self, c, t):
        """His own notebook experiment: a blunt bodkin between eye and bone, and the coloured circles he saw."""
        S = self.S
        see = ease(t, self.at("busy", "see") - 0.1, 0.5)
        poke = ease(t, self.at("busy", "pushing") - 0.1, 0.9)
        hues = [RED, YEL, 0x9BE15D, MINT, 0x6FB7FF, LILAC]
        s = 3.3
        fx, fy = 470, 1740
        ex, ey = fx + 24 * s, fy - 336 * s
        for i in range(18):
            u = (i / 18 + t * 0.22) % 1
            c.drawCircle(ex, ey, 60 + 900 * u, pen(hues[i % 6], 30, 0.75 * see * (1 - u) ** 0.6))
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-120, 0, 1200, 1365))
        figure(c, fx, fy, s, "newton", 10, 10, 0.0, "shock" if poke > 0.8 else "ok", t=0.1)
        c.restore()
        if poke > 0.6:                                            # that eye goes round and round
            c.drawCircle(ex, ey, 46, fill(0xFFFFFF))
            c.drawCircle(ex, ey, 46, pen(INK, 9))
            c.drawPath(path([(ex + r * math.cos(r * 0.42 + t * 7), ey + r * math.sin(r * 0.42 + t * 7)) for r in np.linspace(2, 36, 50)], False), pen(INK, 7))
        nx = lerp(1250, ex + 62, poke) + 5 * wob(t, 16) * poke
        c.drawLine(nx, ey + 14, nx + 330, ey + 60, pen(INK, 26))
        c.drawLine(nx, ey + 14, nx + 330, ey + 60, pen(0xD5DAE6, 14))
        box(c, nx + 300, ey - 10, 190, 150, SKIN, 40)
        box(c, nx + 440, ey - 30, 330, 190, 0xB23A3A, 16)
        text(c, "(he really did this)", MID, 190, 60, CREAM, ease(t, self.at("busy", "needle"), 0.3) * (1 - ease(t, S["dont"] - 0.1, 0.2)))
        q = pop(t, S["dont"], 0.35)
        if q > 0:
            c.drawCircle(MID, 700, 330 * q, pen(INK, 84))
            c.drawCircle(MID, 700, 330 * q, pen(0xE5383B, 62))
            r = 233 * q
            c.drawLine(MID - r, 700 - r, MID + r, 700 + r, pen(INK, 84))
            c.drawLine(MID - r, 700 - r, MID + r, 700 + r, pen(0xE5383B, 62))
            label(c, "DON'T TRY THIS", MID, 200, 108, YEL, 1, q)

    # -------------------------------------------------------------- Leibniz's half
    def paris(self, c, t):
        S = self.S
        c.drawCircle(860, 300, 90, fill(YEL, 0.95))
        for i in range(8):                                        # rooftops
            x, h = -60 + 150 * i, 190 + (i * 97) % 130
            box(c, x, 1150 - h, 142, h + 10, mix(0x3B5590, 0x6B7FB5, (i % 3) / 2), 4)
            roof = path([(x - 8, 1150 - h), (x + 26, 1150 - h - 80), (x + 116, 1150 - h - 80), (x + 150, 1150 - h)])
            c.drawPath(roof, fill(0x2A3A66))
            c.drawPath(roof, pen(INK, 6))
            for j in range(2):
                c.drawRect(skia.Rect.MakeXYWH(x + 28 + 52 * j, 1150 - h + 40, 32, 48), fill(YEL, 0.8))
        for x in (60, 230):                                       # Notre-Dame's two towers
            box(c, x, 640, 130, 510, 0xB9A98A, 6)
            for j in (0, 1):
                c.drawRoundRect(skia.Rect.MakeXYWH(x + 22 + 50 * j, 690, 34, 130), 17, 17, fill(INK))
        box(c, 60, 850, 300, 300, 0xB9A98A, 6)
        c.drawCircle(210, 940, 52, fill(INK))
        for i in range(6):
            c.drawLine(210, 940, 210 + 50 * math.cos(i * PI / 3), 940 + 50 * math.sin(i * PI / 3), pen(LILAC, 7))
        c.drawCircle(210, 940, 52, pen(LILAC, 7))
        floor(c, 1180, 0x55608A)
        label(c, "PARIS", 300, 300, 140, CREAM, 1, pop(t, self.at("paris", "paris"), 0.3))
        m = self.at("paris", "magnificent")
        hair = 1 + 0.75 * pop(t, m - 0.05, 0.6)
        enter = ease(t, S["paris"] - 0.1, 0.6)
        x = lerp(1300, 640, enter)
        shine = ease(t, m, 0.2)
        for i in range(8):
            u = (t * 0.9 + i / 8) % 1
            an = i * PI / 4 + 0.3
            sx, sy, r = x + (330 + 60 * u) * math.cos(an), 640 + (300 + 60 * u) * math.sin(an), 30 * math.sin(PI * u) * shine
            c.drawPath(path([(sx, sy - r), (sx + r * 0.25, sy - r * 0.25), (sx + r, sy), (sx + r * 0.25, sy + r * 0.25), (sx, sy + r), (sx - r * 0.25, sy + r * 0.25), (sx - r, sy), (sx - r * 0.25, sy - r * 0.25)]), fill(YEL))
        toss = 0.9 * wob(t, 5) * shine * (1 - ease(t, m + 1.3, 0.3))
        figure(c, x, 1200, 1.5, "leibniz", 14, 14 + 100 * shine * (1 - ease(t, m + 1.3, 0.3)), toss, "smug" if shine > 0.5 and t < m + 1.4 else "ok", hair=hair, t=t)

    @staticmethod
    def curve(x):
        return x * x

    def strips(self, c, t):
        """The area under y = x squared from 0 to 3 is exactly 9. Thin strips get there."""
        S = self.S
        sx, sy = 270, 78
        x0, y0 = 160, 1010
        n_steps = [(S["thin"], 12), (self.at("thin", "and"), 24), (self.at("thin", "thinner", 1) + 0.25, 60), (self.at("thin", "gaps") + 0.1, 240)]
        n = 6
        for a, m in n_steps:
            if t >= a:
                n, last = m, a
        cut = ease(t, self.at("slice", "sliced"), 0.6)
        add = S["add"]
        q = ease(t, self.at("gott", "area") - 0.1, 0.5) * (1 - cut)

        def Q(x, y):
            return x0 + sx * x, y0 - sy * y
        if q > 0:
            c.drawPath(path([Q(0, 0)] + [Q(x, x * x) for x in np.linspace(0, 3, 60)] + [Q(3, 0)]), fill(MINT, 0.5 * q))
            label(c, "?", *Q(2.25, 2.0), 190, YEL, q)
        if cut > 0:
            for i in range(n):
                x = 3 * i / n
                h = x * x
                k = pop(t, self.at("slice", "sliced") + 0.09 * i, 0.3) if n == 6 else 1
                if t > add:
                    k = 1 + 0.10 * max(0, 1 - abs((t - add) / 1.1 * n - i) / (n * 0.12))
                if h * k <= 0:
                    continue
                rc = skia.Rect.MakeLTRB(Q(x, 0)[0], y0 - sy * h * k, Q(x + 3 / n, 0)[0], y0)
                lit = t > add and (t - add) / 1.1 * n > i
                c.drawRect(rc, fill(mix(MINT, YEL, 0.75) if lit else MINT, 0.85 if i % 2 or n > 60 else 0.68))
                if n <= 60:
                    c.drawRect(rc, pen(INK, 5 if n < 30 else 3))
        self.graph(c, x0, y0, sx, sy, self.curve, 0, 3, CREAM, 13, ease(t, S["gott"] + 0.2, 0.9))
        got = 27 * (n - 1) * (2 * n - 1) / (6 * n * n)
        nk = ease(t, S["slice"] + 0.5, 0.3)
        text(c, "%d strips" % n, 330, 1110, 66, CREAM, nk, "cap")
        if t > S["thin"] - 0.1:
            k = ease(t, S["thin"], 0.3)
            text(c, "area = %.2f" % got, 750, 1110, 66, MINT, k, "cap")
        done = pop(t, self.at("add", "up"), 0.35)
        if done > 0:
            label(c, "infinitely thin: exactly 9", MID, 1240, 70, YEL, 1, done)
        k = pop(t, S["gott"] - 0.05, 0.4)
        c.save()
        c.translate(330, 700)
        c.scale(k, k)
        figure(c, 0, 0, 0.92, "leibniz", 14, 88 + 8 * wob(t, 4), 0.8, "ok", t=t)
        c.restore()
        c.drawLine(180, 705, 480, 705, pen(CREAM, 10, 0.5 * k))

    def long_s(self, c, t):
        S = self.S
        pull = ease(t, self.at("ess", "stretched") - 0.35, 1.0)
        done = S["integral"] - 0.1
        d = ease(t, done, 0.4)
        k = pop(t, self.at("ess", "letter"), 0.4)
        s0 = pop(t, self.at("ess", "sum"), 0.3) * (1 - ease(t, self.at("ess", "letter") - 0.1, 0.25))
        label(c, "SUM", 400, 480, 230, CREAM, 1, s0)
        base = 1080
        h = lerp(150, 385, pull) * (1 - 0.32 * d)
        cx, cy = lerp(MID, 250, d), lerp(base - h, 700, d)
        w = lerp(115, 105, pull) * (1 - 0.25 * d)
        if k > 0:
            ess(c, cx, cy, h * k, w * k, pull, INK, 74)
            ess(c, cx, cy, h * k, w * k, pull, YEL, 52)
        floor(c, 1180, 0x26407A)
        # he hauls it up from a ladder
        a = 1 - d
        if d == 0 and k > 0:
            c.drawLine(MID + 95 * pull, base - 2 * h + 20, 770, hand(850, 1180 - 380 * pull, 1.2, -1, 140)[1], pen(0xC9A26B, 11, a))
        lx = 850 + 60 * d
        ly = 1180 - 380 * pull * (1 - d)
        for sg in (-1, 1):
            c.drawLine(lx + sg * 62, 1180, lx + sg * 62, ly, pen(WOOD, 16))
        for i in range(int((1180 - ly) / 60) + 1):
            c.drawLine(lx - 62, 1175 - 60 * i, lx + 62, 1175 - 60 * i, pen(WOOD, 12))
        figure(c, lx, ly, 1.2, "leibniz", lerp(60, 140, ease(t, self.at("ess", "took"), 0.4)) * a + 12, 14, -0.8, "ok", t=t)
        text(c, "29 October 1675", MID, 180, 72, CREAM, ease(t, S["ess"] + 0.3, 0.3), "cap")
        if d > 0:
            q = pop(t, done + 0.35, 0.4)
            eq(c, [("x^2", CREAM), ("dx", RED)], 480, 700, 190, 1, q)
            eq(c, [("= 9", MINT)], 530, 920, 150, 1, pop(t, done + 0.6, 0.35))
            text(c, "3", 402, 440, 72, CREAM, ease(t, done + 0.3, 0.3), "cap")
            text(c, "0", 305, 985, 72, CREAM, ease(t, done + 0.3, 0.3), "cap")
            label(c, "INTEGRAL", MID, 300, 120, YEL, 1, pop(t, self.at("integral", "integral"), 0.35))

    # -------------------------------------------------------------- the big idea
    def opposites(self, c, t):
        """Top: a curve, with the area under it filling up. Bottom: that area as a curve of its own; its slope is the top's height."""
        S = self.S
        if t < S["sweep"] - 0.2:
            m = S["opp"]
            sh = 1 - ease(t, S["sweep"] - 0.4, 0.2)
            for i in range(26):
                u = (t * 0.45 + i * 0.618) % 1
                an = i * i * 1.7
                c.drawCircle(MID + (80 + 520 * u) * math.cos(an), 640 + (80 + 520 * u) * math.sin(an), 9 * (1 - u) + 3, fill([YEL, MINT, RED, LILAC][i % 4], 1 - u))
            k = pop(t, S["magic"], 0.4)
            j = ease(t, self.at("opp", "opposites") - 0.2, 0.4)
            for sg, col, name, who in ((-1, RED, "SLOPE", "newton"), (1, MINT, "AREA", "leibniz")):
                q = pop(t, S["magic"] + (0.12 if sg > 0 else 0), 0.4)
                x, y = MID + sg * 250, 560
                c.save()
                c.translate(x, y)
                c.scale(q * (1 + 0.03 * wob(t, 5, sg)), q * (1 + 0.03 * wob(t, 5, sg)))
                box(c, -205, -240, 410, 440, 0x17306B, 34)
                pts = [(-150 + 300 * u, 120 - 230 * u * u) for u in np.linspace(0, 1, 40)]
                if sg > 0:
                    c.drawPath(path(pts + [(150, 120)]), fill(MINT, 0.6))
                c.drawPath(path(pts, False), pen(CREAM, 11))
                if sg < 0:
                    c.drawLine(-60, 130, 160, -72, pen(RED, 13))
                    c.drawCircle(42, 36, 18, fill(YEL))
                text(c, name, 0, 165, 62, col, 1, "cap")
                c.restore()
                figure(c, x, 1290, 0.95, who, 20 + 25 * j * (sg > 0) * 3, 20 + 75 * j * (sg < 0), -0.6 * sg, "shock" if t > self.at("opp", "opposites") else "ok", t=t)
            if j > 0:                                             # one arrow, both ways
                c.drawPath(path([(MID + 250 * u * j, 285 - 90 * (1 - u * u * j * j)) for u in np.linspace(-1, 1, 40)], False), pen(YEL, 15))
                for sg in (-1, 1):
                    ex, ey = MID + sg * 250 * j, 285 - 90 * (1 - j * j)
                    c.drawPath(path([(ex + sg * 34, ey + 24), (ex - sg * 32, ey + 22), (ex + sg * 12, ey - 40)]), fill(YEL))
            return

        def f(x):
            return 1.55 + 0.95 * math.sin(1.35 * x - 0.5) + 0.12 * x

        def area(x):
            return 1.55 * x - 0.95 / 1.35 * (math.cos(1.35 * x - 0.5) - math.cos(0.5)) + 0.06 * x * x
        hi = 5.6
        T0 = S["sweep"] + 0.15
        u = max(0, min(1, (t - T0) / (S["undo"] - 0.5 - T0)))
        x = 0.25 + (hi - 0.25) * u
        x0, sx, y1, s1, y2, s2 = 150, 145, 600, 118, 1290, 48

        def A(q, v):
            return x0 + sx * q, y1 - s1 * v

        def B(q, v):
            return x0 + sx * q, y2 - s2 * v
        for y, top in ((y1, 200), (y2, 760)):
            c.drawLine(x0 - 24, y, x0 + sx * hi + 50, y, pen(CREAM, 7, 0.8))
            c.drawLine(x0, y + 24, x0, top, pen(CREAM, 7, 0.8))
        qs = np.linspace(0, x, 60)
        c.drawPath(path([A(0, 0)] + [A(q, f(q)) for q in qs] + [A(x, 0)]), fill(MINT, 0.55))
        c.drawPath(path([A(q, f(q)) for q in np.linspace(0, hi, 90)], False), pen(CREAM, 12))
        c.drawPath(path([B(q, area(q)) for q in np.linspace(0, hi, 90)], False), pen(MINT, 6, 0.25))
        c.drawPath(path([B(q, area(q)) for q in qs], False), pen(MINT, 14))
        rate = ease(t, S["rate"] - 0.1, 0.4)
        c.drawLine(A(x, 0)[0], y1, B(x, 0)[0], y2, pen(CREAM, 5, 0.45, (4, 18)))
        c.drawLine(*A(x, 0), *A(x, f(x)), pen(YEL, 16))
        c.drawCircle(*A(x, f(x)), 19, fill(YEL))
        d = 0.95
        g = f(x)
        c.drawLine(*B(x - d * rate, area(x) - g * d * rate), *B(x + d * rate, area(x) + g * d * rate), pen(YEL, 13, rate))
        c.drawCircle(*B(x, area(x)), 21, fill(YEL))
        label(c, "the curve", 330, 165, 54, CREAM)
        label(c, "area so far: %.1f" % area(x), 440, 725, 58, MINT)
        if rate > 0:
            xx = min(A(x, 0)[0] - 120, 700)
            xx = max(xx, 270)
            label(c, "height %.2f" % g, 760, 165, 58, YEL, rate)
            label(c, "slope %.2f" % g, 750, 1225, 58, YEL, rate)

    def undo(self, c, t):
        S = self.S
        w = self.at("undo", "calculus")
        m = ease(t, w - 0.2, 0.4)
        y = lerp(560, 480, m)
        k = pop(t, S["undo"] - 0.1, 0.4)
        spin = ease(t, S["undo"] + 0.2, 0.5), ease(t, self.at("undo", "other") - 0.2, 0.5)
        for x, ex, col in ((230, [("x^2", CREAM)], MINT), (850, [("2x", CREAM)], RED)):
            c.drawCircle(x, y, 150 * k, fill(0x17306B))
            c.drawCircle(x, y, 150 * k, pen(col, 13))
            eq(c, ex, x, y, 150, 1, k)
        for sg, q, col, s in ((-1, spin[0], RED, "SLOPE"), (1, spin[1], MINT, "AREA")):
            if q <= 0:
                continue
            pts = [(MID + sg * (200 - 400 * u * q), y + sg * (100 + 120 * math.sin(PI * u * q))) for u in np.linspace(0, 1, 40)]
            c.drawPath(path(pts, False), pen(col, 16))
            if q > 0.97:
                ex, ey = pts[-1]
                c.drawPath(path([(ex - sg * 26, ey - sg * 34), (ex + sg * 42, ey - sg * 4), (ex - sg * 8, ey + sg * 48)]), fill(col))
            f_ = (t * 0.8) % 1
            c.drawCircle(*pts[int(f_ * 39)], 15, fill(YEL, q))
            label(c, s, MID, y + sg * 285, 74, col, q)
        v = pop(t, w - 0.05, 0.4)
        if v > 0:
            for i in range(30):
                u = (t - w) * 0.9 - (i % 5) * 0.05
                if 0 < u < 1:
                    an = i * 2 * PI / 30
                    c.drawCircle(MID + 620 * u * math.cos(an), 1080 + 330 * u * math.sin(an), 14 * (1 - u), fill([YEL, MINT, RED, LILAC][i % 4]))
            label(c, "CALCULUS", MID, 1080, 180 * (1 + 0.02 * wob(t, 6)), YEL, 1, v)

    # -------------------------------------------------------------- the row
    def letter(self, c, t):
        S = self.S
        code = S["code"] - 0.1
        op = ease(t, self.at("letter", "secret") - 0.35, 0.4)
        fly = ease(t, self.at("letter", "wrote") - 0.1, 1.7)
        out = ease(t, code, 0.3)
        floor(c, 1230, 0x26407A)
        nx, lx = 170, 910
        text(c, "1676", MID, 180, 130, YEL, pop(t, self.at("letter", "sixteen"), 0.3) * (1 - out), "cap")
        q = pop(t, S["helpful"], 0.35)
        figure(c, nx, 1230, 0.98, "newton", 12, 12 + 100 * (1 - ease(t, S["letter"] + 1.4, 0.4)) , 0.6, "smug" if t > code - 1 else "ok", t=t)
        figure(c, lx, 1230, 0.98, "leibniz", 12 + 95 * ease(fly, 0.7, 0.3) * (1 - 0.7 * q), 12 + 120 * ease(t, S["helpful"] + 0.1, 0.3), -0.6 * (1 - q),
               "ok" if t < self.at("letter", "code") else "shock" if q <= 0 else "angry", t=t + 0.4)
        # the letter flies over, then unfolds
        ex, ey = lerp(330, 760, fly), 930 - 330 * math.sin(PI * fly)
        ex, ey = lerp(ex, MID, op), lerp(ey, 540, op)
        w, h = lerp(150, 900, op), lerp(100, 540, op)
        c.save()
        c.translate(ex, ey)
        c.rotate(10 * wob(t, 6) * (1 - op) * (0 < fly < 1))
        box(c, -w / 2, -h / 2, w, h, PAPER, 14)
        if op < 0.3:
            c.drawPath(path([(-w / 2, -h / 2), (0, 12), (w / 2, -h / 2)], False), pen(INK, 6))
            c.drawCircle(0, 8, 15, fill(RED))
        c.restore()
        if op < 0.95:
            return
        # each chunk of the code is a letter with its count in front
        sel = -1
        if t > code:
            sel = int((t - code - 0.5) / max(0.05, (self.E["code"] - code - 0.7)) * 16)
        y = lerp(480, 350, out)
        f = font("cap", 66)
        rows = [CODE[:8], CODE[8:]]
        n = 0
        for r, row in enumerate(rows):
            wid = [f.measureText(s) for s in row]
            gap = lerp(2, 26, out)
            x = MID - (sum(wid) + gap * (len(row) - 1)) / 2
            for s, ww in zip(row, wid):
                k = pop(t, self.at("letter", "secret") + 0.05 + 0.045 * n, 0.2)
                hot = 1 if n == sel else 0
                if hot:
                    c.drawRoundRect(skia.Rect.MakeXYWH(x - 9, y + r * 105 - 44, ww + 18, 88), 16, 16, fill(YEL))
                text(c, s, x + ww / 2, y + r * 105, 66 * k * (1 + 0.12 * hot), INK, 1, "cap")
                x += ww + gap
                n += 1
        if out > 0:                                               # the Latin sentence, with the letter being counted lit up
            want = CODE[sel].lstrip("0123456789") if 0 <= sel < 16 else ""
            f2 = font("txt", 50)
            for i, line in enumerate(LATIN):
                x = MID - f2.measureText(line) / 2
                for ch in line:
                    ww = f2.measureText(ch)
                    lc = ch.lower()
                    same = want and (lc == want or want == "v" and lc in "uv")
                    if same:
                        c.drawRoundRect(skia.Rect.MakeXYWH(x - 2, 560 + 64 * i - 28, ww + 4, 58), 9, 9, fill(YEL))
                    c.drawString(ch, x, 560 + 64 * i + 18, f2, fill(INK if same else 0x5B6480, out))
                    x += ww
        if q > 0:
            for i in range(3):
                label(c, "?", 430 + 110 * i, 1010 - 40 * (i == 1) + 12 * wob(t, 6, i), 130, RED, 1, pop(t, S["helpful"] + 0.12 * i, 0.3))
        text(c, "it meant: “I can go from flowing amounts", MID, 172, 44, CREAM, ease(t, self.at("code", "letters"), 0.3))
        text(c, "to how fast they change, and back again”", MID, 226, 44, CREAM, ease(t, self.at("code", "letters"), 0.3))

    def publish(self, c, t):
        S = self.S
        floor(c, 1190, 0x26407A)
        th = S["thief"] - 0.1
        text(c, "1684", MID, 200, 150, YEL, pop(t, self.at("pub", "eight"), 0.3) * (1 - ease(t, th, 0.2)), "cap")
        p = pop(t, self.at("pub", "published") - 0.1, 0.4)
        for i in range(12):                                       # copies fly out of the press
            u = (t - self.at("pub", "published")) * 0.75 - i * 0.07
            if 0 < u < 1:
                an = math.radians(200 + (i * 47) % 140)
                x, y = 540 + 640 * u * math.cos(an), 700 + 620 * u * math.sin(an) + 420 * u * u
                c.save()
                c.translate(x, y)
                c.rotate(260 * u * (1 if i % 2 else -1))
                box(c, -46, -60, 92, 120, PAPER, 6)
                eq(c, [("dx", INK)], 0, 0, 50)
                c.restore()
        k = ease(t, th, 0.4)
        x = lerp(MID, 760, k)
        shake = 6 * wob(t, 26) * (t > self.at("thief", "thief"))
        figure(c, x + shake, 1190, lerp(1.45, 1.2, k), "leibniz", 100 - 80 * k, 100 - 30 * k, -0.6 * k, "shock" if k > 0.5 else "ok", t=t)
        if p > 0 and k < 0.95:
            c.save()
            c.translate(MID, 420)
            c.scale(p * (1 - k), p * (1 - k))
            box(c, -260, -150, 520, 300, PAPER, 16)
            text(c, "A NEW METHOD", 0, -78, 56, INK, 1, "cap")
            eq(c, [("dx  dy  dv", 0xB23A3A)], 0, 20, 100)
            text(c, "by G. W. Leibniz", 0, 108, 42, INK)
            c.restore()
            for sg in (-1, 1):
                hx, hy = hand(x, 1190, 1.45, sg, 100)
        if k > 0:
            for i in range(4):
                xx = lerp(-300, 70 + 130 * i, ease(t, th + 0.07 * i, 0.4))
                hop = abs(wob(t, 9, i)) * 30
                figure(c, xx, 1190 - hop - 50 * (i % 2 == 0), 0.95, "friend", 20, 95 + 14 * wob(t, 10, i), 0.7, "angry", t=t + i, talk=True)
            bubble(c, 400, 480, 620, 230, "THIEF!", pop(t, self.at("thief", "thief") - 0.05, 0.3), 150, -1, 0xC1272D)

    def society(self, c, t):
        """The Royal Society settles it. Everyone behind the desk is Newton."""
        S = self.S
        pres, rep, rev = S["pres"] - 0.1, S["report"] - 0.1, S["review"] - 0.1
        for x in (60, 330, 750, 1020):                            # a grand hall
            box(c, x - 36, 330, 72, 760, 0x5C6FA6, 4)
            box(c, x - 54, 300, 108, 40, 0x7688BE, 4)
        roof = path([(-20, 300), (MID, 110), (1100, 300)])
        c.drawPath(roof, fill(0x47598F))
        c.drawPath(roof, pen(INK, 8))
        text(c, "ROYAL SOCIETY", MID, 248, 60, YEL, 1, "cap")
        floor(c, 1230, 0x3A2A3E)
        n1, n2, n3 = self.at("pres", "isaac") - 0.05, self.at("report", "isaac") - 0.05, self.at("review", "isaac") - 0.05
        hush = t < pres
        # the president's seat
        if t < rep:
            up = 0 if t < n1 else pop(t, n1, 0.3)
            if t >= n1:
                figure(c, 540 if t > pres else 700, 1090, 1.2, "newton", 60, 60, 0, "smug", t=t)
            else:
                c.save()
                box(c, 440 + 0, 610, 200, 450, 0x232C4D, 60)
                label(c, "?", 540, 760, 200, YEL)
                c.restore()
            box(c, 330, 940, 420, 300, WOOD, 12)
            box(c, 300, 910, 480, 44, 0xA36B40, 10)
            text(c, "PRESIDENT", 540, 1060, 58, YEL, 1, "cap")
            if hush:
                figure(c, 120, 1250, 1.0, "leibniz", 12, 140 + 14 * wob(t, 9), 0.7, "angry", t=t, talk=True)
                bubble(c, 330, 520, 480, 220, "Be fair,\nplease!", pop(t, self.at("royal", "complained"), 0.3), 74, -1)
            else:
                figure(c, 130, 1250, 1.0, "leibniz", 12, 12, 0.7, "ok" if t < n1 else "shock", t=t)
            label(c, "ISAAC NEWTON", MID, 440, 104, RED, 1, up)
            return
        if t < rev:
            un = pop(t, n2, 0.35)
            k = pop(t, rep, 0.35)
            fx = 760
            figure(c, fx, 1230, 1.3, "newton", 70, 14, -0.6, "smug", t=t, disguise=1 - ease(t, n2, 0.25))
            c.save()
            c.translate(340, 790)
            c.scale(k, k)
            c.rotate(-3)
            box(c, -250, -290, 500, 600, PAPER, 16)
            text(c, "REPORT", 0, -220, 80, INK, 1, "cap")
            text(c, "Newton was", 0, -90, 62, INK, ease(t, self.at("report", "newton"), 0.2), "cap")
            text(c, "FIRST!", 0, 6, 110, 0xC1272D, ease(t, self.at("report", "first"), 0.2), "cap")
            au = ease(t, self.at("report", "secret"), 0.2)
            text(c, "written by", 0, 130, 46, 0x5B6480, au)
            text(c, "???", 0, 210, 84, INK, au * (1 - ease(t, n2, 0.1)), "cap")
            text(c, "Isaac Newton", 0, 210, 60, 0xC1272D, ease(t, n2, 0.15), "cap")
            c.restore()
            label(c, "ISAAC NEWTON", MID, 385, 104, RED, 1, un)
            return
        un = pop(t, n3, 0.35)
        k = pop(t, rev, 0.35)
        c.save()
        c.translate(730, 790)
        c.scale(k, k)
        c.rotate(3)
        box(c, -250, -290, 500, 600, PAPER, 16)
        text(c, "REVIEW", 0, -220, 80, INK, 1, "cap")
        for i in range(5):
            q = pop(t, self.at("review", "praising") - 0.1 + 0.1 * i, 0.25)
            pts = [((46 if j % 2 == 0 else 19) * q * math.sin(j * PI / 5), -(46 if j % 2 == 0 else 19) * q * math.cos(j * PI / 5)) for j in range(10)]
            c.drawPath(path([(-176 + 88 * i + a, -100 + b) for a, b in pts]), fill(0xF2A900))
        text(c, "“What a", 0, 10, 62, INK, ease(t, self.at("review", "praising"), 0.2), "cap")
        text(c, "great report!”", 0, 84, 62, INK, ease(t, self.at("review", "praising"), 0.2), "cap")
        text(c, "by Anonymous", 0, 210, 56, 0x5B6480, 1 - ease(t, n3, 0.1), "cap")
        text(c, "Isaac Newton", 0, 210, 60, 0xC1272D, ease(t, n3, 0.15), "cap")
        c.restore()
        figure(c, 270, 1230, 1.3, "newton", 14, 14, 0.6, "smug", t=t, disguise=pop(t, rev + 0.15, 0.35) * (1 - ease(t, n3 + 0.05, 0.25)))
        label(c, "ISAAC NEWTON", MID, 385, 104, RED, 1, un)
        label(c, "(again)", 240, 500, 64, CREAM, 1, pop(t, n3 + 0.35, 0.3))
        text(c, "(the words are ours, but he did write one)", MID, 1320, 40, CREAM, 0.8 * ease(t, self.at("review", "praising") + 0.3, 0.3))

    def grave(self, c, t):
        S = self.S
        c.drawRect(skia.Rect.MakeLTRB(-120, -100, 1200, 1370), fill(INK, 0.35))
        for i in range(60):
            u = (t * 1.1 + i * 0.618) % 1
            x = (i * 197) % 1200 - 40 - 60 * u
            y = -40 + 1200 * u
            c.drawLine(x, y, x - 8, y + 44, pen(0x8CB4FF, 5, 0.45))
        floor(c, 1130, 0x2C4B45)
        r = ease(t, S["died"], 0.5)
        p = skia.Path()
        p.addRoundRect(skia.Rect.MakeXYWH(200, lerp(1150, 610, r), 380, 560), 180, 180)
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(0, 0, 1080, 1140))
        c.drawPath(p, fill(STONE))
        c.drawPath(p, pen(INK, 9))
        text(c, "LEIBNIZ", 390, lerp(1300, 800, r), 66, INK, 1, "cap")
        text(c, "1646–1716", 390, lerp(1360, 880, r), 50, INK)
        ess(c, 390, lerp(1500, 1000, r), 62, 20, 1, INK, 9)
        c.restore()
        m = ease(t, self.at("died", "and") - 0.1, 1.6)
        figure(c, lerp(1250, 790, m), 1150, 1.1, "secretary", 14, 150, -0.7, "sad", t=t)
        ux = lerp(1250, 790, m)
        c.drawLine(ux + 165, 790, ux + 150, 500, pen(INK, 12))
        ux += 110
        dome = skia.Path()
        dome.moveTo(ux - 170, 600)
        dome.quadTo(ux + 40, 340, ux + 250, 600)
        for i in range(3):
            x = ux + 250 - 140 * i
            dome.quadTo(x - 70, 560, x - 140, 600)
        c.drawPath(dome, fill(0x3A3F5E))
        c.drawPath(dome, pen(INK, 8))
        text(c, "only 1 mourner", MID, 240, 84, CREAM, ease(t, self.at("died", "mourner"), 0.3), "cap")

    # -------------------------------------------------------------- the verdict
    def summit(self, c, t):
        """One mountain, two paths."""
        S = self.S
        top = (MID, 560)
        p = path([(-60, 1370), (top[0] - 60, top[1]), (top[0] + 60, top[1]), (1140, 1370)])
        c.drawPath(p, fill(0x3A5A9E))
        c.drawPath(p, pen(INK, 9))
        cap = path([(MID - 60, 560), (MID + 60, 560), (MID + 150, 690), (MID + 80, 670), (MID + 30, 730), (MID - 40, 670), (MID - 90, 725), (MID - 150, 690)])
        c.drawPath(cap, fill(CREAM))
        u = ease(t, S["own"] + 0.2, self.E["own"] - S["own"])
        fst = t > S["first"] - 0.1
        for sg, col, who, lag in ((-1, RED, "newton", 1.12), (1, MINT, "leibniz", 1.0)):
            pts = []
            for q in np.linspace(0, 1, 60):
                spread = lerp(470, 74, q)
                pts.append((MID + sg * (spread + 46 * math.sin(q * 15) * (1 - q)), lerp(1300, 566, q)))
            m = min(59, int(59 * min(1, u * lag)))
            c.drawPath(path(pts, False), pen(CREAM, 7, 0.35, (3, 18)))
            if m > 1:
                c.drawPath(path(pts[:m + 1], False), pen(col, 13))
            x, y = pts[m]
            hop = abs(wob(t, 12, sg)) * 14 if m < 59 else 0
            wave_ = 150 if m >= 59 else 40 + 30 * wob(t, 12)
            figure(c, x + sg * 26 * (m >= 59), y - hop, 0.62, who, wave_ if sg < 0 else 12, wave_ if sg > 0 else 12, -sg * 0.6, "ok", t=t)
        q = pop(t, S["own"] + 0.1, 0.4)
        c.drawLine(MID, 565, MID, 170, pen(CREAM, 11))
        flag = [(MID, 170)] + [(MID + 270 * v, 170 + 12 * math.sin(v * 7 - t * 6) * v) for v in np.linspace(0, 1, 14)]
        flag += [(MID + 270 * v, 270 + 12 * math.sin(v * 7 - t * 6) * v) for v in np.linspace(1, 0, 14)]
        c.drawPath(path(flag), fill(YEL))
        c.drawPath(path(flag), pen(INK, 7))
        text(c, "CALCULUS", MID + 136, 222, 44, INK, 1, "cap")
        if fst:
            for sg, w, s1, s2, col in ((-1, self.at("first", "first"), "FOUND IT", "about 1666", RED), (1, self.at("first", "published"), "PUBLISHED IT", "1684", MINT)):
                k = pop(t, w, 0.35)
                x = MID + sg * 295
                if k > 0:
                    c.save()
                    c.translate(x, 1010)
                    c.scale(k, k)
                    c.drawPath(path([(-50, -190), (-16, -190), (24, -60), (-16, -60)]), fill(col))
                    c.drawPath(path([(50, -190), (16, -190), (-24, -60), (16, -60)]), fill(mix(col, INK, 0.25)))
                    c.drawCircle(0, 0, 92, fill(YEL))
                    c.drawCircle(0, 0, 92, pen(INK, 9))
                    text(c, "1st", 0, 0, 78, INK, 1, "cap")
                    label(c, s1, 0, 148, 60, CREAM)
                    label(c, s2, 0, 220, 50, col)
                    c.restore()

    def symbols(self, c, t):
        S = self.S
        w = self.at("won", "symbols")
        grow_ = pop(t, w - 0.1, 0.45)
        for i in range(16):
            an = i * PI / 8 + t * 0.3
            c.drawPath(path([(MID, 560), (MID + 900 * math.cos(an), 560 + 900 * math.sin(an)), (MID + 900 * math.cos(an + 0.2), 560 + 900 * math.sin(an + 0.2))]), fill(YEL, 0.07 * min(1, grow_)))
        k = lerp(0.6, 1, grow_)
        ess(c, 350, 460, 250 * k, 88 * k, 1, INK, 66)
        ess(c, 350, 460, 250 * k, 88 * k, 1, MINT, 46)
        frac(c, [("dy", MINT)], [("dx", MINT)], 700, 460, 195, 1, k)
        floor(c, 1230, 0x26407A)
        figure(c, 760, 1230, 1.0, "leibniz", 150 + 14 * wob(t, 9), 150 - 14 * wob(t, 9), 0, "ok", t=t, talk=False)
        figure(c, 260, 1230, 1.0, "newton", 12, 12, 0.5, "sad" if t > w else "ok", t=t)
        q = ease(t, w + 0.3, 0.3)
        # Newton's dots do live on, in physics
        eq(c, [("x", RED)], 480, 1105, 120, q)
        c.drawCircle(484, 1046, 9, fill(RED, q))
        text(c, "(physics still uses", 530, 1282, 38, CREAM, q)
        text(c, "Newton's dot)", 530, 1326, 38, CREAM, q)

    def today(self, c, t):
        S = self.S
        r, w, g = self.at("use", "rockets") - 0.15, self.at("use", "weather") - 0.15, self.at("use", "video") - 0.15
        k0 = ease(t, S["use"] - 0.1, 0.4) * (1 - ease(t, r - 0.1, 0.2))
        if k0 > 0:
            figure(c, 340, 1200, 1.4, "newton", 12, 86, 0.6, t=t)
            figure(c, 740, 1200, 1.4, "leibniz", 86, 12, -0.6, t=t)
            label(c, "+", MID, 430, 200, YEL, k0)
            c.drawCircle(MID, 870, 42, fill(SKIN))
            c.drawCircle(MID, 870, 42, pen(INK, 7))
        if t < r - 0.05:
            return
        if t < w:                                                 # a rocket, with its real slope drawn on
            u = (t - r) / (w - r)
            for i in range(40):
                c.drawCircle((i * 271) % 1080, (i * 463) % 1200 + 90, 3 + i % 3, fill(CREAM, 0.7))

            def Y(x):
                return 1180 - 900 * x ** 2
            pts = [(140 + 760 * v, Y(v)) for v in np.linspace(0, max(0.02, u * 0.95), 50)]
            c.drawPath(path(pts, False), pen(YEL, 12))
            x, y = pts[-1]
            v = max(0.02, u * 0.95)
            sl = math.degrees(math.atan2(1800 * v, 760))
            c.save()
            c.translate(x, y)
            c.rotate(90 - sl)
            c.scale(1.25, 1.25)
            fl = 80 + 26 * wob(t, 40)
            c.drawPath(path([(-26, 70), (26, 70), (0, 70 + fl)]), fill(0xFF9F1C))
            c.drawPath(path([(-13, 70), (13, 70), (0, 70 + fl * 0.6)]), fill(CREAM))
            for sg in (-1, 1):
                c.drawPath(path([(sg * 30, 10), (sg * 74, 78), (sg * 30, 66)]), fill(RED))
                c.drawPath(path([(sg * 30, 10), (sg * 74, 78), (sg * 30, 66)]), pen(INK, 6))
            b = skia.Path()
            b.moveTo(0, -130)
            b.quadTo(44, -70, 38, 72)
            b.lineTo(-38, 72)
            b.quadTo(-44, -70, 0, -130)
            c.drawPath(b, fill(CREAM))
            c.drawPath(b, pen(INK, 7))
            c.drawCircle(0, -30, 18, fill(0x6FB7FF))
            c.drawCircle(0, -30, 18, pen(INK, 6))
            c.restore()
            label(c, "speed = dy/dt", 380, 300, 74, MINT)
        elif t < g:                                               # an air map turning round a low
            box(c, 90, 220, 900, 900, 0x17306B, 40)
            c.save()
            c.clipRect(skia.Rect.MakeXYWH(96, 226, 888, 888))
            for i in range(9):
                for j in range(9):
                    x, y = 145 + 99 * i, 275 + 99 * j
                    dx, dy = x - MID - 60 * wob(t, 0.9), y - 670
                    d = math.hypot(dx, dy) + 1
                    v = 74 * math.exp(-((d - 210) / 260) ** 2) + 14
                    ux, uy = (dy - 0.35 * dx) / d, (-dx - 0.35 * dy) / d
                    q = 0.55 + 0.45 * wob(t, 6, d / 60)
                    col = mix(0x6FB7FF, RED, min(1, v / 88))
                    arrow(c, x - ux * v / 2, y - uy * v / 2, x + ux * v / 2, y + uy * v / 2, col, 9, 0.45 + 0.55 * q)
            c.restore()
            label(c, "LOW", MID + 60 * wob(t, 0.9), 670, 84, YEL)
        else:                                                     # a jump is a parabola
            floor(c, 1100, GRASS)
            for i in range(12):
                box(c, -40 + 100 * i, 1100, 96, 90, 0xB9723C, 6)
            for x, h in ((420, 130), (700, 230)):
                box(c, x, 1100 - h, 130, h, GRASS, 8)
                box(c, x - 14, 1100 - h, 158, 52, mix(GRASS, CREAM, 0.25), 8)
            u = ((t - g) / 1.05)
            n = int(u) % 2
            u = u % 1
            x = lerp(120, 485, u) if n == 0 else lerp(485, 765, u)
            b0, b1 = (1100, 970) if n == 0 else (970, 870)
            y = lerp(b0, b1, u) - 4 * 330 * u * (1 - u)
            for v in np.linspace(0, 1, 14):
                xx = lerp(120, 485, v) if n == 0 else lerp(485, 765, v)
                c.drawCircle(xx, lerp(b0, b1, v) - 4 * 330 * v * (1 - v) - 90, 9, fill(YEL, 0.9))
            figure(c, x, y, 0.5, "newton" if n == 0 else "leibniz", 120, 120, 0.4, "ok", t=t)
            for i in range(3):
                xx = 250 + 280 * i
                c.drawOval(skia.Rect.MakeXYWH(xx - 32 * abs(wob(t, 5, i)), 430, 64 * abs(wob(t, 5, i)) + 2, 72), fill(YEL))
            label(c, "SCORE 1684", 330, 240, 74, CREAM)

    # -------------------------------------------------------------- sound
    def sound(self, out):
        n = int(self.dur * SR)
        vo, fx, music = (np.zeros(n + 5 * SR, np.float32) for _ in range(3))
        S, at = self.S, self.at
        rng = np.random.default_rng(4)

        def add(buf, t, s, g):
            i = max(0, int(t * SR))
            s = s[:len(buf) - i]
            buf[i:i + len(s)] += s * g

        def tone(f, d, decay, shape=(1, 0.35, 0.12), bend=0.0):
            u = np.arange(int(d * SR)) / SR
            ph = f * (u + bend * u * u)
            s = sum(g * np.sin(2 * PI * (k + 1) * ph) * np.exp(-decay * (1 + 0.5 * k) * u) for k, g in enumerate(shape))
            return (s * np.minimum(1, u / 0.003) * np.minimum(1, (d - u) / 0.02)).astype(np.float32)

        def noise(d, lo, hi):
            m = int(d * SR)
            sp = np.fft.rfft(rng.normal(0, 1, m))
            fr = np.fft.rfftfreq(m, 1 / SR)
            s = np.fft.irfft(sp * np.exp(-((np.log2(np.maximum(fr, 1)) - np.log2(math.sqrt(lo * hi))) / np.log2(hi / lo)) ** 2 * 2), m)
            s *= np.sin(PI * np.linspace(0, 1, m)) ** 2
            return (s / np.abs(s).max()).astype(np.float32)

        def thud(f=70):
            u = np.arange(int(0.6 * SR)) / SR
            return (np.sin(2 * PI * f * (u + 0.03 * (1 - np.exp(-u * 30)))) * np.exp(-u * 9)).astype(np.float32)

        for sid, s in self.clips.items():
            add(vo, S[sid], s / np.sqrt(np.mean(s ** 2)) * 0.12, 1)
        scale = [0, 2, 4, 7, 9]

        def note(k):
            return 261.6 * 2 ** ((scale[k % 5] + 12 * (k // 5)) / 12)
        for sid, _ in self.scenes[1:]:
            add(fx, S[sid] - 0.4, noise(0.5, 300, 2500), 0.16)
        pops = [[0.05, at("vs", "newton"), at("vs", "versus"), at("vs", "leibniz")], [at("fall", "drop")],
                [at("freeze", "distance"), at("freeze", "seconds"), at("zero", "makes")], [at("think", "twenty"), at("think", "change")],
                [S["square"], at("grow", "grow"), S["strips"], at("strips", "corner"), at("twox", "two"), S["deriv"]],
                [S["nope"], S["nope"] + 0.55], [at("paris", "paris"), at("paris", "magnificent")],
                [at("slice", "sliced") + 0.09 * i for i in range(6)], [S["thin"], at("thin", "and"), at("thin", "thinner", 1) + 0.25, at("thin", "gaps") + 0.1, at("add", "up")],
                [at("ess", "sum"), at("ess", "letter"), S["integral"], S["integral"] + 0.4], [S["magic"], S["magic"] + 0.12, at("opp", "opposites")],
                [S["undo"], S["undo"] + 0.3, at("undo", "other"), at("undo", "calculus")], [at("letter", "secret") + 0.045 * i for i in range(16)],
                [at("pub", "eight"), at("pub", "published")], [at("review", "praising") - 0.1 + 0.1 * i for i in range(5)],
                [at("first", "first"), at("first", "published")], [at("won", "symbols")], [S["end"], at("end", "side")]]
        for g in pops:
            for k, t in enumerate(g):
                add(fx, t, tone(note(5 + k % 10), 0.5, 9), 0.17)
        for t in (0.45, at("vs", "versus"), at("fall", "drop") + 1.55, at("myth", "myth"), at("plague", "shut"), S["nope"] + 0.5, S["dont"],
                  at("undo", "calculus"), at("thief", "thief"), at("pres", "isaac"), at("report", "isaac"), at("review", "isaac")):
            add(fx, t, thud(), 0.42)
        add(fx, at("myth", "land") - 0.05, tone(300, 0.35, 10, (1, 0.5), 1.8), 0.3)              # boing
        add(fx, S["freeze"] - 0.05, tone(2100, 0.9, 6, (1, 0.6, 0.5)), 0.12)
        add(fx, at("ess", "stretched") - 0.35, tone(180, 1.0, 1.5, (1, 0.5, 0.3), 0.7), 0.16)       # stretching
        add(fx, at("busy", "pushing"), tone(500, 0.9, 2, (1, 0.2), -0.35), 0.12)
        for s in ("pres", "report", "review"):                    # ta-da
            for k, sm in enumerate((0, 4, 7, 12)):
                add(fx, at(s, "isaac") + (0.0 if k < 3 else 0.14), tone(392 * 2 ** (sm / 12), 0.7, 5, (1, 0.7, 0.5, 0.3)), 0.08)
        for i in range(38):                                       # the years tick by
            u = (i + 0.5) / 38
            v = 0.5 - math.sin(math.asin(1 - 2 * u) / 3)
            add(fx, S["hid"] + 0.7 + v * (self.E["hid"] - S["hid"] - 0.5), tone(1500, 0.05, 60), 0.09)
        for i in range(16):
            add(fx, S["code"] + 0.4 + i * (self.E["code"] - S["code"] - 0.6) / 16, tone(1200, 0.05, 60), 0.07)
        add(fx, S["died"] - 0.2, noise(S["own"] - S["died"], 1500, 7000), 0.05)                    # rain
        add(fx, at("use", "rockets") - 0.15, noise(1.3, 80, 900), 0.28)
        add(fx, at("use", "weather") - 0.1, noise(1.4, 400, 2500), 0.12)
        for k in range(2):
            add(fx, at("use", "video") - 0.15 + 1.05 * k, tone(330, 0.3, 4, (1, 0, 0.33, 0, 0.2), 1.6), 0.12)
        # a harpsichord-ish tune to suit the wigs: a walking pattern over an old-fashioned chord run
        beat, k, t = 0.25, 0, 0.0
        gay = [(0, 4, 7, 12), (7, 11, 14, 19), (9, 12, 16, 21), (4, 7, 11, 16), (5, 9, 12, 17), (0, 4, 7, 12), (5, 9, 12, 17), (7, 11, 14, 19)]
        sly = [(9, 12, 16, 21), (4, 8, 11, 16), (9, 12, 16, 21), (2, 5, 9, 14)]
        pat = [0, 2, 1, 2, 3, 2, 1, 2]
        while t < self.dur - 0.8:
            sad = S["died"] - 0.3 <= t < S["own"] - 0.3
            sneaky = S["tell"] - 0.2 < t < S["paris"] - 0.3 or S["letter"] - 0.2 < t < S["died"] - 0.3
            ch = sly[(k // 8) % 4] if sneaky or sad else gay[(k // 8) % 8]
            semi = ch[pat[k % 8]] - 12
            stop = at("pres", "president") + 0.4 < t < at("pres", "isaac") or S["dont"] - 0.1 < t < S["paris"] - 0.4
            if not stop and (not sad or k % 4 == 0):
                add(music, t, tone(261.6 * 2 ** (semi / 12), 0.7, 5.5, (1, 0.7, 0.45, 0.3, 0.18)), 0.034)
                if k % 4 == 0:
                    add(music, t, tone(130.8 * 2 ** ((ch[0] - (12 if ch[0] > 6 else 0)) / 12), 1.0, 3, (1, 0.4, 0.15)), 0.06)
            k, t = k + 1, t + beat
        env = np.convolve((np.abs(vo) > 0.02).astype(np.float32)[::100], np.ones(60) / 60, "same")
        duck = 1 - 0.45 * np.clip(np.repeat(env, 100)[:len(vo)] * 2, 0, 1)
        mixd = np.tanh(vo + fx * 0.7 + music * duck)[:n]
        mixd[-SR // 2:] *= np.linspace(1, 0, SR // 2)
        with wave.open(out, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((mixd * 0.9 * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    V.SCRIPT, V.Film = SCRIPT, Film
    V.main()
