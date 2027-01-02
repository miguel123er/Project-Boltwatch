"""The Scuff: a shoeshine box off the square that runs in packs on four legs. Low, two brushes for jaws, a warm lamp on a stalk. Run: python scuff.py [preview.png "clip@time@angle,..." size]"""
import sys
from rig import *
import motion

LEGS = {'FL': (-1, 1), 'FR': (1, 1), 'BL': (-1, -1), 'BR': (1, -1)}
TALL, HIPR, HIPF, UP, LOW, TOER, TOEF = .36, .20, .21, .25, .37, .40, .33           # body height, where the legs begin, their two lengths, where the feet stand
S = dict(px=0, pf=0, pu=0, py=0, pp=0, pr=0, cp=0, cr=0, hy=0, hp=0, bo=16, bp=0, br=0, ls=0, lf=0, lg=0, **{f'{k}{c}': 0 for k in LEGS for c in 'rfu'})


class Quad:
    """Body, lid, face, two brushes, a stalk in two parts and four legs that reach for the ground by themselves."""
    def __init__(self, stance):
        self.stance = dict(stance); self.d = {}; self.parents = {'root': None, 'pelvis': 'root', 'chest': 'pelvis', 'head': 'pelvis', 'brush.L': 'head', 'brush.R': 'head', 'stalk': 'pelvis', 'lamp': 'stalk'}
        for k in LEGS: self.parents.update({f'thigh.{k}': 'pelvis', f'shin.{k}': f'thigh.{k}'})

    def solve(self, q):
        B = body(q['py'], q['pp'], q['pr']); P = np.array([q['px'], q['pf'], TALL + q['pu']]); up = lambda M, o, l: (np.column_stack([M[:, 0], M[:, 2], -M[:, 1]]), o, l)
        at = lambda r, f, u: P + B @ np.array([r, f, u]); out = {'root': (np.column_stack([[1, 0, 0], [0, 0, 1], [0, -1, 0]]), np.zeros(3), .2), 'pelvis': up(B, P, .2)}
        out['chest'] = up(B @ body(0, q['cp'], q['cr']), at(0, -.10, .13), .2); H = B @ body(q['hy'], q['hp'], 0); h = at(0, .26, .0); out['head'] = up(H, h, .12)
        for s, k in (('L', -1), ('R', 1)):
            d = H @ body(k * q['bo'], -q['bp'], 0); out[f'brush.{s}'] = (d @ np.column_stack([[1, 0, 0], [0, 1, 0], [0, 0, 1]]) @ ry(rad(k * q['br'])), h + H @ np.array([k * .165, .02, -.03]), .28)
        L = B @ body(0, -14 + q['lf'], q['ls']); o = at(.13, -.27, .10); out['stalk'] = up(L, o, .34); M = L @ body(0, 30 + q['lf'] * .7, q['ls'] * .7); out['lamp'] = up(M, o + L[:, 2] * .34, .2)
        for n, (k, j) in LEGS.items():
            a = at(k * HIPR, j * HIPF, -.04); toe = np.array([k * TOER + q[n + 'r'], j * TOEF + q[n + 'f'], q[n + 'u']]); T = toe * (1 - q['lg']) + (P + B @ (toe - [0, 0, TALL])) * q['lg']
            mid, end, nn = limb(a, T, UP, LOW, B @ unit(np.array([k * .8, j * .45, 1.2]))); out[f'thigh.{n}'] = (frame(mid - a, nn), a, UP); out[f'shin.{n}'] = (frame(end - mid, nn), mid, LOW)
        return out


rig = Quad(S)


