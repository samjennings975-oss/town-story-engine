"""The maths behind the video "Symmetry and the Monster". Everything here is calculated and checked: run this file to see the checks.

    square_table()     what doing one of the square's 8 moves after another gives
    cube_turns()       the 24 turns of a cube, and how each one shuffles its 4 long diagonals
    dodecahedron()     its 20 corners, 30 edges, 60 turns, the 5 cubes inside, and how each turn shuffles them
    e8() / leech()     the 240 and 196,560 points around one ball in 8 and 24 dimensions
    rings(points, n)   a flat shadow with n-fold symmetry, from the points' own symmetry
    j_numbers(n)       the first numbers of the j-function
"""
import functools
import itertools
import math

import numpy as np

PHI, PI2 = (1 + 5 ** 0.5) / 2, math.pi


# ------------------------------------------------------------------ the square: 0 to 3 are quarter turns, 4 to 7 are flips
def dihedral(n):
    """The 2n moves of a flat shape with n equal sides, as 2x2 matrices: n turns, then n flips."""
    a = 2 * math.pi * np.arange(n) / n
    c, s = np.cos(a), np.sin(a)
    return np.concatenate([np.stack([np.stack([c, -s], -1), np.stack([s, c], -1)], 1), np.stack([np.stack([c, s], -1), np.stack([s, -c], -1)], 1)])


def table(G):
    """table[i, j] is the move you get by doing j first and then i. G is a stack of matrices."""
    P = np.einsum("iab,jbc->ijac", G, G)
    d = np.abs(P[:, :, None] - G[None, None]).reshape(len(G), len(G), len(G), -1).max(-1)
    assert d.min(-1).max() < 1e-6
    return d.argmin(-1)


# ------------------------------------------------------------------ the cube
def cube_turns():
    G = []
    for p in itertools.permutations(range(3)):
        for s in itertools.product((1, -1), repeat=3):
            M = np.zeros((3, 3))
            M[range(3), p] = s
            if np.linalg.det(M) > 0:
                G.append(M)
    D = np.array([(1, 1, 1), (-1, 1, 1), (-1, -1, 1), (1, -1, 1)], float)
    perms = [tuple(int(np.argmax(np.abs(D @ (M @ d)))) for d in D) for M in G]
    return np.array(G), D, perms


# ------------------------------------------------------------------ the dodecahedron and its five cubes
@functools.lru_cache(None)
def dodecahedron():
    V = np.array([v for v in itertools.product((1, -1), repeat=3)]
                 + [q for a in (1, -1) for b in (1, -1) for q in ((0, a / PHI, b * PHI), (a / PHI, b * PHI, 0), (b * PHI, 0, a / PHI))], float)
    d = np.linalg.norm(V[:, None] - V[None], axis=2)
    e = d[d > 1e-9].min()
    near = [[j for j in range(20) if abs(d[i, j] - e) < 1e-6] for i in range(20)]
    edges = [(i, j) for i in range(20) for j in near[i] if i < j]
    inv, G = np.linalg.inv(V[[0, near[0][0], near[0][1]]].T), []
    for a in range(20):
        for x, y in itertools.permutations(near[a], 2):
            M = V[[a, x, y]].T @ inv
            if np.linalg.det(M) > 0 and np.allclose(M @ M.T, np.eye(3)):
                G.append(M)
    to = lambda M, k: int(np.argmin(np.linalg.norm(V - M @ V[k], axis=1)))
    cubes = sorted({frozenset(to(M, k) for k in range(8)) for M in G}, key=sorted)
    perms = [tuple(cubes.index(frozenset(to(M, k) for k in c)) for c in cubes) for M in G]
    lines = [[(i, j) for i in c for j in c if i < j and abs(d[i, j] - 2) < 1e-6] for c in cubes]
    return V, edges, np.array(G), lines, perms


