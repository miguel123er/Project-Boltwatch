"""The flooded hall under City Hall, where the Mason still lays paving. Run: python hall.py [preview.png]"""
import sys
from rig import *
import rig as _r

WALL, SIDES, DECK, WATER = 12.0, 8, 9.4, -0.16      # distance to walls, number of walls, dry floor radius, water height
SPRING, RING, CROWN = 6.6, 3.4, 11.6                # where the vault starts, its centre ring, its top
half = WALL * math.tan(math.pi / SIDES)
rng = np.random.default_rng(45)
Xa, Fa, Ua = np.eye(3)
parts, cols = [], []


def place(o, at, yaw=0, pitch=0, roll=0):
    R = body(yaw, pitch, roll); M = np.eye(4); M[:3, :3] = ROT @ R @ ROT.T; M[:3, 3] = ROT @ np.array(at, float); o.data.transform(Matrix(M.tolist())); o.data.update(); return o


def keep(o):
    """Parts wait outside the scene until they are joined: Blender slows down with every object in it."""
    for c in list(o.users_collection): c.objects.unlink(o)
    parts.append(o); return o
def stone(size, at, mat='limestone_trim', yaw=0, pitch=0, roll=0, bev=.03, taper=1.0, cut=0):
    o = box('b', size, (0, 0, 0), mat, bev=bev, density=32, taper=taper, seg=2)
    if cut: subdivide(o, cut)
    return keep(place(o, at, yaw, pitch, roll))


def subdivide(o, n):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .9], cuts=n, use_grid_fill=True); bm.to_mesh(o.data); bm.free()


def solid(size, at, yaw=0, name='COL_box'):
    o = box(name, size, (0, 0, 0), 'col', bev=0, density=32); place(o, at, yaw); cols.append(o); return o


def grid(name, fn, nu, nv, mat, keep_fn=None, smooth=False, close=False):
    """Surface from fn(i, j) -> (point, (u metres, v metres)) with pixel-true texture coordinates."""
    P, T = zip(*[fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]); f = []
    for j in range(nv):
        for i in range(nu):
            if keep_fn and not keep_fn((i + .5) / nu, (j + .5) / nv): continue
            a = j * (nu + 1) + i; f.append((a, a + 1, a + nu + 2, a + nu + 1))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(ROT @ np.array(p)) for p in P], [], f); uv = me.uv_layers.new(name='UVMap')
    for l in me.loops: u, v = T[l.vertex_index]; uv.data[l.index].uv = (u / 4, v / 4)
    me.materials.append(material(mat)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
    if smooth: me.shade_smooth()
    return o


def side(k):
    """Axes of wall k: outward direction, tangent and yaw."""
    a = 360 / SIDES * k; return aim(a, 0), aim(a + 90, 0), a


def face_to(o, towards):
    """Turns a one-sided surface to face a point."""
    me = o.data; c = ROT @ np.array(towards, float); bm = bmesh.new(); bm.from_mesh(me)
    flip = [f for f in bm.faces if f.normal.dot(Vector(c) - f.calc_center_median()) < 0]; bmesh.ops.reverse_faces(bm, faces=flip); bm.to_mesh(me); bm.free(); return o


def floor():
    def ring(r0, r1, h, nu, nv, mat, n='floor', edge=None):
        def fn(u, v):
            a = u * 360; r = r0 + (r1 - r0) * v; r = edge(a, r, v) if edge else r
            p = aim(a, 0) * r + Ua * h; return p, (p[0], p[1])
        return keep(face_to(grid(n, fn, nu, nv, mat), (0, 0, 50)))
    ring(0.01, 3.1, 0.0, 48, 4, 'flagstone_new'); ring(3.1, DECK, 0.0, 64, 9, 'flagstone')
    # the deck's edge, worn stones with small differences in height
    for i in range(44):
        a = i * 360 / 44; w = 2 * math.pi * DECK / 44
        stone((w - .025, .52, .42), aim(a, 0) * (DECK + .18) + Ua * (-.205 + rng.uniform(-.012, .006)), yaw=a + rng.uniform(-.6, .6), bev=.035)
    def bed(a, r, v): return r if v < 1 else WALL / math.cos(rad((a + 22.5) % 45 - 22.5)) + .1
    ring(DECK, WALL, -.42, 96, 4, 'limestone_wall', 'bed', bed)
    w = keep_water(ring, bed)
    # the deck is solid: its side closes the joints between the edge stones, seen from outside
    o = grid('floor', lambda u, v: (aim(u * 360, 0) * (DECK - .004) + Ua * (-.43 * v), (u * 58, -.43 * v)), 88, 1, 'limestone_wall'); bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.dot(Vector((f.calc_center_median().x, f.calc_center_median().y, 0))) < 0]); bm.to_mesh(o.data); bm.free(); keep(o)
    # and under the joint around the emblem
    o = grid('floor', lambda u, v: (aim(u * 360, 0) * (2.7 + .8 * v) + Ua * -.035, (u * 20, .8 * v)), 64, 1, 'limestone_wall'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.z < 0]); bm.to_mesh(o.data); bm.free(); keep(o)


