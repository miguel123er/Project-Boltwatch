"""Armour for the two heroes, built from robots' parts after the approved drawings (concept art made with Codex, see CREDITS.md).
Every set has four places: head, torso (with shoulders and back), arms, legs. Each place is its own mesh on hero.py's skeleton.
Weight runs through a steel frame: bars are bolted to each other, never strapped. Joints stay free where the body bends.
Look: python armour.py look sheet.png man|woman breaker view,view size      views as in people.py
Game: python armour.py export ../../Game/Assets/Art/Armour/Armour.fbx    and    python armour.py icons ../../Game/Assets/Art/Armour/Icons"""
import sys
from people import *

PLACES = ('head', 'torso', 'arms', 'legs')
METAL, IRON, STONE, BLACK = 'armour_steel', 'steel_rust', 'armour_stone', 'armour_iron'
# What each set takes away from the plain outfit and what it puts there (names from people.model), for every place. Everything not named stays.
SWAP = {'breaker': dict(torso=('braces tails', 'tails_out'), legs=('trousers', 'tucked')),
        'mason': dict(head=('hair', ''), torso=('braces tails pouches', ''), legs=('trousers boots', 'tucked')),
        'drummer': dict(head=('hair', 'hair_flat'), torso=('braces tails pouches', ''), legs=('trousers boots', 'tucked')),
        'courier': dict(head=('hair', 'hair_flat'), torso=('braces tails pouches', ''), legs=('trousers boots', 'tucked')),
        'polisher': dict(head=('hair', 'hair_flat'), torso=('braces tails pouches', ''), legs=('trousers boots', 'tucked'))}


class Helped:
    """hero.py's skeleton with a few helper bones that only armour hangs on. The game moves them the same way (Armour.cs).
    pauldron: turns half the way with the upper arm, so a shoulder block rises in a swing and never shrinks.
    fauld_f, fauld_b: the front of a plate skirt goes forward with the thigh, the back of it backward, both aside with it, so no leg comes through."""
    SHOULDER, SKIRT = .5, .92
    def __init__(s, rig, rest):
        s.rig, s.stance = rig, rig.stance; s.parents = dict(rig.parents); s.rest = rig.solve(rest); s.d = rig.d
        for S in 'LR': s.parents.update({f'pauldron.{S}': f'clavicle.{S}', f'fauld_f.{S}': 'pelvis', f'fauld_b.{S}': 'pelvis'})
    def solve(s, q):
        out = s.rig.solve(q); R0 = lambda b: s.rest[b][0]
        for S in 'LR':
            Dc, Du = out['chest'][0] @ R0('chest').T, out[f'upperarm.{S}'][0] @ R0(f'upperarm.{S}').T; m = Matrix((Dc.T @ Du).tolist()).to_quaternion(); k = Matrix.Identity(3).to_quaternion().slerp(m, s.SHOULDER).to_matrix()
            out[f'pauldron.{S}'] = (Dc @ np.array(k), out[f'upperarm.{S}'][1], .1)
            Dp = out['pelvis'][0] @ R0('pelvis').T; d, d0 = Dp.T @ out[f'thigh.{S}'][0][:, 1], R0(f'thigh.{S}')[:, 1]; a = math.atan2(d[1], -d[2]) - math.atan2(d0[1], -d0[2])
            a = (a + math.pi) % (2 * math.pi) - math.pi; k = -1 if S == 'L' else 1; side = np.clip(math.asin(np.clip(d[0] * k, -1, 1)) - math.asin(d0[0] * k), 0, .8) * .8
            if a < -2.2: a += 2 * math.pi                         # a knee drawn up past the head is still a leg in front
            for n, v in (('fauld_f', max(0, a)), ('fauld_b', min(0, a) + max(0, a - 1.0) * .8)): out[f'{n}.{S}'] = (Dp @ ry(-k * side) @ rx(v * s.SKIRT), out[f'thigh.{S}'][1], .1)
        return out


class Suit:
    """Collects the pieces of one set for one hero. All measures come from the body, so both heroes get armour that sits."""
    def __init__(s, arm, P, who):
        s.arm, s.P, s.who, s.w, s.made = arm, P, who, WHO[who], {p: [] for p in PLACES}; s.zs, s.ws, s.ds = (np.array(k) for k in zip(*s.w['torso'])); s.slim = .93 if who == 'woman' else 1
    def o(s, b): return s.P[b][1]
    def ax(s, b): return s.P[b][0][:, 1]
    def put(s, place, ob, bones):
        """bones: one name, a dict of name and share, a list to spread over, or a function from a point to such a dict."""
        if isinstance(bones, str): rigid(ob, s.arm, bones)
        elif isinstance(bones, dict):
            for b, k in bones.items(): ob.vertex_groups.new(name=b).add(list(range(len(ob.data.vertices))), k, 'REPLACE')
            attach(ob, s.arm)
        elif callable(bones):
            for v in ob.data.vertices:
                for b, k in bones(ROT.T @ np.array(v.co)).items(): (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([v.index], k, 'REPLACE')
            attach(ob, s.arm)
        else: supple(ob, s.arm, s.P, list(bones), rounds=3)
        s.made[place].append(ob); return ob
    def skin(s, x, z, side, lift=0.0):
        """A point on the coat, side 1 in front and -1 behind, lifted off it."""
        a, b = np.interp(z, s.zs, s.ws), np.interp(z, s.zs, s.ds); y = b * max(0, 1 - min(1, abs(x) / a) ** 2.3) ** (1 / 2.3); bust = .034 * math.exp(-((z - 1.215) / .065) ** 2) * math.exp(-((abs(x) - .06) / .06) ** 2) if s.w['bust'] and side > 0 else 0; return V(x, side * (y + bust + lift), z)


    def at(s, bone, ref=X):
        """A limb's own axes: x to the side of ref, y the third way (forward on a leg, the back of the hand on an arm), z up the limb. Returns the joint and the axes."""
        z = -s.ax(bone); x = unit(ref - z * (ref @ z)); return s.o(bone), np.column_stack([x, np.cross(z, x), z])
    def spread(s, z):
        """Which bones of the trunk carry a rigid piece at this height."""
        if z < 1.06: k = np.clip((z - .96) / .10, 0, 1); return {'pelvis': 1 - k, 'spine': k} if 0 < k < 1 else 'pelvis' if k == 0 else 'spine'
        k = np.clip((z - 1.06) / .12, 0, 1); return {'spine': 1 - k, 'chest': k} if 0 < k < 1 else 'spine' if k == 0 else 'chest'


_lathe = lathe
def lathe(name, profile, at, axis, mat, seg=28, density=64, squash=(1, 1), ref=(1, 0, 0)):
    """Small turned parts stay simple: flat facets instead of broken edges."""
    if max(r for r, _ in profile) * max(squash) > .030: return _lathe(name, profile, at, axis, mat, seg, density, squash, ref)
    ax_ = unit(np.array(axis, float)); Fr = frame(ax_, np.array(ref, float) if abs(ax_ @ np.array(ref, float)) < .95 else F); n = len(profile); v = [Fr @ np.array([cos(2 * math.pi * i / seg) * r * squash[0], h, sin(2 * math.pi * i / seg) * r * squash[1]]) + np.array(at) for r, h in profile for i in range(seg)]
    f = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(n - 1) for i in range(seg) if profile[j] != profile[j + 1]] + [tuple(range(seg))] * (profile[0][0] > 0) + [tuple(range((n - 1) * seg, n * seg))] * (profile[-1][0] > 0)
    o = mesh_obj(name, v, f, mat, density, smooth=seg >= 10 and max(r for r, _ in profile) > .012); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(o.data); bm.free(); return o
def rod(name, a, b, r, mat, r2=None, seg=16, cap=.35, density=64):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); r2 = r if r2 is None else r2; return lathe(name, [(r * .75, 0), (r, r * cap), (r2, L - r2 * cap), (r2 * .75, L)], a, b - a, mat, seg, density)


def hull(pts, mat, bev=.005, seg=1):
    """The smallest solid around some points, edges broken."""
    bm = bmesh.new(); [bm.verts.new(p) for p in np.array(pts, float)]; r = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=rad(2), verts=bm.verts[:], edges=bm.edges[:]); bm.verts.index_update(); v = [np.array(x.co) for x in bm.verts]; f = [tuple(x.index for x in q.verts) for q in bm.faces]; bm.free()
    o = mesh_obj('hull', v, f, mat); bevel(o, bev, seg, 20); box_uv(o.data, 64); return o


def prism(line, at, R, deep, mat, bev=.005, seg=1):
    """A plate cut along a line of (x, z) points, 'deep' thick along its own y, which is the middle of it."""
    n = len(line); v = [np.array(at) + R @ V(x, y * deep / 2, z) for y in (-1, 1) for x, z in line]; f = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = mesh_obj('prism', v, f, mat); bevel(o, bev, seg, 25); box_uv(o.data, 64); return o


def stone(size, at, R=np.eye(3), seed=0, mat=STONE, chip=.016, bev=.005, lean=None):
    """A hewn block: every corner knocked off a little differently. lean(corner) moves a corner first."""
    r = random.Random(seed); pts = []
    for c in np.array(np.meshgrid((-1, 1), (-1, 1), (-1, 1))).reshape(3, -1).T:
        p = c * np.array(size) / 2
        for i in range(3): q = p.copy(); q[i] -= c[i] * min(chip * r.uniform(.35, 1.7), size[i] * .3); pts.append(q + (lean(c) if lean else 0))
    return hull([np.array(at) + R @ p for p in pts], mat, bev)


def sheet(grid, thick, mat, smooth=True):
    """A bent plate from rows of points, thick to both sides."""
    g = np.array(grid, float); n, m = g.shape[:2]; du, dv = np.gradient(g, axis=0), np.gradient(g, axis=1); nr = np.cross(du, dv); nr /= np.maximum(np.linalg.norm(nr, axis=2, keepdims=True), 1e-9); v = [*(g + nr * thick / 2).reshape(-1, 3), *(g - nr * thick / 2).reshape(-1, 3)]; N = n * m; i_ = lambda i, j: i * m + j; f = []
    for i in range(n - 1):
        for j in range(m - 1): q = (i_(i, j), i_(i, j + 1), i_(i + 1, j + 1), i_(i + 1, j)); f += [q, tuple(N + k for k in q[::-1])]
    edge = [i_(0, j) for j in range(m)] + [i_(i, m - 1) for i in range(1, n)] + [i_(n - 1, j) for j in range(m - 2, -1, -1)] + [i_(i, 0) for i in range(n - 2, 0, -1)]
    f += [(a, N + a, N + b, b) for a, b in zip(edge, edge[1:] + edge[:1])]; o = mesh_obj('sheet', v, f, mat); bevel(o, min(.0025, thick * .3), 1, 50); box_uv(o.data, 64); return o


def along(pts, n):
    """Even steps on a smooth line through some points."""
    pts = np.array(pts, float); m = len(pts); P = []
    for u in np.linspace(0, m - 1, 160):
        i = min(int(u), m - 2); f = u - i; a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, m - 1)]; P.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    P = np.array(P); L = np.append(0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))); t = np.linspace(0, L[-1], n); return np.column_stack([np.interp(t, L, P[:, i]) for i in range(3)]), t


def pipe(pts, radius, mat, seg=12, n=24, steps=None):
    """A round pipe along a line; radius is a number or a function of the way along it in metres and the whole length."""
    P, t = along(pts, n); T = np.gradient(P, axis=0); v, f = [], []; u = unit(np.cross(T[0], X if abs(unit(T[0])[0]) < .8 else F))
    for p, d, l in zip(P, T, t):
        d = unit(d); u = unit(u - d * (u @ d)); w = np.cross(d, u); r = radius(l, t[-1]) if callable(radius) else radius; v += [p + (u * cos(2 * math.pi * i / seg) + w * sin(2 * math.pi * i / seg)) * r for i in range(seg)]
    f = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(n - 1) for i in range(seg)] + [tuple(range(seg)), tuple(range((n - 1) * seg, n * seg))]; return mesh_obj('pipe', v, f, mat)


def hose(pts, r, mat='armour_rubber', rib=.18, pitch=.024, seg=12, swell=lambda k: 1):
    """A ribbed hose: round folds close to each other, deep grooves between them."""
    L = along(pts, 8)[1][-1]; n = max(2, round(L / pitch)); return pipe(pts, lambda l, L: r * swell(l / L) * (1 - rib + rib * abs(sin(math.pi * n * l / L)) ** .55), mat, seg, n * 5 + 1)


