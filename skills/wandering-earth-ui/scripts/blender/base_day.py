"""白天的基地：没完工的发动机、塔吊、集装箱、车流。python base_day.py <宽> <采样> open|window
open 开场大景，发动机偏右，左边留天空放片名；window 塔台窗外那一幅，发动机居中
环境变量 WE_HERO=机器.py:函数 把发动机换成自己搭的机器，WE_HERO_HIGH 多高，WE_HERO_TURN 转几度"""

import sys, json
from lib import *

W = int(sys.argv[1])
SPP = int(sys.argv[2])
mode = sys.argv[3] if len(sys.argv) > 3 else 'open'
s = reset(W, round(W / 2.2), SPP, f'{OUT}/day-{mode}.exr')
s.cycles.max_bounces = 4
R.seed(12)
world((0.58, 0.72, 0.78), 0.62)
E0 = (900, 6200)
ex, ey = E0
base = -40
conc = mat('conc', (0.40, 0.40, 0.37), 0.85, 0, 0.4, 0.02, 0.22, dist=2, streak=True)
steel = mat('steel', (0.34, 0.35, 0.34), 0.6, 0.25, 0.4, 0.018, 0.35, dist=5, streak=True)
dark = mat('dark', (0.15, 0.16, 0.16), 0.6, 0.3, 0.3, 0.03, 0.4, dist=4)
rust = mat('rust', (0.42, 0.15, 0.07), 0.6, 0.1, 0.3, 0.05, 0.35, dist=2)
wht = mat('wht', (0.72, 0.73, 0.70), 0.5, 0, 0.2, 0.3, 0.12, dist=0.05)
org = mat('org', (0.62, 0.19, 0.05), 0.5, 0, 0.2, 0.3, 0.2, dist=0.05)
blk = mat('blk', (0.05, 0.05, 0.05), 0.6)
glass = mat('glass', (0.05, 0.07, 0.08), 0.12, 0.3)
line = mat('line', (0.75, 0.73, 0.62), 0.7)
yel = mat('yel', (0.62, 0.40, 0.05), 0.6)
gr = mat('gr', (0.33, 0.33, 0.29), 0.95, 0, 0.5, 0.004, 0.30, dist=6)
asp = mat('asp', (0.17, 0.18, 0.18), 0.8, 0, 0.4, 0.05, 0.25, dist=0.4)
# ground
yy = np.concatenate([np.linspace(-80, 600, 120), np.geomspace(610, 16000, 200)])
tt = np.linspace(-1, 1, 320)
X = np.sign(tt) * np.abs(tt) ** 1.7
Yg = np.repeat(yy[:, None], 320, 1)
Xg = X[None] * np.clip(yy * 1.1 + 600, 600, 15000)[:, None]
rd = lambda y: 30 + (y / 1500) ** 2 * 70
Z = (fbm(Xg / 900, Yg / 900, 5, 1) - 0.5) * 70 * np.clip((np.abs(Xg - rd(Yg)) - 500) / 1500, 0, 1) - 60
grid(Xg, Yg, Z, gr)


def strip(x0, w, y0, y1, m, z=-59.6, n=160, f=rd):
    ys = np.linspace(y0, y1, n)
    xs = np.array([-w / 2, w / 2])
    Y = np.repeat(ys[:, None], 2, 1)
    grid(f(Y) + x0 + xs[None], Y, np.full_like(Y, z), m)


strip(-26, 30, -80, 6000, asp)
strip(26, 30, -80, 6000, asp)
strip(0, 8, -80, 6000, conc, -59.2)
for k in range(150):
    y = -60 + k * 24
    for x in (-36, -16, 16, 36):
        prism([(0, 0), (0.5, 0), (0.5, 9), (0, 9)], 0.05, line, 'z', 'dash', loc=(rd(y) + x, y, -59.5))
G = Boxes()
D = Boxes()
Ru = Boxes()
Wh = Boxes()
HERO = os.environ.get('WE_HERO')
ring = 2150
if HERO:  # 自己的机器当主角：站在一圈混凝土台子上，塔吊围着它
    high, turn = float(os.environ.get('WE_HERO_HIGH') or (1750 if mode == 'window' else 2750)), float(
        os.environ.get('WE_HERO_TURN') or 205
    )
    foot = hero(
        HERO,
        (ex, ey, base + 96),
        high,
        turn,
        dict(steel=steel, dark=dark, white=wht, orange=org, rust=rust, concrete=conc),
    )
    ring = max(1100, foot * 1.12)
    revolve(
        [(foot * 1.16, -20), (foot * 1.13, 40), (foot * 1.02, 44), (foot * 1.0, 96), (0, 96)],
        64,
        conc,
        'pad',
        loc=(ex, ey, base),
    )
