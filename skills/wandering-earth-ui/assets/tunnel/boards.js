/* 两块屏，两种部门色，一个会变坏的状态。全部用 kit/screens.js 的零件拼成，照着学最快。
   先定的事实，两块屏的数字都从这里来：
   天山隧道北线，全长 21.4 公里；二号盾构机在 K12+640，正在拼第 1184 环，埋深 1420 米；夜班 22:00 接班，目标 14 环；06:00 换刀。
   四号泵一直坏着，平时渗水 15 立方米每小时，五台泵各抽 3。涌水以后：刀盘停，五号泵也掉线，涌水 640，剩下四台各抽 160，水从 11 点钟方向来，七号应变计报警。 */
(() => {
  const {
    dept,
    R,
    L,
    C,
    T,
    P,
    I,
    each,
    pad,
    rng,
    q,
    Tick,
    TickH,
    Cross,
    Bk,
    Plate,
    Head,
    Foot,
    Title,
    Unit,
    Keys,
    Table,
    Banner,
    Trend,
    Lead,
    Chev,
    Strip,
    Clip,
  } = WE;
  const top = (p, title, on) =>
    Head(p, {
      title,
      menu: [{ name: 'MACHINE', go: 'drive' }, { name: 'PROFILE', go: 'profile' }, 'SEGMENTS', 'CREW'],
      on,
      systems: ['TBM-01', 'TBM-02'],
      right: 'TIANSHAN',
    }) + Foot(p, { tag: ['TUNNEL', 'NORTH', 'TUBE'], left: 'CUTTER CHANGE 06:00', right: 'NIGHT SHIFT' });

  /* ---------- 主机屏：左边盾构机，右边六台泵，下面本班管片。core 墨绿 */
  const drive = s => {
    const p = dept.core,
      wet = s.water,
      r = rng(12);
    let b = top(p, 'BORING CONTROL', 'drive');
    // 左：网格、标尺、机器名
    b +=
      Cross(84, 96, 990, 890, 82, p.grid, 3) +
      L(58, 186, 58, 960, { sw: 1, s: p.ink }) +
      Tick(58, 186, 774, 40, 1, { sw: 1, s: p.ink }) +
      ['+8 M', '+4 M', '0', '−4 M', '−8 M'].map((v, i) => T(78, 190 + i * 193.5, v, 12)).join('');
    b += T(44, 122, 'TBM-02', 37) + T(44, 150, 'RING 1 184   K12+640', 18);
    b += Keys(p, 118, 180, 236, {
      title: 'GROUND',
      state: wet ? 'WATER' : 'DRY',
      good: !wet,
      rows: [
        ['COVER', '1 420 M'],
        ['ROCK', 'GRANITE'],
        ['INFLOW', wet ? '640 M³/H' : '15 M³/H'],
      ],
    });
    b += Keys(p, 118, 690, 236, {
      title: 'CUTTERHEAD',
      state: wet ? 'STOPPED' : 'TURNING',
      good: !wet,
      rows: wet
        ? [
            ['SPEED', '0.0 RPM'],
            ['TORQUE', '0.4 MNM'],
            ['THRUST', '3 100 T'],
            ['ADVANCE', '0 MM/MIN'],
            ['FACE PRESSURE', '11.6 BAR'],
          ]
        : [
            ['SPEED', '1.8 RPM'],
            ['TORQUE', '6.2 MNM'],
            ['THRUST', '4 850 T'],
            ['ADVANCE', '42 MM/MIN'],
            ['FACE PRESSURE', '4.1 BAR'],
          ],
    });
    // 右下角的小图：掌子面正视，涌水那根辐条是红的
    const fx = 930,
      fy = 800,
      spoke = i => {
        const a = (i * Math.PI) / 6,
          hit = wet && i === 8,
          c = Math.cos(a),
          k = Math.sin(a);
        return (
          L(fx + 22 * c, fy + 22 * k, fx + 104 * c, fy + 104 * k, { s: hit ? p.badText : p.ink, sw: hit ? 5 : 2 }) +
          each(4, j =>
            C(fx + (36 + j * 20) * Math.cos(a + 0.13), fy + (36 + j * 20) * Math.sin(a + 0.13), 3.4, { s: hit ? p.badText : p.dim }),
          )
        );
      };
    b +=
      R(800, 640, 262, 320, { s: p.ink, sw: 1.2, f: p.panel }) +
      Plate(800, 640, 96, 20, 'FACE VIEW', p.accent, p.accentInk, 13) +
      T(1054, 655, 'LOOKING NORTH', 12, { a: 'end' }) +
      C(fx, fy, 118, { s: p.ink, sw: 1.6 }) +
      C(fx, fy, 108, { s: p.line }) +
      each(12, spoke) +
      C(fx, fy, 20, { s: p.ink, sw: 1.6 }) +
      Bk(808, 668, 246, 262, 14, { s: p.cream, sw: 1.4 });
    b +=
      T(812, 950, wet ? "WATER AT 11 O'CLOCK" : 'DIAMETER 9.2 M', 13, { c: wet ? p.badText : p.ink }) +
      T(1052, 950, '48 CUTTERS', 13, { a: 'end' });
    // 右：六台泵，2 × 3
    const down = wet ? [3, 4] : [3],
      flow = wet ? 160 : 3;
    b += each(6, i =>
      Unit(p, 1110 + (i % 3) * 264, 104 + ((i / 3) | 0) * 298, 254, 286, {
        code: 'PUMP-' + pad(i + 1),
        down: down.includes(i),
        img: 'lines/pump-w.webp',
        imgDown: 'lines/pump-r.webp',
        unit: 'M³/H',
        value: down.includes(i) ? 'LOST' : flow,
        note: 'READING FLOW',
      }),
    );
    // 右下：本班管片，每 45 分钟一环；涌水曲线
    const time = i => {
      const m = (22 * 60 + i * 45) % 1440;
      return pad((m / 60) | 0) + ':' + pad(m % 60);
    };
    b += T(1110, 726, 'RINGS THIS SHIFT', 22) + T(1892, 726, '9 OF 14', 16, { a: 'end', c: p.dim });
    b += Table(p, 1110, 738, 518, {
      rh: 22.6,
      cols: [
        ['RING', 1],
        ['TIME', 1],
        ['KEY', 1],
        ['GAP MM', 1.1],
        ['STATE', 1.6],
      ],
      hot: wet ? [] : [9],
      bad: wet ? [9] : [],
      rows: Array.from({ length: 10 }, (_, i) => [
        1175 + i,
        time(i),
        ['L', 'R', 'TOP'][(r() * 3) | 0],
        (2 + r() * 3).toFixed(1),
        i < 9 ? 'GROUTED' : wet ? 'HELD' : 'BUILDING',
      ]),
    });
    b += Trend(p, 1644, 738, 248, 252, {
      title: 'INFLOW, LAST 40 MIN',
      data: Array.from({ length: 40 }, (_, i) => 13 + (wet && i > 26 ? (i - 26) * 48 : 0) + r() * 4),
    });
    return {
      base: b,
      top:
        Lead(p, 565, 335, 660, 262, 'SEGMENT RING') +
        (wet ? Banner(1140, 330, 720, 122, 'WATER INFLOW', p.bad) : Banner(1290, 338, 420, 106, 'BORING', p.ok)),
      wire: {
        model: 'tbm',
        still: 'lines/tbm-w.webp',
        x: 60,
        y: 150,
        w: 1010,
        h: 640,
        o: {
          ortho: true,
          dist: 6,
          fov: 0.235,
          pitch: 0.16,
          yaw: 0.5,
          swing: 0.45,
          pace: 0.18,
          hidden: 0.16,
          width: 0.62,
          fill: [0.13, 0.19, 0.18],
        },
      },
    };
  };

  /* ---------- 剖面屏：整座山和整条隧道，下面十二个应变计。hall 黑底 */
  const profile = s => {
    const p = dept.hall,
      wet = s.water,
      r = rng(7),
      X = k => 28 + (k / 21.4) * 1864,
      y = 640,
      face = X(12.64);
    let b =
      top(p, 'TUNNEL PROFILE', 'profile') +
      Title(p, 28, 118, 1864, {
        title: 'NORTH TUBE',
        sub: 'PORTAL SOUTH TO PORTAL NORTH, 21.4 KM',
        status: wet ? 'WATER AT K12+640' : 'DRY AT THE FACE',
        good: !wet,
      });
    // 山脊线：两座峰加一点起伏；岩层顺着山脊往下排
    const ridge = x =>
      420 -
      190 * Math.exp(-(((x - 1080) / 420) ** 2)) -
      70 * Math.exp(-(((x - 560) / 180) ** 2)) +
      Math.sin(x * 0.031) * 9 +
      Math.sin(x * 0.083) * 5;
    const curve = (step, f) => {
        let d = '';
        for (let x = 28; x <= 1892; x += step) d += (d ? 'L' : 'M') + x + ' ' + q(f(x));
        return d;
      },
      d = curve(8, ridge);
    let m =
      P(d + 'L1892 742L28 742Z', { f: '#101312' }) +
      P(d, { sw: 2.2, s: p.ink }) +
      each(12, k =>
        P(
          curve(40, x => Math.min(740, ridge(x) + (k + 1) * 27 + Math.sin(x * 0.006 + k + 1) * 12)),
          { s: k % 4 === 3 ? '#46504d' : '#262c2a', sw: 1.2 },
        ),
      );
    // 四条断层；掌子面前面那条涌水以后变红
    m += [
      [430, 40],
      [905, -60],
      [1132, 66],
      [1530, 30],
    ]
      .map(([x, k], i) => {
        const hit = i === 2 && wet,
          c = hit ? p.badText : p.gold;
        return (
          P(`M${x} ${ridge(x)}L${x + k} 742`, { s: c, sw: hit ? 3 : 1.4, d: '10 6' }) +
          T(x + 8, ridge(x) + 30, 'FAULT F' + (i + 1), 13, { c })
        );
      })
      .join('');
    // 隧道：挖好的是实的，前面是虚线；三口竖井
    m +=
      R(28, y - 11, face - 28, 22, { f: '#0d3a2b' }) +
      L(28, y - 11, face, y - 11, { sw: 1.6, s: p.ink }) +
      L(28, y + 11, face, y + 11, { sw: 1.6, s: p.ink }) +
      L(face, y - 11, 1892, y - 11, { d: '8 6', s: p.dim }) +
      L(face, y + 11, 1892, y + 11, { d: '8 6', s: p.dim }) +
      each(56, i => L(40 + i * 19, y - 11, 40 + i * 19, y + 11, { s: '#5d8a78', sw: 1 }));
    m += [
      [4.2, 'SHAFT 1'],
      [9.1, 'SHAFT 2'],
      [16.8, 'SHAFT 3'],
    ]
      .map(([k, n], i) => {
        const x = X(k),
          t = ridge(x);
        return (
          R(x - 7, t, 14, y - 11 - t, { f: p.bg, s: p.ink, sw: 1.4 }) +
          (i < 2 ? Chev(x, (t + y) / 2, wet ? 1 : 0, 6, i * 0.5) : '') +
          Plate(x - 40, t - 30, 80, 20, n, p.grey, '#121313', 13)
        );
      })
      .join('');
    m +=
      I(face - 74, y - 17, 84, 34, wet ? 'lines/tbm-r.webp' : 'lines/tbm-w.webp') +
      (wet ? C(face, y, 46, { f: 'url(#we-rg)', k: 'pul' }) : '');
    b +=
      R(28, 166, 1864, 576, { f: '#080a0a' }) +
      Cross(28, 166, 1864, 576, 92, p.grid, 4) +
      Clip(28, 166, 1864, 576, m) +
      R(28, 166, 1864, 576, { sw: 2, s: p.ink }) +
      TickH(28, 742, 1864, 107, -1, { sw: 1, s: p.ink }) +
      each(5, i => T(X(i * 5) + (i ? 0 : 6), 724, 'K' + i * 5, 13, { a: i ? 'middle' : 'start' }));
    b +=
      ['SURFACE −31 °C', 'SNOW 14 CM/H', 'CAMP 3, 212 PEOPLE'].map((v, i) => T(46, 196 + i * 22, v, 15)).join('') +
      (wet ? '' : Lead(p, face, y - 18, face + 90, 540, 'TBM-02, RING 1 184'));
    // 下面 4 × 3 张窄卡。读数先一次算好，换状态时别的卡不会跟着乱跳
    const strain = Array.from({ length: 12 }, () => (r() * 0.5 + 0.1).toFixed(2));
    b += each(12, i => {
      const x = 28 + (i % 4) * 468,
        v = 760 + ((i / 4) | 0) * 80,
        n = i + 1,
        hit = wet && n === 7;
      return (
        R(x, v, 460, 72, { f: hit ? '#2a0707' : p.bar2, s: hit ? p.badText : p.rule, sw: 1.3 }) +
        R(x + 8, v + 9, 92, 54, { f: hit ? p.bad : p.earth }) +
        T(x + 54, v + 43, 'S-' + pad(n), 23, { a: 'middle', w: 600 }) +
        T(x + 114, v + 24, 'STRAIN GAUGE', 12.5, { c: p.dim }) +
        T(x + 114, v + 52, (hit ? '2.91' : strain[i]) + ' MM/M', 21, { w: 600, c: hit ? p.badText : p.ink }) +
        Strip(x + 250, v + 14, 130, 6, 30 + i, hit ? ['#ff8f7c', '#a3121a', '#4a0a0c'] : undefined, 4, 8) +
        Plate(x + 392, v + 14, 58, 18, hit ? 'ALARM' : 'NORMAL', hit ? p.badText : p.grey, '#121313', 13) +
        T(x + 450, v + 56, 'K' + (n * 1.6 + 1.4).toFixed(1), 14, { a: 'end', c: p.dim })
      );
    });
    return { base: b, top: wet ? Banner(560, 500, 800, 104, 'EVACUATE THE FACE', p.bad, 76) : '' };
  };

  window.Boards = {
    tunnel: {
      tabs: [
        { id: 'drive', name: '盾构机', label: '二号盾构机、六台排水泵、本班管片和涌水量', draw: drive },
        { id: 'profile', name: '剖面', label: '北线隧道剖面，掌子面在 12.64 公里', draw: profile },
      ],
      toggles: [{ id: 'water', name: '涌水' }],
      state: { water: false },
    },
  };
})();
