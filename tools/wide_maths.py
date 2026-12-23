"""Long widescreen videos (1920x1080) in the bright maths and history look: the Maths style of short_kit.py on its side.

Import this BEFORE newton_leibniz, kepler_wine or archimedes_pi, because it tells the shared drawing tools how wide the page is.
A video is a class Film(WideMaths), as in short_kit.py. Scenes may also start on a word: ("line:word", seconds, scene).
Words sit at y = 985, so keep anything important above y = 910.
"""
import os
import subprocess

import numpy as np
import skia
from PIL import Image, ImageDraw

import pendulum_video as V

W, H = 1920, 1080
V.W, V.H, V.MID, V.CAPY = W, H, 960, 990                          # the drawing tools read these
import short_kit as K  # noqa: E402


class WideMaths(K.Maths):
    CAPTION_SIZE, LETTERS = 62, 30
    CRF, RATE = 21, 10

    def __init__(self):
        real = self.SCENES
        self.SCENES = [(self.SCRIPT[0][0], 0, real[0][2])]
        super().__init__()
        self.SCENES = real
        begin = [max(0.0, self.when(i) + d) if k else 0.0 for k, (i, d, _) in enumerate(real)]
        for k in range(1, len(begin)):
            if begin[k] <= begin[k - 1]:
                raise SystemExit("scene %s starts before the one in front of it" % (real[k],))
        self.cuts = list(zip(begin, begin[1:] + [self.dur], [s for _, _, s in real]))
        self.chunks = []
        for ws in self.words:                                     # a phrase at a time: the page is wide
            cur = []
            for w in ws:
                if cur and len(" ".join(q[0] for q in cur + [w])) > self.LETTERS:
                    self.chunks.append(cur)
                    cur = []
                cur.append(w)
                if w[0][-1] in ".?!" or (w[0][-1] == "," and len(" ".join(q[0] for q in cur)) > 12):
                    self.chunks.append(cur)
                    cur = []
            if cur:
                self.chunks.append(cur)

    def part(self, job):
        a, b, path = job
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(self.FPS), "-i", "-", "-c:v", "libx264",
                              "-threads", "1", "-preset", "veryfast", "-crf", str(self.CRF), "-maxrate", "%dM" % self.RATE, "-bufsize", "%dM" % (2 * self.RATE), "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
        for k in range(a, b):
            p.stdin.write(self.picture(k / self.FPS).tobytes())
        p.stdin.close()
        if p.wait():
            raise RuntimeError("ffmpeg failed")

    def tiles(self, shots, out, cols=5, w=400, h=225):
        page = Image.new("RGB", (cols * w, -(-len(shots) // cols) * (h + 20)), (20, 20, 24))
        d = ImageDraw.Draw(page)
        for k, (t, name) in enumerate(shots):
            x, y = k % cols * w, k // cols * (h + 20)
            page.paste(Image.fromarray(self.picture(t)).resize((w - 4, h)), (x, y + 18))
            d.text((x + 3, y + 3), "%.1f  %s" % (t, name), fill=(255, 220, 120))
        page.save(out, quality=88)

    def sheet(self, out):
        """Small pictures of every line, one third and nearly all of the way through, and of the long silences. A sheet for each chapter
        (the letter each line id starts with): out-a.jpg, out-b.jpg ..."""
        chapters = {}
        for i, _, gap, _ in self.lines:
            s = chapters.setdefault(i[0], [])
            s += [(K.V.lerp(self.S[i], self.E[i], f), "%s %d%%" % (i, 100 * f)) for f in (0.15, 0.55, 0.97)]
            if gap > 2:
                s += [(self.E[i] + gap * f, "%s silence %d%%" % (i, 100 * f)) for f in (0.3, 0.6, 0.95)]
        for ch, s in chapters.items():
            self.tiles(s, "%s-%s.jpg" % (os.path.splitext(out)[0], ch))
