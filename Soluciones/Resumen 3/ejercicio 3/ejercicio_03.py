"""
Ejercicio 3 del Resumen de la Parte III: conjunto independiente como complemento de un
vertex cover de emparejamiento.

    independiente_por_cubrimiento(G):  C = cubrimiento_emparejamiento(G);  devolver V - C

Reutiliza, sin tocarlas, las funciones del libro que ya trae `ejercicio_01.py`
(cubrimiento_emparejamiento y es_cubrimiento del cap. 21, §3; es_independiente del lema 5
del cap. 16).  Lo nuevo, marcado «NUESTRO», son las herramientas para probar las
afirmaciones del ejercicio:

  * alfa, tau ............... óptimos exactos por programación dinámica sobre máscaras;
  * emparejamiento_maximo ... el mayor emparejamiento (peor orden del algoritmo);
  * emparejamientos_maximales  TODOS los emparejamientos maximales: son exactamente las
                              salidas posibles de `cubrimiento_emparejamiento` al variar
                              el orden de las aristas (se prueba en los tests);
  * las familias de grafos de (b) y (c), y el complemento del cap. 16, §9.

Solo biblioteca estándar. Los cocientes van en Fraction.
"""
import itertools
import random
from fractions import Fraction
from functools import lru_cache

from ejercicio_01 import (cubrimiento_emparejamiento, cubrimiento_optimo, es_cubrimiento,
                          es_independiente)


# --------------------------------------------------------------------------------
# El algoritmo del enunciado
# --------------------------------------------------------------------------------
def independiente_por_cubrimiento(n, aristas):
    """V = {0..n-1}. Devuelve (S, C, M): la salida S = V - C, el cubrimiento C y el
    emparejamiento M que el algoritmo del cap. 21 construyó."""
    C, M = cubrimiento_emparejamiento(aristas)
    return set(range(n)) - C, C, M


# --------------------------------------------------------------------------------
# NUESTRO: óptimos exactos y utilidades
# --------------------------------------------------------------------------------
def _adyacencia(n, aristas):
    adj = [0] * n
    for u, v in aristas:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def alfa(n, aristas):
    """Tamaño de un conjunto independiente máximo (DP sobre máscaras, O(2^n))."""
    adj = _adyacencia(n, aristas)
    indep = [False] * (1 << n)
    indep[0] = True
    mejor = 0
    for mask in range(1, 1 << n):
        bajo = (mask & -mask).bit_length() - 1
        resto = mask & (mask - 1)
        if indep[resto] and not (adj[bajo] & resto):
            indep[mask] = True
            c = bin(mask).count("1")
            if c > mejor:
                mejor = c
    return mejor


def tau(n, aristas):
    """Tamaño de un vertex cover mínimo, por el lema 5: tau = n - alfa.
    (test_d_lema5_* lo compara con la fuerza bruta de cubrimiento_optimo)."""
    return n - alfa(n, aristas)


def emparejamiento_maximo(n, aristas):
    """nu(G): tamaño del mayor emparejamiento (recursión sobre el menor vértice libre)."""
    adj = _adyacencia(n, aristas)

    @lru_cache(maxsize=None)
    def f(libres):
        if libres == 0:
            return 0
        v = (libres & -libres).bit_length() - 1
        resto = libres & ~(1 << v)
        mejor = f(resto)                       # v queda sin emparejar
        vecinos = adj[v] & resto
        while vecinos:
            u = (vecinos & -vecinos).bit_length() - 1
            mejor = max(mejor, 1 + f(resto & ~(1 << u)))
            vecinos &= vecinos - 1
        return mejor

    return f((1 << n) - 1)


def emparejamientos_maximales(aristas):
    """Todos los emparejamientos maximales de G, como conjuntos de aristas."""
    vistos, res = set(), set()

    def rec(M, usados):
        if M in vistos:
            return
        vistos.add(M)
        libres = [e for e in aristas if e[0] not in usados and e[1] not in usados]
        if not libres:
            res.add(M)
            return
        for e in libres:
            rec(M | {e}, usados | set(e))

    rec(frozenset(), frozenset())
    return res


