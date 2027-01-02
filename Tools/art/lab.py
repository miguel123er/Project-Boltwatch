"""The lab under City Hall: where the game begins, and the stairs up to the Mason's hall. Run: python lab.py [preview.png [view,view]]
One coordinate system with hall.py: x right, y towards the gate, z up. Lamps, robots and things to use go into Lab.json for the game."""
import sys, json
import hall as H
from hall import *
import props as PR

Z = -5.4                                    # the lab's floor
rng = np.random.default_rng(1951); H.rng = rng
info = {'lamps': [], 'spots': [], 'foes': [], 'route': [], 'rooms': [], 'props': []}
rooms = []
P3 = lambda x, y, z=0.0: np.array([x, y, Z + z], float)
from mathutils.bvhtree import BVHTree


def lamp(at, colour, power, reach, kind='', tube=''): info['lamps'].append(dict(at=[round(float(v), 3) for v in at], colour=colour, power=power, reach=reach, kind=kind, tube=tube))
def spot(kind, at, yaw=0, text='', name='', thing=''): info['spots'].append(dict(kind=kind, at=[round(float(v), 3) for v in at], yaw=yaw, text=text, name=name, thing=thing or (name if kind in ('bolt', 'hatch') else '')))
COOL, WARM, PALE = [.80, .94, .88], [1, .76, .48], [.72, .86, .90]


def finish(name, lo, hi):
    """Everything made since the last room becomes that room."""
    o = [join(H.parts[:], 'Room_' + name)]; H.parts.clear(); rooms.extend(o)
    for lst, n in ((H.decals, 'Decals_'), (H.growing, 'Growth_')):
        if lst: join(lst[:], n + name); lst.clear()
    [p.setdefault('room', name) for p in info['props']]; info['rooms'].append(dict(name=name, lo=list(map(float, lo)), hi=list(map(float, hi))))


deal = np.random.default_rng(24)            # its own dice: small things turn without moving anything else
def prop(kind, at, yaw=None, scale=1.0, pitch=0, roll=0):
    """Something small that breaks (props.py). The game puts a real one here; previews and the baked shadows get a copy."""
    R = body(deal.uniform(0, 360) if yaw is None else yaw, pitch, roll); at = np.array(at, float); r3 = lambda v: [round(float(x), 4) for x in v]; info['props'].append(dict(kind=kind, at=r3(at), fwd=r3(R @ Fa), up=r3(R @ Ua), scale=float(scale)))
    o = bpy.data.objects.new('PROP_' + kind, PR.whole(kind)); M = np.eye(4); M[:3, :3] = ROT @ R @ ROT.T * scale; M[:3, 3] = ROT @ at; o.matrix_world = Matrix(M.tolist()); bpy.context.scene.collection.objects.link(o)
def clear_props(): [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('PROP_')]


SIZE = {'orange': (.088, .082), 'mango': (.104, .12), 'papaya': (.14, .24), 'melon': (.31, .25), 'coconut': (.14, .15), 'pineapple': (.15, .15), 'banana': (.20, .07), 'bottle': (.088, .30), 'amber': (.09, .22), 'jar': (.14, .21)}
def filled(at, yaw, kind, n, pitch=0, into='box'):
    """An open crate with fruit or bottles in it."""
    prop(into, at, yaw, pitch=pitch); R = body(yaw, pitch, 0); G = lambda x, y, z: np.array(at, float) + R @ np.array([x, y, z], float); w, h = SIZE[kind]; lying = kind in ('papaya', 'pineapple'); W, D = .55, .37; nx, ny = max(1, int(W / w)), max(1, int(D / (w if not lying else .34)))
    for k in range(n):
        lay, q = divmod(k, nx * ny); i, j = q % nx, q // nx; x, y = (i + .5) * W / nx - W / 2, (j + .5) * D / ny - D / 2; z = .026 + lay * (w if lying else h) * .86 + (w / 2 if lying else 0)
        if lay: x, y = x * .8, y * .6
        stands = kind in ('bottle', 'amber', 'jar'); prop(kind, G(x, y - (.15 if lying else 0), z), yaw + deal.uniform(-12, 12) if lying or stands else None, 1 if stands else deal.uniform(.92, 1.06), 90 if lying else pitch if stands else deal.uniform(-25, 25))


def heaped(at, kind, n, r):
    """Fruit piled up on a plate or a counter: rings that grow smaller towards the top."""
    w, h = SIZE[kind]; z, left, at = 0.0, n, np.array(at, float)
    while left > 0 and r > -.01:
        m = min(left, max(1, int(2 * math.pi * r / w / 1.02))) if r > w * .55 else 1; a0 = deal.uniform(0, 360)
        for i in range(m): prop(kind, at + aim(a0 + 360 * i / m, 0) * (r if m > 1 else 0) + Ua * z, None, deal.uniform(.94, 1.05), deal.uniform(-20, 20))
        left -= m; z += h * .72; r -= w * .58


def boards(G, yaw, w, d, zs, h, px, py, t=.05, name='COL_metal'):
    """What stops you at a shelf: its boards and its posts, not the air between them."""
    for z, th in zs: col((w, d, th), G(0, 0, z), yaw, name=name)
    for x in (-px, px):
        for y in (-py, py): col((t, t, h), G(x, y, h / 2), yaw, name=name)


def loose(name, before):
    """Keeps the parts made since `before` as an object of their own, so the game can move or hide it."""
    g = H.parts[before:]; del H.parts[before:]; o = join(g, name); H.pieces.append(o); return o


def col(size, at, yaw=0, pitch=0, name='COL_box'): o = box(name, size, (0, 0, 0), 'col', bev=0, density=32); place(o, at, yaw, pitch); cols.append(o); return o


# ------------------------------------------------------------------ building parts
def wall(p, q, z0, z1, inside, opens=(), mat='limestone_wall', plinth=True, course=None, thick=.5, reveal=True):
    """Wall from p to q. opens: (from, to, height[, rise]) in metres along it. Every opening is a pointed arch: two jambs, a ring of cut blocks, no lintel. Without a rise of its own it stands .35 m higher than asked, so that there is as much room at its sides as a square one would leave."""
    opens = [(o[0], o[1], o[2] + .35, (o[1] - o[0]) / 2 * 1.15) if len(o) == 3 else o for o in opens]
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); t = (q - p) / L; n = np.array([-t[1], t[0]]); n = n if (np.array(inside) - p) @ n > 0 else -n
    T, N = np.array([*t, 0]), np.array([*n, 0]); O = np.array([*p, 0]); yaw = math.degrees(math.atan2(-n[0], -n[1])); k = rng.uniform(0, 4)
    def panel(s0, s1, a, b):
        if s1 - s0 < .02 or b - a < .02: return
        nu, nv = max(1, round((s1 - s0) / .7)), max(1, round((b - a) / .7)); fn = lambda u, v: (O + T * (s0 + (s1 - s0) * u) + Ua * (a + (b - a) * v), (s0 + (s1 - s0) * u + k, a + (b - a) * v)); keep(face_to(grid('w', fn, nu, nv, mat), (O + T * (s0 + s1) / 2 + N * 3 + Ua * (a + b) / 2)))
        col((s1 - s0, thick, b - a), O + T * (s0 + s1) / 2 - N * thick / 2 + Ua * (a + b) / 2, yaw)
    def strip(d, h, z, m='limestone_trim'):
        s = 0.0
        for a, b, top, _ in [*sorted(opens), (L, L, 0, 0)]:
            if z < z0 + top + .15 or b == L == a:
                if a - s > .1: stone((a - s, d, h), O + T * (s + a) / 2 + N * (d / 2 - .03) + Ua * z, m, yaw, cut=max(1, int((a - s) / 1.2)))
                s = b
    s = 0.0
    for a, b, top, rise in sorted(opens):
        H.voids.append((O + T * (a + b) / 2, T, N, (b - a) / 2, z0, z0 + top)); panel(s, a, z0, z1); panel(a, b, z0 + top, z1); s = b; c = O + T * (a + b) / 2; hw = (b - a) / 2; spring = top - rise; f = arc(hw, rise); M = lambda x, h, d=0.0: O + T * ((a + b) / 2 + x) + Ua * (z0 + spring + h) + N * d
        def fill(u, v): x, h, _ = f(u * 2 - 1); h += (rise - h) * v; return M(x, h), ((a + b) / 2 + x + k, z0 + spring + h)
        keep(face_to(grid('w', fill, 20, 3, mat), c + N * 3 + Ua * (z0 + top)))
        for s_ in (-1, 1):
            for i in range(3): h0 = f(s_ * (i + 1) / 3)[1] if i < 2 else 0; x0, x1 = f(s_ * i / 3)[0], f(s_ * (i + 1) / 3)[0]; col((abs(x1 - x0) + .02, thick, rise - f(s_ * i / 3 if i else s_ * 1e-6)[1] * .5 - h0 * .5), M((x0 + x1) / 2, (rise + (f(s_ * i / 3 if i else s_ * 1e-6)[1] + h0) / 2) / 2, -thick / 2), yaw)
        ring(lambda x, h: M(x, h, .05), hw, rise, T, N)
        # the reveal: the wall has thickness in every doorway
        for e, w in ((a, 1), (b, -1)):
            if not reveal: break
            g_ = lambda u, v, e=e: (O + T * e - N * thick * 2 * u + Ua * (z0 + spring * v), (thick * 2 * u, spring * v)); keep(face_to(grid('r', g_, 1, 3, 'limestone_plain'), c + Ua * (z0 + spring / 2)))
        for e, w in ((a, 1), (b, -1)): stone((.26, .24, spring + .02), O + T * (e - w * .10) + N * .05 + Ua * (z0 + spring / 2), yaw=yaw, bev=.04, cut=1); col((.26, .24, spring), O + T * (e - w * .10) + N * .05 + Ua * (z0 + spring / 2), yaw)
        if reveal: keep(face_to(grid('r', lambda u, v: (M(*f(u * 2 - 1)[:2], -thick * 2 * v), (spring + 2.3 * rise * u, thick * 2 * v)), 20, 1, 'limestone_plain'), c + Ua * (z0 + .5) - N * thick))
    panel(s, L, z0, z1)
    if plinth: strip(.16, .34, z0 + .17); strip(.10, .10, z0 + 1.35, 'patina') if plinth == 'rail' else None
    if course: strip(.24, .20, course)


def arc(w, r):
    """Pointed arch over a width of 2w that rises r: returns fn(u in -1..1) -> (sideways, height, inward normal)."""
    h = 1.12 * w; R = (w * w + h * h) / (2 * w); th = math.asin(h / R); k = r / h
    def f(u):
        s = -1 if u < 0 else 1; a = th * (1 - abs(u)); n = np.array([-s * cos(a), -sin(a) / k]); n /= np.linalg.norm(n); return s * (w - R + R * cos(a)), R * sin(a) * k, (n[0], n[1])
    return f


def block(p, q, T, size, mat='limestone_trim', bev=.045):
    """A cut block from p to q; T says which way its depth points."""
    d = q - p; l = np.linalg.norm(d); d = d / l; o = box('rib', (size[0], size[1], l + .04), (0, 0, 0), mat, bev=bev, density=32, seg=2); B = np.column_stack([np.cross(T, d), T, d]); W = np.eye(4); W[:3, :3] = ROT @ B @ ROT.T; W[:3, 3] = ROT @ ((p + q) / 2); o.data.transform(Matrix(W.tolist())); o.data.update(); return keep(o)


def ring(at, hw, rise, T, N, size=(.26, .24), n=6, mat='limestone_trim'):
    """Wedge-shaped blocks around an arch, and its keystone. at(x, h): a point in the plane of the opening."""
    f = arc(hw + size[0] / 2 - .03, rise + size[0] / 2)
    for s in (-1, 1):
        q = [at(*f(s * (1 - i / n) if i < n else s * 1e-6)[:2]) for i in range(n + 1)]; [block(a, b, N, size, mat, .035) for a, b in zip(q, q[1:])]
    k = at(0, rise + .16); block(k - Ua * .19, k + Ua * .19, N, (size[0] * 1.15, size[1] * 1.5), mat, .05)


def inset(w, spring, rise, h):
    """How far the wall of a tunnel has come in at a height."""
    if h <= spring: return 0.0
    H_ = 1.12 * w; R = (w * w + H_ * H_) / (2 * w); return R - R * cos(math.asin(min(1, (h - spring) * H_ / rise / R)))


