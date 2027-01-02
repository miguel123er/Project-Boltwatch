"""Lists what is drawn but not solid. Rays at knee and chest height, from every place the hero can stand, go out to the sides; where a drawn thing stops one well before a collider does, the hero would walk into it.
Plants, cloth, decals, cables and things too low to matter don't count. Run: python soft.py lab|square|docks|heights [ground.txt]"""
import sys, numpy as np
which = sys.argv[1]; WALK = sys.argv[2] if len(sys.argv) > 2 else None; sys.argv = sys.argv[:1]
if which == 'lab':
    import lab as Q; from lab import *
elif which == 'heights':
    import heights as Q; from heights import *
elif which == 'docks':
    from harbor import *; import harbor as Q
else:
    import square as Q; from square import *
from mathutils.bvhtree import BVHTree
reset(); [material(n, emit=e) for n, e in (('lamp', (.75, .95, .88)), ('lamp_warm', (1, .70, .36)))]; Q.build()
SOFT = ('fern', 'ivy', 'leaves', 'palm', 'moss', 'banner', 'bunting', 'rag', 'decal', 'pupil', 'paper')
V, F, C, D = [], [], [], []
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o.name.startswith(('Lid', 'Decals', 'Growth', 'Water', 'PROP_')): continue
    M = o.matrix_world
    if o.name.startswith('COL_cam'): continue      # only stops the camera
    if o.name.startswith('COL_'): b = len(C); C.extend([M @ v.co for v in o.data.vertices]); D.extend([[i + b for i in p.vertices] for p in o.data.polygons]); continue
    mats = [m.name if m else '' for m in o.data.materials]; b = len(V); V.extend([M @ v.co for v in o.data.vertices]); F.extend([[i + b for i in p.vertices] for p in o.data.polygons if not mats[p.material_index].startswith(SOFT)])
T_, K = BVHTree.FromPolygons(V, F), BVHTree.FromPolygons(C, D); up = Vector((0, 0, 1)); found = {}
W = lambda p: Vector(ROT @ np.array(p, float)); n = 0
for r in Q.info['rooms']:
    if r['name'] in ('City', 'Harbor', 'Sea'): continue
    lo, hi = r['lo'], r['hi']
    for x in np.arange(lo[0] + .3, hi[0], .45):
        for y in np.arange(lo[1] + .3, hi[1], .45):
            # every floor at this spot with room for a body above it
            z = min(hi[2], 6.2 if which != 'lab' else lo[2] + 9.5); feet = []
            for _ in range(8):
                h, nn, _i, l = K.ray_cast(W((x, y, z)), -up)
                if h is None: break
                z = h.z
                t = K.ray_cast(h + up * .05, up)
                if nn.z > .6 and (t[0] is None or t[3] > 1.7 and t[1].z < 0): feet.append(z)      # a top seen from below means: inside something solid
                z -= .05
            for z in feet[-1:] if which == 'lab' else feet:
                e0 = W((x, y, z)); near = K.find_nearest(e0 + up * .9)
                if near[0] is not None and near[3] < .30: continue
                n += 1
                for hgt in (.3, .6, .88, 1.2):
                    e = e0 + up * hgt
                    for a in range(0, 360, 12):
                        d = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0)); v = T_.ray_cast(e, d, 1.4)
                        if v[0] is None: continue
                        c = K.ray_cast(e, d, v[3] + .05); m = K.find_nearest(v[0])
                        if c[0] is None and m[3] > .18: q = ROT.T @ np.array(v[0]); found.setdefault(tuple(np.round(q * 2).astype(int)), []).append((q, hgt))
if WALK:      # only what a hero can really get to (ground.txt from check part 21)
    at = np.loadtxt(WALK); found = {k: v for k, v in found.items() if (np.hypot(at[:, 0] - v[0][0][0], at[:, 1] - v[0][0][1]) + 2 * np.maximum(0, abs(at[:, 2] + .7 - v[0][0][2]) - 1) < 1.5).any()}
print('places', n, 'spots drawn but not solid', len(found))
from collections import defaultdict
G = defaultdict(list); [G[(k[0] // 2, k[1] // 2)].extend(v) for k, v in found.items()]
for k, v in sorted(G.items(), key=lambda q: -len(q[1]))[:110]: m = np.mean([q for q, _ in v], axis=0); print([round(float(t), 2) for t in m], len(v), 'heights', sorted({h for _, h in v}))
