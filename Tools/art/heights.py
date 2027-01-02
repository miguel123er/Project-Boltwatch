"""Cathedral Heights: the stepped street behind the square's northern gate, up and narrow to the cathedral that is seen from everywhere. Run: python heights.py [preview.png [view,view]]
Same coordinates as square.py. North of y 83. Heights are given as h, metres above the square.

Looked up before building: stepped streets have low broad steps in short flights, and every house on them stands on its own level; a flying buttress is a pier away from the wall, weighed down by a pinnacle,
and a quarter arch that leans on the wall high up, with a straight sloping cap on top; a portal is a door at the back of several arches, each one wider and further out than the last, under a gable;
the lift is built like Lisbon's Santa Justa lift: an iron tower on four paired columns, lattice beams and Gothic arches at every storey, a look-out on top and a girder bridge to the hill."""
import sys
import square as Q
from square import *
from square import _part, _rod, _lathe

rng = np.random.default_rng(1884); H.rng = L.rng = Q.rng = rng
own = np.random.default_rng(12)               # dice for what is only mine
X3 = lambda x, y, h=0.0: np.array([x, y, S + h], float)
BX, BY = 12.9, 91.4                           # the middle of the lift
YH, LH, UH = 10.0, 5.0, 8.0                    # the cathedral yard, the lower ledge, the upper one


def sheet(p, q, z0, z1, to, mat='limestone_wall', cell=1.2):
    """A plain wall face, seen from `to`. Nothing solid."""
    p, q = np.array([*p, 0], float), np.array([*q, 0], float); l = np.linalg.norm(q - p); keep(face_to(grid('s', lambda u, v: (p + (q - p) * u + Ua * (z0 + (z1 - z0) * v), (l * u, z0 + (z1 - z0) * v)), max(1, round(l / cell)), max(1, round((z1 - z0) / cell)), mat), np.array(to, float)))


def scarp(p, q, h0, h1, inside, bay=3.7, ends=True):
    """A retaining wall with sloping piers that lean against the hill, as tall ones need them. inside: a point in front of it."""
    wall(p, q, S + h0, S + h1, inside, course=S + h1 - .28); p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm(q - p); t = (q - p) / l; n = np.array([-t[1], t[0]]); n = n if (np.array(inside) - p) @ n > 0 else -n; yaw = math.degrees(math.atan2(-n[0], -n[1])); k = max(1, round(l / bay)); tall = h1 - h0
    for i in range(0 if ends else 1, k + 1 if ends else k):
        s = min(max(l * i / k, .35), l - .35); c = np.array([*(p + t * s), 0])
        for z, hh, d in ((0, tall * .48, .66), (tall * .48, tall * .34, .40)):
            m = c + np.array([*n, 0]) * d / 2 + Ua * (S + h0 + z); stone((.66, d, hh), m + Ua * hh / 2, 'limestone_wall', yaw, bev=.05, cut=2); w_ = c + np.array([*n, 0]) * (d / 2 + .02) + Ua * (S + h0 + z + hh); stone((.78, d + .16, .16), w_ + Ua * .03, 'limestone_trim', yaw, pitch=18, bev=.03)
        col((.66, .66, tall * .5), c + np.array([*n, 0]) * .33 + Ua * (S + h0 + tall * .25), yaw)
    N_ = np.array([*n, 0])
    for i in range(max(1, int(l / 2.2))):
        s = own.uniform(.06, .94) * l
        if min(abs(s - l * j / k) for j in range(k + 1)) < .6: continue
        card(f'ivy{own.integers(2)}', np.array([*(p + t * s), 0]) + N_ * .16 + Ua * (S + h1 - .15), np.array([*t, 0]), -Ua, own.uniform(1.5, 2.4), min(own.uniform(1.8, 4.6), tall - .3), N_ * .12)
    wall_marks(p, q, N_, S + h0 + .4, S + h1 - .6, max(2, int(l / 2.5)), .5)


def roof(x0, x1, y0, y1, h, rise, seed, gone=.22, along='x', mat='terracotta'):
    """A tiled roof with a ridge: rafters, and tiles with holes where they have slid off. Under it dark boards, so that nobody looks into nothing."""
    g = np.random.default_rng(seed); rag = H._fb(seed); z = S + h; o = .35; flip_ = along != 'x'
    if flip_: x0, x1, y0, y1 = y0, y1, x0, x1
    W = lambda a, b, c: np.array([b, a, c]) if flip_ else np.array([a, b, c]); l, w = x1 - x0, y1 - y0; m = (y0 + y1) / 2; rows = 7; n = max(4, round(l / .55))
    for s in (-1, 1):
        f = lambda u, v, s=s: (W(x0 - o + (l + 2 * o) * u, m + s * (w / 2 + o) * (1 - v), z - .25 * o + (rise + .25 * o) * v), ((l + 2 * o) * u, math.hypot(w / 2, rise) * v)); there = lambda u, v: rag(u * n * .55 + 7 * s, v * rows * .6 + 31) < 1 - gone
        keep(face_to(grid('tiles', f, n, rows, mat, there), W((x0 + x1) / 2, m + s * w, z + rise + 30))); keep(face_to(grid('boards', lambda u, v: (f(u, v)[0] - Ua * .30, f(u, v)[1]), 4, 2, 'pupil'), W((x0 + x1) / 2, m + s * w, z + rise + 30)))
        for i in range(max(3, round(l / .9)) + 1): u = i / max(3, round(l / .9)); keep(_rod('rafter', f(u, 0)[0] - Ua * .10, f(u, 1)[0] - Ua * .10, .05, 'leather', seg=5, density=32))
    for i in range(round((l + 2 * o) / .5)): (g.random() < .86) and _part((.52, .24, .14) if not flip_ else (.24, .52, .14), W(x0 - o + .5 * (i + .5), m, z + rise + .03), mat, bev=.05, density=32)
    for e, sg in ((x0, -1), (x1, 1)): keep(face_to(grid('gable', lambda u, v: (W(e, m + (u - .5) * w * (1 - v), z + rise * v - .05), (w * u, rise * v)), 6, 4, 'plaster_sand'), W(e + sg * 20, m, z)))


def iron_rail(pts, h=1.0, side=None):
    """An iron handrail on posts that follows a stair. Solid."""
    pts = [np.array(p, float) for p in pts]
    for a, b in zip(pts, pts[1:]):
        d = b - a; l = np.linalg.norm(d); n = max(1, round(l / 1.1)); yaw = math.degrees(math.atan2(d[0], d[1]))
        for z in (h, h * .52): keep(_rod('rail', a + Ua * z, b + Ua * z, .026, 'steel_rust', seg=8, density=32))
        for i in range(n + 1): p = a + d * i / n; keep(_rod('post', p - Ua * .05, p + Ua * (h + .02), .024, 'steel_rust', seg=7, density=32)); keep(ball('knob', p + Ua * (h + .04), .042, 'patina', seg=8))
        # upright at both ends and as steep as the stair: a turned box leaned the wrong way and left both ends open
        run = math.hypot(d[0], d[1]); o = col((.10, run + .06, h + .1), (a + b) / 2 + Ua * (h + .1) / 2, yaw, name='COL_metal'); flat = np.array([d[0], d[1], 0]) / run; mid = (a + b) / 2
        for v in o.data.vertices: v.co.z += float((ROT.T @ np.array(v.co) - mid) @ flat) * d[2] / run


def washing(a, b, n=4):
    """A line across the lane with the flags of the city's hundredth birthday on it. Nobody took them down."""
    a, b = np.array(a, float), np.array(b, float); cable(a, b, .25, 8, .010); d = unit(b - a); f = lambda u: a + (b - a) * u - Ua * .25 * 4 * u * (1 - u)
    for i in range(n): w, l = own.uniform(.5, .9), own.uniform(.6, 1.2); card(f'banner{0 if i % 2 else 1}', f((i + .7) / (n + .4)), d, -Ua, w, l, np.cross(d, Ua) * .05, n=3)


# ------------------------------------------------------------------ the foot of the hill and the stepped street
def climb():
    c = (0, 88); ground(-6.6, 6.6, 82.9, 87, S, 'setts'); ground(-6.6, 8.5, 87, 91, S, 'setts'); ground(8.5, 17, 87, 95, S, 'setts')
    # behind the houses of the square: their blind backs, so that nobody sees the stage from behind
    for x0, x1, t_, m in ((-20, -6.6, 11.6, 'plaster_sand'), (6.6, 20.6, 12.8, 'plaster_rose')):
        stone((x1 - x0, .8, t_), ((x0 + x1) / 2, 86.6, S + t_ / 2), m, bev=.08, cut=3); col((x1 - x0, .8, t_), ((x0 + x1) / 2, 86.6, S + t_ / 2))
        for i in range(int((x1 - x0) / 1.1)):
            a = own.uniform(.5, 1.5)
            if own.random() < .8: stone((1.15, .76, a), (x0 + 1.1 * (i + .5), 86.6, S + t_ + a / 2 - .05), m if i % 3 else 'wall_core', 0, 0, 0, .06)
    for s in (-1, 1): front((s * 6.6, 83.3), (s * 6.6, 86.9), S, 3, c, 'plaster_sea', 3.6, h0=3.6, h=3.0, bites=((1.8, 1.5, 2.4),))
    front((6.9, 87), (17, 87), S, 2, (12, 92), 'plaster_rose', 3.3, h0=3.4, h=3.0, doors=(1,), bites=((7.5, 2.0, 1.6),))
    front((-6.6, 87), (-6.6, 91), S, 3, c, 'plaster_sea', 4.0, h0=3.6, h=3.0, doors=(0,), bites=((2.0, 1.4, 2.0),)); front((-6.6, 91), (-4, 91), S, 3, c, 'plaster_sea', 2.6, h0=3.6, h=3.0, bites=((1.6, 1.0, 2.0),))
    # the street: eighteen low steps, and each pair of houses a level higher than the last
    steps((0, 91), 0, 8.1, 18, 3.0 / 18, .36, S); y1 = 91 + 18 * .36; ground(-4, 4, y1 - .05, 100, S + 3, 'setts')
    for a, b, z, n_, m in ((91, 94.3, 0, 3, 'plaster_sea'), (94.3, 97.5, 1.5, 2, 'plaster_sand')): front((-4, a), (-4, b), S + z, n_, c, m, 3.3, h0=3.9, h=3.0, bites=((1.6, 1.2, 1.9),))
    for a, b, z, n_, m in ((91, 94.3, 0, 3, 'plaster_rose'), (94.3, 97.5, 1.5, 2, 'plaster_sand'), (97.5, 100, 3, 2, 'plaster_rose')): front((4, a), (4, b), S + z, n_, c, m, 3.3, h0=3.9, h=3.0, bites=((1.4, 1.1, 1.8),))
    front((4, 91), (8.5, 91), S, 3, (6, 88), 'plaster_rose', 2.25, h0=3.9, h=3.0, doors=(1,), bites=((3.4, 1.0, 1.8),)); front((8.5, 91), (8.5, 100), S, 3, (14, 92), 'plaster_rose', 3.0, h0=3.9, h=3.0, bites=((3.0, 1.5, 2.4),))
    roof(4, 8.5, 91, 99.9, 9.9, 2.2, 5, along='y'); iron_rail([X3(0, 91.2, .12), X3(0, y1 - .1, 2.96)])      # a handrail down the middle, as broad stepped streets have them
    # the great stair to the cathedral has come down; what is left of it still shows where one was meant to go
    scarp((-12, 100), (4, 100), 3, YH, (0, 90)); stone((6.4, 1.1, .5), (.4, 99.5, S + 3.25), 'limestone_trim', bev=.05, cut=3); col((6.4, 1.1, .5), (.4, 99.5, S + 3.25))
    for i in range(5): stone((2.2 - .1 * i, .9, .17), (-2.9 + .36 * i, 99.5, S + 3.1 + .17 * i), 'limestone_plain' if i % 2 else 'limestone_trim', 0, own.normal(0, 2), own.normal(0, 2), .03)
    for i in range(3): stone((1.8, .8 - .15 * i, .24), (2.3 + .1 * i, 99.75 + .06 * i, S + 9.0 + .2 * i), 'limestone_trim', 0, 0, own.normal(0, 3), .04)
    heap((.6, 99.0), 1.5, 15, S + 3, against=((0, 1.0),)); heap((3.0, 98.6), .8, 6, S + 3, against=((90, 1.0),))
    # the yard in front of the lift, its hill and its little wild garden above
    front((17, 87), (17, 95), S, 3, (12, 91), 'plaster_sand', 2.7, h0=3.9, h=3.0, doors=(1,), bites=((5.5, 1.8, 3.4),)); scarp((8.5, 95), (17, 95), 0, LH, (12, 90), 4.2); ground(8.5, 17, 95.2, 100, S + LH, 'setts'); scarp((8.5, 100), (17, 100), LH, YH, (12, 90), 4.2); rail((8.9, 95.3), (16.7, 95.3), S + LH)
    palm(X3(15.4, 97.6, LH), 5.2, (.5, -.6)); palm(X3(9.9, 98.2, LH), 3.4, (-.2, -.5), 9); weeds(8.9, 16.6, 95.8, 99.6, S + LH, 18, (.5, 1.2)); [moss_pad(X3(x, y, LH + .02), .5, 5, .4) for x, y in ((11, 97), (14.2, 99))]; heap((16.0, 99.0), 1.0, 7, S + LH)
    # light and life: one lantern that still burns beside the steps, its twin gone dark; the gate-keeper's chair by the lift
    for x, yaw, on in ((-6.57, 90, True), (6.57, 270, False)): lantern(X3(x, 88.8 if x < 0 else 85.0, 3.4), yaw, on, 2.3, 9)
    lantern(X3(-3.97, 97.2, 5.9), 90, True, 2.1, 9); lantern(X3(16.97, 93.4, 3.5), 270, True, 2.0, 8)
    cable(X3(3.9, 95.5, 7.6), X3(2.6, 96.3, 4.2), .3, 8); sparks(X3(2.6, 96.3, 4.2)); cable(X3(-6.5, 90.6, 6.6), X3(3.9, 91.7, 7.0), .5, 9, .016); cable(X3(6.5, 84.2, 5.8), X3(5.4, 84.8, 2.0), .3, 8); sparks(X3(5.4, 84.8, 2.0))
    G = turn(X3(-5.4, 84.4), 90); filled(G(0, 0, 0), 84, 'amber', 10); prop('keg', X3(-5.9, 85.6)); prop('keg', X3(-5.5, 86.1)); prop('pot', X3(7.2, 90.5)); prop('pot', X3(-3.5, 98.2, 3)); prop('box', X3(16.3, 88.1), 10); prop('box', X3(16.35, 88.1, .34), -8); prop('bottle', X3(16.2, 88.0, .68)); chair(X3(15.9, 93.7), 250); prop('teapot', X3(15.3, 94.3, 0))
    L.note(X3(6.15, 90.2, .012), 200, 'To the cathedral: four hundred and ten steps, or the lift. The lift is for the old and for the ringers. Please send it back down.', 'At the foot of the hill', 0)
    signboard('sign_heights', X3(3.72, 92.6, 3.35), 270, 2.0, .36)
    worn(-6, 6, 83.6, 90.5, S, 16, .5); worn(9, 16.5, 87.8, 94.5, S, 12, .5); worn(-3.6, 3.6, 97.8, 99, S + 3, 5, .6, (.9, 1.6)); heave(-5.6, 5.8, 84, 90, S, 10); heave(9.2, 16, 88, 94, S, 9); weeds(-6.3, -5.9, 83.6, 90.6, S, 6, (.4, .8)); weeds(4.4, 8.3, 90.4, 90.8, S, 5, (.4, .8)); weeds(8.8, 16.6, 94.2, 94.7, S, 8, (.4, .9)); [fern_at(X3(s * own.uniform(3.4, 3.8), 91 + 6.4 * u, 3 * u + .05), own.uniform(.35, .7), rng) for s in (-1, 1) for u in (.1, .3, .55, .8)]
    lift(); finish('Climb', (-6.9, 83.5, 2), (17.2, 99.9, 30))


