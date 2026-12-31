"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import os
import random

import bmesh
import bpy

import sets as S

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0, segs=20):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs * 3 // 5, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def _rod(k, d):
    """Fishing rod held at the origin; d = 1: tip away from the holder, d = -1: held backwards (tip over the shoulder)."""
    c, s = math.cos(math.radians(32)), math.sin(math.radians(32))
    at = lambda u: (0, d * u * c, u * s)                                         # noqa: E731  point along the rod
    tilt = (-(90 - 32) * d, 0, 0)
    k.cyl(0.15, 1.7, at(0.1), "#7c4a24", rot=tilt, sides=12)                     # cork handle
    k.cyl(0.085, 5.6, at(3.2), "#ef4444", rot=tilt, r2=0.035, sides=10, bevel=0.0)
    k.cyl(0.3, 0.28, (0, at(0.7)[1], at(0.7)[2] - 0.3), "#cbd5e1", rot=(0, 90, 0), sides=16)   # reel
    _x, ty, tz = at(6.0)
    drop = 6.2 if d > 0 else 2.6
    k.cyl(0.025, drop, (0, ty, tz - drop / 2), "#f8fafc", sides=6, bevel=0.0)    # line
    if d > 0:
        k.sphere(0.26, (0, ty, tz - drop), "#ef4444")                             # float
        k.sphere(0.2, (0, ty, tz - drop + 0.2), "#ffffff")
    else:
        k.torus(0.2, 0.05, (0, ty, tz - drop - 0.2), "#cbd5e1", rot=(90, 0, 0), seg=16, ring=6)   # hook, in the air


def fishing_rod(k):
    _rod(k, 1)


def fishing_rod_backwards(k):
    _rod(k, -1)


def _hand_fish(k, body, fin):
    """A palm-sized cartoon fish seen from the side (nose toward +x)."""
    for sy in (-1, 1):
        k.sphere(0.17, (0.52, sy * 0.24, 0.72), "#ffffff", scale=(1, 0.6, 1), rough=0.2)
        k.sphere(0.09, (0.56, sy * 0.33, 0.72), "#111111", scale=(1, 0.5, 1), rough=0.2)
    k.sphere(0.6, (0.1, 0, 0.6), body, scale=(1.35, 0.5, 0.85), rough=0.3)
    k.box((0.55, 0.12, 0.55), (-0.85, 0, 0.6), fin, rot=(0, 45, 0), bevel=0.05)
    k.box((0.6, 0.1, 0.3), (0.05, 0, 1.12), fin, bevel=0.04)


def fish(k):
    _hand_fish(k, "#ff8a1f", "#ffd23f")


def fish_blue(k):
    _hand_fish(k, "#2f7df0", "#7dd3fc")


def fish_pink(k):
    _hand_fish(k, "#f25aa3", "#c084fc")


def top_hat(k):
    k.cyl(1.05, 0.14, (0, 0, 0.07), "#17181d", sides=28)
    k.cyl(0.68, 1.3, (0, 0, 0.75), "#17181d", sides=28)
    k.cyl(0.7, 0.26, (0, 0, 0.3), "#22d3ee", sides=28, bevel=0.0)


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


# ------------------------------------------------------------------ drawings come alive (2026-12-22)

def _doodle_lines(k, y, z, s=1.0, face=False):
    """A kid's crayon dog on a page. face=True: on an upright page (x, z), else flat on the floor (x, y)."""
    def ln(x0, v0, x1, v1, c="#7a4a24", w=0.07):
        L, a = math.hypot(x1 - x0, v1 - v0) * s, math.degrees(math.atan2(v1 - v0, x1 - x0))
        mx, mv = (x0 + x1) / 2 * s, (v0 + v1) / 2 * s
        if face:
            k.box((L, 0.03, w), (mx, y, z + mv), c, rot=(0, -a, 0), bevel=0.0)
        else:
            k.box((L, w, 0.03), (mx, y + mv, z), c, rot=(0, 0, a), bevel=0.0)
    for seg in ((-0.5, 0.1, 0.4, 0.2), (0.4, 0.2, 0.4, -0.15), (0.4, -0.15, -0.5, -0.2), (-0.5, -0.2, -0.5, 0.1)):
        ln(*seg)
    for x in (-0.45, -0.25, -0.05, 0.15, 0.35):
        ln(x, -0.18, x + 0.04, -0.6)
    for seg in ((0.4, 0.2, 0.75, 0.45), (0.75, 0.45, 0.8, 0.1), (0.8, 0.1, 0.4, 0.0), (-0.5, 0.1, -0.75, 0.4)):
        ln(*seg)


def sketchbook(k):
    k.box((3.4, 2.3, 0.16), (0, 0, 0.08), "#2563eb", bevel=0.04)
    for sx in (-1, 1):
        k.box((1.55, 2.1, 0.1), (sx * 0.82, 0, 0.2), "#fbfaf4", bevel=0.02)
    for j in range(7):
        k.torus(0.13, 0.03, (0, -0.85 + j * 0.28, 0.24), "#9ca3af", rot=(90, 0, 0), seg=12, ring=6)
    before = set(k.root.children)
    _doodle_lines(k, 0.0, 0.27, 0.8)
    for o in k.root.children:
        if o not in before:
            o.location.x += 0.82


def sketchpad(k):                                    # the same book, held up
    k.box((1.7, 0.14, 2.0), (0, 0, 1.0), "#2563eb", bevel=0.04)
    k.box((1.55, 0.06, 1.8), (0, -0.09, 1.0), "#fbfaf4", bevel=0.01)
    k.box((1.55, 0.06, 1.8), (0, 0.09, 1.0), "#fbfaf4", bevel=0.01)
    _doodle_lines(k, 0.14, 1.05, 0.85, face=True)