def tunnel(p, q, w, spring, rise, base=lambda s: 0.0, ribs=(), mat='limestone_wall', rib=.26, z=0.0, step=.7, rail=False):
    """A passage that is one pointed arch from floor to floor: the walls themselves curve over. spring(s): where they begin to, above the floor; base(s): the floor along the way."""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); t = (q - p) / L; T, S = np.array([*t, 0]), np.array([t[1], -t[0], 0]); O = np.array([*p, z]); f = arc(w, rise); sp = spring if callable(spring) else (lambda s: spring)
    g = [f(u) for u in np.linspace(-1, 1, 25)]; run = [0.0]; [run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1])) for a, b in zip(g, g[1:])]; legs = 3; rows = [-.3] + [None] * 0
    def prof(j, s):                        # j: 0..legs-1 up the left wall, then over the arch, then down
        if j < legs: h = -.3 + (sp(s) + .3) * j / legs; return -w, h, h
        if j > legs + 24: k = legs - (j - legs - 24); h = -.3 + (sp(s) + .3) * k / legs; return w, h, h
        i = j - legs; return g[i][0], sp(s) + g[i][1], sp(s) + min(run[i], run[-1] - run[i])
    n = legs * 2 + 24; m = max(2, round(L / step))
    def fn(u, v): x, h, c = prof(int(round(u * n)), v * L); return O + T * v * L + S * x + Ua * (base(v * L) + h), (v * L, c)
    mid = lambda a: O + T * a + Ua * (base(a) + sp(a) * .9)
    def inwards(o):
        me = o.data; bm = bmesh.new(); bm.from_mesh(me); out = [k for k in bm.faces if (lambda c: (ROT.T @ np.array(k.normal)) @ (mid(min(max((c - O) @ T, 0), L)) - c))(ROT.T @ np.array(k.calc_center_median())) < 0]; bmesh.ops.reverse_faces(bm, faces=out); bm.to_mesh(me); bm.free(); return o
    keep(inwards(grid('v', fn, n, m, mat))); cols.append(inwards(grid('COL_vault', fn, n, m, 'col')))
    for s in ribs:
        for e in (-1, 1):
            a = [np.array([e * w, -.05 + (sp(s) + .05) * i / 2]) for i in range(3)] + [np.array([f(e * (1 - i / 7) if i < 7 else e * 1e-6)[0], sp(s) + f(e * (1 - i / 7) if i < 7 else e * 1e-6)[1]]) for i in range(1, 8)]; w3 = [O + T * s + S * x[0] + Ua * (x[1] + base(s)) for x in a]; [block(c, d, T, (.30, rib)) for c, d in zip(w3, w3[1:])]
            block(w3[0] - Ua * .05, w3[0] + Ua * .34, T, (.44, rib + .14))
        k = O + T * s + Ua * (base(s) + sp(s) + rise - .05); block(k - Ua * .2, k + Ua * .2, T, (.34, rib + .12), bev=.07)
    return lambda s, h: w - inset(w, sp(s), rise, h)


def mouth(y, sgn, z, w, spring, rise, hole=(1.46, 3.0, 2.62), deep=.34):
    """Closes a tunnel against the Mason's hall: a wall across it with an arch as large as the hall's own doorway. sgn: which way the hall lies."""
    a_, b_ = arc(w + .05, rise + .05), arc(hole[0], hole[2])
    def P(f, sp, u):                       # u 0..1 once around, from floor to floor
        j = u * 12; return (-1, j / 3) if j <= 3 else (1, (12 - j) / 3) if j >= 9 else f((j - 6) / 3 if abs(j - 6) > 1e-6 else 1e-6)[:2]
    def pt(f, hw, sp, u): j = u * 12; return (-hw, -.3 + (sp + .3) * j / 3) if j <= 3 else (hw, -.3 + (sp + .3) * (12 - j) / 3) if j >= 9 else (lambda q: (q[0], sp + q[1]))(f((j - 6) / 3 if abs(j - 6) > 1e-6 else 1e-6))
    def fn(u, v): a, b = pt(a_, w + .05, spring, u), pt(b_, hole[0], hole[1], u); x, h = a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v; return np.array([x, y, z + h]), (x, h)
    keep(face_to(grid('w', fn, 48, 1, 'limestone_wall'), (0, y - sgn * 5, z + 2))); keep(face_to(grid('r', lambda u, v: (lambda q: (np.array([q[0], y + sgn * deep * v, z + q[1]]), (8 * u, deep * v)))(pt(b_, hole[0], hole[1], u)), 48, 1, 'limestone_plain'), (0, y, z + 2)))
    ring(lambda x, h: np.array([x, y - sgn * .05, z + hole[1] + h]), hole[0], hole[2], Xa, Fa)
    for s in (-1, 1): stone((.26, .24, hole[1]), (s * (hole[0] + .10), y - sgn * .05, z + hole[1] / 2), bev=.04, cut=1); col((.5, .5, hole[1] + 1), (s * (hole[0] + .22), y + sgn * .12, z + hole[1] / 2 + .5))


craft = np.random.default_rng(91)            # dice for how things are put together, so that nothing else moves
def leaf(hinge, yaw, hw, top, rise, side, mat='oak', t=.06):
    """Half of a pointed double door, standing open, as such doors were made: upright boards cut to the arch, ledges nailed across the back, long strap hinges on the front that hang on pins in the stone.
    hinge: foot of its jamb; yaw: where its inner face looks; side -1 or 1: which half."""
    f = arc(hw, rise); sp = top - rise; us = np.linspace(0, 1, 33); xs = np.array([hw - abs(f(1 - u if u < 1 else 1e-6)[0]) for u in us]); hs = np.array([sp + f(1 - u if u < 1 else 1e-6)[1] - .03 for u in us]); high = lambda x: float(np.interp(x, xs, hs)); G = turn(hinge, yaw); n = max(4, round(hw / .21)); w = (hw - .02) / n
    for i in range(n):
        x0, x1 = i * w + .005, (i + 1) * w - .004; e = craft.uniform(-.004, .004); q = [(x0, .02), (x1, .02)] + [(x, high(x)) for x in np.linspace(x1, x0, 4)]; keep(place(H.slab([(-side * x, z) for x, z in q], -t / 2 + e, t / 2 + e, mat, .006), hinge, yaw))
    for h in (.34, sp * .60, sp - .02): part((hw - .09, .035, .17), G(-side * (hw / 2 + .01), t / 2 + .016, h), mat, yaw, bev=.008)
    for h in (.34, sp - .02):
        q = [(.0, -.045), (hw * .55, -.035), (hw * .74, -.020), (hw * .78, -.050), (hw * .83, 0), (hw * .78, .050), (hw * .74, .020), (hw * .55, .035), (0, .045)]; keep(place(H.slab([(-side * x, z) for x, z in q], -t / 2 - .016, -t / 2, 'steel_rust', .003), G(0, 0, h), yaw)); keep(rod('pin', G(side * .015, -t / 2 - .01, h - .09), G(side * .015, -t / 2 - .01, h + .09), .026, 'steel_rust', seg=8))
        for k in range(4):
            for y_, v in ((-t / 2 - .016, -1), (t / 2 + .034, 1)): keep(lathe('nail', [(.016, 0), (.016, .007), (.006, .012)], G(-side * hw * (.12 + .17 * k), y_, h), G(0, v, 0) - G(0, 0, 0), 'steel', 6))
    for v in (-1, 1): keep(lathe('ring', [(.055, -.008), (.070, -.008), (.070, .008), (.055, .008), (.055, -.008)], G(-side * (hw - .16), v * (t / 2 + .03), 1.02), G(0, 1, 0) - G(0, 0, 0), 'steel_rust', 14)); part((.07, .012, .16), G(-side * (hw - .16), v * (t / 2 + .006), 1.08), 'steel_rust', yaw, bev=.003)
    col((hw, t + .06, sp + rise * .5), G(-side * hw / 2, 0, (sp + rise * .5) / 2), yaw, name='COL_wood')


def vault(p, q, w, zs, r, ribs=(), mat='limestone_wall', gone=None, slope=None, rib=.30):
    """Pointed barrel vault from p to q. slope(s) lifts it along the way."""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); t = (q - p) / L; T, S = np.array([*t, 0]), np.array([t[1], -t[0], 0]); O = np.array([*p, zs]); f = arc(w, r); lift = slope or (lambda s: 0.0); girth = 2 * math.hypot(w, r) * 1.06
    def fn(u, v, off=0.0): x, h, n = f(u * 2 - 1); s = v * L; return O + T * s + S * (x - n[0] * off) + Ua * (h - n[1] * off + lift(s)), (u * girth, s)
    if gone: reveal(fn, 18, max(2, round(L / .8)), gone, .36, 'limestone_plain')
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


def reveal(fn, nu, nv, there, deep, mat, out=None):
    """The broken edge of a wall or vault: from every cell that is left to every one that is gone, as deep as the stones are. fn(u, v, off) gives the surface, off metres further out."""
    V, F, T = [], [], []
    for i in range(nu):
        for j in range(nv):
            if not there((i + .5) / nu, (j + .5) / nv): continue
            for di, dj, a, b in ((1, 0, (i + 1, j), (i + 1, j + 1)), (-1, 0, (i, j), (i, j + 1)), (0, 1, (i, j + 1), (i + 1, j + 1)), (0, -1, (i, j), (i + 1, j))):
                if not (0 <= i + di < nu and 0 <= j + dj < nv) or there((i + di + .5) / nu, (j + dj + .5) / nv): continue
                q = [fn(a[0] / nu, a[1] / nv, 0)[0], fn(b[0] / nu, b[1] / nv, 0)[0], fn(b[0] / nu, b[1] / nv, deep)[0], fn(a[0] / nu, a[1] / nv, deep)[0]]; to = fn((i + di + .5) / nu, (j + dj + .5) / nv, deep / 2)[0]
                if np.cross(q[1] - q[0], q[3] - q[0]) @ (to - sum(q) / 4) < 0: q = q[::-1]
                n = len(V); l = np.linalg.norm(q[1] - q[0]); V += q; F.append((n, n + 1, n + 2, n + 3)); k = (i * 7 + j * 3) % 5 * .37; T += [(k, 0), (k + l, 0), (k + l, deep), (k, deep)]
    me = bpy.data.meshes.new('edge'); me.from_pydata([tuple(ROT @ p) for p in V], [], F); uv = me.uv_layers.new(name='UVMap')
    for l in me.loops: uv.data[l.index].uv = (T[l.vertex_index][0] / 4, T[l.vertex_index][1] / 4)
    me.materials.append(material(mat)); o = bpy.data.objects.new('edge', me); bpy.context.collection.objects.link(o); return keep(o)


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
    G = turn(at, yaw); part((1.7, .72, .84), G(0, 0, .44), 'porcelain', yaw, bev=.08, taper=.94); part((1.78, .80, .07), G(0, 0, .88), 'patina', yaw, bev=.03); part((1.6, .18, .62), G(0, .22, 1.20), 'porcelain', yaw, pitch=14, bev=.06); part((1.66, .10, .06), G(0, .27, 1.52), 'patina', yaw, bev=.025); f = aim(yaw + 180, 14)
    for i, (x, z, r) in enumerate(((-.55, 1.27, .12), (-.22, 1.27, .12), (.14, 1.31, .075), (.36, 1.31, .075), (.14, 1.12, .075), (.36, 1.12, .075))): dial(G(x, .125 + (z - 1.2) * .25, z), f, r)
    for i in range(7): c = G(-.62 + .2 * i, -.12, .915); keep(lathe('k', [(.030, 0), (.030, .02), (.022, .045)], c, Ua, 'rust' if i % 3 else 'leather', 12))
    if lit: keep(ball('l', G(.62, .125, 1.24), .026, 'lamp_warm', seg=12)); keep(lathe('bezel', [(.026, -.01), (.040, -.01), (.040, .012), (.026, .016)], G(.62, .125, 1.24), f, 'steel', 14))
    col((1.7, .8, .95), G(0, .05, .47), yaw, name='COL_metal'); col((1.66, .30, .62), G(0, .24, 1.22), yaw, name='COL_metal')


def copy(o, at, yaw=0, pitch=0, roll=0): n = bpy.data.objects.new('c', o.data.copy()); bpy.context.collection.objects.link(n); return keep(place(n, at, yaw, pitch, roll))


