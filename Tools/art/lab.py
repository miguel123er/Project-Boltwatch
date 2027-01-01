"""The lab under City Hall: where the game begins, and the stairs up to the Mason's hall. Run: python lab.py [preview.png [view,view]]
One coordinate system with hall.py: x right, y towards the gate, z up. Lamps, robots and things to use go into Lab.json for the game."""
import sys, json
import hall as H
from hall import *

Z = -5.4                                    # the lab's floor
rng = np.random.default_rng(1951); H.rng = rng
info = {'lamps': [], 'spots': [], 'foes': [], 'route': [], 'rooms': []}
rooms = []
P3 = lambda x, y, z=0.0: np.array([x, y, Z + z], float)


def lamp(at, colour, power, reach, kind='', tube=''): info['lamps'].append(dict(at=[round(float(v), 3) for v in at], colour=colour, power=power, reach=reach, kind=kind, tube=tube))
def spot(kind, at, yaw=0, text='', name=''): info['spots'].append(dict(kind=kind, at=[round(float(v), 3) for v in at], yaw=yaw, text=text, name=name))
COOL, WARM, PALE = [.80, .94, .88], [1, .76, .48], [.72, .86, .90]


def finish(name, lo, hi):
    """Everything made since the last room becomes that room."""
    o = [join(H.parts[:], 'Room_' + name)]; H.parts.clear(); rooms.extend(o)
    for lst, n in ((H.decals, 'Decals_'), (H.growing, 'Growth_')):
        if lst: join(lst[:], n + name); lst.clear()
    info['rooms'].append(dict(name=name, lo=list(map(float, lo)), hi=list(map(float, hi))))


def loose(name, before):
    """Keeps the parts made since `before` as an object of their own, so the game can move or hide it."""
    g = H.parts[before:]; del H.parts[before:]; o = join(g, name); H.pieces.append(o); return o


def col(size, at, yaw=0, pitch=0, name='COL_box'): o = box(name, size, (0, 0, 0), 'col', bev=0, density=32); place(o, at, yaw, pitch); cols.append(o); return o


# ------------------------------------------------------------------ building parts
def wall(p, q, z0, z1, inside, opens=(), mat='limestone_wall', plinth=True, course=None, thick=.5, reveal=True):
    """Wall from p to q. opens: (from, to, height) in metres along it."""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); t = (q - p) / L; n = np.array([-t[1], t[0]]); n = n if (np.array(inside) - p) @ n > 0 else -n
    T, N = np.array([*t, 0]), np.array([*n, 0]); O = np.array([*p, 0]); yaw = math.degrees(math.atan2(-n[0], -n[1])); k = rng.uniform(0, 4)
    def panel(s0, s1, a, b):
        if s1 - s0 < .02 or b - a < .02: return
        nu, nv = max(1, round((s1 - s0) / .7)), max(1, round((b - a) / .7)); fn = lambda u, v: (O + T * (s0 + (s1 - s0) * u) + Ua * (a + (b - a) * v), (s0 + (s1 - s0) * u + k, a + (b - a) * v)); keep(face_to(grid('w', fn, nu, nv, mat), (O + T * (s0 + s1) / 2 + N * 3 + Ua * (a + b) / 2)))
        col((s1 - s0, thick, b - a), O + T * (s0 + s1) / 2 - N * thick / 2 + Ua * (a + b) / 2, yaw)
    def strip(d, h, z, m='limestone_trim'):
        s = 0.0
        for a, b, top in [*sorted(opens), (L, L, 0)]:
            if z < z0 + top + .15 or b == L == a:
                if a - s > .1: stone((a - s, d, h), O + T * (s + a) / 2 + N * (d / 2 - .03) + Ua * z, m, yaw, cut=max(1, int((a - s) / 1.2)))
                s = b
    s = 0.0
    for a, b, top in sorted(opens):
        panel(s, a, z0, z1); panel(a, b, z0 + top, z1); s = b
        c = O + T * (a + b) / 2
        # the reveal: the wall has thickness in every doorway
        for e, w in ((a, 1), (b, -1)):
            if not reveal: break
            f = lambda u, v, e=e: (O + T * e - N * thick * 2 * u + Ua * (z0 + top * v), (thick * 2 * u, top * v)); keep(face_to(grid('r', f, 1, 3, 'limestone_plain'), c + Ua * (z0 + top / 2)))
        for e, w in ((a, 1), (b, -1)): stone((.26, .24, top + .1), O + T * (e - w * .10) + N * .05 + Ua * (z0 + top / 2 + .05), yaw=yaw, bev=.04, cut=1)
        if reveal: keep(face_to(grid('r', lambda u, v: (O + T * (a + (b - a) * u) - N * thick * 2 * v + Ua * (z0 + top), ((b - a) * u, thick * 2 * v)), 2, 1, 'limestone_plain'), c + Ua * (z0 + .5)))
        stone((b - a + .62, .30, .32), c + N * .06 + Ua * (z0 + top + .15), yaw=yaw, bev=.05, cut=1)
    panel(s, L, z0, z1)
    if plinth: strip(.16, .34, z0 + .17); strip(.10, .10, z0 + 1.35, 'patina') if plinth == 'rail' else None
    if course: strip(.24, .20, course)


def arc(w, r):
    """Pointed arch over a width of 2w that rises r: returns fn(u in -1..1) -> (sideways, height, inward normal)."""
    h = 1.12 * w; R = (w * w + h * h) / (2 * w); th = math.asin(h / R); k = r / h
    def f(u):
        s = -1 if u < 0 else 1; a = th * (1 - abs(u)); n = np.array([-s * cos(a), -sin(a) / k]); n /= np.linalg.norm(n); return s * (w - R + R * cos(a)), R * sin(a) * k, (n[0], n[1])
    return f


def vault(p, q, w, zs, r, ribs=(), mat='limestone_wall', gone=None, slope=None, rib=.30):
    """Pointed barrel vault from p to q. slope(s) lifts it along the way."""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); t = (q - p) / L; T, S = np.array([*t, 0]), np.array([t[1], -t[0], 0]); O = np.array([*p, zs]); f = arc(w, r); lift = slope or (lambda s: 0.0); girth = 2 * math.hypot(w, r) * 1.06
    def fn(u, v, off=0.0): x, h, n = f(u * 2 - 1); s = v * L; return O + T * s + S * (x - n[0] * off) + Ua * (h - n[1] * off + lift(s)), (u * girth, s)
    o = grid('v', fn, 18, max(2, round(L / .8)), mat, gone); keep(face_in(o, O + T * L / 2 + Ua * (.2 + lift(L / 2)), T, S, O, lift))
    c = grid('COL_vault', lambda u, v: fn(u, v), 10, max(1, round(L / 2)) if slope else 1, 'col'); cols.append(face_in(c, None, T, S, O, lift))
    for s in ribs:
        N = 9
        for side_ in (-1, 1):
            for i in range(N):
                u0, u1 = side_ * (1 - i / N), side_ * (1 - (i + 1) / N); a, b = np.array(f(u0 if u0 else 1e-9 * side_)[:2]), np.array(f(u1 if u1 else 1e-9 * side_)[:2]); m = (a + b) / 2; d = b - a; l = np.linalg.norm(d); M = box('rib', (rib, .34, l + .04), (0, 0, 0), 'limestone_trim', bev=.045, density=32, seg=2)
                B = np.column_stack([np.cross(S * d[0] + Ua * d[1], T) / l, T, (S * d[0] + Ua * d[1]) / l]); W = np.eye(4); W[:3, :3] = ROT @ B @ ROT.T; W[:3, 3] = ROT @ (O + T * s + S * m[0] + Ua * (m[1] + lift(s))); M.data.transform(Matrix(W.tolist())); M.data.update(); keep(M)
        stone((.34, .46, .40), O + T * s + Ua * (r - .10 + lift(s)), yaw=math.degrees(math.atan2(t[0], t[1])), bev=.07)
    return fn


