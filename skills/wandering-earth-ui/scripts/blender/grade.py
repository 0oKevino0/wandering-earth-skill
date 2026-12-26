"""调色：把 EXR 变成页面能用的图。片子的味道一半在这里：雾按距离加，高光柔和溢出，暗部偏青，加一层很细的颗粒。
  python grade.py day open|window [曝光]    python grade.py night [曝光]    python grade.py room tower|hall [曝光]    python grade.py space card|end|globe|moon [曝光]
room 会分开存背景和人，两张叠起来和整张一样，网页上可以用不同速度推近。"""
import os,sys,json,numpy as np,cv2; from lib import readexr,fbm,OUT,imr,imw
def tone(x): x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); return np.clip(x,0,1)**(1/2.2)
def png(p,x): imw(p,(np.clip(x,0,1)[...,::-1]*255).astype('u1')); print(p)
def up(f,W,H,s=4): h,w=H//s,W//s; b,a=np.mgrid[0:h,0:w].astype('f4'); return cv2.resize(f(a/w,b/h).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)
def depth(z,near,far,p): D=1-np.clip(np.log(np.clip(z,near,far)/near)/np.log(far/near),0,1); imw(p,cv2.GaussianBlur(cv2.dilate(cv2.resize((D*255).astype('u1'),(1300,round(1300*z.shape[0]/z.shape[1])),interpolation=cv2.INTER_AREA),np.ones((3,3))),(0,0),1.2)); print(p)
def day(mode,E=.74):
    c,z=readexr(f'{OUT}/day-{mode}.exr'); m=json.load(open(f'{OUT}/day-{mode}.json',encoding='utf-8')); H,W=z.shape; U=W/1000; yy,xx=np.mgrid[0:H,0:W].astype('f4'); u=xx/W; v=yy/H; hy=m['hor'][1]; asp=W/H
    z=np.where(z>6e4,6e4,z); issky=(z>5.9e4).astype('f4'); issky=cv2.GaussianBlur(issky,(0,0),.5*U)
    cl=up(lambda a,b:fbm((a-.5)*asp*2.2/(.30+np.clip(hy-b,0,1)*.9)+7,2.2/(.16+np.clip(hy-b,0,1)*.9)+3,6,15),W,H); cl=np.clip((cl-.42)*2.6,0,1); top=np.clip(1-v/hy,0,1)
    hz=np.array([.50,.60,.605]); sky=hz[None,None]*(1-top[...,None]*.42)+np.array([-.04,.0,.05])*top[...,None]; sky=sky*(1-.0)+cl[...,None]*np.array([.26,.25,.22])*(.25+.75*top[...,None])
    low=np.exp(-np.clip((hy-v)/.22,0,None)); n=up(lambda a,b:fbm(a*asp*4,b*8,5,22),W,H); d=1-np.exp(-(np.clip(z-120,0,None)/6200)*(.30+1.05*low)*(.72 if mode=='window' else 1)*(.75+.5*n)); base=c*(1-d[...,None])+hz[None,None]*(.99-.10*top[...,None])*d[...,None]
    x=sky*issky[...,None]+base*(1-issky[...,None]); s=cv2.resize(x.astype('f4'),(W//4,H//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(np.clip(s-.55,0,4),(0,0),16*U/4)*.22; x=x+cv2.resize(b,(W,H));
    x=tone(x*E); l=x.mean(2,keepdims=True); x=l+(x-l)*.86; x=np.clip(x+(x-.55)*.62*(1-np.abs(2*x-1)**2),0,1); x=x*np.array([.985,1.0,.985])+np.array([.010,.022,.028])*(1-x); g=np.random.RandomState(2).normal(0,.008,(H,W,1)); x=x+g; 
    png(f'{OUT}/day-{mode}.png',x); depth(z,8,3e4,f'{OUT}/day-{mode}-depth.png')
def night(E=1.45):
    c,z=readexr(OUT+'/night.exr'); m=json.load(open(OUT+'/night.json',encoding='utf-8')); H,W=z.shape; U=W/1000
    yy,xx=np.mgrid[0:H,0:W].astype('f4'); u=xx/W; v=yy/H; asp=W/H
    px,py=m['plume0'][:2]; hy=m['hor'][1]
    z=np.where(z>6e4,6e4,z)
    dx=np.abs(u-px)*asp
    # sky: low cloud deck, lit where the plume goes through it
    cl=up(lambda a,b:fbm((a-.5)*asp*3.0/(.35+np.clip(hy-b,0,1)*.9)+3,2.2/(.16+np.clip(hy-b,0,1)*.8),6,11),W,H); cl=np.clip((cl-.30)*1.9,0,1)
    cl2=up(lambda a,b:fbm(a*asp*5+9,b*9,6,12),W,H)
    glow=np.exp(-dx/.10)*.75+np.exp(-dx/.34)*.42+np.exp(-dx/1.0)*.10
    top=np.clip(1-v/hy,0,1)
    if m.get('hero'): glow=(np.exp(-dx/.34)*.55+np.exp(-dx/1.0)*.16)*(1-.55*top)                  # 没有喷流：只剩泛光灯照亮的雾，越高越暗
    sky=np.array([.012,.020,.032])[None,None]*(1+.8*(1-top))[...,None]+(glow*(.12+cl*.95)*(.35+.9*top))[...,None]*np.array([.085,.185,.34])*1.25
    sky+= (np.exp(-((v-hy)/.10)**2)*(.35+.9*np.exp(-dx/.5)))[...,None]*np.array([.035,.060,.090])
    issky=(z>5.9e4).astype('f4'); issky=cv2.GaussianBlur(issky,(0,0),.5*U)
    c=c*1.0
    # haze by distance
    fogc=(np.array([.022,.036,.052])[None,None]*(1+.4*cl2[...,None])+(np.exp(-dx/.42)*.75)[...,None]*np.array([.052,.108,.185]))
    low=np.exp(-np.clip((hy-v)/.16,0,None)*1.0)     # haze is thicker near the ground
    dens=1-np.exp(-(np.clip(z-60,0,None)/8200)*(.35+1.25*low)*(.65+.8*cl2))
    base=c*(1-dens[...,None])+fogc*dens[...,None]
    # plume, behind the crown of the engine
    hw=(m['w'][0]-m['plume0'][0])*asp/300       # screen half width per metre at that distance
    r=(165+np.clip(py-v,0,1)*150)*hw; behind=(z>7300).astype('f4')*np.clip((py+.022-v)/.05,0,1)
    turb=up(lambda a,b:fbm(a*asp*60,b*7,5,21),W,H,2); core=np.exp(-(dx/(r*.62))**4)*(.75+.5*turb); shell=np.exp(-(dx/(r*1.35))**2)*(.6+.8*turb)
    pl=(core[...,None]*np.array([1.5,2.2,2.9])+shell[...,None]*np.array([.16,.46,1.05]))*behind[...,None]
    fade=.55+.45*np.clip(1-(py-v)*1.1,0,1)
    img=sky*issky[...,None]+base*(1-issky[...,None])
    if not m.get('hero'): img=img+pl*fade[...,None]
    # light spilling over everything around the throat
    if not m.get('hero'): img+= (np.exp(-np.sqrt(((u-px)*asp)**2+((v-py)*1.1)**2)/.05)*.30)[...,None]*np.array([.20,.48,1.0])
    # bloom at quarter size
    s=cv2.resize(img.astype('f4'),(W//4,H//4),interpolation=cv2.INTER_AREA); hi=np.clip(s-.55,0,6)
    b=sum(cv2.GaussianBlur(hi,(0,0),k*U/4*1.0)*w for k,w in((4,.30),(14,.20),(46,.16)))
    st=cv2.GaussianBlur(np.clip(s-1.6,0,8),(0,0),sigmaX=60*U/4,sigmaY=.9*U/4)*np.array([.35,.5,.75],'f4')*.5
    img=img+cv2.resize((b+st).astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR)
    x=tone(img*E)
    x=np.clip(x+(x-.5)*.10*(1-np.abs(2*x-1)),0,1); l=x.mean(2,keepdims=True); x=l+(x-l)*.92; x=x+(1-x)*np.array([.012,.016,.020])
    x*=(1-.32*np.clip(((u-.5)**2*2.6+(v-.5)**2*1.3),0,1))[...,None]
    g=np.random.RandomState(1).normal(0,.011,(H,W,1)); x=np.clip(x+g,0,1)
    png(OUT+'/night.png',x); depth(z,3,3e4,OUT+'/night-depth.png')
def rd(p):
    import OpenEXR; f=OpenEXR.File(p); o={}
    for q in f.parts:
        for k,c in q.channels.items():
            a=c.pixels
            if 'Combined' in k and a.ndim==3: o['c']=a.astype('f4')
            if 'Depth' in k: o['z']=(a if a.ndim==2 else a[...,0]).astype('f4')
    return o
def room(name,E=None,q=88):
    E=E or (1.0 if name=='tower' else 1.35)
    b=rd(f'{OUT}/{name}-back.exr'); f=rd(f'{OUT}/{name}-people.exr'); c,z=b['c'][...,:3],b['z']; a=f['c'][...,3:4]; g=f['c'][...,:3]; H,W=z.shape; U=W/1000; day=name=='tower'
    s=cv2.resize(c,(W//4,H//4),interpolation=cv2.INTER_AREA); th=.75 if day else .55; hi=np.clip(s-th,0,6); bl=sum(cv2.GaussianBlur(hi,(0,0),k*U/4)*w for k,w in((3,.26),(12,.16),(48,.11)))*(.42 if day else .85); bl=cv2.resize(bl.astype('f4'),(W,H))
    if day: hz=np.array([.60,.70,.71],'f4'); d=(1-np.exp(-np.clip(z,0,9)/70))[...,None]
    else: hz=np.array([.024,.052,.068],'f4'); d=(1-np.exp(-np.clip(z-4,0,40)/36))[...,None]
    c=c*(1-d)+hz*d+bl; wrap=cv2.GaussianBlur(cv2.resize(c,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),7*U/4); ed=cv2.GaussianBlur(cv2.resize(a[...,0],(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),2.6*U/2); ed=np.clip((1-cv2.resize(ed,(W,H)))*2,0,1)[...,None]; g=g+cv2.resize(wrap,(W,H))*a*ed*(.40 if day else .55)
    yy,xx=np.mgrid[0:H,0:W].astype('f4'); vg=(1-(.42 if day else .34)*np.clip(((xx/W-.5)**2*2.2+(yy/H-.5)**2*1.7),0,1))[...,None]
    def look(x):
        x=tone(x*E*vg); l=x.mean(2,keepdims=True); x=l+(x-l)*(.88 if day else .92); x=np.clip(x+(x-.5)*(.30 if day else .12)*(1-np.abs(2*x-1)**2),0,1)
        return x*np.array([.985,1,.985])+(np.array([.012,.026,.032]) if day else np.array([.006,.014,.020]))*(1-x)
    gr=np.random.RandomState(3).normal(0,.0075,(H,W,1)); B=np.clip(look(c)+gr,0,1); al=np.clip(a,1e-4,1); F=np.clip(look(g/al)+gr,0,1); comp=B*(1-a)+F*a
    png(f'{OUT}/{name}.png',comp)
    imw(f'{OUT}/{name}.webp',(B[...,::-1]*255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,q]); imw(f'{OUT}/{name}-people.webp',np.dstack([(F[...,::-1]*255).astype('u1'),(np.clip(a[...,0],0,1)*255).astype('u1')]),[cv2.IMWRITE_WEBP_QUALITY,q])
def space(name,E=None):
    a=rd(f'{OUT}/{name}.exr')['c']; E=E or {'card':1.35,'end':1.25,'globe':1.15,'moon':1.2}[name]
    if name in('globe','moon'): al=np.clip(a[...,3:],0,1); c=tone(a[...,:3]/np.maximum(al,1e-3)*E); imw(f'{OUT}/{name}.png',(np.concatenate([c[...,::-1],al],2)*255).astype('u1')); print(f'{OUT}/{name}.png'); return
    c=a[...,:3]; H,W=c.shape[:2]; U=W/1000; s=cv2.resize(c,(W//4,H//4),interpolation=cv2.INTER_AREA); hi=np.clip(s-.8,0,8); b=sum(cv2.GaussianBlur(hi,(0,0),k*U/4)*w for k,w in((4,.3),(14,.2),(46,.14)))*.5
    x=tone((c+cv2.resize(b.astype('f4'),(W,H)))*E); l=x.mean(2,keepdims=True); x=l+(x-l)*.95; v,u=np.mgrid[0:H,0:W].astype('f4'); u/=W; v/=H; x*=(1-.35*np.clip((u-.5)**2*2.6+(v-.5)**2*1.6,0,1))[...,None]; png(f'{OUT}/{name}.png',x+np.random.RandomState(1).normal(0,.008,(H,W,1)))
if __name__=='__main__':
    k,*a=sys.argv[1:] or sys.exit(__doc__); num=[float(x) for x in a if x.replace('.','').isdigit()]; name=[x for x in a if not x.replace('.','').isdigit()]; {'day':day,'night':night,'room':room,'space':space}[k](*name,*num)
