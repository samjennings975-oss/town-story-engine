"""In This Town, Don't Wave Back: a 2D horror story Short, 1080x1920 at 60 fps, with voice, music and sounds.

    python tools/dont_wave_back.py out.mp4                          the whole video
    python tools/dont_wave_back.py --stills hi+1,town+2 dir         a few frames as pictures, to check them

Drawing, captions and rendering come from pendulum_video.py (same installs, Python 3.12 because of misaki).

Voice: the lively man, slower than usual. The tall man's one line is a real whisper: a Kokoro voice with its hum taken
out and replaced by breath (see whisper()).

The first shot and the twist are the same drawing, Film.window. The tall man is already standing in the dark behind
Noah in the first shot, very faint, for anyone who goes back to check.
"""
import math
import os
import sys
import wave

import numpy as np
import skia

import pendulum_video as V
from newton_leibniz import Film as Newton, bare
from pendulum_video import MID, PI, ROOT, SR, W, H, ease, font, lerp, mix, rgb

SPEED = 0.75                                                      # the usual lively man is 0.83
P = 0.45
SCRIPT = [
    ("hi", "Hi.", 0.55),
    ("town", "In this town, a man stands in the street at three A M.", 0.4),
    ("waves", "And he waves.", 0.6),
    ("never", "You never, ever wave back.", 1.1),
    ("nobody", "Nobody told me that.", P),
    ("moved", "I'd just moved here.", P),
    ("nailed", "I did think the nailed up curtains were a bit much.", 3.0),
    ("first", "The first night, I saw him.", P),
    ("lonely", "He looked lonely.", 0.6),
    ("so", "So I waved.", 3.6),
    ("stopped", "And he stopped.", 1.5),
    ("told", "I told the girl next door.", P),
    ("asked", "She only asked one thing.", 0.7),
    ("did", "Did you wave back?", 6.6),
    ("gate", "The next night, he was at my gate.", 0.6),
    ("still", "Still waving.", 0.7),
    ("longer", "But his arm was longer.", 3.6),
    ("third", "The third night, the street was empty.", 0.7),
    ("over", "I thought it was over.", 8.4),
    ("fourth", "The fourth night, I didn't look.", P),
    ("shut", "I shut my eyes, and counted to a hundred.", 1.5),
    ("nothing", "Nothing.", 7.6),
    ("leaned", "He leaned in close.", 0.6),
    ("whisp", "And he whispered.", 1.0),
    ("make", "Make someone else wave.", 2.2),
    ("why", "So that's why I'm telling you this.", 0.7),
    ("start", "I waved at you, at the start.", 0.6),
    ("remember", "Remember?", 3.4),
    ("please", "Please tell me you waved back.", 1.7),
    ("time", "What time is it, where you are?", 5.2),
]
NUMBERS = {("three", "a", "m"): "3 AM"}

INK = 0x05070D
ASH, COAT = 0x9AA6B4, 0x0B0E16                                    # the tall man
SKIN, PAJ, BROWN = 0xF0BE96, 0xE9B73C, 0x6B4226                   # Noah
RED = 0xFF4B3E
LIGHT = [1.0, 1.0, 1.0]                                           # everything drawn is multiplied by this
_pics = {}


# ------------------------------------------------------------------ voice
def whisper(s, deeper=0.9):
    """Speech -> whisper: keep the shape of the mouth (LPC), swap the hum of the voice for breath."""
    from scipy.linalg import solve_toeplitz
    from scipy.signal import lfilter
    n, hop, order = 720, 180, 26
    rng = np.random.default_rng(3)
    x = np.append(s[0], s[1:] - 0.95 * s[:-1]).astype(np.float64)
    x = np.pad(x, (n, n))
    out, win = np.zeros(len(x)), np.hanning(n)
    for i in range(0, len(x) - n, hop):
        f = x[i:i + n] * win
        r = np.correlate(f, f, "full")[n - 1:n + order]
        if r[0] < 1e-7:
            continue
        r[0] *= 1.0005
        a = solve_toeplitz(r[:-1], r[1:])
        e = max(r[0] - a @ r[1:], 1e-12)
        g = lfilter([1], np.append(1, -a), rng.normal(0, math.sqrt(e / n), n))
        out[i:i + n] += g * win
    out = lfilter([1, -0.55], [1, -0.5], out)
    k = np.arange(0, len(out) - 1, deeper)                        # slower and lower: a bigger throat
    out = np.interp(k, np.arange(len(out)), out)
    heard = np.flatnonzero(np.abs(out) > 0.02 * np.abs(out).max())
    return (out[heard[0]:heard[-1]] / np.abs(out).max() * 0.5).astype(np.float32)


def speak(cache):
    sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
    import lively_man
    lively_man.FIX["ɪn klˈOz"] = "ɪn klˈOs"                       # leaned in close (near), not close (shut)
    os.makedirs(cache, exist_ok=True)
    clips, words = {}, {}
    for sid, txt, _ in SCRIPT:
        p = os.path.join(cache, "%s-%08x-%g.npz" % (sid, sum(ord(ch) * 31 ** (i % 6) for i, ch in enumerate(txt)) & 0xffffffff, SPEED))
        if not os.path.exists(p):
            tts, spell = lively_man._load()
            if sid == "make":
                s, _ = tts.create(spell(txt)[0], voice="am_onyx", speed=0.72, is_phonemes=True, trim=False)
                s, tail = whisper(np.asarray(s, np.float32)), 0
            else:
                s, tail = lively_man.sentence(txt, SPEED)
            ph = [len(tts.tokenizer.phonemize(w.strip(",.?"), "en-us").replace("ˈ", "").replace("ˌ", "")) for w in txt.split()]
            np.savez(p, s=s, ph=ph, tail=tail)
        z = np.load(p)
        clips[sid] = z["s"]
        words[sid] = V.word_times(txt.split(), z["ph"], z["s"][:len(z["s"]) - int(z["tail"])])
        V.TAIL[sid] = int(z["tail"]) / SR
    return clips, words


# ------------------------------------------------------------------ drawing
def lit(col):
    return sum(int(min(255, ((col >> s) & 255) * k)) << s for s, k in zip((16, 8, 0), LIGHT))


def fill(col, a=1.0):
    return skia.Paint(Color=rgb(lit(col), a), AntiAlias=True)


def pen(col, w, a=1.0):
    return skia.Paint(Color=rgb(lit(col), a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                      StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)


class light:
    """with light(r, g, b): everything drawn inside is in that light."""

    def __init__(self, *k):
        self.k = k

    def __enter__(self):
        self.old, LIGHT[:] = LIGHT[:], self.k

    def __exit__(self, *_):
        LIGHT[:] = self.old


def rect(x, y, w, h):
    return skia.Rect.MakeXYWH(x, y, w, h)


def box(c, x, y, w, h, col, r=8, edge=6, a=1.0):
    c.drawRoundRect(rect(x, y, w, h), r, r, fill(col, a))
    if edge:
        c.drawRoundRect(rect(x, y, w, h), r, r, pen(INK, edge, a))


def poly(pts, close=True):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def curve(pts):
    """A smooth line through points."""
    p = skia.Path()
    p.moveTo(*pts[0])
    for i in range(1, len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        end = b if i == len(pts) - 2 else ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        p.quadTo(*a, *end)
    if len(pts) == 2:
        p.lineTo(*pts[1])
    return p


def shape(c, p, col, edge=6, ecol=INK, a=1.0):
    c.drawPath(p, fill(col, a))
    if edge:
        c.drawPath(p, pen(ecol, edge, a))


def glow(c, x, y, r, col, a, sy=1.0):
    if a <= 0.003:
        return
    c.save()
    c.translate(x, y)
    c.scale(1, sy)
    c.drawCircle(0, 0, r, skia.Paint(Shader=skia.GradientShader.MakeRadial((0, 0), r, [rgb(col, a), rgb(col, a * 0.35), rgb(col, 0)], [0, 0.45, 1]), Dither=True))
    c.restore()


def down(c, x, y, w, h, top, bottom):
    c.drawRect(rect(x, y, w, h), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y), (0, y + h)], [rgb(lit(top)), rgb(lit(bottom))]), Dither=True))


def pic(name, draw, w=W, h=H):
    """A picture that never changes is drawn once and kept."""
    if name not in _pics:
        s = skia.Surface(w, h)
        s.getCanvas().clear(0)
        draw(s.getCanvas())
        _pics[name] = s.makeImageSnapshot()
    return _pics[name]


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def drift(t, a=5.0):
    return a * math.sin(t * 0.7) + a * 0.5 * math.sin(t * 1.31 + 1), a * math.sin(t * 0.53 + 2) + a * 0.5 * math.sin(t * 1.13)


class cam:
    """Look at (x, y), z times closer; the hand holding the camera is never quite still."""

    def __init__(self, c, x, y, z, t=0.0, shake=0.0, roll=0.0):
        z = max(z, 1.025)                                         # never see past the edge of the picture
        x, y = clamp(x, 550 / z, W - 550 / z), clamp(y, 870 / z, H - 1070 / z)
        self.c, self.v = c, (x, y, z, t, shake, roll)

    def __enter__(self):
        c, (x, y, z, t, shake, roll) = self.c, self.v
        dx, dy = drift(t)
        c.save()
        c.translate(MID + dx + shake * math.sin(t * 91), 860 + dy + shake * math.cos(t * 77))
        c.rotate(roll)
        c.scale(z, z)
        c.translate(-x, -y)

    def __exit__(self, *_):
        self.c.restore()


