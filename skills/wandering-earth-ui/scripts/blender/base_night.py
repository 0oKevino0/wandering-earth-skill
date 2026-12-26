"""夜里的冰原：点着的发动机、运输车队、走路的人。python base_night.py <宽> <采样>
环境变量 WE_HERO=机器.py:函数 把发动机换成自己搭的机器，WE_HERO_HIGH 多高，WE_HERO_TURN 转几度"""

import sys, json
from lib import *

NAME = os.environ.get('WE_TRUCK', '移山工坊|YISHAN WORKS').split('|')
W = int(sys.argv[1])
H = round(W / 2.2)
SPP = int(sys.argv[2])
s = reset(W, H, SPP, OUT + '/night.exr')
s.cycles.max_bounces = 4
world((0.10, 0.17, 0.27), 0.05)
E0 = (1050, 7600)  # engine axis


def road(y):
    return 14 * np.sin(y / 170) + (y / 900) ** 2 * 160 - 1.5


def gh(x, y):
    d = np.abs(x - road(y))
    base = (fbm(x / 900, y / 900, 5, 1) - 0.5) * 150 * np.clip((d - 60) / 900, 0, 1) + (
        fbm(x / 60, y / 60, 5, 2) - 0.5
    ) * 9 * np.clip((d - 9) / 50, 0, 1)
    berm = 1.5 * np.exp(-(((d - 9.6) / 2.0) ** 2)) * (0.5 + fbm(x / 3, y / 3, 4, 3))
    rough = (fbm(x / 2.2, y / 2.2, 5, 4) - 0.5) * 0.55 * np.clip((d - 6) / 4, 0, 1)
    rut = -0.05 * np.exp(-(((d % 3.4 - 1.7) / 0.35) ** 2)) * (d < 6)
    return base + berm + rough + rut


snow = mat('snow', (0.62, 0.68, 0.76), 0.75, 0, 0.5, 1.4, 0.12, dist=0.12)
ice = mat('ice', (0.10, 0.125, 0.15), 0.42, 0, 0.5, 9, 0.35, dist=0.02)


