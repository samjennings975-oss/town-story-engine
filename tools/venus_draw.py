"""People, places and things of the 1760s for "The Unluckiest Astronomer Ever": sailors, wigs, ships, telescopes, clouds with faces, the Sun with
Venus on it, a map of the voyages and the Sun, Venus and Earth in 3D. Works like duel_draw.py (people stand on (x, y), about 400 tall at s = 1).

Import wide_maths first. Real numbers, worked out with the PyEphem astronomy program: Venus is 1/32 as wide as the Sun during a transit; in 1769 it
crossed about 0.64 of the way up from the middle; it is 0.289 Earth-Sun distances from us and 0.726 from the Sun, which is 2.5 times as far.
"""
import json
import math
import os

import numpy as np
import skia

import duel_draw as D
from archimedes_pi import box, label, path
from duel_draw import CREAM, GOLD, INK, LILAC, MINT, NIGHT, PAPER, PI, RED, STONE, WOOD, YEL, glow, place, rays, rect, wall
from pendulum_video import ease, fill, font, lerp, mix, pen, rgb, text

W, H = 1920, 1080
SUN, SUN2 = 0xFFC53D, 0xFF9A2E

WIG = 0xE4E6EE
D.LOOKS.update({                                                  # coat, trim, hair, hat, beard
    "legentil": (0x2F6FC0, GOLD, WIG, None, None), "halley": (0x7B2D5B, GOLD, 0x5A3A2A, None, None), "wig1": (0x8C3B4A, CREAM, WIG, None, None),
    "wig2": (0x3F7F5C, GOLD, 0xC9CCD8, None, None), "wig3": (0xC9962F, CREAM, 0xB8BCCB, None, None), "captain": (0x24355E, GOLD, 0x5A3522, None, "short"),
    "pilot": (0x5B7F8C, CREAM, 0x2E2522, "scarf", "tache"), "pilot2": (0xA5613A, CREAM, 0xC98B3A, "beret", "bush"), "sailor": (0x5B87C9, CREAM, 0x8A5A34, "scarf", None),
    "don": (0xA3213F, GOLD, 0x1E1A20, "feather", "point"), "spaniard": (0xE9B949, 0xA3213F, 0x1E1A20, None, "tache"), "doctor": (0x3A3A46, CREAM, WIG, None, None),
    "law": (0x3F7F8C, GOLD, WIG, None, None), "teacher2": (0xF3EBD8, 0xD9742B, 0x1E1A20, None, None), "judge": (0x9C2430, CREAM, WIG, None, None),
    "agent": (0x4F5A3A, 0xB8BCCB, 0x4A2E22, None, "tache"), "bride": (0xF6EEDF, 0xFF9DB0, 0x8A4B28, "scarf", None), "aunt": (0x8E6BD1, CREAM, 0x8A8A94, "scarf", None),
    "nephew": (0xD9742B, YEL, 0x2B211D, None, None), "cook": (0x24355E, CREAM, 0xC9CCD8, None, None), "chappe": (0x2B2B3A, CREAM, 0x5A3A2A, None, None)})
D.SHORT.update(("legentil", "halley", "wig1", "wig2", "wig3", "captain", "pilot", "pilot2", "sailor", "don", "spaniard", "doctor", "law", "agent", "nephew", "cook"))
D.COLLAR.update(("legentil", "halley", "wig1", "wig2", "wig3", "doctor", "law", "cook"))
TRICORNE = {"legentil": 0x2A2340, "captain": 0x1A2038, "spaniard": 0x7A1E30, "cook": 0x1A2038}
WIGS = {"legentil", "halley", "wig1", "wig2", "wig3", "doctor", "law", "judge", "cook"}
SKINS = {"teacher2": 0x9A6238}


def tricorne(c, col=0x2A2340):
    p = skia.Path()
    p.addOval(rect(-54, -184, 108, 92))
    c.drawPath(p, fill(mix(col, 0xFFFFFF, 0.08)))
    c.drawPath(p, pen(INK, 6))
    p = skia.Path()
    p.moveTo(-108, -134)
    p.quadTo(-60, -104, 0, -102)
    p.quadTo(60, -104, 108, -134)
    p.quadTo(74, -172, 44, -138)
    p.quadTo(0, -124, -44, -138)
    p.quadTo(-74, -172, -108, -134)
    c.drawPath(p, fill(col))
    c.drawPath(p, pen(GOLD, 11))
    c.drawPath(p, pen(INK, 5))


def head(who, look=0.0, mood="ok", t=0.0, x=0, talk=False, down=0.0, hat=True, green=0.0):
    def f(c):
        if who == "halley":                                       # a long brown wig, behind
            for k in (-1, 1):
                for i in range(6):
                    c.drawCircle(k * (64 + 5 * i), -110 + 30 * i, 30, fill(0x3A241A))
                    c.drawCircle(k * (64 + 5 * i), -110 + 30 * i, 25, fill(0x5A3A2A))
        old = D.SKIN
        D.SKIN = SKINS.get(who, mix(old, 0x8FCB6B, 0.55 * green) if green else old)
        D.face(c, who, look, mood, t, x, talk, hat=hat, down=down)
        D.SKIN = old
        if who in WIGS and who != "halley":
            hair = D.LOOKS[who][2]
            for k in (-1, 1):
                for i in range(2 if who != "judge" else 4):
                    box(c, k * 67 - 19, -98 + 27 * i, 38, 25, hair, 12)
        if hat and who in TRICORNE:
            tricorne(c, TRICORNE[who])
    return f


def guy(c, x, y, s, who, la=8, ra=8, look=0.0, mood="ok", t=0.0, talk=False, down=0.0, hat=True, green=0.0, **kw):
    old = D.SKIN
    D.SKIN = SKINS.get(who, old)
    D.man(c, x, y, s, who, la, ra, look, mood, t, talk, head=head(who, look, mood, t, x, talk, down, hat, green), **kw)
    D.SKIN = old


def lg(c, x, y, s, *a, **k):
    """Le Gentil."""
    guy(c, x, y, s, "legentil", *a, **k)


# ------------------------------------------------------------------ the sky
def sun(c, x, y, r, t=0.0, face=0.0, beams=0.0, a=1.0):
    if beams:
        rays(c, x, y, r * 2.6, t, YEL, 0.2 * beams)
    glow(c, x, y, r * 1.5, SUN, 0.5 * a)
    q = skia.Paint(AntiAlias=True)
    q.setShader(skia.GradientShader.MakeRadial((x, y), r, [rgb(0xFFE58A, a), rgb(SUN, a), rgb(SUN2, a)], [0, 0.7, 1]))
    c.drawCircle(x, y, r, q)
    if face:
        for k in (-1, 1):
            box(c, x + k * r * 0.34 - r * 0.25, y - r * 0.28, r * 0.5, r * 0.3, INK, r * 0.12)
        c.drawLine(x - r * 0.3, y - r * 0.2, x + r * 0.3, y - r * 0.2, pen(INK, r * 0.07))
        c.drawArc(rect(x - r * 0.4, y - r * 0.2, r * 0.8, r * 0.7), 25, 130, False, pen(INK, r * 0.06))


