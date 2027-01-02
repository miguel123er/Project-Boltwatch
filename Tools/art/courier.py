"""The Courier: City Hall's post, a walking letter box on a ball that shoots mail canisters through a pneumatic tube. Run: python courier.py [preview.png "clip@time@angle,..." size]"""
import sys
import polisher as Q
from polisher import *
import wear
from wear import shell, rivets, tear, moss, weed, cable, letter, hug

S = dict(Lr=.11, Rr=-.11, pp=2, cp=4, hp=2, ry=20, rp=-36, rd=.70, wy=6, wp=-14, ly=-34, lp=-50, ld=.60)
rig = Rig(D, S)
REST = dict(Q.REST)
BALL = .27
W = 2 * math.pi


def canister(at, d, seg=16):
    """One mail canister: a brass-green tube with felt rings at both ends."""
    a, d = np.array(at, float), unit(np.array(d, float)); return [lathe('can', [(.03, -.15), (.050, -.14), (.050, .14), (.03, .15)], a, d, 'patina', seg), lathe('ring', [(.05, -.13), (.064, -.125), (.064, -.085), (.05, -.08)], a, d, 'leather', seg), lathe('ring', [(.05, .08), (.064, .085), (.064, .125), (.05, .13)], a, d, 'leather', seg)]