def face_in(o, _, T, S, O, lift):
    """Turns a vault's faces to its own middle line."""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); flip = []
    for f in bm.faces:
        c = ROT.T @ np.array(f.calc_center_median()); s = (c - O) @ T; m = O + T * s + Ua * (.1 + lift(s)); flip += [f] if (ROT.T @ np.array(f.normal)) @ (m - c) < 0 else []
    bmesh.ops.reverse_faces(bm, faces=flip); bm.to_mesh(me); bm.free(); return o


def floor(x0, x1, y0, y1, z=0.0, mat='flagstone', k=(0, 0)):
    keep(face_to(grid('f', lambda u, v: (P3(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z), (x0 + (x1 - x0) * u + k[0], y0 + (y1 - y0) * v + k[1])), max(1, round((x1 - x0) / .8)), max(1, round((y1 - y0) / .8)), mat), P3((x0 + x1) / 2, (y0 + y1) / 2, 50))); col((x1 - x0, y1 - y0, .6), P3((x0 + x1) / 2, (y0 + y1) / 2, z - .3))


def pilaster(at, yaw, h, w=.52, d=.34):
    """Half column on a wall, under each rib."""
    at = np.array(at, float); o = aim(yaw, 0); stone((w + .16, d + .12, .5), at - o * d / 2 + Ua * .25, yaw=yaw, bev=.05); stone((w, d, h - .7), at - o * d / 2 + Ua * (.5 + (h - .7) / 2), 'limestone_plain', yaw, bev=.10, cut=1); stone((w + .14, d + .14, .24), at - o * d / 2 + Ua * (h - .12), yaw=yaw, bev=.06); col((w, d, h), at - o * d / 2 + Ua * h / 2, yaw)


def part(size, at, mat, yaw=0, pitch=0, roll=0, bev=.03, taper=1.0, density=64):
    """Like stone, for furniture: finer paint and rounder edges."""
    o = box('p', size, (0, 0, 0), mat, bev=bev, density=density, taper=taper, seg=3); return keep(place(o, at, yaw, pitch, roll))


def turn(at, yaw): R = body(yaw, 0, 0); at = np.array(at, float); return lambda x, y, z: at + R @ np.array([x, y, z], float)


# ------------------------------------------------------------------ furniture of 1951
def dial(c, n, r, face='eyewhite'):
    keep(lathe('d', [(r * .8, 0), (r * 1.14, 0), (r * 1.14, .022), (r * .98, .034)], c, n, 'patina', 20)); keep(lathe('d', [(r * .2, 0), (r * .96, .0), (r * .96, .037), (r * .3, .039)], c, n, face, 20)); n = unit(np.array(n, float)); a = unit(np.cross(n, Ua)); b = np.cross(a, n); w = rng.uniform(-1.2, 1.2); d = a * sin(w) + b * cos(w); q = np.array(c) + n * .044; keep(rod('n', q - d * r * .15, q + d * r * .78, .006, 'pupil', seg=6))


def console(at, yaw, lit=True):
    """Instrument desk: an enamel body with a leaning panel of dials."""
    G = turn(at, yaw); part((1.7, .72, .84), G(0, 0, .44), 'enamel_small', yaw, bev=.08, taper=.94); part((1.78, .80, .07), G(0, 0, .88), 'patina', yaw, bev=.03); part((1.6, .18, .62), G(0, .22, 1.20), 'enamel_small', yaw, pitch=14, bev=.06); part((1.66, .10, .06), G(0, .27, 1.52), 'patina', yaw, bev=.025); f = aim(yaw + 180, 14)
    for i, (x, z, r) in enumerate(((-.55, 1.27, .12), (-.22, 1.27, .12), (.14, 1.31, .075), (.36, 1.31, .075), (.14, 1.12, .075), (.36, 1.12, .075))): dial(G(x, .125 + (z - 1.2) * .25, z), f, r)
    for i in range(7): c = G(-.62 + .2 * i, -.12, .915); keep(lathe('k', [(.030, 0), (.030, .02), (.022, .045)], c, Ua, 'rust' if i % 3 else 'leather', 12))
    if lit: keep(ball('l', G(.62, .125, 1.24), .045, 'lamp', seg=14))
    col((1.7, .8, 1.5), G(0, .05, .75), yaw)


_shell = {}
def copy(o, at, yaw=0, pitch=0, roll=0): n = bpy.data.objects.new('c', o.data.copy()); bpy.context.collection.objects.link(n); return keep(place(n, at, yaw, pitch, roll))


def cradle(at, yaw, tilt=18, lid=None, plate=True):
    """Where people slept: a smooth enamel bed, long axis along yaw, with a hinged lid. lid: angle it stands open, None when closed."""
    if not _shell:
        out, inn = (.50, 1.08, .42), (.42, .97, .36); tub = lambda p: np.maximum(np.maximum(ellipsoid(p, (0, 0, 0), out), -ellipsoid(p, (0, 0, .02), inn)), p[:, 2] - .0)
        _shell['tub'] = sdf_mesh('tub', tub, (-.62, -1.28, -.52), (.62, 1.28, .06), 'enamel_small', .05); pad = lambda p: np.maximum(np.maximum(ellipsoid(p, (0, 0, 0), (.43, .98, .37)), -ellipsoid(p, (0, 0, .06), (.36, .88, .30))), p[:, 2] + .05); _shell['pad'] = sdf_mesh('pad', pad, (-.55, -1.15, -.47), (.55, 1.15, .02), 'rag', .05)
        cover = lambda p: np.maximum(np.maximum(ellipsoid(p, (0, 0, 0), (.51, 1.09, .40)), -ellipsoid(p, (0, 0, 0), (.45, 1.02, .345))), -p[:, 2] + .01); _shell['lid'] = sdf_mesh('lid', cover, (-.62, -1.28, -.05), (.62, 1.28, .56), 'enamel_small', .05)
        ring = []
        for i in range(36):
            a, b = 2 * math.pi * i / 36, 2 * math.pi * (i + 1) / 36; ring.append(rod('r', (.495 * sin(a), 1.075 * cos(a), 0), (.495 * sin(b), 1.075 * cos(b), 0), .034, 'patina', seg=8, cap=.1))
        _shell['ring'] = join(ring, 'ring'); wa, wn = np.array([0, .42, .372]), unit(np.array([0, .153, 1.0])); win = lathe('win', [(.20, -.02), (.20, .010), (.10, .020), (.02, .022)], wa, wn, 'pupil', 24, squash=(1, 1.15)); frm = lathe('frm', [(.195, -.03), (.195, .012), (.215, .026), (.245, .018), (.25, -.045)], wa, wn, 'patina', 24, squash=(1, 1.15)); _shell['win'] = join([win, frm], 'win')
    c = np.array(at, float) + Ua * .88
    for k in ('tub', 'pad', 'ring'): copy(_shell[k], c, yaw, -tilt)
    if lid is None: [copy(_shell[k], c, yaw, -tilt) for k in ('lid', 'win')]
    else:
        R = body(yaw, -tilt, 0); hinge = c + R @ np.array([.50, 0, .02]); Rl = R @ ry(rad(lid))
        for k in ('lid', 'win'):
            n = bpy.data.objects.new('c', _shell[k].data.copy()); bpy.context.collection.objects.link(n); M = np.eye(4); M[:3, :3] = ROT @ Rl @ ROT.T; M[:3, 3] = ROT @ (hinge - Rl @ np.array([.50, 0, 0])); n.data.transform(Matrix(M.tolist())); keep(n)
    G = turn(at, yaw); keep(lathe('foot', [(.44, 0), (.42, .06), (.25, .16), (.19, .32), (.22, .46), (.34, .55), (.26, .62)], G(0, 0, 0), Ua, 'steel', 24, squash=(1, 1.35)))
    for s in (-1, 1): keep(rod('hose', G(s * .30, -.55, .10), G(s * .40, -.50, .78), .045, 'leather', seg=10)); keep(rod('hose', G(s * .30, -.55, .06), G(s * .55, -1.7, .05), .045, 'leather', seg=10))
    if plate: part((.34, .05, .20), G(0, .78, .42), 'patina', yaw, bev=.02)
    col((1.0, 1.9, 1.3), G(0, 0, .65), yaw)


