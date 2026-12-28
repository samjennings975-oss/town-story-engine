"""Drawing tools for anime style fights: two jointed fighters, close-up faces, energy, smoke, debris and night city sets.

A fighter is posed with angles in degrees as if facing right: 0 hangs straight down, 90 points forward, 180 points up.
`fighter` draws one, `mix` blends two poses, `Track` plays poses on a timeline. Everything is original, so it is fine on a
channel that earns money. Used by anime_fight.py."""
import math

import skia

W, H = 1080, 1920
INK = 0x0B0714
FIRE, HOT, VIO, PALE = 0xFF6A1F, 0xFFD774, 0x8B3DFF, 0xDCC4FF
ADD, SCREEN = skia.BlendMode.kPlus, skia.BlendMode.kScreen
sin, cos, PI = math.sin, math.cos, math.pi


def rgb(h, a=1.0):
    return skia.Color(h >> 16 & 255, h >> 8 & 255, h & 255, int(255 * max(0, min(1, a))))


def lerp(a, b, u):
    return a + (b - a) * u


def blend(a, b, u):
    return sum(int(lerp(a >> k & 255, b >> k & 255, u)) << k for k in (0, 8, 16))


def clamp(u):
    return max(0.0, min(1.0, u))


def ramp(t, a, b):
    return clamp((t - a) / (b - a))


def out(u, p=3):
    return 1 - (1 - clamp(u)) ** p


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def rnd(*k):
    x = sin(sum((v + 0.37) * m for v, m in zip(k, (127.1, 311.7, 74.7, 53.3)))) * 43758.5453
    return x - math.floor(x)


def fill(col, a=1.0, mode=None, blur=0):
    p = skia.Paint(AntiAlias=True, Color=rgb(col, a))
    if mode is not None:
        p.setBlendMode(mode)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def pen(col, w, a=1.0, mode=None, blur=0, cap=True):
    p = fill(col, a, mode, blur)
    p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(w)
    p.setStrokeJoin(skia.Paint.kRound_Join)
    if cap:
        p.setStrokeCap(skia.Paint.kRound_Cap)
    return p


def shaded(shader, mode=None, a=1.0):
    p = skia.Paint(AntiAlias=True, Shader=shader, Alphaf=a)
    if mode is not None:
        p.setBlendMode(mode)
    return p


def glow(c, x, y, r, col, a=1.0, core=0.0):
    """A soft round light. core is how much of it is solid."""
    if r <= 0 or a <= 0:
        return
    sh = skia.GradientShader.MakeRadial((x, y), r, [rgb(col, a), rgb(col, a * 0.35), rgb(col, 0)], [core, lerp(core, 1, 0.4), 1])
    c.drawCircle(x, y, r, shaded(sh, ADD))


def vgrad(y0, y1, cols, stops=None):
    return skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [rgb(q) for q in cols], stops)


def poly(pts, close=True):
    p = skia.Path()
    p.addPoly([skia.Point(*q) for q in pts], close)
    return p


def moved(path, dx, dy):
    q = skia.Path(path)
    q.offset(dx, dy)
    return q


