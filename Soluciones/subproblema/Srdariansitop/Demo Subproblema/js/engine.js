/* Motor 3D minimo sobre canvas 2D: camara orbital libre, poligonos con
   sombreado plano, algoritmo del pintor, seleccion por rayo y etiquetas. */
(function (root) {
  'use strict';

  var V = {
    sub: function (a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; },
    add: function (a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; },
    mul: function (a, s) { return [a[0] * s, a[1] * s, a[2] * s]; },
    dot: function (a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; },
    cross: function (a, b) {
      return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    },
    norm: function (a) {
      var l = Math.hypot(a[0], a[1], a[2]) || 1;
      return [a[0] / l, a[1] / l, a[2] / l];
    },
    lerp: function (a, b, t) {
      return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
    }
  };

  /* Transformacion local -> mundo: escala no, rotacion Y, inclinacion Z, traslacion. */
  function makeXf(pos, rotY, tilt, parent) {
    var cy = Math.cos(rotY || 0), sy = Math.sin(rotY || 0);
    var ct = Math.cos(tilt || 0), st = Math.sin(tilt || 0);
    return function (p) {
      var x = p[0], y = p[1], z = p[2];
      var x1 = x * ct - y * st, y1 = x * st + y * ct;            // tilt alrededor de Z
      var x2 = x1 * cy + z * sy, z2 = -x1 * sy + z * cy;          // giro alrededor de Y
      var q = [x2 + pos[0], y1 + pos[1], z2 + pos[2]];
      return parent ? parent(q) : q;
    };
  }

  var colorCache = {};
  function parseColor(c) {
    if (colorCache[c]) return colorCache[c];
    var h = c.replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    var v = [parseInt(h.substr(0, 2), 16), parseInt(h.substr(2, 2), 16), parseInt(h.substr(4, 2), 16)];
    colorCache[c] = v;
    return v;
  }
  function shade(c, k) {
    var v = parseColor(c);
    return 'rgb(' + Math.min(255, Math.round(v[0] * k)) + ',' + Math.min(255, Math.round(v[1] * k)) + ',' +
      Math.min(255, Math.round(v[2] * k)) + ')';
  }

  function mixHex(a, b, k) {
    var A = parseColor(a), B = parseColor(b), h = function (i) {
      var v = Math.max(0, Math.min(255, Math.round(A[i] + (B[i] - A[i]) * k))).toString(16);
      return v.length < 2 ? '0' + v : v;
    };
    return '#' + h(0) + h(1) + h(2);
  }

  function Camera() {
    this.yaw = 0.78; this.pitch = 0.78; this.dist = 40;
    this.target = [0, 0.5, 0]; this.fov = 0.82;
    this.w = 1; this.h = 1;
  }
  Camera.prototype.update = function (w, h) {
    this.w = w; this.h = h;
    var cp = Math.cos(this.pitch), sp = Math.sin(this.pitch);
    this.pos = [
      this.target[0] + this.dist * cp * Math.sin(this.yaw),
      this.target[1] + this.dist * sp,
      this.target[2] + this.dist * cp * Math.cos(this.yaw)
    ];
    this.f = V.norm(V.sub(this.target, this.pos));
    this.r = V.norm(V.cross(this.f, [0, 1, 0]));
    this.u = V.cross(this.r, this.f);
    this.focal = (h / 2) / Math.tan(this.fov / 2);
  };
  Camera.prototype.project = function (p) {
    var d = V.sub(p, this.pos);
    var z = V.dot(d, this.f);
    if (z < 0.5) return null;
    var s = this.focal / z;
    return { x: this.w / 2 + V.dot(d, this.r) * s, y: this.h / 2 - V.dot(d, this.u) * s, z: z, s: s };
  };
  Camera.prototype.ray = function (sx, sy) {
    var x = (sx - this.w / 2) / this.focal, y = -(sy - this.h / 2) / this.focal;
    var d = V.norm([
      this.f[0] + this.r[0] * x + this.u[0] * y,
      this.f[1] + this.r[1] * x + this.u[1] * y,
      this.f[2] + this.r[2] * x + this.u[2] * y
    ]);
    return { o: this.pos, d: d };
  };
  /* Interseccion del rayo con el plano horizontal y = h. */
  Camera.prototype.groundPoint = function (sx, sy, h) {
    var r = this.ray(sx, sy);
    if (Math.abs(r.d[1]) < 1e-6) return null;
    var t = (h - r.o[1]) / r.d[1];
    if (t < 0) return null;
    return [r.o[0] + r.d[0] * t, h, r.o[2] + r.d[2] * t];
  };

  function Renderer(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.cam = new Camera();
    this.items = [];
    this.labels = [];
    this.light = V.norm([-0.45, 0.85, -0.3]);
    this.ambient = 0.56;
    this.dpr = 1;
    this.objDepth = 0;
    this.layer = 0;
    this.id = null;
    this.stats = { polys: 0 };
    this.lightK = 1;
    this.sky = null;
    this.bodies = [];
    this.stars = [];
    var seed = 12345, rnd = function () { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
    for (var i = 0; i < 160; i++) {
      var a = rnd() * Math.PI * 2, y = 0.05 + rnd() * 0.95, r = Math.sqrt(1 - y * y);
      this.stars.push([Math.cos(a) * r, y, Math.sin(a) * r, 0.5 + rnd()]);
    }
  }
  Renderer.prototype.resize = function () {
    var r = this.canvas.getBoundingClientRect();
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.cssW = Math.max(1, r.width); this.cssH = Math.max(1, r.height);
    this.canvas.width = Math.round(this.cssW * this.dpr);
    this.canvas.height = Math.round(this.cssH * this.dpr);
  };
  Renderer.prototype.begin = function () {
    this.cam.update(this.cssW, this.cssH);
    this.items = []; this.labels = [];
  };
  /* Inicia un objeto: se ordena como bloque por la profundidad de su centro.
     far = true lo pinta primero, far = 'last' lo pinta al final. */
  Renderer.prototype.obj = function (center, id, special) {
    this.id = id == null ? null : id;
    this.layer = 0;
    if (special === 'first') this.objDepth = 1e9;
    else if (special === 'last') this.objDepth = -1e9;
    else this.objDepth = V.dot(V.sub(center, this.cam.pos), this.cam.f);
  };
  Renderer.prototype.setLayer = function (l) { this.layer = l; };

  /* Poligono. o: {solid: centro del solido (culling), alpha, stroke, id, dark, glow} */
  Renderer.prototype.poly = function (pts, color, o) {
    o = o || {};
    var cam = this.cam, n, c = [0, 0, 0], i;
    for (i = 0; i < pts.length; i++) { c[0] += pts[i][0]; c[1] += pts[i][1]; c[2] += pts[i][2]; }
    c = V.mul(c, 1 / pts.length);
    n = V.norm(V.cross(V.sub(pts[1], pts[0]), V.sub(pts[2], pts[0])));
    var toCam = V.sub(cam.pos, c);
    if (o.solid) {
      if (V.dot(n, V.sub(c, o.solid)) < 0) n = V.mul(n, -1);
      if (V.dot(n, toCam) <= 0) return;
    } else if (V.dot(n, toCam) < 0) n = V.mul(n, -1);
    var p2 = [], zs = 0;
    for (i = 0; i < pts.length; i++) {
      var q = cam.project(pts[i]);
      if (!q) return;
      p2.push(q); zs += q.z;
    }
    var k = o.flat ? 1 : this.ambient + (1 - this.ambient) * this.lightK * Math.max(0, V.dot(n, this.light));
    if (o.dark) k *= o.dark;
    this.items.push({
      kind: 'poly', pts: p2, fill: o.emissive ? color : shade(color, k),
      alpha: o.alpha == null ? 1 : o.alpha, stroke: o.stroke || null,
      id: o.id !== undefined ? o.id : this.id,
      od: this.objDepth, layer: this.layer + (o.layer || 0), z: zs / pts.length
    });
  };

  Renderer.prototype.box = function (c, s, color, o) {
    o = o || {};
    var xf = o.xf || function (p) { return p; };
    var hx = s[0] / 2, hy = s[1] / 2, hz = s[2] / 2;
    var P = function (x, y, z) { return xf([c[0] + x * hx, c[1] + y * hy, c[2] + z * hz]); };
    var ctr = xf(c);
    var cols = o.colors || {};
    var opt = function (name) {
      var r = { solid: ctr, alpha: o.alpha, stroke: o.stroke, id: o.id, dark: o.dark, flat: o.flat, emissive: o.emissive };
      return r;
    };
    var faces = [
      ['top', [P(-1, 1, -1), P(1, 1, -1), P(1, 1, 1), P(-1, 1, 1)]],
      ['bottom', [P(-1, -1, -1), P(1, -1, -1), P(1, -1, 1), P(-1, -1, 1)]],
      ['px', [P(1, -1, -1), P(1, 1, -1), P(1, 1, 1), P(1, -1, 1)]],
      ['nx', [P(-1, -1, -1), P(-1, 1, -1), P(-1, 1, 1), P(-1, -1, 1)]],
      ['pz', [P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1)]],
      ['nz', [P(-1, -1, -1), P(1, -1, -1), P(1, 1, -1), P(-1, 1, -1)]]
    ];
    for (var i = 0; i < faces.length; i++) {
      var nm = faces[i][0];
      this.poly(faces[i][1], cols[nm] || color, opt(nm));
    }
  };

  /* Prisma regular de n lados (cilindro de baja resolucion) con eje Y. */
  Renderer.prototype.prism = function (c, r, h, color, o) {
    o = o || {};
    var n = o.sides || 8, xf = o.xf || function (p) { return p; };
    var ctr = xf([c[0], c[1] + h / 2, c[2]]), top = [], bot = [], i;
    for (i = 0; i < n; i++) {
      var a = (i / n) * Math.PI * 2;
      top.push(xf([c[0] + Math.cos(a) * r, c[1] + h, c[2] + Math.sin(a) * r]));
      bot.push(xf([c[0] + Math.cos(a) * r, c[1], c[2] + Math.sin(a) * r]));
    }
    var opt = { solid: ctr, alpha: o.alpha, id: o.id, dark: o.dark, emissive: o.emissive };
    for (i = 0; i < n; i++) {
      var j = (i + 1) % n;
      this.poly([bot[i], bot[j], top[j], top[i]], color, opt);
    }
    this.poly(top, o.topColor || color, opt);
  };

  /* Piramide / cono de n lados. */
  Renderer.prototype.cone = function (c, r, h, color, o) {
    o = o || {};
    var n = o.sides || 6, apex = [c[0], c[1] + h, c[2]], base = [], i;
    for (i = 0; i < n; i++) {
      var a = (i / n) * Math.PI * 2;
      base.push([c[0] + Math.cos(a) * r, c[1], c[2] + Math.sin(a) * r]);
    }
    var ctr = [c[0], c[1] + h / 3, c[2]], opt = { solid: ctr, id: o.id };
    for (i = 0; i < n; i++) this.poly([base[i], base[(i + 1) % n], apex], color, opt);
    this.poly(base, color, opt);
  };

  /* Segmento / polilinea: cada tramo se ordena por separado. */
  Renderer.prototype.line = function (pts, color, width, o) {
    o = o || {};
    for (var i = 0; i < pts.length - 1; i++) {
      var a = this.cam.project(pts[i]), b = this.cam.project(pts[i + 1]);
      if (!a || !b) continue;
      var mid = V.lerp(pts[i], pts[i + 1], 0.5);
      this.items.push({
        kind: 'line', a: a, b: b, color: color, width: width || 2, alpha: o.alpha == null ? 1 : o.alpha,
        dash: o.dash || null, dashOffset: o.dashOffset || 0, glow: o.glow || 0,
        id: o.id !== undefined ? o.id : null,
        od: o.inObj ? this.objDepth : V.dot(V.sub(mid, this.cam.pos), this.cam.f) + (o.bias || 0),
        layer: o.layer != null ? o.layer : 50, z: 0
      });
    }
  };

  Renderer.prototype.label = function (p, text, o) {
    var q = this.cam.project(p);
    if (!q) return;
    this.labels.push({ x: q.x, y: q.y, s: q.s, text: text, o: o || {}, anchor: p });
  };

  Renderer.prototype.drawBackground = function (theme) {
    var ctx = this.ctx, w = this.cssW, h = this.cssH, sky = this.sky, cam = this.cam, i;
    var g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, theme.skyTop); g.addColorStop(1, theme.skyBottom);
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    this.bodies = [];
    if (!sky) return;
    if (sky.starK > 0.02) {
      ctx.fillStyle = '#ffffff';
      for (i = 0; i < this.stars.length; i++) {
        var st = this.stars[i], u = Math.atan2(st[2], st[0]) / (Math.PI * 2) + 0.5;
        var sx = (((u * w + cam.yaw * 150) % w) + w) % w, sy = (1 - st[1]) * h * 0.9;
        ctx.globalAlpha = sky.starK * (0.55 + 0.45 * Math.sin(sky.time * 1.6 + i * 1.7)) * Math.min(1, st[3]);
        ctx.fillRect(sx, sy, st[3] > 1 ? 2 : 1.4, st[3] > 1 ? 2 : 1.4);
      }
      ctx.globalAlpha = 1;
    }
    var self = this;
    function body(pos, kind) {
      if (pos[1] < -0.3) return;
      var s = cam.project(pos);
      if (!s) return;
      var rad = Math.max(13, 1.45 * s.s);
      if (kind === 'sun') {
        var rg = ctx.createRadialGradient(s.x, s.y, 0, s.x, s.y, rad * 3.4);
        rg.addColorStop(0, sky.sunGlow); rg.addColorStop(1, 'rgba(255,200,100,0)');
        ctx.fillStyle = rg; ctx.fillRect(s.x - rad * 3.4, s.y - rad * 3.4, rad * 6.8, rad * 6.8);
        ctx.fillStyle = sky.sunCol;
      } else {
        var mg = ctx.createRadialGradient(s.x, s.y, 0, s.x, s.y, rad * 3);
        mg.addColorStop(0, 'rgba(190,210,255,.38)'); mg.addColorStop(1, 'rgba(190,210,255,0)');
        ctx.fillStyle = mg; ctx.fillRect(s.x - rad * 3, s.y - rad * 3, rad * 6, rad * 6);
        ctx.fillStyle = '#f2efdc';
      }
      ctx.beginPath(); ctx.arc(s.x, s.y, rad, 0, Math.PI * 2); ctx.fill();
      if (kind === 'moon') {
        ctx.fillStyle = 'rgba(150,150,140,.28)';
        ctx.beginPath(); ctx.arc(s.x - rad * 0.3, s.y - rad * 0.2, rad * 0.22, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.arc(s.x + rad * 0.32, s.y + rad * 0.28, rad * 0.16, 0, Math.PI * 2); ctx.fill();
      }
      self.bodies.push({ kind: kind, x: s.x, y: s.y, r: rad });
    }
    body(sky.moonPos, 'moon');
    body(sky.sunPos, 'sun');
  };

  /* Devuelve 'sun' o 'moon' si (x, y) cae sobre uno de los astros. */
  Renderer.prototype.pickBody = function (x, y) {
    var best = null, bd = 1e9;
    for (var i = 0; i < this.bodies.length; i++) {
      var b = this.bodies[i], d = Math.hypot(x - b.x, y - b.y);
      if (d <= b.r + 10 && d < bd) { bd = d; best = b.kind; }
    }
    return best;
  };

  Renderer.prototype.render = function (theme) {
    var ctx = this.ctx, items = this.items;
    ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    this.drawBackground(theme);
    items.sort(function (a, b) {
      if (a.od !== b.od) return b.od - a.od;
      if (a.layer !== b.layer) return a.layer - b.layer;
      return b.z - a.z;
    });
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    for (var i = 0; i < items.length; i++) {
      var it = items[i];
      if (it.kind === 'poly') {
        ctx.globalAlpha = it.alpha;
        ctx.beginPath();
        ctx.moveTo(it.pts[0].x, it.pts[0].y);
        for (var k = 1; k < it.pts.length; k++) ctx.lineTo(it.pts[k].x, it.pts[k].y);
        ctx.closePath();
        ctx.fillStyle = it.fill; ctx.fill();
        ctx.lineWidth = it.stroke ? 1.2 : 0.8;
        ctx.strokeStyle = it.stroke || it.fill; ctx.stroke();
      } else {
        ctx.globalAlpha = it.alpha;
        if (it.glow) {
          ctx.strokeStyle = it.color; ctx.globalAlpha = it.alpha * 0.25;
          ctx.lineWidth = it.width + it.glow; ctx.setLineDash([]);
          ctx.beginPath(); ctx.moveTo(it.a.x, it.a.y); ctx.lineTo(it.b.x, it.b.y); ctx.stroke();
          ctx.globalAlpha = it.alpha;
        }
        ctx.strokeStyle = it.color; ctx.lineWidth = it.width;
        ctx.setLineDash(it.dash || []); ctx.lineDashOffset = it.dashOffset;
        ctx.beginPath(); ctx.moveTo(it.a.x, it.a.y); ctx.lineTo(it.b.x, it.b.y); ctx.stroke();
        ctx.setLineDash([]);
      }
    }
    ctx.globalAlpha = 1;
  };

  /* Etiquetas en pantalla (siempre encima): {text, o:{bg, fg, dx, dy, leader, size}} */
  Renderer.prototype.drawLabels = function () {
    var ctx = this.ctx;
    ctx.textBaseline = 'middle'; ctx.textAlign = 'center';
    for (var i = 0; i < this.labels.length; i++) {
      var L = this.labels[i], o = L.o, size = o.size || 11;
      ctx.font = '600 ' + size + 'px system-ui, -apple-system, "Segoe UI", sans-serif';
      var tw = ctx.measureText(L.text).width + 12, th = size + 8;
      var x = L.x + (o.dx || 0), y = L.y + (o.dy || 0);
      if (o.leader) {
        ctx.strokeStyle = o.leaderColor || 'rgba(20,30,50,.55)'; ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.moveTo(L.x, L.y); ctx.lineTo(x, y); ctx.stroke();
        ctx.fillStyle = o.leaderColor || 'rgba(20,30,50,.7)';
        ctx.beginPath(); ctx.arc(L.x, L.y, 2.6, 0, Math.PI * 2); ctx.fill();
      }
      var r = th / 2;
      ctx.fillStyle = o.bg || 'rgba(255,255,255,.92)';
      ctx.beginPath();
      ctx.moveTo(x - tw / 2 + r, y - th / 2); ctx.lineTo(x + tw / 2 - r, y - th / 2);
      ctx.arc(x + tw / 2 - r, y, r, -Math.PI / 2, Math.PI / 2);
      ctx.lineTo(x - tw / 2 + r, y + th / 2);
      ctx.arc(x - tw / 2 + r, y, r, Math.PI / 2, -Math.PI / 2);
      ctx.closePath(); ctx.fill();
      if (o.border) { ctx.strokeStyle = o.border; ctx.lineWidth = 1.2; ctx.stroke(); }
      ctx.fillStyle = o.fg || '#10203a';
      ctx.fillText(L.text, x, y + 0.5);
    }
  };

  function inPoly(pts, x, y) {
    var inside = false;
    for (var i = 0, j = pts.length - 1; i < pts.length; j = i++) {
      var xi = pts[i].x, yi = pts[i].y, xj = pts[j].x, yj = pts[j].y;
      if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  }
  function nearSeg(a, b, x, y, tol) {
    var dx = b.x - a.x, dy = b.y - a.y, l2 = dx * dx + dy * dy;
    var t = l2 ? Math.max(0, Math.min(1, ((x - a.x) * dx + (y - a.y) * dy) / l2)) : 0;
    return Math.hypot(x - (a.x + t * dx), y - (a.y + t * dy)) <= tol;
  }
  /* Devuelve el id del objeto visible en (x, y) o null. */
  Renderer.prototype.pick = function (x, y) {
    var i, it;
    for (i = this.items.length - 1; i >= 0; i--) {   // primero poligonos (casas, torres)
      it = this.items[i];
      if (it.id != null && it.kind === 'poly' && inPoly(it.pts, x, y)) return it.id;
    }
    for (i = this.items.length - 1; i >= 0; i--) {   // despues cables
      it = this.items[i];
      if (it.id != null && it.kind === 'line' && nearSeg(it.a, it.b, x, y, 6)) return it.id;
    }
    return null;
  };

  root.Engine = { V: V, Renderer: Renderer, Camera: Camera, makeXf: makeXf, shade: shade, mixHex: mixHex };
})(this);
