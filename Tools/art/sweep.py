"""Walks over the exported map the way the hero can, looks round from there through the game's camera, and lists what a player must never see: holes to the outside, rooms the game hides although they are in view, and something big between the camera and the hero.
The same as check part 21 in the game, but without Unity. Run: python sweep.py [zoom ...]      needs embreex"""
import bpy, sys, re, json, os, numpy as np
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Game', 'Assets'); W = os.path.join(A, 'Art', 'World')
CUT = ('ivy', 'fern', 'leaves', 'palm', 'bunting', 'banner', 'emblem'); D, DR, DW, C, CC, rooms = [], [], [], [], [], []; WALLS = ('limestone', 'flagstone', 'wall_core', 'plaster', 'setts', 'mural')      # these never fade in front of the lens
MAPS = [f for f in ('Hall', 'Lab', 'Square', 'Docks', 'Heights') if os.path.exists(os.path.join(W, f + '.fbx'))]
for f in MAPS[1:]: rooms += json.load(open(os.path.join(W, f + '.json')))['rooms']
rooms.append(dict(name='Hall', lo=[-13, -12.1, -1.5], hi=[13, 12.1, 20])); name = [r['name'] for r in rooms]; LO, HI = np.array([r['lo'] for r in rooms]), np.array([r['hi'] for r in rooms])
src = open(os.path.join(A, 'Editor', 'Build.cs')).read(); OUT = ['Way', 'Terrace', 'Arcade', 'Tram', 'Square', 'Harbor', 'City', 'Quay', 'Steps', 'Shed', 'Pier', 'Ship', 'Office', 'Wharf', 'Mole', 'Yard', 'Sea', 'Climb', 'Lane', 'Ringers', 'Ledge', 'Close', 'Hill']; sees = {m[0]: re.findall(r'"(\w+)"', m[1]) + (OUT if 'open' in m[2] else []) for m in re.findall(r'\{ "(\w+)", new\[\] \{ ([^}]*) \}(\.Concat\(open\)\.ToArray\(\))? \}', src)}; AIRY = [n for n in OUT if n != 'Way'] + ['Nave']
see = np.zeros((len(name),) * 2, bool)
for i, a in enumerate(name):
    for j, b in enumerate(name): see[i, j] = a == b or b in sees.get(a, OUT) or a in ('Hall', 'Stairs') and b in OUT
for f in MAPS:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(W, f + '.fbx'))
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith(('PROP_', 'Hatch', 'Gate', 'Entrance', 'Lid', 'HarborGate', 'QuayGate', 'COL_harborgate', 'COL_quaygate', 'Lift', 'COL_lift', 'CathedralStreet', 'COL_cathedralstreet', 'CathedralDoor', 'COL_cathedraldoor')): continue
        m = o.data; m.calc_loop_triangles(); n = len(m.loop_triangles); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); v = (v @ M[:3, :3].T + M[:3, 3]) * [-1, -1, 1]
        t = np.empty(n * 3, int); m.loop_triangles.foreach_get('vertices', t); T = v[t.reshape(-1, 3)]; mi = np.empty(n, int); m.loop_triangles.foreach_get('material_index', mi)
        if '_float' in o.name: continue      # it can roll away, so look and walk as if it had
        if o.name.startswith('COL_'): (CC if o.name.startswith('COL_cam') else C).append(T); continue
        keep = np.array([not ('decal' in k.name or k.name.startswith(CUT)) if k else True for k in m.materials] or [True])[mi]; room = o.name[5:].split('.')[0] if o.name.startswith('Room_') else 'Hall'
        if room not in name: room = None
        if room is None or f != 'Hall' and not o.name.startswith('Room_'): continue
        D.append(T[keep]); DW.append(np.array([bool(k) and k.name.startswith(WALLS) for k in m.materials] or [True])[mi][keep]); DR.append(np.full(keep.sum(), name.index(room)))
def normal(T): N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
class Mesh:
    def __init__(s, T): s.N = normal(T); s.scene = rtcs.EmbreeScene(); s.m = TriangleMesh(s.scene, T.astype(np.float32))
    def cast(s, o, d, far=300., both=False):
        """Distance and triangle of the first face met from its front; with both, also how far the first face of any kind is."""
        o = np.asarray(o, float); d = np.asarray(d, float); far = np.broadcast_to(np.asarray(far, float), len(o)); t = np.zeros(len(o)); hit = np.full(len(o), -1); dist = far.copy(); todo = np.arange(len(o)); first = np.full(len(o), 1e9)
        for k in range(24):
            if not len(todo): break
            r = s.scene.run((o[todo] + d[todo] * t[todo, None]).astype(np.float32), d[todo].astype(np.float32), output=1); p = r['primID']; q = t[todo] + r['tfar']; ok = (p >= 0) & (q < far[todo]); todo, p, q = todo[ok], p[ok], q[ok]
            if k == 0: first[todo] = q
            front = (s.N[p] * d[todo]).sum(1) < 0; hit[todo[front]] = p[front]; dist[todo[front]] = q[front]; todo = todo[~front]; t[todo] = q[~front] + 1e-3
        return (dist, hit, first) if both else (dist, hit)
