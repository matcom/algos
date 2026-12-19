#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ejercicio 8 - Implementar y medir
Dinic (capítulo 13, §8) contra push-relabel FIFO con relabel global y gap
(capítulo 14, §9 y §11) sobre tres familias:
  - las escaleras bipartitas del capítulo 13, §12;
  - el embudo del capítulo 14, §11;
  - redes en capas al azar (capítulo 13, §8).

Qué se comprueba y qué se mide:
  1. Las dos implementaciones contra el corte mínimo por fuerza bruta en
     redes chicas, y entre sí en todas las redes medidas. FIFO vigila el
     invariante h(u) <= h(v) + 1 en las redes chicas.
  2. Dinic: fases y aristas examinadas (en la BFS y en la búsqueda del flujo
     bloqueante). FIFO: empujes (saturantes y no) y subidas de altura (por
     reetiquetado, por gap y por relabel global), más las aristas recorridas.
  3. Para cada familia, seis tamaños, y el cociente de cada conteo con las
     cotas O(E sqrt V), O(V^2 E) y O(V^3). Y los tiempos (el mejor de 3).

Ejecutar:  python3 prueba_ejercicio_08.py            (un minuto, aprox.)
           python3 prueba_ejercicio_08.py --json R   (además guarda las tablas en R)
