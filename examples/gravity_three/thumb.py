"""The thumbnail:  thumb.py out.jpg"""
import sys

import finish as F
import skia
from PIL import Image

pg = skia.Surface(F.W, F.H)
c = pg.getCanvas()
im = F.raw(8)[1]
c.save()
c.translate(540, 960)
c.scale(1.16, 1.16)
c.translate(-560, -900)
c.drawImageRect(im, skia.Rect.MakeWH(F.W, F.H), F.SMOOTH, skia.Paint(ColorFilter=F.grade(False)))
c.restore()
F.radial(c, 540, 900, 640, F.WHITE, 5, 60, .75)
c.drawPaint(F.shaded(skia.GradientShader.MakeLinear([(0, 0), (0, F.H)], [F.rgb(0x05030C, .55), F.rgb(0x05030C, 0), F.rgb(0x05030C, 0), F.rgb(0x05030C, .5)], [0, .3, .65, 1])))
F.text(c, "GRAVITY", 540, 300, 230, F.WHITE, tilt=-4, wide=960)
F.text(c, "OFF", 540, 1540, 330, F.RED, tilt=-4, wide=960)
a = pg.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
Image.fromarray(a).save(sys.argv[1], quality=93)
