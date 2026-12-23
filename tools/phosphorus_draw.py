"""People, places and things for "The Man Who Boiled Wee to Find Gold": 1600s Hamburg, an alchemist's laboratory, glowing jars, barrels,
matches, atoms and a table of elements. Like duel_draw.py, every function draws on a skia canvas. Import wide_maths first.

person() is duel_draw.man() with a peg for the nose. jar() and lump() glow; glow is always drawn additively, so it shines in dark rooms."""
import math

import numpy as np
import skia

import duel_draw as D
from archimedes_pi import box, label, path
from duel_draw import CREAM, GOLD, H, INK, IRON, LILAC, MINT, PAPER, PI, RED, STONE, W, WOOD, YEL, boards, man, place, rect, shelf, wall, window
from newton_leibniz import SKIN
from pendulum_video import ease, fill, font, lerp, mix, pen, text

GREEN, WEE, SKY = 0x8CFFB4, 0xF2D64B, 0x7CC4E6
FIRE, AIR, EARTH, WATER = 0xFF7A3D, 0xBFE6F5, 0xA9794A, 0x4C9BE8

D.LOOKS.update({                                                  # coat, trim, hair, hat, beard
    "brand": (0x7A5A36, 0xD9C08A, 0x5A4030, None, "short"), "shirt": (0xEFE8D6, 0xD9C08A, 0x5A4030, None, "short"),
    "velvet": (0x5B2A78, GOLD, 0x5A4030, None, "short"), "margaretha": (0xB0476A, CREAM, 0x8A4B28, "scarf", None),
    "wife1": (0x4F8F9E, CREAM, 0xD9A441, "scarf", None), "kunckel": (0x3F6FA3, CREAM, 0x2B211D, "wide", "tache"),
    "kraft": (0xC2352E, YEL, 0x1E1A1C, "feather", "tache"), "boyle": (0x4A4F7A, CREAM, 0xA9764A, None, None),
    "king": (0xA3213F, GOLD, 0x1E1A20, None, "tache"), "duke": (0x2F5FA0, GOLD, 0x7A4B28, "feather", "point"),
    "godfrey": (0x3E9E6E, CREAM, 0xB5562F, None, None), "lavoisier": (0x34456E, GOLD, 0xE9E9EE, None, None),
    "mendeleev": (0x3A3A46, 0x6B7690, 0x9A8F88, None, "long"), "soldier": (0x3F5FA8, CREAM, 0x5A3522, "beret", None),
    "general": (0x8C2F3F, GOLD, 0xC4C9D6, "feather", "tache"), "digger": (0x8A7A4A, 0x5A4A2A, 0x3A2A22, "wide", "bush"),
    "barman": (0xE9E2D0, 0x7A4B2A, 0x3A2A22, None, "tache"), "scientist": (0xF4F6FA, 0x9DB8E8, 0x3A2A22, None, None),
    "modern": (0x4FB0E3, 0xFFC53D, 0x5A3522, None, None), "worker": (0x5B6A8A, CREAM, 0x8A4B28, "scarf", None), "worker2": (0x7A5A72, CREAM, 0x3A2A22, "scarf", None)})
D.SHORT |= {"kraft", "godfrey", "lavoisier", "soldier", "general", "digger", "barman", "modern", "duke", "boyle"}
D.LONGHAIR |= {"margaretha", "wife1", "worker", "worker2"}
D.COLLAR |= {"kraft", "kunckel", "godfrey", "boyle", "king", "duke", "lavoisier"}
D.CURLS |= {"king", "boyle"}


def glow(c, x, y, r, col=GREEN, a=0.5):
    """Light, added to what is under it."""
    if a > 0.004 and r > 1:
        q = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus)
        rgb = [(col >> k) & 255 for k in (16, 8, 0)]
        q.setShader(skia.GradientShader.MakeRadial((x, y), r, [skia.Color(*rgb, int(255 * min(1, a))), skia.Color(*rgb, int(80 * min(1, a))), skia.Color(*rgb, 0)], [0, 0.4, 1]))
        c.drawCircle(x, y, r, q)


def dim(c, a, col=0x05060F):
    if a > 0.004:
        c.drawRect(rect(-300, -300, 2600, 1800), fill(col, min(1, a)))