# ------------------------------------------------------------------ people
def head(c, x, y, s, who, look=0.0, up=0.0, mood="ok", mouth=0.0, tilt=0.0, t=0.0, pale=0.0, tears=0.0, wide=1.0):
    """A blocky head whose chin is at (x, y), 138 tall at s = 1. mouth: how open it is. wide: size of scared pupils."""
    skin, hair = (SKIN, BROWN) if who == "noah" else (0xD79A6C, 0x231C2B)
    skin = mix(skin, 0xC9D3CF, pale)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rotate(tilt)
    if who == "mia":
        box(c, -92, -146, 184, 152, hair, 34)
    box(c, -74, -138, 148, 138, skin, 30)
    if who == "mia":
        shape(c, poly([(-76, -84), (-78, -132), (-40, -152), (40, -152), (78, -132), (76, -84), (58, -108), (20, -100), (-22, -104), (-56, -96)]), hair, 5)
        c.drawRoundRect(rect(34, -122, 34, 12), 5, 5, fill(0xFF6FA5))
    else:
        shape(c, poly([(-80, -72), (-88, -128), (-56, -160), (-30, -150), (0, -170), (26, -152), (64, -162), (84, -124), (80, -72), (64, -104), (34, -92),
                       (8, -108), (-24, -90), (-46, -108)]), hair, 5)
    ex, ey = look * 13, up * 8
    blink = (t * 0.31 + 0.2) % 1 > 0.968 and mood not in ("shock", "forced")
    for k in (-1, 1):
        px, py = k * 32 + ex * 0.7, -62 + ey * 0.5
        if mood == "closed":
            c.drawArc(rect(px - 14, py - 12, 28, 20), 20, 140, False, pen(INK, 6))
            continue
        if blink or mood == "squeeze":
            c.drawLine(px - 14, py - (6 if mood == "squeeze" else 0) * k, px + 14, py + (6 if mood == "squeeze" else 0) * k, pen(INK, 7))
            continue
        big = mood == "shock"
        rx, ry = (19, 23) if big else (15, 19)
        c.drawOval(rect(px - rx, py - ry, 2 * rx, 2 * ry), fill(0xFFFFFF))
        c.drawOval(rect(px - rx, py - ry, 2 * rx, 2 * ry), pen(INK, 4.5))
        r = 6.5 * wide if big else 10
        c.drawCircle(px + ex * 0.42, py + ey * 0.6, r, fill(INK))
        c.drawCircle(px + ex * 0.42 - r * 0.35, py + ey * 0.6 - r * 0.4, r * 0.32, fill(0xFFFFFF))
        if tears > 0.01:                                          # welling up, then running down
            c.drawArc(rect(px - rx, py - ry, 2 * rx, 2 * ry), 25, 130, False, pen(0x9FE0FF, 7, tears))
            c.drawLine(px + k * 4, py + 20, px + k * 8, py + 20 + 38 * tears, pen(0x9FE0FF, 9, 0.75 * tears))
            u = (t * 0.55 + 0.4 * k) % 1
            c.drawCircle(px + k * (4 + 5 * u), py + 22 + 44 * u, 7.5, fill(0xC8F0FF, tears))
    for k in (-1, 1):
        inner, outer = {"shock": (-102, -96), "sad": (-98, -86), "closed": (-90, -88), "squeeze": (-84, -92), "forced": (-102, -86), "relief": (-96, -90)}.get(mood, (-92, -92))
        if mood == "smile" and tears > 0:
            inner, outer = lerp(-92, -102, tears), lerp(-92, -86, tears)
        c.drawLine(k * 46 + ex * 0.6, outer, k * 18 + ex * 0.6, inner, pen(mix(hair, INK, 0.3), 7))
    if mouth > 0.12:
        w, h = 17 + 3 * mouth, 5 + 22 * mouth
        smile = mood in ("smile", "forced")
        if smile:
            p = skia.Path()
            p.moveTo(-30 + ex * 0.6, -34)
            p.quadTo(ex * 0.6, -26, 30 + ex * 0.6, -34)
            p.quadTo(ex * 0.6, -14 + 26 * mouth, -30 + ex * 0.6, -34)
            shape(c, p, 0x5A1620, 5)
        else:
            c.drawOval(rect(ex * 0.6 - w, -28 - h / 2, 2 * w, h), fill(0x5A1620))
            c.drawOval(rect(ex * 0.6 - w, -28 - h / 2, 2 * w, h), pen(INK, 5))
    elif mood in ("smile", "forced"):
        c.drawArc(rect(-32 + ex * 0.6, -56, 64, 40), 25, 130, False, pen(INK, 6.5))
    elif mood == "shock":
        c.drawOval(rect(-12 + ex * 0.6, -34, 24, 22), fill(0x5A1620))
        c.drawOval(rect(-12 + ex * 0.6, -34, 24, 22), pen(INK, 5))
    elif mood in ("sad", "squeeze"):
        c.drawArc(rect(-18 + ex * 0.6, -30, 36, 22), 205, 130, False, pen(INK, 6))
    else:
        c.drawArc(rect(-18 + ex * 0.6, -42, 36, 22), 25, 130, False, pen(INK, 6))
    c.restore()


def limb(c, pts, w, col, hand=None, edge=6):
    p = poly(pts, False)
    c.drawPath(p, pen(INK, w + 2 * edge))
    c.drawPath(p, pen(col, w))
    if hand:
        x, y = pts[-1]
        c.drawCircle(x, y, w * 0.62 + edge * 0.6, fill(INK))
        c.drawCircle(x, y, w * 0.62, fill(hand))


def bend(x, y, side, a, b, n1=76, n2=80):
    """Shoulder, elbow, hand. a, b: angle of upper and lower arm; 0 hangs down, 90 points outwards, 180 is straight up."""
    a, b = math.radians(a), math.radians(b)
    ex, ey = x + side * n1 * math.sin(a), y + n1 * math.cos(a)
    return [(x, y), (ex, ey), (ex + side * n2 * math.sin(b), ey + n2 * math.cos(b))]


def kid(c, x, y, s, who, left=(8, 4), right=(8, 4), t=0.0, legs=True, box_=False, **face):
    """Noah or Mia standing on (x, y), about 400 tall at s = 1. left, right: the arms on that side of the picture (see bend)."""
    top, low, skin = (PAJ, 0x4A5A86, SKIN) if who == "noah" else (0x9C6BD6, 0x3A3F58, 0xD79A6C)
    skin = mix(skin, 0xC9D3CF, face.get("pale", 0))
    b = 2.5 * math.sin(t * 2.2)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if legs:
        for k in (-1, 1):
            box(c, k * 34 - 29, -112, 58, 96, low)
            box(c, k * 34 - 34, -26, 70, 26, 0xE8E4D8 if who == "noah" else 0x20222E, 9)
    for side, (p, q) in ((-1, left), (1, right)):
        if p < 60:
            limb(c, bend(side * 74, -232 + b, side, p, q), 42, top, skin)
    box(c, -72, -262 + b, 144, 166, top, 18)
    if who == "noah":
        for i in range(3):
            c.drawCircle(0, -222 + 40 * i + b, 6, fill(0xFFF6DF))
        for k in (-1, 1):
            shape(c, poly([(0, -246 + b), (k * 40, -262 + b), (k * 46, -228 + b)]), 0xF6D27A, 4)
    else:
        c.drawRect(rect(-69, -190 + b, 138, 24), fill(0xF2C94C))
    for side, (p, q) in ((-1, left), (1, right)):
        if p >= 60:
            pts = bend(side * 74, -232 + b, side, p, q)
            if q > 100:                                           # a raised hand has fingers
                c.save()
                c.translate(*pts[-1])
                c.rotate(side * (180 - q))
                for wide_, colr in ((25, INK), (14, skin)):
                    for i in range(4):
                        a = (i - 1.5) * 0.24
                        c.drawLine(30 * math.sin(a), -10, 74 * math.sin(a), -64 + 6 * abs(i - 1.5), pen(colr, wide_))
                    c.drawLine(-side * 10, 4, -side * 42, -12, pen(colr, wide_))
                c.restore()
            limb(c, pts, 42, top, skin)
            if q > 100:
                c.save()
                c.translate(*pts[-1])
                c.rotate(side * (180 - q))
                for i in range(4):
                    a = (i - 1.5) * 0.24
                    c.drawLine(24 * math.sin(a), -8, 74 * math.sin(a), -64 + 6 * abs(i - 1.5), pen(skin, 14))
                c.restore()
    if box_:
        box(c, -92, -214 + b, 184, 130, 0xC1904F, 6)
        c.drawRect(rect(-14, -211 + b, 28, 124), fill(0xE3C48A))
        for k in (-1, 1):
            c.drawCircle(k * 92, -140 + b, 26, fill(INK))
            c.drawCircle(k * 92, -140 + b, 21, fill(skin))
    head(c, 0, -262 + b, s=1.0, who=who, t=t, **face)
    c.restore()


def long_hand(c, x, y, s, ang, t=0.0, curl=0.0, col=ASH, edge=INK, spread=1.0):
    """The tall man's hand: the wrist at (x, y), fingers far too long. ang 0 points up. curl 0 open .. 1 folded over."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    lines = []
    for i, (bx, a, n) in enumerate(((-22, -17, 104), (-8, -6, 124), (8, 5, 118), (22, 16, 96), (26, 52, 66))):
        a = math.radians(a * spread + 3 * math.sin(t * 2.3 + i * 0.9))
        by = -52 if i < 4 else -22
        k = 1 - 0.75 * curl
        mx, my = bx + n * 0.5 * math.sin(a), by - n * 0.5 * math.cos(a) * (1 - 0.3 * curl)
        b = a + 0.16 * math.sin(t * 1.9 + i) - 0.1 * (i - 1.5) * 0.4
        lines.append([(bx * 0.8, by + 18), (mx, my), (mx + n * 0.62 * math.sin(b), my - n * 0.62 * math.cos(b) * k + curl * 34)])
    palm = poly([(-15, 6), (-29, -46), (-20, -62), (20, -62), (31, -44), (15, 6)])
    c.drawPath(palm, pen(edge, 11))
    for q in lines:
        c.drawPath(curve(q), pen(edge, 23))
    c.drawPath(palm, fill(col))
    for i, q in enumerate(lines):
        c.drawPath(curve(q), pen(col, 13))
        c.drawCircle(*q[1], 7.6, fill(mix(col, 0xFFFFFF, 0.12)))
        ux, uy = q[2][0] - q[1][0], q[2][1] - q[1][1]
        n = math.hypot(ux, uy) or 1
        c.drawLine(q[2][0], q[2][1], q[2][0] + ux / n * 9, q[2][1] + uy / n * 9, pen(mix(col, 0x20242C, 0.65), 6))
    c.restore()


def tall_man(c, x, y, s, wave=None, reach=1.0, t=0.0, tilt=0.0, turn=0.0, eyes=0.0, smile=0.0, rim=0x3A4664, col=COAT, skin=ASH, lean=0.0):
    """About 1000 tall at s = 1, standing on (x, y). wave: angle of the lower arm (180 straight up), or None for hanging.
    reach stretches that arm. No face at all, until eyes and smile."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rotate(lean)

    def limb_(pts, w):
        p = curve(pts)
        c.drawPath(p, pen(rim, w + 7))
        c.drawPath(p, pen(col, w))
    sway = 5 * math.sin(t * 0.9)
    for k in (-1, 1):
        limb_([(k * 20, -430), (k * 25, -210), (k * 23, -6)], 25)
        c.drawOval(rect(k * 25 - 21 + k * 5, -16, 42, 18), fill(col))
    limb_([(-56 + sway, -800), (-86 + sway, -620), (-80, -430)], 24)
    long_hand(c, -80, -432, 0.62, 180, t, 0.1, skin, col, 0.5)
    coat = skia.Path()
    coat.moveTo(-20 + sway, -850)
    coat.quadTo(-66 + sway, -838, -68 + sway, -790)
    coat.quadTo(-46, -640, -62, -350)
    coat.lineTo(62, -350)
    coat.quadTo(46, -640, 68 + sway, -790)
    coat.quadTo(66 + sway, -838, 20 + sway, -850)
    coat.close()
    shape(c, coat, col, 4, rim)
    c.drawLine(sway, -800, 0, -360, pen(rim, 2.5, 0.6))
    if wave is None:
        limb_([(56 + sway, -800), (88 + sway, -620), (82, -430)], 24)
        long_hand(c, 82, -432, 0.62, 180, t, 0.1, skin, col, 0.5)
    else:
        a, b = math.radians(112 + 40 * min(1, reach - 1)), math.radians(wave)
        n1, n2 = 185 * (0.5 + 0.5 * reach), 225 * reach
        ex, ey = 60 + sway + n1 * math.sin(a), -800 + n1 * math.cos(a)
        hx, hy = ex + n2 * math.sin(b), ey + n2 * math.cos(b)
        limb_([(58 + sway, -798), (ex, ey), (ex + (hx - ex) * 0.4 + 9 * reach, ey + (hy - ey) * 0.4), (hx, hy)], 23)
        long_hand(c, hx, hy, 0.72, 180 - wave, t, 0, skin, col)
    c.drawLine(sway, -840, sway, -885, pen(mix(skin, 0, 0.35), 22))
    man_head(c, sway, -872, 1, tilt, turn, eyes, smile, skin, col)
    c.restore()


