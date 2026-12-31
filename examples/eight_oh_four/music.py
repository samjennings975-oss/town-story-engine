"""The music of "8:04", cut to the story: Mum's song (song.py) on the old radio, then with the full band; near silence where
the story needs it. Reads the clip's timings.json, writes audio/music.wav.
    python examples/eight_oh_four/music.py bounce/clips/eight_oh_four"""
import json
import os
import sys

import numpy as np
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song as M  # noqa: E402

SR, clip = M.SR, sys.argv[1]
tm = json.load(open(os.path.join(clip, "timings.json")))
W = [w.strip('".,!?').lower() for w in tm["words"]]
n = int((tm["duration"] + 0.1) * SR)
out = np.zeros(n)
last = [0]


def at(word):
    """Start of the next time this word is said (words are asked for in story order)."""
    i = W.index(word, last[0])
    last[0] = i + 1
    return tm["times"][i][0]


def add(x, t0, t1, g=1.0, fi=0.05, fo=0.3):
    a, k = int(t0 * SR), int((t1 - t0) * SR)
    x = x[:k][:max(0, n - a)].copy()
    t = np.arange(len(x)) / SR
    out[a:a + len(x)] += x * g * np.clip(t / fi, 0, 1) * np.clip((t[-1] - t) / fo, 0, 1)


def pad(notes, dur):
    return sum(M.strings(m, dur, 3) for m in notes) / len(notes)


def slow(chords, step, dur):
    """Lonely single notes, far apart."""
    x = np.zeros(int((dur + 3) * SR))
    t, i = 0.0, 0
    while t < dur:
        ch = M.C[chords[int(t // (step * 8)) % len(chords)]][1]
        s = M.pluck(ch[[0, 2, 3, 1][i % 4]] + (12 if i % 4 == 2 else 0), 2.6)
        a = int(t * SR); x[a:a + len(s)] += s[:len(x) - a] * 0.3
        t, i = t + step, i + 1
    return x


band = M.band()
radio = M.radio(band)
bar = lambda b: int(b * M.BAR * SR)

gone, me = at("disappeared"), at("me")
mum, day = at("mum"), at("day")
chair, morning = at("chair"), at("morning")
on, fav, play = at("switched"), at("mum's"), at("radios")
so, tower = at("so"), at("tower")
the = at("the"); stopped = at("stopped"); song_is = at("this")
real = at("that's"); world = at("the"); vanish = at("disappeared")
grab = at("i"); quiet = at("quiet"); leo = at("leo")

T = np.arange(int(4 * SR)) / SR
boom = np.sin(2 * np.pi * (38 * T + 30 * (1 - np.exp(-T * 5)) / 5)) * np.exp(-T * 1.1)
for t, g in ((0.0, 0.9), (gone, 0.7), (world, 0.5), (vanish - 0.15, 0.8)):
    add(boom, t, t + 3.2, g)
add(pad([38, 45, 50, 53], gone + 1), 0, gone + 0.6, 0.8, 0.1, 0.6)                    # the red sky: a dark held chord
add(slow(["Dm", "Bb", "Bbm"], 0.62, day - me), me + 0.5, day, 0.9, 0.3, 0.5)          # alone
add(pad([38, 50, 57], day - me), me + 0.5, day, 0.28, 0.8, 0.6)
add(slow(["F", "Dm", "Bb"], 0.31, chair - day), day, chair + 0.7, 0.8, 0.05, 0.9)     # the days, a little brighter
add(pad([34, 46, 53], on - morning), morning, on, 0.22, 0.5, 0.05)
k = lambda t: int((t - on) * SR)                                                      # the song, one take from here to the tower
add(radio, on, fav, 1.1, 0.03, 0.12)
add(band[k(fav):], fav, play, 1.0, 0.12, 0.25)                                        # remembering Mum: the band is in the room
add(radio[k(play):], play, so, 1.0, 0.15, 0.4)
add(band[k(so):], so, tower + 0.9, 1.15, 0.4, 0.8)                                    # the journey
add(radio, the, stopped, 1.3, 0.03, 0.01)
add(pad([46, 53, 62], 8.5), song_is, real, 0.34, 1.5, 0.6)                            # Mum speaks: hardly anything
add(pad([36, 48, 55, 60], 2), real, world, 0.6, 1.0, 0.03)
add(band[bar(4):], world, grab - 0.35, 1.5, 0.03, 0.5)                                # the truth: everything at once
add(pad([38, 50], 4), grab, quiet, 0.3, 0.6, 0.03)
end = tm["duration"]
add(pad([41, 53, 57, 60, 65], 3), leo + 0.35, end + 0.1, 0.9, 0.25, 0.35)             # "Leo?": home
add(M.pluck(77, 2.5), leo + 0.35, end + 0.1, 0.35, 0.01, 0.3)
out = np.tanh(out * 1.1)
os.makedirs(os.path.join(clip, "audio"), exist_ok=True)
wavfile.write(os.path.join(clip, "audio", "music.wav"), SR, (out / np.abs(out).max() * 30000).astype(np.int16))
print("music %.1f s" % (n / SR))
