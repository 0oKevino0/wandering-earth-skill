#!/usr/bin/env python3
"""例一，巨构：一座发动机，做成 26 厘米高的台灯。原创造型，非官方同人作品。
  python lamp.py -o lamp                     # 几秒钟，写出 lamp/model.json、lamp/parts（装好的位置）、lamp/print（躺在床上）
  python lamp.py -o lamp --number 21         # 换一个编号，只有号牌变
  python lamp.py -o mass --mass              # 第一步的灰模：只有大体块，先看剪影
原点在中轴、桌面是 z=0、正面朝 -Y。十六根肋柱围着一根发光的柱子，下面三层台地。"""

import argparse, math, os, random, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../scripts/print'))
from wekit import *

A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
A.add_argument('-o', '--out', default='lamp')
A.add_argument('--number', default='07')
A.add_argument('--mass', action='store_true')
a = A.parse_args()

N = 16
SEC = 360 / N  # 十六面；第 k 面从正前方逆时针数
BASE = 8.0
T = [28.0, 40.0, 52.0]
R = [78.7, 62.6, 46.6]  # 底板厚；三层台地的顶高和对边半径
RIB = 5.0
TAB = 3.4
FOOT = 75.8  # 肋柱厚、插进台地多深、外腿内沿
GROOVE = RIB + 2 * FIT
on_corner = lambda r, k: (
    r * math.cos(math.radians(-90 + SEC * (k + 0.5))),
    r * math.sin(math.radians(-90 + SEC * (k + 0.5))),
)  # 肋柱都站在棱上
SCREWS = [2, 6, 10, 14]  # 哪几根肋柱底下有螺丝

# ---------------------------------------------------------------- 第一步：灰模。十几行，剪影不对就在这里改，不要带着细节改
if a.mass:
    m = Model('灰模')
    m.add('底板', up(ngon(N, 172), 0, BASE), 'dark')
    m.add('台地', join(up(ngon(N, 2 * R[i]), BASE if i == 0 else T[i - 1], T[i]) for i in range(3)), 'mid')
    m.add('光柱', lathe([(0, 52), (22.9, 52), (22.9, 95), (12.7, 95), (11, 264), (0, 264)]), 'glow')
    m.add(
        '肋柱',
        stand(
            poly(
                [
                    (82.6, 8.4),
                    (82.6, 30),
                    (76, 36),
                    (60.8, 42.8),
                    (60.8, 48),
                    (48.4, 58),
                    (48.4, 68),
                    (39, 88),
                    (35.4, 107.4),
                    (27.6, 107.4),
                    (27.6, 94),
                    (23, 94),
                    (23, 52),
                    (46, 52),
                    (46, 40),
                    (62, 40),
                    (62, 28),
                    (78, 28),
                    (78, 8.4),
                ]
            ),
            -2.5,
            2.5,
        ),
        'light',
        at=[(0, 0, 0, -90 + SEC * (k + 0.5)) for k in range(N)],
    )
    m.write(a.out, clash=False)
    sys.exit()


