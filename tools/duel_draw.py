"""People, places and things of the 1500s for "The Maths Duel That Got Nasty". Every function draws on a skia canvas; people stand on
(x, y) and are about 400 tall at s = 1, so newton_leibniz.hand() finds their hands. Import wide_maths first.

man() draws anyone in LOOKS; kid=True makes a child of them. solids() draws boxes in 3D, turned any way, always in the right order.
"""
import functools
import math

import skia

from archimedes_pi import box, label, path
from newton_leibniz import SKIN, WOOD
from pendulum_video import ARM, CREAM, INK, NIGHT, PI, fill, font, lerp, mix, pen, text

YEL, RED, MINT, LILAC = ARM
PAPER, STONE, IRON, GOLD = 0xFFF6DF, 0x8C93A8, 0x59627F, 0xE9B949
W, H = 1920, 1080


def rect(x, y, w, h):
    return skia.Rect.MakeXYWH(x, y, w, h)


def rays(c, x, y, r, t, col=YEL, a=0.16):
    for i in range(12):
        q = i * PI / 6 + t * 0.35
        c.drawPath(path([(x, y), (x + r * math.cos(q), y + r * math.sin(q)), (x + r * math.cos(q + 0.24), y + r * math.sin(q + 0.24))]), fill(col, a))


def glow(c, x, y, r, col=YEL, a=0.5):
    if a > 0.004 and r > 1:
        q = skia.Paint(AntiAlias=True)
        rgb = [(col >> k) & 255 for k in (16, 8, 0)]
        q.setShader(skia.GradientShader.MakeRadial((x, y), r, [skia.Color(*rgb, int(255 * min(1, a))), skia.Color(*rgb, 0)]))
        c.drawCircle(x, y, r, q)


# ------------------------------------------------------------------ people
LOOKS = {                                                         # coat, trim, hair, hat, beard
    "cardano": (0x7B2D5B, GOLD, 0x6E6A72, "cap", "point"), "tartaglia": (0x2F7A5E, 0xD9C08A, 0x5A3522, "beret", "bush"),
    "ferrari": (0x2F6FC0, CREAM, 0xD9A441, None, None), "fior": (0xD9742B, YEL, 0x2B211D, "feather", "tache"),
    "ferro": (0x34456E, CREAM, 0xE9E9EE, "cap", "long"), "bombelli": (0xC9962F, 0x6B4A25, 0x8A4B28, "wide", "short"),
    "babylon": (0x2A8C8C, GOLD, 0x1E1A20, "crown", "square"), "descartes": (0x3A3A46, CREAM, 0x1E1A1C, "long", "tache"),
    "governor": (0xA3213F, GOLD, 0x4A2E22, "feather", "short"), "mother": (0x9C5A6E, CREAM, 0x6B4030, "scarf", None),
    "teacher": (0x55608A, CREAM, 0x8A8A94, "cap", "point"), "boy": (0xA98A58, 0x7A5C34, 0x5A3522, None, None),
    "a": (0x49B79A, CREAM, 0xA5482C, None, None), "b": (0xD99A2B, CREAM, 0x2E2522, "beret", "short"), "c": (0x8E6BD1, CREAM, 0xC98B3A, "scarf", None),
    "d": (0xE0705C, YEL, 0x4A2E22, "cap", "tache"), "e": (0x5B87C9, CREAM, 0x8A5A34, None, "bush")}


SHORT = {"ferrari", "fior", "bombelli", "boy", "a", "e", "governor"}   # coat and trousers; everyone else wears a long robe
LONGHAIR = {"mother", "c", "descartes"}
COLLAR = {"ferrari", "fior", "governor", "descartes"}
CURLS = set()                                                     # a big curly wig


def man(c, x, y, s, who, la=8, ra=8, look=0.0, mood="ok", t=0.0, talk=False, folded=False, lean=0.0, smoke=0.0, bush=1.0, walk=None, a=1.0, hat=True, kid=False, scar=True,
        head=None, down=0.0):
    """la, ra: the arms, 0 hanging .. 90 straight out .. 180 up. walk: a phase that swings the feet. bush: how far a beard has grown.
    head: a function(c) drawn instead of the head. down: the eyes look down (0..1)."""
    coat, trim, hair, hat_, beard = LOOKS[who]
    if a < 0.99:
        c.saveLayerAlpha(None, int(255 * max(0, a)))
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rotate(lean)
    long_ = who not in SHORT
    for k in (-1, 1):
        lift = max(0, math.sin(walk + (0 if k > 0 else PI))) * 22 if walk is not None else 0
        go = 16 * math.cos(walk + (0 if k > 0 else PI)) if walk is not None else 0
        c.save()
        c.translate(go, -lift)
        if not long_:
            box(c, k * 34 - 22, -118, 46, 100, 0x6B4A25 if who == "bombelli" else mix(coat, INK, 0.45), 6)
        box(c, k * 34 - 34, -26, 70, 26, 0x4A3222 if who != "ferrari" else 0x2A2F45, 8)
        c.restore()
    if who in CURLS:
        for i in range(9):
            for k in (-1, 1):
                q = (k * (62 + 16 * math.sin(i * 1.1)), -400 + 24 * i)
                c.drawCircle(*q, 31, fill(hair))
                c.drawCircle(*q, 31, pen(mix(hair, INK, 0.45), 5))
        c.drawRect(rect(-70, -400, 140, 160), fill(hair))
    if who in LONGHAIR:                                          # long hair behind
        box(c, -72, -396, 144, 160 if who != "descartes" else 150, hair, 44)
    if not folded:
        for side, ang in ((-1, la), (1, ra)):
            c.save()
            c.translate(side * 86, -254)
            c.rotate(-side * ang)
            box(c, -22, 78, 44, 56, SKIN, 14)
            box(c, -29, 72, 58, 24, trim, 8)
            if long_:                                             # wide sleeves
                p = path([(-28, -16), (28, -16), (36, 84), (-36, 84)])
                c.drawPath(p, fill(coat))
                c.drawPath(p, pen(INK, 6))
            else:
                box(c, -30, -18, 60, 98, coat, 18)
            c.restore()
    if long_:
        p = path([(-76, -276), (76, -276), (84, -150), (108, -20), (-108, -20), (-84, -150)])
        c.drawPath(p, fill(coat))
        c.drawPath(p, pen(INK, 6))
        q = path([(-20, -274), (20, -274), (30, -20), (-30, -20)])
        c.drawPath(q, fill(mix(coat, INK, 0.35)))
        for k in (-1, 1):
            c.drawLine(k * 21, -272, k * 32, -24, pen(trim, 9))
    else:
        box(c, -78, -276, 156, 178, coat, 14)
        for i in range(4):
            c.drawCircle(0, -230 + 34 * i, 7, fill(trim))
        c.drawLine(-74, -116, 74, -116, pen(mix(coat, INK, 0.5), 14))
    if who in COLLAR:                                            # white collar
        p = path([(-56, -280), (56, -280), (34, -238), (0, -254), (-34, -238)])
        c.drawPath(p, fill(0xFFFFFF))
        c.drawPath(p, pen(INK, 5))
    if folded:
        for side, yy in ((1, -176), (-1, -204)):
            c.save()
            c.translate(side * 84, -240)
            box(c, -28, -14, 54, 78, coat, 18)
            c.restore()
            box(c, -86 if side == -1 else -62, yy, 148, 44, coat, 18)
            box(c, 48 if side == -1 else -94, yy + 1, 44, 42, SKIN, 14)
    c.translate(0, -276)
    c.rotate(look * 7)
    if head:
        head(c)
    else:
        if kid:
            c.scale(1.22, 1.22)
        face(c, who, look, mood, t, x, talk, bush, smoke, hat, kid, scar, down)
    c.restore()
    if a < 0.99:
        c.restore()


