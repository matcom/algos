#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ejercicio 4 - Casos de prueba
Intervalos que no se solapan: sistema de independencia, matroide y DP con pesos.

Qué se comprueba:
  1. (a) Herencia y vacío en miles de instancias al azar; la instancia
     {[0,4), [0,2), [2,4)} no cumple (I3). Además, la caracterización:
     es matroide  <=>  no hay tres intervalos I, J, K con I y J solapados,
     J y K solapados, I y K disjuntos (comprobado contra el comprobador
     de axiomas del capítulo 10, §4, en 3000 instancias).
  2. (b) El que termina primero da el máximo número de intervalos (contra
     fuerza bruta). El goloso genérico con los pesos del Teorema 2 falla,
     y con pesos todos iguales depende del desempate: por fin, acierta;
     el más largo primero, falla.
  3. (c) Instancias donde fallan el goloso por peso y el que termina primero.
  4. (d) La DP OPT(j) = max(OPT(j-1), w_j + OPT(p(j))) coincide con la
     fuerza bruta en 6000 instancias, con plazos y pesos repetidos.
     Se verifica el lema de la frontera y el costo O(n log n) por conteo.
  5. El error plantado: la misma DP ordenando por INICIO. Las baterías con
     intervalos del mismo largo no lo ven (ahí ordenar por inicio es ordenar
     por fin); las de largos al azar sí.

