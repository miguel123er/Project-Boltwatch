"""The Polisher: City Hall's floor machine, a head taller than the hero, gliding on its brush. Run: python polisher.py [preview.png "clip@time@angle,..." size]"""
import sys
from rig import *
import motion
import wear
from wear import shell, rivets, tear, moss, weed, cable, hug

D = dict(hip=.60, pelvis=.14, spine=.24, chest=.60, neck=.07, head=.28, neckf=.05, shoulder=.36, hipw=.10, upper=.42, fore=.44, palm=.12, thigh=.30, shin=.30, ankle=.10, foot=.20, ball=.12, heel=.10, grip2=.3, weapon=.60)
STANCE = dict(Lr=.11, Rr=-.11, pp=3, cp=7, hp=4, ry=36, rp=-34, rd=.72, wy=16, wp=-14, ly=-40, lp=-46, ld=.62)
rig = Rig(D, STANCE); S = STANCE; W = 2 * math.pi
REST = dict({k: 0.0 for k in PARAMS}, Lr=.11, Rr=-.11, ry=62, rp=-38, rd=.80, wy=0, wp=0, ly=-62, lp=-38, ld=.80)


def model():
    arm, P = build_armature(rig, REST); parts = []
    def put(o, bone): rigid(o, arm, bone); parts.append(o); return o
    X, F, U = np.eye(3); hips, chest, hb = P['pelvis'][1], P['chest'][1], P['head'][1]; G = np.zeros(3)
    # the brush it stands on
    put(lathe('brush', [(.30, .02), (.43, .0), (.45, .03), (.40, .12), (.20, .13)], G, U, 'rag', 32), 'foot.L')
    for i in range(10): a = 36 * i; d = aim(a, 0); put(rod(f'tuft{i}', d * .36 + U * .10, d * .455 + U * .012, .035, 'leather', .05, seg=8), 'foot.L')
    # low bell of a body, like the machines that did the corridors at night
    bell = put(lathe('bell', [(.30, .13), (.445, .14), (.46, .20), (.43, .30), (.33, .40), (.21, .50), (.15, .58), (.10, .60)], G, U, 'enamel_small', 36), 'pelvis'); put(lathe('bumper', [(.43, .115), (.492, .125), (.50, .165), (.49, .20), (.43, .21)], G, U, 'leather', 36), 'pelvis'); put(lathe('trim', [(.34, .375), (.365, .385), (.365, .415), (.33, .425)], G, U, 'patina', 36), 'pelvis')
    put(box('vent', (.24, .05, .10), F * .425 + U * .27, 'steel', bev=.02), 'pelvis'); [put(box(f'slat{i}', (.20, .03, .014), F * .452 + U * (.245 + .026 * i), 'pupil', bev=.004), 'pelvis') for i in range(3)]
    put(rod('post', hips - U * .10, hips + U * .20, .075, 'pupil', seg=14), 'pelvis'); put(rod('post2', hips + U * .12, chest + U * .05, .070, 'pupil', seg=14), 'spine')
    for i in range(8): put(lathe(f'bellow{i}', [(.085, 0), (.140 - .004 * i, .026), (.085, .052)], hips + U * (-.03 + .050 * i), U, 'steel', 20), 'pelvis' if i < 3 else 'spine')
    # motor housing: an egg with a big bolt in front
    egg = put(lathe('egg', [(.08, -.05), (.17, -.02), (.26, .08), (.31, .22), (.31, .34), (.26, .47), (.16, .57), (.06, .60)], chest, U, 'enamel_small', 36, squash=(1, .92)), 'chest'); put(lathe('belt', [(.27, .135), (.305, .14), (.305, .175), (.28, .18)], chest, U, 'patina', 36, squash=(1, .92)), 'chest')
    b = chest + F * .255 + U * .345; put(lathe('boss', [(.15, 0), (.15, .03), (.12, .06), (.09, .065)], b, F, 'patina', 24), 'chest'); put(lathe('nut', [(.066, .05), (.066, .12), (.052, .135)], b, F, 'steel', 6), 'chest')
    put(ball('tank', chest - F * .24 + U * .27, .20, 'rust', squash=(.92, .72, 1.15)), 'chest')
    # the old push bar, bent up behind it like a collar
    for s in (-1, 1): put(rod(f'bar{s}', chest + X * .15 * s - F * .20 + U * .40, chest + X * .25 * s - F * .36 + U * .86, .026, 'steel', seg=12), 'chest'); put(rod(f'grip{s}', chest + X * .25 * s - F * .36 + U * .86, chest + X * .09 * s - F * .39 + U * .90, .030, 'leather', seg=12), 'chest')
    put(rod('barm', chest + X * -.10 - F * .39 + U * .90, chest + X * .10 - F * .39 + U * .90, .026, 'steel', seg=12), 'chest')
    # head: one headlamp-shaped cap with a slot of two small eyes
    put(rod('neck', P['neck'][1] - U * .06, hb + U * .04, .07, 'steel'), 'neck'); put(lathe('cap', [(.11, -.02), (.165, .0), (.18, .07), (.165, .15), (.11, .215), (.03, .24)], hb, U, 'enamel_small', 28, squash=(1, 1.08)), 'head'); put(lathe('brim', [(.16, .145), (.215, .150), (.215, .172), (.15, .19)], hb, U, 'patina', 28, squash=(1, 1.10)), 'head')
    put(box('slot', (.235, .06, .075), hb + F * .165 + U * .085, 'pupil', bev=.03), 'head'); [put(ball(f'eye{s}', hb + F * .192 + X * .055 * s + U * .085, .024, 'eye', seg=14), 'head') for s in (-1, 1)]; put(rod('lampstalk', hb + U * .22, hb + U * .31, .014, 'steel', seg=8), 'head'); put(ball('knob', hb + U * .33, .030, 'rust', seg=12), 'head')
    for s, k in (('L', -1), ('R', 1)):
        R, o, l = P[f'upperarm.{s}']; A = R[:, 1]; put(ball(f'sh{s}', o, .125, 'patina'), f'upperarm.{s}'); put(rod(f'up{s}', o + A * .06, o + A * l, .058, 'steel', .050), f'upperarm.{s}')
        R, o, l = P[f'forearm.{s}']; A = R[:, 1]; put(ball(f'el{s}', o, .078, 'steel'), f'forearm.{s}'); put(lathe(f'fo{s}', [(.05, .05), (.085, .09), (.10, .22), (.080, .36), (.05, .40)], o, A, 'enamel_small', 24), f'forearm.{s}'); put(rod(f'wr{s}', o + A * .34, o + A * .56, .040, 'steel', seg=12), f'forearm.{s}'); R, o, l = P[f'hand.{s}']; put(ball(f'ha{s}', o + R[:, 1] * .09, .072, 'steel'), f'hand.{s}')
    # left hand: a cloth it never lets go of
    R, o, l = P['hand.L']; c = o + R[:, 1] * .12; put(sdf_mesh('cloth', lambda p: smin(.05, ellipsoid(p, c, (.10, .09, .06)), ellipsoid(p, c - U * .14 + X * .02, (.085, .03, .15)), ellipsoid(p, c - U * .17 - X * .06 + F * .02, (.06, .03, .13))), c - [.22, .22, .38], c + [.22, .22, .12], 'rag', .016), 'hand.L')
    # right hand: the polishing disc on its motor
    R, o, l = P['weapon']; A = R[:, 1]; put(rod('shaft', o - A * .05, o + A * .40, .036, 'steel', seg=12), 'weapon'); put(lathe('motor', [(.05, .20), (.10, .22), (.115, .30), (.10, .40), (.06, .43)], o, A, 'patina', 24), 'weapon'); put(lathe('disc', [(.06, .43), (.235, .44), (.25, .47), (.245, .50), (.06, .505)], o, A, 'steel', 32), 'weapon'); put(lathe('felt', [(.06, .50), (.232, .50), (.255, .53), (.24, .585), (.06, .595)], o, A, 'rag', 32), 'weapon')
    for i in range(4): d = R[:, 0] * cos(math.pi / 2 * i) + R[:, 2] * sin(math.pi / 2 * i); put(box(f'mark{i}', (.05, .05, .012), o + d * .16 + A * .598, 'leather', np.column_stack([d, np.cross(A, d), A]), .004), 'weapon')
    # --- what the years did to it
    sq = (1, .92); sides = lambda o, bone: [put(x, bone) for x in (o if isinstance(o, list) else [o])]; eg = hug([(.17, -.02), (.26, .08), (.31, .22), (.31, .34), (.26, .47), (.16, .57)]); bl_ = hug([(.445, .14), (.46, .20), (.43, .30), (.33, .40), (.21, .50), (.15, .58)])
    # the housing of its motor burst open beside the bolt: copper windings on an iron core
    d = aim(52, 0); tear(egg, chest + d * np.array([.302, .278, 0]) + U * .235, (.088, .100), 11); sides(lathe('inside', [(.05, .02), (.21, .06), (.255, .20), (.255, .36), (.20, .48), (.05, .53)], chest, U, 'pupil', 28, squash=sq), 'chest')
    c = chest + d * .225 + U * .235; sides([lathe('core', [(.03, -.085), (.052, -.08), (.052, .08), (.03, .085)], c, U, 'steel_rust', 16)] + [lathe(f'coil{i}', [(.050, 0), (.064, .004), (.064, .010), (.050, .014)], c + U * (-.066 + .0165 * i), U, 'rust' if i % 3 else 'leather', 16) for i in range(8)], 'chest')
    for i, (p, far, low) in enumerate(((-.04, .06, .10), (.035, .085, .07))): a = chest + d * .262 + aim(142, 0) * p + U * (.20 + .05 * i); sides(cable(f'wire{i}', [a, a + d * .06 + U * .012, a + d * far - U * low], .0065, ('pupil', 'rag')[i], seg=6), 'chest')
    # the maker's plate, air slots on both sides, rivets round the belt, a mended spot on its back
    sides(shell('plate', chest, eg, -62, -38, .215, .300, .007, 'patina', sq), 'chest'); sides(shell('plate2', chest, eg, -59, -41, .230, .285, .010, 'label', sq), 'chest'); sides(rivets('pr', chest, eg, [(a, h) for a in (-60, -40) for h in (.222, .293)], 'steel', .009, sq), 'chest')
    for a in (-96, 96): [sides(shell(f'slot{a}{i}', chest, eg, a - 9, a + 9, .225 + .034 * i, .241 + .034 * i, .005, 'pupil', sq, bev=0), 'chest') for i in range(5)]
    sides(rivets('br', chest, .304, [(a, .158) for a in range(0, 360, 24)], 'steel', .011, sq), 'chest'); sides(shell('mend', chest, eg, 122, 156, .33, .46, .008, 'steel_rust', sq), 'chest'); sides(rivets('mr', chest, lambda z: eg(z) + .008, [(a, h) for a in (126, 152) for h in (.35, .44)], 'steel', .012, sq), 'chest')
    # the water tank: two hoops, a cap, a gauge glass, a hose down to the brush
    tk = chest - F * .24 + U * .27; sides([lathe(f'th{h}', [(r, -.014), (r + .012, -.010), (r + .012, .010), (r, .014)], tk + U * h, U, 'steel', 28, squash=(.92, .72)) for h, r in ((.10, .180), (-.09, .184))] + [lathe('tcap', [(.055, 0), (.060, .01), (.060, .035), (.035, .045), (.035, .065), (.02, .07)], tk + U * .215, U, 'patina', 16)], 'chest')
    sides(cable('hose', [tk - U * .17 - F * .08, tk - U * .30 - F * .13, hips - F * .24 + U * .0, G - F * .30 + U * .40], .021, 'pupil'), 'pelvis')
    # its mains cable, still wound round two hooks on the push bar, the plug hanging down
    q0, q1 = chest - F * .385 + U * .80, chest - F * .315 + U * .53
    for s_ in (-1, 1):
        for q in (q0, q1): sides(rod(f'hook{s_}{q[2]:.2f}', q + X * .0 + F * .03, q - F * .065, .013, 'steel', seg=8), 'chest')
    for i in range(5): w_ = .075 + .009 * i; sides(cable(f'wound{i}', [q0 + U * .035 - F * (.018 + .009 * i), q0 - U * .07 + X * w_ - F * .03, q1 + U * .07 + X * w_ - F * .03, q1 - U * .035 - F * (.018 + .009 * i), q1 + U * .07 - X * w_ - F * .03, q0 - U * .07 - X * w_ - F * .03, q0 + U * .035 - F * (.018 + .009 * i)], .0105, 'pupil', n=4, seg=6), 'chest')
    sides(rod('hookbar', q0 + F * .03, q1 + F * .05, .018, 'steel', seg=8), 'chest'); sides(cable('tail', [q1 - U * .035 - F * .03, q1 - U * .12 - F * .07 + X * .05, q1 - U * .27 - F * .08 + X * .07], .0105, 'pupil', seg=6), 'chest'); e = q1 - U * .27 - F * .08 + X * .07; sides([rod('plug', e, e - U * .07, .026, 'leather', seg=10)] + [box(f'pin{k_}', (.006, .014, .035), e - U * .082 + X * .012 * k_, 'patina', bev=0) for k_ in (-1, 1)], 'chest')
    # the bell over the brush: seams, a torn bumper, moss in the angle where water stands, grass
    sides(rivets('lr', G, bl_, [(a, .225) for a in range(9, 360, 18)], 'steel', .011), 'pelvis'); [sides(shell(f'seam{a}', G, bl_, a - 1.6, a + 1.6, .215, .375, .006, 'steel_rust', nu=1, nv=5), 'pelvis') for a in (48, 132, 228, 312)]
    sides(moss('m0', G + aim(150, 0) * .36 + U * .42, (.10, .08, .030)), 'pelvis'); sides(moss('m1', G + aim(118, 0) * .385 + U * .405, (.06, .06, .024)), 'pelvis'); sides(weed('w0', G + aim(146, 0) * .36 + U * .43, 9, .12, 4), 'pelvis'); sides(moss('m2', chest + U * .565 - F * .05 + X * .10, (.10, .08, .024)), 'chest')
    # bristles: worn to different lengths, and the strip that holds them
    g = np.random.default_rng(12); [sides(rod(f'br{i}', aim(a, 0) * .400 + U * .095, aim(a + g.uniform(-4, 4), 0) * (.455 + g.uniform(0, .035)) + U * g.uniform(.010, .030), .020, 'leather' if g.random() < .6 else 'rag', .030, seg=6), 'foot.L') for i, a in enumerate(np.arange(5, 365, 12.0)) if g.random() < .88]
    # the cap: a lens hood over the slot, one bolt each side, a scar of bare metal
    sides(shell('hood', hb, .172, -46, 46, .128, .142, .045, 'steel_rust', (1, 1.08)), 'head'); [sides(lathe(f'hb{s_}', [(.030, 0), (.030, .014), (.018, .022)], hb + X * s_ * .170 + U * .085, X * s_, 'steel', 6), 'head') for s_ in (-1, 1)]
    for s, k in (('L', -1), ('R', 1)):
        o = P[f'upperarm.{s}'][1]; sides(lathe(f'sb{s}', [(.045, .105), (.045, .132), (.034, .140)], o, X * k, 'steel', 6), f'upperarm.{s}'); R, o, l = P[f'forearm.{s}']; sides(rod(f'pin{s}', o - R[:, 0] * .098, o + R[:, 0] * .098, .024, 'rust', seg=8), f'forearm.{s}'); A = R[:, 1]; sides([lathe(f'fb{s}{h}', [(r, 0), (r + .012, .003), (r + .012, .020), (r, .023)], o + A * h, A, 'patina', 20) for h, r in ((.10, .082), (.33, .080))], f'forearm.{s}')
    # the disc's motor: cooling ribs, a lead from the wrist, a guard round the felt that has lost a piece
    R, o, l = P['weapon']; A = R[:, 1]; B, C = R[:, 0], R[:, 2]; sides([lathe(f'rib{i}', [(.100, 0), (.126, .002), (.126, .009), (.100, .011)], o + A * (.245 + .024 * i), A, 'steel_rust', 24) for i in range(6)] + [cable('lead', [o - A * .02 + C * .055, o + A * .10 + C * .085, o + A * .20 + C * .115, o + A * .255 + C * .105], .012, 'pupil')] + [lathe(f'db{i}', [(.014, 0), (.014, .010), (.008, .014)], o + A * .437 + (B * cos(W * i / 6) + C * sin(W * i / 6)) * .185, -A, 'steel', 6) for i in range(6)], 'weapon')
    sides([lathe(f'groove{r}', [(r - .010, .594), (r - .008, .600), (r + .008, .600), (r + .010, .594)], o, A, 'leather', 32) for r in (.085, .222)] + [ball(f'dirt{i}', o + A * .592 + (B * cos(a) + C * sin(a)) * r, .03, 'leather', squash=(1, 1, 1), seg=8) for i, (a, r) in enumerate(())], 'weapon')
    return arm, P, join(parts, 'Polisher')


