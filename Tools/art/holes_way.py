"""Looks for gaps on the way from the Mason's gate up to the terrace: rays from everywhere the camera can be must end inside, in the hall or through the front door.
Like the game, a face seen from behind counts as open."""
import sys, numpy as np
sys.argv = sys.argv[:1]
import square as Q, hall as H
from square import *
from mathutils.bvhtree import BVHTree
V, F = [], []
def take():
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.name.startswith(('COL_', 'Lid', 'Decals', 'Growth', 'Water')): continue
        b = len(V); M = o.matrix_world; V.extend([M @ v.co for v in o.data.vertices]); F.extend([[i + b for i in p.vertices] for p in o.data.polygons])
def main():
    reset(); [material(n, emit=e) for n, e in (('lamp', (.75, .95, .88)), ('lamp_warm', (1, .70, .36)))]; material('col'); Q.way(); Q.terrace()
    # the hall's own passage, as hall.py builds it
    for s, at in (((.4, 4.4, 7), (2.3, 0, 2.6)), ((.4, 4.4, 7), (-2.3, 0, 2.6)), ((5, 4.4, .4), (0, 0, 6.2)), ((5, 4.4, .4), (0, 0, -.22))): stone(s, np.array(at) + [0, H.WALL + 2.35, 0], 'limestone_wall', bev=0)
    bpy.context.view_layer.update(); take()
    T_ = BVHTree.FromPolygons(V, F); n = 2200; k = np.arange(n) + .5; ph = np.arccos(1 - 2 * k / n); th = np.pi * (1 + 5 ** .5) * k; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    lev = lambda y: T * min(max((y - (WY1 - 8)) / 8, 0), 1); at = [(x, y, lev(y) + z) for y in np.linspace(12.5, 32.3, 16) for x in ((-1.5, 0, 1.5) if y < WY1 + .2 else (-3.2, 0, 3.2)) for z in (.5, 1.5, 2.6)]
    found = {}
    for p in at:
        for d in D:
            e = Vector(ROT @ np.array(p, float)); v = Vector(ROT @ d); far = 0
            for _ in range(24):
                h, nn, i, l = T_.ray_cast(e, v)
                if h is None: far = 99; break
                far += l + .002
                if nn.dot(v) < 0: break
                e = h + v * .002
            # out through the front door, or back into the hall: fine
            if d[1] > 0:
                s = (FY + .3 - p[1]) / d[1]; q = np.array(p) + d * s
                if s < far and abs(q[0]) < 1.9 and T - .2 < q[2] < T + 3.9: continue
            if d[1] < 0:
                s = (12.4 - p[1]) / d[1]; q = np.array(p) + d * s
                if s < far + .1 and abs(q[0]) < 2.6 and -1 < q[2] < 6.5: continue
            q = np.array(p) + d * min(far, 60)
            if far > 90 or q[1] > FY + 1.2 or abs(q[0]) > 5.9 or q[2] > T + 6.5 or (q[1] < WY1 - .4 and q[2] > (6.6 if q[1] < 17 else lev(q[1]) + 5.6)): found.setdefault(tuple(np.round(p, 1)), []).append((d.round(2), round(far, 1)))
    print('open rays', sum(map(len, found.values())), 'from', len(found), 'of', len(at), 'places')
    for p, l in sorted(found.items(), key=lambda x: -len(x[1]))[:30]: print(tuple(map(float, p)), len(l), [(list(map(float, a)), float(f)) for a, f in l[:3]])
main()
