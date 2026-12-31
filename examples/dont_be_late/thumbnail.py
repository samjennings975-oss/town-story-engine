"""thumbnail.py picture.png out.jpg   (picture: scene 0, picture 32, drawn at 1080x1920)"""
import os
import sys

import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finish as F  # noqa: E402

s = skia.Surface(1080, 1920)
c = s.getCanvas()
c.drawImageRect(skia.Image.open(sys.argv[1]), skia.Rect.MakeWH(1080, 1920), F.SMOOTH, skia.Paint(ColorFilter=F.grade(True)))
F.radial(c, 540, 900, 760, 0xFFE9C8, 5, 60, .7)
F.text(c, "DON'T BE", 540, 1390, 215, 0xFFFFFF, tilt=-5, wide=940)
F.text(c, "LATE", 540, 1620, 360, 0xFF3B30, tilt=-5, wide=900)
s.makeImageSnapshot().save(sys.argv[2], skia.kJPEG, 92)
