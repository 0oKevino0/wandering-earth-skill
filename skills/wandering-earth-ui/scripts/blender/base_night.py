"""夜里的冰原：点着的发动机、运输车队、走路的人。python base_night.py <宽> <采样>
环境变量 WE_HERO=机器.py:函数 把发动机换成自己搭的机器，WE_HERO_HIGH 多高，WE_HERO_TURN 转几度"""
import sys,json; from lib import *
NAME=os.environ.get('WE_TRUCK','移山工坊|YISHAN WORKS').split('|')
W=int(sys.argv[1]);H=round(W/2.2);SPP=int(sys.argv[2])
s=reset(W,H,SPP,OUT+'/night.exr'); s.cycles.max_bounces=4
world((.10,.17,.27),.05)
E0=(1050,7600)          # engine axis
def road(y): return 14*np.sin(y/170)+ (y/900)**2*160 -1.5
def gh(x,y):
    d=np.abs(x-road(y)); base=(fbm(x/900,y/900,5,1)-.5)*150*np.clip((d-60)/900,0,1)+(fbm(x/60,y/60,5,2)-.5)*9*np.clip((d-9)/50,0,1)
    berm=1.5*np.exp(-((d-9.6)/2.0)**2)*(.5+fbm(x/3,y/3,4,3)); rough=(fbm(x/2.2,y/2.2,5,4)-.5)*.55*np.clip((d-6)/4,0,1); rut=-.05*np.exp(-((d%3.4-1.7)/.35)**2)*(d<6)
    return base+berm+rough+rut
snow=mat('snow',(.62,.68,.76),.75,0,.5,1.4,.12,dist=.12); ice=mat('ice',(.10,.125,.15),.42,0,.5,9,.35,dist=.02)
def icemix():
    n=ice.node_tree.nodes;l=ice.node_tree.links;p=n['Principled BSDF']; g=n.new('ShaderNodeNewGeometry'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.22,1); l.new(g.outputs['Position'],mp.inputs[0])
    t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.75; t.inputs['Detail'].default_value=9; t.inputs['Roughness'].default_value=.7; l.new(mp.outputs[0],t.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.47; r.color_ramp.elements[1].position=.60; r.color_ramp.elements[0].color=(.085,.105,.125,1); r.color_ramp.elements[1].color=(.50,.56,.62,1); l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],p.inputs['Base Color'])
    q=n.new('ShaderNodeMapRange'); q.inputs[1].default_value=.46; q.inputs[2].default_value=.6; q.inputs[3].default_value=.24; q.inputs[4].default_value=.8; l.new(t.outputs[0],q.inputs[0]); l.new(q.outputs[0],p.inputs['Roughness'])
