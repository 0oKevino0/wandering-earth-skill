#!/usr/bin/env python3
"""例二，设备：一只桌面工具舱。替做模型的人把一天要用的笔、尺、螺丝刀和螺丝，一趟从架子搬到桌上。原创造型，非官方同人作品。
  python caddy.py -o caddy                       # 写出 caddy/model.json、caddy/parts、caddy/print
  python caddy.py -o caddy --number T-08         # 换编号：前面的号牌和侧面的刻字一起变
正面朝 -Y，桌面在 z=-6（底脚的底）。舱体是一条沿前后方向拉出来的截面：背面贴着打印床立着打，梁、导轨、燕尾槽全在截面里，一次成型，不用支撑。"""

import argparse, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../scripts/print'))
from wekit import *

A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
A.add_argument('-o', '--out', default='caddy')
A.add_argument('--number', default='T-21')
a = A.parse_args()

W, H, D, C = 132, 88, 86, 12  # 宽、高、深、切角。全身只有 12 和 3 两档切角
F, B = -D / 2, D / 2  # 舱体的前后两面
SHELF = 37  # 隔板的底：下面是抽屉，上面插笔
SCREW = [
    (sx * x, z) for sx in (-1, 1) for x, z in ((58.9, 18), (58.9, 48), (48, 77.5))
]  # 前框的六颗螺丝，左右对称，受力的地方才有


def inner(d):
    return cut_rect(W - 2 * d, H - 2 * d, C - 0.586 * d, 0, H / 2)  # 里圈切角要比外圈小一点，墙才一样厚


def tail(g=0):
    return poly(
        [(-5 - g, -0.1), (5 + g, -0.1), (7 + g, 2.4 + g), (-7 - g, 2.4 + g)]
    )  # 燕尾：底脚从前面推进去，前框一装就锁住


def body():
    s = cut_rect(W, H, C, 0, H / 2) - (inner(2.4) - rect(W, 5, 0, 2.5))  # 外壳，底板加厚到 5
    s = s + (
        rect(W - 3, 2.4, 0, SHELF + 1.2) + join(rect(1.8, SHELF - 3, sx * 53.9, SHELF / 2 + 1.5) for sx in (-1, 1))
    )  # 隔板和抽屉两边的导轨
    s = (
        s
        + join(circle(9.4, x, z) for x, z in SCREW if abs(x) > 50)
        + join(rect(9, 12, sx * 48, 78) for sx in (-1, 1))
        + circle(9, 0, 42)
    )  # 螺丝柱、两根顶梁、插扣的转轴座
    s = s ^ cut_rect(W, H, C, 0, H / 2)
    s = s - rect(104, 8, 0, H) - join(tail(0.2).translate((sx * 38, 0)) for sx in (-1, 1))  # 顶上让出盖板的位置
    o = stand(s, F, B) + stand(cut_rect(W, H, C, 0, H / 2), B - 3, B)  # 背板，也挡住燕尾槽的后端
    # 侧面：凹板、三条长缝、刻进去的大编号
    side = lambda k: on_side(wall_cut(D - 6, H - 2 * C, (), margin=3).translate((0, 0, C)), W / 2, k, 4)
    o = (
        o
        - side(1)
        - side(3)
        - join(on_side(box(-30, 8, -1, 4, 24 + 7 * i, 27 + 7 * i), W / 2, k, 4) for i in range(3) for k in (1, 3))
    )
    n = stencil(a.number, 15, 0.8)
    o = o - join(on_side(stand(n.translate((-6, 53)), -1, FRAME + 0.6), W / 2, k, 4) for k in (1, 3))
    o = o - join(rod(M3_TAP, -10, 1, seg=24).rotate((90, 0, 0)).translate((x, F, z)) for x, z in SCREW + [(0, 42)])
    return o - join(rod(M3_TAP, 74, 85, sx * 48, y, 24) for sx in (-1, 1) for y in (-26, 30))


