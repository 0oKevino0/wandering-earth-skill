#!/usr/bin/env python3
"""真切一遍：用切片软件自带的真机配置切每一件，打印时间、用料、警告。需要 PrusaSlicer（Linux：apt install prusa-slicer）。
  python slice_print.py lamp                         # wekit 写出来的文件夹，料和填充照 model.json
  python slice_print.py a.stl --stuff PETG --infill 15
  python slice_print.py lamp --printer mk4           # ender3（默认）、mk4、mk3s、mini，或者配置里的全名
  python slice_print.py --list Creality              # 看某一家有哪些机型
  python slice_print.py lamp --only 台地 号牌
切出来的 .gcode 和 .ini 留在 lamp/gcode/。这一步没有警告不等于一定打得好，只说明切片软件挑不出毛病。换了自己的机器，用自己的切片软件再切一遍，不要直接用这里的 gcode。"""

import argparse, glob, json, os, re, shutil, subprocess, sys

for _s in (sys.stdout, sys.stderr):
    getattr(_s, 'reconfigure', lambda **k: 0)(
        encoding='utf-8', errors='replace'
    )  # Windows 默认不是 UTF-8，不改这里一输出中文就报错
SHORT = {
    'ender3': (
        'Creality',
        'Creality Ender-3 (0.4 mm nozzle)',
        '0.20 mm NORMAL (0.4 mm nozzle) @CREALITY',
        'Generic {} @CREALITY',
    ),
    'mk4': (
        'PrusaResearch',
        'Original Prusa MK4 Input Shaper 0.4 nozzle',
        '0.20mm SPEED @MK4IS 0.4',
        'Generic {} @PGIS',
    ),
    'mk3s': ('PrusaResearch', 'Original Prusa i3 MK3S & MK3S+', '0.20mm QUALITY @MK3', 'Generic {}'),
    'mini': ('PrusaResearch', 'Original Prusa MINI & MINI+', '0.20mm QUALITY @MINI', 'Generic {}'),
}
DROP = 'compatible_printers_condition compatible_prints_condition renamed_from printer_notes filament_notes notes thumbnails compatible_printers compatible_prints printer_vendor printer_variant printer_model default_print_profile default_filament_profile'.split()


def home():
    for d in (
        os.environ.get('PRUSA_PROFILES', ''),
        '/usr/share/PrusaSlicer/profiles',
        '/Applications/PrusaSlicer.app/Contents/Resources/profiles',
        '/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/Resources/profiles',
        r'C:\Program Files\Prusa3D\PrusaSlicer\resources\profiles',
    ):
        if d and os.path.isdir(d):
            return d
    sys.exit('没找到 PrusaSlicer 的配置文件夹；用环境变量 PRUSA_PROFILES 指给它')


def program():
    for p in (
        'prusa-slicer',
        'PrusaSlicer',
        'prusa-slicer-console',
        '/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer',
        '/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer',
        r'C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer-console.exe',
    ):
        if shutil.which(p) or os.path.exists(p):
            return shutil.which(p) or p
    sys.exit('没装 PrusaSlicer。只做了 inspect_print.py 的话，照实说没有切过。')


def load(f):
    S = {}
    c = None
    for l in open(f, encoding='utf8'):
        m = re.match(r'\[(.+)\]\s*$', l)
        if m:
            c = S.setdefault(m[1], {})
            continue
        if c is None or l.startswith('#') or '=' not in l:
            continue
        k, v = l.rstrip('\n').split('=', 1)
        c[k.strip()] = v.strip()
    return S


def flat(S, kind, name):
    q = S.get(f'{kind}:{name}')
    o = {}
    if q is None:
        sys.exit(f'配置里没有 {kind}:{name}。用 --list 看有哪些')
    for p in [x.strip() for x in q.get('inherits', '').split(';') if x.strip()]:
        o.update(flat(S, kind, p))
    o.update({k: v for k, v in q.items() if k != 'inherits'})
    return o


def secs(t):
    m = re.match(r'(?:(\d+)d )?(?:(\d+)h )?(?:(\d+)m )?(?:(\d+)s)?', t)
    return sum(int(a or 0) * b for a, b in zip(m.groups(), (86400, 3600, 60, 1)))


