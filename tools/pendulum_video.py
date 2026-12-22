"""The matrix maths behind a single, double and triple pendulum: a 1080x1920, 60 fps Short with voice and sounds.

    python tools/pendulum_video.py out.mp4                 the whole video
    python tools/pendulum_video.py --stills 3,12.5 dir     a few frames as pictures, to check them

Needs: pip install skia-python kokoro-onnx soundfile, and the free Kokoro voice (setup_check.py --kokoro).

The motion is a real simulation, not hand animation. Every ball is 1 kg and every arm is 1 m, so for n arms
    M(i,j) = (n - max(i,j)) cos(th_i - th_j)                                      (i, j from 0)
    f(i)   = -sum_j (n - max(i,j)) sin(th_i - th_j) w_j^2  -  (n - i) g sin(th_i)
and M x (angular acceleration) = f. All the live numbers on screen come from these.
"""
import argparse
import hashlib
import math
import os
import subprocess
import tempfile
import wave
from multiprocessing import Pool

import numpy as np
import skia

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, SR, G = 1080, 1920, 60, 24000, 9.81
PI = math.pi

# ------------------------------------------------------------------ script: (id, sentence, pause after it)
P = 0.42
SCRIPT = [
    ("one", "One pendulum is easy.", 0.35),
    ("two", "Two is chaos.", 0.5),
    ("three", "Three looks impossible.", 0.6),
    ("grid", "But one small grid of numbers runs all of them.", 0.9),
    ("start", "Start with one arm.", P),
    ("theta", "Its angle is called theta.", P),
    ("gravity", "Gravity pulls it back to the middle, and the pull depends on the sine of theta.", 0.8),
    ("write", "Write that as a matrix, and it's one by one.", P),
    ("just", "Just one number.", 0.8),
    ("hang", "Now hang a second arm off the first.", P),
    ("angles2", "Two angles, so the matrix grows to two by two.", 0.6),
    ("diag", "The diagonal is the weight each arm carries.", P),
    ("top", "The top arm holds up both balls, so it gets a two.", P),
    ("bottom", "The bottom arm gets a one.", 0.6),
    ("corners", "The corners are how much each arm drags the other.", P),
    ("cosine", "That's the cosine of the angle between them.", 0.6),
    ("line", "In a straight line, it's one.", 0.7),
    ("right", "At a right angle, it's zero.", 0.9),
    ("undo", "Now undo the matrix with its inverse, and multiply by the forces.", 0.6),
    ("out", "Out comes how fast each arm speeds up.", 0.8),
    ("repeat", "Repeat that a thousand times a second, and it swings.", 3.2),
    ("ready", "Ready for three?", 0.6),
    ("angles3", "Three angles, so three by three.", 0.6),
    ("look", "Look at the diagonal.", P),
    ("count", "Three, two, one.", 0.6),
    ("pairs", "And every pair of arms gets its own cosine.", 0.9),
    ("nine", "Nine numbers, changing every instant, make this.", 4.2),
    ("crazy", "Now here's the crazy part.", 0.6),
    ("fifty", "These are fifty triple pendulums, starting almost exactly the same.", P),
    ("same", "Same matrix, same maths.", P),
    ("move", "They move as one.", P),
    ("until", "Until they don't.", 1.6),
    ("chaos", "That's chaos.", 0.6),
    ("perfect", "The maths is perfect, but the tiniest change at the start changes everything.", 0.8),
    ("fourth", "So, should I add a fourth arm?", 1.8),
]


def speak(cache):
    """Each sentence on its own in sam's 'lively man' voice, silence trimmed. Returns {id: samples}, {id: [(word, t0, t1)]}."""
    import soundfile as sf
    tts, clips, words = None, {}, {}
    os.makedirs(cache, exist_ok=True)
    for sid, text, _ in SCRIPT:
        path = os.path.join(cache, "%s-%08x.npz" % (sid, sum(ord(c) * 31 ** (i % 6) for i, c in enumerate(text)) & 0xffffffff))
        if not os.path.exists(path):
            if tts is None:
                from kokoro_onnx import Kokoro
                d = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")
                tts = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
            s, _sr = tts.create(text, voice="am_fenrir", speed=0.86, lang="en-us")
            s = np.asarray(s, np.float32)
            on = np.where(np.abs(s) > 0.01 * np.abs(s).max())[0]
            s = s[on[0]:on[-1] + 1]
            ph = [len(tts.tokenizer.phonemize(w.strip(",.?"), "en-us").replace("ˈ", "").replace("ˌ", "")) for w in text.split()]
            np.savez(path, s=s, ph=ph)
        z = np.load(path)
        clips[sid], words[sid] = z["s"], word_times(text.split(), z["ph"], z["s"])
    return clips, words


