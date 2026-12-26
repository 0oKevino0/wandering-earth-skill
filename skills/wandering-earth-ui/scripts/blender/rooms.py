"""两间屋子：tower 白天的控制塔台，hall 暗的地下指挥大厅。一般由 render.py 调用。
  python rooms.py tower back 2400 44      背景层（人不入镜，但影子和反光都在）
  python rooms.py tower people 2400 44    只有前景的人，透明底
屏幕贴图放在 WE_SCREENS 指的文件夹里，全是 1920×1080 的 PNG：main.png 是正中那块，其余任意命名，轮流贴到小屏上。
正中的屏一定要正对镜头、不被人挡住：网页上活的界面要盖在它上面。"""

import sys, json
from crew import *

ROOM, LAYER, W, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
H = W // 2
assert LAYER in ('back', 'people')
s = reset(W, H, SPP, f'{OUT}/{ROOM}-{LAYER}.exr')
FG = []
SCR = {}
IMG = {}


def image(p):
    if p not in IMG:
        IMG[p] = bpy.data.images.load(p)
    return IMG[p]


def smat(p, e=1.4, rough=0.22, spec=0.5):
    m = bpy.data.materials.new('scr')
    m.use_nodes = True
    n = m.node_tree.nodes
    l = m.node_tree.links
    q = n['Principled BSDF']
    q.inputs['Base Color'].default_value = (0.004, 0.004, 0.005, 1)
    q.inputs['Roughness'].default_value = rough
    q.inputs['Specular IOR Level'].default_value = spec
    t = n.new('ShaderNodeTexImage')
    t.image = image(p)
    t.extension = 'EXTEND'
    l.new(t.outputs[0], q.inputs['Emission Color'])
    q.inputs['Emission Strength'].default_value = e
    return m


SM = {}


