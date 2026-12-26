#!/usr/bin/env python3
"""把中文字体切到只剩页面用到的字，省流量。套件自带的 hei-500.woff2 是思源黑体 Medium 的 4135 个常用字和标点（570 KB），不切也能直接用。

  python new_page.py --subset mysite                      # 平时用这一条，它会调用本脚本
  python subset_font.py --out mysite/kit/fonts/hei-500.woff2 mysite/index.html mysite/boards.js
  python subset_font.py --out … --font NotoSansSC-Medium.ttf …   # 用到生僻字时，换成完整的字体文件

页面里会出现用户输入、接口数据这类事先不知道的字，就不要切，留着整份。文字改过要重切：缺的字会掉到别的字体上，粗细一眼就不对。
完整字体的来源：npm i @fontsource/noto-sans-sc 以后的 files/noto-sans-sc-chinese-simplified-500-normal.woff2（7946 个字，SIL OFL 1.1），或 Google Fonts 的 Noto Sans SC Medium。
需要：pip install fonttools brotli"""

import argparse, html, os, re, sys

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错
HERE = os.path.dirname(os.path.abspath(__file__))
OWN = os.path.join(HERE, '..', 'assets', 'kit', 'fonts', 'hei-500.woff2')


def shown(p):
    """页面真正会显示的字。注释不算，不然代码里的中文说明也要占字体"""
    s = re.sub(r'<!--.*?-->|/\*.*?\*/', ' ', open(p, encoding='utf-8', errors='ignore').read(), flags=re.S)
    return html.unescape(re.sub(r'(?m)(^|[\s;{}])//.*$', r'\1', s))


def main():
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    P.add_argument('--out', required=True)
    P.add_argument('--font', default=OWN)
    P.add_argument('--text', default='')
    P.add_argument('pages', nargs='*')
    a = P.parse_args()
    from fontTools import subset
    from fontTools.ttLib import TTFont

    txt = a.text + ''.join(shown(p) for p in a.pages)
    want = {ord(c) for c in txt if ord(c) >= 0x2010 or c in '·×÷±°'} | {
        ord(c) for c in '，。、；：？！…—～·“”‘’（）《》％'
    }
    f = TTFont(a.font)
    have = set(f.getBestCmap())
    miss = sorted(want - have)
    o = subset.Options()
    o.flavor = 'woff2'
    o.layout_features = ['*']
    o.notdef_outline = True
    s = subset.Subsetter(o)
    s.populate(unicodes=want & have)
    s.subset(f)
    f.flavor = 'woff2'
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    f.save(a.out)
    print(f'{a.out}  {len(want&have)} 个字，{os.path.getsize(a.out)//1024} KB')
    miss = [chr(c) for c in miss if c >= 0x2E80 or c in (0x2103,)]
    if miss:
        print(
            '字体里没有这些字，会用系统字体顶上：'
            + ''.join(miss)
            + '\n用 --font 给一份完整的思源黑体 Medium 再切一次（来源见脚本开头）。'
        )


if __name__ == '__main__':
    main()
