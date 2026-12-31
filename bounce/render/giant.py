"""The town giant: a 44-stud ogre in ragged shorts with a road sign round its neck. Joints and acting: moves/giant_moves.py.

Scene prop: dict(kind="giant", track=[channels per frame]) (made by examples/dont_be_late/story.py)."""
import math
import os
import random
import sys

import bpy

import proplib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "moves"))
import giant_moves as G  # noqa: E402

SKIN, LIGHT, DARK = "#74bb3f", "#a3d85f", "#4f8f2c"
CLOTH, PATCH, HAIR, BONE, GUM = "#8a4f2b", "#c2703a", "#2b2233", "#fff3cf", "#8f1626"


def build(track, name="giant"):
    k = proplib.Kit(name)
    J = {}
    for j, (par, off) in G.JOINTS.items():
        e = bpy.data.objects.new("gj_" + j, None)
        bpy.context.scene.collection.objects.link(e)
        e.parent = J[par] if par else k.root
        e.location = off
        J[j] = e
    geo = bpy.data.objects.new("gj_torso_geo", None)               # shrinks toward the neck
    bpy.context.scene.collection.objects.link(geo)
    geo.parent, geo.location = J["torso"], (0, 0, 14)

    def on(parent, *obs):
        for o in obs:
            o.parent = parent
        return obs[0]

    def body(*obs):
        for o in obs:
            o.parent = geo
            o.location.z -= 14
    rng = random.Random(3)
    # ---- body
    body(k.box((17.5, 11, 14.5), (0, 0, 7.4), SKIN, bevel=1.6), k.sphere(8.2, (0, 2.6, 5.2), LIGHT, scale=(.95, .85, .8), segs=36),
         k.box((17.0, 11.6, 6.2), (0, 0, .4), CLOTH, bevel=1.0, rough=.95), k.box((17.6, 12.2, 1.3), (0, 0, 3.0), "#5b3018", bevel=.3, rough=.9),
         k.box((4.2, .5, 3.4), (-3.6, 6.0, .3), PATCH, rot=(0, 9, 0), bevel=.1, rough=.95), k.box((3.2, .5, 2.6), (5.0, 6.0, -.7), "#d9a13f", rot=(0, -12, 0), bevel=.1, rough=.95),
         k.sphere(.7, (0, 9.4, 4.6), DARK, scale=(1, .4, 1)))
    for x in (-6.6, 6.6):                                          # braces
        body(k.box((1.7, .5, 11), (x, 5.6, 8.6), CLOTH, rough=.95, bevel=.12))
    chain = k.torus(6.0, .38, (0, 2.6, 12.6), "#d8d2c4", rot=(-20, 0, 0), seg=40)
    sign = [k.cyl(2.7, .5, (0, 9.4, 10.4), "#ffffff", rot=(90, 22.5, 0), sides=8, bevel=.05), k.cyl(2.4, .56, (0, 9.45, 10.4), "#e0242b", rot=(90, 22.5, 0), sides=8, bevel=.05)]
    t = proplib.S_text("STOP", (0, 9.85, 10.4), 1.55, "#ffffff")
    sign.append(t)
    body(chain, *sign)
    for x, y, z in ((-7, 5.6, 11.5), (7.2, 5.6, 5.4), (8.8, 2, 9)):
        body(k.sphere(.65, (x, y, z), DARK, scale=(1, 1, 1)))
    # ---- legs
    for s, sx in (("R", 1), ("L", -1)):
        on(J["leg" + s], k.box((7.2, 7.6, 8.4), (0, 0, -3.4), SKIN, bevel=1.1), k.box((7.9, 8.6, 4.6), (0, 0, -2.2), CLOTH, bevel=.6, rough=.95))
        for q in range(5):                                          # torn edge of the shorts
            on(J["leg" + s], k.cyl(1.0, 1.7, (-3.0 + 1.5 * q, 4.0, -4.9), CLOTH, rot=(180, 0, 0), r2=.05, sides=4, rough=.95, bevel=0))
        on(J["knee" + s], k.box((6.6, 7.0, 7.0), (0, 0, -3.0), SKIN, bevel=1.1), k.sphere(1.6, (0, 3.2, .4), DARK, scale=(1, .4, 1)))
        on(J["foot" + s], k.box((7.6, 10.4, 2.6), (0, 1.6, -.5), SKIN, bevel=.8))
        for q, x in enumerate((-2.5, 0, 2.5)):
            on(J["foot" + s], k.box((2.3, 2.6, 2.1), (x, 7.1 - .3 * abs(q - 1), -.7), LIGHT, bevel=.6), k.box((1.5, .4, .9), (x, 8.5 - .3 * abs(q - 1), -.2), BONE, bevel=.1))
    # ---- arms
    for s, sx in (("R", 1), ("L", -1)):
        on(J["arm" + s], k.box((5.6, 6.0, 10.6), (sx * .6, 0, -4.4), SKIN, bevel=1.2), k.sphere(1.0, (sx * 3.2, 1.0, -3), DARK))
        on(J["elbow" + s], k.box((6.2, 6.4, 10.2), (sx * .3, 0, -4.4), SKIN, bevel=1.2), k.box((6.7, 6.9, 1.7), (sx * .3, 0, -7.6), "#5b3018", bevel=.2, rough=.9),
           k.box((6.4, 5.0, 3.6), (sx * .3, 0, -10.6), LIGHT, bevel=.8))
        for q, x in enumerate((-2.1, 0, 2.1)):
            on(J["elbow" + s], k.box((1.8, 1.9, 3.0), (sx * .3 + x, 1.6, -12.9), LIGHT, rot=(-14, 0, 0), bevel=.5))
        on(J["elbow" + s], k.box((2.0, 2.0, 2.8), (-sx * 3.0, 0, -11.9), LIGHT, rot=(0, sx * 24, 0), bevel=.5))
    # ---- head: the jaw and the skull both turn on the hinge at the back
    n, sk, jw = J["neck"], J["skull"], J["jaw"]
    on(n, k.box((9, 7, 3), (0, 0, 0), SKIN, bevel=.8), k.box((10.5, 2.0, 8.5), (0, -2.2, 4.6), "#3a0610", bevel=.3))
    on(jw, k.box((15.4, 12.6, 4.6), (0, 6.0, -2.4), SKIN, bevel=1.1), k.box((12.4, 9.6, .5), (0, 6.0, -.1), GUM, bevel=.1), k.box((13.0, 1.4, 2.4), (0, 11.9, -2.9), LIGHT, bevel=.5))
    on(jw, k.box((6.4, 8.4, 1.0), (0, 5.2, .35), "#f0708c", bevel=.4), k.box((.35, 7.0, .2), (0, 5.4, .85), "#c94c69", bevel=.05))
    for q in range(6):
        x = -5.75 + 2.3 * q
        h = 3.6 if q in (1, 4) else 1.7
        on(jw, k.cyl(1.1, h, (x, 11.5, h / 2 - .4), BONE, r2=.75 if h < 3 else .15, sides=6 if h < 3 else 8, bevel=.08))
    for sx in (-1, 1):
        for q in range(3):
            on(jw, k.box((1.2, 2.0, 1.5), (sx * 6.3, 2.6 + 2.6 * q, .5), BONE, bevel=.25))
    on(sk, k.box((14.6, 12.2, 10.0), (0, 5.4, 5.2), SKIN, bevel=1.5), k.box((12.2, 9.4, .5), (0, 5.8, .15), GUM, bevel=.1))
    for q in range(6):
        on(sk, k.box((1.7, 1.2, 1.7), (-5 + 2.0 * q, 10.2, -.35), BONE, bevel=.25))
    for sx in (-1, 1):
        for q in range(3):
            on(sk, k.box((1.2, 1.9, 1.4), (sx * 5.9, 2.8 + 2.5 * q, -.3), BONE, bevel=.25))
        on(sk, k.sphere(2.2, (sx * 8.0, 4.0, 4.8), SKIN, scale=(.5, .75, 1.15)), k.sphere(1.3, (sx * 8.5, 4.6, 4.8), LIGHT, scale=(.4, .6, 1.1)))
        on(sk, k.cyl(1.4, 4.2, (sx * 4.9, 5.4, 11.4), BONE, rot=(0, sx * 22, 0), r2=.12, sides=12))
        on(sk, k.sphere(2.35, (sx * 3.4, 10.7, 6.3), "#ffffff", scale=(1, .55, 1.05), rough=.25, segs=28))
        P = on(sk, k.sphere(1.0, (sx * 3.4, 11.85, 6.1), "#15101c", scale=(1, .35, 1), rough=.2, segs=20))
        P["g"] = "pup" + ("R" if sx > 0 else "L")
        gl = k.sphere(.3, (-.35, 1.2, .4), "#ffffff", rough=.2, emit=.6)
        gl.parent = P
        gl.location = (-.35, .32, .4)
        L = on(sk, k.sphere(2.45, (sx * 3.4, 10.75, 6.3), SKIN, scale=(1.03, .62, 1.08), segs=28))
        L["g"] = "lid" + ("R" if sx > 0 else "L")
        B = on(sk, k.box((5.6, 1.8, 1.7), (sx * 3.3, 11.8, 9.0), HAIR, bevel=.4, rough=.95))
        B["g"] = "brow" + ("R" if sx > 0 else "L")
    on(sk, k.sphere(2.3, (0, 12.0, 3.3), DARK, scale=(1.15, .95, .85), segs=28), k.sphere(1.0, (-4.8, 11.3, 2.5), DARK, scale=(.8, .6, .8)))
    for q in range(26):                                             # a mop of hair
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(0, 1) ** .5
        x, y = 6.0 * r * math.cos(a), 4.6 + 4.8 * r * math.sin(a)
        on(sk, k.cyl(rng.uniform(1.2, 1.9), rng.uniform(3.2, 5.0), (x, y, 11.0), HAIR, rot=(rng.uniform(-28, 28), 6 * x, 0), r2=.08, sides=5, rough=.95, bevel=0))
    animate(k, J, geo, track, sign)
    return k.root


