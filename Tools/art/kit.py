"""What the hero holds in the other hand, and everything the hero does with it: the Drummer's sticks (one in each hand), the Mason's trowel (a shield) and the Courier's riveter (a gun).
It uses hero.py's skeleton with one more bone, "offhand", on the left palm. The game hangs that bone on the hero itself (Build.cs, Hang).
Look: python kit.py look sheet.png "clip@time@angle,..." size [man|woman]
Game: python kit.py export    and    python kit.py icons ../../Game/Assets/Art/Armour/Icons"""
import sys
from armour import *
from armour import _lathe
from arms import _ring
import hero

MORE = ['oy', 'op', 'or']                                   # where the thing in the left hand points, and its roll
PARAMS.extend(k for k in MORE if k not in PARAMS)
motion.SPRING.update(op=(5.5, .42)); motion.LEAD.update({})


class Two(Rig):
    """The hero with something in the left hand as well."""
    def __init__(s, dims, stance): super().__init__(dims, stance); s.parents['offhand'] = 'hand.L'
    def solve(s, q):
        out = super().solve(q); R, o, _ = out['hand.L']; W = aim(q['oy'], q['op']); ref = np.array([cos(rad(q['oy'])), -sin(rad(q['oy'])), 0]); f = frame(W, ref) @ ry(rad(q['or']))
        if q['tp'] or q['tu']: f = rx(-rad(q['tp'])) @ f
        out['offhand'] = (f, o + R[:, 1] * s.d['palm'], .5); return out


REST = dict(hero.REST, oy=0.0, op=15.0); REST['or'] = 0.0
rig = Two(hero.D, dict(hero.STANCE, oy=-10.0, op=60.0))


# ------------------------------------------------------------------ the things
def stick(arm, P, bone, name):
    """A drummer's mallet with the felt worn off: a steel core through oak, and the ball it was wound around."""
    R, g, _ = P[bone]; W = R[:, 1]; at = lambda t: g + W * t; w = [rod('shaft', at(-.13), at(.50), .0185, 'oak', .0165, seg=12)]
    w.append(hose([at(-.10), at(0), at(.095)], .0265, pitch=.019, rib=.12, seg=12)); w += [_ring(at(-.112), W, .012, .032, .016, 'patina'), _ring(at(.110), W, .014, .030, .014, 'patina')]
    w.append(ball('butt', at(-.140), .027, 'armour_steel', seg=14))
    # Two bands hold the split shaft, the upper one in the parade's red
    w += [_ring(at(.27), W, .012, .0235, .030, 'steel_rust'), _ring(at(.40), W, .012, .0245, .050, 'armour_maroon')]
    w.append(_lathe('neck', [(.018, .455), (.033, .465), (.040, .505), (.026, .525)], g, W, 'patina', 14)); w.append(ball('head', at(.565), .058, 'armour_steel', seg=20)); w.append(_ring(at(.565), W, .050, .066, .020, 'patina'))
    for k in range(4): a = math.pi / 2 * k; d = R[:, 0] * cos(a) + R[:, 2] * sin(a); w.append(bar([at(.515) + d * .042, at(.565) + d * .066, at(.612) + d * .034], [d] * 3, .016, .008, 'steel_rust'))
    w.append(_ring(at(.618), W, .004, .038, .014, 'patina'))
    for x in w: rigid(x, arm, bone)
    return join(w, name)


