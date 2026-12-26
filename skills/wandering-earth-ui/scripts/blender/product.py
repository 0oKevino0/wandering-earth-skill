#!/usr/bin/env python3
"""给要打印的东西出图：上漆、做旧、通电之后是什么样。吃 ../print/wekit.py 写出来的文件夹（model.json 加 parts/*.stl）。
  python product.py lamp --view lit  -o lit.jpg            # 暗桌面，灯亮着
  python product.py lamp --view day  -o day.jpg            # 白天，看漆面和做旧
  python product.py lamp --view clay -o clay.jpg           # 全灰，只看体块。第一步就该看这张
  python product.py lamp --view parts -o parts.jpg         # 拆开
  python product.py lamp --view steps -o steps.jpg         # 灰模、拆件、上漆、点亮，四格一张
机位：--az 左右转多少度（0 是正面，正数往右）  --el 抬高多少度  --lens 焦距  --fit 占画面多少；或者直接给 --cam x y z --look x y z（毫米）
其他：--size 1600 1000  --draft 小样，先看构图  --wear 0 到 1.5 旧的程度  --screen 图.png 背后摆一块屏  --city 远处一排灯  --tools 桌上摆铅笔和钢尺（比大小用）  --exposure 亮度
灯照流明算，不照好看算：model.json 里写多少流明就有多亮，所以这张图能看出光到底够不够。
两核 CPU：1500 × 1000 的一张大约 3 到 4 分钟，--draft 一分钟以内。需要 pip install bpy numpy opencv-python-headless OpenEXR"""

import argparse, json, math, os, random, subprocess, sys, tempfile

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错
P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
P.add_argument('model')
P.add_argument('--view', default='day', choices=['clay', 'parts', 'day', 'lit', 'steps'])
P.add_argument('-o', '--out', default='product.jpg')
P.add_argument('--az', type=float, default=16)
P.add_argument('--el', type=float, default=10)
P.add_argument('--lens', type=float, default=70)
P.add_argument('--fit', type=float, default=0.86)
P.add_argument('--cam', type=float, nargs=3)
P.add_argument('--look', type=float, nargs=3)
P.add_argument('--fstop', type=float, default=0)
P.add_argument('--size', type=int, nargs=2)
P.add_argument('--samples', type=int)
P.add_argument('--draft', action='store_true')
P.add_argument('--wear', type=float, default=1)
P.add_argument('--screen')
P.add_argument('--city', action='store_true')
P.add_argument('--tools', action='store_true')
P.add_argument('--exposure', type=float)
P.add_argument('--clay', help='四格图第一格用哪个文件夹（只有大体块的那个模型），默认用同一个')
a = P.parse_args()
import numpy as np


