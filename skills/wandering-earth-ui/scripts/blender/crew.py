"""人：用胶囊体搭身体，体素融合再磨平，穿工装。镜头里的人都从背后看，脸不做。
上衣是一段着色器：拼色肩、反光条、背字、袖章都画在人自己的坐标里，所以换姿势不会错位。"""

from lib import *


class Soup:
    def __init__(s):
        s.v = []
        s.f = []

    def cap(s, p0, p1, r0, r1, n=14, sq=(1, 1)):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        L = d.length or 1e-6
        q = d.to_track_quat('Z', 'Y').to_matrix()
        rows = []
        for k in range(5):
            a = -math.pi / 2 + math.pi / 2 * k / 4
            rows.append((r0 * math.cos(a), r0 * math.sin(a)))
        for k in range(5):
            a = math.pi / 2 * k / 4
            rows.append((r1 * math.cos(a), L + r1 * math.sin(a)))
        o = len(s.v)
        for r, z in rows:
            for i in range(n):
                a = 2 * math.pi * i / n
                s.v.append(p0 + q @ Vector((max(r, 1e-4) * math.cos(a) * sq[0], max(r, 1e-4) * math.sin(a) * sq[1], z)))
        for j in range(len(rows) - 1):
            s.f += [
                (o + j * n + i, o + j * n + (i + 1) % n, o + (j + 1) * n + (i + 1) % n, o + (j + 1) * n + i)
                for i in range(n)
            ]
        s.f += [tuple(o + i for i in range(n))[::-1], tuple(o + (len(rows) - 1) * n + i for i in range(n))]

    def ell(s, c, r, n=18):
        o = len(s.v)
        m = 10
        for j in range(m + 1):
            t = math.pi * j / m
            for i in range(n):
                a = 2 * math.pi * i / n
                s.v.append(
                    Vector(
                        (
                            c[0] + r[0] * max(math.sin(t), 1e-3) * math.cos(a),
                            c[1] + r[1] * max(math.sin(t), 1e-3) * math.sin(a),
                            c[2] + r[2] * math.cos(t),
                        )
                    )
                )
        s.f += [
            (o + j * n + i, o + (j + 1) * n + i, o + (j + 1) * n + (i + 1) % n, o + j * n + (i + 1) % n)
            for j in range(m)
            for i in range(n)
        ] + [tuple(o + i for i in range(n))[::-1], tuple(o + m * n + i for i in range(n))]

    def make(s, m, root, vox=0.013, sm=5, fold=0):
        o = mesh('body', s.v, s.f, m, True)
        r = o.modifiers.new('r', 'REMESH')
        r.mode = 'VOXEL'
        r.voxel_size = vox
        r.use_smooth_shade = True
        q = o.modifiers.new('s', 'SMOOTH')
        q.factor = 0.6
        q.iterations = sm
        if fold:
            t = bpy.data.textures.get('folds') or bpy.data.textures.new('folds', 'CLOUDS')
            t.noise_scale = 0.10
            t.noise_depth = 3
            d = o.modifiers.new('d', 'DISPLACE')
            d.texture = t
            d.strength = fold
            d.mid_level = 0.5
            d.texture_coords = 'GLOBAL'
        o.parent = root
        return o


MT = {}


def mats():
    if MT:
        return
    MT['skin'] = mat('skin', (0.36, 0.22, 0.15), 0.55)
    MT['hair'] = mat('hair', (0.018, 0.015, 0.014), 0.5)
    MT['jk'] = mat('jk', (0.30, 0.32, 0.32), 0.85, 0, 0.4, 14, 0.10, dist=0.004)
    MT['jk2'] = mat('jk2', (0.44, 0.43, 0.39), 0.85, 0, 0.4, 14, 0.10, dist=0.004)
    MT['dk'] = mat('dkc', (0.045, 0.05, 0.06), 0.8, 0, 0.3, 14, 0.1, dist=0.004)
    MT['pt'] = mat('pt', (0.10, 0.11, 0.12), 0.85, 0, 0.3, 14, 0.1, dist=0.004)
    MT['sh'] = mat('shoe', (0.02, 0.02, 0.022), 0.45)
    MT['blk'] = mat('blkp', (0.02, 0.021, 0.023), 0.42)
    MT['cap'] = mat('cap', (0.36, 0.37, 0.35), 0.85, 0, 0.3, 30, 0.08, dist=0.002)
    MT['wh'] = mat('whp', (0.62, 0.64, 0.64), 0.5)