def man_head(c, x, y, s, tilt=0.0, turn=0.0, eyes=0.0, smile=0.0, skin=ASH, edge=COAT):
    """A smooth, blank, too-long head with its chin at (x, y), 130 tall at s = 1."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rotate(tilt)
    p = skia.Path()
    p.moveTo(0, 2)
    p.cubicTo(-34, 0, -46, -52, -44, -84)
    p.cubicTo(-42, -118, -22, -132, 0, -132)
    p.cubicTo(22, -132, 42, -118, 44, -84)
    p.cubicTo(46, -52, 34, 0, 0, 2)
    shape(c, p, skin, 5 / s ** 0.75, edge)
    c.save()
    c.clipPath(p, True)
    c.drawRect(rect(-50, -140, 100, 150), skia.Paint(Shader=skia.GradientShader.MakeLinear([(-46, 0), (30, 0)], [rgb(lit(edge), 0.6), rgb(lit(edge), 0)])))   # one side in shadow
    dx = 16 * turn
    for k in (-1, 1):
        c.drawOval(rect(k * 17 + dx - 12, -86, 24, 32), fill(edge, 0.3))       # hollows where eyes should be
        if eyes > 0.01:
            c.drawOval(rect(k * 17 + dx - 11, -70 - 15 * eyes, 22, 30 * eyes), fill(0x020306))
            c.drawCircle(k * 17 + dx, -70, 4.6 * eyes, fill(0xFFFFFF, eyes))
    if smile > 0.01:
        w = 30 * (0.35 + 0.65 * smile)
        q = skia.Path()
        q.moveTo(dx - w, -36 - 12 * smile)
        q.quadTo(dx, -14, dx + w, -36 - 12 * smile)
        q.quadTo(dx, -14 + 20 * smile, dx - w, -36 - 12 * smile)
        shape(c, q, 0xE9E4D2, 3.5, 0x020306)
        c.clipPath(q, True)
        for i in range(-3, 4):
            c.drawLine(dx + i * w * 0.24, -34, dx + i * w * 0.24, -8, pen(0x020306, 1.8, 0.8))
    c.restore()
    c.restore()


# ------------------------------------------------------------------ places
def curtains(c, x, y, w, h, col, nails=True, gap=0.0):
    c.save()
    c.clipRect(rect(x, y, w, h), True)
    c.drawRect(rect(x, y, w, h), fill(0x06080E))
    for k in (0, 1):
        x0 = x if k == 0 else x + w / 2 + gap * w / 2
        ww = w / 2 * (1 - gap)
        c.drawRect(rect(x0, y, ww, h), fill(col))
        for i in range(1, 5):
            c.drawLine(x0 + ww * i / 5, y, x0 + ww * i / 5 + 3, y + h, pen(mix(col, INK, 0.4), max(2, w * 0.018)))
    if gap < 0.02:
        c.drawLine(x + w / 2, y, x + w / 2, y + h, pen(INK, max(2, w * 0.018)))
    c.restore()
    if nails:
        for i in range(5):
            yy = y + h * (i + 0.5) / 5
            for xx in (x + w * 0.06, x + w * 0.44, x + w * 0.56, x + w * 0.94):
                c.drawCircle(xx, yy, max(2.5, w * 0.026), fill(INK))
                c.drawCircle(xx - w * 0.004, yy - w * 0.005, max(1.8, w * 0.018), fill(0xC9CED8))


def pane(c, x, y, w, h, nails=True):
    box(c, x - 9, y - 9, w + 18, h + 18, 0xD8D2C2, 5, 5)
    curtains(c, x, y, w, h, 0x8C3F46 if int(x) % 2 else 0x5D6B52, nails)
    box(c, x - 18, y + h + 8, w + 36, 14, 0xD8D2C2, 4, 4)


def house(c, x, y, w, h, wall, roof, door):
    """A house standing on (x, y), its left bottom corner. Every curtain is nailed shut."""
    box(c, x + w * 0.72, y - h - w * 0.42, w * 0.1, w * 0.3, 0x7A4A40, 3, 5)
    box(c, x, y - h, w, h, wall, 3)
    for i in range(1, int(h / 26)):
        c.drawLine(x + 4, y - h + i * 26, x + w - 4, y - h + i * 26, pen(mix(wall, INK, 0.25), 2.5))
    shape(c, poly([(x - w * 0.07, y - h), (x + w * 0.5, y - h - w * 0.42), (x + w * 1.07, y - h)]), roof, 7)
    for k in (0.16, 0.62):
        pane(c, x + w * k, y - h * 0.9, w * 0.22, h * 0.28)
    pane(c, x + w * 0.56, y - h * 0.42, w * 0.3, h * 0.26)
    box(c, x + w * 0.16, y - h * 0.46, w * 0.24, h * 0.46, door, 4, 5)
    c.drawCircle(x + w * 0.35, y - h * 0.22, 4.5, fill(0xF2C94C))


def bare_tree(c, x, y, s, seed=1):
    rng = np.random.default_rng(seed)

    def go(x, y, a, n, w, k):
        x2, y2 = x + n * math.sin(a), y - n * math.cos(a)
        c.drawLine(x, y, x2, y2, pen(0x2B2A33, w))
        if k:
            for da in (-0.45, 0.4) if k < 4 else (-0.35, 0.1, 0.5):
                go(x2, y2, a + da + rng.uniform(-0.2, 0.2), n * rng.uniform(0.62, 0.8), w * 0.62, k - 1)
    go(x, y, rng.uniform(-0.06, 0.06), 120 * s, 20 * s, 5)


def street_base(c):
    """The street from Noah's window: houses, road, his own front garden."""
    down(c, -400, -600, 1900, 1600, 0x4E6C94, 0xA9BACB)
    bare_tree(c, 30, 1000, 1.5, 5)
    bare_tree(c, 1010, 1000, 1.7, 8)
    house(c, -130, 992, 330, 330, 0x9FA9A3, 0x4B4657, 0x6D3F3A)
    house(c, 285, 992, 350, 370, 0xB79E86, 0x5A3F3C, 0x3F5A6B)
    house(c, 760, 992, 350, 320, 0x93A0B5, 0x3E475C, 0x55613F)
    c.drawRect(rect(-400, 990, 1900, 60), fill(0x9A9AA0))
    for i in range(-3, 14):
        c.drawLine(i * 110, 992, i * 110 - 14, 1048, pen(0x6C6C75, 3))
    c.drawRect(rect(-400, 1048, 1900, 14), fill(0xC4C4C6))
    c.drawRect(rect(-400, 1062, 1900, 210), fill(0x4A4D58))
    for i in range(-2, 8):
        c.drawRect(rect(i * 190, 1158, 100, 12), fill(0xD8D8CC))
    c.drawRect(rect(-400, 1272, 1900, 80), fill(0x9A9AA0))
    c.drawRect(rect(-400, 1268, 1900, 12), fill(0xC4C4C6))
    c.drawRect(rect(-400, 1350, 1900, 900), fill(0x4F7A4C))
    c.drawPath(poly([(455, 1350), (625, 1350), (760, 2250), (320, 2250)]), fill(0xA59B8C))
    rng = np.random.default_rng(3)
    for _ in range(260):
        x, y = rng.uniform(-60, 1140), rng.uniform(1370, 2000)
        if abs(x - 540) > 95 + (y - 1350) * 0.17:
            c.drawLine(x, y, x + rng.uniform(-6, 6), y - rng.uniform(10, 24), pen(0x3C6340, 4))
    c.drawPath(poly([(742, 1030), (742, 560)], False), pen(INK, 24))                        # the lamp post
    c.drawPath(poly([(742, 1030), (742, 560)], False), pen(0x3B4150, 14))
    p = skia.Path()
    p.moveTo(742, 565)
    p.quadTo(742, 500, 640, 505)
    c.drawPath(p, pen(INK, 20))
    c.drawPath(p, pen(0x3B4150, 11))
    shape(c, poly([(596, 528), (612, 496), (668, 496), (684, 528)]), 0x3B4150, 5)
    box(c, 724, 1002, 36, 32, 0x3B4150, 4)


def fence(c, x=0):
    for i in range(-6, 19):
        px = i * 62
        if 445 < px + 22 < 635:
            continue
        shape(c, poly([(px, 1420), (px, 1262), (px + 22, 1236), (px + 44, 1262), (px + 44, 1420)]), 0xE3DFD3, 5)
    for a, b in ((-400, 446), (634, 1500)):
        for yy in (1292, 1372):
            box(c, a, yy, b - a, 18, 0xD2CDBF, 2, 5)
    for px in (424, 628):
        box(c, px, 1210, 30, 216, 0xD2CDBF, 5)
        c.drawCircle(px + 15, 1206, 17, fill(INK))
        c.drawCircle(px + 15, 1206, 12, fill(0xE3DFD3))
    for i in range(3):
        px = 466 + i * 54
        shape(c, poly([(px, 1412), (px, 1290), (px + 20, 1268), (px + 40, 1290), (px + 40, 1412)]), 0xE3DFD3, 5)
    c.drawLine(468, 1390, 612, 1312, pen(INK, 24))
    c.drawLine(468, 1390, 612, 1312, pen(0xD2CDBF, 13))


NIGHT = (0.20, 0.27, 0.46)
LAMP = (0.98, 0.80, 0.44)


def night_street(on):
    """The street at night, with the lamp off, or on."""
    def go(c):
        with light(*NIGHT):
            street_base(c)
        c.drawRect(rect(0, 0, W, 1000), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 700)], [rgb(0x03050C, 0.75), rgb(0x03050C, 0)])))
        if not on:
            return
        c.saveLayer()
        with light(*LAMP):
            street_base(c)
        cut = skia.Surface(W, H)
        q = cut.getCanvas()
        q.clear(0)
        glow(q, 640, 1060, 430, 0xFFFFFF, 1.0, 0.42)
        q.drawPath(poly([(606, 530), (674, 530), (860, 1080), (420, 1080)]), skia.Paint(AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26),
                   Shader=skia.GradientShader.MakeLinear([(0, 520), (0, 1080)], [rgb(0xFFFFFF, 0.75), rgb(0xFFFFFF, 0.4)])))
        c.drawImage(cut.makeImageSnapshot(), 0, 0, skia.SamplingOptions(), skia.Paint(BlendMode=skia.BlendMode.kDstIn))
        c.restore()
        c.drawPath(poly([(608, 530), (672, 530), (850, 1070), (430, 1070)]), skia.Paint(AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 20),
                   Shader=skia.GradientShader.MakeLinear([(0, 520), (0, 1070)], [rgb(0xFFD98A, 0.42), rgb(0xFFD98A, 0.04)])))
        glow(c, 640, 530, 170, 0xFFE7A8, 0.9)
        c.drawRoundRect(rect(606, 526, 68, 12), 6, 6, skia.Paint(Color=rgb(0xFFF8DC), AntiAlias=True))
    return go


def night_fence(c):
    with light(0.27, 0.34, 0.52):
        fence(c)


SEGS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "8": "abcdefg", "9": "abcdfg"}


def digits(c, x, y, h, txt, a=1.0, col=RED):
    """Red bedside-clock numbers centred on (x, y)."""
    w, th = h * 0.52, h * 0.115
    wid = [w * 0.42 if ch == ":" else w * 1.32 for ch in txt]
    x -= sum(wid) / 2
    for ch, ww in zip(txt, wid):
        cx = x + ww / 2
        x += ww
        if ch == ":":
            for k in (-1, 1):
                c.drawRect(rect(cx - th / 2, y + k * h * 0.2 - th / 2, th, th), fill(col, a))
            continue
        for seg in "abcdefg":
            horiz = seg in "adg"
            sx = cx + {"b": w / 2, "c": w / 2, "e": -w / 2, "f": -w / 2}.get(seg, 0)
            sy = y + {"a": -h / 2, "d": h / 2, "b": -h / 4, "f": -h / 4, "c": h / 4, "e": h / 4}.get(seg, 0)
            n, q = (w if horiz else h / 2) / 2 - th * 0.12, th / 2
            p = [(-n, 0), (-n + q, -q), (n - q, -q), (n, 0), (n - q, q), (-n + q, q)]
            c.drawPath(poly([(sx + u, sy + v) if horiz else (sx + v, sy + u) for u, v in p]), fill(col, a if seg in SEGS[ch] else 0.07 * a))