def grade(src, dst, E, day):
    """EXR 变成照片：高光轻轻溢出、暗部偏冷、细颗粒"""
    import cv2, OpenEXR

    f = OpenEXR.File(src)
    c = next(ch.pixels[..., :3].astype('f4') for q in f.parts for ch in q.channels.values() if ch.pixels.ndim == 3)
    c = np.clip(np.nan_to_num(c), 0, 200)
    H, W = c.shape[:2]
    U = W / 1000
    s = cv2.resize(c, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hi = np.clip(s - 0.7, 0, 5)
    b = sum(
        cv2.GaussianBlur(hi, (0, 0), max(0.3, k * U / 4)) * w for k, w in ((3.5, 0.20), (13, 0.12), (50, 0.085))
    ) * (0.25 if day else 1)
    x = (c + cv2.resize(b.astype('f4'), (W, H))) * E * 0.85
    x = np.clip((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0, 1) ** (1 / 2.2)
    l = x.mean(2, keepdims=True)
    x = l + (x - l) * (0.92 if day else 0.96)
    x = np.clip(x + (x - 0.5) * 0.12 * (1 - np.abs(2 * x - 1)), 0, 1)
    x = x + (1 - x) * np.array([0.006, 0.013, 0.018])
    yy, xx = np.mgrid[0:H, 0:W].astype('f4')
    x *= (1 - (0.18 if day else 0.34) * np.clip((xx / W - 0.5) ** 2 * 2.4 + (yy / H - 0.5) ** 2 * 1.5, 0, 1))[..., None]
    x = np.clip(x + np.random.RandomState(1).normal(0, 0.0085, (H, W, 1)), 0, 1)
    ok, buf = cv2.imencode(
        os.path.splitext(dst)[1] or '.jpg', (x[..., ::-1] * 255).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, 92]
    )
    buf.tofile(dst)
    print('存好', dst, f'{W} × {H}')


if a.view == 'steps':
    import cv2

    W, H = a.size or (640, 900)
    T = tempfile.mkdtemp()
    me = [sys.executable, os.path.abspath(__file__)]
    keep = (
        ['--az', a.az, '--el', a.el, '--lens', a.lens, '--fit', a.fit, '--wear', a.wear]
        + (['--draft'] if a.draft else [])
        + (['--samples', a.samples] if a.samples else [])
    )
    for v in ('clay', 'parts', 'day', 'lit'):
        r = subprocess.run(
            [
                str(x)
                for x in me
                + [a.clay if v == 'clay' and a.clay else a.model, '--view', v, '-o', f'{T}/{v}.png', '--size', W, H]
                + keep
            ],
            capture_output=True,
            encoding='utf-8',
            errors='replace',
        )
        print(v, '好了' if os.path.exists(f'{T}/{v}.png') else r.stdout[-800:] + r.stderr[-1500:], flush=True)
    I = [cv2.imdecode(np.fromfile(f'{T}/{v}.png', 'u1'), 1) for v in ('clay', 'parts', 'day', 'lit')]
    h = I[0].shape[0]
    bar = np.full((h, 6, 3), 12, 'u1')
    g = np.hstack([x for i in I for x in (i, bar)][:-1])
    cv2.imencode('.jpg', g, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tofile(a.out)
    print('存好', a.out)
    sys.exit()

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

W, H = a.size or (1600, 1000)
SPP = a.samples or (120 if a.view == 'lit' else 72)
if a.draft:
    k = min(1, 800 / max(W, H))
    W, H = int(W * k), int(H * k)
    SPP = min(SPP, 24)
S = 0.001
LIT = a.view == 'lit'
D = json.load(open(a.model + '/model.json', encoding='utf-8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene  # 毫米建模，渲染时缩成米，景深才对


def srgb(h):
    h = h.lstrip('#')
    v = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in v)


class N:
    """写着色节点的短手"""

    def __init__(s, name, bare=False):
        s.m = bpy.data.materials.new(name)
        s.m.use_nodes = True
        s.t = s.m.node_tree
        s.b = s.t.nodes['Principled BSDF']
        s.out = s.t.nodes['Material Output']
        bare and s.t.nodes.remove(s.b)

    def put(s, v, i):
        s.t.links.new(v, i) if hasattr(v, 'is_output') else setattr(i, 'default_value', v)

    def n(s, k, ins={}, **kw):
        x = s.t.nodes.new('ShaderNode' + k)
        [setattr(x, q, v) for q, v in kw.items()]
        [s.put(v, x.inputs[q]) for q, v in ins.items()]
        return x

    def math(s, op, *v):
        x = s.n('Math', operation=op)
        [s.put(q, x.inputs[i]) for i, q in enumerate(v)]
        return x.outputs[0]

    def mix(s, f, p, q):
        x = s.n('Mix', data_type='RGBA')
        x.clamp_result = False
        [s.put(v if hasattr(v, 'is_output') or i == 0 else (*v, 1), x.inputs[i]) for i, v in ((0, f), (6, p), (7, q))]
        return x.outputs[2]

    def ramp(s, f, *pts):
        x = s.n('ValToRGB')
        s.put(f, x.inputs[0])
        e = x.color_ramp.elements
        for i, (p, v) in enumerate(pts):
            q = e[i] if i < len(e) else e.new(p)
            q.position = p
            q.color = (v, v, v, 1)
        return x.outputs[0]

    def surf(s, x):
        s.put(x.outputs[0], s.out.inputs['Surface'])
        return s.m


def paint(name, base, layer='Z', dirt=0.75, streak=0.35, edge=0.5, chip=0, rough=0.62, pitch=0.2):
    """打印件上的哑光漆：整体深浅不匀，缝里一层黑水，棱上干扫发白，从上往下的水痕，几处掉漆，很淡的层纹"""
    s = N(name)
    base = srgb(base)
    w = a.wear
    dirt *= w
    streak *= w * (0.18 if D.get('kind') == '设备' else 1)
    edge *= min(w, 1.3)
    chip *= w
    co = s.n('TexCoord').outputs['Object']
    geo = s.n('NewGeometry')
    up = s.n('VectorTransform', vector_type='POINT', convert_from='OBJECT', convert_to='WORLD', ins={0: co}).outputs[0]
    wco = s.n('VectorMath', operation='SCALE', ins={0: up, 'Scale': 1 / S}).outputs[0]
    n1 = s.n('TexNoise', ins={'Vector': wco, 'Scale': 0.045, 'Detail': 5}).outputs[0]
    n2 = s.n('TexNoise', ins={'Vector': wco, 'Scale': 0.9, 'Detail': 4}).outputs[0]
    col = s.mix(s.ramp(n1, (0.3, 0), (0.7, 1)), tuple(c * 0.8 for c in base), tuple(min(1, c * 1.12) for c in base))
    ao = s.n('AmbientOcclusion', samples=5, ins={'Distance': 4 * S}).outputs['AO']
    ao2 = s.n('AmbientOcclusion', samples=4, ins={'Distance': 14 * S}).outputs['AO']
    g = s.math('MULTIPLY', s.math('MULTIPLY', s.math('SUBTRACT', 1, ao), dirt), s.ramp(n2, (0.25, 0.55), (0.75, 1)))
    g2 = s.math('MULTIPLY', s.math('SUBTRACT', 1, ao2), dirt * 0.55)
    col = s.mix(s.math('MINIMUM', g2, 0.7), col, tuple(p * q for p, q in zip(base, (0.52, 0.50, 0.47))))
    col = s.mix(s.math('MINIMUM', s.math('MULTIPLY', g, 1.35), 0.92), col, (0.030, 0.027, 0.024))
    q = s.n('SeparateXYZ', ins={0: wco}).outputs
    vec = s.n('CombineXYZ', ins={0: q[0], 1: q[1], 2: s.math('MULTIPLY', q[2], 0.07)}).outputs[0]
    st = s.n('TexNoise', ins={'Vector': vec, 'Scale': 0.75, 'Detail': 3}).outputs[0]
    nz = s.n('SeparateXYZ', ins={0: geo.outputs['Normal']}).outputs[2]
    col = s.mix(
        s.math(
            'MULTIPLY',
            s.math('MULTIPLY', s.ramp(st, (0.52, 0), (0.72, 1)), s.math('SUBTRACT', 1, s.math('ABSOLUTE', nz))),
            streak,
        ),
        col,
        tuple(p * q for p, q in zip(base, (0.34, 0.30, 0.26))),
    )
    bv = s.n('Bevel', samples=4, ins={'Radius': 0.55 * S}).outputs[0]
    dt = s.n('VectorMath', operation='DOT_PRODUCT', ins={0: bv, 1: geo.outputs['Normal']}).outputs['Value']
    ed = s.math(
        'MULTIPLY',
        s.math('MULTIPLY', s.ramp(s.math('SUBTRACT', 1, dt), (0.01, 0), (0.16, 1)), s.math('GREATER_THAN', ao, 0.72)),
        s.ramp(n2, (0.35, 0.15), (0.65, 1)),
    )
    col = s.mix(s.math('MULTIPLY', ed, edge), col, tuple(min(1, c * 1.5 + 0.04) for c in base))
    if chip:
        cn = s.n('TexNoise', ins={'Vector': wco, 'Scale': 1.6, 'Detail': 6}).outputs[0]
        col = s.mix(
            s.math('MULTIPLY', s.math('MULTIPLY', ed, s.math('GREATER_THAN', cn, 0.56)), chip),
            col,
            (0.045, 0.042, 0.04),
        )
    s.put(col, s.b.inputs['Base Color'])
    s.put(s.ramp(n2, (0.2, rough - 0.1), (0.8, rough + 0.12)), s.b.inputs['Roughness'])
    s.b.inputs['Specular IOR Level'].default_value = 0.35
    z = s.n('SeparateXYZ', ins={0: co}).outputs['XYZ'.index(layer)]
    wv = s.math(
        'ADD',
        s.math('MULTIPLY', s.math('SINE', s.math('MULTIPLY', z, 2 * math.pi / pitch)), 0.012),
        s.math('MULTIPLY', n2, 0.05),
    )
    s.put(s.n('Bump', ins={'Strength': 0.55, 'Distance': S, 'Height': wv}).outputs[0], s.b.inputs['Normal'])
    return s.m


def plain(name, c, rough=0.5, metal=0, e=0):
    s = N(name)
    [
        s.put(v, s.b.inputs[k])
        for k, v in (
            ('Base Color', (*srgb(c), 1)),
            ('Roughness', rough),
            ('Metallic', metal),
            ('Emission Color', (*srgb(c), 1)),
            ('Emission Strength', e),
        )
    ]
    return s.m


def through(name, c, t, gloss=False):
    """薄片：一部分光穿过去，一部分漫反射回来。磨砂胶带 .68，白卡纸 .4，单层白 PETG .52"""
    s = N(name, True)
    p = [s.n(k, ins={'Color': (*c, 1)}) for k in ('BsdfDiffuse', 'BsdfTranslucent')]
    m = s.n('MixShader', ins={0: t})
    [s.put(q.outputs[0], m.inputs[i + 1]) for i, q in enumerate(p)]
    if gloss:
        g = s.n('BsdfGlossy', ins={'Color': (1, 1, 1, 1), 'Roughness': 0.42})
        z = s.n('SeparateXYZ', ins={0: s.n('TexCoord').outputs['Object']}).outputs[2]
        bp = s.n(
            'Bump',
            ins={
                'Strength': 0.35,
                'Distance': S,
                'Height': s.math('MULTIPLY', s.math('SINE', s.math('MULTIPLY', z, 5 * math.pi)), 0.02),
            },
        ).outputs[0]
        [s.put(bp, q.inputs['Normal']) for q in p + [g]]
        k = s.n('MixShader', ins={0: s.n('Fresnel', ins={'IOR': 1.35}).outputs[0]})
        s.put(m.outputs[0], k.inputs[1])
        s.put(g.outputs[0], k.inputs[2])
        m = k
    return s.surf(m)


def emit(name, c, e):
    s = N(name, True)
    return s.surf(s.n('Emission', ins={'Color': (*c, 1), 'Strength': e}))


COLOR = {
    'light': ('#cfd2d0', dict(dirt=0.95, streak=0.62, chip=0.7)),
    'mid': ('#959b9b', dict(dirt=1.05, streak=0.72, chip=0.5)),
    'dark': ('#3b4144', dict(dirt=0.7, streak=0.3)),
    'orange': ('#c65a1e', dict(dirt=0.6, edge=0.35, streak=0.3, chip=0.6)),
    'cream': ('#d8d3c4', dict(dirt=0.7, edge=0.3, streak=0.4, chip=0.4)),
    'ink': ('#15181a', dict(dirt=0.3, edge=0.35, streak=0.15)),
}
FLAT = {
    'steel': ('#a5aaac', 0.28, 1),
    'red': ('#c21d14', 0.35, 0),
    'strip': ('#e8e2c0', 0.5, 0),
    'bulb': ('#e8d9b8', 0.4, 0),
    'rubber': ('#111214', 0.8, 0),
    'glow': ('#eef2f4', 0.4, 0),
    'paper': ('#f4f4f0', 0.8, 0),
    'white': ('#eceeee', 0.7, 0),
}
FRESH = {
    'light': '#e4e6e5',
    'mid': '#c9cdcd',
    'dark': '#4b5256',
    'orange': '#d9682a',
    'cream': '#e2dccb',
    'ink': '#1d2124',
}
C = {}


def mat(p, layer='Z'):
    k = (p, layer) if p in COLOR or p[0] == '#' else (p,)
    if k in C:
        return C[k]
    if a.view == 'clay':
        m = plain('clay', '#b9bdbd', 0.8)
    elif p == 'glow':
        m = through('glow', (0.90, 0.945, 1.0), 0.52, True)
    elif p == 'tape':
        m = through('tape', (0.95, 0.96, 0.96), 0.68)
    elif p == 'card':
        m = through('card', (0.93, 0.93, 0.92), 0.4)
    elif a.view == 'parts' and (p in FRESH or p[0] == '#'):
        m = plain(p, FRESH.get(p, p), 0.5)
    elif p in COLOR or p[0] == '#':
        m = paint(p, *[COLOR[p][0]] if p in COLOR else [p], layer=layer, **(COLOR[p][1] if p in COLOR else {}))
    else:
        c, r, me = FLAT.get(p, ('#8d9294', 0.6, 0))
        m = plain(p, c, r, me, 1.2 if p == 'red' and LIT else 0)
    C[k] = m
    return m


def mesh(name, v, f, m, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.validate()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    me.materials.append(m)
    smooth and me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o


def lathe(prof, m, n=96):
    return mesh(
        'lathe',
        [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for r, z in prof for k in range(n)],
        [
            (i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)
            for i in range(len(prof) - 1)
            for k in range(n)
        ],
        m,
        True,
    )


def box(x0, x1, y0, y1, z0, z1, m, bev=0):
    o = mesh(
        'box',
        [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)],
        [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)],
        m,
    )
    if bev:
        b = o.modifiers.new('b', 'BEVEL')
        b.width = bev
        b.segments = 2
    return o


def light(loc, target, col, e, size):
    l = bpy.data.lights.new('l', 'AREA')
    l.energy = e
    l.color = col
    l.size = l.size_y = size
    o = bpy.data.objects.new('l', l)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def world(c, e):
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    b = w.node_tree.nodes['Background']
    b.inputs[0].default_value = (*c, 1)
    b.inputs[1].default_value = e


# ---------------------------------------------------------------- 把零件摆好
EX = a.view == 'parts'
objs = []
low = 0
for p in D['parts']:
    if a.view == 'clay' and not p['printed']:
        continue
    if p.get('skin'):
        o = lathe(p['skin'], mat(p['paint']))
    else:
        bpy.ops.wm.stl_import(filepath=f"{a.model}/parts/{p['name']}.stl")
        o = bpy.context.object
        o.data.materials.clear()
        o.data.materials.append(mat(p['paint'], p.get('layer', 'Z')))
    glow = p.get('glow')
    if glow and LIT:  # 流明 → 辐射亮度：L = Φ / (π·面积)，再除以 555 换成渲染器的单位
        col = (0.62, 0.82, 1.0) if glow['tone'] == 'cold' else (1, 0.50, 0.155)
        area = sum(f.area for f in o.data.polygons) * len(p['at']) * S * S
        lum = 0.2126 * col[0] + 0.7152 * col[1] + 0.0722 * col[2]
        o.data.materials.clear()
        o.data.materials.append(emit('led', col, glow['lm'] / (math.pi * area) / 555 / lum))
    for i, (x, y, z, r) in enumerate(p['at']):
        q = o if i == 0 else bpy.data.objects.new(p['name'], o.data)
        i and sc.collection.objects.link(q)
        q.matrix_world = (
            Matrix.Translation(p['explode'] if EX else (0, 0, 0))
            @ Matrix.Translation((x, y, z))
            @ Matrix.Rotation(math.radians(r), 4, 'Z')
            @ Matrix.Translation((p['burst'] if EX else 0, 0, 0))
        )
        objs.append((p, q))
if a.view in ('day', 'lit'):
    for s in D['sheets']:
        v = [c for q in s['quads'] for c in q]
        mesh(s['name'], v, [tuple(range(i * 4, i * 4 + 4)) for i in range(len(s['quads']))], mat(s['paint']))
    V = []
    F = []  # 看不见外面的面不上漆：里面留白，光才反得出来
    for p, q in objs:
        if p['printed'] and not p.get('skin'):
            n = len(V)
            V += [q.matrix_world @ v.co for v in q.data.vertices]
            F += [tuple(n + i for i in f.vertices) for f in q.data.polygons]
    tree = BVHTree.FromPolygons(V, F)
    rnd = random.Random(3)
    dirs = [Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() for _ in range(18)]
    for p, q in objs:
        if q.data.users > 1 and q is not next(o for x, o in objs if x is p):
            continue
        if p.get('inside') and p['printed']:
            q.data.materials.append(mat('white'))
            R = q.matrix_world.to_3x3()
            for f in q.data.polygons:
                n = (R @ f.normal).normalized()
                c = q.matrix_world @ f.center + n * 0.02
                free = sum(tree.ray_cast(c, (d if d.dot(n) > 0 else -d))[0] is None for d in dirs)
                f.material_index = 1 if free <= 2 else 0
        for pt, (x0, x1, y0, y1, z0, z1), deg in p.get('spots') or []:  # 单独点色的几块
            k = len(q.data.materials)
            q.data.materials.append(mat(pt, p.get('layer', 'Z')))
            R = Matrix.Rotation(-math.radians(deg), 4, 'Z')
            for f in q.data.polygons:
                c = R @ f.center
                f.material_index = (
                    k
                    if x0 - 0.06 < c.x < x1 + 0.06 and y0 - 0.06 < c.y < y1 + 0.06 and z0 - 0.06 < c.z < z1 + 0.06
                    else f.material_index
                )
bpy.context.view_layer.update()
pts = np.array([q.matrix_world @ Vector(c) for p, q in objs for c in q.bound_box])
lo, hi = pts.min(0), pts.max(0)
mid = (lo + hi) / 2
big = float(np.linalg.norm(hi - lo))
k = big / 300
floor = float(lo[2]) - (0 if EX else 2.4)
# ---------------------------------------------------------------- 周围：同一套布光按物体大小放缩
if LIT:
    s = N('desk')
    co = s.n('TexCoord').outputs['Object']
    n = s.n('TexNoise', ins={'Vector': co, 'Scale': 0.02 / k, 'Detail': 8}).outputs[0]
    s.put(
        s.mix(
            s.ramp(n, (0.3, 0), (0.7, 1)),
            tuple(c * 0.7 for c in srgb('#15181a')),
            tuple(c * 1.5 for c in srgb('#15181a')),
        ),
        s.b.inputs['Base Color'],
    )
    s.put(s.ramp(n, (0.3, 0.36), (0.75, 0.46)), s.b.inputs['Roughness'])
    box(-3000 * k, 3000 * k, -1500 * k, 420 * k, floor - 30, floor, s.m, 2)
    world((0.05, 0.10, 0.16), 0.2)
    light((-620 * k, 150 * k, 430 * k), mid, (0.50, 0.72, 1.0), 8.5e6 * k * k, 420 * k)
    light(
        (540 * k, -330 * k, 240 * k), mid, (1.0, 0.66, 0.40), 8.0e5 * k * k, 150 * k
    )  # 左后一片冷的窗光，右边远处一盏暖灯：看得出轮廓就够，主角是它自己的光
else:
    box(-9000 * k, 9000 * k, -4500 * k, 9000 * k, floor - 10, floor, plain('floor', '#8d9294', 0.75))
    box(-9000 * k, 9000 * k, 900 * k + hi[1], 910 * k + hi[1], floor, 9000 * k, plain('wall', '#9aa0a2', 0.9))
    world((0.70, 0.78, 0.86), 0.55)
    light((-620 * k, -520 * k, 820 * k), mid, (1, 0.97, 0.93), 3.0e7 * k * k, 320 * k)
    light((760 * k, -100 * k, 520 * k), mid, (0.72, 0.86, 1), 6.5e6 * k * k, 600 * k)
rnd = random.Random(5)
if a.city and LIT:
    M = [
        emit('c%d' % i, c, rnd.uniform(2, 7))
        for i, c in enumerate(((1, 0.60, 0.26), (1, 0.70, 0.40), (1, 0.52, 0.20), (0.6, 0.82, 1), (1, 0.16, 0.08)))
    ]
    for i in range(150):
        bpy.ops.mesh.primitive_uv_sphere_add(
            radius=rnd.uniform(3, 7) * k,
            location=(
                rnd.uniform(-1200, 2300) * k,
                rnd.uniform(2300, 2900) * k,
                floor + (-10 + 520 * abs(rnd.gauss(0, 0.4)) * rnd.random() ** 1.4) * k,
            ),
            segments=10,
            ring_count=6,
        )
        bpy.context.object.data.materials.append(rnd.choices(M, (8, 8, 5, 3, 1))[0])
if a.screen and LIT:
    w, h = 620, 620 * 9 / 16
    m = Matrix.Translation((-430 * k, 520 * k, floor + 122)) @ Matrix.Rotation(math.radians(14), 4, 'Z')
    s = N('scr', True)
    t = s.n('TexImage')
    t.image = bpy.data.images.load(os.path.abspath(a.screen))
    s.surf(s.n('Emission', ins={'Color': t.outputs[0], 'Strength': 0.9}))
    o = mesh('screen', [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [(0, 1, 2, 3)], s.m)
    uv = o.data.uv_layers.new()
    [setattr(uv.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    o.matrix_world = m
    b = plain('bezel', '#0c0d0e', 0.45)
    for q in (
        (-w / 2 - 14, w / 2 + 14, 3, 26, -14, h + 14),
        (-30, 30, 14, 40, -122, 40),
        (-130, 130, -60, 110, -122, -114),
    ):
        box(*q, b, 3).matrix_world = m
if a.tools:
    m = (
        Matrix.Translation((hi[0] + 40, mid[1] - 20, floor + 3.7))
        @ Matrix.Rotation(math.radians(-28), 4, 'Z')
        @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    )
    mesh(
        'pencil',
        [(3.6 * math.cos(i * math.pi / 3), 3.6 * math.sin(i * math.pi / 3), z) for z in (0, 157) for i in range(6)],
        [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [tuple(range(5, -1, -1))],
        plain('pencil', '#c8551c', 0.4),
    ).matrix_world = m
    lathe([(3.55, 157), (1, 172)], plain('wood', '#c79a63', 0.7), 24).matrix_world = m
    lathe([(1, 172), (0, 175)], plain('lead', '#26282a', 0.4), 16).matrix_world = m
    m = Matrix.Translation((lo[0] - 130, lo[1] + 4, floor)) @ Matrix.Rotation(math.radians(-9), 4, 'Z')
    box(0, 200, -13, 13, 0, 0.8, plain('rule', '#b8bcbe', 0.3, 1), 0.1).matrix_world = m
    V = [
        (i + d, y, 0.83)
        for i in range(1, 200)
        for h in [8 if i % 10 == 0 else 6 if i % 5 == 0 else 4]
        for d, y in ((-0.09, 13 - h), (0.09, 13 - h), (0.09, 12.6), (-0.09, 12.6))
    ]
    mesh(
        'marks', V, [tuple(range(i * 4, i * 4 + 4)) for i in range(199)], plain('ink2', '#0e0f10', 0.6)
    ).matrix_world = m
# ---------------------------------------------------------------- 机位：要么直接给，要么转个角度自动取景
cd = bpy.data.cameras.new('c')
co = bpy.data.objects.new('c', cd)
sc.collection.objects.link(co)
sc.camera = co
cd.lens = a.lens
cd.sensor_width = 36
cd.sensor_fit = 'HORIZONTAL'
if a.cam:
    loc = Vector(a.cam)
    tg = Vector(a.look or mid)
else:
    az, el = math.radians(a.az), math.radians(a.el)
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    R = np.array((-d).to_track_quat('-Z', 'Y').to_matrix())
    tx = 18 / a.lens * a.fit
    ty = tx * H / W
    Q = (pts - mid) @ R
    dist = max((np.abs(Q[:, 0]) / tx + Q[:, 2]).max(), (np.abs(Q[:, 1]) / ty + Q[:, 2]).max())
    c = np.zeros(2)
    for _ in range(6):
        u = (Q[:, :2] - c) / (dist - Q[:, 2])[:, None]
        c += (u.max(0) + u.min(0)) / 2 * dist
        u = (Q[:, :2] - c) / (dist - Q[:, 2])[:, None]
        dist *= max(np.abs(u[:, 0]).max() / tx, np.abs(u[:, 1]).max() / ty)
    tg = Vector(mid + R[:, 0] * c[0] + R[:, 1] * c[1])
    loc = tg + d * float(dist)
co.location = loc
co.rotation_euler = (tg - loc).to_track_quat('-Z', 'Y').to_euler()
f = a.fstop or (0 if a.view in ('clay', 'parts') else 8)
if f:
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = f
    cd.dof.aperture_blades = 7
    cd.dof.focus_distance = max(
        (tg - loc).length * 0.5, (tg - loc).length - 0.42 * float(min(hi[0] - lo[0], hi[1] - lo[1]))
    )  # 焦点对在朝镜头的那一面，不是中轴
bpy.context.view_layer.update()
for o in list(sc.objects):
    m = o.matrix_world.copy()
    if o.type == 'CAMERA':
        o.location = m.translation * S
        cd.clip_start = 0.001
        cd.clip_end = 200
        cd.dof.focus_distance *= S
    elif o.type == 'LIGHT':
        o.location = m.translation * S
        o.data.energy *= S * S
        o.data.size *= S
        o.data.size_y *= S
    else:
        o.matrix_world = Matrix.Scale(S, 4) @ m
sc.render.engine = 'CYCLES'
c = sc.cycles
c.samples = SPP
c.use_denoising = True
c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = c.diffuse_bounces = 28 if LIT else 6
c.transmission_bounces = 16
c.glossy_bounces = 3
c.caustics_reflective = c.caustics_refractive = False
c.sample_clamp_indirect = 6
c.use_adaptive_sampling = True
c.adaptive_threshold = 0.03  # 反弹次数要多：窗户的光全靠在白房间里来回弹
sc.render.resolution_x = W
sc.render.resolution_y = H
sc.view_settings.view_transform = 'Raw'
sc.render.image_settings.file_format = 'OPEN_EXR'
sc.render.image_settings.color_depth = '16'
T = tempfile.mkdtemp()
sc.render.filepath = T + '/r.exr'
bpy.ops.render.render(write_still=True)
print(end='', flush=True)
grade(T + '/r.exr', a.out, a.exposure or (1.45 if LIT else 0.70), not LIT)
