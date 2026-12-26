#!/usr/bin/env python3
"""能不能打：一层一层看，哪里悬空、哪里太薄、哪里会糊死。pip install "manifold3d>=4" numpy
  python inspect_print.py lamp                         # wekit 写出来的文件夹：查里面每一件
  python inspect_print.py a.stl b.stl                  # 任何 STL，按打印时躺着的样子放好再查
  --nozzle .4 --layer .2 --bed 180 180 180 --bridge 22
结论三种：「过」；「看一下」列出位置，自己判断；「不行」先改再打。查完再用 slice_print.py 真切一遍，两个都过才算数。"""

import argparse, glob, json, math, os, sys

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错
import numpy as np
from manifold3d import Manifold, CrossSection as CS, Mesh, JoinType, Error


def load(path):
    b = open(path, 'rb').read()
    n = int(np.frombuffer(b[80:84], '<u4')[0]) if len(b) > 84 else 0
    if len(b) == 84 + 50 * n:
        a = np.frombuffer(b[84:], dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
        v = a['v'].reshape(-1, 3).astype('f8')
    else:
        v = np.array(
            [
                [float(q) for q in l.split()[1:4]]
                for l in b.decode('utf8', 'replace').splitlines()
                if l.strip().startswith('vertex')
            ]
        )
    u, i = np.unique(np.round(v / 1e-4).astype('i8'), axis=0, return_inverse=True)
    t = i.reshape(-1, 3)
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])]
    m = Manifold(Mesh((u * 1e-4).astype('f4'), t.astype('u4')))
    return m


size = lambda g: 0 if g.is_empty() else g.area()
grow = lambda g, d: g.offset(d, JoinType.Miter, 2)


def reach(p, sup, top=80):
    """这块悬空的地方，最远的一点离支撑多远"""
    lo, hi = 0, top
    for _ in range(9):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if size(p - sup.offset(m, JoinType.Round, 2, 24)) < 0.02 else (m, hi)
    return hi


def center(p):
    b = p.bounds()
    return round((b[0] + b[2]) / 2, 1), round((b[1] + b[3]) / 2, 1)


