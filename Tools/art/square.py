"""Centennial Square, still dressed for the city's hundredth birthday, and the way up to it. Run: python square.py [preview.png [view,view]]
Same coordinates as hall.py and lab.py. The hall's gate at y 12 leads up to City Hall's terrace, along the arcade and through the tram into the square."""
import sys, json
import lab as L
from lab import *

S, T = 3.3, 4.5                              # height of the square and of City Hall's terrace
rng = np.random.default_rng(2045); H.rng = L.rng = rng
info = L.info; spots_ = L.spot
G3 = lambda x, y, z=0.0: np.array([x, y, S + z], float)
for n in ('sign_tram', 'sign_hall', 'sign_stop', 'sign_toys', 'sign_photo', 'sign_cakes', 'sign_ice', 'sign_rope', 'sign_fruit', 'sign_soda', 'sign_clay', 'sign_gifts'): PLAIN.pop(n, None)


# ------------------------------------------------------------------ building parts
def ground(x0, x1, y0, y1, z, mat='flagstone'): L.floor(x0, x1, y0, y1, z - Z, mat)


def steps(c, yaw, width, n, rise, go, z0, mat='limestone_plain', worn=True):
    """Steps that climb along yaw from c, with a smooth slope to walk on."""
    d, t = aim(yaw, 0), aim(yaw + 90, 0); c = np.array([c[0], c[1], 0], float)
    for i in range(n): stone((width, go + .05, rise * (i + 1) if n < 10 else rise + .12), c + d * (i + .5) * go + Ua * (z0 + (rise * (i + 1) / 2 if n < 10 else (i + .5) * rise - .06)), mat if not worn or i % 4 else 'limestone_trim', yaw, bev=.02, cut=2)
    h, l = n * rise, n * go; a = math.degrees(math.atan2(h, l)); up = np.array([-d[0] * sin(rad(a)), -d[1] * sin(rad(a)), cos(rad(a))]); col((width, math.hypot(h, l) + .05, .4), c + d * l / 2 + Ua * (z0 + h / 2 + .02) - up * .2, yaw, -a)


def signboard(tex, c, yaw, w, h, t=.10):
    """An enamel sign in its frame: a tray of sheet steel with the picture a little back from its edge. yaw points out of the wall."""
    o = aim(yaw, 0); G = turn(c, yaw); part((w + .04, t - .012, h + .04), c, 'steel', yaw, bev=.004); keep(flat(tex, np.array(c) + o * (t / 2 - .004), o, w, h))
    for s in (-1, 1): part((w + .10, t, .035), G(0, .004, s * (h / 2 + .017)), 'steel', yaw, bev=.008); part((.035, t, h + .02), G(s * (w / 2 + .017), .004, 0), 'steel', yaw, bev=.008)


# Twenty-five years of salt air: whole stretches of copper and steel have gone to rust. Near places rust together
_part, _rod, _lathe = part, rod, lathe
def eaten(at, mat):
    if mat not in ('patina', 'steel', 'porcelain'): return mat
    v = math.sin(at[0] * .9 + 1.3) + math.sin(at[1] * 1.1 - .7) + math.sin(at[2] * 1.7 + at[0] * .4)
    return 'rust' if v > (.15 if mat == 'patina' else .9) else 'steel_rust' if mat == 'steel' else mat
def part(size, at, mat, *a, **k): return _part(size, at, eaten(at, mat), *a, **k)
def rod(name, a, b, r, mat, *q, **k): return _rod(name, a, b, r, eaten(a, mat), *q, **k)
def lathe(name, profile, at, axis, mat, *q, **k): return _lathe(name, profile, at, axis, eaten(at, mat), *q, **k)
grow = np.random.default_rng(77)               # its own dice, so the rest stays where it is


def cable(a, b, sag=.5, n=8, r=.022):
    """A torn line from a to b."""
    a, b = np.array(a, float), np.array(b, float); f = lambda u: a + (b - a) * u - Ua * sag * 4 * u * (1 - u); [keep(_rod('cable', f(i / n), f((i + 1) / n), r, 'pupil', seg=6, cap=.2)) for i in range(n)]
def torn(a, foot, d):
    """A line that came off its mast: it falls by its own weight, lies in a curve on the ground, and its bare end still sparks."""
    a = np.array(a, float); h = a[2] - S; side = np.array([d[1], -d[0], 0]); at = lambda x, y, z: np.array([a[0], a[1], S]) + d * x + side * y + Ua * z
    way = [at(-.08, 0, h - .02), at(0, 0, h), at(.10, 0, h * .72), at(.17, .02, h * .42), at(.27, .03, h * .17), at(.44, .05, .30), at(.74, .09, .055), at(1.12, .20, .022), at(1.50, .44, .022), at(1.66, .80, .022), at(1.48, 1.12, .022), at(1.14, 1.20, .022), at(.92, 1.06, .07), at(.86, .98, .12)]; pts = []
    for p0, p1, p2, p3 in zip(way, way[1:], way[2:], way[3:]): pts += [.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3) for t in (0, .25, .5, .75)]
    [keep(_rod('cable', p, q, .018, 'pupil', seg=6, cap=.2)) for p, q in zip(pts, pts[1:])]
    e = pts[-1]; w = unit(e - pts[-2]); [keep(_rod('wire', e, e + unit(w + side * k * .5 + Ua * j * .5) * .07, .005, 'brass', seg=4)) for k, j in ((-1, .3), (0, 1), (1, .2))]; sparks(e + Ua * .10)
def sparks(at): lamp(at, [1, .74, .42], 0, 5, 'spark')


# ------------------------------------------------------------------ the kit: windows, shop fronts and doors, built the way they are built
# Sizes from real ones: a shop front stands on a riser of 50 cm with a sill, pilasters left and right carry consoles, between them the fascia with the name and a cornice on top;
# a window sits 15 cm behind its stone surround, its sill reaches out further than its jambs so that the rain drips clear. Its own dice, so nothing else moves.
kit = np.random.default_rng(88); PAINT = ('paint_mint', 'paint_red', 'paint_cream', 'paint_rose')
def panes(P, yaw, x0, x1, z0, z1, nx, splits, n, wood, whole=.5, bar=.045):
    """Glass in its bars. P(x, n, z): a point in front of the wall. splits: heights of the cross bars. What is broken leaves its teeth in the corners."""
    w = (x1 - x0) / nx; zs = [z0, *splits, z1]; sg = 1 if (P(1, 0, 0) - P(0, 0, 0)) @ body(yaw, 0, 0)[:, 0] > 0 else -1
    for i in range(nx + 1): _part((bar, .06, z1 - z0), P(x0 + w * i, n, (z0 + z1) / 2), wood, yaw, bev=.008)
    for z in zs: _part((x1 - x0 + bar, .055, bar), P((x0 + x1) / 2, n, z), wood, yaw, bev=.008)
    for i in range(nx):
        for a, b in zip(zs, zs[1:]):
            c, ww, hh, r = x0 + w * (i + .5), w - bar, b - a - bar, kit.random()
            if r < whole: _part((ww, .010, hh), P(c, n - .005, (a + b) / 2), 'glass', yaw, bev=0, density=32); continue
            for sx in (-1, 1):
                for sz in (-1, 1):
                    if kit.random() < .62: k, l = kit.uniform(.12, .55) * ww, kit.uniform(.10, .45) * hh; q = [(0, 0), (k, 0), (k * kit.uniform(.3, .6), l * kit.uniform(.25, .5)), (0, l)]; keep(place(H.slab([(-sx * sg * x, -sz * z) for x, z in q], -.005, .005, 'glass', 0), P(c + sx * ww / 2, n - .005, (a + b) / 2 + sz * hh / 2), yaw))


def window(c, T_, N_, yaw, ww, wh, state=1.0, nx=2):
    """A window of the ground floor: stone surround, sill, lintel with a keystone, bars and glass behind them. state under .2: boarded up."""
    P = lambda x, n, z: c + T_ * x + N_ * n + Ua * z; out = yaw + 180; _part((ww, .02, wh), P(0, .012, 0), 'pupil', yaw, bev=0)
    panes(P, out, -ww / 2 + .02, ww / 2 - .02, -wh / 2 + .02, wh / 2 - .02, nx, (wh * .16,), .055, 'oak', .45 if state > .2 else .1)
    for s in (-1, 1): part((.17, .24, wh + .02), P(s * (ww / 2 + .085), .10, 0), 'limestone_plain', yaw, bev=.03, density=32)
    part((ww + .52, .30, .24), P(0, .12, wh / 2 + .12), 'limestone_trim', yaw, bev=.035, density=32); part((.24, .36, .34), P(0, .13, wh / 2 + .15), 'limestone_plain', yaw, bev=.04, density=32, taper=.8); part((ww + .48, .42, .11), P(0, .15, -wh / 2 - .055), 'limestone_trim', yaw, pitch=-4, bev=.03, density=32)
    for s in (-1, 1): part((.16, .24, .18), P(s * (ww / 2 + .08), .11, -wh / 2 - .20), 'limestone_plain', yaw, bev=.03, density=32, taper=.7)
    if state < .2:
        for y_ in (-.30, .02, .32): _part((ww + kit.uniform(.10, .30), .035, .19), P(0, .245, wh * y_), 'oak', yaw, roll=kit.normal(0, 7), bev=.008)


def shopfront(c, T_, N_, yaw, ws, paint, deep=.24, sign=None, sw=1.2, open_=False, nx=2):
    """A shop front with its door on one side. c: middle of its foot on the wall. open_: the glass is gone and what stood in the window can be reached."""
    P = lambda x, n, z: c + T_ * x + N_ * n + Ua * z; out = yaw + 180; d = deep; hx = ws / 2; dw = .86; x1 = hx - .20; xd = x1 - dw; x0 = -hx + .20; xw = xd - .12; m = (x0 + xw) / 2; w = xw - x0
    part((ws + .10, d + .08, .12), P(0, (d + .08) / 2, .06), 'limestone_trim', yaw, bev=.02, density=32); _part((w + .1, d, .52), P(m, d / 2, .38), paint, yaw, bev=.01); k = w / nx
    for i in range(nx): _part((k - .12, .03, .32), P(m + (i - (nx - 1) / 2) * k, d + .008, .38), paint, yaw, bev=.012)
    _part((w + .12, d + .08, .07), P(m, (d + .08) / 2, .665), 'oak', yaw, bev=.012); _part((ws - .3, .02, 2.42), P(0, .012, 1.32), 'pupil', yaw, bev=0); panes(P, out, x0, xw, .72, 2.50, nx, (2.06,), d - .03, paint, 0 if open_ else .5)
    for x, e in ((-hx + .09, .18), (hx - .09, .18), (xw + .06, .10)):
        _part((e, d + .05, 2.40), P(x, (d + .05) / 2, 1.32), paint, yaw, bev=.012); _part((e * .55, .02, 1.5), P(x, d + .055, 1.45), paint, yaw, bev=.008); _part((e + .07, d + .11, .30), P(x, (d + .11) / 2, .25), paint, yaw, bev=.015); _part((e + .06, d + .10, .09), P(x, (d + .10) / 2, 2.51), paint, yaw, bev=.015)
        if e > .15: keep(place(H.slab([(0, 0), (d + .07, .05), (d + .10, .14), (d + .06, .22), (d + .16, .36), (d + .18, .44), (0, .44)], -.10, .10, paint, .01), P(x, 0, 2.56), math.degrees(math.atan2(-N_[1], N_[0]))))      # the console: a scroll seen from the side
    # the door: a panel below, glass above, a light over it
    xm = (xd + x1) / 2; n = .07; _part((dw - .02, .04, .82), P(xm, n, .55), paint, yaw, bev=.006); _part((dw - .26, .02, .50), P(xm, n + .026, .56), paint, yaw, bev=.010)
    for x in (xd + .06, x1 - .06): _part((.10, .05, 2.02), P(x, n, 1.14), paint, yaw, bev=.008)
    for z in (.98, 2.10): _part((dw - .02, .05, .12), P(xm, n, z), paint, yaw, bev=.008)
    panes(P, out, xd + .11, x1 - .11, 1.04, 2.05, 1, (1.55,), n, paint, .3); panes(P, out, xd, x1, 2.19, 2.50, 2, (), n, paint, .5); keep(ball('knob', P(xd + .07, n + .06, 1.10), .03, 'brass', seg=10)); _part((.05, .012, .22), P(xd + .07, n + .03, 1.08), 'brass', yaw, bev=.003)
    _part((ws - .36, d + .02, .38), P(0, (d + .02) / 2, 2.72), 'oak' if sign else paint, yaw, bev=.01); _part((ws + .10, d + .14, .07), P(0, (d + .14) / 2, 2.95), paint, yaw, bev=.015); _part((ws + .26, d + .26, .09), P(0, (d + .26) / 2, 3.04), paint, yaw, bev=.02)
    if sign: signboard(sign, P(0, d + .03, 2.72), out, sw, .30, .03)
    col((w + .30, d, .72 if open_ else 2.6), P(m, d / 2, .36 if open_ else 1.3), yaw, name='COL_wood'); [col((.18, d, 2.6), P(s * (hx - .09), d / 2, 1.3), yaw, name='COL_wood') for s in (-1, 1)]
    return [(m, w + .1), (xd, x1)]


def panel_door(c, T_, N_, yaw, dw=1.02, dh=2.16, paint='paint_mint'):
    """A front door: step, surround, a leaf of stiles, rails and panels, a light above it, a handle and a letter flap."""
    P = lambda x, n, z: c + T_ * x + N_ * n + Ua * z; out = yaw + 180; z0 = .14; top = z0 + dh
    part((dw + .62, .30, z0), P(0, .15, z0 / 2), 'limestone_trim', yaw, bev=.02, density=32); _part((dw, .03, dh), P(0, .02, z0 + dh / 2), paint, yaw, bev=0)
    for x in (-dw / 2 + .06, 0, dw / 2 - .06): _part((.12 if x else .09, .035, dh), P(x, .05, z0 + dh / 2), paint, yaw, bev=.008)
    for z, h in ((.11, .22), (.94, .16), (1.62, .12), (dh - .07, .14)): _part((dw, .034, h), P(0, .0505, z0 + z), paint, yaw, bev=.008)
    for s in (-1, 1):
        for a, b in ((.22, .86), (1.02, 1.56), (1.68, dh - .14)): _part((dw / 2 - .25, .02, b - a - .10), P(s * (dw / 4 - .02), .040, z0 + (a + b) / 2), paint, yaw, bev=.009)
    keep(ball('knob', P(dw / 2 - .06, .10, z0 + 1.02), .034, 'brass', seg=10)); _part((.055, .012, .18), P(dw / 2 - .06, .073, z0 + 1.0), 'brass', yaw, bev=.004); _part((.24, .014, .06), P(0, .075, z0 + .94), 'brass', yaw, bev=.004)
    for z in (.30, 1.85): _part((.02, .03, .12), P(-dw / 2 + .01, .072, z0 + z), 'steel_rust', yaw, bev=.004)
    _part((dw + .02, .10, .09), P(0, .06, top + .045), paint, yaw, bev=.012); _part((dw, .02, .36), P(0, .012, top + .27), 'pupil', yaw, bev=0); panes(P, out, -dw / 2 + .02, dw / 2 - .02, top + .11, top + .45, 3, (), .05, paint, .6)
    for s in (-1, 1): part((.20, .26, top + .48), P(s * (dw / 2 + .10), .12, (top + .48) / 2), 'limestone_plain', yaw, bev=.035, density=32); part((.28, .30, .26), P(s * (dw / 2 + .11), .14, .13), 'limestone_trim', yaw, bev=.03, density=32); part((.16, .30, .26), P(s * (dw / 2 + .10), .16, top + .58), 'limestone_plain', yaw, bev=.03, density=32, taper=.6)
    part((dw + .46, .28, .20), P(0, .13, top + .57), 'limestone_trim', yaw, bev=.03, density=32); part((dw + .78, .44, .13), P(0, .20, top + .74), 'limestone_trim', yaw, pitch=-3, bev=.03, density=32)


def store_door(c, T_, N_, yaw, dw=2.1, dh=2.75, paint='paint_red'):
    """The door of a warehouse: two leaves of upright boards on ledges, long strap hinges, a bar across."""
    P = lambda x, n, z: c + T_ * x + N_ * n + Ua * z; part((dw + .5, .30, .10), P(0, .15, .05), 'limestone_trim', yaw, bev=.02, density=32); n = 5; w = dw / 2 / n; _part((dw, .02, dh), P(0, .012, .1 + dh / 2), 'pupil', yaw, bev=0)
    for s in (-1, 1):
        for i in range(n): _part((w - .012, .05, dh - kit.uniform(0, .05)), P(s * (i + .5) * w + s * .004, .045 + kit.uniform(0, .008), .12 + dh / 2), paint, yaw, roll=kit.normal(0, .25), bev=.008)
        for z in (.55, 1.5, 2.45): _part((dw / 2 - .10, .018, .085), P(s * (dw / 4 + .04), .086, .1 + z * dh / 2.75), 'steel_rust', yaw, bev=.006); keep(_rod('pin', P(s * (dw / 2 + .015), .09, .02 + z * dh / 2.75), P(s * (dw / 2 + .015), .09, .18 + z * dh / 2.75), .028, 'steel_rust', seg=8)); [keep(_lathe('nail', [(.018, 0), (.018, .008), (.008, .014)], P(s * x, .094, .1 + z * dh / 2.75), N_, 'rust', 6)) for x in (.20, dw / 4 + .05, dw / 2 - .10)]
        part((.24, .28, dh + .15), P(s * (dw / 2 + .13), .13, (dh + .15) / 2), 'limestone_plain', yaw, bev=.04, density=32); _part((.05, .05, .16), P(s * .30, .12, 1.15), 'steel_rust', yaw, bev=.01)
    _part((.95, .05, .09), P(0, .15, 1.15), 'oak', yaw, bev=.01); part((dw + .62, .34, .30), P(0, .15, dh + .28), 'limestone_trim', yaw, bev=.04, density=32); part((.26, .40, .42), P(0, .16, dh + .31), 'limestone_plain', yaw, bev=.04, density=32, taper=.8)


def crest_on_post(at, yaw, h, pitch=-4, bites=(), seed=5, foot=(.75, .92)):
    """The city's shield on a float: its foot in a socket, two struts from its back down to plates on the deck."""
    at = np.array(at, float); G = turn(at, yaw); k = .22; keep(_lathe('socket', [(.26, 0), (.26, .05), (.16, .10), (.13, k + .05), (.15, k + .07), (.15, k + .16), (.06, k + .17)], at, Ua, 'steel_rust', 14)); H.crest(G(0, 0, k), yaw, h, pitch, bites, board='paint_mint', edge='steel_rust', bolt='paint_cream', seed=seed); b = body(yaw, pitch, 0)
    for s in (-1, 1): p = G(0, 0, k) + b @ np.array([s * h * .26, -.05, h * .84]); q = G(s * foot[0], -foot[1], .02); keep(_rod('strut', q, p, .024, 'steel_rust', seg=8)); _part((.16, .16, .025), q, 'steel_rust', yaw, bev=.006); col((.10, .10, h * .6), (p + q) / 2, yaw, name='COL_metal')
    c = G(0, 0, k) + b @ np.array([0, 0, h * .56]); col((h * .86, .14, h * .88), c, yaw, pitch, name='COL_metal')


def cake(G, yaw, tiers, x=0.0, y=0.0):
    """A cake of painted boards: each tier with its icing running over the edge, beads round its foot, candles on top. tiers: (radius, height, paint)."""
    z = 0.0
    for i, (r, h, m) in enumerate(tiers):
        c = G(x, y, 0) + Ua * z; keep(_lathe('tier', [(r, 0), (r, h - .03), (r - .03, h), (.05, h)], c, Ua, m, 28)); nb = int(2 * math.pi * r / .16); icing = 'paint_cream' if m != 'paint_cream' else 'paint_rose'
        keep(_lathe('ice', [(r + .012, h - .13), (r + .045, h - .10), (r + .045, h - .02), (r + .015, h + .022), (.05, h + .024)], c, Ua, icing, 28)); nd = int(2 * math.pi * r / .24)
        for j in range(nd):
            a = 360 * (j + .5) / nd; l = kit.uniform(.06, .20)
            if kit.random() < .9: keep(_rod('drip', c + aim(a, 0) * (r + .012) + Ua * (h - .10), c + aim(a, 0) * (r + .012) + Ua * (h - .13 - l), .042, icing, .030, 8, cap=.8))
        for j in range(nb):
            if kit.random() < .93: a = 360 * j / nb; keep(ball('bead', c + aim(a, 0) * (r + .035) + Ua * .045, .055, icing, seg=8))
        if i < len(tiers) - 1:
            r1 = (r + tiers[i + 1][0]) / 2 + .01; nc = max(6, int(2 * math.pi * r1 / .42))
            for j in range(nc):
                a = 360 * (j + .25) / nc; lean_ = unit(Ua + aim(kit.uniform(0, 360), 0) * (.02 if kit.random() < .7 else .25)); b = c + aim(a, 0) * r1 + Ua * (h + .02); l = .24 if kit.random() < .8 else .11; keep(_rod('candle', b, b + lean_ * l, .019, ('paint_red', 'paint_mint')[j % 2], seg=7)); keep(_rod('wick', b + lean_ * l, b + lean_ * (l + .03), .004, 'pupil', seg=4))
        for a in (0, 45): col((r * 1.86, r * .80, h), c + Ua * h / 2, yaw + a, name='COL_wood'); col((r * .80, r * 1.86, h), c + Ua * h / 2, yaw + a, name='COL_wood')
        z += h
    return z


