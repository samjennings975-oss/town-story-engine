"""Extra faces for this story: brows that really look angry, crossed eyes, a proper worried look. Writes them to
assets/generated/faces.    .venv/bin/python examples/giant_sister/faces.py"""
import math
import os

import skia

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "generated", "faces")
INK = 0xFF161616


def face(name, brow, pupil=(0, 0), r=22, mouth=None, eye=1.0, cheeks=None, extra=None):
    s = skia.Surface(1024, 1024)
    c = s.getCanvas()
    c.clear(0)
    F = lambda col: skia.Paint(Color=col, AntiAlias=True)  # noqa: E731
    P = lambda w: skia.Paint(Color=INK, AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)  # noqa: E731
    for sx in (-1, 1):
        x, y = 512 + sx * 168, 470
        if cheeks:
            c.drawOval(skia.Rect.MakeXYWH(x + sx * 40 - 120, y + 100, 240, 130), skia.Paint(Color=cheeks, AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)))
        w, h = 146 * eye, 130 * eye
        c.drawOval(skia.Rect.MakeXYWH(x - w, y - h, 2 * w, 2 * h), F(0xFFFFFFFF))
        c.drawOval(skia.Rect.MakeXYWH(x - w, y - h, 2 * w, 2 * h), P(22))
        px = -sx * pupil[0] if name == "crosseyed" else pupil[0]
        c.drawCircle(x + px, y + pupil[1], r * 1.6, F(INK))
        a, b, z = brow                                  # height of the inner end, of the outer end, thickness
        c.drawLine(x - sx * 120, y - a, x + sx * 130, y - b, P(z))
    if mouth == "teeth":
        q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(352, 690, 320, 120), 40, 40)
        c.drawRRect(q, F(0xFFFFFFFF))
        for i in range(1, 6):
            c.drawLine(352 + i * 53, 700, 352 + i * 53, 800, P(9))
        c.drawLine(360, 750, 664, 750, P(9))
        c.drawRRect(q, P(22))
    elif mouth == "roar":
        q = skia.Path()
        q.moveTo(340, 690)
        q.quadTo(512, 640, 684, 690)
        q.quadTo(720, 960, 512, 965)
        q.quadTo(304, 960, 340, 690)
        q.close()
        c.save()
        c.clipPath(q, True)
        c.drawPaint(F(0xFF4A0D17))
        c.drawOval(skia.Rect.MakeXYWH(400, 860, 224, 160), F(0xFFFF6B7A))
        c.drawRect(skia.Rect.MakeXYWH(300, 620, 424, 92), F(0xFFFFFFFF))
        c.restore()
        c.drawPath(q, P(22))
    elif mouth == "frown":
        q = skia.Path()
        q.moveTo(410, 780)
        q.quadTo(512, 690, 614, 780)
        c.drawPath(q, P(24))
    elif mouth == "o":
        c.drawCircle(512, 770, 60, F(0xFF4A0D17))
        c.drawCircle(512, 770, 60, P(20))
    elif mouth == "wobble":
        q = skia.Path()
        q.moveTo(400, 760)
        for i in range(4):
            q.quadTo(428 + i * 56, 760 + (-34 if i % 2 else 34), 456 + i * 56, 760)
        c.drawPath(q, P(22))
    s.makeImageSnapshot().save(os.path.join(OUT, name + ".png"), skia.kPNG)


face("mad", (110, 215, 46), (0, 14), mouth="teeth", eye=.92, cheeks=0x66FF3A2A)
face("rage", (96, 235, 58), (0, 6), r=16, mouth="roar", eye=1.0, cheeks=0xB0FF2A1E)
face("frown", (130, 200, 40), (0, 16), mouth="frown", eye=.92)
face("crosseyed", (196, 180, 34), (72, 62), r=24, mouth="o", eye=1.05)
face("crossmad", (120, 210, 46), (72, 62), r=24, mouth="frown", eye=1.0, cheeks=0x80FF2A1E)
face("sorry", (225, 160, 32), (0, 10), mouth="wobble", eye=1.0)