def quad(P, m, name='q'):
    """P: bottom-left, bottom-right, top-right, top-left as seen from the front"""
    o = mesh(name, P, [(0, 1, 2, 3)], m)
    uv = o.data.uv_layers.new(name='UVMap')
    [setattr(uv.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    return o


def screen(p, c, w, h=None, rz=0, tilt=0, e=1.4, bez=0.022, dep=0.05, m=None, key=None):
    """c centre, rz turn about z, tilt back about x; faces -y"""
    h = h or w * 9 / 16
    k = (p, e)
    SM.setdefault(k, smat(p, e))
    from mathutils import Matrix

    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(-tilt, 4, 'X')
    P = [M @ Vector((x * w / 2, 0, z * h / 2)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = quad(P, SM[k], 'screen')
    b = Boxes()
    t = bez
    b.add((0, dep / 2 + 0.002, 0), (w + 2 * t, dep, h + 2 * t), M=M)
    for x in (-1, 1):
        b.add((x * (w / 2 + t / 2), -0.006, 0), (t, 0.016, h + 2 * t), M=M)
    for z in (-1, 1):
        b.add((0, -0.006, z * (h / 2 + t / 2)), (w + 2 * t, 0.016, t), M=M)
    b.make('bezel', m or MT['bez'], 0.004)
    if key:
        SCR[key] = P
    return o


def people(o):
    FG.append(o)
    return o


import glob

SD = os.path.abspath(os.environ.get('WE_SCREENS', 'screens'))
MAIN = os.path.join(SD, 'main.png')
SIDE = sorted(p for p in glob.glob(SD + '/*.png') if p != MAIN) or [MAIN]
assert os.path.exists(MAIN), '没有 ' + MAIN + '：先用 shoot.py board 把界面导出成 PNG'
NAMES = ['A-lift', 'A-net', 'A-radar', 'B-1', 'A-engine', 'C-0', 'B-2']
bd = lambda n: MAIN if n == 'main' else SIDE[NAMES.index(n) % len(SIDE)]
mats()
MT['bez'] = mat('bez', (0.018, 0.019, 0.021), 0.38)
MT['pan'] = mat('pan', (0.50, 0.52, 0.51), 0.55, 0, 0.12, 9, 0.10, dist=0.004)
MT['panl'] = mat('panl', (0.66, 0.67, 0.65), 0.5, 0, 0.10, 9, 0.08, dist=0.003)
MT['steel'] = mat('steel', (0.12, 0.13, 0.14), 0.45, 0.6, 0.1, 12, 0.15, dist=0.003)
MT['org'] = mat('org', (0.62, 0.15, 0.035), 0.5, 0, 0.1, 14, 0.15, dist=0.002)
MT['teal'] = mat('tealp', (0.09, 0.20, 0.21), 0.5, 0, 0.1, 14, 0.1, dist=0.002)


def glow(name, col, e):
    return mat(name, (0, 0, 0), 0.5, emit=col, es=e)


def bake(root):
    """flatten one figure to a single mesh so it can be repeated"""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    inv = root.matrix_world.inverted()
    v = []
    f = []
    mi = []
    ms = []
    kids = list(root.children_recursive)
    for o in kids:
        if o.type != 'MESH':
            continue
        e = o.evaluated_get(dg)
        d = e.to_mesh()
        M = inv @ o.matrix_world
        n = len(v)
        v += [tuple(M @ q.co) for q in d.vertices]
        mt = o.data.materials[0]
        if mt not in ms:
            ms.append(mt)
        k = ms.index(mt)
        for p in d.polygons:
            f.append(tuple(n + i for i in p.vertices))
            mi.append(k)
        e.to_mesh_clear()
    d = bpy.data.meshes.new('fig')
    d.from_pydata(v, [], f)
    [d.materials.append(m) for m in ms]
    d.polygons.foreach_set('material_index', mi)
    d.polygons.foreach_set('use_smooth', [True] * len(f))
    d.update()
    for o in kids + [root]:
        bpy.data.objects.remove(o, do_unlink=True)
    return d


def put(d, x, y, z, rz=0, sc=1):
    o = bpy.data.objects.new('p', d)
    o.location = (x, y, z)
    o.rotation_euler = (0, 0, rz)
    o.scale = (sc,) * 3
    bpy.context.scene.collection.objects.link(o)
    return o


def decal(txt, c, h, rz=0, col=(235, 238, 236), tilt=0, font=None, e=0, op=0.86, track=0):
    from PIL import Image, ImageDraw, ImageFont
    from mathutils import Matrix
    import hashlib

    f = ImageFont.truetype(font or ttf('raj-700'), 150)
    w = int(sum(f.getlength(ch) + track for ch in txt)) + 20
    im = Image.new('L', (w, 170), 0)
    d = ImageDraw.Draw(im)
    x = 10
    for ch in txt:
        d.text((x, -22), ch, font=f, fill=255)
        x += f.getlength(ch) + track
    p = TMP + '/we_dc_' + hashlib.md5((txt + str(track)).encode()).hexdigest()[:8] + '.png'
    im.save(p)
    m = bpy.data.materials.new('dc')
    m.use_nodes = True
    n = m.node_tree.nodes
    q = n['Principled BSDF']
    t = n.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(p)
    t.image.colorspace_settings.name = 'Non-Color'
    a = n.new('ShaderNodeMath')
    a.operation = 'MULTIPLY'
    a.inputs[1].default_value = op
    m.node_tree.links.new(t.outputs[0], a.inputs[0])
    m.node_tree.links.new(a.outputs[0], q.inputs['Alpha'])
    k = [(v / 255) ** 2.2 for v in col]
    q.inputs['Base Color'].default_value = (*k, 1)
    q.inputs['Roughness'].default_value = 0.7
    if e:
        q.inputs['Emission Color'].default_value = (*k, 1)
        q.inputs['Emission Strength'].default_value = e
    W_ = h * w / 170
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(-tilt, 4, 'X')
    return quad([M @ Vector((x * W_ / 2, 0, z * h / 2)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], m, 'decal')


def keyboard(B, K, c, rz=0, w=0.42):
    B.add(c, (w, 0.15, 0.022), rz)
    for r in range(5):
        for k in range(15):
            x, y = (k - 7) * w / 16, (r - 2) * 0.026
            K.add(
                (c[0] + x * math.cos(rz) - y * math.sin(rz), c[1] + x * math.sin(rz) + y * math.cos(rz), c[2] + 0.015),
                (w / 19, 0.020, 0.010),
                rz,
            )


if ROOM == 'tower':
    world((0.55, 0.70, 0.74), 0.55)
    CZ = 1.82
    cam = Vector((0, -4.25, CZ))
    camera(cam, cam + Vector((0, 10, 0)), 27)
    # plan of the glass: three wide panes seen, leaning out at the top
    P = [(-5.7, -3.4), (-5.0, 0.35), (-3.15, 2.15), (3.15, 2.15), (5.0, 0.35), (5.7, -3.4)]
    zs, zt = 0.93, 3.50
    LE = 0.46

    def out(p):
        n = Vector((p[0] * 0.55, p[1] + 1.2)).normalized()
        return (p[0] + n[0] * LE, p[1] + n[1] * LE)

    fr = Boxes()
    wl = Boxes()
    wd = Boxes()
    og = Boxes()
    st = Boxes()
    bk = Boxes()

    def bar(a, b, w, B):  # square bar between two points
        a, b = Vector(a), Vector(b)
        d = b - a
        q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        from mathutils import Matrix

        B.add((0, 0, 0), (w, w, d.length), M=Matrix.Translation((a + b) / 2) @ q)

    for p in P:
        q = out(p)
        bar((*p, zs - 0.05), (*q, zt + 0.05), 0.13, fr)
        bar((p[0], p[1] - 0.10, zs), (q[0], q[1] - 0.10, zt), 0.05, fr)
    for a, b in zip(P, P[1:]):
        c, d = out(a), out(b)
        bar((*a, zs), (*b, zs), 0.10, fr)
        bar((*c, zt), (*d, zt), 0.16, fr)
        k = 0.885
        m1 = [a[i] + (c[i] - a[i]) * k for i in (0, 1)]
        m2 = [b[i] + (d[i] - b[i]) * k for i in (0, 1)]
        bar((*m1, zs + (zt - zs) * k), (*m2, zs + (zt - zs) * k), 0.05, fr)
        L = math.dist(a, b)
        an = math.atan2(b[1] - a[1], b[0] - a[0])
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        wl.add((mx, my, 0.46), (L, 0.10, 0.92), an)
        n = max(2, round(L / 0.9))
        for i in range(n):
            t = (i + 0.5) / n
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            wd.add((x, y, 0.42), (L / n - 0.03, 0.14, 0.66), an)
        if L > 4:
            [
                fr.add((a[0] + (b[0] - a[0]) * t + 0, a[1] + LE * 0.5, (zs + zt) / 2), (0.0001, 0.0001, 0.0001))
                for t in (0.5,)
            ]
    # two mullions divide the wide front pane
    for x in (-1.95, 1.95):
        bar((x, 2.15, zs), (x * 1.02, 2.15 + LE, zt), 0.075, fr)
    fr.make('frames', MT['steel'], 0.008)
    wl.make('wall', MT['pan'], 0.006)
    wd.make('wallp', MT['panl'], 0.012)
    # ceiling with beams, ducts, strip lights
    mesh('ceil', [(-7, -6, 3.66), (7, -6, 3.66), (7, 3.2, 3.66), (-7, 3.2, 3.66)], [(3, 2, 1, 0)], MT['pan'])
    cb = Boxes()
    lt = Boxes()
    for x in np.arange(-6, 6.1, 1.2):
        cb.add((x, -1.4, 3.60), (0.09, 9, 0.12))
    for y in (-4.6, -3.0, -1.4, 0.2, 1.8):
        cb.add((0, y, 3.56), (14, 0.12, 0.20))
    for x in (-2.4, 2.4):
        lt.add((x, -2.2, 3.52), (0.10, 1.35, 0.02))
        lt.add((x, -0.6, 3.52), (0.10, 1.35, 0.02))
        lt.add((x, 1.0, 3.52), (0.10, 1.2, 0.02))
    cb.make('beams', MT['steel'], 0.01)
    lt.make('strips', glow('strip', (0.86, 0.97, 1), 7))
    cyl(0.15, 14, (0, 0.55, 3.34), MT['pan'], 'x', 28, 0.0)
    cyl(0.085, 14, (0, 0.22, 3.37), MT['org'], 'x', 24)
    [cyl(0.175, 0.05, (x, 0.55, 3.34), MT['steel'], 'x', 28, 0.006) for x in np.arange(-5, 5.1, 1.0)]
    [cyl(0.10, 0.04, (x, 0.22, 3.37), MT['steel'], 'x', 24, 0.004) for x in np.arange(-4.7, 5.1, 1.0)]
    decal('COOLANT RETURN 03', (-1.7, 0.130, 3.365), 0.075)
    decal('COOLANT RETURN 03', (2.5, 0.130, 3.365), 0.075)
    [decal(t, (x, -1.462, 3.56), 0.11, op=0.7) for t, x in (('BAY 03', -1.15), ('ENGINE 07  CONTROL', 1.0))]
    # floor, dark rubber with seams, catching the window light
    mesh(
        'floor',
        [(-7, -7, 0), (7, -7, 0), (7, 3.2, 0), (-7, 3.2, 0)],
        [(0, 1, 2, 3)],
        mat('rub', (0.055, 0.060, 0.063), 0.32, 0, 0.25, 7, 0.2, dist=0.004),
    )
    [bk.add((x, -2, 0.001), (0.012, 10, 0.004)) for x in np.arange(-6, 6.1, 0.75)]
    [bk.add((0, y, 0.001), (14, 0.012, 0.004)) for y in np.arange(-6, 3, 0.75)]

    # one console run along the glass: plinth, top, raised shelf, sloped key panel
    def run(x0, x1, y, rz=0, ox=0, oy=0):
        c, sn = math.cos(rz), math.sin(rz)
        f = lambda x, yy, z: (ox + x * c - yy * sn, oy + x * sn + yy * c, z)
        L = x1 - x0
        m = (x0 + x1) / 2
        wd.__init__()
        wd.add(f(m, y + 0.33, 0.36), (L, 0.52, 0.72), rz)
        wd.add(f(m, y + 0.10, 0.735), (L, 1.0, 0.045), rz)
        wd.add(f(m, y + 0.50, 0.86), (L, 0.30, 0.22), rz)
        wd.make('desk', MT['panl'], 0.010)
        og.__init__()
        og.add(f(m, y - 0.402, 0.735), (L, 0.012, 0.030), rz)
        og.make('edge', MT['org'], 0.002)
        st.__init__()
        st.add(f(m, y + 0.06, 0.10), (L - 0.1, 0.02, 0.16), rz)
        [
            st.add(f(x0 + k * L / round(L / 0.62), y + 0.065, 0.40), (0.012, 0.02, 0.60), rz)
            for k in range(round(L / 0.62) + 1)
        ]
        st.make('seams', MT['steel'])
        return f

    ht = Boxes()
    for i, x in enumerate((-1.86, -1.24, -0.62, 0, 0.62, 1.24)):
        decal(f'03-{"ABCDEF"[i]}', (x + 0.10, 0.672, 0.60), 0.040, col=(40, 44, 46), op=0.9)
        if i in (1, 4):
            [ht.add((x + 0.31, 0.672, 0.30 + k * 0.032), (0.34, 0.012, 0.012)) for k in range(9)]
    decal('CABLE  380 V', (0.31, 0.672, 0.46), 0.050, col=(190, 60, 20), op=0.95)
    decal('KEEP CLEAR', (0.31, 0.672, 0.40), 0.030, col=(40, 44, 46), op=0.9)
    decal('SIGNAL A / B', (-1.55, 0.672, 0.46), 0.036, col=(40, 44, 46), op=0.9)
    ht.make('vents', MT['blk'])
    DY = 0.62
    f0 = run(-3.0, 3.0, DY)
    fl = run(-1.55, 1.55, 0, 0.80, -3.95, -0.05)
    fr_ = run(-1.55, 1.55, 0, -0.80, 3.95, -0.05)
    K = Boxes()
    B = Boxes()
    LD = {c: Boxes() for c in 'grw'}
    for f, xs, rz in ((f0, (-2.35, -1.38, 1.38, 2.35), 0), (fl, (-0.72, 0.62), 0.80), (fr_, (-0.62, 0.72), -0.80)):
        y0 = DY if rz == 0 else 0
        for x in xs:
            keyboard(B, K, f(x, y0 - 0.20, 0.768), rz)
            B.add(f(x + 0.32, y0 - 0.20, 0.764), (0.055, 0.095, 0.02), rz)
            for r in range(5):
                for k in range(27):
                    if k % 9 == 8:
                        continue
                    p = f(x - 0.38 + k * 0.029, y0 + 0.345, 0.788 + r * 0.036)
                    q = R.random()
                    (
                        LD['g'] if q < 0.13 else LD['r'] if q < 0.17 else LD['w'] if q < 0.31 else B if q < 0.60 else K
                    ).add(p, (0.015, 0.014, 0.013) if q < 0.31 else (0.020, 0.022, 0.020), rz)
            for k in range(6):
                p = f(x - 0.30 + k * 0.12, y0 + 0.52, 0.985)
                K.add(p, (0.030, 0.030, 0.030), rz)
            g = f(x - 0.30, y0 + 0.12, 0.76)
            cyl(0.022, 0.03, (g[0], g[1], 0.775), MT['blk'], n=16)
            bar((g[0], g[1], 0.78), (g[0] + 0.05, g[1] - 0.16, 1.00), 0.010, B)
    B.make('kb', MT['blk'], 0.003)
    K.make('keys', mat('key', (0.13, 0.14, 0.15), 0.6))
    LD['g'].make('ledg', glow('lg', (0.12, 1, 0.50), 3.2))
    LD['r'].make('ledr', glow('lr', (1, 0.08, 0.04), 4))
    LD['w'].make('ledw', glow('lw', (1, 0.74, 0.42), 2.4))
    # on the desks: enamel mugs, a red telephone, folders, papers, a clipboard
    en = mat('enamel', (0.80, 0.80, 0.76), 0.18)
    rd = mat('red', (0.42, 0.018, 0.012), 0.35)
    pp = mat('paper', (0.72, 0.71, 0.66), 0.9)
    fo = mat('folder', (0.55, 0.16, 0.04), 0.7)
    fb = mat('folderb', (0.07, 0.16, 0.19), 0.7)

    def mug(x, y, z=0.758):
        revolve(
            [
                (0, 0),
                (0.040, 0),
                (0.041, 0.004),
                (0.041, 0.088),
                (0.043, 0.092),
                (0.038, 0.092),
                (0.037, 0.010),
                (0, 0.008),
            ],
            28,
            en,
            'mug',
            True,
            loc=(x, y, z),
        )
        revolve(
            [(0.0415, 0.070), (0.0420, 0.074), (0.0420, 0.081), (0.0415, 0.085)], 28, rd, 'mugr', True, loc=(x, y, z)
        )
        h = Soup()
        for k in range(9):
            a, b_ = -1.2 + 2.4 * k / 9, -1.2 + 2.4 * (k + 1) / 9
            h.cap(
                (x + 0.040 + 0.026 * math.cos(a), y, z + 0.046 + 0.028 * math.sin(a)),
                (x + 0.040 + 0.026 * math.cos(b_), y, z + 0.046 + 0.028 * math.sin(b_)),
                0.0045,
                0.0045,
                8,
            )
        mesh('handle', h.v, h.f, en, True)

    mug(-1.78, 0.42)
    mug(1.82, 0.38)
    mug(-0.80, 0.70)
    ph = Boxes()
    ph.add((-0.86, 0.50, 0.785), (0.17, 0.20, 0.05))
    ph.add((-0.86, 0.56, 0.820), (0.15, 0.08, 0.03))
    ph.make('phone', rd, 0.012)
    hs = Soup()
    hs.cap((-0.945, 0.50, 0.845), (-0.775, 0.50, 0.845), 0.016, 0.016, 10)
    hs.ell((-0.95, 0.50, 0.832), (0.026, 0.030, 0.018))
    hs.ell((-0.77, 0.50, 0.832), (0.026, 0.030, 0.018))
    mesh('handset', hs.v, hs.f, rd, True)
    kp = Boxes()
    [kp.add((-0.89 + k % 3 * 0.030, 0.44 + k // 3 * 0.022, 0.813), (0.018, 0.014, 0.008)) for k in range(9)]
    kp.make('pad', pp, 0.001)
    P1 = Boxes()
    P2 = Boxes()
    P3 = Boxes()
    for x, y, a in (
        (-0.55, 0.42, 0.12),
        (-0.52, 0.44, -0.06),
        (0.62, 0.45, 0.2),
        (0.86, 0.40, -0.15),
        (1.02, 0.55, 0.05),
        (-2.80, 0.40, 0.1),
    ):
        P1.add((x, y, 0.7605 + R.random() * 0.002), (0.21, 0.297, 0.0012), a)
    for x, y, a, k in ((0.92, 0.62, 0.05, 3), (-0.36, 0.66, -0.12, 2)):
        [
            (P2 if j % 2 else P3).add(
                (x + R.uniform(-0.008, 0.008), y, 0.762 + j * 0.012), (0.24, 0.32, 0.011), a + R.uniform(-0.05, 0.05)
            )
            for j in range(k)
        ]
    P1.make('papers', pp)
    P2.make('fold', fo, 0.002)
    P3.make('foldb', fb, 0.002)
    ln = Boxes()
    for x, y, a in ((-0.52, 0.44, -0.06), (0.62, 0.45, 0.2), (1.02, 0.55, 0.05)):
        [
            ln.add(
                (x - (-0.10 + k * 0.018) * math.sin(a), y + (-0.10 + k * 0.018) * math.cos(a), 0.7632),
                (0.16 if k % 4 else 0.09, 0.003, 0.0006),
                a,
            )
            for k in range(12)
        ]
    ln.make('lines', MT['steel'])
    # screens: the main one is square to the lens and kept clear
    screen(bd('main'), (0, 0.78, 1.37), 1.92, e=1.15, bez=0.035, dep=0.07, key='main')
    bk.add((0, 0.90, 0.90), (0.30, 0.10, 0.30))
    bk.add((0, 0.86, 0.80), (0.9, 0.34, 0.03))
    for x, im, rz in (
        (-2.62, 'A-net', 0.10),
        (-2.02, 'A-radar', 0.03),
        (-1.38, 'A-lift', 0.0),
        (1.38, 'A-engine', 0.0),
        (2.02, 'B-1', -0.03),
        (2.62, 'A-radar', -0.10),
    ):
        screen(bd(im), (x, 1.02, 1.185), 0.56, rz=rz, tilt=0.05, e=1.25)
    for sg, ims in ((-1, ('A-lift', 'A-net', 'C-0')), (1, ('C-0', 'B-2', 'A-net'))):
        for k, im in enumerate(ims):
            f = fl if sg < 0 else fr_
            p = f((k - 1) * 0.64, 0.42, 1.19)
            screen(bd(im), p, 0.58, rz=0.80 * -sg * -1 if sg < 0 else -0.80, tilt=0.05, e=1.25)
    # two larger ones hang from the ceiling
    for sg, im in ((-1, 'B-1'), (1, 'A-net')):
        screen(bd(im), (sg * 2.86, 1.0, 2.78), 1.34, rz=-sg * 0.30, tilt=-0.13, e=1.2, bez=0.03, dep=0.07)
        [bar((sg * 2.86 + d, 1.06, 3.10), (sg * 2.86 + d, 1.06, 3.62), 0.035, bk) for d in (-0.4, 0.4)]
    bk.make('blk', MT['blk'], 0.004)
    # view and light
    VE = 0.76
    pl = mat('view', (0, 0, 0), 1, spec=0)
    n = pl.node_tree.nodes
    t = n.new('ShaderNodeTexImage')
    t.image = image(os.path.abspath(OUT + '/view.png'))
    t.extension = 'MIRROR'
    pl.node_tree.links.new(t.outputs[0], n['Principled BSDF'].inputs['Emission Color'])
    n['Principled BSDF'].inputs['Emission Strength'].default_value = VE
    D = 14
    ww = D * 36 / 27 * 0.93 * 20.5 / 16.2
    hh = ww / 2.2
    hv = json.load(open(OUT + '/day-window.json', encoding='utf-8'))['b'][1]
    o = quad(
        [
            (-ww * 0.8, D - 4.25, CZ - hh * (1 - hv)),
            (ww * 0.8, D - 4.25, CZ - hh * (1 - hv)),
            (ww * 0.8, D - 4.25, CZ + hh * hv),
            (-ww * 0.8, D - 4.25, CZ + hh * hv),
        ],
        pl,
        'view',
    )
    o.visible_diffuse = False
    for i, c in enumerate(((-0.3, 0), (1.3, 0), (1.3, 1), (-0.3, 1))):
        o.data.uv_layers[0].data[i].uv = c
    for a, b in zip(P, P[1:]):
        c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        nn = Vector((c[0] * 0.55, c[1] + 1.2)).normalized()
        l = light(
            'AREA',
            (c[0] + nn[0] * 0.9, c[1] + nn[1] * 0.9, 2.6),
            (0.80, 0.95, 1),
            100 * math.dist(a, b) / 3,
            (c[0] - nn[0] * 2.2, c[1] - nn[1] * 2.2, 0.7),
            math.dist(a, b) * 0.72,
        )
        l.visible_camera = False
        l.visible_glossy = False
    light('SUN', (0, 0, 9), (1, 0.93, 0.80), 3.2, (-3.4, -6.8, 2.2), 0.012)
    light('AREA', (0, -4.9, 2.9), (1, 0.92, 0.82), 14, (0, 0, 1), 2.5).visible_camera = False
    # crew
    for x, k in (
        (-2.28, dict(m='jk', headset=True, turn=0.18, cap=True)),
        (-1.36, dict(m='jk2', headset=True, turn=-0.10, lean=0.10)),
        (2.30, dict(m='jk2', headset=True, turn=0.10, lean=0.12)),
        (1.40, dict(m='jk', cap=True, headset=True, turn=-0.22, lean=0.04)),
    ):
        people(seated(x, -0.12, rz=R.uniform(-0.05, 0.05), **k))
    people(
        standing(
            1.24,
            -2.05,
            rz=0.10,
            m='dk',
            cap='dk',
            arms='back',
            turn=0.16,
            sc=1.03,
            jk=dict(armband=True, small=True, text=DUTY),
        )
    )
else:
    world((0.05, 0.10, 0.14), 0.05)
    cam = Vector((0, -2.6, 3.05))
    camera(cam, cam + Vector((0, 10, 0)), 30)
    HW, HY, HZ = 15.5, 24.0, 9.6
    wall = mat('wall', (0.030, 0.036, 0.044), 0.55, 0, 0.12, 3, 0.2, dist=0.01)
    wl = Boxes()
    st = Boxes()
    fl = Boxes()
    lt = Boxes()
    l2 = Boxes()
    og = Boxes()
    wl.add((0, HY + 0.3, HZ / 2), (HW * 2.2, 0.5, HZ + 4))
    [wl.add((sx * (HW + 0.3), 10, HZ / 2 - 1), (0.5, 34, HZ + 4)) for sx in (-1, 1)]
    wl.add((0, 10, HZ + 0.4), (HW * 2.2, 34, 0.5))
    # main wall screens, centre one square to the lens
    SY = HY - 1.6
    screen(bd('main'), (0, SY, 4.75), 11.4, e=1.5, bez=0.16, dep=0.35, key='main')
    screen(bd('A-net'), (-11.15, SY - 1.55, 4.85), 8.6, rz=0.42, e=1.5, bez=0.12, dep=0.3)
    screen(bd('B-1'), (11.15, SY - 1.55, 4.85), 8.6, rz=-0.42, e=1.5, bez=0.12, dep=0.3)
    st.add((0, SY + 0.1, 1.15), (12.4, 0.5, 0.55))
    st.add((0, SY + 0.1, 8.45), (12.4, 0.6, 0.5))
    [st.add((x, SY + 0.35, 4.5), (0.5, 0.5, HZ)) for x in (-6.25, 6.25)]
    lt.add((0, SY - 0.20, 1.44), (11.6, 0.03, 0.035))
    lt.add((0, SY - 0.26, 8.18), (11.6, 0.03, 0.05))
    # stepped floor, rows of desks, centre aisle
    rows = [(1.2, 0.95), (3.9, 0.70), (6.6, 0.45), (9.3, 0.20), (12.0, -0.05), (14.7, -0.30)]
    fm = mat('flr', (0.030, 0.034, 0.040), 0.24, 0, 0.2, 4, 0.2, dist=0.004)
    mesh('fl0', [(-HW, -6, -0.32), (HW, -6, -0.32), (HW, HY, -0.32), (-HW, HY, -0.32)], [(0, 1, 2, 3)], fm)
    for y, z in rows:
        fl.add((0, y + 0.2, z - 1), (HW * 2, 2.7, 2))
        lt.add((-1.55, y + 1.56, z + 0.012), (0.9, 0.03, 0.02))
        lt.add((1.55, y + 1.56, z + 0.012), (0.9, 0.03, 0.02))
    fl.add((0, -3.2, 0.70), (HW * 2, 6.2, 1))
    fl.make('steps', fm, 0.02)
    B = Boxes()
    K = Boxes()
    dk = Boxes()
    FR = []
    r2 = random.Random(4)
    names = ['A-engine', 'A-lift', 'A-radar', 'A-net', 'B-1', 'B-2', 'C-0']
    fig = [
        bake(seated(0, 0, **k))
        for k in (
            dict(m='jk', cap=True, headset=True, lean=0.07, turn=0.1),
            dict(m='jk2', headset=True, lean=0.12, turn=-0.18),
            dict(m='dk', cap='dk', headset=True, lean=0.03, turn=0.25),
            dict(m='jk', headset=True, lean=0.15, turn=-0.05, reach=0.06),
        )
    ]
    stf = [
        bake(standing(0, 0, **k))
        for k in (
            dict(m='dk', cap='dk', arms='back'),
            dict(m='jk', cap=True, arms='board'),
            dict(m='jk2', arms='down', coat=True),
        )
    ]
    for ri, (y, z) in enumerate(rows):
        for sx in (-1, 1):
            n = 5
            x0, x1 = 1.35, 11.9
            dk.add((sx * (x0 + x1) / 2, y + 1.02, z + 0.74), (x1 - x0, 0.95, 0.05))
            dk.add((sx * (x0 + x1) / 2, y + 1.42, z + 0.45), (x1 - x0, 0.10, 0.95))
            dk.add((sx * (x0 + x1) / 2, y + 1.40, z + 0.98), (x1 - x0, 0.26, 0.10))
            og.add((sx * (x0 + x1) / 2, y + 0.542, z + 0.74), (x1 - x0, 0.012, 0.030))
            l2.add((sx * (x0 + x1) / 2, y + 1.475, z + 0.90), (x1 - x0, 0.012, 0.018))
            for k in range(n + 1):
                dk.add((sx * (x0 + (x1 - x0) * k / n), y + 1.0, z + 0.38), (0.06, 0.9, 0.72))
            for k in range(n):
                x = sx * (x0 + (x1 - x0) * (k + 0.5) / n)
                for d, rz in ((-0.56, 0.20), (0.0, 0), (0.56, -0.20)):
                    screen(
                        bd(r2.choice(names)),
                        (x + d, y + 1.22 + abs(d) * -0.10, z + 1.19),
                        0.54,
                        rz=rz,
                        tilt=0.06,
                        e=1.7,
                        bez=0.014,
                        dep=0.035,
                    )
                if ri < 4:
                    keyboard(B, K, (x, y + 0.78, z + 0.775))
                if r2.random() < 0.94:
                    q = (
                        x + r2.uniform(-0.12, 0.12),
                        y + 0.18 + r2.uniform(-0.05, 0.05),
                        z,
                        r2.uniform(-0.12, 0.12),
                        r2.uniform(0.96, 1.04),
                    )
                    o = put(r2.choice(fig), *q)
                    if ri == 0:
                        people(o)
    dk.make('desk', mat('hd', (0.10, 0.115, 0.13), 0.45, 0, 0.1, 8, 0.12, dist=0.003), 0.010)
    B.make('kb', MT['blk'], 0.002)
    K.make('keys', mat('key', (0.13, 0.14, 0.15), 0.6))
    og.make('edge', MT['org'], 0.002)
    for x, y, z, rz, k in (
        (-1.0, 6.1, 0.45, 0.05, 0),
        (0.35, 9.6, 0.20, -0.25, 1),
        (-0.25, 9.2, 0.20, 0.55, 2),
        (0.9, 14.9, -0.30, 0.2, 0),
        (6.7, 13.4, -0.05, 0.3, 1),
        (-8.2, 8.0, 0.45, -0.2, 2),
        (-6.1, 17.4, -0.32, 0.0, 0),
        (4.0, 17.2, -0.32, 0.3, 2),
        (4.7, 17.4, -0.32, -0.4, 1),
        (-4.2, 5.35, 0.70, -0.15, 1),
        (5.6, 8.05, 0.45, 0.3, 0),
        (8.8, 5.3, 0.70, 0.1, 2),
        (-9.6, 10.7, 0.20, 0.1, 0),
        (2.6, 10.75, 0.20, -0.3, 2),
        (-3.4, 13.45, -0.05, 0.2, 1),
        (9.6, 13.4, -0.05, 0, 0),
        (-1.9, 19.2, -0.32, 0.2, 1),
        (-7.0, 19.6, -0.32, -0.1, 0),
        (7.6, 19.4, -0.32, 0.2, 0),
        (8.4, 19.0, -0.32, -0.3, 2),
    ):
        put(stf[k], x, y, z, rz)
    people(
        standing(
            -1.02,
            1.02,
            0.95,
            0.04,
            m='dk',
            cap='dk',
            arms='back',
            sc=1.04,
            jk=dict(armband=True, small=True, text=DUTY),
        )
    )
    for sx in (-1, 1):
        for y in np.arange(-2, 24, 3.0):
            st.add((sx * (HW - 0.15), y, HZ / 2 - 0.5), (0.5, 0.55, HZ + 2))
            st.add((sx * (HW - 0.05), y + 1.5, HZ / 2), (0.2, 2.2, HZ - 3.2))
    # ceiling: deep ribs and long tubes running to the screen
    for y in np.arange(-4, 24, 2.0):
        st.add((0, y, HZ - 0.15), (HW * 2, 0.35, 0.9))
    for x in (-10.5, -6.3, -2.1, 2.1, 6.3, 10.5):
        lt.add((x, 10, HZ - 0.66), (0.10, 27, 0.05))
        st.add((x, 10, HZ - 0.60), (0.26, 27.4, 0.08))
    for x in (-8.4, 8.4):
        cyl(0.32, 30, (x, 9, HZ - 1.05), MT['steel'], 'y', 26)
    wl.make('walls', wall)
    st.make('steel', MT['steel'], 0.01)
    lt.make('tubes', glow('tube', (0.72, 0.93, 1), 4.2))
    l2.make('leds', glow('tube2', (0.25, 0.72, 0.80), 2.6))
    light('AREA', (0, SY - 1.2, 5), (0.60, 0.80, 1), 520, (0, 4, 1), 9).visible_camera = False
    light('AREA', (0, 6, HZ - 1.6), (0.62, 0.85, 1), 430, (0, 6.1, 0), 12).visible_camera = False
    light('AREA', (6, -5, 6), (1, 0.78, 0.55), 110, (0, 3, 1.2), 3).visible_camera = False
import json

bpy.context.view_layer.update()
json.dump({k: [project(p)[:2] for p in P_] for k, P_ in SCR.items()}, open(f'{OUT}/{ROOM}.json', 'w', encoding='utf-8'))
print(json.load(open(f'{OUT}/{ROOM}.json', encoding='utf-8')))
dc = s.camera.data
dc.dof.use_dof = True
dc.dof.focus_distance = 5.03 if ROOM == 'tower' else 21
dc.dof.aperture_fstop = 2.0 if ROOM == 'tower' else 1.5


def tree(o):
    return [o] + list(o.children_recursive)


F = set(q for o in FG for q in tree(o))
if LAYER == 'back':
    for o in F:
        o.visible_camera = False
elif LAYER == 'people':
    s.render.film_transparent = True
    for o in s.collection.all_objects:
        if o not in F:
            o.visible_camera = False
render()