def front(p, q, z0, floors, inside, mat='plaster_sand', bay=2.6, shop=(), h0=3.9, h=3.1, lit=(), sill=True, doors=(), bites=None, fallen=False, bare=()):
    """The front of a building of the fifties with a touch of Gothic: piers between the windows, rounded cornices, pointed heads on top.
    bites: (middle, half width, depth) in metres along it and down from its top, where it has come down. None: chosen by chance."""
    p, q = np.array(p, float), np.array(q, float); LEN = np.linalg.norm(q - p); t = (q - p) / LEN; n = np.array([-t[1], t[0]]); n = n if (np.array(inside) - p) @ n > 0 else -n
    T_, N_ = np.array([*t, 0]), np.array([*n, 0]); yaw = math.degrees(math.atan2(-n[0], -n[1])); O = np.array([*p, 0]); top = z0 + h0 + (floors - 1) * h; k = rng.uniform(0, 4); tall = top - z0 - h0; rag = H._fb(int(grow.integers(9999)))
    if bites is None: bites = [(grow.uniform(.06, .94) * LEN, grow.uniform(1.6, 3.4), grow.uniform(.35, .95) * tall) for _ in range(max(1, round(LEN / 9)))]
    def gone(s, z, more=0.0): return z > z0 + h0 + .1 and any(z > top + .5 - (d + more) * max(0, 1 - (abs(s - c) / (w + more)) ** 1.7) + 1.5 * (rag(s * 1.3 + 40, z * 1.3) - .5) for c, w, d in bites)
    def rooted(there, nu, nv):              # only what still rests on the wall below: a piece that touches nothing would have come down
        left = {(i, j) for i in range(nu) for j in range(nv) if there((i + .5) / nu, (j + .5) / nv)}; edge = [(i, 0) for i in range(nu) if (i, 0) in left]; held = set()
        while edge:
            c_ = edge.pop()
            if c_ not in held: held.add(c_); i, j = c_; edge += [q_ for q_ in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)) if q_ in left]
        return lambda u, v: (int(u * nu), int(v * nv)) in held
    def face(a, b, z_, z1_, m, cell=1.6, hole=None, off=0.0): hole = rooted(hole, max(1, round((b - a) / cell)), max(1, round((z1_ - z_) / min(cell, 1.2)))) if hole else None; fn = lambda u, v: (O + T_ * (a + (b - a) * u) + N_ * off + Ua * (z_ + (z1_ - z_) * v), (a + (b - a) * u + k, z_ + (z1_ - z_) * v)); keep(face_to(grid('w', fn, max(1, round((b - a) / cell)), max(1, round((z1_ - z_) / min(cell, 1.2))), m, hole), O + T_ * (a + b) / 2 + N_ * 4 + Ua * (z_ + z1_) / 2))
    face(0, LEN, z0 + h0, top, mat, .42, lambda u, v: not gone(u * LEN, z0 + h0 + v * tall)); face(0, LEN, z0 + h0, top, 'wall_core', .42, lambda u, v: not gone(u * LEN, z0 + h0 + v * tall, -.45), -.22); nb = max(1, round(LEN / bay)); w = LEN / nb
    face(0, LEN, z0 - .3, z0 + h0, 'limestone_wall'); col((LEN, .6, top - z0 + 2), O + T_ * LEN / 2 - N_ * .3 + Ua * (z0 + top) / 2, yaw); col((LEN, .30, h0), O + T_ * LEN / 2 + N_ * .15 + Ua * (z0 + h0 / 2), yaw)      # street level: out to the piers
    for c, bw, d in bites:                   # what the holes show: bare rooms, broken floors, bent iron
        a, b = max(-.4, c - bw - 2.6), min(LEN + .4, c + bw + 2.6); fn = lambda u, v: (O + T_ * (a + (b - a) * u) - N_ * 2.7 + Ua * (z0 + h0 + (tall - .4) * v), (a + (b - a) * u, tall * v)); keep(face_to(grid('back', fn, max(2, round((b - a) / .6)), max(2, round(tall / .6)), 'wall_core', lambda u, v: v < .80 + .4 * (rag(u * 9, v * 3) - .5)), O + T_ * c + N_ * 4 + Ua * (z0 + top) / 2))
        for f in range(floors - 1):
            z_ = z0 + h0 + f * h; x = a
            while x < b: ww = grow.uniform(.7, 1.4); dep = 2.5 if not gone(x + ww / 2, z_ + .3) else grow.uniform(.5, 2.0); stone((ww, dep, .24), O + T_ * (x + ww / 2) - N_ * (2.7 - dep / 2) + Ua * z_, 'limestone_wall', yaw, grow.normal(0, 2), grow.normal(0, 2), .03); x += ww
        for i in range(7):
            s_ = c + grow.uniform(-1, 1) * bw; zz = top
            while zz > z0 + h0 and gone(s_, zz): zz -= .25
            if 0 < s_ < LEN and zz > z0 + h0 + .3: a_ = O + T_ * s_ - N_ * .12 + Ua * (zz - .3); m_ = a_ + np.array([grow.normal(0, .12), grow.normal(0, .12), grow.uniform(.5, .9)]); keep(_rod('iron', a_ - Ua * .7 + N_ * .04, m_, .018, 'rust', seg=5, density=32)); keep(_rod('iron', m_, m_ + np.array([grow.normal(0, .35), grow.normal(0, .35), grow.uniform(.1, .5)]), .018, 'rust', seg=5, density=32))
        if fallen: m_ = O + T_ * c + N_ * 1.3; heap((m_[0], m_[1]), min(2.2, bw * .8), 14, against=((math.degrees(math.atan2(-N_[0], -N_[1])), 1.3),))
    under_ = []
    for z_, d, hh in ((z0 + .22, .22, .50), (z0 + h0, .34, .30), (top, .60, .26), (top + .24, .44, .22)):
        m_ = max(1, round(LEN / (1.3 if z_ > z0 + 1 else 4))); l_ = (LEN + d) / m_
        for i in range(m_):
            s_ = -d / 2 + (i + .5) * l_
            if z_ > z0 + h0 + .5 and (gone(s_, z_ - .2) or grow.random() < .10): continue
            dz_, rl_ = grow.normal(0, .012), grow.normal(0, .8) if z_ > z0 + 1 else 0
            if z_ == top: under_.append(s_)
            if z_ > top and not any(abs(s_ - q_) < l_ * .8 for q_ in under_): continue      # the upper course only where the lower one still lies
            stone((l_ + .01, d * 2, hh), O + T_ * s_ + Ua * (z_ + dz_), yaw=yaw, roll=rl_, bev=.06, cut=1 if l_ > 1.6 else 0)
    for i in range(nb + 1):
        s_ = min(max(i * w, .2), LEN - .2); m_ = max(1, round(tall / 1.5)); stone((.56, .44, h0 - .2), O + T_ * min(max(i * w, .25), LEN - .25) + N_ * .10 + Ua * (z0 + h0 / 2), yaw=yaw, bev=.10, cut=1)
        for j_ in range(m_):
            z_ = z0 + h0 + (j_ + .5) * tall / m_
            if not gone(s_, z_ + .5): stone((.42, .34, tall / m_ + .02), O + T_ * s_ + N_ * .08 + Ua * z_, 'limestone_plain', yaw, bev=.07, cut=1)
    for i in range(nb):
        s_ = (i + .5) * w; c = O + T_ * s_
        for f in range(floors - 1):
            z_ = z0 + h0 + f * h + h * .50; ww, wh = w * .48, h * .58; glass = 'lamp_warm' if (i, f) in lit else 'glass'; last = f == floors - 2
            if gone(s_ - ww / 2, z_ + wh / 2 + .2) or gone(s_ + ww / 2, z_ + wh / 2 + .2): continue
            state = 1 if (i, f) in lit else grow.random()         # glass left, glass gone, or boards across
            part((ww, .10, wh), c + N_ * .02 + Ua * z_, glass if state > .55 else 'pupil', yaw, bev=.01, density=32)
            for sx in (-1, 1): part((.15, .22, wh + .1), c + T_ * sx * (ww / 2 + .06) + N_ * .09 + Ua * z_, 'limestone_plain', yaw, bev=.03, density=32)
            _part((.05, .06, wh), c + N_ * .09 + Ua * z_, 'oak', yaw, bev=.008, density=32); [_part((ww, .055, .05), c + N_ * .09 + Ua * (z_ + wh * e_), 'oak', yaw, bev=.008, density=32) for e_ in (-.48, .12, .48)]      # the frame stays when the glass is gone
            if state < .20: [_part((ww * grow.uniform(1.0, 1.25), .04, .20), c + N_ * .215 + Ua * (z_ + wh * y_), 'oak', yaw, roll=grow.normal(0, 9), bev=.01, density=32) for y_ in (-.30, .02, .32)[:int(grow.integers(2, 4))]]
            if grow.random() < .88: part((ww + .34, .30, .12), c + N_ * .10 + Ua * (z_ - wh / 2 - .05), 'limestone_trim', yaw, roll=0 if grow.random() < .8 else grow.normal(0, 7), bev=.04, density=32)
            if last:
                for sx in (-1, 1):
                    if grow.random() < .8: part((ww * .62, .20, .14), c + T_ * sx * ww * .24 + N_ * .08 + Ua * (z_ + wh / 2 + .16), 'limestone_trim', yaw, roll=-sx * 32, bev=.04, density=32)
            elif grow.random() < .85: part((ww + .30, .26, .12), c + N_ * .09 + Ua * (z_ + wh / 2 + .06), 'limestone_trim', yaw, bev=.05, density=32)
            if grow.random() < .45: decal(c + T_ * grow.uniform(-.3, .3) * ww + N_ * .0 + Ua * (z_ - wh / 2 - .75), N_, 1.3, 'rust_decal', 180)
        street = c + Ua * z0
        if i in shop:            # a shop, its striped awning torn down or hanging by one arm
            grow.random(); shopfront(street, T_, N_, yaw, min(w * .80, 3.0), PAINT[int(kit.integers(3))]); hang_ = grow.uniform(8, 19) * grow.choice((-1, 1))
            up_ = grow.random() < .8
            if i in bare: pass
            elif up_: part((w * .84, 1.25, .05), c + N_ * .86 + Ua * (z0 + 2.58), 'awning', yaw, pitch=-44, roll=hang_, bev=.015, density=32); sail(c + N_ * .86 + Ua * (z0 + 2.58), w * .84, 1.25, yaw, -44, hang_, c + N_ * .02 + Ua * z0)
            else: (part((w * .70, .9, .05), c + N_ * .75 + Ua * (z0 + .225), 'awning', yaw + hang_, pitch=-28, bev=.015, density=32), col((w * .70, .9, .10), c + N_ * .75 + Ua * (z0 + .21), yaw + hang_, -28, name='COL_wood'))
        elif i in doors: store_door(street, T_, N_, yaw, paint=('paint_red', 'oak', 'paint_mint')[int(kit.integers(3))]) if h0 > 4 and w > 3 else panel_door(street, T_, N_, yaw, paint=('paint_mint', 'paint_red')[int(kit.integers(2))])
        elif h0 > 2: grow.random(); window(street + Ua * h0 * .50, T_, N_, yaw, w * .44, h0 * .42, kit.random())
        else: grow.random()
        for _ in range(int(grow.integers(1, 4))):          # creepers from roof to street
            x_ = grow.uniform(-.5, .5) * w; zt = top + .3
            while zt > z0 + h0 and gone(s_ + x_, zt - .4): zt -= .3
            zt = min(zt, top + .2) - (grow.uniform(0, .55) * tall if grow.random() < .6 else 0); card(f'ivy{grow.integers(2)}', c + T_ * x_ + N_ * .40 + Ua * zt, T_, -Ua, grow.uniform(1.7, 2.9), min(grow.uniform(2.8, 7.5), zt - z0 - .2), N_ * .16)
        if grow.random() < .6:
            s1, z1, k1, d1, e1 = s_ + grow.uniform(-.4, .4) * w, z0 + h0 + grow.uniform(.4, .8) * tall, grow.uniform(1.8, 2.8), f'crack_decal{grow.integers(2)}', grow.integers(4) * 90
            if not any(gone(s1 + x_ * k1, z1 + y_ * k1) for x_ in (-.5, 0, .5) for y_ in (-.5, 0, .5)): decal(O + T_ * s1 + Ua * z1, N_, k1, d1, e1)
        if grow.random() < .5: decal(c + T_ * w / 2 * .9 + Ua * (z0 + grow.uniform(1.0, 2.4)), N_, grow.uniform(1.4, 2.2), int(grow.integers(3)), grow.integers(4) * 90)
    return T_, N_, yaw


newels = []
def rail(p, q, z, h=1.05, mat='limestone_trim'):
    """Stone balustrade with turned posts."""
    p, q = np.array([*p, z], float), np.array([*q, z], float); d = unit(q - p); LEN = np.linalg.norm(q - p); yaw = math.degrees(math.atan2(d[0], d[1])) + 90; m = (p + q) / 2; stone((LEN, .34, .16), m + Ua * (h - .08), mat, yaw, bev=.05, cut=max(1, int(LEN / 2))); stone((LEN, .36, .20), m + Ua * .10, mat, yaw, bev=.04, cut=max(1, int(LEN / 2))); [rng.random() for _ in range(max(2, int(LEN / .42)))]; n = max(2, round((LEN - .46) / .25)); k = (h - .34) / .71
    for i in range(n):           # turned posts on square feet, a hand's width apart
        a = p + d * (.23 + (LEN - .46) * (i + .5) / n)
        if kit.random() < .94: part((.15, .15, .07), a + Ua * .235, 'limestone_plain', yaw, bev=.012, density=32); part((.15, .15, .06), a + Ua * (h - .19), 'limestone_plain', yaw, bev=.012, density=32); keep(_lathe('bal', [(.055, .0), (.068, .02), (.045, .06), (.076, .15), (.088, .22), (.080, .29), (.050, .42), (.040, .52), (.045, .56), (.062, .585), (.045, .61), (.055, .64)], a + Ua * .27, Ua, 'limestone_plain', 10, 32)) if k else None
    for e in (p, q):
        if any(np.linalg.norm(e - o) < .7 for o in newels): continue      # two rails that meet share their post
        newels.append(e); stone((.46, .46, h + .02), e + Ua * (h + .02) / 2, mat, yaw, bev=.03); stone((.56, .56, .12), e + Ua * (h + .06), mat, yaw, bev=.035); stone((.54, .54, .22), e + Ua * .11, mat, yaw, bev=.03); col((.46, .46, 2.2), e + Ua * 1.1, yaw); keep(_lathe('fin', [(.10, 0), (.13, .03), (.07, .08), (.17, .19), (.19, .28), (.16, .38), (.07, .45), (.03, .47)], e + Ua * (h + .12), Ua, 'limestone_plain', 14, 32))
    col((LEN, .36, 2.2), m + Ua * 1.1, yaw)


def fence(p, q, z, h=2.5, gap=.16, mat='steel'):
    """Iron railing you can see through."""
    p, q = np.array([*p, z], float), np.array([*q, z], float); d = unit(q - p); LEN = np.linalg.norm(q - p); n = max(2, int(LEN / gap))
    for zz in (.16, h - .30): keep(rod('r', p + Ua * zz, q + Ua * zz, .030, 'patina', seg=6, density=32))
    for i in range(1, n): a = p + d * LEN * i / n; e_ = h if i % 2 else h - .18; keep(rod('b', a + Ua * .05, a + Ua * (e_ - .10), .016, mat, seg=5, density=32)); keep(_lathe('spear', [(.012, 0), (.026, .04), (.018, .07), (.002, .15)], a + Ua * (e_ - .12), Ua, 'steel_rust', 5, 32))
    col((LEN, .16, 3.5), (p + q) / 2 + Ua * 1.75, math.degrees(math.atan2(d[0], d[1])) + 90)


def heave(x0, x1, y0, y1, z, n):
    """Paving that has come loose and tilted. Low enough to walk over."""
    for _ in range(n): k = grow.uniform(.55, 1.05); stone((k, k * grow.uniform(.6, .9), .16), (grow.uniform(x0, x1), grow.uniform(y0, y1), z - .035), 'flagstone', grow.uniform(0, 180), grow.normal(0, 5), grow.normal(0, 5), .03)


def heap(at, r, n, z=None, against=()):
    """Stones that have come down from a front, with what has grown over them since. against: (direction, distance) of the walls right beside it, so that nobody gets caught in the gap."""
    c = np.array([*at, S if z is None else z], float)
    load = []
    for i in range(n): a, d = rng.uniform(0, 360), r * math.sqrt(rng.random()); k = rng.uniform(.35, .85) * (1.1 - .4 * d / r); load.append((i % 2, i, k, aim(a, 0) * d, rng.uniform(0, 180), rng.normal(0, 14), rng.normal(0, 14)))
    under = []
    for up_, i, k, q, t1, t2, t3 in sorted(load, key=lambda e: e[:2]):      # the lower ones first; the others lie on what they fell on
        h = max([tp - .09 for p_, kj, tp in under if np.linalg.norm(p_ - q) < .36 * (k + kj)] + [0]) if up_ else 0; h = min(h, .62); stone((k, k * .7, k * .6), c + q + Ua * (k * .22 + h), ('limestone_plain', 'limestone_trim', 'plaster_sand')[i % 3], t1, t2, t3, .06); under.append((q, k, h + k * .52))
    turn = rng.uniform(0, 90)
    if not against: col((r * 1.5, r * 1.5, 1.0), c + Ua * .3, turn)
    for d, far in against:          # narrow in front, wide at the wall, without a notch anywhere: whoever runs into it slides past
        out, along, deep, tip = -aim(d, 0), aim(d + 90, 0), far + r * .75, r * .45; o = col((2, 2, 1.2), c + Ua * .3); M = o.matrix_basis.copy(); I = M.inverted()
        for v in o.data.vertices:
            w = ROT.T @ np.array(M @ v.co) - c; front_, side_ = w[0] > 0, math.copysign(1, w[1]); q = -out * far + out * (deep if front_ else -.1) + along * side_ * (tip + (0 if front_ else deep * .5)); v.co = I @ Vector(ROT @ (c + np.array([q[0], q[1], w[2]])))
    moss_pad(c + [r * .4, -r * .3, .05], r * .32, 5, .4); [fern_at(c + aim(rng.uniform(0, 360), 0) * r * rng.uniform(.5, 1.1), rng.uniform(.4, .9), rng) for _ in range(4)]


def round_(o):
    """Closes the seam of a tube and turns its skin outward."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.reverse_faces(bm, faces=list(bm.faces)); bm.to_mesh(o.data); bm.free(); return o


def frond(top, side_, d, w, l, bow, fold, n=7):
    """One palm leaf: a stiff green rib that bends under its own weight, and a row of leaflets on either side that hang from it at an angle, like a roof."""
    top, side_, d, bow = np.array(top, float), unit(side_), unit(d), np.array(bow, float); f = lambda s: top + d * l * s + bow * math.sin(s * 2.6) * (.35 + .65 * s); V, F, T = [], [], []
    for j in range(n + 1):
        s = j / n; t = unit(f(min(s + .02, 1)) - f(max(s - .02, 0))); down = np.cross(side_, t); down = down if down[2] < 0 else -down; q = f(s); k = rad(fold * (1 - .35 * s))
        V += [q - side_ * w / 2 * math.cos(k) + down * w / 2 * math.sin(k), q, q + side_ * w / 2 * math.cos(k) + down * w / 2 * math.sin(k)]; T += [(0, 1 - s), (.5, 1 - s), (1, 1 - s)]
    for j in range(n): F += [(3 * j, 3 * j + 1, 3 * j + 4, 3 * j + 3), (3 * j + 1, 3 * j + 2, 3 * j + 5, 3 * j + 4)]
    me = bpy.data.meshes.new('card'); me.from_pydata([tuple(ROT @ p) for p in V], [], F); uv = me.uv_layers.new(name='UVMap')
    for q in me.loops: uv.data[q.index].uv = T[q.vertex_index]
    me.materials.append(material('palm')); o = bpy.data.objects.new('card', me); bpy.context.collection.objects.link(o); H.growing.append(o)
    for j in range(5): keep(_rod('rib', f(j * .15), f((j + 1) * .15 + .005), .030 - .0048 * j, 'neck', .030 - .0048 * (j + 1), seg=6, density=32))


def palm(at, h, lean=(0, 0), n=11):
    at = np.array(at, float); pts = [at + np.array([lean[0] * (i / 7) ** 1.7, lean[1] * (i / 7) ** 1.7, h * i / 7]) for i in range(8)]
    # a royal palm: wide foot, a smooth grey trunk that swells a little halfway up, then the green neck the leaves grow from
    neck = .62; way = lambda t: at + np.array([lean[0] * t ** 1.7, lean[1] * t ** 1.7, h * t]); wide = lambda t: np.interp(t, (0, .03, .10, .45, .75, .86), (.30, .235, .175, .190, .150, .125)); knots = (0, .015, .03, .06, .10, .2, .32, .45, .58, .7, .8, .86); M_ = 14
    keep(round_(grid('trunk', lambda u, v: (lambda t, a: (way(t) + np.array([math.sin(a), math.cos(a), 0]) * wide(t) - Ua * (.06 if v == 0 else 0), (1.1 * u, h * t)))(float(np.interp(v, np.linspace(0, 1, len(knots)), knots)), 2 * math.pi * u), M_, len(knots) - 1, 'bark', smooth=True)))
    kn = (.86, .872, .90, .95, 1.0, 1.02); kr = (.125, .148, .155, .120, .075, .03); keep(round_(grid('neck', lambda u, v: (lambda t, r, a: (way(min(t, 1)) + Ua * h * max(0, t - 1) + np.array([math.sin(a), math.cos(a), 0]) * r, (1.0 * u, h * t)))(float(np.interp(v, np.linspace(0, 1, len(kn)), kn)), float(np.interp(v, np.linspace(0, 1, len(kn)), kr)), 2 * math.pi * u), 12, len(kn) - 1, 'neck', smooth=True)))
    c = pts[-1]; col((.4, .4, 3), at + Ua * 1.5)
    for i in range(n):
        a = 360 * i / n + rng.uniform(-12, 12); up = rng.uniform(5, 48) if i % 3 else rng.uniform(-35, -5); d = aim(a, up); side_ = aim(a + 90, 0); l = rng.uniform(2.4, 3.3); frond(way(1) + aim(a, 0) * .05 - Ua * (.16 if up < 0 else .02 * (i % 4)), side_, d, 1.35, l, (Ua * (-.55) - aim(a, 0) * .1) * (l / 3), 30 if up > 0 else 46)


def sail(at, w, d, yaw, pitch, roll, wall):
    """What holds an awning's cloth: a bar along its lower edge, two arms from the wall to that bar, and a short striped edge that hangs from it."""
    M = body(yaw, pitch, roll); G = lambda x, y, z: np.array(at, float) + M @ np.array([x, y, z]); N_ = aim(yaw, 0)
    lo = 1 if (M @ np.array([0, 1, 0]))[2] < 0 else -1; keep(_rod('bar', G(-w / 2 - .03, lo * d / 2, -.04), G(w / 2 + .03, lo * d / 2, -.04), .020, 'rust', seg=8, density=32)); keep(_rod('bar', G(-w / 2 + .02, -lo * (d / 2 - .03), -.04), G(w / 2 - .02, -lo * (d / 2 - .03), -.04), .020, 'rust', seg=8, density=32))
    for s in (-1, 1): e = G(s * w * .42, lo * (d / 2 - .02), -.045); b = e.copy(); b += N_ * ((np.array(wall) - e) @ N_); b[2] = wall[2] + 2.20; keep(_rod('arm', b, e, .018, 'rust', seg=6, density=32)); keep(_part((.12, .03, .16), b + N_ * .01, 'rust', yaw, bev=.006))
    n = 9; k_ = w / n
    for i in range(n):
        q = [(k_ / 2, 0), (k_ / 2, -.11)] + [(k_ / 2 * cos(rad(a)), -.11 - .06 * sin(rad(a))) for a in (30, 60, 90, 120, 150)] + [(-k_ / 2, -.11), (-k_ / 2, 0)]; keep(place(H.slab(q, -.007, .007, ('paint_mint', 'paint_cream')[i % 2], 0), G(-w / 2 + k_ * (i + .5), lo * (d / 2 + .012), .0), yaw + (0 if lo > 0 else 180), 0, roll * lo))