def word_times(words, ph, s):
    """Word times: share the sentence out by how many sounds each word has, pinned to the real gaps at the commas."""
    hop = SR // 100
    env = np.sqrt(np.convolve(s ** 2, np.ones(hop) / hop, "same")[::hop])
    quiet = env < 0.06 * env.max()
    gaps, i = [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        if j - i >= 8:
            gaps.append((i / 100, j / 100))
        i = max(j, i + 1)
    dur = len(s) / SR
    ph = np.asarray(ph, float) + 1
    cum = np.cumsum(ph) / ph.sum() * dur
    parts, k0, t0 = [], 0, 0.0
    for k, w in enumerate(words):
        if w.endswith(",") and gaps:
            g = min(gaps, key=lambda g: abs(g[0] - cum[k]))
            if abs(g[0] - cum[k]) < 0.6 and g[0] > t0:
                parts.append((k0, k + 1, t0, g[0]))
                k0, t0 = k + 1, g[1]
    parts.append((k0, len(words), t0, dur))
    out = []
    for a, b, u, v in parts:
        e = u + np.concatenate([[0], np.cumsum(ph[a:b]) / ph[a:b].sum()]) * (v - u)
        out += [(words[k], e[k - a], e[k - a + 1]) for k in range(a, b)]
    return out


# ------------------------------------------------------------------ physics
def matrix(th):
    n = th.shape[-1]
    i = np.arange(n)
    return (n - np.maximum(i[:, None], i)) * np.cos(th[..., :, None] - th[..., None, :])


def forces(th, w):
    n = th.shape[-1]
    i = np.arange(n)
    c = (n - np.maximum(i[:, None], i)) * np.sin(th[..., :, None] - th[..., None, :])
    return -(c * w[..., None, :] ** 2).sum(-1) - (n - i) * G * np.sin(th)


def acc(th, w):
    return np.linalg.solve(matrix(th), forces(th, w)[..., None])[..., 0]


class Sim:
    """1000 steps a second (Runge-Kutta 4). at(t) -> angles, speeds."""

    def __init__(self, th, secs, cache):
        th = np.array(th, float)
        path = os.path.join(cache, "sim-%s.npz" % hashlib.md5(th.tobytes() + b"%d" % int(secs * 1000)).hexdigest())
        if os.path.exists(path):
            z = np.load(path)
            self.th, self.w = z["th"], z["w"]
            return
        w, h = np.zeros_like(th), 1e-3
        self.th, self.w = [th], [w]
        for _ in range(int(secs * 1000)):
            a1 = acc(th, w)
            t2, w2 = th + h / 2 * w, w + h / 2 * a1
            a2 = acc(t2, w2)
            t3, w3 = th + h / 2 * w2, w + h / 2 * a2
            a3 = acc(t3, w3)
            t4, w4 = th + h * w3, w + h * a3
            th, w = th + h / 6 * (w + 2 * w2 + 2 * w3 + w4), w + h / 6 * (a1 + 2 * a2 + 2 * a3 + acc(t4, w4))
            self.th.append(th)
            self.w.append(w)
        self.th, self.w = np.array(self.th), np.array(self.w)
        np.savez(path, th=self.th, w=self.w)

    def at(self, t):
        k = int(np.clip(t * 1000, 0, len(self.th) - 1))
        return self.th[k], self.w[k]


# ------------------------------------------------------------------ drawing
def rgb(h, a=1.0):
    return skia.Color((h >> 16) & 255, (h >> 8) & 255, h & 255, int(255 * max(0, min(1, a))))


def mix(a, b, k):
    return sum(int(round(((a >> s) & 255) * (1 - k) + ((b >> s) & 255) * k)) << s for s in (16, 8, 0))


NIGHT, RULE, CREAM, INK = 0x10214A, 0x1D3568, 0xFFF6DF, 0x0A1530
ARM = [0xFFC53D, 0xFF7466, 0x4FE3B5, 0xC9B8FF]
F = os.path.join(ROOT, "assets", "fonts")
_faces = {}


def font(name, size):
    if name not in _faces:
        path = {"cap": "Montserrat-900.ttf", "txt": "Montserrat-800.ttf", "rm": "katex/KaTeX_Main-Regular.ttf",
                "it": "katex/KaTeX_Math-Italic.ttf"}[name]
        _faces[name] = skia.FontMgr().makeFromFile(os.path.join(F, path))
    f = skia.Font(_faces[name], size)
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    return f


def fill(col, a=1.0):
    return skia.Paint(Color=rgb(col, a), AntiAlias=True)


def pen(col, w, a=1.0, dash=None):
    p = skia.Paint(Color=rgb(col, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                   StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    if dash:
        p.setPathEffect(skia.DashPathEffect.Make(dash, 0))
    return p


def ease(t, a, d=0.5):
    x = max(0.0, min(1.0, (t - a) / d))
    return x * x * (3 - 2 * x)


def pop(t, a, d=0.38):
    x = (t - a) / d
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2


def lerp(a, b, k):
    return a + (b - a) * k


def text(c, s, x, y, size, col=CREAM, a=1.0, face="txt", align=0.5):
    f = font(face, size)
    c.drawString(s, x - f.measureText(s) * align, y + size * 0.36, f, fill(col, a))


def glyphs(expr, size, col):
    """Lay out a little maths: letters are italic, {cos} is upright, _1 is a subscript, ^1 a superscript, : means two dots
    over the next letter. th_1, th_2, th_3 take the colour of their arm. Returns [(glyph, face, size, x, dy, colour, dots)], width."""
    out, x, i, dots = [], 0.0, 0, False
    while i < len(expr):
        ch = expr[i]
        if ch == ":":
            dots, i = True, i + 1
            continue
        if ch == "{":
            j = expr.index("}", i)
            s, face, i = expr[i + 1:j], "rm", j + 1
        else:
            s, face, i = ch, "it" if ch.isalpha() else "rm", i + 1
        sub = expr[i + 1] if i < len(expr) and expr[i] == "_" else None
        cc = ARM[int(sub) - 1] if sub and s in "θf" else col
        spaced = s in "=·" or (s == "−" and len(out) > 0)       # a minus sign in front of a number sits close to it
        if spaced or s in ("cos", "sin") and out:
            x += size * (0.16 if spaced else 0.08)
        out.append((s, face, size, x, 0, cc, dots))
        x += font(face, size).measureText(s)
        if spaced:
            x += size * 0.16
        if s == "cos" or s == "sin":
            x += size * 0.06
        if sub:
            out.append((sub, "rm", size * 0.62, x, size * 0.17, cc, False))
            x += font("rm", size * 0.62).measureText(sub) + size * 0.04
            i += 2
        dots = False
    return out, x


def maths(c, expr, x, y, size, col=CREAM, a=1.0, scale=1.0, align=0.5):
    if a <= 0.01 or scale <= 0.01:
        return
    gs, w = glyphs(expr, size, col)
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    for s, face, sz, gx, dy, cc, dots in gs:
        gx -= w * align
        c.drawString(s, gx, size * 0.27 + dy, font(face, sz), fill(cc, a))
        if dots:
            gw = font(face, sz).measureText(s)
            for k in (-1, 1):
                c.drawCircle(gx + gw * 0.56 + k * size * 0.12, -size * 0.56, size * 0.052, fill(cc, a))
    c.restore()


def cell(expr, col=CREAM, a=1.0, s=1.0, hl=0.0, hcol=None):
    return dict(expr=expr, col=col, a=a, s=s, hl=hl, hcol=hcol or col)


def grid(c, cx, cy, rows, cw, ch, size, a=1.0, sx=1.0):
    """A bracketed matrix centred on cx, cy. sx < 1 squashes it sideways (used to flip it into its inverse)."""
    if a <= 0.01:
        return
    n, m = len(rows), len(rows[0])
    w, h = cw * m, ch * n
    c.save()
    c.translate(cx, cy)
    c.scale(max(sx, 0.001), 1)
    for i, r in enumerate(rows):
        for j, q in enumerate(r):
            if not q:
                continue
            x, y = (j - (m - 1) / 2) * cw, (i - (n - 1) / 2) * ch
            if q["hl"] > 0.01:
                box = skia.Rect.MakeXYWH(x - cw / 2 + 5, y - ch / 2 + 5, cw - 10, ch - 10)
                c.drawRoundRect(box, 18, 18, fill(q["hcol"], 0.24 * q["hl"] * a))
            maths(c, q["expr"], x, y, size, q["col"], q["a"] * a, q["s"])
    for k in (-1, 1):
        x = k * (w / 2 + 12)
        p = skia.Path()
        p.moveTo(x - k * 18, -h / 2 - 6)
        p.lineTo(x, -h / 2 - 6)
        p.lineTo(x, h / 2 + 6)
        p.lineTo(x - k * 18, h / 2 + 6)
        c.drawPath(p, pen(CREAM, 6, a))
    c.restore()


def joints(th, px, py, L, grow=None):
    pts = [(px, py)]
    for i, a in enumerate(th):
        g = 1 if grow is None else grow[i]
        pts.append((pts[-1][0] + L * g * math.sin(a), pts[-1][1] + L * g * math.cos(a)))
    return pts


def pendulum(c, th, px, py, L, grow=None, r=30, a=1.0, glow=None, ghost=None):
    pts = joints(th, px, py, L, grow)
    c.drawLine(px - 46, py, px + 46, py, pen(CREAM, 9, a))
    for i in range(len(th)):
        if grow and grow[i] < 0.02:
            continue
        c.drawLine(*pts[i], *pts[i + 1], pen(ARM[i], 13, a * (0.7 if ghost == i else 1), (4, 26) if ghost == i else None))
    c.drawCircle(px, py, 12, fill(CREAM, a))
    for i in range(len(th)):
        s = 1 if grow is None else min(1, grow[i])
        if s < 0.02:
            continue
        x, y = pts[i + 1]
        k = glow[i] if glow else 0
        if k > 0.01:
            c.drawCircle(x, y, r * s * (1 + 0.75 * k), fill(ARM[i], 0.28 * k * a))
        c.drawCircle(x, y, r * s, fill(INK, a))
        if ghost == i:
            c.drawCircle(x, y, r * s, pen(ARM[i], 6, a, (4, 13)))
            text(c, "?", x, y, r * 1.3, ARM[i], a, "cap")
        else:
            c.drawCircle(x, y, r * s - 3, fill(ARM[i], a))
            c.drawCircle(x - r * s * 0.3, y - r * s * 0.32, r * s * 0.24, fill(0xFFFFFF, 0.6 * a))
    return pts


def trail(c, sim, t, px, py, L, secs=1.7, width=9, a=1.0, row=None, col=None):
    """The path of the last ball, fading out behind it."""
    k1 = int(np.clip(t * 1000, 0, len(sim.th) - 1))
    k0 = max(0, k1 - int(secs * 1000))
    if k1 - k0 < 20:
        return
    th = sim.th[k0:k1 + 1:8]
    if row is not None:
        th = th[:, row]
    x, y = px + L * np.sin(th).sum(-1), py + L * np.cos(th).sum(-1)
    n, col = len(x), col or ARM[th.shape[-1] - 1]
    step = max(2, n // 26)
    for i in range(0, n - 1, step):
        p = skia.Path()
        p.moveTo(x[i], y[i])
        for j in range(i + 1, min(n, i + step + 1)):
            p.lineTo(x[j], y[j])
        k = (i + step) / n
        q = pen(col, max(1.5, width * k), a * k ** 1.6 * 0.85)
        q.setStrokeCap(skia.Paint.kButt_Cap)
        c.drawPath(p, q)


def arc(c, x, y, r, a0, a1, col, w, a=1.0):
    """Arc between two pendulum angles (0 = straight down, growing to the right)."""
    d0, d1 = 90 - math.degrees(a0), 90 - math.degrees(a1)
    c.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), d0, d1 - d0, False, pen(col, w, a))


def arrow(c, x0, y0, x1, y1, col, w, a=1.0):
    d = math.hypot(x1 - x0, y1 - y0)
    if d < 12:
        return
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    hd = min(30, d * 0.6)
    c.drawLine(x0, y0, x1 - ux * hd * 0.8, y1 - uy * hd * 0.8, pen(col, w, a))
    p = skia.Path()
    p.moveTo(x1, y1)
    p.lineTo(x1 - ux * hd - uy * hd * 0.6, y1 - uy * hd + ux * hd * 0.6)
    p.lineTo(x1 - ux * hd + uy * hd * 0.6, y1 - uy * hd - ux * hd * 0.6)
    p.close()
    c.drawPath(p, fill(col, a))


def num(v, d=2):
    v = round(float(v), d) + 0.0
    return ("%.*f" % (d, v)).replace("-", "−") if v else "%.*f" % (d, 0)


# ------------------------------------------------------------------ the video
FAN = 50
MID, EQY, CAPY = 540, 1200, 1470
POSE2 = [(0.55, -0.25), (0.3, 1.15), (0.62, 0.62), (0.3, 0.3 + PI / 2), (1.2, 2.2)]
POSE3 = [(0.75, 0.1, -0.55), (2.1, 2.3, 1.9)]


class Film:
    def __init__(self, cache):
        self.clips, wd = speak(cache)
        self.S, self.E, self.words, t = {}, {}, [], 0.12
        for sid, _txt, gap in SCRIPT:
            d = len(self.clips[sid]) / SR
            self.S[sid], self.E[sid] = t, t + d
            self.words.append([(w, t + a, t + b) for w, a, b in wd[sid]])
            t += d + gap
        self.W = {sid: [w[1] for w in ws] for (sid, _, _), ws in zip(SCRIPT, self.words)}
        self.dur = t
        self.chunks = self.chunk()
        S = self.S
        self.rel1, self.rel2, self.rel3 = self.W["gravity"][1], S["repeat"], S["nine"]
        self.rel4 = S["fifty"] + 0.9                              # so they fall apart on "until they don't"
        jobs = [([1.15], 3), ([2.3, 2.7], 5), ([2.2, 2.5, 1.9], 9), ([0.9], S["hang"] - self.rel1 + 1),
                (POSE2[-1], S["ready"] - self.rel2 + 1), (POSE3[-1], S["crazy"] - self.rel3 + 1),
                (2.0 + np.linspace(0, 1, FAN)[:, None] * np.radians([0.001] * 3), S["fourth"] - self.rel4 + 1),
                ([1.9, 1.7, 2.2, 2.6], t - S["fourth"] + 1)]
        self.s1, self.s2, self.s3, self.one, self.two, self.three, self.fan, self.four = [Sim(*j, cache) for j in jobs]
        th = self.fan.th
        x, y = np.sin(th).sum(-1), np.cos(th).sum(-1)
        self.gap = np.max([np.hypot(x - np.roll(x, k, 1), y - np.roll(y, k, 1)).max(1) for k in range(1, FAN // 2 + 1)], 0)
        self.bg = self.background()

    def chunk(self):
        """Caption pieces: up to about 17 letters, never across a comma or sentence."""
        out = []
        for ws in self.words:
            cur = []
            for w in ws:
                if cur and len(" ".join(q[0] for q in cur + [w])) > 17:
                    out.append(cur)
                    cur = []
                cur.append(w)
                if w[0][-1] in ",.?":
                    out.append(cur)
                    cur = []
        return out

    def background(self):
        s = skia.Surface(W, H)
        c = s.getCanvas()
        c.clear(rgb(NIGHT))
        for k in range(0, H, 60):
            c.drawLine(0, k, W, k, pen(RULE, 4 if k % 300 == 0 else 2, 0.75))
            if k < W + 60:
                c.drawLine(k, 0, k, H, pen(RULE, 4 if k % 300 == 240 else 2, 0.75))
        return s.makeImageSnapshot()

    # -------------------------------------------------------------- frame
    def draw(self, c, t):
        S = self.S
        c.drawImage(self.bg, 0, 0)
        if t < S["start"] - 0.25:
            self.hook(c, t)
        elif t < S["hang"]:
            self.single(c, t)
        elif t < S["ready"]:
            self.double(c, t)
        elif t < S["crazy"]:
            self.triple(c, t)
        elif t < S["fourth"] - 0.3:
            self.many(c, t)
        else:
            self.end(c, t)
        self.tracker(c, t)
        self.caption(c, t)

    def tracker(self, c, t):
        S = self.S
        a = ease(t, S["start"] - 0.2, 0.4) * (1 - ease(t, self.rel3, 0.5))
        if a < 0.01:
            return
        on = 0 if t < S["hang"] else 1 if t < S["ready"] else 2
        for i in range(3):
            x = MID + (i - 1) * 210
            box = skia.Rect.MakeXYWH(x - 92, 128, 184, 64)
            c.drawRoundRect(box, 32, 32, fill(ARM[i] if i == on else INK, a * (1 if i == on else 0.75)))
            text(c, "%d ARM%s" % (i + 1, "S" if i else ""), x, 160, 34, INK if i == on else CREAM, a * (1 if i == on else 0.6), "cap")

    def caption(self, c, t):
        cur = None
        for k, ch in enumerate(self.chunks):
            nxt = self.chunks[k + 1][0][1] if k + 1 < len(self.chunks) else 1e9
            if ch[0][1] - 0.04 <= t < min(nxt - 0.04, ch[-1][2] + 0.45):
                cur = ch
        if not cur:
            return
        size = 76
        f = font("cap", size)
        ws = [w[0].rstrip(",.").upper() for w in cur]
        gap = f.measureText(" ") * 1.05
        wid = [f.measureText(w) for w in ws]
        tot = sum(wid) + gap * (len(ws) - 1)
        s = min(1, 940 / tot) * (0.9 + 0.1 * pop(t, cur[0][1] - 0.04, 0.16))
        c.save()
        c.translate(MID, CAPY)
        c.scale(s, s)
        x = -tot / 2
        for w, wd, q in zip(ws, wid, cur):
            c.drawString(w, x, size * 0.36, f, pen(INK, 18))
            x += wd + gap
        x = -tot / 2
        for w, wd, q in zip(ws, wid, cur):
            c.drawString(w, x, size * 0.36, f, fill(ARM[0] if q[1] - 0.04 <= t < q[2] + 0.02 else CREAM))
            x += wd + gap
        c.restore()

    def live(self, c, th, cx, cy, cw, ch, size, a=1.0, born=None, t=0):
        """The matrix as numbers, each square lit up by how big its number is."""
        m, n = matrix(th), len(th)
        rows = []
        for i in range(n):
            row = []
            for j in range(n):
                col = ARM[i] if i == j else mix(ARM[i], ARM[j], 0.5)
                k = 1 if born is None else pop(t, born + 0.09 * (i + j))
                row.append(cell("%d" % m[i, j] if i == j else num(m[i, j]), CREAM, 1, k, k * (0.35 + 1.1 * abs(m[i, j]) / n), col))
            rows.append(row)
        grid(c, cx, cy, rows, cw, ch, size, a)

    # -------------------------------------------------------------- scenes
    def hook(self, c, t):
        S = self.S
        if t < S["two"] - 0.1:
            sim, t0, L, py, word = self.s1, -0.2, 560, 300, "1"
        elif t < S["three"] - 0.1:
            sim, t0, L, py, word = self.s2, S["two"] - 0.6, 205, 590, "2"
        else:
            sim, t0, L, py, word = self.s3, S["three"] - 0.6, 140, 590, "3"
        n = int(word)
        cut = {1: -1, 2: S["two"] - 0.1, 3: S["three"] - 0.1}[n]
        k = 0.88 + 0.12 * pop(t, cut, 0.3)
        a = 1 - ease(t, S["start"] - 0.5, 0.25)
        g = 1 - ease(t, S["grid"], 0.4)
        text(c, word, MID, 1190, 330 * k, ARM[n - 1], a * g, "cap")
        trail(c, sim, t - t0, MID, py, L * k, a=a)
        pendulum(c, sim.at(t - t0)[0], MID, py, L * k, a=a, r=38 if n == 1 else 30)
        if t > S["grid"]:
            self.live(c, sim.at(t - t0)[0], MID, EQY, 190, 108, 66, a, self.W["grid"][1], t)

    def single(self, c, t):
        S, Wd = self.S, self.W
        th = self.one.at(t - self.rel1)[0][0] if t > self.rel1 else 0.9
        a = ease(t, S["start"] - 0.25, 0.3)
        px, py, L = MID, 270, 560
        g = pop(t, S["start"] - 0.2, 0.55)
        k = ease(t, S["theta"], 0.4)
        c.drawLine(px, py, px, py + L * 1.08 * k, pen(CREAM, 5, 0.6 * a * k, (4, 18)))
        x, y = joints([th], px, py, L)[1]
        pull = ease(t, Wd["gravity"][0], 0.3) * (1 - ease(t, S["just"], 0.4))
        if t > S["theta"]:
            arc(c, px, py, 170, 0, th * k, ARM[0], 8)
            side = 1 if th >= 0 else -1
            mid = th / 2 if abs(th) > 0.3 else side * 0.15
            maths(c, "θ", px + 235 * math.sin(mid), py + 235 * math.cos(mid), 92, ARM[0], k * min(1, abs(th) / 0.25))
        pendulum(c, [th], px, py, L, [g], r=44, a=a)
        if pull > 0:
            f = 300 * math.sin(th) * pull
            arrow(c, x, y, x - f * math.cos(th), y + f * math.sin(th), CREAM, 13)
            d = abs(math.sin(th))
            text(c, "pull", x - f * math.cos(th) * 1.0, y + abs(f * math.sin(th)) + 44, 42, CREAM, pull * min(1, d / 0.35))
        # the formula, which then gets its brackets
        f0, br = Wd["gravity"][9], ease(t, Wd["write"][4], 0.45)
        q = ease(t, f0, 0.4)
        if q > 0:
            size = 92
            xs = [lerp(290, 420, br), lerp(405, 545, br), lerp(620, 765, br)]
            if br > 0:
                one = pop(t, Wd["write"][-3])
                hl = ease(t, S["just"], 0.25) * (0.75 + 0.25 * math.sin((t - S["just"]) * 9))
                grid(c, 235, EQY, [[cell("1", ARM[0], 1, one * (1 + 0.18 * hl), 1.6 * hl)]], 130, 140, 100, br)
                grid(c, xs[0], EQY, [[None]], 100, 140, size, br)
                grid(c, xs[2], EQY, [[None]], 290, 140, size, br)
            maths(c, ":θ", xs[0], EQY, size, ARM[0], q)
            maths(c, "=", xs[1], EQY, size, CREAM, q)
            maths(c, "−g{sin}θ", xs[2], EQY, lerp(size, 80, br), CREAM, q)
            text(c, "speed-up", xs[0], EQY + 125, 36, CREAM, 0.8 * q)
            text(c, "pull", xs[2], EQY + 125, 36, CREAM, 0.8 * q)
            text(c, "matrix", 235, EQY + 125, 36, CREAM, 0.8 * br)

    def double(self, c, t):
        S, Wd = self.S, self.W
        z = ease(t, S["hang"], 0.7)
        px, py, L = MID, lerp(270, 330, z), lerp(560, 240, z)
        th0 = np.array([self.one.at(S["hang"] - self.rel1)[0][0], -0.25])
        th = lerp(th0, np.array(POSE2[0]), z)
        for key, dt, p in (("cosine", 0.0, 1), ("line", -0.35, 2), ("right", -0.45, 3), ("undo", -0.4, 4)):
            th = lerp(th, np.array(POSE2[p]), ease(t, S[key] + dt, 0.8))
        w = np.zeros(2)
        if t > self.rel2:
            th, w = self.two.at(t - self.rel2)
            trail(c, self.two, t - self.rel2, px, py, L, 2.2)
        grow = [1, pop(t, Wd["hang"][2], 0.5)]
        run = ease(t, self.rel2, 0.3)
        pts = joints(th, px, py, L)
        # angle labels
        ka = ease(t, S["angles2"], 0.4) * (1 - ease(t, S["cosine"] - 0.2, 0.3))
        if ka > 0:
            for i in (0, 1):
                x, y = pts[i]
                c.drawLine(x, y, x, y + 170, pen(CREAM, 4, 0.5 * ka, (3, 14)))
                arc(c, x, y, 105, 0, th[i] * ka, ARM[i], 7, ka)
                maths(c, "θ_%d" % (i + 1), x + (-85 if i == 0 else 85), y + 95, 72, CREAM, ka)
        # the angle between the arms
        kb = ease(t, Wd["cosine"][5], 0.4) * (1 - ease(t, S["undo"] - 0.4, 0.3))
        if kb > 0:
            x, y = pts[1]
            c.drawLine(x, y, x + 200 * math.sin(th[0]), y + 200 * math.cos(th[0]), pen(ARM[0], 6, 0.8 * kb, (4, 16)))
            d = th[1] - th[0]
            if abs(d - PI / 2) < 0.02:
                u, v = (math.sin(th[0]), math.cos(th[0])), (math.sin(th[1]), math.cos(th[1]))
                p = skia.Path()
                p.moveTo(x + 70 * u[0], y + 70 * u[1])
                p.lineTo(x + 70 * (u[0] + v[0]), y + 70 * (u[1] + v[1]))
                p.lineTo(x + 70 * v[0], y + 70 * v[1])
                c.drawPath(p, pen(CREAM, 8, kb))
            elif abs(d) > 0.02:
                arc(c, x, y, 95, th[0], th[1], CREAM, 8, kb)
        both = ease(t, Wd["top"][4], 0.3) * (1 - ease(t, S["bottom"] - 0.1, 0.3))
        only = ease(t, S["bottom"], 0.3) * (1 - ease(t, S["corners"] - 0.1, 0.3))
        beat = 0.8 + 0.2 * math.sin(t * 9)
        pendulum(c, th, px, py, L, grow, r=34, glow=[both * beat, max(both, only) * beat])
        self.eq2(c, t, th, w, run)

    def eq2(self, c, t, th, w, run):
        S, Wd = self.S, self.W
        b = ease(t, Wd["angles2"][5], 0.5)
        m = matrix(th)
        if b < 1:                                                 # the one-by-one it grows out of
            k = 1 - b
            grid(c, lerp(235, 300, b), EQY, [[cell("1", ARM[0])]], 130, 140, 100, k)
            grid(c, lerp(420, 640, b), EQY, [[cell(":θ", ARM[0])]], 100, 140, 92, k)
            maths(c, "=", lerp(545, 755, b), EQY, 92, CREAM, k)
            grid(c, lerp(765, 860, b), EQY, [[cell("−g{sin}θ")]], 290, 140, 80, k)
        if b <= 0:
            return
        f = ease(t, Wd["undo"][1], 1.1)                           # 0: M a = f     1: a = M^-1 f
        val = ease(t, S["line"], 0.35)
        hd = ease(t, S["diag"], 0.3) * (1 - ease(t, S["corners"] - 0.1, 0.3))
        hc = ease(t, S["corners"], 0.3) * (1 - ease(t, S["undo"] - 0.2, 0.3))
        cross = mix(ARM[0], ARM[1], 0.5)
        if f < 0.5:
            u = "%.2f" % abs(m[0, 1]) if m[0, 1] > -0.005 else num(m[0, 1])
            kc = pop(t, S["corners"] + 0.15)

            def corner():
                q = cell("{cos}(θ_1−θ_2)", CREAM, 1 - val, kc, hc, cross) if val < 0.5 else cell(u, CREAM, 1, 1.45 * pop(t, S["line"] + 0.1), hc, cross)
                return q
            rows = [[cell("2", ARM[0], 1, 1.7 * pop(t, Wd["top"][-1]), hd * (1.5 if S["top"] < t < S["bottom"] else 0.7)), corner()],
                    [corner(), cell("1", ARM[1], 1, 1.7 * pop(t, Wd["bottom"][-1]), hd * (1.5 if t > S["bottom"] else 0.7))]]
            cw, size = 225, 42
        else:
            inv = np.linalg.inv(m)
            rows = [[cell(num(inv[i, j]), CREAM, 1, 1, 0.5 + 0.5 * min(1, abs(inv[i, j])), ARM[i] if i == j else cross)
                     for j in (0, 1)] for i in (0, 1)]
            cw, size = 152, 54
        flip = abs(2 * f - 1)
        wide = lerp(225, 150, f)
        xm, xa, xe, xf = lerp(290, 520, f), lerp(630, 175, f), lerp(735, 300, f), lerp(850, 885, f)
        ya = EQY - 270 * math.sin(PI * f)                          # the answer hops over the matrix
        grid(c, xm, EQY, rows, cw if flip > 0.9 else wide, 112, size, b, max(0.02, flip))
        if f > 0.5:
            maths(c, "{−1}", xm + 206, EQY - 118, 50, ARM[0], ease(f, 0.75, 0.25))
        nums = ease(t, S["out"], 0.4)
        a, fo = acc(th, w), forces(th, w)
        ha = ease(t, S["out"], 0.3) * (1 - 0.6 * run)
        hf = ease(t, Wd["undo"][-1], 0.3) * (1 - ease(t, S["out"], 0.3))
        va = [cell(":θ_%d" % (i + 1), CREAM, 1) if nums < 0.5 else cell(num(a[i], 1), ARM[i], 1, pop(t, S["out"] + 0.15), ha) for i in (0, 1)]
        vf = [cell("f_%d" % (i + 1), CREAM, 1, 1, hf, ARM[i]) if nums < 0.5 else cell(num(fo[i], 1), CREAM, 1, 1) for i in (0, 1)]
        wv = lerp(100, 165, nums)
        grid(c, xa, ya, [[q] for q in va], wv, 112, lerp(72, 58, nums), b)
        maths(c, "=", xe, EQY, 80, CREAM, b * abs(2 * f - 1))
        grid(c, xf, EQY, [[q] for q in vf], wv, 112, lerp(72, 58, nums), b)
        lab = b * abs(2 * f - 1) ** 3
        text(c, "matrix" if f < 0.5 else "inverse", xm, EQY + 160, 36, CREAM, 0.8 * lab)
        text(c, "speed-up", xa, EQY + 160, 36, CREAM, 0.8 * lab)
        text(c, "forces", xf, EQY + 160, 36, CREAM, 0.8 * lab)
        text(c, "every ball 1 kg, every arm 1 m", MID, 1010, 32, CREAM, 0.6 * b * (1 - run) * abs(2 * f - 1) ** 12)
        if run > 0:
            n = int((t - self.rel2) * 1000)
            text(c, "step %s" % format(n, ","), MID, 1010, 46, ARM[0], run, "cap")

    def triple(self, c, t):
        S, Wd = self.S, self.W
        z, y2 = ease(t, S["ready"], 0.7), ease(t, S["nine"] - 0.95, 0.85)
        px, py, L = MID, lerp(lerp(330, 320, z), 590, y2), lerp(lerp(240, 185, z), 142, y2)
        th2 = self.two.at(S["ready"] - self.rel2)[0]
        th2 = (th2 + PI) % (2 * PI) - PI
        th = lerp(np.array([th2[0], th2[1], -0.55]), np.array(POSE3[0]), z)
        th = lerp(th, np.array(POSE3[1]), y2)
        if t > self.rel3:
            th, _ = self.three.at(t - self.rel3)
            trail(c, self.three, t - self.rel3, px, py, L, 2.6)
        grow = [1, 1, pop(t, Wd["ready"][2], 0.5)]
        pts = joints(th, px, py, L)
        ka = ease(t, S["angles3"], 0.4) * (1 - ease(t, S["look"], 0.3))
        if ka > 0:
            for i in range(3):
                x, y = pts[i]
                c.drawLine(x, y, x, y + 130, pen(CREAM, 4, 0.5 * ka, (3, 14)))
                arc(c, x, y, 80, 0, th[i] * ka, ARM[i], 7, ka)
                maths(c, "θ_%d" % (i + 1), x + (-95 if i < 2 else 90), y + 70, 60, CREAM, ka)
        # which balls each arm carries, then which pair of arms each cosine belongs to
        glow, pair = [0, 0, 0], None
        T = Wd["count"]
        for i in range(3):
            if T[i] <= t < (T[i + 1] if i < 2 else self.E["count"] + 0.3):
                glow = [1 if j >= i else 0 for j in range(3)]
        p0 = Wd["pairs"][2]
        step = (S["nine"] - 0.95 - p0) / 3
        if p0 <= t < p0 + 3 * step:
            pair = [(0, 1), (0, 2), (1, 2)][int((t - p0) / step)]
            glow = [1 if j in pair else 0 for j in range(3)]
        pendulum(c, th, px, py, L, grow, r=31, glow=glow)
        b = ease(t, Wd["angles3"][3], 0.5)
        num_ = ease(t, S["nine"] - 0.2, 0.3)
        if b < 1:
            k = 1 - ease(t, S["ready"], 0.4)
            if k > 0:
                c.saveLayerAlpha(None, int(255 * k))
                self.eq2(c, S["ready"] - 0.001, th2, self.two.at(S["ready"] - self.rel2)[1], 1)
                c.restore()
        if b > 0 and num_ < 0.5:
            rows = []
            for i in range(3):
                row = []
                for j in range(3):
                    lo, hi = min(i, j), max(i, j)
                    if i == j:
                        hl = ease(t, S["look"], 0.3) * (1 - ease(t, S["pairs"], 0.3))
                        k = pop(t, T[i])
                        row.append(cell(str(3 - i), ARM[i], 1, 1.7 * k, hl * (0.5 + 0.9 * min(1, k))))
                    else:
                        q = [(0, 1), (0, 2), (1, 2)].index((lo, hi))
                        k = pop(t, p0 + q * step)
                        s = ("2" if hi == 1 else "") + "{cos}(θ_%d−θ_%d)" % (i + 1, j + 1)
                        row.append(cell(s, CREAM, 1, k, 1.3 if pair == (lo, hi) else 0.35 * min(1, k), mix(ARM[lo], ARM[hi], 0.5)))
                rows.append(row)
            grid(c, 520, EQY, rows, 272, 108, 43, b * (1 - 2 * num_))
        elif num_ >= 0.5:
            self.live(c, th, 520, EQY, 200, 108, 68, 2 * num_ - 1)
        text(c, "every ball 1 kg, every arm 1 m", 520, 1000, 32, CREAM, 0.6 * b * (1 - y2))

    def many(self, c, t):
        S = self.S
        px, py, L, t0 = MID, 590, 142, self.rel4
        z = ease(t, S["crazy"], 0.8)
        if t < t0:
            th = self.three.at(S["crazy"] - self.rel3)[0]
            th = (th + PI) % (2 * PI) - PI
            if z < 1:
                c.saveLayerAlpha(None, int(255 * (1 - z)))
                self.live(c, th, 520, EQY, 200, 108, 68)
                trail(c, self.three, S["crazy"] - self.rel3, px, py, L, 2.6)
                c.restore()
            pendulum(c, lerp(th, np.array([2.0] * 3), z), px, py, L, r=31)
            return
        k = min(int((t - t0) * 1000), len(self.gap) - 1)
        th, gap = self.fan.th[k], self.gap[k]
        a = 1 - ease(t, S["fourth"] - 0.6, 0.3)
        apart = min(1, gap / 0.6)
        cols = [mix(ARM[0], ARM[1], u * 2) if u < 0.5 else mix(ARM[1], ARM[2], u * 2 - 1) for u in np.linspace(0, 1, FAN)]
        for i in range(FAN):
            trail(c, self.fan, t - t0, px, py, L, lerp(1.2, 0.45, apart), lerp(8, 5, apart), a * lerp(0.25, 0.6, apart), i, cols[i])
        for i in range(FAN):
            p = joints(th[i], px, py, L)
            path = skia.Path()
            path.moveTo(*p[0])
            for q in p[1:]:
                path.lineTo(*q)
            c.drawPath(path, pen(cols[i], lerp(12, 5, apart), a * lerp(1, 0.55, apart)))
            for q in p[1:]:
                c.drawCircle(*q, lerp(28, 13, apart), fill(cols[i], a))
        c.drawLine(px - 46, py, px + 46, py, pen(CREAM, 9, a))
        c.drawCircle(px, py, 12, fill(CREAM, a))
        sm = ease(t, S["same"] - 0.1, 0.3) * (1 - ease(t, S["move"] - 0.25, 0.25))
        sm1 = a * (1 - sm) * ease(t, t0, 0.4)
        if sm > 0:
            rows = [[cell(str(3 - i), ARM[i], 1, 1.6, 0.8) if i == j else
                     cell(("2" if max(i, j) == 1 else "") + "{cos}(θ_%d−θ_%d)" % (i + 1, j + 1), CREAM, 1, 1, 0.4, mix(ARM[i], ARM[j], 0.5))
                     for j in range(3)] for i in range(3)]
            grid(c, 520, EQY, rows, 272, 108, 43, sm)
        if sm1 > 0.01:
            before = t < S["same"]
            text(c, "all starting within" if before else "biggest gap between them", MID, 1110, 46, CREAM, 0.85 * sm1)
            if before:
                s = "0.001°"
            else:
                s = "%.2f m" % gap if gap >= 0.1 else "%.1f cm" % (gap * 100) if gap >= 0.01 else "%.2f mm" % (gap * 1000)
            text(c, s, MID, 1240, 150, mix(ARM[2], ARM[1], apart), sm1, "cap")

    def end(self, c, t):
        S = self.S
        t0 = S["fourth"] - 0.3
        th = self.four.at(t - t0)[0]
        L = 112 * (0.9 + 0.1 * pop(t, t0, 0.3))
        g = pop(t, self.W["fourth"][4], 0.4)
        trail(c, self.four, t - t0, MID, 590, L, 1.5, a=min(1, g))
        pendulum(c, th, MID, 590, L, [1, 1, 1, g], r=29, ghost=3)
        k = pop(t, self.W["fourth"][5], 0.4)
        text(c, "4 ARMS?", MID, EQY, 190 * max(k, 0.01), ARM[3], min(1, k), "cap")

    # -------------------------------------------------------------- sound
    def sound(self, path):
        n = int(self.dur * SR)
        vo, fx, music = (np.zeros(n + 4 * SR, np.float32) for _ in range(3))
        S, Wd = self.S, self.W

        def add(buf, t, s, g):
            i = max(0, int(t * SR))
            s = s[:len(buf) - i]
            buf[i:i + len(s)] += s * g

        def tone(f, d, decay, shape=(1, 0.35, 0.12)):
            u = np.arange(int(d * SR)) / SR
            s = sum(g * np.sin(2 * PI * f * (k + 1) * u) * np.exp(-decay * (k + 1) * u) for k, g in enumerate(shape))
            return (s * np.minimum(1, u / 0.004) * np.minimum(1, (d - u) / 0.02)).astype(np.float32)

        rng = np.random.default_rng(4)

        def whoosh(d=0.5):
            u = np.linspace(0, 1, int(d * SR))
            s = rng.normal(0, 1, len(u))
            lo, out = 0.0, np.empty(len(u))
            al = 0.02 + 0.16 * np.sin(PI * u) ** 2
            for i in range(len(u)):
                lo += al[i] * (s[i] - lo)
                out[i] = lo
            return (out * np.sin(PI * u) ** 2 * 2).astype(np.float32)

        for sid, s in self.clips.items():
            add(vo, S[sid], s / np.sqrt(np.mean(s ** 2)) * 0.12, 1)
        penta = [0, 3, 5, 7, 10]

        def note(k):
            return 220 * 2 ** ((penta[k % 5] + 12 * (k // 5)) / 12)

        # pops as things land, whooshes as scenes change
        T3, p0 = Wd["count"], Wd["pairs"][2]
        step = (S["nine"] - 0.95 - p0) / 3
        for k, t in enumerate([Wd["write"][-3], S["just"]]):
            add(fx, t, tone(note(5 + k), 0.5, 9), 0.22)
        for k, t in enumerate([Wd["hang"][2], Wd["top"][-1], Wd["bottom"][-1], S["corners"] + 0.15, S["line"] + 0.1, S["right"], S["out"] + 0.15]):
            add(fx, t, tone(note(5 + k), 0.5, 9), 0.22)
        for k, t in enumerate([Wd["ready"][2], *T3, p0, p0 + step, p0 + 2 * step, Wd["fourth"][4]]):
            add(fx, t, tone(note(6 + k), 0.5, 9), 0.22)
        for k in range(5):
            add(fx, Wd["grid"][1] + 0.09 * k, tone(note(5 + k), 0.4, 11), 0.16)
        for t in (S["two"] - 0.3, S["three"] - 0.3, S["start"] - 0.5, S["hang"] - 0.1, S["undo"] + 0.2, self.rel2 - 0.1, S["ready"] - 0.1,
                  self.rel3 - 0.6, S["fifty"] - 0.1, S["fourth"] - 0.5):
            add(fx, t, whoosh(), 0.5)
        # a soft plucked pattern; it falls out of order when the fifty pendulums do
        beat, k, t = 0.25, 0, 0.0
        chords = [(0, 7, 12, 15), (-4, 3, 8, 15), (-2, 5, 10, 14), (-5, 2, 7, 14)]
        t_break = self.rel4 + float(np.argmax(self.gap > 0.3)) / 1000
        while t < self.dur - 1.0:
            ch = chords[(k // 16) % 4]
            wild = t_break < t < S["fourth"] - 0.4
            semi = ch[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + (12 if k % 8 == 3 else 0)
            if wild:
                semi = int(rng.choice(ch)) + int(rng.choice([0, 12, 24]))
            add(music, t + (rng.uniform(0, 0.2) if wild else 0), tone(220 * 2 ** (semi / 12), 1.2, 4.5, (1, 0.25, 0.05)), 0.075)
            if k % 16 == 0:
                u = np.arange(int(4.2 * SR)) / SR
                pad = sum(np.sin(2 * PI * 110 * 2 ** (x / 12) * u * d) for x in ch[:3] for d in (0.998, 1.002))
                add(music, t, (pad * np.minimum(1, u / 0.7) * np.minimum(1, (4.2 - u) / 0.7)).astype(np.float32), 0.012)
            k, t = k + 1, t + beat
        env = np.convolve((np.abs(vo) > 0.02).astype(np.float32)[::100], np.ones(60) / 60, "same")
        duck = 1 - 0.45 * np.clip(np.repeat(env, 100)[:len(vo)] * 2, 0, 1)
        out = np.tanh(vo + fx * 0.7 + music * duck)[:n]
        out[-SR // 2:] *= np.linspace(1, 0, SR // 2)
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((out * 0.9 * 32767).astype("<i2").tobytes())


def render_part(job):
    film, a, b, path = job
    film.bg = film.background()
    s = skia.Surface(W, H)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-threads", "1", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for k in range(a, b):
        film.draw(s.getCanvas(), k / FPS)
        p.stdin.write(s.toarray(colorType=skia.kBGRA_8888_ColorType).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--stills", help="times in seconds, separated by commas")
    ap.add_argument("--cache", default=os.path.join(tempfile.gettempdir(), "pendulum_voice"))
    a = ap.parse_args()
    film = Film(a.cache)
    print("length %.1f s" % film.dur)
    if a.stills:
        os.makedirs(a.out, exist_ok=True)
        s = skia.Surface(W, H)
        for t in a.stills.split(","):
            t = film.S[t.split("+")[0]] + float((t + "+0").split("+")[1]) if t[0].isalpha() else float(t)
            film.draw(s.getCanvas(), t)
            s.makeImageSnapshot().save(os.path.join(a.out, "%06.2f.jpg" % t), skia.kJPEG)
        return
    n, parts = int(film.dur * FPS), 4 * (os.cpu_count() or 2)
    film.bg = None                                                # pictures can't be sent to the other processes
    with tempfile.TemporaryDirectory() as tmp:
        cuts = [n * i // parts for i in range(parts + 1)]
        jobs = [(film, cuts[i], cuts[i + 1], os.path.join(tmp, "%03d.mp4" % i)) for i in range(parts)]
        with Pool() as pool:
            for i, _ in enumerate(pool.imap(render_part, jobs, 1)):
                print("part %d of %d" % (i + 1, parts), flush=True)
        with open(os.path.join(tmp, "list.txt"), "w") as f:
            f.writelines("file '%s'\n" % j[3] for j in jobs)
        film.sound(os.path.join(tmp, "a.wav"))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-i", os.path.join(tmp, "a.wav"),
                        "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], check=True)
    print("done ->", a.out)


if __name__ == "__main__":
    main()