def icemix():
    n = ice.node_tree.nodes
    l = ice.node_tree.links
    p = n['Principled BSDF']
    g = n.new('ShaderNodeNewGeometry')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1, 0.22, 1)
    l.new(g.outputs['Position'], mp.inputs[0])
    t = n.new('ShaderNodeTexNoise')
    t.inputs['Scale'].default_value = 0.75
    t.inputs['Detail'].default_value = 9
    t.inputs['Roughness'].default_value = 0.7
    l.new(mp.outputs[0], t.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position = 0.47
    r.color_ramp.elements[1].position = 0.60
    r.color_ramp.elements[0].color = (0.085, 0.105, 0.125, 1)
    r.color_ramp.elements[1].color = (0.50, 0.56, 0.62, 1)
    l.new(t.outputs[0], r.inputs[0])
    l.new(r.outputs[0], p.inputs['Base Color'])
    q = n.new('ShaderNodeMapRange')
    q.inputs[1].default_value = 0.46
    q.inputs[2].default_value = 0.6
    q.inputs[3].default_value = 0.24
    q.inputs[4].default_value = 0.8
    l.new(t.outputs[0], q.inputs[0])
    l.new(q.outputs[0], p.inputs['Roughness'])


icemix()
# ground, spacing grows with distance
yy = np.concatenate([np.linspace(-6, 60, 330), np.geomspace(60.3, 16000, 430)])
tt = np.linspace(-1, 1, 760)
X = np.sign(tt) * np.abs(tt) ** 1.9
Yg = np.repeat(yy[:, None], 760, 1)
half = np.clip(yy * 1.0 + 26, 26, 15000)[:, None]
Xg = road(Yg) * (1) + X[None] * half
grid(Xg, Yg, gh(Xg, Yg), snow)
ry = np.concatenate([np.linspace(-6, 60, 200), np.geomspace(60.5, 4000, 260)])
RX = np.linspace(-7, 7, 60)
ry2 = np.repeat(ry[:, None], 60, 1)
rx = road(ry2) + RX[None]
grid(
    rx,
    ry2,
    (fbm(rx / 1.2, ry2 / 6, 4, 9) - 0.47) * 0.035
    + 0.045
    + -0.04 * np.exp(-(((np.abs(RX[None]) % 3.4 - 1.7) / 0.4) ** 2)),
    ice,
)
# ---------- engine (own design: sixteen leaning piers around a throat, on three terraces)
steel = mat('steel', (0.10, 0.115, 0.13), 0.55, 0.5, 0.4, 0.02, 0.45, dist=6, streak=True)
dark = mat('dark', (0.045, 0.05, 0.055), 0.6, 0.4, 0.3, 0.03, 0.4, dist=4)
rime = mat('rime', (0.42, 0.48, 0.55), 0.8, 0, 0.4, 0.02, 0.25, dist=5)
hot = mat('hot', (0.1, 0.2, 0.4), 0.5, 0, emit=(0.20, 0.52, 1.0), es=16)
warm = mat('warm', (1, 0.6, 0.3), 0.5, emit=(1, 0.55, 0.22), es=22)
cool = mat('cool', (1, 1, 1), 0.5, emit=(0.65, 0.85, 1), es=12)
redl = mat('redl', (1, 0, 0), 0.5, emit=(1, 0.06, 0.02), es=60)
ex, ey = E0
base = -60
G = Boxes()
D = Boxes()
Lw = Boxes()
Lc = Boxes()
Lr = Boxes()
Rm = Boxes()
HERO = os.environ.get('WE_HERO')
if HERO:  # 自己的机器当主角：没有喷流，靠脚下一圈泛光灯和身上的窗照亮
    high, turn = float(os.environ.get('WE_HERO_HIGH') or 2750), float(os.environ.get('WE_HERO_TURN') or 205)
    paint_ = {
        n: mat('h-' + n, c, 0.55, 0.35, 0.4, 0.02, 0.45, dist=6, streak=True)
        for n, c in dict(
            steel=(0.13, 0.145, 0.16),
            dark=(0.05, 0.055, 0.06),
            white=(0.34, 0.37, 0.40),
            orange=(0.42, 0.12, 0.03),
            rust=(0.22, 0.08, 0.04),
            concrete=(0.16, 0.17, 0.18),
        ).items()
    }
    foot = hero(HERO, (ex, ey, base + 70), high, turn, paint_, lamps=(Lw, Lc, Lr))
    revolve(
        [(foot * 1.2, -20), (foot * 1.16, 30), (foot * 1.04, 34), (foot * 1.02, 70), (0, 70)],
        64,
        steel,
        'pad',
        loc=(ex, ey, base),
    )
    for k in range(int(foot / 5)):
        a = math.pi * (1 + k / int(foot / 5))
        Lw.add((ex + foot * 1.17 * math.cos(a), ey + foot * 1.17 * math.sin(a), base + 40), (3, 4, 2.6), a)
    for a, c, e in (
        (3.5, (1, 0.72, 0.44), 1.0),
        (4.2, (0.62, 0.80, 1), 0.8),
        (5.1, (0.62, 0.80, 1), 1.1),
        (5.9, (1, 0.72, 0.44), 1.2),
    ):
        light(
            'SPOT',
            (ex + foot * 1.5 * math.cos(a), ey + foot * 1.5 * math.sin(a), base + 60),
            c,
            e * high**2 * 26,
            (ex, ey, base + high * 0.55),
            20,
            1.15,
            0.8,
        )
else:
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
        (560, 1700),
        (640, 1760),
        (640, 1830),
        (470, 1840),
    ]
    revolve(tiers, 48, steel, 'body', loc=(ex, ey, base))
    revolve([(470, 1840), (330, 1500), (300, 1300)], 48, hot, 'throat', loc=(ex, ey, base))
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
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16
        o = prism(pier, 95, steel, 'y', 'pier', loc=(ex, ey, base), rot=(0, 0, a))
        o2 = prism(
            [(r + 14, z + 6) if k < 6 else (r, z) for k, (r, z) in enumerate(pier)],
            38,
            dark,
            'y',
            'spine',
            loc=(ex, ey, base),
            rot=(0, 0, a),
        )
        cs, sn = math.cos(a), math.sin(a)
        if sn > 0.3:
            continue
        for k in range(420):
            t = R.random()
            z = t * 2200
            rs = np.interp(z, [0, 560, 820, 1300, 2020, 2230], [1980, 1980, 1420, 1010, 760, 690])
            off = R.choice((-1, 1)) * 50
            r = rs - R.uniform(8, 150)
            c = (ex + r * cs - off * sn, ey + r * sn + off * cs, base + z)
            G.add(c, (R.uniform(10, 60), R.uniform(6, 22), R.uniform(8, 50)), a)
            if R.random() < 0.10:
                (Lw if R.random() < 0.7 else Lc).add((c[0], c[1] - 14, c[2]), (R.uniform(2, 6), 5, 2.6), a)
        for k in range(46):
            z = 60 + k * 46
            rs = np.interp(z, [0, 560, 820, 1300, 2020, 2230], [1980, 1980, 1420, 1010, 760, 690]) + 20
            if k % 2 == 0:
                Lc.add((ex + rs * cs, ey + rs * sn, base + z), (3, 3, 2.2), a)
        for k in range(22):  # cross ribs on the piers
            z = 80 + k * 98
            rs = np.interp(z, [0, 560, 820, 1300, 2020, 2230], [1980, 1980, 1420, 1010, 760, 690])
            G.add((ex + (rs - 40) * cs, ey + (rs - 40) * sn, base + z), (130, 122, 20), a)
        Lr.add((ex + 700 * cs, ey + 700 * sn, base + 2250), (14, 14, 14))
    for r, z0, n in ((2325, 30, 1500), (1955, 280, 1200), (1530, 500, 900), (1090, 780, 650), (670, 1070, 420)):
        for k in range(n):
            a = R.uniform(math.pi, 2 * math.pi)
            z = z0 + R.random() * 190
            h = R.uniform(10, 90)
            w = R.uniform(12, 80)
            c = (ex + (r + 4) * math.cos(a), ey + (r + 4) * math.sin(a), base + z)
            (G if R.random() < 0.7 else D).add(c, (R.uniform(12, 46), w, h), a)
            if R.random() < 0.13:
                q = (ex + (r + 30) * math.cos(a), ey + (r + 30) * math.sin(a), base + z0 + round((z - z0) / 38) * 38)
                (Lw if R.random() < 0.8 else Lc).add(q, (4, R.uniform(2, 9), 2.4), a)
        for k in range(int(r / 7)):  # walkway lamps, one level per terrace
            a = math.pi * (1 + k / (r / 7))
            Lw.add((ex + (r + 34) * math.cos(a), ey + (r + 34) * math.sin(a), base + z0 + 12), (3, 4, 2.6), a)
            if k % 3 == 0:
                Lc.add((ex + (r + 34) * math.cos(a), ey + (r + 34) * math.sin(a), base + z0 + 108), (3, 7, 2), a)
        for k in range(int(n / 3)):  # snow lying on the ledges
            a = math.pi + math.pi * k / (n / 3)
            Rm.add(
                (
                    ex + (r - 20) * math.cos(a),
                    ey + (r - 20) * math.sin(a),
                    base + z0 + (182 if r > 1200 else 205) + R.uniform(-4, 8),
                ),
                (70, math.pi * r / (n / 3) * 1.1, R.uniform(10, 26)),
                a,
            )
    for z in (1400, 1500, 1600, 1680):
        for k in range(60):
            a = math.pi + math.pi * k / 60
            G.add((ex + 566 * math.cos(a), ey + 566 * math.sin(a), base + z), (26, 22, 60), a)