def model():
    arm, P = build_armature(rig, dict(S, bo=0)); parts = []
    def put(o, bone): rigid(o, arm, bone); parts.append(o); return o
    X, F, U = np.eye(3); c = P['pelvis'][1]; h = P['head'][1]
    # the box: boards, brass straps round both ends, a drawer that no longer shuts
    put(box('box', (.44, .58, .25), c, 'oak', bev=.03, taper=1.12, density=110), 'pelvis'); put(box('base', (.52, .67, .045), c - U * .125, 'leather', bev=.016), 'pelvis')
    for f in (-.20, .20): put(box(f'strap{f}', (.485, .05, .262), c + F * f, 'patina', bev=.014, taper=1.09), 'pelvis'); [put(ball(f'stud{f}{k}{u}', c + F * f + X * k * (.238 + (.0 if u > 0 else .012)) + U * u, .015, 'steel', seg=8), 'pelvis') for k in (-1, 1) for u in (-.07, .07)]
    put(box('drawer', (.34, .16, .13), c - F * .315 - U * .01 + X * .01, 'oak', body(5, 0, 0), bev=.014, density=110), 'pelvis'); put(box('hole', (.29, .11, .02), c - F * .325 + U * .052 + X * .01, 'pupil', body(5, 0, 0), bev=.004), 'pelvis'); put(ball('pull', c - F * .402 - U * .01, .024, 'patina', seg=12), 'pelvis')
    a = c - F * .36 + U * .05 - X * .09; put(sdf_mesh('cloth', lambda p: smin(.03, ellipsoid(p, a, (.07, .05, .03)), ellipsoid(p, a - F * .045 - U * .10, (.055, .018, .11)), ellipsoid(p, a - F * .04 - U * .09 - X * .05, (.035, .016, .08))), a - [.15, .13, .26], a + [.13, .10, .07], 'rag', .011), 'pelvis')
    # tins of polish on one side, a bottle on the other
    for i, f in enumerate((-.06, .08)): put(lathe(f'tin{i}', [(.02, 0), (.060, .004), (.062, .030), (.055, .034), (.055, .046), (.02, .048)], c + X * .228 + F * f + U * (.02 - .03 * i), X, ('post_red', 'rust')[i], 20), 'pelvis')
    put(rod('bottle', c - X * .262 - U * .09 + F * .02, c - X * .250 + U * .06 + F * .02, .038, 'parade_ochre', seg=14), 'pelvis'); put(rod('cork', c - X * .250 + U * .05 + F * .02, c - X * .247 + U * .10 + F * .02, .018, 'leather', seg=10), 'pelvis'); put(box('loop', (.03, .11, .025), c - X * .262 + F * .02 - U * .01, 'leather', bev=.006), 'pelvis')
    # lid with the iron rest where the shoe used to stand, and the bolt that holds it all
    l = c + U * .135; put(box('lid', (.47, .61, .045), l, 'oak', bev=.016, density=110), 'chest'); put(lathe('post', [(.085, 0), (.085, .014), (.040, .03), (.034, .085), (.055, .10)], l + U * .018 + F * .03, U, 'steel_rust', 18), 'chest')
    def sole(u, g): return [l + U * u + F * (.03 + y * g) + X * x * g for x, y in [(.0, .225), (.050, .205), (.078, .150), (.080, .085), (.056, .010), (.050, -.060), (.060, -.120), (.046, -.170), (0, -.190), (-.046, -.170), (-.060, -.120), (-.050, -.060), (-.052, .010), (-.066, .085), (-.062, .150), (-.042, .205)]]
    def slab(n, u0, u1, g, m): k = 16; o = mesh_obj(n, sole(u0, g) + sole(u1, g), [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], m); bevel(o, .007, 2); box_uv(o.data, 64); return o
    put(slab('rest', .112, .140, 1.0, 'steel_rust'), 'chest'); put(slab('tread', .138, .148, .84, 'leather'), 'chest'); put(box('heel', (.10, .025, .05), l + U * .165 - F * .145, 'steel_rust', bev=.010), 'chest')
    put(lathe('boss', [(.085, 0), (.085, .012), (.06, .026)], l + U * .018 - F * .235, U, 'patina', 20), 'chest'); put(lathe('nut', [(.042, .02), (.042, .062), (.032, .07)], l + U * .018 - F * .235, U, 'steel', 6), 'chest')
    m = l + U * .024 + X * .15 + F * .20; put(sdf_mesh('moss', lambda p: ellipsoid(p, m, (.085, .10, .026)) + .009 * np.sin(p[:, 0] * 70) * np.sin(p[:, 1] * 61), m - [.13, .15, .05], m + [.13, .15, .05], 'moss', .012), 'chest')
    # face: one big eye in a brass ring, like a keyhole's plate
    put(box('face', (.22, .07, .19), h + F * .035, 'steel_rust', bev=.03), 'head'); put(lathe('ring', [(.060, .05), (.088, .055), (.088, .095), (.066, .105), (.058, .08)], h + U * .012, F, 'patina', 28), 'head'); put(ball('eye', h + F * .070 + U * .012, .057, 'eye', squash=(1, .55, 1), seg=20), 'head'); put(box('lidtop', (.20, .07, .022), h + F * .088 + U * .100, 'patina', body(0, 14, 0), bev=.008), 'head')
    # the brushes: wooden backs, bristles turned inwards
    for s, k in (('L', -1), ('R', 1)):
        R, o, _ = P[f'brush.{s}']; put(ball(f'hinge{s}', o, .045, 'steel', seg=14), f'brush.{s}'); put(rod(f'arm{s}', o, o + F * .11 + X * k * .035, .024, 'steel', seg=10), f'brush.{s}'); b = o + F * .22 + X * k * .035
        put(box(f'back{s}', (.036, .30, .105), b, 'oak', bev=.016, density=110), f'brush.{s}'); put(box(f'bind{s}', (.030, .27, .085), b - X * k * .022, 'leather', bev=.008), f'brush.{s}')
        for i in range(11):
            for j in range(4): q = b + F * (-.122 + .0244 * i) + U * (-.033 + .022 * j) - X * k * .030; put(rod(f'hair{s}{i}{j}', q, q - X * k * (.062 + .010 * ((i * 5 + j * 3) % 3)) + F * .008 * ((i + j) % 2), .0085, 'hair' if (i * 3 + j) % 5 else 'eyewhite', .012, seg=5), f'brush.{s}')
    # the lamp people read their paper by while they waited
    R, o, n = P['stalk']; A = R[:, 1]; put(lathe('socket', [(.045, -.02), (.045, .03), (.028, .05)], o, A, 'patina', 16), 'pelvis'); put(rod('stalk', o, o + A * n, .016, 'steel', seg=10), 'stalk'); [put(lathe(f'coil{i}', [(.016, 0), (.030, .008), (.016, .016)], o + A * (.06 + .024 * i), A, 'patina', 12), 'stalk') for i in range(5)]
    R, o, n = P['lamp']; A = R[:, 1]; put(ball('knee', o, .027, 'patina', seg=12), 'lamp'); put(rod('neck', o, o + A * .10, .014, 'steel', seg=10), 'lamp'); e = o + A * .15; put(ball('bulb', e - U * .012, .058, 'lamp_warm', seg=18), 'lamp'); put(lathe('shade', [(.022, .075), (.040, .070), (.098, .012), (.104, -.004), (.092, .006), (.030, .060)], e, U, 'patina', 24), 'lamp')
    for n, (k, j) in LEGS.items():
        R, o, l1 = P[f'thigh.{n}']; A = R[:, 1]; put(ball(f'hip{n}', o, .055, 'patina', seg=16), f'thigh.{n}'); put(rod(f'th{n}', o, o + A * l1, .032, 'steel', .026, seg=12), f'thigh.{n}')
        R, o, l2 = P[f'shin.{n}']; A = R[:, 1]; put(ball(f'kn{n}', o, .042, 'steel', seg=14), f'shin.{n}'); put(lathe(f'sh{n}', [(.018, .0), (.036, .04), (.033, .17), (.021, .27), (.015, .31)], o, A, 'rust' if n == 'BL' else 'enamel_small', 16), f'shin.{n}'); put(lathe(f'pad{n}', [(.016, .285), (.036, .305), (.040, .345), (.022, .368)], o, A, 'leather', 14), f'shin.{n}')
    return arm, P, join(parts, 'Scuff')


