/* 屏幕零件库：在 1920 × 1080 的图纸上，用 SVG 字符串画《流浪地球2》那种界面。
   用法见 references/screens.md。每个函数返回一段 SVG 字符串，用 + 拼起来；
   一块屏返回 { base, top, wire }：base 在下，top 在上，中间可以夹一个会转的线框模型。
   颜色全部从部门色板 WE.dept 里取，不要写散落的十六进制。 */
(() => {
  const q = v => (typeof v === 'number' ? Math.round(v * 10) / 10 : v);
  const esc = s => String(s).replace(/&(?!#?\w+;)/g, '&amp;');
  const at = o => {
    let s = '';
    for (const k in o) if (o[k] != null && o[k] !== false) s += ` ${k}="${o[k]}"`;
    return s;
  };
  const asset = p => (window.ASSETS && window.ASSETS[p]) || p;

  /* ---------------------------------------------------------------- 部门色板
     片子里每个部门的软件各有一套颜色，同一块屏只用一套。角色名在五套里意思相同。
     bg 底；panel 面板底；line 外框线；rule 弱一级的线；grid 网格；ink 字；dim 次要字；bar 标题条；bar2 深一级的条；
     accent 强调色块；accentInk 强调色块上的字；cream 读数；gold 待命；ok / okText 正常；bad / badText 失效；grey 灰按钮 */
  const dept = {
    base: {
      bg: '#0b0c0c',
      panel: '#111313',
      line: '#f1f3f2',
      rule: '#747977',
      grid: '#242a29',
      ink: '#f1f3f2',
      dim: '#9ba29f',
      bar: '#4b7977',
      bar2: '#1c3b38',
      accent: '#f6ab8c',
      accentInk: '#121313',
      cream: '#f6e3ba',
      gold: '#e5ae5c',
      ok: '#0a5c31',
      okText: '#35d07f',
      bad: '#a90203',
      badText: '#e5513d',
      grey: '#8f9392',
      earth: '#8d5f40',
    },
    hall: {
      bg: '#050606',
      panel: '#0a0d0d',
      line: '#f1f3f2',
      rule: '#747977',
      grid: '#1b1f1e',
      ink: '#f1f3f2',
      dim: '#9ba29f',
      bar: '#4b7977',
      bar2: '#0f2027',
      accent: '#f6ab8c',
      accentInk: '#121313',
      cream: '#f6e3ba',
      gold: '#e5ae5c',
      ok: '#118a57',
      okText: '#1fe08d',
      bad: '#b3050a',
      badText: '#ff6a5c',
      grey: '#8d9391',
      earth: '#8d5f40',
    },
    assembly: {
      bg: '#080a0c',
      panel: '#0f1418',
      line: '#dfe6ea',
      rule: '#5b6a75',
      grid: '#1a2229',
      ink: '#eef3f6',
      dim: '#8d9aa4',
      bar: '#3f6f93',
      bar2: '#17303f',
      accent: '#cfe0ea',
      accentInk: '#0b1014',
      cream: '#dbe7ee',
      gold: '#e0b15f',
      ok: '#14614a',
      okText: '#48d6a2',
      bad: '#a3121a',
      badText: '#f0564a',
      grey: '#7f8b93',
      earth: '#46525b',
    },
    core: {
      bg: '#0c1414',
      panel: '#080d0d',
      line: '#5d6b69',
      rule: '#3a4644',
      grid: '#152020',
      ink: '#eef0ea',
      dim: '#93a09c',
      bar: '#45706d',
      bar2: '#213c3c',
      accent: '#f3d9a4',
      accentInk: '#0d1312',
      cream: '#f3d9a4',
      gold: '#ebba73',
      ok: '#014c25',
      okText: '#48c987',
      bad: '#8f150f',
      badText: '#ef6350',
      grey: '#6d7472',
      earth: '#6f5638',
    },
    flight: {
      bg: '#0f0d1b',
      panel: '#06050c',
      line: '#8d90a6',
      rule: '#5a5878',
      grid: '#211f37',
      ink: '#eef0f6',
      dim: '#8a8ea8',
      bar: '#4a7ea5',
      bar2: '#2b2a47',
      accent: '#7fe0bd',
      accentInk: '#0f0d1b',
      cream: '#d8dbe6',
      gold: '#e6b866',
      ok: '#1d7a4c',
      okText: '#35c776',
      bad: '#b1121b',
      badText: '#f2493f',
      grey: '#c9ccd6',
      earth: '#3b3a5c',
    },
  };
  const W = '#f1f3f2';

  /* ---------------------------------------------------------------- 笔画
     选项缩写：f 填充 s 描边 sw 线宽 o 透明度 d 虚线 k 类名 t 变换 id；文字另有 a 对齐 w 字重 c 颜色 ls 字距 */
  const T = (x, y, s, z = 12, o = {}) =>
    `<text x="${q(x)}" y="${q(y)}" font-size="${z}"${at({ 'text-anchor': o.a, 'font-weight': o.w, fill: o.c, 'letter-spacing': o.ls, class: o.k, transform: o.t, opacity: o.o, id: o.id, 'font-family': o.ff, 'data-count': o.count })}>${esc(s)}</text>`;
  const pt = o =>
    at({
      fill: o.f || 'none',
      stroke: o.s,
      'stroke-width': o.sw,
      opacity: o.o,
      class: o.k,
      'stroke-dasharray': o.d,
      id: o.id,
      transform: o.t,
      'clip-path': o.clip,
    });
  const R = (x, y, w, h, o = {}) => `<rect x="${q(x)}" y="${q(y)}" width="${q(Math.max(0, w))}" height="${q(Math.max(0, h))}"${pt(o)}/>`;
  const P = (d, o = {}) => `<path d="${d}"${pt(Object.assign({ s: o.f ? null : W }, o))}/>`;
  const L = (a, b, c, d, o = {}) => P(`M${q(a)} ${q(b)}L${q(c)} ${q(d)}`, o);
  const C = (x, y, r, o = {}) => `<circle cx="${q(x)}" cy="${q(y)}" r="${q(r)}"${pt(Object.assign({ s: o.f ? null : W }, o))}/>`;
  const E = (x, y, rx, ry, o = {}) =>
    `<ellipse cx="${q(x)}" cy="${q(y)}" rx="${q(rx)}" ry="${q(ry)}"${pt(Object.assign({ s: o.f ? null : W }, o))}/>`;
  const I = (x, y, w, h, src, o = {}) =>
    `<image x="${q(x)}" y="${q(y)}" width="${q(w)}" height="${q(h)}" href="${asset(src)}"${at({ class: o.k, opacity: o.o, transform: o.t, id: o.id, preserveAspectRatio: o.p, style: o.style })}/>`;
  const G = (s, o = {}) => `<g${at(o)}>${s}</g>`;
  const Arc = (x, y, r, a, b, o = {}) => {
    const p = t => [x + r * Math.cos(t), y + r * Math.sin(t)],
      A = p(a),
      B = p(b);
    return P(`M${q(A[0])} ${q(A[1])}A${r} ${r} 0 ${Math.abs(b - a) > Math.PI ? 1 : 0} ${b > a ? 1 : 0} ${q(B[0])} ${q(B[1])}`, o);
  };
  const Tri = (x, y, r, a = -Math.PI / 2, o = {}) => {
    const p = [0, 2.4, -2.4].map(t => [x + r * Math.cos(a + t), y + r * Math.sin(a + t)]);
    return P(`M${p.map(v => v.map(q).join(' ')).join('L')}Z`, Object.assign({ f: W }, o));
  };
  let uid = 0;
  const Clip = (x, y, w, h, s) => {
    const id = 'clp' + ++uid;
    return (
      `<clipPath id="${id}"><rect x="${q(x)}" y="${q(y)}" width="${q(w)}" height="${q(h)}"/></clipPath>` +
      G(s, { 'clip-path': `url(#${id})` })
    );
  };
  const each = (n, f) => {
    let s = '';
    for (let i = 0; i < n; i++) s += f(i);
    return s;
  };
  const pad = (n, l = 2) => String(n).padStart(l, '0');
  // 固定种子的随机数：同一块屏每次画出来都一样
  const rng = s => () => {
    s |= 0;
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };

  /* ---------------------------------------------------------------- 记号：线的两端、角、刻度、网格 */
  const Dot = (x, y, c = W, r = 2) => R(x - r, y - r, r * 2, r * 2, { f: c });
  const HL = (a, y, b, o = {}) =>
    L(a, y, b, y, o) +
    Dot(a, y, o.s || W, o.r || 2) +
    Dot(b, y, o.s || W, o.r || 2) +
    (o.n || []).map(f => Dot(a + (b - a) * f, y, o.s || W, o.r || 2)).join('');
  const Bk = (x, y, w, h, l = 8, o = {}) =>
    P(
      `M${x} ${y + l}V${y}H${x + l}M${x + w - l} ${y}H${x + w}V${y + l}M${x + w} ${y + h - l}V${y + h}H${x + w - l}M${x + l} ${y + h}H${x}V${y + h - l}`,
      o,
    );
  const Tick = (x, y, h, n, dir = 1, o = {}) => {
    let d = '';
    for (let i = 0; i <= n; i++) {
      const l = i % 10 === 0 ? 12 : i % 5 === 0 ? 8 : 4;
      d += `M${x} ${q(y + (h * i) / n)}h${l * dir}`;
    }
    return P(d, o);
  };
  const TickH = (x, y, w, n, dir = 1, o = {}) => {
    let d = '';
    for (let i = 0; i <= n; i++) {
      const l = i % 10 === 0 ? 11 : i % 5 === 0 ? 7 : 4;
      d += `M${q(x + (w * i) / n)} ${y}v${l * dir}`;
    }
    return P(d, o);
  };
  const Grid = (x, y, w, h, s, c, o = {}) => {
    let d = '';
    for (let i = s; i < w; i += s) d += `M${q(x + i)} ${y}v${h}`;
    for (let i = s; i < h; i += s) d += `M${x} ${q(y + i)}h${w}`;
    return P(d, Object.assign({ s: c, sw: 1 }, o));
  };
  const Cross = (x, y, w, h, s, c, l = 4) => {
    let d = '';
    for (let i = s; i < w; i += s)
      for (let j = s; j < h; j += s) d += `M${q(x + i - l)} ${q(y + j)}h${2 * l}M${q(x + i)} ${q(y + j - l)}v${2 * l}`;
    return P(d, { s: c, sw: 1 });
  };
  const Warn = (x, y, s, c) =>
    P(`M${x} ${y - s * 0.56}L${x + s * 0.6} ${y + s * 0.46}H${x - s * 0.6}Z`, { s: c, sw: s * 0.07 }) +
    L(x, y - s * 0.18, x, y + s * 0.14, { s: c, sw: s * 0.08 }) +
    C(x, y + s * 0.28, s * 0.045, { f: c });
  const Hatch = (x, y, w, h, light) => R(x, y, w, h, { f: light ? 'url(#we-h2)' : 'url(#we-h1)' });
  const Strip = (x, y, w, n, sd, cs = ['#e9ebea', '#9a9f9d', '#565b59', '#2a2e2d'], h = 4, g = 8) => {
    const r = rng(sd);
    return each(n, i => {
      let s = '',
        p = 0;
      while (p < w - 4) {
        const k = 4 + r() * r() * 46,
          c = cs[Math.min(cs.length - 1, (r() * r() * cs.length * 1.35) | 0)];
        s += R(x + p, y + i * g, Math.min(k, w - p), h, { f: c });
        p += k + (r() < 0.25 ? 3 : 0);
      }
      return s;
    });
  };
  const Gauge = (x, y, r, f, c = W, z = 1) =>
    C(x, y, r, { s: c, sw: 0.7, o: 0.55 }) +
    Arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + Math.min(0.999, f) * 6.283, { s: c, sw: 2.6 * z }) +
    Arc(x, y, r * 0.45, 0.4, 4.6, { s: c, sw: 1.2 * z }) +
    C(x, y, 1.6 * z, { f: c });

  /* ---------------------------------------------------------------- 文字块 */
  const Plate = (x, y, w, h, s, bg, c = W, z = 12, o = {}) =>
    R(x, y, w, h, { f: bg, s: o.s, sw: o.sw }) + T(x + w / 2, y + h / 2 + z * 0.345, s, z, Object.assign({ a: 'middle', c }, o.t));
  const Box = (x, y, w, h, s, z = 12, o = {}) =>
    R(x, y, w, h, { f: o.f || '#0b0c0c', s: o.s || W, sw: o.sw || 1 }) +
    T(x + w / 2, y + h / 2 + z * 0.345, s, z, { a: 'middle', w: o.w || 600, c: o.c, ls: o.ls });
  const Log = (x, y, lines, z = 14, lead = 1.3, o = {}) => lines.map((v, i) => T(x, y + i * z * lead, v, z, o)).join('');

  /* ---------------------------------------------------------------- 部件：第一个参数 p 是部门色板 */
  // 顶栏（硬件式）：徽标、深色标题条、一排带渐变的按钮、细线、系统名、右侧标题条。高 82
  const Head = (p, o) =>
    R(0, 0, 1920, 1080, { f: p.bg }) +
    `<use href="#we-em" x="28" y="26" width="48" height="48" color="${p.ink}"/>` +
    R(92, 36, 302, 28, { f: p.bar }) +
    T(104, 58, o.title, 22, { ls: Math.max(1, Math.min(5.2, 5.2 - (o.title.length - 14) * 0.55)), c: p.ink }) +
    (o.menu || [])
      .map((v, i) => {
        const m = typeof v === 'string' ? { name: v } : v,
          on = (m.go && m.go === o.on) || i === o.on;
        return `<g class="btn"${m.go ? ` data-go="${m.go}"` : ''}>${R(410 + i * 132, 39, 116, 22, { f: on ? '#e9ebea' : 'url(#we-mb)', s: p.line, sw: 1.2 })}${T(468 + i * 132, 55, m.name, 13, { a: 'middle', w: 600, c: on ? '#121313' : p.ink, ls: 0.5 })}</g>`;
      })
      .join('') +
    HL(424 + (o.menu || []).length * 132, 58, 1286, { n: [0.33, 0.66], s: p.line }) +
    (o.systems || [])
      .slice(0, 2)
      .map(
        (v, i) =>
          R(1312 + i * 166, 38, 152, 23, { f: p.bar2 }) +
          R(1308 + i * 166, 36, 3, 27, { f: p.line }) +
          R(1322 + i * 166, 44, 11, 11, { f: p.line }) +
          R(1326 + i * 166, 48, 3, 3, { f: p.bar2 }) +
          T(1390 + i * 166, 55, v, 13, { a: 'middle' }) +
          P(`M${1448 + i * 166} 46h9l-4.5 6z`, { f: p.line }),
      )
      .join('') +
    R(1652, 36, 240, 28, { f: p.bar }) +
    T(1772, 57, o.right || '', 21, { a: 'middle', ls: 3.2, c: p.ink }) +
    HL(28, 82, 1892, { sw: 1.2, s: p.line });
  // 顶栏（软件式）：一行系统名，一行菜单。高 82
  const Menu = (p, o) =>
    R(0, 0, 1920, 1080, { f: p.bg }) +
    R(18, 18, 1884, 3, { f: p.ink }) +
    R(18, 24, 1884, 2, { f: p.bar }) +
    R(18, 28, 1884, 54, { f: p.bar2 }) +
    T(28, 49, o.title, 19, { c: o.color || p.okText, w: 600 }) +
    (o.items || ['FILE', 'EDIT', 'VIEW', 'BUILD', 'TEST', 'WINDOW', 'HELP'])
      .map((v, i) => T(28 + i * 84, 72, v, 15) + L(94 + i * 84, 61, 94 + i * 84, 74, { s: p.ink }))
      .join('') +
    R(1678, 38, 214, 28, { f: '#3c4f74', s: p.line, sw: 1.3 }) +
    T(1690, 59, o.right || '', 19) +
    P('M1872 48h12l-6 8z', { f: p.ink });
  // 底栏：高 1006 到 1056
  const Foot = (p, o = {}) =>
    HL(28, 1056, 1892, { sw: 1.2, s: p.line }) +
    R(28, 1008, 84, 30, { f: p.grey }) +
    (o.tag || ['MONITOR', 'OF', 'STATION']).map((s, i) => T(33, 1017 + i * 9, s, 8.5, { w: 600, c: '#151616' })).join('') +
    R(122, 1006, 5, 34, { f: p.accent }) +
    [1, 2, 3].map(i => Box(100 + i * 38, 1008, 28, 28, i, 19, { sw: 1.4, w: 500, f: p.bg })).join('') +
    R(270, 1014, 18, 18, { f: p.accent }) +
    R(277, 1021, 4, 4, { f: p.accentInk }) +
    Plate(298, 1012, 92, 21, 'SYSTEM', p.accent, p.accentInk, 15) +
    T(402, 1028, 'SETTING', 15) +
    Plate(472, 1013, 66, 19, 'AUX', p.grey, p.accentInk, 14) +
    R(1110, 1008, 782, 32, { s: p.line, sw: 1.4 }) +
    R(1122, 1014, 42, 2, { f: p.badText }) +
    T(1122, 1031, o.left || '', 14) +
    T(1882, 1031, o.right || '', 20, { a: 'end', ls: 0.8 }) +
    L(300, 1048, 1886, 1048, { sw: 1, s: p.line }) +
    R(296, 1045, 12, 6, { f: p.line }) +
    R(1880, 1045, 12, 6, { f: p.line });
  // 页内标题：大标题、副题、右侧状态条，下面一条三段色线
  const Title = (p, x, y, w, o) =>
    T(x, y, o.title, 31, { ls: 0.4 }) +
    T(x, y + 24, o.sub || '', 19) +
    R(x + 330, y - 20, 20, 20, { f: p.accent }) +
    R(x + 338, y - 12, 4, 4, { f: p.accentInk }) +
    Plate(x + 362, y - 20, 104, 20, 'SYSTEM', p.accent, p.accentInk, 16) +
    T(x + 482, y - 4, 'SETTING', 16) +
    Plate(x + 560, y - 20, 74, 19, 'AUX', p.grey, p.accentInk, 15) +
    (o.status ? Plate(x + 700, y - 22, 300, 24, o.status, o.good ? p.ok : '#c10407', '#fff', 18) : '') +
    (o.tags || ['AUTO', 'AM', 'DETECTED'])
      .map((v, i) => Plate(x + w - [250, 170, 104][i], y - 20, [72, 58, 104][i], 18, v, '#6b706e', '#fff', 14))
      .join('') +
    Rule3(p, x, y + 35, w);
  const Rule3 = (p, x, y, w) =>
    R(x, y, 206, 3, { f: p.line }) +
    R(x + 211, y, 200, 3, { f: p.accent }) +
    R(x + 416, y, 190, 3, { f: p.line }) +
    L(x + 612, y + 2, x + w, y + 2, { s: p.rule, sw: 1.4 });
  // 盖在整块屏上的状态大字条：底色不变，只有字在闪。一块屏最多一条
  const Banner = (x, y, w, h, s, color, z = h * 0.78, ink = '#fff') =>
    `<g class="ban">${R(x, y, w, h, { f: color })}${T(x + w / 2, y + h / 2 + z * 0.33, s, z, { a: 'middle', w: 600, ls: z * 0.035, k: 'bt', c: ink })}</g>`;
  // 红框警告
  const Alarm = (p, x, y, w, h, s, sub) =>
    R(x, y, w, h, { f: '#160309', s: p.badText, sw: 1.8 }) +
    Warn(x + h * 0.44, y + h / 2, h * 0.44, p.badText) +
    T(x + w * 0.61, y + h * (sub ? 0.46 : 0.63), s, h * 0.38, { a: 'middle', c: p.badText, w: 600, ls: 2.4, k: 'bt' }) +
    (sub ? T(x + w * 0.61, y + h * 0.79, sub, h * 0.2, { a: 'middle', c: p.badText, ls: 1 }) : '');
  // 设备卡：一台机器、状态、四个表。失效时整张变红
  const Unit = (p, x, y, w, h, o) => {
    const d = o.down,
      c = d ? p.badText : p.ink,
      r = rng((o.code || '').length * 97 + x + y),
      tw = w - 106;
    return (
      R(x, y, w, h, { s: d ? '#c94a3a' : p.line, sw: 2, f: p.bg }) +
      T(x + 12, y + 26, o.code, 20, { c }) +
      T(x + 12, y + 46, 'STATE', 12.5, { c }) +
      Plate(x + 12, y + 52, 30, 14, d ? 'OFF' : 'ON', d ? '#ff8f7c' : p.accent, p.accentInk, 11) +
      Plate(x + 46, y + 52, 28, 14, 'NO', d ? '#5e1310' : '#7e8381', d ? p.badText : p.accentInk, 11) +
      T(x + 12, y + 86, 'MONITOR', 12.5, { c }) +
      T(x + 12, y + 122, 'STATE', 12.5, { c }) +
      T(x + 12, y + 138, d ? 'WARNING' : 'NORMAL', 14, { c: d ? p.badText : p.cream }) +
      T(x + 12, y + 158, o.unit || 'POWER', 12.5, { c }) +
      T(x + 12, y + 174, o.value != null ? o.value : d ? 'LOST' : (r() * 20 + 80) | 0, 14, { c: d ? p.badText : p.cream }) +
      R(x + 94, y + 34, tw, h - 164, { f: d ? '#1d0504' : '#262929' }) +
      (o.img ? I(x + 98, y + 40, tw - 8, h - 176, (d && o.imgDown) || o.img, { p: 'xMidYMid meet' }) : '') +
      R(x + 10, y + h - 96, w - 20, 86, { s: d ? '#8f3227' : '#aeb3b1', sw: 1, f: d ? '#120404' : p.panel }) +
      (o.gauges || ['A', 'B', 'C', 'D'])
        .map((s, i, a) => {
          const gx = x + 18 + (i * (w - 36)) / a.length,
            gw = (w - 36) / a.length - 4;
          return (
            Bk(q(gx), y + h - 90, q(gw), 74, 5, { s: c, sw: 0.9 }) +
            T(gx + 5, y + h - 76, s, 13, { c }) +
            Gauge(gx + gw / 2, y + h - 46, 13.5, 0.3 + r() * 0.5, c) +
            T(gx + gw / 2, y + h - 22, o.note || 'READING SENSORS', 5.2, { a: 'middle', c, o: 0.8 })
          );
        })
        .join('')
    );
  };
  // 读数块：四角标、标题、状态、几行“名称 数值”
  const Keys = (p, x, y, w, o) => {
    const h = 36 + o.rows.length * 21 + 10;
    return (
      Bk(x, y, w, h, 9, { s: p.line }) +
      T(x + 12, y + 24, o.title, 19) +
      T(x + w - 12, y + 24, o.state || '', 13, { a: 'end', c: o.good ? p.okText : p.gold }) +
      o.rows
        .map(
          (v, i) =>
            T(x + 12, y + 50 + i * 21, v[0], 12.5, { c: p.dim }) +
            T(x + w - 12, y + 50 + i * 21, v[1], 15, { a: 'end', w: 600 }) +
            L(x + 12, y + 56 + i * 21, x + w - 12, y + 56 + i * 21, { s: p.rule, sw: 1, o: 0.5 }),
        )
        .join('')
    );
  };
  // 表格：cols [[表头, 宽比, 对齐]]；rows [[…]]；bad / hot 是行号数组
  const Table = (p, x, y, w, o) => {
    const rh = o.rh || 25.4,
      tot = o.cols.reduce((s, c) => s + c[1], 0),
      xs = [];
    let a = x;
    o.cols.forEach(c => {
      const cw = (w * c[1]) / tot;
      xs.push([a, cw]);
      a += cw;
    });
    const cell = (v, i, yy, z, op) => {
      const m = o.cols[i][2] || 'middle',
        X = m === 'start' ? xs[i][0] + 10 : m === 'end' ? xs[i][0] + xs[i][1] - 10 : xs[i][0] + xs[i][1] / 2;
      return T(X, yy, v, z, Object.assign({ a: m }, op));
    };
    return (
      R(x, y, w, 24, { f: p.grey }) +
      o.cols.map((c, i) => cell(c[0], i, y + 17, 13.5, { c: '#121313', w: 600 })).join('') +
      o.rows
        .map((r, j) => {
          const yy = y + 27 + j * rh,
            bad = (o.bad || []).includes(j),
            hot = (o.hot || []).includes(j);
          return (
            R(x, yy, w, rh - 2.4, { f: hot ? p.ok : bad ? '#5d0c0f' : j % 2 ? p.panel : p.bar2, o: hot || bad ? 1 : 0.8 }) +
            r.map((v, i) => cell(v, i, yy + rh * 0.65, o.z || 13.5, { c: bad ? '#ff8f7c' : p.ink })).join('')
          );
        })
        .join('')
    );
  };
  // 勾选清单，右侧带滚动条
  const Checks = (p, x, y, w, h, o) => {
    const n = Math.floor((h - 50) / 24.6);
    return (
      R(x, y, w, h, { f: p.bg, s: p.line, sw: 1.4 }) +
      T(x + 12, y + 26, o.title, 19) +
      L(x, y + 38, x + w, y + 38, { s: p.line }) +
      each(n, i => {
        const yy = y + 46 + i * 24.6,
          on = (o.on || []).includes(i);
        return (
          R(x + 6, yy, w - 32, 21, { f: i % 2 ? p.panel : p.grid }) +
          R(x + 14, yy + 5, 11, 11, on ? { f: p.ink } : { s: p.ink, sw: 1.3 }) +
          T(x + 34, yy + 16, o.items[i % o.items.length], 14.5)
        );
      }) +
      R(x + w - 20, y + 42, 14, h - 48, { f: '#4b504f' }) +
      R(x + w - 20, y + 56, 14, (h - 48) * 0.25, { f: p.gold })
    );
  };
  // 分组条形图：rows [[名称, 0–1, 状态]]
  const Bars = (p, x, y, w, o) =>
    T(x, y, o.title || '', 13, { w: 600 }) +
    o.rows
      .map((v, i) => {
        const yy = y + 10 + i * (o.rh || 16),
          c = v[2] === 'bad' ? p.bad : i % 2 ? p.ink : p.accent;
        return (
          T(x, yy + 9, v[0], 11, { c: p.dim }) +
          R(x + 74, yy + 2, w - 124, 6, { f: p.bar2 }) +
          R(x + 74, yy + 1, (w - 124) * v[1], 8, { f: c }) +
          T(x + w, yy + 9, Math.round(v[1] * 100) + '%', 11, { a: 'end' })
        );
      })
      .join('');
  // 坐标图上的小标签：四角标加字
  const Label = (p, x, y, w, s, c) =>
    R(x, y, w, 26, { f: p.bg }) +
    Bk(x, y, w, 26, 7, { s: c || p.ink, sw: 1.6 }) +
    T(x + w / 2, y + 19, s, 17, { a: 'middle', c: c || p.ink });
  // 引线：从零件引到一个带框的名字
  const Lead = (p, x, y, x2, y2, s, w = 24 + s.length * 8.6) => {
    const r = x2 >= x;
    return (
      P(`M${q(x)} ${q(y)}L${q(x2)} ${q(y2)}h${r ? 40 : -40}`, { sw: 1.2, s: p.ink }) +
      C(x, y, 4, { s: p.ink, sw: 1.4 }) +
      Box(r ? x2 + 40 : x2 - 40 - w, y2 - 12, w, 24, s, 15, { f: p.bg, s: p.ink, sw: 1.2, w: 500 })
    );
  };
  // 区域进度：外框、填色、名称、大百分数
  const Region = (p, x, y, w, name, f) => {
    const ok = f >= 0.999,
      c = ok ? p.okText : p.ink;
    return (
      R(x, y, w - 90, 42, { s: p.line, sw: 2, f: '#2a2d2c' }) +
      R(x + 3, y + 3, (w - 96) * f, 36, { f: ok ? p.okText : p.bad }) +
      T(x + 14, y + 29, name, 24, { c: ok ? '#04301d' : p.ink, w: 600 }) +
      T(x + w - 74, y + 31, Math.round(f * 100), 33, { c, w: 600 }) +
      T(x + w - 12, y + 30, '%', 19, { c, a: 'end' })
    );
  };
  // 弹窗：四个小页签、菜单行、内容、底栏。类名 h 表示还没弹出来
  const Win = (p, id, x, y, w, h, o, body) =>
    `<g class="win" id="${id}" style="transform-origin:${x + w / 2}px ${y + h / 2}px">` +
    (o.tabs || ['SET', 'CHECK', 'CLEAR', 'READY'])
      .map((v, i) => Plate(x + i * 106, y, 106, 17, v, i === (o.on || 0) ? p.cream : p.bar, i === (o.on || 0) ? p.accentInk : p.ink, 13.5))
      .join('') +
    R(x, y + 17, w, h - 17, { f: '#0f1919', s: p.cream, sw: 1 }) +
    R(x, y + 16, w, 3.4, { f: p.cream }) +
    T(x + 9, y + 37, 'VIEW   |   EDIT   |   RECORD', 14) +
    [0, 1].map(i => R(x + w - 46 + i * 21, y + 24, 16, 16, { s: p.ink, sw: 1.3 })).join('') +
    L(x + 6, y + 46, x + w - 6, y + 46, { s: p.line }) +
    G(body, { class: 'wb' }) +
    R(x, y + h - 22, w, 22, { f: p.panel, s: p.cream, sw: 1 }) +
    R(x + 8, y + h - 16, 9, 9, { f: p.ink }) +
    T(x + 24, y + h - 6, o.foot || '', 13.5) +
    '</g>';
  // 完成横条：两侧金边。big 是全场最后那一条
  const Notice = (p, id, x, y, w, h, cn, en, big) =>
    `<g class="wbn" id="${id}" style="transform-origin:${x + w / 2}px ${y + h / 2}px">` +
    R(x, y, w, h, { f: p.bar2 }) +
    R(x - 4, y - 2, big ? 9 : 5, h + 4, { f: p.cream }) +
    R(x + w - (big ? 5 : 1), y - 2, big ? 9 : 5, h + 4, { f: p.cream }) +
    T(x + w / 2, y + h * 0.47, cn, big ? 54 : 27, { a: 'middle', c: big ? p.gold : p.ink, ls: big ? 6 : 3 }) +
    T(x + w / 2, y + h * 0.83, en, big ? 27 : 17, { a: 'middle', c: big ? p.gold : p.ink, ls: big ? 1.6 : 0.6 }) +
    '</g>';
  // 大字条，中文在上英文在下
  const Bilingual = (x, y, w, h, cn, en, color) =>
    `<g class="ban">${R(x, y, w, h, { f: color })}${T(x + w / 2, y + h * 0.5, cn, h * 0.355, { a: 'middle', ls: 8, k: 'bt' })}${T(x + w / 2, y + h * 0.83, en, h * 0.2, { a: 'middle', ls: 1.4, k: 'bt' })}</g>`;
  // 进度条：#bpg 和 #bpt 由 Film 的 progress 步骤驱动
  const Progress = (p, x, y, w, id = 'pg') =>
    R(x, y, w, 40, { f: '#000', s: '#777', sw: 1 }) +
    R(x + 2, y + 2, w - 4, 36, { f: '#b6b8b5', id: id + '-bar' }) +
    T(x + w / 2, y + 28, '100.00%', 22, { a: 'middle', id: id + '-num', w: 600, c: '#101615' });
  // 倒计时：四组数字，由 Film 按真实时间刷新
  const Clock = (p, x, y, w, o = {}) => {
    const z = o.z || w * 0.186,
      c = o.color || p.ink,
      g = w / 4,
      ff = o.din ? 'WE DIN N' : null;
    return ['d', 'h', 'm', 's']
      .map(
        (k, i) =>
          T(x + g * (i + 0.5), y + z * 0.9, '00', z, { a: 'middle', c, k: 'dig', count: k, w: o.din ? 700 : 500, ff }) +
          T(x + g * (i + 0.5), y + z * 1.42, ['day', 'hour', 'min', 's'][i], z * 0.24, { a: 'middle', w: 600 }) +
          (i < 3 ? T(x + g * (i + 1), y + z * 0.82, ':', z * 0.82, { a: 'middle', c, w: o.din ? 700 : 500 }) : ''),
      )
      .join('');
  };
  // 流动箭头
  const Chev = (x, y, up = 1, n = 8, delay = 0, c = '#14874f') =>
    G(
      each(n, k =>
        P(`M${x - 13} ${y + (up ? -k : k) * 12}l13 ${up ? -9 : 9} 13 ${up ? 9 : -9}v8l-13 ${up ? -9 : 9}-13 ${up ? 9 : -9}z`, { f: c }),
      ),
      { class: 'chv' + (up ? '' : ' dn'), style: `animation-delay:${-delay}s` },
    );
  // 雷达底图：圈、十字、扫描扇面（lines/sweep.webp）
  const Radar = (p, x, y, w, h, cx, cy, step = 120, n = 7) =>
    R(x, y, w, h, { f: '#0c0f0f' }) +
    Clip(
      x,
      y,
      w,
      h,
      Cross(x, y, w, h, 92, p.grid, 4) +
        each(n, i => C(cx, cy, step * (i + 1) - 10, { s: '#c9cecc', sw: 1.2, o: 0.85 })) +
        I(cx - 900, cy - 900, 1800, 1800, 'lines/sweep.webp', { k: 'swp', style: `transform-origin:${cx}px ${cy}px` }),
    ) +
    R(x, y, w, h, { s: p.line, sw: 2 });
  // 坐标图：网格、十字、轴
  const Plot = (p, x, y, w, h, o = {}) =>
    R(x, y, w, h, { s: p.line, sw: 1.4 }) +
    Grid(x + 48, y + 20, w - 66, h - 72, 24, p.grid) +
    Cross(x + 48, y + 20, w - 66, h - 72, 96, p.rule, 5) +
    P(`M${x + 48} ${y + 16}V${y + h - 52}H${x + w - 14}`, { sw: 1.6, s: p.ink }) +
    T(x + 58, y + h - 28, o.xl || 'X', 15) +
    T(x + 26, y + h - 66, o.yl || 'Y', 15, { t: `rotate(-90 ${x + 26} ${y + h - 66})` });
  // 走势：浅色面积加一条红线
  const Trend = (p, x, y, w, h, o) => {
    const n = o.data.length - 1,
      m = Math.max(...o.data),
      px = i => x + 34 + ((w - 46) * i) / n,
      py = v => y + h - 24 - ((h - 56) * v) / m;
    let d = `M${x + 34} ${y + h - 24}`,
      e = '';
    o.data.forEach((v, i) => {
      d += `L${q(px(i))} ${q(py(v))}`;
      e += `${i ? 'L' : 'M'}${q(px(i))} ${q(py(v * 0.58) - 4)}`;
    });
    return (
      R(x, y, w, h, { s: p.line, sw: 1.4 }) +
      T(x + 12, y + 20, o.title || '', 14, { w: 600 }) +
      P(d + `V${y + h - 24}Z`, { f: p.cream, o: 0.8 }) +
      P(e, { s: p.badText, sw: 1.6 }) +
      P(`M${x + 34} ${y + 30}V${y + h - 24}H${x + w - 10}`, { sw: 1.4, s: p.ink })
    );
  };
  // 世界底图（要先加载 map.js）：返回 { svg, at(经度, 纬度) }
  const World = (p, x, y, w) => {
    const k = w / 1000,
      m = v => 1.25 * Math.log(Math.tan(Math.PI / 4 + (0.4 * v * Math.PI) / 180)),
      top = m(83);
    return {
      svg: `<g transform="translate(${x} ${y}) scale(${k})"><path d="${window.LAND || ''}" fill="#252827" stroke="#8b918f" stroke-width=".55"/></g>`,
      at: (lo, la) => [x + (((lo + 180) * 1000) / 360) * k, y + (((((top - m(la)) * 180) / Math.PI) * 1000) / 360) * k],
    };
  };
  // 地图上的站点：引线、两层标签；断开的站点发红光
  const City = (p, x, y, name, ok, dx = 20, dy = 24) => {
    const bx = x + dx,
      by = y + dy;
    return (
      L(x, y, bx + 62, by + (dy < 0 ? 56 : 0), { s: ok ? '#9fd9c0' : '#ff6a5c', sw: 1.1 }) +
      (ok
        ? C(x, y, 9, { f: '#0f7a4d', o: 0.6 }) + C(x, y, 4, { f: '#25d88c' })
        : C(x, y, 34, { f: 'url(#we-rg)', k: 'pul' }) + C(x, y, 5, { f: '#ff3b2c' })) +
      R(bx, by, 124, 24, { f: '#c6cbc9' }) +
      T(bx + 7, by + 18, name, 17, { c: ok ? '#0c5a39' : '#8e0d0a', w: 600 }) +
      R(bx, by + 24, 124, 30, { f: ok ? '#08573a' : '#8b0406', o: 0.94 }) +
      T(bx + 9, by + 45, ok ? 'CONNECTED' : 'NO ANSWER', 18, { c: ok ? '#a9e6cd' : '#ff9d92' })
    );
  };

  /* ---------------------------------------------------------------- 共用定义。徽标默认是一座山，换成自己的：WE.emblem = '<g>…</g>' */
  const api = {
    emblem:
      '<g fill="none" stroke="currentColor"><circle cx="24" cy="24" r="22.6" stroke-width="1.6"/><circle cx="24" cy="24" r="18.4" stroke-width=".8"/><path d="M7.6 32.4L17 18.6l5 7L28.6 14.4 40.4 32.4" stroke-width="1.9"/><path d="M28.6 13V2.4M10.6 35.6h26.8M13.8 38.6h20.4" stroke-width="1.5"/><path d="M24 1.4v4M46.6 24h-4M1.4 24h4" stroke-width="1"/></g>',
  };
  const defs = () => `<defs><symbol id="we-em" viewBox="0 0 48 48">${api.emblem}</symbol>
  <pattern id="we-h1" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="skewX(-38)"><rect width="8.4" height="16" fill="#8f7c5c"/></pattern>
  <pattern id="we-h2" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="skewX(-38)"><rect width="4.4" height="9" fill="#e9ebea"/></pattern>
  <linearGradient id="we-mb" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#141616"/><stop offset="1" stop-color="#454a49"/></linearGradient>
  <linearGradient id="we-pl" x1="0" x2="0" y1="1" y2="0"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#bfe3ff"/><stop offset="1" stop-color="#3b8cff" stop-opacity="0"/></linearGradient>
  <radialGradient id="we-rg"><stop offset="0" stop-color="#ff2d1e" stop-opacity=".85"/><stop offset=".35" stop-color="#ff2d1e" stop-opacity=".45"/><stop offset="1" stop-color="#ff2d1e" stop-opacity="0"/></radialGradient>
  <linearGradient id="we-fb" x1="1" x2="0"><stop offset="0" stop-color="#dff6ff"/><stop offset=".18" stop-color="#4fd0ff"/><stop offset=".55" stop-color="#1a55d8" stop-opacity=".8"/><stop offset="1" stop-color="#152a8a" stop-opacity="0"/></linearGradient>
  <linearGradient id="we-fr" x1="1" x2="0"><stop offset="0" stop-color="#ffe6dc"/><stop offset=".18" stop-color="#ff5140"/><stop offset=".55" stop-color="#a3121a" stop-opacity=".8"/><stop offset="1" stop-color="#3a0812" stop-opacity="0"/></linearGradient></defs>`;
  const svg = (s, over) =>
    `<svg viewBox="0 0 1920 1080" preserveAspectRatio="xMidYMid meet" fill="${W}" aria-hidden="true" focusable="false"${over ? ' class="tp"' : ''}>${over ? '' : defs()}${s}</svg>`;
  // 把一块屏放进元素里；重画时保留中间的画布
  const mount = (el, b) => {
    const cv = el.querySelector('canvas');
    el.querySelectorAll('svg').forEach(s => s.remove());
    el.insertAdjacentHTML('afterbegin', svg(b.base));
    if (b.top) el.insertAdjacentHTML('beforeend', svg(b.top, 1));
    if (b.wire) {
      const c = cv || document.createElement('canvas'),
        w = b.wire;
      c.style.cssText = `left:${w.x / 19.2}%;top:${w.y / 10.8}%;width:${w.w / 19.2}%;height:${w.h / 10.8}%`;
      el.insertBefore(c, el.children[1] || null);
    } else cv?.remove();
    return el;
  };

  Object.assign(api, {
    dept,
    asset,
    T,
    R,
    P,
    L,
    C,
    E,
    I,
    G,
    Arc,
    Tri,
    Clip,
    each,
    pad,
    rng,
    q,
    Dot,
    HL,
    Bk,
    Tick,
    TickH,
    Grid,
    Cross,
    Warn,
    Hatch,
    Strip,
    Gauge,
    Plate,
    Box,
    Log,
    Head,
    Menu,
    Foot,
    Title,
    Rule3,
    Banner,
    Alarm,
    Unit,
    Keys,
    Table,
    Checks,
    Bars,
    Label,
    Lead,
    Region,
    Win,
    Notice,
    Bilingual,
    Progress,
    Clock,
    Chev,
    Radar,
    Plot,
    Trend,
    World,
    City,
    svg,
    mount,
  });
  window.WE = api;
})();
