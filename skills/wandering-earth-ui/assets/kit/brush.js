/* 在浏览器里写毛笔大字。给跑不了 Python 的时候用，效果和 scripts/brush.py 同一路，稍微粗一点。
   用法一：页面里写 <img class="ink l1" data-brush="北港码头" data-role="card" alt="北港码头">，加载本文件后自动写好。
   用法二：const c = await Brush.write('点火', { role: 'hit', seed: 4 })，得到一张透明底的 canvas。
   role：title 片名（红）  hit 两三个字的重击（红，最干）  card 地名（米白）  line 地名下面那一行（米白，最干净）
   中文字形是志莽行书，英文是 Protest Revolution（都是 SIL OFL 1.1）。把 scripts/fonts/ 里要用的那一个复制到页面的 kit/fonts/；
   放在别处就先设 Brush.font = '中文字体网址'、Brush.fontEn = '英文字体网址'。只写英文时不会去取中文字体。英文用大写，一行最多三个词。
   换 seed 就换一张脸。写完要看图，挑一张好的。 */
(() => {
  const ROLE = {
    title: { H: 620, dry: 0.4, splat: 1, fray: 1, rgb: [206, 44, 28], tone: 0.3 },
    hit: { H: 620, dry: 0.46, splat: 1.5, fray: 1, rgb: [206, 44, 28], tone: 0.3 },
    card: { H: 380, dry: 0.28, splat: 0.5, fray: 0.55, rgb: [240, 236, 226], tone: 0.1 },
    line: { H: 330, dry: 0.28, splat: 0.4, fray: 0.5, rgb: [240, 236, 226], tone: 0.1 },
  };
  const rng = s => () => {
    s |= 0;
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const clip = x => (x < 0 ? 0 : x > 1 ? 1 : x),
    FAM = 'WE Brush',
    FAM_EN = 'WE Brush EN',
    LATIN = c => c.codePointAt(0) < 0x250,
    got = {};
  const canvas = (w, h) => {
    const c = document.createElement('canvas');
    c.width = Math.max(1, Math.ceil(w));
    c.height = Math.max(1, Math.ceil(h));
    return c;
  };
  const face = (n, u) => (got[n + u] ??= new FontFace(n, `url(${u})`).load().then(f => (document.fonts.add(f), f)));
  const load = t => {
    const c = [...t].filter(x => x !== ' ');
    return Promise.all([c.some(x => !LATIN(x)) && face(FAM, Brush.font), c.some(LATIN) && face(FAM_EN, Brush.fontEn)]);
  };

  // 单个字：转一点、拉宽一点，裁到墨的边。英文按基线放，off 是墨迹中心离中线多远，不然句点会飘到半空
  const glyph = (ch, z, rot, sx) => {
    const S = Math.ceil(z * 2.2),
      c = canvas(S, S),
      g = c.getContext('2d', { willReadFrequently: true });
    g.translate(S / 2, S / 2);
    g.rotate((-rot * Math.PI) / 180);
    g.scale(sx, 1);
    const en = LATIN(ch);
    g.font = `${z}px "${en ? FAM_EN : FAM}"`;
    g.textAlign = 'center';
    g.textBaseline = en ? 'alphabetic' : 'middle';
    g.fillStyle = '#fff';
    const cap = en ? g.measureText('H') : 0;
    g.fillText(ch, 0, en ? (cap.actualBoundingBoxAscent - cap.actualBoundingBoxDescent) / 2 : 0);
    const d = g.getImageData(0, 0, S, S).data;
    let a = S,
      b = 0,
      e = S,
      f = 0,
      ink = 0;
    for (let y = 0; y < S; y++)
      for (let x = 0; x < S; x++)
        if (d[(y * S + x) * 4 + 3] > 40) {
          ink++;
          if (x < a) a = x;
          if (x > b) b = x;
          if (y < e) e = y;
          if (y > f) f = y;
        }
    return { c, x: a, y: e, w: b - a + 1, h: f - e + 1, ink: ink / z / z, off: en ? (e + f + 1) / 2 - S / 2 : 0 };
  };
  // 自动排：首尾略大，矮字压低拉宽，每个字转一点、错一点
  const auto = (t, seed) => {
    const r = rng(seed * 7 + 3),
      u = (a, b) => a + (b - a) * r(),
      n = [...t];
    return n.flatMap((ch, i) => {
      if (ch === ' ') return [];
      const sp = i && n[i - 1] === ' ' ? 0.3 : 0;
      if (LATIN(ch))
        return [
          [ch, 1 + u(-0.05, 0.05) + (i && i < n.length - 1 ? 0 : 0.07), i ? sp + u(0.015, 0.045) : 0, u(-0.03, 0.03), u(-1.8, 1.8), 1],
        ];
      const g = glyph(ch, 120, 0, 1);
      let s = 1 + u(-0.05, 0.05) + (i && i < n.length - 1 ? 0 : 0.05),
        dy = u(-0.025, 0.03),
        sx = 1;
      if (g.h / 120 < 0.55) {
        dy += 0.05;
        sx = 1.08;
      }
      if (g.ink < 0.13) s *= 0.95;
      return [[ch, s, i ? sp + u(0.01, 0.035) : 0, dy, u(-2.2, 2.2), sx]];
    });
  };
  const parse = s =>
    s
      .trim()
      .split(/\s+/)
      .map(t => {
        const [c, v] = t.split(':'),
          n = v.split(',').map(Number);
        return [c, n[0] ?? 1, n[1] ?? 0, n[2] ?? 0, n[3] ?? 0, n[4] ?? 1];
      });

  // 平滑噪声：先撒格点再插值
  const noise = (w, h, s, r, oct = 1) => {
    const o = new Float32Array(w * h);
    let a = 1,
      lo = 9,
      hi = -9;
    for (let k = 0; k < oct; k++) {
      const gw = Math.max(2, (w / s + 3) | 0),
        gh = Math.max(2, (h / s + 3) | 0),
        g = Float32Array.from({ length: gw * gh }, r);
      for (let y = 0; y < h; y++) {
        const fy = (y / h) * (gh - 1.001),
          iy = fy | 0,
          ty = fy - iy,
          sy = ty * ty * (3 - 2 * ty);
        for (let x = 0; x < w; x++) {
          const fx = (x / w) * (gw - 1.001),
            ix = fx | 0,
            tx = fx - ix,
            q = tx * tx * (3 - 2 * tx),
            i = iy * gw + ix;
          o[y * w + x] += a * ((g[i] * (1 - q) + g[i + 1] * q) * (1 - sy) + (g[i + gw] * (1 - q) + g[i + gw + 1] * q) * sy);
        }
      }
      a *= 0.5;
      s = Math.max(1.5, s / 2);
    }
    for (const v of o) {
      if (v < lo) lo = v;
      if (v > hi) hi = v;
    }
    for (let i = 0; i < o.length; i++) o[i] = (o[i] - lo) / (hi - lo + 1e-6);
    return o;
  };
  const blur = (a, w, h, s) => {
    const r = Math.max(1, Math.round(s * 1.1));
    let b = a;
    for (let k = 0; k < 2; k++)
      for (const [n, m, p, q] of [
        [h, w, w, 1],
        [w, h, 1, w],
      ]) {
        const o = new Float32Array(w * h);
        for (let i = 0; i < n; i++) {
          let t = 0;
          for (let j = -r; j <= r; j++) t += b[i * p + Math.min(m - 1, Math.max(0, j)) * q];
          for (let j = 0; j < m; j++) {
            o[i * p + j * q] = t / (2 * r + 1);
            t += b[i * p + Math.min(m - 1, j + r + 1) * q] - b[i * p + Math.max(0, j - r) * q];
          }
        }
        b = o;
      }
    return b;
  };
  const dist = (m, w, h) => {
    const d = new Float32Array(w * h),
      A = 1,
      B = 1.4142;
    for (let i = 0; i < d.length; i++) d[i] = m[i] > 0.5 ? 1e6 : 0;
    for (let y = 1; y < h - 1; y++)
      for (let x = 1; x < w - 1; x++) {
        const i = y * w + x;
        if (d[i]) d[i] = Math.min(d[i], d[i - 1] + A, d[i - w] + A, d[i - w - 1] + B, d[i - w + 1] + B);
      }
    for (let y = h - 2; y > 0; y--)
      for (let x = w - 2; x > 0; x--) {
        const i = y * w + x;
        if (d[i]) d[i] = Math.min(d[i], d[i + 1] + A, d[i + w] + A, d[i + w + 1] + B, d[i + w - 1] + B);
      }
    return d;
  };
  const pick = (v, q) => {
    v = Float32Array.from(v).sort();
    return v[Math.min(v.length - 1, (v.length * q) | 0)] ?? 0;
  };

  const ink = (m, w, h, U, o, r) => {
    const D = dist(m, w, h),
      sw = Math.max(
        6,
        pick(
          D.filter(v => v > 0),
          0.92,
        ),
      ),
      k = Math.max(1, (sw / 4) | 0),
      lw = (w / k) | 0,
      lh = (h / k) | 0,
      sm = new Float32Array(lw * lh);
    for (let y = 0; y < lh * k; y++) for (let x = 0; x < lw * k; x++) sm[((y / k) | 0) * lw + ((x / k) | 0)] += m[y * w + x] / k / k;
    // 笔画方向：细长的窗在哪个角度盖住的墨最多，就是那个方向
    const sg = sw / k,
      N = 24,
      R = Math.ceil(sg * 4.6),
      dirs = Array.from({ length: N }, (_, i) => {
        const t = (Math.PI * i) / N,
          c = Math.cos(t),
          s = Math.sin(t),
          p = [];
        let sum = 0;
        for (let u = -R; u <= R; u++)
          for (const v of [-1, 0, 1]) {
            const g = Math.exp(-((u / (sg * 2.3)) ** 2) * 0.5 - (v / Math.max(0.6, sg * 0.38)) ** 2 * 0.5);
            p.push([Math.round(u * c - v * s), Math.round(u * s + v * c), g]);
            sum += g;
          }
        p.forEach(q => (q[2] /= sum));
        return [p, Math.cos(2 * t), Math.sin(2 * t)];
      });
    let c2 = new Float32Array(lw * lh),
      s2 = new Float32Array(lw * lh);
    const near = blur(sm, lw, lh, 1.5);
    for (let y = 0; y < lh; y++)
      for (let x = 0; x < lw; x++) {
        const i = y * lw + x;
        if (near[i] < 0.004) continue;
        let a = 0,
          b = 0;
        for (const [p, c, s] of dirs) {
          let t = 0;
          for (const [dx, dy, g] of p) {
            const X = x + dx,
              Y = y + dy;
            if (X >= 0 && Y >= 0 && X < lw && Y < lh) t += sm[Y * lw + X] * g;
          }
          t **= 26;
          a += t * c;
          b += t * s;
        }
        const n = Math.hypot(a, b) + 1e-30;
        c2[i] = a / n;
        s2[i] = b / n;
      }
    c2 = blur(c2, lw, lh, 0.8);
    s2 = blur(s2, lw, lh, 0.8);
    const vx = new Float32Array(lw * lh),
      vy = new Float32Array(lw * lh);
    for (let i = 0; i < vx.length; i++) {
      const t = 0.5 * Math.atan2(s2[i], c2[i]);
      vx[i] = Math.cos(t);
      vy[i] = Math.sin(t);
    }
    const e = blur(m, w, h, 1.6 * U + 0.6);
    // 噪声沿笔画方向拉长，就是一根根笔毛
    const lic = (src, n, step) => {
      const out = new Float32Array(w * h);
      for (let y = 0; y < h; y++)
        for (let x = 0; x < w; x++) {
          const i = y * w + x;
          if (e[i] < 0.01) continue;
          const j0 = Math.min(lh - 1, (y / k) | 0) * lw + Math.min(lw - 1, (x / k) | 0);
          let acc = src[i];
          for (const f of [1, -1]) {
            let px = x,
              py = y,
              dx = vx[j0] * f,
              dy = vy[j0] * f;
            for (let q = 0; q < n; q++) {
              px += dx * step;
              py += dy * step;
              const X = px < 0 ? 0 : px > w - 1 ? w - 1 : px | 0,
                Y = py < 0 ? 0 : py > h - 1 ? h - 1 : py | 0,
                j = Math.min(lh - 1, (Y / k) | 0) * lw + Math.min(lw - 1, (X / k) | 0),
                nx = vx[j],
                ny = vy[j],
                s = nx * dx + ny * dy < 0 ? -1 : 1;
              dx = dx * 0.925 + nx * s * 0.075;
              dy = dy * 0.925 + ny * s * 0.075;
              const l = Math.hypot(dx, dy) + 1e-6;
              dx /= l;
              dy /= l;
              acc += src[Y * w + X];
            }
          }
          out[i] = acc / (2 * n + 1);
        }
      return out;
    };
    const n1 = noise(w, h, Math.max(1.6, 3.2 * U), r),
      n2 = noise(w, h, 9 * U, r);
    for (let i = 0; i < n1.length; i++) n1[i] = n1[i] * 0.55 + n2[i] * 0.45;
    const L = lic(n1, 26, 4.8 * U),
      P = lic(noise(w, h, 150 * U, r, 2), 16, 9 * U),
      on = [];
    let mu = 0,
      sd = 0;
    for (let i = 0; i < m.length; i++) if (m[i] > 0.5) on.push(i);
    on.forEach(i => (mu += L[i]));
    mu /= on.length;
    on.forEach(i => (sd += (L[i] - mu) ** 2));
    sd = Math.sqrt(sd / on.length);
    const pv = on.map(i => P[i]),
      lo = pick(pv, 0),
      hi = pick(pv, 1),
      q = (pick(pv, 1 - o.dry) - lo) / (hi - lo),
      r1 = noise(w, h, 5 * U, r),
      r2 = noise(w, h, 17 * U, r),
      a = new Float32Array(w * h);
    for (let i = 0; i < a.length; i++) {
      if (e[i] < 0.01) continue;
      const B = clip(((L[i] - mu) / (sd * 2.6)) * 0.5 + 0.5),
        wet = clip((q + 0.05 - (P[i] - lo) / (hi - lo)) / 0.16),
        core = clip(D[i] / (sw * 0.55)),
        body = clip((B - (1 - wet) * (0.56 - 0.12 * core)) / 0.1 + 0.5) * (1 - wet) + wet,
        rough = (r1[i] - 0.5) * 0.3 + (r2[i] - 0.5) * 0.22 + (B - 0.5) * (0.16 + 0.75 * o.fray * (1 - wet));
      a[i] = clip((e[i] + rough * (e[i] > 0.02) - 0.5) / 0.16 + 0.5) * body;
    }
    return { a, D, sw };
  };

  const write = async (text, opt = {}) => {
    text = text.trim().replace(/\s+/g, ' ');
    await load(text);
    const o = Object.assign({}, ROLE[opt.role || 'card'], opt),
      H = o.H,
      seed = o.seed ?? 3,
      r = rng(seed * 31 + 5),
      items = o.set ? parse(o.set) : auto(text, seed),
      U = H / 1000,
      pad = Math.ceil(H * 0.16);
    let x = 0;
    const gl = items.map(([ch, s, gap, dy, rot, sx]) => {
        const g = glyph(ch, s * H, rot, sx);
        x += gap * H;
        const it = [g, x, dy * H + g.off];
        x += g.w;
        return it;
      }),
      top = Math.min(...gl.map(([g, , y]) => y - g.h / 2)),
      bot = Math.max(...gl.map(([g, , y]) => y + g.h / 2)),
      c = canvas(x + 2 * pad, bot - top + 2 * pad),
      g2 = c.getContext('2d', { willReadFrequently: true });
    for (const [g, X, y] of gl) g2.drawImage(g.c, g.x, g.y, g.w, g.h, X + pad, y - g.h / 2 - top + pad, g.w, g.h);
    const w = c.width,
      h = c.height,
      im = g2.getImageData(0, 0, w, h),
      m = new Float32Array(w * h);
    for (let i = 0; i < m.length; i++) m[i] = im.data[i * 4 + 3] / 255;
    const { a, D, sw } = ink(m, w, h, U, o, r),
      t1 = noise(w, h, h * 0.18, r, 4),
      t2 = noise(w, h, Math.max(3, h * 0.012), r, 2);
    for (let i = 0; i < a.length; i++) {
      const k = 1 - o.tone * (t1[i] * 0.75 + t2[i] * 0.35) + o.tone * 0.3;
      for (let j = 0; j < 3; j++) im.data[i * 4 + j] = Math.min(255, o.rgb[j] * k);
      im.data[i * 4 + 3] = a[i] * 255;
    }
    g2.putImageData(im, 0, 0);
    const src = [];
    for (let i = 0; i < D.length; i += 7) if (D[i] > sw * 0.8) src.push(i);
    g2.fillStyle = `rgb(${o.rgb})`;
    for (let n = ((17 * o.splat * w) / h) | 0; n-- && src.length;) {
      const i = src[(r() * src.length) | 0],
        an = r() * 6.28,
        di = -Math.log(r() * r() + 1e-6) * 48 * U + sw,
        X = (i % w) + Math.cos(an) * di,
        Y = ((i / w) | 0) + Math.sin(an) * di,
        rr = Math.max(0.5, -Math.log(r() + 1e-6) * 2.4 * U);
      if (X < 4 || Y < 4 || X > w - 4 || Y > h - 4) continue;
      g2.globalAlpha = 0.75 + 0.25 * r();
      g2.beginPath();
      g2.ellipse(X, Y, rr * (1 + r() * 0.8), rr, an, 0, 7);
      g2.fill();
    }
    let x0 = w,
      x1 = 0,
      y0 = h,
      y1 = 0;
    const d = g2.getImageData(0, 0, w, h).data;
    for (let y = 0; y < h; y++)
      for (let X = 0; X < w; X++)
        if (d[(y * w + X) * 4 + 3] > 18) {
          if (X < x0) x0 = X;
          if (X > x1) x1 = X;
          if (y < y0) y0 = y;
          if (y > y1) y1 = y;
        }
    const f = canvas(x1 - x0 + 7, y1 - y0 + 7);
    f.getContext('2d').drawImage(c, 3 - x0, 3 - y0);
    return f;
  };
  const run = async (root = document) => {
    for (const e of root.querySelectorAll('[data-brush]')) {
      const d = e.dataset,
        c = await write(d.brush, Object.assign({ role: d.role || 'card' }, d.seed && { seed: +d.seed }, d.set && { set: d.set }));
      e.width = c.width;
      e.height = c.height;
      e.src = c.toDataURL('image/webp', 0.9);
      if (!e.alt) e.alt = d.brush;
      delete d.brush;
      await new Promise(ok => setTimeout(ok));
    }
    dispatchEvent(new Event('resize'));
  };
  const Brush = (window.Brush = { font: 'kit/fonts/zhi-mang-xing.woff2', fontEn: 'kit/fonts/protest-revolution.woff2', write, run });
  document.readyState === 'loading' ? addEventListener('DOMContentLoaded', () => run()) : setTimeout(run);
})();
