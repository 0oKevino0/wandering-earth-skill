"""太空：card 月球背面点着推进器、远处是地球；end 亮着几千台发动机的地球；globe / moon 屏幕里用的小球。python space.py <哪张> <宽> <采样>
贴图放在 WE_TEX 文件夹（默认 tex/）：earth-blue-marble.jpg、earth-night.jpg、earth-topology.png、earth-water.png，先跑一次 textures.py 就都齐了。
"""

import sys
from lib import *

mode = sys.argv[1]
W = int(sys.argv[2])
SPP = int(sys.argv[3])
asp = {'globe': 1, 'moon': 1, 'card': 2.2, 'end': 2.2}[mode]
s = reset(W, round(W / asp), SPP, f'{OUT}/{mode}.exr')
world((0, 0, 0), 0)
s.cycles.use_adaptive_sampling = False if mode in ('globe', 'moon') else True
if mode in ('globe', 'moon'):
    s.render.film_transparent = True


def img(n, f, raw=False):
    t = n.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(os.path.abspath(os.path.join(TEX, f)))
    t.extension = 'REPEAT'
    if raw:
        t.image.colorspace_settings.name = 'Non-Color'
    return t


def ball(r, name, seg=512):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r)
    o = bpy.context.object
    o.name = name
    bpy.ops.object.shade_smooth()
    return o


def M(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']


def ramp(n, l, src, a, ca, b, cb):
    r = n.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position = a
    r.color_ramp.elements[0].color = (*ca, 1)
    r.color_ramp.elements[1].position = b
    r.color_ramp.elements[1].color = (*cb, 1)
    l.new(src, r.inputs[0])
    return r


def earth(R, cloud=1.0, ice=0.0, lights=0.0, bump=0.02):
    o = ball(R, 'earth')
    m, n, l, p = M('earth')
    b = img(n, 'earth-blue-marble.jpg')
    t = img(n, 'earth-topology.png', True)
    w = img(n, 'earth-water.png', True)
    hs = n.new('ShaderNodeHueSaturation')
    hs.inputs['Saturation'].default_value = 0.82
    hs.inputs['Value'].default_value = 1.25
    l.new(b.outputs[0], hs.inputs['Color'])
    base = hs.outputs[0]
    if ice:
        mx = n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.inputs[0].default_value = ice
        l.new(base, mx.inputs[6])
        mx.inputs[7].default_value = (0.50, 0.56, 0.64, 1)
        base = mx.outputs[2]
    l.new(base, p.inputs['Base Color'])
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.8
    bp.inputs['Distance'].default_value = bump * R
    l.new(t.outputs[0], bp.inputs['Height'])
    l.new(bp.outputs[0], p.inputs['Normal'])
    q = n.new('ShaderNodeMapRange')
    q.inputs[3].default_value = 0.85
    q.inputs[4].default_value = 0.48
    l.new(w.outputs[0], q.inputs[0])
    l.new(q.outputs[0], p.inputs['Roughness'])
    p.inputs['Specular IOR Level'].default_value = 0.18
    if lights:
        nt = img(n, 'earth-night.jpg')
        l.new(nt.outputs[0], p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = lights
    o.data.materials.append(m)
    if cloud:
        c = ball(R * 1.006, 'cloud')
        m, n, l, p = M('cloud')
        g = n.new('ShaderNodeTexCoord')
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1 / R * 2.1, 1 / R * 2.1, 1 / R * 3.4)
        l.new(g.outputs['Object'], mp.inputs[0])
        t1 = n.new('ShaderNodeTexNoise')
        t1.inputs['Scale'].default_value = 1.25
        t1.inputs['Detail'].default_value = 14
        t1.inputs['Roughness'].default_value = 0.62
        t1.inputs['Distortion'].default_value = 1.1
        l.new(mp.outputs[0], t1.inputs['Vector'])
        t2 = n.new('ShaderNodeTexNoise')
        t2.inputs['Scale'].default_value = 0.55
        t2.inputs['Detail'].default_value = 4
        l.new(mp.outputs[0], t2.inputs['Vector'])
        mu = n.new('ShaderNodeMath')
        mu.operation = 'MULTIPLY_ADD'
        l.new(t2.outputs[0], mu.inputs[0])
        mu.inputs[1].default_value = 0.55
        l.new(t1.outputs[0], mu.inputs[2])
        r = ramp(n, l, mu.outputs[0], 0.80, (0, 0, 0), 1.02, (cloud,) * 3)
        p.inputs['Base Color'].default_value = (0.86, 0.88, 0.90, 1)
        p.inputs['Roughness'].default_value = 0.9
        l.new(r.outputs[0], p.inputs['Alpha'])
        bp = n.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = 0.6
        bp.inputs['Distance'].default_value = 0.02 * R
        l.new(mu.outputs[0], bp.inputs['Height'])
        l.new(bp.outputs[0], p.inputs['Normal'])
        c.data.materials.append(m)
        c.parent = o
    return o


def atmo(R, col=(0.30, 0.55, 1.0), st=1.6, th=0.035):
    # thin shell that only shows at a grazing angle on the lit side
    a = ball(R * (1 + th), 'atmo', 256)
    m = bpy.data.materials.new('atmo')
    m.use_nodes = True
    n = m.node_tree.nodes
    l = m.node_tree.links
    n.clear()
    out = n.new('ShaderNodeOutputMaterial')
    lw = n.new('ShaderNodeLayerWeight')
    lw.inputs[0].default_value = 0.5
    r = n.new('ShaderNodeValToRGB')
    e = r.color_ramp.elements
    e[0].position = 0
    e[0].color = (0, 0, 0, 1)
    e[1].position = 1
    e[1].color = (0, 0, 0, 1)
    q = r.color_ramp.elements.new(0.735)
    q.color = (1, 1, 1, 1)
    q = r.color_ramp.elements.new(0.52)
    q.color = (0.035, 0.035, 0.035, 1)
    q = r.color_ramp.elements.new(0.80)
    q.color = (0.35, 0.35, 0.35, 1)
    l.new(lw.outputs[1], r.inputs[0])
    tr = n.new('ShaderNodeBsdfTransparent')
    d = n.new('ShaderNodeBsdfDiffuse')
    d.inputs[0].default_value = (*col, 1)
    mx = n.new('ShaderNodeMixShader')
    l.new(r.outputs[0], mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1])
    l.new(d.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs[0])
    a.data.materials.append(m)
    return a


