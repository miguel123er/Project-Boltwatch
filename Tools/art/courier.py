"""The Courier: City Hall's post, a walking letter box on a ball that shoots mail canisters through a pneumatic tube. Run: python courier.py [preview.png "clip@time@angle,..." size]"""
import sys
import polisher as Q
from polisher import *

S = dict(Lr=.11, Rr=-.11, pp=2, cp=4, hp=2, ry=20, rp=-36, rd=.70, wy=6, wp=-14, ly=-34, lp=-50, ld=.60)
rig = Rig(D, S)
REST = dict(Q.REST)
BALL = .27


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
    put(lathe('box', [(.10, -.06), (.24, -.05), (.285, -.01), (.285, .60), (.26, .645), (.10, .66)], chest, U, 'post_red', 40, squash=(1, .94)), 'chest'); [put(lathe(f'hoop{z}', [(.28, z), (.302, z + .008), (.302, z + .040), (.28, z + .048)], chest, U, 'patina', 40, squash=(1, .94)), 'chest') for z in (.015, .575)]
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
    return arm, P, join(parts, 'Courier')


W = 2 * math.pi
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
