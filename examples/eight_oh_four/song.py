"""Mum's song for "8:04": an original slow 1960s-style ballad, no words. Tune and chords written for this video; every
sound is made here, so there is nothing to license.
    .venv/bin/python examples/eight_oh_four/song.py song.wav            old radio for 2 bars, then the full band
    ... song.wav --radio | --full                                       one sound all the way through"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
BAR = 12 * 60 / (64 * 3)          # 12/8, 64 slow beats a minute
STEP = BAR / 12
rng = np.random.default_rng(804)
# chord: (bass note, arpeggio notes) as MIDI numbers, in F
C = dict(F=(41, [53, 57, 60, 65]), Am=(45, [52, 57, 60, 64]), Dm=(38, [53, 57, 62, 65]), Bb=(46, [53, 58, 62, 65]),
         Bbm=(46, [53, 58, 61, 65]), Gm=(43, [55, 58, 62, 67]), C7=(36, [52, 58, 60, 64]), FA=(45, [53, 57, 60, 65]))
BARS = ["F", "Dm", "Bb", "Bbm", "FA", "Dm", "Gm", "C7", "Bb", "Bbm", "F"]
# melody: (bar, step in twelfths, length in steps, note)
TUNE = [(0, 0, 5, 69), (0, 6, 3, 67), (0, 9, 3, 65), (1, 0, 8, 74), (1, 9, 3, 72), (2, 0, 5, 70), (2, 6, 2, 69),
        (2, 8, 4, 65), (3, 0, 11, 73), (4, 0, 3, 72), (4, 3, 3, 69), (4, 6, 6, 77), (5, 0, 5, 76), (5, 6, 6, 74),
        (6, 0, 3, 70), (6, 3, 3, 74), (6, 6, 5, 72), (7, 0, 5, 70), (7, 6, 6, 67), (8, 0, 6, 74), (8, 6, 6, 77),
        (9, 0, 6, 73), (9, 6, 6, 70), (10, 0, 14, 69)]
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def pluck(m, dur):
    t = np.arange(int(dur * SR)) / SR
    return sum(np.sin(2 * np.pi * hz(m) * k * t) * np.exp(-t * (1.8 + k * 1.1)) / k ** 1.4 for k in range(1, 8)) \
        * np.minimum(1, t / 0.004) * (1 + 0.25 * np.sin(2 * np.pi * 5.2 * t))      # the wobble of an old guitar amp


def bass(m, dur):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * hz(m) * t) + 0.35 * np.sin(4 * np.pi * hz(m) * t)) * np.exp(-t * 1.3) \
        * np.clip(t / 0.01, 0, 1) * np.clip((dur - t) / 0.08, 0, 1)


def strings(m, dur, bright=5):
    t = np.arange(int((dur + 0.5) * SR)) / SR
    out = np.zeros_like(t)
    for d in (-0.07, 0.0, 0.06):                                                  # three players, slightly apart
        ph = 2 * np.pi * hz(m + d) * t + 0.10 * np.clip(t / 0.6, 0, 1) * np.sin(2 * np.pi * 5.3 * t + d * 40) * 3
        out += sum(np.sin(k * ph) / k ** 1.5 for k in range(1, bright + 1))
    return out / 3 * np.clip(t / 0.18, 0, 1) * np.clip((dur + 0.5 - t) / 0.5, 0, 1)


def band():
    n = int((len(BARS) * BAR + 5) * SR)
    tr = {k: np.zeros(n) for k in ("dry", "wet")}

    def put(sig, t, g, wet):
        i = int(t * SR); sig = sig[:n - i]
        tr["dry"][i:i + len(sig)] += sig * g
        tr["wet"][i:i + len(sig)] += sig * g * wet
    for b, name in enumerate(BARS):
        t0, (lo, ch), last = b * BAR, C[name], b == len(BARS) - 1
        for s, j in enumerate([0, 1, 2, 3, 2, 1] * 2):
            if last and s > 6: break
            put(pluck(ch[j], 2.2), t0 + s * STEP + rng.uniform(0, 0.008), 0.16 if s % 3 else 0.2, 0.4)
        put(bass(lo, BAR * 0.5), t0, 0.42, 0.05)
        if not last: put(bass(lo + 7 if lo < 42 else lo - 5, BAR * 0.45), t0 + 6 * STEP, 0.32, 0.05)
        for m in ch[1:]: put(strings(m + 12 if b >= 4 else m, BAR), t0, 0.035 if b < 4 else 0.045, 0.8)
        if 2 <= b < len(BARS) - 1:                                                # brushes
            for s in range(0, 12, 3):
                k = int(0.16 * SR); w = sosfilt(butter(2, [2500, 9000], "band", fs=SR, output="sos"), rng.normal(size=k))
                put(w * np.exp(-np.arange(k) / SR * (16 if s % 6 else 30)), t0 + s * STEP, 0.07 if s % 6 else 0.03, 0.5)
    for b, s, d, m in TUNE:
        put(strings(m, d * STEP * 0.96, 7), b * BAR + s * STEP, 0.16, 0.9)
        put(pluck(m + 12, 2.0), b * BAR + s * STEP, 0.05, 0.9)
    k = int(2.4 * SR); ir = rng.normal(size=k) * np.exp(-np.arange(k) / SR * 2.6)
    ir = sosfilt(butter(2, [250, 4500], "band", fs=SR, output="sos"), ir); ir /= np.sqrt((ir ** 2).sum())
    out = tr["dry"] + 0.45 * fftconvolve(tr["wet"], ir)[:n]
    out *= np.clip((n - np.arange(n)) / (2.5 * SR), 0, 1)
    return out / np.abs(out).max() * 0.8


def radio(x):
    y = sosfilt(butter(3, [380, 3000], "band", fs=SR, output="sos"), x)
    y = np.tanh(y * 3) * 0.4
    hiss = sosfilt(butter(2, [900, 5000], "band", fs=SR, output="sos"), rng.normal(size=len(x))) * 0.012
    pops = np.zeros(len(x)); i = rng.integers(0, len(x), int(len(x) / SR * 7)); pops[i] = rng.uniform(-0.35, 0.35, len(i))
    return y + hiss + sosfilt(butter(2, [700, 5000], "band", fs=SR, output="sos"), pops)


if __name__ == "__main__":
    x = band()
    if "--radio" in sys.argv: x = radio(x)
    elif "--full" not in sys.argv:
        m = np.clip((np.arange(len(x)) / SR - 2 * BAR + 0.6) / 1.2, 0, 1)
        x = radio(x) * np.cos(m * np.pi / 2) + x * np.sin(m * np.pi / 2)
    wavfile.write(sys.argv[1], SR, (np.clip(x, -1, 1) * 32000).astype(np.int16))
