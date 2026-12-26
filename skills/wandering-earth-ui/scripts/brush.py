#!/usr/bin/env python3
"""写毛笔大字：把字一个一个排好，再沿着笔画方向做出飞白、毛边和墨点，存成透明底的图片。

  python brush.py 昆仑基地 -o ink/kunlun.webp --role card
  python brush.py 行星发动机控制塔 -o ink/tower.webp --role line
  python brush.py 移山工坊 -o ink/title.webp --role title
  python brush.py --digits -o ink/red-            # 0 到 9 各两种写法：red-0a.webp、red-0b.webp ……
  python brush.py "BUILD IT" -o ink/build.webp --role title     # 英文自动换成 Protest Revolution，用大写，一行最多三个词
  python brush.py 点火 -o ink/fire.webp --role hit --set "点:1.1,0,.03,-3 火:1.12,-.02,-.03,3"

role  title 片名（红，大，飞白重）  hit 只有两三个字的重击（红，最狂）  card 地名那一行（米白）  line 地名下面那一行（米白，写得更干净，小了也认得出）
--set 逐字微调：字:大小,与前一字的间隔,上下移动,旋转角度[,横向拉伸]。单位是一个字高。不写就自动排。
--seed 换一张脸：排字和飞白都会变。写完一定要看图，挑一张好的。
需要：pip install numpy opencv-python-headless pillow。中文是志莽行书，英文是 Protest Revolution（都是 SIL OFL），放在 scripts/fonts/；--font 可以换别的毛笔字体。"""
import argparse,os,sys,json
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
for _s in(sys.stdout,sys.stderr): getattr(_s,'reconfigure',lambda **k:0)(encoding='utf-8',errors='replace')     # Windows 默认不是 UTF-8，不改这里一输出中文就报错
HERE=os.path.dirname(os.path.abspath(__file__)); FONT=os.path.join(HERE,'fonts','zhi-mang-xing.woff2'); FONT_EN=os.path.join(HERE,'fonts','protest-revolution.woff2'); _f={}
RED,CREAM=(206,44,28),(240,236,226)
ROLE={'title':dict(H=1100,dry=.40,unit=1100,splat=1.0,fray=1.0,out=760,rgb=RED,var=.30),'hit':dict(H=1100,dry=.46,unit=1000,splat=1.5,fray=1.0,out=820,rgb=RED,var=.30),
      'card':dict(H=620,dry=.28,unit=700,splat=.5,fray=.55,out=300,rgb=CREAM,var=.10),'line':dict(H=540,dry=.28,unit=640,splat=.4,fray=.50,out=250,rgb=CREAM,var=.10)}
LATIN=lambda c: ord(c)<0x250
def font(size,ch='字'):
    k=(FONT_EN if LATIN(ch) else FONT,int(size))
    if k not in _f: _f[k]=ImageFont.truetype(*k)
    return _f[k]
def has(ch):
    a=[np.array(_draw(c,120,ch)) for c in(ch,'\uFFFF')]; return not(a[0].shape==a[1].shape and (a[0]==a[1]).all()) and a[0].max()>0
def _draw(ch,size,like=None): S=int(size*2.2); im=Image.new('L',(S,S),0); ImageDraw.Draw(im).text((S/2,S/2),ch,fill=255,font=font(size,like or ch),anchor='mm'); return im
def glyph(ch,size,rot=0,sx=1.0):
    a=np.array(_draw(ch,size)); S=a.shape[0]; M=np.vstack([cv2.getRotationMatrix2D((S/2,S/2),rot,1.0),[0,0,1]])@np.array([[sx,0,S/2*(1-sx)],[0,1,0],[0,0,1]],float); a=cv2.warpAffine(a,M[:2],(S,S),flags=cv2.INTER_CUBIC); y,x=np.where(a>40); return a[y.min():y.max()+1,x.min():x.max()+1]