def standing(at, yaw, state=0):
    """Upright sleeping tank in the gallery: whole, dark, or broken open."""
    G = turn(at, yaw); a = G(0, 0, 0)
    keep(lathe('b', [(.60, 0), (.74, .02), (.74, .20), (.66, .30), (.62, .46), (.50, .50)], a, Ua, 'enamel_small', 28)); keep(lathe('b', [(.60, .44), (.665, .46), (.665, .54), (.60, .56)], a, Ua, 'patina', 28)); keep(lathe('b', [(.45, .5), (.50, .5), (.50, 2.34), (.45, 2.34)], a, Ua, 'pupil' if state else 'lamp_dead', 24))
    if state != 2: keep(lathe('b', [(.60, 2.26), (.665, 2.28), (.665, 2.36), (.60, 2.38)], a, Ua, 'patina', 28)); keep(lathe('b', [(.50, 2.34), (.62, 2.38), (.66, 2.50), (.58, 2.72), (.38, 2.90), (.12, 2.97)], a, Ua, 'enamel_small', 28)); keep(rod('p', a + Ua * 2.9, a + Ua * 3.5, .07, 'patina', seg=12))
    for i in range(8):
        d = aim(yaw + 22.5 + 45 * i, 0); top = 2.34 if state != 2 else rng.uniform(.9, 2.1); keep(rod('bar', a + d * .56 + Ua * .5, a + d * .56 + Ua * top, .032, 'steel' if state != 2 else 'rust', seg=8))
    dial(G(0, -.70, .22), -aim(yaw, 0) + Ua * .2, .085); col((1.35, 1.35, 3), a + Ua * 1.5, yaw)


def lockers(at, yaw, n=3, open_=()):
    G = turn(at, yaw)
    for i in range(n):
        x = (i - (n - 1) / 2) * .52; part((.50, .50, 1.86), G(x, 0, 1.0), 'enamel_small', yaw, bev=.05); part((.50, .48, .08), G(x, 0, .05), 'steel', yaw, bev=.01)
        for z in (1.55, 1.62, 1.69): part((.26, .02, .025), G(x, -.255, z), 'steel', yaw, bev=.006)
        if i in open_: part((.46, .03, 1.66), G(x - .22, -.46, 1.0), 'enamel_small', yaw + 78, bev=.012); part((.42, .03, 1.62), G(x, -.25, 1.0), 'pupil', yaw, bev=0)
        keep(rod('h', G(x + .17, -.285, .98), G(x + .17, -.285, 1.12), .016, 'patina', seg=8))
    col((n * .52, .52, 1.95), G(0, 0, .97), yaw)


def crate(at, yaw, s=.7, h=.55): part((s, s * .8, h), np.array(at) + Ua * h / 2, 'rust', yaw, bev=.03, density=32); [part((s + .03, s * .8 + .03, .07), np.array(at) + Ua * z, 'steel_rust', yaw, bev=.015) for z in (.08, h - .07)]; col((s, s * .8, h), np.array(at) + Ua * h / 2, yaw)


def shelf(at, yaw, full=.8):
    G = turn(at, yaw)
    for x in (-.85, .85):
        for y in (-.2, .2): part((.05, .05, 2.0), G(x, y, 1.0), 'steel', yaw, bev=.01)
    for z in (.25, .85, 1.45, 1.98):
        part((1.8, .48, .04), G(0, 0, z), 'steel_rust', yaw, bev=.01)
        for i in range(6):
            if z < 1.9 and rng.random() < full:
                c = G(-.72 + .29 * i + rng.uniform(-.03, .03), rng.uniform(-.08, .08), z + .02); k = rng.integers(3)
                if k == 0: keep(lathe('jar', [(.07, 0), (.095, .02), (.095, .24), (.05, .29), (.05, .34)], c, Ua, 'patina', 14))
                elif k == 1: part((.22, .30, .22), c + Ua * .11, 'enamel_small', yaw + rng.uniform(-9, 9), bev=.02)
                else: keep(lathe('can', [(.08, 0), (.08, .20), (.07, .21)], c, Ua, 'rust', 14))
    col((1.8, .5, 2.0), G(0, 0, 1.0), yaw)


def wall_lamp(at, yaw, lit='lamp', light=True, power=1.5, reach=6.5, kind='', tube='', colour=COOL):
    """Frosted tube in a patina cage. yaw points into the wall."""
    p = np.array(at, float); o = aim(yaw, 0); t = aim(yaw + 90, 0); part((.20, .24, .09), p - Ua * .38 - o * .12, 'patina', yaw, bev=.02); part((.24, .28, .09), p + Ua * .40 - o * .12, 'patina', yaw, bev=.03); c = p - o * .15
    k = rod('tube', c - Ua * .33, c + Ua * .35, .07, lit, seg=12)
    if tube: k.name = tube; H.pieces.append(k)
    else: keep(k)
    for s in (-1, 1): keep(rod('bar', c - o * .09 + t * s * .085 - Ua * .35, c - o * .09 + t * s * .085 + Ua * .37, .012, 'steel', seg=6))
    if light: lamp(c - o * .75, colour, power, reach, kind, tube)


def pendant(at, drop, power=1.6, reach=6, lit=True):
    """Hanging enamel shade over a warm bulb."""
    a = np.array(at, float); keep(rod('w', a, a - Ua * drop, .015, 'pupil', seg=6)); b = a - Ua * drop; keep(lathe('shade', [(.03, .05), (.08, .02), (.13, -.06), (.30, -.20), (.34, -.24), (.32, -.245), (.12, -.10), (.04, -.04)], b, Ua, 'enamel_small', 24)); keep(ball('bulb', b - Ua * .17, .075, 'lamp_warm' if lit else 'lamp_dead', seg=14))
    if lit: lamp(b - Ua * .45, WARM, power, reach)


def run_pipe(p, q, r, mat, joints=2):
    p, q = np.array(p, float), np.array(q, float); keep(rod('pipe', p, q, r, mat, seg=12, density=32)); d = unit(q - p); L = np.linalg.norm(q - p)
    for i in range(joints): keep(lathe('j', [(r, 0), (r + .04, .01), (r + .04, .08), (r, .09)], p + d * L * (i + .5) / joints, d, 'steel', 12, 32))


def roots(at, L, n=5, spread=.35):
    for _ in range(n):
        q = np.array(at, float) + [rng.normal(0, spread), rng.normal(0, spread), 0]; d = np.array([rng.normal(0, .10), rng.normal(0, .10), -1]); l = L * rng.uniform(.45, 1); m = q + unit(d) * l * .55; keep(rod('root', q + Ua * .5, m, .05, 'moss', .032, 7, density=32)); keep(rod('root', m, m + unit(d + [rng.normal(0, .25), rng.normal(0, .25), 0]) * l * .5, .032, 'moss', .010, 7, density=32))


def patch(x0, x1, y0, y1, n, crack=.4, size=(1.0, 2.0)):
    """Moss and cracks on a floor."""
    for _ in range(n): decal(P3(rng.uniform(x0, x1), rng.uniform(y0, y1)), (0, 0, 1), rng.uniform(*size), f'crack_decal{rng.integers(2)}' if rng.random() < crack else int(rng.integers(3)), rng.integers(4) * 90)


