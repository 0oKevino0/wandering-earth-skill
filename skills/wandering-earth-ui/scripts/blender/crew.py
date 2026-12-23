"""人：用胶囊体搭身体，体素融合再磨平，穿工装。镜头里的人都从背后看，脸不做。
上衣是一段着色器：拼色肩、反光条、背字、袖章都画在人自己的坐标里，所以换姿势不会错位。"""
from lib import *
class Soup:
    def __init__(s): s.v=[]; s.f=[]
    def cap(s,p0,p1,r0,r1,n=14,sq=(1,1)):
        p0,p1=Vector(p0),Vector(p1); d=p1-p0; L=d.length or 1e-6; q=d.to_track_quat('Z','Y').to_matrix(); rows=[]
        for k in range(5): a=-math.pi/2+math.pi/2*k/4; rows.append((r0*math.cos(a),r0*math.sin(a)))
        for k in range(5): a=math.pi/2*k/4; rows.append((r1*math.cos(a),L+r1*math.sin(a)))
        o=len(s.v)
        for r,z in rows:
            for i in range(n): a=2*math.pi*i/n; s.v.append(p0+q@Vector((max(r,1e-4)*math.cos(a)*sq[0],max(r,1e-4)*math.sin(a)*sq[1],z)))
        for j in range(len(rows)-1): s.f+=[(o+j*n+i,o+j*n+(i+1)%n,o+(j+1)*n+(i+1)%n,o+(j+1)*n+i) for i in range(n)]
        s.f+=[tuple(o+i for i in range(n))[::-1],tuple(o+(len(rows)-1)*n+i for i in range(n))]
    def ell(s,c,r,n=18):
        o=len(s.v); m=10
        for j in range(m+1):
            t=math.pi*j/m
            for i in range(n): a=2*math.pi*i/n; s.v.append(Vector((c[0]+r[0]*max(math.sin(t),1e-3)*math.cos(a),c[1]+r[1]*max(math.sin(t),1e-3)*math.sin(a),c[2]+r[2]*math.cos(t))))
        s.f+=[(o+j*n+i,o+(j+1)*n+i,o+(j+1)*n+(i+1)%n,o+j*n+(i+1)%n) for j in range(m) for i in range(n)]+[tuple(o+i for i in range(n))[::-1],tuple(o+m*n+i for i in range(n))]
    def make(s,m,root,vox=.013,sm=5,fold=0):
        o=mesh('body',s.v,s.f,m,True); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; r.use_smooth_shade=True; q=o.modifiers.new('s','SMOOTH'); q.factor=.6; q.iterations=sm
        if fold:
            t=bpy.data.textures.get('folds') or bpy.data.textures.new('folds','CLOUDS'); t.noise_scale=.10; t.noise_depth=3; d=o.modifiers.new('d','DISPLACE'); d.texture=t; d.strength=fold; d.mid_level=.5; d.texture_coords='GLOBAL'
        o.parent=root; return o
MT={}
def mats():
    if MT: return
    MT['skin']=mat('skin',(.36,.22,.15),.55); MT['hair']=mat('hair',(.018,.015,.014),.5); MT['jk']=mat('jk',(.30,.32,.32),.85,0,.4,14,.10,dist=.004); MT['jk2']=mat('jk2',(.44,.43,.39),.85,0,.4,14,.10,dist=.004); MT['dk']=mat('dkc',(.045,.05,.06),.8,0,.3,14,.1,dist=.004); MT['pt']=mat('pt',(.10,.11,.12),.85,0,.3,14,.1,dist=.004); MT['sh']=mat('shoe',(.02,.02,.022),.45); MT['blk']=mat('blkp',(.02,.021,.023),.42); MT['cap']=mat('cap',(.36,.37,.35),.85,0,.3,30,.08,dist=.002); MT['wh']=mat('whp',(.62,.64,.64),.5)