def model():
    arm, P = build_armature(rig, REST); parts = []
    def put(o, bone): rigid(o, arm, bone); parts.append(o); return o
    X, F, U = np.eye(3); hips, chest, hb = P['pelvis'][1], P['chest'][1], P['head'][1]; G = np.zeros(3)
    # it rolls on one big ball, held by a fender
    put(ball('ball', U * BALL, BALL, 'leather', seg=28), 'foot.L'); [put(lathe(f'band{i}', [(BALL - .004, -.022), (BALL + .010, -.018), (BALL + .010, .018), (BALL - .004, .022)], U * BALL, a, 'steel_rust', 32), 'foot.L') for i, a in enumerate((X, F))]
    put(lathe('fender', [(.235, .30), (.330, .285), (.345, .31), (.335, .38), (.27, .47), (.17, .55), (.12, .60)], G, U, 'patina', 36), 'pelvis'); put(lathe('lip', [(.325, .275), (.358, .285), (.358, .325), (.325, .335)], G, U, 'steel', 36), 'pelvis')
    for i in range(3): d = aim(60 + 120 * i, 0); put(rod(f'fork{i}', d * .30 + U * .40, d * .285 + U * .22, .030, 'steel', seg=10), 'pelvis'); put(ball(f'cast{i}', d * .292 + U * .205, .036, 'steel', seg=12), 'pelvis')
    put(rod('post', hips - U * .10, hips + U * .20, .075, 'pupil', seg=14), 'pelvis'); put(rod('post2', hips + U * .12, chest + U * .05, .070, 'pupil', seg=14), 'spine')
    for i in range(8): put(lathe(f'bellow{i}', [(.085, 0), (.140 - .004 * i, .026), (.085, .052)], hips + U * (-.03 + .050 * i), U, 'steel', 20), 'pelvis' if i < 3 else 'spine')
    # the letter box
    bx = put(lathe('box', [(.10, -.06), (.24, -.05), (.285, -.01), (.285, .60), (.26, .645), (.10, .66)], chest, U, 'post_red', 40, squash=(1, .94)), 'chest'); [put(lathe(f'hoop{z}', [(.28, z), (.302, z + .008), (.302, z + .040), (.28, z + .048)], chest, U, 'patina', 40, squash=(1, .94)), 'chest') for z in (.015, .575)]
    b = chest + F * .255 + U * .345; put(box('door', (.34, .05, .40), chest + F * .248 + U * .32, 'post_red', bev=.02), 'chest'); [put(ball(f'hinge{z}', chest + F * .262 - X * .165 + U * z, .022, 'steel', squash=(1, 1, 1.8), seg=10), 'chest') for z in (.18, .46)]; put(lathe('boss', [(.13, 0), (.13, .03), (.105, .06), (.08, .065)], b, F, 'patina', 24), 'chest'); put(lathe('nut', [(.066, .05), (.066, .12), (.052, .135)], b, F, 'steel', 6), 'chest')
    # air tank and hose on its back, satchel with the next canisters at its left side
    put(rod('tank', chest - F * .33 + U * .05, chest - F * .33 + U * .56, .115, 'enamel_small', seg=20), 'chest'); [put(lathe(f'strap{z}', [(.112, 0), (.122, .004), (.122, .030), (.112, .034)], chest - F * .33 + U * z, U, 'patina', 20), 'chest') for z in (.14, .42)]; put(rod('valve', chest - F * .33 + U * .54, chest - F * .33 + U * .64, .025, 'steel', seg=10), 'chest')
    s0 = chest - X * .345 + F * .02 + U * .12; put(box('satchel', (.13, .30, .30), s0, 'leather', bev=.04), 'chest'); put(box('flap', (.03, .29, .17), s0 - X * .068 + U * .07, 'leather', bev=.012), 'chest'); [put(c, 'chest') for i in range(3) for c in canister(s0 + F * (.09 * i - .09) + U * (.17 + .02 * (i % 2)), U + F * .1 * (i - 1), 12)]
    # head: the cap of the box, with the slot it looks out of
    put(rod('neck', P['neck'][1] - U * .06, hb + U * .04, .09, 'pupil'), 'neck'); put(lathe('cap', [(.20, -.035), (.298, -.03), (.305, .0), (.305, .135), (.345, .15), (.345, .185), (.30, .235), (.19, .29), (.05, .315)], hb, U, 'post_red', 40, squash=(1, .96)), 'head'); put(lathe('trim', [(.305, .11), (.322, .115), (.322, .140), (.305, .145)], hb, U, 'patina', 40, squash=(1, .96)), 'head'); put(ball('knob', hb + U * .325, .042, 'patina', seg=14), 'head')
    put(box('slotrim', (.36, .05, .115), hb + F * .285 + U * .052, 'patina', bev=.02), 'head'); put(box('slot', (.31, .05, .070), hb + F * .294 + U * .052, 'pupil', bev=.018), 'head'); [put(ball(f'eye{s}', hb + F * .314 + X * .068 * s + U * .052, .023, 'eye', seg=14), 'head') for s in (-1, 1)]; put(box('lid', (.37, .09, .016), hb + F * .315 + U * .118, 'patina', body(0, 16, 0), .006), 'head')
    for s, k in (('L', -1), ('R', 1)):
        R, o, l = P[f'upperarm.{s}']; A = R[:, 1]; put(ball(f'sh{s}', o, .105, 'patina'), f'upperarm.{s}'); put(rod(f'up{s}', o + A * .06, o + A * l, .046, 'steel', .040), f'upperarm.{s}')
        R, o, l = P[f'forearm.{s}']; A = R[:, 1]; put(ball(f'el{s}', o, .066, 'steel'), f'forearm.{s}'); put(lathe(f'fo{s}', [(.04, .05), (.068, .09), (.075, .24), (.060, .38), (.04, .41)], o, A, 'post_red', 24), f'forearm.{s}'); put(rod(f'wr{s}', o + A * .36, o + A * .56, .034, 'steel', seg=12), f'forearm.{s}'); R, o, l = P[f'hand.{s}']; put(ball(f'ha{s}', o + R[:, 1] * .09, .062, 'steel'), f'hand.{s}')
    # left hand: three fingers for picking up canisters
    R, o, l = P['hand.L']; A = R[:, 1]; [put(rod(f'fing{i}', o + A * .10 + (R[:, 0] * cos(2.09 * i) + R[:, 2] * sin(2.09 * i)) * .045, o + A * .23 + (R[:, 0] * cos(2.09 * i) + R[:, 2] * sin(2.09 * i)) * .05, .018, 'leather', seg=8), 'hand.L') for i in range(3)]
    # right hand: the tube
    R, o, l = P['weapon']; A = R[:, 1]; B, C = R[:, 0], R[:, 2]; put(lathe('tube', [(.050, -.34), (.095, -.33), (.095, -.10), (.080, -.08), (.080, .50), (.088, .52), (.122, .64), (.126, .66), (.118, .665), (.085, .58)], o, A, 'patina', 28), 'weapon'); put(lathe('bore', [(.02, .575), (.088, .58), (.088, .60), (.02, .605)], o, A, 'pupil', 24), 'weapon'); [put(lathe(f'clamp{z}', [(.078, z), (.098, z + .005), (.098, z + .04), (.078, z + .045)], o, A, 'steel', 24), 'weapon') for z in (.05, .34)]
    put(box('breech', (.12, .20, .05), o - A * .20 + C * .09, 'steel', np.column_stack([B, A, C]), .015), 'weapon'); g = o + A * .20 + C * .085; put(lathe('gauge', [(.03, 0), (.058, .0), (.058, .030), (.05, .040)], g, C, 'steel', 18), 'weapon'); put(lathe('face', [(.01, .03), (.048, .03), (.048, .042), (.01, .044)], g, C, 'eyewhite', 18), 'weapon'); put(box('grip', (.05, .05, .14), o - C * .10, 'leather', np.column_stack([B, A, C]), .015), 'weapon')
    h = [o - A * .33, o - A * .46 - C * .03, o - A * .52 - C * .14, o - A * .46 - C * .24]; [put(rod(f'hose{i}', p, q, .034, 'pupil', seg=10), 'weapon') for i, (p, q) in enumerate(zip(h, h[1:]))]
    # --- what the years did to it
    sq = (1, .94); sides = lambda o, bone: [put(x, bone) for x in (o if isinstance(o, list) else [o])]
    # its front was torn open beside the door: a dark drum, gears and a few loose wires
    d = aim(60, 0) * np.array([1, .94, 1]); t_ = aim(150, 0); hole = chest + d * .285 + U * .225; tear(bx, hole, (.080, .125), 5); sides(lathe('inside', [(.05, .0), (.235, .005), (.235, .58), (.05, .59)], chest, U, 'pupil', 28, squash=sq), 'chest')
    def gear(n, at, r, k, m): return [lathe(n, [(r * .25, -.012), (r, -.012), (r, .012), (r * .25, .012)], at, d, m, 20)] + [box(f'{n}t{i}', (.022, .024, .022), at + (t_ * cos(W * i / k) + U * sin(W * i / k)) * (r + .007), m, np.column_stack([t_ * cos(W * i / k) + U * sin(W * i / k), unit(d), np.cross(t_ * cos(W * i / k) + U * sin(W * i / k), unit(d))]), .003, seg=1) for i in range(k)] + [lathe(n + 'h', [(.014, -.02), (.014, .022), (.008, .026)], at, d, 'steel', 8)]
    sides(gear('ga', chest + d * .252 - t_ * .012 + U * .265, .056, 14, 'patina') + gear('gb', chest + d * .256 + t_ * .030 + U * .172, .036, 10, 'steel_rust'), 'chest')
    for i, (p, q, far, low) in enumerate(((-.045, .19, .05, .09), (-.01, .155, .09, .075), (.03, .215, .06, .12))): a = chest + d * .25 + t_ * p + U * q; sides(cable(f'wire{i}', [a, a + d * .055 + U * .015, a + d * far + t_ * .012 * (i - 1) - U * low], .0065, ('leather', 'rag', 'patina')[i], seg=6), 'chest')
    # foot of the box, a repair plate, the sign with the collection times
    sides(shell('plinth', chest, .285, -180, 179.9, .050, .088, .007, 'steel_rust', sq, nu=40), 'chest'); sides(shell('mend', chest, .285, -152, -108, .36, .56, .008, 'steel_rust', sq), 'chest'); sides(rivets('mr', chest, .293, [(a, h) for a in (-147, -130, -113) for h in (.38, .54)], squash=sq), 'chest')
    sides(shell('frame', chest, .285, 42, 76, .385, .545, .012, 'patina', sq), 'chest'); sides(shell('sign', chest, .285, 45, 73, .40, .53, .015, 'label', sq), 'chest')
    # the lock, the handle of the door, and a hood over its bolt against the rain
    lk = chest + F * .275 + X * .125 + U * .20; sides([lathe('lock', [(.030, 0), (.030, .012), (.020, .018)], lk, F, 'patina', 14), box('keyhole', (.007, .006, .022), lk + F * .018, 'pupil', bev=0)], 'chest'); [sides(lathe(f'dr{a}{h}', [(.010, 0), (.010, .006), (.005, .010)], chest + F * .272 + X * .148 * a + U * h, F, 'steel', 8), 'chest') for a in (-1, 1) for h in (.14, .50)]
    # the cap: a ring of small teeth as on every post box of the city, a seam with bolts, moss where the rain stands, a dent full of weeds
    for i in range(26): a = 360 * i / 26; d = aim(a, 0) * np.array([1, .96, 1]); sides(box(f'tooth{i}', (.036, .022, .026), hb + d * .325 + U * .156, 'post_red', body(a, 0, 0), .005, seg=1), 'head')
    sides(moss('m0', hb + U * .278 - F * .06 + X * .08, (.115, .10, .026)), 'head'); sides(moss('m1', hb + U * .245 - F * .16 - X * .07, (.07, .055, .022)), 'head'); sides(weed('w0', hb + U * .285 - F * .07 + X * .10, 9, .13, 3, (.3, -.2, 0)), 'head')
    # the slot has a flap on two hinges, hanging crooked, and the last letters are still stuck behind it
    [sides(rod(f'fh{s}', hb + F * .318 + X * (.150 * s - .02) + U * .112, hb + F * .318 + X * (.150 * s + .02) + U * .112, .011, 'steel', seg=8), 'head') for s in (-1, 1)]
    sides([letter('l0', hb + F * .20 + X * .215 + U * .050, body(48, 0, 74), .13, .085), letter('l1', hb + F * .175 + X * .235 + U * .045, body(56, 8, 66), .12, .08)], 'head')
    # air from the tank to the tube: one hose over the shoulder, then down the arm
    tk = chest - F * .33 + U * .64; R, o, l = P['upperarm.R']; sides([lathe('cock', [(.030, 0), (.030, .02), (.018, .03)], tk, U, 'patina', 12), rod('wheel', tk + U * .03, tk + U * .045, .045, 'rust', seg=12)], 'chest'); sides(cable('air', [chest - F * .33 + U * .59 + X * .02, chest - F * .36 + U * .62 + X * .12, chest - F * .22 + U * .66 + X * .30, o + U * .13 - F * .03, o + U * .12 + X * .06 + F * .03], .019, 'pupil', .006), 'chest')
    A, B = R[:, 1], R[:, 0]; sides(cable('air2', [o + U * .12 + X * .06 + F * .02, o + A * .16 + U * .08, o + A * .30 + U * .07, o + A * (l - .02) + U * .075], .018, 'pupil'), 'upperarm.R'); sides([lathe(f'cl{h}', [(.050, 0), (.058, .003), (.058, .018), (.050, .021)], o + A * h, A, 'steel', 14) for h in (.18, .32)], 'upperarm.R')
    R, o, l = P['forearm.R']; A = R[:, 1]; up_ = unit(U - A * (A @ U)); sides(cable('air3', [o + up_ * .075, o + A * .12 + up_ * .095, o + A * .28 + up_ * .09, o + A * .42 + up_ * .055], .018, 'pupil'), 'forearm.R'); sides(lathe('cl3', [(.070, .2), (.084, .203), (.084, .222), (.070, .225)], o, A, 'steel', 16), 'forearm.R')
    # shoulders: caps with a bolt; elbows: a pin through the joint
    for s, k in (('L', -1), ('R', 1)):
        o = P[f'upperarm.{s}'][1]; sides(lathe(f'sb{s}', [(.040, .085), (.040, .112), (.030, .120)], o, X * k, 'steel', 6), f'upperarm.{s}'); R, o, l = P[f'forearm.{s}']; sides(rod(f'pin{s}', o - R[:, 0] * .085, o + R[:, 0] * .085, .022, 'rust', seg=8), f'forearm.{s}'); sides(rivets(f'fr{s}', o, .0, []), f'forearm.{s}')
    # the fender: a seam with rivets, a bite out of its edge, mud and grass the ball has picked up
    fd = hug([(.345, .31), (.335, .38), (.27, .47), (.17, .55)]); sides(rivets('fv', G, fd, [(a, h) for a in range(15, 360, 45) for h in (.345,)], 'steel', .015), 'pelvis'); [sides(shell(f'seam{a}', G, fd, a - 2.2, a + 2.2, .315, .53, .006, 'steel_rust', nu=1, nv=6), 'pelvis') for a in (70, 190, 310)]
    sides(moss('m2', G + aim(215, 0) * .25 + U * .475, (.085, .085, .028)), 'pelvis'); sides(weed('w1', G + aim(215, 0) * .25 + U * .48, 7, .10, 8), 'pelvis')
    # letters that stick out of the satchel, one caught under the lip of the fender
    for i, (y_, a, z_) in enumerate(((.10, 12, .19), (.045, -9, .215), (-.11, 20, .18))): sides(letter(f'ls{i}', s0 + F * y_ - X * .035 + U * z_, body(90, 0, a), .11, .10), 'chest')
    sides(letter('lf', G + aim(-40, 0) * .352 + U * .265, body(-40, 14, 22), .13, .085), 'pelvis'); sides([box('buckle', (.012, .05, .06), s0 - X * .088 + U * .005, 'patina', bev=.006), rod('strapb', s0 - X * .083 + U * .10, s0 - X * .075 - U * .13, .018, 'leather', seg=6)], 'chest')
    # the tube: a seam, a scratched ring where the canisters go in, a spare one clipped under it
    R, o, l = P['weapon']; A = R[:, 1]; B, C = R[:, 0], R[:, 2]; sides([lathe('ring2', [(.118, .628), (.134, .634), (.134, .652), (.120, .658)], o, A, 'steel', 28)] + [lathe(f'tb{i}', [(.012, 0), (.012, .008), (.006, .012)], o + A * .36 + (B * cos(W * i / 8) + C * sin(W * i / 8)) * .096, B * cos(W * i / 8) + C * sin(W * i / 8), 'steel', 8) for i in range(8)] + canister(o + A * .19 - C * .135, A, 12) + [lathe(f'clip{h}', [(.052, 0), (.070, .003), (.070, .018), (.052, .021)], o + A * h - C * .135, A, 'steel_rust', 14) for h in (.155, .215)] + [rod('rail', o + A * .05 - C * .09, o + A * .33 - C * .09, .014, 'steel', seg=8)], 'weapon')
    return arm, P, join(parts, 'Courier')


