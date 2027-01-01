"""Small things that break: bottles, jars, cups, pots, tins, fruit, crates and kegs, each whole and cut into its pieces beforehand. Also the bolts robots drop.
Run: python props.py exports Props.fbx and Props.json; python props.py out.png shows every kind, whole and in pieces."""
import sys
from hall import *

dice = np.random.default_rng(1951); KINDS = {}
def turned(profile, mat, seg=14, at=(0, 0, 0), density=112, squash=(1, 1), axis=(0, 0, 1)):
    """A turned shape without rounded edges: small things don't need them. A profile that comes back down inside gives a wall with a thickness."""
    F = frame(np.array(axis, float), np.array([1.0, 0, 0]) if abs(axis[0]) < .9 else np.array([0, 1.0, 0])); v, f, n = [], [], len(profile)
    for r, h in profile: v += [F @ np.array([cos(2 * math.pi * i / seg) * r * squash[0], h, sin(2 * math.pi * i / seg) * r * squash[1]]) + np.array(at) for i in range(seg)]
    for j in range(n - 1): f += [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for i in range(seg)]
    return soften(mesh_obj('t', v, f + [tuple(range(seg)), tuple(range((n - 1) * seg, n * seg))], mat, density))
def soften(o, a=38): o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=rad(a)); return o
def round_(r, mat, squash=(1, 1, 1), at=(0, 0, 0), seg=14, density=112): return ball('b', np.array(at) + [0, 0, r * squash[2]], r, mat, squash, density, seg)
def plank(size, at, mat='crate_wood', yaw=0, pitch=0, roll=0): return place(box('p', size, (0, 0, 0), mat, bev=.006, density=96, seg=1), at, yaw, pitch, roll)