def chord(R, off):
    return math.sqrt(max(0, R * R - off * off))


def transit(c, x, y, R, u, off=-0.64, dot=1 / 32, trail=True, t=0.0, big=1.0, a=1.0):
    """The Sun with Venus on it; u goes from 0 (coming on) to 1 (gone). Up is north. off: how far down from the middle."""
    sun(c, x, y, R, t, a=a)
    r = R * dot * big
    half = chord(R + r, off * R)
    px, py = x + half - 2 * half * u, y + off * R                   # Venus moves from east (left as seen here is west) to west
    px = 2 * x - px
    if trail and u > 0:
        h2 = chord(R, off * R)
        c.drawLine(x - h2, py, min(px, x + h2), py, pen(RED, max(3, r * 0.4), 0.75 * a))
    if 0 < u < 1:
        c.save()
        d = skia.Path()
        d.addCircle(x, y, R)
        c.clipPath(d, True)
        c.drawCircle(px, py, r, fill(INK, a))
        c.restore()
    return px, py


def cloud(c, x, y, s, t=0.0, mood=None, col=0xF4F6FB, wave=0.0, bag=False, a=1.0):
    """mood: None (no face), "smug", "ok" or "happy"."""
    c.save()
    c.translate(x, y + 5 * math.sin(t * 1.4 + x))
    c.scale(s, s)
    if wave:
        q = math.radians(-60 + 22 * math.sin(t * 9))
        c.drawLine(150, -10, 150 + 90 * math.cos(q), -10 + 90 * math.sin(q), pen(INK, 44, a))
        c.drawLine(150, -10, 150 + 90 * math.cos(q), -10 + 90 * math.sin(q), pen(col, 32, a))
    p = skia.Path()
    for bx, by, r in ((-130, 20, 62), (-60, -34, 84), (40, -50, 92), (130, 4, 72), (0, 30, 74), (70, 34, 66), (-70, 36, 62)):
        q = skia.Path()
        q.addCircle(bx, by, r)
        p = skia.Op(p, q, skia.PathOp.kUnion_PathOp)
    c.drawPath(p, fill(col, a))
    c.drawPath(p, pen(INK, 8, a))
    c.drawArc(rect(-100, -80, 90, 80), 190, 90, False, pen(0xFFFFFF, 9, 0.7 * a))
    if mood:
        for k in (-1, 1):
            if mood == "smug":
                c.drawLine(k * 34 - 13, -14, k * 34 + 13, -14, pen(INK, 10, a))
                c.drawLine(k * 34 - 17, -32 - 3 * k, k * 34 + 17, -32 + 3 * k, pen(INK, 7, a))
            else:
                c.drawCircle(k * 34, -14, 11, fill(INK, a))
        c.drawArc(rect(-26, -10, 52, 36), 15, 150, False, pen(INK, 8, a))
        for k in (-1, 1):
            c.drawCircle(k * 62, 10, 13, fill(0xFF9DB0, 0.7 * a))
    if bag:
        box(c, 130, 60, 110, 76, 0x9A6234, 12)
        c.drawArc(rect(162, 38, 46, 44), 180, 180, False, pen(INK, 9))
    c.restore()


def moon(c, x, y, r, dark=0.0):
    c.drawCircle(x, y, r, fill(0xF3EBC8))
    for a, b, q in ((-0.3, -0.2, 0.2), (0.25, 0.3, 0.26), (0.3, -0.4, 0.13)):
        c.drawCircle(x + a * r, y + b * r, q * r, fill(0xD9CFA6))
    if dark > 0:
        c.save()
        d = skia.Path()
        d.addCircle(x, y, r)
        c.clipPath(d, True)
        c.drawCircle(x - 3.6 * r * (1 - dark), y, r * 1.6, fill(0x7A2B1E, 0.88))
        c.restore()
    c.drawCircle(x, y, r, pen(INK, 7))


def stars(c, n=120, seed=3, a=1.0, ybot=700, t=0.0):
    for i in range(n):
        c.drawCircle(-150 + (i * 379 + seed * 71) % 2240, -80 + (i * 613 + seed * 37) % (ybot + 80), 1.6 + i % 3, fill(CREAM, a * (0.45 + 0.35 * math.sin(t * 2 + i))))


# ------------------------------------------------------------------ places
def grad(c, top, bottom, y0=-120, y1=1200, n=40):
    for i in range(n):
        c.drawRect(rect(-200, y0 + (y1 - y0) * i / n, W + 400, (y1 - y0) / n + 1), fill(mix(top, bottom, i / (n - 1))))


