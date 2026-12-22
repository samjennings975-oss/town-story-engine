"""The thumbnail for pendulum_video.py: python tools/pendulum_thumbnail.py out.jpg [--at 8.2] [--words "TOTAL,CHAOS"]"""
import argparse
import os
import tempfile

import numpy as np
import skia

import pendulum_video as V


def burst(c, sim, t, px, py, L):
    """The fifty pendulums caught in the moment they fly apart, each with the path it just took."""
    n = V.FAN
    cols = [V.mix(V.ARM[0], V.ARM[1], u * 2) if u < 0.5 else V.mix(V.ARM[1], V.ARM[2], u * 2 - 1) for u in np.linspace(0, 1, n)]
    glow = skia.Paint(Shader=skia.GradientShader.MakeRadial((px, py), L * 3.1, [V.rgb(0x5A6BD8, 0.75), V.rgb(V.NIGHT, 0)]))
    c.drawPaint(glow)
    for i in range(n):
        V.trail(c, sim, t, px, py, L, 0.5, 9, 0.75, i, cols[i])
    th = sim.th[int(t * 1000)]
    for i in range(n):
        p = V.joints(th[i], px, py, L)
        for a, b in zip(p, p[1:]):
            c.drawLine(*a, *b, V.pen(cols[i], 8, 0.7))
        for k, q in enumerate(p[1:]):
            r = (15, 20, 30)[k]
            c.drawCircle(*q, r + 4, V.fill(V.INK))
            c.drawCircle(*q, r, V.fill(cols[i]))
            c.drawCircle(q[0] - r * 0.3, q[1] - r * 0.3, r * 0.25, V.fill(0xFFFFFF, 0.6))


def hero(c, th, px, py, L):
    """One big, chunky triple pendulum in front."""
    p = V.joints(th, px, py, L)
    for w, dark in ((58, True), (34, False)):
        for i in range(3):
            c.drawLine(*p[i], *p[i + 1], V.pen(V.INK if dark else V.ARM[i], w))
    c.drawLine(px - 100, py, px + 100, py, V.pen(V.INK, 46))
    c.drawLine(px - 100, py, px + 100, py, V.pen(V.CREAM, 24))
    c.drawCircle(px, py, 26, V.fill(V.CREAM))
    for i, (x, y) in enumerate(p[1:]):
        r = 72
        c.drawCircle(x, y, r + 13, V.fill(V.INK))
        c.drawCircle(x, y, r, V.fill(V.ARM[i]))
        c.drawCircle(x - r * 0.32, y - r * 0.34, r * 0.24, V.fill(0xFFFFFF, 0.75))


def headline(c, s, y, width, col):
    f = V.font("cap", 100)
    size = 100 * width / f.measureText(s)
    f = V.font("cap", size)
    x = V.MID - width / 2
    c.drawString(s, x, y + 10, f, V.pen(V.INK, 46))
    c.drawString(s, x, y, f, V.pen(V.INK, 40))
    c.drawString(s, x, y, f, V.fill(col))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--at", type=float, default=8.55, help="seconds after the fifty pendulums let go")
    ap.add_argument("--words", default="TOTAL,CHAOS")
    ap.add_argument("--cache", default=os.path.join(tempfile.gettempdir(), "pendulum_voice"))
    a = ap.parse_args()
    film = V.Film(a.cache)
    s = skia.Surface(V.W * 2, V.H * 2)
    c = s.getCanvas()
    c.scale(2, 2)
    c.drawImage(film.bg, 0, 0)
    burst(c, film.fan, a.at, 520, 830, 225)
    c.drawPaint(V.fill(V.NIGHT, 0.3))
    pose = np.array([-1.15, 0.75, 1.75])
    hero(c, pose, 560, 480, 285)
    one, two = a.words.split(",")
    headline(c, one, 370, 760, V.CREAM)
    box = skia.Rect.MakeXYWH(V.MID - 425, 1235, 850, 415)
    c.drawRoundRect(box, 40, 40, V.fill(V.INK, 0.9))
    film.live(c, pose, V.MID, 1465, 245, 110, 88)
    headline(c, two, 1245, 960, V.ARM[1])
    s.makeImageSnapshot().save(a.out, skia.kJPEG)


if __name__ == "__main__":
    main()