icemix()
# ground, spacing grows with distance
yy=np.concatenate([np.linspace(-6,60,330),np.geomspace(60.3,16000,430)])
tt=np.linspace(-1,1,760); X=np.sign(tt)*np.abs(tt)**1.9; Yg=np.repeat(yy[:,None],760,1); half=np.clip(yy*1.0+26,26,15000)[:,None]; Xg=road(Yg)*(1)+X[None]*half
grid(Xg,Yg,gh(Xg,Yg),snow)
ry=np.concatenate([np.linspace(-6,60,200),np.geomspace(60.5,4000,260)]); RX=np.linspace(-7,7,60); ry2=np.repeat(ry[:,None],60,1); rx=road(ry2)+RX[None]
grid(rx,ry2,(fbm(rx/1.2,ry2/6,4,9)-.47)*.035+.045+ -.04*np.exp(-((np.abs(RX[None])%3.4-1.7)/.4)**2),ice)
# ---------- engine (own design: sixteen leaning piers around a throat, on three terraces)
steel=mat('steel',(.10,.115,.13),.55,.5,.4,.02,.45,dist=6,streak=True); dark=mat('dark',(.045,.05,.055),.6,.4,.3,.03,.4,dist=4)
rime=mat('rime',(.42,.48,.55),.8,0,.4,.02,.25,dist=5); hot=mat('hot',(.1,.2,.4),.5,0,emit=(.20,.52,1.0),es=16); warm=mat('warm',(1,.6,.3),.5,emit=(1,.55,.22),es=22); cool=mat('cool',(1,1,1),.5,emit=(.65,.85,1),es=12); redl=mat('redl',(1,0,0),.5,emit=(1,.06,.02),es=60)
ex,ey=E0; base=-60
G=Boxes();D=Boxes();Lw=Boxes();Lc=Boxes();Lr=Boxes();Rm=Boxes()
HERO=os.environ.get('WE_HERO')
if HERO:                 # 自己的机器当主角：没有喷流，靠脚下一圈泛光灯和身上的窗照亮
    high,turn=float(os.environ.get('WE_HERO_HIGH') or 2750),float(os.environ.get('WE_HERO_TURN') or 205); paint_={n:mat('h-'+n,c,.55,.35,.4,.02,.45,dist=6,streak=True) for n,c in dict(steel=(.13,.145,.16),dark=(.05,.055,.06),white=(.34,.37,.40),orange=(.42,.12,.03),rust=(.22,.08,.04),concrete=(.16,.17,.18)).items()}
    foot=hero(HERO,(ex,ey,base+70),high,turn,paint_,lamps=(Lw,Lc,Lr)); revolve([(foot*1.2,-20),(foot*1.16,30),(foot*1.04,34),(foot*1.02,70),(0,70)],64,steel,'pad',loc=(ex,ey,base))
    for k in range(int(foot/5)): a=math.pi*(1+k/int(foot/5)); Lw.add((ex+foot*1.17*math.cos(a),ey+foot*1.17*math.sin(a),base+40),(3,4,2.6),a)
    for a,c,e in((3.5,(1,.72,.44),1.0),(4.2,(.62,.80,1),.8),(5.1,(.62,.80,1),1.1),(5.9,(1,.72,.44),1.2)): light('SPOT',(ex+foot*1.5*math.cos(a),ey+foot*1.5*math.sin(a),base+60),c,e*high**2*26,(ex,ey,base+high*.55),20,1.15,.8)
else:
    tiers=[(2350,0),(2300,210),(1980,260),(1930,430),(1560,480),(1500,690),(1120,760),(1060,980),(700,1050),(640,1330),(560,1360),(560,1700),(640,1760),(640,1830),(470,1840)]
    revolve(tiers,48,steel,'body',loc=(ex,ey,base))
    revolve([(470,1840),(330,1500),(300,1300)],48,hot,'throat',loc=(ex,ey,base))
    pier=[(1980,0),(1980,560),(1420,820),(1010,1300),(760,2020),(690,2230),(560,2230),(600,1900),(650,1400),(900,800),(1000,0)]
    for i in range(16):
        a=2*math.pi*(i+.5)/16; o=prism(pier,95,steel,'y','pier',loc=(ex,ey,base),rot=(0,0,a))
        o2=prism([(r+14,z+6) if k<6 else (r,z) for k,(r,z) in enumerate(pier)],38,dark,'y','spine',loc=(ex,ey,base),rot=(0,0,a))
        cs,sn=math.cos(a),math.sin(a)
        if sn>.3: continue
        for k in range(420):
            t=R.random(); z=t*2200
            rs=np.interp(z,[0,560,820,1300,2020,2230],[1980,1980,1420,1010,760,690]); off=R.choice((-1,1))*50; r=rs-R.uniform(8,150)
            c=(ex+r*cs-off*sn,ey+r*sn+off*cs,base+z); G.add(c,(R.uniform(10,60),R.uniform(6,22),R.uniform(8,50)),a)
            if R.random()<.10: (Lw if R.random()<.7 else Lc).add((c[0],c[1]-14,c[2]),(R.uniform(2,6),5,2.6),a)
        for k in range(46):
            z=60+k*46; rs=np.interp(z,[0,560,820,1300,2020,2230],[1980,1980,1420,1010,760,690])+20
            if k%2==0: Lc.add((ex+rs*cs,ey+rs*sn,base+z),(3,3,2.2),a)
        for k in range(22):   # cross ribs on the piers
            z=80+k*98; rs=np.interp(z,[0,560,820,1300,2020,2230],[1980,1980,1420,1010,760,690])
            G.add((ex+(rs-40)*cs,ey+(rs-40)*sn,base+z),(130,122,20),a)
        Lr.add((ex+700*cs,ey+700*sn,base+2250),(14,14,14))
    for r,z0,n in((2325,30,1500),(1955,280,1200),(1530,500,900),(1090,780,650),(670,1070,420)):
        for k in range(n):
            a=R.uniform(math.pi,2*math.pi); z=z0+R.random()*190; h=R.uniform(10,90); w=R.uniform(12,80)
            c=(ex+(r+4)*math.cos(a),ey+(r+4)*math.sin(a),base+z); (G if R.random()<.7 else D).add(c,(R.uniform(12,46),w,h),a)
            if R.random()<.13:
                q=(ex+(r+30)*math.cos(a),ey+(r+30)*math.sin(a),base+z0+round((z-z0)/38)*38); (Lw if R.random()<.8 else Lc).add(q,(4,R.uniform(2,9),2.4),a)
        for k in range(int(r/7)):   # walkway lamps, one level per terrace
            a=math.pi*(1+k/(r/7)); Lw.add((ex+(r+34)*math.cos(a),ey+(r+34)*math.sin(a),base+z0+12),(3,4,2.6),a); 
            if k%3==0: Lc.add((ex+(r+34)*math.cos(a),ey+(r+34)*math.sin(a),base+z0+108),(3,7,2),a)
        for k in range(int(n/3)):   # snow lying on the ledges
            a=math.pi+math.pi*k/(n/3); Rm.add((ex+(r-20)*math.cos(a),ey+(r-20)*math.sin(a),base+z0+(182 if r>1200 else 205)+R.uniform(-4,8)),(70,math.pi*r/(n/3)*1.1,R.uniform(10,26)),a)
    for z in(1400,1500,1600,1680):
        for k in range(60):
            a=math.pi+math.pi*k/60; G.add((ex+566*math.cos(a),ey+566*math.sin(a),base+z),(26,22,60),a)
