"""Adam says the sample script, line by line with chosen silences -> vo.wav and timings.json in the clip folder."""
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
LINES = [("I have three seconds to live.", .28), ("In this town, everyone is born with a superpower.", .10), ("My teacher throws buses.", .16),
         ("My gran breaks the sound barrier.", .42), ("Me? I scored zero.", .62), ("So when the sky caught fire, every hero flew up.", .22),
         ("Every hero came back down.", .38), ("Now it's just me.", 2.55), ("Turns out, zero was only the last digit.", 1.35)]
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
