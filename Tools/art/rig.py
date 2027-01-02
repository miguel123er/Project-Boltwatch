"""Shared character tool: pose solver, keyframe tracks, mesh helpers, FBX export and previews.

Poses are written in the character's own axes: r = right, f = forward, u = up, in metres and degrees.
Yaw turns right, pitch leans forward for the body and points up for hands and weapons."""
import bpy, bmesh, math, os, json
import numpy as np
import motion
from mathutils import Matrix, Vector

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Game', 'Assets', 'Art', 'Textures')
FPS = 60
sin, cos, rad = math.sin, math.cos, math.radians


def rx(a): c, s = cos(a), sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = cos(a), sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = cos(a), sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def body(yaw, pitch, roll): return rz(-rad(yaw)) @ rx(-rad(pitch)) @ ry(rad(roll))
def aim(yaw, pitch):
    y, p = rad(yaw), rad(pitch); return np.array([sin(y) * cos(p), cos(y) * cos(p), sin(p)])
def unit(v): return v / max(np.linalg.norm(v), 1e-9)


def frame(y, x):
    """Bone matrix: Y along the bone, X close to the given reference."""
    y = unit(y); x = unit(x - y * (x @ y)); return np.column_stack([x, y, np.cross(x, y)])


def limb(a, target, l1, l2, pole):
    d = target - a; n = np.linalg.norm(d); L = l1 + l2; reach = max(n, abs(l1 - l2) + 0.02)
    if reach > L * .965: reach = L * (.965 + .030 * (1 - math.exp(-(reach / L - .965) / .030)))      # eases into a straight limb, never snaps
    d = unit(d); end = a + d * reach
    k = (l1 * l1 - l2 * l2 + reach * reach) / (2 * reach); h = math.sqrt(max(l1 * l1 - k * k, 0))
    side = unit(pole - d * (pole @ d)); mid = a + d * k + side * h
    return mid, end, unit(np.cross(d, side))


PARAMS = ('px pf pu py pp pr cy cp cr hy hp Lr Lf Lu Ly Lp Rr Rf Ru Ry Rp '
          'ry rp rd wy wp wr lg ly lp ld tp tu re le').split()


