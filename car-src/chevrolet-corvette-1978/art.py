"""Letters and emblems as flat shapes, and how they are laid on the body."""
import os, bpy, numpy as np
from mathutils.kdtree import KDTree
from geo import *

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../fonts')


def text(s, height, grow=0, slant=0, width=None, track=1, font='anton'):
    """Flat letters from (0, 0), `height` tall. `grow` makes them thicker, for outlines."""
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.font = bpy.data.fonts.load(f'{FONT}/{font}.ttf', check_existing=True); c.fill_mode = 'FRONT'; c.resolution_u = 3; c.space_character = track; c.size = 1
    o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); V = A([v.co[:] for v in o.to_mesh().vertices]); o.to_mesh_clear()
    lo, k = V.min(0), height / np.ptp(V[:, 1]); c.offset = grow / k; bpy.context.view_layer.update()
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W, F = A([v.co[:] for v in e.vertices]), [tuple(p.vertices) for p in e.polygons]; o.to_mesh_clear(); bpy.data.objects.remove(o)
    kx = k if width is None else width / np.ptp(V[:, 0]); P = np.stack([(W[:, 0] - lo[0]) * kx, (W[:, 1] - lo[1]) * k, W[:, 0] * 0], 1); P[:, 0] += slant * P[:, 1]
    return Mesh(P, P * 0 + [0, 0, 1], F, ['white'] * len(F))


def shape(points, mat):
    P = A([(x, y, 0) for x, y in points]); x, y = P[:, 0], P[:, 1]; left = (x * np.roll(y, -1) - np.roll(x, -1) * y).sum() > 0
    return Mesh(P, P * 0 + [0, 0, 1], [tuple(range(len(P)))[::1 if left else -1]], [mat])


class Skin:
    """The side of the car as x over (y, z), or its top as z over (x, y)."""
    def __init__(s, meshes, axis=0):
        s.axis, s.o = axis, [i for i in range(3) if i != axis]; V, N = np.vstack([m.V for m in meshes]), np.vstack([m.N for m in meshes]); k = np.abs(N[:, axis]) > .25; s.V, s.N = V[k], N[k]
        s.t = KDTree(len(s.V))
        for i, v in enumerate(s.V): s.t.insert((v[s.o[0]], v[s.o[1]], 0), i)
        s.t.balance()

    def at(s, P):
        P = A(P); X, N = np.zeros(len(P)), np.zeros((len(P), 3))
        for j, p in enumerate(P):
            w = 0
            for _, i, d in s.t.find_n((p[0], p[1], 0), 4):
                n, v = s.N[i], s.V[i]; x = v[s.axis] - (n[s.o[0]] * (p[0] - v[s.o[0]]) + n[s.o[1]] * (p[1] - v[s.o[1]])) / n[s.axis]; q = 1 / (d + .01); X[j] += q * x; N[j] += q * n; w += q
            X[j] /= w
        return X, unit(N)

    def lay(s, m, lift, step=.45):
        """Lays a flat mesh, given over the two other axes, on the surface."""
        for k in (0, 1):
            for c in np.arange(np.floor(m.V[:, k].min() / step) + 1, np.ceil(m.V[:, k].max() / step)) * step: a, b = m.split(lambda p: p[:, k] - c); m = a + b
        X, N = s.at(m.V[:, :2]); V = np.zeros_like(m.V); V[:, s.axis] = X; V[:, s.o[0]], V[:, s.o[1]] = m.V[:, 0], m.V[:, 1]; out = Mesh(V + N * lift, N, m.F, m.M)
        f = out.F[0]; return Mesh(out.V, out.N, [f[::-1] for f in out.F], out.M) if np.dot(np.cross(out.V[f[1]] - out.V[f[0]], out.V[f[2]] - out.V[f[1]]), out.N[f[0]]) < 0 else out


def on_side(skin, m, y, z, right=False, lift=.012):
    """Puts flat art on the left side with its corner at y, z. For the right side it runs the other way, so that it reads."""
    if not right: P = np.stack([y + m.V[:, 0], z + m.V[:, 1], m.V[:, 0] * 0], 1); return skin.lay(Mesh(P, m.N, m.F, m.M), lift)
    w = m.V[:, 0].max(); P = np.stack([y + w - m.V[:, 0], z + m.V[:, 1], m.V[:, 0] * 0], 1); return skin.lay(Mesh(P, m.N, [f[::-1] for f in m.F], m.M), lift).mirror()