def keep_water(ring, bed):
    w = ring(DECK - .05, WALL, WATER, 96, 2, 'water', 'Water', bed); parts.remove(w); w.name = 'Water'; return w


# Where the facing stone has fallen out: wall, sideways metres, height, size
HOLES = [(1, .6, 3.4, 1.0), (1, -3.9, 5.0, .7), (2, -1.0, 2.6, 1.25), (2, 2.6, 7.6, 1.1), (3, 1.2, 4.3, .9), (3, -3.4, 2.5, .6), (5, -.4, 3.0, 1.3), (5, 3.3, 7.9, 1.2), (6, 1.0, 4.4, 1.15), (6, -3.2, 2.9, .8), (7, -.9, 2.5, .8), (7, 3.0, 4.8, .9), (0, 3.6, 4.9, .9), (4, -3.5, 4.2, 1.0)]
NU, NV, HIGH = 22, 24, 6.6 + 4.2


def hole_cells(k):
    """Grid cells of wall k without facing stone, in ragged block steps."""
    g = np.random.default_rng(500 + k); w, h = 2 * half / NU, HIGH / NV; out = set()
    for kk, x, z, r in HOLES:
        if kk != k: continue
        for i in range(NU):
            for j in range(NV):
                cx, cz = (i + .5) * w - half, -.5 + (j + .5) * h
                if math.hypot((cx - x) / 1.25, cz - z) < r * g.uniform(.72, 1.12): out.add((i, j))
    return out