def moon(R):
    o = ball(R, 'moon', 768)
    m, n, l, p = M('moon')
    a = img(n, 'moon_a.jpg')
    h = img(n, 'moon_h.png', True)
    l.new(a.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 1
    p.inputs['Specular IOR Level'].default_value = 0.05
    b = n.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = 1.0
    b.inputs['Distance'].default_value = 0.075 * R
    l.new(h.outputs[0], b.inputs['Height'])
    l.new(b.outputs[0], p.inputs['Normal'])
    o.data.materials.append(m)
    return o


def turn(o, lon, lat, cam_dir):
    """rotate the ball so that lon/lat (degrees) faces cam_dir"""
    from mathutils import Matrix

    lo, la = math.radians(lon), math.radians(lat)
    v = Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)))
    d = Vector(cam_dir).normalized()
    up = Vector((0, 0, 1))

    def basis(f):
        e = up.cross(f).normalized()
        return Matrix((f, e, f.cross(e))).transposed()

    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = (basis(d) @ basis(v).transposed()).to_quaternion()


def sun(d, e, col=(1, 0.96, 0.90)):
    light('SUN', (0, 0, 0), col, e, None, 0.006).rotation_euler = (
        Vector(d).to_track_quat('Z', 'Y').to_euler()
    )  # d: direction toward the sun


# blender's sphere UV starts at -X: longitude 0 sits at u=.5 -> +X after a half turn, checked by eye
if mode == 'globe':
    o = earth(10, 0.75, bump=0.03)
    turn(o, 98, 24, (0, -1, 0.12))
    camera((0, -60, 7.2), (0, 0, 0), 100)
    s.camera.data.type = 'ORTHO'
    s.camera.data.ortho_scale = 20.9
    atmo(10, st=1)
    sun((0.75, -1, 0.55), 4.6)
if mode == 'moon':
    o = moon(10)
    turn(o, 0, 6, (0, -1, 0))
    camera((0, -60, 0), (0, 0, 0), 100)
    s.camera.data.type = 'ORTHO'
    s.camera.data.ortho_scale = 20.4
    sun((0.9, -1, 0.5), 4.4)
