"""Satisfying "will a ball escape?" Shorts: balls bounce in a ring with a moving gap. Run out of time = turn to stone.

    python tools/ball_escape.py out.mp4                      1080x1920, 60 fps, about 30 s
    python tools/ball_escape.py out.mp4 --secs 3 --ball 9 --seed 1 --title "3 seconds to escape" --sub "or turn to stone"

Every bounce is worked out by real physics. The program tries different starting throws (--seed is where it begins)
until one makes a good video: ball number --ball is the first to get out. Needs only numpy, opencv, pillow, ffmpeg.
"""
import argparse
import colorsys
import math
import os
import random
import subprocess
import tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, SUB = 1080, 1920, 60, 8
CX, CY, R, BR = 540.0, 1010.0, 430.0, 36.0
GRAV, GAP, SPIN = 1500.0, 0.235, 0.85          # px/s2, half the gap (radians), ring turn speed (radians/s)
TAIL = 2.2                                     # seconds after the escape
BG = (30, 14, 16)                              # BGR


def simulate(seed, secs, want):
    """Frames [(ball no, x, y, seconds left, gap angle)], events [(t, kind, x, y, speed)]; None = not a good video."""
    rng = random.Random(seed)
    stones, frames, ev = [], [], []
    ang, t, dt = rng.uniform(0, 6.283), 0.0, 1.0 / FPS / SUB
    for n in range(1, want + 1):
        x, y = CX + rng.uniform(-60, 60), CY - 190.0
        if any(math.hypot(x - a, y - b) < 2 * BR + 4 for a, b in stones):
            return None
        a = rng.uniform(0, 6.283)
        vx, vy = 620 * math.cos(a), 620 * math.sin(a)
        ev.append((t, "spawn", x, y, 0))
        t0, out = t, False
        for f in range(int((secs + (TAIL if n == want else 0)) * FPS)):
            for _ in range(SUB):
                vy += GRAV * dt
                x, y = x + vx * dt, y + vy * dt
                ang += SPIN * dt
                t += dt
                if out:
                    continue
                dx, dy = x - CX, y - CY
                d = math.hypot(dx, dy)
                if d > R - BR:
                    off = (math.atan2(dy, dx) - ang + math.pi) % (2 * math.pi) - math.pi
                    if abs(off) < GAP - BR / R * 0.8:
                        if d > R + BR:
                            out = True
                            ev.append((t, "escape", x, y, 0))
                    else:
                        nx, ny = dx / d, dy / d
                        vn = vx * nx + vy * ny
                        if vn > 0:
                            vx, vy = vx - 2 * vn * nx, vy - 2 * vn * ny
                            s = math.hypot(vx, vy)
                            k = min(max(s, 900.0), 1500.0) / s       # stays lively, never too fast to follow
                            vx, vy = vx * k, vy * k
                            ev.append((t, "bounce", x + nx * BR, y + ny * BR, vn))
                        x, y = CX + nx * (R - BR), CY + ny * (R - BR)
                for a, b in stones:
                    dx, dy = x - a, y - b
                    d = math.hypot(dx, dy)
                    if d < 2 * BR:
                        nx, ny = dx / d, dy / d
                        vn = vx * nx + vy * ny
                        if vn < 0:
                            vx, vy = vx - 2 * vn * nx, vy - 2 * vn * ny
                            ev.append((t, "bounce", a + nx * BR, b + ny * BR, -vn))
                        x, y = a + nx * 2 * BR, b + ny * 2 * BR
            frames.append((n, x, y, max(0.0, secs - (t - t0)), ang))
            if out and n < want:
                return None
            if n == want and not out and t - t0 >= secs:
                return None
            if out and t - ev[-1][0] >= TAIL:
                return frames, ev
        if n < want:
            if math.hypot(x - CX, y - CY) > R - BR + 1:       # half way through the gap: not a clean stone
                return None
            stones.append((x, y))
            ev.append((t, "stone", x, y, 0))
    return None