def breaks(perms):
    """Sizes of the ways a group could be broken (its normal subgroups), leaving out 1 and everything. Empty: it is an atom."""
    n = len(perms[0])
    mul = lambda a, b: tuple(a[i] for i in b)
    inv = lambda a: tuple(sorted(range(n), key=lambda i: a[i]))
    seen, sizes = set(), []
    for g in perms:
        if g not in seen:
            c = {mul(mul(h, g), inv(h)) for h in perms}
            seen |= c
            sizes.append(len(c))
    sizes.remove(1)
    return [q for r in range(1, len(sizes)) for c in itertools.combinations(sizes, r) if len(perms) % (q := 1 + sum(c)) == 0]


# ------------------------------------------------------------------ balls in 8 and 24 dimensions
def e8():
    a = []
    for i, j in itertools.combinations(range(8), 2):
        for s, t in itertools.product((1, -1), repeat=2):
            v = [0] * 8
            v[i], v[j] = 2 * s, 2 * t
            a.append(v)
    a += [v for v in itertools.product((1, -1), repeat=8) if np.prod(v) > 0]
    return np.array(a, np.int8)


def golay():
    """The 4096 words of the binary Golay code: the 23 quadratic residue positions, and a parity bit at the end."""
    q = {i * i % 23 for i in range(1, 23)}
    g = np.array([1 if i in q or i == 0 else 0 for i in range(23)])
    rows, basis = np.array([np.roll(1 - g if g.sum() % 2 == 0 else g, i) for i in range(23)]), []
    full = np.concatenate([rows, rows.sum(1, keepdims=True) % 2], 1)
    R = full.copy()
    for c in range(24):
        k = next((r for r in range(len(basis), 23) if R[r, c]), None)
        if k is None:
            continue
        R[[len(basis), k]] = R[[k, len(basis)]]
        for r in range(23):
            if r != len(basis) and R[r, c]:
                R[r] ^= R[len(basis)]
        basis.append(c)
        if len(basis) == 23:
            break
    B = R[:len(basis)]
    m = np.array(list(itertools.product((0, 1), repeat=len(B))))
    return (m @ B % 2).astype(np.int8)


def leech():
    """All 196,560 nearest points (length squared 32, before the usual scale)."""
    W = golay()
    out = []
    for i, j in itertools.combinations(range(24), 2):             # 1,104 of the shape 4 4 0 0 ...
        for s, t in itertools.product((4, -4), repeat=2):
            v = np.zeros(24, np.int8)
            v[i], v[j] = s, t
            out.append(v[None])
    signs = np.array([v for v in itertools.product((2, -2), repeat=8) if sum(x < 0 for x in v) % 2 == 0], np.int8)
    for w in W[W.sum(1) == 8]:                                    # 97,152 of the shape 2 2 2 2 2 2 2 2 0 ...
        v = np.zeros((128, 24), np.int8)
        v[:, np.flatnonzero(w)] = signs
        out.append(v)
    s = 1 - 2 * W                                                 # 98,304 of the shape 3 1 1 1 ...
    for i in range(24):
        v = s.copy()
        v[:, i] *= -3
        out.append(v)
    return np.concatenate(out)


def plane(M, k):
    """Two directions that the matrix M turns by k steps of its own cycle."""
    w, v = np.linalg.eig(M)
    q = v[:, np.argmin(np.abs(w - np.exp(2j * math.pi * k)))]
    a = q.real / np.linalg.norm(q.real)
    b = q.imag - (q.imag @ a) * a
    return np.stack([a, b / np.linalg.norm(b)])


def e8_plane():
    """The Coxeter plane: 8 rings of 30."""
    R = [np.array(v, float) for v in ((1, -1, 0, 0, 0, 0, 0, 0), (0, 1, -1, 0, 0, 0, 0, 0), (0, 0, 1, -1, 0, 0, 0, 0), (0, 0, 0, 1, -1, 0, 0, 0), (0, 0, 0, 0, 1, -1, 0, 0),
                                      (0, 0, 0, 0, 0, 1, -1, 0), (0, 0, 0, 0, 0, 1, 1, 0), (-.5,) * 8)]
    M = np.eye(8)
    for r in R:
        M = M @ (np.eye(8) - 2 * np.outer(r, r) / (r @ r))
    return plane(M, 1 / 30), M