class Rig:
    def __init__(self, dims, stance):
        self.d = dims; self.stance = {k: 0.0 for k in PARAMS}; self.stance.update(stance)
        self.parents = {'root': None, 'pelvis': 'root', 'spine': 'pelvis', 'chest': 'spine', 'neck': 'chest', 'head': 'neck'}
        for s in 'LR':
            self.parents.update({f'clavicle.{s}': 'chest', f'upperarm.{s}': f'clavicle.{s}', f'forearm.{s}': f'upperarm.{s}', f'hand.{s}': f'forearm.{s}',
                                 f'thigh.{s}': 'pelvis', f'shin.{s}': f'thigh.{s}', f'foot.{s}': f'shin.{s}'})
        self.parents['weapon'] = 'hand.R'
        for i, n in enumerate(dims.get('chain', [])): self.parents[f'tail{i + 1}'] = f'tail{i}' if i else 'chest'

    def solve(self, q):
        """Returns {bone: (3x3 axes, origin, length)} in character axes."""
        d, out = self.d, {}
        P = np.array([q['px'], q['pf'], d['hip'] + q['pu']])
        Bp, Bc, Bh = body(q['py'], q['pp'], q['pr']), body(q['cy'], q['cp'], q['cr']), body(q['hy'], q['hp'], 0)
        def up(B, o, l): return (np.column_stack([B[:, 0], B[:, 2], -B[:, 1]]), o, l)
        out['root'] = (np.column_stack([[1, 0, 0], [0, 0, 1], [0, -1, 0]]), np.zeros(3), 0.2)
        out['pelvis'] = up(Bp, P, d['pelvis'])
        S = P + Bp[:, 2] * d['pelvis']; Bs = body((q['py'] + q['cy']) / 2, (q['pp'] + q['cp']) / 2, (q['pr'] + q['cr']) / 2)
        out['spine'] = up(Bs, S, d['spine']); C = S + Bs[:, 2] * d['spine']
        out['chest'] = up(Bc, C, d['chest']); N = C + Bc[:, 2] * d['chest'] + Bc[:, 1] * d.get('neckf', 0)
        out['neck'] = up((Bc + Bh) / 2 if d['neck'] < .2 else Bc, N, d['neck'])
        m = (Bc + Bh) / 2; u_, _, v_ = np.linalg.svd(m); m = u_ @ v_
        out['neck'] = up(m, N, d['neck']); out['head'] = up(Bh, N + m[:, 2] * d['neck'], d['head'])
        centre = C + Bc[:, 2] * d['chest'] * 0.75
        # A hanging cloth end, still here and set swinging by the game: each link is (right, forward, up) from the chest
        at = C + Bc @ np.array(d.get('chain_at', (0, 0, 0.0)))
        for i, link in enumerate(d.get('chain', [])): v = Bc @ np.array(link, float); out[f'tail{i + 1}'] = (frame(v, Bc[:, 0]), at, np.linalg.norm(v)); at = at + v
        sh = {s: centre + Bc[:, 0] * d['shoulder'] * k for s, k in (('L', -1), ('R', 1))}
        # Right arm, weapon, then left arm (which may hold the weapon)
        tR = centre + aim(q['ry'], q['rp']) * q['rd']; W = aim(q['wy'], q['wp'])
        ref = np.array([cos(rad(q['wy'])), -sin(rad(q['wy'])), 0]); wf = frame(W, ref)
        wf = wf @ ry(rad(q['wr']))
        ends = {}
        for s, k in (('R', 1), ('L', -1)):
            if s == 'R': t = tR
            else:
                free = centre + aim(q['ly'], q['lp']) * q['ld']; hold = ends['R'] + W * d['grip2']
                t = free * (1 - q['lg']) + hold * q['lg']
            e = q['re'] if s == 'R' else q['le']
            pole = Bc @ unit(np.array([k * (0.55 + e), -0.45, -0.75 + e]))
            # the palm sits past the wrist
            mid, end, n = limb(sh[s], t, d['upper'], d['fore'] + d['palm'], pole)
            f = unit(end - mid); wrist = mid + f * d['fore']; ends[s] = end
            inner = centre + Bc[:, 0] * d['shoulder'] * k * 0.25
            out[f'clavicle.{s}'] = (frame(sh[s] - inner, Bc[:, 2]), inner, d['shoulder'] * 0.75)
            out[f'upperarm.{s}'] = (frame(mid - sh[s], n), sh[s], d['upper'])
            out[f'forearm.{s}'] = (frame(f, n), mid, d['fore']); out[f'hand.{s}'] = (frame(f, n), wrist, d['palm'] * 1.6)
        out['weapon'] = (wf, ends['R'], d['weapon'])
        for s, k in (('L', -1), ('R', 1)):
            H = P + Bp[:, 0] * d['hipw'] * k
            # A tilted foot stands on its ball or its heel, never in the floor
            fp = rad(q[s + 'p']); sole = d['ankle'] * cos(fp) + (d['ball'] if fp > 0 else d['heel']) * abs(sin(fp))
            T = np.array([d['hipw'] * k * 1.1 + q[s + 'r'], q[s + 'f'], max(d['ankle'] + q[s + 'u'], sole) if not q['tp'] else d['ankle'] + q[s + 'u']])
            Bf = body(q[s + 'y'] , q[s + 'p'], 0)
            pole = body(q[s + 'y'] * .6 + q['py'] * .4, 0, 0) @ np.array([0.12 * k, 1, 0.0])
            mid, end, n = limb(H, T, d['thigh'], d['shin'], pole)
            out[f'thigh.{s}'] = (frame(mid - H, n), H, d['thigh']); out[f'shin.{s}'] = (frame(end - mid, n), mid, d['shin'])
            out[f'foot.{s}'] = (np.column_stack([Bf[:, 0], Bf[:, 1], Bf[:, 2]]), end, d['foot'])
        if q['tp'] or q['tu']:
            M = rx(-rad(q['tp']))
            for b in out:
                if b != 'root':
                    R, o, l = out[b]; out[b] = (M @ R, M @ (o - P) + P + np.array([0, 0, q['tu']]), l)
        return out