# ---------------------------------------------------------------- 肋柱：眼睛看到的都在这条轮廓里
# 四个大块，块之间一段缓一段陡；最后那根长斜梁切成八层楼。大块三到五个就够，多了像积木
def pier():
    out = (
        [
            (82.6, BASE + 0.4),
            (82.6, 13),
            (81.4, 14.2),
            (81.4, 19),
            (82.6, 20.2),
            (82.6, 27.2),
            (80.4, 29.4),
            (80.4, 32),
            (76.2, 32),  # 外腿和第一座门楼，下面跨过环路
            (76.2, 35.2),
            (75, 36.4),
            (67.4, 36.4),
            (67.4, 38.6),
            (66.2, 39.8),
            (65.4, 39.8),
            (65.4, 42.8),
            (60.8, 42.8),
            (60.8, 44),
            (59.8, 45),
            (59.8, 49.6),
            (58.6, 50.8),
            (52, 50.8),
            (52, 52.8),
            (50.8, 54),
            (49.8, 54),
            (49.8, 56.8),  # 第二座
            (48.4, 58.2),
            (48.4, 66.6),
            (47, 68),
            (44.6, 68),
        ]
        + floors((44.6, 68), (39.2, 86.4), 8)
        + [  # 第三座，加切成楼层的长斜梁
            (39.2, 86.4),
            (40.4, 87.6),
            (40.4, 92.4),
            (39.2, 93.6),
            (36.4, 93.6),
            (35.6, 96.6),
            (35.6, 98.4),
            (34.4, 98.4),
            (34.4, 100),
            (35.4, 100),
            (35.4, 106.2),
            (34.2, 107.4),
        ]
    )  # 第四座和柱头
    back = [
        (28.8, 107.4),
        (27.6, 106.2),
        (27.6, 93.6),
        (23.2, 93.6),
        (23.2, 55.4),
        (26.2, 55.4),
        (26.2, 59),
        (27.4, 60.2),
        (32.4, 60.2),
        (33.6, 59),
        (33.6, T[2] - TAB),
        (R[2] - 0.8, T[2] - TAB),
        (R[2] - 0.8, T[1] - TAB),
        (R[1] - 0.8, T[1] - TAB),
        (R[1] - 0.8, T[0] - TAB),
        (FOOT, T[0] - TAB),
        (FOOT, BASE + 0.4),
    ]  # 背面：落在三层台地的槽里
    roads = [
        [(67.6, 28), (73, 28), (73, 31.2), (72, 32.2), (68.6, 32.2), (67.6, 31.2)],
        [(53, 40), (57, 40), (57, 42.8), (56, 43.8), (54, 43.8), (53, 42.8)],
        [(39, 52), (43, 52), (43, 54.8), (42, 55.8), (40, 55.8), (39, 54.8)],
    ]
    truss = [
        [(29, 62.4), (44.6, 62.4), (41.4, 70)],
        [(26.4, 63.2), (26.4, 72.2), (39.6, 72.2), (39.6, 71.2)],
        [(26.4, 74.2), (38.2, 74.2), (26.4, 81)],
        [(38.2, 76.2), (36.4, 82.6), (27.8, 82.6)],
        [(28.4, 84.6), (35.6, 84.6), (33.8, 90.6)],
        [(26.4, 85.4), (26.4, 91.2), (32.2, 91.2)],
    ]
    s = bevel_plate(poly(out + back), RIB, 0.5) - join(up(poly(h), -1, RIB + 1) for h in roads + truss)
    seams = [
        (5, 0.7, 80.4, 24.4),
        (0.7, 5, 66.4, 31.6),
        (12, 0.7, 80.4, 16.6),
        (9, 0.7, 71.6, 33.4),
        (8, 0.7, 55.8, 45.6),
        (8, 0.7, 44.6, 57.4),
        (6, 0.7, 38, 86.4),
        (4.6, 0.7, 31.6, 97.4),
        (4.6, 0.7, 31.6, 101.2),
    ]  # 接缝要落在真有分段的地方
    s = s - join(up(rect(w, h, x, z), z0, z0 + 1.4) for w, h, x, z in seams for z0 in (-1, RIB - 0.4))
    cabins = [
        [(68.6, 33.8), (75.2, 33.8), (75.2, 35.4), (68.6, 35.4)],
        [(51.6, 46.4), (58.8, 46.4), (58.8, 49.2), (57.8, 50.2), (51.6, 50.2)],
        [(41.4, 57.8), (47.4, 57.8), (47.4, 66), (46.4, 67), (45.4, 67), (45.4, 61.4), (41.4, 61.4)],
        [(36.6, 88), (39.6, 88), (39.6, 92), (38.8, 92.8), (36.6, 92.8)],
    ]
    s = s + join(
        bevel_plate(poly(c), 1.7, 0.4, 0).translate((0, 0, RIB - 0.3)) for c in cabins
    )  # 服务舱只挂在打印时朝上的那一面
    s = s.rotate((90, 0, 0)).translate((0, RIB / 2, 0))
    return s - rod(2.1, 103.4, 108, 31.5, 0, 24)  # 柱头的小孔插一段红色耗材


