"""The Stevedore: the top of a quay crane that climbed off its portal and went on loading ships that never came.
Built like the electric level-luffing cranes of the 1950s: a machinery house that slews on a toothed ring, a driver's cab at the front, a lattice jib on its right
with two sheaves at the head, the balance arm with its cast-iron counterweight on its left, and portal legs that end in rail bogies.
The rope and the hook are moved by the game (Stevedore.cs): here the hook hangs hoisted right up under the jib head.
Run: python stevedore.py [preview.png "clip@time@angle,..." size]"""
import sys
from rig import *
import motion

D = dict(hip=1.02, pelvis=.22, spine=.26, chest=.80, neck=.08, head=.52, neckf=.34, shoulder=.74, hipw=.48, upper=1.08, fore=1.02, palm=.20, thigh=.54, shin=.46, ankle=.20, foot=.56, ball=.27, heel=.27, grip2=.4, weapon=.62)
# jib up and ahead, the counterweight low behind: how a crane stands when it waits
STANCE = dict(pp=1, cp=-2, hp=4, Lr=-.06, Rr=.06, Lf=.04, Rf=-.04, Ly=-10, Ry=10, ry=16, rp=40, rd=1.95, wy=0, wp=-90, ly=-150, lp=-28, ld=1.55, re=.5, le=-.2)
rig = Rig(D, STANCE)
REST = dict({k: 0.0 for k in PARAMS}, ry=70, rp=8, rd=2.25, wy=0, wp=0, ly=-70, lp=8, ld=2.25)
HOOK = .50                                                 # metres from where the rope holds the block to the middle of the hook


def along(R):
    """Axes for a box that lies along a bone: its height is the bone's length."""
    return np.column_stack([R[:, 2], R[:, 0], R[:, 1]])


def lattice(put, name, bone, R, o, l, w0, d0, w1, d1, a=.06, b=None, bays=4, r=.022, mat='steel_rust'):
    """A jib section: four chords, zigzag bracing on all four faces, a frame at each end. Riveted angle iron, so every bar ends at a chord."""
    A, S, T = R[:, 1], R[:, 0], R[:, 2]; b = l - .04 if b is None else b
    def corner(k, i, j): w = w0 + (w1 - w0) * k; d = d0 + (d1 - d0) * k; return o + A * (a + (b - a) * k) + S * w / 2 * i + T * d / 2 * j
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): put(rod(f'{name}c{i}{j}', corner(0, i, j), corner(1, i, j), r * 1.25, mat, seg=6), bone)
    ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for f in range(4):
        p, q = ring[f], ring[(f + 1) % 4]
        for n in range(bays):
            k0, k1 = n / bays, (n + 1) / bays; s, e = (p, q) if n % 2 == 0 else (q, p); put(rod(f'{name}z{f}{n}', corner(k0, *s), corner(k1, *e), r * .8, mat if (f + n) % 3 else 'rust', seg=5), bone)
    for k in (0, 1):
        for f in range(4): put(rod(f'{name}e{k}{f}', corner(k, *ring[f]), corner(k, *ring[(f + 1) % 4]), r, mat, seg=5), bone)


