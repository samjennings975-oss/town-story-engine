"""Parts for "Gravity Stops at Three": a clock town, and things that can float away from it. Everything is drawn into a
sets.Batch (few objects, so whole flying towns stay cheap); placed() turns and moves the bits drawn inside it."""
import contextlib
import functools
import math
import random

from mathutils import Euler, Matrix, Vector

import sets as S
import sets_school as K
from sets import Batch

mat, emit_mat = functools.lru_cache(None)(S.mat), functools.lru_cache(None)(S.emit_mat)      # one material per colour: Batch makes one object for each

FACE_Z, FACE_Y, TOWER_Y = 54.0, -35.0, -44.0        # middle of the clock face; the face looks toward +y


@contextlib.contextmanager
def placed(B, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    n = {m: len(v[0]) for m, v in B.parts.items()}
    yield
    M = Matrix.Translation(loc) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Scale(s, 4)
    for m, (vs, _f) in B.parts.items():
        for i in range(n.get(m, 0), len(vs)):
            vs[i] = tuple(M @ Vector(vs[i]))


def wheel(B, x, y, z, r, w, sides=16):                # axle along x
    with placed(B, (x, y, z), (0, 90, 0)):
        B.cone((0, 0, -w / 2), r, r, w, mat("gk_tyre", "#1b1b1f", 0.6), sides)
        B.cone((0, 0, -w / 2 - 0.05), r * 0.5, r * 0.5, w + 0.1, mat("gk_hub", "#d6dbe2", 0.3), 10)


def car(B, color):                                   # front toward +y, 5.4 x 11 x 4.4
    body, glass, dark = mat("gk_car" + color, color, 0.3), mat("gk_glass", "#233a55", 0.12, 0, 0.8), mat("gk_dark", "#23242b", 0.6)
    B.box((0, 0, 1.85), (5.0, 11.0, 1.8), body)
    B.box((0, -0.6, 3.5), (4.4, 5.8, 1.6), body)
    B.box((0, -0.6, 3.45), (4.5, 4.9, 1.05), glass)
    B.box((0, -0.6, 3.45), (3.9, 5.95, 1.05), glass)
    B.box((0, 0, 0.95), (4.4, 10.0, 0.4), dark)
    for y in (5.55, -5.55):
        B.box((0, y, 1.3), (5.1, 0.35, 0.55), mat("gk_chrome", "#d6dbe2", 0.3))
        for x in (-1.75, 1.75):
            B.box((x, y, 2.05), (0.9, 0.14, 0.5), emit_mat("gk_lamp%d" % (y > 0), "#fff6cf" if y > 0 else "#ff4040", 1.4))
    for x in (-2.35, 2.35):
        for y in (-3.4, 3.4):
            wheel(B, x, y, 1.15, 1.15, 0.9)


def dirt(B, r, h, rng, sides=9):
    """A torn out lump of ground with roots hanging under it, its top at z = 0."""
    soil, soil2, root = mat("gk_soil", "#6b4428", 0.95), mat("gk_soil2", "#54341d", 0.95), mat("gk_root", "#a9774a", 0.9)
    with placed(B, (0, 0, 0), (180, 0, 0)):
        B.cone((0, 0, 0), r, r * 0.86, h * 0.45, soil, sides, rng.uniform(0, 1))
        B.cone((0, 0, h * 0.45), r * 0.8, r * 0.3, h * 0.55, soil2, sides, rng.uniform(0, 1))
    B.cone((0, 0, 0), r * 1.02, r * 0.98, 0.14, mat("gk_turf", "#4fae45", 0.9), sides)
    for k in range(7):
        a = k * 0.9 + rng.uniform(0, 0.5)
        with placed(B, (math.cos(a) * r * 0.55, math.sin(a) * r * 0.55, -h * 0.55), (180 + rng.uniform(-28, 28), rng.uniform(-28, 28), 0)):
            B.cone((0, 0, 0), 0.2, 0.04, h * rng.uniform(0.6, 1.0), root, 5)


def tree(B, s, rng, roots=True):
    leaf = [mat("gk_leaf%d" % i, c, 0.8) for i, c in enumerate(("#3fa548", "#5cc24a", "#78d052"))]
    B.cone((0, 0, 0), 0.75 * s, 0.5 * s, 7.0 * s, mat("gk_trunk", "#7a4a2c", 0.9), 8)
    for k in range(4):
        ox, oy, r = rng.uniform(-0.8, 0.8) * s, rng.uniform(-0.8, 0.8) * s, (3.0 - 0.5 * k) * s
        z = (6.0 + k * 1.5) * s
        B.cone((ox, oy, z), r * 0.8, r, 0.7 * s, leaf[k % 3], 9, rng.uniform(0, 1))
        B.cone((ox, oy, z + 0.7 * s), r, r * 0.45, 1.3 * s, leaf[k % 3], 9, rng.uniform(0, 1))
    if roots:
        dirt(B, 2.3 * s, 2.6 * s, rng)


def house(B, wall, roof, rng, top=True, roots=False, s=1.0):
    """14 wide, 12 deep, 9 to the eaves; the door looks toward +y."""
    w, r, white = mat("gk_wall" + wall, wall, 0.75), mat("gk_roof" + roof, roof, 0.7), mat("gk_white", "#fbfaf6", 0.6)
    glass = emit_mat("gk_pane", "#bfe3ff", 0.9)
    B.box((0, 0, 4.5), (14, 12, 9), w)
    B.box((0, 0, 0.35), (14.5, 12.5, 0.7), mat("gk_base", "#a9a5b0", 0.8))
    for sy in (1, -1):
        for x in (-4.4, 4.4):
            B.box((x, sy * 6.05, 5.2), (3.4, 0.2, 3.4), white)
            B.box((x, sy * 6.12, 5.2), (2.8, 0.2, 2.8), glass)
    for sx in (1, -1):
        B.box((sx * 7.05, 0, 5.2), (0.2, 3.4, 3.4), white)
        B.box((sx * 7.12, 0, 5.2), (0.2, 2.8, 2.8), glass)
    B.box((0, 6.05, 3.0), (3.2, 0.25, 6.0), white)
    B.box((0, 6.15, 2.9), (2.5, 0.25, 5.4), mat("gk_door", "#e2483d", 0.5))
    if top:
        roof_(B, r, w)
    if roots:
        with placed(B, (0, 0, 0)):
            dirt(B, 8.6, 6.0, rng, 12)


def roof_(B, r, w):
    for k in range(5):
        B.box((0, 0, 9.5 + k), (16 - 3.0 * k, 13.4, 1.02), r)
    B.box((4.2, -2.5, 13.0), (1.8, 1.8, 4.4), mat("gk_chim", "#b5564a", 0.8))


def sofa(B, belt=True, c="#e2589b"):
    """7.4 wide, faces +y; seat top at z 1.7, y 0.3."""
    a, b, wood = mat("gk_sofa" + c, c, 0.85), mat("gk_sofa2" + c, "#f07db4" if c == "#e2589b" else "#ffd98a", 0.85), mat("gk_legs", "#6e3b1f", 0.6)
    B.box((0, 0.1, 0.95), (7.4, 3.4, 0.9), a)
    B.box((0, -1.5, 2.6), (7.4, 1.0, 3.6), a)
    for sx in (-1, 1):
        B.box((sx * 3.35, 0.1, 1.9), (0.9, 3.4, 2.2), a)
        B.box((sx * 1.45, 0.25, 1.52), (2.8, 2.9, 0.4), b)
        B.box((sx * 1.45, -0.95, 2.9), (2.7, 0.4, 2.3), b)
        for y in (-1.6, 1.5):
            B.box((sx * 3.2, y, 0.25), (0.4, 0.4, 0.5), wood)
    if belt:                                          # over the lap of whoever sits in the middle
        y = mat("gk_belt", "#2b2f3a", 0.6)
        B.box((0, 0.95, 2.86), (2.5, 0.75, 0.16), y)
        for sx in (-1, 1):
            B.box((sx * 1.22, 0.4, 2.3), (0.14, 0.75, 1.2), y)
        B.box((0, 0.95, 2.97), (0.95, 0.95, 0.14), mat("gk_buckle", "#ffd23f", 0.25, 0.3, 0.8))


def lamp(B, roots=False):
    p = mat("gk_pole", "#2e4a5f", 0.4)
    B.cone((0, 0, 0), 0.75, 0.55, 0.8, p, 10)
    B.cone((0, 0, 0.8), 0.24, 0.2, 9.2, p, 10)
    B.box((0, 0, 10.2), (1.7, 1.7, 0.25), p)
    B.box((0, 0, 11.0), (1.25, 1.25, 1.4), emit_mat("gk_glow", "#fff0b8", 1.6))
    B.cone((0, 0, 11.7), 1.25, 0.1, 0.8, p, 4, math.pi / 4)


def bench(B):
    w = mat("gk_wood", "#b8763f", 0.7)
    for y in (-0.5, 0.05, 0.6):
        B.box((0, y, 1.5), (6, 0.45, 0.2), w)
    for z in (2.2, 2.9):
        B.box((0, -0.85, z), (6, 0.18, 0.45), w)
    for x in (-2.4, 2.4):
        B.box((x, -0.1, 0.75), (0.3, 1.5, 1.4), mat("gk_dark", "#23242b", 0.6))
        B.box((x, -0.95, 2.0), (0.3, 0.2, 2.6), mat("gk_dark", "#23242b", 0.6))


def bird(k):
    """A fat blocky bird facing +y. Its wings flap by themselves when it has a path (sets.prop: "bugwing")."""
    B = Batch("gk")
    w, o = mat("gk_bird", "#ffffff", 0.7), mat("gk_beak", "#ff9d1f", 0.6)
    B.box((0, 0, 0), (1.5, 2.2, 1.3), w)
    B.box((0, 1.2, 0.8), (1.15, 1.15, 1.15), w)
    B.box((0, 2.0, 0.7), (0.5, 0.6, 0.35), o)
    B.box((0, -1.4, 0.2), (0.9, 0.9, 0.2), w)
    for sx in (-1, 1):
        B.box((sx * 0.56, 1.45, 1.0), (0.1, 0.42, 0.42), mat("gk_eye", "#15161b", 0.3))
        W = Batch("bugwing")
        W.box((sx * 1.3, 0, 0), (2.6, 1.3, 0.2), mat("gk_wing", "#e4ecf5", 0.7))
        ob = W.build()[0]
        ob["side"], ob.location, ob.parent = sx, (sx * 0.7, 0, 0.3), k.root
    _done(k, B)


def cloud(B, rng, s=1.0):
    m, m2 = emit_mat("gk_cloud", "#ffffff", 0.95), emit_mat("gk_cloud2", "#dcecfb", 0.92)
    for x, y, r, h in ((-8, 0, 4.2, 3.4), (-3, 1.5, 5.6, 5.4), (3, -1, 6.4, 6.6), (8.5, 0.6, 4.6, 4.0), (0, -4, 4.6, 3.6), (5, 4, 4.4, 3.4)):
        r *= rng.uniform(0.85, 1.15)
        B.cone((x * s, y * s, 0.6 * s), r * s, r * 0.96 * s, h * 0.55 * s, m, 10, rng.random())
        B.cone((x * s, y * s, (0.6 + h * 0.55) * s), r * 0.96 * s, r * 0.55 * s, h * 0.45 * s, m, 10, rng.random())
        B.cone((x * s, y * s, -0.9 * s), r * 0.75 * s, r * s, 1.5 * s, m2, 10, rng.random())


def tower(B):
    stone, stone2, trim, roof = S._brick_mat("gk_stone", "#c98a5a", "#b97948", "#f0dcc0", scale=1.2), mat("gk_stone2", "#f3e2c4", 0.7), mat("gk_trim", "#fff7e6", 0.6), mat("gk_troof", "#2a6f97", 0.5)
    y = TOWER_Y
    B.box((0, y, 3), (20, 20, 6), stone2)
    B.box((0, y, 23), (14, 14, 40), stone)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((sx * 6.8, y + sy * 6.8, 23), (1.6, 1.6, 40), stone2)
    for z in (12, 22, 32):
        B.box((0, y + 7.05, z), (3.0, 0.3, 5.0), trim)
        B.box((0, y + 7.15, z), (2.2, 0.3, 4.2), mat("gk_slit", "#23344f", 0.3))
    B.box((0, y + 10.1, 3.4), (5.0, 0.4, 6.8), mat("gk_tdoor", "#6e3b1f", 0.6))
    B.box((0, y, 43.6), (17.5, 17.5, 1.6), trim)
    B.box((0, y, 54), (17.4, 17.4, 20), stone2)
    B.box((0, y, 64.6), (20, 20, 1.6), trim)
    B.cone((0, y, 65.4), 13.4, 0.4, 17, roof, 4, math.pi / 4)
    B.cone((0, y, 82), 0.5, 0.1, 6, mat("gk_gold", "#ffcb3d", 0.25, 0.2, 0.8), 8)
    with placed(B, (0, FACE_Y - 0.4, FACE_Z), (-90, 0, 0)):     # the face: a disc turned toward +y
        B.cone((0, 0, 0), 9.3, 9.3, 0.5, mat("gk_gold", "#ffcb3d", 0.25, 0.2, 0.8), 40)
        B.cone((0, 0, 0.5), 8.4, 8.4, 0.12, emit_mat("gk_face", "#fffdf2", 0.96), 40)
    ink = mat("gk_ink", "#1c2233", 0.5)
    for k in range(60):
        a, big = k * math.pi / 30, k % 5 == 0
        if min(k % 15, 15 - k % 15) < 3:
            continue
        with placed(B, (0, FACE_Y + 0.3, FACE_Z), (0, math.degrees(a), 0)):
            B.box((0, 0, 7.6), (0.55 if big else 0.2, 0.1, 1.3 if big else 0.6), ink)


def numerals():
    for s, x, z in (("12", 0, 7.0), ("3", -7.0, 0), ("6", 0, -7.0), ("9", 7.0, 0)):
        K.text(s, (x, FACE_Y + 0.32, FACE_Z + z), 2.7, "#1c2233", rot=(math.radians(90), 0, math.radians(180)))


# ------------------------------------------------------------------ props (called from proplib with a Kit)

def _done(k, B):
    for o in B.build():
        o.parent = k.root


def simple(fn, *a, **kw):
    def make(k):
        B = Batch("gk")
        fn(B, *a, **kw)
        _done(k, B)
    return make


def hand(length, width, color):
    def make(k):                                      # turns about y (the 8th value of a path key), root in the middle of the clock
        k.box((width, 0.35, length), (0, 0.35, length / 2 - 0.7), color, bevel=0.08)
        k.cyl(width * 1.5, 0.35, (0, 0.35, length - 1.0), color, rot=(90, 0, 0), sides=4, r2=width * 1.5)
        k.cyl(0.95, 0.6, (0, 0.4, 0), "#ffcb3d", rot=(90, 0, 0), rough=0.3)
    return make


def house_open(k):                                    # gran's house without its roof
    B = Batch("gk")
    house(B, "#ffd27a", "#8c4a3c", random.Random(1), top=False)
    B.box((0, 0, 9.02), (13.2, 11.2, 0.05), mat("gk_hole", "#241a1c", 0.9))
    _done(k, B)


def roof_half(side):
    def make(k):
        B = Batch("gk")
        r = mat("gk_roof#8c4a3c", "#8c4a3c", 0.7)
        for j in range(5):
            w = (16 - 3.0 * j) / 2
            B.box((side * w / 2, 0, 0.5 + j), (w, 13.4, 1.02), r)
        if side > 0:
            B.box((4.2, -2.5, 4.0), (1.8, 1.8, 4.4), mat("gk_chim", "#b5564a", 0.8))
        _done(k, B)
    return make


def sky_town(k):
    """Half a town floating in the air, about 90 across and 50 deep, middle at the root."""
    rng, B = random.Random(12), Batch("gk")
    walls = ["#ffd27a", "#8fd0ff", "#ffb0a0", "#b8e39a", "#d9c2ff"]
    roofs = ["#8c4a3c", "#3b6ea8", "#7a3f7f", "#3f7d5a"]
    cars = ["#e0322f", "#2f7de0", "#ffc531", "#37b26b", "#f5f5f5", "#a04fe0"]
    spots = []

    def spot(r, zr):
        for _ in range(200):
            x, y, z = rng.uniform(-46, 46), rng.uniform(-40, 40), rng.uniform(-zr, zr)
            if x * x + y * y < 90 and z < 5:
                continue
            if all((x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2 > (r + q) ** 2 for a, b, c, q in spots):
                break
        spots.append((x, y, z, r))
        return x, y, z
    turn = lambda q: (rng.uniform(-q, q), rng.uniform(-q, q), rng.uniform(0, 360))  # noqa: E731
    for i in range(8):
        with placed(B, spot(11, 22), turn(38)):
            house(B, walls[i % 5], roofs[i % 4], rng, roots=True)
    for i in range(11):
        with placed(B, spot(7, 24), turn(80)):
            car(B, cars[i % 6])
    for i in range(12):
        with placed(B, spot(7, 24), turn(70)):
            tree(B, rng.uniform(1.0, 1.6), rng)
    for i in range(9):
        with placed(B, spot(4, 24), turn(90)):
            (lamp, bench)[i % 2](B)
    for i in range(3):
        with placed(B, spot(5, 20), turn(70)):
            sofa(B, False, "#ffc04a")
    _done(k, B)


PROPS = {
    "town_tree": (simple(tree, 1.5, random.Random(5)), (9.0, 9.0, 16.0)), "town_tree2": (simple(tree, 1.25, random.Random(8)), (8.0, 8.0, 14.0)),
    "car_blue": (simple(car, "#2f7de0"), (5.4, 11.0, 4.4)), "car_yellow": (simple(car, "#ffc531"), (5.4, 11.0, 4.4)), "car_red": (simple(car, "#e0322f"), (5.4, 11.0, 4.4)),
    "lamp_post": (simple(lamp), (1.7, 1.7, 12.5)), "town_bench": (simple(bench), (6.0, 2.0, 3.2)),
    "sofa": (simple(sofa, False), (7.4, 4.0, 4.4)), "sofa_belt": (simple(sofa, True), (7.4, 4.0, 4.4)),
    "bird": (bird, (5.0, 3.4, 2.0)),
    "clock_minute": (hand(6.2, 0.7, "#1c2233"), (1.2, 0.6, 6.2)), "clock_hour": (hand(4.4, 0.85, "#1c2233"), (1.4, 0.6, 4.4)),
    "house_open": (house_open, (14.0, 12.0, 9.0)), "roof_a": (roof_half(1), (8.0, 13.4, 5.0)), "roof_b": (roof_half(-1), (8.0, 13.4, 5.0)),
    "sky_town": (sky_town, (92.0, 80.0, 50.0)),
}
