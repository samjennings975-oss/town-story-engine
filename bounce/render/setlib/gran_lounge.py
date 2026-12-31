"""gran_lounge: gran's cosy sitting room (saved set; metadata in gran_lounge.json). The sofa is a prop at (0, -4)."""
import math

import sets as S
import sets_school as K
from sets import Batch, _noise_mat, cutaway, emit_mat, mat, plane


def build(rng, lk):
    X, Y0, Y1, H = 13.0, -9.0, 12.0, 12.0
    plane("gl_floor", -40, -30, 40, 40, 0.0, _noise_mat("gl_planks", "#a8683a", "#96592f", scale=6.0, rough=0.5, bump=0.1, detail=2))
    a, b, trim = mat("gl_a", "#7fc6b8", 0.8), mat("gl_b", "#93d3c6", 0.8), mat("trim", "#fff8ec", 0.5)
    W = Batch("gl_back")
    for k in range(13):
        W.box((-12 + k * 2, Y0 - 0.25, H / 2), (2.0, 0.5, H), (a, b)[k % 2])
    W.box((0, Y0 + 0.05, 0.5), (26, 0.3, 1.0), trim)
    W.box((-8.4, Y0 + 0.1, 6.6), (5.0, 0.3, 5.6), trim)
    W.box((-8.4, Y0 + 0.2, 6.6), (4.4, 0.3, 5.0), emit_mat("gl_win", "#bfe8ff", 1.2))
    W.box((-8.4, Y0 + 0.3, 6.6), (0.25, 0.3, 5.0), trim)
    for x, z, w, h, c in ((3.4, 8.4, 2.6, 2.0, "#ffd23f"), (6.8, 7.6, 2.0, 2.8, "#ff7a6b"), (9.8, 8.6, 2.2, 1.8, "#8fb8ff"), (0.0, 9.0, 1.8, 1.8, "#c792ff")):
        W.box((x, Y0 + 0.1, z), (w + 0.5, 0.3, h + 0.5), mat("gl_gold", "#c99a2e", 0.35))
        W.box((x, Y0 + 0.2, z), (w, 0.3, h), mat("gl_pic" + c, c, 0.6))
    cutaway(W.build(), (0, Y0, 0), (0, 1, 0))
    for sx in (-1, 1):
        W = Batch("gl_side")
        W.box((sx * (X + 0.25), 1.5, H / 2), (0.5, Y1 - Y0, H), a)
        cutaway(W.build(), (sx * X, 0, 0), (-sx, 0, 0))
    C = Batch("gl_top")
    C.box((0, 1.5, H + 0.2), (40, 34, 0.4), mat("ceiling", "#fbf6ee", 0.8))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    T = Batch("gl_things")
    T.cone((0, -2.0, 0.0), 7.4, 7.4, 0.08, mat("gl_rug", "#e98a5e", 0.9), 32)
    T.cone((0, -2.0, 0.05), 5.9, 5.9, 0.08, mat("gl_rug2", "#fff0d8", 0.9), 32)
    for x in (-7.0, 7.4):
        T.box((x, -6.4, 1.2), (2.6, 2.4, 2.4), mat("gl_wood", "#6e3b1f", 0.6))
    T.cone((7.4, -6.4, 2.4), 0.5, 0.25, 2.0, mat("gl_gold", "#c99a2e", 0.35), 12)
    T.cone((7.4, -6.4, 4.2), 1.6, 0.9, 1.7, emit_mat("gl_shade", "#ffe2a8", 2.2), 14)
    T.cone((-7.0, -6.4, 2.4), 0.8, 0.6, 1.2, mat("gl_pot", "#d9644a", 0.7), 10)
    for k in range(6):
        T.cone((-7.0 + 0.7 * math.cos(k), -6.4 + 0.7 * math.sin(k), 3.4), 0.5, 0.1, 1.9, mat("tree_leaf", "#3fa548", 0.8), 6)
    T.build()
    K.area_light((0, 1.0, H - 0.5), (9.0, 9.0), 1300.0, "#fff0dc", shadow=True, square=True)
    S.point((7.4, -5.0, 5.4), "#ffcf8a", 320.0, 0.8)
