"""Listens back to narration with a speech recogniser, and prints the lines where it hears different words.

    python audio_tools/hear.py voice_dir               a folder of recordings: line_id.wav or line_id-*.npz
    python audio_tools/hear.py voice.wav "the words"   one recording

Used by the other tools as hear.check([(name, samples, rate, words)]). A line on the list is not always wrong: names
and numbers are often only spelled another way ("PS5", "Leo"). Reword the line, or add its sounds to FIX in
lively_man.py. Needs: pip install sherpa-onnx. The recogniser (Whisper small.en, free) is downloaded once.
"""
import os
import re
import sys
import tarfile
import urllib.request

import numpy as np

NAME = "sherpa-onnx-whisper-small.en"
URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/%s.tar.bz2" % NAME
HOME = os.path.join(os.path.expanduser("~"), ".cache", "whisper")
_ears = None


def ears():
    global _ears
    if _ears is None:
        import sherpa_onnx
        d = os.path.join(HOME, NAME)
        if not os.path.isdir(d):
            os.makedirs(HOME, exist_ok=True)
            print("downloading the speech recogniser (once)...", flush=True)
            f, _ = urllib.request.urlretrieve(URL)
            with tarfile.open(f) as t:
                t.extractall(HOME, filter="data")
            os.remove(f)
        _ears = sherpa_onnx.OfflineRecognizer.from_whisper(
            encoder=os.path.join(d, "small.en-encoder.int8.onnx"), decoder=os.path.join(d, "small.en-decoder.int8.onnx"),
            tokens=os.path.join(d, "small.en-tokens.txt"), num_threads=os.cpu_count() or 2)
    return _ears


def hear(samples, rate):
    e = ears()
    s = e.create_stream()
    samples = np.asarray(samples, np.float32)
    samples = np.interp(np.arange(0, len(samples), rate / 16000), np.arange(len(samples)), samples)
    s.accept_waveform(16000, np.pad(samples, 8000).astype(np.float32))      # very short lines are misheard without room around them
    e.decode_stream(s)
    return s.result.text.strip()


NUMBERS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()


def plain(s):
    return "".join(str(NUMBERS.index(w)) if w in NUMBERS else w for w in re.findall(r"[a-z0-9]+", s.lower().replace("'", "")))


def check(lines):
    """Prints every line that was heard differently. Returns how many."""
    bad = 0
    for name, samples, rate, words in lines:
        got = hear(samples, rate)
        if plain(got) != plain(words):
            bad += 1
            print("  %-10s wrote: %s\n  %-10s heard: %s" % (name, words, "", got), flush=True)
    print("listened to %d lines, %d to look at" % (len(lines), bad))
    return bad


if __name__ == "__main__":
    import soundfile as sf
    if len(sys.argv) == 3:
        s, sr = sf.read(sys.argv[1], dtype="float32", always_2d=True)
        check([(os.path.basename(sys.argv[1]), s.mean(1), sr, sys.argv[2])])
    else:
        for f in sorted(os.listdir(sys.argv[1])):
            p = os.path.join(sys.argv[1], f)
            if f.endswith(".wav"):
                s, sr = sf.read(p, dtype="float32", always_2d=True)
                print("%-14s %s" % (f[:-4], hear(s.mean(1), sr)), flush=True)
            elif f.endswith(".npz"):
                print("%-14s %s" % (f.rsplit("-", 2)[0], hear(np.load(p)["s"], 24000)), flush=True)