Ejecutar:  python3 prueba_ejercicio_04.py
Solo usa la biblioteca estándar.
"""

import bisect
import functools
import itertools
import random


def solapan(a, b):
    """[s, f) y [s', f') con s < f: comparten algún punto."""
    return a[0] < b[1] and b[0] < a[1]


def independiente(S):
    return all(not solapan(a, b) for a, b in itertools.combinations(S, 2))


def familia(E):
    """Los conjuntos independientes, como conjuntos de índices."""
    return {frozenset(C) for r in range(len(E) + 1)
            for C in itertools.combinations(range(len(E)), r)
            if independiente([E[i] for i in C])}


def es_matroide(I):
    """El comprobador de axiomas del capítulo 10, §4."""
    if frozenset() not in I:
        return False
    if any(A - {x} not in I for A in I for x in A):
        return False
    return all(any(A | {e} in I for e in B - A)
               for A in I for B in I if len(A) < len(B))


def hay_camino_de_tres(E):
    """¿Hay I, J, K con I~J, J~K y I, K disjuntos (un P3 inducido)?"""
    for j in range(len(E)):
        vecinos = [i for i in range(len(E)) if i != j and solapan(E[i], E[j])]
        for i, k in itertools.combinations(vecinos, 2):
            if not solapan(E[i], E[k]):
                return True
    return False


def goloso_generico(E, w, orden_desempate):
    """El goloso del capítulo 10, §1: por peso decreciente, empates por la clave dada."""
    S = []
    for i in sorted(range(len(E)), key=lambda i: (-w[i], orden_desempate(i))):
        if independiente([E[j] for j in S] + [E[i]]):
            S.append(i)
    return S


def termina_primero(E):
    S, fin = [], float("-inf")
    for i in sorted(range(len(E)), key=lambda i: E[i][1]):
        if E[i][0] >= fin:
            S.append(i)
            fin = E[i][1]
    return S


def optimo_bruto(E, w):
    mejor = 0
    for r in range(len(E) + 1):
        for C in itertools.combinations(range(len(E)), r):
            if independiente([E[i] for i in C]):
                mejor = max(mejor, sum(w[i] for i in C))
    return mejor


def dp_intervalos(E, w, cuenta=None, clave="fin"):
    """OPT(j) = max(OPT(j-1), w_j + OPT(p(j))), con los intervalos ordenados por fin.
    Con clave="inicio" es el error plantado. Devuelve (valor, conjunto elegido)."""
    n = len(E)
    c = cuenta if cuenta is not None else [0]
    pos = 1 if clave == "fin" else 0

    def menor(i, j):                                       # comparación contada
        c[0] += 1
        return (E[i][pos] > E[j][pos]) - (E[i][pos] < E[j][pos])

    orden = sorted(range(n), key=functools.cmp_to_key(menor))
    s = [E[i][0] for i in orden]
    f = [E[i][1] for i in orden]
    ws = [w[i] for i in orden]
    if clave == "fin":
        # p(j) = cuántos terminan a más tardar en s_j (un prefijo, por el orden),
        # con una búsqueda binaria que cuenta sus comparaciones
        p = []
        for j in range(n):
            lo, hi = 0, n
            while lo < hi:
                mid = (lo + hi) // 2
                c[0] += 1
                if f[mid] <= s[j]:
                    lo = mid + 1
                else:
                    hi = mid
            p.append(lo)
    else:
        # la misma definición escrita para el otro orden: el mayor i < j con f_i <= s_j
        p = [max([i + 1 for i in range(j) if f[i] <= s[j]], default=0) for j in range(n)]
    OPT = [0] * (n + 1)
    for j in range(1, n + 1):
        OPT[j] = max(OPT[j - 1], ws[j - 1] + OPT[p[j - 1]])
        c[0] += 1
    elegidos, j = [], n                                    # reconstrucción
    while j > 0:
        if ws[j - 1] + OPT[p[j - 1]] >= OPT[j - 1]:
            elegidos.append(orden[j - 1])
            j = p[j - 1]
        else:
            j -= 1
    return OPT[n], elegidos


def instancia(rng, n, largos="azar", horizonte=20):
    if largos == "iguales":
        L = rng.randint(1, 5)
        E = [(s, s + L) for s in (rng.randint(0, horizonte) for _ in range(n))]
    else:
        E = []
        for _ in range(n):
            s = rng.randint(0, horizonte)
            E.append((s, s + rng.randint(1, 10)))
    return E


def main():
    rng = random.Random(4)

    # ------------------------------------------------------------------
    # 1) (a) Sistema de independencia; no matroide; caracterización
    # ------------------------------------------------------------------
    for _ in range(500):
        E = instancia(rng, rng.randint(0, 6))
        I = familia(E)
        assert frozenset() in I
        assert all(A - {x} in I for A in I for x in A)        # herencia
    E3 = [(0, 4), (0, 2), (2, 4)]
    I3 = familia(E3)
    A, B = frozenset({0}), frozenset({1, 2})
    assert A in I3 and B in I3 and len(A) < len(B)
    assert not any(A | {e} in I3 for e in B - A)              # (I3) falla
    assert not es_matroide(I3)
    matroides = 0
    for _ in range(3000):
        E = instancia(rng, rng.randint(1, 6), horizonte=12)
        m = es_matroide(familia(E))
        assert m == (not hay_camino_de_tres(E))
        matroides += m

    # ------------------------------------------------------------------
    # 2) (b) Cardinalidad: el que termina primero; el Teorema 2; desempates
    # ------------------------------------------------------------------
    for _ in range(1500):
        E = instancia(rng, rng.randint(1, 9))
        S = termina_primero(E)
        assert independiente([E[i] for i in S])
        assert len(S) == optimo_bruto(E, [1] * len(E))
    a = 1                                                     # |A| en el par de (a)
    w_teo2 = [a + 2, a + 1, a + 1]                            # A = {[0,4)}, B \ A
    G = goloso_generico(E3, w_teo2, lambda i: i)
    assert sum(w_teo2[i] for i in G) == 3 < 4 == optimo_bruto(E3, w_teo2)
    unos = [1, 1, 1]
    por_fin = goloso_generico(E3, unos, lambda i: E3[i][1])
    mas_largo = goloso_generico(E3, unos, lambda i: -(E3[i][1] - E3[i][0]))
    assert len(por_fin) == 2 and len(mas_largo) == 1

    # ------------------------------------------------------------------
    # 3) (c) Las dos instancias con pesos
    # ------------------------------------------------------------------
    w_c = [3, 2, 2]
    Gp = goloso_generico(E3, w_c, lambda i: i)
    assert sum(w_c[i] for i in Gp) == 3 and optimo_bruto(E3, w_c) == 4
    E_c2, w_c2 = [(0, 2), (1, 3)], [1, 10]
    Tp = termina_primero(E_c2)
    assert sum(w_c2[i] for i in Tp) == 1 and optimo_bruto(E_c2, w_c2) == 10

    # ------------------------------------------------------------------
    # 4) (d) La DP contra la fuerza bruta; el lema de la frontera; el costo
    # ------------------------------------------------------------------
    for _ in range(6000):
        n = rng.randint(0, 11)
        E = instancia(rng, n, horizonte=rng.choice([5, 15, 40]))
        w = [rng.choice([0, 1, 1, 2, 3, 5, 8, 13]) for _ in range(n)]
        valor, elegidos = dp_intervalos(E, w)
        assert valor == optimo_bruto(E, w)
        assert independiente([E[i] for i in elegidos])
        assert sum(w[i] for i in elegidos) == valor
        # el lema de la frontera, con el orden por fin
        orden = sorted(range(n), key=lambda i: E[i][1])
        fines = [E[i][1] for i in orden]
        for j in range(n):
            pj = bisect.bisect_right(fines, E[orden[j]][0])
            assert pj <= j
            for i in range(n):
                if i < pj:
                    assert not solapan(E[orden[i]], E[orden[j]])   # (b) compatibles
                elif pj <= i < j:
                    assert solapan(E[orden[i]], E[orden[j]])       # (a) chocan con j
    costos = []
    for n in (1000, 4000, 16000):
        E = instancia(rng, n, horizonte=10 * n)
        c = [0]
        dp_intervalos(E, [rng.randint(1, 9) for _ in range(n)], cuenta=c)
        costos.append(c[0] / (n * n.bit_length()))
    assert all(1.5 < x < 2.5 for x in costos)                  # Θ(n log n) contado

    # ------------------------------------------------------------------
    # 5) El error plantado: ordenar por inicio
    # ------------------------------------------------------------------
    def bateria(largos, N=2000):
        r, mal = random.Random(5), 0
        for _ in range(N):
            n = r.randint(1, 9)
            E = instancia(r, n, largos)
            w = [r.randint(1, 9) for _ in range(n)]
            mal += dp_intervalos(E, w, clave="inicio")[0] != optimo_bruto(E, w)
        return mal
    mal_iguales, mal_azar = bateria("iguales"), bateria("azar")
    assert mal_iguales == 0 and mal_azar > 0
    # la instancia más chica donde falla: un largo antes de uno corto
    E_mal, w_mal = [(0, 10), (2, 3), (5, 6)], [5, 1, 1]
    assert dp_intervalos(E_mal, w_mal, clave="inicio")[0] == 6 != optimo_bruto(E_mal, w_mal) == 5

    print("ejercicio 4: todo correcto")
    print(f"  (a) {{[0,4), [0,2), [2,4)}}: A = {{[0,4)}}, B = {{[0,2), [2,4)}} rompen (I3)")
    print(f"      matroide <=> sin tres intervalos en camino: 3000 instancias, "
          f"{matroides} matroides")
    print(f"  (b) termina primero = óptimo en cardinalidad (1500 instancias);")
    print(f"      Teorema 2 (pesos 3, 2, 2): goloso 3 < 4; con pesos 1: por fin 2, "
          f"más largo primero 1")
    print(f"  (c) goloso por peso: 3 vs 4;  termina primero: 1 vs 10")
    print(f"  (d) DP = fuerza bruta en 6000 instancias; operaciones/(n log2 n) = "
          f"{[round(x, 2) for x in costos]}")
    print(f"  error plantado (ordenar por inicio): largos iguales {mal_iguales} de 2000,"
          f" largos al azar {mal_azar} de 2000")


if __name__ == "__main__":
    main()
