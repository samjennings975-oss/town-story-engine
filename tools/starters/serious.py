"""STARTER: a serious, academic maths Short with no people. Copy it to tools/<name>.py, then change the words and scenes.

This one is a tiny complete video: a square wave built out of sines. How to run it: see tools/short_kit.py.
Calculate everything that is drawn, check formulas by adding them up numerically, and write the sources here.
"""
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import short_kit as K
from piston_function import AMB, GREY, ICE, MID, PI, ROSE, WHITE, ease, lerp

X = np.linspace(-PI, PI, 900)


def partial(n):
    """The first n sines of the square wave, n may be between two whole numbers."""
    return sum(min(1, n - k) * 4 / PI * np.sin((2 * k + 1) * X) / (2 * k + 1) for k in range(int(np.ceil(n))))


class Film(K.Serious):
    SCRIPT = [
        ("one", "This is a single sine wave.", 0.6),
        ("add", "Add another, three times faster and three times smaller.", 0.7),
        ("more", "Keep going, and the curves become a square.", 1.0),
        ("end", "Every corner you see is made of smooth waves.", 1.4),
    ]
    SCENES = [("one", 0, "wave")]
    THUMB = ("more:square+0.6", "Made of curves.", "Fourier series")

    def terms(self):
        n = 1 + ease(self.since("add", "another"), 0, 1.2)
        a, b = self.S["more"], self.at("more", "square") + 0.4
        return n + 23 * ease(self.now, a, b - a) ** 2

    def wave(self, ink, u, t):
        n, y0, h, half = self.terms(), 760, 230, 430
        ink.line([(MID - half - 20, y0), (MID + half + 20, y0)], GREY, 2.5, 0.7, 0)
        ink.line([(MID, y0 - 340), (MID, y0 + 340)], GREY, 2.5, 0.7, 0)
        for k in range(1, min(4, int(np.ceil(n)))):               # the next few waves, faint
            ink.line(np.stack([MID + X / PI * half, y0 - h * 4 / PI * np.sin((2 * k + 1) * X) / (2 * k + 1)], -1), ROSE, 2.5, 0.45 * min(1, n - k), 0.3)
        shown = max(2, int(len(X) * ease(t, -0.6, 1.4)))
        ink.line(np.stack([MID + X / PI * half, y0 - h * partial(n)], -1)[:shown], ICE, 6, 1, 0.9)
        ink.tex(r"\frac{4}{\pi}\left(\sin x+\frac{\sin 3x}{3}+\frac{\sin 5x}{5}+\cdots\right)", MID, 1240, 78, WHITE, 1,
                lerp(0.33, 1, ease(self.since("add"), 0, 2.5)), tint={"x": AMB})
        ink.text("%d wave%s" % (round(n), "" if round(n) == 1 else "s"), MID, 330, 58, AMB)


if __name__ == "__main__":
    Film.main()
