"""两间屋子：tower 白天的控制塔台，hall 暗的地下指挥大厅。一般由 render.py 调用。
  python rooms.py tower back 2400 44      背景层（人不入镜，但影子和反光都在）
  python rooms.py tower people 2400 44    只有前景的人，透明底
屏幕贴图放在 WE_SCREENS 指的文件夹里，全是 1920×1080 的 PNG：main.png 是正中那块，其余任意命名，轮流贴到小屏上。
正中的屏一定要正对镜头、不被人挡住：网页上活的界面要盖在它上面。"""
import sys,json; from crew import *
ROOM,LAYER,W,SPP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); H=W//2; assert LAYER in('back','people')
s=reset(W,H,SPP,f'{OUT}/{ROOM}-{LAYER}.exr'); FG=[]; SCR={}
IMG={}
def image(p):
    if p not in IMG: IMG[p]=bpy.data.images.load(p)
    return IMG[p]
def smat(p,e=1.4,rough=.22,spec=.5):
    m=bpy.data.materials.new('scr'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; q=n['Principled BSDF']; q.inputs['Base Color'].default_value=(.004,.004,.005,1); q.inputs['Roughness'].default_value=rough; q.inputs['Specular IOR Level'].default_value=spec
    t=n.new('ShaderNodeTexImage'); t.image=image(p); t.extension='EXTEND'; l.new(t.outputs[0],q.inputs['Emission Color']); q.inputs['Emission Strength'].default_value=e; return m
SM={}
def quad(P,m,name='q'):
    """P: bottom-left, bottom-right, top-right, top-left as seen from the front"""
    o=mesh(name,P,[(0,1,2,3)],m); uv=o.data.uv_layers.new(name='UVMap'); [setattr(uv.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]; return o
def screen(p,c,w,h=None,rz=0,tilt=0,e=1.4,bez=.022,dep=.05,m=None,key=None):
    """c centre, rz turn about z, tilt back about x; faces -y"""
    h=h or w*9/16; k=(p,e); SM.setdefault(k,smat(p,e)); from mathutils import Matrix
    M=Matrix.Translation(Vector(c))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(-tilt,4,'X'); P=[M@Vector((x*w/2,0,z*h/2)) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))]; o=quad(P,SM[k],'screen')
    b=Boxes(); t=bez; b.add((0,dep/2+.002,0),(w+2*t,dep,h+2*t),M=M)
    for x in(-1,1): b.add((x*(w/2+t/2),-.006,0),(t,.016,h+2*t),M=M)
    for z in(-1,1): b.add((0,-.006,z*(h/2+t/2)),(w+2*t,.016,t),M=M)
    b.make('bezel',m or MT['bez'],.004)
    if key: SCR[key]=P
    return o