def clock(c, x, y, s, t, flip=None):
    """The bedside clock. flip: when it goes from 2:59 to 3:00."""
    three = flip is None or t >= flip
    k = 1 + (0.8 * math.exp(-(t - flip) * 5) if three and flip is not None else 0)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    glow(c, 0, 0, 520 * (0.8 + 0.2 * k), 0xFF2A1E, 0.24 * k, 0.8)
    with light(0.34, 0.3, 0.4):
        for sx in (-150, 150):
            box(c, sx - 30, 112, 60, 26, 0x20222E, 6)
        box(c, -250, -128, 500, 248, 0x5A5F73, 34, 9)
        box(c, -218, -98, 436, 188, 0x0B0508, 14, 6)
    digits(c, 0, -4, 128, "3:00" if three else "2:59", min(1, 0.9 * k))
    c.restore()


def siding(c):
    """The outside wall round Noah's window, in moonlight, with a hole where the glass is."""
    with light(0.24, 0.31, 0.5):
        c.drawRect(rect(-200, -200, 1500, 2400), fill(0xB4BBC4))
        for i in range(34):
            y = -200 + i * 72
            c.drawRect(rect(-200, y + 58, 1500, 14), fill(0x858D9B))
            c.drawLine(-200, y + 72, 1300, y + 72, pen(INK, 4))
        box(c, 148, 372, 784, 962, 0xE8E4D8, 8, 10)
        box(c, 100, 1322, 880, 62, 0xE8E4D8, 8, 10)
        c.drawRect(rect(112, 1386, 856, 34), fill(INK, 0.5))
    c.drawRect(rect(200, 424, 680, 860), skia.Paint(BlendMode=skia.BlendMode.kClear))
    c.drawRect(rect(200, 424, 680, 860), pen(INK, 10))


def noah_room(c):
    with light(0.36, 0.3, 0.34):
        down(c, 180, 400, 720, 900, 0x4A5580, 0x3A3F62)
        for i in range(7):
            c.drawLine(230 + i * 105, 400, 230 + i * 105, 1300, pen(0x37406A, 16))
        box(c, 262, 560, 150, 190, 0xD9C9A0, 3, 5)
        shape(c, poly([(290, 700), (337, 600), (384, 700)]), 0xD26A4F, 4)
        box(c, 640, 640, 220, 700, 0x3A2A24, 4, 6)
        c.drawLine(750, 646, 750, 1300, pen(INK, 5))
        box(c, 212, 1010, 150, 300, 0x5A4030, 4, 6)
    glow(c, 290, 950, 330, 0xFFB45A, 0.42)
    with light(1, 0.8, 0.55):
        shape(c, poly([(246, 950), (264, 880), (316, 880), (334, 950)]), 0xFFE0A0, 5)
        c.drawLine(290, 952, 290, 1006, pen(INK, 12))


def drapes(c):
    with light(0.4, 0.36, 0.46):
        for k in (0, 1):
            pts = [(196, 420), (330, 420), (300, 760), (262, 1000), (250, 1290), (196, 1290)]
            pts = [(1080 - x if k else x, y) for x, y in pts]
            shape(c, poly(pts), 0x7A4C8F, 7)
            for i in range(1, 4):
                a, b = 196 + i * 32, 196 + i * 13
                c.drawLine(1080 - a if k else a, 424, 1080 - b if k else b, 1286, pen(0x4C2E5E, 6))


def hall(c):
    with light(0.23, 0.27, 0.42):
        down(c, -200, -200, 1500, 1640, 0x76809A, 0x5C6580)
        c.drawRect(rect(-200, 1400, 1500, 900), fill(0x5B4334))
        for i in range(-6, 14):
            c.drawLine(540 + (i - 3.5) * 110, 1400, 540 + (i - 3.5) * 300, 2100, pen(0x38281F, 6))
        c.drawRect(rect(-200, 1372, 1500, 34), fill(0x8A90A0))
        shape(c, poly([(250, 1520), (830, 1520), (900, 1660), (180, 1660)]), 0x7A4B3A, 7)
        for i in range(3):
            c.drawLine(900, 520, 900 + 40 * i, 560, pen(INK, 9))
        box(c, 896, 560, 110, 420, 0x44607A, 30)
        c.drawCircle(950, 545, 14, fill(0xC9CED8))
        box(c, 216, 236, 648, 1166, 0xBDB6A6, 6, 9)
    with light(0.3, 0.32, 0.44):
        box(c, 256, 276, 568, 1124, 0x8C3F3A, 4, 9)
        for x, y, w, h in ((306, 930, 210, 400), (564, 930, 210, 400), (306, 520, 210, 230), (564, 520, 210, 230)):
            box(c, x, y, w, h, 0x7A332F, 6, 7)
        c.drawCircle(786, 900, 25, fill(INK))
        c.drawCircle(786, 900, 19, fill(0xE0B34A))
    with light(0.5, 0.65, 1.0):
        box(c, 330, 320, 420, 130, 0x8FA9C9, 60, 8)
        c.drawLine(540, 322, 540, 448, pen(INK, 7))


def bedroom(c):
    with light(0.24, 0.27, 0.42):
        down(c, -200, -200, 1500, 2400, 0x5A6690, 0x475078)
        for i in range(12):
            c.drawLine(i * 120 - 100, -200, i * 120 - 100, 1600, pen(0x4A5580, 18))
        box(c, 736, 330, 210, 260, 0xD9C9A0, 3, 6)
        shape(c, poly([(770, 540), (841, 390), (912, 540)]), 0xD26A4F, 5)
    c.save()                                                      # moonlight through the window
    c.clipPath(poly([(140, 240), (520, 170), (560, 620), (180, 690)]), True)
    c.drawRect(rect(0, 0, W, 900), skia.Paint(Color=rgb(0x9FC0FF, 0.2)))
    c.drawLine(330, 180, 372, 700, skia.Paint(Color=rgb(0x10172C, 0.9), StrokeWidth=18))
    c.drawLine(140, 470, 580, 392, skia.Paint(Color=rgb(0x10172C, 0.9), StrokeWidth=18))
    c.restore()
    with light(0.34, 0.33, 0.44):
        box(c, 150, 640, 780, 700, 0x7A5236, 40, 9)
        for i in range(5):
            box(c, 206 + i * 138, 700, 100, 500, 0x68442C, 16, 6)
        box(c, 270, 800, 540, 300, 0xE4E2E8, 70, 8)