def flat(tex, c, n, w, h, cut=(0, 1)):
    """A flat painted panel that shows its whole picture, or the part of it between two widths."""
    n = unit(np.array(n, float)); t = np.cross(Ua, n) if abs(n[2]) < .9 else Xa; b = np.cross(n, t); q = [np.array(c, float) + t * x * w / 2 + b * y * h / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; me = bpy.data.meshes.new('flat'); me.from_pydata([tuple(ROT @ p) for p in q], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap')
    for k, w_ in enumerate([(cut[0], 0), (cut[1], 0), (cut[1], 1), (cut[0], 1)]): uv.data[k].uv = w_
    o = bpy.data.objects.new('flat', me); bpy.context.collection.objects.link(o); me.materials.append(material(tex)); return face_to(o, np.array(c) + n * 5)


def note(at, yaw, text, title, lean=62, prop=True):
    """A sheet of paper propped up where it can be seen from the way in, an object of its own so that it can catch the light. yaw: where the reader looks. lean 0: flat on the table."""
    n_ = sum(1 for q in info['spots'] if q['kind'] == 'note'); k = ('L' if at[2] < 0 else 'S') + str(n_); G = turn(at, yaw); before = len(H.parts)
    if lean: part((.27, .012, .36), G(0, .02, .175), 'paper', yaw, pitch=90 - lean, bev=0)
    else: part((.27, .36, .012), G(0, 0, .008), 'paper', yaw + 8, bev=0)
    loose('Note_' + k, before)
    if lean and prop: part((.20, .06, .24), G(0, .13, .12), 'leather', yaw, bev=.012); part((.18, .05, .20), G(.02, .19, .10), 'patina', yaw - 4, bev=.012)
    spot('note', at, yaw, text, title, 'Note_' + k)


# ------------------------------------------------------------------ what people need who live here for good
CLOTH = ('leather', 'rag', 'patina', 'plaster_rose', 'plaster_sea', 'plaster_sand', 'steel')
def books(G, x0, x1, y, z, yaw, h=.27, full=.9):
    """A row of books on a board."""
    x = x0
    while x < x1 - .05:
        w = rng.uniform(.035, .085); hh = h * rng.uniform(.68, 1); lean = 0
        if rng.random() > full: x += rng.uniform(.08, .30); lean = rng.uniform(8, 16)
        if x + w > x1: break
        d = rng.uniform(.17, .23); part((w, d, hh), G(x + w / 2, y + .02, z + hh / 2), CLOTH[rng.integers(len(CLOTH))], yaw, roll=-lean, bev=0); x += w + .004 + lean * .004


def bookcase(at, yaw, w=1.5, h=2.35, full=.92):
    """yaw points into the wall."""
    G = turn(at, yaw); n = round(h / .36); part((w, .04, h), G(0, -.03, h / 2), 'pupil', yaw, bev=0)
    for s in (-1, 1): part((.07, .34, h), G(s * w / 2, -.17, h / 2), 'leather', yaw, bev=.015)
    for i in range(n + 1): part((w, .32, .045), G(0, -.17, .08 + i * (h - .12) / n), 'leather', yaw, bev=.01)
    part((w + .20, .42, .10), G(0, -.18, h + .03), 'leather', yaw, bev=.03); part((w + .1, .36, .10), G(0, -.18, .05), 'leather', yaw, bev=.02)
    for i in range(n):
        z = .105 + i * (h - .12) / n
        if rng.random() < .16: part((.22, .18, .16), G(-.3 * w, -.17, z + .08), 'patina', yaw, bev=.03); books(G, -.1 * w, w / 2 - .05, -.16, z, yaw, .27, full)
        else: books(G, -w / 2 + .05, w / 2 - .05, -.16, z, yaw, .27, full)
    col((w + .1, .40, h), G(0, -.18, h / 2), yaw, name='COL_wood')


def bunks(at, yaw):
    """Two beds over each other along the wall that yaw points into."""
    G = turn(at, yaw)
    for x in (-1.02, 1.02):
        for y in (-.90, -.08): keep(lathe('post', [(.045, 0), (.030, .04), (.030, 1.96), (.055, 2.0), (.055, 2.05), (.02, 2.09)], G(x, y, 0), Ua, 'patina', 14))
        for z in (.34, .62, 1.38, 1.66): keep(rod('r', G(x, -.90, z), G(x, -.08, z), .022, 'patina', seg=8))
    for z, m in ((.40, 'quilt'), (1.44, 'quilt')):
        for y in (-.90, -.08): keep(rod('r', G(-1.02, y, z - .06), G(1.02, y, z - .06), .028, 'patina', seg=8))
        part((1.96, .80, .16), G(0, -.49, z + .06), 'rag', yaw, bev=.05); part((1.42, .86, .14), G(.26, -.50, z + .115), m, yaw, bev=.05); part((1.40, .03, .22), G(.26, -.925, z + .02), m, yaw, bev=.01); part((.42, .56, .13), G(-.74, -.49, z + .19), 'eyewhite', yaw + rng.uniform(-6, 6), bev=.055)
    for x in (.52, .86): keep(rod('l', G(x, -.97, .02), G(x, -.93, 1.72), .020, 'steel', seg=8))
    for i in range(5): keep(rod('l', G(.52, -.96, .28 + .28 * i), G(.86, -.96, .28 + .28 * i), .016, 'steel', seg=8))
    col((2.1, .95, 1.9), G(0, -.49, .95), yaw, name='COL_metal')


def rack(at, yaw, state=0, grow=1.0):
    """Shelves of troughs where the food grows. state 0: dark, 1: one tube still lit. yaw points into the wall."""
    G = turn(at, yaw)
    for x in (-.78, .78):
        for y in (-.26, .26): part((.05, .05, 2.5), G(x, y, 1.25), 'steel', yaw, bev=.01)
        part((.05, .56, .05), G(x, 0, 2.48), 'steel', yaw, bev=.01)
    keep(rod('feed', G(-.86, .22, .05), G(-.86, .22, 2.6), .028, 'patina', seg=10))
    for i, z in enumerate((.32, 1.08, 1.84)):
        part((1.62, .58, .20), G(0, 0, z), 'patina' if (i + state) % 2 else 'porcelain', yaw, bev=.04); part((1.52, .48, .05), G(0, 0, z + .09), 'moss', yaw, bev=.02); keep(rod('drip', G(-.86, .22, z + .06), G(-.70, .10, z + .14), .016, 'patina', seg=8))
        for k in range(4):
            p = G(-.58 + .385 * k + rng.uniform(-.06, .06), rng.uniform(-.08, .08), z + .08)
            if rng.random() < .78 * grow: fern_at(p, rng.uniform(.34, .56), rng)
            elif rng.random() < .6: prop(('papaya', 'melon', 'mango')[(i + k) % 3], p + Ua * .03, None, .8 if (i + k) % 3 != 1 else .62, 75 if (i + k) % 3 == 0 else 20)
        if grow > .6 and rng.random() < .8: card(f'ivy{i % 2}', G(rng.uniform(-.5, .5), -.31, z + .12), aim(yaw + 90, 0), -Ua, .8, rng.uniform(.5, .75), -aim(yaw, 0) * .05)
        t = z + .62; on = state == 1 and i == 1; keep(rod('tube', G(-.70, 0, t), G(.70, 0, t), .030, 'lamp' if on else 'lamp_dead', seg=10)); part((1.58, .16, .03), G(0, 0, t + .045), 'porcelain', yaw, bev=.01); [part((.03, .06, .07), G(x_, 0, t + .01), 'steel', yaw, bev=.006) for x_ in (-.71, .71)]
        if on: lamp(G(0, -.55, t - .1), PALE, 1.1, 4.5)
    boards(G, yaw, 1.64, .60, [(z, .22) for z in (.32, 1.08, 1.84)] + [(2.48, .08)], 2.5, .78, .26)


def toppled(at, yaw):
    """One of them, pulled over: the soil has run out and grown on."""
    b0 = len(H.parts); g0 = len(growing); c0 = len(cols); k0 = len(info['props']); rack((0, 0, 0), 0, 0, .0); kinds = [q['kind'] for q in info['props'][k0:]]; fallen = [o for o in bpy.data.objects if o.name.startswith('PROP_')][-len(kinds):] if kinds else []; [bpy.data.objects.remove(o) for o in fallen]; del info['props'][k0:]; o = join(H.parts[b0:], 'fallen'); del H.parts[b0:]; keep(place(o, np.array(at, float) + Ua * .285, yaw, 90)); [bpy.data.objects.remove(c) for c in cols[c0:]]; del cols[c0:]; G = turn(at, yaw); col((1.7, 2.5, .8), G(0, 1.25, .4), yaw)
    for x, y, r in ((-.9, 1.5, .34), (.95, .8, .30), (.8, 2.2, .26)): moss_pad(G(x, y, .02), r, 4, .4)
    for x, y, s in ((-1.05, 1.4, .7), (1.1, .9, .6), (.3, 2.75, .55), (0, 1.3, 1.2)): fern_at(G(x, y, .02 if s < 1 else .35), s, rng)


def limb(pts, radii, mat, n=14, ridges=5, deep=.10, turn=.5):
    """One grown piece of wood along a line: a single skin, a little ridged, the ridges winding slowly round it."""
    pts = [np.array(p, float) for p in pts]; m = len(pts) - 1; side = None; frames = []
    for i in range(m + 1):
        d = unit(pts[min(i + 1, m)] - pts[max(i - 1, 0)]); side = unit(np.cross(d, [0, 1, .1])) if side is None else unit(side - d * (side @ d)); frames.append((side, np.cross(d, side)))
    run = [0.0]; [run.append(run[-1] + np.linalg.norm(q - p)) for p, q in zip(pts, pts[1:])]
    def fn(u, v): j = int(round(v * m)); a = 2 * math.pi * u; r = radii[j] * (1 + deep * math.sin(ridges * a + turn * j) + deep * .5 * math.sin(2 * a + j)); return pts[j] + frames[j][0] * math.cos(a) * r + frames[j][1] * math.sin(a) * r, (u * .8, run[j])
    o = grid('limb', fn, n, m, mat, smooth=True); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); out = []
    for f in bm.faces:
        c = ROT.T @ np.array(f.calc_center_median()); k = min(pts, key=lambda p: np.linalg.norm(p - c)); out += [f] if (ROT.T @ np.array(f.normal)) @ (c - k) < 0 else []
    bmesh.ops.reverse_faces(bm, faces=out); bm.to_mesh(me); bm.free(); return keep(o)


def little_tree(at):
    """The only tree any of them has sat under."""
    a = np.array(at, float); keep(lathe('ring', [(.92, 0), (.98, .03), (.98, .36), (1.02, .40), (1.02, .47), (.80, .47), (.78, .36)], a, Ua, 'limestone_plain', 40, 32)); keep(lathe('soil', [(.79, .30), (.79, .40), (.5, .45), (.1, .48)], a, Ua, 'moss', 28, 32)); col((1.45, 1.45, .5), a + Ua * .25); col((1.45, 1.45, .5), a + Ua * .25, 45)
    pts = [a + np.array(p) for p in ((0, 0, .40), (.05, .02, .85), (-.03, .08, 1.25), (.06, .05, 1.62))]; way = [2 * pts[0] - pts[1] + Ua * .08, *pts, 2 * pts[3] - pts[2]]; fine = []
    for i in range(3):                     # bent like something that grew, not like pipes put together
        p0, p1, p2, p3 = way[i:i + 4]; fine += [.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3) for t in (0, .2, .4, .6, .8)]
    fine.append(pts[3]); wide = [.088 * (1 - .42 * i / 15) + .10 * math.exp(-i / 1.15) for i in range(16)]; limb(fine, wide, 'leather')
    for i in range(6):                     # the roots run out over the soil and down into it
        y_ = 60 * i + (17, -12, 9, -20, 14, -6)[i]; l = (.34, .24, .40, .28, .36, .22)[i]; w_ = aim(y_ + 14, 0); q0, q1, q2, q3 = a + aim(y_, 0) * .07 + Ua * .56, a + aim(y_, 0) * .17 + Ua * .472, a + aim(y_, 0) * .20 + w_ * l * .45 + Ua * .462, a + aim(y_, 0) * .20 + w_ * l + Ua * .36
        bend = lambda t: (1 - t) ** 3 * q0 + 3 * t * (1 - t) ** 2 * q1 + 3 * t * t * (1 - t) * (q2 + Ua * .02) + t ** 3 * q3; limb([bend(t / 7) for t in range(8)], [.060 - .046 * t / 7 for t in range(8)], 'leather', 9, 3, .08)
    top = pts[-1]; col((.24, .24, 1.3), a + Ua * 1.05)
    for i in range(7): rng.uniform(.45, .75)
    def spray(p, d, size): d = unit(d); side_ = unit(np.cross(d, craft.normal(0, 1, 3))); card('leaves', p + d * size * .96, side_, -d, size * 1.05, size, np.cross(side_, d) * craft.uniform(-.05, .05), n=2)
    for i in range(9):           # a round crown: limbs that fork twice, leaves at the ends and along the way
        d = unit(aim(40 * i + craft.uniform(-12, 12), craft.uniform(12, 62))); p0 = pts[2] + (top - pts[2]) * craft.uniform(.35, 1); l = craft.uniform(.34, .50); p1 = p0 + d * l; keep(rod('limb', p0, p1, .024, 'leather', .013, 7))
        for j in range(3):
            e = unit(d + craft.normal(0, .55, 3) + Ua * .25); p2 = p1 + e * craft.uniform(.14, .26); keep(rod('twig', p1 - d * .02, p2, .011, 'leather', .005, 5)); [spray(p2 - e * .05, e + craft.normal(0, .55, 3) + Ua * .15, craft.uniform(.30, .40)) for _ in range(3)]
        spray(p0 + d * l * .6, d + craft.normal(0, .8, 3) + Ua * .3, .30)
    for i in range(7): a_ = craft.uniform(0, 360); p = a + aim(a_, 0) * craft.uniform(.15, .68) + Ua * .452; ly = aim(craft.uniform(0, 360), 0); part((.07, .035, .004), p, 'rag' if i % 3 == 0 else 'leather', craft.uniform(0, 360), craft.uniform(-15, 15), bev=0)
    for i in range(6): fern_at(a + aim(60 * i + 20, 0) * .55 + Ua * .40, .36, rng)


def stool(at, mat='leather'): keep(lathe('st', [(.20, 0), (.20, .02), (.03, .05), (.03, .42), (.17, .44), (.19, .47), (.17, .51), (.04, .52)], at, Ua, mat, 20)); col((.34, .34, .5), np.array(at, float) + Ua * .25, name='COL_wood')
def cup(at): prop('cup', at)


