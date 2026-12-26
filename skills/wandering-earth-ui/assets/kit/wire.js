/* Line-model renderer (WebGL2). Surfaces are drawn dark to hide what is behind them, edges as thin antialiased quads;
   edges behind a surface stay visible at a low strength, which gives the x-ray look of the screens. */
(() => {
  const cache = {};
  const load = url =>
    (cache[url] ??= (
      (window.WIRE_DATA || {})[url]
        ? Promise.resolve(Uint8Array.from(atob(window.WIRE_DATA[url]), c => c.charCodeAt(0)).buffer)
        : fetch(url).then(r => r.arrayBuffer())
    ).then(b => {
      const h = new Uint32Array(b, 0, 2),
        t = new Int16Array(b, 8, h[0] * 3),
        l = new Int16Array(b, 8 + h[0] * 6, h[1] * 3);
      return { t, l };
    }));
  const FV = `#version 300 es
  in vec3 p; uniform mat4 M; out vec3 w; void main(){ w=p; gl_Position=M*vec4(p,1.); }`;
  const FF = `#version 300 es
  precision highp float; in vec3 w; uniform vec3 C; uniform vec3 L; uniform float A; uniform float K; out vec4 o;
  void main(){ if(w.z<K) discard; vec3 n=normalize(cross(dFdx(w),dFdy(w))); float d=abs(dot(n,L)); o=vec4(C*(.04+.96*d*d),1.)*A; }`;
  const LV = `#version 300 es
  in vec2 q; in vec3 a; in vec3 b; uniform mat4 M; uniform vec2 R; uniform float W; uniform float Z; out float s; out float z; out float y;
  void main(){ vec4 A=M*vec4(a,1.),B=M*vec4(b,1.); vec2 d=(B.xy/B.w-A.xy/A.w)*R; float l=length(d); d=l>1e-4?d/l:vec2(1.,0.); vec2 n=vec2(-d.y,d.x);
    vec4 P=q.x<.5?A:B; P.xy+=n*q.y*(W+1.)/R*P.w; P.z-=Z*P.w; s=q.y*(W+1.); z=P.z/P.w; y=mix(a.z,b.z,q.x); gl_Position=P; }`;
  const LF = `#version 300 es
  precision highp float; in float s; in float z; in float y; uniform vec3 C; uniform vec3 C2; uniform float A; uniform float W; uniform float F; uniform float S; uniform float K; out vec4 o;
  void main(){ if(y<K) discard; float e=clamp((W+1.-abs(s))/1.,0.,1.)*min(1.,W*1.6+.2); vec3 c=mix(C,C2,smoothstep(S-.02,S+.02,y)); o=vec4(c,1.)*e*A*mix(1.,F,clamp(z*.5+.5,0.,1.)); }`;
  class Wire {
    constructor(cv, opt = {}) {
      this.cv = cv;
      this.o = Object.assign(
        {
          yaw: 0.5,
          pitch: 0.12,
          dist: 5.2,
          fov: 0.42,
          x: 0,
          y: 0,
          scale: 1,
          color: [0.93, 0.95, 0.94],
          color2: null,
          split: 9,
          fill: [0.17, 0.18, 0.18],
          fillA: 1,
          hidden: 0.13,
          width: 0.62,
          fade: 0.42,
          ortho: false,
          cut: -2,
          dpr: 1.5,
        },
        opt,
      );
      const gl = (this.gl = cv.getContext('webgl2', {
        alpha: true,
        premultipliedAlpha: true,
        antialias: true,
        preserveDrawingBuffer: !!opt.keep,
        powerPreference: 'low-power',
      }));
      if (!gl) return;
      const sh = (t, s) => {
        const x = gl.createShader(t);
        gl.shaderSource(x, s);
        gl.compileShader(x);
        if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) console.warn(gl.getShaderInfoLog(x));
        return x;
      };
      const pr = (v, f, at) => {
        const p = gl.createProgram();
        gl.attachShader(p, sh(gl.VERTEX_SHADER, v));
        gl.attachShader(p, sh(gl.FRAGMENT_SHADER, f));
        at.forEach((n, i) => gl.bindAttribLocation(p, i, n));
        gl.linkProgram(p);
        const u = {};
        for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) {
          const n = gl.getActiveUniform(p, i).name;
          u[n] = gl.getUniformLocation(p, n);
        }
        return { p, u };
      };
      this.fp = pr(FV, FF, ['p']);
      this.lp = pr(LV, LF, ['q', 'a', 'b']);
    }
    async model(url) {
      const d = await load(url),
        gl = this.gl;
      if (!gl) return this;
      this.nt = d.t.length / 3;
      this.nl = d.l.length / 6;
      this.va = gl.createVertexArray();
      gl.bindVertexArray(this.va);
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
      gl.bufferData(gl.ARRAY_BUFFER, d.t, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0, 3, gl.SHORT, true, 0, 0);
      this.vl = gl.createVertexArray();
      gl.bindVertexArray(this.vl);
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, -1, 1, -1, 0, 1, 1, 1]), gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
      gl.bufferData(gl.ARRAY_BUFFER, d.l, gl.STATIC_DRAW);
      for (const i of [1, 2]) {
        gl.enableVertexAttribArray(i);
        gl.vertexAttribPointer(i, 3, gl.SHORT, true, 12, (i - 1) * 6);
        gl.vertexAttribDivisor(i, 1);
      }
      gl.bindVertexArray(null);
      return this;
    }
    matrix(w, h) {
      const o = this.o,
        cy = Math.cos(o.yaw),
        sy = Math.sin(o.yaw),
        cp = Math.cos(o.pitch),
        sp = Math.sin(o.pitch),
        s = o.scale,
        rr = o.roll || 0,
        cr = Math.cos(rr),
        sr = Math.sin(rr);
      // view space: x right, y up, z toward the viewer (model z is up)
      const X = [cy, sy, 0],
        Y = [-sy * sp, cy * sp, cp],
        Z = [sy * cp, -cy * cp, sp];
      const X2 = X.map((v, i) => v * cr + Y[i] * sr),
        Y2 = Y.map((v, i) => Y[i] * cr - X[i] * sr);
      const f = 1 / Math.tan(o.fov / 2),
        a = w / h,
        d = o.dist,
        n = Math.max(0.05, d - 2.6),
        F = d + 2.6;
      if (o.ortho) {
        const k = 1 / (d * Math.tan(o.fov / 2));
        return new Float32Array([
          (X2[0] * s * k) / a,
          Y2[0] * s * k,
          (-Z[0] * s) / 2.6,
          0,
          (X2[1] * s * k) / a,
          Y2[1] * s * k,
          (-Z[1] * s) / 2.6,
          0,
          (X2[2] * s * k) / a,
          Y2[2] * s * k,
          (-Z[2] * s) / 2.6,
          0,
          (o.x * k) / a,
          o.y * k,
          0,
          1,
        ]);
      }
      const A = (F + n) / (F - n),
        B = (-2 * F * n) / (F - n),
        c = i => [(X2[i] * s * f) / a, Y2[i] * s * f, -Z[i] * s * A, -Z[i] * s];
      return new Float32Array([...c(0), ...c(1), ...c(2), (o.x * f) / a, o.y * f, d * A + B, d]);
    }
    draw() {
      const gl = this.gl,
        o = this.o;
      if (!gl || !this.nl) return;
      const r = Math.min(devicePixelRatio || 1, o.dpr) * (o.ss || 1),
        w = Math.max(2, (this.cv.clientWidth * r) | 0),
        h = Math.max(2, (this.cv.clientHeight * r) | 0);
      if (this.cv.width !== w || this.cv.height !== h) {
        this.cv.width = w;
        this.cv.height = h;
      }
      const M = this.matrix(w, h),
        W = o.width * r * 0.5;
      gl.viewport(0, 0, w, h);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.DEPTH_TEST);
      gl.enable(gl.BLEND);
      gl.useProgram(this.fp.p);
      gl.uniformMatrix4fv(this.fp.u.M, false, M);
      gl.uniform3fv(this.fp.u.C, o.fill);
      gl.uniform3f(this.fp.u.L, Math.sin(o.yaw) * 0.8 + 0.3, -Math.cos(o.yaw) * 0.8, 0.45);
      gl.uniform1f(this.fp.u.A, o.fillA);
      gl.uniform1f(this.fp.u.K, o.cut);
      gl.blendFunc(gl.ONE, gl.ZERO);
      gl.depthFunc(gl.LEQUAL);
      gl.depthMask(true);
      gl.bindVertexArray(this.va);
      gl.drawArrays(gl.TRIANGLES, 0, this.nt);
      const u = this.lp.u;
      gl.useProgram(this.lp.p);
      gl.uniformMatrix4fv(u.M, false, M);
      gl.uniform2f(u.R, w / 2, h / 2);
      gl.uniform1f(u.W, W);
      gl.uniform3fv(u.C, o.color);
      gl.uniform3fv(u.C2, o.color2 || o.color);
      gl.uniform1f(u.S, o.split);
      gl.uniform1f(u.F, o.fade);
      gl.uniform1f(u.K, o.cut);
      gl.bindVertexArray(this.vl);
      gl.depthMask(false);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      if (o.hidden) {
        gl.depthFunc(gl.GREATER);
        gl.uniform1f(u.Z, 0);
        gl.uniform1f(u.A, o.hidden);
        gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, this.nl);
      }
      gl.depthFunc(gl.LEQUAL);
      gl.uniform1f(u.Z, 0.0016);
      gl.uniform1f(u.A, 1);
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, this.nl);
      gl.depthMask(true);
      gl.bindVertexArray(null);
    }
  }
  window.Wire = Wire;
})();