class Film(Newton):
    master = "volume=3.6dB,alimiter=limit=0.84:level=0"          # a plain lift to about -16 LUFS: loudnorm would fill in the silences

    def __init__(self, cache):
        self.clips, wd = speak(cache)
        self.S, self.E, self.words, self.said, t = {}, {}, [], {}, 0.35
        for sid, _txt, gap in SCRIPT:
            d = len(self.clips[sid]) / SR - V.TAIL[sid]
            self.S[sid], self.E[sid] = t, t + d
            ws = [(w, t + a, t + b) for w, a, b in wd[sid]]
            self.said[sid] = [(bare(w), a) for w, a, b in ws]
            self.words.append(self.shown(ws))
            t += d + gap
        self.dur = t
        self.chunks = self.chunk()
        S, E, at = self.S, self.E, self.at
        # when things happen (the sounds use these too)
        self.flips = [S["first"] - 0.75, S["gate"] - 0.75, S["third"] - 0.75, S["fourth"] - 0.75, E["time"] + 1.15]
        self.stop = E["so"] + 1.5                                 # his hand stops
        self.dark = self.stop + 1.0                               # the streetlight goes out
        self.shutdoor = E["did"] + 2.0
        self.locks = [self.shutdoor + d for d in (0.55, 1.25, 1.85, 2.05, 2.22, 2.37, 2.5, 2.62)]
        self.taps = [E["over"] + 2.6 + 0.62 * i for i in range(3)]
        self.flap = self.taps[2] + 1.15
        self.lower = E["nothing"] + 0.3
        self.rise = self.lower + 2.3
        self.turn = E["remember"] + 0.7
        self.black = E["please"] + 0.75
        self.end = [self.flips[4] + 1.0 + 0.62 * i for i in range(3)]
        self.loud = {}
        for sid, s in self.clips.items():
            e = np.sqrt(np.convolve(s ** 2, np.ones(1200) / 1200, "same")[::400])
            self.loud[sid] = e / e.max()
        self.shots = [
            (0, self.hook), (S["town"] - 0.1, self.town), (S["waves"] - 0.15, self.he_waves), (S["never"] - 0.15, self.hook),
            (S["nobody"] - 0.35, self.van), (S["nailed"] - 0.15, self.nailed),
            (self.flips[0] - 0.8, self.bedside), (S["first"] - 0.1, self.town), (S["lonely"] - 0.12, self.he_waves), (S["so"] - 0.15, self.wave_back),
            (E["so"] + 0.9, self.he_waves), (self.dark + 1.35, self.wave_back),
            (S["told"] - 0.35, self.doorstep), (S["asked"] + 0.2, self.mia_close), (E["did"] + 0.55, self.nods), (self.shutdoor - 0.75, self.doorstep),
            (self.flips[1] - 0.8, self.bedside), (S["gate"] - 0.1, self.at_gate),
            (self.flips[2] - 0.8, self.bedside), (S["third"] - 0.1, self.town), (S["over"] - 0.3, self.wave_back), (E["over"] + 1.6, self.door),
            (self.flips[3] - 0.8, self.bedside), (S["fourth"] - 0.1, self.in_bed), (self.lower + 1.9, self.bed_end), (self.rise + 3.7, self.eyes),
            (S["leaned"] - 0.35, self.leaning), (S["why"] - 0.35, self.hook), (self.black, self.last)]

    def background(self):                                         # each place draws its own
        return None

    def voice(self, t):
        """How open a talking mouth is right now."""
        for sid, s in self.S.items():
            if s <= t < self.E[sid]:
                return float(self.loud[sid][min(int((t - s) * SR / 400), len(self.loud[sid]) - 1)])
        return 0.0

    def draw(self, c, t):
        k = max(i for i, (a, _) in enumerate(self.shots) if i == 0 or t >= a)
        c.clear(rgb(0x04050A))
        self.since = self.shots[k][0]
        self.until = self.shots[k + 1][0] if k + 1 < len(self.shots) else self.dur
        self.shots[k][1](c, t)
        self.finish(c, t)
        self.caption(c, t)

    def finish(self, c, t):
        """Dark corners and a little film grain over everything."""
        def corners(q):
            q.save()
            q.translate(MID, 880)
            q.scale(0.72, 1.12)
            q.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((0, 0), 1080, [rgb(0, 0), rgb(0, 0.12), rgb(0x010208, 0.86)], [0, 0.5, 1]), Dither=True))
            q.restore()
        c.drawImage(pic("corners", corners), 0, 0)
        if "grain" not in _pics:
            g = np.random.default_rng(1).integers(0, 256, (480, 480), dtype=np.uint8)
            _pics["grain"] = skia.Image.fromarray(np.dstack([g, g, g, np.full_like(g, 255)]), colorType=skia.kRGBA_8888_ColorType)
        f = int(t * 15)
        m = skia.Matrix.Scale(2, 2)
        m.postTranslate((f * 373) % 960, (f * 619) % 960)
        c.drawPaint(skia.Paint(Shader=_pics["grain"].makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions(), m), Alphaf=0.045, BlendMode=skia.BlendMode.kPlus))

    def fog(self, c, t, y, a, col=0x8FA6D0):
        for i in range(5):
            x = (i * 390 + t * (22 + 7 * i)) % 1900 - 400
            glow(c, x, y + 26 * math.sin(t * 0.3 + i * 2), 430, col, a, 0.24)

    def caption(self, c, t):
        cur = None
        for k, ch in enumerate(self.chunks):
            nxt = self.chunks[k + 1][0][1] if k + 1 < len(self.chunks) else 1e9
            if ch[0][1] - 0.04 <= t < min(nxt - 0.04, ch[-1][2] + 0.4):
                cur = ch
        if not cur:
            return
        creepy = self.S["make"] - 0.1 < t < self.E["make"] + 0.6
        size = 84
        f = font("cap", size)
        ws = [w[0].rstrip(",.").upper() for w in cur]
        gap = f.measureText(" ") * 1.05
        wid = [f.measureText(w) for w in ws]
        tot = sum(wid) + gap * (len(ws) - 1)
        s = min(1, 940 / tot)
        for front in (0, 1):
            c.save()
            c.translate(MID, 1470)
            c.scale(s, s)
            x = -tot / 2
            for i, (w, wd, q) in enumerate(zip(ws, wid, cur)):
                now = q[1] - 0.04 <= t < (cur[i + 1][1] - 0.04 if i + 1 < len(cur) else q[2] + 0.02)
                jx, jy = (3.5 * math.sin(t * 47 + i * 2), 3.5 * math.cos(t * 39 + i)) if creepy else (0, 0)
                if not creepy or t >= q[1] - 0.04:
                    pa = skia.Paint(AntiAlias=True, Color=rgb(RED if now or creepy else 0xF4F1E6)) if front else V.pen(0x020308, 20)
                    c.drawString(w, x + jx, size * 0.36 + jy, f, pa)
                x += wd + gap
            c.restore()

    # -------------------------------------------------------------- Noah at his window: the opening and the twist
    def window(self, c, t, zoom, mood, right, truth=0.0, man=0.0, mouth=0.0, look=0.0, fy=860, eyes=0.0, smile=0.0, turn=0.0, breath=0.0, shake=0.0, wide=1.0):
        """truth 0: he smiles. truth 1: the same smile, but we can see that he is crying. man: how clearly we see who is behind him."""
        with cam(c, 540, fy, zoom, t, shake):
            c.save()
            c.clipRect(rect(190, 414, 700, 880))
            c.drawImage(pic("room", noah_room), 0, 0)
            if truth > 0:
                c.drawRect(rect(190, 414, 700, 880), skia.Paint(Color=rgb(0x03040A, 0.55 * truth)))
            if man > 0.005:
                far = 0x1B1C2C
                tall_man(c, 684, 1890, 1.33, None, 1, t * 0.6, lerp(-10, 13, turn), lerp(-1, 0.1, turn), eyes, smile, rim=mix(far, 0x55648C, man), col=mix(far, 0x07090F, man),
                         skin=mix(far, ASH, man))
            kid(c, 455, 1600, 1.95, "noah", (10, 6), right, t, legs=False, mood=mood, mouth=mouth, look=look, tears=truth, tilt=2 * math.sin(t * 1.1), wide=wide)
            with light(*[1.0] * 3):
                if breath > 0.01:
                    glow(c, 460, 1010, 190 * (0.7 + 0.3 * breath), 0xDCE8FF, 0.5 * breath, 0.7)
            c.drawImage(pic("drapes", drapes), 0, 0)
            sheen = skia.Paint(AntiAlias=True, Color=rgb(0xBBD2FF, 0.13 - 0.07 * truth))
            for a, b in ((250, 110), (400, 40), (690, 70)):
                c.drawPath(poly([(a + 260, 400), (a + 260 + b, 400), (a - 160 + b, 1300), (a - 160, 1300)]), sheen)
            c.restore()
            c.drawImage(pic("siding", siding, W, H), 0, 0)

    def hook(self, c, t):
        S, E = self.S, self.E
        first = t < S["nobody"] - 0.4
        go = ease(t, 0.0, 0.25) if t < S["town"] else 1
        w = (122 * go + 8, 174 + 24 * math.sin(t * 7.2))
        if first:
            no = S["never"] - 0.2 < t                             # "never": the wave becomes a warning
            self.window(c, t, 1.0 + 0.035 * (t - self.since), "smile", (118, 178) if no else w, 0, 0.055, self.voice(t) * 0.9)
            return
        push = ease(t, S["why"] - 0.3, self.black - S["why"])
        self.window(c, t, 1.0 + 0.5 * push, "smile", w if t < S["remember"] - 0.1 else (118, 172 + 6 * math.sin(t * 30)), ease(t, S["why"] - 0.1, 1.2), 0.055 + 0.945 * ease(t, S["start"], 2.6),
                    self.voice(t) * 0.8, 0.5 * ease(t, self.turn, 0.6), lerp(860, 800, push), ease(t, self.turn + 0.7, 0.25), ease(t, self.turn + 1.3, 1.0), ease(t, self.turn, 1.1),
                    shake=2.0 * ease(t, self.turn + 0.7, 0.1))

    def wave_back(self, c, t):
        """The same window, seen from the street, on nights one and three."""
        S, E = self.S, self.E
        if t > S["over"] - 1:                                     # night three: nobody there, he breathes out
            u = ease(t, E["over"] + 0.1, 0.8) * (1 - ease(t, E["over"] + 1.1, 0.8))
            self.window(c, t, 1.3 + 0.03 * (t - self.since), "relief" if t > S["over"] + 0.5 else "sad", (8, 4), 0, 0, 0.5 * u, 0.6 * math.sin(t * 1.7) * (1 - ease(t, S["over"] + 0.4, 0.4)), 820, breath=u)
        elif t > self.stop:                                       # the light has gone out
            self.window(c, t, 1.45 + 0.08 * (t - self.since), "shock", (122, 171), 0, 0, 0, 0, 810, wide=1 - 0.4 * ease(t, self.since, 1))
        else:
            up = ease(t, S["so"] - 0.05, 0.35)
            self.window(c, t, 1.25, "smile", (118 * up + 8, 172 * up + 24 * up * math.sin(t * 7.2)), 0, 0, 0, 0, 830)

    # -------------------------------------------------------------- the street
    def lamp(self, t):
        if t > self.dark and t < self.S["gate"] - 2:
            return 0.0
        k = 1 - 0.14 * (math.sin(t * 41) > 0.93) - 0.05 * math.sin(t * 9)
        near = t - self.dark                                      # it stutters before it dies
        if -0.75 < near < 0:
            k *= 0.15 if math.sin(near * 34) > 0.1 else 1
        if self.S["gate"] - 0.2 < t < self.S["longer"] + 4:
            k *= 0.25 if math.sin(t * 13) * math.sin(t * 5.3) > 0.62 else 0.85
        return max(0.0, k)

    def street(self, c, t, x, y, z, man=None, front=None, shake=0.0):
        k = self.lamp(t)
        with cam(c, x, y, z, t, shake):
            c.drawImage(pic("off", night_street(False)), 0, 0)
            if k > 0:
                c.drawImage(pic("on", night_street(True)), 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=k))
            if man:
                glow(c, 600, 1040, 90, 0x000000, 0.75, 0.16)
                man(k)
            self.fog(c, t, 1100, 0.085)
            c.drawImage(pic("fence", night_fence), 0, 0)
            if front:
                front(k)
            self.fog(c, t * 1.4 + 40, 1390, 0.07)

    def arm(self, t):
        if t > self.stop and t < self.S["told"]:
            t = self.stop
        return 172 + 21 * math.sin(t * 2.6)

    def town(self, c, t):
        z = 1.12 + 0.05 * (t - self.since)
        empty = self.S["third"] - 0.5 < t < self.S["fourth"]
        self.street(c, t, 575, 860, z, None if empty else lambda k: self.under_lamp(c, t, k))

    def under_lamp(self, c, t, k, tilt=6.0):
        with light(*[lerp(0.35, 1, k) * q for q in (1.0, 0.93, 0.76)]):
            tall_man(c, 598, 1042, 0.46, self.arm(t), 1, t, tilt, rim=mix(0x26304A, 0xE0B868, k))

    def he_waves(self, c, t):
        z = 2.25 + 0.09 * (t - self.since)
        late = t > self.stop - 1.5 and t > self.S["so"]
        lean = 6 + (15 * ease(t, self.stop + 0.25, 0.5) if late else 0)          # his head tips when he sees the wave
        self.street(c, t, 625, 800, z, lambda k: self.under_lamp(c, t, k, lean))
        if late and t > self.dark:
            c.drawPaint(skia.Paint(Color=rgb(0x010206, 0.5)))

    def at_gate(self, c, t):
        S, E = self.S, self.E
        see = ease(t, S["gate"] + 0.5, 1.2)                       # first the empty street, then down to the gate
        grow = ease(t, S["longer"] + 0.2, 2.4)
        z = lerp(lerp(1.5, 1.12, see), 1.08, grow)
        reach = 1 + 1.05 * grow
        y = lerp(lerp(780, 960, see), 790, grow)
        with_man = ease(t, S["gate"] + 0.55, 0.5)

        def man(k):
            if with_man > 0:
                with light(0.62, 0.68, 0.85):
                    tall_man(c, 520, 1452, 0.86, 171 + 15 * math.sin(t * 2.6) / reach, reach, t, 9, rim=0x4A5C88)
        k = self.lamp(t)
        with cam(c, 555, y, z, t):
            c.drawImage(pic("off", night_street(False)), 0, 0)
            c.drawImage(pic("on", night_street(True)), 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=k))
            self.fog(c, t, 1100, 0.08)
            if with_man > 0:
                man(k)
            c.drawImage(pic("fence", night_fence), 0, 0)
            self.fog(c, t * 1.4 + 40, 1390, 0.08)

    def bedside(self, c, t):
        flip = min(self.flips, key=lambda f: abs(f - t))
        with cam(c, 540, 860, 1 + 0.06 * (t - self.since), t):
            with light(0.13, 0.13, 0.2):
                c.drawRect(rect(-100, 1010, 1300, 1200), fill(0x7A5236))
                c.drawLine(-100, 1010, 1300, 1010, pen(INK, 9))
            glow(c, 540, 1090, 520, 0xFF2A1E, 0.2, 0.22)
            clock(c, 540, 868, 1.55, t, flip)

    # -------------------------------------------------------------- moving in
    def van(self, c, t):
        def street(q):
            with light(0.74, 0.78, 0.86):
                down(q, 0, 0, W, 1100, 0x8D9AAA, 0xC9CFD4)
                bare_tree(q, 520, 1080, 2.2, 5)
                house(q, -70, 1080, 520, 540, 0x9FA9A3, 0x4B4657, 0x6D3F3A)
                house(q, 610, 1080, 540, 600, 0xB79E86, 0x5A3F3C, 0x3F5A6B)
                q.drawRect(rect(0, 1078, W, 120), fill(0xA8A8AE))
                for i in range(12):
                    q.drawLine(i * 120, 1080, i * 120 - 30, 1196, pen(0x77777F, 4))
                q.drawRect(rect(0, 1196, W, 18), fill(0xCFCFD2))
                q.drawRect(rect(0, 1214, W, 800), fill(0x565A66))
        k = 1 - (1 - clamp((t - self.since) / 1.5)) ** 3
        x = lerp(-620, 60, k)
        b = 3 * math.sin(t * 32) * (0.4 + (1 - k))
        with cam(c, 540, 880, 1.03 + 0.02 * (t - self.since), t):
            c.drawImage(pic("vanstreet", street), 0, 0)
            with light(0.8, 0.84, 0.92):
                glow(c, x + 290, 1322, 380, 0x000000, 0.5, 0.1)
                box(c, x - 60, 900 + b, 440, 350, 0xE9E6DC, 10, 8)
                c.drawRect(rect(x - 56, 1090 + b, 432, 44), fill(0xE0713C))
                f = font("cap", 62)
                c.drawString("MOVERS", x + 10, 1050 + b, f, fill(0x2A3350))
                shape(c, poly([(x + 380, 1250 + b), (x + 380, 1000 + b), (x + 490, 1000 + b), (x + 560, 1120 + b), (x + 580, 1250 + b)]), 0xE0713C, 8)
                shape(c, poly([(x + 410, 1110 + b), (x + 410, 1030 + b), (x + 476, 1030 + b), (x + 524, 1110 + b)]), 0xA9C6DC, 6)
                for wx in (x + 50, x + 460):
                    c.save()
                    c.translate(wx, 1260)
                    c.rotate(x * 0.9)
                    c.drawCircle(0, 0, 66, fill(INK))
                    c.drawCircle(0, 0, 32, fill(0xB8BCC8))
                    for i in range(5):
                        c.drawCircle(20 * math.cos(i * 1.257), 20 * math.sin(i * 1.257), 5, fill(INK))
                    c.restore()
                hop = ease(t, self.S["nobody"] + 0.2, 0.5)
                step = abs(math.sin((t - self.S["nobody"]) * 9)) * 16 * (1 - ease(t, self.S["moved"], 0.3))
                look = -0.9 + 1.8 * ease(t, self.S["moved"] + 0.3, 0.6)
                kid(c, lerp(1290, 845, hop), 1390 - step * (hop < 0.999), 1.28, "noah", (12, 20), (12, 20), t, box_=True, mood="ok", look=look, up=-0.6)

    def nailed(self, c, t):
        """A nailed-up window, close. Somebody inside opens the gap a finger wide, and looks at us."""
        S = self.S
        def wall(q):
            with light(0.68, 0.72, 0.8):
                q.drawRect(rect(-200, -200, 1500, 2400), fill(0xB79E86))
                for i in range(24):
                    q.drawLine(-200, i * 88, 1300, i * 88, pen(0x7E6B5B, 7))
                box(q, 130, 330, 820, 960, 0xE8E4D8, 8, 10)
                box(q, 80, 1284, 920, 66, 0xE8E4D8, 8, 10)
        gap = 0.13 * ease(t, S["nailed"] + 1.5, 0.5) * (1 - ease(t, self.E["nailed"] + 0.85, 0.1))
        shake = 7 * math.exp(-max(0, t - self.E["nailed"] - 0.95) * 9) if t > self.E["nailed"] + 0.95 else 0
        with cam(c, 540, 830, 1.0 + 0.09 * (t - self.since), t, shake):
            c.drawImage(pic("wall", wall), 0, 0)
            with light(0.7, 0.72, 0.8):
                curtains(c, 185, 385, 710, 850, 0x8C3F46, False, gap)
                if gap > 0.03:
                    c.save()
                    c.clipRect(rect(540 - 355 * gap, 385, 710 * gap, 850))
                    u = ease(t, S["nailed"] + 2.0, 0.4)
                    look = 13 * math.sin((t - S["nailed"]) * 3.1)
                    c.drawCircle(540, 760, 46 * u, fill(0xF3F0E4))
                    c.drawCircle(540 + look, 764, 20 * u, fill(0x4A6B4A))
                    c.drawCircle(540 + look, 764, 10 * u, fill(0x020306))
                    c.restore()
                for i in range(7):                                # nails down the middle, all round the edge
                    y = 430 + i * 126
                    for x in (215, 480 - 300 * gap, 600 + 300 * gap, 865):
                        c.save()
                        c.translate(x, y)
                        c.rotate((i * 47 + x) % 24 - 12)
                        c.drawCircle(4, 6, 19, fill(0x1A0D10, 0.5))
                        c.drawCircle(0, 0, 18, fill(INK))
                        c.drawCircle(0, 0, 14, fill(0xAEB4C0))
                        c.drawCircle(-4, -4, 5, fill(0xF2F5FA))
                        c.restore()
                c.drawRect(rect(185, 385, 710, 850), pen(INK, 10))

    # -------------------------------------------------------------- Mia
    def porch(self, c, t, opened, twist):
        def wall(q):
            with light(0.86, 0.86, 0.84):
                q.drawRect(rect(-200, -200, 1500, 1520), fill(0x93A0B5))
                for i in range(20):
                    q.drawLine(-200, i * 76, 1300, i * 76, pen(0x6B788F, 6))
                box(q, 440, 330, 500, 990, 0xE8E4D8, 6, 9)
                q.drawRect(rect(490, 380, 400, 940), fill(0x171A26))
                pane(q, 60, 520, 260, 330)
                q.drawRect(rect(-200, 1316, 1500, 900), fill(0x8F8C88))
                box(q, 380, 1312, 620, 60, 0xB9B5AE, 6, 9)
                q.drawRect(rect(-200, 1500, 1500, 700), fill(0x4F7A4C))
        c.drawImage(pic("porch", wall), 0, 0)
        with light(0.86, 0.86, 0.84):
            if opened > 0.01:
                c.save()
                c.clipRect(rect(490, 380, 400, 940))
                kid(c, 690, 1330, 1.62, "mia", (8, 4), (8, 4), t, mood="shock" if t > self.S["asked"] else "ok", look=-0.8, pale=ease(t, self.S["asked"] - 0.3, 0.8), wide=0.8)
                c.restore()
            w = 400 * (1 - 0.86 * opened)                         # the door swings shut towards us
            x0 = 890 - w
            lift = 34 * opened
            shape(c, poly([(x0, 380 - lift), (890, 380), (890, 1320), (x0, 1320 + lift)]), 0x3F6B5C, 8)
            if opened < 0.05:
                for x, y, ww, h in ((535, 440, 130, 330), (690, 440, 130, 330), (535, 850, 130, 400), (690, 850, 130, 400)):
                    box(c, x, y, ww, h, 0x35594D, 6, 7)
                c.drawString("7", 655, 830, font("cap", 60), fill(0xF2C94C))
                for i, at in enumerate(self.locks):               # eight locks, one after another
                    y = 420 + i * 108
                    k = clamp((t - at) / 0.1)
                    pop = 1 + 0.6 * math.exp(-max(0, t - at) * 8) * (t > at)
                    c.save()
                    c.translate(858, y)
                    c.scale(pop, pop)
                    if t > at:
                        glow(c, 0, 0, 80, 0xFFE28A, 0.8 * math.exp(-(t - at) * 6))
                    c.drawCircle(0, 0, 27, fill(INK))
                    c.drawCircle(0, 0, 21, fill(mix(0x8F939E, 0xF2C94C, k)))
                    c.rotate(90 * k)
                    c.drawLine(0, -11, 0, 11, pen(INK, 7))
                    c.restore()

    def doorstep(self, c, t):
        S = self.S
        late = t > self.S["did"]
        opened = 1 - ease(t, self.shutdoor - 0.3, 0.3)
        shake = sum(5 * math.exp(-(t - a) * 14) for a in [self.shutdoor] + self.locks if t > a)
        x, z = (545, 1.0 + 0.12 * ease(t, self.shutdoor + 0.3, 3)) if late else (540, 1.0 + 0.03 * (t - self.since))
        with cam(c, x, 900, z, t, shake):
            self.porch(c, t, opened, late)
            with light(0.9, 0.9, 0.88):
                glow(c, 250, 1505, 170, 0x000000, 0.5, 0.15)
                talk = 0 if late else 1
                kid(c, 250, 1500, 1.62, "noah", (8, 4), (40 * talk + 8, 120 * talk + 4 + 12 * talk * math.sin(t * 5)), t, look=0.95, up=-0.2, mood="sad" if late else "ok",
                    mouth=0 if late else 0.5 + 0.5 * math.sin(t * 17), wide=1)

    def close(self, c, t, who, col, **face):
        def back(q):
            down(q, 0, 0, W, H, mix(col, 0, 0.35), mix(col, 0, 0.75))
            for i in range(6):
                glow(q, 120 + i * 190, 500 + 170 * (i % 3), 260, col, 0.25)
        c.drawImage(pic("back%x" % col, back), 0, 0)
        dy = face.pop("dy", 0)
        with cam(c, 540, 860, 1.0 + 0.07 * (t - self.since), t):
            with light(0.88, 0.88, 0.9):
                kid(c, 540, 2240 + dy, 4.1, who, t=t, legs=False, **face)

    def mia_close(self, c, t):
        S = self.S
        saying = S["did"] <= t < self.E["did"]
        self.close(c, t, "mia", 0x4B5670, mood="shock", mouth=self.voice(t) if saying else 0.0, pale=ease(t, S["asked"] + 0.4, 1.3), look=-0.45 * (1 - ease(t, S["did"] - 0.2, 0.15)),
                   wide=1.25 - 0.5 * ease(t, S["asked"] + 0.4, 1.2))

    def nods(self, c, t):
        u = t - self.since - 0.15
        self.close(c, t, "noah", 0x5E7488, mood="sad", dy=34 * math.sin(clamp(u, 0, 0.98) * 12.8) ** 2, look=0.3, up=0.4 * math.sin(clamp(u, 0, 0.98) * 12.8) ** 2)

    # -------------------------------------------------------------- night three: the letterbox
    def door(self, c, t):
        u = ease(t, self.taps[2] + 0.35, 0.9)
        shake = sum(9 * math.exp(-(t - a) * 13) for a in self.taps if t > a)
        out = ease(t, self.flap + 0.15, 1.5)
        flap = ease(t, self.flap - 0.15, 0.35)
        with cam(c, 540, lerp(880, 850, u), 1.0 + 0.04 * (t - self.since) + 0.5 * u, t, shake):
            c.drawImage(pic("hall", hall), 0, 0)
            glow(c, 540, 385, 420, 0x7FA4E8, 0.13)
            with light(0.42, 0.42, 0.52):
                box(c, 384, 798, 312, 96, 0xE0B34A, 8, 8)
                c.drawRect(rect(408, 818, 264, 56), fill(0x010205))
                jig = 6 * math.exp(-(min((t - a for a in self.taps if t > a), default=9)) * 10)
                h = 60 * (1 - 0.78 * flap) + jig
                c.save()
                c.clipRect(rect(400, 790, 280, 110))
                shape(c, poly([(406, 816), (674, 816), (674 + 14 * flap, 816 + h), (406 - 14 * flap, 816 + h)]), 0xC9993A, 7)
                c.restore()
                if out > 0.01:
                    with light(0.6, 0.66, 0.8):
                        self.through_slot(c, t, out)

    def through_slot(self, c, t, k):
        """Fingers first, then a wrist, then far too much arm. Then it waves."""
        sway = 20 * math.sin((t - self.flap) * 4.2) * ease(t, self.flap + 1.3, 0.4)
        p0, p1 = (520, 834), (lerp(520, 455, k), lerp(850, 1050, k))
        p2 = (lerp(530, 640, k), lerp(860, 1070, k))
        hx, hy = lerp(536, 640, k) + sway * 1.2, lerp(866, 900, k)
        ang = lerp(180, 8, ease(k, 0.35, 0.65)) + sway
        q = skia.Path()
        q.moveTo(*p0)
        q.cubicTo(*p1, *p2, hx, hy)
        for col, w in ((INK, 44), (ASH, 31)):
            arm = pen(col, w)
            arm.setStrokeCap(skia.Paint.kButt_Cap)
            c.drawPath(q, arm)
        long_hand(c, hx, hy, 1.05, ang, t, 0.1 * (1 - k))

    # -------------------------------------------------------------- night four: in bed
    def blanket(self, c, top, t, lump=0.0):
        b = 5 * math.sin(t * 2.4)
        with light(0.3, 0.36, 0.56):
            p = skia.Path()
            p.moveTo(60, 2200)
            p.lineTo(110, top + 120)
            p.cubicTo(180, top + 10, 330, top - 8 - lump + b, 540, top - 14 - lump + b)
            p.cubicTo(750, top - 8 - lump + b, 900, top + 10, 970, top + 120)
            p.lineTo(1020, 2200)
            p.close()
            shape(c, p, 0x5C79B8, 10)
            c.save()
            c.clipPath(p, True)
            for i in range(7):
                for j in range(4):
                    c.drawCircle(130 + i * 140 + 70 * (j % 2), top + 170 + j * 170 + b, 26, fill(0x89A3DA))
            c.restore()
            fold = curve([(112, top + 118), (330, top + 44 - lump + b), (540, top + 36 - lump + b), (750, top + 44 - lump + b), (968, top + 118)])
            c.drawPath(fold, pen(INK, 9))

    def in_bed(self, c, t):
        S = self.S
        hide = ease(t, S["shut"] - 0.1, 0.3) * (1 - ease(t, self.lower, 0.8))
        top = lerp(1075, 800, hide)
        mood = "shock" if t < S["shut"] - 0.35 else "squeeze" if t < self.lower + 0.5 else "relief"
        with cam(c, 540, 900, 1.12 + 0.02 * (t - self.since), t):
            c.drawImage(pic("bedroom", bedroom), 0, 0)
            with light(0.6, 0.66, 0.85):
                head(c, 540, 1075, 1.75, "noah", 0.5 * math.sin(t * 1.9) if t < S["shut"] else 0, 0, mood, 0, 3 * math.sin(t * 0.8), t, wide=0.9)
            self.blanket(c, top, t, 46 * hide)
            with light(0.6, 0.66, 0.85):
                for k in (-1, 1):
                    x, y = 540 + k * 190, top + 8 + 5 * math.sin(t * 2.4) - 20 * hide
                    for i in range(4):
                        box(c, x - 46 + i * 23, y - 20 + 3 * abs(i - 1.5), 23, 62, SKIN, 11, 5)
        a, b = S["shut"] + 0.5, S["nothing"] - 0.1                # counting, quickly
        if a < t < b:
            n = 1 + int(99 * clamp((t - a) / (b - a - 0.5)) ** 1.5)
            f = font("cap", 210)
            s = str(n)
            c.drawString(s, MID - f.measureText(s) / 2, 440, f, skia.Paint(Color=rgb(0xF4F1E6, 0.6), AntiAlias=True))

    def bed_end(self, c, t):
        """What Noah sees: his own feet, the end of the bed, and the dark behind it."""
        def room(q):
            with light(0.17, 0.2, 0.33):
                down(q, -200, -200, 1500, 1700, 0x5A6690, 0x475078)
                box(q, 90, 300, 330, 900, 0x7A8098, 4, 9)         # the bedroom door, open a crack
                q.drawRect(rect(-200, 1200, 1500, 900), fill(0x5B4334))
            q.drawRect(rect(396, 306, 22, 890), skia.Paint(Color=rgb(0x9FB8E8, 0.32)))
            with light(0.15, 0.17, 0.28):
                box(q, 720, 420, 300, 800, 0x7A5236, 6, 9)
                q.drawLine(870, 426, 870, 1210, pen(INK, 6))
        def board(q):
            with light(0.36, 0.34, 0.46):
                box(q, 130, 1010, 820, 420, 0x7A5236, 26, 10)
                box(q, 90, 930, 74, 520, 0x68442C, 20, 10)
                box(q, 916, 930, 74, 520, 0x68442C, 20, 10)
                for i in range(4):
                    box(q, 200 + i * 178, 1070, 144, 300, 0x68442C, 12, 6)
        u = clamp((t - self.rise) / 2.0)
        up = u * u * (3 - 2 * u)
        go = ease(t, self.rise + 2.1, 0.4)
        sway = go * 19 * math.sin((t - self.rise) * 4.0)
        with cam(c, 540, 860, 1.05 + 0.055 * (t - self.since), t):
            c.drawImage(pic("bedend", room), 0, 0)
            if up > 0:
                with light(0.56, 0.64, 0.84):
                    hx, hy = 560 + sway * 3, lerp(1260, 700, up)
                    q = curve([(610, 1300), (610 - sway, lerp(1290, 1000, up)), (hx, hy)])
                    c.drawPath(q, pen(INK, 48))
                    c.drawPath(q, pen(ASH, 34))
                    long_hand(c, hx, hy, 1.4, sway - 4, t, 0.5 * (1 - ease(u, 0.6, 0.4)))
            c.drawImage(pic("board", board), 0, 0)
            with light(0.3, 0.36, 0.56):
                p = skia.Path()
                p.moveTo(-100, 2200)
                p.lineTo(-100, 1560)
                p.cubicTo(100, 1420, 260, 1390, 350, 1290)
                p.cubicTo(390, 1230, 460, 1230, 500, 1320)
                p.cubicTo(530, 1350, 560, 1350, 590, 1320)
                p.cubicTo(630, 1230, 700, 1230, 740, 1290)
                p.cubicTo(830, 1390, 980, 1420, 1180, 1560)
                p.lineTo(1180, 2200)
                p.close()
                shape(c, p, 0x5C79B8, 10)
                c.save()
                c.clipPath(p, True)
                for i in range(8):
                    for j in range(3):
                        c.drawCircle(60 + i * 140 + 70 * (j % 2), 1470 + j * 150, 28, fill(0x89A3DA))
                c.restore()

    def eyes(self, c, t):
        with cam(c, 540, 860, 1.0 + 0.16 * (t - self.since), t, 3):
            c.drawImage(pic("bedroom", bedroom), 0, 0)
            c.drawPaint(skia.Paint(Color=rgb(0x02030A, 0.5)))
            with light(0.6, 0.66, 0.85):
                head(c, 540, 1230, 4.4, "noah", 0, -0.5, "shock", 0, 0, t, pale=0.5, wide=lerp(1.2, 0.5, ease(t, self.since, 0.5)))
            self.blanket(c, 1130, t)

    # -------------------------------------------------------------- the deal
    def leaning(self, c, t):
        """Nearly nothing: his outline, coming down over Noah."""
        S = self.S
        u = ease(t, S["leaned"] - 0.1, 3.0)
        near = ease(t, S["make"] - 0.8, 1.0)
        with cam(c, 540, 860, 1.0 + 0.10 * u + 0.12 * near, t, 1.5 * near):
            glow(c, 640, 560, 900, 0x20305C, 0.55, 1.1)
            hx, hy = lerp(800, 640, u), lerp(430, 1010, u)
            p = skia.Path()                                       # his back, bent right over from the top of the picture
            p.moveTo(1400, 2300)
            p.cubicTo(1400, 1000, 1330, 600, hx + 330, hy - 560)
            p.cubicTo(hx + 200, hy - 640, hx + 60, hy - 560, hx + 60, hy - 420)
            p.lineTo(hx + 90, hy - 160)
            p.cubicTo(hx + 210, hy - 60, 930, 1250, 940, 2300)
            p.close()
            edge = 0x7D97CC
            c.drawPath(p, V.fill(0x020308))
            c.drawPath(p, V.pen(edge, 5, 0.55))
            man_head(c, hx, hy, 4.1, 26 - 6 * u, -0.7, 0, 0, 0x05070D, edge)
            with light(0.34, 0.4, 0.6):
                head(c, 300, 1330, 1.7, "noah", 0.9, -0.9, "shock" if t < S["make"] + 0.5 else "squeeze", 0, -8, t, pale=0.4, wide=0.7)
            self.blanket(c, 1300, t)
            for i in range(4):                                    # his fingers close over the edge of the blanket
                k = ease(t, S["whisp"] + 0.12 * i, 0.4)
                if k > 0:
                    with light(0.42, 0.5, 0.72):
                        x = 700 + i * 54
                        c.drawPath(curve([(x + 30, 1240), (x + 6, 1262), (x, 1262 + 130 * k)]), pen(INK, 34))
                        c.drawPath(curve([(x + 30, 1240), (x + 6, 1262), (x, 1262 + 130 * k)]), pen(ASH, 22))

    # -------------------------------------------------------------- your side of the screen
    def last(self, c, t):
        if t < self.E["time"] + 0.35:
            return
        k = ease(t, self.E["time"] + 0.35, 0.2)
        c.saveLayerAlpha(None, int(255 * k))
        glow(c, 540, 800, 620, 0xFF2A1E, 0.16)
        flip = self.flips[4]
        digits(c, 540, 800, 250 * (1 + 0.02 * (t - flip)), "3:00" if t >= flip else "2:59", 0.95)
        c.restore()
        for i, (at, (x, y)) in enumerate(zip(self.end, ((330, 1130), (560, 1060), (770, 1150)))):    # fingertips on the inside of the glass
            if t > at:
                a = 0.75 * math.exp(-(t - at) * 0.6)
                glow(c, x, y, 105, 0xC9D8F0, a, 1.25)
                for r in (16, 28, 40, 52):
                    c.drawArc(rect(x - r, y - r * 1.25, 2 * r, 2.5 * r), 200, 290, False, skia.Paint(Color=rgb(0x0A0E18, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5))
        if t > self.end[2] + 0.75:
            c.clear(rgb(0))

    # -------------------------------------------------------------- sound
    def sound(self, out):
        from scipy.signal import butter, resample_poly, sosfilt
        n = int(self.dur * SR)
        vo, fx, music = (np.zeros(n + 8 * SR, np.float32) for _ in range(3))
        S, E = self.S, self.E
        rng = np.random.default_rng(4)

        def add(buf, t, s, g):
            i = max(0, int(t * SR))
            s = s[:len(buf) - i]
            buf[i:i + len(s)] += (s * g).astype(np.float32)

        def sfx(name, slower=1.0):
            """A sound from assets/sfx, loudest point 1. slower than 1 is also lower."""
            with wave.open(os.path.join(ROOT, "assets", "sfx", name + ".wav")) as w:
                x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768
                x, sr = x.reshape(-1, w.getnchannels()).mean(1), w.getframerate()
            x = resample_poly(x, int(SR * slower / 100), sr // 100)
            return x / np.abs(x).max()

        def band(x, lo, hi):
            return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)

        def swell(d, power=2.5):
            return np.linspace(0, 1, int(d * SR)) ** power

        def saws(notes, d, bend=0.0):
            u = np.arange(int(d * SR)) / SR
            x = np.zeros(len(u))
            for f in notes:
                for det in (-0.006, 0, 0.007):
                    ph = f * (1 + det) * (u + bend * u * u / (2 * d)) + 0.02 * np.sin(2 * PI * 5.3 * u + f)
                    x += sum(np.sin(2 * PI * k * ph + k * f) / k for k in range(1, 9))
            return x / np.abs(x).max()

        def scare(t, g=0.5, d=2.6):
            """The jolt: a low hit, and a handful of violins that don't agree."""
            u = np.arange(int(d * SR)) / SR
            boom = np.sin(2 * PI * (38 * u + 2.2 * (1 - np.exp(-u * 18)))) * np.exp(-u * 2.6)
            shriek = saws([466, 494, 523, 740, 784], d, 0.05) * np.minimum(1, u / 0.012) * np.exp(-u * 1.9)
            add(fx, t, boom, 1.0 * g)
            add(fx, t, shriek, 0.62 * g)

        def riser(t0, t1, g):
            d = t1 - t0
            x = saws([233, 247, 370], d, 0.7) * swell(d, 3) + 0.6 * band(rng.normal(0, 1, int(d * SR)), 400, 3000) * swell(d, 4)
            x[-240:] *= np.linspace(1, 0, 240)
            add(fx, t0, x, g)

        def thump(t, g):                                          # a heartbeat
            u = np.arange(int(0.35 * SR)) / SR
            b = np.sin(2 * PI * (46 * u + 0.9 * (1 - np.exp(-u * 40)))) * np.exp(-u * 13)
            add(fx, t, b, g)
            add(fx, t + 0.26, b, g * 0.7)

        soft = butter(1, 5200, "low", fs=SR, output="sos")        # close and quiet: no sharp top
        for sid, s in self.clips.items():
            s = s / np.sqrt(np.mean(s ** 2)) * (0.115 if sid != "make" else 0.105)
            add(vo, S[sid], s if sid == "make" else sosfilt(soft, s), 1)
        w = self.clips["make"] / np.sqrt(np.mean(self.clips["make"] ** 2))
        for d, g in ((0.055, 0.02), (0.31, 0.014), (0.52, 0.009)):       # the whisper comes from all round
            add(vo, S["make"] + d, w, g)

        # the air of each place
        night, room, day = sfx("amb_night"), sfx("amb_house"), sfx("amb_suburb")
        for a, b, x, g in ((0, S["nobody"] - 0.35, night, 0.1), (S["nobody"] - 0.35, self.flips[0] - 0.8, day, 0.14), (self.flips[0] - 0.8, self.dark, night, 0.12),
                           (S["told"] - 0.35, self.flips[1] - 0.8, day, 0.12), (self.flips[1] - 0.8, E["over"] + 1.6, night, 0.11),
                           (E["over"] + 1.6, self.lower + 1.9, room, 0.13), (S["why"] - 0.35, self.black, night, 0.09)):
            m = int((b - a) * SR)
            x = np.tile(x, m // len(x) + 1)[:m].copy()
            f = min(SR // 4, m // 3)
            x[:f] *= np.linspace(0, 1, f)
            x[-f:] *= np.linspace(1, 0, f)
            add(fx, a, x, g)

        # the low hum under it all, that stops dead when something is about to happen
        u = np.arange(n) / SR
        hum = sum(np.sin(2 * PI * f * u + 1.5 * np.sin(2 * PI * r * u)) * g for f, r, g in ((55, 0.07, 1), (55.7, 0.05, 1), (82.6, 0.09, 0.5), (116.5, 0.11, 0.35), (164, 0.06, 0.16)))
        lvl = np.interp(u, *zip((0, 0.5), (S["nobody"] - 0.4, 0.8), (S["nobody"], 0.12), (S["first"] - 1.6, 0.12), (S["first"], 0.7), (self.stop - 0.05, 1.1), (self.stop, 0), (S["stopped"] + 1, 0.5),
                                (S["told"] - 0.3, 0.1), (S["did"], 0.4), (S["gate"] - 1.6, 0.5), (S["longer"] + 2.6, 1.25), (S["third"] - 1, 0.7), (S["over"], 0.35), (E["over"] + 1.5, 0.0), (self.taps[2], 0),
                                (self.flap + 1.5, 1.0), (S["fourth"] - 1, 0.6), (S["nothing"] - 0.3, 1.1), (S["nothing"] - 0.2, 0), (self.rise, 0), (self.rise + 2, 1.1), (S["leaned"], 0.9), (S["make"] - 0.4, 1.2),
                                (S["make"] - 0.3, 0), (E["make"], 0), (S["why"], 0.5), (self.turn, 1.0), (self.black - 0.02, 1.4), (self.black, 0), (self.dur, 0)))
        music[:n] += (hum * lvl * 0.06).astype(np.float32)

        def bell(t, semi, g, d=1.8):                              # an old music box, a little out of tune
            v = np.arange(int(d * SR)) / SR
            f = 880 * 2 ** (semi / 12) * (1 + rng.uniform(-0.004, 0.004))
            add(music, t, (np.sin(2 * PI * f * v) + 0.35 * np.sin(2 * PI * f * 3.01 * v) * np.exp(-v * 6) + 0.2 * np.sin(2 * PI * f * 5.4 * v) * np.exp(-v * 14)) * np.exp(-v * 3) * np.minimum(1, v / 0.002), g)
        tune = [0, 3, 7, 3, 8, 7, 3, None, -2, 2, 5, 2, 7, 5, 2, None, -4, 0, 3, 0, 6, 3, 0, None]
        for a, b, g, beat in ((0.35, S["nobody"] - 0.6, 0.03, 0.42), (S["nobody"] - 0.2, S["first"] - 1.8, 0.04, 0.38), (S["told"] - 0.2, S["did"] - 0.4, 0.028, 0.46), (S["why"] - 0.2, self.turn - 0.1, 0.034, 0.5)):
            k, t = 0, a
            while t < b:
                if tune[k % len(tune)] is not None:
                    bell(t, tune[k % len(tune)], g)
                k, t = k + 1, t + beat

        tick = band(rng.normal(0, 1, 700) * np.exp(-np.arange(700) / 70), 1500, 6000)
        for i, f in enumerate(self.flips):                        # 2:59 ... tick, tick ... 3:00
            for k in range(2 if i < 4 else 3):
                add(fx, f - 0.36 * (k + 1), tick, 0.10)
            v = np.arange(int(1.4 * SR)) / SR
            add(fx, f, sfx("ui_toggle_1", 0.7), 0.3)
            add(fx, f, np.sin(2 * PI * 49 * v) * np.exp(-v * 3.2), 0.5)

        v = np.arange(int(1.7 * SR)) / SR                         # the van
        engine = band(np.sign(np.sin(2 * PI * (34 + 16 * np.exp(-v * 1.4)) * v)) + rng.normal(0, 0.5, len(v)), 40, 600)
        add(fx, S["nobody"] - 0.35, engine / np.abs(engine).max() * np.minimum(1, v / 0.2) * np.minimum(1, (1.7 - v) / 0.5), 0.15)
        add(fx, S["nailed"] + 1.45, sfx("cloth_1", 0.7), 0.3)     # the curtain opens, and snaps shut
        riser(S["nailed"] + 1.5, E["nailed"] + 0.9, 0.06)
        add(fx, E["nailed"] + 0.88, sfx("cloth_3"), 0.5)
        add(fx, E["nailed"] + 0.95, sfx("wood_knock_1", 0.8), 0.5)

        riser(E["so"] + 0.1, self.stop, 0.07)                     # he stops
        buzz = band(np.sign(np.sin(2 * PI * 100 * np.arange(int(0.75 * SR)) / SR)), 200, 4000)
        add(fx, self.dark - 0.75, buzz * (np.sin(-0.75 * 34 + 34 * np.arange(len(buzz)) / SR) > 0.1), 0.05)
        add(fx, self.dark, sfx("metal_heavy_0", 0.6), 0.5)
        scare(self.dark, 0.3)

        add(fx, self.shutdoor - 0.02, sfx("door_close_1", 0.85), 0.75)
        for i, a in enumerate(self.locks):
            add(fx, a, sfx("metal_%d" % (i % 5), 0.9), 0.42)
            add(fx, a + 0.03, sfx("wood_knock_%d" % (i % 5), 1.3), 0.22)

        riser(S["longer"] + 0.3, S["longer"] + 2.6, 0.12)         # the arm
        for i in range(9):
            add(fx, S["longer"] + 0.35 + 0.24 * i, sfx("wood_knock_%d" % (i % 5), 2.1), 0.10 + 0.012 * i)
        sigh = band(rng.normal(0, 1, int(1.3 * SR)), 500, 2200) * np.sin(PI * np.linspace(0, 1, int(1.3 * SR)) ** 0.7) ** 2
        add(fx, E["over"] + 0.15, sigh, 0.10)
        for i, a in enumerate(self.taps):
            add(fx, a, sfx("wood_knock_2", 0.8), 0.75)
        add(fx, self.flap - 0.15, sfx("metal_3", 0.55), 0.35)     # the letterbox squeaks open
        squeak = saws([610, 655], 0.6, 0.35) * np.sin(PI * np.linspace(0, 1, int(0.6 * SR)))
        add(fx, self.flap - 0.15, squeak, 0.035)
        scare(self.flap + 0.2, 0.5)

        t, gap = S["fourth"] - 0.1, 0.95                          # heartbeats, quicker and quicker, then nothing
        while t < S["nothing"] - 0.3:
            thump(t, 0.42)
            gap = max(0.55, gap * 0.94)
            t += gap
        add(fx, S["shut"] - 0.1, sfx("cloth_2", 0.8), 0.45)
        add(fx, self.lower, sfx("cloth_0", 0.6), 0.4)
        for i in range(4):
            add(fx, self.rise + 0.35 + 0.13 * i, sfx("wood_knock_%d" % i, 1.8), 0.13)
        riser(self.rise, self.rise + 2.2, 0.14)
        scare(self.rise + 2.2, 0.62, 3.0)
        t = self.rise + 3.7
        while t < S["make"] - 0.8:
            thump(t, 0.38)
            t += 0.62
        breath = band(rng.normal(0, 1, int(1.5 * SR)), 300, 1500) * np.sin(PI * np.linspace(0, 1, int(1.5 * SR))) ** 2
        add(fx, S["leaned"] + 0.4, breath, 0.10)
        add(fx, S["whisp"] + 0.6, breath, 0.12)

        riser(E["remember"], self.turn + 0.72, 0.10)              # he looks at you
        for i in range(5):
            add(fx, self.turn + 0.12 * i, sfx("wood_knock_%d" % i, 2.4), 0.2)
        scare(self.turn + 0.75, 0.6, 2.4)
        riser(S["please"] + 0.3, self.black, 0.10)
        fx[int(self.black * SR):] *= 0                            # and then nothing at all
        f = self.flips[4]
        for k in range(3):
            add(fx, f - 0.36 * (k + 1), tick, 0.12)
        v = np.arange(int(1.4 * SR)) / SR
        add(fx, f, np.sin(2 * PI * 49 * v) * np.exp(-v * 3.2), 0.6)
        add(fx, f, sfx("ui_toggle_1", 0.7), 0.35)
        for a in self.end:                                        # knuckles on glass
            g = sum(np.sin(2 * PI * q * v) * np.exp(-v * d) * k for q, d, k in ((1650, 45, 0.5), (2870, 60, 0.35), (420, 30, 0.8)))
            add(fx, a, g, 0.55)
            add(fx, a, sfx("wood_knock_2", 1.1), 0.35)

        env = np.convolve((np.abs(vo) > 0.02).astype(np.float32)[::100], np.ones(60) / 60, "same")
        duck = 1 - 0.35 * np.clip(np.repeat(env, 100)[:len(vo)] * 2, 0, 1)
        mixd = np.tanh((vo * 1.25 + (fx * 0.8 + music * 0.8) * duck) * 1.1)[:n]
        mixd[-SR // 5:] *= np.linspace(1, 0, SR // 5)
        with wave.open(out, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((mixd * 0.89 * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    Newton.shown.__globals__["NUMBERS"] = NUMBERS
    V.SCRIPT, V.Film = SCRIPT, Film
    V.main()