def palm(c, x, y, s, lean=0.0, tone=0.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    tr, lf = mix(0x9A6B3F, INK, tone), mix(0x3FA35C, INK, tone)
    p = skia.Path()
    p.moveTo(0, 0)
    p.quadTo(20 + 60 * lean, -230, 70 + 220 * lean, -430)
    c.drawPath(p, pen(INK, 46))
    c.drawPath(p, pen(tr, 32))
    tx, ty = 70 + 220 * lean, -430
    for q in (-170, -140, -95, -60, -25, 5):
        q = math.radians(q + 40 * lean)
        ex, ey = tx + 210 * math.cos(q), ty + 170 * math.sin(q) + 70
        l = skia.Path()
        l.moveTo(tx, ty)
        l.quadTo((tx + ex) / 2 - 10, (ty + ey) / 2 - 90, ex, ey)
        l.quadTo((tx + ex) / 2, (ty + ey) / 2 - 26, tx, ty)
        c.drawPath(l, fill(lf))
        c.drawPath(l, pen(INK, 6))
    for k in (-1, 1):
        c.drawCircle(tx + 16 * k, ty + 14, 17, fill(0x6B4326))
        c.drawCircle(tx + 16 * k, ty + 14, 17, pen(INK, 5))
    c.restore()


SKIES = {"predawn": (0x0E1838, 0x5A4A7A, 0x3B3A52, 0.45), "day": (0x4FB0E6, 0xC9ECF5, 0xE3C68A, 0.0), "storm": (0x59627A, 0x8F93A3, 0x8A7F6E, 0.35),
         "night": (0x0B1230, 0x24386E, 0x353A5C, 0.5), "dusk": (0x3A2A5E, 0xF08A5B, 0x7A5A5A, 0.25)}


def tower(c, x, y, s, tone=0.0, up=1.0):
    """The observatory: a little white tower on the bricks of the ruined fort."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    br, wh = mix(0xB5643F, INK, tone), mix(0xF1E6CE, INK, tone)
    pts = [(-260, 0), (-260, -90), (-210, -90), (-210, -130), (-150, -130), (-150, -170), (170, -170), (170, -120), (230, -120), (230, -60), (280, -60), (280, 0)]
    c.drawPath(path(pts), fill(br))
    c.save()
    c.clipPath(path(pts), True)
    for j in range(6):
        c.drawLine(-280, -30 * j, 300, -30 * j, pen(mix(br, INK, 0.35), 4))
        for i in range(10):
            c.drawLine(-280 + 62 * i + 31 * (j % 2), -30 * j, -280 + 62 * i + 31 * (j % 2), -30 * j - 30, pen(mix(br, INK, 0.35), 4))
    c.restore()
    c.drawPath(path(pts), pen(INK, 8))
    n = 5
    for i in range(n):
        k = max(0, min(1, up * n - i))
        if k > 0:
            box(c, -120, -170 - 64 * (i + 1) - 200 * (1 - k), 240, 66, wh, 4)
    if up >= 1:
        for k in (-1, 0, 1):
            box(c, k * 74 - 22, -420, 44, 90, mix(0x2A3A66, INK, tone), 20)
        box(c, -150, -520, 300, 34, br, 4)
        for k in range(5):
            box(c, -146 + 64 * k, -552, 36, 36, wh, 3)
    c.restore()


@place
def pondi(c, sky="day", wind=0.0, house=True):
    a, b, g, tone = SKIES[sky]
    grad(c, a, b, -120, 760)
    c.drawRect(rect(-200, 640, W + 400, 200), fill(mix(b, 0x1F6F9A if sky == "day" else 0x1E2A50, 0.75)))
    c.drawRect(rect(-200, 740, W + 400, 700), fill(g))
    c.drawLine(-200, 740, W + 200, 740, pen(mix(g, INK, 0.5), 8))
    for i in range(40):
        c.drawOval(rect(-180 + (i * 311) % 2280, 780 + (i * 97) % 330, 44, 10), fill(mix(g, INK, 0.16)))
    if house:
        tower(c, 1560, 800, 0.95, tone)
    palm(c, 150, 830, 1.15, wind, tone)
    palm(c, 420, 780, 0.85, wind * 0.9 + 0.08, tone)


@place
def beach(c, sky="day", side=1):
    a, b, g, tone = SKIES[sky]
    grad(c, a, b, -120, 640)
    c.drawRect(rect(-200, 560, W + 400, 300), fill(mix(0x1F8FB0, INK, tone)))
    for i in range(24):
        x, y = -180 + (i * 311) % 2280, 590 + (i * 47) % 150
        c.drawLine(x, y, x + 80, y, pen(mix(0x8FE0E6, INK, tone), 6))
    p = skia.Path()
    p.moveTo(-200, 800)
    p.cubicTo(400, 720, 900, 820, 2120, 740)
    p.lineTo(2120, 1300)
    p.lineTo(-200, 1300)
    p.close()
    c.drawPath(p, fill(mix(0xF0D79A, INK, tone)))
    c.drawPath(p, pen(mix(0xB99A5E, INK, tone), 8))
    if side == 1:
        palm(c, 1640, 850, 1.25, -0.5, tone)
        palm(c, 1780, 900, 1.0, 0.1, tone)
    else:
        palm(c, 180, 860, 1.25, 0.4, tone)


@place
def room(c, night=True, dim=0.0):
    wall(c, mix(0x2B3A66, INK, dim), mix(0x46588A, INK, dim), mix(0x6B4A35, INK, dim), 820)
    D.boards(c, 820, mix(0x6B4A35, INK, dim))
    D.window(c, 1430, 130, 240, 340, 0x101A3C if night else 0x6FB7E0, moon=False, stars=night)


@place
def snow(c):
    grad(c, 0x5FA9DE, 0xE4F2FA, -120, 800)
    for x, h, w, col in ((260, 560, 620, 0x7F93B8), (1650, 620, 720, 0x7F93B8), (900, 500, 760, 0x95A8CA)):
        c.drawPath(path([(x - w, 900), (x, 900 - h), (x + w, 900)]), fill(col))
        c.drawPath(path([(x - w, 900), (x, 900 - h), (x + w, 900)]), pen(INK, 7))
        c.drawPath(path([(x, 900 - h), (x - w * 0.3, 900 - h * 0.7), (x - w * 0.12, 900 - h * 0.76), (x, 900 - h * 0.64), (x + w * 0.14, 900 - h * 0.78), (x + w * 0.3, 900 - h * 0.7)]), fill(0xFFFFFF))
    p = skia.Path()
    p.moveTo(-200, 900)
    p.cubicTo(400, 860, 760, 660, 1100, 680)
    p.cubicTo(1400, 700, 1700, 840, 2120, 880)
    p.lineTo(2120, 1300)
    p.lineTo(-200, 1300)
    p.close()
    c.drawPath(p, fill(0xF6FAFF))
    c.drawPath(p, pen(INK, 7))


def waves(c, t, y, tone="day", amp=16, rows=6, speed=1.0):
    base, tip = {"day": (0x1F7FB0, 0x7FD3E6), "storm": (0x2A3A55, 0x8A9BB8), "dusk": (0x4A3560, 0xF0A070), "night": (0x14234E, 0x4A64A0)}[tone]
    for j in range(rows):
        yy = y + 62 * j
        p = skia.Path()
        p.moveTo(-200, 1300)
        for i in range(48):
            x = -200 + 50 * i
            p.lineTo(x, yy + amp * (1 + 0.25 * j) * math.sin(x * 0.012 + t * speed * (1.3 + 0.2 * j) * (1 if j % 2 else -1) + j * 1.7))
        p.lineTo(2150, 1300)
        p.close()
        c.drawPath(p, fill(mix(base, INK, 0.07 * j)))
        c.drawPath(p, pen(mix(base, tip, 0.8 - 0.1 * j), 6))


def sky(c, name):
    a, b, _, _ = SKIES[name]
    c.drawRect(rect(-300, 700, W + 600, 800), fill(b))
    grad(c, a, b, -120, 760, 30)


# ------------------------------------------------------------------ ships and the sea
def frigate(c, x, y, s, tilt=0.0, flag="fr", face=1, crew=None):
    """A sailing ship, its waterline at (x, y), about 520 long at s = 1. crew(c) draws on the deck at (0, -70)."""
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(s * face, s)
    c.drawLine(210, -70, 330, -150, pen(INK, 18))
    c.drawLine(210, -70, 330, -150, pen(0x7A4B2A, 10))
    for mx, hh, ww in ((-130, 330, 84), (20, 420, 104), (150, 340, 80)):
        c.drawLine(mx, -60, mx, -hh - 40, pen(INK, 18))
        c.drawLine(mx, -60, mx, -hh - 40, pen(0x7A4B2A, 10))
        for k, (a, b) in enumerate(((0.32, 0.66), (0.70, 0.98))):
            w1, w0 = ww * (1 - 0.18 * k), ww * (0.86 - 0.18 * k)
            y1, y0 = -hh * a - 30, -hh * b - 30
            p = skia.Path()
            p.moveTo(mx - w0, y0)
            p.lineTo(mx + w0, y0)
            p.quadTo(mx + w1 + 22, (y0 + y1) / 2, mx + w1, y1)
            p.quadTo(mx, y1 - 18, mx - w1, y1)
            p.quadTo(mx - w0 + 18, (y0 + y1) / 2, mx - w0, y0)
            c.drawPath(p, fill(0xF7EFD9))
            c.drawPath(p, pen(INK, 6))
    fx, fy = 20, -460
    cols = {"fr": (0xFFFFFF, 0xFFFFFF, 0xFFFFFF), "uk": (0xC8102E, 0xFFFFFF, 0xC8102E), "es": (0xAA151B, 0xF1BF00, 0xAA151B)}[flag]
    for i, q in enumerate(cols):
        c.drawRect(rect(fx - 78, fy + 16 * i, 78, 16), fill(q))
    if flag == "fr":                                              # the king's white flag, with gold lilies
        for i, j in ((-60, 14), (-38, 30), (-18, 14)):
            c.drawCircle(fx + i, fy + j, 5, fill(GOLD))
    c.drawRect(rect(fx - 78, fy, 78, 48), pen(INK, 5))
    if crew:
        c.save()
        c.translate(0, -66)
        crew(c)
        c.restore()
    p = skia.Path()
    p.moveTo(-250, -120)
    p.lineTo(-170, -112)
    p.lineTo(-160, -72)
    p.lineTo(170, -72)
    p.lineTo(236, -92)
    p.quadTo(220, 20, 150, 50)
    p.lineTo(-190, 50)
    p.quadTo(-240, 0, -250, -120)
    c.drawPath(p, fill(0x8A5430))
    c.drawPath(p, pen(INK, 8))
    c.drawLine(-236, -40, 212, -40, pen(GOLD, 12))
    for i in range(7):
        box(c, -190 + 56 * i, -22, 24, 22, 0x2A1A14, 3)
    c.restore()


def deck(c, t, roll=0.0, tone="day"):
    """Standing on board: sky, sea, a rail, and a wooden floor at y = 850. Draw inside the same rotation as the people."""
    for i in range(14):
        x = -160 + 170 * i
        box(c, x, 700, 26, 150, 0x8A5430, 6)
    box(c, -300, 676, 2520, 34, 0xA5683C, 6)
    c.drawRect(rect(-300, 850, 2520, 500), fill(0xB9824E))
    c.drawLine(-300, 850, 2220, 850, pen(INK, 8))
    for i in range(6):
        c.drawLine(-300, 885 + 45 * i, 2220, 885 + 45 * i, pen(0x8A5A34, 5))


# ------------------------------------------------------------------ things
def scope(c, x, y, s, ang=-35, bow=False, legs=True, face=1, col=GOLD):
    """A brass telescope on three legs, standing on (x, y). It looks up to the right (face=1). Its eyepiece is about 215 up."""
    c.save()
    c.translate(x, y)
    c.scale(s * face, s)
    if legs:
        for k in (-80, 0, 84):
            c.drawLine(0, -230, k, 0, pen(INK, 22))
            c.drawLine(0, -230, k, 0, pen(0x7A4B2A, 12))
    c.translate(0, -240)
    c.rotate(ang)
    box(c, -150, -16, 90, 32, mix(col, INK, 0.2), 6)
    box(c, -70, -24, 150, 48, col, 8)
    box(c, 70, -32, 180, 64, col, 8)
    for q in (-70, 70, 234):
        box(c, q - 8, -38 if q > 0 else -28, 18, 76 if q > 0 else 56, mix(col, 0xFFFFFF, 0.35), 5)
    c.drawLine(90, -16, 220, -16, pen(0xFFF1C4, 7, 0.8))
    if bow:
        for k in (-1, 1):
            c.drawPath(path([(40, 0), (40 + k * 60, -46), (40 + k * 60, 40)]), fill(RED))
            c.drawPath(path([(40, 0), (40 + k * 60, -46), (40 + k * 60, 40)]), pen(INK, 6))
        c.drawCircle(40, 0, 16, fill(RED))
        c.drawCircle(40, 0, 16, pen(INK, 6))
    c.restore()


def clock(c, x, y, r, hours, mins=None):
    """A clock face. hours may be a fraction (6.5 is half past six)."""
    c.drawCircle(x, y, r, fill(PAPER))
    c.drawCircle(x, y, r, pen(GOLD, r * 0.13))
    c.drawCircle(x, y, r * 1.07, pen(INK, 7))
    for i in range(12):
        q = i * PI / 6
        c.drawLine(x + r * 0.76 * math.sin(q), y - r * 0.76 * math.cos(q), x + r * 0.86 * math.sin(q), y - r * 0.86 * math.cos(q), pen(INK, r * (0.06 if i % 3 == 0 else 0.03)))
    for q, l, w in ((hours * PI / 6, 0.45, 0.09), (hours * 2 * PI, 0.68, 0.055)):
        c.drawLine(x, y, x + r * l * math.sin(q), y - r * l * math.cos(q), pen(INK, r * w))
    c.drawCircle(x, y, r * 0.07, fill(RED))


def pendulum_clock(c, x, y, s, t, swing=16, sick=0.0):
    """A tall clock with a face, standing on (x, y)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    box(c, -90, -470, 180, 470, 0x7A4B2A, 10)
    c.drawPath(path([(-110, -466), (110, -466), (0, -560)]), fill(0x8A5A34))
    c.drawPath(path([(-110, -466), (110, -466), (0, -560)]), pen(INK, 7))
    box(c, -56, -290, 112, 250, 0x2A1A14, 10)
    c.save()
    c.translate(0, -284)
    c.rotate(swing * math.sin(t * 4))
    c.drawLine(0, 0, 0, 180, pen(GOLD, 8))
    c.drawCircle(0, 180, 26, fill(GOLD))
    c.drawCircle(0, 180, 26, pen(INK, 6))
    c.restore()
    f = mix(PAPER, 0x9ACB6B, sick)
    c.drawCircle(0, -376, 72, fill(f))
    c.drawCircle(0, -376, 72, pen(INK, 7))
    for k in (-1, 1):
        if sick > 0.5:
            for g in (-1, 1):
                c.drawLine(k * 28 - 10, -390 - 10 * g, k * 28 + 10, -390 + 10 * g, pen(INK, 6))
        else:
            c.drawCircle(k * 28, -390, 8, fill(INK))
    if sick > 0.5:
        c.drawOval(rect(-18, -362, 36, 30), fill(0x7A2230))
    else:
        c.drawArc(rect(-22, -376, 44, 26), 15, 150, False, pen(INK, 6))
    c.restore()


def trunk(c, x, y, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    box(c, -130, -110, 260, 110, 0x9A5A34, 10)
    box(c, -136, -142, 272, 50, 0xB06C40, 18)
    for k in (-1, 1):
        box(c, k * 84 - 14, -142, 28, 142, GOLD, 4)
    box(c, -20, -108, 40, 38, GOLD, 6)
    c.restore()


def steak(c, x, y, s, t=0.0, evil=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    c.drawOval(rect(-250, 10, 500, 120), fill(0xE8ECF6))
    c.drawOval(rect(-250, 10, 500, 120), pen(INK, 9))
    p = skia.Path()
    p.moveTo(-180, 20)
    p.cubicTo(-230, -120, -80, -180, 30, -150)
    p.cubicTo(150, -170, 230, -60, 180, 30)
    p.cubicTo(120, 90, -120, 90, -180, 20)
    c.drawPath(p, fill(0xF1C9A8))
    c.drawPath(p, pen(INK, 9))
    c.save()
    c.scale(0.86, 0.82)
    c.translate(0, -8)
    c.drawPath(p, fill(0xA5402E))
    c.restore()
    for k in (-1, 1):
        c.drawCircle(k * 58, -58, 27, fill(YEL if evil else 0xFFFFFF))
        c.drawCircle(k * 58, -58, 27, pen(INK, 6))
        c.drawCircle(k * 58 + 6 * math.sin(t * 2), -54, 11, fill(INK))
        c.drawLine(k * 96, -108, k * 28, -80, pen(INK, 13))
    m = skia.Path()
    m.moveTo(-80, -14)
    m.quadTo(0, 60, 80, -14)
    m.quadTo(0, 22, -80, -14)
    c.drawPath(m, fill(0xFFFFFF))
    c.drawPath(m, pen(INK, 6))
    for i in range(-3, 4):
        c.drawLine(i * 18, 6 - abs(i) * 3, i * 18, 24 - abs(i) * 6, pen(INK, 4))
    c.restore()


def shell(c, x, y, s, kind=0, rot=0.0):
    col = (0xFF9DB0, 0xF6D9A0, 0xC9B8FF, 0x9FE0D0, 0xF1B48A)[kind % 5]
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    if kind % 2 == 0:                                             # a fan
        p = skia.Path()
        p.moveTo(-10, 26)
        p.cubicTo(-60, 10, -52, -44, 0, -46)
        p.cubicTo(52, -44, 60, 10, 10, 26)
        p.close()
        c.drawPath(p, fill(col))
        c.drawPath(p, pen(INK, 6))
        for i in (-2, -1, 0, 1, 2):
            c.drawLine(i * 3, 20, i * 19, -34 + abs(i) * 7, pen(mix(col, INK, 0.3), 4))
    else:                                                         # a cowrie
        c.drawOval(rect(-42, -28, 84, 56), fill(col))
        c.drawOval(rect(-42, -28, 84, 56), pen(INK, 6))
        c.drawLine(-26, 2, 26, 2, pen(INK, 6))
        for i in range(-2, 3):
            c.drawLine(i * 10, -5, i * 10, 9, pen(INK, 3))
    c.restore()


def heap(c, x, y, n, s=1.0):
    """A pile of shells, bottom row first."""
    k, row, w = 0, 0, max(2, int(math.sqrt(2 * n)) + 1)
    while k < n and w > 0:
        for i in range(w):
            if k >= n:
                break
            shell(c, x + s * 62 * (i - (w - 1) / 2), y - s * (24 + 44 * row), 0.8 * s, k * 3 + row, (k * 47) % 60 - 30)
            k += 1
        row, w = row + 1, w - 1


def crab(c, x, y, s, t):
    c.save()
    c.translate(x + 12 * math.sin(t * 3), y)
    c.scale(s, s)
    for k in (-1, 1):
        for i in range(3):
            c.drawLine(k * 40, -20, k * (78 + 10 * i), 4 + 4 * math.sin(t * 12 + i), pen(INK, 9))
        c.drawLine(k * 44, -34, k * 88, -74, pen(INK, 18))
        c.drawLine(k * 44, -34, k * 88, -74, pen(0xE8553D, 10))
        c.drawCircle(k * 90, -84, 22, fill(0xE8553D))
        c.drawCircle(k * 90, -84, 22, pen(INK, 6))
        c.drawPath(path([(k * 90, -84), (k * 82, -112), (k * 104, -110)]), fill(INK))
        c.drawLine(k * 16, -54, k * 18, -80, pen(INK, 8))
        c.drawCircle(k * 18, -84, 11, fill(0xFFFFFF))
        c.drawCircle(k * 18, -84, 5, fill(INK))
    c.drawOval(rect(-58, -62, 116, 62), fill(0xE8553D))
    c.drawOval(rect(-58, -62, 116, 62), pen(INK, 7))
    c.drawArc(rect(-16, -40, 32, 20), 15, 150, False, pen(INK, 5))
    c.restore()


def camel(c, x, y, s, t):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    col = 0xD9A860
    for lx in (-90, -50, 50, 90):
        box(c, lx - 12, -120, 24, 120, mix(col, INK, 0.1), 8)
    p = skia.Path()
    p.moveTo(-130, -110)
    p.cubicTo(-150, -200, -90, -190, -70, -220)
    p.cubicTo(-50, -290, 0, -290, 20, -220)
    p.cubicTo(40, -190, 110, -210, 120, -180)
    p.lineTo(150, -270)
    p.lineTo(190, -262)
    p.lineTo(160, -120)
    p.cubicTo(120, -80, -110, -80, -130, -110)
    c.drawPath(p, fill(col))
    c.drawPath(p, pen(INK, 8))
    box(c, 138, -318, 104, 58, col, 24)
    c.drawCircle(184, -296, 7, fill(INK))
    c.drawLine(172, -312, 200, -308, pen(INK, 6))
    c.drawArc(rect(196, -296, 36, 20), 20, 120, False, pen(INK, 5))
    c.restore()


def signpost(c, x, y, s, left, right, k=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    box(c, -18, -520, 36, 520, 0x8A5A34, 6)
    for word, side, yy, col in ((left, -1, -470, 0xD9A860), (right, 1, -340, 0xE9B949)):
        if not word:
            continue
        w = max(250, font("cap", 78).measureText(word) + 70)
        p = path([(side * -40, yy - 56), (side * w, yy - 56), (side * (w + 56), yy), (side * w, yy + 56), (side * -40, yy + 56)])
        c.drawPath(p, fill(col))
        c.drawPath(p, pen(INK, 8))
        text(c, word, side * (w - 20) / 2, yy, 78, INK, 1, "cap")
    c.restore()


def cat(c, x, y, s, t, asleep=True):
    """A curled up cat on a cushion."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    col, br = 0xF0A04B, 1 + 0.03 * math.sin(t * 2)
    c.drawOval(rect(-92, -86 * br, 184, 90 * br), fill(col))
    c.drawOval(rect(-92, -86 * br, 184, 90 * br), pen(INK, 7))
    for i in (-1, 0, 1):
        c.drawLine(20 + 22 * i, -82, 26 + 22 * i, -56, pen(0xC9702B, 9))
    c.drawPath(path([(-98, -76), (-92, -124), (-62, -94), (-40, -94), (-14, -124), (-8, -76)]), fill(col))
    c.drawPath(path([(-98, -76), (-92, -124), (-62, -94), (-40, -94), (-14, -124), (-8, -76)]), pen(INK, 7))
    c.drawOval(rect(-102, -104, 98, 76), fill(col))
    c.drawOval(rect(-102, -104, 98, 76), pen(INK, 6))
    for k in (-1, 1):
        if asleep:
            c.drawArc(rect(-54 + k * 22 - 10, -80, 20, 14), 10, 160, False, pen(INK, 5))
        else:
            c.drawCircle(-54 + k * 22, -70, 7, fill(INK))
    c.drawPath(path([(-60, -58), (-48, -58), (-54, -50)]), fill(0xFF7466))
    c.drawArc(rect(-10, -40, 110, 44), 20, 130, False, pen(INK, 22))
    c.drawArc(rect(-10, -40, 110, 44), 20, 130, False, pen(col, 12))
    c.restore()


def armchair(c, x, y, s, col=0xA3213F):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for k in (-1, 1):
        box(c, k * 110 - 14, -40, 28, 40, WOOD, 4)
    box(c, -120, -340, 240, 280, col, 50)
    box(c, -100, -170, 200, 70, mix(col, 0xFFFFFF, 0.12), 20)
    for k in (-1, 1):
        box(c, k * 130 - 32, -220, 64, 180, mix(col, INK, 0.12), 26)
    box(c, -120, -104, 240, 64, mix(col, INK, 0.12), 10)
    c.restore()


def shut_door(c, x, y, s, ribbon=False, open_=0.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    box(c, -150, -520, 300, 520, 0x4A2F22, 8)
    box(c, -130, -500, 260, 500, 0x8A5A34, 6)
    for i in range(2):
        for k in (-1, 1):
            box(c, k * 62 - 46, -470 + 230 * i, 92, 190, 0x9A6A40, 6)
    c.drawCircle(100, -240, 14, fill(GOLD))
    c.drawCircle(100, -240, 14, pen(INK, 5))
    if ribbon:
        for k in (-1, 1):
            p = path([(0, -380), (k * 74, -426), (k * 74, -336)])
            c.drawPath(p, fill(0x15151F))
            c.drawPath(p, pen(0x6A6A80, 5))
            c.drawPath(path([(0, -380), (k * 14, -376), (k * 50, -250), (k * 20, -256)]), fill(0x15151F))
        c.drawCircle(0, -380, 20, fill(0x15151F))
        c.drawCircle(0, -380, 20, pen(0x6A6A80, 5))
    c.restore()


def bed(c, x, y, s):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    box(c, -420, -260, 40, 260, WOOD, 8)
    box(c, 380, -190, 40, 190, WOOD, 8)
    box(c, -400, -110, 800, 60, 0xE8ECF6, 12)
    box(c, -376, -156, 190, 66, 0xFFFFFF, 26)
    c.restore()


def bird(c, x, y, s, t):
    c.save()
    c.translate(x, y + 5 * abs(math.sin(t * 6)))
    c.scale(s, s)
    c.drawPath(path([(-70, -30), (-24, -46), (-24, -20)]), fill(0x2F6FC0))
    c.drawOval(rect(-44, -66, 88, 62), fill(0x4FA3E6))
    c.drawOval(rect(-44, -66, 88, 62), pen(INK, 6))
    c.drawCircle(26, -70, 26, fill(0x4FA3E6))
    c.drawCircle(26, -70, 26, pen(INK, 6))
    o = 8 * max(0, math.sin(t * 18))
    c.drawPath(path([(48, -76), (82, -72 - o), (50, -66)]), fill(YEL))
    c.drawPath(path([(48, -70), (78, -64 + o), (50, -60)]), fill(0xE9A030))
    c.drawCircle(32, -76, 5, fill(INK))
    for k in (-1, 1):
        c.drawLine(k * 10, -6, k * 10, 10, pen(INK, 5))
    c.restore()


def duck(c, x, y, s, t):
    c.save()
    c.translate(x, y + 4 * math.sin(t * 2 + x))
    c.scale(s, s)
    p = skia.Path()
    p.moveTo(-70, -34)
    p.quadTo(-40, 10, 20, 6)
    p.quadTo(66, 0, 60, -36)
    p.quadTo(0, -24, -70, -34)
    c.drawPath(p, fill(0xFFFFFF))
    c.drawPath(p, pen(INK, 6))
    c.drawCircle(46, -56, 26, fill(0xFFFFFF))
    c.drawCircle(46, -56, 26, pen(INK, 6))
    c.drawPath(path([(68, -62), (104, -54), (68, -46)]), fill(0xFF9A3D))
    c.drawPath(path([(68, -62), (104, -54), (68, -46)]), pen(INK, 5))
    c.drawCircle(52, -62, 5, fill(INK))
    c.restore()


def ticket(c, x, y, s, words, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    p = skia.Path()
    p.addRoundRect(rect(-190, -90, 380, 180), 16, 16)
    for k in (-1, 1):
        q = skia.Path()
        q.addCircle(k * 190, 0, 30)
        p = skia.Op(p, q, skia.PathOp.kDifference_PathOp)
    c.drawPath(p, fill(GOLD))
    c.drawPath(p, pen(INK, 9))
    c.drawRoundRect(rect(-150, -70, 300, 140), 8, 8, pen(0xB07F20, 5))
    text(c, words, 0, 14, 92, INK, 1, "cap")
    text(c, "VENUS", 0, -44, 36, 0x8A5A10, 1, "cap")
    c.restore()


def calendar(c, x, y, s, top, big, flip=0.0, art=None):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    box(c, -170, -190, 340, 380, PAPER, 14)
    box(c, -170, -190, 340, 92, RED, 14)
    text(c, top, 0, -144, 58, CREAM, 1, "cap")
    if art:
        art(c)
    else:
        f = font("cap", 100)
        text(c, big, 0, 46, min(170, 100 * 290 / f.measureText(big)), INK, 1, "cap")
    if 0 < flip < 1:
        c.save()
        c.translate(0, -98)
        c.scale(1, math.cos(flip * PI))
        box(c, -170, 0, 340, 288, mix(PAPER, INK, 0.1), 8)
        c.restore()
    for k in (-1, 1):
        c.drawLine(k * 90, -216, k * 90, -170, pen(INK, 18))
        c.drawLine(k * 90, -216, k * 90, -170, pen(STONE, 9))
    c.restore()


def thumb(c, x, y, s):
    """A big thumb, pointing up, its middle at (x, y)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    p = skia.Path()
    p.moveTo(-88, 420)
    p.cubicTo(-100, 200, -60, 120, -78, 20)
    p.cubicTo(-90, -60, -70, -180, 0, -184)
    p.cubicTo(70, -180, 92, -60, 80, 20)
    p.cubicTo(62, 120, 104, 200, 92, 420)
    p.close()
    c.drawPath(p, fill(D.SKIN))
    c.drawPath(p, pen(INK, 11))
    q = skia.Path()
    q.addRoundRect(rect(-46, -160, 92, 118), 42, 48)
    c.drawPath(q, fill(0xFFE3D0))
    c.drawPath(q, pen(mix(D.SKIN, INK, 0.4), 6))
    for yy in (34, 54):
        c.drawArc(rect(-50, yy - 20, 100, 30), 20, 140, False, pen(mix(D.SKIN, INK, 0.35), 6))
    c.restore()


def eye(c, x, y, s, open_=1.0, look=0.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if open_ > 0.5:
        p = skia.Path()
        p.moveTo(-90, 0)
        p.quadTo(0, -86, 90, 0)
        p.quadTo(0, 86, -90, 0)
        c.drawPath(p, fill(0xFFFFFF))
        c.drawCircle(look * 24, 0, 32, fill(0x3E8ED0))
        c.drawCircle(look * 24, 0, 15, fill(INK))
        c.drawPath(p, pen(INK, 10))
    else:
        p = skia.Path()
        p.moveTo(-90, 0)
        p.quadTo(0, 50, 90, 0)
        c.drawPath(p, pen(INK, 18))
        c.drawPath(p, pen(CREAM, 8))
        for i in (-2, -1, 0, 1, 2):
            c.drawLine(i * 30, 24 - abs(i) * 7, i * 36, 50 - abs(i) * 8, pen(CREAM, 7))
    c.restore()


def stopwatch(c, x, y, r, mins, col=MINT):
    box(c, x - 14, y - r - 36, 28, 36, STONE, 5)
    c.drawCircle(x, y, r, fill(PAPER))
    c.drawCircle(x, y, r, pen(INK, r * 0.2))
    c.drawCircle(x, y, r, pen(col, r * 0.11))
    q = mins * 2 * PI
    c.drawArc(rect(x - r * 0.72, y - r * 0.72, r * 1.44, r * 1.44), -90, math.degrees(q), True, fill(col, 0.55))
    c.drawLine(x, y, x + r * 0.72 * math.sin(q), y - r * 0.72 * math.cos(q), pen(INK, r * 0.08))


# ------------------------------------------------------------------ the map of the voyages
K, LON0, LAT0 = 9.6, -38, 60
PONDI, MANILA, MAUR, MAHE, FRANCE, ATSEA = (79.8, 11.9), (121, 14.6), (57.5, -20.2), (75.5, 11.7), (-3.4, 47.7), (88, -5.5)
R1 = [FRANCE, (-12, 43), (-20, 28), (-25, 10), (-27, -10), (-22, -26), (-5, -35), (16, -38), (35, -37), (50, -30), MAUR]
R2 = [MAUR, (56, -8), (53, 3), (54.5, 12.8), (59, 17), (66, 15), MAHE]
R3 = [MAHE, (76.5, 5), (82, -2), ATSEA]
R3B = [ATSEA, (75, -15), MAUR]
R4 = [MAUR, (52, -14), (50.5, -17), (49, -21), (48, -25.5), (53, -24), MAUR]
R5 = [MAUR, (80, -19), (98, -9), (105, -6), (108.5, 3), (115, 11), MANILA]
R6 = [MANILA, (113, 9), (105.5, 2), (102, 2.2), (96, 6), (88, 8), PONDI]
R7 = [PONDI, (84, 2), (74, -12), MAUR]
R8 = [MAUR, (48, -30), (38, -35), (46, -34), MAUR]
R9 = [MAUR, (48, -31), (35, -37), (16, -38), (0, -28), (-18, -5), (-26, 15), (-22, 32), (-6.3, 36.5)]
R10 = [(-6.3, 36.5), (-3, 40), (-1.5, 43)]
TANGLE = [R1, R2, R3, R3B, R4, R5, R6]
_map = None


def at(ll):
    return (ll[0] - LON0) * K, (LAT0 - ll[1]) * K


def smooth(pts, n=14):
    P, out = [np.array(p, float) for p in pts], []
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    for i in range(1, len(P) - 2):
        a, b, c_, d = P[i - 1:i + 3]
        for j in range(n):
            u = j / n
            out.append(0.5 * (2 * b + (c_ - a) * u + (2 * a - 5 * b + 4 * c_ - d) * u * u + (3 * b - a - 3 * c_ + d) * u ** 3))
    return out + [P[-2]]


_roads = {}


def route(c, pts, u, col=RED, w=11, a=1.0):
    """Draws the first part (u from 0 to 1) of a voyage, and says where it ends and which way it is going."""
    key = tuple(pts)
    if key not in _roads:
        q = np.array([at(p) for p in smooth(pts)])
        _roads[key] = (q, np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    q, L = _roads[key]
    d = max(0, min(1, u)) * L[-1]
    k = int(np.searchsorted(L, d))
    end = np.array([np.interp(d, L, q[:, i]) for i in (0, 1)])
    p = skia.Path()
    p.addPoly([skia.Point(float(x), float(y)) for x, y in list(q[:k]) + [end]], False)
    if u > 0:
        c.drawPath(p, pen(INK, w * 1.7, 0.55 * a, (w * 2.2, w * 2.2)))
        c.drawPath(p, pen(col, w, a, (w * 2.2, w * 2.2)))
    was = np.array([np.interp(max(0, d - 6), L, q[:, i]) for i in (0, 1)])
    return end[0], end[1], end[0] - was[0]


_coasts = []


def atlas(c):
    """The map, drawn fresh each time so that it stays sharp however close it is seen."""
    if not _coasts:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "earth", "land.json")) as f:
            rings = json.load(f)["rings"]
        p = skia.Path()
        for r in rings:
            lon = np.rad2deg(np.unwrap(np.deg2rad([q[0] for q in r])))  # carry on past the date line instead of jumping back across the page
            for turn in (-360, 0, 360):
                p.addPoly([skia.Point(*at((x + turn, q[1]))) for x, q in zip(lon, r)], True)
        _coasts.append(p)
    p = _coasts[0]
    c.drawRect(rect(-1500, -1500, 5000, 5000), fill(0x2A6A96))
    for i in range(-15, 37):
        c.drawLine(i * 96, -1500, i * 96, 3500, pen(0x35779F, 3))
        c.drawLine(-1500, i * 96, 3500, i * 96, pen(0x35779F, 3))
    c.drawPath(p, pen(0x1D4F73, 22))
    c.drawPath(p, fill(0xE6CF9A))
    c.drawPath(p, pen(0x7A5C34, 5))


def pin(c, ll, name, k, dx=0, dy=-52, col=CREAM, size=46):
    if k < 0.01:
        return
    x, y = at(ll)
    c.drawCircle(x, y, 15 * k, fill(INK))
    c.drawCircle(x, y, 10 * k, fill(RED))
    if name:
        f = font("cap", size)
        c.save()
        c.translate(x + dx, y + dy)
        c.scale(k, k)
        w = f.measureText(name)
        c.drawString(name, -w / 2, size * 0.36, f, pen(INK, 14))
        c.drawString(name, -w / 2, size * 0.36, f, fill(col))
        c.restore()


# ------------------------------------------------------------------ the Sun, Venus and Earth in 3D
class Line3:
    """Earth at x = 0, Venus at 1, the Sun at 3.5: the true proportions along the line, but the balls are drawn far too big."""
    SUNR, OFF, HALF = 0.62, 0.30, 0.07                             # Sun's radius, how high Venus crosses, half the gap between the two people

    def __init__(self, x=960, y=470, scale=440, yaw=0.0, pitch=0.0):
        self.x, self.y, self.k = x, y, scale
        self.cy, self.sy, self.cp, self.sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)

    def to(self, p):
        x, y, z = p[0] - 1.75, p[1], p[2]                          # x along the line, y towards us, z up
        X, Y = x * self.cy - y * self.sy, x * self.sy + y * self.cy
        far = 7.0 / (7.0 - Y * self.cp - z * self.sp)
        return self.x + self.k * X * far, self.y - self.k * (z * self.cp - Y * self.sp) * far, far

    def line(self, c, a, b, col, w, al=1.0):
        c.drawLine(*self.to(a)[:2], *self.to(b)[:2], pen(col, w, al))

    def land(self, k, along=0.0):
        """Where the view of the person in the north (k = 1) or the south (-1) lands on the Sun: the lines cross at Venus."""
        zv = self.OFF / 3.5
        return 3.5, along, zv + (zv - k * self.HALF) * 2.5

    def half(self, k):
        """Half the length of that person's track across the Sun."""
        return math.sqrt(self.SUNR ** 2 - self.land(k)[2] ** 2)

    def disc(self, c, a=1.0):
        q = path([self.to((3.5, self.SUNR * math.cos(i * PI / 40), self.SUNR * math.sin(i * PI / 40)))[:2] for i in range(80)])
        x, y, f = self.to((3.5, 0, 0))
        r = self.SUNR * self.k * f
        glow(c, x, y, r * 1.7, SUN, 0.5 * a)
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeRadial((x, y), r, [rgb(0xFFE58A, a), rgb(SUN, a), rgb(SUN2, a)], [0, 0.7, 1]))
        c.drawPath(q, p)
        c.drawPath(q, pen(INK, 7, a))

    def tracks(self, c, go=1.0, only=None, a=1.0):
        for k, col in ((1, RED), (-1, MINT)):
            if only in (None, k) and go > 0:
                h = self.half(k)
                self.line(c, self.land(k, -h), self.land(k, lerp(-h, h, go)), INK, 15, a)
                self.line(c, self.land(k, -h), self.land(k, lerp(-h, h, go)), col, 9, a)

    def sights(self, c, go=1.0, along=0.0, only=None, a=1.0):
        """Two people on Earth, their lines of sight past Venus, and Venus. go: how far the lines have reached."""
        ex, ey, f = self.to((0, 0, 0))
        r = 0.115 * self.k * f
        x0 = ex + r * 0.1
        import earth
        zv = self.OFF / 3.5
        ven = (1.0, along * 2 / 7, zv)
        for k, col in ((1, RED), (-1, MINT)):
            if only in (None, k) and go > 0:
                o, l = (0.0, 0.0, k * self.HALF), self.land(k, along)
                e = tuple(lerp(o[i], l[i], go) for i in range(3))
                self.line(c, o, e, INK, 11, 0.6 * a)
                self.line(c, o, e, col, 6, a)
                if go >= 1:
                    lx, ly, _ = self.to(l)
                    c.drawCircle(lx, ly, 17, fill(INK, a))
                    c.drawCircle(lx, ly, 10, fill(col, a))
        earth.globe(c, ex, ey, r, 10, 8, a, edge=5)
        for k, col in ((1, RED), (-1, MINT)):
            if only in (None, k):
                px, py, _ = self.to((0.0, 0.0, k * self.HALF))
                c.drawCircle(px + r * 0.3, py, 14, fill(INK, a))
                c.drawCircle(px + r * 0.3, py, 9, fill(col, a))
        vx, vy, f = self.to(ven)
        c.drawCircle(vx, vy, 0.05 * self.k * f, fill(0x2A2340, a))
        c.drawCircle(vx, vy, 0.05 * self.k * f, pen(CREAM, 5, a))
