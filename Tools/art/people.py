"""The two heroes in the plain outfit of the Breaker, on the skeleton and movements of hero.py.
Look: python people.py look sheet.png man|woman view,view size      views: front side back three head headside headback idle@time@angle
The drawings they follow were made with Codex image generation, see CREDITS.md."""
import sys, random, os
from rig import *

X, F, U = np.eye(3)
V = lambda *a: np.array(a, float)
PLAIN.update({'hero_iris': (.17, .078, .030), 'hero_lip': (.32, .125, .078), 'hero_lash': (.020, .012, .009)})

WHO = {
    'man': dict(
        # height: half width, half depth of the coat
        torso=[(.80, .206, .156), (.83, .203, .154), (.92, .183, .140), (1.03, .149, .113), (1.12, .158, .119), (1.24, .179, .130), (1.33, .172, .122), (1.40, .120, .095), (1.46, .06, .06)],
        bust=0, shoulder=(.000, .076, .060, .052), trap=.052, belt=1.0, neck=.051, hips=1.0,
        skull=(.0755, .097, .104), low=(.053, .060, .080), cheek=(.046, .053, .098, .022), jaw=(.0475, .012, .060, .0195), chin=(.013, .078, .027, .0185), nose=(.0078, .0118, .0085), eye=(.0345, .0205, .0100), lids=(.0190, .0088),
        brow=(.0070, .0036), brows=((.0115, .0955, .1400), (.034, .0935, .1500), (.0585, .0715, .1470)), lips=(.0245, .0038, .0050), ears=1.0),
    'woman': dict(
        torso=[(.80, .206, .156), (.83, .203, .154), (.92, .182, .140), (1.03, .133, .104), (1.12, .141, .111), (1.22, .157, .121), (1.30, .153, .114), (1.38, .108, .088), (1.45, .055, .055)],
        bust=1, shoulder=(.014, .066, .053, .047), trap=.044, belt=.93, neck=.043, hips=1.0,
        skull=(.0725, .094, .102), low=(.048, .058, .078), cheek=(.043, .054, .100, .021), jaw=(.0385, .018, .064, .0175), chin=(.005, .0765, .030, .0150), nose=(.0060, .0095, .0072), eye=(.0335, .0215, .0110), lids=(.0198, .0105),
        brow=(.0046, .0024), brows=((.0125, .0945, .1440), (.034, .0920, .1545), (.0565, .0700, .1505)), lips=(.0205, .0052, .0064), ears=.8),
}


def smax(k, *ds): return -smin(k, *[-d for d in ds])
def sweep(name, pts, wide, thick, mat, out, seg=8, steps=10):
    """A flattened strand along a curve: wide across, thick along 'out' (a point to turn away from, or a direction per point)."""
    pts = np.array(pts, float); n = len(pts); t = np.linspace(0, n - 1, steps + 1); P = []
    for u in t:                                                   # Catmull-Rom through the given points
        i = min(int(u), n - 2); f = u - i; a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        P.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    P = np.array(P); T = np.gradient(P, axis=0); v, fc = [], []; W = np.interp(np.linspace(0, 1, steps + 1), np.linspace(0, 1, len(wide)), wide); H = np.interp(np.linspace(0, 1, steps + 1), np.linspace(0, 1, len(thick)), thick)
    for p, d, w, h in zip(P, T, W, H):
        d = unit(d); o = unit((p - out) - d * ((p - out) @ d)); s = np.cross(d, o)
        for i in range(seg): a = 2 * math.pi * i / seg; v.append(p + s * cos(a) * w + o * sin(a) * h)
    for j in range(steps):
        for i in range(seg): fc.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i))
    fc += [tuple(range(seg)), tuple(range(steps * seg, (steps + 1) * seg))]; return mesh_obj(name, v, fc, mat)


def supple(o, arm, pose, bones, power=4, rounds=8):
    """Weights by distance to each bone, then evened out over the surface, so cloth bends round instead of folding at one line."""
    me = o.data; v = np.array([ROT @ np.array(x.co) for x in me.vertices]); w = np.array([1 / np.maximum(capsule(v, pose[b][1], pose[b][1] + pose[b][0][:, 1] * pose[b][2], 0, 0), .012) ** power for b in bones]); w /= w.sum(0)
    e = np.array([x.vertices[:] for x in me.edges]); n = np.zeros(len(v)); np.add.at(n, e[:, 0], 1); np.add.at(n, e[:, 1], 1)
    for _ in range(rounds): m = np.zeros_like(w); np.add.at(m.T, e[:, 0], w.T[e[:, 1]]); np.add.at(m.T, e[:, 1], w.T[e[:, 0]]); w = .4 * w + .6 * m / np.maximum(n, 1)
    drop = np.argsort(w, 0)[:-4] if len(bones) > 4 else None
    if drop is not None: np.put_along_axis(w, drop, 0, 0)
    w[w < .03] = 0; w /= w.sum(0)
    for b, row in zip(bones, w):
        g = o.vertex_groups.new(name=b)
        for i in np.nonzero(row)[0]: g.add([int(i)], float(row[i]), 'REPLACE')
    attach(o, arm)


def lighten(o, ratio):
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; apply(o); box_uv(o.data, 64); o.data.shade_smooth(); return o


def crease(a, z, a0, z0, wide, tilt, size, depth):
    """One fold in cloth: a valley with a ridge above it, running 'wide' radians around a limb."""
    da = (a - a0 + math.pi) % (2 * math.pi) - math.pi; f = np.clip(1 - (da / wide) ** 2, 0, 1) ** 1.5; q = (z - z0 - tilt * da) / size
    return depth * f * (np.exp(-q * q) - .75 * np.exp(-(q - 1.7) ** 2))


