"""The 'lively man' narrator (Kokoro am_fenrir) with clean word edges.

    python audio_tools/lively_man.py script.txt out.wav

Needs Python 3.12. bash shorts_setup.sh installs it all. By hand: pip install kokoro-onnx soundfile "misaki[en]", the
en_core_web_sm spaCy model, and the free Kokoro voice (setup_check.py --kokoro).

Two things used to blur the edges of words:
  spelling  kokoro-onnx spells sounds the espeak way ("tʃ", "oʊ", "ɜː"), but the voice learned misaki's way ("ʧ", "O",
            "ɜɹ"). Misaki does the spelling here.
  trimming  each sentence was cut off hard at 1% of its peak, which chopped the last breath of the final word. Now the
            cut is far quieter, and fades. The pause after it shrinks by the same amount, so the pace does not change.
"""
import os
import re
import sys

import numpy as np

SR = 24000
VOICE = "am_fenrir"
SPEED = 0.83            # the same pace as 0.86 had with the old spelling (within 1%, measured on 38 sentences)
PAUSE = 0.42
# Leibniz is said LIBE-nits, not LAYB-niz. The others are spellings that came out as the wrong word when a speech recogniser listened back ("now pi" -> "nelpie", "writers" -> "rioters")
FIX = {"nˈW": "nˈaʊ", "lˈAbnɪz": "lˈIbnɪts", "ɾəɹ": "ɾɚ",
       "dˈip bˈæs": "dˈip bˈAs",     # deep bass, the sound and not the fish
       "ɪvɑɹɹˈist ɡˈælwɑ": "ˌAvəɹˈist ɡælwˈɑ",     # Évariste Galois
       "fˈAʤənbˌWm": "fˈIɡənbˌWm",     # Feigenbaum
       "nˈOðəɹ": "nˈɜɹtəɹ",     # Noether, said "Nurter"
       "wˈʊlfɡæŋ pˈɔli": "wˈʊlfɡæŋ pˈWli"}     # Wolfgang Pauli
_tools = None


def _load():
    global _tools
    if _tools is None:
        from kokoro_onnx import Kokoro
        try:                                                      # if torch is there, its newest version lost this, and misaki still asks for it
            import torch
            if not hasattr(torch.jit, "script"):
                torch.jit.script = lambda f=None, *a, **k: f
        except ImportError:
            pass
        from misaki import en, espeak
        d = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")
        _tools = (Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin")),
                  en.G2P(trf=False, british=False, fallback=espeak.EspeakFallback(british=False)))
    return _tools


def soft_trim(s):
    """Cut the silence but keep the quiet start and end of the speech. Returns (samples, quiet tail in samples)."""
    peak = np.abs(s).max()
    hop = SR // 200
    n = len(s) // hop
    db = 20 * np.log10(np.sqrt(np.mean(s[:n * hop].reshape(n, hop) ** 2, axis=1)) / peak + 1e-9)
    heard = np.flatnonzero(db > -65)
    a = max(0, heard[0] * hop - SR // 100)
    b = min(len(s), (heard[-1] + 1) * hop + SR // 50)
    old_end = np.flatnonzero(np.abs(s) > 0.01 * peak)[-1] + 1
    out = s[a:b].copy()
    f, g = SR // 200, SR // 50
    out[:f] *= np.linspace(0, 1, f)
    out[-g:] *= np.linspace(1, 0, g)
    return out, max(0, b - old_end)


def sentence(text, speed=SPEED):
    """One sentence -> (samples at 24 kHz, quiet tail in samples: take it off the pause that follows)."""
    tts, spell = _load()
    sounds = spell(text.strip())[0]
    for a, b in FIX.items():
        sounds = sounds.replace(a, b)
    s, _ = tts.create(sounds, voice=VOICE, speed=speed, is_phonemes=True, trim=False)
    return soft_trim(np.asarray(s, np.float32))


def sentences(text, speed=SPEED, pause=PAUSE):
    """One or more sentences, like sentence()."""
    out, tail = [], 0
    for part in re.findall(r"[^.!?]+[.!?]+[\"']*|[^.!?]+$", text):
        if part.strip():
            s, tail = sentence(part, speed)
            out += [s, np.zeros(max(0, int(SR * pause) - tail), np.float32)]
    return np.concatenate(out[:-1]), tail


def narrate(text, speed=SPEED, pause=PAUSE):
    return sentences(text, speed, pause)[0]


if __name__ == "__main__":
    import soundfile as sf
    sf.write(sys.argv[2], narrate(open(sys.argv[1], encoding="utf8").read()), SR)
