"""Harbor Works: the quay below the street, a transit shed, a timber pier, a freighter that never left, the south wharf with the harbor office, and the Stevedore's yard.
Run: python harbor.py [preview.png [view,view]]      Same coordinates as square.py: x east, y north, z up.

How the real things are built (looked up Jan 2, 2027): a quay is a wall with a coping of big stones, timber fenders hang in front of it and bollards stand a good step behind its edge;
a transit shed is a wide low hall of brick with sliding doors on rails and a steel roof on two rows of posts; a portal crane stands on four legs over its own rails, high enough for wagons,
and turns on a ring, with its counterweight behind the cab. A ship of this size has a bulwark of a good meter, two hatches with coamings and her house between them."""
import square as Q, lab as L
from square import *

QUAY, SEA = 1.6, .1
S = Q.S = QUAY                                  # square.py's helpers put things on this ground now
STREET = 3.3
q_ = lambda x, y, z=0.0: np.array([x, y, QUAY + z], float)
dock = np.random.default_rng(1968); H.rng = L.rng = Q.rng = rng = np.random.default_rng(2069); Q.grow = np.random.default_rng(311); Q.kit = np.random.default_rng(312)
for n in ('sign_yard',): PLAIN.pop(n, None)
raw, rrod, rlathe = Q._part, Q._rod, Q._lathe


# ------------------------------------------------------------------ parts
def deck(x0, x1, y0, y1, z=QUAY, mat='setts'): L.floor(x0, x1, y0, y1, z - L.Z, mat)


def face(p, q, z0, z1, look, mat='limestone_wall', batter=0.0):
    """One side of a wall, from p to q, seen from `look`."""
    p, q = np.array([*p, 0], float), np.array([*q, 0], float); l = np.linalg.norm(q - p); o = unit(np.array([look[0], look[1], 0]) - (p + q) / 2); n = unit(np.cross(q - p, Ua)); n = n if n @ o > 0 else -n
    keep(face_to(grid('face', lambda u, v: (p + (q - p) * u + n * batter * (1 - v) + Ua * (z0 + (z1 - z0) * v), (l * u, z0 + (z1 - z0) * v)), max(1, round(l / 1.5)), max(1, round((z1 - z0) / 1.5)), mat), (p + q) / 2 + n * 30 + Ua * (z0 + z1) / 2))


def solidwall(p, q, z0, z1, opens=(), mat='plaster_sand', t=.40, lintel=True):
    """A wall of brick with square openings, a steel beam over each. opens: (from, to, height) in metres along it."""
    p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm(q - p); d = (q - p) / l; yaw = math.degrees(math.atan2(d[0], d[1])) + 90; at = lambda s, z: np.array([*(p + d * s), z]); s0 = 0
    def bit(a, b, lo, hi):
        if b - a > .02: stone((b - a, t, hi - lo), at((a + b) / 2, (lo + hi) / 2), mat, yaw, bev=.02, cut=max(1, int((b - a) / 1.6))); col((b - a, t, hi - lo), at((a + b) / 2, (lo + hi) / 2), yaw)
    for a, b, h in sorted(opens):
        bit(s0, a, z0, z1); bit(a, b, z0 + h, z1); s0 = b
        if lintel: raw((b - a + .7, t + .08, .26), at((a + b) / 2, z0 + h + .05), 'steel_rust', yaw, bev=.02, density=32); [raw((.16, t + .10, h), at(e, z0 + h / 2), 'steel_rust', yaw, bev=.02, density=32) for e in (a + .04, b - .04)]
    bit(s0, l, z0, z1); return at, yaw


def chainrail(p, q, z=QUAY, gap=2.1, h=.98):
    """Posts of cast iron and two sagging chains. Solid all along, as everything a hero could fall over."""
    p, q = np.array([*p, z], float), np.array([*q, z], float); l = np.linalg.norm(q - p); d = (q - p) / l; n = max(1, round(l / gap)); yaw = math.degrees(math.atan2(d[0], d[1])) + 90
    for i in range(n + 1):
        a = p + d * l * i / n
        if not any(np.linalg.norm(a - o) < .5 for o in posts): posts.append(a); keep(rlathe('post', [(.11, 0), (.11, .05), (.055, .12), (.045, h - .16), (.075, h - .10), (.075, h), (.03, h + .07)], a, Ua, 'rust' if dock.random() < .6 else 'steel_rust', 9, 32))
        if i < n:
            b = p + d * l * (i + 1) / n
            for z_, sag in ((h - .09, .15), (h * .52, .13)):
                f = lambda u: a + (b - a) * u + Ua * (z_ - sag * 4 * u * (1 - u)); [keep(rrod('chain', f(k / 6), f((k + 1) / 6), .020, 'rust', seg=5, density=32, cap=.2)) for k in range(6)]
    col((l, .16, 2.2), (p + q) / 2 + Ua * 1.1, yaw, name='COL_metal')
posts = []


def coping(p, q, look, fender=4.2, bollards=(), low=-1.6):
    """The edge of a quay: coping stones, the wall below them down into the water, timber fenders on it. bollards: metres along it."""
    a, b = np.array([*p, 0], float), np.array([*q, 0], float); l = np.linalg.norm(b - a); d = (b - a) / l; yaw = math.degrees(math.atan2(d[0], d[1])) + 90; o = unit(np.cross(d, Ua)); o = o if o @ (np.array([*look, 0]) - a) > 0 else -o; n = max(1, round(l / 1.7))
    for i in range(n): stone((l / n - .02, .84, .42), a + d * l * (i + .5) / n - o * .36 + Ua * (QUAY - .205 + dock.uniform(-.012, .008)), 'limestone_trim', yaw + dock.normal(0, .25), bev=.05)
    face(p, q, low, QUAY - .1, (a + o * 30)[:2], 'limestone_wall'); k = int(l / fender)
    for i in range(k):
        c = a + d * l * (i + .5) / k + o * .15; part((.30, .30, 2.5), c + Ua * (QUAY - 1.62), 'bark' if i % 3 else 'leather', yaw, roll=dock.normal(0, 1.5), bev=.04, density=32); [raw((.36, .05, .10), c + o * .16 + Ua * (QUAY - z), 'rust', yaw, bev=.01) for z in (.8, 2.0)]
    for s in bollards: bollard(a + d * s - o * 1.25)
    for i in range(int(l / 5)): card(f'ivy{i % 2}', a + d * dock.uniform(0, l) + o * .10 + Ua * (QUAY - .05), d, -Ua, dock.uniform(.9, 1.7), dock.uniform(.7, 1.5), o * .10)


def bollard(at):
    """The kind with a wide head that leans back a little, bolted to a plate. 60 cm high."""
    a = np.array([at[0], at[1], QUAY]); raw((.74, .74, .05), a + Ua * .02, 'rust', 0, bev=.01, density=32); keep(rlathe('bol', [(.27, .03), (.21, .12), (.17, .22), (.17, .42), (.29, .50), (.31, .58), (.25, .64), (.06, .66)], a, Ua, 'steel_rust', 16)); [keep(rlathe('nut', [(.04, 0), (.04, .03), (.01, .035)], a + [sx * .29, sy * .29, .045], Ua, 'rust', 6)) for sx in (-1, 1) for sy in (-1, 1)]; col((.52, .52, .66), a + Ua * .33, name='COL_metal')


def coil(at, r=.42, n=3):
    """A mooring line laid down in rings."""
    a = np.array(at, float)
    for k in range(n): keep(rlathe('coil', [(r - .045, .03), (r - .03, .068), (r + .03, .068), (r + .045, .03), (r + .03, 0), (r - .03, 0), (r - .045, .03)], a + [dock.normal(0, .02), dock.normal(0, .02), .066 * k], Ua, 'leather' if k % 2 else 'rag', 20))


def rails(a, b, z=QUAY):
    """Two crane rails in the paving."""
    a, b = np.array(a, float), np.array(b, float); raw((abs(b[0] - a[0]) + .07, abs(b[1] - a[1]) + .07, .08), np.array([*(a + b) / 2, z - .022]), 'steel_rust', bev=.008, density=32); w = (.045, 0) if abs(b[0] - a[0]) < 1 else (0, .045); raw((abs(b[0] - a[0]) + .05, abs(b[1] - a[1]) + .05, .06), np.array([*((a + b) / 2 + np.array(w) * 1.4), z - .018]), 'pupil', bev=0)


def stack(at, yaw, rows, prob=1.0):
    """Shipping cases piled as people pile them: each on the one below. They break, and what stood on them comes down. rows: cases per layer."""
    G = turn(at, yaw)
    for j, n in enumerate(rows): [prop('box', G((i - (n - 1) / 2) * .68, dock.normal(0, .02), .342 * j), yaw + dock.normal(0, 4)) for i in range(n)]