def dragon_drawing(k):                               # Kyle's perfect drawing of Inferno, held up
    k.box((2.6, 0.14, 3.0), (0, 0, 1.5), "#7c3aed", bevel=0.04)
    k.box((2.4, 0.06, 2.8), (0, 0.08, 1.5), "#fbfaf4", bevel=0.01)
    me = bpy.data.meshes.new("dragon_page")
    me.from_pydata([(1.15, 0.125, 0.2), (-1.15, 0.125, 0.2), (-1.15, 0.125, 2.8), (1.15, 0.125, 2.8)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    m = bpy.data.materials.new("dragon_page")
    m.use_nodes = True
    tex = m.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(S.ROOT, "assets", "textures", "inferno_drawing.png"), check_existing=True)
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.9
    m.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    me.materials.append(m)
    ob = bpy.data.objects.new("dragon_page", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root


def cat_drawing(k):                                  # Max's "cat", an upright sheet: facing +y
    k.box((2.6, 0.06, 3.0), (0, 0, 1.5), "#fbfaf4", bevel=0.01)
    pts = [(0.95 * math.cos(a) * (1 + 0.1 * math.sin(3 * a)), 0.75 * math.sin(a)) for a in
           [i * math.pi / 9 for i in range(19)]]
    for (x0, v0), (x1, v1) in zip(pts, pts[1:]):
        L, a = math.hypot(x1 - x0, v1 - v0), math.degrees(math.atan2(v1 - v0, x1 - x0))
        k.box((L + 0.05, 0.04, 0.1), ((x0 + x1) / 2, 0.05, 1.4 + (v0 + v1) / 2), "#94602a", rot=(0, -a, 0), bevel=0.0)
    for x, z, r in ((0.3, 1.75, 0.2), (0.62, 1.5, 0.13)):
        k.sphere(r, (x, 0.05, z), "#1b1b22", scale=(1, 0.2, 1))
        k.sphere(r * 0.6, (x, 0.09, z), "#ffffff", scale=(1, 0.2, 1))
    for x in (-0.5, -0.15, 0.2, 0.5):
        k.box((0.09, 0.04, 0.5), (x, 0.05, 0.5), "#1b1b22", bevel=0.0)
    for z in (1.15, 1.35):
        k.box((0.7, 0.04, 0.06), (-0.75, 0.06, z), "#1b1b22", rot=(0, (z - 1.25) * 90, 0), bevel=0.0)
    k.box((0.5, 0.04, 0.08), (-0.1, 0.06, 1.15), "#e11d48", rot=(0, 12, 0), bevel=0.0)


def _pencil(k, L, r=0.17, tip=True):
    k.cyl(r, L, (0, 0, L / 2 + 0.55), "#ffc21a", sides=6, bevel=0.01)
    k.cyl(r * 1.04, 0.18, (0, 0, L + 0.62), "#c0c4cc", sides=12)
    k.cyl(r, 0.25, (0, 0, L + 0.82), "#ff7f9f", sides=12)
    if tip:
        k.cyl(0.03, 0.42, (0, 0, 0.34), "#f0cfa0", r2=r, sides=6, bevel=0.0)
        k.cyl(0.005, 0.16, (0, 0, 0.08), "#22222a", r2=0.045, sides=6, bevel=0.0)
    else:                                            # snapped: a splintered end
        for a in range(5):
            k.cyl(0.01, 0.35, (0.09 * math.cos(a * 1.26), 0.09 * math.sin(a * 1.26), 0.4), "#f0cfa0", r2=0.07, sides=4, bevel=0.0)


def pencil(k):
    _pencil(k, 1.7)


def pencil_stub(k):
    _pencil(k, 0.35, tip=False)


def eraser(k):
    k.box((0.75, 0.45, 0.8), (0, 0, 0.4), "#ff8fab", bevel=0.12)
    k.box((0.8, 0.5, 0.6), (0, 0, 0.95), "#3b82f6", bevel=0.04)


def pee_puddle(k):
    k.cyl(1.0, 0.05, (0, 0, 0.03), "#ffe033", rough=0.1, sides=30, bevel=0.0)
    k.cyl(0.55, 0.05, (0.9, 0.35, 0.028), "#ffe033", rough=0.1, sides=24, bevel=0.0)


def pee_arc(k):                                      # from the dog's side (0, 0, 1.7) to the floor 2.2 to the +x
    for i in range(12):
        u = i / 11
        k.sphere(0.1, (2.2 * u, 0, 1.7 + 0.9 * u - 2.6 * u * u), "#ffe033", rough=0.1)


def _toon_school(k, bites=0):
    """Maple Hill School as a cartoon block, 26 x 10 x 15. bites: how many pieces the dragon has eaten (0-2)."""
    brick, trim, glass = "#c4523f", "#ffffff", "#bfe3ff"
    cols = [i for i in range(-3, 4) if not (bites >= 1 and i >= 2) and not (bites >= 2 and i <= -1)]
    for i in cols:
        x = i * 3.7
        h = 11.0 if not (bites and i in (1, 0)) else (7.5 if i == 1 else 9.0)
        k.box((3.72, 9.0, h), (x, 0, h / 2), brick, rough=0.8, bevel=0.03)
        if h == 11.0:
            k.box((3.75, 9.6, 0.6), (x, 0, 11.2), trim, bevel=0.05)
        for z in (3.2, 8.0):
            if i == 0 and z < 5 or z + 1.5 > h:
                continue
            k.box((2.5, 0.2, 2.7), (x, 4.52, z), trim, bevel=0.03)
            k.box((2.1, 0.2, 2.3), (x, 4.6, z), glass, emit=0.5, bevel=0.0)
        if bites and i in (0, 1, cols[0], cols[-1]):                       # torn edge
            for j in range(4):
                k.box((1.0, 1.0, 1.0), (x - 1.4 + j * 0.95, -2 + 1.4 * j, h + 0.2), brick, rot=(20 * j, 35 * j, 10), rough=0.8)
    if 0 in cols:
        k.box((3.0, 0.3, 4.6), (0, 4.6, 2.3), trim, bevel=0.03)
        k.box((2.5, 0.3, 4.1), (0, 4.7, 2.1), "#1d4ed8", bevel=0.02)
        k.box((4.2, 2.6, 0.4), (0, 5.6, 5.0), trim, bevel=0.06)
    if not bites:
        k.box((9.5, 0.4, 2.2), (0, 4.8, 9.6), "#1d4ed8", bevel=0.05)
        t = S_text("SCHOOL", (0, 5.05, 9.6), 1.7, "#ffffff")
        t.parent = k.root
        k.cyl(0.12, 5.0, (0, 0, 13.6), "#d9dde5", sides=10)
        k.box((2.4, 0.08, 1.4), (1.25, 0, 15.2), "#facc15", bevel=0.01)


def S_text(body, loc, size, color):
    import sets_school
    return sets_school.text(body, loc, size, color)


def toon_school(k):
    _toon_school(k, 0)


def toon_school_bit(k):
    _toon_school(k, 1)


def toon_school_bit2(k):
    _toon_school(k, 2)


def school_rubble(k):
    rng = random.Random(4)
    for i in range(46):
        x, y, s = rng.gauss(0, 6.0), rng.gauss(0, 2.6), rng.uniform(0.6, 1.9)
        c = rng.choice(("#c4523f", "#b14634", "#a83f2f", "#ffffff", "#9aa3ad"))
        k.box((s * 1.3, s, s * 0.8), (x, y, s * 0.35), c, rot=(rng.uniform(-30, 30), rng.uniform(-30, 30), rng.uniform(0, 180)),
              rough=0.85)
    k.box((3.0, 0.3, 4.6), (-1.0, 1.0, 2.3), "#ffffff", bevel=0.03)            # only the front door is left standing
    k.box((2.5, 0.4, 4.1), (-1.0, 1.0, 2.1), "#1d4ed8", bevel=0.02)
    k.box((6.0, 0.4, 2.0), (4.8, 3.6, 1.0), "#1d4ed8", rot=(-18, 9, 4), bevel=0.05)
    t = S_text("SCHO", (4.8, 3.95, 1.05), 1.5, "#ffffff")
    t.rotation_euler.rotate_axis("Z", math.radians(-9))
    t.parent = k.root


SKIN = "#f3c6a5"


def _fist(k, x, z, s=1.0):
    """A child's giant blocky fist, fingers curled toward +y, centred at (x, 0, z); the sleeve goes up."""
    k.box((7.0 * s, 5.0 * s, 6.4 * s), (x, -1.2 * s, z), SKIN, bevel=1.1 * s)
    for i in range(4):
        k.box((1.65 * s, 4.2 * s, 2.0 * s), (x - 2.55 * s + i * 1.7 * s, 1.6 * s, z - (1.6 - 0.25 * i) * s), SKIN,
              rot=(-12, 0, 0), bevel=0.6 * s)
        k.box((1.0 * s, 0.3 * s, 0.9 * s), (x - 2.55 * s + i * 1.7 * s, 3.75 * s, z - (1.9 - 0.25 * i) * s), "#ffdcc6", bevel=0.2 * s)
    k.box((2.0 * s, 4.6 * s, 2.1 * s), (x + 3.6 * s, 1.0 * s, z + 0.8 * s), SKIN, rot=(-10, 0, 24), bevel=0.7 * s)
    k.box((6.0 * s, 4.6 * s, 6.0 * s), (x, -2.4 * s, z + 5.5 * s), SKIN, rot=(14, 0, 0), bevel=1.0 * s)
    k.box((8.4 * s, 7.0 * s, 110.0 * s), (x, -16.2 * s, z + 61.0 * s), "#ff8ac2", rot=(14, 0, 0), bevel=0.8 * s)
    k.box((9.0 * s, 7.6 * s, 1.8 * s), (x, -3.0 * s, z + 8.4 * s), "#ffffff", rot=(14, 0, 0), bevel=0.6 * s)


def giant_pencil(k):                                 # tip at the origin
    n = 12.0
    for (r0, r1, h, z, c) in ((0.05, 0.42, 1.3, 0.65, "#22222a"), (0.42, 1.35, 2.6, 2.6, "#f0cfa0")):
        k.cyl(r0, h, (0, 1.6, z), c, r2=r1, sides=6, bevel=0.0)
    k.cyl(1.35, n, (0, 1.6, 3.9 + n / 2), "#ffc21a", sides=6, bevel=0.03)
    _fist(k, 0, 11.0)


def giant_eraser(k):                                 # rubbing face at z = 0
    k.box((6.0, 4.6, 5.0), (0, 1.0, 2.5), "#ff8fab", bevel=0.8)
    k.box((6.4, 5.0, 6.0), (0, 1.0, 7.0), "#3b82f6", bevel=0.2)
    _fist(k, 0, 10.0)


# ------------------------------------------------------------------ winter (the donkey and the ice)

def _boot(k, blade=False, z=0.0):
    """A big brown boot round an R6 leg end; sole at z. With a blade it stands 0.35 higher."""
    k.box((1.14, 1.16, 0.95), (0, 0, z + 0.62), "#7a4526", bevel=0.12, rough=0.6)
    k.box((1.16, 0.75, 0.5), (0, 0.72, z + 0.38), "#7a4526", bevel=0.16, rough=0.6)
    k.box((1.24, 1.98, 0.18), (0, 0.27, z + 0.09), "#3b2417", bevel=0.05)
    k.box((1.24, 1.26, 0.24), (0, 0, z + 1.12), "#ead9bd", bevel=0.1, rough=0.95)
    for i in range(3):
        k.box((0.7, 0.1, 0.09), (0, 0.6 + 0.02 * i, z + 0.98 - i * 0.17), "#f3d36b", bevel=0.02)
    if blade:
        k.box((0.12, 2.3, 0.22), (0, 0.3, z - 0.2), "#dfe8f2", rough=0.15, bevel=0.02)
        k.box((0.14, 0.4, 0.34), (0, 1.5, z - 0.08), "#dfe8f2", rot=(38, 0, 0), rough=0.15, bevel=0.02)
        for y in (-0.35, 0.85):
            k.box((0.3, 0.26, 0.3), (0, y, z - 0.08), "#8b95a3", rough=0.3, bevel=0.03)


def wear(kind, arg, parts):
    """-> [(body part, root)]: "scarf[:#colour]", "boots", "skates", "hat[:#colour]" on an R6 body (part-centred space)."""
    out = []
    if kind in ("boots", "skates"):
        for part in ("Left Leg", "Right Leg"):
            k = Kit("wear_" + kind)
            _boot(k, kind == "skates", -1.03)
            out.append((part, k.root))
    elif kind == "scarf":
        c, k = arg or "#d7263d", Kit("wear_scarf")
        k.box((1.66, 1.42, 0.42), (0, 0.02, 1.02), c, bevel=0.16, rough=0.95)
        k.box((0.46, 0.2, 1.35), (0.42, 0.62, 0.35), c, rot=(-3, 5, 0), bevel=0.07, rough=0.95)
        k.box((0.47, 0.22, 0.16), (0.36, 0.64, -0.05), "#ffffff", rot=(-3, 5, 0), bevel=0.03, rough=0.95)
        out.append(("Torso", k.root))
    elif kind == "hat":
        c, k = arg or "#2f6fb0", Kit("wear_hat")
        k.cyl(0.86, 0.6, (0, -0.05, 0.78), c, r2=0.6, sides=18, bevel=0.12, rough=0.95)
        k.cyl(0.92, 0.32, (0, -0.05, 0.5), "#ffffff", sides=18, bevel=0.1, rough=0.95)
        k.sphere(0.27, (0, -0.05, 1.22), "#ffffff", rough=0.95)
        out.append(("Head", k.root))
    elif kind == "cape":
        c, k = arg or "#d7263d", Kit("wear_cape")
        k.box((2.1, 0.34, 0.34), (0, -0.52, 0.94), c, bevel=0.1, rough=0.9)
        k.box((2.0, 0.14, 1.7), (0, -0.82, 0.12), c, rot=(-14, 0, 0), bevel=0.05, rough=0.9)
        k.box((2.35, 0.14, 1.7), (0, -1.42, -1.38), c, rot=(-28, 0, 0), bevel=0.05, rough=0.9)
        for x in (-0.72, 0.72):
            k.box((0.34, 1.3, 0.2), (x, 0, 1.03), c, bevel=0.06, rough=0.9)
        out.append(("Torso", k.root))
    elif kind == "nose":                              # a button nose, big enough to dance on (Roblox faces have none)
        c, k = arg or "#ffcc99", Kit("wear_nose")
        k.sphere(0.115, (0, 0.66, -0.07), c, scale=(1.0, 1.7, 0.95), rough=0.62, segs=32)
        for x in (-0.085, 0.085):
            k.sphere(0.062, (x, 0.66, -0.1), c, scale=(1.0, 1.4, 0.9), rough=0.62, segs=24)
            k.sphere(0.03, (x * 0.8, 0.72, -0.148), "#7a3b32", scale=(1, 1.3, 0.6), rough=0.9, segs=16)
        out.append(("Head", k.root))
    else:
        raise ValueError("unknown thing to wear %r" % kind)
    return out


def boot(k):
    _boot(k)


def boot_skate(k):
    _boot(k, True, 0.33)


def skate_blade(k):
    k.box((0.14, 2.3, 0.3), (0, 0, 0.17), "#dfe8f2", rough=0.15, bevel=0.02)
    k.box((0.14, 0.45, 0.4), (0, 1.2, 0.33), "#dfe8f2", rot=(38, 0, 0), rough=0.15, bevel=0.02)
    for y in (-0.6, 0.6):
        k.box((0.34, 0.3, 0.3), (0, y, 0.45), "#a2572c", bevel=0.03)


def hammer(k):
    k.cyl(0.1, 1.9, (0, 0, 0.95), "#a8703f", sides=10)
    k.box((0.42, 1.05, 0.42), (0, 0.1, 1.95), "#8b95a3", rough=0.3, bevel=0.06)


def workbench(k):
    k.box((4.6, 2.0, 0.3), (0, 0, 2.25), "#a8703f", bevel=0.05)
    for x in (-2.0, 2.0):
        for y in (-0.75, 0.75):
            k.box((0.3, 0.3, 2.1), (x, y, 1.05), "#5b3a26", bevel=0.04)
    k.box((4.0, 0.2, 0.5), (0, 0.75, 1.8), "#5b3a26", bevel=0.03)


def danger_sign(k):
    k.box((0.36, 0.3, 4.6), (0, -0.1, 2.3), "#7a4f2e", bevel=0.05)
    k.box((4.4, 0.28, 2.5), (0, 0.12, 3.9), "#f2c230", bevel=0.08)
    k.box((4.7, 0.2, 2.8), (0, 0.06, 3.9), "#3b2417", bevel=0.08)
    for body, z, sz in (("DANGER!", 4.35, 0.95), ("ICE", 3.3, 0.95)):
        t = S_text(body, (0, 0.3, z), sz, "#b3201f")
        t.parent = k.root
    k.box((4.6, 0.6, 0.24), (0, 0.06, 5.36), "#ffffff", bevel=0.1)


def ice_crack(k):                                    # a star of cracks where someone landed; lies flat on the ice
    rng = random.Random(5)
    for i in range(9):
        a = i * 40 + rng.uniform(-14, 14)
        x = y = 0.0
        for j in range(rng.choice((2, 3, 4))):
            L = rng.uniform(0.6, 1.2)
            dx, dy = math.cos(math.radians(a)) * L, math.sin(math.radians(a)) * L
            k.box((L + 0.06, 0.13 - 0.025 * j, 0.02), (x + dx / 2, y + dy / 2, 0.02), "#f4fbff", rot=(0, 0, a), bevel=0.0)
            x, y, a = x + dx, y + dy, a + rng.uniform(-38, 38)


# ------------------------------------------------------------------ superpowers

def _glow(k, ob, color, strength, alpha=1.0):
    """Give a part a pure glowing material that night haze does not dim."""
    ob.data.materials.clear()
    ob.data.materials.append(S.emit_mat("glow_%s_%s" % (color.strip("#"), strength), color, strength, alpha))
    ob.visible_shadow = False
    return ob


def meteor(k):
    """A burning rock 18 across, middle at z = 9, flames streaming up (tilt it with the path's pitch and yaw)."""
    rng, R = random.Random(4), 8.6
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=R)
    for v in bm.verts:
        n = v.co.normalized()
        v.co *= 1.0 + 0.07 * math.sin(3.1 * n.x + 1.7) * math.sin(4.3 * n.y) + 0.05 * math.sin(6.0 * n.z + 2 * n.x) + rng.uniform(-0.022, 0.022)
    edges = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for e in bm.edges]
    rock = k._ob(bm, "#5a3f38", (0, 0, 9), (0, 0, 0), 0.95, 0.0, 0.0, False)
    rock.data.materials.clear()
    m = S.mat("meteor_rock", "#5a3f38", 0.95)
    m["no_haze"] = True
    rock.data.materials.append(m)
    nodes = {}                                        # lava cracks: walks along the edges of the rock
    for a, b in edges:
        for p, q in ((a, b), (b, a)):
            nodes.setdefault(tuple(round(v, 3) for v in p), []).append((p, q))
    keys = sorted(nodes)
    for _ in range(26):
        p, prev = rng.choice(keys), None
        for j in range(rng.choice((3, 4, 5))):
            a, b = rng.choice([e for e in nodes[p] if tuple(round(v, 3) for v in e[1]) != prev])
            mid, d = (a + b) / 2 * 1.004, b - a
            ob = k.box((0.42 - 0.05 * j, 0.42 - 0.05 * j, d.length + 0.2), (mid.x, mid.y, mid.z + 9), "#ff7a1a", bevel=0.0)
            ob.rotation_mode = "QUATERNION"
            ob.rotation_quaternion = d.to_track_quat("Z", "Y")
            _glow(k, ob, "#ff8a1f", 3.2)
            prev, p = p, tuple(round(v, 3) for v in b)
    for i in range(15):                               # flames
        a, r = 2 * math.pi * i / 15 + rng.uniform(-0.15, 0.15), rng.uniform(5.2, 7.6)
        h = rng.uniform(9, 19)
        c = ("#ff5a14", "#ff8a1f", "#ffc531")[i % 3]
        _glow(k, k.cyl(rng.uniform(1.5, 2.5), h, (r * math.cos(a), r * math.sin(a), 11.5 + h / 2), c, r2=0.05, sides=7, bevel=0.0), c, 1.9)
    for r, h, c in ((5.4, 27, "#ff8a1f"), (3.4, 32, "#ffc531")):
        _glow(k, k.cyl(r, h, (0, 0, 15 + h / 2), c, r2=0.05, sides=8, bevel=0.0), c, 1.9)
    lt = S.point((0, 0, -2.5), "#ff8a3a", 5200.0, 4.0)
    lt.parent = k.root


