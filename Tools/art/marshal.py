"""The Grand Marshal: led the centennial parade and never stopped. A tall drum major in a rusted frock coat, a barrel organ on its back and a mace as long as a man.
Every attack is written in beats of B seconds: the mace goes up on beat one and lands on beat two. The finale counts three and lands on four.
Run: python marshal.py [preview.png "clip@time@angle,..." size]"""
import sys
from rig import *
import motion

B = .70                                                    # one beat, as the movements are written. The game plays them faster in the later stages
D = dict(hip=1.12, pelvis=.16, spine=.26, chest=.62, neck=.09, head=.30, neckf=.04, shoulder=.50, hipw=.21, upper=.62, fore=.56, palm=.16, thigh=.54, shin=.50, ankle=.15, foot=.36, ball=.20, heel=.18, grip2=.42, weapon=1.3)
STANCE = dict(pp=2, cp=-4, hp=-2, Lr=-.04, Rr=.04, Lf=.08, Rf=-.10, Ly=-8, Ry=14, ry=34, rp=-38, rd=.98, wy=4, wp=78, ly=-42, lp=-52, ld=.92)
rig = Rig(D, STANCE)
REST = dict({k: 0.0 for k in PARAMS}, ry=62, rp=-38, rd=1.15, wy=0, wp=0, ly=-62, lp=-38, ld=1.15)
TIP = 1.62                                                 # metres from the hand to the middle of the mace's head


