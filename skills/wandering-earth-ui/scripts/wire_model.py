#!/usr/bin/env python3
"""线框机器：用方块、旋转体、棱柱和线搭一台机器，屏幕上就能转着看（kit/wire.js），也能拍成白色或红色的线稿图放进设备卡。

  python wire_model.py build engine -o lines/engine.js              # 自带四台：engine 发动机  lift 升降舱  truck 运输车  thruster 推进器
  python wire_model.py build my_machine.py:crane -o lines/crane.js  # 自己写的：文件里定义 crane()，返回 M 对象
  python wire_model.py shoot lines/engine.js -o lines/engine-w.webp --size 760x340 --view side
  python wire_model.py shoot lines/engine.js -o lines/engine-r.webp --size 760x340 --view side --red

自己搭：from wire_model import M; m=M(); m.box(中心,尺寸,绕z转角); m.rev([(半径,高),…],份数,中心,轴); m.prism(轮廓点,厚度,落点函数); m.line(a,b); m.ring(半径,高)
z 朝上，单位随意。先搭大块（底座、主体、伸出去的部分），再加会重复的结构（桁架、环、螺栓座），最后加人能碰到的东西（梯子、栏杆、舱门）。
机器的样子要自己设计，不要照着电影里的某一台描。拍图需要 playwright 和 Chrome。"""

import sys, os, math, struct, random, base64, argparse, importlib.util
import numpy as np

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错