def container(at, yaw, paint, l=3.4, w=2.1, h=2.15, open_=False):
    """A goods van's body taken off its wheels: a frame of angle iron, boards between, doors in the long side. They stood on every quay of the fifties."""
    G = turn(at, yaw); raw((l, w, .14), G(0, 0, .17), 'leather', yaw, bev=.02, density=32); [raw((l, .16, .12), G(0, s * (w / 2 - .25), .06), 'bark', yaw, bev=.02, density=32) for s in (-1, 1)]; n = round(l / .28)
    for s in (-1, 1):
        for i in range(n): x = -l / 2 + (i + .5) * l / n; raw((l / n - .014, .05, h - .28), G(x, s * (w / 2 - .03), .22 + (h - .28) / 2), paint if dock.random() < .9 else 'oak', yaw, bev=.006)
        for i in range(7): y = -w / 2 + (i + .5) * w / 7; raw((.05, w / 7 - .014, h - .28), G(s * (l / 2 - .03), y, .22 + (h - .28) / 2), paint, yaw, bev=.006)
        for x in (-l / 2, -l * .17, l * .17, l / 2): raw((.09, .06, h - .06), G(x, s * (w / 2 + .012), .16 + (h - .06) / 2), 'steel_rust', yaw, bev=.008)
        raw((l + .10, .07, .11), G(0, s * (w / 2 + .012), h + .08), 'steel_rust', yaw, bev=.01); raw((l + .10, .07, .11), G(0, s * (w / 2 + .012), .22), 'steel_rust', yaw, bev=.01); [raw((.05, .03, h - .4), G(s_ * .10, s * (w / 2 + .05), .2 + h / 2), 'rust', yaw, bev=.006) for s_ in (-1, 1)]; raw((l * .30, .03, .05), G(0, s * (w / 2 + .06), h * .52), 'rust', yaw, bev=.006)
        for y in (-w / 2, w / 2): raw((.06, .09, h - .06), G(s * (l / 2 + .012), y, .16 + (h - .06) / 2), 'steel_rust', yaw, bev=.008)
    arc_ = lambda u, v: (G(-l / 2 - .07 + (l + .14) * u, (w / 2 + .08) * math.cos(math.pi * v), h + .10 + .26 * math.sin(math.pi * v)), (l * u, 2.4 * v)); keep(face_to(grid('roof', arc_, 4, 8, 'steel_rust', smooth=True), G(0, 0, 60)))
    for s in (-1, 1): keep(place(H.slab([((w / 2 + .05) * math.cos(a), .24 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], -.03, .03, paint, 0), G(s * l / 2, 0, h + .09), yaw + 90))
    col((l + .1, w + .1, h + .3), G(0, 0, (h + .3) / 2), yaw, name='COL_wood'); moss_pad(G(dock.uniform(-.8, .8), 0, h + .36), .4, 5, .5); card(f'ivy{dock.integers(2)}', G(dock.uniform(-1, 1), w / 2 + .09, h + .1), G(1, 0, 0) - G(0, 0, 0), -Ua, 1.4, dock.uniform(.9, 1.8), (G(0, 1, 0) - G(0, 0, 0)) * .1)


def lattice(a, b, w0, w1, up, n, r=.05, mat='rust'):
    """A four-sided girder of angle iron: four chords and the zigzag between them. w: half width at either end."""
    a, b, up = np.array(a, float), np.array(b, float), unit(np.array(up, float)); d = unit(b - a); up = unit(up - d * (up @ d)); side_ = np.cross(d, up); C = lambda u, i, j: a + (b - a) * u + (side_ * i + up * j) * (w0 + (w1 - w0) * u)
    for i in (-1, 1):
        for j in (-1, 1): keep(rrod('chord', C(0, i, j), C(1, i, j), r, mat, seg=6, density=32))
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n; f = 1 if k % 2 else -1
        for i in (-1, 1): keep(rrod('x', C(u0, i, -f), C(u1, i, f), r * .55, mat, seg=5, density=32)); keep(rrod('x', C(u0, -f, i), C(u1, f, i), r * .55, mat, seg=5, density=32))
        keep(rrod('x', C(u1, -1, 1), C(u1, 1, 1), r * .5, mat, seg=5, density=32)); keep(rrod('x', C(u1, -1, -1), C(u1, 1, -1), r * .5, mat, seg=5, density=32))


def portal_base(c, hx, hy, h, r=.30, solid_=True):
    """Four legs on wheel trucks, tied by beams above head height, and the ring the crane turns on."""
    c = np.array(c, float)
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = c + [sx * hx, sy * hy, 0]; t = c + [sx * hx * .55, sy * hy * .55, h]; raw((.34, 1.5, .34), f + Ua * .42, 'steel_rust', bev=.03, density=32); [keep(rlathe('wheel', [(.05, -.07), (.24, -.07), (.24, .03), (.28, .03), (.28, .07), (.05, .07)], f + [0, y, .24], Xa, 'rust', 16)) for y in (-.48, .48)]
            lattice(f + Ua * .5, t, r, r * .8, Fa, 7, .05); raw((2 * r + .12, 2 * r + .12, .08), f + Ua * .6, 'steel_rust', bev=.01, density=32)
            if solid_: col((.75, 1.6, 2.6), f + Ua * 1.3, name='COL_metal')
    for s in (-1, 1): lattice(c + [s * hx * .62, -hy * .62, h * .84], c + [s * hx * .62, hy * .62, h * .84], .2, .2, Ua, 6, .04); lattice(c + [-hx * .62, s * hy * .62, h * .84], c + [hx * .62, s * hy * .62, h * .84], .2, .2, Ua, 6, .04)
    stone((hx * 1.35, hy * 1.35, .26), c + Ua * (h + .08), 'steel_rust', bev=.03, cut=2); keep(rlathe('ring', [(1.5, .2), (1.5, .42), (1.32, .42), (1.32, .6), (.2, .6)], c + Ua * h, Ua, 'rust', 28, 32))


def crane_top(c, yaw, h, reach, rise, lit=False, hook=6.0):
    """Cab, counterweight, mast and jib. c: middle of the ring."""
    G = turn(c, yaw); stone((3.0, 5.2, .28), G(0, -.7, h + .72), 'steel_rust', yaw, bev=.04, cut=2); part((2.5, 2.8, 2.3), G(0, -.9, h + 1.98), 'patina', yaw, bev=.10, density=32); part((2.8, 3.1, .18), G(0, -.9, h + 3.2), 'rust', yaw, bev=.04, density=32); stone((2.7, 1.2, 1.7), G(0, -3.0, h + 1.6), 'limestone_plain', yaw, bev=.08); part((1.5, 1.5, 1.9), G(1.35, 1.15, h + 1.75), 'paint_mint', yaw, bev=.06, density=32); raw((1.3, .04, .95), G(1.35, 1.92, h + 2.05), 'lamp_warm' if lit else 'pupil', yaw, bev=.01); [raw((.04, 1.2, .95), G(1.35 + s * .76, 1.15, h + 2.05), 'pupil', yaw, bev=.01) for s in (-1, 1)]; raw((1.7, 1.7, .10), G(1.35, 1.15, h + 2.76), 'rust', yaw, bev=.02)
    f = G(0, 1, 0) - G(0, 0, 0); foot = G(-.25, 1.5, h + 1.0); tip = foot + f * reach + Ua * rise; lattice(foot, tip, .62, .22, Ua, 14, .07); mt = G(-.25, -1.4, h + 7.2); [keep(rrod('a', G(-.25 + s * .9, -.2, h + 3.2), mt, .09, 'rust', seg=7, density=32)) for s in (-1, 1)]; [keep(rrod('a', G(-.25 + s * .7, -2.9, h + 2.4), mt, .07, 'rust', seg=7, density=32)) for s in (-1, 1)]
    for u in (.62, .97): keep(rrod('stay', mt, foot + (tip - foot) * u + Ua * .3, .03, 'steel_rust', seg=5, density=32))
    keep(rlathe('sheave', [(.10, -.1), (.46, -.1), (.40, 0), (.46, .1), (.10, .1)], tip, G(1, 0, 0) - G(0, 0, 0), 'steel_rust', 16)); e = tip - Ua * hook; keep(rrod('rope', tip, e, .035, 'pupil', seg=6, density=32)); raw((.5, .4, .7), e - Ua * .2, 'rust', yaw, bev=.05, density=32); pts = [e + Ua * -.5 + (G(1, 0, 0) - G(0, 0, 0)) * .36 * math.sin(a) + Ua * (-.38 + .38 * math.cos(a)) for a in np.linspace(0, 4.5, 9)]; [keep(rrod('hook', p, q, .07, 'rust', seg=7)) for p, q in zip(pts, pts[1:])]; return tip


# ------------------------------------------------------------------ the end of the street, and the landing below it
TX0, TY0, TY1 = -47.0, 52.4, 64.6               # the terrace: its western edge, its south and north side
def quay():
    c = (-60, 58); up = STREET - QUAY; deck(-62, -41.9, 52.4, 67.2); deck(TX0, -41.9, TY0, TY1, STREET, 'setts')
    front((-42, 64.4), (-42, 67.3), QUAY, 3, c, 'plaster_rose', 2.9, h0=5.2, h=3.1, bites=((1.5, 1.6, 3.4),)); front((-42, 54.5), (-42, 36.0), QUAY, 3, c, 'plaster_sand', 3.1, h0=5.6, h=3.1, lit=((4, 1),), bites=((6.5, 2.8, 5.0), (15.0, 2.0, 3.2)))
    for s in (54.4, 62.6): stone((.9, .9, 7.0), (-42.1, s + (-.45 if s < 60 else .45), QUAY + 3.5), 'limestone_wall', bev=.10, cut=3); col((.9, .9, 8), (-42.1, s + (-.45 if s < 60 else .45), QUAY + 4))      # the last piers of the street
    face((-42, 62.9), (-42, 64.5), QUAY, QUAY + 11, (-60, 63), 'plaster_rose'); col((.4, 1.9, 11), (-41.9, 63.6, QUAY + 5.5))
    # the terrace's own walls, and the gap where the ramp for the carts has come down
    for a, b, look in (((TX0, TY0), (TX0, 56.4), (-70, 54)), ((TX0, 56.4), (TX0, 60.9), (-70, 58)), ((TX0, 60.9), (TX0, TY1), (-70, 62)), ((TX0, TY1), (-42, TY1), (-45, 80)), ((TX0, TY0), (-46.3, TY0), (-46.6, 30)), ((-42.9, TY0), (-42, TY0), (-42.5, 30))): face(a, b, QUAY - .1, STREET - .05, look, 'limestone_wall')
    for a, b in ((TY0, 56.4), (60.9, TY1)): stone((.56, b - a, .22), (TX0 + .1, (a + b) / 2, STREET - .09), 'limestone_trim', bev=.04, cut=2)
    Q.rail((TX0 + .15, TY0 + .1), (TX0 + .15, 56.2), STREET); Q.rail((TX0 + .15, 61.1), (TX0 + .15, TY1 - .15), STREET); Q.rail((TX0 + .15, TY1 - .15), (-42.5, TY1 - .15), STREET)
    for i in range(9): y = 56.6 + 4.1 * (i + .5) / 9; stone((dock.uniform(.35, .75), .44, .20), (TX0 + .12 + dock.uniform(-.04, .16), y, STREET - .11), 'wall_core' if i % 2 else 'limestone_trim', dock.normal(0, 7), dock.normal(0, 4), dock.normal(0, 4), .05)
    for i in range(6): a = np.array([TX0 + .1, 56.9 + .72 * i, STREET - .45]); m = a + [-dock.uniform(.25, .6), dock.normal(0, .1), -dock.uniform(-.05, .25)]; keep(rrod('iron', a + Xa * .4, m, .018, 'rust', seg=5, density=32)); keep(rrod('iron', m, m + [-.12, dock.normal(0, .15), -dock.uniform(.15, .35)], .018, 'rust', seg=5, density=32))
    # what is left of the ramp: broken slabs that lie where they fell, low enough that nobody gets back up
    for x, y, a, p, r, s in ((-48.3, 57.3, 8, 3, -13, 1.9), (-48.5, 59.7, -11, -4, -10, 2.1), (-50.6, 58.5, 24, 2, -5, 1.7), (-52.3, 57.2, -35, 3, 4, 1.1)): stone((s, s * .85, .26), q_(x, y, .17 if s > 1.5 else .10), 'setts' if s > 1.8 else 'wall_core', a, p, r, .05, cut=1); col((s, s * .85, .26), q_(x, y, .15 if s > 1.5 else .08), a, p)
    for x, y, r, n in ((-47.95, 55.6, .8, 7), (-47.95, 61.9, .9, 8)): heap((x, y), r, n, QUAY, against=((90, .9),))
    # the way in and what stands about: goods, a pair of vans' bodies, a cart nobody came back for
    container(q_(-57.3, 53.9), 2, 'paint_red'); container(q_(-58.3, 63.6), 93, 'parade_ochre'); stack(q_(-48.1, 66.3), 2, (2, 2, 1)); [prop('keg', q_(x, y)) for x, y in ((-52.9, 65.9), (-53.5, 66.1), (-56.6, 65.9))]
    bollards = (3.2, 8.4, 13.2); coping((-62, 52.4), (-62, 67.2), (-90, 58), bollards=bollards); chainrail((-61.7, 52.6), (-61.7, 67.2)); coil(q_(-59.9, 57.2)); coil(q_(-60.0, 61.9), .36, 4)
    for x in (-60.9, -55.5): rails((x, 52.4), (x, 62.0 if x > -58 else 67.2))
    # railings towards the south wharf: the office lamp can be seen through them, the way there is a long one
    Q.fence((-61.6, TY0), (TX0 - .2, TY0), QUAY + .34, 2.5); stone((14.6, .42, .36), (-54.35, TY0, QUAY + .17), 'limestone_trim', bev=.04, cut=6); [(stone((.56, .56, 3.1), (x, TY0, QUAY + 1.55), 'limestone_wall', bev=.05, cut=1), stone((.72, .72, .20), (x, TY0, QUAY + 3.18), bev=.05), col((.56, .56, 3.4), (x, TY0, QUAY + 1.7))) for x in (-61.75, -54.4, -47.35)]
    lantern(np.array([-42.04, 63.3, STREET + 2.9]), 270, True, 1.5, 8); m = mast(q_(-54.2, 54.6), 6.2, lit=False); cable(m, (-47.2, 54.7, STREET + 1.3), 1.1, 9); sparks(np.array([-47.25, 54.7, STREET + 1.35])); mast(q_(-60.3, 65.6), 6.2, lit=True)
    L.note(np.array([-42.95, 61.4, STREET + .575]), 270, 'To all crews. From tonight the cranes take their orders by wire, and nobody is needed in the cabs. The ramp is to be kept clear. If a crane does not stop for you, step aside. It is following the list.', 'Nailed over an older notice', 62); _ = raw((.5, .8, .56), (-42.95, 61.4, STREET + .28), 'crate_wood', bev=.02); col((.5, .8, .56), (-42.95, 61.4, STREET + .28), name='COL_wood')
    weeds(-61, -48, 53.0, 53.6, QUAY, 9, (.4, 1.0)); weeds(-47.9, -47.3, 53, 64, QUAY, 9, (.5, 1.1)); weeds(-61.3, -60.7, 54, 66, QUAY, 9, (.3, .7)); weeds(-58, -43, 66.4, 67, QUAY, 8, (.4, 1.0)); weeds(-46.5, -42.6, 52.9, 64, STREET, 9, (.3, .7)); worn(-61, -48.5, 53, 66.5, QUAY, 42, .5, (1.3, 2.8)); worn(-46.2, -42.8, 53, 64, STREET, 9, .5, (1.1, 1.9)); heave(-60, -49, 54, 66, QUAY, 14); [moss_pad(q_(x, y, .0), .42, 5, .4) for x, y in ((-59.8, 59), (-51.5, 55), (-55.2, 65.4))]
    finish('Quay', (-62.6, 52.45, -2), (-42, 67, 30))


# ------------------------------------------------------------------ stairs from the office up to the street, shut from below
def stairs_():
    n = 10; rise = (STREET - QUAY) / n; go = .32; x0, x1 = -46.3, -42.9; xm = (x0 + x1) / 2; deck(-48, -41.9, 43.7, TY0); Q.steps((xm, TY0 - n * go), 0, x1 - x0, n, rise, go, QUAY)
    for x in (x0 - .2, x1 + .22): stone((.42, n * go + .3, 1.0), (x, TY0 - n * go / 2, QUAY + .5), 'limestone_wall', bev=.05, cut=2); stone((.42, 1.9, .9), (x, TY0 - .95, QUAY + 1.3), 'limestone_wall', bev=.05, cut=1); col((.42, n * go + .3, 3.9), (x, TY0 - n * go / 2, QUAY + 1.95))
    # the gate at the top: two piers, a beam, two leaves with their bar on this side
    for x in (x0 - .28, x1 + .30): stone((.62, .62, 5.0), (x, TY0, QUAY + 2.5), 'limestone_wall', bev=.06, cut=2); stone((.80, .80, .22), (x, TY0, QUAY + 5.08), bev=.05); keep(ball('fin', (x, TY0, QUAY + 5.42), .28, 'limestone_plain', density=32)); col((.62, .62, 5.4), (x, TY0, QUAY + 2.7))
    for s in (-1, 1): n0 = len(H.parts); iron_leaf((xm + s * (x1 - x0) / 2 - s * .03, TY0, STREET), (xm + s * .03, TY0, STREET), 2.6); L.loose('QuayGate_%d' % (s > 0), n0)
    n0 = len(H.parts); raw((1.5, .07, .11), (xm, TY0 - .11, STREET + 1.16), 'rust', bev=.01); [raw((.10, .12, .20), (xm + s * .52, TY0 - .075, STREET + 1.15), 'steel_rust', bev=.01) for s in (-1, 1)]; L.loose('QuayGate_lock', n0); col((x1 - x0, .20, 3.0), (xm, TY0, STREET + 1.5), name='COL_quaygate'); spot('latch', (xm, TY0 - .75, STREET - .34), 0, name='QuayGate')
    lantern(np.array([x0 - .28, TY0 - .32, STREET + 2.3]), 180, True, 1.5, 7); heap((-47.1, 46.9), .55, 5, QUAY, against=()); weeds(-42.9, -42.5, 44.4, 48.8, QUAY, 6, (.5, 1.0)); weeds(-47.8, -47.0, 47.6, 51.8, QUAY, 7, (.4, .9)); worn(-47.5, -43, 44.5, 48.6, QUAY, 7); [prop('pot', q_(x, 48.75)) for x in (-46.95,)]
    finish('Steps', (-48, 43.75, -2), (-42, 52.4, 30))


# ------------------------------------------------------------------ the transit shed
SX0, SX1, SY0, SY1, EAVE, RIDGE = -59.0, -42.2, 67.0, 89.0, 4.7, 7.7
def shed():
    xm = (SX0 + SX1) / 2; deck(SX0, SX1 + .4, SY0 - .1, SY1 + .1, QUAY, 'flagstone'); W = SX1 - SX0; z1 = QUAY + EAVE; doorS, doorN = (5.2, 9.0, 3.5), (2.2, 5.6, 3.3)
    solidwall((SX0, SY0), (SX1, SY0), QUAY, z1, (doorS,)); solidwall((SX0, SY1), (SX1, SY1), QUAY, z1, (doorN,)); solidwall((SX0, SY0), (SX0, SY1), QUAY, z1, ((9.2, 11.6, 2.9),)); solidwall((SX1, SY0), (SX1, SY1), QUAY, z1); col((.5, 2.6, 3.2), (SX0, SY0 + 10.4, QUAY + 1.6))
    slope = math.degrees(math.atan2(RIDGE - EAVE, W / 2))
    for y in (SY0, SY1):       # gables, up to the sheets
        keep(place(H.slab([(-W / 2, 0), (W / 2, 0), (0, RIDGE - EAVE - .12)], -.18, .18, 'plaster_sand', .02, 32), (xm, y, z1), 0)); keep(rlathe('vent', [(.62, -.25), (.78, -.25), (.78, .25), (.62, .25), (.62, -.25)], (xm, y, z1 + 1.35), Fa, 'limestone_plain', 20, 32)); keep(rlathe('vent', [(.02, -.215), (.66, -.215), (.66, .215), (.02, .215)], (xm, y, z1 + 1.35), Fa, 'pupil', 20, 32))
    # the west door has been boarded up; a sliding door hangs open beside each of the others
    for i in range(8): raw((.05, 2.7, .30), (SX0 - .02 + .22 * (i % 2), SY0 + 10.4, QUAY + .2 + .35 * i), 'oak', roll=0, pitch=dock.normal(0, 3), bev=.01)
    for y, s, xd in ((SY0, -1, SX0 + 3.05), (SY1, 1, SX0 + 7.5)):
        w = 3.7; yy = y + s * .36; raw((8.0, .07, .12), (xd + (2.0 if s < 0 else -1.9), y + s * .30, QUAY + 3.92), 'steel_rust', bev=.01, density=32); [raw((w / 9 - .012, .05, 3.6), (xd - w / 2 + (i + .5) * w / 9, yy, QUAY + 1.9), 'paint_mint' if dock.random() < .85 else 'oak', bev=.006) for i in range(9)]; [raw((w, .05, .16), (xd, yy + s * .05, QUAY + z), 'steel_rust', bev=.01, density=32) for z in (.35, 1.9, 3.4)]; keep(rrod('brace', (xd - w / 2 + .1, yy + s * .05, QUAY + .4), (xd + w / 2 - .1, yy + s * .05, QUAY + 1.85), .03, 'steel_rust', seg=6))
        [(raw((.10, .06, .5), (xd + k * 1.3, yy, QUAY + 3.8), 'steel', bev=.01), keep(rlathe('roller', [(.02, -.05), (.10, -.05), (.10, .05), (.02, .05)], (xd + k * 1.3, yy - s * .06, QUAY + 4.03), Fa, 'steel', 12))) for k in (-1, 1)]; col((w, .25, 3.7), (xd, yy, QUAY + 1.85), name='COL_wood')
    for y, s, xd in ((SY0, -1, SX0 + 3.05), (SY1, 1, SX0 + 7.5)): [raw((.10, .30, .14), (xd + (2.0 if s < 0 else -1.9) + u, y + s * .26, QUAY + 3.92), 'steel', bev=.01, density=32) for u in (-3.6, -1.9, 0, 1.9, 3.6)]      # the brackets that carry the rails
    signboard('sign_tram', (xm + .2, SY0 - .24, QUAY + 4.35), 180, 3.4, .5)
    beside = lambda x: xm + .2 + math.copysign(2.9 + .6 * abs(x - xm - .2), x - xm - .2)      # the ivy leaves the name readable
    # steel frames every 3.7 m: two rows of posts, a truss from wall to wall, and the purlins that carry the sheets
    top = lambda x: z1 + (RIDGE - EAVE) * (1 - abs(x - xm) / (W / 2)); ys = [SY0 + 22 * i / 6 for i in range(1, 6)]; px = (xm - 3.4, xm + 3.4)
    for k, y in enumerate(ys):
        for x in px: raw((.07, .30, EAVE), (x, y, QUAY + EAVE / 2), 'steel_rust', bev=.01, density=32); [raw((.24, .05, EAVE), (x, y + s * .15, QUAY + EAVE / 2), 'steel_rust', bev=.01, density=32) for s in (-1, 1)]; raw((.5, .5, .08), (x, y, QUAY + .04), 'rust', bev=.01, density=32); col((.34, .40, EAVE), (x, y, QUAY + EAVE / 2), name='COL_metal')
        raw((W - .2, .12, .16), (xm, y, z1 - .05), 'steel_rust', bev=.01, density=32); [keep(rrod('raf', (xm + s * (W / 2 - .1), y, z1 + .02), (xm, y, QUAY + RIDGE - .18), .075, 'steel_rust', seg=6, density=32)) for s in (-1, 1)]; nodes = [xm + W / 2 * u for u in (-.72, -.42, -.2, .0, .2, .42, .72)]
        for i, x in enumerate(nodes): keep(rrod('web', (x, y, z1), (x, y, top(x) - .18), .035, 'rust', seg=5, density=32)); keep(rrod('web', (x, y, z1), (nodes[i + 1], y, top(nodes[i + 1]) - .18), .03, 'rust', seg=5, density=32)) if i < 6 else None
    pur = [s * (W / 2) * u for s in (-1, 1) for u in (.04, .27, .50, .73, .96)]; [raw((.08, 22.0, .12), (xm + x, (SY0 + SY1) / 2, top(xm + x) - .05), 'steel_rust', bev=.01, density=32) for x in pur]
    # sheets: gone over two big holes, a few more blown off, what is left rests on two purlins each
    gone = lambda x, y: math.hypot(x - (xm - 2.9), (y - 74.8) * .8) < 2.5 or math.hypot(x - (xm + 4.4), (y - 83.4) * .9) < 2.2; l = W / 2 / cos(rad(slope)); sheet = l / 4
    for s in (-1, 1):
        for j in range(4):
            for i in range(20):
                u = (j + .5) / 4; x = xm + s * W / 2 * u; y = SY0 + 22 * (i + .5) / 20
                if gone(x, y) or dock.random() < .045: continue
                raw((sheet + .16, 1.13, .035), (x, y, top(x) + .055 + .02 * (i % 2)), 'steel_rust' if dock.random() < .55 else 'rust', roll=s * slope + dock.normal(0, .25), bev=0, density=32)
    for y in np.linspace(SY0 + .6, SY1 - .6, 11): raw((.62, 2.1, .06), (xm, y, QUAY + RIDGE + .09), 'rust', bev=.01, density=32) if not gone(xm, y) else None
    for i in range(3): o = box('COL_cam', (l, 22, .2), (0, 0, 0), 'col', bev=0, density=32) if i < 2 else None; (place(o, (xm + (i * 2 - 1) * W / 4, 78, QUAY + (EAVE + RIDGE) / 2), 0, 0, (i * 2 - 1) * slope), cols.append(o)) if o else None
    # goods in rows with lanes between them, as a shed is laid out; the lanes are wide enough to fight in
    container(q_(SX1 - 2.3, 71.2), 90, 'paint_mint'); container(q_(SX1 - 2.2, 75.6), 88, 'parade_ochre'); container(q_(SX0 + 2.0, 72.2), 91, 'paint_cream')
    for x, y, a, r in ((-44.1, 79.4, 90, (3, 2, 1)), (-44.2, 82.6, 86, (2, 2)), (-57.9, 76.2, 90, (3, 3, 1)), (-57.8, 84.4, 92, (2, 1)), (-50.6, 79.9, 0, (3, 2)), (-50.7, 79.3, 3, (2, 1)), (-46.3, 87.6, 2, (3, 3, 2))): stack(q_(x, y), a, r)
    for x, y in ((-57.9, 80.9), (-57.2, 81.3), (-57.8, 81.7), (-44.0, 85.5), (-44.6, 85.9), (-48.4, 69.0), (-48.9, 68.3)): prop('keg', q_(x, y))
    L.filled(q_(-50.9, 79.9, .688), 4, 'bottle', 12); L.filled(q_(-44.1, 79.1, .69), 92, 'orange', 10)
    G = handcart(q_(-47.3, 84.4), 205); prop('box', G(0, .3, .63), 200); prop('box', G(0, -.3, .63), 209)
    # the scale on which everything was weighed, and the foreman's desk
    G = turn(q_(-48.2, 72.3), 200); part((1.2, 1.2, .12), G(0, 0, .06), 'steel_rust', 200, bev=.02); col((1.2, 1.2, .12), G(0, 0, .06), 200, name='COL_metal'); part((.24, .18, 1.35), G(0, .55, .75), 'enamel', 200, bev=.03); L.dial(G(0, .44, 1.52), G(0, -1, 0) - G(0, 0, 0), .24); keep(rlathe('head', [(.30, -.09), (.33, 0), (.30, .09), (.02, .09)], G(0, .55, 1.52), G(0, 1, 0) - G(0, 0, 0), 'enamel', 20)); col((.34, .30, 1.8), G(0, .55, .9), 200, name='COL_metal')
    G = turn(q_(-44.0, 88.0), 0); G = turn(q_(-52.2, 87.9), 0); part((1.5, .7, .05), G(0, 0, .88), 'oak', bev=.01); [part((.08, .6, .86), G(s * .66, 0, .43), 'oak', bev=.01) for s in (-1, 1)]; raw((1.3, .03, .5), G(0, .30, .6), 'oak', bev=.01); col((1.5, .7, .92), G(0, 0, .46), name='COL_wood'); prop('bottle', G(.52, .12, .905)); prop('cup', G(-.55, .05, .905)); L.note(G(.05, -.02, .905), 0, 'Shed 2, night count. In: 40 cases. Out: 40 cases. Same 40 cases. It brings them in, sets them down, takes them out again. I have stopped writing the date.', 'Tally book')
    # light: one lamp still burns over the middle lane, one is failing at the far door; the rest comes through the roof
    for x, y, lit, tube in ((-50.6, ys[1], True, ''), (-55.0, ys[4], True, 'Tube_shed'), (-46.5, ys[2], False, '')):
        b = np.array([x, y, z1 - .9]); keep(rrod('cord', (x, y, z1 - .1), b, .016, 'pupil', seg=6)); keep(rlathe('shade', [(.04, .16), (.10, .12), (.14, .02), (.38, -.10), (.40, -.14), (.37, -.14), (.10, -.01)], b, Ua, 'porcelain', 22)); k = ball('bulb', b - Ua * .10, .10, 'lamp_warm' if lit else 'lamp_dead', seg=12)
        if tube: k.name = tube; H.pieces.append(k)
        else: keep(k)
        if lit: lamp(b - Ua * .5, WARM, 2.4, 11, 'flicker' if tube else '', tube)
    for x, y in ((xm - 2.9, 74.8), (xm + 4.4, 83.4)): lamp((x, y, QUAY + 4.2), PALE, 2.0, 9); heap((x + .2, y), 1.0, 7, QUAY); weeds(x - 1.8, x + 1.8, y - 1.8, y + 1.8, QUAY, 9, (.4, 1.0)); [card(f'ivy{i % 2}', (x + dock.uniform(-2, 2), min(ys, key=lambda q: abs(q - y)), z1 - .1), Xa, -Ua, 1.3, dock.uniform(1.0, 2.3), Fa * .1) for i in range(4)]; worn(x - 2, x + 2, y - 2, y + 2, QUAY, 5, .3)
    for i in range(5): raw((sheet, 1.13, .035), (xm - 2.9 + dock.uniform(-1.9, 1.9), 74.8 + dock.uniform(-2, 2), QUAY + .05 + .03 * i), 'rust', dock.uniform(0, 180), bev=0, density=32, roll=dock.normal(0, 1.5))
    cable((-48, ys[3], z1 - .1), (-47.2, ys[3] + .6, QUAY + 2.2), .2, 7); sparks((-47.2, ys[3] + .6, QUAY + 2.1)); [wall_marks((x, SY0 + a), (x, SY0 + b), (n_, 0, 0), QUAY + .2, z1, n) for x, n_, a, b, n in ((SX1 - .2, -1, .5, 21.5, 7), (SX0 + .2, 1, .4, 8.9, 3), (SX0 + .2, 1, 12.0, 21.5, 4))]; worn(SX0 + 1, SX1 - 1, 68, 88, QUAY, 26, .5); [wall_marks((SX0 + a, y), (SX0 + b, y), (0, n_, 0), QUAY + .2, z1, n) for y, n_, a, b, n in ((SY0 - .2, -1, .2, 4.6, 2), (SY0 - .2, -1, 9.5, SX1 - SX0 - .3, 3), (SY1 + .2, 1, 6.2, SX1 - SX0 - .3, 5))]; [card(f'ivy{i % 2}', (beside(SX0 + dock.uniform(.6, 16)), SY0 - .28, z1 + .1), Xa, -Ua, dock.uniform(1.4, 2.4), dock.uniform(1.0, 2.6), -Fa * .1) for i in range(7)]
    finish('Shed', (SX0, SY0, -2), (-42, SY1, 30))


# ------------------------------------------------------------------ the timber pier, and the ledge behind the shed
PX, PY0, PY1 = -83.0, 86.6, 91.0
def pier():
    deck(-62, SX1 + .3, SY1 - .1, 92.2); deck(-62, SX0 + .1, 67.1, SY1, QUAY); front((-62.2, 92), (-42, 92), QUAY, 3, (-52, 60), 'plaster_sea', 2.9, h0=4.6, h=3.1, bites=((6.5, 3.0, 5.0), (15.0, 2.2, 3.6)), lit=((4, 0),)); solidwall((-42.3, 88.9), (-42.3, 92.1), QUAY, QUAY + 4.7)
    coping((-62, 67.2), (-62, PY0), (-90, 75), bollards=(5.6, 14.0)); chainrail((-61.7, 67.2), (-61.7, PY0 - .1)); coping((-62, PY1), (-62, 92.2), (-90, 92), fender=9); chainrail((-61.7, PY1 + .05), (-61.7, 91.9))
    Q.fence((-61.6, 67.5), (SX0 - .1, 67.5), QUAY, 2.5); rails((-60.9, 67.6), (-60.9, 89))      # shut off from the landing: you see what lies there long before you can reach it
    # planks on beams, beams on piles; some boards have gone, none of them wide enough for a boot
    L_ = -62 - PX; n = round(L_ / .30)
    for i in range(n):
        x = -62 - (i + .5) * .30
        if dock.random() < .035: continue
        raw((.285, PY1 - PY0 + dock.uniform(-.12, .16), .08), (x, (PY0 + PY1) / 2 + dock.normal(0, .04), QUAY - .04 + dock.uniform(-.008, .006)), 'bark' if dock.random() < .3 else 'crate_wood', dock.normal(0, .5), bev=.01, density=32)
    for i in range(23):
        y = 84.3 + (i + .5) * .40
        if dock.random() > .04: raw((4.3, .385, .08), (PX - 1.9, y, QUAY - .035), 'crate_wood', dock.normal(0, .4), bev=.01, density=32)
    for y in (PY0 + .3, (PY0 + PY1) / 2, PY1 - .3): raw((L_ + 3.9, .22, .28), (-62 - L_ / 2 - 1.9, y, QUAY - .22), 'leather', bev=.03, density=32)
    for x in np.arange(-64, PX - 3.5, -3.2):
        raw((.26, PY1 - PY0 + .5, .26), (x, (PY0 + PY1) / 2, QUAY - .48), 'leather', bev=.03, density=32); [keep(rrod('pile', (x, y, -2.2), (x + dock.normal(0, .04), y, QUAY - .36), .16, 'bark', .145, 10, density=32)) for y in (PY0 + .2, PY1 - .2)]; keep(rrod('x', (x, PY0 + .2, -.1), (x, PY1 - .2, QUAY - .55), .05, 'leather', seg=6, density=32))
    for x in (PX - .1, PX - 3.8): [keep(rrod('pile', (x, y, -2.2), (x, y, QUAY - .1), .17, 'bark', seg=10, density=32)) for y in (84.5, 93.3)]; raw((.26, 9.2, .24), (x, 88.9, QUAY - .20), 'leather', bev=.03, density=32)
    col((L_ + .1, PY1 - PY0, .5), (-62 - L_ / 2, (PY0 + PY1) / 2, QUAY - .25)); col((4.3, 9.2, .5), (PX - 1.9, 88.9, QUAY - .25))
    chainrail((-62.1, PY1 - .15), (PX, PY1 - .15)); chainrail((-62.1, PY0 + .15), (-65.7, PY0 + .15)); chainrail((-67.5, PY0 + .15), (PX, PY0 + .15)); [chainrail(a, b) for a, b in (((PX, PY1 - .15), (PX, 93.3)), ((PX, 93.3), (PX - 3.9, 93.3)), ((PX - 3.9, 93.3), (PX - 3.9, 84.5)), ((PX - 3.9, 84.5), (PX, 84.5)), ((PX, 84.5), (PX, PY0 + .15)))]
    # the net hut at its end: three walls, a roof that falls to the sea side, and somebody's seat
    G = turn((PX - 2.2, 91.7, QUAY), 0); [raw((.27, .05, 2.3 + .0), G(-1.35 + .30 * i, 1.1, 1.15), 'oak' if i % 3 else 'paint_mint', bev=.006) for i in range(10)]; [raw((.05, .27, 2.3), G(s * 1.45, 1.0 - .30 * i, 1.15), 'oak' if (i + s) % 3 else 'paint_mint', bev=.006) for s in (-1, 1) for i in range(7)]; [raw((.10, .10, 2.5), G(s * 1.42, y, 1.25), 'leather', bev=.01) for s in (-1, 1) for y in (-1.0, 1.05)]; raw((3.0, .10, .12), G(0, -1.0, 2.46), 'leather', bev=.01); raw((3.0, .10, .12), G(0, 1.05, 2.40), 'leather', bev=.01)
    for i in range(6): raw((.56, 2.7, .035), G(-1.42 + .57 * i, .02, 2.56 + .012 * (i % 2)), 'rust' if i % 2 else 'steel_rust', pitch=-3, bev=0, density=32)
    col((2.9, .12, 2.4), G(0, 1.1, 1.2), name='COL_wood'); [col((.12, 2.2, 2.4), G(s * 1.45, 0, 1.2), name='COL_wood') for s in (-1, 1)]; col((3.2, 2.7, .1), G(0, 0, 2.58), name='COL_cam'); prop('box', G(-.95, .6, 0), 8); prop('box', G(-.95, .6, .342), -6); prop('bucket', G(1.1, .75, 0)); prop('amber', G(-.95, .6, .70)); city_bolt('CityBolt_nets', G(.35, .70, .46)); raw((.8, .5, .46), G(.35, .72, .23), 'crate_wood', bev=.02); col((.8, .5, .46), G(.35, .72, .23), name='COL_wood'); spot('bolt', G(.35, .15, 0), 0, name='CityBolt_nets')
    pendant(G(.5, -.3, 2.42), .30, 1.4, 7, up=.02); L.note(G(.95, .15, .008), 180, 'Her lamp is still lit. She was to leave on the morning tide with all of us aboard. At noon the crane set the last case down on the gangway and would not lift it again.', 'Under a stone in the net hut', 0)
    # behind the shed: a seat with a view and what somebody put aside
    bench((-60.0, 76.6, QUAY), 90); city_bolt('CityBolt_ledge', q_(-60.3, 70.2, .345)); prop('box', q_(-60.3, 69.4), 4); raw((.62, .44, .34), q_(-60.3, 70.2, .17), 'crate_wood', 5, bev=.015); col((.62, .44, .34), q_(-60.3, 70.2, .17), 5, name='COL_wood'); spot('bolt', q_(-60.3, 70.85), 180, name='CityBolt_ledge')
    mast(q_(-60.8, 89.9), 6.0, lit=True); coil(q_(-60.2, 81.0)); stack(q_(-46.0, 91.2), 0, (3, 2)); stack(q_(-43.6, 90.2), 90, (2, 2, 1)); [prop('keg', q_(x, y)) for x, y in ((-49.2, 91.0), (-49.9, 91.3), (-68.9, 90.4), (-69.6, 90.5), (-75.8, 87.2))]; prop('bucket', q_(-72.4, 90.5)); crate(q_(-78.7, 90.3), 12, .9, .7); crate(q_(-78.0, 90.45), -5, .7, .5)
    weeds(-61, -44, 91.0, 91.4, QUAY, 12, (.4, 1.0)); weeds(-59.5, -59.2, 68.5, 88, QUAY, 12, (.4, .9)); worn(-61, -44, 89.6, 91.3, QUAY, 9); worn(-61, -59.6, 69, 86, QUAY, 9, .5, (1.0, 1.5)); wall_marks((SX0 - .2, 68.5), (SX0 - .2, 88.5), (-1, 0, 0), QUAY + .2, QUAY + 4.6, 9); [card(f'ivy{i % 2}', (SX0 - .28, 68.5 + 2.1 * i, QUAY + 4.8), Fa, -Ua, 1.9, dock.uniform(1.2, 3.2), -Xa * .1) for i in range(9)]
    finish('Pier', (-87, 84.1, -2), (-59, 92.5, 30))


# ------------------------------------------------------------------ the freighter
BX, BY0, BY1, DECK_ = -66.9, 46.6, 82.0, 3.4; HB = 3.55
def beam(y):
    """Half her width at the deck: a pointed bow in the south, a round stern in the north."""
    a = (y - BY0) / 7.5; b = (BY1 - y) / 2.6; return HB * (min(1, max(0, a)) * (2 - min(1, max(0, a)))) ** .8 * (1 - (1 - min(1, max(0, b))) ** 2) ** .5
import bmesh
def outward(o):
    """Turns every face of the hull away from the ship's middle line. One far point to face would turn the last planks of the stern inside out."""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); flip = []
    for f in bm.faces:
        c = ROT.T @ np.array(f.calc_center_median()); n = ROT.T @ np.array(f.normal); d = c - np.array([BX, min(74, max(56, c[1])), c[2]])
        if n @ d < 0: flip.append(f)
    bmesh.ops.reverse_faces(bm, faces=flip); bm.to_mesh(me); bm.free(); return o
