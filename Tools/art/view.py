"""Bright pictures of the exported map from the hero's eye: what the game draws and nothing else (a face seen from behind is missing, as in the game).
python view.py out.png size cols view,view...     view: name:x/y/z/yaw/pitch[/fov]   (feet position in map coordinates; eye 1.62 above)"""
import bpy, sys, os, math, json, numpy as np
from mathutils import Vector, Matrix
A='/home/user/Project-Boltwatch/Game/Assets/'; W=os.environ.get('WORLD',A+'Art/World/'); TEX=A+'Art/Textures/'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
DOORS=os.environ.get('DOORS','shut')
for f in os.environ.get('MAPS','Hall,Lab,Square').split(','):
    had=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=W+f+'.fbx')
    for o in set(bpy.data.objects)-had:
        if o.type=='MESH' and o.name.startswith(('COL_','Lid','Solid',*[a+b for b in os.environ.get('HIDE','').split(',') if b for a in ('Room_','Decals_','Growth_')])) : bpy.data.objects.remove(o)
PLAIN=None
import re
src=open(A+'Editor/Build.cs').read(); pl={m[0]:tuple(float(x.strip().rstrip('f')) for x in m[1].split(',')[:3]) for m in re.findall(r'\{ "(\w+)", new Color\(([^)]*)\)',src)}
for m in list(bpy.data.materials):
    n=m.name.split('.')[0]; m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeBsdfDiffuse'); p=TEX+n+'.png'; tr=nt.nodes.new('ShaderNodeBsdfTransparent'); geo=nt.nodes.new('ShaderNodeNewGeometry')
    two=n.startswith(('ivy','fern','leaves','palm','bunting','banner')); cutout=two or n=='emblem' or 'decal' in n
    vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'; 
    fac=None
    if os.path.exists(p):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p,check_existing=True); t.interpolation='Closest'; col=t.outputs['Color']
        nt.links.new(col,em.inputs['Color'])
    else: em.inputs['Color'].default_value=(*pl.get(n,(1,0,1)),1)
    g=nt.nodes.new('ShaderNodeEmission'); g.inputs[1].default_value=float(os.environ.get('AMB','.25')); nt.links.new(em.inputs['Color'].links[0].from_socket,g.inputs[0]) if em.inputs['Color'].links else setattr(g.inputs[0],'default_value',em.inputs['Color'].default_value)
    ad=nt.nodes.new('ShaderNodeAddShader'); nt.links.new(em.outputs[0],ad.inputs[0]); nt.links.new(g.outputs[0],ad.inputs[1]); last=ad.outputs[0]
    if not two:
        lp=nt.nodes.new('ShaderNodeLightPath'); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; nt.links.new(geo.outputs['Backfacing'],mu.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'],mu.inputs[1]); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(mu.outputs[0],mx.inputs[0]); nt.links.new(last,mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); last=mx.outputs[0]
    if cutout and os.path.exists(p):
        mx=nt.nodes.new('ShaderNodeMixShader'); th=nt.nodes.new('ShaderNodeMath'); th.operation='GREATER_THAN'; th.inputs[1].default_value=.5; nt.links.new(t.outputs['Alpha'],th.inputs[0]); nt.links.new(th.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(last,mx.inputs[2]); last=mx.outputs[0]
    nt.links.new(last,out.inputs['Surface'])
sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SPP','8')); sc.cycles.use_denoising=False; sc.cycles.max_bounces=int(os.environ.get('BOUNCE','2')); sc.cycles.transparent_max_bounces=24; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.2,.9,1) if os.environ.get('PINK') else (.62,.68,.72,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
c=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',c); sc.collection.objects.link(cam); sc.camera=cam; c.clip_start=.05; c.clip_end=400
l=bpy.data.objects.new('l',bpy.data.lights.new('l','POINT')); l.data.energy=260; l.data.shadow_soft_size=.4; sc.collection.objects.link(l)
if os.environ.get('MOOD'):      # MOOD=1: the lamps of the maps and a low sun, about as dark as the game
    l.data.energy=0; w.node_tree.nodes['Background'].inputs[0].default_value=(.20,.25,.28,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7; sc.cycles.use_denoising=True; sc.view_settings.exposure=float(os.environ.get('EXP','.4'))
    q=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); q.data.energy=1.0; q.data.color=(.90,.93,.90); q.rotation_euler=Vector((-.38,-.15,1)).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(q)
    for f in os.environ.get('MAPS','Hall,Lab,Square').split(','):
        if os.path.exists(W+f+'.json'):
            for k in json.load(open(W+f+'.json'))['lamps']: d=bpy.data.lights.new('k','POINT'); d.energy=k['power']*42; d.color=k['colour']; d.shadow_soft_size=.15; o=bpy.data.objects.new('k',d); o.location=(-k['at'][0],-k['at'][1],k['at'][2]); sc.collection.objects.link(o)
out,size,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ims=[]
from PIL import Image, ImageDraw
V=sys.argv[4:] if len(sys.argv)>5 else sys.argv[4].split(',')
U=lambda p:Vector((-p[0],-p[1],p[2]))     # map to imported
for v in V:
    n,s=v.split(':'); k=[float(x) for x in s.split('/')]; x,y,z,yaw,pitch=k[:5]; fov=k[5] if len(k)>5 else 62; eye=np.array([x,y,z+1.62]); a,b=math.radians(yaw),math.radians(pitch); d=np.array([math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)])
    cam.location=U(eye); cam.rotation_euler=U(d).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(fov*1.3); l.location=U(eye+np.array([0,0,.9])-d*.5)
    sc.render.resolution_x=size; sc.render.resolution_y=int(size*.62); sc.render.filepath=f'/tmp/_v{os.getpid()}.png'; bpy.ops.render.render(write_still=True); im=Image.open(sc.render.filepath).convert('RGB'); ImageDraw.Draw(im).text((4,2),v,fill=(255,255,0)); ims.append(im)
r=(len(ims)+cols-1)//cols; S=Image.new('RGB',(cols*size,r*ims[0].height))
for i,im in enumerate(ims): S.paste(im,((i%cols)*size,(i//cols)*ims[0].height))
S.save(out)