EASE = {'lin': lambda t: t, 'io': lambda t: t * t * (3 - 2 * t), 'in': lambda t: t ** 2.4, 'out': lambda t: 1 - (1 - t) ** 2.4,
        'snap': lambda t: 1 - (1 - t) ** 4, 'back': lambda t: 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2, 'hold': lambda t: 0.0 if t < 1 else 1.0}


class Clip:
    """Keys: (time, ease, {param: value}). A key moves its parameters from the time of the key before it; anything it doesn't name holds still."""
    def __init__(self, name, length, keys=None, fn=None, loop=False, base=None, **events):
        self.name, self.length, self.keys, self.fn, self.loop, self.base, self.events = name, length, keys or [], fn, loop, base or {}, events

    def sample(self, rig, t):
        q = dict(rig.stance); q.update(self.base)
        if self.fn: q.update(self.fn(t / self.length)); return q
        tracks = {}
        prev = 0.0
        for kt, ease, vals in self.keys:
            if 'STANCE' in vals: vals = {**{k: rig.stance[k] for k in PARAMS}, **self.base, **{k: v for k, v in vals.items() if k != 'STANCE'}}
            for k, v in vals.items():
                tr = tracks.setdefault(k, [(0.0, 'lin', q[k])] if kt > 0 else [])
                if tr and tr[-1][0] < prev: tr.append((prev, 'lin', tr[-1][2]))
                tr.append((kt, ease, v))
            prev = kt
        for k, tr in tracks.items():
            if t >= tr[-1][0]: q[k] = tr[-1][2]; continue
            for a, b in zip(tr, tr[1:]):
                if a[0] <= t <= b[0]:
                    q[k] = a[2] + (b[2] - a[2]) * EASE[b[1]]((t - a[0]) / max(b[0] - a[0], 1e-6)); break
        return q


def gait(rig, stride, lift, speed_dir, bob, sway, lean, twist, duty=0.6, extra=None, run=False, strike=12, push=24):
    """Walk or run cycle whose planted foot moves back at a constant speed, so feet don't slide."""
    dr, df = sin(rad(speed_dir)), cos(rad(speed_dir))
    def foot(ph):
        ph %= 1.0
        if ph < duty: s = 0.5 - ph / duty; return s, 0.0, 0.0
        k = (ph - duty) / (1 - duty); e = k * k * (3 - 2 * k); return -0.5 + e, sin(math.pi * k), k
    def bell(x, at, w): return math.exp(-((x - at) / w) ** 2)
    def roll(ph):
        """How far the foot tips through one step: heel first, flat, then off the toes, and through the air to the next heel."""
        ph %= 1.0
        if ph < duty: k = ph / duty; return -strike * (1 - min(k / .22, 1)) ** 2 + push * max(0, (k - .62) / .38) ** 1.7
        k = (ph - duty) / (1 - duty); kick = 46 if run else 14; return push * (1 - min(k / .30, 1)) ** 1.5 + kick * bell(k, .26, .20) * min(k / .12, 1) - strike * EASE['io'](max(0, (k - .55) / .45))
    def ball(p):
        a = rad(max(p, 0)); return rig.d['ball'] * (1 - cos(a)) + rig.d['ankle'] * sin(a)
    def fn(t):
        q = {}; st = rig.stance
        for s, o in (('L', 0.0), ('R', 0.5)):
            x, h, k = foot(t + o); tip = roll(t + o) * (df if abs(df) > .5 else .35)
            if run: x -= .10; h = sin(math.pi * k ** .72) if k else 0
            q[s + 'r'] = st[s + 'r'] * 0.5 + dr * x * stride; q[s + 'f'] = st[s + 'f'] * 0.25 + df * x * stride; q[s + 'u'] = lift * h
            q[s + 'p'] = tip if df > -.5 else -tip * .6; q[s + 'f'] += ball(q[s + 'p']) * (1 if not k else max(0, 1 - k / .3))
            q[s + 'y'] = st[s + 'y'] * 0.5
        a = 2 * math.pi * t
        q['pu'] = st['pu'] + bob * cos(2 * a + 0.9); q['px'] = st['px'] - sway * cos(a - 0.9); q['pr'] = 2.5 * cos(a - .6)
        q['py'] = st['py'] * .4 - twist * cos(a) * df; q['cy'] = st['cy'] * .6 + twist * 1.2 * cos(a) * df
        q['pp'] = st['pp'] + lean * df * .6; q['cp'] = st['cp'] + lean * df; q['cr'] = lean * dr * 0.6
        q['rp'] = st['rp'] + 3 * cos(2 * a); q['wp'] = st['wp'] + 4 * cos(2 * a + .8)
        if extra: q.update(extra(t, a, st))
        return q
    return fn


