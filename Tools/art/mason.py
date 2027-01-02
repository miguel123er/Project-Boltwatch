"""The Mason: a stone-laying robot over three metres tall. Run: python mason.py [preview sheet.png]"""
import sys
from rig import *
import motion
from wear import shell as plate_, rivets, tear, moss, weed, cable, hug

D = dict(hip=1.28, pelvis=0.22, spine=0.30, chest=0.95, neck=0.10, head=0.42, neckf=0.22, shoulder=0.86, hipw=0.40, upper=0.78, fore=0.72, palm=0.20,
         thigh=0.58, shin=0.56, ankle=0.20, foot=0.45, ball=.27, heel=.24, grip2=0.55, weapon=1.35)
STANCE = dict(pu=-0.10, pp=4, cp=10, cy=8, hp=4, Lr=-.10, Lf=.22, Ly=-10, Rr=.12, Rf=-.25, Ry=16,
              ry=42, rp=-48, rd=1.25, wy=10, wp=24, ly=-48, lp=-52, ld=1.25)
rig = Rig(D, STANCE)
REST = dict({k: 0.0 for k in PARAMS}, ry=62, rp=-38, rd=1.5, wy=0, wp=0, ly=-62, lp=-38, ld=1.5)



W2 = 2 * math.pi
def years(P, put, shell, prof, chest, hips, hb):
    """What holds it together and what the years did to it. Only for the eye: movements, size and where it can be hit stay as they are."""
    X, F, U = np.eye(3); sq = (1, .78); c = chest + F * .02; bod = hug(prof); sides = lambda o, bone: [put(x, bone) for x in (o if isinstance(o, list) else [o])]; g = np.random.default_rng(7)
    on = lambda a, h, k=0.0: c + X * sin(rad(a)) * (bod(h) + k) + F * cos(rad(a)) * (bod(h) + k) * .78 + U * h; out = lambda a: unit(X * sin(rad(a)) * .78 + F * cos(rad(a)))
    bolt = lambda n, at, d, r=.032, m='steel': lathe(n, [(r, -.01), (r, r * .6), (r * .7, r * .95)], at, d, m, 6)
    # the shell: seams with straps and rivets, a burst flank with pipes and a piston behind it, plates that mended older holes
    for a in (-128, 128, -62): sides(plate_(f'seam{a}', c, bod, a - 2.6, a + 2.6, .10, .80, .014, 'steel_rust', sq, nu=1, nv=14), 'chest'); sides(rivets(f'sr{a}', c, lambda h: bod(h) + .012, [(a, h) for h in np.linspace(.15, .76, 9)], 'steel', .020, sq), 'chest')
    for h, r in ((.02, .555), (.84, .735)): sides(rivets(f'bn{h}', c, r, [(a, h) for a in range(0, 360, 15) if h > .5 or abs((a + 180) % 360 - 180) > 30], 'steel', .020, sq), 'chest')
    a = 62; tear(shell, on(a, .47), (.165, .175), 17, cell=.046, curl=.055, thick=.024, out=out(a)); sides(lathe('inside', [(.10, .04), (.44, .08), (.64, .38), (.66, .62), (.58, .82), (.10, .90)], c, U, 'pupil', 32, squash=sq), 'chest')
    d = out(a); t = unit(np.cross(U, d)); q = on(a, .47) - d * .10
    for i, (x, r, m) in enumerate(((-.115, .030, 'core'), (-.03, .046, 'steel'), (.065, .026, 'patina'), (.125, .034, 'core'))): sides(rod(f'duct{i}', q + t * x - U * .27 - d * .03, q + t * x * .9 + U * .27 - d * .03, r, m, seg=12), 'chest')
    sides([lathe('collar1', [(.045, -.03), (.066, -.025), (.066, .025), (.045, .03)], q - t * .03 - d * .03 + U * .05, U, 'patina', 16), lathe('collar2', [(.03, -.02), (.050, -.015), (.050, .015), (.03, .02)], q - t * .115 - d * .03 - U * .08, U, 'steel_rust', 14)], 'chest')
    for i, (x, h, far, low) in enumerate(((-.07, .10, .10, .16), (.02, .05, .15, .11), (.09, .12, .09, .22))): p = q + t * x + U * h; sides(cable(f'wire{i}', [p, p + d * .11 + U * .02, p + d * (.10 + far) + t * .02 * (i - 1) - U * low], .012, ('pupil', 'rag', 'leather')[i], seg=6), 'chest')
    for a0, a1, h0, h1, m in ((-112, -78, .50, .74, 'steel_rust'), (140, 168, .18, .40, 'rust'), (-50, -32, .855, .965, 'steel_rust')): sides(plate_(f'mend{a0}', c, bod, a0, a1, h0, h1, .016, m, sq), 'chest'); sides(rivets(f'mr{a0}', c, lambda h: bod(h) + .016, [(a_, h) for a_ in (a0 + 4, (a0 + a1) / 2, a1 - 4) for h in (h0 + .03, h1 - .03)], 'steel', .018, sq), 'chest')
    for i in range(4): sides(plate_(f'slot{i}', c, bod, -104, -74, .165 + .055 * i, .192 + .055 * i, .008, 'pupil', sq, bev=0), 'chest'); sides(plate_(f'lip{i}', c, bod, -105, -73, .190 + .055 * i, .203 + .055 * i, .030, 'steel', sq), 'chest')
    # the city's number plate under the chest, and a pressure gauge on a pipe that comes over the shoulder from the boiler
    sides(plate_('number', c, bod, -17, 17, .025, .105, .020, 'patina', sq), 'chest'); sides(plate_('number2', c, bod, -15, 15, .036, .094, .024, 'label', sq), 'chest')
    ga = on(-33, .80, .05); gd = unit(out(-33) + U * .25); sides([lathe('gauge', [(.055, -.03), (.088, -.02), (.088, .03), (.077, .044), (.073, .026)], ga, gd, 'patina', 24), lathe('dial', [(.074, .018), (.072, .035), (.01, .036)], ga, gd, 'label', 24), box('needle', (.010, .006, .060), ga + gd * .040 + U * .016 + X * .012, 'pupil', body(0, 0, 38), bev=0)], 'chest')
    sides(cable('steam', [chest - F * .42 - X * .20 + U * .86, chest - F * .24 - X * .30 + U * 1.06, chest + F * .10 - X * .33 + U * 1.07, ga - gd * .03 + U * .02], .030, 'patina', n=8, seg=10), 'chest'); sides([lathe(f'un{i}', [(.030, -.03), (.046, -.025), (.046, .025), (.030, .03)], p, e, 'steel', 6) for i, (p, e) in enumerate(((chest - F * .24 - X * .30 + U * 1.06, F), (chest + F * .10 - X * .33 + U * 1.07, F)))], 'chest')
    # the boiler: hoops with rivets, a fire door with a bar, a safety valve with its lever
    bo = chest - F * .50 + U * .50; bs = np.array([1.05, .72, 1.12]) * .42
    for h in (-.24, 0, .24): k = math.sqrt(1 - (h / bs[2]) ** 2); sides(lathe(f'hoop{h}', [(bs[0] * k - .02, -.034), (bs[0] * k + .016, -.030), (bs[0] * k + .016, .030), (bs[0] * k - .02, .034)], bo + U * h, U, 'steel', 36, squash=(1, .72 / 1.05)), 'chest'); sides(rivets(f'hr{h}', bo, bs[0] * k + .014, [(a_, h) for a_ in range(95, 270, 15)], 'rust', .018, (1, .72 / 1.05)), 'chest')
    fd = bo - F * .318 - U * .12; sides([box('door', (.26, .05, .17), fd, 'steel_rust', bev=.03), box('grate', (.20, .02, .11), fd - F * .022, 'pupil', bev=.01)] + [box(f'bar{i}', (.014, .03, .11), fd - F * .030 + X * (-.07 + .035 * i), 'rust', bev=.004) for i in range(5)] + [rod('latch', fd - F * .034 + X * .115 + U * .055, fd - F * .034 + X * .175 - U * .02, .013, 'steel', seg=8), bolt('pivot', fd - F * .022 + X * .115 + U * .055, -F, .022), box('catch', (.045, .10, .05), fd + F * .010 + X * .175 - U * .02, 'steel', bev=.01)] + [ball(f'hg{s}', fd - X * .135 + U * .055 * s, .024, 'steel', squash=(1, 1, 1.6), seg=10) for s in (-1, 1)], 'chest')
    sv = bo + U * .46 + F * .02; sides([rod('valve', sv - U * .06, sv + U * .10, .045, 'patina', seg=14), lathe('vcap', [(.03, .09), (.065, .10), (.060, .14), (.02, .17)], sv, U, 'patina', 16), rod('lever', sv + U * .15 - X * .03, sv + U * .11 + X * .24, .014, 'steel', seg=8), ball('weight', sv + U * .10 + X * .24, .042, 'rust', seg=12)], 'chest')
    # the chimneys: crowned, sooty at the mouth, tied together. Something once nested in the left one
    for s in (-1, 1): b = chest - F * .55 + X * .26 * s; sides([lathe(f'ch{s}{h}', [(.07, 0), (.094, .005), (.094, .035), (.07, .04)], b + U * h, U, 'steel_rust', 18) for h in (.72, .98)] + [lathe(f'crown{s}', [(.066, 1.40), (.118, 1.41), (.122, 1.435), (.066, 1.445)], b, U, 'pupil', 18)], 'chest')
    sides(rod('tie', chest - F * .55 - X * .26 + U * 1.0, chest - F * .55 + X * .26 + U * 1.0, .018, 'rust', seg=8), 'chest'); n0 = chest - F * .55 - X * .26 + U * 1.455
    for i in range(26): a_ = g.uniform(0, 360); r = g.uniform(.075, .125); sides(rod(f'twig{i}', n0 + aim(a_, 0) * r + U * g.uniform(-.01, .05), n0 + aim(a_ + g.uniform(50, 110), 0) * g.uniform(.085, .15) + U * g.uniform(.0, .07), .008, 'oak' if i % 3 else 'leather', .004, seg=5), 'chest')
    # green where water stands: shoulders, boiler, hat
    sides(moss('ms0', bo + U * .44 - X * .16 - F * .04, (.20, .15, .05), .022), 'chest'); sides(moss('ms1', chest + U * 1.03 + X * .30 - F * .08, (.20, .17, .05), .022), 'chest'); sides(weed('wd0', chest + U * 1.06 + X * .30 - F * .10, 12, .24, 2), 'chest'); sides(weed('wd1', bo + U * .47 - X * .20, 9, .18, 5), 'chest')
    for i, (x, l) in enumerate(((.30, .34), (.20, .46), (.38, .26))): p = chest + U * 1.02 - F * .27 + X * x; sides(cable(f'root{i}', [p, p - F * .10 - U * .04, p - F * .15 - U * l * .6 + X * .03, p - F * .13 - U * l], .011, 'moss', seg=6), 'chest'); sides([ball(f'leaf{i}{j}', p - F * .155 - U * l * (.25 + .18 * j) + X * (.03 * (-1) ** j), .030, 'moss', squash=(1, .25, .7), seg=8) for j in range(4)], 'chest')
    # the head: bolted brows, a cheek plate, a crack in the dome, grass behind the crest, ear valves
    for s in (-1, 1):
        e = hb + X * .125 * s + F * .265 + U * .15; sides([bolt(f'eb{s}{i}', e + (X * cos(W2 * i / 6) + U * sin(W2 * i / 6)) * .077 + F * .048, F, .011, 'patina') for i in range(6)], 'head'); sides([lathe(f'ear{s}', [(.05, -.02), (.085, .0), (.085, .035), (.05, .055)], hb + X * s * .275 + U * .10, X * s, 'patina', 16), bolt(f'earb{s}', hb + X * s * .325 + U * .10, X * s, .034)], 'head')
    dm = hug([(.285, .02), (.30, .14), (.285, .25), (.22, .35), (.11, .41)]); sides(plate_('scar', hb, dm, 100, 150, .235, .345, .010, 'steel_rust', (1, 1.05)), 'head'); sides(rivets('scr', hb, lambda h: dm(h) + .010, [(a_, h) for a_ in (106, 125, 144) for h in (.25, .33)], 'steel', .012, (1, 1.05)), 'head'); sides(rivets('br', hb, .345, [(a_, .228) for a_ in range(0, 360, 24)], 'steel', .013, (1, 1.06)), 'head')
    sides(box('chin', (.24, .09, .05), hb + F * .245 - U * .055, 'steel_rust', bev=.02), 'head'); sides(moss('ms2', hb + U * .385 - F * .11 + X * .08, (.11, .12, .032), .018), 'head'); sides(weed('wd2', hb + U * .40 - F * .12 + X * .09, 8, .16, 11, (.2, -.3, 0)), 'head')
    # hips: a tool belt with a plumb bob, chisels and a ring of keys
    for s in (-1, 1): sides([bolt(f'hb{s}{i}', hips + X * s * .435 + F * (.16 - .16 * i) + U * .02, X * s, .034) for i in range(3)], 'pelvis')
    b0 = hips - X * .47 - F * .10 + U * .20; sides([box('loop', (.05, .30, .09), b0 + X * .02, 'leather', bev=.015)] + [rod(f'chisel{i}', b0 - X * .035 + F * (-.10 + .09 * i) + U * .09, b0 - X * .035 + F * (-.10 + .09 * i) - U * (.24 + .03 * i), .020, 'steel' if i % 2 else 'rust', .014, seg=8) for i in range(3)], 'pelvis')
    b1 = hips + X * .485 - F * .12 + U * .20; sides([box('hook', (.06, .05, .08), b1 - X * .02, 'steel', bev=.015), cable('line', [b1, b1 + X * .02 - U * .10, b1 + X * .02 - U * .26], .008, 'rag', seg=6), lathe('bob', [(.012, .03), (.042, .01), (.045, -.03), (.008, -.13)], b1 + X * .02 - U * .28, U, 'patina', 14)], 'pelvis'); sides([plate_(f'skirt{a_}', hips, .46, a_ - 17, a_ + 17, -.16, .12, .030, 'enamel', (1, .78)) for a_ in (180, 142, 218)], 'pelvis')
    for s, k in (('L', -1), ('R', 1)):
        # shoulders: a strap over the ball with rivets, a bolt ring; upper arms: a ram beside the bone and a hose
        R, o, l = P[f'upperarm.{s}']; A = R[:, 1]; ra = unit(U - A * (U @ A)); rb = np.cross(A, ra)
        arcs = [o + (ra * cos(t_) - A * sin(t_)) * .338 for t_ in np.linspace(-.25, 1.45, 9)]
        for i, (p, p1) in enumerate(zip(arcs, arcs[1:])): e = unit(p1 - p); n_ = unit((p + p1) / 2 - o); sides(box(f'strap{s}{i}', (.11, np.linalg.norm(p1 - p) + .01, .022), (p + p1) / 2, 'steel_rust', np.column_stack([np.cross(e, n_), e, n_]), .006), f'upperarm.{s}'); i % 2 == 0 and sides([lathe(f'sv{s}{i}{j}', [(.016, 0), (.016, .010), (.008, .016)], (p + p1) / 2 + n_ * .010 + np.cross(e, n_) * .036 * j, n_, 'steel', 8) for j in (-1, 1)], f'upperarm.{s}')
        sides([rod(f'ram{s}', o + A * .22 - ra * .16 + rb * .05, o + A * .50 - ra * .16 + rb * .05, .050, 'steel_rust', seg=14), rod(f'rod{s}', o + A * .48 - ra * .16 + rb * .05, o + A * (l - .02) - ra * .13 + rb * .05, .026, 'steel', seg=10), lathe(f'gl{s}', [(.03, 0), (.060, .005), (.060, .035), (.03, .04)], o + A * .48 - ra * .16 + rb * .05, A, 'patina', 14)], f'upperarm.{s}')
        sides(cable(f'hose{s}', [o + A * .30 + ra * .13 - rb * .10, o + A * .44 + ra * .20 - rb * .09, o + A * .62 + ra * .19 - rb * .07, o + A * (l - .01) + ra * .14 - rb * .04], .026, 'pupil', n=8, seg=8), f'upperarm.{s}')
        # forearms: seams, bands, a hatch held by two turned screws
        R, o, l = P[f'forearm.{s}']; A = R[:, 1]; fa = hug([(.20, .12), (.245, .30), (.235, .52), (.19, .64)]); M = [unit(R[:, 0]), unit(R[:, 2])]; fd_ = lambda t_: M[0] * cos(t_) + M[1] * sin(t_)
        sides([lathe(f'fb{s}', [(.225, .275), (.262, .28), (.262, .325), (.225, .33)], o, A, 'steel_rust', 28)] + [lathe(f'fr{s}{i}', [(.018, 0), (.018, .010), (.009, .017)], o + A * .302 + fd_(W2 * i / 10) * .260, fd_(W2 * i / 10), 'steel', 8) for i in range(10)] + [lathe(f'er{s}', [(.06, .165), (.095, .17), (.095, .20), (.05, .215)], o, R[:, 0] * k, 'patina', 18), bolt(f'eb{s}', o + R[:, 0] * k * .205, R[:, 0] * k, .050), lathe(f'eq{s}', [(.06, .165), (.095, .17), (.095, .20), (.05, .215)], o, -R[:, 0] * k, 'patina', 18)], f'forearm.{s}')
        # legs: hip pins, rams, knee plates with a bolt, shins with a seam and a skirt of bolts, mud and moss on the boots
        R, o, l = P[f'thigh.{s}']; A = R[:, 1]; sides([bolt(f'hp{s}', o + X * k * .215, X * k, .080), lathe(f'tb{s}', [(.22, .30), (.268, .305), (.268, .345), (.22, .35)], o, A, 'patina', 26), rod(f'tram{s}', o + A * .10 - F * .25, o + A * .34 - F * .27, .048, 'steel_rust', seg=12), rod(f'trod{s}', o + A * .33 - F * .27, o + A * .54 - F * .20, .025, 'steel', seg=10)], f'thigh.{s}')
        R, o, l = P[f'shin.{s}']; A = R[:, 1]; kp = o + F * .17; sd_ = lambda t_, N=(unit(R[:, 0]), unit(R[:, 2])): N[0] * cos(t_) + N[1] * sin(t_); sides([box(f'cap{s}', (.25, .07, .27), kp + U * .01, 'enamel', bev=.035), bolt(f'kb{s}', kp + F * .035, F, .052)] + [bolt(f'kc{s}{i}', kp + F * .034 + X * .085 * a_ + U * .095 * b_, F, .018) for i, (a_, b_) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))], f'shin.{s}')
        sides([lathe(f'sb{s}', [(.25, .44), (.288, .445), (.288, .49), (.25, .495)], o, A, 'steel_rust', 26)] + [lathe(f'sn{s}{i}', [(.018, 0), (.018, .010), (.009, .017)], o + A * .467 + sd_(W2 * i / 10) * .286, sd_(W2 * i / 10), 'steel', 8) for i in range(10)] + [lathe(f'an{s}{i}', [(.10, 0), (.165, .018), (.10, .036)], o + A * (.535 + .036 * i), A, 'pupil', 18) for i in range(2)], f'shin.{s}')
        o = P[f'foot.{s}'][1]; sides([bolt(f'tn{s}{i}', o + F * .545 - U * .12 + X * (-.15 + .10 * i), F, .020) for i in range(4)] + [box(f'sole{s}', (.54, .80, .05), o + F * .10 - U * .205 + U * .025, 'pupil', bev=.012), box(f'gus{s}', (.05, .30, .09), o + F * .26 + U * .025, 'steel_rust', body(0, 14, 0), .015)], f'foot.{s}'); sides(moss(f'mf{s}', o + F * (.02 if k > 0 else .30) + X * k * .17 - U * .005, (.10, .14, .030), .02), f'foot.{s}')
    # four fingers and a thumb round the shaft of the rammer
    R, o, l = P['weapon']; W = R[:, 1]; hR = P['hand.R'][0]; into = -unit(hR[:, 1] - W * (hR[:, 1] @ W)); sd = np.cross(W, into)
    for i in range(4):
        q = o + W * (-.125 + .083 * i); ring = [q + (into * cos(rad(a_)) + sd * sin(rad(a_))) * .112 for a_ in (28, 82, 140, 200, 262)]; sides([rod(f'fg{i}{j}', p, p1, .043, 'steel' if j != 1 else 'steel_rust', seg=10) for j, (p, p1) in enumerate(zip(ring, ring[1:]))] + [ball(f'kn{i}', ring[1], .050, 'patina', seg=10)], 'weapon')
    sides([rod('thumb', o + into * .13 - sd * .05 + W * .02, o - sd * .125 + W * .06 - into * .02, .046, 'steel', seg=10), rod('thumb2', o - sd * .125 + W * .06 - into * .02, o - into * .10 - sd * .05 + W * .08, .040, 'steel', seg=10)], 'weapon'); sides([lathe(f'wrap{i}', [(.060, 0), (.073, .006), (.073, .040), (.060, .046)], o + W * (.55 + .052 * i), W, 'leather', 12) for i in range(5)] + [lathe('ferrule', [(.060, 0), (.105, .01), (.105, .09), (.060, .10)], o + W * .97, W, 'patina', 18)], 'weapon')
    # the trowel: a rib along its back, a bitten edge, old mortar
    R, o, l = P['hand.L']; H = np.column_stack([R[:, 2], R[:, 1], R[:, 0]]); t0 = o + R[:, 1] * .45
    for s in (-1, 1): sides([box(f'rib{s}', (.07, .58, .05), t0 + R[:, 0] * s * .06, 'steel', H, .02)] + [bolt(f'tr{s}{i}', t0 + R[:, 0] * s * .084 + R[:, 1] * (-.20 + .20 * i), R[:, 0] * s, .022, 'patina') for i in range(3)], 'hand.L')
    for i, (x, y, r) in enumerate(((.17, .16, .10), (-.19, -.06, .08), (-.12, .24, .07))): p = t0 + R[:, 2] * x + R[:, 1] * y + R[:, 0] * .045; sides(sdf_mesh(f'mortar{i}', lambda q, p=p, r=r: np.linalg.norm((q - p) @ H / [r, r, r * .45], axis=1) * r * .45 - r * .45 + .007 * np.sin(q @ [70, 51, 63]) * np.sin(q @ [-41, 66, 38]), p - r * 1.3, p + r * 1.3, 'limestone_plain', .016), 'hand.L')


