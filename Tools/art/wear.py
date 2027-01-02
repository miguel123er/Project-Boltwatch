"""What twenty-five years outside do to a robot: plates that hug a round body, holes torn into it with the works showing, moss, weeds, cables and letters. Used by the robots' own scripts."""
from rig import *

X, F, U = np.eye(3); BACK = np.linalg.inv(ROT)


def hug(profile):
    """Radius of a turned body at a height, from its own (radius, height) profile."""
    h = [p[1] for p in profile]; r = [p[0] for p in profile]; return lambda z: float(np.interp(z, h, r))


def shell(name, c, r, a0, a1, h0, h1, t, mat, squash=(1, 1), bev=.004, nu=None, nv=None, ragged=0, seed=0):
    """A plate bent round an upright body: from angle a0 to a1 (0 in front, to the right) and from height h0 to h1, t thick. r: radius, or a function of the height."""
    R = r if callable(r) else lambda z: r; nu = nu or max(2, round(abs(a1 - a0) / 9)); nv = nv or (max(2, round((h1 - h0) / .05)) if callable(r) else 1); g = np.random.default_rng(seed); v, f = [], []
    at = lambda a, h, k: np.array(c, float) + X * sin(rad(a)) * (R(h) + k) * squash[0] + F * cos(rad(a)) * (R(h) + k) * squash[1] + U * h
    low = g.uniform(-1, 0, nu + 1) * ragged
    for k in (-.008, t):
        for j in range(nv + 1):
            for i in range(nu + 1): v.append(at(a0 + (a1 - a0) * i / nu, h0 + low[i] * (1 - j / nv) + (h1 - h0) * j / nv, k))
    w = nu + 1; n = w * (nv + 1)
    for j in range(nv):
        for i in range(nu): q = [j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i]; f += [q, [n + x for x in reversed(q)]]
    rim = [i for i in range(nu)] + [nu + w * j for j in range(nv)] + [nv * w + i for i in range(nu, 0, -1)] + [w * j for j in range(nv, 0, -1)]; f += [[a, b, n + b, n + a] for a, b in zip(rim, rim[1:] + rim[:1])]
    o = mesh_obj(name, v, f, mat); bevel(o, bev, 1, 40) if bev else None; box_uv(o.data, 64); return o


def rivets(name, c, r, spots, mat='steel', size=.014, squash=(1, 1)):
    """spots: (angle, height) on the same body."""
    R = r if callable(r) else lambda z: r; out = []
    for i, (a, h) in enumerate(spots):
        d = X * sin(rad(a)) * squash[0] + F * cos(rad(a)) * squash[1]; out.append(lathe(f'{name}{i}', [(size, -.006), (size, .004), (size * .55, .011)], np.array(c, float) + d * R(h) + U * h, unit(X * sin(rad(a)) / squash[0] + F * cos(rad(a)) / squash[1]), mat, 8))
    return out


def tear(o, at, size, seed=0, cell=.024, curl=.022, thick=.012, rim='rust', out=None):
    """Rips a ragged hole into a shell. at: its middle on the surface, size: half its width and half its height. The sheet round it bends outwards, and its edge has rusted."""
    at = np.array(at, float); g = np.random.default_rng(seed); k = g.uniform(0, 6, 4); me = o.data; bm = bmesh.new(); bm.from_mesh(me); T = Matrix(BACK.tolist()); bm.transform(T.to_4x4()); big = max(size) * 1.7
    for _ in range(7):
        es = [e for e in bm.edges if e.calc_length() > cell and ((np.array((e.verts[0].co + e.verts[1].co) / 2) - at) ** 2).sum() ** .5 < big + e.calc_length() * .5 and min(((np.array(x.co) - at) ** 2).sum() ** .5 for x in e.verts) < big + .05]
        if not es: break
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); out = unit(at - np.array([0, 0, at[2]])) if out is None else unit(out); side = unit(np.cross(U, out)); up = np.cross(out, side)
    def far(p): d = np.array(p) - at; x, y, z = d @ side / size[0], d @ up / size[1], d @ out; a = math.atan2(y, x); return (math.hypot(x, y) / (1 + .22 * sin(3 * a + k[0]) + .16 * sin(5 * a + k[1]) + .10 * sin(9 * a + k[2])) if z > -.5 * max(size) - .06 else 9)
    if rim not in [m.name for m in me.materials]: me.materials.append(material(rim))
    ri = [m.name for m in me.materials].index(rim); bmesh.ops.delete(bm, geom=[f for f in bm.faces if far(f.calc_center_median()) < 1], context='FACES')
    for f in bm.faces:
        if far(f.calc_center_median()) < 1.22: f.material_index = ri
    for v in bm.verts:
        q = far(v.co)
        if q < 1.5: v.co += Vector(out * curl * (1.5 - q) * g.uniform(.4, 1.5))
    bm.transform(T.inverted().to_4x4()); bm.to_mesh(me); bm.free(); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = thick; m.offset = -1; m.material_offset_rim = 0; apply(o); o.data.shade_smooth(); w = o.modifiers.new('w', 'EDGE_SPLIT'); w.split_angle = rad(50); apply(o); box_uv(o.data, 64); return o


def moss(name, at, r, step=.014, out=U):
    """A cushion of moss. r: its half sizes."""
    at, r = np.array(at, float), np.array(r, float); k = at.sum() * 7; return sdf_mesh(name, lambda p: ellipsoid(p, at, r) + .010 * np.sin(p[:, 0] * 62 + k + 2 * np.sin(p[:, 1] * 41)) * np.sin(p[:, 1] * 53 + k) * np.cos(p[:, 2] * 47), at - r * 1.5 - .02, at + r * 1.5 + .02, 'moss', step)


def weed(name, at, n, h, seed=0, lean=(0, 0, 0)):
    """Blades of grass that found a crack."""
    g = np.random.default_rng(seed); out = []
    for i in range(n):
        a = g.uniform(0, 360); d = aim(a, 0); l = h * g.uniform(.55, 1.1); b = np.array(at, float) + d * g.uniform(0, .02); m = b + U * l * .6 + d * l * .22 + np.array(lean) * l * .4; e = m + U * l * .22 + d * l * .42 + np.array(lean) * l * .5; out += [rod(f'{name}{i}', b, m, .0075, 'moss', .0055, seg=5), rod(f'{name}_{i}', m, e, .0055, 'moss', .0015, seg=5)]
    return out


def cable(name, pts, r=.012, mat='pupil', sag=0, n=6, seg=7):
    """A cable through points, hanging a little between them."""
    pts = [np.array(p, float) for p in pts]; path = []
    P = [2 * pts[0] - pts[1]] + pts + [2 * pts[-1] - pts[-2]]
    for i in range(1, len(P) - 2):
        for j in range(n): t = j / n; a, b, c, d = P[i - 1:i + 3]; path.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) - U * sag * 4 * t * (1 - t))
    path.append(pts[-1]); v, f = [], []; x = unit(np.cross(path[1] - path[0], U + .01))
    for i, p in enumerate(path):
        y = unit(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]); x = unit(x - y * (x @ y)); z = np.cross(x, y); v += [p + r * (x * cos(2 * math.pi * j / seg) + z * sin(2 * math.pi * j / seg)) for j in range(seg)]
    for i in range(len(path) - 1): f += [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for j in range(seg)]
    f += [list(range(seg)), list(range((len(path) - 1) * seg, len(path) * seg))]; return mesh_obj(name, v, f, mat)


def letter(name, at, R, w=.15, h=.10, mat='paper'): return box(name, (w, .006, h), at, mat, R, .002, seg=1)