class M:
    def __init__(s):
        s.v = []
        s.f = []
        s.e = []
        s.fm = []
        s.now = 'steel'  # 顶点、面、额外的线（两点一条）、每个面的漆

    def paint(s, name):
        s.now = name  # 往后搭的面是什么漆：steel dark white orange rust concrete。线框里看不出来，放进大景渲染时用

    def poly(s, pts, faces):
        n = len(s.v)
        s.v += [tuple(map(float, p)) for p in pts]
        s.f += [tuple(i + n for i in f) for f in faces]
        s.fm += [s.now] * len(faces)

    def line(s, a, b):
        s.e.append((tuple(a), tuple(b)))

    def path(s, p, close=False):
        for a, b in zip(p, p[1:] + ([p[0]] if close else [])):
            s.line(a, b)

    def box(s, c, d, rz=0, taper=1):
        x, y, z = [k / 2 for k in d]
        cs, sn = math.cos(rz), math.sin(rz)
        P = []
        for sz in (-1, 1):
            t = taper if sz > 0 else 1
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = (a * x * t, b * y * t)
                P.append((c[0] + p[0] * cs - p[1] * sn, c[1] + p[0] * sn + p[1] * cs, c[2] + sz * z))
        s.poly(P, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

    def rev(s, prof, n, c=(0, 0, 0), axis='z', ph=0):
        P = []
        for r, z in prof:
            for i in range(n):
                a = 2 * math.pi * (i + ph) / n
                q = (r * math.cos(a), r * math.sin(a), z)
                q = {'z': q, 'x': (q[2], q[0], q[1]), 'y': (q[0], q[2], q[1])}[axis]
                P.append((q[0] + c[0], q[1] + c[1], q[2] + c[2]))
        s.poly(
            P,
            [
                (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
                for j in range(len(prof) - 1)
                for i in range(n)
            ],
        )

    def prism(s, pts, h, fn):
        n = len(pts)
        s.poly(
            [fn(p, -h / 2) for p in pts] + [fn(p, h / 2) for p in pts],
            [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
            + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
        )

    def ring(s, r, z, n=96, skip=0):
        for i in range(n):
            if skip and i % skip == 0:
                continue
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            s.line((r * math.cos(a), r * math.sin(a), z), (r * math.cos(b), r * math.sin(b), z))

    def data(s, scale=None, off=None, ang=22):
        """三角面（用来遮挡）和棱线。棱线自动从面里找：两面夹角大于 ang 度才画。scale / off 不给就自动放进半径 1 的球里：高度居中，x=0 y=0 那根竖轴留作转轴，所以搭的时候把要绕着转的那根轴放在原点"""
        V = np.array(s.v, float)
        tri = []
        E = {}
        for f in s.f:
            p = V[list(f)]
            n = np.zeros(3)
            for i in range(len(f)):
                n += np.cross(p[i] - p[0], p[(i + 1) % len(f)] - p[0])
            L = np.linalg.norm(n)
            if L < 1e-9:
                continue
            n /= L
            for i in range(1, len(f) - 1):
                tri += [f[0], f[i], f[i + 1]]
            for i in range(len(f)):
                a, b = f[i], f[(i + 1) % len(f)]
                ka = tuple(np.round(V[a], 3))
                kb = tuple(np.round(V[b], 3))
                if ka != kb:
                    E.setdefault((min(ka, kb), max(ka, kb)), []).append(n)
        L = [
            k
            for k, ns in E.items()
            if len(ns) == 1 or min(float(np.dot(ns[0], q)) for q in ns[1:]) < math.cos(math.radians(ang))
        ]
        ln = np.array([p for k in L for p in k] + [p for k in s.e for p in k], float).reshape(-1, 3)
        al = np.vstack([V.reshape(-1, 3), ln])
        off = np.array(off if off is not None else (0, 0, -(al[:, 2].min() + al[:, 2].max()) / 2), float)
        scale = scale or 0.98 / np.linalg.norm(al + off, axis=1).max()
        q = lambda A: np.clip(np.round((A + off) * scale * 32000), -32767, 32767).astype('<i2')
        return q(V[tri]) if tri else np.zeros((0, 3), '<i2'), q(ln)

    def write(s, path, scale=None, off=None, ang=22):
        t, l = s.data(scale, off, ang)
        name = os.path.splitext(os.path.basename(path))[0]
        b = base64.b64encode(struct.pack('<II', len(t), len(l)) + t.tobytes() + l.tobytes()).decode()
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        open(path, 'w', encoding='utf-8').write(
            f"/* 线框模型 {name}：两个 Uint32（三角点数、线点数），后面是 Int16 的 x,y,z。base64 存放，wire.js 会还原。由 scripts/wire_model.py 生成 */\nwindow.WIRE_DATA = Object.assign(window.WIRE_DATA || {{}}, {{ '{name}':\n  '{b}' }});\n"
        )
        print(path, '面', len(t) // 3, '线', len(l) // 2, 'KB', len(b) // 1024)


rnd = random.Random(4)


# ---- engine: sixteen leaning piers round a throat, on terraces, over a buried shaft
def engine():
    m = M()
    pr = [
        (1980, 0),
        (1980, 560),
        (1420, 820),
        (1010, 1300),
        (760, 2020),
        (690, 2230),
        (560, 2230),
        (600, 1900),
        (650, 1400),
        (900, 800),
        (1000, 0),
    ]
    out = lambda z: np.interp(z, [0, 560, 820, 1300, 2020, 2230], [1980, 1980, 1420, 1010, 760, 690])
    inn = lambda z: np.interp(z, [0, 800, 1400, 1900, 2230], [1000, 900, 650, 600, 560])
    N = 16
    m.rev([(2350, 0), (2300, 210), (1980, 260)], 64)
    m.rev(
        [
            (1930, 430),
            (1560, 480),
            (1500, 690),
            (1120, 760),
            (1060, 980),
            (700, 1050),
            (640, 1330),
            (560, 1360),
            (560, 1700),
            (640, 1760),
            (640, 1830),
            (470, 1840),
            (330, 1500),
            (300, 1250),
        ],
        64,
    )
    for i in range(N):
        a = 2 * math.pi * (i + 0.5) / N
        c, sn = math.cos(a), math.sin(a)
        fn = lambda p, t: (p[0] * c - t * sn, p[0] * sn + t * c, p[1])
        m.prism(pr, 92, fn)
        for sd in (-46.5, 46.5):  # lattice on both faces
            zs = list(np.linspace(40, 2190, 19))
            for z0, z1 in zip(zs, zs[1:]):
                A, B, C_, D = fn((out(z0), z0), sd), fn((inn(z0), z0), sd), fn((out(z1), z1), sd), fn((inn(z1), z1), sd)
                m.line(A, D)
                m.line(B, C_)
                m.line(C_, D)
        for k in range(26):
            z = rnd.uniform(60, 2150)
            r = out(z)
            p = fn((r - 8, z), 0)
            m.box((p[0], p[1], z), (rnd.uniform(26, 70), rnd.uniform(60, 112), rnd.uniform(18, 70)), a)
        p = fn((625, 2300), 0)
        m.box((p[0], p[1], 2275), (70, 40, 90), a)
        m.line((p[0], p[1], 2320), (p[0], p[1], 2440))
        # bracing between neighbours
        a2 = 2 * math.pi * (i + 1.5) / N
        g = lambda r, z, b: (r * math.cos(b), r * math.sin(b), z)
        zs = [900, 1120, 1340, 1560, 1780, 2000, 2200]
        for z0, z1 in zip(zs, zs[1:]):
            m.line(g(out(z0) - 40, z0, a), g(out(z1) - 40, z1, a2))
            m.line(g(out(z0) - 40, z0, a2), g(out(z1) - 40, z1, a))
        for z in zs:
            m.line(g(out(z) - 40, z, a), g(out(z) - 40, z, a2))
            m.line(g(out(z) - 90, z + 16, a), g(out(z) - 90, z + 16, a2))
        for r0, r1, z in ((2350, 2900, 18),):
            b = a + math.pi / N
            for o in (-18, 18):
                m.line(
                    (r0 * math.cos(b) - o * math.sin(b), r0 * math.sin(b) + o * math.cos(b), z + 30),
                    (r1 * math.cos(b) - o * math.sin(b), r1 * math.sin(b) + o * math.cos(b), z + 30),
                )
            m.box((3010 * math.cos(b), 3010 * math.sin(b), 60), (210, 150, 130), b)
            m.rev([(0, 0), (62, 0), (62, 150), (0, 180)], 14, (2700 * math.cos(b + 0.09), 2700 * math.sin(b + 0.09), 0))
        m.line(g(690, 2230, a), g(2350, 200, a + math.pi / N))
        m.line(g(690, 2230, a), g(2350, 200, a - math.pi / N))
    for z in range(1420, 1700, 46):
        m.ring(566, z, 64)
    for r in (2080, 2180, 2280):
        m.ring(r, 262 - (r - 1980) * 0.16, 128, 4)
    m.ring(2900, 0, 128)
    m.ring(3160, 0, 160, 3)
    for i in range(72):
        a = 2 * math.pi * i / 72
        m.line(
            (2900 * math.cos(a), 2900 * math.sin(a), 0),
            ((2960 if i % 6 else 3160) * math.cos(a), (2960 if i % 6 else 3160) * math.sin(a), 0),
        )
    # below ground: shaft, chamber, lift guides
    m.rev([(420, 0), (420, -900)], 24)
    m.rev([(300, -900), (300, -1500)], 24)
    m.rev([(780 * math.sin(t), -2150 + 780 * math.cos(t)) for t in np.linspace(0.40, math.pi - 0.40, 13)], 32)
    m.rev([(300, -2870), (300, -3350), (520, -3420), (520, -3560), (0, -3560)], 24)
    for z in range(-100, -900, -100):
        m.ring(452, z, 48)
        m.ring(470, z - 14, 48, 2)
    for z in range(-960, -1500, -90):
        m.ring(330, z, 40)
    for t in np.linspace(0.55, math.pi - 0.55, 8):
        m.ring(830 * math.sin(t), -2150 + 830 * math.cos(t), 96, 3)
    for i in range(8):
        a = 2 * math.pi * i / 8
        c, sn = math.cos(a), math.sin(a)
        m.path(
            [
                (600 * c, 600 * sn, 0),
                (600 * c, 600 * sn, -1250),
                (930 * c, 930 * sn, -1650),
                (930 * c, 930 * sn, -2650),
                (600 * c, 600 * sn, -3050),
                (600 * c, 600 * sn, -3420),
            ]
        )
        for z in range(-150, -1250, -110):
            m.line((420 * c, 420 * sn, z), (600 * c, 600 * sn, z))
        for z in range(-1700, -2650, -118):
            m.line((930 * c, 930 * sn, z), (860 * c, 860 * sn, z - 20))
        m.box((930 * c, 930 * sn, -2150), (120, 170, 260), a)
    # cage, platforms, coolant tanks and conveyors round the chamber
    pl = lambda r0, r1, z, n=48: (
        m.ring(r0, z, n),
        m.ring(r1, z, n),
        [
            m.line((r0 * math.cos(t), r0 * math.sin(t), z), (r1 * math.cos(t), r1 * math.sin(t), z))
            for t in np.linspace(0, 2 * math.pi, n // 2, endpoint=False)
        ],
        m.ring(r1, z + 46, n, 2),
    )
    pl(420, 760, -620)
    pl(330, 700, -1250)
    pl(980, 1210, -1650, 72)
    pl(980, 1210, -2650, 72)
    pl(320, 760, -3050)
    pl(320, 620, -3300)
    for i in range(24):
        t = 2 * math.pi * i / 24
        m.path(
            [
                (815 * math.sin(q) * math.cos(t), 815 * math.sin(q) * math.sin(t), -2150 + 815 * math.cos(q))
                for q in np.linspace(0.5, math.pi - 0.5, 12)
            ]
        )
    for i in range(8):
        t = 2 * math.pi * i / 8
        t2 = 2 * math.pi * (i + 1) / 8
        g = lambda r, z, b: (r * math.cos(b), r * math.sin(b), z)
        for z0, z1 in ((-1650, -1983), (-1983, -2316), (-2316, -2650)):
            m.line(g(930, z0, t), g(930, z1, t2))
            m.line(g(930, z0, t2), g(930, z1, t))
            m.line(g(930, z0, t), g(930, z0, t2))
        for z in range(-200, -1200, -250):
            m.line(g(600, z, t), g(600, z - 250, t2))
            m.line(g(600, z, t), g(600, z, t2))
        b = t + math.pi / 8
        m.rev(
            [(0, -190), (70, -170), (86, -120), (86, 120), (70, 170), (0, 190)],
            16,
            (1110 * math.cos(b), 1110 * math.sin(b), -2150),
        )
        m.line(g(1110, -2340, b), g(1110, -2650, b))
        m.line(g(1110, -1960, b), g(1110, -1650, b))
        m.line(g(1024, -2150, b), g(930, -2150, b))
    for i in range(4):
        b = math.pi / 4 + i * math.pi / 2
        c_, s_ = math.cos(b), math.sin(b)
        A = (2050 * c_, 2050 * s_, -20)
        B = (1000 * c_, 1000 * s_, -1600)
        for o in (-46, 46):
            m.line((A[0] - o * s_, A[1] + o * c_, A[2]), (B[0] - o * s_, B[1] + o * c_, B[2]))
            m.line((A[0] - o * s_, A[1] + o * c_, A[2] - 90), (B[0] - o * s_, B[1] + o * c_, B[2] - 90))
        for k in range(22):
            f = k / 21
            P = [A[j] + (B[j] - A[j]) * f for j in range(3)]
            m.line((P[0] + 46 * s_, P[1] - 46 * c_, P[2]), (P[0] - 46 * s_, P[1] + 46 * c_, P[2]))
            m.line((P[0] + 46 * s_, P[1] - 46 * c_, P[2]), (P[0] + 46 * s_, P[1] - 46 * c_, P[2] - 90))
            m.line((P[0] - 46 * s_, P[1] + 46 * c_, P[2]), (P[0] - 46 * s_, P[1] + 46 * c_, P[2] - 90))
    for sx in (-1, 1):
        for o in (-60, 60):
            m.line((sx * 1300 + o, 0, 0), (sx * 1300 + o, 0, -3560))
        for z in range(-60, -3560, -140):
            m.line((sx * 1300 - 60, 0, z), (sx * 1300 + 60, 0, z))
            m.line((sx * 1300 - 60, 0, z), (sx * 1300 + 60, 0, z - 140))
        m.box((sx * 1300, 0, -700 if sx < 0 else -2500), (150, 150, 240))
        m.line((sx * 1240, 0, -3420), (sx * 520, 0, -3480))
        m.line((sx * 1240, 0, -3520), (sx * 520, 0, -3520))
    return m


# ---- lift car: tall octagonal car on four guide rails
def lift():
    m = M()
    oc = lambda w, c: [
        (-w + c, -w),
        (w - c, -w),
        (w, -w + c),
        (w, w - c),
        (w - c, w),
        (-w + c, w),
        (-w, w - c),
        (-w, -w + c),
    ]
    pr = lambda w, c, z0, z1: m.prism(oc(w, c), z1 - z0, lambda p, t: (p[0], p[1], (z0 + z1) / 2 + t))
    pr(1.0, 0.34, -1.5, 1.5)
    pr(1.14, 0.40, 1.32, 1.62)
    pr(1.14, 0.40, -1.62, -1.32)
    pr(1.08, 0.37, 0.38, 0.50)
    pr(1.08, 0.37, -0.50, -0.38)
    pr(0.70, 0.24, 1.62, 2.0)
    pr(0.52, 0.18, -2.06, -1.62)
    pr(0.30, 0.10, 2.0, 2.34)
    for sx in (-1, 1):
        for z in (-1.47, 1.47):
            m.box((sx * 1.44, 0, z), (0.62, 0.52, 0.44))
            m.box((sx * 1.80, 0, z), (0.16, 0.70, 0.62))
            m.rev([(0, -0.09), (0.17, -0.09), (0.17, 0.09), (0, 0.09)], 16, (sx * 1.80, -0.40, z), 'y')
            m.rev([(0, -0.09), (0.17, -0.09), (0.17, 0.09), (0, 0.09)], 16, (sx * 1.80, 0.40, z), 'y')
        m.box((sx * 1.30, 0, 0), (0.20, 0.40, 2.3))
        for z in np.linspace(-1, 1, 7):
            m.box((sx * 1.42, 0, z), (0.08, 0.30, 0.16))
        for o in (-0.09, 0.09):
            m.line((sx * 1.98 + o, 0, -3.0), (sx * 1.98 + o, 0, 3.0))
        for z in np.arange(-3, 3, 0.3):
            m.line((sx * 1.98 - 0.09, 0, z), (sx * 1.98 + 0.09, 0, z))
    for sy in (-1, 1):
        m.box((0, sy * 1.03, -0.02), (0.92, 0.08, 2.3))
        m.line((0, sy * 1.08, -1.16), (0, sy * 1.08, 1.12))
        m.box((-0.23, sy * 1.09, 0.45), (0.26, 0.03, 0.70))
        m.box((0.23, sy * 1.09, 0.45), (0.26, 0.03, 0.70))
        for x in (-0.62, 0.62):
            for z in (-1.0, -0.72, 0.72, 1.0):
                m.box((x, sy * 0.92, z), (0.24, 0.10, 0.12))
    for i in range(8):
        a = math.pi / 8 + i * math.pi / 4
        m.line((0.7 * math.cos(a), 0.7 * math.sin(a), 2.0), (0.10 * math.cos(a), 0.10 * math.sin(a), 3.0))
    m.ring(0.86, 1.82, 32)
    m.ring(0.60, -1.9, 32)
    return m


# ---- hauler: eight wheels, cut-corner container
def truck():
    m = M()
    X = lambda p, t: (t, p[0], p[1])
    Y = lambda p, t: (p[0], t, p[1])
    m.box((0, 0, 1.35), (1.5, 12, 0.5))
    m.box((0, -5.9, 1.25), (3.0, 0.25, 0.42))
    m.box((0, 6.35, 1.0), (3.1, 0.5, 0.7))
    for s in (-1, 1):
        m.box((s * 1.35, 0, 1.2), (0.5, 3.2, 0.75))
        for y in (-4.7, -3.0, 2.0, 4.6):
            m.rev(
                [
                    (0.30, -0.32),
                    (0.5, -0.2),
                    (0.62, -0.3),
                    (0.86, -0.29),
                    (0.92, -0.18),
                    (0.92, 0.18),
                    (0.86, 0.29),
                    (0.62, 0.3),
                    (0.5, 0.2),
                    (0.30, 0.32),
                ],
                28,
                (s * 1.32, y, 0.92),
                'x',
            )
            for k in range(28):
                a = 2 * math.pi * k / 28
                m.line(
                    (s * 1.32 - 0.18, y + 0.92 * math.cos(a), 0.92 + 0.92 * math.sin(a)),
                    (s * 1.32 + 0.18, y + 0.92 * math.cos(a + 0.11), 0.92 + 0.92 * math.sin(a + 0.11)),
                )
            for k in range(8):
                a = math.pi * k / 4
                m.line(
                    (s * 1.62, y + 0.30 * math.cos(a), 0.92 + 0.30 * math.sin(a)),
                    (s * 1.55, y + 0.55 * math.cos(a), 0.92 + 0.55 * math.sin(a)),
                )
    for y in (-5, -3.2, -1.4, 2, 4.6):
        m.box((0, y, 1.0), (2.6, 0.3, 0.3))
    m.prism(
        [
            (3.1, 1.6),
            (3.1, 4.05),
            (3.6, 4.35),
            (5.2, 4.35),
            (6.1, 3.2),
            (6.55, 2.7),
            (6.55, 1.5),
            (6.2, 1.3),
            (3.1, 1.3),
        ],
        2.9,
        X,
    )
    m.prism([(5.32, 4.12), (6.0, 3.28), (6.06, 3.33), (5.38, 4.17)], 2.5, X)
    for s in (-1, 1):
        m.prism(
            [(4.3, 3.1), (4.3, 4.0), (5.15, 4.0), (5.75, 3.2), (5.75, 3.1)],
            0.05,
            lambda p, t: (s * 1.47 + t, p[0], p[1]),
        )
        m.line((s * 1.45, 4.15, 1.5), (s * 1.45, 4.15, 4.1))
        m.box((s * 1.7, 5.9, 3.0), (0.3, 0.14, 0.6))
        m.box((s * 1.05, 6.62, 1.75), (0.5, 0.05, 0.2))
        m.box((s * 1.22, -6.04, 1.27), (0.42, 0.05, 0.17))
    m.box((0, 3.3, 4.62), (2.7, 0.5, 0.14))
    m.box((0, 2.75, 3.1), (2.7, 0.35, 2.6))
    m.box((1.0, 2.75, 4.9), (0.24, 0.24, 1.4))
    m.prism(
        [(-1.45, 1.75), (-1.45, 3.95), (-1.1, 4.3), (1.1, 4.3), (1.45, 3.95), (1.45, 1.75), (1.2, 1.62), (-1.2, 1.62)],
        8.2,
        lambda p, t: (p[0], -1.75 + t, p[1]),
    )
    for k in range(9):
        y = -5.75 + k * 1.0
        m.box((-1.5, y, 2.85), (0.12, 0.16, 2.1))
        m.box((1.5, y, 2.85), (0.12, 0.16, 2.1))
        m.box((0, y, 4.34), (2.2, 0.16, 0.1))
        if k < 8:
            for s in (-1, 1):
                m.line((s * 1.46, y, 1.8), (s * 1.46, y + 1, 3.9))
                m.line((s * 1.46, y + 1, 1.8), (s * 1.46, y, 3.9))
    m.box((-0.45, -5.93, 2.95), (0.07, 0.07, 2.3))
    m.box((0.45, -5.93, 2.95), (0.07, 0.07, 2.3))
    m.line((0, -5.87, 1.75), (0, -5.87, 4.2))
    for z in (2.15, 2.85, 3.6):
        m.line((-1.3, -5.9, z), (1.3, -5.9, z))
    return m


# ---- thruster: bell, gimbal, eight tanks on a truss, reactor drum, radiators, dock ring. Long axis is x, bell on the left
def thruster():
    m = M()
    R = lambda pr, n, c=(0, 0, 0), ph=0: m.rev([(r, x) for x, r in pr], n, c, 'x', ph)
    R(
        [
            (-5.0, 1.50),
            (-4.6, 1.30),
            (-4.0, 1.02),
            (-3.5, 0.70),
            (-3.1, 0.42),
            (-2.9, 0.36),
            (-2.6, 0.50),
            (-2.2, 0.62),
            (-1.7, 0.62),
            (-1.5, 0.44),
        ],
        40,
    )
    for x, r in ((-4.8, 1.41), (-4.4, 1.23), (-4.0, 1.04), (-3.6, 0.77), (-3.2, 0.49)):
        R([(x - 0.05, r + 0.07), (x + 0.05, r + 0.07)], 40)
    R([(-3.05, 0.95), (-2.75, 0.95)], 12)
    R([(-3.05, 0.80), (-2.75, 0.80)], 12)
    for i in range(6):
        a = math.pi * i / 3
        c, s = math.cos(a), math.sin(a)
        m.line((-3.6, 0.80 * c, 0.80 * s), (-2.9, 0.95 * c, 0.95 * s))
        m.line((-2.9, 0.95 * c, 0.95 * s), (-1.5, 1.15 * c, 1.15 * s))
        m.box((-2.9, 0.98 * c, 0.98 * s), (0.34, 0.18, 0.18))
    x0, x1 = -1.5, 3.4
    n = 8
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        b = 2 * math.pi * (i + 1.5) / n
        c, s, c2, s2 = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        r = 1.15
        for o in (-0.03, 0.03):
            m.line((x0, (r + o) * c, (r + o) * s), (x1, (r + o) * c, (r + o) * s))
        xs = np.linspace(x0, x1, 9)
        for u, v in zip(xs, xs[1:]):
            m.line((u, r * c, r * s), (v, r * c2, r * s2))
            m.line((u, r * c2, r * s2), (v, r * c, r * s))
        for u in xs:
            m.line((u, r * c, r * s), (u, r * c2, r * s2))
            m.line((u, r * c, r * s), (u, 0.62 * c, 0.62 * s))
        m.rev(
            [(0, -0.62), (0.20, -0.58), (0.27, -0.44), (0.27, 0.44), (0.20, 0.58), (0, 0.62)],
            16,
            (-0.55, 0.86 * c, 0.86 * s),
            'x',
        )
    R([(0.45, 0.62), (0.6, 0.78), (2.6, 0.78), (2.75, 0.62)], 24)
    for x in np.linspace(0.75, 2.45, 8):
        R([(x - 0.03, 0.84), (x + 0.03, 0.84)], 32)
    for s in (-1, 1):
        m.box((1.6, 0, s * 1.95), (2.9, 0.06, 1.15))
        for k in range(15):
            m.line((0.2 + k * 0.2, -0.04, s * 1.40), (0.2 + k * 0.2, -0.04, s * 2.50))
        for k in range(4):
            m.line((0.18, -0.04, s * (1.5 + 0.28 * k)), (3.02, -0.04, s * (1.5 + 0.28 * k)))
        m.line((0.6, 0, s * 1.15), (0.6, 0, s * 1.40))
        m.line((2.6, 0, s * 1.15), (2.6, 0, s * 1.40))
    R([(3.4, 1.22), (3.7, 1.22)], 8, ph=0.5)
    R([(3.7, 0.92), (4.2, 0.92), (4.35, 0.70), (4.8, 0.70), (4.8, 0.52), (4.3, 0.52)], 24)
    R([(4.5, 0.80), (4.62, 0.80)], 24)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        m.box((3.95, 1.02 * math.cos(a), 1.02 * math.sin(a)), (0.42, 0.26, 0.26))
        m.line((4.8, 0.6 * math.cos(a), 0.6 * math.sin(a)), (5.0, 0.6 * math.cos(a), 0.6 * math.sin(a)))
    return m


PRESET = {
    'engine': (engine, 1 / 3700, (0, 0, 640)),
    'lift': (lift, 1 / 3.1, (0, 0, 0)),
    'truck': (truck, 1 / 6.9, (0, 0, -2.4)),
    'thruster': (thruster, 1 / 5.2, (0, 0, 0)),
}
VIEW = {
    'side': dict(yaw=0.2, pitch=0.10),
    'front': dict(yaw=0, pitch=0),
    'left': dict(yaw=1.5708, pitch=0),
    'top': dict(yaw=0, pitch=1.5707),
    'three': dict(yaw=0.6, pitch=0.35),
}


def shoot(a):
    from _browser import launch
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import io

    w, h = map(int, a.size.split('x'))
    name = os.path.splitext(os.path.basename(a.what))[0]
    o = dict(
        VIEW[a.view],
        dist=6,
        ortho=True,
        ss=2,
        keep=True,
        fov=a.fov,
        y=a.shift,
        **(
            dict(color=[1, 0.33, 0.20], fill=[0.62, 0.05, 0.02], hidden=0.30)
            if a.red
            else dict(color=[0.90, 0.95, 0.92], fill=[0.30, 0.33, 0.32], hidden=0.16)
        ),
        width=0.6,
    )
    if a.cut is not None:
        o['cut'] = a.cut
    kit = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'kit', 'wire.js')
    with sync_playwright() as p:
        b = launch(p)
        g = b.new_page()
        g.set_content('<body></body>')
        g.add_script_tag(path=kit)
        g.add_script_tag(path=a.what)
        d = g.evaluate(
            """async([m,w,h,o])=>{const c=document.createElement('canvas');c.style.cssText=`position:absolute;left:0;top:0;width:${w}px;height:${h}px`;document.body.append(c);const x=new Wire(c,o);if(!x.gl)return null;await x.model(m);x.draw();return c.toDataURL('image/png')}""",
            [name, w, h, o],
        )
        b.close()
    if not d:
        sys.exit('这个浏览器开不了 WebGL2')
    im = Image.open(io.BytesIO(base64.b64decode(d.split(',')[1])))
    A = np.array(im)[..., 3]
    y, x = np.where(A > 6)
    if not len(x):
        sys.exit('图是空的：调 --fov 或 --shift')
    im = im.crop((max(0, x.min() - 2), max(0, y.min() - 2), x.max() + 3, y.max() + 3))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    im.save(a.out, quality=82, method=6)
    print(a.out, im.size)


def main():
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument('cmd', choices=('build', 'shoot'))
    A.add_argument('what')
    A.add_argument('-o', '--out', required=True)
    A.add_argument('--size', default='760x400')
    A.add_argument('--view', choices=VIEW, default='side')
    A.add_argument('--fov', type=float, default=0.34, help='越小越大')
    A.add_argument('--shift', type=float, default=0, help='上下移动')
    A.add_argument('--cut', type=float, help='只画高于这个高度的部分，-1 到 1')
    A.add_argument('--red', action='store_true', help='失效时用的红色')
    A.add_argument(
        '--scale', type=float, help='build：一个单位缩成多少。同一台机器的两种姿势要能互换，就给一样的 --scale 和 --mid'
    )
    A.add_argument('--mid', type=float, default=0, help='build：哪个高度放在正中')
    a = A.parse_args()
    if a.cmd == 'shoot':
        return shoot(a)
    if a.what in PRESET:
        f, sc, of = PRESET[a.what]
        return f().write(a.out, sc, of)
    path, fn = a.what.rsplit(':', 1)
    sp = importlib.util.spec_from_file_location('mine', path)
    m = importlib.util.module_from_spec(sp)
    sys.modules.setdefault('wire_model', sys.modules[__name__])
    sp.loader.exec_module(m)
    getattr(m, fn)().write(a.out, a.scale, a.scale and (0, 0, -a.mid))


if __name__ == '__main__':
    main()
