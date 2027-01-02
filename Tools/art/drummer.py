"""The Drummer: out of the centennial parade, a bass drum on two marching legs, a mallet in each hand. Run: python drummer.py [preview.png "clip@time@angle,..." size]"""
import sys
import polisher as Q
from polisher import *
import wear
from wear import rivets, tear, moss, weed, cable, hug

D = dict(hip=.66, pelvis=.14, spine=.24, chest=.66, neck=.07, head=.28, neckf=.02, shoulder=.42, hipw=.13, upper=.40, fore=.40, palm=.12, thigh=.33, shin=.31, ankle=.10, foot=.24, ball=.12, heel=.10, grip2=.3, weapon=.60)
S = dict(Lr=.02, Rr=.02, Lf=.04, Rf=-.04, Ly=-10, Ry=10, pp=2, cp=3, hp=2, ry=44, rp=-34, rd=.66, wy=14, wp=36, ly=-44, lp=-34, ld=.66)
W = 2 * math.pi; rig = Rig(D, S); DOWNBEAT = dict(ry=72, rp=-26, rd=.60, wy=-14, wp=-30, ly=-72, lp=-26, ld=.60)      # both mallets on the rims
REST = dict({k: 0.0 for k in PARAMS}, ry=62, rp=-38, rd=.80, wy=0, wp=0, ly=-62, lp=-38, ld=.80)
R0, HALF = .40, .25                                        # the drum: radius and half its width


def mallet(at, d, bone, put, n):
    d = unit(np.array(d, float)); put(rod(f'stick{n}', at - d * .08, at + d * .46, .020, 'oak', .016, seg=12), bone); put(ball(f'felt{n}', at + d * .53, .105, 'rag', seg=20), bone); put(lathe(f'ferrule{n}', [(.02, .40), (.034, .405), (.040, .445), (.02, .45)], at, d, 'patina', 16), bone); put(lathe(f'hold{n}', [(.018, -.10), (.030, -.095), (.030, .09), (.018, .10)], at, d, 'leather', 14), bone)