def ship():
    sheer = lambda y: .55 * max(0, (54 - y) / 7.4) ** 2; ys = np.concatenate([BY0 + 7.5 * np.linspace(0, 1, 9) ** 1.5, np.linspace(56, 78, 12), BY1 - 2.6 * (1 - np.linspace(0, 1, 8)[1:]) ** 1.8]); ny = len(ys) - 1; open_ = lambda y, s: s > 0 and 49.6 < y < 51.5
    gate = (49.72, 51.12); ys = np.sort(np.concatenate([ys[(ys < gate[0] - .15) | (ys > gate[1] + .15)], gate])); ny = len(ys) - 1; Y = lambda u: ys[int(round(u * ny))]
    for s in (-1, 1):
        side_ = lambda u, v: (lambda y, z: (np.array([BX + s * (beam(y) + .0) * (1 - .42 * max(0, (1.3 - z) / 3.4) ** 1.6), y + .9 * max(0, (DECK_ - z) / 5) * (min(1, max(0, (55 - y) / 7)) - .4 * min(1, max(0, (y - 76) / 5))), z]), (y, z)))(Y(u), -1.9 + (DECK_ + 1.9) * v); keep(outward(grid('hull', side_, ny, 8, 'rust', smooth=True))); keep(outward(grid('hull', lambda u, v: (side_(u, .62 + .38 * v)[0] + Xa * s * .02 + Fa * (.02 if Y(u) > 78 else -.02 if Y(u) < 52 else 0), side_(u, .62 + .38 * v)[1]), ny, 3, 'steel_rust', smooth=True)))
        mids = lambda u: (ys[int(u * ny)] + ys[min(ny, int(u * ny) + 1)]) / 2; stern = lambda y: y > (81.75 if s > 0 else 81.94); inside = lambda u, v: not (s > 0 and gate[0] < mids(u) < gate[1] or stern(mids(u)))      # open at the gangway amidships and at the one over the stern
        for k, look, mat in ((0, s * 60, 'steel_rust'), (-.07, -s * .01, 'paint_cream')): keep((face_to if k else lambda o, _: outward(o))(grid('bulwark', lambda u, v: (np.array([BX + s * max(0, beam(Y(u)) + k), Y(u), DECK_ - .02 + (1.02 + sheer(Y(u))) * v]), (Y(u), v)), ny, 1, mat, inside), (BX + look, 64, DECK_ + .5)))
        for y0, y1 in zip(ys, ys[1:]):
            a, b = np.array([BX + s * beam(y0), y0, DECK_]), np.array([BX + s * beam(y1), y1, DECK_]); mid = (a + b) / 2; d = b - a; l = np.linalg.norm(d)
            if s > 0 and gate[0] - .01 <= y0 and y1 <= gate[1] + .01: continue
            if stern((y0 + y1) / 2): continue
            if l > .05: keep(rrod('cap', a + Ua * (1.0 + sheer(y0)), b + Ua * (1.0 + sheer(y1)), .075, 'leather', seg=8, density=32)); col((l + .1, .16, 2.3), mid + Ua * 1.15, math.degrees(math.atan2(d[0], d[1])) + 90, name='COL_metal')
        for y in np.arange(53.5, 80, 1.9): keep(rrod('stan', (BX + s * (beam(y) - .07), y, DECK_ + .95), (BX + s * (beam(y) - .42), y, DECK_ + .02), .03, 'steel_rust', seg=5, density=32))      # the props that hold the bulwark up
        for y in np.arange(56, 78, 3.6): p = np.array([BX + s * beam(y), y, 2.55]); keep(rlathe('port', [(.15, 0), (.24, 0), (.24, .06), (.18, .08)], p, Xa * s, 'patina', 14)); keep(rlathe('port', [(.01, .01), (.17, .01), (.17, .04), (.01, .05)], p, Xa * s, 'pupil', 14))
    keep(face_to(grid('deck', lambda u, v: (np.array([BX + (2 * v - 1) * beam(Y(u)), Y(u), DECK_]), (BX + (2 * v - 1) * beam(Y(u)), Y(u))), ny, 6, 'crate_wood'), (BX, 64, 50))); col((7.3, 30.5, .5), (BX, 66.6, DECK_ - .25)); [col((w_, 2.4, .5), (BX, y_, DECK_ - .25)) for w_, y_ in ((6.9, 51.6), (5.9, 49.3), (4.2, 47.4))]; col((7.2, 34, 4.2), (BX, 64.5, DECK_ - 2.6)); [raw((.02, 24, .012), (BX + x, 65, DECK_ + .002), 'pupil', bev=0, density=32) for x in np.arange(-3.2, 3.3, .8)]
    # two hatches: a coaming, a beam down the middle, boards over it; the forward one stands open
    def hatch_(y, w, l, open__):
        for s in (-1, 1): raw((.10, l, .72), (BX + s * w / 2, y, DECK_ + .36), 'steel_rust', bev=.02, density=32); raw((w, .10, .72), (BX, y + s * l / 2, DECK_ + .36), 'steel_rust', bev=.02, density=32); [raw((.10, .05, .62), (BX + s * (w / 2 + .07), y + k * l * .3, DECK_ + .31), 'rust', bev=.01, density=32) for k in (-1, 0, 1)]
        raw((w, l, .03), (BX, y, DECK_ + .10), 'pupil', bev=0); n = round(l / .42); [raw((w + .04, .40, .07), (BX + dock.normal(0, .02), y - l / 2 + (i + .5) * l / n, DECK_ + .75), 'oak', dock.normal(0, .6), bev=.01, density=32) for i in range(n) if not (open__ and i in (1, 2, 4))]; col((w + .2, l + .2, .80), (BX, y, DECK_ + .40), name='COL_wood')
    hatch_(56.4, 3.0, 3.4, True); hatch_(74.4, 3.0, 3.6, False); stack((BX, 74.0, DECK_ + .785), 90, (2, 1)); prop('keg', (BX - .5, 75.4, DECK_ + .785))
    # her house between the hatches: plates on a coaming, a wheelhouse on top, the funnel behind it. The east side deck is blocked by the boat that came off its davits
    hx, h0, h1 = 1.72, 61.6, 69.4; z = DECK_; T = lambda x, y, zz: np.array([BX + x, y, z + zz], float)
    for s in (-1, 1): raw((.12, h1 - h0, 2.5), T(s * hx, (h0 + h1) / 2, 1.25), 'plaster_sand', bev=.02, density=32); col((.2, h1 - h0, 2.6), T(s * hx, (h0 + h1) / 2, 1.3), name='COL_metal')
    raw((2 * hx, .12, 2.5), T(0, h0, 1.25), 'plaster_sand', bev=.02, density=32); col((2 * hx, .2, 2.6), T(0, h0, 1.3), name='COL_metal'); raw((2 * hx + .5, h1 - h0 + .5, .12), T(0, (h0 + h1) / 2, 2.55), 'steel_rust', bev=.03, density=32)
    for s in (-1, 1): raw((1.10, .12, 2.5), T(s * (hx - .55), h1, 1.25), 'plaster_sand', bev=.02, density=32); col((1.10, .2, 2.6), T(s * (hx - .55), h1, 1.3), name='COL_metal')
    raw((1.3, .13, .42), T(0, h1, 2.29), 'plaster_sand', bev=.02, density=32); raw((2 * hx, .12, 2.5), T(0, h1 - 2.6, 1.25), 'paint_cream', bev=.02, density=32); col((2 * hx, .2, 2.6), T(0, h1 - 2.6, 1.3), name='COL_metal'); col((2 * hx + .5, h1 - h0 + .5, .15), T(0, (h0 + h1) / 2, 2.56), name='COL_cam')
    for s in (-1, 1):
        for i, y in enumerate((63.0, 64.6, 66.2, 68.0)): keep(rlathe('port', [(.17, 0), (.26, 0), (.26, .06), (.20, .08)], T(s * (hx + .05), y, 1.65), Xa * s, 'brass', 14)); keep(rlathe('port', [(.01, .01), (.19, .01), (.19, .04), (.01, .05)], T(s * (hx + .05), y, 1.65), Xa * s, 'lamp_warm' if (s, i) == (1, 1) else 'pupil', 14))
    lamp(T(hx + .8, 64.6, 1.6), WARM, 1.0, 5); part((2.9, 3.2, 2.1), T(0, 64.0, 3.66), 'plaster_sand', bev=.10, density=32); raw((3.5, 3.9, .12), T(0, 63.9, 4.76), 'steel_rust', bev=.03, density=32); [raw((.55, .05, .8), T(-.96 + .64 * i, 62.38, 3.95), 'pupil', bev=.01) for i in range(4)]; [raw((.05, .7, .8), T(s * 1.47, 63.2 + .95 * i, 3.95), 'pupil', bev=.01) for s in (-1, 1) for i in range(2)]
    keep(rlathe('fun', [(.72, 0), (.68, 3.2), (.78, 3.26), (.78, 3.5), (.62, 3.54)], T(0, 67.6, 2.6), unit(np.array([0, .10, 1])), 'rust', 20, 32)); keep(rlathe('fun', [(.72, 1.9), (.715, 2.7)], T(0, 67.6, 2.6), unit(np.array([0, .10, 1])), 'parade_ochre', 20, 32)); cable(T(-.4, 65.6, 4.8), T(-1.9, 66.9, 2.9), .3, 7); sparks(T(-1.9, 66.9, 2.85))
    # inside, from the stern: the mate's corner, and the ship's book
    part((1.0, .55, .05), T(-1.0, h1 - 2.1, .88), 'oak', bev=.01); [raw((.06, .5, .86), T(-1.0 + s * .44, h1 - 2.1, .43), 'oak', bev=.01) for s in (-1, 1)]; col((1.0, .55, .9), T(-1.0, h1 - 2.1, .45), name='COL_wood'); raw((1.5, .7, .42), T(.9, h1 - 2.1, .21), 'leather', bev=.03); raw((1.5, .68, .12), T(.9, h1 - 2.1, .48), 'quilt', bev=.03); col((1.5, .7, .55), T(.9, h1 - 2.1, .27), name='COL_wood'); pendant(T(0, h1 - 1.4, 2.45), .30, 1.3, 5, up=.03); prop('bottle', T(-1.35, h1 - 2.0, .905)); prop('cup', T(-.62, h1 - 2.05, .905)); L.note(T(-1.0, h1 - 2.1, .905), 0, 'Crew of eleven, all ashore for the parade. I stayed to mind the boiler. The music has not stopped for three days. The one with the crane looks over at me whenever I light the lamp.', "The mate's log")
    # the boat, half off its davits, lies across the east side
    bt = T(2.62, 65.9, 0); fn = lambda u, v: (lambda a, w: (bt + np.array([w * .62 * math.cos(math.pi * v), (u - .5) * 3.6, .55 - .50 * math.sin(math.pi * v) * (.4 + .6 * w) + .10 * abs(2 * u - 1) ** 2]), (3.6 * u, 1.6 * v)))(u, max(0.02, 1 - abs(2 * u - 1) ** 2.4)); o = grid('boat', fn, 12, 8, 'paint_cream', smooth=True); keep(face_to(o, bt + Ua * -40)); keep(face_to(grid('boat', lambda u, v: (fn(u, v)[0] + Ua * .03, fn(u, v)[1]), 12, 8, 'oak', smooth=True), bt + Ua * 40)); [raw((1.2 if y == 0 else 1.02, .2, .035), bt + np.array([0, y, .38]), 'oak', bev=.006) for y in (-.8, 0, .8)]; col((1.5, 3.4, 1.9), bt + Ua * .95, name='COL_wood')
    for y in (64.2, 67.7): p = T(3.25, y, 0); a = [p, p + Ua * 2.0, p + np.array([-.15, 0, 2.5]), p + np.array([-.6, 0, 2.75])]; [keep(rrod('dav', m, n_, .06, 'steel_rust', seg=8)) for m, n_ in zip(a, a[1:])]; cable(a[-1], bt + np.array([0, (y - 65.95) * .95, .58]), .0, 3, .016)
    # masts with their derricks, one of them down across the rail; shrouds to both sides
    for y, h, lit in ((59.6, 11.5, True), (71.3, 10.0, False)):
        a = T(0, y, 0); keep(rlathe('mast', [(.34, 0), (.34, .10), (.20, .16), (.17, h * .6), (.10, h)], a, Ua, 'leather', 12, 32)); col((.45, .45, 3), a + Ua * 1.5, name='COL_wood'); raw((1.6, .10, .10), a + Ua * h * .72, 'leather', bev=.02, density=32); [cable(a + Ua * h * .74 + Xa * s * .7, T(s * (beam(y + k) - .05), y + k, 1.0), .05, 4, .018) for s in (-1, 1) for k in (-.9, .9)]; keep(ball('ml', a + Ua * (h + .1), .15, 'lamp_warm' if lit else 'lamp_dead', seg=10)); lamp(a + Ua * (h - .4), WARM, 1.3, 12) if lit else None
    keep(rrod('derrick', T(0, 59.2, 1.2), T(.9, 53.2, 6.0), .11, 'leather', .07, 10, density=32)); cable(T(0, 59.6, 9.6), T(.9, 53.2, 6.0), .2, 6, .02); cable(T(.9, 53.2, 6.0), T(.9, 53.3, 2.6), .0, 3, .02); still('box', T(.9, 53.3, 1.6), 20, 1.4); [keep(rrod('sl', T(.9, 53.3, 2.65), T(.9 + a, 53.3 + b, 2.05), .014, 'pupil', seg=5)) for a, b in ((-.38, -.26), (.38, .26), (-.28, .33), (.28, -.33))]
    keep(rrod('derrick', T(-.3, 71.7, .5), T(-3.3, 79.6, 1.12), .11, 'leather', .07, 10, density=32)); col((.3, 8.5, 1.0), T(-1.8, 75.6, .5), math.degrees(math.atan2(-3.0, 7.9)), name='COL_wood')
    # forward: a windlass with its chains, and bitts at both ends
    keep(rrod('wind', T(-.9, 52.0, .5), T(.9, 52.0, .5), .20, 'rust', seg=14)); [(raw((.14, .6, .8), T(s * .55, 52.0, .4), 'steel_rust', bev=.03, density=32), keep(rlathe('dr', [(.34, -.06), (.34, .06), (.2, .06)], T(s * .85, 52.0, .5), Xa, 'rust', 16))) for s in (-1, 1)]; col((1.9, .7, .9), T(0, 52.0, .45), name='COL_metal'); [cable(T(s * .3, 51.8, .62), T(s * .5, 49.4, .02), .05, 7, .035) for s in (-1, 1)]
    for x, y in ((-2.6, 78.9), (2.5, 78.9), (-2.1, 53.4)): raw((.7, .3, .05), T(x, y, .03), 'rust', bev=.01); [keep(rlathe('bitt', [(.11, 0), (.11, .42), (.15, .45), (.15, .52), (.03, .54)], T(x + s * .2, y, .03), Ua, 'steel_rust', 12)) for s in (-1, 1)]; col((.7, .32, .55), T(x, y, .28), name='COL_metal')
    cable(T(2.5, 78.9, .3), q_(-60.75, 83.2, .45), .3, 9, .035); cable(T(-2.1, 53.4, .3), T(-2.95, 52.6, .95), .0, 2, .035); cable(T(1.4, 48.4, 1.15), q_(-60.75, 46.8, .5), .35, 9, .035)
    # the two gangways: boards on stringers with cleats, ropes on stanchions at their sides
    def gangway(a, b, w):
        a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); f = unit(d * [1, 1, 0]); t = np.cross(f, Ua); yaw = math.degrees(math.atan2(f[0], f[1])); p = -math.degrees(math.asin(d[2] / l)); n = round(l / .30)
        for i in range(n): raw((w, .285, .05), a + d * (i + .5) / n, 'crate_wood', yaw, p, bev=.008, density=32); (raw((w * .9, .05, .03), a + d * (i + .5) / n + Ua * .04, 'leather', yaw, p, bev=.005) if i % 2 else None)
        for s in (-1, 1): keep(rrod('str', a + t * s * (w / 2 - .1) - Ua * .09, b + t * s * (w / 2 - .1) - Ua * .09, .07, 'leather', seg=8, density=32)); tops = [a + d * u + t * s * (w / 2 - .03) for u in (.02, .34, .66, .98)]; [keep(rrod('stn', p_ - Ua * .05, p_ + Ua * 1.0, .022, 'steel_rust', seg=6)) for p_ in tops]; [cable(p_ + Ua * .97, q__ + Ua * .97, .06, 4, .018) for p_, q__ in zip(tops, tops[1:])]; col((.10, l, 1.6), (a + b) / 2 + t * s * (w / 2 + .03) + Ua * .8, yaw, p, name='COL_wood')
        col((w, l, .20), (a + b) / 2 - Ua * .085, yaw, p, name='COL_wood')
    gangway((BX + .3, PY0 + .25, QUAY + .03), (BX + .3, BY1 - .9, DECK_ + .04), 1.6); gangway((-58.7, 50.42, QUAY + .03), (BX + beam(50.42) - .25, 50.42, DECK_ + .04), 1.38)
    [stone((.34, .34, .16), q_(x, 50.42 + s * .5, .05), 'oak', bev=.02) for x in (-58.95,) for s in (-1, 1)]
    stack(T(-2.7, 58.6, 0), 90, (2, 1)); stack(T(2.7, 72.4, 0), 88, (2, 2)); [prop('keg', T(x, y, 0)) for x, y in ((2.75, 57.4), (2.8, 58.1), (-2.8, 69.9))]; coil(T(-2.5, 72.3, 0)); coil(T(1.9, 54.2, 0), .34)
    for i in range(16): y = dock.uniform(53, 80); decal((BX + dock.uniform(-.75, .75) * beam(y), y, DECK_), (0, 0, 1), dock.uniform(.9, 1.8), int(dock.integers(3)) if i % 3 else 'rust_decal', dock.integers(4) * 90) if not (54.3 < y < 58.5 or 61 < y < 70 or 72.2 < y < 76.5) else None
    for s in (-1, 1): [decal((BX + s * beam(y), y, dock.uniform(1.7, 2.7)), (s, 0, 0), dock.uniform(1.2, 1.9), 'rust_decal', 180) for y in np.arange(55.5, 78, 2.9)]; weeds(BX + s * 3.1 - .2, BX + s * 3.1 + .2, 55, 79, DECK_, 8, (.25, .6))
    [moss_pad(T(x, y, 0), .36, 5, .4) for x, y in ((-2.7, 61.0), (2.6, 76.8), (-1.3, 79.6), (-2.5, 66.4))]
    finish('Ship', (-70.9, 46.0, -2), (-62.65, 83.6, 30))


