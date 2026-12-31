"""radio_room: the studio at the foot of the radio tower (saved set; metadata in radio_room.json).

The desk is on the left (surface "desk": put the microphone, clock and speaker on it), whoever talks stands on its right and
looks left. A big window looks out at the sky (LOOKS "window" sets its colour). Walls and ceiling are cutaways.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, cutaway, emit_mat, mat, plane, _noise_mat

X0, X1, Y0, Y1, H = -12.0, 13.0, -9.0, 10.0, 11.0


def build(rng, lk):
    plane("rr_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, _noise_mat("rr_floor", "#6b4a3c", "#5d3f33", scale=8.0, rough=0.6, bump=0.1))
    wall, foam, foam2 = mat("rr_wall", "#49506e", 0.85), mat("rr_foam", "#39405c", 0.95), mat("rr_foam2", "#2f3550", 0.95)
    dark, steel, trim = mat("rr_dark", "#22252f", 0.5), mat("rr_steel", "#aab4c2", 0.3), mat("rr_trim", "#d9c7a8", 0.6)
    wood = mat("rr_wood", "#9a6238", 0.5)
    k_ = lk.get("lights", 1.0)

    def group(name, center, size, p, n, extra=None):
        B = Batch(name)
        B.box((center[0], center[1], H / 2), (size[0], size[1], H), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        for i in range(9):                                                   # sound-proof squares
            for j in range(3):
                x = X0 + 1.5 + i * 2.7
                if -2.6 < x < 8.0 and j > 0:
                    continue
                B.box((x, Y0 + 0.2, 1.7 + j * 3.3), (2.4, 0.4, 3.0), foam if (i + j) % 2 else foam2)
        B.box((3.0, Y0 + 0.3, 6.6), (9.6, 0.4, 5.6), trim)                     # window
        B.box((3.0, Y0 + 0.5, 6.6), (8.8, 0.2, 4.8), emit_mat("rr_sky", lk.get("window", "#ffc48a"), 1.15))
        for i, h in enumerate((1.0, 1.7, 1.2, 2.0, 1.4, 0.9)):                 # the town far below
            B.box((-0.6 + i * 1.45, Y0 + 0.62, 4.2 + h / 2), (1.3, 0.1, h), emit_mat("rr_town%d" % (i % 2), ("#b9707e", "#a4617a")[i % 2], 0.8))
        B.box((3.0, Y0 + 0.7, 6.6), (0.25, 0.2, 4.8), trim)
        B.box((10.6, Y0 + 1.2, 4.0), (3.0, 2.2, 8.0), dark)                    # the transmitter: lights and dials
        for i in range(5):
            for j in range(3):
                c = ("#5bff8a", "#ffd23f", "#ff5d5d")[(i + j) % 3]
                B.box((9.7 + j * 0.9, Y0 + 2.35, 2.2 + i * 1.1), (0.35, 0.12, 0.35), emit_mat("rr_led" + c, c, 1.8))
    group("rr_back", (0.5, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    group("rr_front", (0.5, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))

    def left(B):
        for i in range(6):
            for j in range(3):
                B.box((X0 + 0.2, Y0 + 1.8 + i * 3.1, 1.7 + j * 3.3), (0.4, 2.8, 3.0), foam if (i + j) % 2 else foam2)
    group("rr_left", (X0 - 0.25, 0.5), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), left)
    group("rr_right", (X1 + 0.25, 0.5), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0))
    D = Batch("rr_desk")
    D.box((-5.7, -1.0, 2.82), (3.8, 7.8, 0.36), wood)
    for y in (-4.5, 2.5):
        D.box((-5.7, y, 1.35), (3.4, 0.4, 2.7), wood)
    D.box((-7.0, -1.2, 3.9), (1.2, 5.6, 1.8), dark)                           # mixing panel at the back of the desk
    for i in range(6):
        D.box((-6.36, -3.4 + i * 0.9, 4.3), (0.1, 0.5, 0.5), emit_mat("rr_dial", "#ffcf6e", 1.6))
        D.box((-6.36, -3.4 + i * 0.9, 3.5), (0.12, 0.25, 0.4), steel)
    D.build()
    C = Batch("rr_ceiling")
    C.box((0, 0, H + 0.2), (90, 80, 0.4), foam2)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((1.0, 3.0, H - 0.6), (8.0, 8.0), 900.0 * k_, "#ffe2bd", square=True)
    K.area_light((3.0, Y0 + 1.6, 6.6), (8.0, 4.5), 520.0, lk.get("window", "#ffc48a"), shadow=False, rot=(math.radians(90), 0, 0))
    S.point((-3.6, 3.4, 5.4), "#ffd9a6", 260.0, 1.0)