G.make('greeb', steel)
D.make('greebd', dark)
Rm.make('rime', rime)
# ---------- mid ground: a buried city block, pylons, gantries along the road
bl = mat('bld', (0.10, 0.115, 0.13), 0.75, 0.1, 0.6, 0.045, 0.95, dist=2.5, streak=True)
B = Boxes()
Bs = Boxes()
ICE = []


def tower(x, y, w, d, h, rz):
    g = float(gh(np.array([x * 1.0]), np.array([y * 1.0]))[0])
    B.add((x, y, g + h / 2 - 12), (w, d, h), rz)
    Bs.add((x, y, g + h - 12 + 1.5), (w * 1.02, d * 1.02, 4), rz, 0.94)
    for f in range(int(h / 9)):
        B.add((x, y, g - 8 + f * 9), (w + 1.8, d + 1.8, 2.0), rz)
    for q in range(int(w / 7)):
        B.add(
            (
                x - w / 2 * math.cos(rz) * 0 + (-w / 2 + 3.5 + q * 7) * math.cos(rz) + (d / 2) * math.sin(rz),
                y + (-w / 2 + 3.5 + q * 7) * math.sin(rz) - (d / 2) * math.cos(rz),
                g + h / 2 - 14,
            ),
            (1.3, 2.4, h - 6),
            rz,
        )
    for q in range(5):
        B.add(
            (x + R.uniform(-w, w) * 0.4, y + R.uniform(-d, d) * 0.3, g + h - 10),
            (R.uniform(4, 16), R.uniform(4, 12), R.uniform(6, 26)),
            rz,
        )
    ICE.append((x, y - d * 0.4, g, w, d))


