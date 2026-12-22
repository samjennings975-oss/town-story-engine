"""The thumbnail for archimedes_pi.py: python tools/archimedes_thumbnail.py out.jpg [--words "PI GOT|TRAPPED"]"""
import argparse
import math

import skia

import archimedes_pi as A
import pendulum_video as V
from pendulum_thumbnail import headline


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--words", default="PI GOT|TRAPPED")
    a = ap.parse_args()
    top, bottom = a.words.split("|")
    s = skia.Surface(V.W * 2, V.H * 2)
    c = s.getCanvas()
    c.scale(2, 2)
    c.drawImage(V.Film.background(None), 0, 0)
    cx, cy, r = 540, 830, 400
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((cx, cy), 760, [V.rgb(0x5A6BD8, 0.8), V.rgb(V.NIGHT, 0)])))
    out, ins = A.path(A.outer(cx, cy, r, 0)), A.path(A.inner(cx, cy, r, 0))
    c.drawPath(ins, V.fill(V.INK, 0.45))
    for p, col, w in ((out, A.OUT, 34), (ins, A.IN, 34)):
        c.drawPath(p, V.pen(V.INK, w + 24))
        c.drawPath(p, V.pen(col, w))
    c.drawCircle(cx, cy, r, V.pen(V.INK, 26))
    c.drawCircle(cx, cy, r, V.pen(V.CREAM, 13))
    f = V.font("it", 640)
    x, y = cx + 45 - f.measureText("π") / 2, cy + 60
    c.drawString("π", x, y, f, V.pen(V.INK, 62))
    c.drawString("π", x, y, f, V.pen(A.YEL, 22))
    c.drawString("π", x, y, f, V.fill(A.YEL))
    A.person(c, 215, 1405, 1.55, arm=1.2, look=0.5)
    headline(c, top, 330, 640, V.CREAM)
    headline(c, bottom, 1550, 980, A.OUT)
    s.makeImageSnapshot().save(a.out, skia.kJPEG)


if __name__ == "__main__":
    main()