def bus(k):
    import sets_school
    sets_school.school_bus((0, 0, 0), 0).parent = k.root


def car(k):                                           # front toward +y
    red, dark, glass = "#e0322f", "#1b1b1f", "#233a55"
    k.box((5.0, 11.0, 1.7), (0, 0, 1.75), red, bevel=0.3, rough=0.3)
    k.box((4.4, 5.6, 1.7), (0, -0.6, 3.35), red, bevel=0.35, rough=0.3)
    k.box((4.0, 0.2, 1.2), (0, 2.2, 3.35), glass, rough=0.1, bevel=0.03)
    k.box((4.0, 0.2, 1.2), (0, -3.42, 3.35), glass, rough=0.1, bevel=0.03)
    for x in (-2.18, 2.18):
        for y in (-1.95, 0.75):
            k.box((0.16, 2.2, 1.1), (x, y, 3.35), glass, rough=0.1, bevel=0.03)
        for y in (-3.4, 3.4):
            k.cyl(1.15, 0.9, (x * 1.07, y, 1.15), dark, rot=(0, 90, 0), sides=20)
            k.cyl(0.55, 0.95, (x * 1.09, y, 1.15), "#d6dbe2", rot=(0, 90, 0), sides=14, rough=0.25)
        k.box((0.9, 0.12, 0.5), (x * 0.78, 5.5, 2.0), "#fff6cf", emit=1.6)
        k.box((0.9, 0.12, 0.4), (x * 0.78, -5.5, 2.0), "#ff4040", emit=0.6)
    k.box((5.1, 0.4, 0.6), (0, 5.45, 1.15), "#d6dbe2", rough=0.25)


