"""Narration recorded line by line, free and offline: one voice for everything, or a different one per character.

    python audio_tools/cast_voices.py <clip_dir> [--redo 3,15]      --redo records those lines again (0 = first)

Reads <clip_dir>/voices.json:
    {"voices": {"dog": {"voice": "bm_lewis", "speed": 0.7, "pitch": 0.7, "size": 0.86, "wobble": 0, "flat": 0.6}},
     "lines":  [{"who": "dog", "text": "Why have I got five legs?", "gap": 0.5}, ...]}
  voice   "adam" (the meme channel's narrator, see adam.py), "lively" (the lively man with clean word edges), a Kokoro voice name, or "supertonic:0" to "supertonic:9" (more natural)
  pitch   how high the voice is (1 = as it comes, 2 = an octave up)
  size    how small the speaker sounds (above 1 = smaller mouth, chipmunk; below 1 = big and heavy)
  flat    squashes the ups and downs of the speech (0 = robot, 1 = as it comes, 1.5 = extra excited)
  wobble  pitch shake, in semitones
  gap     quiet time after the line (room for the action on screen)
  A line may override any of these, "say" (what is spoken, when it differs from the caption in "text"), "db"
  (louder / quieter), "scream": seconds (a wobbling shriek instead of speech), "hold": seconds (stretch a one-word "Ah!") "far": true (far away, echoing)
          and "radio": true (out of a small old radio).

Writes audio/vo.wav (48 kHz), script.txt and timings.json. Every line is timed on its own, before its voice is
changed, so the captions stay exact however silly the voice is. Recordings are kept in audio/takes, so changing a
gap or a loudness does not change how anything is said.
Needs: pip install kokoro-onnx sherpa-onnx pyworld scipy "setuptools<81"
"""
import json
import os
import re
import subprocess
import sys
import tarfile
import urllib.request

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import make_voice as MV  # noqa: E402
import narrate as N  # noqa: E402

SR = 44100
SUPERTONIC = "sherpa-onnx-supertonic-3-tts-int8-2026-05-11"
SUPERTONIC_URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/%s.tar.bz2" % SUPERTONIC
SUPERTONIC_HOME = os.environ.get("SUPERTONIC_HOME") or os.path.join(os.path.expanduser("~"), ".cache", "supertonic")


def resample(s, a, b):
    from math import gcd
    from scipy.signal import resample_poly
    return s if a == b else resample_poly(s, b // gcd(a, b), a // gcd(a, b)).astype(np.float32)


class Voices:
    """Speaks a sentence with either voice maker; each is loaded the first time it is needed."""
    kokoro = supertonic = None

    def say(self, text, c):
        if c["voice"] == "adam":
            import adam
            return resample(adam.sentence(text, adam.SPEED * c.get("speed", 1.0))[0], adam.SR, SR)
        if c["voice"].startswith("supertonic:"):
            import sherpa_onnx as so
            if self.supertonic is None:
                d = os.path.join(SUPERTONIC_HOME, SUPERTONIC)
                if not os.path.isdir(d):
                    os.makedirs(SUPERTONIC_HOME, exist_ok=True)
                    print("downloading the voice (once)...")
                    f, _ = urllib.request.urlretrieve(SUPERTONIC_URL)
                    with tarfile.open(f) as t:
                        t.extractall(SUPERTONIC_HOME, filter="data")
                m = {k: os.path.join(d, k + ".int8.onnx")
                     for k in ("duration_predictor", "text_encoder", "vector_estimator", "vocoder")}
                m.update(tts_json=os.path.join(d, "tts.json"), voice_style=os.path.join(d, "voice.bin"),
                         unicode_indexer=os.path.join(d, "unicode_indexer.bin"))
                self.supertonic = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(
                    supertonic=so.OfflineTtsSupertonicModelConfig(**m), num_threads=4)))
            g = so.GenerationConfig()
            g.sid, g.num_steps, g.speed = int(c["voice"].split(":")[1]), 12, c.get("speed", 1.0)
            g.extra["lang"] = "en"
            a = self.supertonic.generate(text, g)
            return resample(np.asarray(a.samples, np.float32), a.sample_rate, SR)
        if self.kokoro is None:
            from kokoro_onnx import Kokoro
            MV.kokoro_download()
            self.kokoro = Kokoro(os.path.join(MV.KOKORO_DIR, "kokoro-v1.0.onnx"),
                                 os.path.join(MV.KOKORO_DIR, "voices-v1.0.bin"))
        x, sr = self.kokoro.create(text, voice=c["voice"], speed=c.get("speed", 1.0), lang=c.get("lang", "en-us"))
        return resample(np.asarray(x, np.float32), sr, SR)

    def take(self, path, c, text):
        """One recorded line. Kept on disk with what was asked for, and reused until that changes."""
        pause = c.get("pause", 0.14 if c["voice"] == "adam" else 0.42)
        want = json.dumps([text, c["voice"], c.get("speed", 1.0), pause])
        note = path[:-4] + ".json"
        if os.path.exists(path) and os.path.exists(note) and open(note, encoding="utf8").read() == want:
            return sf.read(path, dtype="float32")[0]
        if c["voice"] == "lively":                    # the lively man with clean word edges (lively_man.py)
            import lively_man
            s = resample(lively_man.sentences(text, c.get("speed", lively_man.SPEED), c.get("pause", 0.42))[0], lively_man.SR, SR)
            sf.write(path, s, SR, subtype="FLOAT")
            open(note, "w", encoding="utf8").write(want)
            return s
        parts = []
        for p in re.findall(r"[^.!?]+[.!?]+|[^.!?]+$", text):
            if re.search(r"\w", p):
                parts += [trim(self.say(p.strip(), c)), np.zeros(int(pause * SR), np.float32)]
        s = np.concatenate(parts[:-1])
        sf.write(path, s, SR, subtype="FLOAT")
        open(note, "w", encoding="utf8").write(want)
        return s


