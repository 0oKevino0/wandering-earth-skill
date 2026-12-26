#!/usr/bin/env python3
"""喷漆镂空字标：像直接喷在设备箱体上的编号。整套字形是自己画的，A–Z、0–9、横杠、斜杠、点。

  python logo.py "NORTH PORT" -o logo.svg            # 墨色是 currentColor，全标只有一处红
  python logo.py "CRANE-07" -o crane.svg --no-red
  python logo.py --sheet sheet.html                   # 看整套字形，和 120 到 16 像素各个大小
  python logo.py "YISHAN" --symbol                    # 只打印 <g>…</g>，贴进别的 SVG

规矩：字高 70，笔画 14，一样粗；外轮廓只切右上和左下两个角，各切 6，45°；内角是直的；笔画相接的地方断开，留镂空模板的桥。
红只有一处，长在字里：第一个 A 的横杠；没有 A 就放在第一个 O 或 0 的中心；都没有就在右上角点一个方块。"""

import argparse, sys

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错
H, T, C, G = 70, 14, 6, 4
RED = '#e8431a'


def R(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def stem(x=0):
    return [(x, 0), (x + T, 0), (x + T, H), (x + C, H), (x, H - C)]  # 左竖，切左下


def rstem(w):
    return [(w - T, 0), (w - C, 0), (w, C), (w, H), (w - T, H)]  # 右竖，切右上


def top(w, x=0):
    return [(x, 0), (w - C, 0), (w, C), (w, T), (x, T)]  # 上横，切右上


def bot(w, x=0):
    return [(x, H - T), (w, H - T), (w, H), (x + C, H), (x, H - C)] if x == 0 else R(x, H - T, w, H)


def split(w):
    return (w - G) / 2, (w + G) / 2


def lhalf(w):
    l, _ = split(w)
    return [(0, 0), (l, 0), (l, T), (T, T), (T, H - T), (l, H - T), (l, H), (C, H), (0, H - C)]


def rhalf(w):
    _, r = split(w)
    return [(r, 0), (w - C, 0), (w, C), (w, H), (r, H), (r, H - T), (w - T, H - T), (w - T, T), (r, T)]


def glyph(ch):
    """返回 (宽, [多边形], [可以变红的多边形])。多边形套多边形就是挖空"""
    a = T + G
    w = 50
    if ch == 'A':
        s = 12
        return (
            w,
            [[(0, H - C), (0, s), (s, 0), (w - s, 0), (w, s), (w, H), (w - T, H), (w - T, T), (T, T), (T, H), (C, H)]],
            [R(a, 38, w - a, 50)],
        )
    if ch == 'B':
        w = 48
        return (
            w,
            [
                stem(),
                [(a, 0), (w - C, 0), (w, C), (w, 31), (w - 4, 35), (w, 39), (w, H), (a, H)],
                R(a, T, w - T, 28),
                R(a, 42, w - T, H - T),
            ],
            [],
        )
    if ch == 'C':
        w = 46
        _, r = split(w)
        return (
            w,
            [
                lhalf(w),
                [(r, 0), (w - C, 0), (w, C), (w, 23), (w - T, 23), (w - T, T), (r, T)],
                [(r, H - T), (w - T, H - T), (w - T, 47), (w, 47), (w, H), (r, H)],
            ],
            [],
        )
    if ch == 'D':
        return (
            w,
            [
                stem(),
                [
                    (a, 0),
                    (w - 13, 0),
                    (w, 13),
                    (w, H - 13),
                    (w - 13, H),
                    (a, H),
                    (a, H - T),
                    (w - T - 5, H - T),
                    (w - T, H - T - 5),
                    (w - T, T + 5),
                    (w - T - 5, T),
                    (a, T),
                ],
            ],
            [],
        )
    if ch == 'E':
        w = 44
        return w, [stem(), top(w, a), R(a, 28, w - 7, 42), bot(w, a)], []
    if ch == 'F':
        w = 42
        return w, [stem(), top(w, a), R(a, 28, w - 7, 42)], []
    if ch == 'G':
        w = 48
        _, r = split(w)
        return (
            w,
            [
                lhalf(w),
                [(r, 0), (w - C, 0), (w, C), (w, 21), (w - T, 21), (w - T, T), (r, T)],
                [(r, H - T), (w - T, H - T), (w - T, 48), (r, 48), (r, 35), (w, 35), (w, H), (r, H)],
            ],
            [],
        )
    if ch == 'H':
        return w, [stem(), rstem(w), R(a, 28, w - a, 42)], []
    if ch == 'I':
        return T, [[(0, 0), (T - C, 0), (T, C), (T, H), (C, H), (0, H - C)]], []
    if ch == 'J':
        w = 44
        l, r = split(w)
        return (
            w,
            [
                [(0, 46), (T, 46), (T, H - T), (l, H - T), (l, H), (C, H), (0, H - C)],
                [(w - T, 0), (w - C, 0), (w, C), (w, H), (r, H), (r, H - T), (w - T, H - T)],
            ],
            [],
        )
    if ch == 'K':
        w = 52
        k = (w - 19 - a) / 31.0
        return (
            w,
            [
                stem(),
                [(w - 19, 0), (w, 0), (a + 19 - 0, 35 - (G / 2)), (a, 35 - (G / 2)), (a, 31)],
                [(a, 35 + G / 2), (a + 19, 35 + G / 2), (w, H), (w - 19, H), (a, 39)],
            ],
            [],
        )
    if ch == 'L':
        w = 42
        return w, [stem(), bot(w, a)], []
    if ch == 'M':
        w = 66
        m = w / 2
        return w, [stem(), rstem(w), [(a, 0), (m, 33), (w - a, 0), (w - a, 21), (m, 54), (a, 21)]], []
    if ch == 'N':
        k = H / (w - T)
        b = w - a
        return w, [stem(), rstem(w), [(a, (a - T) * k), (b, (b - T) * k), (b, b * k), (a, a * k)]], []
    if ch == 'O':
        return w, [lhalf(w), rhalf(w)], [R(w / 2 - 6, 29, w / 2 + 6, 41)]
    if ch == '0':
        w = 46
        return w, [lhalf(w), rhalf(w)], [R(w / 2 - 5, 30, w / 2 + 5, 40)]
    if ch == 'P':
        w = 48
        return w, [stem(), [(a, 0), (w - C, 0), (w, C), (w, 42), (a, 42)], R(a, T, w - T, 28)], []
    if ch == 'Q':
        _, r = split(w)
        return (
            w,
            [
                lhalf(w),
                [(r, 0), (w - C, 0), (w, C), (w, H - 31), (w - T, H - 31), (w - T, T), (r, T)],
                [(r, H - 26), (r + 16, H - 26), (w, H), (w - 17, H)],
            ],
            [],
        )
    if ch == 'R':
        return (
            w,
            [
                stem(),
                [(a, 0), (w - C, 0), (w, C), (w, 42), (a, 42)],
                R(a, T, w - T, 28),
                [(a + 6, 42 + G), (a + 23, 42 + G), (w, H), (w - 17, H)],
            ],
            [],
        )
    if ch == 'S':
        w = 46
        return (
            w,
            [
                [(0, 0), (w - C, 0), (w, C), (w, T), (T, T), (T, 28), (w - a, 28), (w - a, 42), (0, 42)],
                [(w - T, 28), (w, 28), (w, H), (C, H), (0, H - C), (0, H - T), (w - T, H - T)],
            ],
            [],
        )
    if ch == 'T':
        return w, [top(w), [(18, a), (32, a), (32, H), (18 + C, H), (18, H - C)]], []
    if ch == 'U':
        l, r = split(w)
        return (
            w,
            [
                [(0, 0), (T, 0), (T, H - T), (l, H - T), (l, H), (C, H), (0, H - C)],
                [(w - T, 0), (w - C, 0), (w, C), (w, H), (r, H), (r, H - T), (w - T, H - T)],
            ],
            [],
        )
    if ch == 'V':
        w = 54
        m = w / 2
        return (
            w,
            [
                [(0, 0), (16, 0), (m - G / 2, 47), (m - G / 2, H), (m - 9, H)],
                [(w - 16, 0), (w, 0), (m + 9, H), (m + G / 2, H), (m + G / 2, 47)],
            ],
            [],
        )
    if ch == 'W':
        w = 66
        m = w / 2
        return w, [stem(), rstem(w), [(a, H), (m, 37), (w - a, H), (w - a, H - 21), (m, 16), (a, H - 21)]], []
    if ch == 'X':
        w = 54
        s = 18
        k = (w - s) / H
        f = lambda c0, c1: ((c1 - c0) / (2 * k), (c0 + c1) / 2)  # 一条完整的斜杠，另一条在中间断开
        y1, x1 = f(s + G + 1, w - s)
        y2, x2 = f(s + G + 1, w)
        y3, x3 = f(-G - 1, w - s)
        y4, x4 = f(-G - 1, w)
        return (
            w,
            [
                [(0, 0), (s, 0), (w, H), (w - s, H)],
                [(w - s, 0), (w, 0), (x2, y2), (x1, y1)],
                [(x3, y3), (x4, y4), (s, H), (0, H)],
            ],
            [],
        )
    if ch == 'Y':
        u = 20
        m = (w - T) / 2
        v = T * 2**0.5
        return (
            w,
            [
                [
                    (0, 0),
                    (T, 0),
                    (T, u + T - v),
                    (w / 2, u + w / 2 - v),
                    (w - T, u + T - v),
                    (w - T, 0),
                    (w - C, 0),
                    (w, C),
                    (w, u),
                    (w - m, u + m),
                    (m, u + m),
                    (0, u),
                ],
                [(m, u + m + G), (w - m, u + m + G), (w - m, H), (m + C, H), (m, H - C)],
            ],
            [],
        )
    if ch == 'Z':
        w = 48
        return w, [top(w), [(w - 19, a), (w, a), (19, H - a), (0, H - a)], bot(w)], []
    if ch == '1':
        w = 30
        return (
            w,
            [
                [(16, 0), (w - C, 0), (w, C), (w, H), (16 + C, H), (16, H - C)],
                [(0, 9), (16 - G, 0), (16 - G, 16), (0, 25)],
            ],
            [],
        )
    if ch == '2':
        w = 46
        return (
            w,
            [
                [(0, 0), (w - C, 0), (w, C), (w, 42), (a, 42), (a, 28), (w - T, 28), (w - T, T), (0, T)],
                [(0, 28), (T, 28), (T, H - T), (w, H - T), (w, H), (C, H), (0, H - C)],
            ],
            [],
        )
    if ch == '3':
        w = 46
        return (
            w,
            [
                [
                    (0, 0),
                    (w - C, 0),
                    (w, C),
                    (w, H),
                    (C, H),
                    (0, H - C),
                    (0, H - T),
                    (w - T, H - T),
                    (w - T, T),
                    (0, T),
                ],
                R(9, 28, w - a, 42),
            ],
            [],
        )
    if ch == '4':
        w = 48
        return w, [[(0, 0), (T, 0), (T, 28), (w - a, 28), (w - a, 42), (C, 42), (0, 42 - C)], rstem(w)], []
    if ch == '5':
        w = 46
        return (
            w,
            [
                [(0, 0), (w - C, 0), (w, C), (w, T), (T, T), (T, 42), (0, 42)],
                [(a, 28), (w, 28), (w, H), (C, H), (0, H - C), (0, H - T), (w - T, H - T), (w - T, 42), (a, 42)],
            ],
            [],
        )
    if ch == '6':
        w = 46
        return (
            w,
            [
                [(0, 0), (w - C, 0), (w, C), (w, T), (T, T), (T, H), (C, H), (0, H - C)],
                R(a, 28, w, H),
                R(a, 42, w - T, H - T),
            ],
            [],
        )
    if ch == '7':
        w = 46
        return w, [top(w), [(w - 17, a), (w, a), (w - 20, H), (w - 37, H)]], []
    if ch == '8':
        w = 46
        l, r = split(w)
        return (
            w,
            [
                [(0, 0), (l, 0), (l, H), (C, H), (0, H - C)],
                R(T, T, l, 28),
                R(T, 42, l, H - T),
                [(r, 0), (w - C, 0), (w, C), (w, H), (r, H)],
                R(r, T, w - T, 28),
                R(r, 42, w - T, H - T),
            ],
            [],
        )
    if ch == '9':
        w = 46
        return (
            w,
            [
                [(w - T, 0), (w - C, 0), (w, C), (w, H), (C, H), (0, H - C), (0, H - T), (w - T, H - T)],
                R(0, 0, w - a, 42),
                R(T, T, w - a, 28),
            ],
            [],
        )
    if ch == '-':
        return 24, [R(0, 28, 24, 42)], []
    if ch == '.':
        return T, [R(0, H - T, T, H)], []
    if ch == '/':
        return 34, [[(18, 0), (34, 0), (16, H), (0, H)]], []
    raise KeyError(ch)


def word(text, red=True, gap=6):
    """返回 (宽, 墨的路径, 红的路径)"""
    d = lambda P, x: 'M' + 'L'.join(f'{round(a+x,2):g} {round(b,2):g}' for a, b in P) + 'Z'
    x = 0
    ink = ''
    hot = ''
    text = text.upper()
    mark = next((i for k in ('A', 'O0') for i, c in enumerate(text) if c in k), None) if red else None
    for i, ch in enumerate(text):
        if ch == ' ':
            x += 26 - gap
            continue
        try:
            w, P, Q = glyph(ch)
        except KeyError:
            sys.exit(f'没有这个字形：{ch}。中文不做喷漆字标，笔画多的字断开就碎了；中文用毛笔或思源黑体。')
        ink += ''.join(d(p, x) for p in P)
        if i == mark:
            hot = ''.join(d(q, x) for q in Q)
        elif ch == 'A':
            ink += ''.join(d(q, x) for q in Q)
        x += w + gap
    x -= gap
    if red and mark is None:
        hot = d(R(0, 0, 12, 12), x + 7)
        x += 19
    return x, ink, hot


def group(text, red=True):
    w, i, h = word(text, red)
    return w, f'<path d="{i}" fill="currentColor" fill-rule="evenodd"/>' + (
        f'<path d="{h}" fill="{RED}"/>' if h else ''
    )


def svg(text, red=True, style=''):
    w, g = group(text, red)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {H}" role="img" aria-label="{text}"{style}>{g}</svg>'


def sheet():
    s = lambda t, h, r=True: svg(t, r, f' style="height:{h}px;margin:0 26px 22px 0;overflow:visible"')
    b = '<!doctype html><meta charset="utf-8"><body style="margin:0;background:#0b0c0c;color:#f1f3f2;padding:34px">'
    return (
        b
        + ''.join(s(t, 62, False) for t in ('ABCDEFGHIJKLM', 'NOPQRSTUVWXYZ', '0123456789-/.'))
        + '<br>'
        + ''.join(s('NORTH PORT', h) for h in (120, 60, 32, 20, 16))
        + '<br>'
        + s('YISHAN', 90)
        + s('CREW-07', 90)
        + s('LIFT 12', 90)
        + '<div style="background:#e6e8e6;color:#121313;padding:26px;margin-top:10px">'
        + s('KUNLUN', 80)
        + s('DOCK 04', 80)
        + '</div>'
    )


if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument('text', nargs='?')
    A.add_argument('-o', '--out')
    A.add_argument('--no-red', action='store_true')
    A.add_argument('--symbol', action='store_true')
    A.add_argument('--sheet')
    a = A.parse_args()
    if a.sheet:
        open(a.sheet, 'w', encoding='utf-8').write(sheet())
        print(a.sheet)
        sys.exit()
    if not a.text:
        A.error('写要做的字，或者 --sheet 看整套')
    r = '<g>' + group(a.text, not a.no_red)[1] + '</g>' if a.symbol else svg(a.text, not a.no_red)
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(r)
        print(a.out)
    else:
        print(r)
