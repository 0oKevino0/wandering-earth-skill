#!/usr/bin/env python3
"""交付前查一遍：python check.py mysite            （--static 不开浏览器，只查文件）
分两类报：“必须改”是坏了或者会惹麻烦的；“看一眼”是多半不像，或者读不清，由你判断。没有报错不等于好看，图还是要自己看。"""

import argparse, html, json, os, re, sys

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
P.add_argument('dir')
P.add_argument('--page', default='index.html')
P.add_argument('--static', action='store_true')
a = P.parse_args()
bad = []
look = []
D = a.dir
rd = lambda p: open(os.path.join(D, p), encoding='utf-8', errors='ignore').read()
own = [os.path.relpath(os.path.join(r, f), D).replace(os.sep, '/') for r, _, fs in os.walk(D) for f in fs]
h = rd(a.page)
mine = [f for f in own if f.endswith(('.html', '.js', '.css')) and not f.startswith(('kit/', 'plates/', 'lines/'))]
src = {f: rd(f) for f in mine}
alltxt = '\n'.join(src.values())


def line(f, i):
    return f'{f} 第 {src[f].count(chr(10),0,i)+1} 行'


# ---- 文件齐不齐
for f, s in src.items():
    base = os.path.dirname(f)
    for m in re.finditer(r'''(?:\b(?:src|data-src|data-depth|href)="|url\(["']?)([^"'()#][^"'()]*)''', s):
        u = m[1]
        if u.startswith(('data:', 'blob:', 'mailto:', '{', '$')) or '${' in u:
            continue
        if re.match(r'(https?:)?//', u):
            if (
                'href="' in m[0]
                and '<a' in s[max(0, m.start() - 200) : m.start()].rsplit('<', 1)[-1] + '<a'[:0]
                or s[: m.start()].rsplit('<', 1)[-1].startswith('a ')
            ):
                continue
            look.append(f'{line(f,m.start())}：从外面加载 {u[:70]}。断网或者被拦的时候会缺，尽量放进文件夹')
            continue
        if not os.path.exists(os.path.join(D, base, u.split('?')[0].split('#')[0])):
            bad.append(f'{line(f,m.start())}：没有这个文件 {u}')
    for m in re.finditer(r"'((?:ink|lines|plates)/[\w./-]+\.\w+)'", s):
        if not os.path.exists(os.path.join(D, m[1])):
            bad.append(f'{line(f,m.start())}：没有这个文件 {m[1]}')
# ---- 图片说明
for m in re.finditer(r'<img\b[^>]*>', h):
    if not re.search(r'\balt=', m[0]):
        bad.append(f'{line(a.page,m.start())}：图片没有 alt，看不见图的人不知道这里写了什么')
for m in re.finditer(r'<section\b[^>]*data-room=[^>]*>', h):
    if 'data-alt=' not in m[0]:
        bad.append(f'{line(a.page,m.start())}：房间没写 data-alt')
# ---- 片方的名字和标志
for f, s in src.items():
    for m in re.finditer(r'\bUEG\b|550\s?[CW]\b|\bMOSS\b|United Earth|联合政府|小苔藓', s, re.I):
        look.append(
            f'{line(f,m.start())}：出现了电影里的专有名字“{m[0]}”。放在屏幕、标题、徽标上就换成自己的；正文介绍电影时可以留'
        )
if re.search('流浪地球|Wandering Earth', alltxt, re.I) and not re.search('非官方|unofficial', alltxt, re.I):
    bad.append('页面提到《流浪地球》，但没写明这是非官方同人作品，和出品方没有关系（英文写 unofficial fan work）')
# ---- 一看就不像的写法
css = (
    '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', h, re.S))
    + '\n'.join(s for f, s in src.items() if f.endswith('.css'))
    + ' '.join(re.findall(r'style="([^"]*)"', h))
)
for m in re.finditer(r'border-radius:\s*([^;}"]+)', css):
    if not re.fullmatch(r'\s*(0(px)?|50%|999\d*px|100%)\s*', m[1]):
        look.append(f'圆角 {m[0].strip()}：这种界面是直角，圆角一上去就成了普通网站')
for m in re.finditer(r'(?:text|box)-shadow:[^;}]*?\b(\d+)px\s+(?:rgba?\([^)]*\)|#[0-9a-f]+|[a-z]+)', css):
    if int(m[1]) >= 14 and not re.search(r'rgba?\(0,\s*0,\s*0|#000|black', m[0]):
        look.append(f'大范围发光 {m[0][:60]}：屏幕靠亮线和底色对比，不靠霓虹光晕')
if re.search(r'backdrop-filter', css):
    look.append('毛玻璃 backdrop-filter：这种界面的面板是实底')
if re.search(r'[\U0001F300-\U0001FAFF\u2728\u2b50]', alltxt):
    look.append('用了表情符号：换成线条记号')
if re.search(r'(?:animation|transition)\s*:', css) and 'prefers-reduced-motion' not in css:
    look.append('自己加的动画没有照顾“减少动态效果”：放进 @media (prefers-reduced-motion:no-preference)')