# ------------------------------------------------------------------ the harbor office with the punch clock
def office():
    x0, x1, y0, y1, h = -48.0, -42.25, 37.6, 43.6, 3.1; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2; deck(x0, -41.9, y0 - .1, y1 + .1, QUAY, 'flagstone')
    solidwall((x0, y1), (x1, y1), QUAY, QUAY + h, (), 'plaster_sea', .30); solidwall((x0, y0), (x1, y0), QUAY, QUAY + h, (), 'plaster_sea', .30); solidwall((x0, y0), (x0, y1), QUAY, QUAY + h, ((1.5, 4.5, 2.5),), 'plaster_sea', .30); solidwall((x1 - .5, y0), (x1 - .5, y1), QUAY, QUAY + h, (), 'plaster_sea', .2)
    # a flat roof of boards on joists, felt on top, an eave towards the water on two iron brackets
    [raw((.14, y1 - y0 + .2, .18), (x, ym, QUAY + h - .04), 'leather', bev=.01, density=32) for x in np.linspace(x0 + .3, x1 - .9, 6)]; stone((x1 - x0 + 1.5, y1 - y0 + .7, .16), (xm - .55, ym, QUAY + h + .13), 'steel_rust', bev=.03, cut=3); [raw((.08, y1 - y0 + .7, .22), (x, ym, QUAY + h + .12), 'patina', bev=.01, density=32) for x in (x0 - 1.28,)]; [raw((x1 - x0 + 1.5, .08, .22), (xm - .55, y, QUAY + h + .12), 'patina', bev=.01, density=32) for y in (y0 - .33, y1 + .33)]; [keep(rrod('br', (x0 - .15, y, QUAY + h - .75), (x0 - 1.15, y, QUAY + h + .04), .03, 'steel_rust', seg=7)) for y in (y0 + .6, y1 - .6)]; col((x1 - x0 + 1.5, y1 - y0 + .7, .3), (xm - .55, ym, QUAY + h + .15), name='COL_cam')
    signboard('sign_tram', (x0 - .20, ym, QUAY + 2.82), 270, 2.6, .38)
    k = np.array([-45.2, y1 - .17, QUAY]); clock(k); L.console_(k, h - .1); spot('clock', k + [0, -1.16, 0], 0, name='Harbor office'); pendant((-45.2, 41.2, QUAY + h - .13), .42, 2.6, 11, up=.02); lantern(np.array([x0 - .16, y1 - .55, QUAY + 2.45]), 270, True, 2.2, 12)
    # the harbor master's desk under a board of hooks for keys that were never fetched
    G = turn(q_(-43.27, 39.2), 90); part((1.7, .75, .05), G(0, 0, .74), 'oak', 90, bev=.01); [part((.42, .68, .70), G(s * .58, 0, .36), 'oak', 90, bev=.01) for s in (-1, 1)]; col((1.7, .75, .77), G(0, 0, .385), 90, name='COL_wood'); prop('jar', G(.62, .1, .765)); prop('teapot', G(-.6, .1, .765)); prop('cup', G(-.3, -.1, .765)); L.stool(G(0, -.85, 0)); L.note(G(.1, .0, .765), 90, 'Berths one to four: empty. Berth five: one ship, no clearance, no crew. The yard: closed until the Stevedore has finished. Ask it yourself. I rang the bell for an hour and it only turned its head.', "The harbor master's last page")
    B = turn((x1 - .60, 39.2, QUAY + 1.75), 90); raw((1.3, .04, .7), B(0, -.03, 0), 'oak', 90, bev=.01); [keep(rrod('hook', B(-.5 + .2 * i, -.05, .18 - .3 * j), B(-.5 + .2 * i, -.10, .18 - .3 * j), .008, 'brass', seg=5)) for i in range(6) for j in range(2)]; [(keep(rrod('key', B(-.5 + .2 * i, -.095, .17 - .3 * j), B(-.5 + .2 * i, -.095, .05 - .3 * j), .009, 'brass', seg=5)), raw((.05, .012, .07), B(-.5 + .2 * i, -.095, .03 - .3 * j), 'paint_red', 90, bev=.004)) for i, j in ((0, 0), (1, 0), (3, 0), (4, 1), (5, 0), (2, 1))]
    bench((-45.6, y0 + .55, QUAY), 180); [prop('pot', q_(x, y)) for x, y in ((x0 - .55, y0 + .5), (x0 - .55, y1 - .25))]; prop('bucket', q_(-47.4, 43.0)); G = turn(q_(-47.3, 38.2), 0); prop('box', G(0, 0, 0), 5); flat_ = 0
    worn(x0 + .5, x1 - .6, y0 + .6, y1 - .8, QUAY, 9, .5, (.9, 1.5)); wall_marks((x0 + .4, y0 + .16), (x1 - .4, y0 + .16), (0, 1, 0), QUAY + .3, QUAY + 2.9, 3); weeds(x0 - .6, x0 - .3, y0, y0 + 1.1, QUAY, 3, (.4, .8)); [card(f'ivy{i % 2}', (x0 - 1.3, y0 + .5 + 1.5 * i, QUAY + h + .22), Fa, -Ua, 1.2, dock.uniform(.5, 1.0), -Xa * .1) for i in (0, 3)]
    finish('Office', (-48.1, 37.5, -2), (-42, 43.7, 30))


