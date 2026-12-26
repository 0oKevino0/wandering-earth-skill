/* Two boards for the robotics club of Room 214. Every number on them comes from these facts:
   MULE is the club's robot: 24 kg, four wheels, a three-stage lift that should carry a 6.5 kg crate to 150 cm.
   In load test 31 the lift jammed at 92 cm. The motor pulled 38 A, the safe limit is 30, the breaker trips at 40. The cause is one bent tooth on the upper sprocket.
   The crew is 11 and the plan needs 17, so six posts are open: two builders, a wirer, a coder, a driver, a camera operator.
   The build runs nine weeks, from Monday 4 January to the first meet on Saturday 6 March 2027. */
(() => {
  const {
    dept,
    R,
    L,
    C,
    E,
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
    Clock,
  } = WE;
  // the club's own mark: a hex nut with the lift going up inside it
  WE.emblem =
    '<g fill="none" stroke="currentColor"><path d="M24 1.8L43.2 12.9v22.2L24 46.2 4.8 35.1V12.9z" stroke-width="1.9"/><circle cx="24" cy="24" r="14.6" stroke-width="1.1"/><path d="M16.6 25.4L24 18l7.4 7.4M16.6 32L24 24.6l7.4 7.4" stroke-width="2.2"/><path d="M24 5.4v4M24 38.6v4" stroke-width="1.2"/></g>';
  const top = (p, title, on, left) =>
    Head(p, {
      title,
      menu: [{ name: 'LIFT', go: 'lift' }, { name: 'PLAN', go: 'plan' }, { name: 'PARTS', go: 'parts' }, 'CREW'],
      on,
      systems: ['MULE-01', 'SPARE-02'],
      right: 'ROOM 214',
    }) + Foot(p, { tag: ['ROOM', '214', 'PIT'], left, right: 'PIT CONTROL' });

  /* ---------- Board one: the lift test. The robot stands in the middle against a real ruler, 5 units to the centimetre */
  const lift = s => {
    const p = dept.base,
      jam = !s.fixed,
      r = rng(31),
      y = cm => 970 - cm * 5,
      red = p.badText;
    let b = top(p, 'LIFT TEST', 'lift', jam ? 'NEXT RUN WHEN THE SPROCKET IS CHANGED' : 'NEXT RUN 17:20');
    // left: what the crate and the motor are doing
    b += T(44, 126, 'MULE', 41) + T(44, 154, '24 KG   LIFT TO 150 CM', 18);
    b += Keys(p, 44, 184, 352, {
      title: 'CRATE',
      state: jam ? 'HELD' : 'HOLDING',
      good: !jam,
      rows: [
        ['MASS', '6.5 KG'],
        ['HEIGHT', jam ? '92 CM' : '150 CM'],
        ['TARGET', '150 CM'],
        ['SPEED', '0.00 M/S'],
      ],
    });
    b += Keys(p, 44, 330, 352, {
      title: 'LIFT MOTOR',
      state: jam ? 'OVER LIMIT' : 'IN LIMIT',
      good: !jam,
      rows: [
        ['CURRENT', jam ? '38 A' : '21 A'],
        ['SAFE LIMIT', '30 A'],
        ['BREAKER', '40 A'],
        ['WINDING', jam ? '71 °C' : '44 °C'],
      ],
    });
    b += Trend(p, 44, 476, 352, 186, {
      title: 'MOTOR CURRENT, THIS RUN',
      data: Array.from({ length: 40 }, (_, i) => 13 + i * 0.18 + r() * 2.2 + (jam && i > 28 ? (i - 28) * 1.7 : 0)),
    });
    // left, below: the sprocket, close up. Tooth 7 is bent until it is changed
    const sx = 158,
      sy = 838,
      tooth = i => {
        const a = (i * Math.PI) / 9 - 0.6,
          bent = jam && i === 7,
          k = bent ? 0.16 : 0,
          c = bent ? red : p.ink,
          at = (rad, t) => [q(sx + rad * Math.cos(a + t)), q(sy + rad * Math.sin(a + t))].join(' ');
        return P(`M${at(74, -0.1)}L${at(92, -0.045 + k)}L${at(92, 0.045 + k)}L${at(74, 0.1)}`, { s: c, sw: bent ? 4 : 1.8 });
      };
    b +=
      R(44, 678, 352, 312, { f: p.panel, s: p.line, sw: 1.4 }) +
      Plate(44, 678, 150, 22, 'UPPER SPROCKET', p.accent, p.accentInk, 14) +
      T(386, 695, 'LEFT CHAIN', 13, { a: 'end', c: p.dim }) +
      each(18, tooth) +
      C(sx, sy, 74, { s: p.ink, sw: 1.8 }) +
      C(sx, sy, 60, { s: p.rule }) +
      each(6, i => C(sx + 40 * Math.cos(i * 1.0472), sy + 40 * Math.sin(i * 1.0472), 8, { s: p.ink, sw: 1.2 })) +
      C(sx, sy, 17, { s: p.ink, sw: 1.8 }) +
      L(sx - 104, sy, sx + 104, sy, { s: p.dim, d: '12 4 3 4' }) +
      L(sx, sy - 104, sx, sy + 104, { s: p.dim, d: '12 4 3 4' });
    b +=
      [
        ['TEETH', '18'],
        ['PITCH', '6.35 MM'],
        ['TOOTH 07', jam ? 'BENT' : 'STRAIGHT'],
        ['OUT BY', jam ? '1.4 MM' : '0.0 MM'],
      ]
        .map(
          ([k, v], i) =>
            T(284, 762 + i * 46, k, 12.5, { c: p.dim }) + T(284, 782 + i * 46, v, 18, { w: 600, c: jam && i > 1 ? red : p.ink }),
        )
        .join('') + T(58, 974, jam ? 'CHANGE IT, THEN RUN 32' : 'CHANGED AT 16:55', 15, { c: jam ? p.gold : p.okText });
    // middle: ruler, target line, the line where it stuck
    b +=
      Cross(424, 96, 750, 900, 75, p.grid, 3) +
      L(470, y(160), 470, y(0), { s: p.ink }) +
      Tick(470, y(160), 800, 160, 1, { s: p.ink, sw: 1 }) +
      each(9, i => T(460, y(i * 20) + (i ? 5 : -4), i * 20, 15, { a: 'end' })) +
      L(440, y(0), 1160, y(0), { s: p.ink, sw: 1.6 }) +
      R(440, y(0), 720, 8, { f: 'url(#we-h1)' });
    b +=
      L(490, y(150), 1160, y(150), { s: p.gold, d: '10 6', sw: 1.6 }) + T(1160, y(150) - 9, 'TARGET 150 CM', 16, { a: 'end', c: p.gold });
    if (jam) b += L(490, y(92), 1160, y(92), { s: red, sw: 2 }) + T(1160, y(92) - 9, 'STUCK AT 92 CM', 16, { a: 'end', c: red });
    // right: the five parts of the robot, and the whole of it
    const part = [
      ['DRIVE', 'drive', 'VOLTS', '12.4'],
      ['LIFT', 'tower', 'AMPS', jam ? '38' : '21'],
      ['GRIPPER', 'gripper', 'GRIP N', '46'],
      ['BATTERY', 'battery', 'CHARGE %', '81'],
      ['HUBS', 'hubs', 'LOOP MS', '9'],
      ['CAMERA', 'camera', 'FRAMES', '30'],
    ];
    b += each(6, i => {
      const [n, img, unit, v] = part[i];
      return Unit(p, 1194 + (i % 3) * 236, 104 + ((i / 3) | 0) * 298, 226, 286, {
        code: n,
        down: jam && i === 1,
        img: `lines/${img}-w.webp`,
        imgDown: 'lines/tower-r.webp',
        unit,
        value: v,
        note: 'READING',
      });
    });
    const run = i => {
      const kg = [3, 3, 4, 4, 5, 5, 5.5, 6, 6, 6.5][i],
        ok = i < 9 && i !== 5;
      return [
        22 + i,
        kg.toFixed(1),
        ok ? '150' : i === 5 ? '118' : jam ? '92' : '150',
        (12 + kg * 1.5 + (i % 3) * 0.6).toFixed(0),
        ok ? 'PASSED' : i === 5 ? 'CHAIN SLACK' : jam ? 'JAMMED' : 'PASSED',
      ];
    };
    b +=
      T(1194, 724, 'LOAD TESTS', 23) +
      T(1892, 724, jam ? '31 RUNS, 26 PASSED' : '32 RUNS, 27 PASSED', 16, { a: 'end', c: p.dim }) +
      Table(p, 1194, 736, 698, {
        rh: 22.6,
        cols: [
          ['RUN', 0.7],
          ['CRATE KG', 1],
          ['HEIGHT CM', 1.1],
          ['PEAK A', 1],
          ['RESULT', 1.5],
        ],
        bad: jam ? [9] : [],
        hot: jam ? [] : [9],
        rows: Array.from({ length: 10 }, (_, i) => {
          const v = run(i);
          if (i === 9) v.splice(0, 5, ...(jam ? [31, '6.5', '92', '38', 'JAMMED'] : [32, '6.5', '150', '21', 'PASSED']));
          return v;
        }),
      });
    return {
      base: b,
      top: jam ? Banner(494, 596, 640, 108, 'LIFT JAMMED', p.bad) : Banner(534, 596, 560, 108, 'LIFT HOLDS', p.ok),
      wire: {
        model: jam ? 'mule' : 'raised',
        still: 'lines/mule-w.webp',
        x: 474,
        y: 125,
        w: 680,
        h: 870,
        o: {
          ortho: true,
          dist: 6,
          fov: 0.3063,
          pitch: 0.1,
          yaw: 0.5,
          swing: 0.55,
          pace: 0.22,
          hidden: 0.16,
          width: 0.66,
          fill: [0.2, 0.225, 0.22],
        },
      },
    };
  };

  /* ---------- Board two: the build plan. Solid bars have a crew, dashed ones are waiting for somebody */
  const JOBS = [
    ['FRAME', 0, 2],
    ['DRIVE', 0, 3],
    ['LIFT', 1.4, 5, 'BUILDER'],
    ['GRIPPER', 2.4, 5.4, 'BUILDER'],
    ['WIRING', 2, 6, 'WIRER'],
    ['CODE', 1, 9, 'CODER'],
    ['DRIVING PRACTICE', 5, 9, 'DRIVER'],
    ['FILM AND PHOTOS', 0, 9, 'CAMERA'],
  ];
  const POST = [
    ['BUILDER', 'LIFT', 'HANDS, A HEX KEY, PATIENCE'],
    ['BUILDER', 'GRIPPER', 'YOU LIKE THINGS THAT CLOSE'],
    ['WIRER', 'POWER AND HUBS', 'NEAT CABLES, NO SPARKS'],
    ['CODER', 'AUTONOMY', 'JAVA, OR WILLING TO LEARN'],
    ['DRIVER', 'MATCH DAY', 'STEADY THUMBS'],
    ['CAMERA', 'THE WHOLE SEASON', 'SEES THE SHOT FIRST'],
  ];
  const plan = () => {
    const p = dept.flight,
      x0 = 262,
      ww = 1630 / 9,
      X = w => x0 + w * ww,
      Y = i => 216 + i * 47;
    const now = (Date.now() - new Date(2027, 0, 4)) / 6048e5,
      on = now > 0 && now < 9; // the real week, once the season has started
    let b =
      top(p, 'BUILD PLAN', 'plan', 'DOOR OPENS 15:30 ON TUESDAYS AND THURSDAYS') +
      Title(p, 28, 118, 1864, {
        title: 'NINE WEEKS',
        sub: 'FROM AN EMPTY FRAME TO THE FIRST MEET',
        status: 'SIX POSTS OPEN',
        tags: ['2027', 'V 6', 'ON THE WALL'],
      });
    b +=
      R(28, 166, 1864, 420, { f: p.panel }) +
      each(
        9,
        i =>
          (i % 2 ? '' : R(X(i), 166, ww, 420, { f: '#0b0a16' })) +
          T(X(i) + 12, 190, 'WEEK ' + pad(i + 1), 17, { w: 600 }) +
          T(X(i) + ww - 10, 190, ['4 JAN', '11 JAN', '18 JAN', '25 JAN', '1 FEB', '8 FEB', '15 FEB', '22 FEB', '1 MAR'][i], 14, {
            a: 'end',
            c: p.dim,
          }) +
          L(X(i), 166, X(i), 586, { s: p.grid, sw: 1.4 }),
      ) +
      TickH(x0, 200, 1630, 63, 1, { s: p.rule, sw: 1 });
    b += JOBS.map(([n, a, z, who], i) => {
      const y = Y(i),
        x = X(a),
        w = X(z) - x;
      return (
        T(44, y + 24, n, 18) +
        L(28, y + 40, 1892, y + 40, { s: p.grid }) +
        (who
          ? R(x + 3, y + 5, w - 6, 27, { f: '#1a1405', s: p.gold, sw: 1.8, d: '9 6' }) +
            T(x + 16, y + 25, 'NEEDS A ' + who, 17, { c: p.gold, w: 600 })
          : R(x + 3, y + 5, w - 6, 27, { f: '#1f5b52' }) +
            R(x + 3, y + 5, 7, 27, { f: p.accent }) +
            T(x + 20, y + 25, i ? 'FOUR WHEELS, FOUR MOTORS' : 'CUT AND BOLTED', 16))
      );
    }).join('');
    b +=
      R(28, 166, 1864, 420, { s: p.ink, sw: 2 }) +
      (on ? L(X(now), 166, X(now), 586, { s: p.badText, sw: 2.4 }) + Plate(X(now) - 34, 146, 68, 20, 'TODAY', p.badText, '#fff', 14) : '') +
      R(1884, 166, 8, 420, { f: p.badText }) +
      Plate(1774, 566, 110, 20, 'FIRST MEET', p.badText, '#160307', 14, { t: { w: 600 } });
    // six empty seats
    b += T(28, 632, 'OPEN POSTS', 26) + T(1892, 632, '11 ON THE CREW, 17 NEEDED', 17, { a: 'end', c: p.dim });
    b += POST.map(([n, at, need], i) => {
      const x = 28 + i * 312.8,
        y = 648,
        hx = x + 226,
        hy = y + 74;
      return (
        R(x, y, 300, 196, { f: p.bar2, s: p.gold, sw: 1.8, d: '9 6' }) +
        T(x + 16, y + 36, n, 27, { w: 600, c: p.gold }) +
        T(x + 16, y + 60, at, 15) +
        C(hx, hy, 19, { s: p.gold, sw: 1.6, d: '5 4' }) +
        P(`M${hx - 44} ${hy + 74}v-16q0 -30 30 -32h28q30 2 30 32v16`, { s: p.gold, sw: 1.6, d: '5 4' }) +
        T(x + 16, y + 112, 'SEAT', 12.5, { c: p.dim }) +
        T(x + 16, y + 142, pad(i + 12), 34, { w: 600 }) +
        L(x + 16, y + 156, x + 284, y + 156, { s: p.rule }) +
        T(x + 16, y + 180, need, 14.5)
      );
    }).join('');
    // bottom: the crew so far, and the real clock
    b +=
      R(28, 860, 1010, 130, { s: p.line, sw: 1.4 }) +
      T(44, 886, 'CREW', 19) +
      T(1024, 886, 'NOBODY HERE HAD BUILT A ROBOT BEFORE THEIR FIRST SEASON', 14, { a: 'end', c: p.dim }) +
      each(17, i => {
        const x = 72 + i * 57.6,
          f = i < 11;
        return (
          C(x, 922, 11, f ? { f: p.accent } : { s: p.gold, sw: 1.6, d: '4 3' }) +
          P(`M${x - 20} 966v-7q0 -18 17 -19h6q17 1 17 19v7z`, f ? { f: p.accent } : { s: p.gold, sw: 1.6, d: '4 3' }) +
          T(x, 983, pad(i + 1), 12, { a: 'middle', c: f ? p.dim : p.gold })
        );
      });
    b +=
      R(1052, 860, 840, 130, { s: p.line, sw: 1.4 }) +
      T(1068, 886, 'TO THE FIRST MEET', 19) +
      T(1068, 912, 'SAT 6 MAR, 09:00', 15, { c: p.dim }) +
      Clock(p, 1268, 860, 610, { z: 74, color: p.ink });
    return { base: b, top: '' };
  };

  /* ---------- Board three: the parts shelf, seventy-two bins. One is empty, and it is the one the lift needs */
  const BINS =
    'M4 BOLT 8,M4 BOLT 10,M4 BOLT 12,M4 BOLT 16,M4 BOLT 25,M4 LOCKNUT,M4 WASHER,M3 BOLT 6,M3 BOLT 10,M3 NUT,HEX KEY 2.5,HEX KEY 3,CHANNEL 96,CHANNEL 144,CHANNEL 240,CHANNEL 432,PLATE 1 × 3,PLATE 3 × 3,PLATE 5 × 11,ANGLE 288,ANGLE 384,GUSSET L,GUSSET T,BEAM 120,SHAFT 8 × 80,SHAFT 8 × 120,SHAFT 8 × 200,COLLAR 8,SPACER 4,SPACER 8,BEARING 8,BEARING 14,PILLOW BLOCK,HUB 8,HUB 14,STANDOFF 24,WHEEL 96,ROLLER,GEAR 24T,GEAR 40T,BELT GT2 60,BELT GT2 84,PULLEY 20T,PULLEY 36T,SPROCKET 14T,SPROCKET 18T,CHAIN 8 MM,CHAIN LINK,MOTOR 312,MOTOR 435,SERVO HV,SERVO HORN,RAIL 330,RAIL INSERT,CORD 1.5,SPRING 0.4,BATTERY 12 V,SWITCH,FUSE 20,WIRE RED,WIRE BLACK,WIRE BLUE,CRIMP,HEAT SHRINK,ZIP TIE,HUB CABLE,CAMERA,DISTANCE,TOUCH,LED STRIP,TAPE GREY,GLASSES'.split(
      ',',
    );
  const parts = s => {
    const p = dept.assembly,
      r = rng(72),
      want = BINS.map(() => 6 + ((r() * 40) | 0));
    let b =
      top(p, 'PARTS SHELF', 'parts', s.fixed ? 'NEXT ORDER ON MONDAY' : "SPROCKETS COME WITH THURSDAY'S POST") +
      Title(p, 28, 118, 1864, {
        title: 'SEVENTY-TWO BINS',
        sub: 'TAKE ONE, WRITE IT DOWN',
        status: s.fixed ? 'ALL BINS STOCKED' : 'ONE BIN EMPTY',
        good: s.fixed,
        tags: ['SHELF', 'A TO F', 'COUNTED'],
      });
    b += BINS.map((n, i) => {
      const x = 28 + (i % 12) * 155.6,
        y = 168 + ((i / 12) | 0) * 138,
        out = i === 45 && !s.fixed,
        have = out ? 0 : i === 45 ? 2 : Math.max(2, (want[i] * (0.3 + r() * 0.7)) | 0),
        c = out ? p.badText : p.ink,
        f = Math.min(1, have / want[i]);
      return (
        R(x, y, 148, 130, { f: out ? '#2c0a0c' : p.panel, s: out ? p.badText : p.rule, sw: out ? 2.4 : 1.3 }) +
        R(x, y, 148, 20, { f: out ? p.bad : p.bar2 }) +
        T(x + 8, y + 15, n, 13, { w: 600, c: out ? '#fff' : p.ink }) +
        T(x + 140, y + 38, 'ABCDEF'[(i / 12) | 0] + pad((i % 12) + 1), 13, { a: 'end', c: p.dim }) +
        T(x + 8, y + 78, have, 41, { w: 600, c }) +
        T(x + 140, y + 78, 'OF ' + want[i], 13, { a: 'end', c: p.dim }) +
        R(x + 8, y + 92, 132, 7, { f: '#1c252c' }) +
        R(x + 8, y + 92, 132 * f, 7, { f: out ? p.badText : f < 0.45 ? p.gold : p.accent }) +
        T(x + 8, y + 118, out ? 'ORDERED' : f < 0.45 ? 'LOW' : 'IN STOCK', 13, { c: out ? p.badText : f < 0.45 ? p.gold : p.dim })
      );
    }).join('');
    return { base: b, top: '' };
  };

  window.Boards = {
    pit: {
      tabs: [
        {
          id: 'lift',
          name: 'Lift test',
          label: 'Lift test: the robot, its motor current and ten load tests. The lift is jammed at 92 centimetres',
          draw: lift,
        },
        {
          id: 'plan',
          name: 'Build plan',
          label: 'Nine-week build plan with six open posts, and the time left to the first meet',
          draw: plan,
        },
        { id: 'parts', name: 'Parts', label: 'Parts shelf with seventy-two bins. The bin for 18-tooth sprockets is empty', draw: parts },
      ],
      toggles: [{ id: 'fixed', name: 'Change the sprocket', tab: 'lift' }],
      state: { fixed: false },
    },
  };
})();
