"""STARTER: a 2D "In this town" horror Short. Copy it to tools/<name>.py, then change the words, scenes and sounds.

This one is a tiny complete scene with the places and people from Don't Wave Back. How to run it: see tools/short_kit.py.
What made that one work: silence before every scare, one scare that is quiet, and a last line that changes the first shot.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import dont_wave_back as D
import short_kit as K
from pendulum_video import ease, lerp


class Film(K.Horror):
    SCRIPT = [
        ("town", "In this town, you never count the streetlights.", 0.7),
        ("six", "There are supposed to be six.", 0.8),
        ("seven", "Tonight, I counted seven.", 2.4),
        ("end", "And one of them was breathing.", 1.6),
    ]
    SCENES = [("town", 0, "street"), ("six", -0.2, "room"), ("seven", -0.2, "street"), ("end", -0.6, "close")]
    QUIET = [("seven:seven+0.4", "end+1.2")]                      # the music stops before the scare
    THUMB = ("end+1", "DON'T", "COUNT THEM")

    def street(self, c, u, t):
        with D.cam(c, lerp(540, 590, u), 900, lerp(1.05, 1.3, ease(u, 0, 1)), self.now):
            c.drawImage(D.pic("on", D.night_street(True)), 0, 0)
            if self.now > self.S["seven"] - 0.2:                   # the second time, someone is there
                with D.light(0.5, 0.55, 0.7):
                    D.tall_man(c, 480, 1190, 0.42, None, t=self.now)

    def room(self, c, u, t):
        with D.cam(c, 540, 860, lerp(1.03, 1.12, u), self.now), D.light(*D.NIGHT):
            c.drawImage(D.pic("room", D.noah_room), 0, 0)
            D.kid(c, 540, 1420, 1.6, "noah", (12, 6), (12, 6), self.now, legs=False, mood="ok", look=0.4)

    def close(self, c, u, t):
        with D.cam(c, 540, 760, lerp(1.1, 1.35, ease(u, 0, 1)), self.now, 6 * max(0, 1 - t * 2)):
            D.glow(c, 540, 620, 640, 0xFFD98A, 0.5)
            D.tall_man(c, 540, 2350, 1.9, None, t=self.now, eyes=ease(t, 0.5, 0.6), smile=ease(t, 1.2, 0.8), rim=0xF0C468)

    def sounds(self, m):
        m.sfx("town", "amb_night", 0.08)
        m.riser("seven:seven+0.3", "end-0.6", 0.12)
        m.scare("end-0.6", 0.45)
        for i in range(3):
            m.heart(self.S["end"] + 0.4 + 0.9 * i)


if __name__ == "__main__":
    Film.main()
