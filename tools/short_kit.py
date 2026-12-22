"""Everything a new 2D Short needs apart from its words and pictures. A new video is one small file in tools/:

    cp tools/starters/maths.py tools/my_video.py          (or serious.py, horror.py, ps2.py) then change the words and pictures

    python tools/my_video.py --voice                      record the narrator, listen back, print when each line is said
    python tools/my_video.py --sheet sheet.jpg            one small picture per scene and per line, to check them all at once
    python tools/my_video.py --stills hook+1,end dir      a few full size frames (line id + seconds)
    python tools/my_video.py out.mp4                      the whole video, 1080x1920
    python tools/my_video.py --thumbnail out.jpg

Run it with .venv/bin/python (bash shorts_setup.sh makes that). Recordings are kept in shorts_work/<name>/voice, and a
line is only recorded again when its words change.

A video is a class: Maths (navy squared paper, 60 fps), Serious (academic, glowing lines, no people, 60 fps), Horror (dark, grain, slower voice, 60 fps) or PS2 (old game look
with a text box, 30 fps). It sets
    SCRIPT   [(line id, words, pause after it, who speaks)]     who is only for PS2 name tags, and may be left out
    SCENES   [(line id, seconds after that line starts, scene)] a method name, or a function(c, u, t)
             u goes from 0 to 1 over the scene, t is seconds since it began, self.now is seconds since the video began
    MUSIC    "plucky", "wigs", "calm", "dark", "game" or None           QUIET [(from, to)] where the music stops ("line+secs")
    THUMB    (when, "TOP WORDS", "BOTTOM WORDS")                a frame of the video with big words on it
and may add sounds(self, m) for its own noises (see Mix). Useful inside a scene: self.since("line", "word") is how many
seconds ago a word was said (negative: not yet), self.S / self.E are the start and end of every line.
"""
import argparse
import hashlib
import math
import os
import re
import subprocess
import sys
import tempfile
from multiprocessing import Pool

import numpy as np
import skia
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, "audio_tools")]
import pendulum_video as V  # noqa: E402
from pendulum_thumbnail import headline  # noqa: E402

SR, PI = 48000, math.pi


