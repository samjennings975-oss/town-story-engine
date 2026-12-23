"""Creepy extra voices for horror Shorts, all made here from Kokoro (Apache 2.0) and pyworld (MIT).

baby(word)       a small child's voice, a bit too calm          giggle(...)      a baby's giggle, built note by note
mum(words)       a cheerful woman with something lower underneath
child(words)     a boy or a girl talking normally                 wrong(words)     the same boy, but it isn't him
apart(...)       cuts one recording of several short sentences into one piece each
Each gives samples at 24 kHz. Used by tools/babysitting_rules.py and tools/hide_and_seek.py, which also puts them behind doors and through a monitor.
"""
import numpy as np

import lively_man

SR = 24000
HOP = 0.005                                                       # pyworld's step


def _say(words, voice, speed, sounds=None):
    tts, spell = lively_man._load()
    s, _ = tts.create(sounds or spell(words)[0], voice=voice, speed=speed, is_phonemes=True, trim=False)
    return lively_man.soft_trim(np.asarray(s, np.float32))[0]


def _split(s):
    import pyworld as pw
    x = s.astype(np.float64)
    f0, t = pw.harvest(x, SR, f0_floor=80, f0_ceil=600)
    return f0, pw.cheaptrick(x, f0, t, SR), pw.d4c(x, f0, t, SR)


def _throat(sp, k):
    """k above 1: a smaller mouth and throat (a child). Below 1: a bigger one."""
    n = sp.shape[1]
    at = np.minimum(np.arange(n) / k, n - 1)
    lo = at.astype(int)
    hi, w = np.minimum(lo + 1, n - 1), at - lo
    return np.ascontiguousarray(np.exp(np.log(sp[:, lo] + 1e-16) * (1 - w) + np.log(sp[:, hi] + 1e-16) * w))


def _join(f0, sp, ap):
    import pyworld as pw
    s = pw.synthesize(np.ascontiguousarray(f0), sp, np.ascontiguousarray(np.clip(ap, 0, 1)), SR, HOP * 1000)
    return (s / np.abs(s).max() * 0.7).astype(np.float32)


def baby(word, throat=1.24, slow=1.4, voice="af_heart"):
    """One word. On its own the voice mumbles a single word, so it is cut out of a longer sentence and stretched."""
    s = _say(word + "! We're home early!", voice, 0.8)
    r = np.sqrt(np.convolve(s ** 2, np.ones(480) / 480, "same"))[::240]
    r = r / r.max()
    end = next(i for i in range(15, len(r)) if (r[i:i + 8] < 0.03).all())
    s = s[:(end + 1) * 240]
    f0, sp, ap = _split(s)
    k = np.minimum((np.arange(int(len(f0) * slow)) / slow).astype(int), len(f0) - 1)
    f0, sp, ap = f0[k], sp[k], ap[k]
    said = np.median(f0[f0 > 0])
    f0 = np.where(f0 > 0, 335 * (np.maximum(f0, 60) / said) ** 0.55, 0.0)     # high, and flatter than a real child
    return _join(f0, _throat(sp, throat), ap * 0.85 + 0.15)


def mum(words, slow=1.0):
    s = _say(words, "af_bella", 0.92)
    f0, sp, ap = _split(s)
    if slow != 1:
        k = np.minimum((np.arange(int(len(f0) * slow)) / slow).astype(int), len(f0) - 1)
        f0, sp, ap = f0[k], sp[k], ap[k]
        s = _join(f0, sp, ap)
    low = _join(f0 * 0.5, _throat(sp, 0.84), ap * 0.7 + 0.3)           # the thing that is doing her voice
    n = min(len(s), len(low))
    return (s[:n] / np.abs(s).max() * 0.7).astype(np.float32), low[:n]


