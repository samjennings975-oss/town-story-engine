"""giant_school: school front (y -20, facing +y) with a real classroom behind an open window, a yard, a gate (y 30), a road and the town.

classroom x -30..-6, y -40..-20.8, ceiling 11; window x -23..-13, z 3..9.2; classroom door in the right wall (x -6) at y -32;
school doors at x 14; the bell frame at (25, -14) (the bell itself is a prop, "school_bell", hung at z 9.4)."""
import math

import sets as S
import sets_school as K
from sets import Batch, asphalt_mat, concrete_mat, emit_mat, grass_mat, lowpoly_pine, mat, plane


def build(rng, lk):
    concrete, asphalt = concrete_mat("gs_concrete"), asphalt_mat("gs_asphalt")
    plane("gs_lawn", -900, -900, 900, 900, 0.0, grass_mat("gs_lawn"))
    white, yellow = mat("white", "#f6f6f4", 0.55), mat("yline", "#f2c230", 0.6)
    trim, frame, dark = mat("trim", "#ffffff", 0.5), mat("frame", "#f4f4f4", 0.5), mat("gs_dark", "#26303f", 0.5)
    G = Batch("gs_ground")
    G.box((0, 6, 0.05), (9, 48, 0.1), concrete)                                  # path from the gate
    G.box((2, -15.5, 0.06), (112, 9, 0.12), concrete)                            # terrace along the school
    G.box((0, 33.5, 0.07), (900, 5, 0.14), concrete)                             # pavement outside the gate
    G.box((0, 36.2, 0.1), (900, 0.5, 0.22), mat("curb", "#e2dfe6", 0.8))
    G.box((0, 47, 0.03), (900, 21, 0.06), asphalt)
    G.box((0, 60, 0.07), (900, 5, 0.14), concrete)
    for k in range(-40, 41):
        G.box((k * 9.0, 47, 0.07), (4.0, 0.35, 0.02), white)
    for q in (37.2, 56.8):
        G.box((0, q, 0.07), (900, 0.25, 0.02), yellow)
    G.build()
    # ------------------------------------------------ the school
    brick = S._brick_mat("school_brick", "#c4523f", "#b14634", "#efe2da", scale=1.4)
    glass = emit_mat("school_glass", "#bfe3ff", 1.1)
    F = -20.0
    B = Batch("gs_school")
    for x0, x1, z0, z1 in ((-55, -23, 0, 24), (-13, 55, 0, 24), (-23, -13, 0, 3), (-23, -13, 9.2, 24)):
        B.box(((x0 + x1) / 2, F - 0.4, (z0 + z1) / 2), (x1 - x0, 0.8, z1 - z0), brick)
    B.box((-42.8, -33.5, 12), (24.4, 25.2, 24), brick)
    B.box((24.8, -33.5, 12), (60.4, 25.2, 24), brick)
    B.box((-18, -33.5, 17.8), (25, 25.2, 12.4), brick)
    B.box((-18, -43.4, 6), (25, 5.4, 12), brick)
    B.box((0, F, 24.6), (112, 1.6, 1.2), trim)
    B.box((0, F + 0.05, 11.9), (110, 0.5, 0.5), trim)
    for z in (6.1, 17.8):
        for k in range(-8, 9):
            x = 1.0 + k * 6.3
            if (z < 10 and (-25.5 < x < -10.5 or 5 < x < 23)) or (z > 10 and 3 < x < 25):
                continue
            B.box((x, F + 0.08, z), (4.4, 0.25, 4.8), frame)
            B.box((x, F + 0.2, z), (3.8, 0.1, 4.2), glass)
            B.box((x, F + 0.24, z), (0.18, 0.1, 4.2), frame)
            B.box((x, F + 0.5, z - 2.6), (4.8, 1.0, 0.3), trim)
    for x, w in ((-23.2, 0.5), (-12.8, 0.5)):                                    # the open classroom window
        B.box((x, F + 0.1, 6.1), (w, 1.4, 6.8), trim)
    for z in (2.85, 9.35):
        B.box((-18, F + 0.2, z), (11, 1.6, 0.4), trim)
    B.box((14, F + 0.2, 4.9), (12, 0.4, 9.8), frame)                              # doors and porch
    for k in (-1, 1):
        B.box((14 + k * 2.6, F + 0.42, 4.4), (4.7, 0.2, 8.4), mat("gs_door", "#2563eb", 0.4))
        B.box((14 + k * 2.6, F + 0.55, 5.8), (2.6, 0.1, 3.4), glass)
        B.box((14 + k * 0.7, F + 0.6, 3.9), (0.25, 0.25, 1.6), yellow)
        B.box((14 + k * 6.6, F + 4.6, 5.5), (1.0, 1.0, 11.0), trim)
    B.box((14, F + 2.8, 11.2), (16, 6.4, 0.8), trim)
    B.box((14, F + 0.3, 14.6), (20, 0.4, 3.4), mat("school_sign", "#1d4ed8", 0.5))
    B.box((14, F + 0.3, 20.4), (6.4, 0.6, 6.4), dark)                             # the clock: one second to nine
    B.build()
    face = Batch("gs_clock")
    face.cone((0, 0, 0), 2.8, 2.8, 0.2, white, 32)
    for ob in face.build():
        ob.rotation_euler = (math.radians(-90), 0, 0)
        ob.location = (14, F + 0.6, 20.4)
    H = Batch("gs_hands")
    H.box((14 + 0.75, F + 0.92, 20.4), (1.7, 0.08, 0.32), dark)
    H.box((14, F + 0.94, 21.5), (0.22, 0.08, 2.3), dark)
    H.box((14 - 0.12, F + 0.98, 21.35), (0.1, 0.06, 2.5), mat('gs_red', '#e0242b', 0.4))
    H.build()
    K.text("MAPLE HILL SCHOOL", (14, F + 0.6, 14.6), 1.6, "#ffffff")
    # ------------------------------------------------ inside the classroom
    C = Batch("gs_class")
    wall, low = mat("gs_wall", "#ffe9b8", 0.8), mat("gs_low", "#3aa6a0", 0.7)
    wood, top = mat("door_wood", "#b9773f", 0.55), mat("gs_desk", "#e0a868", 0.5)
    C.box((-18, -30.4, 0.06), (24, 19.4, 0.12), S._noise_mat("gs_planks", "#c98f58", "#b77c48", scale=6.0, rough=0.5, bump=0.1, detail=2))
    C.box((-18, -30.4, 11.2), (24, 19.4, 0.3), mat("ceiling", "#f4f4f6", 0.8))
    for (cx, cy, sx, sy) in ((-18, -40.3, 24, 0.4), (-29.9, -30.4, 0.4, 19.4), (-6.1, -30.4, 0.4, 19.4)):
        C.box((cx, cy, 7.4), (sx, sy, 7.6), wall)
        C.box((cx, cy, 1.8), (sx + 0.04, sy + 0.04, 3.6), low)
        C.box((cx, cy, 3.6), (sx + 0.1, sy + 0.1, 0.3), trim)
    for x0, x1, z0, z1 in ((-30, -23, 0, 11), (-13, -6, 0, 11), (-23, -13, 0, 3), (-23, -13, 9.2, 11)):
        C.box(((x0 + x1) / 2, F - 0.95, (z0 + z1) / 2), (x1 - x0, 0.3, z1 - z0), wall if z1 > 3.1 else low)
    C.box((-18, -40.0, 6.6), (13.4, 0.3, 5.4), wood)                              # blackboard
    C.box((-18, -39.85, 6.6), (12.6, 0.2, 4.7), mat("gs_board", "#1f5a43", 0.8))
    C.box((-6.45, -32, 4.3), (0.3, 5.8, 8.8), trim)                               # the door, in the right wall
    C.box((-6.65, -32, 4.1), (0.3, 4.8, 8.2), wood)
    C.box((-6.85, -32, 6.0), (0.1, 2.0, 2.2), glass)
    C.box((-7.0, -30.2, 3.9), (0.4, 0.4, 0.4), yellow)
    cols = [mat("poster%d" % i, c, 0.6) for i, c in enumerate(("#ff6f3c", "#ffc93c", "#ff4f8b", "#7b5cff", "#2ec4ff"))]
    for q in range(4):
        C.box((-29.6, -37.5 + q * 4.4, 7.4), (0.12, 2.8, 3.4), cols[q])
        C.box((-29.5, -37.5 + q * 4.4, 7.6), (0.1, 1.6, 1.4), cols[(q + 2) % 5])
    for x in (-27, -9.5):
        C.box((x, -40.0, 7.2), (2.6, 0.12, 3.2), cols[1])
    for x in (-26.5, -9.5):
        for y in (-36.0, -31.0, -26.0):
            if x > -12 and y == -31.0:
                continue
            C.box((x, y, 2.75), (3.4, 2.2, 0.25), top)
            for sx in (-1.4, 1.4):
                C.box((x + sx, y, 1.35), (0.25, 1.8, 2.7), dark)
    C.build()
    K.text("LATE  =  LUNCH", (-18, -39.7, 6.8), 1.35, "#ffffff", extrude=0.02)
    for x in (-24, -12):
        K.area_light((x, -31, 10.9), (5, 9), 700.0, "#fff4e6", shadow=False)
    # ------------------------------------------------ bell frame, gate and fence
    M = Batch("gs_yard")
    post = mat("gs_post", "#8a5a33", 0.6)
    for x in (22.0, 28.0):
        M.box((x, -14, 5.2), (0.7, 0.7, 10.4), post)
        M.box((x, -14, 0.4), (1.5, 1.5, 0.8), concrete)
    M.box((25, -14, 10.3), (7.6, 0.9, 0.7), post)
    M.box((25, -14, 10.9), (8.6, 2.6, 0.4), mat("gs_roof", "#d7263d", 0.5))
    pillar, iron = S._brick_mat("gs_pillar", "#c4523f", "#b14634", "#efe2da", scale=1.4), mat("gs_iron", "#1c2230", 0.35)
    for x in (-9.5, 9.5):
        M.box((x, 30, 4.0), (2.0, 2.0, 8.0), pillar)
        M.box((x, 30, 8.25), (2.5, 2.5, 0.5), trim)
    for s in (-1, 1):
        for z in (0.9, 4.6):
            M.box((s * 52, 30, z), (83, 0.25, 0.25), iron)
        for k in range(55):
            M.box((s * (11.5 + k * 1.5), 30, 2.7), (0.2, 0.2, 5.4), iron)
    M.build()
    # ------------------------------------------------ trees and the town
    T = Batch("gs_trees")
    leaf, leaf2 = mat("tree_leaf", "#3fa548", 0.8), mat("tree_leaf2", "#5cc24a", 0.8)
    trunk, pine = mat("tree_trunk", "#7a4a2c", 0.9), mat("pine", "#2f6b48", 0.85)
    for x, y in ((-34, 4), (-44, 20), (38, 6), (46, 22), (-28, 22), (30, 23)):
        K._round_tree(T, x, y, rng.uniform(1.0, 1.3), rng.choice((leaf, leaf2)), trunk, rng)
    for _ in range(120):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(150, 330)
        x, y = math.cos(a) * r, math.sin(a) * r
        if rng.random() < 0.6:
            K._round_tree(T, x, y, rng.uniform(1.8, 3.0), rng.choice((leaf, leaf2)), trunk, rng)
        else:
            lowpoly_pine(T, x, y, rng.uniform(2.0, 3.2), pine, trunk, rot=rng.uniform(0, 1))
    T.build()
    for i, x in enumerate((-126.0, -84.0, -44.0, 44.0, 84.0, 126.0)):
        K.place(K.M["houses"][i % 3], (x, 84.0, 0), yaw=180, scale=1.0)
    for i, x in enumerate((-60.0, 0.0, 60.0)):
        K.place(K.M["houses"][i % 3], (x, 132.0, 0), yaw=180, scale=1.1, shadows=False)
