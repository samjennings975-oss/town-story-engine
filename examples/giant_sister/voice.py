"""Adam says "My Giant Little Sister", line by line with chosen silences -> vo.wav (clip folder) and timings.json (here).

    .venv/bin/python examples/giant_sister/voice.py
"""
import json
import os
import re
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path[:0] = [os.path.join(ROOT, "audio_tools"), os.path.join(ROOT, "tools")]
import adam  # noqa: E402
import hear  # noqa: E402
import lively_man  # noqa: E402
from short_kit import V  # noqa: E402

# line, silence after it (seconds)
LINES = [("My little sister is two hundred feet tall,", .06), ("and it's all my fault.", .30),
         ("In this town, the angrier you get, the bigger you grow.", .24),
         ("My dad stood on a toy brick.", .34), ("He went straight through the roof.", .34),
         ("My teacher marked our homework.", .24), ("We don't have a classroom any more.", .42),
         ("And there's only one way to shrink.", .16), ("You have to laugh.", .85),
         ("Me? I never get angry.", .18), ("So I'm the smallest kid in school.", .45),
         ("But last night, I ate the last slice of my sister's birthday cake.", .40),
         ("This morning, she opened the fridge.", 1.15),
         ("She went through the ceiling.", .22), ("She went through the clouds.", .22), ("Then she kicked a bus into the next town.", .45),
         ("The mayor shouted at her to stop.", .20), ("But shouting made him angry.", .30), ("So now there were two of them.", .40),
         ("They smashed the shops.", .20), ("They smashed the school.", .24), ("All the kids cheered.", .40),
         ("I yelled, \"I'm sorry!\"", .26), ("But she couldn't hear me.", .18), ("I was the size of a crumb.", .40),
         ("So I climbed.", .16), ("Up her shoe.", .16), ("Up her sleeve.", .16), ("All the way to the end of her nose.", .42),
         ("She looked at me.", .50), ("She took a huge breath.", .75),
         ("And I did my worst dance ever.", 1.60), ("Then I slipped,", .30), ("and landed in a giant bogey.", .80),
         ("She laughed so hard, she shrank all the way back down.", .45),
         ("I even bought her a new cake.", .20), ("Everything was perfect.", .60),
         ("Then Mum came home,", .30), ("and saw the house.", 1.70)]
SR, START = adam.SR, 0.08
OUT = os.path.join(ROOT, "bounce", "clips", "giant_sister")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    out, t, words, times, said = [np.zeros(int(SR * START), np.float32)], START, [], [], []
    tts = lively_man._load()[0]
    for i, (line, gap) in enumerate(LINES):
        s = adam.sentences(line)[0]
        ws = line.split()
        ph = [len(re.sub("[ˈˌ]", "", tts.tokenizer.phonemize(w.strip(",.?!\""), "en-us"))) for w in ws]
        for w, (_, a, b) in zip(ws, V.word_times([re.sub(r"[.!?\"]+$", ",", w) for w in ws], ph, s)):
            words.append(w)
            times.append([round(t + a, 3), round(t + b, 3)])
        said.append(("line%d" % i, s, SR, line))
        out += [s, np.zeros(int(SR * gap), np.float32)]
        t += len(s) / SR + gap
    hear.check(said)
    sf.write(OUT + "/vo.wav", np.concatenate(out), SR)
    json.dump(dict(words=words, times=times, duration=round(t, 3)), open(HERE + "/timings.json", "w"))
    print(round(t, 2), "seconds")
    print(" ".join("%s@%.2f" % (w, a) for w, (a, _) in zip(words, times)))