def coil(a, b, r, wire, turns, mat=METAL, seg=6):
    """A spring between two points."""
    a, b = np.array(a, float), np.array(b, float); d = unit(b - a); u = unit(np.cross(d, X if abs(d[0]) < .8 else F)); w = np.cross(d, u); n = int(turns * 11) + 1; c = lambda t: a + (b - a) * t + (u * cos(2 * math.pi * turns * t) + w * sin(2 * math.pi * turns * t)) * r; v = []
    for t in np.linspace(0, 1, n): p = c(t); e = unit(c(t + 1e-3) - c(t - 1e-3)); o_ = unit(p - a - d * ((p - a) @ d)); z = np.cross(e, o_); v += [p + (o_ * cos(2 * math.pi * i / seg) + z * sin(2 * math.pi * i / seg)) * wire for i in range(seg)]
    return mesh_obj('coil', v, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(n - 1) for i in range(seg)] + [tuple(range(seg)), tuple(range((n - 1) * seg, n * seg))], mat)


def cut_(w, h, c): return [(-w / 2 + c, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c)]


def dial(at, n, up, r, hand=40):
    """A pressure gauge: rim, pale face with marks, a hand."""
    n = unit(np.array(n, float)); z = unit(np.array(up, float) - n * (np.array(up, float) @ n)); x = np.cross(n, z); out = [_lathe('rim', [(r * .80, -.006), (r * 1.10, -.006), (r * 1.14, .004), (r * 1.06, .011), (r * .88, .011), (r * .86, .005)], at, n, BLACK, 20), _lathe('face', [(r * .90, .002), (r * .90, .0055), (0, .006)], at, n, 'paper', 18)]
    R = np.column_stack([x, n, z])
    for a in range(-120, 121, 40): e = R @ V(sin(rad(a)), 0, cos(rad(a))); out.append(box('mark', (.0032, .002, r * .20), at + n * .0068 + e * r * .68, 'armour_rubber', np.column_stack([np.cross(n, e), n, e]), 0))
    e = R @ V(sin(rad(hand)), 0, cos(rad(hand))); out += [box('hand', (.0042, .0024, r * .78), at + n * .0085 + e * r * .24, 'armour_rubber', np.column_stack([np.cross(n, e), n, e]), 0), ball('pin', at + n * .008, .005, IRON, seg=8)]; return out


def sole(s, S, mat, wide=.066, long_=.182, back=-.108, high=.036, cleats=True):
    """A thick sole under the foot, cut into cleats at the edge."""
    R, an, _ = s.P[f'foot.{S}']; out = []; line = [(x * wide * w, y) for y, w in ((back, .55), (back + .025, .88), (-.02, .90), (.07, 1.0), (.125, .98), (.160, .72), (long_, .30)) for x in (1,)]; ring_ = line + [(-x, y) for x, y in line[::-1]]
    Q = np.column_stack([R[:, 0], R[:, 2], R[:, 1]]); out.append(prism([(x, y) for x, y in ring_], an + R @ V(0, 0, -.090 + high / 2 + .010), Q, high - .010, mat, .004))
    if cleats:
        for y in (-.085, -.045, .035, .080, .125): out += [box('cleat', (.030, .026, .014), an + R @ V(x * (wide * .93 - .016), y, -.0845), mat, R, .003, seg=1) for x in (-1, 1)]
    else: out.append(prism([(x * .96, y * .97) for x, y in ring_], an + R @ V(0, 0, -.085), Q, .010, mat, .002))
    return out


def boot(s, S, mat, trim, shell=None):
    """A plated boot: round cap, two plates that slide over each other at the ankle, a thick sole."""
    R, an, _ = s.P[f'foot.{S}']; b = f'foot.{S}'; q = lambda x, y, z: an + R @ V(x, y, z)
    def form(p): m = (p - an) @ R; d = smin(.03, ellipsoid(m, (0, .098, -.034), (.064, .078, .050)), capsule(m, V(0, -.040, -.020), V(0, .050, -.022), .060, .056)); d = smin(.03, d, capsule(m, V(0, -.014, .0), V(0, -.010, .075), .062, .064)); return np.maximum(np.maximum(d, -.062 - m[:, 2]), m[:, 2] - .085)
    out = [lighten(sdf_mesh('foot', form, an - V(.11, .14, .09), an + V(.11, .21, .11), mat, .0062), .25)]
    for y, z, r, tilt in ((.055, .010, .066, 38), (.022, .050, .069, 22)):
        pts, nn = [], []
        for a in np.linspace(-88, 88, 11): v = V(sin(rad(a)), 0, cos(rad(a))); c = q(0, y - .012 * (abs(a) / 88) ** 2, z - .046); w = R @ rx(rad(-tilt)) @ v; pts.append(c + w * r * (1 if abs(a) < 60 else 1.0)); nn.append(w)
        out.append(bar(pts, nn, .040, .009, trim))
    return [(o, b) for o in out + sole(s, S, shell or trim)]


def rail(a, b, n, wide, thick, mat=BLACK): return bar([a, b], [n, n], wide, thick, mat)


def ring(at, d, r, rr, mat, n=26, sq=1.0):
    """A round hoop."""
    return lathe('hoop', [(r + rr * cos(a), rr * sq * sin(a)) for a in np.linspace(-math.pi, math.pi, 9)], at, d, mat, n)


def bar(pts, out, wide, thick, mat, cut=.16):
    """Flat steel bent along a line, edges broken. out: per point the way its flat side looks."""
    pts, out = [np.array(p, float) for p in pts], [unit(np.array(n, float)) for n in out]; n = len(pts); v, f = [], []; w, t = wide / 2, thick / 2; c = min(wide, thick) * cut; shape = [(-w + c, t), (w - c, t), (w, t - c), (w, -t + c), (w - c, -t), (-w + c, -t), (-w, -t + c), (-w, t - c)]; m = len(shape)
    for i in range(n):
        d = unit(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]); o_ = unit(out[i] - d * (out[i] @ d)); s = np.cross(d, o_); v += [pts[i] + s * a + o_ * b for a, b in shape]
    for i in range(n - 1): f += [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for k in range(m)]
    f += [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]; o = mesh_obj('bar', v, f, mat, smooth=False); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o


def bolt(at, d, r=.0085, mat=IRON):
    """A hexagon head on a washer."""
    d = unit(np.array(d, float)); return lathe('bolt', [(0, -.004), (r * 1.45, -.004), (r * 1.45, .0015), (r, .0016), (r, r * .75), (r * .82, r * .95), (0, r * .95)], at, d, mat, 6)


def block(at, n, up, size, mat=METAL, bolts=1, r=.0085):
    """A joint of the frame: a cast block with its bolt."""
    n = unit(np.array(n, float)); z = unit(np.array(up, float) - n * (np.array(up, float) @ n)); R = np.column_stack([np.cross(n, z), n, z]); return [box('joint', size, at, mat, R, min(size) * .16, seg=2)] + [bolt(at + n * (size[1] / 2) + z * (i - (bolts - 1) / 2) * size[2] * .5, n, r) for i in range(bolts)]


def tube(at, d, rows, mat, n=26): return lathe('tube', rows, at, d, mat, n)


def sleeve_(s, place, bone, a, b, r0, r1, ring, mat, rivets=8, thick=.007, wide=.036):
    """A piece of pipe around a limb, from a to b along its bone, with a riveted ring at each end."""
    at, d = s.o(bone), s.ax(bone); L = b - a; s.put(place, tube(at + d * a, d, [(r0 - thick, .004), (r0, 0), ((r0 + r1) / 2 + .002, L / 2), (r1, L), (r1 - thick, L - .004), (r0 - thick, .004)], mat), bone)
    n1 = unit(np.cross(d, F)); n2 = np.cross(d, n1)
    for t, r in ((a, r0), (b - wide, r1)):
        s.put(place, tube(at + d * t, d, [(r - thick, -.004), (r + ring * .8, -.004), (r + ring, .0), (r + ring, wide), (r + ring * .8, wide + .004), (r - thick, wide + .004), (r - thick, -.004)], METAL), bone)
        for i in range(rivets): u = 2 * math.pi * (i + .5) / rivets; q = n1 * sin(u) + n2 * cos(u); s.put(place, ball('rivet', at + d * (t + wide / 2) + q * (r + ring), .0062, IRON, seg=8), bone)
    return at, d, n1, n2


def damper(s, place, bone, p, q, r=.013, out=X):
    """A shock absorber between two eyes."""
    d = unit(q - p); L = np.linalg.norm(q - p)
    for e in (p, q): [s.put(place, x, bone) for x in block(e - out * .010, out, d, (.032, .040, .034), METAL, 1, .0075)]
    s.put(place, rod('rod', p + d * .012, p + d * L * .55, r * .55, METAL, seg=10), bone); s.put(place, tube(p + d * L * .42, d, [(r * .5, 0), (r, .004), (r, L * .50), (r * .7, L * .52), (0, L * .52)], 'armour_teal', 12), bone)


# ------------------------------------------------------------------ the sets
def breaker(s):
    """The set one begins with: a small steel frame with a vent at the back, caps on the shoulders, pipe on forearms and shins."""
    T = 'torso'; ends = {}
    for k in (-1, 1):
        x0, x1 = k * np.interp(1.05, s.zs, s.ws) * .66, k * .121 * s.slim
        zs = (1.035, 1.10, 1.17, 1.24, 1.30, 1.355); xs = np.linspace(x0, x1, len(zs)); top = s.o('upperarm.R')[2] + .100 - .004 * (s.who == 'woman'); front = [s.skin(x, z, 1, .016) for x, z in zip(xs, zs)]; back = [s.skin(x, z, -1, .016) for x, z in zip(xs, zs)]
        ends[k] = (front[4], back[4]); over = [V(x1 * 1.01, .060, top - .020), V(x1 * 1.02, .020, top), V(x1 * 1.02, -.030, top - .002), V(x1 * 1.01, -.068, top - .024)]
        pts = front + over + back[::-1]; mid = lambda p: V(p[0] * .8, 0, min(p[2], 1.30)); nrm = [unit(p - mid(p)) for p in pts]; s.put(T, bar(pts, nrm, .034, .013, METAL), ['pelvis', 'spine', 'chest'])
        for side, line in ((1, front), (-1, back)):
            for i, b in ((0, 'pelvis'), (2, 'spine'), (4, 'chest')): [s.put(T, q, b if b != 'spine' else {'spine': .7, 'chest': .3}) for q in block(line[i] + unit(line[i] - mid(line[i])) * .004, unit(line[i] - mid(line[i])), line[i + 1] - line[i], (.050, .030, .050))]
    z = 1.30; a, b = s.skin(-.100 * s.slim, z, 1, .018), s.skin(.100 * s.slim, z, 1, .018); m = (a + b) / 2; m[1] = s.skin(0, z, 1, .020)[1] + .004; s.put(T, bar([a, (a + m) / 2 + F * .006, m, (b + m) / 2 + F * .006, b], [F] * 5, .034, .013, METAL), 'chest')
    # the vent between the bars behind
    c = s.skin(0, 1.235, -1, .030); R = np.column_stack([-X, -F, U]); R = rx(rad(6)) @ R; w, h, t = .092 * s.slim, .070, .026
    for x, zz, sz in ((0, h - .012, (2 * w, t, .024)), (0, -h + .012, (2 * w, t, .024)), (w - .013, 0, (.026, t, 2 * h)), (-w + .013, 0, (.026, t, 2 * h))): s.put(T, box('vent', sz, c + R @ V(x, 0, zz), METAL, R, .006, seg=2), 'chest')
    s.put(T, box('dark', (2 * w - .03, t * .4, 2 * h - .03), c - R[:, 1] * .006, 'armour_rubber', R, .002, seg=1), 'chest')
    for i in range(4): s.put(T, box('slat', (2 * w - .044, t * .55, .013), c + R @ V(0, .003, -.0375 + .025 * i), METAL, R @ rx(rad(-24)), .003, seg=2), 'chest')
    for x in (-1, 1):
        for zz in (-1, 1): s.put(T, bolt(c + R @ V(x * (w - .013), t / 2, zz * (h - .013)), R[:, 1], .0075), 'chest')
    # shoulders: a cap, two plates that slide under it, two ribs that carry it to the frame
    for S, k in (('L', -1), ('R', 1)):
        at = s.o(f'upperarm.{S}') + V(-k * .012, -.004, .004); d = unit(V(k * .93, 0, -.37)); half = f'pauldron.{S}'; r = .126 * s.slim
        def cap(p, a0, a1, rr, th, squash=1.0):
            q = p - at; t = q @ d; n = np.linalg.norm(q * V(1, 1, 1), axis=1); e = q - np.outer(t, d); up = e @ unit(U - d * (U @ d)); return smax(.004, np.maximum(n - rr, rr - th - n), np.maximum(np.maximum(a0 - t, t - a1), -up * .9 - .032))
        s.put(T, lighten(sdf_mesh('Cap', lambda p: cap(p, .004, .2, r, .010), at - .16, at + .16, 'armour_teal', .0056), .25), half)
        e = s.ax(f'upperarm.{S}'); up = unit(U - e * (U @ e)); sd = np.cross(e, up); low = f'pauldron.{S}'
        for i, (rr, t) in enumerate(((r * .97, .064), (r * .91, .104))):        # two bent plates slide under each other down the arm, the lower edge of each stands off
            A = at + e * t; pts, nn = [], []
            for a in np.linspace(-112, 112, 17): q = up * cos(rad(a)) + sd * sin(rad(a)); pts.append(A + q * rr - e * .020 * abs(a / 112) ** 2); nn.append(q - e * .34)
            s.put(T, bar(pts, nn, .052, .009, 'armour_cream'), low); s.put(T, bar([p + unit(n) * .002 + e * .022 for p, n in zip(pts, nn)], nn, .012, .014, 'armour_cream'), low)
            for a in (-84, 84): q = up * cos(rad(a)) + sd * sin(rad(a)); s.put(T, bolt(A + q * (rr + .005) - e * .016, q - e * .34, .0062), low)
        # two ribs rise from the frame's top joint, lie over the cap and come down to the joint behind
        P0, P1 = ends[k]; slide = lambda a, b, t: (lambda w: (a * sin((1 - t) * w) + b * sin(t * w)) / sin(w))(math.acos(np.clip(a @ b, -1, 1)))
        for lean, rr in ((-.10, r + .012), (.30, r + .007)):
            tp = unit(unit(U - d * (U @ d)) + d * lean); q0, q1 = P0 - at, P1 - at; n0, n1 = np.linalg.norm(q0), np.linalg.norm(q1); pts = [at + slide(unit(q0), tp, t) * (n0 + (rr - n0) * min(1, t * 2.2)) for t in np.linspace(0, 1, 9)] + [at + slide(unit(q1), tp, t) * (n1 + (rr - n1) * min(1, t * 2.2)) for t in np.linspace(1, 0, 9)[1:]]
            def share(p, S=S): t = .9 * np.clip((p[2] - 1.31) / .09, 0, 1); return {'chest': 1 - t, f'pauldron.{S}': t}
            s.put(T, bar(pts, [p - at for p in pts], .028, .015, METAL), share)
            for m in (4, 12): s.put(T, bolt(pts[m] + unit(pts[m] - at) * .008, pts[m] - at, .0062), share)
    for S, k in (('L', -1), ('R', 1)):
        r2 = s.w['shoulder'][3]; sleeve_(s, 'arms', f'forearm.{S}', .018, .205, r2 + .024, r2 + .015, .006, 'armour_teal', 9)
        at, d, n1, n2 = sleeve_(s, 'legs', f'shin.{S}', .055, .318, .099, .078, .007, 'armour_teal', 11, wide=.034); out = unit(X * k - d * (X[0] * k * d[0])); damper(s, 'legs', f'shin.{S}', at + d * .085 + out * .118, at + d * .285 + out * .102, out=out)