def sound(ev, dur, path):
    import wave
    sr = 44100
    out = np.zeros(int((dur + 1.5) * sr), np.float32)

    def add(t, freqs, length, gain, decay):
        n = int(length * sr)
        tt = np.arange(n) / sr
        s = sum(np.sin(2 * np.pi * f * tt) * np.exp(-decay * k * tt) / k for f in freqs for k in (1, 2, 4)) * gain
        s[:60] *= np.linspace(0, 1, 60)
        i = int(t * sr)
        s = s[:len(out) - i]
        out[i:i + len(s)] += s.astype(np.float32)

    scale, step, last = [0, 2, 4, 7, 9], 0, -1.0
    note = lambda k: 261.63 * 2 ** ((scale[k % 5] + 12 * (k // 5)) / 12)  # noqa: E731
    for t, kind, _x, _y, v in ev:
        if kind == "spawn":
            step = 0
        elif kind == "bounce" and t - last > 0.045:
            add(t, [note(min(step, 14))], 0.7, 0.13 + 0.10 * min(1.0, v / 1400), 7)      # climbs with every bounce
            step, last = step + 1, t
        elif kind == "stone":
            add(t, [82, 123], 0.5, 0.28, 11)
        elif kind == "escape":
            for k, s in enumerate((5, 7, 9, 10, 12, 14)):
                add(t + 0.07 * k, [note(s)], 1.6, 0.2, 3)
    out = np.tanh(out[:int(dur * sr)] * 1.6) * 0.85
    out[-4000:] *= np.linspace(1, 0, 4000)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((out * 32767).astype("<i2").tobytes())


def label(text, size, color):
    """Text as (premultiplied BGR, inverse alpha) so stamping it on a frame is cheap."""
    font = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf"), size)
    x0, y0, x1, y1 = font.getbbox(text)
    im = Image.new("L", (x1 - x0 + 8, y1 - y0 + 8))
    ImageDraw.Draw(im).text((4 - x0, 4 - y0), text, font=font, fill=255)
    a = np.asarray(im).astype(np.uint16)[..., None]
    return (a * np.array(color, np.uint16) // 255).astype(np.uint8), (255 - a)


def stamp(img, lab, cx, cy):
    rgb, inv = lab
    h, w = rgb.shape[:2]
    y, x = int(cy - h / 2), int(cx - w / 2)
    roi = img[y:y + h, x:x + w]
    roi[:] = (roi * inv // 255).astype(np.uint8) + rgb


def hue(h, s=0.75, v=1.0):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return int(b * 255), int(g * 255), int(r * 255)


def circle(img, x, y, r, c, th=-1):
    cv2.circle(img, (int(x * 16), int(y * 16)), int(r * 16), c, th, cv2.LINE_AA, 4)


def draw(frames, ev, a, tmp):
    silent = os.path.join(tmp, "v.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H),
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt",
                           "yuv420p", silent], stdin=subprocess.PIPE)
    white, grey = (255, 255, 255), (175, 160, 165)
    title, sub = label(a.title, 74, white), label(a.sub, 50, grey)
    nums = {n: label("BALL %d" % n, 60, hue(n * 0.137)) for n in range(1, a.ball + 1)}
    clock = {k: label("%.1f" % (k / 10), 150, (74, 52, 56) if k > 10 else (70, 60, 190)) for k in range(int(a.secs * 10) + 1)}
    win = label("BALL %d ESCAPED!" % a.ball, 92, hue(a.ball * 0.137))
    trail = np.zeros((H // 2, W // 2, 3), np.uint8)
    rng, sparks, stones, flash = random.Random(5), [], [], 0.0
    i, cur, esc = 0, 0, None
    for fi, (n, x, y, left, ang) in enumerate(frames):
        t = (fi + 1) / FPS
        col = hue(n * 0.137)
        if n != cur:
            cur, trail[:] = n, 0
        while i < len(ev) and ev[i][0] <= t + 1e-6:
            _, kind, ex, ey, _v = ev[i]
            i += 1
            if kind == "stone":
                stones.append((ex, ey))
            if kind == "bounce":
                flash = 1.0
            if kind == "escape":
                esc = t
            for _ in range({"bounce": 9, "stone": 22, "escape": 160}.get(kind, 0)):
                an, sp = rng.uniform(0, 6.283), rng.uniform(80, 420) * (2.6 if kind == "escape" else 1)
                c = grey if kind == "stone" else hue(rng.random()) if kind == "escape" else col
                sparks.append([ex, ey, sp * math.cos(an), sp * math.sin(an), rng.uniform(0.3, 0.7) * (2 if kind == "escape" else 1), c])
        trail = cv2.subtract(cv2.convertScaleAbs(trail, alpha=0.94), (1, 1, 1, 0))   # -1: fades fully to black
        circle(trail, x / 2, y / 2, BR * 0.44, tuple(int(v * 0.62) for v in col))
        img = np.full((H, W, 3), BG, np.uint8)
        if esc is None:
            stamp(img, clock[int(math.ceil(left * 10 - 1e-6))], CX, CY)
        cv2.add(img, cv2.resize(trail, (W, H), interpolation=cv2.INTER_LINEAR), img)
        g = math.degrees(GAP)
        d0 = math.degrees(ang)
        segs, span = 60, (360 - 2 * g) / 60
        for k in range(segs):                                  # rainbow ring with a gap
            pts = cv2.ellipse2Poly((int(CX * 8), int(CY * 8)), (int((R + 7) * 8),) * 2, 0, int(d0 + g + k * span),
                                   int(math.ceil(d0 + g + (k + 1) * span)), 2)
            cv2.polylines(img, [pts * 2], False, hue(k / segs + t * 0.05, 0.75 - 0.35 * flash), int(12 + 8 * flash), cv2.LINE_AA, 4)
        flash *= 0.86
        for sx, sy in stones:
            circle(img, sx, sy, BR, (112, 100, 104))
            circle(img, sx, sy, BR - 5, (140, 128, 132))
            circle(img, sx - 9, sy - 9, 6, (118, 106, 110))
            circle(img, sx + 11, sy + 7, 8, (118, 106, 110))
        for p in sparks:
            p[0] += p[2] / FPS
            p[1] += p[3] / FPS
            p[3] += 700 / FPS
            p[4] -= 1 / FPS
            if p[4] > 0:
                circle(img, p[0], p[1], 2 + 9 * min(1, p[4]), p[5])
        sparks = [p for p in sparks if p[4] > 0]
        circle(img, x, y, BR, col)
        circle(img, x - 11, y - 12, 9, tuple(int(v + (255 - v) * 0.7) for v in col))
        if esc is None:
            stamp(img, title, CX, 330)
            stamp(img, sub, CX, 420)
            stamp(img, nums[n], CX, 1545)
        else:
            stamp(img, win, CX, 375)
        ff.stdin.write(img.tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")
    return silent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--secs", type=float, default=3.0, help="how long each ball gets")
    ap.add_argument("--ball", type=int, default=9, help="which ball finally gets out")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--title", default="3 seconds to escape")
    ap.add_argument("--sub", default="or turn to stone")
    a = ap.parse_args()
    for seed in range(a.seed, a.seed + 20000):
        r = simulate(seed, a.secs, a.ball)
        if r:
            break
    else:
        raise SystemExit("no good run found: try fewer balls (--ball) or another --seed")
    frames, ev = r
    dur = len(frames) / FPS
    print("seed %d: ball %d escapes, %.1f s, %d bounces" % (seed, a.ball, dur, sum(e[1] == "bounce" for e in ev)), flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "a.wav")
        sound(ev, dur, wav)
        v = draw(frames, ev, a, tmp)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart", a.out], check=True)
    print("done ->", a.out)


if __name__ == "__main__":
    main()
