"""The thumbnail of "Zero": the boy with no powers holding up the meteor with one hand.

    python examples/superpowers/thumbnail.py plan bounce/clips/superpowers_thumb      (a copy of the clip: beat 0 is restaged)
    python bounce/tools/stills.py bounce/clips/superpowers_thumb --beats 0 --at 0.5 --res 1080x1920 --quality final --samples 16 --cols 1 --plain --out still.jpg
    python examples/superpowers/thumbnail.py words still.jpg thumbnail.jpg
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def plan(clip):
    import importlib.util
    spec = importlib.util.spec_from_file_location("superpowers_plan", os.path.join(HERE, "make_plan.py"))
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    b = P.BEATS[0]
    b.update(set=P.STREET, look=P.NIGHT, place={P.Z: [0, 1.0, -6]}, wear=P.CAPES, sfx=[], fx=[], signs=[],
             props=[P.rock([0, 1.2, -1.2, 5.9], [3, 1.2, -1.2, 5.9]), P.prop("force_shield", [1.5, 1.0, 5.35])],
             do=[P.do(P.Z, "pose", 0, **P.HOLD), P.do(P.Z, "face", 0, face="smug")],
             frames=[P.box("pic", [0.7, 0.5, -6.4], [9, 3, 20])], shots=[P.shot(0, "prop:pic", 0.86, -4, "ground")])
    json.dump(P.plan, open(os.path.join(clip, "plan.json"), "w", encoding="utf8"), indent=1, ensure_ascii=False)


def words(src, out):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(src).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    font = os.path.join(HERE, "..", "..", "assets", "fonts", "Montserrat-900.ttf")
    for text, y, col in (("POWER:", 230, "#ffffff"), ("ZERO?", 450, "#5bff8a")):
        f = ImageFont.truetype(font, int(100 * 860 / d.textlength(text, font=ImageFont.truetype(font, 100))))
        d.text((540, y), text, font=f, fill=col, anchor="mm", stroke_width=18, stroke_fill="#120c26")
    im.save(out, quality=93)


if __name__ == "__main__":
    plan(sys.argv[2]) if sys.argv[1] == "plan" else words(sys.argv[2], sys.argv[3])