def model():
    arm, P = build_armature(rig, REST); parts = []
    def put(o, bone): rigid(o, arm, bone); parts.append(o); return o
    X, F, U = np.eye(3); hips, sp, chest, hb = P['pelvis'][1], P['spine'][1], P['chest'][1], P['head'][1]
    # --- the truck: a short cross girder that the legs hang from, and the slewing ring with its teeth
    put(box('girder', (1.22, .40, .26), hips + U * .06, 'steel_rust', bev=.03), 'pelvis')
    for s in (-1, 1): put(box(f'gusset{s}', (.05, .46, .34), hips + X * s * .34 + U * .04, 'rust', bev=.012), 'pelvis')
    put(lathe('ringbase', [(.40, .16), (.56, .18), (.58, .24), (.56, .30), (.40, .30)], hips, U, 'steel', 36), 'pelvis')
    for i in range(24): a_ = W * i / 24; put(box(f'tooth{i}', (.05, .06, .07), hips + (X * cos(a_) + F * sin(a_)) * .59 + U * .24, 'rust', R=rz(a_), bev=.008, seg=1), 'pelvis')
    put(lathe('turntable', [(.50, .0), (.54, .03), (.54, .10), (.44, .14), (.44, .26), (.50, .28)], sp, U, 'steel_rust', 32), 'spine')
    put(lathe('kingpost', [(.16, -.10), (.16, .30)], sp, U, 'pupil', 14), 'spine')
    # --- the machinery house: riveted plate, paint gone to rust along every seam
    hc = chest + U * .40 - F * .10; hw, hd, hh = 1.24, 1.16, .80
    put(box('house', (hw, hd, hh), hc, 'enamel', bev=.035), 'chest')
    put(box('sill', (hw + .06, hd + .06, .07), hc - U * (hh / 2), 'steel_rust', bev=.015), 'chest'); put(box('eave', (hw + .10, hd + .10, .06), hc + U * (hh / 2), 'rust', bev=.015), 'chest')
    put(box('roof', (hw + .04, hd + .04, .10), hc + U * (hh / 2 + .07), 'steel_rust', bev=.04, taper=1.08), 'chest')
    for s in (-1, 1):
        for h in (-.24, .0, .24): put(box(f'seam{s}{h}', (.02, .03, hh - .06), hc + X * s * (hw / 2 + .006) + F * h * 1.6, 'rust', bev=.006, seg=1), 'chest')
        # louvres over the motor, each slat tipped outward so rain runs off
        for i in range(5): put(box(f'slat{s}{i}', (.03, .34, .05), hc + X * s * (hw / 2 + .018) - F * .30 + U * (-.22 + .075 * i), 'steel_rust', R=ry(rad(24 * s)), bev=.008, seg=1), 'chest')
        put(box(f'lframe{s}', (.03, .40, .44), hc + X * s * (hw / 2 + .004) - F * .30 + U * -.07, 'rust', bev=.01, seg=1), 'chest')
    # the door on its left side, a grab rail beside it, two steps under it
    dl = hc - X * (hw / 2 + .012) + F * .22
    put(box('door', (.03, .36, .62), dl - U * .04, 'steel_rust', bev=.012), 'chest'); put(rod('doorhandle', dl - X * .03 - F * .10 - U * .04, dl - X * .03 - F * .10 + U * .08, .014, 'patina', seg=6), 'chest')
    put(rod('grab', dl - X * .05 + F * .24 - U * .28, dl - X * .05 + F * .24 + U * .26, .014, 'steel', seg=6), 'chest')
    for h in (-.28, .26): put(rod(f'grabend{h}', dl - X * .05 + F * .24 + U * h, dl + X * .01 + F * .24 + U * h, .012, 'steel', seg=6), 'chest')
    # the A-frame over the roof and the tie that carries the jib
    apex = hc + U * (hh / 2 + .62) - F * .30
    for s in (-1, 1):
        put(rod(f'aframe_f{s}', hc + X * s * .42 + F * .20 + U * (hh / 2 + .10), apex + X * s * .10, .030, 'steel_rust', seg=8), 'chest'); put(rod(f'aframe_b{s}', hc + X * s * .42 - F * .50 + U * (hh / 2 + .10), apex + X * s * .10, .030, 'steel_rust', seg=8), 'chest')
    put(rod('apexpin', apex - X * .15, apex + X * .15, .040, 'patina', seg=10), 'chest'); put(lathe('apexsheave', [(.03, -.025), (.12, -.025), (.10, 0), (.12, .025), (.03, .025)], apex, X, 'steel', 16), 'chest')
    # the exhaust of the old auxiliary engine, bent by something
    ex = hc + X * .40 - F * .42 + U * (hh / 2 + .10); put(rod('stack', ex, ex + U * .34 - F * .04, .050, 'rust', seg=10), 'chest'); put(rod('stack2', ex + U * .34 - F * .04, ex + U * .52 - F * .16 + X * .05, .050, 'rust', .056, seg=10), 'chest')
    # the hoist winch at the back, under its guard: the drum, its rope and the brake wheel. This is where it is soft
    wb = hc - F * (hd / 2 + .16) - U * .08
    put(box('winchbed', (.86, .26, .08), wb - U * .24, 'steel_rust', bev=.015), 'chest')
    for s in (-1, 1): put(box(f'cheek{s}', (.05, .26, .42), wb + X * s * .40 - U * .03, 'steel_rust', bev=.02), 'chest')
    put(lathe('drum', [(.20, -.34), (.20, -.31), (.135, -.30), (.135, .30), (.20, .31), (.20, .34)], wb, X, 'steel', 20), 'chest'); put(lathe('rope_on_drum', [(.15, -.28), (.165, -.27), (.165, .12), (.15, .13)], wb, X, 'rag', 20), 'chest')
    put(lathe('brake', [(.03, .36), (.17, .36), (.17, .41), (.03, .41)], wb, X, 'core', 18), 'chest')
    # --- the driver's cab: out in front and a little high, so the driver could see the hold of a ship
    cc_ = hb + U * .24
    put(box('cab', (.66, .60, .56), cc_, 'enamel_small', bev=.03), 'head'); put(box('cabfloor', (.70, .64, .06), cc_ - U * .29, 'steel_rust', bev=.012), 'head')
    put(box('windscreen', (.54, .03, .30), cc_ + F * .30 + U * .06, 'pupil', bev=.01, seg=1), 'head')
    for x in (-.27, 0, .27): put(box(f'mullion{x}', (.035, .05, .34), cc_ + F * .305 + X * x + U * .06, 'steel_rust', bev=.008, seg=1), 'head')
    for h in (-.10, .22): put(box(f'rail{h}', (.58, .05, .035), cc_ + F * .305 + U * h, 'steel_rust', bev=.008, seg=1), 'head')
    # the lower pane, tipped so the driver could look straight down
    put(box('downpane', (.54, .03, .18), cc_ + F * .27 - U * .17, 'pupil', R=rx(rad(-28)), bev=.01, seg=1), 'head')
    for s in (-1, 1): put(box(f'sidepane{s}', (.03, .36, .26), cc_ + X * s * .325 + F * .04 + U * .07, 'pupil', bev=.01, seg=1), 'head')
    # one working lamp under the brow, where a face would have an eye
    lp = cc_ + F * .33 + U * .345 - X * .14
    put(lathe('lamp', [(.05, -.10), (.095, -.08), (.11, .0), (.11, .04), (.095, .05)], lp, F, 'steel_rust', 16), 'head'); put(lathe('lens', [(.0, .03), (.092, .03), (.085, .055), (.0, .07)], lp, F, 'eye', 16), 'head')
    put(rod('lampstem', lp - U * .02, lp - U * .10 - F * .05, .018, 'steel', seg=6), 'head')
    put(lathe('cabneck', [(.20, -.14), (.24, -.10), (.24, .02), (.20, .05)], hb, U, 'steel', 18), 'head')
    put(box('bracket', (.50, .36, .10), P['neck'][1] - F * .10 + U * .0, 'steel_rust', bev=.02), 'chest')
    # --- the jib on its right: two lattice sections with a knuckle between, the head with its two sheaves and the red lamp every crane has to carry
    R, o, l = P['clavicle.R']; put(box('jibfoot', (.30, .34, .40), P['upperarm.R'][1] - X * .12, 'steel_rust', bev=.03), 'chest'); put(lathe('jibpin', [(.07, -.22), (.09, -.20), (.09, .20), (.07, .22)], P['upperarm.R'][1], F, 'patina', 14), 'chest')
    R, o, l = P['upperarm.R']; lattice(put, 'j1', 'upperarm.R', R, o, l, .30, .34, .24, .26, a=.10, bays=4)
    put(lathe('jibeye', [(.10, -.06), (.13, -.04), (.13, .04), (.10, .06)], o, R[:, 2], 'steel', 14), 'upperarm.R')
    R, o, l = P['forearm.R']; put(lathe('knuckle', [(.09, -.17), (.125, -.15), (.125, .15), (.09, .17)], o, R[:, 2], 'patina', 16), 'forearm.R'); lattice(put, 'j2', 'forearm.R', R, o, l, .24, .26, .14, .15, a=.12, bays=4, r=.019)
    R, o, l = P['hand.R']; A = R[:, 1]; put(box('jibhead', (.14, .20, .30), o + A * .12, 'steel_rust', R=along(R), bev=.02), 'hand.R')
    for i, h in enumerate((.10, .22)): put(lathe(f'sheave{i}', [(.03, -.09), (.115, -.09), (.095, -.06), (.095, .06), (.115, .09), (.03, .09)], o + A * h, R[:, 2], 'steel' if i else 'patina', 16, squash=(1, 1)), 'hand.R')
    put(rod('beaconstem', o + A * .24, o + A * .24 + R[:, 0] * .12, .016, 'steel', seg=6), 'hand.R'); put(ball('beacon', o + A * .24 + R[:, 0] * .16, .050, 'core', seg=10), 'hand.R')
    # weed that grew on it while it stood in the spray, hanging from the jib
    for i, (k, n) in enumerate(((.25, .30), (.45, .42), (.62, .24), (.80, .36))):
        R, o, l = P['upperarm.R']; a0 = o + R[:, 1] * l * k - R[:, 0] * .13; put(rod(f'weed{i}', a0, a0 - R[:, 0] * n + R[:, 2] * .03 * (i - 1.5), .020, 'moss', .006, seg=5), 'upperarm.R')
    # --- the balance arm on its left: two flat bars and a knuckle, and at its end the counterweight, four cast slabs on a hanger
    R, o, l = P['upperarm.L']; A = R[:, 1]; put(box('balfoot', (.30, .34, .40), o + X * .12, 'steel_rust', bev=.03), 'chest'); put(lathe('balpin', [(.07, -.22), (.09, -.20), (.09, .20), (.07, .22)], o, F, 'patina', 14), 'chest')
    for j in (-1, 1): put(box(f'bal1{j}', (.14, .035, l - .04), o + A * (l / 2) + R[:, 2] * j * .13, 'steel_rust', R=along(R), bev=.012), 'upperarm.L')
    for k in (.3, .7): put(rod(f'balbolt{k}', o + A * l * k - R[:, 2] * .16, o + A * l * k + R[:, 2] * .16, .022, 'rust', seg=6), 'upperarm.L')
    R, o, l = P['forearm.L']; A = R[:, 1]; put(lathe('balknuckle', [(.09, -.18), (.125, -.16), (.125, .16), (.09, .18)], o, R[:, 2], 'patina', 16), 'forearm.L')
    for j in (-1, 1): put(box(f'bal2{j}', (.12, .035, l - .04), o + A * (l / 2) + R[:, 2] * j * .10, 'steel_rust', R=along(R), bev=.012), 'forearm.L')
    for k in (.35, .75): put(rod(f'bal2bolt{k}', o + A * l * k - R[:, 2] * .13, o + A * l * k + R[:, 2] * .13, .020, 'rust', seg=6), 'forearm.L')
    R, o, l = P['hand.L']; A = R[:, 1]; put(rod('hanger', o - A * .04, o + A * .44, .035, 'steel', seg=8), 'hand.L')
    for i in range(4): put(box(f'slab{i}', (.40 - .02 * (i % 2), .52, .095), o + A * (.08 + .105 * i), 'steel_rust' if i % 2 else 'rust', R=along(R), bev=.022), 'hand.L')
    put(lathe('hangernut', [(.04, .44), (.07, .45), (.07, .49), (.04, .50)], o, A, 'patina', 6), 'hand.L')
    # --- portal legs: box girders with a knee, and a two-wheeled rail bogie for a foot
    for s, k in (('L', -1), ('R', 1)):
        R, o, l = P[f'thigh.{s}']; A = R[:, 1]; put(lathe(f'hipdrum{s}', [(.12, -.15), (.16, -.13), (.16, .13), (.12, .15)], o, X, 'steel', 16), f'thigh.{s}')
        put(box(f'th{s}', (.25, .23, l - .06), o + A * (l / 2 + .02), 'steel_rust', R=along(R), bev=.03, taper=.88), f'thigh.{s}')
        for h in (.16, .40): put(box(f'thband{s}{h}', (.27, .25, .035), o + A * h, 'rust', R=along(R), bev=.008, seg=1), f'thigh.{s}')
        R, o, l = P[f'shin.{s}']; A = R[:, 1]; put(lathe(f'knee{s}', [(.10, -.15), (.14, -.13), (.14, .13), (.10, .15)], o, X, 'patina', 16), f'shin.{s}')
        put(box(f'sh{s}', (.21, .20, l - .04), o + A * (l / 2 + .02), 'steel_rust', R=along(R), bev=.03, taper=1.15), f'shin.{s}')
        put(rod(f'brace{s}', o + A * .08 + R[:, 0] * -.14, o + A * (l - .04) + R[:, 0] * -.12, .022, 'rust', seg=6), f'shin.{s}')
        o = P[f'foot.{s}'][1]; fo = o + F * .02 - U * .06
        put(box(f'bogie{s}', (.20, .74, .17), fo, 'steel_rust', bev=.035), f'foot.{s}'); put(box(f'saddle{s}', (.27, .26, .13), o + U * .03, 'rust', bev=.03), f'foot.{s}')
        for j in (-1, 1):
            wc = fo + F * j * .25 - U * .01; put(lathe(f'wheel{s}{j}', [(.03, -.15), (.125, -.15), (.125, -.10), (.105, -.09), (.105, .09), (.125, .10), (.125, .15), (.03, .15)], wc, X, 'steel', 18), f'foot.{s}')
            put(lathe(f'hub{s}{j}', [(.0, -.17), (.05, -.17), (.05, .17), (.0, .17)], wc, X, 'patina', 8), f'foot.{s}')
        # the claw that used to hold it to the rail in a gale
        put(box(f'railclamp{s}', (.05, .12, .13), fo + X * k * .13 - U * .04, 'rust', bev=.012), f'foot.{s}')
    # barnacled growth where the spray reached and nobody scraped
    for n, (c, r_, bone) in enumerate(((hc + U * (hh / 2 + .13) + X * .30 + F * .30, (.24, .20, .05), 'chest'), (hc + U * (hh / 2 + .13) - X * .34 - F * .10, (.18, .26, .045), 'chest'), (hips + X * .52 + F * .16 + U * .20, (.12, .10, .06), 'pelvis'))):
        put(sdf_mesh(f'moss{n}', lambda p, c=c, r_=r_: ellipsoid(p, c, r_) + .012 * np.sin(p[:, 0] * 58 + 2 * np.sin(p[:, 1] * 43)) * np.sin(p[:, 1] * 51), c - np.array(r_) * 1.5, c + np.array(r_) * 1.5, 'moss', .016), bone)
    body_ = join(parts, 'Stevedore')
    # --- what the wrench can tear off, each its own object
    # the winch guard: a bent plate with slots over the drum (stage 1 to 2)
    g = [box('guardtop', (.94, .34, .035), wb + U * .235 - F * .02, 'steel_rust', bev=.012), box('guardback', (.94, .035, .46), wb - F * .175 - U * .0, 'steel_rust', bev=.012)]
    g += [box(f'guardslot{i}', (.10, .02, .30), wb - F * .197 + X * (-.30 + .20 * i), 'pupil', bev=.006, seg=1) for i in range(4)] + [lathe(f'guardbolt{s}{h}', [(.03, 0), (.03, .025), (.02, .035)], wb - F * .19 + X * s * .42 + U * h, -F, 'patina', 6) for s in (-1, 1) for h in (-.18, .18)]
    for x in g: rigid(x, arm, 'chest')
    guard = join(g, 'Guard')
    # the cab's sun hood and its roof (stage 2 to 3)
    v = [box('cabroof', (.74, .70, .07), cc_ + U * .31, 'steel_rust', bev=.025), box('hood', (.74, .26, .04), cc_ + F * .43 + U * .27, 'rust', R=rx(rad(-16)), bev=.012)] + [rod(f'hoodstay{s}', cc_ + X * s * .33 + F * .31 + U * .17, cc_ + X * s * .33 + F * .52 + U * .23, .012, 'steel', seg=5) for s in (-1, 1)]
    v.append(lathe('vent', [(.07, .34), (.11, .36), (.11, .40), (.05, .45), (.0, .45)], cc_, U, 'patina', 12))
    for x in v: rigid(x, arm, 'head')
    visor = join(v, 'Visor')
    # the hook block and its ramshorn hook: the last thing to come off, and the thing worth having
    R, o, l = P['weapon']; A, S, T = R[:, 1], R[:, 0], R[:, 2]
    h = [box('block', (.09, .26, .30), o + A * .17, 'steel_rust', R=along(R), bev=.03), lathe('blocksheave', [(.03, -.03), (.12, -.03), (.10, 0), (.12, .03), (.03, .03)], o + A * .14, S, 'patina', 16), rod('blockpin', o + A * .14 - S * .07, o + A * .14 + S * .07, .03, 'steel', seg=8),
         box('becket', (.05, .05, .08), o + A * .01, 'steel', R=along(R), bev=.01), lathe('swivel', [(.05, .31), (.075, .32), (.075, .37), (.045, .39), (.045, .43)], o, A, 'steel', 12)]
    for s in (-1, 1):
        # each horn: down from the shank, out, and back up to a point
        pts = [o + A * (.40 + .24 * (1 - cos(a_)) * .5 + .0) + T * s * (.19 * sin(a_)) + A * (.10 * sin(a_ * .5)) for a_ in np.linspace(0, math.pi * 1.25, 9)]
        for i in range(8): r0 = .048 - .0035 * i; h.append(rod(f'horn{s}{i}', pts[i], pts[i + 1], r0, 'steel_rust' if i < 6 else 'steel', r0 - .0035, seg=8, cap=.6))
    for x in h: rigid(x, arm, 'weapon')
    hook = join(h, 'Hook')
    return arm, P, [body_, guard, visor, hook]