def mason(s):
    """Strength: hewn blocks hung in a black iron frame. One shoulder and the right forearm are far too big, as on the robot."""
    H, T, A, L = PLACES; h = s.o('head'); I = np.eye(3); w = s.slim; put = lambda place, obs, bone: [s.put(place, o, bone) for o in (obs if isinstance(obs, list) else [obs])]
    # ---- Helmet: a block with one corner gone, a slit under a bar, three holes, iron at the corners
    shape = [(-.118, .006), (.118, .006), (.118, .282), (-.020, .282), (-.118, .196)]; put(H, prism(shape, h + F * -.022, I, .262, STONE, .007, 2), 'head')
    put(H, box('dark', (.206, .008, .150), h + V(0, .1105, .098), 'armour_rubber', bev=.001, seg=1), 'head')
    put(H, prism([(-.118, .152), (.118, .152), (.118, .282), (-.020, .282), (-.118, .196)], h + F * .129, I, .042, STONE, .006, 2), 'head')
    for x in (-1, 1): put(H, prism([(x * .118, .062), (x * .084, .062), (x * .084, .156), (x * .118, .156)][::x], h + F * .129, I, .042, STONE, .004), 'head')
    put(H, box('jaw', (.236, .042, .030), h + V(0, .129, .021), STONE, bev=.005, seg=1), 'head'); put(H, box('brow', (.172, .042, .032), h + V(0, .129, .104), STONE, bev=.003, seg=1), 'head')
    for x in (-.066, -.0215, .0215, .066): put(H, box('tooth', (.018 if abs(x) < .05 else .040, .040, .062), h + V(x, .128, .062), STONE, bev=.002, seg=1), 'head')
    put(H, rail(h + V(-.094, .157, .170), h + V(.094, .157, .170), F, .026, .020), 'head'); [put(H, bolt(h + V(x * .080, .166, .170), F, .0062), 'head') for x in (-1, 1)]
    for x in (-1, 1):
        for y in (.118, -.140): put(H, block(h + V(x * .118, y, .036), V(x * .0, 1 if y > 0 else -1, 0), U, (.058, .060, .060), BLACK, 1, .0095), 'head')
        put(H, rail(h + V(x * .124, .09, .036), h + V(x * .124, -.11, .036), X * x, .030, .018), 'head')
    put(H, block(h + V(.100, .070, .270), F, U, (.066, .074, .066), BLACK, 1, .0105), 'head'); put(H, rail(h + V(.126, .070, .250), h + V(.126, .100, .050), X, .030, .018), 'head')
    put(H, rail(h + V(0, -.160, .066), h + V(0, -.160, .222), -F, .034, .018), 'head'); [put(H, bolt(h + V(0, -.168, z), -F, .0105), 'head') for z in (.078, .210)]
    # ---- Frame around the trunk: four posts, three rings of joints
    zs = (1.005, 1.145, 1.300); xs = [np.interp(z, s.zs, s.ws) * .80 for z in zs]; yf = lambda z, x=0: s.skin(x, z, 1, .030)[1]; yb = lambda z, x=0: s.skin(x, z, -1, .034)[1]; J = {}
    for k in (-1, 1):
        for side, yy in ((1, yf), (-1, yb)):
            line = [V(k * x, yy(z, x * .7), z) for x, z in zip(xs, zs)]; J[k, side] = line; n = unit(V(k * .25, side, 0)); put(T, bar(line + [line[-1] + U * .075 - F * side * .012], [n] * 4, .032, .024, BLACK), ['pelvis', 'spine', 'chest'])
            for i, q in enumerate(line): put(T, block(q + n * .008, n, U, (.062, .046, .062), BLACK, 1, .0115), s.spread(zs[i]))
        top = V(k * .104 * w, 0, 1.408); put(T, stone((.052, .190, .100), top, ry(rad(k * 5)), 3 + k, BLACK, .008, .004), 'chest')       # posts beside the scarf
        for i, z in enumerate(zs[:2]): a, b = J[k, 1][i], J[k, -1][i]; m = V(k * (xs[i] / .80 + .030), 0, z); put(T, bar([a, V(m[0], .05, z), V(m[0], -.05, z), b], [unit(V(k, .6, 0)), X * k, X * k, unit(V(k, -.6, 0))], .030, .018, BLACK), s.spread(z))
    for side in (1, -1):
        for i in (0, 2): a, b = J[-1, side][i], J[1, side][i]; put(T, bar([a, (a + b) / 2 + F * side * .006, b], [F * side] * 3, .034, .022, BLACK), s.spread(zs[i]))
    # front: the chipped enamel plate, slats below
    c = V(0, yf(1.235) + .012 + .020 * s.w['bust'], 1.238); R = rx(rad(4)); put(T, box('dark', (.205 * w, .034, .340), V(0, yf(1.16) - .016, 1.16), BLACK, bev=.006, seg=1), ['spine', 'chest']); put(T, box('plate', (.178 * w, .026, .168), c, 'armour_cream', R, .006, seg=2), 'chest')
    put(T, [box('rim', (.196 * w, .018, .186), c - F * .010, BLACK, R, .005, seg=1)] + [bolt(c + R @ V(x * .070 * w, .013, z * .066), R[:, 1], .0085) for x in (-1, 1) for z in (-1, 1)], 'chest')
    for i, z in enumerate((1.122, 1.088, 1.054)): put(T, box('slat', (.170 * w - .012 * i, .024, .018), V(0, yf(z) + .012, z), BLACK, rx(rad(-18)), .004, seg=1), s.spread(z))
    # back: five slanted stones with moss in the joints
    put(T, box('bed', (.212 * w, .030, .360), V(0, yb(1.18) + .012, 1.185), BLACK, rx(rad(-3)), .006, seg=1), ['spine', 'chest'])
    for i, z in enumerate(np.linspace(1.045, 1.345, 5)):
        R = ry(rad(-13)); q = V(0, yb(z) - .016 + (.014 if i == 4 else 0), z); put(T, stone((.204 * w, .056, .056), q, R, 20 + i, chip=.012, bev=.004), s.spread(z))
        if i < 4: put(T, box('moss', (.190 * w, .036, .022), q + V(0, .010, .0375), 'moss', R, .007, seg=2), s.spread(z + .037))
    # hips: a stone at each side, iron at the front and back of the belt
    for k in (-1, 1):
        put(T, stone((.060, .150, .105), V(k * .212, -.005, .925), ry(rad(-k * 12)), 31 + k, chip=.012), {'pelvis': .6, f'fauld_f.{"L" if k < 0 else "R"}': .2, f'fauld_b.{"L" if k < 0 else "R"}': .2})
        put(T, rail(V(k * .196, .0, 1.012), V(k * .214, 0, .945), X * k, .040, .018), 'pelvis')
    for side, y in ((1, .176), (-1, -.176)): put(T, prism([(-.075, .945), (.075, .945), (.085, .985), (-.085, .985)], V(0, y, 0), I, .026, BLACK, .005), 'pelvis'); put(T, prism([(-.034, .875), (.034, .875), (.050, .950), (-.050, .950)], V(0, y - side * .004, 0), I, .022, BLACK, .005), 'pelvis')
    # shoulders: two stones each, the lower one sliding under the upper; the right pair is the big one
    for S, k, g in (('L', -1, .82), ('R', 1, 1.0)):
        b = f'pauldron.{S}'; c = s.o(f'upperarm.{S}'); R = ry(rad(k * 10)); g *= 1.0 if w == 1 else .94
        up = lambda p: V(0, 0, -.030 * g * (p[0] * k > 0) * (p[2] > 0)) + V(-k * .018 * (p[2] > 0) * (p[0] * k > 0), -p[1] * .020 * (p[2] > 0), 0)
        put(T, stone((.250 * g, .286 * g, .176 * g), c + V(k * .088 * g, -.006, .082 * g), R, 40 + k, chip=.020, bev=.006, lean=up), b); put(T, stone((.226 * g, .262 * g, .150 * g), c + V(k * .104 * g, -.006, -.058 * g), R, 44 + k, chip=.020, bev=.006, lean=lambda p: V(-k * .022 * (p[2] < 0) * (p[0] * k > 0), -p[1] * .014 * (p[2] < 0), 0)), b)
        put(T, [rod('pin', c + V(-k * .10, y, .060), c + V(k * .02, y, .060), .016, BLACK, seg=10) for y in (.055, -.060)], 'chest')
    # ---- Arms: a hewn block on the right, black rings on the left
    o, R = s.at('forearm.R'); R = R @ rz(rad(-8)); put(A, stone((.212, .200, .276), o + R @ V(.022, .020, -.118), R, 50, chip=.022, bev=.006, lean=lambda p: V(p[0], p[1], 0) * (-.012 if p[2] < 0 else .0)), 'forearm.R')
    put(A, [box('band', (.150, .146, .030), o + R @ V(.010, .010, z), BLACK, R, .010, seg=2) for z in (.018, -.262)], 'forearm.R'); put(A, [q for x in (-1, 1) for q in [bolt(o + R @ V(.022 + x * .070, .119, -.040 - .165 * (x > 0)), R[:, 1], .0115)]], 'forearm.R')
    r2 = s.w['shoulder'][3]; o, R = s.at('forearm.L'); d = -R[:, 2]
    for t, r, wd in ((.020, r2 + .036, .050), (.098, r2 + .030, .042), (.176, r2 + .026, .046)): put(A, tube(o + d * t, d, [(r - .020, 0), (r - .006, 0), (r, .007), (r, wd - .007), (r - .006, wd), (r - .020, wd)], BLACK, 8), 'forearm.L')
    put(A, [rod('bar', o + R @ V(r * cos(a), r * sin(a), -.03), o + R @ V(r * cos(a), r * sin(a), -.21), .0085, METAL, seg=8) for r in (r2 + .018,) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], 'forearm.L')
    # ---- Legs: slab on the thigh, slab in an iron frame on the shin, a block for a boot
    for S, k in (('L', -1), ('R', 1)):
        b = f'thigh.{S}'; o, R = s.at(b); put(L, stone((.158, .050, .205), o + R @ V(k * .016, .118, -.190), R @ rx(rad(-3)), 60 + k, chip=.014, bev=.005), b)
        put(L, [q for x in (-1, 1) for q in block(o + R @ V(k * .016 + x * .052, .148, -.262), R[:, 1], R[:, 2], (.036, .022, .034), BLACK, 1, .0085)], b); put(L, block(o + R @ V(k * .022, .122, -.072), R[:, 1], R[:, 2], (.056, .050, .050), BLACK, 1, .0105), b)
        put(L, stone((.046, .150, .215), o + R @ V(k * .118, .004, -.190), R, 64 + k, chip=.012, bev=.005), b); put(L, stone((.130, .046, .170), o + R @ V(k * .020, -.116, -.190), R, 67 + k, chip=.012, bev=.005), b)
        for t in (-.100, -.285): put(L, bar([o + R @ V(k * .016 + x * .116, y * .108, t) for x, y in ((-.55 * k, 1), (.55 * k, 1), (.95 * k, .5), (.95 * k, -.5), (.55 * k, -1), (-.55 * k, -1))], [R @ V(*q) for q in ((0, 1, 0), (k * .3, 1, 0), (k, .3, 0), (k, -.3, 0), (k * .3, -1, 0), (0, -1, 0))], .026, .016, BLACK), b)
        b = f'shin.{S}'; o, R = s.at(b)
        for t in (-.075, -.300):
            for x in (-1, 1):
                for y in (-1, 1): put(L, block(o + R @ V(x * .084, .004 + y * .088, t), R[:, 1] * y, R[:, 2], (.056, .050, .060), BLACK, 1, .0105), b)
            put(L, [rail(o + R @ V(x * .096, .08, t), o + R @ V(x * .096, -.08, t), R[:, 0] * x, .032, .018) for x in (-1, 1)] + [rail(o + R @ V(-.08, .004 + y * .094, t), o + R @ V(.08, .004 + y * .094, t), R[:, 1] * y, .032, .018) for y in (-1, 1)], b)
        put(L, [rod('post', o + R @ V(x * .086, .004 + y * .084, -.06), o + R @ V(x * .086, .004 + y * .084, -.315), .0115, METAL, seg=8) for x in (-1, 1) for y in (-1, 1)], b)
        put(L, stone((.112, .044, .262), o + R @ V(0, .104, -.188), R, 70 + k, chip=.012, bev=.005), b); put(L, stone((.112, .044, .262), o + R @ V(0, -.096, -.188), R, 73 + k, chip=.012, bev=.005), b); put(L, [box('side', (.026, .120, .215), o + R @ V(x * .084, .004, -.188), BLACK, R, .006, seg=1) for x in (-1, 1)], b)
        put(L, box('knee', (.130, .050, .050), o + R @ V(0, .086, -.022), BLACK, R @ rx(rad(-12)), .010, seg=2), b)
        b = f'foot.{S}'; Rf, an, _ = s.P[b]; q = lambda x, y, z: an + Rf @ V(x, y, z); put(L, stone((.172, .306, .092), q(k * .006, .050, -.046), Rf, 80 + k, chip=.016, bev=.006, lean=lambda p: V(0, 0, -.016 * (p[1] > 0) * (p[2] > 0))), b)
        put(L, box('instep', (.132, .130, .060), q(0, .004, .022), BLACK, Rf, .012, seg=2), b); put(L, box('cuff', (.142, .160, .030), q(0, -.004, .060), BLACK, Rf, .010, seg=2), b); put(L, [x for e in (-1, 1) for x in block(q(k * .006 + e * .088, .0, -.030), Rf[:, 0] * e, U, (.060, .022, .052), BLACK, 1, .010)], b)