def model():
    arm, P = build_armature(rig, REST); parts = []
    def put(o, bone): rigid(o, arm, bone); parts.append(o); return o
    def at(b, k=0.0, off=(0, 0, 0)):      # point along a bone plus an offset in the bone's own axes
        R, o, l = P[b]; return o + R[:, 1] * l * k + R @ np.array(off, float)
    X, F, U = np.eye(3)
    hips, chest = P['pelvis'][1], P['chest'][1]
    # Pelvis and waist
    put(box('hip', (.86, .62, .34), hips + U * .02, 'steel', bev=.10), 'pelvis')
    put(lathe('belt', [(.30, -.03), (.44, 0), (.46, .06), (.44, .12), (.30, .15)], hips + U * .17, U, 'patina', squash=(1, .78)), 'pelvis')
    for i in range(4): put(lathe(f'bellow{i}', [(.24, 0), (.33 + .02 * i, .035), (.24, .07)], P['spine'][1] + U * (.07 * i + .01), U, 'steel', squash=(1, .8)), 'spine')
    # Body: a rounded 1950s enamel shell, like an old refrigerator with shoulders
    prof = [(.30, -.06), (.50, .0), (.62, .14), (.72, .38), (.76, .62), (.70, .84), (.52, .99), (.28, 1.05)]
    shell = lathe('shell', prof, chest + F * .02, U, 'enamel', seg=40, squash=(1, .78)); put(shell, 'chest')
    for h, r in ((.02, .535), (.84, .715)): put(lathe(f'band{h}', [(r - .03, -.035), (r + .02, -.02), (r + .02, .02), (r - .03, .035)], chest + F * .02 + U * h, U, 'patina', seg=40, squash=(1, .78)), 'chest')
    # Chest opening: dark recess, valves and frame. The plate covers it until it is unbolted.
    put(box('recess', (.66, .10, .56), chest + F * .53 + U * .46, 'steel', bev=.04), 'chest')
    put(box('frame_t', (.80, .16, .07), chest + F * .55 + U * .78, 'patina', bev=.025), 'chest'); put(box('frame_b', (.80, .16, .07), chest + F * .55 + U * .14, 'patina', bev=.025), 'chest')
    for s in (-1, 1): put(box(f'frame{s}', (.07, .16, .62), chest + F * .55 + U * .46 + X * .38 * s, 'patina', bev=.025), 'chest')
    for i in range(3):
        c = chest + F * .585 + U * .29 + X * .19 * (i - 1)
        put(rod(f'valve{i}', c, c + U * (.34 if i == 1 else .28), .062, 'core', seg=14, cap=.9), 'chest'); put(rod(f'socket{i}', c - U * .06, c + U * .03, .08, 'steel', seg=14), 'chest')
    # Chimney stacks and rear boiler
    put(ball('boiler', chest - F * .50 + U * .50, .42, 'steel_rust', squash=(1.05, .72, 1.12)), 'chest')
    for s in (-1, 1):
        b = chest - F * .55 + X * .26 * s
        put(rod(f'pipe{s}', b + U * .55, b + U * 1.28, .075, 'patina'), 'chest'); put(lathe(f'cap{s}', [(.06, 0), (.11, .03), (.11, .07), (.05, .16)], b + U * 1.26, U, 'patina', seg=18), 'chest')
    # Head: a low dome with two round lamps and a mouth like a radio grille
    hb = P['head'][1]
    put(rod('neck', P['neck'][1] - U * .12, P['neck'][1] + U * .16, .17, 'steel'), 'neck')
    put(lathe('dome', [(.20, -.02), (.285, .02), (.30, .14), (.285, .25), (.22, .35), (.11, .41), (.02, .425)], hb, U, 'enamel', seg=32, squash=(1, 1.05)), 'head')
    put(lathe('brim', [(.27, -.02), (.365, -.01), (.365, .03), (.27, .055)], hb + U * .195, U, 'patina', seg=32, squash=(1, 1.06)), 'head')
    put(box('crest', (.05, .46, .10), hb + U * .40, 'patina', bev=.02), 'head')
    for s in (-1, 1):
        e = hb + X * .125 * s + F * .265 + U * .15
        put(lathe(f'rim{s}', [(.045, 0), (.088, .0), (.088, .05), (.066, .065)], e, F, 'steel', seg=20), 'head'); put(ball(f'eye{s}', e + F * .035, .064, 'eye', seg=16), 'head')
    for i in range(3): put(box(f'grille{i}', (.17, .04, .018), hb + F * (.305 - .006 * i) + U * (.055 - .034 * i), 'steel', bev=.006), 'head')
    # Arms
    for s, k in (('L', -1), ('R', 1)):
        R, o, l = P[f'upperarm.{s}']; A = R[:, 1]
        put(ball(f'shoulder{s}', o, .33, 'enamel', squash=(1, 1, 1)), f'upperarm.{s}')
        put(lathe(f'ring{s}', [(.20, 0), (.345, .01), (.345, .07), (.20, .08)], o + A * .10, A, 'patina', seg=28), f'upperarm.{s}')
        cap = o + X * k * .30 + U * .03; put(lathe(f'bolt{s}', [(.11, 0), (.11, .06), (.085, .085)], cap, X * k, 'steel', seg=6), f'upperarm.{s}')
        put(rod(f'upper{s}', o + A * .2, o + A * l, .15, 'steel', .13), f'upperarm.{s}')
        R, o, l = P[f'forearm.{s}']; A = R[:, 1]
        put(ball(f'elbow{s}', o, .175, 'steel'), f'forearm.{s}')
        put(lathe(f'fore{s}', [(.13, .08), (.20, .12), (.245, .30), (.235, .52), (.19, .64), (.12, .68)], o, A, 'enamel', seg=28), f'forearm.{s}')
        put(lathe(f'cuff{s}', [(.17, 0), (.225, .01), (.225, .07), (.17, .08)], o + A * .58, A, 'patina', seg=28), f'forearm.{s}')
        R, o, l = P[f'hand.{s}']
        if s == 'R':
            put(ball('fist', o + R[:, 1] * .10, .155, 'steel', squash=(1, 1, .95)), 'hand.R')
        else:                              # left hand: a broad setting trowel
            H = np.column_stack([R[:, 2], R[:, 1], R[:, 0]]); put(box('wrist', (.20, .22, .20), o + R[:, 1] * .08, 'steel', H, .05), 'hand.L')
            put(box('trowel', (.62, .66, .09), o + R[:, 1] * .45, 'steel_rust', H, .04), 'hand.L')
    # Legs
    for s, k in (('L', -1), ('R', 1)):
        R, o, l = P[f'thigh.{s}']; A = R[:, 1]; put(ball(f'hipj{s}', o, .24, 'steel'), f'thigh.{s}')
        put(lathe(f'thighs{s}', [(.16, .05), (.24, .10), (.25, .34), (.19, .50), (.12, .54)], o, A, 'enamel', seg=24), f'thigh.{s}')
        R, o, l = P[f'shin.{s}']; A = R[:, 1]; put(ball(f'knee{s}', o + F * .03, .18, 'patina'), f'shin.{s}')
        put(lathe(f'shins{s}', [(.13, .06), (.19, .12), (.25, .34), (.27, .48), (.18, .54)], o, A, 'enamel', seg=24), f'shin.{s}')
        o = P[f'foot.{s}'][1]; put(box(f'foot{s}', (.50, .74, .20), o + F * .10 - U * .10, 'steel_rust', bev=.07, taper=1.06), f'foot.{s}')
        put(box(f'toe{s}', (.44, .16, .12), o + F * .46 - U * .13, 'patina', bev=.045), f'foot.{s}')
    # Rammer: an oak-dark shaft with a block of city limestone on the end
    R, o, l = P['weapon']; W = R[:, 1]
    put(rod('shaft', o - W * .55, o + W * 1.10, .062, 'steel_rust'), 'weapon'); put(rod('butt', o - W * .62, o - W * .50, .085, 'patina'), 'weapon')
    H = np.column_stack([R[:, 0], R[:, 2], W]); c = o + W * 1.35
    g = np.random.default_rng(31); bites = [(np.array([a * .31, b * .31, d * .28]) + g.normal(0, .02, 3), g.uniform(.05, .12)) for a, b, d in ((1, 1, 1), (-1, 1, 1), (1, -1, 1), (-1, -1, 1), (1, 1, -1), (-1, .2, 1), (1, -.3, 1), (.1, 1, 1), (-.3, -1, 1), (1, 1, .1), (-1, -1, -.2), (-1, 1, -.4))]
    def stone(p):
        q = (p - c) @ H; e = np.abs(q) - [.275, .275, .245]; d = np.linalg.norm(np.maximum(e, 0), axis=1) + np.minimum(e.max(1), 0) - .035 + .006 * np.sin(q[:, 0] * 31 + 3 * np.sin(q[:, 1] * 17)) * np.sin(q[:, 2] * 27 + q[:, 1] * 23)
        for m, r in bites: d = np.maximum(d, r - np.linalg.norm(q - m, axis=1) + .012 * np.sin(q @ [71, 53, 64]))
        return d
    put(sdf_mesh('head', stone, c - .58, c + .58, 'limestone_plain', .028), 'weapon')      # a paving block that has struck ten thousand others: no corner is whole
    for k in (-.15, .15): put(box(f'strap{k}', (.66, .66, .07), c + W * k, 'patina', H, .02), 'weapon')
    years(P, put, shell, prof, chest, hips, hb)
    body_ = join(parts, 'Mason')
    # The chest plate is its own object so the wrench can pull it off
    plate = [box('plate', (.74, .09, .60), chest + F * .66 + U * .46, 'enamel', bev=.05)]
    for i, s in enumerate((-1, 1)):
        for h in (.24, .68): plate.append(lathe(f'pb{i}{h}', [(.055, 0), (.055, .035), (.04, .05)], chest + F * .70 + U * h + X * .30 * s, F, 'steel', seg=6))
    for o in plate: rigid(o, arm, 'chest')
    plate = join(plate, 'ChestPlate')
    me = bpy.data.meshes.new('Emblem'); q = [(-.17, .712, .27), (.17, .712, .27), (.17, .712, .64), (-.17, .712, .64)]
    me.from_pydata([tuple(ROT @ (chest + np.array(v))) for v in q], [], [(3, 2, 1, 0)]); uv = me.uv_layers.new(name='UVMap')
    for i, c in enumerate([(1, 1), (0, 1), (0, 0), (1, 0)]): uv.data[i].uv = c
    em = bpy.data.objects.new('Emblem', me); bpy.context.collection.objects.link(em); me.materials.append(material('emblem')); rigid(em, arm, 'chest')
    return arm, P


