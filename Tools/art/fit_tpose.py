"""The hero in a T-pose with no clips, to try humanoid animation from elsewhere on the same body. Run: python fit_tpose.py <out.fbx> [preview.png]"""
import sys
import hero as h
from rig import *
h.REST.update(ry=90, rp=0, rd=.775, ly=-90, lp=0, ld=.775, wy=0, wp=0, Lr=0, Rr=0, pu=0)
reset(); arm, P, _, _ = h.model()
if len(sys.argv) > 2: preview(sys.argv[2], [('front', lambda: None, (0, 5)), ('side', lambda: None, (60, 8)), ('back', lambda: None, (180, 8))], size=420, cols=3, target=(0, 0, .9), dist=4.2)
contact([o for o in bpy.data.objects if o.type == 'MESH']); export(sys.argv[1], anim=False)