def drummer(s):
    """Endurance: a drum around the chest, the big drum and both mallets on the back, a skirt of plates in three tiers."""
    H, T, A, L = PLACES; h = s.o('head'); I = np.eye(3); w = s.slim; put = lambda place, obs, bone: [s.put(place, o, bone) for o in (obs if isinstance(obs, list) else [obs])]; OL, ROPE = 'armour_olive', 'hero_scarf'
    # ---- Helmet: a parade drum with a peak, held by a chin guard. The eyes look out between them
    c = h + V(0, -.012, 0); sq = (1, 1.06); R0 = .124
    put(H, lathe('shell', [(R0 - .012, .160), (R0, .160), (R0 + .005, .315), (R0 - .008, .315)], c, U, 'armour_maroon', 30, squash=sq), 'head'); put(H, lathe('lid', [(R0 - .004, .300), (R0 - .010, .306), (.03, .312), (0, .3125)], c, U, 'armour_hide', 30, squash=sq), 'head')
    for z, r, hh in ((.300, R0 + .013, .030), (.158, R0 + .010, .040)): put(H, lathe('hoop', [(R0 - .010, z), (r, z), (r + .004, z + .006), (r + .004, z + hh - .006), (r, z + hh), (R0 - .010, z + hh)], c, U, METAL, 30, squash=sq), 'head')
    put(H, [ball('rivet', c + V(sin(a) * (R0 + .014), cos(a) * (R0 + .014) * 1.06, .179), .0068, IRON, seg=8) for a in np.linspace(0, 2 * math.pi, 15)[:-1]], 'head')
    A_ = np.linspace(-74, 74, 15); put(H, sheet([[c + V(sin(rad(a)) * r, cos(rad(a)) * r * 1.06, z) for r, z in ((R0 - .004, .176), (R0 + .012 + .022 * cos(rad(a * 90 / 74)), .168 - .004 * cos(rad(a))), (R0 + .010 + .046 * cos(rad(a * 90 / 74)), .156 - .012 * cos(rad(a * 90 / 74))))] for a in A_], .007, METAL), 'head')
    for k in (-1, 1):
        x = k * (R0 + .020); put(H, [rod('post', c + V(x, 0, .170), c + V(x, 0, .318), .0075, METAL, seg=10), box('eye', (.026, .032, .028), c + V(x, 0, .312), METAL, bev=.005, seg=1), box('hinge', (.034, .050, .062), c + V(x, .0, .158), METAL, bev=.008, seg=2), bolt(c + V(x + k * .015, 0, .158), X * k, .0105)], 'head')
        put(H, bar([c + V(k * (R0 + .012), .004, .135), c + V(k * .116, .018, .090), c + V(k * .106, .036, .052)], [X * k] * 3, .028, .010, METAL), 'head')
    B = [(h + V(sin(rad(a)) * .104, .014 + cos(rad(a)) * .104, .047 - .008 * cos(rad(a))), V(sin(rad(a)), cos(rad(a)), 0)) for a in np.linspace(-88, 88, 13)]; put(H, bar([p for p, _ in B], [n for _, n in B], .046, .010, METAL), 'head'); put(H, [ball('rivet', p + n * .006, .0060, IRON, seg=8) for p, n in (B[1], B[3], B[9], B[11])], 'head')
    R = rx(rad(2)); q = h + V(0, .125, .040); put(H, [box('guard', (.066, .018, .058), q, METAL, R, .006, seg=2)] + [ball('rivet', q + R @ V(x * .022, .010, z * .018), .0058, IRON, seg=8) for x in (-1, 1) for z in (-1, 1)], 'head')
    # ---- The chest drum with its hoops and its rope
    rx_, ry_ = .194 * w, .166 * (w + .03 * s.w['bust']); z0, z1 = 1.030, 1.345; at = lambda a, z, r=0.0: V(sin(rad(a)) * (rx_ + r), cos(rad(a)) * (ry_ + r), z); N = 34
    def wall(z, a, b, hh, mat, name='wall'): return lathe(name, [(1 + a, z), (1 + b, z), (1 + b, z + hh), (1 + a, z + hh)], V(0, 0, 0), U, mat, N, squash=(rx_, ry_))
    put(T, sheet([[at(a, z) for a in np.linspace(0, 360, N + 1)] for z in (z0, 1.10, 1.17, 1.24, z1)], .010, OL), ['spine', 'chest', 'pelvis'])
    for z in (z0 - .006, z1 - .024):
        bones = s.spread(z); put(T, lathe('hoop', [(rx_ - .010, z), (rx_ + .016, z), (rx_ + .020, z + .006), (rx_ + .020, z + .026), (rx_ + .016, z + .032), (rx_ - .010, z + .032)], V(0, 0, 0), U, METAL, N, squash=(1, ry_ / rx_)), bones); put(T, [ball('rivet', at(a, z + .016, .020), .0062, IRON, seg=8) for a in np.linspace(-70, 70, 11)], bones)
    put(T, lathe('yoke', [(rx_ - .006, z1 - .004), (rx_ * .80, z1 + .020), (rx_ * .56, z1 + .034), (rx_ * .50, z1 + .030), (rx_ * .78, z1 + .006)], V(0, 0, 0), U, METAL, N, squash=(1, ry_ / rx_)), 'chest')
    eyes = {-1: [], 1: []}
    for k in (-1, 1):
        a = k * 62; put(T, rod('post', at(a, z0 + .03, .018), at(a, z1 - .03, .018), .0075, METAL, seg=10), ['spine', 'chest'])
        for i, z in enumerate((1.075, 1.135, 1.195, 1.255, 1.315)): eyes[k].append(at(a * .93, z + .012 * k, .020)); put(T, [box('eye', (.026, .024, .022), at(a, z + .012 * k, .020), METAL, rz(rad(-a)), .004, seg=1)], s.spread(z))
        for z in (z0 + .006, z1 - .010): n = unit(V(sin(rad(a)), cos(rad(a)), 0)); put(T, block(at(a, z, .022), n, U, (.050, .034, .050), BLACK, 1, .0105), s.spread(z))
    line = [p for a, b in zip(eyes[-1], eyes[1]) for p in (a, b)]
    for p, q in zip(line, line[1:]):
        pts = []
        for t in np.linspace(0, 1, 7): m = p * (1 - t) + q * t; a = math.degrees(math.asin(np.clip(m[0] / (rx_ + .014), -1, 1))); pts.append(at(a, m[2], .013))
        put(T, sweep('rope', pts, [.0062] * 2, [.0062] * 2, ROPE, V(0, 0, m[2]), 6, 10), s.spread((p[2] + q[2]) / 2))
    # ---- The big drum behind, mallets crossed on it
    yb = -(ry_ + .012); c = V(0, yb, 1.195); r = .172; put(T, lathe('bass', [(r - .016, -.020), (r, -.020), (r, .062), (r - .016, .062)], c, -F, OL, 32), ['spine', 'chest', 'chest'][1:2][0]); put(T, lathe('skin', [(r - .012, .058), (r - .016, .068), (r * .5, .073), (.001, .074)], c, -F, 'drumskin', 32), 'chest')
    put(T, lathe('back', [(r - .01, -.018), (0, -.018)], c, -F, BLACK, 20), 'chest'); put(T, ring(c - F * .060, -F, r + .002, .0115, METAL, 32), 'chest')
    for i in range(10): a = 2 * math.pi * (i + .5) / 10; n = V(sin(a), 0, cos(a)); t = V(cos(a), 0, -sin(a)); put(T, [lathe('tie', [(.013, -.009 + .009 * j), (.0165, -.006 + .009 * j), (.0165, -.001 + .009 * j), (.013, .002 + .009 * j)], c - F * .060 + n * (r + .002), t, ROPE, 10) for j in (-.2, .8)] + [rod('cord', c - F * .050 + n * (r + .008), c + F * .012 + n * (r + .004), .0055, ROPE, seg=6)], 'chest')
    for k in (-1, 1):
        lo, hi = c + V(-k * .078, -.088 - .012 * (k > 0), -.135), c + V(k * .186, -.088 - .012 * (k > 0), .365); d = unit(hi - lo); put(T, rod('stick', lo, hi, .0125, BLACK, .0110, seg=12), 'chest')
        put(T, lathe('head', [(.030, -.014), (.041, -.010), (.0435, .0), (.0435, .070), (.041, .080), (.030, .084)], hi - d * .020, d, METAL, 18), 'chest'); put(T, lathe('neck', [(.014, -.05), (.020, -.046), (.020, -.020), (.030, -.012)], hi, d, BLACK, 12), 'chest')
        put(T, lathe('butt', [(.012, -.006), (.024, -.004), (.026, .004), (.026, .040), (.016, .050)], lo, d, METAL, 12), 'chest')
        for t in (.16, .62): p = lo + (hi - lo) * t; M_ = np.column_stack([np.cross(d, F), F, d]); put(T, [box('clip', (.044, .034, .040), p + F * .004, METAL, M_, .006, seg=2), rod('hold', p, p * V(1, 0, 1) + F * (c[1] - .050), .010, METAL, seg=8)], 'chest')
    # ---- The skirt: three tiers on each side, open in front and behind, riveted edges
    TIER = ((.998, .868, .184, .232, 24, 172), (.892, .748, .208, .262, 34, 173), (.772, .628, .234, .290, 43, 174))
    for S, k in (('L', -1), ('R', 1)):
        def share(p, S=S):
            m = np.clip((1.0 - p[2]) / .12, 0, 1); f = np.clip(.5 + (p[1] + .01) / .16, 0, 1); f = f * f * (3 - 2 * f); return {n: v for n, v in (('pelvis', 1 - m), (f'fauld_f.{S}', m * f), (f'fauld_b.{S}', m * (1 - f))) if v > .01}
        for i, (za, zb, ra, rb, a0, a1) in enumerate(TIER):
            p = lambda a, t, off=0: V(k * sin(rad(a)) * ((ra + (rb - ra) * t ** 1.25) * (.97 + .03 * w) + off), (cos(rad(a)) * (ra + (rb - ra) * t ** 1.25 + off)) * .86, za + (zb - za) * t); aa = np.linspace(a0, a1, 15)
            put(T, sheet([[p(a, t) for a in aa] for t in (0, .33, .66, 1)], .007, OL), share); edge = [p(a, 1, .003) for a in aa]; put(T, bar(edge, [V(q[0], q[1], .05) for q in edge], .022, .013, METAL), share)
            for a in (a0, a1): side = [p(a, t, .003) for t in (0, .5, 1)]; put(T, bar(side, [V(q[0], q[1], .05) for q in side], .020, .012, METAL), share); q = p(a + (5.5 if a == a0 else -5.5), .84, .004); put(T, lathe('stud', [(.0145, -.003), (.0145, .004), (.010, .009), (0, .010)], q, V(q[0], q[1], .03), METAL, 10), share)
    put(T, lathe('belt', [(.180, .985), (.196, .985), (.200, .992), (.200, 1.018), (.196, 1.026), (.180, 1.026)], V(0, 0, 0), U, METAL, 30, squash=(w ** .5, .84)), 'pelvis')
    for k in (-1, 1):
        for y in (.136, -.136): put(T, block(V(k * .116, y, 1.000), V(k * .35, 1 if y > 0 else -1, 0), U, (.056, .040, .056), BLACK, 1, .0115), 'pelvis')
    # ---- Shoulders: two cymbals, both cracked
    for S, k in (('L', -1), ('R', 1)):
        b = f'pauldron.{S}'; c = s.o(f'upperarm.{S}') + V(k * .050, -.006, .092); n = unit(V(k * .34, .04 * k, 1)); M_ = frame(n, F); R1 = .176 * w; gap = lambda f: 0 if f < .34 else ((f - .34) / .66) * (8 + 3 * (k > 0)); zig = {.34: 0, .5: 5, .66: -4, .82: 4, 1: -2}; rows = []
        for f, zz in ((.02, .030), (.16, .030), (.22, .020), (.34, .013), (.5, .006), (.66, -.002), (.82, -.012), (1, -.024)): g = gap(f); z_ = zig.get(f, 0); rows.append([c + M_ @ V(sin(rad(a)) * R1 * f, zz, cos(rad(a)) * R1 * f) for a in np.linspace((30 if k > 0 else 200) + g / 2 + z_, (30 if k > 0 else 200) + 360 - g / 2 + z_, 33)])
        put(T, sheet(rows, .006, BLACK), b); put(T, [lathe('knob', [(.010, .020), (.016, .034), (.030, .036), (.032, .042), (.032, .056), (.028, .062), (0, .063)], c, n, METAL, 14), rod('post', c - n * .09, c + n * .03, .012, METAL, seg=10), lathe('felt', [(.02, -.004), (.030, .0), (.030, .012), (.02, .016)], c, n, 'rag', 14)], b)
        put(T, block(c - n * .075 + V(0, 0, -.006), F, U, (.060, .070, .036), BLACK, 1, .009), b)
    # ---- Arms: olive pipe under iron rings
    for S in 'LR':
        r2 = s.w['shoulder'][3]; o, d = s.o(f'forearm.{S}'), s.ax(f'forearm.{S}'); put(A, tube(o, d, [(r2 + .006, .012), (r2 + .024, .010), (r2 + .019, .12), (r2 + .014, .212), (r2 - .004, .210)], OL, 24), f'forearm.{S}')
        ou, du = s.o(f'upperarm.{S}'), s.ax(f'upperarm.{S}'); r1 = s.w['shoulder'][2] * 1.04; put(A, tube(ou, du, [(r1 - .004, .136), (r1 + .018, .134), (r1 + .018, .246), (r1 - .004, .244)], OL, 24), f'upperarm.{S}')
        for bone, base, dd, t, r in ((f'forearm.{S}', o, d, .008, r2 + .024), (f'forearm.{S}', o, d, .088, r2 + .020), (f'forearm.{S}', o, d, .170, r2 + .016), (f'upperarm.{S}', ou, du, .176, r1 + .019)):
            put(A, tube(base + dd * t, dd, [(r - .010, 0), (r + .006, 0), (r + .010, .005), (r + .010, .034), (r + .006, .040), (r - .010, .040)], METAL, 24), bone); n1 = unit(np.cross(dd, F)); n2 = np.cross(dd, n1); put(A, [lathe('stud', [(.0095, -.003), (.0095, .004), (.006, .0075), (0, .008)], base + dd * (t + .020) + (n1 * sin(a) + n2 * cos(a)) * (r + .009), n1 * sin(a) + n2 * cos(a), IRON, 8) for a in np.linspace(.4, .4 + 2 * math.pi, 6)[:-1]], bone)
    # ---- Legs: thigh plates, a drum on every shin, plated boots
    for S, k in (('L', -1), ('R', 1)):
        b = f'thigh.{S}'; o, R = s.at(b)
        for t, y in ((-.165, .112), (-.262, .116)): put(L, [box('plate', (.108, .020, .092), o + R @ V(k * .004, y, t), METAL, R, .006, seg=2)] + [bolt(o + R @ V(k * .004 + x * .038, y + .010, t + .026), R[:, 1], .0072) for x in (-1, 1)], b)
        put(L, [box('strut', (.030, .016, .215), o + R @ V(k * .004, .101, -.212), BLACK, R, .004, seg=1)], b)
        b = f'shin.{S}'; o, R = s.at(b); d = -R[:, 2]; c = o + R @ V(0, .004, 0); r = .092; put(L, tube(c, d, [(r - .012, .070), (r, .068), (r, .316), (r - .012, .314)], 'armour_hide', 26), b)
        for t in (.056, .292): put(L, tube(c + d * t, d, [(r - .012, 0), (r + .010, 0), (r + .014, .006), (r + .014, .028), (r + .010, .034), (r - .012, .034)], METAL, 26), b)
        for i in range(6):
            a = 2 * math.pi * (i + .5) / 6; n = R[:, 0] * sin(a) + R[:, 1] * cos(a); Q = np.column_stack([np.cross(n, R[:, 2]), n, R[:, 2]]); put(L, [rod('rod', c + n * (r + .016) + d * .08, c + n * (r + .016) + d * .305, .0062, METAL, seg=8)] + [box('lug', (.026, .026, .044), c + n * (r + .014) + d * t, METAL, Q, .005, seg=1) for t in (.094, .286)], b)
            a += math.pi / 6; n = R[:, 0] * sin(a) + R[:, 1] * cos(a); put(L, [ball('rivet', c + n * (r + .014) + d * t, .0062, IRON, seg=8) for t in (.073, .309)], b)
        put(L, tube(c + d * .018, d, [(.070, 0), (.083, .004), (.083, .034), (.070, .038)], BLACK, 22), b); [s.put(L, x, y) for x, y in boot(s, S, METAL, METAL)]