UNIFORM = tuple(os.environ.get('WE_UNIFORM', 'KUNLUN|ENGINE 07').split('|'))
DUTY = tuple(os.environ.get('WE_DUTY', 'JOINT CONTROL|DUTY OFFICER').split('|'))
JK = {
    'jk': ((0.150, 0.185, 0.205), (0.62, 0.155, 0.030), (0.70, 0.71, 0.68), 1),
    'jk2': ((0.40, 0.40, 0.365), (0.085, 0.165, 0.180), (0.72, 0.73, 0.70), 1),
    'dk': ((0.026, 0.032, 0.044), (0.040, 0.050, 0.066), (0.55, 0.56, 0.55), 0),
}


def back_text(lines):
    from PIL import Image, ImageDraw, ImageFont
    import hashlib

    p = os.path.join(TMP, 'we_bk_' + hashlib.md5('|'.join(lines).encode()).hexdigest()[:8] + '.png')
    im = Image.new('L', (720, 280), 0)
    d = ImageDraw.Draw(im)
    f = lambda z: ImageFont.truetype(ttf('raj-700'), z)
    z = 168
    while f(z).getlength(lines[0]) > 690:
        z -= 4
    d.text((360, 86), lines[0], font=f(z), fill=255, anchor='mm')
    if len(lines) > 1:
        d.text((360, 216), lines[1], font=f(84), fill=255, anchor='mm')
    im.save(p)
    return p


JK['suitO'] = ((0.44, 0.110, 0.020), (0.085, 0.095, 0.105), (0.74, 0.75, 0.72), 1)
JK['suitG'] = ((0.185, 0.195, 0.200), (0.46, 0.115, 0.020), (0.74, 0.75, 0.72), 1)


