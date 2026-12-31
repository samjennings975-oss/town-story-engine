"""giant_town: a bright toy town cut by a 44-stud avenue along y, wide enough for giants 100 studs tall (saved set).

The middle block (|y| < 30) is empty on both sides: put the buildings that get wrecked there as props (town_house,
town_roof, town_shop_*, town_school at x = +-34 facing the avenue, or on the avenue itself). Built for "My Giant Little Sister".
"""
import math

import sets as S
import sets_school as K
import town_kit as T
from sets import Batch, mat, plane


def build(rng, lk):
    plane("gt_grass", -2500, -2500, 2500, 2500, 0.0, S.grass_mat("gt_grass"))
    walk, road = S.concrete_mat("gt_walk", "#d8d3dc"), S.asphalt_mat("gt_road")
    line = mat("gt_line", "#ffffff", 0.6)
    G = Batch("gt_ground")
    G.box((0, 0, 0.05), (56, 1400, 0.1), walk)
    G.box((0, 0, 0.08), (44, 1400, 0.1), road)
    for y in (-96, 96, -230, 230):
        G.box((0, y, 0.05), (1400, 34, 0.1), walk)
        G.box((0, y, 0.082), (1400, 24, 0.1), road)
    for k in range(-60, 61):
        if min(abs(k * 11 - y) for y in (-96, 96, -230, 230)) > 16:
            for x in (-0.6, 0.6) if k % 2 else ():
                pass
            G.box((0, k * 11, 0.14), (0.8, 5.5, 0.03), line)
    for y in (-80, 80):
        for k in range(9):
            G.box((-19 + k * 4.75, y, 0.14), (2.6, 6, 0.03), line)
    G.build(shadows=False)

    B = Batch("gt_town")
    cache = {}

    def adder(x, y, yaw):
        def add(c, s, col):
            m = cache.setdefault(col, mat("gt_" + col.strip("#"), col, 0.7))
            cx, cy, cz = c
            if yaw == 90:                                    # local +y -> world +x
                p, q = (x + cy, y - cx, cz), (s[1], s[0], s[2])
            elif yaw == -90:
                p, q = (x - cy, y + cx, cz), (s[1], s[0], s[2])
            elif yaw == 180:
                p, q = (x - cx, y - cy, cz), s
            else:
                p, q = (x + cx, y + cy, cz), s
            B.box(p, q, m)
        return add

    def lot(x, y, yaw):
        if rng.random() < 0.3:
            T.shop(adder(x, y, yaw), rng.choice(T.WALLS), rng.choice(T.ROOFS), h=rng.choice((15, 15, 24)))
        else:
            T.house(adder(x, y, yaw), rng.choice(T.WALLS), rng.choice(T.ROOFS), h=rng.choice((13, 15, 21)))
    ys = [-300, -273, -205, -178, -151, -124, -68, -41, 41, 68, 124, 151, 178, 205]
    for y in ys:
        lot(-31, y, 90)
        lot(31, y, -90)
    for y in (-68, -41, 41, 68, -178, -151, 151):
        for x in (75, 120, 165):
            lot(-x, y, rng.choice((90, 0)))
            lot(x, y, rng.choice((-90, 0)))
    for x in range(-260, 261, 32):
        if abs(x) > 40:
            lot(x, -255, 0)
            lot(x, -330, 0)
    B.build()
    V = Batch("gt_trees")
    leaf, leaf2, trunk = mat("gt_leaf", "#3fa548", 0.8), mat("gt_leaf2", "#6cc84e", 0.8), mat("gt_trunk", "#7a4a2c", 0.9)
    for y in list(range(-300, 301, 27)):
        for sx in (-1, 1):
            if min(abs(y - c) for c in (-96, 96, -230, 230)) > 16:
                K._round_tree(V, sx * 26, y - 13, 1.1, rng.choice((leaf, leaf2)), trunk, rng)
    for _ in range(130):
        a, r = rng.uniform(0, 6.283), rng.uniform(210, 620)
        x, y = math.cos(a) * r, math.sin(a) * r
        if abs(x) > 50 and min(abs(y - c) for c in (-96, 96, -230, 230, -255, -330)) > 26:
            K._round_tree(V, x, y, rng.uniform(1.8, 3.4), rng.choice((leaf, leaf2)), trunk, rng)
    hill = [mat("gt_hill%d" % i, c, 0.9) for i, c in enumerate(("#5fae48", "#74bf55", "#4e9c46"))]
    for k in range(26):
        a = k / 26 * 6.283 + rng.uniform(-0.1, 0.1)
        r = rng.uniform(640, 900)
        V.cone((math.cos(a) * r, math.sin(a) * r, -4), rng.uniform(120, 210), 40, rng.uniform(50, 130), hill[k % 3], 14)
    V.build()
