#!/usr/bin/env python3
"""把 skill 里的每个脚本真跑一遍，看有没有哪一条在这台电脑上跑不起来。
Run every script in the skill once and report what fails on this machine.

  python tests/smoke.py                      # 缺哪样工具就跳过哪几条 / skips what is not installed
  python tests/smoke.py --only page print    # page 页面和毛笔字  print 三维打印  slice 切片  blender 出图
  python tests/smoke.py --keep out           # 留下做出来的东西

东西都写进一个叫“自检 smoke”的文件夹，名字故意带中文和空格：很多脚本是在这种路径上坏掉的。"""

import argparse, importlib.util, os, shutil, subprocess, sys, tempfile, time

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(encoding='utf-8', errors='replace')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'skills', 'wandering-earth-ui')
S = os.path.join(SKILL, 'scripts')
A = os.path.join(SKILL, 'assets')
P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
P.add_argument('--only', nargs='*', choices=('page', 'print', 'slice', 'blender'))
P.add_argument('--keep')
a = P.parse_args()
BASE = os.path.abspath(a.keep) if a.keep else tempfile.mkdtemp()
T = os.path.join(BASE, '自检 smoke')
os.makedirs(T, exist_ok=True)
t = lambda *p: os.path.join(T, *p)
s = lambda *p: os.path.join(S, *p)
have = lambda *m: all(importlib.util.find_spec(x) for x in m)
SLICER = [p for p in ('prusa-slicer', 'PrusaSlicer', 'prusa-slicer-console') if shutil.which(p)] or [
    p for p in ('/Applications/PrusaSlicer.app', r'C:\Program Files\Prusa3D\PrusaSlicer') if os.path.exists(p)
]
CAN = {
    'page': have('numpy', 'cv2', 'PIL', 'fontTools', 'brotli', 'playwright'),
    'print': have('manifold3d', 'numpy'),
    'slice': have('manifold3d') and bool(SLICER),
    'blender': have('bpy', 'cv2', 'OpenEXR'),
}
# (组, 命令, 应该出现的文件)
JOBS = [
    ('page', [s('new_page.py'), t('single'), '--from', 'single'], 'single/index.html'),
    ('page', [s('new_page.py'), t('film'), '--from', 'film'], 'film/index.html'),
    ('page', [s('new_page.py'), t('tunnel'), '--from', 'tunnel'], 'tunnel/index.html'),
    ('page', [s('new_page.py'), t('tool'), '--from', 'tool'], 'tool/index.html'),
    ('page', [s('new_page.py'), t('club'), '--from', 'club'], 'club/index.html'),
    (
        'page',
        [s('brush.py'), '北港码头', '-o', t('single', 'ink', 'name.webp'), '--role', 'card'],
        'single/ink/name.webp',
    ),
    (
        'page',
        [s('brush.py'), 'BUILD IT', '-o', t('single', 'ink', 'build.webp'), '--role', 'line'],
        'single/ink/build.webp',
    ),
    ('page', [os.path.join(ROOT, 'tests', 'letters.py'), t('letters')], 'letters/browser.png'),
    (
        'page',
        [
            s('wire_model.py'),
            'build',
            os.path.join(A, 'single', 'lines', 'crane.py') + ':crane',
            '-o',
            t('single', 'lines', 'mine.js'),
        ],
        'single/lines/mine.js',
    ),
    (
        'page',
        [
            s('wire_model.py'),
            'shoot',
            t('single', 'lines', 'mine.js'),
            '-o',
            t('single', 'lines', 'mine-w.webp'),
            '--size',
            '760x340',
            '--view',
            'side',
        ],
        'single/lines/mine-w.webp',
    ),
    ('page', [s('logo.py'), 'NORTH PORT', '-o', t('logo.svg')], 'logo.svg'),
    ('page', [s('drawing.py'), 'demo', '-o', t('overlay.svg')], 'overlay.svg'),
    (
        'page',
        [
            s('square_screen.py'),
            t('single', 'plates', 'tower.webp'),
            '--corners',
            '500,300',
            '900,298',
            '902,524',
            '498,526',
            '-o',
            t('dock.webp'),
            '--distance',
            '6',
        ],
        'dock.webp',
    ),
    ('page', [s('shoot.py'), 'board', t('single'), 'lifting', '-o', t('board.png')], 'board.png'),
    ('page', [s('shoot.py'), 'page', t('single'), '-o', t('shots')], 'shots/phone.jpg'),
    ('page', [s('new_page.py'), '--subset', t('single')], None),
    ('page', [s('new_page.py'), '--prune', t('single')], None),
    ('page', [s('check.py'), t('single')], None),
    ('page', [s('check.py'), t('film')], None),
    ('page', [s('check.py'), t('club')], None),
    ('page', [s('new_page.py'), '--inline', t('single'), '-o', t('one.html')], 'one.html'),
    (
        'page',
        [os.path.join(ROOT, 'tools', 'build_demo.py'), t('site'), '--url', 'https://example.org/we'],
        'site/sitemap.xml',
    ),
    ('print', [os.path.join(A, 'print', 'lamp.py'), '-o', t('lamp')], 'lamp/model.json'),
    ('print', [os.path.join(A, 'print', 'caddy.py'), '-o', t('caddy')], 'caddy/model.json'),
    ('print', [s('print', 'inspect_print.py'), t('lamp')], None),
    ('print', [s('print', 'inspect_print.py'), t('caddy')], None),
    ('print', [s('print', 'heat.py'), '--watt', '5', '--length', '.42', '--tube', '24.4', '--tall', '205'], None),
    ('slice', [s('print', 'slice_print.py'), t('caddy')], 'caddy/gcode'),
    (
        'blender',
        [
            s('blender', 'render.py'),
            'day',
            '--draft',
            '--hero',
            os.path.join(A, 'club', 'mule.py') + ':mule',
            '-o',
            t('hero'),
        ],
        'hero/day.webp',
    ),
    ('blender', [s('blender', 'product.py'), t('caddy'), '--view', 'clay', '--draft', '-o', t('clay.jpg')], 'clay.jpg'),
]
bad = []
n = 0
skipped = set()
for g, cmd, out in JOBS:
    if a.only and g not in a.only:
        continue
    if not CAN[g] or (g == 'slice' or 'product.py' in cmd[0]) and not os.path.exists(t('caddy')):
        skipped.add(g)
        continue
    name = os.path.basename(cmd[0]) + ' ' + ' '.join(os.path.relpath(c, T) if c.startswith(T) else c for c in cmd[1:])
    t0 = time.time()
    r = subprocess.run([sys.executable, *cmd], cwd=T, capture_output=True)
    txt = (r.stdout + r.stderr).decode('utf-8', 'replace')
    n += 1
    why = '' if r.returncode == 0 else txt.strip().splitlines()[-1][:300] if txt.strip() else f'exit {r.returncode}'
    if not why and out and not os.path.exists(t(*out.split('/'))):
        why = '没有写出 ' + out
    if not why and '\ufffd' in txt:
        why = '输出不是 UTF-8'
    print(
        ('  好  ' if not why else '  坏  ') + f'{time.time()-t0:5.1f}s  ' + name + (f'\n        {why}' if why else ''),
        flush=True,
    )
    why and bad.append(name)
if skipped:
    print('跳过（没装需要的工具）/ skipped, tools not installed：' + '、'.join(sorted(skipped)))
if not a.keep:
    shutil.rmtree(BASE, ignore_errors=True)
print(f'{n} 条里坏了 {len(bad)} 条 / {len(bad)} of {n} failed')
sys.exit(1 if bad else 0)