def _baby(k, suit, skin, hair, z=0.0, flat=False):
    def P(x, y, zz):                                  # flat = flying on its tummy, head toward +y
        return (x, zz - 0.9, z + 0.8 - y) if flat else (x, y, z + zz)

    def B(sx, sy, sz):
        return (sx, sz, sy) if flat else (sx, sy, sz)
    k.box(B(0.95, 0.7, 0.95), P(0, 0, 0.72), suit, bevel=0.16, rough=0.8)
    for x in (-0.3, 0.3):
        k.box(B(0.4, 0.45, 0.55), P(x, -0.05 if flat else 0.35, 0.1 if flat else 0.25), suit, bevel=0.12, rough=0.8)
        k.box(B(0.32, 0.36, 0.75), P(x * 2.15, 0.05, 1.35 if flat else 0.72), skin, bevel=0.1, rough=0.7)
    k.box((1.15, 1.05, 1.0), (0, 1.0, z + 1.15) if flat else (0, 0.05, z + 1.65), skin, bevel=0.26, rough=0.7)
    fy, fz = (1.54, 1.15) if flat else (0.59, 1.65)
    for x in (-0.24, 0.24):
        k.box((0.14, 0.05, 0.24), (x, fy, z + fz + 0.08), "#111111", bevel=0.02)
    k.box((0.34, 0.05, 0.09), (0, fy, z + fz - 0.2), "#111111", bevel=0.02)
    k.sphere(0.5, (0, (0.95 if flat else 0.0), z + fz + 0.55), hair, scale=(1.05, 1.0, 0.62), rough=0.95)