def person(c, x, y, s, who, la=8, ra=8, look=0.0, mood="ok", t=0.0, talk=False, peg=False, soot=0.0, green=0.0, crown=False, **more):
    def head(c):
        if crown:
            q = path([(-56, -122), (-64, -190), (-32, -156), (0, -200), (32, -156), (64, -190), (56, -122)])
            c.drawPath(q, fill(GOLD))
            c.drawPath(q, pen(INK, 6))
        if more.get("kid"):
            c.scale(1.22, 1.22)
        D.face(c, who, look, mood, t, x, talk, hat=more.get("hat", True), kid=more.get("kid", False), down=more.get("down", 0.0))
        ex = look * 9
        if peg:
            for q in (-1, 1):
                c.drawRoundRect(rect(ex - 8 + 9 * q, -74, 16, 52), 4, 4, fill(0xF2B860))
                c.drawRoundRect(rect(ex - 8 + 9 * q, -74, 16, 52), 4, 4, pen(INK, 5))
            c.drawLine(ex - 17, -44, ex + 17, -44, pen(STONE, 6))
        if soot > 0:
            for i in range(7):
                c.drawCircle(-44 + (i * 31) % 90, -100 + (i * 47) % 84, 9 + i % 3 * 3, fill(0x1E1A20, 0.55 * soot))
        if green > 0.01:
            c.drawRoundRect(rect(-58, -116, 116, 114), 26, 26, fill(GREEN, 0.38 * green))
    man(c, x, y, s, who, la, ra, look, mood, t, talk, head=head, **{k: v for k, v in more.items() if k not in ("hat", "kid", "down")})


def drop(c, x, y, r, col=WEE, a=1.0):
    p = skia.Path()
    p.moveTo(x, y - r * 1.6)
    p.cubicTo(x + r * 0.5, y - r * 0.8, x + r, y - r * 0.3, x + r, y + r * 0.1)
    p.arcTo(rect(x - r, y - r * 0.9, 2 * r, 2 * r), 0, 180, False)
    p.cubicTo(x - r, y - r * 0.3, x - r * 0.5, y - r * 0.8, x, y - r * 1.6)
    c.drawPath(p, fill(col, a))
    c.drawPath(p, pen(INK, max(3, r * 0.16), a))