def courier(s):
    """Dexterity: a letter box for a helmet, springs at shoulders and legs, the launch tube on the back."""
    H, T, A, L = PLACES; h = s.o('head'); I = np.eye(3); w = s.slim; put = lambda place, obs, bone: [s.put(place, o, bone) for o in (obs if isinstance(obs, list) else [obs])]; RED, DARK = 'armour_red', 'armour_rubber'
    # ---- Helmet: red box under a curved lid, a black visor with a slot hangs from it, the mouth stays free
    arc = lambda t, e=0: (-.012 + cos(rad(t)) * (.148 + e), .176 + sin(rad(t)) * (.108 + e)); YZ = np.column_stack([F, X * -1, U])
    side = [(-.128, .048), (-.010, .048), (.030, .098), (.062, .112), (.104, .176)] + [arc(t, -.010) for t in (20, 45, 70, 90, 110, 135, 160)] + [(-.140, .176)]
    for k in (-1, 1): put(H, prism(side, h + X * k * .110, YZ, .014, RED, .003), 'head')
    put(H, box('back', (.212, .014, .150), h + V(0, -.134, .122), RED, bev=.004, seg=1), 'head'); put(H, box('hem', (.230, .020, .016), h + V(0, -.135, .050), BLACK, bev=.004, seg=1), 'head')
    put(H, sheet([[h + V(x, *arc(t, .004)) for t in np.linspace(-3, 177, 15)] for x in (-.128, .128)], .013, RED), 'head')
    for x in (-.126, .126): put(H, bar([h + V(x, *arc(t, .005)) for t in np.linspace(-3, 177, 15)], [V(0, *arc(t, 1)) - V(0, *arc(t)) for t in np.linspace(-3, 177, 15)], .010, .017, BLACK), 'head')
    put(H, bar([h + V(x, *arc(-2, .006)) for x in (-.128, 0, .128)], [F] * 3, .016, .016, BLACK), 'head')
    q = h + V(0, .130, .140); R = rx(rad(-4))
    for size, x, z in (((.196, .012, .030), 0, .032), ((.196, .012, .030), 0, -.030), ((.040, .012, .034), -.078, .001), ((.040, .012, .034), .078, .001)): put(H, box('visor', size, q + R @ V(x, 0, z), BLACK, R, .003, seg=1), 'head')
    put(H, box('dark', (.184, .004, .080), q - F * .008, DARK, R, 0), 'head'); [put(H, box('cheek', (.012, .062, .086), h + V(k * .102, .100, .140), BLACK, bev=.003, seg=1), 'head') for k in (-1, 1)]; put(H, [bolt(q + R @ V(x * .084, .006, .034), F, .0055) for x in (-1, 1)], 'head')
    put(H, [box('latch', (.016, .040, .060), h + V(.122, -.060, .116), METAL, bev=.005, seg=2), box('tongue', (.018, .018, .034), h + V(.134, -.060, .126), BLACK, bev=.004, seg=1), box('catch', (.016, .030, .020), h + V(.122, -.060, .168), METAL, bev=.004, seg=1)] + [bolt(h + V(k * .118, .050, .160), X * k, .0085) for k in (-1, 1)], 'head')
    # ---- Trunk: plates in front and behind on a black box, bellows at the waist, a steel bar below
    yf, yb = lambda z: s.skin(0, z, 1)[1] + .006, lambda z: s.skin(0, z, -1)[1] - .006; cz = 1.238; b0 = .020 * s.w['bust']
    put(T, prism(cut_(.276 * w, .236, .030), V(0, yf(1.20) + .014 + b0, cz), I, .050, BLACK, .006), 'chest'); c = V(0, yf(1.20) + .042 + b0, cz); put(T, prism(cut_(.258 * w, .218, .028), c, I, .020, RED, .005, 2), 'chest'); put(T, [bolt(c + V(x * .104 * w, .010, z * .082), F, .0095) for x in (-1, 1) for z in (-1, 1)], 'chest')
    q = c + V(0, .010, .018); put(T, [box('slot', (.160 * w, .016, .012), q + V(0, .006, -.030), RED, bev=.003, seg=1), box('mouth', (.150 * w, .006, .040), q + V(0, .003, -.008), DARK, bev=0)] + [box('cheek', (.012, .022, .060), q + V(x * .080 * w, .008, -.006), RED, bev=.003, seg=1) for x in (-1, 1)] + [box('flap', (.176 * w, .012, .046), q + V(0, .020, .034), RED, rx(rad(38)), .004, seg=2), box('lip', (.180 * w, .010, .010), q + V(0, .036, .016), BLACK, rx(rad(38)), .002, seg=1)], 'chest')
    for k in (-1, 1): put(T, [bar([V(k * .135 * w, yf(1.2) + .010, z), V(k * .192 * w, .05, z), V(k * .192 * w, -.05, z), V(k * .135 * w, yb(1.2) - .010, z)], [unit(V(k, 1, 0)), X * k, X * k, unit(V(k, -1, 0))], .040, .014, METAL) for z in (1.185, 1.275)], 'chest')
    rows = [];  n = 4
    for i in range(n * 4 + 1): z = 1.030 + .100 * i / (n * 4); r = 1 + .085 * abs(sin(math.pi * i / 4)) ** .6; rows.append((r, z))
    zs = [z for _, z in rows]; a_, d_ = np.interp(zs, s.zs, s.ws).max() * 1.0 + .012, np.interp(zs, s.zs, s.ds).max() + .014; put(T, _lathe('bellows', rows, V(0, 0, 0), U, DARK, 30, squash=(a_, d_)), ['pelvis', 'spine', 'chest'])
    for side_ in (1, -1):
        y = side_ * (d_ + .018); put(T, [bar([V(x, y, 1.012) for x in (-.14, 0, .14)], [F * side_] * 3, .040, .024, METAL)] + [q for k in (-1, 1) for q in block(V(k * .140, y + side_ * .004, 1.022), F * side_, U, (.056, .046, .082), METAL, 1, .0105)], 'pelvis')
    for k in (-1, 1): put(T, [bar([V(k * .160, d_ + .012, 1.012), V(k * .202, .05, 1.012), V(k * .202, -.05, 1.012), V(k * .160, -d_ - .012, 1.012)], [unit(V(k, .5, 0)), X * k, X * k, unit(V(k, -.5, 0))], .040, .020, METAL)] + block(V(k * .212, 0, 1.010), X * k, U, (.060, .034, .060), METAL, 1, .012), 'pelvis'); put(T, hull([V(k * x, y, z) for x, y, z in ((.200, -.035, .985), (.200, .035, .985), (.222, -.035, .985), (.222, .035, .985), (.232, -.026, .885), (.232, .026, .885), (.250, -.026, .885), (.250, .026, .885))], METAL, .004), 'pelvis')
    # the back: a plate, and the tube with three canisters slanting across it
    c = V(0, yb(1.22) - .020, 1.232); put(T, prism(cut_(.270 * w, .300, .030), c, I, .044, BLACK, .006), 'chest'); put(T, prism(cut_(.252 * w, .282, .028), c - F * .026, I, .018, RED, .005, 2), 'chest'); put(T, [bolt(c + V(x * .100 * w, -.035, z * .114), -F, .0095) for x, z in ((-1, 1), (1, -1), (-1, -1))], 'chest')
    lo, hi = c + V(-.110, -.082, -.170), c + V(.116, -.082, .212); d = unit(hi - lo); Ln = np.linalg.norm(hi - lo); r = .041; n_ = unit(np.cross(d, F)); n_ = n_ if n_[0] > 0 else -n_
    put(T, _lathe('tube', [(.001, .0), (r * .80, .0), (r * .90, .010), (r * .90, Ln - .085), (r, Ln - .080), (r * 1.06, Ln - .070), (r * 1.06, Ln - .008), (r * .98, Ln), (r * .80, Ln), (r * .78, Ln - .060), (.001, Ln - .062)], lo, d, BLACK, 22), 'chest'); put(T, lathe('hole', [(r * .77, Ln - .058), (.001, Ln - .057)], lo, d, 'armour_rubber', 18), 'chest')
    for t in (.10, .32, .54, .70): put(T, _lathe('clamp', [(r * .88, -.013), (r * 1.14, -.011), (r * 1.14, .011), (r * .88, .013)], lo + d * Ln * t, d, METAL, 22), 'chest'); put(T, box('foot', (.030, .060, .036), lo + d * Ln * t + F * .040, METAL, np.column_stack([np.cross(d, F), F, d]), .005, seg=1), 'chest')
    for t in (.21, .43, .62):
        q = lo + d * Ln * t + n_ * (r * .80) - F * .012; put(T, [_lathe('canister', [(.001, 0), (.024, .0), (.0285, .006), (.0285, .050), (.0325, .053), (.0325, .064), (.0285, .067), (.0285, .082), (.022, .090), (.001, .091)], q, n_, METAL, 16)], 'chest')
        q = lo + d * Ln * t - n_ * (r * 1.02); put(T, box('catch', (.022, .034, .038), q, METAL, np.column_stack([n_, np.cross(d, n_), d]), .005, seg=1), 'chest')
    for k in (-1, 1): put(T, [hull([V(k * .128 * w + x * .026, y * .070, 1.392 + z * .034 - (x * k > 0) * (z > 0) * .018) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], METAL, .006, 2), bolt(V(k * .128 * w, .070, 1.390), F, .0085), bolt(V(k * .128 * w, -.070, 1.390), -F, .0085)], 'chest')
    # ---- Shoulders: a red box riding on two springs
    for S, k in (('L', -1), ('R', 1)):
        b = f'pauldron.{S}'; c = s.o(f'upperarm.{S}') + V(k * .058, -.004, 0); M_ = ry(rad(k * 7)); q = lambda x, y, z: c + M_ @ V(k * x, y, z)
        put(T, [hull([q(x * (.066 - .010 * (z > .11)), y * (.122 - .014 * (z > .11)), z) for x in (-1, 1) for y in (-1, 1) for z in (.090, .140)], RED, .005, 2), box('tray', (.140, .250, .020), q(0, 0, .084), METAL, M_, .005, seg=1)], b); put(T, [lathe('rivet', [(.0085, 0), (.0085, .004), (.005, .007), (.001, .0072)], q(x * .036, y * .088, .140), M_ @ U, BLACK, 8) for x in (-1, 1) for y in (-1, 1)], b)
        for y in (-1, 1): put(T, [coil(q(.004, y * .096, -.042), q(.004, y * .096, .078), .025, .0078, 4.4), rod('pin', q(.004, y * .096, -.05), q(.004, y * .096, .08), .010, BLACK, seg=8)] + [o for x in (-1, 1) for o in block(q(.004 + x * .040, y * .100, -.062), F * y, U, (.046, .052, .044), METAL, 1, .0085)], b); put(T, rail(q(-.05, y * .100, -.062), q(.058, y * .100, -.062), F * y, .034, .036, METAL), b)
        put(T, [hull([q(x, y * yy, z) for x in (.070, .088) for y in (-1, 1) for yy, z in ((.118, -.082), (.118, -.030), (.086, .092))], METAL, .004, 1), rail(q(-.062, .100, -.05), q(-.062, .070, .088), X * -k, .040, .014, METAL), rail(q(-.062, -.100, -.05), q(-.062, -.070, .088), X * -k, .040, .014, METAL)], b)
    # ---- Arms: red pipe between two heavy rings
    for S in 'LR':
        r2 = s.w['shoulder'][3]; b = f'forearm.{S}'; o, d = s.o(b), s.ax(b); put(A, tube(o, d, [(r2, .010), (r2 + .026, .008), (r2 + .021, .215), (r2 - .004, .213)], RED, 22), b); n1 = unit(np.cross(d, F)); n2 = np.cross(d, n1)
        for t, r, wd in ((.000, r2 + .024, .050), (.166, r2 + .020, .056)): put(A, tube(o + d * t, d, [(r - .010, 0), (r + .010, 0), (r + .017, .007), (r + .017, wd - .007), (r + .010, wd), (r - .010, wd)], METAL, 20), b); put(A, [bolt(o + d * (t + wd / 2) + (n1 * sin(a) + n2 * cos(a)) * (r + .016), n1 * sin(a) + n2 * cos(a), .0078) for a in np.linspace(.3, .3 + 2 * math.pi, 6)[:-1]], b)
    # ---- Legs: plates on the thigh, a big open spring for a shin, shock absorbers outside
    for S, k in (('L', -1), ('R', 1)):
        b = f'thigh.{S}'; o, R = s.at(b)
        for y, zz, hh in ((1, -.190, .226), (-1, -.190, .200)):
            q = o + R @ V(k * .012, .112 if y > 0 else -.114, zz); put(L, [prism(cut_(.142, hh + .014, .020), q - R[:, 1] * y * .008, R, .018, BLACK, .004), prism(cut_(.130, hh, .018), q + R[:, 1] * y * .006, R, .018, RED, .004, 1)] + [bolt(q + R @ V(x * .046, y * .015, z * (hh / 2 - .026)), R[:, 1] * y, .0085) for x in (-1, 1) for z in (-1, 1)], b)
        for t in (-.110, -.272): put(L, bar([o + R @ V(k * .012 + x * .112, y * .104, t) for x, y in ((0, 1), (.62 * k, .96), (.98 * k, .5), (.98 * k, -.5), (.62 * k, -.96), (0, -1))], [R @ V(*q) for q in ((0, 1, 0), (k * .5, 1, 0), (k, .3, 0), (k, -.3, 0), (k * .5, -1, 0), (0, -1, 0))], .026, .014, METAL), b)
        e = lambda t, x=.140: o + R @ V(k * x, 0, t); put(L, [coil(e(-.245), e(-.135), .0185, .0062, 5), rod('pin', e(-.25), e(-.13), .008, BLACK, seg=8)] + [q for t in (-.120, -.262) for q in block(e(t, .136), R[:, 0] * k, R[:, 2], (.040, .046, .034), METAL, 1, .0085)], b)
        b = f'shin.{S}'; o, R = s.at(b); d = -R[:, 2]; c = o + R @ V(0, .004, 0); put(L, tube(c, d, [(.074, .040), (.087, .038), (.087, .150), (.074, .148)], RED, 24), b)
        for t, r, hh in ((.022, .087, .030), (.136, .087, .034)): put(L, tube(c + d * t, d, [(r - .012, 0), (r + .005, 0), (r + .010, .005), (r + .010, hh - .005), (r + .005, hh), (r - .012, hh)], METAL, 24), b)
        put(L, coil(c + d * .172, c + d * .330, .074, .0125, 2.6, METAL, 8), b); put(L, [rod('piston', c + d * .14, c + d * .37, .034, BLACK, seg=14), rod('rod', c + d * .20, c + d * .39, .042, DARK, seg=14)], b)
        e = lambda t, x=.122: o + R @ V(k * x, .004, -t); put(L, [coil(e(.072), e(.176), .0215, .0070, 4.6), rod('pin', e(.05), e(.19), .010, BLACK, seg=8), rod('rod', e(.20), e(.318), .0095, METAL, seg=10)] + [q for t, sz in ((.050, (.050, .058, .046)), (.196, (.050, .060, .042)), (.326, (.040, .044, .036))) for q in block(e(t, .118), R[:, 0] * k, R[:, 2], sz, METAL, 1, .0095)] + [box('arm', (.060, .030, .022), e(.326, .092), METAL, R, .004, seg=1)], b)
        put(L, tube(c + d * .318, d, [(.056, 0), (.080, .002), (.088, .014), (.084, .040), (.066, .048)], METAL, 8), b)
        b = f'foot.{S}'; Rf, an, _ = s.P[b]; q = lambda x, y, z: an + Rf @ V(x, y, z); [s.put(L, x, b) for x in sole(s, S, METAL, .078, .190, -.112, .050)]
        put(L, hull([q(x * xx, y, z) for x in (-1, 1) for xx, y, z in ((.064, -.096, -.045), (.060, -.082, .040), (.060, .030, .046), (.070, .040, -.045), (.070, .130, -.045), (.060, .172, -.045), (.052, .158, -.012), (.056, .090, .010))], RED, .008, 2), b); put(L, [bolt(q(x * .034, .140, .0), Rf @ V(0, .35, 1), .0085) for x in (-1, 1)] + [bar([q(-.072, .060, -.030), q(-.064, .046, .026), q(.064, .046, .026), q(.072, .060, -.030)], [Rf @ V(-1, 0, 0), Rf @ V(-.6, .3, 1), Rf @ V(.6, .3, 1), Rf @ V(1, 0, 0)], .024, .012, METAL)], b)