def baby(k):                                          # little Milo
    _baby(k, "#8b3fd1", "#8d5a3c", "#1d1a1c")


def baby_hero(k):                                     # flies toward +y
    _baby(k, "#ff7ab8", "#f3c6a5", "#e8b04a", flat=True)
    k.box((1.2, 2.0, 0.1), (0, -0.75, 1.45), "#ffd23f", rot=(-10, 0, 0), bevel=0.03, rough=0.9)


def _machine(k, digits, wide=False):
    """A trolley with a screen and an antenna; the screen only has room for one number."""
    k.box((4.6, 2.6, 2.6), (0, 0, 2.0), "#e8edf3", bevel=0.2)
    k.box((4.2, 0.2, 1.6), (0, 1.3, 1.95), "#3aa6a0", bevel=0.06)
    for i, c in enumerate(("#ff5d5d", "#ffd23c", "#4ade80")):
        k.cyl(0.24, 0.24, (-1.3 + i * 0.7, 1.46, 2.3), c, rot=(90, 0, 0), sides=14, emit=0.5)
    k.box((1.5, 0.14, 0.24), (-0.6, 1.42, 1.55), "#1f2937", bevel=0.03)
    k.box((1.1, 0.14, 0.9), (1.25, 1.42, 1.95), "#1f2937", bevel=0.03)
    for x in (-1.8, 1.8):
        for y in (-0.9, 0.9):
            k.cyl(0.42, 0.3, (x, y, 0.42), "#1b1b1f", rot=(0, 90, 0), sides=16)
    k.box((0.5, 0.5, 0.5), (0, 0, 3.4), "#94a3b8", bevel=0.04)
    w, h = (8.6, 4.5) if wide else (2.5, 2.4)
    k.box((w, 0.9, h), (0, 0, 3.5 + h / 2), "#334155", bevel=0.16)
    k.box((w - 0.5, 0.12, h - 0.5), (0, 0.44, 3.5 + h / 2), "#06130c", bevel=0.03)
    rows = digits.split()
    for i, row in enumerate(rows):
        t = S_text(row, (0, 0.54, 3.52 + h / 2 + (0.95 if i == 0 else -0.95) * (len(rows) > 1)), 2.0, "#5bff8a")
        t.parent = k.root
        _glow(k, t, "#5bff8a", 2.4)
    k.cyl(0.06, 1.0, (0, 0, 3.8 + h), "#94a3b8", sides=8)
    k.sphere(0.2, (0, 0, 4.3 + h), "#ff5d5d", emit=1.0)


