#!/usr/bin/env python3
"""开一个新页面：把零件、图、字体和一个例子放进同一个文件夹，双击 index.html 或用本地服务器就能看。

python new_page.py mysite --from single        # single 一间房加一块屏（从这里改起）；tunnel 大厅加两块屏；film 完整影片；club 三场戏加正文，英文，机器人社招新；tool 真正拿来用的软件界面
python new_page.py --subset mysite             # 文字写完以后：中文字体切到只剩用到的字（570 KB → 几十 KB）
python new_page.py --prune mysite              # 交付之前：删掉没用到的图和字
python new_page.py --inline mysite -o page.html  # 打成一个独立的 html（只能交一个文件时用）"""

import argparse, os, re, shutil, sys, base64, mimetypes, json, subprocess

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, '..', 'assets')


def cp(src, dst):
    """只复制内容，不复制权限：skill 文件夹可能是只读的，复制出来的要能改"""
    for r, _, fs in os.walk(src):
        d = os.path.normpath(os.path.join(dst, os.path.relpath(r, src)))
        os.makedirs(d, exist_ok=True)
        for f in fs:
            shutil.copyfile(os.path.join(r, f), os.path.join(d, f))


def new(dst, src):
    if os.path.exists(dst) and os.listdir(dst):
        sys.exit(dst + ' 里已经有东西了，换一个空文件夹')
    for d in ('kit', 'plates', 'ink', 'lines'):
        cp(os.path.join(A, d), os.path.join(dst, d))
    cp(os.path.join(A, src), dst)
    print(
        dst,
        (
            '好了。先改 index.html 里的字和场景，再改 boards.js 里的屏幕。'
            if src != 'tool'
            else '好了。先改 index.html 里的状态表 S 和数据 D，再改面板。'
        ),
    )


def files(d):
    return [os.path.relpath(os.path.join(r, f), d).replace(os.sep, '/') for r, _, fs in os.walk(d) for f in fs]


def used(d):
    """页面和它加载的脚本、样式里提到的文件。数字图按前缀整组保留"""
    al = files(d)
    keep = {'index.html'}
    todo = ['index.html']
    txt = ''
    while todo:
        f = todo.pop()
        s = (
            open(os.path.join(d, f), encoding='utf-8', errors='ignore').read()
            if f.endswith(('.html', '.js', '.css'))
            else ''
        )
        if f.startswith('kit/') and f.endswith('.js') or f == 'lines/map.js':
            s = ' '.join(re.findall(r"'[\w./-]+\.(?:webp|png|jpg|js|woff2)'", s))
        txt += s if len(s) < 400000 else ''
        base = os.path.dirname(f)
        for g in al:
            if g in keep:
                continue
            rel = os.path.relpath(g, base).replace(os.sep, '/') if base else g
            if re.search(r'(?<![\w-])' + re.escape(g) + r'(?![\w-])', s) or f.endswith('.css') and rel in s:
                keep.add(g)
                todo.append(g)
    for pre in re.findall(r'data-days="([^"]+)"', txt):
        keep |= {g for g in al if g.startswith(pre)}
    pic = [g for g in al if g.startswith(('ink/', 'lines/', 'plates/')) and g.endswith(('.webp', '.png', '.jpg'))]
    for t in re.findall(r'(?:ink|lines|plates)/[\w./-]*\$\{[^`]*?(?=[`])', txt):
        keep |= {
            g for g in pic if re.fullmatch(r'[\w-]+'.join(map(re.escape, re.split(r'\$\{[^}]*\}', t))), g)
        }  # 模板字符串拼的路径：`lines/${名字}-w.webp`
    glued = {m[1] for m in re.finditer(r"""['"`](ink|lines|plates)/[\w-]*['"`]\s*\+""", txt)}
    word = (
        set(re.findall(r"""['"]([\w-]{3,})['"]""", txt)) if glued else ()
    )  # 用加号拼的认不出路径，名字作为一个词出现过就留着
    keep |= {
        g
        for g in pic
        if g.split('/')[0] in glued and re.sub(r'(-top)?-[wr]$', '', os.path.splitext(os.path.basename(g))[0]) in word
    }
    names = set(re.findall(r'data-room="([\w-]+)"', txt))
    p = os.path.join(d, 'plates/plates.js')
    if names and os.path.exists(p):
        ps = open(p, encoding='utf-8').read()
        drop = set()
        for m in re.finditer(r"([\w-]+):\s*\{[^{}]*?back:\s*'([^']+)'(?:,\s*front:\s*'([^']+)')?", ps):
            if m[1] not in names:
                drop |= {x for x in m.groups()[1:] if x}
        keep -= drop
    return {g for g in keep if os.path.exists(os.path.join(d, g))} | {g for g in al if '/OFL' in g}