UNIFORM=tuple(os.environ.get('WE_UNIFORM','KUNLUN|ENGINE 07').split('|')); DUTY=tuple(os.environ.get('WE_DUTY','JOINT CONTROL|DUTY OFFICER').split('|'))
JK={'jk':((.150,.185,.205),(.62,.155,.030),(.70,.71,.68),1),'jk2':((.40,.40,.365),(.085,.165,.180),(.72,.73,.70),1),'dk':((.026,.032,.044),(.040,.050,.066),(.55,.56,.55),0)}
def back_text(lines):
    from PIL import Image,ImageDraw,ImageFont; import hashlib
    p=os.path.join(TMP,'we_bk_'+hashlib.md5('|'.join(lines).encode()).hexdigest()[:8]+'.png'); im=Image.new('L',(720,280),0); d=ImageDraw.Draw(im); f=lambda z:ImageFont.truetype(ttf('raj-700'),z)
    z=168
    while f(z).getlength(lines[0])>690: z-=4
    d.text((360,86),lines[0],font=f(z),fill=255,anchor='mm')
    if len(lines)>1: d.text((360,216),lines[1],font=f(84),fill=255,anchor='mm')
    im.save(p); return p
JK['suitO']=((.44,.110,.020),(.085,.095,.105),(.74,.75,.72),1); JK['suitG']=((.185,.195,.200),(.46,.115,.020),(.74,.75,.72),1)
def jacket(root,kind,zn,text=None,armband=False,small=False,extra=()):
    """上衣"""
    text=text or UNIFORM
    base,yoke,band,refl=JK[kind]; m=bpy.data.materials.new('jacket'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; q=n['Principled BSDF']; q.inputs['Roughness'].default_value=.86; q.inputs['Specular IOR Level'].default_value=.25
    tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],sp.inputs[0]); X,Y,Z=sp.outputs
    def M(op,a,b=0.0):
        k=n.new('ShaderNodeMath'); k.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)): k.inputs[i].default_value=v
            else: l.new(v,k.inputs[i])
        return k.outputs[0]
    AND=lambda a,b:M('MULTIPLY',a,b); gt=lambda a,b:M('GREATER_THAN',a,b); lt=lambda a,b:M('LESS_THAN',a,b)
    ax=M('ABSOLUTE',X); v=M('ADD',Z,M('MULTIPLY',ax,.16)); a=zn-.150
    def mix(c1,c2,f):
        k=n.new('ShaderNodeMix'); k.data_type='RGBA'; ins=[i for i in k.inputs if i.type=='RGBA']; 
        for i,c in zip(ins,(c1,c2)):
            if isinstance(c,tuple): i.default_value=(*c,1)
            else: l.new(c,i)
        l.new(f,k.inputs[0]); return [o for o in k.outputs if o.type=='RGBA'][0]
    c=mix(base,yoke,gt(v,a)); c=mix(c,tuple(x*.25 for x in base),AND(gt(v,a-.006),lt(v,a+.002)))
    if refl: c=mix(c,band,AND(gt(Z,zn-.385),lt(Z,zn-.345))); c=mix(c,tuple(x*.35 for x in base),AND(gt(Z,zn-.3445),lt(Z,zn-.340)))
    c=mix(c,tuple(x*.45 for x in yoke),AND(lt(ax,.0022),lt(v,a))) if not refl else c
    for z0,z1 in extra: c=mix(c,band,AND(gt(Z,z0),lt(Z,z1)))
    t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(back_text(text)); t.image.colorspace_settings.name='Non-Color'; t.extension='CLIP'; cb=n.new('ShaderNodeCombineXYZ'); w=.17 if small else .235; h=w*280/720; zc=a-.085 if refl else a-.055
    l.new(M('ADD',M('DIVIDE',X,w),.5),cb.inputs[0]); l.new(M('ADD',M('DIVIDE',M('SUBTRACT',Z,zc),h),.5),cb.inputs[1]); l.new(cb.outputs[0],t.inputs['Vector']); c=mix(c,(.74,.74,.70),AND(AND(t.outputs[0],lt(Y,.03)),1.0))
    if armband: c=mix(c,(.50,.020,.012),AND(lt(X,-.168),AND(gt(Z,zn-.335),lt(Z,zn-.225))))
    t2=n.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value=9; t2.inputs['Detail'].default_value=6; k=n.new('ShaderNodeMix'); k.data_type='RGBA'; k.blend_type='MULTIPLY'; k.inputs[0].default_value=.55; ins=[i for i in k.inputs if i.type=='RGBA']; l.new(c,ins[0]); rr=n.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position=.3; rr.color_ramp.elements[0].color=(.62,.62,.62,1); rr.color_ramp.elements[1].position=.7; rr.color_ramp.elements[1].color=(1.1,1.1,1.1,1); l.new(tc.outputs['Object'],t2.inputs['Vector']); l.new(t2.outputs[0],rr.inputs[0]); l.new(rr.outputs[0],ins[1]); l.new([o for o in k.outputs if o.type=='RGBA'][0],q.inputs['Base Color'])
    b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.5; b.inputs['Distance'].default_value=.004; t3=n.new('ShaderNodeTexNoise'); t3.inputs['Scale'].default_value=22; t3.inputs['Detail'].default_value=8; l.new(tc.outputs['Object'],t3.inputs['Vector']); l.new(t3.outputs[0],b.inputs['Height']); l.new(b.outputs[0],q.inputs['Normal']); return m