# ------------------------------------------------------------------ the south wharf, with a dead crane over it
def wharf():
    c = (-52, 60); deck(-62, -48, 35.8, TY0); deck(-48, -41.9, 35.8, 37.6); front((-42, 36), (-62.2, 36), QUAY, 3, c, 'plaster_rose', 2.9, h0=4.6, h=3.1, doors=(4,), shop=(), bites=((9.0, 3.2, 5.6), (17.0, 2.2, 4.0))); stone((.8, .9, 6.4), (-61.75, 36.2, QUAY + 3.2), 'limestone_wall', bev=.1, cut=2); col((.8, .9, 7), (-61.75, 36.2, QUAY + 3.5))
    coping((-62, 36), (-62, 39), (-90, 37), fender=9); chainrail((-61.7, 36.7), (-61.7, 39)); coping((-62, 45), (-62, TY0), (-90, 48), bollards=(1.9,)); chainrail((-61.7, 45), (-61.7, 49.72)); chainrail((-61.7, 51.12), (-61.7, 52.2))
    for x in (-60.9, -55.5): rails((x, 36.6), (x, TY0))
    b = q_(-58.2, 47.1); b = q_(-58.2, 41.9); portal_base(b, 2.7, 2.6, 6.4); crane_top(b, 28, 6.4, 11.5, 7.5, hook=5.2)
    cable(b + [0, 1.6, 6.3], b + [1.5, 3.3, 2.1], .5, 9); sparks(b + [1.5, 3.3, 2.05]); [card(f'ivy{i % 2}', b + [x, y, 6.5], Xa, -Ua, 1.5, dock.uniform(1.3, 3.0), Fa * .1) for i, (x, y) in enumerate(((-1.4, 1.8), (.9, 1.8), (1.5, -1.8), (-.4, -1.8)))]
    # goods that were to go aboard
    container(q_(-53.3, 37.75), 1, 'paint_mint'); stack(q_(-52.3, 51.5), 2, (3, 2, 1)); stack(q_(-50.1, 51.4), -3, (2, 2)); [prop('keg', q_(x, y)) for x, y in ((-53.9, 51.4), (-54.5, 51.6), (-54.3, 50.9), (-50.7, 37.4), (-50.9, 38.1))]; stack(q_(-48.8, 45.6), 90, (2, 1)); coil(q_(-60.0, 46.6)); G = handcart(q_(-53.0, 44.0), 120); filled(G(0, .3, .63), 120, 'bottle', 10); mast(q_(-49.2, 49.6), 6.2, lit=False)
    palm(q_(-49.3, 37.6), 4.8, (.3, .9)); moss_pad(q_(-49.3, 37.6), .6, 6, .35); heap((-56.2, 37.6), 1.4, 9, QUAY, against=((180, 1.4),)); heave(-60, -49, 38, 51, QUAY, 14); worn(-61, -48.6, 37.5, 51.6, QUAY, 42, .5, (1.3, 2.8)); weeds(-61, -49, 36.9, 37.4, QUAY, 12, (.4, 1.1)); weeds(-60.5, -48.5, 51.7, 52.1, QUAY, 9, (.4, .9)); weeds(-60, -50, 39, 50, QUAY, 10, (.25, .5))
    for x in (-55.1, -46.4): signboard('sign_rope', (x, 37.3, QUAY + 4.0), 90, 1.5, .36) if False else None
    finish('Wharf', (-62.6, 35.6, -2), (-48.1, 52.4, 30))