W = 2 * math.pi
S = {'STANCE': 1}; s0 = STANCE
def loop(name, L, fn, **e): return Clip(name, L, fn=fn, loop=True, **e)
def still(t): return dict(s0, pu=.012 * sin(W * t), cp=-2 + 1.0 * sin(W * t), hy=6 * sin(W * t), rp=40 + 1.6 * sin(W * t + .6), ld=1.55 + .03 * sin(W * t + 1), lp=-28 + 1.5 * sin(W * t + .4))
def load(t):
    """Its old job: slew out over the water, lower, wait, hoist, slew back over the quay, lower. Nothing is on the hook."""
    a = sin(W * t); dip = max(0, sin(W * 2 * t)) ** 2
    return dict(s0, cy=52 * a, py=6 * a, hy=20 * a + 8 * sin(W * 3 * t), hp=10 + 8 * dip, cp=-4 + 2 * dip, rp=56 - 16 * dip, rd=2.0, ry=10, lp=-34 + 10 * dip, ld=1.6, pu=-.02 * dip)
def sway(t, a, s): return dict(ry=16, rd=1.95, rp=38 + 3 * cos(2 * a), wp=-90, ly=-150, lp=-28 + 4 * cos(a), ld=1.55, cp=-1, hp=5, hy=4 * cos(a))