def polisher(s):
    """Intellect: a glass globe in a cage, the machine on the back with its handle over the head, a brush for a shoulder, rubber coils."""
    H, T, A, L = PLACES; h = s.o('head'); I = np.eye(3); w = s.slim; put = lambda place, obs, bone: [s.put(place, o, bone) for o in (obs if isinstance(obs, list) else [obs])]; BONE, GUM = 'armour_bone', 'armour_rubber'
    # ---- Helmet
    c = h + V(0, -.006, .138); r = .149; top = 1.02; put(H, _lathe('ring', [(r - .016, -.132), (r + .008, -.134), (r + .016, -.126), (r + .016, -.086), (r + .006, -.078), (r - .012, -.078)], c, U, BONE, 32), 'head'); put(H, _lathe('foot', [(r - .030, -.150), (r - .002, -.150), (r + .004, -.140), (r + .002, -.130), (r - .030, -.130)], c, U, BLACK, 30), 'head')
    put(H, [o for a in range(0, 360, 45) for o in [bolt(c + V(sin(rad(a)), cos(rad(a)), 0) * (r + .015) - U * .106, V(sin(rad(a)), cos(rad(a)), 0), .0098)]], 'head')
    dome = lambda a, e, rr: c + V(sin(rad(a)) * cos(rad(e)), cos(rad(a)) * cos(rad(e)), sin(rad(e)) * top) * rr
    for a in range(30, 360, 60): put(H, bar([dome(a, e, r + .004) for e in np.linspace(-32, 87, 11)], [dome(a, e, 1) - c for e in np.linspace(-32, 87, 11)], .0115, .0105, BONE), 'head')
    put(H, lathe('cap', [(.020, -.004), (.021, .006), (.014, .010), (.001, .011)], c + U * (r * top), U, BONE, 12), 'head')
    put(H, sheet([[dome(a, e, r - .006) for a in np.linspace(90, 270, 15)] for e in np.linspace(-34, 88, 9)], .003, 'armour_glass'), 'head'); put(H, sheet([[dome(a, e, r - .006) for a in np.linspace(-90, 90, 15)] for e in np.linspace(-34, 88, 9)], .0016, 'armour_pane'), 'head')
    # ---- Trunk: a plate with two dials, hoses beside it, bellows at the waist
    yf, yb = s.skin(0, 1.2, 1)[1] + .006, s.skin(0, 1.2, -1)[1] - .006; b0 = .020 * s.w['bust']; c = V(0, yf + .024 + b0, 1.232); put(T, box('chest', (.166 * w, .052, .262), c, BONE, bev=.010, seg=2), 'chest')
    for zz, hand in ((.050, 35), (-.030, -50)): put(T, dial(c + V(0, .026, zz), F, U, .030, hand), 'chest')
    for x in (-1, 1):
        for z in (-1, 1): put(T, block(c + V(x * .080 * w, .012, z * .118), F, U, (.046, .050, .046), BONE, 1, .0105), 'chest')
        put(T, [hose([V(x * .122 * w, yf + .018, 1.345), V(x * .126 * w, yf + .026, 1.23), V(x * .120 * w, yf + .018, 1.110)], .0285)] + [_lathe('end', [(.020, -.012), (.033, -.010), (.033, .012), (.020, .014)], V(x * (.122 if z > 1.2 else .120) * w, yf + .018, z), U, BONE, 14) for z in (1.350, 1.108)], ['spine', 'chest'])
    rows = [(1 + .085 * abs(sin(math.pi * i / 4)) ** .6, 1.018 + .100 * i / 16) for i in range(17)]; zs = [z for _, z in rows]; a_, d_ = np.interp(zs, s.zs, s.ws).max() + .012, np.interp(zs, s.zs, s.ds).max() + .014; put(T, _lathe('bellows', rows, V(0, 0, 0), U, GUM, 30, squash=(a_, d_)), ['pelvis', 'spine', 'chest'])
    y = d_ + .016; put(T, [bar([V(-.168, .050, 1.020), V(-.118, y * .9, 1.018), V(-.080, y, 1.000), V(.080, y, 1.000), V(.118, y * .9, 1.018), V(.168, .050, 1.020)], [V(-1, .2, 0), V(-.5, 1, 0), F, F, V(.5, 1, 0), V(1, .2, 0)], .032, .018, BONE)] + [o for k in (-1, 1) for o in block(V(k * .104, y * .96 + .006, 1.012), V(k * .3, 1, 0), U, (.038, .030, .048), BONE, 1, .008)], 'pelvis')
    for S, k in (('L', -1), ('R', 1)):
        bo = {'pelvis': .5, f'fauld_f.{S}': .25, f'fauld_b.{S}': .25}; M_ = ry(rad(-k * 20)); q = V(k * .216, 0, .945)
        for y_ in (.062, -.062): yy = F * y_; put(T, [box('hip', (.038, .088, .142), q + yy, BONE, M_, .009, seg=2), box('slot', (.014, .030, .078), q + yy + M_ @ V(k * .0155, 0, .0), GUM, M_, .004, seg=1)], bo); put(T, block(q + yy + V(-k * .016, 0, .084), X * k, U, (.046, .034, .034), BONE, 1, .0085), 'pelvis')
    # ---- The machine: a deep case with three dials, ribbed hoses in a frame of pipe, and its handle
    cz = 1.205; dp = .120; y0 = yb - .010; c = V(0, y0 - dp / 2, cz); W_ = .206 * w; put(T, box('case', (W_, dp, .402), c, BONE, bev=.012, seg=2), 'chest'); put(T, prism(cut_(W_ - .030, .330, .014), c - F * (dp / 2 + .002), I, .010, BONE, .003), 'chest')
    for zz, hand in ((.108, 20), (.022, -60), (-.064, 70)): put(T, dial(c + V(0, -dp / 2 - .007, zz), -F, U, .0335, hand), 'chest')
    for x in (-1, 1):
        for z in (-1, 1): put(T, block(c + V(x * (W_ / 2 - .012), -dp / 2 - .002, z * .180), -F, U, (.050, .046, .052), BONE, 1, .0125), 'chest')
        xx = x * (W_ / 2 + .036); put(T, [hose([V(xx, y0 - .052, cz + .172), V(xx, y0 - .052, cz - .168)], .0325, pitch=.026)] + [_lathe('end', [(.024, -.014), (.036, -.012), (.036, .012), (.024, .014)], V(xx, y0 - .052, cz + z * .178), U, BONE, 14) for z in (-1, 1)], 'chest')
        px = x * (W_ / 2 + .078); put(T, pipe([V(x * (W_ / 2 - .03), y0 - .062, cz + .200), V(px - x * .020, y0 - .062, cz + .200), V(px, y0 - .062, cz + .176), V(px, y0 - .062, cz), V(px, y0 - .062, cz - .176), V(px - x * .020, y0 - .062, cz - .200), V(x * (W_ / 2 - .03), y0 - .062, cz - .200)], .0105, BONE, 8, 26), 'chest')
        # from the globe's ring down into the case
        put(T, [hose([h + V(x * .066, -.150, .010), h + V(x * .074, -.196, -.008), V(x * .070 * w, y0 - .062, cz + .228), V(x * .070 * w, y0 - .062, cz + .196)], .0235, pitch=.019), _lathe('socket', [(.020, -.008), (.030, -.006), (.030, .010), (.020, .014)], V(x * .070 * w, y0 - .062, cz + .204), U, BONE, 14)], 'chest')
    hx, hy, zt = .182 * w, y0 - .020, h[2] + .385; put(T, pipe([V(-hx, hy, 1.50), V(-hx, hy, zt - .120), V(-hx * .97, hy, zt - .050), V(-hx * .70, hy, zt - .006), V(-hx * .3, hy, zt), V(hx * .3, hy, zt), V(hx * .70, hy, zt - .006), V(hx * .97, hy, zt - .050), V(hx, hy, zt - .120), V(hx, hy, 1.50)], .0200, BONE, 12, 40), 'chest')
    for k in (-1, 1): put(T, [_lathe('sleeve', [(.018, z), (.029, z), (.033, z + .006), (.033, z + hh - .006), (.029, z + hh), (.018, z + hh)], V(k * hx, hy, 0), U, BONE, 16) for z, hh in ((1.478, .050), (1.590, .036))] + [hose([V(k * hx, hy, 1.490), V(k * hx, hy, 1.44), V(k * hx * .96, hy + .004, 1.375)], .0300, pitch=.024)] + block(V(k * hx * .90, hy - .004, 1.360), -F, U, (.062, .066, .050), BONE, 1, .0105), 'chest')
    # the end of the scarf comes out below
    def rag(p): m = np.clip((1.0 - p[2]) / .12, 0, 1); k = np.clip(.5 + p[0] / .06, 0, 1); return {n: v for n, v in (('pelvis', 1 - m), ('fauld_b.R', m * k), ('fauld_b.L', m * (1 - k))) if v > .01}
    rng = random.Random(5); ends = [.850 + rng.uniform(-.035, .030) * (1 if i % 2 else -1) for i in range(9)]; put(T, sheet([[V(x, -d_ - .030 - .012 * sin(x * 70) - .030 * t, 1.000 + (e - 1.000) * t) for x, e in zip(np.linspace(-.046, .046, 9), ends)] for t in np.linspace(0, 1, 6)], .006, 'hero_scarf'), rag)
    # ---- Shoulders: the brush on the left, a cage around a coil on the right
    b = 'pauldron.L'; n = unit(V(-.84, -.44, .32)); c = s.o('upperarm.L') + V(-.106, -.050, .050) * (1 if w == 1 else .95); r = .206 * w; put(T, _lathe('dish', [(.001, -.034), (r * .5, -.034), (r * .92, -.018), (r, -.010), (r + .008, .0), (r + .008, .016), (r - .004, .022), (r - .016, .012), (.001, .008)], c, n, BONE, 36, ref=(0, 0, 1)), b); put(T, pipe([c + n * -.030 + frame(n, U) @ V(cos(a), 0, sin(a)) * r * .88 for a in np.linspace(0, 2 * math.pi, 13)], lambda l, L_: .017 * (.84 + .16 * abs(sin(l * 120)) ** .5), GUM, 8, 90), b)
    Q = frame(n, U); put(T, [ball('rivet', c + n * .012 + Q @ V(cos(a), 0, sin(a)) * (r + .006), .0068, IRON, seg=8) for a in np.linspace(0, 2 * math.pi, 15)[:-1]], b); rng = random.Random(3)
    for rr, m, ln, lift in ((.90, 30, .050, .026), (.70, 24, .050, .036), (.50, 17, .046, .042)):
        for i in range(m): a = 2 * math.pi * (i + rng.uniform(-.2, .2)) / m; e = Q @ V(cos(a), 0, sin(a)); f = np.cross(n, e); d = unit(e + n * (.55 + rng.uniform(-.1, .15))); base = c + e * r * (rr - .20) + n * (lift - .018); put(T, rod('tuft', base, base + d * (ln + rng.uniform(-.004, .008)), .0135 * rr ** .2, 'armour_bristle', .0165 * rr ** .25, seg=5), b)
    put(T, _lathe('hub', [(.001, .0), (.058, .0), (.062, .030), (.054, .046), (.040, .050), (.040, .060), (.030, .070), (.018, .072), (.018, .084), (.001, .086)], c, n, BLACK, 20), b); put(T, [rod('axle', c - n * .12, c, .024, BLACK, seg=12), box('seat', (.070, .110, .060), s.o('upperarm.L') + V(.006, -.004, .100), BONE, ry(rad(-14)), .010, seg=2), box('arm', (.036, .052, .096), s.o('upperarm.L') + V(-.050, -.004, .078), BONE, ry(rad(-38)), .008, seg=2)], b)
    b = 'pauldron.R'; c = s.o('upperarm.R') + V(.040, -.004, .018); M_ = ry(rad(8)); q = lambda x, y, z: c + M_ @ V(x, y, z); ex = .098
    put(T, hose([q(-.060, 0, .100), q(.012, 0, .072), q(.046, 0, -.006), q(.060, 0, -.080)], .080 * (1 if w == 1 else .93), pitch=.034, rib=.14, seg=16), b)
    for z in (.084, -.052):
        put(T, [rail(q(-ex, y * ex, z), q(ex, y * ex, z), F * y, .022, .018, BONE) for y in (-1, 1)] + [rail(q(ex, -ex, z), q(ex, ex, z), X, .022, .018, BONE)], b); put(T, [o for x in (-1, 1) for y in (-1, 1) for o in block(q(x * ex, y * ex, z), F * y, U, (.042, .034, .040), BONE, 1, .0088)], b)
    put(T, [rod('post', q(x * ex, y * ex, -.05), q(x * ex, y * ex, .085), .0095, BONE, seg=8) for x in (-1, 1) for y in (-1, 1)], b)
    # ---- Arms: a fat coil on the right, a pipe on the left
    u, e, f, hnd = s.o('upperarm.R'), s.o('forearm.R'), s.ax('forearm.R'), s.o('hand.R'); ua = s.ax('upperarm.R'); k = 1 if w == 1 else .94; put(A, hose([u + ua * .130, u + ua * .21, e + f * .012 + unit(ua - f) * .006, e + f * .09, e + f * .182], .099 * k, pitch=.040, rib=.15, seg=18, swell=lambda t: .84 + .16 * sin(math.pi * min(1, t * .95 + .05))), ['upperarm.R', 'forearm.R'])
    put(A, [_lathe('cuff', [(.060, .168), (.090, .166), (.097, .174), (.090, .232), (.082, .240), (.058, .238)], e, f, BONE, 24), _lathe('lip', [(.080, .216), (.098, .218), (.098, .232), (.080, .234)], e, f, BONE, 24)], 'forearm.R')
    r2 = s.w['shoulder'][3]; b = 'forearm.L'; e, f = s.o(b), s.ax(b); put(A, [tube(e, f, [(r2, .006), (r2 + .030, .004), (r2 + .034, .012), (r2 + .034, .034), (r2 + .027, .040), (r2 + .021, .150), (r2 - .004, .150)], BONE, 24), tube(e, f, [(r2, .150), (r2 + .018, .150), (r2 + .030, .166), (r2 + .032, .214), (r2 + .024, .222), (r2 - .002, .220)], BONE, 24)] + [pipe([e + unit(V(-1, 0, .3)) * (r2 + .030) + f * .03, e + unit(V(-1, 0, .3)) * (r2 + .040) + f * .10, e + unit(V(-1, 0, .3)) * (r2 + .032) + f * .18], .0085, GUM, 8, 10)], b)
    # ---- Legs: plates, bellows for knees, a grip on the shin, round boots
    for S, k in (('L', -1), ('R', 1)):
        b = f'thigh.{S}'; o, R = s.at(b); d = -R[:, 2]; put(L, [hull([o + R @ V(k * .010 + x * (.066 - .008 * (t < -.2)), .104 + yy, t) for x in (-1, 1) for yy in (0, .026) for t in (-.096, -.246)], BONE, .008, 2), hull([o + R @ V(k * .010 + x * (.060 - .008 * (t < -.2)), -.104 - yy, t) for x in (-1, 1) for yy in (0, .024) for t in (-.106, -.240)], BONE, .008, 2), box('side', (.030, .140, .150), o + R @ V(k * .116, .002, -.168), BONE, R, .010, seg=2)], b)
        put(L, [ball('rivet', o + R @ V(k * .010 + x * .046, .131, t), .0060, IRON, seg=8) for x in (-1, 1) for t in (-.118, -.222)], b); cc = o + R @ V(k * .008, .002, 0); put(L, tube(cc + d * .236, d, [(.088, 0), (.110, .002), (.114, .010), (.110, .030), (.088, .032)], BONE, 24), b)
        kn, Rk = s.at(f'shin.{S}'); dk = -Rk[:, 2]; put(L, hose([cc + d * .258, cc + d * .33, kn + V(0, -.002, 0), kn + dk * .050 + F * .002, kn + dk * .082 + F * .003], .123, pitch=.034, rib=.12, seg=20, swell=lambda t: 1 - .17 * t), [f'thigh.{S}', f'shin.{S}'])
        b = f'shin.{S}'; c = kn + Rk @ V(0, .004, 0); put(L, tube(c + dk * .070, dk, [(.066, 0), (.088, .002), (.092, .010), (.086, .040), (.074, .205), (.060, .215)], BONE, 20), b)
        q = lambda x, y, t: c + Rk @ V(x, y, -t); put(L, [hull([q(x * xx, y, t) for x in (-1, 1) for xx, y, t in ((.054, .078, .072), (.050, .104, .078), (.046, .070, .262), (.042, .094, .256))], BONE, .007, 2), hull([q(x * xx, -y, t) for x in (-1, 1) for xx, y, t in ((.050, .078, .080), (.046, .100, .086), (.042, .068, .250), (.038, .090, .244))], BONE, .007, 2)] + [hull([q(x * xx, y * yy, t) for y in (-1, 1) for xx, yy, t in ((.076, .040, .078), (.104, .034, .096), (.066, .040, .240), (.094, .032, .222))], BONE, .007, 2) for x in (-1, 1)], b)
        put(L, [rod('grip', q(-.026, .116, .112), q(.026, .116, .112), .0062, METAL, seg=8)] + [rod('stem', q(x * .024, .096, .112), q(x * .024, .116, .112), .0058, METAL, seg=8) for x in (-1, 1)] + [_lathe('hinge', [(.020, -.014), (.030, -.012), (.030, .008), (.020, .014), (.001, .015)], q(x * .088, .002, .046), Rk[:, 0] * x, BONE, 14) for x in (-1, 1)], b)
        an = s.o(f'foot.{S}'); put(L, hose([c + dk * .258, c + dk * .32, an + U * .055], .066, pitch=.026, seg=14), [f'shin.{S}', f'foot.{S}']); [s.put(L, x, y) for x, y in boot(s, S, BONE, BONE, GUM)]