def lift():
    """The iron lift. Its cabin, its two gates and nothing else move (Lift.cs)."""
    W = 1.62; z0, top = S, S + YH; roof_ = top + 3.3; C = lambda x, y, z: np.array([BX + x, BY + y, z], float)
    stone((4.3, 4.3, .5), C(0, 0, S - .23), 'limestone_trim', bev=.04, cut=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for dx, dy in ((0, 0), (.24 * sx, 0)): keep(lathe('column', [(.17, 0), (.17, .22), (.095, .32), (.08, YH + 2.9), (.14, YH + 3.05), (.14, YH + 3.3)], C(sx * W + dx, sy * W + dy, z0), Ua, 'steel_rust', 10, 32))
            col((.50, .30, YH + 3.3), C(sx * (W + .12), sy * W, z0 + (YH + 3.3) / 2), name='COL_metal')
    levels = [0, YH / 3, 2 * YH / 3, YH, YH + 3.1]
    for a, b in zip(levels, levels[1:]):
        for s in (-1, 1):
            # a lattice beam under every storey, on all four sides, and a pointed arch that carries it
            for p, q in ((C(-W, s * W, 0), C(W, s * W, 0)), (C(s * W, -W, 0), C(s * W, W, 0))):
                if b < YH + 1 or True:
                    for z in (b - .42, b - .06): keep(_rod('chord', p + Ua * (z0 + z), q + Ua * (z0 + z), .035, 'steel_rust', seg=6, density=32))
                    for i in range(6): u, v = p + (q - p) * i / 6, p + (q - p) * (i + 1) / 6; keep(_rod('x', u + Ua * (z0 + b - (.42 if i % 2 else .06)), v + Ua * (z0 + b - (.06 if i % 2 else .42)), .018, 'rust', seg=5, density=32))
                rib_arch(p + Ua * (z0 + b - 1.05), q + Ua * (z0 + b - 1.05), .60, .07, 'patina')
            # the two closed sides are braced crosswise
            for y in (-1, 1): keep(_rod('brace', C(s * W, -W * y, z0 + a + .05), C(s * W, W * y, z0 + b - .45), .022, 'rust', seg=5, density=32))
    for s in (-1, 1): col((.10, 2 * W, YH + 3), C(s * (W + .02), 0, z0 + (YH + 3) / 2), name='COL_metal')
    for s in (-1, 1): keep(_rod('guide', C(s * 1.47, 0, z0), C(s * 1.47, 0, roof_), .045, 'steel', seg=8, density=32))
    # where no gate is, the shaft is fenced off: the north side below, the south side above
    for y, h in ((1, 0), (-1, YH)):
        for z in (.12, .55, 1.15): keep(_rod('bar', C(-W, y * W, z0 + h + z), C(W, y * W, z0 + h + z), .024, 'steel_rust', seg=6, density=32))
        for i in range(1, 12): x = -W + 2 * W * i / 12; keep(_rod('bar', C(x, y * W, z0 + h + .05), C(x, y * W, z0 + h + 1.2), .012, 'steel', seg=5, density=32))
        col((2 * W, .10, 2.4), C(0, y * W, z0 + h + 1.2), name='COL_metal')
    # the head of the tower: winding wheel under a hipped copper roof
    _part((2 * W + .9, 2 * W + .9, .14), C(0, 0, roof_ + .05), 'patina', bev=.03, density=32); keep(_lathe('hip', [(W + .62, 0), (W + .50, .10), (1.15, .80), (.42, 1.25), (.10, 1.32), (.07, 2.1), (.13, 2.2), (.02, 2.5)], C(0, 0, roof_ + .12), Ua, 'patina', 8, 32)); [keep(_lathe('wheel', [(.30, -.05), (.36, -.06), (.33, 0), (.36, .06), (.30, .05), (.30, -.05)], C(s * .32, 0, roof_ - .36), Xa, 'steel_rust', 18, 32)) for s in (-1, 1)]; keep(_rod('axle', C(-W, 0, roof_ - .36), C(W, 0, roof_ - .36), .06, 'steel_rust', seg=8)); col((2 * W, 2 * W, .2), C(0, 0, roof_), name='COL_cam')
    # the cabin, waiting upstairs: a floor, two panelled sides with windows, a lamp, and nothing in front or behind
    k = len(H.parts); z = top; _part((2.72, 2.9, .10), C(0, 0, z - .035), 'steel_rust', bev=.02); [_part((.20, 2.8, .03), C(-1.2 + .218 * i, 0, z + .02), 'oak', bev=.006) for i in range(12)]; _part((2.72, 2.9, .12), C(0, 0, z + 2.42), 'patina', bev=.04)
    for s in (-1, 1):
        _part((.07, 2.8, 1.0), C(s * 1.32, 0, z + .52), 'paint_mint', bev=.01); [_part((.05, .75, .70), C(s * 1.285, y, z + .52), 'paint_mint', bev=.015) for y in (-.92, 0, .92)]; _part((.10, 2.84, .07), C(s * 1.31, 0, z + 1.05), 'oak', bev=.015); [_part((.08, .08, 1.36), C(s * 1.32, y, z + 1.72), 'oak', bev=.01) for y in (-1.38, -.46, .46, 1.38)]; [_part((.012, .84, .60 + .3 * (y == 0)), C(s * 1.32, y, z + 1.40 + .15 * (y == 0)), 'glass', bev=0) for y in (-.92, 0) if not (s > 0 and y == 0)]; keep(_rod('hand', C(s * 1.18, -1.2, z + .98), C(s * 1.18, 1.2, z + .98), .02, 'brass', seg=8)); [keep(_rod('hand', C(s * 1.18, y, z + .98), C(s * 1.30, y, z + .98), .014, 'brass', seg=6)) for y in (-1.1, 0, 1.1)]
    keep(_lathe('lever', [(.10, 0), (.10, .03), (.03, .05), (.03, .20), (.05, .22), (.05, .27), (.01, .29)], C(1.05, .92, z + 1.06), Ua, 'brass', 12)); _part((.26, .22, 1.04), C(1.08, .92, z + .54), 'oak', bev=.02); keep(_rod('w', C(0, 0, z + 2.36), C(0, 0, z + 2.18), .01, 'pupil', seg=5)); keep(ball('bulb', C(0, 0, z + 2.12), .07, 'lamp_warm', seg=12)); _part((.5, .5, .16), C(0, 0, z + 2.55), 'steel_rust', bev=.02); loose('LiftCab', k)
    for n, y, h in ((0, -1, 0), (1, 1, YH)):          # the gates: lattice leaves that go up when the cabin stands behind them
        k = len(H.parts); y_ = y * (W + .06); [_part((.06, .05, 2.2), C(x, y_, z0 + h + 1.13), 'steel_rust', bev=.01) for x in (-1.4, 0, 1.4)]; [_part((2.86, .05, .06), C(0, y_, z0 + h + z_), 'steel_rust', bev=.01) for z_ in (.06, 1.1, 2.2)]
        for i in range(8):
            for d in (0, 1): x = -1.4 + .35 * i; keep(_rod('l', C(x + .35 * d, y_, z0 + h + .06), C(x + .35 * (1 - d), y_, z0 + h + 1.1), .012, 'steel', seg=5)); keep(_rod('l', C(x + .35 * d, y_, z0 + h + 1.1), C(x + .35 * (1 - d), y_, z0 + h + 2.2), .012, 'steel', seg=5))
        loose(f'LiftGate_{n}', k)
    spots_('lift', C(0, 0, top), 0, name='Lift'); lamp(C(0, 0, top + 1.9), WARM, 1.6, 6, 'lift')
    for n, x_, y, yaw, h in ((0, 1.95, -2.05, 0, 0), (1, .90, 2.40, 180, YH)):          # a box with a bell push at each landing
        b = C(x_, y, z0 + h); _part((.10, .10, 1.15), b + Ua * .57, 'steel_rust', bev=.02); _part((.24, .18, .30), b + Ua * 1.25, 'patina', bev=.03); keep(_lathe('push', [(.05, 0), (.05, .03), (.03, .05)], b + Ua * 1.27 + Fa * (-.09 if y < 0 else .09), Fa * np.sign(y), 'brass', 12)); col((.24, .2, 1.4), b + Ua * .7, name='COL_metal'); spots_('call', b + Fa * np.sign(y) * .55, yaw, name=f'Lift {n}')
    signboard('sign_lift', C(0, -W - .16, S + 3.02), 180, 1.3, .32, .05); [_part((.05, .16, .05), C(x, -W - .07, S + 3.0), 'steel_rust', bev=.008) for x in (-.5, .5)]
    # the bridge to the hill: two lattice girders with a deck of planks between them, and a trestle halfway
    a, b = BY + W + .1, 100.5; w = 1.1; n = round((b - a) / .24); [_part((2 * w, .21, .05), (BX, a + (b - a) * (i + .5) / n, top - .025), 'oak', own.normal(0, .5), 0, own.normal(0, .4), .006) for i in range(n) if i not in (11, 12)]; col((2 * w + .2, b - a + .3, .3), (BX, (a + b) / 2, top - .15))
    for s in (-1, 1):
        x = BX + s * (w + .03); m = 8
        for z_ in (-.30, 1.08): keep(_rod('chord', (x, a, top + z_), (x, b, top + z_), .05, 'steel_rust', seg=6, density=32))
        for i in range(m): y0, y2 = a + (b - a) * i / m, a + (b - a) * (i + 1) / m; keep(_rod('post', (x, y0, top - .30), (x, y0, top + 1.08), .03, 'steel_rust', seg=6, density=32)); keep(_rod('x', (x, y0, top - .30), (x, y2, top + 1.08), .018, 'rust', seg=5, density=32)); keep(_rod('x', (x, y0, top + 1.08), (x, y2, top - .30), .018, 'rust', seg=5, density=32))
        col((.12, b - a, 2.2), (x, (a + b) / 2, top + 1.1), name='COL_metal'); keep(_rod('leg', (x + s * .35, 97.2, S + LH), (x, 97.2, top - .3), .07, 'steel_rust', seg=8, density=32)); col((.2, .2, 4.8), (x + s * .2, 97.2, S + LH + 2.4), name='COL_metal')
    for z_ in (LH + 1.6, LH + 3.4): keep(_rod('tie', (BX - w - .25, 97.2, S + z_), (BX + w + .25, 97.2, S + z_), .035, 'rust', seg=6, density=32))
    keep(_rod('x', (BX - w - .3, 97.2, S + LH + .2), (BX + w + .05, 97.2, top - .4), .025, 'rust', seg=5)); keep(_rod('x', (BX + w + .3, 97.2, S + LH + .2), (BX - w - .05, 97.2, top - .4), .025, 'rust', seg=5)); [_part((.10, b - a, .16), (BX + s * .8, (a + b) / 2, top - .13), 'steel_rust', bev=.01, density=32) for s in (-1, 1)]


# ------------------------------------------------------------------ the lane along the foot of the cathedral's hill, and the ledge over the lower town
def lane():
    c = (-12, 98); n = 14; x0 = -8.0; run_ = .46; x1 = x0 - n * run_; ground(x0 - .05, -4, 96, 100, S + 3, 'setts'); steps((x0, 98), 270, 4.1, n, 2.0 / n, run_, S + 3); ground(-20, x1 + .05, 96, 100, S + LH, 'setts'); ground(-27, -20, 92.6, 109, S + LH, 'setts')
    # the houses on its south side, each on its own level
    front((-9, 96), (-4, 96), S + 3, 2, c, 'plaster_sand', 2.5, h0=3.7, h=3.1, doors=(1,), bites=((1.0, .9, 1.9),)); front((-14.6, 96), (-9, 96), S + 4.0, 2, c, 'plaster_rose', 2.8, h0=4.0, h=2.6, bites=((3.9, 1.3, 1.9),)); front((-20, 96), (-14.6, 96), S + LH, 2, c, 'plaster_sea', 2.7, shop=(0,), h0=3.7, h=2.8, bites=((2.2, 1.5, 2.1),)); stone((5.7, .5, 1.3), (-11.8, 95.90, S + 3.45), 'limestone_wall', bev=.03, cut=3); col((5.7, .5, 1.3), (-11.8, 95.90, S + 3.45)); sheet((-4, 96), (-4, 97.6), S + 2.9, S + 9.8, (10, 97, 9), 'plaster_sand')
    front((-20, 87), (-20, 96), S + LH, 2, (-25, 92), 'plaster_sea', 3.0, h0=3.7, h=2.8, doors=(2,), bites=((4.4, 1.8, 2.0),)); roof(-20, -12.4, 87, 95.8, 11.2, 2.4, 8); roof(-12.4, -4.1, 87, 95.8, 9.9, 2.6, 9, .30)
    # two flying arches between the hill and the houses keep both standing
    for x, z in ((-6.1, 3), (-14.72, LH)):      # the second one stands between two houses, clear of the ringers' door
        rib_arch(X3(x, 96.25, z + 3.7), X3(x, 99.75, z + 3.7), 1.15, .46); stone((.50, 3.7, .24), X3(x, 98, z + 5.15), 'limestone_trim', bev=.05, cut=2); [stone((.56, .36, 3.8), X3(x, y, z + 1.85), 'limestone_plain', bev=.05, cut=2) for y in (96.2, 99.8)]; [stone((.72, .50, .26), X3(x, y, z + 3.62), 'limestone_trim', bev=.05) for y in (96.24, 99.76)]; [col((.56, .36, 3.8), X3(x, y, z + 1.9)) for y in (96.2, 99.8)]; [card(f'ivy{own.integers(2)}', X3(x + .1 * k, 97.0 + .8 * k, z + 5.0), Fa, -Ua, 1.3, own.uniform(.9, 1.7)) for k in range(3)]
    washing(X3(-11.4, 96.0, 8.2), X3(-11.0, 100.0, 8.7)); washing(X3(-13.6, 96.0, 8.6), X3(-13.9, 100.0, 8.9), 3)
    # the ledge: a stone railing over the drop, broken at its southern end and closed there with iron
    rail((-26.85, 94.6), (-26.85, 109), S + LH); fence((-26.8, 92.75), (-26.8, 94.3), S + LH, 1.3); fence((-26.8, 92.75), (-20.1, 92.75), S + LH, 1.3); sheet((-27.05, 92.6), (-27.05, 109), S - 1, S + LH, (-60, 100, 5)); sheet((-27.05, 92.6), (-20, 92.6), S - 1, S + LH, (-24, 60, 5)); col((.4, 17, 3), (-27.0, 100.8, S + LH - 1.5))
    scarp((-27, 109), (-20, 109), LH, UH, (-23, 100), 3.5); rail((-26.85, 109.2), (-20.3, 109.2), S + UH)
    # where the stair to the upper ledge was: its stones lie in front of the wall. A wall fountain that has run dry
    heap((-25.4, 107.6), 1.3, 13, S + LH, against=((0, 1.4), (270, 1.45))); b = X3(-22.2, 108.55, LH); keep(lathe('basin', [(.30, 0), (.34, .10), (.24, .24), (.30, .46), (.78, .70), (.84, .84), (.74, .84), (.60, .70), (.02, .66)], b, Ua, 'limestone_plain', 20, 32)); col((1.5, 1.2, .85), b + Ua * .42); keep(lathe('spout', [(.28, 0), (.28, .06), (.20, .10), (.09, .12), (.06, .26), (.045, .26)], b + [0, .46, 1.45], -Fa, 'patina', 16)); moss_pad(b + Ua * .72, .38, 5, .5); fern_at(b + [.2, 0, .66], .6, rng); decal(b + [0, .44, 1.1], -Fa, 1.1, 'rust_decal', 180)
    for y, k in ((96.2, 'pot'), (101.4, 'pot')): prop(k, X3(-26.3, y, LH))
    bench(X3(-26.15, 98.8, LH), 270); prop('bottle', X3(-26.2, 99.2, LH + .49)); filled(X3(-19.2 + .1, 96.75, LH), 4, 'orange', 11); prop('keg', X3(-18.2, 96.75, LH)); prop('vase', X3(-8.5, 99.5, 3)) ; prop('pot', X3(-4.5, 96.6, 3)); filled(X3(-20.6, 94.6, LH), 86, 'bottle', 12); prop('box', X3(-20.6, 95.5, LH), 80)
    L.note(X3(-26.05, 98.35, LH + .497), 90, 'You can see the whole harbor from this bench. On windy nights the big bell moves by itself. The ringers say it only does that when it has been left alone too long.', 'On the bench over the harbor', 0)
    lantern(X3(-9.0, 99.97, 6.1), 180, False); lantern(X3(-13.95, 96.03, 8.0), 0, True, 2.2, 9); lantern(X3(-20.03, 94.6, 8.3), 270, True, 2.2, 10); cable(X3(-10.3, 100.0, 8.6), X3(-9.6, 98.9, 5.6), .25, 8); sparks(X3(-9.6, 98.9, 5.6)); cable(X3(-20.01, 97.3, 8.9), X3(-20.01, 108, 8.6), .7, 9, .016)
    palm(X3(-25.8, 104.2, LH), 5.0, (-1.3, .5)); worn(-26.3, -20.5, 93.2, 108, S + LH, 22, .5); worn(-19.4, -15, 96.5, 99.4, S + LH, 5, .5, (1.0, 1.8)); heave(-26, -21, 93.6, 106, S + LH, 14); weeds(-26.5, -26.2, 93.4, 108, S + LH, 9, (.4, .9)); weeds(-20.5, -20.25, 97, 108, S + LH, 6, (.4, .9)); weeds(-12, -4.5, 99.4, 99.7, S + 3.0, 2, (.4, .7)); heap((-21.0, 103.9), .9, 7, S + LH, against=((90, 1.1),))
    finish('Lane', (-28, 91, 2), (-7, 99.9, 30))


# ------------------------------------------------------------------ the ringers' house: in from the lane below, out to the upper ledge above
RX0, RX1, RY0, RY1 = -19.2, -12.8, 100.8, 112.7
def ringers():
    c = (-16, 107); z = S + LH; top = S + 12.0; d_ = (2.4, 4.6, 2.35); inn = (c[0], c[1])
    wall((-20, 100), (-12, 100), z, top, (-16, 90), [d_], 'plaster_sand', course=z + 3.75, thick=.4); wall((RX0, RY0), (RX1, RY0), z, top, inn, [(d_[0] - .8, d_[1] - .8, d_[2])], 'limestone_wall', reveal=False, thick=.4)
    for p, q, i_, m in (((-20, 100), (-20, 109), (-30, 105), 'plaster_sand'), ((-20, 113.5), (-12, 113.5), (-16, 120), 'limestone_wall')): wall(p, q, z, top, i_, (), m, course=z + 3.75 if m != 'limestone_wall' else None, thick=.4)
    wall((-12, 100), (-12, 113.5), S + YH, top, (0, 107), (), 'plaster_sand', thick=.4); wall((-20, 109), (-20, 113.5), S + UH, top, (-30, 111), [(.9, 2.9, 2.2)], 'plaster_sand', thick=.4)
    wall((RX0, RY0), (RX0, RY1), z, S + UH, inn, (), thick=.4); wall((RX0, RY0), (RX0, 109), S + UH, top, inn, (), plinth=False, thick=.4); wall((RX0, 109), (RX0, RY1), S + UH, top, inn, [(.9, 2.9, 2.2)], reveal=False, thick=.4); wall((RX0, RY1), (RX1, RY1), z, top, inn, (), thick=.4); wall((RX1, RY0), (RX1, RY1), z, top, inn, (), thick=.4)
    ground(RX0 - .1, RX1 + .1, 99.9, RY1 + .1, z, 'flagstone')
    # the stair along the east wall and the gallery it leads to
    n = 18; rise, go, w = (UH - LH) / n, .345, 1.9; y0 = 109 - n * go; steps((RX1 - w / 2, y0), 0, w, n, rise, go, z); iron_rail([X3(RX1 - w - .02, y0 + .1, LH + .1), X3(RX1 - w - .02, 109, UH)])
    sheet((RX1 - w, y0), (RX1 - w, 109), z - .1, z + .05, (-18, 105, z)); ground(-20.9, RX1 + .1, 109, RY1 + .1, S + UH, 'flagstone'); [_part((.24, 3.7, .26), (x, 110.85, S + UH - .15), 'oak', bev=.02, density=32) for x in np.arange(-18.7, -14.8, .95)]; _part((RX1 - RX0, .22, .34), ((RX0 + RX1) / 2, 109.08, S + UH - .16), 'oak', bev=.02, density=32); keep(face_to(grid('under', lambda u, v: (np.array([RX0 + (RX1 - w - RX0) * u, 109 + (RY1 - 109) * v, S + UH - .07]), (4.5 * u, 3.7 * v)), 5, 4, 'oak'), (-16, 110, z)))
    for x in (-16.9,): _part((.22, .22, 2.7), (x, 109.1, z + 1.35), 'oak', bev=.02, density=32); col((.22, .22, 2.7), (x, 109.1, z + 1.35), name='COL_wood'); [_rod_('brace', (x, 109.1, z + 2.0), (x + s * .7, 109.1, z + 2.66)) for s in (-1, 1)]
    iron_rail([X3(RX0 + .05, 109.06, UH), X3(RX1 - w - .05, 109.06, UH)]); wall((RX1 - w, 109.15), (RX1, 109.15), z, S + UH - .05, (-14, 112), (), plinth=False, thick=.1)
    # the roof: beams, and boards that have gone in the middle
    for y in np.arange(101.7, 112.6, 1.55): _part((RX1 - RX0 + .3, .24, .30), ((RX0 + RX1) / 2, y, top - .22), 'oak', 0, 0, own.normal(0, .4), bev=.02, density=32)
    gone = lambda x, y: ((x + 16.6) / 1.9) ** 2 + ((y - 105.2) / 2.5) ** 2 < 1 + .25 * math.sin(x * 9 + y * 5)
    for i in range(25):
        x = RX0 - .4 + .29 * i; cut_ = [y for y in np.arange(100.4, 113.3, .25) if not gone(x, y)]; runs = [[cut_[0]]]
        for a, b in zip(cut_, cut_[1:]): runs.append([b]) if b - a > .3 else runs[-1].append(b)
        for r_ in runs: (len(r_) > 3) and _part((.27, r_[-1] - r_[0] + .2, .05), (x, (r_[0] + r_[-1]) / 2, top - .04), 'oak', 0, 0, own.normal(0, 1), bev=.006, density=32)
    col((8, 4.2, .2), (-16, 111.3, top), name='COL_cam'); col((8, 2.4, .2), (-16, 101.3, top), name='COL_cam'); lamp((-16.6, 105.2, S + 9.6), PALE, 2.6, 8); heap((-17.2, 105.0), .8, 6, z, against=())
    # their trade: the order in which the bells are struck, a table laid for the watch that never came, and the last rope
    [signboard(f'sign_bells{i}', (RX0 + .05, 103.25, z + 2.35 - .42 * i), 90, 1.15, .36, .04) for i in range(3)]
    G = turn(X3(-18.2, 103.0, LH), 90); _part((1.7, .85, .06), G(0, 0, .73), 'oak', 90, bev=.015); [_part((.08, .08, .71), G(x, y, .355), 'oak', 90, bev=.01) for x in (-.75, .75) for y in (-.33, .33)]; col((1.7, .85, .76), G(0, 0, .38), 90, name='COL_wood'); [prop('plate', G(x, y, .762)) for x, y in ((-.55, .22), (0, -.22), (.55, .22))]; [prop('cup', G(x, y, .762)) for x, y in ((-.28, .25), (.25, -.28), (.78, .05))]; prop('teapot', G(.08, .12, .762), 30); [L.stool(G(x, y, 0)) for x, y in ((-.55, .75), (.5, -.78))]
    L.note(G(-.42, -.20, .765), 270, 'Watch of three. Strike the hours, strike them evenly, and never let the great bell hang still: it listens when it is quiet. Whoever takes the lift up sends it down again: somebody below is always waiting.', "Ringers' rules", 0)
    for x, y, l in ((-17.9, 107.9, 5.6), (-16.1, 107.9, 3.9)): p = np.array([x, y, top - .3]); keep(_rod('rope', p, p - Ua * l, .022, 'rag', seg=6)); keep(_lathe('sally', [(.022, 0), (.05, .06), (.055, .5), (.022, .58)], p - Ua * (l - .2), Ua, 'paint_red', 10))
    L.pendant((-18.0, 103.25, top - .36), 3.4, 2.0, 6.5); cable((-15.1, 104.8, top - .3), (-14.9, 103.9, z + 2.9), .1, 6); sparks((-14.9, 103.9, z + 2.9)); [card(f'ivy{i % 2}', (-16.6 + 1.75 * math.sin(a), 105.2 + 2.2 * math.cos(a), top - .1), aim(math.degrees(a) + 90, 0), -Ua, 1.4, own.uniform(1.2, 2.6)) for i, a in enumerate(np.arange(0, 6.2, .9))]
    # under the gallery, behind boxes: what the ringers kept for themselves
    for x, a in ((-18.75, 4), (-18.1, -6), (-17.45, 3)): prop('box', X3(x, 110.0, LH), a); prop('box', X3(x + .05, 110.0, LH + .34), -a)
    city_bolt('CityBolt_ringers', X3(-18.5, 111.8, LH + .56)); crate(X3(-18.5, 111.8, LH), 8, .75, .55); spots_('bolt', X3(-18.5, 111.8, LH), 300, name='CityBolt_ringers'); lamp(X3(-18.3, 111.5, LH + 1.5), WARM, 1.0, 3.6); keep(_rod('candle', X3(-17.95, 112.0, LH), X3(-17.95, 112.0, LH + .22), .03, 'eyewhite', seg=8)); keep(ball('flame', X3(-17.95, 112.0, LH + .26), .025, 'lamp_warm', seg=8)); prop('keg', X3(-15.3, 112.1, LH)); prop('jar', X3(-15.9, 112.2, LH)); prop('jar', X3(-16.15, 112.25, LH))
    worn(-18.8, -15, 101.4, 108, z, 8, .5, (1, 1.8)); weeds(-18.9, -18.6, 104.5, 108.5, z, 4, (.3, .6)); wall_marks((RX0, RY0), (RX0, 109), Xa, z + .5, z + 5, 5); wall_marks((-20, 100), (-20, 109), -Xa, z + .5, z + 5, 5); [card(f'ivy{i % 2}', (-20.3, y, top - .1), Fa, -Ua, 2.1, l, -Xa * .1) for i, (y, l) in enumerate(((101.5, 3.8), (104.2, 2.6), (107.3, 4.4)))]; [stone((.44, 1.0, .22), (-20, y, top + .05), 'limestone_trim', own.normal(0, 2), bev=.05) for y in np.arange(100.5, 113.4, 1.02) if own.random() < .8]; [stone((1.0, .44, .22), (x, 100, top + .05), 'limestone_trim', own.normal(0, 2), bev=.05) for x in np.arange(-19.5, -12, 1.02) if own.random() < .8]; [stone((.44, 1.0, .22), (-12, y, top + .05), 'limestone_trim', own.normal(0, 2), bev=.05) for y in np.arange(100.5, 113.4, 1.02) if own.random() < .8]
    finish('Ringers', (-19.9, 100, 2), (-12.1, 112, 30))


def _rod_(n, a, b, r=.05, m='oak'): return keep(_rod(n, a, b, r, m, seg=6, density=32))


# ------------------------------------------------------------------ the upper ledge with the punch clock, and the last steps to the yard
def ledge():
    c = (-23, 114); ground(-27, -20, 109, 119, S + UH, 'flagstone'); rail((-26.85, 109.5), (-26.85, 118.8), S + UH); sheet((-27.05, 109), (-27.05, 123), S - 1, S + UH, (-60, 115, 5)); wall((-27.2, 119), (-20, 119), S + UH, S + UH + 4.2, c, [(.8, 2.4, 2.1)], course=S + UH + 3.9); sheet((-20, 113.5), (-20, 114.0), S + UH, S + 12, (-30, 113, 12))
    stone((7.6, .9, .3), (-23.6, 119.2, S + UH + 4.3), 'limestone_trim', bev=.07, cut=4); sheet((-20, 118.4), (-20, 119.1), S + UH - .1, S + UH + 4.2, (-30, 118.8, 12)); col((.3, .8, 4), X3(-19.9, 118.8, UH + 2))
    k = np.array([-22.1, 119, S + UH]); clock(k); L.console_(k, 4.1); spots_('clock', k + [0, -1.16, 0], 0, name='Cathedral ledge'); _part((1.9, 1.15, .07), k + [0, -.55, 2.86], 'patina', pitch=-9, bev=.02); [keep(_rod('arm', k + [s * .8, -.02, 2.35], k + [s * .8, -.95, 2.84], .025, 'steel_rust', seg=6)) for s in (-1, 1)]; col((1.9, 1.1, .1), k + [0, -.55, 2.86], name='COL_cam'); lantern(k + [1.35, -.02, 2.9], 180, True, 2.4, 10)
    # the ringers' little chapel, behind what has grown over its arch
    z = S + UH; ground(-27, -24, 118.9, 122.6, z, 'flagstone'); wall((-27, 120), (-24, 120), z, z + 4, (-25.5, 122), [(.6, 2.2, 2.1)], reveal=False, thick=.3); [wall((x, 120), (x, 122.6), z, z + 2.2, (-25.5, 121), (), thick=.3) for x in (-27, -24)]; wall((-27, 122.6), (-24, 122.6), z, z + 4, (-25.5, 121), (), thick=.3); vault((-25.5, 120), (-25.5, 122.6), 1.5, z + 2.2, 1.6, (.1, 2.5)); stone((3.9, 4.0, .4), (-25.5, 121.2, z + 4.15), 'limestone_wall', bev=.1, cut=2); sheet((-23.9, 119), (-23.9, 123), z - 1, z + 4.2, (0, 121, z))
    [card(f'ivy{i % 2}', (-25.65 + .5 * (i - 1.5), 118.86 - .05 * (i % 2), z + 3.0), Xa, -Ua, 1.0, 2.5 - .25 * (i % 2), -Fa * .07) for i in range(4)]; part((1.3, .55, .95), (-25.5, 122.25, z + .475), 'limestone_plain', bev=.05); part((1.5, .68, .12), (-25.5, 122.22, z + .98), 'limestone_trim', bev=.04); col((1.5, .68, 1.04), (-25.5, 122.22, z + .52)); city_bolt('CityBolt_chapel', (-25.5, 122.2, z + 1.045)); spots_('bolt', (-25.5, 121.5, z), 0, name='CityBolt_chapel')
    for x, h in ((-26.0, .2), (-25.9, .13), (-25.05, .24)): keep(_rod('candle', (x, 122.15, z + 1.04), (x, 122.15, z + 1.04 + h), .025, 'eyewhite', seg=8)); keep(ball('flame', (x, 122.15, z + 1.08 + h), .022, 'lamp_warm', seg=8))
    lamp((-25.5, 121.7, z + 1.7), WARM, 1.3, 5.5); prop('vase', (-26.55, 121.0, z)); prop('vase', (-24.5, 122.1, z), None, .8)
    # the last steps, between the ringers' house and the wall of the churchyard
    steps((-20, 116.5), 90, 4.1, 12, 2.0 / 12, .46, S + UH); x1 = -20 + 12 * .46; ground(x1 - .05, -12, 113.5, 118.6, S + YH, 'flagstone'); wall((-20, 118.5), (-12.9, 118.5), S + UH, S + 13.2, (-16, 114), (), course=S + 12.9); stone((7.2, .7, .26), (-16.5, 118.6, S + 13.3), 'limestone_trim', bev=.07, cut=4); ground(-20, -14.4, 113.5, 114.6, S + UH, 'flagstone'); sheet((-14.5, 113.5), (-14.5, 114.6), S + UH, S + YH, (-20, 114, 12)); scarp_ = None
    rail((-19.6, 114.35), (-14.7, 114.35), S + UH + 1.0) if False else iron_rail([X3(-20, 114.45, UH), X3(x1, 114.45, YH), X3(-12.4, 114.45, YH)][:2]); col((.3, 1.2, 2.6), X3(-14.45, 114.0, UH + 1.3)); iron_rail([X3(-14.45, 113.6, YH), X3(-14.45, 114.45, YH)])
    [fern_at(X3(own.uniform(-19.6, -15), own.uniform(113.7, 114.2), UH), own.uniform(.5, .9), rng) for _ in range(6)]; [card(f'ivy{i % 2}', (-18.9 + 1.5 * i, 118.2, S + 13.1), Xa, -Ua, 1.8, own.uniform(1.4, 3.2), -Fa * .1) for i in range(4)]
    bench(X3(-26.15, 113.4, UH), 270); prop('cup', X3(-26.2, 113.0, UH + .49)); prop('pot', X3(-26.3, 110.3, UH)); prop('pot', X3(-20.5, 118.5, UH)); cable(X3(-20.0, 113.4, 11.4), X3(-20.9, 113.0, 10.2), .15, 6); sparks(X3(-20.9, 113.0, 10.2))
    worn(-26.3, -20.5, 109.8, 118.2, S + UH, 14, .5); worn(-14, -12.3, 115, 118, S + YH, 2, .5, (1, 1.5)); heave(-26, -21, 110.5, 117, S + UH, 8); weeds(-26.5, -26.2, 110, 118.5, S + UH, 6, (.4, .9)); weeds(-27 + 3.2, -20.4, 118.5, 118.8, S + UH, 3, (.3, .6))
    finish('Ledge', (-28, 100, 2), (-20, 123, 30))


# ------------------------------------------------------------------ the cathedral and its yard
BEHIND = []


def flyer(x0, x1, y, h0, h1, w=.7):
    """A flying buttress: from its pier at x0 a quarter arch leans on the nave at x1, a straight sloping cap on top of it."""
    s = np.sign(x1 - x0); d = abs(x1 - x0); pts = [np.array([x0 + s * d * sin(a), y, S + h0 + (h1 - h0) * (1 - cos(a)) * 0 + (h1 - h0) * sin(a * .9) * .96]) for a in np.linspace(0, math.pi / 2, 9)]
    for p, q in zip(pts, pts[1:]): L.block(p, q, Fa, (.55, w), 'limestone_trim', .05)
    a, b = np.array([x0, y, S + h0 + 1.9]), np.array([x1, y, S + h1 + .9]); L.block(a, b, Fa, (.34, w + .16), 'limestone_plain', .05)
    for i in range(7):          # the stones between the arch and its cap
        u = (i + .5) / 7; x = x0 + (x1 - x0) * u; lo = np.interp(abs(x - x0), [abs(p[0] - x0) for p in pts], [p[2] for p in pts]); hi = a[2] + (b[2] - a[2]) * u
        if hi - lo > .3: _part((d / 7 + .03, w * .8, hi - lo), (x, y, (lo + hi) / 2), 'limestone_wall', bev=.02, density=32)
    stone((1.5, 1.3, h0 + 3.4 - YH + 1), (x0 - s * .6, y, S + (YH - 1 + h0 + 3.4) / 2), 'limestone_wall', bev=.1, cut=3); stone((1.9, 1.7, .6), (x0 - s * .6, y, S + YH + .3), bev=.08); keep(_lathe('pinnacle', [(.85, -.2), (.85, .3), (.55, .5), (.50, 1.9), (.66, 2.0), (.08, 4.6), (.16, 4.8), (.02, 5.1)], (x0 - s * .6, y, S + h0 + 3.4), Ua, 'limestone_plain', 8, 32))


def cathedral():
    """Where it has always stood when seen from the square, and the same outline to the centimetre; what is close to the yard is built in full."""
    z = S + YH
    for s in (-1, 1):
        cx = s * 7 + 2; stone((5, 5, 25), (cx, 118, S + 10.5), 'limestone_wall', bev=.3, cut=4); keep(lathe('spire', [(2.7, -.2), (2.5, .3), (1.9, 3), (.1, 17)] if s > 0 else [(2.7, -.2), (2.5, .3), (1.9, 3), (1.55, 5.6), (.5, 5.2)], (cx, 118, S + 32), Ua, 'limestone_plain', 8, 32)); col((6.1, 5.6, 14), (cx, 117.9, z + 6))
        for k in (-1, 1): [_part((.95, .30, .05), (cx + k * 1.2, 115.44 - .05 * 0, S + 12.9 + .62 * i + 0), 'leather', pitch=0, bev=.01, density=32) for i in range(0)]
        [part((1.1, .3, 6.4), (cx + k * 1.2, 115.4, S + 15.4 + 1.6), 'pupil', bev=.05, density=32) for k in (-1, 1)]; [_part((1.02, .10, .34), (cx + k * 1.2, 115.22, S + 14.3 + .62 * i), 'leather', pitch=-32, bev=.01, density=32) for k in (-1, 1) for i in range(10) if own.random() < .8]; [_part((5.5, 5.5, .5), (cx, 118, S + z_), 'limestone_plain', bev=.08, density=32) for z_ in (10.2, 22.9)]; _part((5.7, 5.7, .9), (cx, 118, S + 31.75), 'limestone_plain', bev=.12, density=32)
        for a in (-1, 1):
            for b in (-1, 1):
                _part((1.2, 1.2, 9.2), (cx + a * 1.9, 118 + b * 1.9, S + 27.2), 'limestone_wall', bev=.06, density=32); _part((1.0, 1.0, 21), (cx + a * 2.55, 118 + b * 2.55, S + 8.5), 'limestone_wall', bev=.1, density=32); _part((1.1, 1.1, .5), (cx + a * 2.5, 118 + b * 2.5, S + 19.1), 'limestone_trim', bev=.05, density=32, taper=.5); stone((1.3, 1.3, .7), (cx + a * 2.55, 118 + b * 2.55, z + .3), bev=.07); keep(_lathe('pinnacle', [(.42, -.1), (.42, 1.1), (.55, 1.2), (.05, 3.9 if (a, b, s) != (-1, -1, -1) else 1.3)], (cx + a * 2.3, 118 + b * 2.3, S + 32.2), Ua, 'limestone_plain', 6, 32))
        for yaw in (0, 90, 180, 270):
            o_ = aim(yaw, 0); c_ = np.array([cx, 118, S + 23.1]) + o_ * 1.95; _part((.42, .7, 8.6), c_ + Ua * 4.2, 'limestone_plain', yaw, bev=.05, density=32)
            for k in (-1, 1):
                for m in (-1, 1): h_ = .56; arc_ = [(m * (h_ - 2 * h_ * (1 - cos(t))), 5.4 + 2 * h_ * sin(t) * 1.25) for t in np.linspace(0, math.pi / 3, 6)]; keep(place(H.slab([(m * (h_ + .02), 5.4), (m * (h_ + .02), 8.6), (0, 8.6), *arc_[::-1][:-1]], -.28, .28, 'limestone_wall', 0, 32), c_ + aim(yaw + 90, 0) * k * .77, yaw))
        # a blind arch at the foot of each tower, a niche whose figure has gone
        ring(lambda x, h: np.array([cx + x, 115.44, z + 1.0 + 1.9 + h]), .78, 1.0, Xa, Fa); [stone((.24, .26, 1.9), (cx + e * .86, 115.44, z + 1.95), bev=.04, cut=1) for e in (-1, 1)]; stone((2.1, .5, .28), (cx, 115.36, z + .92), bev=.05); stone((.9, .5, .5), (cx, 115.25, z + 1.3), 'limestone_plain', 6, bev=.07); stone((.34, .30, .55), (cx + .05, 115.25, z + 1.78), 'limestone_plain', 20, 4, 6, .12)
        part((1.4, .1, 6.2), (cx, 115.5, z + 30), 'pupil') if False else None
    # the bell hangs in the tower that still has its spire, and one can see it from the yard
    bx = np.array([9, 118, S + 23.4]); keep(lathe('bell', [(.02, 2.55), (.35, 2.5), (.55, 2.25), (.66, 1.5), (.82, .7), (1.12, .05), (1.14, 0), (1.0, 0), (.72, .7), (.5, 2.0), (.02, 2.2)], bx + Ua * 1.3, Ua, 'patina', 24, 32)); _part((4.2, .5, .5), bx + Ua * 4.2, 'oak', bev=.03, density=32); keep(_rod('yoke', bx + Ua * 3.7, bx + Ua * 4.2, .2, 'steel_rust', seg=8))
    # the front of the nave: wall, rose window and gable above, the portal below
    wall((-3, 116), (7, 116), z, S + 17.5, (2, 100), [(3.4, 6.6, 5.6, 2.6)], thick=.6); stone((10, 4.6, 6.8), (2, 118.3, S + 20.6), 'limestone_wall', bev=.1, cut=3); keep(lathe('rose', [(1.9, 0), (2.5, 0), (2.5, .5), (2.1, .7), (1.9, 0)], (2, 116.02, S + 19.6), -Fa, 'limestone_trim', 28, 32)); keep(_lathe('rose', [(.01, .10), (2.1, .08), (2.1, .09), (.01, .11)], (2, 116.02, S + 19.6), -Fa, 'pupil', 28, 32))
    for i in range(12):          # the tracery that held its glass, four of its spokes lost
        a = rad(30 * i)
        if i not in (2, 3, 7, 10): d = np.array([sin(a), 0, cos(a)]); c_ = np.array([2, 115.68, S + 19.6]); keep(_rod('spoke', c_ + d * .55, c_ + d * 2.0, .07, 'limestone_trim', seg=6, density=32)); keep(ball('foil', c_ + d * 2.0, .13, 'limestone_trim', seg=8))
    keep(_lathe('hub', [(.40, 0), (.60, 0), (.60, .14), (.40, .14), (.40, 0)], (2, 115.72, S + 19.6), -Fa, 'limestone_trim', 16, 32))
    keep(place(H.slab([(-4.9, -.2), (4.9, -.2), (0, 9.4)], -.6, .6, 'limestone_wall', .05, 32), (2, 116.9, S + 24), 0)); keep(place(H.slab([(-4.7, -.2), (4.7, -.2), (0, 8.7)], -6, 6, 'patina', .05, 32), (2, 123.2, S + 24), 0)); keep(_lathe('rose', [(.7, 0), (1.05, 0), (1.05, .3), (.8, .4), (.7, 0)], (2, 116.32, S + 27.2), -Fa, 'limestone_trim', 20, 32)); keep(_lathe('rose', [(.01, .05), (.8, .04), (.8, .05), (.01, .06)], (2, 116.32, S + 27.2), -Fa, 'pupil', 20, 32))
    for s in (-1, 1): a_, b_ = np.array([2 + s * 5.0, 116.9, S + 23.7]), np.array([2, 116.9, S + 33.5]); keep(_rod('coping', a_, b_, .24, 'limestone_plain', seg=6, density=32))
    keep(_lathe('finial', [(.34, -.3), (.30, .3), (.12, .5), (.10, 1.5), (.30, 1.8), (.05, 2.5)], (2, 116.9, S + 33.4), Ua, 'limestone_plain', 8, 32))
    # the portal: three arches, each wider and further out than the last, on slim shafts, under a gable of its own
    for i in range(3):
        hw, y, sp, rs = 1.6 + .34 * (i + 1), 116 - .32 * (i + 1), 3.0 + .05 * i, 2.6 + .30 * (i + 1); ring(lambda x, h, y=y, sp=sp: np.array([2 + x, y, z + sp + h]), hw, rs, Xa, Fa, (.34, .36), 8)
        for s in (-1, 1): x = 2 + s * (hw + .12); stone((.36, .36, .55), (x, y, z + .27), bev=.05); keep(lathe('shaft', [(.17, 0), (.17, .08), (.115, .16), (.105, 2.0), (.15, 2.06), (.13, 2.12), (.21, 2.40), (.22, 2.46 + .05 * i)], (x, y, z + .54), Ua, 'limestone_plain', 12, 32)); col((.4, .4, 3.2), (x, y, z + 1.6))
    g0 = z + 5.0; keep(place(H.slab([(-3.1, 0), (-2.72, 0), (0, 3.15), (2.72, 0), (3.1, 0), (0, 3.95)], -.28, .28, 'limestone_trim', .03, 32), (2, 115.28, g0), 0)) ; [stone((.62, .9, 5.0), (2 + s * 3.02, 115.5, z + 2.5), 'limestone_wall', bev=.06, cut=3) for s in (-1, 1)]; [col((.62, .9, 5.0), (2 + s * 3.02, 115.5, z + 2.5)) for s in (-1, 1)]; [keep(_lathe('pinnacle', [(.36, 0), (.36, .8), (.46, .9), (.04, 2.6)], (2 + s * 3.02, 115.35, z + 5.0), Ua, 'limestone_plain', 6, 32)) for s in (-1, 1)]; keep(_lathe('cross', [(.13, 0), (.10, .5), (.22, .62), (.05, 1.0)], (2, 115.28, g0 + 3.85), Ua, 'limestone_plain', 8, 32))
    stone((6.4, 2.0, .24), (2, 115.1, z + .03), 'limestone_trim', bev=.03, cut=4); col((6.4, 2.0, .24), (2, 115.1, z + .03)); stone((3.4, 1.4, .24), (2, 116.5, z + .03), 'limestone_plain', bev=.02, cut=2); col((3.4, 1.4, .24), (2, 116.5, z + .03)); [stone((.5, .36, .20), (x, 114.3, z + .03), 'limestone_plain', a, bev=.05) for x, a in ((-.6, 14), (4.9, -20))]
    # its doors, shut. Both are objects of their own, for the day somebody opens them
    for n, s in ((0, -1), (1, 1)): k = len(H.parts); L.leaf((2 + s * 1.57, 116.62, z + .15), 0, 1.60, 5.45, 2.55, s, t=.08); cols[-1].name = f'COL_cathedraldoor{n}'; loose(f'CathedralDoor_{n}', k)
    [_part((.10, 1.0, 2.9), (2 + s * .22, 115.9, z + 1.0), 'steel_rust') for s in ()]
    for i in range(5): keep(_rod('chain', (2 - .5 + .2 * i, 116.50, z + 1.25 - .06 * (i % 2)), (2 - .3 + .2 * i, 116.50, z + 1.25 - .06 * ((i + 1) % 2)), .028, 'rust', seg=6))
    # what stands behind it: the sides of the nave, the aisles and the flying buttresses
    for s in (-1, 1): stone((.9, 7.4, 14), (2 + s * 4.55, 125.6, S + 17), 'limestone_wall', bev=.08, cut=3); [part((.10, 1.3, 5.2), (2 + s * 5.03, y, S + 20.2), 'pupil', bev=.02, density=32) for y in (123.6, 127.2)]
    stone((10, .9, 14), (2, 129.0, S + 17), 'limestone_wall', bev=.08, cut=3)
    for s, a, b in ((-1, -13.0, -8.05), (1, 12.05, 17.0)):
        wall((a, 117.3), (b, 117.3), z, z + 5.4, (2, 100), (), course=z + 5.1, thick=.6); lo, hi = (a, b) if s < 0 else (b, a); sheet((a, 117.4), (b, 117.4), z + 5.4, z + 5.5, (2, 100, z)); keep(place(H.slab([(lo, 0), (hi, 0), (hi, 2.8), (lo, .25)][::1 if s < 0 else -1], -.3, .3, 'limestone_wall', .03, 32), (0, 117.6, z + 5.35), 0)); L.block(np.array([lo, 117.6, z + 5.65]), np.array([hi, 117.6, z + 8.25]), Fa, (.30, .9), 'limestone_trim', .05); m = (a + b) / 2
        keep(place(H.slab([(lo, 0), (hi, 0), (hi, 2.6), (lo, .05)][::1 if s < 0 else -1], -5.5, 5.5, 'patina', .03, 32), (0, 123.4, z + 5.2), 0)); stone((.6, 11.4, 5.6), (a + .3 if s < 0 else b - .3, 123.3, z + 2.6), 'limestone_wall', bev=.05, cut=3)
        ring(lambda x, h: np.array([m + x, 117.2, z + 3.3 + h]), .72, 1.1, Xa, Fa); [stone((.24, .30, 2.0), (m + e * .80, 117.2, z + 2.3), bev=.04, cut=1) for e in (-1, 1)]; stone((2.0, .5, .22), (m, 117.1, z + 1.3), bev=.05); keep(place(H.slab([(-.70, 0), (.70, 0), (.70, 1.95), (.45, 2.55), (0, 3.0), (-.45, 2.55), (-.70, 1.95)], -.02, .02, 'pupil', 0, 32), (m, 117.24, z + 1.4), 0)); [_part((.06, .06, 2.7), (m + x, 117.17, z + 2.7), 'steel_rust', bev=.01) for x in (-.24, .24)]; [_part((1.4, .05, .06), (m, 117.17, z + 1.5 + .7 * i), 'steel_rust', bev=.01) for i in range(4)]
        for y in (121.2, 126.6): flyer(-13.4 if s < 0 else 17.4, -3.0 if s < 0 else 7.0, y, 14.6, 20.2)


def yard():
    c = (2, 108); z = S + YH; ground(-12, 17, 100, 117.4, z, 'flagstone'); k = len(H.parts); cathedral(); mid = lambda o: (ROT.T @ np.array(o.matrix_world @ (sum((Vector(q) for q in o.bound_box), Vector()) / 8)))[1]; BEHIND.extend(o for o in H.parts[k:] if mid(o) > 120.7); H.parts[k:] = [o for o in H.parts[k:] if mid(o) <= 120.7]      # its back can't be seen from inside the nave, so it goes with the hill
    rail((-11.7, 100.2), (-3.4, 100.2), z); rail((4.6, 100.2), (BX - 1.45, 100.2), z); rail((BX + 1.45, 100.2), (16.85, 100.2), z); rail((16.85, 100.2), (16.85, 116.9), z); fence((-3.2, 100.25), (4.4, 100.25), z, 1.35)      # where the great stair began there is only an iron fence now
    sheet((17.05, 100), (17.05, 130), S - 1, z, (60, 108, 8)); wall((-12.0, 113.5), (-12.0, 113.6), z, z + .1, c) if False else None
    decals.append(flat('seal_decal', (2, 107.5, z + .016), (0, 0, 1), 3.6, 3.6)); H.spots.append((np.array([2, 107.5, z]), 5))
    # a yard of worn stones: graves of ringers along the walls, a cross of iron, two old palms that the wind has bent, and scaffolding left by someone
    for x, y, a in ((-10.9, 103.2, 90), (-10.9, 105.4, 92), (-10.9, 107.7, 87), (-10.9, 110.0, 91)): G = turn((x, y, z), a); keep(place(H.slab([(-.42, 0), (.42, 0), (.42, .95), (.28, 1.22), (0, 1.42), (-.28, 1.22), (-.42, .95)], -.08, .08, 'limestone_plain', .02, 32), G(0, .55, 0), a + 180, own.normal(0, 4), own.normal(0, 3))); part((.95, .30, .16), G(0, .55, .06), 'limestone_trim', a, bev=.03); part((.9, 1.5, .14), G(0, -.45, .03), 'limestone_trim', a, bev=.04); col((.95, .30, 1.3), G(0, .55, .65), a); moss_pad(G(.2, -.3, .10), .35, 4, .4); fern_at(G(-.35, .2, 0), .5, rng)
    for x, y, h, l in ((14.9, 103.4, 5.6, (-1.5, .4)), (15.0, 109.0, 4.8, (-1.2, -.3))): keep(lathe('tub', [(.55, 0), (.62, .5), (.70, .55), (.70, .62), (.58, .62), (.1, .58)], (x, y, z), Ua, 'limestone_plain', 20, 32)); palm((x, y, z + .5), h, l, 9); col((1.3, 1.3, .7), (x, y, z + .35))
    # scaffold against the left tower: poles in sockets, ledgers, planks
    sx0, sx1, sy0, sy1 = -7.7, -2.4, 113.5, 114.8
    for x in np.linspace(sx0, sx1, 3):
        for y in (sy0, sy1): _rod_('pole', (x, y, z), (x, y, z + (7.2 if (x, y) != (sx0, sy0) else 4.6)), .05, 'leather'); _part((.22, .22, .05), (x, y, z + .02), 'steel_rust', bev=.01); col((.14, .14, 3), (x, y, z + 1.5), name='COL_wood')
        for h in (2.9, 5.6): _rod_('putlog', (x, sy0 - .2, z + h), (x, sy1 + .5, z + h), .045, 'leather')
    for h in (2.9, 5.6):
        for y in (sy0, sy1): _rod_('ledger', (sx0 - .2, y, z + h - .09), (sx1 + .2, y, z + h - .09), .045, 'leather')
        for i in range(5): (i != 2 or h < 3) and _part((5.3 if h < 3 else 3.1, .24, .05), ((sx0 + sx1) / 2 + (0 if h < 3 else .9), sy0 + .12 + .26 * i, z + h + .07), 'oak', own.normal(0, .7), bev=.008, density=32)
    _rod_('brace', (sx0, sy0, z + .2), (-5.05, sy0, z + 2.8), .035, 'leather'); _rod_('brace', (-5.05, sy0, z + 2.9), (sx1, sy0, z + 5.5), .035, 'leather'); col((5.4, 1.5, .2), ((sx0 + sx1) / 2, (sy0 + sy1) / 2, z + 2.97), name='COL_cam')
    # a cracked bell that came down, lying where it fell
    b = np.array([-7.6, 109.6, z + .62]); d = unit(np.array([.82, -.50, .17])); keep(_lathe('bell', [(.02, 1.62), (.25, 1.6), (.40, 1.42), (.46, .95), (.56, .45), (.80, .04), (.82, 0), (.72, 0), (.50, .45), (.36, 1.3), (.02, 1.45)], b + d * .7, -d, 'patina', 24, 32)); col((1.5, 1.35, 1.2), b, math.degrees(math.atan2(d[0], d[1])) + 90, name='COL_metal_bell'); [stone((.45, .35, .2), b + [x, y, -.55], 'flagstone', a, 8, -6, .03) for x, y, a in ((.9, .6, 20), (-.5, .9, 70), (.3, -1.0, 130), (-1.0, -.3, 5))]; decals.append(flat('crack_decal0', (b[0], b[1], z + .022), (0, 0, 1), 3.2, 3.2)); H.spots.append((np.array([b[0], b[1], z]), 3.2))
    L.note((3.9, 114.35, z + .155), 180, 'Closed by order of the city until the great bell has been looked at. The ringer stays inside. It knows the hours better than we do.', 'Nailed up, and blown down', 0)
    for x, yaw, on in ((-2.55, 180, True), (6.55, 180, False)): lantern((x, 115.46, z + 4.2), yaw, on, 2.6, 11)
    lantern((-11.75, 101.8, z + 1.75), 90, False) if False else None; lantern((-9.9, 117.28, z + 3.6), 180, True, 2.0, 9) if False else None
    for x, y in ((-3.3, 100.25), (4.5, 100.25)): m = mast((x, y + .55, z), 4.6, lit=x > 0)
    cable((6.8, 115.0, z + 7.6), (8.2, 113.9, z + 2.3), .4, 9); sparks((8.2, 113.9, z + 2.3)); cable((4.5, 100.8, z + 4.4), (BX - 1.6, 100.3, z + 2.4), .5, 8, .014); cable((-12, 112.0, S + 11.9), (-7.7, 113.5, z + 4.4), .5, 8, .014)
    heap((11.2, 115.3), 1.5, 12, z, against=((0, 1.7),)); heap((-10.6, 116.1), 1.0, 8, z, against=((0, 1.1),)); [card(f'ivy{i % 2}', (x, y, z + h), Xa, -Ua, 2.2, l, -Fa * .12) for i, (x, y, h, l) in enumerate(((7.2, 115.0, 9.0, 5.5), (10.6, 115.0, 9.0, 7.0), (-4.0, 115.0, 9.0, 5.0), (-6.6, 115.0, 9.1, 7.6), (-.6, 115.7, 7.4, 3.0), (4.9, 115.7, 7.4, 3.4), (-11.6, 117.05, 5.2, 2.6), (15.6, 117.05, 5.3, 3.4), (13.2, 117.05, 5.3, 2.2)))]
    prop('pot', (-.9, 113.7, z)); prop('pot', (4.95, 113.65, z)); [prop('vase', (-10.3, y, z + .1)) for y in (103.5, 107.3)]; prop('box', (-6.2, 114.2, z), 5); prop('box', (-5.6, 114.1, z), -9); prop('keg', (-3.2, 114.2, z)); prop('keg', (15.9, 100.9, z))
    worn(-9.5, 16, 101, 113, z, 46, .5, (1.3, 2.8)); heave(-9, 13.5, 101.5, 112.5, z, 22); weeds(-11.5, 16.4, 100.6, 100.9, z, 14, (.4, .9)); weeds(-11.7, -11.4, 101, 113, z, 8, (.4, 1)); weeds(12.3, 16.6, 116.4, 117, z, 6, (.5, 1)); weeds(-7, 13, 103, 112, z, 12, (.25, .5)); wall_marks((-12, 100), (-12, 113.5), Xa, z + .2, z + 2.0, 4); [card(f'ivy{i % 2}', (-11.75, y, S + 12), Fa, -Ua, 2.2, l, Xa * .1) for i, (y, l) in enumerate(((102, 1.5), (105, 1.9), (108.6, 1.4), (111.6, 1.8)))]
    finish('Close', (-19.9, 113.5, 2), (17.5, 119.5, 60)); info['rooms'][-1]['lo'] = [-12.0, 100.0, 2.0]


# ------------------------------------------------------------------ inside the cathedral: the ringer's floor. Flat and free between x -9 and 13, y 123 and 147
def nave():
    """Seen only through its doors, so it may be wider than the front lets on. Piers and aisles on both long sides, a pointed vault that has come down in the middle, a window without glass at the far end."""
    z = S + YH; c = (2, 135); x0, x1, y0, y1 = -13.0, 17.0, 121.0, 150.6; a0, a1 = -9.9, 13.9; sp, rs = z + 9.5, 8.2; ys = [121.6 + 5.1 * i for i in range(6)]; ground(x0, x1, y0, y1, z, 'flagstone'); ground(-2.6, 6.6, 116.6, 121.1, z, 'flagstone')
    # the porch between the towers
    wall((-2.55, 116.75), (6.55, 116.75), z, z + 8.4, c, [(2.97, 6.13, 5.6, 2.6)], reveal=False, thick=.1); [wall((x, 116.7), (x, 121), z, z + 5, (2, 119), (), course=z + 4.8, thick=.1) for x in (-2.5, 6.5)]; vault((2, 116.7), (2, 121.0), 4.5, z + 5, 3.3, (.25, 4.0))
    # the wall over the entrance, and the far wall with the great window
    wall((x0, y0), (x1, y0), z, sp + rs + .4, c, [(11.6, 18.4, 7.6, 3.6)], course=z + 9.3, thick=.4); wall((x0, y1), (x1, y1), z, z + 3.2, c, (), course=z + 3.1); wall((x0, y1), (x1, y1), z + 3.2, sp + rs + .4, c, [(10.2, 19.8, 12.6, 6.0)], plinth=False, thick=.6)
    for x, h in ((-.4, 8.6), (2.0, 4.1), (4.4, 7.2)): stone((.34, .40, h), (x, y1 + .3, z + 3.1 + h / 2), 'limestone_trim', own.normal(0, 1), bev=.05, cut=4)      # what is left of its tracery
    rib_arch((-.4 - 2.4, y1 + .3, z + 9.8), (-.4, y1 + .3, z + 9.8), 2.5, .24); stone((1.5, .36, .3), (1.1, y1 + .3, z + 7.4), 'limestone_trim', 0, 0, -6, .05) if False else None
    # the two rows of piers, the wall they carry, and the aisles behind them
    for s, x in ((-1, a0), (1, a1)):
        out = (x + s * 20, 135); ops = [(ys[i] + .75 - y0, ys[i + 1] - .75 - y0, 7.4, 3.0) for i in range(5)]
        wall((x, y0), (x, 147.9), z, sp + .2, c, ops, plinth=False, course=z + 8.3, thick=.6); wall((x + s * .6, y0), (x + s * .6, 147.9), z, z + 7.9, out, ops, plinth=False, reveal=False, thick=.1); wall((x, 147.9), (x, y1), z, sp + .2, c, (), plinth=False, course=z + 8.3, thick=.6)
        for i, y in enumerate(ys):          # a pier is a bundle of shafts, and one of them runs up to carry the vault
            keep(lathe('base', [(.98, 0), (.98, .22), (.84, .34), (.84, .50), (.74, .60)], (x + s * .3, y, z), Ua, 'limestone_trim', 8, 32)); [keep(lathe('shaft', [(.17, .5), (.155, .7), (.15, 4.1), (.21, 4.2), (.20, 4.28), (.30, 4.62), (.30, 4.72)], (x + s * .3 + .62 * math.cos(a), y + .62 * math.sin(a), z), Ua, 'limestone_plain', 10, 32)) for a in np.arange(8) * math.pi / 4 + .39]
            keep(_lathe('vaultshaft', [(.20, .5), (.17, .7), (.16, 8.9), (.24, 9.0), (.22, 9.1), (.40, 9.6), (.40, 9.75)], (x - s * .16, y, z), Ua, 'limestone_plain', 10, 32)); col((1.5, 1.5, 5), (x + s * .3, y, z + 2.5))
        # the aisle: a wall with high windows that have lost their glass, and a flat ceiling of boards on beams
        w = x0 if s < 0 else x1; wall((w, y0), (w, y1), z, z + 2.5, c, (), course=z + 2.4); wall((w, y0), (w, y1), z + 2.5, z + 7.9, c, [(ys[i] + 1.5 - y0, ys[i + 1] - 1.5 - y0, 4.3, 1.9) for i in range(5)], plinth=False)
        wall((x + s * .6, y1), (w, y1), z, z + .1, c, (), plinth=False); rag = H._fb(70 + s); keep(face_to(grid('ceiling', lambda u, v, w=w, x=x, s=s: (np.array([x + s * .5 + (w - x - s * .5) * u, y0 + (y1 - y0) * v, z + 7.85]), (3 * u, 29 * v)), 5, 40, 'oak', lambda u, v: rag(u * 2 + 3, v * 19) < .80), (w, 135, z))); [_part((abs(w - x), .20, .26), ((x + w) / 2, y, z + 7.72), 'oak', own.normal(0, .5), bev=.02, density=32) for y in np.arange(122.6, 150, 2.1)]
        for i in range(5):
            y = (ys[i] + ys[i + 1]) / 2; [keep(_rod('bar', (w + s * .25, y + d, z + 2.5), (w + s * .25, y + d, z + 6.4), .025, 'steel_rust', seg=6, density=32)) for d in (-.5, 0, .5)]; [keep(_rod('bar', (w + s * .25, y - 1.1, z + h), (w + s * .25, y + 1.1, z + h), .02, 'steel_rust', seg=6, density=32)) for h in (3.4, 4.4)]
            if (i + (s > 0)) % 2 == 0: [card(f'ivy{k % 2}', (w - s * .15, y - .7 + .7 * k, z + 2.6), Fa, -Ua, 1.0, own.uniform(.9, 2.0), -Xa * s * .1) for k in range(3)]
    # the vault. It has come down over the crossing, and the light falls in where the ringer stands
    rag = H._fb(1903); hole = lambda u, v: ((u - .47) / .26) ** 2 + ((v - .60) / .21) ** 2 > .62 + .75 * rag(u * 7, v * 9) and ((u - .80) / .10) ** 2 + ((v - .22) / .10) ** 2 > .4 + .8 * rag(u * 9 + 5, v * 9)
    vault((2, y0), (2, y1), 11.9, sp, rs, (), gone=hole, mat='limestone_wall')
    for i, y in enumerate(ys):          # its ribs: two of them broke off over the hole
        f = arc(11.9, rs); N = 11
        for s in (-1, 1):
            for k in range(N):
                u, v = s * (1 - k / N), s * (1 - (k + 1) / N)
                if i in (3, 4) and k > (4 if s < 0 else 6): break
                p, q = f(u or 1e-9 * s), f(v or 1e-9 * s); L.block(np.array([2 + p[0], y, sp + p[1]]), np.array([2 + q[0], y, sp + q[1]]), Fa, (.42, .46), 'limestone_trim', .05)
    # what fell lies along the piers; the ringer has kept its floor clear
    for x, y, r, n, d in ((-8.9, 134.3, 1.5, 14, 270), (12.9, 139.2, 1.6, 15, 90), (12.8, 126.6, 1.0, 8, 90), (-8.9, 145.2, 1.1, 9, 270)): heap((x + (-.7 if x < 0 else .7), y), r * .8, n, z)
    # the choir: two steps at the far end, the altar, and a small bell on it that never was hung
    stone((15, 2.9, .2), (2, 149.1, z + .08), 'limestone_trim', bev=.03, cut=8); col((15, 2.9, .2), (2, 149.1, z + .08)); stone((9, 1.9, .2), (2, 149.6, z + .27), 'limestone_plain', bev=.03, cut=6); col((9, 1.9, .2), (2, 149.6, z + .27)); part((2.6, .9, .95), (2, 149.7, z + .84), 'limestone_plain', bev=.05); part((2.9, 1.1, .16), (2, 149.7, z + 1.38), 'limestone_trim', bev=.04); col((2.9, 1.1, 1.1), (2, 149.7, z + .9)); b = np.array([2.1, 149.7, z + 1.46]); keep(_lathe('bell', [(.02, .62), (.13, .60), (.20, .50), (.24, .28), (.33, .03), (.34, 0), (.02, .01)], b, Ua, 'brass', 20, 32)); col((.60, .60, .62), b + Ua * .31, name='COL_metal_smallbell')
    for x, h in ((.95, .26), (1.15, .17), (3.0, .22), (3.2, .30)): keep(_rod('candle', (x, 149.65, z + 1.46), (x, 149.65, z + 1.46 + h), .03, 'eyewhite', seg=8)); keep(ball('flame', (x, 149.65, z + 1.50 + h), .024, 'lamp_warm', seg=8))
    lamp((2.0, 148.6, z + 2.4), WARM, 4.0, 11)
    # the organ over the entrance, half of its pipes gone; the loft stands on four brackets
    _part((11.4, 1.5, .30), (2, 121.8, z + 9.2), 'oak', bev=.04, density=32); [_part((.26, 1.3, 1.0), (x, 121.7, z + 8.6), 'limestone_trim', bev=.05, density=32, taper=.9) for x in (-3.2, .2, 3.8, 7.2)]; _part((10.6, .7, 1.2), (2, 121.5, z + 9.9), 'oak', bev=.04, density=32)
    for i in range(21):
        u = abs(i - 10) / 10
        if own.random() < .74: h = 2.1 + 3.4 * (1 - u) ** 1.3 if i % 7 else 4.9; x = 2 + (i - 10) * .49; keep(_lathe('pipe', [(.05, 0), (.17, .45), (.17, h), (.15, h), (.15, h - .1)], (x, 121.55 + .1 * (i % 2), z + 10.36), unit(np.array([own.normal(0, .015), own.normal(.02, .02), 1])), 'patina' if i % 5 else 'steel_rust', 12, 32))
    for x, y, a, l in ((-8.95, 124.4, 10, 2.6), (-9.0, 124.9, -6, 1.9)): d = aim(a, 3); keep(_lathe('pipe', [(.05, 0), (.17, .45), (.17, l), (.15, l), (.15, l - .1)], (x - .45, y - .9, z + .17), d, 'patina', 12, 32))
    # bell ropes that hang through the vault, out of reach
    for x, y, l in ((-4.6, 129.0, 8.4), (8.2, 126.7, 9.2), (-5.2, 143.4, 7.6), (9.4, 143.8, 8.8)): h = f(abs(x - 2) / 11.9 and 1 - 2 * math.asin(min(1, abs(x - 2) / 11.9)) / math.pi)[1]; p = np.array([x, y, z + 14.6]); keep(_rod('rope', p + Ua * 1.6, p - Ua * l, .03, 'rag', seg=6, density=32)); keep(_lathe('sally', [(.03, 0), (.07, .08), (.075, .8), (.03, .9)], p - Ua * (l - .2), Ua, 'paint_red', 10, 32))
    # the benches stand stacked in the aisles, somebody made room here
    for x, y, a in ((-12.1, 126.0, 90), (-12.1, 129.6, 92), (16.1, 132.6, 90), (16.1, 142.2, 88), (-12.1, 141.0, 90)):
        G = turn((x, y, z), a)
        for k in (0, 1): _part((2.3, .42, .06), G(0, 0, .46 + .62 * k), 'oak', a, bev=.01); _part((2.3, .05, .50), G(0, .22 * (-1 if x < 0 else 1) * 0 + .2, .78 + .62 * k - .1), 'oak', a, bev=.01); [_part((.07, .44, .46 if k == 0 else .56), G(e, 0, .23 + .58 * k), 'oak', a, bev=.01) for e in (-1.05, 1.05)]
        col((2.3, .5, 1.5), G(0, 0, .75), a, name='COL_wood')
    for x, y, a in ((-10.9, 122.1, 0), (14.9, 122.1, 0)):          # two stands with the candles of those who came to listen
        G = turn((x, y, z), a); keep(_lathe('stand', [(.30, 0), (.30, .04), (.05, .10), (.04, .95), (.34, 1.02), (.36, 1.08), (.02, 1.06)], G(0, 0, 0), Ua, 'steel_rust', 16)); col((.5, .5, 1.1), G(0, 0, .55), name='COL_metal')
        for k in range(7): t = k * .9; q = G(.24 * math.cos(t), .24 * math.sin(t), 1.07); h = own.uniform(.06, .24); keep(_rod('candle', q, q + Ua * h, .024, 'eyewhite', seg=7)); (k % 2 == 0) and keep(ball('flame', q + Ua * (h + .04), .02, 'lamp_warm', seg=7))
        lamp(G(0, .3, 1.6), WARM, 3.0, 9)
    prop('vase', (-12.3, 122.3, z)); prop('vase', (16.3, 122.3, z)); [prop('pot', (x, y, z)) for x, y in ((-12.3, 133.6), (16.4, 129.0), (16.4, 146.6), (-12.3, 146.4))]; prop('box', (16.2, 137.2, z), 8); prop('box', (16.25, 137.2, z + .34), -6); prop('keg', (-12.2, 137.0, z))
    lamp((2, 138, z + 11.5), PALE, 5.5, 15); lamp((2, 132, z + 6.0), PALE, 2.0, 11); lamp((9, 124.5, z + 11), PALE, 1.8, 8); lamp((2, 119, z + 3.6), PALE, 1.0, 5)
    decals.append(flat('seal_decal', (2, 135, z + .016), (0, 0, 1), 5.0, 5.0)); H.spots.append((np.array([2, 135, z]), 6)); worn(-8.6, 12.6, 123.4, 146.6, z, 46, .55, (1.4, 3.0)); worn(-12.4, -10.9, 122, 147, z, 9, .5, (1, 1.6)); worn(14.9, 16.4, 122, 147, z, 9, .5, (1, 1.6)); weeds(-8.9, -8.5, 123, 147, z, 12, (.3, .8)); weeds(12.5, 12.9, 123, 147, z, 12, (.3, .8)); weeds(-1, 5, 136, 141, z, 9, (.2, .45)); weeds(-6, 10, 147.0, 147.5, z, 12, (.3, .7)); [wall_marks(p, q, n, z + .4, z + 7, 7) for p, q, n in (((x0, y0), (x0, y1), Xa), ((x1, y0), (x1, y1), -Xa))]
    [card(f'ivy{i % 2}', (2 + 11.9 * u * .62, 139.0 + 6.0 * v, sp + 6.3 - 1.4 * abs(u)), aim(90 + 70 * v, 0), -Ua, 1.8, own.uniform(1.8, 4.2)) for i, (u, v) in enumerate(((-.6, .1), (-.45, .8), (.5, .6), (.62, -.2), (-.5, -.8), (.1, 1.0)))]
    finish('Nave', (-13, 119.5, 2), (17, 151, 60))


# ------------------------------------------------------------------ the city round the hill. These towers were part of the square's skyline
def flat_ground(x0, x1, y0, y1):
    """Far ground in a few large faces, lost in the haze."""
    keep(face_to(grid('far', lambda u, v: (np.array([x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, S - .06]), ((x1 - x0) * u, (y1 - y0) * v)), 6, 6, 'setts'), ((x0 + x1) / 2, (y0 + y1) / 2, 50)))


def beyond(towers):
    H.parts.extend(BEHIND)
    for x, y, w, d, h, m in towers: stone((w, d, h), (x, y, S + h / 2 - 2), m, bev=.2, cut=3); [_part((.9, .2, 1.5), (x - w / 2 + 1.4 + i * 2.4, y - d / 2, S + 5 + j * 3.2), 'pupil', bev=.02, density=32) for i in range(int((w - 1) / 2.4)) for j in range(int((h - 8) / 3.2)) if own.random() < .8]; [stone((own.uniform(1.2, 3.2), own.uniform(1.5, d * .7), own.uniform(.8, 3.0)), (x + w * u, y, S + h - 1.9), 'wall_core' if i % 2 else m, own.normal(0, 4), 0, 0, .1) for i, u in enumerate((-.38, -.1, .3))]
    # roofs of the lower town under the ledge, and in the east
    g = np.random.default_rng(31)
    for i, (x0, x1, y0, y1, h) in enumerate(((-38, -30.5, 86, 94, 1.0), (-37, -31, 97, 106, 2.2), (-39, -31.5, 109, 117, .6), (-37, -30, 120, 129, 2.8), (21, 29, 101, 110, 5.0), (22, 30, 113, 122, 6.4), (33, 41, 96, 106, 3.0))):
        m = ('plaster_sand', 'plaster_rose', 'plaster_sea')[i % 3]; stone((x1 - x0, y1 - y0, h + 3), ((x0 + x1) / 2, (y0 + y1) / 2, S + (h - 3) / 2), m, bev=.1, cut=2); roof(x0, x1, y0, y1, h, 2.3, 40 + i, .30, 'xy'[i % 2])
        for k in range(3): _part((.10, .8, 1.2), (x1 + .02 if x1 < 0 else x0 - .02, y0 + (y1 - y0) * (k + .5) / 3, S + h - 1.3), 'pupil', bev=.02, density=32)
    ground(-42.2, 60, 125, 140, S - .05, 'setts'); [flat_ground(*b) for b in ((-42.2, 120, 140, 230), (60, 120, 20, 140))]
    finish('Hill', (-60, 400, 0), (60, 410, 60))


def lid():
    """What the sun can't shine through: the hill and the bodies of the houses."""
    b = lambda x0, x1, y0, y1, z0, z1: place(box('Lid', (x1 - x0, y1 - y0, z1 - z0), (0, 0, 0), 'col', bev=0, density=32), ((x0 + x1) / 2, (y0 + y1) / 2, S + (z0 + z1) / 2))
    return join([b(-20, -7.0, 86.8, 95.6, -1, 9.4), b(-7.0, -4.4, 91.3, 95.6, -1, 9.0), b(4.4, 8.1, 91.4, 99.8, -1, 9.4), b(17.4, 20, 87, 100, -1, 9.6), b(-11.8, 16.8, 100.5, 117, -1, YH - .4), b(-20, -12, 113.8, 118, -1, UH - .4), b(-27, -20.4, 109.5, 119, -1, UH - .4), b(-13, 17, 121, 133, 17, 18), b(-13, -4, 133, 151, 17, 18), b(8, 17, 133, 151, 17, 18), b(-4, 8, 145, 151, 17, 18), b(-5, 9, 116.6, 121, 18, 19), b(-13, 17, 120.6, 121, 9, 18), b(-20, -19.6, 100.4, 108.8, 4, 11.8), b(-12.4, -12.1, 100.4, 113, 4, 11.8)], 'Lid')


FOES = [dict(kind='Polisher', at=[-2.6, 87.6, S], yaw=160, room='Climb'), dict(kind='Courier', at=[-1.6, 98.6, S + 3], yaw=175, room='Climb', hold=1.5), dict(kind='Polisher', at=[12.2, 88.4, S], yaw=250, room='Climb'),
    # a pack comes down the lane
    *[dict(kind='Scuff', at=[x, y, S + LH], yaw=90, room='Lane') for x, y in ((-16.6, 97.4), (-17.5, 98.6), (-18.6, 97.5), (-19.3, 98.9))],
    # on the ledge a drummer, and behind it a marksman with the harbor at his back
    dict(kind='Drummer', at=[-23.2, 101.6, S + LH], yaw=150, room='Ledge'), dict(kind='Courier', at=[-22.6, 105.4, S + LH], yaw=170, room='Ledge', hold=2.0),
    dict(kind='Polisher', at=[-16.8, 107.4, S + LH], yaw=200, room='Ringers'),
    dict(kind='Bellringer', at=[2.0, 139.0, S + YH], yaw=180, room='Nave'),
    # they keep the lift, with their backs to the cathedral: from the clock to its doors nobody has to fight
    dict(kind='Drummer', at=[11.6, 104.8, S + YH], yaw=200, room='Close'), dict(kind='Polisher', at=[8.4, 103.2, S + YH], yaw=185, room='Close'), dict(kind='Polisher', at=[13.4, 107.2, S + YH], yaw=170, room='Close'), dict(kind='Courier', at=[6.0, 102.0, S + YH], yaw=178, room='Close', hold=2.0)]
ROUTE = [[0, 84.6, 0], [0, 89.5, 0], [-2, 91.5, .1], [-2, 97.2, 2.9], [-5, 98, 3], [-8, 98, 3], [-14.4, 98, 5], [-22.5, 98, 5], [-23.5, 104, 5], [-20.9, 98.6, 5], [-16.5, 98.4, 5], [-16.5, 101.6, 5], [-16.2, 103, 5], [-13.8, 102.2, 5], [-13.75, 109.6, 8], [-16.5, 110.9, 8], [-20.6, 110.9, 8], [-23, 114, 8], [-22.1, 117.6, 8], [-21, 116.4, 8], [-14, 116.4, 10], [-10, 113, 10], [2, 110, 10], [12.9, 103, 10], [12.9, 96, 10], [12.9, 91.4, 10]]
VIEWS = {'foot': ((-1.5, 84.4, 5.0), (1.0, 100, 9.5)), 'steps': ((-2.3, 90.2, 5.1), (-1.0, 104, 11.5)), 'lift': ((9.4, 89.0, 4.9), (13.4, 93.5, 9)), 'lane': ((-5.2, 98.6, 8.0), (-16, 97.8, 9.2)), 'ledge': ((-21.2, 95.2, 10.0), (-25, 108, 9.6)), 'sea': ((-22.0, 101.4, 10.1), (-40, 104, 6)), 'ringers': ((-15.4, 101.8, 10.0), (-17.6, 110, 9.6)), 'gallery': ((-14.4, 111.8, 13.0), (-18, 102.5, 9.4)), 'clock': ((-25.0, 111.6, 13.1), (-22.2, 119, 12.6)), 'last': ((-21.4, 116.4, 13.1), (-8, 116.6, 17.5)), 'yard': ((-10.2, 101.9, 15.1), (4, 116, 20)), 'portal': ((2.4, 106, 15.0), (2, 116, 18.5)), 'back': ((2.0, 113, 15.3), (0, 60, 6)), 'bridge': ((12.9, 102.5, 15.1), (12.9, 90, 13.6)), 'nave': ((2, 122.5, 15.3), (2, 140, 18.5)), 'nave2': ((11.5, 145.5, 15.3), (-4, 128, 18)), 'nave3': ((2, 143, 15.4), (2, 120, 20)), 'aisle': ((-11.9, 123.5, 15.2), (-10, 142, 15.8)), 'high': ((-30, 80, 34), (-4, 106, 10)), 'square': ((0, 60, 4.9), (1, 110, 17))}


def build():
    material('col'); [f() for f in (climb, lane, ringers, ledge, yard, nave)]; beyond(((28, 92, 14, 9, 18, 'plaster_sea'), (40, 106, 14, 12, 26, 'limestone_wall'))); l = lid(); l.hide_render = True; info['foes'] += FOES; info['route'] = [[x, y, S + h] for x, y, h in ROUTE]; return rooms + H.pieces, None


PLAIN.update({'wood': (.16, .13, .10), 'lamp_warm': (1, .74, .42)})
if __name__ == '__main__':
    reset(); [material(n, emit=e) for n, e in (('lamp', (.75, .95, .88)), ('lamp_warm', (1, .70, .36)))]; objs, _ = build()
    for o in objs:
        for sl in o.material_slots:
            if sl.material and sl.material.name in ('limestone_plain', 'limestone_trim'): sl.material = material(sl.material.name + '_old')
    print('triangles', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs})
    A = os.path.join(TEX, '..', 'World')
    if '--rough' in sys.argv: L.clear_props(); export('/tmp/w/Heights.fbx', anim=False); sys.exit()
    L.bake(objs); L.clear_props(); export(os.path.join(A, 'Heights.fbx'), anim=False); info['route'] = [dict(at=q) for q in info['route']]; info['views'] = [dict(name=n, eye=list(a), look=list(b)) for n, (a, b) in VIEWS.items()]; json.dump(info, open(os.path.join(A, 'Heights.json'), 'w'), indent=1)
