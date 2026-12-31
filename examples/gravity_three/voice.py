"""Adam says "Gravity Stops at Three", sentence by sentence with chosen silences -> vo.wav and timings.json in the clip folder."""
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

# sentence, silence after it (seconds)
LINES = [("I'm falling into the sky.", .42),
         ("In this town, gravity switches off at three o'clock.", .20), ("Every day.", .22), ("For ten seconds.", .34),
         ("So at two fifty-nine, everybody grabs something.", .14), ("My teacher hugs a tree.", .30), ("My gran straps herself to the sofa.", .34),
         ("The sofa isn't strapped to anything.", .55), ("Ten seconds later, everyone lands, and we all go home.", .40),
         ("But today, the town clock got stuck.", .30), ("On three.", .55),
         ("Ten seconds went by.", .28), ("Then twenty.", .34), ("Then the trees ripped out of the ground.", .24),
         ("The cars went up.", .14), ("The school bus went up.", .20), ("Then my best friend Max went up.", .60),
         ("So I let go too.", .55),
         ("I fell past the roofs.", .16), ("I fell past the birds.", .16), ("And I grabbed the hand of the clock.", .45),
         ("I pushed it forward.", .28), ("One minute past three.", .22), ("Gravity came back.", .50),
         ("Then I looked up.", .34), ("The whole town was a mile high.", .30), ("And now they were falling.", .34),
         ("So I pulled the hand back.", .20), ("They stopped.", .42),
         ("Forward.", .20), ("They dropped.", .20), ("Back.", .20), ("They stopped.", .24),
         ("Drop.", .20), ("Stop.", .20), ("Drop.", .20), ("Stop.", .24), ("All the way to the ground.", .42),
         ("Everyone was safe.", .24), ("I was a hero.", .60),
         ("Then my teacher said, \"Where's the school bus?\"", .75), ("And we all looked up.", 1.75)]
SR, START = adam.SR, 0.08

if __name__ == "__main__":
    out, t, words, times, said = [np.zeros(int(SR * START), np.float32)], START, [], [], []
    tts = lively_man._load()[0]
    for i, (line, gap) in enumerate(LINES):
        s = adam.sentences(line)[0]
        ws = line.split()
        ph = [len(re.sub("[ˈˌ]", "", tts.tokenizer.phonemize(w.strip(",.?!\""), "en-us"))) for w in ws]
        for w, (_, a, b) in zip(ws, V.word_times([re.sub(r"[.!?\"]+$", ",", w).strip('"') for w in ws], ph, s)):
            words.append(w)
            times.append([round(t + a, 3), round(t + b, 3)])
        said.append(("line%d" % i, s, SR, line))
        out += [s, np.zeros(int(SR * gap), np.float32)]
        t += len(s) / SR + gap
    hear.check(said)
    os.makedirs(sys.argv[1], exist_ok=True)
    sf.write(sys.argv[1] + "/vo.wav", np.concatenate(out), SR)
    json.dump(dict(words=words, times=times, duration=round(t, 3)), open(sys.argv[1] + "/timings.json", "w"))
    print(round(t, 2), "seconds")
    print(" ".join("%s@%.2f" % (w, a) for w, (a, _) in zip(words, times)))