def lockers(at, yaw, n=3, open_=()):
    G = turn(at, yaw)
    for i in range(n):
        x = (i - (n - 1) / 2) * .52; part((.50, .50, 1.86), G(x, 0, 1.0), 'porcelain', yaw, bev=.05); part((.50, .48, .08), G(x, 0, .05), 'steel', yaw, bev=.01)
        for z in (1.55, 1.62, 1.69): part((.26, .02, .025), G(x, -.255, z), 'steel', yaw, bev=.006)
        if i in open_: part((.46, .03, 1.66), G(x - .22, -.46, 1.0), 'porcelain', yaw + 78, bev=.012); part((.42, .03, 1.62), G(x, -.25, 1.0), 'pupil', yaw, bev=0)
        if i in open_: col((.10, .48, 1.66), G(x - .22, -.46, 1.0), yaw - 12, name='COL_metal')
        keep(rod('h', G(x + .17, -.285, .98), G(x + .17, -.285, 1.12), .016, 'patina', seg=8))
    col((n * .52, .52, 1.95), G(0, 0, .97), yaw, name='COL_metal')


def crate(at, yaw, s=.7, h=.55): part((s, s * .8, h), np.array(at) + Ua * h / 2, 'rust', yaw, bev=.03, density=32); [part((s + .03, s * .8 + .03, .07), np.array(at) + Ua * z, 'steel_rust', yaw, bev=.015) for z in (.08, h - .07)]; col((s, s * .8, h), np.array(at) + Ua * h / 2, yaw, name='COL_metal')


def box_of(c, yaw, i):
    """A packing box: body, lid with an overhang, paper label on the front."""
    h = (.17, .21, .24)[i % 3]; part((.235, .32, h), c + Ua * h / 2, 'carton', yaw, bev=.008); part((.25, .335, .05), c + Ua * (h - .01), 'carton', yaw + .8, bev=.008); part((.11, .008, .07), c - aim(yaw, 0) * .1605 + Ua * (h * .40), 'paper', yaw, bev=0)


def shelf(at, yaw, full=.8):
    G = turn(at, yaw)
    for x in (-.85, .85):
        for y in (-.2, .2): part((.05, .05, 2.0), G(x, y, 1.0), 'steel', yaw, bev=.01)
    for z in (.25, .85, 1.45, 1.98):
        part((1.8, .48, .04), G(0, 0, z), 'steel_rust', yaw, bev=.01)
        for i in range(6):
            if z < 1.9 and rng.random() < full:
                c = G(-.72 + .29 * i + rng.uniform(-.03, .03), rng.uniform(-.08, .08), z + .02); k = rng.integers(3)
                if k == 0: prop(('jar', 'flask', 'bottle', 'amber', 'jar')[(i + int(z * 2)) % 5], c)
                elif k == 1: box_of(c, yaw + rng.uniform(-9, 9), i)
                else: prop('tin', c)
            elif z < 1.9 and craft.random() < .7:      # what nobody needed
                c = G(-.72 + .29 * i, 0, z + .02); k = craft.integers(4)
                if k < 2: box_of(c, yaw + craft.uniform(-6, 6), i + 1)
                elif k == 2: [keep(lathe('paint', [(.068, 0), (.072, .006), (.072, .15), (.066, .156), (.066, .150), (.01, .150)], c + aim(yaw + 90, 0) * x_ + aim(yaw, 0) * craft.uniform(-.1, .1), Ua, ('paint_mint', 'paint_red', 'paint_cream')[craft.integers(3)], 16)) for x_ in (-.075, .085)]
                else: keep(lathe('spool', [(.11, 0), (.11, .016), (.045, .018), (.085, .03), (.088, .13), (.045, .142), (.11, .144), (.11, .16), (.012, .16)], c, Ua, 'rust' if craft.random() < .5 else 'brass', 18))
    boards(G, yaw, 1.8, .5, [(z, .05) for z in (.25, .85, 1.45, 1.98)], 2.0, .85, .2)


def wall_lamp(at, yaw, lit='lamp', light=True, power=1.5, reach=6.5, kind='', tube='', colour=COOL):
    """Frosted tube in a patina cage. yaw points into the wall."""
    p = np.array(at, float); o = aim(yaw, 0); t = aim(yaw + 90, 0); part((.20, .24, .09), p - Ua * .38 - o * .12, 'patina', yaw, bev=.02); part((.24, .28, .09), p + Ua * .40 - o * .12, 'patina', yaw, bev=.03); c = p - o * .15
    k = rod('tube', c - Ua * .33, c + Ua * .35, .07, lit, seg=12)
    if tube: k.name = tube; H.pieces.append(k)
    else: keep(k)
    for s in (-1, 1): keep(rod('bar', c - o * .09 + t * s * .085 - Ua * .35, c - o * .09 + t * s * .085 + Ua * .37, .012, 'steel', seg=6))
    if light: lamp(c - o * .75, colour, power, reach, kind, tube)


def pendant(at, drop, power=1.6, reach=6, lit=True, up=None):
    """Hanging enamel shade over a warm bulb."""
    a = np.array(at, float)
    if up is not None: keep(lathe('rose', [(.02, -.075), (.05, -.06), (.095, -.02), (.11, .0), (.11, .10)], a + Ua * up, Ua, 'brass', 16))      # a cap where the cord goes into the ceiling
    keep(rod('w', a + Ua * .8, a - Ua * drop, .012, 'pupil', seg=6)); keep(lathe('socket', [(.036, -.11), (.036, .03), (.020, .07)], a - Ua * drop, Ua, 'brass', 10)); b = a - Ua * drop; keep(lathe('shade', [(.03, .05), (.08, .02), (.13, -.06), (.30, -.20), (.34, -.24), (.32, -.245), (.12, -.10), (.04, -.04)], b, Ua, 'porcelain', 24)); keep(ball('bulb', b - Ua * .17, .075, 'lamp_warm' if lit else 'lamp_dead', seg=14))
    if lit: lamp(b - Ua * .45, WARM, power, reach)


def run_pipe(p, q, r, mat, joints=2):
    p, q = np.array(p, float), np.array(q, float); keep(rod('pipe', p, q, r, mat, seg=12, density=32)); d = unit(q - p); L = np.linalg.norm(q - p)
    for i in range(joints): keep(lathe('j', [(r, 0), (r + .04, .01), (r + .04, .08), (r, .09)], p + d * L * (i + .5) / joints, d, 'steel', 12, 32))


def handrail(pts, s, arches, gap=.24, r=.030):
    """A rail along a wall on the side s, in lengths from arch to arch. Each length turns back into the wall at both ends, as real ones do, and sits on brackets."""
    ys = [p[1] for p in pts]; at = lambda y: np.array([pts[0][0], y, np.interp(y, ys, [p[2] for p in pts])]); cuts = [ys[0] - gap + .02, *[a for a in arches if ys[0] + .5 < a < ys[-1] - .5], ys[-1] + gap - .02]
    for a, b in zip(cuts, cuts[1:]):
        y0, y1 = a + gap, b - gap; way = [at(y0), *[p for p in pts if y0 + .1 < p[1] < y1 - .1], at(y1)]
        if y1 - y0 < .5: continue
        for p, q in zip(way, way[1:]): keep(rod('rail', p, q, r, 'patina', seg=10)); keep(ball('el', q, r * 1.04, 'patina', seg=10))
        keep(ball('el', way[0], r * 1.04, 'patina', seg=10)); [keep(rod('rail', e, e + Xa * s * .16, r, 'patina', seg=10)) for e in (way[0], way[-1])]; [keep(lathe('pl', [(.062, 0), (.062, .03), (.03, .035)], e + Xa * s * .115, Xa * -s, 'steel_rust', 12)) for e in (way[0], way[-1])]
        for k in (.33, .67): m = at(y0 + (y1 - y0) * k); keep(rod('br', m - Ua * r, m - Ua * .09, .010, 'steel_rust', seg=6)); keep(rod('br', m - Ua * .085, m + [s * .14, 0, -.085], .012, 'steel_rust', seg=6)); keep(lathe('pl', [(.040, 0), (.040, .02)], m + [s * .115, 0, -.085], Xa * -s, 'steel_rust', 10))


def vaulting():
    """Every vault and dome built so far, as one surface to look for a ceiling with."""
    V, F = [], []
    for o in H.parts:
        if o.name.split('.')[0] in ('v', 'dome', 'core', 'cell'): b = len(V); V += [v.co for v in o.data.vertices]; F += [[i + b for i in f.vertices] for f in o.data.polygons]
    tree_ = BVHTree.FromPolygons(V, F) if F else None
    def meet(a, b):
        """Where the way from a to b first meets it, or None."""
        if tree_ is None: return None
        a, b = np.array(a, float), np.array(b, float); d = b - a; hit = tree_.ray_cast(Vector(ROT @ a), Vector(ROT @ unit(d)), float(np.linalg.norm(d)))[0]; return None if hit is None else ROT.T @ np.array(hit)
    return meet


def roots(at, L, n=5, spread=.35, up=.5, over=None, rim=None):
    """Roots that have found the joint in the vault: brown, thin as a finger, never straight, with finer ones branching off.
    Each one comes out of its own hole in the stone, and nothing branches before that."""
    meet = vaulting(); lump = np.random.default_rng(int(abs(at[0] * 131 + at[1] * 17)) + n)
    def wander(p, d, l, r, k):
        way = []
        for j in range(k): d = unit(d + craft.normal(0, .26, 3) * [1, 1, .25] + Ua * -.10); q = p + d * l / k; r1 = r * (1 - .72 * (j + 1) / k); way.append((p, q + d * .008, max(r * (1 - .72 * j / k), .004), max(r1, .003), d, q, r1)); p = q
        return way
    def grown(way): [keep(rod('root', p, q, a, 'leather', b, 6, density=32)) for p, q, a, b, *_ in way]
    for _ in range(n):
        q = np.array(at, float) + [rng.normal(0, spread), rng.normal(0, spread), 0]; d = np.array([rng.normal(0, .10), rng.normal(0, .10), -1]); l = L * rng.uniform(.45, 1); rng.normal(0, .25); rng.normal(0, .25)
        if over is not None: q[1] = over[int(np.argmin([abs(y - q[1]) for y in over]))]      # only where there is something to hang from
        if rim is not None: w_ = (q - at) * [1, 1, 0]; q = at + unit(w_ if np.linalg.norm(w_) > .01 else Xa) * rim      # around a cap, never through it
        top = q + Ua * up; roof = meet(q - Ua, q + Ua * 3)
        if roof is not None and roof[2] > top[2] - .10: top = roof + Ua * .12
        way = wander(top, d, l + up, craft.uniform(.016, .030), 7); out = next(((i, h) for i in range(6, -1, -1) for h in [meet(way[i][5], way[i][0])] if h is not None), None)
        free = over is not None and out is None          # over the beams of a broken ceiling; any other that never breaks through stays in the stone
        if out or free: grown(way)
        for i, (_, _, _, _, d_, p, r) in list(enumerate(way))[2:6]:
            if craft.random() < .6:
                side = wander(p, unit(d_ + craft.normal(0, .7, 3) * [1, 1, .2]), l * craft.uniform(.15, .35), r * .6, 3)
                if free or out and i >= out[0]: grown(side)
        # the hole it came through: earth and broken mortar pushed out around it
        if out is None: continue
        for k in range(5): w_ = lump.uniform(.07, .15); a_ = k * 1.257 + lump.uniform(0, .6); part((w_, w_ * lump.uniform(.6, 1), w_ * .7), out[1] + [cos(a_) * .055, sin(a_) * .055, lump.uniform(-.01, .03)], ('wall_core', 'wall_core', 'limestone_plain')[k % 3], lump.uniform(0, 360), lump.normal(0, 25), lump.normal(0, 25), .022)