def loop(name, L, fn, **e): return Clip(name, L, fn=fn, loop=True, **e)
def roll(pf=0, pr=0): return lambda t: dict(S, pp=2 + pf * .9, cp=4 + pf * .6, pr=pr * .9, cr=pr * .8, hp=2 - pf * .6, pu=.010 * sin(W * 2 * t), rp=-36 + 3 * sin(W * t), ry=20 + 2 * sin(W * t + 1), lp=-50 - pf * .5 + 3 * sin(W * t + 2), wp=-14 + 3 * sin(W * t + .6), hy=4 * sin(W * t))
AIM = dict(ry=7, rp=-3, rd=.80, wy=0, wp=0, cp=-3, pp=-4, hp=4, cy=-4, hy=4, ly=18, lp=-16, ld=.62)
KICK = dict(cp=-17, pp=-9, rp=7, rd=.62, wp=13, hp=-7, pf=-.05)
def shots(at, L, free): 
    k = [(.34, 'io', dict(AIM, pu=-.02)), (.62, 'io', dict(AIM, cp=3, pp=0, rd=.84))]
    for i, t in enumerate(at): k += [(t - .005, 'io', dict(AIM, cp=5, pp=1, rd=.86, pf=0)), (t + .07, 'snap', dict(KICK)), (t + .30, 'io', dict(AIM, pf=0))]
    return Clip(('volley' if len(at) > 1 else 'shot'), L, k + [(L, 'io', dict(S, pf=0))], heaves=list(at), free=free)