# ---------------------------------------------------------------- 台地：三层，里面掏空，窗户透光
# 台面上的货箱、车间、罐子：(离中轴近, 远, 左, 右, 高)，两种排法轮流绕一圈
YARD = [
    {
        'A': [
            (72.8, 74.4, -9.6, -6.2, 1.6),
            (72.8, 74.4, -5.4, -2, 1.6),
            (75.2, 76.8, -9.6, -6.2, 1.6),
            (72.8, 74.4, 7, 10.4, 1.6),
            (75.2, 76.8, -5.4, -2, 3.2),
            (72.8, 74.4, -1.2, 2.2, 3.2),
            (75.2, 76.8, 4, 7.4, 3.2),
            (61.2, 65, -8.6, -3.4, 5.4),
            (61.2, 63.6, -2.4, 1.2, 8),
        ],
        'B': [
            (72.8, 76.6, 3, 9, 1.6),
            (73, 76.4, -9.6, -6.4, 3.2),
            (61.2, 64.8, 2, 8.4, 3.2),
            (61.2, 64.2, -7.6, 0.4, 5.4),
            (73.6, 75.6, 4.4, 7.4, 5.4),
            (73.4, 75.8, -4.8, -2.4, 8),
        ],
    },
    {
        'A': [
            (57.2, 60.8, -7, -2.6, 1.4),
            (57.2, 59, -1.6, 1.6, 1.4),
            (57.4, 60.6, 2.8, 6.4, 3),
            (45.2, 50.4, -4.8, 4.8, 3),
            (45.2, 48.4, -3.4, 1, 5.4),
        ],
        'B': [
            (57.2, 60.6, 1.6, 6.8, 1.4),
            (57.4, 60, -6.8, -3.8, 3),
            (45.2, 49.6, -5, 0.6, 3),
            (45.2, 51, 1.6, 5, 5.4),
            (58, 59.4, 3, 5.2, 5.4),
        ],
    },
    {
        'A': [(43.2, 45, -4.2, -0.4, 1.4), (43.2, 44.8, 1, 4, 2.8), (33.6, 36.8, -2.6, 2.6, 2.8)],
        'B': [(43.2, 45, 0.4, 4.2, 1.4), (43.2, 45, -4, -1.4, 2.8)],
    },
]
COLS = [[-9.2, -6.6, -3.95, -1.3, 1.3, 3.95, 6.6, 9.2], [-6.5, -3.9, -1.3, 1.3, 3.9, 6.5], [-2.4, 0, 2.4]]
PANES = [
    {
        'A': windows(COLS[0], [17.4, 20.6], 0.72, 11)
        + [(-7.2, 24.2, 4.2, 1), (0, 24.2, 6.6, 1), (7.2, 24.2, 4.2, 1), (-5.9, 14.8, 5.4, 1), (5.9, 14.8, 5.4, 1)],
        'B': windows(COLS[0][:-2], [11.2, 14.4, 17.6, 20.8], 0.7, 12) + [(-5.6, 24.2, 7.6, 1), (3.2, 24.2, 5.4, 1)],
    },
    {
        'A': windows(COLS[1][1:], [30.6, 33.6], 0.8, 13) + [(-1.2, 36.4, 5.4, 1), (5, 36.4, 4, 1)],
        'B': windows(COLS[1], [30.6, 33.6], 0.7, 14) + [(0, 36.4, 9.4, 1)],
    },
    {
        'A': windows(COLS[2], [42.4, 45.4], 0.85, 15) + [(0, 48.2, 6.4, 1)],
        'B': windows(COLS[2], [42.4, 45.4], 0.75, 16) + [(-2.6, 48.2, 2.8, 1), (2.6, 48.2, 2.8, 1)],
    },
]


