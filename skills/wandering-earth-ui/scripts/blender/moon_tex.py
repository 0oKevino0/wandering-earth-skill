"""月球贴图：环形山、辐射纹、月海的大块明暗全是生成的，没有用任何现成的月面图。python moon_tex.py
画月球背面足够；正面的月海形状不会和真的一样，要真的就用 NASA 的 CGI Moon Kit（公有领域）自己换掉 moon_a.jpg。"""

import os, numpy as np, cv2, math

TEX = os.environ.get('WE_TEX', 'tex') + '/'
os.makedirs(TEX, exist_ok=True)


def imw(p, x, q=()):
    cv2.imencode(os.path.splitext(p)[1], x, list(q))[1].tofile(p)


W, H = 4096, 2048
rs = np.random.RandomState(11)


def cloud(ks):  # 左右接得上的低频噪声
    o = np.zeros((256, 512), 'f4')
    for k, a in ks:
        n = rs.rand(k, 2 * k).astype('f4')
        n = np.hstack([n[:, -2:], n, n[:, :2]])
        q = cv2.resize(n, (int(512 * (2 * k + 4) / (2 * k)), 256), interpolation=cv2.INTER_CUBIC)
        c = 512 // k
        o += a * q[:, c : c + 512]
    return o


sea = np.clip((cloud(((8, 0.50), (17, 0.30), (36, 0.20))) - 0.50) / 0.20, 0, 1)
alb = (
    0.575 - 0.21 * sea * (0.75 + 0.5 * cloud(((12, 0.6), (30, 0.4)))) + 0.13 * (cloud(((7, 0.5), (18, 0.5))) - 0.5)
)  # 高地灰，几片月海压暗
alb = cv2.resize(alb, (W, H), interpolation=cv2.INTER_CUBIC)
alb = cv2.GaussianBlur(alb, (0, 0), 9)
q = np.clip((np.abs(np.linspace(-1, 1, H)) - 0.86) / 0.08, 0, 1)[:, None]
alb = alb * (1 - q) + 0.60 * q
hgt = np.zeros((H, W), 'f4')
ray = np.zeros((H, W), 'f4')


def stamp(lon, lat, r, depth, fresh):
    cx = (lon / (2 * math.pi) + 0.5) * W
    cy = (0.5 - lat / math.pi) * H
    py = r / math.pi * H
    px = min(W * 0.45, py / max(0.08, math.cos(lat)))
    k = 9 if fresh else 1.9
    x0, x1 = int(cx - px * k) - 1, int(cx + px * k) + 2
    y0, y1 = max(0, int(cy - py * k) - 1), min(H, int(cy + py * k) + 2)
    if y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype('f4')
    u = (xx - cx) / px
    v = (yy - cy) / py
    d = np.sqrt(u * u + v * v)
    X = np.mod(np.arange(x0, x1), W)
    prof = np.where(d < 1, -1 + 1.15 * d**2.6, np.clip(0.15 * np.exp(-(d - 1) * 3.2), 0, 1))
    prof = np.maximum(prof, -0.78) * depth
    if r > 0.02:
        prof += 0.35 * depth * np.exp(-((d / 0.16) ** 2))
    hgt[np.ix_(np.arange(y0, y1), X)] += np.where(d < 1.9, prof, 0)
    if fresh:
        a = np.arctan2(v, u)
        n = rs.randint(9, 18)
        ph = rs.rand(n) * 6.28
        am = rs.rand(n)
        s = sum(m * np.exp(-(((np.angle(np.exp(1j * (a - p)))) / (0.035 + 0.05 * m)) ** 2)) for p, m in zip(ph, am))
        ray[np.ix_(np.arange(y0, y1), X)] += (
            np.clip(s * np.exp(-d / 3.6) + 1.0 * np.exp(-((d / 1.5) ** 2)), 0, 1.4) * 0.55
        )


N = 110000
r = 0.0011 * (rs.rand(N) + 1e-5) ** (-1 / 1.95)
r = np.clip(r, 0.0011, 0.060)
o = np.argsort(-r)
lat = np.arcsin(2 * rs.rand(N) - 1)
lon = rs.rand(N) * 2 * math.pi - math.pi
for i in o:
    m = alb[int((0.5 - lat[i] / math.pi) * (H - 1)), int((lon[i] / (2 * math.pi) + 0.5) * (W - 1))]
    if m < 0.42 and rs.rand() < 0.80 and r[i] > 0.0022:
        continue
    stamp(lon[i], lat[i], r[i], min(1, r[i] * 42) * (0.75 + 0.5 * rs.rand()), (r[i] > 0.0045 and rs.rand() < 0.0016))
for lo, la, rr in ((-0.19, -0.75, 0.024), (-0.35, 0.17, 0.026), (-0.66, 0.14, 0.012), (0.75, -0.16, 0.011)):
    stamp(lo, la, rr, 1, True)  # a few bright rayed craters
n = sum(
    cv2.resize(rs.rand(8 * 2**k, 16 * 2**k).astype('f4'), (W, H), interpolation=cv2.INTER_CUBIC) * 0.5**k
    for k in range(8)
)
n = (n - n.min()) / np.ptp(n)
hgt += (n - 0.5) * 0.55 * np.clip((alb - 0.30) * 4, 0.15, 1)
a = np.clip(alb * 0.95 + 0.02, 0, 1)
a = np.clip((a - 0.52) * 1.9 + 0.46, 0.10, 1) * (0.74 + 0.52 * n) + ray * 0.30
a = np.clip(a, 0, 1)
h = (hgt - hgt.min()) / np.ptp(hgt)
imw(TEX + 'moon_h.png', (h * 65535).astype('u2'))
imw(TEX + 'moon_a.jpg', (a * 235).astype('u1'), [1, 92])
print(alb.min(), alb.max(), hgt.min(), hgt.max())
