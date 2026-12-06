"""Ejercicio 8 — Dinic contra push-relabel FIFO, medidos con conteos

Código extraído de ejercicio-08.md, en el mismo orden en que aparece allí.
Ejecutar con:  python ejercicio-08.py
La salida esperada es la de la sección "Salida" de ejercicio-08.md.
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")   # para que la consola de Windows imprima δ, ≤, ⌈⌉...

# ----------------------------------------------------------------------
# Del md, sección: 2. Las implementaciones
# ----------------------------------------------------------------------

import math, random, sys, time
from collections import deque
sys.setrecursionlimit(10_000)          # la búsqueda de Dinic baja un nivel por llamada

class Red:
    def __init__(self, n, aristas):
        self.n, self.ady, self.dst, self.cap = n, [[] for _ in range(n)], [], []
        for u, v, c in aristas:
            for a, b, x in ((u, v, c), (v, u, 0)):
                self.ady[a].append(len(self.dst)); self.dst.append(b); self.cap.append(x)

def dinic(R, s, t):
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    cuenta = {"fases": 0, "examinadas": 0}
    total = 0
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola = deque([s])
        while cola:
            u = cola.popleft()
            for k in ady[u]:
                cuenta["examinadas"] += 1
                if cap[k] > 0 and nivel[dst[k]] < 0:
                    nivel[dst[k]] = nivel[u] + 1
                    cola.append(dst[k])
        if nivel[t] < 0:
            return total, cuenta
        cuenta["fases"] += 1
        actual = [0] * n
        def bloquear(u, f):
            if u == t:
                return f
            while actual[u] < len(ady[u]):
                k = ady[u][actual[u]]
                cuenta["examinadas"] += 1
                v = dst[k]
                if cap[k] > 0 and nivel[v] == nivel[u] + 1:
                    d = bloquear(v, min(f, cap[k]))
                    if d:
                        cap[k] -= d; cap[k ^ 1] += d
                        return d
                actual[u] += 1
            return 0
        while (f := bloquear(s, math.inf)):
            total += f

def fifo(R, s, t, global_cada=1, gap=True):
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    h, e, actual = [0] * n, [0] * n, [0] * n
    h[s] = n
    en_altura = [0] * (2 * n)                 # vértices distintos de s con altura k < n
    en_cola, cola = [False] * n, deque()
    cuenta = {"saturantes": 0, "no saturantes": 0, "subidas": 0, "globales": 0, "por gap": 0}

    def activar(v):
        if v != s and v != t and e[v] > 0 and not en_cola[v]:
            en_cola[v] = True
            cola.append(v)

    def empujar(u, k, d):
        cap[k] -= d; cap[k ^ 1] += d
        e[u] -= d; e[dst[k]] += d
        activar(dst[k])

    def mover(v, nueva):
        if h[v] < n: en_altura[h[v]] -= 1
        h[v] = nueva
        if nueva < n: en_altura[nueva] += 1
        actual[v] = 0

    def relabel_global():
        nueva = [None] * n
        for raiz, base in ((t, 0), (s, n)):
            nueva[raiz] = base
            q = deque([raiz])
            while q:
                v = q.popleft()
                for k in ady[v]:
                    u = dst[k]                # la arista residual es u -> v: k ^ 1
                    if cap[k ^ 1] > 0 and nueva[u] is None:
                        nueva[u] = nueva[v] + 1
                        q.append(u)
        for v in range(n):
            if v not in (s, t) and (nueva[v] or 2 * n - 1) > h[v]:
                mover(v, nueva[v] or 2 * n - 1)
        cuenta["globales"] += 1

    en_altura[0] = n - 1
    for k in ady[s]:
        if cap[k] > 0:
            e[s] += cap[k]
            empujar(s, k, cap[k])
    if global_cada:
        relabel_global()
    desde_global = 0
    while cola:
        u = cola.popleft()
        en_cola[u] = False
        while e[u] > 0:                        # descargar u
            if actual[u] == len(ady[u]):
                viejo = h[u]
                mover(u, 1 + min(h[dst[k]] for k in ady[u] if cap[k] > 0))
                cuenta["subidas"] += 1
                desde_global += 1
                if gap and viejo < n and en_altura[viejo] == 0:
                    for w in range(n):
                        if w != s and viejo < h[w] < n:
                            mover(w, n + 1)
                            cuenta["por gap"] += 1
                activar(u)                     # vuelve al final de la cola
                break
            k = ady[u][actual[u]]
            if cap[k] > 0 and h[u] == h[dst[k]] + 1:
                empujar(u, k, min(e[u], cap[k]))
                cuenta["saturantes" if cap[k] == 0 else "no saturantes"] += 1
            else:
                actual[u] += 1
        if global_cada and desde_global >= global_cada * n:
            relabel_global()
            desde_global = 0
    return e[t], cuenta

# ----------------------------------------------------------------------
# Del md, sección: 3. Las tres familias
# ----------------------------------------------------------------------

def escalera(k):
    aristas_xy, orden_s, base = [], [], 0
    for m in range(1, k + 1):
        xs = list(range(base, base + m))
        orden_s += xs[1:] + xs[:1]
        for i in range(m):
            if i > 0:
                aristas_xy.append((base + i, base + i - 1))
            aristas_xy.append((base + i, base + i))
        base += m
    L = R = base
    n = L + R + 2
    A = [(0, 1 + x, 1) for x in orden_s]
    A += [(1 + x, 1 + L + y, 1) for x, y in aristas_xy]
    A += [(1 + L + y, n - 1, 1) for y in range(R)]
    return n, A

def embudo(n, r):
    A = [(*r.sample(range(n), 2), r.randint(1, 100)) for _ in range(4 * n)]
    A = [(u, v, c) for u, v, c in A if v != 0 and u != n - 1]
    A += [(0, v, 100) for v in r.sample(range(1, n - 1), n // 4)]
    A += [(u, n - 1, r.randint(1, 100)) for u in r.sample(range(1, n - 1), 5)]
    return n, A

def capas(k, w, r):
    n = k * w + 2
    A = [(0, 1 + j, 10 * w) for j in range(w)]                   # s y t no son el cuello
    for c in range(k - 1):
        for i in range(w):
            for j in range(w):
                if r.random() < 0.5:
                    A.append((1 + c * w + i, 1 + (c + 1) * w + j, r.randint(1, 10)))
    A += [(1 + (k - 1) * w + j, n - 1, 10 * w) for j in range(w)]
    return n, A

# ----------------------------------------------------------------------
# Del md, sección: 4. Casos de prueba
# ----------------------------------------------------------------------

def corte_bruto(n, A, s, t):
    mejor = math.inf
    for m in range(1 << n):
        if m >> s & 1 and not m >> t & 1:
            mejor = min(mejor, sum(c for u, v, c in A if m >> u & 1 and not m >> v & 1))
    return mejor

r = random.Random(14)
for _ in range(400):
    n = r.randint(2, 8)
    A = [(*r.sample(range(n), 2), r.randint(1, 10)) for _ in range(r.randint(0, 16))]
    opt = corte_bruto(n, A, 0, n - 1)
    assert dinic(Red(n, A), 0, n - 1)[0] == opt
    assert fifo(Red(n, A), 0, n - 1)[0] == opt
    assert fifo(Red(n, A), 0, n - 1, global_cada=None, gap=False)[0] == opt
print("Dinic y FIFO (con y sin heurísticas) == corte mínimo en 400 redes chicas")

def medir(f, n, A):
    mejor = math.inf
    for _ in range(3):
        R = Red(n, A)
        t0 = time.perf_counter()
        valor, c = f(R, 0, n - 1)
        mejor = min(mejor, time.perf_counter() - t0)
    return valor, c, mejor

familias = {
    "escaleras": [escalera(k) for k in (5, 10, 15, 20, 25)],
    "embudo": [embudo(n, random.Random(n)) for n in (100, 200, 400, 800, 1600)],
    "capas": [capas(k, w, random.Random(k * w)) for k, w in ((5, 8), (10, 8), (10, 16), (20, 16), (20, 32))],
}
for nombre, redes in familias.items():
    print(f"\n{nombre}")
    print(f"{'V':>5} {'E':>6} | {'fases':>5} {'2√V+1':>6} {'examin.':>8} {'/(E√V)':>7} {'/(V²E)':>8} {'tiempo':>8}"
          f" | {'empujes':>8} {'subidas':>8} {'glob.':>5} {'ops/V³':>8} {'ops/V':>6} {'tiempo':>8}")
    for n, A in redes:
        E = len(A)
        vd, cd, td = medir(dinic, n, A)
        vf, cf, tf = medir(fifo, n, A)
        assert vd == vf
        emp = cf["saturantes"] + cf["no saturantes"]
        ops = emp + cf["subidas"]
        print(f"{n:5} {E:6} | {cd['fases']:5} {2 * math.sqrt(n) + 1:6.1f} {cd['examinadas']:8}"
              f" {cd['examinadas'] / (E * math.sqrt(n)):7.2f} {cd['examinadas'] / (n * n * E):8.1e} {td:7.3f}s"
              f" | {emp:8} {cf['subidas']:8} {cf['globales']:5} {ops / n ** 3:8.1e} {ops / n:6.1f} {tf:7.3f}s")