def mast(at, h=6.2, horn=False, lit=False):
    """Festoon mast with a gilded ball gone green."""
    a = np.array(at, float); keep(lathe('mast', [(.26, 0), (.26, .14), (.14, .30), (.085, .5), (.06, h), (.12, h + .05), (.12, h + .12), (.02, h + .30)], a, Ua, 'patina', 12, 32)); col((.3, .3, 3), a + Ua * 1.5)
    if horn: d = aim(rng.uniform(140, 220), -12); keep(_rod('arm', a + Ua * (h - 1.1), a + Ua * (h - 1.1) + d * .16, .032, 'steel_rust', seg=8)); keep(_lathe('clamp', [(.088, 0), (.088, .10), (.03, .10)], a + Ua * (h - 1.15), Ua, 'steel_rust', 12)); keep(lathe('horn', [(.07, 0), (.09, .12), (.17, .36), (.36, .56), (.33, .55), (.10, .14)], a + Ua * (h - 1.1) + d * .12, d, 'porcelain', 18, 32))
    if lit: keep(ball('globe', a + Ua * (h + .42), .24, 'lamp_warm', seg=16)); lamp(a + Ua * (h - .7), WARM, 1.9, 9)
    return a + Ua * (h - .1)


def string(a, b, sag=.7, broken=False):
    """Pennants between two masts."""
    a, b = np.array(a, float), np.array(b, float); LEN = np.linalg.norm(b - a); n = max(2, round(LEN / 2)); at = lambda s: a + (b - a) * s - Ua * sag * 4 * s * (1 - s)
    torn = broken or grow.random() < .45; stop = max(1, int(n * grow.uniform(.25, .7)))
    if torn:            # what is left hangs down close to its mast, and its end lies on the ground
        out = unit((b - a) * [1, 1, 0]); side_ = np.cross(out, Ua); high = a[2] - S - .03; rest = max(1.4, LEN * stop / n - high); rest = min(rest, 3.2)
        pts = [a + out * .8 * u ** 2 - Ua * high * u for u in (0, .25, .5, .75, .92)] + [a + out * (.8 + .25 + rest * u) - Ua * high + side_ * .35 * math.sin(4.2 * u) for u in (0, .34, .67, 1)]
        for p, q in zip(pts, pts[1:]): cable(p, q, 0, 1, .012)
        for p, q in zip(pts[5:], pts[6:]): p, q = p + Ua * .015, q + Ua * .015; bunt(p, q, unit(np.cross(q - p, Ua)) * grow.choice([-1, 1]), 0) if grow.random() > .3 else None
        return
    for i in range(n):
        cable(at(i / n), at((i + 1) / n), 0, 1, .012)
        if grow.random() < .42: continue
        p, q = at(i / n), at((i + 1) / n); bunt(p, q, -Ua, rng.uniform(-.25, .25))


