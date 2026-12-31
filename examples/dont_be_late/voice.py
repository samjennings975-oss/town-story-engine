"""Adam says "Don't Be Late", line by line with chosen silences -> vo.wav and timings.json in the clip folder.

    .venv/bin/python examples/dont_be_late/voice.py bounce/clips/dont_be_late"""
import json
import os
import re
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path[:0] = [os.path.join(ROOT, "audio_tools"), os.path.join(ROOT, "tools")]
import adam  # noqa: E402
import hear  # noqa: E402
import lively_man  # noqa: E402
from short_kit import V  # noqa: E402

# line, silence after it (seconds)
LINES = [("This giant is about to eat my little brother.", .45),
         ("In this town, when the school bell rings, the giant eats whoever is still outside.", .35),
         ("On Monday, he ate the postman.", .55), ("On Tuesday, he ate the ice cream van.", .35), ("It was still playing music.", 1.15),
         ("So nobody is ever late.", .22), ("Except me.", .22), ("I'm late every single day.", .35),
         ("But today, I made it.", .18), ("One second to spare.", .5),
         ("Then I looked out of the window.", .2), ("My little brother was still at the gate.", .4),
         ("The bell rang.", 1.15), ("Boom.", .5), ("Boom.", .5), ("Boom.", .65),
         ("The teacher locked the door.", .45), ("So I jumped out of the window.", .5),
         ("I threw my bag at the giant.", .25), ("He ate it.", .4), ("I threw a bike.", .25), ("He ate that too.", .5),
         ("He picked up my brother by his backpack.", .25), ("And he opened his mouth.", .8),
         ("That's when I remembered the rule.", .25), ("He eats whoever is outside.", .55), ("And he was outside.", 1.0),
         ("So I ran to the bell, and I rang it again.", 1.35),
         ("The giant stopped.", .4), ("He looked down at his own foot.", .75), ("And he took a bite.", .95),
         ("Gulp.", .5), ("Gulp.", .5), ("Gulp.", .55), ("Gone!", 1.0),
         ("All that was left was one ice cream van.", .3), ("Still playing music.", 1.3),
         ("Now I'm never late for school.", .3), ("Because now, I ring the bell.", 1.6)]
SR, START = adam.SR, 0.10

if __name__ == "__main__":
    out, t, words, times, said = [np.zeros(int(SR * START), np.float32)], START, [], [], []
    tts = lively_man._load()[0]
    for i, (line, gap) in enumerate(LINES):
        s = adam.sentences(line)[0]
        ws = line.split()
        ph = [len(re.sub("[ˈˌ]", "", tts.tokenizer.phonemize(w.strip(",.?!"), "en-us"))) for w in ws]
        for w, (_, a, b) in zip(ws, V.word_times([re.sub(r"[.!?]+$", ",", w) for w in ws], ph, s)):
            words.append(w)
            times.append([round(t + a, 3), round(t + b, 3)])
        said.append(("line%d" % i, s, SR, line))
        out += [s, np.zeros(int(SR * gap), np.float32)]
        t += len(s) / SR + gap
    hear.check(said)
    sf.write(sys.argv[1] + "/vo.wav", np.concatenate(out), SR)
    json.dump(dict(words=words, times=times, duration=round(t, 3)), open(sys.argv[1] + "/timings.json", "w"))
    print(round(t, 2), "seconds")
    print(" ".join("%s@%.2f" % (w, a) for w, (a, _) in zip(words, times)))
