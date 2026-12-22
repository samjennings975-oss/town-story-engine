"""Memory Card Full: a 1.5 minute 2D story Short in the PS2 look, 1080x1920, 30 fps, with voice, music and sounds.

    python tools/memory_card.py out.mp4 voice_dir                         the whole video (voice_dir: one wav per line)
    python tools/memory_card.py --voice voice_dir                        record the lines first
    python tools/memory_card.py --stills kid+1,home dir voice_dir         a few frames as pictures (line id + seconds)
    python tools/memory_card.py --thumbnail out.jpg

The words (sam's) are in memory_card_script.py, the voice is audio_tools/lively_man.py. People, places and drawing tools
come from invisible_button.py and ps2_look.py (same installs). No logos, sounds or button signs from real games.
"""
import math
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import skia
from PIL import Image

import invisible_button as I
import ps2_look as P
from invisible_button import (DAY, DIM, GOLD, GREEN, RED, WHITE, boards, body, cam, chair, corners, fade, floor, kitchen, plate, show, spot, still, table, tex, tiled, words)
from memory_card_script import SCRIPT, SOUNDS
from ps2_look import FPS, H, PI, ROOT, SR, W, col, ease, fill, glow, image, keep, lerp, panel, pen, poly, put, rect, shadow, text

START = 0.12
BLUE, LOST = (90, 190, 255), (255, 60, 40)
NIGHT = dict(light=(0.2, -0.6, 0.7), warm=(0.42, 0.5, 0.72), cold=(0.2, 0.25, 0.38))
EVENING = dict(light=(-0.5, -0.5, 0.6), warm=(0.95, 0.66, 0.44), cold=(0.32, 0.3, 0.4))
BASE = (206, 158, 126)

# ------------------------------------------------------------------ people
I.WHO.update({
    "max": dict(skin=BASE, hair=(92, 60, 38), top=(176, 44, 40), legs=(62, 78, 112), style="spiky"),
    "ellie": dict(skin=(224, 178, 146), hair=(214, 168, 84), top=(120, 86, 176), legs=(66, 74, 110), style="long"),
    "ben": dict(skin=(150, 104, 78), hair=(30, 26, 26), top=(58, 140, 92), legs=(70, 66, 62), style="spiky"),
    "bully": dict(skin=(214, 160, 128), hair=(150, 76, 40), top=(56, 58, 66), legs=(44, 48, 60), style="cap"),
})
_face = I.face


def face(c, mood):
    if mood == "ben":                                             # a smile and round glasses
        _face(c, "smile")
        for k in (-1, 1):
            c.drawCircle(64 + k * 24, 64, 17, pen((24, 24, 30), 4, 1, True))
        c.drawLine(57, 62, 71, 62, pen((24, 24, 30), 4, 1, True))
    elif mood == "ew":
        P.face_paint(c, "side")
        c.drawRect(rect(46, 97, 38, 18), fill(BASE, 1, True))
        for k in (-1, 1):                                         # half shut eyes
            c.drawRect(rect(64 + k * 24 - 14, 54, 28, 9), fill((186, 136, 108), 1, True))
            c.drawLine(64 + k * 24 - 13, 63, 64 + k * 24 + 13, 63, pen((60, 36, 28), 3, 1, True))
        q = skia.Path()
        q.moveTo(44, 108)
        for x0, y0, x1, y1 in ((50, 98, 57, 106), (64, 114, 71, 105), (77, 97, 84, 107)):
            q.quadTo(x0, y0, x1, y1)
        c.drawPath(q, pen((116, 48, 44), 4.5, 1, True))
        c.drawOval(rect(60, 107, 15, 13), fill((222, 110, 116), 1, True))
    elif mood == "angry":
        P.face_paint(c, "calm")
        for k in (-1, 1):
            c.drawRect(rect(64 + k * 24 - 16, 42, 32, 11), fill(BASE, 1, True))
            c.drawLine(64 + k * 38, 46, 64 + k * 10, 57, pen((62, 38, 24), 8, 1, True))
        c.drawRect(rect(48, 98, 34, 14), fill(BASE, 1, True))
        c.drawRect(rect(48, 98, 32, 13), fill((74, 20, 24), 1, True))
        for i in range(5):
            c.drawRect(rect(49 + i * 6.2, 99, 5, 11), fill((226, 222, 206), 1, True))
    else:
        _face(c, mood)


I.face = face


def mx(**k):
    b = body("leo", **k)                                          # Leo's shape has the hood
    b["who"] = "max"
    return b


def dissolve(c, a, draw, area, seed=3, size=9):
    """Draw something with a share of its squares already gone (a: 0 all there, 1 gone)."""
    if a >= 1:
        return
    if a <= 0:
        return draw(c)
    x, y, w, h = area
    c.saveLayer(None, None)
    draw(c)
    r = np.random.default_rng(seed).random((int(h / size) + 1, int(w / size) + 1))
    r = r * 0.6 + 0.4 * np.linspace(0, 1, len(r))[:, None]        # from the top down
    gone = skia.Paint(BlendMode=skia.BlendMode.kClear)
    for j, i in np.argwhere(r < a):
        c.drawRect(rect(x + i * size, y + j * size, size, size), gone)
    c.restore()
    for j, i in np.argwhere((r >= a) & (r < a + 0.07)):
        c.drawRect(rect(x + i * size, y + j * size, size - 2, size - 2), fill((150, 225, 255), 0.55))


def grey(c, draw, dark=0.8):
    """Draw it without colour: time has stopped."""
    k = [0.3 * dark, 0.5 * dark, 0.2 * dark, 0, 0]
    m = k + k + [0.32 * dark, 0.54 * dark, 0.24 * dark, 0, 0.02] + [0, 0, 0, 1, 0]
    c.saveLayer(None, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(m)))
    draw(c)
    c.restore()


# ------------------------------------------------------------------ the save point and the menus
def crystal(c, x, y, r, a, rgb, bright=1.0):
    """A spinning eight-sided light, middle at (x, y)."""
    pts = [(math.cos(a + i * PI / 2), math.sin(a + i * PI / 2)) for i in range(4)]
    order = sorted(range(4), key=lambda i: pts[i][1] + pts[(i + 1) % 4][1])
    for i in order:
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % 4]
        lit = 0.45 + 0.55 * max(0, (z0 + z1) * 0.4 + (x0 + x1) * -0.3)
        for k in (-1, 1):
            v = [min(255, q * lit * (1.25 if k < 0 else 0.8) * bright + 60 * lit * bright) for q in rgb]
            c.drawPath(poly((x + r * 0.62 * x0, y + r * 0.12 * z0), (x + r * 0.62 * x1, y + r * 0.12 * z1), (x, y + k * r)), fill(v, 0.86, True))
        c.drawLine(x + r * 0.62 * x0, y + r * 0.12 * z0, x + r * 0.62 * x1, y + r * 0.12 * z1, pen((255, 255, 255), 1.4, 0.7 * bright, True))


def save_point(c, x, y, s, t, rgb=BLUE, on=1.0):
    """Stands on (x, y), about 150 tall."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    glow(c, 0, 0, 90, rgb, 0.8 * on, 0.3)
    fade(c, -34, -190, 68, 190, (rgb, 0), (rgb, 0.42 * on), mode=skia.BlendMode.kPlus)
    for k in range(3):
        q = (t * 0.55 + k / 3) % 1
        c.drawOval(rect(-44 + 8 * q, -9 - 110 * q, 88 - 16 * q, 18), pen(rgb, 3, on * (1 - q), True))
    c.drawOval(rect(-48, -12, 96, 24), pen([min(255, v + 60) for v in rgb], 3, 0.4 + 0.6 * on, True))
    crystal(c, 0, -76 + 5 * math.sin(t * 2.4), 40, t * 2.6, rgb, 0.45 + 0.6 * on)
    glow(c, 0, -76, 100, rgb, 0.65 * on)
    for i in range(12):
        q = (t * 0.7 + i * 0.37) % 1
        a = i * 2.4 + t
        c.drawRect(rect(44 * math.cos(a) - 2, -170 * q, 4, 4), fill((255, 255, 255), on * (1 - q)))
    c.restore()


def icon(c, who, x, y, s, gone=0.0):
    """The picture on a file, s wide."""
    def make(k):
        fade(k, 0, 0, 200, 200, ((70, 110, 160), 1), ((22, 34, 62), 1))
        if who == "bike":
            bike(k, 100, 168, 0.92)
        else:
            show(k, mx() if who == "max" else body(who), 100, 596, 2.65, 0.12, {"ben": "ben", "mum": "smile"}.get(who, "calm"), light=(-0.3, -0.3, 1), warm=(0.8, 0.78, 0.74), cold=(0.45, 0.45, 0.5))
    im = still(("icon", who), make, 200, 200)
    c.drawRect(rect(x - 3, y - 3, s + 6, s + 6), fill((8, 12, 22)))
    c.save()
    c.clipRect(rect(x, y, s, s))
    dissolve(c, gone, lambda k: put(k, im, x, y, s, s), (x, y, s, s), 5, s / 12)
    c.restore()
    c.drawRect(rect(x - 3, y - 3, s + 6, s + 6), pen((150, 180, 200), 2))


def yes_no(c, y, sel, t, press=0.0, x0=112, x1=248, size=30):
    """sel: 0 is YES, 1 is NO."""
    for i, (s, x) in enumerate((("YES", x0), ("NO", x1))):
        if i == sel:
            c.drawRect(rect(x - 46, y - size + 1, 92, size + 9), fill((255, 255, 255) if press else (60, 120, 200), 0.95 if press else 0.45 + 0.35 * (math.sin(t * 9) > 0)))
            c.drawPath(poly((x - 62, y - 21), (x - 50, y - 12), (x - 62, y - 3)), fill(GOLD))
        text(c, s, x, y, size, (20, 40, 80) if press and i == sel else WHITE if i == sel else (130, 146, 160), centre=True, shadow=not press)


def pop(c, a, y, draw):
    """Open like a game window does."""
    c.save()
    c.translate(180, y)
    c.scale(1, max(0.02, ease(a / 0.16)))
    c.translate(-180, -y)
    draw(c)
    c.restore()


def box(c, y, t, who=None, name="", sel=0, press=0.0, small=False, gone=0.0):
    """The question. About 230 tall, 146 when small."""
    if small:
        panel(c, 24, y, 312, 122)
        text(c, "DELETE THIS FILE?", 180, y + 27, 17, (255, 120, 96), centre=True)
        icon(c, who, 40, y + 40, 66, gone)
        text(c, name, 124, y + 66, 27)
        yes_no(c, y + 106, sel, t, press, 170, 278, 22)
        return
    panel(c, 24, y, 312, 246)
    c.drawRect(rect(32, y + 8, 296, 42), fill((150, 24, 22), 0.75 + 0.25 * math.sin(t * 8)))
    text(c, "MEMORY CARD FULL", 180, y + 38, 26, WHITE, centre=True)
    text(c, "DELETE A FILE?", 180, y + 82, 25, (230, 226, 196), centre=True)
    c.drawRect(rect(44, y + 98, 272, 2), fill((90, 120, 140)))
    if who:
        icon(c, who, 66, y + 112, 62, gone)
        text(c, name, 146, y + 153, 27)
        yes_no(c, y + 214, sel, t, press)
    else:
        yes_no(c, y + 146, sel, t, press)
        text(c, "WARNING: DELETED FILES", 180, y + 200, 16, (255, 196, 120), centre=True)
        text(c, "CAN NEVER COME BACK", 180, y + 221, 16, (255, 196, 120), centre=True)


def loading(c, t, long):
    """The whole screen, t seconds into it."""
    c.drawRect(rect(0, 0, W, H), fill((4, 7, 16)))
    glow(c, 180, 262, 190, BLUE, 0.35)
    crystal(c, 180, 250, 56, t * 7, BLUE)
    text(c, "LOADING" + "." * (int(t * 9) % 4), 112, 362, 34)
    c.drawRect(rect(80, 382, 200, 12), pen((150, 180, 200), 2))
    c.drawRect(rect(83, 385, 194 * min(1, t / long * 1.1), 6), fill(BLUE))
    if t < 0.12:
        c.drawRect(rect(0, 0, W, H), fill((210, 236, 255), 1 - t / 0.12))


# ------------------------------------------------------------------ places
def bike(c, x, y, s):
    """An old blue bike, wheels on y."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for wx in (-46, 46):
        c.drawCircle(wx, -29, 27, pen((26, 26, 30), 6, 1, True))
        c.drawCircle(wx, -29, 23, pen((150, 154, 158), 2, 1, True))
        for i in range(8):
            c.drawLine(wx, -29, wx + 23 * math.cos(i * PI / 4), -29 + 23 * math.sin(i * PI / 4), pen((150, 154, 158), 1, 0.8, True))
    tube = pen((52, 126, 200), 6, 1, True)
    for a, b in (((-46, -29), (-18, -68)), ((-46, -29), (-4, -29)), ((-4, -29), (-20, -76)), ((-4, -29), (30, -70)), ((-18, -68), (30, -70)), ((46, -29), (27, -84))):
        c.drawLine(*a, *b, tube)
    c.drawLine(27, -84, 42, -90, pen((40, 42, 46), 5, 1, True))
    c.drawLine(27, -84, 16, -88, pen((40, 42, 46), 5, 1, True))
    c.drawPath(poly((-36, -82), (-6, -80), (-8, -74), (-32, -74)), fill((92, 56, 36)))
    c.drawCircle(-4, -29, 8, fill((90, 94, 98)))
    c.restore()