def power_machine(k):
    _machine(k, "?")


def power_machine_zero(k):
    _machine(k, "0")


def power_machine_billion(k):
    _machine(k, "1,000, 000,000", True)


def force_shield(k):                                  # glowing rings between a raised hand and what it stops
    for R, r, z, c in ((0.9, 0.12, 0.0, "#ffffff"), (1.7, 0.11, 0.18, "#ffe27a"), (2.5, 0.09, 0.4, "#ffc531")):
        _glow(k, k.torus(R, r, (0, 0, z), c, seg=36, ring=8), c, 5.0)
    S.point((0, 1.5, -0.4), "#ffe2a0", 420.0, 1.0).parent = k.root


def power_aura(k):                                    # golden rays standing round someone; middle at the feet
    rng = random.Random(9)
    for i in range(16):
        a, h = 2 * math.pi * i / 16, rng.uniform(3.0, 7.0)
        if math.sin(a) > 0.25:                        # none in front of the face
            continue
        c = ("#ffd23f", "#fff1b0")[i % 2]
        _glow(k, k.box((0.16, 0.16, h), (3.1 * math.cos(a), 3.1 * math.sin(a), h / 2 + rng.uniform(0.1, 1.5)), c, bevel=0.0), c, 4.0)
    for R in (2.6, 3.7):
        _glow(k, k.torus(R, 0.1, (0, 0, 0.3), "#ffd23f", seg=40, ring=8), "#ffd23f", 5.0)
    S.point((0, 3.2, 3.0), "#ffe08a", 260.0, 1.5).parent = k.root


# ------------------------------------------------------------------ 8:04 (the end of the world)

def _radio(k, on):
    wood, dark, cream = "#8a4b2a", "#2b1c16", "#f0dfb8"
    k.box((2.6, 1.0, 1.7), (0, 0, 0.95), wood, bevel=0.22, rough=0.4)
    k.box((1.25, 0.1, 1.2), (-0.55, 0.5, 0.95), cream, bevel=0.05, rough=0.8)
    for i in range(6):
        k.box((1.1, 0.06, 0.07), (-0.55, 0.57, 0.5 + 0.18 * i), "#b89a68", bevel=0.01)
    d = k.box((0.95, 0.1, 0.55), (0.68, 0.5, 1.25), "#ffd27a" if on else "#5b4a35", bevel=0.04)
    if on:
        _glow(k, d, "#ffcf6e", 3.0)
        S.point((0.4, 1.6, 1.4), "#ffbe5c", 90.0, 0.4).parent = k.root
    k.box((0.05, 0.05, 0.5), (0.8, 0.57, 1.25), "#d7263d", bevel=0.0)
    for x in (0.42, 0.94):
        k.cyl(0.19, 0.2, (x, 0.57, 0.6), dark, rot=(90, 0, 0), sides=16)
    k.cyl(0.035, 2.0, (1.45, -0.2, 2.6), "#cfd6df", rot=(0, 22, 0), sides=8, rough=0.2)
    k.sphere(0.08, (1.83, -0.2, 3.52), "#cfd6df")
    for x in (-1.0, 1.0):
        k.box((0.3, 0.8, 0.12), (x, 0, 0.06), dark, bevel=0.02)


def old_radio(k):
    _radio(k, False)


def old_radio_on(k):
    _radio(k, True)


def _clock(k, txt):
    k.box((3.0, 0.9, 1.4), (0, 0, 0.75), "#23262f", bevel=0.18)
    k.box((2.7, 0.08, 1.1), (0, 0.45, 0.77), "#140506", bevel=0.03)
    t = S_text(txt, (0, 0.52, 0.77), 1.12, "#ff3b30")
    t.parent = k.root
    _glow(k, t, "#ff3b30", 3.5)


def clock_803(k):
    _clock(k, "8:03")


def clock_804(k):
    _clock(k, "8:04")


def cake(k):
    k.cyl(1.3, 0.1, (0, 0, 0.05), "#f7f7f4", sides=32, rough=0.2)
    k.cyl(1.1, 0.8, (0, 0, 0.5), "#7a4326", sides=32, rough=0.7, bevel=0.08)
    k.cyl(1.14, 0.2, (0, 0, 0.95), "#ff8fc0", sides=32, rough=0.4, bevel=0.08)
    k.cyl(0.72, 0.65, (0, 0, 1.35), "#7a4326", sides=28, rough=0.7, bevel=0.06)
    k.cyl(0.76, 0.18, (0, 0, 1.72), "#fff4e6", sides=28, rough=0.4, bevel=0.06)
    for i in range(10):
        a = i * math.pi / 5
        k.sphere(0.13, (0.98 * math.cos(a), 0.98 * math.sin(a), 1.1), "#fff4e6")
    for i in range(6):
        a = i * math.pi / 3
        k.sphere(0.12, (0.6 * math.cos(a), 0.6 * math.sin(a), 1.86), "#e02437", rough=0.2)
    k.sphere(0.2, (0, 0, 1.95), "#e02437", rough=0.2)


def place_setting(k):
    k.cyl(0.75, 0.08, (0, 0, 0.04), "#fbfbf8", sides=24, rough=0.25)
    k.cyl(0.5, 0.03, (0, 0, 0.09), "#dfe8f2", sides=24, rough=0.25)
    k.box((0.1, 0.9, 0.05), (-0.95, 0, 0.03), "#cfd6df", rough=0.2, bevel=0.01)
    k.box((0.1, 0.9, 0.05), (0.95, 0, 0.03), "#cfd6df", rough=0.2, bevel=0.01)


def missing_poster(k):
    k.box((2.0, 0.06, 2.7), (0, 0, 1.35), "#fffdf5", bevel=0.01, rough=0.9)
    k.box((2.0, 0.02, 0.62), (0, 0.04, 2.37), "#d7263d", bevel=0.0)
    S_text("MISSING", (0, 0.07, 2.37), 0.42, "#ffffff").parent = k.root
    k.box((1.24, 0.03, 1.24), (0, 0.04, 1.36), "#bcd9f2", bevel=0.0)
    k.box((0.66, 0.05, 0.62), (0, 0.06, 1.4), "#f3c6a5", bevel=0.05)
    k.box((0.76, 0.07, 0.24), (0, 0.06, 1.72), "#4a2c1a", bevel=0.05)
    k.box((0.9, 0.05, 0.3), (0, 0.06, 0.9), "#e0322f", bevel=0.03)
    for x in (-0.15, 0.15):
        k.box((0.07, 0.03, 0.14), (x, 0.1, 1.44), "#111111", bevel=0.0)
    k.box((0.24, 0.03, 0.05), (0, 0.1, 1.24), "#111111", bevel=0.0)
    S_text("LEO", (0, 0.07, 0.42), 0.56, "#111111").parent = k.root


