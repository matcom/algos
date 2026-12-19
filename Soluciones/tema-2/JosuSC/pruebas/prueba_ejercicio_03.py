#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ejercicio 3 - Casos de prueba
De Monte Carlo a Las Vegas con un verificador determinista, y de vuelta.

Qué se comprueba:
  1. (a) El ciclo "corre M con monedas nuevas hasta que V acepte" siempre
     responde bien y hace en esperanza 1/p corridas: con un M de éxito
     exactamente p, la media medida de corridas es 1/p, y la cola
     Pr[N > i] sigue a (1 - p)^i.
  2. (a) El error plantado: reusar las monedas en cada corrida. Si la
     primera corrida falla, el ciclo no termina nunca; pasa con
     frecuencia 1 - p.
  3. (b) Freivalds: un "no" trae un testigo r que se comprueba con 3n^2
     multiplicaciones; para un "sí" no hay testigo (si AB = C, ningún r
     distingue), y comprobarlo sin azar es calcular AB: n^3.
  4. (c) Karger + verificador por n - 1 flujos: siempre devuelve un corte
     mínimo; corridas medias <= n(n-1)/2; el verificador por sí solo ya
     calcula lambda y un corte mínimo, y el ciclo entero cuesta varias
     veces más que una sola llamada al verificador.
  5. (d) Las Vegas -> cortar a 2T (Markov) -> reiniciar: responde con
     probabilidad >= 1/2 por corrida, el tiempo esperado total queda
     <= 2T (Wald), por debajo de los 4T de (a), y la cola es exponencial:
     Pr[total > 2kT] <= 2^-k. Se comprueba con quicksort aleatorio y con la
     distribución de dos puntos que se acerca a 2T.