# ---- 开浏览器看
if not a.static:
    from _browser import launch, serve, quiet
    from playwright.sync_api import sync_playwright

    url, stop = serve(D)
    err = []
    JS = """()=>{const out={big:[],small:[],low:[],over:document.documentElement.scrollWidth-innerWidth,tap:[]},seen=new Set();
    const rgb=s=>{const m=s.match(/[\\d.]+/g);return m?m.map(Number):[0,0,0,0]},lum=c=>{const f=c.slice(0,3).map(v=>(v/=255)<=.03928?v/12.92:((v+.055)/1.055)**2.4);return .2126*f[0]+.7152*f[1]+.0722*f[2]};
    const bgOf=e=>{for(let n=e;n;n=n.parentElement){const s=getComputedStyle(n);if(s.backgroundImage!=='none')return null;const c=rgb(s.backgroundColor);if(c.length<4||c[3]>.95)return c;if(c[3]>0)return null}return[0,0,0]};
    const w=document.createTreeWalker(document.body,4);while(w.nextNode()){const t=w.currentNode,s=t.textContent.trim(),e=t.parentElement;if(!s||!e||e.closest('svg,script,style,noscript'))continue;const c=getComputedStyle(e),z=parseFloat(c.fontSize),r=e.getBoundingClientRect();if(!r.width||c.display==='none'||c.visibility!=='visible')continue;const k=s.slice(0,16);
      if(z>=46&&!e.closest('.ui')&&/[\\u4e00-\\u9fff]/.test(s)&&!seen.has('b'+k)){seen.add('b'+k);out.big.push([k,Math.round(z)])}
      if(z<12.5&&!seen.has('s'+k)){seen.add('s'+k);out.small.push([k,z])}
      const pic=document.elementsFromPoint(Math.min(innerWidth-2,Math.max(1,r.x+r.width/2)),Math.min(innerHeight-2,Math.max(1,r.y+r.height/2))).some(n=>/^(IMG|CANVAS|VIDEO)$/.test(n.tagName)&&!n.classList.contains('ink'));const b=pic?null:bgOf(e);if(b){const A=lum(rgb(c.color)),B=lum(b),q=(Math.max(A,B)+.05)/(Math.min(A,B)+.05);if(q<(z>=24?3:4.5)&&!e.closest('[disabled],[aria-disabled=true]')&&!seen.has('l'+k)){seen.add('l'+k);out.low.push([k,q.toFixed(1)])}}}
    if(innerWidth<800)document.querySelectorAll('button,a[href],input,select').forEach(e=>{const r=e.getBoundingClientRect(),l=e.closest('label')?.getBoundingClientRect();if(r.width&&Math.max(r.height,l?.height||0)<36&&getComputedStyle(e).visibility==='visible')out.tap.push([(e.textContent||e.id).trim().slice(0,12),Math.round(r.height)])});return out}"""
    with sync_playwright() as p:
        b = launch(p)
        for n, w, H in (('电脑', 1440, 900), ('手机', 390, 844)):
            c = b.new_context(viewport={'width': w, 'height': H}, is_mobile=w < 800, has_touch=w < 800)
            g = c.new_page()
            quiet(g, err)
            g.goto(url + a.page, wait_until='load')
            g.wait_for_timeout(1200)
            ids = g.evaluate('window.Film?[...Film.scenes,...(Film.rest||[])].map(s=>s.id):[""]')
            r = dict(big=[], small=[], low=[], tap=[], over=0)
            for i in ids:
                if i:
                    g.evaluate(f'Film.to({json.dumps(i)},.3)')
                    g.wait_for_timeout(500)
                q = g.evaluate(JS)
                r['over'] = max(r['over'], q['over'])
                [r[k].extend(x for x in q[k] if x not in r[k]) for k in ('big', 'small', 'low', 'tap')]
            if r['over'] > 0:
                bad.append(f'{n}：页面横向多出 {r["over"]}px')
            if n == '电脑':
                for t, z in r['big']:
                    look.append(f'大字“{t}”是 {z}px 的普通字体：画面和字卡上的大字要用毛笔图（scripts/brush.py）')
            for t, z in r['small'][:6]:
                look.append(f'{n}：“{t}”只有 {z}px，正文里太小')
            for t, q in r['low'][:6]:
                look.append(f'{n}：“{t}”和底色对比只有 {q}，读不清')
            for t, z in r['tap'][:6]:
                look.append(f'{n}：“{t}”只有 {z}px 高，手指点不准')
            c.close()
        b.close()
    stop()
    bad += err
bad = list(dict.fromkeys(bad))
look = list(dict.fromkeys(look))
for t, x in (('必须改', bad), ('看一眼', look)):
    if x:
        print(t)
        print('\n'.join('  · ' + i for i in x))
if not bad and not look:
    print('没查出问题。')
sys.exit(1 if bad else 0)
