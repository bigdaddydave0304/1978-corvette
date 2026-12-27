"""Mesh tools for the body: smooth surfaces from a few control points, cut along curves, with normals that stay smooth across the cuts.
Units: 1 = 10 cm. Blender axes: x to the car's left, y to the rear, z up, from the middle of the front axle on the ground."""
import numpy as np

A = lambda v: np.asarray(v, float)
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
smooth = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((A(v) - a) / (A(b) - a), 0, 1))


def akima(x, Y, q):
    """Curve through the points without the overshoot of a cubic spline. Y may have more columns."""
    x, Y, q = A(x), A(Y), A(q)
    flat = Y.ndim == 1
    Y = Y[:, None] if flat else Y
    if len(x) == 2:
        out = Y[0] + (q[:, None] - x[0]) / (x[1] - x[0]) * (Y[1] - Y[0])
        return out[:, 0] if flat else out
    m = np.diff(Y, axis=0) / np.diff(x)[:, None]
    m = np.vstack([3 * m[0] - 2 * m[1], 2 * m[0] - m[1], m, 2 * m[-1] - m[-2], 3 * m[-1] - 2 * m[-2]])
    w1, w2 = np.abs(m[3:] - m[2:-1]) + 1e-9, np.abs(m[1:-2] - m[:-3]) + 1e-9
    t = (w1 * m[1:-2] + w2 * m[2:-1]) / (w1 + w2)
    i = np.clip(np.searchsorted(x, q, side='right') - 1, 0, len(x) - 2)
    h, s = (x[i + 1] - x[i])[:, None], ((q - x[i]) / (x[i + 1] - x[i]))[:, None]
    out = (2*s**3 - 3*s**2 + 1) * Y[i] + (s**3 - 2*s**2 + s) * h * t[i] + (3*s**2 - 2*s**3) * Y[i + 1] + (s**3 - s**2) * h * t[i + 1]
    return out[:, 0] if flat else out


def curve(pts):
    """A function v(u) through (u, v) points; straight on beyond the ends."""
    p = A(sorted(pts))
    def f(q):
        q = np.atleast_1d(A(q)); c = np.clip(q, p[0, 0], p[-1, 0]); v = akima(p[:, 0], p[:, 1], c)
        lo, hi = (p[1, 1] - p[0, 1]) / (p[1, 0] - p[0, 0]), (p[-1, 1] - p[-2, 1]) / (p[-1, 0] - p[-2, 0])
        return v + np.where(q < p[0, 0], (q - p[0, 0]) * lo, 0) + np.where(q > p[-1, 0], (q - p[-1, 0]) * hi, 0)
    return f