for k in range(46):
    side = -1 if k % 5 < 3 else 1
    y = R.uniform(900, 3600)
    x = float(road(np.array(y))) + side * (R.uniform(150, 1500) * (y / 2200) ** 0.6)
    tower(
        x,
        y,
        R.uniform(26, 60),
        R.uniform(24, 46),
        R.choice((45, 70, 95, 140, 190, 240)) * R.uniform(0.8, 1.2),
        R.uniform(-0.3, 0.3),
    )

for x, y, g, w, d in ICE:  # drifts heaped against the walls
    n = 26
    a, b = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n))
    r2 = np.sqrt(a * a + b * b)
    h = R.uniform(9, 30)
    grid(
        x + a * w * 1.7,
        y + b * d * 1.7,
        g - 6 + h * np.clip(1 - r2, 0, 1) ** 1.3 * (0.6 + 0.8 * fbm(a * 2 + x, b * 2 + y, 4, 5)),
        snow,
    )
B.make('city', bl)
Bs.make('citysnow', snow)
P = Boxes()
pm = mat('pole', (0.09, 0.09, 0.09), 0.5, 0.7)
for k in range(26):
    y = 22 + k * 38
    x = float(road(np.array(float(y)))) + 9.4
    P.add((x, y, 4.6), (0.22, 0.22, 9.6))
    P.add((x - 1.4, y, 9.3), (3, 0.18, 0.18))
    P.add((x - 2.6, y, 9.2), (0.95, 0.42, 0.16))
    P.add((x, y, 0.5), (0.8, 0.8, 1.3))
    Lw.add((x - 2.6, y, 9.10), (0.8, 0.34, 0.05))
    if k < 9:
        light('SPOT', (x - 2.6, y, 9.0), (1, 0.56, 0.22), 2600, (x - 4.2, y, 0), 0.25, 2.3, 0.9)
P.make('poles', pm, 0.02)
Lw.make('Lw', warm)
Lc.make('Lc', cool)
Lr.make('Lr', redl)
# ---------- trucks (own design)
paint = mat('paint', (0.34, 0.36, 0.36), 0.55, 0.25, 0.35, 1.2, 0.5, dist=0.01, streak=True)
org = mat('org', (0.52, 0.14, 0.035), 0.5, 0.1, 0.35, 1.2, 0.45, dist=0.01, streak=True)
rub = mat('rub', (0.02, 0.02, 0.02), 0.85, 0, 0.5, 6, 0.3, dist=0.03)
blk = mat('blk', (0.03, 0.032, 0.035), 0.45, 0.5, 0.2, 3, 0.4, dist=0.01)
gls = mat('gls', (0.01, 0.014, 0.02), 0.08)
taill = mat('taill', (1, 0, 0), 0.4, emit=(1, 0.035, 0.01), es=45)
headl = mat('headl', (1, 1, 1), 0.4, emit=(1, 0.86, 0.66), es=70)
amb = mat('amb', (1, 0.5, 0), 0.4, emit=(1, 0.42, 0.05), es=60)
wht = mat('wht', (0.6, 0.63, 0.66), 0.5, 0, 0.3, 2, 0.3, dist=0.01)


