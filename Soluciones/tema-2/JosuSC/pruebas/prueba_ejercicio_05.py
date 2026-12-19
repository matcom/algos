#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ejercicio 5 - Casos de prueba
El emparejamiento que tiene Dinic después de algunas fases (capítulo 13, §12).

Qué se comprueba (con el dinic del capítulo 13, fase por fase):
  1. (a) Después de la primera fase el emparejamiento es maximal (ninguna
     arista con los dos extremos libres) en 3000 grafos bipartitos al azar,
     y por tanto tiene al menos |M*|/2 aristas. La escalera de 2 alcanza 1/2.
     El goloso del capítulo 10, §10 con pesos 1 también da un maximal.
     Con capacidades 1 el puntero roto del capítulo 13, §10 también bloquea:
     mismas distancias y mismo maximal.
  2. (b) Al empezar cada fase, con d la distancia y j = (d - 3)/2 las aristas
     de M del camino de aumento más corto: |M| >= j/(j+1) |M*|. Se comprueban
     también los lemas 5 y 6 y que cada camino de la descomposición de un
     flujo máximo de la residual usa al menos j aristas de M, distintas.
  3. (c) Las distancias de las fases son impares y suben de a 2 por lo menos;
     después de p fases |M| >= p/(p+1) |M*|. La cota se alcanza en el límite:
     escaleras de tamaños 1..p más N copias de la de tamaño p+1 dan, tras p
     fases, (p(p+1)/2 + N p) / (p(p+1)/2 + N (p+1)) -> p/(p+1).
  4. Extra: con la paridad, las fases en la red bipartita son menos de
     sqrt(2(V - 2)) + 1 (en las escaleras: k fases con V = k^2 + k + 2).