def recess(out, tan, a, cells):
    """The dark rubble core behind missing stones, with sides so the wall has thickness."""
    w, h, d = 2 * half / NU, HIGH / NV, .46
    def quad(pts, mat):
        me = bpy.data.meshes.new('r'); me.from_pydata([tuple(ROT @ p) for p in pts], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap')
        for n, p in enumerate(pts): uv.data[n].uv = ((p @ tan + p @ out) / 4, p[2] / 4)
        me.materials.append(material(mat)); o = bpy.data.objects.new('r', me); bpy.context.collection.objects.link(o); keep(face_to(o, np.mean(pts, axis=0) + face))
    for i, j in cells:
        x0, x1, z0, z1 = i * w - half, (i + 1) * w - half, -.5 + j * h, -.5 + (j + 1) * h; P = lambda x, z, e: out * (WALL + .02 + e) + tan * x + Ua * z
        deep = d + .07 * ((i * 7 + j * 3) % 3); face = -out * 3; quad([P(x0, z0, d), P(x1, z0, d), P(x1, z1, d), P(x0, z1, d)], 'wall_core')
        for (di, dj), e0, e1, f in (((-1, 0), (x0, z0), (x0, z1), tan), ((1, 0), (x1, z0), (x1, z1), -tan), ((0, -1), (x0, z0), (x1, z0), Ua), ((0, 1), (x0, z1), (x1, z1), -Ua)):
            if (i + di, j + dj) not in cells: face = f * 3; quad([P(*e0, 0), P(*e1, 0), P(*e1, d), P(*e0, d)], 'limestone_plain')


def walls():
    for k in range(SIDES):
        out, tan, a = side(k); door = k in (0, 4)
        def fn(u, v): x = (u - .5) * 2 * half; h = -.5 + v * (SPRING + 4.2); p = out * (WALL + .02) + tan * x + Ua * h; return p, (x + 4, h)
        gaps = hole_cells(k); dh = lambda u, v: (int(u * NU), int(v * NV)) not in gaps and not (door and abs((u - .5) * 2 * half) < DX and -.5 + v * (SPRING + 4.2) < DZ)
        keep(face_to(grid('wall', fn, NU, NV, 'limestone_wall', dh), (0, 0, 3))); recess(out, tan, a, gaps)
        if door: doorway(out, tan)
        if door:                     # the way in from the lab and the way out to the square: openings as wide as their doors
            for s in (-1, 1): L = half + .4 - 1.45; solid((L, .8, 12), out * (WALL + .4) + tan * s * (1.45 + L / 2) + Ua * 5.4, a)
            solid((3, .8, 8), out * (WALL + .4) + Ua * 7.4, a)
            for s in (-1, 1): solid((.4, 4.4, 7), out * (WALL + 2.35) + tan * s * 2.3 + Ua * 2.6, a)
            for d, w in ((10.25, .62), (10.88, .58)): stone((1.5, w, .40), out * d + Ua * -.215, 'limestone_plain', a + d, bev=.04); solid((1.6, .66, .40), out * d + Ua * -.215, a)
        else: solid((2 * half + .8, .8, 12), out * (WALL + .4) + Ua * 5.4, a)
        # Solid ground behind the facing, so no daylight leaks through a joint
        for x0, x1, z0, z1 in (((-half - .9, -1.5, -.6, 8.2), (1.5, half + .9, -.6, 8.2), (-1.5, 1.5, 5.75, 8.2)) if door else ((-half - .9, half + .9, -.6, 8.2),)):
            back = lambda u, v: (out * (WALL + .78) + tan * (x0 + (x1 - x0) * u) + Ua * (z0 + (z1 - z0) * v), (x0 + (x1 - x0) * u, z0 + (z1 - z0) * v)); keep(face_to(grid('back', back, 2, 2, 'wall_core'), (0, 0, 3)))
        # plinth, string course and a tall blind Gothic arch
        for h, d, z in ((.55, .34, .0), (.20, .26, 1.45), (.30, .40, SPRING)):
            if door and z < 2:
                for s in (-1, 1): L = half - 1.75; stone((L, d, h), out * (WALL - d / 2 + .05) + tan * s * (1.75 + L / 2) + Ua * z, yaw=a, cut=2)
            else: stone((2 * half, d, h), out * (WALL - d / 2 + .05) + Ua * z, yaw=a, cut=4)
        W, base, top = (1.62, 0, 3.0) if door else (2.55, 1.6, 3.6)
        arch(out, tan, a, W, base, top, .30 if not door else .42, 'limestone_trim')
        if door: make_door(out, tan, a, 'Gate' if k == 0 else 'Entrance')
        elif k in (2, 6): arch(out, tan, a, W - .55, base, top - .2, .16, 'limestone_plain')
        # pier in the corner with a round shaft
        c = aim(a + 22.5, 0); R0 = WALL / math.cos(math.pi / SIDES)
        stone((1.25, 1.0, 1.0), c * (R0 - .45) + Ua * .05, yaw=a + 22.5, bev=.07, cut=1); stone((1.1, .85, .18), c * (R0 - .45) + Ua * .62, yaw=a + 22.5, bev=.05)
        sh = lathe('shaft', [(.40, 0), (.40, .10), (.33, .18), (.31, 2), (.30, 4), (.30, SPRING - 1.05), (.36, SPRING - 1.0), (.36, SPRING - .9), (.32, SPRING - .85), (.55, SPRING - .45), (.62, SPRING - .4), (.62, SPRING - .2)], (0, 0, 0), Ua, 'limestone_plain', 20, 32)
        if k == 2:                 # this column came down
            bpy.data.objects.remove(sh); at = c * (R0 - .62)
            keep(place(lathe('stump', [(.40, 0), (.40, .10), (.33, .18), (.315, 1.35), (.27, 1.62), (.15, 1.70)], (0, 0, 0), unit(np.array([.05, .03, 1.0])), 'limestone_plain', 20, 32), at + Ua * .70, a)); keep(place(lathe('capital', [(.10, 4.25), (.24, 4.34), (.31, 4.62), (.30, SPRING - 1.05), (.36, SPRING - 1.0), (.36, SPRING - .9), (.32, SPRING - .85), (.55, SPRING - .45), (.62, SPRING - .4), (.62, SPRING - .2)], (0, 0, 0), Ua, 'limestone_plain', 20, 32), at + Ua * .70, a))
            for aa, rr, L, yaw, tip in ((121, 10.75, 1.5, 25, 4), (128.5, 10.55, 1.05, -50, -7), (133, 11.1, .7, 10, 12)):
                d = np.array([cos(rad(yaw)), sin(rad(yaw)), sin(rad(tip))]); m = aim(aa, 0) * rr + Ua * -.13; keep(lathe('drum', [(.22, 0), (.31, .05), (.31, L - .06), (.20, L)], m - d * L / 2, d, 'limestone_plain', 20, 32)); solid((L if abs(cos(rad(yaw))) > .7 else .7, .7 if abs(cos(rad(yaw))) > .7 else L, .6), m, 0)
        else: keep(place(sh, c * (R0 - .62) + Ua * .70, a))
        solid((1.25, 1.1, 8), c * (R0 - .45) + Ua * 3.5, a + 22.5)


DX, DZ = 2 * half / NU * 4, -.5 + HIGH / NV * 15      # the facing stops at these grid lines around a doorway
def doorway(out, tan):
    """The facing around a doorway, cut to the same pointed arch as its moulding."""
    R = 3.08
    def fn(u, v):
        j = u * 14; s = -1 if u < .5 else 1; i = min(j, 14 - j)
        if i <= 2: a, b = (s * 1.46, -.5 + 3.5 * i / 2), (s * DX, -.5 + 3.5 * i / 2)
        else: k = (i - 2) / 5; th = k * math.acos(1.62 / R); a = (s * (R * cos(th) - 1.62), 3 + R * sin(th)); b = (s * DX, 3 + (DZ - 3) * k / .6) if k <= .6 else (s * DX * (1 - (k - .6) / .4), DZ)
        x, h = a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v; return out * (WALL + .02) + tan * x + Ua * h, (x + 4, h)
    keep(face_to(grid('wall', fn, 14, 2, 'limestone_wall'), (0, 0, 3)))


def arch(out, tan, a, W, base, top, t, mat):
    """Pointed arch moulding on a wall: two jambs and two arcs."""
    d = WALL - t * .35; c = out * d
    for s in (-1, 1):
        stone((t, t * .9, top - base), c + tan * s * W + Ua * (base + top) / 2, mat, a, bev=.03, cut=1)
        n, R = 7, 2 * W
        for i in range(n):           # arc centred on the opposite jamb
            b0, b1 = 60 * i / n, 60 * (i + 1) / n; m = rad((b0 + b1) / 2); p = c + tan * (s * (-W + R * cos(m))) + Ua * (top + R * sin(m)); L = R * rad(60 / n) + .03
            o = box('v', (t, t * .9, L), (0, 0, 0), mat, bev=.025, density=32, seg=2); keep(place(o, p, a, 0, -s * math.degrees(m)))
    stone((t * 1.3, t * 1.3, t * 1.6), c + Ua * (top + 2 * W * sin(rad(60)) + .02), mat, a, bev=.05)


def make_door(out, tan, a, name):
    """Patina door leaf with the city emblem. The far one opens when the Mason falls."""
    before = len(parts); c = out * (WALL + .22); W, top = 1.85, 3.0
    def fn(u, v):
        x = (u - .5) * 2 * W; lim = top + math.sqrt(max((2 * 1.62) ** 2 - (min(abs(x), 1.5) + 1.62) ** 2, 0)); h = min(v * 5.9 - .45, lim - .1); p = c + tan * x + Ua * h; return p, (x, h)
    keep(face_to(grid('leaf', fn, 18, 24, 'patina'), (0, 0, 2)))
    for x in (-1.02, -.35, .35, 1.02): stone((.09, .12, 2.75), c - out * .04 + tan * x + Ua * 1.38, 'steel', a, bev=.02)
    for h in (.12, 1.05, 2.80): stone((2.5, .15, .13), c - out * .06 + Ua * h, 'steel', a, bev=.025)
    for x in (-1.02, -.35, .35, 1.02):
        for h in (1.05, 2.80): keep(lathe('b', [(.06, 0), (.06, .04), (.045, .06)], c - out * .12 + tan * x + Ua * h, -out, 'steel', 6, 32))
    e = c - out * .125; q = [e + tan * s * .62 + Ua * h for s, h in ((-1, 1.28), (1, 1.28), (1, 2.62), (-1, 2.62))]; me = bpy.data.meshes.new('em'); me.from_pydata([tuple(ROT @ p) for p in q], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap')
    for i, t in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = t
    o = bpy.data.objects.new('em', me); bpy.context.collection.objects.link(o); me.materials.append(material('emblem')); keep(face_to(o, (0, 0, 2)))
    g = parts[before:]; del parts[before:]; j = join(g, name); leaves.append(j)
    # a dark passage behind, so nothing bright leaks past the door
    for s, at in (((.4, 4.4, 7), tan * 2.3 + Ua * 2.6), ((.4, 4.4, 7), tan * -2.3 + Ua * 2.6), ((5, 4.4, .4), Ua * 6.2), ((5, 4.4, .4), Ua * -.22), ((5, .4, 7), out * 2.2 + Ua * 2.6))[3:4]: stone(s, out * (WALL + 2.35) + at, 'limestone_wall', a, bev=0)
    stone((3.4, 1.4, .36), out * (WALL - .25) + Ua * -.20, 'limestone_trim', a, bev=.04, cut=1); solid((3.4, 1.6, .36), out * (WALL - .3) + Ua * -.20, a)


leaves, pieces = [], []
STACKS = ((28, 7.5, 6), (-34, 7.6, 5), (163, 7.5, 5))      # Build.cs knows these angles and distances too


def vault():
    """Ribbed vault with its middle fallen in."""
    R0 = WALL / math.cos(math.pi / SIDES); rise = lambda s: SPRING + (CROWN - SPRING) * math.sin(s * math.pi / 2) ** .85; n1, n2 = _fb(3), _fb(5)
    gone = {1: .30, 2: .55, 3: .74, 0: .62, 4: .9, 5: 1.1, 6: 1.1, 7: .78}
    for k in range(SIDES):
        a0 = 360 / SIDES * k - 22.5
        def fn(u, v):
            a = a0 + u * 45; lim = WALL / math.cos(rad(a - a0 - 22.5)); r = lim + (RING - lim) * v; h = rise(v) + .55 * sin(math.pi * u) * sin(math.pi * v) ** .6; return aim(a, 0) * r + Ua * h, (u * 8 * (1 - .6 * v), v * 9.5)
        lim = gone[k]; o = grid('cell', fn, 18, 18, 'limestone_wall', lambda u, v: v < lim + .30 * (n1(u * 18 + k * 19, v * 18) - .5))
        m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .34; m.offset = 0; apply(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); keep(o)
        # ribs from each corner; some have snapped
        end = {0: .58, 1: .34, 2: .72, 3: 1}.get(k, 1); n = 14; pts = []
        for i in range(n + 1): v = i / n * end; pts.append(aim(a0, 0) * (R0 - .25 + (RING - R0 + .25) * v) + Ua * (rise(v) - .18))
        for p, q in zip(pts, pts[1:]): d = q - p; L = np.linalg.norm(d); o = box('rib', (.42, .46, L + .05), (0, 0, 0), 'limestone_trim', bev=.05, density=32, seg=2); keep(place(o, (p + q) / 2, a0 + 180, 90 - math.degrees(math.asin(d[2] / L))))
    for i in range(20):              # the part of the centre ring that still hangs on
        a = 110 + i * 9 + 22.5
        if a < 292: stone((.62, .6, .6), aim(a, 0) * RING + Ua * (CROWN - .1), yaw=a, bev=.06)


def _fb(seed):
    g = np.random.default_rng(seed).random((64, 64)); return lambda x, y: .55 * g[int(y) % 64, int(x) % 64] + .45 * g[int(y / 3) % 64, int(x / 3) % 64]


def moss_pad(at, r, n=5, flat_=1.0):
    c = np.array(at, float); blobs = [(c + [rng.normal(0, r * .5), rng.normal(0, r * .5), 0], r * rng.uniform(.45, .8)) for _ in range(n)]
    ragged = lambda p: r * .13 * (np.sin(5.1 * p[..., 0] / r + 2.6 * np.sin(2.3 * p[..., 1] / r + c[0])) + np.sin(5.9 * p[..., 1] / r + 2.2 * np.sin(2.9 * p[..., 0] / r + c[1])))
    o = sdf_mesh('moss', lambda p: smin(.12, *[ellipsoid(p, b, (q, q, q * .22)) for b, q in blobs]) + ragged(p), c - [r * 2.3, r * 2.3, .3], c + [r * 2.3, r * 2.3, .4], 'moss', .07, 32)
    for v in o.data.vertices: v.co.z = c[2] + (v.co.z - c[2]) * flat_
    keep(o)


def rubble():
    """Fallen vault stones, kept at the edge so they never trip a dodge."""
    for a, r, n in ((52, 10.3, 7), (104, 10.5, 6), (-62, 10.5, 4), (148, 10.6, 4)):
        for i in range(n):
            s = np.array([rng.uniform(.5, 1.05), rng.uniform(.4, .7), rng.uniform(.35, .6)]); p = aim(a + rng.normal(0, 4.5), 0) * (r + rng.normal(0, .35)); z = -.42 + s[2] / 2 - .05 + (.38 if i > n - 3 else 0)
            stone(s, p + Ua * z, 'limestone_trim' if i % 2 else 'limestone_plain', rng.uniform(0, 180), rng.normal(0, 9), rng.normal(0, 9), .07); solid(s, p + Ua * z, 0) if i < 4 else None
        moss_pad(aim(a, 0) * r + Ua * .02, .55)


def worksite():
    """What the Mason is doing: new paving laid, stock waiting, tidy for twenty-five years."""
    for n, (a, r, lay) in enumerate(STACKS):
        before = len(parts); yaw = a + 90; p = aim(a, 0) * r; R = body(yaw, 0, 0)
        for s in (-.45, .45): stone((.12, 1.0, .12), p + R[:, 0] * s + Ua * .06, 'rust', yaw, bev=.02)
        for z in range(lay):
            for ix in (-1, 1):
                for iy in (-.5, .5):
                    if z == lay - 1 and ix > 0 and iy > 0: continue
                    stone((.49, .49, .12), p + R[:, 0] * ix * .25 + R[:, 1] * iy * .5 + Ua * (.19 + z * .125), 'limestone_plain', yaw + rng.normal(0, 2.5), bev=.015)
        g = parts[before:]; del parts[before:]; pieces.append(join(g, f'Stack_{n}')); before = len(parts)
        for i in range(15):          # the same stack after the Mason has met it
            q = p + aim(rng.uniform(0, 360), 0) * rng.uniform(0, .95) ** .8; s = rng.uniform(.5, 1); flat = rng.random() < .7; stone((.49 * s, .40 * s, .12 if flat else .2), q + Ua * (.055 if i < 9 else .15), 'limestone_plain', rng.uniform(0, 360), rng.normal(0, 7), rng.normal(0, 7), bev=.02)
        g = parts[before:]; del parts[before:]; pieces.append(join(g, f'Rubble_{n}'))
    for i in range(9):               # loose stones set around the new paving
        a = i * 40 + 12; stone((.50, .50, .07), aim(a, 0) * (3.35 + .2 * (i % 2)) + Ua * .012, 'limestone_plain', a + rng.normal(0, 8), rng.normal(0, .8), rng.normal(0, .8), bev=.015)


def pipes():
    """City plumbing built into the stone, and the speakers that still play."""
    for k in range(SIDES):
        out, tan, a = side(k)
        for h, r, m in ((5.55, .13, 'patina'), (5.95, .08, 'steel_rust')):
            if k == 1 and h < 5.8: continue
            p = out * (WALL - .22) + Ua * h; L = half - .75; end = .15 if k in (3, 6) and h < 5.8 else 1; keep(rod('pipe', p - tan * L, p + tan * L * end, r, m, seg=12, density=32))
            if end < 1:              # snapped: the loose end hangs down
                q = p + tan * (L * end + .25) - Ua * .12; keep(rod('bent', q, q + tan * .55 - Ua * 1.25 - out * .18, r, 'rust', seg=12, density=32)); keep(rod('bent', p + tan * (L * .55), p + tan * L, r, m, seg=12, density=32))
            for s in (-.9, 0, .9) if end == 1 else (-.9, -.3, .95): keep(lathe('joint', [(r, 0), (r + .05, .01), (r + .05, .09), (r, .10)], p + tan * L * s * .8, tan, 'steel', 12, 32))
        if k in (3, 5):              # loudspeaker: a dented horn on a bracket
            p = out * (WALL - .15) + Ua * 4.55; d = unit(-out - Ua * .25); stone((.34, .25, .5), p, 'enamel', a, bev=.06)
            keep(lathe('horn', [(.08, 0), (.11, .25), (.19, .5), (.34, .68), (.52, .78), (.50, .79), (.32, .70), (.16, .5), (.05, .3)], p - out * .05, d, 'patina', 28, 32))
        if k in (1, 7, 3, 5):        # wall lamps: frosted tubes in patina cages
            for s in (-1, 1):
                p = out * (WALL - .30) + tan * s * 3.6 + Ua * 2.6; stone((.22, .30, .10), p - Ua * .40, 'patina', a, bev=.02); stone((.26, .34, .10), p + Ua * .42, 'patina', a, bev=.03)
                tube = rod('tube', p - Ua * .34, p + Ua * .36, .075, 'lamp' if (k, s) in ((1, -1), (5, 1), (3, 1)) else 'lamp_dead', seg=12)
                if (k, s) == (3, 1): tube.name = 'Tube'; pieces.append(tube)
                else: keep(tube)
                [keep(rod('bar', p + out * x + tan * y - Ua * .36, p + out * x + tan * y + Ua * .38, .013, 'steel', seg=6)) for x, y in ((-.11, -.09), (-.11, .09))]


def cables():
    """Torn power cables. Their ends spark in the game; Build.cs knows the same three places."""
    for k, x0, x1 in ((1, 1.6, 2.9), (5, -3.4, -2.0), (6, 2.8, 1.5)):
        out, tan, a = side(k); p0, p1 = out * (WALL - .25) + tan * x0 + Ua * 5.7, out * (WALL - .55) + tan * x1 + Ua * 2.7; last = None
        for j in range(11):
            s = j / 10; q = p0 + (p1 - p0) * np.array([s ** .8 if abs(v) > 1e-9 else 0 for v in (p1 - p0)]) + tan * (x1 - x0) * .25 * math.sin(s * math.pi); q[2] = p0[2] + (p1[2] - p0[2]) * s ** 1.35
            if last is not None: keep(rod('cable', last, q, .034, 'pupil', seg=7, cap=.2))
            last = q
        for d in (-.05, 0, .05): keep(rod('wire', last, last - Ua * .13 + tan * d - out * d * .6, .010, 'rust', seg=5))
        for x in (x0, x0 - 2.2): keep(rod('cable', out * (WALL - .25) + tan * x + Ua * (5.7 if x == x0 else 5.78), out * (WALL - .25) + tan * (x - 2.2) + Ua * 5.78, .034, 'pupil', seg=7, cap=.2)) if x == x0 else None


growing = []


def card(mat, top, along, down, width, length, bow=(0, 0, 0), n=5):
    """A cut-out leaf card that bends away from what it hangs on."""
    v, f, t = [], [], []; along, down, bow = unit(np.array(along, float)), unit(np.array(down, float)), np.array(bow, float)
    for j in range(n + 1):
        s = j / n
        for k in (-1, 1): v.append(np.array(top) + along * k * width / 2 + down * length * s + bow * math.sin(s * 2.6)); t.append(((k + 1) / 2, 1 - s))
    for j in range(n): f.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2))
    me = bpy.data.meshes.new('card'); me.from_pydata([tuple(ROT @ p) for p in v], [], f); uv = me.uv_layers.new(name='UVMap')
    for l in me.loops: uv.data[l.index].uv = t[l.vertex_index]
    me.materials.append(material(mat)); me.shade_smooth(); o = bpy.data.objects.new('card', me); bpy.context.collection.objects.link(o); growing.append(o)


