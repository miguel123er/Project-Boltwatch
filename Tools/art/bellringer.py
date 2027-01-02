"""The Bellringer: the cathedral's ringing machine, which took the tenor bell out of the tower when the ringers stopped coming and has carried it ever since.
Built like a bell hung for ringing: an oak sill, two cast A-frames with a bearing on each, an oak headstock on gudgeons with the bell strapped under it by its canons,
a steel wheel on the headstock that a motor at the foot of the frame turns through a chain, and over it all the little louvred roof of a bell-cote.
The bell's own clapper is gone from inside it: the machine holds it in its right hand and strikes the bell from outside, the way a tolling hammer does.
Where the clapper hung there is a lamp. It has no other eye: it finds people by what comes back when the bell has rung (Bellringer.cs).
The bell is the head bone. It hangs plumb whatever the frame does, and turns on the headstock's axle.
Run: python bellringer.py [preview.png "clip@time@angle,..." size dist]"""
import sys
from rig import *
import motion

ROPE = [(0, -.03, -.30)] * 4
D = dict(hip=1.00, pelvis=.16, spine=.20, chest=1.04, neck=.02, head=.55, neckf=0, shoulder=.62, hipw=.30, upper=.78, fore=.76, palm=.16, thigh=.53, shin=.51, ankle=.12, foot=.50, ball=.25, heel=.14, grip2=.45, weapon=1.25,
         chain=ROPE, chain_at=(-.30, -.36, -.02))
# stooped under its load, the clapper hanging from a long right arm with its ball just off the floor
STANCE = dict(pp=3, cp=9, pu=-.07, hp=0, Lr=-.06, Rr=.07, Lf=.07, Rf=-.09, Ly=-8, Ry=12, ry=48, rp=-56, rd=1.30, wy=14, wp=-38, ly=-46, lp=-62, ld=1.36, re=.15, le=.1)
REST = dict({k: 0.0 for k in PARAMS}, ry=80, rp=-20, rd=1.62, wy=0, wp=0, ly=-80, lp=-20, ld=1.62)
LIP, HANG = .30, .62                                       # the bell's radius at the lip, and how far the lip hangs under the axle


class BellRig(Rig):
    """The headstock turns in bearings on top of the frame: the axle stays on the frame and only the bell turns."""
    def solve(self, q):
        out = super().solve(q); R, C, l = out['chest']; N = C + R[:, 1] * l; out['neck'] = (R, N, self.d['neck']); out['head'] = (out['head'][0], N, self.d['head']); return out


rig = BellRig(D, STANCE)


def along(R):
    """Axes for a box that lies along a bone: its height is the bone's length."""
    return np.column_stack([R[:, 2], R[:, 0], R[:, 1]])


