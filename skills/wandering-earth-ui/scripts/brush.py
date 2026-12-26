#!/usr/bin/env python3
"""写毛笔大字：把字一个一个排好，再沿着笔画方向做出飞白、毛边和墨点，存成透明底的图片。

  python brush.py 昆仑基地 -o ink/kunlun.webp --role card
  python brush.py 行星发动机控制塔 -o ink/tower.webp --role line
  python brush.py 移山工坊 -o ink/title.webp --role title
  python brush.py --digits -o ink/red-            # 0 到 9 各两种写法：red-0a.webp、red-0b.webp ……
  python brush.py "BUILD IT" -o ink/build.webp --role title     # 英文也是同一支笔，一律写成大写，一行最多三个词
  python brush.py 点火 -o ink/fire.webp --role hit --set "点:1.1,0,.03,-3 火:1.12,-.02,-.03,3"

role  title 片名（红，大，飞白重）  hit 只有两三个字的重击（红，最狂）  card 地名那一行（米白）  line 地名下面那一行（米白，写得更干净，小了也认得出）
--set 逐字微调：字:大小,与前一字的间隔,上下移动,旋转角度[,横向拉伸]。单位是一个字高。不写就自动排。英文的间隔从两个字母最近的地方算起。
--seed 换一张脸：排字和飞白都会变。写完一定要看图，挑一张好的。
需要：pip install numpy opencv-python-headless pillow。
中文字形是志莽行书（SIL OFL，在 scripts/fonts/）。英文、数字和标点不用字体：照行书的笔法一笔一笔写，笔画数据在 assets/kit/brush.js 的 LETTERS 里，浏览器版用的是同一份。
--font 换成别的毛笔字体，中英文都从那个字体里取。
"""

import argparse, json, math, os, re, sys, unicodedata
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, 'fonts', 'zhi-mang-xing.woff2')
KIT = os.path.join(HERE, '..', 'assets', 'kit', 'brush.js')
HAND = True  # 英文用笔画写；给了 --font 就从字体里取
_f = {}
RED, CREAM = (206, 44, 28), (240, 236, 226)
ROLE = {
    'title': dict(H=1100, dry=0.40, unit=1100, splat=1.0, fray=1.0, out=760, rgb=RED, var=0.30),
    'hit': dict(H=1100, dry=0.46, unit=1000, splat=1.5, fray=1.0, out=820, rgb=RED, var=0.30),
    'card': dict(H=620, dry=0.28, unit=700, splat=0.5, fray=0.55, out=300, rgb=CREAM, var=0.10),
    'line': dict(H=540, dry=0.28, unit=640, splat=0.4, fray=0.50, out=250, rgb=CREAM, var=0.10),
}
LATIN = lambda c: ord(c) < 0x250


def font(size):
    k = (FONT, int(size))
    if k not in _f:
        _f[k] = ImageFont.truetype(*k)
    return _f[k]


def has(ch):
    if byhand(ch):
        return True
    a = [np.array(_draw(c, 120)) for c in (ch, '\uffff')]
    return not (a[0].shape == a[1].shape and (a[0] == a[1]).all()) and a[0].max() > 0


def _draw(ch, size):
    S = int(size * 2.2)
    im = Image.new('L', (S, S), 0)
    ImageDraw.Draw(im).text((S / 2, S / 2), ch, fill=255, font=font(size), anchor='mm')
    return im


def glyph(ch, size, rot=0, sx=1.0):
    a = np.array(_draw(ch, size))
    S = a.shape[0]
    M = np.vstack([cv2.getRotationMatrix2D((S / 2, S / 2), rot, 1.0), [0, 0, 1]]) @ np.array(
        [[sx, 0, S / 2 * (1 - sx)], [0, 1, 0], [0, 0, 1]], float
    )
    a = cv2.warpAffine(a, M[:2], (S, S), flags=cv2.INTER_CUBIC)
    y, x = np.where(a > 40)
    return a[y.min() : y.max() + 1, x.min() : x.max() + 1]


def capmid(size):
    b = font(size).getbbox('H', anchor='ls')
    return -(b[1] + b[3]) / 2  # 大写字母的半高


def latin(ch, size, rot=0, sx=1.0):
    """从字体里取的英文字母和标点按基线放，不按墨迹居中：不然句点会飘到半空。返回 (字, 墨迹中心离中线多远)"""
    S = int(size * 2.4)
    im = Image.new('L', (S, S), 0)
    ImageDraw.Draw(im).text((S / 2, S / 2 + capmid(size)), ch, fill=255, font=font(size), anchor='ms')
    a = np.array(im)
    M = np.vstack([cv2.getRotationMatrix2D((S / 2, S / 2), rot, 1.0), [0, 0, 1]]) @ np.array(
        [[sx, 0, S / 2 * (1 - sx)], [0, 1, 0], [0, 0, 1]], float
    )
    a = cv2.warpAffine(a, M[:2], (S, S), flags=cv2.INTER_CUBIC)
    y, x = np.where(a > 40)
    y0, y1 = y.min(), y.max() + 1
    return a[y0:y1, x.min() : x.max() + 1], ((y0 + y1) / 2 - S / 2) / size