def bare(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


# ------------------------------------------------------------------ sound
class Mix:
    """Voice, noises and music on three tracks; the music steps back while someone talks. All made here or from
    assets/sfx, so nothing needs a licence. Times are in seconds, or "line+0.5". g is loudness, 0.05 quiet .. 0.5 loud."""

    def __init__(self, film, old=False):
        self.film, self.old, self.n = film, old, int(film.dur * SR)
        self.vo, self.fx, self.music = (np.zeros(self.n + 6 * SR, np.float32) for _ in range(3))
        self.rng = np.random.default_rng(4)

    def add(self, t, s, g, to=None):
        to = self.fx if to is None else to
        i = max(0, int(self.film.when(t) * SR))
        s = s[:max(0, len(to) - i)]
        if len(s):
            if self.old:                                          # an old console's rough sound
                s = np.round(np.repeat(s[::3], 3)[:len(s)] * 90) / 90
            to[i:i + len(s)] += (g * s).astype(np.float32)

    # the noises themselves: each gives samples for add()
    def tone(self, hz, secs=0.5, decay=9, shape=(1, 0.35, 0.12), slide=0.0):
        u = np.arange(int(secs * SR)) / SR
        ph = hz * (u + slide * u * u)
        s = sum(k * np.sin(2 * PI * (i + 1) * ph) * np.exp(-decay * (1 + 0.5 * i) * u) for i, k in enumerate(shape))
        return s * np.minimum(1, u / 0.003) * np.minimum(1, (secs - u) / 0.02)

    def noise(self, secs, lo, hi):
        m = int(secs * SR)
        sp, fr = np.fft.rfft(self.rng.normal(0, 1, m)), np.fft.rfftfreq(m, 1 / SR)
        s = np.fft.irfft(sp * np.exp(-((np.log2(np.maximum(fr, 1)) - np.log2(math.sqrt(lo * hi))) / np.log2(hi / lo)) ** 2 * 2), m)
        s *= np.sin(PI * np.linspace(0, 1, m)) ** 2
        return s / np.abs(s).max()

    def file(self, name):
        """A recording from assets/sfx, such as "door_close_1"."""
        import soundfile as sf
        s, sr = sf.read(os.path.join(ROOT, "assets", "sfx", name + ".wav"), dtype="float32", always_2d=True)
        s = s.mean(1)
        s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
        return s / (np.abs(s).max() + 1e-9)

    # ready-made
    def sfx(self, t, name, g=0.3):
        self.add(t, self.file(name), g)

    def pops(self, times, g=0.17):
        """Little notes going up, for things that land on the screen."""
        for k, t in enumerate(times):
            self.add(t, self.tone(261.6 * 2 ** (([0, 2, 4, 7, 9][k % 5] + 12 * (1 + k // 5 % 2)) / 12)), g)

    def whoosh(self, t, g=0.16):
        self.add(t, self.noise(0.5, 300, 2500), g)

    def thud(self, t, g=0.42, hz=70):
        u = np.arange(int(0.6 * SR)) / SR
        self.add(t, np.sin(2 * PI * hz * (u + 0.03 * (1 - np.exp(-u * 30)))) * np.exp(-u * 9), g)

    def heart(self, t, g=0.42):
        self.thud(t, g, 48)
        self.thud(self.film.when(t) + 0.26, g * 0.7, 46)

    def riser(self, a, b, g=0.12):
        a, b = self.film.when(a), self.film.when(b)
        u = np.linspace(0, 1, int((b - a) * SR))
        s = sum(np.sin(2 * PI * f * (1 + 0.5 * u) * u * (b - a)) for f in (233, 247, 370)) / 3 + 0.5 * self.noise(b - a, 400, 3000)
        self.add(a, s * u ** 3 * np.minimum(1, (1 - u) * 60), g)

    def scare(self, t, g=0.45):
        u = np.arange(int(1.8 * SR)) / SR
        s = sum(np.tanh(3 * np.sin(2 * PI * f * u)) for f in (233, 247, 262, 370, 392, 523)) / 6
        self.add(t, (s + 0.6 * self.rng.normal(0, 1, len(u)) * np.exp(-u * 12)) * np.exp(-u * 2.6), g)
        self.thud(t, g)

    def jingle(self, t, mood="good", g=0.09):
        for k, f in enumerate({"good": (659.3, 880, 1318.5), "new": (392, 523.3), "bad": (311.1, 233.1, 155.6)}[mood]):
            self.add(self.film.when(t) + 0.09 * k, self.tone(f, 0.5, 7, (1, 0.8)), g)

    # music
    def bed(self, kind, quiet=()):
        if not kind:
            return
        quiet = [(self.film.when(a), self.film.when(b)) for a, b in quiet]
        dur, t, k = self.film.dur, 0.0, 0

        def play(t, s, g):
            self.add(t, s, g, self.music)
        if kind == "plucky":                                      # soft plucks over a slow pad: the pendulum video
            chords = [(0, 7, 12, 15), (-4, 3, 8, 15), (-2, 5, 10, 14), (-5, 2, 7, 14)]
            while t < dur - 1:
                ch = chords[(k // 16) % 4]
                semi = ch[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + (12 if k % 8 == 3 else 0)
                play(t, self.tone(220 * 2 ** (semi / 12), 1.2, 4.5, (1, 0.25, 0.05)), 0.075)
                if k % 16 == 0:
                    u = np.arange(int(4.2 * SR)) / SR
                    pad = sum(np.sin(2 * PI * 110 * 2 ** (x / 12) * u * d) for x in ch[:3] for d in (0.998, 1.002))
                    play(t, pad * np.minimum(1, u / 0.7) * np.minimum(1, (4.2 - u) / 0.7), 0.012)
                k, t = k + 1, t + 0.25
        elif kind == "wigs":                                      # a harpsichord walk: the Newton and Leibniz video
            chords = [(0, 4, 7, 12), (7, 11, 14, 19), (9, 12, 16, 21), (4, 7, 11, 16), (5, 9, 12, 17), (0, 4, 7, 12), (5, 9, 12, 17), (7, 11, 14, 19)]
            while t < dur - 0.8:
                ch = chords[(k // 8) % 8]
                play(t, self.tone(130.8 * 2 ** (ch[[0, 2, 1, 2, 3, 2, 1, 2][k % 8]] / 12), 0.7, 5.5, (1, 0.7, 0.45, 0.3, 0.18)), 0.034)
                if k % 4 == 0:
                    play(t, self.tone(130.8 * 2 ** ((ch[0] - (12 if ch[0] > 6 else 0)) / 12), 1.0, 3, (1, 0.4, 0.15)), 0.06)
                k, t = k + 1, t + 0.25
        elif kind == "calm":                                      # slow bells over long chords: the serious look
            chords = [(-12, 0, 7, 14), (-16, 3, 8, 12), (-9, 3, 7, 10), (-14, 2, 5, 10)]
            while t < dur - 2:
                ch, u = chords[k % 4], np.arange(int(7.6 * SR)) / SR
                pad = sum(np.sin(2 * PI * 220 * 2 ** (x / 12) * e * u + q) for q, x in enumerate(ch) for e in (0.9985, 1.0015))
                play(max(0, t - 0.8), pad * np.sin(PI * u / 7.6) ** 0.8, 0.0105)
                for b in range(6):
                    semi = ch[[1, 3, 2, 3, 1, 2][b]] + (12 if b in (1, 4) else 0)
                    play(t + b, self.tone(220 * 2 ** (semi / 12), 2.6, 1.9, (1, 0.32, 0.1, 0.05)), 0.036)
                k, t = k + 1, t + 6
        elif kind == "dark":                                      # a low hum and a music box a little out of tune: horror
            u = np.arange(self.n) / SR
            hum = sum(np.sin(2 * PI * f * u + 1.5 * np.sin(2 * PI * r * u)) * g for f, r, g in ((55, 0.07, 1), (55.7, 0.05, 1), (82.6, 0.09, 0.5), (116.5, 0.11, 0.35)))
            play(0, hum, 0.045)
            tune = [0, 3, 7, 3, 8, 7, 3, None, -2, 2, 5, 2, 7, 5, 2, None, -4, 0, 3, 0, 6, 3, 0, None]
            while t < dur - 1:
                if tune[k % 24] is not None:
                    play(t, self.tone(880 * 2 ** (tune[k % 24] / 12) * (1 + self.rng.uniform(-0.004, 0.004)), 1.8, 3, (1, 0, 0.35, 0, 0.12)), 0.03)
                k, t = k + 1, t + 0.44
        elif kind == "game":                                      # a bouncy old-console tune: the PS2 look
            u = np.arange(int(0.22 * SR)) / SR
            kick = np.sin(2 * PI * (45 * u + 7.5 * (1 - np.exp(-u * 14)))) * np.exp(-u * 14)
            snare, hat = self.rng.normal(0, 0.4, len(u)) * np.exp(-u * 26), np.diff(self.rng.normal(0, 0.3, 2400)) * np.exp(-np.arange(2399) / 420)
            roots, chords = (45, 41, 48, 43), ((57, 60, 64), (57, 60, 65), (55, 60, 64), (55, 59, 62))
            hook = (76, None, 74, 76, None, 72, None, 69, 72, None, 74, None, 76, 74, 72, None)

            def beep(m, secs, decay):
                x = np.arange(int(secs * SR)) / SR
                return np.tanh(3 * np.sin(2 * PI * 440 * 2 ** ((m - 69) / 12) * x)) * np.exp(-x * decay) * np.minimum(1, x * 300)
            while t < dur - 0.3:
                bar, q = (k // 16) % 4, k % 16
                if q % 4 == 0:
                    play(t, kick, 0.20)
                if q in (4, 12):
                    play(t, snare, 0.14)
                if q % 2 == 0:
                    play(t, hat, 0.05)
                if q in (0, 3, 6, 8, 11, 14):
                    play(t, beep(roots[bar] - 12 + (12 if q in (6, 14) else 0), 0.2, 9), 0.075)
                if q in (2, 6, 10, 13):
                    for m in chords[bar]:
                        play(t, beep(m, 0.14, 14), 0.013)
                if k >= 32 and hook[q]:
                    play(t, beep(hook[q], 0.22, 10), 0.028)
                k, t = k + 1, t + 60 / 126 / 4
        else:
            raise SystemExit("no music called %r" % kind)
        if quiet:
            x = np.arange(len(self.music)) / SR
            for a, b in quiet:
                self.music *= np.clip(np.maximum(a - x, x - b) / 0.08, 0, 1).astype(np.float32)

    def save(self, path):
        import soundfile as sf
        from scipy.signal import resample_poly
        for sid, s in self.film.clips.items():
            i = int(self.film.S[sid] * SR)
            s = resample_poly(s / np.sqrt(np.mean(s ** 2)) * 0.12, 2, 1)
            self.vo[i:i + len(s)] += s[:len(self.vo) - i]
        env = np.convolve((np.abs(self.vo) > 0.02).astype(np.float32)[::200], np.ones(60) / 60, "same")
        duck = 1 - 0.45 * np.clip(np.repeat(env, 200)[:len(self.vo)] * 2, 0, 1)
        out = np.tanh(self.vo + self.fx * 0.7 + self.music * duck)[:self.n]
        out[-SR // 6:] *= np.linspace(1, 0, SR // 6)
        sf.write(path, out * 0.9, SR)


# ------------------------------------------------------------------ what every video does
class Short:
    SCRIPT, SCENES, MUSIC, QUIET, THUMB = [], [], None, [], None
    NUMBERS = {}                                                  # said as words, shown as numbers: {("three", "a", "m"): "3 AM"}
    SAY = {}                                                      # {line id: words spelled the way they sound}, when a line comes out wrong
    VOICE_SPEED = 1.0                                             # for VOICE only
    VOICE = None                                                  # None is the lively man; "supertonic:6" is the deep man (audio_tools/cast_voices.py)
    SPEED, START, FPS = 0.83, 0.12, 60                            # the approved pace: write fewer words, never speed it up
    MASTER = "loudnorm=I=-16:TP=-1.5"
    CRF, RATE = 20, 12                                            # picture quality (lower is better) and the most megabits a second
    WORK = None                                                   # where recordings go

    def __init__(self, record=False):
        name = os.path.splitext(os.path.basename(sys.modules[type(self).__module__].__file__))[0]
        self.name, self.work = name, self.WORK or os.path.join(ROOT, "shorts_work", name)
        self.lines = [(q[0], q[1], q[2], q[3] if len(q) > 3 else "") for q in self.SCRIPT]
        ids = [q[0] for q in self.lines]
        if len(set(ids)) < len(ids):
            raise SystemExit("two lines have the same id: %s" % sorted(i for i in set(ids) if ids.count(i) > 1))
        self.clips, words = self.speak()
        self.S, self.E, self.words, self.said, t = {}, {}, [], {}, self.START
        for sid, _, gap, _ in self.lines:
            s, tail = self.clips[sid], self.tails[sid]
            self.S[sid], self.E[sid] = t, t + len(s) / V.SR - tail
            ws = [(w, t + a, t + b) for w, a, b in words[sid]]
            self.said[sid] = [(bare(w), a) for w, a, _ in ws]
            self.words.append(self.shown(ws))
            t = self.E[sid] + gap
        self.dur, self.now = t, 0.0
        self.chunks = V.Film.chunk(self)
        begin = [max(0.0, self.S[i] + d) if k else 0.0 for k, (i, d, _) in enumerate(self.SCENES)]
        if begin != sorted(begin):
            raise SystemExit("SCENES are not in the order they happen")
        self.cuts = list(zip(begin, begin[1:] + [self.dur], [s for _, _, s in self.SCENES]))

    # ---- voice
    def speak(self):
        folder = os.path.join(self.work, "voice")
        os.makedirs(folder, exist_ok=True)
        clips, words, new, self.tails = {}, {}, [], {}
        for sid, text, _, _ in self.lines:
            key = hashlib.md5(("%s|%s|%s" % (text, self.SAY.get(sid), (self.VOICE, self.VOICE_SPEED) if self.VOICE else self.SPEED)).encode()).hexdigest()[:10]
            path = os.path.join(folder, "%s-%s.npz" % (sid, key))
            if not os.path.exists(path):
                import lively_man
                s, tail = self.other_voice(self.SAY.get(sid, text)) if self.VOICE else lively_man.sentences(self.SAY.get(sid, text), self.SPEED)
                tts = lively_man._load()[0]
                ph = [len(tts.tokenizer.phonemize(w.strip(",.?!"), "en-us").replace("ˈ", "").replace("ˌ", "")) for w in text.split()]
                np.savez(path, s=s, ph=ph, tail=tail)
                new.append((sid, s, V.SR, text))
            z = np.load(path)
            clips[sid], self.tails[sid] = z["s"], int(z["tail"]) / V.SR
            ws = text.split()                                     # a full stop inside a line is a pause, just like a comma
            timed = V.word_times([re.sub(r"[.!?]+$", ",", w) for w in ws], z["ph"], z["s"][:len(z["s"]) - int(z["tail"])])
            words[sid] = [(w, a, b) for w, (_, a, b) in zip(ws, timed)]
        if new:
            print("recorded %d lines, listening back..." % len(new), flush=True)
            import hear
            hear.check(new)
        return clips, words

    def other_voice(self, text, pause=0.5):
        """One line in VOICE, with a pause between its sentences."""
        import cast_voices as CV
        if not hasattr(Short, "_other"):
            Short._other = CV.Voices()
        parts = []
        for q in re.findall(r"[^.!?]+[.!?]+|[^.!?]+$", text):
            parts += [CV.trim(Short._other.say(q.strip(), {"voice": self.VOICE, "speed": self.VOICE_SPEED}), tail=0.09), np.zeros(int(pause * CV.SR), np.float32)]
        s = CV.resample(np.concatenate(parts[:-1]), CV.SR, V.SR)
        return s, int(0.09 * V.SR)

    def shown(self, ws):
        out, i = [], 0
        while i < len(ws):
            for key, num in self.NUMBERS.items():
                if tuple(bare(w[0]) for w in ws[i:i + len(key)]) == key:
                    last = ws[i + len(key) - 1]
                    out.append((num + (last[0][-1] if last[0][-1] in ",.?!" else ""), ws[i][1], last[2]))
                    i += len(key)
                    break
            else:
                out.append(ws[i])
                i += 1
        return out

    # ---- time
    def when(self, s):
        """"line+0.5", "line:word", "line:word+0.5" or seconds -> seconds from the start of the video."""
        if not isinstance(s, str):
            return float(s)
        a, b = re.fullmatch(r"([^+-]+)([+-][\d.]+)?", s).groups()
        line, _, word = a.partition(":")
        return (self.at(line, word) if word else self.S[line]) + float(b or 0)

    def at(self, line, word, n=0):
        """When a word of a line is said (n = 1 for the second time it comes up)."""
        hits = [a for w, a in self.said[line] if w == bare(word)]
        if len(hits) <= n:
            raise SystemExit("the line %r does not say %r: %s" % (line, word, " ".join(w for w, _ in self.said[line])))
        return hits[n]

    def since(self, line, word=None, n=0):
        return self.now - (self.at(line, word, n) if word else self.S[line])

    def scene(self, c, t):
        self.now = t
        a, b, f = [q for q in self.cuts if q[0] <= t + 1e-6][-1]
        (getattr(self, f) if isinstance(f, str) else f)(c, (t - a) / max(b - a, 1e-6), t - a)

    def sounds(self, m):
        """Your own noises go here."""

    def soundtrack(self, path, old=False):
        m = Mix(self, old)
        m.bed(self.MUSIC, self.QUIET)
        self.sounds(m)
        m.save(path)

    # ---- making it
    def part(self, job):
        a, b, path = job
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(self.FPS), "-i", "-", "-c:v", "libx264",
                              "-threads", "1", "-preset", "veryfast", "-crf", str(self.CRF), "-maxrate", "%dM" % self.RATE, "-bufsize", "%dM" % (2 * self.RATE), "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
        self.before = None
        for k in range(a, b):
            p.stdin.write(self.picture(k / self.FPS).tobytes())
        p.stdin.close()
        if p.wait():
            raise RuntimeError("ffmpeg failed")

    def video(self, out):
        n, cores = int(self.dur * self.FPS), os.cpu_count() or 2
        parts = min(4 * cores, max(1, n // 30))
        with tempfile.TemporaryDirectory() as tmp:
            cuts = [n * i // parts for i in range(parts + 1)]
            jobs = [(cuts[i], cuts[i + 1], os.path.join(tmp, "%03d.mp4" % i)) for i in range(parts)]
            with Pool(cores) as pool:
                for i, _ in enumerate(pool.imap(self.part, jobs, 1)):
                    print("part %d of %d" % (i + 1, parts), flush=True)
            with open(os.path.join(tmp, "list.txt"), "w") as f:
                f.writelines("file '%s'\n" % j[2] for j in jobs)
            wav = os.path.join(tmp, "a.wav")
            self.soundtrack(wav)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-i", wav, "-c:v", "copy", "-af", self.MASTER,
                            "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
        print("done -> %s (%.1f s, %.1f MB)" % (out, self.dur, os.path.getsize(out) / 1e6))

    def sheet(self, out):
        """Small pictures of the middle of every line, and just after every cut, in order."""
        shots = [((self.S[i] + self.E[i]) / 2, i) for i, _, _, _ in self.lines]
        shots += [(min(a + 0.3, (a + b) / 2), "cut: " + (f if isinstance(f, str) else f.__name__)) for a, b, f in self.cuts]
        shots.sort()
        cols, w, h = 8, 225, 400
        page = Image.new("RGB", (cols * w, -(-len(shots) // cols) * (h + 22)), (20, 20, 24))
        d = ImageDraw.Draw(page)
        for k, (t, name) in enumerate(shots):
            self.before = None
            x, y = k % cols * w, k // cols * (h + 22)
            page.paste(Image.fromarray(self.picture(t)).resize((w - 4, h)), (x, y + 20))
            d.text((x + 3, y + 4), "%.1f  %s" % (t, name), fill=(255, 220, 120))
        page.save(out, quality=88)

    @classmethod
    def main(cls):
        ap = argparse.ArgumentParser()
        ap.add_argument("out", nargs="?")
        ap.add_argument("folder", nargs="?")
        for k in ("voice", "sheet", "stills", "thumbnail"):
            ap.add_argument("--" + k, action="store_true")
        a = ap.parse_args()
        film = cls()
        n = sum(len(q[1].split()) for q in film.lines)
        print("%s: %.1f s, %d words" % (film.name, film.dur, n))
        if a.voice:
            for sid, text, _, _ in film.lines:
                print("%7.2f  %-10s %s" % (film.S[sid], sid, text))
            film.soundtrack(os.path.join(film.work, "sound.wav"))
            print("sound only ->", os.path.join(film.work, "sound.wav"))
        elif a.sheet:
            film.sheet(a.out)
        elif a.stills:
            os.makedirs(a.folder, exist_ok=True)
            for s in a.out.split(","):
                film.before = None
                Image.fromarray(film.picture(film.when(float(s) if re.fullmatch(r"[\d.]+", s) else s))).save(os.path.join(a.folder, s.replace(":", "_") + ".jpg"), quality=92)
        elif a.thumbnail:
            film.thumbnail(a.out)
        elif a.out:
            film.video(a.out)
        else:
            ap.print_help()


# ------------------------------------------------------------------ the looks
class Maths(Short):
    """Navy squared paper, bright colours, big bold captions. Drawing tools: pendulum_video.py (text, maths, grid, arrow...),
    archimedes_pi.py (box, label, path, person, ship) and newton_leibniz.py (figure, bubble, eq, frac, ess, stamp...)."""
    MUSIC, NOW, INK, CAPTION_SIZE = "plucky", 0xFFC53D, 0x0A1530, 76

    def paper(self, c):
        if not hasattr(self, "_paper"):
            self._paper = V.Film.background(self)
        c.drawImage(self._paper, 0, 0)

    def __getstate__(self):                                       # pictures can't be sent to the other processes
        return {k: v for k, v in self.__dict__.items() if k not in ("_paper", "_page")}

    def after(self, c, t):
        """Goes over the scene, under the words."""

    def draw(self, c, t, words=True):
        c.clear(0xFF000000)
        self.paper(c)
        c.save()
        self.scene(c, t)
        c.restore()
        self.after(c, t)
        if words:
            self.caption(c, t)

    def picture(self, t):
        if not hasattr(self, "_page"):
            self._page = skia.Surface(V.W, V.H)
        self.draw(self._page.getCanvas(), t)
        return self._page.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]

    def caption(self, c, t):
        cur = None
        for k, ch in enumerate(self.chunks):
            nxt = self.chunks[k + 1][0][1] if k + 1 < len(self.chunks) else 1e9
            if ch[0][1] - 0.04 <= t < min(nxt - 0.04, ch[-1][2] + 0.45):
                cur = ch
        if not cur:
            return
        f = V.font("cap", self.CAPTION_SIZE)
        ws = [w[0].rstrip(",.").upper() for w in cur]
        gap = f.measureText(" ") * 1.05
        wid = [f.measureText(w) for w in ws]
        tot = sum(wid) + gap * (len(ws) - 1)
        s = min(1, 940 / tot) * (0.9 + 0.1 * V.pop(t, cur[0][1] - 0.04, 0.16))
        c.save()
        c.translate(V.MID, V.CAPY)
        c.scale(s, s)
        for front in (False, True):
            x = -tot / 2
            for w, wd, q in zip(ws, wid, cur):
                now = q[1] - 0.04 <= t < q[2] + 0.02
                c.drawString(w, x, self.CAPTION_SIZE * 0.36, f, V.fill(self.NOW if now else V.CREAM) if front else V.pen(self.INK, 18))
                x += wd + gap
        c.restore()

    def thumbnail(self, out):
        when, top, bottom = self.THUMB
        s = skia.Surface(V.W * 2, V.H * 2)
        c = s.getCanvas()
        c.scale(2, 2)
        self.draw(c, self.when(when), False)
        for words, y in ((top, 330), (bottom, 1560)):
            f = V.font("cap", 100)
            headline(c, words, y, min(960, 2.1 * f.measureText(words)), V.CREAM if words is top else self.NOW)
        s.makeImageSnapshot().save(out, skia.kJPEG)


class Serious(Maths):
    """Near-black, thin glowing lines, real TeX-style equations, quiet captions, and no people. Drawing tools:
    piston_function.py. Scenes get (ink, u, t): ink.line, ink.dot, ink.arrow, ink.text, ink.tex(r"\\frac{a}{b}", x, y, size,
    show=0..1, tint={"x": colour}), and A.surface with A.Cam for 3D surfaces. Scenes fade into each other."""
    MUSIC, SPEED = "calm", 0.80

    def __init__(self):
        super().__init__()
        import piston_function as A
        self.chunks = []
        for ws in self.words:                                     # whole phrases, not a few words at a time
            cur = []
            for w in ws:
                cur.append(w)
                if w[0][-1] in ",.?!":
                    self.chunks += A.Film.split(cur)
                    cur = []
            if cur:
                self.chunks += A.Film.split(cur)

    def __getstate__(self):
        return {k: v for k, v in super().__getstate__().items() if k != "ink"}

    def frame(self, t, words=True):
        import piston_function as A
        if not hasattr(self, "ink"):
            self.ink = A.Ink()
        ink, self.now = self.ink, t
        ink.begin()
        for k, (a, b, f) in enumerate(self.cuts):
            seen = (A.ease(t, a - 0.25, 0.5) if k else 1) * (1 - A.ease(t, b - 0.25, 0.5) if k + 1 < len(self.cuts) else 1)
            if seen > 0.004:
                if seen < 0.995:
                    ink.push(seen)
                (getattr(self, f) if isinstance(f, str) else f)(ink, min(1, max(0, (t - a) / (b - a))), t - a)
                if seen < 0.995:
                    ink.pop()
        ink.end()
        if words:
            A.Film.caption(self, ink, t)
        return ink

    def picture(self, t):
        return self.frame(t).s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]

    def thumbnail(self, out):
        import piston_function as A
        when, top, bottom = self.THUMB
        ink = self.frame(self.when(when), False)
        for words, y, col in ((top, 235, A.WHITE), (bottom, 1640, A.AMB)):
            f = A.serif(min(170, 100 * 940 / A.serif(100).measureText(words)))
            x = A.MID - f.measureText(words) / 2
            ink.c.drawString(words, x, y, f, A.pen(A.BG, 24, 0.8))
            ink.c.drawString(words, x, y, f, A.fill(col))
        ink.s.makeImageSnapshot().save(out, skia.kJPEG)


class Horror(Maths):
    """Dark, with grain and black corners, a slower voice and long silences. Drawing tools: dont_wave_back.py (D.cam,
    D.light, D.kid, D.tall_man, D.night_street, D.noah_room, D.hall, D.bedroom, D.clock...)."""
    MUSIC, NOW, INK, CAPTION_SIZE, SPEED, START = "dark", 0xFF4B3E, 0x020308, 84, 0.75, 0.35
    MASTER = "volume=3.6dB,alimiter=limit=0.84:level=0"           # loudnorm would fill in the silences
    CRF, RATE = 24, 9                                             # the grain makes huge files otherwise

    def paper(self, c):
        c.clear(V.rgb(0x04050A))

    def after(self, c, t):
        import dont_wave_back as D
        D.Film.finish(self, c, t)


class PS2(Short):
    """A lost PS2-era game: drawn at 360x640, with a text box, name tags and mission banners. Drawing tools: ps2_look.py,
    invisible_button.py (I.body, I.show, I.cam, sets, cars) and memory_card.py (M.park, M.mx, menus, save point...)."""
    MUSIC, FPS = "game", 30
    SHOWN = {}                                                    # {line id: what the text box shows, if not the words said}
    BANNERS = []                                                  # [("line+0.2", seconds, "MISSION 1", "ROB THE BANK", "new" | "good" | "bad")]
    TEARS = []                                                    # [("line+1", seconds)] where the picture tears
    HUD = []                                                      # [("line", "LEFT WORDS", how full its bar is 0 to 1, "RIGHT WORDS")] from that line on
    NO_HUD = ()                                                   # scenes that hide it

    def __init__(self):
        import invisible_button as I                              # also turns off the look test's own tears
        import ps2_look as P
        self.I, self.P, self.before = I, P, None
        super().__init__()

    def __getstate__(self):
        return {k: v for k, v in self.__dict__.items() if k not in ("I", "P")}

    def __setstate__(self, d):
        self.__dict__.update(d)
        import invisible_button as I
        import ps2_look as P
        self.I, self.P = I, P

    def draw(self, c, t, words=True):
        I = self.I
        c.clear(0xFF000000)
        c.save()
        self.scene(c, t)
        c.restore()
        if not words:
            return
        scene = [q for q in self.cuts if q[0] <= t + 1e-6][-1][2]
        bar = [q for q in self.HUD if t >= self.when(q[0])]
        if bar and scene not in self.NO_HUD:
            _, left, full, right = bar[-1]
            I.panel(c, 18, 66, 128, 42)
            I.text(c, left, 27, 83, 14)
            c.drawRect(I.rect(27, 90, 110, 9), I.fill((14, 18, 26)))
            I.fade(c, 28, 91, 108 * full, 7, ((110, 210, 255), 1), ((24, 80, 160), 1))
            I.panel(c, 226, 66, 116, 42)
            I.text(c, right, 284, 94, 18, (220, 214, 180), centre=True)
        for at, long, top, main, mood in self.BANNERS:
            q = t - self.when(at)
            if 0 < q < long:
                a, y = min(I.ease(q / 0.14), I.ease((long - q) / 0.14)), 388
                dx, rgb = 60 * (1 - a) * (1 if q < long / 2 else -1), {"new": I.GOLD, "good": I.GREEN, "bad": I.RED}[mood]
                c.drawRect(I.rect(0, y, 360, 66), I.fill((8, 8, 14), 0.85 * a))
                for yy in (y, y + 64):
                    c.drawRect(I.rect(0, yy, 360, 2), I.fill(rgb, a))
                I.text(c, top, 180 + dx, y + 20, 14, (222, 214, 180), a, centre=True)
                I.text(c, main, 180 - dx, y + 53, 32, I.WHITE if mood == "new" else rgb, a, "Liberation Serif", centre=True)
        self.box(c, t)

    def box(self, c, t):
        I, now = self.I, None
        for sid, line, _, who in self.lines:
            if t >= self.S[sid] - 0.05:
                now = sid, self.SHOWN.get(sid, line), who
        if not now or t > self.E[now[0]] + 1.1:
            return
        sid, line, who = now
        rows = self.P.wrap(line, 20, 282)
        if who:
            I.panel(c, 18, 446, 34 + 13 * len(who), 28)
            I.text(c, who, 31, 466, 17, I.GOLD)
        I.panel(c, 18, 474, 306, max(50, 14 + 24 * len(rows) + 8))
        n = int(len(line) * min(1, max(0, (t - self.S[sid] + 0.08) / ((self.E[sid] - self.S[sid]) * 0.92))))
        y = 505 if len(rows) == 1 else 498
        for row in rows:
            I.text(c, row[:n], 31, y, 20)
            n, y = max(0, n - len(row) - 1), y + 24

    def small(self, t, words=True):
        s = self.P.keep("kit_small", lambda: skia.Surface(360, 640))
        self.draw(s.getCanvas(), t, words)
        return s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].copy()

    def picture(self, t, words=True):
        before = self.small(max(0, t - 1 / self.FPS), words) if self.before is None else self.before
        self.before = self.small(t, words)
        b = self.P.old_tv(self.before, before, t)
        if any(0 <= t - self.when(a) < d for a, d in self.TEARS):
            r = np.random.default_rng(int(t * 30))
            for _ in range(7):
                y, h = int(r.integers(0, 430)), int(r.integers(4, 36))
                b[y:y + h] = np.roll(b[y:y + h], int(r.integers(-40, 40)), 1)
        return self.P.big(b)

    def soundtrack(self, path):
        super().soundtrack(path, True)

    def sounds(self, m):
        for at, _, _, _, mood in self.BANNERS:
            m.jingle(at, mood)

    def thumbnail(self, out):
        when, top, bottom = self.THUMB
        self.before = None
        s = skia.Surface(1080, 1920)
        c = s.getCanvas()
        c.drawImage(self.P.image(self.picture(self.when(when), False)), 0, 0)
        for words, y, rgb in ((top, 300, self.I.WHITE), (bottom, 470, (255, 84, 66))):
            face = skia.Typeface("Liberation Sans", skia.FontStyle.Bold())
            f = skia.Font(face, min(200, 100 * 960 / skia.Font(face, 100).measureText(words)))
            x = 540 - f.measureText(words) / 2
            c.drawString(words, x, y, f, skia.Paint(Color=0xFF000000, AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=26, StrokeJoin=skia.Paint.kRound_Join))
            c.drawString(words, x, y, f, self.P.fill(rgb, 1, True))
        s.makeImageSnapshot().save(out, skia.kJPEG)
