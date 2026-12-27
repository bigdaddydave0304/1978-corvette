"""Wheels: P255/60R15 tires on the 15 x 8 in aluminum wheels (RPO YJ8) with the red stripe of the Limited Edition."""
from geo import *
from art import text

R, HUB, TREAD_F, TREAD_R = 3.435, 3.28, 7.455, 7.557           # tire radius from its size; middle of the wheel above the ground; half the tread
SIDE = [(1.96, .98), (2.04, 1.10), (2.22, 1.19), (2.48, 1.235), (2.76, 1.235), (3.02, 1.19), (3.20, 1.11), (3.33, .99), (3.40, .86)]
wall = curve([(r, x) for r, x in SIDE])


def tire(outside):
    """`outside` is 1 for the left of the car, -1 for the right."""
    tread = [(3.415, .80), (3.42, .62), (3.35, .60), (3.35, .54), (3.43, .52), (3.435, .24), (3.36, .22), (3.36, .16), (3.435, .14)]
    q = akima(np.arange(len(SIDE)), SIDE, np.linspace(0, len(SIDE) - 1, 25)); half = [tuple(p) for p in q] + tread
    prof = half + [(r, -x) for r, x in half[::-1]]; m = lathe(prof, 112, 'rubber')
    for word, mid in (('GT RADIAL', 90), ('GOODYEAR', -90)):
        t = text(word, .30, .016, width=4.5, track=1.12, font='michroma'); u, v = t.V[:, 0] - 2.25, t.V[:, 1] - .15; r0 = 2.62; a, r = np.radians(mid) + u / r0, r0 + v
        P = np.stack([wall(r) + .016, -r * np.cos(a), r * np.sin(a)], 1)                      # seen from the left, the nose is on the left
        k = Mesh(P, np.repeat([[1., 0, 0]], len(P), 0), t.F, ['letters'] * len(t.F))
        if np.cross(P[k.F[0][1]] - P[k.F[0][0]], P[k.F[0][2]] - P[k.F[0][1]])[0] < 0: k.F = [f[::-1] for f in k.F]
        m = m + k
    if outside < 0: m = Mesh(m.V * [-1, -1, 1], m.N * [-1, -1, 1], m.F, m.M)                     # turned round, so that it still reads
    return m


def rim():
    lip = [(2.08, .96), (2.10, 1.04), (2.07, 1.075), (1.99, 1.07), (1.93, 1.03), (1.89, .95), (1.86, .82), (1.80, .68), (1.70, .58), (1.60, .53)]
    face = [(1.60, .53), (1.40, .50), (1.20, .49), (1.08, .50)]; hub = [(1.08, .50), (1.00, .54), (.92, .55), (.84, .51), (.80, .42), (.72, .38), (.44, .38), (.40, .40)]
    a = lathe(akima(np.arange(len(lip)), lip, np.linspace(0, 9, 40)), 96, 'alloy').paint(lambda p: 1.965 - np.hypot(p[:, 1], p[:, 2]), 'red').paint(lambda p: 2.045 - np.hypot(p[:, 1], p[:, 2]), 'alloy')
    f = lathe(akima(np.arange(4), face, np.linspace(0, 3, 13)), 192, 'alloy')
    def slot(p):
        r, t = np.hypot(p[:, 1], p[:, 2]), np.arctan2(p[:, 2], p[:, 1]); t = (t + np.pi / 8) % (np.pi / 4) - np.pi / 8
        dx, dy = np.abs(r * np.sin(t)) - (.40 + (r - 1.4) * .30) + .08, np.abs(r * np.cos(t) - 1.375) - .175 + .08
        return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - .08
    f = f.split(slot)[0].hem(.30, 'alloydark')
    h = lathe(akima(np.arange(len(hub)), hub, np.linspace(0, len(hub) - 1, 30)), 64, 'alloy')
    barrel = lathe([(1.92, .95), (1.80, .45), (1.72, .1), (1.72, -.7), (1.90, -1.0), (2.05, -1.02)], 64, 'alloydark').turned(); back = lathe([(1.95, -.35), (.2, -.35)], 48, 'inside')
    return a + f + h + barrel + back + lathe([(1.62, .02), (.5, .02)], 48, 'steel')


def nuts():
    m = Mesh()
    for k in range(5):
        a = np.radians(90 + 72 * k); m = m + flat(lathe([(.145, .36), (.135, .55), (.11, .64)], 6, 'chrome')).moved((0, .603 * np.cos(a), .603 * np.sin(a))) + lathe([(.11, .64), (.08, .69), (0, .71)], 12, 'chrome').moved((0, .603 * np.cos(a), .603 * np.sin(a)))
    return m


def cap():
    c = lathe(akima(np.arange(7), [(.42, .38), (.41, .62), (.39, .80), (.355, .87), (.30, .885), (.27, .875), (.26, .86)], np.linspace(0, 6, 25)), 40, 'chrome') + lathe([(.26, .86), (0, .865)], 40, 'black')
    P = lambda pts, m: Mesh(A([(.872, y, z) for y, z in pts]), np.repeat([[1., 0, 0]], len(pts), 0), [tuple(range(len(pts)))[::1 if np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[1])) > 0 else -1]], [m])
    return c + P([(-.17, .10), (-.02, .02), (-.05, -.07), (-.19, .0)], 'red') + P([(.02, .02), (.17, .10), (.19, .0), (.05, -.07)], 'white')


def parts():
    """name -> Mesh, in place on the car."""
    out, base = {}, {'rim': rim(), 'lug_nuts': nuts(), 'center_cap': cap()}
    for end, y, x in (('front', 0, TREAD_F), ('rear', 24.892, TREAD_R)):
        for s, tail in ((1, ''), (-1, '_r')):
            at = A([s * x, y, HUB]); t = tire(s); v = t.V + at; low = v[:, 2] < 0; v[:, 0] += np.where(v[:, 2] < .5, np.sign(v[:, 0] - at[0]) * .05 * (1 - np.clip(v[:, 2], 0, .5) / .5), 0); v[low, 2] = 0; out[f'tire_{end}{tail}'] = Mesh(v, t.N, t.F, t.M)
            for n, m in base.items(): out[f'{n}_{end}{tail}'] = (m if s > 0 else m.mirror()).moved(at)
    return out