def truck(y, dx, rz=0, cargo=True, away=True):
    x = float(road(np.array(float(y)))) + dx
    root = bpy.data.objects.new('T', None)
    s.collection.objects.link(root)
    root.location = (x, y, 0.03)
    root.rotation_euler = (
        0,
        0,
        rz
        + (0 if away else math.pi)
        - math.atan((float(road(np.array(y + 1.0))) - float(road(np.array(y - 1.0)))) / 2),
    )

    def put(o):
        o.parent = root
        return o

    # chassis, +y is forward, rear at y=-6
    c = Boxes()
    c.add((0, 0, 1.35), (1.5, 12, 0.5))
    c.add((0, -5.9, 1.25), (3.0, 0.25, 0.42))
    c.add((-1.35, 0, 1.2), (0.5, 3.2, 0.75))
    c.add((1.35, 0, 1.2), (0.5, 3.2, 0.75))
    for yy_ in (-5.0, -3.2, -1.4):
        c.add((0, yy_, 1.0), (2.6, 0.35, 0.35))
    c.add((0, 6.35, 1.0), (3.1, 0.5, 0.7))
    c.add((-1.2, -6.05, 0.75), (0.7, 0.05, 0.6))
    c.add((1.2, -6.05, 0.75), (0.7, 0.05, 0.6))
    put(c.make('ch', blk, 0.03))
    for yy_ in (-4.7, -3.0, 2.0, 4.6):
        for sx in (-1, 1):
            w = put(
                revolve(
                    [
                        (0, -0.32),
                        (0.45, -0.32),
                        (0.5, -0.2),
                        (0.62, -0.3),
                        (0.86, -0.29),
                        (0.92, -0.18),
                        (0.92, 0.18),
                        (0.86, 0.29),
                        (0.62, 0.3),
                        (0.5, 0.2),
                        (0.45, 0.32),
                        (0, 0.32),
                    ],
                    28,
                    rub,
                    'wh',
                    smooth=False,
                    loc=(sx * 1.32, yy_, 0.92),
                    rot=(0, math.pi / 2, 0),
                )
            )
    cab = [
        (3.1, 1.6),
        (3.1, 4.05),
        (3.6, 4.35),
        (5.2, 4.35),
        (6.1, 3.2),
        (6.55, 2.7),
        (6.55, 1.5),
        (6.2, 1.3),
        (3.1, 1.3),
    ]
    put(prism(cab, 2.9, paint, 'x', 'cab', 0.05))
    put(prism([(5.32, 4.12), (6.0, 3.28), (6.06, 3.33), (5.38, 4.17)], 2.5, gls, 'x', 'ws'))
    for sx in (-1, 1):
        put(
            prism(
                [(4.3, 3.1), (4.3, 4.0), (5.15, 4.0), (5.75, 3.2), (5.75, 3.1)],
                0.04,
                gls,
                'x',
                'sw',
                loc=(sx * 1.46, 0, 0),
            )
        )
    rk = Boxes()
    rk.add((0, 3.3, 4.62), (2.7, 0.5, 0.14))
    rk.add((0, 2.75, 3.1), (2.7, 0.35, 2.6))
    rk.add((1.0, 2.75, 4.9), (0.24, 0.24, 1.4))
    put(rk.make('rk', blk, 0.03))
    if cargo:
        L = 8.2
        oct_ = [
            (-1.45, 1.75),
            (-1.45, 3.95),
            (-1.1, 4.3),
            (1.1, 4.3),
            (1.45, 3.95),
            (1.45, 1.75),
            (1.2, 1.62),
            (-1.2, 1.62),
        ]
        put(prism(oct_, L, org if cargo == 'o' else paint, 'y', 'cont', 0.05, loc=(0, -1.75, 0)))
        rb = Boxes()
        for k in range(7):
            rb.add((-1.5, -5.6 + k * 1.28, 2.85), (0.12, 0.16, 2.1))
            rb.add((1.5, -5.6 + k * 1.28, 2.85), (0.12, 0.16, 2.1))
            rb.add((0, -5.6 + k * 1.28, 4.34), (2.2, 0.16, 0.10))
        rb.add((0, -5.9, 2.95), (0.06, 0.12, 2.4))
        rb.add((-0.45, -5.93, 2.95), (0.07, 0.07, 2.3))
        rb.add((0.45, -5.93, 2.95), (0.07, 0.07, 2.3))
        rb.add((0, -5.9, 1.72), (2.6, 0.12, 0.14))
        put(rb.make('rb', blk, 0.015))
        if y < 60:

            def txt(t, font, size, loc, mt):
                cu = bpy.data.curves.new('t', 'FONT')
                cu.body = t
                cu.font = bpy.data.fonts.load(ttf(font), check_existing=True)
                cu.size = size
                cu.align_x = 'CENTER'
                cu.extrude = 0.004
                cu.materials.append(mt)
                q = bpy.data.objects.new('t', cu)
                s.collection.objects.link(q)
                q.location = loc
                q.rotation_euler = (math.pi / 2, 0, 0)
                put(q)

            txt('07', 'din-700', 0.80, (-0.95, -5.925, 2.95), wht)
            txt(
                NAME[0],
                'raj-700' if NAME[0].isascii() else 'zhi-mang-xing',  # 车上的英文是喷漆编号，不用毛笔
                min(0.38, 2.05 / len(NAME[0])) if NAME[0].isascii() else 0.66,
                (0.95, -5.925, 3.42),
                wht,
            )
            txt(NAME[1], 'raj-700', 0.145, (0.95, -5.925, 3.16), wht)
            txt('NON-LOAD', 'raj-700', 0.15, (0.95, -5.925, 2.25), wht)
            hz = Boxes()
            for k in range(10):
                hz.add((-1.35 + k * 0.3, -6.035, 1.02), (0.13, 0.02, 0.10), 0)
            put(hz.make('hz', mat('yel', (0.75, 0.42, 0.05), 0.5, 0, 0.3, 3, 0.3, dist=0.01)))
            hg = Boxes()
            for hh in (2.15, 2.85, 3.6):
                for sx in (-1, 1):
                    hg.add((sx * 1.3, -5.95, hh), (0.3, 0.10, 0.09))
                    hg.add((sx * 0.3, -5.95, hh), (0.36, 0.08, 0.06))
            hg.add((-0.45, -6.0, 2.6), (0.09, 0.10, 0.5))
            hg.add((0.45, -6.0, 2.6), (0.09, 0.10, 0.5))
            hg.add((-1.5, -5.9, 1.75), (0.1, 0.5, 0.6))
            put(hg.make('hg', blk, 0.012))
        d = Boxes()
        d.add((-0.90, -5.88, 2.95), (1.0, 0.05, 2.0))
        d.add((0.90, -5.88, 2.95), (1.0, 0.05, 2.0))
        put(d.make('dr', org if cargo == 'o' else paint, 0.02))
        sn = Boxes()
        for k in range(12):
            sn.add(
                (R.uniform(-0.8, 0.8), -5.4 + k * 0.7, 4.36),
                (R.uniform(0.8, 1.8), R.uniform(0.6, 1.1), R.uniform(0.06, 0.16)),
                0,
                0.7,
            )
        put(sn.make('sn', snow, 0.03))
    t = Boxes()
    for sx in (-1, 1):
        t.add((sx * 1.22, -6.04, 1.27), (0.42, 0.05, 0.17))
        t.add((sx * 1.25, -5.93, 4.12), (0.16, 0.05, 0.08))
    put(t.make('tl', taill))
    h = Boxes()
    for sx in (-1, 1):
        h.add((sx * 1.05, 6.62, 1.75), (0.5, 0.05, 0.2))
        h.add((sx * 0.8, 3.58, 4.62), (0.5, 0.05, 0.12))
    put(h.make('hl', headl))
    a = Boxes()
    a.add((0, 3.3, 4.76), (0.6, 0.25, 0.14))
    put(a.make('am', amb))
    bpy.context.view_layer.update()
    for sx in (-1.05, 1.05):
        q = root.matrix_world @ Vector((sx, 6.8, 1.75))
        tg = root.matrix_world @ Vector((sx * 1.5, 30, 0.2))
        light('SPOT', q, (1, 0.84, 0.62), 7000 if away else 2600, tg, 0.12, 0.7, 0.7)
    q = root.matrix_world @ Vector((0, -6.5, 1.3))
    light('POINT', q, (1, 0.05, 0.02), 55 if y < 60 else 90, None, 0.3)
    return root