def desk_mic(k):
    k.cyl(0.38, 0.12, (0, 0, 0.06), "#1f2430", sides=20)
    k.cyl(0.06, 1.0, (0, 0, 0.6), "#cfd6df", sides=10, rough=0.2)
    k.cyl(0.27, 0.75, (0, 0.05, 1.45), "#cfd6df", sides=18, rough=0.25, bevel=0.12)
    for i in range(4):
        k.torus(0.275, 0.022, (0, 0.05, 1.22 + i * 0.15), "#3b4252", seg=18, ring=6)


def hand_mic(k):
    k.cyl(0.13, 0.9, (0, 0, 0.45), "#1f2430", sides=14)
    k.sphere(0.28, (0, 0, 1.1), "#cfd6df", rough=0.3)
    k.cyl(0.2, 0.08, (0, 0, 0.9), "#d7263d", sides=14)


def signal_ring(k):                                   # upright circle facing +y: grow it along a path's scale
    _glow(k, k.torus(1.0, 0.035, (0, 0, 0), "#7fe3ff", rot=(90, 0, 0), seg=48, ring=6), "#7fe3ff", 3.5)


def red_ring(k):                                      # flat on the ground: the flash racing across the town
    _glow(k, k.torus(1.0, 0.05, (0, 0, 0.1), "#ff3a1e", seg=64, ring=8), "#ff3a1e", 6.0)
    _glow(k, k.torus(0.93, 0.03, (0, 0, 0.16), "#ffd0a0", seg=64, ring=8), "#ffd0a0", 6.0)


def music_note(k):
    c = "#ffb81f"
    for x in (-0.3, 0.3):
        _glow(k, k.sphere(0.2, (x, 0, 0.2), c, scale=(1.2, 0.6, 0.85)), c, 1.15)
        _glow(k, k.box((0.08, 0.1, 0.95), (x + 0.17, 0, 0.65), c, bevel=0.01), c, 1.15)
    _glow(k, k.box((0.68, 0.1, 0.18), (0.17, 0, 1.12), c, bevel=0.01), c, 1.15)


def _air(k, on):
    k.box((4.2, 0.3, 1.5), (0, 0, 0.75), "#1b1d25", bevel=0.08)
    p = k.box((3.9, 0.08, 1.2), (0, 0.16, 0.75), "#ff2b2b" if on else "#4b1a1c", bevel=0.03)
    t = S_text("ON AIR", (0, 0.24, 0.75), 0.86, "#ffffff" if on else "#8a5a5a")
    t.parent = k.root
    if on:
        _glow(k, p, "#ff2b2b", 1.8)
        _glow(k, t, "#ffffff", 3.0)
        S.point((0, 1.8, 0.4), "#ff4a3c", 160.0, 0.6).parent = k.root


def on_air(k):
    _air(k, True)


def on_air_off(k):
    _air(k, False)


# ------------------------------------------------------------------ "My Giant Little Sister"

def _town(k, fn, *a, **kw):
    def add(c, s, col, rot=(0, 0, 0)):
        k.box(s, c, col, rot=rot, rough=0.7, bevel=0.12)
    fn(add, *a, **kw)


def town_house(k):
    import town_kit as T
    _town(k, T.house, "#ffd166")


def town_roof(k):                                     # base at z 0: put it at z 14 on a town_house
    import town_kit as T
    _town(k, T.stepped_roof, "#d6453d")


def _shop(k, wall, awn, sign, h=15.0):
    import town_kit as T
    _town(k, T.shop, wall, awn, h=h)
    S_text(sign, (0, 0.95, 11.9), 3.0, "#ffffff").parent = k.root


def town_shop_toys(k):
    _shop(k, "#8fd3ff", "#d6453d", "TOYS")


def town_shop_burger(k):
    _shop(k, "#fff1d0", "#ef8a17", "BURGERS")


def town_shop_sweets(k):
    _shop(k, "#f7b2d9", "#7a4b9e", "SWEETS")


def town_school(k):
    import town_kit as T
    _town(k, T.school)
    S_text("SCHOOL", (0, 2.1, 19.0), 3.4, "#d0352c").parent = k.root
    k.cyl(2.6, 0.5, (0, 2.0, 25.0), "#ffffff", rot=(90, 0, 0), sides=28)
    k.box((0.35, 0.3, 1.9), (0, 2.4, 25.8), "#1d2433")
    k.box((1.4, 0.3, 0.35), (0.6, 2.4, 25.0), "#1d2433")


def town_rubble(k):
    import town_kit as T
    _town(k, T.rubble, random.Random(8))


def roof_bits(k):                                     # flying lumps of roof: grow the scale along the path to spread them
    r = random.Random(3)
    for i in range(26):
        a, q = r.uniform(0, 6.283), r.uniform(0.5, 1.0) * 11
        s = r.uniform(1.0, 3.4)
        k.box((s, s * 0.8, s * 0.5), (math.cos(a) * q, math.sin(a) * q, r.uniform(-4, 7)), r.choice(("#d6453d", "#d6453d", "#b5563f", "#ffd166", "#ffffff")),
              rot=(r.uniform(0, 180), r.uniform(0, 180), 0), rough=0.7)


def toy_brick(k):                                     # the one Dad stands on
    k.box((1.5, 0.76, 0.44), (0, 0, 0.22), "#e0261f", rough=0.25, bevel=0.03)
    for x in (-0.56, -0.19, 0.19, 0.56):
        for y in (-0.19, 0.19):
            k.cyl(0.12, 0.12, (x, y, 0.49), "#e0261f", sides=18, rough=0.25, bevel=0.02)


def _plate(k, z=0.0):
    k.cyl(1.15, 0.1, (0, 0, z + 0.05), "#ffffff", sides=32, rough=0.2)
    k.torus(1.1, 0.06, (0, 0, z + 0.1), "#7fc4ff", seg=36, ring=8, rough=0.2)


