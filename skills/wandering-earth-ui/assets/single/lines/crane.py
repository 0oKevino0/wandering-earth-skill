import math
from wire_model import M


def crane():
    """塔吊：基座、标准节、回转、平衡臂、起重臂、小车、吊着一块预制件"""
    m = M()
    m.box((0, 0, 1.2), (16, 16, 2.4))
    m.box((0, 0, 4), (6, 6, 3.2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.box((sx * 6.4, sy * 6.4, 3.1), (2.2, 2.2, 1.4))
            m.line((sx * 6.4, sy * 6.4, 3.8), (sx * 1.6, sy * 1.6, 12))
    H = 62
    w = 1.6
    c = [(-w, -w), (w, -w), (w, w), (-w, w)]
    for x, y in c:
        m.box((x, y, H / 2 + 5), (0.42, 0.42, H))
    for k in range(16):
        z = 6 + k * 3.9
        for i in range(4):
            a, b = c[i], c[(i + 1) % 4]
            m.line((*a, z), (*b, z))
            m.line((*a, z), (*b, z + 3.9))
            m.line((*b, z), (*a, z + 3.9))
    for k in range(4):
        m.box((0, 0, 20 + k * 14), (5.2, 5.2, 0.3))
        [m.line((x * 1.62, y * 1.62, 20 + k * 14), (x * 1.62, y * 1.62, 21.4 + k * 14)) for x, y in c]
    m.rev([(2.6, -0.5), (2.9, -0.5), (2.9, 0.6), (2.6, 0.6)], 28, (0, 0, H + 5.6))
    m.box((0, 0, H + 7.4), (4.6, 4.4, 2.6))
    m.box((2.9, 2.6, H + 7.2), (3.0, 2.4, 3.0))
    m.box((2.9, 3.85, H + 7.4), (2.4, 0.12, 1.6))
    z = H + 9
    J = 58
    for y in (-1.2, 1.2):
        m.line((2, y, z), (J, y, z))
        m.line((2, y, z + 0.35), (J, y, z + 0.35))
    m.line((2, 0, z + 2.6), (J - 3, 0, z + 2.2))
    for k in range(28):
        x = 2 + k * 2
        m.line((x, -1.2, z), (x + 1, 0, z + 2.5))
        m.line((x + 1, 0, z + 2.5), (x + 2, -1.2, z))
        m.line((x, 1.2, z), (x + 1, 0, z + 2.5))
        m.line((x + 1, 0, z + 2.5), (x + 2, 1.2, z))
        m.line((x, -1.2, z), (x, 1.2, z))
        m.line((x, -1.2, z), (x + 2, 1.2, z))
    m.box((-11, 0, z + 0.4), (20, 2.6, 0.7))
    m.box((-18.5, 0, z - 1.6), (4.4, 3.2, 4.4))
    m.box((-9, 0, z + 1.9), (4, 2.2, 2.2))
    [m.line((-20 + k * 2, s * 1.3, z + 0.8), (-20 + k * 2, s * 1.3, z + 2)) for k in range(10) for s in (-1, 1)]
    [m.line((-20, s * 1.3, z + 2), (-2, s * 1.3, z + 2)) for s in (-1, 1)]
    m.prism([(-1.6, 0), (1.6, 0), (0.5, 11), (-0.5, 11)], 1.2, lambda p, t: (p[0], t, z + p[1]))
    top = z + 11
    for x in (20, 38, 54):
        m.line((0, 0, top), (x, 0, z + 2.4))
    for s in (-1, 1):
        m.line((0, 0, top), (-18, s, z + 0.8))
    X = 40
    m.box((X, 0, z - 0.7), (3.4, 2.8, 0.7))
    hook = 24
    for o in (-0.5, 0.5):
        m.line((X + o, -0.4, z - 1), (X + o * 0.5, -0.4, hook + 3))
        m.line((X + o, 0.4, z - 1), (X + o * 0.5, 0.4, hook + 3))
    m.box((X, 0, hook + 2.4), (1.5, 1.1, 1.5))
    L = 9
    for x in (-L, L):
        for y in (-2.6, 2.6):
            m.line((X, 0, hook + 1.6), (X + x * 0.8, y, hook - 6))
    m.box((X, 0, hook - 9), (2 * L, 6.4, 6))
    [m.box((X - L + 1.6 + k * 2.65, s * 3.3, hook - 9), (0.5, 0.3, 5)) for k in range(7) for s in (-1, 1)]
    m.box((X, 0, hook - 5.8), (2 * L - 2, 4.6, 0.5))
    return m