def model():
    arm, P = build_armature(rig, REST); parts = []
    def put(o, bone): rigid(o, arm, bone); parts.append(o); return o
    X, F, U = np.eye(3); hips, chest, hb = P['pelvis'][1], P['chest'][1], P['head'][1]
    # hips and a short waist of bellows under the drum
    put(lathe('hip', [(.10, -.13), (.175, -.11), (.215, -.02), (.205, .07), (.15, .11), (.09, .12)], hips, U, 'enamel_small', 30, squash=(1, .84)), 'pelvis'); put(lathe('belt', [(.20, .010), (.226, .014), (.226, .052), (.20, .056)], hips, U, 'patina', 30, squash=(1, .84)), 'pelvis'); put(box('buckle', (.10, .03, .075), hips + F * .192 + U * .033, 'patina', bev=.012), 'pelvis')
    put(rod('post', hips, chest + U * .05, .070, 'pupil', seg=14), 'spine'); [put(lathe(f'bellow{i}', [(.085, 0), (.145 - .003 * i, .024), (.085, .048)], hips + U * (.10 + .046 * i), U, 'steel', 20), 'pelvis' if i < 2 else 'spine') for i in range(5)]
    # the drum: shell, hoops, skins, ropes
    c = chest + U * .30; shell = [(R0 - .05, -HALF), (R0, -HALF + .004), (R0, HALF - .004), (R0 - .05, HALF)]; dr = put(lathe('shell', shell, c, X, 'parade_ochre', 48, ref=(0, 0, 1)), 'chest')
    for s in (-1, 1):
        put(lathe(f'hoop{s}', [(R0 - .035, -.040), (R0 + .032, -.036), (R0 + .032, .030), (R0 - .005, .040), (R0 - .030, .034)], c + X * s * (HALF + .005), X * s, 'patina' if s > 0 else 'rust', 48, ref=(0, 0, 1)), 'chest'); put(lathe(f'skin{s}', [(R0 - .034, .040), (R0 - .036, .050), (R0 * .55, .056), (.02, .058)], c + X * s * HALF, X * s, 'drumskin', 48, ref=(0, 0, 1)), 'chest')
        put(lathe(f'worn{s}', [(.125, .050), (.120, .060), (.02, .0625)], c + X * s * HALF + U * -.03 + F * .09, X * s, 'paper', 20, ref=(0, 0, 1)), 'chest')
    # a tear in the left skin that somebody never patched
    q = c - X * (HALF + .0610) + U * .10 - F * .10; rim = [(.00, .17), (.030, .05), (.11, .06), (.045, .0), (.085, -.10), (.01, -.045), (-.05, -.15), (-.030, -.02), (-.10, .02), (-.03, .045)]; put(mesh_obj('tear', [q + F * x + U * y for x, y in rim] + [q + X * .01], [(i, (i + 1) % 10, 10) for i in range(10)], 'pupil', smooth=False), 'chest')
    n = 12
    for i in range(n):
        a, b = [c + (F * cos(W * k / n) + U * sin(W * k / n)) * (R0 + .016) for k in (i, i + .5)]; e = c + (F * cos(W * (i + 1) / n) + U * sin(W * (i + 1) / n)) * (R0 + .016)
        if i in (5, 6): continue                            # the carrier sits here, behind
        for p, q in ((a - X * (HALF - .03), b + X * (HALF - .03)), (b + X * (HALF - .03), e - X * (HALF - .03))):
            m = (p + q) / 2; m = m + unit((m - c) * [0, 1, 1]) * .012; put(rod(f'rope{i}', p, m, .009, 'rag', seg=6), 'chest'); put(rod(f'rope{i}', m, q, .009, 'rag', seg=6), 'chest')
        put(box(f'ear{i}', (.05, .045, .045), (a + b) / 2 + unit((a + b) / 2 - c) * .006, 'leather', bev=.012), 'chest')
    # the bolt in the middle of the shell
    b = c + F * (R0 - .015); put(lathe('boss', [(.15, 0), (.15, .035), (.12, .060), (.09, .065)], b, F, 'patina', 24), 'chest'); put(lathe('nut', [(.066, .05), (.066, .12), (.052, .135)], b, F, 'steel', 6), 'chest')
    # carrier and battery on its back
    put(box('pack', (.34, .17, .42), c - F * (R0 + .05), 'steel_rust', bev=.04), 'chest'); [put(rod(f'cell{s}', c - F * (R0 + .15) + X * s * .085 - U * .17, c - F * (R0 + .15) + X * s * .085 + U * .19, .062, 'enamel_small', seg=16), 'chest') for s in (-1, 1)]; [put(rod(f'yoke{s}', c - F * (R0 + .02) + X * s * .15 + U * .15, chest + U * .70 + X * s * .13 - F * .02, .026, 'leather', seg=10), 'chest') for s in (-1, 1)]
    # collar, head like a tin soldier's, and a tall parade hat that has lost half its plume
    put(lathe('collar', [(.10, .67), (.19, .675), (.20, .715), (.15, .745), (.08, .75)], chest, U, 'patina', 28), 'chest'); put(rod('neck', P['neck'][1] - U * .04, hb + U * .04, .075, 'pupil'), 'neck')
    put(lathe('face', [(.09, -.015), (.145, .0), (.160, .05), (.160, .17), (.15, .20), (.06, .21)], hb, U, 'enamel_small', 30), 'head'); put(box('slot', (.225, .05, .066), hb + F * .145 + U * .098, 'pupil', bev=.026), 'head'); [put(ball(f'eye{s}', hb + F * .164 + X * .054 * s + U * .098, .023, 'eye', seg=14), 'head') for s in (-1, 1)]
    put(box('mouth', (.10, .03, .016), hb + F * .151 + U * .030, 'pupil', bev=.006), 'head')
    put(lathe('hat', [(.10, .165), (.168, .17), (.166, .30), (.186, .44), (.200, .47), (.17, .485), (.05, .49)], hb - F * .01, U, 'post_red', 34), 'head'); put(lathe('band', [(.165, .175), (.177, .18), (.177, .215), (.165, .22)], hb - F * .01, U, 'patina', 34), 'head'); put(lathe('rim', [(.185, .445), (.209, .45), (.211, .478), (.19, .485)], hb - F * .01, U, 'patina', 34), 'head')
    peak = lathe('peak', [(.02, .0), (.150, .004), (.155, .016), (.02, .020)], hb + F * .075 + U * .165, unit(U + F * -.30), 'pupil', 28, squash=(1.0, .95)); put(peak, 'head')
    shield = [(-.062, .07), (.062, .07), (.062, .0), (.035, -.055), (0, -.08), (-.035, -.055), (-.062, .0)]; o0 = hb + F * .168 + U * .325; put(mesh_obj('badge', [o0 + X * x + U * y for x, y in shield] + [o0 + F * .022 + X * x * .82 + U * y * .82 for x, y in shield], [tuple(range(7)), tuple(range(7, 14))] + [(i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i) for i in range(7)], 'patina', smooth=False), 'head')
    put(lathe('socket', [(.03, 0), (.040, .01), (.034, .07), (.02, .075)], hb + F * .135 + U * .47, U, 'steel', 14), 'head'); pl = [hb + F * .135 + U * .52, hb + F * .150 + U * .62, hb + F * .115 + U * .71 + X * .03, hb + F * .035 + U * .74 + X * .07]; [put(ball(f'plume{i}', p, r, 'paper' if i < 2 else 'rag', squash=(1, 1, 1.25), seg=14), 'head') for i, (p, r) in enumerate(zip(pl, (.036, .050, .046, .034)))]
    # forty summers: moss in the hat's crown and on the bare shoulder
    for at, r_, b_ in ((hb + U * .485 - F * .05 - X * .05, (.12, .11, .035), 'head'), (chest + U * .695 - F * .10 - X * .13, (.10, .15, .030), 'chest')): put(sdf_mesh('moss', lambda p, at=at, r_=r_: ellipsoid(p, at, r_) + .012 * np.sin(p[:, 0] * 60 + 2 * np.sin(p[:, 1] * 41)) * np.sin(p[:, 1] * 53), at - np.array(r_) * 1.4, at + np.array(r_) * 1.4, 'moss', .014), b_)
    for s, k in (('L', -1), ('R', 1)): put(rod(f'strap{s}', hb + X * k * .150 + U * .17, hb + F * .10 + X * k * .085 - U * .005, .010, 'leather', seg=8), 'head')
    for s, k in (('L', -1), ('R', 1)):
        R, o, l = P[f'upperarm.{s}']; A = R[:, 1]; put(ball(f'sh{s}', o, .100, 'steel'), f'upperarm.{s}'); put(rod(f'up{s}', o + A * .05, o + A * l, .062, 'parade_ochre', .054), f'upperarm.{s}')
        if k > 0: q = o + U * .075 + X * k * .01; put(lathe(f'ep{s}', [(.03, .05), (.11, .035), (.135, .0), (.125, -.02), (.05, -.02)], q, U, 'patina', 24), f'clavicle.{s}'); [put(rod(f'fr{s}{i}', q + aim(30 * i, 0) * .120 - U * .01, q + aim(30 * i, 0) * .130 - U * .085, .011, 'rag', seg=6), f'clavicle.{s}') for i in range(12)]
        R, o, l = P[f'forearm.{s}']; A = R[:, 1]; put(ball(f'el{s}', o, .068, 'steel'), f'forearm.{s}'); put(lathe(f'fo{s}', [(.04, .05), (.062, .08), (.070, .24), (.084, .30), (.084, .36), (.05, .37)], o, A, 'parade_ochre', 24), f'forearm.{s}'); put(lathe(f'cuff{s}', [(.080, .315), (.091, .32), (.091, .345), (.080, .35)], o, A, 'patina', 24), f'forearm.{s}'); put(rod(f'wr{s}', o + A * .34, o + A * .50, .034, 'steel', seg=12), f'forearm.{s}'); R, o, l = P[f'hand.{s}']; put(ball(f'ha{s}', o + R[:, 1] * .09, .064, 'enamel_small'), f'hand.{s}')
        # legs: stiff trousers, white spats, black boots
        R, o, l = P[f'thigh.{s}']; A = R[:, 1]; put(ball(f'hj{s}', o, .085, 'steel'), f'thigh.{s}'); put(lathe(f'th{s}', [(.05, .03), (.088, .05), (.086, .22), (.070, .29), (.04, .30)], o, A, 'post_red', 24), f'thigh.{s}')
        R, o, l = P[f'shin.{s}']; A = R[:, 1]; put(ball(f'kn{s}', o, .066, 'steel'), f'shin.{s}'); put(lathe(f'sh_{s}', [(.04, .04), (.066, .06), (.072, .15), (.088, .24), (.092, .29), (.05, .31)], o, A, 'enamel_small', 24), f'shin.{s}'); [put(ball(f'but{s}{i}', o + A * (.13 + .05 * i) + X * k * (.076 + .008 * i), .011, 'pupil', seg=8), f'shin.{s}') for i in range(3)]
        R, o, l = P[f'foot.{s}']; put(box(f'boot{s}', (.150, .34, .105), o + F * .065 - U * .046, 'pupil', bev=.045), f'foot.{s}'); put(box(f'sole{s}', (.158, .35, .026), o + F * .065 - U * .087, 'leather', bev=.010), f'foot.{s}')
    R, o, l = P['weapon']; mallet(o, R[:, 1], 'weapon', put, 'R'); R, o, l = P['hand.L']; mallet(o + R[:, 1] * .09, unit(R[:, 1] + U * .25), 'hand.L', put, 'L')
    # --- what the years did to it
    sides = lambda o, bone: [put(x, bone) for x in (o if isinstance(o, list) else [o])]
    # the shell broke in above the bolt: inside sits the spring that swings its arms
    d = unit(F * .80 + U * .60); tear(dr, c + d * R0 + X * .125, (.085, .115), 21, out=d); sides(lathe('inside', [(.05, -HALF + .05), (R0 - .045, -HALF + .05), (R0 - .045, HALF - .05), (.05, HALF - .05)], c, X, 'pupil', 32, ref=(0, 0, 1)), 'chest')
    q = c + d * (R0 - .035) + X * .125; side = np.cross(U, d); sides(cable('spring', [q + X * (-.075 + .0125 * i) + (d * cos(i * 1.57) + np.cross(d, X) * sin(i * 1.57)) * .030 for i in range(13)], .006, 'steel', n=3, seg=6), 'chest'); sides(rod('core', q - X * .09, q + X * .09, .014, 'rust', seg=8), 'chest')
    # the left skin hangs out of its tear in flaps
    q = c - X * (HALF + .062) + U * .10 - F * .10
    for i, (a, b_, e) in enumerate((((-.05, -.15), (.01, -.045), (-.065, -.115)), ((.085, -.10), (.045, .0), (.105, -.045)), ((-.10, .02), (-.030, -.02), (-.10, -.055)))):
        p0, p1 = q + F * a[0] + U * a[1], q + F * b_[0] + U * b_[1]; p2 = q + F * e[0] + U * e[1] - X * .055; n_ = X * .006; sides(mesh_obj(f'flap{i}', [p0, p1, p2, p0 + n_, p1 + n_, p2 + n_], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], 'drumskin', smooth=False), 'chest')
    # one rope has snapped, and its end hangs from the ear
    a = c + (F * cos(-.95) + U * sin(-.95)) * (R0 + .02) + X * .12; sides(cable('loose', [a, a + F * .03 - U * .06, a + F * .01 - U * .17 + X * .02, a + F * .03 - U * .24 + X * .01], .009, 'rag', seg=6), 'chest')
    # nails round both hoops, a crooked medal on a ribbon, the cells' leads up to its neck, one cell with a blown cap
    for s in (-1, 1): sides([lathe(f'nail{s}{i}', [(.011, 0), (.011, .006), (.005, .010)], c + X * s * (HALF + .005) + (F * cos(W * i / 20) + U * sin(W * i / 20)) * (R0 + .031), F * cos(W * i / 20) + U * sin(W * i / 20), 'steel', 7) for i in range(20)], 'chest')
    md = c + F * (R0 * .88) + U * (R0 * .50) - X * .13; dm = unit(F * .88 + U * .50); sides([box('ribbon', (.040, .008, .075), md + dm * .012, 'rag', np.column_stack([X, dm, np.cross(X, dm)]), .003, seg=1), lathe('medal', [(.034, 0), (.034, .008), (.022, .014)], md + dm * .010 - unit(np.cross(X, dm)) * .062, dm, 'patina', 14)], 'chest')
    for s in (-1, 1): t = c - F * (R0 + .15) + X * s * .085 + U * .19; sides([lathe(f'term{s}', [(.022, 0), (.022, .02), (.012, .026)], t, U, 'rust' if s > 0 else 'patina', 10), cable(f'lead{s}', [t + U * .02, t + U * .07 + F * .03, chest + U * .66 - F * .16 + X * s * .06, P['neck'][1] - F * .05 + X * s * .03 - U * .01], .011, 'pupil' if s < 0 else 'rag', seg=6)], 'chest')
    sides([box(f'strip{h}', (.36, .020, .030), c - F * (R0 + .205) + U * h, 'patina', bev=.006) for h in (-.10, .10)] + [lathe(f'pb{s}{h}', [(.014, 0), (.014, .008), (.007, .012)], c - F * (R0 + .214) + X * s * .165 + U * h, -F, 'steel', 6) for s in (-1, 1) for h in (-.10, .10)], 'chest')
    # grass in the hat, a dark split down its side, rivets round its bands
    sides(weed('w0', hb + U * .50 - F * .06 - X * .05, 11, .13, 6, (-.3, -.2, 0)), 'head'); sides(rivets('hr', hb - F * .01, .177, [(a, .198) for a in range(0, 360, 30)], 'steel', .008), 'head'); sides(wear.shell('split', hb - F * .01, hug([(.168, .17), (.166, .30), (.186, .44)]), 118, 131, .24, .42, .003, 'pupil', ragged=.06, seed=3, bev=0), 'head'); sides(wear.shell('split2', hb - F * .01, hug([(.168, .17), (.166, .30), (.186, .44)]), 130, 141, .26, .42, .012, 'post_red', ragged=.05, seed=5), 'head')
    sides(weed('w1', chest + U * .705 - F * .10 - X * .14, 7, .10, 9), 'chest')
    for s, k in (('L', -1), ('R', 1)):
        # stripes down the trousers, pins through knees and elbows, a hole worn through the right knee of its leg, laces
        R, o, l = P[f'thigh.{s}']; A = R[:, 1]; sides(rod(f'stripe{s}', o + A * .06 + X * k * .082, o + A * .27 + X * k * .070, .012, 'parade_ochre', seg=6), f'thigh.{s}'); o = P[f'shin.{s}'][1]; sides(rod(f'kp{s}', o - X * .078, o + X * .078, .020, 'rust', seg=8), f'shin.{s}')
        R, o, l = P[f'forearm.{s}']; sides(rod(f'pin{s}', o - R[:, 0] * .084, o + R[:, 0] * .084, .020, 'rust', seg=8), f'forearm.{s}'); o = P[f'upperarm.{s}'][1]; sides(lathe(f'sb{s}', [(.038, .085), (.038, .106), (.028, .113)], o, X * k, 'steel', 6), f'upperarm.{s}'); o = P[f'foot.{s}'][1]; sides([box(f'cap{s}', (.140, .075, .060), o + F * .205 - U * .055, 'steel_rust', bev=.025), box(f'strapf{s}', (.160, .030, .018), o + F * .05 - U * .100, 'leather', bev=.005)], f'foot.{s}')
    return arm, P, join(parts, 'Drummer')