def barrel(c, x, y, s=1.0, mark=True, stink=0.0, t=0.0):
    """Standing on (x, y), about 230 tall."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    p = skia.Path()
    p.moveTo(-70, -230)
    p.quadTo(-108, -115, -70, 0)
    p.lineTo(70, 0)
    p.quadTo(108, -115, 70, -230)
    p.close()
    c.drawPath(p, fill(0x9A6236))
    for i in (-40, 0, 40):
        c.drawLine(i, -226, i, -4, pen(0x6E4323, 5))
    c.drawPath(p, pen(INK, 7))
    for yy, w in ((-190, 84), (-40, 84)):
        c.drawLine(-w, yy, w, yy, pen(INK, 22))
        c.drawLine(-w, yy, w, yy, pen(STONE, 12))
    c.drawOval(rect(-70, -248, 140, 36), fill(WEE))
    c.drawOval(rect(-70, -248, 140, 36), pen(INK, 7))
    if mark:
        c.drawCircle(0, -112, 44, fill(PAPER))
        c.drawCircle(0, -112, 44, pen(INK, 6))
        drop(c, 0, -104, 21)
    if stink > 0.01:
        for k in (-1, 0, 1):
            q = skia.Path()
            for i in range(20):
                yy = -270 - 12 * i
                xx = k * 42 + 15 * math.sin(i * 0.5 + t * 4 + k)
                q.lineTo(xx, yy) if i else q.moveTo(xx, yy)
            c.drawPath(q, pen(0x9BD35A, 10, 0.75 * stink))
    c.restore()


def bucket(c, x, y, s=1.0, col=STONE, full=True, shine=0.0, t=0.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawArc(rect(-74, -190, 148, 150), 180, 180, False, pen(INK, 16))
    c.drawArc(rect(-74, -190, 148, 150), 180, 180, False, pen(IRON, 7))
    p = path([(-78, -120), (78, -120), (58, 0), (-58, 0)])
    c.drawPath(p, fill(col))
    c.drawPath(p, pen(INK, 7))
    c.drawLine(-70, -78, 70, -78, pen(mix(col, INK, 0.35), 8))
    c.drawOval(rect(-78, -138, 156, 36), fill(WEE if full else mix(col, INK, 0.6)))
    c.drawOval(rect(-78, -138, 156, 36), pen(INK, 7))
    c.restore()
    if shine:
        glow(c, x, y - 120 * s, 330 * s, YEL if shine > 0 else GREEN, 0.7 * abs(shine))


def flames(c, x, y, s, t, hot=0.0, k=1.0):
    """hot: 0 orange .. 1 white."""
    if k < 0.02:
        return
    glow(c, x, y - 60 * s, 330 * s * k, mix(0xFF8A30, 0xFFE8C0, hot), 0.5 * k)
    for size, col in ((1.0, mix(0xF2542D, 0xFFB347, hot)), (0.66, mix(0xFF9A3D, 0xFFE9A0, hot)), (0.36, mix(0xFFE27A, 0xFFFFFF, hot))):
        for i in range(-2, 3):
            h = (120 - 22 * abs(i) + 24 * math.sin(t * 11 + i * 2.1)) * size * s * k
            xx, w = x + i * 38 * s * (0.5 + size / 2), 36 * s * size
            p = skia.Path()
            p.moveTo(xx - w, y)
            p.quadTo(xx - w, y - h * 0.5, xx + 9 * s * math.sin(t * 9 + i), y - h)
            p.quadTo(xx + w, y - h * 0.5, xx + w, y)
            p.close()
            c.drawPath(p, fill(col))


def pot(c, x, y, s, t, level=1.0, col=WEE, fire=1.0, hot=0.0, boil=1.0):
    """A cauldron over a fire, standing on (x, y); returns the middle of its top."""
    flames(c, x, y, 1.15 * s, t, hot, fire)
    c.save()
    c.translate(x, y - 60 * s)
    c.scale(s, s)
    for k in (-1, 1):
        c.drawLine(k * 120, -40, k * 150, 60, pen(INK, 26))
    p = skia.Path()
    p.moveTo(-168, -250)
    p.cubicTo(-250, -40, -140, 0, 0, 0)
    p.cubicTo(140, 0, 250, -40, 168, -250)
    p.close()
    c.drawPath(p, fill(0x3A3F52))
    c.drawPath(p, pen(INK, 9))
    c.drawArc(rect(-150, -170, 120, 130), 120, 70, False, pen(0x6A7088, 12))
    c.drawOval(rect(-188, -286, 376, 72), fill(0x2A2E3E))
    c.save()
    q = skia.Path()
    q.addOval(rect(-168, -278, 336, 56))
    c.clipPath(q, True)
    c.drawOval(rect(-168, -278 + 40 * (1 - level), 336, 56), fill(col))
    if boil > 0:
        for i in range(9):
            v = (t * 1.3 + i * 0.37) % 1
            c.drawCircle(-130 + (i * 61) % 262, -248 + 40 * (1 - level) + (i % 3) * 6 - 5, 20 * v * boil, fill(mix(col, 0xFFFFFF, 0.35), 1 - v))
    c.restore()
    c.drawOval(rect(-188, -286, 376, 72), pen(INK, 9))
    c.restore()
    if boil > 0:
        for i in range(6):
            v = (t * 0.4 + i / 6) % 1
            c.drawCircle(x + (60 * math.sin(i * 2.2 + t)) * s, y - (330 + 260 * v) * s, (22 + 50 * v) * s, fill(mix(col, 0xDDE3EE, 0.7), 0.35 * (1 - v) * boil))
    return x, y - 310 * s


def lump(c, x, y, r, t=0.0, lit=1.0):
    glow(c, x, y, r * 5 * (1 + 0.04 * math.sin(t * 5)), GREEN, 0.75 * lit)
    p = path([(x + r * (1 + 0.16 * math.sin(i * 2.4)) * math.cos(i * PI / 4), y + r * 0.8 * (1 + 0.16 * math.cos(i * 1.7)) * math.sin(i * PI / 4)) for i in range(8)])
    c.drawPath(p, fill(mix(0xCFC7A0, 0xD8FFE4, lit)))
    c.drawPath(p, pen(mix(INK, 0x2F8F5E, lit), max(3, r * 0.16)))


def jar(c, x, y, s, t, lit=1.0, inside=True):
    """A glass jar with a glowing lump, standing on (x, y), about 170 tall."""
    if lit > 0:
        glow(c, x, y - 60 * s, 420 * s * (1 + 0.03 * math.sin(t * 4)), GREEN, 0.75 * lit)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawRoundRect(rect(-58, -138, 116, 138), 26, 26, fill(mix(0x9FC7D6, GREEN, 0.7 * lit), 0.34 + 0.25 * lit))
    c.drawRoundRect(rect(-52, -84, 104, 78), 22, 22, fill(mix(0x7FB4D0, GREEN, lit), 0.4))
    if inside:
        lump(c, 0, -34, 30, t, lit)
    c.drawRoundRect(rect(-58, -138, 116, 138), 26, 26, pen(INK, 7))
    c.drawLine(-36, -106, -36, -48, pen(0xFFFFFF, 9, 0.7))
    box(c, -40, -168, 80, 34, 0xB07A48, 8)
    c.restore()


def spoon(c, x, y, s=1.0, gold=0.0, rot=0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    col = mix(0x7C8296, GOLD, gold)
    c.drawLine(0, 0, 0, 170, pen(INK, 30))
    c.drawOval(rect(-44, -96, 88, 116), fill(col))
    c.drawOval(rect(-44, -96, 88, 116), pen(INK, 8))
    c.drawLine(0, 6, 0, 170, pen(col, 17))
    c.drawArc(rect(-26, -78, 40, 70), 150, 90, False, pen(0xFFFFFF, 7, 0.7))
    c.restore()


def gold_bar(c, x, y, s=1.0, t=0.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for pts, col in (([(-150, 0), (110, 0), (80, -86), (-120, -86)], GOLD), ([(-120, -86), (80, -86), (130, -120), (-70, -120)], 0xFFE08A), ([(110, 0), (160, -34), (130, -120), (80, -86)], 0xB98A28)):
        c.drawPath(path(pts), fill(col))
        c.drawPath(path(pts), pen(INK, 7))
    c.restore()
    for i in range(3):
        k = max(0, math.sin(t * 3 + i * 2.1))
        sparkle(c, x + (-90 + 90 * i) * s, y - (100 - 30 * (i % 2)) * s, 26 * s * k)


def sparkle(c, x, y, r, col=0xFFFFFF):
    if r > 1:
        c.drawPath(path([(x, y - r), (x + r * 0.2, y - r * 0.2), (x + r, y), (x + r * 0.2, y + r * 0.2), (x, y + r), (x - r * 0.2, y + r * 0.2), (x - r, y), (x - r * 0.2, y - r * 0.2)]), fill(col))


def chest(c, x, y, s, coins=1.0, bow=False, t=0.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    p = skia.Path()
    p.moveTo(-150, -130)
    p.quadTo(-160, -270, 0, -270)
    p.quadTo(160, -270, 150, -130)
    p.close()
    c.drawPath(p, fill(0x5A3420))
    c.drawPath(p, pen(INK, 8))
    for i in range(int(26 * coins)):
        cx, cy = -120 + (i * 53) % 240, -128 - (i * 29) % 44 * coins
        c.drawCircle(cx, cy, 25, fill(GOLD))
        c.drawCircle(cx, cy, 25, pen(INK, 5))
    box(c, -160, -130, 320, 130, 0x8A5230, 10)
    for k in (-1, 1):
        c.drawRect(rect(k * 104 - 13, -128, 26, 126), fill(IRON))
    box(c, -24, -118, 48, 52, GOLD, 8)
    if bow:
        for k in (-1, 1):
            q = path([(0, -290), (k * 80, -340), (k * 80, -250)])
            c.drawPath(q, fill(RED))
            c.drawPath(q, pen(INK, 7))
        c.drawCircle(0, -290, 20, fill(RED))
        c.drawCircle(0, -290, 20, pen(INK, 6))
    c.restore()


def card(c, x, y, s, kind, rot=0.0, flip=1.0, a=1.0, t=0.0):
    """One of the four old elements. flip: 0 shows only the edge."""
    col = {"fire": FIRE, "air": AIR, "earth": EARTH, "water": WATER}[kind]
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s * max(0.02, abs(flip)), s)
    box(c, -110, -150, 220, 300, PAPER if flip > 0 else 0x5A3A6A, 20, a)
    if flip > 0:
        c.drawRoundRect(rect(-94, -134, 188, 268), 12, 12, fill(mix(col, 0xFFFFFF, 0.45), a))
        if kind == "fire":
            p = skia.Path()
            p.moveTo(0, -112)
            p.cubicTo(30, -50, 72, -40, 56, 20)
            p.cubicTo(48, 58, -48, 58, -56, 20)
            p.cubicTo(-62, -20, -18, -30, 0, -112)
            c.drawPath(p, fill(col, a))
            c.drawPath(p, pen(INK, 7, a))
        elif kind == "water":
            drop(c, 0, -6, 48, col, a)
        elif kind == "air":
            for i in range(3):
                p = skia.Path()
                p.moveTo(-66, -70 + 42 * i)
                p.cubicTo(-10, -104 + 42 * i, 0, -36 + 42 * i, 66, -70 + 42 * i)
                c.drawPath(p, pen(INK, 20, a))
                c.drawPath(p, pen(0xFFFFFF, 10, a))
        else:
            q = path([(-76, 44), (-20, -84), (12, -30), (30, -56), (76, 44)])
            c.drawPath(q, fill(col, a))
            c.drawPath(q, pen(INK, 7, a))
        text(c, kind.upper(), 0, 98, 46, INK, a, "cap")
    c.restore()


def matchstick(c, x, y, s, t, lit=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    box(c, -12, 0, 24, 330, 0xE9C48A, 3)
    c.drawOval(rect(-24, -34, 48, 66), fill(0xB5352E if lit < 0.5 else 0x3A2222))
    c.drawOval(rect(-24, -34, 48, 66), pen(INK, 6))
    c.restore()
    if lit > 0.02:
        a = math.radians(rot)
        flames(c, x + 4 * math.sin(a), y + 14 * s, 0.72 * s, t, 0.25, lit)


def heart(c, x, y, r, col, a=1.0):
    p = skia.Path()
    p.moveTo(x, y + r)
    p.cubicTo(x - 2.0 * r, y - 0.2 * r, x - 0.9 * r, y - 1.4 * r, x, y - 0.5 * r)
    p.cubicTo(x + 0.9 * r, y - 1.4 * r, x + 2.0 * r, y - 0.2 * r, x, y + r)
    c.drawPath(p, fill(col, a))


def skeleton(c, x, y, s, t, k=1.0, body=0.4):
    """A person made of light, with glowing bones, standing on (x, y)."""
    glow(c, x, y - 220 * s, 420 * s, GREEN, 0.45 * k)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    dark = 0x1D5A48
    for r, q in ((rect(-78, -276, 156, 178), 24), (rect(-58, -400, 116, 114), 30), (rect(-62, -110, 52, 110), 14), (rect(10, -110, 52, 110), 14), (rect(-140, -272, 54, 170), 22), (rect(86, -272, 54, 170), 22)):
        c.drawRoundRect(r, q, q, fill(dark, body + 0.3))
        c.drawRoundRect(r, q, q, pen(GREEN, 5, 0.7))
    b = 0xE4FFEE

    def bone(x0, y0, x1, y1, w=12):
        c.drawLine(x0, y0, x1, y1, pen(b, w, k))
        for px, py in ((x0, y0), (x1, y1)):
            c.drawCircle(px, py, w * 0.85, fill(b, k))
    c.drawLine(0, -282, 0, -112, pen(b, 15, k))
    for i in range(4):
        c.drawArc(rect(-56, -266 + 30 * i, 112, 40), 190, 160, False, pen(b, 9, k))
    for e in (-1, 1):
        bone(e * 60, -262, e * 113, -240)
        bone(e * 113, -240, e * 113, -180)
        bone(e * 113, -172, e * 113, -112)
        bone(e * 36, -106, e * 36, -60, 14)
        bone(e * 36, -52, e * 36, -10, 14)
    c.drawOval(rect(-44, -128, 88, 36), fill(b, k))
    c.drawRoundRect(rect(-42, -388, 84, 70), 32, 32, fill(b, k))
    c.drawRoundRect(rect(-28, -330, 56, 34), 8, 8, fill(b, k))
    for e in (-1, 1):
        c.drawCircle(e * 18, -350, 12, fill(dark, k))
    for i in range(-1, 2):
        c.drawLine(i * 14, -318, i * 14, -302, pen(dark, 4, k))
    c.restore()


def ball(c, x, y, r, col, a=1.0, face=False, t=0.0, mood="ok"):
    c.drawCircle(x, y, r, fill(col, a))
    c.drawCircle(x, y, r, pen(INK, max(3, r * 0.12), a))
    c.drawArc(rect(x - r * 0.68, y - r * 0.68, r * 1.36, r * 1.36), 200, 55, False, pen(0xFFFFFF, r * 0.14, 0.75 * a))
    if face:
        for k in (-1, 1):
            c.drawCircle(x + k * r * 0.32, y - r * 0.1, r * 0.11, fill(INK, a))
        if mood == "ok":
            c.drawArc(rect(x - r * 0.4, y - r * 0.2, r * 0.8, r * 0.6), 20, 140, False, pen(INK, r * 0.09, a))
        else:
            c.drawOval(rect(x - r * 0.15, y + r * 0.2, r * 0.3, r * 0.3), fill(INK, a))


_spots = {}


def nucleus(n):
    """n places for protons, packed together."""
    if n not in _spots:
        rng, pts = np.random.default_rng(n + 1), []
        pts = rng.normal(0, 1, (n, 2)) * 0.6
        for _ in range(600):
            pts *= 0.985
            for i in range(n):
                d = pts[i] - pts
                r = np.hypot(*d.T) + 1e-9
                m = (r < 1.35) & (np.arange(n) != i)
                pts[i] += (d[m] / r[m, None] * (1.35 - r[m, None]) * 0.5).sum(0)
        _spots[n] = sorted(map(tuple, pts), key=lambda p: p[1])
    return _spots[n]


def atom(c, x, y, r, n, t, show=1.0, shells=(), ring=0.0, col=RED):
    """Protons of radius r in the middle, electrons going round in shells."""
    for i, m in enumerate(shells):
        rr = ring * (1 + 0.55 * i)
        c.drawCircle(x, y, rr, pen(CREAM, 4, 0.45))
        for j in range(m):
            q = 2 * PI * j / m + t * (0.9 - 0.2 * i) * (1 if i % 2 else -1)
            c.drawCircle(x + rr * math.cos(q), y + rr * math.sin(q), 11, fill(SKY))
            c.drawCircle(x + rr * math.cos(q), y + rr * math.sin(q), 11, pen(INK, 4))
    for i, (px, py) in enumerate(nucleus(n)):
        k = min(1, max(0, show * n - i))
        if k > 0:
            ball(c, x + px * r, y + py * r - 500 * (1 - ease(k, 0, 1)), r, col, k)


def element(c, x, y, s, name, weight, col, a=1.0, num=None):
    """A card for a chemical element, its middle on (x, y); 150 by 150 at s = 1."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    box(c, -72, -72, 144, 144, col, 16, a)
    text(c, name, 0, -12, 72, INK, a, "cap")
    text(c, weight, 0, 46, 32, INK, 0.8 * a)
    c.restore()