def console_(k, top):
    """Two iron brackets under a punch clock and the pipe its wire comes through, from above."""
    for s in (-1, 1):
        x = s * .23; part((.055, .035, .36), k + [x, -.006, .755], 'steel_rust', bev=.006); part((.055, .27, .035), k + [x, -.135, .910], 'steel_rust', bev=.006); keep(rod('brace', k + [x, -.25, .90], k + [x, -.02, .62], .014, 'steel_rust', seg=6)); [keep(lathe('bolt', [(.014, 0), (.014, .010), (.009, .013)], k + [x, -.022, z_], -Fa, 'steel_rust', 6)) for z_ in (.66, .82)]
    keep(rod('pipe', k + [.16, -.045, 2.20], k + [.16, -.045, top], .018, 'steel_rust', seg=8)); [part((.09, .03, .025), k + [.16, -.02, z_], 'steel_rust', bev=.004) for z_ in np.arange(2.5, top, .6)]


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
CR, CC = 4.9, (-14.7, -53.95)                # the round room they live in: apothem and centre
def home():
    """Twenty-four years of people: beds, books, a school, a garden, and the sky as they remember it painted over it all."""
    cx, cy = CC; c = np.array([cx, cy]); R0 = CR / cos(math.pi / 8); corner = [c + R0 * np.array([sin(rad(22.5 + 45 * i)), cos(rad(22.5 + 45 * i))]) for i in range(8)]; hs = 3.0
    for i in range(8):
        p, q = corner[i - 1], corner[i]; L = np.linalg.norm(q - p); wall(p, q, Z, Z + hs, c, [(L / 2 - .8, L / 2 + .8, 2.5)] if i == 2 else (), course=Z + hs - .05, plinth='rail')
        pilaster([*corner[i], Z] - aim(22.5 + 45 * i, 0) * .22, 22.5 + 45 * i, hs, .6, .5)
    def ceiling(u, v, name='d'): a = 22.5 + 360 * u; k = (a - 22.5) % 45 - 22.5; r = CR / cos(rad(k)) * (1 - v) + .75 * v; return np.array([cx, cy, Z + hs]) + aim(a, 0) * r + Ua * 2.0 * math.sin(v * math.pi / 2) ** .9, (u * 4 + .30, v * 4)
    w_ = lambda u, v, k: math.sin(u * 2 * math.pi * k + 5 * v + 1.7 * k); off = lambda u, v: w_(u, v, 3) + w_(u, -1.6 * v, 7) * .8 + math.sin(v * 9 + u * 31) * .5 + .45 * w_(u, 4 * v, 19) + .3 * w_(u, -9 * v, 41) > 1.55
    keep(face_to(grid('dome', ceiling, 224, 34, 'mural', lambda u, v: v < .07 or not off(u, v)), (cx, cy, Z))); left = lambda u, v: v < .07 or not off(u, v); plaster = lambda u, v, d: (ceiling(u, v)[0] + (Ua + aim(22.5 + 360 * u, 0)) * d, 0); reveal(plaster, 224, 34, left, .06, 'limestone_plain'); back = lambda u, v: (plaster(u, v, .06)[0], (u * 30, v * 6)); keep(face_to(grid('dome', back, 224, 34, 'limestone_wall', lambda u, v: any(not left(u + a / 224, v + b / 34) for a in (-1, 0, 1) for b in (-1, 0, 1))), (cx, cy, Z)));      # where the painted plaster came off, the stones behind it
    o = grid('COL_dome', ceiling, 16, 2, 'col'); cols.append(face_to(o, (cx, cy, Z)))
    for i in range(0, 8, 2):                # four thin ribs, so the painting has room, and an iron ring under a drain that lets a little day through
        pts = [ceiling((i * 45) / 360, v / 8)[0] - Ua * .06 for v in range(9)]
        for a, b in zip(pts, pts[1:]): d = b - a; L = np.linalg.norm(d); yaw = math.degrees(math.atan2(d[0], d[1])); keep(place(box('rib', (.16, .20, L + .05), (0, 0, 0), 'limestone_trim', bev=.04, density=32, seg=2), (a + b) / 2, yaw, 90 - math.degrees(math.asin(d[2] / L))))
    top = np.array([cx, cy, Z + hs + 2.0]); keep(lathe('ring', [(.66, -.10), (.86, -.12), (.86, .06), (.66, .08)], top, Ua, 'patina', 28, 32)); keep(lathe('shaft', [(.70, 0), (.70, 1.2)], top, Ua, 'wall_core', 20, 32)); flip(H.parts[-1])
    for x in (-.4, -.13, .13, .4): keep(rod('grate', top + np.array([x, -.62, .02]), top + np.array([x, .62, .02]), .03, 'rust', seg=8))
    keep(rod('sky', top + Ua * 1.15, top + Ua * 1.19, .68, 'lamp', seg=20)); lamp(top - Ua * .5, PALE, 1.7, 7, 'shaft')
    disc = lambda u, v: (P3(cx, cy) + aim(u * 360, 0) * (R0 * v + .001), (sin(u * 2 * math.pi) * R0 * v, cos(u * 2 * math.pi) * R0 * v)); keep(face_to(grid('f', disc, 32, 6, 'flagstone'), P3(cx, cy, 50))); col((10, 10, .6), P3(cx, cy, -.3))
    at = lambda k, d=0.0, s=0.0, z=0.0: P3(cx, cy, z) + aim(k, 0) * (CR - d) + aim(k + 90, 0) * s       # wall at angle k, metres out from it, metres along it
    little_tree(P3(cx, cy))
    # north and north-west: books, more than anyone outside still has
    bookcase(at(0, 0, -.82), 0, 1.5); bookcase(at(0, 0, .82), 0, 1.5); bookcase(at(315, 0, .75), 315, 1.5, full=.8)
    for k, p in enumerate((at(315, .55, -.80), at(0, .75, 1.35))):
        for i in range(4 + k): part((.24 + .02 * (i % 3), .18, .05), p + Ua * (.03 + .052 * i), CLOTH[(i + k) % 7], 20 * i + 50 * k, bev=.008)
    # beds
    bunks(at(45), 45); bunks(at(225), 225); part((1.5, .9, .02), at(45, 1.6, 0, .012), 'quilt', 45, bev=.008); part((1.5, .9, .02), at(225, 1.6, 0, .012), 'quilt', 229, bev=.008)
    for k, s_, z, cut in ((45, .1, 1.05, 0), (45, .46, 1.12, 1), (225, -.2, 1.10, 2), (225, .25, 2.28, 0), (45, -.35, 2.36, 2)): keep(flat('drawings', at(k, .014, s_, z), -aim(k, 0), .46, .46, (cut / 3, (cut + 1) / 3)))
    # south: the school. A board, a desk, and the bolt they kept as a paperweight
    part((3.16, .05, 1.66), at(180, .05, 0, 1.72), 'leather', 180, bev=.02); keep(flat('chalkboard', at(180, .085, 0, 1.72), (0, 1, 0), 3.0, 1.5)); part((3.0, .09, .05), at(180, .10, 0, .93), 'leather', 180, bev=.015); [part((.07, .02, .02), at(180, .13, x, .965), 'eyewhite', 180 + 20 * x, bev=.004) for x in (-.5, .1, .7)]
    e = at(180, 1.05); part((1.5, .62, .06), e + Ua * .76, 'leather', 180, bev=.02); [part((.10, .52, .73), e + Xa * x + Ua * .365, 'leather', 180, bev=.02) for x in (-.62, .62)]; part((1.14, .04, .40), e + [0, .24, .54], 'leather', 180, bev=.01); col((1.5, .62, .8), e + Ua * .4, name='COL_wood'); books(turn(e + Xa * .1, 180), -.55, -.15, 0, .79, 180, .24, 1); cup(e + [.50, -.1, .79])
    city_bolt('CityBolt_home', e + [.02, .06, .79]); spot('bolt', e, 180, name='CityBolt_home'); lamp(e + Ua * 1.5 + [0, .5, 0], WARM, .55, 2.8)
    for x, y in ((-1.15, 1.2), (-.30, 1.35), (.95, 1.25)): stool(at(180, 1.0) + [x, y, 0], 'plaster_sea' if x < 0 else 'rag')
    # west: the door to the inner rooms, where the others are. It stays shut, but there is light behind it
    d = at(270); part((.12, 2.14, 2.60), d + [.02, 0, 1.30], 'limestone_trim', bev=.05, density=32)
    for s in (-1, 1):
        part((.12, .88, 2.34), d + [.09, s * .46, 1.18], 'patina', bev=.03); part((.05, .44, .62), d + [.145, s * .46, 1.66], 'lamp_warm', bev=.02); part((.08, .05, .66), d + [.16, s * .46, 1.66], 'steel', bev=.01); part((.08, .50, .05), d + [.16, s * .46, 1.66], 'steel', bev=.01)
        for z in (.42, .95): part((.05, .64, .40), d + [.15, s * .46, z], 'patina', bev=.03)
        keep(ball('knob', d + [.21, s * .10, 1.12], .042, 'steel', seg=12))
    part((.06, 1.7, .03), d + [.10, 0, .012], 'lamp_warm', bev=0); part((.30, 2.3, .16), d + [.10, 0, 2.66], 'limestone_trim', bev=.05, density=32); lamp(d + [.9, 0, 1.6], WARM, .8, 4.2); col((.3, 2.0, 2.6), d + [.05, 0, 1.3])
    for s in (-1, 1):                       # coats and boots beside it: whole families
        part((.03, .66, .10), d + [.03, s * 1.41, 1.72], 'oak', bev=.008)
        for i in range(2):
            y = s * (1.28 + .26 * i); keep(rod('hook', d + [.04, y, 1.72], d + [.11, y, 1.745], .010, 'steel', seg=6)); m, L_ = ('plaster_sea', 'rag', 'hero_canvas', 'leather')[i + (s > 0) * 2], .92 - .22 * i; w_ = .17 - .03 * i
            body_ = [(.045, 0), (w_ * .62, -.045), (w_, -.10), (w_ * .84, -.30), (w_ * .92, -L_ * .7), (w_ * 1.12, -L_), (w_ * .4, -L_ - .02)]; keep(place(H.slab(body_ + [(-x, z) for x, z in body_[::-1]], -.035, .035, m, .016), d + [.10, y, 1.70], 90)); [keep(rod('sleeve', d + [.11, y + e * (w_ - .035), 1.585], d + [.125, y + e * (w_ + .012), 1.585 - L_ * .56], .042, m, .034, 10)) for e in (-1, 1)]; keep(rod('collar', d + [.125, y - .055, 1.68], d + [.125, y + .055, 1.68], .022, m, seg=8)); [keep(ball('button', d + [.140, y + .01, 1.52 - .13 * k], .011, 'brass', seg=6)) for k in range(3)]
            for q in (-.058, .058): a_ = rng.uniform(-9, 9); part((.20, .085, .07), d + [.20, y + q, .045], 'leather', a_, bev=.025); keep(rod('boot', d + [.145, y + q, .05], d + [.135, y + q, .30], .044, 'leather', .050, 10)); part((.215, .092, .02), d + [.20, y + q, .010], 'pupil', a_, bev=.004)
    # south-east: the bench where they built a radio out of whatever the lab had
    console(at(135, .55), 135); G = turn(at(135, .55), 135); part((.42, .30, .30), G(-.62, -.05, 1.06), 'leather', 135, bev=.05); keep(rod('mast', G(.8, .25, .9), G(.8, .25, 2.3), .016, 'steel', seg=8)); [keep(rod('arm', G(.8 - .28 + .05 * i, .25, 1.75 + .17 * i), G(.8 + .28 - .05 * i, .25, 1.75 + .17 * i), .010, 'patina', seg=6)) for i in range(4)]
    for i in range(3): keep(lathe('valve', [(.03, 0), (.032, .03), (.028, .05), (.030, .11), (.012, .14)], G(-.15 + .12 * i, -.22, .92), Ua, 'glass', 12))
    stool(G(.1, -.85, 0))
    # the table they all ate at
    t = P3(cx + 2.35, cy + 1.95); keep(lathe('tab', [(.30, 0), (.30, .03), (.05, .07), (.05, .70), (.20, .73), (.68, .735), (.70, .75), (.70, .78), (.05, .785)], t, Ua, 'leather', 32)); [col((1.1, 1.1, .8), t + Ua * .4, a, name='COL_wood') for a in (0, 45)]
    for i, a in enumerate((20, 95, 160, 300)): stool(t + aim(a, 0) * 1.02, ('leather', 'rag', 'plaster_sea', 'leather')[i])
    for a in (40, 120, 200, 275, 330): cup(t + aim(a, 0) * .46 + Ua * .785)
    prop('teapot', t + [.20, .12, .785], 200); prop('plate', t + [-.20, .20, .785]); heaped(t + [-.20, .20, .795], 'mango', 4, .062)
    note(t + [-.08, -.10, .785], 40, "We drew lots, and you still asked to go. Take the wrench. Once that bolt is out the hatch won't shut again, so we'll be in the inner rooms with the door barred. Get the antenna up. Then tell us what color it really is.", 'All of us')
    pendant(P3(cx + 2.35, cy + 1.95, 3.9), 1.5, 1.15, 5.5, up=.44); pendant(P3(cx - 2.9, cy - 1.7, 3.8), 1.3, lit=False, up=.42)
    bulbs = [P3(cx, cy, 2.95) + aim(a, 0) * (CR - .25) for a in (292, 337, 22.5, 67.5)]
    for a, b in zip(bulbs, bulbs[1:]):      # a string of bulbs over beds and books
        f = lambda u: a + (b - a) * u - Ua * .45 * 4 * u * (1 - u); [keep(rod('w', f(i / 8), f((i + 1) / 8), .010, 'pupil', seg=5, cap=.2)) for i in range(8)]; [keep(ball('b', f(u) - Ua * .05, .035, 'lamp_warm' if rng.random() < .4 else 'lamp_dead', seg=10)) for u in (.2, .4, .6, .8)]
    lamp(P3(cx, cy, 2.2) + aim(0, 0) * 3.1, WARM, .5, 4.5)
    # twenty-four years of damp and roots, kept at bay with whatever was there
    patch(cx - 3.6, cx + 3.6, cy - 3.6, cy + 3.6, 13, .45, (.9, 1.7)); [fern_at(at(a, .5, s_), g, rng) for a, s_, g in ((90, -1.80, .6), (90, 1.85, .55), (270, -1.9, .6), (135, 1.5, .6), (315, -1.5, .5), (180, 1.8, .5))]
    for i in range(8):
        wall_marks(corner[i - 1], corner[i], -aim(45 * i, 0), Z + .2, Z + 2.9, 3, .5)
    for a in (22.5, 112, 200, 292): roots(at(a, .45, 0, 3.7), 2.6, 5, .28); [card(f'ivy{j % 2}', at(a, .30, rng.normal(0, .35), 3.35), aim(a + 90, 0), -Ua, 1.1, rng.uniform(1.1, 2.4), -aim(a, 0) * .15) for j in range(3)]
    roots(top - Ua * .1, 1.3, 9, .5, rim=.95)
    for k, s_, d_ in ((112, -.2, 1.5), (247, .2, 1.3)):      # buckets under the drips
        prop('bucket', at(k, d_, s_))
    for s_ in (-1, 1): prop('pot', at(90, .42, s_ * 1.25))          # seedlings on both sides of the door, and what the garden still gives
    filled(at(292, .95), 292, 'papaya', 4); prop('vase', at(0, .54, 0))
    part((.42, .14, .56), at(135, .068, -1.35, 1.75), 'steel_rust', 135, bev=.02); a, b = at(135, .10, -1.35, 1.5), at(135, .5, -1.1, .95); pts = [a + (b - a) * (i / 6) + Ua * .12 * math.sin(i) for i in range(7)]; [keep(rod('torn', p, q, .016, 'pupil', seg=6)) for p, q in zip(pts, pts[1:])]; lamp(b, [1, .74, .42], 0, 4, 'spark')
    spot('wake', P3(cx - 1.0, cy - 1.75), 72)
    finish('Home', (cx - 5, cy - 5, Z - 1), (cx + 4.9, cy + 5, Z + 7))