def jacket(root, kind, zn, text=None, armband=False, small=False, extra=()):
    """上衣"""
    text = text or UNIFORM
    base, yoke, band, refl = JK[kind]
    m = bpy.data.materials.new('jacket')
    m.use_nodes = True
    n = m.node_tree.nodes
    l = m.node_tree.links
    q = n['Principled BSDF']
    q.inputs['Roughness'].default_value = 0.86
    q.inputs['Specular IOR Level'].default_value = 0.25
    tc = n.new('ShaderNodeTexCoord')
    sp = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sp.inputs[0])
    X, Y, Z = sp.outputs

    def M(op, a, b=0.0):
        k = n.new('ShaderNodeMath')
        k.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                k.inputs[i].default_value = v
            else:
                l.new(v, k.inputs[i])
        return k.outputs[0]

    AND = lambda a, b: M('MULTIPLY', a, b)
    gt = lambda a, b: M('GREATER_THAN', a, b)
    lt = lambda a, b: M('LESS_THAN', a, b)
    ax = M('ABSOLUTE', X)
    v = M('ADD', Z, M('MULTIPLY', ax, 0.16))
    a = zn - 0.150

    def mix(c1, c2, f):
        k = n.new('ShaderNodeMix')
        k.data_type = 'RGBA'
        ins = [i for i in k.inputs if i.type == 'RGBA']
        for i, c in zip(ins, (c1, c2)):
            if isinstance(c, tuple):
                i.default_value = (*c, 1)
            else:
                l.new(c, i)
        l.new(f, k.inputs[0])
        return [o for o in k.outputs if o.type == 'RGBA'][0]

    c = mix(base, yoke, gt(v, a))
    c = mix(c, tuple(x * 0.25 for x in base), AND(gt(v, a - 0.006), lt(v, a + 0.002)))
    if refl:
        c = mix(c, band, AND(gt(Z, zn - 0.385), lt(Z, zn - 0.345)))
        c = mix(c, tuple(x * 0.35 for x in base), AND(gt(Z, zn - 0.3445), lt(Z, zn - 0.340)))
    c = mix(c, tuple(x * 0.45 for x in yoke), AND(lt(ax, 0.0022), lt(v, a))) if not refl else c
    for z0, z1 in extra:
        c = mix(c, band, AND(gt(Z, z0), lt(Z, z1)))
    t = n.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(back_text(text))
    t.image.colorspace_settings.name = 'Non-Color'
    t.extension = 'CLIP'
    cb = n.new('ShaderNodeCombineXYZ')
    w = 0.17 if small else 0.235
    h = w * 280 / 720
    zc = a - 0.085 if refl else a - 0.055
    l.new(M('ADD', M('DIVIDE', X, w), 0.5), cb.inputs[0])
    l.new(M('ADD', M('DIVIDE', M('SUBTRACT', Z, zc), h), 0.5), cb.inputs[1])
    l.new(cb.outputs[0], t.inputs['Vector'])
    c = mix(c, (0.74, 0.74, 0.70), AND(AND(t.outputs[0], lt(Y, 0.03)), 1.0))
    if armband:
        c = mix(c, (0.50, 0.020, 0.012), AND(lt(X, -0.168), AND(gt(Z, zn - 0.335), lt(Z, zn - 0.225))))
    t2 = n.new('ShaderNodeTexNoise')
    t2.inputs['Scale'].default_value = 9
    t2.inputs['Detail'].default_value = 6
    k = n.new('ShaderNodeMix')
    k.data_type = 'RGBA'
    k.blend_type = 'MULTIPLY'
    k.inputs[0].default_value = 0.55
    ins = [i for i in k.inputs if i.type == 'RGBA']
    l.new(c, ins[0])
    rr = n.new('ShaderNodeValToRGB')
    rr.color_ramp.elements[0].position = 0.3
    rr.color_ramp.elements[0].color = (0.62, 0.62, 0.62, 1)
    rr.color_ramp.elements[1].position = 0.7
    rr.color_ramp.elements[1].color = (1.1, 1.1, 1.1, 1)
    l.new(tc.outputs['Object'], t2.inputs['Vector'])
    l.new(t2.outputs[0], rr.inputs[0])
    l.new(rr.outputs[0], ins[1])
    l.new([o for o in k.outputs if o.type == 'RGBA'][0], q.inputs['Base Color'])
    b = n.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = 0.5
    b.inputs['Distance'].default_value = 0.004
    t3 = n.new('ShaderNodeTexNoise')
    t3.inputs['Scale'].default_value = 22
    t3.inputs['Detail'].default_value = 8
    l.new(tc.outputs['Object'], t3.inputs['Vector'])
    l.new(t3.outputs[0], b.inputs['Height'])
    l.new(b.outputs[0], q.inputs['Normal'])
    return m


