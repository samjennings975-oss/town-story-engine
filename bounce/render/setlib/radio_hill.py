"""radio_hill: the hill above the town, with the radio tower on top (saved set; metadata in radio_hill.json).

A ramp climbs along x: height 0 at x -40 to 12 at x 8 (beat "slope": [-40, 0, 8, 12]), then it is flat (z 12) and the tower
stands at (30, -16) with a small studio hut beside it. The town lies far below, behind (-y).
"""
import math

import bpy
import sets as S
import sets_school as K
from sets import Batch, concrete_mat, emit_mat, grass_mat, lowpoly_pine, mat, plane

TOP = 12.0


def tower(B, x, y, z, h=62.0):
    red, white, steel = mat("rt_red", "#e0322f", 0.5), mat("rt_white", "#f5f5f2", 0.5), mat("rt_steel", "#9aa5b4", 0.4)
    n = 12
    for i in range(n):                                                      # lattice: four legs leaning in, rings between
        a, b = 1 - i / n, 1 - (i + 1) / n
        ra, rb, z0, dz = 0.7 + 5.0 * a, 0.7 + 5.0 * b, z + h * i / n, h / n
        m = red if i % 2 == 0 else white
        for sx in (-1, 1):
            for sy in (-1, 1):
                r = (ra + rb) / 2
                B.box((x + sx * r, y + sy * r, z0 + dz / 2), (0.62, 0.62, dz + 0.2), m)
        for sg in (-1, 1):
            B.box((x, y + sg * ra, z0), (2 * ra, 0.34, 0.34), m)
            B.box((x + sg * ra, y, z0), (0.34, 2 * ra, 0.34), m)
    B.box((x, y, z + h + 4), (0.5, 0.5, 9.0), steel)
    for zz, sx in ((0.72, 1), (0.85, -1)):                                  # dishes
        B.cone((x + sx * 1.8, y + 1.6, z + h * zz), 1.5, 1.0, 0.8, white, 16)
    for i in range(1, 4):
        B.box((x, y + 0.8, z + h * i / 3.2), (0.9, 0.9, 0.9), emit_mat("rt_lamp", "#ff3b30", 7.0))
    B.box((x, y, z + h + 9), (1.2, 1.2, 1.2), emit_mat("rt_lamp", "#ff3b30", 7.0))


def build(rng, lk):
    grass, path = grass_mat("rh_grass"), concrete_mat("rh_path", "#d8c6a2")
    plane("rh_low", -900, -900, 900, 900, -14.0, grass)

    def slab(name, y0, y1, material, dz=0.0):                               # ramp + top, one surface
        pts = [(-160.0, 0.0), (-40.0, 0.0), (8.0, TOP), (120.0, TOP)]
        me = bpy.data.meshes.new(name)
        v = [(x, y, z + dz) for x, z in pts for y in (y0, y1)]
        me.from_pydata(v, [], [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(3)])
        me.materials.append(material)
        S._link(bpy.data.objects.new(name, me))
    slab("rh_hill", -34, 60, grass)
    slab("rh_path", -2.6, 2.6, path, 0.05)
    me = bpy.data.meshes.new("rh_side")                                     # the slope down to the town
    pts = [(-160.0, 0.0), (-40.0, 0.0), (8.0, TOP), (120.0, TOP)]
    me.from_pydata([(x, -34, z) for x, z in pts] + [(x, -80, -14.0) for x, z in pts], [], [(4 + i, 5 + i, 1 + i, i) for i in range(3)])
    me.materials.append(grass)
    S._link(bpy.data.objects.new("rh_side", me))
    zat = lambda x: TOP * min(1.0, max(0.0, (x + 40) / 48.0))
    B = Batch("rh_tower")
    tower(B, 30.0, -16.0, TOP)
    hut, roof = mat("rh_hut", "#e8dcc6", 0.7), mat("rh_roof", "#7d3b33", 0.7)
    B.box((17.0, -13.0, TOP + 3.6), (11.0, 8.0, 7.2), hut)
    B.box((17.0, -13.0, TOP + 7.6), (12.6, 9.6, 0.8), roof)
    B.box((14.0, -8.9, TOP + 2.9), (3.2, 0.3, 5.8), mat("rh_door", "#3a5a78", 0.6))
    B.box((19.2, -8.9, TOP + 4.2), (4.2, 0.3, 2.8), emit_mat("rh_window", "#ffd98a", 1.8))
    fence = mat("rh_fence", "#8a5a38", 0.8)
    for i in range(-16, 14):
        x = i * 3.4
        B.box((x, -4.4, zat(x) + 1.1), (0.4, 0.4, 2.2), fence)
    B.build()
    T = Batch("rh_trees")
    leaf, trunk = mat("pine", "#2f6b48", 0.85), mat("tree_trunk", "#7a4a2c", 0.9)
    for x, y in ((-36, -14), (-28, -24), (-18, -13), (-9, -22), (-46, -20), (2, -27), (46, -24), (54, -12), (62, -28)):
        i = Batch("rh_t")
        lowpoly_pine(i, 0, 0, rng.uniform(1.2, 1.7), leaf, trunk, rot=rng.uniform(0, 1))
        for o in i.build():
            o.location = (x, y, zat(x))
    for _ in range(90):
        x, y = rng.uniform(-260, 260), rng.uniform(-280, -95)
        i = (x, y)
        lowpoly_pine(T, x, y, rng.uniform(1.4, 2.4), leaf, trunk, rot=rng.uniform(0, 1))
    for o in T.build():
        o.location[2] = -14.0
    for j, y in enumerate((-110.0, -150.0, -195.0)):                         # the town below
        for i in range(7):
            K.place(K.M["houses"][(i + j) % 3], (-150.0 + i * 48.0 + j * 17, y, -14.0), yaw=0, scale=0.8, shadows=False)