def model():
    arm, P = build_armature(rig, REST); parts = []
    def put(o, bone): rigid(o, arm, bone); parts.append(o); return o
    X, F, U = np.eye(3); hips, sp, C, N = P['pelvis'][1], P['spine'][1], P['chest'][1], P['head'][1]
    # --- the hips: a short girder the legs hang from, and the post the frame stands on
    put(box('girder', (.66, .28, .18), hips + U * .05, 'steel_rust', bev=.025), 'pelvis')
    for s in (-1, 1): put(box(f'gusset{s}', (.04, .28, .20), hips + X * s * .22 + U * .05, 'rust', bev=.01), 'pelvis')
    put(lathe('socket', [(.09, .10), (.13, .12), (.13, .18), (.10, .20)], hips, U, 'steel', 16), 'pelvis')
    put(rod('post', sp - U * .04, C - U * .03, .085, 'steel_rust', seg=12), 'spine')
    for h in (.04, .10, .16): put(lathe(f'collar{h}', [(.09, -.014), (.108, -.008), (.108, .008), (.09, .014)], sp + U * h, U, 'rust', 12), 'spine')
    # --- the frame. An oak sill, mortised at the corners
    for t in (-1, 1): put(box(f'sill_fb{t}', (.98, .09, .10), C + F * t * .27, 'oak', bev=.012), 'chest')
    for s in (-1, 1): put(box(f'sill_side{s}', (.09, .66, .10), C + X * s * .36, 'oak', bev=.012), 'chest')
    put(box('deck', (.66, .48, .03), C - U * .03, 'steel_rust', bev=.008, seg=1), 'chest'); put(lathe('seat', [(.10, -.10), (.16, -.08), (.16, -.045)], C, U, 'steel', 16), 'chest')
    for s in (-1, 1):
        for t in (-1, 1): put(lathe(f'sillbolt{s}{t}', [(.022, 0), (.022, .02), (.012, .03)], C + X * s * .36 + F * t * .27 + U * .05, U, 'rust', 6), 'chest')
    # two cast A-frames, one each side of the bell, a bearing on top of each
    for s in (-1, 1):
        top = N + X * s * .36
        for t in (-1, 1):
            foot = C + X * s * .36 + F * t * .27 + U * .05; put(rod(f'aleg{s}{t}', foot, top - U * .06 + F * t * .03, .034, 'steel_rust', .028, seg=8), 'chest')
            put(box(f'ashoe{s}{t}', (.10, .12, .04), foot, 'rust', bev=.008, seg=1), 'chest')
        k = .46; put(rod(f'atie{s}', C + X * s * .36 - F * .27 * (1 - k) + U * (.05 + (N - C)[2] * k), C + X * s * .36 + F * .27 * (1 - k) + U * (.05 + (N - C)[2] * k), .022, 'rust', seg=6), 'chest')
        put(box(f'bearing{s}', (.11, .20, .13), top - U * .01, 'steel', bev=.02), 'chest'); put(lathe(f'bearcap{s}', [(.03, 0), (.055, .005), (.055, .03), (.03, .04)], top + X * s * .05, X * s, 'patina', 10), 'chest')
        for t in (-1, 1): put(lathe(f'bearbolt{s}{t}', [(.016, 0), (.016, .02)], top + F * t * .075 + U * .055, U, 'rust', 6), 'chest')
    # low rails front and back, under the swing of the bell
    for t in (-1, 1): put(rod(f'rail{t}', C + F * t * .27 - X * .36 + U * .20, C + F * t * .27 + X * .36 + U * .20, .018, 'rust', seg=6), 'chest')
    # the ringing motor on the sill, its gearbox and the sprocket the chain runs on
    mc = C + U * .20 + X * .08; put(box('motor', (.32, .28, .24), mc, 'enamel_small', bev=.05), 'chest')
    for s in (-1, 1): put(lathe(f'motorend{s}', [(.06, 0), (.125, .005), (.125, .03), (.09, .05)], mc + X * s * .16, X * s, 'steel_rust', 14), 'chest')
    for i in range(5): put(box(f'fin{i}', (.26, .30, .012), mc + U * (-.08 + .04 * i), 'rust', bev=.004, seg=1), 'chest')
    put(box('gearbox', (.15, .22, .22), C + U * .19 - X * .22, 'steel_rust', bev=.03), 'chest'); put(rod('shaft', C + U * .20 - X * .28, C + U * .20 - X * .47, .02, 'steel', seg=8), 'chest')
    put(lathe('sprocket', [(.02, -.015), (.075, -.015), (.085, 0), (.075, .015), (.02, .015)], C + U * .20 - X * .44, X, 'steel', 12), 'chest')
    put(box('junction', (.12, .05, .14), C + X * .30 + F * .20 + U * .16, 'rust', bev=.012), 'chest'); put(rod('cable', C + X * .30 + F * .18 + U * .10, mc + X * .10 + F * .13 - U * .06, .012, 'pupil', seg=5), 'chest')
    # the pilot lamp on the motor: the only light on it that faces forward
    lp = mc + F * .15 + U * .04 - X * .07; put(lathe('pilot', [(.03, -.02), (.05, 0), (.05, .02)], lp, F, 'steel_rust', 10), 'chest'); put(lathe('pilotlens', [(0, .015), (.042, .015), (.036, .035), (0, .045)], lp, F, 'eye', 10), 'chest')
    # the arms hang from brackets on the A-frames
    for s, k in (('L', -1), ('R', 1)):
        sh = P[f'upperarm.{s}'][1]; top = N + X * k * .36
        put(rod(f'bracket_a{s}', top - U * .08, sh + U * .04 - X * k * .04, .034, 'steel_rust', seg=8), 'chest'); put(rod(f'bracket_b{s}', C + X * k * .36 + U * (sh - C)[2] * .72, sh - U * .05 - X * k * .04, .026, 'rust', seg=6), 'chest')
        put(box(f'shoulder{s}', (.17, .20, .19), sh - X * k * .02, 'steel_rust', bev=.035), 'chest')
    # rope kept on the frame for the day the wheel's rope gives out
    cl = C + X * .42 - F * .06 + U * .42; put(lathe('coil', [(.08, -.03), (.12, -.04), (.14, 0), (.12, .04), (.08, .03), (.07, 0), (.08, -.03)], cl, X, 'rag', 14), 'chest'); put(rod('coilpeg', cl - X * .07, cl + X * .06, .014, 'steel', seg=6), 'chest')
    # the ground pulley the ringers' rope runs through, at the back of the sill
    gp = C + X * D['chain_at'][0] + F * D['chain_at'][1] + U * .02; put(lathe('pulley', [(.015, -.02), (.055, -.02), (.04, 0), (.055, .02), (.015, .02)], gp, X, 'steel', 12), 'chest'); put(box('pulleycheek', (.07, .10, .03), gp + F * .05 - U * .01, 'rust', bev=.008, seg=1), 'chest')
    # --- the bell and its headstock: the head. Everything here turns on the axle through N
    put(box('headstock', (1.02, .15, .15), N, 'oak', bev=.02), 'head')
    for x in (-.17, .17): put(box(f'strap{x}', (.035, .17, .30), N - U * .06, 'rust', bev=.008, seg=1), 'head'); put(lathe(f'strapnut{x}', [(.018, 0), (.018, .025)], N + X * x + U * .075, U, 'steel', 6), 'head')
    for s in (-1, 1): put(rod(f'gudgeon{s}', N + X * s * .49, N + X * s * .56, .03, 'steel', seg=10), 'head')
    cr = N - U * .135                                       # the crown of the bell
    for i in range(6): a_ = math.pi / 3 * i; put(rod(f'canon{i}', cr + (X * cos(a_) + F * sin(a_)) * .085, N - U * .07 + (X * cos(a_) + F * sin(a_)) * .05, .02, 'patina', seg=6), 'head')
    put(rod('argent', cr, N - U * .07, .035, 'patina', seg=8), 'head')
    prof = [(.02, 0), (.125, .004), (.152, .035), (.160, .10), (.172, .22), (.205, .34), (.255, .43), (.292, .475), (.300, .485), (.298, .50), (.268, .50), (.222, .40), (.168, .27), (.140, .14), (.118, .07), (.02, .055)]
    put(lathe('bell', prof, cr, -U, 'patina', 32), 'head')
    for h, r_ in ((.06, .158), (.40, .236), (.425, .252)): put(lathe(f'moulding{h}', [(r_, -.006), (r_ + .008, 0), (r_, .006)], cr - U * h, -U, 'patina', 32), 'head')
    # a crack up from the lip, stopped long ago with a drilled hole
    ck = cr - U * .40 + F * .232 + X * .07; put(box('crack', (.012, .03, .19), ck + F * .01, 'pupil', R=rx(rad(-24)) @ rz(rad(6)), bev=0, seg=1), 'head'); put(lathe('crackstop', [(0, 0), (.014, 0), (.014, .012)], cr - U * .30 + F * .186 + X * .062, F, 'pupil', 8), 'head')
    # where the clapper hung: the staple, and the lamp it looks through
    put(rod('staple', cr - U * .05, cr - U * .16, .018, 'rust', seg=6), 'head'); put(ball('lens', cr - U * .20, .055, 'eye', seg=12), 'head'); put(lathe('lenshood', [(.062, -.05), (.07, -.04), (.07, .0), (.062, .01)], cr - U * .20, -U, 'steel_rust', 12), 'head')
    # --- the legs: tubes, a drum at each joint, a cast shoe for a foot
    for s, k in (('L', -1), ('R', 1)):
        R, o, l = P[f'thigh.{s}']; A = R[:, 1]; put(lathe(f'hipdrum{s}', [(.09, -.10), (.125, -.08), (.125, .08), (.09, .10)], o, X, 'steel', 14), f'thigh.{s}')
        put(rod(f'th{s}', o + A * .03, o + A * (l - .02), .088, 'steel_rust', .072, seg=10), f'thigh.{s}'); put(lathe(f'thband{s}', [(.09, -.03), (.10, -.022), (.10, .022), (.09, .03)], o + A * .22, A, 'rust', 10), f'thigh.{s}')
        R, o, l = P[f'shin.{s}']; A = R[:, 1]; put(lathe(f'knee{s}', [(.08, -.10), (.115, -.08), (.115, .08), (.08, .10)], o, X, 'patina', 14), f'shin.{s}')
        put(rod(f'sh{s}', o + A * .03, o + A * (l - .02), .068, 'steel_rust', .056, seg=10), f'shin.{s}'); put(rod(f'strut{s}', o + A * .06 - R[:, 0] * .0 + np.cross(A, X) * .105, o + A * (l - .05) + np.cross(A, X) * .07, .022, 'rust', seg=6), f'shin.{s}')
        o = P[f'foot.{s}'][1]; put(lathe(f'ankle{s}', [(.06, -.08), (.08, -.065), (.08, .065), (.06, .08)], o, X, 'steel', 12), f'foot.{s}')
        put(box(f'shoe{s}', (.21, .50, .08), o + F * .08 - U * .08, 'steel_rust', bev=.02, taper=1.08), f'foot.{s}'); put(box(f'toe{s}', (.18, .12, .06), o + F * .34 - U * .07, 'rust', bev=.015), f'foot.{s}')
        put(box(f'instep{s}', (.14, .20, .08), o + F * .03 - U * .03, 'rust', bev=.02), f'foot.{s}')
    # --- the arms: long, for a rope that hung from far above
    for s, k in (('L', -1), ('R', 1)):
        R, o, l = P[f'upperarm.{s}']; A = R[:, 1]; put(lathe(f'shdrum{s}', [(.08, -.10), (.115, -.085), (.115, .085), (.08, .10)], o, R[:, 2], 'patina', 14), f'upperarm.{s}')
        put(rod(f'ua{s}', o + A * .03, o + A * (l - .02), .072, 'steel_rust', .06, seg=10), f'upperarm.{s}'); put(lathe(f'uaband{s}', [(.075, -.03), (.084, -.02), (.084, .02), (.075, .03)], o + A * .5, A, 'rust', 10), f'upperarm.{s}')
        R, o, l = P[f'forearm.{s}']; A = R[:, 1]; T = R[:, 2]; put(lathe(f'elbow{s}', [(.065, -.085), (.095, -.07), (.095, .07), (.065, .085)], o, T, 'steel', 14), f'forearm.{s}')
        for j in (-1, 1): put(rod(f'fa{s}{j}', o + A * .03 + T * j * .045, o + A * (l - .02) + T * j * .036, .032, 'steel_rust', seg=8), f'forearm.{s}')
        # rope whipped round the forearm, so the wrist doesn't chafe it through
        put(lathe(f'whip{s}', [(.07, 0), (.085, .01), (.085, .22), (.07, .23)], o + A * .30, A, 'rag', 10, squash=(1, .72), ref=tuple(R[:, 0])), f'forearm.{s}')
        R, o, l = P[f'hand.{s}']; A = R[:, 1]; T = R[:, 2]; Sd = R[:, 0]; put(lathe(f'wrist{s}', [(.035, -.045), (.05, -.035), (.05, .035), (.035, .045)], o, T, 'patina', 10), f'hand.{s}')
        put(box(f'palm{s}', (.07, .15, .15), o + A * .09, 'steel_rust', R=along(R), bev=.015), f'hand.{s}')
        for j in (-1, 0, 1):
            f0 = o + A * .15 + T * j * .052; f1 = f0 + A * .09 + Sd * .03 * k; put(rod(f'fing{s}{j}a', f0, f1, .022, 'steel', seg=6), f'hand.{s}'); put(rod(f'fing{s}{j}b', f1, f1 + A * .04 + Sd * .07 * k, .02, 'steel', .013, seg=6), f'hand.{s}')
    # --- the ringers' rope: through the ground pulley and down behind it, the sally still on it. The game lets it swing
    for i in range(len(ROPE)):
        R, o, l = P[f'tail{i + 1}']; A = R[:, 1]; put(rod(f'rope{i}', o, o + A * l, .017, 'rag', seg=6), f'tail{i + 1}')
        if i in (1, 2):
            put(rod(f'sally{i}', o + A * .01, o + A * (l - .01), .042, 'post_red', seg=10), f'tail{i + 1}')
            for h in (.08, .20): put(lathe(f'sallyband{i}{h}', [(.043, -.025), (.046, 0), (.043, .025)], o + A * h, A, 'paper', 10), f'tail{i + 1}')
    R, o, l = P[f'tail{len(ROPE)}']; put(ball('ropeknot', o + R[:, 1] * l, .032, 'rag', seg=8), f'tail{len(ROPE)}')
    # moss on the sill, where rain ran off the roof for years
    for n, (c, r_) in enumerate(((C + X * .40 + F * .27 + U * .055, (.13, .07, .035)), (C - X * .30 - F * .28 + U * .055, (.16, .06, .03)))):
        put(sdf_mesh(f'moss{n}', lambda p, c=c, r_=r_: ellipsoid(p, c, r_) + .010 * np.sin(p[:, 0] * 61 + 2 * np.sin(p[:, 1] * 47)) * np.sin(p[:, 1] * 53), c - np.array(r_) * 1.6, c + np.array(r_) * 1.6, 'moss', .012), 'chest')
    body_ = join(parts, 'Bellringer')

    # --- what the wrench can tear off, each its own object
    # the bell-cote: four oak posts from the sill, louvre boards at both ends, a low roof of boards with a lead ridge (stage 1 to 2). Under it the bell can't swing right over
    eave, ridge, half = N + U * .37, N + U * .54, .44; c_ = []
    for s in (-1, 1):
        for t in (-1, 1): c_.append(rod(f'cpost{s}{t}', C + X * s * .52 + F * t * .30 + U * .04, eave + X * s * .52 + F * t * .38 - U * .02, .03, 'oak', .026, seg=6)); c_.append(box(f'cfoot{s}{t}', (.09, .09, .05), C + X * s * .50 + F * t * .30 + U * .03, 'rust', bev=.01, seg=1))
        for i, h in enumerate((.02, .14, .26)): c_.append(box(f'louvre{s}{i}', (.022, .66 + .05 * i, .10), N + X * s * .525 + U * h, 'oak' if (i + s) % 3 else 'steel_rust', R=ry(rad(26 * s)), bev=.006, seg=1))
        c_.append(rod(f'cplate{s}', eave + X * s * .52 - F * .40, eave + X * s * .52 + F * .40, .028, 'oak', seg=6)); c_.append(rod(f'cking{s}', eave + X * s * .52, ridge + X * s * .52 - U * .03, .024, 'oak', seg=6))
    pitch = math.atan2((ridge - eave)[2], half); ln = half / cos(pitch) + .06
    for t in (-1, 1):
        mid = (eave + ridge) / 2 + F * t * (half / 2 + .02) + U * .02; c_.append(box(f'roof{t}', (1.20, ln, .03), mid, 'oak', R=rx(-pitch * t), bev=.008, seg=1))
        for x in (-.36, 0, .36): c_.append(box(f'batten{t}{x}', (.04, ln - .02, .018), mid + X * x + U * .024, 'rust' if x else 'steel_rust', R=rx(-pitch * t), bev=.004, seg=1))
    c_.append(rod('ridgelead', ridge - X * .61 + U * .03, ridge + X * .61 + U * .03, .03, 'steel_rust', seg=8))
    # a slipped board, and what has settled on a roof nobody climbs: moss, and a nest with nobody in it
    c_.append(box('loose', (.30, ln * .7, .03), (eave + ridge) / 2 - F * (half / 2 + .10) + X * .50 + U * .0, 'oak', R=rx(pitch) @ rz(rad(9)), bev=.008, seg=1))
    for n, (c, r_) in enumerate((((eave + ridge) / 2 + F * .24 - X * .22 + U * .045, (.22, .13, .03)), ((eave + ridge) / 2 - F * .20 + X * .05 + U * .05, (.16, .15, .03)))):
        c_.append(sdf_mesh(f'roofmoss{n}', lambda p, c=c, r_=r_: ellipsoid(p, c, r_) + .010 * np.sin(p[:, 0] * 58 + 2 * np.sin(p[:, 1] * 43)) * np.sin(p[:, 1] * 51), c - np.array(r_) * 1.6, c + np.array(r_) * 1.6, 'moss', .012))
    nest = ridge - X * .34 + F * .10 + U * .035; c_.append(lathe('nest', [(.0, .0), (.10, .0), (.125, .03), (.115, .065), (.085, .06), (.06, .03), (.0, .028)], nest, U, 'rag', 12))
    for i in range(7): a_ = 2.4 * i; c_.append(rod(f'twig{i}', nest + (X * cos(a_) + F * sin(a_)) * .05 + U * .05, nest + (X * cos(a_ + 1.3) + F * sin(a_ + 1.3)) * .16 + U * (.04 + .012 * (i % 3)), .006, 'oak', seg=4))
    for x in c_: rigid(x, arm, 'chest')
    cote = join(c_, 'Cote')
    # the wheel on the headstock and the chain that turned it (stage 2 to 3)
    wc = N - X * .44; w = [lathe('rim', [(.30, -.03), (.34, -.035), (.325, 0), (.34, .035), (.30, .03)], wc, X, 'steel_rust', 28), lathe('hub', [(.03, -.05), (.075, -.05), (.075, .05), (.03, .05)], wc, X, 'steel', 12)]
    for i in range(6): a_ = math.pi / 3 * i + .3; w.append(rod(f'spoke{i}', wc + (F * cos(a_) + U * sin(a_)) * .06, wc + (F * cos(a_) + U * sin(a_)) * .31, .016, 'rust' if i % 2 else 'steel_rust', seg=6))
    w.append(box('garter', (.03, .06, .05), wc + U * .30, 'rust', bev=.008, seg=1))
    for x in w: rigid(x, arm, 'head')
    sk = C + U * .20 - X * .44; ch = [rod(f'chain{t}', sk + F * t * .08, wc + F * t * .335, .011, 'rust', seg=5) for t in (-1, 1)]
    for x in ch: rigid(x, arm, 'chest')
    wheel = join(w + ch, 'Wheel')
    # the clapper: forged iron as long as a man's leg. The eye it hung by, the shaft, the ball that did the striking, and the flight below it that kept it swinging true
    R, o, l = P['weapon']; A, T = R[:, 1], R[:, 2]
    k_ = [lathe('clapeye', [(.022, -.03), (.055, -.03), (.06, 0), (.055, .03), (.022, .03)], o - A * .17, T, 'steel_rust', 12), rod('clapshaft', o - A * .13, o + A * .90, .03, 'steel_rust', .042, seg=10),
          ball('clapball', o + A * .95, .125, 'steel', squash=(1, 1, 1), seg=16), rod('flight', o + A * 1.03, o + A * 1.24, .045, 'rust', .03, seg=10), lathe('collar', [(.04, -.02), (.05, 0), (.04, .02)], o + A * .84, A, 'rust', 10),
          box('baldric', (.02, .075, .14), o - A * .23, 'leather', R=along(R), bev=.006, seg=1)]
    for x in k_: rigid(x, arm, 'weapon')
    clapper = join(k_, 'Clapper')
    return arm, P, [body_, cote, wheel, clapper]


