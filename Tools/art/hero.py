"""The hero and the pipe wrench. Run: python hero.py [preview sheet.png]"""
import sys
from rig import *
import motion

D = dict(hip=0.90, pelvis=0.10, spine=0.14, chest=0.26, neck=0.09, head=0.24, neckf=0.0, shoulder=0.175, hipw=0.095, upper=0.28, fore=0.25, palm=0.07,
         thigh=0.42, shin=0.41, ankle=0.09, foot=0.20, ball=.12, heel=.08, grip2=-0.20, weapon=0.80, stride=.5, chain=[(.012, -.022, -.10), (.012, -.022, -.10), (.014, -.022, -.11), (.0, -.01, -.08)], chain_at=(.012, -.105, .25))
# Combat guard: low and wide, weight forward, the wrench upright in both hands
STANCE = dict(pu=-.15, py=40, cy=30, pp=10, cp=25, cr=3, hp=5, hy=5, Lr=-.145, Lf=.30, Ly=0, Rr=.145, Rf=-.35, Ry=25, ry=48, rp=-42, rd=.38, wy=10, wp=85, lg=1, ly=-38, lp=-55, ld=.42)
rig = Rig(D, STANCE)
REST = dict({k: 0.0 for k in PARAMS}, ry=68, rp=-42, rd=.60, wy=0, wp=0, ly=-68, lp=-42, ld=.60, Lr=-.02, Rr=.02)