def face(c, who, look=0.0, mood="ok", t=0.0, x=0, talk=False, bush=1.0, smoke=0.0, hat=True, kid=False, scar=True, down=0.0):
    """Just a head, its chin at (0, 0)."""
    coat, trim, hair, hat_, beard = LOOKS[who]
    if kid:
        beard, hat_ = None, None
    edge = mix(hair, INK, 0.45)
    box(c, -58, -116, 116, 114, SKIN, 26)
    ex = look * 9
    p = skia.Path()
    p.addRoundRect(rect(-63, -127, 126, 40), 20, 20)
    for k in (-1, 1):
        p = skia.Op(p, path([(k * 63, -112), (k * 63, -58), (k * 49, -58), (k * 47, -112)]), skia.PathOp.kUnion_PathOp)
    c.drawPath(p, fill(hair))
    c.drawPath(p, pen(INK, 5))
    if who == "tartaglia" and scar:
        c.drawLine(30, -52, 46, -34, pen(0xB5655A, 5))
        c.drawLine(34, -36, 44, -46, pen(0xB5655A, 4))
    if beard in ("bush", "short", "square", "long", "point") and bush > 0.02:
        n = {"bush": 62, "short": 20, "square": 84, "long": 104, "point": 52}[beard] * bush
        q = skia.Path()
        if beard == "square":
            q.addRoundRect(rect(-54, -44, 108, 44 + n), 10, 10)
        elif beard == "point":
            q.moveTo(-40, -34)
            q.cubicTo(-38, 10, -14, 12, 0, n)
            q.cubicTo(14, 12, 38, 10, 40, -34)
            q.close()
        else:
            q.moveTo(-60, -58)
            q.cubicTo(-70, n * 0.5, -44, n, 0, n + 4)
            q.cubicTo(44, n, 70, n * 0.5, 60, -58)
            q.lineTo(38, -42)
            q.lineTo(-38, -42)
            q.close()
        c.drawPath(q, fill(hair, min(1, bush * 3)))
        c.drawPath(q, pen(INK, 5, min(1, bush * 3)))
        if beard == "square":
            for i in range(5):
                for j in range(5):
                    c.drawArc(rect(-50 + 21 * i, -20 + 22 * j, 17, 17), 0, 250, False, pen(0x4A4350, 4))
        elif beard == "bush" and bush > 0.5:
            for i in range(-2, 3):
                c.drawLine(i * 18, 4, i * 15, n - 16 - 4 * abs(i), pen(edge, 5))
    blink = (t * 0.37 + x * 0.0013) % 1 > 0.965
    for k in (-1, 1):
        if blink or mood == "smug":
            c.drawLine(k * 24 - 9 + ex, -60, k * 24 + 9 + ex, -60, pen(INK, 7))
        elif mood == "squint":
            c.drawOval(rect(k * 24 - 9 + ex, -64, 18, 9), fill(INK))
        elif mood == "shock":
            c.drawCircle(k * 24 + ex, -60, 17, fill(0xFFFFFF))
            c.drawCircle(k * 24 + ex, -60, 17, pen(INK, 4))
            c.drawCircle(k * 24 + ex + look * 4, -60 + 7 * down, 7, fill(INK))
        else:
            c.drawCircle(k * 24 + ex, -58 + 6 * down, 8, fill(INK))
        up, dn = {"angry": (-88, -70), "squint": (-80, -72), "sad": (-76, -88), "shock": (-96, -98), "smug": (-86, -78)}.get(mood, (-82, -84))
        c.drawLine(k * 40 + ex, up, k * 11 + ex, dn, pen(edge, 8))
    op = mood == "shock" or (talk and math.sin(t * 22) > 0)
    dark = beard not in (None, "tache") and bush > 0.3
    if op:
        c.drawOval(rect(-14 + ex, -36, 28, 26), fill(0x7A2230))
        c.drawOval(rect(-14 + ex, -36, 28, 26), pen(INK, 5))
    elif mood in ("sad", "angry", "squint"):
        c.drawArc(rect(-15 + ex, -28, 30, 20), 205, 130, False, pen(CREAM if dark else INK, 6))
    else:
        c.drawArc(rect(-19 + ex, -44, 38, 28), 15, 150, False, pen(CREAM if dark else INK, 6))
    if beard in ("tache", "point", "bush", "short") and bush > 0.4 and not op:
        for k in (-1, 1):
            q = skia.Path()
            q.moveTo(ex, -40)
            q.quadTo(k * 22 + ex, -48, k * (40 if beard == "tache" else 32) + ex, -30 - (12 if beard == "tache" else 0))
            c.drawPath(q, pen(edge if beard != "tache" else hair, 9))
    if hat and hat_:
        hc = {"cap": 0x24243A, "beret": 0x7A2F2A, "feather": 0x8C2F3F, "wide": 0x4F7A3A, "crown": GOLD, "scarf": 0xE9DFC9}.get(hat_)
        q = skia.Path()
        if hat_ == "cap":
            q.addRoundRect(rect(-68, -150, 136, 46), 18, 18)
        elif hat_ == "beret":
            q.addOval(rect(-86, -160, 172, 58))
        elif hat_ == "feather":
            q.addOval(rect(-92, -134, 184, 32))
            q = skia.Op(q, path([(-58, -118), (-52, -178), (56, -184), (60, -118)]), skia.PathOp.kUnion_PathOp)
        elif hat_ == "wide":
            q.addOval(rect(-112, -134, 224, 32))
            r = skia.Path()
            r.addRoundRect(rect(-54, -190, 108, 76), 34, 34)
            q = skia.Op(q, r, skia.PathOp.kUnion_PathOp)
        elif hat_ == "crown":
            q = path([(-62, -108), (-50, -192), (50, -192), (62, -108)])
        elif hat_ == "scarf":
            q.moveTo(-66, -70)
            q.cubicTo(-84, -170, 84, -170, 66, -70)
            q.quadTo(0, -130, -66, -70)
        if hc:
            c.drawPath(q, fill(hc))
            c.drawPath(q, pen(INK, 6))
        if hat_ == "feather":
            c.drawLine(34, -130, 108, -214, pen(INK, 20))
            c.drawLine(34, -130, 108, -214, pen(CREAM, 11))
        if hat_ == "crown":
            for i in range(3):
                c.drawLine(-58 + 4 * i, -124 - 24 * i, 58 - 4 * i, -124 - 24 * i, pen(0x2A8C8C, 7))
        if hat_ == "beret":
            c.drawLine(-60, -112, 60, -112, pen(mix(hc, INK, 0.4), 9))
    if smoke > 0.01:
        for i in range(9):
            u = (t * 0.7 + i / 9) % 1
            c.drawCircle(((i * 37) % 90 - 45) + 26 * math.sin(t * 2 + i), 30 - 260 * u, 9 + 26 * u, fill(0xB9BDCB, 0.75 * (1 - u) * smoke))