CLIPS = [
    loop('idle', 2.2, roll()), loop('walk', 1.6, roll(10), speed=2.4), loop('walk_back', 1.6, roll(-10), speed=1.9), loop('walk_left', 1.6, roll(1, -10), speed=1.6), loop('walk_right', 1.6, roll(1, 10), speed=1.6),
    # on its round: looks along the doors, left and right, and taps the tube
    loop('work', 4.0, lambda t: dict(S, hy=38 * sin(W * t), cy=16 * sin(W * t - .5), hp=4 + 4 * sin(W * 2 * t), cp=6 + 2 * sin(W * 2 * t), rp=-44, wp=-34 + 4 * sin(W * 2 * t), lp=-58 + 5 * sin(W * 3 * t), ly=-20, pu=.012 * sin(W * 2 * t))),
    Clip('notice', .95, [(.14, 'out', dict(cp=12, hp=10, pu=-.03)), (.32, 'snap', dict(cp=-9, pp=-5, hp=-12, pu=.07, rp=-12, wp=30, ly=-62, lp=-10)), (.60, 'io', dict(cp=-4, hp=-2, pu=0)), (.95, 'io', dict(S))], free=.72),
    shots((1.02,), 1.75, 1.45), shots((1.02, 1.50, 1.98), 2.75, 2.40),
    # empty: breaks the tube down, takes the next canisters out of the satchel, pushes them in one after the other
    Clip('reload', 3.0, [(.30, 'io', dict(cp=16, pp=5, hp=22, hy=-14, ry=-6, rp=-32, rd=.58, wy=-34, wp=44, ly=-64, lp=-34, ld=.52)), (.62, 'io', dict(ly=-74, lp=-50, ld=.46, hy=-34, cy=-10)), (.95, 'io', dict(ly=-4, lp=2, ld=.56, hy=-8, cy=2)), (1.10, 'snap', dict(ly=2, lp=-14, cp=20)), (1.42, 'io', dict(ly=-74, lp=-50, ld=.46, hy=-34, cy=-10, cp=15)), (1.75, 'io', dict(ly=-4, lp=2, ld=.56, hy=-8, cy=2)), (1.90, 'snap', dict(ly=2, lp=-14, cp=20)), (2.25, 'io', dict(cp=6, hy=0, hp=6)), (2.42, 'snap', dict(wp=-16, wy=6, rp=-34, cp=-4, hp=0)), (3.0, 'io', dict(S))], heaves=[1.08, 1.88, 2.40], free=2.70),
    # anyone too close gets the tube in the ribs
    Clip('shove', 1.45, [(.34, 'io', dict(cy=44, py=20, cp=0, ry=74, rp=-22, rd=.66, wy=62, wp=8, hy=-36, ly=-30, lp=-24)), (.52, 'io', dict(cy=50, py=24, ry=80, wy=70, hy=-42)), (.68, 'snap', dict(cy=-34, py=-20, cp=12, ry=-26, rp=-14, rd=.90, wy=-58, wp=0, hy=26, pf=.10)), (.90, 'io', dict(cy=-38, ry=-32, wy=-66)), (1.45, 'io', dict(S, pf=0))], active=[.54, .69], move=[.46, .70, .55], free=1.18),
    Clip('flinch', .62, [(.07, 'snap', dict(cp=-16, pp=-10, cr=9, hp=-20, hy=14, cy=-16, rp=-20, ry=40, lp=-22, pf=-.03)), (.22, 'io', dict(cp=6, cr=-5, hp=10)), (.62, 'io', dict(S, pf=0))], free=.46),
]
CLIPS += [c for c in Q.CLIPS if c.name in ('stagger', 'kneel', 'recover', 'unbolted', 'fall')]