def frame():
    s = (
        cut_rect(W, H, C, 0, H / 2)
        - cut_rect(105.4, 32.2, 3, 0, 21)
        - join(rect(26, 2.4, 30, 54 + 6 * i) for i in range(4))
    )  # 抽屉口、右上一组散热缝
    o = bevel_plate(s, 3.2, 0.8, 0.3).rotate((90, 0, 0)).translate((0, F, 0))
    o = o - stand(cut_rect(47, 19, 3, -26, 63.5, 'ne-sw'), F - 4, F - 2.5)  # 号牌坐在 0.7 深的窝里
    return (
        o
        - join(
            (rod(M3_PASS, -1, 9, seg=24) + (rod(M3_HEAD, 1.6, 9) if (x, z) != (0, 42) else rod(0.1, 1, 2)))
            .rotate((90, 0, 0))
            .translate((x, F, z))
            for x, z in SCREW + [(0, 42)]
        )
        - stand(circle(2.1, 0, 49), F - 9, F - 1.4)
    )


def drawer():
    w, h = 104.6, 31.4
    y0 = F - 3.2
    d = B - 3.2 - y0
    # 推到底刚好碰到背板，面板和前框平齐
    o = box(-w / 2, w / 2, y0, y0 + d, 5.3, 5.3 + h) ^ bevel_plate(cut_rect(w, h, 2.7, 0, 21), d, 0.5, 0.8).rotate(
        (90, 0, 0)
    ).translate((0, y0 + d, 0))
    o = (
        o
        - stand(cut_rect(w - 3.6, 2 * h, 1.8, 0, 5.3 + 1.6 + h), y0 + 3, y0 + d - 1.8)
        - box(-w / 2 - 1, w / 2 + 1, y0 + 3, y0 + d + 1, 5.3 + h - 3.4, 60)
    )  # 三面墙比面板矮一截，抽出来时不刮上沿
    o = (
        o + box(-w / 2 + 1.7, w / 2 - 1.7, y0 + 40, y0 + 41.6, 6.8, 28) + box(-0.8, 0.8, y0 + 2.9, y0 + 40.1, 6.8, 28)
    )  # 里面三格
    o = (
        o
        + frustum((-22, 22, y0 + 0.4, y0 + 1), 7.6, (-22, 22, y0 - 7, y0 + 1), 15)
        + box(-22, 22, y0 - 7, y0 + 1, 15, 22)
    )  # 拉手：底下 45°，立着打不用支撑
    o = o - box(-20.2, 20.2, y0 - 5.2, y0 - 0.01, 16, 23)
    return (
        o
        - box(-48, -27, y0 - 1, y0 + 0.5, 18.6, 28.4)
        - stand(stencil('M3', 12, 0.8).translate((36, 18)), y0 - 1, y0 + 0.5)
    )  # 左边贴纸标签的浅窝，右边刻规格


def lid():
    s = (
        rect(103.6, D - 3.4, 0, -0.1)
        - join(circle(11.6, -40 + 16 * i, 24) for i in range(4))
        - cut_rect(33, 3.6, 0.8, 30, 24)
        - join(circle(7.4, -44 + 13 * i, -25) for i in range(5))
        - cut_rect(28, 14, 3, 34, -25)
    )  # 笔、钢尺、螺丝刀、橡皮
    o = bevel_plate(s, 4, 0.6, 0.3)
    o = o - join(
        screw_hole(0, 4, sx * 48, y + 1.5) + rod(M3_HEAD, 2.4, 9, sx * 48, y + 1.5) for sx in (-1, 1) for y in (-26, 30)
    )
    return (o - join(rod(M3_PASS, -1, 9, sx * 40, 1.5, 24) for sx in (-1, 1))).translate((0, -1.5, H - 4))


