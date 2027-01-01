#!/usr/bin/env python3
"""打成一个静态网站，给 GitHub Pages 用。首页介绍这个 skill，英文在 /，中文在 /zh/；三个例子在 /club/、/film/、/tool/。
Build the static site for GitHub Pages: a home page in English (/) and Chinese (/zh/), with the three examples beside it.

  python tools/build_demo.py site
  python tools/build_demo.py site --url https://someone.github.io/wandering-earth-skill --repo https://github.com/someone/wandering-earth-skill
本地看 / to look at it locally：python -m http.server -d site

首页的版面在 tools/site/home.html，两种语言的文字在 tools/site/text.json，改字只改后面这个。"""

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(encoding='utf-8', errors='replace')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'tools', 'site')
SKILL = os.path.join(ROOT, 'skills', 'wandering-earth-ui')
NEW = os.path.join(SKILL, 'scripts', 'new_page.py')
PAGES = {  # 例子: (标题, 一句话)。搜索结果里显示的就是这两样，所以要写明白是例子、是虚构的
    'club': (
        'Example: a robotics club page in the style of The Wandering Earth 2',
        'Scroll from a construction yard into a live screen. The club is invented. Made with an open-source design skill for AI assistants.',
    ),
    'film': (
        '移山工坊：流浪地球风格的滚动影片',
        '七场戏，滚着看。用开源的流浪地球设计 skill 做的例子，非官方同人作品。',
    ),
    'tool': (
        '调度台：流浪地球风格的软件界面',
        '真正能操作的例子，车队和数据是虚构的。用开源的流浪地球设计 skill 做的，非官方同人作品。',
    ),
}
LANGS = {'en': ('en', ''), 'zh': ('zh-CN', 'zh/')}  # 语言: (html 里的写法, 在哪个文件夹)
esc = lambda s: html.escape(s, quote=True)


def head(title, text, url, path):
    """搜索和贴链接时用的标签：正式网址、标题、说明、图"""
    tags = [('og:type', 'website'), ('og:title', title), ('og:description', text)]
    out = ''.join(f'<meta property="{k}" content="{esc(v)}">\n' for k, v in tags)
    if url:
        out += (
            f'<link rel="canonical" href="{esc(url)}/{path}">\n<meta property="og:url" content="{esc(url)}/{path}">\n'
        )
        out += f'<meta property="og:image" content="{esc(url)}/cover.jpg">\n<meta name="twitter:card" content="summary_large_image">\n'
    return out


def also(url):
    """告诉搜索引擎，这一页还有另一种语言"""
    rows = [(code, folder) for code, folder in LANGS.values()] + [('x-default', '')]
    return ''.join(f'<link rel="alternate" hreflang="{c}" href="{esc(url)}/{f}">\n' for c, f in rows) if url else ''


def size(p):
    """webp 图的宽高，不用装 Pillow"""
    with open(p, 'rb') as f:
        b = f.read(64)
    i = 12
    kind = b[i : i + 4]
    if kind == b'VP8X':
        return 1 + int.from_bytes(b[24:27], 'little'), 1 + int.from_bytes(b[27:30], 'little')
    if kind == b'VP8L':
        n = int.from_bytes(b[21:25], 'little')
        return (n & 0x3FFF) + 1, (n >> 14 & 0x3FFF) + 1
    return int.from_bytes(b[26:28], 'little') & 0x3FFF, int.from_bytes(b[28:30], 'little') & 0x3FFF


def home(lang, words, url, repo):
    """一种语言的首页"""
    code, folder = LANGS[lang]
    up = '../' if folder else ''
    w = dict(words[lang], lang=code, up=up, name=esc(re.sub(r'^https?://[^/]+/', '', repo)))
    w['readme'] = esc(repo + ('/blob/main/README.zh-CN.md' if lang == 'zh' else ''))
    w['head'] = head(w['title'], w['description'], url, folder) + also(url)
    w['switch'] = ''.join(
        (
            f'<b aria-current="true" lang="{c}">{n}</b>'
            if k == lang
            else f'<a href="{up}{LANGS[k][1] or "./"}" hreflang="{c}" lang="{c}">{n}</a>'
        )
        for k, c, n in (('en', 'en', 'EN'), ('zh', 'zh-CN', '中文'))
    )
    w['examples'] = ''.join(
        f'<a href="{up}{k}/"><img data-src="{up}pic/{k}.webp" width="1440" height="{size(os.path.join(SITE, "pic", k + ".webp"))[1]}" alt=""><b>{t}</b><span>{d}</span></a>'
        for k, t, d in w['examples']
    )
    w['makes'] = ''.join(f'<tr><td>{t}</td><td>{d}</td></tr>' for t, d in w['makes'])
    w['questions'] = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in w['questions'])
    with open(os.path.join(SITE, 'home.html'), encoding='utf-8') as f:
        s = f.read()
    s = re.sub(r'\{\{size:(\w+)\}\}', lambda m: 'width="%d" height="%d"' % size(os.path.join(SITE, 'ink', w[m[1]])), s)
    return re.sub(r'\{\{(\w+)\}\}', lambda m: str(w[m[1]]), s)


