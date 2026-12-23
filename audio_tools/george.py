"""George, the narrator of the maths channel: a calm, serious British man.

    python audio_tools/george.py script.txt out.wav

Kokoro bm_george (free, Apache 2.0) with British spelling, at a slow pace: about 145 words a minute with the pauses.
Needs the same things as lively_man.py, which does the work.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lively_man  # noqa: E402

SR = lively_man.SR
VOICE = "bm_george"
SPEED = 0.89
PAUSE = 0.55
# names the speller gets wrong: Noether, Cauchy, Fourier, Poincaré, Fermat, Lagrange, Laplace, Ramanujan, Lorenz
FIX = {"nˈQðə": "nˈɜːtə", "kˈɔːʧi": "kˈQʃi", "fˈɔːɹɪə": "fˈʊɹɪˌA", "pˌYŋkɑːɹˈA": "pwˈaŋkaɹˌA", "fˈɜːmat": "fɜːmˈɑː",
       "lˈaɡɹAnʤ": "ləɡɹˈɑːnʒ", "lˈaplAs": "ləplˈɑːs", "ɹˈamənjˌuːʤən": "ɹəmˈɑːnʊʤən", "lˈɒɹənts": "lˈɒɹɛnts"}
_spell = None


def spell(text):
    global _spell
    if _spell is None:
        lively_man._load()
        from misaki import en, espeak
        _spell = en.G2P(trf=False, british=True, fallback=espeak.EspeakFallback(british=True))
    sounds = _spell(text)[0]
    for a, b in FIX.items():
        sounds = sounds.replace(a, b)
    return (sounds,)


def sentence(text, speed=SPEED):
    """One sentence -> (samples at 24 kHz, quiet tail in samples), like lively_man.sentence()."""
    return lively_man.sentence(text, speed, VOICE, spell)


def sentences(text, speed=SPEED, pause=PAUSE):
    return lively_man.sentences(text, speed, pause, sentence)


def narrate(text, speed=SPEED, pause=PAUSE):
    return sentences(text, speed, pause)[0]


if __name__ == "__main__":
    import soundfile as sf
    sf.write(sys.argv[2], narrate(open(sys.argv[1], encoding="utf8").read()), SR)