def clone(o): n = o.copy(); n.data = o.data.copy(); return n
def cut(o, seeds, i, inner):
    """What belongs to seed i: everything nearer to it than to any other seed, closed where it was cut."""
    bm = bmesh.new(); bm.from_mesh(o.data); k = len(o.data.materials) if inner and inner not in [m.name for m in o.data.materials] else ([m.name for m in o.data.materials].index(inner) if inner else 0)
    for j, s in enumerate(seeds):
        if j == i: continue
        a, b = Vector(ROT @ seeds[i]), Vector(ROT @ s); g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(a + b) / 2, plane_no=(b - a).normalized(), clear_outer=True)
        edge = [e for e in g['geom_cut'] if isinstance(e, bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
        if edge:
            for q in bmesh.ops.triangle_fill(bm, use_beauty=True, edges=edge, normal=(b - a).normalized())['geom']:
                if isinstance(q, bmesh.types.BMFace): q.material_index = k; q.smooth = False
        if not bm.faces: break
    if len(bm.faces) < 4: bm.free(); return None
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('bit'); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in o.data.materials]
    if inner and k == len(o.data.materials): me.materials.append(material(inner))
    n = bpy.data.objects.new('bit', me); box_uv(me, 112); me.set_sharp_from_angle(angle=rad(38)); return n
def shatter(objs, n, lo, hi, inner=None, pull=1.0):
    """Cells around points scattered over the shape. pull below 1 moves them to its middle, for bigger slabs."""
    lo, hi = np.array(lo, float), np.array(hi, float); mid = (lo + hi) / 2; seeds = [mid + (dice.uniform(lo, hi) - mid) * pull for _ in range(n)]; out = []
    for i in range(n):
        got = [c for c in (cut(o, seeds, i, inner) for o in objs) if c]
        if got: out.append(got)
    return out

def kind(name, stuff, radius, tall, objs, bits): KINDS[name] = dict(stuff=stuff, radius=radius, tall=tall, objs=objs, bits=bits)
def shell(name, stuff, profile, mat, n, wall=.006, extra=(), seg=14, foot=.008):
    """A vessel: the outside goes up, the inside comes back down."""
    r = max(p[0] for p in profile); h = profile[-1][1]; inside = [(max(a - wall, .004), b) for a, b in reversed(profile) if b > foot * 2] + [(max(profile[0][0] - wall, .004), foot)]; o = [turned(list(profile) + inside, mat, seg)] + list(extra); kind(name, stuff, r, h, o, shatter(o, n, (-r, -r, 0), (r, r, h)))
def fruit(name, r, squash, mat, inner, n, extra=(), top=None): o = [round_(r, mat, squash)] + list(extra); kind(name, 'fruit', r * max(squash[:2]), top or 2 * r * squash[2], o, shatter(o, n, (-r * squash[0], -r * squash[1], 0), (r * squash[0], r * squash[1], 2 * r * squash[2]), inner, .8))
def dented(objs, r, h):
    """The same thing after a wrench has met it."""
    out = [clone(o) for o in objs]; d = np.array([.94, .34, 0])
    for o in out:
        for v in o.data.vertices: p = ROT.T @ np.array(v.co); k = max(0, p @ d / r) * math.exp(-((p[2] - h * .55) / (h * .32)) ** 2); p = p - d * k * r * .62; p[0] += .10 * (p[2] - h / 2); v.co = Vector(ROT @ p)
        o.data.update(); soften(o, 30)
    return [out]

def make():
    label = lambda r, a, b: turned([(r, a), (r, b)], 'label', 14)
    shell('bottle', 'glass', [(.034, 0), (.040, .006), (.040, .170), (.034, .200), (.016, .232), (.014, .285), (.018, .288), (.018, .300)], 'glass_green', 8, .005, [label(.0412, .050, .125)])
    shell('amber', 'glass', [(.036, 0), (.042, .006), (.042, .120), (.036, .145), (.017, .165), (.016, .200), (.020, .203), (.020, .216)], 'glass_amber', 7, .005, [label(.0432, .035, .090)])
    shell('flask', 'glass', [(.070, 0), (.078, .012), (.072, .040), (.024, .145), (.022, .195), (.029, .203)], 'glass_aqua', 8, .005)
    jar = [(.052, 0), (.066, .010), (.068, .140), (.056, .168), (.050, .178), (.050, .190)]; o = [turned(jar + [(.044, .190), (.044, .172), (.060, .135), (.058, .010)], 'glass_aqua'), turned([(.054, .012), (.058, .020), (.059, .120), (.050, .128)], 'preserve'), turned([(.055, .182), (.056, .186), (.056, .210), (.050, .214)], 'patina')]; kind('jar', 'glass', .068, .214, o, shatter(o, 8, (-.068, -.068, 0), (.068, .068, .2), 'preserve'))
    sun = [(.050, 0), (.050, .008), (.010, .020), (.010, .090), (.040, .130), (.062, .215), (.056, .215), (.034, .135), (.006, .110)]; o = [turned(sun, 'glass_aqua'), round_(.052, 'plaster_rose', at=(0, 0, .175), seg=12)]; kind('sundae', 'glass', .062, .28, o, shatter(o, 6, (-.06, -.06, 0), (.06, .06, .28)))
    shell('cup', 'clay', [(.026, 0), (.040, .008), (.048, .088)], 'eyewhite', 5, .006); H = [turned([(.011, -.004), (.011, .004)], 'eyewhite', 8, axis=(0, 1, 0))] and []
    shell('plate', 'clay', [(.060, 0), (.075, .004), (.120, .020)], 'eyewhite', 5, .006, foot=.002)
    shell('vase', 'clay', [(.060, 0), (.070, .010), (.125, .150), (.120, .235), (.060, .330), (.050, .380), (.078, .420)], 'plaster_sea', 10, .012, seg=18)
    shell('pot', 'clay', [(.150, 0), (.165, .012), (.225, .330), (.250, .335), (.252, .400), (.236, .404)], 'terracotta', 11, .022, [turned([(.19, .30), (.20, .345), (.05, .365), (.001, .368)], 'moss', 18)], seg=20, foot=.03)
    for n, p, m, ex in (('tin', [(.074, 0), (.080, .004), (.080, .194), (.074, .200)], 'rust', lambda: [label(.0815, .035, .165)]), ('bucket', [(.110, 0), (.150, .260), (.165, .260), (.160, .280), (.145, .270), (.105, .020), (.001, .020)], 'steel_rust', lambda: []), ('teapot', [(.060, 0), (.100, .020), (.115, .100), (.080, .170), (.030, .186), (.014, .190), (.020, .212), (.001, .222)], 'enamel_small', lambda: [rod('sp', (.09, 0, .07), (.175, 0, .155), .016, 'enamel_small', .010, 8), rod('h1', (-.09, 0, .15), (-.160, 0, .135), .009, 'patina', seg=6), rod('h2', (-.160, 0, .137), (-.10, 0, .05), .009, 'patina', seg=6)]), ('toy', [(.070, 0), (.090, .020), (.080, .160), (.050, .190), (.065, .240), (.060, .320), (.080, .340), (.020, .400)], 'plaster_rose', lambda: [turned([(.085, .085), (.0875, .09), (.0865, .115), (.084, .12)], 'patina')])):
        o = [turned(p, m, 16)] + ex(); r, h = max(a for a, _ in p), max(b for _, b in p); kind(n, 'tin', r, h, o, dented(o, r, h))
    fruit('orange', .043, (1, 1, .95), 'peel_orange', 'pulp_orange', 5); fruit('mango', .050, (1.0, .82, 1.28), 'peel_mango', 'pulp_orange', 5); fruit('papaya', .068, (1, 1, 1.75), 'peel_papaya', 'pulp_red', 6); fruit('melon', .130, (1.18, 1, .95), 'peel_melon', 'pulp_red', 9); fruit('coconut', .068, (1, 1, 1.12), 'coco', 'pulp_pale', 6)
    leaves = []
    for i in range(7):
        a = i * 51.4; o_, n_ = np.array([sin(rad(a)), cos(rad(a)), 0]), np.array([cos(rad(a)), -sin(rad(a)), 0]); v = []
        for k in range(5): u = k / 4; c = np.array([0, 0, .205]) + o_ * (.018 + .085 * u * u * (1 + .3 * (i % 2))) + Ua * (.16 - .03 * (i % 2)) * (u - .25 * u * u); w = .019 * (1 - u) ** .7 + .001; v += [c - n_ * w, c + o_ * .006, c + n_ * w, c - o_ * .004]
        leaves.append(soften(mesh_obj('l', v, [(k * 4 + q, k * 4 + (q + 1) % 4, k * 4 + 4 + (q + 1) % 4, k * 4 + 4 + q) for k in range(4) for q in range(4)] + [(0, 1, 2, 3), (16, 17, 18, 19)], 'moss', 112)))
    fruit('pineapple', .072, (1, 1, 1.55), 'peel_pine', 'pulp_orange', 7, leaves, .34)
    arcs_ = []
    for a in (-34, 0, 34):          # three bananas that still hang together
        pts = [np.array([sin(rad(a)) * .5 * (.10 * math.sin(u * 2.4)) + sin(rad(a)) * .06 * u, -.055 + .17 * u, .022 + .055 * math.sin(u * math.pi) * (1 if a == 0 else .7)]) for u in np.linspace(0, 1, 7)]; arcs_.append([turned([((.020, .020, .020, .020, .016, .010)[i], 0), ((.020, .020, .020, .016, .010, .006)[i], np.linalg.norm(q - p))], 'peel_banana', 8, p, axis=q - p) for i, (p, q) in enumerate(zip(pts, pts[1:]))])
    kind('banana', 'fruit', .09, .08, [x for b in arcs_ for x in b], [b[:3] for b in arcs_] + [b[3:] for b in arcs_])
    # slatted crate: two ends of boards on battens, three slats a side, a floor
    W, D, Hh, t = .62, .44, .34, .018; o = []
    for s in (-1, 1):
        for i in range(3): o.append([plank((W, t, .092), (0, s * (D / 2 - t / 2), .058 + .112 * i))]); o.append([plank((t, D - 2 * t, .092), (s * (W / 2 - t * 1.5), 0, .058 + .112 * i))])
        for q in (-1, 1): o.append([plank((.040, .040, Hh), (s * (W / 2 - .045), q * (D / 2 - .040), Hh / 2))])
    for i in range(4): o.append([plank((W - .05, .094, t), (0, -.158 + .105 * i, .014))])
    long_ = [c for g in o[:1] + o[2:3] + o[4:5] for c in g]; bits = []
    for g in o: bits += shatter(g, 2, *bounds(g), pull=.7) if dice.random() < .45 else [g]
    kind('box', 'wood', .34, Hh, [c for g in o for c in g], bits)
    # keg: twelve staves, three hoops, two lids
    R, Hk, n = .235, .66, 12; staves = []
    for i in range(n):
        v, f = [], []; rows = 6; a0, a1 = 360 * i / n + .7, 360 * (i + 1) / n - .7
        for j in range(rows + 1):
            z = Hk * j / rows; r = R + .038 * math.sin(math.pi * j / rows)
            for a, q in ((a0, r), ((a0 + a1) / 2, r * 1.008), (a1, r), (a1, r - .022), (a0, r - .022)): v.append([sin(rad(a)) * q, cos(rad(a)) * q, z])
        for j in range(rows): f += [(j * 5 + k, j * 5 + (k + 1) % 5, (j + 1) * 5 + (k + 1) % 5, (j + 1) * 5 + k) for k in range(5)]
        f += [tuple(range(5)), tuple(range(rows * 5, rows * 5 + 5))]; staves.append([soften(mesh_obj('st', v, f, 'crate_wood', 96))])
    hoops = [[turned([(R + .004 + g, z - .018), (R + .012 + g, z - .016), (R + .012 + g, z + .016), (R + .004 + g, z + .018)] + [(R - .004 + g, z + .018), (R - .004 + g, z - .018)], 'rust', 20)] for z, g in ((.10, .019), (.33, .038), (.56, .019))]; lids = [[turned([(R - .012, z), (R - .012, z + .02)], 'crate_wood', 20, density=96)] for z in (.03, Hk - .05)]
    bits = []
    for g in staves: bits += shatter(g, 2, *bounds(g), pull=.6) if dice.random() < .35 else [g]
    for g in hoops: bits.append([bend(clone(g[0]))])
    for g in lids: bits += shatter(g, 3, *bounds(g), pull=.8)
    kind('keg', 'wood', .28, Hk, [c for g in staves + hoops + lids for c in g], bits)
    # a low tray, for what should be seen
    W, D, Hh, t = .62, .46, .12, .016; o = [[plank((W, t, .10), (0, s * (D / 2 - t / 2), .060))] for s in (-1, 1)] + [[plank((t, D - 2 * t, .10), (s * (W / 2 - t * 1.5), 0, .060))] for s in (-1, 1)] + [[plank((.036, .036, Hh), (s * (W / 2 - .042), q * (D / 2 - .036), Hh / 2))] for s in (-1, 1) for q in (-1, 1)] + [[plank((W - .05, .100, t), (0, -.165 + .110 * i, .014))] for i in range(4)]
    bits = []
    for g in o: bits += shatter(g, 2, *bounds(g), pull=.7) if dice.random() < .5 else [g]
    kind('tray', 'wood', .34, Hh, [c for g in o for c in g], bits)
    # the small bolt every robot is held together with
    head = turned([(.026, .040), (.030, .044), (.030, .060), (.026, .064)], 'brass', 6, density=96); shaft = turned([(.011, 0), (.014, .004), (.014, .042)], 'brass', 8, density=96); kind('bolt', 'bolt', .03, .064, [head, shaft], [])

def bounds(g): p = np.array([ROT.T @ np.array(o.matrix_world @ v.co) for o in g for v in o.data.vertices]); return p.min(0), p.max(0)
def bend(o):
    for v in o.data.vertices: p = ROT.T @ np.array(v.co); p[0] *= 1.16; p[1] *= .80; p[2] += .25 * p[0] * p[0] + .04 * p[1]; v.co = Vector(ROT @ p)
    o.data.update(); return o

def shade_(o, tall, whole):
    """Darker towards the foot, where it stands on something; pieces even."""
    at = o.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); o.data.color_attributes.active_color = at; o.data.color_attributes.render_color_index = 0; z = np.array([(ROT.T @ np.array(v.co))[2] for v in o.data.vertices])
    for l in o.data.loops: k = .92 if not whole else .52 + .48 * min(1, max(0, z[l.vertex_index] / min(tall, .30)) ** .6); at.data[l.index].color = (k, k, k, 1)

