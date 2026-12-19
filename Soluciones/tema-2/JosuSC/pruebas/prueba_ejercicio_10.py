#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ejercicio 10 - Casos de prueba
Tareas unitarias con plazos y penalizaciones en m máquinas iguales.

Qué se comprueba:
  1. (a)+(b) Para todos los subconjuntos S de instancias chicas (m = 1, 2, 3):
     factible por fuerza bruta  <=>  flujo máximo = |S| en la red de (a)
     <=>  N_t(S) <= m t para todo t.
  2. (b) El corte mínimo de la red, por fuerza bruta en redes chicas, vale
     min(|S|, min_t (|S| - N_t(S) + m t)); cuando la condición falla en t,
     el corte {s} + {tareas con plazo <= t} + {casillas con instante <= t}
     la certifica, con capacidad |S| - N_t + m t < |S|.
  3. (c) Los factibles forman un matroide (comprobador de axiomas del
     capítulo 10, §4) en 1500 instancias.
  4. (d) El goloso con el oráculo de conteo y con Hopcroft-Karp (Dinic en la
     red unitaria) eligen lo mismo, dan la penalización mínima de la fuerza
     bruta, y el horario por plazo en m máquinas deja a tiempo a todas las
     elegidas. Se miden los dos oráculos: tiempo y tamaño de la red.

