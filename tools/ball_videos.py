"""More satisfying ball Shorts (1080x1920, 60 fps, voice + sounds). Needs the free Kokoro voice (setup_check.py --kokoro).

    python tools/ball_videos.py plinko   out.mp4      balls drop through pegs and pile up into a bell curve
    python tools/ball_videos.py breakout out.mp4      a ball smashes through three brick walls before time runs out
    python tools/ball_videos.py rings    out.mp4      a ball escapes 100 spinning rings in 50 s, a fart for every ring
    python tools/ball_videos.py sphere   out.mp4      3D: balls in a glass sphere duplicate every time they touch

--seed N gives a different run. breakout and rings are real bounces: the program tries throws from --seed on until one
has a good length. plinko is a fair coin flip at every peg, which is what makes the bell curve (it uses the neatest
of 40 runs).
"""
import argparse
import math
import os
import random
import subprocess
import sys
import tempfile
import wave

import cv2
import numpy as np

import ball_escape as K
sys.path[:0] = [K.ROOT, os.path.join(K.ROOT, "audio_tools")]
import make_voice  # noqa: E402
import settings  # noqa: E402
from ball_escape import BG, FPS, H, W, circle, hue, stamp

SR = 44100
WHITE, GREY = (255, 255, 255), (175, 160, 165)
DT = 1.0 / FPS / 8


def label(text, size, color, maxw=940):
    lab = K.label(text, size, color)
    while lab[0].shape[1] > maxw:
        size -= 2
        lab = K.label(text, size, color)
    return lab


# ------------------------------------------------------------------ sound

_tts = None


def say(text):
    """The narrator (voice and speed from settings.json) as float samples at SR, peak 1."""
    global _tts
    if _tts is None:
        from kokoro_onnx import Kokoro
        d = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")
        _tts = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
    v = settings.load()["voice"]
    s, sr = make_voice.kokoro_sentences(_tts, text, v["kokoro_voice"], v["speed"], v["pause"])
    return pitch(s / np.abs(s).max(), sr / SR)


def pitch(s, k):
    """Play k times faster (higher)."""
    return np.interp(np.arange(0, len(s) - 1, k), np.arange(len(s)), s).astype(np.float32)


def tone(freqs, length, decay, attack=60):
    t = np.arange(int(length * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-decay * k * t) / k for f in freqs for k in (1, 2, 4))
    s[:attack] *= np.linspace(0, 1, attack)
    return s.astype(np.float32)


def noise(length, decay, smooth=1, seed=0):
    s = np.random.default_rng(seed).normal(0, 1, int(length * SR))
    if smooth > 1:
        s = np.convolve(s, np.ones(smooth) / smooth, "same") * math.sqrt(smooth)
    return (s * np.exp(-decay * np.arange(len(s)) / SR)).astype(np.float32)


def fart(seed, length, f0):
    """A raspberry: a low flapping buzz that wobbles, sags and sputters out. Made from scratch, no recording."""
    g = np.random.default_rng(seed)
    n = int(length * SR)
    t = np.arange(n) / SR
    wob = np.interp(t, np.linspace(0, length, 9), g.uniform(0.82, 1.2, 9))
    f = f0 * wob * np.interp(t, [0, length * 0.15, length], [0.8, 1.15, 0.7 if seed % 3 else 1.35])
    ph = np.cumsum(f) / SR
    beat = g.uniform(0.55, 1.0, int(ph[-1]) + 2)[ph.astype(int)]                # every flap a bit different
    u = ph % 1
    s = beat * (np.exp(-u * 13) - 0.35 * np.exp(-((u - 0.45) / 0.12) ** 2)) + 0.22 * g.normal(0, 1, n) * np.exp(-u * 4)
    s = s - np.convolve(s, np.ones(420) / 420, "same")                         # no rumble
    s = np.convolve(s, np.hanning(14) / np.hanning(14).sum(), "same")           # soft, not fizzy
    s = s + 9 * np.diff(s, prepend=0)                                          # brighter, so phone speakers play it
    s *= np.minimum(1, t / 0.012) * np.minimum(1, (length - t) / (0.25 * length)) ** 0.8
    return np.tanh(2.2 * s / np.abs(s).max()).astype(np.float32)