def model():
    arm, P = build_armature(rig, REST); objs = []
    X, F, U = np.eye(3); o = lambda b: P[b][1]; tip = lambda b, k=1.0: P[b][1] + P[b][0][:, 1] * P[b][2] * k
    hip, chest, head = o('pelvis'), o('chest'), o('head'); torso = ['pelvis', 'spine', 'chest', 'neck', 'clavicle.L', 'clavicle.R']
    def add(ob, bones): soft(ob, arm, P, bones) if len(bones) > 1 else rigid(ob, arm, bones[0]); objs.append(ob); return ob
    # Trousers
    def trousers(p):
        d = ellipsoid(p, hip + U * .02, (.155, .115, .12))
        for s in 'LR': d = smin(.05, d, capsule(p, o(f'thigh.{s}') - U * .02, tip(f'thigh.{s}'), .088, .066), capsule(p, o(f'shin.{s}'), tip(f'shin.{s}', .62), .068, .066))
        return d
    add(sdf_mesh('Trousers', trousers, (-.32, -.25, .15), (.32, .25, 1.1), 'cloth_trousers'), ['pelvis', 'thigh.L', 'shin.L', 'thigh.R', 'shin.R'])
    # Work coat with a short skirt and rolled collar
    def coat(p):
        d = smin(.06, ellipsoid(p, chest + U * .13, (.185, .125, .20)), ellipsoid(p, o('spine') + U * .04, (.155, .112, .16)))
        skirt = ellipsoid(p, hip - U * .03, (.185, .145, .20)); skirt = np.maximum(skirt, -(p[:, 2] - (hip[2] - .13))); d = smin(.05, d, skirt)
        for s in 'LR': d = smin(.045, d, capsule(p, o(f'upperarm.{s}'), tip(f'upperarm.{s}'), .070, .056), capsule(p, o(f'forearm.{s}'), tip(f'forearm.{s}', .55), .056, .058))
        return d
    add(sdf_mesh('Coat', coat, (-.62, -.3, .65), (.62, .3, 1.55), 'cloth_coat'), torso + [f'{b}.{s}' for s in 'LR' for b in ('upperarm', 'forearm')])
    # Scarf and the hood folded behind the neck
    def scarf(p):
        q = p - (o('neck') + U * .015 + F * .005); ang = np.arctan2(q[:, 0], q[:, 1]); r = np.hypot(q[:, 0], q[:, 1] * 1.08)
        return np.minimum(np.hypot(r - .088, (q[:, 2] - .012 * np.cos(ang * 2) + .025 * np.cos(ang)) * .9) - .030 - .004 * np.sin(ang * 7), np.hypot(r - .100, (q[:, 2] + .036 - .014 * np.cos(ang * 3) + .030 * np.cos(ang)) * .9) - .030 - .004 * np.sin(ang * 5 + 1))
    add(sdf_mesh('Scarf', scarf, (-.2, -.2, 1.25), (.2, .2, 1.58), 'rag', .010), ['neck', 'chest'])
    def tail(p):          # two flat cloth ends blown a little apart
        d = 9
        for x0, x1, z1, w in ((.03, .085, -.12, .050), (.0, -.015, -.01, .042)):
            a, b = chest + U * .25 - F * .105 + X * x0, chest + U * z1 - F * .175 + X * x1; t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); q = p - a - t[:, None] * (b - a); wob = .010 * np.sin(t * 9 + x0 * 40)
            e = np.maximum(np.abs(q[:, 0]) - w * (.55 + .5 * t), np.abs(q[:, 1] - wob) - .011); d = np.minimum(d, np.maximum(e, np.abs(q[:, 2]) - .012))
        return d
    add(sdf_mesh('Tail', tail, (-.12, -.35, .85), (.24, 0, 1.55), 'rag', .009), ['tail1', 'tail2', 'tail3', 'tail4'])
    # Head
    def face(p):
        d = smin(.04, ellipsoid(p, head + U * .125 + F * .01, (.078, .092, .112)), ellipsoid(p, head + U * .055 + F * .035, (.055, .060, .060)))
        d = smin(.012, d, capsule(p, head + U * .115 + F * .098, head + U * .082 + F * .112, .009, .014))
        for s in (-1, 1): d = smin(.01, d, ellipsoid(p, head + U * .105 + X * .080 * s - F * .005, (.014, .024, .030)))
        for s in (-1, 1): d = -smin(.012, -d, ellipsoid(p, head + U * .118 + X * .033 * s + F * .112, (.020, .018, .012)))
        return smin(.03, d, capsule(p, o('neck') - U * .03, head + U * .05, .050, .048))
    add(sdf_mesh('Face', face, (-.14, -.14, head[2] - .16), (.14, .18, head[2] + .28), 'skin', .0065), ['head', 'neck'])
    for s in (-1, 1): add(ball(f'Eye{s}', head + U * .116 + X * .032 * s + F * .0935, .0078, 'pupil', seg=12), ['head'])
    for s in (-1, 1):
        e = head + U * .1165 + X * .033 * s + F * .083; add(ball(f'White{s}', e, .0155, 'eyewhite', squash=(1.15, .8, .75), seg=12), ['head'])
        add(rod(f'Brow{s}', head + U * .139 + X * .016 * s + F * .100, head + U * .143 + X * .050 * s + F * .084, .0055, 'hair', .004, 8), ['head'])
    add(rod('Mouth', head + U * .046 - X * .017 + F * .0935, head + U * .046 + X * .017 + F * .0935, .0032, 'mouth', seg=8), ['head'])
    LOCKS = [((-.02, .055, .225), (.055, .085, .190), .030), ((-.05, .050, .215), (-.072, .066, .165), .024), ((.03, .050, .225), (.075, .050, .165), .024), ((0, .02, .250), (-.03, -.06, .262), .034), ((.04, 0, .245), (.06, -.085, .235), .032),
             ((-.05, -.02, .235), (-.065, -.10, .205), .032), ((.02, -.08, .215), (.025, -.135, .150), .034), ((-.045, -.085, .17), (-.05, -.125, .085), .030), ((.05, -.08, .16), (.062, -.115, .075), .029), ((0, -.10, .13), (-.005, -.128, .045), .032), ((-.085, -.01, .17), (-.088, .012, .095), .018), ((.085, -.01, .17), (.088, .012, .095), .018)]
    def hair(p):
        q = p - head; d = np.maximum(ellipsoid(p, head + U * .150 - F * .012, (.092, .106, .108)), np.maximum(q[:, 1] - .050 - .55 * np.maximum(0, q[:, 2] - .175), .050 + .55 * np.maximum(0, q[:, 1] + .03) - q[:, 2]))
        for a, b, r in LOCKS: d = smin(.018, d, capsule(q, a, b, r, r * .35))
        return d
    add(sdf_mesh('Hair', hair, (-.17, -.22, head[2] - .06), (.17, .18, head[2] + .36), 'hair', .008), ['head'])
    # A salvaged shoulder plate on the left
    R, o_, l = P['upperarm.L']; A = R[:, 1]; out_ = unit(-X * .8 + U * .6)
    for i, (k, r) in enumerate(((.03, .098), (.085, .090), (.14, .080))): add(lathe(f'Plate{i}', [(r, 0), (r + .006, .004), (r - .012, .050), (r - .03, .062), (.01, .066)], o_ + A * k + out_ * .012, out_, 'patina' if i != 1 else 'steel', 18, squash=(1, .82)), ['upperarm.L', 'clavicle.L'] if i == 0 else ['upperarm.L'])
    # Gloves, boots, belt, tool satchel, lamp-less gear
    for s, k in (('L', -1), ('R', 1)):
        R, h, l = P[f'hand.{s}']; A = R[:, 1]; c = h + A * .07
        def glove(p, h=h, A=A, c=c, R=R): return smin(.02, ellipsoid((p - c) @ R, (0, 0, 0), (.040, .050, .048)), capsule(p, h - A * .075, h + A * .03, .047, .036))
        add(sdf_mesh(f'Glove{s}', glove, h - .2, h + .2, 'leather', .010), [f'hand.{s}', f'forearm.{s}'])
        a = o(f'foot.{s}')
        def boot(p, a=a): return np.maximum(smin(.03, capsule(p, a + U * .22, a, .070, .056), capsule(p, a - U * .035 - F * .045, a - U * .045 + F * .125, .050, .043)), -(p[:, 2] - .012))
        add(sdf_mesh(f'Boot{s}', boot, a - .22, a + .32, 'leather', .011), [f'foot.{s}', f'shin.{s}'])
        add(box(f'Sole{s}', (.098, .275, .030), a + F * .035 - U * .072, 'pupil', bev=.012), [f'foot.{s}'])
    add(lathe('Belt', [(.150, 0), (.176, .004), (.176, .046), (.150, .05)], o('spine') - U * .045, U, 'leather', squash=(1, .74)), ['pelvis'])
    add(box('Buckle', (.055, .018, .05), o('spine') - U * .02 + F * .132, 'patina', bev=.008), ['pelvis'])
    add(box('Satchel', (.07, .17, .15), hip + X * .185 - U * .03 - F * .04, 'leather', bev=.025), ['pelvis']); add(box('Flap', (.078, .18, .06), hip + X * .187 + U * .025 - F * .04, 'cloth_trousers', bev=.02), ['pelvis'])
    strap = lathe('Strap', [(.158, -.022), (.172, -.018), (.172, .018), (.158, .022)], chest + U * .085, (.55, 0, .83), 'leather', squash=(1.22, .86), ref=(.83, 0, -.55)); add(strap, ['chest'])
    hero = join(objs, 'Hero')
    # Pipe wrench, held a third of the way up the handle
    R, g, l = P['weapon']; W, J = R[:, 1], R[:, 0]; H = np.column_stack([J, R[:, 2], W]); w = []
    w.append(rod('handle', g - W * .36, g + W * .50, .021, 'steel_rust', .024)); w.append(rod('grip', g - W * .37, g + W * .06, .027, 'leather')); w.append(rod('pommel', g - W * .40, g - W * .355, .033, 'patina'))
    w.append(box('frame', (.10, .075, .13), g + W * .535, 'steel', H, .016)); w.append(box('spine_', (.060, .070, .30), g + W * .66 - J * .045, 'steel', H, .016))
    w.append(box('hook', (.185, .070, .065), g + W * .825 + J * .015, 'steel', H, .016)); w.append(box('tooth', (.05, .070, .06), g + W * .785 + J * .085, 'steel', H, .012))
    w.append(box('heel', (.145, .070, .065), g + W * .64 + J * .035, 'patina', H, .014)); w.append(lathe('nut', [(.035, 0), (.052, .008), (.052, .037), (.035, .045)], g + W * .565 + J * .03, W, 'patina', seg=12))
    for x in w: rigid(x, arm, 'weapon')
    # The tonic bottle, only out of its pocket while drinking
    h = P['hand.L'][1]; A = P['hand.L'][0][:, 1]; b = [lathe('glass', [(.012, 0), (.033, .004), (.036, .030), (.036, .085), (.016, .112), (.014, .140), (.019, .142), (.019, .152), (.010, .153)], h + A * .055, A, 'patina', 14), lathe('label', [(.0372, .036), (.0378, .038), (.0378, .070), (.0372, .072)], h + A * .055, A, 'rag', 14)]
    for x in b: rigid(x, arm, 'hand.L')
    join(b, 'Flask'); return arm, P, hero, join(w, 'Wrench')