def snake_head(c, t=0.0):
    p = skia.Path()
    p.addRoundRect(rect(-20, -40, 40, 60), 16, 16)
    q = skia.Path()
    q.addOval(rect(-46, -92, 92, 66))
    p = skia.Op(p, q, skia.PathOp.kUnion_PathOp)
    c.drawLine(0, -34, 0, -10 + 8 * math.sin(t * 20), pen(RED, 6))
    c.drawPath(p, fill(0x5DA84A))
    c.drawPath(p, pen(INK, 6))
    for k in (-1, 1):
        c.drawCircle(k * 20, -66, 10, fill(YEL))
        c.drawLine(k * 20, -73, k * 20, -59, pen(INK, 5))
        c.drawLine(k * 32, -84, k * 10, -76, pen(INK, 6))


def root_man(c, x, y, s, t, mood="smug", tag=None, a=1.0, inside="−1"):
    """The square root of minus one, as a little creature."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if a > 0.02:
        glow(c, 0, 0, 330, LILAC, 0.4 * a)
    p = skia.Path()
    for i, q in enumerate(((-150, 10), (-120, -10), (-84, 96), (-34, -104), (150, -104))):
        p.lineTo(*q) if i else p.moveTo(*q)
    c.drawPath(p, pen(INK, 40, a))
    c.drawPath(p, pen(LILAC, 24, a))
    label(c, inside, 60, 4, 150 if len(inside) < 3 else 104, LILAC, a)
    for k in (-1, 1):
        ex = 56 + k * 34
        c.drawCircle(ex, -142, 26, fill(0xFFFFFF, a))
        c.drawCircle(ex, -142, 26, pen(INK, 6, a))
        look = 8 * math.sin(t * 1.7)
        c.drawCircle(ex + look, -138, 11, fill(INK, a))
        lid = {"smug": 0.45, "sad": 0.3}.get(mood, 0)
        if lid:
            c.save()
            c.clipRect(rect(ex - 30, -172, 60, 60 * lid))
            c.drawCircle(ex, -142, 26, fill(mix(LILAC, INK, 0.25), a))
            c.restore()
        c.drawLine(ex - 20, -178 + (k * 8 if mood == "sad" else 0), ex + 20, -178 - (k * 8 if mood == "sad" else 0), pen(INK, 8, a))
        swing = 14 * math.sin(t * 5 + k)
        c.drawLine(56 + k * 40, 62, 56 + k * 46, 128 + swing * (k > 0) * 0.5, pen(INK, 12, a))
    c.restore()


# ------------------------------------------------------------------ things
def candle(c, x, y, s, t, lit=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if lit > 0.01:
        glow(c, 0, -112, 260 * (1 + 0.06 * math.sin(t * 11 + x)), 0xFFB347, 0.42 * lit)
    box(c, -34, -10, 68, 14, GOLD, 6)
    box(c, -13, -78, 26, 70, CREAM, 6)
    c.drawLine(0, -78, 0, -90, pen(INK, 5))
    if lit > 0.01:
        k = lit * (1 + 0.12 * math.sin(t * 13 + x))
        p = skia.Path()
        p.moveTo(3 * math.sin(t * 7 + x), -92 - 44 * k)
        p.quadTo(22, -104, 0, -88)
        p.quadTo(-22, -104, 3 * math.sin(t * 7 + x), -92 - 44 * k)
        c.drawPath(p, fill(0xFF9A3D))
        c.drawCircle(0, -98, 6 * lit, fill(0xFFE9A0))
    c.restore()


def table(c, x, y, w, h=150, col=0x7A4B2A):
    for k in (-1, 1):
        box(c, x + k * (w / 2 - 40) - 16, y, 32, h, mix(col, INK, 0.25), 6)
    box(c, x - w / 2, y - 26, w, 38, col, 10)


def tome(c, x, y, s, rows, foot="", rot=0.0, col=0x7B2D5B, trim=GOLD):
    """A big closed book standing up, seen from the front."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    box(c, -200, -270, 430, 560, mix(col, INK, 0.4), 14)
    box(c, -196, -264, 416, 546, PAPER, 8)
    box(c, -214, -280, 418, 550, col, 14)
    c.drawRect(rect(-214, -270, 32, 530), fill(mix(col, INK, 0.35)))
    c.drawRoundRect(rect(-166, -258, 346, 506), 10, 10, pen(trim, 7))
    for i, q in enumerate(rows):
        w = font("cap", 100).measureText(q)
        text(c, q, 8, -150 + 96 * i, min(84, 100 * 300 / w), CREAM, 1, "cap")
    text(c, foot, 8, 190, 56, trim, 1, "cap")
    c.restore()