def prune(d):
    k = used(d)
    n = 0
    for f in files(d):
        if f not in k:
            n += os.path.getsize(os.path.join(d, f))
            os.remove(os.path.join(d, f))
    for r, ds, fs in os.walk(d, topdown=False):
        if r != d and not os.listdir(r):
            os.rmdir(r)
    print(f'留下 {len(k)} 个文件，删掉 {n//1024} KB。所有场景再看一遍，确认没有缺图。')


def inline(d, out):
    """图片、字体、脚本全部变成页面里的文字"""
    uri = (
        lambda p: f"data:{mimetypes.guess_type(p)[0] or 'application/octet-stream'};base64,"
        + base64.b64encode(open(os.path.join(d, p), 'rb').read()).decode()
    )
    mimetypes.add_type('image/webp', '.webp')
    mimetypes.add_type('font/woff2', '.woff2')
    h = open(os.path.join(d, 'index.html'), encoding='utf-8').read()
    k = used(d)

    def css(m):
        p = m[1]
        s = open(os.path.join(d, p), encoding='utf-8').read()
        b = os.path.dirname(p)
        return (
            '<style>'
            + re.sub(
                r'url\((?!data:|#)["\']?([^)"\']+)["\']?\)',
                lambda q: (
                    f"url({uri(os.path.normpath(os.path.join(b,q[1])).replace(os.sep,'/'))})"
                    if os.path.exists(os.path.join(d, b, q[1]))
                    else q[0]
                ),
                s,
            )
            + '</style>'
        )

    h = re.sub(r'<link rel="stylesheet" href="([^"]+)">', css, h)
    img = {p: uri(p) for p in sorted(k) if p.endswith(('.webp', '.png', '.jpg'))}
    js = (
        lambda m: '<script>'
        + open(os.path.join(d, m[1]), encoding='utf-8').read().replace('</script', '<\\/script')
        + '</script>'
    )
    h = re.sub(r'<script src="([^"]+)"></script>', js, h)
    h = re.sub(
        r'(?<!data-)src="((?:plates|ink|lines)/[^"]+)"', lambda m: f'src="{img[m[1]]}"' if m[1] in img else m[0], h
    )
    for bf in (
        'kit/fonts/zhi-mang-xing.woff2',
        'kit/fonts/protest-revolution.woff2',
    ):  # 用了 brush.js 的页面，字体也带上
        if bf in k and bf in h:
            h = h.replace(bf, uri(bf))
    h = h.replace('</head>', '<script>window.ASSETS=' + json.dumps(img) + '</script></head>', 1)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(h)
    print(out, len(h.encode()) // 1024, 'KB')


def subset(d):
    fs = [f for f in files(d) if f.endswith('.html') or f.endswith('.js') and not f.startswith(('plates/', 'lines/'))]
    subprocess.check_call(
        [sys.executable, os.path.join(HERE, 'subset_font.py'), '--out', os.path.join(d, 'kit/fonts/hei-500.woff2')]
        + [os.path.join(d, f) for f in fs]
    )


if __name__ == '__main__':
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    P.add_argument('dir')
    P.add_argument('--from', dest='src', choices=('single', 'tunnel', 'film', 'club', 'tool'), default='single')
    P.add_argument('--prune', action='store_true')
    P.add_argument('--inline', action='store_true')
    P.add_argument('--subset', action='store_true')
    P.add_argument('-o', '--out', default='page.html')
    a = P.parse_args()
    prune(a.dir) if a.prune else inline(a.dir, a.out) if a.inline else subset(a.dir) if a.subset else new(a.dir, a.src)
