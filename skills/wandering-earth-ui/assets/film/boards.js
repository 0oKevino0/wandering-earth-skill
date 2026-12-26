/* 完整例子里的六块屏幕。画法和 references/screens.md 里讲的一样，全部用 kit/screens.js 的笔画拼出来。
   做自己的页面时不要照抄这些屏：内容、机器、布局都换成自己的。想从零搭一块新屏，看 single 例子，更短。
   A 基地控制系统（发动机、升降井、雷达、网络）  B 自运算系统的点火流程  C 推进监控墙 */
(() => {
  const { R, P, L, C, T, I, G, Arc, Tri, each, pad, rng, q, HL, Bk, Tick, TickH, Grid, Cross, Warn, Strip } = WE,
    W = '#f1f3f2';
  const Pl = WE.Plate,
    Box = WE.Box;

  /* ------------------------------------------------------------------ A: control system */
  const A = {
    bg: '#0b0c0c',
    teal: '#4b7977',
    td: '#1c3b38',
    sal: '#f6ab8c',
    red: '#a90203',
    rt: '#e5513d',
    gp: '#8f9392',
    dp: '#3a3e3d',
    sand: '#c5b188',
    brown: '#8d5f40',
    grn: '#0a5c31',
    chev: '#14874f',
    gold: '#e5ae5c',
    cream: '#f6e3ba',
    dim: '#9ba29f',
    ink: '#121313',
  };
  const VIEWS = [
    ['engine', 'ENGINE', '发动机'],
    ['lift', 'LIFT', '升降井'],
    ['radar', 'RADAR', '雷达'],
    ['net', 'NETWORK', '全球网络'],
  ];
  const chromeA = (title, right, on) =>
    R(0, 0, 1920, 1080, { f: A.bg }) +
    `<use href="#we-em" x="28" y="26" width="48" height="48" color="${W}"/>` +
    R(92, 36, 302, 28, { f: A.teal }) +
    T(104, 58, title, 22, { ls: 5.2 }) +
    VIEWS.map(
      (v, i) =>
        `<g class="btn" data-go="${v[0]}">${R(410 + i * 132, 39, 116, 22, { f: v[0] === on ? '#e9ebea' : 'url(#we-mb)', s: W, sw: 1.2 })}${T(468 + i * 132, 55, v[1], 13, { a: 'middle', w: 600, c: v[0] === on ? A.ink : W, ls: 0.5 })}</g>`,
    ).join('') +
    Box(938, 39, 116, 22, 'SET UP', 13, { f: 'url(#we-mb)' }) +
    HL(1086, 58, 1286, { n: [0.33, 0.66] }) +
    [0, 1]
      .map(
        i =>
          R(1312 + i * 166, 38, 152, 23, { f: A.td }) +
          R(1308 + i * 166, 36, 3, 27, { f: W }) +
          R(1322 + i * 166, 44, 11, 11, { f: W }) +
          R(1326 + i * 166, 48, 3, 3, { f: A.td }) +
          T(1390 + i * 166, 55, 'SYSTEM-E0' + (i + 7), 13, { a: 'middle' }) +
          P(`M${1448 + i * 166} 46h9l-4.5 6z`, { f: W }),
      )
      .join('') +
    R(1652, 36, 240, 28, { f: A.teal }) +
    T(1772, 57, right, 21, { a: 'middle', ls: 3.2 }) +
    HL(28, 82, 1892, { sw: 1.2 });
  const footA =
    HL(28, 1056, 1892, { sw: 1.2 }) +
    R(28, 1008, 84, 30, { f: '#8f9392' }) +
    ['MONITOR', 'OF', 'PLUME'].map((s, i) => T(33, 1017 + i * 9, s, 8.5, { w: 600, c: '#151616' })).join('') +
    R(122, 1006, 5, 34, { f: A.sal }) +
    [1, 2, 3].map(i => Box(100 + i * 38, 1008, 28, 28, i, 19, { sw: 1.4, w: 500 })).join('') +
    R(270, 1014, 18, 18, { f: A.sal }) +
    R(277, 1021, 4, 4, { f: A.ink }) +
    Pl(298, 1012, 92, 21, 'SYSTEM', A.sal, A.ink, 15) +
    T(402, 1028, 'SETTING', 15) +
    Pl(472, 1013, 66, 19, 'AUX', A.gp, A.ink, 14) +
    R(1110, 1008, 782, 32, { s: W, sw: 1.4 }) +
    R(1122, 1014, 42, 2, { f: A.rt }) +
    T(1122, 1031, 'NEXT SHIFT 06:00', 14) +
    T(1882, 1031, 'JOINT CONTROL', 20, { a: 'end', ls: 0.8 }) +
    L(300, 1048, 1886, 1048, { sw: 1 }) +
    R(296, 1045, 12, 6, { f: W }) +
    R(1880, 1045, 12, 6, { f: W });
  const bannerA = (x, y, w, h, s, c, z) =>
    `<g class="ban">${R(x, y, w, h, { f: c })}${T(x + w / 2, y + h / 2 + z * 0.33, s, z, { a: 'middle', w: 600, ls: z * 0.035, k: 'bt' })}</g>`;
  const row2 = (t, s, x = 28, w = 1864, y = 118) =>
    T(x, y, t, 31, { ls: 0.4 }) +
    T(x, y + 24, s, 19) +
    R(x + 330, y - 20, 20, 20, { f: A.sal }) +
    R(x + 338, y - 12, 4, 4, { f: A.ink }) +
    Pl(x + 362, y - 20, 104, 20, 'SYSTEM', A.sal, A.ink, 16) +
    T(x + 482, y - 4, 'SETTING', 16) +
    Pl(x + 560, y - 20, 74, 19, 'AUX', A.gp, A.ink, 15) +
    T(x + 650, y - 4, 'MAINTENANCE', 16) +
    Pl(x + 836, y - 22, 240, 24, t === 'SHAFT LIFTS' ? 'SHAFT 06 CLOSED' : 'ROAD 08 CLOSED', '#c10407', W, 18) +
    T(x + 1092, y - 4, 'SETTING', 16) +
    (w > 1700 ? Pl(x + 1170, y - 20, 74, 19, 'AUX', A.gp, A.ink, 15) + T(x + 1260, y - 4, 'MAINTENANCE', 16) : '') +
    ['AUTO', 'AM', 'DETECTED'].map((v, i) => Pl(x + w - [250, 170, 104][i], y - 20, [72, 58, 104][i], 18, v, '#6b706e', W, 14)).join('') +
    R(x, y + 35, 206, 3, { f: W }) +
    R(x + 211, y + 35, 200, 3, { f: A.sal }) +
    R(x + 416, y + 35, 190, 3, { f: W }) +
    L(x + 612, y + 37, x + w, y + 37, { s: '#747977', sw: 1.4 });
  const gauge = (x, y, r, c, f, z = 1) =>
    C(x, y, r, { s: c, sw: 0.7, o: 0.55 }) +
    Arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + f * 6.28, { s: c, sw: 2.6 * z }) +
    Arc(x, y, r * 0.45, 0.4, 0.4 + 4.2, { s: c, sw: 1.2 * z }) +
    C(x, y, 1.6 * z, { f: c });
  // unit card: a machine, its states and four gauges; the whole card turns red when the unit is down
  const card = (x, y, w, h, code, down, img, k = 'engine') => {
    const c = down ? A.rt : W,
      r = rng(code.length * 97 + x + y),
      th = [x + 94, y + 34, w - 106, 122];
    return (
      R(x, y, w, h, { s: down ? '#c94a3a' : W, sw: 2, f: A.bg }) +
      T(x + 12, y + 26, code, 20, { c }) +
      T(x + 12, y + 46, 'STATE', 12.5, { c }) +
      Pl(x + 12, y + 52, 30, 14, down ? 'OFF' : 'ON', down ? '#ff8f7c' : A.sal, A.ink, 11) +
      Pl(x + 46, y + 52, 28, 14, 'NO', down ? '#5e1310' : '#7e8381', down ? A.rt : A.ink, 11) +
      T(x + 12, y + 86, 'MONITOR', 12.5, { c }) +
      T(x + 12, y + 122, 'STATE', 12.5, { c }) +
      T(x + 12, y + 138, down ? 'WARNING' : 'NORMAL', 14, { c: down ? A.rt : A.cream }) +
      T(x + 12, y + 158, 'POWER', 12.5, { c }) +
      T(x + 12, y + 174, down ? 'LOST' : (r() * 20 + 80) | 0, 14, { c: down ? A.rt : A.cream }) +
      R(...th, { f: down ? '#1d0504' : '#262929' }) +
      I(th[0] + 4, th[1] + 6, th[2] - 8, th[3] - 12, `lines/${k}-${down ? 'r' : 'w'}.webp`) +
      R(x + 10, y + h - 96, w - 20, 86, { s: down ? '#8f3227' : '#aeb3b1', sw: 1, f: down ? '#120404' : '#111313' }) +
      ['A', 'B', 'C', 'D']
        .map((s, i) => {
          const gx = x + 18 + (i * (w - 36)) / 4,
            gw = (w - 36) / 4 - 4;
          return (
            Bk(gx, y + h - 90, gw, 74, 5, { s: c, sw: 0.9 }) +
            T(gx + 5, y + h - 76, s, 13, { c }) +
            each(3, j => T(gx + gw - 3, y + h - 82 + j * 6, 'FUNCTION/' + 'FIR'[j] + 'PQ'[j & 1], 4.6, { a: 'end', c, o: 0.75 })) +
            gauge(gx + gw / 2, y + h - 46, 13.5, c, 0.3 + r() * 0.5) +
            T(gx + gw / 2, y + h - 22, 'DATA ANALYZING', 5.2, { a: 'middle', c, o: 0.8 })
          );
        })
        .join('')
    );
  };
  const tag = (x, y, w, s, z = 15) =>
    R(x, y - 12, w, 24, { f: A.bg, s: W, sw: 1.2 }) + T(x + w / 2, y + z * 0.35, s, z, { a: 'middle', w: 500 });
  const engine = on => {
    const cx = 565,
      Y = z => 546 - ((z + 640) / 3700) * 518,
      dn = [1, 4, 6];
    let s = chromeA('CONTROL SYSTEM', 'JOINT CONTROL', 'engine') + footA;
    s +=
      Cross(84, 96, 990, 890, 82, '#2b2f2e', 3) +
      L(124, Y(0), 1064, Y(0), { s: '#c9cdcb', sw: 1, d: '7 5' }) +
      R(124, Y(0), 298, 9, { f: 'url(#we-h2)', o: 0.5 }) +
      R(708, Y(0), 356, 9, { f: 'url(#we-h2)', o: 0.5 }) +
      T(1062, Y(0) + 27, 'SURFACE  0.00', 13, { a: 'end' });
    for (let z = 1200; z >= -3600; z -= 100)
      s +=
        L(58, Y(z), 58 + (z % 600 ? 7 : 16), Y(z), { sw: z % 600 ? 0.8 : 1.4 }) +
        (z % 600 ? '' : T(78, Y(z) + 4, (z > 0 ? '+' : z < 0 ? '−' : '') + pad(Math.abs(z), 4), 12));
    s +=
      L(58, Y(1200), 58, Y(-3600), { sw: 1 }) +
      T(44, 134, 'ENGINE 07', 37) +
      T(44, 162, 'STATE', 18) +
      `<g class="btn" data-set="lit"><rect x="38" y="164" width="114" height="33" fill="transparent"/>${Pl(44, 170, 48, 21, 'OFF', on ? '#6b706e' : A.sal, on ? W : A.ink, 15)}${Pl(98, 170, 48, 21, 'ON', on ? '#35d07f' : '#8f9392', on ? A.ink : W, 15)}</g>` +
      T(44, 218, 'MONITOR', 18) +
      each(6, i => R(44 + i * 18, 228, 11, 11, { f: W, o: 1 - i * 0.16 }));
    // lower left: running values; lower right: plan view
    s +=
      Bk(118, 632, 226, 156, 9) +
      T(130, 656, 'CORE', 19) +
      T(332, 656, on ? 'BURNING' : 'STAND BY', 13, { a: 'end', c: on ? '#35d07f' : A.gold }) +
      (on
        ? [
            ['PLUME PRESSURE', '88.4'],
            ['COOLANT', '−12.3'],
            ['CHAMBER TEMP', '9860'],
            ['FEED RATE', '61.7'],
            ['VIBRATION', '0.41'],
          ]
        : [
            ['PLUME PRESSURE', '00.0'],
            ['COOLANT', '−38.6'],
            ['CHAMBER TEMP', '0412'],
            ['FEED RATE', '00.0'],
            ['VIBRATION', '0.02'],
          ]
      )
        .map(
          (v, i) =>
            T(130, 682 + i * 21, v[0], 12.5, { c: '#c6cbc9' }) +
            T(332, 682 + i * 21, v[1], 15, { a: 'end', w: 600 }) +
            L(130, 688 + i * 21, 332, 688 + i * 21, { s: '#3f4443', sw: 1 }),
        )
        .join('') +
      [
        ['SYS', 846],
        ['EDIT', 878],
        ['HD 02', 900],
        ['SYS', 932],
      ]
        .map(v => Box(118, v[1], 48, 18, v[0], 11.5))
        .join('') +
      ['FUNCTION U', 'FUNCTION T', 'FUNCTION P'].map((v, i) => T(186, 856 + i * 13, v, 10.5)).join('') +
      T(186, 910, 'DATA   DATA', 12) +
      T(190, 928, '0', 13) +
      T(232, 928, '0', 13) +
      T(190, 944, '0', 13) +
      T(232, 944, '0', 13) +
      T(118, 972, 'DATA SYSTEM', 11.5, { c: A.dim });
    s +=
      R(800, 640, 262, 300, { s: W, sw: 1.2, f: '#0f1111' }) +
      Pl(800, 640, 96, 20, 'PLAN VIEW', '#d9dcda', A.ink, 13) +
      T(1054, 655, 'SECTION A-A', 12, { a: 'end' }) +
      I(816, 668, 230, 230, 'lines/engine-top-w.webp') +
      Bk(816, 668, 230, 230, 14, { s: A.sal, sw: 1.4 }) +
      T(812, 924, 'R 3160 M', 13) +
      T(1052, 924, '16 PIERS', 13, { a: 'end' });
    s +=
      [
        ['SYS', 252],
        ['EDIT', 300],
        ['HD 02', 322],
        ['SYS', 370],
      ]
        .map(v => Box(1026, v[1], 48, 18, v[0], 11.5))
        .join('') +
      ['R 67.5', 'E 02.3', 'C 9.53', '', 'R 61.2', 'E 02.1', 'C 9.48'].map((v, i) => T(1074, 520 + i * 12, v, 10.5, { a: 'end' })).join('');
    for (let i = 0; i < 9; i++)
      s += card(1110 + (i % 3) * 264, 104 + ((i / 3) | 0) * 298, 254, 286, 'ENGINE-' + pad(i + 1), !on && dn.includes(i));
    const lab =
      P(`M${cx} ${Y(1840)}L${cx + 150} ${Y(1840) - 62}h48`, { sw: 1.2 }) +
      C(cx, Y(1840), 4, { s: W, sw: 1.4 }) +
      tag(cx + 198, Y(1840) - 62, 116, 'THROAT 07') +
      P(`M${cx} ${Y(-2150)}L${cx - 168} ${Y(-2150) + 58}h-44`, { sw: 1.2 }) +
      C(cx, Y(-2150), 4, { s: W, sw: 1.4 }) +
      tag(cx - 392, Y(-2150) + 58, 180, 'REACTION CHAMBER') +
      P(`M${cx + 30} ${Y(-1050)}L${cx + 96} ${Y(-1050) - 34}h40`, { sw: 1.2 }) +
      C(cx + 30, Y(-1050), 3, { f: W }) +
      tag(cx + 136, Y(-1050) - 34, 112, 'SHAFT 420', 14);
    const plume = on
      ? G(R(cx - 30, 84, 60, Y(1800) - 84, { f: 'url(#we-pl)', o: 0.35 }) + R(cx - 11, 84, 22, Y(1800) - 84, { f: 'url(#we-pl)' }), {
          class: 'plume',
        })
      : '';
    return {
      base: s,
      top: plume + lab + bannerA(1258, 462, 488, 116, on ? 'IGNITION' : 'WARNING', on ? A.grn : A.red, 92),
      wire: {
        model: 'engine',
        still: 'lines/engine-w.webp',
        x: 60,
        y: 88,
        w: 1010,
        h: 916,
        o: {
          ortho: true,
          dist: 6,
          fov: 2 * Math.atan(0.885 / 6),
          pitch: 0.1,
          spin: 0.1,
          color2: on ? [0.75, 0.9, 1] : null,
          split: on ? 0.52 : 9,
          hidden: 0.15,
          width: 0.62,
          fill: [0.24, 0.26, 0.25],
        },
      },
    };
  };
  const lift = () => {
    let s = chromeA('MONITOR SYSTEM', 'JOINT CONTROL', 'lift') + footA + row2('SHAFT LIFTS', 'ICE FIELD TO LEVEL −05');
    const r = rng(5),
      top = 166,
      bot = 742,
      gy = 286,
      D = m => gy + m * 0.0876;
    s += `<clipPath id="cl1"><rect x="29" y="${top + 1}" width="1862" height="${bot - top - 2}"/></clipPath>`;
    let m =
      R(28, gy, 1864, bot - gy, { f: '#0e1010' }) +
      I(690, 176, 300, 134, 'lines/engine-w.webp') +
      [150, 236, 322, 408, 494, 1120, 1206, 1292].map(x => I(x, gy - 27, 66, 26, 'lines/truck-w.webp')).join('') +
      L(28, gy, 1892, gy, { sw: 2 });
    // strata: ice, lock, rock
    let ice = '';
    for (let i = 0; i < 90; i++) {
      const x = 30 + r() * 1850,
        y = gy + 4 + r() * 30,
        l = 8 + r() * 26;
      ice += `M${q(x)} ${q(y)}l${q(l)} ${q((r() - 0.5) * 9)}`;
    }
    m +=
      P(ice, { s: '#7f8c8a', sw: 1 }) +
      R(28, D(500), 1864, 26, { f: 'url(#we-h1)' }) +
      Pl(1690, D(500) + 4, 122, 18, 'PRESSURE LOCK', '#0b0c0c', W, 13);
    for (let k = 0; k < 13; k++) {
      let d = '',
        y = D(900) + k * 31;
      for (let x = 28; x <= 1892; x += 62) d += (d ? 'L' : 'M') + x + ' ' + q(y + Math.sin(x * 0.004 + k * 1.7) * 9 + (r() - 0.5) * 5);
      m += P(d, { s: '#262b2a', sw: 1.2 });
    }
    const lanes = [
      [300, 4800, 0.3, 1],
      [560, 3000, 0.74, 1],
      [840, 4800, 0.86, 0],
      [1130, 2000, 0.6, 0],
      [1390, 4800, 0.42, 1],
      [1650, 3000, 0.58, 1],
    ];
    // city levels: slab, blocks, label
    [
      [1000, '01', '2.1 M'],
      [2000, '02', '3.4 M'],
      [3000, '03', '3.3 M'],
      [4000, '04', '1.8 M'],
    ].forEach(v => {
      const y = D(v[0]) + 60;
      m += R(110, y, 1782, 7, { f: '#2a302e' }) + L(110, y, 1892, y, { sw: 1.4 }) + L(110, y + 7, 1892, y + 7, { s: '#6d7572', sw: 1 });
      let x = 126;
      while (x < 1870) {
        const w = 12 + r() * 30,
          h = 10 + r() * r() * 48;
        if (!lanes.some(l => l[0] + 34 > x && l[0] - 34 < x + w)) {
          m += R(x, y - h, w, h, { s: '#a9b1ae', sw: 1, f: '#131716' });
          let d = '';
          for (let j = y - h + 5; j < y - 4; j += 6) for (let i = x + 4; i < x + w - 3; i += 5) if (r() < 0.45) d += `M${q(i)} ${q(j)}h2`;
          m += P(d, { s: A.cream, sw: 1.6, o: 0.8 });
        }
        x += w + 3 + r() * 14;
      }
      m += T(44, y + 7, 'LEVEL −' + v[1], 13, { w: 600 }) + T(44, y - 9, v[2], 12, { c: A.cream });
    });
    lanes.forEach((l, i) => {
      const x = l[0],
        y1 = D(l[1]) + 40;
      m +=
        R(x - 30, gy, 60, y1 - gy, { f: '#0b0c0c' }) +
        L(x - 21, gy - 20, x - 21, y1, { sw: 1.8 }) +
        L(x + 21, gy - 20, x + 21, y1, { sw: 1.8 }) +
        L(x - 30, gy, x - 30, y1, { s: '#6d7572' }) +
        L(x + 30, gy, x + 30, y1, { s: '#6d7572' }) +
        L(x - 34, gy - 20, x + 34, gy - 20, { sw: 2 }) +
        L(x - 34, y1, x + 34, y1, { sw: 2 }) +
        T(x, gy - 28, 'SHAFT ' + pad(i + 1), 13, { a: 'middle' });
    });
    lanes.forEach((l, i) => {
      const x = l[0],
        up = l[3],
        cy = gy + (D(l[1]) - gy) * l[2];
      m += G(
        each(8, k =>
          P(
            `M${x - 13} ${cy + (up ? -92 : 92) - k * 12 * (up ? 1 : -1)}l13 ${up ? -9 : 9} 13 ${up ? 9 : -9}v8l-13 ${up ? -9 : 9}-13 ${up ? 9 : -9}z`,
            { f: A.chev },
          ),
        ),
        { class: 'chv' + (up ? '' : ' dn'), style: `animation-delay:${-i * 0.37}s` },
      );
      m += G(
        R(x - 30, cy - 40, 60, 80, { f: '#0b0c0c' }) +
          I(x - 42, cy - 50, 84, 100, 'lines/lift-w.webp') +
          P(`M${x + 50} ${cy - 48}h92v84l-10 10h-82z`, { f: '#1d2c2b', s: '#7e928f', sw: 1 }) +
          P(`M${x + 50} ${cy - 38}l-10-4 10-4z`, { f: W }) +
          T(x + 58, cy - 32, 'LIFT-' + pad(i + 1), 13, { w: 600 }) +
          [
            ['DEPTH', ((l[1] * l[2]) | 0) + '  M'],
            ['LOAD', ((r() * 40 + 60) | 0) + '  %'],
            ['SPEED', ((r() * 300 + 120) | 0) + '  M/MIN'],
          ]
            .map((v, j) => T(x + 58, cy - 16 + j * 23, v[0], 12, { w: 600 }) + T(x + 58, cy - 5 + j * 23, v[1], 11.5, { c: '#c4d2cf' }))
            .join(''),
        { class: 'cab', style: `--d:${up ? -46 : 40}px;animation-delay:${-i * 2.3}s` },
      );
    });
    s +=
      G(m, { 'clip-path': 'url(#cl1)' }) +
      R(28, top, 1864, bot - top, { s: W, sw: 2 }) +
      P(`M30 ${top + 2}h44v14l-9 9h-35z`, { f: A.sand }) +
      T(50, top + 19, 'LFT', 14, { a: 'middle', c: A.ink, w: 600 }) +
      R(82, top + 6, 70, 18, { f: '#4d5251' }) +
      P(`M88 ${top + 10}l8 5-8 5z`, { f: W }) +
      T(102, top + 20, 'STATE', 13) +
      R(162, top + 5, 4, 20, { f: A.cream }) +
      ['A', 'B', 'C'].map((v, i) => Box(176 + i * 22, top + 7, 16, 16, v, 11.5)).join('') +
      each(7, i => {
        const x = 262 + i * 25,
          y = top + 15;
        return [
          C(x, y, 6),
          R(x - 6, y - 6, 12, 12, { s: W }),
          Warn(x, y, 14, W),
          P(`M${x - 6} ${y}h12M${x} ${y - 6}v12`),
          P(`M${x - 6} ${y + 5}l6-11 6 11`),
          C(x, y, 6) + C(x, y, 2, { f: W }),
          R(x - 6, y - 4, 12, 8, { f: W }),
        ][i];
      }) +
      Pl(1800, top + 6, 84, 18, 'MONITOR', A.sand, A.ink, 13) +
      T(1784, top + 20, 'SURFACE  −84 °C     WIND  38 M/S', 13, { a: 'end' });
    s += Tick(30, gy, D(5000) - gy, 50, 1, { sw: 1 });
    for (let j = 0; j < 3; j++)
      for (let i = 0; i < 4; i++) {
        const x = 28 + i * 468,
          y = 756 + j * 82,
          n = i * 3 + j + 1,
          w = 460;
        s +=
          Pl(x + 6, y, 66, 14, 'NUMBER', '#3c4443', W, 11) +
          T(x + 92, y + 11.5, 'STATE', 11.5) +
          Pl(x + 142, y, 74, 14, 'STAND BY', '#59605e', W, 11) +
          T(x + 240, y + 11.5, 'NORMAL', 11.5) +
          R(x + 330, y + 2, 10, 10, { f: A.cream }) +
          T(x + 352, y + 11.5, '− ALL-' + (j + 1) + ' −', 11.5) +
          Box(x + 422, y, 14, 14, 'A', 10) +
          Box(x + 441, y, 14, 14, 'B', 10) +
          P(`M${x} ${y + 20}h${w}v48l-8 8h-${w - 8}z`, { f: '#1a2524' }) +
          R(x + 6, y + 26, 92, 44, { f: A.brown }) +
          T(x + 52, y + 54, 'LIFT-' + pad(n), 19, { a: 'middle' }) +
          T(x + 112, y + 36, 'POWER SYSTEM', 11.5) +
          T(x + 112, y + 46, 'NORMAL', 9.5, { c: '#c4d2cf' }) +
          T(x + 112, y + 60, 'PRESSURE SYSTEM', 11.5) +
          T(x + 112, y + 70, 'NORMAL', 9.5, { c: '#c4d2cf' }) +
          T(x + 220, y + 36, 'DOOR SENSORS', 11.5) +
          R(x + 220, y + 44, 90, 5, { f: '#4b5452' }) +
          R(x + 220, y + 44, 40 + r() * 50, 5, { f: A.cream }) +
          each(5, k => R(x + 220 + k * 5, y + 70 - k * 2.6, 3, 2 + k * 2.6, { f: W })) +
          T(x + 256, y + 70, '100%  TO BE DETECTED', 10) +
          T(x + w - 8, y + 36, 'HOLD', 11.5, { a: 'end' }) +
          Pl(x + w - 72, y + 44, 30, 14, 'YES', A.cream, A.ink, 11) +
          Pl(x + w - 38, y + 44, 30, 14, 'NO', A.gold, A.ink, 11);
      }
    return { base: s, top: bannerA(560, 470, 800, 100, 'LIFT-04 DESCENDING', A.red, 76) };
  };
  const radar = () => {
    let s = chromeA('MONITOR SYSTEM', 'DATA MONITORING', 'radar') + footA + row2('RADAR MONITORING', 'FOUR HAULERS OVERDUE', 390, 1502);
    const r = rng(21),
      names = ['HAULER', 'TOWER-C', 'HAULER', 'PLOUGH', 'HAULER', 'SCOUT', 'HAULER', 'TANKER'];
    s +=
      T(28, 110, 'CONVOY LIST', 18) +
      R(150, 101, 60, 4, { f: A.sal }) +
      R(216, 101, 60, 4, { f: '#c10407' }) +
      R(282, 101, 60, 4, { f: W }) +
      C(362, 103, 9, { sw: 2 }) +
      C(362, 103, 3.4, { sw: 1.4 }) +
      L(353, 103, 371, 103) +
      L(362, 94, 362, 112);
    for (let i = 0; i < 8; i++) {
      const y = 122 + i * 110,
        bad = i % 3 === 1;
      s +=
        R(28, y, 344, 102, { s: W, sw: 1.4 }) +
        P(`M28 ${y + 36}h118M146 ${y}v72M282 ${y}v72M28 ${y + 72}h344M282 ${y + 24}h90M282 ${y + 48}h90`, { sw: 1.4 }) +
        T(87, y + 25, 'YS ' + (4500000 + ((r() * 99999) | 0)), 16, { a: 'middle', c: bad ? A.rt : W }) +
        T(87, y + 60, names[i], 17, { a: 'middle' }) +
        T(214, y + 43, 'ID: ICE' + (351 + i * 7), 17, { a: 'middle' }) +
        T(327, y + 18, 3600 + ((r() * 60) | 0), 15, { a: 'middle' }) +
        T(327, y + 42, 'SPD 0' + ((40 + r() * 50) | 0), 15, { a: 'middle' }) +
        T(327, y + 66, 'LANE ' + pad(i + 3), 15, { a: 'middle' }) +
        Pl(204, y + 77, 74, 20, bad ? 'LOST' : 'LINE UP', bad ? '#c10407' : '#e8dcd2', bad ? W : A.ink, 14) +
        Pl(286, y + 77, 78, 20, 'DEPART', '#4b504f', W, 14);
    }
    const x0 = 390,
      y0 = 166,
      w = 1502,
      h = 828,
      cx = 1010,
      cy = 590,
      clip = 'cr1';
    s += `<clipPath id="${clip}"><rect x="${x0}" y="${y0}" width="${w}" height="${h}"/></clipPath>` + R(x0, y0, w, h, { f: '#0c0f0f' });
    let m =
      Cross(x0, y0, w, h, 92, '#242a29', 4) +
      [110, 230, 350, 470, 590, 710, 830].map(v => C(cx, cy, v, { s: '#c9cecc', sw: 1.2, o: 0.85 })).join('');
    m += I(cx - 900, cy - 900, 1800, 1800, 'lines/sweep.webp', { k: 'swp' }).replace(
      '<image',
      `<image style="transform-origin:${cx}px ${cy}px"`,
    );
    const pts = [
      [1560, 860, 1],
      [1730, 420, 2],
      [500, 330, 3],
      [560, 800, 4],
      [1420, 210, 5],
    ];
    m +=
      pts
        .map(
          p =>
            L(cx + 60, cy + 30, p[0], p[1], { d: '7 5', sw: 1.4 }) +
            Tri(p[0], p[1], 8, -Math.PI / 2, { f: W }) +
            T(p[0] + 14, p[1] + 6, 'POINT-' + p[2], 18),
        )
        .join('') +
      C(cx + 60, cy + 30, 16, { sw: 1.6 }) +
      C(cx + 60, cy + 30, 8, { f: '#c9cecc' });
    m +=
      each(30, i => {
        const a = 2.7 + r() * 0.9,
          d = 230 + r() * 330;
        return Tri(cx + d * Math.cos(a), cy + d * Math.sin(a), 8.5, 0, { f: '#f2574a' });
      }) +
      (() => {
        const put = [];
        let o = '';
        for (let n = 0; n < 900 && put.length < 30; n++) {
          const a = -1.05 + r() * 2.1,
            d = 100 + r() * 520,
            x = cx + d * Math.cos(a),
            y = cy + d * Math.sin(a);
          if (x > 1470 || put.some(p => Math.abs(p[0] - x) < 132 && Math.abs(p[1] - y) < 34)) continue;
          put.push([x, y]);
          o += G(
            R(x - 4, y - 4, 8, 8, { s: '#8fe0bd', sw: 1.6 }) +
              T(x + 9, y + 5, 'YS ' + (90000 + ((r() * 9999) | 0)) + '  T-0' + ((1 + r() * 8) | 0), 13) +
              T(x + 9, y + 19, ((100 + r() * 300) | 0) + "'" + ((100 + r() * 300) | 0) + '      ' + ((r() * 900 + 90) | 0), 13),
            { opacity: r() < 0.25 ? 0.45 : 1 },
          );
        }
        return o;
      })() +
      [
        ['BG', 1040, 300],
        ['LG', 1096, 336],
        ['LA', 1330, 372],
        ['BG', 940, 640],
        ['EU', 1250, 900],
      ]
        .map(
          (v, i) =>
            (i & 1 ? R(v[1] - 5, v[2] - 5, 10, 10, { s: W, sw: 1.5 }) : C(v[1], v[2], 5, { sw: 1.5 })) + T(v[1] + 11, v[2] + 6, v[0], 17),
        )
        .join('');
    s +=
      G(m, { 'clip-path': `url(#${clip})` }) +
      R(x0, y0, w, h, { s: W, sw: 2 }) +
      ['ICE FIELD EAST / ROAD 07, 38 KM', 'Wind 093 at 24 knots, visibility 1 200 metres, snow']
        .map((v, i) => T(406, 196 + i * 26, v, 19))
        .join('') +
      [
        ['Haulers on road:', '46'],
        ['Ploughs ahead:', '3'],
        ['Waiting at gate:', '8'],
        ['Lost contact:', '4'],
      ]
        .map((v, i) => T(406, 250 + i * 21, v[0], 15) + T(538, 250 + i * 21, v[1], 15))
        .join('');
    s +=
      R(1622, 184, 252, 566, { f: A.bg, s: W, sw: 1.4 }) +
      T(1634, 210, 'SELECT PROCEDURES', 19) +
      L(1622, 222, 1874, 222) +
      each(21, i => {
        const y = 230 + i * 24.6;
        return (
          R(1628, y, 220, 21, { f: i % 2 ? '#1b1f1e' : '#262a29' }) +
          R(1636, y + 5, 11, 11, i % 5 === 1 || i % 7 === 3 ? { f: W } : { s: W, sw: 1.3 }) +
          T(
            1656,
            y + 16,
            [
              'ALL',
              'ALL HAULERS LANE 4',
              'ALL TANKERS LANE 15',
              'CREW LINK',
              'ROAD 07 OUTBOUND',
              'ROAD 07 INBOUND',
              'ROAD 08 OUTBOUND',
              'DEPOT 19',
              'HOLD AT GATE 3',
              'PLOUGHS FIRST',
              'NO OVERTAKING',
            ][i % 11],
            14.5,
          )
        );
      }) +
      R(1854, 226, 14, 518, { f: '#4b504f' }) +
      R(1854, 240, 14, 126, { f: A.gold }) +
      R(408, 826, 240, 152, { f: A.bg, s: W, sw: 1.2 }) +
      P('M410 976l0-60 26-22 18 8 22-30 34 6 20-24 30 40 26 8 20 30 32 44z', { f: '#0b1c4a', s: '#3f63c0', sw: 1 }) +
      ['ICE DEPTH', 'ROAD 07', 'KM 0 TO 38'].map((v, i) => T(418, 846 + i * 17, v, 12)).join('');
    return { base: s, top: '' };
  };
  const net = () => {
    let s = R(0, 0, 1920, 1080, { f: '#050606' }) + chromeA('MONITOR SYSTEM', 'JOINT CONTROL', 'net').replace(/^<rect[^>]*>/, '');
    const y0 = 104;
    s += R(28, y0, 1864, 940, { s: W, sw: 1.8 }) + L(28, y0 + 78, 1892, y0 + 78, { sw: 1.4 });
    [
      ['EAST ASIA', 1, '#00d680', '#06301f'],
      ['SIBERIA', 0.84, '#b3050a', '#3b0204'],
      ['NORTH AMERICA', 0.72, '#b3050a', '#3b0204'],
    ].forEach((v, i) => {
      const x = 44 + i * 500;
      s +=
        R(x, y0 + 18, 346, 42, { s: W, sw: 2, f: '#2a2d2c' }) +
        R(x + 3, y0 + 21, 340 * v[1], 36, { f: v[2], k: 'pg' }) +
        T(x + 14, y0 + 47, v[0], 24, { c: i ? W : '#04301d', w: 600 }) +
        T(x + 362, y0 + 49, Math.round(v[1] * 100), 33, { c: i ? W : '#1fe08d', w: 600 }) +
        T(x + 424, y0 + 48, '%', 19, { c: i ? W : '#1fe08d' });
    });
    s += Pl(1570, y0 + 18, 304, 42, 'CONNECTING', '#151a30', W, 25, { s: W, sw: 1.8, t: { k: 'bt' } });
    const mx = 60,
      my = 214,
      k = 1.42;
    s +=
      `<clipPath id="cm1"><rect x="29" y="183" width="1486" height="828"/></clipPath>` +
      G(
        Grid(28, 182, 1488, 830, 62, '#1b1f1e') +
          Grid(28, 182, 1488, 830, 248, '#3a403e') +
          `<g transform="translate(${mx} ${my}) scale(${k})"><path d="${window.LAND || ''}" fill="#252827" stroke="#8b918f" stroke-width=".55"/></g>`,
        { 'clip-path': 'url(#cm1)' },
      ) +
      L(1516, 182, 1516, 1012, { sw: 1.4 });
    const G_ = (lo, la) => {
      const m = v => 1.25 * Math.log(Math.tan(Math.PI / 4 + (0.4 * v * Math.PI) / 180));
      return [mx + (((lo + 180) * 1000) / 360) * k, my + (((((m(83) - m(la)) * 180) / Math.PI) * 1000) / 360) * k];
    };
    const st = [
      ['HELSINKI', 26, 65, 1, -70, -84],
      ['YAKUTSK', 118, 62, 1, 10, -86],
      ['LEIPZIG', 12, 51, 1, -170, -70],
      ['XI AN', 108, 34, 0, -92, 34],
      ['SAPPORO', 142, 43, 0, 40, -48],
      ['NAGPUR', 79, 21, 1, -64, 46],
      ['WINNIPEG', -100, 54, 1, -40, -74],
      ['DENVER', -104, 40, 1, -150, 10],
      ['BRASILIA', -48, -15, 1, 20, 24],
      ['DURBAN', 29, -29, 1, -44, 26],
      ['ALICE SPRINGS', 134, -24, 1, -40, 38],
      ['ASTANA', 71, 51, 1, -150, -70],
      ['ASWAN', 32, 24, 1, -130, 20],
    ];
    st.forEach(v => {
      const [x, y] = G_(v[1], v[2]),
        bx = x + v[4],
        by = y + v[5],
        ok = v[3];
      s +=
        L(x, y, bx + 62, by + (v[5] < 0 ? 56 : 0), { s: ok ? '#9fd9c0' : '#ff6a5c', sw: 1.1 }) +
        (ok
          ? C(x, y, 9, { f: '#0f7a4d', o: 0.6 }) + C(x, y, 4, { f: '#25d88c' })
          : C(x, y, 34, { f: 'url(#we-rg)', k: 'pul' }) + C(x, y, 5, { f: '#ff3b2c' })) +
        R(bx, by, 124, 24, { f: '#c6cbc9' }) +
        T(bx + 7, by + 18, v[0], 17, { c: ok ? '#0c5a39' : '#8e0d0a', w: 600 }) +
        R(bx, by + 24, 124, ok ? 32 : 46, { f: ok ? '#08573a' : '#8b0406', o: 0.94 }) +
        (ok
          ? T(bx + 9, by + 47, 'CONNECTED', 19, { c: '#a9e6cd' })
          : T(bx + 9, by + 43, 'NOT', 18, { c: '#ff9d92' }) + T(bx + 9, by + 61, 'CONNECTED', 18, { c: '#ff9d92' }));
    });
    s +=
      R(44, 196, 5, 34, { f: W }) +
      T(58, 208, 'ENGINE LINE CHECK', 15) +
      T(58, 230, 'CALLING EVERY BASE', 20) +
      [
        'XI AN',
        'YAKUTSK',
        'SAPPORO',
        'NAGPUR',
        'WINNIPEG',
        'DENVER',
        'LEIPZIG',
        'HELSINKI',
        'BRASILIA',
        'ASWAN',
        'ALICE SPRINGS',
        'ASTANA',
        'DURBAN',
      ]
        .map(
          (v, i) =>
            T(44, 262 + i * 18, v, 12.5) +
            T(236, 262 + i * 18, i === 0 || i === 2 ? 'DISCONNECTED' : 'CONNECTED', 12.5, { a: 'end', c: i === 0 || i === 2 ? A.rt : W }),
        )
        .join('');
    s +=
      T(1532, 206, 'ROUTES', 17) +
      R(1654, 196, 224, 11, { s: W, sw: 1 }) +
      R(1656, 198, 168, 7, { f: 'url(#we-h2)' }) +
      R(1834, 194, 20, 15, { f: W }) +
      R(1860, 194, 18, 15, { f: A.sal }) +
      L(1532, 218, 1878, 218) +
      T(1532, 246, 'STATUS', 22, { c: A.gold }) +
      Pl(1614, 230, 152, 20, 'SECURE ACCESS', '#6b706e', W, 15) +
      ['LAT', 'LON', 'ST']
        .map((v, i) => T(1532 + i * 84, 268, v, 12) + T(1532 + i * 84, 283, ['36.10', '94.90', 'ACTIVE'][i], 12))
        .join('') +
      T(1878, 268, 'UPLOAD   23.45 GB', 12, { a: 'end' }) +
      T(1878, 283, 'DOWNLOAD   46.24 GB', 12, { a: 'end' }) +
      R(1524, 294, 360, 24, { f: '#8d9391' }) +
      ['BASE', 'ADDRESS', 'SWITCH', 'STATUS']
        .map((v, i) => T([1580, 1676, 1768, 1840][i], 311, v, 13.5, { a: 'middle', c: A.ink, w: 600 }))
        .join('');
    const r = rng(8),
      cn = { 0: 'ASWAN', 6: 'XI AN', 13: 'SAPPORO' };
    for (let i = 0; i < 27; i++) {
      const y = 321 + i * 25.4,
        bad = i === 6 || i === 13;
      s +=
        R(1524, y, 360, 23, { f: i === 0 ? '#118a57' : bad ? '#5d0c0f' : i % 2 ? '#0f2027' : '#0a161b' }) +
        T(1540, y + 16.5, i + 1, 13.5, { a: 'middle' }) +
        (cn[i] ? T(1590, y + 16.5, cn[i], 13.5, { a: 'middle', c: bad ? '#ff8f7c' : W }) : '') +
        T(1676, y + 16.5, `10.7.${(r() * 40) | 0}.${(r() * 250) | 0}`, 13.5, { a: 'middle', c: bad ? '#ff8f7c' : W }) +
        T(1768, y + 16.5, 'ON', 13.5, { a: 'middle' }) +
        T(1840, y + 16.5, bad ? 'ABNORMAL' : 'NORMAL', 13.5, { a: 'middle', c: bad ? '#ff8f7c' : W });
    }
    s +=
      L(28, 1012, 1892, 1012, { sw: 1.4 }) +
      ['HOME', 'FILE', 'EDIT', 'VIEW', 'PROJECT', 'LAYOUT', 'ACCOUNT', 'WINDOW', 'HELP']
        .map((v, i) => T(44 + [0, 66, 124, 182, 244, 334, 420, 516, 608][i], 1033, v, 15))
        .join('');
    return { base: s, top: '' };
  };

  /* ------------------------------------------------------------------ B: self-run system */
  const B = {
    bg: '#0c1414',
    pan: '#080d0d',
    line: '#5d6b69',
    cream: '#f3d9a4',
    gold: '#ebba73',
    brown: '#6f5638',
    tab: '#45706d',
    ban: '#213c3c',
    grey: '#b6b8b5',
    ol: '#636a5e',
    grn: '#014c25',
    W: '#eef0ea',
    dim: '#93a09c',
    ink: '#0d1312',
  };
  const chromeB =
    R(0, 0, 1920, 1080, { f: B.bg }) +
    T(14, 32, 'SELF-RUN SYSTEM', 25, { c: B.gold }) +
    T(1906, 32, 'SYSTEM 07.0.046', 23, { a: 'end' }) +
    ['FILE', 'EDIT', 'VIEW', 'PROJECT', 'BUILD', 'DEBUG', 'TEAM', 'TOOLS', 'TEST', 'ANALYZE', 'WINDOW', 'HELP']
      .map((v, i) => {
        const x = [14, 92, 168, 238, 334, 412, 500, 582, 666, 742, 850, 954][i];
        return v === 'ANALYZE' ? Pl(730, 50, 96, 25, v, '#6d7472', B.W, 19) : T(x, 69, v, 19);
      })
      .join('') +
    R(1592, 48, 314, 30, { s: B.line, sw: 1.4, f: B.pan }) +
    T(1604, 70, 'KEY HOLDERS', 19) +
    P('M1896 56v14l-10-7z', { f: B.W }) +
    each(8, i => R(16 + (i & 1) * 6, 90 + (i >> 1) * 7, 3, 3, { f: B.dim })) +
    R(32, 88, 52, 27, { f: '#4a514e' }) +
    T(46, 109, 'A', 19, { c: B.cream }) +
    P('M68 100h9l-4.5 5z', { f: B.W }) +
    Pl(92, 88, 28, 27, 'B', '#7c827f', B.W, 19) +
    P('M140 94l12 8-12 8z', { f: B.W }) +
    T(162, 109, 'RUN ON ENGINE 07', 19) +
    P('M378 100h7l-3.5 5z', { f: B.W }) +
    [
      ['Full burn', 396, 180],
      ['Step', 594, 130],
      ['Dry run', 740, 146],
    ]
      .map(
        v =>
          R(v[1], 88, v[2], 28, { s: B.line, sw: 1.3, f: B.pan }) +
          T(v[1] + 10, 109, v[0], 18) +
          P(`M${v[1] + v[2] - 18} 100h9l-4.5 5z`, { f: B.W }),
      )
      .join('') +
    L(900, 88, 900, 116, { s: B.line }) +
    ['LINES', 'PUMPS', 'COILS'].map((v, i) => Pl(916 + i * 134, 88, 122, 28, v, B.ol, B.W, 18)).join('') +
    R(1348, 88, 330, 28, { s: B.line, sw: 1.3, f: B.pan }) +
    T(1360, 109, 'FIND A PART', 18) +
    C(1658, 101, 6, { s: B.dim, sw: 1.6 }) +
    L(1662, 106, 1668, 112, { s: B.dim, sw: 1.6 }) +
    R(1692, 88, 102, 28, { s: B.line, sw: 1.3 }) +
    T(1704, 109, 'PREV', 18) +
    R(1806, 88, 100, 28, { s: B.line, sw: 1.3 }) +
    T(1816, 109, 'NEXT', 18) +
    T(14, 1072, 'LINK 4 OF 4', 14) +
    T(262, 1072, 'ZOOM   100%', 14) +
    T(462, 1072, 'LINE 046   COL 07', 14) +
    T(1692, 1072, 'FREE 1.2 PB', 14, { a: 'end' }) +
    T(1906, 1072, 'LINE ENCRYPTED', 14, { a: 'end' });
  const tree = (() => {
    const it = [
      [1, 'PIER RING', 1],
      [2, 'PIERS 01-16'],
      [2, 'BEARING PADS'],
      [2, 'ANCHOR BOLTS M160'],
      [2, 'THERMAL JOINTS'],
      [2, 'ICE SENSORS'],
      [2, '#SETTLEMENT'],
      [2, 'SHEET YS-07-114'],
      [1, 'THROAT', 1],
      [2, 'LINER'],
      [2, 'FIELD COILS', 1],
      [3, 'COILS 01-48', 1],
      [4, 'LEADS'],
      [4, 'CLAMPS', 1],
    ];
    for (let i = 0; i < 12; i++) it.push([5, 'CLAMP 07-C-' + pad(i + 1)]);
    return it;
  })();
  const treeB =
    R(14, 134, 460, 916, { s: B.line, sw: 1.4, f: B.pan }) +
    T(26, 158, 'PARTS OF ENGINE 07', 19) +
    each(40, i => R(196 + i * 6.6, 148 + (i & 1) * 5, 2.6, 2.6, { f: B.dim })) +
    T(26, 188, 'DRAWINGS——<tspan fill="' + B.gold + '">PARTS</tspan>——TESTS', 18, { c: B.dim }) +
    R(16, 202, 456, 28, { s: B.line, sw: 1 }) +
    T(26, 223, 'LINE ENCRYPTED', 18) +
    R(440, 202, 32, 28, { f: '#7c827f' }) +
    P('M450 213h12l-6 7z', { f: B.cream }) +
    R(16, 236, 456, 28, { f: B.brown }) +
    P('M26 246h11l-5.5 8z', { f: B.W }) +
    T(46, 257, 'AS BUILT, REVISION 46', 18) +
    tree
      .map((v, i) => {
        const x = 20 + v[0] * 15,
          y = 288 + i * 29.4;
        return y > 1040
          ? ''
          : v[0] === 5
            ? T(x, y, '· ' + v[1], 17.5)
            : (v[2] ? P(`M${x} ${y - 11}h11l-5.5 8z`, { f: B.W }) : P(`M${x + 2} ${y - 13}l8 5.5-8 5.5z`, { f: B.W })) +
              T(x + 18, y, v[1], 18);
      })
      .join('');
  const LOG = [
    'YS-07 BOOT   CORES 00-63 ONLINE',
    'READ MAINTENANCE LOG   1 284 ENTRIES   0 OPEN',
    'LINE TO CONTROL TOWER 03 AND COMMAND HALL   4 OF 4 FIBRES UP',
    '',
    'FEED PUMP A1   SPEED 2 980   PRESSURE 31.2   READY          FEED PUMP A2   SPEED 2 980   PRESSURE 31.0   READY',
    'FEED PUMP B1   SPEED 2 975   PRESSURE 30.8   READY          FEED PUMP B2   SPEED 0 000   PRESSURE 00.0   SPARE',
    'FEED PUMP C1   SPEED 2 981   PRESSURE 31.4   READY          FEED PUMP C2   SPEED 2 979   PRESSURE 31.1   READY',
    '',
    'COOLANT RING   12 OF 12 VALVES OPEN',
    'SHAFT DOORS   CLOSED AND LATCHED',
    'LIFTS 01 TO 06   PARKED AT LEVEL −05',
    '',
    'People clear of the pier ring. Last badge out 02:41.',
    'Road 07 closed at marker 12. Convoy waits at marker 19.',
    '# reading the chamber',
    'Wall temperature: 412 K',
    'Field coils: 48 of 48 cold',
    'Faults open: 0',
    'Overrides in force: 0',
    'Last full burn: 2026-12-19 06:00, 72 minutes',
    'Throat wear: 3.1 mm of 40',
    'Axis error: 0.02 degrees',
    'Crew on shift: 214',
    'Kettle in the tower: on',
    'Waiting for two keys',
  ];
  const mainB =
    [
      ['SEQUENCE', 486, 460, 1],
      ['PUMP BALANCE', 954, 460],
      ['KEYS', 1422, 484],
    ]
      .map(
        v =>
          R(v[1], 134, v[2], 30, { s: B.line, sw: 1.4, f: B.pan }) +
          T(v[1] + 10, 156, v[0], 19, { c: v[3] ? B.gold : B.W }) +
          P(`M${v[1] + v[2] - 22} 146h12l-6 7z`, { f: B.W }),
      )
      .join('') + R(486, 174, 1420, 876, { s: B.line, sw: 1.4, f: '#060909' });
  const win = (id, x, y, w, h, tab, body, foot = 1) =>
    `<g class="win" id="${id}" style="transform-origin:${x + w / 2}px ${y + h / 2}px">` +
    ['SET', 'CHECK', 'CLEAR', 'READY']
      .map((v, i) => Pl(x + i * 106, y, 106, 17, v, i === tab ? B.cream : B.tab, i === tab ? B.ink : B.W, 13.5))
      .join('') +
    R(x, y + 17, w, h - 17, { f: '#0f1919', s: B.cream, sw: 1 }) +
    R(x, y + 16, w, 3.4, { f: B.cream }) +
    T(x + 9, y + 37, 'VIEW   |   EDIT   |   RECORD', 14) +
    T(x + w - 330, y + 37, 'UNITS       SHARE', 13.5) +
    R(x + w - 176, y + 24, 120, 17, { s: B.W, sw: 1 }) +
    T(x + w - 170, y + 37, 'TYPE', 12.5) +
    [0, 1].map(i => R(x + w - 46 + i * 21, y + 24, 16, 16, { s: B.W, sw: 1.3 })).join('') +
    L(x + 6, y + 46, x + w - 6, y + 46, { s: B.line }) +
    G(body, { class: 'wb' }) +
    (foot
      ? R(x, y + h - 22, w, 22, { f: B.pan, s: B.cream, sw: 1 }) +
        R(x + 8, y + h - 16, 9, 9, { f: B.W }) +
        T(x + 24, y + h - 6, 'TWO-KEY RELEASE', 13.5) +
        ['MEASURED', 'PLANNED', 'LIMITS', 'HISTORY']
          .map((v, i) =>
            Pl(x + w - 438 + i * 92, y + h - 18, 88, 14, v, i === tab ? B.cream : B.pan, i === tab ? B.ink : B.W, 9.5, { s: B.W, sw: 0.8 }),
          )
          .join('') +
        T(x + w - 62, y + h - 7, 'TYPE', 11)
      : '') +
    '</g>';
  const banB = (id, x, y, w, h, a, b, big) =>
    `<g class="wbn" id="${id}" style="transform-origin:${x + w / 2}px ${y + h / 2}px">` +
    R(x, y, w, h, { f: B.ban }) +
    R(x - 4, y - 2, big ? 9 : 5, h + 4, { f: B.cream }) +
    R(x + w - (big ? 5 : 1), y - 2, big ? 9 : 5, h + 4, { f: B.cream }) +
    T(x + w / 2, y + h * 0.47, a, big ? 54 : 27, { a: 'middle', c: big ? B.gold : B.W, ls: big ? 6 : 3 }) +
    T(x + w / 2, y + h * 0.83, b, big ? 27 : 17, { a: 'middle', c: big ? B.gold : B.W, ls: big ? 1.6 : 0.6 }) +
    '</g>';
  const selfrun = () => {
    const base = chromeB + treeB + mainB + G(LOG.map((v, i) => T(500, 202 + i * 31, v, 19, { k: 'ln' })).join(''), { id: 'blog' });
    const w1 =
      R(12, 262, 916, 40, { f: '#000', s: '#777', sw: 1 }) +
      R(14, 264, 912, 36, { f: B.grey, id: 'pg-bar' }) +
      T(470, 290, '100.00%', 22, { a: 'middle', id: 'pg-num', w: 600, c: '#101615' }) +
      LOG.slice(4, 24)
        .map((v, i) => T(16, 330 + i * 17.4, v, 13.5))
        .join('');
    const w2 =
      each(4, j => each(9, i => I(974 + i * 102, 240 + j * 92, 52, 82, 'lines/truck-top-w.webp', { p: 'xMidYMid meet' }))) +
      Tick(946, 236, 372, 40, 1, { s: B.cream, sw: 1 }) +
      Tick(1904, 236, 372, 40, -1, { s: B.cream, sw: 1 });
    const w3 =
      I(960, 706, 316, 316, 'lines/engine-top-w.webp', { k: 'rot' }) +
      C(1118, 864, 170, { s: B.cream, sw: 1, d: '3 7' }) +
      I(1330, 700, 520, 332, 'lines/engine-w.webp') +
      L(1330, 940, 1880, 940, { s: B.line, d: '6 5' }) +
      Tick(906, 700, 326, 40, 1, { s: B.cream, sw: 1 }) +
      T(1870, 720, 'ENGINE 07', 20, { a: 'end' }) +
      T(1870, 742, 'PLUME AXIS 90.00', 14, { a: 'end', c: B.cream });
    const s1 = G(
      win('w1', 0, 200, 940, 506, 1, w1) +
        win('w2', 938, 176, 976, 470, 1, w2) +
        win('w3', 896, 638, 1014, 420, 2, w3) +
        banB('n1', 268, 470, 420, 78, '自检完成', 'SELF CHECK COMPLETE') +
        banB('n2', 1236, 372, 420, 78, '车队撤离完成', 'CONVOY IS CLEAR') +
        banB('n3', 1180, 846, 420, 78, '发动机就绪', 'ENGINE 07 READY') +
        banB('n4', 512, 560, 860, 148, '点火许可已下达', 'CLEARED FOR IGNITION', 1),
      { id: 'st1' },
    );
    // second state: synchronised countdown
    const r = rng(31),
      ck = [
        'PUMP A1',
        'PUMP A2',
        'PUMP B1',
        'PUMP C1',
        'PUMP C2',
        '',
        'COOLANT RING',
        'SHAFT DOORS',
        'LIFT 01',
        'LIFT 02',
        'LIFT 03',
        'LIFT 04',
        'LIFT 05',
        'LIFT 06',
        '',
        'ROAD 07',
        'ROAD 08',
        'BADGES OUT',
        'SIRENS',
        '',
        'PIERS 01-04',
        'PIERS 05-08',
        'PIERS 09-12',
        'PIERS 13-16',
        'THROAT LINER',
        '',
        'POWER A',
        'POWER B',
        'BATTERY HALL',
        'TOWER LINE',
      ],
      ck2 = [
        'FIELD COILS',
        'COIL COOLING',
        'IGNITER A',
        '',
        'IGNITER B',
        'FEED SCREW',
        'ROCK CRUSHER',
        'HOPPER',
        'DUST FILTER',
        '',
        'PLUME CAMERA',
        'AXIS LASER',
        'WIND MAST',
        'SEISMOMETER',
        'THERMOMETER',
        'MICROPHONES',
        'CLOCK',
        '',
        'KEY ONE',
        'KEY TWO',
        'COMMAND HALL',
        'TOWER 03',
        'MEDICAL',
        '',
        'FIRE CREW',
        'ICE CREW',
        'NIGHT SHIFT',
        '',
        'PLUME',
        'FEED',
      ];
    const col = (a, x) =>
      a
        .map((v, i) =>
          v
            ? R(x, 150 + i * 29.6, 20, 20, { s: B.line, sw: 1.4, f: '#1d2827' }) +
              (r() < 0.5 ? P(`M${x + 10} ${154 + i * 29.6}l6 6-6 6-6-6z`, { s: B.gold, sw: 1.8, k: 'ckd' }) : '') +
              L(x + 30, 160 + i * 29.6, x + 52, 160 + i * 29.6, { s: B.dim, d: '5 4 3 3', sw: 1.6 }) +
              T(x + 62, 166 + i * 29.6, v, 17.5)
            : '',
        )
        .join('');
    const s2 = G(
      R(0, 128, 1920, 928, { f: B.bg }) +
        R(14, 134, 534, 916, { s: B.line, sw: 1.4 }) +
        col(ck, 34) +
        col(ck2, 300) +
        P('M272 390v344h26M272 390h26', { s: B.W, sw: 1.4 }) +
        R(560, 134, 800, 54, { s: B.line, sw: 1.4 }) +
        R(576, 154, 13, 13, { f: B.W }) +
        T(602, 174, 'TIME TO LUNAR NEW YEAR', 36) +
        R(560, 188, 800, 176, { s: B.line, sw: 1.4, f: B.pan }) +
        ['d', 'h', 'm', 's']
          .map(
            (v, i) =>
              `<text x="${642 + i * 206}" y="312" font-size="112" text-anchor="middle" data-count="${v}" class="dig">00</text>` +
              T(700 + i * 206, 350, ['day', 'hour', 'min', 's'][i], 26, { a: 'end' }) +
              (i < 3 ? T(745 + i * 206, 304, ':', 92, { a: 'middle' }) : ''),
          )
          .join('') +
        `<g class="ban">${R(560, 364, 800, 164, { f: B.grn })}${T(960, 446, '点火程序运行中', 58, { a: 'middle', ls: 8, k: 'bt' })}${T(960, 500, 'IGNITION SEQUENCE RUNNING', 34, { a: 'middle', ls: 1.4, k: 'bt' })}</g>` +
        R(1374, 134, 532, 54, { s: B.line, sw: 1.4, f: '#3a4240' }) +
        T(1392, 170, 'IGNITION SEQUENCE LOADED', 24) +
        R(1374, 188, 532, 246, { s: B.line, sw: 1.4, f: B.pan }) +
        G(
          LOG.slice(4, 24)
            .map((v, i) => T(1392, 212 + i * 15.6, v.split('          ')[0], 12.5))
            .join(''),
          { 'clip-path': 'url(#cb2)' },
        ) +
        `<clipPath id="cb2"><rect x="1374" y="190" width="530" height="240"/></clipPath>` +
        R(560, 446, 1346, 604, { s: B.line, sw: 1.4 }) +
        R(560, 364, 800, 164, { f: B.grn }) +
        `<g class="ban">${T(960, 446, '点火程序运行中', 58, { a: 'middle', ls: 8, k: 'bt' })}${T(960, 500, 'IGNITION SEQUENCE RUNNING', 34, { a: 'middle', ls: 1.4, k: 'bt' })}</g>` +
        TickH(1372, 462, 520, 40, 1, { sw: 1.4 }) +
        TickH(576, 1034, 1316, 100, -1, { sw: 1.4 }) +
        I(620, 548, 1226, 470, 'lines/thruster-w.webp') +
        Bk(600, 546, 1266, 474, 22, { sw: 1.6 }) +
        T(620, 576, 'THRUSTER 03', 22) +
        T(1846, 576, 'STAND BY', 20, { a: 'end', c: B.gold }),
      { id: 'st2' },
    );
    return { base, top: s1 + s2 };
  };

  /* ------------------------------------------------------------------ C: propulsion supervision */
  const V = {
    bg: '#0f0d1b',
    line: '#8d90a6',
    grid: '#211f37',
    bar: '#2b2a47',
    steel: '#4a7ea5',
    grn: '#35c776',
    red: '#b1121b',
    rt: '#f2493f',
    W: '#eef0f6',
    dim: '#8a8ea8',
    mint: '#7fe0bd',
    ink: '#0f0d1b',
  };
  const wall = () => {
    let s =
      R(0, 0, 1920, 1080, { f: V.bg }) +
      R(18, 18, 1884, 3, { f: V.W }) +
      R(18, 24, 1884, 2, { f: V.steel }) +
      R(18, 28, 1884, 54, { f: V.bar }) +
      T(28, 49, 'PROPULSION SUPERVISION', 19, { c: V.grn, w: 600 }) +
      ['FILE', 'EDIT', 'VIEW', 'PROJECT', 'BUILD', 'DEBUG', 'TEAM', 'TOOLS', 'TEST', 'ANALYZE', 'WINDOW', 'HELP']
        .map((v, i) => T(28 + i * 78, 72, v, 15) + L(88 + i * 78, 61, 88 + i * 78, 74))
        .join('') +
      R(1678, 38, 214, 28, { f: '#3c4f74', s: '#9fb4d2', sw: 1.3 }) +
      T(1690, 59, 'ENGINE STATUS', 19) +
      P('M1872 48h12l-6 8z', { f: V.W });
    const blk = [
        ['DAMAGED', '', 'we-fr', 'thruster-r', 1],
        ['WARNING', 'POWER OVERLOAD', 'we-fr', 'thruster-w', 1],
        ['', '', 'we-fb', 'thruster-w', 0],
      ],
      r = rng(17);
    blk.forEach((b, i) => {
      const x = 18,
        y = 94 + i * 324,
        w = 648,
        h = 314,
        rd = b[4],
        c = rd ? V.rt : V.grn;
      s +=
        R(x, y, w, h, { s: V.line, sw: 1.4 }) +
        Grid(x, y, w, h, 27, V.grid) +
        Cross(x, y, w, h, 81, '#4d4b6b', 4) +
        T(x + 14, y + 28, 'THRUSTER BLOCK   03-07-0' + (i + 1), 18) +
        T(x + 14, y + 44, rd ? 'STATUS ABNORMAL' : 'STATUS NORMAL', 10.5, { c }) +
        each(4, k => R(x + 412 + k * 22, y + 16, 14, 14, { s: V.W, sw: 1.2 })) +
        P(`M${x + 414} ${y + 18}l10 10m0-10l-10 10`, { sw: 1 });
      if (i) s += R(x + 26, y + 116, 178, 52, { f: `url(#${b[2]})`, k: 'flm' });
      s +=
        I(x + 150, y + 62, 326, 160, 'lines/' + b[3] + '.webp', { o: i === 0 ? 0.9 : 1 }) +
        P(
          `M${x + 24} ${y + 78}h-10v128h10M${x + 14} ${y + 110}h7M${x + 14} ${y + 142}h7M${x + 14} ${y + 174}h7M${x + 490} ${y + 78}h10v128h-10M${x + 500} ${y + 110}h-7M${x + 500} ${y + 142}h-7M${x + 500} ${y + 174}h-7`,
          { sw: 1.6 },
        );
      s +=
        ['TOTAL IMPULSE (N-S)', 'DELAY (S)', 'MAXIMUM LOAD (S)'].map((v, k) => T(x + 24, y + 252 + k * 22, v, 18)).join('') +
        each(6, k => {
          const px = x + 352 + (k % 2) * 82,
            py = y + 240 + ((k / 2) | 0) * 22,
            bad = rd && r() < 0.7;
          return (
            Box(px, py, 13, 14, '·', 14, { f: V.bg, sw: 1 }) +
            R(px + 17, py, 58, 14, { s: V.W, sw: 1 }) +
            T(px + 46, py + 11, bad ? 'BROKEN' : 'NORMAL', 10.5, { a: 'middle', c: bad ? V.rt : V.W })
          );
        });
      s += each(6, k => {
        const py = y + 24 + k * 47;
        return (
          R(x + 516, py, 20, 20, { s: V.W, sw: 1.2 }) +
          C(x + 526, py + 10, 5.4, { s: c, sw: 1.4 }) +
          [0, 1, 2, 3].map(j => R(x + 544 + j * 5, py + 7, 3, 6, { f: j ? V.W : V.dim })).join('') +
          T(x + 572, py + 3, ['VACUUM THRUST', 'ISP VACUUM', 'ISP SEA LEVEL', 'C/C PRES', 'NOZZLE AREA', 'MIXING RATIO'][k], 9.5) +
          R(x + 572, py + 8, 10, 13, { s: V.W, sw: 0.9 }) +
          R(x + 585, py + 8, 52, 13, { s: V.W, sw: 0.9 }) +
          T(x + 611, py + 18, rd ? 'ABNORMAL' : 'NORMAL', 9.5, { a: 'middle', c })
        );
      });
      if (b[0])
        s +=
          R(x + 246, y + 102, 226, 78, { f: '#160309', s: V.rt, sw: 1.8 }) +
          Warn(x + 280, y + 141, 34, V.rt) +
          T(x + 384, y + (b[1] ? 138 : 151), b[0], 30, { a: 'middle', c: V.rt, w: 600, ls: 2.4, k: 'bt' }) +
          (b[1] ? T(x + 384, y + 164, b[1], 16, { a: 'middle', c: V.rt, ls: 1 }) : '');
      const X = 676,
        u = 296;
      s +=
        R(X, y, u, h, { s: V.line, sw: 1.4 }) +
        R(X + 10, y + 20, u - 20, 20, { f: V.steel }) +
        T(X + 16, y + 35, 'THRUSTER-0' + (i + 1), 14, { w: 600 }) +
        T(X + 226, y + 34, 'OPERATION SYSTEM', 10.5, { a: 'end' }) +
        T(X + u - 16, y + 35, 'A-0' + (i + 1), 14, { a: 'end' }) +
        T(X + 10, y + 13, 'ENGINE MONITOR', 8.5) +
        Pl(X + 10, y + 46, 110, 11, 'OPERATING PARAMETERS', '#c9ccd6', V.ink, 8.5) +
        Pl(X + 128, y + 46, 50, 11, 'TANK 0' + (i + 1), '#c9ccd6', V.ink, 8.5);
      [0, 1, 2].forEach(g => {
        const gy = y + 74 + g * 50;
        s +=
          T(X + 74, gy, 'UNIT ' + (g + 1), 9.5) +
          each(3, k => {
            const f = rd && i === 0 ? 1 : 0.4 + r() * 0.58,
              yy = gy + 6 + k * 10;
            return (
              R(X + 74, yy, 56, 7.4, { f: V.steel }) +
              R(X + 138, yy + 1.6, 128, 4, { f: '#343353' }) +
              R(X + 138, yy + 0.8, 128 * f, 5.6, { f: rd ? (i === 1 && k === 1 ? V.W : V.red) : k % 2 ? V.W : V.mint }) +
              T(X + 288, yy + 6.6, (f * 100).toFixed(0) + '%', 7.5, { a: 'end' })
            );
          });
      });
      s +=
        each(5, k => Arc(X + 74, y + 145, 26 + k * 9, Math.PI * 0.5 + 0.1 * k, Math.PI * 1.5 - 0.1 * k, { sw: 0.9, s: V.line })) +
        each(8, k => {
          const px = X + 10 + (k % 4) * 70,
            py = y + 236 + ((k / 4) | 0) * 19;
          return (
            R(px, py, 10, 13, { s: V.W, sw: 0.9 }) +
            R(px + 13, py, 50, 13, { s: V.W, sw: 0.9 }) +
            T(px + 38, py + 10, ((r() * 90 + 10) | 0) + ' ' + pad((r() * 999) | 0, 3), 9.5, { a: 'middle' })
          );
        }) +
        R(X + 10, y + 284, u - 20, 18, { f: '#3b3a5c' }) +
        T(X + 16, y + 297, 'DATA NULL', 11);
      if (b[0])
        s +=
          R(X + 58, y + 108, 196, 62, { f: '#160309', s: V.rt, sw: 1.6 }) +
          Warn(X + 86, y + 139, 26, V.rt) +
          T(X + 176, y + (b[1] ? 137 : 147), b[0], 24, { a: 'middle', c: V.rt, w: 600, ls: 2 }) +
          (b[1] ? T(X + 176, y + 157, b[1], 12, { a: 'middle', c: V.rt }) : '');
    });
    // orbit plot
    const ox = 982,
      oy = 94,
      ow = 560,
      oh = 632,
      cx = 1272,
      cy = 398;
    s +=
      R(ox, oy, ow, oh, { s: V.line, sw: 1.4 }) +
      Grid(ox + 48, oy + 46, ow - 66, oh - 104, 24, V.grid) +
      Cross(ox + 48, oy + 46, ow - 66, oh - 104, 96, '#5a5878', 5) +
      P(`M${ox + 48} ${oy + 40}V${oy + oh - 52}H${ox + ow - 14}`, { sw: 1.6 }) +
      T(ox + 30, oy + 28, 'X 10^8', 15) +
      [
        ['2', -168],
        ['0', 0],
        ['−2', 168],
      ]
        .map(v => T(ox + 38, cy + v[1] + 6, v[0], 19, { a: 'end' }) + L(ox + 44, cy + v[1], ox + 52, cy + v[1]))
        .join('') +
      T(ox + 58, oy + oh - 28, 'X(M)', 15) +
      T(ox + 26, oy + oh - 66, 'Y(M)', 15, { t: `rotate(-90 ${ox + 26} ${oy + oh - 66})` });
    s +=
      `<ellipse cx="${cx}" cy="${cy}" rx="222" ry="238" fill="none" stroke="${V.W}" stroke-width="1.6"/>` +
      `<ellipse cx="${cx}" cy="${cy}" rx="104" ry="108" fill="none" stroke="${V.rt}" stroke-width="1.3"/>` +
      `<path id="dev" d="M${cx - 130} ${cy + 193}C${cx - 330} ${cy + 60} ${cx - 210} ${cy - 210} ${cx - 40} ${cy - 124}" fill="none" stroke="${V.rt}" stroke-width="1.6" stroke-dasharray="7 6" class="dsh"/>` +
      L(cx, cy, cx, cy - 238, { d: '4 5' }) +
      L(cx, cy, cx - 222, cy, { d: '4 5' }) +
      I(cx - 46, cy - 46, 92, 92, 'lines/globe.webp') +
      I(cx + 116, cy + 168, 44, 44, 'lines/moon.webp') +
      Bk(cx + 108, cy + 160, 60, 60, 11, { sw: 1.8 }) +
      T(cx + 138, cy + 238, 'MOON', 15, { a: 'middle' }) +
      R(cx - 142, cy + 181, 24, 24, { s: V.W, sw: 2 }) +
      R(cx - 136, cy + 187, 12, 12, { s: V.W, sw: 1.4 });
    const lb = (x, y, w, t, c = V.W) =>
      R(x, y, w, 26, { f: V.bg }) + Bk(x, y, w, 26, 7, { s: c, sw: 1.6 }) + T(x + w / 2, y + 19, t, 17, { a: 'middle', c });
    s +=
      lb(cx - 46, cy - 280, 92, 'PERIGEE') +
      lb(cx - 214, cy - 13, 86, 'APOGEE') +
      L(cx - 118, cy + 181, cx - 92, cy + 158) +
      lb(cx - 92, cy + 134, 178, 'ORIGINAL LUNAR ORBIT') +
      C(cx - 40, cy - 124, 24, { f: 'url(#we-rg)', k: 'pul' }) +
      C(cx - 40, cy - 124, 5, { f: V.rt }) +
      lb(cx - 176, cy - 178, 132, 'DISASTER POINT', V.rt) +
      T(cx + 86, cy - 222, '(X)−C2=X6(ORBIT PATH)', 12) +
      T(cx + 148, cy - 120, 'P-0.173', 11, { c: V.dim }) +
      T(cx - 180, cy + 70, 'P-0.171', 11, { c: V.dim });
    // clock under the plot
    s +=
      R(ox, 736, ow, 322, { s: V.line, sw: 1.4 }) +
      R(ox, 736, ow, 92, { f: V.steel }) +
      T(ox + ow / 2, 771, 'LUNAR NEW YEAR', 27, { a: 'middle', w: 700, ls: 5 }) +
      T(ox + ow / 2, 816, 'COUNTDOWN', 46, { a: 'middle', w: 700, ls: 13 }) +
      R(ox + 1, 828, ow - 2, 229, { f: '#06050c' }) +
      ['d', 'h', 'm', 's']
        .map(
          (v, i) =>
            `<text x="${ox + 82 + i * 132}" y="958" font-size="104" text-anchor="middle" fill="#f03a34" font-weight="700" font-family="WE DIN N" data-count="${v}" class="dig">00</text>` +
            T(ox + 82 + i * 132, 1012, ['day', 'hour', 'minute', 'second'][i], 24, { a: 'middle', w: 600 }) +
            (i < 3 ? T(ox + 148 + i * 132, 950, ':', 84, { a: 'middle', c: '#f03a34', w: 700 }) : ''),
        )
        .join('');
    // right column: angles, sketches, trend, strips
    const x = 1552,
      w = 350;
    s +=
      R(x, 94, w, 316, { s: V.line, sw: 1.4 }) +
      Grid(x, 94, w, 316, 25, V.grid) +
      ['MOON', 'MEAN DISTANCE 384 400 KM', 'RADIUS 1 737 KM', 'PERIOD 27.32 DAYS', 'TYPE: SATELLITE']
        .map((v, i) => T(x + 12, 114 + i * 14, v, 10.5))
        .join('') +
      P(`M${x + 210} 128V352M${x + 210} 340H${x + 338}M${x + 210} 340L${x + 120} 396`, { d: '4 5', sw: 1.4 }) +
      Tri(x + 210, 124, 6, -1.57, { f: V.W }) +
      Tri(x + 340, 340, 6, 0, { f: V.W }) +
      T(x + 222, 128, 'X', 14) +
      T(x + 336, 330, 'Y', 14) +
      T(x + 104, 404, 'Z', 14) +
      P(`M${x + 210} 180L${x + 60} 340M${x + 210} 180L${x + 330} 340M${x + 168} 136L${x + 252} 224M${x + 252} 136L${x + 168} 224`, {
        d: '4 4',
        sw: 1.2,
      }) +
      `<ellipse cx="${x + 210}" cy="340" rx="136" ry="30" fill="none" stroke="${V.W}" stroke-dasharray="3 5" stroke-width="1.2"/>` +
      I(x + 184, 314, 52, 52, 'lines/globe.webp') +
      I(x + 62, 328, 22, 22, 'lines/moon.webp') +
      T(x + 210, 384, 'EARTH', 14, { a: 'middle' }) +
      T(x + 74, 366, 'MOON', 13, { a: 'middle' }) +
      Pl(x + 14, 292, 176, 19, 'BASELINE 384 400 KM', '#2c3f7a', V.W, 14) +
      T(x + 222, 172, 'STAR X', 13) +
      T(x + 160, 156, 'ANGLE A', 12, { a: 'end' });
    s +=
      R(x, 420, w, 200, { s: V.line, sw: 1.4 }) +
      T(x + 12, 440, 'ORBIT SKETCH', 14, { w: 600 }) +
      T(x + w - 12, 440, 'SOLAR SYSTEM', 11, { a: 'end' }) +
      [30, 48, 66, 82].map((v, i) => C(x + 100, 530, v, { s: i === 2 ? V.rt : V.line, sw: 1.1, d: i & 1 ? '3 4' : null })).join('') +
      C(x + 100, 530, 8, { f: '#f1564c' }) +
      I(x + 138, 562, 20, 20, 'lines/globe.webp') +
      C(x + 262, 530, 66, { s: V.W, sw: 1.3 }) +
      C(x + 262, 530, 80, { s: V.line, sw: 1, d: '2 4' }) +
      I(x + 246, 514, 32, 32, 'lines/globe.webp') +
      I(x + 300, 466, 15, 15, 'lines/moon.webp') +
      L(x + 184, 548, x + 338, 512, { sw: 1 });
    s +=
      R(x, 630, w, 170, { s: V.line, sw: 1.4 }) +
      T(x + 12, 650, 'PLUME RADIANT INTENSITY', 14, { w: 600 }) +
      (() => {
        const q1 = rng(9);
        let d = `M${x + 34} 776`,
          d2 = '';
        for (let i = 0; i <= 38; i++) {
          const v = 18 + 74 * Math.pow(i / 38, 2.4) + q1() * 9;
          d += `L${x + 34 + i * 8} ${q(776 - v)}`;
          d2 += `${i ? 'L' : 'M'}${x + 34 + i * 8} ${q(776 - v * 0.55 - 6)}`;
        }
        return (
          P(d + `V776Z`, { f: '#d8dbe6', o: 0.8 }) +
          P(d2, { s: V.rt, sw: 1.6 }) +
          P(`M${x + 34} 662V776H${x + 340}`, { sw: 1.4 }) +
          [60, 40, 20, 0].map((v, i) => T(x + 28, 682 + i * 32, v, 10.5, { a: 'end' })).join('')
        );
      })();
    s +=
      R(x, 810, w, 248, { s: V.line, sw: 1.4 }) +
      Strip(x + 10, 822, 158, 9, 41, ['#eef0f6', '#7fe0bd', '#6a6d86', '#3a3a58'], 5, 11) +
      Strip(x + 180, 822, 160, 9, 77, ['#eef0f6', '#7fe0bd', '#6a6d86', '#3a3a58'], 5, 11) +
      T(x + 12, 944, 'VOLTAGE', 15, { w: 600 }) +
      ['MONITOR A   EMERGENCY POWER', 'MONITOR B   LIFE SUPPORT'].map((v, i) => T(x + 90, 938 + i * 12, v, 9.5)).join('') +
      [1, 2, 3, 4, 5]
        .map(
          i =>
            Pl(x + 12 + (i - 1) * 38, 962, 28, 20, pad(i), '#c9ccd6', V.ink, 14) +
            Pl(x + 12 + (i - 1) * 38, 984, 28, 20, pad(i), V.bg, V.W, 14, { s: V.W, sw: 1 }),
        )
        .join('') +
      each(6, k =>
        Box(x + 212 + (k % 2) * 66, 962 + ((k / 2) | 0) * 22, 58, 17, ['REPORT', 'REBOOT', 'CORE', 'TEST', 'OBJECT', 'VOTE'][k], 11, {
          f: V.bg,
        }),
      ) +
      R(x + 10, 1032, w - 20, 17, { f: '#3b3a5c' }) +
      T(x + 16, 1044, 'DATA NULL', 11);
    return { base: s, top: '' };
  };

  window.Boards = {
    control: {
      // 控制塔台：四块屏加一个点火开关
      tabs: [
        { id: 'engine', name: '发动机', label: '发动机剖面和九台发动机的状态', draw: s => engine(s.lit) },
        { id: 'lift', name: '升降井', label: '升降井和地下城剖面', draw: lift },
        { id: 'radar', name: '雷达', label: '冰原车队雷达', draw: radar },
        { id: 'net', name: '网络', label: '各基地联机状态', draw: net },
      ],
      toggles: [{ id: 'lit', name: '点火', tab: 'engine' }],
      state: { lit: false },
    },
    wall: { label: '推进监控墙：三台推进器、月球轨道和倒计时', draw: wall },
    ignition: {
      label: '点火流程：自检、车队撤离、发动机就绪、点火许可、倒计时',
      draw: selfrun,
      replay: '重放',
      steps: [
        { at: 250, lines: '.ln', each: 55 },
        { at: 1500, show: '#w1' },
        { at: 1900, progress: 'pg', ms: 1600 },
        { at: 3600, show: '#n1' },
        { at: 4300, show: '#w2' },
        { at: 5300, show: '#n2' },
        { at: 6000, show: '#w3' },
        { at: 7000, show: '#n3' },
        { at: 8000, show: '#n4' },
        { at: 11400, state: 2 },
      ],
    },
  };
})();