W = 2 * math.pi
S = {'STANCE': 1}; s0 = STANCE
def loop(name, L, fn, **e): return Clip(name, L, fn=fn, loop=True, **e)


def show(c, t): p = motion.perform(rig, c, 60, 1.6); return p[min(round(t * 60), len(p) - 1)]


def still(t): return dict(s0, pu=-.07 + .012 * sin(W * t), cp=9 + 1.0 * sin(W * t), hp=3 * sin(W * t + .8), rp=-56 + 1.2 * sin(W * t + .5), lp=-62 + 1.5 * sin(W * t + .3))
# the clapper laid against the lip of the bell when the bell has swung up to meet it
HIT = dict(ry=81, rp=-31, rd=1.13, wy=-55, wp=43)
BACK = dict(ry=112, rp=-6, rd=1.42, wy=82, wp=24)
def toll_alone(t):
    """Its work, for nobody: once in every eight seconds the bell swings up and the clapper meets it (at half time)."""
    c = max(0, cos(W * (t - .5))); k = c ** 6; q = dict(s0, hp=-80 * c ** 2 + 5 * sin(W * 3 * t) * (1 - c), cp=9 - 6 * k + .8 * sin(W * 2 * t), pu=-.07 + .04 * k, lp=-62 + 1.5 * sin(W * 2 * t))
    for n in HIT: q[n] = s0[n] + (HIT[n] - s0[n]) * k
    return q