G.make('greeb',steel); D.make('greebd',dark); Rm.make('rime',rime)
# ---------- mid ground: a buried city block, pylons, gantries along the road
bl=mat('bld',(.10,.115,.13),.75,.1,.6,.045,.95,dist=2.5,streak=True); B=Boxes(); Bs=Boxes(); ICE=[]
def tower(x,y,w,d,h,rz):
    g=float(gh(np.array([x*1.]),np.array([y*1.]))[0]); B.add((x,y,g+h/2-12),(w,d,h),rz); Bs.add((x,y,g+h-12+1.5),(w*1.02,d*1.02,4),rz,.94)
    for f in range(int(h/9)):
        B.add((x,y,g-8+f*9),(w+1.8,d+1.8,2.0),rz)
    for q in range(int(w/7)):
        B.add((x-w/2*math.cos(rz)*0+(-w/2+3.5+q*7)*math.cos(rz)+(d/2)*math.sin(rz),y+(-w/2+3.5+q*7)*math.sin(rz)-(d/2)*math.cos(rz),g+h/2-14),(1.3,2.4,h-6),rz)
    for q in range(5): B.add((x+R.uniform(-w,w)*.4,y+R.uniform(-d,d)*.3,g+h-10),(R.uniform(4,16),R.uniform(4,12),R.uniform(6,26)),rz)
    ICE.append((x,y-d*.4,g,w,d))
for k in range(46):
    side=-1 if k%5<3 else 1; y=R.uniform(900,3600); x=float(road(np.array(y)))+side*(R.uniform(150,1500)*(y/2200)**.6)
    tower(x,y,R.uniform(26,60),R.uniform(24,46),R.choice((45,70,95,140,190,240))*R.uniform(.8,1.2),R.uniform(-.3,.3))

for (x,y,g,w,d) in ICE:     # drifts heaped against the walls
    n=26; a,b=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,n)); r2=np.sqrt(a*a+b*b); h=R.uniform(9,30)
    grid(x+a*w*1.7,y+b*d*1.7,g-6+h*np.clip(1-r2,0,1)**1.3*(.6+.8*fbm(a*2+x,b*2+y,4,5)),snow)