def trim(s, thr=0.012, tail=0.04):
    on = np.where(np.abs(s) > thr * np.abs(s).max())[0]
    return s[on[0]:min(len(s), on[-1] + int(tail * SR))]


def change(s, pitch=1.0, size=1.0, flat=1.0, wobble=0.0, rate=6.0):
    """Re-voice speech: new pitch, mouth size and melody, same timing."""
    import pyworld as pw
    x = s.astype(np.float64)
    f0, t = pw.harvest(x, SR, f0_floor=60, f0_ceil=600)
    sp, ap = pw.cheaptrick(x, f0, t, SR), pw.d4c(x, f0, t, SR)
    v = f0 > 0
    if v.any():
        mid = np.exp(np.log(f0[v]).mean())
        f0[v] = mid * pitch * (f0[v] / mid) ** flat
        f0[v] *= 2 ** (wobble / 12 * np.sin(2 * np.pi * rate * t[v]))
    if size != 1.0:
        k = np.arange(sp.shape[1])
        src = np.minimum(k / size, k[-1])
        sp = np.exp(np.stack([np.interp(src, k, r) for r in np.log(sp)]))
        ap = np.stack([np.interp(src, k, r) for r in ap])
    return pw.synthesize(f0, np.ascontiguousarray(sp), np.ascontiguousarray(ap), SR).astype(np.float32)


def scream(secs, top=1050.0, seed=1):
    """A cartoon cat shriek: a buzzy voice sliding up, shaking harder and harder, through an open "aah" mouth."""
    from scipy.signal import lfilter
    rng = np.random.default_rng(seed)
    n = int(secs * SR)
    t = np.arange(n) / SR
    u = t / secs
    f = top * (0.55 + 0.45 * np.minimum(1, u / 0.18)) * (1 - 0.25 * np.clip((u - 0.8) / 0.2, 0, 1))
    f *= 2 ** ((0.5 + 2.2 * u) / 12 * np.sin(2 * np.pi * np.cumsum(7 + 4 * u) / SR))
    ph = np.cumsum(f) / SR
    src = sum(np.sin(2 * np.pi * h * ph) / h ** 0.8 * (h * f < 10500) for h in range(1, 14))
    src = src * (1 + 0.35 * np.sin(np.pi * ph)) + rng.normal(0, 0.35, n)       # rasp + breath
    out = 0.25 * src
    for fc, bw, g in ((1150, 260, 1.0), (1900, 320, 0.8), (3300, 450, 0.6)):   # mouth shape of "aah"
        r = np.exp(-np.pi * bw / SR)
        a = [1, -2 * r * np.cos(2 * np.pi * fc / SR), r * r]
        y = lfilter([1 - r], a, src)
        out = out + g * y / (np.abs(y).max() + 1e-9) * 2
    env = np.minimum(1, t / 0.03) * np.minimum(1, (secs - t) / 0.07)
    return (np.tanh(1.3 * out / np.abs(out).max() * 2) * env).astype(np.float32)


def hold_vowel(s, secs):
    """Stretch a short "Ah!" into a long "Aaaaah!" in the same voice: the steady middle is held, the ends are kept."""
    import pyworld as pw
    x = s.astype(np.float64)
    f0, t = pw.harvest(x, SR, f0_floor=60, f0_ceil=600)
    sp, ap = pw.cheaptrick(x, f0, t, SR), pw.d4c(x, f0, t, SR)
    v = np.where(f0 > 0)[0]
    a, b = v[0] + int(0.25 * len(v)), v[0] + int(0.6 * len(v))          # frames of 5 ms
    extra = max(0, int(secs / 0.005) - len(f0))
    mid = np.linspace(a, b, (b - a) + extra)
    wob = 1 + 0.02 * np.sin(2 * np.pi * 5.5 * np.arange(len(mid)) * 0.005)
    ix = np.concatenate([np.arange(a), np.round(mid).astype(int), np.arange(b, len(f0))])
    g = f0[ix].copy()
    g[a:a + len(mid)] = np.interp(mid, np.arange(len(f0)), f0) * wob
    return trim(pw.synthesize(g, np.ascontiguousarray(sp[ix]), np.ascontiguousarray(ap[ix]), SR).astype(np.float32))