truck(36, 2.9, 0, 'o')
truck(70, 3.0, 0, True)
truck(108, 2.9, 0, 'o')
truck(165, 2.8)
truck(235, 2.6)
truck(330, 2.6)
truck(450, 2.6)
truck(620, 2.6)
truck(128, -3.2, 0, True, False)
truck(210, -3.0, 0, 'o', False)
truck(400, -3.0, 0, True, False)
# ---------- people
suit = mat('suit', (0.30, 0.10, 0.03), 0.7, 0.05, 0.3, 9, 0.35, dist=0.01)
suit2 = mat('suit2', (0.16, 0.17, 0.18), 0.7, 0.05, 0.3, 9, 0.35, dist=0.01)
import crew

Soup = crew.Soup
crew.mats()
hel = mat('hel', (0.62, 0.63, 0.61), 0.32, 0, 0.1, 20, 0.12, dist=0.002)
hel2 = mat('hel2', (0.50, 0.13, 0.025), 0.34, 0, 0.1, 20, 0.12, dist=0.002)
pkm = mat('pkm', (0.095, 0.105, 0.115), 0.7, 0, 0.3, 22, 0.22, dist=0.004)
hose = mat('hose', (0.03, 0.032, 0.035), 0.5)
rl = mat('rl', (0, 0, 0), 0.5, emit=(1, 0.05, 0.02), es=26)
wl = mat('wl', (0, 0, 0), 0.5, emit=(1, 0.9, 0.72), es=14)