W = 2 * math.pi
def loop(name, L, fn, **e): return Clip(name, L, fn=lambda t: dict(S, **fn(t)), loop=True, **e)
def trot(stride, duty, way, lift, bob, lean):
    """Two feet down, two in the air, crosswise. A standing foot moves back at one speed, so it doesn't slide."""
    dr, df = sin(rad(way)), cos(rad(way))
    def fn(t):
        q = {}
        for n, (k, j) in LEGS.items():
            ph = (t + (.5 if k * j > 0 else 0)) % 1
            if ph < duty: x, u = .5 - ph / duty, 0
            else: g = (ph - duty) / (1 - duty); x, u = -.5 + g * g * (3 - 2 * g), sin(math.pi * g)
            q[n + 'f'] = df * x * stride; q[n + 'r'] = dr * x * stride; q[n + 'u'] = lift * u
        a = W * t; q.update(pu=-.02 + bob * cos(2 * a), pr=3 * sin(a) + lean * dr * .6, pp=lean * df + 2.5 * sin(2 * a), py=3 * sin(a) * df, hp=-lean * df * .6, hy=-4 * sin(a), cr=2 * sin(a + 1), cp=-1.5 + 1.5 * sin(2 * a + 1), ls=9 * sin(a - .9), lf=-lean * df * .8 + 5 * sin(2 * a - .9), bo=16 + 7 * sin(2 * a), br=5 * sin(a)); return q
    return fn
