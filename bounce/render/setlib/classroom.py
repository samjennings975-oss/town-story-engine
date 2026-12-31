"""classroom: rows of desks facing a blackboard on the -y wall; the teacher's desk is at (0, -5) (saved set).

Children sit at desks at x -7.5, -2.5, 2.5, 7.5 and y 1, 6. Walls and ceiling are cutaways. classroom_ruin is the same room
with nothing left but the floor, the desks and heaps of bricks, out under the sky.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, cutaway, emit_mat, mat, plane

X, Y0, Y1, H = 14.0, -11.0, 12.0, 12.0
SEATS = [(x, y) for y in (1.0, 6.0) for x in (-7.5, -2.5, 2.5, 7.5)]


def desks(skip=()):
    wood, leg = mat("cl_wood", "#e0a45e", 0.5), mat("cl_leg", "#6b7686", 0.3)
    D = Batch("cl_desks")
    for x, y in SEATS:
        if (x, y) in skip:
            continue
        D.box((x, y - 1.6, 2.3), (3.2, 1.8, 0.25), wood)
        for sx in (-1.4, 1.4):
            D.box((x + sx, y - 1.6, 1.1), (0.2, 1.4, 2.2), leg)
    D.build()


def build(rng, lk):
    plane("cl_floor", -X - 30, Y0 - 30, X + 30, Y1 + 30, 0.0, K.checker_mat("cl_floor", "#f2dcb0", "#e6c78e", 2.5))
    wall, trim = mat("cl_wall", "#a8dcc4", 0.8), mat("trim", "#ffffff", 0.5)
    cols = [mat("cl_p%d" % i, c, 0.7) for i, c in enumerate(("#ff6f3c", "#ffc93c", "#ff4f8b", "#7b5cff", "#2ec4ff", "#ffffff"))]

    def group(name, center, size, p, n, extra=None):
        B = Batch(name)
        B.box((center[0], center[1], H / 2), (size[0], size[1], H), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        B.box((0, Y0 + 0.2, 6.4), (15.4, 0.4, 6.4), mat("cl_frame", "#8a5a34", 0.6))
        B.box((0, Y0 + 0.4, 6.4), (14.6, 0.3, 5.6), mat("cl_board", "#1f5a45", 0.8))
        B.box((0, Y0 + 0.8, 3.2), (15.4, 0.8, 0.3), trim)
        for i, x in enumerate((-12.2, -10.0, 10.0, 12.2)):
            B.box((x, Y0 + 0.2, 7 + (i % 2) * 1.6), (1.7, 0.2, 2.2), cols[i])

    def side(sx):
        def f(B):
            for y in (-5.5, 0.5, 6.5):
                B.box((sx * (X - 0.15), y, 6.6), (0.3, 4.8, 5.4), trim)
                B.box((sx * (X - 0.3), y, 6.6), (0.2, 4.2, 4.8), emit_mat("cl_sky", lk.get("window", "#8fd0ff"), 1.0))
        return f
    group("cl_back", (0, Y0 - 0.25), (2 * X, 0.5), (0, Y0, 0), (0, 1, 0), back)
    group("cl_front", (0, Y1 + 0.25), (2 * X, 0.5), (0, Y1, 0), (0, -1, 0))
    group("cl_left", (-X - 0.25, 0.5), (0.5, Y1 - Y0), (-X, 0, 0), (1, 0, 0), side(-1))
    group("cl_right", (X + 0.25, 0.5), (0.5, Y1 - Y0), (X, 0, 0), (-1, 0, 0), side(1))
    t = K.text("MATHS TEST", (0, Y0 + 0.62, 7.6), 1.5, "#ffffff")
    t2 = K.text("2 + 2 = ?", (0, Y0 + 0.62, 5.4), 1.5, "#ffe27a")
    cutaway([t, t2], (0, Y0, 0), (0, 1, 0))
    desks()
    D = Batch("cl_tdesk")
    D.box((0, -5.0, 2.7), (7.0, 2.6, 0.3), mat("cl_wood2", "#9c5f33", 0.5))
    D.box((0, -3.9, 1.3), (6.6, 0.3, 2.6), mat("cl_wood2", "#9c5f33", 0.5))
    D.build()
    C = Batch("cl_ceiling")
    C.box((0, 0, H + 0.2), (90, 80, 0.4), mat("ceiling", "#fbf6ee", 0.8))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    k_ = lk.get("lights", 1.0)
    K.area_light((0, 1.0, H - 0.6), (14.0, 12.0), 1500.0 * k_, "#fff4e0", square=True)