def trowel(arm, P):
    """The Mason's trowel, its blade cut down to a man's height: point to the floor, a grip welded across the back, mortar still on it. Outward is -Z of the bone, up is Y."""
    R, g, _ = P['offhand']; r, u, n = R[:, 0], R[:, 1], -R[:, 2]; at = lambda x, y, z=0: g + r * x + u * y + n * (z + .075); w = []
    # A heart-shaped blade, bowed a little so blows slide off
    line = [(-.06, .300), (-.175, .285), (-.215, .235), (-.208, .10), (-.165, -.12), (-.085, -.34), (-.016, -.475), (.016, -.475), (.085, -.34), (.165, -.12), (.208, .10), (.215, .235), (.175, .285), (.06, .300)]
    edge = lambda y: float(np.interp(y, [-.475, -.34, -.12, .10, .235, .285, .300], [.016, .085, .165, .208, .215, .175, .06])); bow = lambda x, y: .050 * (1 - (x / .215) ** 2) - .045 * max(0, -y / .475) ** 2
    ys = np.linspace(-.475, .300, 20); w.append(sheet([[at(edge(y) * k, y, bow(edge(y) * k, y)) for k in np.linspace(-1, 1, 11)] for y in ys], .011, 'armour_steel'))
    rim = [at(x, y, bow(x, y) - .002) for x, y in line]; w.append(pipe(rim + [rim[0]], .0095, 'steel_rust', seg=8, n=60))
    # The tang: where the robot's wrist held it, a rib down the middle, riveted
    w.append(bar([at(0, .285, .052), at(0, .10, .060), at(0, -.16, .048), at(0, -.30, .030)], [n] * 4, .052, .018, 'steel_rust')); w.append(_lathe('collar', [(.030, -.010), (.050, -.008), (.050, .030), (.030, .034)], at(0, .285, .050), u, 'patina', 16)); w.append(rod('stub', at(0, .30, .050), at(0, .365, .044), .026, 'armour_iron', seg=12))
    for y in (.20, .06, -.08, -.21): w.append(bolt(at(0, y, bow(0, y) + .016), n, .012))
    for x, y in ((-.15, .22), (.15, .22), (-.13, -.05), (.13, -.05)): w.append(bolt(at(x, y, bow(x, y) + .006), n, .009))
    # Old mortar along one side
    rng = random.Random(7)
    for x, y, s in ((.12, -.14, .055), (.085, -.23, .045), (.15, .02, .040), (-.10, .24, .045), (-.055, -.33, .030)):
        c = [(x + s * rng.uniform(.6, 1.1) * cos(a), y + s * 1.3 * rng.uniform(.6, 1.1) * sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]; w.append(hull([at(a, b, bow(a, b) + z) for a, b in c for z in (.002, .007)] + [at(x, y, bow(x, y) + .016)], 'armour_stone', .002, 1))
    # The grip behind it
    w.append(rod('grip', at(-.070, 0, -.075), at(.070, 0, -.075), .0165, 'armour_rubber', seg=12))
    for k in (-1, 1): w.append(bar([at(k * .078, .0, -.075), at(k * .088, .0, -.030), at(k * .098, .0, bow(.098, 0) - .006)], [r * k] * 3, .030, .010, 'armour_iron'))
    for x in w: rigid(x, arm, 'offhand')
    return join(w, 'trowel')


def riveter(arm, P):
    """The Courier's launching tube, sawn off and fed with rivets: a bell mouth, a pressure bottle, and a drum that shows what is left. Forward is Y of the bone, up is Z."""
    R, g, _ = P['offhand']; r, f, u = R[:, 0], R[:, 1], R[:, 2]; at = lambda y, z=0.0, x=0.0: g + f * y + u * z + r * x; w = []; h = .082
    w.append(_lathe('tube', [(.020, -.085), (.036, -.080), (.036, .245), (.020, .250)], at(0, h), f, 'armour_teal', 18)); w.append(_lathe('muzzle', [(.014, .235), (.030, .238), (.030, .335), (.046, .375), (.050, .375), (.050, .385), (.022, .385), (.018, .30)], at(0, h), f, 'patina', 20))
    for y in (-.060, .060, .215): w.append(_ring(at(y, h), f, .034, .042, .018, 'steel_rust'))
    # The drum under the barrel, six rivet heads showing
    w.append(_lathe('drum', [(.012, .085), (.050, .088), (.052, .100), (.052, .165), (.050, .177), (.012, .180)], at(0, h - .062), f, 'armour_steel', 20))
    for k in range(6): a = math.pi / 3 * k; w.append(ball('rivet', at(.184, h - .062 + .032 * sin(a), .032 * cos(a)), .011, 'patina', (1, 1, 1), seg=8))
    # Pressure bottle on top, its pipe to the breech, and the gauge
    w.append(_lathe('bottle', [(.006, -.075), (.022, -.066), (.027, -.045), (.027, .085), (.020, .105), (.009, .112)], at(0, h + .062), f, 'armour_red', 16)); w.append(pipe([at(.110, h + .062), at(.140, h + .066), at(.155, h + .048), at(.155, h + .030)], .007, 'patina', seg=8, n=14))
    for y in (-.035, .065): w.append(_ring(at(y, h + .062), f, .025, .031, .012, 'steel_rust'))
    w += dial(at(-.088, h), -f, u, .026)
    # Grip and trigger guard
    w.append(hull([at(y, z, x) for x in (-.014, .014) for y, z in ((-.022, h - .030), (.030, h - .030), (.012, -.070), (-.038, -.064))], 'armour_rubber', .006, 2)); w.append(pipe([at(.030, h - .034), at(.072, h - .046), at(.070, h - .090), at(.026, h - .090)], .0055, 'armour_iron', seg=6, n=14)); w.append(box('sight', (.008, .030, .018), at(.225, h + .050), 'armour_iron', R, .002, seg=1))
    for x in w: rigid(x, arm, 'offhand')
    return join(w, 'riveter')


def things(arm, P): return dict(sticks=stick(arm, P, 'weapon', 'sticks'), sticks_left=stick(arm, P, 'offhand', 'sticks_left'), trowel=trowel(arm, P), riveter=riveter(arm, P))


# ------------------------------------------------------------------ the movements
S = {'STANCE': 1}
# Sticks: both fists up, heads of the sticks over the shoulders. Trowel: the blade before the left side. Riveter: low beside the hip, muzzle forward
DUO = dict(lg=0, ry=46, rp=-34, rd=.37, wy=16, wp=66, ly=-46, lp=-30, ld=.40, oy=-16, op=62, cy=12, py=22)
TRO = dict(lg=0, ly=-36, lp=-26, ld=.42, oy=-22, op=84)
RIV = dict(lg=0, ly=-46, lp=-50, ld=.44, oy=4, op=-8)


def up(s, k=1.0): return dict(ry=62, rp=30 * k, rd=.40, wy=150, wp=52) if s == 'R' else dict(ly=-62, lp=30 * k, ld=.40, oy=-150, op=52)
def down(s): return dict(ry=6, rp=-22, rd=.55, wy=-4, wp=-16) if s == 'R' else dict(ly=-6, lp=-22, ld=.55, oy=4, op=-16)


def drumroll():
    """Right, left, right, left, right, then both: each faster than the eye, all on one beat, while the feet push forward."""
    k = [(0, 'lin', dict(HELD)), (.10, 'in', dict(down('R'), cy=-14, cp=24, pu=-.20, pf=.05, Lf=.36))]; t, step = .10, .115
    for i in range(1, 5):
        s, o = ('L', 'R') if i % 2 else ('R', 'L'); t += step; k.append((t, 'in', dict(down(s), **up(o, .7), cy=14 if s == 'L' else -14, cp=26 + i, pf=.05 + .015 * i)))
    k += [(t + .17, 'io', dict(up('R'), **up('L'), cy=0, cp=-10, pu=-.06, pf=.02)), (t + .29, 'in', dict(down('R'), **down('L'), cy=0, cp=42, pp=18, pu=-.27, pf=.10, Lf=.48, Rf=-.2)), (t + .37, 'out', dict(cp=46, pu=-.30, wp=-24, op=-24)), (t + .62, 'io', dict(cp=42)), (1.60, 'io', dict(S))]; return k


HELD = dict(cy=0, py=10, cp=0, pu=-.13, pf=-.03, **up('R'), **up('L'), Rf=-.34, hp=2)
GUARD2 = dict(cy=0, py=18, cp=18, cr=0, pu=-.20, ry=20, rp=-4, rd=.40, wy=-48, wp=50, ly=-20, lp=-4, ld=.47, oy=48, op=50, hp=6, hy=0)
WALL = dict(cy=26, py=34, cp=18, cr=0, pu=-.23, ly=-4, lp=-4, ld=.44, oy=0, op=88, ry=70, rp=-34, rd=.42, wy=34, wp=58, hp=8, hy=0)
AIMED = dict(cy=52, py=36, cp=6, cr=0, pu=-.15, ly=-4, lp=4, ld=.66, oy=0, op=0, ry=66, rp=-46, rd=.44, wy=40, wp=50, hp=2, hy=0)
c6 = lambda t: sin(6.283 * t)
CLIPS = [
    # What the left arm does while the rest of the body walks, runs or swings the wrench. The game lays only this arm over the other movement
    Clip('duo_rest', 2.4, fn=lambda t: dict(DUO, lp=-30 + 1.5 * c6(t), op=62 + 3 * c6(t + .15)), loop=True),
    Clip('tro_rest', 2.4, fn=lambda t: dict(TRO, lp=-26 + 1.2 * c6(t)), loop=True),
    Clip('riv_rest', 2.4, fn=lambda t: dict(RIV, lp=-50 + 1.2 * c6(t), op=-8 + 2 * c6(t + .2)), loop=True),
    # Sticks. One: right, then left, each across the body. Two: both the same way round, left leading. Three: both from above
    Clip('duo_light1', .88, [(.11, 'io', dict(cy=42, py=32, cp=4, pu=-.16, ry=80, rp=18, rd=.42, wy=150, wp=32, ly=-58, lp=-14, ld=.38, oy=-30, op=72, Rf=-.28)), (.25, 'in', dict(cy=-20, py=-6, cp=20, pu=-.19, pf=.05, ry=0, rp=-14, rd=.55, wy=0, wp=-6, Lf=.36, ly=-86, lp=12, ld=.42, oy=-148, op=34)), (.33, 'out', dict(cy=-42, py=-18, ry=-42, rp=-30, rd=.44, wy=-96, wp=-14)),
                              (.47, 'in', dict(cy=18, py=10, cp=24, pf=.09, ly=2, lp=-14, ld=.56, oy=0, op=-6, ry=34, rp=-44, rd=.38, wy=30, wp=24)), (.56, 'out', dict(cy=42, py=24, ly=44, lp=-30, ld=.45, oy=96, op=-14, ry=52, rp=-38, wy=24, wp=54)), (.88, 'io', dict(S))], base=DUO, active=[.17, .53], hits=[.37], move=[.08, .46, .90], cancel=.58, free=.70),
    Clip('duo_light2', .86, [(0, 'lin', dict(cy=42, py=24, cp=24, pu=-.19, pf=.09, ly=44, lp=-30, ld=.45, oy=96, op=-14, ry=52, rp=-38, rd=.38, wy=24, wp=54, Lf=.36)), (.08, 'io', dict(cy=52, py=32, ly=52, lp=-16, oy=118, op=6, ry=84, rp=2, rd=.44, wy=128, wp=24)), (.21, 'in', dict(cy=8, py=8, cp=22, ly=-6, lp=-16, ld=.56, oy=-4, op=-4, pu=-.22)), (.28, 'out', dict(cy=-4, ly=-58, lp=-22, ld=.50, oy=-92, op=4, ry=72, rp=4)),
                              (.40, 'in', dict(cy=-32, py=-18, cp=24, pf=.13, ry=-2, rp=-18, rd=.56, wy=0, wp=-6)), (.49, 'out', dict(cy=-56, py=-30, ry=-46, rp=-28, rd=.46, wy=-102, wp=-8, ly=-76, lp=-30, oy=-60, op=34)), (.86, 'io', dict(S))], base=DUO, active=[.13, .46], hits=[.31], left=True, move=[.08, .42, .80], cancel=.52, free=.68),
    Clip('duo_light3', 1.06, [(0, 'lin', dict(cy=-50, py=-26, cp=22, pu=-.20, pf=.10, ry=-40, rp=-28, rd=.46, wy=-96, wp=-8, ly=-76, lp=-30, ld=.44, oy=-60, op=34)), (.24, 'io', dict(up('R', 1.5), **up('L', 1.5), cy=0, py=4, cp=-14, pu=-.04, pf=0, hp=-4)), (.29, 'lin', dict(cp=-17)), (.42, 'in', dict(down('R'), **down('L'), cy=0, py=2, cp=40, pp=16, pu=-.24, pf=.09, Lf=.46, Rf=-.2, hp=4)), (.50, 'out', dict(cp=45, pu=-.28, wp=-24, op=-24)), (.68, 'io', dict(cp=42)), (1.06, 'io', dict(S))], base=DUO, active=[.33, .48], move=[.22, .44, .95], cancel=.64, free=.80),
    Clip('duo_heavy_charge', .50, [(.32, 'io', dict(HELD)), (.50, 'io', dict(cp=-4, rp=36, lp=36))], base=DUO),
    Clip('duo_heavy_hold', .5, fn=lambda t: dict(HELD, cp=-4, rp=36 + 2 * c6(t * 2), lp=36 - 2 * c6(t * 2), pu=-.13 + .003 * c6(t * 2)), loop=True, base=DUO),
    Clip('duo_heavy', 1.60, drumroll(), base=DUO, active=[.05, .90], hits=[.155, .27, .385, .50, .66], move=[.02, .86, 1.5], cancel=1.05, free=1.25),
    Clip('duo_counter', .98, [(.11, 'out', dict(cy=8, py=12, cp=36, pu=-.32, ry=-26, rp=-46, rd=.42, wy=-70, wp=-24, ly=26, lp=-50, ld=.46, oy=70, op=-24, Rf=-.30, hp=-14)), (.16, 'lin', dict(cp=37)), (.28, 'in', dict(cy=0, py=2, cp=4, pu=-.14, pf=.13, ry=12, rp=4, rd=.56, wy=6, wp=24, ly=-12, lp=4, ld=.56, oy=-6, op=24, Lf=.42, Rf=-.24)), (.38, 'out', dict(cp=-14, pu=-.10, ry=62, rp=30, rd=.52, wy=66, wp=48, ly=-62, lp=30, ld=.52, oy=-66, op=48)), (.58, 'io', dict(cp=-10)), (.98, 'io', dict(S))], base=DUO, active=[.17, .36], move=[.04, .28, 1.15], iframes=[0, .30], cancel=.62, free=.74),
    Clip('duo_block', .8, fn=lambda t: dict(GUARD2, pu=-.20 + .004 * c6(t)), loop=True, base=DUO),
    Clip('duo_block_hit', .42, [(0, 'lin', GUARD2), (.07, 'out', dict(cp=0, rd=.29, ld=.34, pu=-.26, pf=-.09, hp=-4)), (.42, 'io', dict(cp=18, rd=.40, ld=.47, pu=-.20, pf=0, hp=6))], base=DUO, move=[0, .2, -.55], free=.3),
    Clip('duo_parry', .55, [(0, 'lin', GUARD2), (.08, 'snap', dict(cp=-6, ry=50, rp=14, rd=.54, wy=50, wp=44, ly=-50, lp=14, ld=.54, oy=-50, op=44)), (.24, 'io', dict(cp=-4)), (.55, 'io', dict(S))], base=DUO, free=.22),
    # Trowel: the blade in front, the wrench waiting behind it
    Clip('tro_block', .8, fn=lambda t: dict(WALL, pu=-.23 + .004 * c6(t)), loop=True, base=TRO),
    Clip('tro_block_hit', .40, [(0, 'lin', WALL), (.06, 'out', dict(cp=6, ld=.33, op=98, pu=-.27, pf=-.07, hp=-2)), (.40, 'io', dict(cp=18, ld=.44, op=88, pu=-.23, pf=0, hp=8))], base=TRO, move=[0, .2, -.35], free=.26),
    Clip('tro_parry', .55, [(0, 'lin', WALL), (.08, 'snap', dict(cy=-4, cp=4, ly=-52, lp=10, ld=.54, oy=-58, op=74)), (.24, 'io', dict(cy=-2)), (.55, 'io', dict(S))], base=TRO, free=.22),
    Clip('tro_bash', .82, [(.13, 'io', dict(WALL, cy=-22, py=8, cp=12, pu=-.24, pf=-.05, ly=-30, lp=-10, ld=.30, oy=-8, Rf=-.34)), (.24, 'in', dict(cy=44, py=34, cp=26, pp=12, pu=-.24, pf=.16, ly=0, lp=-2, ld=.64, oy=0, op=80, Lf=.50, Rf=-.24)), (.32, 'out', dict(cy=48, cp=29, pf=.18)), (.46, 'io', dict(cp=26)), (.82, 'io', dict(S))], base=TRO, active=[.17, .32], move=[.05, .26, 1.25], cancel=.48, free=.62),
    # Riveter: side on, arm out, and the whole arm takes the kick
    Clip('riv_shoot', .74, [(.15, 'out', AIMED), (.18, 'lin', dict(op=0)), (.22, 'snap', dict(lp=17, ld=.56, op=24, cp=-3, cy=46, pf=-.03)), (.36, 'io', dict(lp=6, ld=.64, op=4, cp=5, cy=51, pf=0)), (.48, 'io', dict(lp=5)), (.74, 'io', dict(S))], base=RIV, impact=.185, cancel=.40, free=.56, move=[.18, .26, -.10]),
]


def show(c, t): p = motion.perform(rig, c, 60, 1.0); return p[min(round(t * 60), len(p) - 1)]


def icons(folder):
    """Same small pictures as for the other weapons, and a pair of sticks crossed."""
    from PIL import Image
    reset(); arm, P = build_armature(rig, REST); A = things(arm, P); contact([*A.values()], .12, 24)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = False; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 128; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .56, .58, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.3
    def pose(o, bone, M, shift=V(0, 0, 0)):
        R, g, _ = P[bone]
        for x in o.data.vertices: q = R.T @ (ROT.T @ np.array(x.co) - g); x.co = ROT @ (M @ q + shift)
        o.modifiers.clear()
    # Character axes here: x right, y towards the camera, z up
    stand = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0.0]])
    pose(A['sticks'], 'weapon', ry(rad(42)) @ stand, V(-.16, 0, 0)); pose(A['sticks_left'], 'offhand', ry(rad(-42)) @ stand, V(.16, .09, 0))
    pose(A['trowel'], 'offhand', ry(rad(14)) @ rz(rad(20)) @ np.array([[-1, 0, 0], [0, 0, -1], [0, 1, 0.0]])); pose(A['riveter'], 'offhand', ry(rad(-18)) @ rz(rad(24)) @ np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1.0]]))
    def lamp(at, power, col): l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = power; l.data.color = col; l.rotation_euler = Vector(ROT @ -V(*at)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
    lamp((-.6, .8, 1.2), 5, (1, .95, .86)); lamp((1, .9, .3), 3, (1, .93, .82)); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    for n, on in (('sticks', ('sticks', 'sticks_left')), ('trowel', ('trowel',)), ('riveter', ('riveter',))):
        for k, q in A.items(): q.hide_render = k not in on
        v = np.array([ROT.T @ np.array(x.co) for k in on for x in A[k].data.vertices]); mid = (v.min(0) + v.max(0)) / 2; cam.data.ortho_scale = max(np.ptp(v[:, 0]), np.ptp(v[:, 2])) * 1.06; cam.location = ROT @ (mid + F * 4); cam.rotation_euler = Vector(ROT @ -F).to_track_quat('-Z', 'Y').to_euler()
        f = f'{folder}/arm_{n}.png'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = Image.open(f).convert('RGBA'); a = np.array(im); a[..., 3] = np.where(a[..., 3] > 110, 255, 0); Image.fromarray(a).save(f)


if __name__ == '__main__':
    import people
    if sys.argv[1] == 'icons': icons(os.path.abspath(sys.argv[2])); sys.exit()
    reset(); arm, P = build_armature(rig, REST)
    if sys.argv[1] == 'export':
        made = things(arm, P); out = os.path.join(TEX, '..', 'Characters')
        for o in made.values(): o.hide_render = True
        for n, o in made.items(): o.hide_render = False; contact([o], .20, 32); o.hide_render = True; print('triangles', n, sum(len(p.vertices) - 2 for p in o.data.polygons))
        for o in made.values(): o.hide_render = False
        bake(arm, rig, P, CLIPS); export(os.path.join(out, 'Kit.fbx')); write_events(os.path.join(out, 'KitClips.json'), CLIPS); sys.exit()
    _, _, out, names, size = sys.argv[:5]; who = sys.argv[5] if len(sys.argv) > 5 else 'man'; body_ = people.model(rig, arm, P, who); A = things(arm, P); A['wrench'], fl = hero.gear(arm, P); bpy.data.objects.remove(fl)
    contact([body_, *A.values()], .3, 8); people.shade(body_); shots = []
    for n in names.split(','):
        b = n.split('@'); c = next(c for c in CLIPS if c.name == b[0])
        def pose(c=c, t=float(b[1]), k=b[0][:3]):
            set_pose(arm, rig, P, show(c, t))
            for o, v in (('sticks', 'duo'), ('sticks_left', 'duo'), ('trowel', 'tro'), ('riveter', 'riv')): A[o].hide_render = k != v
            A['wrench'].hide_render = k == 'duo'
        shots.append((n, pose, (float(b[2]), 8) if len(b) > 2 else None))
    preview(out, shots, size=int(size), cols=min(6, len(shots)), target=(0, 0, .95), dist=4.0)