def wall_marks(p, q, normal, z0, z1, n, rust=.35):
    p, q = np.array([*p, 0], float), np.array([*q, 0], float)
    for _ in range(n): s = rng.uniform(.9, 1.7); k = rng.random(); decal(p + (q - p) * rng.uniform(.12, .88) + Ua * rng.uniform(z0 + s / 2, max(z0 + s / 2 + .01, z1 - s / 2)), normal, s, 'rust_decal' if k < rust else f'crack_decal{rng.integers(2)}' if k < .65 else int(rng.integers(3)), 180 if k < rust else rng.integers(4) * 90)


def city_bolt(name, at, yaw=0, lying=False):
    """One of the city's own bolts, with its patina head. Fitted at a punch clock it makes you stronger."""
    before = len(H.parts); b = np.array(at, float); d = unit(aim(yaw, 12)) if lying else Ua
    keep(lathe('cb', [(.095, 0), (.095, .06), (.075, .078)], b, d, 'patina', 6)); keep(lathe('cb', [(.046, .07), (.046, .29), (.032, .305)], b, d, 'steel', 14)); [keep(lathe('th', [(.046, 0), (.056, .008), (.046, .016)], b + d * (.17 + .026 * i), d, 'steel', 14)) for i in range(4)]; loose(name, before)


# ------------------------------------------------------------------ the rooms
CR, CC = 4.9, (-14.7, -53.95)                # cradle room: apothem and centre
def cradle_room():
    cx, cy = CC; c = np.array([cx, cy]); R0 = CR / cos(math.pi / 8); corner = [c + R0 * np.array([sin(rad(22.5 + 45 * i)), cos(rad(22.5 + 45 * i))]) for i in range(8)]; hs = 3.0
    for i in range(8):
        p, q = corner[i - 1], corner[i]; L = np.linalg.norm(q - p); wall(p, q, Z, Z + hs, c, [(L / 2 - .8, L / 2 + .8, 2.5)] if i == 2 else (), course=Z + hs - .05, plinth='rail')
        pilaster([*corner[i], Z] - aim(22.5 + 45 * i, 0) * .22, 22.5 + 45 * i, hs, .6, .5)
    def ceiling(u, v, name='d'): a = 22.5 + 360 * u; k = (a - 22.5) % 45 - 22.5; r = CR / cos(rad(k)) * (1 - v) + .75 * v; return np.array([cx, cy, Z + hs]) + aim(a, 0) * r + Ua * 2.0 * math.sin(v * math.pi / 2) ** .9, (u * 26 * (1 - .5 * v), v * 5)
    keep(face_to(grid('dome', ceiling, 64, 8, 'limestone_wall'), (cx, cy, Z))); o = grid('COL_dome', ceiling, 16, 2, 'col'); cols.append(face_to(o, (cx, cy, Z)))
    for i in range(8):                      # ribs meet in an iron ring under a drain that still lets a little day through
        pts = [ceiling((i * 45) / 360, v / 8)[0] - Ua * .08 for v in range(9)]
        for a, b in zip(pts, pts[1:]): d = b - a; L = np.linalg.norm(d); yaw = math.degrees(math.atan2(d[0], d[1])); keep(place(box('rib', (.24, .28, L + .05), (0, 0, 0), 'limestone_trim', bev=.04, density=32, seg=2), (a + b) / 2, yaw, 90 - math.degrees(math.asin(d[2] / L))))
    top = np.array([cx, cy, Z + hs + 2.0]); keep(lathe('ring', [(.66, -.10), (.86, -.12), (.86, .06), (.66, .08)], top, Ua, 'rust', 28, 32)); keep(lathe('shaft', [(.70, 0), (.70, 1.2)], top, Ua, 'wall_core', 20, 32)); flip(H.parts[-1])
    for x in (-.4, -.13, .13, .4): keep(rod('grate', top + np.array([x, -.62, .02]), top + np.array([x, .62, .02]), .03, 'rust', seg=8))
    keep(rod('sky', top + Ua * 1.15, top + Ua * 1.19, .68, 'lamp', seg=20)); lamp(top - Ua * .5, PALE, 2.2, 7.5, 'shaft')
    # eight walls: the sleeper's own cradle in the middle, five more around it, one wall of instruments
    disc = lambda u, v: (P3(cx, cy) + aim(u * 360, 0) * (R0 * v + .001), (sin(u * 2 * math.pi) * R0 * v, cos(u * 2 * math.pi) * R0 * v)); keep(face_to(grid('f', disc, 32, 6, 'flagstone'), P3(cx, cy, 50))); col((10, 10, .6), P3(cx, cy, -.3)); keep(lathe('step', [(1.9, 0), (1.9, .05), (1.84, .07), (.1, .07)], P3(cx - .6, cy), Ua, 'limestone_plain', 40, 32))
    cradle(P3(cx - .9, cy, .05), 90, 20, lid=100)
    for i, (k, lid) in enumerate(((0, None), (45, None), (180, 70), (225, None), (315, None))): cradle(P3(cx, cy) + aim(k, 0) * (CR - 1.05), k + 270, 0, lid)
    e = P3(cx, cy) + aim(180, 0) * (CR - 1.05); city_bolt('CityBolt_cradle', e + [.10, .04, .655]); spot('bolt', e, 180, name='CityBolt_cradle'); lamp(e + Ua * 1.5 + [.0, .5, 0], PALE, .7, 2.6)
    console(P3(cx, cy) + aim(270, 0) * (CR - .55), 270); console(P3(cx, cy) + aim(135, 0) * (CR - .55), 135, False)
    wall_lamp(P3(cx, cy, 2.05) + aim(67, 0) * (CR - .05) + aim(157, 0) * .0, 90 - 23, 'lamp_dead', False); wall_lamp(P3(cx + CR, cy + 1.25, 2.1), 90, 'lamp', power=1.4); wall_lamp(P3(cx + CR, cy - 1.25, 2.1), 90, 'lamp_dead', False)
    lamp(P3(cx - 3.6, cy, 1.9), COOL, .9, 4); patch(cx - 3.4, cx + 3.4, cy - 3.4, cy + 3.4, 9); roots(top + [.3, .2, -.1], 2.0, 6, .22)
    for a, r in ((22, 4.3), (157, 4.4), (202, 4.4), (248, 4.3), (338, 4.3)): fern_at(P3(cx, cy, .0) + aim(a, 0) * r, rng.uniform(.5, .85), rng)
    for a in (24, 115, 205, 290): moss_pad(P3(cx, cy) + aim(a, 0) * 4.0, .35, 4)
    for i in (0, 1, 3, 4, 5, 6, 7): n = -aim(45 * i - 0, 0); t = aim(45 * i + 90, 0); m = P3(cx, cy) - n * CR; wall_marks((m - t * 1.5)[:2], (m + t * 1.5)[:2], n, Z + .4, Z + 2.8, 2)
    spot('wake', P3(cx + .9, cy), 90); spot('note', P3(cx - 2.7, cy, 1.0), 270, 'CRADLE 1. Still asleep, still stable. If you are reading this and nobody woke you, take the wrench and use the stairs. We kept the lights on as long as we could.', 'Night shift')
    finish('Cradle', (cx - 5, cy - 5, Z - 1), (cx + 4.9, cy + 5, Z + 7))


def flip(o): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o