Ejecutar:  python3 prueba_ejercicio_03.py   (tarda unos segundos)
Solo usa la biblioteca estándar.
"""

import itertools
import math
import random
from collections import deque


# ----------------------------------------------------------------------
# (a) El ciclo Las Vegas
# ----------------------------------------------------------------------
def las_vegas(M, V, x, rng, tope=None):
    """Repite M(x) con monedas nuevas hasta que V(x, o) acepte.
    Devuelve (objeto, corridas). Con `tope`, se rinde y devuelve (None, tope)."""
    corridas = 0
    while tope is None or corridas < tope:
        corridas += 1
        o = M(x, random.Random(rng.random()))       # monedas nuevas en cada corrida
        if V(x, o):
            return o, corridas
    return None, corridas


def las_vegas_misma_moneda(M, V, x, semilla, tope):
    """El error plantado: todas las corridas con la misma semilla."""
    for corridas in range(1, tope + 1):
        o = M(x, random.Random(semilla))
        if V(x, o):
            return o, corridas
    return None, tope


# ----------------------------------------------------------------------
# Karger (capítulo 15, §9) y el corte mínimo por flujos (capítulo 15, §8)
# ----------------------------------------------------------------------
def karger(n, aristas, rng):
    padre, rango = list(range(n)), [0] * n

    def raiz(x):
        r = x
        while padre[r] != r:
            r = padre[r]
        while padre[x] != r:
            padre[x], x = r, padre[x]
        return r

    orden = aristas[:]
    rng.shuffle(orden)
    vertices = n
    for u, v in orden:
        if vertices == 2:
            break
        a, b = raiz(u), raiz(v)
        if a == b:
            continue
        if rango[a] < rango[b]:
            a, b = b, a
        padre[b] = a
        rango[a] += rango[a] == rango[b]
        vertices -= 1
    return [(u, v) for u, v in aristas if raiz(u) != raiz(v)]


def corte_bruto(n, aristas):
    return min(sum(((S >> u) & 1) != ((S >> v) & 1) for u, v in aristas)
               for S in range(1, 2 ** (n - 1)))


def flujo_maximo(n, aristas, s, t, contador):
    """Ford-Fulkerson con BFS sobre la red con dos arcos de capacidad 1 por arista.
    contador[0] suma las aristas examinadas."""
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v in aristas:
        for a, b in ((u, v), (v, u)):
            ady[a].append(len(hacia)); hacia.append(b); cap.append(1)
            ady[b].append(len(hacia)); hacia.append(a); cap.append(0)
    total = 0
    while True:
        previa = {s: None}
        cola = deque([s])
        while cola and t not in previa:
            u = cola.popleft()
            for e in ady[u]:
                contador[0] += 1
                if cap[e] > 0 and hacia[e] not in previa:
                    previa[hacia[e]] = e
                    cola.append(hacia[e])
        if t not in previa:
            return total
        v = t
        while v != s:
            e = previa[v]
            cap[e] -= 1
            cap[e ^ 1] += 1
            v = hacia[e ^ 1]
        total += 1


def lambda_por_flujos(n, aristas, contador):
    """n - 1 flujos máximos desde un vértice de grado mínimo."""
    grado = [0] * n
    for u, v in aristas:
        grado[u] += 1
        grado[v] += 1
    s = min(range(n), key=lambda v: grado[v])
    return min(flujo_maximo(n, aristas, s, t, contador) for t in range(n) if t != s)


def dos_k4():
    return ([(u, v) for u in range(4) for v in range(u + 1, 4)]
            + [(u, v) for u in range(4, 8) for v in range(u + 1, 8)] + [(0, 4), (3, 7)])


def ciclo(n):
    return [(i, (i + 1) % n) for i in range(n)]


def cliques(n):
    h = n // 2
    return ([(u, v) for u in range(h) for v in range(u + 1, h)]
            + [(u, v) for u in range(h, n) for v in range(u + 1, n)] + [(0, h)])


# ----------------------------------------------------------------------
# Freivalds (capítulo 15, §3)
# ----------------------------------------------------------------------
def por_vector(A, x, cuenta):
    cuenta[0] += len(A) * len(x)
    return [sum(a * b for a, b in zip(fila, x)) for fila in A]


def producto(A, B, cuenta):
    cuenta[0] += len(A) ** 3
    columnas = list(zip(*B))
    return [[sum(a * b for a, b in zip(fila, col)) for col in columnas] for fila in A]


# ----------------------------------------------------------------------
# (d) Quicksort aleatorio como algoritmo Las Vegas, con su tiempo
# ----------------------------------------------------------------------
def quicksort_comparaciones(A, rng):
    """Comparaciones de quicksort aleatorio (capítulo 8, §2), sin recursión."""
    total, pila = 0, [A]
    while pila:
        X = pila.pop()
        if len(X) <= 1:
            continue
        x = X[rng.randrange(len(X))]
        total += len(X) - 1
        pila.append([a for a in X if a < x])
        pila.append([a for a in X if a > x])
    return total


def main():
    rng = random.Random(3)

    # ------------------------------------------------------------------
    # 1) (a) E[N] = 1/p con un M de éxito exactamente p
    # ------------------------------------------------------------------
    for p in (0.5, 0.2, 0.05):
        M = lambda x, monedas, p=p: monedas.random() < p      # True = objeto correcto
        V = lambda x, o: o
        Ns = [las_vegas(M, V, None, rng)[1] for _ in range(40_000)]
        media = sum(Ns) / len(Ns)
        assert abs(media - 1 / p) < 4 * math.sqrt((1 - p) / p ** 2 / len(Ns)), (p, media)
        for i in (1, 3, 10):                                    # Pr[N > i] = (1 - p)^i
            frac = sum(N > i for N in Ns) / len(Ns)
            assert abs(frac - (1 - p) ** i) < 0.01, (p, i, frac)

    # ------------------------------------------------------------------
    # 2) (a) El error plantado: la misma moneda en cada corrida
    # ------------------------------------------------------------------
    p = 0.3
    M = lambda x, monedas: monedas.random() < p
    V = lambda x, o: o
    colgados = sum(las_vegas_misma_moneda(M, V, None, semilla, tope=50)[0] is None
                   for semilla in range(4000))
    assert abs(colgados / 4000 - (1 - p)) < 0.03
    # con monedas nuevas, 50 corridas fallan solo con probabilidad 0.7^50 ~ 2e-8
    assert all(las_vegas(M, V, None, rng, tope=50)[0] for _ in range(4000))

    # ------------------------------------------------------------------
    # 3) (b) Freivalds: el "no" trae testigo, el "sí" no
    # ------------------------------------------------------------------
    n = 12
    A = [[rng.randint(-5, 5) for _ in range(n)] for _ in range(n)]
    B = [[rng.randint(-5, 5) for _ in range(n)] for _ in range(n)]
    cuenta = [0]
    AB = producto(A, B, cuenta)
    C = [fila[:] for fila in AB]
    C[3][7] += 1                                              # un solo error
    testigo = None
    for _ in range(60):
        r = [rng.randrange(2) for _ in range(n)]
        c = [0]
        if por_vector(A, por_vector(B, r, c), c) != por_vector(C, r, c):
            testigo = r
            break
    assert testigo is not None and testigo[7] == 1            # r_7 = 1 lo delata
    c = [0]
    assert por_vector(A, por_vector(B, testigo, c), c) != por_vector(C, testigo, c)
    assert c[0] == 3 * n * n                                  # comprobar el testigo: 3n^2
    # Si AB = C, ningún r de {0,1}^n distingue: no hay objeto que verificar.
    n_chico = 6
    A6 = [[rng.randint(-3, 3) for _ in range(n_chico)] for _ in range(n_chico)]
    B6 = [[rng.randint(-3, 3) for _ in range(n_chico)] for _ in range(n_chico)]
    C6 = producto(A6, B6, [0])
    assert all(por_vector(A6, por_vector(B6, list(r), [0]), [0]) == por_vector(C6, list(r), [0])
               for r in itertools.product((0, 1), repeat=n_chico))
    # El único verificador determinista conocido para el "sí" es recalcular: n^3
    c = [0]
    assert producto(A, B, c) == AB and c[0] == n ** 3 > 3 * n * n

    # ------------------------------------------------------------------
    # 4) (c) Karger con el verificador de n - 1 flujos
    # ------------------------------------------------------------------
    resumen_c = []
    for nombre, nv, E in (("dos K4 unidos por 2 aristas", 8, dos_k4()),
                          ("ciclo de 8", 8, ciclo(8)),
                          ("dos K5 unidos por un puente", 10, cliques(10))):
        lam = corte_bruto(nv, E)
        contador = [0]
        assert lambda_por_flujos(nv, E, contador) == lam
        costo_verificador = contador[0]                       # T' en aristas examinadas
        Ns, costos = [], []
        for _ in range(400):
            gastado = [0]

            def M(x, monedas):
                gastado[0] += 2 * len(E)                       # barajar + pasada final
                return karger(nv, E, monedas)

            def V(x, corte):
                lam_v = lambda_por_flujos(nv, E, gastado)      # recalcula lambda: O(m^2)
                return len(corte) == lam_v

            corte, N = las_vegas(M, V, None, rng)
            assert len(corte) == lam                           # siempre un corte mínimo
            Ns.append(N)
            costos.append(gastado[0])
        media_N = sum(Ns) / len(Ns)
        assert media_N <= nv * (nv - 1) / 2                   # la cota 1/p del capítulo 15
        media_costo = sum(costos) / len(costos)
        assert media_costo > costo_verificador                # el ciclo cuesta más que V solo
        resumen_c.append((nombre, lam, media_N, nv * (nv - 1) // 2,
                          costo_verificador, media_costo))

    # ------------------------------------------------------------------
    # 5) (d) Las Vegas -> Monte Carlo (cortar en 2T) -> Las Vegas (reiniciar)
    # ------------------------------------------------------------------
    nq = 200
    H = sum(1 / k for k in range(1, nq + 1))
    T = 2 * (nq + 1) * H - 4 * nq                             # E[comparaciones], capítulo 8
    datos = list(range(nq))
    tiempos = [quicksort_comparaciones(datos, rng) for _ in range(20_000)]
    assert abs(sum(tiempos) / len(tiempos) - T) < 0.01 * T
    pasan_2T = sum(x > 2 * T for x in tiempos)
    responde = 1 - pasan_2T / len(tiempos)
    assert responde >= 0.5                                    # Markov; de hecho ~1

    # El reinicio con monedas nuevas: total = sum de min(X_i, 2T) hasta el primer éxito
    def reiniciar(sortear, T):
        total = 0.0
        while True:
            x = sortear()
            if x <= 2 * T:
                return total + x
            total += 2 * T

    totales = [reiniciar(lambda: quicksort_comparaciones(datos, rng), T) for _ in range(3000)]
    assert sum(totales) / len(totales) <= 2 * T <= 4 * T

    # La distribución de dos puntos: 0 con prob 1/2 + d, L con prob 1/2 - d, E[X] = T
    resultados_d = []
    for d in (0.1, 0.01, 0.001):
        L = T / (0.5 - d)
        sortear = lambda d=d, L=L: 0.0 if rng.random() < 0.5 + d else L
        exacto = (2 * T * (0.5 - d)) / (0.5 + d)              # E[min(X, 2T)] / Pr[X <= 2T]
        sim = [reiniciar(sortear, T) for _ in range(60_000)]
        media = sum(sim) / len(sim)
        assert exacto <= 2 * T and abs(media - exacto) < 0.03 * T
        k = 4                                                 # cola exponencial
        assert sum(s > 2 * k * T for s in sim) / len(sim) <= 0.5 ** k + 0.01
        resultados_d.append((d, round(exacto / T, 4), round(media / T, 4)))

    print("ejercicio 3: todo correcto")
    print("  (a) E[N] = 1/p y Pr[N > i] = (1-p)^i medidos para p = 0.5, 0.2, 0.05")
    print(f"      misma moneda en cada corrida: {colgados} de 4000 no terminan (1 - p = 0.7)")
    print(f"  (b) testigo de Freivalds comprobado con {3 * n * n} multiplicaciones;"
          f" recalcular AB: {n ** 3}")
    print("  (c) Karger + verificador por flujos (400 repeticiones por grafo):")
    for nombre, lam, mN, cota, cv, mc in resumen_c:
        print(f"      {nombre:30s} λ={lam}  corridas medias {mN:5.2f} (cota {cota})"
              f"  V solo: {cv} aristas  ciclo: {mc:9.0f}  ({mc / cv:4.1f} veces)")
    print(f"  (d) quicksort n={nq}: T = {T:.1f}; corridas que pasan de 2T: {pasan_2T} de"
          f" {len(tiempos)}; total medio tras reiniciar = {sum(totales) / len(totales) / T:.3f} T")
    print(f"      dos puntos (d, exacto/T, medido/T): {resultados_d}  -> se acerca a 2T, nunca 4T")


if __name__ == "__main__":
    main()
