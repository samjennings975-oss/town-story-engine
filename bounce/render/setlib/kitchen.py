"""kitchen: a small family kitchen in the morning (saved set; metadata in kitchen.json).

A table for two at the origin (propinfo seats "chair1" on the left, "chair2" on the right, surface "table"), a counter along
the back wall (surface "counter"), a window over it. Walls and ceiling are cutaways.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, cutaway, emit_mat, mat, plane

X0, X1, Y0, Y1, H = -14.0, 14.0, -10.0, 10.0, 11.5


def build(rng, lk, table=True):
    plane("ki_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, K.checker_mat("ki_floor", "#f3efe4", "#8fb6ad", 2.4))
    wall, tile, trim = mat("ki_wall", "#ffe2a8", 0.8), mat("ki_tile", "#fbfaf5", 0.3), mat("trim", "#fff8ec", 0.5)
    cab, cab2, top = mat("ki_cab", "#4f9a94", 0.55), mat("ki_cab2", "#5fb0a8", 0.5), mat("ki_top", "#e9dcc4", 0.3)
    wood, steel = mat("ki_wood", "#b5713f", 0.55), mat("ki_steel", "#ccd4dd", 0.25)
    k_ = lk.get("lights", 1.0)

    def group(name, center, size, p, n, extra=None):
        B = Batch(name)
        B.box((center[0], center[1], H / 2), (size[0], size[1], H), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        B.box((-3.0, Y0 + 1.3, 1.7), (18.0, 2.6, 3.4), cab)
        B.box((-3.0, Y0 + 1.4, 3.52), (18.3, 2.9, 0.26), top)
        for i in range(6):
            B.box((-10.5 + i * 3.0, Y0 + 2.65, 1.75), (2.6, 0.12, 2.7), cab2)
            B.box((-9.6 + i * 3.0, Y0 + 2.78, 2.5), (0.2, 0.14, 0.6), steel)
        B.box((-3.0, Y0 + 0.1, 4.4), (18.0, 0.2, 1.6), tile)
        B.box((-3.0, Y0 + 0.3, 7.6), (7.0, 0.3, 4.6), trim)
        B.box((-3.0, Y0 + 0.42, 7.6), (6.3, 0.2, 3.9), emit_mat("ki_sky", lk.get("window", "#86bdf0"), 0.85 * (0.6 + 0.4 * k_)))
        B.box((-3.0, Y0 + 0.55, 7.6), (0.22, 0.2, 3.9), trim)
        for sx in (-1, 1):
            B.box((-3.0 + sx * 4.0, Y0 + 0.6, 7.7), (1.3, 0.3, 5.0), mat("ki_curtain", "#e8604c", 0.9))
        for x in (-10.3, 4.4):
            B.box((x, Y0 + 0.9, 8.2), (3.6, 1.7, 3.6), cab)
            B.box((x, Y0 + 1.8, 8.2), (3.2, 0.1, 3.2), cab2)
        B.box((9.6, Y0 + 1.7, 4.3), (4.4, 3.4, 8.6), mat("ki_fridge", "#eef2f5", 0.3))
        B.box((9.6, Y0 + 3.45, 5.8), (4.3, 0.1, 0.12), steel)
        B.box((8.0, Y0 + 3.6, 4.4), (0.25, 0.25, 2.2), steel)
        for (x, z, c) in ((9.4, 7.2, "#ffd23f"), (10.6, 6.7, "#7ad7f0"), (10.2, 4.4, "#ff8fc0")):      # drawings on the fridge
            B.box((x, Y0 + 3.46, z), (0.9, 0.05, 1.1), mat("ki_draw" + c, c, 0.8))
    group("ki_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    group("ki_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    group("ki_left", (X0 - 0.25, 0), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0),
          lambda B: [B.box((X0 + 0.2, y, 6.3), (0.2, 2.6, 2.2), mat("ki_pic%d" % y, c, 0.7)) for y, c in ((-3, "#7ad7f0"), (2, "#ffd23f"))])
    group("ki_right", (X1 + 0.25, 0), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0),
          lambda B: [B.box((X1 - 0.15, 1.0, 4.0), (0.3, 4.6, 8.0), trim), B.box((X1 - 0.3, 1.0, 3.8), (0.2, 4.0, 7.4), wood)])
    if table:
        _table(wood, cab, cab2)
    C = Batch("ki_ceiling")
    C.box((0, 0, H + 0.2), (90, 80, 0.4), mat("ceiling", "#fbf6ee", 0.8))
    C.cone((0, -1.2, H - 1.6), 1.5, 0.5, 1.0, mat("ki_shade", "#e8604c", 0.7), 20)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, 1.0, H - 0.6), (9.0, 9.0), 1000.0 * k_, "#ffeccf", square=True)
    K.area_light((-3.0, Y0 + 1.6, 7.6), (6.0, 4.0), 420.0, "#dcecff", shadow=False, rot=(math.radians(90), 0, 0))


def _table(wood, cab, cab2):
    T = Batch("ki_table")
    T.box((0, -1.2, 2.82), (5.8, 3.8, 0.34), wood)
    for x in (-2.5, 2.5):
        for y in (-2.7, 0.3):
            T.box((x, y, 1.35), (0.36, 0.36, 2.7), wood)
    for sx in (-1, 1):                                                       # chairs: backs on the outside
        x = sx * 4.1
        T.box((x, -1.2, 1.4), (1.9, 1.9, 0.3), cab2)
        T.box((x + sx * 1.0, -1.2, 2.9), (0.25, 1.9, 2.9), cab2)
        for dx in (-0.75, 0.75):
            for dy in (-0.75, 0.75):
                T.box((x + dx, -1.2 + dy, 0.65), (0.25, 0.25, 1.3), cab)
    T.build()