def loop(name, L, fn, **e): return Clip(name, L, fn=fn, loop=True, **e)
def glide(pf=0, pr=0): return lambda t: dict(S, pp=3 + pf * .8, cp=7 + pf, pr=pr * .8, cr=pr, hp=4 - pf * .5, pu=.008 * sin(W * t), rp=-34 + 3 * sin(W * t), ry=36 + 2 * sin(W * t + 1), lp=-46 - pf * .6 + 2 * sin(W * t + 2), wp=-14 + 3 * sin(W * t + .6), hy=3 * sin(W * t))
CLIPS = [
    loop('idle', 2.0, glide()), loop('walk', 1.6, glide(11), speed=2.7), loop('walk_back', 1.6, glide(-9), speed=2.1), loop('walk_left', 1.6, glide(2, -9), speed=1.6), loop('walk_right', 1.6, glide(2, 9), speed=1.6),
    # at work: leans down and sweeps its disc over the stones in slow half circles
    loop('work', 3.2, lambda t: dict(S, pp=14, cp=34, hp=-6, cy=24 * sin(W * t), py=8 * sin(W * t - .4), hy=20 * sin(W * t + .5), ry=16 + 34 * sin(W * t), rp=-52 - 3 * cos(W * 2 * t), rd=.80, wy=16 + 40 * sin(W * t), wp=-78, ly=-62, lp=-58 + 4 * sin(W * 2 * t), pu=.01 * sin(W * 2 * t))),
    Clip('notice', .95, [(.16, 'out', dict(cp=18, pp=8, hp=12, pu=-.03)), (.34, 'snap', dict(cp=-10, pp=-4, hp=-14, pu=.06, ry=52, rp=-10, wp=40, ly=-58, lp=-20, cr=5)), (.60, 'io', dict(cp=-4, hp=-4)), (.95, 'io', dict(S))], free=.72),
    Clip('swipe', 1.45, [(.30, 'io', dict(cy=52, py=26, cp=2, cr=8, ry=96, rp=-8, rd=.84, wy=128, wp=6, hy=-44, lp=-30, ly=-20, pu=-.02)), (.52, 'io', dict(cy=62, py=32, ry=108, wy=146, rp=-4, hy=-54)), (.70, 'snap', dict(cy=-46, py=-24, cp=14, cr=-7, ry=-34, rp=-18, rd=.92, wy=-62, wp=-4, hy=34, lp=-36, ly=-70)), (.92, 'io', dict(cy=-52, ry=-44, wy=-78, rp=-28)), (1.45, 'io', dict(S))], active=[.54, .70], move=[.44, .70, .95], free=1.20),
    Clip('slap', 1.92, [(.38, 'io', dict(cp=-16, pp=-8, hp=10, ry=26, rp=64, rd=.80, wy=14, wp=112, pu=.06, lp=-20, ly=-58, cy=12)), (.68, 'io', dict(cp=-22, rp=72, wp=124, pu=.08)), (.90, 'snap', dict(cp=38, pp=16, hp=-16, ry=4, rp=-34, rd=.98, wy=4, wp=-42, pu=-.06, lp=-64, cy=-4)), (1.10, 'io', dict(cp=34, pu=-.05)), (1.32, 'io', dict(cp=38, rp=-37)), (1.92, 'io', dict(S))], active=[.76, .92], impact=.91, move=[.56, .90, .85], free=1.66),
    Clip('whirl', 2.5, [(.25, 'io', dict(pu=-.05, cp=16, cy=-30, py=-16, ry=40, rp=-14, rd=.86, wy=60, wp=0, ly=-60, lp=-12, ld=.80)), (.62, 'io', dict(cy=-66, py=-44, ry=2, wy=26, hy=30, pu=-.07)), (.78, 'in', dict(cy=40, py=60, ry=130, wy=150, hy=40)), (1.38, 'lin', dict(cy=40 + 900, py=60 + 900, ry=130 + 900, wy=150 + 900, hy=40 + 900, ly=-60 + 1080, pu=-.02, cp=6)), (1.72, 'out', dict(cy=1086, py=1083, ry=1140, wy=1150, hy=1090, ly=1020, cr=12, cp=10)), (1.98, 'io', dict(cr=-13, cp=20, pr=-5)), (2.2, 'io', dict(cr=7, pr=3)), (2.5, 'io', dict({k: S.get(k, 0) + (1080 if k in ('cy', 'py', 'ry', 'wy', 'hy', 'ly') else 0) for k in ('cy', 'py', 'ry', 'wy', 'hy', 'ly', 'cp', 'cr', 'pr', 'pp', 'pu', 'rp', 'rd', 'wp', 'lp', 'ld', 'hp')}))], active=[.78, 1.38], move=[.74, 1.40, 4.6], free=2.34, plain=True),
    Clip('flinch', .62, [(.07, 'snap', dict(cp=-16, pp=-10, cr=9, hp=-20, hy=14, cy=-16, rp=-16, ry=52, lp=-22, pf=-.03)), (.22, 'io', dict(cp=6, cr=-5, hp=10)), (.62, 'io', dict(S))], free=.46),
    Clip('stagger', .85, [(.10, 'snap', dict(cp=26, pp=12, cr=-9, hp=24, rp=-52, wp=-44)), (.34, 'out', dict(cp=-12, pp=-7, pu=.10, hp=-16, cr=8, ry=64, rp=-40, wp=-60, ly=-70, lp=-44)), (.48, 'snap', dict(pu=.13, cp=-19, pp=-9, hp=12, cr=-3, rp=-58, wp=-80, lp=-62)), (.85, 'io', dict(cp=-17, cr=2, hp=20, hy=8))]),
    loop('kneel', 1.6, lambda t: dict(S, pu=.13 + .008 * sin(W * 2 * t), pp=-9, cp=-17 + 1.5 * sin(W * t), cr=2 + 3 * sin(W * t + .7), hp=20 + 5 * sin(W * 2 * t), hy=8 * cos(W * t), ry=64, rp=-58 + 2 * sin(W * t), wp=-80, ly=-70, lp=-62)),
    Clip('recover', .8, [(0, 'lin', dict(pu=.13, pp=-9, cp=-17, cr=2, hp=20, hy=8, ry=64, rp=-58, wp=-80, ly=-70, lp=-62)), (.28, 'in', dict(pu=-.05, cp=14, pp=6, hp=0, hy=0)), (.45, 'out', dict(pu=.02, cp=-2, pp=0, rp=-26, wp=0)), (.8, 'io', dict(S))], free=.62),
]
K = dict(pu=.13, pp=-9, cp=-17, cr=2, hp=20, hy=8, ry=64, rp=-58, wp=-80, ly=-70, lp=-62)
DOWN = dict(pu=-.16, pp=26, cp=74, cr=16, hp=50, hy=24, cy=10, ry=38, rp=-78, rd=.62, wp=-20, wy=60, ly=-40, lp=-82, ld=.60)
CLIPS += [
    Clip('unbolted', 2.5, [(0, 'lin', dict(K)), (.55, 'io', dict(cr=9, cp=-14, hp=8)), (.82, 'io', dict(cr=-8, cp=-20)), (1.10, 'io', dict(cr=10, cp=-13)), (1.20, 'hold', dict(cr=10)), (1.27, 'snap', dict(cp=-34, pp=-16, hp=-34, pu=.17, rp=-20, lp=-10, ry=86, ly=-86, pf=-.05)), (1.52, 'io', dict(cp=-20, hp=-10, pu=.10)), (1.88, 'in', dict(DOWN, pf=0)), (2.02, 'out', dict(cp=66, hp=40, pu=-.13)), (2.2, 'io', dict(cp=74, hp=52, pu=-.16)), (2.5, 'io', dict(hp=53))], pop=1.20, impact=1.87),
    Clip('fall', 1.7, [(.10, 'snap', dict(cp=-28, pp=-14, cr=14, hp=-30, cy=-24, rp=-6, ry=76, lp=-6, ly=-84)), (.38, 'io', dict(cp=-10, cr=-16, cy=26, py=40, hy=-20, hp=6)), (.66, 'io', dict(cp=4, cr=14, cy=70, py=84, hy=70)), (1.02, 'in', dict(DOWN, py=96, cy=100, hy=110, ry=130, wy=150, ly=52)), (1.15, 'out', dict(cp=66, hp=42, pu=-.13)), (1.32, 'io', dict(cp=74, hp=52, pu=-.16)), (1.7, 'io', dict(hp=53))], pop=.14, impact=1.0),
]


