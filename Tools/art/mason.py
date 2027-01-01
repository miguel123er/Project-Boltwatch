"""The Mason: a stone-laying robot over three metres tall. Run: python mason.py [preview sheet.png]"""
import sys
from rig import *
import motion

D = dict(hip=1.28, pelvis=0.22, spine=0.30, chest=0.95, neck=0.10, head=0.42, neckf=0.22, shoulder=0.86, hipw=0.40, upper=0.78, fore=0.72, palm=0.20,
         thigh=0.58, shin=0.56, ankle=0.20, foot=0.45, ball=.27, heel=.24, grip2=0.55, weapon=1.35)
STANCE = dict(pu=-0.10, pp=4, cp=10, cy=8, hp=4, Lr=-.10, Lf=.22, Ly=-10, Rr=.12, Rf=-.25, Ry=16,
              ry=42, rp=-48, rd=1.25, wy=10, wp=24, ly=-48, lp=-52, ld=1.25)
rig = Rig(D, STANCE)
REST = dict({k: 0.0 for k in PARAMS}, ry=62, rp=-38, rd=1.5, wy=0, wp=0, ly=-62, lp=-38, ld=1.5)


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
        if s == 'R': put(ball('fist', o + R[:, 1] * .17, .19, 'steel', squash=(1, 1, .95)), 'hand.R')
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
    put(box('head', (.62, .62, .56), c, 'limestone_plain', H, .05), 'weapon')
    for k in (-.24, .24): put(box(f'strap{k}', (.66, .66, .07), c + W * k, 'patina', H, .02), 'weapon')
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