def hatch(at, yaw, name='Hatch'):
    """Steel bulkhead with one big bolt in its middle. Pull the bolt and the plate comes away."""
    before = len(H.parts); G = turn(at, yaw); part((1.72, .14, 2.56), G(0, 0, 1.28), 'steel_rust', yaw, bev=.05, density=32)
    for z in (.30, 2.24): part((1.66, .20, .16), G(0, 0, z), 'steel', yaw, bev=.03)
    for s in (-1, 1): part((.16, .20, 2.44), G(s * .76, 0, 1.28), 'steel', yaw, bev=.03)
    for s in (-1, 1):
        for z in (.30, .95, 1.6, 2.24): keep(lathe('rv', [(.045, 0), (.045, .03), (.03, .045)], G(s * .76, -.10, z), -aim(yaw, 0), 'patina', 8))
    keep(lathe('boss', [(.34, 0), (.34, .05), (.28, .09), (.20, .10)], G(0, -.06, 1.52), -aim(yaw, 0), 'patina', 28)); keep(lathe('nut', [(.125, 0), (.125, .09), (.10, .11)], G(0, -.14, 1.52), -aim(yaw, 0), 'steel', 6)); return loose(name, before)


def corridor():
    x0, x1, y = CC[0] + CR + 1.0, -6.0, CC[1]; hs = 2.5
    for s in (-1, 1): wall((x0, y + s * 1.5), (x1, y + s * 1.5), Z, Z + hs, (0, y), course=Z + hs - .05, plinth='rail')
    vault((x0, y), (x1, y), 1.5, Z + hs, .95, (.05, 1.9), rib=.22); floor(x0 - 1.0, x1 + 1.0, y - 1.5, y + 1.5)
    wall((x0, y - 1.5), (x0, y + 1.5), Z, Z + 3.6, (0, y), [(.7, 2.3, 2.5)], plinth=False, reveal=False); hatch(P3(x0 - .55, y), 90)
    wall((x1, y - 1.5), (x1, y + 1.5), Z, Z + 3.6, (-20, y), [(.5, 2.5, 2.55)], plinth=False, reveal=False)
    for h, r, m in ((2.28, .09, 'patina'), (2.05, .05, 'steel_rust')): run_pipe(P3(x0, y + 1.36, h), P3(x1, y + 1.36, h), r, m)
    run_pipe(P3(x0, y - 1.38, 2.2), P3(x1, y - 1.38, 2.2), .05, 'rust'); wall_lamp(P3((x0 + x1) / 2, y - 1.47, 1.75), 180, 'lamp', power=1.2, reach=5, kind='flicker', tube='Tube_corridor')
    wall_marks((x0, y + 1.5), (x1, y + 1.5), (0, -1, 0), Z + .3, Z + 2.2, 3); wall_marks((x0, y - 1.5), (x1, y - 1.5), (0, 1, 0), Z + .3, Z + 2.2, 2); patch(x0, x1, y - 1.1, y + 1.1, 3); fern_at(P3(x0 + .4, y + 1.2), .5, rng); moss_pad(P3(x1 - .5, y - 1.3), .28, 4)
    finish('Corridor', (x0 - 1.1, y - 2, Z - 1), (x1 + 1.1, y + 2, Z + 4))
    spot('hatch', P3(x0 - .55 - 1.47, y), 90, name='Hatch')


GX, GY0, GY1, GH = 5.0, -58.0, -37.0, 3.3
def gallery():
    L = GY1 - GY0; y = CC[1]; c = (0, (GY0 + GY1) / 2); sy = -49.65
    wall((-GX, GY0), (-GX, GY1), Z, Z + GH, c, [(y - 1.0 - GY0, y + 1.0 - GY0, 2.55)], course=Z + GH - .05, plinth='rail'); wall((GX, GY0), (GX, GY1), Z, Z + GH, c, [(sy - .9 - GY0, sy + .9 - GY0, 2.45)], course=Z + GH - .05, plinth='rail')
    wall((-GX, GY0), (GX, GY0), Z, Z + 6.6, c, course=Z + GH - .05, plinth='rail'); wall((-GX, GY1), (GX, GY1), Z, Z + 6.6, c, [(GX - 1.1, GX + 1.1, 2.8)], course=Z + GH - .05, plinth='rail')
    n1 = H._fb(8); hole = lambda u, v: math.hypot((u - .62) * 7.5, (v - .66) * 15) > 1.75 + .9 * (n1(u * 18, v * 26) - .5)
    ribs = [1.9 + i * 4.3 for i in range(5)]; shape = vault((0, GY0), (0, GY1), GX, Z + GH, 2.9, [r for i, r in enumerate(ribs) if i != 3], gone=hole); floor(-GX, GX, GY0, GY1)
    core = lambda u, v: shape(.25 + .72 * u, .42 + .48 * v, -.02 - .53 * min(1, 7 * min(u, 1 - u), 7 * min(v, 1 - v))); keep(face_in(grid('core', core, 14, 14, 'wall_core'), None, Fa, Xa, np.array([0, GY0, Z + GH]), lambda s: 0))
    for i, r in enumerate(ribs):
        for s in (-1, 1): pilaster([s * GX, GY0 + r, Z], 90 * s, GH)
    # tanks between the pilasters
    for s, slots in ((-1, ((1, 1), (2, 0))), (1, ((0, 0), (3, 1)))):
        for i, st in slots: standing(P3(s * (GX - .78), GY0 + ribs[i] + 2.15), 90 * s, st)
    b0 = len(H.parts); standing((0, 0, 0), 0, 2); o = join(H.parts[b0:], 'fallen'); del H.parts[b0:]; keep(place(o, P3(-3.5, GY0 + ribs[3] + .6, .64), 20, 90)); c0 = cols.pop(); bpy.data.objects.remove(c0); col((1.3, 2.5, 1.2), P3(-3.2, GY0 + ribs[3] + 1.5, .6), 20)
    for x, y_, w_ in ((3.95, GY0 + 6.25, 90), (-3.95, GY1 - 2.2, -92)):
        G = turn(P3(x, y_), w_); part((1.9, .8, .06), G(0, 0, .86), 'steel_rust', w_, bev=.02); [part((.06, .06, .84), G(a, b, .42), 'steel', w_, bev=.01) for a in (-.85, .85) for b in (-.32, .32)]; part((1.8, .7, .04), G(0, 0, .25), 'steel_rust', w_, bev=.01); part((.44, .36, .30), G(-.55, .08, 1.04), 'enamel_small', w_ + 7, bev=.05); dial(G(-.55, -.11, 1.06), -aim(w_ + 7, 0), .08); col((1.9, .8, 1), G(0, 0, .5), w_)
        for i in range(5): keep(lathe('jar', [(.05, 0), (.07, .02), (.07, .16), (.035, .20), (.035, .24)], G(-.1 + .2 * i, rng.uniform(-.2, .2), .89), Ua, ('patina', 'eyewhite', 'rust')[i % 3], 14))
        part((.30, .22, .012), G(.1, -.22, .897), 'rag', w_ + 20, bev=0)
    crate(P3(4.2, GY1 - 3.4), 12, .8, .6); crate(P3(4.25, GY1 - 4.3), -9, .65, .5)
    for n_, (x, y_) in enumerate(((-2.2, GY0 + 7.6), (-1.7, GY0 + 7.9))):
        last = P3(x, y_, GH + 2.3); [(keep(rod('cable', last, q, .028, 'pupil', seg=7, cap=.2)), last := q) for q in [P3(x + .5 * sin(j * .5) * (1 - n_ * 1.6), y_ + .1 * j * (-1) ** n_, GH + 2.3 - j * (.32 - .09 * n_)) for j in range(1, 10)]]
        if not n_: info['lamps'].append(dict(at=[float(v) for v in last], colour=[1, .74, .42], power=0, reach=5, kind='spark', tube=''))
    # the end wall: a bench of instruments under a big dead clock face
    console(P3(-1.35, GY0 + .55), 180); console(P3(1.0, GY0 + .55), 180, False); keep(lathe('clock', [(.60, 0), (.86, .0), (.86, .10), (.74, .15)], P3(0, GY0 + .02, 3.9), Fa, 'patina', 36)); keep(lathe('face', [(.1, .0), (.72, .0), (.72, .16), (.1, .165)], P3(0, GY0 + .02, 3.9), Fa, 'eyewhite', 36))
    for a, l in ((150, .58), (38, .40)): keep(rod('hand', P3(0, GY0 + .20, 3.9), P3(l * sin(rad(a)), GY0 + .20, 3.9 + l * cos(rad(a))), .018, 'pupil', seg=6))
    # fallen stones and roots under the break in the vault, out of the walking line
    bx, by = 1.9, GY0 + L * .66
    for dx, dy, s, z in ((1.5, .5, .8, 0), (2.0, -.5, .65, 0), (1.35, 1.3, .5, 0), (1.9, .25, .5, .42)): sz = np.array([s, s * .72, s * .62]); stone(sz, P3(bx + dx, by + dy, z + sz[2] / 2 - .04), 'limestone_plain', rng.uniform(0, 180), rng.normal(0, 6), rng.normal(0, 6), .07); col(sz, P3(bx + dx, by + dy, z + sz[2] / 2))
    roots(P3(bx + .2, by, GH + 2.55), 2.2, 9, .6); [card(f'ivy{j % 2}', P3(bx + rng.normal(0, .6), by + rng.normal(0, .7), GH + 2.3), aim(rng.uniform(0, 180), 0), -Ua, 1.5, rng.uniform(1.4, 2.6)) for j in range(6)]; lamp(P3(bx, by, 5.0), PALE, 3.0, 9, 'shaft')
    for dx, dy in ((1.0, .9), (2.4, 1.1), (.9, -1.0), (2.5, -1.3)): fern_at(P3(bx + dx, by + dy), rng.uniform(.7, 1.1), rng)
    moss_pad(P3(bx + 1.6, by - .9), .6, 6); moss_pad(P3(bx + .9, by + .4), .4, 5)
    for s in (-1, 1):
        for h, r, m in ((2.95, .11, 'patina'), (2.68, .06, 'steel_rust')): run_pipe(P3(s * (GX - .16), GY0, h), P3(s * (GX - .16), GY1, h), r, m, 6)
    for s, r, lit in ((-1, 0, 1), (1, 2, 1), (-1, 3, 0), (1, 4, 1), (-1, 4, 1), (1, 0, 0)): wall_lamp(P3(s * (GX - .33), GY0 + ribs[r], 2.15), 90 * s, 'lamp' if lit else 'lamp_dead', bool(lit), 1.7, 7.5)
    wall_marks((-GX, GY0), (-GX, GY1), (1, 0, 0), Z + .4, Z + 3, 7); wall_marks((GX, GY0), (GX, GY1), (-1, 0, 0), Z + .4, Z + 3, 7); wall_marks((-GX, GY0), (GX, GY0), (0, 1, 0), Z + .5, Z + 3, 3); wall_marks((-GX, GY1), (-1.6, GY1), (0, -1, 0), Z + .5, Z + 3, 2)
    for _ in range(7): s = rng.choice((-1, 1)); fern_at(P3(s * (GX - .35), rng.uniform(GY0 + 1, GY1 - 1)), rng.uniform(.45, .8), rng)
    patch(-3.6, 3.6, GY0 + 1, GY1 - 1, 20, .5, (1.2, 2.3)); patch(2, 4.4, by - 2, by + 2, 4, 0)
    for s in (-1, 1): x = s * 1.25; leaf = len(H.parts); part((1.08, .10, 2.74), (0, 0, 1.39), 'patina', bev=.03, density=32); [part((.96, .15, .12), (0, 0, z), 'steel', bev=.02) for z in (.3, 1.4, 2.5)]; o = join(H.parts[leaf:], 'leaf'); del H.parts[leaf:]; keep(place(o, P3(s * 1.34, GY1 - .55, 0), s * 78)); col((.14, 1.0, 2.7), P3(s * 1.30, GY1 - .55, 1.35))
    spot('note', P3(-1.35, GY0 + .55, .95), 180, 'To all staff: the polishers no longer answer the panel. They still do their rounds, and they will not go round you. Hit one until it buckles, pull its bolt, and it stays down.', 'Maintenance')
    finish('Gallery', (-GX - 1, GY0 - 1, Z - 1), (GX + 1, GY1 + .5, Z + 7.5))