def people(o): FG.append(o); return o
import glob; SD=os.path.abspath(os.environ.get('WE_SCREENS','screens')); MAIN=os.path.join(SD,'main.png'); SIDE=sorted(p for p in glob.glob(SD+'/*.png') if p!=MAIN) or [MAIN]
assert os.path.exists(MAIN),'没有 '+MAIN+'：先用 shoot.py board 把界面导出成 PNG'
NAMES=['A-lift','A-net','A-radar','B-1','A-engine','C-0','B-2']; bd=lambda n:MAIN if n=='main' else SIDE[NAMES.index(n)%len(SIDE)]
mats(); MT['bez']=mat('bez',(.018,.019,.021),.38); MT['pan']=mat('pan',(.50,.52,.51),.55,0,.12,9,.10,dist=.004); MT['panl']=mat('panl',(.66,.67,.65),.5,0,.10,9,.08,dist=.003); MT['steel']=mat('steel',(.12,.13,.14),.45,.6,.1,12,.15,dist=.003); MT['org']=mat('org',(.62,.15,.035),.5,0,.1,14,.15,dist=.002); MT['teal']=mat('tealp',(.09,.20,.21),.5,0,.1,14,.1,dist=.002)
def glow(name,col,e): return mat(name,(0,0,0),.5,emit=col,es=e)
def bake(root):
    """flatten one figure to a single mesh so it can be repeated"""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); inv=root.matrix_world.inverted(); v=[];f=[];mi=[];ms=[]; kids=list(root.children_recursive)
    for o in kids:
        if o.type!='MESH': continue
        e=o.evaluated_get(dg); d=e.to_mesh(); M=inv@o.matrix_world; n=len(v); v+=[tuple(M@q.co) for q in d.vertices]; mt=o.data.materials[0]
        if mt not in ms: ms.append(mt)
        k=ms.index(mt)
        for p in d.polygons: f.append(tuple(n+i for i in p.vertices)); mi.append(k)
        e.to_mesh_clear()
    d=bpy.data.meshes.new('fig'); d.from_pydata(v,[],f); [d.materials.append(m) for m in ms]; d.polygons.foreach_set('material_index',mi); d.polygons.foreach_set('use_smooth',[True]*len(f)); d.update()
    for o in kids+[root]: bpy.data.objects.remove(o,do_unlink=True)
    return d
def put(d,x,y,z,rz=0,sc=1): o=bpy.data.objects.new('p',d); o.location=(x,y,z); o.rotation_euler=(0,0,rz); o.scale=(sc,)*3; bpy.context.scene.collection.objects.link(o); return o
def decal(txt,c,h,rz=0,col=(235,238,236),tilt=0,font=None,e=0,op=.86,track=0):
    from PIL import Image,ImageDraw,ImageFont; from mathutils import Matrix; import hashlib
    f=ImageFont.truetype(font or ttf('raj-700'),150); w=int(sum(f.getlength(ch)+track for ch in txt))+20; im=Image.new('L',(w,170),0); d=ImageDraw.Draw(im); x=10
    for ch in txt: d.text((x,-22),ch,font=f,fill=255); x+=f.getlength(ch)+track
    p=TMP+'/we_dc_'+hashlib.md5((txt+str(track)).encode()).hexdigest()[:8]+'.png'; im.save(p); m=bpy.data.materials.new('dc'); m.use_nodes=True; n=m.node_tree.nodes; q=n['Principled BSDF']; t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p); t.image.colorspace_settings.name='Non-Color'; a=n.new('ShaderNodeMath'); a.operation='MULTIPLY'; a.inputs[1].default_value=op; m.node_tree.links.new(t.outputs[0],a.inputs[0]); m.node_tree.links.new(a.outputs[0],q.inputs['Alpha'])
    k=[(v/255)**2.2 for v in col]; q.inputs['Base Color'].default_value=(*k,1); q.inputs['Roughness'].default_value=.7
    if e: q.inputs['Emission Color'].default_value=(*k,1); q.inputs['Emission Strength'].default_value=e
    W_=h*w/170; M=Matrix.Translation(Vector(c))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(-tilt,4,'X'); return quad([M@Vector((x*W_/2,0,z*h/2)) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))],m,'decal')
def keyboard(B,K,c,rz=0,w=.42):
    B.add(c,(w,.15,.022),rz)
    for r in range(5):
        for k in range(15):
            x,y=(k-7)*w/16,(r-2)*.026; K.add((c[0]+x*math.cos(rz)-y*math.sin(rz),c[1]+x*math.sin(rz)+y*math.cos(rz),c[2]+.015),(w/19,.020,.010),rz)