def model():
    arm, P = build_armature(rig, REST); parts = []
    def put(o, bone): rigid(o, arm, bone); parts.append(o); return o
    X, F, U = np.eye(3); hips, chest, hb = P['pelvis'][1], P['chest'][1], P['head'][1]
    # hips, and the skirt of a frock coat that rust has eaten short
    put(lathe('hip', [(.16, -.14), (.27, -.10), (.31, .0), (.30, .10), (.22, .16)], hips, U, 'steel_rust', 32, squash=(1, .80)), 'pelvis')
    put(lathe('skirt', [(.29, .13), (.34, .10), (.40, -.04), (.47, -.24), (.485, -.33), (.45, -.33), (.37, -.06), (.28, .08)], hips, U, 'post_red', 40, squash=(1, .84)), 'pelvis')
    put(lathe('hem', [(.44, -.345), (.495, -.34), (.50, -.30), (.46, -.295)], hips, U, 'rust', 40, squash=(1, .84)), 'pelvis')
    put(lathe('belt', [(.29, .10), (.335, .105), (.335, .17), (.29, .175)], hips, U, 'leather', 32, squash=(1, .80)), 'pelvis'); put(box('buckle', (.16, .04, .11), hips + F * .265 + U * .137, 'patina', bev=.02), 'pelvis')
    for i in range(5): put(lathe(f'bellow{i}', [(.14, 0), (.215 - .006 * i, .03), (.14, .06)], hips + U * (.16 + .056 * i), U, 'steel', 22, squash=(1, .82)), 'pelvis' if i < 2 else 'spine')
    # the coat: narrow at the waist, a barrel of a chest, two rows of buttons
    put(lathe('coat', [(.20, -.05), (.29, -.02), (.35, .14), (.43, .36), (.455, .50), (.42, .60), (.30, .68), (.16, .71)], chest, U, 'post_red', 40, squash=(1, .74)), 'chest')
    for h, r in ((.0, .302), (.60, .425)): put(lathe(f'band{h}', [(r - .02, -.03), (r + .016, -.02), (r + .016, .02), (r - .02, .03)], chest + U * h, U, 'patina', 40, squash=(1, .74)), 'chest')
    for s in (-1, 1):
        for i in range(4): h = .10 + .115 * i; put(ball(f'button{s}{i}', chest + X * s * (.10 + .022 * i) + F * (.262 + .018 * i) + U * h, .030, 'patina', seg=10), 'chest')
    # behind the gorget: the works that keep its time
    put(box('recess', (.40, .08, .22), chest + F * .30 + U * .53, 'pupil', bev=.03), 'chest')
    for i in range(3): c = chest + F * .325 + U * .46 + X * .11 * (i - 1); put(rod(f'reed{i}', c, c + U * (.15 if i == 1 else .12), .030, 'core', seg=10, cap=.9), 'chest')
    put(lathe('collar', [(.15, .66), (.21, .665), (.225, .74), (.20, .79), (.14, .80)], chest, U, 'patina', 28, squash=(1, .9)), 'chest')
    # the barrel organ on its back, five pipes of falling height, and the crank nobody turns
    ob = chest - F * .40 + U * .30; put(box('organ', (.56, .26, .52), ob, 'steel_rust', bev=.05), 'chest'); put(box('lid', (.60, .30, .05), ob + U * .27, 'patina', bev=.02), 'chest')
    for i in range(5): x = -.22 + .11 * i; put(rod(f'pipe{i}', ob + X * x + U * .26 - F * .04, ob + X * x + U * (1.12 - .17 * i) - F * .04, .045, 'patina' if i % 2 == 0 else 'rust', seg=12), 'chest'); put(lathe(f'lip{i}', [(.03, 0), (.058, .01), (.058, .04), (.03, .05)], ob + X * x + U * (1.08 - .17 * i) - F * .04, U, 'steel', 12), 'chest')
    put(rod('axle', ob + X * .28, ob + X * .40, .025, 'steel', seg=8), 'chest'); put(rod('crank', ob + X * .40, ob + X * .40 - U * .17, .020, 'steel', seg=8), 'chest'); put(rod('handle', ob + X * .40 - U * .17, ob + X * .50 - U * .17, .028, 'leather', seg=8), 'chest')
    at = chest + U * .66 - F * .06 - X * .30; r_ = (.17, .16, .04); put(sdf_mesh('moss', lambda p: ellipsoid(p, at, r_) + .012 * np.sin(p[:, 0] * 60 + 2 * np.sin(p[:, 1] * 41)) * np.sin(p[:, 1] * 53), at - np.array(r_) * 1.5, at + np.array(r_) * 1.5, 'moss', .016), 'chest')
    # head: a tin officer's face, a moustache of two brass horns, a bare dented crown under the hat
    put(rod('neck', P['neck'][1] - U * .06, hb + U * .05, .085, 'steel'), 'neck')
    put(lathe('face', [(.10, -.02), (.165, .0), (.185, .06), (.185, .20), (.17, .25), (.12, .30), (.03, .32)], hb, U, 'enamel_small', 32), 'head'); put(lathe('crown', [(.17, .23), (.175, .25), (.13, .32), (.03, .345)], hb, U, 'steel_rust', 28), 'head')
    put(box('slot', (.27, .06, .075), hb + F * .165 + U * .155, 'pupil', bev=.03), 'head'); [put(ball(f'eye{s}', hb + F * .190 + X * .062 * s + U * .155, .028, 'eye', seg=14), 'head') for s in (-1, 1)]
    put(box('jaw', (.20, .10, .07), hb + F * .135 + U * .005, 'steel', bev=.03), 'head')
    for s in (-1, 1): a = hb + F * .185 + U * .075 + X * s * .02; put(rod(f'tash{s}', a, a + X * s * .16 - U * .05 + F * .02, .030, 'patina', .012, seg=10), 'head'); put(rod(f'tash_{s}', a + X * s * .16 - U * .05 + F * .02, a + X * s * .24 + U * .03 + F * .0, .013, 'patina', .006, seg=8), 'head')
    # arms: red sleeves, long grey gauntlets
    for s, k in (('L', -1), ('R', 1)):
        R, o, l = P[f'upperarm.{s}']; A = R[:, 1]; put(ball(f'sh{s}', o, .155, 'patina'), f'upperarm.{s}'); put(rod(f'up{s}', o + A * .08, o + A * l, .092, 'post_red', .080), f'upperarm.{s}')
        R, o, l = P[f'forearm.{s}']; A = R[:, 1]; put(ball(f'el{s}', o, .105, 'steel'), f'forearm.{s}'); put(lathe(f'fo{s}', [(.06, .05), (.155, .09), (.135, .18), (.105, .40), (.09, .52), (.05, .54)], o, A, 'rag', 26), f'forearm.{s}'); put(lathe(f'cuff{s}', [(.14, .07), (.168, .075), (.168, .11), (.14, .115)], o, A, 'patina', 26), f'forearm.{s}')
        R, o, l = P[f'hand.{s}']; put(ball(f'ha{s}', o + R[:, 1] * .11, .10, 'rag', squash=(1, 1, .9)), f'hand.{s}')
        # the fringe of the left epaulette went long ago; only its board is left
        q = P[f'upperarm.{s}'][1] + U * .13 + X * k * .03
        if k < 0: put(lathe('board', [(.04, .05), (.15, .035), (.185, .0), (.17, -.025), (.05, -.025)], q, U, 'rust', 24), f'clavicle.{s}')
        # legs: dark breeches, boots to the knee
        R, o, l = P[f'thigh.{s}']; A = R[:, 1]; put(ball(f'hj{s}', o, .13, 'steel'), f'thigh.{s}'); put(lathe(f'th{s}', [(.07, .03), (.135, .07), (.13, .36), (.10, .50), (.06, .52)], o, A, 'cloth_trousers', 24), f'thigh.{s}')
        R, o, l = P[f'shin.{s}']; A = R[:, 1]; put(ball(f'kn{s}', o + F * .02, .105, 'patina'), f'shin.{s}'); put(lathe(f'bt{s}', [(.07, .04), (.135, .07), (.125, .18), (.105, .36), (.12, .47), (.07, .50)], o, A, 'leather', 24), f'shin.{s}'); put(lathe(f'top{s}', [(.12, .05), (.15, .055), (.15, .10), (.12, .105)], o, A, 'patina', 24), f'shin.{s}')
        o = P[f'foot.{s}'][1]; put(box(f'boot{s}', (.23, .52, .17), o + F * .09 - U * .065, 'leather', bev=.06, taper=1.04), f'foot.{s}'); put(box(f'sole{s}', (.245, .54, .035), o + F * .09 - U * .135, 'steel_rust', bev=.012), f'foot.{s}')
    # the mace: oak shaft, brass ferrules, a head like a pineapple, a steel spike at the heel
    R, o, l = P['weapon']; A = R[:, 1]
    put(rod('shaft', o - A * .42, o + A * 1.46, .034, 'wood', .030, seg=12), 'weapon'); put(rod('heel', o - A * .56, o - A * .40, .020, 'steel', .044, seg=10), 'weapon')
    for h in (-.12, .14, .95, 1.38): put(lathe(f'ferrule{h}', [(.03, 0), (.048, .006), (.048, .05), (.03, .056)], o + A * h, A, 'patina', 14), 'weapon')
    put(lathe('head', [(.04, 1.42), (.11, 1.46), (.165, 1.56), (.175, 1.64), (.14, 1.74), (.07, 1.80), (.03, 1.81)], o, A, 'patina', 24), 'weapon'); put(lathe('knop', [(.03, 1.80), (.06, 1.83), (.05, 1.88), (.015, 1.93)], o, A, 'steel', 14), 'weapon')
    for i in range(8): d = R[:, 0] * cos(W * i / 8) + R[:, 2] * sin(W * i / 8); put(ball(f'stud{i}', o + A * 1.62 + d * .17, .034, 'steel', seg=8), 'weapon')
    body_ = join(parts, 'Marshal')
    # What the wrench can tear off, each its own object: the gorget over its works, the right epaulette, the tall hat
    g = [box('gorget', (.52, .07, .30), chest + F * .335 + U * .53, 'patina', bev=.05)] + [lathe(f'gb{s}{h}', [(.034, 0), (.034, .03), (.024, .042)], chest + F * .365 + U * h + X * .20 * s, F, 'steel', seg=6) for s in (-1, 1) for h in (.43, .63)]
    g.append(lathe('boss', [(.09, 0), (.09, .02), (.06, .04), (.02, .045)], chest + F * .365 + U * .53, F, 'steel_rust', 16))
    for x in g: rigid(x, arm, 'chest')
    gorget = join(g, 'Gorget')
    q = P['upperarm.R'][1] + U * .13 + X * .03; e = [lathe('ep', [(.04, .06), (.16, .04), (.20, .0), (.185, -.03), (.05, -.03)], q, U, 'patina', 26)] + [rod(f'fr{i}', q + aim(30 * i, 0) * .175 - U * .02, q + aim(30 * i, 0) * .19 - U * .15, .016, 'rag', seg=6) for i in range(12)]
    for x in e: rigid(x, arm, 'clavicle.R')
    ep = join(e, 'Epaulette')
    hc = hb - F * .005; h = [lathe('hat', [(.12, .215), (.195, .22), (.19, .40), (.215, .62), (.23, .66), (.20, .68), (.05, .69)], hc, U, 'leather', 34), lathe('hband', [(.19, .225), (.204, .23), (.204, .275), (.19, .28)], hc, U, 'patina', 34), lathe('rim', [(.21, .625), (.24, .63), (.242, .665), (.22, .675)], hc, U, 'patina', 34),
         lathe('peak', [(.02, .0), (.185, .004), (.19, .018), (.02, .022)], hb + F * .09 + U * .218, unit(U + F * -.28), 'pupil', 28)]
    sh = [(-.075, .09), (.075, .09), (.075, .0), (.042, -.07), (0, -.10), (-.042, -.07), (-.075, .0)]; o0 = hb + F * .197 + U * .44; h.append(mesh_obj('badge', [o0 + X * x + U * y for x, y in sh] + [o0 + F * .024 + X * x * .82 + U * y * .82 for x, y in sh], [tuple(range(7)), tuple(range(7, 14))] + [(i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i) for i in range(7)], 'patina', smooth=False))
    pl = [hb + F * .17 + U * .72, hb + F * .19 + U * .86, hb + F * .16 + U * .99 + X * .03, hb + F * .07 + U * 1.07 + X * .08, hb - F * .03 + U * 1.09 + X * .14]; h += [ball(f'plume{i}', p, r, 'rag', squash=(1, 1, 1.3), seg=14) for i, (p, r) in enumerate(zip(pl, (.045, .066, .064, .052, .036)))]; h.append(lathe('socket', [(.03, 0), (.046, .01), (.04, .08), (.02, .085)], hb + F * .17 + U * .655, U, 'steel', 14))
    for s in (-1, 1): h.append(rod(f'strap{s}', hb + X * s * .188 + U * .23, hb + F * .13 + X * s * .10 - U * .02, .011, 'leather', seg=8))
    for x in h: rigid(x, arm, 'head')
    hat = join(h, 'Shako')
    return arm, P, [body_, gorget, ep, hat]