def orden_que_produce(M, aristas):
    """Un orden de las aristas con el que el algoritmo devuelve exactamente M: las
    aristas de M primero (son disjuntas, todas descubiertas) y luego el resto (todas ya
    tocadas porque M es maximal)."""
    return [e for e in aristas if e in M] + [e for e in aristas if e not in M]


def todos_los_grafos(n):
    """Todos los grafos simples etiquetados sobre {0..n-1}, como lista de aristas."""
    pares = list(itertools.combinations(range(n), 2))
    for r in range(len(pares) + 1):
        for E in itertools.combinations(pares, r):
            yield list(E)


def grafo_al_azar(n, p, rng):               # la del cap. 21, §3
    aristas = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]
    rng.shuffle(aristas)
    return aristas


def garantia_a_posteriori(n, M):
    """Cota inferior de |S|/alfa que el algoritmo puede CERTIFICAR mirando solo su propio
    emparejamiento: |S| = n - 2|M| y alfa <= n - |M| (lema 1 + lema 5)."""
    m = len(M)
    return Fraction(n - 2 * m, n - m) if n - m > 0 else Fraction(1)


def razon_exacta(n, S, aristas):
    return Fraction(len(S), alfa(n, aristas))


# --------------------------------------------------------------------------------
# NUESTRO: las familias de grafos
# --------------------------------------------------------------------------------
def perfecto(n):
    """(b), versión mínima: n/2 aristas disjuntas, n par."""
    assert n % 2 == 0 and n >= 2
    return n, [(2 * i, 2 * i + 1) for i in range(n // 2)]


def bipartito_completo(m):
    """(b), versión robusta: K_{m,m}, lados {0..m-1} y {m..2m-1}. n = 2m."""
    return 2 * m, [(i, m + j) for i in range(m) for j in range(m)]


def bipartito_mas_aislado(m):
    """K_{m,m} más un vértice aislado w = 2m. n = 2m + 1."""
    n, E = bipartito_completo(m)
    return n + 1, E


def camino(n):
    return n, [(i, i + 1) for i in range(n - 1)]


def p3_disjuntos(t):
    """(c), ajustada: t copias de P3 a-b-c con vértices (3i, 3i+1, 3i+2), centro 3i+1."""
    return 3 * t, [e for i in range(t) for e in ((3 * i, 3 * i + 1), (3 * i + 1, 3 * i + 2))]


def mezcla(a, b, i):
    """a copias de P3, b copias de K2 y i vértices aislados: n = 3a + 2b + i."""
    E, base = [], 0
    for _ in range(a):
        E += [(base, base + 1), (base + 1, base + 2)]
        base += 3
    for _ in range(b):
        E.append((base, base + 1))
        base += 2
    return base + i, E


def complemento(n, aristas):
    """El grafo complemento del cap. 16, §9 (clique <-> conjunto independiente)."""
    pre = {frozenset(e) for e in aristas}
    return n, [(u, v) for u in range(n) for v in range(u + 1, n) if frozenset((u, v)) not in pre]


def clique_maximo(n, aristas):
    pre = {frozenset(e) for e in aristas}
    for k in range(n, -1, -1):
        for S in itertools.combinations(range(n), k):
            if all(frozenset(p) in pre for p in itertools.combinations(S, 2)):
                return k


if __name__ == "__main__":
    print("(b) perfecto(6):", independiente_por_cubrimiento(*perfecto(6))[0], "alfa =", alfa(*perfecto(6)))
    print("(c) 3 copias de P3: |S| =", len(independiente_por_cubrimiento(*p3_disjuntos(3))[0]),
          "alfa =", alfa(*p3_disjuntos(3)))
