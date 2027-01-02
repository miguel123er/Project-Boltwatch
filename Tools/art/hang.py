"""Looks for what Miguel found in 0.8: things that hang in the air, and pictures with nothing behind them.
1. Every separate piece must touch another one, and the chain must end at a wall or the ground.
2. Every sign, poster, emblem and decal needs a surface close behind it.
3. Every shut door must fill its opening from both sides.
Run: python hang.py [Hall|Lab|Square ...]      needs embreex"""
import bpy, sys, os, numpy as np
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Game', 'Assets', 'Art', 'World'); A = os.environ.get('WORLD', A); which = sys.argv[1:] or ['Hall', 'Lab', 'Square', 'Heights']; sys.argv = sys.argv[:1]; rng = np.random.default_rng(int(os.environ.get('SEED', 1)))
FREE = ('ivy', 'fern', 'leaves', 'palm', 'bunting', 'banner', 'moss')      # plants and cloth are checked by vines.py
PICTURE = ('sign_', 'emblem', 'poster', 'drawings', 'chalkboard')
T, comp, mat, own = [], [], [], []; n0 = 0; names = []; mats = []
for f in which:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(A, f + '.fbx'))
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith(('COL_', 'Lid', 'Rubble', 'Water', 'PROP_')): continue
        m = o.data; m.calc_loop_triangles(); n = len(m.loop_triangles); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); v = (v @ M[:3, :3].T + M[:3, 3]) * [-1, -1, 1]; t = np.empty(n * 3, int); m.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); mi = np.empty(n, int); m.loop_triangles.foreach_get('material_index', mi)
        keep = np.array([not k.name.startswith(FREE) if k else True for k in m.materials] or [True])[mi]; _, same = np.unique(np.round(v, 3), axis=0, return_inverse=True); same = same.ravel(); e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]]]); e = np.concatenate([e, np.stack([np.arange(len(v)), np.unique(same, return_index=True)[1][same]], 1)]); _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))), directed=False)
        names.append(o.name); k0 = len(mats); mats += [k.name.split('.')[0] if k else '' for k in m.materials] or ['']; T.append(v[t][keep]); comp.append(lab[t[:, 0]][keep] + n0); mat.append(mi[keep] + k0); own.append(np.full(keep.sum(), len(names) - 1)); n0 += lab.max() + 1
T, comp, mat, own = map(np.concatenate, (T, comp, mat, own)); _, comp = np.unique(comp, return_inverse=True); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); area = np.linalg.norm(N, axis=1) / 2; N /= np.maximum(2 * area[:, None], 1e-12); K = comp.max() + 1; scene = rtcs.EmbreeScene(); mesh = TriangleMesh(scene, T.astype(np.float32)); print(len(T), 'triangles,', K, 'pieces')
def cast(o, d, far):
    r = scene.run(o.astype(np.float32), d.astype(np.float32), output=1); return np.where(r['primID'] >= 0, r['tfar'], 1e9), r['primID']
decal = np.array(['decal' in k for k in mats])[mat]; order = np.argsort(comp, kind='stable'); start = np.searchsorted(comp[order], np.arange(K)); stop = np.append(start[1:], len(comp)); link = []
# rays from points spread over each piece, in all directions: a near hit on another piece is contact; the back of a face seen from inside means it is stuck in something
P, Q = [], []
for c in range(K):
    i = order[start[c]:stop[c]]; w = area[i] + 1e-9; k = min(160, 12 + len(i) // 3); s = rng.choice(i, k, p=w / w.sum()); b = rng.dirichlet((.35, .35, .35), k); P.append((T[s] * b[:, :, None]).sum(1)); Q.append(np.full(k, c))
P, Q = np.concatenate(P), np.concatenate(Q); D = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1.]]); D = np.concatenate([D, rng.normal(size=(6, 3))]); D /= np.linalg.norm(D, axis=1)[:, None]
for d in D:
    o, q, gone = P - d * .006, Q.copy(), np.zeros(len(P))      # a little behind the face, so that one lying flat on another counts
    for _ in range(6):
        t, h = cast(o + d * 1e-4, np.tile(d, (len(o), 1)), 9); far = gone + t - .006; other = (h >= 0) & (comp[h] != q); near = other & (far < .03); inside = other & (far < 1.2) & ((N[h] * d).sum(1) > .05); ok = near | inside; link.append(np.stack([q[ok], comp[h[ok]]], 1)); more = (h >= 0) & ~ok & (far < .03 + .0) | (h >= 0) & (comp[h] == q) & (far < 1.0)
        if not more.any(): break
        o, q, gone = o[more] + d * (t[more, None] + 2e-4), q[more], far[more] + 2e-4