B.make('city',bl); Bs.make('citysnow',snow)
P=Boxes(); pm=mat('pole',(.09,.09,.09),.5,.7)
for k in range(26):
    y=22+k*38; x=float(road(np.array(float(y))))+9.4
    P.add((x,y,4.6),(.22,.22,9.6)); P.add((x-1.4,y,9.3),(3,.18,.18)); P.add((x-2.6,y,9.2),(.95,.42,.16)); P.add((x,y,.5),(.8,.8,1.3))
    Lw.add((x-2.6,y,9.10),(.8,.34,.05))
    if k<9: light('SPOT',(x-2.6,y,9.0),(1,.56,.22),2600,(x-4.2,y,0),.25,2.3,.9)
P.make('poles',pm,.02); Lw.make('Lw',warm); Lc.make('Lc',cool); Lr.make('Lr',redl)
# ---------- trucks (own design)
paint=mat('paint',(.34,.36,.36),.55,.25,.35,1.2,.5,dist=.01,streak=True); org=mat('org',(.52,.14,.035),.5,.1,.35,1.2,.45,dist=.01,streak=True); rub=mat('rub',(.02,.02,.02),.85,0,.5,6,.3,dist=.03); blk=mat('blk',(.03,.032,.035),.45,.5,.2,3,.4,dist=.01); gls=mat('gls',(.01,.014,.02),.08); taill=mat('taill',(1,0,0),.4,emit=(1,.035,.01),es=45); headl=mat('headl',(1,1,1),.4,emit=(1,.86,.66),es=70); amb=mat('amb',(1,.5,0),.4,emit=(1,.42,.05),es=60); wht=mat('wht',(.6,.63,.66),.5,0,.3,2,.3,dist=.01)
def truck(y,dx,rz=0,cargo=True,away=True):
    x=float(road(np.array(float(y))))+dx; root=bpy.data.objects.new('T',None); s.collection.objects.link(root); root.location=(x,y,.03); root.rotation_euler=(0,0,rz+(0 if away else math.pi)-math.atan((float(road(np.array(y+1.)))-float(road(np.array(y-1.))))/2))
    def put(o): o.parent=root; return o
    # chassis, +y is forward, rear at y=-6
    c=Boxes(); c.add((0,0,1.35),(1.5,12,.5)); c.add((0,-5.9,1.25),(3.0,.25,.42)); c.add((-1.35,0,1.2),(.5,3.2,.75)); c.add((1.35,0,1.2),(.5,3.2,.75))
    for yy_ in(-5.0,-3.2,-1.4): c.add((0,yy_,1.0),(2.6,.35,.35))
    c.add((0,6.35,1.0),(3.1,.5,.7)); c.add((-1.2,-6.05,.75),(.7,.05,.6)); c.add((1.2,-6.05,.75),(.7,.05,.6)); put(c.make('ch',blk,.03))
    for yy_ in(-4.7,-3.0,2.0,4.6):
        for sx in(-1,1):
            w=put(revolve([(0,-.32),(.45,-.32),(.5,-.2),(.62,-.3),(.86,-.29),(.92,-.18),(.92,.18),(.86,.29),(.62,.3),(.5,.2),(.45,.32),(0,.32)],28,rub,'wh',smooth=False,loc=(sx*1.32,yy_,.92),rot=(0,math.pi/2,0)))
    cab=[(3.1,1.6),(3.1,4.05),(3.6,4.35),(5.2,4.35),(6.1,3.2),(6.55,2.7),(6.55,1.5),(6.2,1.3),(3.1,1.3)]
    put(prism(cab,2.9,paint,'x','cab',.05)); put(prism([(5.32,4.12),(6.0,3.28),(6.06,3.33),(5.38,4.17)],2.5,gls,'x','ws')); 
    for sx in(-1,1): put(prism([(4.3,3.1),(4.3,4.0),(5.15,4.0),(5.75,3.2),(5.75,3.1)],.04,gls,'x','sw',loc=(sx*1.46,0,0)))
    rk=Boxes(); rk.add((0,3.3,4.62),(2.7,.5,.14)); rk.add((0,2.75,3.1),(2.7,.35,2.6)); rk.add((1.0,2.75,4.9),(.24,.24,1.4)); put(rk.make('rk',blk,.03))
    if cargo:
        L=8.2; oct_=[(-1.45,1.75),(-1.45,3.95),(-1.1,4.3),(1.1,4.3),(1.45,3.95),(1.45,1.75),(1.2,1.62),(-1.2,1.62)]
        put(prism(oct_,L,org if cargo=='o' else paint,'y','cont',.05,loc=(0,-1.75,0))); rb=Boxes()
        for k in range(7): rb.add((-1.5,-5.6+k*1.28,2.85),(.12,.16,2.1)); rb.add((1.5,-5.6+k*1.28,2.85),(.12,.16,2.1)); rb.add((0,-5.6+k*1.28,4.34),(2.2,.16,.10))
        rb.add((0,-5.9,2.95),(.06,.12,2.4)); rb.add((-.45,-5.93,2.95),(.07,.07,2.3)); rb.add((.45,-5.93,2.95),(.07,.07,2.3)); rb.add((0,-5.9,1.72),(2.6,.12,.14)); put(rb.make('rb',blk,.015))
        if y<60:
            def txt(t,font,size,loc,mt):
                cu=bpy.data.curves.new('t','FONT'); cu.body=t; cu.font=bpy.data.fonts.load(ttf(font),check_existing=True); cu.size=size; cu.align_x='CENTER'; cu.extrude=.004; cu.materials.append(mt); q=bpy.data.objects.new('t',cu); s.collection.objects.link(q); q.location=loc; q.rotation_euler=(math.pi/2,0,0); put(q)
            txt('07','din-700',.80,(-.95,-5.925,2.95),wht); txt(NAME[0],'protest-revolution' if NAME[0].isascii() else 'zhi-mang-xing',min(.46,2.5/len(NAME[0])) if NAME[0].isascii() else .66,(.95,-5.925,3.42),wht); txt(NAME[1],'raj-700',.145,(.95,-5.925,3.16),wht); txt('NON-LOAD','raj-700',.15,(.95,-5.925,2.25),wht)
            hz=Boxes()
            for k in range(10): hz.add((-1.35+k*.3,-6.035,1.02),(.13,.02,.10),0)
            put(hz.make('hz',mat('yel',(.75,.42,.05),.5,0,.3,3,.3,dist=.01)))
            hg=Boxes()
            for hh in(2.15,2.85,3.6):
                for sx in(-1,1): hg.add((sx*1.3,-5.95,hh),(.3,.10,.09)); hg.add((sx*.3,-5.95,hh),(.36,.08,.06))
            hg.add((-.45,-6.0,2.6),(.09,.10,.5)); hg.add((.45,-6.0,2.6),(.09,.10,.5)); hg.add((-1.5,-5.9,1.75),(.1,.5,.6)); put(hg.make('hg',blk,.012))
        d=Boxes(); d.add((-.90,-5.88,2.95),(1.0,.05,2.0)); d.add((.90,-5.88,2.95),(1.0,.05,2.0)); put(d.make('dr',org if cargo=='o' else paint,.02))
        sn=Boxes(); 
        for k in range(12): sn.add((R.uniform(-.8,.8),-5.4+k*.7,4.36),(R.uniform(.8,1.8),R.uniform(.6,1.1),R.uniform(.06,.16)),0,.7)
        put(sn.make('sn',snow,.03))
    t=Boxes(); 
    for sx in(-1,1): t.add((sx*1.22,-6.04,1.27),(.42,.05,.17)); t.add((sx*1.25,-5.93,4.12),(.16,.05,.08))
    put(t.make('tl',taill)); h=Boxes()
    for sx in(-1,1): h.add((sx*1.05,6.62,1.75),(.5,.05,.2)); h.add((sx*.8,3.58,4.62),(.5,.05,.12))
    put(h.make('hl',headl)); a=Boxes(); a.add((0,3.3,4.76),(.6,.25,.14)); put(a.make('am',amb))
    bpy.context.view_layer.update()
    for sx in(-1.05,1.05):
        q=root.matrix_world@Vector((sx,6.8,1.75)); tg=root.matrix_world@Vector((sx*1.5,30,.2)); light('SPOT',q,(1,.84,.62),7000 if away else 2600,tg,.12,.7,.7)
    q=root.matrix_world@Vector((0,-6.5,1.3)); light('POINT',q,(1,.05,.02),55 if y<60 else 90,None,.3)
    return root
