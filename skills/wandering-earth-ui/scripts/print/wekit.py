#!/usr/bin/env python3
"""实物零件库：用 Python 直接搭出能打印的《流浪地球》味道的零件。pip install "manifold3d>=4" numpy

单位毫米，Z 朝上，正面朝 -Y。剖面（Section）是平面图形，实体（Solid）是立体，都能用 + - 加减。
  from wekit import *
  wall = up(cut_rect(60, 40, 4), 0, 3)                    # 切角板
  m = Model('我的东西'); m.add('壳', wall, paint='light'); m.write('out')
写出来的文件夹给三个脚本用：inspect_print.py 查能不能打，slice_print.py 真切一遍，../blender/product.py 出图。
两个完整例子：assets/print/lamp.py（巨构：一座发动机），assets/print/caddy.py（设备：一只工具舱）。
尺寸都按 0.4 喷嘴、0.2 层高定，换喷嘴时先改 NOZZLE。"""

import json, math, os, random, sys

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错
import numpy as np
from manifold3d import Manifold as Solid, CrossSection as Section, Mesh, JoinType, triangulate

NOZZLE = 0.4
WALL = 3 * NOZZLE  # 最薄的外墙：三道
BRIDGE = 1.3  # 镂空字的桥
FIT = 0.2  # 插槽每侧间隙
M3_TAP, M3_PASS, M3_HEAD, M3_HEAD_H = 2.7, 3.4, 6.4, 3.2  # 直接攻进塑料的孔、通孔、沉头孔
FRAME = 0.7  # 墙框比墙板高出多少
CEIL = 2.0  # 顶板厚


# ------------------------------------------------------------------ 平面图形
def poly(*loops):
    """第一圈是外形，后面几圈是洞。点的顺序随便"""

    def cw(p, ccw):
        a = sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
        return [tuple(map(float, q)) for q in (p if (a > 0) == ccw else p[::-1])]

    s = Section([cw(list(loops[0]), True)])
    for h in loops[1:]:
        s = s - Section([cw(list(h), True)])
    return s


def rect(w, h, x=0, y=0):
    return poly([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)])


def cut_rect(w, h, c=3, x=0, y=0, corners='all'):
    """切角矩形。corners='all' 四角都切，用在箱体；'ne-sw' 只切右上和左下，用在牌子和小窗"""
    k = {'all': (1, 1, 1, 1), 'ne-sw': (1, 0, 1, 0)}[corners]
    L = []  # 左下、右下、右上、左上
    for (sx, sy), f in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), k):
        px, py = x + sx * w / 2, y + sy * h / 2
        if not f:
            L.append((px, py))
            continue
        a, b = (px, py - sy * c), (px - sx * c, py)
        L += [a, b] if sx * sy > 0 else [b, a]
    return poly(L)


def ngon(n, across, turn=None):
    """正多边形，across 是对边距离；每条边的中点朝着 0°、360/n° ……"""
    r = across / 2 / math.cos(math.pi / n)
    return poly([(r * math.cos(math.pi / n * (2 * i + 1)), r * math.sin(math.pi / n * (2 * i + 1))) for i in range(n)])