if __name__ == '__main__':
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    P.add_argument('what', nargs='*')
    P.add_argument('--printer', default='ender3')
    P.add_argument('--stuff', default='PLA')
    P.add_argument('--infill', type=int, default=15)
    P.add_argument('--walls', type=int, default=3)
    P.add_argument('--only', nargs='*')
    P.add_argument('--list', metavar='厂家')
    P.add_argument('--print-profile')
    P.add_argument('--filament-profile', help='用 {} 代替料的名字')
    a = P.parse_args()
    D = home()
    if a.list:
        print(
            '\n'.join(
                sorted(
                    k
                    for k in load(f'{D}/{a.list}.ini')
                    if '*' not in k and k.startswith(('printer:', 'print:0.20', 'filament:Generic P'))
                )
            )
        )
        sys.exit()
    ven, pr, pt, fl = SHORT.get(a.printer) or next(
        (
            (os.path.basename(f)[:-4], a.printer, a.print_profile, a.filament_profile)
            for f in glob.glob(D + '/*.ini')
            if f'[printer:{a.printer}]' in open(f, encoding='utf8').read()
        ),
        (None,) * 4,
    )
    if not ven:
        sys.exit('没有这台机器：' + a.printer)
    if not pt or not fl:
        sys.exit('这台机器还要给 --print-profile 和 --filament-profile，用 --list ' + ven + ' 看名字')
    S = load(f'{D}/{ven}.ini')
    J = []
    for w in a.what:
        if os.path.isdir(w):
            for p in json.load(open(w + '/model.json', encoding='utf-8'))['parts']:
                if p['printed'] and (not a.only or p['name'] in a.only):
                    J.append(
                        (
                            f"{w}/print/{p['name']}.stl",
                            p['name'],
                            p['stuff'],
                            p['infill'],
                            len(p['at']),
                            p.get('brim', 0),
                            w + '/gcode',
                        )
                    )
        else:
            J.append(
                (
                    w,
                    os.path.splitext(os.path.basename(w))[0],
                    a.stuff,
                    a.infill,
                    1,
                    0,
                    os.path.join(os.path.dirname(w) or '.', 'gcode'),
                )
            )
    T = 0
    G = {}
    W = 0
    X = program()
    print(pr)
    for f, n, stuff, inf, cnt, brim, out in J:
        os.makedirs(out, exist_ok=True)
        o = {}
        [o.update(flat(S, k, v)) for k, v in (('printer', pr), ('print', pt), ('filament', fl.format(stuff)))]
        [o.pop(k, None) for k in DROP]
        o.update(
            binary_gcode='0',
            fill_density=f'{inf}%',
            perimeters=str(a.walls),
            support_material='0',
            brim_width=str(brim),
        )
        o.update({'fill_pattern': 'rectilinear'} if inf == 100 else {})
        c, g = f'{out}/{n}.ini', f'{out}/{n}.gcode'
        tmp = out + '/part.stl'
        shutil.copy(f, tmp)
        o['output_filename_format'] = 'part.gcode'
        open(c, 'w', encoding='utf-8').write('\n'.join(f'{k} = {v}' for k, v in o.items()))
        os.path.exists(g) and os.remove(g)
        r = subprocess.run(
            [X, '--export-gcode', '--load', c, '--output', out + '/part.gcode', tmp],
            capture_output=True,
            encoding='utf-8',
            errors='replace',
        )
        os.remove(tmp)
        os.path.exists(out + '/part.gcode') and os.replace(out + '/part.gcode', g)
        t = open(g, encoding='latin1').read() if os.path.exists(g) else ''
        if not t:
            W += 1
            print(f'  {n}  没切出来：', (r.stdout + r.stderr).strip()[-300:])
            continue
        m = re.search(r'estimated printing time \(normal mode\) = (.+)', t)
        q = re.search(r'filament used \[g\] = ([\d.]+)', t)
        gr = float(q[1]) if q else 0
        gr = gr or float((re.search(r'filament used \[cm3\] = ([\d.]+)', t) or [0, 0])[1]) * {
            'PLA': 1.24,
            'PETG': 1.27,
        }.get(stuff, 1.2)
        s = secs(m[1])
        T += s * cnt
        G[stuff] = G.get(stuff, 0) + gr * cnt
        msg = [
            l.strip()
            for l in (r.stdout + r.stderr).splitlines()
            if re.search('error|empty|float|thin|collaps|adhes|bridg|extrusions|overhang|unsupported', l, re.I)
            and not re.match(r'\d+ =>', l)
            and 'Detected' not in l
        ]
        W += bool(msg)
        print(f'  {n} × {cnt}  {m[1]}  {gr:.0f} g  {stuff} {inf}%' + ('  警告：' + '；'.join(msg)[:300] if msg else ''))
    print(
        f'一共 {T/3600:.0f} 小时，'
        + '，'.join(f'{k} {v:.0f} g' for k, v in G.items())
        + (f'；{W} 件有警告' if W else '；没有警告')
    )
