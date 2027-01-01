/* 滚动影片引擎：把一页网页变成一部可以滚着看的短片。
   所有场景叠在同一个固定画框里，滚动位置决定现在是哪一场；房间镜头会从屋里推进屏幕，推到底以后屏幕是活的。
   片子放完以后可以接正文：<main id="film"> 后面写 <section class="after">，它会从下面推上来盖住画面。
   页面只写 HTML，然后调用 Film.start({...})。写法见 references/page.md。 */
(() => {
  const $ = (s, r = document) => r.querySelector(s),
    $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches,
    root = document.documentElement,
    asset = p => (window.ASSETS && window.ASSETS[p]) || p;
  const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x),
    ease = x => ((x = clamp(x)), x * x * (3 - 2 * x)),
    ramp = (a, b, x) => ease((x - a) / (b - a));
  const el = (tag, cls, html) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html) e.innerHTML = html;
    return e;
  };
  let film,
    bar,
    track,
    scenes = [],
    rest = [],
    by = {},
    W = 0,
    H = 0,
    BAR = 46,
    END = 0,
    narrow = false,
    cur = -1,
    here,
    cuts = 0,
    dirty = true,
    covered = false,
    opt = {};
  const zh = /^zh/i.test(root.lang || 'zh'),
    say = (cn, en) => (zh ? cn : en); // 引擎自己写到页面上的那几个词，跟着 <html lang> 走

  /* ---------------------------------------------------------------- 画框：2:1 的一条画面。手机上画面偏下，字写在上面的黑处 */
  const frameH = () => (narrow ? H * 0.52 : Math.min(H, Math.max(W / 2, H * 0.56))),
    frameT = () => (narrow ? H * 0.27 : (H - frameH()) / 2);
  const bars = k => {
    root.style.setProperty('--lt', frameT() * k + 'px');
    root.style.setProperty('--lb', (H - frameT() - frameH()) * k + 'px');
  };
  const fetchScene = i =>
    scenes[i] &&
    $$('[data-src]', scenes[i].el).forEach(m => {
      m.src = asset(m.dataset.src);
      m.removeAttribute('data-src');
    });

  /* ---------------------------------------------------------------- 一块或一组活的屏幕 */
  class Screens {
    constructor(host, cfg) {
      this.cfg = cfg;
      this.tabs = cfg.tabs || [cfg];
      this.state = Object.assign({}, cfg.state);
      this.on = 0;
      this.host = host;
      this.wires = {};
      this.els = this.tabs.map((t, i) => {
        const d = el('div', 'bd' + (i ? '' : ' v'));
        d.setAttribute('role', 'img');
        d.setAttribute('aria-label', t.label || t.name || say('屏幕', 'Screen'));
        host.append(d);
        return d;
      });
      this.tabs.forEach((t, i) => this.paint(i));
    }
    async paint(i) {
      // 画第 i 块；状态变了就重画，线框模型保留
      const t = this.tabs[i],
        b = (this.boards = t.draw(this.state)),
        d = this.els[i];
      WE.mount(d, b);
      if (!b.wire) return;
      let x = this.wires[i];
      if (!x) {
        x = this.wires[i] = new Wire($('canvas', d), Object.assign({ yaw: 0.35, dpr: 1.5 }, b.wire.o));
        if (!x.gl) {
          if (b.wire.still) $('canvas', d).style.background = `url(${asset(b.wire.still)}) 50% 50%/contain no-repeat`;
          return;
        }
      } else Object.assign(x.o, b.wire.o, { yaw: x.o.yaw });
      if (x.gl && x.name !== b.wire.model) {
        x.name = b.wire.model;
        await x.model(x.name);
      } // 状态变了可以换一台：同一台机器的另一种姿势
      x.draw?.();
    }
    show(i) {
      if (i === this.on) return;
      this.els[this.on].classList.remove('v');
      this.els[(this.on = i)].classList.add('v');
      this.mark?.();
    }
    set(k, v) {
      this.state[k] = v;
      const only = (this.cfg.toggles || []).find(t => t.id === k)?.tab;
      this.tabs.forEach((t, i) => {
        if (only == null || t.id === only) this.paint(i);
      });
      this.mark?.();
    }
    spin(T) {
      const x = this.wires[this.on];
      if (!x || !x.gl || calm || T - (this.wt || 0) < 32) return;
      if (x.o.swing) x.o.yaw = (x.base ??= x.o.yaw) + Math.sin((T / 1000) * (x.o.pace || 0.25)) * x.o.swing;
      else x.o.yaw += Math.min(0.05, (T - (this.wt || T)) / 1000) * (x.o.spin ?? 0.1);
      this.wt = T;
      x.draw();
    }
  }

  /* ---------------------------------------------------------------- 推镜头
     每一层是一张平面图，离镜头 d 米。镜头往前走 c 米，这一层就放大 d/(d-c) 倍，
     所以靠近镜头的人比他们在看的屏幕更快地滑出画面。 */
  class Shot {
    constructor(s, room, screens) {
      const e = (this.el = s.el),
        r = (this.r = room);
      this.sc = screens;
      const alt = e.dataset.alt || '';
      this.bg = el('img', 'bg');
      this.bg.alt = alt;
      this.bg.dataset.src = r.back;
      this.bg.width = r.w;
      this.bg.height = r.h;
      this.fg = el('img', 'fg');
      this.fg.alt = '';
      if (r.front) this.fg.dataset.src = r.front;
      this.fg.width = r.w;
      this.fg.height = r.h;
      this.pan = el('div', 'pan', '<div class="room"><div class="sheet"></div></div>');
      this.room = $('.room', this.pan);
      this.sheet = $('.sheet', this.pan);
      e.prepend(this.bg, this.pan, this.fg);
      this.card = $('.card', e);
      e.classList.add('shot');
      this.m = { x: (r.screen[0] + r.screen[2] / 2) * r.w, y: r.screen[1] * r.h + (r.screen[2] * r.w * 9) / 32, w: r.screen[2] * r.w };
      this.foc = +(e.dataset.focus ?? 0.5);
    }
    size() {
      const m = this.m,
        side = narrow ? 64 : 0,
        free = H - BAR - side;
      this.hp = frameH();
      this.my = frameT() + this.hp / 2;
      this.s0 = Math.max(W / this.r.w, this.hp / this.r.h);
      const bh = narrow ? Math.min(free * 0.84, 640) : Math.min(free - 8, (W * 9) / 16);
      this.bw = (bh * 16) / 9;
      this.cy = narrow ? free / 2 : (free + 4) / 2;
      this.rw = Math.max(W, this.bw);
      this.off = this.foc * (this.rw - W);
      this.qx = W / 2 + (0.5 - this.foc) * (this.rw - W);
      this.c1 = this.r.d * (1 - (this.s0 * m.w) / this.bw);
      this.T = [0, 1].map(
        i =>
          ([m.x, m.y][i] - [this.r.w / 2, this.r.h / 2][i]) * this.r.d -
          (([this.qx, this.cy][i] - [W / 2, this.my][i]) * (this.r.d - this.c1)) / this.s0,
      );
      this.room.style.width = this.rw + 'px';
      this.last = -1;
    }
    at(t) {
      if (t === this.last) return;
      const was = this.last;
      this.last = t;
      const e = ease(t),
        c = this.c1 * e,
        r = this.r;
      const L = (n, d) => {
        const k = (this.s0 * d) / (d - c),
          x = W / 2 - (k * r.w) / 2 - (this.s0 * this.T[0] * e) / (d - c),
          y = this.my - (k * r.h) / 2 - (this.s0 * this.T[1] * e) / (d - c);
        if (n) n.style.transform = `translate(${x}px,${y}px) scale(${k})`;
        return [x, y, k];
      };
      const [x, y, k] = L(this.bg, r.d),
        m = this.m,
        near = (r.people || 0) - c;
      this.bg.style.opacity = 1 - ramp(0.86, 1, e);
      if (r.front && near > 0.3) {
        L(this.fg, r.people);
        this.fg.style.opacity = ramp(0.3, Math.min(1.3, r.people * 0.4), near);
        this.fg.style.visibility = '';
      } else this.fg.style.visibility = 'hidden';
      this.sheet.style.transform = `translate(${x + (m.x - m.w / 2) * k + this.off}px,${y + (m.y - (m.w * 9) / 32) * k}px) scale(${(m.w * k) / 1920})`;
      this.sheet.style.willChange = t > 0 && t < 1 && !narrow ? 'transform' : '';
      const done = t >= 1;
      this.pan.classList.toggle('free', done && this.rw > W);
      if (!done || was < 0) this.pan.scrollLeft = this.off;
      this.el.style.setProperty('--sh', 1 - ramp(0.05, 0.4, t));
      this.card?.classList.toggle('gone', t > 0.12);
      bars(1 - ramp(0.05, 0.55, t));
    }
  }

  /* ---------------------------------------------------------------- 会动的静帧：用深度图做视差，加雾或加雪 */
  // h 是格子上的随机数，每一步都是不超过 2^24 的整数，没有舍入。用 sin 或小数相乘的写法，真显卡会把两个格子共用的点算成两个值，雪地上出现竖缝
  const HEAD = `precision highp float;varying vec2 v;uniform sampler2D c,d;uniform vec2 r,m,F,E;uniform float t,s,fy,wx,A;
  float mo(float a){return a-289.*floor((a+.5)/289.);}
  float h(vec2 p){p=floor(p);float x=mo(p.x);x=mo((34.*x+1.)*x);x=mo(x+mo(p.y));return mo((34.*x+1.)*x)/289.;}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
  vec2 fit(){float a=r.x/r.y,fx=mix(F.x,wx,smoothstep(.8,1.5,a));vec2 q=vec2(v.x,1.-v.y);if(a<A){float w=a/A;q.x=clamp(fx-w*.5,0.,1.-w)+q.x*w;}else{float w=A/a;q.y=fy*(1.-w)+q.y*w;}return q;}
  vec2 par(vec2 q,vec2 g,out float z){z=texture2D(d,q).r;vec2 o=m*g;for(int i=0;i<4;i++)z=mix(z,texture2D(d,q+o*(z-.25)).r,.6);return q+o*(z-.25);}`;
  const SNOW = `float snow(vec2 u,float k,float sp){u=u*k+vec2(t*sp*1.5+sin(t*.4+u.y*.8)*.25,t*sp);vec2 i=floor(u),f=fract(u)-.5;float a=h(i);vec2 o=(vec2(h(i+7.1),h(i+3.7))-.5)*.62;vec2 q=f-o;q.x+=q.y*-.55;float R=.016+.026*a*a;return step(.42,a)*smoothstep(R,R*.25,length(q*vec2(1.,.72)));}`;
  const FX = {
    // 白天：远处的薄雾慢慢飘
    haze:
      HEAD +
      `void main(){vec2 q=fit();q=(q-E)*(.975-s*.12)+E;float z;vec2 p=par(q,vec2(.016,.008),z);p.y-=s*.02*(z-.2);vec3 k=texture2D(c,clamp(p,.001,.999)).rgb;float far=1.-z,f=n(vec2(p.x*4.-t*.030,p.y*7.+t*.010))*.6+n(vec2(p.x*11.-t*.07,p.y*17.))*.4;
      k=mix(k,vec3(.80,.862,.858),smoothstep(.34,.86,f)*.34*smoothstep(.42,.80,far)*smoothstep(.10,.55,p.y));gl_FragColor=vec4(k,1.);}`,
    // 夜里：先暗着，闪一下，发动机点着；风雪
    ignition:
      HEAD +
      SNOW +
      `uniform float T0,FL;
      void main(){float a=r.x/r.y;vec2 u=vec2(v.x,1.-v.y);vec2 q=fit();q=(q-E)*(.965-s*.10)+E;float z;vec2 p=par(q,vec2(.010,.006),z);p.y-=s*.012*(z-.2);vec3 k=texture2D(c,clamp(p,.001,.999)).rgb;
      float px=abs(p.x-E.x),f=.5+.5*n(vec2(t*5.,3.))-.5*n(vec2(t*13.,9.)),on=smoothstep(.0,.9,T0);k*=mix(vec3(.20,.24,.30),vec3(1.),on)*(1.+(f-.5)*.22*exp(-px*7.)*smoothstep(.75,.0,p.y));k+=vec3(.42,.62,1.)*exp(-px*5.)*FL;
      k+=vec3(.10,.17,.26)*exp(-px*95.)*smoothstep(.31,.20,p.y)*n(vec2(p.x*160.,p.y*9.+t*7.))*on;float dr=n(vec2(p.x*9.+t*.9,p.y*38.-t*.12))*n(vec2(p.x*23.+t*2.1,p.y*90.));k+=vec3(.55,.66,.80)*dr*dr*.8*smoothstep(.72,.86,p.y);
      vec2 w=vec2(u.x*a,-u.y);float sn=snow(w,15.,.55)*.55+snow(w+3.1,9.,.62)*.75+snow(w+7.7,5.6,.75)*.6+snow(w+1.7,26.,.4)*.35;k+=sn*(vec3(.42,.52,.62)+k*.7);gl_FragColor=vec4(k,1.);}`,
    // 夜里：只有风雪，没有喷流
    snow:
      HEAD +
      SNOW +
      `void main(){float a=r.x/r.y;vec2 u=vec2(v.x,1.-v.y);vec2 q=fit();q=(q-E)*(.970-s*.10)+E;float z;vec2 p=par(q,vec2(.009,.005),z);p.y-=s*.010*(z-.2);vec3 k=texture2D(c,clamp(p,.001,.999)).rgb;
      float dr=n(vec2(p.x*9.+t*.9,p.y*38.-t*.12))*n(vec2(p.x*23.+t*2.1,p.y*90.));k+=vec3(.55,.66,.80)*dr*dr*.7*smoothstep(.72,.86,p.y);
      vec2 w=vec2(u.x*a,-u.y);float sn=snow(w,15.,.55)*.55+snow(w+3.1,9.,.62)*.75+snow(w+7.7,5.6,.75)*.6+snow(w+1.7,26.,.4)*.35;k+=sn*(vec3(.40,.47,.55)+k*.7);gl_FragColor=vec4(k,1.);}`,
    // 只有视差
    still:
      HEAD +
      `void main(){vec2 q=fit();q=(q-E)*(.975-s*.10)+E;float z;vec2 p=par(q,vec2(.016,.008),z);gl_FragColor=vec4(texture2D(c,clamp(p,.001,.999)).rgb,1.);}`,
  };
  class Plate {
    constructor(box) {
      this.box = box;
      this.cv = el('canvas');
      box.append(this.cv);
      this.mx = this.my = 0;
      this.t0 = 0;
      const n = (box.dataset.at || '.5 .5 .5').split(' ').map(Number);
      this.F = [n[0], n[1]];
      this.wx = n[2] ?? 0.5;
      this.fy = +(box.dataset.fy || 0.5);
      this.fs = FX[box.dataset.fx || 'still'];
    }
    async load() {
      if (this.asked) return;
      this.asked = true;
      const gl = (this.gl = this.cv.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'low-power' }));
      if (!gl) return;
      const im = u =>
          new Promise((ok, no) => {
            const i = new Image();
            i.onload = () => ok(i);
            i.onerror = no;
            i.src = u;
          }),
        pic = $('img', this.box);
      let a;
      try {
        a = await Promise.all([im(asset(pic.dataset.src || pic.getAttribute('src'))), im(asset(this.box.dataset.depth))]);
      } catch {
        return;
      }
      this.A = a[0].width / a[0].height;
      const P = gl.createProgram(),
        par = gl.getExtension('KHR_parallel_shader_compile'),
        sh = [
          [gl.VERTEX_SHADER, 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}'],
          [gl.FRAGMENT_SHADER, this.fs],
        ].map(([y, x]) => {
          const o = gl.createShader(y);
          gl.shaderSource(o, x);
          gl.compileShader(o);
          gl.attachShader(P, o);
          return o;
        });
      gl.linkProgram(P);
      // 在 Windows 上编译要两三百毫秒。编好之前先别问结果，一问页面就停下来等；这段时间看到的是底下那张静图
      while (par && !gl.getProgramParameter(P, par.COMPLETION_STATUS_KHR)) await new Promise(ok => setTimeout(ok, 30));
      if (!gl.getProgramParameter(P, gl.LINK_STATUS)) return console.warn(sh.map(o => gl.getShaderInfoLog(o)).join('\n'));
      gl.useProgram(P);
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      const l = gl.getAttribLocation(P, 'p');
      gl.enableVertexAttribArray(l);
      gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
      const big = gl.getParameter(gl.MAX_TEXTURE_SIZE);
      try {
        a.forEach((i, k) => {
          gl.activeTexture(gl.TEXTURE0 + k);
          gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
          let s = i;
          if (i.width > big) {
            s = el('canvas');
            s.width = big;
            s.height = (i.height * big) / i.width;
            s.getContext('2d').drawImage(i, 0, 0, s.width, s.height);
          }
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, s);
          for (const [n, v] of [
            [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE],
            [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE],
            [gl.TEXTURE_MIN_FILTER, gl.LINEAR],
            [gl.TEXTURE_MAG_FILTER, gl.LINEAR],
          ])
            gl.texParameteri(gl.TEXTURE_2D, n, v);
        });
      } catch {
        return;
      } // 直接从硬盘打开时浏览器不给读图，留着下面那张普通图片
      this.u = n => gl.getUniformLocation(P, n);
      this.ready = true;
      dirty = true;
    }
    draw(T, s, px, py) {
      const gl = this.gl;
      if (!this.ready || (calm && this.done)) return;
      const k = Math.min(devicePixelRatio || 1, 1.75),
        w = (this.cv.clientWidth * k) | 0,
        h = (this.cv.clientHeight * k) | 0;
      if (!w || !h) return;
      if (this.cv.width !== w || this.cv.height !== h) {
        this.cv.width = w;
        this.cv.height = h;
      }
      if (calm) px = py = 0;
      this.mx += (px + (calm ? 0 : Math.sin(T / 5200) * 0.35) - this.mx) * 0.04;
      this.my += (py - this.my) * 0.04;
      const e = calm ? 9 : (T - this.t0) / 1000,
        U = this.u,
        f = (n, v) => gl.uniform1f(U(n), v);
      gl.viewport(0, 0, w, h);
      gl.uniform1i(U('c'), 0);
      gl.uniform1i(U('d'), 1);
      gl.uniform2f(U('r'), w, h);
      gl.uniform2f(U('m'), this.mx, this.my);
      gl.uniform2f(U('F'), ...this.F);
      gl.uniform2f(U('E'), ...this.F);
      f('wx', this.wx);
      f('fy', this.fy);
      f('A', this.A);
      f('t', (T / 1000) % 900);
      f('s', s);
      f('T0', clamp((e - 0.55) / 0.5));
      f('FL', Math.max(0, Math.exp(-Math.abs(e - 0.62) * 5) * 0.9 * (e > 0.5)));
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      this.cv.classList.add('ok');
      this.done = true;
    }
  }

  /* ---------------------------------------------------------------- 弹窗流程：按时间表把窗口、横条、进度条一个个放出来
     步骤：{at:毫秒, show:'#w1'} {at, hide:'#w1'} {at, lines:'.ln', each:55} {at, progress:'pg', ms:1600} {at, state:2}（显示 #st2，隐藏其他 #st*） */
  const sequence = (host, steps) => {
    const S = s => $$(s, host);
    let ts = [],
      raf = 0;
    const bar_ = id => $('#' + id + '-bar', host),
      full = {};
    steps.forEach(s => {
      if (s.progress) full[s.progress] = +bar_(s.progress).getAttribute('width');
    });
    const prog = (id, p) => {
      bar_(id).setAttribute('width', full[id] * p);
      $('#' + id + '-num', host).textContent = (p * 100).toFixed(2) + '%';
    };
    const states = () => S('[id^="st"]').filter(e => /^st\d+$/.test(e.id)),
      state = n =>
        states().forEach(e => {
          const on = e.id === 'st' + n;
          e.style.transition = 'opacity .25s linear';
          e.style.opacity = on ? 1 : 0;
          e.style.visibility = on ? '' : 'hidden';
        });
    const stop = () => {
        ts.forEach(clearTimeout);
        ts = [];
        cancelAnimationFrame(raf);
      },
      has = steps.some(s => s.state);
    const reset = () => {
      stop();
      if (has) state(1);
      steps.forEach(s => {
        if (s.show) S(s.show).forEach(e => e.classList.add('h'));
        if (s.lines) S(s.lines).forEach(e => e.classList.add('h'));
        if (s.progress) prog(s.progress, 0);
      });
    };
    const last = () => {
      stop();
      steps.forEach(s => {
        if (s.show) S(s.show).forEach(e => e.classList.remove('h'));
        if (s.lines) S(s.lines).forEach(e => e.classList.remove('h'));
        if (s.progress) prog(s.progress, 1);
        if (s.state) state(s.state);
      });
    };
    const run = s => {
      if (s.show) S(s.show).forEach(e => e.classList.remove('h'));
      if (s.hide) S(s.hide).forEach(e => e.classList.add('h'));
      if (s.lines) S(s.lines).forEach((e, i) => ts.push(setTimeout(() => e.classList.remove('h'), i * (s.each || 55))));
      if (s.state) state(s.state);
      if (s.progress) {
        const t0 = performance.now(),
          go = t => {
            const p = clamp((t - t0) / (s.ms || 1600));
            prog(s.progress, p);
            if (p < 1) raf = requestAnimationFrame(go);
          };
        raf = requestAnimationFrame(go);
      }
    };
    return {
      play: () => {
        if (calm) return last();
        reset();
        steps.forEach(s => ts.push(setTimeout(() => run(s), s.at)));
      },
      reset,
    };
  };

  /* ---------------------------------------------------------------- 真实的倒计时 */
  const two = n => String(n).padStart(2, '0');
  const count = () => {
    const end = +new Date(opt.countdown),
      s = (Math.max(0, end - Date.now()) / 1000) | 0,
      v = { d: (s / 86400) | 0, h: two(((s / 3600) | 0) % 24), m: two(((s / 60) | 0) % 60), s: two(s % 60) };
    $$('[data-count]').forEach(e => {
      const x = String(v[e.dataset.count]);
      if (e.textContent !== x) e.textContent = x;
    });
  };
  const brushDays = () => {
    // <span data-days="ink/red-"> 里放毛笔数字；<… data-days-text="THE LUNAR NEW YEAR IN # DAYS|… IN 1 DAY|… IS HERE">
    const n = Math.ceil((new Date(opt.countdown) - Date.now()) / 864e5);
    $$('[data-days]').forEach(e => {
      e.innerHTML =
        n > 0
          ? [...String(n)].map((d, i) => `<img class="ink" data-src="${e.dataset.days}${d}${i % 2 ? 'b' : 'a'}.webp" alt="${d}">`).join('')
          : '';
      if (n <= 0) e.closest('[data-days-row]')?.remove();
    });
    $$('[data-days-text]').forEach(e => {
      const t = e.dataset.daysText.split('|');
      e.textContent = n > 1 ? t[0].replace('#', n) : n === 1 ? t[1] || '' : t[2] || '';
    });
  };

  /* ---------------------------------------------------------------- 时间线 */
  const HOLD = 0.55,
    PUSH = 1.45,
    SEG = 0.85,
    CARD = 0.75;
  const sizeBoard = s => {
    const S = s.size,
      bh = narrow ? Math.min((H - BAR - 64) * 0.84, 640) : Math.min(H - BAR - 8, (W * 9) / 16),
      bw = (bh * 16) / 9,
      cy = narrow ? (H - BAR - 64) / 2 : (H - BAR + 4) / 2,
      rw = Math.max(W, bw),
      foc = +(s.el.dataset.focus ?? 0.5);
    s.room.style.width = rw + 'px';
    s.sheet.style.transform = `translate(${(rw - bw) / 2}px,${cy - bh / 2}px) scale(${bw / 1920})`;
    s.pan.classList.toggle('free', rw > W);
    s.pan.scrollLeft = (rw - W) * foc;
  };
  const layout = () => {
    W = film.clientWidth;
    H = film.clientHeight;
    narrow = W < 860;
    BAR = bar.offsetHeight;
    scenes.forEach(s => {
      s.top = s.t.offsetTop;
      s.h = s.t.offsetHeight;
      s.shot ? s.shot.size() : s.sheet && sizeBoard(s);
    });
    END = track.offsetHeight;
    dirty = true;
  };
  const enter = i => {
    const old = scenes[cur],
      s = scenes[i];
    cur = i;
    old?.el.classList.remove('on');
    s.el.classList.add('on');
    fetchScene(i);
    fetchScene(i + 1);
    const c = $('#cut'),
      n = ++cuts,
      wait = $$('.pic img,.bg,.fg', s.el).filter(m => m.src && !m.complete);
    c.style.transition = 'none';
    c.style.opacity = 1;
    c.offsetWidth;
    const lift = () => {
      if (n !== cuts) return;
      c.style.transition = calm ? 'none' : 'opacity .55s linear .08s';
      c.style.opacity = 0;
    }; // 切黑，图到了再亮
    wait.length
      ? Promise.race([
          Promise.all(
            wait.map(
              m =>
                new Promise(ok => {
                  m.onload = m.onerror = ok;
                }),
            ),
          ),
          new Promise(ok => setTimeout(ok, 5000)),
        ]).then(lift)
      : lift();
    if (s.shot) s.shot.last = -1;
    if (s.plate) {
      s.plate.load();
      s.plate.t0 = performance.now();
    }
    scenes[i + 1]?.plate?.load();
    if (old?.playing) {
      old.playing = false;
      old.seq.reset();
    }
    opt.onScene?.(s.id);
  };
  const fetchRest = () =>
    rest.forEach(x =>
      $$('[data-src]', x.el).forEach(m => {
        m.src = asset(m.dataset.src);
        m.removeAttribute('data-src');
      }),
    );
  const tick = () => {
    const y = scrollY,
      rise = rest.length ? (y + H - END) / H : 0;
    let i = scenes.findIndex(s => y < s.top + s.h);
    if (i < 0) i = scenes.length - 1;
    if (i !== cur) enter(i);
    const s = scenes[i],
      q = (y - s.top) / H;
    s.q = q;
    $('#pos').style.transform = `scaleX(${clamp(y / (END - H))})`;
    let ctl = false;
    covered = rise >= 1;
    if (rest.length && i === scenes.length - 1) fetchRest();
    const at = (rise > 0.5 && rest.filter(x => x.el.offsetTop <= y + H * 0.5).pop()) || s;
    if (at !== here) {
      here = at;
      [...scenes, ...rest].forEach(x => (x === at ? x.nav?.setAttribute('aria-current', 'true') : x.nav?.removeAttribute('aria-current')));
    }
    if (s.shot) {
      const p = clamp((q - HOLD) / PUSH),
        t = calm ? +(p > 0.4) : p;
      s.shot.at(t);
      s.scr.show(clamp(Math.floor((q - HOLD - PUSH) / SEG), 0, s.scr.tabs.length - 1));
      ctl = t >= 0.8;
    } else {
      bars(s.sheet ? 0 : 1);
      if (s.sheet) {
        const b = q > (s.black ? CARD : 0);
        s.black?.classList.toggle('gone', b);
        if (s.seq) {
          if (b && !s.playing) {
            s.playing = true;
            s.seq.play();
          }
          if (!b && s.playing) {
            s.playing = false;
            s.seq.reset();
          }
        }
        if (!s.seq) s.scr.show(clamp(Math.floor((q - (s.black ? CARD : 0)) / SEG), 0, s.scr.tabs.length - 1));
        ctl = b;
      }
    }
    $$('#ctl>div').forEach(d => d.classList.toggle('v', ctl && rise <= 0 && d.dataset.for === s.id));
  };
  const to = (id, extra = 0) => {
    const t = by[id];
    if (t) return scrollTo({ top: t.top + extra * H + 1, behavior: 'instant' });
    const e = document.getElementById(id);
    if (e) {
      e.scrollIntoView({ behavior: 'instant' });
      if (e.classList.contains('after')) {
        e.tabIndex = -1;
        e.focus({ preventScroll: true });
      }
    }
  };
  const toTab = (s, k) => to(s.id, (s.shot ? HOLD + PUSH : s.black ? CARD : 0) + SEG * (k + 0.3));

  const start = o => {
    opt = o || {};
    film = $('#film');
    const rooms = Object.assign({}, window.PLATES?.rooms, opt.rooms);
    ['lb t', 'lb b'].forEach(c => film.append(el('i', c)));
    const cut = el('i');
    cut.id = 'cut';
    film.append(cut);
    bar = el('div', '', `<i id="pos"></i><nav aria-label="${opt.navLabel || say('场景', 'Scenes')}"></nav><div id="ctl"></div>`);
    bar.id = 'bar';
    track = el('div');
    track.id = 'track';
    track.setAttribute('aria-hidden', 'true');
    film.after(bar, track);
    const nav = $('nav', bar),
      ctl = $('#ctl', bar);
    brushDays();
    scenes = $$('.sc', film).map((e, i, all) => {
      const s = { id: e.id, el: e },
        b = opt.boards?.[e.dataset.board];
      e.setAttribute('aria-label', e.getAttribute('aria-label') || e.dataset.nav || e.id);
      e.setAttribute('role', 'region');
      if (e.dataset.nav) {
        s.nav = el('a');
        s.nav.href = '#' + s.id;
        s.nav.textContent = e.dataset.nav;
        nav.append(s.nav);
      }
      if (e.dataset.room) {
        const r = rooms[e.dataset.room];
        if (!r) throw new Error('没有这个房间：' + e.dataset.room);
        s.shot = new Shot(s, r);
        s.sheet = s.shot.sheet;
        s.pan = s.shot.pan;
        s.room = s.shot.room;
      } else if (b) {
        s.pan = el('div', 'pan', '<div class="room"><div class="sheet"></div></div>');
        s.room = $('.room', s.pan);
        s.sheet = $('.sheet', s.pan);
        e.append(s.pan);
        s.black = $('.black', e);
      }
      if (b) {
        s.scr = new Screens(s.sheet, b);
        if (b.steps) {
          s.seq = sequence(s.sheet, b.steps);
          s.seq.reset();
        }
      }
      if (b && (s.scr.tabs.length > 1 || b.toggles || b.steps)) {
        // 画面下面那条里的按钮
        const g = el('div');
        g.dataset.for = s.id;
        g.setAttribute('role', 'group');
        g.setAttribute('aria-label', (e.dataset.nav || '') + say('屏幕', ' screens'));
        const tb =
          s.scr.tabs.length > 1
            ? s.scr.tabs.map((t, k) => {
                const x = el('button');
                x.textContent = t.name;
                x.onclick = () => toTab(s, k);
                g.append(x);
                return x;
              })
            : [];
        const tg = (b.toggles || []).map(t => {
          const x = el('button', 'tg');
          x.textContent = t.name;
          x.onclick = () => {
            const k = s.scr.tabs.findIndex(v => v.id === t.tab);
            if (k >= 0 && s.scr.on !== k) toTab(s, k);
            s.scr.set(t.id, !s.scr.state[t.id]);
          };
          g.append(x);
          return [t, x];
        });
        if (b.steps) {
          const x = el('button');
          x.textContent = b.replay || say('重放', 'Replay');
          x.onclick = () => s.seq.play();
          g.append(x);
        }
        s.scr.mark = () => {
          tb.forEach((x, k) => x.classList.toggle('v', k === s.scr.on));
          tg.forEach(([t, x]) => x.setAttribute('aria-pressed', !!s.scr.state[t.id]));
        };
        s.scr.mark();
        ctl.append(g);
        s.sheet.addEventListener('click', ev => {
          const v = ev.target.closest('[data-go],[data-set]');
          if (!v) return;
          if (v.dataset.go) {
            const k = s.scr.tabs.findIndex(t => t.id === v.dataset.go);
            if (k >= 0) toTab(s, k);
          } else s.scr.set(v.dataset.set, !s.scr.state[v.dataset.set]);
        });
      }
      const p = $('.pic[data-depth]', e);
      if (p) s.plate = new Plate(p);
      const n = b ? s.scr.tabs.length : 0,
        len = +(
          e.dataset.len ||
          (s.shot ? HOLD + PUSH + (n > 1 ? n * SEG + 0.5 : 1.3) : b ? (s.black ? CARD : 0) + (b.steps ? 2.5 : n * SEG + 0.5) : 1.4)
        );
      s.t = el('section');
      s.t.id = '';
      s.t.style.height = (len + (i === all.length - 1 ? 1 : 0)) * 100 + 'vh';
      track.append(s.t);
      return s;
    });
    scenes.forEach(s => (by[s.id] = s));
    rest = $$('.after').map(e => {
      const x = { id: e.id, el: e };
      if (e.dataset.nav) {
        e.setAttribute('role', 'region');
        e.setAttribute('aria-label', e.getAttribute('aria-label') || e.dataset.nav);
        x.nav = el('a', 'go');
        x.nav.href = '#' + e.id;
        x.nav.textContent = e.dataset.nav;
        nav.append(x.nav);
      }
      return x;
    });
    if (rest[0]?.id) {
      const k = el('a', 'skip');
      k.href = '#' + rest[0].id;
      k.textContent = opt.skipLabel || say('跳过片子，看正文', 'Skip the film');
      k.onclick = v => {
        v.preventDefault();
        to(rest[0].id);
      };
      document.body.prepend(k);
    } // 用键盘的人不必滚完整部片子
    if (opt.countdown) {
      count();
      setInterval(count, 1000);
    }
    nav.addEventListener('click', e => {
      const a = e.target.closest('a');
      if (a) {
        e.preventDefault();
        to(a.hash.slice(1));
      }
    });
    let mx = 0,
      my = 0;
    addEventListener(
      'pointermove',
      e => {
        if (e.pointerType === 'mouse') {
          mx = (e.clientX / W) * 2 - 1;
          my = (e.clientY / H) * 2 - 1;
        }
      },
      { passive: true },
    );
    addEventListener('scroll', () => (dirty = true), { passive: true });
    addEventListener('resize', layout);
    const frame = T => {
      requestAnimationFrame(frame);
      if (document.hidden) return;
      if (dirty) {
        dirty = false;
        tick();
      }
      if (covered) return;
      const s = scenes[cur];
      s.plate?.draw(T, clamp(s.q), mx, my);
      s.scr?.spin(T);
    };
    layout();
    const h = location.hash.slice(1);
    if (by[h] || rest.some(x => x.id === h && h)) to(h);
    requestAnimationFrame(frame);
    document.fonts?.ready.then(layout);
    addEventListener('load', () => setTimeout(() => scenes.forEach((_, i) => setTimeout(() => fetchScene(i), i * 700)), 2500));
    addEventListener('load', () => setTimeout(fetchRest, 4000));
    root.dataset.film = 'ready';
    return Film;
  };
  const Film = (window.Film = {
    start,
    to,
    toTab: (id, k) => toTab(by[id], k),
    get scenes() {
      return scenes;
    },
    get rest() {
      return rest;
    },
    get: id => by[id],
  });
})();