def feet(**k): return {f'{n}{c}': v for n in LEGS for c, v in k.items()}
def pair(j, **k): return {f'{n}{c}': v for n, (_, y) in LEGS.items() if y == j for c, v in k.items()}

CLIPS = [
    loop('idle', 1.2, lambda t: dict(pu=.008 * sin(W * 2 * t), pp=1.5 * sin(W * t), bo=18 + 8 * sin(W * 2 * t), br=6 * sin(W * 2 * t + 1), hy=7 * sin(W * t), ls=4 * sin(W * t - 1), lf=3 * sin(W * 2 * t - 1))),
    Clip('walk', .30, fn=lambda t: dict(S, **trot(.52, .42, 0, .09, .018, 7)(t)), loop=True, speed=.52 / (.42 * .30)), Clip('walk_back', .36, fn=lambda t: dict(S, **trot(.36, .5, 180, .06, .012, 5)(t)), loop=True, speed=2.0),
    Clip('walk_left', .36, fn=lambda t: dict(S, **trot(.34, .5, -90, .06, .012, 5)(t)), loop=True, speed=.34 / .18), Clip('walk_right', .36, fn=lambda t: dict(S, **trot(.34, .5, 90, .06, .012, 5)(t)), loop=True, speed=.34 / .18),
    # at work: shines a stone that will never be a shoe
    loop('work', 1.6, lambda t: dict(pf=.03 + .025 * sin(W * 4 * t), pp=15 + 2 * sin(W * 4 * t), pu=.035, hp=12, hy=10 * sin(W * t), py=6 * sin(W * t), bo=9 + 9 * sin(W * 4 * t), bp=-14, br=14 * sin(W * 4 * t), lf=-6 + 4 * sin(W * 4 * t - 1), ls=5 * sin(W * t - .6))),
    # looks up, hops and claps its brushes together twice
    Clip('notice', .80, [(.10, 'out', dict(pu=-.08, pp=5, bo=6, hp=6, lf=10)), (.20, 'out', dict(pu=.12, pp=-16, hp=-8, bo=50, bp=12, lf=-16, **pair(1, u=.16, f=.05), **pair(-1, u=.03))), (.30, 'in', dict(pu=-.05, pp=-4, **feet(u=0, f=0))), (.36, 'snap', dict(bo=0)), (.45, 'out', dict(bo=42, pu=0)), (.52, 'snap', dict(bo=0)), (.80, 'io', dict(S))], free=.62, plain=True),
    # sits back on its hind legs, brushes wide, then jumps at the knees
    Clip('leap', 1.35, [(.18, 'out', dict(pu=-.10, pf=-.09, pp=-9, bo=52, bp=14, hp=-4, lf=16)), (.42, 'io', dict(pu=-.09, pf=-.13, pp=-16, bo=62, bp=20, lf=22)), (.48, 'in', dict(pu=-.02, pf=.02, pp=-12, lf=-10, lg=0)), (.58, 'out', dict(pu=.26, pf=.08, pp=2, bo=48, lf=-26, lg=1, **pair(1, f=.10, u=.14, r=0), **pair(-1, f=-.22, u=.06))), (.66, 'snap', dict(bo=-4, br=10, pp=12, bp=0)), (.74, 'in', dict(pu=-.11, pf=.02, pp=9, lg=0, lf=18, **feet(u=0, f=0))), (.90, 'io', dict(pu=-.04, pp=-5, bo=8, lf=-8, pf=0)), (1.02, 'io', dict(pu=-.06, pp=3, hy=14, lf=4)), (1.18, 'io', dict(hy=-10)), (1.35, 'io', dict(S))], active=[.50, .72], move=[.46, .74, 2.3], impact=.74, free=1.20, plain=True),
    # close by: both brushes round the shins
    Clip('clap', .95, [(.16, 'out', dict(bo=58, pf=-.07, pu=-.05, pp=-6, bp=8, lf=10)), (.36, 'io', dict(bo=70, pf=-.09, pu=-.07, pp=-9, lf=14)), (.45, 'snap', dict(bo=-5, pf=.13, pp=8, pu=-.03, lf=-14, br=8)), (.58, 'io', dict(bo=14, pf=.07)), (.95, 'io', dict(S))], active=[.38, .48], move=[.36, .46, .30], impact=.44, free=.80, plain=True),
    Clip('flinch', .55, [(.07, 'snap', dict(pf=-.07, pp=-20, pr=9, pu=.03, bo=46, hy=-16, cp=-16, lf=26, ls=-12, **pair(1, u=.10, f=-.04))), (.20, 'in', dict(pp=5, pr=-4, pu=-.07, cp=4, lf=-12, ls=8, **feet(u=0, f=0))), (.55, 'io', dict(S))], free=.42, plain=True),
    # goes over backwards, lands on its lid, kicks twice and folds its legs
    Clip('fall', 1.60, [(.10, 'snap', dict(pu=.26, pp=-50, pr=12, pf=-.10, bo=64, cp=-20, lg=1, lf=30, **feet(u=.04))), (.28, 'lin', dict(pu=.44, pp=-120, pr=8, pf=-.24, lf=-66)), (.44, 'in', dict(pu=-.055, pp=-184, pr=-6, pf=-.34, cp=0, lf=-62, bo=30, **feet(u=.10))), (.54, 'out', dict(pu=.015, pp=-176, pr=9)), (.66, 'in', dict(pu=-.055, pp=-181, pr=30)), (.74, 'snap', dict(**pair(1, u=-.05, f=.08), **pair(-1, u=.16, f=.06))), (.86, 'snap', dict(**pair(1, u=.18, f=-.10), **pair(-1, u=-.03, f=-.06), pr=90, pu=-.01)), (1.05, 'io', dict(**pair(1, u=.10, f=-.05), **pair(-1, u=.12, f=.05), bo=40)), (1.60, 'io', dict(**pair(1, u=.20, f=-.16), **pair(-1, u=.20, f=.16), FLr=.20, BLr=.18, FRr=-.20, BRr=-.18, bo=30, pr=93, lf=-50))], pop=.05, impact=.43, plain=True),
]