def breathe(t):
    a = 2 * math.pi * t; s = STANCE
    return dict(pu=s['pu'] + .015 * sin(a), cp=s['cp'] + 1.5 * sin(a + .5), hy=6 * sin(a), wp=s['wp'] + 2 * sin(a + 1), rp=s['rp'] + 1.2 * sin(a + .8), lp=s['lp'] + 1.5 * sin(a + .4))


def work(t):
    """Its old job: lifts the rammer and tamps a paving stone, over and over."""
    k = t; lift = EASE['io'](min(k / .45, 1)) if k < .5 else 1 - EASE['in'](min((k - .5) / .12, 1))
    bounce = .05 * max(0, sin((k - .62) * 20)) * math.exp(-(k - .62) * 12) if k > .62 else 0
    return dict(cp=34 - 14 * lift, pp=16 - 6 * lift, pu=-.22 + .10 * lift, hp=38, hy=0, cy=0, ry=14, rp=-22 + 30 * lift + 40 * bounce, rd=1.32, wy=0, wp=-84, ly=-30, lp=-62, ld=1.2, lg=1, Lr=-.15, Rr=.15, Rf=-.1, Lf=.1)


S = {'STANCE': 1}
CLIPS = [
    Clip('idle', 2.4, fn=breathe, loop=True),
    Clip('work', 2.4, fn=work, loop=True, hits=[1.49]),
    Clip('walk', 1.20, fn=gait(rig, 1.15, .20, 0, .045, .085, 4, 9, .62, None, False, 13, 20), loop=True, speed=1.15 / .62 / 1.20),
    Clip('walk_back', 1.30, fn=gait(rig, .95, .18, 180, .03, .07, 3, 5, .62), loop=True, speed=.95 / .62 / 1.30),
    Clip('walk_left', 1.20, fn=gait(rig, .75, .16, -90, .03, .05, 3, 4, .62), loop=True, speed=.75 / .62 / 1.20),
    Clip('walk_right', 1.20, fn=gait(rig, .75, .16, 90, .03, .05, 3, 4, .62), loop=True, speed=.75 / .62 / 1.20),
    Clip('notice', 1.7, [(.0, 'io', dict(work(0))), (.55, 'io', dict(hp=-4, hy=0)), (1.0, 'back', dict(S, cp=-8, hp=-10, rp=-20, ry=55, wp=60, lp=-20)), (1.7, 'io', dict(S))]),
    # Slam: both hands, long overhead wind-up, rammer stays in the floor afterwards
    Clip('slam', 2.9, [(.55, 'io', dict(cp=-14, cy=16, pp=-6, pu=-.02, ry=24, rp=60, rd=1.20, wy=14, wp=92, lg=1, hp=-6, Rf=-.45)), (1.05, 'io', dict(cp=-22, pu=.02, rp=70, wp=124, rd=1.12)),
                       (1.28, 'in', dict(cp=44, cy=0, pp=24, pu=-.34, pf=.25, ry=2, rp=-42, rd=1.45, wy=0, wp=-23, hp=18, Lf=.75)), (1.40, 'out', dict(cp=47, pu=-.37)),
                       (2.10, 'io', dict(cp=44, pu=-.34, rp=-42, wp=-23, lg=1, pf=.25, wy=0, ry=2)), (2.9, 'io', dict(S))], active=[1.18, 1.34], impact=1.28, move=[1.0, 1.3, 1.1], free=2.65),
    # Sweep: coils to its right, then clears the floor in front at waist height
    Clip('sweep', 2.15, [(.50, 'io', dict(cy=62, py=28, cp=14, ry=100, rp=-30, rd=1.35, wy=135, wp=-8, lg=0, ly=-10, lp=-25, hy=10, pu=-.16)), (.78, 'io', dict(cy=70, ry=108, wy=150)),
                         (1.06, 'in', dict(cy=-30, py=-12, cp=18, ry=-12, rp=-36, rd=1.45, wy=-8, wp=-16, ly=-85, lp=-30, pu=-.24, Rf=.35, Rr=.2)), (1.24, 'out', dict(cy=-62, py=-24, ry=-62, wy=-100, wp=-12)),
                         (1.55, 'io', dict(cy=-60, ry=-60, wy=-98)), (2.15, 'io', dict(S))], active=[.90, 1.17], impact=-1, move=[.78, 1.1, .7], free=1.95),
    # Backhand follows the sweep when you stay close
    Clip('backhand', 1.75, [(0, 'lin', dict(cy=-60, py=-24, ry=-60, rp=-36, rd=1.45, wy=-98, wp=-12, cp=18, pu=-.24, Rf=.35, Rr=.2, ly=-85, lp=-30)), (.45, 'io', dict(cy=-72, ry=-72, wy=-122, rp=-28, wp=-2)),
                            (.70, 'in', dict(cy=24, py=14, ry=34, rp=-34, wy=28, wp=-15)), (.86, 'out', dict(cy=52, ry=80, wy=102, rp=-34, wp=-10)), (1.15, 'io', dict(cy=50, ry=78, wy=100)), (1.75, 'io', dict(S))],
         active=[.55, .80], impact=-1, move=[.45, .75, .6], free=1.55),
    # Trowel jab: the quick one that punishes standing in front
    Clip('jab', 1.45, [(.42, 'io', dict(cy=-46, cp=6, ly=-70, lp=-30, ld=.85, hy=0, py=-18, pu=-.16)), (.60, 'lin', dict(cy=-50)), (.74, 'in', dict(cy=38, py=18, cp=24, ly=4, lp=-26, ld=1.68, Lf=.7, pu=-.22, pf=.15)), (.92, 'out', dict(cy=40)),
                       (1.45, 'io', dict(S))], active=[.64, .84], impact=-1, left=True, move=[.58, .78, 1.0], free=1.3),
    # Stomp: shakes off a player who hugs its legs
    Clip('stomp', 1.9, [(.60, 'io', dict(Ru=.62, Rf=.15, Rp=-12, px=-.14, cr=-9, cp=-8, pr=-6, pu=.02, lp=-20, rp=-25, wp=45)), (.82, 'io', dict(Ru=.68, cp=-11)), (.94, 'in', dict(Ru=0, Rf=.1, Rp=0, px=.06, cr=3, cp=22, pr=0, pu=-.26, rp=-50, wp=10)),
                        (1.30, 'io', dict(cp=18, pu=-.22)), (1.9, 'io', dict(S))], active=[.90, 1.02], impact=.94, move=[0, 0, 0], free=1.7),
    # Charge: lowers its head, scrapes, then barges through
    Clip('charge_start', .95, [(.45, 'io', dict(cp=32, pp=14, pu=-.28, hp=-14, ry=70, rp=-35, wy=120, wp=5, ly=-20, lp=-20, ld=1.0, Rf=-.6)), (.70, 'io', dict(Rf=-.35, Ru=.08)), (.95, 'io', dict(Rf=-.65, Ru=0, cp=36))]),
    Clip('charge', .62, fn=gait(rig, 1.9, .28, 0, .05, .06, 0, 11, .46, lambda t, a, s: dict(cp=38, pp=16, hp=-16, pu=-.24 + .05 * cos(2 * a), ry=72, rp=-34, wy=125, wp=5 + 6 * cos(2 * a), ly=-16, lp=-16, ld=.95), True, 4, 26), loop=True, speed=1.9 / .46 / .62),
    Clip('charge_end', 1.35, [(0, 'lin', dict(cp=38, pp=16, hp=-16, pu=-.24, ry=72, rp=-34, wy=125, wp=5, ly=-16, lp=-16, ld=.95)), (.25, 'out', dict(cp=-10, pp=-8, pu=-.34, Lf=.75, Rf=.35, hp=6)), (.7, 'io', dict(cp=6, pu=-.24)), (1.35, 'io', dict(S))], free=1.1),
    # Bait: the rammer wedged in broken stone, and a charge that ends in a stack
    Clip('stuck', 3.0, [(0, 'lin', dict(cp=47, cy=0, pp=24, pu=-.37, pf=.25, ry=2, rp=-42, rd=1.45, wy=0, wp=-23, hp=18, lg=1, Lf=.75, Rf=-.45)), (.45, 'io', dict(cp=38, pu=-.30, cr=5, hp=2, rp=-36, wp=-20)), (.62, 'in', dict(cp=48, pu=-.38, cr=0, hp=20, rp=-43, wp=-23)), (1.05, 'io', dict(cp=36, pu=-.28, cr=-6, hp=-2, rp=-34, wp=-19)), (1.22, 'in', dict(cp=48, pu=-.38, cr=0, hp=20, rp=-43, wp=-23)),
                        (1.70, 'io', dict(cp=34, pu=-.26, cr=6, hp=-8, rp=-32, wp=-18)), (2.05, 'io', dict(cp=33, cr=3)), (2.22, 'snap', dict(cp=-14, pp=-4, pu=-.10, pf=-.12, cr=0, hp=-16, rp=10, ry=12, wp=40)), (3.0, 'io', dict(S))], free=2.65),
    Clip('crash', 2.8, [(0, 'lin', dict(cp=38, pp=16, hp=-16, pu=-.24, ry=72, rp=-34, wy=125, wp=5, ly=-16, lp=-16, ld=.95)), (.10, 'snap', dict(cp=52, hp=34, pf=.12)), (.38, 'out', dict(cp=-26, pp=-8, hp=-24, pf=-.24, pu=-.16, ry=84, rp=0, ly=-84, lp=4, ld=1.3, Rf=-.62, Lf=.28)), (1.0, 'io', dict(cp=26, pp=10, hp=34, pf=0, pu=-.40, ry=56, rp=-56, ly=-52, lp=-58)), (1.45, 'io', dict(hy=16, cr=4)), (1.9, 'io', dict(hy=-14, cr=-3)), (2.25, 'io', dict(hy=0, cr=0, cp=20)), (2.8, 'io', dict(S))],
         move=[.10, .50, -1.0], free=2.4),
    # Buckle, bolts, recovery, death
    Clip('flinch', .55, [(.08, 'out', dict(cp=-6, cy=18, hp=-10, pf=-.06)), (.55, 'io', dict(S))]),
    Clip('stagger', 1.1, [(.18, 'out', dict(cp=-20, hp=-22, pf=-.20, rp=-10, lp=-10, ly=-70, ry=70, wp=40)), (.75, 'in', dict(cp=30, pp=10, hp=36, pu=-.62, pf=0, Lf=.55, Rf=-.55, Rp=40, Ru=.06, ry=46, rp=-58, rd=1.3, wy=30, wp=-12, ly=-46, lp=-62)), (.88, 'out', dict(pu=-.66, cp=34)), (1.1, 'io', dict(pu=-.62, cp=30))]),
    Clip('kneel', 2.0, fn=lambda t: dict(pp=10, cp=30 + 1.5 * sin(2 * math.pi * t), hp=36 + 2 * sin(2 * math.pi * t), hy=4 * sin(4 * math.pi * t), pu=-.62, Lf=.55, Rf=-.55, Rp=40, Ru=.06, ry=46, rp=-58, rd=1.3, wy=30, wp=-12, ly=-46, lp=-62), loop=True),
    Clip('unbolted', 2.1, [(0, 'lin', dict(pp=10, cp=30, hp=36, pu=-.62, Lf=.55, Rf=-.55, Rp=40, Ru=.06, ry=46, rp=-58, rd=1.3, wy=30, wp=-12, ly=-46, lp=-62)), (.35, 'io', dict(cp=36, cy=-4)), (.55, 'io', dict(cp=33, cy=10)), (.80, 'io', dict(cp=37, cy=-6)), (1.0, 'io', dict(cp=34, cy=8)),
                          (1.22, 'snap', dict(cp=-6, hp=-20, pf=-.15, cy=0, lp=-30, ly=-75)), (1.6, 'io', dict(cp=12, hp=10, pu=-.5)), (2.1, 'io', dict(cp=18, pu=-.45, hp=14))], pop=1.20),
    Clip('enrage', 1.9, [(0, 'lin', dict(pp=10, cp=18, hp=14, pu=-.45, Lf=.55, Rf=-.55, ry=46, rp=-58, rd=1.3, wy=30, wp=-12, ly=-75, lp=-30)), (.6, 'io', dict(S, cp=26, pu=-.25)), (1.0, 'back', dict(cp=-20, hp=-24, ry=85, rp=5, ly=-85, lp=5, wy=70, wp=45, pu=0)), (1.45, 'io', dict(cp=-16)), (1.9, 'io', dict(S))], impact=1.0),
    Clip('death', 3.6, [(0, 'lin', dict(pp=10, cp=30, hp=36, pu=-.62, Lf=.55, Rf=-.55, Rp=40, Ru=.06, ry=46, rp=-58, rd=1.3, wy=30, wp=-12, ly=-46, lp=-62)), (.35, 'io', dict(cp=36, cy=-6)), (.70, 'io', dict(cp=32, cy=8)), (1.0, 'io', dict(cp=36, cy=-4)), (1.22, 'snap', dict(cp=2, hp=-26, cy=0)),
                       (1.9, 'io', dict(cp=10, hp=-18, hy=10)), (2.9, 'in', dict(cp=62, pp=34, hp=70, hy=6, pu=-.78, pf=.18, rp=-70, ry=40, rd=1.15, wp=3, lp=-72, ly=-36, ld=1.15)), (3.05, 'out', dict(cp=58, hp=66)), (3.3, 'io', dict(cp=62, hp=72)), (3.6, 'io', dict(cp=61))], pop=1.20, impact=2.9),
]