def hair(who, c, rng, flat=0):
    """Chunky locks in rings around the head, lowest first, each bending out and up at its tip. flat presses them down for a helmet."""
    man = who == 'man'; R = V(.085, .102, .104) if man else V(.084, .101, .104); L = []; loose_ = 1 - flat
    def at(az, el, r): a, e = rad(az), rad(el); return c + R * r * V(sin(a) * cos(e), cos(a) * cos(e), sin(e))
    def lock(az, e0, e1, lift, w, drift=0, curl=0, th=.62, mat='hero_hair'):
        """From elevation e0 down to e1, 'lift' off the head at the end; curl bends the last third outwards and back up."""
        pts = [at(az, e0, .92)]
        for f in (.25, .52, .78, 1): c_ = max(0, f - .40) / .60; pts.append(at(az + drift * f ** 1.4, e0 + (e1 - e0) * f + curl * loose_ * 30 * c_ ** 2, 1.06 + (lift * math.sin(f * 1.45) + curl * .55 * c_ ** 1.7) * loose_))
        L.append(sweep(f'Lock{len(L)}', pts, [w * .55, w * .92, w * 1.06, w * 1.02, w * .80, w * .46, w * .10], [w * th * .6, w * th, w * th * 1.05, w * th, w * th * .8, w * th * .5, w * .10], mat, c - U * .03, 8, 13))
    j = lambda x: rng.uniform(-x, x)
    if man:
        for az in np.linspace(120, 240, 7): lock(az + j(4), 0 + j(4), -44 + j(5), .16, .022, j(14), .18)
        for s in (-1, 1): lock(s * 78, 22, -20, .05, .0135, s * -5, .0); lock(s * 98, 12, -34, .16, .020, s * 6, .22); lock(s * 86, 30, 2, .32, .022, s * 10, .35)
        for az in np.linspace(66, 294, 11): lock(az + j(6), 30 + j(4), -16 + j(8), .34 + j(.05), .0255, j(22), .40 + j(.12))
        for az in np.linspace(52, 308, 11): lock(az + j(8), 52 + j(5), 8 + j(8), .42 + j(.06), .0265, j(26), .46 + j(.12))
        for az in np.linspace(24, 336, 10): lock(az + j(12), 78 + j(6), 30 + j(12), .36 + j(.08), .0265, 22 + j(34), .30 + j(.22))
        for az in (20, 92, 160, 232, 305): lock(az, 96, 50 + j(8), .30 + j(.06), .025, 30 + j(34), .26 + j(.16))
        # Fringe: swept to both sides of a loose parting, tips free of the eyes
        for az, d, e1, w, lift, cu in ((-7, -20, 20, .021, .26, .10), (-22, -22, 12, .022, .28, .14), (-39, -18, 8, .021, .30, .20), (-56, -12, 4, .020, .30, .28), (5, 18, 19, .019, .24, .08), (19, 20, 14, .021, .28, .12), (36, 18, 9, .021, .30, .20), (54, 12, 4, .020, .30, .28)): lock(az, 64, e1, lift, w, d, cu)
        lock(-2, 68, 15, .20, .0135, 10, .05)
    else:
        for az in np.linspace(108, 252, 9): lock(az + j(4), 6 + j(3), -54 + j(5), .30, .0245, j(10), .46 + j(.14))
        for az in np.linspace(96, 264, 9): lock(az + j(4), 26, -34 + j(6), .38, .0265, j(12), .62 + j(.16))
        for s in (-1, 1): lock(s * 69, 34, -46, .16, .0155, s * 6, .10); lock(s * 80, 30, -56, .28, .022, s * 6, .46); lock(s * 92, 28, -50, .36, .0245, s * 8, .66); lock(s * 74, 48, -30, .38, .0235, s * 12, .68); lock(s * 64, 52, -4, .36, .0225, s * 12, .42)
        for az in np.linspace(70, 290, 9): lock(az + j(5), 52 + j(3), 0 + j(7), .36, .031, j(14), .34 + j(.1))
        for az in np.linspace(44, 316, 8): lock(az + j(6), 76, 28 + j(6), .30, .032, j(14), .22)
        for az in (95, 180, 265): lock(az, 94, 54, .22, .030, j(18), .12)
        # Fringe: parted on the hero's left, the long side falling over the right brow
        for az, d, e1, w, lift, cu in ((-18, 26, 24, .0235, .22, .04), (-15, 46, 16, .0255, .25, .08), (-13, 64, 8, .0255, .28, .14), (-14, 84, -4, .0235, .30, .26), (-24, -18, 17, .022, .22, .06), (-32, -28, 7, .0225, .25, .12), (-38, -38, -8, .0215, .28, .26)): lock(az, 68, e1, lift, w, d, cu)
    cap = ball('Cap', c - F * .006, 1, 'hero_hair', squash=R * 1.02, seg=28); bm = bmesh.new(); bm.from_mesh(cap.data)
    kill = [v for v in bm.verts if (lambda p: p[1] > .030 + .9 * max(0, p[2] - .045) or p[2] < -.050 - .5 * max(0, -p[1] - .02))(ROT.T @ np.array(v.co) - c)]; bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(cap.data); bm.free(); L.append(cap); return L


