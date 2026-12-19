#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ejercicio 6 - Casos de prueba
Tareas con duraciones y plazos: ¿siguen formando un matroide?

Qué se comprueba:
  1. (a) El oráculo "ordenar por plazo (EDF) y mirar que nadie llegue tarde"
     coincide con la fuerza bruta sobre todos los órdenes, y con la
     condición de carga  sum_{i en S, d_i <= tau} t_i <= tau  para todo tau
     (la generalización del Lema 3 del capítulo 10). También (I1) e (I2).
  2. (b) t = (2, 1, 1), d = (2, 2, 2): A = {1}, B = {2, 3} rompen (I3), y
     el comprobador de axiomas del capítulo 10, §4 dice "no es matroide".
  3. (c) Los pesos del Teorema 2 (3, 2, 2): el goloso elige {1} (peso 3),
     el óptimo {2, 3} (peso 4), y w(B) - a(a+2) = c + 1 = 1.
  4. (d) Con todas las duraciones iguales a t: matroide en 3000 instancias
     al azar, igual al de tareas unitarias con plazos D_i = piso(d_i / t), y
     el goloso es óptimo contra la fuerza bruta.
  5. Extra: con plazos todos iguales a D, factible <=> sum t_i <= D (mochila).

Ejecutar:  python3 prueba_ejercicio_06.py
Solo usa la biblioteca estándar.
"""

import itertools
import random


def a_tiempo(orden, t, d):
    fin = 0
    for i in orden:
        fin += t[i]
        if fin > d[i]:
            return False
    return True


def factible_bruto(S, t, d):
    return any(a_tiempo(p, t, d) for p in itertools.permutations(S))


def factible_edf(S, t, d):
    """(a) El oráculo: el plazo más cercano primero minimiza el retraso máximo
    (capítulo 9, §5), así que S es factible si y solo si EDF no deja a nadie tarde."""
    return a_tiempo(sorted(S, key=lambda i: d[i]), t, d)


def factible_carga(S, t, d):
    """La condición de carga: para cada plazo tau, lo que vence antes cabe antes."""
    return all(sum(t[i] for i in S if d[i] <= tau) <= tau for tau in {d[i] for i in S})


def familia(n, t, d):
    return {frozenset(C) for r in range(n + 1)
            for C in itertools.combinations(range(n), r) if factible_edf(C, t, d)}


def es_matroide(I):
    if frozenset() not in I:
        return False
    if any(A - {x} not in I for A in I for x in A):
        return False
    return all(any(A | {e} in I for e in B - A)
               for A in I for B in I if len(A) < len(B))


def goloso(n, w, independiente):
    S = []
    for e in sorted(range(n), key=lambda e: -w[e]):
        if independiente(S + [e]):
            S.append(e)
    return S


def optimo(I, w):
    return max(sum(w[e] for e in X) for X in I)


def main():
    rng = random.Random(6)

    # ------------------------------------------------------------------
    # 1) (a) El oráculo EDF y la condición de carga
    # ------------------------------------------------------------------
    for _ in range(3000):
        n = rng.randint(0, 6)
        t = [rng.randint(1, 5) for _ in range(n)]
        d = [rng.randint(1, 15) for _ in range(n)]
        for r in range(n + 1):
            for S in itertools.combinations(range(n), r):
                b = factible_bruto(S, t, d)
                assert b == factible_edf(S, t, d) == factible_carga(S, t, d)
        I = familia(n, t, d)
        assert frozenset() in I and all(A - {x} in I for A in I for x in A)   # (I1), (I2)

    # ------------------------------------------------------------------
    # 2) (b) La instancia de tres tareas
    # ------------------------------------------------------------------
    t, d = [2, 1, 1], [2, 2, 2]
    I = familia(3, t, d)
    A, B = frozenset({0}), frozenset({1, 2})
    assert A in I and B in I and len(A) < len(B)
    assert frozenset({0, 1}) not in I and frozenset({0, 2}) not in I
    assert not es_matroide(I)
    # el paso del Lema 4 que se rompe: en tau = 2 la carga de A ya es la de B
    carga = lambda S, tau: sum(t[i] for i in S if d[i] <= tau)
    assert carga(A, 2) == carga(B, 2) == 2 and carga(A | {1}, 2) == 3 > 2

    # ------------------------------------------------------------------
    # 3) (c) Los pesos del Teorema 2
    # ------------------------------------------------------------------
    a, c = len(A), len(A & B)
    w = [a + 2 if e in A else a + 1 if e in B else 0 for e in range(3)]
    assert w == [3, 2, 2]
    G = goloso(3, w, lambda S: factible_edf(S, t, d))
    assert G == [0] and sum(w[e] for e in G) == 3
    assert optimo(I, w) == 4 == sum(w[e] for e in B)
    assert sum(w[e] for e in B) - a * (a + 2) == c + 1 == 1
    penalizacion_goloso = sum(w) - 3
    penalizacion_optima = sum(w) - 4
    assert (penalizacion_goloso, penalizacion_optima) == (4, 3)

    # ------------------------------------------------------------------
    # 4) (d) Duraciones iguales: vuelve el matroide
    # ------------------------------------------------------------------
    no_matroides_distintas = 0
    for _ in range(3000):
        n = rng.randint(1, 6)
        dur = rng.randint(1, 4)
        t = [dur] * n
        d = [rng.randint(0, 20) for _ in range(n)]
        I = familia(n, t, d)
        assert es_matroide(I)
        D = [di // dur for di in d]                       # plazos en "casillas"
        unit = familia(n, [1] * n, D)
        assert I == unit                                  # el mismo matroide
        w = [rng.randint(0, 9) for _ in range(n)]
        G = goloso(n, w, lambda S: factible_edf(S, t, d))
        assert sum(w[e] for e in G) == optimo(I, w)       # Teorema 1
        # con duraciones distintas, a menudo deja de serlo
        t2 = [rng.randint(1, 4) for _ in range(n)]
        no_matroides_distintas += not es_matroide(familia(n, t2, d))
    assert no_matroides_distintas > 0

    # ------------------------------------------------------------------
    # 5) Extra: plazos iguales = mochila
    # ------------------------------------------------------------------
    for _ in range(500):
        n = rng.randint(1, 6)
        t = [rng.randint(1, 9) for _ in range(n)]
        Dc = rng.randint(1, 25)
        d = [Dc] * n
        for r in range(n + 1):
            for S in itertools.combinations(range(n), r):
                assert factible_edf(S, t, d) == (sum(t[i] for i in S) <= Dc)

    print("ejercicio 6: todo correcto")
    print("  (a) EDF = fuerza bruta = condición de carga en 3000 instancias (todos los S)")
    print("  (b) t = (2,1,1), d = (2,2,2): A = {1}, B = {2,3} rompen (I3)")
    print("  (c) pesos (3,2,2): goloso {1} con 3, óptimo {2,3} con 4;"
          " penalización 4 contra 3")
    print(f"  (d) duraciones iguales: matroide en 3000 instancias (= unitarias con"
          f" D_i = piso(d_i/t)); con duraciones al azar dejó de serlo en"
          f" {no_matroides_distintas} de 3000")
    print("  extra: con plazos iguales, factible <=> la suma de duraciones cabe (mochila)")


if __name__ == "__main__":
    main()
