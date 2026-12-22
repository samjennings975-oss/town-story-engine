"""The thumbnail for newton_leibniz.py: python tools/newton_leibniz_thumbnail.py out.jpg [--words "WHO STOLE|CALCULUS?"]"""
import argparse

import skia

import newton_leibniz as N
import pendulum_video as V
from pendulum_thumbnail import headline


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--words", default="WHO STOLE|CALCULUS?")
    a = ap.parse_args()
    s = skia.Surface(V.W * 2, V.H * 2)
    c = s.getCanvas()
    c.scale(2, 2)
    c.drawImage(V.Film.background(None), 0, 0)
    c.drawPath(N.path([(0, 0), (640, 0), (440, 1920), (0, 1920)]), V.fill(V.ARM[1], 0.34))
    c.drawPath(N.path([(1080, 0), (640, 0), (440, 1920), (1080, 1920)]), V.fill(V.ARM[2], 0.34))
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((540, 720), 620, [V.rgb(V.ARM[0], 0.45), V.rgb(V.ARM[0], 0)])))
    N.ess(c, 540, 660, 265, 88, 1, V.INK, 104)
    N.ess(c, 540, 660, 265, 88, 1, V.ARM[0], 60)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 0, 1080, 1420))
    N.figure(c, 225, 1600, 1.75, "newton", 10, 150, 0.8, "angry", t=0.1)
    N.figure(c, 855, 1600, 1.75, "leibniz", 150, 10, -0.8, "angry", t=0.1)
    c.restore()
    one, two = a.words.split("|")
    headline(c, one, 345, 860, V.CREAM)
    headline(c, two, 1470, 960, V.ARM[0])
    s.makeImageSnapshot().save(a.out, skia.kJPEG)


if __name__ == "__main__":
    main()
