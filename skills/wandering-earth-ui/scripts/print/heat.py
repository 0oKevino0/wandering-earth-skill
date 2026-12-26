#!/usr/bin/env python3
"""粗算：灯带贴在铝条上、关在一根打印的管子里，会有多热。只有自然散热，没算从孔里流走的空气。是估算，不是测量。
python heat.py --watt 5 --length .42 --tube 24.4 --tall 205
--watt 每米几瓦  --length 灯带几米（贴两面就算两面的总长）  --tube 管子外径 mm  --tall 管子高 mm  --bar 15 3 铝条宽厚 mm  --wall 1.2"""

import argparse, math
import sys

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错
P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
P.add_argument('--watt', type=float, default=5)
P.add_argument('--length', type=float, default=0.42)
P.add_argument('--tube', type=float, default=24.4)
P.add_argument('--tall', type=float, default=205)
P.add_argument('--bar', type=float, nargs=2, default=[15, 3])
P.add_argument('--wall', type=float, default=1.2)
P.add_argument('--strip', type=float, default=8)
P.add_argument('--light', type=float, default=0.3, help='多少变成光')
a = P.parse_args()


def run(Ta):
    w, t, st = a.bar[0] / 1e3, a.bar[1] / 1e3, a.strip / 1e3
    ro = a.tube / 2e3
    ri = ro - a.wall / 1e3
    L = a.tall / 1e3
    Q = a.watt * a.length * (1 - a.light)
    per = 2 * w + 2 * t
    req = per / 2 / math.pi
    if req >= ri:
        raise SystemExit('铝条放不进管子')
    gc = 2 * math.pi * 0.028 / math.log(ri / req)
    Tb, Tw = 60.0, 40.0
    for _ in range(300):
        Tm = (Tb + Tw) / 2 + 273
        G1 = (gc + (2 * st * 0.85 + (per - 2 * st) * 0.12) * 4 * 5.67e-8 * Tm**3) * L
        To = (Tw + Ta) / 2 + 273
        hc = 1.42 * (max(Tw - Ta, 1) / L) ** 0.25
        G2 = (hc + 0.9 * 4 * 5.67e-8 * To**3) * 2 * math.pi * ro * L
        Tw = Ta + Q / G2
        Tb = Tw + Q / G1
    return Q, Tb, Tw


for Ta in (25, 35):
    q, b, w = run(Ta)
    print(f'屋里 {Ta} °C：发热 {q:.1f} W，铝条约 {b:.0f} °C，管壁约 {w:.0f} °C')
print(
    'PLA 大约 55 °C 开始变软，PETG 大约 75 °C。靠近灯的零件要比上面的数字多留 15 °C；留不出来就换每米瓦数小的灯带，或者开大进出风孔。'
)