def solidify(group, name):
    """One mesh in its own place, whatever moved its parts."""
    out = []
    for o in group: c = clone(o); c.data.transform(o.matrix_world); c.matrix_world = Matrix.Identity(4); out.append(c)
    return join(out, name)
_whole = {}
def whole(name):
    """The finished mesh, for the rooms: they bake their shadows with it and show it in previews. Nothing else stays behind in the scene."""
    if not _whole:
        before = set(bpy.data.objects); make()
        for n, k in KINDS.items(): _whole[n] = solidify(k['objs'], 'W_' + n).data; _whole[n].use_fake_user = True
        for o in list(bpy.data.objects):
            if o not in before: bpy.data.objects.remove(o)
    return _whole[name]

if __name__ == '__main__':
    reset(); make(); done = []; x = 0
    for n, k in KINDS.items():
        w = solidify(k['objs'], n + '__w'); shade_(w, k['tall'], True); bits = [solidify(g, f'{n}__{i}') for i, g in enumerate(k['bits'])]; [shade_(b, k['tall'], False) for b in bits]; done += [w] + bits; k['made'] = (w, bits); print(n, 'triangles', sum(len(p.vertices) - 2 for p in w.data.polygons), 'pieces', len(bits), [sum(len(p.vertices) - 2 for p in b.data.polygons) for b in bits])
    if len(sys.argv) > 1:
        from PIL import Image
        sc = bpy.context.scene; names = list(KINDS); cell = .62
        for i, n in enumerate(names):
            w, bits = KINDS[n]['made']; r, c = divmod(i, 6); sc_ = .36 / max(KINDS[n]['tall'], 2 * KINDS[n]['radius']); at = np.array([c * 1.15, -r * .75, 0]); w.matrix_world = Matrix.Translation(Vector(ROT @ at)) @ Matrix.Scale(sc_, 4)
            for b in bits:
                lo, hi = bounds([b]); m = (lo + hi) / 2; mid = np.array([0, 0, KINDS[n]['tall'] / 2]); p = at + [.5, 0, .05] + (m * sc_ + (m - mid) * sc_ * .7); b.matrix_world = Matrix.Translation(Vector(ROT @ p)) @ Matrix.Scale(sc_, 4) @ Matrix.Translation(Vector(ROT @ -m))
        g = box('ground', (12, 12, .1), (3, -1, -.06), 'flagstone', bev=0, density=32); sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1700, 1150; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .5
        wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.5, .6, .62, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .8; l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 4; l.rotation_euler = Vector(ROT @ unit(np.array([-.5, -.6, 1.0]))).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(l)
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.lens = 50; sc.collection.objects.link(cam); sc.camera = cam; a, b = Vector(ROT @ np.array([3.1, -8.6, 6.4])), Vector(ROT @ np.array([3.1, -1.1, 0.0])); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
    else:
        for o in list(bpy.data.objects):
            if o not in done: bpy.data.objects.remove(o)
        A = os.path.join(TEX, '..', 'World'); export(os.path.join(A, 'Props.fbx'), anim=False); json.dump(dict(kinds=[dict(name=n, stuff=k['stuff'], radius=k['radius'], tall=k['tall']) for n, k in KINDS.items()]), open(os.path.join(A, 'Props.json'), 'w'), indent=1)