def sky(c, mode):
    a, b = {"day": ((84, 146, 214), (206, 226, 226)), "eve": ((58, 62, 120), (236, 146, 96)), "night": ((8, 12, 30), (40, 52, 84))}[mode]
    fade(c, 0, 0, 520, 480, (a, 1), (b, 1))
    if mode == "night":
        r = np.random.default_rng(3)
        for x, y in r.random((50, 2)):
            c.drawRect(rect(x * 520, y * 300, 2, 2), fill((220, 226, 240), 0.7))
        c.drawCircle(420, 96, 24, fill((226, 228, 208)))
        c.drawCircle(410, 90, 22, fill((18, 24, 46)))
    else:
        for x, y in ((60, 130), (330, 90), (470, 170)):
            for j in range(4):
                c.drawOval(rect(x + j * 24 - 40, y - (j % 2) * 12, 60, 28), fill((250, 250, 246), 0.8 if mode == "day" else 0.25))


def park(mode, frame=True):
    def draw(c):
        sky(c, mode)
        for i in range(9):
            c.drawCircle(i * 68 - 10, 360 + 12 * (i % 3), 56, fill((58, 104, 60)))
        for x in (30, 440):
            c.drawRect(rect(x - 8, 300, 17, 150), fill((96, 70, 48)))
            for dx, dy, r in ((0, -60, 58), (-38, -14, 44), (38, -18, 44), (4, 6, 40)):
                c.drawCircle(x + dx, 280 + dy, r, fill((70 + dy // 4, 136 + dy // 2, 66)))
        for i in range(14):
            c.drawRect(rect(i * 40, 398, 7, 48), fill((176, 164, 140)))
        c.drawRect(rect(0, 408, 520, 6), fill((190, 178, 154)))
        c.drawRect(rect(0, 430, 520, 6), fill((190, 178, 154)))
        tiled(c, tex((90, 146, 64), 6, 15, 0.7), 0, 442, 520, 320)
        fade(c, 0, 442, 520, 90, ((0, 0, 0), 0.3), ((0, 0, 0), 0))
        c.drawPath(poly((90, 500), (300, 500), (330, 545), (60, 545)), fill((178, 150, 104)))      # worn ground below the swings
        if mode != "day":
            c.drawRect(rect(0, 0, 520, 760), skia.Paint(Color=col((70, 84, 136) if mode == "night" else (210, 150, 140)), BlendMode=skia.BlendMode.kMultiply))
    return still(("park", mode), draw)


def swings(c, t, push=0.12, dark=1.0):
    """The frame, x 70 to 320, in front of whatever is behind it."""
    m = [v * dark for v in (196, 60, 48)]
    for x in (84, 306):
        c.drawLine(x, 262, x - 20, 512, pen([v * 0.7 for v in m], 9, 1, True))
        c.drawLine(x, 262, x + 20, 524, pen(m, 9, 1, True))
    c.drawLine(78, 262, 312, 262, pen(m, 11, 1, True))
    for i, x in enumerate((142, 248)):
        a = push * math.sin(t * 2.2 + i * 1.7)
        for k in (-15, 15):
            c.drawLine(x + k, 264, x + k + 190 * math.sin(a), 264 + 190 * math.cos(a), pen([v * dark for v in (170, 174, 180)], 2.5, 1, True))
        c.drawRect(rect(x - 22 + 190 * math.sin(a), 262 + 190 * math.cos(a), 44, 8), fill([v * dark for v in (40, 42, 50)]))


def pond(c, x, y, t):
    c.drawOval(rect(x - 178, y - 46, 356, 104), fill((150, 134, 98)))
    c.drawOval(rect(x - 168, y - 40, 336, 92), fill((52, 112, 140)))
    c.drawOval(rect(x - 150, y - 30, 300, 66), fill((78, 146, 172)))
    for i in range(4):
        q = (t * 0.4 + i / 4) % 1
        c.drawOval(rect(x - 140 * q, y - 26 * q, 280 * q, 58 * q), pen((206, 232, 236), 2, 0.5 * (1 - q), True))
    for i, dx in enumerate((-150, -136, 142, 156)):
        c.drawLine(x + dx, y + 10, x + dx + 3 * math.sin(t * 2 + i), y - 50, pen((74, 110, 50), 4, 1, True))
        c.drawOval(rect(x + dx - 4, y - 66, 8, 22), fill((110, 72, 42)))


def yard(c):
    """In front of the school: bricks, a door, a fence rail for bikes."""
    sky(c, "day")
    tiled(c, tex((160, 84, 66), 5, 101, 0.35), 20, 120, 480, 330)
    for y in range(120, 450, 11):
        c.drawRect(rect(20, y, 480, 1.5), fill((206, 170, 150), 0.35))
        for x in range(20 + (y // 11 % 2) * 13, 500, 26):
            c.drawRect(rect(x, y, 1.5, 11), fill((206, 170, 150), 0.3))
    c.drawRect(rect(10, 108, 500, 16), fill((214, 206, 190)))
    c.drawRect(rect(174, 186, 172, 40), fill((36, 62, 104)))
    text(c, "SCHOOL", 260, 216, 30, WHITE, centre=True)
    for x in (44, 116, 356, 428):
        for y in (196, 316):
            c.drawRect(rect(x - 4, y - 4, 56, 84), fill((226, 222, 208)))
            fade(c, x, y, 48, 76, ((70, 100, 130), 1), ((150, 186, 206), 1))
            c.drawRect(rect(x + 22, y, 4, 76), fill((226, 222, 208)))
            c.drawRect(rect(x, y + 36, 48, 4), fill((226, 222, 208)))
    c.drawRect(rect(200, 236, 120, 214), fill((30, 50, 84)))
    for x in (206, 263):
        c.drawRect(rect(x, 242, 51, 208), fill((60, 104, 160)))
        c.drawRect(rect(x + 8, 256, 35, 70), fill((160, 196, 214)))
    tiled(c, tex((128, 130, 134), 6, 102, 0.4), 0, 448, 520, 320)
    fade(c, 0, 448, 520, 60, ((0, 0, 0), 0.35), ((0, 0, 0), 0))
    c.drawLine(0, 640, 520, 560, pen((226, 222, 200), 5, 0.8))


def classroom(c):
    tiled(c, tex((206, 200, 172), 4, 111, 0.25), 0, 0, 520, 450)
    c.drawRect(rect(96, 96, 328, 158), fill((140, 100, 62)))
    tiled(c, tex((40, 84, 66), 4, 112, 0.35), 104, 104, 312, 142)
    text(c, "MATHS TEST", 260, 172, 32, WHITE, centre=True, shadow=False)
    text(c, "7 x 8 = ?", 260, 206, 22, (220, 230, 220), centre=True, shadow=False)
    text(c, "x + 9 = 12", 260, 235, 22, (220, 230, 220), centre=True, shadow=False)
    c.drawCircle(56, 130, 27, fill((40, 42, 48)))
    c.drawCircle(56, 130, 23, fill((240, 240, 232)))
    c.drawLine(56, 130, 56, 114, pen((20, 20, 24), 3, 1, True))
    c.drawLine(56, 130, 68, 134, pen((20, 20, 24), 3, 1, True))
    for i, rgb in enumerate(((210, 80, 60), (70, 140, 200), (230, 180, 60))):
        c.drawRect(rect(446, 108 + i * 48, 52, 38), fill(rgb))
    floor(c, 446, (150, 116, 80), 113)


def desk(c, x, y):
    c.drawPath(poly((x - 74, y), (x + 74, y), (x + 90, y + 26), (x - 90, y + 26)), fill((196, 148, 94)))
    c.drawRect(rect(x - 90, y + 26, 180, 10), fill((130, 90, 54)))
    c.drawRect(rect(x - 78, y + 36, 156, 74), fill((164, 118, 72)))
    for k in (-1, 1):
        c.drawRect(rect(x + k * 78 - 4, y + 36, 8, 140), fill((70, 74, 82)))
    c.drawPath(poly((x - 24, y + 4), (x + 22, y + 4), (x + 27, y + 21), (x - 27, y + 21)), fill((244, 242, 232)))


def paper(c, x, y, s, good, a=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s)
    c.drawRect(rect(-66, -84, 140, 176), fill((0, 0, 0), 0.4))
    c.drawRect(rect(-70, -88, 140, 176), fill((246, 244, 234)))
    words(c, "MATHS TEST", 0, -66, 15, (50, 50, 60))
    words(c, "NAME: MAX", 0, -48, 12, (50, 50, 60))
    for i in range(8):
        c.drawRect(rect(-56, -34 + i * 15, 70 + (i * 37) % 40, 3), fill((130, 140, 170), 0.7))
        if good:
            c.drawPath(poly((44, -34 + i * 15), (48, -29 + i * 15), (58, -42 + i * 15), (48, -34 + i * 15)), fill((40, 160, 70)))
        else:
            for k in (-1, 1):
                c.drawLine(45, -33 + i * 15 - 5 * k, 55, -33 + i * 15 + 5 * k, pen((214, 40, 34), 3))
    c.rotate(-10)
    words(c, "100%" if good else "4%", 0, 42, 60 if good else 72, (30, 150, 60) if good else (214, 30, 26))
    c.restore()


def bin_(c, x, y, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawPath(poly((-46, -118), (46, -118), (38, 0), (-38, 0)), fill((52, 112, 70)))
    c.drawPath(poly((20, -118), (46, -118), (38, 0), (18, 0)), fill((34, 78, 48)))
    c.drawRect(rect(-51, -126, 102, 13), fill((74, 144, 92)))
    for k in (-24, -4):
        c.drawRect(rect(k, -100, 5, 84), fill((34, 78, 48)))
    c.restore()


def goal(c):
    for i in range(9):
        c.drawLine(322 + i * 22, 316, 322 + i * 22, 470, pen((240, 240, 240), 1.5, 0.5))
    for i in range(8):
        c.drawLine(322, 316 + i * 22, 500, 316 + i * 22, pen((240, 240, 240), 1.5, 0.5))
    for a in ((318, 312, 318, 478), (502, 312, 502, 478), (314, 312, 506, 312)):
        c.drawLine(*a, pen((250, 250, 250), 9, 1, True))


def ball(c, x, y, r, a):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.drawCircle(0, 0, r, fill((244, 244, 240)))
    for i in range(5):
        c.drawCircle(r * 0.66 * math.cos(i * 1.257), r * 0.66 * math.sin(i * 1.257), r * 0.24, fill((30, 30, 34)))
    c.drawCircle(0, 0, r * 0.3, fill((30, 30, 34)))
    c.restore()


def run(t, **k):
    """Sprinting, elbows bent."""
    s = math.sin(2 * PI * t)
    return mx(walk=t, arms=((-0.2 + 0.9 * s, 0.2, 1.4), (-0.2 - 0.9 * s, 0.2, 1.4)), **k)


def family(k, both, scene=0):
    """A photo 200 x 240. both: with mum; without her there is just the space where she stood."""
    a, b = (((120, 176, 214), (226, 216, 170)), ((236, 190, 130), (160, 90, 80)), ((110, 160, 120), (50, 90, 70)))[scene]
    fade(k, 0, 0, 200, 240, (a, 1), (b, 1))
    if scene == 0:                                                # the seaside
        k.drawRect(rect(0, 120, 200, 50), fill((60, 130, 170)))
        k.drawRect(rect(0, 165, 200, 80), fill((226, 204, 146)))
    lit = dict(light=(-0.3, -0.3, 1), warm=(0.8, 0.76, 0.7), cold=(0.45, 0.44, 0.46))
    if both:
        show(k, body("mum", arms=((0.2, 0.2, 0.4), (0.5, 0.5, 0.9))), 66, 356, 1.5, 0.25, "smile", **lit)
    show(k, mx(arms=((0.6, 0.9, 0.6), (0.1, 0.2, 0.3)) if scene != 1 else ((0.9, 0.2, 0.9), (0.9, 0.2, 0.9))), 144, 336, 1.12, -0.2, "smile", **lit)
    if scene == 1:                                                # a birthday cake
        k.drawRect(rect(98, 196, 92, 44), fill((240, 220, 226)))
        k.drawRect(rect(98, 196, 92, 9), fill((222, 90, 120)))
        for i in range(5):
            k.drawRect(rect(108 + i * 17, 178, 4, 18), fill((90, 160, 220)))
            k.drawCircle(110 + i * 17, 174, 4, fill((255, 210, 90)))


def framed(c, x, y, w, both, scene=0):
    h = w * 1.2
    c.drawRect(rect(x - 5, y - 3, w + 18, h + 18), fill((0, 0, 0), 0.35))
    c.drawRect(rect(x - 8, y - 8, w + 16, h + 16), fill((116, 78, 46)))
    c.drawRect(rect(x - 8, y - 8, w + 16, 3), fill((186, 140, 92)))
    put(c, still(("family", both, scene), lambda k: family(k, both, scene), 200, 240), x, y, w, h)


def hall(c):
    tiled(c, tex((122, 148, 158), 4, 121, 0.25), 0, 0, 520, 450)
    boards(c, 0, 330, 520, 120, (206, 200, 184), 122, 30)
    c.drawRect(rect(0, 324, 520, 9), fill((230, 226, 212)))
    floor(c, 446, (140, 100, 66), 123)
    c.drawRect(rect(166, 130, 188, 320), fill((230, 226, 212)))
    fade(c, 178, 142, 164, 308, ((70, 66, 120), 1), ((240, 150, 96), 1))
    c.drawRect(rect(178, 400, 164, 50), fill((60, 74, 50)))


def night_kitchen(c, a=1.0):
    put(c, still("kitchen", kitchen), 0, 0, 520, 760)
    c.drawRect(rect(0, 0, 520, 760), skia.Paint(Color=col((84, 92, 150)), BlendMode=skia.BlendMode.kMultiply))


# ------------------------------------------------------------------ the shots: (canvas, u: 0 to 1 through it, t: seconds into it)
def s_hook(c, u, t):
    with cam(c, 260, lerp(330, 320, u), lerp(1.0, 1.16, ease(u))):
        night_kitchen(c)
        chair(c, 118, 520, 1.2)
        shadow(c, 260, 530, 46)
        show(c, mx(breath=math.sin(t * 4), yaw=0.5 * math.sin(t * 1.5), arms=((0.1, 0.2, 0.2), (0.1, 0.2, 0.2))), 260, 528, 1.22, 0, "scared", **NIGHT)
        glow(c, 260, 220, 210, BLUE, 0.4)
        corners(c, 0.75, (260, 330), 360)

    def menu(k):
        panel(k, 56, 128, 248, 66)
        text(k, "FILE DELETED", 180, 171, 31, LOST if (t * 2.6) % 1 < 0.65 else WHITE, centre=True)
    if t > 0.1:
        pop(c, t - 0.1, 161, menu)


def s_cost(c, u, t):
    with cam(c, 260, 300, lerp(1.0, 1.2, ease(u)), 0.8, t):
        put(c, still("kitchen", kitchen), -130, -160, 780, 1140)
        c.drawRect(rect(0, 0, 520, 760), fill((8, 12, 34), 0.62))
        show(c, mx(breath=1.3 * math.sin(t * 6), nod=0.12 * ease(u * 2)), 260, 800, 2.75, 0, "sad", light=(0, -0.5, 0.8), warm=(0.6, 0.78, 1.0), cold=(0.3, 0.34, 0.5))
        glow(c, 260, 60, 260, BLUE, 0.4)
        corners(c, 0.75, (260, 300), 330)


def s_bye(c, u, t):
    with cam(c, 268, 330, lerp(1.0, 1.08, u)):
        put(c, still("kitchen", kitchen), 0, 0, 520, 760)
        framed(c, 212, 128, 80, True, 0)
        w = 2.6 + 0.25 * math.sin(t * 13)
        show(c, body("mum", arms=((0.1, 0.2, 0.3), (w, 0.35, 0.3)), breath=math.sin(t * 5)), 350, 520, 1.45, -0.3, "smile", **DAY)
        table(c)
        x = lerp(190, 60, ease(u))
        show(c, mx(arms=((0.1, 0.2, 0.3), (2.6 + 0.3 * math.sin(t * 12), 0.4, 0.2)), walk=t * 1.8, yaw=0.6), x, 560, 1.3, -0.9, "grin", **DAY)
        glow(c, 260, 60, 260, (255, 210, 130), 0.35)


def s_found(c, u, t):
    with cam(c, lerp(285, 210, ease(u)), 376, lerp(0.94, 1.25, ease(u))):
        put(c, park("day"), 0, 0, 520, 760)
        glow(c, 196, 420, 150, BLUE, 0.5)
        save_point(c, 196, 492, 0.85, t)
        swings(c, t)
        bike(c, 398, 516, 0.95)
        x = lerp(330, 268, ease(u))
        shadow(c, x, 566, 32)
        show(c, mx(walk=t * 1.6 if u < 0.8 else None, **({"arms": None} if u < 0.8 else {})), x, 566, 1.05, PI + 0.5, "calm", **DAY)


def close_point(c, t, rgb, mode, on, zoom=1.0):
    im = park(mode)
    put(c, im, -240, -420, 1000, 1460)
    c.drawRect(rect(0, 0, 520, 760), fill((6, 10, 24), 0.35))
    save_point(c, 260, 440, 2.0, t, rgb, on)


def touch(c, x, y, roll=-0.4, **lit):
    b = dict(I.big_hand())
    b["who"] = "max"
    show(c, b, x, y, 1.0, 0, "calm", roll=roll, **(lit or DAY))


def s_real(c, u, t):
    hit = 1.3
    k = max(0, 1 - abs(t - hit) * 3)
    with cam(c, 260, 296, lerp(1.0, 1.1, ease(u)), 3 * k, t):
        close_point(c, t, BLUE, "day", 1.0)
        touch(c, 278, lerp(520, 306, ease((t - 0.5) / 0.75)) + 3 * math.sin(t * 5))
        if t > hit:
            q = t - hit
            for i in range(3):
                r = 60 + 330 * q - i * 30
                if r > 0:
                    c.drawCircle(262, 296, r, pen((190, 236, 255), 5, max(0, 0.9 - q), True))
            glow(c, 262, 296, 320, BLUE, max(0, 1 - q * 1.2))


def s_joke(c, u, t):
    with cam(c, 260, 300, lerp(1.0, 1.08, u)):
        put(c, park("day"), -130, -260, 780, 1140)
        glow(c, 60, 420, 260, BLUE, 0.7)
        s = ease(t / 0.35) - ease((t - 1.0) / 0.3)
        show(c, mx(arms=((0.7 * s, 0.5 + 0.2 * s, 1.2 * s), (0.7 * s, 0.5 + 0.2 * s, 1.2 * s)), yaw=-0.35 + 0.6 * ease((t - 0.6) / 0.4), bob=-4 * s, nod=0.1 * math.sin(t * 9) * s), 268, 660, 2.05, 0, "smile" if t < 0.6 else "grin", **DAY)


def s_pond(c, u, t):
    fall = max(0, t - 1.15)
    roll = 0.12 * math.sin(t * 9) * min(1, t * 1.5) if not fall else lerp(0, 1.35, min(1, (fall / 0.42) ** 1.6))
    splash = t - 1.5
    with cam(c, lerp(306, 345, ease(u * 1.4)), 396, lerp(1.0, 1.1, u), 6 * max(0, 1 - abs(splash) * 4), t):
        put(c, park("day"), 0, 0, 520, 760)
        swings(c, t)
        pond(c, 390, 548, t)
        w = 1.6 + 1.1 * math.sin(t * 17)
        if splash < 0.1:
            show(c, mx(arms=((w, 0.9, 0.1), (3.2 - w, 0.9, 0.1)), legs=((0.3 * math.sin(t * 9), 0.2), (0, 0))), 232, 542, 1.2, 0.5, "scared" if t > 0.35 else "smile", roll=roll, **DAY)
        if splash > 0:
            for i in range(44):
                a = -PI / 2 + (i * 0.618 % 1 - 0.5) * 2.0
                v = 260 + 240 * ((i * 0.377) % 1)
                x, y = 400 + v * math.cos(a) * splash * 0.9, 540 + v * math.sin(a) * splash * 1.5 + 700 * splash ** 2
                if y < 570:
                    c.drawCircle(x, y, 8 - 5 * ((i * 0.71) % 1), fill((190, 226, 240), 0.95, True))
            for k in (-1, 0, 1):
                h = 130 * math.sin(min(PI, splash * 4.6)) * (1 - 0.3 * abs(k))
                c.drawPath(poly((400 + k * 46 - 26, 548), (400 + k * 62, 548 - h), (400 + k * 46 + 26, 548)), fill((214, 238, 246), 0.8, True))


def s_dry(c, u, t):
    with cam(c, 224, 366, lerp(1.12, 1.25, u)):
        put(c, park("day"), 0, 0, 520, 760)
        save_point(c, 128, 492, 0.85, t)
        swings(c, t)
        a = 0.9 + 0.35 * math.sin(t * 15)
        shadow(c, 236, 556, 36)
        show(c, mx(arms=((a, 0.1, 1.2), (1.8 - a, 0.1, 1.2)), nod=0.35 - 0.4 * ease((t - 0.8) / 0.2), yaw=0.35 * math.sin(t * 8) * (t < 0.8)), 236, 554, 1.3, 0, "scared", **DAY)
    if t < 0.3:
        c.drawRect(rect(0, 0, W, H), fill((210, 236, 255), 1 - t / 0.3))


def s_noway(c, u, t):
    with cam(c, 260, 300, lerp(1.0, 1.25, ease(u * 1.3))):
        put(c, park("day"), -130, -260, 780, 1140)
        glow(c, 60, 420, 280, BLUE, 0.6 + 0.2 * math.sin(t * 5))
        show(c, mx(nod=-0.08, breath=math.sin(t * 6)), 260, 800, 2.75, 0, "scared" if t < 0.55 else "grin", **DAY)


def s_class(c, u, t):
    with cam(c, 262, 330, lerp(1.0, 1.12, ease(u))):
        put(c, still("class", classroom), 0, 0, 520, 760)
        sit = ((1.45, 1.45), (1.45, 1.45))
        show(c, body("ben", arms=((0.9, 0, 0.7), (0.9, 0, 0.7 + 0.2 * math.sin(t * 20))), legs=sit, nod=0.3), 372, 520, 1.32, -0.15, "ben", **DAY)
        show(c, mx(arms=((0.9, 0, 0.7), (2.3, 0.3, 1.7)), legs=sit, yaw=0.1), 150, 520, 1.32, 0.15, "scared", **DAY)
        desk(c, 150, 390)
        desk(c, 372, 390)
        for i in range(3):
            q = (t * 1.2 + i / 3) % 1
            text(c, "?", 100 + i * 48, 262 - 34 * q, 30, GOLD, 1 - q, centre=True)


def result(c, u, t, good):
    with cam(c, 260, 300, lerp(1.0, 1.08, u)):
        put(c, still("class", classroom), -130, -160, 780, 1140)
        c.drawRect(rect(0, 0, 520, 760), fill((255, 230, 160) if good else (20, 24, 50), 0.12 if good else 0.4))
        show(c, body("ben", yaw=-0.7, breath=math.sin(t * 4)), 440, 740, 1.95, -0.3, "ben", **DAY)
        j = 12 * abs(math.sin(t * 9)) if good else 0
        show(c, mx(nod=0 if good else 0.2, yaw=0.1, arms=((1.2, 0.2, 0.9), (1.2, 0.2, 0.9))), 210, 700 - j, 2.2, 0, "grin" if good else "sad", **DAY)
        drop = 1 + 0.6 * (1 - ease(t / 0.18))
        paper(c, 210, 424 - j, 0.86 * drop, good, 3 * math.sin(t * 7))


def s_fail(c, u, t):
    result(c, u, t, False)


def s_hundred(c, u, t):
    result(c, u, t, True)
    for i in range(26):
        x, y = (i * 61.7) % 360, (i * 97 + t * 260) % 480
        c.drawRect(rect(x + 8 * math.sin(t * 6 + i), y, 6, 9), fill(((250, 200, 60), (90, 210, 130), (240, 110, 150), (100, 170, 250))[i % 4]))


def bully(c, x, y, s, yaw=0.0, mood="angry", roll=0.0, **k):
    c.save()
    c.translate(x, y)
    c.scale(1.32, 1.06)
    show(c, body("bully", **k), 0, 0, s, yaw, mood, roll=roll, **DAY)
    c.restore()


def s_bully(c, u, t):
    st = abs(math.sin(t * 5))
    with cam(c, 262, lerp(318, 338, u), lerp(1.04, 0.9, ease(u)), 3 * (st < 0.15), t):
        put(c, still("yard", yard), 0, 0, 520, 760)
        shadow(c, 340, 540, 70)
        bully(c, 340, 540, 1.6, -0.5, arms=((0.9, 0.1, 1.5), (0.9 + 0.3 * math.sin(t * 14), 0.1, 1.5)), breath=2 * math.sin(t * 5))
        shadow(c, 142, 548, 34)
        show(c, mx(nod=-0.3, yaw=0.2, arms=((0.4, 0.3, 1.0), (0.4, 0.3, 1.0))), 142 + math.sin(t * 40), 546, 1.12, 0.9, "scared", **DAY)


TRIES = (0, 0.85, 1.55, 2.1, 2.5, 2.8, 3.02, 3.2, 3.35, 3.48, 3.6, 3.7, 3.8, 3.9)


def s_tries(c, u, t):
    n = max(i for i, a in enumerate(TRIES) if t >= a)
    end = (TRIES + (4.3,))[n + 1]
    q = (t - TRIES[n]) / (end - TRIES[n])
    kind, last = n % 4, n == 13
    hit = 0.3 if kind != 2 else 0.5
    k = max(0, 1 - abs(q - hit) * 7) if not last else 0
    with cam(c, 256, 332, 0.85, 7 * k, t):
        put(c, still("yard", yard), 0, 0, 520, 760)
        f = max(0, q - hit) / (1 - hit)
        bx, by, roll, mood = 238, 548, 0.0, "scared"
        if last:
            mood = "calm"
        elif kind == 0:                                           # shoved away
            bx, by, roll = 238 - 200 * f, 548 - 130 * math.sin(f * PI * 0.8), -3.0 * f
        elif kind == 1:                                           # flat on his back
            bx, by, roll = 238 - 16 * f, 548, -1.5 * ease(f * 2)
        elif kind == 2:                                           # runs up and bounces off
            bx = lerp(80, 262, q / hit) if q < hit else 262 - 60 * f
            by, roll = 548 - (70 * math.sin(f * PI) if f else 0), -1.4 * f
        else:                                                     # straight up in the air
            by, roll = 548 - 520 * f, 5 * f
        a = 1.5 * max(0, 1 - abs(q - hit) * 3) if not last else 0.2
        shadow(c, 384, 542, 70)
        bully(c, 384 - 40 * a, 542, 1.6, -0.75, arms=((a, 0.05, 0.1), (a, 0.05, 0.1)), breath=2 * math.sin(t * 9))
        shadow(c, bx, 550, 34)
        show(c, mx(arms=((1.2, 0.6, 0.3), (1.2, 0.6, 0.3)) if not last else ((0.2, 0.25, 0.3), (0.2, 0.25, 0.3)), walk=t * 3 if kind == 2 and q < hit else None), bx, by, 1.0, 0.9, mood, roll=roll, **DAY)
        if k:
            z = 46 + 20 * k
            star = [(296 + (z if i % 2 else z * 0.45) * math.cos(i * PI / 7), 420 + (z if i % 2 else z * 0.45) * math.sin(i * PI / 7)) for i in range(14)]
            c.drawPath(poly(*star), fill((255, 236, 120), 0.95, True))
    if n and t - TRIES[n] < 0.09:
        c.drawRect(rect(0, 0, W, H), fill((150, 214, 255), 0.75))
        text(c, "LOADING", 180, 290, 40, WHITE, centre=True)
    panel(c, 18, 118, 136, 50)
    text(c, "TRY %d" % (n + 1), 86, 154, 32, GOLD, centre=True)


def s_won(c, u, t):
    dive = min(1, t / 0.42)
    with cam(c, lerp(272, 264, u), 338, lerp(0.86, 0.92, u), 7 * max(0, 1 - abs(t - 0.44) * 4), t):
        put(c, still("yard", yard), 0, 0, 520, 760)
        shadow(c, 390, 552, 56)
        if dive < 1:
            bully(c, lerp(230, 390, dive), 470 - 130 * math.sin(dive * PI * 0.8), 1.35, 0.9, "scared", roll=lerp(0.5, 2.6, dive), arms=((2.8, 0.4, 0.1), (2.8, 0.4, 0.1)))
        else:
            w = 0.5 * math.sin(t * 15)
            c.save()
            c.clipRect(rect(0, 0, 520, 440))
            bully(c, 390, 268, 1.45, 0, roll=PI + 0.05 * math.sin(t * 15), legs=((0.4 + w, 0.5), (0.4 - w, 0.5)), bob=0)
            c.restore()
        bin_(c, 390, 552, 1.08)
        up = 2.8 + 0.2 * math.sin(t * 13)
        j = abs(math.sin(t * 7)) * (t > 0.5)
        shadow(c, 156, 550, 36)
        show(c, mx(arms=((up, 0.4, 0.1), (up, 0.4, 0.1)) if t > 0.45 else ((0.2, 0.3, 0.4), (0.2, 0.3, 0.4))), 156, 548 - 28 * j, 1.12, 0.25, "grin", **DAY)


def flower(c, x, y, s=1.0):
    c.drawLine(x, y, x + 2, y + 34 * s, pen((60, 130, 56), 3.5, 1, True))
    for i in range(6):
        c.drawCircle(x + 9 * s * math.cos(i * PI / 3), y + 9 * s * math.sin(i * PI / 3), 6.5 * s, fill((240, 110, 150), 1, True))
    c.drawCircle(x, y, 6 * s, fill((250, 214, 90), 1, True))


def two(c, t, flower_, mood, emood, z=1.0, x=262, y=330):
    with cam(c, x, y, z):
        put(c, still("yard", yard), 0, 0, 520, 760)
        for px in (164, 358):
            shadow(c, px, 542, 38)
        show(c, body("ellie", breath=math.sin(t * 4), arms=((0.3, 0.1, 0.9), (0.3, 0.1, 0.9))), 358, 540, 1.38, -0.75, emood, **DAY)
        b = mx(breath=math.sin(t * 6), arms=((0.15, 0.2, 0.3), (1.25, 0.05, 0.4)) if flower_ else ((0.05, 0.12, 0.1), (0.05, 0.12, 0.1)), yaw=-0.1)
        show(c, b, 164, 540, 1.38, 0.75, mood, **DAY)
        if flower_:
            p = I.hand_at(b, 1, 164, 540, 1.38, 0.75)
            flower(c, p[0] + 2, p[1] - 30, 1.1)


def s_ellie(c, u, t):
    two(c, t, True, "smile", "calm", lerp(1.0, 1.15, ease(u)), 258, lerp(330, 320, u))
    for i in range(5):
        q = (t * 0.6 + i / 5) % 1
        x, y, s = 100 + 26 * i % 90 + 14 * math.sin(t * 4 + i), 230 - 80 * q, 10
        h = skia.Path()
        h.moveTo(x, y + s)
        h.cubicTo(x - 2.2 * s, y - s * 0.6, x - s * 0.8, y - 1.8 * s, x, y - s * 0.5)
        h.cubicTo(x + s * 0.8, y - 1.8 * s, x + 2.2 * s, y - s * 0.6, x, y + s)
        c.drawPath(h, fill((240, 70, 110), 1 - q, True))


def s_ew(c, u, t):
    with cam(c, 260, 300, lerp(1.06, 1.2, ease(t / 0.4)), 2 * (t < 0.3), t):
        put(c, still("yard", yard), -160, -170, 830, 1210)
        show(c, body("ellie", yaw=-0.25, nod=-0.08, arms=((1.5, 0.3, 0.7), (1.5, 0.3, 0.7))), 268, 780, 2.65, 0, "ew", **DAY)


def s_nice(c, u, t):
    two(c, t, False, "smile" if t < 1.25 else "side", "smile", 1.1, 260, 322)
    if t < 0.25:
        c.drawRect(rect(0, 0, W, H), fill((210, 236, 255), 1 - t / 0.25))


def frozen(c):
    grey(c, lambda k: two(k, 1.0, False, "smile", "smile", 1.1, 260, 322))


def s_freeze(c, u, t):
    frozen(c)
    at = 0.85
    if t < 0.2:
        c.drawRect(rect(0, 0, W, H), fill((255, 255, 255), 0.7 * (1 - t / 0.2)))
    if t > at:
        pop(c, t - at, 260, lambda k: box(k, 140, t, sel=1))


def s_read(c, u, t):
    with cam(c, 260, 300, 1.0):
        put(c, still("yard", yard), -160, -170, 830, 1210)
        c.drawRect(rect(0, 0, 520, 760), fill((20, 26, 44), 0.55))
        show(c, mx(yaw=0.45 * math.sin(t * 3.4), nod=-0.2, breath=math.sin(t * 4), arms=((0.1, 0.2, 0.3), (1.9, 0.1, 1.6 + 0.25 * math.sin(t * 13)))), 260, 785, 1.9, 0, "side" if t < 0.9 else "calm", light=(0, -0.7, 0.7), warm=(0.7, 0.8, 0.9), cold=(0.36, 0.4, 0.5))
    c.save()
    c.translate(180, 114)
    c.scale(0.76, 0.76)
    c.translate(-180, 0)
    box(c, 0, t, sel=1)
    c.restore()


def s_yes(c, u, t):
    frozen(c)
    k = 1.0 + 0.22 * ease(t / 0.9)
    press = 1.0 if 0.98 < t < 1.2 else 0
    c.save()
    c.translate(180, 270)
    c.scale(k * (1 - 0.03 * press), k * (1 - 0.03 * press))
    c.translate(-180, -270)
    box(c, 140, t, sel=1 if t < 0.5 else 0, press=press)
    c.restore()


def s_bike(c, u, t):
    g = (t - 0.75) / 1.1
    with cam(c, 262, 346, lerp(1.0, 1.1, ease(u))):
        put(c, still("yard", yard), 0, 0, 520, 760)
        for i in range(4):
            c.drawLine(268 + i * 52, 410, 268 + i * 52, 482, pen((150, 156, 164), 6, 1, True))
        c.drawLine(264, 412, 428, 412, pen((150, 156, 164), 6, 1, True))
        dissolve(c, g, lambda k: bike(k, 344, 500, 1.2), (262, 380, 160, 130), 8, 9)
        if 0 < g < 1:
            glow(c, 344, 450, 130, BLUE, 0.7 * math.sin(g * PI))
        a = abs(math.sin(t * 5))
        shadow(c, 158, 562, 38)
        show(c, mx(arms=((2.6, 0.4, 0.2), (0.4, 0.4, 0.6)), yaw=-0.2), 158, 560 - 14 * a, 1.25, -0.25, "grin", **DAY)


def s_goal(c, u, t):
    hit = t > 1.35
    q = t - 1.35 if hit else t
    k = max(0, q - 0.28)
    with cam(c, 266, 364, 0.93 + 0.05 * u, 4 * (hit and 0.62 < q < 0.8), t):
        put(c, park("day"), 0, 0, 520, 760)
        goal(c)
        f = min(1, k / 0.38)
        if hit:
            x, y = lerp(196, 420, f), lerp(540, 380, f) + (min(100, 260 * max(0, k - 0.38) ** 2 * 4))
        else:
            x, y = lerp(196, 560, k / 0.5), 540 - 420 * k / 0.5
        ball(c, x, y, 15 - 3 * f, k * 700)
        swing = -0.9 + 2.0 * ease(q / 0.32) - 1.1 * ease((q - 0.45) / 0.3)
        happy = hit and q > 0.7
        up = 2.8 + 0.2 * math.sin(t * 15)
        shadow(c, 140, 560, 36)
        show(c, mx(legs=((0, 0), (swing if not happy else 0.2, 0.3)), arms=((up, 0.4, 0.1), (up, 0.4, 0.1)) if happy else ((0.5, 0.6, 0.3), (-0.5, 0.6, 0.3))), 140, 558 - (36 * abs(math.sin(t * 8)) if happy else 0), 1.25, 0.8, "grin" if happy else "scared" if k > 0.3 and not hit else "smile", **DAY)
        if happy:
            text(c, "GOAL!", 300, 270, 52, GOLD, centre=True)


def s_asking(c, u, t):
    grey(c, lambda k: s_goal(k, 1, 2.4))
    n = min(9, int(t / 0.05 * (0.25 + t)))
    for i in range(1 + min(8, int((t / 0.16)))):
        x, y = ((i * 53) % 90 - 45, (i * 97) % 210) if i else (0, 90)
        a = t - i * 0.16
        c.save()
        c.translate(x, y)
        done = a > 0.22
        def one(k):
            panel(k, 62, 116, 236, 96)
            text(k, "DELETE A FILE?", 180, 146, 22, (255, 120, 96), centre=True)
            yes_no(k, 192, 0, t, 1.0 if done and a < 0.4 else 0, 124, 236, 24)
        pop(c, a, 164, one)
        c.restore()


GROUP = [("a", 88, 356, 1.0, "smile"), ("bully", 196, 352, 1.06, "calm"), ("c", 304, 356, 1.0, "smile"), ("ellie", 64, 420, 1.0, "smile"), ("b", 334, 420, 1.0, "smile")]


def group(c, gone):
    """The school photo, 400 x 300, middle front: Max and Ben."""
    fade(c, 0, 0, 400, 300, ((126, 170, 206), 1), ((86, 120, 90), 1))
    lit = dict(light=(-0.3, -0.3, 1), warm=(0.78, 0.76, 0.7), cold=(0.42, 0.42, 0.46))
    c.save()
    c.clipRect(rect(0, 0, 400, 300))
    for who, x, y, s, mood in GROUP:
        show(c, body(who), x, y, s * 1.3, 0, mood, **lit)
    dissolve(c, gone, lambda k: show(k, body("ben", arms=((0.2, 0.2, 0.4), (0.1, 0.2, 0.3))), 246, 432, 1.38, -0.1, "ben", **lit), (190, 100, 130, 210), 4, 8)
    show(c, mx(arms=((0.1, 0.2, 0.3), (0.5, 0.7, 0.3))), 158, 432, 1.38, 0.1, "grin", **lit)
    c.restore()


def s_photo(c, u, t):
    say = s_photo.say
    g = (t - say - 0.75) / 1.0
    z = lerp(0.82, 1.1, ease(t / 1.6))
    with cam(c, 260, 292, 1.0):
        boards(c, 0, 0, 520, 760, (120, 86, 58), 131, 60)
        c.save()
        c.translate(260, 232)
        c.scale(z, z)
        c.translate(-202, -190)
        c.drawRect(rect(-14, -14, 440, 372), fill((0, 0, 0), 0.4))
        c.drawRect(rect(-20, -20, 440, 372), fill((236, 230, 212)))
        group(c, g)
        words(c, "CLASS 7B", 200, 337, 28, (60, 54, 50))
        c.restore()
        if 0 < g < 1:
            glow(c, 300, 260, 150, BLUE, 0.6 * math.sin(g * PI))
        corners(c, 0.5, (260, 260), 380)
    if t < say + 0.75:
        if t > 0.35:
            pop(c, t - 0.35, 380, lambda k: box(k, 336, t, "ben", "BEN", 0, 1.0 if t > say + 0.45 else 0, True))


def s_mumfile(c, u, t):
    hit = 0.95
    fade(c, 0, 0, W, H, ((14, 24, 52), 1), ((4, 7, 18), 1))
    for i in range(12):
        c.drawRect(rect(0, (i * 60 + t * 40) % 700 - 20, W, 2), fill((90, 150, 230), 0.12))
    if t < hit + 0.75:
        g = (t - hit) / 0.6
        panel(c, 24, 110, 312, 346)
        text(c, "DELETE THIS FILE?", 180, 144, 24, (255, 120, 96), centre=True)
        icon(c, "mum", 102, 164, 156, g)
        text(c, "MUM", 180, 370, 40, WHITE, max(0, 1 - max(0, g)), centre=True)
        yes_no(c, 424, 0, t, 1.0 if t > hit - 0.12 else 0)
        glow(c, 180, 240, 220, (255, 70, 50), 0.5 * max(0, 1 - abs(t - hit) * 3))
    else:
        q = t - hit - 0.75
        panel(c, 24, 200, 312, 130)
        text(c, "MEMORY CARD OK", 180, 254, 29, GREEN, centre=True)
        if q > 0.15:
            text(c, "HAVE FUN, MAX!", 180, 296, 24, WHITE if (t * 3) % 1 < 0.7 else (120, 140, 160), centre=True)


def s_burst(c, u, t):
    o = ease((t - 0.05) / 0.22)
    j = min(1, max(0, t - 0.15) / 0.5)
    with cam(c, 260, lerp(320, 340, u), lerp(1.0, 1.08, u), 5 * max(0, 1 - abs(t - 0.28) * 4), t):
        put(c, still("hall", hall), 0, 0, 520, 760)
        glow(c, 260, 300, 240, (255, 170, 100), 0.5)
        w = lerp(164, 34, o)
        c.drawPath(poly((178, 142), (178 + w, 142 - 16 * o), (178 + w, 450 + 26 * o), (178, 450)), fill((52, 96, 82)))
        c.drawPath(poly((178 + w * 0.15, 164), (178 + w * 0.85, 164 - 12 * o), (178 + w * 0.85, 270), (178 + w * 0.15, 270)), fill((36, 72, 62)))
        c.drawCircle(178 + w * 0.88, 308, 5, fill(GOLD))
        up = 2.7 + 0.2 * math.sin(t * 14)
        if j:
            y = lerp(470, 560, ease(j)) - 50 * math.sin(j * PI)
            show(c, mx(arms=((up, 0.6, 0.1), (up, 0.6, 0.1)), breath=2 * math.sin(t * 8)), 262, y, lerp(0.95, 1.6, ease(j)), 0.1 * math.sin(t * 4), "grin" if (t * 3) % 1 < 0.6 or t > 1.9 else "shout", **EVENING)


def s_oneplate(c, u, t):
    with cam(c, lerp(290, 262, u), 350, lerp(1.0, 1.1, u)):
        night_kitchen(c)
        framed(c, 212, 128, 80, False, 0)
        chair(c, 180, 530, 1.3)
        table(c, ())
        plate(c, 180, 456)
        c.drawOval(rect(298, 440, 84, 27), pen((240, 220, 190), 1.5, 0.25))     # a clean ring where hers used to be
        glow(c, 180, 380, 200, (255, 190, 110), 0.35)
        corners(c, 0.82, (200, 400), 330)


def s_coat(c, u, t):
    with cam(c, lerp(210, 262, ease(u)), 262, 1.0):
        tiled(c, tex((122, 148, 158), 4, 121, 0.25), -200, -100, 1000, 1000)
        boards(c, -20, 160, 560, 46, (128, 88, 54), 124, 700)
        for i, x in enumerate((130, 260, 390)):
            c.drawRect(rect(x - 34, 122, 68, 26), fill((236, 230, 212)))
            if i == 0:
                words(c, "MAX", x, 142, 20, (50, 46, 44))
            c.drawRect(rect(x - 5, 174, 10, 34), fill((206, 184, 120)))
            c.drawCircle(x, 210, 8, fill((236, 214, 150)))
        c.drawPath(poly((112, 214), (148, 214), (190, 262), (202, 372), (178, 378), (172, 320), (176, 452), (84, 452), (88, 320), (82, 378), (58, 372), (70, 262)), fill((236, 184, 50)))
        c.drawPath(poly((132, 220), (148, 214), (190, 262), (202, 372), (178, 378), (172, 320), (176, 452), (132, 452)), fill((196, 142, 34)))
        c.drawLine(130, 224, 130, 452, pen((110, 76, 20), 3))
        for y in (268, 318, 368, 418):
            c.drawCircle(122, y, 4.5, fill((90, 62, 20)))
        c.drawRect(rect(-200, -100, 1000, 1000), skia.Paint(Color=col((120, 122, 172)), BlendMode=skia.BlendMode.kMultiply))
        glow(c, 130, 280, 220, (255, 190, 120), 0.25)
        corners(c, 0.75, (220, 290), 380)


def s_photos(c, u, t):
    with cam(c, lerp(120, 420, ease(u)), 300, 1.0):
        tiled(c, tex((122, 148, 158), 4, 121, 0.25), -200, -100, 1000, 1000)
        for i, (x, y) in enumerate(((20, 190), (208, 160), (396, 200))):
            framed(c, x, y, 150, False, i)
        c.drawRect(rect(-200, -100, 1000, 1000), skia.Paint(Color=col((140, 140, 190)), BlendMode=skia.BlendMode.kMultiply))
        corners(c, 0.7, (lerp(120, 420, ease(u)), 280), 380)


def s_mum(c, u, t):
    with cam(c, 260, 300, lerp(1.0, 1.22, ease(u))):
        put(c, still("hall", hall), -130, -160, 780, 1140)
        c.drawRect(rect(0, 0, 520, 760), fill((10, 14, 40), 0.55))
        look = 0.45 * math.sin(t * 2.6) if t < 1.25 else 0
        show(c, mx(yaw=look, breath=math.sin(t * 6)), 260, 800, 2.75, 0, "calm" if t < 0.5 else "scared", **{**NIGHT, "warm": (0.7, 0.72, 0.84), "cold": (0.34, 0.36, 0.48)})
        corners(c, 0.75, (260, 300), 330)


def s_ran(c, u, t):
    with cam(c, 260, 390, 1.05, 2.5, t):
        off = (t * 620) % 520
        for k in (0, 1, -1):
            put(c, P.street(), k * 520 - off + 40, 0, 521, 760)
        c.drawRect(rect(0, 0, 520, 760), fill((10, 14, 44), 0.4))
        shadow(c, 262, 560, 44)
        show(c, run(t * 3.1), 250, 556, 1.45, 1.15, "scared", roll=0.13, **NIGHT)
        for i in range(10):
            c.drawRect(rect((i * 197 - t * 2200) % 700 - 100, 200 + i * 34, 90, 2), fill((200, 220, 255), 0.35))


def s_fix(c, u, t):
    with cam(c, 260 + 4 * math.sin(t * 19), 300, lerp(1.0, 1.15, u), 2.5, t):
        put(c, park("night"), -220 - 40 * u, -300 - 60 * u, 960 + 80 * u, 1400 + 120 * u)
        glow(c, 260, 640, 460, LOST, 0.35 + 0.2 * math.sin(t * 16))
        show(c, run(t * 3.1), 260, 720, 2.3, 0.05 * math.sin(t * 19), "scared", light=(0, 0.5, 0.8), warm=(0.95, 0.42, 0.36), cold=(0.26, 0.3, 0.46))
        corners(c, 0.7, (260, 300), 340)


def bad(t):
    """How bright the dying save point is."""
    return 0.25 + 0.75 * (math.sin(t * 23) * math.sin(t * 7.1) > -0.15)


def s_load(c, u, t):
    b = bad(t)
    with cam(c, lerp(250, 206, ease(u)), 382, lerp(1.0, 1.4, ease(u)), 1.5, t):
        put(c, park("night"), 0, 0, 520, 760)
        glow(c, 196, 430, 240, LOST, 0.6 * b)
        save_point(c, 196, 492, 0.95, t * 1.7, LOST, b)
        swings(c, t, 0.05, 0.35)
        x = lerp(330, 232, ease(u))
        show(c, run(t * 2.9), x, lerp(600, 552, ease(u)), 1.1, PI + 0.35, "calm", **NIGHT)
        corners(c, 0.7, (200, 420), 330)


def s_slam(c, u, t):
    b = bad(t) if t > 0.3 else 1
    k = max(0, 1 - abs(t - 0.24) * 3.5)
    with cam(c, 260, 296, 1.05 + 0.1 * k, 9 * k, t):
        close_point(c, t * 1.7, LOST, "night", b)
        touch(c, 272, lerp(620, 300, ease(t / 0.24)), **{**NIGHT, "warm": (0.9, 0.42, 0.4)})
        glow(c, 262, 296, 330, LOST, 0.9 * k)
        corners(c, 0.6, (260, 300), 340)


def s_full(c, u, t):
    s_slam(c, u, t + 0.6)
    c.drawRect(rect(0, 0, W, H), fill((10, 4, 10), 0.4))
    pop(c, t, 260, lambda k: box(k, 140, t, sel=1))


def s_one(c, u, t):
    """The list of files: three are gone, and then the last one."""
    c.save()
    s_slam(c, u, t + 2)
    c.restore()
    c.drawRect(rect(0, 0, W, H), fill((8, 4, 14), 0.72))
    panel(c, 24, 116, 312, 340)
    text(c, "CHOOSE A FILE", 180, 148, 24, (230, 226, 196), centre=True)
    c.drawRect(rect(40, 160, 280, 2), fill((90, 120, 140)))
    stops = (0.25, 0.75, 1.2, 1.95)
    down = sum(ease((t - a) / 0.16) for a in stops[1:])
    c.save()
    c.clipRect(rect(30, 164, 300, 286))
    for i, (who, name) in enumerate((("bike", "OLD BIKE"), ("ben", "BEN"), ("mum", "MUM"), ("max", "MAX"))):
        y = 176 + i * 108 - down * 108 + 78 * min(1, down)
        here = abs(i - down) < 0.5
        gone = who != "max"
        c.drawRect(rect(38, y, 284, 98), fill((70, 30, 36) if gone else (40, 90, 160), 0.85 if here else 0.35))
        if gone:
            c.drawRect(rect(52, y + 13, 72, 72), fill((10, 12, 20)))
            for k in (-1, 1):
                c.drawLine(62, y + 49 - 26 * k, 114, y + 49 + 26 * k, pen((130, 44, 44), 5, 1, True))
            text(c, name, 142, y + 45, 26, (150, 130, 134))
            text(c, "DELETED", 142, y + 74, 20, (230, 70, 56))
        else:
            icon(c, who, 52, y + 13, 72)
            text(c, name, 142, y + 62, 42)
        if here:
            c.drawRect(rect(38, y, 284, 98), pen(GOLD, 3, 0.55 + 0.45 * math.sin(t * 9)))
    c.restore()


def s_like(c, u, t):
    b = bad(t)
    with cam(c, 260, 300, lerp(1.06, 1.26, ease(u)), 0.7, t):
        put(c, park("night"), -240, -420, 1000, 1460)
        show(c, mx(breath=1.2 * math.sin(t * 5), nod=-0.03), 260, 750, 2.6, 0, "scared" if t < 0.4 else "sad", light=(0, 0.5, 0.8), warm=(0.5 + 0.5 * b, 0.4, 0.4), cold=(0.36, 0.38, 0.5))
        glow(c, 260, 640, 380, LOST, 0.35 * b)
        corners(c, 0.75, (260, 290), 330)
    panel(c, 36, 356, 288, 104)
    text(c, "DELETE MAX?", 180, 388, 25, (255, 120, 96), centre=True)
    hit = s_like.click
    sel = int(t * 2.2) % 2 if t < hit - 0.45 else 0
    yes_no(c, 438, sel, t, 1.0 if t > hit - 0.12 else 0)


def s_black(c, u, t):
    c.drawRect(rect(0, 0, W, H), fill((0, 0, 0)))
    if t < 0.12:                                                  # an old TV switching off
        c.drawRect(rect(180 - 180 * (1 - t / 0.12), 278, 360 * (1 - t / 0.12), 4), fill((230, 240, 255)))


def s_empty(c, u, t):
    turn = ease((t - 0.9) / 0.3)
    b = bad(t) * 0.8 if turn < 0.5 else 0.35 + 0.65 * ease((t - 1.0) / 0.5)
    rgb = LOST if turn < 0.5 else BLUE
    with cam(c, 226, lerp(372, 388, u), lerp(1.0, 1.16, ease(u))):
        put(c, park("night"), 0, 0, 520, 760)
        glow(c, 196, 430, 250, rgb, 0.6 * b)
        save_point(c, 196, 492, 0.95, t, rgb, b)
        swings(c, t, 0.16, 0.42)
        corners(c, 0.6, (210, 420), 380)
    if t < 0.3:
        c.drawRect(rect(0, 0, W, H), fill((0, 0, 0), 1 - t / 0.3))


SHOTS = [                                                         # (line, seconds after the line starts, shot)
    ("kid", -1, s_hook), ("cost", 0, s_cost), ("cost", 1.75, s_bye), ("found", 0.15, s_found), ("real", 0, s_real), ("joke", 0, s_joke), ("pond", 0, s_pond),
    ("pond", 3.05, s_dry), ("noway", 0, s_noway), ("maths", 0, s_class), ("failed", 0, s_fail), ("failed", 1.45, s_hundred), ("bully", 0, s_bully), ("tries", 0, s_tries),
    ("won", 0, s_won), ("ellie", 0, s_ellie), ("ew", 0, s_ew), ("ew", 1.95, s_nice), ("nice", 1.7, s_freeze), ("read", 0, s_read), ("yes", 0, s_yes), ("yes", 1.3, s_bike),
    ("kept", 0, s_goal), ("asking", 0, s_asking), ("asking", 1.5, s_photo), ("mumfile", -0.6, s_mumfile), ("home", -0.25, s_burst), ("home", 2.3, s_oneplate),
    ("home", 4.1, s_coat), ("home", 5.6, s_photos), ("mum", 0, s_mum), ("ran", 0, s_ran), ("fix", 0, s_fix), ("load", 0, s_load), ("load", 1.55, s_slam), ("load", 2.15, s_full),
    ("one", 0, s_one), ("like", 0, s_like), ("like", 2.45, s_black), ("like", 3.05, s_empty),
]
LOADS = [("pond", 2.15, 0.9), ("failed", 0.93, 0.52), ("ew", 1.15, 0.8), ("kept", 0.93, 0.42)]
BANNERS = [("cost", 1.75, 1.0, "EARLIER", "THAT DAY", GOLD, 388), ("real", 1.35, 1.45, "SAVE POINT", "GAME SAVED", BLUE, 388), ("failed", 1.6, 1.6, "MATHS", "PERFECT SCORE", GREEN, 118),
           ("won", 0.5, 1.2, "TRY 14", "YOU WIN", GREEN, 118), ("yes", 1.95, 2.0, "DELETED", "OLD BIKE", RED, 118), ("ben", 0.75, 1.55, "DELETED", "BEN", RED, 388)]
NO_HUD = (s_hook, s_cost, s_yes, s_freeze, s_read, s_mumfile, s_asking, s_one, s_full, s_like, s_black, s_photo, s_oneplate, s_coat, s_photos, s_mum, s_class)
CLOCK = (("found", "8:20 AM"), ("maths", "10:05 AM"), ("bully", "12:30 PM"), ("ellie", "1:10 PM"), ("kept", "3:45 PM"), ("home", "6:58 PM"), ("ran", "7:04 PM"), ("like", "7:05 PM"))
CARD = (("found", 0, 0.12), ("real", 1.3, 0.3), ("pond", 2.2, 0.42), ("failed", 0.95, 0.55), ("tries", 0.9, 0.68), ("tries", 3.0, 0.84), ("ew", 1.2, 0.97), ("yes", 1.95, 0.86),
        ("kept", 1.0, 0.98), ("ben", 0.75, 0.9), ("home", -1, 0.62), ("ran", 0, 1.0), ("like", 2.5, 0.0))


# ------------------------------------------------------------------ when everything happens
class Plan:
    def __init__(self, voice_dir):
        import soundfile as sf
        self.voice, self.at, self.len = {}, {}, {}
        t = START
        for sid, _, _, gap in SCRIPT:
            a, sr = sf.read(os.path.join(voice_dir, sid + ".wav"), dtype="float32")
            self.voice[sid] = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a).astype(np.float32)
            self.at[sid], self.len[sid] = t, len(a) / sr
            t += len(a) / sr + gap
        self.end = t
        starts = [max(0, self.at[i] + d) for i, d, _ in SHOTS]
        self.shots = list(zip(starts, starts[1:] + [self.end], [s for _, _, s in SHOTS]))
        s_photo.say = self.at["ben"] - self.at["asking"] - 1.5
        s_like.click = 2.45

    def when(self, s):
        a, _, b = s.partition("+")
        return self.at[a] + float(b or 0)


def hud(c, t, p):
    used = 0.12
    for sid, d, v in CARD:
        used = lerp(used, v, ease((t - p.at[sid] - d) / 0.4))
    hot = used > 0.95 and (t * 3) % 1 < 0.5
    panel(c, 18, 66, 136, 42)
    text(c, "MAX" if used > 0.01 else "NO FILES", 27, 83, 14)
    if used > 0.01:
        text(c, "CARD %d%%" % round(used * 100), 78, 83, 12, (255, 110, 90) if hot else (170, 214, 240))
    c.drawRect(rect(27, 90, 118, 9), fill((90, 20, 20) if hot else (14, 18, 26)))
    if used > 0:
        a, b = (((255, 110, 80), 1), ((140, 24, 20), 1)) if used > 0.95 else (((110, 210, 255), 1), ((24, 80, 160), 1))
        fade(c, 28, 91, 116 * used, 7, a, b)
    now = "7:58 AM"
    for sid, s in CLOCK:
        if t >= p.at[sid]:
            now = s
    panel(c, 238, 66, 104, 42)
    text(c, now, 290, 94, 19, (220, 214, 180), centre=True)


def banner(c, t, p):
    for sid, d, long, top, main, rgb, y in BANNERS:
        q = t - p.at[sid] - d
        if 0 < q < long:
            a = min(ease(q / 0.14), ease((long - q) / 0.14))
            dx = 60 * (1 - a) * (1 if q < long / 2 else -1)
            c.drawRect(rect(0, y, W, 66), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (W, 0)], [col((0, 0, 0), 0.4 * a), col((8, 8, 14), 0.9 * a), col((0, 0, 0), 0.4 * a)])))
            for yy in (y, y + 64):
                c.drawRect(rect(0, yy, W, 2), fill(rgb, a))
            text(c, top, 180 + dx, y + 20, 14, (222, 214, 180), a, centre=True)
            text(c, main, 180 - dx, y + 53, 32, rgb if rgb != GOLD else WHITE, a, "Liberation Serif", centre=True)


def speech(c, t, p):
    now = SCRIPT[0][:3]
    for sid, who, line, _ in SCRIPT:
        if t >= p.at[sid] - 0.05:
            now = sid, who, line
    sid, who, line = now
    if t > p.at[sid] + p.len[sid] + {"cost": 0.15, "home": 0.4}.get(sid, 1.1):
        return
    rows = keep(("rows", sid), lambda: P.wrap(line, 20, 282))
    if who:
        panel(c, 18, 446, 34 + 13 * len(who), 28)
        text(c, who, 31, 466, 17, GOLD)
    panel(c, 18, 474, 306, 36 + 24 * len(rows) if len(rows) > 1 else 50)
    n = int(len(line) * min(1, max(0, (t - p.at[sid] + 0.08) / (p.len[sid] * 0.92))))
    y = 505 if len(rows) == 1 else 502
    for row in rows:
        text(c, row[:n], 31, y, 20)
        n = max(0, n - len(row) - 1)
        y += 24


def draw(c, t, p):
    c.clear(col((0, 0, 0)))
    f = None
    for sid, d, long in LOADS:
        if 0 <= t - p.at[sid] - d < long:
            loading(c, t - p.at[sid] - d, long)
            f = loading
    if not f:
        for a, b, f in p.shots:
            if a <= t < b or (f is p.shots[-1][2] and t >= a):
                f(c, (t - a) / (b - a), t - a)
                break
        if f not in NO_HUD:
            hud(c, t, p)
        banner(c, t, p)
    speech(c, t, p)


def small(t, p):
    s = keep("smalls", lambda: skia.Surface(W, H))
    draw(s.getCanvas(), t, p)
    return s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].copy()


def tear(b, t, p):
    a = p.at
    hits = [(a[s] + d - 0.08, 0.16) for s, d, _ in LOADS] + [(a["nice"] + 1.65, 0.2), (a["yes"] + 1.2, 0.15), (a["mumfile"] + 0.35, 0.75), (a["load"] + 1.75, 0.3), (a["like"] + 2.3, 0.15), (0, 0.1)]
    if any(x <= t < x + d for x, d in hits):
        r = np.random.default_rng(int(t * 30))
        for _ in range(7):
            y, h = int(r.integers(0, 430)), int(r.integers(4, 36))
            b[y:y + h] = np.roll(b[y:y + h], int(r.integers(-40, 40)), 1)
    return b


def frame(i, p, before=None):
    t = i / FPS
    now = small(t, p)
    if before is None:
        before = small(max(0, t - 1 / FPS), p)
    return P.big(tear(P.old_tv(now, before, t), t, p)), now


# ------------------------------------------------------------------ sound: all made here, or from assets/sfx
def sound(p, out):
    import soundfile as sf
    n = int(p.end * SR)
    music, fx, voice = (np.zeros(n + SR * 3, np.float32) for _ in range(3))
    r = np.random.default_rng(1)
    a = p.at

    def load(name):
        s, sr = sf.read(os.path.join(ROOT, "assets", "sfx", name + ".wav"), dtype="float32", always_2d=True)
        s = s.mean(1)
        return np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s).astype(np.float32)

    def add(s, at, g, to=fx):
        i = max(0, int(at * SR))
        s = s[:len(to) - i]
        to[i:i + len(s)] += g * s / (np.abs(s).max() + 1e-9)

    def secs(d):
        return np.arange(int(d * SR)) / SR

    def tone(fs, dur, decay, shape=np.sin, soft=300):
        x = secs(dur)
        return sum(shape(2 * PI * f * x) for f in fs) * np.exp(-x * decay) * np.minimum(1, x * soft)

    def square(x):
        return np.tanh(3 * np.sin(x))

    def crunchy(s, k=3):
        return np.round(np.repeat(s[::k], k)[:len(s)] * 90) / 90

    def slide(f0, f1, dur, decay=3):
        x = secs(dur)
        return np.sin(2 * PI * np.cumsum(f0 * (f1 / f0) ** (x / dur)) / SR) * np.exp(-x * decay) * np.minimum(1, x * 200)

    def hush(d, up=1.0, k=6):
        s = np.convolve(r.normal(0, 1, int(d * SR)), np.ones(k) / k, "same")
        return s * np.linspace(0, 1, len(s)) ** up

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def drone(t0, t1, g, fs=(49, 73.4, 77.8, 146.8)):
        x = secs(t1 - t0)
        s = sum(np.sin(2 * PI * f * x + 2 * math.sin(i) * np.sin(2 * PI * 0.21 * x)) / (i + 1) for i, f in enumerate(fs))
        add(crunchy(s * np.minimum(1, x * 3) * np.minimum(1, (t1 - t0 - x) * 4)), t0, g, music)

    kick, snare = slide(150, 45, 0.22, 14), hush(0.16, 0, 2) * np.exp(-secs(0.16) * 26)
    hat = np.diff(r.normal(0, 1, 2400)) * np.exp(-np.arange(2399) / 420)
    roots, chords = (48, 45, 41, 43), ((60, 64, 67), (57, 60, 64), (57, 60, 65), (55, 59, 62))
    hook = (79, None, 76, None, 74, 76, None, 72, None, 74, None, 76, 72, None, 69, None)

    def tune(t0, t1, bpm=132, down=0, lead=16, g=1.0):
        """The bouncy tune. down: semitones lower, for when it starts to go wrong."""
        beat, i = 60 / bpm, 0
        while t0 + i * beat / 4 < t1 - 0.08:
            at, bar, q = t0 + i * beat / 4, (i // 16) % 4, i % 16
            if q % 4 == 0:
                add(kick, at, 0.28 * g, music)
            if q in (4, 12):
                add(snare, at, 0.14 * g, music)
            if q % 2 == 0:
                add(hat, at, (0.05 if q % 4 else 0.03) * g, music)
            if q in (0, 3, 6, 8, 11, 14):
                add(crunchy(tone((hz(roots[bar] - 12 + (12 if q in (6, 14) else 0) - down),), 0.2, 9, square)), at, 0.14 * g, music)
            if q in (2, 6, 10, 13):
                add(crunchy(tone([hz(m - down) for m in chords[bar]], 0.14, 14, square)), at, 0.052 * g, music)
            if i >= lead and hook[q]:
                add(crunchy(tone((hz(hook[q] - down),), 0.22, 10, square)), at, 0.045 * g, music)
            i += 1

    def bells(t0, t1, notes, step, g):
        i = 0
        while t0 + i * step < t1:
            m = notes[i % len(notes)]
            add(tone((hz(m), hz(m + 12) * 1.002), 1.5, 3), t0 + i * step, g, music)
            i += 1

    # music
    bye, freeze = a["cost"] + 1.75, a["nice"] + 1.7
    drone(0, bye, 0.15)
    bells(0.1, bye - 0.6, (76, 71, 72, 67), 0.62, 0.06)
    bells(bye, a["real"], (72, 76, 79, 76), 0.3, 0.05)
    bells(a["real"], a["pond"] + 1.0, (69, 76, 81, 83, 81, 76), 0.24, 0.045)
    tune(a["maths"], freeze)
    drone(freeze + 0.6, a["yes"] + 1.2, 0.12, (55, 58.3, 82.4, 110))
    tune(a["yes"] + 1.3, a["asking"], 132, 1, 0, 0.9)
    tune(a["asking"], a["mumfile"] - 0.65, 104, 4, 0, 0.8)
    drone(a["mumfile"] - 0.6, a["home"] - 0.3, 0.15, (46.2, 49, 69.3, 98))
    pad = secs(2.4)
    add(sum(np.sin(2 * PI * hz(m) * pad) for m in (60, 64, 67, 72)) * np.minimum(1, pad * 6) * np.minimum(1, (2.4 - pad) * 1.5), a["home"] - 0.2, 0.05, music)
    k = a["home"] + 2.3
    while k < a["ran"] - 0.2:                                     # only a clock, and slow notes
        add(tone((1900, 2700), 0.05, 90), k, 0.075)
        add(tone((1500, 2300), 0.05, 90), k + 0.5, 0.06)
        k += 1.0
    bells(a["home"] + 4.1, a["ran"] - 0.3, (69, 64, 65, 60), 1.0, 0.085)
    drone(a["mum"] + 0.6, a["ran"], 0.10, (55, 58.3, 82.4, 110))
    beat, t = 60 / 168, a["ran"]                                  # the run
    while t < a["load"] + 1.5:
        add(kick, t, 0.36, music)
        add(crunchy(tone((hz(33 if int((t - a["ran"]) / beat) % 8 < 4 else 34),), 0.16, 10, square)), t, 0.17, music)
        add(crunchy(tone((hz(33),), 0.16, 12, square)), t + beat / 2, 0.12, music)
        add(hat, t + beat / 2, 0.06, music)
        t += beat
    add(hush(a["load"] + 1.75 - a["ran"], 3), a["ran"], 0.10)
    drone(a["load"] + 1.8, a["like"] + 2.45, 0.17, (43.7, 46.2, 65.4, 92.5))
    t = a["one"]
    while t < a["like"] + 2.2:
        add(tone((50,), 0.22, 20), t, 0.34)
        add(tone((46,), 0.22, 20), t + 0.16, 0.22)
        t += 0.8 if t < a["like"] else 0.55
    bells(a["like"] + 4.0, p.end - 0.5, (69, 76, 81, 83), 0.3, 0.07)

    # the game's own sounds, made up here
    def saved(at, g=0.11):
        for k, f in enumerate((587.3, 880, 1174.7, 1760)):
            add(crunchy(tone((f, f * 1.501), 0.9, 5)), at + k * 0.08, g)
        add(slide(300, 1500, 0.6, 3), at, 0.05)

    def loads(at, long):
        add(crunchy(slide(1800, 180, 0.3, 4)), at, 0.16)
        for k in range(int(long / 0.09)):
            add(crunchy(tone((700 + 180 * (k % 4),), 0.06, 30, square)), at + k * 0.09, 0.05)
        add(crunchy(slide(200, 1600, 0.25, 3)), at + long - 0.12, 0.12)

    def question(at, g=0.2):
        for k, f in enumerate((311.1, 233.1)):
            add(crunchy(tone((f, f * 1.414), 0.4, 6, square)), at + k * 0.16, g * 0.5)
        add(load("ui_error_1"), at, g)

    def yes(at, g=0.25):
        add(load("ui_confirm_1"), at, g)
        add(tone((130,), 0.2, 16), at, g * 0.8)

    def deleted(at, g=0.14):
        for k in range(14):
            add(crunchy(tone((1300 - 80 * k + 90 * (k % 3),), 0.09, 24, square)), at + k * 0.065, g * 0.4)
        add(slide(400, 60, 1.0, 2.5), at, g)
        add(load("ui_glitch_1"), at, g)

    question(0.1, 0.16)
    add(slide(65, 34, 1.4, 2.2), 0.05, 0.4)
    add(load("whoosh_1"), bye, 0.15)
    add(load("amb_park"), a["found"], 0.05)
    for k in range(4):
        add(load("step_grass_%d" % k), a["found"] + 0.2 + k * 0.32, 0.12)
    x = secs(a["joke"] - a["found"])
    add((np.sin(2 * PI * 220 * x) + np.sin(2 * PI * 330.7 * x)) * (0.6 + 0.4 * np.sin(2 * PI * 3 * x)) * np.minimum(1, x), a["found"], 0.05)
    saved(a["real"] + 1.3)
    add(slide(500, 900, 0.35, 2), a["pond"] + 1.0, 0.05)
    sp = secs(0.9)
    add(np.convolve(r.normal(0, 1, len(sp)), np.ones(4) / 4, "same") * np.exp(-sp * 5) * np.minimum(1, sp * 60), a["pond"] + 1.5, 0.42)
    add(slide(180, 60, 0.4, 7), a["pond"] + 1.5, 0.3)
    for k in range(5):
        add(slide(300 + 90 * k, 700 + 90 * k, 0.09, 8), a["pond"] + 1.72 + k * 0.08, 0.09)
    for sid, d, long in LOADS:
        loads(a[sid] + d, long)
    add(load("bird_1"), a["pond"] + 3.2, 0.08)
    add(load("ui_question_1"), a["maths"] + 0.1, 0.14)
    for k, f in enumerate((233.1, 220, 207.7)):
        add(crunchy(tone((f, f * 2.01), 0.4, 6, square)), a["failed"] + 0.05 + k * 0.18, 0.07)
    saved(a["failed"] + 1.6, 0.07)
    for k in range(2):
        add(load("bodyfall_%d" % k), a["bully"] + 0.05 + k * 0.6, 0.3)
    for i, t0 in enumerate(TRIES[:-1]):
        d = TRIES[i + 1] - t0
        add(load("hit_soft_%d" % (i % 5)), a["tries"] + t0 + d * (0.5 if i % 4 == 2 else 0.3), 0.34)
        if d > 0.25:
            add(slide(300, 900, d * 0.5, 2), a["tries"] + t0 + d * 0.35, 0.05)
        if i:
            add(crunchy(slide(1500, 300, 0.1, 6)), a["tries"] + t0, 0.12)
    add(load("whoosh_1"), a["won"] + 0.05, 0.25)
    add(load("metal_heavy_2"), a["won"] + 0.42, 0.42)
    for k, f in enumerate((523.3, 659.3, 784, 1046.5)):
        add(crunchy(tone((f, f * 2.01), 0.5, 6, square)), a["won"] + 0.55 + k * 0.1, 0.06)
    for k in range(5):
        add(tone((1318 + 150 * k,), 0.4, 8), a["ellie"] + 0.2 + k * 0.28, 0.035)
    add(crunchy(slide(330, 110, 0.7, 2)), a["ew"] + 0.45, 0.13)
    add(crunchy(slide(700, 30, 0.8, 1.5)), freeze, 0.32)          # everything stops
    question(freeze + 0.87, 0.26)
    add(load("ui_toggle_1"), a["yes"] + 0.5, 0.2)
    yes(a["yes"] + 0.98)
    deleted(a["yes"] + 2.05)
    for t0, g in ((0.28, 0.3), (1.63, 0.3)):
        add(load("punch_1"), a["kept"] + t0, g)
    add(load("cloth_2"), a["kept"] + 2.0, 0.3)
    for k in range(9):
        add(load("ui_error_%d" % (k % 6)), a["asking"] + k * 0.16, 0.13)
        add(load("ui_confirm_1"), a["asking"] + k * 0.16 + 0.22, 0.09)
    question(a["asking"] + 1.87, 0.18)
    yes(a["ben"] + 0.45)
    deleted(a["ben"] + 0.75)
    question(a["mumfile"] - 0.58, 0.2)
    yes(a["mumfile"] + 0.25, 0.2)
    deleted(a["mumfile"] + 0.35, 0.13)
    add(slide(80, 30, 1.3, 2), a["mumfile"] + 0.35, 0.24)
    for k, f in enumerate((784, 1046.5)):
        add(crunchy(tone((f, f * 2.01), 0.5, 6)), a["mumfile"] + 1.12 + k * 0.1, 0.07)
    add(load("door_open_0"), a["home"] - 0.2, 0.4)
    add(load("wood_knock_1"), a["home"] + 0.02, 0.35)
    add(load("step_wood_1"), a["home"] + 0.4, 0.3)
    add(load("amb_house"), a["home"] + 2.0, 0.05)
    for k in range(int((a["load"] + 1.4 - a["ran"]) / 0.165)):
        add(load(("step_concrete_%d" if k * 0.165 < a["fix"] - a["ran"] else "step_grass_%d") % (k % 5)), a["ran"] + k * 0.165, 0.2)
    slam = a["load"] + 1.79
    add(load("metal_heavy_1"), slam, 0.4)
    add(slide(110, 32, 1.0, 3), slam, 0.6)
    x = secs(a["one"] - slam)
    add(crunchy(np.tanh(3 * np.sin(2 * PI * 57 * x)) * (np.sin(2 * PI * 11 * x) > -0.2) * np.exp(-x * 1.5)), slam, 0.16)
    question(a["load"] + 2.17, 0.28)
    for d in (0.75, 1.2):
        add(load("ui_toggle_1"), a["one"] + d, 0.25)
    add(crunchy(tone((233.1, 246.9, 349.2, 370), 2.4, 1.6)), a["one"] + 1.97, 0.11)
    add(slide(70, 32, 2.2, 1.4), a["one"] + 1.95, 0.34)
    for k in range(9):
        add(load("ui_toggle_1"), a["like"] + k / 2.2, 0.12 if k / 2.2 < 2 else 0)
    yes(a["like"] + 2.33, 0.4)
    add(slide(2400, 60, 0.25, 6), a["like"] + 2.45, 0.2)
    add(load("amb_night"), a["like"] + 3.05, 0.09)
    saved(a["like"] + 4.0, 0.09)

    for sid, _, _, _ in SCRIPT:
        s = p.voice[sid]
        i = int(a[sid] * SR)
        voice[i:i + len(s)] += s
    env = np.abs(voice)
    k = SR // 8
    env = np.convolve(env[::48], np.ones(k // 48) / (k // 48), "same").repeat(48)[:len(voice)]
    env = np.pad(env, (0, len(voice) - len(env)))
    duck = 1 - 0.5 * np.clip(env / (0.25 * env.max()), 0, 1)     # the music steps back while he talks
    m = (music * 0.8 + fx * 0.85) * duck + voice / np.abs(voice).max() * 0.85
    m = m[:n]
    m[-SR // 6:] *= np.linspace(1, 0, SR // 6)
    sf.write(out, m / max(1, np.abs(m).max() * 1.05), SR)


# ------------------------------------------------------------------ making the video
def part(job):
    k, first, last, voice_dir, path = job
    p = Plan(voice_dir)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-threads", "1",
                           "-crf", "20", "-preset", "fast", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    before = None
    for i in range(first, last):
        f, before = frame(i, p, before)
        ff.stdin.write(f.tobytes())
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("ffmpeg failed on part %d" % k)
    return path


def thumbnail(out):
    s = skia.Surface(W, H)
    c = s.getCanvas()
    with cam(c, 260, 300, 1.0):
        put(c, park("night"), -240, -420, 1000, 1460)
        glow(c, 260, 330, 360, LOST, 0.6)
        show(c, mx(arms=((1.5, 0.3, 1.2), (1.5, 0.3, 1.2))), 260, 800, 2.45, 0, "scared", light=(0, 0.3, 0.9), warm=(1.0, 0.62, 0.52), cold=(0.42, 0.42, 0.54))
        corners(c, 0.6, (260, 330), 380)
    fade(c, 0, 0, W, 190, ((0, 0, 0), 0.85), ((0, 0, 0), 0))
    panel(c, 20, 388, 320, 164)
    icon(c, "mum", 38, 408, 122)
    text(c, "MUM", 180, 452, 50)
    c.drawRect(rect(178, 474, 72, 46), fill((60, 130, 220)))
    text(c, "YES", 214, 508, 30, WHITE, centre=True)
    text(c, "NO", 292, 508, 30, (150, 164, 176), centre=True)
    small_ = s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].copy()
    big = skia.Surface(1080, 1920)
    k = big.getCanvas()
    k.drawImage(image(P.big(P.old_tv(small_, small_, 1))), 0, 0)
    for line, y, size, rgb in (("DELETE", 280, 200, WHITE), ("YOUR MUM?", 450, 168, (255, 84, 66))):
        f = skia.Font(skia.Typeface("Liberation Sans", skia.FontStyle.Bold()), size)
        x = 540 - f.measureText(line) / 2
        k.drawString(line, x, y, f, skia.Paint(Color=col((0, 0, 0)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=26, StrokeJoin=skia.Paint.kRound_Join))
        k.drawString(line, x, y, f, fill(rgb, 1, True))
    Image.fromarray(big.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]).save(out, quality=93)


def record(voice_dir):
    """Say every line with the lively man voice."""
    import soundfile as sf
    sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
    try:                                                          # the newest torch lost this, and the voice still asks for it
        import torch
        torch.jit.script = lambda f=None, *a, **k: f
    except ImportError:
        pass
    import lively_man as L
    os.makedirs(voice_dir, exist_ok=True)
    for sid, who, line, _ in SCRIPT:
        if sid in SOUNDS:
            sounds, speed = SOUNDS[sid]
            s = L._load()[0].create(sounds, voice=L.VOICE, speed=speed, is_phonemes=True, trim=False)[0]
            s = L.soft_trim(np.asarray(s, np.float32))[0]
        else:
            s = L.narrate(line, pause=0.2 if who else 0.3)
        sf.write(os.path.join(voice_dir, sid + ".wav"), s, L.SR)


def main():
    if sys.argv[1] == "--voice":
        return record(sys.argv[2])
    if sys.argv[1] == "--thumbnail":
        return thumbnail(sys.argv[2])
    if sys.argv[1] == "--stills":
        p = Plan(sys.argv[4])
        os.makedirs(sys.argv[3], exist_ok=True)
        for s in sys.argv[2].split(","):
            Image.fromarray(frame(int(p.when(s) * FPS), p)[0]).save(os.path.join(sys.argv[3], s + ".jpg"))
        return
    out, voice_dir = sys.argv[1:3]
    p = Plan(voice_dir)
    n, k = int(p.end * FPS), os.cpu_count()
    cuts = [n * i // (k * 3) for i in range(k * 3 + 1)]
    jobs = [(i, cuts[i], cuts[i + 1], voice_dir, "%s.%d.mp4" % (out, i)) for i in range(k * 3)]
    with ProcessPoolExecutor(k) as pool:
        parts = pool.map(part, jobs)
        sound(p, out + ".wav")
        parts = list(parts)
    with open(out + ".txt", "w") as f:
        f.writelines("file '%s'\n" % os.path.abspath(x) for x in parts)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-i", out + ".wav", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    for x in parts + [out + ".txt", out + ".wav"]:
        os.remove(x)
    print("%.1f s -> %s" % (p.end, out))


if __name__ == "__main__":
    main()