if ROOM=='tower':
    world((.55,.70,.74),.55); CZ=1.82; cam=Vector((0,-4.25,CZ)); camera(cam,cam+Vector((0,10,0)),27)
    # plan of the glass: three wide panes seen, leaning out at the top
    P=[(-5.7,-3.4),(-5.0,.35),(-3.15,2.15),(3.15,2.15),(5.0,.35),(5.7,-3.4)]; zs,zt=.93,3.50; LE=.46
    def out(p): n=Vector((p[0]*.55,p[1]+1.2)).normalized(); return (p[0]+n[0]*LE,p[1]+n[1]*LE)
    fr=Boxes(); wl=Boxes(); wd=Boxes(); og=Boxes(); st=Boxes(); bk=Boxes()
    def bar(a,b,w,B):      # square bar between two points
        a,b=Vector(a),Vector(b); d=b-a; q=d.to_track_quat('Z','Y').to_matrix().to_4x4(); from mathutils import Matrix; B.add((0,0,0),(w,w,d.length),M=Matrix.Translation((a+b)/2)@q)
    for p in P: q=out(p); bar((*p,zs-.05),(*q,zt+.05),.13,fr); bar((p[0],p[1]-.10,zs),(q[0],q[1]-.10,zt),.05,fr)
    for a,b in zip(P,P[1:]):
        c,d=out(a),out(b); bar((*a,zs),(*b,zs),.10,fr); bar((*c,zt),(*d,zt),.16,fr); k=.885; m1=[a[i]+(c[i]-a[i])*k for i in(0,1)]; m2=[b[i]+(d[i]-b[i])*k for i in(0,1)]; bar((*m1,zs+(zt-zs)*k),(*m2,zs+(zt-zs)*k),.05,fr)
        L=math.dist(a,b); an=math.atan2(b[1]-a[1],b[0]-a[0]); mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; wl.add((mx,my,.46),(L,.10,.92),an); n=max(2,round(L/.9))
        for i in range(n): t=(i+.5)/n; x,y=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t; wd.add((x,y,.42),(L/n-.03,.14,.66),an)
        if L>4: [fr.add((a[0]+(b[0]-a[0])*t+0,a[1]+LE*.5,(zs+zt)/2),(.0001,.0001,.0001)) for t in(.5,)]
    # two mullions divide the wide front pane
    for x in(-1.95,1.95): bar((x,2.15,zs),(x*1.02,2.15+LE,zt),.075,fr)
    fr.make('frames',MT['steel'],.008); wl.make('wall',MT['pan'],.006); wd.make('wallp',MT['panl'],.012)
    # ceiling with beams, ducts, strip lights
    mesh('ceil',[(-7,-6,3.66),(7,-6,3.66),(7,3.2,3.66),(-7,3.2,3.66)],[(3,2,1,0)],MT['pan']); cb=Boxes(); lt=Boxes()
    for x in np.arange(-6,6.1,1.2): cb.add((x,-1.4,3.60),(.09,9,.12))
    for y in(-4.6,-3.0,-1.4,.2,1.8): cb.add((0,y,3.56),(14,.12,.20))
    for x in(-2.4,2.4): lt.add((x,-2.2,3.52),(.10,1.35,.02)); lt.add((x,-.6,3.52),(.10,1.35,.02)); lt.add((x,1.0,3.52),(.10,1.2,.02))
    cb.make('beams',MT['steel'],.01); lt.make('strips',glow('strip',(.86,.97,1),7)); cyl(.15,14,(0,.55,3.34),MT['pan'],'x',28,.0); cyl(.085,14,(0,.22,3.37),MT['org'],'x',24); [cyl(.175,.05,(x,.55,3.34),MT['steel'],'x',28,.006) for x in np.arange(-5,5.1,1.0)]; [cyl(.10,.04,(x,.22,3.37),MT['steel'],'x',24,.004) for x in np.arange(-4.7,5.1,1.0)]; decal('COOLANT RETURN 03',(-1.7,.130,3.365),.075); decal('COOLANT RETURN 03',(2.5,.130,3.365),.075); [decal(t,(x,-1.462,3.56),.11,op=.7) for t,x in(('BAY 03',-1.15),('ENGINE 07  CONTROL',1.0))]
    # floor, dark rubber with seams, catching the window light
    mesh('floor',[(-7,-7,0),(7,-7,0),(7,3.2,0),(-7,3.2,0)],[(0,1,2,3)],mat('rub',(.055,.060,.063),.32,0,.25,7,.2,dist=.004)); [bk.add((x,-2,.001),(.012,10,.004)) for x in np.arange(-6,6.1,.75)]; [bk.add((0,y,.001),(14,.012,.004)) for y in np.arange(-6,3,.75)]
    # one console run along the glass: plinth, top, raised shelf, sloped key panel
    def run(x0,x1,y,rz=0,ox=0,oy=0):
        c,sn=math.cos(rz),math.sin(rz); f=lambda x,yy,z:(ox+x*c-yy*sn,oy+x*sn+yy*c,z); L=x1-x0; m=(x0+x1)/2
        wd.__init__(); wd.add(f(m,y+.33,.36),(L,.52,.72),rz); wd.add(f(m,y+.10,.735),(L,1.0,.045),rz); wd.add(f(m,y+.50,.86),(L,.30,.22),rz); wd.make('desk',MT['panl'],.010)
        og.__init__(); og.add(f(m,y-.402,.735),(L,.012,.030),rz); og.make('edge',MT['org'],.002); st.__init__(); st.add(f(m,y+.06,.10),(L-.1,.02,.16),rz); [st.add(f(x0+k*L/round(L/.62),y+.065,.40),(.012,.02,.60),rz) for k in range(round(L/.62)+1)]; st.make('seams',MT['steel'])
        return f
    ht=Boxes()
    for i,x in enumerate((-1.86,-1.24,-.62,0,.62,1.24)):
        decal(f'03-{"ABCDEF"[i]}',(x+.10,.672,.60),.040,col=(40,44,46),op=.9)
        if i in(1,4): [ht.add((x+.31,.672,.30+k*.032),(.34,.012,.012)) for k in range(9)]
    decal('CABLE  380 V',(0.31,.672,.46),.050,col=(190,60,20),op=.95); decal('KEEP CLEAR',(0.31,.672,.40),.030,col=(40,44,46),op=.9); decal('SIGNAL A / B',(-1.55,.672,.46),.036,col=(40,44,46),op=.9)
    ht.make('vents',MT['blk']); DY=.62; f0=run(-3.0,3.0,DY); fl=run(-1.55,1.55,0,.80,-3.95,-.05); fr_=run(-1.55,1.55,0,-.80,3.95,-.05)
    K=Boxes(); B=Boxes(); LD={c:Boxes() for c in'grw'}
    for f,xs,rz in((f0,(-2.35,-1.38,1.38,2.35),0),(fl,(-.72,.62),.80),(fr_,(-.62,.72),-.80)):
        y0=DY if rz==0 else 0
        for x in xs:
            keyboard(B,K,f(x,y0-.20,.768),rz); B.add(f(x+.32,y0-.20,.764),(.055,.095,.02),rz)
            for r in range(5):
                for k in range(27):
                    if k%9==8: continue
                    p=f(x-.38+k*.029,y0+.345,.788+r*.036); q=R.random(); (LD['g'] if q<.13 else LD['r'] if q<.17 else LD['w'] if q<.31 else B if q<.60 else K).add(p,(.015,.014,.013) if q<.31 else (.020,.022,.020),rz)
            for k in range(6): p=f(x-.30+k*.12,y0+.52,.985); K.add(p,(.030,.030,.030),rz)
            g=f(x-.30,y0+.12,.76); cyl(.022,.03,(g[0],g[1],.775),MT['blk'],n=16); bar((g[0],g[1],.78),(g[0]+.05,g[1]-.16,1.00),.010,B)
    B.make('kb',MT['blk'],.003); K.make('keys',mat('key',(.13,.14,.15),.6)); LD['g'].make('ledg',glow('lg',(.12,1,.50),3.2)); LD['r'].make('ledr',glow('lr',(1,.08,.04),4)); LD['w'].make('ledw',glow('lw',(1,.74,.42),2.4))
    # on the desks: enamel mugs, a red telephone, folders, papers, a clipboard
    en=mat('enamel',(.80,.80,.76),.18); rd=mat('red',(.42,.018,.012),.35); pp=mat('paper',(.72,.71,.66),.9); fo=mat('folder',(.55,.16,.04),.7); fb=mat('folderb',(.07,.16,.19),.7)
    def mug(x,y,z=.758):
        revolve([(0,0),(.040,0),(.041,.004),(.041,.088),(.043,.092),(.038,.092),(.037,.010),(0,.008)],28,en,'mug',True,loc=(x,y,z)); revolve([(.0415,.070),(.0420,.074),(.0420,.081),(.0415,.085)],28,rd,'mugr',True,loc=(x,y,z)); h=Soup()
        for k in range(9): a,b_=-1.2+2.4*k/9,-1.2+2.4*(k+1)/9; h.cap((x+.040+.026*math.cos(a),y,z+.046+.028*math.sin(a)),(x+.040+.026*math.cos(b_),y,z+.046+.028*math.sin(b_)),.0045,.0045,8)
        mesh('handle',h.v,h.f,en,True)
    mug(-1.78,.42); mug(1.82,.38); mug(-.80,.70)
    ph=Boxes(); ph.add((-.86,.50,.785),(.17,.20,.05)); ph.add((-.86,.56,.820),(.15,.08,.03)); ph.make('phone',rd,.012); hs=Soup(); hs.cap((-.945,.50,.845),(-.775,.50,.845),.016,.016,10); hs.ell((-.95,.50,.832),(.026,.030,.018)); hs.ell((-.77,.50,.832),(.026,.030,.018)); mesh('handset',hs.v,hs.f,rd,True); kp=Boxes(); [kp.add((-.89+k%3*.030,.44+k//3*.022,.813),(.018,.014,.008)) for k in range(9)]; kp.make('pad',pp,.001)
    P1=Boxes(); P2=Boxes(); P3=Boxes()
    for x,y,a in((-.55,.42,.12),(-.52,.44,-.06),(.62,.45,.2),(.86,.40,-.15),(1.02,.55,.05),(-2.80,.40,.1)): P1.add((x,y,.7605+R.random()*.002),(.21,.297,.0012),a)
    for x,y,a,k in((.92,.62,.05,3),(-.36,.66,-.12,2)): [ (P2 if j%2 else P3).add((x+R.uniform(-.008,.008),y,.762+j*.012),(.24,.32,.011),a+R.uniform(-.05,.05)) for j in range(k)]
    P1.make('papers',pp); P2.make('fold',fo,.002); P3.make('foldb',fb,.002); ln=Boxes()
    for x,y,a in((-.52,.44,-.06),(.62,.45,.2),(1.02,.55,.05)): [ln.add((x-(-.10+k*.018)*math.sin(a),y+(-.10+k*.018)*math.cos(a),.7632),(.16 if k%4 else .09,.003,.0006),a) for k in range(12)]
    ln.make('lines',MT['steel'])
    # screens: the main one is square to the lens and kept clear
    screen(bd('main'),(0,.78,1.37),1.92,e=1.15,bez=.035,dep=.07,key='main'); bk.add((0,.90,.90),(.30,.10,.30)); bk.add((0,.86,.80),(.9,.34,.03))
    for x,im,rz in((-2.62,'A-net',.10),(-2.02,'A-radar',.03),(-1.38,'A-lift',.0),(1.38,'A-engine',.0),(2.02,'B-1',-.03),(2.62,'A-radar',-.10)): screen(bd(im),(x,1.02,1.185),.56,rz=rz,tilt=.05,e=1.25)
    for sg,ims in((-1,('A-lift','A-net','C-0')),(1,('C-0','B-2','A-net'))):
        for k,im in enumerate(ims): f=fl if sg<0 else fr_; p=f((k-1)*.64,.42,1.19); screen(bd(im),p,.58,rz=.80*-sg*-1 if sg<0 else -.80,tilt=.05,e=1.25)
    # two larger ones hang from the ceiling
    for sg,im in((-1,'B-1'),(1,'A-net')):
        screen(bd(im),(sg*2.86,1.0,2.78),1.34,rz=-sg*.30,tilt=-.13,e=1.2,bez=.03,dep=.07); [bar((sg*2.86+d,1.06,3.10),(sg*2.86+d,1.06,3.62),.035,bk) for d in(-.4,.4)]
    bk.make('blk',MT['blk'],.004)
    # view and light
    VE=.76
    pl=mat('view',(0,0,0),1,spec=0); n=pl.node_tree.nodes; t=n.new('ShaderNodeTexImage'); t.image=image(os.path.abspath(OUT+'/view.png')); t.extension='MIRROR'; pl.node_tree.links.new(t.outputs[0],n['Principled BSDF'].inputs['Emission Color']); n['Principled BSDF'].inputs['Emission Strength'].default_value=VE
    D=14; ww=D*36/27*.93*20.5/16.2; hh=ww/2.2; hv=json.load(open(OUT+'/day-window.json',encoding='utf-8'))['b'][1]; o=quad([(-ww*.8,D-4.25,CZ-hh*(1-hv)),(ww*.8,D-4.25,CZ-hh*(1-hv)),(ww*.8,D-4.25,CZ+hh*hv),(-ww*.8,D-4.25,CZ+hh*hv)],pl,'view'); o.visible_diffuse=False
    for i,c in enumerate(((-.3,0),(1.3,0),(1.3,1),(-.3,1))): o.data.uv_layers[0].data[i].uv=c
    for a,b in zip(P,P[1:]):
        c=((a[0]+b[0])/2,(a[1]+b[1])/2); nn=Vector((c[0]*.55,c[1]+1.2)).normalized(); l=light('AREA',(c[0]+nn[0]*.9,c[1]+nn[1]*.9,2.6),(.80,.95,1),100*math.dist(a,b)/3,(c[0]-nn[0]*2.2,c[1]-nn[1]*2.2,.7),math.dist(a,b)*.72); l.visible_camera=False; l.visible_glossy=False
    light('SUN',(0,0,9),(1,.93,.80),3.2,(-3.4,-6.8,2.2),.012); light('AREA',(0,-4.9,2.9),(1,.92,.82),14,(0,0,1),2.5).visible_camera=False
    # crew
    for x,k in((-2.28,dict(m='jk',headset=True,turn=.18,cap=True)),(-1.36,dict(m='jk2',headset=True,turn=-.10,lean=.10)),(2.30,dict(m='jk2',headset=True,turn=.10,lean=.12)),(1.40,dict(m='jk',cap=True,headset=True,turn=-.22,lean=.04))): people(seated(x,-.12,rz=R.uniform(-.05,.05),**k))
    people(standing(1.24,-2.05,rz=.10,m='dk',cap='dk',arms='back',turn=.16,sc=1.03,jk=dict(armband=True,small=True,text=DUTY)))
else:
    world((.05,.10,.14),.05); cam=Vector((0,-2.6,3.05)); camera(cam,cam+Vector((0,10,0)),30); HW,HY,HZ=15.5,24.0,9.6
    wall=mat('wall',(.030,.036,.044),.55,0,.12,3,.2,dist=.01); wl=Boxes(); st=Boxes(); fl=Boxes(); lt=Boxes(); l2=Boxes(); og=Boxes()
    wl.add((0,HY+.3,HZ/2),(HW*2.2,.5,HZ+4)); [wl.add((sx*(HW+.3),10,HZ/2-1),(.5,34,HZ+4)) for sx in(-1,1)]; wl.add((0,10,HZ+.4),(HW*2.2,34,.5))
    # main wall screens, centre one square to the lens
    SY=HY-1.6; screen(bd('main'),(0,SY,4.75),11.4,e=1.5,bez=.16,dep=.35,key='main'); screen(bd('A-net'),(-11.15,SY-1.55,4.85),8.6,rz=.42,e=1.5,bez=.12,dep=.3); screen(bd('B-1'),(11.15,SY-1.55,4.85),8.6,rz=-.42,e=1.5,bez=.12,dep=.3)
    st.add((0,SY+.1,1.15),(12.4,.5,.55)); st.add((0,SY+.1,8.45),(12.4,.6,.5)); [st.add((x,SY+.35,4.5),(.5,.5,HZ)) for x in(-6.25,6.25)]; lt.add((0,SY-.20,1.44),(11.6,.03,.035)); lt.add((0,SY-.26,8.18),(11.6,.03,.05))
    # stepped floor, rows of desks, centre aisle
    rows=[(1.2,.95),(3.9,.70),(6.6,.45),(9.3,.20),(12.0,-.05),(14.7,-.30)]; fm=mat('flr',(.030,.034,.040),.24,0,.2,4,.2,dist=.004); mesh('fl0',[(-HW,-6,-.32),(HW,-6,-.32),(HW,HY,-.32),(-HW,HY,-.32)],[(0,1,2,3)],fm)
    for y,z in rows: fl.add((0,y+.2,z-1),(HW*2,2.7,2)); lt.add((-1.55,y+1.56,z+.012),(.9,.03,.02)); lt.add((1.55,y+1.56,z+.012),(.9,.03,.02))
    fl.add((0,-3.2,.70),(HW*2,6.2,1)); fl.make('steps',fm,.02)
    B=Boxes(); K=Boxes(); dk=Boxes(); FR=[]; r2=random.Random(4); names=['A-engine','A-lift','A-radar','A-net','B-1','B-2','C-0']
    fig=[bake(seated(0,0,**k)) for k in(dict(m='jk',cap=True,headset=True,lean=.07,turn=.1),dict(m='jk2',headset=True,lean=.12,turn=-.18),dict(m='dk',cap='dk',headset=True,lean=.03,turn=.25),dict(m='jk',headset=True,lean=.15,turn=-.05,reach=.06))]; stf=[bake(standing(0,0,**k)) for k in(dict(m='dk',cap='dk',arms='back'),dict(m='jk',cap=True,arms='board'),dict(m='jk2',arms='down',coat=True))]
    for ri,(y,z) in enumerate(rows):
        for sx in(-1,1):
            n=5; x0,x1=1.35,11.9; dk.add((sx*(x0+x1)/2,y+1.02,z+.74),(x1-x0,.95,.05)); dk.add((sx*(x0+x1)/2,y+1.42,z+.45),(x1-x0,.10,.95)); dk.add((sx*(x0+x1)/2,y+1.40,z+.98),(x1-x0,.26,.10)); og.add((sx*(x0+x1)/2,y+.542,z+.74),(x1-x0,.012,.030)); l2.add((sx*(x0+x1)/2,y+1.475,z+.90),(x1-x0,.012,.018))
            for k in range(n+1): dk.add((sx*(x0+(x1-x0)*k/n),y+1.0,z+.38),(.06,.9,.72))
            for k in range(n):
                x=sx*(x0+(x1-x0)*(k+.5)/n)
                for d,rz in((-.56,.20),(.0,0),(.56,-.20)): screen(bd(r2.choice(names)),(x+d,y+1.22+abs(d)*-.10,z+1.19),.54,rz=rz,tilt=.06,e=1.7,bez=.014,dep=.035)
                if ri<4: keyboard(B,K,(x,y+.78,z+.775))
                if r2.random()<.94:
                    q=(x+r2.uniform(-.12,.12),y+.18+r2.uniform(-.05,.05),z,r2.uniform(-.12,.12),r2.uniform(.96,1.04)); o=put(r2.choice(fig),*q)
                    if ri==0: people(o)
    dk.make('desk',mat('hd',(.10,.115,.13),.45,0,.1,8,.12,dist=.003),.010); B.make('kb',MT['blk'],.002); K.make('keys',mat('key',(.13,.14,.15),.6)); og.make('edge',MT['org'],.002)
    for x,y,z,rz,k in((-1.0,6.1,.45,.05,0),(.35,9.6,.20,-.25,1),(-.25,9.2,.20,.55,2),(.9,14.9,-.30,.2,0),(6.7,13.4,-.05,.3,1),(-8.2,8.0,.45,-.2,2),(-6.1,17.4,-.32,.0,0),(4.0,17.2,-.32,.3,2),(4.7,17.4,-.32,-.4,1),(-4.2,5.35,.70,-.15,1),(5.6,8.05,.45,.3,0),(8.8,5.3,.70,.1,2),(-9.6,10.7,.20,.1,0),(2.6,10.75,.20,-.3,2),(-3.4,13.45,-.05,.2,1),(9.6,13.4,-.05,0,0),(-1.9,19.2,-.32,.2,1),(-7.0,19.6,-.32,-.1,0),(7.6,19.4,-.32,.2,0),(8.4,19.0,-.32,-.3,2)): put(stf[k],x,y,z,rz)
    people(standing(-1.02,1.02,.95,.04,m='dk',cap='dk',arms='back',sc=1.04,jk=dict(armband=True,small=True,text=DUTY)))
    for sx in(-1,1):
        for y in np.arange(-2,24,3.0): st.add((sx*(HW-.15),y,HZ/2-.5),(.5,.55,HZ+2)); st.add((sx*(HW-.05),y+1.5,HZ/2),(.2,2.2,HZ-3.2))
    # ceiling: deep ribs and long tubes running to the screen
    for y in np.arange(-4,24,2.0): st.add((0,y,HZ-.15),(HW*2,.35,.9))
    for x in(-10.5,-6.3,-2.1,2.1,6.3,10.5): lt.add((x,10,HZ-.66),(.10,27,.05)); st.add((x,10,HZ-.60),(.26,27.4,.08))
    for x in(-8.4,8.4): cyl(.32,30,(x,9,HZ-1.05),MT['steel'],'y',26)
    wl.make('walls',wall); st.make('steel',MT['steel'],.01); lt.make('tubes',glow('tube',(.72,.93,1),4.2)); l2.make('leds',glow('tube2',(.25,.72,.80),2.6))
    light('AREA',(0,SY-1.2,5),(.60,.80,1),520,(0,4,1),9).visible_camera=False; light('AREA',(0,6,HZ-1.6),(.62,.85,1),430,(0,6.1,0),12).visible_camera=False; light('AREA',(6,-5,6),(1,.78,.55),110,(0,3,1.2),3).visible_camera=False
import json; bpy.context.view_layer.update(); json.dump({k:[project(p)[:2] for p in P_] for k,P_ in SCR.items()},open(f'{OUT}/{ROOM}.json','w',encoding='utf-8')); print(json.load(open(f'{OUT}/{ROOM}.json',encoding='utf-8')))
dc=s.camera.data; dc.dof.use_dof=True; dc.dof.focus_distance=5.03 if ROOM=='tower' else 21; dc.dof.aperture_fstop=2.0 if ROOM=='tower' else 1.5
def tree(o): return [o]+list(o.children_recursive)
F=set(q for o in FG for q in tree(o))
if LAYER=='back':
    for o in F: o.visible_camera=False
elif LAYER=='people':
    s.render.film_transparent=True
    for o in s.collection.all_objects:
        if o not in F: o.visible_camera=False
render()