def handle():
    s = poly(
        [
            (-46, 0),
            (-46, 29),
            (-34, 41),
            (34, 41),
            (46, 29),
            (46, 0),
            (34, 0),
            (34, 24),
            (29, 29),
            (-29, 29),
            (-34, 24),
            (-34, 0),
        ]
    )
    o = bevel_plate(s, 13, 1.5)
    o = o - join(up(rect(0.8, 13, x, 35), z, z + 1) for x in (-24, 24) for z in (-0.5, 12.5))
    o = o.rotate((90, 0, 0)).translate((0, 6.5, 0))
    return (o - join(rod(M3_TAP, -1, 10, sx * 40, 0, 24) for sx in (-1, 1))).translate((0, 0, H))


def foot():
    return stand(tail() + rect(10, 0.6, 0, -0.2), F + 0.2, B - 3.3) + bevel_plate(
        rect(14.6, D - 0.8), 6, 0, 1.6
    ).translate((0, 0, -6))


def latch():
    return bevel_plate(cut_rect(9, 25, 3, 0, -1.5, 'ne-sw'), 3, 0.5).rotate((90, 0, 0)) - (
        rod(3.5, -1, 9, seg=24) + rod(M3_HEAD, 1.9, 9)
    ).rotate((90, 0, 0))


m = Model('桌面工具舱', kind='设备', note='原创造型，非官方同人作品')
m.add('舱体', body(), 'light', lay='back', infill=12, layer='Y')
m.add('前框', frame(), 'dark', lay='back', stuff='PETG', infill=30, explode=(0, -46, 0), layer='Y')
m.add('抽屉', drawer(), 'mid', explode=(0, -120, 0))
m.add('顶板', lid(), 'dark', stuff='PETG', infill=30, explode=(0, 0, 34))
m.add('提手', handle(), 'orange', lay='back', stuff='PETG', infill=40, explode=(0, 0, 62), layer='Y')
m.add('底脚', foot(), 'dark', at=[(-38, 0, 0, 0), (38, 0, 0, 0)], stuff='PETG', infill=40, explode=(0, 0, -26))
m.add(
    '插扣',
    latch(),
    'orange',
    at=[(0, F - 3.4, 42, 0)],
    lay='back',
    stuff='PETG',
    infill=100,
    explode=(0, -64, 0),
    layer='Y',
)
s, p = number_plate(a.number, 46.4, 18.4, 12, cut=3)
m.add('号牌', p.translate((-26, F - 2.52, 54.3)), 'light', lay='back', infill=100, explode=(0, -64, 0), layer='Y')
m.add(
    '红点',
    rod(1.75, 0, 1.8, seg=20).rotate((90, 0, 0)),
    'red',
    at=[(0, F - 1.4, 49, 0)],
    printed=False,
    explode=(0, -46, 0),
)
m.sheet(
    '标签', [[(x, F - 3.2 - 0.45, z) for x, z in ((-46.6, 19), (-28.4, 19), (-28.4, 28), (-46.6, 28))]], 'paper'
)  # 抽屉上的纸标签：写里面真装着什么
bolt = m3()
m.add(
    '前框螺丝',
    bolt.rotate((90, 0, 0)),
    'steel',
    at=[(x, F - 1.6, z, 0) for x, z in SCREW] + [(0, F - 5.3, 42, 0)],
    printed=False,
    bites=True,
    explode=(0, -80, 0),
)
m.add(
    '顶板螺丝',
    bolt,
    'steel',
    at=[(sx * 48, y, H - 1.6, 0) for sx in (-1, 1) for y in (-26, 30)],
    printed=False,
    bites=True,
    explode=(0, 0, 50),
)
m.add(
    '提手螺丝',
    bolt.rotate((180, 0, 0)),
    'steel',
    at=[(sx * 40, 0, H - 4, 0) for sx in (-1, 1)],
    printed=False,
    bites=True,
    explode=(0, 0, 20),
)
m.write(a.out)
m.sweep('抽屉', (0, -76, 0), skip=['插扣', '前框螺丝'])
m.sweep('底脚', (0, -86, 0), skip=['前框'])  # 抽屉拉到头，底脚从前面推进来，路上都不能碰到东西