def breathe(t):
    # Two breaths to one slow shift of weight from foot to foot
    b = 2 * math.pi * t; a = 2 * b; s = STANCE
    return dict(px=.016 * sin(b), pr=-1.6 * sin(b), py=s['py'] + 2.2 * sin(b - .5), pu=s['pu'] + .007 * sin(a) - .006 * abs(sin(b)), cp=s['cp'] + 1.5 * sin(a + .4), cy=s['cy'] + 1.5 * sin(b - 1.0), cr=1.0 * sin(b + .3), rp=s['rp'] + 1.3 * sin(a + .6), rd=s['rd'] + .006 * sin(a + .9), wp=s['wp'] + 2.6 * sin(a + 1.1), wy=s['wy'] + 2 * sin(b - 1.4), hy=3 * sin(b - .9), hp=s['hp'] - 1.2 * sin(a + .2))


# The wrench always leads with its head: across the body at a run, low and level beside the hip at a sprint
def runx(t, a, s): return dict(cp=19, pp=9, ry=20 + 5 * cos(a), rp=-46 + 4 * cos(2 * a), rd=.41, wy=-30 + 5 * cos(a), wp=44 + 5 * cos(2 * a + .6), lg=1, hp=-5, cr=3 * cos(a + 1.2))
def sprintx(t, a, s): return dict(cp=31, pp=15, ry=58 + 8 * cos(a), rp=-58 + 6 * cos(2 * a), rd=.50, wy=-4 + 5 * cos(a), wp=7 + 6 * cos(2 * a + .6), lg=0, ly=-30 + 34 * cos(a), lp=-50 + 38 * sin(a), ld=.43, hp=-11, cr=4 * cos(a + 1.2))


