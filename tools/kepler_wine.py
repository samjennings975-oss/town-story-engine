"""Kepler's wedding wine: how a stick in a barrel became a maths book. A 1080x1920, 60 fps Short.

How to run it: see tools/short_kit.py. Sam approved the words, so keep them as they are.
The jokes, the "WHAT?" and the sulking are made up. The rest was checked against:
  the wedding (1613, Susanne Reuttinger) and the stick   mathshistory.st-andrews.ac.uk/Strick/kepler.pdf
  stick, slices, flat top, Austrian barrels, 1615 title   maa.org/book/export/html/117621
Maths, from the second one: the barrel is a cylinder, h long and 2r across, lying on its side. The stick goes from the hole
in the middle of the top to the far bottom corner, so d^2 = (h/2)^2 + (2r)^2, and for a fixed d the wine is
V = pi/4 (d^2 h - h^3/4), which is most at h = 2d/sqrt(3). Every barrel, stick, glass and curve here is drawn from that.
"""
import math
import os
import sys

import skia

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import short_kit as K
from archimedes_pi import box, label, path
from newton_leibniz import SKIN, WOOD, bubble, ess, figure, hand, stamp
from pendulum_video import ARM, CREAM, INK, MID, NIGHT, PI, arrow, ease, fill, font, lerp, mix, pen, pop, text

YEL, RED, MINT, LILAC = ARM
WINE, IRON, PAPER, STONE = 0xA3213F, 0x59627F, 0xFFF6DF, 0x8C93A8
BEST = 2 / math.sqrt(3)                                           # the best length, for a stick of length 1
AUSTRIAN = 1.2                                                    # the sources say "peculiarly close" to the best; how close is my drawing


def across(h):
    return math.sqrt(max(0.0, 1 - h * h / 4))


def wine(h):
    """How full a barrel of length h gets, for a stick of length 1, without the pi/4."""
    return h * (1 - h * h / 4)


def share(h):
    return wine(h) / wine(BEST)


FAT, SKINNY = 1.0, 1.9                                            # wine(FAT) is 4 times wine(SKINNY): 8 glasses against 2


# ------------------------------------------------------------------ things
def rect(x, y, w, h):
    return skia.Rect.MakeXYWH(x, y, w, h)


def cask(c, x, y, w, h, see=0.0, full=1.0, th=16):
    """A barrel on its side round (x, y); w and h are the space inside. see = 1 shows the wine, full is how much is left."""
    b = 0.05 * h + 8
    a, e, top, bot = x - w / 2 - th, x + w / 2 + th, y - h / 2 - th, y + h / 2 + th
    p = skia.Path()
    p.moveTo(a, top)
    p.quadTo(x, top - 2 * b, e, top)
    p.lineTo(e, bot)
    p.quadTo(x, bot + 2 * b, a, bot)
    p.close()
    c.save()
    c.clipPath(p, skia.ClipOp.kIntersect, True)
    c.drawPaint(fill(0xB87A44))
    n = max(4, int(h / 46))
    for i in range(1, n):
        u = 2 * i / n - 1
        q = skia.Path()
        yy = y + u * (h / 2 + th)
        q.moveTo(a, yy)
        q.quadTo(x, yy + 2 * b * u, e, yy)
        c.drawPath(q, pen(0x7C4C28, 5))
    for u in (-0.94, -0.56, 0.56, 0.94):
        hw = min(26, w * 0.1)
        c.drawRect(rect(x + u * w / 2 - hw / 2, top - 2 * b, hw, bot - top + 4 * b), fill(IRON))
        for k in (-1, 1):
            c.drawLine(x + u * w / 2 + k * hw / 2, top - 2 * b, x + u * w / 2 + k * hw / 2, bot + 2 * b, pen(INK, 4))
    c.restore()
    if see > 0.01:
        r = rect(x - w / 2, y - h / 2, w, h)
        c.drawRect(r, fill(0x2B1420, see))
        lv = h * full
        c.drawRect(rect(x - w / 2, y + h / 2 - lv, w, lv), fill(WINE, see))
        if full > 0.02:
            c.drawRect(rect(x - w / 2, y + h / 2 - lv, w, min(9, lv)), fill(0xE0557A, see))
        c.drawRect(r, pen(INK, 5, see))
    c.drawPath(p, pen(INK, 8))
    c.drawRoundRect(rect(x - 17, top - b - 12, 34, th + b + 14), 6, 6, fill(INK))


def end_on(c, x, y, r):
    """A barrel seen from its round end."""
    c.drawCircle(x, y, r, fill(IRON))
    c.drawCircle(x, y, r, pen(INK, 7))
    c.drawCircle(x, y, r * 0.84, fill(0xB87A44))
    for i in (-2, -1, 0, 1, 2):
        q = r * 0.84 * math.sqrt(1 - (i * 0.36) ** 2)
        c.drawLine(x + i * 0.3 * r, y - q, x + i * 0.3 * r, y + q, pen(0x7C4C28, 5))
    c.drawCircle(x, y, r * 0.84, pen(INK, 5))


def rod(c, x0, y0, x1, y1, out=0.0, k=1.0, wd=15, ticks=8):
    """The stick: its tip is at (x1, y1), the first k of the way from (x0, y0) glows, and it sticks out by out pixels."""
    d = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    c.drawLine(x0 - ux * out, y0 - uy * out, x1, y1, pen(INK, wd + 11))
    c.drawLine(x0 - ux * out, y0 - uy * out, x1, y1, pen(0xE3B877, wd))
    if k > 0.01:
        c.drawLine(x1 - ux * d * k, y1 - uy * d * k, x1, y1, pen(YEL, wd))
    for i in range(1, ticks):
        px, py = x0 + (x1 - x0) * i / ticks, y0 + (y1 - y0) * i / ticks
        c.drawLine(px - uy * wd * 0.45, py + ux * wd * 0.45, px + uy * wd * 0.45, py - ux * wd * 0.45, pen(INK, 4))


def gauged(c, x, y, h, d, see=1.0, full=1.0, stick=1.0, out=60):
    """A barrel of length h (times d pixels) with the stick in it, all to scale."""
    w, q = h * d, across(h) * d
    cask(c, x, y, w, q, see, full)
    if stick > 0.01:
        rod(c, x, y - q / 2, x + w / 2, y + q / 2, out, stick)


