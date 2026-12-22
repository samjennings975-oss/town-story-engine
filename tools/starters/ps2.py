"""STARTER: a 2D story Short in the PS2 look. Copy it to tools/<name>.py, then change the words, scenes and sounds.

This one is a tiny complete story with people and places from the two finished ones. How to run it: see tools/short_kit.py.
No logos, sounds, button signs or designs from real games.
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import invisible_button as I
import memory_card as M
import short_kit as K
from ps2_look import ease, lerp


class Film(K.PS2):
    SCRIPT = [                                                    # (id, words, pause after it, who speaks: "" is the narrator)
        ("found", "Max found a save point in the park.", 0.4),
        ("touch", "He touched it, and everyone froze.", 0.6),
        ("huh", "Hello?", 0.7, "MAX"),
        ("end", "They've been waiting for player one ever since.", 1.2),
    ]
    SCENES = [("found", 0, "park"), ("touch", -0.1, "glow"), ("huh", -0.1, "face"), ("end", -0.1, "crowd")]
    HUD = [("found", "MAX", 1.0, "DAY 1"), ("end", "MAX", 0.2, "DAY 366")]
    BANNERS = [("found+0.5", 1.5, "MISSION 1", "SAVE THE GAME", "new"), ("touch:froze+0.2", 1.0, "GAME", "PAUSED", "bad")]
    TEARS = [("touch:froze", 0.3)]
    NO_HUD = ("face",)
    THUMB = ("huh+0.4", "DON'T", "TOUCH IT")

    def park(self, c, u, t):
        with I.cam(c, 260, 330, lerp(1.0, 1.15, ease(u))):
            I.put(c, M.park("day"), 0, 0, 520, 760)
            M.save_point(c, 350, 500, 1.0, self.now)
            x = lerp(120, 265, ease(u))
            I.shadow(c, x, 542, 30)
            I.show(c, M.mx(arms=None, walk=t * 1.8), x, 540, 1.2, 0.9, "smile", **I.DAY)

    def glow(self, c, u, t):
        with I.cam(c, 260, 320, lerp(1.1, 1.3, ease(u)), 2 * u, t):
            I.put(c, M.park("day"), 0, 0, 520, 760)
            M.save_point(c, 330, 500, 1.3, self.now)
            I.show(c, M.mx(arms=((0.1, 0.2, 0.3), (1.5, 0.3, 0.2))), 235, 540, 1.35, 0.5, "smile", **I.DAY)

    def face(self, c, u, t):
        with I.cam(c, 260, 300, lerp(1.0, 1.12, u)):
            I.put(c, M.park("night"), -130, -160, 780, 1140)
            I.show(c, M.mx(breath=math.sin(t * 5), yaw=0.4 * math.sin(t * 3)), 260, 800, 2.7, 0, "scared", **M.NIGHT)
            I.corners(c, 0.7, (260, 300), 330)

    def crowd(self, c, u, t):
        with I.cam(c, 260, 330, lerp(1.25, 1.0, ease(u))):
            I.put(c, M.park("night"), 0, 0, 520, 760)
            for x, y, who in ((165, 500, "ellie"), (355, 500, "ben"), (215, 540, "mum"), (305, 540, "guard")):
                I.shadow(c, x, y + 2, 28)
                I.show(c, I.body(who), x, y, 1.15, 0, "calm", **M.NIGHT)
            I.corners(c, 0.7, (260, 330), 360)

    def sounds(self, m):
        super().sounds(m)                                         # the jingles for the banners
        for i in range(4):
            m.sfx(0.3 + 0.45 * i, "step_grass_%d" % i, 0.2)
        m.sfx("touch:touched", "ui_confirm_1", 0.3)
        m.thud("touch:froze")


if __name__ == "__main__":
    Film.main()