LAG = {'lf': (4.2, .22), 'ls': (4.0, .22), 'cp': (6, .35), 'hy': (5, .5), 'bo': (9, .5)}
def perform(r, clip, fps, weight=1.0):
    """Corners rounded off, and a lamp, a lid and brushes that swing on after the body has stopped."""
    n = round(clip.length * fps); ts = [min(i / fps, clip.length) for i in range(n + 1)]; out = [clip.sample(r, t) for t in ts]
    if clip.loop: return out
    T = np.array(ts); ends = np.clip(T / .05, 0, 1) * (np.clip((clip.length - T) / .15, 0, 1))
    for k in S:
        raw = np.array([p[k] for p in out], float)
        if np.ptp(raw) < 1e-6: continue
        x = motion.smooth(raw, .008 * fps) if k[-1] != 'u' or k == 'pu' else raw
        if k in LAG: y = motion.spring(x, *LAG[k], 1 / fps); x = x + 14 * np.tanh((y - x) / 14)
        x = raw + (x - raw) * ends
        for p, v in zip(out, x): p[k] = float(v)
    return out
motion.perform = perform


def show(c, t): p = perform(rig, c, 60); return p[min(round(t * 60), len(p) - 1)]


if __name__ == '__main__':
    reset(); arm, P, mesh = model(); print('triangles', sum(len(p.vertices) - 2 for p in mesh.data.polygons)); by = {c.name: c for c in CLIPS}
    if sys.argv[1:] == ['floor']:                       # the lowest point of every move, in centimetres
        for c in CLIPS:
            lo = []
            for i in range(0, round(c.length * 60) + 1, 3): set_pose(arm, rig, P, show(c, i / 60)); bpy.context.view_layer.update(); e = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()); v = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', v); m = np.array(e.matrix_world); lo.append(round(100 * float((v.reshape(-1, 3) @ m[2, :3] + m[2, 3]).min())))
            print(c.name, lo)
    elif len(sys.argv) > 1:
        pics = []
        for s in (sys.argv[2] if len(sys.argv) > 2 else 'idle@0@30,idle@0@90,idle@0@200').split(','):
            n, t, a = s.split('@'); pics.append((f'{n} {t}', (lambda n=n, t=t: set_pose(arm, rig, P, show(by[n], float(t)))), (float(a), 14)))
        preview(sys.argv[1], pics, size=int(sys.argv[3]) if len(sys.argv) > 3 else 300, cols=min(5, len(pics)), target=(0, 0, .42), dist=2.9, samples=8)
    else:
        contact([mesh], .22); bake(arm, rig, P, CLIPS); A = os.path.join(TEX, '..'); export(os.path.join(A, 'Characters', 'Scuff.fbx')); write_events(os.path.join(A, 'Characters', 'ScuffClips.json'), CLIPS)