def look(name, m, a):
    bad = []
    see = []
    ok = []
    if m.status() != Error.NoError or m.is_empty():
        return ['网格没有闭合，切片软件会自己猜着补；在建模软件里修好再导出'], [], []
    k = len(m.decompose())
    (bad if k > 1 else ok).append(f'有 {k} 块互不相连，会散开' if k > 1 else '一整块，闭合')
    b = m.bounding_box()
    w, d, h = (b[i + 3] - b[i] for i in range(3))
    fit = sorted((w, d))[0] <= min(a.bed[:2]) and sorted((w, d))[1] <= max(a.bed[:2]) and h <= a.bed[2]
    (ok if fit else bad).append(
        f'{w:.0f} × {d:.0f} × {h:.0f} mm'
        + ('' if fit else f'，放不进 {a.bed[0]:g} × {a.bed[1]:g} × {a.bed[2]:g} 的机器')
    )
    z = np.arange(b[2] + a.layer / 2, b[5], a.layer)
    S = [m.slice(float(q)) for q in z]
    H = lambda i: round((i + 1) * a.layer, 1)
    foot = size(S[0])
    if h > 4 * math.sqrt(max(foot, 1)):
        see.append(f'又高又细（高 {h:.0f}，底面只有 {foot:.0f} mm²），加 4 mm 裙边')
    B = []
    C = []
    I = []
    T = []
    G = []
    K = []
    for i in range(len(S)):
        g = S[i]
        if g.is_empty():
            continue
        t = g - grow(grow(g, -a.wall / 2 + 0.01), a.wall / 2 + 0.02)
        T += [(size(p), H(i), center(p)) for p in t.decompose() if size(p) > a.wall * 2.2] if size(t) > 0.5 else []
        c = grow(grow(g, a.gap / 2), -a.gap / 2 - 0.02) - g.offset(0.02, JoinType.Miter, 2)
        G += [(size(p), H(i), center(p)) for p in c.decompose() if size(p) > a.gap * 4] if size(c) > 0.3 else []
        if i == 0:
            continue
        prev = S[i - 1]
        air = g - prev.offset(a.layer * 1.5, JoinType.Miter, 2) if not prev.is_empty() else g
        for p in (air.decompose() if size(air) > 0.8 else []):
            if size(p) < 0.8:
                continue
            sup = g ^ prev
            near = p.offset(0.6) ^ sup if not sup.is_empty() else sup
            if size(near) < 0.1:
                I.append((size(p), H(i), center(p)))
                continue
            r = reach(p, sup)
            held = size(p ^ near.hull()) / size(p)  # 两头都有东西托着就是搭桥，只有一头是悬臂
            (B if held > 0.8 else C).append((r, H(i), center(p), size(p)))
        if i + 3 < len(S):
            q = (g - prev.offset(0.3)) - S[i + 3].offset(0.3) if not prev.is_empty() else g
            q = q.offset(-0.4).offset(0.4) if not q.is_empty() else q
            if size(q) > 3:
                K.append((size(q), H(i), center(q)))
    where = lambda L: '；'.join(f'高 {x[1]:g} 处 ({x[2][0]:g}, {x[2][1]:g})' for x in L[:3]) + (
        f'……共 {len(L)} 处' if len(L) > 3 else ''
    )
    if I:
        bad.append('凭空开始打的一块：' + where(sorted(I, reverse=True)))
    L = [c for c in C if c[0] > 1.2]
    L.sort(reverse=True)
    if L:
        (bad if L[0][0] > 2.5 else see).append(
            f'一头悬空，最多伸出 {L[0][0]:.1f} mm：{where(L)}。底下加 45° 斜面，或者换个面朝下'
        )
    L = sorted((b for b in B if b[0] * 2 > a.bridge), reverse=True)
    far = max([b[0] * 2 for b in B] or [0])
    if L:
        see.append(f'搭桥最长约 {far:.0f} mm：{where(L)}。中间会垂一点，看得见的面不要这样')
    elif far > 3:
        ok.append(f'搭桥最长约 {far:.0f} mm')
    if T:
        T.sort(reverse=True)
        hs = sorted({x[1] for x in T})
        see.append(f'比 {a.wall:g} mm 薄的墙：高 {hs[0]:g} 到 {hs[-1]:g} 之间，最大一处在 {where(T[:1])}')
    if G:
        G.sort(reverse=True)
        see.append(f'窄于 {a.gap:g} mm 的缝会糊死：' + where(G))
    if K:
        K.sort(reverse=True)
        see.append('只有两三层厚的薄皮：' + where(K))
    return bad, see, ok


if __name__ == '__main__':
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    P.add_argument('what', nargs='+')
    P.add_argument('--nozzle', type=float, default=0.4)
    P.add_argument('--layer', type=float, default=0.2)
    P.add_argument('--bed', type=float, nargs=3, default=[180, 180, 180])
    P.add_argument('--bridge', type=float, default=22)
    P.add_argument('--wall', type=float, help='最薄的墙，默认两道线')
    P.add_argument('--gap', type=float, default=0.3)
    a = P.parse_args()
    a.wall = a.wall or 2 * a.nozzle - 0.02
    F = [q for w in a.what for q in (sorted(glob.glob(w + '/print/*.stl')) if os.path.isdir(w) else [w])]
    n = 0
    if not F:
        sys.exit('没找到 STL')
    for f in F:
        bad, see, ok = look(f, load(f), a)
        n += bool(bad)
        print(
            ('不行  ' if bad else '看一下' if see else '过    '),
            os.path.splitext(os.path.basename(f))[0],
            '｜',
            '，'.join(ok),
        )
        [print('        ✗', x) for x in bad]
        [print('        ·', x) for x in see]
    sys.exit(1 if n else 0)