def show(c, t): p = motion.perform(rig, c, 60, 1.9); return p[min(round(t * 60), len(p) - 1)]


if __name__ == '__main__':
    reset(); arm, P = model()
    if len(sys.argv) > 1:
        shots = []
        names = sys.argv[2].split(',') if len(sys.argv) > 2 else ['idle@0', 'idle@0@215', 'idle@0@90', 'work@1.1', 'slam@1.05', 'slam@1.28@80', 'sweep@.78', 'sweep@1.06', 'jab@.74@70', 'stomp@.82', 'kneel@0@60', 'death@3.6@60']
        for n in names:
            b = n.split('@'); c = next(c for c in CLIPS if c.name == b[0])
            shots.append((n, lambda c=c, t=float(b[1]): set_pose(arm, rig, P, show(c, t)), (float(b[2]), 10) if len(b) > 2 else None))
        preview(sys.argv[1], shots, size=int(sys.argv[3]) if len(sys.argv) > 3 else 300, cols=min(8, len(names)), target=(0, 0, 1.6), dist=8.5)
    else:
        contact([o for o in bpy.data.objects if o.type == 'MESH' and o.name in ('Mason', 'ChestPlate')]); bake(arm, rig, P, CLIPS, 1.9); A = os.path.join(TEX, '..'); export(os.path.join(A, 'Characters', 'Mason.fbx')); write_events(os.path.join(A, 'Characters', 'MasonClips.json'), CLIPS)