W = 2 * math.pi
S = {'STANCE': 1}; s0 = STANCE
def loop(name, L, fn, **e): return Clip(name, L, fn=fn, loop=True, **e)
def still(t): return dict(s0, pu=.010 * sin(W * t), cp=-4 + 1.2 * sin(W * t), hy=5 * sin(W * t), rp=-38 + 1.5 * sin(W * t + .6), wp=78 + 2 * sin(W * t + 1), lp=-52 + 2 * sin(W * t + .4))
def conduct(t):
    """Its old job, four beats to the bar: the mace bounces on every beat, the free hand draws the bar, the knees mark time."""
    b = 4 * t; k = abs(sin(math.pi * b)); bar = sin(W * t)
    return dict(s0, cp=-6 + 3 * k, cy=8 * bar, hy=16 * bar, hp=-4 + 4 * k, pu=-.03 + .03 * k, ry=30 + 10 * bar, rp=8 + 30 * k, rd=.92, wy=-6, wp=62 + 24 * k, ly=-52 - 14 * bar, lp=-4 + 16 * cos(W * 2 * t), ld=.86,
                Lu=.16 * max(0, sin(W * 2 * t)) ** 2, Ru=.16 * max(0, -sin(W * 2 * t)) ** 2)
def pump(t, a, s): return dict(ry=32, rd=.95, rp=-22 + 16 * cos(2 * a), wy=2, wp=82 + 6 * cos(2 * a), ly=-46, lp=-50 + 16 * cos(a), ld=.9, cp=-5, hp=-3)

