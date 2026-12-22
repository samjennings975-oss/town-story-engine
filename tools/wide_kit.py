"""Long widescreen videos (1920x1080) in the serious academic look: the Serious style of short_kit.py, turned on its side.

A video is a class Film(Wide). SCRIPT, sounds() and the rest work as in short_kit.py. SCENES may be a property that uses
self.S and self.E. Keep drawings above y = 940: the words sit under that. Heavy simulation results belong in a module level
dictionary, filled before the drawing starts, because a class member would be copied to every process again and again.
"""
import os
import subprocess
from itertools import combinations

import numpy as np
import skia
from PIL import Image, ImageDraw

import piston_function as A
import short_kit as K

W, H = 1920, 1080
MID, CAPY = 960, 1010
A.W, A.H, A.MID = W, H, MID                                       # the drawing tools read these


class Wide(K.Serious):
    LETTERS, CAPTION = 54, 46

    def __init__(self):
        K.Short.__init__(self)
        self.chunks = []
        for ws in self.words:
            cur = []
            for w in ws:
                cur.append(w)
                if w[0][-1] in ".?!" or (w[0][-1] == "," and len(" ".join(q[0] for q in cur)) > 30):
                    self.chunks += self.split(cur)
                    cur = []
            if cur:
                self.chunks += self.split(cur)

    def split(self, ws):
        size = lambda q: len(" ".join(w[0] for w in q))
        n = -(-size(ws) // self.LETTERS)
        best = min(((max(size(ws[i:j]) for i, j in zip((0,) + c, c + (len(ws),))), c) for c in combinations(range(1, len(ws)), n - 1)))[1]
        return [ws[i:j] for i, j in zip((0,) + best, best + (len(ws),))]

    def frame(self, t, words=True):
        if not hasattr(self, "ink"):
            self.ink = A.Ink()
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            r = np.hypot((xx - MID) / 1300, (yy - 480) / 800)
            v = (1.5 - 0.95 * np.clip(r, 0, 1) ** 1.2)[..., None] * A.arr(A.BG) + np.random.default_rng(1).uniform(-0.9, 0.9, (H, W, 1))
            self.ink.bg = A.image(np.clip(v, 0, 255))
        ink = super().frame(t, False)
        if words:
            self.words_on(ink, t)
        return ink

    def words_on(self, ink, t):
        cur = None
        for k, ch in enumerate(self.chunks):
            nxt = self.chunks[k + 1][0][1] if k + 1 < len(self.chunks) else 1e9
            if ch[0][1] - 0.06 <= t < min(nxt - 0.06, ch[-1][2] + 0.6):
                cur = ch
        if not cur:
            return
        f = A.serif(self.CAPTION)
        ws, gap = [w[0] for w in cur], f.measureText(" ")
        wid = [f.measureText(w.replace("é", "e")) for w in ws]
        x = MID - (sum(wid) + gap * (len(ws) - 1)) / 2
        for w, wd, q in zip(ws, wid, cur):
            acc, w = [i for i, ch in enumerate(w) if ch == "é"], w.replace("é", "e")
            ink.c.drawString(w, x, CAPY + 15, f, A.pen(A.BG, 12, 0.85))
            ink.c.drawString(w, x, CAPY + 15, f, A.fill(A.WHITE, 0.45 + 0.55 * A.ease(t, q[1] - 0.08, 0.14)))
            for i in acc:                                         # this typeface has no letter with an accent on it
                e = x + f.measureText(w[:i]) + f.measureText("e") / 2 - f.measureText("\u02ca") / 2
                ink.c.drawString("\u02ca", e, CAPY + 15, f, A.fill(A.WHITE, 0.45 + 0.55 * A.ease(t, q[1] - 0.08, 0.14)))
            x += wd + gap

    def part(self, job):
        a, b, path = job
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(self.FPS), "-i", "-", "-c:v", "libx264",
                              "-threads", "1", "-preset", "veryfast", "-crf", str(self.CRF), "-maxrate", "%dM" % self.RATE, "-bufsize", "%dM" % (2 * self.RATE), "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
        for k in range(a, b):
            p.stdin.write(self.picture(k / self.FPS).tobytes())
        p.stdin.close()
        if p.wait():
            raise RuntimeError("ffmpeg failed")

    def sheet(self, out):
        """Small pictures of the middle of every line and of the silence after it."""
        shots = []
        for i, _, gap, _ in self.lines:
            shots.append(((self.S[i] + self.E[i]) / 2, i))
            shots.append((self.E[i] + min(gap / 2, gap - 0.1), i + " after"))
        cols, w, h = 6, 400, 225
        page = Image.new("RGB", (cols * w, -(-len(shots) // cols) * (h + 20)), (20, 20, 24))
        d = ImageDraw.Draw(page)
        for k, (t, name) in enumerate(shots):
            x, y = k % cols * w, k // cols * (h + 20)
            page.paste(Image.fromarray(self.picture(t)).resize((w - 4, h)), (x, y + 18))
            d.text((x + 3, y + 3), "%.1f  %s" % (t, name), fill=(255, 220, 120))
        page.save(out, quality=88)