def behind(yard, wall, z0):
    return [
        (b[2] - 0.5, b[3] + 0.5, z0 + b[4] + 0.5) for b in yard if b[0] <= wall + 0.6
    ]  # 被台面上的建筑挡住的那块墙不开窗


def terraces():
    s = join(up(ngon(N, 2 * R[i]), BASE if i == 0 else T[i - 1], T[i]) for i in range(3))
    add = []
    cut = []
    for i, (r, z1) in enumerate(zip(R, T)):
        z0 = BASE if i == 0 else T[i - 1]
        h = z1 - z0
        half = math.tan(math.pi / N) * r - 3.4
        lip = 1.0 if i < 2 else 0.8
        add.append(up(ngon(N, 2 * r) - ngon(N, 2 * r - 2 * lip), z1 - 0.1, z1 + 0.8))  # 矮墙
        q, w = ((73, 67.6), (57, 53), (43, 39))[i]
        c = math.cos(math.pi / N)
        cut.append(up(ngon(N, 2 * q * c) - ngon(N, 2 * w * c), z1 - 0.4, z1 + 1))  # 环路，低 0.4
        for k in range(N):
            v = 'AB'[k % 2]
            add.append(yard(YARD[i][v], z1, k, N))
            hide = behind(YARD[i - 1][v], r, z0) if i else []
            panes = [
                (u, z - z0, a_, b_)
                for u, z, a_, b_ in PANES[i][v]
                if not any(u + a_ / 2 > l and u - a_ / 2 < m and z < t for l, m, t in hide)
            ]
            doors = [(-5.9, 1.3, 5.4, 4.6), (5.9, 1.3, 5.4, 4.6)] if i == 0 and v == 'A' and k else []
            if i == 0 and k == 0:
                panes = []  # 正面那块留给号牌
            cut.append(on_side(wall_cut(2 * (half + 1.6), h, panes, doors, margin=1.4).translate((0, 0, z0)), r, k, N))
            us = (7.2, 8.9, 10.6) if i == 0 and v == 'B' else (-7.6, -6.2) if i == 1 and v == 'A' else ()
            add += [on_side(pipes(us, z0 + 1.3, z1 - 1.2), r, k, N)] if us else []
    s = s - join(cut) + join(add)
    s = s - lathe(
        [(0, BASE - 1), (43.6, BASE - 1), (43.6, 23.2), (27, 39.8), (27, T[2] + 9), (0, T[2] + 9)]
    )  # 中间的井，灯和漏斗在这里
    s = (
        s
        - hollow(N, 57, R[0] - FRAME - WALL, BASE, T[0], GROOVE, TAB, 1.9, stop=FOOT - 1.8)
        - hollow(N, 41, R[1] - FRAME - WALL, BASE, T[1], GROOVE, TAB, 1.72, stop=R[1] - 3.8)
        - hollow(N, 22, R[2] - FRAME - WALL, BASE, T[2], GROOVE, TAB, 1.6, stop=R[2] - 3.8)
    )
    s = (
        s
        + join(screw_post(BASE, BASE + 13, *on_corner(54, k)) for k in SCREWS)
        + join(hanging_boss(T[2] - 1, *on_corner(29.8, k)) for k in SCREWS)
    )
    slots = [
        (R[1] - 1, T[0] - TAB),
        (FOOT - 0.2, 0),
        (R[2] - 1, T[1] - TAB),
        (33.4, T[2] - TAB),
    ]  # 插肋柱的槽，槽底就是柱子站的地方
    s = s - join(
        turn(box(x0, x0 + 40, -GROOVE / 2, GROOVE / 2, z, 70), -90 + SEC * (k + 0.5))
        for x0, z in slots
        for k in range(N)
    )
    s = s + join(
        turn(rod(1.2, T[1] - TAB, T[1] - 1.2, 57.4, GROOVE / 2 + 0.25, 16), -90 + SEC * (k + 0.5)) for k in range(N)
    )  # 槽里一条小凸筋，把柱子顶紧
    s = s - box(-10.2, 10.2, -R[0] - 1, -R[0] + 2.4, BASE + 3.7, BASE + 16.9)  # 号牌后面的开口
    return (
        s
        - join(rod(M3_TAP, BASE - 1, BASE + 10, *on_corner(54, k), 24) for k in SCREWS)
        - join(rod(M3_TAP, T[2] - 9, T[2] + 1, *on_corner(29.8, k), 24) for k in SCREWS)
    )