def curve(pts, close=True):
    """A smooth line through the middles of the given points."""
    p, n = skia.Path(), len(pts)
    if close:
        m = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
        p.moveTo(*m[-1])
        for i in range(n):
            p.quadTo(*pts[i], *m[i])
        p.close()
    else:
        p.moveTo(*pts[0])
        for i in range(1, n - 1):
            p.quadTo(*pts[i], (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)
        p.lineTo(*pts[-1])
    return p


# ------------------------------------------------------------------ the fighters
def d(a):
    a = math.radians(a)
    return sin(a), cos(a)


def go(p, a, n):
    x, y = d(a)
    return p[0] + x * n, p[1] + y * n


def P(lean, head, na, fa, nl, fl, rot=0, sword=None):
    return dict(lean=lean, head=head, na=na, fa=fa, nl=nl, fl=fl, rot=rot, sword=sword)


# n is the arm or leg near us, f the far one: (upper, lower)
POSE = {
    "stance": P(14, 0, (15, 115), (50, 130), (-25, -50), (52, 2)),
    "jab": P(24, 4, (-40, 70), (92, 92), (-42, -58), (62, 0)),
    "cross": P(32, 6, (96, 93), (-25, 80), (-50, -62), (64, -2)),
    "wind": P(-4, 0, (-75, 20), (60, 110), (-15, -55), (45, 5)),
    "block": P(-8, 8, (62, 168), (80, 172), (-14, -44), (46, 0)),
    "duck": P(58, -30, (20, 130), (60, 140), (40, -80), (88, -20)),
    "upper": P(-6, -14, (150, 165), (-30, 60), (-20, -30), (35, 5)),
    "kick": P(-38, 20, (-40, 20), (30, 120), (102, 96), (-6, -14)),
    "high": P(-52, 28, (-60, -10), (20, 110), (135, 130), (-4, -10)),
    "low": P(-10, 10, (-30, 60), (50, 120), (62, 60), (50, -62)),
    "axe": P(12, 18, (-50, 0), (-30, 40), (66, 58), (-24, -100)),
    "axeup": P(-26, 20, (-40, 30), (40, 110), (172, 166), (-10, -50)),
    "jump": P(24, 0, (-60, 10), (70, 130), (62, -70), (102, -20)),
    "fly": P(74, -48, (96, 92), (-60, 10), (-66, -84), (-30, -112)),
    "flyback": P(70, -44, (-80, -40), (100, 120), (-66, -84), (-30, -112)),
    "gut": P(52, 42, (82, 60), (100, 74), (46, 6), (66, 24)),
    "blown": P(-58, -34, (60, 88), (92, 110), (54, 40), (88, 62)),
    "fall": P(-84, -40, (120, 150), (150, 170), (98, 80), (128, 100)),
    "skid": P(52, -34, (14, 6), (-96, -80), (-72, -84), (86, -28)),
    "kneel": P(26, 14, (18, 34), (44, 60), (8, -88), (84, 0)),
    "stand": P(1, 0, (-8, 8), (10, 20), (-9, -9), (9, 5)),
    "tired": P(16, 16, (4, 16), (22, 34), (-12, -16), (14, 2)),
    "charge": P(18, -4, (-34, 62), (-6, 84), (-32, -46), (48, -2)),
    "roar": P(-10, -30, (-42, 40), (44, 128), (-30, -22), (30, 14)),
    "hunch": P(34, 30, (-10, 40), (30, 74), (-24, -36), (40, -2)),
    "raise": P(-6, -10, (-24, 0), (170, 176), (-10, -22), (16, -10)),
    "cast": P(16, -4, (92, 90), (84, 92), (-44, -52), (56, 0)),
    "reach": P(20, 6, (74, 84), (-10, 10), (-14, -20), (24, 4)),
    "up": P(-4, -34, (-14, 6), (12, 26), (-10, -10), (10, 5)),
    "draw": P(16, 0, (62, 20), (30, 60), (-34, -48), (50, 2), 0, 100),
    "ready": P(10, 0, (40, 84), (-30, 20), (-30, -48), (50, 2), 0, 130),
    "cutup": P(-20, 0, (160, 190), (40, 90), (-24, -40), (44, 0), 0, 225),
    "cutdown": P(36, -8, (62, 40), (-40, -20), (-46, -58), (66, -2), 0, 48),
    "reel": P(-26, -38, (44, 84), (84, 128), (-14, -62), (50, 14)),
    "castup": P(-4, -26, (166, 178), (176, 184), (-34, -22), (36, 12)),
    "guard": P(-4, 4, (70, 120), (80, 120), (-20, -44), (44, 0), 0, 172),
}


def mix(a, b, u):
    f = lambda x, y: tuple(lerp(p, q, u) for p, q in zip(x, y)) if isinstance(x, tuple) else lerp(x, y, u)
    r = {k: f(a[k], b[k]) for k in a if k != "sword"}
    sa, sb = a["sword"], b["sword"]
    r["sword"] = lerp(sa, sb, u) if sa is not None and sb is not None else sb if u > 0.5 else sa
    return r


class Track:
    """[(time, pose name or pose, x, y, seconds the move takes)]: each pose snaps in fast and then settles."""

    def __init__(self, *keys):
        self.keys = [(t, POSE[p] if isinstance(p, str) else p, x, y, q[0] if q else 0.12) for t, p, x, y, *q in keys]

    def at(self, t):
        k0 = self.keys[0]
        pose, x, y = k0[1:4]
        for a, p, px, py, dt in self.keys[1:]:
            if t < a:
                break
            u = out((t - a) / dt, 3)
            pose, x, y = mix(pose, p, u), lerp(x, px, u), lerp(y, py, u)
        return pose, x, y


def turned(name, rot, **more):
    return dict(POSE[name] if isinstance(name, str) else name, rot=rot, **more)


def limb(a, b, w0, wm, w1, bulge=0.45):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1
    dx, dy = dx / n, dy / n
    nx, ny = -dy, dx
    m = (lerp(a[0], b[0], bulge), lerp(a[1], b[1], bulge))
    k = 2 * wm - (w0 + w1) / 2
    p = skia.Path()
    p.moveTo(a[0] + nx * w0, a[1] + ny * w0)
    p.quadTo(m[0] + nx * k, m[1] + ny * k, b[0] + nx * w1, b[1] + ny * w1)
    p.quadTo(b[0] + dx * w1 * 1.5, b[1] + dy * w1 * 1.5, b[0] - nx * w1, b[1] - ny * w1)
    p.quadTo(m[0] - nx * k, m[1] - ny * k, a[0] - nx * w0, a[1] - ny * w0)
    p.quadTo(a[0] - dx * w0 * 1.3, a[1] - dy * w0 * 1.3, a[0] + nx * w0, a[1] + ny * w0)
    p.close()
    return p


class Brush:
    """Cel shading: ink outline, flat colour, one hard shadow and a coloured edge light."""

    def __init__(self, c, rim, rima, sil=None, ink=1.7):
        self.c, self.rim, self.rima, self.sil, self.ink = c, rim, rima, sil, ink

    def __call__(self, path, col, dark=None, lit=2.0, ink=True):
        c = self.c
        if self.sil is not None:
            col = dark = self.sil
        if ink:
            c.drawPath(path, pen(INK if self.sil is None else self.sil, self.ink * 2))
        c.drawPath(path, fill(col))
        dark = blend(col, 0x1A1040, 0.45) if dark is None else dark
        c.save()
        c.clipPath(path, skia.ClipOp.kIntersect, True)
        for dx, dy, q, a in ((lit * 1.3, -lit, dark, 1), (-lit * 0.55, lit * 0.5, self.rim, self.rima)):
            if a > 0:
                c.save()
                c.clipPath(moved(path, dx, dy), skia.ClipOp.kDifference, True)
                c.drawPaint(fill(q, a))
                c.restore()
        c.restore()


def ribbon(p, ang, n, length, w0, w1, t, seed=0, wave=0.5, tip=True):
    """Cloth or hair streaming from p in direction ang (degrees), wider or thinner along the way."""
    L, R, x, y = [], [], p[0], p[1]
    for i in range(n + 1):
        u = i / n
        a = ang + wave * 57 * u * sin(t * 13 - u * 5 + seed * 2.1)
        dx, dy = d(a)
        w = lerp(w0, w1, u) * (1 if i < n or not tip else 0.05)
        L.append((x - dy * w, y + dx * w))
        R.append((x + dy * w, y - dx * w))
        x, y = x + dx * length / n, y + dy * length / n
    path = skia.Path()
    path.moveTo(*L[0])
    for pts in (L[1:], R[::-1]):
        for i, q in enumerate(pts):
            nx = pts[min(i + 1, len(pts) - 1)]
            path.quadTo(*q, (q[0] + nx[0]) / 2, (q[1] + nx[1]) / 2)
    path.close()
    return path


def spikes(base, cx, cy, t, wob=1.0):
    """[(angle, how far out, half width)] -> one hair shape around (cx, cy); angle 0 is straight up, positive is forward."""
    p = skia.Path()
    for i, (a, r, w) in enumerate(base):
        a += wob * 3 * sin(t * 17 + i * 1.7)
        l, m, q = [(cx + sin(math.radians(b)) * s, cy - cos(math.radians(b)) * s) for b, s in ((a - w, 9.5), (a, r), (a + w, 9.5))]
        s = skia.Path()
        s.moveTo(cx, cy)
        s.lineTo(*l)
        s.quadTo(lerp(l[0], m[0], 0.5) + (l[0] - cx) * 0.18, lerp(l[1], m[1], 0.5) + (l[1] - cy) * 0.18, *m)
        s.quadTo(lerp(q[0], m[0], 0.45), lerp(q[1], m[1], 0.45), *q)
        s.close()
        p = skia.Op(p, s, skia.kUnion_PathOp) if i else s
    return p


def hero_cols(pw):
    return dict(skin=blend(0xF2BE94, 0xFFD9A8, pw), skind=blend(0xB56F5E, 0xF08A45, pw), hair=blend(0x2B2438, 0xFFF1D0, pw), haird=blend(0x120C1E, 0xFF8A2A, pw),
                top=0x27407F, pants=0xE9E3D6, pantsd=0x9A8FA8, scarf=0xE2263A, scarfd=0x8C1238, wrap=0xF4EEE2, eye=blend(0xC8401F, 0xFFB52E, pw))


RIVAL = dict(skin=0xE9D3D6, skind=0x9A7CA0, hair=0xDADDF0, haird=0x7C7FB0, coat=0x2B2440, coatd=0x120D22, line=0x7A34D8, boot=0x1A1428, eye=0xB45CFF)


def fighter(c, who, x, y, s, pose, face=1, t=0.0, wind=-90, blow=1.0, power=0.0, ground=False, sil=None, mood="set", rima=0.85, mask=True):
    """who "hero" or "rival". (x, y) is the hips, or the floor under the lowest foot when ground is on. s is pixels per unit;
    a fighter is about 180 units tall. wind is where cloth blows, as an angle seen by a fighter facing right."""
    q = pose
    lean = q["lean"]
    hip = (0.0, 0.0)
    neck = go(hip, 180 - lean, 50)
    sh_n, sh_f = go(neck, -lean - 40, 7.5), go(neck, 90 - lean, 7)
    hp_n, hp_f = (-3.5, 1), (4, 0)
    kn, kf = go(hp_n, q["nl"][0], 42), go(hp_f, q["fl"][0], 42)
    an, af = go(kn, q["nl"][1], 42), go(kf, q["fl"][1], 42)
    en, ef = go(sh_n, q["na"][0], 28), go(sh_f, q["fa"][0], 28)
    wn, wf = go(en, q["na"][1], 27), go(ef, q["fa"][1], 27)
    c.save()
    c.translate(x, y)
    c.scale(s * face, s)
    if ground:
        c.translate(0, -max(an[1], af[1]) - 6)
    c.rotate(q["rot"])
    wind = wind + q["rot"]
    hero = who == "hero"
    K = hero_cols(power) if hero else RIVAL
    b = Brush(c, FIRE if hero else 0xA66BFF, rima if sil is None else 1.0, sil)
    hd = 180 - lean - q["head"]
    head = go(neck, hd, 17)

    def leg(h, k, a, sh, far):
        if hero:
            dk = 0.72 if far else 1
            col = blend(0x6B6480, K["pants"], dk) if far else K["pants"]
            foot = limb(go(a, sh, 2), go(go(a, sh, 6), sh + 82, 13), 4.5, 5, 3.2)
            b(foot, 0x2A2036)
            b(limb(go(k, sh, 24), go(a, sh, 1), 6, 5.6, 4.6), K["wrap"] if not far else 0xA39BB0, None, 1.4)
            b(limb(k, go(k, sh, 29), 10, 13.5, 8), col, K["pantsd"], 3.2)
            b(limb(h, k, 11, 13, 10.5), col, K["pantsd"], 3.6)
        else:
            foot = limb(go(a, sh, 2), go(go(a, sh, 6), sh + 82, 14), 5, 5, 3)
            b(foot, K["boot"])
            b(limb(k, a, 8, 8.6, 5.4), blend(K["boot"], 0x3A3058, 0.5), None, 2.2)
            b(limb(h, k, 10.5, 10.5, 8), 0x352C50, None, 2.6)

    def arm(s0, e, w, a, far):
        f = go(w, a, 5)
        if hero:
            b(limb(s0, e, 7, 7.2, 5.4), K["skin"], K["skind"], 2)
            b(limb(e, w, 6, 6.6, 4.6), K["wrap"], None, 1.8)
            for k in (0.3, 0.52, 0.74):
                m = (lerp(e[0], w[0], k), lerp(e[1], w[1], k))
                if sil is None:
                    c.drawLine(*go(m, a + 70, 5), *go(m, a - 110, 5), pen(0xB9A9A8, 0.8))
        else:
            b(limb(s0, e, 8.4, 8, 7), K["coat"], K["coatd"], 2.2)
            b(limb(e, w, 7.4, 8.2, 8.6), K["coat"], K["coatd"], 2.2)
            if sil is None:
                c.drawLine(*go(w, a + 90, 7.5), *go(w, a - 90, 7.5), pen(K["line"], 1.8))
        fist = limb(go(w, a, 1), f, 5, 6.4, 5.4)
        b(fist, K["skin"] if hero else 0x3A2D5C, K["skind"] if hero else None, 1.6)
        if sil is None:
            c.drawLine(*go(f, a + 70, 4), *go(f, a - 20, 3), pen(INK, 0.7, 0.7))

    # cloth and hair behind the body
    if hero:
        for k, (ln, dw) in enumerate(((78, 0), (60, 16))):
            b(ribbon(go(neck, 90 - lean + 180, 4), wind - dw, 8, ln * (0.6 + 0.4 * blow), 4.5, 8, t, k, 0.55 * blow, False), K["scarf"], K["scarfd"], 2.4)
    else:
        b(ribbon(go(head, hd - 40, 7), wind - 14, 8, 52, 5, 3, t, 4.2, 0.8 * blow), K["haird"], None, 2.2)
        b(ribbon(go(head, hd - 40, 8), wind + 6, 9, 74, 5.5, 3, t, 3, 0.8 * blow), K["hair"], K["haird"], 2.2)
        for k, dw in enumerate((-22, 20)):
            b(ribbon((-2 + 3 * k, -6), lerp(0, wind, 0.72 * blow) + dw * 0.6, 6, 74, 11, 17, t, k + 5, 0.3 * blow, False), K["line"] if k == 0 else K["coat"], K["coatd"], 3)
    arm(sh_f, ef, wf, q["fa"][1], True)
    leg(hp_f, kf, af, q["fl"][1], True)
    leg(hp_n, kn, an, q["nl"][1], False)
    # body
    if not hero:
        b(ribbon((0, -8), lerp(0, wind, 0.6 * blow), 6, 66, 12, 16, t, 9, 0.3 * blow, False), K["coat"], K["coatd"], 3.4)
    chest = go(hip, 180 - lean, 34)
    front, back = 90 - lean, 270 - lean
    body = curve([go(hip, front, 9.5), go(chest, front, 14), go(neck, front, 11), go(neck, back, 12), go(chest, back, 13.5), go(hip, back, 9.5), go(hip, -lean, 5)])
    b(limb(neck, go(neck, hd, 9), 5, 4.6, 4.6), K["skin"], K["skind"], 2)
    if hero:
        b(body, K["top"], None, 3.6)
        if sil is None:
            c.drawPath(poly([go(neck, front, 8), go(chest, front, 5), go(hip, front, 2)], False), pen(0x9DB4F0, 1.3))
        b(limb(go(hip, back, 9.5), go(hip, front, 9.5), 3.8, 4.2, 3.8), K["scarf"], K["scarfd"], 1.4)
        b(limb(go(neck, back, 10), go(neck, front, 10), 6, 7, 5.5), K["scarf"], K["scarfd"], 2.4)
    else:
        b(body, K["coat"], K["coatd"], 4)
        if sil is None:
            c.drawPath(poly([go(neck, front, 9), go(chest, front, 9), go(hip, front, 5)], False), pen(K["line"], 1.8))
            for k in (12, 24, 36):
                m = go(go(hip, 180 - lean, k), front, 5)
                c.drawCircle(*m, 1.3, fill(0xC9B26B))
        b(limb(go(hip, back, 9.5), go(hip, front, 9.5), 3, 3, 3), 0x7A34D8, None, 1.2)
    # head, drawn upright then turned
    c.save()
    c.translate(*head)
    c.rotate(180 - hd)
    # hair at the back
    if hero:
        up = power * 9
        base = [(-128, 17, 26), (-104, 24 + up * 0.4, 24), (-78, 26 + up * 0.6, 24), (-50, 28 + up, 24), (-22, 26 + up * 1.5, 24), (6, 24 + up * 1.4, 24), (30, 19 + up, 22)]
        b(spikes(base, 0, -1, t), K["hair"], K["haird"], 2.2)
    else:
        b(curve([(-12, -12), (0, -16.5), (11, -12), (9, 0), (-6, 6), (-14, 2)]), K["hair"], K["haird"], 2.4)
    jaw = skia.Path()
    jaw.moveTo(9.5, -9)
    for a in ((11, -3, 10.6, 0), (13.6, 2.6, 11.6, 3.4), (12, 6.5, 10.2, 11.6), (8.5, 13.6, 5.5, 12.4), (-2, 10, -4.5, 5), (-8, -2, -4, -10)):
        jaw.quadTo(*a)
    jaw.close()
    b(jaw, K["skin"], K["skind"], 2.2)
    if not hero and mask:
        m = poly([(10.6, -8), (12.6, 1), (11.5, 4.6), (4, 6.5), (-1.5, 1), (-1, -8)])
        b(m, 0xF4F1FA, 0xA79BC8, 1.6)
    if sil is None:
        hot = power > 0.4 or (not hero and mask)
        eye = poly([(4.2, -1.6), (10, -0.2), (9.4, 2.1), (5.6, 1.8)])
        if hot:
            c.drawPath(eye, fill(K["eye"], 0.9, None, 1.6))
            c.drawPath(eye, fill(K["eye"]))
            c.drawPath(poly([(6, -0.4), (9.4, 0.4), (8.8, 1.5), (6.6, 1.2)]), fill(0xFFFFFF))
        else:
            c.drawPath(eye, fill(0xFFFFFF))
            c.drawOval(skia.Rect.MakeLTRB(6.6, -1.4, 9.2, 2.2), fill(K["eye"]))
        c.drawLine(3.4, -2.6, 10.4, -0.9, pen(INK, 1.5))
        if hero:
            c.drawLine(3.2, -5.4, 10.4, -3, pen(K["haird"], 1.8))
        if mood == "yell":
            m = poly([(5.6, 6.2), (11, 5.4), (9.8, 10.2), (6.6, 10.4)])
            c.drawPath(m, fill(0x5A1020))
            c.drawPath(poly([(5.8, 6.3), (11, 5.5), (10.6, 7), (6, 7.6)]), fill(0xFFFFFF))
            c.drawPath(m, pen(INK, 0.8))
        elif mood == "pain":
            c.drawPath(poly([(6, 7.6), (7.4, 6.8), (8.8, 7.8), (10.4, 6.6)], False), pen(INK, 1.1))
        else:
            c.drawLine(6.4, 7.8, 10.6, 7.0, pen(INK, 1.0))
    if hero:
        fr = spikes([(18, 20 + power * 8, 20), (48, 16 + power * 4, 17), (66, 14.5, 13)], -1, -2, t, 0.6)
        b(fr, K["hair"], K["haird"], 1.8)
    else:
        b(poly([(-13, -4), (-9, -14), (0, -18), (9, -15), (13, -8), (12, -2), (8, -8), (4, -10), (1, -2), (-2, -9), (-5, 8), (-8, 12), (-9, 2)]), K["hair"], K["haird"], 1.8)
    c.restore()
    if q["sword"] is not None:
        h0 = go(wn, q["na"][1], 5)
        katana(c, h0, q["sword"], 1, sil)
    arm(sh_n, en, wn, q["na"][1], False)
    c.restore()


def hands(pose, x, y, s, face=1, ground=False):
    """Where the near fist, far fist and near foot of a posed fighter are on screen."""
    q, lean = pose, pose["lean"]
    neck = go((0, 0), 180 - lean, 50)
    n = go(go(go(neck, -lean - 40, 7.5), q["na"][0], 28), q["na"][1], 34)
    f = go(go(go(neck, 90 - lean, 7), q["fa"][0], 28), q["fa"][1], 34)
    a = go(go((-3.5, 1), q["nl"][0], 42), q["nl"][1], 46)
    b = go(go((4, 0), q["fl"][0], 42), q["fl"][1], 46)
    dy = -max(a[1] - 4, b[1] - 4) - 6 if ground else 0
    r = math.radians(q["rot"])
    turn = lambda p: (p[0] * cos(r) - p[1] * sin(r), p[0] * sin(r) + p[1] * cos(r))
    return [(x + turn(p)[0] * s * face, y + (turn(p)[1] + dy) * s) for p in (n, f, a)]


def katana(c, p, a, k=1.0, sil=None):
    tip, m = go(p, a, 88 * k), go(p, a - 3, 50 * k)
    n = d(a + 90)
    bl = skia.Path()
    bl.moveTo(p[0] + n[0] * 2, p[1] + n[1] * 2)
    bl.quadTo(m[0] + n[0] * 2.4, m[1] + n[1] * 2.4, *tip)
    bl.quadTo(m[0] - n[0] * 1.6, m[1] - n[1] * 1.6, p[0] - n[0] * 1.8, p[1] - n[1] * 1.8)
    bl.close()
    if sil is None:
        c.drawPath(bl, fill(VIO, 0.8, ADD, 5))
    c.drawPath(bl, pen(INK, 2.4))
    c.drawPath(bl, fill(0xEDE6FF if sil is None else sil))
    c.drawLine(*p, *go(p, a + 180, 17), pen(INK, 5.4))
    c.drawLine(*p, *go(p, a + 180, 16), pen(0x5B2FA0 if sil is None else sil, 3.2))
    c.drawLine(*go(p, a + 90, 5.5), *go(p, a - 90, 5.5), pen(INK, 4))
    c.drawLine(*go(p, a + 90, 5), *go(p, a - 90, 5), pen(0xD9B65A if sil is None else sil, 2.4))


# ------------------------------------------------------------------ close-up faces, from the front. The eyes are at y = 0, the chin at 74
def eye(c, x, side, col, wide=1.0, small=1.0, hot=0.0, angry=1.0):
    """side -1 is the eye on the left. The inner corner is lower when angry."""
    c.save()
    c.translate(x, 0)
    c.scale(side, 1)
    o = max(0.03, wide)
    top = [(-15, 3 + 1.5 * angry), (-8, -7 * o - 1 + 2 * angry), (5, -12 * o), (17, -6 * o - 2 * angry)]
    p = skia.Path()
    p.moveTo(*top[0])
    p.cubicTo(*top[1], *top[2], *top[3])
    p.quadTo(16, 6 * o, 7, 8.5 * o)
    p.quadTo(-6, 10 * o, *top[0])
    p.close()
    if wide > 0.06:
        c.save()
        c.clipPath(p, skia.ClipOp.kIntersect, True)
        c.drawPaint(fill(blend(0xF7F4FA, 0xFFF3D0, hot)))
        r = 9.6 * small
        c.drawOval(skia.Rect.MakeLTRB(-r + 0, -r * 1.12 - 1, r, r * 1.12 - 1), fill(blend(col, 0x1A0818, 0.55)))
        c.drawOval(skia.Rect.MakeLTRB(-r * 0.86, -r * 0.9, r * 0.86, r * 1.05 - 1), fill(col))
        c.drawOval(skia.Rect.MakeLTRB(-r * 0.62, r * 0.05, r * 0.62, r * 0.86), fill(blend(col, 0xFFFFFF, 0.5)))
        c.drawOval(skia.Rect.MakeLTRB(-r * 0.36, -r * 0.55, r * 0.36, r * 0.35), fill(0x14060E if hot < 0.5 else 0xFFFFFF))
        c.drawCircle(-3.4 * side * small, -4.4 * small, 2.5 * small, fill(0xFFFFFF))
        c.drawPath(moved(p, 0, -17 * o), fill(0x3A2050, 0.45))
        c.restore()
        if hot:
            c.drawPath(p, fill(col, 0.55 * hot, ADD, 7))
    lid = skia.Path()
    lid.moveTo(-17, 4 + 1.5 * angry)
    lid.cubicTo(-8, -9 * o - 1 + 2 * angry, 5, -15 * o, 21, -9 * o - 2 * angry)
    lid.quadTo(18, -3 * o, 17, 1 * o)
    lid.quadTo(15, -5 * o, 5, -10.2 * o + 1.2)
    lid.quadTo(-6, -6.5 * o + 1.5 * angry, -17, 4 + 1.5 * angry)
    c.drawPath(lid, fill(INK))
    lo = skia.Path()
    lo.moveTo(-6, 9.4 * o)
    lo.quadTo(6, 10 * o, 13, 5 * o)
    c.drawPath(lo, pen(INK, 1.0))
    c.restore()


def brow(c, x, side, col, angry, y=0):
    c.save()
    c.translate(x, y)
    c.scale(side, 1)
    c.drawPath(poly([(-19, -9 + 5 * angry), (-17, -15 + 5 * angry), (4, -21 - 1 * angry), (24, -17 - 3 * angry), (4, -16 - 1 * angry)]), fill(col))
    c.restore()


def face_front(c, who, t=0.0, mood="set", power=0.0, wide=1.0, small=1.0, mask=1.0, light=None, hurt=False):
    """mood: "set", "grin", "yell", "shock" or "calm". mask from 1 (whole) to 0 (gone) breaks off the rival's mask."""
    hero = who == "hero"
    K = hero_cols(power) if hero else RIVAL
    b = Brush(c, light or (FIRE if hero else 0xA66BFF), 0.9, None, 1.6)
    ang = {"set": 1, "grin": 0.8, "yell": 1.15, "shock": -0.4, "calm": 0}[mood]
    # shoulders, neck
    if hero:
        b(curve([(-150, 190), (-120, 122), (-46, 96), (46, 96), (120, 122), (150, 190)]), K["top"], None, 6)
    else:
        b(curve([(-160, 190), (-130, 118), (-50, 92), (50, 92), (130, 118), (160, 190)]), K["coat"], K["coatd"], 6)
    b(poly([(-25, 44), (25, 44), (30, 110), (-30, 110)]), K["skin"], K["skind"], 12)
    c.drawPath(poly([(-25, 58), (0, 84), (25, 58), (30, 110), (-30, 110)]), fill(K["skind"]))
    if hero:
        b(curve([(-66, 128), (-60, 86), (-26, 96), (0, 104), (26, 96), (60, 86), (66, 128), (0, 142)]), K["scarf"], K["scarfd"], 6)
        for x in (-34, 0, 30):
            c.drawLine(x, 108, x + 9, 126, pen(K["scarfd"], 2.5))
    else:
        for k in (-1, 1):
            b(poly([(k * 30, 104), (k * 48, 52), (k * 66, 70), (k * 70, 140), (k * 12, 150)]), K["coat"], K["coatd"], 5)
            c.drawLine(k * 30, 104, k * 48, 52, pen(K["line"], 3))
    # hair behind
    sway = lambda i: 4 * sin(t * 15 + i * 1.9)
    if hero:
        p, n = skia.Path(), 9
        for i in range(n):
            a = lerp(-122, 122, i / (n - 1))
            r = (112 + 20 * rnd(i, 3)) * (1 + power * (0.12 + 0.42 * max(0, cos(math.radians(a)))))
            at = lambda g, q: (sin(math.radians(g)) * q, -14 - cos(math.radians(g)) * q)
            m, q = (at(a + 7 * (1 if a > 0 else -1), r)[0] + sway(i), at(a, r)[1]), skia.Path()
            q.moveTo(0, -14)
            q.lineTo(*at(a - 23, 62))
            q.quadTo(*at(a - 10, 88), *m)
            q.quadTo(*at(a + 13, 84), *at(a + 23, 62))
            q.close()
            p = skia.Op(p, q, skia.kUnion_PathOp) if i else q
        b(p, K["hair"], K["haird"], 7)
    else:
        b(curve([(-58, -30), (-54, -86), (0, -108), (54, -86), (58, -30), (72 + sway(1), 60), (50, 110), (0, 40), (-50, 110), (-72 + sway(2), 60)]), K["hair"], K["haird"], 7)
    for k in (-1, 1):
        b(curve([(k * 49, -4), (k * 60, -8), (k * 59, 12), (k * 49, 20)]), K["skin"], K["skind"], 2)
    drop = {"yell": 9, "shock": 5}.get(mood, 0)
    f = skia.Path()
    f.moveTo(-51, -46)
    f.cubicTo(-53, 0, -49, 26, -42, 38)
    f.quadTo(-26, 64 + drop, -7, 74 + drop)
    f.quadTo(0, 77 + drop, 7, 74 + drop)
    f.quadTo(26, 64 + drop, 42, 38)
    f.cubicTo(49, 26, 53, 0, 51, -46)
    f.quadTo(0, -92, -51, -46)
    f.close()
    b(f, K["skin"], K["skind"], 5)
    c.save()
    c.clipPath(f, skia.ClipOp.kIntersect, True)                   # the shadow the fringe throws
    c.drawPath(poly([(-60, -90), (60, -90), (60, -14), (44, -26), (32, -10), (18, -26), (4, -12), (-10, -27), (-24, -11), (-38, -26), (-60, -8)]), fill(K["skind"], 0.75))
    c.restore()
    # nose and mouth
    c.drawPath(poly([(1, 22), (5, 30), (-1, 31.5)], False), pen(blend(K["skind"], INK, 0.5), 1.5))
    if mood in ("yell", "shock"):
        w, h = (19, 23) if mood == "yell" else (9, 11)
        m = curve([(-w, 42), (0, 38), (w, 42), (w * 0.8, 44 + h), (0, 48 + h), (-w * 0.8, 44 + h)])
        c.drawPath(m, fill(0x4A0C1E))
        if mood == "yell":
            c.save()
            c.clipPath(m, skia.ClipOp.kIntersect, True)
            c.drawRect(skia.Rect.MakeLTRB(-20, 36, 20, 47), fill(0xFFFFFF))
            c.drawOval(skia.Rect.MakeLTRB(-10, 58, 10, 76), fill(0xD8485A))
            c.restore()
        c.drawPath(m, pen(INK, 2))
    elif mood == "grin":
        m = skia.Path()
        m.moveTo(-14, 46)
        m.quadTo(6, 53, 21, 40)
        m.quadTo(12, 58, -2, 57)
        m.quadTo(-10, 54, -14, 46)
        c.drawPath(m, fill(0xFFFFFF))
        c.drawPath(m, pen(INK, 1.8))
    else:
        c.drawPath(poly([(-10, 50), (0, 48.5 - 1.5 * ang), (10, 50)], False), pen(INK, 1.9))
    # eyes
    for k in (-1, 1):
        eye(c, k * 25, k, K["eye"], wide, small, max(power, 0.6 if not hero and mood in ("set", "yell") else 0), ang)
        brow(c, k * 25, k, blend(K["haird"], INK, 0.3), ang, -3 - 4 * (wide - 1) - (5 if mood == "shock" else 0))
    if hurt:
        c.drawPath(poly([(28, 26), (42, 21)], False), pen(0xC22C3C, 2.4))
        c.drawPath(poly([(31, 32), (41, 28)], False), pen(0xC22C3C, 1.8))
        c.drawPath(poly([(-40, -30), (-30, -22), (-33, -12)], False), pen(0xC22C3C, 2.2))
    if not hero and mask > 0:
        # a white mask over the left half; as it breaks, pieces fall away
        half = poly([(-52, -52), (4, -60), (2, 4), (8, 30), (-12, 40), (-40, 38), (-51, 0)])
        cells = [((-52, -60), (-20, -60), (-26, -24), (-56, -20)), ((-20, -60), (10, -64), (8, -16), (-26, -24)), ((-56, -20), (-26, -24), (-30, 12), (-54, 10)),
                 ((-26, -24), (8, -16), (4, 14), (-30, 12)), ((-54, 10), (-30, 12), (-18, 44), (-46, 44)), ((-30, 12), (4, 14), (12, 32), (-18, 44))]
        for i, cell in enumerate(cells):
            u = ramp(1 - mask, 0.25 + 0.08 * i, 0.25 + 0.08 * i + 0.4) if mask < 1 else 0
            if u >= 1:
                continue
            c.save()
            c.translate(-30 * u * (0.4 + rnd(i, 5)), 190 * u * u)
            c.rotate(-50 * u * rnd(i, 8), cell[0][0], cell[0][1])
            c.save()
            c.clipPath(poly(cell), skia.ClipOp.kIntersect, u > 0)
            c.drawPath(half, fill(0xF4F1FA))
            c.drawPath(poly([(-52, -10), (-30, 40), (-60, 44)]), fill(0xA79BC8))
            c.drawPath(poly([(-41, 4), (-12, -4), (-10, 5), (-26, 10)]), fill(0x1A0B2C))
            c.drawPath(poly([(-34, 3), (-14, -1.5), (-14, 3), (-25, 6.5)]), fill(K["eye"]))
            c.drawPath(poly([(-28, 2.4), (-17, 0), (-17, 2.2), (-24, 4.6)]), fill(0xFFFFFF))
            c.drawPath(poly([(-36, 16), (-31, 34), (-26, 15)]), fill(K["line"]))
            c.drawPath(half, pen(INK, 3))
            c.restore()
            if u > 0:
                c.drawPath(poly(cell), pen(INK, 1.4))
            c.restore()
        if mask < 1:
            k = ramp(1 - mask, 0, 0.25)
            for i, pts in enumerate((((-20, -60), (-26, -24), (-30, 12), (-18, 44)), ((-56, -20), (-26, -24), (8, -16)), ((-54, 10), (-30, 12), (4, 14)))):
                if mask > 0.7:
                    pp = skia.Path()
                    skia.PathMeasure(poly(pts, False), False).getSegment(0, 110 * k, pp, True)
                    c.drawPath(pp, pen(INK, 1.8))
    # fringe
    if hero:
        up = power * 26
        fr = [(-60, -34), (-55 + sway(3) * 0.5, 4 - up), (-42, -34), (-31 + sway(4) * 0.5, -8 - up), (-20, -42), (-6 + sway(5) * 0.5, -4 - up), (4, -42), (20 + sway(6) * 0.5, -9 - up), (30, -40), (46 + sway(7) * 0.5, -3 - up), (54, -32),
              (60, 6), (64, -40), (40, -84), (0, -98), (-40, -84), (-64, -40)]
        c.drawPath(poly(fr), fill(K["hair"]))
        c.drawPath(poly(fr[:12] + [(62, -30)], False), pen(INK, 3))
        for x0, x1, h in ((-34, -44, 34), (-8, -10, 46), (18, 26, 40), (42, 52, 28)):
            c.drawPath(curve([(x0, -52), (lerp(x0, x1, 0.4), -62), (x1, -52 - h)], False), pen(K["haird"], 3))
    else:
        b(poly([(-62, -30), (-60, 30 + sway(1)), (-50, -30), (-30, -54), (4, -66), (18, -40), (24 + sway(3), -12), (30, -42), (44, -30), (52 + sway(2), 14), (58, -34), (62, 40), (68, -30), (52, -84), (0, -108), (-52, -84)]), K["hair"], K["haird"], 5)


# ------------------------------------------------------------------ energy and hits
def aura(c, x, y, h, col, t, a=1.0, w=0.42, hot=HOT, seed=0):
    """Flames licking up around someone; y is the floor."""
    for k, (sc, q, al) in enumerate(((1.0, col, 0.42), (0.78, col, 0.42), (0.56, hot, 0.3))):
        pts, n = [], 11
        for i in range(n + 1):
            u = i / n
            side = u * 2 - 1
            env = (1 - abs(side) ** 1.7)
            fl = 0.5 + 0.5 * sin(t * 26 + i * 2.6 + k * 2 + seed)
            top = h * sc * (0.18 + env * (0.62 + 0.38 * fl))
            bx = x + side * h * w * sc * (1 + 0.06 * sin(t * 30 + i))
            pts += [(bx, y - top * (1.0 if i % 2 else 0.58))]
        pts = [(x - h * w * 0.55 * sc, y + h * 0.03)] + pts + [(x + h * w * 0.55 * sc, y + h * 0.03)]
        p = skia.Path()
        p.moveTo(*pts[0])
        for i in range(1, len(pts)):
            p.quadTo(pts[i - 1][0], lerp(pts[i - 1][1], pts[i][1], 0.7), *pts[i])
        p.close()
        c.drawPath(p, fill(q, al * a, ADD, h * 0.012 * (3 - k)))


def bolt(c, a, b, col, seed, w=5, jag=0.16, al=1.0):
    n = 9
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, ny = (b[1] - a[1]) / (L + 1e-6), -(b[0] - a[0]) / (L + 1e-6)
    pts = [(lerp(a[0], b[0], i / n) + nx * L * jag * (rnd(i, seed) - 0.5) * (0 < i < n), lerp(a[1], b[1], i / n) + ny * L * jag * (rnd(i, seed) - 0.5) * (0 < i < n)) for i in range(n + 1)]
    p = poly(pts, False)
    c.drawPath(p, pen(col, w * 3, 0.5 * al, ADD, w * 1.5))
    c.drawPath(p, pen(col, w, al, ADD))
    c.drawPath(p, pen(0xFFFFFF, w * 0.45, al))


def ring(c, x, y, r, col, w, squash=1.0, rot=0, a=1.0):
    if r <= 0 or a <= 0:
        return
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(1, squash)
    c.drawCircle(0, 0, r, pen(col, w * 2.4, 0.45 * a, ADD, w))
    c.drawCircle(0, 0, r, pen(0xFFFFFF, w, a))
    c.restore()


def shock(c, x, y, t, col, size=700, squash=1.0, rot=0, dur=0.5):
    """A ring racing outwards from a hit that happened t seconds ago."""
    if 0 <= t < dur:
        u = t / dur
        ring(c, x, y, size * out(u, 3), col, 30 * (1 - u) ** 1.5 + 1, squash, rot, 1 - u ** 2)


def star(c, x, y, r, seed, col=0xFFFFFF, edge=FIRE, n=11, rot=0):
    if r <= 0:
        return
    for k, q in ((1.28, edge), (1, col)):
        pts = []
        for i in range(n * 2):
            a = i * PI / n + rot + 0.12 * rnd(i, seed)
            rr = r * k * (0.32 if i % 2 else 0.65 + 0.6 * rnd(i, seed, 2))
            pts.append((x + cos(a) * rr, y + sin(a) * rr))
        c.drawPath(poly(pts), fill(q))


def hit(c, x, y, t, col=FIRE, size=170, seed=1):
    """The burst when a blow lands, t seconds after it does."""
    if not 0 <= t < 0.42:
        return
    if t < 0.13:
        star(c, x, y, size * (0.75 + 2.6 * t), seed + int(t * 30), 0xFFFFFF, col)
    shock(c, x, y, t, col, size * 2.3, 1, 0, 0.36)
    glow(c, x, y, size * 2.6, col, 0.75 * (1 - t / 0.42))
    sparks(c, x, y, t, 16, col, size * 7, seed)


def sparks(c, x, y, t, n, col, speed, seed, ang=None, spread=PI, dur=0.42, grav=900):
    for i in range(n):
        life = dur * (0.5 + 0.5 * rnd(i, seed, 4))
        if not 0 <= t < life:
            continue
        a = (rnd(i, seed) * 2 - 1) * spread + (0 if ang is None else ang)
        v = speed * (0.35 + 0.65 * rnd(i, seed, 1))
        pos = lambda q: (x + cos(a) * v * q * (1 - 0.7 * q), y + sin(a) * v * q * (1 - 0.7 * q) + grav * q * q / 2)
        p0, p1 = pos(max(0, t - 0.045)), pos(t)
        w = 9 * (1 - t / life) + 1.5
        c.drawLine(*p0, *p1, pen(col, w * 1.9, 0.6, ADD))
        c.drawLine(*p0, *p1, pen(0xFFFFFF, w * 0.8))


def debris(c, x, y, t, n, seed, speed, size=26, cols=(0x3B3350, 0x241D36, 0x5B5070), grav=2200, ang=-PI / 2, spread=1.2, dur=2.0):
    if not 0 <= t < dur:
        return
    for i in range(n):
        a = ang + (rnd(i, seed) * 2 - 1) * spread
        v = speed * (0.35 + 0.65 * rnd(i, seed, 1))
        px, py = x + cos(a) * v * t, y + sin(a) * v * t + grav * t * t / 2
        rock(c, px, py, size * (0.35 + 0.9 * rnd(i, seed, 2) ** 2), i + seed, t * 8 * (rnd(i, seed, 3) - 0.5), cols)


def rock(c, x, y, r, seed, rot=0, cols=(0x3B3350, 0x241D36, 0x5B5070), rim=None):
    n = 7
    pts = [(x + cos(rot + k * 2 * PI / n) * r * (0.7 + 0.5 * rnd(k, seed)), y + sin(rot + k * 2 * PI / n) * r * (0.7 + 0.5 * rnd(k, seed))) for k in range(n)]
    p = poly(pts)
    c.drawPath(p, pen(INK, max(2, r * 0.12)))
    c.drawPath(p, fill(cols[0]))
    c.save()
    c.clipPath(p, skia.ClipOp.kIntersect, True)
    c.drawPath(moved(p, r * 0.45, r * 0.45), fill(cols[1]))
    c.drawPath(poly([pts[4], pts[5], (x, y)]), fill(cols[2]))
    if rim:
        c.drawPath(p, pen(rim, r * 0.22, 0.9))
    c.restore()


def smoke(c, x, y, r, seed, cols=(0x2C2540, 0x5A4F74, 0x9A8DB0), u=0.0, a=1.0, n=8):
    """A cel shaded puff in three flat tones. u from 0 to 1 opens it up and eats it away."""
    for k, q in enumerate(cols):
        p = skia.Path()
        for i in range(n):
            g = i * 2.4 + seed
            rr = r * (0.36 + 0.3 * rnd(i, seed)) * (1 - 0.17 * k) * (1 - 0.75 * clamp(u * 1.5 - 0.5))
            ds = r * 0.62 * rnd(i, seed, 1) ** 0.5 * (0.7 + 0.5 * u)
            p.addCircle(x + cos(g) * ds - k * r * 0.10, y + sin(g) * ds * 0.85 - k * r * 0.14, rr)
        c.drawPath(p, fill(q, a))


BLAST = (0xB8331A, 0xFF8A2A, 0xFFF0B8)
DARKB = (0x2A0F58, 0x7A34E0, 0xE4CCFF)
DUST = (0x3A2E4C, 0x74627F, 0xB39CAA)


def dust(c, x, y, t, n, seed, spread=600, size=120, cols=DUST, dur=1.2, rise=120, flat=0.25):
    """Puffs rolling out sideways from a landing."""
    if not 0 <= t < dur:
        return
    u = t / dur
    for i in range(n):
        s = (i / max(1, n - 1)) * 2 - 1
        px = x + s * spread * out(u, 3) * (0.7 + 0.5 * rnd(i, seed))
        py = y - rise * out(u, 2) * rnd(i, seed, 2) - spread * flat * (1 - abs(s)) * out(u, 3) * rnd(i, seed, 5)
        smoke(c, px, py, size * (0.45 + 0.8 * out(u, 2)) * (0.7 + 0.6 * rnd(i, seed, 3)), i + seed, cols, u)


def radial(c, cx, cy, r0, col, seed, n=60, a=1.0, w=1.0, far=1500):
    """Speed lines pointing at (cx, cy), leaving a hole of size r0."""
    p = skia.Path()
    for i in range(n):
        g = 2 * PI * (i + rnd(i, seed)) / n
        r = r0 * (0.85 + 0.9 * rnd(i, seed, 1))
        h = 0.012 * w * (0.4 + rnd(i, seed, 2) * 1.6)
        p.addPoly([skia.Point(cx + cos(g) * r, cy + sin(g) * r), skia.Point(cx + cos(g - h) * far, cy + sin(g - h) * far), skia.Point(cx + cos(g + h) * far, cy + sin(g + h) * far)], True)
    c.drawPath(p, fill(col, a))


def streaks(c, ang, t, cols, n=70, seed=0, speed=5200, a=0.9, w=1.0):
    """The whole background rushing past along ang (radians)."""
    c.save()
    c.translate(540, 960)
    c.rotate(math.degrees(ang))
    for i in range(n):
        ln = 260 + 900 * rnd(i, seed, 1)
        span = 2600 + ln
        x = (rnd(i, seed, 2) * span + t * speed * (0.6 + 0.8 * rnd(i, seed, 3))) % span - span / 2
        y = (rnd(i, seed, 4) - 0.5) * 2300
        th = (2 + 15 * rnd(i, seed, 5) ** 3) * w
        c.drawPath(poly([(x - ln / 2, y), (x, y - th), (x + ln / 2, y), (x, y + th)]), fill(cols[i % len(cols)], a))
    c.restore()


def crescent(c, x, y, r, rot, u, col=VIO, a=1.0, thick=0.26, sweep=150):
    """The arc a blade leaves: u from 0 to 1 sweeps it round, then thins it out."""
    head, tail = out(u * 1.7, 2), out(u * 1.7 - 0.7, 2)
    if tail >= 0.98:
        return
    A, B, n = [], [], 18
    for i in range(n + 1):
        f = lerp(tail, head, i / n)
        g = math.radians(rot - sweep / 2 + sweep * f)
        w = thick * r * sin(PI * (i / n) ** 0.8) * (1 - 0.6 * tail)
        A.append((x + cos(g) * r, y + sin(g) * r))
        B.append((x + cos(g) * (r - w), y + sin(g) * (r - w)))
    p = poly(A + B[::-1])
    c.drawPath(p, fill(col, 0.75 * a, ADD, 18))
    c.drawPath(p, fill(col, a))
    B2 = [(lerp(p0[0], q0[0], 0.5), lerp(p0[1], q0[1], 0.5)) for p0, q0 in zip(A, B)]
    c.drawPath(poly(A + B2[::-1]), fill(0xFFFFFF, a))


def orb(c, x, y, r, t, col=VIO, core=0x12041F, seed=0, bolts=5):
    """A ball of dark energy with lightning round it."""
    glow(c, x, y, r * 2.3, col, 0.8, 0.25)
    n = 28
    for k, q in ((1.12, col), (1.0, 0xF3E6FF), (0.92, core)):
        pts = [(x + cos(i * 2 * PI / n) * r * k * (1 + 0.045 * sin(t * 31 + i * 2.7 + k)), y + sin(i * 2 * PI / n) * r * k * (1 + 0.045 * sin(t * 29 + i * 3.1 + k))) for i in range(n)]
        c.drawPath(curve(pts), fill(q))
    c.save()
    c.translate(x, y)
    for i in range(4):
        c.save()
        c.rotate(t * 260 * (1 if i % 2 else -1) + i * 50)
        c.drawArc(skia.Rect.MakeLTRB(-r * (0.8 - i * 0.16), -r * (0.8 - i * 0.16), r * (0.8 - i * 0.16), r * (0.8 - i * 0.16)), 0, 130, False, pen(col, r * 0.045, 0.9))
        c.restore()
    c.restore()
    for i in range(bolts):
        s = int(t * 15) * 7 + i
        g, q = rnd(s, seed) * 2 * PI, rnd(s, seed, 1) * 2 * PI
        bolt(c, (x + cos(g) * r * 0.9, y + sin(g) * r * 0.9), (x + cos(q) * r * 1.6, y + sin(q) * r * 1.6), col, s, max(3, r * 0.022), 0.4)


def beam(c, a, b, w, t, col, hot):
    """A thick beam from a to b with a rippling edge and a white middle."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    c.save()
    c.translate(*a)
    c.rotate(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    n = max(6, int(L / 40))
    for k, (sc, q, al, bl) in enumerate(((2.3, col, 0.35, w * 0.5), (1.45, col, 0.9, 0), (1.0, hot, 1, 0), (0.6, 0xFFFFFF, 1, 0))):
        up, dn = [], []
        for i in range(n + 1):
            x = L * i / n
            e = w * sc * min(1, 0.35 + x / 130) * (1 + 0.13 * sin(x * 0.024 - t * 50 + k) + 0.07 * sin(x * 0.061 - t * 83))
            up.append((x, -e))
            dn.append((x, e))
        c.drawPath(poly(up + dn[::-1]), fill(q, al, ADD if k == 0 else None, bl))
    c.restore()


# ------------------------------------------------------------------ places. Each is painted once and kept
_KEPT = {}


def kept(name, w, h, paint):
    if name not in _KEPT:
        s = skia.Surface(w, h)
        paint(s.getCanvas())
        _KEPT[name] = s.makeImageSnapshot()
    return _KEPT[name]


SMOOTH = skia.SamplingOptions(skia.FilterMode.kLinear)


def show(c, img, x, y, k=1.0, a=1.0):
    c.drawImageRect(img, skia.Rect.MakeXYWH(x, y, img.width() * k, img.height() * k), SMOOTH, skia.Paint(Alphaf=a))


SKIES = {"night": ((0x0A0A2A, 0x231651, 0x5C2A78, 0xC24E73), 0xF3DDB4), "red": ((0x12051E, 0x3D0E3A, 0x8E1F3F, 0xE2593A), 0xF2A878), "dawn": ((0x3F5FA8, 0x8A8FD0, 0xF3A9A0, 0xFFE0A0), 0xFFFFFF)}


def sky(c, kind="night", moon=True, x=0.0, y=0.0, mx=540, my=760, mr=330):
    """Fills the screen. x and y slide the clouds for a feeling of depth."""
    cols, mc = SKIES[kind]

    def paint(g):
        g.drawPaint(shaded(vgrad(0, 1500, cols, [0, 0.4, 0.75, 1])))
        if kind != "dawn":
            for i in range(230):
                g.drawCircle(rnd(i, 1) * 1400, rnd(i, 2) ** 1.5 * 1300, 0.8 + 2.2 * rnd(i, 3) ** 4, fill(0xFFFFFF, 0.3 + 0.7 * rnd(i, 4)))
    show(c, kept("sky" + kind, 1400, 2200, paint), -160, -140)
    if moon:
        glow(c, mx, my, mr * 2.3, mc, 0.5, 0.3)
        c.drawCircle(mx, my, mr, fill(mc))
        c.save()
        cl = skia.Path()
        cl.addCircle(mx, my, mr)
        c.clipPath(cl, skia.ClipOp.kIntersect, True)
        sh = blend(mc, cols[2], 0.22)
        for i in range(9):
            c.drawCircle(mx + (rnd(i, 11) - 0.5) * 1.7 * mr, my + (rnd(i, 12) - 0.5) * 1.7 * mr, mr * (0.05 + 0.2 * rnd(i, 13) ** 2), fill(sh))
        c.drawPath(moved(cl, -mr * 0.16, -mr * 0.12), pen(sh, 0))
        c.restore()

    def clouds(g):
        for j in range(3):
            for i in range(6):
                bx, by = 1800 * rnd(i, j, 21), 120 + 250 * j + 90 * rnd(i, j, 22)
                tone = blend(cols[1 + min(j, 1)], cols[2], 0.35 + 0.25 * j)
                for q, (dy, col) in enumerate(((0, tone), (-12, blend(tone, mc, 0.32)))):
                    p = skia.Path()
                    for k in range(9):
                        u = k / 8 * 2 - 1
                        p.addOval(skia.Rect.MakeXYWH(bx + u * 230 - 80, by + dy - (1 - u * u) * 46 * rnd(k, i, j) - 22, 160, 44 - q * 12))
                    g.drawPath(p, fill(col, 0.85))
    im = kept("clouds" + kind, 2000, 900, clouds)
    for k in (0, 1):
        show(c, im, -((x * 0.25) % 2000) + 2000 * k - 300, 520 + y * 0.25)


def city(c, kind="night", x=0.0, y=0.0, layer=0, top=0):
    """A row of towers. layer 0 is far away, 1 nearer, 2 close. The bottom keeps going down."""
    cols = {"night": ((0x4A2A6E, 0x7A3F7A), (0x2A1C50, 0x3F2A66), (0x150F2C, 0x231A42)), "red": ((0x5E1C3E, 0x8E2F3F), (0x35102F, 0x50183A), (0x1B0A1E, 0x2C1230)),
            "dawn": ((0x8C8FC4, 0xB8A6C8), (0x5A6096, 0x7C74A6), (0x343660, 0x4C4A7C))}[kind][layer]

    def paint(g):
        px, i = 0, 0
        while px < 2400:
            w = int((90, 150, 230)[layer] * (0.7 + 0.8 * rnd(i, layer, 31)))
            h = (520, 760, 900)[layer] * (0.35 + 0.65 * rnd(i, layer, 32))
            w = min(w, 2400 - px)
            y0 = 1100 - h
            g.drawRect(skia.Rect.MakeLTRB(px, y0, px + w, 2600), fill(cols[0]))
            g.drawRect(skia.Rect.MakeLTRB(px, y0, px + w * 0.22, 2600), fill(cols[1]))
            if rnd(i, layer, 33) > 0.6:
                g.drawRect(skia.Rect.MakeLTRB(px + w * 0.45, y0 - 90, px + w * 0.45 + 6, y0), fill(cols[0]))
            if rnd(i, layer, 34) > 0.5:
                g.drawRect(skia.Rect.MakeLTRB(px + w * 0.2, y0 - 26, px + w * 0.7, y0), fill(cols[0]))
            step = (20, 30, 46)[layer]
            for r in range(int((2600 - y0 - 30) / step)):
                for q in range(int(w * 0.72 / step)):
                    if rnd(r, q, i, layer) > (0.62 if kind != "dawn" else 0.9):
                        g.drawRect(skia.Rect.MakeXYWH(px + w * 0.25 + q * step, y0 + 22 + r * step, step * 0.5, step * 0.6),
                                   fill((0xFFD98A, 0xFFB25E, 0x9ED8FF)[int(3 * rnd(r, q, i))], (0.45, 0.65, 0.8)[layer] * (0.5 + 0.5 * rnd(q, r))))
            px, i = px + w, i + 1
    im = kept("city%s%d" % (kind, layer), 2400, 2600, paint)
    off = (x * (0.25, 0.5, 0.85)[layer]) % 2400
    for k in (-1, 0, 1):
        if -off + 2400 * k < W + 200 and -off + 2400 * (k + 1) > -200:
            show(c, im, -off + 2400 * k, 500 + (120, 260, 420)[layer] + y * (0.25, 0.5, 0.85)[layer] + top)


def roof(c, y, x0=-1500, x1=2600, kind="night", cracks=0):
    """A rooftop whose edge is at height y, in the world of the camera."""
    a, b, e = {"night": (0x2B2349, 0x171129, 0xA66BB8), "red": (0x3A1733, 0x1C0A1C, 0xFF7A4A), "dawn": (0x6A6594, 0x3F3B66, 0xFFE3B8)}[kind]
    c.drawRect(skia.Rect.MakeLTRB(x0, y, x1, y + 2600), shaded(vgrad(y, y + 520, (a, b))))
    c.drawRect(skia.Rect.MakeLTRB(x0, y, x1, y + 9), fill(e))
    c.drawRect(skia.Rect.MakeLTRB(x0, y + 60, x1, y + 72), fill(b))
    for i in range(int(x0 // 260), int(x1 // 260) + 1):
        c.drawLine(i * 260, y + 9, i * 260 - 40, y + 60, pen(b, 5))
        c.drawRect(skia.Rect.MakeXYWH(i * 260 + 60, y + 130, 120, 190), fill(b))
        if rnd(i, 7) > 0.45:
            c.drawRect(skia.Rect.MakeXYWH(i * 260 + 70, y + 140, 100, 170), fill((0xFFC46A, 0x7CC8FF)[i % 2], 0.5))


def tank(c, x, y, k=1.0):
    """A water tank for a rooftop."""
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    for q in (-60, 0, 60):
        c.drawLine(q, 0, q * 0.9, -110, pen(0x120C22, 12))
    c.drawRect(skia.Rect.MakeLTRB(-85, -290, 85, -105), fill(0x1F1838))
    c.drawRect(skia.Rect.MakeLTRB(-85, -290, -50, -105), fill(0x7A4A8A))
    c.drawPath(poly([(-98, -288), (0, -350), (98, -288)]), fill(0x171029))
    c.drawRect(skia.Rect.MakeLTRB(-88, -215, 88, -205), fill(0x120C22))
    c.restore()
