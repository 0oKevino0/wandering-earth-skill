#!/usr/bin/env python3
"""用自己的照片或生成的图当房间：把图里那块屏校成正的 16:9，裁成 2:1，算好页面要的位置。

  python square_screen.py control.png --corners 812,430 1490,428 1494,812 809,815 -o mysite/plates/dock.webp --distance 6
四个角按 左上 右上 右下 左下 给，取屏幕发光的那一块，不要带边框；放大图来量，差两三个像素就会看出错位。
只适合本来就差不多正对镜头的屏。斜着的屏硬拉正，屋子会变形，换一张图更好。
屏幕前面不能有人或东西挡着：页面会把活的界面盖在上面。--distance 是估计的镜头到屏幕的米数，决定推进去的感觉。
需要：pip install numpy opencv-python-headless"""

import argparse, os, sys
import numpy as np, cv2

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错


def imr(p, f=1):
    return cv2.imdecode(np.fromfile(p, 'u1'), f)  # OpenCV 自己读写文件，在 Windows 上碰到中文路径会失败


def imw(p, x, q=()):
    cv2.imencode(os.path.splitext(p)[1], x, list(q))[1].tofile(p)


P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
P.add_argument('image')
P.add_argument('--corners', nargs=4, required=True)
P.add_argument('-o', '--out', required=True)
P.add_argument('--distance', type=float, default=6)
P.add_argument('--width', type=int, default=2400)
a = P.parse_args()
im = imr(a.image)
c = np.float32([[float(v) for v in p.split(',')] for p in a.corners])
if im is None:
    sys.exit('打不开 ' + a.image)
H, W = im.shape[:2]
e = lambda i, j: float(np.hypot(*(c[i] - c[j])))
w = (e(0, 1) + e(3, 2)) / 2
h = (e(0, 3) + e(1, 2)) / 2
x, y = c.mean(0)
if not 1.5 < w / h < 2.05:
    print(f'提醒：量出来的屏是 {w/h:.2f}:1，不是 16:9，会被压成 16:9')
lean = max(abs(c[0][1] - c[1][1]), abs(c[3][1] - c[2][1]), abs(c[0][0] - c[3][0]), abs(c[1][0] - c[2][0])) / w
if lean > 0.06:
    print('提醒：这块屏歪得比较多，校正以后屋子可能变形，看一眼成图')
s = min(1, (w * h / (w * w * 9 / 16)) ** 0.5)
w2 = w * s
h2 = w2 * 9 / 16
t = np.float32([[x - w2 / 2, y - h2 / 2], [x + w2 / 2, y - h2 / 2], [x + w2 / 2, y + h2 / 2], [x - w2 / 2, y + h2 / 2]])
M = cv2.getPerspectiveTransform(c, t)
o = cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_LANCZOS4)
m = cv2.warpPerspective(np.full((H, W), 255, 'u1'), M, (W, H))
cw, ch = (W, W / 2) if W / 2 <= H else (H * 2, H)
k = 1.0
while k > 0.5:  # 找一个不露黑边、又装得下整块屏的 2:1
    q, r = cw * k, ch * k
    X = min(max(0, (W - q) / 2), W - q)
    Y = min(max(0, (H - r) / 2, y + h2 / 2 + h2 * 0.25 - r), H - r, max(0, y - h2 / 2 - h2 * 0.25))
    b = [int(np.ceil(X)), int(np.ceil(Y)), int(X + q), int(Y + r)]
    if m[b[1] : b[3], b[0] : b[2]].min() > 250:
        break
    k -= 0.004
o = o[b[1] : b[3], b[0] : b[2]]
z = min(1, a.width / o.shape[1])
o = cv2.resize(o, (round(o.shape[1] * z), round(o.shape[0] * z)), interpolation=cv2.INTER_AREA) if z < 1 else o
hh, ww = o.shape[:2]
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
imw(a.out, o, [cv2.IMWRITE_WEBP_QUALITY, 84])
n = os.path.splitext(os.path.basename(a.out))[0]
S = [(t[0][0] - b[0]) * z / ww, (t[0][1] - b[1]) * z / hh, w2 * z / ww]
if not (0 <= S[0] and S[0] + S[2] <= 1 and 0 <= S[1]):
    print('提醒：裁完以后屏幕不完整，换一张四周留得更宽的图')
print(
    f"{a.out}  {ww}×{hh}\n贴进 plates.js 的 rooms：\n  {n}: {{ back: 'plates/{n}{os.path.splitext(a.out)[1]}', w: {ww}, h: {hh}, screen: [{S[0]:.6f}, {S[1]:.6f}, {S[2]:.6f}], d: {a.distance:g} }},"
)
if S[2] < 0.22:
    print('提醒：屏幕在图里偏小，推进去的时候背景会糊。屏宽占图宽三成左右最好')
