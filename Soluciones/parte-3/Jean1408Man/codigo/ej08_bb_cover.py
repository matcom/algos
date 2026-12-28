"""Ejercicio 8: branch and bound para vertex cover mínimo con dos cotas inferiores.

* cota "trivial": 1 si queda alguna arista (línea base);
* cota "emparejamiento": tamaño de un emparejamiento maximal de las aristas que quedan
  (capítulo 21, lema 1);
* cota "lp": techo del óptimo de la relajación lineal de las aristas que quedan
  (capítulo 22, §11), con `simplex` y `relajacion` copiados del capítulo.

Ramifica en la primera arista como `cover_k` (capítulo 20): o entra u, o entra v.
Escribe figuras/ej08_datos.json.

Uso:  python3 ej08_bb_cover.py
"""
import itertools
import json
import math
import os
import random
import time
from fractions import Fraction

from figuras_svg import CARPETA


# ---------------------------------------------------------------- capítulo 22, §11
def simplex(A, b, c):
    """max c·z con A z <= b, z >= 0 y b >= 0, en fracciones exactas (regla de Bland)."""
    m, n = len(A), len(c)
    T = [[Fraction(x) for x in A[i]] + [Fraction(int(i == k)) for k in range(m)]
         + [Fraction(b[i])] for i in range(m)]
    obj = [Fraction(-x) for x in c] + [Fraction(0)] * (m + 1)
    base = list(range(n, n + m))
    while (e := next((j for j in range(n + m) if obj[j] < 0), None)) is not None:
        r = min((i for i in range(m) if T[i][e] > 0),
                key=lambda i: (T[i][-1] / T[i][e], base[i]))
        T[r] = [x / T[r][e] for x in T[r]]
        for i in range(m):
            if i != r and T[i][e] != 0:
                T[i] = [a - T[i][e] * b for a, b in zip(T[i], T[r])]
        obj = [a - obj[e] * b for a, b in zip(obj, T[r])]
        base[r] = e
    z = [Fraction(0)] * n
    for i, v in enumerate(base):
        if v < n:
            z[v] = T[i][-1]
    return obj[-1], z


def relajacion(n, aristas, w):
    A = ([[int(k in a) for k in range(n)] for a in aristas]
         + [[int(k == v) for k in range(n)] for v in range(n)])
    valor, z = simplex(A, [1] * (len(aristas) + n), w)
    return sum(w) - valor, [1 - zi for zi in z]


# ---------------------------------------------------------------- las cotas
def cota_emparejamiento(aristas):
    """Tamaño de un emparejamiento maximal (voraz sobre la lista)."""
    usados, m = set(), 0
    for u, v in aristas:
        if u not in usados and v not in usados:
            usados |= {u, v}
            m += 1
    return m


def valor_lp(aristas):
    """Óptimo de la relajación lineal del grafo de estas aristas (fracción exacta)."""
    vs = sorted({x for a in aristas for x in a})
    idx = {v: i for i, v in enumerate(vs)}
    re = [(idx[u], idx[v]) for u, v in aristas]
    return relajacion(len(vs), re, [1] * len(vs))[0]


def cota_lp(aristas):
    return math.ceil(valor_lp(aristas))


COTAS = {"trivial": lambda ar: 1 if ar else 0,
         "emparejamiento": cota_emparejamiento,
         "lp": cota_lp}


# ---------------------------------------------------------------- el algoritmo
def cubrimiento_voraz(aristas):
    C = set()
    for u, v in aristas:
        if u not in C and v not in C:
            C |= {u, v}
    return C


def vertex_cover_bb(n, aristas, cota="emparejamiento", limite=None):
    """Devuelve (tamaño óptimo, un cubrimiento óptimo, nodos, llamadas a la cota).
    Si se supera `limite` nodos, devuelve (None, None, nodos, llamadas)."""
    f = COTAS[cota]
    mejor_set = cubrimiento_voraz(aristas)         # una solución factible de partida
    mejor = len(mejor_set)
    nodos = llamadas = 0

    class Limite(Exception):
        pass

    def rama(ar, elegidos):
        nonlocal mejor, mejor_set, nodos, llamadas
        nodos += 1
        if limite is not None and nodos > limite:
            raise Limite
        if not ar:
            if len(elegidos) < mejor:
                mejor, mejor_set = len(elegidos), set(elegidos)
            return
        llamadas += 1
        if len(elegidos) + f(ar) >= mejor:          # no puede mejorar lo mejor visto
            return
        u, v = ar[0]
        for x in (u, v):
            resto = [(a, b) for a, b in ar if a != x and b != x]
            elegidos.append(x)
            rama(resto, elegidos)
            elegidos.pop()

    try:
        rama(list(aristas), [])
    except Limite:
        return None, None, nodos, llamadas
    return mejor, mejor_set, nodos, llamadas


# ---------------------------------------------------------------- utilidades
def es_cubrimiento(C, aristas):
    return all(u in C or v in C for u, v in aristas)


def optimo_bruto(n, aristas):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if es_cubrimiento(set(S), aristas):
                return k


def grafo_al_azar(n, p, rng):
    ar = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]
    rng.shuffle(ar)
    return ar


