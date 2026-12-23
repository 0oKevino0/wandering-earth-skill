"""Blender 场景的公用工具：渲染设置、材质、方块、旋转体、灯、相机、噪声、读 EXR。需要 pip install bpy numpy opencv-python-headless OpenEXR"""
import bpy, math, os, sys, json, random, tempfile, numpy as np, addon_utils, time
from mathutils import Vector
R=random.Random(7); HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('WE_OUT','render'); TEX=os.environ.get('WE_TEX','tex'); TMP=tempfile.gettempdir(); os.makedirs(OUT,exist_ok=True)
def ttf(name):
    """套件里的 woff2 转成 Blender 和 PIL 都能读的 ttf，放在临时文件夹"""
    p=os.path.join(TMP,'we_'+name+'.ttf'); src=next(q for q in(os.path.join(HERE,'..','..','assets','kit','fonts',name+'.woff2'),os.path.join(HERE,'..','fonts',name+'.woff2')) if os.path.exists(q))
    if not os.path.exists(p):
        from fontTools.ttLib import TTFont; f=TTFont(src); f.flavor=None; f.save(p)
    return p
def reset(w,h,spp,exr):
    bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles')
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    c.samples=spp; c.use_denoising=True; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=2
    c.sample_clamp_indirect=6; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
    s.render.resolution_x=w; s.render.resolution_y=h; s.view_layers[0].use_pass_z=True
    s.render.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(s.render.image_settings,'media_type') else None
    s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; s.render.filepath=exr
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True
    return s
def world(col,st):
    b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=st
def mat(name,col,rough=.6,metal=0,bump=0,scale=5,var=0,emit=None,es=0,dist=.05,streak=False,spec=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']
    p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    p.inputs['Specular IOR Level'].default_value=spec
    if emit: p.inputs['Emission Color'].default_value=(*emit,1); p.inputs['Emission Strength'].default_value=es
    if bump or var:
        g=n.new('ShaderNodeNewGeometry'); mp=n.new('ShaderNodeMapping'); l.new(g.outputs['Position'],mp.inputs[0])
        if streak: mp.inputs['Scale'].default_value=(1,1,.12)
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=8; t.inputs['Roughness'].default_value=.62; l.new(mp.outputs[0],t.inputs['Vector'])
        if bump:
            b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=dist; l.new(t.outputs[0],b.inputs['Height']); l.new(b.outputs[0],p.inputs['Normal'])
        if var:
            r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.68
            r.color_ramp.elements[0].color=(*[c*(1-var) for c in col],1); r.color_ramp.elements[1].color=(*[min(1,c*(1+var)) for c in col],1)
            l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],p.inputs['Base Color'])
            q=n.new('ShaderNodeMapRange'); q.inputs[3].default_value=max(.05,rough-.18); q.inputs[4].default_value=min(1,rough+.18); l.new(t.outputs[0],q.inputs[0]); l.new(q.outputs[0],p.inputs['Roughness'])
    return m
def mesh(name,v,f,m=None,smooth=False,loc=(0,0,0),rot=(0,0,0)):
    d=bpy.data.meshes.new(name); d.from_pydata([tuple(map(float,x)) for x in v],[],[tuple(map(int,x)) for x in f]); d.update()
    if smooth: d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
    o=bpy.data.objects.new(name,d); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    if m: d.materials.append(m)
    return o
BF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
class Boxes:
    """很多方块合成一个网格，画几万个也不慢"""
    def __init__(s): s.v=[]; s.f=[]
    def add(s,c,d,rz=0,taper=1,M=None):
        n=len(s.v); x,y,z=[k/2 for k in d]; cs,sn=math.cos(rz),math.sin(rz)
        for sz in(-1,1):
            t=taper if sz>0 else 1
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):
                p=(a*x*t,b*y*t); q=Vector((c[0]+p[0]*cs-p[1]*sn,c[1]+p[0]*sn+p[1]*cs,c[2]+sz*z)); s.v.append(M@q if M else q)
        s.f+=[tuple(i+n for i in f) for f in BF]
    def make(s,name,m,bevel=0,**k):
        o=mesh(name,s.v,s.f,m,**k)
        if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=2; b.limit_method='ANGLE'
        return o