def auto(text, seed):
    """自动排：首尾略大，笔画少的字压扁一点放低，每个字转一点、上下错一点"""
    r = np.random.RandomState(seed * 7 + 3)
    out = []
    n = len(text)
    for i, ch in enumerate(text):
        if ch == ' ':
            continue
        sp = 0.30 if i and text[i - 1] == ' ' else 0  # 空格变成和前一个字的间隔
        if LATIN(ch):  # 首尾两个字母大一点，歪得比汉字少，略收窄
            sz = 1.0 + r.uniform(-0.055, 0.055) + (0.09 if n > 1 and i in (0, n - 1) else 0)
            gap = 0 if i == 0 else sp * 1.05 + r.uniform(0.035, 0.055)
            out.append(
                (
                    ch,
                    round(sz, 2),
                    round(gap, 3),
                    round(r.uniform(-0.03, 0.03), 3),
                    round(r.uniform(-1.8, 1.8), 1),
                    0.94,
                )
            )
            continue
        g = glyph(ch, 200)
        h = g.shape[0] / 200
        ink = (g > 127).mean() * g.size / 40000
        sz = 1.0 + r.uniform(-0.05, 0.05) + (0.05 if i in (0, n - 1) else 0)
        dy = r.uniform(-0.025, 0.03)
        sx = 1.0
        if h < 0.55:
            dy += 0.05
            sx = 1.08  # 山 工 四 一 这类矮字：放低、拉宽
        if ink < 0.13:
            sz *= 0.95
        out.append(
            (
                ch,
                round(sz, 2),
                0 if i == 0 else round(sp + r.uniform(0.01, 0.035), 3),
                round(dy, 3),
                round(r.uniform(-2.2, 2.2), 1),
                sx,
            )
        )
    return out


def parse(s):
    out = []
    for t in s.split():
        ch, v = t[0], [float(k) for k in t[2:].split(',')]  # 字本身也可能是冒号
        out.append((ch, *(v + [1, 0, 0, 0, 1][len(v) :])))
    return out


# ---- 英文：照行书的笔法写。往下的笔重，往上的笔轻，弯的是月牙，粗笔齐着切断，每个字母有一笔冲出去
def _letters():
    m = re.search(r'LETTERS = (\{.*?\n\s*\});', open(KIT, encoding='utf-8').read(), re.S)
    return json.loads(m[1])


def byhand(ch):
    """这个字符的笔画：[宽, [切口, x, y, 笔宽, …], …]。带重音的拆成字母加符号；没有就返回 None"""
    if not HAND:
        return None
    L = _f.setdefault('letters', None) or _f.update(letters=_letters()) or _f['letters']
    if ch in L:
        return L[ch]
    b, *marks = unicodedata.normalize('NFD', ch)
    if b not in L or not marks or any(m not in L for m in marks):
        return None
    w, *st = L[b]
    return [w, *st] + [
        [t[0]] + [v + (w / 2 if k % 3 == 0 else 0) for k, v in enumerate(t[1:])] for m in marks for t in L[m][1:]
    ]


def hand(ch, H, rot=0, sx=1.0, rs=None, lean=0.05):
    """一个字母的每一笔：(X, Y, 半径, 切口角度)，像素，原点在字母正中。给了 rs 就每次都写得不太一样"""
    w, *st = byhand(ch)
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = []
    for cut, *v in st:
        p = np.array(v, 'f8').reshape(-1, 3) / 1000
        n = len(p)
        if rs is not None:
            p[1:, :2] += rs.normal(0, 0.006, (n - 1, 2))
            p[1:, 2] *= 1 + rs.normal(0, 0.06, n - 1)
            cut = None if cut is None else cut + rs.normal(0, 4)
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
        t = np.linspace(0, 1, 40, endpoint=False)[:, None]
        o = [
            0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t**2 + (3 * b - a - 3 * c + e) * t**3)
            for a, b, c, e in zip(q, q[1:], q[2:], q[3:])
        ]
        x, y, r = np.vstack(o + [p[-1:]]).T
        x, y = (x - w / 2000) * sx - lean * (y - 0.5), y - 0.5
        out.append(((ca * x + sa * y) * H, (ca * y - sa * x) * H, np.maximum(r, 0.004) * H / 2, cut))
    return out