Ejecutar:  python3 prueba_ejercicio_05.py   (tarda unos segundos)
Solo usa la biblioteca estándar.
"""

import itertools
import math
import random
import sys
from collections import deque
from fractions import Fraction

sys.setrecursionlimit(10_000)
INF = float("inf")


# ----------------------------------------------------------------------
# Dinic del capítulo 13, §8, con una foto del flujo al final de cada fase
# ----------------------------------------------------------------------
def red(n, aristas):
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v, c in aristas:
        ady[u].append(len(hacia)); hacia.append(v); cap.append(c)
        ady[v].append(len(hacia)); hacia.append(u); cap.append(0)
    return ady, hacia, cap


def niveles(ady, hacia, cap, s):
    nivel = [-1] * len(ady)
    nivel[s] = 0
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for e in ady[u]:
            if cap[e] > 0 and nivel[hacia[e]] < 0:
                nivel[hacia[e]] = nivel[u] + 1
                cola.append(hacia[e])
    return nivel


def empujar(u, x, t, ady, hacia, cap, nivel, it):
    if u == t:
        return x
    while it[u] < len(ady[u]):
        e = ady[u][it[u]]
        v = hacia[e]
        if cap[e] > 0 and nivel[v] == nivel[u] + 1:
            y = empujar(v, min(x, cap[e]), t, ady, hacia, cap, nivel, it)
            if y > 0:
                cap[e] -= y
                cap[e ^ 1] += y
                return y
        it[u] += 1
    return 0


def empujar_roto(u, x, t, ady, hacia, cap, nivel, it):
    """El error plantado del capítulo 13, §10: avanza el puntero tras empujar."""
    if u == t:
        return x
    while it[u] < len(ady[u]):
        e = ady[u][it[u]]
        v = hacia[e]
        if cap[e] > 0 and nivel[v] == nivel[u] + 1:
            y = empujar_roto(v, min(x, cap[e]), t, ady, hacia, cap, nivel, it)
            if y > 0:
                cap[e] -= y
                cap[e ^ 1] += y
                it[u] += 1
                return y
        it[u] += 1
    return 0


def dinic_por_fases(n, aristas, s, t, empujar=empujar):
    """Devuelve una lista con, para cada fase: (distancia, cap al empezar, cap al terminar)."""
    ady, hacia, cap = red(n, aristas)
    fases = []
    while True:
        nivel = niveles(ady, hacia, cap, s)
        if nivel[t] < 0:
            return fases, (ady, hacia, cap)
        antes, it = cap[:], [0] * n
        while empujar(s, INF, t, ady, hacia, cap, nivel, it) > 0:
            pass
        fases.append((nivel[t], antes, cap[:]))


# ----------------------------------------------------------------------
# La red bipartita y las escaleras del capítulo 13, §12
# ----------------------------------------------------------------------
def red_bipartita(L, R, aristas_xy, orden_s=None):
    n = L + R + 2
    A = [(0, 1 + x, 1) for x in (orden_s or range(L))]
    A += [(1 + x, 1 + L + y, 1) for x, y in aristas_xy]
    A += [(1 + L + y, n - 1, 1) for y in range(R)]
    return n, A


def escaleras(tamanos):
    """Una escalera de cada tamaño de la lista, con el orden del capítulo 13, §12."""
    aristas_xy, orden_s, base = [], [], 0
    for m in tamanos:
        xs = list(range(base, base + m))
        orden_s += xs[1:] + xs[:1]                    # x_1 al final
        for i in range(m):
            if i > 0:
                aristas_xy.append((base + i, base + i - 1))   # primero y_{i-1}
            aristas_xy.append((base + i, base + i))
        base += m
    return base, base, aristas_xy, orden_s


def emparejamiento(n, A, cap, L):
    """Las aristas x -> y con flujo 1 (lo que tiene la gemela)."""
    M = []
    for i, (u, v, c) in enumerate(A):
        if 1 <= u <= L and v > L and v < n - 1 and cap[2 * i + 1] == 1:
            M.append((u - 1, v - 1 - L))
    return M


def es_maximal(M, aristas_xy):
    libres_x = {x for x, _ in aristas_xy} - {x for x, _ in M}
    libres_y = {y for _, y in aristas_xy} - {y for _, y in M}
    return not any(x in libres_x and y in libres_y for x, y in aristas_xy)


def maximo_bruto(aristas_xy):
    """El emparejamiento máximo por fuerza bruta (grafos chicos)."""
    mejor = 0
    for r in range(1, len(aristas_xy) + 1):
        hay = False
        for C in itertools.combinations(aristas_xy, r):
            xs, ys = [x for x, _ in C], [y for _, y in C]
            if len(set(xs)) == r and len(set(ys)) == r:
                hay = True
                break
        if not hay:
            break
        mejor = r
    return mejor


def goloso_emparejamiento(aristas_xy):
    """El goloso del capítulo 10, §1 sobre emparejamientos, con pesos 1."""
    M, usados_x, usados_y = [], set(), set()
    for x, y in aristas_xy:
        if x not in usados_x and y not in usados_y:
            M.append((x, y)); usados_x.add(x); usados_y.add(y)
    return M


def caminos_de_la_descomposicion(n, ady, hacia, cap_res, s, t):
    """Flujo máximo entero g en la residual (Ford-Fulkerson) y su descomposición en caminos.
    Devuelve la lista de caminos, cada uno como lista de aristas de la residual."""
    # la residual como red nueva: una arista por cada arista residual con capacidad 1
    A = [(hacia[e ^ 1], hacia[e], cap_res[e]) for e in range(len(cap_res)) if cap_res[e] > 0]
    ady2, hacia2, cap2 = red(n, A)
    while True:                                        # Ford-Fulkerson con BFS
        previa = {s: None}
        cola = deque([s])
        while cola and t not in previa:
            u = cola.popleft()
            for e in ady2[u]:
                if cap2[e] > 0 and hacia2[e] not in previa:
                    previa[hacia2[e]] = e
                    cola.append(hacia2[e])
        if t not in previa:
            break
        v = t
        while v != s:
            e = previa[v]
            cap2[e] -= 1; cap2[e ^ 1] += 1
            v = hacia2[e ^ 1]
    flujo = {i: cap2[2 * i + 1] for i in range(len(A))}   # g en cada arista residual
    caminos = []
    while True:                                        # descomposición (capítulo 13, §12)
        camino, u, vistos = [], s, {s: 0}
        while u != t:
            i = next((i for i in range(len(A)) if A[i][0] == u and flujo[i] > 0), None)
            if i is None:
                break
            camino.append(i)
            u = A[i][1]
            if u in vistos:                            # quitar el ciclo
                corte = vistos[u]
                for k in camino[corte:]:
                    flujo[k] -= 1
                camino = camino[:corte]
                vistos = {A[k][0]: p for p, k in enumerate(camino)}
                vistos[u] = len(camino)
            else:
                vistos[u] = len(camino)
        if u != t:
            break
        for k in camino:
            flujo[k] -= 1
        caminos.append([A[k] for k in camino])
    return caminos


def main():
    rng = random.Random(13)

    # ------------------------------------------------------------------
    # 1) (a) Maximal después de la primera fase
    # ------------------------------------------------------------------
    peor_a = Fraction(1)
    for _ in range(3000):
        L, R = rng.randint(1, 6), rng.randint(1, 6)
        xy = [(x, y) for x in range(L) for y in range(R) if rng.random() < 0.4]
        rng.shuffle(xy)
        orden = rng.sample(range(L), L)
        n, A = red_bipartita(L, R, xy, orden)
        fases, _ = dinic_por_fases(n, A, 0, n - 1)
        if not fases:
            assert not xy
            continue
        M1 = emparejamiento(n, A, fases[0][2], L)
        assert es_maximal(M1, xy)
        opt = maximo_bruto(xy) if len(xy) <= 14 else None
        if opt:
            assert 2 * len(M1) >= opt
            peor_a = min(peor_a, Fraction(len(M1), opt))
        G = goloso_emparejamiento(xy)
        assert es_maximal(G, xy)
        # con capacidades 1, hasta el puntero roto del capítulo 13, §10 bloquea
        fases_r, _ = dinic_por_fases(n, A, 0, n - 1, empujar=empujar_roto)
        assert es_maximal(emparejamiento(n, A, fases_r[0][2], L), xy)
        assert [d for d, _, _ in fases_r] == [d for d, _, _ in fases]
    assert peor_a == Fraction(1, 2)
    L2, R2, xy2, o2 = escaleras([2])
    n, A = red_bipartita(L2, R2, xy2, o2)
    fases, _ = dinic_por_fases(n, A, 0, n - 1)
    assert len(emparejamiento(n, A, fases[0][2], L2)) == 1 and len(fases) == 2   # 1 de 2

    # ------------------------------------------------------------------
    # 2) (b) |M| >= j/(j+1) |M*| al empezar cada fase; lemas 5 y 6; descomposición
    # ------------------------------------------------------------------
    comprobadas = 0
    for _ in range(600):
        L, R = rng.randint(2, 7), rng.randint(2, 7)
        xy = [(x, y) for x in range(L) for y in range(R) if rng.random() < 0.35]
        rng.shuffle(xy)
        n, A = red_bipartita(L, R, xy, rng.sample(range(L), L))
        fases, (ady, hacia, cap_fin) = dinic_por_fases(n, A, 0, n - 1)
        total = len(emparejamiento(n, A, cap_fin, L))
        for d, cap_antes, _ in fases:
            M = emparejamiento(n, A, cap_antes, L)
            assert d % 2 == 1
            j = (d - 3) // 2
            assert len(M) * (j + 1) >= j * total                    # la cota de (b)
            # Lema 5: la residual es unitaria (capacidades 1; una entrada o una salida)
            res = [(hacia[e ^ 1], hacia[e]) for e in range(len(cap_antes)) if cap_antes[e] > 0]
            assert all(cap_antes[e] in (0, 1) for e in range(len(cap_antes)))
            for v in range(1, n - 1):
                entra = sum(1 for a, b in res if b == v)
                sale = sum(1 for a, b in res if a == v)
                assert entra <= 1 or sale <= 1
            # Lema 6 y la descomposición
            caminos = caminos_de_la_descomposicion(n, ady, hacia, cap_antes, 0, n - 1)
            assert len(caminos) == total - len(M)                   # Lema 6
            internos = [v for c in caminos for (_, b, _) in c[:-1] for v in [b]]
            assert len(internos) == len(set(internos))              # sin vértices comunes
            usadas_M = []
            for c in caminos:
                assert len(c) >= d                                  # cada camino mide >= d
                atras = [(a, b) for a, b, _ in c if L + 1 <= a <= L + R and 1 <= b <= L]
                assert len(atras) == (len(c) - 3) // 2 >= j         # aristas de M en el camino
                usadas_M += atras
            assert len(usadas_M) == len(set(usadas_M)) <= len(M)    # distintas: j(|M*|-|M|) <= |M|
            comprobadas += 1

    # ------------------------------------------------------------------
    # 3) (c) Paridad, saltos de a 2 y la cota p/(p+1); su ajuste en el límite
    # ------------------------------------------------------------------
    for _ in range(2000):
        L, R = rng.randint(2, 8), rng.randint(2, 8)
        xy = [(x, y) for x in range(L) for y in range(R) if rng.random() < 0.3]
        rng.shuffle(xy)
        n, A = red_bipartita(L, R, xy, rng.sample(range(L), L))
        fases, (_, _, cap_fin) = dinic_por_fases(n, A, 0, n - 1)
        total = len(emparejamiento(n, A, cap_fin, L))
        ds = [d for d, _, _ in fases]
        assert all(d % 2 == 1 for d in ds)
        assert all(b >= a + 2 for a, b in zip(ds, ds[1:]))
        for i, d in enumerate(ds, start=1):
            assert d >= 2 * i + 1                                    # fase i: distancia >= 2i+1
        for p in range(1, len(fases) + 1):
            Mp = len(emparejamiento(n, A, fases[p - 1][2], L))
            assert Mp * (p + 1) >= p * total
    ajuste = {}
    for p in (1, 2, 3, 4):
        for N in (1, 10, 100):
            L_, R_, xy_, o_ = escaleras(list(range(1, p + 1)) + [p + 1] * N)
            n, A = red_bipartita(L_, R_, xy_, o_)
            fases, (_, _, cap_fin) = dinic_por_fases(n, A, 0, n - 1)
            assert [d for d, _, _ in fases] == [2 * i + 1 for i in range(1, p + 2)]
            Mp = len(emparejamiento(n, A, fases[p - 1][2], L_))
            Mstar = len(emparejamiento(n, A, cap_fin, L_))
            S = p * (p + 1) // 2
            assert (Mp, Mstar) == (S + N * p, S + N * (p + 1))
            assert Fraction(Mp, Mstar) >= Fraction(p, p + 1)
            ajuste[(p, N)] = round(Mp / Mstar, 4)

    # ------------------------------------------------------------------
    # 4) Extra: fases < sqrt(2(V - 2)) + 1 en las escaleras
    # ------------------------------------------------------------------
    for k in (2, 4, 8, 16, 24):
        L_, R_, xy_, o_ = escaleras(list(range(1, k + 1)))
        n, A = red_bipartita(L_, R_, xy_, o_)
        fases, _ = dinic_por_fases(n, A, 0, n - 1)
        assert len(fases) == k and n == k * k + k + 2
        assert len(fases) < math.sqrt(2 * (n - 2)) + 1 < 2 * math.sqrt(n) + 1

    print("ejercicio 5: todo correcto")
    print(f"  (a) maximal tras la fase 1 en 3000 grafos; peor razón con el óptimo: {peor_a}"
          f" (escalera de 2)")
    print(f"  (b) |M| >= j/(j+1)|M*|, lemas 5 y 6 y descomposición: {comprobadas} fases comprobadas")
    print(f"  (c) distancias impares que suben de a 2; cota p/(p+1) en 2000 grafos")
    for p in (1, 2, 3, 4):
        print(f"      p={p}: escaleras 1..{p} + N de tamaño {p + 1}, razón tras {p} fases "
              f"N=1,10,100: {[ajuste[(p, N)] for N in (1, 10, 100)]}  -> {p}/{p + 1} = "
              f"{p / (p + 1):.4f}")


if __name__ == "__main__":
    main()
