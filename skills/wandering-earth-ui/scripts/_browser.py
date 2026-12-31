"""给其他脚本用：找到能用的 Chrome，临时开一个本地服务器。需要 pip install playwright，再装过 Chrome 或 playwright install chromium。"""

import os, shutil, threading, functools, http.server, socketserver

ARGS = [
    '--no-sandbox',
    '--use-angle=swiftshader',
    '--enable-unsafe-swiftshader',
    '--ignore-gpu-blocklist',
]  # 没有显卡也能画 WebGL


def launch(p):
    """依次试：环境变量 CHROME 指的那个、命令行里的 Chrome、装好的 Chrome、装好的 Edge、Playwright 自带的"""
    exe = os.environ.get('CHROME') or next(
        (
            q
            for q in (
                shutil.which(n)
                for n in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome')
            )
            if q
        ),
        None,
    )
    why = ''
    for k in ([dict(executable_path=exe)] if exe else []) + [dict(channel='chrome'), dict(channel='msedge'), {}]:
        try:
            return p.chromium.launch(args=ARGS, **k)
        except Exception as e:
            why = why or str(e).strip().split('\n')[0]
    raise SystemExit(
        f'打不开浏览器：{why}\n装一个：python -m playwright install chromium，或者用环境变量 CHROME 指到已有的 Chrome 或 Edge。'
    )


class _Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a):
        pass


class _S(socketserver.ThreadingTCPServer):
    daemon_threads = True
    request_queue_size = 128  # 默认只排 5 个连接。图一多，Windows 排不下就直接拒绝


def serve(folder):
    """返回 (网址, 关闭函数)"""
    t = _S(('127.0.0.1', 0), functools.partial(_Q, directory=os.path.abspath(folder)))
    threading.Thread(target=t.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{t.server_address[1]}/', t.shutdown


def quiet(page, errors):
    page.on('pageerror', lambda e: errors.append('脚本错误 ' + str(e)[:300]))
    page.on(
        'console',
        lambda m: (
            errors.append('控制台 ' + m.text[:300])
            if m.type == 'error' and 'favicon' not in m.text and '404' not in m.text
            else None
        ),
    )
    page.on(
        'response',
        lambda r: errors.append(f'{r.status} {r.url}') if r.status >= 400 and 'favicon' not in r.url else None,
    )
