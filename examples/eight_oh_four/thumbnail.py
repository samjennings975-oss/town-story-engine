"""The thumbnail of "8:04": Leo alone under the red sky.

    python examples/eight_oh_four/thumbnail.py plan bounce/clips/eight_oh_four_thumb      (a copy of the clip: beat 0 is restaged)
    python bounce/tools/stills.py bounce/clips/eight_oh_four_thumb --beats 0 --at 0.6 --res 1080x1920 --quality final --samples 16 --cols 1 --plain --out still.jpg
    python examples/eight_oh_four/thumbnail.py words still.jpg thumbnail.jpg
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def plan(clip):
    sys.argv[1:] = [clip]  # make_plan.py writes its plan into the folder named here
    spec = importlib.util.spec_from_file_location("eight_plan", os.path.join(HERE, "make_plan.py"))
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    path = os.path.join(clip, "plan.json")
    data = json.load(open(path, encoding="utf8"))
    b = data["beats"][0]
    b.update(place={P.L: [0, 2.6, 0]}, sfx=[], fx=[], signs=[], props=[P.prop("red_ring", [0, -60, 0.2], path=[[0, 0, -60, 0, 0.2, 0, 34], [9, 0, -60, 0, 0.2, 0, 34.1]])],
             do=[P.do(P.L, "pose", 0, pose="hands_on_head", face="terror", keep=True), P.do(P.L, "face", 0, face="terror")],
             frames=[P.box("pic", [0, 2.6, 0.4], [7, 3, 9.5])], shots=[P.shot(0, "prop:pic", 0.62, 0, "ground")])
    json.dump(data, open(path, "w", encoding="utf8"), indent=1, ensure_ascii=False)


def words(src, out):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(src).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    font = os.path.join(HERE, "..", "..", "assets", "fonts", "Montserrat-900.ttf")
    for text, y, col, wide in (("8:04", 270, "#ffffff", 760), ("EVERYONE GONE", 510, "#ffe14d", 940)):
        f = ImageFont.truetype(font, int(100 * wide / d.textlength(text, font=ImageFont.truetype(font, 100))))
        d.text((540, y), text, font=f, fill=col, anchor="mm", stroke_width=16, stroke_fill="#1a0508")
    im.save(out, quality=93)


if __name__ == "__main__":
    plan(sys.argv[2]) if sys.argv[1] == "plan" else words(sys.argv[2], sys.argv[3])