def flip(o): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o


def hatch(at, yaw, name='Hatch'):
    """Steel bulkhead with one big bolt in its middle. Pull the bolt and the plate comes away."""
    before = len(H.parts); G = turn(at, yaw); f_ = arc(.92, 1.02); edge_ = lambda k: [(f_(u)[0] * k, 1.93 + f_(u)[1] * k) for u in np.linspace(1, -1, 19) if abs(u) > 1e-9] if k else []; top_ = [(x, z) for x, z in edge_(1)]; keep(place(H.slab([(-.92, 0), (.92, 0)] + top_, -.07, .07, 'steel_rust', .02, 32), at, yaw))
    for z in (.16, .85, 2.18): part((1.50, .18, .12), G(0, 0, z), 'steel', yaw, bev=.02)
    for s in (-1, 1): part((.13, .20, 1.95), G(s * .70, 0, .975), 'steel', yaw, bev=.02)
    ring_ = [G(x, 0, z) for x, z in [(f_(u)[0] * .78, 1.93 + f_(u)[1] * .80) for u in np.linspace(.999, -.999, 12)]]; [block(a_, b_, aim(yaw, 0), (.13, .20), 'steel', .02) for a_, b_ in zip(ring_, ring_[1:])]
    for s in (-1, 1):
        for z in (.30, .85, 1.4, 1.9): keep(lathe('rv', [(.045, 0), (.045, .03), (.03, .045)], G(s * .70, -.10, z), -aim(yaw, 0), 'patina', 8))
    keep(lathe('boss', [(.34, 0), (.34, .05), (.28, .09), (.20, .10)], G(0, -.06, 1.52), -aim(yaw, 0), 'patina', 28)); keep(lathe('nut', [(.125, 0), (.125, .09), (.10, .11)], G(0, -.14, 1.52), -aim(yaw, 0), 'steel', 6)); return loose(name, before)


def corridor():
    x0, x1, y = CC[0] + CR + 1.0, -6.0, CC[1]; hs = 2.5
    for s in (-1, 1): col((x1 - x0, .5, 4), P3((x0 + x1) / 2, y + s * 1.75, 2)); stone((x1 - x0, .14, .34), P3((x0 + x1) / 2, y + s * 1.46, .17), cut=3)
    tunnel((x0, y), (x1, y), 1.5, 1.7, 1.75, ribs=(.2, 1.9), rib=.22, z=Z); floor(x0 - 1.0, x1 + 1.0, y - 1.5, y + 1.5)
    wall((x0, y - 1.5), (x0, y + 1.5), Z, Z + 3.6, (0, y), [(.7, 2.3, 2.5)], plinth=False, reveal=False); hatch(P3(x0 - .55, y), 90)
    wall((x1, y - 1.5), (x1, y + 1.5), Z, Z + 3.6, (-20, y), [(.5, 2.5, 2.55)], plinth=False, reveal=False)
    for h, r, m in ((1.50, .09, 'patina'), (1.27, .05, 'steel_rust')): run_pipe(P3(x0, y + 1.36, h), P3(x1, y + 1.36, h), r, m)
    run_pipe(P3(x0, y - 1.38, .95), P3(x1, y - 1.38, .95), .05, 'rust'); wall_lamp(P3((x0 + x1) / 2, y - 1.43, 1.68), 180, 'lamp', power=1.2, reach=5, kind='flicker', tube='Tube_corridor')
    wall_marks((x0, y + 1.5), (x1, y + 1.5), (0, -1, 0), Z + .1, Z + 1.7, 3); wall_marks((x0, y - 1.5), (x1, y - 1.5), (0, 1, 0), Z + .1, Z + 1.7, 2); patch(x0, x1, y - 1.1, y + 1.1, 3); fern_at(P3(x0 + .4, y + 1.2), .5, rng); moss_pad(P3(x1 - .5, y - 1.3), .28, 4, .5)
    finish('Corridor', (x0 - 1.1, y - 2, Z - 1), (x1 + 1.1, y + 2, Z + 4))
    spot('hatch', P3(x0 - .55 - 1.47, y), 90, name='Hatch')


GX, GY0, GY1, GH = 5.0, -58.0, -37.0, 3.3
def gallery():
    L = GY1 - GY0; y = CC[1]; c = (0, (GY0 + GY1) / 2); sy = -49.65
    wall((-GX, GY0), (-GX, GY1), Z, Z + GH, c, [(y - 1.0 - GY0, y + 1.0 - GY0, 2.55)], course=Z + GH - .05, plinth='rail'); wall((GX, GY0), (GX, GY1), Z, Z + GH, c, [(sy - .9 - GY0, sy + .9 - GY0, 2.45)], course=Z + GH - .05, plinth='rail')
    wall((-GX, GY0), (GX, GY0), Z, Z + 6.6, c, course=Z + GH - .05, plinth='rail'); wall((-GX, GY1), (GX, GY1), Z, Z + 6.6, c, [(GX - 1.1, GX + 1.1, 2.8)], course=Z + GH - .05, plinth='rail')
    n1 = H._fb(8); hole = lambda u, v: math.hypot((u - .62) * 7.5, (v - .66) * 15) > 1.75 + .9 * (n1(u * 18, v * 26) - .5)
    for x in (-GX - .07, GX + .07): keep(face_to(grid('joint', lambda u, v: (np.array([x, GY0 + L * u, Z + GH - .35 + .75 * v]), (L * u, .75 * v)), 12, 1, 'limestone_wall'), (0, c[1], Z + GH)))      # rubble behind the joint where the vault sits on the wall
    ribs = [1.9 + i * 4.3 for i in range(5)]; shape = vault((0, GY0), (0, GY1), GX, Z + GH, 2.9, [r for i, r in enumerate(ribs) if i != 3], gone=hole); floor(-GX, GX, GY0, GY1)
    core = lambda u, v: shape(.25 + .72 * u, .42 + .48 * v, .02 + .53 * min(1, 7 * min(u, 1 - u), 7 * min(v, 1 - v))); keep(face_in(grid('core', core, 14, 14, 'wall_core'), None, Fa, Xa, np.array([0, GY0, Z + GH]), lambda s: 0))
    for i, r in enumerate(ribs):
        for s in (-1, 1): pilaster([s * GX, GY0 + r, Z], 90 * s, GH)
    # the gardens between the pilasters
    for s, slots in ((-1, ((1, 1), (2, 0))), (1, ((0, 0), (3, 1)))):
        for i, st in slots: rack(P3(s * (GX - .42), GY0 + ribs[i] + 2.15), 90 * s, st)
    toppled(P3(-3.3, GY0 + ribs[3] + .5), 20); bookcase(P3(GX - .02, GY0 + 11.72), 90, 1.4, full=.6)
    for x, y_, w_ in ((3.95, GY0 + 6.25, 90), (-3.95, GY1 - 2.2, -92)):
        G = turn(P3(x, y_), w_); part((1.9, .8, .06), G(0, 0, .86), 'steel_rust', w_, bev=.02); [part((.06, .06, .84), G(a, b, .42), 'steel', w_, bev=.01) for a in (-.85, .85) for b in (-.32, .32)]; part((1.8, .7, .04), G(0, 0, .25), 'steel_rust', w_, bev=.01); part((.44, .36, .30), G(-.55, .08, 1.04), 'porcelain', w_ + 7, bev=.05); dial(G(-.55, -.11, 1.06), -aim(w_ + 7, 0), .08); boards(G, w_, 1.9, .8, ((.86, .06), (.25, .05)), .84, .85, .32, .06); col((.44, .36, .30), G(-.55, .08, 1.04), w_ + 7, name='COL_metal')
        for i in range(5): prop(('flask', 'jar', 'flask', 'amber', 'bottle')[i], G(-.12 + .21 * i, rng.uniform(.0, .24), .89))
        filled(G(.36, 0, .275), w_, 'mango' if x > 0 else 'orange', 9); prop('bucket', G(-.5, .05, .275))
        part((.30, .22, .012), G(.1, -.22, .897), 'rag', w_ + 20, bev=0)
    crate(P3(3.80, GY1 - 3.4), 12, .8, .6); filled(P3(3.80, GY1 - 3.4, .605), 20, 'melon', 2); prop('keg', P3(3.98, GY1 - 4.25)); prop('keg', P3(3.94, GY1 - 4.85)); prop('pot', P3(-4.55, GY0 + 9.44)); prop('pot', P3(-4.5, GY0 + 9.95), scale=.8)
    # a junction box on the vault with its lid gone, the pipe that leads to it, and the two cables torn out of it
    meet = vaulting(); by_ = GY0 + 7.75; ceil = lambda x: meet(P3(x, by_, 1.0), P3(x, by_, 9)) - Ua * .035; bx_ = ceil(-1.95); pipe = [P3(-GX + .03, by_, GH - .02)] + [ceil(x) for x in np.linspace(-GX + .12, -2.05, 9)]; nb = unit(np.cross(Fa, ceil(-1.8) - ceil(-2.1))); nb = -nb if nb[2] > 0 else nb
    for a, b in zip(pipe, pipe[1:]): keep(rod('pipe', a, b, .026, 'steel_rust', seg=8)); keep(ball('el', b, .029, 'steel_rust', seg=8))
    for i in (2, 4, 6, 8): part((.05, .13, .05), pipe[i] + Ua * .012, 'steel_rust', bev=.008)
    keep(lathe('box', [(.03, -.03), (.15, -.03), (.15, .09), (.135, .10), (.125, .09), (.125, .01), (.0, .01)], bx_, nb, 'steel_rust', 20)); hang = P3(bx_[0] + .17, by_, 0) * [1, 1, 0] + Ua * (bx_[2] - .17); keep(lathe('lid', [(0, 0), (.15, 0), (.155, .012), (.15, .024), (0, .024)], hang, unit(np.array([.9, .1, .35])), 'steel_rust', 20)); keep(rod('chain', bx_ + nb * .08 + Xa * .14, hang + Ua * .14, .006, 'steel_rust', seg=6))
    for n_ in range(2):
        last = bx_ + Xa * (.05 - .10 * n_) + Ua * .0; x = last[0]; y_ = last[1]; top_ = last[2]
        for q in [np.array([x + .42 * sin(j * .42) * (1 - n_ * 1.7), y_ + .09 * j * (-1) ** n_, top_ - j * (.30 - .09 * n_)]) for j in range(1, 10)]: keep(rod('cable', last, q, .028, 'pupil', seg=7, cap=.2)); last = q
        if not n_: info['lamps'].append(dict(at=[float(v) for v in last], colour=[1, .74, .42], power=0, reach=5, kind='spark', tube=''))
    # the end wall: a bench of instruments under a big dead clock face
    console(P3(-1.35, GY0 + .55), 180); console(P3(1.0, GY0 + .55), 180, False); keep(lathe('clock', [(.60, 0), (.86, .0), (.86, .10), (.74, .15)], P3(0, GY0 + .02, 4.4), Fa, 'patina', 36)); keep(lathe('face', [(.1, .0), (.72, .0), (.72, .16), (.1, .165)], P3(0, GY0 + .02, 4.4), Fa, 'eyewhite', 36))
    for a, l in ((150, .58), (38, .40)): keep(rod('hand', P3(0, GY0 + .20, 4.4), P3(l * sin(rad(a)), GY0 + .20, 4.4 + l * cos(rad(a))), .018, 'pupil', seg=6))
    # fallen stones and roots under the break in the vault, out of the walking line
    bx, by = 1.9, GY0 + L * .66
    for dx, dy, s, z in ((1.5, .5, .8, 0), (2.0, -.5, .65, 0), (1.35, 1.3, .5, 0), (1.9, .25, .5, .42)): sz = np.array([s, s * .72, s * .62]); stone(sz, P3(bx + dx, by + dy, z + sz[2] / 2 - .04), 'limestone_plain', rng.uniform(0, 180), rng.normal(0, 6), rng.normal(0, 6), .07); col(sz, P3(bx + dx, by + dy, z + sz[2] / 2))
    roots(P3(bx + .2, by, GH + 2.3), 2.0, 9, .6, 1.3); [card(f'ivy{j % 2}', P3(bx + rng.normal(0, .6), by + rng.normal(0, .7), GH + 2.95), aim(rng.uniform(0, 180), 0), -Ua, 1.5, rng.uniform(1.4, 2.6)) for j in range(6)]; lamp(P3(bx, by, 5.0), PALE, 3.0, 9, 'shaft')
    for dx, dy in ((1.0, .9), (2.4, 1.1), (.9, -1.0), (2.5, -1.3)): fern_at(P3(bx + dx, by + dy), rng.uniform(.7, 1.1), rng)
    moss_pad(P3(bx + 1.6, by - .9), .6, 6, .45); moss_pad(P3(bx + .9, by + .4), .4, 5, .45)
    for s in (-1, 1):
        for x_, h, r, m in ((.47, 2.96, .095, 'patina'), (.66, 2.99, .05, 'steel_rust')): run_pipe(P3(s * (GX - x_), GY0, h), P3(s * (GX - x_), GY1, h), r, m, 6)
        for y_ in [GY0 + r_ for r_ in ribs] + [GY0 + r_ + 2.15 for r_ in ribs[:-1]]: part((.74, .045, .05), P3(s * (GX - .36), y_, 2.84), 'steel_rust', bev=.006); [keep(rod('strap', P3(s * (GX - x_), y_, 2.84), P3(s * (GX - x_), y_, h_), .014, 'steel_rust', seg=6)) for x_, h_ in ((.36, 3.0), (.58, 3.0), (.73, 3.0))]; keep(rod('strut', P3(s * (GX - .68), y_, 2.82), P3(s * (GX - (.34 if y_ in [GY0 + r_ for r_ in ribs] else .0)), y_, 2.52), .014, 'steel_rust', seg=6))      # on brackets, in front of the half columns
    for s, r, lit in ((-1, 0, 1), (1, 2, 1), (-1, 3, 0), (1, 4, 1), (-1, 4, 1), (1, 0, 0)): wall_lamp(P3(s * (GX - .33), GY0 + ribs[r], 2.15), 90 * s, 'lamp' if lit else 'lamp_dead', bool(lit), 1.35, 7.5)
    wall_marks((-GX, GY0), (-GX, GY1), (1, 0, 0), Z + .4, Z + 3, 7); wall_marks((GX, GY0), (GX, GY1), (-1, 0, 0), Z + .4, Z + 3, 7); wall_marks((-GX, GY0), (GX, GY0), (0, 1, 0), Z + .5, Z + 3, 3); wall_marks((-GX, GY1), (-1.6, GY1), (0, -1, 0), Z + .5, Z + 3, 2)
    for _ in range(7): s = rng.choice((-1, 1)); fern_at(P3(s * (GX - .35), rng.uniform(GY0 + 1, GY1 - 1)), rng.uniform(.45, .8), rng)
    patch(-3.6, 3.6, GY0 + 1, GY1 - 1, 20, .5, (1.2, 2.3)); patch(2, 4.4, by - 2, by + 2, 4, 0)
    for s in (-1, 1): leaf(P3(s * 1.18, GY1 - .04), s * 78 + 180, 1.1, 3.15, 1.265, s); pass
    note(P3(1.0, GY0 + .50, .92), 180, "The gallery is lost. The polishers came down in the night, and they won't go round you. Hit one until it buckles, pull its bolt, and it stays down. The seedlings are safe with us. Leave the rest to grow.", 'Garden book')
    finish('Gallery', (-GX - 1, GY0 - 1, Z - 1), (GX + 1, GY1 + .5, Z + 7.5))