def store():
    y0, y1, x0, x1 = -52.5, -46.7, GX + 1.0, 11.2; sy = -49.65; m = ((x0 + x1) / 2, (y0 + y1) / 2); hs = 2.5
    wall((x0, y0), (x0, y1), Z, Z + 4, m, [(sy - .9 - y0, sy + .9 - y0, 2.45)], plinth=False, reveal=False); wall((x1, y0), (x1, y1), Z, Z + 4, m); wall((x0, y0), (x1, y0), Z, Z + hs, m, course=Z + hs - .05); wall((x0, y1), (x1, y1), Z, Z + hs, m, course=Z + hs - .05)
    w = (y1 - y0) / 2; vault((x0, m[1]), (x1, m[1]), w, Z + hs, 1.45, (1.2, 4.0), rib=.24); floor(x0 - 1, x1, y0, y1)
    shelf(P3(7.3, y1 - .32), 0); shelf(P3(9.4, y1 - .32), 0, .5); shelf(P3(7.6, y0 + .32), 180, .6); lockers(P3(10.0, y0 + .30), 180, 3, (1,)); crate(P3(x1 - .6, -48.2), 8, .8, .6); crate(P3(x1 - .55, -48.15, .6), 24, .55, .42); crate(P3(x1 - .62, -51.1), -6, .75, .5)
    # the find stands on a little pedestal under the only lamp that still works
    p = P3(x1 - .75, -49.7); keep(lathe('ped', [(.34, 0), (.34, .08), (.20, .14), (.17, .80), (.26, .90), (.26, .96), (.05, .97)], p, Ua, 'limestone_plain', 24, 32)); col((.5, .5, .95), p + Ua * .47); wall_lamp(P3(x1 - .02, -49.7, 2.15), 90, 'lamp_warm', power=1.5, reach=5.5, colour=WARM)
    city_bolt('CityBolt_store', p + Ua * .985); spot('bolt', p, 90, name='CityBolt_store')
    patch(x0 + .3, x1 - 1, y0 + .7, y1 - .7, 4); wall_marks((x1, y0), (x1, y1), (-1, 0, 0), Z + .4, Z + 2.6, 3); fern_at(P3(x0 + .35, y0 + .4), .7, rng); moss_pad(P3(x0 + .5, y1 - .5), .35, 4); lamp(P3(x0 + 1.2, -49.6, 2.2), COOL, .55, 4)
    finish('Store', (x0 - 1.1, y0 - 1, Z - 1), (x1 + 1, y1 + 1, Z + 5))


