"""The cat of the cat map Short, drawn here in code so the picture is our own: cat(n) -> n x n x 3 uint8."""
import math

import numpy as np
import skia


def rgb(h, a=1.0):
    return skia.Color((h >> 16) & 255, (h >> 8) & 255, h & 255, int(255 * a))


def soft(col, blur, a=1.0):
    return skia.Paint(Color=rgb(col, a), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))


def shape(start, *curves):
    p = skia.PathBuilder().moveTo(*start)
    for q in curves:
        (p.lineTo if len(q) == 2 else p.quadTo if len(q) == 4 else p.cubicTo)(*q)
    return p.close().detach()


def both(c, draw):
    """Draws the left half's things on both sides."""
    for s in (1, -1):
        c.save()
        c.translate(500, 0)
        c.scale(s, 1)
        c.translate(-500, 0)
        draw(s)
        c.restore()


def cat(n):
    big = skia.Surface(1000, 1000)
    c, rng = big.getCanvas(), np.random.default_rng(3)
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((500, 430), 760, [rgb(0x2FA7B5), rgb(0x14597F), rgb(0x0B2450)], [0, 0.55, 1])))

    def hairs(cx, cy, rx, ry, count, length, cols, away=(500, 560)):
        for _ in range(count):
            r, a = math.sqrt(rng.random()), rng.uniform(0, 2 * math.pi)
            x, y = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)
            d = math.atan2(y - away[1], x - away[0]) + rng.normal(0, 0.25)
            m = length * rng.uniform(0.6, 1.3)
            c.drawLine(x, y, x + m * math.cos(d), y + m * math.sin(d),
                       skia.Paint(Color=rgb(cols[rng.integers(len(cols))], 0.5), AntiAlias=True, StrokeWidth=3, StrokeCap=skia.Paint.kRound_Cap))

    fur, dark, light = 0xE8892F, 0xA84A14, 0xFFC27A
    # body
    body = shape((130, 1000), (160, 760, 330, 700), (670, 700), (840, 760, 870, 1000))
    c.drawPath(body, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 700), (0, 1000)], [rgb(dark), rgb(fur)])))
    c.save()
    c.clipPath(body, True)
    hairs(500, 900, 380, 200, 900, 46, [fur, dark, light], (500, 500))
    c.drawOval(skia.Rect.MakeLTRB(350, 760, 650, 1120), soft(0xFFF1DC, 22))
    hairs(500, 920, 140, 140, 260, 40, [0xFFFFFF, 0xF0D3B0], (500, 600))
    c.restore()

    def ear(s):
        c.drawPath(shape((190, 470), (150, 250, 178, 84), (330, 150, 440, 300)), skia.Paint(AntiAlias=True, Color=rgb(fur)))
        c.drawPath(shape((236, 400), (196, 260, 212, 158), (320, 210, 380, 300)), soft(0xF29A94, 6))
        c.drawPath(shape((300, 400), (270, 300, 226, 180), (330, 270, 390, 330)), soft(light, 7, 0.75))
    both(c, ear)
    # head
    head = shape((500, 250), (690, 240, 850, 350, 850, 540), (850, 720, 690, 820, 500, 820), (310, 820, 150, 720, 150, 540), (150, 350, 310, 240, 500, 250))
    c.drawPath(head, soft(0x3A1606, 24, 0.55))
    c.drawPath(head, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((500, 480), 400, [rgb(0xFFA94F), rgb(fur), rgb(0xC9651C)], [0, 0.6, 1])))
    c.save()
    c.clipPath(head, True)
    hairs(500, 540, 350, 290, 1500, 34, [fur, light, 0xC9651C])
    c.restore()

    def stripes(s):
        for q in (((470, 262), (462, 330, 480, 400), (500, 330, 500, 258)), ((392, 262), (392, 330, 432, 390), (440, 320, 432, 254)), ((312, 296), (330, 350, 372, 386), (366, 330, 356, 272)),
                  ((150, 520), (220, 540, 286, 590), (220, 572, 152, 566)), ((160, 610), (230, 612, 300, 640), (230, 650, 176, 660)), ((206, 700), (260, 680, 330, 690), (280, 720, 240, 742))):
            c.drawPath(shape(*q), soft(dark, 4, 0.9))
        c.drawOval(skia.Rect.MakeLTRB(268, 405, 450, 570), soft(0xFFE3BC, 12))
    both(c, stripes)
    # muzzle
    both(c, lambda s: c.drawOval(skia.Rect.MakeLTRB(352, 610, 520, 772), soft(0xFFF4E4, 9)))
    c.drawOval(skia.Rect.MakeLTRB(430, 720, 570, 812), soft(0xFFF4E4, 9))

    def eye(s):
        e = shape((282, 505), (300, 410, 372, 412), (440, 424, 446, 520), (400, 568, 350, 562), (300, 556, 282, 505))
        c.drawPath(e, skia.Paint(Color=rgb(0x2A1208), AntiAlias=True, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=20))
        c.drawPath(e, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((366, 500), 84, [rgb(0xE9FF9A), rgb(0x7FD63C), rgb(0x1F8A3C)], [0, 0.55, 1])))
        c.drawOval(skia.Rect.MakeLTRB(338, 420, 394, 560), skia.Paint(Color=rgb(0x07090C), AntiAlias=True))
    both(c, eye)
    for x in (352, 620):
        c.drawCircle(x, 455, 15, skia.Paint(Color=rgb(0xFFFFFF), AntiAlias=True))
    c.drawPath(shape((450, 624), (500, 604, 550, 624), (546, 662, 500, 684), (454, 662, 450, 624)), skia.Paint(Color=rgb(0xE8657A), AntiAlias=True))
    line = skia.Paint(Color=rgb(0x4A1D0C), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=9, StrokeCap=skia.Paint.kRound_Cap)

    def mouth(s):
        c.drawPath(skia.PathBuilder().moveTo(500, 684).lineTo(500, 712).quadTo(470, 762, 410, 736).detach(), line)
        for y, e, k in ((668, 640, 30), (694, 700, 34), (718, 764, 30)):
            c.drawPath(skia.PathBuilder().moveTo(396, y).quadTo(230, e - k, 70, e).detach(),
                       skia.Paint(Color=rgb(0xFFFFFF, 0.95), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, StrokeCap=skia.Paint.kRound_Cap))
    both(c, mouth)
    small = skia.Surface(n, n)
    small.getCanvas().drawImageRect(big.makeImageSnapshot(), skia.Rect.MakeWH(n, n), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    return small.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].copy()
