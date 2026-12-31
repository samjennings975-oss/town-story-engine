"""clock_town: a town square under a giant clock tower (saved set; metadata in clock_town.json).

Pavement y -5..9, road y -21..-6 (both along x), square y -34..-21, tower behind it: clock face middle (0, -35, 54), looking
toward +y. The hands are props (clock_minute, clock_hour), so a story can move them. Made to be seen from high up too.
"""
import math

import gravity_kit as G
from sets import Batch, asphalt_mat, concrete_mat, grass_mat, mat, plane


def build(rng, lk):
    plane("ct_lawn", -1400, -1400, 1400, 1400, 0.0, grass_mat("ct_lawn"))
    pave, tar = concrete_mat("ct_pave"), asphalt_mat("ct_tar")
    yellow, white = mat("yline", "#f2c230", 0.6), mat("white", "#f6f6f4", 0.55)
    B = Batch("ct_ground")
    B.box((0, 2, 0.08), (640, 14, 0.16), pave)
    B.box((0, -13.5, 0.03), (640, 15, 0.06), tar)
    B.box((0, -31, 0.08), (64, 20, 0.16), pave)
    B.box((0, -48, 0.07), (40, 26, 0.14), pave)
    B.box((0, -13.4, 0.07), (640, 0.4, 0.02), yellow)
    for k in range(-34, 35):
        B.box((k * 9.0, -6.6, 0.07), (4, 0.25, 0.02), white)
        B.box((k * 9.0, -20.4, 0.07), (4, 0.25, 0.02), white)
    for x in (-150, -48, 48, 150):                      # streets going away, seen from above
        B.box((x, 150, 0.05), (13, 282, 0.1), tar)
        B.box((x, -170, 0.05), (13, 298, 0.1), tar)
        B.box((x, 150, 0.11), (0.4, 282, 0.02), yellow)
        B.box((x, -170, 0.11), (0.4, 298, 0.02), yellow)
    for y in (-110, 80, 180):
        B.box((0, y, 0.045), (640, 13, 0.09), tar)
        B.box((0, y, 0.105), (640, 0.4, 0.02), yellow)
    B.build()
    T = Batch("ct_tower")
    G.tower(T)
    T.build()
    G.numerals()
    walls = ["#ffd27a", "#8fd0ff", "#ffb0a0", "#b8e39a", "#d9c2ff", "#fff1d0"]
    roofs = ["#8c4a3c", "#3b6ea8", "#7a3f7f", "#3f7d5a", "#c0563e"]
    cars = ["#e0322f", "#2f7de0", "#ffc531", "#37b26b", "#f5f5f5"]
    H, L = Batch("ct_houses"), Batch("ct_trees")
    n = 0
    for y, yaw in ((-36, 0), (-86, 180), (-134, 0), (-160, 180), (-200, 0), (34, 180), (56, 0), (104, 180), (156, 0), (204, 180), (240, 0)):
        for x in range(-280, 281, 23):
            if min(abs(x - q) for q in (-150, -48, 48, 150)) < 16 or (abs(x) < 40 and (-60 < y < 0 or abs(x) < 12)):
                continue
            n += 1
            s = rng.uniform(1.0, 1.35)
            with G.placed(H, (x + rng.uniform(-2, 2), y + rng.uniform(-2, 2), 0), (0, 0, yaw), s):
                G.house(H, walls[n * 7 % 6], roofs[n * 3 % 5], rng)
            if n % 3 == 0:
                with G.placed(H, (x + 11.5, y + (9 if yaw == 0 else -9), 0.05), (0, 0, yaw)):
                    G.car(H, cars[n % 5])
    for x, y in ((-26, -40), (26, -40), (-30, -52), (30, -52), (-62, 15), (62, 14), (-84, 16), (86, 15)):
        with G.placed(L, (x, y, 0), s=rng.uniform(1.2, 1.6)):
            G.tree(L, 1.0, rng, roots=False)
    for k in range(230):
        x, y = rng.uniform(-300, 300), rng.uniform(-240, 260)
        if min(abs(x - q) for q in (-150, -48, 48, 150)) < 11 or min(abs(y - q) for q in (-110, 80, 180)) < 11 or (-62 < y < 24 and abs(x) < 60) or -24 < y < 11:
            continue
        with G.placed(L, (x, y, 0), s=rng.uniform(1.1, 1.8)):
            G.tree(L, 1.0, rng, roots=False)
    for k in range(260):                                # woods all round the edge
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(330, 640)
        with G.placed(L, (math.cos(a) * r, math.sin(a) * r, 0), s=rng.uniform(2.4, 4.6)):
            G.tree(L, 1.0, rng, roots=False)
    H.build()
    L.build()
    C = Batch("ct_clouds")
    for k in range(22):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(95, 420)
        with G.placed(C, (math.cos(a) * r, math.sin(a) * r, rng.uniform(120, 230)), (0, 0, rng.uniform(0, 360))):
            G.cloud(C, rng, rng.uniform(1.6, 3.6))
    for o in C.build(shadows=False):
        o["no_haze"] = True