KX, KY0, KY1, KH = 4.1, -36.0, -28.5, 2.55
def canteen():
    """The night shift's canteen. The one room someone still keeps clean."""
    c = (0, (KY0 + KY1) / 2); wall((-KX, KY0), (-KX, KY1), Z, Z + KH, c, course=Z + KH - .05, plinth='rail'); wall((KX, KY0), (KX, KY1), Z, Z + KH, c, course=Z + KH - .05, plinth='rail')
    wall((-KX, KY0), (KX, KY0), Z, Z + 4.4, c, [(KX - 1.1, KX + 1.1, 2.8)], plinth='rail', reveal=False); wall((-KX, KY1), (KX, KY1), Z, Z + 4.4, c, [(KX - 1.2, KX + 1.2, 2.7)], plinth='rail'); vault((0, KY0), (0, KY1), KX, Z + KH, 1.6, (.3, 2.6, 4.9, 7.2), rib=.24); floor(-KX, KX, KY0 - 1, KY1 + 1, mat='flagstone_new')
    for r in (.3, 2.6, 4.9, 7.2):
        for s in (-1, 1): pilaster([s * KX, KY0 + r, Z], 90 * s, KH, .36, .2)
    # counter with urn, cups and the radio
    part((.72, 3.1, .92), P3(-KX + .62, -32.1, .47), 'enamel_small', bev=.08, taper=.95); part((.84, 3.24, .07), P3(-KX + .62, -32.1, .95), 'patina', bev=.03); col((.8, 3.2, 1.0), P3(-KX + .62, -32.1, .5)); u = P3(-KX + .55, -32.9, .98); keep(lathe('urn', [(.16, 0), (.19, .02), (.19, .06), (.165, .08), (.175, .42), (.16, .50), (.09, .58), (.03, .60), (.03, .66)], u, Ua, 'steel', 24)); keep(rod('tap', u + [.17, 0, .14], u + [.27, 0, .14], .02, 'patina', seg=8)); keep(rod('tap', u + [.26, 0, .15], u + [.26, 0, .08], .015, 'patina', seg=8))
    for i in range(5): q = P3(-KX + .62 + rng.uniform(-.12, .12), -32.4 + i * .17, .985); keep(lathe('cup', [(.028, 0), (.042, .01), (.048, .09), (.040, .09), (.030, .02)], q, Ua, 'eyewhite', 14))
    R = P3(-KX + .55, -31.05, .985); part((.30, .56, .36), R + Ua * .18, 'leather', bev=.10); part((.03, .44, .20), R + [.145, 0, .19], 'rag', bev=.02); dial(R + [.155, .15, .07], Xa, .035); keep(ball('rl', R + [.155, -.17, .07], .018, 'lamp_warm', seg=10)); spot('radio', R + Ua * .3, 0)
    for z in (1.7,): part((.34, 2.6, .05), P3(-KX + .22, -32.1, z), 'steel', bev=.015); [keep(lathe('jar', [(.06, 0), (.08, .02), (.08, .18), (.045, .22), (.045, .25)], P3(-KX + .24, -33.2 + i * .27, z + .03), Ua, ('patina', 'enamel_small', 'rust')[i % 3], 14)) for i in range(9)]
    # two round tables with stools
    for x, y, n in ((1.9, -33.6, 3), (2.1, -30.6, 2)):
        t = P3(x, y); keep(lathe('tab', [(.30, 0), (.30, .03), (.05, .07), (.05, .70), (.20, .73), (.58, .735), (.60, .75), (.60, .78), (.05, .785)], t, Ua, 'enamel_small', 32)); keep(lathe('rim', [(.59, .73), (.625, .74), (.625, .775), (.59, .785)], t, Ua, 'patina', 32)); col((.95, .95, .8), t + Ua * .4)
        for i in range(n): s = t + aim(40 + i * (300 / n) + rng.uniform(-10, 10), 0) * .98; keep(lathe('st', [(.20, 0), (.20, .02), (.03, .05), (.03, .42), (.17, .44), (.19, .47), (.17, .51), (.04, .52)], s, Ua, 'leather' if i else 'rust', 20)); col((.34, .34, .5), s + Ua * .25)
        keep(lathe('cup', [(.028, 0), (.042, .01), (.048, .09), (.040, .09), (.030, .02)], t + [.2, .1, .785], Ua, 'eyewhite', 14)); part((.26, .19, .012), t + [-.15, -.12, .792], 'rag', 25, bev=0)
    lockers(P3(KX - .28, -35.2), 90, 2)
    # the punch clock, where you clock in
    k = P3(1.95, KY1 - .03); part((.62, .28, .95), k + [0, -.13, 1.45], 'enamel_small', bev=.07); part((.70, .33, .09), k + [0, -.14, .97], 'patina', bev=.03); keep(lathe('cf', [(.20, 0), (.31, 0), (.31, .17), (.27, .21)], k + [0, -.14, 2.08], -Fa, 'patina', 32)); keep(lathe('cf', [(.05, .05), (.255, .05), (.255, .218), (.05, .222)], k + [0, -.14, 2.08], -Fa, 'eyewhite', 32))
    for a, l in ((300, .13), (60, .20)): keep(rod('hand', k + [0, -.372, 2.08], k + [-l * sin(rad(a)), -.372, 2.08 + l * cos(rad(a))], .010, 'pupil', seg=6))
    part((.26, .05, .05), k + [0, -.27, 1.62], 'pupil', bev=.01); part((.14, .16, .09), k + [.20, -.30, 1.35], 'rust', bev=.03); keep(ball('gl', k + [-.21, -.275, 1.75], .028, 'lamp_warm', seg=12)); part((.13, .012, .24), k + [0, -.285, 1.70], 'eyewhite', bev=0)
    for s in (-1,):
        part((.52, .09, 1.1), k + [s * .72, -.05, 1.5], 'steel', bev=.02)
        for i in range(4):
            for j in range(3): part((.11, .04, .17), k + [s * .72 + (j - 1) * .15, -.10, 1.12 + i * .25], 'eyewhite' if rng.random() < .8 else 'rag', roll=rng.uniform(-3, 3), bev=0)
    spot('clock', k + [0, -1.15, 0], 0, name='Canteen')
    pendant(P3(-1.9, -32.1, KH + 1.25), .95, 1.7, 6.5); pendant(P3(1.9, -33.6, KH + 1.25), 1.0, 1.7, 6); pendant(P3(1.9, -30.2, KH + 1.25), 1.0, 1.7, 6); spot('note', P3(2.1 - .15, -30.6 - .12, .82), 0, 'Stair 2 is open again. New steps, swept, all in one night. Whoever did it left no name in the book, and nobody here put in the order.', 'Canteen book')
    fern_at(P3(KX - .35, -29.0), .6, rng); wall_marks((KX, KY0), (KX, KY1), (-1, 0, 0), Z + .5, Z + 2.3, 2, 0); finish('Canteen', (-KX - 1, KY0 - .5, Z - 1), (KX + 1, KY1 + .5, Z + 5))


