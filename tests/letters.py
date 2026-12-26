#!/usr/bin/env python3
"""把每个字母、数字、标点和重音都写一遍：Python 写一遍，浏览器里的 brush.js 再写一遍，有一个写空了就算失败。
Write every character with both versions of the brush, and fail if any of them comes out empty.

  python tests/letters.py out        # out/python.webp 和 out/browser.png 是写出来的样子，改过笔画以后要看这两张图"""

import json, os, shutil, sys

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(encoding='utf-8', errors='replace')
SKILL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'skills', 'wandering-earth-ui')
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
import brush
from _browser import launch, quiet, serve

out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'letters')
os.makedirs(os.path.join(out, 'kit', 'fonts'), exist_ok=True)
every = list(brush._letters())
plain = [c for c in every if ord(c) < 0x300]
marks = ['ÁÀÂÃÄÅČÇĂŻĀ'[k] for k in range(11)]
lines = [''.join(plain[k : k + 14]) for k in range(0, len(plain), 14)] + [''.join(marks), '第4号井']
bad = [c for c in every if ord(c) >= 0x300 and not any(c in brush.unicodedata.normalize('NFD', m) for m in marks)]
bad = [f'重音 U+{ord(c):04X} 没有试到' for c in bad]

# Python
H = 220
rows = []
for k, t in enumerate(lines):
    C, S = brush.compose(brush.auto(t, 3), H, 3)
    o = brush.ink(C, 0.28, 3, 0.4, 0.5) if C.any() else np.zeros(C.shape, 'f4')
    o = np.maximum(o, brush.strokes(S, C.shape, H * 0.86, 0.28, 3, 0.4, 0.5)) if S else o
    rows.append(o)
    for c in t:
        n = len(brush.byhand(c) or [0])
        if n > 1:
            st = [(X + H, Y + H, r, q) for X, Y, r, q in brush.hand(c, H)]
            a = brush.strokes(st, (2 * H, 2 * H), H, 0.28, 3, 0, 0.5)
            if a.mean() < 0.002:
                bad.append(f'Python 把 {c} 写空了')
w = max(r.shape[1] for r in rows)
img = np.vstack([np.pad(r, ((0, 0), (0, w - r.shape[1]))) for r in rows])
Image.fromarray((255 - img * 235).astype('u1')).save(os.path.join(out, 'python.webp'), quality=88)

# 浏览器
shutil.copy(os.path.join(SKILL, 'assets', 'kit', 'brush.js'), os.path.join(out, 'kit'))
shutil.copy(os.path.join(SKILL, 'scripts', 'fonts', 'zhi-mang-xing.woff2'), os.path.join(out, 'kit', 'fonts'))
with open(os.path.join(out, 'index.html'), 'w', encoding='utf-8') as f:
    f.write('<!doctype html><meta charset="utf-8"><body style="background:#fff"><script src="kit/brush.js"></script>')
url, stop = serve(out)
err = []
with sync_playwright() as p:
    b = launch(p)
    g = b.new_page(viewport={'width': 1500, 'height': 900})
    quiet(g, err)
    g.goto(url)
    empty = g.evaluate(
        """async ([lines, one]) => {
          const ink = c => { const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
                             let n = 0; for (let i = 3; i < d.length; i += 4) n += d[i] > 99; return n; };
          for (const t of lines) {
            const c = await Brush.write(t, { role: 'line', rgb: [20, 20, 20] });
            c.style.cssText = 'display:block;height:96px;margin:6px'; document.body.append(c);
          }
          const bad = [];
          for (const t of one) if (ink(await Brush.write(t, { role: 'line', H: 160, splat: 0 })) < 60) bad.push(t);
          return bad;
        }""",
        [lines, plain + marks],
    )
    g.screenshot(path=os.path.join(out, 'browser.png'), full_page=True)
    b.close()
stop()
bad += [f'浏览器把 {c} 写空了' for c in empty] + err
print(
    json.dumps(
        dict(
            python=os.path.join(out, 'python.webp'),
            browser=os.path.join(out, 'browser.png'),
            characters=len(plain) + len(marks),
        ),
        ensure_ascii=False,
    )
)
sys.exit('\n'.join(bad) if bad else 0)
