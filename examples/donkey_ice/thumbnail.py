"""The thumbnail of "The Donkey and the Ice": the donkey flat on the ice, the old man skating past behind.

    python examples/donkey_ice/thumbnail.py plan bounce/clips/donkey_thumb        (a copy of the clip: only beat 0 is restaged)
    python bounce/tools/stills.py bounce/clips/donkey_thumb --beats 0 --at 0.13 --res 1080x1920 --quality final --samples 8 --cols 1 --plain --out still.jpg
    python examples/donkey_ice/thumbnail.py words still.jpg thumbnail.jpg
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def plan(clip):
    import make_plan as P
    b = P.BEATS[0]
    b.update(set=P.LAKE, place={P.M: [4.6, -9.5, 0]}, wear=P.SK, props=[], sfx=[], signs=[], frames=[P.box("pic", [0.6, -2, 0], [8.6, 6, 7])],
             turkeys=[P.donkey([-0.6, 0, -14], [[0, "face", "scared"], [0, "splat", 0.1]])],
             do=[P.do(P.M, "pose", 0, pose={"arms.raise": [70, 70], "torso.roll": -10, "lleg.swing": -38, "torso.pitch": 8}, face="joy", keep=True)],
             shots=[P.shot(0, "prop:pic", "medium", 4)])
    json.dump(P.plan, open(os.path.join(clip, "plan.json"), "w", encoding="utf8"), indent=1, ensure_ascii=False)


def words(src, out):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(src).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    font = os.path.join(HERE, "..", "..", "assets", "fonts", "Montserrat-900.ttf")
    for text, y, col in (("NEVER", 250, "#ffffff"), ("AGAIN!", 460, "#ffd21f")):
        size = 100
        f = ImageFont.truetype(font, size)
        f = ImageFont.truetype(font, int(size * 860 / d.textlength(text, font=f)))
        d.text((540, y), text, font=f, fill=col, anchor="mm", stroke_width=16, stroke_fill="#10203a")
    im.save(out, quality=93)


if __name__ == "__main__":
    plan(sys.argv[2]) if sys.argv[1] == "plan" else words(sys.argv[2], sys.argv[3])
