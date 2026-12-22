"""STARTER: a 2D maths or history Short. Copy it to tools/<name>.py, then change the words, scenes and sounds.

This one is complete and short: why adding odd numbers always makes a square. How to run it: see tools/short_kit.py.
Work numbers out in code instead of typing them in, and write the sources for any history here.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import short_kit as K
from archimedes_pi import box
from newton_leibniz import eq, figure, floor
from pendulum_video import ARM, CREAM, MID, ease, lerp, pop, text


class Film(K.Maths):
    SCRIPT = [                                                    # (id, words, pause after it)
        ("hook", "Add up the odd numbers, and something strange happens.", 0.5),
        ("sums", "One. Four. Nine. Sixteen.", 0.6),
        ("why", "They're all perfect squares, and here is why.", 0.5),
        ("wrap", "Each odd number wraps around the last square, and makes the next one.", 0.8),
        ("end", "So how big is the hundredth one?", 1.2),
    ]
    SCENES = [("hook", 0, "sums"), ("why", -0.2, "squares"), ("end", -0.2, "ask")]
    THUMB = ("wrap:next+0.8", "ODD + ODD", "= SQUARE?!")

    def sums(self, c, u, t):
        said = ("one", "four", "nine", "sixteen")
        for n in range(1, 5):
            k = pop(self.now, 0.3 * n - 0.6, 0.35)             # something is on screen from the very first frame
            parts = [(("+" if i else "") + str(2 * i + 1), ARM[i]) for i in range(n)]
            eq(c, parts, 150, 200 + 230 * n, 105, 1, k, 0)
            eq(c, [("=" + str(n * n), CREAM)], 930, 200 + 230 * n, 120, 1, pop(self.since("sums", said[n - 1]), 0), 1)

    def squares(self, c, u, t):
        first, last = self.S["why"] - 0.1, self.at("wrap", "next") + 0.5
        size, n = 150, 5
        x0, y0 = MID - size * n / 2, 1120
        for i in range(n):                                        # layer i is the odd number 2i + 1
            for j in range(2 * i + 1):
                a, b = (i, j) if j <= i else (2 * i - j, i)
                k = pop(self.now, lerp(first, last, i / (n - 1)) + 0.03 * j, 0.3)
                box(c, x0 + size * (a + 0.5 - 0.47 * k), y0 - size * (b + 0.5 + 0.47 * k), size * 0.94 * k, size * 0.94 * k, ARM[i % 4], 16)
        done = sum(self.now > lerp(first, last, i / (n - 1)) + 0.15 for i in range(n))
        if done:
            eq(c, [("%d×%d=" % (done, done), CREAM), (str(done * done), ARM[0])], MID, 1270, 120)

    def ask(self, c, u, t):
        floor(c, 1180)
        figure(c, 250, 1180, 1.15, "newton", 60, 150, 0.4, "ok", t=self.now)
        text(c, "1 + 3 + 5 + ...", 640, 420, 100, ARM[1], ease(t, 0.1))
        text(c, "?", 690, 760, 420 * max(0.01, pop(self.since("end", "hundredth"), 0)), ARM[0], face="cap")

    def sounds(self, m):
        m.pops([0, 0, 0.3, 0.6])
        m.pops(["sums:" + w for w in ("one", "four", "nine", "sixteen")])
        m.pops([lerp(self.S["why"] - 0.1, self.at("wrap", "next") + 0.5, i / 4) for i in range(5)])
        m.whoosh("why-0.4")
        m.whoosh("end-0.4")
        m.thud("end:hundredth")


if __name__ == "__main__":
    Film.main()
