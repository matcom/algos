/* Controlador: estado, reloj y ciclo dia/noche, interaccion, panel y pasos. */
(function () {
  'use strict';
  var C = window.CCH, E = window.Engine, S = window.Scene;
  var canvas = document.getElementById('c');
  var R = new E.Renderer(canvas);
  var $ = function (id) { return document.getElementById(id); };
  var MAXN = 16, MAXH = 24;

  /* ---------- paletas segun la altura del sol ---------- */
  var PAL = {
    night: {
      skyTop: '#060b1a', skyBottom: '#1b3157', grass: '#2f5f45', grass2: '#376d4f', soil: '#3a281d', wall: '#a8a39b',
      tree1: '#244f39', tree2: '#2d5f46', wire: '#9fb0cf', pill: '#24365a', pillFg: '#e8eefc', tag: '#3a5388',
      rail: '#c9d8ff', shadow: 0.28, ambient: 0.42
    },
    gold: {
      skyTop: '#46558f', skyBottom: '#f6a66a', grass: '#7aa86a', grass2: '#8cb878', soil: '#7d5436', wall: '#e8d9c3',
      tree1: '#4a8454', tree2: '#58966a', wire: '#8d96a8', pill: '#fff3e2', pillFg: '#3a2410', tag: '#5a3d52',
      rail: '#ffe3a3', shadow: 0.3, ambient: 0.52
    },
    day: {
      skyTop: '#bfe0fb', skyBottom: '#f5faff', grass: '#86c07a', grass2: '#9ccf8f', soil: '#8b5e3c', wall: '#efe9df',
      tree1: '#4f9d5d', tree2: '#5db06b', wire: '#7f8ba0', pill: '#ffffff', pillFg: '#10203a', tag: '#1d2b44',
      rail: '#e0a400', shadow: 0.2, ambient: 0.6
    }
  };
  function clamp(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function smooth(a, b, x) { var t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
  function mixPal(a, b, k) {
    var o = {};
    Object.keys(a).forEach(function (key) {
      o[key] = typeof a[key] === 'number' ? a[key] + (b[key] - a[key]) * k : E.mixHex(a[key], b[key], k);
    });
    return o;
  }
  function palette(e) {
    var p = clamp((e + 0.3) / 0.75, 0, 1);
    return p < 0.4 ? mixPal(PAL.night, PAL.gold, p / 0.4) : mixPal(PAL.gold, PAL.day, (p - 0.4) / 0.6);
  }
  function computeSky(t, time) {
    var sp = S.orbitPoint(t), mp = [-sp[0], -sp[1], -sp[2]], e = sp[1] / (S.ORBIT_R * S.ORBIT_SIN) * 0.9;
    var sunI = smooth(-0.05, 0.25, e), moonI = 0.38 * smooth(0.05, -0.25, e);
    var useSun = sunI >= moonI, warm = clamp(e / 0.5, 0, 1);
    var gl = function (a, b) { return Math.round(a + (b - a) * warm); };
    return {
      t: t, e: e, sunPos: sp, moonPos: mp, light: E.V.norm(useSun ? sp : mp), lightK: Math.max(sunI, moonI),
      dayK: clamp(e / 0.35, 0, 1), nightK: 1 - clamp((e + 0.1) / 0.3, 0, 1),
      starK: clamp((-e - 0.02) / 0.25, 0, 1), time: time,
      sunCol: E.mixHex('#ff7a2f', '#ffd24a', warm),
      sunGlow: 'rgba(' + gl(255, 255) + ',' + gl(140, 225) + ',' + gl(60, 110) + ',' + (0.5 + 0.05 * warm).toFixed(2) + ')'
    };
  }

  /* ---------- estado ---------- */
  var st = {
    inst: { n: 0, k: 0, hours: [] }, houses: [], X: [], install: {}, gains: null, pick: null, optSet: null,
    sel: null, hover: null, hoverHour: null, tool: 'install', callouts: true, showA: false,
    theme: PAL.day, sky: computeSky(9.5, 0), blocks: [], activeHour: null, focusHour: null,
    log: [], tab: 0, showOpt: false, pending: null
  };
  var clock = { t: 9.5, playing: false, speed: 1 };
  var token = 0, an = null, autoRot = false, interacting = false;
  var now = function () { return performance.now() / 1000; };
  function fmt(x) { return Math.abs(x - Math.round(x)) < 1e-9 ? String(Math.round(x)) : x.toFixed(2).replace(/0+$/, ''); }
  var pad = function (n) { return (n < 10 ? '0' : '') + n; };

  /* ---------- horas del dia ---------- */
  function slotFree(t, except) {
    return !st.inst.hours.some(function (h, i) { return i !== except && h.t === t; });
  }
  function nextSlot() {
    for (var k = 0; k < 24; k++) { var t = (8 + k) % 24; if (slotFree(t, -1)) return t; }
    return -1;
  }
  function assignTimes(hours) {
    var used = {}, c = 0;
    hours.forEach(function (h) { if (h.t != null) used[h.t] = 1; });
    hours.forEach(function (h) {
      if (h.t == null) { while (used[(8 + c) % 24]) c++; h.t = (8 + c) % 24; used[h.t] = 1; c++; }
    });
  }
  function computeBlocks() {
    var ts = st.inst.hours.map(function (h) { return h.t; }).sort(function (a, b) { return a - b; });
    var out = [];
    ts.forEach(function (t) {
      var last = out[out.length - 1];
      if (last && last.b === t) last.b = t + 1; else if (!last || last.b < t) out.push({ a: t, b: t + 1 });
    });
    st.blocks = out;
  }
  function activeHourIdx() {
    var f = Math.floor(clock.t), idx = null;
    st.inst.hours.forEach(function (h, i) { if (h.t === f) idx = i; });
    return idx;
  }
  function phase(t) {
    if (t < 5.5 || t >= 20.5) return 'Noche';
    if (t < 7.5) return 'Amanecer';
    if (t < 11) return 'Mañana';
    if (t < 14) return 'Mediodía';
    if (t < 17.5) return 'Tarde';
    return 'Atardecer';
  }

  /* ---------- ejemplos ---------- */
  function circle(n, r) {
    var a = [], i, t;
    for (i = 0; i < n; i++) { t = i / n * 2 * Math.PI - Math.PI / 2; a.push([Math.cos(t) * r, Math.sin(t) * r * 0.82]); }
    return a;
  }
  function graphPreset(n, edges, k, r) {
    return { n: n, k: k, pos: circle(n, r), hours: C.fromGraph(n, edges, k).hours };
  }
  function unit(sites) { var a = {}; sites.forEach(function (j) { a[j] = 1; }); return { d: 1, w: 1, a: a }; }
  function randomGraph() {
    var n = 8, edges = [], i, j;
    do {
      edges = [];
      for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) if (Math.random() < 0.28) edges.push([i, j]);
    } while (edges.length < 7 || edges.length > 11);
    return graphPreset(n, edges, 3, 10.5);
  }
  var PRESETS = {
    sat: function () {
      return {
        n: 3, k: 2, pos: [[-7, 1.5], [7, 1.5], [0, -8]],
        hours: [{ d: 4, w: 1, a: { 0: 3, 1: 3 } }, { d: 2, w: 1, a: { 1: 1, 2: 2 } }, { d: 3, w: 2, a: { 0: 1, 2: 2 } }]
      };
    },
    tri: function () { return graphPreset(3, [[0, 1], [1, 2], [0, 2]], 2, 7.5); },
    c5: function () { return graphPreset(5, [[0, 1], [1, 2], [2, 3], [3, 4], [4, 0]], 2, 9); },
    fail: function () {
      return graphPreset(7, [[0, 2], [0, 4], [0, 5], [1, 2], [2, 3], [3, 5], [4, 6], [5, 6]], 3, 10.5);
    },
    rand: randomGraph,
    ex2: function () {
      return {
        n: 3, k: 2, pos: [[-7, 3], [7, 3], [0, -8]],
        hours: [unit([0, 1]), unit([0, 1]), unit([0, 2]), unit([0, 2]), unit([1]), unit([2])]
      };
    },
    barrio: function () {
      return {
        n: 6, k: 3, pos: [[-10, -5.5], [0, -7], [10, -5.5], [-10, 5.5], [0, 7], [10, 5.5]],
        hours: [
          { d: 3, w: 2, a: { 0: 2, 1: 2 } }, { d: 2, w: 1, a: { 1: 1, 2: 2, 4: 1 } },
          { d: 4, w: 3, a: { 3: 2, 4: 3 } }, { d: 1, w: 1, a: { 2: 1, 5: 1 } },
          { d: 5, w: 2, a: { 0: 1, 3: 3, 4: 2, 5: 2 } }
        ]
      };
    }
  };

  function fitCamera(pos) {
    var ext = 6, asp = R.cssW && R.cssH ? R.cssW / R.cssH : 1.4;
    pos.forEach(function (q) { ext = Math.max(ext, Math.abs(q[0]) + 4, (Math.abs(q[1]) + 4) * 1.25); });
    R.cam.dist = Math.max(44, Math.min(72, ext * 1.75 / Math.min(1.2, asp) + 16));
    R.cam.target = [0, 3, 0];
  }

  function load(name) {
    var p = PRESETS[name]();
    token++;
    assignTimes(p.hours);
    st.inst = { n: p.n, k: p.k, hours: p.hours };
    st.houses = p.pos.map(function (q) { return { x: q[0], z: q[1], rot: 0 }; });
    st.X = []; st.install = {}; st.gains = null; st.pick = null; st.optSet = null;
    st.sel = null; st.pending = null; st.log = []; st.showOpt = false; st.hoverHour = null;
    var t0 = Math.min.apply(null, p.hours.map(function (h) { return h.t; }));
    clock.t = (isFinite(t0) ? t0 : 8) + 0.5; clock.playing = false; syncPlay();
    fitCamera(p.pos);
    afterGraphChange();
  }

  /* ---------- analisis y cambios de estado ---------- */
  function analyse() { an = { greedy: C.greedy(st.inst), opt: C.optimal(st.inst) }; }
  function afterGraphChange() {
    var inst = st.inst;
    inst.k = Math.max(0, Math.min(inst.k, inst.n));
    if (st.X.length > inst.k) st.X = st.X.slice(0, inst.k);
    var kr = $('kRange');
    kr.max = String(Math.max(inst.n, 1)); kr.value = String(inst.k);
    $('kVal').textContent = String(inst.k);
    st.gains = null; st.pick = null; st.optSet = null; st.log = []; st.showOpt = false;
    analyse(); renderTab(); renderStats(); renderInspector();
  }
  function touchX() {
    token++; st.gains = null; st.pick = null; st.optSet = null;
    renderStats(); renderInspector();
  }
  function toast(msg) {
    var t = $('toast'); t.textContent = msg; t.hidden = false;
    clearTimeout(toast.h); toast.h = setTimeout(function () { t.hidden = true; }, 2600);
  }

  function toggleHouse(j) {
    var i = st.X.indexOf(j);
    if (i >= 0) { st.X.splice(i, 1); delete st.install[j]; touchX(); return; }
    if (st.X.length >= st.inst.k) { toast('Presupuesto agotado: k = ' + st.inst.k + '. Quita una instalación o sube k.'); return; }
    st.X.push(j); st.install[j] = now(); touchX();
  }
  function removeHouse(j) {
    var inst = st.inst;
    inst.hours.forEach(function (hr) {
      var na = {};
      Object.keys(hr.a).forEach(function (key) {
        var q = +key; if (q === j) return; na[q > j ? q - 1 : q] = hr.a[key];
      });
      hr.a = na;
    });
    st.houses.splice(j, 1); inst.n--;
    st.X = st.X.filter(function (x) { return x !== j; }).map(function (x) { return x > j ? x - 1 : x; });
    var ni = {}; Object.keys(st.install).forEach(function (key) { var q = +key; if (q !== j) ni[q > j ? q - 1 : q] = st.install[key]; });
    st.install = ni; st.sel = null; st.pending = null; token++;
    afterGraphChange();
  }
  function removeHour(i) {
    st.inst.hours.splice(i, 1); st.sel = null; st.hoverHour = null; token++; afterGraphChange();
  }
  function addHouse(x, z) {
    if (st.inst.n >= MAXN) { toast('Máximo ' + MAXN + ' casas (para que el óptimo exhaustivo sea instantáneo).'); return; }
    var lim = [S.SLAB.w / 2 - 2.5, S.SLAB.d / 2 - 2.5];
    x = Math.max(-lim[0], Math.min(lim[0], x)); z = Math.max(-lim[1], Math.min(lim[1], z));
    for (var i = 0; i < st.houses.length; i++) {
      if (Math.hypot(st.houses[i].x - x, st.houses[i].z - z) < 4.4) { toast('Demasiado cerca de otra casa.'); return; }
    }
    st.houses.push({ x: x, z: z, rot: 0 }); st.inst.n++; token++; afterGraphChange();
  }
  function connect(j) {
    if (st.pending == null) { st.pending = j; toast('Casa ' + (j + 1) + ' elegida. Ahora haz clic en la otra casa.'); return; }
    var a = st.pending; st.pending = null;
    if (a === j) return;
    var hrs = st.inst.hours, found = -1;
    hrs.forEach(function (hr, i) {
      var ks = Object.keys(hr.a).filter(function (q) { return hr.a[q] > 0; }).map(Number);
      if (ks.length === 2 && ks.indexOf(a) >= 0 && ks.indexOf(j) >= 0 && hr.d === 1 && hr.w === 1) found = i;
    });
    if (found >= 0) { hrs.splice(found, 1); toast('Hora entre las casas ' + (a + 1) + ' y ' + (j + 1) + ' eliminada.'); }
    else {
      var t = nextSlot();
      if (t < 0) { toast('Máximo ' + MAXH + ' horas: una por cada hora del día.'); return; }
      var o = {}; o[a] = 1; o[j] = 1; hrs.push({ d: 1, w: 1, a: o, t: t });
      toast('Hora creada entre las casas ' + (a + 1) + ' y ' + (j + 1) + ' (' + t + '–' + (t + 1) + ' h).');
    }
    token++; afterGraphChange();
  }

  /* ---------- voraz y optimo ---------- */
  function applySeq(list, delay, done) {
    var my = ++token, i = 0;
    st.X = []; st.install = {}; st.gains = null; st.pick = null;
    (function next() {
      if (my !== token) return;
      if (i >= list.length) { if (done) done(); return; }
      st.X.push(list[i]); st.install[list[i]] = now(); i++;
      renderStats(); setTimeout(next, delay);
    })();
    renderStats();
  }
  function greedyStep(cb) {
    var q = Math.min(st.inst.k, st.inst.n);
    if (st.X.length >= q) { toast('El presupuesto ya está usado (k = ' + st.inst.k + ').'); return; }
    var step = C.greedyStep(st.inst, st.X);
    if (step.pick < 0) return;
    st.gains = step.gains; st.pick = step.pick; st.optSet = null;
    var my = ++token;
    renderStats();
    setTimeout(function () {
      if (my !== token) return;
      st.X.push(step.pick); st.install[step.pick] = now(); st.pick = null;
      st.log.push('Paso ' + st.X.length + ': casa ' + (step.pick + 1) + ' (ganancia +' + fmt(step.gains[step.pick]) + ') → f = ' + fmt(C.f(st.inst, st.X)));
      renderTab(); renderStats();
      if (cb) cb();
    }, 950);
  }
  function greedyAll() {
    var q = Math.min(st.inst.k, st.inst.n);
    if (st.X.length >= q) { st.X = []; st.install = {}; st.log = []; }
    (function loop() {
      if (st.X.length >= q) return;
      greedyStep(function () { setTimeout(loop, 450); });
    })();
  }
  function showOpt() { st.showOpt = true; st.optSet = an.opt.set.slice(); renderTab(); renderStats(); }
  function applyOpt() { st.showOpt = true; st.optSet = an.opt.set.slice(); applySeq(an.opt.set, 380); renderTab(); }
  function findCover() {
    var cov = C.hasVertexCover(st.inst);
    if (!cov) { toast('No existe una cobertura de vértices con ' + st.inst.k + ' casas.'); return; }
    applySeq(cov, 380);
  }

  /* ---------- barra de horas ---------- */
  var lastClock = '', lastAct = -2, lastPhase = '';
  function syncPlay() {
    var b = $('btnPlay');
    b.setAttribute('aria-pressed', clock.playing ? 'true' : 'false');
    b.textContent = clock.playing ? '❚❚' : '▶';
  }
  function renderHud() {
    var inst = st.inst, sup = C.supplyOf(inst, st.X);
    computeBlocks();
    var order = inst.hours.map(function (h, i) { return i; }).sort(function (a, b) { return inst.hours[a].t - inst.hours[b].t; });
    $('hourChips').innerHTML = order.map(function (i) {
      var hr = inst.hours[i], s = sup[i], over = s > hr.d + 1e-9, full = s >= hr.d - 1e-9;
      var pct = Math.round(100 * Math.min(1, s / hr.d));
      var cls = 'chip hr' + (full ? ' full' : '') + (st.sel && st.sel.type === 'hour' && st.sel.i === i ? ' sel' : '') +
        (st.activeHour === i ? ' now' : '');
      var tip = 'h' + (i + 1) + ' · ' + hr.t + '–' + (hr.t + 1) + ' h · demanda ' + fmt(hr.d) + ', peso ' + fmt(hr.w) +
        ' · llega ' + fmt(s) + ', cuenta ' + fmt(Math.min(s, hr.d)) + (over ? ', se pierde ' + fmt(s - hr.d) : '');
      return '<button class="' + cls + '" data-hi="' + i + '" title="' + tip + '" aria-label="' + tip + '">' +
        '<span class="hl">' + hr.t + '–' + (hr.t + 1) + ' h</span>' +
        '<span class="gauge"><i style="height:' + pct + '%"></i>' + (over ? '<u></u>' : '') + '</span>' +
        '<span class="hv">' + fmt(Math.min(s, hr.d)) + '/' + fmt(hr.d) + '</span></button>';
    }).join('') || '<span class="empty">Sin horas críticas. Usa «Conectar» para crear una entre dos casas.</span>';
    $('skyRange').textContent = st.blocks.length ? st.blocks.map(function (b) { return b.a + '–' + b.b; }).join(' · ') + ' h' : '—';
    $('bands').innerHTML = st.blocks.map(function (b) {
      return '<i style="left:' + (b.a / 24 * 100) + '%;width:' + ((b.b - b.a) / 24 * 100) + '%"></i>';
    }).join('');
    renderHudEdit(); renderNow();
    lastAct = -2;
  }
  function renderNow() {
    var inst = st.inst, i = st.activeHour, el = $('skyNow');
    if (i == null || i < 0 || !inst.hours[i]) { el.textContent = 'Fuera de hora crítica'; return; }
    var hr = inst.hours[i], s = C.supplyOf(inst, st.X)[i];
    el.innerHTML = hr.t + '–' + (hr.t + 1) + ' h<i>' + fmt(Math.min(s, hr.d)) + '/' + fmt(hr.d) + '</i>';
  }
  function renderHudEdit() {
    var el = $('hudEdit'), inst = st.inst, s = st.sel;
    if (!s || s.type !== 'hour' || !inst.hours[s.i]) {
      el.className = 'hud-edit' + (inst.hours.length < 24 ? ' on' : '');
      el.innerHTML = '<button class="mini" data-act="addHour" title="Añadir una hora crítica">+ Hora</button><span>Toca una ficha para editar su hora, demanda y peso.</span>';
      return;
    }
    var hr = inst.hours[s.i], o = '';
    for (var t = 0; t < 24; t++) {
      var free = slotFree(t, s.i);
      o += '<option value="' + t + '"' + (t === hr.t ? ' selected' : '') + (free ? '' : ' disabled') + '>' + t + '–' + (t + 1) + ' h</option>';
    }
    el.className = 'hud-edit on';
    el.innerHTML = '<label for="he-t">Hora</label><select id="he-t" data-f="t">' + o + '</select>' +
      '<label for="he-d">d</label><input id="he-d" type="number" min="0.5" step="0.5" value="' + hr.d + '" data-f="d">' +
      '<label for="he-w">w</label><input id="he-w" type="number" min="0" step="0.5" value="' + hr.w + '" data-f="w">' +
      '<button class="mini" data-act="addHour" title="Añadir otra hora crítica">+ Hora</button>' +
      '<button class="mini danger" data-act="delHour" title="Borrar esta hora">Borrar</button>';
  }
  function addHour() {
    var inst = st.inst; if (inst.hours.length >= 24) { toast('Máximo 24 horas (una por franja del día).'); return; }
    var t = nextSlot(), a = {}; a[0] = 1; if (inst.n > 1) a[1] = 1;
    inst.hours.push({ d: 1, w: 1, a: a, t: t }); token++; afterGraphChange();
    selectHour(inst.hours.length - 1, true);
  }
  function updateHud() {
    var t = clock.t, hh = Math.floor(t), mm = Math.floor((t - hh) * 60), txt = pad(hh) + ':' + pad(mm);
    if (txt !== lastClock) { $('clockTxt').textContent = txt; lastClock = txt; }
    var ph = phase(t); if (ph !== lastPhase) { $('phaseTxt').textContent = ph; lastPhase = ph; }
    if (!updateHud.dragging) $('timeRange').value = String(t);
    if (st.activeHour !== lastAct) {
      lastAct = st.activeHour; renderNow();
      Array.prototype.forEach.call(document.querySelectorAll('.chip.hr'), function (c) {
        c.classList.toggle('now', +c.dataset.hi === st.activeHour);
      });
    }
  }

  /* ---------- panel de pasos ---------- */
  function opts(list, cur) {
    return list.map(function (o) { return '<option value="' + o[0] + '"' + (o[0] === cur ? ' selected' : '') + '>' + o[1] + '</option>'; }).join('');
  }
  function doc(text) { return '<b>' + text + '</b>'; }

  var EXAMPLES = [['sat', 'Saturación'], ['tri', 'Triángulo (grafo)'], ['c5', 'Ciclo de 5 (grafo)'], ['fail', 'El voraz falla (grafo)'],
    ['ex2', 'Ejemplo del paso 2'], ['rand', 'Grafo aleatorio'], ['barrio', 'Barrio de 6 casas']];
  var TOUR = [
    { preset: 'sat', title: '1 · El problema',
      text: '<p>Cada <b>casa</b> puede llevar un panel con batería y cada <b>hora crítica</b> pide una demanda <span class="math">d<sub>h</sub></span>. La energía <b>satura</b>: lo que sobra de una hora llena se pierde (franja roja en la ficha).</p>' +
        '<span class="eq">f(X) = Σ<sub>h</sub> w<sub>h</sub> · min{ d<sub>h</sub>, Σ<sub>j∈X</sub> a<sub>jh</sub> }</span>' +
        '<p>Por eso el valor de una casa depende de cuáles ya están instaladas, y hay que elegir en conjunto.</p>',
      tryit: 'Instala la casa 1 y luego la 2 y mira la ficha de 8–9 h: pide 4, llegan 6 y solo cuentan 4.',
      ref: 'Definición formal: <b>Enunciado, «Modelo y notación»</b>.' },
    { preset: 'tri', title: '2 · Es difícil (paso 1)',
      text: '<p>Un <b>grafo</b> es un barrio particular: vértice = casa, arista = hora alimentada solo por sus dos extremos (d = w = a = 1). Por la saturación, una arista tocada por los dos extremos cuenta una vez, así que <span class="math">f(X)</span> = aristas tocadas y «cobertura de tamaño k» equivale a «<span class="math">f(X) ≥ |E|</span>».</p>' +
        '<p>Si supiéramos resolver CCH-S rápido, resolveríamos la cobertura de vértices rápido. Por eso es NP-difícil.</p>',
      tryit: 'Pulsa «Buscar cobertura» y mira los dos veredictos: siempre coinciden. Con k = 1 el triángulo no tiene cobertura; con k = 2 sí.',
      ref: 'Demostración: <b>Paso 1, Lema 1 y Teorema 1</b>.' },
    { preset: 'ex2', title: '3 · Se puede aproximar (paso 2)',
      text: '<p>El <b>voraz</b> instala en cada paso la casa de mayor ganancia marginal (burbujas). Es rápido y no es perfecto, pero la submodularidad garantiza al menos <span class="math">1 − (1 − 1/q)<sup>q</sup> ≥ 63 %</span> del óptimo.</p>' +
        '<p>El óptimo solo se calcula aquí por fuerza bruta (hasta 16 casas). Que ningún algoritmo rápido mejore el 63 % en general no se puede ver con ejemplos.</p>',
      tryit: 'Pulsa «Voraz completo» y luego «Mostrar óptimo»: el voraz saca 5 y el óptimo 6, y la fila de garantía se cumple.',
      ref: 'Demostraciones: <b>Paso 2, Lema 2, Teorema 1 y Teorema 2</b>.' }
  ];
  function tourGo(n) {
    if (n < 0 || n >= TOUR.length) { st.tour = null; renderTab(); renderStats(); return; }
    st.tour = n; st.example = TOUR[n].preset; load(TOUR[n].preset); renderStats(); $('tabBody').scrollTop = 0;
  }

  function renderTab() {
    var body = $('tabBody'), scroll = body.scrollTop, inst = st.inst, h = '', top = '';
    var graph = C.isGraphForm(inst), q = Math.min(inst.k, inst.n);
    if (st.tour != null) {
      var T = TOUR[st.tour];
      top += '<div class="tour"><div class="tour-head"><b>' + T.title + '</b><span>' + (st.tour + 1) + ' de ' + TOUR.length + '</span></div>' + T.text +
        '<p class="try"><b>Pruébalo.</b> ' + T.tryit + '</p><p class="ref">' + T.ref + '</p>' +
        '<div class="row"><button class="btn" data-act="tourPrev"' + (st.tour === 0 ? ' disabled' : '') + '>← Anterior</button>' +
        '<button class="btn primary" data-act="tourNext">' + (st.tour === TOUR.length - 1 ? 'Terminar' : 'Siguiente →') + '</button>' +
        '<button class="btn" data-act="tourEnd">Salir</button></div></div>';
    } else {
      top += '<h2>CCH-S en una maqueta</h2>' +
        '<p>Elige dónde instalar paneles (k a la vez) para cubrir las horas críticas. La energía de una hora <b>satura</b>: lo que supera su demanda se pierde. Edita la maqueta con las herramientas de la izquierda y prueba las acciones de abajo.</p>' +
        '<div class="row"><button class="btn primary" data-act="tourStart">▶ Recorrido guiado (3 pasos)</button></div>';
    }
    var log = st.log.length ? '<ol class="log">' + st.log.map(function (s) { return '<li>' + s.replace(/^Paso \d+: /, '') + '</li>'; }).join('') + '</ol>' : '';
    h += '<div class="group"><label class="glabel" for="exSel">Ejemplo</label><select id="exSel" class="btn" data-sel="example" aria-label="Ejemplo">' +
      opts(EXAMPLES, st.example || 'sat') + '</select><button class="btn" data-act="clearX">Quitar paneles</button></div>' +
      '<div class="group"><span class="glabel">Voraz</span><button class="btn' + (st.tour === 2 ? ' primary' : '') + '" data-act="greedyStep">Paso a paso</button><button class="btn" data-act="greedyAll">Completo</button></div>' +
      '<div class="group"><span class="glabel">Óptimo</span><button class="btn" data-act="showOpt">Mostrar</button><button class="btn" data-act="applyOpt">Instalar</button></div>' +
      (graph ? '<div class="group"><span class="glabel">Grafo</span><button class="btn' + (st.tour === 1 ? ' primary' : '') + '" data-act="findCover">Buscar cobertura de vértices</button></div>' : '') +
      log;
    h = top + h +
      '<details class="why"><summary>¿Qué se demuestra aquí?</summary>' +
      '<p><b>Saturación.</b> El valor de una casa depende de las ya instaladas; esa propiedad (submodularidad) es la que hace funcionar al voraz.</p>' +
      '<p><b>Dificultad (paso 1).</b> Cuando la instancia tiene forma de grafo aparece el panel de veredictos: «¿hay cobertura de vértices?» y «¿se alcanza K = |E|?» siempre coinciden. Es la equivalencia de la reducción vista en ejemplos; la demostración está en <b>Paso 1, Teorema 1</b>.</p>' +
      '<p><b>Aproximación (paso 2).</b> El voraz logra al menos 1 − (1 − 1/q)<sup>q</sup> del óptimo (q = ' + q + ' ahora). Demostración en <b>Paso 2, Teorema 1</b>; la cota no se puede mejorar en general (<b>Teorema 2</b>, Feige), cosa que ningún ejemplo puede mostrar.</p>' +
      '<p>Con más de dos casas por hora, demandas o pesos distintos ya no es una instancia de la reducción: es el problema general, y el voraz y su garantía siguen valiendo.</p></details>';
    body.innerHTML = h;
    body.scrollTop = scroll;
  }

  function renderStats() {
    renderHud();
    var inst = st.inst, f = C.f(inst, st.X), M = 0;
    inst.hours.forEach(function (h) { M += h.w * h.d; });
    var rows = '<tr><td>Valor cubierto <span class="math">f(X)</span></td><td><span class="big">' + fmt(f) + '</span> de ' + fmt(M) + '</td></tr>' +
      '<tr><td>Casas con panel</td><td>' + st.X.length + ' de k = ' + inst.k + '</td></tr>';
    if (st.showOpt && an) {
      var g = an.greedy, o = an.opt, ratio = o.value > 0 ? g.value / o.value : 1, b = C.guarantee(inst);
      var okb = g.value + 1e-9 >= b * o.value;
      rows += '<tr><td>Óptimo exhaustivo</td><td>' + fmt(o.value) + ' · casas {' + o.set.map(function (x) { return x + 1; }).join(', ') + '}</td></tr>' +
        '<tr><td>Voraz (desde cero)</td><td>' + fmt(g.value) + ' · casas {' + g.set.map(function (x) { return x + 1; }).join(', ') + '}</td></tr>' +
        '<tr><td>Razón voraz / óptimo</td><td>' + (o.value > 0 ? ratio.toFixed(3) : '—') + '</td></tr>' +
        '<tr><td>Garantía 1 − (1 − 1/q)<sup>q</sup></td><td>' + b.toFixed(3) + ' <span class="' + (okb ? 'ok' : 'no') + '">' + (okb ? '✓ cumplida' : '✗') + '</span></td></tr>' +
        '<tr><td>Subconjuntos revisados</td><td>' + o.visited + '</td></tr>';
    }
    var html = '<table>' + rows + '</table>';
    if (true) {
      if (C.isGraphForm(inst)) {
        var cov = C.hasVertexCover(inst), E_ = inst.hours.length, opt = an.opt.value, yes = opt >= E_;
        html += '<div class="verdict"><div>Cobertura de vértices con ≤ ' + inst.k + ' casas: <b class="' + (cov ? 'ok' : 'no') + '">' + (cov ? 'sí, con {' + cov.map(function (x) { return x + 1; }).join(', ') + '}' : 'no') + '</b></div>' +
          '<div>CCH-S: ¿existe X con f(X) ≥ K = |E| = ' + E_ + '? (óptimo = ' + fmt(opt) + ') <b class="' + (yes ? 'ok' : 'no') + '">' + (yes ? 'sí' : 'no') + '</b></div>' +
          '<div class="' + ((!!cov) === yes ? 'ok' : 'no') + '">' + ((!!cov) === yes ? '✓ Los dos veredictos coinciden' : '✗ No coinciden') + '</div></div>';
      } else {
        if (st.tour === 1) html += '<div class="verdict warn">Esta instancia ya no tiene la forma de la reducción (cada hora con exactamente dos casas, aportes 1, d = w = 1).</div>';
      }
    }
    $('stats').innerHTML = html;
  }

  function renderInspector() {
    var el = $('inspector'), s = st.sel, inst = st.inst;
    if (!s) { el.innerHTML = ''; return; }
    var h = '';
    if (s.type === 'hour' && inst.hours[s.i]) {
      var hr = inst.hours[s.i], tOpts = '', t;
      for (t = 0; t < 24; t++) {
        var free = slotFree(t, s.i);
        tOpts += '<option value="' + t + '"' + (t === hr.t ? ' selected' : '') + (free ? '' : ' disabled') + '>' + t + '–' + (t + 1) + ' h' + (free ? '' : ' (ocupada)') + '</option>';
      }
      h = '<h3>Hora h' + (s.i + 1) + '</h3><div class="grid">' +
        '<label for="in-t">Hora del día</label><select id="in-t" class="btn" data-f="t">' + tOpts + '</select>' +
        '<label for="in-d">Demanda d</label><input id="in-d" type="number" min="0.5" step="0.5" value="' + hr.d + '" data-f="d">' +
        '<label for="in-w">Peso w</label><input id="in-w" type="number" min="0" step="0.5" value="' + hr.w + '" data-f="w">';
      for (var j = 0; j < inst.n; j++) {
        h += '<label for="in-a' + j + '">Aporte de la casa ' + (j + 1) + '</label><input id="in-a' + j + '" type="number" min="0" step="0.5" value="' + (hr.a[j] || 0) + '" data-f="a" data-j="' + j + '">';
      }
      h += '</div>';
    } else if (s.type === 'house' && s.i < inst.n) {
      var on = st.X.indexOf(s.i) >= 0;
      h = '<h3>Casa ' + (s.i + 1) + ' · ' + (on ? '<span class="ok">con panel</span>' : 'sin panel') + '</h3>' +
        '<div class="row"><button class="btn" data-act="toggleSel">' + (on ? 'Quitar panel' : 'Instalar panel') + '</button></div><div class="grid">';
      inst.hours.forEach(function (hr2, i) {
        h += '<label for="in-b' + i + '">Aporte a h' + (i + 1) + ' (' + hr2.t + '–' + (hr2.t + 1) + ' h)</label><input id="in-b' + i + '" type="number" min="0" step="0.5" value="' + (hr2.a[s.i] || 0) + '" data-f="b" data-i="' + i + '">';
      });
      h += '</div>';
    }
    el.innerHTML = h;
  }

  /* ---------- eventos del panel ---------- */
  function selectHour(i, jump) {
    st.sel = { type: 'hour', i: i };
    if (jump) { clock.t = st.inst.hours[i].t + 0.5; clock.playing = false; syncPlay(); }
    renderHud(); renderInspector();
  }
  document.addEventListener('click', function (e) {
    var chip = e.target.closest ? e.target.closest('.chip.hr') : null;
    if (chip) {
      var hi = +chip.dataset.hi;
      if (st.tool === 'delete') { removeHour(hi); return; }
      selectHour(hi, true); return;
    }
    var t = e.target.closest ? e.target.closest('[data-act],[data-tool]') : null;
    if (!t) return;
    if (t.dataset.tool) {
      st.tool = t.dataset.tool; st.pending = null;
      Array.prototype.forEach.call(document.querySelectorAll('.tool'), function (b) { b.classList.toggle('on', b === t); });
      var hints = {
        install: 'Clic en una casa: instalar o quitar el panel · arrastra el sol por su órbita para cambiar la hora',
        move: 'Arrastra una casa para moverla', add: 'Clic en el terreno para añadir una casa',
        connect: 'Clic en dos casas para crear (o quitar) una hora entre ellas',
        delete: 'Clic en una casa para borrarla, o en una ficha de hora para borrar esa hora'
      };
      $('hint').textContent = hints[st.tool];
      return;
    }
    var a = t.dataset.act;
    if (a === 'greedyStep') greedyStep();
    else if (a === 'greedyAll') greedyAll();
    else if (a === 'showOpt') showOpt();
    else if (a === 'applyOpt') applyOpt();
    else if (a === 'findCover') findCover();
    else if (a === 'tourStart') tourGo(0);
    else if (a === 'tourNext') tourGo(st.tour + 1);
    else if (a === 'tourPrev') tourGo(st.tour - 1);
    else if (a === 'tourEnd') { st.tour = null; renderTab(); }
    else if (a === 'addHour') addHour();
    else if (a === 'delHour' && st.sel && st.sel.type === 'hour') removeHour(st.sel.i);
    else if (a === 'clearX') { st.X = []; st.install = {}; st.log = []; touchX(); renderTab(); }
    else if (a === 'toggleSel' && st.sel && st.sel.type === 'house') { toggleHouse(st.sel.i); }
  });
  $('hourChips').addEventListener('mouseover', function (e) {
    var c = e.target.closest ? e.target.closest('.chip.hr') : null; st.hoverHour = c ? +c.dataset.hi : null;
  });
  $('hourChips').addEventListener('mouseleave', function () { st.hoverHour = null; });
  document.addEventListener('change', function (e) {
    var t = e.target;
    if (t.dataset && t.dataset.sel === 'example') { st.example = t.value; st.tour = null; load(t.value); renderStats(); return; }
    if (t.id === 'kRange' || t.id === 'timeRange') return;
    if (t.dataset && t.dataset.f && st.sel) {
      var inst = st.inst;
      if (t.dataset.f === 't') {
        var nt = parseInt(t.value, 10);
        if (slotFree(nt, st.sel.i)) inst.hours[st.sel.i].t = nt; else toast('Esa hora del día ya está ocupada.');
        token++; renderStats(); renderInspector(); return;
      }
      var v = Math.max(0, parseFloat(t.value) || 0);
      if (st.sel.type === 'hour') {
        var hr = inst.hours[st.sel.i];
        if (t.dataset.f === 'd') hr.d = Math.max(0.5, v);
        else if (t.dataset.f === 'w') hr.w = v;
        else if (t.dataset.f === 'a') { if (v > 0) hr.a[+t.dataset.j] = v; else delete hr.a[+t.dataset.j]; }
      } else if (t.dataset.f === 'b') {
        var h2 = inst.hours[+t.dataset.i];
        if (v > 0) h2.a[st.sel.i] = v; else delete h2.a[st.sel.i];
      }
      token++; analyse(); st.gains = null; st.optSet = null; renderStats(); renderInspector();
    }
  });
  $('kRange').addEventListener('input', function (e) {
    st.inst.k = +e.target.value; $('kVal').textContent = String(st.inst.k);
    if (st.X.length > st.inst.k) { st.X = st.X.slice(0, st.inst.k); }
    token++; st.gains = null; st.optSet = null; analyse(); renderTab(); renderStats();
  });
  $('timeRange').addEventListener('input', function (e) {
    clock.t = +e.target.value; clock.playing = false; syncPlay(); updateHud.dragging = true;
  });
  $('timeRange').addEventListener('change', function () { updateHud.dragging = false; });
  $('timeRange').addEventListener('pointerup', function () { updateHud.dragging = false; });
  function setHud(mini) {
    $('skyHud').classList.toggle('mini', mini); var b = $('btnHud');
    b.innerHTML = mini ? '&#9662;' : '&#9652;'; b.setAttribute('aria-expanded', String(!mini));
    b.title = mini ? 'Ampliar el banner' : 'Reducir a la hora actual';
    try { localStorage.setItem('cchHudMini', mini ? '1' : '0'); } catch (e) {}
  }
  $('btnHud').addEventListener('click', function () { setHud(!$('skyHud').classList.contains('mini')); });
  try { if (localStorage.getItem('cchHudMini') === '1') setHud(true); } catch (e) {}
  $('btnPlay').addEventListener('click', function () { clock.playing = !clock.playing; syncPlay(); });
  $('btnSpeed').addEventListener('click', function (e) {
    var sp = [1, 2, 4, 0.5], i = sp.indexOf(clock.speed); clock.speed = sp[(i + 1) % sp.length];
    e.currentTarget.textContent = clock.speed + '×';
  });
  $('btnReset').addEventListener('click', function () { R.cam.yaw = 0.78; R.cam.pitch = 0.5; R.cam.target = [0, 3, 0]; });
  $('btnAuto').addEventListener('click', function (e) {
    autoRot = !autoRot; e.currentTarget.setAttribute('aria-pressed', autoRot ? 'true' : 'false');
  });
  $('btnLabels').addEventListener('click', function (e) {
    st.callouts = !st.callouts; e.currentTarget.setAttribute('aria-pressed', st.callouts ? 'true' : 'false');
  });

  /* ---------- camara y raton ---------- */
  var ptrs = {}, drag = null, pinch = null;
  function pos(e) { var r = canvas.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
  function clampCam() {
    var c = R.cam;
    c.pitch = Math.max(-1.2, Math.min(1.5, c.pitch));
    c.dist = Math.max(14, Math.min(85, c.dist));
    c.target[0] = Math.max(-22, Math.min(22, c.target[0]));
    c.target[2] = Math.max(-18, Math.min(18, c.target[2]));
  }
  /* Mueve el reloj hasta que el astro quede lo mas cerca posible del puntero. */
  function skyDrag(p, kind) {
    var best = 1e9, bt = clock.t, s, q, pt;
    for (s = 0; s < 24; s += 0.08) {
      pt = S.orbitPoint(s);
      if (kind === 'moon') pt = [-pt[0], -pt[1], -pt[2]];
      q = R.cam.project(pt);
      if (!q) continue;
      var d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < best) { best = d; bt = s; }
    }
    clock.t = bt; clock.playing = false; syncPlay();
  }
  canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  canvas.addEventListener('pointerdown', function (e) {
    canvas.setPointerCapture(e.pointerId);
    var p = pos(e); ptrs[e.pointerId] = p;
    var ids = Object.keys(ptrs);
    if (ids.length === 2) {
      var a = ptrs[ids[0]], b = ptrs[ids[1]];
      pinch = { d0: Math.hypot(a.x - b.x, a.y - b.y), dist0: R.cam.dist }; drag = null; return;
    }
    var body = R.pickBody(p.x, p.y), id = body ? null : R.pick(p.x, p.y);
    drag = { mode: (e.button === 2 || e.shiftKey) ? 'pan' : 'orbit', sx: p.x, sy: p.y, lx: p.x, ly: p.y, moved: false, id: id };
    if (body && e.button === 0) { drag.mode = 'sky'; drag.body = body; drag.moved = true; skyDrag(p, body); }
    else if (st.tool === 'move' && id && id.charAt(0) === 'h' && e.button === 0) {
      drag.mode = 'house'; drag.house = +id.slice(2); st.sel = { type: 'house', i: drag.house }; renderInspector();
    }
    interacting = true; canvas.style.cursor = 'grabbing';
  });
  canvas.addEventListener('pointermove', function (e) {
    var p = pos(e);
    if (ptrs[e.pointerId]) ptrs[e.pointerId] = p;
    if (pinch && Object.keys(ptrs).length >= 2) {
      var ids = Object.keys(ptrs), a = ptrs[ids[0]], b = ptrs[ids[1]];
      R.cam.dist = pinch.dist0 * pinch.d0 / Math.max(10, Math.hypot(a.x - b.x, a.y - b.y)); clampCam(); return;
    }
    if (drag) {
      var dx = p.x - drag.lx, dy = p.y - drag.ly;
      if (Math.hypot(p.x - drag.sx, p.y - drag.sy) > 4) drag.moved = true;
      drag.lx = p.x; drag.ly = p.y;
      if (!drag.moved) return;
      var c = R.cam;
      if (drag.mode === 'sky') { skyDrag(p, drag.body); return; }
      if (drag.mode === 'orbit') { c.yaw -= dx * 0.008; c.pitch += dy * 0.008; }
      else if (drag.mode === 'pan') {
        var s = c.dist / c.focal, ff = E.V.norm([c.f[0], 0, c.f[2]]);
        c.target[0] += -c.r[0] * dx * s + ff[0] * dy * s * 1.4;
        c.target[2] += -c.r[2] * dx * s + ff[2] * dy * s * 1.4;
      } else if (drag.mode === 'house') {
        var g = c.groundPoint(p.x, p.y, 0), hh = st.houses[drag.house];
        if (g && hh) {
          hh.x = Math.max(-(S.SLAB.w / 2 - 2.5), Math.min(S.SLAB.w / 2 - 2.5, g[0]));
          hh.z = Math.max(-(S.SLAB.d / 2 - 2.5), Math.min(S.SLAB.d / 2 - 2.5, g[2]));
        }
      }
      clampCam(); return;
    }
    var bd = R.pickBody(p.x, p.y);
    if (bd) { st.hover = null; canvas.style.cursor = 'grab'; showTip(null); canvas.title = 'Arrastra para cambiar la hora del día'; return; }
    canvas.title = '';
    var id = R.pick(p.x, p.y);
    st.hover = id; canvas.style.cursor = id ? 'pointer' : 'grab';
    showTip(id, p);
  });
  function endPointer(e) {
    var p = pos(e); delete ptrs[e.pointerId];
    if (Object.keys(ptrs).length < 2) pinch = null;
    if (drag && !drag.moved && drag.mode !== 'house') handleClick(drag.id, p);
    if (!Object.keys(ptrs).length) { drag = null; interacting = false; canvas.style.cursor = 'grab'; }
  }
  canvas.addEventListener('pointerup', endPointer);
  canvas.addEventListener('pointercancel', function (e) { delete ptrs[e.pointerId]; drag = null; pinch = null; interacting = false; });
  canvas.addEventListener('pointerleave', function () { st.hover = null; showTip(null); });
  canvas.addEventListener('wheel', function (e) {
    e.preventDefault(); R.cam.dist *= Math.exp(e.deltaY * 0.0012); clampCam();
  }, { passive: false });
  canvas.addEventListener('keydown', function (e) {
    var c = R.cam, k = e.key, used = true;
    if (k === 'ArrowLeft') c.yaw += 0.1; else if (k === 'ArrowRight') c.yaw -= 0.1;
    else if (k === 'ArrowUp') c.pitch += 0.08; else if (k === 'ArrowDown') c.pitch -= 0.08;
    else if (k === '+' || k === '=') c.dist *= 0.9; else if (k === '-') c.dist *= 1.1;
    else if (k === ',') { clock.t = (clock.t + 23.5) % 24; clock.playing = false; syncPlay(); }
    else if (k === '.') { clock.t = (clock.t + 0.5) % 24; clock.playing = false; syncPlay(); }
    else used = false;
    if (used) { e.preventDefault(); clampCam(); }
  });

  function handleClick(id, p) {
    var tool = st.tool, kind = id ? id.charAt(0) : null, idx = id ? +id.slice(2) : -1;
    if (tool === 'add') {
      var g = R.cam.groundPoint(p.x, p.y, 0);
      if (g) addHouse(g[0], g[2]);
      return;
    }
    if (kind === 'h') {
      if (tool === 'delete') { removeHouse(idx); return; }
      if (tool === 'connect') { st.sel = { type: 'house', i: idx }; connect(idx); renderInspector(); return; }
      st.sel = { type: 'house', i: idx };
      if (tool === 'install') toggleHouse(idx); else renderInspector();
      renderInspector();
    } else if (kind === 'o') {
      if (tool === 'delete') { removeHour(idx); return; }
      selectHour(idx, false);
    } else { st.sel = null; st.pending = null; renderInspector(); renderHud(); }
  }

  function showTip(id, p) {
    var tip = $('tip');
    if (!id || !p) { tip.hidden = true; return; }
    var inst = st.inst, kind = id.charAt(0), i = +id.slice(2), txt = '';
    if (kind === 'h' && i < inst.n) {
      var feeds = [];
      inst.hours.forEach(function (hr, hi) { if (hr.a[i]) feeds.push('h' + (hi + 1) + ' (' + hr.t + '–' + (hr.t + 1) + ' h) × ' + fmt(hr.a[i])); });
      txt = '<b>Casa ' + (i + 1) + '</b> · ' + (st.X.indexOf(i) >= 0 ? 'con panel' : 'sin panel') + '<br>Aporta: ' + (feeds.length ? feeds.join(', ') : 'nada') +
        '<br>Ganancia si se añade: +' + fmt(st.X.indexOf(i) >= 0 ? 0 : C.gain(inst, st.X, i));
    } else if (kind === 'o' && inst.hours[i]) {
      var hr = inst.hours[i], sup = C.supplyOf(inst, st.X)[i];
      txt = '<b>Hora h' + (i + 1) + ' · ' + hr.t + '–' + (hr.t + 1) + ' h</b><br>Demanda ' + fmt(hr.d) + ', peso ' + fmt(hr.w) + '<br>Llega ' + fmt(sup) + ' → cuenta ' + fmt(Math.min(sup, hr.d)) +
        (sup > hr.d ? '<br>Se pierde ' + fmt(sup - hr.d) + ' por saturación' : '');
    }
    if (!txt) { tip.hidden = true; return; }
    tip.innerHTML = txt; tip.hidden = false;
    var w = canvas.clientWidth;
    tip.style.left = Math.min(w - 270, p.x + 14) + 'px'; tip.style.top = (p.y + 16) + 'px';
  }

  /* ---------- indicador circular de la hora activa ---------- */
  function drawDial(hub) {
    var q = R.cam.project([hub.x, hub.y, hub.z]);
    if (!q) return;
    var ctx = R.ctx, x = q.x, y = q.y - 6, r = 30, ratio = clamp(hub.sup / hub.d, 0, 1), over = hub.sup > hub.d + 1e-9;
    var hr = st.inst.hours[hub.idx];
    ctx.save();
    ctx.fillStyle = 'rgba(12,22,44,.82)'; ctx.beginPath(); ctx.arc(x, y, r + 6, 0, Math.PI * 2); ctx.fill();
    ctx.lineWidth = 7; ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(255,255,255,.18)'; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.stroke();
    if (ratio > 0) {
      ctx.strokeStyle = ratio >= 1 - 1e-9 ? '#2fbf5a' : '#f5a623';
      ctx.beginPath(); ctx.arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + ratio * Math.PI * 2); ctx.stroke();
    }
    if (over) {
      ctx.strokeStyle = '#e5484d'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(x, y, r + 7, -Math.PI / 2, -Math.PI / 2 + clamp((hub.sup - hub.d) / hub.d, 0, 1) * Math.PI * 2); ctx.stroke();
    }
    ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = '800 15px system-ui, sans-serif'; ctx.fillText(fmt(Math.min(hub.sup, hub.d)) + '/' + fmt(hub.d), x, y - 3);
    ctx.font = '600 10px system-ui, sans-serif'; ctx.fillStyle = 'rgba(255,255,255,.75)';
    ctx.fillText(over ? 'pierde ' + fmt(hub.sup - hub.d) : 'cubierto', x, y + 11);
    var txt = 'h' + (hub.idx + 1) + ' · ' + hr.t + '–' + (hr.t + 1) + ' h';
    ctx.font = '700 11px system-ui, sans-serif';
    var tw = ctx.measureText(txt).width + 14;
    ctx.fillStyle = '#ffb020'; ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(x - tw / 2, y + r + 11, tw, 18, 9); else ctx.rect(x - tw / 2, y + r + 11, tw, 18);
    ctx.fill();
    ctx.fillStyle = '#2a1a00'; ctx.fillText(txt, x, y + r + 20);
    ctx.restore();
  }

  /* ---------- bucle de dibujo ---------- */
  var lastT = 0;
  function frame(t) {
    var dt = Math.min(0.1, (t - lastT) / 1000); lastT = t;
    if (clock.playing) clock.t = (clock.t + dt * 0.8 * clock.speed) % 24;
    var sky = computeSky(clock.t, t / 1000);
    st.sky = sky; st.theme = palette(sky.e);
    R.ambient = st.theme.ambient; R.light = sky.light; R.lightK = sky.lightK;
    R.sky = { time: sky.time, sunPos: sky.sunPos, moonPos: sky.moonPos, starK: sky.starK, sunCol: sky.sunCol, sunGlow: sky.sunGlow };
    st.activeHour = activeHourIdx();
    st.focusHour = st.hoverHour != null ? st.hoverHour : (st.activeHour != null ? st.activeHour : (st.sel && st.sel.type === 'hour' ? st.sel.i : null));
    if (autoRot && !interacting) R.cam.yaw += dt * 0.18;
    R.begin();
    var out = S.draw(R, st, t / 1000);
    R.render(st.theme);
    if (R.cam.pos[1] > 0.2) R.drawLabels();
    if (out.hub) drawDial(out.hub);
    updateHud();
    requestAnimationFrame(frame);
  }
  function onResize() { R.resize(); }
  if (window.ResizeObserver) new ResizeObserver(onResize).observe(canvas); else window.addEventListener('resize', onResize);
  R.resize();

  /* ---------- arranque ---------- */
  R.cam.pitch = 0.5;
  load('sat');
  requestAnimationFrame(frame);
  window.__cch = {
    st: st, R: R, clock: clock, load: load, greedyStep: greedyStep, showOpt: showOpt, toggleHouse: toggleHouse,
    an: function () { return an; }
  };
})();