def person(x, y, face=0, m=None, stride=0.25, lampt=None, arm=0.2, kind='suitO', sc=0.97):
    z = float(gh(np.array([x * 1.0]), np.array([y * 1.0]))[0]) + 0.02
    z = max(z, 0.05)
    r = crew.root_at(x, y, z - 0.02, face, sc)
    st = stride * 0.55
    S = Soup()
    for sx, o_ in ((-1, st), (1, -st)):
        S.cap((sx * 0.105, 0, 0.95), (sx * 0.130, o_ * 0.45 + 0.03, 0.53), 0.142, 0.116)
        S.cap((sx * 0.130, o_ * 0.45 + 0.03, 0.53), (sx * 0.138, o_ - 0.02, 0.17), 0.116, 0.104)
        S.ell((sx * 0.131, o_ * 0.45 + 0.045, 0.53), (0.122, 0.125, 0.10))
    S.ell((0, 0, 1.00), (0.215, 0.172, 0.15))
    S.cap((0, 0, 1.02), (0, 0.005, 1.38), 0.178, 0.196, 18, (1.10, 0.88))
    S.ell((0, 0.0, 1.45), (0.245, 0.185, 0.20))
    S.cap((0, 0.005, 1.56), (0, 0.01, 1.70), 0.150, 0.128)
    for sx, o_ in ((-1, -1), (1, 1)):
        sh, el, wr = (
            (sx * 0.245, 0, 1.555),
            (sx * 0.325, -0.045 + 0.05 * o_ * stride * 4 * 0.25, 1.27),
            (sx * 0.318, 0.105 + 0.10 * o_ * stride, 1.035),
        )
        S.cap((sx * 0.12, 0, 1.58), sh, 0.105, 0.108)
        S.cap(sh, el, 0.104, 0.088)
        S.cap(el, wr, 0.090, 0.074)
    MJ = crew.jacket(r, kind, 1.655, extra=((0.335, 0.375),))
    S.make(MJ, r, 0.013, 3, 0.020)
    G = Soup()
    for sx, o_ in ((-1, -1), (1, 1)):
        w = (sx * 0.318, 0.105 + 0.10 * o_ * stride, 1.035)
        G.cap(w, (w[0], w[1] + 0.012, w[2] - 0.03), 0.082, 0.078)
        G.ell((w[0] * 0.995, w[1] + 0.03, w[2] - 0.095), (0.050, 0.062, 0.066))
        G.cap((w[0] * 0.99, w[1] + 0.035, w[2] - 0.11), (w[0] * 0.98, w[1] + 0.055, w[2] - 0.165), 0.042, 0.030)
    for sx, o_ in ((-1, st), (1, -st)):
        lift = 0.05 if o_ < 0 else 0
        G.cap((sx * 0.138, o_ - 0.02, 0.20), (sx * 0.139, o_ - 0.03, 0.10), 0.116, 0.108)
        G.cap((sx * 0.139, o_ - 0.055, 0.075 + lift), (sx * 0.150, o_ + 0.155, 0.068), 0.086, 0.078, 16, (1, 0.85))
    for k in range(26):
        a, a2 = 6.2832 * k / 26, 6.2832 * (k + 1) / 26
        G.cap(
            (0.222 * math.cos(a), 0.004 + 0.180 * math.sin(a), 1.045),
            (0.222 * math.cos(a2), 0.004 + 0.180 * math.sin(a2), 1.045),
            0.026,
            0.026,
            8,
        )
    G.make(pkm, r, 0.011, 2, 0.004)
    HM = hel if kind == 'suitO' else hel2
    H_ = Soup()
    H_.ell((0, 0.012, 1.865), (0.158, 0.172, 0.170))
    H_.cap((0, 0.0, 1.745), (0, 0.005, 1.80), 0.140, 0.150)
    H_.make(HM, r, 0.009, 2)
    R_ = Soup()
    for zz, rr, th in ((1.735, 0.150, 0.022), (1.905, 0.1645, 0.010)):
        for k in range(30):
            a, a2 = 6.2832 * k / 30, 6.2832 * (k + 1) / 30
            R_.cap(
                (rr * math.cos(a), 0.010 + rr * 1.05 * math.sin(a), zz),
                (rr * math.cos(a2), 0.010 + rr * 1.05 * math.sin(a2), zz),
                th,
                th,
                8,
            )
    for sx in (-1, 1):
        n = 10
        for k in range(n):  # hoses from the pack into the collar
            f = lambda t: (
                sx * (0.105 + 0.045 * math.sin(3.14 * t)),
                -0.33 + 0.22 * t,
                1.60 + 0.13 * math.sin(1.57 * t) + 0.02,
            )
            R_.cap(f(k / n), f((k + 1) / n), 0.0135, 0.0135, 8)
        R_.cap((sx * 0.168, 0.02, 1.885), (sx * 0.182, 0.02, 1.885), 0.034, 0.030, 14)
    R_.make(hose, r, 0.0065, 1)
    P_ = Boxes()
    P_.add((0, -0.285, 1.395), (0.405, 0.215, 0.50))
    P_.add((0, -0.262, 1.075), (0.36, 0.17, 0.13))
    P_.add((0, -0.300, 1.665), (0.30, 0.15, 0.055))
    q = P_.make('pk', pkm, 0.045)
    q.parent = r
    b_ = q.modifiers['b']
    b_.segments = 4
    D_ = Boxes()
    D_.add((0, -0.395, 1.500), (0.30, 0.018, 0.17))
    D_.add((0, -0.395, 1.260), (0.30, 0.018, 0.19))
    q = D_.make('pkd', hose, 0.010)
    q.parent = r
    T_ = Boxes()
    T_.add((0, -0.4065, 1.385), (0.335, 0.006, 0.026))
    T_.add((-0.115, -0.4075, 1.225), (0.022, 0.006, 0.12))
    T_.add((0.115, -0.4075, 1.225), (0.022, 0.006, 0.12))
    q = T_.make('tp', wht)
    q.parent = r
    for sx in (-1, 1):
        q = cyl(0.050, 0.40, (sx * 0.232, -0.265, 1.36), HM, 'z', 22, 0.018, 'tank')
        q.parent = r
        q = cyl(0.053, 0.03, (sx * 0.232, -0.265, 1.44), hose, 'z', 22, 0.004, 'band')
        q.parent = r
    q = cyl(0.004, 0.42, (-0.135, -0.30, 1.90), hose, 'z', 8, 0, 'ant')
    q.parent = r
    q = cyl(0.013, 0.016, (0.105, -0.300, 1.700), rl, 'z', 12, 0, 'led')
    q.parent = r
    q = cyl(0.011, 0.012, (0, -0.403, 1.53), wl, 'y', 12, 0, 'led2')
    q.parent = r
    return r