def helix(c, x, y, h, w, t, k=1.0, s=1.0, turns=2.2):
    """A DNA ladder standing up, its middle on (x, y)."""
    n = 26
    rows = []
    for i in range(n + 1):
        v = i / n
        if v > k:
            break
        q = 2 * PI * turns * v + t * 1.3
        rows.append((x + w * math.cos(q), x - w * math.cos(q), y - h / 2 + h * v, math.sin(q)))
    for i, (xa, xb, yy, z) in enumerate(rows):
        m = (xa + xb) / 2
        for q, p, col in ((xa, m, (YEL, LILAC)[i % 2]), (m, xb, (RED, SKY)[i % 2])):
            c.drawLine(q, yy, p, yy, pen(INK, 20 * s, 1))
            c.drawLine(q, yy, p, yy, pen(col, 11 * s, 1))
    for back in (True, False):
        for i in range(len(rows) - 1):
            for e in (0, 1):
                z = rows[i][3] * (1 if e == 0 else -1)
                if (z < 0) == back:
                    a, b = rows[i], rows[i + 1]
                    c.drawLine(a[e], a[2], b[e], b[2], pen(INK, 38 * s))
                    c.drawLine(a[e], a[2], b[e], b[2], pen(mix(GREEN, INK, 0.35 if back else 0), 26 * s))
        for i, r in enumerate(rows):
            for e in (0, 1):
                z = r[3] * (1 if e == 0 else -1)
                if (z < 0) == back and i % 2 == 0:
                    c.drawCircle(r[e], r[2], 23 * s, fill(mix(0xE4FFEE, INK, 0.3 if back else 0)))
                    c.drawCircle(r[e], r[2], 23 * s, pen(INK, 5 * s))
                    if not back:
                        text(c, "P", r[e], r[2], 27 * s, 0x1D6A48, 1, "cap")