SETS = {'breaker': breaker, 'mason': mason, 'drummer': drummer, 'courier': courier, 'polisher': polisher}
def build(name, arm, P, who):
    s = Suit(arm, P, who); SETS[name](s); return {p: join(obs, f'{name}_{p}') for p, obs in s.made.items() if obs}


def wear(M, name, places=PLACES):
    """Shows the plain outfit under the given places of a set: what goes is removed, what comes instead stays."""
    off, on = set(), set()
    for p in places: a, b = SWAP[name].get(p, ('', '')); off |= set(a.split()); on |= set(b.split())
    for k in [k for k in M if k in off or (k in ('tails_out', 'tucked', 'hair_flat') and k not in on)]: bpy.data.objects.remove(M.pop(k))


ALT = ('tails_out', 'tucked', 'hair_flat')
def dress(M, A, name=None, place=None):
    """Shows the plain outfit, or one with a single piece of a set on, for the light baked into it."""
    off, on = (set(x.split()) for x in SWAP[name].get(place, ('', ''))) if name else (set(), set())
    for k, o in M.items(): o.hide_render = k in off or k in ALT and k not in on
    for k, o in A.items(): o.hide_render = k != (name, place)


def export_all(path):
    """One file with the skeleton and everything a hero can wear, for the man and the woman. Meshes are called man_body, woman_mason_torso and so on."""
    import hero, json
    reset(); rig = Helped(hero.rig, hero.REST); arm, P = build_armature(rig, hero.REST); tri = {}; made = []
    for who in ('man', 'woman'):
        M = model(rig, arm, P, who, True); A = {(n, p): o for n in SETS for p, o in build(n, arm, P, who).items()}; dress(M, A); contact([o for k, o in M.items() if k not in ALT], .30, 32)
        for k, (n, p) in {'tails_out': ('breaker', 'torso'), 'tucked': ('breaker', 'legs'), 'hair_flat': ('drummer', 'head')}.items(): dress(M, A, n, p); A[n, p].hide_render = True; contact([M[k]], .30, 32)
        for k, o in A.items(): dress(M, A, *k); contact([o], .30, 32)
        for o in M.values(): shade(o)
        for k, o in M.items(): o.name = o.data.name = f'{who}_{k}'
        for (n, p), o in A.items(): o.name = o.data.name = f'{who}_{n}_{p}'; tri[o.name] = sum(len(f.vertices) - 2 for f in o.data.polygons)
        for o in [*M.values(), *A.values()]: o.hide_render = True; made.append(o)
    for o in made: o.hide_render = False
    print('triangles', tri); export(path, anim=False)