truck(36,2.9,0,'o'); truck(70,3.0,0,True); truck(108,2.9,0,'o'); truck(165,2.8); truck(235,2.6); truck(330,2.6); truck(450,2.6); truck(620,2.6)
truck(128,-3.2,0,True,False); truck(210,-3.0,0,'o',False); truck(400,-3.0,0,True,False)
# ---------- people
suit=mat('suit',(.30,.10,.03),.7,.05,.3,9,.35,dist=.01); suit2=mat('suit2',(.16,.17,.18),.7,.05,.3,9,.35,dist=.01)
import crew; Soup=crew.Soup; crew.mats()
hel=mat('hel',(.62,.63,.61),.32,0,.1,20,.12,dist=.002); hel2=mat('hel2',(.50,.13,.025),.34,0,.1,20,.12,dist=.002); pkm=mat('pkm',(.095,.105,.115),.7,0,.3,22,.22,dist=.004); hose=mat('hose',(.03,.032,.035),.5); rl=mat('rl',(0,0,0),.5,emit=(1,.05,.02),es=26); wl=mat('wl',(0,0,0),.5,emit=(1,.9,.72),es=14)
def person(x,y,face=0,m=None,stride=.25,lampt=None,arm=.2,kind='suitO',sc=.97):
    z=float(gh(np.array([x*1.]),np.array([y*1.]))[0])+.02; z=max(z,.05); r=crew.root_at(x,y,z-.02,face,sc); st=stride*.55; S=Soup()
    for sx,o_ in((-1,st),(1,-st)):
        S.cap((sx*.105,0,.95),(sx*.130,o_*.45+.03,.53),.142,.116); S.cap((sx*.130,o_*.45+.03,.53),(sx*.138,o_-.02,.17),.116,.104); S.ell((sx*.131,o_*.45+.045,.53),(.122,.125,.10))
    S.ell((0,0,1.00),(.215,.172,.15)); S.cap((0,0,1.02),(0,.005,1.38),.178,.196,18,(1.10,.88)); S.ell((0,.0,1.45),(.245,.185,.20)); S.cap((0,.005,1.56),(0,.01,1.70),.150,.128)
    for sx,o_ in((-1,-1),(1,1)): sh,el,wr=(sx*.245,0,1.555),(sx*.325,-.045+.05*o_*stride*4*.25,1.27),(sx*.318,.105+.10*o_*stride,1.035); S.cap((sx*.12,0,1.58),sh,.105,.108); S.cap(sh,el,.104,.088); S.cap(el,wr,.090,.074)
    MJ=crew.jacket(r,kind,1.655,extra=((.335,.375),)); S.make(MJ,r,.013,3,.020)
    G=Soup()
    for sx,o_ in((-1,-1),(1,1)): w=(sx*.318,.105+.10*o_*stride,1.035); G.cap(w,(w[0],w[1]+.012,w[2]-.03),.082,.078); G.ell((w[0]*.995,w[1]+.03,w[2]-.095),(.050,.062,.066)); G.cap((w[0]*.99,w[1]+.035,w[2]-.11),(w[0]*.98,w[1]+.055,w[2]-.165),.042,.030)
    for sx,o_ in((-1,st),(1,-st)): lift=.05 if o_<0 else 0; G.cap((sx*.138,o_-.02,.20),(sx*.139,o_-.03,.10),.116,.108); G.cap((sx*.139,o_-.055,.075+lift),(sx*.150,o_+.155,.068),.086,.078,16,(1,.85))
    for k in range(26):
        a,a2=6.2832*k/26,6.2832*(k+1)/26; G.cap((.222*math.cos(a),.004+.180*math.sin(a),1.045),(.222*math.cos(a2),.004+.180*math.sin(a2),1.045),.026,.026,8)
    G.make(pkm,r,.011,2,.004)
    HM=hel if kind=='suitO' else hel2; H_=Soup(); H_.ell((0,.012,1.865),(.158,.172,.170)); H_.cap((0,.0,1.745),(0,.005,1.80),.140,.150); H_.make(HM,r,.009,2)
    R_=Soup()
    for zz,rr,th in((1.735,.150,.022),(1.905,.1645,.010)):
        for k in range(30): a,a2=6.2832*k/30,6.2832*(k+1)/30; R_.cap((rr*math.cos(a),.010+rr*1.05*math.sin(a),zz),(rr*math.cos(a2),.010+rr*1.05*math.sin(a2),zz),th,th,8)
    for sx in(-1,1):
        n=10
        for k in range(n):       # hoses from the pack into the collar
            f=lambda t:(sx*(.105+.045*math.sin(3.14*t)),-.33+.22*t,1.60+.13*math.sin(1.57*t)+.02); R_.cap(f(k/n),f((k+1)/n),.0135,.0135,8)
        R_.cap((sx*.168,.02,1.885),(sx*.182,.02,1.885),.034,.030,14)
    R_.make(hose,r,.0065,1)
    P_=Boxes(); P_.add((0,-.285,1.395),(.405,.215,.50)); P_.add((0,-.262,1.075),(.36,.17,.13)); P_.add((0,-.300,1.665),(.30,.15,.055)); q=P_.make('pk',pkm,.045); q.parent=r; b_=q.modifiers['b']; b_.segments=4
    D_=Boxes(); D_.add((0,-.395,1.500),(.30,.018,.17)); D_.add((0,-.395,1.260),(.30,.018,.19)); q=D_.make('pkd',hose,.010); q.parent=r
    T_=Boxes(); T_.add((0,-.4065,1.385),(.335,.006,.026)); T_.add((-.115,-.4075,1.225),(.022,.006,.12)); T_.add((.115,-.4075,1.225),(.022,.006,.12)); q=T_.make('tp',wht); q.parent=r
    for sx in(-1,1): q=cyl(.050,.40,(sx*.232,-.265,1.36),HM,'z',22,.018,'tank'); q.parent=r; q=cyl(.053,.03,(sx*.232,-.265,1.44),hose,'z',22,.004,'band'); q.parent=r
    q=cyl(.004,.42,(-.135,-.30,1.90),hose,'z',8,0,'ant'); q.parent=r
    q=cyl(.013,.016,(.105,-.300,1.700),rl,'z',12,0,'led'); q.parent=r; q=cyl(.011,.012,(0,-.403,1.53),wl,'y',12,0,'led2'); q.parent=r
    return r