def head(root, c, cap=False, headset=False, turn=0, tone=1.0):
    h = bpy.data.objects.new('H', None)
    bpy.context.scene.collection.objects.link(h)
    h.parent = root
    h.location = c
    h.rotation_euler = (0, 0, turn)
    s = Soup()
    s.ell((0, 0, 0.02), (0.076, 0.095, 0.108))
    s.ell((0, 0.035, -0.055), (0.058, 0.062, 0.062))
    s.cap((0, -0.012, -0.06), (0, -0.03, -0.20), 0.054, 0.062)
    s.ell((-0.079, 0.0, -0.005), (0.012, 0.022, 0.032))
    s.ell((0.079, 0.0, -0.005), (0.012, 0.022, 0.032))
    s.ell((0, 0.098, -0.012), (0.013, 0.018, 0.022))
    s.make(MT['skin'], h, 0.007, 3)
    s = Soup()
    s.ell((0, -0.014, 0.034), (0.083, 0.098, 0.106))
    s.ell((0, -0.042, -0.02), (0.074, 0.066, 0.076))
    o = s.make(MT['hair'], h, 0.006, 1)
    t = bpy.data.textures.get('hairt') or bpy.data.textures.new('hairt', 'CLOUDS')
    t.noise_scale = 0.018
    t.noise_depth = 2
    d = o.modifiers.new('d', 'DISPLACE')
    d.texture = t
    d.strength = 0.010
    d.mid_level = 0.5
    d.texture_coords = 'GLOBAL'
    if cap:
        s = Soup()
        s.ell((0, -0.004, 0.062), (0.092, 0.110, 0.082))
        s.cap((-0.05, 0.095, 0.052), (0.05, 0.095, 0.052), 0.022, 0.022, 12, (1, 0.35))
        s.cap((-0.035, 0.135, 0.045), (0.035, 0.135, 0.045), 0.026, 0.026, 12, (1, 0.25))
        s.make(MT[cap if isinstance(cap, str) else 'cap'], h, 0.007, 3)
        b = Soup()
        n = 40
        for k in range(n):
            a, a2 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            b.cap(
                (0.0925 * math.cos(a), -0.004 + 0.1105 * math.sin(a), 0.040),
                (0.0925 * math.cos(a2), -0.004 + 0.1105 * math.sin(a2), 0.040),
                0.0065,
                0.0065,
                8,
                (1, 1),
            )
        b.make(MT['blk'], h, 0.0045, 1)
        b = Soup()
        b.ell((0, -0.004, 0.145), (0.010, 0.010, 0.006))
        b.make(MT['blk'], h, 0.003, 0)
        b = Boxes()
        b.add((0, -0.1165, 0.040), (0.030, 0.012, 0.016))
        b.make('buckle', MT['wh'], 0.002).parent = h
    if headset:
        b = Soup()
        n = 22
        for k in range(n - 1):
            a, a2 = math.pi * k / (n - 1), math.pi * (k + 1) / (n - 1)
            b.cap(
                (0.098 * math.cos(a), -0.005, 0.022 + 0.120 * math.sin(a)),
                (0.098 * math.cos(a2), -0.005, 0.022 + 0.120 * math.sin(a2)),
                0.011,
                0.011,
                10,
            )
        b.make(MT['blk'], h, 0.0045, 1)
        for sx in (-1, 1):
            o = cyl(0.040, 0.030, (sx * 0.094, 0.0, -0.008), MT['blk'], 'x', 20, 0.008, 'cup')
            o.parent = h
        m = Soup()
        m.cap((-0.10, 0.02, -0.03), (-0.07, 0.10, -0.075), 0.004, 0.004, 8)
        m.make(MT['blk'], h, 0.004, 0)
    return h