def icons(folder):
    """A small picture of every piece for the interface, lit like a shop window, nothing behind it."""
    import hero; from PIL import Image
    os.makedirs(folder, exist_ok=True); reset(); rig = Helped(hero.rig, hero.REST); arm, P = build_armature(rig, hero.REST); A = {(n, p): o for n in SETS for p, o in build(n, arm, P, 'man').items()}; contact([*A.values()], .12, 24); people.LOOK = dict(hero.REST)
    if 'armour_pane' in bpy.data.materials: bpy.data.materials['armour_pane'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .10
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = False; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 128; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .56, .58, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.3
    def lamp(at, power, col): l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = power; l.data.color = col; l.rotation_euler = Vector(ROT @ -V(*at)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
    lamp((-.6, -.8, 1.2), 5, (1, .95, .86)); lamp((1, .9, .8), 4, (1, .93, .82)); lamp((-1, .8, .2), 1.6, (.6, .8, 1)); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    for (n, p), o in A.items():
        for q in A.values(): q.hide_render = q is not o
        v = np.array([ROT.T @ np.array(x.co) for x in o.data.vertices])
        if p in ('arms', 'legs'):          # the pair stands close together for the picture
            k = np.sign(v[:, 0]); near = .125 if p == 'legs' else .15; off = -k * (np.array([np.abs(v[k == s][:, 0]).mean() for s in (-1, 1)])[((k + 1) / 2).astype(int)] - near)
            for x, d in zip(o.data.vertices, off): x.co = ROT @ (ROT.T @ np.array(x.co) + X * d)
            v[:, 0] += off
        if p == 'legs':                   # what was held by the thigh has sunk onto what stands on the ground, as on the floor in the game
            for s in (-1, 1):
                mine = k == s; spans = sorted((v[list(f.vertices), 2].min(), v[list(f.vertices), 2].max()) for f in o.data.polygons if mine[f.vertices[0]]); top = spans[0][0]; drop = 0; cuts = []
                for a_, b_ in spans:
                    if a_ > top + .002: drop += a_ - top + .004; cuts.append((a_, drop))
                    top = max(top, b_)
                z = v[:, 2].copy()
                for a_, d_ in cuts: v[:, 2] = np.where(mine & (z >= a_ - 1e-6), z - d_, v[:, 2])
            for x, q in zip(o.data.vertices, v): x.co = ROT @ q
        az, el = {'head': (28, 8), 'torso': (205, 10), 'arms': (20, 35), 'legs': (25, 8)}[p]; d = V(sin(rad(az)) * cos(rad(el)), cos(rad(az)) * cos(rad(el)), sin(rad(el))); mid = (v.min(0) + v.max(0)) / 2; r = unit(np.cross(d, U)); u = np.cross(r, d); q = v - mid; size = max(np.ptp(q @ r), np.ptp(q @ u)) * 1.06; mid = mid + r * (q @ r).max() / 2 + r * (q @ r).min() / 2 + u * ((q @ u).max() + (q @ u).min()) / 2
        cam.data.ortho_scale = size; cam.location = ROT @ (mid + d * 4); cam.rotation_euler = Vector(ROT @ -d).to_track_quat('-Z', 'Y').to_euler(); f = f'{folder}/{n}_{p}.png'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = Image.open(f).convert('RGBA'); a = np.array(im); a[..., 3] = np.where(a[..., 3] > 110, 255, 0); Image.fromarray(a).save(f)


if __name__ == '__main__':
    import hero, people
    if sys.argv[1] == 'export': export_all(os.path.abspath(sys.argv[2])); sys.exit()
    if sys.argv[1] == 'icons': icons(os.path.abspath(sys.argv[2])); sys.exit()
    _, out, who, sets, views, size = sys.argv[1:7]; LOOK = dict(hero.REST); reset(); rig = Helped(hero.rig, hero.REST); arm, P = build_armature(rig, hero.REST); M = model(rig, arm, P, who, True); A = build(sets, arm, P, who); wear(M, sets)
    print('triangles', who, {k: sum(len(p.vertices) - 2 for p in q.data.polygons) for k, q in A.items()})
    if 'armour_pane' in bpy.data.materials: bpy.data.materials['armour_pane'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .10
    contact([*M.values(), *A.values()], .30, 32); [shade(o) for o in M.values()]; people.LOOK = LOOK
    look(out, arm, rig, P, views.split(','), int(size), lambda n, t: hero.show(next(c for c in hero.CLIPS if c.name == n), t))