def head(who, P, w, rng):
    """Face, eyes, brows and hair, in metres from the head bone."""
    h = P['head'][1]; neck = P['neck'][1]; out = []; side = lambda p: V(-p[0], p[1], p[2]); g = w['nose']; ex, er, ey = w['eye']; lw, lh = w['lids']; E = V(ex, .0635, .1285)
    def face(p):
        q = p - h; m = q.copy(); m[:, 0] = np.abs(m[:, 0])
        d = smin(.05, ellipsoid(q, (0, -.010, .152), w['skull']), ellipsoid(q, (0, .034, .094), w['low']))
        cx, cy, cz, cr = w['cheek']; d = smin(.03, d, capsule(m, V(cx, cy, cz), V(cx + .012, cy - .045, cz + .006), cr, cr * .8))
        jx, jy, jz, jr = w['jaw']; hx, hy, hz, hr = w['chin']; d = smin(.028, d, capsule(m, V(jx, jy, jz), V(hx, hy, hz), jr, hr)); d = smin(.02, d, ellipsoid(q, (0, hy - .022, hz + .020), (.034, .030, .028)))
        d = smin(.016, d, capsule(m, V(.050, .066, .1465), V(.0, .0835, .1400), .0115, .0095))          # brow
        for s in (-1, 1): d = smax(.012, d, -ellipsoid(q, (s * ex, .094, .1270), (.0215, .016, .0125)))       # sockets
        d = smin(.009, d, np.linalg.norm((m - E) / V(1.06, 1, .92), axis=1) - er - .0030)                     # lids
        a = (m[:, 0] - ex) / lw; z = m[:, 2] - E[2] + .0015 - .0018 * a; opening = np.maximum(np.abs(z) - lh * np.clip(1 - a * a, 0, 1) ** .62 * (1 - .22 * (z < 0)), .040 - m[:, 1]); opening = np.maximum(opening, np.abs(a) * lw - lw)
        d = smin(.011, d, capsule(q, V(0, .0845, .1330), V(0, .1060, .0935), g[0], g[1])); d = smin(.006, d, np.linalg.norm(m - V(g[1] * .82, .0945, .0870), axis=1) - g[2])
        d = smax(.0025, d, -ellipsoid(m, (.0060, .1010, .0785), (.0036, .0060, .0040)))
        d = smin(.012, d, ellipsoid(q, (0, .0780, .0620), (.026, .0165, .0190)))                               # around the mouth
        mw, up, lo = w['lips']; y = .0925 - 7.5 * q[:, 0] ** 2
        d = smax(.003, d, -(np.maximum(np.hypot(q[:, 1] - y - .0035, q[:, 2] - .0605 + 4.6 * q[:, 0] ** 2) - .0030, np.abs(q[:, 0]) - mw)))
        d = smax(.002, d, -opening)
        k = w['ears']; d = smin(.007, d, np.maximum(ellipsoid(m, (.0805 - (1 - k) * .01, -.012, .112), (.0095, .0190 * k, .0290 * k)), -ellipsoid(m, (.0905 - (1 - k) * .01, -.008, .115), (.0070, .0110 * k, .0180 * k))))
        d = smin(.022, d, capsule(p, neck - U * .05 - F * .004, h + V(0, -.016, .075), w['neck'] + .004, w['neck'])); return d
    o = sdf_mesh('Face', face, h + V(-.105, -.13, -.20), h + V(.105, .135, .275), 'hero_skin', .0038); out.append((lighten(o, .34), ['head', 'neck']))
    for s in (-1, 1):
        e = h + V(s * ex, E[1], E[2]); look = unit(V(-s * .03, 1, -.02)); out.append((ball('White', e, er, 'eyewhite', seg=20), ['head']))
        disc = lambda n, r, y, m: out.append((lathe(n, [(.0004, -.004), (r, -.004), (r, 0), (r * .8, .0008), (.0004, .0012)], e + look * y, look, m, 16), ['head']))
        disc('Iris', .0098, math.sqrt(er ** 2 - .0098 ** 2) + .0004, 'hero_iris'); disc('Pupil', .0052, er + .0000, 'pupil')
        out.append((ball('Glint', e + look * (er + .0008) + V(.0035, 0, .0040), .0017, 'eyewhite', seg=8), ['head']))
        A = np.linspace(-1, 1, 7); rim = [e + V(a * lw * s, 0, lh * (1 - a * a) ** .62 - .0015 + .0018 * a) for a in A]; rim = [e + (lambda v: V(v[0], math.sqrt(max((er + .0036) ** 2 - v[0] ** 2 - v[2] ** 2, 1e-6)), v[2]))(r - e) for r in rim]
        out.append((sweep('Lash', rim, [.0012, .0026, .0030, .0034, .0016], [.0012, .0022, .0026, .0030, .0014], 'hero_lash', h + V(0, -.05, .12), 6, 10), ['head']))
        b0, b1 = w['brow']; out.append((sweep('Brow', [h + V(s * x, y, z) for x, y, z in w['brows']], [b0 * .8, b0, b0 * .95, b0 * .7, b1 * .5], [.0035, .0042, .0040, .0034, .0015], 'hero_hair', h + V(0, -.02, .15), 8, 8), ['head']))
    mw, up, lo = w['lips']; lip = lambda n, z, r, k: out.append((sweep(n, [h + V(x * mw * .86, .0922 - 9.5 * (x * mw) ** 2, z - k * (1 - abs(x)) * .0008 - 4.6 * (x * mw) ** 2) for x in (-1, -.5, 0, .5, 1)], [.0004, r * .8, r, r * .8, .0004], [.0004, .0032, .0044, .0032, .0004], 'hero_lip', h + V(0, 0, .06), 8, 12), ['head']))
    lip('Upper', .0605 + up * .80, up * .80, -1); lip('Lower', .0605 - lo * .80, lo * .78, 1); out.append((sweep('Line', [h + V(x * mw * .92, .0958 - 9.5 * (x * mw) ** 2, .0605 - 4.6 * (x * mw) ** 2) for x in (-1, -.5, 0, .5, 1)], [.0004, .0011, .0013, .0011, .0004], [.0004, .0012, .0014, .0012, .0004], 'mouth', h + V(0, 0, .06), 6, 12), ['head']))
    out += [(o, ['head']) for o in hair(who, h + V(0, -.012, .152), rng)]; return out