# ---------------------------------------------------------------- 底板、塔芯、喉圈、光柱、漏斗
def base():
    s = bevel_plate(ngon(N, 172), BASE, 1.6, 0.6) - up(
        ngon(N, 174) - ngon(N, 171), 3.4, 4.0
    )  # 腰线：一道影子，让底板显得是两块
    s = (
        s
        + up(rect(22, 10), BASE - 0.1, BASE + 40)
        - up(
            rect(15.4, 3.5)
            - circle(1, 5.9, 2.05, 16)
            - circle(1, -5.9, 2.05, 16)
            - circle(1, 5.9, -2.05, 16)
            - circle(1, -5.9, -2.05, 16),
            BASE - 2,
            BASE + 41,
        )
    )  # 铝条插在这根立柱里，四条细筋顶住
    s = (
        s
        - up(circle(152.8) - circle(52.4), BASE - 0.2, BASE + 1)
        + up(rect(22, 10) - rect(15.4, 3.5), BASE - 1, BASE + 1)
    )  # 铺白纸的浅坑
    path = [(0, 8), (0, 58), (5, 63.4), (5, 66.6), (0, 72), (0, 110)]
    s = s - join(
        hull(
            [
                (x + dx, y + dy, z)
                for (x, y) in (p, q)
                for dx, dy in [(3.5 * math.cos(t * math.pi / 8), 3.5 * math.sin(t * math.pi / 8)) for t in range(16)]
                for z in (BASE - 4.4, BASE + 1)
            ]
        )
        for p, q in zip(path, path[1:])
    )  # 走线槽拐两个弯，扯线扯不到里面
    s = s - spin(
        join([rod(4, -1, BASE + 1, 16, 0), rod(4, -1, BASE + 1, 25, 0), box(16, 25, -2, 2, -1, BASE + 1)]), 6
    )  # 进风孔
    r = random.Random(5)
    n = [4, 3, 0, 0, 4, 2, 3, 0, 0, 1, 2, 5, 0, 0, 1, 3]
    cars = []
    for k in range(N):
        y = r.uniform(-10, 2)
        for i in range(n[k]):
            x = (79.8, 82.2)[(k + i // 3) % 2]
            cars.append((k, (x, x + 1.4, y + i * 3.6, y + i * 3.6 + 2.4, 1.2)))  # 环路上的车队
    s = s + join(yard([b], BASE, k, N) for k, b in cars)
    s = (
        s
        - join(screw_hole(0, BASE, *on_corner(54, k), head='bottom') for k in SCREWS)
        - join(
            rod(10.6, -1, 0.8, 78 * math.cos(t), 78 * math.sin(t))
            for t in (math.pi / 6 * (2 * i + 1) for i in range(6))
        )
    )
    return s - join(turn(box(-1.95, 1.95, -82.95, -80.45, BASE - 5, BASE + 2), SEC * k) for k in CRANES)


CRANES = {2: (-1), 13: 1, 7: 1}  # 第几面有塔吊，吊臂朝哪边


def tower():
    s = lathe(
        [
            (13.1, 52),
            (33, 52),
            (33, 54.2),
            (32.2, 55),
            (22.9, 55),
            (22.9, 57.4),
            (21.8, 58.5),
            (21.8, 68.7),
            (22.9, 69.8),
            (22.9, 72.2),
            (21.8, 73.3),
            (21.8, 84.3),
            (22.9, 85.4),
            (22.9, 90),
            (13.1, 90),
        ]
    )
    slit = lambda z0, z1: stand(
        poly([(-1.3, z0), (1.3, z0), (1.3, z1), (0, z1 + 1.3), (-1.3, z1)]), -26, -12
    )  # 透光缝，尖顶，不用支撑
    return (
        s
        - spin(slit(58.8, 67.2) + slit(73.6, 82.6), N)
        - join(screw_hole(52, 55, *on_corner(29.8, k)) for k in SCREWS)
        - join(rod(M3_TAP, 81, 91, *on_corner(18.8, k), 24) for k in SCREWS)
    )


def ring():
    s = lathe(
        [
            (13.25, 95.1),
            (13.25, 93.95),
            (16, 91.2),
            (16, 90.2),
            (22.9, 90.2),
            (22.9, 93.9),
            (27.3, 93.9),
            (27.3, 95),
            (26.7, 95.6),
            (13.75, 95.6),
        ]
    )  # 45° 内锥把光柱夹正
    s = (
        s
        - spin(up(poly([(-1.5, -24.6), (1.5, -24.6), (2.2, -30), (-2.2, -30)]), 90, 97), N)
        - up(circle(46.8, seg=96) - circle(45.4, seg=96), 95.1, 97)
    )
    return s - join(screw_hole(90, 95.6, *on_corner(18.8, k)) + rod(6.2, 93, 97, *on_corner(18.8, k)) for k in SCREWS)


PLUME = [(12.7, 94.5), (11, 263.2), (10.2, 264), (3, 264)]


def plume():
    return lathe(
        [(11.5, 90), (15.7, 90), (15.7, 91.5)] + PLUME + [(3, 262.8), (9.8, 256)]
    )  # 往上收细，看着更高；顶上的孔放热气


def funnel(w=1.2):
    return lathe(
        [
            (34, 8),
            (42, 8),
            (42, 9.4),
            (36, 9.4),
            (36, 28.4),
            (12.7, 51.7),
            (12.7, 89.8),
            (12.7 - w, 89.8),
            (12.7 - w, 51.7 - 0.414 * w),
            (36 - w, 28.4 - 0.414 * w),
            (36 - w, 9.4),
            (34, 9.4),
        ]
    )  # 把冷光和暖光分开


m = Model('行星发动机台灯', note='原创造型，非官方同人作品')
ribs = [(0, 0, 0, -90 + SEC * (k + 0.5)) for k in range(N)]
m.add('底板', base(), 'dark', stuff='PETG', infill=40)
BOX = lambda paint, k, x0, x1, y0, y1, h: (
    paint,
    [x0, x1, y0, y1, T[0] + 0.02, T[0] + h],
    -90 + SEC * k,
)  # 只点几只货箱：橙和奶白，别处一律不上颜色
m.add(
    '台地',
    terraces(),
    'mid',
    inside=True,
    explode=(0, 0, 108),
    spots=[
        BOX('orange', 0, 75.2, 76.8, -5.4, -2, 3.2),
        BOX('cream', 0, 72.8, 74.4, 7, 10.4, 1.6),
        BOX('orange', 2, 72.8, 74.4, -9.6, -6.2, 1.6),
        BOX('cream', 2, 75.2, 76.8, 4, 7.4, 3.2),
        BOX('orange', 14, 72.8, 74.4, -1.2, 2.2, 3.2),
        BOX('orange', 1, 73, 76.4, -9.6, -6.4, 3.2),
        BOX('cream', 15, 73, 76.4, -9.6, -6.4, 3.2),
        BOX('orange', 4, 75.2, 76.8, -5.4, -2, 3.2),
        BOX('orange', 13, 73, 76.4, -9.6, -6.4, 3.2),
    ],
)
s, p = number_plate(a.number, 22.2, 14.9, 9.4)
m.add(
    '号牌', p.translate((0, -78, 10.85)), 'dark', lay='back', stuff='PETG', infill=100, explode=(0, -34, 108), layer='Y'
)
m.add('肋柱', pier(), 'light', at=ribs, lay='back', infill=20, explode=(0, 0, 150), burst=46, layer='Y')
m.add('塔芯', tower(), 'dark', stuff='PETG', infill=25, explode=(0, 0, 158))
m.add('喉圈', ring(), 'dark', lay='down', stuff='PETG', infill=40, explode=(0, 0, 262))
m.add(
    '光柱',
    plume(),
    'glow',
    stuff='PETG',
    infill=0,
    explode=(0, 0, 288),
    skin=[(15.7, 90), (15.7, 91.5)] + PLUME,
    brim=4,
)
m.add(
    '漏斗',
    funnel(),
    'glow',
    stuff='PETG',
    infill=0,
    explode=(0, 0, 46),
    skin=[(42, 8.3), (42, 9.4), (36, 9.4), (36, 28.4), (12.7, 51.7), (12.7, 89.7)],
)
m.add(
    '塔吊',
    crane(),
    'orange',
    at=[
        (*[81.7 * f(math.radians(-90 + SEC * k)) for f in (math.cos, math.sin)], BASE, SEC * k + (0 if w > 0 else 180))
        for k, w in CRANES.items()
    ],
    lay='back',
    stuff='PETG',
    infill=100,
    explode=(0, 0, 0),
    burst=0,
    layer='Y',
)
m.add('铝条', up(rect(15, 3), 6, 246), 'steel', printed=False, explode=(0, 0, 62))
m.add(
    '冷白灯带',
    box(-4, 4, -2.8, -1.6, 50, 243) + box(-4, 4, 1.6, 2.8, 50, 243),
    'strip',
    printed=False,
    explode=(0, 0, 62),
    glow=dict(lm=220, tone='cold'),
)
m.add(
    '暖白灯珠',
    Solid.sphere(1.4, 12),
    'bulb',
    at=[
        (38.2 * math.cos(t), 38.2 * math.sin(t), 10.8 + 16.5 * ((i * 7) % 50) / 49, 0)
        for i in range(50)
        for t in [2 * math.pi * i * 20 / 50 + 0.3 * math.sin(i * 2.1)]
    ],
    printed=False,
    explode=(0, 0, 46),
    glow=dict(lm=60, tone='warm'),
)
m.add(
    '红灯',
    rod(1.75, 103.6, 109.2, seg=20),
    'red',
    at=[(*on_corner(31.5, k), 0, 0) for k in range(N)],
    printed=False,
    explode=(0, 0, 150),
)
m.add(
    '螺丝',
    m3(),
    'steel',
    at=[(*on_corner(29.6, k), 55, 0) for k in SCREWS] + [(*on_corner(18.8, k), 93, 0) for k in SCREWS],
    printed=False,
    bites=True,
    explode=(0, 0, 210),
)
# 只出图用：窗后面贴的磨砂胶带、底板上的白纸、号牌后面的白卡
side = lambda r, k, w, z0, z1: [
    tuple([r * math.cos(t) - u * math.sin(t), r * math.sin(t) + u * math.cos(t), z])
    for t in [math.radians(-90 + SEC * k)]
    for u, z in ((-w, z0), (w, z0), (w, z1), (-w, z1))
]
m.sheet(
    '胶带',
    [
        side(r - FRAME - WALL - 0.1, k, w, z0, z1)
        for r, z0, z1, w in ((R[0], 8.6, 25.9, 11), (R[1], 28.2, 37.9, 9.2), (R[2], 40.2, 49.9, 5.8))
        for k in range(N)
    ],
    'tape',
)
m.sheet('白卡', [side(77.9, 0, 9.6, 11.4, 25)], 'card')
m.sheet(
    '白纸',
    [
        [
            (26.6 * math.cos(t0), 26.6 * math.sin(t0), 7.95),
            (76 * math.cos(t0), 76 * math.sin(t0), 7.95),
            (76 * math.cos(t1), 76 * math.sin(t1), 7.95),
            (26.6 * math.cos(t1), 26.6 * math.sin(t1), 7.95),
        ]
        for i in range(48)
        for t0, t1 in [(2 * math.pi * i / 48, 2 * math.pi * (i + 1) / 48)]
    ],
    'paper',
)
m.write(a.out)