def glass(c, x, y, s, full=1.0, tilt=0.0):
    """A wine glass standing on (x, y), 130 tall at s = 1."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rotate(tilt)
    c.drawLine(0, -8, 0, -60, pen(CREAM, 8))
    c.drawLine(-24, -4, 24, -4, pen(CREAM, 8))
    bowl = skia.Path()
    bowl.moveTo(-32, -130)
    bowl.cubicTo(-36, -78, -24, -58, 0, -58)
    bowl.cubicTo(24, -58, 36, -78, 32, -130)
    bowl.close()
    c.drawPath(bowl, fill(0xFFFFFF, 0.16))
    if full > 0.01:
        c.save()
        c.clipPath(bowl, skia.ClipOp.kIntersect, True)
        c.drawRect(rect(-40, -58 - 60 * full, 80, 62), fill(0xC72C50))
        c.restore()
    c.drawPath(bowl, pen(CREAM, 6))
    c.restore()


def rays(c, x, y, r, t, col=YEL, a=0.16):
    for i in range(12):
        q = i * PI / 6 + t * 0.35
        c.drawPath(path([(x, y), (x + r * math.cos(q), y + r * math.sin(q)), (x + r * math.cos(q + 0.24), y + r * math.sin(q + 0.24))]), fill(col, a))


def tag(c, s, x, y, k, size=64, rot=0.0, col=YEL):
    """A price tag on a string."""
    if k < 0.01:
        return
    f = font("cap", size)
    w = f.measureText(s) + 90
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(k, k)
    p = path([(-w / 2, 0), (-w / 2 + 44, -size * 0.8), (w / 2, -size * 0.8), (w / 2, size * 0.8), (-w / 2 + 44, size * 0.8)])
    c.drawPath(p, fill(col))
    c.drawPath(p, pen(INK, 8))
    c.drawCircle(-w / 2 + 36, 0, 10, fill(INK))
    text(c, s, 22, 0, size, INK, 1, "cap")
    c.restore()


def book(c, x, y, s, rot=0.0, lines=("NOVA", "STEREOMETRIA", "DOLIORUM", "VINARIORUM"), foot="1615"):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    box(c, -268, -346, 560, 716, 0x5A1F2C, 14)
    box(c, -262, -340, 540, 700, PAPER, 8)
    box(c, -280, -360, 540, 700, 0x8C2F3F, 14)
    c.drawRoundRect(rect(-250, -330, 480, 640), 10, 10, pen(YEL, 7))
    c.drawRect(rect(-280, -360, 34, 700), fill(0x5A1F2C))
    for i, q in enumerate(lines):
        f = font("cap", 80)
        text(c, q, -8, -250 + 82 * i, min(66, 80 * 420 / f.measureText(q)), CREAM, 1, "cap")
    c.save()
    c.translate(-10, 130)
    c.scale(0.62, 0.62)
    cask(c, 0, 0, 250, 170)
    c.restore()
    text(c, foot, -10, 262, 62, YEL, 1, "cap")
    c.restore()


def note(c, x, y, s, col, a=1.0):
    c.drawOval(rect(x - 17 * s, y - 12 * s, 34 * s, 25 * s), fill(col, a))
    c.drawLine(x + 14 * s, y, x + 14 * s, y - 66 * s, pen(col, 7 * s, a))
    c.drawLine(x + 14 * s, y - 66 * s, x + 38 * s, y - 48 * s, pen(col, 9 * s, a))


# ------------------------------------------------------------------ people
LOOKS = {                                                         # coat, trim, hair
    "kepler": (0x7A4FB0, YEL, 0x3B2A24), "merchant": (0x2F8F6B, 0xE9D9B4, 0xB5562B), "susanna": (0xF2F0F7, RED, 0xC98B3A),
    "anna": (0xE0705C, YEL, 0x4A2E22), "otto": (0x3E7CC9, CREAM, 0xD9A441), "greta": (0x49B79A, CREAM, 0xA5482C), "hans": (0xD99A2B, CREAM, 0x2E2522)}
DRESS = ("susanna", "anna", "greta")


def folk(c, x, y, s, who, la=8, ra=8, look=0.0, mood="ok", t=0.0, face=1, folded=False, tap=0.0, lean=0.0, steam=0.0, talk=False):
    """People of 1613, the same size as newton_leibniz.figure, so hand() finds their hands. tap lifts the right foot."""
    coat, trim, hair = LOOKS[who]
    c.save()
    c.translate(x, y)
    c.scale(s * face, s)
    c.rotate(lean)
    for k in (-1, 1):
        c.save()
        if k == 1 and tap:
            c.translate(10, 0)
            c.rotate(-22 * tap)
            c.translate(-10, 0)
        box(c, k * 34 - 34, -24, 72, 24, 0x2A2F45 if who != "susanna" else RED, 6)
        if who not in DRESS:
            box(c, k * 36 - 24, -64, 48, 44, CREAM, 4)
            box(c, k * 36 - 34, -114, 68, 60, mix(coat, INK, 0.35), 16)
        c.restore()
    c.save()
    c.translate(0, -276)
    c.rotate(look * 8)
    if who in DRESS:                                              # long hair behind the shoulders
        box(c, -74, -122, 148, 172, hair, 46)
    c.restore()
    arms = [(-1, la), (1, ra)]
    if not folded:
        for side, ang in arms:
            c.save()
            c.translate(side * 86, -254)
            c.rotate(-side * ang)
            box(c, -22, 78, 44, 56, SKIN, 14)
            box(c, -28, 72, 56, 24, CREAM, 8)
            box(c, -30, -18, 60, 98, coat, 18)
            c.restore()
    if who in DRESS:
        p = skia.Path()
        p.moveTo(-66, -270)
        p.lineTo(66, -270)
        p.lineTo(58, -190)
        p.quadTo(104, -110, 122, -26)
        p.quadTo(0, 0, -122, -26)
        p.quadTo(-104, -110, -58, -190)
        p.close()
        c.drawPath(p, fill(coat))
        c.drawPath(p, pen(INK, 6))
        c.drawLine(-58, -190, 58, -190, pen(trim, 14))
        for k in (-1, 0, 1):
            c.drawLine(k * 24, -176, k * 62, -34, pen(mix(coat, INK, 0.2), 5))
    else:
        box(c, -78, -276, 156, 178, coat, 12)
        for i in range(4):
            c.drawCircle(0, -218 + 32 * i, 7, fill(trim))
        if who == "merchant":
            box(c, -56, -206, 112, 128, trim, 10)
        else:
            c.drawLine(-74, -112, 74, -112, pen(mix(coat, INK, 0.5), 14))
    if folded:
        for side, yy in ((1, -176), (-1, -204)):
            c.save()
            c.translate(side * 84, -240)
            box(c, -28, -14, 54, 78, coat, 18)
            c.restore()
            box(c, -86 if side == -1 else -62, yy, 148, 44, coat, 18)
            box(c, 48 if side == -1 else -94, yy + 1, 44, 42, SKIN, 14)
    if who in ("kepler", "otto", "susanna", "hans"):             # a frilly collar
        for i in range(9):
            c.drawCircle(-72 + 18 * i, -270 + 8 * math.sin(i * PI / 8), 18, pen(INK, 5))
        for i in range(9):
            c.drawCircle(-72 + 18 * i, -270 + 8 * math.sin(i * PI / 8), 17, fill(0xFFFFFF if i % 2 else 0xE4E7F2))
    c.translate(0, -276)
    c.rotate(look * 8)
    box(c, -58, -116, 116, 114, SKIN, 26)
    ex = look * 7
    p = skia.Path()                                               # fringe
    p.addRoundRect(rect(-62, -126, 124, 42 if who != "hans" else 26), 20, 20)
    c.drawPath(p, fill(hair))
    c.drawPath(p, pen(INK, 5))
    if who in ("kepler", "merchant", "hans"):
        for k in (-1, 1):
            c.drawRect(rect(k * 57 - 7, -104, 14, 50), fill(hair))
    if who == "kepler":                                           # pointed beard
        p = path([(-34, -20), (34, -20), (14, 22), (0, 40), (-14, 22)])
        c.drawPath(p, fill(hair))
        c.drawPath(p, pen(INK, 5))
    if who == "merchant":                                         # floppy hat with a feather
        c.drawOval(rect(-96, -132, 192, 34), fill(0x8C2F3F))
        c.drawOval(rect(-96, -132, 192, 34), pen(INK, 6))
        p = skia.Path()
        p.moveTo(-60, -118)
        p.cubicTo(-78, -200, 40, -204, 62, -118)
        p.close()
        c.drawPath(p, fill(0x8C2F3F))
        c.drawPath(p, pen(INK, 6))
        c.drawLine(34, -132, 104, -196, pen(INK, 20))
        c.drawLine(34, -132, 104, -196, pen(CREAM, 11))
    if who in DRESS:
        for i in range(5):                                        # flowers
            c.drawCircle(-50 + 25 * i, -122 - 9 * math.sin(i * PI / 4), 13, fill(INK))
            c.drawCircle(-50 + 25 * i, -122 - 9 * math.sin(i * PI / 4), 10, fill((RED, CREAM, YEL)[i % 3]))
    blink = (t * 0.37 + x * 0.0013) % 1 > 0.965
    for k in (-1, 1):
        if blink or mood == "smug":
            c.drawLine(k * 24 - 9 + ex, -60, k * 24 + 9 + ex, -60, pen(INK, 7))
        elif mood == "shock":
            c.drawCircle(k * 24 + ex, -60, 17, fill(0xFFFFFF))
            c.drawCircle(k * 24 + ex, -60, 17, pen(INK, 4))
            c.drawCircle(k * 24 + ex, -60, 7, fill(INK))
        else:
            c.drawCircle(k * 24 + ex, -58, 8, fill(INK))
        up, dn = {"angry": (-86, -70), "sad": (-76, -86), "shock": (-92, -96), "smug": (-84, -78)}.get(mood, (-80, -82))
        c.drawLine(k * 40 + ex, up, k * 11 + ex, dn, pen(mix(hair, INK, 0.4), 8))
    if mood == "shock" or (talk and math.sin(t * 22) > 0):
        c.drawOval(rect(-13 + ex, -34, 26, 24), fill(0x7A2230))
        c.drawOval(rect(-13 + ex, -34, 26, 24), pen(INK, 5))
    elif mood in ("sad", "angry"):
        c.drawArc(rect(-15 + ex, -26, 30, 20), 200, 140, False, pen(CREAM if who == "kepler" else INK, 6))
    else:
        c.drawArc(rect(-19 + ex, -42, 38, 28), 15, 150, False, pen(CREAM if who == "kepler" and mood != "smug" else INK, 6))
    if who in ("kepler", "merchant", "otto") and mood != "shock":
        for k in (-1, 1):
            q = skia.Path()
            q.moveTo(ex, -40)
            q.quadTo(k * 24 + ex, -46, k * (42 if who == "merchant" else 32) + ex, -30 - (8 if who == "merchant" else 0))
            c.drawPath(q, pen(hair, 11))
    if steam > 0.01:
        for k in (-1, 1):
            for i in range(3):
                u = (t * 1.3 + i / 3) % 1
                c.drawCircle(k * (70 + 70 * u), -70 - 46 * u, 10 + 16 * u, fill(0xFFFFFF, 0.75 * (1 - u) * steam))
    c.restore()


# ------------------------------------------------------------------ places
def ground(c, y, col):
    c.drawRect(rect(-400, y, 1900, 1372 - y), fill(col))
    c.drawLine(-400, y, 1500, y, pen(mix(col, INK, 0.5), 8))


def hall(c, t):
    """The wedding: windows, bunting, candles."""
    c.drawRect(rect(-400, 0, 1900, 1100), fill(0x5B2E4E))
    for i in range(-2, 9):
        c.drawRect(rect(i * 180, 0, 90, 1100), fill(0x64355A))
    for x in (60, 430, 800):
        p = skia.Path()
        p.addRoundRect(rect(x, 420, 200, 380), 100, 100)
        c.drawPath(p, fill(0x1B2A5E))
        for i in range(4):
            c.drawCircle(x + 45 + (i * 67) % 120, 500 + (i * 113) % 230, 4 + i % 2 * 2, fill(CREAM))
        c.drawPath(p, pen(0x2F1830, 14))
        c.drawLine(x + 100, 424, x + 100, 796, pen(0x2F1830, 8))
        c.drawLine(x + 6, 620, x + 194, 620, pen(0x2F1830, 8))
    for row, y in ((0, 250), (1, 330)):
        q = skia.Path()
        q.moveTo(-60, y)
        q.quadTo(MID, y + 170, 1140, y)
        c.drawPath(q, pen(INK, 6))
        for i in range(13):
            u = (i + 0.5) / 13
            x, yy = -60 + 1200 * u, y + 340 * u * (1 - u)
            sw = 5 * math.sin(t * 2.4 + i + row)
            tr = path([(x - 32, yy), (x + 32, yy), (x + sw, yy + 62)])
            c.drawPath(tr, fill((YEL, RED, MINT, LILAC)[(i + row) % 4]))
            c.drawPath(tr, pen(INK, 5))
    ground(c, 1100, 0xA9673A)
    for i in range(3):
        c.drawLine(-60, 1170 + 70 * i, 1140, 1170 + 70 * i, pen(0x8A4F2A, 5))


def cellar(c, t):
    c.drawRect(rect(-400, 0, 1900, 1120), fill(0x39365C))
    for j in range(12):
        for i in range(-1, 8):
            c.drawRoundRect(rect(i * 180 + (j % 2) * 90, 40 + j * 92, 168, 80), 12, 12, fill(0x444170, 0.8))
    for x, y in ((90, 1010), (290, 1010), (190, 836), (990, 1010), (1080, 836)):
        end_on(c, x, y, 100)
    for x in (430, 850):
        fl = 1 + 0.12 * math.sin(t * 13 + x)
        c.drawCircle(x, 560, 150 * fl, fill(YEL, 0.12))
        c.drawCircle(x, 560, 80 * fl, fill(YEL, 0.16))
        c.drawLine(x, 600, x, 690, pen(INK, 24))
        c.drawLine(x, 600, x, 690, pen(WOOD, 14))
        fire = skia.Path()
        fire.moveTo(x, 505 - 14 * fl)
        fire.quadTo(x + 46, 580, x, 606)
        fire.quadTo(x - 46, 580, x, 505 - 14 * fl)
        c.drawPath(fire, fill(0xFF9A3D))
    ground(c, 1100, 0x6A5A6E)


# ------------------------------------------------------------------ the video
class Film(K.Maths):
    MUSIC = "wigs"
    SAY = {"meet": "Meet Yohahness Kepler, the genius who worked out how planets move."}
    NUMBERS = {("sixteen", "fifteen"): "1615"}
    SCRIPT = [
        ("hook", "This man got so annoyed at his own wedding wine that he wrote an entire maths book about barrels.", 0.55),
        ("meet", "Meet Johannes Kepler, the genius who worked out how planets move.", 0.36),
        ("buy", "He's buying wine for his second wedding.", 0.36),
        ("poke", "The merchant pokes in a stick, checks how far it goes, and names the price.", 0.4),
        ("thats", "That's it.", 0.25),
        ("one", "One stick.", 0.55),
        ("what", "Excuse me. WHAT?", 0.8),
        ("point", "And he had a point.", 0.3),
        ("fit", "A fat barrel and a skinny barrel can fit exactly the same stick.", 0.36),
        ("same", "Same price.", 0.4),
        ("less", "But one of them is hiding a lot less wine.", 0.9),
        ("groom", "So Kepler did what any normal groom would do.", 0.36),
        ("slice", "He sliced barrels into thousands of paper thin circles, in his head, and added them all up.", 0.45),
        ("later", "Decades later, that same idea would help build calculus.", 0.6),
        ("ask", "Then he asked: for one stick, which barrel holds the most wine?", 0.5),
        ("hill", "The answer was a hill.", 0.36),
        ("flat", "And right at the top, the hill goes flat.", 0.36),
        ("change", "Change the barrel a little, and the wine hardly changes at all.", 0.65),
        ("where", "So where were the merchant's barrels?", 0.45),
        ("top", "Almost exactly at the top.", 0.8),
        ("silly", "The silly stick worked.", 0.36),
        ("right", "The merchant was right all along.", 1.3),
        ("book", "Kepler published the whole thing in sixteen fifteen.", 0.36),
        ("title", "It's called New Solid Geometry of Wine Barrels.", 0.6),
        ("wife", "Imagine being married to him.", 1.9),
    ]
    SCENES = [("hook", 0, "party"), ("meet", -0.2, "planets"), ("buy", -0.15, "shop"), ("poke", -0.15, "inside"), ("poke:names", -0.1, "pay"),
              ("thats", -0.12, "stick"), ("what", -0.25, "what"), ("point", -0.2, "pair"), ("less", -0.15, "pour"), ("groom", -0.2, "saw"),
              ("slice", -0.1, "slices"), ("later", -0.2, "calculus"), ("ask", -0.2, "any"), ("ask:which", -0.1, "chart"), ("where", -0.2, "shrug"),
              ("top", -0.15, "land"), ("silly", -0.15, "grin"), ("book", -0.2, "print"), ("wife", -0.2, "wife")]

    def __init__(self):                                           # scenes may start on a word: "line:word"
        real, self.SCENES = self.SCENES, []
        self.SCENES = [("hook", 0, "party")]
        super().__init__()
        self.SCENES = real
        begin = [max(0.0, self.when(i) + d) if k else 0.0 for k, (i, d, _) in enumerate(real)]
        assert begin == sorted(begin)
        self.cuts = list(zip(begin, begin[1:] + [self.dur], [s for _, _, s in real]))

    @staticmethod
    def zoom(c, k, x, y):
        c.translate(x, y)
        c.scale(k, k)
        c.translate(-x, -y)

    # ---- the wedding
    def dancers(self, c, t, y=1130, s=0.86):
        for i, (a, b, x) in enumerate((("anna", "otto", 190), ("greta", "hans", 500), ("susanna", "otto", 960))[:2 if s < 0.87 else 3]):
            ph = t * 7 + i * 1.7
            hop = 34 * abs(math.sin(ph))
            sw = 30 * math.sin(ph / 2)
            up = 118 + 20 * math.sin(ph)
            folk(c, x + sw - 78, y - hop, s, a, up, 86, 0.6 * math.sin(ph), t=t, lean=6 * math.sin(ph))
            folk(c, x + sw + 112, y - 34 + hop, s, b, 86, up, -0.6 * math.sin(ph), t=t, lean=-6 * math.sin(ph))
        for i in range(7):
            u = (t * 0.32 + i / 7) % 1
            note(c, 90 + (i * 263) % 900 + 24 * math.sin(t * 2 + i), 760 - 420 * u, 1.0, (YEL, MINT, LILAC)[i % 3], math.sin(PI * u))

    def party(self, c, u, t):
        near = ease(self.since("hook", "annoyed"), -0.35, 0.6) * (1 - ease(self.since("hook", "wrote"), -0.2, 0.5))
        c.save()
        c.clipRect(rect(0, 0, 1080, 1372))
        self.zoom(c, 1 + 0.55 * near, 860, 1040)
        hall(c, self.now)
        self.dancers(c, self.now, 1180, 0.84)
        shake = 3 * math.sin(self.now * 40) * near
        cask(c, 330, 1210, 300, 190)
        folk(c, 800 + shake, 1350, 1.35, "kepler", 28, 28, -1.0, "angry", self.now, lean=-3, steam=0.3 + 0.7 * near)
        c.restore()
        k = pop(self.since("hook", "book"), -0.25, 0.4)
        if k > 0:
            c.drawRect(rect(0, 0, 1080, 1920), fill(INK, 0.45 * min(1, k)))
            rays(c, MID, 740, 900, self.now)
            book(c, MID, 740, 1.12 * k, lerp(-30, -5, k), ("MATHS", "BUT", "FOR", "BARRELS"))

    def wife(self, c, u, t):
        hall(c, self.now)
        for i, (a, b, x) in enumerate((("anna", "otto", 190),)):
            ph = self.now * 7
            hop = 34 * abs(math.sin(ph))
            folk(c, x - 78, 1180 - hop, 0.84, a, 120, 86, t=self.now, lean=6 * math.sin(ph))
            folk(c, x + 112, 1146 + hop, 0.84, b, 86, 120, t=self.now, lean=-6 * math.sin(ph))
        for i in range(5):
            w = (self.now * 0.32 + i / 5) % 1
            note(c, 90 + (i * 263) % 900, 760 - 420 * w, 1.0, (YEL, MINT, LILAC)[i % 3], math.sin(PI * w))
        # Kepler is at it again
        dip = 26 * math.sin(self.now * 3)
        folk(c, 560, 1350, 1.12, "kepler", 66, 20, -1, "ok", self.now, lean=-4)
        rod(c, 330, 960 + dip, 276, 1128 + dip, 110, 0, 14)
        cask(c, 270, 1215, 300, 180)
        box(c, 306, 1010, 46, 50, SKIN, 16)
        turn = pop(self.since("wife", "married"), 0, 0.3)
        folk(c, 880, 1336, 1.3, "susanna", 34, 34, lerp(-0.8, 0, turn), "angry", self.now, tap=max(0, math.sin(self.now * 11)))
        for i in range(2):
            w = (self.now * 11 / (2 * PI) + 0.25 * i) % 1
            c.drawArc(rect(930 - 30 * w, 1330 - 20 * w, 90 + 60 * w, 40 + 30 * w), -60, 100, False, pen(CREAM, 6, 1 - w))
        q = pop(self.now, self.E["wife"] + 0.35, 0.35)
        bubble(c, 420, 600, 720, 190, "ONE MORE BARREL!", q, 58, tail=0.4)

    # ---- the shop
    def planets(self, c, u, t):
        for i in range(60):
            c.drawCircle((i * 379) % 1080, (i * 613) % 1330, 2 + i % 3, fill(CREAM, 0.35 + 0.3 * math.sin(self.now * 3 + i)))
        cx, cy = MID, 560
        for i, (a, e, r, col, sp) in enumerate(((150, 0.35, 20, LILAC, 3.2), (270, 0.3, 30, MINT, 1.9), (420, 0.25, 38, RED, 1.15))):
            grow = pop(t, 0.12 * i, 0.4)
            b = a * math.sqrt(1 - e * e) * grow                    # the sun sits at one focus, and planets speed up near it
            c.drawOval(rect(cx + a * e - a * grow, cy - b, 2 * a * grow, 2 * b), pen(CREAM, 4, 0.5))
            M = self.now * sp + i * 2
            E = M
            for _ in range(8):
                E = M + e * math.sin(E)
            x, y = cx + a * e - a * grow * math.cos(E), cy + b * math.sin(E)
            c.drawCircle(x, y, r + 5, fill(INK))
            c.drawCircle(x, y, r, fill(col))
        c.drawCircle(cx, cy, 72, fill(YEL, 0.25))
        c.drawCircle(cx, cy, 50, fill(YEL))
        up = pop(t, 0.05, 0.45)
        folk(c, MID, 1420 + 400 * (1 - up), 1.35, "kepler", 118 + 8 * math.sin(self.now * 4), 118 - 8 * math.sin(self.now * 4), 0.4 * math.sin(self.now * 2), t=self.now)
        c.drawRect(rect(0, 1372, 1080, 60), fill(NIGHT))
        label(c, "KEPLER", MID, 1290, 120, YEL, 1, pop(self.since("meet", "kepler"), 0, 0.3))

    def shop(self, c, u, t):
        cellar(c, self.now)
        cask(c, 545, 1180, 330, 210)
        label(c, "AUSTRIA, 1613", MID, 330, 104, CREAM, 1, pop(t, 0.05, 0.3))
        folk(c, 250, 1350, 1.2, "merchant", 14, 40 + 8 * math.sin(self.now * 5), 0.8, t=self.now)
        x = lerp(1250, 850, ease(t, 0, 0.6))
        folk(c, x, 1350 - 16 * abs(math.sin(t * 9)) * (t < 0.6), 1.2, "kepler", 20, 14, -0.8, t=self.now)
        k = pop(self.since("buy", "second"), 0, 0.35)
        bubble(c, 700, 640, 620, 180, "WEDDING No. 2!", k, 66, tail=0.5)

    def inside(self, c, u, t):
        d, h = 640, 1.2
        w, q = h * d, across(h) * d
        x, y = 470, 880
        k = ease(self.since("poke", "pokes"), -0.1, 0.75)
        cellar(c, self.now)
        c.drawRect(rect(-10, 0, 1100, 1372), fill(INK, 0.45))
        cask(c, x, y, w, q, 1.0, 1.0, 26)
        dx, dy = w / 2 / d, q / d                                  # it slides in along the line to the far corner
        away = (1 - k) * d * 1.02
        ox, oy = x - dx * away, y - q / 2 - dy * away
        g = ease(self.since("poke", "checks"), 0, 0.5)
        rod(c, ox, oy, ox + dx * d, oy + dy * d, 170, g, 24, 10)
        hx, hy = ox - dx * 170, oy - dy * 170
        box(c, hx - 34, hy - 30, 68, 74, SKIN, 24)
        c.save()
        c.translate(hx, hy)
        c.rotate(-20)
        box(c, -50, -140, 100, 120, LOOKS["merchant"][0], 20)
        c.restore()
        if g > 0:
            c.drawCircle(x + w / 2, y + q / 2, 30 + 16 * math.sin(self.now * 8), pen(YEL, 9, g))
            label(c, "THIS FAR!", 700, 480, 96, YEL, 1, pop(self.since("poke", "far"), 0, 0.3))

    def pay(self, c, u, t):
        cellar(c, self.now)
        cask(c, 780, 1190, 330, 200)
        jab = pop(t, 0.1, 0.3)
        folk(c, 400, 1350, 1.55, "merchant", 24, 84 * jab, 0.5, "smug", self.now)
        hx, hy = hand(400, 1350, 1.55, 1, 84 * jab)
        for i in range(3):
            w = ((self.now * 1.4 + i / 3) % 1)
            c.drawCircle(hx + 14 + 30 * i - 30, hy - 60 - 60 * math.sin(PI * w), 24, fill(INK))
            c.drawCircle(hx + 14 + 30 * i - 30, hy - 60 - 60 * math.sin(PI * w), 19, fill(YEL))
        tag(c, "PAY UP!", 700, 500, pop(self.since("poke", "price"), -0.1, 0.35), 100, -6)

    def stick(self, c, u, t):
        big = pop(self.since("one"), -0.05, 0.3)
        rays(c, MID, 720, 1200, self.now, YEL, 0.10 + 0.08 * big)
        an = math.radians(-62 + 5 * math.sin(self.now * 2))
        L = 330 + 60 * big
        c.save()
        c.translate(MID, 760)
        rod(c, -L * math.cos(an), -L * math.sin(an), L * math.cos(an), L * math.sin(an), 0, 0, 40, 12)
        c.restore()
        if big > 0:
            stamp(c, "ONE STICK", MID, 1180, 120, YEL, min(1, big), -5)

    def what(self, c, u, t):
        c.drawRect(rect(0, 0, 1080, 1372), fill(0x7A2338))
        boom = self.since("what", "what")
        k = pop(boom, 0, 0.25)
        c.save()
        c.clipRect(rect(0, 0, 1080, 1372))
        rays(c, MID, 900, 1500, self.now * 2, RED, 0.35)
        sh = 10 * math.sin(self.now * 60) * (1 - ease(boom, 0.3, 0.4)) * (boom > 0)
        folk(c, MID + sh, 1960, 2.6 + 0.5 * k, "kepler", 20 + 90 * k, 20 + 90 * k, 0, "shock" if boom > 0 else "angry", self.now, steam=float(boom > 0))
        c.restore()
        if k:
            label(c, "WHAT?!", MID + sh, 420, 215, YEL, 1, k)

    # ---- the problem
    def pair(self, c, u, t):
        d = 440
        yf, ys = 500, 1090
        go = ease(self.since("fit", "skinny"), 0.1, 0.6)
        ks = pop(self.since("point"), 0.3, 0.35)
        kf = pop(t, 0.0, 0.35)
        for k, x, y, h in ((kf, 470, yf, FAT), (ks, MID, ys, SKINNY)):
            if k > 0:
                c.save()
                self.zoom(c, k, x, y)
                gauged(c, x, y, h, d, 1, 1, 0)
                c.restore()
        # the very same stick, lifted out of one and put in the other
        def ends(x, y, h):
            return x, y - across(h) * d / 2, x + h * d / 2, y + across(h) * d / 2
        first, a, b = pop(self.since("fit", "fat"), -0.1, 0.4), ends(470, yf, FAT), ends(MID, ys, SKINNY)
        if self.since("fit", "fat") > -0.1:
            x0, y0, x1, y1 = [lerp(p, q, go) for p, q in zip(a, b)]
            n = d / math.hypot(x1 - x0, y1 - y0)                  # it never changes length on the way
            x1, y1 = x0 + (x1 - x0) * n, y0 + (y1 - y0) * n
            if go > 0.98:
                rod(c, *a, 60, 1)
            rod(c, x0, y0 - 300 * (1 - min(1, first)), x1, y1 - 300 * (1 - min(1, first)), 60, 1)
        label(c, "SAME STICK", MID, 830, 86, YEL, 1, pop(self.since("fit", "same"), 0, 0.3))
        s = self.since("same")
        tag(c, "SAME PRICE", 800, 330, pop(s, 0, 0.3), 58, 6)
        tag(c, "SAME PRICE", 700, 1270, pop(s, 0.15, 0.3), 58, -4)

    def pour(self, c, u, t):
        d, n = 380, 8
        a, b = self.S["less"] + 0.1, self.E["less"] + 0.1
        for y, h, base in ((400, FAT, 760), (960, SKINNY, 1290)):
            x = 752 if h == FAT else 572
            total = n * wine(h) / wine(FAT)                       # glasses in this barrel
            done = min(total, n * ease(self.now, a, b - a) if h == FAT else total * ease(self.now, a, (b - a) * 0.6))
            gauged(c, x, y, h, d, 1, 1 - done / total, 0)
            tx = x + h * d / 2 + 16
            by = y + across(h) * d / 2 - 14
            c.drawLine(tx, by, tx + 50, by, pen(INK, 26))
            c.drawLine(tx, by, tx + 50, by, pen(YEL, 16))
            if 0.01 < done < total - 0.01:                        # wine from the tap down to the table
                c.drawLine(tx + 50, by + 10, tx + 50 + 5 * math.sin(self.now * 30), base - 14, pen(0xC72C50, 16))
            c.drawLine(40, base, 1040, base, pen(WOOD, 18))
            for i in range(n):
                f = min(1, max(0, done - i))
                step = int(done) + ease(done % 1, 0.8, 0.2) if done < total - 0.01 else round(total) - 1
                gx = tx + 50 + 124 * (i - min(step, round(total) - 1))
                if gx < 1140 and i < round(total):                # each one slides under the tap, then along the table
                    glass(c, gx, base - 8, 1.0, f)
        k = pop(self.since("less", "less"), 0, 0.3)
        label(c, "8 GLASSES", 262, 420, 74, MINT, 1, k)
        label(c, "ONLY 2!", 420, 1205, 120, RED, 1, pop(self.since("less", "less"), 0.15, 0.3))

    # ---- the maths
    def saw(self, c, u, t):
        hall(c, self.now)
        folk(c, 190, 1125, 0.84, "anna", 100, 100, 0.8, "shock", self.now)
        folk(c, 930, 1125, 0.84, "otto", 100, 100, -0.8, "shock", self.now)
        cut = math.sin(self.now * 9)
        folk(c, 560, 1290, 1.3, "kepler", 70, 100 + 10 * cut, -0.4, "smug", self.now)
        cask(c, 400, 1250, 440, 170)
        c.save()                                                  # a bread knife, far too big
        c.translate(440 + 30 * cut, 1080 + 30 * abs(cut))
        c.rotate(78)
        blade = path([(-10, -26), (300, -26), (330, 0), (300, 22)] + [(300 - 20 * i, 22 + 12 * (i % 2)) for i in range(16)])
        c.drawPath(blade, fill(0xDDE4F2))
        c.drawPath(blade, pen(INK, 7))
        box(c, -170, -26, 164, 52, WOOD, 18)
        c.restore()
        label(c, "TOTALLY NORMAL", MID, 180, 92, YEL, 1, pop(self.since("groom", "normal"), 0, 0.3))

    @staticmethod
    def round_at(x):
        """The radius in cm of a bulging barrel 90 cm long, x from -1 to 1 along it."""
        return 35 - 6 * x * x

    def litres(self, n):
        """n flat cylinders that fit inside the barrel, added up."""
        return sum(PI * min(self.round_at(2 * i / n - 1), self.round_at(2 * (i + 1) / n - 1)) ** 2 * 90 / n for i in range(n)) / 1000

    def slices(self, c, u, t):
        said = lambda w: self.at("slice", w)
        steps = [(said("sliced") + 0.05, 4), (said("into"), 8), (said("thousands"), 16), (said("paper"), 32), (said("thin"), 64), (said("circles"), 90)]
        n = 1
        for at, m in steps:
            if self.now >= at:
                n, since = m, self.now - at
        head = ease(self.since("slice", "head"), -0.4, 0.5)
        shut = ease(self.since("slice", "added"), 0, 0.9)
        c.save()
        c.translate(MID, lerp(700, 610, head))
        c.scale(lerp(1, 0.86, head), lerp(1, 0.86, head))
        if head > 0.01:                                           # it is all happening inside a thought
            p = skia.Path()
            for i in range(14):
                q = 2 * PI * i / 14
                p.addCircle(470 * math.cos(q), 300 * math.sin(q), 150)
            p.addOval(rect(-500, -330, 1000, 660))
            c.drawPath(p, pen(INK, 26, head))
            c.drawPath(p, fill(0x2E4A8F, head))
        S, L = 7.2, 90 * 7.2 / 2                                  # pixels per cm, half length
        gap = 0 if n == 1 else (1 - shut) * 130 * pop(since, 0, 0.25)
        for i in range(n):
            a, b = 2 * i / n - 1, 2 * (i + 1) / n - 1
            off = gap * (a + b) / 2 / 1.0
            x0, x1 = a * L + off, b * L + off
            r0, r1 = self.round_at(a) * S, self.round_at(b) * S
            e = 0.24
            p = skia.Path()
            p.moveTo(x0, -r0)
            p.lineTo(x1, -r1)
            p.lineTo(x1, r1)
            p.lineTo(x0, r0)
            p.addOval(rect(x0 - r0 * e, -r0, 2 * r0 * e, 2 * r0))
            wood = 0xB87A44 if i % 2 else 0xC98A50
            lw = 5 if n < 30 else 2.5
            c.drawPath(p, pen(INK, lw * 2))
            c.drawPath(p, fill(wood))
            o = rect(x1 - r1 * e, -r1, 2 * r1 * e, 2 * r1)
            c.drawOval(o, fill(0xD9A066))
            c.drawOval(o, pen(INK, lw))
            c.drawOval(rect(x1 - r1 * e * 0.88, -r1 * 0.88, 1.76 * r1 * e, 1.76 * r1), fill(WINE if n < 30 or i % 2 else 0xB92C4D))
        c.restore()
        if head > 0.01:
            for i, (x, y, r) in enumerate(((410, 1010, 36), (350, 1080, 24))):
                c.drawCircle(x, y, r * head + 6, fill(INK))
                c.drawCircle(x, y, r * head, fill(0x2E4A8F))
            folk(c, 230, 1480 + 300 * (1 - head), 1.15, "kepler", 10, 150, 0.6, "smug" if shut > 0.5 else "ok", self.now)
            c.drawRect(rect(0, 1372, 1080, 500), fill(NIGHT))
        if n > 1:
            k = 1 + 0.12 * (1 - ease(since, 0, 0.25))
            m = n if shut < 0.02 else int(lerp(90, 5000, shut ** 2))
            x, y = lerp(MID, 710, head), 1130
            label(c, "%s SLICES" % format(m, ","), x, y, lerp(100, 74, head), YEL, 1, k)
            label(c, "= %.1f LITRES" % self.litres(m), x, y + 110, lerp(84, 74, head), CREAM, 1, 1)

    def calculus(self, c, u, t):
        k = ease(self.since("later", "same"), -0.1, 0.8)
        n = 12 if self.since("later", "idea") < 0 else 24 if self.since("later", "would") < 0 else 60
        f = lambda x: 0.45 + 0.5 * math.sin(2.6 * x) + 0.12 * x
        x0, wd, y0 = 330, 640, 760
        for i in range(n):
            x = (i + 0.5) / n
            hh = 330 * f(x) * pop(t, 0.4 * i / n, 0.35)
            r = rect(x0 + wd * i / n, y0 - hh, wd / n, hh)
            c.drawRect(r, fill(WINE if i % 2 else 0xC23A5C))
            c.drawRect(r, pen(INK, 4 if n < 40 else 2))
        p = skia.Path()
        for i in range(61):
            q = (x0 + wd * i / 60 * k, y0 - 330 * f(i / 60 * k))
            p.lineTo(*q) if i else p.moveTo(*q)
        c.drawPath(p, pen(YEL, 11))
        c.drawLine(x0 - 20, y0, x0 + wd + 20, y0, pen(CREAM, 7))
        ess(c, 190, 580, 210 * pop(t, 0.1, 0.4), 80, 1, YEL, 22)
        ground(c, 1240, 0x2F9E77)
        up = pop(t, 0.35, 0.4)
        figure(c, 240, 1340 + 700 * (1 - up), 1.0, "newton", 20, 120, 0.4, "ok", t=self.now)
        figure(c, 840, 1340 + 700 * (1 - up), 1.0, "leibniz", 120, 20, -0.4, "ok", t=self.now)
        c.drawRect(rect(0, 1372, 1080, 548), fill(NIGHT))
        label(c, "CALCULUS", MID, 838, 112, MINT, 1, pop(self.since("later", "calculus"), 0, 0.3))

    # ---- the hill
    X0, X1, Y0, UP, LO, HI = 130, 960, 1290, 560, 0.2, 1.92

    def spot(self, h):
        return lerp(self.X0, self.X1, (h - self.LO) / (self.HI - self.LO)), self.Y0 - self.UP * share(h)

    def any(self, c, u, t):
        h = lerp(0.35, 1.8, 0.5 - 0.5 * math.cos(t * 2.6))
        gauged(c, MID, 760, h, 520, 1, 1, 1, 80)
        label(c, "ONE STICK", MID, 330, 110, YEL, 1, pop(t, 0.05, 0.3))
        text(c, "short and fat?  long and skinny?", MID, 1220, 54, CREAM, ease(t, 0.5))

    def axes(self, c, upto, a=1.0):
        c.drawLine(self.X0 - 20, self.Y0, self.X1 + 30, self.Y0, pen(CREAM, 7))
        arrow(c, self.X0 - 20, self.Y0, self.X0 - 20, self.Y0 - self.UP - 60, CREAM, 7)
        text(c, "WINE", self.X0 + 65, self.Y0 - self.UP - 40, 44, 0xFF9DB5, 1, "cap")
        text(c, "FAT", self.X0 + 30, self.Y0 + 44, 44, CREAM, 1, "cap")
        text(c, "SKINNY", self.X1 - 70, self.Y0 + 44, 44, CREAM, 1, "cap")
        p, q = skia.Path(), skia.Path()
        q.moveTo(self.spot(self.LO)[0], self.Y0)
        for i in range(121):
            pt = self.spot(lerp(self.LO, upto, i / 120))
            p.lineTo(*pt) if i else p.moveTo(*pt)
            q.lineTo(*pt)
        q.lineTo(self.spot(upto)[0], self.Y0)
        c.drawPath(q, fill(WINE, 0.55))
        c.drawPath(p, pen(YEL, 13))

    def chart(self, c, u, t):
        a, b = self.S["ask"] and self.cuts[13][0] + 0.15, self.at("hill", "hill") + 0.25
        g = max(0.0, min(1.0, (self.now - a) / (b - a)))
        h = lerp(self.LO, self.HI, g)
        back = ease(self.now, self.S["flat"] - 0.1, 0.7)
        upto, h = h, lerp(h, BEST, back)
        ch = self.since("change")
        wig = ease(ch, 0.1, 0.3)
        h *= 1 + 0.1 * math.sin(max(0, ch - 0.1) * 3.4) * wig
        self.axes(c, max(upto, self.LO + 0.01))
        x, y = self.spot(h)
        fl = ease(self.since("flat", "top"), 0, 0.4)
        bx, by = self.spot(BEST)
        if fl > 0:
            c.drawLine(bx - 330 * fl, by, bx + 330 * fl, by, pen(MINT, 11))
        f = pop(self.since("flat", "flat"), 0, 0.3) * (1 - ease(ch, 0, 0.3))
        if f > 0.01:
            label(c, "FLAT!", bx - 60, by + 130, 120, MINT, 1, f)
        c.drawLine(x, y, x, self.Y0, pen(CREAM, 5, 0.7, (4, 14)))
        c.drawCircle(x, y, 27, fill(INK))
        c.drawCircle(x, y, 20, fill(CREAM))
        gauged(c, MID, 415, h, 310, 1, 1, 1, 40)
        if wig > 0.01:
            for s, yy, col in (("BARREL %+.0f%%" % (100 * (h / BEST - 1)), 990, YEL), ("WINE %+.1f%%" % (100 * (share(h) - 1)), 1090, 0xFF9DB5)):
                label(c, s.replace("-", "−").replace("+0%", "0%").replace("−0%", "0%").replace("−0.0%", "0.0%").replace("+0.0%", "0.0%"), MID + 60, yy, 80, col, 1, wig)

    def shrug(self, c, u, t):
        cellar(c, self.now)
        k = pop(t, 0.2, 0.35)
        folk(c, MID, 1350, 1.55, "merchant", 20 + 60 * k, 20 + 60 * k, 0.5 * math.sin(self.now * 3), t=self.now)
        label(c, "?", MID, 420, 330, YEL, 1, pop(self.since("where", "where"), 0, 0.3))

    def land(self, c, u, t):
        x, y = self.spot(AUSTRIAN)
        hit = self.since("top", "exactly")
        fall = min(1, max(0, (hit + 0.45) / 0.45)) ** 2
        d = 230
        q = across(AUSTRIAN) * d
        rest = y - q / 2 - 34
        bump = 14 * math.sin(max(0, hit) * 30) * math.exp(-max(0, hit) * 7)
        if hit > 0:
            rays(c, x, rest, 700, self.now, YEL, 0.2)
        self.axes(c, self.HI)
        bx, by = self.spot(BEST)
        c.drawLine(bx, by - 4, bx, self.Y0, pen(MINT, 6, 0.9, (4, 14)))
        gauged(c, x, lerp(-200, rest, fall) + bump, AUSTRIAN, d, 0, 1, 0)
        k = pop(hit, 0.02, 0.3)
        label(c, "DING!", 250, 480, 120, YEL, 1, k)
        label(c, "NEARLY PERFECT", MID, 330, 92, CREAM, 1, pop(self.since("top", "top"), 0, 0.3))
        text(c, "BEST", bx - 100, 1180, 54, MINT, k, "cap")

    # ---- the end
    def grin(self, c, u, t):
        cellar(c, self.now)
        r = self.since("right")
        cask(c, MID, 1200, 280, 190)
        rod(c, MID, 1092, MID - 60, 880, 0, 1, 18)
        rays(c, MID - 30, 960, 260, self.now, YEL, 0.22)
        folk(c, 260, 1350, 1.4, "merchant", 0, 0, 0.5, "smug", self.now, folded=True)
        lift = ease(self.now, self.at("right", "right") - 0.1, 1.5)
        ang = lerp(18, 128, lift)
        folk(c, 850, 1350, 1.3, "kepler", ang, 10, -0.7, "sad" if lift < 0.75 else "ok", self.now)
        hx, hy = hand(850, 1350, 1.3, -1, ang)
        glass(c, hx, hy + 44, 1.15, 0.8, 5 * math.sin(self.now * 3))
        if r < 0:
            label(c, "IT WORKS", MID, 400, 130, MINT, 1, pop(self.since("silly", "worked"), 0, 0.3))
        else:
            label(c, "HE WAS RIGHT", MID, 400, 118, YEL, 1, pop(self.since("right", "right"), 0, 0.3))

    def print(self, c, u, t):
        rays(c, MID, 760, 1200, self.now, YEL, 0.10)
        k = pop(t, 0.05, 0.4)
        turn = self.since("title", "new")
        flip = ease(turn, -0.35, 0.5)                             # turns over from Latin to English
        c.save()
        c.translate(MID, 740)
        c.scale(max(0.02, abs(math.cos(PI * flip))), 1)
        eng = flip > 0.5
        book(c, 0, 0, 1.3 * k, 2 * math.sin(self.now * 1.5), ("NEW SOLID", "GEOMETRY", "OF WINE", "BARRELS") if eng else ("NOVA", "STEREOMETRIA", "DOLIORUM", "VINARIORUM"))
        c.restore()

    # ---- thumbnail
    def poster(self, c, u, t):
        hall(c, 0)
        c.drawRect(rect(0, 0, 1080, 1920), fill(INK, 0.35))
        rays(c, MID, 950, 1500, 0, YEL, 0.16)
        ground(c, 1300, 0xA9673A)
        c.drawRect(rect(0, 1370, 1080, 550), fill(0xA9673A))
        folk(c, 690, 1500, 2.3, "kepler", 66, 20, -0.9, "angry", 0, steam=1)
        gauged(c, 300, 1230, 1.2, 380, 1, 1, 1, 170)

    def thumbnail(self, out):
        self.cuts = [(0.0, self.dur, "poster")]
        self.THUMB = (1.0, "MATHS vs", "WEDDING WINE")
        super().thumbnail(out)

    def sounds(self, m):
        m.sfx("hook:annoyed", "hit_soft_1", 0.2)
        m.thud("hook:book-0.05")
        for a, _, f in self.cuts[1:]:
            if f not in ("pay", "chart"):
                m.whoosh(a - 0.15, 0.1)
        m.pops(["meet", "meet+0.15", "meet+0.3"], 0.12)
        m.pops(["meet:kepler", "buy", "buy:second"], 0.14)
        m.whoosh("poke:pokes", 0.16)
        m.sfx("poke:pokes+0.6", "hit_soft_light_2", 0.35)
        m.pops(["poke:far"], 0.16)
        for i in range(4):
            m.add("poke:price+%.2f" % (0.12 * i), m.tone(2400 + 300 * (i % 2), 0.4, 14), 0.07)
        m.thud("one", 0.35)
        m.thud("what:what", 0.55)
        m.riser("what", "what:what", 0.06)
        m.pops(["point", "point+0.3"], 0.13)
        m.sfx("fit:fat+0.1", "hit_soft_light_1", 0.3)
        m.whoosh("fit:skinny+0.1", 0.12)
        m.sfx("fit:skinny+0.7", "hit_soft_light_3", 0.3)
        m.pops(["fit:same", "same", "same+0.15"], 0.15)
        a, b = self.S["less"] + 0.1, self.E["less"] + 0.1
        m.add(a, m.noise(b - a, 500, 3500), 0.05)
        for i in range(8):
            m.add(lerp(a, b, (i + 0.7) / 8), m.tone(900 + 90 * i, 0.4, 12), 0.05)
        m.thud("less:less", 0.3)
        for i in range(5):
            m.add("groom+%.2f" % (0.1 + 0.35 * i), m.noise(0.26, 900, 4500), 0.09)
        for w, i in zip(("sliced", "into", "thousands", "paper", "thin", "circles"), range(6)):
            m.add("slice:" + w, m.noise(0.14, 1500, 7000), 0.16)
            m.pops([self.at("slice", w)], 0.05 + 0.01 * i)
        m.riser("slice:added", self.at("slice", "added") + 0.95, 0.07)
        m.thud(self.at("slice", "added") + 0.95, 0.35)
        m.pops(["later:same", "later:idea", "later:would", "later:calculus"], 0.14)
        a, b = self.cuts[13][0] + 0.15, self.at("hill", "hill") + 0.25
        for i in range(24):                                       # the notes follow the hill
            h = lerp(self.LO, self.HI, i / 23)
            m.add(lerp(a, b, i / 23), m.tone(220 * 2 ** (round(24 * share(h)) / 12), 0.25, 14), 0.055)
        m.pops(["flat:top", "flat:flat", "change"], 0.16)
        m.pops(["where:where"], 0.14)
        m.whoosh("top:exactly-0.5", 0.16)
        m.thud("top:exactly", 0.5)
        m.add("top:exactly", m.tone(1568, 2.2, 2.4, (1, 0.5, 0.3, 0.2)), 0.20)
        m.jingle("silly:worked", "good")
        m.add("right:all+0.6", m.tone(2093, 1.4, 4, (1, 0.4, 0.3)), 0.06)
        m.thud("book+0.1", 0.45)
        m.whoosh("title:new-0.35", 0.14)
        a = self.S["wife"]                                        # tap, tap, tap
        k = math.ceil(a * 11 / (2 * PI))
        while (k * 2 * PI) / 11 < self.dur - 0.2:
            m.sfx(k * 2 * PI / 11, "step_concrete_%d" % (k % 5), 0.28)
            k += 1
        m.pops([self.E["wife"] + 0.35], 0.16)


if __name__ == "__main__":
    Film.main()