link = np.concatenate(link); _, group = connected_components(coo_matrix((np.ones(len(link)), (link[:, 0], link[:, 1])), (K, K)), directed=False); size = np.bincount(group); main = np.bincount(group[comp], area).argmax(); print('groups', len(size))
lo = np.full((K, 3), 1e9); hi = np.full((K, 3), -1e9)
for k in range(3): np.minimum.at(lo, comp, T[:, k]); np.maximum.at(hi, comp, T[:, k])
isdecal = np.zeros(K, bool); isdecal[comp[decal]] = True; bad = []
for g in np.where(size > 0)[0]:
    c = np.where(group == g)[0]
    if g == main or isdecal[c].all(): continue
    a, b = lo[c].min(0), hi[c].max(0)
    if (b - a).max() > 30: continue
    i = np.isin(comp, c); bad.append((float((b - a).max()), len(c), ' '.join('%.2f' % q for q in (a + b) / 2), ' x '.join('%.2f' % q for q in b - a), names[np.bincount(own[i]).argmax()], sorted({mats[j] for j in np.unique(mat[i])})[:5]))
print(len(bad), 'in the air'); [print('  %.2f m, %d pieces at %s size %s in %s %s' % q) for q in sorted(bad, reverse=True)[:int(os.environ.get('TOP', 60))]]
# pictures without a back
pic = np.array([k.startswith(PICTURE) or 'decal' in k for k in mats])[mat]; i = np.where(pic)[0]; miss = []
for b in ((.34, .33, .33), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)):
    o = (T[i] * np.array(b)[None, :, None]).sum(1); d = -N[i]; t, h = cast(o + d * 1e-4, d, 1); miss.append(t > np.where(decal[i], .09, .05))
miss = np.array(miss).sum(0); w = np.where(miss >= 2)[0]; print(len(w), 'picture triangles without a back'); seen = set()
for k in w:
    c = tuple(np.round(T[i[k]].mean(0) * 2) / 2); key = (mats[mat[i[k]]], c)
    if key not in seen: seen.add(key); print('  ', key, 'facing', np.round(N[i[k]], 1))
# doors: seen through their opening from both sides
for n, c, d in (('Gate', (0, 12.2), (0, 1)), ('Entrance', (0, -12.2), (0, 1))):
    if 'Hall' not in which: break
    x, z = np.meshgrid(np.linspace(-1.35, 1.35, 28), np.linspace(.1, 5.5, 50)); x, z = x.ravel(), z.ravel(); ok = (z < 3) | (np.abs(x) < np.interp(z, [3, 4, 5, 5.6], [1.4, 1.2, .6, 0])); x, z = x[ok], z[ok]
    for s in (-1, 1):
        o = np.stack([c[0] + x, np.full(len(x), c[1] + s * .6), z], 1); t, h = cast(o, np.tile([0, -s, 0.], (len(x), 1)), 3); good = (t < .75) & ((N[h] * [0, -s, 0]).sum(1) < 0); print(n, 'from the', 'north' if s > 0 else 'south', 'open at', (~good).sum(), 'of', len(x), [(round(a, 2), round(b, 2)) for a, b in zip(x[~good], z[~good])][:6])