def bunt(p, q, dn, sway):
    """One length of pennants under the line from p to q."""
    me = bpy.data.meshes.new('bunt'); sway = np.cross(unit(q - p), Ua) * sway; me.from_pydata([tuple(ROT @ v) for v in (p, q, q + dn * .95 + sway, p + dn * .95 + sway)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap')
    for k, w_ in enumerate([(0, 1), (1, 1), (1, 0), (0, 0)]): uv.data[k].uv = w_
    o = bpy.data.objects.new('bunt', me); bpy.context.collection.objects.link(o); me.materials.append(material('bunting')); growing.append(o)


def hang(i, at, along, back, w=1.25, h=3.7):
    """A banner sewn round a rod that two brackets hold off the wall. back: from the cloth to the wall."""
    at, a, back = np.array(at, float), unit(np.array(along, float)), np.array(back, float); card(f'banner{i}', at, -a, -Ua, w, h, -np.cross(a, Ua) * .05, n=6); keep(_rod('pole', at - a * (w / 2 + .14), at + a * (w / 2 + .14), .030, 'steel_rust', seg=8))
    for s in (-1, 1): e = at + a * s * (w / 2 + .07); keep(_rod('arm', e, e + back, .020, 'steel_rust', seg=6)); keep(_rod('arm', e + back * .12, e + back - Ua * .28, .014, 'steel_rust', seg=6)); keep(_lathe('plate', [(.07, 0), (.07, .025), (.03, .035)], e + back, -unit(back), 'steel_rust', 8)); keep(ball('fin', at + a * s * (w / 2 + .17), .052, 'patina', seg=10))


def weeds(x0, x1, y0, y1, z, n, size=(.3, .7)): [fern_at(np.array([rng.uniform(x0, x1), rng.uniform(y0, y1), z]), rng.uniform(*size), rng) for _ in range(n)]
def worn(x0, x1, y0, y1, z, n, crack=.45, size=(1.2, 2.6)): [decal((rng.uniform(x0, x1), rng.uniform(y0, y1), z), (0, 0, 1), rng.uniform(*size), f'crack_decal{rng.integers(2)}' if rng.random() < crack else int(rng.integers(3)), rng.integers(4) * 90) for _ in range(n)]


# ------------------------------------------------------------------ the way up from the Mason's hall
WY0, WY1, FY = 16.5, 26.6, 33.0              # foot and head of the stairs, City Hall's front
def way():
    n = 25; rise, go = T / n, .32; y0 = WY1 - n * go; w = 2.1; lev = lambda y: T * min(max((y - y0) / (n * go), 0), 1)
    ground(-w, w, 16.5, y0 + .05, -.02); col((2 * w + 1, 4.6, .6), (0, 14.4, -.32)); steps((0, y0), 0, 2 * w + .1, n, rise, go, 0)
    for s in (-1, 1):
        col((.6, 15, 12), (s * (w + .15), 19.4, 4))
        pts = [np.array([s * (w - .11), y, lev(y) + .95]) for y in (y0 + .05, WY1 - .05)]; L.handrail(pts, s, [12.36 + a for a in (.2, 2.9, 5.6, 8.3, 11.0)])
    # one arch all the way up from the Mason's gate: tall as the gate at its foot, a little lower where it meets the vestibule
    WS = 12.36; LT = WY1 - WS; on = L.tunnel((0, WS), (0, WY1), w, lambda s: 3.0 - 1.65 * s / LT, 2.9, lambda s: lev(WS + s), (.2, 2.9, 5.6, 8.3, 11.0, LT - .3)); L.mouth(WS, -1, 0, w, 3.0, 2.9)
    wall_lamp((w - .02, 18.6, 1.9), 90, 'lamp', power=1.2, reach=6); wall_lamp((-on(23.6 - WS, 2.0) + .02, 23.6, lev(23.6) + 1.6), 270, 'lamp_dead', False)
    for s in (-1, 1): col((3.0, .6, 7), (s * (1.5 + 1.72), 11.9, 3.4), name='COL_cam')      # the hall's own wall beside its gate, for a camera that looks back from here
    # the vestibule, with the city's shield in the floor and the doors blown open
    c = (0, 30); ground(-5, 5, WY1, FY + .05, T, 'flagstone'); wall((-5, WY1), (5, WY1), T, T + 5.5, c, [(5 - 2.1, 5 + 2.1, 4.25, 2.9)], reveal=False); [wall((s * 5, WY1), (s * 5, FY), T, T + 2.7, c) for s in (-1, 1)]; vault((0, WY1), (0, FY), 5, T + 2.7, 2.7, (.2, 1.6, 4.8, 6.2))
    wall((-5, FY), (5, FY), T, T + 5.5, c, [(5 - 1.5, 5 + 1.5, 3.4)], plinth=False); decals.append(flat('seal_decal', (0, 29.8, T + .016), (0, 0, 1), 3.0, 3.0)); H.spots.append((np.array([0, 29.8, T]), 4.5))
    for s in (-1, 1):
        for y in (28.2, 31.4): keep(lathe('col', [(.42, 0), (.42, .12), (.34, .22), (.31, 1.6), (.29, 3.3), (.36, 3.36), (.36, 3.46), (.50, 3.84), (.56, 3.9), (.56, 4.3)], (s * 3.9, y, T), Ua, 'limestone_plain', 20, 32)); col((.7, .7, 3.6), (s * 3.9, y, T + 1.8))
        hang((s + 1) // 2, (s * 4.72, 29.8, T + 2.62), Fa * s, Xa * s * .27, 1.1, 2.3); L.leaf((s * 1.62, FY - .08, T), s * 68 + 180, 1.5, 3.75, 1.725, s)
    lamp((0, 29.5, T + 3.2), PALE, 2.0, 8); part((1.9, .62, 1.02), (-3.4, 29.9, T + .52), 'leather', 90, bev=.06); part((2.04, .74, .07), (-3.4, 29.9, T + 1.06), 'patina', 90, bev=.03); col((.74, 2.0, 1.1), (-3.4, 29.9, T + .55), name='COL_wood'); [prop('vase', (s * 2.78, 27.16, T)) for s in (-1, 1)]; prop('cup', (-3.30, 30.55, T + 1.096))
    L.note((-3.35, 29.7, T + 1.095), 270, 'Centennial parade, order of march: the Mayor, the school bands, the tram crews, the harbor crews, then the Grand Marshal, who sets the beat. Nobody starts before the Marshal. Nobody stops before the Marshal.', 'Parade order')
    worn(-4, 4, 27.5, 32.5, T, 9); worn(-1.8, 1.8, 14.5, 18, -.02, 3, size=(1, 1.6)); weeds(-4.6, 4.6, 31.6, 32.7, T, 5, (.4, .8)); [wall_marks((s * 5, WY1), (s * 5, FY), (-s, 0, 0), T + .4, T + 3, 3) for s in (-1, 1)]
    finish('Way', (-5.6, 12.1, -1), (5.6, FY - .2, T + 7))


# ------------------------------------------------------------------ City Hall and its terrace
TY, TX = 39.6, 13.0
def terrace():
    c = (0, 50); ground(-TX, TX, FY + 1.0, TY, T, 'flagstone'); stone((3.2, 1.3, .1), (0, FY + .5, T - .045), 'limestone_trim', bev=.02, cut=1); col((3.2, 1.4, .6), (0, FY + .5, T - .3))
    for s in (-1, 1): front((s * 1.9, FY + 1), (s * 23.3, FY + 1), T, 4, c, 'limestone_wall', 2.9, h0=5.2, h=3.4, bites=((15.5, 4.6, 8.2), (6.8, 1.8, 2.6)) if s < 0 else ((9.6, 3.6, 5.6), (18.6, 2.4, 3.2)))
    wall((-1.95, FY + 1), (1.95, FY + 1), T, T + 15.4, c, [(.45, 3.45, 3.4)], plinth=False, reveal=False); top = T + 5.2 + 3 * 3.4
    # the middle: a portal in stepped arches, a clock and a tower that has lost its top
    for i, (w, d) in enumerate(((1.75, .34), (2.15, .24), (2.6, .16))):
        for s in (-1, 1):
            stone((.40, .9 - i * .2, 3.9 + i * .3), (s * w, FY + 1 + .45 - i * .1, T + 1.95 + i * .15), yaw=0, bev=.09, cut=1); a0 = np.array([s * w, FY + 1 + .45 - i * .1, T + 3.9 + i * .3]); a1 = np.array([0, a0[1], a0[2] + w * 1.25]); m = (a0 + a1) / 2 + np.array([s * w * .18, 0, w * .10])
            for p, q in ((a0, m), (m, a1)): d_ = q - p; stone((.40, .9 - i * .2, np.linalg.norm(d_) + .1), (p + q) / 2, yaw=0, roll=math.degrees(math.atan2(d_[0], d_[2])), bev=.09)
    signboard('sign_hall', (0, FY + 2.02, T + 4.35), 0, 2.0, .5); [_part((.05, .98, .05), (x_, FY + 1.49, T + 4.35 + .12), 'steel_rust', bev=.008) for x_ in (-.8, .8)]; cz = T + 9.8; keep(lathe('clk', [(1.15, 0), (1.55, 0), (1.55, .18), (1.35, .30)], (0, FY + 1, cz), Fa, 'patina', 40, 32)); keep(lathe('clf', [(.1, 0), (1.34, 0), (1.34, .315), (.1, .32)], (0, FY + 1, cz), Fa, 'eyewhite', 40, 32))
    for a, l in ((-60, .75), (0, 1.1)): keep(rod('hand', (0, FY + 1.37, cz), (-l * sin(rad(a)), FY + 1.37, cz + l * cos(rad(a))), .045, 'pupil', .03, seg=6))
    for i in range(12): a = rad(30 * i); part((.07, .03, .20 if i % 3 else .32), (1.12 * sin(a), FY + 1.33, cz + 1.12 * cos(a)), 'pupil', roll=30 * i, bev=.005)
    for i in range(9): a = grow.uniform(0, 360); k_ = grow.uniform(.5, 1.5); stone((k_, k_ * .8, k_ * .9), np.array([.4 + grow.uniform(-2.0, 1.9), FY - .9 + grow.uniform(-1.4, 1.6), top + 7.9 + grow.uniform(0, 1.1)]), 'limestone_wall' if i % 2 else 'wall_core', a, grow.normal(0, 16), grow.normal(0, 16), .08)
    for i in range(8): a_ = np.array([grow.uniform(-2.2, 2.2), FY + 1.2, top + 7.4]); m_ = a_ + [grow.normal(0, .3), grow.normal(0, .3), grow.uniform(1, 2.2)]; keep(_rod('iron', a_, m_, .03, 'rust', seg=5, density=32)); keep(_rod('iron', m_, m_ + [grow.normal(0, .7), grow.normal(0, .5), grow.uniform(0, .6)], .03, 'rust', seg=5, density=32))
    [card(f'ivy{i % 2}', (grow.uniform(-3.2, 3.2), FY + 1.95, top + min(grow.uniform(-2, 7.5), 6.0)), Xa, -Ua, 2.4, grow.uniform(3, 7), Fa * .15) for i in range(9)]; sparks((1.9, FY + 2.0, cz - 1.5)); cable((1.2, FY + 1.2, cz - .9), (1.9, FY + 1.95, cz - 1.5), .25, 5)
    for z_, w, h in ((top, 7.0, 4.2), (top + 4.2, 5.4, 3.6)):
        stone((w, 5, h), (0, FY - .9, z_ + h / 2), 'limestone_wall', bev=.12, cut=3); stone((w + .5, 5.5, .35), (0, FY - .9, z_ + h), bev=.10, cut=3); [stone((.55, .5, h + 1.4), (s * (w / 2 - .1), FY + 1.55, z_ + h / 2 + .5), 'limestone_plain', bev=.12, taper=.7) for s in (-1, 1)]; [part((.5, .12, h * .6), (x, FY + 1.62, z_ + h * .5), 'pupil', bev=.02, density=32) for x in (-w * .22, 0, w * .22)]
    [stone((.50, .40, .12), (TX + .05, y_, T - .068), 'limestone_trim', bev=.02, cut=1) for y_ in (34.74, 38.48)]      # the kerb beside the side steps
    e = np.array([TX - .10, TY, T], float); newels.append(e); stone((.80, .52, 1.07), e + Ua * .535, 'limestone_trim', bev=.03); stone((.90, .62, .12), e + Ua * 1.11, 'limestone_trim', bev=.035); stone((.88, .60, .22), e + Ua * .11, 'limestone_trim', bev=.03); col((.80, .52, 2.2), e + Ua * 1.1); keep(_lathe('fin', [(.10, 0), (.13, .03), (.07, .08), (.17, .19), (.19, .28), (.16, .38), (.07, .45), (.03, .47)], e + Ua * 1.17, Ua, 'limestone_plain', 14, 32))      # the corner pier that both railings run into
    rail((-TX, TY), (-3.6, TY), T); rail((3.6, TY), (TX - .3, TY), T); steps((0, TY + 2.45), 180, 7.0, 7, (T - S) / 7, .35, S); stone((7.4, .5, .12), (0, TY - .1, T - .055), bev=.02, cut=2); [stone((.5, 2.7, 1.3), (s * 3.75, TY + 1.2, S + .6), bev=.06, cut=1) and col((.5, 2.7, 1.5), (s * 3.75, TY + 1.2, S + .7)) for s in (-1, 1)]
    for a, b in ((-TX - .14, -3.9), (3.9, TX + .14)): keep(face_to(grid('foot', lambda u, v: (np.array([a + (b - a) * u, TY + .12, S - .2 + (T - S + .2) * v]), (a + (b - a) * u, S + 1.4 * v)), 12, 1, 'limestone_wall'), (0, 60, S))); col((b - a, .5, 1.6), ((a + b) / 2, TY - .1, S + .6))
    for a, b in ((-23.3, -TX), (TX, 23.3)): keep(face_to(grid('foot', lambda u, v: (np.array([a + (b - a) * u, FY + 1, S - .2 + (T - S) * v]), (a + (b - a) * u, S + 1.2 * v)), 8, 1, 'limestone_wall'), ((a + b) / 2, 60, S)))      # City Hall goes on down to the street beside the terrace
    for s in (-1, 1): col((1.3, .95, 4.5), (s * 2.2, FY + 1.4, T + 2.25))      # the portal's piers, for the camera too
    # the float that came down the steps backwards; what is tall on it stands beside the door's axis, so that the way up ends in sky and the cathedral's towers
    # It is a clockwork one: a bolt holds the brake on its drive, on the side to the square. Once that is out it rolls aside (Float.cs), so it is a thing of its own; only the wedges behind its wheels stay where they are.
    G = turn((0.05, TY - .9, T), 8); [part((.16, .14, .12), G(x - .36, y, .06), 'oak', 8, bev=.01) for x in (-2.3, 2.3) for y in (-.89, .89)]; b0 = len(H.parts); c0 = len(cols)
    floatbed(G, 8, 6.6, 2.1, .96, (-2.3, 2.3), wedges=False, bare=(-2.45, -.85)); drive(G, 8, (-1.65, 1.05)); [(_part((w_, d_, h_), G(-2.0, 0, z_ + h_ / 2), 'paint_cream', 8, bev=.02, density=32), _part((w_ + .12, d_ + .12, .07), G(-2.0, 0, z_ + h_ - .035), 'paint_mint', 8, bev=.02, density=32), _part((w_ + .08, d_ + .08, .09), G(-2.0, 0, z_ + .045), 'paint_mint', 8, bev=.02, density=32), col((w_, d_, h_), G(-2.0, 0, z_ + h_ / 2), 8, name='COL_wood')) for w_, d_, h_, z_ in ((2.4, 1.5, .50, .97), (1.5, 1.0, .42, 1.47))]
    crest_on_post(G(-2.0, .10, 1.89), 8, 2.2, -5, ((.60, .10, .55), (.17, .05, .30)), 7, (.62, .54)); b = G(2.0, .1, .98); ax = unit(np.array([.25, .1, 1])); keep(lathe('big', [(.62, 0), (.62, .40), (.54, .47)], b, ax, 'patina', 6, 32)); keep(_lathe('big', [(.34, .45), (.34, .9)] + [q for i in range(7) for q in ((.35, .92 + .15 * i), (.28, .995 + .15 * i))] + [(.33, 1.97), (.24, 2.05)], b, ax, 'porcelain', 20, 32)); col((1.15, 1.15, 2.0), G(2.12, .1, 1.9), 8, name='COL_metal')
    for k_ in (-1, 1): keep(_rod('stay', G(2.0 + .55 * k_, -.55, 1.0), b + ax * 1.0 + Xa * .22 * k_, .025, 'steel_rust', seg=7)); part((.34, .20, .16), G(2.0 + .62 * k_, .55, 1.05), 'oak', 8, bev=.02)      # wedged and stayed, so that it stood through the parade
    L.loose('Float', b0)
    for o in cols[c0:]: o.name = o.name.split('.')[0] + '_float'
    spot('float', G(-1.35, 2.66, -.86), 188, name='Parade float', thing='FloatBolt'); spot('stuck', G(0, -1.75, 0), 8, name='Parade float')
    for i, x in enumerate((-15.2, -10.3, -7.5, 7.5, 10.3, 15.2)): hang(i % 2, (x, FY + 1.58, T + 4.9), Xa, Fa * -.57, 1.35, 3.9)
    for x, y in ((-9.5, 38.2), (8.6, 38.3)): keep(lathe('tub', [(.55, 0), (.62, .5), (.70, .55), (.70, .62), (.58, .62), (.1, .58)], (x, y, T), Ua, 'limestone_plain', 20, 32)); palm((x, y, T + .5), 3.4, (rng.uniform(-.5, .5), .5), 9); col((1.3, 1.3, .7), (x, y, T + .35))
    for x in (-5.9, -4.9, 4.9, 5.9): prop('pot', (x, 34.64, T))
    for x in (-5.4, 5.4): wall_lamp((x, FY + 1.01, T + 2.9), 180, 'lamp_warm' if x > 0 else 'lamp_dead', x > 0, 1.7, 8, colour=WARM)
    steps((TX + 7 * .35, 36.6), 270, 3.6, 7, (T - S) / 7, .35, S); rail((TX + .1, FY + 1.2), (TX + .1, 34.7), T); rail((TX + .1, 38.5), (TX + .1, TY), T); weeds(-12, 12, FY + 1.4, 34.9, T, 9, (.5, 1.1)); weeds(-12, 12, 38.7, 39.3, T, 8, (.4, .8)); worn(-11, 11, 34.8, 38.8, T, 34, .55); heave(-11, 11, 35.0, 38.6, T, 9); weeds(-11, 11, 35, 38.5, T, 12, (.3, .6)); heap((-8.2, 35.2), 1.5, 10, T, ((180, 1.2),)); heap((9.8, 35.0), 1.0, 7, T, ((180, 1.0),)); cable((-10.2, FY + .98, T + 6.4), (-9.4, 35.6, T + 1.5), .5); sparks((-9.4, 35.6, T + 1.5)); ground(TX, AX1 + .3, FY + 1, AY0, S, 'setts'); ground(-QX, -TX, FY + 1, TY + .15, S, 'setts'); col((2 * QX + 12, 8, .6), (2, 37.4, S - .3)); rail((-TX - .05, FY + 1.3), (-TX - .05, TY), T)
    for s, y1 in ((-1, TY + .13), (1, 34.8)): keep(face_to(grid('foot', lambda u, v: (np.array([s * (TX + .12), FY + 1 + (y1 - FY - 1) * u, S - .2 + (T - S + .2) * v]), ((y1 - FY - 1) * u, S + 1.4 * v)), 4, 1, 'limestone_wall'), (s * 60, 37, S)))
    keep(face_to(grid('foot', lambda u, v: (np.array([TX + .12, 38.4 + (TY + .13 - 38.4) * u, S - .2 + (T - S + .2) * v]), (1.3 * u, S + 1.4 * v)), 1, 1, 'limestone_wall'), (60, 37, S))); front((AX1, FY + 1), (AX1, AY0), S, 3, (18, 38), 'plaster_sea', 2.4, shop=(1,)); heap((AX1 - 1.6, 35.6), 1.5, 9, against=((90, 1.6), (180, 1.6))); weeds(14, 22.4, FY + 1.5, FY + 2, S, 5, (.5, 1)); worn(14, 22, 35.5, 41, S, 8); col((.5, TY - FY, 1.6), (-TX, 37, S + .6))
    finish('Terrace', (-23.5, FY - .2, 2), (AX1 + .5, TY + .2, 30))


def floatbed(G, yaw, w, d, top, wheels, wedges=True, bare=(9, 9)):
    """The bed of a parade float: wheels and axles, a frame, boards on top, and a striped skirt nailed along its edge that hides them halfway."""
    n = round(w / .30); [_part((w / n - .012, d, .05), G(-w / 2 + (i + .5) * w / n, 0, top - .025), 'oak', yaw, bev=.006) for i in range(n)]; [_part((w - .04, .10, .14), G(0, s * (d / 2 - .07), top - .12), 'leather', yaw, bev=.01) for s in (-1, 1)]; [_part((.10, d - .04, .14), G(s * (w / 2 - .07), 0, top - .12), 'leather', yaw, bev=.01) for s in (-1, 1)]
    L_ = (G(1, 0, 0) - G(0, 0, 0))
    for s, e, long, y_ in ((-1, 0, w, yaw), (1, 180, w, yaw), (-1, 90, d, yaw), (1, 270, d, yaw)):      # the skirt, cut in scallops; torn away in places
        flank = e in (90, 270); m = round(long / .5); k = long / m
        for i in range(m):
            if kit.random() < .12: continue
            x = -long / 2 + k * (i + .5); at = G(s * (w / 2 + .012), x, top - .02) if flank else G(x, s * (d / 2 + .012), top - .02); drop = kit.uniform(.34, .40); q = [(k / 2, 0), (k / 2, -drop)] + [(k / 2 * cos(rad(a)), -drop - .09 * sin(rad(a))) for a in (30, 60, 90, 120, 150)] + [(-k / 2, -drop), (-k / 2, 0)]; lean_ = kit.normal(0, 2), kit.normal(0, 1.2)
            if flank or s < 0 or not bare[0] < x < bare[1]: keep(place(H.slab(q, -.012, .012, ('paint_red', 'paint_cream')[i % 2], 0), at, yaw + (90 if flank else 0), *lean_))
    for x in wheels:
        keep(_rod('axle', G(x, -d / 2 + .12, .40), G(x, d / 2 - .12, .40), .045, 'steel_rust', seg=8)); _part((.10, d - .3, .30), G(x, 0, top - .28), 'leather', yaw, bev=.01)
        for y in (-d / 2 + .16, d / 2 - .16): keep(lathe('wh', [(.10, -.07), (.36, -.07), (.40, 0), (.36, .07), (.10, .07)], G(x, y, .40), unit(G(0, 1, 0) - G(0, 0, 0)), 'steel_rust', 18, 32)); keep(_lathe('hub', [(.09, -.11), (.09, .11)], G(x, y, .40), unit(G(0, 1, 0) - G(0, 0, 0)), 'rust', 10)); wedges and part((.16, .14, .12), G(x + .36, y, .06), 'oak', yaw, bev=.01)
    col((w, d, top), G(0, 0, top / 2), yaw, name='COL_wood')


def drive(G, yaw, at):
    """The clockwork under a float's deck: a case with a winding key and, over the brake, one of the city's bolts. Key and bolt are things of their own."""
    x, y = at; out = unit(G(0, 1, 0) - G(0, 0, 0)); f = y + .20; z = .645
    _part((1.40, .30, .56), G(x, y + .05, z), 'steel_rust', yaw, bev=.03); [_part((1.44, .04, .07), G(x, f, z + s * .24), 'steel', yaw, bev=.01) for s in (-1, 1)]; [_part((.07, .04, .46), G(x + s * .67, f, z), 'steel', yaw, bev=.01) for s in (-1, 1)]
    for i in range(6):
        for s in (-1, 1): keep(lathe('rv', [(.022, 0), (.022, .012), (.012, .022)], G(x - .55 + .22 * i, f + .02, z + s * .24), out, 'patina', 8))
    keep(_lathe('drum', [(.25, 0), (.25, .035), (.22, .05), (.10, .05), (.10, .10), (.05, .11)], G(x - .36, f, z), out, 'steel_rust', 28)); keep(_lathe('boss', [(.235, 0), (.235, .04), (.20, .07), (.16, .08)], G(x + .30, f, z), out, 'patina', 28))
    for s in (-1, 1): keep(_rod('hanger', G(x + s * .6, y - .02, z + .26), G(x + s * .6, y - .02, .95), .03, 'steel_rust', seg=8))
    keep(_rod('shoe', G(x + .30, y - .05, z - .20), G(-2.3 + .44, y - .16, .40), .025, 'steel', seg=8)); _part((.10, .16, .26), G(-2.3 + .46, y - .16, .40), 'oak', yaw, bev=.015)      # the brake: a rod to a block against the wheel
    b0 = len(H.parts); keep(_lathe('nut', [(.125, 0), (.125, .09), (.10, .11)], G(x + .30, f + .075, z), out, 'steel', 6)); L.loose('FloatBolt', b0)
    b0 = len(H.parts); k = f + .26; keep(_rod('shaft', G(x - .36, f + .09, z), G(x - .36, k + .03, z), .032, 'steel', seg=10)); _part((.09, .05, .16), G(x - .36, k, z), 'parade_ochre', yaw, bev=.012)
    for s in (-1, 1): ring = [G(x - .36 + .145 * sin(rad(30 * i)), k, z + s * (.19 + .125 * cos(rad(30 * i)))) for i in range(13)]; [keep(_rod('key', a, b, .024, 'parade_ochre', seg=8)) for a, b in zip(ring, ring[1:])]
    L.loose('FloatKey', b0); col((1.40, .30, .56), G(x, y + .05, z), yaw, name='COL_metal')


def shield_sign(at, yaw, h, pitch=0):
    """The city's shield in painted board."""
    o = flat('seal_decal', (0, 0, h / 2), Fa, h, h); R = body(yaw + 180, pitch, 0); M = np.eye(4); M[:3, :3] = ROT @ R @ ROT.T; M[:3, 3] = ROT @ np.array(at, float); o.data.transform(Matrix(M.tolist())); decals.append(o); return o


# ------------------------------------------------------------------ the arcade: shops on one side, the square behind railings on the other
AX0, AX1, AY0, AY1 = 18.0, 23.0, 41.0, 69.5
def arcade():
    ground(AX0 - .6, AX1, AY0, AY1, S, 'flagstone'); n = 7; b = (AY1 - AY0) / n; c = (20, 55); hz = 3.4
    wall((AX1, AY0), (AX1, AY1), S, S + 4.6, c, plinth=True, course=S + 3.35)
    for i in range(n + 1):
        y = AY0 + i * b; stone((.80, .80, .6), (AX0, y, S + .3), bev=.08); keep(lathe('pier', [(.34, .6), (.30, .75), (.28, 2.3), (.34, 2.4), (.34, 2.5), (.44, 2.8), (.48, 2.95)], (AX0, y, S), Ua, 'limestone_plain', 18, 32)); stone((.9, .9, .22), (AX0, y, S + 3.02), bev=.05); col((.75, .75, 4), (AX0, y, S + 2)); stone((.34, .5, 3.1), (AX1 - .12, y, S + 1.55), 'limestone_plain', bev=.08, cut=1); col((.34, .5, 3.1), (AX1 - .12, y, S + 1.55))
        if i: rib_arch((AX0, y - b + .2, S + 3.1), (AX0, y - .2, S + 3.1), 1.45, .34)
        if 0 < i < n: rib_arch((AX0 + .2, y, S + 3.1), (AX1 - .1, y, S + 3.1), 1.35, .24)
    fn = lambda u, v: (np.array([AX0 - .22, AY0 + (AY1 - AY0) * u, S + 3.1 + 2.9 * v]), ((AY1 - AY0) * u, 2.9 * v)); hole = lambda u, v: (lambda s, z_: z_ > 1.45 * max(0, 1 - abs(s) ** 1.9) - .03)((((u * n) % 1) - .5) * 2.15, v * 2.9)
    o = grid('spandrel', fn, 84, 14, 'plaster_sand', hole); keep(face_to(o, (0, 55, S + 4))); fn2 = lambda u, v: (np.array([AX0 + .22, AY0 + (AY1 - AY0) * u, S + 3.1 + 2.9 * v]), ((AY1 - AY0) * u, 2.9 * v)); keep(face_to(grid('spandrel', fn2, 84, 14, 'limestone_wall', hole), (22, 55, S + 4)))
    vault((20.45, AY0), (20.45, AY1), 2.6, S + 3.15, 1.35, (), mat='plaster_sand', gone=lambda u, v: not (.28 < v < .38 + .02 * math.sin(u * 60) and .25 < u < .78 + .1 * math.sin(v * 400) or .60 < v < .66 and .45 < u < .95 or .86 < v < .90 and u < .5))
    front((AX0 - .25, AY0), (AX0 - .25, AY1), S + 2.1, 4, (0, 55), 'plaster_rose', b / 2 + .0, h0=3.9, h=3.0) if False else upper((AX0 - .25, AY0), (AX0 - .25, AY1), S + 6.0, 2, (0, 55), 'plaster_rose', n * 2)
    # what stands over the arches stops the camera, and only the camera
    m_ = (AY0 + AY1) / 2; col((.56, AY1 - AY0, 7.6), (AX0, m_, S + 4.55 + 3.8), name='COL_cam'); [col((.50, w_, z1 - z0), (AX0, AY0 + i * b, S + (z0 + z1) / 2), name='COL_cam') for i in range(n + 1) for w_, z0, z1 in ((1.3, 3.1, 3.7), (1.8, 3.7, 4.1), (2.7, 4.1, 4.55))]
    for i in range(n):           # shop fronts
        y = AY0 + (i + .5) * b; kind = ('photo', None, 'toys', None, 'cakes', None, None)[i]; f_ = -1 if i in (1, 3) else 1; (m_w, w_w), (d0, d1) = shopfront(np.array([AX1, y, S]), Fa * f_, -Xa, 90, b * .70, ('paint_mint', 'paint_red', 'paint_cream')[i % 3], .30, 'sign_' + kind if kind else None, {'photo': 1.6, 'toys': .8, 'cakes': .8}.get(kind, 1), True); display(kind, y, b * .62, tuple(sorted((y + f_ * (d0 - .14), y + f_ * (d1 + .1)))))
        col((.38, w_w, .70), (AX1 - .19, y + f_ * m_w, S + .35), name='COL_wood'); [col((.36, .20, 3.0), (AX1 - .18, y + x_, S + 1.5), name='COL_wood') for x_ in (-b * .35 + .09, b * .35 - .09)]
        if i < n - 1 or True: fence((AX0, AY0 + i * b + .35), (AX0, AY0 + (i + 1) * b - .35), S, 2.3)
    for y, lit in ((AY0 + b * .5, 1), (AY0 + b * 2.5, 0), (AY0 + b * 4.5, 0), (AY0 + b * 6.5, 0)): pendant((20.5, y, S + 4.4), .9, 1.6, 7, bool(lit))
    for y, a in ((47.7, 8), (53.2, -14), (61.5, 20)): bench((22.3, y, S), 90 + a * .2) if a < 20 else crate((22.2, y, S), a, .8, .6)
    for y in (AY0 + b * 1.5, AY0 + b * 3.5, AY0 + b * 5.5): lamp((19.9, y, S + 2.7), PALE, 1.5, 6.5)
    # the photographer's tripod with the camera still pointing at the square
    p = np.array([19.4, 50.6, S]); [keep(rod('leg', p + Ua * 1.25, p + aim(a, 0) * .42, .022, 'leather', seg=6)) for a in (20, 140, 260)]; part((.26, .30, .24), p + Ua * 1.38, 'leather', 90, bev=.04); keep(lathe('lens', [(.07, 0), (.08, .12), (.09, .14)], p + Ua * 1.38 - Xa * .14, -Xa, 'patina', 14)); col((.4, .4, 1.5), p + Ua * .75)
    for y in (41.42, 44.72): prop('pot', (22.42, y, S))
    filled((22.35, 56.35, S), 84, 'bottle', 11); prop('keg', (22.30, 55.62, S)); prop('keg', (22.38, 57.02, S)); prop('bottle', (22.25, 47.75, S + .49)); prop('amber', (22.32, 47.6, S + .49)); prop('pot', (22.42, 65.0, S))
    city_bolt('CityBolt_square', G3(22.2, 66.7, .56)); crate(G3(22.3, 66.7), 6, .75, .55); spots_('bolt', G3(22.2, 66.7), 90, name='CityBolt_square')
    for y in (45.3, 52.9, 60, 65): card(f'ivy{rng.integers(2)}', (AX0 - .55, y, S + 6.4), Fa, -Ua, 2.2, rng.uniform(2, 3.2), -Xa * .1)
    for y, l_ in ((50.2, 1.7), (59.0, 2.2)): heap((22.1, y), .75, 8, against=((90, .9),)); joists = (49.35, 49.85, 50.35, 50.80, 51.18, 51.6) if y < 55 else (58.2, 58.75, 59.32, 59.85, 60.35); [_part((kit.uniform(4.6, 5.1), .10, .20), (20.55, y_, S + 4.66), 'oak', kit.normal(0, .6), 0, kit.normal(0, .5), bev=.012) for y_ in joists]; roots((21.2, y + .4, S + 4.5), l_, 7, .5, .2, joists); lamp((20.6, y, S + 3.6), PALE, 1.5, 7); [card(f'ivy{i % 2}', (20.8 + grow.normal(0, .6), y + grow.normal(0, .9), S + 4.5), aim(grow.uniform(0, 180), 0), -Ua, 1.5, grow.uniform(1.3, 2.3)) for i in range(5)]
    for y, x in ((45.0, 20.9), (55.6, 20.2), (64.6, 21.2)): cable((x - .6, y - .7, S + 4.75), (x, y, S + 2.75), .2, 6); sparks((x, y, S + 2.75))
    heave(AX0 + .9, AX1 - 1.2, AY0 + 2, AY1 - 2, S, 12); wall_marks((AX1, AY0), (AX1, AY1), (-1, 0, 0), S + .6, S + 3.2, 9, .6)
    worn(AX0 + .6, AX1 - .6, AY0 + 1, AY1 - 1, S, 34, size=(.9, 1.9)); weeds(AX0 + .4, AX0 + .8, AY0, AY1, S, 12, (.35, .75)); weeds(AX1 - .5, AX1 - .3, AY0, AY1, S, 5, (.3, .5)); wall_marks((AX1, AY0), (AX1, AY1), (-1, 0, 0), S + .6, S + 3, 5)
    finish('Arcade', (AX0 - 1, AY0, 2), (AX1 + 1, AY1, 30))


def display(kind, y, w, door):
    """What is left in a shop window, on the sill."""
    for i in range(5):
        if rng.random() < .25: continue
        p = np.array([AX1 - .17, y + w * (i - 2) * .18, S + .70])
        if door[0] < p[1] < door[1]: deal.uniform(0, 1); continue      # that is where one goes in
        if kind in ('toys', 'cakes') and min(abs(p[1] - 50.2), abs(p[1] - 59.0)) < 1.1: continue      # rubble lies there
        if kind == 'toys':          # small tin sailors and a ball
            if i % 2: keep(ball('b', p + Ua * .11, .11, ('rag', 'patina')[i // 2 % 2], seg=14))
            else: prop('toy', p + Xa * .02, 270 + deal.uniform(-25, 25))
        elif kind == 'photo': part((.03, .22, .30), p + Ua * .16, 'leather', pitch=0, roll=8, bev=.01); part((.012, .17, .24), p + Ua * .16 - Xa * .022, 'paper', roll=8, bev=0); part((.012, .125, .18), p + Ua * .165 - Xa * .026, 'mural' if i % 3 else 'hero_canvas', roll=8, bev=0)
        elif kind == 'cakes': prop('sundae', p)
        else: prop(('jar', 'flask', 'bottle', 'amber')[(i + int(y)) % 4], p)


def rib_arch(p, q, r, t, mat='limestone_trim'):
    """Pointed rib between two points, rising r."""
    p, q = np.array(p, float), np.array(q, float); d = q - p; w = np.linalg.norm(d) / 2; d = d / (2 * w); f = arc(w, r); n = 8; pts = [(p + q) / 2 + d * f(u)[0] + Ua * f(u)[1] for u in np.linspace(-1, 1, 2 * n + 1)]; N_ = np.cross(d, Ua)
    for a, b in zip(pts, pts[1:]): e = b - a; l = np.linalg.norm(e); M = box('rb', (t, t, l + .05), (0, 0, 0), mat, bev=.04, density=32, seg=2); B = np.column_stack([np.cross(N_, e / l), N_, e / l]); W = np.eye(4); W[:3, :3] = ROT @ B @ ROT.T; W[:3, 3] = ROT @ ((a + b) / 2); M.data.transform(Matrix(W.tolist())); M.data.update(); keep(M)


def upper(p, q, z0, floors, inside, mat, nb):
    """Storeys above an arcade."""
    k0 = len(cols); front(p, q, z0 - .001, floors + 1, inside, mat, np.linalg.norm(np.array(q, float) - np.array(p, float)) / nb, h0=.45, h=3.0)


def bench(at, yaw):
    G = turn(at, yaw); [part((1.7, .13, .05), G(0, y, .46), 'leather', yaw, bev=.02) for y in (-.18, 0, .18)]; [part((1.7, .05, .12), G(0, .27, z), 'leather', yaw, bev=.02) for z in (.66, .84)]; [part((.07, .52, .46), G(s * .7, 0, .23), 'patina', yaw, bev=.03) for s in (-1, 1)]; [part((.06, .07, .5), G(s * .7, .30, .68), 'patina', yaw, bev=.02) for s in (-1, 1)]; col((1.7, .55, .50), G(0, 0, .25), yaw, name='COL_wood'); col((1.7, .10, .92), G(0, .29, .46), yaw, name='COL_wood')


# ------------------------------------------------------------------ the tram stop
CX0, CX1, CY0, CY1 = 18.0, 31.0, 69.5, 83.0
def tramstop():
    c = (24.5, 76); ground(CX0, CX1, CY0, CY1, S, 'setts')
    front((AX1, CY0), (CX1, CY0), S, 3, c, 'plaster_sea', 2.6, shop=(1,)); front((CX1, CY0), (CX1, CY1), S, 3, c, 'plaster_sand', 2.7, shop=(0,), doors=(3,)); front((CX0, CY1), (CX1, CY1), S, 4, c, 'plaster_rose', 2.6, shop=(3,), doors=(1,), bites=((9.8, 2.6, 6.5), (2.2, 1.6, 2.5)), bare=(3,))      # the shop behind the shelter has lost its awning, it would stick through the roof and hang across the clock
    for y, t_ in ((74.08, 1), (75.52, -1)): _part((CX1 - CX0, .060, .08), G3((CX0 + CX1) / 2, y, -.018), 'steel_rust', bev=.008, density=32); _part((CX1 - CX0, .045, .06), G3((CX0 + CX1) / 2, y + t_ * .052, -.022), 'pupil', bev=0); _part((CX1 - CX0, .020, .08), G3((CX0 + CX1) / 2, y + t_ * .085, -.020), 'steel_rust', bev=.004, density=32)      # grooved rails let into the paving
    tram((24.6, 74.78, S))
    for a, b in (((CX0, CY0), (CX0, 78.2)), ((CX0, 81.0), (CX0, CY1))): [wall((a[0] + d, a[1]), (b[0] + d, b[1]), S, S + 3.4, i_, plinth=True, course=S + 3.3, thick=.24) for d, i_ in ((.25, c), (-.25, (0, 60)))]; stone((.9, b[1] - a[1], .24), (a[0], (a[1] + b[1]) / 2, S + 3.52), bev=.08, cut=2)
    for y_, k_ in ((70.55, 0), (71.75, 1), (76.95, 0)): c_ = G3(CX0 + .275, y_, 1.62); _part((.05, 1.02, 1.32), c_ - Xa * .005, 'oak', bev=.008); keep(flat(f'poster{k_}', c_ + Xa * .024, Xa, .90, 1.20)); [_part((.03, 1.02, .055), c_ + Xa * .03 + Ua * s_ * .63, 'paint_mint', bev=.006) for s_ in (-1, 1)]; [_part((.03, .055, 1.32), c_ + Xa * .03 + Fa * s_ * .48, 'paint_mint', bev=.006) for s_ in (-1, 1)]
    for y in (78.2, 81.0): stone((.9, .9, 4.0), (CX0, y, S + 2), bev=.09, cut=1); keep(ball('fin', G3(CX0, y, 4.3), .34, 'limestone_plain', density=32)); col((.9, .9, 4), (CX0, y, S + 2))
    signboard('sign_stop', G3(CX0 + .2, 79.6, 3.75), 90, 2.3, .36); part((.16, 2.5, .5), G3(CX0, 79.6, 3.75), 'patina', bev=.05)
    for s in (-1, 1): p = np.array([CX0, 79.6 + s * 1.05, S]); a = -62 * s; g_ = turn(p + Xa * .5, s * 14); _part((.98, .02, 2.42), g_(0, 0, 1.3), 'patina', s * 14, bev=0, density=32); [_part((.08, .07, 2.5), g_(x_, 0, 1.3), 'steel_rust', s * 14, bev=.01) for x_ in (-.46, .46)]; [_part((1.0, .06, .08), g_(0, 0, z_), 'steel_rust', s * 14, bev=.01) for z_ in (.10, 1.3, 2.5)]; [keep(_rod('brace', g_(-.44, k_ * .024, .14), g_(.44, k_ * .024, 1.26), .018, 'steel_rust', seg=6)) for k_ in (-1, 1)]; [_part((.16, .10, .06), g_(-.52, 0, z_), 'steel_rust', s * 14, bev=.01) for z_ in (.5, 2.1)]; col((1.0, .14, 2.5), p + Xa * .5 + Ua * 1.3, s * 14, name='COL_metal')
    # shelter with the punch clock
    G = turn((25.2, 81.3, S), 0); part((5.4, 2.0, .10), G(0, -.1, 2.86), 'patina', bev=.03); [part((5.44, .06, .20), G(0, y_, 2.80), 'patina', bev=.015) for y_ in (-1.1, .9)]; [part((.06, 2.0, .20), G(x_, -.1, 2.80), 'patina', bev=.015) for x_ in (-2.7, 2.7)]; [_part((.09, 1.9, .12), G(x_, -.1, 2.75), 'leather', bev=.01) for x_ in (-2.5, -1.25, 0, 1.25, 2.5)]; [_part((.10, .10, 2.72), G(x_, .84, 1.36), 'leather', bev=.012) for x_ in (-2.55, -.85, .85, 2.55)]; [keep(rod('post', G(x, -.95, 0), G(x, -.95, 2.7), .06, 'patina', seg=10)) and col((.2, .2, 2.7), G(x, -.95, 1.35)) for x in (-2.5, 2.5)]; [_part((.248, .03, 2.45 + kit.uniform(-.03, .02)), G(-2.48 + .2505 * k_, .785 + kit.uniform(-.004, .004), 1.36), 'paint_mint', roll=kit.normal(0, .35), bev=.006) for k_ in range(21) if k_ not in (3, 19)]; _part((5.2, .02, 2.3), G(0, .815, 1.38), 'pupil', bev=0); [_part((5.2, .05, .10), G(0, .75, z_), 'paint_cream', bev=.01) for z_ in (.20, 1.05, 2.56)]; col((5.3, .2, 2.8), G(0, .8, 1.4)); bench(G(-1.2, .36, 0), 0); signboard('sign_tram', G(0, -1.14, 2.76), 180, 1.9, .34)
    col((5.4, 2.0, .3), G(0, -.1, 2.82), name='COL_cam'); clock(G(1.35, .76, 0)); L.console_(G(1.35, .76, 0), 2.84); spots_('clock', G(1.35, -.40, 0), 0, name='Tram stop'); pendant(G(.5, -.2, 2.68), .25, 1.7, 7)
    prop('bottle', G(-1.85, .30, .49)); [prop('pot', G(s * 2.95, -.55, 0)) for s in (-1, 1)]; prop('keg', G3(30.36, 80.0)); filled(G3(30.35, 79.3), 90, 'orange', 11)
    L.note(G(-1.0, .18, .484), 0, 'The 7:40 to the harbor did not leave. The driver says the signals all turned green at once, every line, and then the marching music started. We are waiting for instructions.', 'Left on the bench')
    m = [mast(G3(x, y), 6.4, lit=l) for x, y, l in ((19.2, 72.0, 1), (29.8, 72.2, 0), (19.3, 82.0, 0), (30.0, 78.6, 1))]; string(m[0], m[1]); string(m[1], m[3]); string(m[3], m[2], broken=True); string(m[0], m[2]); palm((29.4, 81.4, S), 5.6, (-.9, -.6)); palm((28.9, 70.9, S), 4.4, (.3, .8), 9)
    cable(m[0] + [0, .05, 0], (19.0, 73.0, S + .5), -.12, 10); sparks((19.0, 73.0, S + .55)); cable((30.6, 76.5, S + 6), (28.2, 77.4, S + 1.9), .9, 10); sparks((28.2, 77.4, S + 1.9)); cable((19.24, 74.8, S + 6.055), (31.0, 74.8, S + 6.2), .5, 10, .016); cable(m[0] + [0, 0, -.1], m[2] + [0, 0, -.1], .18, 10, .016)      # the contact wire, from the house to a line between two masts
    heave(19.5, 30, 71, 73.2, S, 7); heave(19.5, 30, 76.6, 79.0, S, 8); heap((29.2, 76.9), 1.0, 8, against=((180, .84),)); [card(f'ivy{i % 2}', (19.6 + 1.15 * i, 74.78 + (-1) ** i * 1.25, S + 3.1), Xa, -Ua, 1.6, grow.uniform(1.0, 1.9), Fa * (-1) ** i * .12) for i in range(9) if i not in (3, 4, 5)]; moss_pad((22.0, 74.7, S + 3.44), .38, 6, .5); moss_pad((26.8, 74.9, S + 3.44), .42, 6, .5)
    weeds(18.8, 30.6, 70.2, 71, S, 9, (.4, .9)); weeds(22, 30.6, 82, 82.7, S, 5, (.5, .9)); weeds(20, 30, 73.3, 76.2, S, 14, (.25, .6)); worn(19, 30, 70.5, 82, S, 30, .4)
    finish('Tram', (CX0 - .4, CY0, 2), (CX1 + 1, CY1 + 1, 30))


def clock(k):
    """The punch clock, as in the canteen."""
    k = np.array(k, float); col((.70, .33, 1.35), k + [0, -.14, 1.45], name='COL_metal'); part((.62, .28, .95), k + [0, -.13, 1.45], 'porcelain', bev=.07); part((.70, .33, .09), k + [0, -.14, .97], 'patina', bev=.03); keep(lathe('cf', [(.20, 0), (.31, 0), (.31, .17), (.27, .21)], k + [0, -.14, 2.08], -Fa, 'patina', 32)); keep(lathe('cf', [(.05, .05), (.255, .05), (.255, .218), (.05, .222)], k + [0, -.14, 2.08], -Fa, 'eyewhite', 32))
    for a, l in ((300, .13), (60, .20)): keep(rod('hand', k + [0, -.372, 2.08], k + [-l * sin(rad(a)), -.372, 2.08 + l * cos(rad(a))], .010, 'pupil', seg=6))
    part((.26, .05, .05), k + [0, -.27, 1.62], 'pupil', bev=.01); part((.14, .16, .09), k + [.20, -.30, 1.35], 'rust', bev=.03); keep(ball('gl', k + [-.21, -.275, 1.75], .028, 'lamp_warm', seg=12)); part((.13, .012, .24), k + [0, -.285, 1.70], 'eyewhite', bev=0)


def flip_out(o, axis):
    """Turns an upright band to face away from a vertical axis."""
    me = o.data; c = ROT @ np.array(axis, float); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if (lambda m: f.normal.x * (m.x - c[0]) + f.normal.y * (m.y - c[1]))(f.calc_center_median()) < 0]); bm.to_mesh(me); bm.free(); return o


def tram(at):
    """A streamlined tram across the stop. You walk in through one side and out through the other."""
    G = turn(at, 0); hl, hw = 5.7, 1.18; fl = .55
    part((2 * hl, 2 * hw, .16), G(0, 0, fl - .08), 'steel_rust', bev=.04, density=32); col((2 * hl, 2 * hw, .5), G(0, 0, fl - .25)); part((2 * hl - .5, 2 * hw - .7, .2), G(0, 0, .36), 'steel', bev=.03, density=32); red, cream = 'post_red', 'paint_cream'; belt, head, eaves = fl + .93, fl + 1.90, fl + 2.34
    for x in (-3.9, -2.9, 2.9, 3.9): [keep(lathe('wh', [(.08, -.05), (.30, -.05), (.33, 0), (.30, .05), (.08, .05)], G(x, y, .32), Fa, 'steel', 16, 32)) for y in (-.72, .72)]; keep(_rod('axle', G(x, -.72, .32), G(x, .72, .32), .05, 'steel_rust', seg=8))
    for e in (-1, 1): [part((1.5, .10, .22), G(e * 3.4, s * .60, .36), 'steel_rust', bev=.03) for s in (-1, 1)]       # the trucks
    sg = lambda v, k: math.copysign(abs(v) ** k, v)
    for s in (-1, 1):
        door = .1 if s < 0 else -2.2                     # the doors are not opposite each other, so you cross the car
        segs = [(-hl + .9, door - .75), (door + .75, hl - .9)]; out_ = 0 if s > 0 else 180; Y = s * hw
        for a, b in segs:
            m, l = (a + b) / 2, b - a; _part((l, .08, belt - .26), G(m, Y, (belt + .26) / 2), red, out_, bev=.006, density=32); _part((l, .05, .05), G(m, s * (hw + .03), .285), 'steel_rust', out_, bev=.008); _part((l, .12, .15), G(m, Y, belt + .02), cream, out_, bev=.02, density=32); [_part((l, .016, .022), G(m, s * (hw + .046), z_), 'brass', out_, bev=0) for z_ in (belt - .16, belt - .22)]; col((l, .2, 2.6), G(m, Y, fl + 1.3)); nw = max(1, round(l / 1.15)); w_ = l / nw
            for i in range(nw + 1):
                x_ = a + w_ * i; _part((.10, .09, head - belt + .1), G(x_, Y, (head + belt) / 2), cream, out_, bev=.015, density=32)
                if 0 < i < nw: _part((.035, .014, belt - .32), G(x_, s * (hw + .044), (belt + .26) / 2), red, out_, bev=.004, density=32); [keep(_lathe('rivet', [(.010, 0), (.010, .004), (.004, .008)], G(x_ + q_, s * (hw + .05), .36 + .105 * j_), Fa * s, red, 5)) for q_ in (0,) for j_ in range(9)]
                if i < nw:       # every window: a rail it slid in, two brass bars to lean on, what is left of the glass
                    c_ = x_ + w_ / 2; P_ = lambda x, n, z, c_=c_: G(c_ + x, Y + s * n, z); _part((w_ - .10, .05, .035), P_(0, 0, head - .035), 'oak', out_, bev=.005); _part((w_ - .10, .05, .035), P_(0, 0, belt + .11), 'oak', out_, bev=.005); [keep(_rod('guard', P_(-w_ / 2 + .05, -.02, z_), P_(w_ / 2 - .05, -.02, z_), .011, 'brass', seg=6)) for z_ in (belt + .30, belt + .46)]
                    for sx in (-1, 1):
                        for sz in (-1, 1):
                            if kit.random() < .55: k_, l_ = kit.uniform(.15, .42), kit.uniform(.10, .34); [keep(place(H.slab([(0, 0), (-sx * k_, 0), (-sx * k_ * .4, -sz * l_ * .4), (0, -sz * l_)], -.005, .005, 'glass', 0), P_(sx * (w_ / 2 - .05), .01, (head - .05) if sz > 0 else belt + .12), 0))]
        _part((2 * hl - 1.7, .09, eaves - head), G(0, Y, (eaves + head) / 2), cream, out_, bev=.01, density=32); _part((2 * hl - 1.7, .05, .05), G(0, s * (hw + .07), eaves + .01), 'steel_rust', out_, bev=.01, density=32)      # the board over the windows and the rain gutter
        signboard('sign_tram', G(2.3 * s, s * (hw + .055), (eaves + head) / 2), out_, 1.5, .28, .03); part((1.5, .5, .06), G(door, s * (hw + .30), .25), 'steel_rust', bev=.015, density=32); [_part((.05, .40, .22), G(door + x_, s * (hw + .25), .36), 'steel_rust', bev=.01) for x_ in (-.70, .70)]; col((1.5, .7, .1), G(door, s * (hw + .28), .24), 0 if s < 0 else 180, -32)
        for x_ in (-.75, .75): _part((.09, .11, eaves - .30), G(door + x_, Y, (eaves + .34) / 2), cream, out_, bev=.015, density=32)
        keep(rod('grab', G(door - .68, s * (hw + .09), fl + .6), G(door - .68, s * (hw + .09), fl + 1.8), .02, 'brass', seg=8)); [keep(_rod('grab', G(door - .68, s * (hw + .09), z_), G(door - .72, s * hw, z_), .016, 'brass', seg=6)) for z_ in (fl + .62, fl + 1.78)]
        # the door, folded back in two halves beside the opening: frames with a glass that is gone
        for k_, a_ in ((0, 14), (1, -14)):
            g_ = turn(G(door + .80 + .20 + .36 * k_, s * (hw - .16), fl), a_ * s); [_part((.05, .04, 1.86), g_(x_, 0, .95), red, a_ * s, bev=.006) for x_ in (-.155, .155)]; [_part((.34, .04, h_), g_(0, 0, z_), red, a_ * s, bev=.006) for z_, h_ in ((.10, .16), (.86, .08), (1.86, .07))]; _part((.28, .015, .70), g_(0, 0, .50), red, a_ * s, bev=0)
    for e in (-1, 1):            # round noses: the sides run on in one curve, belt, windscreen and roof with them
        X0 = e * (hl - .95); K = 1.25; az = lambda u: math.pi * (u - .5); ring_ = lambda u, k=0.0: (X0 + e * (K + k) * sg(math.cos(az(u)), .75), (hw + .04 + k) * sg(math.sin(az(u)), .75)); arc_ = lambda u: 3.6 * u
        def band(z0_, z1_, mat, k=0.0, inside=False, nu=20, nv=1, u0=0.0, u1=1.0): keep((lambda o: face_to(o, G(X0, 0, 1.4)) if inside else flip_out(o, G(X0 - e * .3, 0, 0)))(grid('nose', lambda u, v: (lambda q: (G(q[0], q[1], z0_ + (z1_ - z0_) * v), (arc_(u), z0_ + (z1_ - z0_) * v)))(ring_(u0 + (u1 - u0) * u, k)), nu, nv, mat, smooth=True)))
        band(.28, belt - .05, red, 0, False, 20, 2); band(.28, belt + .1, 'porcelain', -.05, True, 16, 1); band(belt - .05, belt + .10, cream, .02); band(head, eaves, cream, 0); band(head, eaves, 'porcelain', -.05, True, 16, 1); [band(z_ - .011, z_ + .011, 'brass', .012, False) for z_ in (belt - .16, belt - .22)]; band(.26, .40, 'steel_rust', .05)
        lip = lambda z_, k0, k1: keep(face_to(grid('lip', lambda u, v: (lambda q: (G(q[0], q[1], z_), (arc_(u), v * .2)))(ring_(u, k0 + (k1 - k0) * v)), 20, 1, cream), G(X0, 0, z_ + 3))); lip(belt + .10, -.05, .02); lip(.40, 0, .05); band(.28, .29, 'steel_rust', -.05, False)
        for u in (0.0, .17, .37, .63, .83, 1.0): q = ring_(u, -.02); _part((.09, .09, head - belt), G(q[0], q[1], (head + belt + .08) / 2), cream, math.degrees(math.atan2(q[0] - X0, q[1])), bev=.015, density=32)
        for u0, u1 in ((0, .17), (.17, .37), (.63, .83), (.83, 1)): band(belt + .08, head, 'glass', -.025, False, 5, 1, u0, u1)
        for sz in (-1, 1): q = ring_(.37 if sz < 0 else .63, -.02); keep(place(H.slab([(0, 0), (.24 * -sz * e, 0), (.08 * -sz * e, .16), (0, .46)], -.006, .006, 'glass', 0), G(q[0], q[1], belt + .09), 90))      # the middle pane is broken
        dome = lambda u, v: (lambda c_, s_: (G(X0 + e * (K + .06) * sg(math.cos(az(u)), .75) * c_, hw * 1.08 * sg(math.sin(az(u)), .75) * c_, eaves - .04 + .46 * s_), (arc_(u), 2 * v)))(math.cos(math.pi / 2 * v), math.sin(math.pi / 2 * v)); keep(face_to(grid('dome', dome, 20, 6, cream, smooth=True), G(X0, 0, 60))); keep(face_to(grid('dome', lambda u, v: (dome(u, v)[0] - Ua * .04, dome(u, v)[1]), 20, 6, 'porcelain', smooth=True), G(X0, 0, 1)))
        keep(lathe('hl', [(.10, -.10), (.17, -.06), (.17, .06), (.14, .09)], G(e * (hl + .32), 0, fl + .42), Xa * e, 'brass', 18)); keep(lathe('hl', [(.01, 0), (.14, 0), (.14, .065), (.10, .085), (.01, .095)], G(e * (hl + .32), 0, fl + .42), Xa * e, 'lamp_dead', 18)); signboard('sign_tram', G(e * (hl + .33), 0, (eaves + head) / 2), 90 * e, 1.1, .21, .05); part((.22, .34, .12), G(e * (hl + .36), 0, .33), 'steel_rust', bev=.03); col((1.5, 2.3, 2.9), G(e * (hl - .35), 0, 1.45))
    roof = lambda u, v: (G(-hl + .95 + (2 * hl - 1.9) * u, hw * 1.08 * math.cos(math.pi * v), eaves - .04 + .46 * math.sin(math.pi * v)), ((2 * hl) * u, 3 * v)); keep(face_to(grid('roof', roof, 10, 12, cream, smooth=True), G(0, 0, 60))); keep(face_to(grid('ceil', lambda u, v: (roof(u, v)[0] - Ua * .04, roof(u, v)[1]), 10, 12, 'porcelain', smooth=True), G(0, 0, 1))); part((2 * hl - 3.4, .7, .14), G(0, 0, eaves + .46), 'paint_red', bev=.05, density=32); [_part((.5, .74, .05), G(x_, 0, eaves + .54), 'steel_rust', bev=.01, density=32) for x_ in (-2.6, 0, 2.6)]; col((2 * hl, 2.4, .3), G(0, 0, fl + 2.6))
    for x in (-3.7, 2.0, 3.4):
        for s in (-1, 1): part((.48, .95, .12), G(x, s * .62, fl + .46), 'leather', bev=.05); part((.12, .95, .62), G(x - .24, s * .62, fl + .74), 'leather', bev=.05); part((.10, .5, .42), G(x, s * .62, fl + .2), 'steel', bev=.02); col((.55, .95, .9), G(x, s * .62, fl + .45))
    for s in (-1, 1): keep(rod('bar', G(-4.4, s * .42, fl + 2.08), G(4.4, s * .42, fl + 2.08), .018, 'patina', seg=8))
    for x in (-4.3, -1.45, 1.45, 4.3): [keep(_rod('hang', G(x, s * .42, fl + 2.07), G(x, s * .42, fl + 2.80), .014, 'brass', seg=6)) for s in (-1, 1)]
    for i in range(9): x = -4 + i; keep(rod('strap', G(x, .42, fl + 2.07), G(x + .03, .42, fl + 1.78), .012, 'leather', seg=6))
    keep(_lathe('base', [(.22, 0), (.22, .06), (.10, .12), (.07, .22)], G(-.5, 0, eaves + .50), Ua, 'steel_rust', 12)); keep(rod('trolley', G(-.5, 0, eaves + .70), G(-3.6, .25, fl + 4.3), .03, 'steel', seg=8)); lamp(G(-.8, 0, fl + 1.95), WARM, 1.0, 3.6, 'flicker', 'Tube_tram'); k = rod('tube', G(-1.4, 0, fl + 2.50), G(-.2, 0, fl + 2.50), .05, 'lamp_warm', seg=12); k.name = 'Tube_tram'; H.pieces.append(k); _part((1.36, .16, .05), G(-.8, 0, fl + 2.66), 'porcelain', bev=.012); [(_part((.05, .12, .14), G(x, 0, fl + 2.56), 'brass', bev=.01), keep(_rod('hang', G(x, 0, fl + 2.6), G(x, 0, fl + 2.82), .016, 'brass', seg=6))) for x in (-1.42, -.18)]
    lamp(G(4.6, 0, fl + 2.2), [1, .74, .42], 0, 5, 'spark')


# ------------------------------------------------------------------ the square
QX, QY0, QY1 = 18.0, TY + .1, 83.0
def square():
    c = (0, 60); C = np.array([0, 59.0, S])
    # paving: setts outside, a round of flagstones inside with the city's shield in the middle
    R = 14.2; ring = lambda u, v: (C + aim(360 * u, 0) * (R * v), ((C + aim(360 * u, 0) * (R * v))[0], (C + aim(360 * u, 0) * (R * v))[1])); keep(face_to(grid('round', ring, 64, 14, 'flagstone'), C + Ua * 60))
    def outer(u, v): a = 360 * u; d = aim(a, 0); far = min(QX / max(abs(d[0]), 1e-6), (QY1 - 59 if d[1] > 0 else 59 - QY0) / max(abs(d[1]), 1e-6)); p = C + d * (R + (far - R) * v); return p, (p[0], p[1])
    keep(face_to(grid('outer', outer, 96, 6, 'setts'), C + Ua * 60)); [ground(min(x, x + 4 * i), max(x, x + 4 * i), min(y, y + 4 * j), max(y, y + 4 * j), S - .012, 'setts') for x, i in ((-QX - .2, 1), (QX + .2, -1)) for y, j in ((QY0 - .2, 1), (QY1 + .1, -1))]; col((2 * QX + 2, QY1 - QY0 + 2, .6), (0, (QY0 + QY1) / 2, S - .3))
    for i in range(48): a = 360 * i / 48; L_ = 2 * math.pi * R / 48; stone((L_ - .03, .42, .12), C + aim(a, 0) * R + Ua * -.045, 'limestone_trim', a, bev=.02)
    decals.append(flat('seal_decal', C + Ua * .016, (0, 0, 1), 6.4, 6.4)); H.spots.append((C.copy(), 9.5))
    finish_front = front((-QX, FY + 1), (-QX, 54.4), S, 4, c, 'plaster_sea', 2.8, shop=(3, 5), bites=((16.5, 4.2, 9.0), (6.0, 2.2, 4.0)), fallen=True); front((-QX, 62.6), (-QX, QY1), S, 3, c, 'plaster_sand', 2.9, shop=(0, 2, 5), doors=(3,), bites=((12.0, 5.0, 6.6), (3.0, 1.8, 2.4)), fallen=True); front((-QX, QY1), (-6.6, QY1), S, 4, c, 'plaster_rose', 2.8, shop=(1,), lit=((0, 1),), bites=((9.0, 3.8, 8.6),)); front((6.6, QY1), (QX, QY1), S, 4, c, 'plaster_sea', 2.8, shop=(1, 2), bites=((3.2, 3.2, 6.4), (10.6, 2.0, 9.0)))
    # gate to the harbor in the west and the street to the cathedral behind the bandstand, both shut
    portal((-QX, 58.5), 90, 7.0, 'sign_tram'); portal((0, QY1), 180, 11.5, None); wall((QX, CY0 - .2), (QX, AY1), S, S + .1, c, plinth=False) if False else None
    bandstand((0, 76.4, S))
    # masts in a ring with pennants to the middle of each side
    ring_ = [(a, mast(C + aim(a, 0) * 15.3, 6.4, horn=i % 2 == 0)) for i, a in enumerate((32, 62, 90, 118, 148, 212, 242, 298, 328))]      # none before the harbor gate
    for i, ((a, p), (b, q)) in enumerate(zip(ring_, ring_[1:] + ring_[:1])):
        if a != 148 and a != 328: string(p, q, .8 if a != 242 else 1.3, broken=i == 3)
    string(ring_[0][1], ring_[-1][1], 1.4); string(ring_[2][1], ring_[5][1], 1.6, True)
    for x, y, a, trade in ((-15.2, 46.2, 60, 'soda'), (-15.6, 66.6, 100, 'fruit'), (-13.0, 78.2, 150, 'clay'), (13.4, 78.4, 205, 'gifts')): stall((x, y, S), a, trade)
    city_bolt('CityBolt_parade', G3(-15.3, 61.7, .56)); crate(G3(-15.4, 61.7), 12, .75, .55); spots_('bolt', G3(-15.3, 61.7), 270, name='CityBolt_parade')
    float_((13.6, 46.0, S), -38); [bench(C + aim(a, 0) * 16.4, a) for a in (77, 104)]
    for x, y, h, l in ((-16.5, 71.0, 6.2, (.9, .3)), (-16.2, 74.6, 5.4, (.5, -.7)), (16.2, 71.5, 6.0, (-1.0, .2)), (-7.6, 81.2, 5.8, (.4, -.6)), (8.2, 81.3, 6.6, (-.3, -.8)), (15.9, 42.3, 5.0, (-.5, .5))): palm((x, y, S), h, l); moss_pad((x, y, S + .02), .7, 6, .35); weeds(x - .7, x + .7, y - .7, y + .7, S, 3, (.5, .9))
    for s in (-1, 1): part((.05, .05, 1.2), G3(s * 3.3, TY + 2.9, .6), 'patina', bev=.01); col((.12, .12, 1.2), G3(s * 3.3, TY + 2.9, .6), name='COL_metal')
    for a, r_, k_ in ((20, 2.2, 0), (200, 2.0, 1), (110, 2.5, 1)): decals.append(flat(f'crack_decal{k_}', C + aim(a, 0) * r_ + Ua * .026, (0, 0, 1), 3.4, 3.4))
    for a in range(0, 360, 24):            # the stones have lifted where roots went under them
        d_ = grow.uniform(5.2, 13.2); pt = C + aim(a + grow.uniform(-9, 9), 0) * d_; heave(pt[0] - .7, pt[0] + .7, pt[1] - .7, pt[1] + .7, S, 3); decal(pt + [1.5, .3, 0], (0, 0, 1), grow.uniform(2.4, 3.6), f'crack_decal{grow.integers(2)}', grow.integers(4) * 90)
        if d_ > 9: fern_at(pt + [.3, -.5, 0], grow.uniform(.3, .6), rng); moss_pad(pt + [-.6, .5, .0], .35, 4, .4)
    heave(-16, 16, 42, 46, S, 12); heave(-17, -14.5, 46, 82, S, 12); heave(14.6, 17, 46, 82, S, 10)
    for a, r_, z_ in ((62, 15.3, 5.6), (298, 15.3, 5.9), (212, 15.3, 5.9)): b_ = C + aim(a, 0) * r_; w_ = aim(a + 150, 0); torn(b_ + Ua * z_ + w_ * .07, b_ + w_ * 1.0, w_)
    worn(-16, 16, 43, 80, S, 95, .5, (1.4, 3.2)); [weeds(x_ - 1, x_ + 1, y_ - 1, y_ + 1, S, 5, (.5, 1.1)) for x_, y_ in ((-15, 50), (-14.5, 70), (-9, 79.5), (9.5, 79), (15.4, 74), (15.5, 52), (11, 43.5), (-9, 43))]; weeds(-17.2, -16.6, 42, 82, S, 16, (.4, 1.0)); weeds(-12, 12, QY0 + .4, QY0 + .7, S, 9, (.4, .8)); [fern_at(C + aim(rng.uniform(0, 360), 0) * rng.uniform(13.9, 14.6), rng.uniform(.25, .5), rng) for _ in range(16)]
    for x, y, r_, n_, w_ in ((-16.4, 48.5, 1.5, 9, (270, 1.6)), (-10.5, 81.4, 1.7, 11, (0, 1.6)), (11.3, 81.6, 1.5, 9, (0, 1.4)), (16.6, 66.0, 1.0, 6, (90, 1.35)), (-6.5, 41.2, 1.1, 7, (180, 1.45))): heap((x, y), r_, n_, against=(w_,))
    # one festoon mast has come down across the stones
    p = C + aim(182, 0) * 16.2; d = unit(np.array([-.93, .12, .04])); keep(lathe('mast', [(.14, 0), (.085, .3), (.06, 5.4), (.12, 5.45), (.12, 5.52), (.02, 5.7)], p + Ua * .12, d, 'patina', 12, 32)); col((5.5, .26, .34), p + d * 2.8 + Ua * .16, 7.35, name='COL_metal')
    for a, r in ((140, 9.5), (250, 11.6), (318, 8.0), (20, 11.8)): moss_pad(C + aim(a, 0) * r, .45, 4, .35)
    gateway(); finish('Square', (-QX - .5, QY0, 2), (QX - .9, QY1 + .5, 30))


def iron_leaf(hinge, lock, h):
    """One leaf of an iron gate: a frame of square bar, a cross rail at the lock, a brace from the foot of the hinge side up to the lock side, upright bars with spear heads, two hinges on pins."""
    a, b = np.array(hinge, float), np.array(lock, float); d = unit(b - a); w = np.linalg.norm(b - a); yaw = math.degrees(math.atan2(d[0], d[1])) + 90; m = (a + b) / 2; top = lambda u: h - .34 * (1 - u) ** 2 * 0 - .30 * u ** 2
    for u in (.04 / w, 1 - .035 / w): _part((.07, .07, top(u) - .08), a + d * w * u + Ua * (.08 + (top(u) - .08) / 2), 'steel_rust', yaw, bev=.008)
    for z in (.16, .62, 1.38): _part((w, .05, .07), m + Ua * z, 'steel_rust', yaw, bev=.006)
    pts = [a + d * w * u + Ua * (top(u) - .16) for u in np.linspace(0, 1, 7)]; [keep(_rod('head', p, q, .032, 'steel_rust', seg=6)) for p, q in zip(pts, pts[1:])]; keep(_rod('brace', a + d * .06 + Ua * .18, b - d * .05 + Ua * 1.36, .022, 'steel_rust', seg=6)); n = max(4, round(w / .15))
    for i in range(1, n):
        u = i / n; p = a + d * w * u; keep(_rod('bar', p + Ua * .14, p + Ua * (top(u) + .02), .014, 'steel', seg=6, density=32)); keep(_lathe('spear', [(.012, 0), (.030, .05), (.022, .09), (.002, .19)], p + Ua * (top(u) + .01), Ua, 'steel_rust', 6))
        if i < n - 1 and i % 2: keep(_lathe('ringlet', [(.045, -.010), (.060, -.010), (.060, .010), (.045, .010), (.045, -.010)], p + d * w / n / 2 + Ua * .39, np.cross(d, Ua), 'steel_rust', 10))
    for z in (.45, h - .75): keep(_rod('pin', a - d * .05 + Ua * (z - .10), a - d * .05 + Ua * (z + .10), .045, 'steel_rust', seg=8)); _part((.34, .07, .06), a + d * .04 + Ua * z, 'steel_rust', yaw, bev=.008)


def portal(at, yaw, w, sign):
    """A tall gate between two pylons. yaw points into the square."""
    c = np.array([*at, S], float); o = aim(yaw, 0); t = aim(yaw + 90, 0)
    for s in (-1, 1): stone((1.5, 1.5, 7.2), c + t * s * (w / 2 + .5) + Ua * 3.6, 'limestone_wall', yaw, bev=.12, cut=3, taper=.9); stone((1.9, 1.9, .5), c + t * s * (w / 2 + .5) + Ua * .25, yaw=yaw, bev=.08); keep(lathe('urn', [(.5, 0), (.5, .12), (.2, .3), (.62, .8), (.66, 1.2), (.3, 1.3), (.1, 1.5)], c + t * s * (w / 2 + .5) + Ua * 7.2, Ua, 'patina', 20, 32)); col((1.9, 1.9, .5), c + t * s * (w / 2 + .5) + Ua * .25, yaw); col((1.5, 1.5, 8), c + t * s * (w / 2 + .5) + Ua * 4, yaw)
    col((w, .4, 6), c + Ua * 3, yaw); half_ = w / 2 - .22 if w < 9 else 1.9
    if w > 9:                    # wide ones: railings left and right, a gate between two posts in the middle
        for s in (-1, 1): a_, b_ = c + t * s * (w / 2 - .22), c + t * s * (half_ + .10); fence(a_[:2], b_[:2], S, 3.5, .20); _part((.18, .18, 3.9), b_ + Ua * 1.95, 'steel_rust', yaw, bev=.02); keep(ball('fin', b_ + Ua * 4.0, .14, 'patina', seg=12))
    for s in (-1, 1): iron_leaf(c + t * s * half_, c + t * s * .03, 3.5)
    _part((.20, .11, .28), c + Ua * 1.38, 'steel_rust', yaw, bev=.012); keep(_lathe('key', [(.03, 0), (.03, .006), (.008, .008)], c + o * .055 + Ua * 1.38, o, 'brass', 10)); stone((w + 1.2, .5, .5), c + Ua * 5.5, yaw=yaw, bev=.10, cut=3)
    if sign: signboard(sign, c + o * .32 + Ua * 5.5, yaw, 2.6, .46)
    for i in range(3): keep(rod('chain', c + t * (.5 - i * .5) + o * .1 + Ua * (1.3 + .15 * (i % 2)), c + t * (-.0 - i * .5) + o * .1 + Ua * (1.3 + .15 * ((i + 1) % 2)), .035, 'steel_rust', seg=6))


def bandstand(at):
    """Where the Grand Marshal waits: eight slim columns under a ribbed shell."""
    C = np.array(at, float); R, h = 3.6, .95; keep(lathe('base', [(R + .55, 0), (R + .55, .22), (R + .30, .24), (R + .30, h - .14), (R + .48, h - .10), (R + .48, h), (.1, h)], C, Ua, 'limestone_plain', 8, 32)); keep(lathe('boards', [(R + .2, 0), (R + .2, .02), (.02, .021)], C + Ua * h, Ua, 'leather', 32, 32)); c = lathe('COL_band', [(R + .5, -.3), (R + .5, h)], C, Ua, 'col', 16, 32); cols.append(c)
    steps((C[0], C[1] - R - .45 - 5 * .34 + .2), 0, 3.2, 5, h / 5, .34, C[2])
    for i in range(8):
        a = 22.5 + 45 * i; p = C + aim(a, 0) * R + Ua * h; keep(lathe('post', [(.14, 0), (.14, .12), (.075, .22), (.06, 2.7), (.12, 2.85), (.14, 3.0)], p, Ua, 'patina', 12, 32)); col((.25, .25, 3), p + Ua * 1.5); q = C + aim(a + 45, 0) * R + Ua * h; rib_arch(p + Ua * 2.75, q + Ua * 2.75, .55, .09, 'patina')
        if i not in (3,): col((np.linalg.norm(q - p), .12, 1.15), (p + q) / 2 + Ua * .57, math.degrees(math.atan2(*(q - p)[:2])) + 90, name='COL_metal'); keep(rod('rail', p + Ua * .9, q + Ua * .9, .03, 'patina', seg=8)); [keep(rod('bal', p + (q - p) * k / 9 + Ua * .05, p + (q - p) * k / 9 + Ua * .9, .012, 'steel', seg=5)) for k in range(1, 9)]
        a0, a1 = C + aim(a, 0) * (R + .35) + Ua * (h + 3.1), C + Ua * (h + 5.3); m = C + aim(a, 0) * R * .62 + Ua * (h + 4.55); [keep(rod('rib', u, v, .06, 'patina', seg=8)) for u, v in ((a0, m), (m, a1))]
        string(p + Ua * 3.05, q + Ua * 3.05, .12)
    dome = lambda u, v: (C + aim(360 * u, 0) * ((R + .5) * math.cos(math.pi / 2 * v)) + Ua * (h + 3.08 + 2.2 * math.sin(math.pi / 2 * v)), (2 * math.pi * R * u, 5 * v)); gone = lambda u, v: not (.60 < u < .72 and v < .55 + .2 * math.sin(u * 300)); keep(face_to(grid('dome', dome, 32, 9, 'plaster_sea', gone, smooth=True), C + Ua * 40)); o = grid('dome', lambda u, v: (dome(u, v)[0] - Ua * .04, dome(u, v)[1]), 32, 9, 'porcelain', gone, smooth=True); keep(face_to(o, C + Ua * 1.5)); keep(lathe('cap', [(.4, 0), (.42, .1), (.16, .3), (.24, .55), (.05, .95), (.02, 1.5)], C + Ua * (h + 5.2), Ua, 'patina', 16, 32)); keep(lathe('eave', [(R + .36, 0), (R + .62, 0), (R + .62, .12), (R + .36, .16)], C + Ua * (h + 3.02), Ua, 'patina', 32, 32))
    o = lathe('COL_cam', [(R + .5, h + 3.0), (R * .95, h + 3.9), (R * .62, h + 4.45), (.1, h + 5.1)], C, Ua, 'col', 16, 32); cols.append(face_to(o, C + Ua * (h + 1)))      # the camera stays under the shell
    for i, a in enumerate((-60, -28, 4, 36, 66)): chair(C + aim(a, 0) * 2.5 + Ua * (h + .02), a + 180 + rng.uniform(-15, 15), i == 3)
    lamp(C + Ua * (h + 2.0), WARM, 2.6, 8.5); keep(ball('globe', C + Ua * (h + 3.25), .17, 'lamp_warm', seg=14)); keep(rod('w', C + Ua * (h + 3.3), C + Ua * (h + 5), .015, 'pupil', seg=6))


def chair(at, yaw, down=False):
    G = turn(at, yaw); k = len(H.parts); part((.42, .42, .04), G(0, 0, .45), 'rag', yaw, bev=.02); part((.42, .04, .3), G(0, .21, .78), 'rag', yaw, bev=.02); [part((.03, .03, .45), G(x, y, .22), 'steel', yaw, bev=.005) for x in (-.18, .18) for y in (-.18, .18)]; [part((.03, .03, .5), G(x, .21, .68), 'steel', yaw, bev=.005) for x in (-.18, .18)]; col((.42, .42, .48), G(0, 0, .24), yaw, name='COL_metal'); col((.42, .06, .95), G(0, .21, .47), yaw, name='COL_metal')
    s = G(0, -.55, 0); col((.30, .08, 1.2), s + Ua * .6, yaw, name='COL_metal'); keep(rod('st', s, s + Ua * 1.0, .015, 'steel', seg=6)); part((.42, .03, .30), s + Ua * 1.1, 'patina', yaw, pitch=-22, bev=.01)


def stall(at, yaw, trade):
    """Market stall with a striped roof. Somebody still lays out its goods every morning. yaw: where the customers stand."""
    G = turn(at, yaw); rng.integers(3); paint_ = {'fruit': 'paint_mint', 'soda': 'paint_red', 'clay': 'paint_cream', 'gifts': 'paint_rose'}[trade]; bx = lambda w_, d_, h_, at_, m='leather', pitch=0, bev=.008: _part((w_, d_, h_), at_, m, yaw, pitch=pitch, bev=bev)
    # a table on posts, its front and sides closed with upright boards, a few of them gone
    for k_ in range(13):
        if kit.random() < .93: _part((.192, .028, .80 - kit.uniform(0, .04)), G(-1.2 + .2 * k_, .47 + kit.uniform(-.004, .004), .47), paint_, yaw, roll=kit.normal(0, .5), bev=.006)
    for s in (-1, 1): [_part((.028, .182, .80), G(s * 1.29, -.38 + .19 * k_, .47), paint_, yaw, bev=.006) for k_ in range(5)]; bx(.07, .07, .88, G(s * 1.24, -.42, .44)); bx(.07, .07, .88, G(s * 1.24, .42, .44))
    bx(2.5, .07, .08, G(0, -.42, .84)); [bx(2.5, .05, .07, G(0, .432, z_)) for z_ in (.15, .84)]; [bx(.05, .86, .07, G(s * 1.252, 0, z_)) for s in (-1, 1) for z_ in (.15, .84)]; bx(2.5, .8, .03, G(0, 0, .22), 'oak'); [bx(2.8, .224, .045, G(0, -.46 + .23 * k_, .9425), 'oak') for k_ in range(5)]
    # four posts, a beam on each side, a king post on each gable and a ridge between them: the cloth falls to both sides, so that rain runs off
    ridge, eave, out_ = 2.84, 2.42, .80; slope = math.degrees(math.atan2(ridge - eave, out_)); run_ = math.hypot(ridge - eave, out_); zr = lambda y: ridge - (ridge - eave) * abs(y) / out_
    for x in (-1.32, 1.32):
        for y in (-.5, .5): bx(.07, .07, zr(.5) - .05, G(x, y, (zr(.5) - .05) / 2)); keep(_rod('brace', G(x, y, 2.05), G(x - math.copysign(.34, x), y, zr(.5) - .10), .02, 'leather', seg=6))
        bx(.055, 1.10, .07, G(x, 0, zr(.5) - .10)); bx(.055, .055, ridge - zr(.5) + .02, G(x, 0, (ridge + zr(.5)) / 2 - .07)); [keep(_rod('rafter', G(x, s * (out_ - .02), eave - .035), G(x, 0, ridge - .035), .022, 'leather', seg=6)) for s in (-1, 1)]
    for y in (-.5, .5): bx(2.72, .05, .07, G(0, y, zr(.5) - .065))
    bx(2.86, .045, .08, G(0, 0, ridge - .065))
    for s in (-1, 1):
        _part((2.92, run_ + .02, .022), G(0, s * out_ / 2, (ridge + eave) / 2), 'awning', yaw, pitch=s * slope, bev=.004, density=32); col((2.92, run_, .08), G(0, s * out_ / 2, (ridge + eave) / 2), yaw, s * slope, name='COL_wood'); m_ = 12; k_ = 2.92 / m_      # the cloth and its scalloped edge
        for i in range(m_):
            if kit.random() < .92: q = [(k_ / 2, 0), (k_ / 2, -.13)] + [(k_ / 2 * cos(rad(a)), -.13 - .07 * sin(rad(a))) for a in (30, 60, 90, 120, 150)] + [(-k_ / 2, -.13), (-k_ / 2, 0)]; keep(place(H.slab(q, -.008, .008, ('paint_mint', 'paint_cream')[i % 2], 0), G(-1.46 + k_ * (i + .5), s * (out_ + .004), eave + .008), yaw, kit.normal(0, 3)))
    col((2.8, 1.15, .965), G(0, 0, .4825), yaw, name='COL_wood'); [col((.10, .10, 2.5), G(x, y, 1.25), yaw, name='COL_wood') for x in (-1.32, 1.32) for y in (-.5, .5)]
    # its name hangs from the front beam by two hooks
    sw = {'fruit': .86, 'soda': .86, 'clay': 1.15, 'gifts': 1.5}[trade]; signboard('sign_' + trade, G(0, .5, 2.02), yaw, sw, .29, .035); col((sw + .08, .06, .34), G(0, .5, 2.02), yaw, name='COL_wood'); [keep(_rod('w', G(s * (sw / 2 - .12), .5, 2.18), G(s * (sw / 2 - .12), .5, zr(.5) - .09), .008, 'pupil', seg=5)) for s in (-1, 1)]; z = .967; f = lambda x, y, h=0.0: G(x, y, z + h)
    if trade == 'fruit':
        for x, k, n in ((-.88, 'orange', 30), (0, 'mango', 20), (.88, 'papaya', 5)): filled(f(x, -.14, .115), yaw, k, n, -27, 'tray'); part((.56, .05, .19), f(x, -.32, .095), 'crate_wood', yaw, bev=.01)      # tilted, so that one sees what there is
        for i in range(3): prop('pineapple', f(-1.14 + .27 * i, .36), None)
        prop('melon', f(-.10, .38), yaw + 20); prop('banana', f(.24, .36), yaw - 60); prop('coconut', f(.52, .40)); filled(G(-1.92, .1, 0), yaw + 6, 'banana', 6); filled(G(-1.95, .1, .34), yaw - 9, 'coconut', 8)
        L.note(f(.92, .34), yaw + 180, 'Fresh fruit every morning, sold or not. Bottles face the street. Nobody packs up before the Marshal says the day is over. Nobody has, yet.', 'Market rules')
    elif trade == 'soda':
        for x, k in ((-.90, 'bottle'), (.90, 'amber')): filled(f(x, -.18), yaw, k, 20 if k == 'bottle' else 24, 0, 'tray')
        for i in range(7): prop(('bottle', 'amber', 'flask', 'bottle', 'amber', 'bottle', 'flask')[i], f(-.42 + .14 * i, -.30 + .05 * (i % 2)), yaw)
        for i in range(4): prop('cup', f(-.50 + .16 * i, .34 + .03 * (i % 2)))
        prop('sundae', f(.36, .30)); prop('sundae', f(.56, .36)); prop('keg', G(1.80, .18, 0)); prop('keg', G(1.86, -.40, 0))
    elif trade == 'clay':
        for i, x in enumerate((-1.08, -.72, -.36, 1.04)): prop('vase', f(x, -.24 + .06 * (i % 2)), None, (1, .8, .9, 1)[i])
        prop('pot', f(.16, -.18)); prop('pot', f(.62, -.20), None, .72)
        for i in range(3): prop('plate', f(-1.05 + .33 * i, .34))
        for i in range(5): prop('cup', f(.02 + .15 * i, .36 + .03 * (i % 2)))
        prop('teapot', f(.98, .32)); [prop('pot', G(x, y, 0), None, k) for x, y, k in ((1.78, .28, 1), (1.84, -.28, .82), (-1.74, .22, .9))]
    else:
        for i in range(6): prop('toy', f(-1.10 + .24 * i, -.22 + .10 * (i % 2)), yaw + deal.uniform(-20, 20))
        for i in range(4): prop('cup', f(-1.15 + .17 * i, .34))
        for x in (-.28, .06): prop('plate', f(x, .34))
        filled(f(.86, -.14), yaw, 'jar', 6, 0, 'tray'); prop('vase', f(.40, .30), None, .8); prop('teapot', f(.80, .40), yaw + 40); prop('toy', f(1.16, .36), yaw - 15); filled(G(-1.86, .05, 0), yaw + 5, 'melon', 2); prop('keg', G(1.82, 0, 0))
    on = True; keep(_rod('w', G(0, 0, 2.74), G(0, 0, 2.38), .008, 'pupil', seg=5)); keep(_lathe('socket', [(.028, 0), (.028, .05), (.012, .07)], G(0, 0, 2.34), Ua, 'brass', 8)); keep(ball('bulb', G(0, 0, 2.30), .05, 'lamp_warm' if on else 'lamp_dead', seg=10)); lamp(G(0, .25, 2.0), WARM, .8 if trade != 'clay' else .55, 3.6)
    fern_at(G(1.5, .5, 0), .7, rng); fern_at(G(-1.4, -.6, 0), .5, rng)


def float_(at, yaw):
    """A parade float: a cake for a hundred years with the city's shield on top."""
    G = turn(at, yaw); floatbed(G, yaw, 5.2, 2.5, .92, (-1.7, 1.7)); z = cake(turn(G(0, 0, .92), yaw), yaw, ((1.05, .62, 'paint_rose'), (.76, .52, 'paint_cream'), (.47, .42, 'paint_mint')), -.9)
    crest_on_post(G(-.9, .06, .92 + z + .02), yaw, 1.35, -5, ((.60, .085, .36),), 9, (.20, .36)); chair(G(1.3, .4, .93), yaw + 90); chair(G(1.5, -.5, .93), yaw + 80)
    p = G(.55, 1.02, 1.10); d = unit(G(-.9, .06, 3.15) - p); keep(_lathe('can', [(.02, -.11), (.09, -.10), (.11, -.04), (.11, .08), (.13, .10), (.12, .11), (.10, .085)], p, d, 'steel_rust', 16)); keep(_lathe('lens', [(.10, .080), (.06, .095), (.0, .10)], p, d, 'lamp_warm', 14))      # one footlight still burns
    x_ = unit(np.cross(d, Ua)); [keep(_rod('yoke', p + x_ * k * .125, G(.55, 1.02, .95) + x_ * k * .09, .011, 'steel_rust', seg=6)) for k in (-1, 1)]; _part((.26, .14, .03), G(.55, 1.02, .94), 'steel_rust', yaw, bev=.006); lamp(G(-.45, 1.25, 2.95), WARM, 2.0, 5)


# ------------------------------------------------------------------ the gate to the harbor, and the street behind it
HX, HY0, HY1 = -42.0, 54.4, 62.6            # the edge of the quay and the two sides of the street
def still(kind, at, yaw=0, scale=1.0, pitch=0):
    """A prop nobody can get to: simply part of the picture."""
    o = bpy.data.objects.new('s', L.PR.whole(kind).copy()); bpy.context.scene.collection.objects.link(o); o.data.transform(Matrix.Scale(scale, 4)); keep(place(o, at, yaw, pitch))


def lantern(at, yaw, lit=True, power=1.6, reach=8, tube=''):
    """A ship's lantern on an iron arm. yaw points away from the wall."""
    p, o = np.array(at, float), aim(yaw, 0); q = p + o * .62 - Ua * .42; part((.26, .08, .50), p + o * .03, 'patina', yaw, bev=.03); keep(rod('arm', p, p + o * .66, .032, 'steel', seg=8)); keep(rod('arm', p - Ua * .22, p + o * .42 - Ua * .01, .024, 'steel', seg=8)); keep(rod('ch', p + o * .62, q + Ua * .30, .014, 'steel', seg=6))
    keep(lathe('cap', [(.19, .16), (.20, .19), (.10, .28), (.04, .31), (.03, .36)], q, Ua, 'patina', 12)); keep(lathe('foot', [(.03, -.30), (.12, -.26), (.17, -.22), (.17, -.19)], q, Ua, 'patina', 12)); [keep(rod('bar', q + aim(a, 0) * .165 - Ua * .20, q + aim(a, 0) * .175 + Ua * .18, .012, 'steel', seg=5)) for a in range(0, 360, 60)]
    k = lathe('tube', [(.10, -.19), (.145, -.10), (.145, .10), (.10, .16)], q, Ua, 'lamp_warm' if lit else 'lamp_dead', 12)
    if tube: k.name = tube; H.pieces.append(k)
    else: keep(k)
    if lit: lamp(q + o * .35 - Ua * .15, WARM, power, reach, 'flicker' if tube else '', tube)


def handcart(at, yaw):
    """Two wheels, a deck and two handles that rest on the ground. yaw: where it is pushed."""
    G = turn(at, yaw); [part((.20, 1.5, .05), G(-.36 + .24 * i, .05, .60), 'crate_wood', yaw, bev=.012) for i in range(4)]; [part((1.0, .08, .08), G(0, y, .54), 'leather', yaw, bev=.02) for y in (-.5, .6)]; [part((.05, 1.5, .16), G(s * .50, .05, .70), 'leather', yaw, bev=.015) for s in (-1, 1)]
    x_ = unit(G(1, 0, 0) - G(0, 0, 0)); [keep(lathe('wheel', [(.30, -.03), (.36, -.03), (.36, .03), (.30, .03), (.30, -.03)], G(s * .60, .15, .37), x_, 'steel_rust', 20)) for s in (-1, 1)]; keep(rod('axle', G(-.62, .15, .37), G(.62, .15, .37), .03, 'steel_rust', seg=8)); [keep(rod('spoke', G(s * .60, .15, .37), G(s * .60, .15 + .32 * math.cos(rad(a)), .37 + .32 * math.sin(rad(a))), .018, 'leather', seg=5)) for s in (-1, 1) for a in range(15, 375, 60)]
    [keep(rod('h', G(s * .44, -.66, .56), G(s * .42, -1.25, .66), .024, 'leather', seg=7)) for s in (-1, 1)]; [part((.06, .06, .56), G(s * .44, -.62, .28), 'leather', yaw, bev=.01) for s in (-1, 1)]; col((1.06, 1.55, .62), G(0, .05, .315), yaw, name='COL_wood'); col((.96, .60, .14), G(0, -.96, .60), yaw, name='COL_wood'); return G


def gateway():
    """Before the gate: whoever worked in the harbor came through here every morning."""
    for y in (HY0 + .75, HY1 - .75): stone((3.9, .26, .12), G3(-16.0, y, -.045), 'limestone_trim', bev=.02, cut=3)
    for s, y in ((-1, 54.55), (1, 62.45)):
        lantern(G3(-QX + .70, 58.5 + s * 4, 3.9), 90, True, 1.5, 8)
        for x in (-16.3, -14.5): keep(lathe('bol', [(.19, 0), (.19, .06), (.13, .12), (.12, .58), (.17, .66), (.17, .74), (.09, .84), (.03, .86)], G3(x, y), Ua, 'steel_rust', 14)); col((.32, .32, .86), G3(x, y, .43), name='COL_metal')
        f = lambda u: G3(-16.3 + 1.8 * u, y, .62 - .26 * 4 * u * (1 - u)); [keep(_rod('chain', f(i / 8), f((i + 1) / 8), .022, 'rust', seg=6)) for i in range(8)]
    # the gatekeeper's booth, with a lamp nobody has put out and a pot that went cold long ago
    G = turn(G3(-16.85, 52.75), 0); part((1.34, 1.34, .92), G(0, 0, .46), 'patina', bev=.05); part((1.46, 1.46, .07), G(0, 0, .955), 'leather', bev=.02); [part((.10, .10, 1.25), G(x, y, 1.60), 'leather', bev=.02) for x in (-.60, .60) for y in (-.60, .60)]; part((1.24, .05, 1.2), G(0, -.60, 1.58), 'leather', bev=.01); part((.05, 1.24, 1.2), G(-.60, 0, 1.58), 'leather', bev=.01)
    part((1.78, 1.78, .10), G(0, 0, 2.26), 'patina', bev=.03); part((.34, .34, .46), G(0, 0, 2.53), 'patina', bev=.03, taper=4.9); [part((1.82, .05, .12), G(0, s * .90, 2.25), 'patina', bev=.01) for s in (-1, 1)]; [part((.05, 1.82, .12), G(s * .90, 0, 2.25), 'patina', bev=.01) for s in (-1, 1)]; keep(ball('fin', G(0, 0, 2.80), .09, 'steel', seg=12)); keep(_rod('w', G(0, 0, 2.28), G(0, 0, 2.14), .010, 'pupil', seg=6)); keep(_lathe('socket', [(.03, 0), (.03, .06), (.012, .08)], G(0, 0, 2.09), Ua, 'brass', 8)); keep(ball('bulb', G(0, 0, 2.05), .07, 'lamp_warm', seg=12)); lamp(G(.25, .35, 1.75), WARM, .9, 4.5)
    prop('teapot', G(.32, .30, .992), 30); prop('cup', G(.08, .48, .992)); prop('bottle', G(-.38, -.30, .992)); prop('amber', G(-.22, -.40, .992)); part((.34, .26, .03), G(-.30, .32, 1.006), 'leather', 12, bev=.006); part((.30, .22, .012), G(-.30, .32, 1.028), 'paper', 12, bev=0); col((1.40, 1.40, .99), G(0, 0, .495), name='COL_wood'); [col(z_, a_, name='COL_wood') for z_, a_ in (((1.3, .12, 1.3), G(0, -.60, 1.6)), ((.12, 1.3, 1.3), G(-.60, 0, 1.6)), ((.12, .12, 1.3), G(.60, .60, 1.6)), ((1.78, 1.78, .5), G(0, 0, 2.45)))]
    # tides and departures on a board, most of them out of date by a generation
    part((.07, 1.25, .92), G3(-17.42, 51.15, 1.62), 'leather', bev=.02); part((.12, 1.37, .09), G3(-17.40, 51.15, 2.12), 'patina', bev=.02); [part((.09, .09, 1.2), G3(-17.44, 51.15 + s * .52, .60), 'leather', bev=.015) for s in (-1, 1)]; col((.12, 1.3, 2.1), G3(-17.42, 51.15, 1.05), name='COL_wood')
    for i, (y, z, w, h) in enumerate(((-.42, .18, .24, .32), (-.10, .14, .28, .36), (.26, .20, .22, .28), (.44, -.18, .24, .32), (-.34, -.22, .30, .22), (.08, -.24, .20, .26))): part((.008, w, h), G3(-17.378, 51.15 + y, 1.62 + z), ('paper', 'eyewhite', 'rag')[i % 3], roll=0, bev=0)
    # bananas and pineapples that were to go out with the morning ship
    G = handcart(G3(-15.55, 63.95), 270); filled(G(0, .40, .635), 0, 'banana', 6); filled(G(0, -.24, .635), 0, 'pineapple', 3, 0, 'tray'); [prop('keg', G3(x, y)) for x, y in ((-17.30, 63.76), (-16.72, 63.62))]
    weeds(-17.4, -16.0, 50.3, 52.0, S, 4, (.3, .6)); weeds(-17.4, -17.0, 63.3, 65.2, S, 3, (.4, .7)); worn(-17.5, -14, 55.4, 61.6, S, 7, .5, (1.2, 2.2))


def harbor():
    """Seen through the bars: warehouses, a crane and a ship that has been about to leave for twenty-four years."""
    c = (-30, 58.5); d_ = np.random.default_rng(1946); ground(HX, -QX, HY0, HY1, S, 'setts')
    front((-QX - .5, HY0), (HX, HY0), S, 3, c, 'limestone_wall', 3.35, doors=(0, 2, 5), h0=4.3, h=3.1, lit=((3, 0),), bites=((9.5, 2.6, 4.6), (20.5, 2.4, 3.6))); front((-QX - .5, HY1), (HX, HY1), S, 3, c, 'plaster_sea', 3.35, doors=(1, 4, 6), h0=4.3, h=3.1, lit=((1, 1),), bites=((19.8, 3.0, 5.4),))
    for y in (HY0 + .62, HY1 - .62): stone((23.2, .82, .24), G3(-30.2, y, 0), 'limestone_trim', bev=.03, cut=16)
    for x, a, b in ((-21.6, 1, 1), (-30.4, 2, 0), (-38.8, 1, 1)):       # lamps in pairs; one has begun to fail, the one across from it is dead
        lantern(G3(x, HY0 + .22, 3.9), 0, bool(a), 1.9, 9, 'Tube_harbor' if a == 2 else ''); lantern(G3(x, HY1 - .22, 3.9), 180, bool(b), 1.9, 9)
    # hoists over the loading doors, one with its load still on it
    for x, y, s, z in ((-24.6, HY0, 1, 2.2), (-33.0, HY1, -1, 1.5), (-35.2, HY0, 1, 3.4)):
        e = G3(x, y + s * 1.75, 7.3); part((.20, 2.3, .26), G3(x, y + s * .9, 7.3), 'leather', bev=.03); keep(rod('st', G3(x, y + s * .2, 6.4), G3(x, y + s * 1.2, 7.2), .05, 'steel_rust', seg=7)); keep(lathe('wh', [(.05, -.05), (.17, -.06), (.13, 0), (.17, .06), (.05, .05)], e - Ua * .28, Xa, 'steel_rust', 14)); keep(_rod('rope', e - Ua * .3, G3(x, y + s * 1.75, z + .5), .022, 'pupil', seg=6)); hook = [G3(x, y + s * 1.75, z + .5) + [0, .13 * sin(a_) , .13 * cos(a_) - .13] for a_ in np.linspace(0, 4.4, 8)]; [keep(_rod('hook', p, q, .028, 'rust', seg=6)) for p, q in zip(hook, hook[1:])]
    still('box', G3(-33.0, HY1 - 1.75, 1.0), 14, 1.5); [keep(_rod('sl', G3(-33.0, HY1 - 1.75, 1.95), G3(-33.0 + a, HY1 - 1.75 + b, 1.46), .014, 'pupil', seg=5)) for a, b in ((-.455, -.165), (.455, .165), (-.32, .355), (.32, -.355))]
    for tex, x, y, s in (('sign_ice', -26.6, HY0, 1), ('sign_rope', -28.2, HY1, -1)): signboard(tex, G3(x, y + s * 1.25, 5.3), 90, 1.9, .40); keep(rod('arm', G3(x - .02, y - s * .04, 5.62), G3(x - .02, y + s * 2.3, 5.62), .03, 'steel', seg=7)); keep(rod('arm', G3(x - .02, y, 5.05), G3(x - .02, y + s * .55, 5.60), .018, 'steel', seg=6)); [keep(_rod('hook', G3(x - .02, y + s * (1.25 + e * .8), 5.52), G3(x - .02, y + s * (1.25 + e * .8), 5.62), .010, 'rust', seg=5)) for e in (-1, 1)]
    # what was to be loaded
    for x, y, k, a, z in ((-20.0, 55.35, 'keg', 0, .12), (-20.6, 55.3, 'keg', 40, .12), (-20.3, 55.9, 'keg', 80, 0), (-19.9, 61.75, 'box', 4, .12), (-20.7, 61.70, 'box', -7, .12), (-20.3, 61.72, 'box', 12, .46), (-27.6, 61.6, 'box', 92, .12), (-27.6, 61.55, 'box', 80, .46), (-36.6, 61.7, 'keg', 10, .12), (-37.2, 61.6, 'keg', 50, .12)): still(k, G3(x, y, z), a)
    for x, y, a, s_ in ((-22.8, 61.55, 5, .95), (-23.9, 61.6, -4, .8), (-23.0, 55.3, 8, .9), (-29.6, 55.35, -6, 1.0), (-29.7, 55.4, 10, .7)): crate(G3(x, y, .12 if a != 10 else .82), a, s_, s_ * .7)
    G = handcart(G3(-25.4, 57.0), 72); still('box', G(0, .35, .63), 75); still('box', G(0, -.28, .63), 68); still('banana', G(0, .35, .665), 20); still('melon', G(.1, -.28, .66))
    # an anchor against the wall, nets hung up to dry
    a0, a1 = G3(-31.6, 62.14, 2.10), G3(-31.3, 61.40, .06); keep(rod('shank', a0, a1, .075, 'rust', .09, 10)); keep(rod('stock', a0 + [-.55, -.1, -.25], a0 + [.55, -.1, -.25], .05, 'rust', seg=8)); keep(lathe('eye', [(.10, -.03), (.16, -.03), (.16, .03), (.10, .03), (.10, -.03)], a0 + Ua * .16, Fa, 'rust', 16)); arm = [a1 + [.95 * sin(rad(q)), -.05, .95 - .95 * cos(rad(q))] for q in range(-66, 67, 12)]; [keep(rod('arm', p, q, .07, 'rust', seg=8)) for p, q in zip(arm, arm[1:])]; [part((.30, .07, .34), p, 'rust', roll=r_, bev=.02) for p, r_ in ((arm[0], 40), (arm[-1], -40))]
    for x0, x1, y, s in ((-28.6, -25.2, HY0 + .55, 1), (-37.5, -34.4, HY1 - .55, -1)):
        N = lambda u, v: G3(x0 + (x1 - x0) * u, y + s * .30 * v, 3.5 - .35 * 4 * u * (1 - u) - v * (2.1 + .25 * math.sin(u * 9))); [keep(_rod('net', N(i / 11, j / 6), N(i / 11, (j + 1) / 6), .009, 'leather', seg=4, cap=.1)) for i in range(12) for j in range(6)]; [keep(_rod('net', N(i / 11, j / 7), N((i + 1) / 11, j / 7), .009, 'leather', seg=4, cap=.1)) for i in range(11) for j in range(8)]; [keep(_rod('peg', [N(u_, 0)[0], y - s * .56, N(u_, 0)[2] + .03], N(u_, 0) + [0, s * .05, 0], .018, 'rust', seg=6)) for u_ in (0, 3 / 11, 6 / 11, 9 / 11, 1)]; [keep(ball('fl', N(i / 5, 1), .07, 'rag' if i % 2 else 'crate_wood', seg=8)) for i in range(6)]
    # the edge of the quay: bollards, lines, a crane that stopped in mid-swing
    stone((.9, HY1 - HY0 + .4, .5), G3(HX - .2, 58.5, -.10), 'limestone_trim', bev=.06, cut=5)
    for y in (55.6, 57.6, 59.8, 61.4): keep(lathe('bol', [(.28, 0), (.24, .10), (.17, .16), (.17, .50), (.30, .58), (.30, .70), (.12, .78)], G3(HX + .15, y, .10), Ua, 'steel_rust', 14))
    for y, q in ((55.6, (-45.3, 53.4, 3.6)), (61.4, (-45.3, 64.0, 3.7))): cable(G3(HX + .15, y, .62), G3(*q), .55, 8, .035)
    b0 = G3(-39.9, 60.9); [keep(rod('leg', b0 + [x, y, 0], b0 + [x * .7, y * .7, 7.4], .075, 'rust', seg=6, density=32)) for x in (-.8, .8) for y in (-.8, .8)]
    for i in range(6): w0, w1, z0, z1 = .8 - .04 * i, .8 - .04 * (i + 1), 1.23 * i, 1.23 * (i + 1); [keep(_rod('x', b0 + [sx * w0, sy * w0, z0], b0 + [ex * w1, ey * w1, z1], .035, 'rust', seg=5, density=32)) for sx, sy, ex, ey in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
    keep(_lathe('slew', [(.95, 7.25), (.95, 7.42), (.80, 7.42), (.80, 7.52)], b0, Ua, 'rust', 20, 32)); part((2.1, 1.9, 1.7), b0 + Ua * 8.3, 'patina', 24, bev=.08, density=32); part((.06, 1.1, .7), b0 + [1.02, -.45, 8.5], 'pupil', 24, bev=.01); tip = b0 + [6.6, -3.6, 13.4]; root = b0 + [.9, -.5, 8.6]; side_ = unit(np.cross(tip - root, Ua)); [keep(rod('jib', root + side_ * s * .5 + Ua * h, tip + side_ * s * .12, .06, 'rust', seg=6, density=32)) for s in (-1, 1) for h in (0, .9)]
    for i in range(9): p, q = root + (tip - root) * i / 9, root + (tip - root) * (i + 1) / 9; w0, w1 = .5 - .042 * i, .5 - .042 * (i + 1); [keep(_rod('x', p + side_ * s * w0 * (1 if i % 2 else -1) + Ua * .9 * (1 - i / 9) * h, q - side_ * s * w1 * (1 if i % 2 else -1) + Ua * .9 * (1 - (i + 1) / 9) * (1 - h), .03, 'rust', seg=5, density=32)) for s in (-1, 1) for h in (0, 1)]
    cable(tip, tip - Ua * 6.2, 0, 2, .03); keep(lathe('hk', [(.05, 0), (.16, .10), (.16, .42), (.05, .5)], tip - Ua * 6.7, Ua, 'rust', 10)); cable(b0 + Ua * 9.2, tip, -.15, 6, .025)
    # the ship: her name has gone, a light is still on behind one window
    hull = lambda u, v: (G3(-45.2 - 1.1 * (1 - v) ** 2 - .5 * abs(2 * u - 1) ** 3, 48 + 21 * u, -2.2 + 6.1 * v + .5 * (2 * u - 1) ** 2), (21 * u, 6.1 * v)); keep(face_to(grid('hull', hull, 30, 10, 'rust'), G3(-20, 58.5, 2))); keep(face_to(grid('hull', lambda u, v: (hull(u, .62 + .38 * v)[0] + Xa * .02, hull(u, .62 + .38 * v)[1]), 30, 4, 'steel_rust'), G3(-20, 58.5, 2)))
    [keep(rod('rim', hull(i / 14, 1)[0], hull((i + 1) / 14, 1)[0], .09, 'plaster_sand', seg=8, density=32)) for i in range(14)]; [keep(rod('rim', hull(i / 14, .62)[0] + Xa * .04, hull((i + 1) / 14, .62)[0] + Xa * .04, .05, 'plaster_sand', seg=6, density=32)) for i in range(14)]
    for i in range(9): p = hull(.10 + .1 * i, .74)[0]; keep(lathe('port', [(.15, 0), (.24, 0), (.24, .07), (.18, .09)], p, Xa, 'patina', 14)); keep(lathe('port', [(.01, .01), (.17, .01), (.17, .04), (.01, .05)], p, Xa, 'lamp_warm' if i == 5 else 'pupil', 14))
    stone((4.5, 21, .2), G3(-48.0, 58.5, 3.72), 'wall_core', bev=.02)
    for z, w, l, m in ((5.2, 3.0, 10.5, 'plaster_sand'), (7.8, 2.6, 7.4, 'plaster_sand'), (10.0, 2.2, 4.6, 'leather')): part((w, l, 2.5 if z < 9 else 1.9), G3(-48.2, 59.6, z - .1), m, bev=.12, density=32); part((w + .5, l + .5, .16), G3(-48.2, 59.6, z + (1.2 if z < 9 else .95)), 'patina', bev=.04, density=32); n = int(l / 1.25); [part((.06, .62, .66), G3(-48.2 + w / 2 + .01, 59.6 + (i - (n - 1) / 2) * 1.25, z + .15), 'lamp_warm' if (i, z) == (1, 7.8) else 'pupil', bev=.02) for i in range(n)]
    keep(lathe('fun', [(1.05, 0), (.98, 3.4), (1.12, 3.5), (1.12, 3.8), (.90, 3.85)], G3(-49.4, 56.4, 6.5), unit(np.array([0, -.12, 1])), 'rust', 20, 32)); keep(lathe('fun', [(1.04, 2.0), (1.04, 2.9)], G3(-49.4, 56.4, 6.5), unit(np.array([0, -.12, 1])), 'parade_ochre', 20, 32))
    for y, h in ((53.0, 15.5), (64.6, 13.0)): a = G3(-47.6, y, 3.7); keep(rod('mast', a, a + Ua * h, .15, 'leather', .07, 10, density=32)); keep(rod('yard', a + [0, -1.7, h * .72], a + [0, 1.7, h * .72], .06, 'leather', seg=7, density=32)); [cable(a + Ua * h * .95, a + [1.6, s * 2.4, .2], .15, 5, .02) for s in (-1, 1)]; keep(ball('ml', a + Ua * (h + .1), .13, 'lamp_warm' if y < 60 else 'lamp_dead', seg=10))
    gp, gq = G3(HX - .1, 57.0, .18), G3(-45.3, 56.2, 3.4); g_ = gq - gp; part((np.linalg.norm(g_), .9, .08), (gp + gq) / 2, 'crate_wood', 0, 0, 0, bev=.01) if False else [part((.34, .95, .05), gp + g_ * (i + .5) / 12, 'crate_wood', 0, 0, 0, bev=.01) for i in range(12)]; [keep(_rod('beam', gp + [0, s * .36, -.07], gq + [0, s * .36, -.07], .055, 'leather', seg=8)) for s in (-1, 1)]; [keep(rod('gr', gp + [0, s * .5, 1.0], gq + [0, s * .5, 1.0], .025, 'steel_rust', seg=6)) for s in (-1, 1)]; [keep(rod('gr', gp + g_ * u + [0, s * .5, 0], gp + g_ * u + [0, s * .5, 1.0], .02, 'steel_rust', seg=6)) for s in (-1, 1) for u in (.05, .35, .65, .95)]
    # years of nobody: pennants, a palm through the paving, rubble, creepers, cracks
    string(G3(-24.0, HY0, 6.6), G3(-23.2, HY1, 6.9), .9); string(G3(-32.0, HY0, 6.9), G3(-32.8, HY1, 6.6), .9, True); palm(G3(-34.6, 56.6), 5.8, (.4, .9)); moss_pad(G3(-34.6, 56.6, .02), .7, 6, .35); heap((-38.0, 55.4), 1.2, 9); heap((-25.6, 61.9), .7, 5)
    heave(-41, -19, 56, 61, S, 22); worn(-41, -18.6, 55.8, 61.2, S, 30, .5, (1.3, 2.8)); weeds(-41, -19, 55.5, 55.9, S, 9, (.4, .9)); weeds(-41, -19, 61.0, 61.5, S, 9, (.4, .9)); weeds(-30, -19, 56.5, 60.5, S, 8, (.25, .5)); cable(G3(-29.0, HY0, 7.4), G3(-28.0, 57.4, 2.2), .5, 9); sparks(G3(-28.0, 57.4, 2.1))
    finish('Harbor', (-60, 48, 2), (-QX - .6, 69, 30))


# ------------------------------------------------------------------ the city beyond
def skyline():
    g = np.random.default_rng(9)
    def tower(x, y, w, d, h, m, cap=True): stone((w, d, h), (x, y, S + h / 2 - 2), m, bev=.2); ok = g.random() < .35; (stone((w + .6, d + .6, .6), (x, y, S + h - 2), bev=.15) if ok else [stone((g.uniform(1.2, 3.2), g.uniform(1.5, d * .7), g.uniform(.8, 3.6)), (x + w * u, y + g.uniform(-.2, .2) * d, S + h - 1.9 + g.uniform(-.2, .7)), 'wall_core' if i % 2 else m, g.normal(0, 4), g.normal(0, 7), g.normal(0, 7), .1) for i, u in enumerate((-.40, -.22, .05, .30, .42))]); [part((.9, .2, 1.5) if y > 60 else (.2, .9, 1.5), (x - w / 2 + 1.4 + i * 2.4, y - d / 2, S + 5 + j * 3.2) if y > 60 else (x - math.copysign(w / 2, x), y - 4 + i * 2.4, S + 5 + j * 3.2), 'pupil', bev=.02, density=32) for i in range(int((w - 1) / 2.4)) for j in range(int((h - 8) / 3.2)) if g.random() < .8]
    for x, y, w, d, h, m in ((-27, 43.6, 12, 14, 17, 'plaster_sand'), (-27, 75.0, 12, 16, 15, 'plaster_rose'), (-15, 93, 12, 9, 19, 'plaster_sea'), (14, 93, 13, 9, 17, 'plaster_sand'), (29, 55, 11, 26, 13, 'plaster_sand'), (37, 76, 10, 16, 15, 'plaster_rose'), (28, 92, 14, 9, 18, 'plaster_sea'), (-66, 72, 10, 16, 22, 'plaster_sea'), (-9, 106, 11, 8, 13, 'plaster_rose'), (12, 106, 11, 8, 12, 'plaster_sand'), (-34, 98, 14, 12, 24, 'limestone_wall'), (40, 106, 14, 12, 26, 'limestone_wall')): tower(x, y, w, d, h, m)
    stone((10.4, 16.4, 8), (-66, 72, S - 5), 'wall_core', bev=.3)      # its foot goes down into the water
    # the cathedral on its hill
    for s in (-1, 1):
        cx = s * 7 + 2; stone((5, 5, 25), (cx, 118, S + 10.5), 'limestone_wall', bev=.3, cut=2); keep(lathe('spire', [(2.7, -.2), (2.5, .3), (1.9, 3), (.1, 17)] if s > 0 else [(2.7, -.2), (2.5, .3), (1.9, 3), (1.55, 5.6), (.5, 5.2)], (cx, 118, S + 32), Ua, 'limestone_plain', 8, 32))
        [part((1.1, .3, 6.4), (cx + k * 1.2, 115.4, S + 15.4), 'pupil', bev=.05, density=32) for k in (-1, 1)]; [_part((5.5, 5.5, .5), (cx, 118, S + z), 'limestone_plain', bev=.08, density=32) for z in (10.2, 22.9)]; _part((5.7, 5.7, .9), (cx, 118, S + 31.75), 'limestone_plain', bev=.12, density=32)
        for a in (-1, 1):
            for b in (-1, 1): _part((1.2, 1.2, 9.2), (cx + a * 1.9, 118 + b * 1.9, S + 27.2), 'limestone_wall', bev=.06, density=32); _part((1.0, 1.0, 21), (cx + a * 2.55, 118 + b * 2.55, S + 8.5), 'limestone_wall', bev=.1, density=32); keep(_lathe('pinnacle', [(.42, -.1), (.42, 1.1), (.55, 1.2), (.05, 3.9 if (a, b, s) != (-1, -1, -1) else 1.3)], (cx + a * 2.3, 118 + b * 2.3, S + 32.2), Ua, 'limestone_plain', 6, 32))
        # the belfry: two pointed openings on each side, the sky shows through them
        for yaw in (0, 90, 180, 270):
            o_ = aim(yaw, 0); c_ = np.array([cx, 118, S + 23.1]) + o_ * 1.95; _part((.42, .7, 8.6), c_ + Ua * 4.2, 'limestone_plain', yaw, bev=.05, density=32)
            for k in (-1, 1):
                for m in (-1, 1):
                    h_ = .56; arc = [(m * (h_ - 2 * h_ * (1 - cos(t))), 5.4 + 2 * h_ * sin(t) * 1.25) for t in np.linspace(0, math.pi / 3, 6)]; keep(place(H.slab([(m * (h_ + .02), 5.4), (m * (h_ + .02), 8.6), (0, 8.6), *arc[::-1][:-1]], -.28, .28, 'limestone_wall', 0, 32), c_ + aim(yaw + 90, 0) * k * .77, yaw))
    # the nave between them: a steep gable with a round window, its roof behind
    stone((10, 6, 26), (2, 119, S + 11), 'limestone_wall', bev=.3, cut=2); keep(lathe('rose', [(1.9, 0), (2.5, 0), (2.5, .5), (2.1, .7)], (2, 116.02, S + 19), -Fa, 'limestone_trim', 28, 32)); keep(lathe('rose', [(.1, 0), (2.1, 0), (2.1, .3), (.1, .31)], (2, 116.02, S + 19), -Fa, 'pupil', 28, 32))
    keep(place(H.slab([(-4.9, -.2), (4.9, -.2), (0, 9.4)], -.6, .6, 'limestone_wall', .05, 32), (2, 116.9, S + 24), 0)); keep(place(H.slab([(-4.7, -.2), (4.7, -.2), (0, 8.7)], -6, 6, 'patina', .05, 32), (2, 123.2, S + 24), 0)); keep(_lathe('rose', [(.7, 0), (1.05, 0), (1.05, .3), (.8, .4)], (2, 116.32, S + 27.2), -Fa, 'limestone_trim', 20, 32)); keep(_lathe('rose', [(.05, 0), (.8, 0), (.8, .15), (.05, .16)], (2, 116.32, S + 27.2), -Fa, 'pupil', 20, 32))
    for s in (-1, 1): a_, b_ = np.array([2 + s * 5.0, 116.9, S + 23.7]), np.array([2, 116.9, S + 33.5]); keep(_rod('coping', a_, b_, .24, 'limestone_plain', seg=6, density=32))
    keep(_lathe('finial', [(.34, -.3), (.30, .3), (.12, .5), (.10, 1.5), (.30, 1.8), (.05, 2.5)], (2, 116.9, S + 33.4), Ua, 'limestone_plain', 8, 32))
    # ground between the houses, so nothing looks down into nothing
    for b in ((-60, -18.3, 20, 125), (18.3, 60, 83.3, 125), (31.3, 60, 20, 83.5), (-18.3, 18.3, 82.9, 125)): ground(*b, S - .05, 'setts')
    finish('City', (-60, 84, 0), (60, 130, 60))


def lid():
    """Walls seen only from the front let the sun through from behind. These solid blocks stand in for the houses and cast their shadows."""
    def b(x0, x1, y0, y1, z0, z1): return place(box('Lid', (x1 - x0, y1 - y0, z1 - z0), (0, 0, 0), 'col', bev=0, density=32), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    L_ = [b(-5.7, 5.7, 13.6, FY + .7, 10.6, 11), b(5.2, 5.7, 13.6, FY + .7, 0, 11), b(-5.7, -5.2, 13.6, FY + .7, 0, 11), b(AX0 + .2, AX1 + 6, AY0, AY1 - .1, S + 5.0, S + 12.2), b(AX1 + .2, AX1 + 6, FY + 1, AY1 - .1, S - .5, S + 10), b(CX1 + .2, CX1 + 7, CY0 - 6, CY1 + 6, S - .5, S + 10), b(CX0, CX1, CY1 + .2, CY1 + 7, S - .5, S + 13), b(6.8, QX, QY1 + .2, QY1 + 7, S - .5, S + 13), b(-QX, -6.8, QY1 + .2, QY1 + 7, S - .5, S + 13), b(-QX - 7, -QX - .2, FY, 54.2, S - .5, S + 13), b(-QX - 7, -QX - .2, 62.8, QY1, S - .5, S + 10), b(HX, -QX - 7, 46, 54.2, S - .5, S + 9), b(HX, -QX - 7, 62.8, 70, S - .5, S + 9), b(-23, 23, FY - 5, FY + .7, 11.1, T + 15)]
    return join(L_, 'Lid')


def build():
    material('col'); [f() for f in (way, terrace, arcade, tramstop, square, harbor, skyline)]; l = lid(); l.hide_render = True
    info['foes'] += [dict(kind='Courier', at=[10.2, 36.9, T], yaw=270, room='Terrace'), dict(kind='Polisher', at=[20.4, 51.5, S], yaw=20, room='Arcade'), dict(kind='Courier', at=[20.6, 61.0, S], yaw=180, room='Arcade'),
        # the square: a marksman on the bandstand over two sweepers, the parade in the middle, a second drummer before the harbour gate, and stragglers in the south
        dict(kind='Courier', at=[.9, 75.0, S + .97], yaw=120, room='Square', hold=1.5), dict(kind='Polisher', at=[9.0, 69.0, S], yaw=40, room='Square'), dict(kind='Polisher', at=[5.6, 66.2, S], yaw=60, room='Square'),
        dict(kind='Drummer', at=[-1.2, 58.6, S], yaw=35, room='Square'), dict(kind='Polisher', at=[-4.4, 61.2, S], yaw=70, room='Square'), dict(kind='Drummer', at=[-13.0, 62.2, S], yaw=95, room='Square'), dict(kind='Courier', at=[-8.6, 44.0, S], yaw=20, room='Square'), dict(kind='Polisher', at=[3.6, 47.2, S], yaw=-20, room='Square'),
        # a pack of four in the east, on the way from the parade to the south
        dict(kind='Scuff', at=[8.4, 54.6, S], yaw=-60, room='Square'), dict(kind='Scuff', at=[10.0, 53.2, S], yaw=-35, room='Square'), dict(kind='Scuff', at=[8.2, 52.4, S], yaw=-80, room='Square'), dict(kind='Scuff', at=[10.2, 55.4, S], yaw=-100, room='Square'),
        # the Grand Marshal in front of the bandstand steps, a drummer of its band at each side
        dict(kind='Marshal', at=[0, 69.2, S], yaw=180, room='Square'), dict(kind='Drummer', at=[-2.7, 70.3, S], yaw=180, room='Square'), dict(kind='Drummer', at=[2.7, 70.3, S], yaw=180, room='Square')]
    info['route'] = [[0, 15, 0], [0, 20, .9], [0, 29, T], [0, 35.5, T], [9, 36.6, T], [14, 36.6, S + .6], [19.8, 38, S], [20.5, 44, S], [20.5, 67.5, S], [23.4, 71.5, S], [24.7, 73, S], [24.7, 74.8, S + .55], [22.4, 74.8, S + .55], [22.4, 76.8, S], [24, 79.6, S], [18, 79.6, S], [12, 74, S], [7, 67, S], [0, 60, S], [-13.9, 61.5, S], [-6, 52, S], [0, 48, S]]
    return rooms + H.pieces, None


VIEWS = {'float': ((-1.0, 42.6, 4.9), (-1.5, 39.4, 5.1)), 'float2': ((-3.4, 36.2, 6.2), (.4, 39.2, 5.2)), 'way0': ((.3, 11.6, 1.0), (-.1, 20, 4.2)), 'way2': ((.2, 22.5, 4.4), (0, 30, 8.2)), 'title': ((4.8, 46.6, 4.9), (-7.0, 76, 8.2)), 'shield': ((10.3, 48.9, 5.3), (12.9, 45.5, 5.9)), 'way': ((.3, 17.2, 1.7), (0, 27, 5.5)), 'vestibule': ((-1.5, 27.4, 6.4), (1.0, 36, 6.3)), 'terrace': ((-6.5, 35.3, 6.5), (6, 60, 4.6)), 'terrace2': ((2.0, 50.0, 5.4), (0, 34, 10)), 'arcade': ((19.9, 42.6, 5.2), (20.9, 58, 5.0)), 'arcade2': ((22.2, 56.0, 5.2), (8, 64, 4.8)), 'tram': ((20.0, 70.8, 5.6), (27, 77, 4.9)), 'tram2': ((29.3, 78.8, 5.4), (20, 80.5, 5.0)), 'intram': ((24.9, 75.1, 5.5), (20, 74.3, 5.1)), 'square': ((9.5, 45.5, 5.8), (-4, 76, 6.5)), 'square2': ((-13.5, 72, 5.8), (10, 44, 6.0)), 'square3': ((0, 48.5, 5.3), (0, 76, 6.2)), 'high': ((-22, 38, 26), (4, 66, 2)), 'harbor': ((-10.8, 58.9, 5.2), (-30, 58.3, 5.7)), 'harbor2': ((-10.5, 54.0, 5.3), (-20, 59.6, 5.0)), 'harbor3': ((-17.2, 58.6, 5.0), (-34, 58.5, 6.3)), 'market': ((-12.2, 69.4, 5.2), (-16.6, 64.2, 4.1)), 'market2': ((-13.2, 48.0, 5.0), (-15.7, 45.4, 4.2)), 'market3': ((-10.9, 75.9, 5.1), (-13.6, 78.9, 4.2)), 'market4': ((11.6, 75.6, 5.1), (13.8, 79.2, 4.2))}
PLAIN.update({'wood': (.16, .13, .10), 'lamp_warm': (1, .74, .42)})
if __name__ == '__main__':
    reset(); [material(n, emit=e) for n, e in (('lamp', (.75, .95, .88)), ('lamp_warm', (1, .70, .36)))]; objs, _ = build()
    for o in objs:                          # out here the pale stone has gone dark
        for sl in o.material_slots:
            if sl.material and sl.material.name in ('limestone_plain', 'limestone_trim'): sl.material = material(sl.material.name + '_old')
    print('triangles', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs})
    if len(sys.argv) > 1:
        from PIL import Image
        for o in bpy.data.objects: o.hide_render = o.name.startswith(('COL_', 'Lid'))
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.render.resolution_x, sc.render.resolution_y = 800, 450; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .5
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .235, .235, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
        l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = .9; l.data.color = (.95, .92, .82); l.rotation_euler = Vector(ROT @ unit(np.array([.38, .15, 1.0]))).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(l)
        for l in info['lamps']: d = bpy.data.lights.new('l', 'POINT'); d.energy = l['power'] * 42; d.color = l['colour']; d.shadow_soft_size = .15; o = bpy.data.objects.new('l', d); o.location = Vector(ROT @ np.array(l['at'])); sc.collection.objects.link(o)
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.lens = 20; cam.data.clip_end = 300; sc.collection.objects.link(cam); sc.camera = cam; ims = []; names = sys.argv[2].split(',') if len(sys.argv) > 2 else list(VIEWS)
        for n in names: a, b = (Vector(ROT @ np.array(v, float)) for v in VIEWS[n]); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); f = '/tmp/_q%d.png' % os.getpid(); sc.render.filepath = f; bpy.ops.render.render(write_still=True); ims.append(Image.open(f).convert('RGB'))
        s = Image.new('RGB', (1600, 450 * -(-len(ims) // 2))); [s.paste(im, (i % 2 * 800, i // 2 * 450)) for i, im in enumerate(ims)]; s.save(sys.argv[1])
    else:
        L.bake(objs); L.clear_props(); A = os.path.join(TEX, '..', 'World'); export(os.path.join(A, 'Square.fbx'), anim=False); info['route'] = [dict(at=q) for q in info['route']]; info['views'] = [dict(name=n, eye=list(a), look=list(b)) for n, (a, b) in VIEWS.items()]; json.dump(info, open(os.path.join(A, 'Square.json'), 'w'), indent=1)