def model(rig, arm, P, who, split=False):
    """Builds one hero on the given skeleton and returns the joined mesh. split: a dict of meshes instead, for armour (armour.py):
    what a torso piece takes away (braces, tails, pouches), a leg piece (trousers, boots) or a helmet (hair), and what it puts there (tails_out, tucked, hair_flat)."""
    w = WHO[who]; rng = random.Random(11 if who == 'man' else 23); objs = []; o = lambda b: P[b][1]; tip = lambda b, k=1.0: P[b][1] + P[b][0][:, 1] * P[b][2] * k; torso = ['pelvis', 'spine', 'chest', 'neck', 'clavicle.L', 'clavicle.R']
    def add(ob, bones): supple(ob, arm, P, bones) if len(bones) > 1 else rigid(ob, arm, bones[0]); objs.append(ob); return ob
    zs, ws, ds = (np.array(k) for k in zip(*w['torso']))
    # ---- Trousers: wide, gathered over the boots
    LEG = [(.20, .050, .050), (.235, .058, .060), (.262, .078, .080), (.30, .097, .098), (.36, .104, .105), (.42, .099, .101), (.475, .091, .098), (.54, .096, .103), (.64, .101, .108), (.74, .101, .113), (.82, .092, .112), (.90, .074, .100), (.98, .050, .070)]
    lz, LX, LY = (np.array(k) for k in zip(*LEG)); H = w['hips']; TUCK = ((.235, .262, .30, .36, .42, .475), (.95, .74, .64, .66, .76, 1.0))
    FOLDS = [(.30, .6, .6, 2.0, -.016, .014, .012), (.335, 2.9, .3, 1.9, .018, .015, .013), (.375, .9, .3, 1.5, .026, .016, .014), (.415, -1.6, .2, 1.7, -.022, .016, .013), (.455, 1.9, 0, 1.3, -.030, .016, .012), (.500, .1, 0, 1.2, .034, .018, .012), (.545, -2.4, 0, 1.5, .030, .017, .012), (.60, 2.6, 0, 1.1, -.040, .020, .009), (.69, .9, 0, .9, .050, .022, .008), (.76, -.9, 0, 1.0, -.06, .024, .008), (.82, 2.2, 0, 1.0, .05, .024, .007)]
    def leg(p, s, tuck=False):
        k = -1 if s == 'L' else 1; z = p[:, 2]; lx, ly = (LX, LY) if not tuck else (np.interp(lz, TUCK[0], TUCK[1]) * LX, np.interp(lz, TUCK[0], TUCK[1]) * LY); hp, kn, an = o(f'thigh.{s}'), o(f'shin.{s}'), o(f'foot.{s}'); cz = [an[2], kn[2], hp[2]]; cx = np.interp(z, cz, [an[0], kn[0], hp[0]]) + k * .010; cy = np.interp(z, cz, [an[1] - .012, kn[1] - .004, hp[1]])
        x, y = (p[:, 0] - cx) * k, p[:, 1] - cy; a = np.arctan2(x, y); rx_, ry_ = np.interp(z, lz, lx) * H, np.interp(z, lz, ly) * H; r = np.hypot(x / rx_, y / ry_); d = (r - 1) * np.minimum(rx_, ry_)
        for z0, a0, _, wd, tl, sz, dp in FOLDS[4 * tuck:]: d = d + crease(a, z, a0 * k + (.4 if k < 0 else 0), z0 + (.012 if k < 0 else 0), wd, tl, sz, dp)
        return np.maximum(d, .215 - z)
    def trousers(p, tuck=False):
        d = ellipsoid(p, o('pelvis') + U * .01, (.148, .112, .13))
        return np.maximum(smin(.035, d, leg(p, 'L', tuck), leg(p, 'R', tuck)), p[:, 2] - 1.0)
    for tuck in (False, True)[:1 + split]: add(lighten(sdf_mesh('Tucked' if tuck else 'Trousers', lambda p: trousers(p, tuck), (-.30, -.26, .19), (.30, .26, 1.03), 'hero_canvas', .0078), .22), ['pelvis', 'thigh.L', 'shin.L', 'thigh.R', 'shin.R'])
    def shell(field, p, at, R, half, lift, deep=.02):
        """A plate of cloth or leather lying on a surface: the part of its skin inside a turned box."""
        q = (p - at) @ R; e = np.maximum(np.abs(q[:, 0]) - half[0], np.abs(q[:, 2]) - half[1]); d = field(p); return smax(.003, np.maximum(d - lift, -d - deep), np.maximum(e, -q[:, 1] - .09))
    def onto(field, a, b):
        """Where a ray from a to b meets a surface."""
        t = np.linspace(0, 1, 240)[:, None]; pts = a + (b - a) * t; d = field(pts); i = int(np.argmax(d < 0)); return pts[i]
    def patch(s, z, x, tilt, size):
        k = -1 if s == 'L' else 1; f = lambda p: leg(p, s); R = ry(rad(tilt)); R = rz(rad(-k * 12)) @ R; c = o(f'thigh.{s}') * V(1, 1, 0) + V(x * k, 0, z); at = onto(f, c + F * .3, c - F * .1)
        add(lighten(sdf_mesh(f'Patch{s}', lambda p: shell(f, p, at, R, size, .0065), at - .10, at + .10, 'hero_patch', .005), .5), [f'thigh.{s}', f'shin.{s}'])
        for a in (-1, 1):
            for b in (-1, 1): q = at + R @ V(a * (size[0] - .010), 0, b * (size[1] - .010)); add(ball('Rivet', onto(f, q + F * .2, q - F * .1) + R[:, 1] * .007, .0052, 'steel_rust', (1, .7, 1), seg=8), [f'thigh.{s}'])
    patch('R', .700, .030, 8, (.040, .062)); patch('L', .610, .038, -7, (.038, .062))
    # ---- Coat
    sx, r0, r1, r2 = w['shoulder']
    def sleeve(p, s):
        k = -1 if s == 'L' else 1; A, B, C = o(f'upperarm.{s}') - X * k * sx, o(f'forearm.{s}'), tip(f'forearm.{s}', .80); d = smin(.03, capsule(p, A, B, r0, r1), capsule(p, B, C, r1 * 1.04, r2))
        for base, end, sh in ((A, B, ((.35, .4, 1.3, .03, .010), (.62, 2.6, 1.2, -.05, .012), (.86, 1.2, 1.6, .05, .013))), (B, C, ((.10, -1.9, 1.6, -.05, .012), (.34, 2.2, 1.3, .06, .009), (.66, .2, 1.2, -.05, .008)))):
            ax = unit(end - base); n1 = unit(np.cross(ax, F)); n2 = np.cross(ax, n1); q = p - base; t = q @ ax; a = np.arctan2(q @ n1, q @ n2); L = np.linalg.norm(end - base); inside = (t > -.02) & (t < L + .02)
            for f, a0, wd, tl, dp in sh: d = d + np.where(inside, crease(a * k, t, a0, f * L, wd, tl, .015, dp), 0)
        return d
    def trunk(p):
        z = p[:, 2]; a, b = np.interp(z, zs, ws), np.interp(z, zs, ds); r = (np.abs(p[:, 0] / a) ** 2.3 + np.abs(p[:, 1] / b) ** 2.3) ** (1 / 2.3); d = (r - 1) * np.minimum(a, b) * .96; d = np.maximum(d, z - 1.455)
        ang = np.arctan2(p[:, 0], p[:, 1])
        for a0, z0, wd, tl, sz, dp in ((1.1, 1.085, .9, .03, .016, .008), (-1.2, 1.095, .9, -.03, .016, .008), (2.3, 1.11, .8, -.04, .018, .008), (-2.2, 1.10, .9, .04, .018, .008), (1.5, .955, .7, .02, .020, .007), (-1.5, .945, .7, -.02, .020, .007)): d = d + crease(ang, z, a0, z0, wd, tl, sz, dp)
        if w['bust']:
            for s in (-1, 1): d = smin(.045, d, ellipsoid(p, (s * .058, .066, 1.222), (.062, .060, .062)))
        for s in (-1, 1): d = smin(.05, d, capsule(p, V(s * .03, -.012, 1.415), V(s * (.158 - sx), -.004, 1.352), w['trap'], w['trap'] * .9))
        return d
    def coat(p):
        d = trunk(p); z = p[:, 2]; x = p[:, 0]
        for s in 'LR': d = smin(.035, d, sleeve(p, s))
        for s, k in (('L', -1), ('R', 1)):          # the seam around each shoulder
            A = o(f'upperarm.{s}'); n = unit(V(k * .95, 0, -.25)); t = (p - A - n * .012) @ n; near = np.linalg.norm(p - A, axis=1) < .13; d = d + np.where(near, .0045 * np.exp(-(t / .0055) ** 2), 0)
        front = p[:, 1] > .02; d = d + np.where(front & (z < 1.40), .006 * np.exp(-((x - .002) / .0055) ** 2), 0)
        low = z < 1.0; inner = (np.hypot(x / (np.interp(z, zs, ws) - .017), p[:, 1] / (np.interp(z, zs, ds) - .017)) - 1) * .1; d = np.where(z < .96, np.maximum(d, -inner), d)
        slit = np.abs(x) - np.clip((.975 - z) * .085, -.01, .03); d = np.where(low, smax(.004, d, -slit), d); d = d + np.where(low, .003 * np.exp(-((z - .858) / .005) ** 2), 0)
        return np.maximum(d, .830 - z + .008 * np.cos(x * 22))
    def swing(ob):          # the skirt goes half the way with the legs
        gs = {n: ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n) for n in ('thigh.L', 'thigh.R', 'pelvis')}
        for v in ob.data.vertices:
            p = ROT.T @ np.array(v.co); k = np.clip((.985 - p[2]) / .15, 0, 1) * .55
            if k > 0 and abs(p[0]) < .27 and p[2] < .985 and np.hypot(p[0], p[1]) < .27:
                for g in v.groups: g.weight *= 1 - k
                right = np.clip(.5 + p[0] / .10, 0, 1); gs['thigh.R'].add([v.index], k * right, 'ADD'); gs['thigh.L'].add([v.index], k * (1 - right), 'ADD')
    c = add(lighten(sdf_mesh('Coat', coat, (-.64, -.24, .81), (.64, .25, 1.47), 'hero_coat', .0078), .24), torso + [f'{b}.{s}' for s in 'LR' for b in ('upperarm', 'forearm')]); swing(c)
    for s in 'LR':
        A, ax = o(f'forearm.{s}'), P[f'forearm.{s}'][0][:, 1]; r = r2 + .007
        add(lathe(f'Cuff{s}', [(r * .90, 0), (r * 1.06, .003), (r * 1.10, .010), (r * 1.10, .050), (r * 1.04, .057), (r * .84, .058)], A + ax * .158, ax, 'hero_coat', 24), [f'forearm.{s}'])
    # ---- Belt, buckle, two pouches
    bz = 1.032; L = P['pelvis'][1]
    def belt(p): d = trunk(p); return smax(.004, np.maximum(d - .0125, -d - .012), np.abs(p[:, 2] - bz - .004 * np.sin(p[:, 0] * 9)) - .0215)
    add(lighten(sdf_mesh('Belt', belt, (-.20, -.17, .99), (.20, .17, 1.075), 'hero_strap', .006), .25), ['pelvis', 'spine'])
    def frame_(name, at, R, a, b, r, mat='hero_metal'):
        return join([box('e', size, at + R @ V(x, 0, z), mat, R, .004, seg=2) for size, x, z in (((2 * a + r, r * .8, r), 0, b), ((2 * a + r, r * .8, r), 0, -b), ((r, r * .8, 2 * b), a, 0), ((r, r * .8, 2 * b), -a, 0), ((r * .7, r * .6, 2 * b), a * .25, 0))], name)
    fy = onto(trunk, V(0, .3, bz), V(0, 0, bz)); add(frame_('Buckle', fy + F * .016, np.eye(3), .027, .024, .010), ['pelvis', 'spine'])
    for s in (-1, 1):
        d = unit(V(s * .80, .60, 0)); R = np.column_stack([np.cross(d, U), d, U]); R = R @ ry(rad(s * -5)); at = onto(trunk, V(0, 0, .955) + d * .35, V(0, 0, .955)) + d * .030; B = []
        B.append(box('Pouch', (.108, .062, .118), at - U * .014, 'hero_leather', R, .016, taper=1.12)); B.append(box('Lid', (.118, .074, .050), at + U * .036 + d * .002, 'hero_leather', R, .014)); B.append(box('Lip', (.100, .012, .030), at + U * .006 + d * .036, 'hero_leather', R, .005, taper=.7)); B.append(ball('Stud', at - U * .002 + d * .043, .0075, 'hero_metal', (1, 1, 1), seg=10)); B.append(box('Loop', (.040, .020, .070), at + U * .070 - d * .022, 'hero_strap', R, .006))
        for b in B: add(b, ['pelvis'])
    # ---- Crossed braces
    wx = .112 - sx * .6; hx = np.interp(1.05, zs, ws) * .80
    def brace(p, k, lift):
        a, b = V(k * wx, 0, 1.385), V(-k * hx, 0, 1.045); ax = unit(b - a); n = V(ax[2], 0, -ax[0]); d = coatless(p); return smax(.004, np.maximum(d - lift, -d - .012), np.maximum(np.abs((p - a) @ n) - .0195, 1.046 - p[:, 2]))
    def coatless(p):
        d = trunk(p)
        for s in 'LR': d = smin(.035, d, sleeve(p, s))
        return d
    for k, lift in ((1, .0085), (-1, .0135)):
        add(lighten(sdf_mesh('Brace', lambda p: brace(p, k, lift), (-.21, -.18, 1.03), (.21, .19, 1.46), 'hero_strap', .0062), .25), ['spine', 'chest', 'clavicle.L', 'clavicle.R'])
        a, b = V(k * wx, 0, 1.385), V(-k * hx, 0, 1.045); ax = unit(b - a); at = a + ax * .085; f = lambda p: coatless(p); q = onto(f, at + F * .3, at); e = 1e-3; nrm = unit(np.array([(f((q + V(*(e * (i == j) for j in range(3))))[None]) - f(q[None]))[0] for i in range(3)])); z_ = unit(ax - nrm * (ax @ nrm)); R = np.column_stack([np.cross(nrm, z_), nrm, z_])
        add(frame_('Clasp', q + nrm * (lift + .004), R, .0265, .0265, .010), ['chest'])
    # ---- Scarf: two turns around the neck, two ends down the back over the right shoulder blade
    n0 = o('neck'); slim = .94 if who == 'woman' else 1
    def scarf(p):
        q = p - n0; a = np.arctan2(q[:, 0], q[:, 1]); out = 9
        for rx1, ry1, z1, dip, hh, tt, ph in ((.088, .088, .062, .012, .034, .024, 0), (.128, .112, .014, .046, .036, .029, 1.3)):
            rr = np.hypot(q[:, 0] / (rx1 * slim), (q[:, 1] - .004) / (ry1 * slim)) * (rx1 + ry1) / 2 * slim; r = rr - (rx1 + ry1) / 2 * slim; front = np.exp(-(a / .95) ** 2); z = q[:, 2] - z1 + dip * front - .010 * np.exp(-((np.abs(a) - 2.3) / .8) ** 2) * (ph > 0) - .006 * np.sin(a * 2 + ph)
            z = z - r * .25; fold = .0042 * np.sin(z * 150 + 3.2 * np.sin(a * 1.5 + ph) + ph) + .0014 * np.sin(a * 9 + z * 60); d = (((np.abs(r) / tt) ** 2.6 + (np.abs(z) / hh) ** 2.6) ** (1 / 2.6) - 1) * tt + fold; out = smin(.006, out, d)
        return out
    add(lighten(sdf_mesh('Scarf', scarf, (-.19, -.18, 1.31), (.19, .19, 1.53), 'hero_scarf', .0056), .26), ['neck', 'chest'])
    T = [o('tail1') + V(-.006, .004, .045)] + [o(f'tail{i}') - F * .016 for i in (1, 2, 3, 4)] + [tip('tail4') - F * .012]
    for side_, wid, end, seed in ((-.024, .030, .86, 4), (.032, .038, 1.14, 9)):
        r = random.Random(seed); teeth = [r.uniform(0, .05) * (i % 2) + r.uniform(0, .02) for i in range(12)]; C = np.array(T) + V(side_ + .034, -.010 if side_ > 0 else -.002, 0); L_ = np.cumsum([0] + [np.linalg.norm(C[i + 1] - C[i]) for i in range(5)])
        if end > 1: C = np.vstack([C, C[-1] + (C[-1] - C[-2]) * .9]); L_ = np.append(L_, L_[-1] + np.linalg.norm(C[-1] - C[-2]))
        def strip(p, out=0, C=C, L_=L_, wid=wid, end=end, teeth=teeth):
            z = p[:, 2]; s = np.interp(-z, -C[:, 2], L_); cx, cy = np.interp(-z, -C[:, 2], C[:, 0]), np.interp(-z, -C[:, 2], C[:, 1]) - out * np.interp(z, (.95, 1.13, 1.33, 1.41), (.6, 1, 1, 0)); x = p[:, 0] - cx - .004 * np.sin(s * 22); wd = wid * (.72 + .5 * np.clip(s / .3, 0, 1)); y = p[:, 1] - cy - .010 * np.sin(s * 19 + x * 30) - .006 * np.cos(x / wid * 2.4)
            stop = L_[5] * end - np.interp(x / wd, np.linspace(-1, 1, 12), teeth); return np.maximum(np.maximum(np.abs(x) - wd, np.abs(y) - .0062), s - stop)
        for out in (0, .045)[:1 + split]: add(lighten(sdf_mesh('Outtail' if out else 'Tail', lambda p: strip(p, out), (-.05, -.40 if out else -.36, .80), (.24, -.02, 1.46), 'hero_scarf', .0062), .30), ['tail1', 'tail2', 'tail3', 'tail4'])
    # ---- Gloves closed around a grip, boots
    S = rig.solve(rig.stance); W = S['weapon'][0][:, 1]
    for s, k in (('L', -1), ('R', 1)):
        R, hnd, _ = P[f'hand.{s}']; a = R[:, 1]; g = R @ (S[f'hand.{s}'][0].T @ W); g = unit(g - a * (g @ a)); b = np.cross(a, g) * k; c0 = hnd + a * .066; Q = lambda i, j, l: c0 + a * i + g * j + b * l; B = np.column_stack([a, g, b]); sz = 1 if who == 'man' else .92
        def glove(p):
            q = (p - c0 - b * .016 + a * .012) @ B; d = ellipsoid(q, (0, 0, 0), V(.050, .047, .023) * sz); d = smin(.018, d, capsule(p, hnd - a * .070, hnd + a * .035, .046 * sz, .033 * sz))
            for i, (j, r, L1) in enumerate(((.033, .0125, 1), (.0115, .0132, 1.06), (-.0105, .0128, 1.02), (-.031, .0115, .9))):
                K = [Q(.022, j, .022), Q(.046 * L1, j, .004), Q(.036 * L1, j, -.026), Q(.008, j, -.033)]; f = np.minimum(np.minimum(capsule(p, K[0], K[1], r * 1.08, r), capsule(p, K[1], K[2], r, r * .97)), capsule(p, K[2], K[3], r * .97, r * .85)); d = smin(.0045, d, f)
            K = [Q(-.030, .030, .004), Q(.004, .050, -.016), Q(.032, .040, -.036)]; d = smin(.006, d, np.minimum(capsule(p, K[0], K[1], .0165, .0140), capsule(p, K[1], K[2], .0140, .0110)))
            t = (p - hnd) @ a; return d + .0035 * np.exp(-((t + .004) / .005) ** 2) - .0035 * np.exp(-((t + .060) / .008) ** 2)
        add(lighten(sdf_mesh(f'Glove{s}', glove, hnd - .14, hnd + .18, 'hero_leather', .0052), .30), [f'hand.{s}', f'forearm.{s}'])
        an = o(f'foot.{s}'); Rf = P[f'foot.{s}'][0]; sh = unit(o(f'shin.{s}') - an)
        def boot(p):
            q = (p - an) @ Rf; x, y, z = q.T; d = capsule(p, an + sh * .19, an + sh * .01, .060, .053); d = smin(.035, d, capsule(q, V(0, -.030, -.020), V(0, .060, -.030), .056, .050)); d = smin(.030, d, ellipsoid(q, (0, .112, -.030), (.056, .066, .046)))
            for y0, z0, dp in ((.040, .030, .0035), (.068, .010, .0035), (.020, .055, .003)): t = (y - y0) * .62 + (z - z0) * .78; d = d + dp * np.exp(-(t / .0055) ** 2) * (y > -.02)
            t = np.hypot(y - .112, 0) ; d = d + .004 * np.exp(-((y - .088 + .25 * z) / .005) ** 2) * (z > -.05); return np.maximum(d, -.060 - z)
        add(lighten(sdf_mesh(f'Boot{s}', boot, an - V(.10, .12, .09), an + V(.10, .22, .22), 'hero_leather', .0062), .28), [f'foot.{s}', f'shin.{s}'])
        add(lathe(f'Collar{s}', [(.052, 0), (.066, .003), (.0695, .010), (.0695, .046), (.065, .053), (.050, .054)], an + sh * .150, sh, 'hero_leather', 24), [f'shin.{s}'])
        def sole(p):
            q = (p - an) @ Rf; x, y, z = q.T; hw = np.interp(y, [-.10, -.07, .0, .09, .14, .18], [.040, .052, .050, .060, .055, .020]); e = np.maximum(np.abs(x) - hw, np.maximum(-.092 - y, y - .178)); e = smax(.02, e, np.hypot(x, np.maximum(0, y - .120)) - .060)
            d = np.maximum(e, np.maximum(z + .052, -.0885 - z)); notch = np.maximum(np.abs(((y + .012) / .034 + .5) % 1 - .5) * .034 - .0065, np.maximum(z + .074, .030 - np.abs(x))); return smax(.003, d, -np.maximum(notch, .0 - 1))
        add(lighten(sdf_mesh(f'Sole{s}', sole, an - V(.08, .11, .10), an + V(.08, .20, -.03), 'hero_patch', .0055), .5), [f'foot.{s}'])
    for ob, bones in head(who, P, w, rng): add(ob, bones)
    name = 'Man' if who == 'man' else 'Woman'
    if not split: return join(objs, name)
    for ob in hair(who, P['head'][1] + V(0, -.012, .152), random.Random(7), 1): ob.name = 'Flat'; add(ob, ['head'])
    own = {'Brace': 'braces', 'Clasp': 'braces', 'Trousers': 'trousers', 'Tucked': 'tucked', 'Tail': 'tails', 'Outtail': 'tails_out', 'Lock': 'hair', 'Cap': 'hair', 'Flat': 'hair_flat', **dict.fromkeys(('Pouch', 'Lid', 'Lip', 'Stud', 'Loop'), 'pouches'), **dict.fromkeys(('Boot', 'Collar', 'Sole'), 'boots')}; parts = {}
    for ob in objs: k = ob.name.split('.')[0]; k = k.rstrip('0123456789') if k.startswith('Lock') else k[:-1] if k[:-1] in ('Boot', 'Collar', 'Sole') else k; parts.setdefault(own.get(k, 'body'), []).append(ob)
    return {k: join(v, f'{name}_{k}') for k, v in parts.items()}