def animate(k, J, geo, track, sign):
    size = [tuple(o.scale) for o in sign]
    look = {o["g"]: o for o in [*J["skull"].children] if "g" in o.keys()}
    home = {n: tuple(o.location) for n, o in look.items()}
    for j in J.values():
        j.rotation_mode = "XYZ"
    for i, c in enumerate(track):
        f = i + 1
        k.root.location = (c["x"], c["y"], 0)
        k.root.rotation_euler = (0, 0, math.radians(c["yaw"]))
        k.root.scale = (max(1e-3, c["all"]),) * 3
        for p in ("location", "rotation_euler", "scale"):
            k.root.keyframe_insert(p, frame=f)
        J["hips"].location = (0, 0, G.HIP + c["up"])
        J["hips"].keyframe_insert("location", frame=f)
        for n, e in G.angles(c).items():
            J[n].rotation_euler = tuple(math.radians(v) for v in e)
            J[n].keyframe_insert("rotation_euler", frame=f)
        for n, o in (("legR", J["legR"]), ("legL", J["legL"]), ("armR", J["armR"]), ("armL", J["armL"]), ("torso", geo), ("head", J["neck"])):
            o.scale = (max(1e-3, c["size_" + n]),) * 3
            o.keyframe_insert("scale", frame=f)
        for o, q in zip(sign, size):                                  # the road sign can be put away when it is in the way
            o.scale = tuple(v * max(1e-3, c["sign"]) for v in q)
            o.keyframe_insert("scale", frame=f)
        for s, sx in (("R", 1), ("L", -1)):
            x, y, z = home["pup" + s]
            o = look["pup" + s]
            o.location = (x + max(-1.2, min(1.2, c["ex"])), y - .12 * abs(c["ex"]), z + max(-1.2, min(1.2, c["ez"])))
            o.scale = (c["pup"], 1, c["pup"])
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("scale", frame=f)
            o = look["lid" + s]                                       # the eyelid comes down from above
            lid = max(0.0, min(1.0, c["lid"]))
            o.scale = (1, 1, max(.02, lid))
            o.location.z = home["lid" + s][2] + 2.5 * (1 - lid)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("scale", frame=f)
            o = look["brow" + s]
            o.rotation_euler = (0, math.radians(sx * c["brow"]), 0)
            o.location.z = home["brow" + s][2] + .03 * c["brow"]
            o.keyframe_insert("rotation_euler", frame=f)
            o.keyframe_insert("location", frame=f)