def cake_slice(k):
    _plate(k)
    for z, h, c in ((0.36, 0.5, "#7a4326"), (0.66, 0.12, "#ff8fc0"), (0.92, 0.42, "#7a4326"), (1.2, 0.18, "#ff8fc0")):
        k.cyl(0.95, h, (0, -0.1, z), c, sides=3, rough=0.6, bevel=0.03)
    k.sphere(0.2, (0, 0.05, 1.42), "#e02437", rough=0.2)
    k.cyl(0.05, 0.6, (0.25, -0.3, 1.5), "#7fd3ff", sides=10)


def cake_crumbs(k):                                   # all that is left of it
    _plate(k)
    r = random.Random(2)
    for i in range(15):
        a, q = r.uniform(0, 6.283), r.uniform(0.1, 0.9)
        s = r.uniform(0.06, 0.17)
        k.box((s, s, s * 0.8), (q * math.cos(a), q * math.sin(a), 0.14), r.choice(("#7a4326", "#7a4326", "#ff8fc0")), rot=(0, 0, r.uniform(0, 90)), bevel=0.02)
    k.box((0.1, 1.1, 0.05), (0.75, 0.1, 0.16), "#cfd6df", rot=(0, 0, 24), rough=0.2, bevel=0.01)


def fridge_shell(k):                                  # seen from its own back wall, looking out along +y; no back
    c = "#eef4fa"
    k.box((0.3, 3.4, 8.0), (-2.35, 0, 4.0), c)
    k.box((0.3, 3.4, 8.0), (2.35, 0, 4.0), c)
    k.box((5.0, 3.4, 0.3), (0, 0, 8.0), c)
    k.box((5.0, 3.4, 0.4), (0, 0, 0.2), c)
    k.box((4.5, 3.0, 0.14), (0, 0, 2.2), "#cfe6f7", rough=0.1)
    k.box((4.5, 3.0, 0.14), (0, 0, 5.4), "#cfe6f7", rough=0.1)
    k.box((0.7, 0.7, 1.7), (-1.35, 1.0, 3.15), "#ffffff")                       # milk
    k.box((0.72, 0.72, 0.55), (-1.35, 1.0, 3.1), "#3f8fe0")
    k.box((0.3, 0.3, 0.2), (-1.35, 1.0, 4.08), "#e0442f")
    k.cyl(0.36, 1.1, (1.3, 0.9, 2.85), "#e0442f", sides=16, rough=0.2)          # jam
    k.cyl(0.38, 0.2, (1.3, 0.9, 3.5), "#ffffff", sides=16)
    for i in range(5):                                                          # eggs
        k.sphere(0.24, (-1.1 + i * 0.55, 0.9, 5.76), "#f3d3b0", scale=(1, 1, 1.25))
    S.point((0, -0.6, 4.9), "#eaf6ff", 10.0, 0.4).parent = k.root


def fridge_door(k):                                   # hinged at x = 0, 4.7 wide
    k.box((4.8, 0.4, 7.9), (2.4, 0, 4.0), "#eef4fa", bevel=0.1)
    k.box((0.3, 0.4, 2.2), (4.3, 0.35, 4.4), "#ccd4dd", rough=0.25)


def test_paper(k):                                    # lies flat, reads from +y
    k.box((3.0, 4.0, 0.05), (0, 0, 0.03), "#fffdf5", bevel=0.0)
    for i in range(6):
        k.box((2.3, 0.07, 0.02), (0, 1.2 - i * 0.5, 0.065), "#8fa3c4", bevel=0.0)
    t = S_text("F-", (0.1, -0.3, 0.09), 2.4, "#e01f1f")
    t.rotation_euler = (0, 0, math.radians(180))
    t.parent = k.root


def cloud(k):
    for x, y, z, s in ((0, 0, 0, 9), (-8, 1, -1.5, 6.5), (8, -1, -1.2, 7), (-14, 0, -2.6, 4), (14.5, 0, -2.4, 4.4), (3, 2, 4, 6), (-4, -1, 3.4, 5.4)):
        k.sphere(s, (x, y, z), "#ffffff", scale=(1.1, 0.8, 0.72), rough=1.0, emit=0.35, segs=20)


def giant_bogey(k):                                   # hangs from its top (z 0), 4 studs of green
    g = "#86d419"
    for x, y, z, r, sc in ((0, 0, -0.4, 0.8, (1, 1, 1.5)), (0.1, 0.1, -1.7, 1.15, (1, 1, 1.2)), (0, 0.2, -3.0, 1.7, (1.1, 1, 0.95)), (-0.9, 0.5, -2.7, 0.8, (1, 1, 1)),
                           (1.0, 0.3, -3.3, 0.8, (1, 1, 1.1)), (0.2, 0.3, -4.7, 0.45, (1, 1, 1.9))):
        k.sphere(r, (x, y, z), g, scale=sc, rough=0.08, segs=28)
    for x, z, r in ((-0.5, -2.2, 0.16), (0.7, -2.6, 0.12), (0.1, -1.4, 0.1)):
        k.sphere(r, (x, 1.55, z), "#d6ff8a", rough=0.05)


def bogey_splat(k):                                   # slime flung out by the landing: grow the scale along the path
    r = random.Random(6)
    for i in range(22):
        a = r.uniform(0, 6.283)
        q = r.uniform(1.2, 3.0)
        k.sphere(r.uniform(0.12, 0.38), (q * math.cos(a), r.uniform(-0.4, 1.2), q * math.sin(a)), "#86d419", rough=0.08, segs=12)


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "town_house town_roof town_shop_toys town_shop_burger town_shop_sweets town_school town_rubble roof_bits toy_brick cake_slice cake_crumbs fridge_shell fridge_door test_paper cloud giant_bogey bogey_splat "
    "old_radio old_radio_on clock_803 clock_804 cake place_setting missing_poster desk_mic hand_mic signal_ring red_ring music_note on_air on_air_off "
    "controller mug knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon "
    "sketchbook sketchpad dragon_drawing cat_drawing pencil pencil_stub eraser pee_puddle pee_arc toon_school toon_school_bit "
    "toon_school_bit2 school_rubble giant_pencil giant_eraser "
    "meteor bus car baby baby_hero power_machine power_machine_zero power_machine_billion force_shield power_aura "
    "boot boot_skate skate_blade hammer workbench danger_sign ice_crack "
    "fishing_rod fishing_rod_backwards fish fish_blue fish_pink top_hat").split()}


def build(name, parent=None):
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root
