"""The body, cut into the panels and trim of the car. Every function gives name -> Mesh for the left side or the middle; build.py mirrors the pairs."""
from geo import *
import shape as S
from art import Skin, text, shape, on_side

GAP, EDGE = .035, .16
xz, yz, xy = (lambda f: lambda p: f(p[:, [0, 2]])), (lambda f: lambda p: f(p[:, [1, 2]])), (lambda f: lambda p: f(p[:, [0, 1]]))
ws_y = curve([(x, y) for x, y, _ in S.WS_BASE])


def left(m):
    """Turns a surface to face the nose and the left, and keeps it level at the middle of the car."""
    m = m if (m.N * [1, -1, 0]).sum() > 0 else m.turned(); k = m.V[:, 0] < 1e-6; m.N[k, 0] = 0; m.N = unit(m.N); return m


def surfaces(ny=340, nk=80, low=40):
    T = S.upper(ny, nk); L = S.lower(T, low); U, Lo = grid(S.details(T), 'black'), grid(S.details(L), 'silver', flip=True)
    for m in (U, Lo): k = m.V[:, 0] < 1e-6; m.N[k, 0] = 0; m.N[:] = unit(m.N)
    return U, Lo


# ---- outlines, all for the left half
CABIN = xy(poly([(-3, 10.2)] + [(x, y - .06) for x, y, _ in S.WS_BASE] + [(x - .10, y) for x, y, _ in S.SILL[1:]] + [(6.86, 22.4), (6.62, 23.6)] + [(x - .05, y - .05) for x, y, _ in S.RG_BASE[::-1][1:]] + [(-3, 31.3)]))
HEADLIGHT = xy(rounded([(2.00, -7.40), (3.6, -6.58), (5.72, -6.16), (5.88, -8.40), (4.25, -9.17), (2.10, -9.66)], .32))
HOOD = xy(rounded([(-3, -4.88), (3.6, -4.88), (4.75, -4.72), (5.25, -4.15), (5.36, -3.0), (5.42, 3), (5.36, 7.5), (5.25, 11.05), (4.4, 10.62), (3.2, 10.22), (1.6, 9.92), (-3, 9.80)], .22))
FUEL = xy(poly([(-2, 31.72), (.88, 31.72), (.88, 32.72), (-2, 32.72)], .08))
GRILLE = xz(poly([(2.35, 4.66), (5.78, 4.66), (5.66, 4.0), (5.42, 3.56), (2.24, 3.42)], .09))
PLATE = xz(poly([(-2, 4.78), (1.22, 4.78), (1.16, 3.72), (-2, 3.72)], .06))
PLATE_R = xz(poly([(-2, 5.22), (1.72, 5.22), (1.72, 4.22), (-2, 4.22)], .08))
MARK_F, MARK_R = yz(poly([(-7.40, 4.90), (-6.18, 4.93), (-6.18, 4.48), (-7.36, 4.45)], .03)), yz(poly([(32.42, 5.24), (33.0, 5.23), (33.0, 4.80), (32.46, 4.81)], .03))
PAD_R = xz(poly([(2.18, 5.06), (4.86, 5.06), (4.76, 4.22), (2.18, 4.14)], .08))
LAMPS = [(3.02, 6.52), (4.66, 6.50)]
STRIPE_HOOD = [(2.74, -3.5), (2.70, -.35), (2.70, 2.86), (2.76, 6), (2.86, 9.0), (2.84, 9.45), (2.68, 9.70), (2.48, 9.62), (2.36, 9.2), (2.25, 6.26), (2.20, 3.17), (2.16, .3), (2.42, -1.6)]


