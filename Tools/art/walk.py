"""Walks the whole map the way the hero could, on the colliders alone: where can they get to, where could they fall out of it, and which place has no way back?
Run after the exports: python walk.py [from x y z] [key=val ...]   e.g. python walk.py -46 41 1.6 open=COL_harborgate,COL_quaygate    Writes ground.txt (x y z) for soft.py."""
import bpy, os, sys, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import deque
args = [a for a in sys.argv[1:] if '=' not in a]; kw = dict(a.split('=') for a in sys.argv[1:] if '=' in a); start = tuple(map(float, args[:3])) if len(args) >= 3 else (-46, 41, 1.6); gone = tuple(kw.get('open', '').split(',')) if kw.get('open') else ()
bpy.ops.wm.read_factory_settings(use_empty=True); W = os.environ.get('WORLD', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Game/Assets/Art/World')); C, D = [], []
for f in kw.get('maps', 'Square,Docks').split(','): bpy.ops.import_scene.fbx(filepath=os.path.join(W, f + '.fbx'))
for o in bpy.data.objects:
    if o.type != 'MESH' or not o.name.startswith('COL_') or o.name.startswith('COL_cam') or gone and o.name.startswith(gone): continue
    b = len(C); C += [o.matrix_world @ v.co for v in o.data.vertices]; D += [[i + b for i in p.vertices] for p in o.data.polygons]
T = BVHTree.FromPolygons(C, D); w = lambda x, y, z: Vector((-x, -y, z)); dn, up = Vector((0, 0, -1)), Vector((0, 0, 1)); G, R, UP, O = .25, .30, .46, .07      # O: off the round numbers, where the seams between two floors lie
def floor(x, y, z):
    h = T.ray_cast(w(x, y, z + UP), dn, 30); return None if h[0] is None else 99 if h[1].z < .5 else h[0].z      # 99: too steep to stand on
def room(x, y, z):      # the body fits: nothing nearer than its radius at the knee, the belly and the head
    return all((lambda n: n[0] is None or n[3] >= R)(T.find_nearest(w(x, y, z + k))) for k in (UP + R - .1, 1.0, 1.35)) and T.ray_cast(w(x, y, z + .5), up, 1.2)[0] is None
def go(a, b):
    (x, y, z), (u, v, _) = a, b
    for k in (.6, 1.0, 1.4):
        p, q = w(x, y, z + k), w(u, v, z + k); d = q - p
        if T.ray_cast(p, d.normalized(), d.length)[0] is not None: return False
    return True
key = lambda x, y, z: (round(x / G), round(y / G), round(z / .4)); s = (start[0], start[1], floor(*start)); seen = {key(*s): s}; todo = deque([s]); out = []; jumps = []; edges = {}
while todo:
    a = todo.popleft()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        x, y = (round((a[0] - O) / G) + dx) * G + O, (round((a[1] - O) / G) + dy) * G + O
        if not go(a, (x, y, 0)): continue
        z = floor(x, y, a[2])
        if z is None or z < a[2] - 6: out.append((a, (x, y))); continue
        if z > 90 or not room(x, y, z) and a[2] - z < .5: continue
        if a[2] - z > .5 and not room(x, y, z):      # over an edge: the body comes down a little further out
            for m in (1, 2):
                X, Y = x + dx * G * m, y + dy * G * m; Z = floor(X, Y, z)
                if Z is not None and abs(Z - z) < .5 and room(X, Y, Z): x, y, z = X, Y, Z; break
            else: continue
        b = (x, y, z); k = key(*b); edges.setdefault(k, set()).add(key(*a))
        if a[2] - z > .6: jumps.append((a, b))
        if k not in seen: seen[k] = b; todo.append(b)
P = np.array(list(seen.values())); print('places', len(P), 'from', P.min(0).round(1).tolist(), 'to', P.max(0).round(1).tolist()); np.savetxt(kw.get('ground', 'ground.txt'), P, fmt='%.2f')
def few(l, n=14):
    s = []
    for a in l:
        if all(np.hypot(a[0][0] - q[0][0], a[0][1] - q[0][1]) > 1.5 for q in s): s.append(a)
    return s[:n]
print('falls out of the world at', len(out)); [print('  ', np.round(a, 2).tolist(), '->', b) for a, b in few(out)]
print('drops', len(jumps)); [print('  ', np.round(a, 2).tolist(), '->', np.round(b, 2).tolist()) for a, b in few(jumps, 30)]
back = {key(*s)}; todo = deque(back)      # who can come home to the start
while todo:
    for q in edges.get(todo.popleft(), ()):
        if q not in back: back.add(q); todo.append(q)
lost = [(seen[k], 0) for k in seen if k not in back]; print('no way back from', len(lost)); [print('  ', np.round(a, 2).tolist()) for a, _ in few(lost)]
for n in kw.get('reach', '').split(';'):
    if n: x, y, z = map(float, n.split(',')); d = np.linalg.norm(P - [x, y, z], axis=1).min(); print('reach', n, 'yes' if d < .8 else f'NO, {d:.1f} m short')