def shade(o, strength=5.5, soft_=2):
    """Darkens valleys in the baked light, so folds read from a distance."""
    me = o.data; n = len(me.vertices); co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nr = np.zeros(n * 3); me.vertices.foreach_get('normal', nr); nr = nr.reshape(-1, 3); e = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
    v = co[e[:, 1]] - co[e[:, 0]]; L = np.linalg.norm(v, axis=1) + 1e-6; k = np.zeros(n); c = np.zeros(n)
    for a, s in ((0, 1), (1, -1)): np.add.at(k, e[:, a], s * (v * nr[e[:, a]]).sum(1) / L ** 2 * .006); np.add.at(c, e[:, a], 1)
    k /= np.maximum(c, 1)
    for _ in range(soft_):
        m = np.zeros(n); np.add.at(m, e[:, 0], k[e[:, 1]]); np.add.at(m, e[:, 1], k[e[:, 0]]); k = .5 * k + .5 * m / np.maximum(c, 1)
    dark = np.clip(1 - strength * np.clip(k, 0, 1), .35, 1); at = me.color_attributes['Col']; col = np.zeros(len(at.data) * 4); at.data.foreach_get('color', col); col = col.reshape(-1, 4); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); col[:, :3] *= dark[li][:, None]; at.data.foreach_set('color', col.ravel())