def panels(U, L):
    """The painted panels."""
    out = {}; both = {'nose_cover', 'front_clip', 'hood', 'rear_clip', 'tail_cover', 'fuel_door'}
    U = U.split(S.arch)[0].split(CABIN)[0]; L = L.split(S.arch)[0]
    U = U.paint(lambda p: S.stripe(p) - .135, 'white').paint(lambda p: S.stripe(p) - .10, 'red').paint(S.stripe, 'silver')
    U = U.paint(xy(poly(STRIPE_HOOD, .03)), 'red', only={'black'}).paint(xy(poly(STRIPE_HOOD, -.03)), 'silver', only={'red', 'black'})
    L, rock = L.cut(lambda p: p[:, 2] - S.rocker(p[:, 1]) + 9 * ((p[:, 1] < 2) | (p[:, 1] > 23)), .03); body = (U + L).weld()
    nose = lambda p: S.cover_front(p); body, out['nose_cover'] = body.cut(nose, GAP); body, out['tail_cover'] = body.cut(S.cover_rear, GAP)
    front = lambda p: S.door_front(p[:, 2]) - p[:, 1]; rear = lambda p: p[:, 1] - S.door_rear(p[:, 2])
    behind, rest = body.cut(rear, GAP); fore, out['door'] = rest.cut(front, GAP)
    fore, out['headlight_door'] = fore.cut(HEADLIGHT, GAP); fore, out['hood'] = fore.cut(lambda p: HOOD(p) + 9 * (p[:, 2] < 6.9), GAP); behind, out['fuel_door'] = behind.cut(FUEL, .03)
    out['front_clip'], out['rear_clip'] = fore, behind
    n = out['nose_cover']; n = n.split(lambda p: np.where(p[:, 1] < -8, GRILLE(p), 9))[0]; out['nose_cover'] = n.split(lambda p: np.where(p[:, 1] < -9, PLATE(p), 9))[0]
    t = out['tail_cover']; t = t.split(lambda p: np.where(p[:, 1] > 35.5, PLATE_R(p), 9))[0]
    for x, z in LAMPS: t = t.split(lambda p: np.where(p[:, 1] > 34.4, np.hypot(p[:, 0] - x, (p[:, 2] - z) * 1.12) - .60, 9))[0]
    out['tail_cover'] = t
    ys = np.linspace(4.32, 20.78, 90); zt = S.rocker(ys); skin = Skin([L, rock]); X, _ = skin.at(np.stack([ys, zt - .06], 1)); lo = np.interp(ys, [4.3, 12.4, 20.8], [2.47, 2.45, 2.28])
    sec = [(0, 0, 'plastic'), (.10, .03, 'plastic'), (.13, .10, 'chrome'), (.09, .16, 'chrome'), (.03, .20, 'silver')]
    P = [np.stack([X + d, ys, zt - h], 1) for d, h, _ in sec] + [np.stack([X - .02 - .10 * f ** 1.5 + .05, ys, zt - .20 - (zt - .20 - lo) * f], 1) for f in np.linspace(.2, 1, 7)] + [np.stack([X - .6, ys, lo + .02], 1)]
    m = grid(np.stack(P, 1), 'silver', flip=True); n = len(P) - 1; m.M = [('plastic' if k % n < 1 else 'chrome' if k % n < 3 else 'silver') for k in range(len(m.F))]; out['rocker'] = m
    for k in out:
        if k in both: out[k] = out[k].both()
        if k != 'rocker': out[k] = out[k].hem(EDGE)
    return out


def inside():
    """Black surfaces behind the panels, the wheel houses and a plain floor. They keep the gaps and openings dark."""
    T = S.upper(130, 36); low = S.lower(T, 18); U, L = grid(S.details(T), 'inside'), grid(S.details(low), 'inside', flip=True).split(lambda p: np.maximum(np.abs(p[:, 1] - 7) - 1.6, np.abs(p[:, 2] - 4.4) - 1.2))[0]; pan = Mesh()
    for end, k in ((-4.7, -1), (31.0, 1)): e = low[(low[:, -1, 1] - end) * k > 0, -1]; g = grid([e, e * [1, 0, 1] + [0, end, 0]], 'inside'); pan = pan + g + g.turned()
    a = (U.split(S.arch)[0].split(CABIN)[0] + L.split(S.arch)[0]).lifted(-.20).split(lambda p: np.abs(p[:, 0]) + 1)[0].mat('inside').both(); w = Mesh()
    for y, z, r, _ in S.ARCH:
        g = np.linspace(-.18 * np.pi, 1.18 * np.pi, 40); far = np.where((y == 0) & (np.cos(g) > 0), 1.095, 1); P = [np.stack([g * 0 + x, y - (r + .02) * far * np.cos(g), z + (r + .02) * np.sin(g)], 1) for x in (7.9, 5.0)]; w = w + grid(P, 'inside') + grid([P[1], P[1] * [1, 0, 0] + [0, y, z]], 'inside')
        w = w + grid(P, 'inside').turned()
    w = w.split(lambda p: p[:, 2] - 3.05)[0]; w = w + w.mirror(); f = box((-7.0, 4.1, 2.38), (7.0, 20.6, 2.50), 'inside') + box((-4.9, -4.8, 3.0), (4.9, 4.2, 3.2), 'inside') + box((-4.9, 20.5, 3.3), (4.9, 31.1, 3.5), 'inside') + pan.both()
    return {'inner_body': a + w + f}