# ------------------------------------------------------------------ Blender side
ROT = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1.0]])      # character axes to Blender axes


def bl(R, o):
    m = np.eye(4); m[:3, :3] = ROT @ R; m[:3, 3] = ROT @ o; return Matrix(m.tolist())


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = FPS


_mats = {}
PLAIN = {'eyewhite': (.52, .50, .45), 'mouth': (.16, .07, .06), 'pupil': (.012, .011, .010), 'eye': (.05, .9, .25), 'core': (.35, .03, .03)}
def material(name, tex=None, emit=None, scale=1.0):
    if name in _mats and name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); _mats[name] = m; m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = 0.95; bs.inputs['Specular IOR Level'].default_value = 0.1
    if name in PLAIN: bs.inputs['Base Color'].default_value = (*PLAIN[name], 1)
    if emit: bs.inputs['Emission Color'].default_value = (*emit, 1); bs.inputs['Emission Strength'].default_value = 3; bs.inputs['Base Color'].default_value = (*emit, 1)
    p = os.path.join(TEX, (tex or name) + '.png')
    if not emit and os.path.exists(p):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(p, check_existing=True); n.interpolation = 'Closest'
        nt.links.new(n.outputs['Color'], bs.inputs['Base Color'])
        if 'decal' in name or name in ('emblem', 'fern', 'leaves', 'ivy0', 'ivy1', 'palm', 'bunting', 'banner0', 'banner1'): nt.links.new(n.outputs['Alpha'], bs.inputs['Alpha'])
    return m


def box_uv(me, density):
    """Projects each face along its main axis, so pixels keep one size everywhere."""
    uv = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]; k = density / 128.0
    for p in me.polygons:
        n = p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            u, v = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[a]; uv.data[li].uv = (u * k, v * k)


def mesh_obj(name, verts, faces, mat, density=64, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(ROT @ np.asarray(v, float)) for v in verts], [], [tuple(f) for f in faces])
    me.validate(); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(material(mat)); box_uv(me, density)
    if smooth: me.shade_smooth()
    return o


def bevel(o, width, segments=3, angle=35):
    """Rounds hard edges so shapes stay smooth and catch light."""
    m = o.modifiers.new('b', 'BEVEL'); m.width = width; m.segments = segments; m.limit_method = 'ANGLE'; m.angle_limit = rad(angle); m.harden_normals = False
    w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = False
    apply(o); return o


def apply(o):
    """Works the modifiers in. On a bench of its own, because a scene full of finished parts makes every new one slower."""
    sc = bpy.data.scenes.get('bench') or bpy.data.scenes.new('bench'); sc.collection.objects.link(o); vl = sc.view_layers[0]; vl.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(vl.depsgraph)); o.modifiers.clear(); o.data = me; sc.collection.objects.unlink(o)


def box(name, size, at, mat, R=np.eye(3), bev=0.03, density=64, taper=1.0, seg=3):
    """Rounded block; taper scales the bottom face."""
    x, y, z = np.array(size) / 2; v = []
    for sz in (-1, 1):
        k = taper if sz < 0 else 1
        v += [np.array([a * x * k, b * y * k, sz * z]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh_obj(name, [R @ p + np.array(at) for p in v], f, mat, density)
    if bev: bevel(o, bev, seg); box_uv(o.data, density)
    return o


def lathe(name, profile, at, axis, mat, seg=28, density=64, squash=(1, 1), ref=(1, 0, 0)):
    """Spins a (radius, height) profile around an axis."""
    F = frame(np.array(axis, float), np.array(ref, float) if abs(np.dot(unit(np.array(axis, float)), ref)) < .95 else np.array([0, 1.0, 0])); v, f = [], []; n = len(profile)
    for r, h in profile:
        for i in range(seg):
            a = 2 * math.pi * i / seg; v.append(F @ np.array([cos(a) * r * squash[0], h, sin(a) * r * squash[1]]) + np.array(at))
    for j in range(n - 1):
        for i in range(seg): f.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i))
    f += [tuple(range(seg)), tuple(range((n - 1) * seg, n * seg))]
    o = mesh_obj(name, v, f, mat, density); bevel(o, 0.006, 1, 40); box_uv(o.data, density); return o