def head(root,c,cap=False,headset=False,turn=0,tone=1.0):
    h=bpy.data.objects.new('H',None); bpy.context.scene.collection.objects.link(h); h.parent=root; h.location=c; h.rotation_euler=(0,0,turn)
    s=Soup(); s.ell((0,0,.02),(.076,.095,.108)); s.ell((0,.035,-.055),(.058,.062,.062)); s.cap((0,-.012,-.06),(0,-.03,-.20),.054,.062); s.ell((-.079,.0,-.005),(.012,.022,.032)); s.ell((.079,.0,-.005),(.012,.022,.032)); s.ell((0,.098,-.012),(.013,.018,.022)); s.make(MT['skin'],h,.007,3)
    s=Soup(); s.ell((0,-.014,.034),(.083,.098,.106)); s.ell((0,-.042,-.02),(.074,.066,.076)); o=s.make(MT['hair'],h,.006,1); t=bpy.data.textures.get('hairt') or bpy.data.textures.new('hairt','CLOUDS'); t.noise_scale=.018; t.noise_depth=2; d=o.modifiers.new('d','DISPLACE'); d.texture=t; d.strength=.010; d.mid_level=.5; d.texture_coords='GLOBAL'
    if cap:
        s=Soup(); s.ell((0,-.004,.062),(.092,.110,.082)); s.cap((-.05,.095,.052),(.05,.095,.052),.022,.022,12,(1,.35)); s.cap((-.035,.135,.045),(.035,.135,.045),.026,.026,12,(1,.25)); s.make(MT[cap if isinstance(cap,str) else 'cap'],h,.007,3); b=Soup(); n=40
        for k in range(n):
            a,a2=2*math.pi*k/n,2*math.pi*(k+1)/n; b.cap((.0925*math.cos(a),-.004+.1105*math.sin(a),.040),(.0925*math.cos(a2),-.004+.1105*math.sin(a2),.040),.0065,.0065,8,(1,1))
        b.make(MT['blk'],h,.0045,1); b=Soup(); b.ell((0,-.004,.145),(.010,.010,.006)); b.make(MT['blk'],h,.003,0); b=Boxes(); b.add((0,-.1165,.040),(.030,.012,.016)); b.make('buckle',MT['wh'],.002).parent=h
    if headset:
        b=Soup(); n=22
        for k in range(n-1): a,a2=math.pi*k/(n-1),math.pi*(k+1)/(n-1); b.cap((.098*math.cos(a),-.005,.022+.120*math.sin(a)),(.098*math.cos(a2),-.005,.022+.120*math.sin(a2)),.011,.011,10)
        b.make(MT['blk'],h,.0045,1)
        for sx in(-1,1): o=cyl(.040,.030,(sx*.094,.0,-.008),MT['blk'],'x',20,.008,'cup'); o.parent=h
        m=Soup(); m.cap((-.10,.02,-.03),(-.07,.10,-.075),.004,.004,8); m.make(MT['blk'],h,.004,0)
    return h