def giggle(runs=((6, 520, 1.0),), rate=5.6, throat=1.36, seed=2, gasp=True):
    """runs: (how many hee's, pitch in Hz, loudness). Returns (samples, the time each hee starts)."""
    rng = np.random.default_rng(seed)
    f0, sp, ap = _split(_say("", "af_sky", 0.7, "hˈɛ hˈɪ hˈɛ."))
    loud = sp.sum(1)
    v = np.flatnonzero((f0 > 0) & (loud > 0.12 * loud.max()))          # real vowel sounds, to borrow the mouth from
    sp = _throat(sp, throat)
    F, S, A, G, at = [], [], [], [], []

    def put(m, f, a, g, k0, step):
        for i in range(m):
            k = v[int(k0 + i * step) % len(v)]
            q = sp[k] / sp[k].sum()
            F.append(f(i / m))
            S.append(q * max(g(i / m), 1e-4) ** 2)
            A.append(np.clip(ap[k] * 0.7 + a, 0, 1))
    for r, (n, hz, g) in enumerate(runs):
        for i in range(n):
            at.append(len(F) * HOP)
            fall = 1 - 0.035 * i + rng.uniform(-0.04, 0.04) + (0.13 if i == 1 else 0)
            size = g * (1 - 0.07 * i) * rng.uniform(0.85, 1.1)
            k0, beat = rng.integers(len(v)), int(1 / rate / HOP * rng.uniform(0.9, 1.12))
            h, on = int(0.045 / HOP), int(0.085 / HOP)
            put(h, lambda u: 0.0, 1.0, lambda u, z=size: 0.22 * z * np.sin(np.pi * (0.1 + 0.8 * u)), k0, 0.2)     # h
            put(on, lambda u, z=hz * fall: z * (0.93 + 0.16 * np.sin(np.pi * min(1, u * 1.25))), 0.12, lambda u, z=size: z * np.sin(np.pi * u ** 0.6) ** 0.7, k0, 0.5)     # ee
            put(max(2, beat - h - on), lambda u: 0.0, 1.0, lambda u, z=size: 0.10 * z * (1 - u), k0, 0.1)
        if gasp and r + 1 < len(runs):                                # a quick breath in, with a squeak in it
            at_ = int(0.2 / HOP)
            put(at_, lambda u, z=hz: z * (1.15 + 0.35 * u) if 0.3 < u < 0.8 else 0.0, 0.55, lambda u, z=g: 0.28 * z * np.sin(np.pi * u), 3, 0.3)
            put(int(0.07 / HOP), lambda u: 0.0, 1.0, lambda u: 0.0, 3, 0)
    return _join(np.array(F), np.array(S), np.array(A)), at


# name: (Kokoro voice, speed, smaller throat, pitch in Hz)
KIDS = {"noah": ("af_heart", 0.86, 1.17, 285), "mia": ("af_sky", 0.95, 1.08, 255)}


def child(words, who="noah"):
    voice, speed, throat, hz = KIDS[who]
    f0, sp, ap = _split(_say(words, voice, speed))
    return _join(f0 * hz / np.median(f0[f0 > 0]), _throat(sp, throat), ap)


def wrong(words, slow=1.18):
    """Noah's voice, but every word on nearly the same note, too slow, with a much bigger throat far down underneath.
    Returns (his voice, what is underneath)."""
    voice, speed, throat, hz = KIDS["noah"]
    f0, sp, ap = _split(_say(words, voice, speed))
    k = np.minimum((np.arange(int(len(f0) * slow)) / slow).astype(int), len(f0) - 1)
    f0, sp, ap = f0[k], sp[k], ap[k]
    said = np.median(f0[f0 > 0])
    flat = np.where(f0 > 0, hz * 0.95 * (np.maximum(f0, 60) / said) ** 0.3, 0.0)
    return _join(flat, _throat(sp, throat), ap * 0.85 + 0.15), _join(flat * 0.5, _throat(sp, 0.82), ap * 0.6 + 0.4)


def apart(s, n, more=()):
    """Cuts at the n - 1 longest silences. more: other recordings to cut at the same places."""
    r = np.sqrt(np.convolve(s ** 2, np.ones(480) / 480, "same"))[::240]
    quiet, gaps, i = r < 0.025 * r.max(), [], 0
    while i < len(r):
        j = i
        while j < len(r) and quiet[j]:
            j += 1
        if j > i and i > 0 and j < len(r):
            gaps.append((j - i, (i + j) // 2 * 240))
        i = max(j, i + 1)
    cuts = [0] + sorted(at for _, at in sorted(gaps)[-(n - 1):]) + [len(s)] if n > 1 else [0, len(s)]
    if len(cuts) != n + 1:
        raise ValueError("found %d pieces, not %d" % (len(cuts) - 1, n))
    out = []
    for a, b in zip(cuts, cuts[1:]):
        loud = np.flatnonzero(np.abs(s[a:b]) > 0.006 * np.abs(s).max())
        u, v = max(a, a + loud[0] - 480), min(b, a + loud[-1] + 960)
        fade = np.minimum(1, np.minimum(np.arange(v - u) / 120, np.arange(v - u)[::-1] / 720)).astype(np.float32)
        out.append([x[u:min(v, len(x))] * fade[:max(0, min(v, len(x)) - u)] for x in (s, *more)])
    return out