def about(repo):
    """机器人社那一页最后加一块：这一页是怎么来的，skill 在哪"""
    return f'''<section class="after" id="about" data-nav="About">
  <header class="name"><p class="en">ABOUT THIS PAGE</p></header>
  <div>
    <div class="txt"><p class="lead">The club is invented. An AI assistant made the page by following the skill, looking at it and correcting it over several rounds.</p>
    <p>One small model of the robot was built from boxes. It turns on the screens as a wireframe, and stands in the yard as a machine taller than a mountain. There are <a href="../#examples">two more examples</a>.</p></div>
    <p class="acts"><a class="do" href="../">Get the skill</a><span>open source, <a href="{esc(repo)}">on GitHub</a></span></p>
  </div>
</section>
'''


def save(path, s):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('out')
    a.add_argument('--url', default='', help='网站地址，写进搜索和分享用的标签')
    a.add_argument('--repo', default='https://github.com/0oKevino0/wandering-earth-skill', help='仓库地址')
    a = a.parse_args()
    if os.path.exists(a.out) and os.listdir(a.out):
        sys.exit(a.out + ' 里已经有东西了，换一个空文件夹')
    run = lambda *k: subprocess.check_call([sys.executable, *k])
    url = re.sub(r'^https?://[^/]+', lambda m: m[0].lower(), a.url.rstrip('/'))  # 主机名统一小写，正式网址只有一种写法

    # 首页，两种语言
    with open(os.path.join(SITE, 'text.json'), encoding='utf-8') as f:
        words = json.load(f)
    pages = []
    for lang, (_, folder) in LANGS.items():
        pages.append(os.path.join(a.out, folder, 'index.html'))
        save(pages[-1], home(lang, words, url, a.repo))
    for name in ('ink', 'pic'):
        shutil.copytree(os.path.join(SITE, name), os.path.join(a.out, name))
    A = os.path.join(SKILL, 'assets')
    used = ''.join(open(p, encoding='utf-8').read() for p in pages)
    os.makedirs(os.path.join(a.out, 'plates'))
    for f in sorted(set(re.findall(r'plates/([\w-]+\.(?:webp|png))', used))):
        shutil.copy(os.path.join(A, 'plates', f), os.path.join(a.out, 'plates'))
    os.makedirs(os.path.join(a.out, 'kit'))
    for f in ('film.css', 'film.js', 'fonts.css'):
        shutil.copy(os.path.join(A, 'kit', f), os.path.join(a.out, 'kit'))
    shutil.copytree(os.path.join(A, 'kit', 'fonts'), os.path.join(a.out, 'kit', 'fonts'))
    run(
        os.path.join(SKILL, 'scripts', 'subset_font.py'),
        '--out',
        os.path.join(a.out, 'kit', 'fonts', 'hei-500.woff2'),
        *pages,
    )

    # 三个例子
    for example, (title, text) in PAGES.items():
        tmp = a.out.rstrip('/\\') + '-' + example
        shutil.rmtree(tmp, ignore_errors=True)
        run(NEW, tmp, '--from', example)
        page = os.path.join(tmp, 'index.html')
        with open(page, encoding='utf-8') as f:
            s = f.read()
        s = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}</title>', s, count=1, flags=re.S)
        s = re.sub(r'<meta name="description"[^>]*>\n?', '', s)
        s = s.replace(
            '</head>',
            f'<meta name="description" content="{esc(text)}">\n' + head(title, text, url, example + '/') + '</head>',
            1,
        )
        if example == 'club':
            at = s.index('<script src="plates/plates.js">')
            s = s[:at] + about(a.repo) + s[at:]
        if example == 'film':
            s = s.replace(
                '<dl><dt>设计与画面</dt>',
                '<dl><dt>怎么做的</dt><dd><a href="../zh/">流浪地球设计 skill，开源</a></dd><dt>设计与画面</dt>',
                1,
            )
        save(page, s)
        run(NEW, '--subset', tmp)
        run(NEW, '--prune', tmp)
        shutil.copytree(tmp, os.path.join(a.out, example))
        shutil.rmtree(tmp)
    shutil.copyfile(os.path.join(ROOT, 'docs', 'cover.jpg'), os.path.join(a.out, 'cover.jpg'))
    open(os.path.join(a.out, '.nojekyll'), 'w').close()
    if url:
        paths = [f for _, f in LANGS.values()] + [k + '/' for k in PAGES]
        save(
            os.path.join(a.out, 'sitemap.xml'),
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + ''.join(f'<url><loc>{esc(url)}/{p}</loc></url>\n' for p in paths)
            + '</urlset>\n',
        )
    n = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(a.out) for f in fs)
    print(f'{a.out} 好了，一共 {n / 1048576:.1f} MB')


if __name__ == '__main__':
    main()