D, DR, DW, C = np.concatenate(D), np.concatenate(DR), np.concatenate(DW), np.concatenate(C + [np.array([[[-20, -13, -.42], [20, -13, -.42], [20, 20, -.42]], [[-20, -13, -.42], [20, 20, -.42], [-20, 20, -.42]]])]); drawn, solid, lens = Mesh(D), Mesh(C), Mesh(np.concatenate([C] + CC)); print(len(D), 'drawn triangles,', len(C), 'solid ones')

# ---- where the hero can stand
STEP, TALL, R, CELL = .45, 1.68, .30, .5; up = np.array([0, 0, 1.]); ring = np.array([[np.cos(a), np.sin(a), 0] for a in np.arange(8) * np.pi / 4])
def floor(q, above): d, h = solid.cast(q + up * above, np.tile(-up, (len(q), 1)), 9); z = q[:, 2] + above - d; return z, h >= 0
def free(q):
    ok = np.ones(len(q), bool)
    for z in (.55, 1.0, 1.5):
        for a in ring: ok &= solid.cast(q + up * z, np.tile(a, (len(q), 1)), R - .05)[1] < 0
    return ok
seeds = np.array([[0, 9.5, 1], [0, 52, 4.3], [0, -32, -4.4], [0, -50, -4.4], [-14, -54.5, -4.4], [-8, -54, -4.4], [8, -50.5, -4.4], [0, 86, 4.3]]); z, ok = floor(seeds, .2); seeds[:, 2] = z; front = seeds[ok]; seen = {}; ground = []
key = lambda p: (round(p[0] / CELL), round(p[1] / CELL), round(p[2] / .9))
front[:, :2] = np.round(front[:, :2] / CELL) * CELL
while len(front):
    new = []
    for p in front:
        k = key(p)
        if any((k[0], k[1], k[2] + i) in seen for i in (-1, 0, 1)) and any(abs(seen.get((k[0], k[1], k[2] + i), 1e9) - p[2]) < .5 for i in (-1, 0, 1)): continue
        seen[k] = p[2]; new.append(p)
    if not new: break
    P = np.array(new); ground.append(P); nxt = []
    for a in range(8):
        d = np.round(ring[a]); L = np.linalg.norm(d) * CELL; e = d / np.linalg.norm(d); side = np.array([-e[1], e[0], 0]); ok = np.ones(len(P), bool)
        for h in (.55, 1.0, 1.5):
            for s in (-R + .03, 0, R - .03): ok &= solid.cast(P + up * h + side * s, np.tile(e, (len(P), 1)), L + (R if s == 0 else .1))[1] < 0
        q = P[ok] + d * CELL
        if not len(q): continue
        z, g = floor(q, STEP + .3); rise = z - q[:, 2]; g &= rise < STEP; q[:, 2] = z; q = q[g]
        if len(q): nxt.append(q[free(q)])
    front = np.concatenate(nxt) if nxt else np.empty((0, 3))
ground = np.concatenate(ground); print(len(ground), 'places to stand'); np.savetxt('/tmp/ground.txt', ground, '%.2f')
def room_of(p): d = np.maximum(0, np.maximum(LO[None] - p[:, None], p[:, None] - HI[None])); return (d ** 2).sum(2).argmin(1)
take = {}; r = room_of(ground + up)
for p, i in zip(ground, r): w = 3 if name[i] in AIRY else 1.6; take.setdefault((i, round(p[0] / w), round(p[1] / w), round(p[2] / 1.5)), p)
S = np.array(list(take.values())); SR = np.array([k[0] for k in take]); print(len(S), 'of them looked from')

# ---- what the camera sees from there
def turn(yaw, pitch):
    y, p = np.radians(yaw), np.radians(pitch); f = np.array([np.sin(y) * np.cos(p), np.cos(y) * np.cos(p), -np.sin(p)]); right = np.array([np.cos(y), -np.sin(y), 0]); return f, right, np.cross(right, f)
def clear(o, d, far):
    a = np.cross(d, up); a /= max(np.linalg.norm(a), 1e-6); b = np.cross(a, d); t = lens.cast(o, np.tile(d, (len(o), 1)), far + .2)[0] - .2
    for k in range(6): t = np.minimum(t, lens.cast(o + .22 * (a * np.cos(k * 1.047) + b * np.sin(k * 1.047)), np.tile(d, (len(o), 1)), far)[0])
    return np.maximum(t, .05)