def show(c, t): p = motion.perform(rig, c, 60, .85); return p[min(round(t * 60), len(p) - 1)]


if __name__ == '__main__':
    reset(); arm, P, mesh = model(); print('triangles', sum(len(p.vertices) - 2 for p in mesh.data.polygons))
    if len(sys.argv) > 1:
        import motion; by = {c.name: c for c in CLIPS}; shots = []
        for s in (sys.argv[2] if len(sys.argv) > 2 else 'idle@0@25,idle@0@90,idle@0@180,work@.8@30').split(','):
            n, t, a = s.split('@'); shots.append((f'{n} {t}', (lambda n=n, t=t: set_pose(arm, rig, P, show(by[n], float(t)))), (float(a), 8)))
        preview(sys.argv[1], shots, size=int(sys.argv[3]) if len(sys.argv) > 3 else 300, cols=min(6, len(shots)), target=(0, 0, .95), dist=5.2, samples=8)
    else:
        contact([mesh], .30); bake(arm, rig, P, CLIPS, .85); A = os.path.join(TEX, '..'); export(os.path.join(A, 'Characters', 'Polisher.fbx')); write_events(os.path.join(A, 'Characters', 'PolisherClips.json'), CLIPS)
        q = show(next(c for c in CLIPS if c.name == 'kneel'), .4); R, o, l = rig.solve(q)['chest']; print('bolt front when buckled', (o + R @ np.array([0, .345, 0]) + R @ np.array([0, 0, -1]) * -.39).round(2), R.round(2).tolist())