def emparejamientos(aristas):
    """Todos los emparejamientos (como listas de aristas), incluido el vacío."""
    def rec(i, usados, M):
        if i == len(aristas):
            yield list(M)
            return
        yield from rec(i + 1, usados, M)
        u, v = aristas[i]
        if u not in usados and v not in usados:
            M.append(aristas[i])
            yield from rec(i + 1, usados | {u, v}, M)
            M.pop()
    yield from rec(0, frozenset(), [])


def medir(n, grado, reps, rng, con_lp, limite=3_000_000):
    """Promedios sobre `reps` grafos: nodos y segundos por variante."""
    p = min(1.0, grado / (n - 1))
    acum = {c: [0, 0.0, 0] for c in COTAS}          # nodos, tiempo, grafos que pasaron el límite
    for _ in range(reps):
        ar = grafo_al_azar(n, p, rng)
        opt = None
        for c in COTAS:
            if c == "lp" and not con_lp:
                continue
            t0 = time.perf_counter()
            tam, _, nodos, _ = vertex_cover_bb(n, ar, c, limite)
            dt = time.perf_counter() - t0
            if tam is None:
                acum[c][2] += 1
            else:
                assert opt is None or opt == tam      # las variantes coinciden entre sí
                opt = tam
            acum[c][0] += nodos
            acum[c][1] += dt
    return {c: (v[0] / reps, v[1] / reps, v[2]) for c, v in acum.items()
            if c != "lp" or con_lp}


if __name__ == "__main__":
    rng = random.Random(8)

    # (a) las dos cotas son válidas en todos los nodos del árbol completo, y LP >= |M|
    nodos_vistos = estrictas = 0

    def visita(sub):
        global nodos_vistos, estrictas
        if not sub:
            return
        nodos_vistos += 1
        vs = sorted({x for a in sub for x in a})
        idx = {v: i for i, v in enumerate(vs)}
        tau = optimo_bruto(len(vs), [(idx[u], idx[v]) for u, v in sub])
        lp = valor_lp(sub)
        m = cota_emparejamiento(sub)
        assert m <= lp <= tau and m <= math.ceil(lp) <= tau
        estrictas += math.ceil(lp) > m
        for M in emparejamientos(sub):
            assert len(M) <= lp
        u, v = sub[0]
        for x in (u, v):
            visita([(a, b) for a, b in sub if a != x and b != x])

    for _ in range(150):
        n = rng.randint(3, 8)
        ar = grafo_al_azar(n, rng.choice((0.3, 0.5)), rng)
        visita(ar)
    print(f"(a) {nodos_vistos} nodos de 150 grafos: |M| <= LP <= tau, ceil(LP) <= tau, y LP >= |M| "
          f"para todos los emparejamientos; ceil(LP) > |M| en {estrictas} nodos")

    # (b) exactitud contra la fuerza bruta
    for _ in range(300):
        n = rng.randint(1, 11)
        ar = grafo_al_azar(n, rng.choice((0.2, 0.4, 0.7)), rng)
        opt = optimo_bruto(n, ar)
        for cota in COTAS:
            tam, S, *_ = vertex_cover_bb(n, ar, cota)
            assert tam == opt and len(S) == opt and es_cubrimiento(S, ar)
    print("(b) 300 grafos de hasta 11 vértices: las tres variantes devuelven el óptimo y un cubrimiento")

    # (c) costo por llamada de cada cota sobre el grafo completo
    print("\n(c) costo de calcular cada cota una vez, sobre el grafo completo (microsegundos)")
    print("      n   grado   aristas   emparejamiento        lp   lp / emparejamiento")
    costos = []
    for n, g in ((10, 3), (20, 3), (30, 3), (20, 6)):
        ar = grafo_al_azar(n, g / (n - 1), rng)
        t0 = time.perf_counter()
        for _ in range(200):
            cota_emparejamiento(ar)
        te = (time.perf_counter() - t0) / 200
        t0 = time.perf_counter()
        for _ in range(5):
            cota_lp(ar)
        tl = (time.perf_counter() - t0) / 5
        costos.append((n, g, len(ar), te, tl))
        print(f"    {n:>3} {g:>7} {len(ar):>9} {te * 1e6:>16.1f} {tl * 1e6:>10.0f} {tl / te:>14.0f}")

    # (c) nodos y tiempo, 10 grafos por celda
    resultados = []
    for grado, tamanos, tope_lp in ((3, (10, 14, 18, 22, 26, 30), 30), (6, (10, 14, 18, 22, 26, 30), 22)):
        print(f"\n    grado medio {grado}, promedio de 10 grafos  (nodos / segundos)")
        print("      n   trivial                emparejamiento        lp")
        for n in tamanos:
            r = medir(n, grado, 10, rng, n <= tope_lp)
            resultados.append(dict(n=n, grado=grado, **{c: v for c, v in r.items()}))
            fila = "  ".join(f"{r[c][0]:>9.0f} /{r[c][1]:>7.3f}" if c in r else f"{'—':>18}"
                             for c in COTAS)
            pasan = [c for c in r if r[c][2]]
            print(f"    {n:>3}   {fila}" + (f"   (sobrepasaron el límite: {pasan})" if pasan else ""))
    json.dump(dict(costos=costos, resultados=resultados),
              open(os.path.join(CARPETA, "ej08_datos.json"), "w"))