PW, PH = 96, 54; u, v = np.meshgrid((np.arange(PW) + .5) / PW * 2 - 1, (np.arange(PH) + .5) / PH * 2 - 1); u, v = u.ravel(), v.ravel(); found = {}; looks = 0
for zoom in [float(a) for a in sys.argv[1:]] or [1., 1.3]:
    aim = 4.3 * zoom
    for yaw in range(0, 360, 45):
        for pitch in (-30, 6, 42):
            f, right, top = turn(yaw, pitch); piv = S + up * 1.42; off = right * .35 + top * .25; L = np.linalg.norm(off); hall = (S[:, 2] > -.8) & (np.hypot(S[:, 0], S[:, 1]) < 11.35)
            sh = piv + np.outer(np.where(hall, L, np.minimum(L, clear(piv, off / L, L))), off / L); back = -f; far = clear(sh, back, aim); a = back[0] ** 2 + back[1] ** 2; b = sh[:, 0] * back[0] + sh[:, 1] * back[1]; c = sh[:, 0] ** 2 + sh[:, 1] ** 2 - 11.35 ** 2; far = np.where(hall, np.minimum(aim, np.where(c > 0, .6, (-b + np.sqrt(np.maximum(0, b * b - a * c))) / a)), far)
            eye = sh + back * far[:, None]
            for ax in (right, top): l_, r_ = (lens.cast(eye, np.tile(s_ * ax, (len(eye), 1)), .24)[0] for s_ in (-1, 1)); eye += np.outer(np.where(hall, 0, (r_ - l_) * np.where((l_ < .24) & (r_ < .24), .5, 1)), ax)
            eye[:, 2] = np.maximum(eye[:, 2], np.where(hall, .35, S[:, 2] + .2)); wide = 58 + 4 * np.clip(aim - far, 0, 3)
            for i in range(len(S)):
                ty = np.tan(np.radians(wide[i] / 2)); d = f + np.outer(u * ty * PW / PH, right) + np.outer(v * ty, top); d /= np.linalg.norm(d, axis=1, keepdims=True); t, h = drawn.cast(np.tile(eye[i], (len(d), 1)) + d * .08, d, 400); looks += 1; me = SR[i]; n = name[me]
                open_ = n in AIRY or n in ('Way', 'Stairs', 'Hall', 'Canteen'); none = h < 0; hole = (none & (d[:, 2] < -.12) if open_ else none).sum(); hid = ~none & ~see[me][DR[np.maximum(h, 0)]]; k_ = (12.5 - eye[i, 1]) / np.where(d[:, 1] < 0, d[:, 1], -1e-9); px = eye[i] + d * k_[:, None]; hid &= see[me][name.index('Hall')] | (k_ <= 0) | (k_ > t) | (abs(px[:, 0]) > 2.3) | (px[:, 2] > 5.9);      # the dark at the foot of the way up
                at = (S[i], eye[i], yaw, pitch, zoom)
                if hole > 1: found.setdefault((n, 'hole'), []).append((int(hole), at, d[(none & (d[:, 2] < -.12)) if open_ else none].mean(0)))
                if hid.sum() > 2: k = DR[h[hid]]; found.setdefault((n, 'hidden'), []).append((int(hid.sum()), at, ' '.join(f'{name[j]}:{(k == j).sum()}' for j in np.unique(k))))
                # eight points on the hero: if a wall or something big hides most of them, the player can't see what they are doing
                body = S[i] + up * np.repeat([.5, 1.0, 1.35, 1.6], 2)[:, None] + np.tile([[-.16], [.16]], (4, 1)) * right; e = body - eye[i]; L2 = np.linalg.norm(e, axis=1); e /= L2[:, None]
                if L2.min() > 1.0: t2, h2 = drawn.cast(np.tile(eye[i], (8, 1)) + e * .05, e, L2 - .25); cov = (h2 >= 0) & (DW[np.maximum(h2, 0)] | (t2 > .75)); (cov.sum() > 5) and not hall[i] and found.setdefault((n, 'hero covered'), []).append((int(cov.sum()) * 648, at, str(np.round(eye[i] + e[cov][0] * t2[cov][0], 1).tolist())))
print(looks, 'looks')
for (n, kind), l in sorted(found.items()):
    l.sort(key=lambda q: -q[0]); print(f'{n} {kind}: {len(l)}'); shown = []
    if kind == 'hidden': al = {}; [al.__setitem__(w.split(':')[0], al.get(w.split(':')[0], 0) + 1) for q in l for w in q[2].split()]; print('    missing:', al)
    for c, (p, e, yaw, pitch, zoom), x in l:
        if len(shown) > 5 or any(np.linalg.norm(e - s) < 2.5 for s in shown): continue
        shown.append(e); print(f'    {c * 100 / PW / PH:5.2f}%  hero {np.round(p, 1).tolist()}  camera {np.round(e, 3).tolist()}  yaw {yaw} pitch {pitch} zoom {zoom}  {x if isinstance(x, str) else "towards " + str(np.round(x, 2).tolist())}')
