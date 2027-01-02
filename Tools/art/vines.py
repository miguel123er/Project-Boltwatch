"""Lists vines whose upper edge hangs from nothing. Run after the exports: python vines.py"""
import bpy, os, sys, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import defaultdict
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in sys.argv[1:] or ('Hall','Lab','Square','Docks','Heights'): bpy.ops.import_scene.fbx(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Game/Assets/Art/World', f + '.fbx'))
SOFT=('ivy','fern','leaves','palm','moss','decal','bunting','banner','root')
V,F=[],[]; tops=[]
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.startswith(('COL_','PROP_')): continue
    M=o.matrix_world; me=o.data; names=[m.name if m else '' for m in me.materials]; co=[M@v.co for v in me.vertices]; uv=me.uv_layers[0].data if me.uv_layers else None; b=len(V); V.extend(co)
    for p in me.polygons:
        n=names[p.material_index] if names else ''
        if n.startswith('ivy'):
            e=[me.loops[l].vertex_index for l in p.loop_indices if uv[l].uv.y>.985]
            if len(e)>=2: tops.append((co[e[0]],co[e[1]],o.name))
        elif not any(s in n for s in SOFT): F.append([i+b for i in p.vertices])
T=BVHTree.FromPolygons(V,F); bad=[]; print(len(tops),'vines')
for a,c,n in tops:
    d=[T.find_nearest(a.lerp(c,k))[3] or 99 for k in (.15,.5,.85)]
    if min(d)>.5 or sorted(d)[1]>.75: bad.append((round(min(d),2),round(sorted(d)[1],2),[round(-a.lerp(c,.5).x,1),round(-a.lerp(c,.5).y,1),round(a.lerp(c,.5).z,1)],n))
seen=[]
for b in sorted(bad,key=lambda q:-q[0]):
    if any(np.linalg.norm(np.array(b[2])-s)<.3 for s in seen): continue
    seen.append(np.array(b[2])); print(b)
print('up')
for b in bad:
    if b[3]!='Growth': continue
    x,y,z=b[2]; h=T.ray_cast(Vector((-x,-y,z)),Vector((0,0,1)),6); print(b[2], round(np.degrees(np.arctan2(x,y))%360), 'up', None if h[0] is None else round(h[3],2))