def sway(t, a, s): return dict(ry=48, rd=1.30, rp=-56 + 3 * cos(2 * a), wy=14, wp=-38 + 3 * cos(2 * a + .8), ly=-46, lp=-62 + 5 * cos(a), ld=1.36, cp=10, hp=9 * cos(2 * a + 1.2))

K = dict(pu=-.56, pp=6, cp=28, hp=0, Lf=.30, Rf=-.36, Rp=35, ry=40, rp=-62, rd=1.46, wy=30, wp=-14, ly=-40, lp=-66, ld=1.46)      # down on a knee, the clapper on the stones, the bell hanging
UP = dict(cp=-13, pp=-4, ry=8, rp=76, rd=1.25, wy=0, wp=112, lg=1, pu=.02, hp=16)                                               # both hands, right over the roof
DOWN = dict(cp=30, pp=10, ry=0, rp=-45, rd=1.5, wy=0, wp=-45, lg=1, pu=-.24, Lf=.36, hp=-34)
CLIPS = [
    loop('idle', 3.6, still), loop('work', 8.0, toll_alone),
    Clip('walk', 1.3, fn=gait(rig, .95, .12, 0, .022, .05, 2, 5, .62, sway, False, 6, 12), loop=True, speed=.95 / .62 / 1.3),
    Clip('walk_back', 1.3, fn=gait(rig, .60, .09, 180, .018, .04, 1, 3, .62, sway), loop=True, speed=.60 / .62 / 1.3),
    Clip('walk_left', 1.3, fn=gait(rig, .56, .09, -90, .018, .03, 0, 2, .62, sway), loop=True, speed=.56 / .62 / 1.3),
    Clip('walk_right', 1.3, fn=gait(rig, .56, .09, 90, .018, .03, 0, 2, .62, sway), loop=True, speed=.56 / .62 / 1.3),
    # somebody has come in: it stops, the bell swings up mouth first, and the lamp inside looks down the nave (impact)
    Clip('notice', 2.6, [(.5, 'io', dict(cp=4, hp=10)), (1.0, 'io', dict(cp=0, hp=-62, pu=-.02)), (1.25, 'back', dict(cp=-6, hp=-96, pu=.02)), (1.9, 'io', dict(cp=3, hp=-40)), (2.6, 'io', dict(S))], impact=1.25, free=2.2, reach=0),
    # toll: the arm goes out and back, the bell swings up to face you, the clapper comes in (hit). The ring leaves with the stroke
    Clip('toll', 3.0, [(.35, 'io', dict(cp=12, ry=95, rp=-15, rd=1.35, wy=70, wp=10)), (1.05, 'back', dict(BACK, cp=2, hp=-86, pu=0)), (1.25, 'io', dict(cp=1, hp=-90)), (1.40, 'in', dict(HIT, hp=-80)), (1.55, 'out', dict(hp=-100, wy=-20, wp=30, ry=88, rd=1.2)),
                       (2.2, 'io', dict(hp=38, cp=8, ry=60, rp=-45, rd=1.3, wy=14, wp=-20)), (2.6, 'io', dict(hp=-14)), (3.0, 'io', dict(S))], hits=[1.40], impact=1.40, heaves=[.35], free=2.5, reach=0),
    # twice: the second stroke as the bell comes back
    Clip('toll2', 3.7, [(.35, 'io', dict(cp=12, ry=95, rp=-15, rd=1.35, wy=70, wp=10)), (1.05, 'back', dict(BACK, cp=2, hp=-86, pu=0)), (1.25, 'io', dict(cp=1, hp=-90)), (1.40, 'in', dict(HIT, hp=-80)), (1.55, 'out', dict(hp=-100, wy=-20, wp=30, ry=88, rd=1.2)),
                        (1.85, 'io', dict(BACK, hp=-40)), (2.00, 'io', dict(hp=-86)), (2.12, 'in', dict(HIT, hp=-80)), (2.27, 'out', dict(hp=-100, wy=-20, wp=30, ry=88, rd=1.2)),
                        (2.9, 'io', dict(hp=38, cp=8, ry=60, rp=-45, rd=1.3, wy=14, wp=-20)), (3.3, 'io', dict(hp=-14)), (3.7, 'io', dict(S))], hits=[1.40, 2.12], impact=1.40, heaves=[.35], free=3.2, reach=0),
    # strike: both hands, over the roof and down on the place it heard you. The ball stays in the stones for a moment
    Clip('strike', 2.9, [(.35, 'io', dict(cp=4, ry=20, rp=10, rd=1.0, wy=0, wp=40, lg=1)), (1.05, 'back', dict(UP)), (1.28, 'io', dict(cp=-15, rp=79)), (1.45, 'in', dict(DOWN)), (1.62, 'out', dict(cp=33, pu=-.27)), (2.3, 'io', dict(cp=24, pu=-.18, hp=12)), (2.9, 'io', dict(S, lg=0))],
         active=[1.36, 1.47], impact=1.45, move=[1.22, 1.47, .6], free=2.6),
    # sweep: the clapper carried right round at the height of a belt, from its right to its left
    Clip('sweep', 3.0, [(.4, 'io', dict(cy=25, ry=60, rp=-24, rd=1.4, wy=60, wp=-8)), (1.1, 'back', dict(cy=70, py=15, ry=120, rp=-30, rd=1.45, wy=130, wp=-8, Rf=-.28, cp=8, hp=-14)), (1.3, 'io', dict(cy=76)),
                        (1.75, 'in', dict(cy=-70, py=-12, ry=-50, rp=-32, rd=1.45, wy=-70, wp=-12, cp=14, hp=20)), (1.95, 'out', dict(cy=-82)), (2.4, 'io', dict(cy=-56, hp=-10)), (3.0, 'io', dict(S))], active=[1.36, 1.78], impact=-1, free=2.7, reach=0),
    # peal: for whoever stands under it. It rears, the bell swings back, and the whole frame comes down with the bell's mouth first
    Clip('peal', 2.9, [(.4, 'io', dict(pu=-.16, cp=18)), (1.1, 'back', dict(pu=.05, cp=-14, hp=58, ry=70, rp=40, rd=1.5, wy=40, wp=80, ly=-70, lp=40, ld=1.5)), (1.3, 'io', dict(cp=-16, hp=64)),
                       (1.48, 'in', dict(cp=38, pp=8, pu=-.30, hp=-96, ry=30, rp=-50, rd=1.4, wy=10, wp=-50, ly=-30, lp=-50, ld=1.4)), (1.65, 'out', dict(cp=41, pu=-.33)), (2.2, 'io', dict(cp=30, pu=-.22, hp=-30)), (2.9, 'io', dict(S))], active=[1.40, 1.50], impact=1.48, free=2.6, reach=0),
    # lunge: it gathers itself over the clapper and runs it through the place it heard you. Then it has to stop
    Clip('lunge', 2.8, [(.35, 'io', dict(cp=14, pu=-.12, ry=30, rp=-30, rd=.95, wy=0, wp=0, lg=1)), (1.0, 'back', dict(cp=20, pu=-.20, pf=-.10, ry=40, rp=-30, rd=.82, wy=6, wp=2, lg=1, Rf=-.30)), (1.15, 'io', dict(pf=-.13)),
                        (1.45, 'in', dict(cp=28, pf=.25, pu=-.16, ry=0, rp=-18, rd=1.7, wy=0, wp=-8, lg=1, Lf=.5, Rf=-.4, hp=30)), (1.7, 'out', dict(cp=31, hp=-30)), (2.3, 'io', dict(cp=34, pu=-.2, hp=14)), (2.8, 'io', dict(S, lg=0))],
         active=[1.30, 1.50], impact=1.45, move=[1.15, 1.47, 3.6], free=2.5, reach=0),
    # it has lost you: the bell held still, the frame turning slowly from side to side
    Clip('listen', 2.0, [(.6, 'io', dict(cy=-24, cp=5, hp=-20)), (1.4, 'io', dict(cy=24, hp=-28)), (2.0, 'io', dict(S))], reach=0),
    # knell: with the roof gone the bell goes right over, four times, and the clapper is held where every turn strikes it. Afterwards the floor won't keep still
    Clip('knell', 6.0, [(.5, 'io', dict(cp=4, pu=-.14, Lr=-.16, Rr=.16, ry=70, rp=-10, rd=1.3, wy=20, wp=30)), (1.1, 'io', dict(hp=55, cp=2, ry=78, rp=-24, rd=1.14, wy=-52, wp=41)), (4.3, 'lin', dict(hp=-1385, cp=6)), (4.8, 'out', dict(hp=-1440, cp=16)),
                        (5.3, 'io', dict(cp=22, pu=-.20, ry=48, rp=-56, rd=1.3, wy=14, wp=-38, cr=5)), (6.0, 'io', dict(S, hp=-1440))], hits=[1.5, 2.3, 3.1, 3.9], impact=1.5, heaves=[.5], free=5.7, plain=1),
    Clip('flinch', .7, [(.10, 'out', dict(cp=0, cy=10, hp=-26, pf=-.05)), (.7, 'io', dict(S))], reach=0),
    Clip('stagger', 1.3, [(.22, 'out', dict(cp=-8, hp=40, pf=-.14, rp=-30, lp=-30)), (.85, 'in', dict(K)), (1.0, 'out', dict(pu=-.60, cp=32)), (1.3, 'io', dict(pu=-.56, cp=28))], reach=0),
    loop('kneel', 2.4, lambda t: dict(K, cp=28 + 1.4 * sin(W * t), hp=7 * sin(W * t), ld=1.46 + .02 * sin(W * t))),
    # a part comes off
    Clip('unbolted', 2.3, [(0, 'lin', dict(K)), (.35, 'io', dict(cp=33, cy=-4)), (.58, 'io', dict(cp=30, cy=9)), (.82, 'io', dict(cp=34, cy=-6)), (1.04, 'io', dict(cp=31, cy=7)), (1.26, 'snap', dict(cp=4, hp=-40, pf=-.10, cy=0)), (1.7, 'io', dict(cp=16, hp=24, pu=-.46)), (2.3, 'io', dict(cp=20, pu=-.40, hp=0))], pop=1.24, reach=0),
    # up again, and the bell is struck once in anger (impact)
    Clip('enrage', 2.8, [(0, 'lin', dict(K, cp=20, pu=-.40)), (.8, 'io', dict(S, cp=8, pu=-.10)), (1.05, 'back', dict(BACK, cp=0, hp=-86)), (1.25, 'in', dict(HIT, hp=-80)), (1.45, 'out', dict(hp=-100, wy=-20, wp=30)), (2.1, 'io', dict(hp=30, cp=8)), (2.8, 'io', dict(S))], impact=1.25, reach=0),
    # the end: it reaches for one more stroke, a bearing lets go, and the frame goes down on its face with the bell rolling out in front
    Clip('death', 4.2, [(0, 'lin', dict(K)), (.40, 'io', dict(cp=33, cy=-6)), (.80, 'io', dict(cp=29, cy=8)), (1.1, 'io', dict(cp=33, cy=-4)), (1.26, 'snap', dict(cp=2, hp=-50, cy=0)), (2.1, 'io', dict(BACK, cp=-8, hp=-84, pu=-.30)), (2.5, 'io', dict(cp=-10, hp=-90)),
                        (3.3, 'in', dict(cp=74, pp=34, hp=-150, pu=-.80, pf=.20, ry=40, rp=-30, rd=1.6, wy=30, wp=-30, ly=-50, lp=-20, ld=1.6, Lf=.5, Rf=-.5, Rp=40)), (3.45, 'out', dict(cp=70, hp=-140)), (3.8, 'io', dict(cp=74, hp=-156)), (4.2, 'io', dict(cp=73))], pop=1.24, impact=3.3, reach=0),
]
CLIPS.append(Clip('fall', 4.2, list(CLIPS[-1].keys), pop=1.24, impact=3.3, reach=0))


if __name__ == '__main__':
    reset(); arm, P, meshes = model(); print('triangles', sum(len(p.vertices) - 2 for m in meshes for p in m.data.polygons))
    if len(sys.argv) > 1:
        by = {c.name: c for c in CLIPS}; shots = []
        for s in (sys.argv[2] if len(sys.argv) > 2 else 'idle@0@25,idle@0@90,idle@0@180,idle@0@-60').split(','):
            n, t, a = s.split('@'); shots.append((f'{n} {t}', (lambda n=n, t=t: set_pose(arm, rig, P, show(by[n], float(t)))), (float(a), 8)))
        preview(sys.argv[1], shots, size=int(sys.argv[3]) if len(sys.argv) > 3 else 300, cols=min(6, len(shots)), target=(0, 0, 1.55), dist=float(sys.argv[4]) if len(sys.argv) > 4 else 9.5, samples=8)
    else:
        contact(meshes, .40); bake(arm, rig, P, CLIPS, 1.6); A = os.path.join(TEX, '..'); export(os.path.join(A, 'Characters', 'Bellringer.fbx')); write_events(os.path.join(A, 'Characters', 'BellringerClips.json'), CLIPS)