person(-5.3,20.5,.0,None,.34,kind='suitO'); person(-4.0,22.6,-.12,None,.38,kind='suitG')
light('SPOT',(-5.0,20.95,1.45),(1,.88,.7),500,(-4.6,34,0),.04,.9,.5); light('SPOT',(-3.7,23.05,1.45),(1,.88,.7),500,(-3.0,38,0),.04,.9,.5); person(float(road(np.array(47.)))-7.2,47,.1,None,.30,kind='suitO'); person(float(road(np.array(50.)))-6.4,50,.1,None,.26,kind='suitG')
bpy.context.view_layer.update()
# ---------- light from the plume
if not HERO: pl=mat('pl',(0,0,0),1,emit=(.33,.66,1),es=9); o=revolve([(150,1750),(170,3000),(260,9000)],24,pl,'plume',loc=(ex,ey,base)); o.visible_camera=False
light('SUN',(0,0,100),(.42,.68,1.0),.62 if HERO else 1.15,(0-ex*.02-0,-ey*.02,100-46),.06)
light('SUN',(0,0,100),(.45,.66,1),.26,(75,42,100-38),.02)
light('AREA',(-30,-10,40),(.35,.5,.75),1500,(0,25,0),30)
camera((-1.9,-1.2,1.62),(-2.2,60,10.6),29)
meta=dict(plume0=project((ex,ey,base+1840)),plume1=project((ex,ey,base+9000)),hor=project((0,16000,0)),w=project((ex+300,ey,base+1840)),dist=ey,hero=bool(HERO))
json.dump(meta,open(OUT+'/night.json','w',encoding='utf-8')); render()