def rod(name, a, b, r, mat, r2=None, seg=16, cap=0.35, density=64):
    """Cylinder between two points with rounded ends."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); r2 = r if r2 is None else r2
    return lathe(name, [(r * .75, 0), (r, r * cap), (r2, L - r2 * cap), (r2 * .75, L)], a, b - a, mat, seg, density)


def ball(name, at, r, mat, squash=(1, 1, 1), density=64, seg=24):
    v, f = [], []; rings = seg // 2
    for j in range(rings + 1):
        p = math.pi * j / rings
        for i in range(seg): a = 2 * math.pi * i / seg; v.append(np.array(at) + r * np.array(squash) * [sin(p) * cos(a), sin(p) * sin(a), cos(p)])
    for j in range(rings):
        for i in range(seg): f.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i))
    o = mesh_obj(name, v, f, mat, density); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free(); return o


def sdf_mesh(name, field, lo, hi, mat, step=0.014, density=64):
    """Smooth organic shape from a distance field f(points)->distance."""
    from skimage.measure import marching_cubes
    axes = [np.arange(l, h, step) for l, h in zip(lo, hi)]; g = np.stack(np.meshgrid(*axes, indexing='ij'), -1)
    v, f, _, _ = marching_cubes(field(g.reshape(-1, 3)).reshape(g.shape[:3]), 0.0, spacing=(step,) * 3)
    return mesh_obj(name, v + np.array(lo), f.tolist(), mat, density)


def capsule(p, a, b, r1, r2):
    a, b = np.array(a, float), np.array(b, float); ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * ab, axis=1) - (r1 + (r2 - r1) * t)


def ellipsoid(p, c, r):
    q = (p - np.array(c)) / np.array(r); n = np.linalg.norm(q, axis=1); return (n - 1) * min(r)


def smin(k, *ds):
    d = ds[0]
    for e in ds[1:]: h = np.clip(0.5 + 0.5 * (e - d) / k, 0, 1); d = e * (1 - h) + d * h - k * h * (1 - h)
    return d


def build_armature(rig, rest):
    arm = bpy.data.armatures.new('Rig'); ob = bpy.data.objects.new('Rig', arm); bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT'); pose = rig.solve(rest)
    for b, par in rig.parents.items():
        R, o, l = pose[b]; e = arm.edit_bones.new(b); e.head = (0, 0, 0); e.tail = (0, l, 0); e.matrix = bl(R, o)
        if par: e.parent = arm.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT'); return ob, pose


def rigid(o, arm, bone):
    g = o.vertex_groups.new(name=bone); g.add(range(len(o.data.vertices)), 1.0, 'REPLACE'); attach(o, arm)


def attach(o, arm):
    o.parent = arm; m = o.modifiers.new('Armature', 'ARMATURE'); m.object = arm


def soft(o, arm, pose, bones, power=5):
    """Weights by distance to each bone, for cloth and skin."""
    v = np.array([ROT @ np.array(x.co) for x in o.data.vertices]); w = []
    for b in bones:
        R, a, l = pose[b]; w.append(1 / np.maximum(capsule(v, a, a + R[:, 1] * l, 0, 0), 0.012) ** power)
    w = np.array(w); w /= w.sum(0); w[w < 0.04] = 0; w /= w.sum(0)
    for b, row in zip(bones, w):
        g = o.vertex_groups.new(name=b)
        for i in np.nonzero(row)[0]: g.add([int(i)], float(row[i]), 'REPLACE')
    attach(o, arm)


def join(objs, name):
    for o in objs:
        if not o.users_collection: bpy.context.scene.collection.objects.link(o)
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); objs[0].name = name; objs[0].data.name = name; return objs[0]


def set_pose(arm, rig, rest_pose, q):
    pose = rig.solve(q); mats = {}
    for b, par in rig.parents.items():
        M, R0 = bl(*pose[b][:2]), bl(*rest_pose[b][:2]); mats[b] = M
        local = (bl(*rest_pose[par][:2]).inverted() @ R0).inverted() @ (mats[par].inverted() @ M) if par else R0.inverted() @ M
        loc, rot, _ = local.decompose(); pb = arm.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; pb.location = loc
        prev = pb.rotation_quaternion.copy(); rot = -rot if rot.dot(prev) < 0 else rot; pb.rotation_quaternion = rot


def bake(arm, rig, rest_pose, clips, weight=1.0):
    arm.animation_data_create()
    for c in clips:
        act = bpy.data.actions.new(c.name); act.use_fake_user = True; arm.animation_data.action = act
        for i, q in enumerate(motion.perform(rig, c, FPS, weight)):
            set_pose(arm, rig, rest_pose, q)
            for pb in arm.pose.bones:
                pb.keyframe_insert('rotation_quaternion', frame=i)
                if pb.name in ('pelvis', 'weapon'): pb.keyframe_insert('location', frame=i)
        tr = arm.animation_data.nla_tracks.new(); tr.name = c.name; slot = arm.animation_data.action_slot
        arm.animation_data.action = None; st = tr.strips.new(c.name, 0, act); st.name = c.name
        if hasattr(st, 'action_slot') and slot: st.action_slot = slot
        tr.mute = False
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)


def export(path, anim=True):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=path, object_types={'ARMATURE', 'MESH'}, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_UNITS',
                             add_leaf_bones=False, bake_anim=anim, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=True,
                             bake_anim_simplify_factor=0.0, mesh_smooth_type='OFF', use_mesh_modifiers=True, colors_type='LINEAR', path_mode='STRIP', use_armature_deform_only=False)


def contact(objs, distance=.45, samples=24):
    """Bakes soft contact shadow into vertex colour."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.render.bake.target = 'VERTEX_COLORS'; w = bpy.data.worlds.new('ao'); sc.world = w; w.light_settings.distance = distance
    for o in objs:
        at = o.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); o.data.color_attributes.active_color = at; o.data.color_attributes.render_color_index = 0
        for x in bpy.context.selected_objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')