if mode == 'card':
    mo = moon(10)
    mo.location = (0, 0, 0)
    cam = Vector((-9.5, -22, 5.2))
    turn(mo, -14, -4, cam)
    e = earth(4.6, 0.8, bump=0.02)
    e.location = (-27, 60, 21)
    turn(e, 105, 22, cam - e.location)
    a = atmo(4.6)
    a.location = e.location
    camera(cam, (-6.2, 0, 4.0), 30)
    sun((1.0, -0.30, 0.42), 6.2)
    light('SUN', (0, 0, 0), (0.45, 0.62, 1), 0.03, None, 0.3).rotation_euler = (
        Vector((-0.5, -1, 0.4)).to_track_quat('Z', 'Y').to_euler()
    )
    # three thrusters burning on the night side
    cd = (cam).normalized()
    rt = Vector((0, 0, 1)).cross(cd).normalized()
    up = cd.cross(rt)
    seg = [(9.95, 0.016), (10.35, 0.020), (10.9, 0.015), (11.6, 0.011), (12.5, 0.008), (13.7, 0.005), (15.4, 0.002)]
    ms = [
        mat('pb%d' % j, (0, 0, 0), 1, emit=c, es=e)
        for j, (c, e) in enumerate(
            (
                ((0.62, 0.82, 1), 60),
                ((0.46, 0.74, 1), 30),
                ((0.34, 0.64, 1), 14),
                ((0.26, 0.54, 1), 6),
                ((0.20, 0.46, 1), 2.6),
                ((0.16, 0.40, 1), 0.9),
            )
        )
    ]
    for ang, tilt in ((2.62, 0.10), (2.34, 0.03), (2.08, 0.12)):
        d = (rt * math.cos(ang) + up * math.sin(ang) + cd * tilt).normalized()
        u = d.orthogonal().normalized()
        w = d.cross(u)
        for j in range(6):
            PV = []
            for h, rr in (seg[j], seg[j + 1]):
                for k in range(8):
                    a_ = k * math.pi / 4
                    PV.append(d * h + (u * math.cos(a_) + w * math.sin(a_)) * rr)
            mesh('plume', PV, [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)], ms[j])
        light('POINT', d * 10.30, (0.35, 0.62, 1), 190, None, 0.05)
    st = []
    rs = np.random.RandomState(3)
    V = []
    F = []
    for k in range(1500):
        d = Vector((rs.uniform(-1.1, 0.9), 1, rs.uniform(-0.62, 0.75))).normalized()
        c = cam + d * 900
        u = d.orthogonal().normalized()
        w = d.cross(u)
        r = 0.16 * rs.rand() ** 3 + 0.10
        n0 = len(V)
        V += [c + u * r, c + w * r, c - u * r, c - w * r]
        F.append((n0, n0 + 1, n0 + 2, n0 + 3))
    mesh('stars', V, F, mat('stars', (0, 0, 0), 1, emit=(0.85, 0.9, 1), es=1.6))
if mode == 'end':
    import cv2

    o = earth(10, 0.85, ice=0.10, lights=0.0, bump=0.03)
    cam = Vector((6.2, -25.5, 7.4))
    turn(o, 104, 33, cam)
    at = atmo(10, st=1.2, th=0.03)
    c_ = camera(cam, (0, 0, 0.3), 25)
    c_.data.shift_x = 0.31
    bpy.context.view_layer.update()
    Q = o.rotation_quaternion.to_matrix()
    water = imr(os.path.join(TEX, 'earth-water.png'), 0)
    wh, ww = water.shape
    rs = np.random.RandomState(5)
    V = []
    F = []
    HV = []
    HF = []
    cnt = 0
    N = 15000
    i = np.arange(N) + 0.5
    ph = np.arccos(1 - 2 * i / N)
    th = np.pi * (1 + 5**0.5) * i
    D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) + rs.normal(0, 0.004, (N, 3))
    D /= np.linalg.norm(D, axis=1)[:, None]
    den = fbm(D[:, 0] * 4 + 5, D[:, 2] * 4 + D[:, 1] * 3 + 5, 4, 8)
    for d, q in zip(D, den):
        lat = math.asin(d[2])
        lon = math.atan2(d[1], d[0])
        u_ = (lon / (2 * math.pi) + 0.5) % 1
        v_ = 0.5 - lat / math.pi
        if water[min(wh - 1, int(v_ * wh)), min(ww - 1, int(u_ * ww))] > 90 or lat > 1.25 or lat < -0.95 or q < 0.40:
            continue
        d = Q @ Vector(d)
        L = rs.uniform(0.10, 0.30) * (1.6 if rs.rand() < 0.1 else 1)
        r = 0.0046
        u = d.orthogonal().normalized()
        w = d.cross(u)
        n0 = len(V)
        a0 = d * 9.98
        a1 = d * (10 + L)
        for k in range(5):
            a = k * 2 * math.pi / 5
            V.append(a0 + (u * math.cos(a) + w * math.sin(a)) * r)
        for k in range(5):
            a = k * 2 * math.pi / 5
            V.append(a1 + (u * math.cos(a) + w * math.sin(a)) * r * 0.12)
        F += [(n0 + k, n0 + (k + 1) % 5, n0 + 5 + (k + 1) % 5, n0 + 5 + k) for k in range(5)]
        n1 = len(HV)
        for k in range(6):
            a = k * math.pi / 3
            HV.append(d * 10.09 + (u * math.cos(a) + w * math.sin(a)) * 0.020)
        HF.append(tuple(n1 + k for k in range(6)))
        cnt += 1
    mesh('pl', V, F, mat('core', (0, 0, 0), 1, emit=(0.40, 0.70, 1), es=9))
    mesh('gl', HV, HF, mat('halo', (0, 0, 0), 1, emit=(0.30, 0.60, 1), es=9))
    print('engines', cnt)
    sun((1, 0.80, 0.40), 3.4, (0.95, 0.97, 1))
render()