# ------------------------------------------------------------------ the mole and the yard at its end
MY0, MY1 = 39.0, 45.0; AX, AY = (-112.0, -82.0), (37.0, 63.0)
def mole():
    deck(-82.1, -62, MY0, MY1)
    for y, s in ((MY0, -1), (MY1, 1)): coping((-82, y), (-62, y), (-72, y + s * 20), bollards=(6, 14)); chainrail((-82, y - s * .3), (-64.9, y - s * .3))
    # the yard's gate: two piers, two iron leaves, the name over them
    for s in (-1, 1):
        p = np.array([-64, 42 + s * 2.55, QUAY]); stone((1.0, 1.0, 5.4), p + Ua * 2.7, 'limestone_wall', bev=.1, cut=2); stone((1.25, 1.25, .3), p + Ua * 5.5, bev=.07); stone((1.3, 1.3, .4), p + Ua * .2, bev=.07); col((1.1, 1.1, 6.0), p + Ua * 3); keep(ball('fin', p + Ua * 5.95, .36, 'limestone_plain', density=32)); n0 = len(H.parts); iron_leaf((-64, 42 + s * 2.0, QUAY), (-64, 42 + s * .03, QUAY), 3.4); L.loose('YardGate_%d' % (s > 0), n0)
        fence((-64, 42 + s * 3.0), (-64, 42 + s * 2.99 + s * .0), QUAY, 2.5) if False else None
    raw((.16, 4.4, .62), (-64, 42, QUAY + 4.6), 'steel_rust', bev=.02, density=32); signboard('sign_yard', (-63.88, 42, QUAY + 4.6), 90, 2.9, .44); col((.2, 4.2, 4.0), (-64, 42, QUAY + 2.0), name='COL_yardgate'); lantern(np.array([-63.48, 44.55, QUAY + 3.4]), 90, True, 1.4, 8)
    for x, lit in ((-70.5, True), (-77.5, False)): keep(rlathe('post', [(.14, 0), (.14, .10), (.07, .2), (.055, 3.2)], (x, MY1 - .75, QUAY), Ua, 'steel_rust', 10, 32)); keep(rlathe('cap', [(.05, 3.2), (.16, 3.25), (.17, 3.55), (.24, 3.6), (.05, 3.8)], (x, MY1 - .75, QUAY), Ua, 'patina', 12)); keep(ball('bulb', (x, MY1 - .75, QUAY + 3.40), .19, 'lamp_warm' if lit else 'lamp_dead', seg=12)); col((.26, .26, 3), (x, MY1 - .75, QUAY + 1.5), name='COL_metal'); lamp((x, MY1 - 1.1, QUAY + 3.0), WARM, 1.7, 9) if lit else None
    [prop('keg', q_(x, y)) for x, y in ((-70.3, 39.9), (-71.0, 39.8))]; stack(q_(-74.6, 44.2), 0, (2, 1)); coil(q_(-79, 40.3)); worn(-81, -65.5, 39.8, 44.2, QUAY, 14); weeds(-81, -66, 39.5, 39.8, QUAY, 8, (.3, .7)); weeds(-81, -66, 44.2, 44.5, QUAY, 8, (.3, .7)); heave(-80, -67, 40.5, 43.5, QUAY, 6)
    finish('Mole', (-82, 38.6, -2), (-62.6, 45.6, 30))