else:  # engine shell with open bays, scaffolds and tower cranes
    tiers = [
        (2350, 0),
        (2300, 210),
        (1980, 260),
        (1930, 430),
        (1560, 480),
        (1500, 690),
        (1120, 760),
        (1060, 980),
        (700, 1050),
        (640, 1330),
        (560, 1360),
        (560, 1560),
    ]
    revolve(tiers, 48, steel, 'body', loc=(ex, ey, base))
    pier = [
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

    def cut(p, h):
        out = []
        n = len(p)
        for i in range(n):
            a, b = p[i], p[(i + 1) % n]
            if a[1] <= h:
                out.append(a)
            if (a[1] <= h) != (b[1] <= h):
                f = (h - a[1]) / (b[1] - a[1])
                out.append((a[0] + (b[0] - a[0]) * f, h))
        return out

    hs = [2230, 2230, 1950, 2230, 1620, 1300, 2230, 2080, 1450, 2230, 2230, 1760, 2230, 2230, 1980, 2230]
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16
        prism(cut(pier, hs[i]), 95, steel, 'y', 'pier', loc=(ex, ey, base), rot=(0, 0, a))
        cs, sn = math.cos(a), math.sin(a)
        if sn > 0.3:
            continue
        for k in range(300):
            z = R.random() * hs[i]
            rs = np.interp(z, [0, 560, 820, 1300, 2020, 2230], [1980, 1980, 1420, 1010, 760, 690])
            off = R.choice((-1, 1)) * 50
            r = rs - R.uniform(8, 150)
            (G if R.random() < 0.8 else Ru).add(
                (ex + r * cs - off * sn, ey + r * sn + off * cs, base + z),
                (R.uniform(10, 60), R.uniform(6, 22), R.uniform(8, 50)),
                a,
            )
        for k in range(int(hs[i] / 98)):
            z = 80 + k * 98
            rs = np.interp(z, [0, 560, 820, 1300, 2020, 2230], [1980, 1980, 1420, 1010, 760, 690])
            D.add((ex + (rs - 40) * cs, ey + (rs - 40) * sn, base + z), (130, 122, 20), a)
    for r, z0, z1 in ((2325, 0, 205), (1955, 262, 428), (1530, 482, 688), (1090, 762, 976), (670, 1052, 1326)):
        n = int(r / 13)  # buttresses, decks and shutters in rows
        for k in range(n):
            a = math.pi + math.pi * (k + 0.5) / n
            c_, s_ = math.cos(a), math.sin(a)
            G.add((ex + (r + 14) * c_, ey + (r + 14) * s_, base + (z0 + z1) / 2), (34, 9, z1 - z0), a)
            if k % 4 == 0:
                G.add((ex + (r + 34) * c_, ey + (r + 34) * s_, base + (z0 + z1) / 2 + 10), (76, 26, z1 - z0 + 34), a)
            if k % 9 == 4 and R.random() < 0.7:
                (Ru if R.random() < 0.5 else D).add(
                    (ex + (r + 40) * c_, ey + (r + 40) * s_, base + z0 + (z1 - z0) * R.uniform(0.2, 0.8)),
                    (60, R.uniform(50, 120), R.uniform(24, 60)),
                    a,
                )
        for z in np.arange(z0 + 34, z1, 46):
            for k in range(n // 2):
                a = math.pi + math.pi * (k + 0.5) / (n // 2)
                D.add(
                    (ex + (r + 18) * math.cos(a), ey + (r + 18) * math.sin(a), base + z),
                    (46, math.pi * r / (n // 2) * 1.02, 7),
                    a,
                )
        for k in range(int(n * 0.8)):
            a = math.pi + math.pi * R.random()
            G.add(
                (ex + (r - 60) * math.cos(a), ey + (r - 60) * math.sin(a), base + z1 + R.uniform(6, 30)),
                (R.uniform(20, 90), R.uniform(20, 90), R.uniform(14, 64)),
                a,
            )


def lattice(B, p0, p1, w, seg):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    M = __import__('mathutils').Matrix.Translation(p0) @ q
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        B.add((a * w / 2, b * w / 2, L / 2), (w * 0.12, w * 0.12, L), 0, 1, M)
    n = max(1, int(L / seg))
    for k in range(n + 1):
        z = L * k / n
        for a in (-1, 1):
            B.add((a * w / 2, 0, z), (w * 0.07, w, w * 0.07), 0, 1, M)
            B.add((0, a * w / 2, z), (w, w * 0.07, w * 0.07), 0, 1, M)
        if k < n:
            for a in (-1, 1):
                r = __import__('mathutils').Matrix.Translation((0, a * w / 2, z + L / n / 2)) @ __import__(
                    'mathutils'
                ).Matrix.Rotation(math.atan2(w, L / n) * (1 if k % 2 else -1), 4, 'Y')
                B.add((0, 0, 0), (w * 0.06, w * 0.06, math.hypot(w, L / n)), 0, 1, M @ r)


def crane(x, y, h, jib, yaw, B=None, w=None, z0=-60):
    B = B or Ru
    w = w or h * 0.022
    lattice(B, (x, y, z0), (x, y, z0 + h), w, w * 1.6)
    c, sn = math.cos(yaw), math.sin(yaw)
    t = z0 + h
    lattice(B, (x, y, t), (x + jib * c, y + jib * sn, t + jib * 0.04), w * 0.8, w * 1.5)
    lattice(B, (x, y, t), (x - jib * 0.32 * c, y - jib * 0.32 * sn, t), w * 0.8, w * 1.5)
    B.add((x - jib * 0.30 * c, y - jib * 0.30 * sn, t - w), (w * 2.2, w * 1.6, w * 2.4), yaw)
    B.add((x, y, t + w * 2), (w * 0.4, w * 0.4, w * 5), yaw)
    for f in (0.45, 0.95):
        p0 = Vector((x, y, t + w * 4.4))
        p1 = Vector((x + jib * f * c, y + jib * f * sn, t + w * 0.5))
        d = p1 - p0
        M = __import__('mathutils').Matrix.Translation((p0 + p1) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        B.add((0, 0, 0), (w * 0.10, w * 0.10, d.length), 0, 1, M)
    B.add((x + jib * 0.7 * c, y + jib * 0.7 * sn, t - h * 0.12), (w * 0.08, w * 0.08, h * 0.24), yaw)
    B.add((x + jib * 0.7 * c, y + jib * 0.7 * sn, t - h * 0.25), (w * 1.2, w * 1.2, w * 0.7), yaw)


for a, h, j, yw in (
    (3.5, 2500, 900, 0.4),
    (4.1, 2900, 1000, 2.6),
    (4.75, 2650, 860, -0.5),
    (5.35, 3000, 1050, 3.4),
    (5.95, 2400, 800, 2.2),
):
    crane(ex + ring * math.cos(a), ey + ring * math.sin(a), h, j, yw)
if not HERO:
    crane(ex + 520, ey - 300, 3150, 900, 2.9, w=54)
    crane(ex - 420, ey - 260, 2950, 820, 0.3, w=54)


# yard: gantries, containers, sheds, towers, tanks, vehicles
def gantry(x, y, B, h=74, sp=64):
    for sx in (-1, 1):
        for sy in (-1, 1):
            lattice(B, (x + sx * sp / 2, y + sy * 13, -60), (x + sx * sp / 2, y + sy * 8, -60 + h), 3.4, 7)
        B.add((x + sx * sp / 2, y, -60 + h * 0.55), (3, 24, 3))
    for sy in (-1, 1):
        lattice(B, (x - sp / 2 - 46, y + sy * 8, -60 + h), (x + sp / 2 + 30, y + sy * 8, -60 + h), 5, 8)
    B.add((x + 8, y, -60 + h - 6), (12, 16, 8))
    for sy in (-1, 1):
        lattice(B, (x - sp / 2, y + sy * 8, -60 + h), (x - 6, y, -60 + h + 30), 2.6, 7)
        lattice(B, (x + sp / 2, y + sy * 8, -60 + h), (x - 6, y, -60 + h + 30), 2.6, 7)


for k in range(7):
    gantry(-230, 330 + k * 230, Ru)
for k in range(4):
    gantry(330 + k * 8, 620 + k * 330, Wh, 64, 58)
cs_ = [
    mat('c%d' % i, c, 0.6, 0, 0.2, 0.2, 0.15, dist=0.05)
    for i, c in enumerate(((0.48, 0.14, 0.05), (0.60, 0.60, 0.57), (0.16, 0.25, 0.28), (0.42, 0.30, 0.12)))
]
CB = [Boxes() for _ in cs_]
for gx in range(-420, -130, 15):
    for gy in range(200, 1900, 42):
        if R.random() < 0.14:
            continue
        for h in range(R.randint(0, 5)):
            CB[int(R.random() ** 1.4 * 4)].add((gx, gy, -60 + 3 + h * 6), (5.4 + 7, 34, 5.6))
for gx in range(170, 420, 17):
    for gy in range(420, 1700, 46):
        if R.random() < 0.45:
            continue
        for h in range(R.randint(0, 4)):
            CB[int(R.random() ** 1.4 * 4)].add((gx + gy * 0.05, gy, -60 + 3 + h * 6), (12.4, 34, 5.6))
for b, m in zip(CB, cs_):
    b.make('cont', m)
S = Boxes()
for k in range(60):
    y = R.uniform(500, 4200)
    sd = R.choice((-1, 1))
    x = rd(y) + sd * R.uniform(520, 2200)
    w, d, h = R.uniform(60, 190), R.uniform(60, 220), R.uniform(16, 60)
    S.add((x, y, -60 + h / 2), (w, d, h))
    S.add((x, y, -60 + h + 2), (w * 0.6, d * 0.6, 5))
    for q in range(int(w / 14)):
        D.add((x - w / 2 + 7 + q * 14, y - d / 2 - 0.6, -60 + h * 0.5), (2, 1.6, h * 0.9))
for k in range(26):
    y = R.uniform(900, 3800)
    x = rd(y) + R.choice((-1, 1)) * R.uniform(430, 1500)
    cyl(R.uniform(16, 34), R.uniform(24, 60), (x, y, -42), wht, 'z', 24)
S.make('sheds', conc)


def tower(x, y, h):
    prism([(-9, 0), (9, 0), (8, h), (-8, h)], 16, conc, 'y', 'tw', 0.4, loc=(x, y, -60))
    prism([(-13, h), (13, h), (16, h + 11), (-16, h + 11)], 26, conc, 'y', 'tc', 0.4, loc=(x, y, -60))
    B = Boxes()
    B.add((x, y - 13.2, -60 + h + 6), (27, 0.8, 6))
    B.make('tg', glass)
    Wh.add((x, y, -60 + h + 13), (34, 30, 2.4))
    Wh.add((x + 5, y, -60 + h + 24), (0.6, 0.6, 22))
    Wh.add((x - 6, y + 3, -60 + h + 20), (0.5, 0.5, 14))
    D.add((x, y, -60 + h - 1.5), (34, 30, 1.6))


tower(-92, 300, 46)
tower(150, 520, 46)
tower(-150, 1400, 50)
for k in range(7):
    x = rd(700) - 70 + k * 0
for y in (560, 1500):
    for sx in (-1, 1):
        Wh.add((rd(y) + sx * 52, y, -46), (5, 6, 28))
    Wh.add((rd(y), y, -31), (110, 6, 7))
    D.add((rd(y) - 26, y - 3.4, -31), (36, 0.6, 5))
    D.add((rd(y) + 26, y - 3.4, -31), (36, 0.6, 5))
G.make('greeb', steel)
D.make('greebd', dark)
Ru.make('rust', rust)
Wh.make('white', wht)
vb, vo, vk = Boxes(), Boxes(), Boxes()
for k in range(230):
    y = R.uniform(60, 1500) ** 1.0 + k * 9
    lane = R.choice((-36, -28, -18, 18, 28, 36)) * (0.92)
    x = rd(y) + lane
    big = R.random() < 0.45
    B = vo if R.random() < 0.35 else vb
    if big:
        B.add((x, y, -60 + 4.4), (3.4, 12, 3.6))
        vb.add((x, y + 8 * (1 if lane > 0 else -1), -60 + 3.6), (3.2, 3.2, 3.6))
        vk.add((x, y, -60 + 1.2), (3, 14, 1.6))
    else:
        B.add((x, y, -60 + 2.0), (2.4, 5.4, 2.2))
        vk.add((x, y, -60 + 2.6), (2.2, 3.6, 1.0))
        vk.add((x, y, -60 + 0.7), (2.3, 4.6, 0.9))
vb.make('vb', wht)
vo.make('vo', org)
vk.make('vk', blk)
pp = Boxes()
for k in range(90):
    y = 20 + k * 52
    for sx in (-1, 1):
        x = rd(y) + sx * 46
        pp.add((x, y, -60 + 8), (0.5, 0.5, 16))
        pp.add((x - sx * 3, y, -60 + 16), (6, 0.4, 0.4))
pp.make('pp', dark)
light('SUN', (0, 0, 100), (1, 0.94, 0.82), 3.9, (62, 64, 100 - 52), 0.05)
if mode == 'window':
    c0 = Vector((-30, -150, 34))
    camera(c0, c0 + Vector((146.5, 1000, 128)), 16.2)
else:
    # a crane hook and a girder edge close to the lens, for depth
    c0 = Vector((-30, -150, 26))
    camera(c0, c0 + Vector((-66, 1000, 152)), 24)
json.dump(
    dict(hor=project((0, 16000, -60)), e=project((ex, ey, base + 2230)), b=project((ex, ey - 2300, base))),
    open(f'{OUT}/day-{mode}.json', 'w', encoding='utf-8'),
)
render()