Ejecutar:  python3 prueba_ejercicio_10.py   (unos segundos)
Solo usa la biblioteca estándar.
"""

import itertools
import math
import random
import sys
import time
from collections import deque

sys.setrecursionlimit(10_000)
INF = float("inf")


# ----------------------------------------------------------------------
# Fuerza bruta: repartir las tareas en instantes con cupo m
# ----------------------------------------------------------------------
def factible_bruto(S, d, m):
    S = sorted(S, key=lambda i: -d[i])
    T = max((d[i] for i in S), default=0)
    libre = [m] * (T + 1)                       # libre[tau]: casillas libres en tau

    def colocar(j):
        if j == len(S):
            return True
        for tau in range(1, d[S[j]] + 1):
            if libre[tau]:
                libre[tau] -= 1
                if colocar(j + 1):
                    return True
                libre[tau] += 1
        return False

    return colocar(0)


# ----------------------------------------------------------------------
# (b) El oráculo de conteo
# ----------------------------------------------------------------------
def factible_conteo(S, d, m):
    """N_t(S) <= m t para todo t: O(|S| + T)."""
    T = max((d[i] for i in S), default=0)
    cuenta = [0] * (T + 1)
    for i in S:
        cuenta[d[i]] += 1
    acumulado = 0
    for t in range(1, T + 1):
        acumulado += cuenta[t]
        if acumulado > m * t:
            return False
    return True


# ----------------------------------------------------------------------
# (a) La red bipartita tareas -> casillas (máquina, instante), y Dinic
# ----------------------------------------------------------------------
def red_de_casillas(S, d, m):
    """s = 0; tareas 1..|S|; casilla (mu, tau) = |S| + 1 + (tau - 1) m + mu; t al final."""
    S = list(S)
    T = max((d[i] for i in S), default=0)
    n = len(S) + m * T + 2
    t = n - 1
    casilla = lambda mu, tau: len(S) + 1 + (tau - 1) * m + mu
    A = [(0, 1 + j, 1) for j in range(len(S))]
    for j, i in enumerate(S):
        for tau in range(1, d[i] + 1):
            for mu in range(m):
                A.append((1 + j, casilla(mu, tau), 1))
    A += [(casilla(mu, tau), t, 1) for tau in range(1, T + 1) for mu in range(m)]
    return n, A


def dinic(n, aristas, s, t):
    """El Dinic del capítulo 13, §8. Sobre esta red unitaria es Hopcroft-Karp."""
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v, c in aristas:
        ady[u].append(len(hacia)); hacia.append(v); cap.append(c)
        ady[v].append(len(hacia)); hacia.append(u); cap.append(0)
    total = 0
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola = deque([s])
        while cola:
            u = cola.popleft()
            for e in ady[u]:
                if cap[e] > 0 and nivel[hacia[e]] < 0:
                    nivel[hacia[e]] = nivel[u] + 1
                    cola.append(hacia[e])
        if nivel[t] < 0:
            return total
        it = [0] * n

        def empujar(u, x):
            if u == t:
                return x
            while it[u] < len(ady[u]):
                e = ady[u][it[u]]
                v = hacia[e]
                if cap[e] > 0 and nivel[v] == nivel[u] + 1:
                    y = empujar(v, min(x, cap[e]))
                    if y > 0:
                        cap[e] -= y
                        cap[e ^ 1] += y
                        return y
                it[u] += 1
            return 0

        while (y := empujar(s, INF)) > 0:
            total += y


def factible_hk(S, d, m):
    n, A = red_de_casillas(S, d, m)
    return dinic(n, A, 0, n - 1) == len(S)


def corte_bruto(n, aristas, s, t):
    otros = [v for v in range(n) if v not in (s, t)]
    return min(sum(c for u, v, c in aristas if u in X and v not in X)
               for k in range(len(otros) + 1)
               for X in ({s, *Y} for Y in itertools.combinations(otros, k)))


# ----------------------------------------------------------------------
# (c) y (d)
# ----------------------------------------------------------------------
def familia(n, d, m):
    return {frozenset(C) for r in range(n + 1)
            for C in itertools.combinations(range(n), r) if factible_conteo(C, d, m)}


def es_matroide(I):
    if frozenset() not in I:
        return False
    if any(A - {x} not in I for A in I for x in A):
        return False
    return all(any(A | {e} in I for e in B - A)
               for A in I for B in I if len(A) < len(B))


def tareas(d, w, m, oraculo):
    """El goloso del capítulo 10, §1 con plazos topados en techo(n/m), y el horario."""
    n = len(d)
    tope = -(-n // m)
    d = [min(di, tope) for di in d]
    elegidas = []
    for x in sorted(range(n), key=lambda i: -w[i]):
        if oraculo(elegidas + [x], d, m):
            elegidas.append(x)
    # horario: por plazo, la j-ésima (desde 0) va a la máquina j mod m en el instante j//m + 1
    horario = {}
    for j, i in enumerate(sorted(elegidas, key=lambda i: d[i])):
        horario[i] = (j % m, j // m + 1)
    tarde = [i for i in range(n) if i not in horario]
    return elegidas, horario, tarde


def penalizacion_minima_bruta(d, w, m):
    n = len(d)
    mejor = math.inf
    for r in range(n + 1):
        for S in itertools.combinations(range(n), r):
            if factible_bruto(S, d, m):
                mejor = min(mejor, sum(w) - sum(w[i] for i in S))
    return mejor


def main():
    rng = random.Random(10)

    # ------------------------------------------------------------------
    # 1) (a) + (b): tres oráculos iguales en todos los subconjuntos
    # ------------------------------------------------------------------
    subconjuntos = 0
    for _ in range(300):
        n = rng.randint(1, 6)
        m = rng.randint(1, 3)
        d = [rng.randint(1, 4) for _ in range(n)]
        for r in range(n + 1):
            for S in itertools.combinations(range(n), r):
                b = factible_bruto(S, d, m)
                assert b == factible_conteo(S, d, m) == factible_hk(S, d, m)
                subconjuntos += 1

    # ------------------------------------------------------------------
    # 2) (b) El corte mínimo y el corte que certifica la infactibilidad
    # ------------------------------------------------------------------
    cortes = 0
    for _ in range(150):
        m = rng.randint(1, 2)
        k = rng.randint(1, 4)
        d = [rng.randint(1, 3) for _ in range(k)]
        S = list(range(k))
        nred, A = red_de_casillas(S, d, m)
        if nred > 13:
            continue
        T = max(d)
        N = lambda t: sum(1 for i in S if d[i] <= t)
        formula = min([len(S)] + [len(S) - N(t) + m * t for t in range(1, T + 1)])
        assert corte_bruto(nred, A, 0, nred - 1) == formula == dinic(nred, A, 0, nred - 1)
        for t in range(1, T + 1):
            if N(t) > m * t:                         # la condición falla en t
                X = {0} | {1 + j for j, i in enumerate(S) if d[i] <= t}
                X |= {len(S) + 1 + (tau - 1) * m + mu for tau in range(1, t + 1)
                      for mu in range(m)}
                capacidad = sum(c for u, v, c in A if u in X and v not in X)
                assert capacidad == len(S) - N(t) + m * t < len(S)
        cortes += 1

    # ------------------------------------------------------------------
    # 3) (c) Matroide
    # ------------------------------------------------------------------
    for _ in range(1500):
        n = rng.randint(1, 6)
        m = rng.randint(1, 3)
        d = [rng.randint(1, 4) for _ in range(n)]
        assert es_matroide(familia(n, d, m))

    # ------------------------------------------------------------------
    # 4) (d) El goloso con los dos oráculos, contra la fuerza bruta
    # ------------------------------------------------------------------
    for _ in range(400):
        n = rng.randint(1, 7)
        m = rng.randint(1, 3)
        d = [rng.randint(1, n) for _ in range(n)]
        w = [rng.randint(0, 50) for _ in range(n)]
        E1, H1, tarde1 = tareas(d, w, m, factible_conteo)
        E2, _, _ = tareas(d, w, m, factible_hk)
        assert E1 == E2
        assert sum(w[i] for i in tarde1) == penalizacion_minima_bruta(d, w, m)
        ocupadas = set(H1.values())
        assert len(ocupadas) == len(H1)                       # una tarea por casilla
        assert all(tau <= d[i] for i, (mu, tau) in H1.items())   # todas a tiempo
    # la colocación "último instante libre que no pase el plazo" (cupo m por
    # instante, como en el ejercicio 11 del capítulo 10) acepta las mismas tareas
    for _ in range(5000):
        n = rng.randint(1, 12)
        m = rng.randint(1, 4)
        d = [rng.randint(1, n) for _ in range(n)]
        w = [rng.randint(0, 50) for _ in range(n)]
        tope = -(-n // m)
        libre, aceptadas = [m] * (tope + 1), []
        for x in sorted(range(n), key=lambda i: -w[i]):
            tau = min(d[x], tope)
            while tau >= 1 and libre[tau] == 0:
                tau -= 1
            if tau >= 1:
                libre[tau] -= 1
                aceptadas.append(x)
        assert sorted(aceptadas) == sorted(tareas(d, w, m, factible_conteo)[0])
    # el ejemplo del capítulo 10, §8 con 1 y con 2 máquinas
    d8, w8 = [4, 2, 2, 1, 3, 2], [90, 70, 50, 40, 30, 20]
    E8, _, tarde8 = tareas(d8, w8, 1, factible_conteo)
    assert sum(w8[i] for i in tarde8) == 60
    E8b, H8b, tarde8b = tareas(d8, w8, 2, factible_conteo)
    assert tarde8b == [] and penalizacion_minima_bruta(d8, w8, 2) == 0

    # ------------------------------------------------------------------
    # 5) Los dos oráculos medidos
    # ------------------------------------------------------------------
    filas = []
    for n in (20, 40, 80, 160):
        m = 3
        r = random.Random(n)
        d = [r.randint(1, -(-n // m)) for _ in range(n)]
        w = [r.randint(1, 100) for _ in range(n)]
        tiempos = {}
        for nombre, oraculo in (("conteo", factible_conteo), ("Hopcroft-Karp", factible_hk)):
            t0 = time.perf_counter()
            elegidas, _, _ = tareas(d, w, m, oraculo)
            tiempos[nombre] = (time.perf_counter() - t0) * 1000
        nred, A = red_de_casillas(elegidas, [min(x, -(-n // m)) for x in d], m)
        filas.append((n, m, len(elegidas), nred, len(A), tiempos["conteo"],
                      tiempos["Hopcroft-Karp"]))

    print("ejercicio 10: todo correcto")
    print(f"  (a)+(b) fuerza bruta = Hopcroft-Karp = conteo en {subconjuntos} subconjuntos")
    print(f"  (b) corte mínimo = min(|S|, min_t |S| - N_t + m t) y el corte certificado,"
          f" en {cortes} redes")
    print("  (c) matroide en 1500 instancias")
    print("  (d) goloso: los dos oráculos eligen lo mismo; penalización = fuerza bruta"
          " en 400 instancias")
    print("      'último instante libre' acepta lo mismo que el goloso en 5000 instancias")
    print("      capítulo 10, §8 con m = 1: paga 60;  con m = 2: paga 0")
    print(f"      {'n':>4} {'m':>2} {'elegidas':>8} {'V red':>6} {'E red':>7}"
          f" {'conteo ms':>10} {'HK ms':>9} {'HK/conteo':>9}")
    for n, m, k, V, E, tc, th in filas:
        print(f"      {n:>4} {m:>2} {k:>8} {V:>6} {E:>7} {tc:>10.2f} {th:>9.1f} {th / tc:>9.0f}")


if __name__ == "__main__":
    main()