def yard():
    (x0, x1), (y0, y1) = AX, AY; deck(x0, x1, y0, y1)
    for a, b, look in (((x0, y0), (x1, y0), (-97, 0)), ((x0, y1), (x1, y1), (-97, 99)), ((x0, y0), (x0, y1), (-150, 50)), ((x1, y0), (x1, MY0), (-60, 38)), ((x1, MY1), (x1, y1), (-60, 54))): coping(a, b, look, bollards=())
    e = .3; [chainrail(a, b) for a, b in (((x1 - e, y0 + e), (x0 + e, y0 + e)), ((x0 + e, y0 + e), (x0 + e, y1 - e)), ((x0 + e, y1 - e), (x1 - e, y1 - e)), ((x1 - e, y1 - e), (x1 - e, MY1 - e)), ((x1 - e, MY0 + e), (x1 - e, y0 + e)))]
    for y in (45.6, 54.4): rails((x0 + 1, y), (x1 - 1, y))
    worn(x0 + 1, x1 - 1, y0 + 1, y1 - 1, QUAY, 60, .5, (1.5, 3.2)); weeds(x0 + .5, x1 - .5, y0 + .5, y0 + .9, QUAY, 14, (.3, .8)); weeds(x0 + .5, x1 - .5, y1 - .9, y1 - .5, QUAY, 14, (.3, .8)); heave(x0 + 3, x1 - 3, y0 + 3, y1 - 3, QUAY, 16)
    finish('Yard', (x0 - .6, y0 - .5, -2), (x1 - .05, y1 + .5, 30))



