/* Modelo de CCH-S(k): instancias, objetivo f, voraz y optimo exhaustivo.
   Una instancia: { n: numero de sitios, hours: [{ d, w, a: {j: aporte} }], k }.
   Los sitios se indexan 0..n-1. */
(function (root) {
  'use strict';

  function supplyOf(inst, X) {
    return inst.hours.map(function (hr) {
      var s = 0;
      for (var i = 0; i < X.length; i++) s += hr.a[X[i]] || 0;
      return s;
    });
  }

  function f(inst, X) {
    var tot = 0;
    for (var h = 0; h < inst.hours.length; h++) {
      var hr = inst.hours[h], s = 0;
      for (var i = 0; i < X.length; i++) s += hr.a[X[i]] || 0;
      tot += hr.w * Math.min(hr.d, s);
    }
    return tot;
  }

  /* Ganancia marginal de j respecto de X (Lema 1 del paso 2). */
  function gain(inst, X, j) {
    var tot = 0;
    for (var h = 0; h < inst.hours.length; h++) {
      var hr = inst.hours[h], s = 0;
      for (var i = 0; i < X.length; i++) s += hr.a[X[i]] || 0;
      tot += hr.w * Math.min(hr.a[j] || 0, Math.max(hr.d - s, 0));
    }
    return tot;
  }

  /* Un paso del voraz desde X: devuelve {gains, pick} (desempate: menor indice). */
  function greedyStep(inst, X) {
    var gains = {}, pick = -1, best = -Infinity;
    for (var j = 0; j < inst.n; j++) {
      if (X.indexOf(j) >= 0) continue;
      var g = gain(inst, X, j);
      gains[j] = g;
      if (g > best + 1e-12) { best = g; pick = j; }
    }
    return { gains: gains, pick: pick };
  }

  function greedy(inst) {
    var q = Math.min(inst.k, inst.n), X = [], steps = [];
    for (var i = 0; i < q; i++) {
      var st = greedyStep(inst, X);
      if (st.pick < 0) break;
      X = X.concat([st.pick]);
      steps.push({ pick: st.pick, gains: st.gains, value: f(inst, X) });
    }
    return { set: X, value: f(inst, X), steps: steps };
  }

  /* Optimo exhaustivo: recorre los subconjuntos de tamano <= k (n <= 16). */
  function optimal(inst) {
    var n = inst.n, H = inst.hours.length, q = Math.min(inst.k, n);
    var a = [];
    for (var j = 0; j < n; j++) {
      a.push(inst.hours.map(function (hr) { return hr.a[j] || 0; }));
    }
    var d = inst.hours.map(function (hr) { return hr.d; });
    var w = inst.hours.map(function (hr) { return hr.w; });
    var best = { value: 0, set: [] }, cur = [], visited = 0;
    function val(sup) {
      var t = 0;
      for (var h = 0; h < H; h++) t += w[h] * Math.min(d[h], sup[h]);
      return t;
    }
    function rec(start, sup) {
      visited++;
      var v = val(sup);
      if (v > best.value + 1e-12) best = { value: v, set: cur.slice() };
      if (cur.length === q) return;
      for (var j = start; j < n; j++) {
        var ns = new Array(H);
        for (var h = 0; h < H; h++) ns[h] = sup[h] + a[j][h];
        cur.push(j);
        rec(j + 1, ns);
        cur.pop();
      }
    }
    rec(0, new Array(H).fill(0));
    best.visited = visited;
    return best;
  }

  /* Cota del Teorema 1 del paso 2: 1 - (1 - 1/q)^q (con q = min{k, n}). */
  function guarantee(inst) {
    var q = Math.min(inst.k, inst.n);
    if (q <= 0) return 1;
    return 1 - Math.pow(1 - 1 / q, q);
  }

  /* Reduccion desde un grafo (paso 1): un sitio por vertice y una hora por arista,
     con aportes 0/1, d = w = 1. Se devuelve tambien K = |E|. */
  function fromGraph(n, edges, k) {
    return {
      n: n, k: k,
      hours: edges.map(function (e) {
        var a = {}; a[e[0]] = 1; a[e[1]] = 1;
        return { d: 1, w: 1, a: a };
      })
    };
  }

  /* Reconoce las instancias de la reduccion: cada hora con exactamente dos sitios,
     aportes 1, d = w = 1. */
  function isGraphForm(inst) {
    if (!inst.hours.length) return false;
    return inst.hours.every(function (hr) {
      var ks = Object.keys(hr.a).filter(function (j) { return hr.a[j] > 0; });
      return ks.length === 2 && ks.every(function (j) { return hr.a[j] === 1; }) &&
        hr.d === 1 && hr.w === 1;
    });
  }

  /* Cobertura de vertices de tamano <= k en la instancia en forma de grafo. */
  function hasVertexCover(inst) {
    var edges = inst.hours.map(function (hr) {
      return Object.keys(hr.a).filter(function (j) { return hr.a[j] > 0; }).map(Number);
    });
    var n = inst.n, q = Math.min(inst.k, n), cur = [], found = null;
    function covers() {
      return edges.every(function (e) { return cur.indexOf(e[0]) >= 0 || cur.indexOf(e[1]) >= 0; });
    }
    function rec(start) {
      if (found) return;
      if (covers()) { found = cur.slice(); return; }
      if (cur.length === q) return;
      for (var j = start; j < n; j++) { cur.push(j); rec(j + 1); cur.pop(); if (found) return; }
    }
    rec(0);
    return found;
  }

  var api = {
    f: f, gain: gain, supplyOf: supplyOf, greedyStep: greedyStep, greedy: greedy,
    optimal: optimal, guarantee: guarantee, fromGraph: fromGraph,
    isGraphForm: isGraphForm, hasVertexCover: hasVertexCover
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.CCH = api;
})(this);