def overgrowth():
    g = np.random.default_rng(77)
    for k in range(SIDES):
        out, tan, a = side(k)
        for x in np.arange(-half + .9, half - .6, 1.25):
            x += g.uniform(-.4, .4); L = g.uniform(2.2, 4.4); z = SPRING + g.uniform(-.25, .1)
            if k in (0, 4) and abs(x) < 2.1: L = min(L, 1.9)
            if g.random() < .84: card(f'ivy{g.integers(2)}', out * (WALL - .44) + tan * x + Ua * z, tan, -Ua, 2.0, L, -out * g.uniform(.05, .2))
            if g.random() < .5:
                n, low, L2 = g.integers(2), g.uniform(1.0, 3.0), g.uniform(1.6, 2.8)
                if k not in (0, 4) or abs(x + .5) > 2.6: card(f'ivy{n}', out * (WALL - .10) + tan * (x + .5) + Ua * (z - low), tan, -Ua, 1.7, L2, -out * .08)      # none in front of a doorway, where it would hang from nothing
        for _ in range(7):
            x = g.uniform(-half + .8, half - .8)
            if k in (0, 4) and abs(x) < 2.2: continue
            fern_at(out * (WALL - .34 - g.uniform(0, .2)) + tan * x + Ua * .22, g.uniform(.7, 1.25), g)
    for a, h, L in ((30, 8.9, 4.2), (62, 8.4, 3.6), (75, 8.7, 4.6), (118, 9.1, 3.4), (15, 9.3, 3.6), (200, 9.6, 3.2), (330, 9.4, 3.8)):
        up_ = {30: 1.2, 62: 1.3, 75: 1.3, 118: 1.1, 15: 1.0}.get(a, 0); p = aim(a, 0) * 8.55 + Ua * (h + up_); L += up_ * .8      # up to where the vault is
        for j in range(3): b = g.uniform(0, 180); card(f'ivy{j % 2}', p + np.array([g.normal(0, .4), g.normal(0, .4), g.uniform(-.3, .3)]), aim(b, 0), -Ua, 1.9, L * g.uniform(.7, 1.05))
    for a, r in ((50, 10.1), (55, 10.7), (101, 10.2), (108, 10.9), (-60, 10.3), (-66, 10.9), (146, 10.4), (152, 11), (20, 11), (-20, 10.9), (172, 10.8), (196, 10.8), (238, 10.6), (262, 11.1)): fern_at(aim(a, 0) * r + Ua * (-.05), g.uniform(.9, 1.4), g)


