"""The thumbnail for dont_wave_back.py: python tools/dont_wave_back_thumbnail.py out.jpg [--words "DON'T|WAVE BACK"]"""
import argparse

import skia

import dont_wave_back as D
import pendulum_video as V
from pendulum_thumbnail import headline


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--words", default="DON'T|WAVE BACK")
    a = ap.parse_args()
    s = skia.Surface(V.W * 2, V.H * 2)
    c = s.getCanvas()
    c.scale(2, 2)
    with D.cam(c, 590, 900, 1.55):
        smooth = skia.SamplingOptions(skia.FilterMode.kLinear)
        for name, on in (("off", False), ("on", True)):
            c.drawImage(D.pic(name, D.night_street(on)), 0, 0, smooth)
    D.glow(c, 520, 760, 760, 0xFFD98A, 0.5)
    with D.light(1.0, 0.96, 0.84):
        D.tall_man(c, 420, 2560, 2.05, 176, 1.0, 0.4, 9, 0.15, 1, 1, rim=0xF0C468)
    D.Film.finish(None, c, 0)
    one, two = a.words.split("|")
    headline(c, one, 1240, 620, 0xFFF6DF)
    headline(c, two, 1470, 960, D.RED)
    s.makeImageSnapshot().save(a.out, skia.kJPEG)


if __name__ == "__main__":
    main()
