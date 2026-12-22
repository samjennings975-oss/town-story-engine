"""The thumbnail for the Bessel piston Short: python tools/piston_thumbnail.py out.jpg"""
import sys

import skia

from piston_function import AMB, BG, D, ICE, MID, WHITE, Cam, Ink, fill, pen, serif, sound_shade, surface

ink = Ink()
ink.begin()
R = 13.0
surface(ink, lambda r: 12.5 * D(r), R, Cam(0.6, 0.47, 43, cy=950, R=R, cz=3.2), lambda z, r: sound_shade(z / 12.5, r), rings=30, lw=3.2)
ink.tex(r"\dfrac{2\,J_1(x)}{x}", MID, 1620, 180, tint={"x": AMB, "J": ICE}, glow=0.35)
ink.end()
for s, y, size, col in (("One equation.", 235, 150, WHITE), ("Sound and starlight.", 385, 108, AMB)):
    f = serif(size)
    x = MID - f.measureText(s) / 2
    ink.c.drawString(s, x, y, f, pen(BG, 24, 0.8))
    ink.c.drawString(s, x, y, f, fill(col))
ink.s.makeImageSnapshot().save(sys.argv[1], skia.kJPEG, 95)