# ------------------------------------------------------------------ the far side of the water
def far():
    """Flat dark shapes in the mist: the breakwater with its light, hulks that lie aground, cranes that do not move any more."""
    for a, b in (((-165, 30), (-150, 62)), ((-150, 62), (-146, 104))): p, q = np.array(a, float), np.array(b, float); l = np.linalg.norm(q - p); stone((l, 5, 3.4), (*(p + q) / 2, .2), 'wall_core', math.degrees(math.atan2(*(q - p))) + 90, bev=.3, cut=3)
    at = np.array([-148, 76, 1.8]); keep(rlathe('light', [(2.6, 0), (2.2, .6), (1.5, 9.5), (2.0, 9.8), (2.0, 10.1), (1.1, 10.2), (1.1, 12.0), (1.5, 12.1), (.2, 13.4)], at, Ua, 'limestone_wall', 16, 32)); keep(rlathe('glow', [(1.13, 10.5), (1.13, 11.7)], at, Ua, 'lamp_warm', 16, 32))
    for x, y, yaw, l in ((-132, 92, 62, 30), (-128, 22, 110, 26)): G = turn((x, y, 0), yaw); stone((l, 6, 6.0), G(0, 0, .8), 'rust', yaw, 0, 7, .5, taper=.8, cut=2); part((6, 4.4, 5), G(-l * .28, 0, 5.4), 'plaster_sand', yaw, 0, 7, bev=.2, density=32); keep(rrod('m', G(l * .2, 0, 3), G(l * .2 + 1.6, 0, 15), .18, 'leather', seg=6, density=32)); keep(rlathe('f', [(1.0, 0), (.9, 5)], G(-l * .2, 0, 6), unit(np.array([.1, .05, 1])), 'rust', 12, 32))
    for x, y, yaw in ((-90, 128, 200), (-112, 126, 160)): stone((26, 11, 3.2), (x, y + 1, .0), 'wall_core', bev=.3, cut=2); portal_base((x, y, 1.6), 3.6, 3.0, 8, .4, False); crane_top((x, y, 1.6), yaw, 8, 15, 10, hook=7)
    for x, y, w, d, h, m in ((-58, 101, 13, 12, 16, 'plaster_sand'), (-72, 112, 12, 14, 12, 'plaster_sea'), (-52, 27, 20, 14, 15, 'limestone_wall'), (-70, 22, 13, 12, 11, 'plaster_sand'), (-80, 10, 16, 12, 18, 'plaster_sea')): stone((w, d, h + 3), (x, y, QUAY + h / 2 - 1.5), m, bev=.25, cut=2); stone((w + .6, d + .6, .6), (x, y, QUAY + h), bev=.15); [part((1.0, .2, 1.5), (x - w / 2 + 1.6 + i * 2.5, y + (d / 2 if y < 50 else -d / 2), QUAY + 5 + j * 3.2), 'pupil', bev=.02, density=32) for i in range(int((w - 1) / 2.5)) for j in range(int((h - 6) / 3.2)) if dock.random() < .85]; stone((w + 2, d + 2, 2.4), (x, y, QUAY - 1.25), 'limestone_wall', bev=.1)
    # the big crane everybody sees from the street: on a pier head of its own behind the yard, out of the boss's way
    c = (-124, 50, QUAY); stone((14, 15, 4.6), (-124, 50, QUAY - 2.3), 'wall_core', bev=.25, cut=3); n0 = len(H.parts); portal_base(c, 5.0, 5.0, 10, .46, False); L.loose('CraneBase', n0); n0 = len(H.parts); crane_top(c, 165, 10, 18, 13, True, 9.0); L.loose('CraneTop', n0)
    finish('Sea', (-175, 100, -3), (-120, 130, 60))


def water():
    o = grid('Water', lambda u, v: (np.array([-230 + 168.2 * u, -60 + 260 * v, SEA]), (u, v)), 6, 8, 'water'); face_to(o, (-100, 60, 90)); o.name = 'Water'; return o


def lid():
    """Shadow for what is only a front."""
    def b(x0, x1, y0, y1, z0, z1): return place(box('Lid', (x1 - x0, y1 - y0, z1 - z0), (0, 0, 0), 'col', bev=0, density=32), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return join([b(-41.6, -36, 30, 54, 0, 11), b(-41.6, -36, 63, 92, 0, 10), b(-62, -42, 29, 35.7, 0, 11), b(-62, -42, 92.4, 98, 0, 11)], 'Lid')


def build():
    material('col'); [f() for f in (quay, stairs_, shed, pier, ship, office, wharf, mole, yard, far)]; l = lid(); l.hide_render = True; Z_ = QUAY
    F = lambda kind, x, y, yaw, room, z=Z_, hold=0: dict(kind=kind, at=[x, y, z], yaw=yaw, room=room, **({'hold': hold} if hold else {}))
    info['foes'] += [F('Polisher', -56.6, 59.8, 60, 'Quay'),      # alone, with room around it
        # the shed: a drummer in the middle lane with a sweeper, a marksman by the far door
        F('Polisher', -52.6, 71.6, 190, 'Shed'), F('Drummer', -52.6, 82.4, 180, 'Shed'), F('Polisher', -49.0, 82.0, 200, 'Shed'), F('Courier', -46.0, 74.6, 250, 'Shed', hold=2.0),
        # a pack on the timber pier
        F('Scuff', -73.2, 88.0, 90, 'Pier'), F('Scuff', -74.3, 89.3, 100, 'Pier'), F('Scuff', -75.2, 88.2, 80, 'Pier'),
        # aboard: one at work aft, a marksman on the forward deck
        F('Polisher', BX + 1.0, 78.4, 10, 'Ship', DECK_), F('Courier', BX - 1.9, 54.6, 0, 'Ship', DECK_, 1.5),
        # the south wharf: the last group before the clock
        F('Drummer', -54.2, 47.4, -60, 'Wharf'), F('Polisher', -56.4, 49.0, -80, 'Wharf'), F('Polisher', -52.6, 41.0, 20, 'Wharf'),
        # the boss in the middle of its quay (Stevedore.cs), facing the mole
        F('Stevedore', -97, 50, 90, 'Yard')]
    info['route'] = [[-30, 58.5, STREET], [-45, 58.6, STREET], [-51, 58.6, Z_], [-52, 65.5, Z_], [-52, 70, Z_], [-52.6, 77, Z_], [-54.6, 83, Z_], [-55, 90.3, Z_], [-64, 88.8, Z_], [-66.6, 87.6, Z_], [-66.6, 81, DECK_], [-69.5, 72, DECK_], [-69.5, 62, DECK_], [-68.9, 59.4, DECK_], [-65.2, 53.6, DECK_], [-64.5, 50.4, DECK_], [-57.5, 50.4, Z_], [-51, 42, Z_], [-46, 41, Z_], [-49.0, 41, Z_], [-48.4, 46.2, Z_], [-44.6, 48, Z_], [-44.6, 51.4, STREET - .2]]
    return L.rooms + H.pieces, None


VIEWS = {'street': ((-36, 58.6, 5.1), (-60, 57.5, 4.5)), 'terrace': ((-44.2, 59.2, 5.0), (-97, 50, 9)), 'landing': ((-50.5, 57.6, 3.3), (-56, 75, 4)), 'landing2': ((-60.2, 65.0, 3.4), (-44, 54, 3.4)), 'fence': ((-52.5, 55.6, 3.3), (-47, 41, 3)), 'shed': ((-52.3, 68.2, 3.3), (-51.5, 86, 3.4)), 'shed2': ((-55.2, 87.6, 3.4), (-47, 70, 3.6)), 'pier': ((-61.0, 89.6, 3.4), (-85, 88, 2.8)), 'pier2': ((-83.5, 88.2, 3.4), (-64, 76, 5)), 'hut': ((-84.4, 87.6, 3.3), (-85.2, 92, 2.6)), 'ledge': ((-60.3, 84.6, 3.3), (-60.4, 68, 2.6)), 'aft': ((-66.6, 81.0, 5.1), (-67, 66, 5.3)), 'fore': ((-69.2, 61.0, 5.1), (-64.5, 48, 4.4)), 'house': ((-65.9, 70.7, 5.1), (-67.3, 66.6, 4.5)), 'wharf': ((-59.2, 50.4, 3.4), (-47, 41, 3.2)), 'wharf2': ((-49.6, 39.2, 3.4), (-61, 50, 4.5)), 'office': ((-50.9, 40.2, 3.3), (-44, 41.6, 2.9)), 'office2': ((-46.6, 39.2, 3.2), (-44.6, 43.4, 3.0)), 'steps': ((-45.9, 45.4, 3.3), (-44.4, 52.6, 4.4)), 'mole': ((-58.6, 42.2, 3.4), (-97, 50, 9)), 'arena': ((-84, 42.5, 3.4), (-104, 54, 4)), 'high': ((-30, 20, 46), (-72, 66, 0)), 'high2': ((-118, 84, 40), (-66, 60, 0))}
PLAIN.update({'wood': (.16, .13, .10), 'lamp_warm': (1, .74, .42), 'water': (.03, .06, .06)})
if __name__ == '__main__':
    reset(); [material(n, emit=e) for n, e in (('lamp', (.75, .95, .88)), ('lamp_warm', (1, .70, .36)))]; objs, _ = build()
    for o in objs:
        for sl in o.material_slots:
            if sl.material and sl.material.name in ('limestone_plain', 'limestone_trim'): sl.material = material(sl.material.name + '_old')
    print('triangles', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs})
    if len(sys.argv) > 1:
        from PIL import Image
        water()
        for o in bpy.data.objects: o.hide_render = o.name.startswith(('COL_', 'Lid'))
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.render.resolution_x, sc.render.resolution_y = 800, 450; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = float(os.environ.get('EXPOSE', .6))
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .21, .20, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
        l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = .6; l.data.color = (.95, .85, .70); l.rotation_euler = Vector(ROT @ unit(np.array([.38, .15, 1.0]))).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(l)
        for l in info['lamps']: d = bpy.data.lights.new('l', 'POINT'); d.energy = l['power'] * 42; d.color = l['colour']; d.shadow_soft_size = .15; o = bpy.data.objects.new('l', d); o.location = Vector(ROT @ np.array(l['at'])); sc.collection.objects.link(o)
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.lens = 20; cam.data.clip_end = 400; sc.collection.objects.link(cam); sc.camera = cam; ims = []; names = sys.argv[2].split(',') if len(sys.argv) > 2 else list(VIEWS)
        if os.environ.get('BLEND'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['BLEND'], compress=False); json.dump(VIEWS, open(os.environ['BLEND'] + '.json', 'w')); sys.exit()
        for n in names: a, b = (Vector(ROT @ np.array(v, float)) for v in VIEWS[n]); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); f = '/tmp/_h%d.png' % os.getpid(); sc.render.filepath = f; bpy.ops.render.render(write_still=True); ims.append(Image.open(f).convert('RGB'))
        s = Image.new('RGB', (1600, 450 * -(-len(ims) // 2))); [s.paste(im, (i % 2 * 800, i // 2 * 450)) for i, im in enumerate(ims)]; s.save(sys.argv[1])
    else:
        L.bake(objs); L.clear_props(); water(); A = os.path.join(TEX, '..', 'World'); export(os.path.join(A, 'Docks.fbx'), anim=False); info['route'] = [dict(at=q) for q in info['route']]; info['views'] = [dict(name=n, eye=list(a), look=list(b)) for n, (a, b) in VIEWS.items()]; json.dump(info, open(os.path.join(A, 'Docks.json'), 'w'), indent=1)