S = {'STANCE': 1}
TUCK = dict(pu=-.42, pp=40, cp=62, hp=60, py=0, cy=0, Lf=.16, Rf=.10, Lr=0, Rr=0, Lu=.06, Ru=.06, Ly=0, Ry=0, ry=20, rp=-62, rd=.42, wy=110, wp=-6, lg=0, ly=-20, lp=-62, ld=.40)
RAISE = dict(cy=48, py=34, cp=-4, ry=70, rp=18, rd=.42, wy=165, wp=35, lg=1)
CLIPS = [
    Clip('idle', 5.2, fn=breathe, loop=True),
    Clip('walk', 1.0, fn=gait(rig, .78, .10, 0, .018, .02, 4, 5, .60), loop=True, speed=.78 / .60 / 1.0),
    Clip('walk_back', 1.0, fn=gait(rig, .70, .09, 180, .016, .02, 3, 4, .60), loop=True, speed=.70 / .60),
    Clip('walk_left', .95, fn=gait(rig, .62, .08, -90, .016, .02, 3, 2, .60), loop=True, speed=.62 / .60 / .95),
    Clip('walk_right', .95, fn=gait(rig, .62, .08, 90, .016, .02, 3, 2, .60), loop=True, speed=.62 / .60 / .95),
    # Quick guarded steps while watching an enemy
    Clip('jog', .62, fn=gait(rig, .98, .15, 0, .022, .018, 7, 6, .48), loop=True, speed=.98 / .48 / .62),
    Clip('jog_back', .62, fn=gait(rig, .84, .13, 180, .020, .018, 4, 5, .48), loop=True, speed=.84 / .48 / .62),
    Clip('jog_left', .60, fn=gait(rig, .84, .12, -90, .020, .018, 6, 2, .48), loop=True, speed=.84 / .48 / .60),
    Clip('jog_right', .60, fn=gait(rig, .84, .12, 90, .020, .018, 6, 2, .48), loop=True, speed=.84 / .48 / .60),
    Clip('run', .66, fn=gait(rig, 1.05, .25, 0, .034, .015, 9, 11, .40, runx, True, 6, 34), loop=True, speed=1.05 / .40 / .66),
    Clip('sprint', .54, fn=gait(rig, 1.18, .36, 0, .044, .010, 14, 14, .36, sprintx, True, 4, 42), loop=True, speed=1.18 / .36 / .54),
    # Three light swings: right to left, left to right, overhead
    Clip('light1', .84, [(.14, 'io', dict(cy=56, py=40, cp=4, pu=-.15, ry=82, rp=4, rd=.43, wy=160, wp=30, Rf=-.26)), (.20, 'lin', dict(cy=59, py=42)), (.33, 'in', dict(cy=-22, py=-12, cp=20, pu=-.19, pf=.06, ry=0, rp=-18, rd=.55, wy=0, wp=-6, Rf=-.1, Lf=.36)), (.43, 'out', dict(cy=-54, py=-28, cp=22, ry=-44, rp=-28, rd=.46, wy=-104, wp=-12)),
                         (.57, 'io', dict(cy=-50)), (.84, 'io', dict(S))], active=[.23, .39], move=[.14, .35, .80], cancel=.45, free=.60),
    Clip('light2', .82, [(0, 'lin', dict(pu=-.30, pf=.10, py=-25, cy=-60, pp=20, cp=45, cr=6, hp=14, hy=-26, Rp=20, ry=-46, rp=-58, rd=.47, wy=-62, wp=-10)), (.12, 'io', dict(cy=-70, py=-36, cp=36, pu=-.27, pf=.05, ry=-62, rp=-34, rd=.44, wy=-128, wp=6, hy=-8)), (.17, 'lin', dict(cy=-72, py=-34)),
                         (.30, 'in', dict(cy=14, py=14, cp=28, pp=12, cr=-2, pu=-.25, pf=.13, ry=8, rp=-22, rd=.56, wy=2, wp=-4, hy=0, hp=8, Rp=30, Lp=0)), (.40, 'out', dict(cy=66, py=46, cp=26, cr=-6, pu=-.27, pf=.09, ry=72, rp=-26, rd=.50, wy=104, wp=4, hy=10)), (.54, 'io', dict(cy=68, py=48, cp=24, wy=110)), (.82, 'io', dict(S))], active=[.21, .37], move=[.12, .32, .75], cancel=.43, free=.60),
    Clip('light3', 1.10, [(0, 'lin', dict(cy=54, py=36, cp=16, pu=-.19, pf=.06, ry=64, rp=-20, rd=.48, wy=112, wp=-2, Rf=.26)), (.24, 'io', dict(cy=14, py=12, cp=-16, pu=-.03, pf=-.04, ry=14, rp=66, rd=.40, wy=180, wp=46, hp=-6)), (.31, 'lin', dict(cp=-19, wp=38)), (.45, 'in', dict(cy=-2, py=4, cp=40, pp=16, ry=0, rp=-34, rd=.56, wy=0, wp=-30, pu=-.24, pf=.08, Lf=.46, Rf=-.2)), (.53, 'out', dict(cp=45, pu=-.28, wp=-38)),
                          (.72, 'io', dict(cp=42)), (1.10, 'io', dict(S))], active=[.34, .50], move=[.22, .46, .95], cancel=.68, free=.84),
    # Counter: after a well-timed roll or block, a rip from the floor up through the joint
    Clip('counter', .98, [(.11, 'out', dict(cy=60, py=38, cp=30, pu=-.30, ry=92, rp=-44, rd=.46, wy=168, wp=-22, lg=1, Rf=-.30, hp=-10)), (.16, 'lin', dict(cy=63)), (.28, 'in', dict(cy=-14, py=-10, cp=4, pu=-.15, pf=.12, ry=0, rp=6, rd=.57, wy=0, wp=26, Lf=.42, Rf=-.24, Rp=18)), (.40, 'out', dict(cy=-52, py=-26, cp=-14, pu=-.11, pf=.14, ry=-40, rp=46, rd=.50, wy=-70, wp=58, Rp=28)),
                          (.60, 'io', dict(cy=-50, cp=-10)), (.98, 'io', dict(S))], active=[.17, .36], move=[.04, .28, 1.15], iframes=[0, .30], cancel=.62, free=.74),
    # Heavy: wind-up can be held; the swing comes up from the floor and over
    Clip('heavy_charge', .55, [(.35, 'io', dict(cy=62, py=40, cp=8, pu=-.17, ry=100, rp=-14, rd=.44, wy=175, wp=4, Rf=-.34, hp=4)), (.55, 'io', dict(cy=68, ry=106, wp=0))]),
    Clip('heavy_hold', .5, fn=lambda t: dict(cy=68 + .8 * sin(6.283 * t), py=40, cp=8, pu=-.17 + .003 * sin(12.566 * t), ry=106, rp=-14, rd=.44, wy=175, wp=1.5 * sin(6.283 * t), Rf=-.34, hp=4), loop=True),
    Clip('heavy', 1.30, [(0, 'lin', dict(cy=68, py=40, cp=8, pu=-.17, ry=106, rp=-14, rd=.44, wy=175, wp=0, Rf=-.34, hp=4)), (.12, 'io', dict(cy=40, rp=40, ry=70, wp=40, pu=-.06)), (.28, 'in', dict(cy=-10, py=-4, cp=40, pp=16, ry=-4, rp=-36, rd=.56, wy=-4, wp=-34, pu=-.25, Lf=.52, Rf=-.16)), (.38, 'out', dict(cp=46, pu=-.29, wp=-40)),
                         (.72, 'io', dict(cp=43)), (1.30, 'io', dict(S))], active=[.15, .34], move=[.02, .28, 1.25], cancel=.80, free=.95),
    Clip('roll', .78, [(.10, 'io', dict(TUCK, tp=38)), (.30, 'lin', dict(tp=190)), (.44, 'lin', dict(tp=292)), (.53, 'lin', dict(tp=342, cp=50, pp=26)), (.62, 'out', dict(tp=360, pu=-.33, cp=36, pp=12, hp=20, Lf=.26, Rf=-.16, Lu=0, Ru=0)), (.78, 'io', {**{k: v for k, v in STANCE.items()}, 'pp': 3, 'Lu': 0, 'Ru': 0, 'cp': 12, 'hp': 4, 'tp': 360})], iframes=[.03, .44], move=[0, .58, 4.1], free=.62, tumble=True),
    Clip('backstep', .50, [(.10, 'out', dict(cp=18, pu=-.16)), (.28, 'out', dict(Lf=.34, Rf=-.34, Lu=.05, cp=20, pu=-.13)), (.50, 'io', dict(S))], iframes=[.02, .24], move=[.02, .32, -1.9], free=.38),
    # Guard
    Clip('block', .8, fn=lambda t: dict(cy=12, py=26, cp=20, cr=0, pu=-.21 + .004 * sin(6.283 * t), ry=32, rp=-10, rd=.42, wy=-88, wp=14, lg=0, ly=-34, lp=-4, ld=.44, hp=6, hy=0), loop=True),
    Clip('block_hit', .42, [(0, 'lin', dict(cy=12, py=26, cp=20, cr=0, pu=-.21, ry=32, rp=-10, rd=.42, wy=-88, wp=14, lg=0, ly=-34, lp=-4, ld=.44, hp=6, hy=0)), (.07, 'out', dict(cp=0, rd=.30, ld=.32, pu=-.27, pf=-.09, hp=-4)), (.42, 'io', dict(cp=20, rd=.42, ld=.44, pu=-.21, pf=0, hp=6))], move=[0, .2, -.55], free=.3),
    Clip('parry', .55, [(0, 'lin', dict(cy=12, py=26, cp=20, cr=0, pu=-.21, ry=32, rp=-10, rd=.42, wy=-88, wp=14, lg=0, ly=-34, lp=-4, ld=.44, hp=6, hy=0)), (.08, 'snap', dict(cy=-22, cp=-4, ry=18, rp=12, rd=.56, wy=-70, wp=46, ly=-40, lp=20, ld=.5)), (.24, 'io', dict(cy=-20)), (.55, 'io', dict(S))], free=.22),
    # The jolt: gather, wrench up with both hands while the coil builds, then straight down into the ground
    Clip('jolt', 1.25, [(.11, 'out', dict(cy=10, py=12, cp=30, pp=12, pu=-.28, ry=22, rp=-34, rd=.42, wy=0, wp=34, lg=1, Lf=.26, Rf=-.28, hp=-8, hy=0, cr=0)), (.30, 'io', dict(cy=0, py=4, cp=-16, pp=-2, pu=-.05, pf=-.03, ry=14, rp=58, rd=.48, wy=0, wp=98, hp=-20, Lf=.20, Rf=-.24)), (.35, 'lin', dict(cp=-18, rd=.50, cr=2)), (.40, 'lin', dict(cp=-19, rd=.51, cr=-2, wp=104)),
                        (.50, 'in', dict(cy=-4, py=0, cp=50, pp=22, cr=0, pu=-.34, pf=.10, ry=4, rp=-46, rd=.50, wy=0, wp=-46, hp=-26, Lf=.40, Rf=-.30)), (.58, 'out', dict(cp=54, pu=-.37, wp=-47)), (.82, 'io', dict(cp=50, pu=-.34)), (1.25, 'io', dict(S, pf=0))], impact=.53, free=.95),
    Clip('guard_break', 1.15, [(.12, 'out', dict(cy=40, cp=-20, hp=-18, ry=95, rp=10, rd=.5, wy=150, wp=30, lg=0, ly=-80, lp=10, ld=.5, pf=-.10, Rf=-.40)), (.55, 'io', dict(cp=14, pu=-.20)), (1.15, 'io', dict(S))], move=[0, .3, -.9], free=1.0),
    Clip('hit', .62, [(.08, 'snap', dict(cy=-16, cp=-16, cr=8, hp=-22, hy=18, pf=-.09, rp=-30, lg=0, lp=-15, ly=-70, pu=-.12, Rf=-.34)), (.26, 'io', dict(cp=18, hp=12, pu=-.17)), (.62, 'io', dict(S))], move=[0, .2, -.7], free=.48),
    Clip('knockdown', 1.9, [(.14, 'out', dict(cp=-24, hp=-20, tp=-35, tu=.10, ry=95, rp=20, lg=0, ly=-95, lp=20, ld=.5, rd=.5, wy=120, wp=10, Lf=.35, Lu=.15, Rf=.10, Ru=.10)), (.42, 'in', dict(tp=-84, tu=-.74, pu=-.04, cp=4, hp=14, pp=0, py=0, cy=0, Lf=.10, Rf=.05, Lu=.02, Ru=.06)), (.54, 'out', dict(tu=-.70)), (.66, 'in', dict(tu=-.74)), (.95, 'lin', dict(hp=18)),
                             (1.35, 'io', dict(tp=-20, tu=-.16, pu=-.46, cp=48, pp=20, Lf=.30, Rf=-.20, Rp=30, Lu=0, Ru=0, rp=-60, ry=40, ly=-50, lp=-70, wp=-5)), (1.9, 'io', dict(S, tp=0, tu=0))], move=[0, .42, -2.4], free=1.6, iframes=[0, 1.7]),
    Clip('heal', 1.45, [(.30, 'io', dict(lg=0, cp=16, hp=22, ly=-24, lp=-58, ld=.36, ry=44, rp=-58, rd=.47, wy=18, wp=-34, py=10, cy=8)), (.54, 'io', dict(cp=2, hp=-10, ly=-22, lp=36, ld=.27, le=.25)), (.66, 'io', dict(cp=-6, hp=-24, ly=-20, lp=46, ld=.285)), (.90, 'io', dict(cp=-7, hp=-26, lp=46)), (1.10, 'io', dict(cp=10, hp=4, ly=-30, lp=-40, ld=.40, le=0)), (1.45, 'io', dict(S))], heal=.72, free=1.3),
    # Wrenching a part loose: clamp, three heaves, then it gives
    Clip('unbolt', 2.1, [(.25, 'io', dict(cy=0, py=6, cp=10, ry=6, rp=18, rd=.50, wy=0, wp=18, lg=1, Lf=.24, Rf=-.30, hp=-8)), (.38, 'snap', dict(rd=.55, wp=14)), (.55, 'io', dict(cp=-6, cr=16, px=.03, ry=18, wp=12, pu=-.12)), (.68, 'io', dict(cp=10, cr=-4, ry=2)), (.82, 'io', dict(cp=-9, cr=20, ry=22, pu=-.14)), (.95, 'io', dict(cp=8, cr=-4, ry=2)), (1.10, 'io', dict(cp=-14, cr=22, ry=24, pu=-.17)),
                         (1.24, 'snap', dict(cp=-22, cr=10, ry=40, rp=40, wy=60, wp=62, pf=-.16, hp=-12, Rf=-.46, pu=-.14)), (1.55, 'io', dict(cp=4)), (2.1, 'io', dict(S))], heaves=[.55, .82, 1.10], pop=1.20, move=[1.24, 1.7, -.9], free=1.85),
    Clip('death', 2.6, [(.15, 'out', dict(cp=-14, hp=-20, rp=-35, lg=0, ly=-60, lp=-40)), (.65, 'io', dict(pu=-.44, cp=24, hp=30, Rp=45, Rf=-.34, Ru=.05, Lf=.18, rp=-66, wp=-16, wy=40, lp=-70)), (1.15, 'io', dict(cp=30, hp=40)), (1.36, 'io', dict(Lf=-.30, Lu=.05, Lp=45, Rf=-.34, Ru=.05, wy=80, wp=-4)), (1.80, 'in', dict(tp=84, tu=-.56, cp=6, hp=-4, hy=30, pp=2, Lp=40, Lf=-.10, Lr=-.08, Rf=-.07, Rr=.08, Rp=40, Ru=0, Lu=0, ry=66, rp=30, lp=35, ly=-58, pu=-.14, wy=86, wp=24, py=0, cy=0)), (1.95, 'out', dict(tp=82)), (2.6, 'lin', dict(tp=84))]),
]

def show(c, t): p = motion.perform(rig, c, 60, 1.0); return p[min(round(t * 60), len(p) - 1)]


if __name__ == '__main__':
    reset(); arm, P, _, _ = model()
    if len(sys.argv) > 1:
        shots = []
        names = sys.argv[2].split(',')
        for n in names:
            b = n.split('@'); c = next(c for c in CLIPS if c.name == b[0])
            shots.append((n, lambda c=c, t=float(b[1]): set_pose(arm, rig, P, show(c, t)), (float(b[2]), 8) if len(b) > 2 else None))
        preview(sys.argv[1], shots, size=int(sys.argv[3]) if len(sys.argv) > 3 else 260, cols=min(8, len(names)), target=(0, 0, .9), dist=4.2)
    else:
        contact([o for o in bpy.data.objects if o.type == 'MESH']); bake(arm, rig, P, CLIPS); A = os.path.join(TEX, '..'); export(os.path.join(A, 'Characters', 'Hero.fbx')); write_events(os.path.join(A, 'Characters', 'HeroClips.json'), CLIPS)