SX, SY0, SY1 = 1.8, -27.5, -16.6            # stairs: bottom and top
def stairs():
    n, rise, go = 15, 2.7 / 15, .30; land = SY1 - SY0 - 2 * n * go; f = SY0
    def level(y): a = y - SY0; return -5.4 + (min(a / (n * go), 1) * 2.7 if a < n * go + land else 2.7 + min((a - n * go - land) / (n * go), 1) * 2.7) if a > 0 else -5.4
    for k in range(2):
        y0 = SY0 + k * (n * go + land); z0 = Z + k * 2.7
        for i in range(n): new = (i * 7 + k * 3) % 5 < 3; stone((2 * SX + .1, go + .05, rise + .10), (0, y0 + (i + .5) * go, z0 + (i + .5) * rise - .05), 'flagstone_new' if new else 'limestone_plain', bev=.02, cut=2)
        a = math.degrees(math.atan2(2.7, n * go)); L = math.hypot(2.7, n * go); col((2 * SX + .2, L + .1, .4), np.array([0, y0 + n * go / 2, z0 + 1.35 + .03]) - body(0, a, 0)[:, 2] * .0 - np.array([0, -sin(rad(a)), cos(rad(a))]) * .2, 0, -a)
    ly = SY0 + n * go; floor(-SX, SX, ly, ly + land, 2.7, 'flagstone_new'); floor(-SX, SX, KY1 + .9, SY0 + .02)
    for s in (-1, 1):                       # walls that climb with the steps
        O = lambda u, v: (np.array([s * SX, (KY1 + 1) + (SY1 - KY1 - 1) * u, level((KY1 + 1) + (SY1 - KY1 - 1) * u) - .3 + 3.3 * v]), ((SY1 - KY1 - 1) * u, level((KY1 + 1) + (SY1 - KY1 - 1) * u) + 3.3 * v)); keep(face_to(grid('w', O, 26, 5, 'limestone_wall'), (0, (SY0 + SY1) / 2, -2))); col((.5, SY1 - KY1 + 1, 11), (s * (SX + .25), (SY1 + KY1) / 2, -1.5))
        pts = [np.array([s * (SX - .11), y, level(y) + .95]) for y in (SY0 + .05, ly, ly + land, SY1 - .05)]; [keep(rod('rail', p, q, .035, 'patina', seg=10)) for p, q in zip(pts, pts[1:])]
        for p, q in zip(pts, pts[1:]): keep(rod('br', (p + q) / 2, (p + q) / 2 + [s * .12, 0, -.06], .02, 'steel', seg=8))
    top = lambda s: level(KY1 + 1 + s) + 5.4; vault((0, KY1 + 1), (0, SY1), SX, Z + 2.7, 1.1, (.2, 2.6, 5.55, 7.3, 9.7, SY1 - KY1 - 1.2), slope=top, rib=.24)
    wall((-SX, KY1 + 1), (SX, KY1 + 1), Z, Z + 3.9, (0, -20), [(SX - 1.2, SX + 1.2, 2.7)], plinth=False, reveal=False)
    wall((-2.3, SY1), (2.3, SY1), 0, 6.2, (0, -14), [(.5, 4.1, 3.2)], plinth=False); floor(-2.1, 2.1, SY1 - .02, -12.0, 5.395 - .0)
    wall_lamp((-SX + .02, ly + 1, -2.7 + 2.0), 270, 'lamp', power=1.3, reach=6, kind='flicker', tube='Tube_stairs'); wall_lamp((SX - .02, SY0 + .5, Z + 2.0), 90, 'lamp_dead', False); wall_lamp((SX - .02, SY1 - 1.0, 1.55), 90, 'lamp', power=1.2, reach=6); lamp((0, -14.4, 3.2), PALE, 1.0, 5)
    for _ in range(5): y = rng.uniform(SY0 + 1, SY1 - 1); s = rng.choice((-1, 1)); decal((s * SX, y, level(y) + 1.6), (-s, 0, 0), rng.uniform(.9, 1.4), int(rng.integers(3)) if rng.random() < .6 else f'crack_decal{rng.integers(2)}', rng.integers(4) * 90)
    fern_at(np.array([1.5, ly + .5, -2.7]), .55, rng); finish('Stairs', (-3, KY1 + .5, Z - 1), (3, -12, 7))


def lid():
    """Solid ground over it all. Casts shadow only, so daylight stays in the hall."""
    L = [box('Lid', s, (0, 0, 0), 'col', bev=0, density=32) for s in ((40, 16, .5), (40, 34, .5), (14, 12, .5), (.5, 14, 14), (.5, 14, 14))]; [place(o, a) for o, a in zip(L, ((0, -46 - 3, 3.4), (0, -45, 2.6), (0, -18.5, 6.4), (-3.2, -21, 1), (3.2, -21, 1)))]; return join(L, 'Lid')


def build():
    material('col'); cradle_room(); corridor(); gallery(); store(); canteen(); stairs(); l = lid()
    info['foes'] += [dict(kind='Polisher', at=[.6, -51.2, Z], yaw=200, room='Gallery', post='work'), dict(kind='Polisher', at=[-1.8, -43.2, Z], yaw=30, room='Gallery', post='work'), dict(kind='Polisher', at=[1.3, -40.4, Z], yaw=-60, room='Gallery', post='work'), dict(kind='Polisher', at=[8.9, -49.6, Z], yaw=90, room='Store', post='work')]
    info['route'] = [[-13.6, -55.9, Z], [-11.6, -53.95, Z], [-7.5, -53.95, Z], [-3, -53.95, Z], [1.2, -49.65, Z], [5.5, -49.65, Z], [9.6, -49.7, Z], [5.5, -49.65, Z], [1.2, -48, Z], [0, -43, Z], [0, -38.5, Z], [0, -34, Z], [0.9, -30.4, Z], [0, -28.5, Z], [0, -22.2, -2.7], [0, -16, 0], [0, -11, 0]]
    return rooms + H.pieces, l


def bake(objs):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.render.bake.target = 'VERTEX_COLORS'; w = bpy.data.worlds.new('ao'); sc.world = w; w.light_settings.distance = 1.8
    for o in bpy.data.objects: o.hide_render = o.name.startswith(('COL_', 'Decals', 'Growth', 'Lid'))
    for o in objs:
        for p in H.pieces: p.hide_render = p is not o
        at = o.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); o.data.color_attributes.active_color = at; o.data.color_attributes.render_color_index = 0
        for x in bpy.context.selected_objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')


VIEWS = {'cradle': ((-12.2, -52.9, 2.4), (-17.0, -54.9, .6)), 'cradle2': ((-18.4, -55.1, 2.3), (-10, -53.5, 1.3)), 'corridor': ((-8.3, -54.4, 1.7), (-3, -53.8, 1.4)), 'gallery': ((-.6, -38, 1.9), (.3, -56, 1.9)), 'gallery2': ((-3.2, -56.4, 2.0), (1.6, -42, 2.2)), 'store': ((6.4, -50.9, 1.8), (11, -48.7, 1.0)), 'canteen': ((-1.2, -35.2, 1.8), (1.2, -28, 1.35)), 'canteen2': ((2.9, -29.0, 2.0), (-3, -33.6, .8)), 'stairs': ((.5, -28.9, 1.7), (-.1, -18, 4.6)), 'top': ((.3, -18.6, 6.4), (0, -10, 7.0))}
PLAIN.update({'lamp_warm': (1, .74, .42)})
if __name__ == '__main__':
    reset(); [material(n, emit=e) for n, e in (('lamp', (.75, .95, .88)), ('lamp_warm', (1, .70, .36)))]; objs, cover = build()
    print('triangles', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs})
    if len(sys.argv) > 1:
        from PIL import Image
        for o in bpy.data.objects: o.hide_render = o.name.startswith(('COL_', 'Lid')); o.hide_render |= o.name == 'Hatch' and False
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.render.resolution_x, sc.render.resolution_y = 800, 450; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .6
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.12, .15, .16, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
        for l in info['lamps']: d = bpy.data.lights.new('l', 'POINT'); d.energy = l['power'] * 42; d.color = l['colour']; d.shadow_soft_size = .15; o = bpy.data.objects.new('l', d); o.location = Vector(ROT @ np.array(l['at'])); sc.collection.objects.link(o)
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.lens = 20; sc.collection.objects.link(cam); sc.camera = cam; ims = []; names = sys.argv[2].split(',') if len(sys.argv) > 2 else list(VIEWS)
        for n in names: a, b = (Vector(ROT @ P3(*v)) for v in VIEWS[n]); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = '/tmp/_l%d.png' % os.getpid() + ''; bpy.ops.render.render(write_still=True); ims.append(Image.open('/tmp/_l%d.png' % os.getpid() + '').convert('RGB'))
        s = Image.new('RGB', (1600, 450 * -(-len(ims) // 2))); [s.paste(im, (i % 2 * 800, i // 2 * 450)) for i, im in enumerate(ims)]; s.save(sys.argv[1])
    else:
        bake(objs); A = os.path.join(TEX, '..', 'World'); export(os.path.join(A, 'Lab.fbx'), anim=False); info['route'] = [dict(at=q) for q in info['route']]; info['views'] = [dict(name=n, eye=[a[0], a[1], a[2] + Z], look=[b[0], b[1], b[2] + Z]) for n, (a, b) in VIEWS.items()]; json.dump(info, open(os.path.join(A, 'Lab.json'), 'w'), indent=1)