def cycle(n=23):
    """The move that shifts 23 of the 24 numbers along by one: a symmetry of the 24-dimensional pattern."""
    M = np.zeros((24, 24))
    for i in range(23):
        M[(i + 1) % 23, i] = 1
    M[23, 23] = 1
    return M


def twelvefold():
    """A symmetry of the 24-dimensional pattern that moves its numbers round in two rings of 12: x -> -1 / (x + b), counting modulo 23."""
    for b in range(1, 23):
        p = []
        for x in range(23):
            y = (x + b) % 23
            p.append(23 if y == 0 else (-pow(y, -1, 23)) % 23)
        p.append(0)
        seen, rings = set(), []
        for x in range(24):
            ring = []
            while x not in seen:
                seen.add(x)
                ring.append(x)
                x = p[x]
            if ring:
                rings.append(ring)
        if [len(r) for r in rings] == [12, 12]:
            return p, rings
    raise AssertionError


def shadow_planes():
    """Pairs of directions in which the shadow of the 24-dimensional pattern has 12-fold symmetry."""
    _, rings = twelvefold()
    out = []
    for k, (p, q) in ((1, (1, 0)), (5, (0, 1)), (1, (1, 1)), (5, (1, -1))):
        B = np.zeros((2, 24))
        for c, ring in zip((p, q), rings):
            for i, x in enumerate(ring):
                B[:, x] = c * math.cos(2 * PI2 * k * i / 12), c * math.sin(2 * PI2 * k * i / 12)
        out.append(B / np.linalg.norm(B[0]))
    return out


# ------------------------------------------------------------------ moonshine
def j_numbers(n):
    e4 = [1] + [240 * sum(k ** 3 for k in range(1, m + 1) if m % k == 0) for m in range(1, n)]
    p = [1] + [0] * (n - 1)
    for m in range(1, n):
        for _ in range(24):
            for i in range(n - 1, m - 1, -1):
                p[i] -= p[i - m]
    conv = lambda a, b: [sum(a[i] * b[m - i] for i in range(m + 1)) for m in range(n)]
    a, q = conv(conv(e4, e4), e4), []
    for m in range(n):
        q.append(a[m] - sum(q[i] * p[m - i] for i in range(m)))
    return q


MONSTER = 2 ** 46 * 3 ** 20 * 5 ** 9 * 7 ** 6 * 11 ** 2 * 13 ** 3 * 17 * 19 * 23 * 29 * 31 * 41 * 47 * 59 * 71
CONWAY = 8315553613086720000


if __name__ == "__main__":
    T = table(dihedral(4))
    print("square: 8 moves, order matters:", bool((T != T.T).any()))
    G, _, P = cube_turns()
    print("cube:", len(G), "turns,", len(set(P)), "different shuffles of 4 lines")
    V, E, G, L, P = dodecahedron()
    print("dodecahedron:", len(V), len(E), "turns", len(G), "cubes", len(L), [len(q) for q in L], "shuffles", len(set(P)), "ways to break:", breaks(P))
    a = e8()
    (B, M) = e8_plane()
    r = np.round(np.linalg.norm(a @ B.T, axis=1), 4)
    print("8D:", len(a), set((a.astype(int) ** 2).sum(1)), "rings", {k: int((r == k).sum()) for k in sorted(set(r))})
    q = leech().astype(int)
    print("24D:", len(q), set((q ** 2).sum(1)), "all different:", len(np.unique(q, axis=0)) == len(q))
    d = np.unique(q[:200] @ q.T)
    print("     products between them (32 = the same point, never more than 16 otherwise):", d)
    K = {tuple(v) for v in q}
    print("     shifting 23 numbers keeps it the same:", all(tuple(v) in K for v in (q[::97] @ cycle().T).astype(int)))
    p, rings = twelvefold()
    print("     the 12-fold move keeps it the same:", len({tuple(v) for v in q[:, p]} ^ K) == 0)
    print("j:", j_numbers(4), "Monster", len(str(MONSTER)), "digits,", round(MONSTER / 1.33e50), "Earths")