def revolve(prof,n,m,name='rev',smooth=False,**k):
    v=[];f=[]
    for r,z in prof:
        for i in range(n): a=2*math.pi*i/n; v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    return mesh(name,v,f,m,smooth,**k)
def prism(pts,h,m,axis='z',name='prism',bevel=0,**k):
    n=len(pts); mp={'z':lambda p,t:(p[0],p[1],t),'x':lambda p,t:(t,p[0],p[1]),'y':lambda p,t:(p[0],t,p[1])}[axis]
    v=[mp(p,-h/2) for p in pts]+[mp(p,h/2) for p in pts]; f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=mesh(name,v,f,m,**k)
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=2; b.limit_method='ANGLE'
    return o
def cyl(r,h,loc,m,axis='z',n=24,bevel=0,name='cyl',parent=None):
    o=revolve([(0,-h/2),(r,-h/2),(r,h/2),(0,h/2)],n,m,name,loc=loc,rot={'z':(0,0,0),'x':(0,math.pi/2,0),'y':(math.pi/2,0,0)}[axis])
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=2; b.limit_method='ANGLE'
    if parent: o.parent=parent
    return o
def light(kind,loc,col,e,target=None,size=.3,angle=None,blend=.4):
    d=bpy.data.lights.new('l',kind); d.color=col; d.energy=e
    if kind=='AREA': d.size=size
    elif kind=='SUN': d.angle=size
    else: d.shadow_soft_size=size
    if kind=='SPOT': d.spot_size=angle or 1; d.spot_blend=blend
    o=bpy.data.objects.new('l',d); o.location=loc; bpy.context.scene.collection.objects.link(o)
    if target is not None: o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def camera(loc,target,lens,clip=1e5):
    d=bpy.data.cameras.new('c'); d.lens=lens; d.clip_end=clip; d.clip_start=.05; o=bpy.data.objects.new('c',d); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s=bpy.context.scene; s.collection.objects.link(o); s.camera=o; return o
def project(p):
    from bpy_extras.object_utils import world_to_camera_view as w
    s=bpy.context.scene; bpy.context.view_layer.update(); q=w(s,s.camera,Vector(p)); return q.x,1-q.y,q.z
def render():
    t=time.time(); bpy.ops.render.render(write_still=True); print('SEC',round(time.time()-t))
def fbm(x,y,oct=6,seed=0):
    rs=np.random.RandomState(seed); P=rs.permutation(256); P=np.concatenate([P,P]); G=rs.rand(512)
    out=0;amp=.5;fr=1
    for _ in range(oct):
        X=x*fr+31.7*_;Y=y*fr+17.3*_; xi=np.floor(X).astype(int);yi=np.floor(Y).astype(int); u=X-xi;v=Y-yi; u=u*u*(3-2*u);v=v*v*(3-2*v)
        h=lambda a,b:G[P[(P[a&255]+b)&255]]
        out=out+amp*((h(xi,yi)*(1-u)+h(xi+1,yi)*u)*(1-v)+(h(xi,yi+1)*(1-u)+h(xi+1,yi+1)*u)*v); amp*=.5;fr*=2
    return out
def grid(x,y,z,m,name='g'):
    ny,nx=x.shape; v=np.stack([x.ravel(),y.ravel(),z.ravel()],1); i=np.arange((ny-1)*(nx-1)); r=i//(nx-1); c=i%(nx-1); a=r*nx+c
    d=bpy.data.meshes.new(name); d.vertices.add(len(v)); d.vertices.foreach_set('co',v.astype('f').ravel()); f=np.stack([a,a+1,a+nx+1,a+nx],1)
    d.loops.add(f.size); d.loops.foreach_set('vertex_index',f.ravel().astype('i')); d.polygons.add(len(f)); d.polygons.foreach_set('loop_start',(np.arange(len(f))*4).astype('i'))
    d.update(calc_edges=True); d.validate(); d.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); d.materials.append(m)
    o=bpy.data.objects.new(name,d); bpy.context.scene.collection.objects.link(o); return o
def readexr(p):
    import OpenEXR; f=OpenEXR.File(p); out={}
    for q in f.parts:
        for k,c in q.channels.items():
            a=c.pixels
            if 'Combined' in k and a.ndim==3: out['rgb']=a[...,:3].astype('f4')
            if 'Depth' in k: out['z']=(a if a.ndim==2 else a[...,0]).astype('f4')
    return out['rgb'],out['z']
