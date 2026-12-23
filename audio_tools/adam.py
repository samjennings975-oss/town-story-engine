"""Adam, the narrator of the meme channel: the fast, slightly high "In this town" sound.

    python audio_tools/adam.py script.txt out.wav

Kokoro am_adam (free, Apache 2.0), said at a normal pace and then sped up like a tape, so the pitch rises with it.
About 260 words a minute, with tiny pauses. Needs the same things as lively_man.py, which does the spelling.
"""
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lively_man  # noqa: E402

SR = 24000
VOICE = "am_adam"
SPEED = 0.93            # before the tape speed-up
LIFT = 1.18             # the tape speed-up: 18% faster and almost 3 semitones higher
PAUSE = 0.14


def trim(s):
    """Cut the silence round a sentence, tighter than lively_man does, with a short fade."""
    h = SR // 200
    n = len(s) // h
    e = 20 * np.log10(np.sqrt((s[:n * h].reshape(n, h) ** 2).mean(1)) / np.abs(s).max() + 1e-9)
    k = np.flatnonzero(e > -45)
    s = s[max(0, k[0] - 2) * h:(k[-1] + 6) * h].copy()
    s[-SR // 100:] *= np.linspace(1, 0, SR // 100)
    return s


def sentence(text, speed=SPEED):
    """One sentence -> (samples at 24 kHz, quiet tail in samples), like lively_man.sentence()."""
    from scipy.signal import resample_poly
    s, _ = lively_man.sentence(text, speed, VOICE)
    return resample_poly(trim(s), 50, round(50 * LIFT)).astype(np.float32), 0


def sentences(text, speed=SPEED, pause=PAUSE):
    out = []
    for part in re.findall(r"[^.!?]+[.!?]+[\"']*|[^.!?]+$", text):
        if re.search(r"\w", part):
            out += [sentence(part, speed)[0], np.zeros(int(SR * pause), np.float32)]
    return np.concatenate(out[:-1]), 0


def narrate(text, speed=SPEED, pause=PAUSE):
    return sentences(text, speed, pause)[0]


if __name__ == "__main__":
    import soundfile as sf
    sf.write(sys.argv[2], narrate(open(sys.argv[1], encoding="utf8").read()), SR)
