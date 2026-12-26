#!/usr/bin/env python3
"""把例子打成一个静态网站，给 GitHub Pages 用。首页是英文的机器人社招新页，/film/ 是七场戏的中文影片，/tool/ 是能操作的调度台。
Build the examples into one static site: the English robotics-club page at the root, the seven-scene film and the dispatch tool beside it.

  python tools/build_demo.py site
  python tools/build_demo.py site --url https://someone.github.io/wandering-earth-skill --repo https://github.com/someone/wandering-earth-skill
本地看：python -m http.server -d site"""

import argparse
import html
import os
import shutil
import subprocess
import sys

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(encoding='utf-8', errors='replace')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = os.path.join(ROOT, 'skills', 'wandering-earth-ui', 'scripts', 'new_page.py')
PAGES = {  # 文件夹: (哪个例子, 标题, 一句话)
    '': (
        'club',
        'Build it: a page in the style of The Wandering Earth 2',
        'Scroll from a construction yard into a live screen. Made with an open-source skill for AI assistants. Unofficial fan project.',
    ),
    'film': (
        'film',
        '移山工坊：流浪地球风格的滚动影片',
        '七场戏，滚着看。用一个开源的 AI 设计 skill 做的，非官方同人作品。',
    ),
    'tool': (
        'tool',
        '调度台：流浪地球风格的软件界面',
        '真正能操作的例子。用一个开源的 AI 设计 skill 做的，非官方同人作品。',
    ),
}


def head(title, text, url, folder):
    """贴链接时显示的标题和图"""
    e = lambda s: html.escape(s, quote=True)
    tags = [('og:type', 'website'), ('og:title', title), ('og:description', text)]
    out = ''.join(f'<meta property="{k}" content="{e(v)}">\n' for k, v in tags)
    if url:
        out += f'<meta property="og:url" content="{e(url)}/{folder + "/" if folder else ""}">\n<meta property="og:image" content="{e(url)}/cover.jpg">\n<meta name="twitter:card" content="summary_large_image">\n'
    return out


def about(repo):
    """首页最后加一块：这一页是怎么来的，另外两个例子在哪"""
    get = (
        f'<p class="acts"><a class="do" href="{html.escape(repo, quote=True)}">Get the skill on GitHub</a><span>code under MIT, pictures free for non-commercial use</span></p>'
        if repo
        else ''
    )
    return f'''<section class="after" id="about" data-nav="About">
  <header class="name"><p class="en">ABOUT THIS PAGE</p></header>
  <div>
    <div class="txt"><p class="lead">The club is invented. An AI assistant made the page by following the skill, looking at it and correcting it over several rounds.</p>
    <p>One small model of the robot was built from boxes. It turns on the screens as a wireframe, and stands in the yard as a machine taller than a mountain. Two more examples, in Chinese: <a href="film/">a seven-scene film</a> and <a href="tool/">a dispatch desk you can operate</a>.</p></div>
    {get}
  </div>
</section>
'''


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('out')
    a.add_argument('--url', default='', help='网站地址，写进分享卡片')
    a.add_argument('--repo', default='', help='仓库地址，首页最后的按钮指到这里')
    a = a.parse_args()
    if os.path.exists(a.out) and os.listdir(a.out):
        sys.exit(a.out + ' 里已经有东西了，换一个空文件夹')
    run = lambda *k: subprocess.check_call([sys.executable, NEW, *k])
    for folder, (example, title, text) in PAGES.items():
        tmp = a.out.rstrip('/\\') + '-' + example
        shutil.rmtree(tmp, ignore_errors=True)
        run(tmp, '--from', example)
        page = os.path.join(tmp, 'index.html')
        with open(page, encoding='utf-8') as f:
            s = f.read()
        s = s.replace('</head>', head(title, text, a.url.rstrip('/'), folder) + '</head>', 1)
        if example == 'club':
            at = s.index('<script src="plates/plates.js">')
            s = s[:at] + about(a.repo) + s[at:]
        with open(page, 'w', encoding='utf-8', newline='\n') as f:
            f.write(s)
        run('--subset', tmp)
        run('--prune', tmp)
        shutil.copytree(tmp, os.path.join(a.out, folder), dirs_exist_ok=True)
        shutil.rmtree(tmp)
    cover = os.path.join(ROOT, 'docs', 'cover.jpg')
    if os.path.exists(cover):
        shutil.copyfile(cover, os.path.join(a.out, 'cover.jpg'))
    open(os.path.join(a.out, '.nojekyll'), 'w').close()
    size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(a.out) for f in fs)
    print(f'{a.out} 好了，一共 {size / 1048576:.1f} MB')


if __name__ == '__main__':
    main()
