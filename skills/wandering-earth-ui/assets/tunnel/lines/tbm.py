import math
from wire_model import M


def tbm():
    """盾构机：刀盘、护盾、推进缸、管片、后面三节台车"""
    m = M()
    R = 4.6
    # 刀盘：盘、十二根辐条、滚刀座
    m.rev([(0, -9.6), (R - 0.5, -9.6), (R, -9.0), (R, -8.2), (0, -8.2)], 48, axis='x')
    for k in range(12):
        a = k * math.pi / 6
        c, s = math.cos(a), math.sin(a)
        for d in (-0.22, 0.22):
            m.line((-9.65, 0.5 * c - d * s, 0.5 * s + d * c), (-9.65, 4.1 * c - d * s, 4.1 * s + d * c))
        for r in (1.3, 2.1, 2.9, 3.7):
            m.box((-9.8, r * c, r * s), (0.3, 0.34, 0.34), 0)
    # 护盾和推进缸
    m.rev([(R, -7.9), (R, -1.6), (R - 0.15, -1.6), (R - 0.15, -7.9)], 48, axis='x')
    for x in (-6.4, -4.6, -2.8):
        m.rev([(R + 0.02, x), (R + 0.1, x), (R + 0.1, x + 0.18), (R + 0.02, x + 0.18)], 48, axis='x')
    for k in range(16):
        a = k * math.pi / 8
        y, z = 3.9 * math.cos(a), 3.9 * math.sin(a)
        m.rev([(0.2, -5), (0.2, -2.2)], 8, c=(0, y, z), axis='x')
        m.rev([(0.11, -2.2), (0.11, -0.4)], 8, c=(0, y, z), axis='x')
    # 管片：一环一环
    for i in range(9):
        x = -0.4 + i * 1.5
        m.rev([(4.3, x), (4.3, x + 1.44), (4.0, x + 1.44), (4.0, x)], 40, axis='x')
        for k in range(6):
            a = k * math.pi / 3 + i * 0.5
            m.line((x, 4.3 * math.cos(a), 4.3 * math.sin(a)), (x + 1.44, 4.3 * math.cos(a), 4.3 * math.sin(a)))
    # 台车、皮带、管线、栏杆
    for i in range(3):
        x = 2.4 + i * 4.2
        m.box((x, 0, -2.0), (3.6, 3.2, 0.3))
        m.box((x - 0.6, 0.7, -1.0), (1.8, 1.2, 1.6))
        m.box((x + 0.9, -0.8, -1.1), (1.2, 1.0, 1.4))
        for sx in (-1.4, 1.4):
            for sy in (-1.3, 1.3):
                m.rev([(0.32, -0.1), (0.32, 0.1)], 14, c=(x + sx, sy, -2.45), axis='y')
                m.line((x + sx, sy, -1.85), (x + sx, sy, 1.2))
        m.box((x, 0, 1.3), (3.9, 2.9, 0.14))
    m.box((3.8, 0, 2.0), (17, 0.9, 0.16))
    for k in range(34):
        m.line((-4.6 + k * 0.5, -0.45, 2.1), (-4.6 + k * 0.5, 0.45, 2.1))
    for y in (-1.9, 1.9):
        m.line((-1, y, -0.6), (13, y, -0.6))
        m.line((-1, y, -0.9), (13, y, -0.9))
    return m