def torso(root, P, m, coat=False, fold=0.014, jk={}):
    """P 是关节位置：肩、肘、腕、腰、胸、颈根、髋"""
    MJ = jacket(root, m, P['neck'][2], **jk)
    s = Soup()
    hp, wa, ch, nb = P['hip'], P['waist'], P['chest'], P['neck']
    s.ell(hp, (0.188, 0.138, 0.100))
    s.ell(wa, (0.186, 0.132, 0.17))
    s.ell(ch, (0.196, 0.134, 0.185))
    s.cap(wa, ch, 0.155, 0.158, 16, (1.16, 0.86))
    s.cap(hp, wa, 0.160, 0.155, 16, (1.16, 0.86))
    s.cap((nb[0], nb[1] - 0.012, nb[2] - 0.05), (nb[0], nb[1] - 0.006, nb[2] + 0.012), 0.078, 0.064)
    for i in (0, 1):
        sh, el, wr = P['sh'][i], P['el'][i], P['wr'][i]
        s.cap((nb[0] + (sh[0] - nb[0]) * 0.25, nb[1], nb[2] - 0.02), sh, 0.058, 0.068)
        s.cap(sh, el, 0.074, 0.064)
        s.cap(el, wr, 0.063, 0.052)
        s.cap(wr, Vector(wr) + (Vector(wr) - Vector(el)).normalized() * 0.010, 0.050, 0.048)
    if coat:
        s.cap(hp, (hp[0], hp[1] + 0.0, hp[2] - 0.34), 0.165, 0.205, 18, (1.08, 0.80))
    s.make(MJ, root, 0.011, 3, fold)
    if not coat:  # hem band
        b = Soup()
        up = (Vector(wa) - Vector(hp)).normalized()
        b.cap(Vector(hp) - up * 0.055, Vector(hp) - up * 0.020, 0.170, 0.172, 20, (1.13, 0.86))
        b.make(MJ, root, 0.010, 2)
    k = Soup()
    for i in (0, 1):
        el, wr = Vector(P['el'][i]), Vector(P['wr'][i])
        d = (wr - el).normalized()
        k.ell(wr + d * 0.075, (0.038, 0.040, 0.030))
        k.cap(wr + d * 0.10, wr + d * 0.155, 0.024, 0.016)
    k.make(MT['skin'], root, 0.009, 3)
    c = Soup()
    c.cap((nb[0], nb[1] - 0.01, nb[2] - 0.004), (nb[0], nb[1] - 0.004, nb[2] + 0.034), 0.069, 0.066)
    c.make(MJ, root, 0.010, 2)


def root_at(x, y, z, rz, sc=1):
    r = bpy.data.objects.new('P', None)
    bpy.context.scene.collection.objects.link(r)
    r.location = (x, y, z)
    r.rotation_euler = (0, 0, rz)
    r.scale = (sc,) * 3
    return r


def standing(x, y, z=0, rz=0, m='jk', cap=False, headset=False, turn=0, arms='down', coat=False, sc=1, jk={}):
    mats()
    r = root_at(x, y, z, rz, sc)
    A = {
        'down': ([(-0.235, -0.01, 1.14), (0.235, -0.01, 1.14)], [(-0.245, 0.06, 0.90), (0.245, 0.06, 0.90)]),
        'back': ([(-0.25, -0.09, 1.15), (0.25, -0.09, 1.15)], [(-0.09, -0.165, 0.98), (0.09, -0.17, 1.0)]),
        'desk': ([(-0.26, 0.12, 1.16), (0.26, 0.12, 1.16)], [(-0.22, 0.36, 1.02), (0.22, 0.36, 1.02)]),
        'point': ([(-0.235, -0.01, 1.14), (0.29, 0.17, 1.30)], [(-0.245, 0.06, 0.90), (0.30, 0.42, 1.38)]),
        'board': ([(-0.25, 0.03, 1.13), (0.25, 0.05, 1.13)], [(-0.10, 0.27, 1.08), (0.08, 0.25, 1.10)]),
    }[arms]
    torso(
        r,
        dict(
            hip=(0, 0, 0.95),
            waist=(0, 0.0, 1.10),
            chest=(0, 0.0, 1.31),
            neck=(0, 0.008, 1.51),
            sh=[(-0.188, 0, 1.43), (0.188, 0, 1.43)],
            el=A[0],
            wr=A[1],
        ),
        m,
        coat,
        jk=jk,
    )
    s = Soup()
    for i, sx in enumerate((-1, 1)):
        o = 0.05 * (1 if i else -1) * 0.8
        s.cap((sx * 0.088, 0, 0.93), (sx * 0.105, 0.02 + o * 0.4, 0.50), 0.095, 0.066)
        s.cap((sx * 0.105, 0.02 + o * 0.4, 0.50), (sx * 0.11, o, 0.10), 0.064, 0.050)
    s.make(MT['pt'], r, 0.012, 4, 0.012)
    s = Soup()
    for i, sx in enumerate((-1, 1)):
        o = 0.05 * (1 if i else -1) * 0.8
        s.cap((sx * 0.112, o - 0.03, 0.045), (sx * 0.122, o + 0.15, 0.04), 0.046, 0.040, 14, (1, 0.85))
    s.make(MT['sh'], r, 0.010, 2)
    head(r, (0, 0.018, 1.665), cap, headset, turn)
    return r