# the poses the moves are made of
LUFF = dict(cp=-9, pp=-2, ry=6, rp=72, rd=2.05, hp=-14, pu=.03, lp=-38, ld=1.45)                     # jib right up, cab looks at the sky: something is about to come down
NOD = dict(cp=14, pp=4, ry=4, rp=14, rd=2.15, hp=14, pu=-.10, lp=-14, ld=1.6)                         # jib down and out: let go
TUG = dict(cp=-10, pp=-4, ry=2, rp=30, rd=1.45, hp=2, pu=-.04, pf=-.10, lp=-40, ld=1.35, Rf=-.30)     # leaning back against a rope that won't come
OUT = dict(cp=6, rp=2, rd=2.2, ry=0, pu=-.14, hp=8, lp=-10, ld=1.7)                                   # jib level, rope paid out along the ground
K = dict(pp=8, cp=30, hp=34, pu=-.50, Lf=.40, Rf=-.42, Rp=30, ry=24, rp=-36, rd=2.1, ly=-120, lp=-50, ld=1.5)   # down: jib head on the quay, cab hanging
CLIPS = [
    loop('idle', 3.4, still), loop('work', 12.0, load),
    Clip('walk', 1.7, fn=gait(rig, .86, .13, 0, .020, .060, -1, 4, .64, sway, False, 4, 8), loop=True, speed=.86 / .64 / 1.7),
    Clip('walk_back', 1.7, fn=gait(rig, .62, .10, 180, .018, .05, 1, 3, .64, sway), loop=True, speed=.62 / .64 / 1.7),
    Clip('walk_left', 1.7, fn=gait(rig, .56, .10, -90, .018, .04, 0, 2, .64, sway), loop=True, speed=.56 / .64 / 1.7),
    Clip('walk_right', 1.7, fn=gait(rig, .56, .10, 90, .018, .04, 0, 2, .64, sway), loop=True, speed=.56 / .64 / 1.7),
    # sees you: the cab turns first, then the house, the lamp comes on, the horn goes (impact)
    Clip('notice', 2.6, [(.45, 'io', dict(hy=0, hp=10)), (1.0, 'io', dict(cp=-6, rp=58, rd=2.0, hp=-4)), (1.25, 'back', dict(cp=4, rp=34, hp=8, pu=-.05)), (1.9, 'io', dict(cp=-3, pu=0)), (2.6, 'io', dict(S))], impact=1.25, free=2.2, reach=0),
    # drop: luffs right in and hoists (the mark appears on the quay), nods, and the hook comes down (impact). Then it has to haul it out again
    Clip('drop', 4.4, [(.30, 'io', dict(cp=3, rp=34, pu=-.04)), (1.0, 'back', dict(LUFF)), (1.30, 'io', dict(cp=-11, rp=75)), (1.48, 'in', dict(NOD)), (1.66, 'out', dict(cp=17, pu=-.13)), (2.0, 'io', dict(NOD)), (2.5, 'io', dict(TUG)), (2.9, 'io', dict(TUG, cp=-6, rd=1.55)), (3.3, 'io', dict(TUG, cp=-13, rd=1.40)), (3.7, 'back', dict(cp=-16, rp=52, rd=1.8, pu=.02)), (4.4, 'io', dict(S))],
         heaves=[.30], impact=1.48, pop=3.7, free=4.2, reach=0),
    # sweep: lays the hook out on its right, winds the house back, and slews it across the whole front. Roll through the hook or get inside it
    Clip('sweep', 3.6, [(.45, 'io', dict(OUT, cy=30, ry=20)), (1.15, 'back', dict(OUT, cy=96, py=10, ry=30, hy=-60, Rf=-.2)), (1.40, 'io', dict(cy=104)), (2.05, 'in', dict(OUT, cy=-96, py=-10, ry=-26, hy=20, cr=-4)), (2.30, 'out', dict(cy=-112)), (2.75, 'io', dict(cy=-100)), (3.6, 'io', dict(S))],
         active=[1.42, 2.12], impact=-1, heaves=[.45], free=3.3, reach=0),
    # haul: draws the jib back like an arm with a stone, and throws the hook straight out (impact). What it catches, it winds in
    Clip('haul', 3.4, [(.40, 'io', dict(cp=2, cy=16)), (1.0, 'back', dict(cp=-12, cy=44, py=8, ry=30, rp=48, rd=1.30, hp=-4, hy=-36, pf=-.08, Rf=-.34)), (1.22, 'io', dict(cy=50, rd=1.22)), (1.40, 'in', dict(cp=16, cy=-14, py=-4, ry=0, rp=16, rd=2.22, hp=10, hy=8, pf=.12, pu=-.10, Lf=.30)), (1.58, 'out', dict(cp=19)), (2.3, 'io', dict(cp=10, rd=2.0)), (2.9, 'io', dict(TUG)), (3.4, 'io', dict(S))],
         impact=1.40, heaves=[.40], free=3.2, reach=0),
    # slam: the counterweight comes over the top from behind and down in front of its feet. For whoever stands under the jib
    Clip('slam', 2.8, [(.40, 'io', dict(cp=-4, ly=-120, lp=10, ld=1.7)), (1.05, 'back', dict(cp=-12, cy=-16, ly=-40, lp=78, ld=2.0, le=.3, hp=-10, hy=-14, pu=.04, rp=52)), (1.25, 'io', dict(lp=84, cp=-14)), (1.45, 'in', dict(cp=30, cy=10, pp=8, ly=-6, lp=-34, ld=2.15, le=0, hp=20, pu=-.22, rp=30)), (1.62, 'out', dict(cp=33, pu=-.25)), (2.1, 'io', dict(cp=28, pu=-.20)), (2.8, 'io', dict(S))],
         active=[1.36, 1.47], impact=1.45, free=2.5, reach=0),
    # carousel: the house turns twice right round on its ring with the jib level and the rope paying out. Then it has to find its feet
    Clip('carousel', 5.2, [(.50, 'io', dict(OUT, cy=-40, ry=-10)), (1.0, 'back', dict(OUT, cy=-70, py=-8, hy=40)), (1.25, 'io', dict(cy=-76)), (3.45, 'lin', dict(OUT, cy=644, py=0, hy=0, cr=-5, px=.0)), (3.75, 'out', dict(cy=716, cr=3, cp=12)), (4.3, 'io', dict(cy=722, cp=16, hp=22, hy=-14, pu=-.12, rp=14)), (5.2, 'io', dict(S, cy=720))],
         active=[1.30, 3.50], impact=-1, heaves=[.50], free=5.0, plain=1),
    Clip('flinch', .7, [(.10, 'out', dict(cp=-7, cy=10, hp=-10, pf=-.04, rp=48)), (.7, 'io', dict(S))], reach=0),
    Clip('stagger', 1.3, [(.22, 'out', dict(cp=-16, hp=-18, pf=-.14, rp=62, lp=-46)), (.85, 'in', dict(K)), (1.0, 'out', dict(pu=-.54, cp=34)), (1.3, 'io', dict(pu=-.50, cp=30))], reach=0),
    loop('kneel', 2.4, lambda t: dict(K, cp=30 + 1.4 * sin(W * t), hp=34 + 2 * sin(W * t), hy=7 * sin(2 * W * t), ld=1.5 + .03 * sin(W * t))),
    # a part comes off
    Clip('unbolted', 2.3, [(0, 'lin', dict(K)), (.35, 'io', dict(cp=35, cy=-4)), (.58, 'io', dict(cp=32, cy=9)), (.82, 'io', dict(cp=36, cy=-6)), (1.04, 'io', dict(cp=33, cy=7)), (1.26, 'snap', dict(cp=-4, hp=-16, pf=-.10, cy=0, rp=-10)), (1.7, 'io', dict(cp=14, hp=12, pu=-.42)), (2.3, 'io', dict(cp=20, pu=-.38, hp=16))], pop=1.24, reach=0),
    # up again: the jib comes off the quay, the horn goes (impact), and it is quicker than before
    Clip('enrage', 2.8, [(0, 'lin', dict(K, cp=20, pu=-.38, hp=16)), (.8, 'io', dict(S, cp=8, pu=-.10, rp=20)), (1.25, 'back', dict(cp=-12, hp=-14, rp=66, rd=2.0, pu=.03, lp=-44)), (1.6, 'io', dict(cp=-14, rp=70)), (2.1, 'in', dict(cp=6, rp=36, pu=-.06)), (2.8, 'io', dict(S))], impact=1.25, reach=0),
    # the end: it tries to luff once more, the tie lets go, the jib comes down across the quay and the house follows it
    Clip('death', 4.2, [(0, 'lin', dict(K)), (.40, 'io', dict(cp=35, cy=-6)), (.80, 'io', dict(cp=31, cy=8)), (1.1, 'io', dict(cp=35, cy=-4)), (1.26, 'snap', dict(cp=0, hp=-22, cy=0, rp=20, rd=2.0)), (2.1, 'io', dict(cp=-8, hp=-16, hy=14, rp=60, pu=-.30)), (2.5, 'io', dict(rp=66, cp=-10)),
                        (3.3, 'in', dict(cp=52, pp=30, hp=60, hy=8, pu=-.70, pf=.16, rp=-40, ry=30, rd=2.2, lp=-70, ly=-110, ld=1.3, Lf=.5, Rf=-.5, Rp=36)), (3.45, 'out', dict(cp=48, hp=56)), (3.8, 'io', dict(cp=52, hp=62)), (4.2, 'io', dict(cp=51))], pop=1.24, impact=3.3, reach=0),
]
# anything else that ends it plays the same end
CLIPS.append(Clip('fall', 4.2, list(CLIPS[-1].keys), pop=1.24, impact=3.3, reach=0))