def along(P, n):
    """n points at even distances on a smooth curve through P."""
    P = A(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    D = akima(s, P, np.linspace(0, s[-1], 20 * n)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]
    q = np.linspace(0, d[-1], n)
    return np.stack([np.interp(q, d, D[:, k]) for k in range(D.shape[1])], 1)


def fair(P, n, axis, keep=1):
    """Evens out the small waves that reflections would show. The first and last `keep` rows stay."""
    P = np.moveaxis(P.copy(), axis, 0)
    for _ in range(n):
        Q = P.copy(); Q[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        Q[:keep], Q[len(Q) - keep:] = P[:keep], P[len(P) - keep:]
        P = Q
    return np.moveaxis(P, 0, axis)


class Mesh:
    def __init__(s, V=None, N=None, F=None, M=None):
        s.V, s.N = A(V if V is not None else np.zeros((0, 3))), A(N if N is not None else np.zeros((0, 3)))
        s.F, s.M = list(F or []), list(M or [])

    def __add__(a, b):
        n = len(a.V)
        return Mesh(np.vstack([a.V, b.V]), np.vstack([a.N, b.N]), a.F + [tuple(i + n for i in f) for f in b.F], a.M + b.M)

    def pick(s, keep):
        F = [f for f, k in zip(s.F, keep) if k]; used = np.unique(np.fromiter((i for f in F for i in f), int)); new = np.full(len(s.V), -1); new[used] = np.arange(len(used))
        return Mesh(s.V[used], s.N[used], [tuple(int(new[i]) for i in f) for f in F], [m for m, k in zip(s.M, keep) if k])

    def split(s, f):
        """-> (where f > 0, where f < 0). f takes an array of points; the cut lies exactly on f = 0."""
        if not s.F: return Mesh(), Mesh()
        d = f(s.V); up = d >= 0; new, pa, pb = {}, [], []
        for face in s.F:
            for i, j in zip(face, face[1:] + face[:1]):
                if up[i] != up[j] and (min(i, j), max(i, j)) not in new: new[(min(i, j), max(i, j))] = len(s.V) + len(pa); pa.append(min(i, j)); pb.append(max(i, j))
        V, N = s.V, s.N
        if pa:
            a, b, lo, hi = np.array(pa), np.array(pb), np.zeros(len(pa)), np.ones(len(pa))
            for _ in range(22):
                t = (lo + hi) / 2; same = (f(V[a] + (V[b] - V[a]) * t[:, None]) >= 0) == up[a]; lo, hi = np.where(same, t, lo), np.where(same, hi, t)
            t = ((lo + hi) / 2)[:, None]; V = np.vstack([V, V[a] + (V[b] - V[a]) * t]); N = np.vstack([N, unit(N[a] + (N[b] - N[a]) * t)])
        P, Q = ([], []), ([], [])
        for face, m in zip(s.F, s.M):
            p, q = [], []
            for i, j in zip(face, face[1:] + face[:1]):
                (p if up[i] else q).append(i)
                if up[i] != up[j]: k = new[(min(i, j), max(i, j))]; p.append(k); q.append(k)
            for g, (F, M) in ((p, P), (q, Q)):
                if len(g) > 2: F.append(tuple(g)); M.append(m)
        return tuple(Mesh(V, N, F, M).pick([True] * len(F)) if F else Mesh() for F, M in (P, Q))

    def cut(s, f, gap=.035):
        """Two panels with a gap between them."""
        return s.split(lambda p: f(p) - gap / 2)[0], s.split(lambda p: f(p) + gap / 2)[1]

    def paint(s, f, mat, only=None):
        """Another material where f < 0."""
        a, b = s.split(f); b.M = [mat if only is None or m in only else m for m in b.M]
        return (a + b).weld()

    def weld(s, tol=2e-4):
        """Joins equal points with about the same normal."""
        if not len(s.V): return s
        _, first, inv = np.unique(np.c_[np.round(s.V / tol), np.round(s.N * 8)], axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F, M = [], []
        for f, m in zip(s.F, s.M):
            g = [int(inv[i]) for i in f]; g = [i for k, i in enumerate(g) if i != g[k - 1]]
            if len(g) > 2: F.append(tuple(g)); M.append(m)
        return Mesh(s.V[first], s.N[first], F, M)

    def mirror(s):
        return Mesh(s.V * [-1, 1, 1], s.N * [-1, 1, 1], [f[::-1] for f in s.F], list(s.M))

    def both(s):
        return (s + s.mirror()).weld()

    def moved(s, by): return Mesh(s.V + A(by), s.N, s.F, s.M)
    def lifted(s, h): return Mesh(s.V + s.N * h, s.N, s.F, s.M)
    def mat(s, m): return Mesh(s.V, s.N, s.F, [m] * len(s.F))
    def turned(s): return Mesh(s.V, -s.N, [f[::-1] for f in s.F], s.M)

    def edges(s):
        """Open edges, in the direction of their face."""
        tol = np.unique(np.round(s.V / 3e-4), axis=0, return_inverse=True)[1].ravel(); seen = {}
        for k, f in enumerate(s.F):
            for i, j in zip(f, f[1:] + f[:1]):
                a, b = tol[i], tol[j]
                if a != b: seen.setdefault((min(a, b), max(a, b)), []).append((i, j, k))
        return [v[0] for v in seen.values() if len(v) == 1]

    def hem(s, depth, mat=None):
        """Turns the open edges inward, so that a panel has a thickness."""
        E = s.edges()
        if not E: return s
        V, N, F, M = [], [], [], []
        for i, j, k in E:
            a, b = s.V[i], s.V[j]; c, d = b - s.N[j] * depth, a - s.N[i] * depth; n = unit(np.cross(b - a, s.N[i])); q = len(V)
            V += [a, d, c, b]; N += [n] * 4; F.append((q, q + 1, q + 2, q + 3)); M.append(mat or s.M[k])
        return s + Mesh(V, N, F, M)


def grid(P, mat, flip=False, N=None):
    """A surface from rows of points. Its normals come from the surface itself."""
    P = A(P); a, b = P.shape[:2]
    if N is None:
        N = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
        bad = np.linalg.norm(N, axis=2) < .5
        if bad.any(): N[bad] = unit(N[~bad].mean(0))
        N = -N if flip else N
    i = np.arange(a * b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    return Mesh(P.reshape(-1, 3), N.reshape(-1, 3), [tuple(map(int, f[::-1] if flip else f)) for f in q], [mat] * len(q))


def flat(m, angle=None):
    """Hard edges: every face gets points of its own."""
    V, N, F = [], [], []
    for f in m.F:
        p = m.V[list(f)]; n = unit(sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(f) - 1))); F.append(tuple(range(len(V), len(V) + len(f)))); V += list(p); N += [n] * len(f)
    return Mesh(V, N, F, m.M)


def box(lo, hi, mat):
    (a, b, c), (d, e, f) = lo, hi; V = A([(x, y, z) for z in (c, f) for y in (b, e) for x in (a, d)])
    return flat(Mesh(V, V * 0, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], [mat] * 6))


def lathe(profile, n, mat, axis='x', a0=0, a1=2 * np.pi):
    """Turns (radius, along) points round an axis; from the outside when `along` falls as the profile runs out."""
    r, x = A(profile).T; t = np.linspace(a0, a1, n + 1); c, s = np.cos(t), np.sin(t); P = np.stack([np.repeat(x[:, None], n + 1, 1), r[:, None] * c, r[:, None] * s], -1)
    P = {'x': P, 'y': P[..., [1, 0, 2]] * [-1, 1, 1], 'z': P[..., [1, 2, 0]]}[axis]
    return grid(P, mat)


def tube(P, r, n, mat, caps=True):
    P = A(P); T = unit(np.gradient(P, axis=0)); up = A([0, 0, 1.]) if abs(T[0, 2]) < .9 else A([1., 0, 0]); rows = []
    r = np.broadcast_to(r, len(P))
    for p, t, q in zip(P, T, r):
        a = unit(np.cross(t, up)); up = np.cross(a, t); g = np.linspace(0, 2 * np.pi, n + 1); rows.append(p + q * (np.cos(g)[:, None] * a + np.sin(g)[:, None] * up))
    m = grid(rows, mat, flip=True)
    for k, sgn in ((0, -1), (-1, 1)):
        if caps: R = rows[k][:-1]; m = m + Mesh(R, np.repeat([T[k] * sgn], n, 0), [tuple(range(n))[::-sgn]], [mat])
    return m


def rounded(points, r):
    """As `poly`, but the outline stays where the points are and only its corners are rounded."""
    P = A(points); x, y = P.T; turn = np.sign((x * np.roll(y, -1) - np.roll(x, -1) * y).sum()); E = unit(np.roll(P, -1, 0) - P); N = np.stack([-E[:, 1], E[:, 0]], 1) * turn; Q = []
    for k in range(len(P)): Q.append(np.linalg.solve(np.stack([N[k - 1], N[k]]), [N[k - 1] @ P[k] + r, N[k] @ P[k] + r]))
    return poly(Q, r)


def poly(points, r=0):
    """Signed distance to a closed outline with rounded corners, below 0 inside. Takes n x 2 points."""
    P = A(points)
    def f(q):
        d = np.full(len(q), 1e9); inside = np.zeros(len(q), bool)
        for a, b in zip(P, np.roll(P, -1, 0)):
            e, w = b - a, q - a; t = np.clip((w @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(w - t[:, None] * e, axis=1))
            inside ^= ((a[1] > q[:, 1]) != (b[1] > q[:, 1])) & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / ((b[1] - a[1]) or 1e-12) + a[0])
        return np.where(inside, -d, d) - r
    return f