def look(path, arm, rig, P, views, size, show):
    """A dim room with one cold lamp above and a warm one at the side, baked light included."""
    from PIL import Image, ImageDraw
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.resolution_y = size; sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .24, .26, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    for m in bpy.data.materials:
        nt = m.node_tree; bs = nt and nt.nodes.get('Principled BSDF')
        if not bs: continue
        vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value = .38; nt.links.new(vc.outputs[0], mr.inputs[0]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; a = bs.inputs['Base Color']
        if a.links: nt.links.new(a.links[0].from_socket, mx.inputs[6])
        else: mx.inputs[6].default_value = a.default_value
        nt.links.new(mr.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], a)
    def lamp(at, power, col, r=.3): l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'POINT')); l.data.energy = power; l.data.color = col; l.data.shadow_soft_size = r; l.location = ROT @ V(*at); sc.collection.objects.link(l); return l
    rigs = []; cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 85
    SET = {'front': (0, 2, .90, 4.9, .62), 'side': (-90, 2, .90, 4.9, .62), 'back': (180, 2, .90, 4.9, .62), 'three': (28, 6, .90, 4.9, .62), 'head': (0, 2, 1.60, 1.25, .9), 'headside': (-90, 2, 1.60, 1.25, .9), 'headback': (180, 6, 1.60, 1.25, .9), 'headthree': (35, 6, 1.60, 1.25, .9), 'torso': (0, 4, 1.15, 2.1, .9), 'torsoback': (180, 4, 1.15, 2.1, .9), 'legs': (15, 6, .42, 2.3, .8), 'hands': (-60, 10, 1.05, 1.5, .9)}; ims = []
    for v in views:
        b = v.split('@'); az, el, z, dist, asp = SET.get(b[0], (float(b[2]) if len(b) > 2 else 25, 8, .85, 5.2, .9)); set_pose(arm, rig, P, show(b[0], float(b[1])) if len(b) > 1 else LOOK)
        for l in rigs: bpy.data.objects.remove(l)
        d = lambda a, e, r: V(sin(rad(az + a)) * cos(rad(e)), cos(rad(az + a)) * cos(rad(e)), sin(rad(e))) * r + U * 1.1
        rigs = [lamp(d(-35, 45, 3.2), 165, (.80, .93, 1)), lamp(d(75, 15, 3.0), 60, (1, .72, .45)), lamp(d(170, 40, 3.0), 70, (.7, .85, 1))]
        t = ROT @ V(0, 0, z); off = ROT @ (V(sin(rad(az)) * cos(rad(el)), cos(rad(az)) * cos(rad(el)), sin(rad(el))) * dist); cam.location = t + off; cam.rotation_euler = Vector(-off).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x = int(size * asp); sc.render.filepath = f'/tmp/_people{os.getpid()}.png'; bpy.ops.render.render(write_still=True); im = Image.open(f'/tmp/_people{os.getpid()}.png').convert('RGB'); ImageDraw.Draw(im).text((4, 3), v, fill='white'); ims.append(im)
    s = Image.new('RGB', (sum(i.width for i in ims), size)); x = 0
    for i in ims: s.paste(i, (x, 0)); x += i.width
    s.save(path)


if __name__ == '__main__':
    import hero
    LOOK = dict(hero.REST); who = sys.argv[3]; reset(); arm, P = build_armature(hero.rig, hero.REST); o = model(hero.rig, arm, P, who); print('triangles', who, sum(len(p.vertices) - 2 for p in o.data.polygons)); contact([o], .30, 32); shade(o)
    look(sys.argv[2], arm, hero.rig, P, sys.argv[4].split(','), int(sys.argv[5]), lambda n, t: hero.show(next(c for c in hero.CLIPS if c.name == n), t))
