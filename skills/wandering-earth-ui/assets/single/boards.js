/* 一块屏的完整写法：先选部门色板，再定左中右三块，最后盖一条状态大字。
   坐标都在 1920 × 1080 的图纸上；上 82 是顶栏，下 1006 到 1056 是底栏，中间归内容。 */
(() => {
  const { dept, R, L, C, T, P, each, pad, rng, Tick, Cross, Bk, Plate, Head, Foot, Unit, Keys, Table, Banner, Trend, Lead } = WE,
    p = dept.assembly;

  // 吊装调度：左边一台会转的塔吊，中间六台的状态，右边这一班的吊装单。s.stop 为真时全场停吊
  const lifting = s => {
    const wind = s.stop ? 21.4 : 12.6,
      down = s.stop ? [0, 1, 2, 3, 4, 5] : [4];
    let b =
      Head(p, {
        title: 'LIFTING CONTROL',
        menu: ['CRANES', 'YARD', 'WEATHER', 'CREW'],
        on: 0,
        systems: ['BERTH-02', 'BERTH-03'],
        right: 'NORTH PORT',
      }) + Foot(p, { tag: ['LIFT', 'PLAN', '0612'], left: 'NEXT BARGE 05:40', right: 'NORTH PORT' });
    // 左：主图区。标尺在左边，十字网格垫底，机器夹在 base 和 top 中间
    b +=
      Cross(84, 96, 740, 890, 82, p.grid, 3) +
      L(58, 186, 58, 960, { sw: 1 }) +
      Tick(58, 186, 774, 60, 1, { sw: 1 }) +
      each(7, i => T(78, 190 + i * 129, pad(90 - i * 15, 3), 12)) +
      T(44, 122, 'CRANE 03', 37) +
      T(44, 150, 'JIB 58 M   HOOK 24 M', 18) +
      L(100, 938, 820, 938, { s: p.dim, d: '7 5' });
    b += Keys(p, 128, 560, 216, {
      title: 'HOOK',
      state: s.stop ? 'HELD' : 'MOVING',
      good: !s.stop,
      rows: [
        ['LOAD', '46.2 T'],
        ['RADIUS', '40.0 M'],
        ['HEIGHT', '24.6 M'],
        ['SWING', s.stop ? '0.00' : '0.38'],
        ['WIND', wind + ' M/S'],
      ],
    });
    // 中：设备卡 2 × 3
    b += each(6, i =>
      Unit(p, 850 + (i % 2) * 254, 104 + ((i / 2) | 0) * 298, 244, 286, {
        code: 'CRANE-' + pad(i + 1),
        down: down.includes(i),
        img: 'lines/crane-w.webp',
        imgDown: 'lines/crane-r.webp',
        unit: 'LOAD T',
        value: down.includes(i) ? 'HELD' : [38, 12, 46, 0, 0, 27][i],
        note: 'READING CELLS',
      }),
    );
    // 右：吊装单和风速
    const r = rng(6),
      kind = ['PIER RING', 'SHAFT LINER', 'SLAB A', 'SLAB B', 'GATE LEAF', 'TANK 40', 'STAIR'];
    b +=
      T(1376, 124, 'THIS SHIFT', 26) +
      T(1892, 124, '24 LIFTS, 17 DONE', 16, { a: 'end', c: p.dim }) +
      Table(p, 1376, 140, 516, {
        cols: [
          ['NO.', 1],
          ['PIECE', 2.4, 'start'],
          ['TONNES', 1.4],
          ['CRANE', 1.2],
          ['STATE', 1.6],
        ],
        hot: s.stop ? [] : [17],
        bad: s.stop ? [17, 18, 19] : [],
        rows: Array.from({ length: 24 }, (_, i) => [
          612 + i,
          kind[(r() * 7) | 0] + ' ' + pad((r() * 40) | 0),
          (r() * 40 + 8).toFixed(1),
          pad(1 + ((r() * 6) | 0)),
          i < 17 ? 'DONE' : i === 17 ? (s.stop ? 'HELD' : 'LIFTING') : s.stop ? 'HELD' : 'WAITING',
        ]),
      }) +
      Trend(p, 1376, 796, 516, 194, {
        title: 'WIND AT JIB HEAD, LAST 40 MIN',
        data: Array.from({ length: 40 }, (_, i) => 7 + i * (s.stop ? 0.34 : 0.11) + r() * 2.6),
      });
    // 机器会动，所以引线只指转轴上的零件
    const top =
      Lead(p, 470, 396, 400, 466, 'SLEWING RING') +
      Lead(p, 470, 808, 400, 880, 'BASE 16 × 16 M') +
      (s.stop ? Banner(700, 470, 700, 116, 'WIND LIMIT', p.bad) : Banner(860, 474, 480, 96, 'LIFTING', p.ok));
    return {
      base: b,
      top,
      wire: {
        model: 'crane',
        still: 'lines/crane-w.webp',
        x: 110,
        y: 170,
        w: 720,
        h: 800,
        o: { ortho: true, dist: 6, fov: 0.335, pitch: 0.12, yaw: 0.2, swing: 0.5, hidden: 0.15, width: 0.62, fill: [0.22, 0.25, 0.28] },
      },
    };
  };

  window.Boards = {
    lifting: {
      label: '吊装调度：三号塔吊、六台塔吊的状态、本班吊装单和风速',
      draw: lifting,
      toggles: [{ id: 'stop', name: '大风停吊' }],
      state: { stop: false },
    },
  };
})();
