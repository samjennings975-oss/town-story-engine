"""classroom_ruin: the classroom after a giant has been: the floor, the desks, a leaning blackboard and heaps of bricks,
in the open air with the town around it (saved set)."""
import importlib.util
import math
import os
import random

import sets as S
import sets_school as K
import town_kit as T
from sets import Batch, box, mat, plane

_s = importlib.util.spec_from_file_location("setlib_classroom", os.path.join(os.path.dirname(os.path.abspath(__file__)), "classroom.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)


def build(rng, lk):
    plane("cr_grass", -1500, -1500, 1500, 1500, -0.12, S.grass_mat("cr_grass"))
    plane("cl_floor", -C.X, C.Y0, C.X, C.Y1, 0.0, K.checker_mat("cl_floor", "#f2dcb0", "#e6c78e", 2.5))
    C.desks()
    r = random.Random(4)
    cols = ("#a8dcc4", "#a8dcc4", "#d0604c", "#d0604c", "#ffffff", "#bfe8ff")
    for cx, cy, n in ((-15, -4, 26), (15, -7, 26), (-15, 9, 18), (15, 8, 18), (-6, -13, 22), (8, -13, 22)):
        def add(c, s, col, rot):
            b = box("brick", (cx + c[0], cy + c[1], c[2] * 1.3), tuple(v * 0.8 for v in s), mat("cr_" + col.strip("#"), col, 0.8), bevel=0.06)
            b.rotation_euler = tuple(math.radians(v) for v in rot)
        T.rubble(add, r, 6.0, n, cols)
    b = box("board", (-3, -9.6, 4.2), (14.6, 0.5, 6.0), mat("cl_board", "#1f5a45", 0.8))
    b.rotation_euler = (math.radians(-14), math.radians(9), 0)
    B = Batch("cr_town")
    cache = {}
    for k in range(46):
        a, d = r.uniform(0, 6.283), r.uniform(75, 260)
        x, y = math.cos(a) * d, math.sin(a) * d

        def add2(c, s, col):
            B.box((x + c[0], y + c[1], c[2]), s, cache.setdefault(col, mat("cr2_" + col.strip("#"), col, 0.7)))
        T.house(add2, r.choice(T.WALLS), r.choice(T.ROOFS), h=r.choice((13, 15, 21)))
    leaf, trunk = mat("cr_leaf", "#3fa548", 0.8), mat("cr_trunk", "#7a4a2c", 0.9)
    for k in range(60):
        a, d = r.uniform(0, 6.283), r.uniform(36, 240)
        K._round_tree(B, math.cos(a) * d, math.sin(a) * d, r.uniform(1.2, 2.4), leaf, trunk, r)
    B.build()
