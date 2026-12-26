"""MULE, the robot of Room 214: four wheels, a three-stage lift, and a gripper that stacks crates.
Units are centimetres and z is up. The lift stands on x = 0, y = 0, so the model turns around it."""

import math
from wire_model import M

UP = 26  # how far the top stage is out, in cm; the middle one goes half as far. 26 puts the crate at 92, 84 puts it at 150


def base(m):
    for s in (-1, 1):  # two channels a side, the wheels run between them
        m.paint('dark')
        for y in (14, 23.4):
            m.box((0, s * y, 11), (56, 1.4, 7.6))
            for k in range(13):
                m.box((-26.4 + k * 4.4, s * (y + 0.8), 11), (2, 0.3, 3.4))
        for x in (-19, 19):
            m.paint('dark')
            m.rev([(0, -3.2), (6.6, -3.2), (8.2, -2.4), (8.2, 2.4), (6.6, 3.2), (0, 3.2)], 24, (x, s * 18.7, 8.2), 'y')
            m.paint('orange')
            m.rev([(0, -4), (2.8, -4), (2.8, 4), (0, 4)], 12, (x, s * 18.7, 8.2), 'y')
            for k in range(12):  # slanted rollers round the rim
                a, b = k * math.pi / 6, k * math.pi / 6 + 0.34
                m.line(
                    (x + 8.3 * math.cos(a), s * 16.2, 8.2 + 8.3 * math.sin(a)),
                    (x + 8.3 * math.cos(b), s * 21.2, 8.2 + 8.3 * math.sin(b)),
                )
        m.paint('white')
        m.box((0, s * 18.7, 15.2), (16, 8, 1))
        m.box((0, s * 18.7, 18), (12, 6, 4.6))  # motor controllers
    m.paint('steel')
    for x in (-26, -9, 9, 26):
        m.box((x, 0, 11), (3.2, 26.6, 6.4))
    m.box((0, 0, 15.2), (50, 26.6, 0.9))
    m.paint('orange')
    for x in (-29.6, 29.6):
        m.box((x, 0, 12.4), (3.4, 50, 6.8))  # bumpers


def cell(m, x=-17, z=20.4):
    m.paint('dark')
    m.box((x, 0, z), (11, 18, 9.4))
    m.box((x, 0, z + 5), (9, 15, 1))
    m.paint('orange')
    m.box((x, 0, z + 0.2), (11.6, 3.6, 10.4))
    m.paint('white')
    for s in (-1, 1):
        m.box((x, s * 5.4, z + 6.2), (2.6, 2.6, 1.8))


def brain(m, x=-17, z=29.6):
    for s in (-1, 1):
        m.paint('white')
        m.box((x, s * 6, z), (9, 8, 4.4))
        m.paint('dark')
        for k in range(4):
            m.box((x - 3.2 + k * 2.2, s * 10.1, z), (1.3, 0.5, 1.8))
        for k in range(4):
            m.line((x + 4.5, s * (3.4 + k * 1.6), z), (x + 12, s * (5 + k * 1.8), z - 7))


def masts(m):
    m.paint('steel')
    m.box((-23, 10, 42), (1.8, 1.8, 54))
    m.box((-23, -10, 34), (1.2, 1.2, 38))
    for k in range(6):
        m.line((-23, 10, 22 + k * 8), (-20, 10, 26 + k * 8))
    m.paint('orange')
    m.rev([(0, 0), (2.4, 0), (2.4, 3.6), (0, 4.6)], 12, (-23, -10, 53))  # signal light


def eye(m):
    m.paint('dark')
    m.box((-21.6, 10, 71), (6, 13, 5))
    m.paint('white')
    m.box((-21.6, 10, 74), (6.6, 13.6, 1))
    for s in (-1, 1):
        m.rev([(0, 0), (1.9, 0), (1.9, 1.6), (0, 1.6)], 14, (-18.6, 10 + s * 3.6, 71), 'x')


def lift(m, up=UP):
    m.paint('steel')
    for s in (-1, 1):
        m.box((-1.4, s * 12.6, 48), (1.2, 3.6, 66))
        m.box((1.4, s * 14, 48), (4.4, 0.9, 66))  # outer rail, an angle
        for k in range(15):
            m.line((-1.4, s * 11, 18 + k * 4.4), (-1.4, s * 14.2, 20.2 + k * 4.4))
        m.box((-12, s * 12.6, 27), (24, 1.6, 1.6))
        m.line((-20, s * 12.6, 16), (-1.4, s * 12.6, 60))
        m.line((-20, s * 13.6, 16), (-1.4, s * 13.6, 60))
        m.box((1, s * 11.3, 47 + up / 2), (3, 1.2, 62))
        m.box((2.6, s * 9.8, 47 + up), (3, 1.6, 62))  # middle and top stage
        for k in range(14):
            m.line((4.2, s * 9, 18 + up + k * 4.4), (4.2, s * 10.6, 20.2 + up + k * 4.4))
        for z in (19, 79):
            m.rev([(0, -0.5), (2.3, -0.5), (2.3, 0.5), (0, 0.5)], 12, (-1.4, s * 7, z), 'y')
        m.line((-3.6, s * 7, 19), (-3.6, s * 7, 79))
        m.line((0.9, s * 7, 19), (0.9, s * 7, 79))  # chain
    for z in (17, 49, 80.4):
        m.box((-1.4, 0, z), (2.4, 29, 2.2))
    for z in (17 + up, 47 + up, 78 + up):
        m.box((2.6, 0, z), (2.6, 21, 1.8))
    for z in (17 + up / 2, 77 + up / 2):
        m.box((1, 0, z), (2, 23.6, 1.6))
    for a, b in ((19, 48), (50, 79)):
        m.line((-1.4, -11, a), (-1.4, 11, b))
        m.line((-1.4, 11, a), (-1.4, -11, b))
    m.paint('orange')
    m.box((-6, 0, 21), (6, 9, 6))  # lift motor


def grip(m, z=66 + UP):
    m.paint('steel')
    m.box((6, 0, z), (2, 23, 12))
    m.box((8.4, 0, z), (3, 12, 6))
    for s in (-1, 1):
        m.paint('steel')
        m.box((21, s * 12.4, z + 2), (30, 1.4, 5))
        m.box((21, s * 12.4, z - 5), (30, 1.4, 1.6))
        for k in range(5):
            m.line((8 + k * 5, s * 12.4, z - 5), (10.5 + k * 5, s * 12.4, z))
            m.line((10.5 + k * 5, s * 12.4, z), (13 + k * 5, s * 12.4, z - 5))
        m.paint('orange')
        m.box((33.4, s * 11.2, z), (7, 1.2, 13))
    m.paint('white')
    m.box((26, 0, z - 1), (20, 20, 16))  # the crate
    for s in (-1, 1):
        for k in range(4):
            m.box((17.4 + k * 5.7, s * 10.2, z - 1), (1, 0.6, 15))
    for k in range(4):
        m.box((36.2, -8.4 + k * 5.6, z - 1), (0.6, 1, 15))
    m.box((26, 0, z + 7.4), (21, 21, 1))
    m.box((26, 0, z - 9.2), (21, 21, 1))


def one(*parts):
    def build():
        m = M()
        [p(m) for p in parts]
        return m

    return build


mule = one(base, cell, brain, masts, eye, lift, grip)
raised = one(base, cell, brain, masts, eye, lambda m: lift(m, 84), lambda m: grip(m, 150))
drive = one(base)
battery = one(cell)
hubs = one(brain)
camera = one(eye)
tower = one(lift)
gripper = one(lambda m: grip(m, 20))