def capmid(size): b=font(size,'H').getbbox('H',anchor='ls'); return -(b[1]+b[3])/2              # 大写字母的半高
def latin(ch,size,rot=0,sx=1.0):
    """英文字母和标点按基线放，不按墨迹居中：不然句点会飘到半空。返回 (字, 墨迹中心离中线多远)"""
    S=int(size*2.4); im=Image.new('L',(S,S),0); ImageDraw.Draw(im).text((S/2,S/2+capmid(size)),ch,fill=255,font=font(size,'H'),anchor='ms'); a=np.array(im)
    M=np.vstack([cv2.getRotationMatrix2D((S/2,S/2),rot,1.0),[0,0,1]])@np.array([[sx,0,S/2*(1-sx)],[0,1,0],[0,0,1]],float); a=cv2.warpAffine(a,M[:2],(S,S),flags=cv2.INTER_CUBIC); y,x=np.where(a>40); y0,y1=y.min(),y.max()+1
    return a[y0:y1,x.min():x.max()+1],((y0+y1)/2-S/2)/size
def auto(text,seed):
    """自动排：首尾略大，笔画少的字压扁一点放低，每个字转一点、上下错一点"""
    r=np.random.RandomState(seed*7+3); out=[]; n=len(text)
    for i,ch in enumerate(text):
        if ch==' ': continue
        sp=.30 if i and text[i-1]==' ' else 0  # 空格变成和前一个字的间隔
        if LATIN(ch):                          # 字母挨得比汉字松一点，歪得少一点
            out.append((ch,round(1.0+r.uniform(-.05,.05)+(.07 if i in(0,n-1) else 0),2),0 if i==0 else round(sp+r.uniform(.015,.045),3),round(r.uniform(-.03,.03),3),round(r.uniform(-1.8,1.8),1),1.0)); continue
        g=glyph(ch,200); h=g.shape[0]/200; ink=(g>127).mean()*g.size/40000; sz=1.0+r.uniform(-.05,.05)+(.05 if i in(0,n-1) else 0); dy=r.uniform(-.025,.03); sx=1.0
        if h<.55: dy+=.05; sx=1.08             # 山 工 四 一 这类矮字：放低、拉宽
        if ink<.13: sz*=.95
        out.append((ch,round(sz,2),0 if i==0 else round(sp+r.uniform(.01,.035),3),round(dy,3),round(r.uniform(-2.2,2.2),1),sx))
    return out
def parse(s):
    out=[]
    for t in s.split(): ch,v=t.split(':'); v=[float(k) for k in v.split(',')]; out.append((ch,*(v+[1,0,0,0,1][len(v):])))
    return out
def compose(items,H,pad=.16):
    gl=[];x=0
    for ch,sz,gap,dy,rot,sx in items:
        g,off=latin(ch,sz*H,rot,sx) if LATIN(ch) else (glyph(ch,sz*H,rot,sx),0); x+=gap*H; gl.append((g,x,(dy+off*sz)*H)); x+=g.shape[1]
    top=min(y-g.shape[0]/2 for g,_,y in gl); bot=max(y+g.shape[0]/2 for g,_,y in gl); p=int(pad*H); C=np.zeros((int(bot-top)+2*p,int(x)+2*p),'u1')
    for g,x0,y in gl: X,Y=int(x0)+p,int(y-g.shape[0]/2-top)+p; C[Y:Y+g.shape[0],X:X+g.shape[1]]=np.maximum(C[Y:Y+g.shape[0],X:X+g.shape[1]],g)
    return C
def noise(h,w,s,rs,oct=1):
    o=np.zeros((h,w),'f4');a=1
    for _ in range(oct): n=rs.rand(max(2,int(h/s)+2),max(2,int(w/s)+2)).astype('f4'); o+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); a*=.5; s=max(1.5,s/2)
    return (o-o.min())/(np.ptp(o)+1e-6)
