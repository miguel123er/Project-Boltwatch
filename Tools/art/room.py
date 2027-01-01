"""Builds only some rooms of the square into another folder, for quick looks. python room.py out way,terrace,... """
import sys, os, runpy
sys.path.insert(0,'/home/user/Project-Boltwatch/Tools/art'); os.chdir('/home/user/Project-Boltwatch/Tools/art')
out,names=sys.argv[1],sys.argv[2].split(','); mod=sys.argv[3] if len(sys.argv)>3 else 'square'; sys.argv=['x']
import importlib; Q=importlib.import_module(mod); from rig import *
reset(); [material(n, emit=e) for n, e in (('lamp', (.75, .95, .88)), ('lamp_warm', (1, .70, .36)))]; material('col')
import time; t=time.time(); [getattr(Q,n)() for n in names]; rooms=Q.rooms if hasattr(Q,'rooms') else Q.L.rooms; objs=rooms+Q.H.pieces
if mod=='square':
    for o in objs:
        for sl in o.material_slots:
            if sl.material and sl.material.name in ('limestone_plain','limestone_trim'): sl.material=material(sl.material.name+'_old')
print('triangles', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}, time.time()-t)
os.makedirs(out,exist_ok=True); export(os.path.join(out,{'square':'Square','lab':'Lab'}[mod]+'.fbx'), anim=False)