def show(c, t): p = motion.perform(rig, c, 60, .85); return p[min(round(t * 60), len(p) - 1)]


if __name__ == '__main__':
    reset(); arm, P, mesh = model(); print('triangles', sum(len(p.vertices) - 2 for p in mesh.data.polygons))
    if len(sys.argv) > 1:
        by = {c.name: c for c in CLIPS}; pics = []
        for s in (sys.argv[2] if len(sys.argv) > 2 else 'idle@0@25,idle@0@90,idle@0@180,work@.8@30').split(','):
            n, t, a = s.split('@'); pics.append((f'{n} {t}', (lambda n=n, t=t: set_pose(arm, rig, P, show(by[n], float(t)))), (float(a), 8)))
        preview(sys.argv[1], pics, size=int(sys.argv[3]) if len(sys.argv) > 3 else 300, cols=min(6, len(pics)), target=(0, 0, .95), dist=5.2, samples=8)
    else:
        contact([mesh], .30); bake(arm, rig, P, CLIPS, .85); A = os.path.join(TEX, '..'); export(os.path.join(A, 'Characters', 'Courier.fbx')); write_events(os.path.join(A, 'Characters', 'CourierClips.json'), CLIPS)
        reset(); o = join(canister((0, 0, 0), (0, 1, 0), 18), 'Canister'); contact([o], .1); export(os.path.join(A, 'World', 'Canister.fbx'), anim=False)
