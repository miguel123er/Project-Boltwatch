"""Armour for the two heroes, built from robots' parts after the approved drawings (concept art made with Codex, see CREDITS.md).
Every set has four places: head, torso (with shoulders and back), arms, legs. Each place is its own mesh on hero.py's skeleton.
Weight runs through a steel frame: bars are bolted to each other, never strapped. Joints stay free where the body bends.
Look: python armour.py look sheet.png man|woman breaker view,view size      views as in people.py"""
import sys
from people import *

PLACES = ('head', 'torso', 'arms', 'legs')
METAL, IRON = 'armour_steel', 'steel_rust'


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
    s.put(T, box('dark', (2 * w - .03, t * .4, 2 * h - .03), c - R[:, 1] * .006, 'rubber', R, .002, seg=1), 'chest')
    for i in range(4): s.put(T, box('slat', (2 * w - .044, t * .55, .013), c + R @ V(0, .003, -.0375 + .025 * i), METAL, R @ rx(rad(-24)), .003, seg=2), 'chest')
    for x in (-1, 1):
        for zz in (-1, 1): s.put(T, bolt(c + R @ V(x * (w - .013), t / 2, zz * (h - .013)), R[:, 1], .0075), 'chest')
    # shoulders: a cap, two plates that slide under it, two ribs that carry it to the frame
    for S, k in (('L', -1), ('R', 1)):
        at = s.o(f'upperarm.{S}') + V(-k * .012, -.004, .004); d = unit(V(k * .93, 0, -.37)); half = {f'clavicle.{S}': .45, f'upperarm.{S}': .55}; r = .126 * s.slim
        def cap(p, a0, a1, rr, th, squash=1.0):
            q = p - at; t = q @ d; n = np.linalg.norm(q * V(1, 1, 1), axis=1); e = q - np.outer(t, d); up = e @ unit(U - d * (U @ d)); return smax(.004, np.maximum(n - rr, rr - th - n), np.maximum(np.maximum(a0 - t, t - a1), -up * .9 - .032))
        s.put(T, lighten(sdf_mesh('Cap', lambda p: cap(p, .004, .2, r, .010), at - .16, at + .16, 'armour_teal', .0056), .25), half)
        e = s.ax(f'upperarm.{S}'); up = unit(U - e * (U @ e)); sd = np.cross(e, up); low = {f'clavicle.{S}': .2, f'upperarm.{S}': .8}
        for i, (rr, t) in enumerate(((r * .97, .064), (r * .91, .104))):        # two bent plates slide under each other down the arm, the lower edge of each stands off
            A = at + e * t; pts, nn = [], []
            for a in np.linspace(-112, 112, 17): q = up * cos(rad(a)) + sd * sin(rad(a)); pts.append(A + q * rr - e * .020 * abs(a / 112) ** 2); nn.append(q - e * .34)
            s.put(T, bar(pts, nn, .052, .009, 'armour_cream'), low); s.put(T, bar([p + unit(n) * .002 + e * .022 for p, n in zip(pts, nn)], nn, .012, .014, 'armour_cream'), low)
            for a in (-84, 84): q = up * cos(rad(a)) + sd * sin(rad(a)); s.put(T, bolt(A + q * (rr + .005) - e * .016, q - e * .34, .0062), low)
        # two ribs rise from the frame's top joint, lie over the cap and come down to the joint behind
        P0, P1 = ends[k]; slide = lambda a, b, t: (lambda w: (a * sin((1 - t) * w) + b * sin(t * w)) / sin(w))(math.acos(np.clip(a @ b, -1, 1)))
        for lean, rr in ((-.10, r + .012), (.30, r + .007)):
            tp = unit(unit(U - d * (U @ d)) + d * lean); q0, q1 = P0 - at, P1 - at; n0, n1 = np.linalg.norm(q0), np.linalg.norm(q1); pts = [at + slide(unit(q0), tp, t) * (n0 + (rr - n0) * min(1, t * 2.2)) for t in np.linspace(0, 1, 9)] + [at + slide(unit(q1), tp, t) * (n1 + (rr - n1) * min(1, t * 2.2)) for t in np.linspace(1, 0, 9)[1:]]
            def share(p): t = .55 * np.clip((p[2] - 1.31) / .09, 0, 1); return {'chest': 1 - t, f'clavicle.{S}': t * .5, f'upperarm.{S}': t * .5}
            s.put(T, bar(pts, [p - at for p in pts], .028, .015, METAL), share)
            for m in (4, 12): s.put(T, bolt(pts[m] + unit(pts[m] - at) * .008, pts[m] - at, .0062), share)
    for S, k in (('L', -1), ('R', 1)):
        r2 = s.w['shoulder'][3]; sleeve_(s, 'arms', f'forearm.{S}', .018, .205, r2 + .024, r2 + .015, .006, 'armour_teal', 9)
        at, d, n1, n2 = sleeve_(s, 'legs', f'shin.{S}', .055, .318, .099, .078, .007, 'armour_teal', 11, wide=.034); out = unit(X * k - d * (X[0] * k * d[0])); damper(s, 'legs', f'shin.{S}', at + d * .085 + out * .118, at + d * .285 + out * .102, out=out)


SETS = {'breaker': breaker}
def build(name, arm, P, who):
    s = Suit(arm, P, who); SETS[name](s); return {p: join(obs, f'{name}_{p}') for p, obs in s.made.items() if obs}


if __name__ == '__main__':
    import hero
    _, out, who, sets, views, size = sys.argv[1:7]; LOOK = dict(hero.REST); reset(); arm, P = build_armature(hero.rig, hero.REST); M = model(hero.rig, arm, P, who, True); A = build(sets, arm, P, who)
    for k in ('braces', 'tails', 'trousers'): bpy.data.objects.remove(M.pop(k))       # what this armour takes away
    print('triangles', who, {k: sum(len(p.vertices) - 2 for p in q.data.polygons) for k, q in A.items()})
    contact([*M.values(), *A.values()], .30, 32); [shade(o) for o in M.values()]; import people; people.LOOK = LOOK
    look(out, arm, hero.rig, P, views.split(','), int(size), lambda n, t: hero.show(next(c for c in hero.CLIPS if c.name == n), t))