def show(c, t): p = motion.perform(rig, c, 60, 1.8); return p[min(round(t * 60), len(p) - 1)]


if __name__ == '__main__':
    reset(); arm, P, meshes = model(); print('triangles', sum(len(p.vertices) - 2 for m in meshes for p in m.data.polygons))
    if len(sys.argv) > 1:
        by = {c.name: c for c in CLIPS}; shots = []
        for s in (sys.argv[2] if len(sys.argv) > 2 else 'idle@0@25,idle@0@90,idle@0@180,idle@0@-60').split(','):
            n, t, a = s.split('@'); shots.append((f'{n} {t}', (lambda n=n, t=t: set_pose(arm, rig, P, show(by[n], float(t)))), (float(a), 8)))
        preview(sys.argv[1], shots, size=int(sys.argv[3]) if len(sys.argv) > 3 else 300, cols=min(6, len(shots)), target=(0, 0, 1.9), dist=float(sys.argv[4]) if len(sys.argv) > 4 else 11.5, samples=8)
    else:
        contact(meshes, .40); bake(arm, rig, P, CLIPS, 1.8); A = os.path.join(TEX, '..'); export(os.path.join(A, 'Characters', 'Stevedore.fbx')); write_events(os.path.join(A, 'Characters', 'StevedoreClips.json'), CLIPS)
