"""Free film cameras for the "extreme" style: position, target, roll and lens keyed per moment, so the camera can rush, whip and fall.

keys: [t, px, py, pz, tx, ty, tz, roll, fov, (ease into this key)]. on: a function t -> (x, y, z) that everything is measured from."""
import math

EASE = dict(lin=lambda u: u, out=lambda u: 1 - (1 - u) ** 3, slam=lambda u: 1 - (1 - u) ** 5, smooth=lambda u: u * u * (3 - 2 * u))
EASE["in"] = lambda u: u ** 3


class Rig:
    def __init__(self, keys, on=None, still=False, floor=0.3):
        self.keys, self.on, self.still, self.floor = keys, on, still, floor

    def sample(self, t):
        ks = self.keys
        v = list(ks[-1][1:9]) if t >= ks[-1][0] else list(ks[0][1:9])
        for a, b in zip(ks, ks[1:]):
            if a[0] <= t < b[0]:
                u = EASE[b[9] if len(b) > 9 else "smooth"]((t - a[0]) / (b[0] - a[0]))
                v = [p + (q - p) * u for p, q in zip(a[1:9], b[1:9])]
        if self.on:
            for i, o in enumerate(self.on(t)):
                v[i] += o
                v[i + 3] += o
        if not self.still:                                    # hand-held: never quite still
            v[0] += 0.05 * math.sin(t * 9.1)
            v[2] += 0.05 * math.sin(t * 7.3 + 1)
            v[6] += 0.5 * math.sin(t * 6.1)
        v[2] = max(self.floor, v[2])
        return dict(pos=tuple(v[:3]), target=tuple(v[3:6]), roll=v[6], fov=v[7], sx=0.0, sy=0.0)