Solo usa la biblioteca estándar.
"""

import itertools
import json
import math
import random
import sys
import time
from collections import deque

sys.setrecursionlimit(100_000)


# ----------------------------------------------------------------------
# La red residual del capítulo 14, §2: la arista k y su inversa k ^ 1
# ----------------------------------------------------------------------
class Red:
    def __init__(self, n):
        self.n = n
        self.ady = [[] for _ in range(n)]
        self.dst, self.cap = [], []

    def arista(self, u, v, c):
        for a, b, x in ((u, v, c), (v, u, 0)):
            self.ady[a].append(len(self.dst))
            self.dst.append(b)
            self.cap.append(x)


def red_de(n, aristas):
    R = Red(n)
    for u, v, c in aristas:
        R.arista(u, v, c)
    return R


# ----------------------------------------------------------------------
# Dinic (capítulo 13, §8), contando fases y aristas examinadas
# ----------------------------------------------------------------------
def dinic(R, s, t):
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    c = {"fases": 0, "examinadas BFS": 0, "examinadas DFS": 0, "aumentos": 0}
    total = 0
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola = deque([s])
        while cola:
            u = cola.popleft()
            for k in ady[u]:
                c["examinadas BFS"] += 1
                if cap[k] > 0 and nivel[dst[k]] < 0:
                    nivel[dst[k]] = nivel[u] + 1
                    cola.append(dst[k])
        if nivel[t] < 0:
            return total, c
        c["fases"] += 1
        it = [0] * n

        def bloquear(u, f):
            if u == t:
                return f
            while it[u] < len(ady[u]):
                k = ady[u][it[u]]
                c["examinadas DFS"] += 1
                v = dst[k]
                if cap[k] > 0 and nivel[v] == nivel[u] + 1:
                    d = bloquear(v, min(f, cap[k]))
                    if d:
                        cap[k] -= d
                        cap[k ^ 1] += d
                        return d                     # el puntero se queda
                it[u] += 1
            return 0

        while (f := bloquear(s, math.inf)):
            total += f
            c["aumentos"] += 1


# ----------------------------------------------------------------------
# Push-relabel FIFO (capítulo 14, §9) con relabel global y gap (§11)
# ----------------------------------------------------------------------
def fifo(R, s, t, heuristicas=True, vigilar=False):
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    h, e, actual = [0] * n, [0] * n, [0] * n
    h[s] = n
    en_altura = [0] * (2 * n)          # vértices distintos de s con altura k (k < n)
    en_altura[0] = n - 1
    cola, en_cola = deque(), [False] * n
    c = {"saturantes": 0, "no saturantes": 0, "reetiquetados": 0,
         "subidas por gap": 0, "subidas por global": 0, "relabels globales": 0,
         "gaps": 0, "aristas recorridas": 0}

    def activar(v):
        if v != s and v != t and e[v] > 0 and not en_cola[v]:
            cola.append(v)
            en_cola[v] = True

    def mover(v, nueva):
        assert nueva > h[v], "una altura no puede bajar"
        if h[v] < n:
            en_altura[h[v]] -= 1
        h[v] = nueva
        if nueva < n:
            en_altura[nueva] += 1
        actual[v] = 0

    def relabel_global():               # h = distancia residual a t, o n + distancia a s
        nueva = [None] * n
        for raiz, base in ((t, 0), (s, n)):
            nueva[raiz] = base
            q = deque([raiz])
            while q:
                v = q.popleft()
                for k in ady[v]:
                    c["aristas recorridas"] += 1
                    u = dst[k]               # la arista residual es u -> v: k ^ 1
                    if cap[k ^ 1] > 0 and nueva[u] is None:
                        nueva[u] = nueva[v] + 1
                        q.append(u)
        for v in range(n):
            if v not in (s, t):
                objetivo = 2 * n - 1 if nueva[v] is None else nueva[v]
                assert objetivo >= h[v]       # el lema de la §11: nunca baja
                if objetivo > h[v]:
                    mover(v, objetivo)
                    c["subidas por global"] += 1
        c["relabels globales"] += 1

    def invariante():
        for u in range(n):
            for k in ady[u]:
                if cap[k] > 0:
                    assert h[u] <= h[dst[k]] + 1

    for k in ady[s]:                    # saturar lo que sale de s
        d = cap[k]
        cap[k] -= d
        cap[k ^ 1] += d
        e[s] -= d
        e[dst[k]] += d
        activar(dst[k])
    if heuristicas:
        relabel_global()
    desde_global = 0
    while cola:
        u = cola.popleft()
        en_cola[u] = False
        while e[u] > 0:                 # descargar u
            if actual[u] == len(ady[u]):
                viejo = h[u]
                c["aristas recorridas"] += len(ady[u])
                mover(u, 1 + min(h[dst[k]] for k in ady[u] if cap[k] > 0))
                c["reetiquetados"] += 1
                desde_global += 1
                if heuristicas and viejo < n and en_altura[viejo] == 0:   # el hueco
                    c["gaps"] += 1
                    for w in range(n):
                        if w != s and viejo < h[w] < n:
                            mover(w, n + 1)
                            c["subidas por gap"] += 1
                break                       # FIFO: al final de la cola
            k = ady[u][actual[u]]
            c["aristas recorridas"] += 1
            v = dst[k]
            if cap[k] > 0 and h[u] == h[v] + 1:
                d = min(e[u], cap[k])
                cap[k] -= d
                cap[k ^ 1] += d
                e[u] -= d
                e[v] += d
                activar(v)
                c["saturantes" if cap[k] == 0 else "no saturantes"] += 1
            else:
                actual[u] += 1
        activar(u)
        if vigilar:
            invariante()
        if heuristicas and desde_global >= n:
            relabel_global()
            desde_global = 0
    return e[t], c


# ----------------------------------------------------------------------
# Las tres familias
# ----------------------------------------------------------------------
def escalera(k):
    """Capítulo 13, §12: escaleras de tamaños 1..k, como red bipartita."""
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


def aleatoria(n, m, cmax, rng):
    return [(*rng.sample(range(n), 2), rng.randint(1, cmax)) for _ in range(m)]


def embudo(n, r):
    """Capítulo 14, §11."""
    A = [(u, v, c) for u, v, c in aleatoria(n, 4 * n, 100, r)
         if v != 0 and u != n - 1]
    A += [(0, v, 100) for v in r.sample(range(1, n - 1), n // 4)]
    A += [(u, n - 1, r.randint(1, 100)) for u in r.sample(range(1, n - 1), 5)]
    return n, A


def red_en_capas(rng, k, w, cmax, cap_st=None):
    """Capítulo 13, §8: k capas de w vértices, aristas de una capa a la siguiente
    con probabilidad 1/2. Con cap_st, las aristas de s y hacia t tienen esa
    capacidad, y el cuello de botella queda en el medio."""
    n = k * w + 2
    A = [(0, 1 + j, cap_st or rng.randint(1, cmax)) for j in range(w)]
    for c in range(k - 1):
        for i in range(w):
            for j in range(w):
                if rng.random() < 0.5:
                    A.append((1 + c * w + i, 1 + (c + 1) * w + j, rng.randint(1, cmax)))
    A += [(1 + (k - 1) * w + j, n - 1, cap_st or rng.randint(1, cmax)) for j in range(w)]
    return n, A


def corte_bruto(n, aristas, s, t):
    otros = [v for v in range(n) if v not in (s, t)]
    return min(sum(c for u, v, c in aristas if u in S and v not in S)
               for k in range(len(otros) + 1)
               for S in ({s, *X} for X in itertools.combinations(otros, k)))


FAMILIAS = {
    "escaleras": [(f"k={k}", lambda k=k: escalera(k)) for k in (4, 8, 16, 24, 32, 48)],
    "embudo": [(f"n={n}", lambda n=n: embudo(n, random.Random(1000 + n)))
               for n in (50, 100, 200, 400, 800, 1200)],
    "capas": [(f"{k}x{w}", lambda k=k, w=w: red_en_capas(random.Random(100 * k + w), k, w,
                                                        10, cap_st=100))
              for k, w in ((4, 5), (6, 8), (8, 10), (12, 14), (16, 20), (20, 28))],
    # el generador del capítulo 13 tal cual (todas las capacidades en 1..10)
    "capas del capítulo 13": [(f"{k}x{w}", lambda k=k, w=w: red_en_capas(
        random.Random(100 * k + w), k, w, 10)) for k, w in ((8, 10), (12, 14), (16, 20))],
}


def medir(construir, repeticiones=3):
    n, A = construir()
    V, E = n, len(A)
    fila = {"V": V, "E": E}
    for nombre, f in (("dinic", dinic), ("fifo", fifo)):
        mejor = math.inf
        for _ in range(repeticiones):
            R = red_de(n, A)
            t0 = time.perf_counter()
            valor, c = f(R, 0, n - 1)
            mejor = min(mejor, time.perf_counter() - t0)
        fila[nombre] = {"valor": valor, "ms": mejor * 1000, **c}
    assert fila["dinic"]["valor"] == fila["fifo"]["valor"]
    return fila


def main():
    guardar = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None

    # ------------------------------------------------------------------
    # 1) Correctitud contra la fuerza bruta (y el invariante de FIFO)
    # ------------------------------------------------------------------
    rng = random.Random(8)
    for _ in range(400):
        n = rng.randint(2, 8)
        A = aleatoria(n, rng.randint(0, 16), rng.choice([1, 3, 10]), rng)
        opt = corte_bruto(n, A, 0, n - 1)
        assert dinic(red_de(n, A), 0, n - 1)[0] == opt
        for heur in (False, True):
            assert fifo(red_de(n, A), 0, n - 1, heuristicas=heur, vigilar=True)[0] == opt
    for _ in range(200):
        n, A = red_en_capas(rng, rng.choice([2, 3]), rng.choice([2, 3]), 10)
        opt = corte_bruto(n, A, 0, n - 1)
        assert dinic(red_de(n, A), 0, n - 1)[0] == opt
        assert fifo(red_de(n, A), 0, n - 1, vigilar=True)[0] == opt

    # ------------------------------------------------------------------
    # 2) y 3) Las mediciones
    # ------------------------------------------------------------------
    resultados = {}
    for familia, tamanos in FAMILIAS.items():
        resultados[familia] = []
        for etiqueta, construir in tamanos:
            fila = medir(construir)
            fila["tamaño"] = etiqueta
            resultados[familia].append(fila)
            V, E = fila["V"], fila["E"]
            d, f = fila["dinic"], fila["fifo"]
            assert d["fases"] <= V - 1                               # corolario del Lema 3
            if familia == "escaleras":
                k = int(etiqueta[2:])
                assert d["fases"] == k < 2 * math.sqrt(V) + 1          # Hopcroft-Karp
                assert d["fases"] < math.sqrt(2 * (V - 2)) + 1         # ejercicio 5
            assert f["reetiquetados"] < 2 * V * V
            assert f["saturantes"] < 2 * V * E

    # ------------------------------------------------------------------
    # Las tablas: conteos, cocientes con las cotas y tiempos
    # ------------------------------------------------------------------
    print("ejercicio 8: todo correcto (Dinic y FIFO coinciden con el oráculo y entre sí)")
    for familia, filas in resultados.items():
        print(f"\n== {familia} ==")
        print(f"{'tamaño':>8} {'V':>5} {'E':>6} {'flujo':>6} | {'fases':>5} {'examinadas':>10}"
              f" {'/(E√V)':>7} {'/(V²E)':>9} {'ms':>7} | {'empujes':>7} {'no sat':>6}"
              f" {'subidas':>7} {'recorridas':>10} {'/(E√V)':>7} {'ops/V³':>9} {'ms':>7}")
        for fila in filas:
            V, E = fila["V"], fila["E"]
            d, f = fila["dinic"], fila["fifo"]
            ex = d["examinadas BFS"] + d["examinadas DFS"]
            emp = f["saturantes"] + f["no saturantes"]
            sub = f["reetiquetados"] + f["subidas por gap"] + f["subidas por global"]
            ops = emp + f["reetiquetados"]
            fila["resumen"] = {"examinadas": ex, "empujes": emp, "subidas": sub, "ops": ops}
            print(f"{fila['tamaño']:>8} {V:>5} {E:>6} {d['valor']:>6} | {d['fases']:>5} {ex:>10}"
                  f" {ex / (E * math.sqrt(V)):>7.2f} {ex / (V * V * E):>9.1e} {d['ms']:>7.1f} |"
                  f" {emp:>7} {f['no saturantes']:>6} {sub:>7} {f['aristas recorridas']:>10}"
                  f" {f['aristas recorridas'] / (E * math.sqrt(V)):>7.2f}"
                  f" {ops / V ** 3:>9.1e} {f['ms']:>7.1f}")
    # ------------------------------------------------------------------
    # Segundos contra conteos: la misma red diez veces
    # ------------------------------------------------------------------
    n, A = escalera(32)
    tiempos, conteos = {"dinic": [], "fifo": []}, {"dinic": set(), "fifo": set()}
    for _ in range(10):
        for nombre, f in (("dinic", dinic), ("fifo", fifo)):
            R = red_de(n, A)
            t0 = time.perf_counter()
            _, c = f(R, 0, n - 1)
            tiempos[nombre].append((time.perf_counter() - t0) * 1000)
            conteos[nombre].add(tuple(sorted(c.items())))
    assert len(conteos["dinic"]) == len(conteos["fifo"]) == 1      # conteos idénticos
    print("\nla escalera k=32, diez veces: conteos idénticos en las diez;")
    for nombre in tiempos:
        print(f"  {nombre:5s} ms: mínimo {min(tiempos[nombre]):6.1f}  máximo "
              f"{max(tiempos[nombre]):6.1f}  (máx/mín = "
              f"{max(tiempos[nombre]) / min(tiempos[nombre]):.2f})")
    d = resultados["escaleras"][-1]
    ns_d = d["dinic"]["ms"] * 1e6 / d["resumen"]["examinadas"]
    ns_f = d["fifo"]["ms"] * 1e6 / d["fifo"]["aristas recorridas"]
    print(f"  costo por arista en la escalera k=48: Dinic {ns_d:.0f} ns, FIFO {ns_f:.0f} ns")
    resultados["ruido"] = {"tiempos": tiempos, "ns_por_arista": [ns_d, ns_f]}

    if guardar:
        with open(guardar, "w") as fh:
            json.dump(resultados, fh, indent=1)


if __name__ == "__main__":
    main()