def torso(root,P,m,coat=False,fold=.014,jk={}):
    """P 是关节位置：肩、肘、腕、腰、胸、颈根、髋"""
    MJ=jacket(root,m,P['neck'][2],**jk); s=Soup(); hp,wa,ch,nb=P['hip'],P['waist'],P['chest'],P['neck']; s.ell(hp,(.188,.138,.100)); s.ell(wa,(.186,.132,.17)); s.ell(ch,(.196,.134,.185)); s.cap(wa,ch,.155,.158,16,(1.16,.86)); s.cap(hp,wa,.160,.155,16,(1.16,.86)); s.cap((nb[0],nb[1]-.012,nb[2]-.05),(nb[0],nb[1]-.006,nb[2]+.012),.078,.064)
    for i in(0,1):
        sh,el,wr=P['sh'][i],P['el'][i],P['wr'][i]; s.cap((nb[0]+(sh[0]-nb[0])*.25,nb[1],nb[2]-.02),sh,.058,.068); s.cap(sh,el,.074,.064); s.cap(el,wr,.063,.052); s.cap(wr,Vector(wr)+(Vector(wr)-Vector(el)).normalized()*.010,.050,.048)
    if coat: s.cap(hp,(hp[0],hp[1]+.0,hp[2]-.34),.165,.205,18,(1.08,.80))
    s.make(MJ,root,.011,3,fold)
    if not coat:      # hem band
        b=Soup(); up=(Vector(wa)-Vector(hp)).normalized(); b.cap(Vector(hp)-up*.055,Vector(hp)-up*.020,.170,.172,20,(1.13,.86)); b.make(MJ,root,.010,2)
    k=Soup()
    for i in(0,1): el,wr=Vector(P['el'][i]),Vector(P['wr'][i]); d=(wr-el).normalized(); k.ell(wr+d*.075,(.038,.040,.030)); k.cap(wr+d*.10,wr+d*.155,.024,.016)
    k.make(MT['skin'],root,.009,3); c=Soup(); c.cap((nb[0],nb[1]-.01,nb[2]-.004),(nb[0],nb[1]-.004,nb[2]+.034),.069,.066); c.make(MJ,root,.010,2)
def root_at(x,y,z,rz,sc=1): r=bpy.data.objects.new('P',None); bpy.context.scene.collection.objects.link(r); r.location=(x,y,z); r.rotation_euler=(0,0,rz); r.scale=(sc,)*3; return r
def standing(x,y,z=0,rz=0,m='jk',cap=False,headset=False,turn=0,arms='down',coat=False,sc=1,jk={}):
    mats(); r=root_at(x,y,z,rz,sc); A={'down':([(-.235,-.01,1.14),(.235,-.01,1.14)],[(-.245,.06,.90),(.245,.06,.90)]),'back':([(-.25,-.09,1.15),(.25,-.09,1.15)],[(-.09,-.165,.98),(.09,-.17,1.0)]),'desk':([(-.26,.12,1.16),(.26,.12,1.16)],[(-.22,.36,1.02),(.22,.36,1.02)]),'point':([(-.235,-.01,1.14),(.29,.17,1.30)],[(-.245,.06,.90),(.30,.42,1.38)]),'board':([(-.25,.03,1.13),(.25,.05,1.13)],[(-.10,.27,1.08),(.08,.25,1.10)])}[arms]
    torso(r,dict(hip=(0,0,.95),waist=(0,.0,1.10),chest=(0,.0,1.31),neck=(0,.008,1.51),sh=[(-.188,0,1.43),(.188,0,1.43)],el=A[0],wr=A[1]),m,coat,jk=jk)
    s=Soup()
    for i,sx in enumerate((-1,1)): o=.05*(1 if i else -1)*.8; s.cap((sx*.088,0,.93),(sx*.105,.02+o*.4,.50),.095,.066); s.cap((sx*.105,.02+o*.4,.50),(sx*.11,o,.10),.064,.050)
    s.make(MT['pt'],r,.012,4,.012); s=Soup()
    for i,sx in enumerate((-1,1)): o=.05*(1 if i else -1)*.8; s.cap((sx*.112,o-.03,.045),(sx*.122,o+.15,.04),.046,.040,14,(1,.85))
    s.make(MT['sh'],r,.010,2); head(r,(0,.018,1.665),cap,headset,turn); return r