def pie(c, x, y, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawPath(path([(-70, 0), (70, 0), (50, 44), (-50, 44)]), fill(STONE))
    c.drawPath(path([(-70, 0), (70, 0), (50, 44), (-50, 44)]), pen(INK, 6))
    c.drawArc(rect(-72, -44, 144, 88), 180, 180, True, fill(0xD99A4E))
    c.drawArc(rect(-72, -44, 144, 88), 180, 180, True, pen(INK, 6))
    for i in (-1, 0, 1):
        c.drawLine(i * 30 - 6, -22, i * 30 + 6, -8, pen(0x8A5A34, 6))
    c.restore()


def bang(c, x, y, r, t, k):
    """A star blowing up: k 0..1."""
    for i in range(44):
        q = i * 2.399
        d = r * k * (0.45 + 0.55 * ((i * 37) % 17) / 17)
        col = (GREEN, YEL, RED, LILAC, CREAM)[i % 5]
        glow(c, x + d * math.cos(q), y + d * math.sin(q), 60 + 40 * (i % 3), col, 0.55 * (1 - 0.55 * k))
        c.drawCircle(x + d * math.cos(q), y + d * math.sin(q), 5 + i % 4 * 2, fill(col, 1 - 0.4 * k))
    glow(c, x, y, r * (0.35 + 0.8 * k), 0xFFE9C0, 0.9 * (1 - k))


def cassiopeia(c, x, y, r, t, a=1.0):
    """A cloud of threads left by an exploded star."""
    glow(c, x, y, r * 1.25, 0x5A7BFF, 0.35 * a)
    rng = np.random.default_rng(6)
    for i in range(130):
        q, d, n = rng.uniform(0, 2 * PI), r * (0.72 + 0.2 * rng.normal()), rng.uniform(0.12, 0.4)
        q += 0.012 * t
        p = skia.Path()
        for j in range(6):
            w = q + n * j / 5
            dd = d * (1 + 0.06 * math.sin(j * 1.7 + i))
            p.lineTo(x + dd * math.cos(w), y + dd * 0.94 * math.sin(w)) if j else p.moveTo(x + dd * math.cos(w), y + dd * 0.94 * math.sin(w))
        c.drawPath(p, pen((GREEN, 0xFF9A5A, 0x7FA8FF, 0xFF6F91, CREAM)[i % 5], 3 + i % 4, 0.7 * a))
    glow(c, x, y, r * 0.16, CREAM, 0.6 * a)


# ------------------------------------------------------------------ places
def bottles(c, x, y, w, seed):
    box(c, x, y, w, 20, 0x5A3822, 4)
    q, i = x + 34, seed
    while q < x + w - 30:
        col = (0x7FB4A0, 0xC98A50, 0x8E6BD1, 0xB5555A, 0x6FA0C9, WEE)[i % 6]
        h = 62 + (i * 41) % 46
        c.drawRoundRect(rect(q - 24, y - h * 0.62, 48, h * 0.62), 20, 20, fill(col, 0.9))
        c.drawRoundRect(rect(q - 24, y - h * 0.62, 48, h * 0.62), 20, 20, pen(INK, 5))
        box(c, q - 9, y - h, 18, h * 0.42, mix(col, 0xFFFFFF, 0.4), 4)
        q, i = q + 58 + (i * 13) % 22, i + 1


@place
def lab(c, night=0):
    """Brand's laboratory."""
    a, b, f = ((0x4A3A34, 0x7A5C48, 0x5E4630), (0x141627, 0x2A2A44, 0x2A2433))[night]
    wall(c, a, b, f)
    for i in range(12):                                           # stones
        for j in range(26):
            if (i * 7 + j * 5) % 4 == 0:
                c.drawRoundRect(rect(-190 + 92 * j + 46 * (i % 2), -100 + 80 * i, 84, 70), 12, 12, pen(mix(a, INK, 0.25), 5))
    boards(c, 860, f)
    for i in range(3):
        bottles(c, 40, 250 + 180 * i, 340, 2 + 5 * i)
        bottles(c, 1540, 250 + 180 * i, 340, 4 + 3 * i)
    window(c, 850, 110, 220, 320, 0x1B2A5E if night else 0xF2C98A, moon=bool(night), stars=bool(night))


@place
def hamburg(c, sky=0):
    """The town across the water: 0 day, 1 night, 2 red and silent."""
    top, low, water = ((0x6FB7E0, 0xD9EDF0, 0x3E86A3), (0x0F1838, 0x2E3B6A, 0x1C2A52), (0x2A0E18, 0xB5422E, 0x3A1420))[sky]
    wall(c, top, low, water, 760)
    tones = ((0xC96B4E, 0xD9A05A, 0xB5574A, 0xE0B98A), (0x453F62, 0x3B3A5C, 0x524A66), (0x1A0C14, 0x1F0E18, 0x170A12))[sky]
    D.houses(c, 762, tones, 5, win=(0x4A5A7A, 0xFFD98A, 0x120810)[sky])
    dark = tones[0]
    for x, h in ((560, 600), (1330, 660)):                        # church towers
        for p, col in ((path([(x - 50, 762), (x - 50, 762 - h * 0.62), (x + 50, 762 - h * 0.62), (x + 50, 762)]), dark),
                       (path([(x - 62, 762 - h * 0.6), (x, 762 - h * 1.05), (x + 62, 762 - h * 0.6)]), (0x4F9A7E, 0x2B5A5C, 0x120810)[sky])):
            c.drawPath(p, fill(col))
            c.drawPath(p, pen(INK, 7))
        c.drawCircle(x, 762 - h * 0.5, 24, fill((PAPER, 0xFFD98A, 0x2A0E18)[sky]))
    if sky == 1:
        for i in range(60):
            c.drawCircle(-180 + (i * 379) % 2280, -100 + (i * 131) % 420, 2 + i % 3, fill(CREAM, 0.7))
    for i in range(26):
        c.drawLine(-180 + (i * 211) % 2200, 800 + (i * 47) % 250, -80 + (i * 211) % 2200, 800 + (i * 47) % 250, pen(mix(water, low, 0.45), 7, 0.7))


@place
def court(c, dark_=0):
    """A grand hall."""
    if not dark_:
        D.palace.__wrapped__(c)
    else:
        wall(c, 0x070814, 0x10122A, 0x0A0B18, 820)
    for x in (80, 560, 1360, 1840):
        box(c, x - 34, -140, 68, 960, (0xE3C98A, 0x181A34)[dark_], 6)


@place
def field(c):
    wall(c, 0x7CC4E6, 0xDDEFE2, 0x7FAE4E, 620)
    for x, y in ((260, 150), (1240, 100), (1690, 210)):
        for k in (-1, 0, 1):
            c.drawCircle(x + 60 * k, y - 16 * (k == 0), 46, fill(0xFFFFFF, 0.9))
    p = skia.Path()
    p.moveTo(-200, 640)
    p.cubicTo(300, 480, 700, 560, 1000, 620)
    p.cubicTo(1400, 520, 1800, 560, 2200, 620)
    p.lineTo(2200, 760)
    p.lineTo(-200, 760)
    c.drawPath(p, fill(0x93BF5E))
    for i in range(60):
        x, y = -180 + (i * 379) % 2300, 700 + (i * 89) % 420
        for k in (-1, 0, 1):
            c.drawLine(x, y, x + 9 * k, y - 22, pen(0x5F8F3A, 5))


@place
def factory(c):
    """A match factory at dusk, in shadow."""
    wall(c, 0x1B1C2E, 0x4A3A48, 0x15151F, 820)
    for i in range(6):
        x = 60 + 320 * i
        c.drawRect(rect(x, 90, 200, 330), fill(0xD98A5A, 0.55))
        for k in range(3):
            c.drawLine(x + 100 * k, 90, x + 100 * k, 420, pen(0x15151F, 12))
            c.drawLine(x, 90 + 165 * k, x + 200, 90 + 165 * k, pen(0x15151F, 12))


@place
def space(c):
    c.clear(skia.Color(6, 7, 20))
    spots = np.random.default_rng(3).random((260, 2))
    for i, (x, y) in enumerate(spots):
        c.drawCircle(-180 + 2280 * x, -100 + 1280 * y, 1.2 + (i % 5) * 0.8, fill(CREAM if i % 4 else SKY, 0.3 + 0.12 * (i % 6)))


@place
def shopfront(c):
    wall(c, 0x1A2348, 0x3A4670, 0x5A5468, 820)
    box(c, 250, 130, 1050, 700, 0x2F5A4A, 8)
    box(c, 210, 90, 1130, 130, 0x23483C, 12)
    text(c, "A. GODFREY, CHEMIST", 775, 156, 78, GOLD, 1, "cap")
    box(c, 310, 270, 560, 420, 0x0F2A2A, 8)
    box(c, 940, 270, 270, 560, 0x7A4B2A, 8)
    box(c, 980, 310, 190, 210, 0x9FD3C0, 6)