def scale(k):
    return 261.63 * 2 ** (((0, 2, 4, 7, 9)[k % 5] + 12 * (k // 5)) / 12)


class Mix:
    def __init__(self, dur):
        self.fx, self.vo, self.n = np.zeros(int((dur + 4) * SR), np.float32), np.zeros(int((dur + 4) * SR), np.float32), int(dur * SR)

    def add(self, t, s, gain, voice=False):
        buf, i = self.vo if voice else self.fx, int(max(0, t) * SR)
        s = s[:max(0, len(buf) - i)]
        buf[i:i + len(s)] += s * gain

    def save(self, path):
        env = np.convolve((np.abs(self.vo) > 0.02).astype(np.float32)[::100], np.ones(90) / 90, "same")
        duck = 1 - 0.6 * np.clip(np.repeat(env, 100)[:len(self.fx)] * 2, 0, 1)      # effects dip under the voice
        out = np.tanh(self.fx * duck * 1.3 + self.vo)[:self.n] * 0.88
        out[-3000:] *= np.linspace(1, 0, 3000)
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((out * 32767).astype("<i2").tobytes())


# ------------------------------------------------------------------ picture helpers

def encode(images, mix, out):
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "a.wav")
        mix.save(wav)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H),
                              "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "fast", "-crf", "17",
                              "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                              out], stdin=subprocess.PIPE)
        for im in images:
            p.stdin.write(im.tobytes())
        p.stdin.close()
        if p.wait():
            raise SystemExit("ffmpeg failed")
    print("done ->", out)


def arc(img, cx, cy, r, a0, a1, col, th):
    n = max(3, int(abs(a1 - a0) * r / 14))
    a = np.linspace(a0, a1, n)
    pts = np.stack([(cx + r * np.cos(a)) * 16, (cy + r * np.sin(a)) * 16], 1).round().astype(np.int32)
    cv2.polylines(img, [pts], False, col, th, cv2.LINE_AA, 4)


class Sparks:
    def __init__(self, seed=5):
        self.rng, self.p = random.Random(seed), []

    def burst(self, x, y, n, col, speed=350, life=0.6, size=9):
        for _ in range(n):
            a, s = self.rng.uniform(0, 6.283), self.rng.uniform(0.2, 1) * speed
            self.p.append([x, y, s * math.cos(a), s * math.sin(a), self.rng.uniform(0.4, 1) * life,
                           col or hue(self.rng.random()), size])

    def draw(self, img):
        for p in self.p:
            p[0] += p[2] / FPS
            p[1] += p[3] / FPS
            p[3] += 800 / FPS
            p[4] -= 1 / FPS
            if p[4] > 0 and -50 < p[0] < W + 50 and -50 < p[1] < H + 50:
                circle(img, p[0], p[1], 1.5 + p[6] * min(1, p[4]), p[5])
        self.p = [p for p in self.p if p[4] > 0]


class Trail:
    def __init__(self):
        self.b = np.zeros((H // 2, W // 2, 3), np.uint8)

    def step(self, img, x, y, r, col):
        self.b = cv2.subtract(cv2.convertScaleAbs(self.b, alpha=0.93), (1, 1, 1, 0))
        circle(self.b, x / 2, y / 2, r * 0.44, tuple(int(v * 0.6) for v in col))
        cv2.add(img, cv2.resize(self.b, (W, H), interpolation=cv2.INTER_LINEAR), img)


def ball(img, x, y, r, col):
    circle(img, x, y, r, col)
    circle(img, x - r * 0.3, y - r * 0.33, r * 0.25, tuple(int(v + (255 - v) * 0.7) for v in col))


def thumb(img, cx, cy, s, col):
    """A chunky thumbs-up."""
    pts = np.array([(-30, -8), (-6, -58), (4, -72), (20, -66), (22, -48), (14, -16), (52, -16), (62, -4), (54, 50),
                    (42, 60), (-30, 60)], float) * s + (cx, cy)
    cv2.fillPoly(img, [(pts * 16).astype(np.int32)], col, cv2.LINE_AA, 4)
    cv2.polylines(img, [(pts * 16).astype(np.int32)], True, col, int(12 * s), cv2.LINE_AA, 4)
    cv2.rectangle(img, (int(cx - 72 * s), int(cy - 12 * s)), (int(cx - 46 * s), int(cy + 64 * s)), col, -1, cv2.LINE_AA)


# ------------------------------------------------------------------ 1. plinko

def plinko(a):
    ROWS, N, PX, PY, TOP, FLOOR = 12, 300, 72.0, 45.0, 490.0, 1612.0
    BR, PR, HOP, T, REL, D = 12.0, 7.0, 15.0, 0.125, 16.0, 24.0
    cx, grav = W / 2, 3200.0

    def miss(seed):                                                      # how far this run lands from the ideal curve
        g, c = random.Random(seed), [0] * (ROWS + 1)
        for _ in range(N):
            c[sum(g.choice((-0.5, 0.5)) > 0 for _ in range(ROWS))] += 1
        return sum((v - N * math.comb(ROWS, k) / 2 ** ROWS) ** 2 for k, v in enumerate(c))
    rng = random.Random(min(range(a.seed, a.seed + 40), key=miss))
    balls, count = [], [0] * (ROWS + 1)
    for i in range(N):
        t0 = 0.35 + REL * (i / N) ** 0.62                            # slow start, then it pours
        xs = [cx]
        for _ in range(ROWS):
            xs.append(xs[-1] + rng.choice((-0.5, 0.5)) * PX)
        b = int(round((xs[-1] - cx) / PX + ROWS / 2))
        k = count[b]
        count[b] += 1
        sx, sy = xs[-1] + (k % 3 - 1) * 23.0, FLOOR - BR - (k // 3) * D
        ty = TOP + ROWS * PY - PR - BR
        balls.append(dict(t=t0, xs=xs, b=b, sx=sx, sy=sy, ty=ty, fall=math.sqrt(2 * max(1, sy - ty) / grav), col=hue(i / N * 0.85)))
    tl = max(b["t"] + 0.2 + ROWS * T + b["fall"] for b in balls)
    tc = tl + 0.35
    dur = tc + 6.2
    print("counts", count, "%.1f s" % dur, flush=True)
    mix = Mix(dur)
    mix.add(0.0, say("Can you predict how the balls will drop?"), 0.8, True)
    mix.add(tc + 0.2, say("It's a normal distribution! Hit like if you were correct!"), 0.8, True)
    ticks = [tone([scale(5 + abs(2 * k - ROWS) // 2 + 3)], 0.09, 45) for k in range(ROWS + 1)]
    lands = [tone([scale(k)], 0.35, 14) for k in range(ROWS + 1)]
    for b in balls:
        for r in range(ROWS):
            mix.add(b["t"] + 0.2 + r * T, ticks[int(round((b["xs"][r] - cx) / PX + ROWS / 2))], 0.045)
        mix.add(b["t"] + 0.2 + ROWS * T + b["fall"], lands[b["b"]], 0.09)
    for k in range(9):
        mix.add(tc + 0.12 * k, tone([scale(4 + k)], 1.2, 4), 0.12)
    mix.add(tc + 1.2, noise(0.8, 6, 6), 0.05)
    sd = math.sqrt(ROWS) / 2
    gx = np.linspace(cx - 6.6 * PX, cx + 6.6 * PX, 300)
    gy = FLOOR - N * np.exp(-0.5 * ((gx - cx) / PX / sd) ** 2) / (sd * math.sqrt(2 * math.pi)) / 3 * D
    base = np.full((H, W, 3), BG, np.uint8)
    for k in range(ROWS + 2):
        x = int(cx + (k - ROWS / 2 - 0.5) * PX)
        cv2.line(base, (x, int(TOP + ROWS * PY + 14)), (x, int(FLOOR)), (74, 52, 56), 4, cv2.LINE_AA)
    cv2.line(base, (int(cx - 6.5 * PX), int(FLOOR) + 3), (int(cx + 6.5 * PX), int(FLOOR) + 3), (120, 95, 100), 8, cv2.LINE_AA)
    q1, q2 = label("CAN YOU PREDICT", 88, WHITE), label("how the balls will drop?", 64, hue(0.14))
    n1, n2 = label("NORMAL DISTRIBUTION", 80, hue(0.14)), label("a perfect bell curve", 58, WHITE)
    l1, l2 = label("LIKE", 120, WHITE), label("if you were correct!", 62, hue(0.14))
    sp = Sparks()

    def frames():
        live, nxt, hits, done = [], 0, {}, False
        for f in range(int(dur * FPS)):
            t = f / FPS
            while nxt < N and balls[nxt]["t"] <= t:
                live.append(balls[nxt])
                nxt += 1
            pos, keep = [], []
            for b in live:
                u = t - b["t"]
                if u < 0.2:
                    v = u / 0.2
                    pos.append((cx, TOP - PR - BR - 75 * (1 - v * v), b["col"]))
                elif u < 0.2 + ROWS * T:
                    r, v = divmod((u - 0.2) / T, 1.0)
                    r = int(r)
                    y = TOP + r * PY - PR - BR + PY * v * v - 4 * HOP * v * (1 - v) * 0.8
                    pos.append((b["xs"][r] + (b["xs"][r + 1] - b["xs"][r]) * v, y, b["col"]))
                    hits[(r, round(b["xs"][r]))] = max(hits.get((r, round(b["xs"][r])), 0), 1 - v)
                elif u < 0.2 + ROWS * T + b["fall"]:
                    v = u - 0.2 - ROWS * T
                    w = v / b["fall"]
                    pos.append((b["xs"][-1] + (b["sx"] - b["xs"][-1]) * w, b["ty"] + 0.5 * grav * v * v, b["col"]))
                else:
                    ball(base, b["sx"], b["sy"], BR, b["col"])
                    continue
                keep.append(b)
            live = keep
            img = base.copy()
            for r in range(ROWS):
                for i in range(r + 1):
                    x = cx + (i - r / 2) * PX
                    g = hits.get((r, round(x)), 0)
                    c = int(150 + 105 * g)
                    circle(img, x, TOP + r * PY, PR + 3 * g, (c, c - 10, c - 5))
            hits = {k: v * 0.85 for k, v in hits.items() if v > 0.05}
            for x, y, c in pos:
                ball(img, x, y, BR, c)
            if t >= tc:
                u = min(1.0, (t - tc) / 1.1)
                n = max(2, int(len(gx) * (1 - (1 - u) ** 2)))
                pts = np.stack([gx[:n], gy[:n]], 1)
                ov = img.copy()
                cv2.fillPoly(ov, [np.vstack([pts, [gx[n - 1], FLOOR], [gx[0], FLOOR]]).astype(np.int32)], (255, 230, 190))
                img = cv2.addWeighted(ov, 0.16, img, 0.84, 0)
                p16 = [(pts * 16).astype(np.int32)]
                cv2.polylines(img, p16, False, (90, 60, 40), 22, cv2.LINE_AA, 4)
                cv2.polylines(img, p16, False, WHITE, 10, cv2.LINE_AA, 4)
                if u < 1:
                    sp.burst(gx[n - 1], gy[n - 1], 2, None, 200, 0.5)
                elif not done:
                    done = True
                    sp.burst(cx, gy.min(), 130, None, 900, 1.4)
            sp.draw(img)
            if t < tc:
                stamp(img, q1, cx, 235)
                stamp(img, q2, cx, 325)
            elif t < tc + 2.3:
                stamp(img, n1, cx, 235)
                stamp(img, n2, cx, 325)
            else:
                s = 0.95 + 0.12 * abs(math.sin((t - tc) * 5))
                thumb(img, cx - 175, 225, s, hue(0.58))
                stamp(img, l1, cx + 70, 225)
                stamp(img, l2, cx, 335)
            yield img
    encode(frames(), mix, a.out)


# ------------------------------------------------------------------ 2. will the ball break out?

BCX, BCY, WALLS, LIMIT, TH = 540.0, 1000.0, ((205, 12), (315, 18), (425, 24)), 30.0, 13.0
BBR = 27.0


def sim_breakout(seed):
    rng = random.Random(seed)
    hp = [[3] * n for _, n in WALLS]
    x, y, a = BCX, BCY - 60, rng.uniform(0, 6.283)
    vx, vy, t, ev, fr = 900 * math.cos(a), 900 * math.sin(a), 0.0, [], []
    out = None
    while t < LIMIT and (out is None or t < out + 2.6):
        for _ in range(8):
            t += DT
            vy += 1300 * DT
            x, y = x + vx * DT, y + vy * DT
            if out is not None:
                continue
            dx, dy = x - BCX, y - BCY
            d = math.hypot(dx, dy) or 1e-6
            nx, ny, vr = dx / d, dy / d, (vx * dx + vy * dy) / d
            for w, (r, n) in enumerate(WALLS):
                if abs(d - r) > BBR + TH or (vr > 0) != (d < r):       # not touching, or already moving away
                    continue
                step = 6.28318 / n
                s = (math.atan2(dy, dx) % 6.28318) / step
                k, m = int(s) % n, BBR / r / step * 0.55
                cand = [k] + ([(k + 1) % n] if s % 1 > 1 - m else []) + ([(k - 1) % n] if s % 1 < m else [])
                k = next((c for c in cand if hp[w][c] > 0), None)
                if k is None:
                    continue
                hp[w][k] -= 1
                ev.append((t, w, k, hp[w][k], r * math.cos((k + 0.5) * step), r * math.sin((k + 0.5) * step)))
                vx, vy = vx - 2 * vr * nx, vy - 2 * vr * ny
                th = rng.uniform(-0.22, 0.22)                           # rough bricks: never a perfect bounce
                vx, vy = vx * math.cos(th) - vy * math.sin(th), vx * math.sin(th) + vy * math.cos(th)
                sp = math.hypot(vx, vy)
                q = min(max(sp, 950 + 9 * t), 1250 + 12 * t) / sp       # speeds up as time runs out
                vx, vy = vx * q, vy * q
                break
            if d > WALLS[-1][0] + BBR + TH + 4:
                out = t
        fr.append((x, y, t))
    return fr, ev, out


def breakout(a):
    for seed in range(a.seed, a.seed + 4000):
        fr, ev, out = sim_breakout(seed)
        if out and LIMIT - 2.4 < out < LIMIT - 0.4:
            break
    else:
        raise SystemExit("no good run found")
    while len(fr) < (out + 2.6) * FPS:                                  # keep going after the clock stops
        x, y, t = fr[-1]
        fr.append((2 * x - fr[-2][0], 2 * y - fr[-2][1] + 1300 / FPS ** 2, t + 1 / FPS))
    dur = len(fr) / FPS
    print("seed %d: out at %.1f s, %d hits, %.1f s" % (seed, out, len(ev), dur), flush=True)
    mix = Mix(dur)
    mix.add(0.0, say("Will the ball break out?"), 0.8, True)
    mix.add(out + 0.35, say("It broke out!"), 0.8, True)
    crash = noise(0.45, 11, 3)
    for i, (t, w, k, left, _x, _y) in enumerate(ev):
        mix.add(t, tone([scale(min(i // 6, 9) + (2 - left) * 2)], 0.45, 9), 0.17)
        mix.add(t, tone([95 + 20 * w], 0.16, 26), 0.22)
        if left == 0:
            mix.add(t, crash, 0.13)
    for s in range(5):
        if LIMIT - 5 + s < out:
            mix.add(LIMIT - 5 + s, tone([880], 0.12, 25), 0.16)
    for k in range(7):
        mix.add(out + 0.07 * k, tone([scale(6 + k)], 1.6, 3), 0.15)
    mix.add(out, noise(0.9, 5, 8), 0.22)
    title, sub = label("WILL THE BALL", 88, WHITE), label("BREAK OUT?", 104, hue(0.14))
    won = label("IT BROKE OUT!", 110, hue(0.36))
    nums = {k: label("%04.1f" % (k / 10), 84, WHITE if k > 50 else (80, 70, 240)) for k in range(int(LIMIT * 10) + 1)}
    tint = (0.55, 0.78, 0.09)

    def frames():
        hp = [[3] * n for _, n in WALLS]
        glow = {}
        tr, sp, i, shake, rng = Trail(), Sparks(), 0, 0.0, random.Random(3)
        burst = False
        for f, (x, y, t) in enumerate(fr):
            col = hue(0.13 - 0.13 * min(1, t / LIMIT), 0.6 + 0.35 * min(1, t / LIMIT))
            while i < len(ev) and ev[i][0] <= t + 1e-9:
                _, w, k, left, ex, ey = ev[i]
                i += 1
                hp[w][k], glow[(w, k)] = left, 1.0
                sp.burst(BCX + ex, BCY + ey, 30 if left == 0 else 7, hue(tint[w]), 520 if left == 0 else 300, 0.8, 13 if left == 0 else 8)
                shake = max(shake, 13.0 if left == 0 else 4.0)
            img = np.full((H, W, 3), BG, np.uint8)
            tr.step(img, x, y, BBR, col)
            for w, (r, n) in enumerate(WALLS):
                st = 6.28318 / n
                for k in range(n):
                    if hp[w][k] <= 0:
                        continue
                    g = glow.get((w, k), 0)
                    c = hue(tint[w], 0.85 * (1 - g), (0.42, 0.68, 1.0)[hp[w][k] - 1] + (0.0 if g < 0.1 else 0.25 * g))
                    c = tuple(min(255, v) for v in c)
                    a0, a1 = k * st + 5.0 / r, (k + 1) * st - 5.0 / r
                    for o in (-8, 0, 8):
                        arc(img, BCX, BCY, r + o, a0, a1, c, 10)
                    for q in range(3 - hp[w][k]):                       # cracks
                        m = a0 + (a1 - a0) * (0.33 + 0.36 * q)
                        pts = [(BCX + (r + rr) * math.cos(m + da), BCY + (r + rr) * math.sin(m + da))
                               for rr, da in ((-14, -7 / r), (-4, 6 / r), (4, -5 / r), (14, 7 / r))]
                        cv2.polylines(img, [(np.array(pts) * 16).astype(np.int32)], False, BG, 5, cv2.LINE_AA, 4)
            glow = {k: v * 0.86 for k, v in glow.items() if v > 0.03}
            if t >= out and not burst:
                burst, shake = True, 24.0
                sp.burst(x, y, 200, None, 1100, 1.5)
            sp.draw(img)
            ball(img, x, y, BBR, col)
            if shake > 0.6:
                m = np.float32([[1, 0, rng.uniform(-shake, shake)], [0, 1, rng.uniform(-shake, shake)]])
                img = cv2.warpAffine(img, m, (W, H), borderValue=BG)
                shake *= 0.86
            if t < out:
                stamp(img, title, W / 2, 235)
                stamp(img, sub, W / 2, 340)
            else:
                stamp(img, won, W / 2, 285)
            stamp(img, nums[max(0, int(math.ceil((LIMIT - min(t, out)) * 10)))], W / 2, 1535)
            yield img
    encode(frames(), mix, a.out)


# ------------------------------------------------------------------ 3. 100 rings

RCX, RCY, R0, GAPR, RBR, RINGS, CLOCK = 540.0, 1040.0, 215.0, 26.0, 24.0, 100, 50.0


def ring_gap(k):
    return 0.62 - 0.17 * k / RINGS                                      # half the gap: later rings are harder


def sim_rings(seed, longest=60.0):
    rng = random.Random(seed)
    ang = [rng.uniform(0, 6.283)]
    for k in range(1, RINGS):
        ang.append(ang[-1] + (rng.uniform(1.5, 4.5) if rng.random() < 0.14 else rng.uniform(0.02, 0.2)))
    a = rng.uniform(0, 6.283)
    x, y, vx, vy = RCX, RCY - 40, 900 * math.cos(a), 900 * math.sin(a)
    t, cur, shift, fr, ev, end = 0.0, 0, 0.0, [], [], None              # ring k sits at R0 + (k - shift) * GAPR
    while t < longest and (end is None or t < end + 2.6):
        for _ in range(8):
            t += DT
            vy += 1100 * DT
            x, y = x + vx * DT, y + vy * DT
            if end is not None:
                continue
            shift += (cur - shift) * min(1.0, 5.0 * DT)
            r = R0 + (cur - shift) * GAPR
            dx, dy = x - RCX, y - RCY
            d = math.hypot(dx, dy) or 1e-6
            if d < r - RBR:
                continue
            off = (math.atan2(dy, dx) - ang[cur] - 0.75 * t + math.pi) % (2 * math.pi) - math.pi
            if abs(off) < ring_gap(cur) - RBR / r * 0.6:
                if d >= r:
                    ev.append((t, "pop", cur, x, y, r))
                    cur += 1
                    if cur == RINGS:
                        end = t
                continue
            nx, ny = dx / d, dy / d
            vr = vx * nx + vy * ny
            if vr > 0:
                vx, vy = vx - 2 * vr * nx, vy - 2 * vr * ny
                sp = math.hypot(vx, vy)
                q = min(max(sp, 1000.0), 1350.0) / sp
                vx, vy = vx * q, vy * q
                ev.append((t, "hit", cur, x + nx * RBR, y + ny * RBR, r))
            x, y = RCX + nx * (r - RBR), RCY + ny * (r - RBR)
        fr.append((x, y, t, cur, shift))
    return fr, ev, end, ang


def rings(a):
    for seed in range(a.seed, a.seed + 3000):
        fr, ev, end, ang = sim_rings(seed)
        if end and CLOCK - 1.2 < end < CLOCK - 0.3:
            break
    else:
        raise SystemExit("no good run found")
    dur = len(fr) / FPS
    pops = [e for e in ev if e[1] == "pop"]
    print("seed %d: 100 rings in %.1f s, %d bounces, %.1f s" % (seed, end, len(ev) - 100, dur), flush=True)
    mix = Mix(dur)
    mix.add(0.0, say("Will the ball get through one hundred rings in fifty seconds?"), 0.8, True)
    short = [fart(k, 0.17 + 0.02 * (k % 4), 105 + 9 * k) for k in range(8)]
    long = [fart(20 + k, 0.42 + 0.09 * k, 88 + 10 * k) for k in range(4)]
    free, chain, last = 0.0, 0, -9.0
    for i, e in enumerate(pops):                                        # a run of rings = a run of farts, going up
        chain = chain + 1 if e[0] - last < 0.45 else 0
        last = e[0]
        t = max(e[0], free)
        ends = i + 1 == len(pops) or pops[i + 1][0] - e[0] > 0.4         # the last of a run gets a long one
        if ends:
            mix.add(t, long[i % 4], 0.6)
        else:
            mix.add(t, pitch(short[i % 8], 0.9 * 2 ** (min(chain, 12) / 14)), 0.55)
        free = t + 0.13
    for k in range(10):
        if CLOCK - 10 + k < end:
            mix.add(CLOCK - 10 + k, tone([660 if k < 5 else 880], 0.12, 25), 0.10 if k < 5 else 0.18)
    step = 0
    for e in ev:
        step = 0 if e[1] == "pop" else step + 1
        if e[1] == "hit":
            mix.add(e[0], tone([scale(min(step, 9))], 0.3, 14), 0.10)
    for k in range(8):
        mix.add(end + 0.07 * k, tone([scale(5 + k)], 1.6, 3), 0.15)
    mix.add(end, noise(0.9, 5, 8), 0.2)
    mix.add(end + 0.1, fart(50, 1.1, 74), 0.7)
    mix.add(end + 0.95, say("It did it!"), 0.8, True)
    t1, t2 = label("WILL THE BALL GET", 80, WHITE), label("THROUGH 100 RINGS?", 86, hue(0.14))
    won = label("100 RINGS BROKEN!", 100, hue(0.36))
    left = {k: label("%d/100" % k, 88, hue(0.02 + 0.34 * k / 100, 0.6, 0.75)) for k in range(RINGS + 1)}
    clock = {k: label("%04.1f" % (k / 10), 104, WHITE if k > 100 else (80, 70, 240)) for k in range(int(CLOCK * 10) + 1)}

    def frames():
        tr, sp, i, bump, fly, burst = Trail(), Sparks(), 0, 0.0, [], False
        for x, y, t, cur, shift in fr:
            while i < len(ev) and ev[i][0] <= t + 1e-9:
                _, kind, k, ex, ey, r = ev[i]
                i += 1
                if kind == "pop":
                    bump = 1.0
                    fly.append([k, r, 1.0])
                    for q in range(14):
                        an = q * 0.4488
                        sp.burst(RCX + r * math.cos(an), RCY + r * math.sin(an), 1, hue(k * 0.031), 260, 0.5, 8)
                else:
                    sp.burst(ex, ey, 6, WHITE, 260, 0.4, 6)
            img = np.full((H, W, 3), BG, np.uint8)
            for k in range(min(RINGS, cur + 40) - 1, cur - 1, -1):
                r = R0 + (k - shift) * GAPR
                if r > 1150:
                    continue
                g = ring_gap(k)
                a0 = ang[k] + 0.75 * t
                v = 1.0 if k == cur else max(0.16, 0.8 - 0.022 * (k - cur))
                arc(img, RCX, RCY, r, a0 + g, a0 + 6.28318 - g, hue(k * 0.031, 0.72, v), 11 if k == cur else 7)
            for q in fly:                                               # a broken ring puffs outwards and fades
                q[2] -= 0.09
                if q[2] > 0:
                    a0 = ang[q[0]] + 0.75 * t
                    arc(img, RCX, RCY, q[1] + 60 * (1 - q[2]), a0 + 0.5, a0 + 5.78, hue(q[0] * 0.031, 0.3, q[2]), max(1, int(12 * q[2])))
            fly = [q for q in fly if q[2] > 0]
            lab = left[cur]
            if bump > 0.05:
                z = 1 + 0.18 * bump
                lab = (cv2.resize(lab[0], None, fx=z, fy=z), cv2.resize(lab[1], None, fx=z, fy=z)[..., None])
                bump *= 0.82
            stamp(img, lab, RCX, RCY)
            col = hue(0.14 + cur * 0.031, 0.35)
            tr.step(img, x, y, RBR, col)
            if cur == RINGS and not burst:
                burst = True
                sp.burst(x, y, 220, None, 1200, 1.6)
            sp.draw(img)
            ball(img, x, y, RBR, col)
            cv2.rectangle(img, (0, 0), (W, 480), BG, -1)               # a clear strip so the words are easy to read
            if cur < RINGS:
                stamp(img, t1, W / 2, 180)
                stamp(img, t2, W / 2, 280)
            else:
                stamp(img, won, W / 2, 230)
            stamp(img, clock[max(0, int(math.ceil((CLOCK - (t if end > t else end)) * 10 - 1e-6)))], W / 2, 405)
            yield img
    encode(frames(), mix, a.out)


# ------------------------------------------------------------------ 4. duplicating balls in a 3D glass sphere

SBR, FULL, AGAIN = 0.088, 500, 1.15                                     # ball size (sphere = 1), how many, rest time


def sim_sphere(seed, longest=45.0):
    from scipy.spatial import cKDTree
    g = np.random.default_rng(seed)
    P = np.array([[-0.62, 0.25, 0.1], [0.62, 0.3, -0.1]]) + g.uniform(-0.05, 0.05, (2, 3))
    V = np.array([[1.1, 0.35, -0.15], [-1.1, 0.3, 0.15]])
    col, rest, born = [0.0, 0.55], np.zeros(2), [-9.0, -9.0]
    t, dt, fr, ev, boom = 0.0, 1.0 / FPS / 4, [], [], None
    while t < longest and (boom is None or t < boom + 2.8):
        for _ in range(4):
            t += dt
            V[:, 1] -= 1.5 * dt
            P += V * dt
            if boom is not None:
                continue
            d = np.linalg.norm(P, axis=1)
            o = np.where(d > 1 - SBR)[0]
            if len(o):
                n = P[o] / d[o, None]
                vn = (V[o] * n).sum(1)
                hit = vn > 0
                V[o[hit]] -= 2 * vn[hit, None] * n[hit]
                P[o] = n * (1 - SBR)
                if len(P) < 12:
                    ev += [(t, "wall", len(P))] * int(hit.sum() > 0)
            new = []
            for i, j in cKDTree(P).query_pairs(2 * SBR):
                n = P[j] - P[i]
                dist = np.linalg.norm(n) or 1e-6
                n = n / dist
                push = n * (2 * SBR - dist) / 2
                P[i] -= push
                P[j] += push
                vn = (V[i] - V[j]) @ n
                if vn <= 0:
                    continue
                V[i] -= vn * n
                V[j] += vn * n
                if rest[i] <= t and rest[j] <= t and len(P) + len(new) < FULL:
                    side = np.cross(n, g.normal(0, 1, 3))
                    side /= np.linalg.norm(side) or 1
                    c = (P[i] + P[j]) / 2 + side * SBR * 1.6
                    if np.linalg.norm(c) > 1 - SBR:
                        c = (P[i] + P[j]) / 2 - side * SBR * 1.6
                        side = -side
                    new.append((c, side * 1.2, (col[i] + 0.17) % 1))
                    rest[i] = rest[j] = t + AGAIN * g.uniform(0.8, 1.2)
            for c, v, h in new:
                P, V = np.vstack([P, c]), np.vstack([V, v])
                rest = np.append(rest, t + AGAIN * g.uniform(0.8, 1.2))
                col.append(h)
                born.append(t)
                ev.append((t, "dup", len(P)))
            sp = np.linalg.norm(V, axis=1)
            V *= (np.clip(sp, 0.9, 2.3) / np.maximum(sp, 1e-6))[:, None]
            if len(P) >= FULL:
                boom = t + 0.0
                V = P / np.linalg.norm(P, axis=1)[:, None] * g.uniform(1.5, 4.5, (len(P), 1)) + g.normal(0, 0.4, P.shape)
                V[:, 1] += 1.0
        fr.append((t, P.astype(np.float32).copy(), len(P)))
    return fr, ev, boom, col, born


def sphere(a):
    for seed in range(a.seed, a.seed + 200):
        fr, ev, boom, col, born = sim_sphere(seed)
        first = next((e[0] for e in ev if e[1] == "dup"), 99)
        hits = [0.0] + [e[0] for e in ev if e[1] == "dup"]
        if boom and 22 < boom < 34 and max(b - c for b, c in zip(hits[1:], hits)) < 2.6:     # never a dull wait
            break
    else:
        raise SystemExit("no good run found")
    dur = len(fr) / FPS
    print("seed %d: first hit %.1f s, %d balls at %.1f s, %.1f s" % (seed, first, FULL, boom, dur), flush=True)
    mix = Mix(dur)
    mix.add(0.0, say("These balls duplicate every time they touch!"), 0.8, True)
    mix.add(boom + 0.8, say("Five hundred balls!"), 0.8, True)
    last = -1.0
    for t, kind, n in ev:
        if kind == "wall":
            mix.add(t, tone([scale(2)], 0.25, 18), 0.06)
        elif t - last > 0.035:
            last = t
            k = min(15, int(math.log2(n) * 1.8))
            mix.add(t, pitch(tone([scale(k)], 0.4, 13), 1 + 0.02 * (n % 5)), 0.2 if n < 40 else 0.11)
    mix.add(boom, noise(1.4, 4, 10), 0.4)
    mix.add(boom, tone([48, 70], 1.0, 5), 0.4)
    mix.add(boom, noise(0.8, 9, 1, 2), 0.12)                             # glass
    for k in range(7):
        mix.add(boom + 0.07 * k, tone([scale(7 + k)], 1.4, 4), 0.12)

    CXS, CYS, CAM, F = 540.0, 1010.0, 4.2, 455.0 * math.sqrt(4.2 ** 2 - 1)
    yy, xx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32)
    rho = np.hypot(xx * 2 - CXS, yy * 2 - CYS) / 455.0
    rim = np.where(rho < 1, 0.10 + 0.55 * np.clip(rho, 0, 1) ** 9, 0.42 * np.exp(-(rho - 1) * 16))
    glass = cv2.resize((rim[..., None] * np.array((235, 170, 110), np.float32)).astype(np.uint8), (W, H))
    shine = np.exp(-(((xx * 2 - 385) * 0.8 + (yy * 2 - 720) * 0.6) / 95) ** 2 - ((-(xx * 2 - 385) * 0.6 + (yy * 2 - 720) * 0.8) / 34) ** 2)
    shine = cv2.resize((shine[..., None] * np.array((120, 115, 110), np.float32)).astype(np.uint8), (W, H))
    cache = {}

    def sprite(r, h, q):
        """A lit 3D ball: r pixels, colour h (0..23), depth shade q (0 far .. 7 near) -> premultiplied BGR, 255 - alpha."""
        if (r, h, q) not in cache:
            v, u = np.mgrid[-r - 1:r + 2, -r - 1:r + 2].astype(np.float32) / r
            d2 = u * u + v * v
            z = np.sqrt(np.clip(1 - d2, 0, 1))
            lam = np.clip(-0.48 * u - 0.62 * v + 0.62 * z, 0, 1)
            spec = np.clip(-0.36 * u - 0.46 * v + 0.81 * z, 0, 1) ** 40
            c = np.array(hue(h / 24, 0.72), np.float32)
            rgb = c * (0.30 + 0.80 * lam + 0.18 * (1 - z) ** 3)[..., None] + 235 * spec[..., None]
            k = 0.42 + 0.58 * q / 7
            rgb = np.clip(rgb, 0, 255) * k + np.array(BG, np.float32) * (1 - k)
            al = np.clip((1 - np.sqrt(d2)) * r + 0.5, 0, 1)[..., None]
            cache[(r, h, q)] = ((rgb * al).astype(np.uint8), (255 - al * 255).astype(np.uint16))
        return cache[(r, h, q)]

    circ = np.linspace(0, 6.28318, 73)
    wires = [np.stack([np.cos(circ) * math.cos(m), np.sin(circ), np.cos(circ) * math.sin(m)], 1) for m in np.arange(6) * math.pi / 6]
    wires += [np.stack([np.cos(circ) * math.cos(b), np.full(73, math.sin(b)), np.sin(circ) * math.cos(b)], 1) for b in (-0.9, -0.45, 0, 0.45, 0.9)]
    t1, t2 = label("BALLS DUPLICATE", 90, WHITE), label("every time they touch", 66, hue(0.14))
    w1, w2 = label("%d BALLS!" % FULL, 124, hue(0.36)), label("the sphere exploded", 60, WHITE)

    def frames():
        sp, rng, shake, burst, nums = Sparks(), random.Random(2), 0.0, False, {}
        for t, P, n in fr:
            yaw, tilt = 0.32 * t, 0.26 + 0.08 * math.sin(t * 0.5)
            cy, sy, ct, st = math.cos(yaw), math.sin(yaw), math.cos(tilt), math.sin(tilt)
            M = np.array([[cy, 0, sy], [sy * st, ct, -cy * st], [-sy * ct, st, cy * ct]], np.float32)
            img = np.full((H, W, 3), BG, np.uint8)
            front = None
            if t < boom:
                cv2.add(img, glass, img)
                front = shine.copy()
                for w in wires:
                    q = w @ M.T
                    s = F / (CAM - q[:, 2])
                    xy = (np.stack([CXS + q[:, 0] * s, CYS - q[:, 1] * s], 1) * 16).astype(np.int32)
                    for lay, c, mask in ((img, (92, 66, 52), q[:, 2] < 0.05), (front, (70, 56, 46), q[:, 2] > -0.05)):
                        for run in np.split(np.arange(73), np.where(np.diff(mask.astype(int)))[0] + 1):
                            if mask[run[0]] and len(run) > 1:
                                cv2.polylines(lay, [xy[run]], False, c, 3, cv2.LINE_AA, 4)
            q = P @ M.T
            dep = CAM - q[:, 2]
            for i in np.argsort(-dep):
                if dep[i] < 1.0:
                    continue
                s = F / dep[i]
                grow = min(1.0, 0.35 + (t - born[i]) / 0.16)
                r = max(3, int(round(SBR * s * grow)))
                x, y = int(CXS + q[i, 0] * s), int(CYS - q[i, 1] * s)
                x0, y0 = x - r - 1, y - r - 1
                m = 2 * r + 3
                if x0 >= W or y0 >= H or x0 + m <= 0 or y0 + m <= 0:
                    continue
                rgb, inv = sprite(r, int(col[i] * 24) % 24, int(np.clip((q[i, 2] + 1) * 3.99, 0, 7)))
                u0, v0, u1, v1 = max(0, -x0), max(0, -y0), min(m, W - x0), min(m, H - y0)
                roi = img[y0 + v0:y0 + v1, x0 + u0:x0 + u1]
                roi[:] = (roi * inv[v0:v1, u0:u1] // 255).astype(np.uint8) + rgb[v0:v1, u0:u1]
                if n < 120 and 0 <= t - born[i] < 0.13:                  # a white flash where a new ball appears
                    k = (t - born[i]) / 0.13
                    circle(img, x, y, r * (1.1 + 1.5 * k), WHITE, max(1, int(9 * (1 - k))))
            if front is not None:
                cv2.add(img, front, img)
            if t >= boom and not burst:
                burst, shake = True, 34.0
                for k in range(170):
                    an = rng.uniform(0, 6.283)
                    sp.burst(CXS + 455 * math.cos(an), CYS + 455 * math.sin(an), 1, (250, 225, 200), 1300, 1.3, 12)
            sp.draw(img)
            if burst and t - boom < 0.25:
                img = cv2.addWeighted(img, 1, np.full_like(img, 255), 0.75 * (1 - (t - boom) / 0.25), 0)
            if shake > 0.6:
                img = cv2.warpAffine(img, np.float32([[1, 0, rng.uniform(-shake, shake)], [0, 1, rng.uniform(-shake, shake)]]),
                                     (W, H), borderValue=BG)
                shake *= 0.88
            if t < boom:
                stamp(img, t1, W / 2, 240)
                stamp(img, t2, W / 2, 335)
                if n not in nums:
                    nums[n] = label(str(n), 130, WHITE)
                stamp(img, nums[n], W / 2, 455)
            else:
                img[170:440] = img[170:440] // 5 * 2                      # darker behind the words
                stamp(img, w1, W / 2, 260)
                stamp(img, w2, W / 2, 375)
            yield img
    encode(frames(), mix, a.out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["plinko", "breakout", "rings", "sphere"])
    ap.add_argument("out")
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    dict(plinko=plinko, breakout=breakout, rings=rings, sphere=sphere)[args.kind](args)