def seated(x,y,z=0,rz=0,m='jk',cap=False,headset=False,turn=0,lean=.06,reach=.0,sc=1,jk={}):
    mats(); r=root_at(x,y,z,rz,sc); L=lean
    torso(r,dict(hip=(0,0,.57),waist=(0,.01+L*.3,.74),chest=(0,.03+L*.8,.95),neck=(0,.045+L*1.3,1.155),sh=[(-.188,.03+L,1.07),(.188,.03+L,1.07)],el=[(-.255,.13+L,.84),(.255,.13+L,.84)],wr=[(-.17,.36+L+reach,.81),(.18,.38+L+reach,.81)]),m,jk=jk)
    s=Soup()
    for sx in(-1,1): s.cap((sx*.10,.03,.56),(sx*.14,.45,.56),.098,.070); s.cap((sx*.14,.45,.56),(sx*.15,.40,.12),.066,.050)
    s.make(MT['pt'],r,.013,4,.01); s=Soup()
    for sx in(-1,1): s.cap((sx*.15,.37,.05),(sx*.16,.55,.045),.046,.040)
    s.make(MT['sh'],r,.011,2); head(r,(0,.065+L*1.45,1.315),cap,headset,turn)
    b=Boxes(); b.add((0,.12,.44),(.50,.48,.075)); b.add((0,-.190,.775),(.40,.045,.27)); b.add((0,-.185,.60),(.07,.045,.30)); b.add((0,.1,.26),(.06,.06,.32)); [b.add((.17*math.cos(a),.1+.17*math.sin(a),.07),(.32,.05,.045),a) for a in(0,1.257,2.513,3.770,5.027)]; [b.add((sx*.29,.08,.67),(.06,.28,.035)) for sx in(-1,1)]; [b.add((sx*.29,.04,.55),(.035,.05,.22)) for sx in(-1,1)]; o=b.make('chair',MT['blk'],.030); o.parent=r; return r
if __name__=='__main__':
    import sys
    s=reset(1100,620,24,OUT+'/crew.exr'); world((.5,.55,.6),.10); mesh('fl',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[(0,1,2,3)],mat('f',(.2,.2,.2),.5)); bpy.context.scene
    seated(-1.5,0,cap=True,headset=True,turn=.25); seated(-.6,0,m='jk2',headset=True,turn=-.2,lean=.12); standing(.35,0,m='jk',cap=True,arms='back'); standing(1.15,0,m='jk2',coat=True,arms='board',turn=.4); standing(1.9,0,m='dk',arms='point',cap='dk',rz=-.4)
    light('AREA',(0,4,2.4),(.75,.88,1),260,(0,0,1.1),4); light('AREA',(-3,-3,3),(1,.85,.7),40,(0,0,1),2); camera((.2,-4.6,1.5),(.2,0,.95),42); render()