def write_events(path, clips):
    rows = [{'name': c.name, 'length': c.length, 'loop': c.loop, **c.events} for c in clips]
    with open(path, 'w') as f: json.dump({'clips': rows}, f, indent=1)


def preview(path, shots, size=220, cols=6, target=(0, 0, 1), dist=5, samples=6, view=(35, 12)):
    """shots: list of (label, callable, view or None). Renders a contact sheet."""
    from PIL import Image, ImageDraw
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = False
    sc.render.resolution_x = sc.render.resolution_y = size; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .5, .56, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = 3; l.data.angle = .05; l.rotation_euler = (.75, .1, .6); sc.collection.objects.link(l)
    bpy.ops.mesh.primitive_plane_add(size=40); fl = bpy.context.object; fl.data.materials.append(material('floor_preview', 'flagstone'))
    for d in fl.data.uv_layers[0].data: d.uv = d.uv * 10
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.lens = 50; sc.collection.objects.link(cam); sc.camera = cam
    ims = []
    for label, fn, v in shots:
        fn(); az, el = v or view; t = Vector(ROT @ np.array(target))
        off = Vector(ROT @ np.array([sin(rad(az)) * cos(rad(el)), cos(rad(az)) * cos(rad(el)), sin(rad(el))])) * dist
        cam.location = t + off; cam.rotation_euler = (-off).to_track_quat('-Z', 'Y').to_euler()
        f = f'/tmp/_p{os.getpid()}.png'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = Image.open(f).convert('RGB'); ImageDraw.Draw(im).text((4, 3), label, fill='white'); ims.append(im)
    sheet = Image.new('RGB', (cols * size, -(-len(ims) // cols) * size))
    for i, im in enumerate(ims): sheet.paste(im, (i % cols * size, i // cols * size))
    sheet.save(path)
    for o in (l, fl, cam): bpy.data.objects.remove(o)
