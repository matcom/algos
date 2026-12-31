/* Escena 3D: barrio de casas con paneles, orbita del sol y punto central de la hora activa. */
(function (root) {
  'use strict';
  var E = root.Engine, V = E.V, makeXf = E.makeXf;

  var ORBIT_R = 21;
  var HUB = [0, 7.2, 0];
  var TONES = ['#5f93a8', '#8f6bab', '#c8b48b', '#7aa68a', '#c98a7a'];
  var SLAB = { w: 31, d: 25, thick: 1.4 };
  var TREES = [[-14, -10.5], [14, -10.5], [-14.2, 10], [14.2, 10.5], [0, -11.3], [-7, 11.4], [8, 11.6], [-14.6, 0.5], [14.8, 1]];

  function ease(t) { t = t < 0 ? 0 : t > 1 ? 1 : t; return 1 - Math.pow(1 - t, 3); }
  function fmt(x) { return Math.abs(x - Math.round(x)) < 1e-9 ? String(Math.round(x)) : x.toFixed(1); }

  /* Orbita del sol: circulo vertical inclinado que rodea el campo. t en horas (0-24). */
  var TILT = 38 * Math.PI / 180, ORBIT_SIN = Math.sin(TILT);
  function orbitDir(t) {
    var phi = (t - 6) / 24 * 2 * Math.PI, s = Math.sin(phi);
    return [Math.cos(phi), s * ORBIT_SIN, -s * Math.cos(TILT)];
  }
  function orbitPoint(t) {
    var d = orbitDir(t);
    return [d[0] * ORBIT_R, d[1] * ORBIT_R, d[2] * ORBIT_R];
  }
  function underSlab(p) {
    return p[1] < 0.3 && Math.abs(p[0]) < SLAB.w / 2 + 0.3 && Math.abs(p[2]) < SLAB.d / 2 + 0.3;
  }

  function houseXf(h) { return makeXf([h.x, 0, h.z], h.rot || 0, 0); }

  function subdivide(a, b, n, sag) {
    var pts = [], i;
    for (i = 0; i <= n; i++) {
      var t = i / n, p = V.lerp(a, b, t);
      p[1] -= sag * 4 * t * (1 - t);
      pts.push(p);
    }
    return pts;
  }

  function ring(R, cx, cz, size, color, alpha, th) {
    var h = size / 2, hi = h - th, y = 0.04;
    var o = { alpha: alpha, flat: true, emissive: true };
    var P = function (x, z) { return [cx + x, y, cz + z]; };
    R.poly([P(-h, -h), P(h, -h), P(h, -hi), P(-h, -hi)], color, o);
    R.poly([P(-h, hi), P(h, hi), P(h, h), P(-h, h)], color, o);
    R.poly([P(-h, -hi), P(-hi, -hi), P(-hi, hi), P(-h, hi)], color, o);
    R.poly([P(hi, -hi), P(h, -hi), P(h, hi), P(hi, hi)], color, o);
  }

  function drawGround(R, st) {
    var below = R.cam.pos[1] < 0.2, th = st.theme, sk = st.sky;
    R.obj([0, -0.7, 0], null, below ? 'last' : 'first');
    var w = SLAB.w / 2, d = SLAB.d / 2, t = SLAB.thick;
    R.setLayer(0);
    R.box([0, -t / 2, 0], [SLAB.w, t, SLAB.d], th.soil, { colors: { top: th.grass } });
    R.setLayer(0.5);
    R.poly([[-w + 1.2, 0.01, -d + 1.2], [w - 1.2, 0.01, -d + 1.2], [w - 1.2, 0.01, d - 1.2], [-w + 1.2, 0.01, d - 1.2]],
      th.grass2, { flat: true, alpha: 1, solid: [0, -1, 0] });
    // sombras: se alargan y giran con la posicion del sol o de la luna
    R.setLayer(1);
    var L = sk.light, ly = Math.max(0.22, L[1]);
    var ox = -L[0] / ly * 1.1, oz = -L[2] / ly * 1.1, len = Math.hypot(ox, oz);
    if (len > 3.4) { ox *= 3.4 / len; oz *= 3.4 / len; }
    var alpha = th.shadow * Math.min(1, sk.lightK * 1.4);
    st.houses.forEach(function (h) {
      var x = h.x + ox * 0.8, z = h.z + oz * 0.8, s = 1.75;
      R.poly([[x - s, 0.02, z - s], [x + s, 0.02, z - s], [x + s, 0.02, z + s], [x - s, 0.02, z + s]],
        '#0b1a10', { flat: true, alpha: alpha, solid: [0, -1, 0] });
    });
  }

  function drawTree(R, x, z, st) {
    R.obj([x, 1, z], null);
    R.setLayer(0);
    R.prism([x, 0, z], 0.18, 0.9, '#7a5a3a', { sides: 6 });
    R.cone([x, 0.8, z], 1.15, 1.8, st.theme.tree1, { sides: 7 });
    R.cone([x, 1.9, z], 0.85, 1.5, st.theme.tree2, { sides: 7 });
  }

  function drawHouse(R, st, i, time) {
    var hs = st.houses[i], xf = houseXf(hs), cam = R.cam, sk = st.sky;
    var installed = st.X.indexOf(i) >= 0, id = 'h:' + i, tone = TONES[i % TONES.length];
    var above = cam.pos[1] > 3.2;
    var roofL = above ? 6 : -2;
    var inst = st.install[i];
    var e = installed ? ease(inst == null ? 1 : (time - inst) / 0.7) : 0;
    var lift = installed ? (1 - e) * 2.2 : 0;

    R.obj(xf([0, 1.4, 0]), id);
    R.setLayer(0);
    R.box([0, 0.07, 0], [3.4, 0.14, 3.4], '#d9d2c4', { xf: xf, colors: { top: tone } });
    R.setLayer(1);
    var walls = [
      [[1.56, 1.29, 0], [0.12, 2.3, 3.24], [1, 0, 0]],
      [[-1.56, 1.29, 0], [0.12, 2.3, 3.24], [-1, 0, 0]],
      [[0, 1.29, 1.56], [3.0, 2.3, 0.12], [0, 0, 1]],
      [[0, 1.29, -1.56], [3.0, 2.3, 0.12], [0, 0, -1]]
    ];
    walls.forEach(function (w) {
      var c = xf(w[0]), o = V.sub(xf(V.add(w[0], w[2])), c);
      if (V.dot(o, V.sub(cam.pos, c)) < 0) R.box(w[0], w[1], st.theme.wall, { xf: xf });
    });
    R.setLayer(2);
    R.box([-0.85, 0.34, -0.75], [1.1, 0.4, 1.5], '#cfd5de', { xf: xf });
    R.box([-0.85, 0.62, -1.15], [0.9, 0.1, 0.35], '#ffffff', { xf: xf });
    R.box([-1.0, 0.27, 0.95], [0.12, 0.26, 0.12], '#9a7a4e', { xf: xf });
    R.box([-1.0, 0.42, 0.95], [0.7, 0.06, 0.7], '#c9a06a', { xf: xf });
    R.box([-1.0, 0.54, 0.95], [0.16, 0.2, 0.16], E.mixHex('#e8dcb2', '#ffd27a', sk.nightK), { xf: xf, emissive: true });
    R.box([-0.35, 0.34, 0.95], [0.4, 0.4, 0.4], '#7fb069', { xf: xf });
    R.box([-0.35, 0.62, 1.12], [0.4, 0.35, 0.08], '#7fb069', { xf: xf });

    if (installed) {
      var bx = [0.78, 1.18], by = [0.3, 0.63], bi, bj;
      for (bi = 0; bi < 2; bi++) for (bj = 0; bj < 2; bj++) {
        R.box([bx[bi], by[bj], -1.0], [0.38, 0.3, 0.34], '#d94841', { xf: xf, colors: { top: '#f0c33c' } });
      }
      R.box([0.95, 0.49, 0.25], [0.55, 0.7, 0.3], '#7d7f3a', { xf: xf });
      R.box([0.95, 0.6, 0.41], [0.34, 0.2, 0.02], '#cfe8c0', { xf: xf, flat: true });
      R.box([0.3, 0.34, 1.25], [0.32, 0.4, 0.2], '#2f5fb3', { xf: xf });
      R.box([0.3, 0.4, 1.36], [0.16, 0.1, 0.02], '#ffffff', { xf: xf, flat: true });
      var lo = { inObj: true, layer: 3 };
      R.line([xf([0.98, 0.17, -0.8]), xf([0.98, 0.17, 0.0]), xf([0.95, 0.17, 0.1])], '#e5484d', 2.4, lo);
      R.line([xf([0.95, 0.17, 0.45]), xf([0.95, 0.17, 1.15]), xf([0.5, 0.17, 1.2])], '#ff9a2e', 2.4, lo);
      R.line([xf([0.3, 0.17, 1.35]), xf([1.5, 0.17, 1.3]), xf([1.8, 0.04, 1.25]), xf([2.35, 0.04, 1.2]), xf([2.35, 1.15, 1.2])], '#3b8fe0', 2.2, lo);
      R.line([xf([0.95, 0.85, 0.25]), xf([0.95, 2.7 + lift, 0.25])], '#e5484d', 2.6, { inObj: true, layer: 5 });
    }

    // tejado elevado con paneles (de noche los paneles se ven apagados)
    var roofXf = makeXf([0, 2.95, 0], 0, 0.14, xf);
    R.setLayer(roofL);
    R.box([0, 0, 0], [4.2, 0.16, 4.0], '#4b4249', { xf: roofXf, colors: { top: '#5a4f57' } });
    R.setLayer(roofL + 1);
    var panXf = makeXf([0, 2.95 + lift, 0], 0, 0.14, xf);
    var panelFill = E.mixHex('#0f1b3e', '#2149a8', sk.dayK);
    var cellA = e * (0.3 + 0.7 * sk.dayK);
    var xs = [-1.2, 0, 1.2], zs = [-0.55, 0.55], hw = 0.52, hh = 0.46, px, pz;
    for (px = 0; px < xs.length; px++) for (pz = 0; pz < zs.length; pz++) {
      var cx = xs[px], cz = zs[pz], y = 0.095;
      var q = [[cx - hw, y, cz - hh], [cx + hw, y, cz - hh], [cx + hw, y, cz + hh], [cx - hw, y, cz + hh]].map(panXf);
      if (installed) {
        R.poly(q, panelFill, { alpha: e, stroke: '#eaf1ff', layer: 0.2 });
        var m = function (u, v) { return panXf([cx + (u - 0.5) * 2 * hw, y + 0.002, cz + (v - 0.5) * 2 * hh]); };
        R.line([m(0.333, 0), m(0.333, 1)], '#8fb2f0', 1, { inObj: true, layer: roofL + 1.5, alpha: cellA });
        R.line([m(0.666, 0), m(0.666, 1)], '#8fb2f0', 1, { inObj: true, layer: roofL + 1.5, alpha: cellA });
        R.line([m(0, 0.5), m(1, 0.5)], '#8fb2f0', 1, { inObj: true, layer: roofL + 1.5, alpha: cellA });
      } else {
        R.poly([[cx - hw, 0.09, cz - hh], [cx + hw, 0.09, cz - hh], [cx + hw, 0.09, cz + hh], [cx - hw, 0.09, cz + hh]].map(roofXf),
          '#9fbcf5', { alpha: 0.2, stroke: 'rgba(255,255,255,.55)', flat: true, layer: 0.2 });
      }
    }

    // poste de la casa (medidor)
    R.obj(xf([2.35, 1.3, 1.2]), id);
    R.setLayer(0);
    R.prism([2.35, 0, 1.2], 0.07, 2.65, '#9ba4ae', { xf: xf, sides: 6 });
    R.box([2.35, 2.5, 1.2], [0.07, 0.07, 0.9], '#8a7a67', { xf: xf });
    R.box([2.35, 2.6, 0.82], [0.1, 0.14, 0.1], '#f2f2f2', { xf: xf });
    R.box([2.35, 2.6, 1.58], [0.1, 0.14, 0.1], '#f2f2f2', { xf: xf });
    R.box([2.35, 1.4, 1.12], [0.24, 0.32, 0.1], '#f4f4f2', { xf: xf });
    R.box([2.35, 1.46, 1.18], [0.14, 0.12, 0.02], '#2c3e55', { xf: xf, flat: true });

    return { roof: roofXf([0, 0.09, 0]), top: xf([2.35, 2.62, 1.2]), xf: xf, roofXf: roofXf };
  }

  /* Orbita del sol con los tramos de horas criticas resaltados. */
  function drawRail(R, st) {
    var th = st.theme, sk = st.sky, t, p, q;
    var vis = function (pt) { return !underSlab(pt); };
    // circulo completo de la orbita
    for (t = 0; t < 24; t += 0.25) {
      var a = orbitPoint(t), b = orbitPoint(t + 0.25);
      if (!vis(a) || !vis(b)) continue;
      R.line([a, b], th.rail, 1.5, { alpha: 0.5, dash: [2, 5] });
    }
    // marcas de hora
    for (t = 0; t < 24; t++) {
      p = orbitPoint(t);
      if (!vis(p)) continue;
      R.line([p, V.add(p, [0, 0.01, 0])], th.rail, (t % 6 === 0) ? 5 : 3, { alpha: 0.7 });
    }
    [0, 6, 12, 18].forEach(function (h) {
      p = orbitPoint(h);
      if (vis(p)) R.label(p, h + ' h', { bg: th.pill, fg: th.pillFg, size: 9, dy: h === 12 ? -14 : 12 });
    });
    // tramos de horas criticas
    (st.blocks || []).forEach(function (bk) {
      var n = Math.max(2, Math.round((bk.b - bk.a) * 6)), i;
      for (i = 0; i < n; i++) {
        var a2 = orbitPoint(bk.a + (bk.b - bk.a) * i / n), b2 = orbitPoint(bk.a + (bk.b - bk.a) * (i + 1) / n);
        if (!vis(a2) || !vis(b2)) continue;
        R.line([a2, b2], '#ffb020', 5.5, { alpha: 0.95, glow: 9 });
      }
      var mid = orbitPoint((bk.a + bk.b) / 2);
      if (vis(mid)) R.label(mid, bk.a + '–' + bk.b + ' h', { bg: '#ffb020', fg: '#2a1a00', size: 12, dy: -20, leader: true, leaderColor: '#a05f00' });
    });
    // la hora activa se marca mas gruesa
    if (st.activeHour != null && st.inst.hours[st.activeHour]) {
      var t0 = st.inst.hours[st.activeHour].t, k;
      for (k = 0; k < 6; k++) {
        var a3 = orbitPoint(t0 + k / 6), b3 = orbitPoint(t0 + (k + 1) / 6);
        if (vis(a3) && vis(b3)) R.line([a3, b3], '#fff3b0', 8, { alpha: 0.9, glow: 12, bias: -0.5 });
      }
    }
  }

  function drawHub(R, st, infos, time) {
    var fi = st.focusHour;
    if (fi == null || !st.inst.hours[fi]) return null;
    var hr = st.inst.hours[fi], sup = 0, j;
    st.X.forEach(function (x) { sup += hr.a[x] || 0; });
    var color = sup >= hr.d - 1e-9 ? '#2fbf5a' : sup > 0 ? '#f5a623' : '#8f9aab';
    R.obj(HUB, null);
    R.setLayer(0);
    R.prism([HUB[0], HUB[1] - 0.08, HUB[2]], 1.5, 0.16, color, { sides: 22, alpha: 0.9, emissive: true });
    R.line([[HUB[0], HUB[1] - 0.1, HUB[2]], [0, 0.6, 0]], color, 1.4, { alpha: 0.45, dash: [3, 6] });
    var hot = st.focusHour === st.activeHour;
    for (j = 0; j < st.inst.n; j++) {
      var a = hr.a[j] || 0;
      if (a <= 0) continue;
      var from = infos[j].top, active = st.X.indexOf(j) >= 0;
      var len = Math.hypot(HUB[0] - from[0], HUB[2] - from[2]);
      var pts = subdivide(from, [HUB[0], HUB[1] - 0.1, HUB[2]], 16, -Math.min(2.2, 0.12 * len));
      if (active) R.line(pts, '#ffb020', hot ? 3.2 : 2.6, { id: 'o:' + fi, glow: 8, dash: [7, 6], dashOffset: -time * 26 });
      else R.line(pts, st.theme.wire, 1.6, { id: 'o:' + fi, alpha: 0.75 });
      if (Math.abs(a - 1) > 1e-9 || st.showA) {
        R.label(V.lerp(from, HUB, 0.12), fmt(a), { bg: active ? '#ffb020' : st.theme.pill, fg: active ? '#2a1a00' : st.theme.pillFg, size: 10 });
      }
    }
    return { x: HUB[0], y: HUB[1], z: HUB[2], sup: sup, d: hr.d, idx: fi };
  }

  function drawFocusLabels(R, st, i, info) {
    var L = function (p, t, dx, dy) {
      R.label(p, t, { dx: dx, dy: dy, leader: true, bg: '#1aa3c4', fg: '#ffffff', leaderColor: 'rgba(15,30,50,.75)' });
    };
    L(info.roofXf([0, 0.2, 0]), 'Panel solar', 96, -52);
    L(info.xf([0.98, 0.5, -1.0]), 'Baterías', 108, -8);
    L(info.xf([0.95, 0.9, 0.25]), 'Inversor', 108, 30);
    L(info.xf([0.3, 0.45, 1.25]), 'Breaker', 108, 68);
    L(info.xf([2.35, 1.4, 1.15]), 'Medidor', 108, 106);
  }

  function draw(R, st, time) {
    var sk = st.sky;
    drawGround(R, st);
    TREES.forEach(function (t) { drawTree(R, t[0], t[1], st); });

    var infos = [];
    st.houses.forEach(function (h, i) { infos[i] = drawHouse(R, st, i, time); });
    drawRail(R, st);
    var hub = drawHub(R, st, infos, time);

    // rayos del sol hacia los paneles instalados (solo de dia)
    if (sk.e > 0.03) {
      st.X.forEach(function (j) {
        if (!infos[j]) return;
        var t = infos[j].roof, sd = V.norm(V.sub(sk.sunPos, t)), k, a, b;
        for (k = 0; k < 7; k++) {
          a = V.add(t, V.mul(sd, k * 1.7)); b = V.add(t, V.mul(sd, (k + 1) * 1.7));
          R.line([a, b], '#ffd24a', 2.4, { alpha: 0.62 * (1 - k / 7) * sk.dayK, glow: 9, bias: -1 });
        }
      });
    }

    // anillos en el suelo
    R.obj([0, 0, 0], null, 'first'); R.setLayer(2);
    var contrib = {};
    if (st.focusHour != null && st.inst.hours[st.focusHour]) {
      Object.keys(st.inst.hours[st.focusHour].a).forEach(function (j) { if (st.inst.hours[st.focusHour].a[j] > 0) contrib[j] = 1; });
    }
    st.houses.forEach(function (h, i) {
      if (st.pending && st.pending.indexOf(i) >= 0) ring(R, h.x, h.z, 4.8, '#ff8a1f', 0.95, 0.26);
      else if (st.sel && st.sel.type === 'house' && st.sel.i === i) ring(R, h.x, h.z, 4.7, '#3d7bff', 0.9, 0.22);
      else if (st.hover === 'h:' + i) ring(R, h.x, h.z, 4.5, '#ffffff', 0.7, 0.16);
      else if (contrib[i]) ring(R, h.x, h.z, 4.5, '#ffd24a', 0.55, 0.14);
      if (st.optSet && st.optSet.indexOf(i) >= 0) ring(R, h.x, h.z, 4.1, '#2fbf5a', 0.95, 0.2);
      if (st.pick === i) ring(R, h.x, h.z, 4.1, '#ffb020', 0.95, 0.2);
    });

    // etiquetas
    st.houses.forEach(function (h, i) {
      var top = infos[i].roof, t = [top[0], top[1] + 1.2, top[2]];
      R.label(t, 'Casa ' + (i + 1), { bg: st.theme.tag, fg: '#ffffff', size: 11 });
      if (st.gains && st.gains[i] != null && (st.X.indexOf(i) < 0 || st.pick === i)) {
        var picked = st.pick === i;
        R.label([top[0], top[1] + 2.1, top[2]], (picked ? '✔ ' : '') + '+' + fmt(st.gains[i]),
          { bg: picked ? '#ffb020' : '#ffffff', fg: '#10203a', border: picked ? '#a05f00' : 'rgba(0,0,0,.25)', size: 12 });
      }
    });
    var focus = null;
    if (st.sel && st.sel.type === 'house') focus = st.sel.i;
    else if (st.hover && st.hover.indexOf('h:') === 0) focus = +st.hover.slice(2);
    if (st.callouts && focus != null && st.X.indexOf(focus) >= 0) drawFocusLabels(R, st, focus, infos[focus]);

    return { infos: infos, hub: hub };
  }

  root.Scene = {
    draw: draw, SLAB: SLAB, TONES: TONES, ORBIT_R: ORBIT_R, ORBIT_SIN: ORBIT_SIN, HUB: HUB,
    orbitDir: orbitDir, orbitPoint: orbitPoint
  };
})(this);