UP = dict(cp=-10, cy=14, ry=30, rp=62, rd=.96, wy=10, wp=100, hp=-6, pu=.02, ly=-52, lp=-30, Rf=-.28)
CUT = dict(cp=38, cy=-18, pp=12, pu=-.24, pf=.18, ry=-8, rp=-40, rd=1.25, wy=-20, wp=-25, hp=10, Lf=.55, Rf=-.28, ly=-70, lp=-40)
K = dict(pp=10, cp=30, hp=36, pu=-.52, Lf=.48, Rf=-.50, Rp=40, Ru=.05, ry=40, rp=-56, rd=1.05, wy=30, wp=-10, ly=-46, lp=-60)
CLIPS = [
    loop('idle', 2.8, still), loop('work', 4 * B, conduct),
    # the march: one footfall to the beat
    Clip('walk', 2 * B, fn=gait(rig, 1.25, .30, 0, .030, .045, -2, 7, .60, pump, False, 8, 16), loop=True, speed=1.25 / .60 / (2 * B)),
    Clip('walk_back', 2 * B, fn=gait(rig, .90, .20, 180, .025, .04, 2, 4, .60, pump), loop=True, speed=.90 / .60 / (2 * B)),
    Clip('walk_left', 2 * B, fn=gait(rig, .72, .18, -90, .025, .035, 0, 3, .60, pump), loop=True, speed=.72 / .60 / (2 * B)),
    Clip('walk_right', 2 * B, fn=gait(rig, .72, .18, 90, .025, .035, 0, 3, .60, pump), loop=True, speed=.72 / .60 / (2 * B)),
    # sees you, salutes with the mace, and raps the new time on the stones
    Clip('notice', 3 * B, [(.35, 'io', dict(hy=0, hp=6, cp=2)), (B, 'back', dict(UP, cy=0, rp=70, wp=92, hp=-12)), (1.22, 'io', dict(rp=66)), (2 * B, 'in', dict(cp=6, cy=0, ry=24, rp=-44, rd=1.0, wy=0, wp=86, pu=-.06, hp=4)), (1.6, 'out', dict(pu=-.02)), (3 * B, 'io', dict(S))], impact=2 * B, free=1.9),
    # cut: up on one, down across the body on two
    Clip('cut', 3 * B, [(.42, 'io', dict(cp=6, pu=-.05, ry=40, rp=-22, wp=62)), (B, 'back', dict(UP)), (1.22, 'io', dict(cp=-14, rp=68, wp=112)), (2 * B, 'in', dict(CUT)), (1.52, 'out', dict(cp=41, pu=-.27)), (1.82, 'io', dict(cp=38, pu=-.24)), (3 * B, 'io', dict(S))], active=[1.29, 1.45], impact=2 * B, move=[1.12, 1.40, .9], free=1.95),
    # back: out of the cut and straight back across, one beat later
    Clip('back', 2 * B, [(0, 'lin', dict(CUT)), (.40, 'io', dict(cy=-44, py=-14, ry=-52, rp=-12, rd=1.1, wy=-112, wp=6, cp=12, pu=-.12, pp=4, pf=.18, hp=0)), (B, 'in', dict(cy=40, py=14, ry=60, rp=-12, rd=1.25, wy=80, wp=0, cp=14)), (.84, 'out', dict(cy=50, ry=74, wy=102)), (1.05, 'io', dict(cy=48)), (2 * B, 'io', dict(S))], active=[.55, .74], impact=-1, move=[.40, .70, .6], free=1.25),
    # thrust: the free hand points at you on one, the heel of the mace comes forward on two
    Clip('thrust', 3 * B, [(B, 'back', dict(cy=40, py=16, cp=4, ry=82, rp=-20, rd=.55, wy=0, wp=4, ly=-8, lp=6, ld=1.12, pu=-.10, Rf=-.45, hy=-32)), (1.25, 'io', dict(cy=46, rd=.50)), (2 * B, 'in', dict(cy=-30, py=-12, cp=20, ry=2, rp=-8, rd=1.30, wy=0, wp=2, ly=-70, lp=-40, ld=.8, pf=.30, pu=-.20, Lf=.75, hy=22)), (1.55, 'out', dict(cy=-33)), (1.8, 'io', dict(cy=-30)), (3 * B, 'io', dict(S))],
         active=[1.30, 1.46], impact=-1, move=[1.18, 1.40, 1.7], free=1.9),
    # stamp: knee up on one, boot down on two. For whoever hugs its legs
    Clip('stamp', 3 * B, [(B, 'back', dict(Ru=.55, Rf=.15, Rp=-14, px=-.10, cr=-7, cp=-8, pu=.03, ry=30, rp=20, wp=88, rd=.9)), (1.27, 'io', dict(Ru=.62, cp=-10)), (2 * B, 'in', dict(Ru=0, Rf=.12, Rp=0, px=.04, cr=2, cp=16, pu=-.20, rp=-45, wp=80)), (1.75, 'io', dict(cp=12, pu=-.16)), (3 * B, 'io', dict(S))], active=[1.36, 1.46], impact=2 * B, move=[0, 0, 0], free=1.9),
    # lunge: levels the mace like a lance on one, crosses the square and cuts low on two
    Clip('lunge', 3 * B, [(B, 'back', dict(cp=22, pp=10, pu=-.22, cy=50, py=20, ry=95, rp=-25, rd=1.0, wy=140, wp=0, Rf=-.55, hp=-12, ly=-20, lp=-20)), (1.22, 'io', dict(cy=58)), (2 * B, 'in', dict(cy=-40, py=-16, cp=18, ry=-20, rp=-30, rd=1.28, wy=-40, wp=-10, pu=-.24, Lf=.7, Rf=.2)), (1.55, 'out', dict(cy=-58, ry=-55, wy=-95)), (1.8, 'io', dict(cy=-56)), (3 * B, 'io', dict(S))],
         active=[1.28, 1.46], impact=-1, move=[.95, 1.40, 3.6], free=1.95),
    # finale: both hands, the mace counts one, two, three over its head and comes down on four. Then it is spent
    Clip('finale', 6 * B, [(B, 'back', dict(cp=-12, pu=.03, ry=10, rp=66, rd=.98, wy=0, wp=96, lg=1, hp=-10, Rf=-.35)), (1.05, 'io', dict(rp=56, wp=82, cp=-7)), (2 * B, 'back', dict(rp=70, wp=104, cp=-15)), (1.75, 'io', dict(rp=58, wp=84, cp=-9)), (3 * B, 'back', dict(rp=74, wp=118, cp=-20, pu=.05, hp=-16)), (2.62, 'io', dict(rp=76, wp=124, cp=-23)),
                           (4 * B, 'in', dict(cp=46, pp=22, pu=-.36, pf=.28, ry=0, rp=-46, rd=1.28, wy=0, wp=-22, hp=16, Lf=.7)), (2.92, 'out', dict(cp=49, pu=-.39)), (3.75, 'io', dict(cp=44, pu=-.34, hp=24)), (6 * B, 'io', dict(S))], active=[2.70, 2.86], impact=4 * B, heaves=[B, 2 * B, 3 * B], move=[2.5, 2.8, 1.0], free=4.05),
    Clip('flinch', .55, [(.08, 'out', dict(cp=-8, cy=16, hp=-12, pf=-.05, rp=-30)), (.55, 'io', dict(S))]),
    Clip('stagger', 1.1, [(.18, 'out', dict(cp=-20, hp=-22, pf=-.18, rp=-10, lp=-10, ly=-70, ry=70, wp=40)), (.75, 'in', dict(K)), (.88, 'out', dict(pu=-.56, cp=34)), (1.1, 'io', dict(pu=-.52, cp=30))]),
    loop('kneel', 2.0, lambda t: dict(K, cp=30 + 1.5 * sin(W * t), hp=36 + 2 * sin(W * t), hy=5 * sin(2 * W * t))),
    # a part comes off
    Clip('unbolted', 2.1, [(0, 'lin', dict(K)), (.35, 'io', dict(cp=36, cy=-4)), (.55, 'io', dict(cp=33, cy=10)), (.80, 'io', dict(cp=37, cy=-6)), (1.0, 'io', dict(cp=34, cy=8)), (1.22, 'snap', dict(cp=-6, hp=-20, pf=-.13, cy=0, lp=-30, ly=-75)), (1.6, 'io', dict(cp=12, hp=10, pu=-.42)), (2.1, 'io', dict(cp=18, pu=-.38, hp=14))], pop=1.20),
    # the new tune: up, and three raps on the stones, each one a beat of the faster time
    Clip('enrage', 2.6, [(0, 'lin', dict(K, cp=18, pu=-.38, hp=14)), (.6, 'io', dict(S, cp=10, pu=-.10)), (1.0, 'back', dict(cp=-14, hp=-18, ry=26, rp=30, rd=.95, wy=0, wp=88, pu=.02)), (1.2, 'in', dict(rp=-42, cp=4, pu=-.05)), (1.45, 'out', dict(rp=20, cp=-10)), (1.65, 'in', dict(rp=-42, cp=4)), (1.90, 'out', dict(rp=22, cp=-12)), (2.1, 'in', dict(rp=-42, cp=4)), (2.6, 'io', dict(S))], heaves=[1.2, 1.65, 2.1], impact=1.0),
    Clip('death', 3.6, [(0, 'lin', dict(K)), (.35, 'io', dict(cp=36, cy=-6)), (.70, 'io', dict(cp=32, cy=8)), (1.0, 'io', dict(cp=36, cy=-4)), (1.22, 'snap', dict(cp=2, hp=-26, cy=0)), (1.9, 'io', dict(cp=10, hp=-18, hy=10, rp=30, wp=90, ry=30)), (2.9, 'in', dict(cp=62, pp=34, hp=70, hy=6, pu=-.66, pf=.18, rp=-70, ry=40, rd=.95, wp=3, lp=-72, ly=-36, ld=.95)), (3.05, 'out', dict(cp=58, hp=66)), (3.3, 'io', dict(cp=62, hp=72)), (3.6, 'io', dict(cp=61))], pop=1.20, impact=2.9),
]
# anything else that ends it (a canister, say) plays the same end
CLIPS.append(Clip('fall', 3.6, list(CLIPS[-1].keys), pop=1.20, impact=2.9))


def show(c, t): p = motion.perform(rig, c, 60, 1.5); return p[min(round(t * 60), len(p) - 1)]


if __name__ == '__main__':
    reset(); arm, P, meshes = model(); print('triangles', sum(len(p.vertices) - 2 for m in meshes for p in m.data.polygons))
    if len(sys.argv) > 1:
        by = {c.name: c for c in CLIPS}; shots = []
        for s in (sys.argv[2] if len(sys.argv) > 2 else 'idle@0@25,idle@0@90,idle@0@180,work@.5@30').split(','):
            n, t, a = s.split('@'); shots.append((f'{n} {t}', (lambda n=n, t=t: set_pose(arm, rig, P, show(by[n], float(t)))), (float(a), 8)))
        preview(sys.argv[1], shots, size=int(sys.argv[3]) if len(sys.argv) > 3 else 300, cols=min(6, len(shots)), target=(0, 0, 1.55), dist=8.6, samples=8)
    else:
        contact(meshes, .40); bake(arm, rig, P, CLIPS, 1.5); A = os.path.join(TEX, '..'); export(os.path.join(A, 'Characters', 'Marshal.fbx')); write_events(os.path.join(A, 'Characters', 'MarshalClips.json'), CLIPS)