def store():
    y0, y1, x0, x1 = -52.5, -46.7, GX + 1.0, 11.2; sy = -49.65; m = ((x0 + x1) / 2, (y0 + y1) / 2); hs = 2.5
    wall((x0, y0), (x0, y1), Z, Z + 4, m, [(sy - .9 - y0, sy + .9 - y0, 2.45)], plinth=False, reveal=False); wall((x1, y0), (x1, y1), Z, Z + 4, m); wall((x0, y0), (x1, y0), Z, Z + hs, m, course=Z + hs - .05); wall((x0, y1), (x1, y1), Z, Z + hs, m, course=Z + hs - .05)
    w = (y1 - y0) / 2; vault((x0, m[1]), (x1, m[1]), w, Z + hs, 1.45, (1.2, 4.0), rib=.24); floor(x0 - 1, x1, y0, y1)
    shelf(P3(7.3, y1 - .32), 0); shelf(P3(9.4, y1 - .32), 0, .5); shelf(P3(7.6, y0 + .32), 180, .6); lockers(P3(10.0, y0 + .30), 180, 3, (1,)); crate(P3(x1 - .6, -48.2), 8, .8, .6); crate(P3(x1 - .55, -48.15, .6), 24, .55, .42); crate(P3(x1 - .62, -51.1), -6, .75, .5); filled(P3(x1 - .62, -51.1, .505), 84, 'bottle', 9); prop('keg', P3(8.86, y0 + .36)); prop('keg', P3(6.42, y0 + .42)); filled(P3(x1 - .42, -47.32), 84, 'coconut', 7); filled(P3(x1 - .43, -47.30, .34), 96, 'banana', 4)
    # the find stands on a little pedestal under the only lamp that still works
    p = P3(x1 - .75, -49.7); keep(lathe('ped', [(.34, 0), (.34, .08), (.20, .14), (.17, .80), (.26, .90), (.26, .96), (.05, .97)], p, Ua, 'limestone_plain', 24, 32)); col((.5, .5, .95), p + Ua * .47, name='COL_stone'); wall_lamp(P3(x1 - .02, -49.7, 2.15), 90, 'lamp_warm', power=1.05, reach=5, colour=WARM)
    city_bolt('CityBolt_store', p + Ua * .985); spot('bolt', p, 90, name='CityBolt_store')
    patch(x0 + .3, x1 - 1, y0 + .7, y1 - .7, 9); wall_marks((x1, y0), (x1, y1), (-1, 0, 0), Z + .4, Z + 2.9, 7, .5); wall_marks((x0, y1), (x1, y1), (0, -1, 0), Z + .4, Z + 2.3, 4, .5); roots(P3(x1 - 1.3, y1 - .6, 3.2), 2.2, 6, .3); roots(P3(x1 - .5, y0 + .7, 3.0), 1.8, 5, .3); lamp(P3(x1 - .25, -50.1, 2.0), [1, .74, .42], 0, 4, 'spark'); fern_at(P3(x0 + .35, y0 + .4), .7, rng); moss_pad(P3(x0 + .5, y1 - .5), .35, 4, .4); lamp(P3(x0 + 1.2, -49.6, 2.2), COOL, .55, 4)
    finish('Store', (x0 - 1.1, y0 - 1, Z - 1), (x1 + 1, y1 + 1, Z + 5))


