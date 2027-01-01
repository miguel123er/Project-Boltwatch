"""Looks for gaps in the lab: sends rays from everywhere the camera can be and lists the ones that reach nothing.
Like the game, a face seen from behind counts as open."""
import sys, numpy as np
sys.argv = sys.argv[:1]
import lab; from lab import *
from mathutils.bvhtree import BVHTree
reset(); [material(n, emit=e) for n, e in (('lamp', (.75, .95, .88)), ('lamp_warm', (1, .70, .36)))]; objs, _ = build()
V, F = [], []
for o in objs:
    if o.name.startswith(('COL_', 'Lid', 'Decals', 'Growth')): continue
    b = len(V); M = o.matrix_world; V += [M @ v.co for v in o.data.vertices]; F += [[i + b for i in p.vertices] for p in o.data.polygons]
T = BVHTree.FromPolygons(V, F); k = np.arange(2600) + .5; ph = np.arccos(1 - 2 * k / 2600); th = np.pi * (1 + 5 ** .5) * k; D = [Vector(ROT @ np.array([np.cos(a) * np.sin(p), np.sin(a) * np.sin(p), np.cos(p)])) for a, p in zip(th, ph)]
at = [(x, y, z) for (x0, x1, y0, y1) in ((-18, -11, -57, -51), (-9.4, -6.4, -54.6, -53.3), (-4.2, 4.2, -57, -38), (6.6, 10.4, -51.6, -47.6), (-3.2, 3.2, -35.2, -29.4)) for x in np.linspace(x0, x1, 4) for y in np.linspace(y0, y1, 5) for z in (1.2, 2.3)] + [(x, y, z + max(0, min((y + 27.5) / 10.9, 1)) * 5.4) for x in (-1.2, 0, 1.2) for y in np.linspace(-27.2, -17.2, 9) for z in (1.4, 2.3)]
found = {}
for p in at:
    e = Vector(ROT @ P3(*p))
    for d in D:
        q = e; far = 0
        for _ in range(24):
            h, n, i, l = T.ray_cast(q, d)
            if h is None: break
            far += l
            if n.dot(d) < 0: break
            q = h + d * .002
        else: continue
        if h is None and _ != 23:
            a = ROT.T @ np.array(d); o = np.array(p) + a * (far if far else 1); w = np.array(p)
            if a[1] > 0 and w[1] > -29.5 and abs(a[0]) < .5: continue          # up the stairs into the hall
            m = (-16.7 - w[1]) / a[1] if a[1] > .01 else 99
            if 0 <= m < 30 and abs(w[0] + a[0] * m) < 1.8: continue           # the hall's own passage starts there
            found.setdefault(tuple(np.round(p, 1)), []).append((np.round(a, 2), round(far, 2)))
print('open rays', sum(map(len, found.values())), 'from', len(found), 'of', len(at), 'places')
for p, l in sorted(found.items(), key=lambda x: -len(x[1]))[:25]: print(tuple(float(v) for v in p), len(l), [(list(map(float, a)), float(f)) for a, f in l[:3]])
