"""Chunky toy-town buildings, used both by the giant_town set (merged into batches) and as props that giants can wreck.

Every builder calls add(centre, size, colour): base at z = 0, front facing +y, centred on x = 0, y = 0 at the front wall.
"""

WALLS = ("#ffd166", "#ff9f80", "#8fd3ff", "#b8e986", "#f7b2d9", "#c9b6ff", "#fff1d0", "#ffb35c")
ROOFS = ("#d6453d", "#3f6fd1", "#7a4b9e", "#2f9e8f", "#a5522d")
WIN, TRIM, WOOD = "#bfe8ff", "#ffffff", "#7a4a2c"


def house(add, wall, roof=None, w=22.0, d=18.0, h=14.0):
    add((0, -d / 2, h / 2), (w, d, h), wall)
    add((0, -d / 2, 0.5), (w + 0.8, d + 0.8, 1.0), "#d9d3de")
    n = 2 if h > 18 else 1
    for k in range(n):
        z = h * (0.55 if n == 1 else (0.3, 0.76)[k])
        for x in (-0.3, 0.3):
            add((x * w, 0.1, z), (5.4, 0.4, 5.0), TRIM)
            add((x * w, 0.25, z), (4.4, 0.4, 4.0), WIN)
            add((x * w, 0.5, z), (0.3, 0.2, 4.0), TRIM)
        for y in (-0.3, -0.7):
            for sx in (-1, 1):
                add((sx * (w / 2 + 0.1), y * d, z), (0.4, 4.4, 4.0), WIN)
    add((0, 0.15, 3.6), (4.6, 0.5, 7.2), TRIM)
    add((0, 0.35, 3.4), (3.6, 0.5, 6.6), WOOD)
    if roof:
        stepped_roof(add, roof, w, d, h)


def stepped_roof(add, col, w=22.0, d=18.0, z=0.0):
    for k in range(5):
        add((0, -d / 2, z + 0.9 + k * 1.8), (w + 2.4 - k * 4.6, d + 2.4, 1.85), col)
    add((w * 0.27, -d * 0.7, z + 6.5), (2.6, 2.6, 6.0), "#b5563f")


def shop(add, wall, awn, w=24.0, d=18.0, h=15.0):
    add((0, -d / 2, h / 2), (w, d, h), wall)
    add((0, -d / 2, h + 0.6), (w + 1.4, d + 1.4, 1.4), TRIM)
    add((-4.2, 0.2, 4.4), (12.4, 0.5, 6.2), TRIM)
    add((-4.2, 0.4, 4.4), (11.4, 0.5, 5.2), WIN)
    add((7.4, 0.2, 3.9), (5.0, 0.5, 7.8), TRIM)
    add((7.4, 0.4, 3.7), (4.0, 0.5, 7.0), awn)
    for k in range(8):
        add((-w / 2 + 1.5 + k * 3.0, 1.7, 8.6), (3.0, 3.6, 0.8), awn if k % 2 else TRIM)
    add((0, 0.4, 11.9), (w - 3.0, 0.8, 4.2), awn)


def school(add):
    w, d, h, brick = 62.0, 24.0, 22.0, "#d0604c"
    add((0, -d / 2, h / 2), (w, d, h), brick)
    add((0, -d / 2, h + 0.7), (w + 1.6, d + 1.6, 1.5), TRIM)
    for z in (6.2, 16.0):
        for k in range(-4, 5):
            if abs(k) < 2:
                continue
            add((k * 6.6, 0.15, z), (5.2, 0.5, 5.6), TRIM)
            add((k * 6.6, 0.35, z), (4.4, 0.5, 4.8), WIN)
    add((0, 0.8, h / 2 + 3), (17.0, 2.0, h + 6), "#e9d9bd")
    add((0, 0.8, h + 7.0), (19.0, 3.0, 2.0), "#3f6fd1")
    add((0, 2.0, 4.6), (9.0, 0.8, 9.2), TRIM)
    for x in (-2.0, 2.0):
        add((x, 2.3, 4.3), (3.6, 0.6, 8.2), "#3f6fd1")


def rubble(add, rng, r=14.0, n=34, cols=("#ffd166", "#d6453d", "#d9d3de", "#ffffff", "#b5563f", "#7a4a2c")):
    """A heap of broken building: add() gets a fourth value here, the tilt (degrees round x, y, z)."""
    for k in range(n):
        q = rng.random() ** 0.7
        a = rng.uniform(0, 6.283)
        import math
        s = rng.uniform(1.0, 4.6)
        add((math.cos(a) * q * r, math.sin(a) * q * r, (1 - q) * r * 0.32 + s * 0.2), (s, s * rng.uniform(0.4, 1.1), s * rng.uniform(0.25, 0.7)),
            rng.choice(cols), (rng.uniform(-38, 38), rng.uniform(-38, 38), rng.uniform(0, 180)))
