#!/usr/bin/env python3
"""看效果：把页面的每一场戏拍下来拼成一张图，或者把某一块屏幕单独导出。做这种界面一定要看图，不看图改不好。

  python shoot.py page mysite -o out                 # 1440×900 和 390×844 各拍一遍，out/wide.jpg out/phone.jpg 是拼图，单张也在里面
  python shoot.py page mysite -o out --at tower:.2,tower:2.2,run:1.2:13     # 只拍指定的：场景或正文的 id:往下几屏[:等几秒]
  python shoot.py board mysite control.engine -o out/engine.png            # 把 Boards.control 的 engine 这一块导出成 1920×1080（给实景当屏幕贴图）
  python shoot.py board mysite control.engine -o a.png --state lit=true --count 46,14,22,08
需要：pip install playwright pillow，和一个 Chrome。"""

import argparse, os, sys, json, re

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _browser import launch, serve, quiet
from playwright.sync_api import sync_playwright
from PIL import Image


def page(a):
    url, stop = serve(a.dir)
    os.makedirs(a.out, exist_ok=True)
    err = []
    with sync_playwright() as p:
        b = launch(p)
        for name, w, h in (
            (('wide', 1440, 900), ('phone', 390, 844)) if not a.size else (('size', *map(int, a.size.split('x'))),)
        ):
            c = b.new_context(
                viewport={'width': w, 'height': h},
                device_scale_factor=1 if w > 800 else 1.5,
                has_touch=w < 800,
                is_mobile=w < 800,
                reduced_motion='reduce' if a.still else 'no-preference',
            )
            g = c.new_page()
            quiet(g, err)
            g.goto(url + a.page, wait_until='load')
            g.add_style_tag(content='.bt,.ui .status b{animation:none!important;opacity:1!important}')
            g.wait_for_timeout(1500)
            # 大字条在闪，拍图时让它常亮，免得正好拍到空的
            film = g.evaluate('!!window.Film')
            shots = []
            if a.at:
                marks = [
                    (m.split(':') + ['0', '2.6'])[:3] if m.count(':') < 2 else m.split(':') for m in a.at.split(',')
                ]
                marks = [(m[0], float(m[1]), float(m[2]) if len(m) > 2 else 2.6) for m in marks]
            elif film:
                marks = [
                    m
                    for s in g.evaluate(
                        "Film.scenes.map(s=>({id:s.id,room:!!s.shot,board:!!s.scr,n:s.scr?s.scr.tabs.length:0,seq:!!s.seq,black:!!s.black}))"
                    )
                    for m in (
                        [(s['id'], 0.25, 3.2)]
                        + ([(s['id'], 1.25, 1.2)] if s['room'] else [])
                        + (
                            [(s['id'], 2.2 + 0.85 * k, 1.4) for k in range(s['n'])]
                            if s['room']
                            else [(s['id'], 1.2, 14 if s['seq'] else 1.4)] if s['board'] else []
                        )
                    )
                ] + [
                    (e['id'], k, 1.2)
                    for e in g.evaluate(
                        "(Film.rest||[]).filter(r=>r.id).map(r=>({id:r.id,n:Math.min(6,Math.max(1,Math.ceil((r.el.offsetHeight-90)/innerHeight)))}))"
                    )
                    for k in range(e['n'])
                ]  # 片子后面的正文，一屏一张
            else:
                marks = [('', 0, 1)]
            for i, (s, q, t) in enumerate(marks):
                if film:
                    g.evaluate(
                        "([id,q])=>{const e=document.getElementById(id);if(e&&e.classList.contains('after'))scrollTo({top:e.offsetTop+q*innerHeight,behavior:'instant'});else Film.to(id,q)}",
                        [s, q],
                    )
                g.wait_for_timeout(int(t * 1000))
                f = f'{a.out}/{name}-{i:02d}-{s or "page"}.jpg'
                g.screenshot(path=f, type='jpeg', quality=88, full_page=not film)
                shots.append(f)
            over = g.evaluate('document.documentElement.scrollWidth-innerWidth')
            if over > 0:
                err.append(f'{name}：页面横向多出 {over}px')
            n = 3 if w > 800 else 6
            tw = 700 if w > 800 else 300
            im = [Image.open(f) for f in shots]
            im = [x.resize((tw, round(x.height * tw / x.width))) for x in im]
            rh = max(x.height for x in im)
            S = Image.new('RGB', (min(n, len(im)) * (tw + 8), ((len(im) - 1) // n + 1) * (rh + 8)), (80, 80, 80))
            for i, x in enumerate(im):
                S.paste(x, (i % n * (tw + 8), i // n * (rh + 8)))
            S.save(f'{a.out}/{name}.jpg', quality=88)
            print(f'{a.out}/{name}.jpg', len(shots), '张')
            c.close()
        b.close()
    stop()
    print('\n'.join('问题：' + e for e in dict.fromkeys(err)) or '没有脚本错误，没有缺文件')


def board(a):
    url, stop = serve(a.dir)
    err = []
    st = dict(x.split('=') for x in a.state.split(',')) if a.state else {}
    st = {k: v == 'true' if v in ('true', 'false') else v for k, v in st.items()}
    grp, tab = (a.which.split('.') + [None])[:2]
    cnt = (a.count or '42,07,15,36').split(',')  # 倒计时不给数就是一排零，拿去当屏幕贴图很假
    with sync_playwright() as p:
        b = launch(p)
        g = b.new_page(viewport={'width': 1920, 'height': 1080}, reduced_motion='reduce')
        quiet(g, err)
        h = open(os.path.join(a.dir, a.page), encoding='utf-8').read()
        g.goto(url + 'kit/', wait_until='load')
        g.set_content(f'<base href="{url}"><body></body>')
        for f in re.findall(r'<link rel="stylesheet" href="([^"]+)"', h):
            g.add_style_tag(url=url + f)
        for f in re.findall(r'<script src="([^"]+)"', h):
            g.add_script_tag(url=url + f)
        g.evaluate(
            """async([grp,tab,st,cnt,step])=>{const c=Boards[grp],t=c.tabs?c.tabs.find(x=>x.id===tab)||c.tabs[0]:c,b=t.draw(Object.assign({},c.state,st));document.body.innerHTML='<div class="bd" style="position:fixed;inset:0;width:1920px;height:1080px"></div>';const d=document.querySelector('.bd');WE.mount(d,b);
          if(b.wire){const x=new Wire(d.querySelector('canvas'),Object.assign({yaw:.35,keep:true,ss:1.5},b.wire.o));if(x.gl){await x.model(b.wire.model);x.draw()}} if(cnt)['d','h','m','s'].forEach((k,i)=>d.querySelectorAll(`[data-count="${k}"]`).forEach(e=>e.textContent=cnt[i]));
          const s=[...d.querySelectorAll('[id^="st"]')].filter(e=>/^st\\d+$/.test(e.id));if(s.length)s.forEach(e=>{if(e.id!=='st'+step)e.style.display='none'});document.documentElement.style.background='#000';await document.fonts.ready}""",
            [grp, tab, st, cnt, a.step],
        )
        g.wait_for_timeout(700)
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        g.screenshot(path=a.out)
        b.close()
    stop()
    print(a.out)
    print('\n'.join('问题：' + e for e in dict.fromkeys(err)))


if __name__ == '__main__':
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    P.add_argument('cmd', choices=('page', 'board'))
    P.add_argument('dir')
    P.add_argument('which', nargs='?')
    P.add_argument('-o', '--out', default='out')
    P.add_argument('--page', default='index.html')
    P.add_argument('--at')
    P.add_argument('--size', help='例如 1920x1080')
    P.add_argument('--still', action='store_true', help='按“减少动态效果”拍')
    P.add_argument('--state')
    P.add_argument('--count')
    P.add_argument('--step', type=int, default=1)
    a = P.parse_args()
    page(a) if a.cmd == 'page' else board(a)