KX, KY0, KY1, KH = 4.1, -36.0, -28.5, 2.55
def canteen():
    """The night shift's canteen. Warm, and worn out like the rest: one lamp is dead, roots come through the vault, a corner has fallen in."""
    c = (0, (KY0 + KY1) / 2); wall((-KX, KY0), (-KX, KY1), Z, Z + KH, c, course=Z + KH - .05, plinth='rail'); wall((KX, KY0), (KX, KY1), Z, Z + KH, c, course=Z + KH - .05, plinth='rail')
    wall((-KX, KY0), (KX, KY0), Z, Z + 4.4, c, [(KX - 1.1, KX + 1.1, 2.8)], plinth='rail', reveal=False); wall((-KX, KY1), (KX, KY1), Z, Z + 4.4, c, [(KX - 1.2, KX + 1.2, 2.7)], plinth='rail'); vault((0, KY0), (0, KY1), KX, Z + KH, 1.6, (.3, 2.6, 4.9, 7.2), rib=.24); floor(-KX, KX, KY0 - 1, KY1 + 1)
    for r in (.3, 2.6, 4.9, 7.2):
        for s in (-1, 1): pilaster([s * KX, KY0 + r, Z], 90 * s, KH, .36, .2)
    # counter with urn, cups and the radio
    part((.60, 2.96, .16), P3(-KX + .58, -32.1, .08), 'pupil', bev=.01); part((.70, 3.06, .78), P3(-KX + .60, -32.1, .53), 'oak', bev=.02)      # a lunch counter: set back at the feet, panels between posts, two bands of steel, a rail for the feet
    fx = -KX + .95
    for i in range(5): part((.03, .50, .58), P3(fx + .008, -33.30 + i * .60, .53), 'paint_mint' if i % 2 else 'paint_cream', bev=.012)
    for i in range(6): part((.05, .07, .74), P3(fx + .012, -33.60 + i * .60, .53), 'steel', bev=.012)
    for z_ in (.19, .88): part((.055, 3.08, .045), P3(fx + .016, -32.1, z_), 'steel', bev=.012)
    keep(rod('foot', P3(fx + .17, -33.58, .20), P3(fx + .17, -30.62, .20), .022, 'brass', seg=10)); [keep(rod('foot', P3(fx - .02, y_, .20), P3(fx + .17, y_, .20), .016, 'brass', seg=8)) for y_ in (-33.45, -32.55, -31.65, -30.75)]
    for y_ in (-33.15, -32.50, -31.85): s_ = P3(-KX + 1.46, y_); keep(lathe('st', [(.19, 0), (.19, .02), (.045, .05), (.04, .62), (.16, .65), (.18, .68), (.17, .73), (.04, .74)], s_, Ua, 'rust' if y_ > -32 else 'leather', 20)); keep(lathe('st', [(.165, .635), (.190, .645), (.190, .675), (.165, .68)], s_, Ua, 'steel', 20)); col((.32, .32, .7), s_ + Ua * .36)
    part((.84, 3.24, .07), P3(-KX + .62, -32.1, .95), 'patina', bev=.03); col((.8, 3.2, 1.0), P3(-KX + .62, -32.1, .5), name='COL_wood'); u = P3(-KX + .55, -32.9, .98); keep(lathe('urn', [(.16, 0), (.19, .02), (.19, .06), (.165, .08), (.175, .42), (.16, .50), (.09, .58), (.03, .60), (.03, .66)], u, Ua, 'steel', 24)); keep(rod('tap', u + [.17, 0, .14], u + [.27, 0, .14], .02, 'patina', seg=8)); keep(rod('tap', u + [.26, 0, .15], u + [.26, 0, .08], .015, 'patina', seg=8))
    for i in range(5): cup(P3(-KX + .62 + rng.uniform(-.12, .12), -32.4 + i * .17, .985))
    prop('plate', P3(-KX + .66, -33.35, .985)); heaped(P3(-KX + .66, -33.35, .995), 'orange', 7, .07); prop('pineapple', P3(-KX + .42, -31.52, .985)); prop('melon', P3(-KX + .74, -30.68, .985), scale=.9); col((.36, .36, .66), u + Ua * .33, name='COL_metal')
    R = P3(-KX + .55, -31.05, .985); part((.30, .56, .36), R + Ua * .18, 'leather', bev=.10); part((.03, .44, .20), R + [.145, 0, .19], 'rag', bev=.02); dial(R + [.155, .15, .07], Xa, .035); keep(ball('rl', R + [.155, -.17, .07], .018, 'lamp_warm', seg=10)); spot('radio', R + Ua * .3, 0); col((.30, .56, .36), R + Ua * .18, name='COL_wood')
    for z in (1.7,): part((.34, 2.6, .05), P3(-KX + .22, -32.1, z), 'steel', bev=.015); [prop(('jar', 'bottle', 'amber', 'jar', 'flask')[i * 3 % 5], P3(-KX + .24, -33.2 + i * .27, z + .026)) for i in range(9)]; col((.34, 2.6, .05), P3(-KX + .22, -32.1, z), name='COL_metal')
    # two round tables with stools
    for x, y, n in ((1.9, -33.6, 3), (2.1, -30.6, 2)):
        t = P3(x, y); keep(lathe('tab', [(.30, 0), (.30, .03), (.05, .07), (.05, .70), (.20, .73), (.58, .735), (.60, .75), (.60, .78), (.05, .785)], t, Ua, 'porcelain', 32)); keep(lathe('rim', [(.59, .73), (.625, .74), (.625, .775), (.59, .785)], t, Ua, 'patina', 32)); [col((.92, .92, .8), t + Ua * .4, a_, name='COL_wood') for a_ in (0, 45)]
        for i in range(n): s = t + aim(40 + i * (300 / n) + rng.uniform(-10, 10), 0) * .98; keep(lathe('st', [(.20, 0), (.20, .02), (.03, .05), (.03, .42), (.17, .44), (.19, .47), (.17, .51), (.04, .52)], s, Ua, 'leather' if i else 'rust', 20)); col((.34, .34, .5), s + Ua * .25)
        cup(t + [.3, .22, .785]); cup(t + [-.32, .18, .785]); part((.26, .19, .012), t + [-.15, -.12, .792], 'rag', 25, bev=0)
        if n == 2: prop('plate', t + [.10, -.14, .785]); prop('banana', t + [.10, -.14, .80], 30); prop('bottle', t + [-.06, .30, .785])
    lockers(P3(KX - .28, -35.2), 90, 2); filled(P3(KX - .42, -31.95), 90, 'bottle', 11); prop('keg', P3(-KX + .42, -34.25)); prop('keg', P3(-KX + .46, -34.88)); prop('bucket', P3(-2.55, KY0 + .5))
    # the punch clock, where you clock in
    k = P3(1.95, KY1 - .03); console_(k, 3.98); col((.70, .33, 1.35), k + [0, -.14, 1.45], name='COL_metal'); col((.52, .12, 1.1), k + [.72, -.05, 1.5], name='COL_metal'); part((.62, .28, .95), k + [0, -.13, 1.45], 'porcelain', bev=.07); part((.70, .33, .09), k + [0, -.14, .97], 'patina', bev=.03); keep(lathe('cf', [(.20, 0), (.31, 0), (.31, .17), (.27, .21)], k + [0, -.14, 2.08], -Fa, 'patina', 32)); keep(lathe('cf', [(.05, .05), (.255, .05), (.255, .218), (.05, .222)], k + [0, -.14, 2.08], -Fa, 'eyewhite', 32))
    for a, l in ((300, .13), (60, .20)): keep(rod('hand', k + [0, -.372, 2.08], k + [-l * sin(rad(a)), -.372, 2.08 + l * cos(rad(a))], .010, 'pupil', seg=6))
    part((.26, .05, .05), k + [0, -.27, 1.62], 'pupil', bev=.01); part((.14, .16, .09), k + [.20, -.30, 1.35], 'rust', bev=.03); keep(ball('gl', k + [-.21, -.275, 1.75], .028, 'lamp_warm', seg=12)); part((.13, .012, .24), k + [0, -.285, 1.70], 'eyewhite', bev=0)
    for s in (1,):                          # the cards hang on the free side, not in the arch
        part((.52, .09, 1.1), k + [s * .72, -.05, 1.5], 'steel', bev=.02)
        for i in range(4):
            for j in range(3): part((.11, .04, .17), k + [s * .72 + (j - 1) * .15, -.10, 1.12 + i * .25], 'eyewhite' if rng.random() < .8 else 'rag', roll=rng.uniform(-3, 3), bev=0)
    spot('clock', k + [0, -1.15, 0], 0, name='Canteen')
    pendant(P3(-1.9, -32.1, KH + 1.25), .95, 1.25, 5.5, up=.12); pendant(P3(1.9, -33.6, KH + 1.25), 1.0, lit=False, up=.12); pendant(P3(1.9, -30.2, KH + 1.25), 1.0, 1.25, 5.5, up=.12); note(P3(1.9, -33.72, .785), 0, 'Stair 2 is open again. New steps, swept, all in one night. Whoever did it left no name in the book, and nobody here put in the order.', 'Canteen book')
    fern_at(P3(KX - .35, -29.0), .6, rng); wall_marks((KX, KY0), (KX, KY1), (-1, 0, 0), Z + .3, Z + 2.5, 7, .45); wall_marks((-KX, KY0), (-KX, KY1), (1, 0, 0), Z + .3, Z + 2.5, 6, .45); wall_marks((-KX, KY0), (-1.3, KY0), (0, 1, 0), Z + .4, Z + 3.0, 3, .4); wall_marks((-KX, KY1), (-1.4, KY1), (0, -1, 0), Z + .4, Z + 3.0, 4, .5)
    patch(-3.3, 3.5, KY0 + .6, KY1 - .6, 12, .45, (.9, 1.8))
    under = []
    for i in range(9):                      # the corner that came down, pushed aside and left
        d = .95 * math.sqrt(rng.random()); k_ = rng.uniform(.26, .58); q_ = aim(rng.uniform(0, 360), 0) * d; h_ = max([tp - .08 for p_, kj, tp in under if np.linalg.norm(p_ - q_) < .34 * (k_ + kj)] + [0]) if i % 2 else 0; under.append((q_, k_, h_ + k_ * .5)); stone((k_, k_ * .7, k_ * .6), P3(-KX + .75, KY1 - .8) + q_ + Ua * (k_ * .22 + h_), ('limestone_plain', 'limestone_trim')[i % 2], rng.uniform(0, 180), rng.normal(0, 14), rng.normal(0, 14), .05)
    col((1.3, 1.3, .7), P3(-KX + .75, KY1 - .8, .3)); fern_at(P3(-KX + 1.5, KY1 - 1.3), .6, rng); moss_pad(P3(-KX + 1.1, KY1 - 1.6, .02), .4, 5, .45)
    for x, y in ((-KX + .8, KY1 - .7), (KX - .6, -32.3), (-2.9, KY0 + .5)): roots(P3(x, y, KH + .75), 1.7, 5, .25); [card(f'ivy{j % 2}', P3(x + rng.normal(0, .25), y + rng.normal(0, .25), KH + .5), aim(rng.uniform(0, 180), 0), -Ua, 1.0, rng.uniform(.7, 1.5)) for j in range(3)]
    f = P3(.2, -34.3, .2); q = body(50, 84, 0); col((.42, .55, .4), P3(.4, -34.1, .2), 50); keep(lathe('st', [(.20, 0), (.20, .02), (.03, .05), (.03, .42), (.17, .44), (.19, .47), (.17, .51), (.04, .52)], f, unit(aim(50, 4)), 'leather', 20))
    a, b = P3(1.9, -33.6, KH + 1.15), P3(1.45, -33.2, 1.95); pts = [a + (b - a) * (i / 7) + Xa * .10 * math.sin(i * 1.3) for i in range(8)]; [keep(rod('torn', u_, v_, .016, 'pupil', seg=6)) for u_, v_ in zip(pts, pts[1:])]; lamp(b, [1, .74, .42], 0, 4.5, 'spark')
    finish('Canteen', (-KX - 1, KY0 - .5, Z - 1), (KX + 1, KY1 + .5, Z + 5))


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
        O = lambda u, v: (np.array([s * SX, (KY1 + 1) + (SY1 - KY1 - 1) * u, level((KY1 + 1) + (SY1 - KY1 - 1) * u) - .3 + 3.3 * v]), ((SY1 - KY1 - 1) * u, level((KY1 + 1) + (SY1 - KY1 - 1) * u) + 3.3 * v)); col((.5, SY1 - KY1 + 1, 11), (s * (SX + .25), (SY1 + KY1) / 2, -1.5))
        pts = [np.array([s * (SX - .11), y, level(y) + .95]) for y in (SY0 + .05, ly, ly + land, SY1 - .05)]; handrail(pts, s, [KY1 + 1 + a for a in (.2, 2.6, 5.0, 7.4, 9.8, 12.4)])
    # the whole way up is one arch, which opens out towards the hall's tall doorway
    SE = -12.36; LT = SE - KY1 - 1; spr = lambda s: 1.25 + 1.75 * s / LT; at_ = tunnel((0, KY1 + 1), (0, SE), SX, spr, 2.7, lambda s: level(KY1 + 1 + s), (.2, 2.6, 5.0, 7.4, 9.8, 12.4, LT - .2)); mouth(SE, 1, 0, SX, 3.0, 2.7); on = lambda y, h: at_(y - KY1 - 1, h)
    wall((-SX, KY1 + 1), (SX, KY1 + 1), Z, Z + 4.1, (0, -20), [(SX - 1.2, SX + 1.2, 2.7)], plinth=False, reveal=False)
    [col((.5, 4.4, 7), (s * (SX + .25), -14.4, 2.6)) for s in (-1, 1)]; floor(-2.1, 2.1, SY1 - .02, -12.0, 5.395 - .0)
    wall_lamp((-on(ly + 1, 1.9) + .02, ly + 1, -2.7 + 1.6), 270, 'lamp', power=1.3, reach=5.5, kind='flicker', tube='Tube_stairs'); wall_lamp((on(SY0 + .5, 2.2) - .02, SY0 + .5, Z + 2.10), 90, 'lamp_dead', False); wall_lamp((SX - .02, SY1 + 1.0, 1.75), 90, 'lamp', power=.95, reach=5.5); lamp((0, -14.4, 3.2), PALE, .8, 5)
    for _ in range(14): y = rng.uniform(SY0 + 1, SY1 - 1); s = rng.choice((-1, 1)); decal((s * SX, y, level(y) + .85), (-s, 0, 0), rng.uniform(.9, 1.4), int(rng.integers(3)) if rng.random() < .6 else f'crack_decal{rng.integers(2)}', rng.integers(4) * 90)
    fern_at(np.array([1.5, ly + .5, -2.7]), .55, rng); finish('Stairs', (-3, KY1 + .5, Z - 1), (3, -12, 7))


def lid():
    """Solid ground over it all. Casts shadow only, so daylight stays in the hall."""
    L = [box('Lid', s, (0, 0, 0), 'col', bev=0, density=32) for s in ((40, 16, .5), (40, 34, .5), (14, 12, .5), (.5, 14, 14), (.5, 14, 14))]; [place(o, a) for o, a in zip(L, ((0, -46 - 3, 3.4), (0, -45, 2.6), (0, -18.5, 6.4), (-3.2, -21, 1), (3.2, -21, 1)))]; return join(L, 'Lid')


def build():
    material('col'); home(); corridor(); gallery(); store(); canteen(); stairs(); l = lid()
    info['foes'] += [dict(kind='Polisher', at=[.6, -51.2, Z], yaw=200, room='Gallery', post='work'), dict(kind='Polisher', at=[-1.8, -43.2, Z], yaw=30, room='Gallery', post='work'), dict(kind='Polisher', at=[8.9, -49.6, Z], yaw=90, room='Store', post='work'), dict(kind='Courier', at=[2.2, -40.6, Z], yaw=180, room='Gallery', post='work')]
    info['route'] = [[-14.4, -55.85, Z], [-11.6, -54.1, Z], [-7.5, -53.95, Z], [-3, -53.95, Z], [1.2, -49.65, Z], [5.5, -49.65, Z], [9.6, -49.7, Z], [5.5, -49.65, Z], [1.2, -48, Z], [0, -43, Z], [0, -38.5, Z], [0, -34, Z], [0.9, -30.4, Z], [0, -28.5, Z], [0, -22.2, -2.7], [0, -16, 0], [0, -11, 0]]
    return rooms + H.pieces, l


def bake(objs):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.render.bake.target = 'VERTEX_COLORS'; w = bpy.data.worlds.new('ao'); sc.world = w; w.light_settings.distance = 1.8
    for o in bpy.data.objects: o.hide_render = o.name.startswith(('COL_', 'Decals', 'Growth', 'Lid'))
    for o in objs:
        for p in H.pieces: p.hide_render = p is not o
        at = o.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); o.data.color_attributes.active_color = at; o.data.color_attributes.render_color_index = 0
        for x in bpy.context.selected_objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')


VIEWS = {'home': ((-17.6, -56.1, 1.9), (-11, -53.9, 1.5)), 'home2': ((-11.2, -52.9, 2.1), (-18.5, -54.6, 1.5)), 'home3': ((-15.2, -57.2, 1.9), (-13.2, -50, 1.7)), 'home4': ((-13.3, -50.6, 1.8), (-15.2, -58, 1.6)), 'mural': ((-16.9, -55.2, 1.5), (-12.5, -52.2, 4.3)), 'corridor': ((-8.3, -54.4, 1.7), (-3, -53.8, 1.4)), 'gallery': ((-.6, -38, 1.9), (.3, -56, 1.9)), 'gallery2': ((-3.2, -56.4, 2.0), (1.6, -42, 2.2)), 'store': ((6.4, -50.9, 1.8), (11, -48.7, 1.0)), 'canteen': ((-1.2, -35.2, 1.8), (1.2, -28, 1.35)), 'canteen2': ((2.9, -29.0, 2.0), (-3, -33.6, .8)), 'stairs': ((.5, -28.9, 1.7), (-.1, -18, 4.6)), 'top': ((.3, -20.4, 5.6), (0, -12, 7.9))}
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
        bake(objs); clear_props(); A = os.path.join(TEX, '..', 'World'); export(os.path.join(A, 'Lab.fbx'), anim=False); info['route'] = [dict(at=q) for q in info['route']]; info['views'] = [dict(name=n, eye=[a[0], a[1], a[2] + Z], look=[b[0], b[1], b[2] + Z]) for n, (a, b) in VIEWS.items()]; json.dump(info, open(os.path.join(A, 'Lab.json'), 'w'), indent=1)