def glass():
    out = {}; n = 40
    b, t = along(S.WS_BASE, n), along(S.WS_TOP, n); v = np.linspace(0, 1, 18)[:, None, None]; P = b + (t - b) * v; bow = (4 * v * (1 - v)) * .22; P = P + bow * unit(A([0, -1, .65])); g = grid(P, 'glass', flip=True)
    k = g.V[:, 0] < 1e-6; g.N[k, 0] = 0; g.N = unit(g.N); out['windshield'] = g.both()
    # its frame: the pillar, and the strip along the top
    p = np.linspace(0, 1, 24)[:, None]; e = P[:, -1][np.clip((p[:, 0] * 17).round().astype(int), 0, 17)]; e = np.stack([np.interp(p[:, 0], np.linspace(0, 1, 18), P[:, -1, k]) for k in range(3)], 1)
    o = A(S.SILL[0]) + (A([4.80, 16.05, 11.50]) - A(S.SILL[0])) * p + 4 * p * (1 - p) * A([.10, 0, .10]); up = unit(A([.35, -.55, .75]))
    pil = grid([e - up * .02, e + up * .07 + (o - e) * .12, e + (o - e) * .55 + up * .10, o + up * .05, o - up * .16], 'black')
    yf = lambda x: np.interp(x, [q[0] for q in S.WS_TOP], [q[1] for q in S.WS_TOP]) + np.maximum(x - 4.62, 0) * .9
    zc, rail = curve([(0, 11.93), (.17, 12.10), (.37, 12.18), (.57, 12.19), (.8, 12.16), (1, 12.10)]), along(S.RAIL, 60); s = np.linspace(0, 1, 60); c = np.linspace(1, 0, 44); rows = []
    for i, q in enumerate(s): x = rail[i, 0] * c; rows.append(np.stack([x, yf(x) * (1 - q) + 21.40 * q, rail[i, 2] + (zc(q)[0] - rail[i, 2]) * (1 - c ** 2.7)], 1))
    roof = grid(rows, 'black'); k = roof.V[:, 0] < 1e-6; roof.N[k, 0] = 0; roof.N = unit(roof.N)
    inset = lambda p: np.minimum(np.minimum(p[:, 1] - yf(p[:, 0]) - .62, p[:, 0] - .55), 21.36 - p[:, 1])                                              # how far inside the roof panel
    pane = lambda p: np.minimum(inset(p), np.interp(p[:, 1], rail[:, 1], rail[:, 0]) - p[:, 0]); rest, top = roof.split(lambda p: inset(p) - .03)[0], roof.split(inset)[1]
    out['roof_panel'] = rest.paint(lambda p: .22 - pane(p), 'smoke').hem(.14, 'black') + tube(rail + [.03, 0, -.10], .085, 10, 'flatblack'); rest = top
    out['windshield_frame'] = (pil.turned() if pil.N[:, 0].mean() < 0 else pil).both() + rest.both().hem(.12)
    a, b = along(S.HOOP_F, 70), along(S.HOOP_R, 70); v = np.linspace(0, 1, 9)[:, None, None]; P = a + (b - a) * v; mid = unit(P[4] - A([0, 22.5, 8.0])); P = P + 4 * v * (1 - v) * .05 * mid; h = grid(P, 'black')
    h = h if (h.N * (h.V - A([0, 22.5, 9]))).sum(1).mean() > 0 else h.turned(); k = h.V[:, 0] < 1e-6; h.N[k, 0] = 0; h.N = unit(h.N); out['roof_hoop'] = h.both().hem(.2)
    # side window
    b, t = along(S.SILL, 40), along([tuple(A(q) + [-.05, -.02, -.10]) for q in S.RAIL], 40); v = np.linspace(0, 1, 14)[:, None, None]; P = b + (t - b) * v + 4 * v * (1 - v) * A([.16, 0, .05]); g = grid(P - A([.05, 0, .04]), 'glass'); g = g if g.N[:, 0].mean() > 0 else g.turned()
    out['door_glass'] = g + tube(b + [.03, 0, .0], .06, 8, 'flatblack')
    # rear window: wraps round to the sides
    e = along(S.RG_BASE[::-1], 200); q = np.linspace(0, 1, 34); at = np.searchsorted(np.linspace(0, 1, 200), q * .80); E = e[np.clip(at, 0, 199)]; C = np.stack([q * 0, np.interp(q, [0, 1], [22.86, 31.35]), curve([(0, 11.73), (.12, 11.42), (.285, 10.98), (.52, 10.28), (.76, 9.46), (1, 8.75)])(q)], 1)
    th = np.linspace(0, np.pi / 2, 44); rows = []
    for (xe, ye, ze), (_, yc, zc_), w in zip(E, C, q):
        n_ = 2.45 - .35 * w; x = xe * np.cos(th).clip(0) ** (2 / n_); f = np.sin(th) ** (2 / n_); rows.append(np.stack([x, yc + (ye - yc) * (x / xe) ** 2, ze + (zc_ - ze) * f], 1))
    g = grid(rows, 'glass'); g = g if g.N[:, 2].mean() > 0 else g.turned(); k = g.V[:, 0] < 1e-4; g.N[k, 0] = 0; g.N = unit(g.N); i = np.arange(len(g.F)); n1 = len(th) - 1; g.M = ['flatblack' if (j // n1 in (0, 32) or j % n1 < 2) else 'glass' for j in i]
    out['rear_window'] = g.both(); return out


def trim(U, L):
    out = {}; side = Skin([U, L]); top = Skin([U], 2); nose, tail = L.split(lambda p: -8 - p[:, 1])[0], L.split(lambda p: p[:, 1] - 34)[0]
    # front: grille with parking lamps, bumper guards, plate holder
    g = nose.split(GRILLE)[1]; bars = Mesh()
    for z in np.arange(3.50, 4.75, .165): bars = bars + g.split(lambda p: p[:, 2] - z)[0].split(lambda p: p[:, 2] - z - .05)[1].lifted(-.10).mat('plastic').hem(.10)
    out['grille'] = bars.both() + nose.split(PLATE)[1].lifted(-.14).mat('flatblack').both(); lamp = g.split(lambda p: 4.72 - p[:, 0])[1].split(lambda p: 5.66 - p[:, 0])[0].split(lambda p: p[:, 2] - 3.72)[0].split(lambda p: 4.56 - p[:, 2])[0]
    ribs = Mesh()
    for x in np.arange(4.74, 5.66, .085): ribs = ribs + lamp.split(lambda p: p[:, 0] - x)[0].split(lambda p: p[:, 0] - x - .045)[1].lifted(-.03)
    out['parking_lamp'] = lamp.lifted(-.055).mat('clear').hem(.05, 'plastic') + ribs.mat('clear')
    def guard(skin, x, w, z0, z1, d, sgn):
        z = np.linspace(z0, z1, 16); y = skin.at(np.stack([z * 0 + x, z], 1))[0]; pr = d * np.sqrt(np.clip(1 - np.abs(2 * (z - z0) / (z1 - z0) - 1) ** 4, 0, 1)); rows = []
        for k, h in ((-1, 0), (-1, .8), (-.72, 1), (.72, 1), (1, .8), (1, 0)): rows.append(np.stack([z * 0 + x + k * w, y + sgn * (pr * h) - sgn * .05 * (h == 0), z], 1))
        m = flat(grid(rows, 'plastic')); return m if (m.N[:, 1] * sgn).sum() > 0 else m.turned()
    out['bumper_guard'] = guard(Skin([nose], 1), 1.66, .27, 3.52, 5.02, .42, -1); out['bumper_guard_rear'] = tail.split(PAD_R)[1].lifted(.06).mat('plastic').hem(.08)
    out['plate_rear'] = (tail.split(PLATE_R)[1].lifted(-.16).mat('flatblack') + tail.split(PLATE_R)[0].split(lambda p: PLATE_R(p) - .15)[1].lifted(.07).hem(.09)).both()
    face = U.split(lambda p: p[:, 1] - 34.3)[0]
    for (x, z), n, c in zip(LAMPS, ('backup_lamp', 'tail_lamp'), ('clear', 'lampred')):
        rr = lambda p, r: np.hypot(p[:, 0] - x, (p[:, 2] - z) * 1.12) - r; d = face.split(lambda p: rr(p, .565))[1].lifted(-.10).mat('lampred').paint(lambda p: rr(p, .30), 'lampdark').paint(lambda p: rr(p, .26), c); out[n] = d + (face.split(lambda p: rr(p, .26))[1].lifted(-.16).mat('white') if c == 'clear' else Mesh()) + face.split(lambda p: rr(p, .60))[1].split(lambda p: rr(p, .555))[0].lifted(-.03).mat('flatblack').hem(.1)
    for n, f, m in (('side_marker', MARK_F, 'amber'), ('side_marker_rear', MARK_R, 'lampred')):
        q = L.split(f)[1]; out[n] = q.split(lambda p: f(p) + .07)[1].lifted(.045).mat(m) + q.split(lambda p: f(p) + .07)[0].lifted(.055).mat('plastic').hem(.09)
    # air dam under the nose, and the spats that lead it into the wheel openings
    T = [(0, -8.35, 3.15), (2.5, -8.20, 3.15), (4.0, -7.60, 3.12), (4.88, -7.02, 3.08)]; B = [(0, -8.95, 1.96), (1.5, -8.85, 1.97), (3.2, -8.28, 2.02), (4.88, -7.36, 2.08)]
    a, b = along(T, 40), along(B, 40); v = np.linspace(0, 1, 12)[:, None, None]; out['air_dam'] = left(grid(a + (b - a) * v + 4 * v * (1 - v) * A([0, .10, 0]), 'silver')).both().hem(.12)
    T = [(4.91, -7.00, 3.08), (5.90, -6.78, 3.12), (6.55, -6.44, 3.14), (7.24, -5.68, 3.84), (7.80, -4.99, 4.72), (8.16, -4.36, 5.22), (8.34, -3.74, 5.46)]; B = [(4.91, -7.34, 2.08), (5.80, -6.64, 2.10), (6.60, -5.90, 2.12), (7.25, -5.27, 2.14), (7.72, -4.82, 2.15)]
    a, b = along(T, 60), along(B, 60); w = np.linspace(0, 1, 60)[None, :, None]; v = np.linspace(0, 1, 26)[:, None, None]; P = a + (b - a) * v - 4 * v * (1 - v) * (A([.30, 0, 0]) * smooth(.05, .8, w) + A([0, .13, 0]) * w ** 3)
    q = P.reshape(-1, 3); X = side.at(q[:, 1:])[0] + .035; k = smooth(3.06, 3.3, q[:, 2]) * (q[:, 1] > -6.9); on = np.where(np.repeat(np.arange(26) == 0, 60), X, np.maximum(q[:, 0], X)); q[:, 0] += (on - q[:, 0]) * k      # it lies on the body
    out['wheel_spat'] = left(grid(fair(fair(P, 2, 0), 2, 1), 'silver')).hem(.12)
    # rear spoiler: front edge on the deck, lip, back
    st = [(0, (32.95, 8.34), (35.30, 8.62), (34.62, 7.47)), (1.6, (32.94, 8.34), (35.29, 8.62), (34.61, 7.46)), (3.2, (32.94, 8.29), (35.27, 8.61), (34.57, 7.43)), (4.7, (32.98, 8.18), (35.22, 8.58), (34.48, 7.37)), (5.65, (33.12, 8.02), (35.14, 8.50), (34.38, 7.20)), (6.10, (33.30, 7.82), (35.02, 8.34), (34.32, 7.02))]
    q = np.linspace(0, 6.10, 46); g = lambda k, j: akima([r[0] for r in st], [r[k][j] for r in st], q); fy, fz, ly, lz, by, bz = g(1, 0), g(1, 1), g(2, 0), g(2, 1), g(3, 0), g(3, 1); rows = []
    for t in np.linspace(0, 1, 12): rows.append(np.stack([q * (1 + .028 * (1 - t)), fy + (ly - fy) * t, fz + (lz - fz) * t - .13 * 4 * t * (1 - t) * .6 + .02], 1))
    up = grid(np.stack(rows, 1), 'black'); back = [np.stack([q, ly + .035, lz - .03], 1), np.stack([q, ly + .03, lz - .11], 1)] + [np.stack([q * (1 + .006 * t), ly + (by - ly) * t + .10 * 4 * t * (1 - t) * -.6, lz - .12 + (bz - lz + .12) * t], 1) for t in np.linspace(.12, 1, 8)]
    dn = grid(np.stack(back, 1), 'black'); up = up if up.N[:, 2].mean() > 0 else up.turned(); dn = dn if dn.N[:, 1].mean() > 0 else dn.turned(); lip = grid(np.stack([rows[-1], back[0]], 1), 'black'); lip = lip if lip.N[:, 1].mean() > 0 else lip.turned()
    end = np.vstack([[r[-1] for r in rows], [r[-1] for r in back]]); end = end + A([.0, 0, 0]); ec = end.mean(0) + A([.10, 0, 0]); ce = Mesh(np.vstack([end, ec]), np.repeat([[1., 0, 0]], len(end) + 1, 0), [(i, (i + 1) % len(end), len(end)) for i in range(len(end))], ['black'] * len(end)); ce = flat(ce); ce = ce if ce.N[:, 0].mean() > 0 else flat(Mesh(ce.V, ce.N, [f[::-1] for f in ce.F], ce.M))
    out['spoiler'] = (up + dn + lip + ce).both()
    # door mirror, handle, lock
    th, ph = np.linspace(0, np.pi, 22), np.linspace(0, 2 * np.pi, 33); c0 = A([7.66, 14.62, 9.13]); e = lambda v, n: np.sign(v) * np.abs(v) ** (2 / n)
    P = np.stack([c0 + np.stack([.62 * np.sin(t) ** .72 * e(np.cos(ph), 2.6), ph * 0 - .72 * np.cos(t) if t < np.pi / 2 else ph * 0 + .42 * min(1, (t - np.pi / 2) * 1.6), .41 * np.sin(t) ** .72 * e(np.sin(ph), 2.6)], 1) for t in th[:-6]]); m = grid(P, 'black'); m = m if (m.N * (m.V - c0)).sum() > 0 else m.turned()
    r = P[-1]; m = m + Mesh(np.vstack([c0 + (r - c0) * [.95, 1, .95] - [0, .05, 0]]), np.repeat([[0, 1., 0]], len(r), 0), [tuple(range(len(r) - 1))[::-1]], ['mirror']); m.F[-1] = m.F[-1] if np.cross(m.V[m.F[-1][8]] - m.V[m.F[-1][0]], m.V[m.F[-1][16]] - m.V[m.F[-1][8]])[1] > 0 else m.F[-1][::-1]
    out['mirror'] = m + tube([(7.28, 13.80, 8.22), (7.32, 13.95, 8.45), (7.42, 14.15, 8.70), (7.52, 14.35, 8.90)], [.36, .26, .20, .22], 16, 'black')
    q = np.linspace(0, 1, 14); a = np.stack([7.52 - .17 * q, 20.20 + 1.12 * q, 8.43 + .30 * q], 1); y = side.at(np.stack([a[:, 1], a[:, 2] - .10], 1)); base = np.stack([y[0], a[:, 1], a[:, 2] - .10], 1) + y[1] * .025
    m = grid([base, base + y[1] * .03 + [0, 0, .04], base + [-.10, 0, .19] + y[1] * .02, base + [-.12, 0, .21]], 'chrome'); m = m if m.N[:, 0].mean() > 0 else m.turned(); x, n = side.at([[20.72, 7.76]]); lock = lathe([(.13, 0), (.13, .03), (.10, .05), (.045, .05), (.04, .02), (0, .02)], 24, 'chrome').moved((x[0], 20.72, 7.76)); out['door_handle'], out['door_lock'] = m, lock
    out['exhaust_tip'] = tube([(4.6, 32.6, 3.42), (4.62, 33.2, 3.42), (4.66, 33.75, 3.36)], .24, 20, 'chrome', caps=False) + tube([(4.62, 33.0, 3.42), (4.66, 33.70, 3.36)], .20, 20, 'inside', caps=False).turned() + lathe([(.22, 0), (0, 0)], 20, 'inside', 'y').moved((4.62, 33.3, 3.41))
    z = top.at([[5.95, 30.55]]); out['antenna'] = lathe([(.16, 0), (.15, .05), (.08, .10), (.06, .16), (0, .17)], 20, 'chrome', 'z').moved((5.95, 30.55, z[0][0] - .01))
    # emblems: crossed flags on the nose, the fuel door and the front fenders
    def flags(k, metal='chrome'):
        return shape([(-.60 * k, .22 * k), (-.12 * k, .06 * k), (-.04 * k, -.06 * k), (-.12 * k, -.16 * k), (-.50 * k, .0)], 'red') + shape([(.60 * k, .22 * k), (.12 * k, .06 * k), (.04 * k, -.06 * k), (.12 * k, -.16 * k), (.50 * k, .0)], 'white') + shape([(-.03 * k, -.24 * k), (.03 * k, -.24 * k), (.10 * k, .06 * k), (.05 * k, .06 * k)], metal) + shape([(.03 * k, -.24 * k), (-.03 * k, -.24 * k), (-.10 * k, .06 * k), (-.05 * k, .06 * k)], metal)
    ring = lambda r, m, n=36: shape([(r * 1.25 * np.cos(t), r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)], m)
    put = lambda m, x, y: Mesh(m.V + A([x, y, 0]), m.N, m.F, m.M)
    out['emblem_nose'] = top.lay(put(ring(.40, 'chrome'), 0, -9.40), .035) + top.lay(put(ring(.335, 'black'), 0, -9.40), .047) + top.lay(put(Mesh(flags(.5).V * [1, -1, 1], flags(.5).N, flags(.5).F, flags(.5).M), 0, -9.42), .060)
    out['emblem_fuel_door'] = top.lay(put(ring(.32, 'chrome'), 0, 32.22), .035) + top.lay(put(ring(.265, 'black'), 0, 32.22), .047) + top.lay(put(flags(.40), 0, 32.22), .060)
    k = flags(.98); out['emblem_fender'] = side.lay(Mesh(k.V + A([7.42, 6.63, 0]), k.N, k.F, k.M), .025)
    t = text('corvette', .28, .012, width=2.15, track=1.05, font='michroma'); m = Mesh(np.stack([1.05 - t.V[:, 0], 6.46 + t.V[:, 1], t.V[:, 0] * 0], 1), t.N, t.F, ['chrome'] * len(t.F)); full = Skin([face + face.mirror()], 1); out['name_rear'] = full.lay(m, .025)
    return out


def decals(U, L, right):
    """The Limited Edition decals of the door and fenders."""
    skin = Skin([U, L]); lay = lambda m, y, z, c, h: on_side(skin, m.mat(c), y, z, right, h); big = dict(height=.80, slant=.20, width=8.55); m = Mesh()
    for grow, c, h in ((.060, 'red', .012), (.036, 'white', .022), (0, 'red', .032)): m = m + lay(text('OFFICIAL PACE CAR', grow=grow, **big), 10.95, 6.56, c, h)
    door = m + lay(text('62nd ANNUAL INDIANAPOLIS 500 MILE RACE', .27, slant=.12, width=7.85), 11.35, 6.09, 'white', .014) + lay(text('MAY 28, 1978', .24, slant=.2, width=2.25), 14.1, 5.28, 'flatblack', .014)
    fender = lay(text('Limited Edition', .19, slant=.2, width=1.95), 6.42, 6.10, 'silver', .014)
    wing = shape([(1.38 + .20 * np.cos(t), .40 + .38 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 28, endpoint=False)], 'silver')
    for s in (-1, 1):
        for i in range(4): a, b = 1.15 - .13 * i, .09 * i; f = [(1.38 + s * .23, .50 - b), (1.38 + s * (.30 + a), .70 - b * 1.5), (1.38 + s * (.26 + a * .82), .62 - b * 1.5), (1.38 + s * .23, .425 - b)]; wing = wing + shape(f if s < 0 else f[::-1], 'silver')
    wing.F = [f if np.cross(wing.V[f[1]] - wing.V[f[0]], wing.V[f[2]] - wing.V[f[1]])[2] > 0 else f[::-1] for f in wing.F]
    return {'decal_door': door, 'decal_fender': fender, 'decal_wing': lay(wing, 29.22, 6.42, 'steel', .014)}


def cabin():
    """Only what shows through the windows, as plain shapes. Not modeled on the real interior yet."""
    def pillow(c, r, tilt=0, n=3.2, mat='seat'):
        t, p = np.linspace(-np.pi / 2, np.pi / 2, 15), np.linspace(0, 2 * np.pi, 29); e = lambda v: np.sign(v) * np.abs(v) ** (2 / n); T_, P_ = np.meshgrid(t, p, indexing='ij'); V = np.stack([r[0] * e(np.cos(T_)) * e(np.cos(P_)), r[1] * e(np.cos(T_)) * e(np.sin(P_)), r[2] * e(np.sin(T_))], -1); a = np.radians(tilt); V = V @ A([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]).T
        m = grid(V + A(c), mat); return m if (m.N * (m.V - A(c))).sum() > 0 else m.turned()
    w = [(6.3, 11.4), (6.55, 14), (6.75, 21), (6.2, 23.8), (5.2, 27.8), (4.2, 30.3), (0, 31.0)]; a = along([(x, y, 8.45) for x, y in w], 40); wall = grid([a, a * [1, 1, 0] + [0, 0, 3.2]], 'cabin'); wall = wall + wall.turned()
    m = wall + wall.mirror() + box((-6.6, 10.6, 3.1), (6.6, 23.6, 3.3), 'cabin') + box((-6.2, 23.4, 3.2), (6.2, 23.8, 6.6), 'cabin') + box((-5.2, 23.6, 6.4), (5.2, 31.0, 6.6), 'cabin') + pillow((0, 12.3, 8.05), (6.1, 1.25, .62), 0, 4, 'cabin') + pillow((0, 16.6, 5.3), (1.05, 5.2, 1.0), 0, 5, 'cabin')
    for s in (-1, 1): m = m + pillow((s * 3.55, 17.6, 4.85), (1.95, 2.35, .75), 6) + pillow((s * 3.55, 20.35, 7.35), (1.85, .62, 2.75), -20) + pillow((s * 3.55, 20.15, 7.25), (1.25, .62, 2.1), -20, 3)
    t = np.linspace(0, 2 * np.pi, 49); c, a = A([3.55, 14.35, 8.12]), np.radians(68); ring = np.stack([1.86 * np.cos(t), 1.86 * np.sin(t) * np.cos(a), 1.86 * np.sin(t) * np.sin(a)], 1) + c
    return {'cabin': m + tube(ring, .13, 10, 'cabin', caps=False) + tube([c + [-1.8, 0, 0], c + [1.8, 0, 0]], .12, 8, 'steel') + tube([c, (3.55, 12.6, 7.55)], .28, 12, 'cabin')}