def seated(x, y, z=0, rz=0, m='jk', cap=False, headset=False, turn=0, lean=0.06, reach=0.0, sc=1, jk={}):
    mats()
    r = root_at(x, y, z, rz, sc)
    L = lean
    torso(
        r,
        dict(
            hip=(0, 0, 0.57),
            waist=(0, 0.01 + L * 0.3, 0.74),
            chest=(0, 0.03 + L * 0.8, 0.95),
            neck=(0, 0.045 + L * 1.3, 1.155),
            sh=[(-0.188, 0.03 + L, 1.07), (0.188, 0.03 + L, 1.07)],
            el=[(-0.255, 0.13 + L, 0.84), (0.255, 0.13 + L, 0.84)],
            wr=[(-0.17, 0.36 + L + reach, 0.81), (0.18, 0.38 + L + reach, 0.81)],
        ),
        m,
        jk=jk,
    )
    s = Soup()
    for sx in (-1, 1):
        s.cap((sx * 0.10, 0.03, 0.56), (sx * 0.14, 0.45, 0.56), 0.098, 0.070)
        s.cap((sx * 0.14, 0.45, 0.56), (sx * 0.15, 0.40, 0.12), 0.066, 0.050)
    s.make(MT['pt'], r, 0.013, 4, 0.01)
    s = Soup()
    for sx in (-1, 1):
        s.cap((sx * 0.15, 0.37, 0.05), (sx * 0.16, 0.55, 0.045), 0.046, 0.040)
    s.make(MT['sh'], r, 0.011, 2)
    head(r, (0, 0.065 + L * 1.45, 1.315), cap, headset, turn)
    b = Boxes()
    b.add((0, 0.12, 0.44), (0.50, 0.48, 0.075))
    b.add((0, -0.190, 0.775), (0.40, 0.045, 0.27))
    b.add((0, -0.185, 0.60), (0.07, 0.045, 0.30))
    b.add((0, 0.1, 0.26), (0.06, 0.06, 0.32))
    [
        b.add((0.17 * math.cos(a), 0.1 + 0.17 * math.sin(a), 0.07), (0.32, 0.05, 0.045), a)
        for a in (0, 1.257, 2.513, 3.770, 5.027)
    ]
    [b.add((sx * 0.29, 0.08, 0.67), (0.06, 0.28, 0.035)) for sx in (-1, 1)]
    [b.add((sx * 0.29, 0.04, 0.55), (0.035, 0.05, 0.22)) for sx in (-1, 1)]
    o = b.make('chair', MT['blk'], 0.030)
    o.parent = r
    return r


if __name__ == '__main__':
    import sys

    s = reset(1100, 620, 24, OUT + '/crew.exr')
    world((0.5, 0.55, 0.6), 0.10)
    mesh('fl', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], mat('f', (0.2, 0.2, 0.2), 0.5))
    bpy.context.scene
    seated(-1.5, 0, cap=True, headset=True, turn=0.25)
    seated(-0.6, 0, m='jk2', headset=True, turn=-0.2, lean=0.12)
    standing(0.35, 0, m='jk', cap=True, arms='back')
    standing(1.15, 0, m='jk2', coat=True, arms='board', turn=0.4)
    standing(1.9, 0, m='dk', arms='point', cap='dk', rz=-0.4)
    light('AREA', (0, 4, 2.4), (0.75, 0.88, 1), 260, (0, 0, 1.1), 4)
    light('AREA', (-3, -3, 3), (1, 0.85, 0.7), 40, (0, 0, 1), 2)
    camera((0.2, -4.6, 1.5), (0.2, 0, 0.95), 42)
    render()
