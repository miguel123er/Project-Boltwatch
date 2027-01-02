"""Weapons the hero takes from bosses, built from the parts those bosses are made of. Each hangs on the same bone as the pipe wrench (hero.py).
Look: python arms.py look sheet.png man|woman rammer view,view size      views as in people.py
Game: python arms.py export ../../Game/Assets/Art/Armour/Arms.fbx    and    python arms.py icons ../../Game/Assets/Art/Armour/Icons"""
import sys
from armour import *
from armour import _lathe


def rammer(arm, P):
    """The Mason's rammer, broken off short: its rusted shaft, a block of city limestone in two copper straps, and the ball of its wrist left on the end as a counterweight.
    Like the hammers of the genre it is all head: three quarters of the weight sits past the hands."""
    R, g, _ = P['weapon']; W, J, N = R[:, 1], R[:, 0], R[:, 2]; H = np.column_stack([J, N, W]); at = lambda x, y, t: g + J * x + N * y + W * t; w = []
    # Shaft: thick steel, two turned collars, a grip of rubber rings where the hands go
    w.append(rod('shaft', at(0, 0, -.42), at(0, 0, .74), .0235, 'steel_rust', .0265, seg=14))
    for a, b in ((-.315, -.095), (-.060, .075)): w.append(hose([at(0, 0, a), at(0, 0, (a + b) / 2), at(0, 0, b)], .0335, pitch=.022, rib=.12, seg=14))
    for t in (-.335, -.078, .094): w.append(_ring(at(0, 0, t), W, .0265, .041, .020, 'patina'))
    # The wrist's ball and cuff
    w.append(ball('ball', at(0, 0, -.455), .052, 'armour_steel', seg=20)); w.append(_ring(at(0, 0, -.405), W, .024, .050, .026, 'patina')); w.append(_ring(at(0, 0, -.505), W, .012, .026, .014, 'steel_rust'))
    # Neck: four ribs carry the block
    w.append(_ring(at(0, 0, .585), W, .026, .052, .044, 'steel_rust'))
    for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)): w.append(hull([at(x * r + y * k, y * r + x * k, t) for k in (-.011, .011) for r, t in ((.022, .575), (.046, .600), (.022, .700), (.098, .700))], 'steel_rust', .004, 1))
    # The block, a little taller than wide, with two corners knocked off, and a strap round each end
    c, s, h = .845, .118, .150; rng = random.Random(4); pts = []
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                cut = {(1, 1, 1): .050, (-1, -1, 1): .034, (1, -1, -1): .022}.get((x, y, z), .006)
                pts += [at(x * (s - cut), y * s, c + z * h), at(x * s, y * (s - cut), c + z * h), at(x * s, y * s, c + z * (h - cut))]
    w.append(hull(pts, 'armour_stone', .008, 2))
    for z in (-.082, .082):
        w.append(_band(at(0, 0, c + z), H, s + .009, .034, .012, 'patina'))
        for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)): w += [_lathe('bolt', [(.001, .018), (.013, .017), (.017, .012), (.017, .0)], at(x * (s + .012), y * (s + .012), c + z), J * x + N * y, 'steel_rust', 6)]
    # Two bars tie the straps to the neck, and the rod it was cast around shows where the corner is gone
    for x in (-1, 1): w.append(box('tie', (.030, .014, .250), at(x * .055, s + .013, c - .005), 'armour_iron', H, .004, seg=1)); w.append(box('tie', (.030, .014, .250), at(x * .055, -s - .013, c - .005), 'armour_iron', H, .004, seg=1))
    w.append(rod('rebar', at(.066, .066, c + .05), at(.082, .084, c + h + .030), .0085, 'steel_rust', seg=8))
    for x in w: rigid(x, arm, 'weapon')
    return join(w, 'rammer')


def mace(arm, P):
    """The Grand Marshal's mace, cut down to a size a person can swing: an oak staff with a chain wound around it the way drum majors wear it, copper ferrules, the studded head and a steel spike at the heel."""
    R, g, _ = P['weapon']; W, J, N = R[:, 1], R[:, 0], R[:, 2]; at = lambda x, y, t: g + J * x + N * y + W * t; w = []
    w.append(rod('staff', at(0, 0, -.46), at(0, 0, .88), .0185, 'oak', .0165, seg=14)); w.append(rod('heel', at(0, 0, -.60), at(0, 0, -.455), .0055, 'armour_steel', .0235, seg=12))
    for a, b in ((-.315, -.095), (-.060, .080)): w.append(hose([at(0, 0, a), at(0, 0, (a + b) / 2), at(0, 0, b)], .0255, 'armour_maroon', rib=.10, pitch=.014, seg=14))
    for t in (-.455, -.335, -.078, .100, .600, .835): w.append(_ring(at(0, 0, t), W, .016, .031, .022, 'patina'))
    w.append(coil(at(0, 0, .118), at(0, 0, .585), .0205, .0048, 5.5, 'armour_steel')); w.append(coil(at(0, 0, .585), at(0, 0, .118), .0205, .0048, 5.5, 'armour_steel'))
    # The head: a copper bulb in ribs, studs around its widest part, a steel knop on top
    w.append(_lathe('neck', [(.018, .846), (.034, .852), (.040, .866), (.030, .880), (.030, .890)], g, W, 'patina', 18))
    w.append(_lathe('head', [(.030, .886), (.066, .902), (.092, .935), (.103, .975), (.101, 1.010), (.084, 1.050), (.052, 1.082), (.022, 1.092)], g, W, 'patina', 24))
    w.append(_lathe('belt', [(.098, .958), (.110, .962), (.110, 1.004), (.098, 1.010)], g, W, 'steel_rust', 24)); w.append(_lathe('knop', [(.022, 1.086), (.036, 1.094), (.038, 1.108), (.026, 1.126), (.012, 1.146), (.001, 1.152)], g, W, 'armour_steel', 14))
    for i in range(8):
        a = 2 * math.pi * i / 8; d = J * cos(a) + N * sin(a); w.append(_lathe('stud', [(.021, -.008), (.021, .006), (.012, .020), (.001, .030)], g + W * .983 + d * .108, d, 'armour_steel', 10))
        b = a + math.pi / 8; e = J * cos(b) + N * sin(b); w.append(pipe([g + W * .892 + e * .046, g + W * .930 + e * .090, g + W * .975 + e * .107, g + W * 1.030 + e * .096, g + W * 1.078 + e * .056], .0062, 'patina', 6, 12))
    for x in w: rigid(x, arm, 'weapon')
    return join(w, 'mace')


