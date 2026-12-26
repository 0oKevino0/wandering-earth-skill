#!/usr/bin/env python3
"""取太空场景要用的贴图：python textures.py [放到哪，默认 tex]
地球四张来自 npm 包 three-globe（MIT，影像出自 NASA 的公有领域图）；月球两张由 moon_tex.py 当场生成。
下不来就手动装：npm pack three-globe，解开后把 example/img/ 里的四个文件放进 tex/，再跑一次本脚本。"""

import io, os, sys, subprocess, tarfile, urllib.request

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错
if {'-h', '--help'} & set(sys.argv):
    print(__doc__)
    sys.exit()
D = sys.argv[1] if len(sys.argv) > 1 else 'tex'
os.makedirs(D, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
NEED = ['earth-blue-marble.jpg', 'earth-night.jpg', 'earth-topology.png', 'earth-water.png']
miss = [f for f in NEED if not os.path.exists(os.path.join(D, f))]
if miss:
    url = 'https://registry.npmjs.org/three-globe/-/three-globe-2.45.7.tgz'
    print('下载', url, flush=True)
    try:
        t = tarfile.open(fileobj=io.BytesIO(urllib.request.urlopen(url, timeout=120).read()))
    except Exception as e:
        sys.exit(f'没下成：{e}\n{__doc__}')
    for f in miss:
        open(os.path.join(D, f), 'wb').write(t.extractfile('package/example/img/' + f).read())
        print('放好', f)
if not os.path.exists(os.path.join(D, 'moon_h.png')):
    r = subprocess.run(
        [sys.executable, os.path.join(HERE, 'moon_tex.py')], env=dict(os.environ, WE_TEX=os.path.abspath(D))
    )
    r.returncode and sys.exit('月球贴图没生成')
    print('放好 moon_a.jpg moon_h.png')