def flat_book(c, x, y, s, col=0x7B2D5B):
    """A fat book lying down, its bottom on (x, y)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    box(c, -130, -74, 260, 74, col, 12)
    c.drawRect(rect(-118, -60, 250, 46), fill(PAPER))
    for i in range(3):
        c.drawLine(-116, -50 + 13 * i, 128, -50 + 13 * i, pen(0xD5C9A8, 3))
    c.drawRoundRect(rect(-130, -74, 260, 74), 12, 12, pen(INK, 6))
    c.restore()


def page(c, x, y, w, h, rot=0.0, a=1.0, col=PAPER, lines=0, ink=0xB9AD8E):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    box(c, -w / 2, -h / 2, w, h, col, 8, a)
    for i in range(lines):
        yy = -h / 2 + h * (i + 1) / (lines + 1)
        c.drawLine(-w * 0.38, yy, w * (0.38 - 0.16 * ((i * 7) % 3 == 1)), yy, pen(ink, max(3, h * 0.02), a))
    c.restore()


def letter(c, x, y, s, rot=0.0, seal=RED, ribbon=False):
    """A folded letter."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    box(c, -90, -58, 180, 116, PAPER, 8)
    c.drawLine(-88, -56, 0, 14, pen(0xB9AD8E, 5))
    c.drawLine(88, -56, 0, 14, pen(0xB9AD8E, 5))
    if ribbon:
        c.drawLine(-88, 0, 88, 0, pen(GOLD, 16))
        c.drawLine(0, -56, 0, 56, pen(GOLD, 16))
        for k in (-1, 1):
            c.drawOval(rect(-22 + k * 30, -30, 44, 34), fill(GOLD))
            c.drawOval(rect(-22 + k * 30, -30, 44, 34), pen(INK, 5))
    c.drawCircle(0, 8, 19, fill(seal))
    c.drawCircle(0, 8, 19, pen(INK, 5))
    c.restore()


def scroll(c, x, y, w, h, a=1.0):
    """A hanging scroll, its top at y."""
    if h < 6:
        return
    box(c, x - w / 2, y, w, h, 0xF3E3B8, 4, a)
    for yy in (y, y + h):
        box(c, x - w / 2 - 22, yy - 17, w + 44, 34, 0xD9BE82, 16, a)


def crate(c, x, y, s, lid=0.0, mark="x", inside=""):
    """The box with a number hiding in it, standing on (x, y). lid: 0 shut .. 1 open."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if lid > 0.01:
        glow(c, 0, -170, 240 * lid, YEL, 0.6 * lid)
        label(c, inside, 0, -150 - 110 * lid, 170, YEL, min(1, lid * 1.5))
    box(c, -88, -160, 176, 160, 0xC98A50, 10)
    for i in (1, 2):
        c.drawLine(-86, -160 + 53 * i, 86, -160 + 53 * i, pen(0x8A5A34, 5))
    for k in (-1, 1):
        c.drawLine(k * 72, -156, k * 72, -4, pen(0x8A5A34, 14))
    c.drawCircle(0, -80, 52, fill(PAPER))
    c.drawCircle(0, -80, 52, pen(INK, 6))
    f = font("it" if mark.isalpha() else "rm", 100)
    c.drawString(mark, -f.measureText(mark) / 2, -56, f, fill(INK))
    c.save()
    c.translate(-92, -160)
    c.rotate(-105 * lid)
    box(c, -6, -26, 196, 32, 0xB87A44, 8)
    c.restore()
    c.restore()


def coin(c, x, y, r=34, a=1.0):
    c.drawCircle(x, y, r, fill(GOLD, a))
    c.drawCircle(x, y, r, pen(INK, 6, a))
    c.drawCircle(x, y, r * 0.66, pen(0xB07F20, 4, a))
    text(c, "1", x, y, r * 1.0, 0x8A5A10, a, "cap")


def scales(c, x, y, tilt, left, right, w=460):
    """A weighing scale. left(c) and right(c) draw on their pans, standing on (0, 0)."""
    c.drawPath(path([(x - 110, y), (x + 110, y), (x + 26, y - 60), (x - 26, y - 60)]), fill(GOLD))
    c.drawPath(path([(x - 110, y), (x + 110, y), (x + 26, y - 60), (x - 26, y - 60)]), pen(INK, 7))
    box(c, x - 14, y - 560, 28, 510, GOLD, 8)
    dx, dy = w * math.cos(math.radians(tilt)), w * math.sin(math.radians(tilt))
    c.drawLine(x - dx, y - 540 - dy, x + dx, y - 540 + dy, pen(INK, 34))
    c.drawLine(x - dx, y - 540 - dy, x + dx, y - 540 + dy, pen(GOLD, 21))
    c.drawCircle(x, y - 540, 26, fill(RED))
    c.drawCircle(x, y - 540, 26, pen(INK, 7))
    for k, f in ((-1, left), (1, right)):
        px, py = x + k * dx, y - 540 + k * dy
        for q in (-1, 1):
            c.drawLine(px, py, px + q * 200, py + 380, pen(CREAM, 6))
        c.save()
        c.translate(px, py + 380)
        f(c)
        c.restore()
        p = skia.Path()
        p.moveTo(px - 230, py + 380)
        p.quadTo(px, py + 450, px + 230, py + 380)
        p.close()
        c.drawPath(p, fill(0xC99A35))
        c.drawPath(p, pen(INK, 7))


def machine(c, x, y, s, t, turn=0.0, smoke=0.0, alarm=0.0, slot="", out=None, shake=0.0):
    """The recipe machine, standing on (x, y): numbers go in at the top, the handle turns, the answer comes out on the right."""
    c.save()
    c.translate(x + shake * 9 * math.sin(t * 47), y + shake * 6 * math.sin(t * 61))
    c.scale(s, s)
    if alarm > 0.01:
        glow(c, 0, -470, 420, 0xFF3B30, 0.7 * alarm * (0.5 + 0.5 * math.sin(t * 14)))
    c.drawPath(path([(-130, -400), (130, -400), (70, -300), (-70, -300)]), fill(0xC99A35))
    c.drawPath(path([(-130, -400), (130, -400), (70, -300), (-70, -300)]), pen(INK, 8))
    box(c, -210, -310, 420, 270, 0x3F7F8C, 24)
    for k in (-1, 1):
        box(c, k * 150 - 26, -46, 52, 46, IRON, 6)
        for yy in (-286, -66):
            c.drawCircle(k * 184, yy, 9, fill(GOLD))
    for gx, gy, r, d in ((-110, -170, 62, 1), (-10, -204, 40, -1.55)):
        c.save()
        c.translate(gx, gy)
        c.rotate(math.degrees(turn) * d)
        for i in range(8):
            c.save()
            c.rotate(45 * i)
            box(c, -11, -r - 10, 22, 24, GOLD, 3)
            c.restore()
        c.drawCircle(0, 0, r, fill(GOLD))
        c.drawCircle(0, 0, r, pen(INK, 6))
        c.drawCircle(0, 0, r * 0.35, fill(INK))
        c.restore()
    box(c, 60, -250, 120, 78, 0x10214A, 10)
    text(c, slot, 120, -211, 46, MINT if not alarm else RED, 1, "cap")
    c.drawPath(path([(200, -150), (300, -110), (300, -50), (200, -60)]), fill(0xC99A35))
    c.drawPath(path([(200, -150), (300, -110), (300, -50), (200, -60)]), pen(INK, 8))
    hx, hy = -250 + 60 * math.sin(turn), -170 - 60 * math.cos(turn)
    c.drawLine(-210, -170, -250, -170, pen(INK, 24))
    c.drawLine(-250, -170, hx, hy, pen(INK, 26))
    c.drawLine(-250, -170, hx, hy, pen(STONE, 13))
    c.drawCircle(hx, hy, 22, fill(RED))
    c.drawCircle(hx, hy, 22, pen(INK, 6))
    if alarm > 0.01:
        c.drawArc(rect(130, -372, 90, 90), 180, 180, True, fill(0xFF3B30))
        c.drawArc(rect(130, -372, 90, 90), 180, 180, True, pen(INK, 7))
    if smoke > 0.01:
        for i in range(14):
            u = (t * 0.55 + i / 14) % 1
            sx = 60 * math.sin(i * 2.3 + t) * (0.4 + u) + (260 if i % 3 == 0 else 0) * (0.6 + u)
            c.drawCircle(sx, -390 - 330 * u + (300 if i % 3 == 0 else 0), 26 + 60 * u, fill(0x8C90A0, 0.8 * (1 - u) * smoke))
    c.restore()
    return x + hx * s, y + hy * s


def dinner(c, x, y, s=1.0):
    """A roast on a plate."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawOval(rect(-88, -20, 176, 34), fill(0xE8ECF6))
    c.drawOval(rect(-88, -20, 176, 34), pen(INK, 6))
    for k in (-1, 1):
        c.drawLine(k * 34, -30, k * 72, -58, pen(INK, 22))
        c.drawLine(k * 34, -30, k * 72, -58, pen(CREAM, 11))
    q = skia.Path()
    q.addOval(rect(-58, -86, 116, 80))
    c.drawPath(q, fill(0xC0713A))
    c.drawPath(q, pen(INK, 6))
    c.drawArc(rect(-40, -76, 60, 40), 190, 90, False, pen(0xE9A66B, 8))
    c.restore()


