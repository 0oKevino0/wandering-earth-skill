#!/usr/bin/env python3
"""一条命令渲出一张新的实景图，直接放进页面文件夹。

  python render.py tower --screens screens/ -o mysite/plates            # 白天的控制塔台，屏幕换成 screens/ 里的 PNG（main.png 是正中那块）
  python render.py hall  --screens screens/ -o mysite/plates            # 暗的地下指挥大厅
  python render.py day | night | space:card | space:end  -o mysite/plates
加 --draft 先出小样（十几秒到一分钟），构图对了再去掉它渲正式的。两核 CPU 上正式渲染：白天一两分钟，夜景约 4 分钟，塔台约 8 分钟，大厅约 10 分钟。
--hero my_machine.py:crane  把远处的发动机换成自己用 wire_model 搭的机器（day、night 是大景，tower 是窗外那一座），--hero-high 高度，--hero-turn 转几度
--uniform "北港|LIFT CREW"（最好用英文）  --duty "PORT CONTROL|DUTY OFFICER"  --truck "移山工坊|YISHAN WORKS"  换衣服和车上的字。
需要：pip install bpy numpy opencv-python-headless OpenEXR pillow fonttools brotli（bpy 对 Python 版本有要求，装不上就用现成的图）。
渲完会打印要贴进 plates.js 的那一行。"""

import argparse, os, sys, subprocess, json, shutil

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错
HERE = os.path.dirname(os.path.abspath(__file__))
P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
P.add_argument('what')
P.add_argument('--screens', default='screens')
P.add_argument('-o', '--out', default='plates')
P.add_argument('--name', help='存成什么名字，默认和场景同名')
P.add_argument('--draft', action='store_true')
P.add_argument('--work', default='render', help='中间文件放哪')
P.add_argument('--tex', default='tex')
P.add_argument('--uniform')
P.add_argument('--duty')
P.add_argument('--truck')
P.add_argument('--hero', help='机器.py:函数，把发动机换成自己搭的机器（day、night、tower）')
P.add_argument('--hero-high', type=float)
P.add_argument('--hero-turn', type=float)
a = P.parse_args()
E = dict(
    os.environ, WE_OUT=os.path.abspath(a.work), WE_SCREENS=os.path.abspath(a.screens), WE_TEX=os.path.abspath(a.tex)
)
[
    E.__setitem__('WE_' + k.upper(), v)
    for k, v in (
        ('uniform', a.uniform),
        ('duty', a.duty),
        ('truck', a.truck),
        ('hero', a.hero and os.path.abspath(a.hero.rsplit(':', 1)[0]) + ':' + a.hero.rsplit(':', 1)[1]),
        ('hero_high', a.hero_high),
        ('hero_turn', a.hero_turn),
    )
    if v
]
E = {k: str(v) for k, v in E.items()}


def run(script, *args):
    print('→', script, *args, flush=True)
    r = subprocess.run(
        [sys.executable, os.path.join(HERE, script), *map(str, args)],
        env=E,
        capture_output=True,
        encoding='utf-8',
        errors='replace',
    )
    out = r.stdout + r.stderr
    if r.returncode or 'Traceback' in out:
        sys.exit(out[-1800:])


os.makedirs(a.out, exist_ok=True)
w = a.work
name = a.name or a.what.split(':')[-1]
D = a.draft


def webp(src, dst, q=84):
    import cv2, numpy as np

    cv2.imencode('.webp', cv2.imdecode(np.fromfile(src, 'u1'), 1), [cv2.IMWRITE_WEBP_QUALITY, q])[1].tofile(dst)
    print('存好', dst, os.path.getsize(dst) // 1024, 'KB')


if a.what in ('tower', 'hall'):
    W, S = (1100, 12) if D else (2400, 44)
    if a.what == 'tower' and not os.path.exists(w + '/view.png'):
        run('base_day.py', *((1000, 10) if D else (2600, 32)), 'window')
        run('grade.py', 'day', 'window')
        shutil.copy(w + '/day-window.png', w + '/view.png')
    run('rooms.py', a.what, 'back', W, S)
    run('rooms.py', a.what, 'people', W, S)
    run('grade.py', 'room', a.what)
    shutil.copy(f'{w}/{a.what}.webp', f'{a.out}/{name}.webp')
    shutil.copy(f'{w}/{a.what}-people.webp', f'{a.out}/{name}-people.webp')
    q = json.load(open(f'{w}/{a.what}.json', encoding='utf-8'))['main']
    x0 = min(p[0] for p in q)
    x1 = max(p[0] for p in q)
    y0 = min(p[1] for p in q)
    print(
        f"看整张：{w}/{a.what}.png\n贴进 plates.js 的 rooms：\n  {name}: {{ back: 'plates/{name}.webp', front: 'plates/{name}-people.webp', w: {W}, h: {W//2}, screen: [{x0:.6f}, {y0:.6f}, {x1-x0:.6f}], d: {5.03 if a.what=='tower' else 25}, people: {3.7 if a.what=='tower' else 3.8} }},"
    )
elif a.what in ('day', 'night'):
    if a.what == 'day':
        run('base_day.py', *((1000, 10) if D else (2600, 36)), 'open')
        run('grade.py', 'day', 'open')
        s = w + '/day-open'
    else:
        run('base_night.py', *((1000, 12) if D else (2800, 56)))
        run('grade.py', 'night')
        s = w + '/night'
    webp(s + '.png', f'{a.out}/{name}.webp')
    shutil.copy(s + '-depth.png', f'{a.out}/{name}-depth.png')
    print('视差用的深度图', f'{a.out}/{name}-depth.png')
elif a.what.startswith('space:'):
    m = a.what[6:]
    sq = m in ('globe', 'moon')
    os.path.exists(a.tex + '/earth-blue-marble.jpg') and os.path.exists(a.tex + '/moon_h.png') or run(
        'textures.py', os.path.abspath(a.tex)
    )
    run('space.py', m, *((600 if sq else 1000, 24) if D else (900 if sq else 2600, 96 if sq else 64)))
    run('grade.py', 'space', m)
    webp(f'{w}/{m}.png', f'{a.out}/{name}.webp') if not sq else shutil.copy(f'{w}/{m}.png', f'{a.out}/{name}.png')
else:
    sys.exit('没有这个场景：' + a.what)