person(-5.3, 20.5, 0.0, None, 0.34, kind='suitO')
person(-4.0, 22.6, -0.12, None, 0.38, kind='suitG')
light('SPOT', (-5.0, 20.95, 1.45), (1, 0.88, 0.7), 500, (-4.6, 34, 0), 0.04, 0.9, 0.5)
light('SPOT', (-3.7, 23.05, 1.45), (1, 0.88, 0.7), 500, (-3.0, 38, 0), 0.04, 0.9, 0.5)
person(float(road(np.array(47.0))) - 7.2, 47, 0.1, None, 0.30, kind='suitO')
person(float(road(np.array(50.0))) - 6.4, 50, 0.1, None, 0.26, kind='suitG')
bpy.context.view_layer.update()
# ---------- light from the plume
if not HERO:
    pl = mat('pl', (0, 0, 0), 1, emit=(0.33, 0.66, 1), es=9)
    o = revolve([(150, 1750), (170, 3000), (260, 9000)], 24, pl, 'plume', loc=(ex, ey, base))
    o.visible_camera = False
light('SUN', (0, 0, 100), (0.42, 0.68, 1.0), 0.62 if HERO else 1.15, (0 - ex * 0.02 - 0, -ey * 0.02, 100 - 46), 0.06)
light('SUN', (0, 0, 100), (0.45, 0.66, 1), 0.26, (75, 42, 100 - 38), 0.02)
light('AREA', (-30, -10, 40), (0.35, 0.5, 0.75), 1500, (0, 25, 0), 30)
camera((-1.9, -1.2, 1.62), (-2.2, 60, 10.6), 29)
meta = dict(
    plume0=project((ex, ey, base + 1840)),
    plume1=project((ex, ey, base + 9000)),
    hor=project((0, 16000, 0)),
    w=project((ex + 300, ey, base + 1840)),
    dist=ey,
    hero=bool(HERO),
)
json.dump(meta, open(OUT + '/night.json', 'w', encoding='utf-8'))
render()