def circle(d, x=0, y=0, seg=48):
    return poly(
        [(x + d / 2 * math.cos(2 * math.pi * i / seg), y + d / 2 * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    )


def soft(s, r=0.5):
    return s.offset(-r, JoinType.Miter, 4).offset(r, JoinType.Round)  # 凸角倒圆


def join(L):
    L = list(L)
    o = L[0] if L else Section()
    for q in L[1:]:
        o = o + q
    return o


# ------------------------------------------------------------------ 立体
def up(s, z0, z1):
    return s.extrude(z1 - z0).translate((0, 0, z0))


def stand(s, y0, y1):
    """剖面画在正视图里（x 向右，y 向上），做成从 y0 到 y1 厚的立板"""
    return s.extrude(y1 - y0).rotate((90, 0, 0)).translate((0, y1, 0))


def lathe(profile, seg=128):
    return poly(profile).revolve(seg)  # profile 是 (半径, 高度)


def rod(d, z0, z1, x=0, y=0, seg=48):
    return up(circle(d, x, y, seg), z0, z1)


def box(x0, x1, y0, y1, z0, z1):
    return Solid.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def hull(points):
    return Solid.hull_points([tuple(map(float, p)) for p in points])


def frustum(rect0, z0, rect1, z1):
    """两个矩形之间的斜台：(x0,x1,y0,y1)"""
    return hull([(x, y, z) for (a, b, c, d), z in ((rect0, z0), (rect1, z1)) for x in (a, b) for y in (c, d)])


def move(s, x=0, y=0, z=0):
    return s.translate((x, y, z))


def turn(s, deg):
    return s.rotate((0, 0, deg)) if isinstance(s, Solid) else s.rotate(deg)


def spin(s, n, start=0):
    return join(turn(s, start + 360 / n * i) for i in range(n))


def bevel_plate(s, t, b=0.5, b0=None):
    """把剖面拉成 t 厚的板，上下两圈棱都倒 45°。b 上面，b0 下面（默认一样）。棱能接住光，下面那圈还能防首层外溢"""
    b0 = b if b0 is None else b0
    P = [np.array(p, float) for p in s.to_polygons()]

    def inset(p, d):
        e = np.roll(p, -1, 0) - p
        e /= np.linalg.norm(e, axis=1)[:, None]
        n1 = np.c_[-e[:, 1], e[:, 0]]
        n0 = np.roll(n1, 1, 0)
        return p + d * (n0 + n1) / (1 + (n0 * n1).sum(1))[:, None]

    Z = [(0, b0)] + ([(b0, 0)] if b0 else []) + ([(t - b, 0)] if b else []) + [(t, b)]
    V = []
    F = []
    sizes = [len(p) for p in P]
    N = sum(sizes)
    for z, d in Z:
        V += [np.c_[inset(p, d) if d else p, np.full(len(p), z)] for p in P]
    for k in range(len(Z) - 1):
        o = 0
        for n in sizes:
            for i in range(n):
                a, q = o + i + k * N, o + (i + 1) % n + k * N
                F += [(a, q, q + N), (a, q + N, a + N)]
            o += n
    tri = lambda d: np.array(triangulate([inset(p, d) if d else p for p in P]))
    F = np.vstack([np.array(F), tri(b0)[:, ::-1], tri(b) + (len(Z) - 1) * N])
    m = Mesh(np.vstack(V).astype('f4'), F.astype('u4'))
    o = Solid(m)
    if o.is_empty() or o.volume() <= 0:
        raise ValueError('倒角太大：有的边比倒角还短，把 b 调小，或者删掉那条短边')
    return o


# ------------------------------------------------------------------ 大中小：柱子的外轮廓
def floors(p, q, n, depth=0.55, h=0.8):
    """从 p 到 q 的斜边上切 n 道小台阶，看起来就是一层层楼"""
    p, q = np.array(p, float), np.array(q, float)
    u = (q - p) / np.linalg.norm(q - p)
    nr = np.array([-abs(u[1]), -abs(u[0])]) if u[0] < 0 else np.array([-1.0, 0.0])
    nr /= np.linalg.norm(nr)
    L = []
    for i in range(n):
        c = p + (q - p) * ((i + 0.5) / n)
        a, b = c - u * h / 2, c + u * h / 2
        L += [tuple(a), tuple(a + nr * depth), tuple(b + nr * depth), tuple(b)]
    return L


def outer_edge(blocks, beams=None, c=1.2, lip=1.2):
    """巨构柱子的外沿，从地面往上。blocks 是几个大块 (外半径, 底高, 顶高)，块和块之间自动接成台阶或斜梁。
    beams={0: 6} 表示第 0 块上面那根斜梁切 6 层楼。块要少而大：三到五个，均匀的小台阶会像积木"""
    beams = beams or {}
    L = []
    for i, (r, z0, z1) in enumerate(blocks):
        if i == 0:
            L.append((r, z0))
        else:
            L += [(r - lip, z0), (r, z0 + lip)] if blocks[i - 1][2] < z0 - 0.1 else [(r, L[-1][1])]
        L += [(r, z1 - c), (r - c, z1)]
        if i + 1 < len(blocks) and blocks[i + 1][1] > z1 + 0.1:
            p = (r - c - 2.4, z1)
            q = (blocks[i + 1][0] - lip, blocks[i + 1][1])
            L.append(p)
            L += floors(p, q, beams[i]) if beams.get(i) else []
    return L


# ------------------------------------------------------------------ 墙：框、凹板、窗、管
def windows(cols, rows, keep=0.72, seed=1, w=1.4, h=1.6, hidden=()):
    """一片窗：列中心、行底高，随机熄掉一些。hidden 里的 (左, 右, 顶高) 前面有建筑挡着，不开窗"""
    r = random.Random(seed)
    return [
        (u, z, w, h)
        for z in rows
        for u in cols
        if r.random() < keep and not any(u + w / 2 > a and u - w / 2 < b and z < t for a, b, t in hidden)
    ]


def wall_cut(w, h, panes=(), doors=(), margin=1.6, thick=WALL, frame=FRAME, panel=True):
    """从一面墙上切掉的部分。墙面在 y=0，朝 -Y，底边 z=0，中线 x=0。
    凹板四边斜 45°，所以上沿不用支撑；panes 是打穿的窗 (中心, 底高, 宽, 高)；doors 是再凹 0.35 的门，后面还剩 0.85"""
    P = []
    if panel:
        x, z0, z1 = w / 2 - margin, margin, h - margin
        P.append(
            hull(
                [
                    (sx * (x - d), y, z)
                    for y, d in ((-0.01, -0.01), (frame, frame))
                    for sx in (-1, 1)
                    for z in (z0 + d, z1 - d)
                ]
            )
        )
    P += [box(u - a / 2, u + a / 2, -1, frame + thick + 1, z, z + b) for u, z, a, b in panes]
    P += [box(u - a / 2, u + a / 2, -1, frame + 0.35, z, z + b) for u, z, a, b in doors]
    return join(P)


def pipes(us, z0, z1, d=1.3, frame=FRAME):
    return join(rod(d, z0, z1, u, frame, 16) for u in us)  # 贴在凹板上的竖管


def on_side(s, R, k, n):
    return turn(s.translate((0, -R, 0)), 360 / n * k)  # 把墙上的东西放到 n 边形第 k 面；第 0 面朝正前方，逆时针数


def yard(boxes, z, k, n):
    return turn(
        join(box(y0, y1, -x1, -x0, z - 0.4, z + h) for x0, x1, y0, y1, h in boxes), 360 / n * k
    )  # 平台上的厂房和货箱：(离轴近, 远, 左, 右, 高)


# ------------------------------------------------------------------ 里面掏空，不用支撑
def sector(n, x0, x1, off, z):
    c, s = math.cos(math.pi / n), math.sin(math.pi / n)
    g = lambda x: x * s / c - off / c
    return [(sg * g(x), -x, z) for x in (x0, x1) for sg in (-1, 1)]


def hollow(n, x0, x1, z0, z1, groove=0, tab=0, fin=1.6, side=2.0, stop=None):
    """n 边形一层楼里掏空的部分：留下 n 片薄肋托住顶板，槽底下的墙沿 45° 张开。
    x0、x1 里外两面墙的位置（到轴的距离）；groove、tab 是顶上插柱子的槽宽和槽深；side 是槽两边的墙，至少 2：顶板搭桥的两头要踩在它上面。
    stop：薄肋到这里为止，再往外是厚墙。有槽从外面切进来时写成“槽的内端减 1.6”，不然槽会和里面打通，墙脚也站不稳"""
    zc = z1 - CEIL
    if not groove:
        return spin(hull(sector(n, x0, x1, fin / 2, z0 - 0.01) + sector(n, x0, x1, fin / 2, zc)), n)
    a, b = fin / 2, groove / 2 + side
    zf = z1 - tab - 1.8
    zh = zf - (b - a)
    lo = stop or x1
    q = math.tan(math.pi / n)
    xb = max(x0, (b + 0.15) / math.sin(math.pi / n))
    return spin(
        hull(sector(n, x0, lo, a, z0 - 0.01) + sector(n, x0, lo, a, zh))
        + hull(sector(n, xb, lo, a, zh - 0.01) + sector(n, xb, lo, b, zf))
        + hull(sector(n, xb, x1, b, z0 - 0.01) + sector(n, xb, x1, b, zc)),
        n,
    )


# ------------------------------------------------------------------ 镂空字、塔吊、螺丝
def stencil(text, h, bridge=BRIDGE, gap=None):
    """镂空字的剖面，左右居中，底边在 y=0。桥宽按实物重算：缩小了也不会细到打不出来。字形来自 ../logo.py。
    打穿的字高至少 9，刻进去的至少 12：桥不能细，字再小就认不出来了。更小的标签打印在纸上贴"""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    import logo

    k = h / logo.H
    old = logo.G
    logo.G = max(old, bridge / k)
    x = 0
    S = []
    gap = gap or max(6 * k, bridge)
    try:
        for ch in text.upper():
            if ch == ' ':
                x += 20 * k
                continue
            w, P, Q = logo.glyph(ch)
            f = lambda p: [(x + a * k, h - b * k) for a, b in p]
            S.append(
                Section.even_odd([f(p) for p in P])
                if hasattr(Section, 'even_odd')
                else Section([f(p) for p in P], __import__('manifold3d').FillRule.EvenOdd)
            )
            if ch == 'A':
                S += [poly(f(q)) for q in Q]
            x += w * k + gap
    finally:
        logo.G = old
    return join(S).translate((-(x - gap) / 2, 0))


def number_plate(text, w, h, size=None, t=0.96, cut=0, slit=True):
    """单独一块深色号牌，镂空字，背后贴白纸，后面有灯就会亮。平放打印，换编号只重打这一片。返回 (剖面, 立板)，立板背面在 y=0"""
    size = size or h * 0.62
    s = (cut_rect(w, h, cut, 0, h / 2, 'ne-sw') if cut else rect(w, h, 0, h / 2)) - stencil(text, size).translate(
        (0, (h * (0.87 if slit else 1) - (0.5 if slit else 0) - size) / 2)
    )  # 字放在缝和底边的正中，缝和字之间至少留 0.8
    if slit:
        s = s - rect(w * 0.78, 1, 0, h * 0.87)
    if len(s.decompose()) > 1:
        raise ValueError('这个字有一块会掉下来：桥断了，换大一点的字')
    return s, stand(s, -t, 0)


def lattice(x0, x1, z0, z1, n, t=1.2):
    """桁架杆里的三角孔"""
    L = []
    d = (z1 - z0) / n
    for i in range(n):
        a, b = z0 + i * d, z0 + (i + 1) * d
        p, q = (x0, x1) if i % 2 == 0 else (x1, x0)
        s = 1 if i % 2 == 0 else -1
        L += [
            [(p, a + t * 0.9), (p, b - t * 0.35), (q - s * t * 0.9, b - t * 0.35)],
            [(q, b - t * 0.9), (q, a + t * 0.35), (p + s * t * 0.9, a + t * 0.35)],
        ]
    return join(poly(p) for p in L)


def crane(h=44, jib=31, back=11, t=2.2, peg=4.8):
    """一片塔吊，躺平打印，下面带插脚。h 是臂的高度。插孔开 3.9 × 2.5"""
    m = 1.7
    body = join(
        [
            poly([(-m, 0), (m, 0), (m, h + 4), (0.5, h + 9), (-0.5, h + 9), (-m, h + 4)]),
            poly([(-3.6, 0), (3.6, 0), (3.6, 0.8), (m, 2.7), (-m, 2.7), (-3.6, 0.8)]),
            rect(3.6, peg + 1, 0, -peg / 2 + 0.5),
            poly([(0, h - 0.6), (jib, h - 0.6), (jib, h + 0.6), (0, h + 1.8)]),
            poly([(0, h - 0.6), (-back, h - 0.6), (-back, h + 0.8), (0, h + 1.8)]),
            rect(4, 4, -back + 1.6, h - 1.8),
            poly([(1, h - 0.4), (4.4, h - 0.4), (4.4, h - 2.6), (3.4, h - 3.8), (1, h - 3.8)]),
            rect(2, 1.4, jib * 0.77, h - 1),
            rect(0.9, 8, jib * 0.77, h - 5),
            poly(
                [
                    (jib * 0.77 - 1, h - 8.4),
                    (jib * 0.77 + 1, h - 8.4),
                    (jib * 0.77 + 1, h - 10),
                    (jib * 0.77, h - 11),
                    (jib * 0.77 - 1, h - 10),
                ]
            ),
        ]
    )
    for x1, z1 in ((jib * 0.68, h + 0.2), (-back * 0.89, h + 0.2)):
        a, b = np.array((0, h + 8.4)), np.array((x1, z1))
        u = (b - a) / np.linalg.norm(b - a) * 1.0
        v = np.array((-u[1], u[0])) * 0.45
        body = body + poly([a - v, b - v, b + v, a + v])
    return stand(body - lattice(-0.85, 0.85, 3.2, h - 2, max(3, round((h - 5) / 3.8))), -t / 2, t / 2)


def screw_post(z0, z1, x=0, y=0, d=7.6):
    return rod(d, z0, z1, x, y) - rod(M3_TAP, z1 - 10, z1 + 1, x, y, 24)  # 从床上长起来的螺丝柱


def hanging_boss(z1, x=0, y=0, d=7.4, h=9):
    r = d / 2
    return lathe([(0, z1 - h - r), (0.6, z1 - h - r), (r, z1 - h - 0.6), (r, z1), (0, z1)], 40).translate(
        (x, y, 0)
    )  # 从薄肋上斜着长出来的螺丝柱，要正好压在肋上


def screw_hole(z0, z1, x=0, y=0, head=None):
    """M3 通孔；head='bottom' 或 'top' 开沉头孔"""
    s = rod(M3_PASS, z0 - 1, z1 + 1, x, y, 24)
    return (
        s
        if not head
        else s
        + (
            rod(M3_HEAD, z0 - 1, z0 + M3_HEAD_H + 0.6, x, y)
            if head == 'bottom'
            else rod(M3_HEAD, z1 - M3_HEAD_H, z1 + 1, x, y)
        )
    )


def m3(length=10):
    return rod(5.5, 0, 3, seg=32) - up(ngon(6, 2.5), 1.4, 3.1) + rod(3, -length, 0.01, seg=24)  # 螺丝，头底面在 z=0


# ------------------------------------------------------------------ 收成一件
LAY = {
    None: (0, 0, 0),
    'up': (0, 0, 0),
    'down': (180, 0, 0),
    'front': (90, 0, 0),
    'back': (-90, 0, 0),
    'left': (0, -90, 0),
    'right': (0, 90, 0),
}  # 哪一面贴着打印床


def write_stl(path, s):
    m = s.to_mesh()
    v = np.asarray(m.vert_properties)[:, :3].astype('f8')
    t = v[np.asarray(m.tri_verts)]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    a = np.zeros(len(t), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    a['n'] = n
    a['v'] = t
    with open(path, 'wb') as f:
        f.write(b'wekit'.ljust(80) + np.uint32(len(t)).tobytes() + a.tobytes())


class Model:
    """一件东西：有哪些零件、怎么摆、什么料、什么漆、怎么拆开看。write() 写出 model.json 和两套 STL。
    kind='巨构' 出图时有从上往下的水痕；kind='设备' 几乎没有，它待在屋里"""

    def __init__(s, name, kind='巨构', **kw):
        s.d = dict(name=name, kind=kind, parts=[], sheets=[], **kw)
        s.solids = {}

    def add(
        s,
        name,
        solid,
        paint='light',
        at=None,
        lay=None,
        stuff='PLA',
        infill=15,
        printed=True,
        explode=(0, 0, 0),
        burst=0,
        glow=None,
        skin=None,
        inside=False,
        bites=False,
        spots=(),
        brim=0,
        layer='Z',
    ):
        """at：副本的位置，[(x, y, z, 绕 Z 转几度)]，不写就是一件、原地。lay：打印时哪面朝下。
        explode：拆开时移多少；burst：每个副本沿自己的 +X 再散开多少。glow：{'lm': 流明, 'tone': 'cold'|'warm'}，这件会发光。
        skin：半透的回转件给一条 (半径, 高) 线，出图时当单层皮。inside=True：看不见的内壁不上漆，留白。
        bites=True：螺丝。它只该咬住一件，穿过别的件时不碰；咬到两件或者一件都没咬住，说明孔没对齐，会报出来。layer：出图时层纹的方向（躺着打的写 'Y'）。
        spots：同一件上另外点色的几块 [(漆, (x0,x1,y0,y1,z0,z1), 先绕 Z 转几度)]，盒子里的面归它"""
        if solid.is_empty():
            raise ValueError(name + ' 是空的')
        s.solids[name] = solid
        s.d['parts'].append(
            dict(
                name=name,
                paint=paint,
                at=[list(map(float, (*q, 0)[:4])) for q in (at or [(0, 0, 0, 0)])],
                lay=lay,
                stuff=stuff,
                infill=infill,
                printed=printed,
                explode=list(explode),
                burst=burst,
                glow=glow,
                skin=[list(map(float, p)) for p in skin] if skin else None,
                inside=inside,
                bites=bites,
                spots=[[c, list(map(float, b)), float(g)] for c, b, g in spots],
                brim=brim,
                layer=layer,
            )
        )
        return solid

    def sheet(s, name, quads, paint='tape'):
        s.d['sheets'].append(
            dict(name=name, paint=paint, quads=[[list(map(float, p)) for p in q] for q in quads])
        )  # 纸、胶带：只出图用

    def write(s, out, clash=True):
        for k in ('parts', 'print'):
            os.makedirs(os.path.join(out, k), exist_ok=True)
        for p in s.d['parts']:
            q = s.solids[p['name']]
            write_stl(f"{out}/parts/{p['name']}.stl", q)
            b = q.bounding_box()
            p['size'] = [round(b[i + 3] - b[i], 1) for i in range(3)]
            p['cm3'] = round(q.volume() / 1000, 2)
            if p['printed']:
                r = q.rotate(LAY[p['lay']])
                c = r.bounding_box()
                write_stl(f"{out}/print/{p['name']}.stl", r.translate((-(c[0] + c[3]) / 2, -(c[1] + c[4]) / 2, -c[2])))
        json.dump(s.d, open(out + '/model.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(s.d['name'], '写好了：', out)
        hit = s.clash() if clash else []
        (
            print(
                '零件互相不打架'
                if not hit
                else '重叠的零件（mm³）：' + '，'.join(f'{a} 和 {b} {v:.2f}' for a, b, v in hit)
            )
            if clash
            else None
        )

    def sweep(s, name, move, skip=(), n=12):
        """会动、要插拔的零件走一趟：从原位到 move，分 n 步，看路上撞不撞"""
        P = {p['name']: p for p in s.d['parts']}
        put = lambda q: [s.solids[q['name']].rotate((0, 0, a)).translate((x, y, z)) for x, y, z, a in q['at']]
        rest = [
            (p['name'], q)
            for p in s.d['parts']
            if p['name'] not in (name, *skip) and not p.get('bites')
            for q in put(p)
        ]
        hit = {}
        for i in range(n + 1):
            for me in put(P[name]):
                g = me.translate(tuple(m * i / n for m in move))
                for k, q in rest:
                    v = (g ^ q).volume()
                    if v > 0.6:
                        hit[k] = max(hit.get(k, (0, 0)), (round(v, 1), i))
        print(
            f'{name} 走 {move}：'
            + ('一路不碰' if not hit else '，'.join(f'撞 {k}（第 {i} 步，{v} mm³）' for k, (v, i) in hit.items()))
        )
        return hit

    def clash(s, least=0.6):
        """两两求交：装好以后谁和谁占了同一块地方。0.6 立方毫米以下当是故意的凸筋"""
        L = []
        for p in s.d['parts']:
            L += (
                []
                if p.get('bites')
                else [(p['name'], s.solids[p['name']].rotate((0, 0, a)).translate((x, y, z))) for x, y, z, a in p['at']]
            )
        B = [q.bounding_box() for _, q in L]
        out = {}
        loose = {p['name'] for p in s.d['parts'] if not p['printed']}
        for i in range(len(L)):
            for j in range(i):
                if L[i][0] == L[j][0] and L[i][0] in loose:
                    continue
                if all(B[i][k] < B[j][k + 3] and B[j][k] < B[i][k + 3] for k in range(3)):
                    v = (L[i][1] ^ L[j][1]).volume()
                    if v > least:
                        k = tuple(sorted((L[i][0], L[j][0])))
                        out[k] = max(out.get(k, 0), v)
        P = [
            (p['name'], q.translate((x, y, z)), (q.translate((x, y, z))).bounding_box())
            for p in s.d['parts']
            if p['printed']
            for x, y, z, a in p['at']
            for q in [s.solids[p['name']].rotate((0, 0, a))]
        ]
        for p in s.d['parts']:
            for i, (x, y, z, a) in enumerate(p['at'] if p.get('bites') else []):
                g = s.solids[p['name']].rotate((0, 0, a)).translate((x, y, z))
                b = g.bounding_box()
                L = [
                    n
                    for n, q, c in P
                    if all(b[k] < c[k + 3] and c[k] < b[k + 3] for k in range(3)) and (g ^ q).volume() > 0.3
                ]
                if len(L) != 1:
                    print(
                        f"{p['name']} 第 {i+1} 颗 ({x:.1f}, {y:.1f}, {z:.1f})："
                        + ('一件都没咬住' if not L else '同时咬到 ' + '、'.join(L) + '，孔没对齐')
                    )
        return [(*k, v) for k, v in out.items()]