def ink(C,dry=.40,seed=1,splat=1.0,fray=1.0,unit=None):
    """dry 飞白的多少（.26 干净，.46 很干）；fray 毛边；splat 墨点；unit 纹理的尺度，一般等于字高"""
    rs=np.random.RandomState(seed); h,w=C.shape; m=C.astype('f4')/255; U=(unit or h)/1000.; D=cv2.distanceTransform((C>127).astype('u1'),cv2.DIST_L2,5); sw=max(8,np.percentile(D[D>0],92))
    # 笔画方向：细长窗在哪个角度盖住的墨最多，就是那个方向。收笔处也不会打转
    k=max(1,int(sw/5)); sm=cv2.resize(m,(w//k,h//k),interpolation=cv2.INTER_AREA); sg=sw/k; n=28; R_=int(sg*4.8)*2+1; Y,X=np.mgrid[-(R_//2):R_//2+1,-(R_//2):R_//2+1].astype('f4'); sc=[]
    for i in range(n): t=np.pi*i/n; u=X*np.cos(t)+Y*np.sin(t); v=-X*np.sin(t)+Y*np.cos(t); K=np.exp(-(u/(sg*2.3))**2*.5-(v/(sg*.38))**2*.5); sc.append(cv2.filter2D(sm,cv2.CV_32F,K/K.sum(),borderType=cv2.BORDER_CONSTANT))
    sc=np.stack(sc)**26; ang=np.arange(n)*np.pi/n; c2=(sc*np.cos(2*ang)[:,None,None]).sum(0); s2=(sc*np.sin(2*ang)[:,None,None]).sum(0); nn=np.sqrt(c2**2+s2**2)+1e-12; c2,s2=[cv2.resize(cv2.GaussianBlur((q/nn).astype('f4'),(0,0),sg*.16+.4),(w,h),interpolation=cv2.INTER_CUBIC) for q in(c2,s2)]; th=.5*np.arctan2(s2,c2); vx,vy=np.cos(th).astype('f4'),np.sin(th).astype('f4')
    yy,xx=np.mgrid[0:h,0:w].astype('f4'); base=noise(h,w,3.2*U,rs)*.55+noise(h,w,9*U,rs)*.45
    def lic(src,n,step,turn=.075):       # 噪声沿笔画方向拉长，就是一根根笔毛
        acc=src.copy(); mp=lambda q,px,py:cv2.remap(q,px,py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        for sg_ in(1,-1):
            px,py=xx.copy(),yy.copy(); dx,dy=vx*sg_,vy*sg_
            for _ in range(n): px+=dx*step; py+=dy*step; nx,ny=mp(vx,px,py),mp(vy,px,py); s=np.sign(nx*dx+ny*dy); s[s==0]=1; dx=dx*(1-turn)+nx*s*turn; dy=dy*(1-turn)+ny*s*turn; l=np.sqrt(dx*dx+dy*dy)+1e-6; dx/=l; dy/=l; acc+=mp(src,px,py)
        return acc/(2*n+1)
    L=lic(base,30,4.2*U); mu=cv2.GaussianBlur(L,(0,0),sw*1.2); sd=np.sqrt(np.maximum(cv2.GaussianBlur((L-mu)**2,(0,0),sw*1.6),1e-9)); B=np.clip((L-mu)/(sd*2.6)*.5+.5,0,1)
    patch=lic(noise(h,w,150*U,rs,2),22,7*U); patch=(patch-patch.min())/(np.ptp(patch)+1e-6); q=np.quantile(patch[m>.5],1-dry); wet=np.clip((q+.05-patch)/.16,0,1); core=np.clip(D/(sw*.55),0,1); thr=(1-wet)*(.56-.12*core); a=np.clip((B-thr)/.10+.5,0,1)*(1-wet)+wet
    e=cv2.GaussianBlur(m,(0,0),1.6*U+.6); r=(noise(h,w,5*U,rs)-.5)*.30+(noise(h,w,17*U,rs)-.5)*.22+(B-.5)*(.16+.75*fray*(1-wet)); o=np.clip((e+r*(e>.02)-.5)/.16+.5,0,1)*a
    if splat:
        ys,xs=np.where(D>sw*.8)
        for _ in range(int(34*splat*w/h/2)):
            j=rs.randint(len(ys)); an=rs.rand()*6.28; di=rs.gamma(2.0,48)*U+sw; X,Y=xs[j]+np.cos(an)*di,ys[j]+np.sin(an)*di; rr=max(.8,rs.gamma(1.3,1.9)*U)
            if 4<X<w-4 and 4<Y<h-4: cv2.ellipse(o,(int(X*8),int(Y*8)),(int(rr*8*(1+rs.rand()*.8)),int(rr*8)),np.degrees(an),0,360,float(.75+.25*rs.rand()),-1,cv2.LINE_AA,3)
    return np.clip(o,0,1)
def store(o,path,height,rgb,var=.10,seed=0,q=86):
    a=(o*255).astype('u1'); y,x=np.where(a>18); sl=(slice(max(0,y.min()-3),y.max()+4),slice(max(0,x.min()-3),x.max()+4)); a=a[sl]; h,w=a.shape; rs=np.random.RandomState(seed); k=1-var*(noise(h,w,h*.18,rs,4)*.75+noise(h,w,max(3,h*.012),rs,2)*.35)+var*.30
    im=np.dstack([np.clip(np.array(rgb,'f4')[None,None]*k[...,None],0,255),a]).astype('u1'); W=max(1,round(w*height/h)); im=cv2.resize(im,(W,height),interpolation=cv2.INTER_AREA); os.makedirs(os.path.dirname(os.path.abspath(path)),exist_ok=True); Image.fromarray(im).save(path,quality=q,method=6); return W,height
# ---- 阿拉伯数字：字库里的 4 像 9，所以按笔画自己写。每一笔是一串 (x, y, 笔宽)
DIGITS={0:[[(.66,.10,.09),(.44,.06,.13),(.22,.24,.17),(.15,.55,.19),(.26,.86,.17),(.50,.95,.13),(.74,.78,.17),(.82,.46,.19),(.72,.18,.15),(.52,.07,.08),(.40,.10,.04)]],1:[[(.36,.22,.05),(.48,.14,.12),(.56,.08,.17),(.55,.30,.16),(.52,.60,.15),(.50,.88,.17),(.485,.99,.11),(.47,1.05,.03)]],
2:[[(.20,.28,.09),(.24,.14,.14),(.46,.05,.13),(.70,.12,.16),(.72,.32,.17),(.54,.56,.13),(.30,.78,.11),(.16,.92,.15),(.32,.88,.12),(.58,.92,.15),(.84,.90,.17),(.95,.84,.05)]],3:[[(.22,.16,.08),(.40,.06,.13),(.66,.10,.15),(.70,.26,.15),(.54,.42,.11),(.40,.47,.08),(.60,.48,.12),(.78,.64,.17),(.70,.86,.17),(.46,.97,.14),(.24,.92,.10),(.14,.84,.04)]],
4:[[(.46,.03,.10),(.40,.18,.16),(.26,.42,.13),(.12,.64,.13),(.10,.70,.13),(.34,.67,.12),(.66,.63,.14),(.90,.60,.15),(.99,.56,.05)],[(.66,.30,.08),(.67,.40,.17),(.64,.66,.16),(.61,.90,.16),(.595,1.03,.09),(.585,1.08,.03)]],5:[[(.34,.10,.10),(.31,.24,.14),(.25,.45,.10),(.44,.40,.11),(.70,.50,.16),(.76,.70,.18),(.60,.92,.16),(.36,.98,.12),(.18,.90,.05)],[(.32,.12,.10),(.54,.11,.14),(.80,.05,.15),(.90,.02,.05)]],
6:[[(.70,.04,.07),(.54,.12,.13),(.32,.36,.16),(.19,.64,.18),(.26,.88,.17),(.48,.97,.13),(.72,.86,.16),(.77,.68,.16),(.62,.54,.12),(.42,.58,.09),(.27,.72,.06)]],7:[[(.12,.20,.08),(.20,.14,.15),(.46,.13,.12),(.76,.09,.16),(.82,.14,.17),(.68,.38,.14),(.54,.66,.15),(.46,.92,.17),(.44,1.02,.10),(.43,1.07,.03)]],
8:[[(.74,.16,.08),(.58,.05,.13),(.34,.12,.15),(.30,.28,.15),(.50,.46,.13),(.74,.64,.17),(.74,.86,.17),(.48,.98,.14),(.24,.86,.15),(.26,.66,.13),(.50,.46,.10),(.70,.28,.10),(.76,.15,.06)]],9:[[(.74,.24,.09),(.60,.08,.13),(.34,.10,.16),(.20,.30,.17),(.32,.50,.14),(.54,.48,.11),(.72,.30,.11),(.76,.22,.13),(.74,.48,.17),(.66,.76,.15),(.52,.98,.13),(.42,1.07,.04)]]}
def digit(d,H,rot=0):
    P=.35; S=int(H*(1+2*P)); C=np.zeros((S,S),'u1')
    for st in DIGITS[d]:
        p=np.array(st,'f8'); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
        for i in range(1,len(q)-2):
            for t in np.linspace(0,1,70,endpoint=False): a,b,c,e=q[i-1],q[i],q[i+1],q[i+2]; x,y,w=.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-e)*t*t+(-a+3*b-3*c+e)*t**3); r=max(.01,w)*H*.62; cv2.ellipse(C,(int((P+(x-.5)*.82+.5)*H*16),int((P+y)*H*16)),(int(r*16),int(r*.62*16)),-38,0,360,255,-1,cv2.LINE_AA,4)   # 斜着的椭圆笔头
    C=cv2.warpAffine(C,np.float32([[1,-.10,.05*S],[0,1,0]]),(S,S)); C=cv2.warpAffine(C,cv2.getRotationMatrix2D((S/2,S/2),rot,1),(S,S)); y,x=np.where(C>40); return np.pad(C[y.min():y.max()+1,x.min():x.max()+1],int(.12*H))
def color(s): return RED if s=='red' else CREAM if s=='cream' else tuple(int(s.lstrip('#')[i:i+2],16) for i in(0,2,4))
def main():
    global FONT,FONT_EN
    A=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('text',nargs='?'); A.add_argument('-o','--out',required=True); A.add_argument('--role',choices=ROLE,default='card'); A.add_argument('--seed',type=int,default=3); A.add_argument('--color'); A.add_argument('--height',type=int); A.add_argument('--dry',type=float); A.add_argument('--fray',type=float); A.add_argument('--set',dest='lay'); A.add_argument('--digits',action='store_true'); A.add_argument('--font'); a=A.parse_args(); r=dict(ROLE[a.role])
    if a.font: FONT=FONT_EN=a.font
    if a.digits:
        for d in range(10):
            for v,(sd,rot) in enumerate(((20+d,-1.5),(60+d,2.0))): p=f'{a.out}{d}{"ab"[v]}.webp'; print(p,*store(ink(digit(d,900,rot),.40,sd,unit=900,splat=.7),p,a.height or 560,color(a.color or 'red'),.30,sd))
        return
    if not a.text: A.error('写要写的字，或者用 --digits')
    a.text=' '.join(a.text.split()); miss=[c for c in a.text if c!=' ' and not has(c)]
    if miss: sys.exit('字库里没有这些字：'+''.join(miss)+'。换个说法，或者用 --font 指一款有这些字的行书字体。(these characters are not in the font)')
    lay=parse(a.lay) if a.lay else auto(a.text,a.seed)
    if ''.join(x[0] for x in lay)!=a.text.replace(' ',''): sys.exit('--set 里的字和要写的字不一样')
    o=ink(compose(lay,r['H']),a.dry if a.dry is not None else r['dry'],a.seed,r['splat'],a.fray if a.fray is not None else r['fray'],r['unit']); w,h=store(o,a.out,a.height or r['out'],color(a.color) if a.color else r['rgb'],r['var'],a.seed)
    print(json.dumps(dict(file=a.out,text=a.text,width=w,height=h,seed=a.seed,set=' '.join(f"{c}:{s},{g},{d},{t},{x}" for c,s,g,d,t,x in lay)),ensure_ascii=False)); print(f'''<img class="ink{dict(card=' l1',line=' l2').get(a.role,'')}" src="{'/'.join(os.path.abspath(a.out).split(os.sep)[-2:])}" width="{w}" height="{h}" alt="{a.text}">''')
if __name__=='__main__': main()