def fern_at(p, size, g):
    b = g.uniform(0, 180)
    for d in (0, 62, 121): w = aim(b + d, 0); card('fern', p + Ua * size * .86 + aim(b + d + 90, 0) * .05, w, -Ua, size * 1.25, size, n=2)


decals, spots = [], []


def decal(at, normal, size, i, spin):
    if any(np.linalg.norm(np.array(at) - p) < (size + z) * .46 for p, z in spots): return      # never overlap: avoids flicker
    spots.append((np.array(at), size))
    n = unit(np.array(normal, float)); t = unit(np.cross(n, [0, 0, 1.0]) if abs(n[2]) < .9 else np.array([1.0, 0, 0])); b = np.cross(n, t); c, s = cos(rad(spin)), sin(rad(spin)); t, b = t * c + b * s, b * c - t * s
    q = [np.array(at) + n * .016 + (t * x + b * y) * size / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; me = bpy.data.meshes.new('d'); me.from_pydata([tuple(ROT @ p) for p in q], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap')
    for k, w in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[k].uv = w
    o = bpy.data.objects.new('d', me); bpy.context.collection.objects.link(o); me.materials.append(material(i if isinstance(i, str) else f'moss_decal{i}')); decals.append(face_to(o, np.array(at) + n * 5))


def damage():
    """Cracks, and rust that has run down from the pipe joints. Drawn first, so moss grows around it."""
    g = np.random.default_rng(91)
    for k in range(SIDES):
        out, tan, a = side(k); cells = hole_cells(k); w, h = 2 * half / NU, HIGH / NV
        clear = lambda x, z, s: not any(abs((i + .5) * w - half - x) < s / 2 + w / 2 and abs(-.5 + (j + .5) * h - z) < s / 2 + h / 2 for i, j in cells) and not (k in (0, 4) and abs(x) < 2.0 + s / 2 and z < 5.9)
        for s in (-.72, 0, .72):
            x, z = (half - .75) * s * .8 / .8, 4.55
            if clear(x, z, 1.5): decal(out * (WALL + .02) + tan * x + Ua * z, -out, 1.5, 'rust_decal', 180)
        for _ in range(5):
            x, z, s = g.uniform(-half + 1, half - 1), g.uniform(2.2, 6), g.uniform(1.2, 2.2)
            if clear(x, z, s): decal(out * (WALL + .02) + tan * x + Ua * z, -out, s, f'crack_decal{g.integers(2)}', g.integers(4) * 90)
    for _ in range(18): decal(aim(g.uniform(0, 360), 0) * DECK * math.sqrt(g.uniform(.12, .9)), (0, 0, 1), g.uniform(1.4, 2.6), f'crack_decal{g.integers(2)}', g.integers(4) * 90)


def growth():
    for k in range(SIDES):           # moss creeps up from the water and down from the broken roof
        out, tan, a = side(k)
        for _ in range(7):
            x = rng.uniform(-half + .6, half - .6); low = rng.random() < .6; h = rng.uniform(.5, 2.3) if low else rng.uniform(4.2, 6.2)
            if k in (0, 4) and abs(x) < 2.3 or any(kk == k and math.hypot(x - hx, h - hz) < hr * 1.3 + 1.1 for kk, hx, hz, hr in HOLES): continue
            decal(out * (WALL + .02) + tan * x + Ua * h, -out, 2.0 * rng.uniform(.6, 1.2), rng.integers(3), rng.integers(4) * 90)
    for _ in range(26): r = DECK * math.sqrt(rng.uniform(.18, .94)); decal(aim(rng.uniform(0, 360), 0) * r, (0, 0, 1), 2.0 * rng.uniform(.5, 1.1), rng.integers(3), rng.integers(4) * 90)
    for k in range(SIDES):
        out, tan, a = side(k)
        for _ in range(3): moss_pad(out * (WALL - .30) + tan * rng.uniform(-half + 1, half - 1) + Ua * (-.20 if k not in (0, 4) else -.40), rng.uniform(.35, .6), 4)
    for _ in range(8): a = rng.uniform(0, 360); moss_pad(aim(a, 0) * (DECK - .2) + Ua * .0, rng.uniform(.3, .5), 4)
    for a, h, L in ((30, 8.4, 3.2), (62, 7.9, 2.6), (75, 8.2, 3.8), (118, 8.6, 2.2), (15, 8.8, 2.4)):      # hanging roots from the broken edge
        p = aim(a, 0) * 8.6 + Ua * h
        for j in range(4): q = p + np.array([rng.normal(0, .35), rng.normal(0, .35), 0]); keep(rod('root', q + Ua * .5, q - Ua * L * rng.uniform(.5, 1), .045, 'moss', .012, 7, density=32))


def build():
    material('col'); floor(); walls(); vault(); rubble(); worksite(); pipes(); cables(); damage(); growth(); overgrowth()
    solid((40, 32.9, 1), (0, 3.55, -.92), name='COL_bed'); d = lathe('COL_deck', [(DECK + .42, -.6), (DECK + .42, 0)], (0, 0, 0), Ua, 'col', 48, 32); cols.append(d)
    join(decals, 'Decals'); join(growing, 'Growth'); return [join(parts, 'Hall')] + leaves + pieces, bpy.data.objects['Water']


def shade(objs):
    """Bakes soft contact shadow into vertex colour, so corners sit dark without lightmaps."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.render.bake.target = 'VERTEX_COLORS'
    w = bpy.data.worlds.new('ao'); sc.world = w; w.light_settings.distance = 2.2
    for c in cols: c.hide_render = True
    for n in ('Water', 'Decals', 'Growth'): bpy.data.objects[n].hide_render = True
    for o in objs:
        for p in objs: p.hide_render = p.name.startswith('Stack_') if o.name.startswith('Rubble_') else p.name.startswith('Rubble_')
        at = o.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); o.data.color_attributes.active_color = at; o.data.color_attributes.render_color_index = 0
        for x in bpy.context.selected_objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    for n in ('Water', 'Decals', 'Growth'): bpy.data.objects[n].hide_render = False
    for p in objs: p.hide_render = False


PLAIN.update({'lamp_dead': (.20, .22, .20), 'lamp': (.75, .80, .72), 'water': (.10, .22, .21), 'col': (1, 0, 1)})
if __name__ == '__main__':
    reset(); objs, water = build()
    print('triangles', sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons))
    if len(sys.argv) > 1:
        from PIL import Image
        for c in cols + [p for p in pieces if p.name.startswith('Rubble')]: c.hide_render = True
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 640, 360; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = 1.3
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .62, .70, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.6
        l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = 9; l.data.color = (1, .93, .8); l.rotation_euler = (-ROT @ unit(np.array([.38, .12, 1]))).tolist() and Vector(ROT @ unit(np.array([.38, .15, 1.0]))).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(l)
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.lens = 24; sc.collection.objects.link(cam); sc.camera = cam; ims = []
        for p, t in (((0, -10.2, 2.2), (0, 3, 2.3)), ((6, 7, 2.5), (-4, -6, 2.5)), ((-7, -5, 2), (4, 6, 6)), ((3, -6, 3.5), (1, 6, .2))):
            a, b = Vector(ROT @ np.array(p, float)), Vector(ROT @ np.array(t, float)); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = '/tmp/_h.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open('/tmp/_h.png').convert('RGB'))
        s = Image.new('RGB', (1280, 720)); [s.paste(im, (i % 2 * 640, i // 2 * 360)) for i, im in enumerate(ims)]; s.save(sys.argv[1])
    else:
        shade(objs); export(os.path.join(TEX, '..', 'World', 'Hall.fbx'), anim=False)