def loop(name, L, fn, **e): return Clip(name, L, fn=fn, loop=True, **e)
def tap(x, at, w=.10): d = ((x - at + .5) % 1) - .5; return math.exp(-(d / w) ** 2)
def beat(t, a, s):                                         # the march it plays while it walks: right, left, right, left
    r, l = tap(t, .25) + tap(t, .75), tap(t, .0) + tap(t, .5); return dict(ry=70, rd=.61, wy=-8, ly=-70, ld=.61, rp=-26 + 30 * (1 - r), wp=-30 + 74 * (1 - r), lp=-26 + 32 * (1 - l), cy=5 * cos(a), hp=-2)
def still(t): r = tap(t, .5, .07); return dict(S, pu=.006 * sin(W * 2 * t), cp=3 + sin(W * t), hy=4 * sin(W * t), rp=-34 + 3 * sin(W * t), lp=-34 + 3 * sin(W * t + 1), wp=36 + 4 * sin(W * t + .5))
UP = dict(ry=38, rp=70, rd=.78, wy=24, wp=98, ly=-38, lp=70, ld=.78)

K = dict(pu=-.055, pp=-12, cp=-27, cr=8, hp=50, hy=14, ry=78, rp=-62, rd=.86, wy=10, wp=-62, ly=-78, lp=-66, ld=.86, Lr=.15, Rr=.15, Lf=.12, Rf=.02, Ly=-34, Ry=34)
DOWN = dict(pu=-.40, pp=46, cp=82, cr=10, hp=70, hy=20, cy=8, ry=40, rp=-34, rd=.80, wp=14, wy=50, ly=-44, lp=-10, ld=.82)
CLIPS = [
    loop('idle', 2.0, still), Clip('walk', 1.0, fn=gait(rig, .72, .24, 0, .020, .030, 2, 5, .58, beat, False, 4, 16), loop=True, speed=.72 / .58), Clip('walk_back', 1.0, fn=gait(rig, .62, .18, 180, .018, .030, 2, 4, .58, beat), loop=True, speed=.62 / .58), Clip('walk_left', 1.0, fn=gait(rig, .46, .16, -90, .018, .028, 2, 3, .58, beat), loop=True, speed=.46 / .58), Clip('walk_right', 1.0, fn=gait(rig, .46, .16, 90, .018, .028, 2, 3, .58, beat), loop=True, speed=.46 / .58),
    # the parade never ended: marks time on the spot and beats the march
    Clip('work', 2.0, fn=lambda t: dict(gait(rig, .02, .20, 0, .014, .030, 0, 3, .55, beat, False, 2, 10)((2 * t) % 1.0), hy=26 * sin(W * t)), loop=True),
    Clip('notice', .95, [(.16, 'out', dict(cp=10, hp=14, pu=-.05)), (.34, 'snap', dict(cp=-9, pp=-4, hp=-10, pu=.03, ry=66, rp=24, wp=80, ly=-66, lp=24)), (.60, 'io', dict(cp=-4, hp=-2, pu=0)), (.95, 'io', dict(S))], free=.72),
    # three taps and the big one: the wave runs out over the stones
    Clip('boom', 2.75, [(.20, 'io', dict(ry=66, rp=10, rd=.62, wy=0, wp=52, ly=-70, lp=-14, ld=.62, cp=4)), (.32, 'snap', dict(ry=72, rp=-26, rd=.60, wy=-14, wp=-30, lp=8, cy=-6, cr=4)), (.52, 'io', dict(lp=14)), (.64, 'snap', dict(ry=66, rp=10, wy=0, wp=52, lp=-26, cy=6, cr=-4)), (.84, 'io', dict(rp=14, wp=58)), (.96, 'snap', dict(ry=72, rp=-26, wy=-14, wp=-30, lp=8, cy=-5, cr=3)), (1.34, 'io', dict(UP, cp=-14, pp=-7, hp=-12, cy=0, cr=0, pu=.04)), (1.52, 'io', dict(cp=-17, pu=.05, rp=75, lp=75)), (1.64, 'in', dict(DOWNBEAT, cp=17, pp=9, hp=8, pu=-.12)), (1.74, 'out', dict(rp=-12, lp=-12, wp=0, cp=13, pu=-.09)), (2.15, 'io', dict(cp=10, pp=5, hp=12, rp=-30, lp=-30, wp=-30, pu=-.06)), (2.75, 'io', dict(S, pu=0))], heaves=[.32, .64, .96], impact=1.63, free=2.45),
    # one mallet round from the side, and often the same way back
    Clip('swing', 1.55, [(.34, 'io', dict(cy=40, py=22, cp=0, ry=104, rp=4, rd=.80, wy=150, wp=14, hy=-34, ly=-20, lp=-30, pu=-.04)), (.56, 'io', dict(cy=48, py=27, ry=112, wy=166, hy=-42)), (.74, 'snap', dict(cy=-36, py=-20, cp=10, ry=-22, rp=-16, rd=.86, wy=-52, wp=-6, hy=28, ly=-70, lp=-30)), (.96, 'io', dict(cy=-42, ry=-30, wy=-66)), (1.55, 'io', dict(S, pu=0))], active=[.58, .74], move=[.46, .76, .80], free=1.28),
    Clip('back', 1.35, [(0, 'lin', dict(cy=-42, py=-20, cp=10, ry=-30, rp=-16, rd=.86, wy=-66, wp=-6, hy=28, ly=-70, lp=-30, pu=-.04)), (.26, 'io', dict(cy=-50, py=-26, ry=-44, rp=2, wy=-104, wp=10, hy=38, rd=.74)), (.46, 'io', dict(cy=-53, wy=-112)), (.63, 'snap', dict(cy=34, py=18, cp=6, ry=88, rp=-8, rd=.88, wy=96, wp=0, hy=-22, ly=-26)), (.84, 'io', dict(cy=38, ry=94, wy=108)), (1.35, 'io', dict(S, pu=0))], active=[.48, .63], move=[.34, .64, .70], free=1.10),
    Clip('flinch', .62, [(.07, 'snap', dict(cp=-13, pp=-8, cr=8, hp=-18, hy=12, cy=-12, rp=-6, ry=60, lp=-6, pf=-.04)), (.22, 'io', dict(cp=6, cr=-4, hp=10)), (.62, 'io', dict(S, pf=0))], free=.46),
    Clip('stagger', .85, [(.10, 'snap', dict(cp=22, pp=10, cr=-8, hp=22, rp=-46, wp=-40, pu=-.10)), (.34, 'out', dict(cp=-10, pp=-6, pu=.01, hp=-16, cr=8, ry=70, rp=-30, wp=-50, ly=-70, lp=-34)), (.48, 'snap', dict(K, cp=-31, pu=-.12)), (.85, 'io', dict(K))]),
    loop('kneel', 1.6, lambda t: dict(S, **{**K, 'pu': -.055 - .012 * abs(sin(W * t)), 'cp': -27 + 1.5 * sin(W * t), 'cr': 8 + 5 * sin(W * t + .7), 'pr': 2 * sin(W * t), 'hp': 50 + 5 * sin(W * 2 * t), 'hy': 14 * cos(W * t), 'rp': -62 + 2 * sin(W * t)})),
    Clip('recover', .8, [(0, 'lin', dict(K)), (.28, 'in', dict(pu=-.10, cp=12, pp=6, hp=0, hy=0)), (.45, 'out', dict(pu=.0, cp=-2, pp=0, rp=-20, wp=20)), (.8, 'io', dict(S, pu=0, cr=0))], free=.62),
    Clip('unbolted', 2.5, [(0, 'lin', dict(K)), (.55, 'io', dict(cr=14, cp=-24, hp=36)), (.82, 'io', dict(cr=-3, cp=-30)), (1.10, 'io', dict(cr=14, cp=-24)), (1.20, 'hold', dict(cr=14)), (1.27, 'snap', dict(cp=-34, pp=-16, hp=-24, pu=-.06, rp=-10, lp=-4, ry=90, ly=-90, pf=-.06)), (1.50, 'io', dict(cp=-16, hp=-6, pu=-.10)), (1.88, 'in', dict(DOWN, pf=.04)), (2.02, 'out', dict(cp=76, hp=60, pu=-.37)), (2.2, 'io', dict(cp=82, hp=70, pu=-.40)), (2.5, 'io', dict(hp=71))], pop=1.20, impact=1.87),
    Clip('fall', 1.7, [(.10, 'snap', dict(cp=-24, pp=-12, cr=12, hp=-26, cy=-18, rp=4, ry=84, lp=4, ly=-84)), (.40, 'io', dict(cp=-6, cr=-14, cy=16, py=10, hy=-16, hp=6, pu=-.10)), (.66, 'io', dict(cp=8, cr=10, cy=10, py=4, hy=12, pu=-.14)), (1.02, 'in', dict(DOWN, py=14, cy=20, hy=26)), (1.15, 'out', dict(cp=76, hp=60, pu=-.37)), (1.32, 'io', dict(cp=82, hp=70, pu=-.40)), (1.7, 'io', dict(hp=71))], pop=.14, impact=1.0),
]