def far(s):
    """Heard from a long way off: thin, quiet, with echoes."""
    from scipy.signal import butter, lfilter
    b, a = butter(2, [350 / (SR / 2), 2600 / (SR / 2)], "band")
    s = lfilter(b, a, np.concatenate([s, np.zeros(int(1.1 * SR), np.float32)]))
    out = s.copy()
    for k in range(1, 5):
        d = int(0.19 * k * SR)
        out[d:] += s[:-d] * 0.5 ** k
    return out.astype(np.float32)


def radio(s):
    """Out of a small old radio: no bass, no top, a little rough, on a bed of soft crackle."""
    from scipy.signal import butter, sosfilt
    rng = np.random.default_rng(len(s))
    y = np.tanh(sosfilt(butter(3, [330, 3400], "band", fs=SR, output="sos"), s) * 4) * 0.3
    hiss = sosfilt(butter(2, [900, 5000], "band", fs=SR, output="sos"), rng.normal(size=len(s))) * 0.006
    return (y + hiss).astype(np.float32)


def level(s, db):
    """Same loudness for every voice (speech parts only), then db louder or quieter."""
    w = int(0.05 * SR)
    p = np.array([np.mean(s[i:i + w] ** 2) for i in range(0, max(1, len(s) - w), w)])
    rms = np.sqrt(p[p > p.max() * 0.03].mean())
    s = s * 10 ** ((-19 + db) / 20) / rms
    return np.tanh(s / 0.95) * 0.95


def main(clip, redo=()):
    spec = json.load(open(os.path.join(clip, "voices.json"), encoding="utf8"))
    tts, takes = Voices(), os.path.join(clip, "audio", "takes")
    os.makedirs(takes, exist_ok=True)
    for i in redo:
        if os.path.exists(os.path.join(takes, "%02d.wav" % i)):
            os.remove(os.path.join(takes, "%02d.wav" % i))
    align = N.aligner()
    lead = spec.get("lead", 0.12)
    track, words, times, now, rows = [np.zeros(int(lead * SR), np.float32)], [], [], lead, []
    for i, ln in enumerate(spec["lines"]):
        c = {**spec["voices"][ln["who"]], **ln}
        toks = ln["text"].split()
        if c.get("scream"):
            s = scream(c["scream"], top=c.get("top", 1050.0), seed=i)
            T = [[len(s) / SR * k / len(toks), len(s) / SR * (k + 1) / len(toks)] for k in range(len(toks))]
        else:
            s = tts.take(os.path.join(takes, "%02d.wav" % i), c, c.get("say", ln["text"]))
            if c.get("hold"):
                s = hold_vowel(s, c["hold"])
            dur = len(s) / SR
            a16 = resample(s, SR, N.SR)
            T = [[0.0, dur]] if c.get("hold") else N.fill(align(a16, toks), toks, dur)
            if any(k in c for k in ("pitch", "size", "flat", "wobble")):
                s = change(s, c.get("pitch", 1), c.get("size", 1), c.get("flat", 1), c.get("wobble", 0), c.get("rate", 6))
        if c.get("radio"):
            s = radio(s / np.abs(s).max())
        s = level(s, c.get("db", 0))
        if c.get("far"):
            s = far(s) * 0.5
        words += toks
        times += [[round(now + a, 3), round(now + b, 3)] for a, b in T]
        rows.append((now, now + len(s) / SR, ln["who"], ln["text"]))
        track += [s, np.zeros(int(c.get("gap", 0.3) * SR), np.float32)]
        now = sum(map(len, track)) / SR
    raw = os.path.join(clip, "audio", "_cast.wav")
    sf.write(raw, np.concatenate(track), SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000",
                    "-ac", "1", os.path.join(clip, "audio", "vo.wav")], check=True)
    os.remove(raw)
    open(os.path.join(clip, "script.txt"), "w", encoding="utf8").write(" ".join(words))
    json.dump(dict(words=words, times=times, duration=round(now, 3)), open(os.path.join(clip, "timings.json"), "w"), indent=0)
    for a, b, w, t in rows:
        print("%6.2f-%6.2f  %-9s %s" % (a, b, w, t))
    print("total %.1f s, %d words" % (now, len(words)))


if __name__ == "__main__":
    main(sys.argv[1], [int(x) for x in sys.argv[3].split(",")] if sys.argv[2:3] == ["--redo"] else ())