def roll(c, x, y, s=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    c.drawOval(rect(-50, -32, 100, 64), fill(0xD99A4E))
    c.drawOval(rect(-50, -32, 100, 64), pen(INK, 6))
    for i in (-1, 0, 1):
        c.drawLine(i * 24 - 6, -14, i * 24 + 8, 6, pen(0xF6D9A0, 7))
    c.restore()


def cannon(c, x, y, s=1.0, ang=-25):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.save()
    c.rotate(ang)
    p = path([(-90, -44), (190, -30), (190, 30), (-90, 44)])
    c.drawPath(p, fill(IRON))
    c.drawPath(p, pen(INK, 8))
    box(c, 176, -38, 28, 76, 0x7A839F, 6)
    c.restore()
    c.drawCircle(0, 44, 62, fill(WOOD))
    c.drawCircle(0, 44, 62, pen(INK, 9))
    for i in range(4):
        q = i * PI / 4
        c.drawLine(-52 * math.cos(q), 44 - 52 * math.sin(q), 52 * math.cos(q), 44 + 52 * math.sin(q), pen(INK, 7))
    c.restore()


def treasure_map(c, x, y, s=1.0):
    page(c, x, y, 400 * s, 290 * s, -4, col=0xE9CF94)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    p = skia.Path()
    p.moveTo(-150, 80)
    p.cubicTo(-80, -90, 0, 110, 60, 0)
    p.quadTo(80, -40, 120, -60)
    c.drawPath(p, pen(0x8A5A34, 9, 1, (22, 20)))
    for a, b in ((-1, -1), (-1, 1)):
        c.drawLine(120 + 26 * a, -60 + 26 * b, 120 - 26 * a, -60 - 26 * b, pen(RED, 14))
    c.drawPath(path([(-110, -30), (-80, -90), (-50, -30)]), pen(0x8A5A34, 7))
    c.restore()


def feather(c, x, y, s=1.0, rot=0.0, col=0xFFFFFF):
    """A quill, its point at (x, y)."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    p = skia.Path()
    p.moveTo(0, -70)
    p.cubicTo(-64, -170, -46, -330, 10, -400)
    p.cubicTo(66, -320, 58, -170, 0, -70)
    c.drawPath(p, fill(col))
    c.drawPath(p, pen(INK, 7))
    c.drawLine(0, 0, 6, -350, pen(INK, 9))
    for i in range(5):
        c.drawLine(3, -120 - 46 * i, 34, -150 - 46 * i, pen(mix(col, INK, 0.3), 4))
    c.restore()


def padlock(c, x, y, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawArc(rect(-38, -92, 76, 96), 180, 180, False, pen(INK, 30))
    c.drawArc(rect(-38, -92, 76, 96), 180, 180, False, pen(STONE, 17))
    for k in (-1, 1):
        c.drawLine(k * 38, -44, k * 38, -20, pen(INK, 30))
        c.drawLine(k * 38, -44, k * 38, -20, pen(STONE, 17))
    box(c, -62, -26, 124, 100, GOLD, 14)
    c.drawCircle(0, 16, 14, fill(INK))
    c.drawLine(0, 16, 0, 44, pen(INK, 11))
    c.restore()


def chain(c, x0, y0, x1, y1, sag=0):
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 34))
    for i in range(n + 1):
        u = i / n
        x, y = lerp(x0, x1, u), lerp(y0, y1, u) + sag * 4 * u * (1 - u)
        c.save()
        c.translate(x, y)
        c.rotate(math.degrees(math.atan2(y1 - y0, x1 - x0)) + (90 if i % 2 else 0))
        c.drawOval(rect(-22, -12, 44, 24), pen(INK, 16))
        c.drawOval(rect(-22, -12, 44, 24), pen(STONE, 8))
        c.restore()


def press(c, x, y, s, down):
    """A printing press; down 0..1."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for k in (-1, 1):
        box(c, k * 170 - 28, -560, 56, 560, 0x7A4B2A, 8)
    box(c, -230, -600, 460, 64, 0x8A5A34, 10)
    yy = -330 + 96 * down
    box(c, -26, -540, 52, yy + 540, STONE, 6)
    box(c, -130, yy, 260, 56, IRON, 8)
    c.drawLine(0, yy - 60, 210 - 60 * down, yy - 90, pen(INK, 26))
    c.drawLine(0, yy - 60, 210 - 60 * down, yy - 90, pen(WOOD, 14))
    page(c, 0, -166, 220, 16)
    box(c, -210, -158, 420, 56, 0x8A5A34, 8)
    c.restore()


def tablet(c, x, y, s=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    box(c, -74, -92, 148, 184, 0xC9975B, 26)
    for i in range(5):
        for j in range(4):
            if (i * 3 + j) % 5:
                xx, yy = -46 + 30 * j, -62 + 31 * i
                c.drawPath(path([(xx - 9, yy - 8), (xx + 9, yy - 8), (xx, yy + 3)]), fill(0x7A5228))
                c.drawLine(xx, yy, xx, yy + 12, pen(0x7A5228, 4))
    c.restore()


def cards(c, x, y, s, rot, sign="♦"):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    box(c, -42, -60, 84, 120, 0xFFFFFF, 12)
    if sign == "♦":
        c.drawPath(path([(0, -34), (24, 0), (0, 34), (-24, 0)]), fill(RED))
    elif sign == "♠":
        c.drawPath(path([(0, -36), (26, 4), (-26, 4)]), fill(INK))
        for k in (-1, 1):
            c.drawCircle(k * 14, 8, 15, fill(INK))
        c.drawLine(0, 8, 0, 34, pen(INK, 9))
    else:
        text(c, sign, 0, 0, 46, INK, 1, "cap")
    c.restore()


def number_line(c, y, x0=140, x1=1780, zero=960, unit=150, a=1.0, size=44, lo=-5, hi=5, col=CREAM):
    c.drawLine(x0, y, x1, y, pen(col, 8, a))
    for n in range(lo, hi + 1):
        x = zero + n * unit
        c.drawLine(x, y - 16, x, y + 16, pen(col, 7, a))
        text(c, str(n).replace("-", "−"), x, y + 52, size, col, a, "cap")


# ------------------------------------------------------------------ solids
def solids(c, items, x, y, scale, yaw, pitch, a=1.0):
    """items: (corner, size, colour, see-through 0..1, cuts) boxes in 3D, z up. They must not overlap. Boxes that wind round each other
    have no back-to-front order, so each is first cut at the given planes: cuts = (xs, ys, zs), in the box's own coordinates."""
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    view = (cp * sy, -cp * cy, sp)                                # towards the camera

    def flat(p):
        px, py, pz = p
        return x + scale * (px * cy + py * sy), y - scale * (pz * cp + (px * sy - py * cy) * -sp)
    cells = []
    for lo, sz, col, see, cuts in items:
        hi = [lo[i] + sz[i] for i in range(3)]
        edges = [[lo[i]] + [lo[i] + q for q in sorted(cuts[i]) if 1e-6 < q < sz[i] - 1e-6] + [hi[i]] for i in range(3)]
        for i in range(len(edges[0]) - 1):
            for j in range(len(edges[1]) - 1):
                for k in range(len(edges[2]) - 1):
                    cells.append(((edges[0][i], edges[1][j], edges[2][k]), (edges[0][i + 1], edges[1][j + 1], edges[2][k + 1]), lo, hi, col, see))

    def behind(p, q):                                             # must p be drawn before q?
        for i in range(3):
            if p[1][i] <= q[0][i] + 1e-6:
                return view[i] > 0
            if q[1][i] <= p[0][i] + 1e-6:
                return view[i] < 0
        return False
    left, order = list(cells), []
    while left:
        for q in left:
            if not any(behind(r, q) for r in left if r is not q):
                break
        else:
            q = min(left, key=lambda r: sum((r[0][i] + r[1][i]) * view[i] for i in range(3)))
        left.remove(q)
        order.append(q)
    for lo, hi, blo, bhi, col, see in order:
        for ax, shade in ((0, 0.24), (1, 0.10), (2, -0.12)):
            up = view[ax] > 0
            if abs(view[ax]) < 1e-3:
                continue
            u, v = [i for i in range(3) if i != ax]
            at = hi[ax] if up else lo[ax]

            def corner(cu, cv):
                p = [0, 0, 0]
                p[ax], p[u], p[v] = at, cu, cv
                return flat(p)
            outer = abs(at - (bhi if up else blo)[ax]) < 1e-6
            if not outer:
                continue
            tone = mix(col, INK, shade) if shade > 0 else mix(col, 0xFFFFFF, -shade * 1.6)
            q = path([corner(lo[u], lo[v]), corner(hi[u], lo[v]), corner(hi[u], hi[v]), corner(lo[u], hi[v])])
            c.drawPath(q, fill(tone, a * (1 - see)))
            if see < 0.02 and a > 0.98:
                c.drawPath(q, pen(tone, 1.6))
            for k, (e0, e1) in ((v, ((lo[u], lo[v]), (hi[u], lo[v]))), (v, ((lo[u], hi[v]), (hi[u], hi[v]))), (u, ((lo[u], lo[v]), (lo[u], hi[v]))), (u, ((hi[u], lo[v]), (hi[u], hi[v])))):
                w = e0[1] if k == v else e0[0]
                if abs(w - blo[k]) < 1e-6 or abs(w - bhi[k]) < 1e-6:
                    c.drawLine(*corner(*e0), *corner(*e1), pen(INK, 6, a))
    return flat


def tesseract(c, x, y, s, t, a=1.0, w=1.0):
    """A four-dimensional cube turning; w: how far it has grown into the fourth direction."""
    P = []
    for n in range(16):
        p = [(1 if n >> i & 1 else -1) for i in range(4)]
        p[3] *= w
        for i, j, q in ((0, 3, t * 0.8 * w), (1, 2, 0.5), (0, 2, 0.6 + t * 0.3), (1, 3, t * 0.5 * w)):
            p[i], p[j] = p[i] * math.cos(q) - p[j] * math.sin(q), p[i] * math.sin(q) + p[j] * math.cos(q)
        f = 2.6 / (3.4 - p[3])
        g = 5 / (6 - p[2] * f)
        P.append((x + s * p[0] * f * g, y + s * p[1] * f * g, p[3]))
    for n in range(16):
        for i in range(4):
            m = n | 1 << i
            if m != n and (i < 3 or w > 0.02):
                col = (YEL, RED, MINT, LILAC)[i]
                c.drawLine(P[n][0], P[n][1], P[m][0], P[m][1], pen(INK, 17, a))
                c.drawLine(P[n][0], P[n][1], P[m][0], P[m][1], pen(col, 9, a))
    for px, py, q in P:
        c.drawCircle(px, py, 13, fill(INK, a))
        c.drawCircle(px, py, 9, fill(CREAM, a))


# ------------------------------------------------------------------ places: still pictures, drawn once and kept
_kept = {}


def place(f):
    @functools.wraps(f)
    def g(c, *a):
        key = (f.__name__,) + a
        if key not in _kept:
            s = skia.Surface(W + 400, H + 240)                     # a border, so the picture can shake and move
            q = s.getCanvas()
            q.translate(200, 120)
            f(q, *a)
            _kept[key] = s.makeImageSnapshot()
        c.drawImage(_kept[key], -200, -120)
    return g


def wall(c, top, bottom, floor, y=860):
    for i in range(24):
        c.drawRect(rect(-200, -120 + (y + 120) * i / 24, W + 400, (y + 120) / 24 + 1), fill(mix(top, bottom, i / 23)))
    c.drawRect(rect(-200, y, W + 400, H + 200 - y), fill(floor))
    c.drawLine(-200, y, W + 200, y, pen(mix(floor, INK, 0.5), 8))


def boards(c, y, col):
    for i in range(4):
        c.drawLine(-200, y + 30 + 56 * i, W + 200, y + 30 + 56 * i, pen(mix(col, INK, 0.28), 5))


def shelf(c, x, y, w, seed=1, books=True):
    box(c, x, y, w, 20, 0x6B4326, 4)
    if books:
        q, i = x + 14, seed
        while q < x + w - 50:
            bw, bh = 24 + (i * 37) % 26, 84 + (i * 53) % 50
            if i % 7 != 3:
                box(c, q, y - bh, bw, bh, (0xA3423F, 0x3F6FA3, 0x4F8F62, 0xB88A3A, 0x7A5290)[i % 5], 4)
            q, i = q + bw + 4, i + 1


def window(c, x, y, w, h, sky=0x1B2A5E, moon=False, stars=True):
    p = skia.Path()
    p.addRoundRect(rect(x, y, w, h), w / 2, w / 2)
    p = skia.Op(p, path([(x, y + h / 2), (x + w, y + h / 2), (x + w, y + h), (x, y + h)]), skia.PathOp.kUnion_PathOp)
    c.drawPath(p, fill(sky))
    if stars:
        for i in range(8):
            c.drawCircle(x + 20 + (i * 67) % (w - 40), y + h * 0.25 + (i * 113) % (h * 0.6), 3 + i % 2 * 2, fill(CREAM, 0.8))
    if moon:
        c.drawCircle(x + w * 0.62, y + h * 0.36, w * 0.16, fill(0xFFF1C4))
    c.drawPath(p, pen(0x4A2F22, 16))
    c.drawLine(x + w / 2, y + 4, x + w / 2, y + h, pen(0x4A2F22, 9))
    c.drawLine(x, y + h * 0.55, x + w, y + h * 0.55, pen(0x4A2F22, 9))


@place
def study(c, tone=0):
    a, b, f = ((0x4A2B3A, 0x6B3D42, 0x7A4B2F), (0x2B3A55, 0x3F5670, 0x6A5140), (0x2F4A40, 0x46685A, 0x75522F), (0x23233F, 0x33335A, 0x4A3A4A))[tone]
    wall(c, a, b, f)
    boards(c, 860, f)
    for i in range(3):
        shelf(c, 60, 260 + 170 * i, 380, 3 + 5 * i + tone)
        shelf(c, 1500, 260 + 170 * i, 380, 8 + 4 * i + tone)
    window(c, 850, 130, 220, 330, moon=tone in (0, 3))


def houses(c, y, tones, seed=0, win=0xFFE3A0):
    x, i = -200, seed
    while x < W + 200:
        w, h = 210 + (i * 71) % 120, 330 + (i * 97) % 210
        col = tones[i % len(tones)]
        c.drawRect(rect(x, y - h, w, h), fill(col))
        c.drawRect(rect(x, y - h, w, h), pen(INK, 6))
        c.drawPath(path([(x - 16, y - h), (x + w + 16, y - h), (x + w / 2, y - h - 80)]), fill(0xB5562F))
        c.drawPath(path([(x - 16, y - h), (x + w + 16, y - h), (x + w / 2, y - h - 80)]), pen(INK, 6))
        for a in range(2):
            for b in range(int((h - 110) // 110)):
                p = skia.Path()
                p.addRoundRect(rect(x + w * (0.2 + 0.4 * a), y - h + 40 + 110 * b, w * 0.2, 66), 14, 14)
                c.drawPath(p, fill(win if (i + a + b) % 3 else 0x3A4468))
                c.drawPath(p, pen(INK, 5))
        x, i = x + w, i + 1


@place
def town(c, night=False):
    wall(c, 0x16204A if night else 0x6FB7E0, 0x33406F if night else 0xCDE9F2, 0x6B6478 if night else 0xC9B08A, 800)
    if not night:
        for x, y in ((300, 130), (1250, 90), (1700, 190)):
            for k in (-1, 0, 1):
                c.drawCircle(x + 60 * k, y - 16 * (k == 0), 46, fill(0xFFFFFF, 0.85))
    houses(c, 800, (0xD98E62, 0xE3B873, 0xC97864, 0xD9A78A) if not night else (0x57506F, 0x4B4A6B, 0x5E5570))
    for i in range(26):
        c.drawOval(rect(-180 + 88 * i, 850 + (i * 37) % 150, 66, 20), fill(mix(0xC9B08A if not night else 0x6B6478, INK, 0.14)))


@place
def venice(c):
    wall(c, 0x7CC4E6, 0xE4F1EA, 0x2F8FA3, 720)
    houses(c, 720, (0xE39A7B, 0xEBC98A, 0xD97F72, 0xE8B7A0), 4)
    for i in range(30):
        c.drawLine(-180 + (i * 211) % 2200, 760 + (i * 47) % 280, -100 + (i * 211) % 2200, 760 + (i * 47) % 280, pen(0x8FD3DA, 7, 0.7))


@place
def brescia(c):
    for i in range(30):
        c.drawRect(rect(-200, -120 + 34 * i, W + 400, 35), fill(mix(0x3A1230, 0xE2572F, i / 29)))
    col = 0x1C0F1E
    x, i = -200, 2
    while x < W + 200:
        w, h = 120 + (i * 71) % 130, 200 + (i * 97) % 170
        c.drawPath(path([(x, 1200), (x, 880 - h), (x + w / 2, 820 - h), (x + w, 880 - h), (x + w, 1200)]), fill(col))
        x, i = x + w, i + 1
    c.drawRect(rect(900, 330, 130, 800), fill(col))
    c.drawPath(path([(880, 340), (965, 200), (1050, 340)]), fill(col))
    c.drawLine(965, 220, 965, 140, pen(col, 9))
    c.drawLine(940, 170, 990, 170, pen(col, 9))
    c.drawRect(rect(-200, 860, W + 400, 400), fill(col))


@place
def nave(c, dark=0):
    """Inside a church, looking at the altar."""
    top, mid = (0x1A1C36, 0x2C2F52) if dark else (0x4B4468, 0x8A7A94)
    wall(c, top, mid, 0x3A3450 if dark else 0x8A6E62, 800)
    for k in range(7):                                            # tall windows
        x = 90 + 290 * k
        if k != 3:
            p = skia.Path()
            p.addRoundRect(rect(x - 60, 120, 120, 400), 60, 60)
            c.drawPath(p, fill(0x2F3E78 if dark else 0xF2C66D))
            for j in range(4):
                for i in range(2):
                    c.drawRect(rect(x - 48 + 50 * i, 180 + 80 * j, 44, 70), fill((0x3E7CC9, 0xC0392B, 0x2E9E77, 0xE9B949)[(i + j + k) % 4], 0.28 if dark else 0.75))
            c.drawPath(p, pen(INK, 9))
    c.drawCircle(960, 260, 120, fill(0x2F3E78 if dark else 0xF2C66D))
    for i in range(12):
        q = i * PI / 6
        c.drawPath(path([(960, 260), (960 + 116 * math.cos(q), 260 + 116 * math.sin(q)), (960 + 116 * math.cos(q + 0.42), 260 + 116 * math.sin(q + 0.42))]),
                   fill((0x3E7CC9, 0xC0392B, 0x2E9E77)[i % 3], 0.28 if dark else 0.8))
    c.drawCircle(960, 260, 120, pen(INK, 10))
    st = 0x3D3F62 if dark else 0xC8B8A8
    for x in (-60, 230, 520, 1400, 1690, 1980):
        box(c, x - 40, 40, 80, 770, st, 4)
        box(c, x - 58, 20, 116, 44, mix(st, INK, 0.15), 6)
        box(c, x - 58, 780, 116, 44, mix(st, INK, 0.15), 6)
    for i in range(5):
        c.drawLine(960, 760, -400 + 680 * i, 1250, pen(mix(0x3A3450 if dark else 0x8A6E62, INK, 0.22), 6))


@place
def palace(c):
    wall(c, 0x7A2338, 0xA33A4A, 0x5A3A5E, 820)
    for i in range(-1, 14):
        c.drawRect(rect(i * 150, -120, 60, 940), fill(0x8C2C41))
    for x in (260, 1660):
        window(c, x - 110, 160, 220, 380, 0x7CC4E6, stars=False)
    c.drawPath(path([(780, 820), (1140, 820), (1260, 1200), (660, 1200)]), fill(0xC9A23A))


@place
def swamp(c):
    wall(c, 0x233B45, 0x4F7466, 0x35523F, 700)
    for i in range(16):
        x = -150 + 140 * i
        h = 260 + (i * 83) % 200
        c.drawLine(x, 720, x + 12, 720 - h, pen(0x1D2E30, 26))
        for k in (-1, 1):
            c.drawLine(x + 8, 720 - h * 0.6, x + 8 + k * 70, 720 - h * 0.85, pen(0x1D2E30, 12))
    for i in range(26):
        c.drawOval(rect(-180 + (i * 211) % 2200, 730 + (i * 61) % 330, 170, 26), fill(0x4C7562 if i % 2 else 0x2A4537))


@place
def dark(c):
    """Outside the known numbers."""
    c.clear(skia.Color(9, 9, 26))
    for i in range(170):
        c.drawCircle(-180 + (i * 379) % 2280, -100 + (i * 613) % 1280, 1.5 + i % 3, fill(LILAC if i % 4 else CREAM, 0.25 + 0.1 * (i % 5)))


@place
def shop(c):
    wall(c, 0x3E3A5C, 0x5A5078, 0x6B4A35, 860)
    boards(c, 860, 0x6B4A35)
    for i in range(9):                                            # pages hanging up to dry
        x = 60 + 220 * i
        page(c, x, 170 + 20 * math.sin(i * 1.3), 120, 150, 4 * math.sin(i * 2.1), lines=6)
    c.drawLine(-200, 86, W + 200, 92, pen(CREAM, 5))