def show(c, t): p = motion.perform(rig, c, 60, .9); return p[min(round(t * 60), len(p) - 1)]


if __name__ == '__main__':
    reset(); arm, P, mesh = model(); print('triangles', sum(len(p.vertices) - 2 for p in mesh.data.polygons))
    if len(sys.argv) > 1:
        by = {c.name: c for c in CLIPS}; pics = []
        for s in (sys.argv[2] if len(sys.argv) > 2 else 'idle@0@25,idle@0@90,idle@0@180,work@.8@30').split(','):
            n, t, a = s.split('@'); pics.append((f'{n} {t}', (lambda n=n, t=t: set_pose(arm, rig, P, show(by[n], float(t)))), (float(a), 8)))
        preview(sys.argv[1], pics, size=int(sys.argv[3]) if len(sys.argv) > 3 else 300, cols=min(6, len(pics)), target=(0, 0, 1.15), dist=4.9, samples=8)
    else:
        contact([mesh], .30); bake(arm, rig, P, CLIPS, .9); A = os.path.join(TEX, '..'); export(os.path.join(A, 'Characters', 'Drummer.fbx')); write_events(os.path.join(A, 'Characters', 'DrummerClips.json'), CLIPS)
        q = show(next(c for c in CLIPS if c.name == 'kneel'), .4); R, o, l = rig.solve(q)['chest']; print('bolt front when buckled', (o + R @ np.array([0, .30, 0]) + R @ np.array([0, 0, -1]) * (R0 + .12)).round(2))