def _ring(o, axis, r0, r1, tall, mat): return _lathe('ring', [(r0, -tall / 2), (r1 - .003, -tall / 2), (r1, -tall / 2 + .003), (r1, tall / 2 - .003), (r1 - .003, tall / 2), (r0, tall / 2)], o, axis, mat, 18)
def _band(o, H, half, tall, thick, mat):
    """A square strap around the block, its corners bent rather than sharp."""
    r = .016; path = []
    for k in range(4):
        a0 = math.pi / 2 * k; cx, cy = [(1, 1), (-1, 1), (-1, -1), (1, -1)][k]
        for a in np.linspace(a0, a0 + math.pi / 2, 4): path.append((cx * (half - r) + r * cos(a), cy * (half - r) + r * sin(a), cos(a), sin(a)))
    vs, fs, n = [], [], len(path)
    for x, y, u, v in path:
        for d, z in ((-thick, -tall / 2), (0, -tall / 2), (0, tall / 2), (-thick, tall / 2)): vs.append(o + H @ V(x + u * d, y + v * d, z))
    for i in range(n):
        for j in range(4): a, b = i * 4, (i + 1) % n * 4; fs.append([a + j, b + j, b + (j + 1) % 4, a + (j + 1) % 4])
    return mesh_obj('strap', vs, fs, mat, smooth=False)


ARMS = {'rammer': rammer, 'mace': mace}


def export_arms(path):
    import hero
    reset(); arm, P = build_armature(hero.rig, hero.REST); made = []
    for n, f in ARMS.items(): o = f(arm, P); contact([o], .20, 32); o.hide_render = True; made.append(o); print('triangles', n, sum(len(p.vertices) - 2 for p in o.data.polygons))
    for o in made: o.hide_render = False
    export(path, anim=False)


def arm_icons(folder):
    """The same small pictures as for armour: the weapon leans across the tile, head up."""
    import hero; from PIL import Image
    reset(); arm, P = build_armature(hero.rig, hero.REST); A = {n: f(arm, P) for n, f in ARMS.items()}; contact([*A.values()], .12, 24); R, g, _ = P['weapon']; people.LOOK = dict(hero.REST)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = False; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 128; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .56, .58, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.3
    for o in A.values():
        for x in o.data.vertices: q = R.T @ (ROT.T @ np.array(x.co) - g); x.co = ROT @ (ry(rad(38)) @ rz(rad(28)) @ V(q[0], q[2], q[1]))
        o.modifiers.clear()
    def lamp(at, power, col): l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = power; l.data.color = col; l.rotation_euler = Vector(ROT @ -V(*at)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
    lamp((-.6, .8, 1.2), 5, (1, .95, .86)); lamp((1, .9, .3), 3, (1, .93, .82)); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    for n, o in A.items():
        for q in A.values(): q.hide_render = q is not o
        v = np.array([ROT.T @ np.array(x.co) for x in o.data.vertices]); mid = (v.min(0) + v.max(0)) / 2; cam.data.ortho_scale = max(np.ptp(v[:, 0]), np.ptp(v[:, 2])) * 1.06; cam.location = ROT @ (mid + F * 4); cam.rotation_euler = Vector(ROT @ -F).to_track_quat('-Z', 'Y').to_euler()
        f = f'{folder}/arm_{n}.png'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = Image.open(f).convert('RGBA'); a = np.array(im); a[..., 3] = np.where(a[..., 3] > 110, 255, 0); Image.fromarray(a).save(f)


if __name__ == '__main__':
    import hero, people
    if sys.argv[1] == 'export': export_arms(os.path.abspath(sys.argv[2])); sys.exit()
    if sys.argv[1] == 'icons': arm_icons(os.path.abspath(sys.argv[2])); sys.exit()
    _, out, who, what, views, size = sys.argv[1:7]; people.LOOK = dict(hero.REST); reset(); arm, P = build_armature(hero.rig, hero.REST); M = model(hero.rig, arm, P, who, True); A = ARMS[what](arm, P)
    for k in ALT: bpy.data.objects.remove(M.pop(k))
    print('triangles', sum(len(p.vertices) - 2 for p in A.data.polygons)); contact([*M.values(), A], .30, 24); [shade(o) for o in M.values()]
    look(out, arm, hero.rig, P, views.split(','), int(size), lambda n, t: hero.show(next(c for c in hero.CLIPS if c.name == n), t))