def compose(items, H, seed=1, pad=0.16):
    """排成一行。返回 (汉字的蒙版, 英文的每一笔)，坐标是同一张画布。汉字按外框留间隔；英文按两个字母最近的地方留"""
    gl, st = [], []
    x = 0
    side = None  # 前一个字母右边的轮廓：每 .02 字高一行
    q = 0.02 * H
    for i, (ch, sz, gap, dy, rot, sx) in enumerate(items):
        if not (LATIN(ch) and byhand(ch)):
            g, off = latin(ch, sz * H, rot, sx) if LATIN(ch) else (glyph(ch, sz * H, rot, sx), 0)
            x += gap * H
            gl.append((g, x, (dy + off * sz) * H))
            x += g.shape[1]
            side = None
            continue
        z = 0.86 * sz * H  # 大写字母的高
        S = hand(ch, z, rot, sx, np.random.RandomState(seed * 101 + i))
        y0 = (dy + 0.3 * (1 - sz)) * H
        L, R = {}, {}
        for X, Y, r, _ in S:
            for a, b, w in zip(X[::4], Y[::4], r[::4]):
                if w < 0.032 * z and not -0.5 * z < b < 0.46 * z:
                    continue  # 冲出头顶、拖到基线下面的细尾巴不算，可以伸到旁边字母那边去
                b += y0
                for k in range(int((b - w) // q), int((b + w) // q) + 1):
                    L[k] = min(L.get(k, 1e9), a - w)
                    R[k] = max(R.get(k, -1e9), a + w)
        l0 = min(L.values())
        if side:
            near = max((side[k + d] - v for k, v in L.items() for d in range(-3, 4) if k + d in side), default=-1e9)
            ox = max(near + gap * H, x - l0 - 0.17 * H + max(0, gap - 0.1) * H)
            both = [min(v + ox - side[k], 0.5 * H) for k, v in L.items() if k in side]
            if both and 0.025 < gap < 0.1:  # L 和 D 这种，中间空得太多，就再靠近些，留一条缝
                ox -= min((gap - 0.025) * H, max(0, sum(both) / len(both) - 0.15 * H) * 0.4)
        else:
            ox = x + gap * H - l0
        side = {k: v + ox for k, v in R.items()}
        x = max(side.values())
        st += [(X + ox, Y + y0, r, c) for X, Y, r, c in S]
    box = [(a, y - g.shape[0] / 2, a + g.shape[1], y + g.shape[0] / 2) for g, a, y in gl]
    box += [((X - r).min(), (Y - r).min(), (X + r).max(), (Y + r).max()) for X, Y, r, _ in st]
    x0, y0, x1, y1 = [f(b[k] for b in box) for k, f in enumerate((min, min, max, max))]
    p = int(pad * H)
    C = np.zeros((int(y1 - y0) + 2 * p, int(x1 - x0) + 2 * p), 'u1')
    for g, a, y in gl:
        X, Y = int(a - x0) + p, int(y - g.shape[0] / 2 - y0) + p
        C[Y : Y + g.shape[0], X : X + g.shape[1]] = np.maximum(C[Y : Y + g.shape[0], X : X + g.shape[1]], g)
    return C, [(X - x0 + p, Y - y0 + p, r, c) for X, Y, r, c in st]


def noise(h, w, s, rs, oct=1):
    o = np.zeros((h, w), 'f4')
    a = 1
    for _ in range(oct):
        n = rs.rand(max(2, int(h / s) + 2), max(2, int(w / s) + 2)).astype('f4')
        o += a * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
        a *= 0.5
        s = max(1.5, s / 2)
    return (o - o.min()) / (np.ptp(o) + 1e-6)


def ink(C, dry=0.40, seed=1, splat=1.0, fray=1.0, unit=None):
    """dry 飞白的多少（.26 干净，.46 很干）；fray 毛边；splat 墨点；unit 纹理的尺度，一般等于字高"""
    rs = np.random.RandomState(seed)
    h, w = C.shape
    m = C.astype('f4') / 255
    U = (unit or h) / 1000.0
    D = cv2.distanceTransform((C > 127).astype('u1'), cv2.DIST_L2, 5)
    sw = max(8, np.percentile(D[D > 0], 92))
    # 笔画方向：细长窗在哪个角度盖住的墨最多，就是那个方向。收笔处也不会打转
    k = max(1, int(sw / 5))
    sm = cv2.resize(m, (w // k, h // k), interpolation=cv2.INTER_AREA)
    sg = sw / k
    n = 28
    R_ = int(sg * 4.8) * 2 + 1
    Y, X = np.mgrid[-(R_ // 2) : R_ // 2 + 1, -(R_ // 2) : R_ // 2 + 1].astype('f4')
    sc = []
    for i in range(n):
        t = np.pi * i / n
        u = X * np.cos(t) + Y * np.sin(t)
        v = -X * np.sin(t) + Y * np.cos(t)
        K = np.exp(-((u / (sg * 2.3)) ** 2) * 0.5 - (v / (sg * 0.38)) ** 2 * 0.5)
        sc.append(cv2.filter2D(sm, cv2.CV_32F, K / K.sum(), borderType=cv2.BORDER_CONSTANT))
    sc = np.stack(sc) ** 26
    ang = np.arange(n) * np.pi / n
    c2 = (sc * np.cos(2 * ang)[:, None, None]).sum(0)
    s2 = (sc * np.sin(2 * ang)[:, None, None]).sum(0)
    nn = np.sqrt(c2**2 + s2**2) + 1e-12
    c2, s2 = [
        cv2.resize(
            cv2.GaussianBlur((q / nn).astype('f4'), (0, 0), sg * 0.16 + 0.4), (w, h), interpolation=cv2.INTER_CUBIC
        )
        for q in (c2, s2)
    ]
    th = 0.5 * np.arctan2(s2, c2)
    vx, vy = np.cos(th).astype('f4'), np.sin(th).astype('f4')
    yy, xx = np.mgrid[0:h, 0:w].astype('f4')
    base = noise(h, w, 3.2 * U, rs) * 0.55 + noise(h, w, 9 * U, rs) * 0.45

    def lic(src, n, step, turn=0.075):  # 噪声沿笔画方向拉长，就是一根根笔毛
        acc = src.copy()
        mp = lambda q, px, py: cv2.remap(q, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        for sg_ in (1, -1):
            px, py = xx.copy(), yy.copy()
            dx, dy = vx * sg_, vy * sg_
            for _ in range(n):
                px += dx * step
                py += dy * step
                nx, ny = mp(vx, px, py), mp(vy, px, py)
                s = np.sign(nx * dx + ny * dy)
                s[s == 0] = 1
                dx = dx * (1 - turn) + nx * s * turn
                dy = dy * (1 - turn) + ny * s * turn
                l = np.sqrt(dx * dx + dy * dy) + 1e-6
                dx /= l
                dy /= l
                acc += mp(src, px, py)
        return acc / (2 * n + 1)

    L = lic(base, 30, 4.2 * U)
    mu = cv2.GaussianBlur(L, (0, 0), sw * 1.2)
    sd = np.sqrt(np.maximum(cv2.GaussianBlur((L - mu) ** 2, (0, 0), sw * 1.6), 1e-9))
    B = np.clip((L - mu) / (sd * 2.6) * 0.5 + 0.5, 0, 1)
    patch = lic(noise(h, w, 150 * U, rs, 2), 22, 7 * U)
    patch = (patch - patch.min()) / (np.ptp(patch) + 1e-6)
    q = np.quantile(patch[m > 0.5], 1 - dry)
    wet = np.clip((q + 0.05 - patch) / 0.16, 0, 1)
    core = np.clip(D / (sw * 0.55), 0, 1)
    thr = (1 - wet) * (0.56 - 0.12 * core)
    a = np.clip((B - thr) / 0.10 + 0.5, 0, 1) * (1 - wet) + wet
    e = cv2.GaussianBlur(m, (0, 0), 1.6 * U + 0.6)
    r = (
        (noise(h, w, 5 * U, rs) - 0.5) * 0.30
        + (noise(h, w, 17 * U, rs) - 0.5) * 0.22
        + (B - 0.5) * (0.16 + 0.75 * fray * (1 - wet))
    )
    o = np.clip((e + r * (e > 0.02) - 0.5) / 0.16 + 0.5, 0, 1) * a
    return np.clip(drops(o, D, sw, splat, U, rs), 0, 1)


def drops(o, D, sw, splat, U, rs):
    """墨点：从笔画里甩出去的"""
    h, w = o.shape
    ys, xs = np.where(D > sw * 0.8)
    for _ in range(int(34 * splat * w / h / 2) if splat and len(ys) else 0):
        j = rs.randint(len(ys))
        an = rs.rand() * 6.28
        di = rs.gamma(2.0, 48) * U + sw
        X, Y = xs[j] + np.cos(an) * di, ys[j] + np.sin(an) * di
        rr = max(0.8, rs.gamma(1.3, 1.9) * U)
        if 4 < X < w - 4 and 4 < Y < h - 4:
            ax = (int(rr * 8 * (1 + rs.rand() * 0.8)), int(rr * 8))
            c = float(0.75 + 0.25 * rs.rand())
            cv2.ellipse(o, (int(X * 8), int(Y * 8)), ax, np.degrees(an), 0, 360, c, -1, cv2.LINE_AA, 3)
    return o


def stamp(X, Y, R, cut, H, k=1.7, lag=0.9):
    """一笔的形状：带尖的圆笔头沿着路走，尖拖在后面；给了切口角度，收笔就齐着切断。返回 (蒙版, 左, 上)"""
    m = R.max() * 1.9 + 6
    x0, y0 = int(X.min() - m), int(Y.min() - m)
    X, Y = X - x0, Y - y0
    C = np.zeros((int(Y.max() + m), int(X.max() + m)), 'u1')
    px = lambda a: np.int32(np.round(np.array(a) * 16))
    step = np.hypot(np.diff(X), np.diff(Y))
    s = np.concatenate([[0], np.cumsum(step)])
    left = s[-1] - s
    go = np.arctan2(np.gradient(Y), np.gradient(X))
    n = go + np.pi / 2
    if cut is not None:
        n = n + math.radians(cut) * np.clip(1 - left / (1.6 * R[-1]), 0, 1)
    nx, ny = np.cos(n) * R, np.sin(n) * R
    tip = math.radians(-150) if R[0] < 0.012 * H else go[0] + math.pi  # 尖着进来的笔从左上切入
    for i in range(len(X)):
        r = max(R[i], 1)
        if i:
            a, b = i - 1, i
            q = [(X[a] + nx[a], Y[a] + ny[a]), (X[b] + nx[b], Y[b] + ny[b])]
            q += [(X[b] - nx[b], Y[b] - ny[b]), (X[a] - nx[a], Y[a] - ny[a])]
            cv2.fillConvexPoly(C, px(q), 255, cv2.LINE_AA, 4)
            d = (go[i] + math.pi - tip + math.pi) % (2 * math.pi) - math.pi
            tip += d * (1 - math.exp(-step[i - 1] / (lag * r)))
        if cut is not None and left[i] < R[i] * 1.02:
            continue
        cv2.circle(C, (int(X[i] * 16), int(Y[i] * 16)), max(1, int(R[i] * 16)), 255, -1, cv2.LINE_AA, 4)
        e = 1.22 + (k - 1.22) * max(0, 1 - s[i] / (3.2 * max(R[min(i + 30, len(R) - 1)], 1)))
        w = math.acos(1 / e)
        q = [
            (X[i] + f * R[i] * math.cos(tip + t), Y[i] + f * R[i] * math.sin(tip + t))
            for f, t in ((e, 0), (1, w), (1, -w))
        ]
        cv2.fillConvexPoly(C, px(q), 255, cv2.LINE_AA, 4)
    c, _ = cv2.findContours((C > 127).astype('u1'), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    D = np.zeros_like(C)  # 把太圆滑的边削成一小段一小段，像真笔顿出来的
    cv2.drawContours(D, [cv2.approxPolyDP(u, 0.0026 * H, True) for u in c], -1, 255, -1, cv2.LINE_AA)
    return cv2.GaussianBlur(D, (0, 0), 0.0035 * H), x0, y0


def hairs(h, w, g, run, rs):
    """颗粒大小 g 的噪点沿笔画抹开 run 长：一根根笔毛擦过纸面，断断续续"""
    r = cv2.resize(
        rs.rand(max(2, int(h / g) + 2), max(2, int(w / g) + 2)).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC
    )
    return cv2.blur(r, (max(1, int(run) | 1), 1), borderType=cv2.BORDER_REFLECT)


def strokes(S, shape, H, dry=0.40, seed=1, splat=1.0, fray=1.0, unit=None, tail=0.35):
    """给英文上墨。每一笔展开成一条带子，横向是走过的路，纵向是笔的宽度；先湿后干，一笔一笔叠起来。参数和 ink 一样"""
    rs = np.random.RandomState(seed)
    U = (unit or H) / 1000.0
    sw = np.percentile(np.concatenate([t[2] for t in S]), 92)
    T = []
    for X, Y, R, cut in S:
        go = np.arctan2(np.gradient(Y), np.gradient(X))
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))])
        n, RM = int(s[-1]) + 1, R.max()
        h = int(RM * 2.6) + 4
        b = hairs(h, n, 3.4 * U, 230 * U, rs) * 0.40 + hairs(h, n, 8 * U, 230 * U, rs) * 0.36
        b += hairs(h, n, 17 * U, 260 * U, rs) * 0.34
        mu = cv2.GaussianBlur(b, (0, 0), sw * 1.2)
        sd = np.sqrt(np.maximum(cv2.GaussianBlur((b - mu) ** 2, (0, 0), sw * 1.6), 1e-9))
        b = np.clip((b - mu) / (sd * 2.6) * 0.5 + 0.5, 0, 1)
        at = np.arange(n)
        p = hairs(h, n, 150 * U, 300 * U, rs) + 0.5 * hairs(h, n, 75 * U, 300 * U, rs)  # 越大越干
        p = (p - p.mean()) / (p.std() + 1e-6) * 0.17 + tail * (np.clip((at / n - 0.25) / 0.75, 0, 1) - 0.35)
        p -= 0.7 * np.clip(1 - at / (1.5 * RM), 0, 1)  # 起笔墨足
        turn = np.abs(np.gradient(np.unwrap(go))) / np.maximum(np.gradient(s), 1e-3) * R
        turn = np.clip(cv2.GaussianBlur(turn.astype('f4')[None], (0, 0), 9)[0] - 0.55, 0, 1)
        p -= 0.45 * np.interp(at, s, turn) - rs.uniform(-0.10, 0.10)  # 转弯处压得重，墨也多
        if s[-1] < 3.2 * RM:
            p -= 0.5  # 一点太短，来不及干
        stop = np.full((h, n), 0, 'f4')
        if cut is not None:  # 切断的笔，干的地方每根毛停在不同的地方
            e = hairs(h, 8, 11 * U, 1, rs)[:, :1] * 0.6 + hairs(h, 8, 34 * U, 1, rs)[:, :1] * 0.4
            e = np.clip((e - e.min()) / (np.ptp(e) + 1e-6) - 0.30, 0, 1) * 0.24 * H
            stop = np.clip((at[None] - (n - 1 - e)) / (5 * U) + 0.5, 0, 1)
        T.append((b.astype('f4'), p.astype('f4'), stop.astype('f4'), s, go, RM))
    q = np.quantile(np.concatenate([t[1][len(t[1]) // 8 : -len(t[1]) // 8].ravel()[::7] for t in T]), 1 - dry)
    q = max(q, -0.25)
    O = np.zeros(shape, 'f4')
    D = np.zeros(shape, 'u1')
    for (X, Y, R, cut), (b, p, stop, s, go, RM) in zip(S, T):
        C, x0, y0 = stamp(X, Y, R, cut, H)
        a, c = max(0, -x0), max(0, -y0)
        C = C[c : shape[0] - y0, a : shape[1] - x0]
        x0, y0 = x0 + a, y0 + c
        h, w = C.shape
        # 每个像素找最近的笔心，算出它在带子上的位置
        cx, cy = [np.clip(np.round(v).astype(int), 0, m - 1) for v, m in ((X - x0, w), (Y - y0, h))]
        g = np.full((h, w), 255, 'u1')
        g[cy, cx] = 0
        _, lb = cv2.distanceTransformWithLabels(g, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        near = np.zeros(lb.max() + 1, 'i4')
        near[lb[cy, cx]] = np.arange(len(X))
        k = near[lb]
        yy, xx = np.mgrid[0:h, 0:w].astype('f4')
        dx, dy = xx - (X[k] - x0), yy - (Y[k] - y0)
        ca, sa, r = np.cos(go)[k], np.sin(go)[k], np.maximum(R[k], 1.5)
        v = (dy * ca - dx * sa) / r
        u = np.clip(s[k] + dx * ca + dy * sa, 0, b.shape[1] - 1).astype('f4')
        vv = ((np.clip(v * (r / RM) ** 0.55, -1.25, 1.25) / 2.5 + 0.5) * (len(b) - 1)).astype(
            'f4'
        )  # 笔提起来，毛就收拢
        B, P, E = [cv2.remap(t, u, vv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) for t in (b, p, stop)]
        wet = np.clip((q + 0.05 - P) / 0.16, 0, 1)
        core = np.clip((1 - np.abs(v)) * r / (sw * 0.55), 0, 1)
        body = np.clip((B - (1 - wet) * (0.56 - 0.12 * core)) / 0.10 + 0.5, 0, 1) * (1 - wet) + wet
        e = cv2.GaussianBlur(C.astype('f4') / 255, (0, 0), 1.6 * U + 0.6)
        rough = (noise(h, w, 5 * U, rs) - 0.5) * 0.30 + (noise(h, w, 17 * U, rs) - 0.5) * 0.22
        rough += (B - 0.5) * (0.16 + 0.75 * fray * (1 - wet))
        a = np.clip((e + rough * (e > 0.02) - 0.5) / 0.16 + 0.5, 0, 1) * body * (1 - E * (1 - wet))
        t = (slice(y0, y0 + h), slice(x0, x0 + w))
        O[t] = 1 - (1 - O[t]) * (1 - a)
        D[t] = np.maximum(D[t], C)
    D = cv2.distanceTransform((D > 127).astype('u1'), cv2.DIST_L2, 5)
    return np.clip(drops(O, D, sw, splat, U, rs), 0, 1)


def store(o, path, height, rgb, var=0.10, seed=0, q=86):
    a = (o * 255).astype('u1')
    y, x = np.where(a > 18)
    sl = (slice(max(0, y.min() - 3), y.max() + 4), slice(max(0, x.min() - 3), x.max() + 4))
    a = a[sl]
    h, w = a.shape
    rs = np.random.RandomState(seed)
    k = 1 - var * (noise(h, w, h * 0.18, rs, 4) * 0.75 + noise(h, w, max(3, h * 0.012), rs, 2) * 0.35) + var * 0.30
    im = np.dstack([np.clip(np.array(rgb, 'f4')[None, None] * k[..., None], 0, 255), a]).astype('u1')
    W = max(1, round(w * height / h))
    im = cv2.resize(im, (W, height), interpolation=cv2.INTER_AREA)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    Image.fromarray(im).save(path, quality=q, method=6)
    return W, height


# ---- 阿拉伯数字：字库里的 4 像 9，所以按笔画自己写。每一笔是一串 (x, y, 笔宽)
DIGITS = {
    0: [
        [
            (0.66, 0.10, 0.09),
            (0.44, 0.06, 0.13),
            (0.22, 0.24, 0.17),
            (0.15, 0.55, 0.19),
            (0.26, 0.86, 0.17),
            (0.50, 0.95, 0.13),
            (0.74, 0.78, 0.17),
            (0.82, 0.46, 0.19),
            (0.72, 0.18, 0.15),
            (0.52, 0.07, 0.08),
            (0.40, 0.10, 0.04),
        ]
    ],
    1: [
        [
            (0.36, 0.22, 0.05),
            (0.48, 0.14, 0.12),
            (0.56, 0.08, 0.17),
            (0.55, 0.30, 0.16),
            (0.52, 0.60, 0.15),
            (0.50, 0.88, 0.17),
            (0.485, 0.99, 0.11),
            (0.47, 1.05, 0.03),
        ]
    ],
    2: [
        [
            (0.20, 0.28, 0.09),
            (0.24, 0.14, 0.14),
            (0.46, 0.05, 0.13),
            (0.70, 0.12, 0.16),
            (0.72, 0.32, 0.17),
            (0.54, 0.56, 0.13),
            (0.30, 0.78, 0.11),
            (0.16, 0.92, 0.15),
            (0.32, 0.88, 0.12),
            (0.58, 0.92, 0.15),
            (0.84, 0.90, 0.17),
            (0.95, 0.84, 0.05),
        ]
    ],
    3: [
        [
            (0.22, 0.16, 0.08),
            (0.40, 0.06, 0.13),
            (0.66, 0.10, 0.15),
            (0.70, 0.26, 0.15),
            (0.54, 0.42, 0.11),
            (0.40, 0.47, 0.08),
            (0.60, 0.48, 0.12),
            (0.78, 0.64, 0.17),
            (0.70, 0.86, 0.17),
            (0.46, 0.97, 0.14),
            (0.24, 0.92, 0.10),
            (0.14, 0.84, 0.04),
        ]
    ],
    4: [
        [
            (0.46, 0.03, 0.10),
            (0.40, 0.18, 0.16),
            (0.26, 0.42, 0.13),
            (0.12, 0.64, 0.13),
            (0.10, 0.70, 0.13),
            (0.34, 0.67, 0.12),
            (0.66, 0.63, 0.14),
            (0.90, 0.60, 0.15),
            (0.99, 0.56, 0.05),
        ],
        [
            (0.66, 0.30, 0.08),
            (0.67, 0.40, 0.17),
            (0.64, 0.66, 0.16),
            (0.61, 0.90, 0.16),
            (0.595, 1.03, 0.09),
            (0.585, 1.08, 0.03),
        ],
    ],
    5: [
        [
            (0.34, 0.10, 0.10),
            (0.31, 0.24, 0.14),
            (0.25, 0.45, 0.10),
            (0.44, 0.40, 0.11),
            (0.70, 0.50, 0.16),
            (0.76, 0.70, 0.18),
            (0.60, 0.92, 0.16),
            (0.36, 0.98, 0.12),
            (0.18, 0.90, 0.05),
        ],
        [(0.32, 0.12, 0.10), (0.54, 0.11, 0.14), (0.80, 0.05, 0.15), (0.90, 0.02, 0.05)],
    ],
    6: [
        [
            (0.70, 0.04, 0.07),
            (0.54, 0.12, 0.13),
            (0.32, 0.36, 0.16),
            (0.19, 0.64, 0.18),
            (0.26, 0.88, 0.17),
            (0.48, 0.97, 0.13),
            (0.72, 0.86, 0.16),
            (0.77, 0.68, 0.16),
            (0.62, 0.54, 0.12),
            (0.42, 0.58, 0.09),
            (0.27, 0.72, 0.06),
        ]
    ],
    7: [
        [
            (0.12, 0.20, 0.08),
            (0.20, 0.14, 0.15),
            (0.46, 0.13, 0.12),
            (0.76, 0.09, 0.16),
            (0.82, 0.14, 0.17),
            (0.68, 0.38, 0.14),
            (0.54, 0.66, 0.15),
            (0.46, 0.92, 0.17),
            (0.44, 1.02, 0.10),
            (0.43, 1.07, 0.03),
        ]
    ],
    8: [
        [
            (0.74, 0.16, 0.08),
            (0.58, 0.05, 0.13),
            (0.34, 0.12, 0.15),
            (0.30, 0.28, 0.15),
            (0.50, 0.46, 0.13),
            (0.74, 0.64, 0.17),
            (0.74, 0.86, 0.17),
            (0.48, 0.98, 0.14),
            (0.24, 0.86, 0.15),
            (0.26, 0.66, 0.13),
            (0.50, 0.46, 0.10),
            (0.70, 0.28, 0.10),
            (0.76, 0.15, 0.06),
        ]
    ],
    9: [
        [
            (0.74, 0.24, 0.09),
            (0.60, 0.08, 0.13),
            (0.34, 0.10, 0.16),
            (0.20, 0.30, 0.17),
            (0.32, 0.50, 0.14),
            (0.54, 0.48, 0.11),
            (0.72, 0.30, 0.11),
            (0.76, 0.22, 0.13),
            (0.74, 0.48, 0.17),
            (0.66, 0.76, 0.15),
            (0.52, 0.98, 0.13),
            (0.42, 1.07, 0.04),
        ]
    ],
}


def digit(d, H, rot=0):
    P = 0.35
    S = int(H * (1 + 2 * P))
    C = np.zeros((S, S), 'u1')
    for st in DIGITS[d]:
        p = np.array(st, 'f8')
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
        for i in range(1, len(q) - 2):
            for t in np.linspace(0, 1, 70, endpoint=False):
                a, b, c, e = q[i - 1], q[i], q[i + 1], q[i + 2]
                x, y, w = 0.5 * (
                    (2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (-a + 3 * b - 3 * c + e) * t**3
                )
                r = max(0.01, w) * H * 0.62
                cv2.ellipse(
                    C,
                    (int((P + (x - 0.5) * 0.82 + 0.5) * H * 16), int((P + y) * H * 16)),
                    (int(r * 16), int(r * 0.62 * 16)),
                    -38,
                    0,
                    360,
                    255,
                    -1,
                    cv2.LINE_AA,
                    4,
                )  # 斜着的椭圆笔头
    C = cv2.warpAffine(C, np.float32([[1, -0.10, 0.05 * S], [0, 1, 0]]), (S, S))
    C = cv2.warpAffine(C, cv2.getRotationMatrix2D((S / 2, S / 2), rot, 1), (S, S))
    y, x = np.where(C > 40)
    return np.pad(C[y.min() : y.max() + 1, x.min() : x.max() + 1], int(0.12 * H))


def color(s):
    return RED if s == 'red' else CREAM if s == 'cream' else tuple(int(s.lstrip('#')[i : i + 2], 16) for i in (0, 2, 4))


def main():
    global FONT, HAND
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument('text', nargs='?')
    A.add_argument('-o', '--out', required=True)
    A.add_argument('--role', choices=ROLE, default='card')
    A.add_argument('--seed', type=int, default=3)
    A.add_argument('--color')
    A.add_argument('--height', type=int)
    A.add_argument('--dry', type=float)
    A.add_argument('--fray', type=float)
    A.add_argument('--set', dest='lay')
    A.add_argument('--digits', action='store_true')
    A.add_argument('--font')
    a = A.parse_args()
    r = dict(ROLE[a.role])
    if a.font:
        FONT, HAND = a.font, False
    if a.digits:
        for d in range(10):
            for v, (sd, rot) in enumerate(((20 + d, -1.5), (60 + d, 2.0))):
                p = f'{a.out}{d}{"ab"[v]}.webp'
                print(
                    p,
                    *store(
                        ink(digit(d, 900, rot), 0.40, sd, unit=900, splat=0.7),
                        p,
                        a.height or 560,
                        color(a.color or 'red'),
                        0.30,
                        sd,
                    ),
                )
        return
    a.text = ' '.join((a.text or '').split())
    if not a.text:
        A.error('写要写的字，或者用 --digits')
    if HAND:
        a.text = a.text.upper()
    miss = [c for c in a.text if c != ' ' and not has(c)]
    if miss:
        sys.exit(
            '字库里没有这些字：'
            + ''.join(miss)
            + '。换个说法，或者用 --font 指一款有这些字的毛笔字体。(no brush strokes for these characters; pass --font)'
        )
    lay = parse(a.lay) if a.lay else auto(a.text, a.seed)
    if ''.join(x[0] for x in lay) != a.text.replace(' ', ''):
        sys.exit('--set 里的字和要写的字不一样')
    C, S = compose(lay, r['H'], a.seed)
    k = dict(seed=a.seed, splat=r['splat'], unit=r['unit'])
    k['dry'] = r['dry'] if a.dry is None else a.dry
    k['fray'] = r['fray'] if a.fray is None else a.fray
    o = ink(C, **k) if C.any() else np.zeros(C.shape, 'f4')
    if S:
        o = 1 - (1 - o) * (1 - strokes(S, C.shape, r['H'] * 0.86, **k))
    w, h = store(o, a.out, a.height or r['out'], color(a.color) if a.color else r['rgb'], r['var'], a.seed)
    print(
        json.dumps(
            dict(
                file=a.out,
                text=a.text,
                width=w,
                height=h,
                seed=a.seed,
                set=' '.join(f"{c}:{s},{g},{d},{t},{x}" for c, s, g, d, t, x in lay),
            ),
            ensure_ascii=False,
        )
    )
    print(
        f'''<img class="ink{dict(card=' l1',line=' l2').get(a.role,'')}" src="{'/'.join(os.path.abspath(a.out).split(os.sep)[-2:])}" width="{w}" height="{h}" alt="{a.text}">'''
    )


if __name__ == '__main__':
    main()
