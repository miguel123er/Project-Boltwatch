"""Checks every small thing that breaks: does it stand on something, and is it clear of everything solid? Run: python place.py lab|square|docks|heights"""
import sys, numpy as np
which = sys.argv[1]; sys.argv = sys.argv[:1]
if which == 'lab':
    import lab as Q; from lab import *
elif which == 'heights':
    import heights as Q; from heights import *
elif which == 'docks':
    from harbor import *; import harbor as Q
else:
    import square as Q; from square import *
import props as PP
reset(); [material(n, emit=e) for n, e in (('lamp', (.75, .95, .88)), ('lamp_warm', (1, .70, .36)))]; Q.build(); hull = []
for o in bpy.data.objects:
    if not o.name.startswith('COL_') or o.name.startswith('COL_cam'): continue
    M = o.matrix_world; P = np.array([list(M @ v.co) for v in o.data.vertices]) @ ROT; N = []
    c = P.mean(0)
    for f in o.data.polygons:
        q = P[list(f.vertices)]; n = np.cross(q[1] - q[0], q[2] - q[1]); l = np.linalg.norm(n)
        if l < 1e-9: continue
        n /= l; d = n @ q[0]; n, d = (n, d) if n @ c < d else (-n, -d); N.append((*n, d))
    hull.append((o.name, P.min(0), P.max(0), np.array(N)))
size = {}
for k in {p['kind'] for p in Q.info['props']}: me = PP.whole(k); v = np.array([list(x.co) for x in me.vertices]) @ ROT; size[k] = (v.min(0), v.max(0))
bad = 0
for p in Q.info['props']:
    lo, hi = size[p['kind']]; f, u = np.array(p['fwd']), np.array(p['up']); r = np.cross(f, u); R = np.column_stack([r, f, u]) * p['scale']; at = np.array(p['at']); g = np.array([(x, y, z) for x in (.15, .5, .85) for y in (.15, .5, .85) for z in (.15, .5, .85)]); W = (lo + g * (hi - lo)) @ R.T + at
    hit = {}
    for n, a, b, N in hull:
        if (W.max(0) < a).any() or (W.min(0) > b).any(): continue
        k = ((W @ N[:, :3].T - N[:, 3]) < -.012).all(1).sum()
        if k: hit[n] = int(k)
    under = False; foot = at + u * .05
    for z in np.linspace(.02, .30, 15):
        q = at - np.array([0, 0, z - .03])
        if any((q >= a - .001).all() and (q <= b + .001).all() and (q @ N[:, :3].T - N[:, 3] < .001).all() for n, a, b, N in hull): under = True; break
    if not under:
        for o in Q.info['props']:
            d = np.array(o['at']) - at
            if o is not p and np.hypot(d[0], d[1]) < .42 and -1.0 < d[2] < .02: under = True; break
    if hit or not under: bad += 1; print('CHECK', p['room'], p['kind'], [round(x, 2) for x in p['at']], 'inside ' + ', '.join(f'{n} {k}/27' for n, k in hit.items()) if hit else '', '' if under else 'on nothing')
print('CHECKED', len(Q.info['props']), 'things,', bad, 'to look at')
