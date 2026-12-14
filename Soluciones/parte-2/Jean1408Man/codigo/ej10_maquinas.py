"""Ejercicio 10: tareas unitarias con plazos y penalizaciones en m máquinas iguales.

* La factibilidad de un conjunto S es un emparejamiento entre tareas y turnos
  (máquina, instante) que cubre a S.
* Tres oráculos de factibilidad:
    - cabe_conteo:  N_t(S) <= m t para todo t (el Lema 3 generalizado), O(n);
    - cabe_hk:      Hopcroft-Karp sobre la red bipartita tareas-turnos;
    - cabe_bruta:   prueba asignaciones a turnos por retroceso (solo n chico).
* El goloso del matroide minimiza la penalización con cualquiera de los dos primeros.
* cabe_error: el oráculo incremental que solo mira el plazo de la tarea nueva; falla.

Uso:  python3 ej10_maquinas.py
"""
import itertools
import math
import random
import time
from collections import deque


def horizonte(n, m):
    """Plazos mayores que ceil(n/m) no cambian nada: N_t <= n <= m t desde ahí."""
    return max(1, math.ceil(n / m))


def recortar(d, m):
    D = horizonte(len(d), m)
    return [min(x, D) for x in d], D


# ---------------------------------------------------------------- oráculo por conteo
def cabe_conteo(S, d, m, D, cuenta=None):
    """N_t(S) <= m t para t = 1..D. Cuesta |S| + D pasos."""
    c = [0] * (D + 1)
    for i in S:
        c[d[i]] += 1
    acumulado = 0
    if cuenta is not None:
        cuenta[0] += len(S) + D
    for t in range(1, D + 1):
        acumulado += c[t]
        if acumulado > m * t:
            return False
    return True


# ------------------------------------------------- oráculo por emparejamiento (HK)
def red(S, d, m):
    """Lado izquierdo: las tareas de S. Lado derecho: los turnos (j, t), numerados
    (t - 1) m + j. La tarea i es vecina de todos los turnos con t <= d_i."""
    return [list(range(m * d[i])) for i in S]


def hopcroft_karp(ady, R, cuenta=None):
    """Emparejamiento máximo de un bipartito con lado izquierdo 0..L-1 (listas ady) y
    derecho 0..R-1. Es Dinic sobre la red unitaria: BFS por niveles y búsquedas en
    profundidad con puntero. Devuelve (tamaño, pareja_izq). cuenta[0] suma las
    aristas examinadas."""
    L = len(ady)
    INF = float("inf")
    par_i, par_d = [-1] * L, [-1] * R
    tam = 0
    examinadas = 0
    while True:
        # BFS desde los libres de la izquierda, alternando arista libre / de pareja.
        dist = [INF] * L
        q = deque()
        for u in range(L):
            if par_i[u] < 0:
                dist[u] = 0
                q.append(u)
        hallado = False
        while q:
            u = q.popleft()
            for v in ady[u]:
                examinadas += 1
                w = par_d[v]
                if w < 0:
                    hallado = True
                elif dist[w] == INF:
                    dist[w] = dist[u] + 1
                    q.append(w)
        if not hallado:
            break
        # DFS iterativo con puntero por vértice (cada arista se mira una vez por fase).
        ptr = [0] * L
        for raiz in range(L):
            if par_i[raiz] >= 0:
                continue
            pila, camino = [raiz], []
            while pila:
                u = pila[-1]
                if ptr[u] == len(ady[u]):
                    dist[u] = INF          # callejón sin salida en esta fase
                    pila.pop()
                    if camino:
                        camino.pop()
                    continue
                v = ady[u][ptr[u]]
                ptr[u] += 1
                examinadas += 1
                w = par_d[v]
                if w < 0:                  # turno libre: aumentar por el camino
                    camino.append(v)
                    for x, y in zip(pila, camino):
                        par_i[x], par_d[y] = y, x
                    tam += 1
                    break
                if dist[w] == dist[u] + 1:
                    pila.append(w)
                    camino.append(v)
    if cuenta is not None:
        cuenta[0] += examinadas
    return tam, par_i


def cabe_hk(S, d, m, D, cuenta=None):
    tam, _ = hopcroft_karp(red(S, d, m), m * D, cuenta)
    return tam == len(S)


# ---------------------------------------------------------- oráculo por fuerza bruta
def cabe_bruta(S, d, m, D):
    """Retroceso: a cada tarea (de plazo menor a mayor) un turno (j, t) libre con t <= d_i.
    No usa el conteo: prueba los turnos uno por uno."""
    orden = sorted(S, key=lambda i: d[i])
    libre = [[True] * m for _ in range(D + 1)]

    def poner(k):
        if k == len(orden):
            return True
        i = orden[k]
        for t in range(1, d[i] + 1):
            for j in range(m):
                if libre[t][j]:
                    libre[t][j] = False
                    if poner(k + 1):
                        return True
                    libre[t][j] = True
        return False

    return poner(0)


# ------------------------------------------------------------------ error plantado
def cabe_error(S, d, m, D, cuenta=None):
    """Solo comprueba el plazo de la última tarea agregada: N_{d_x}(S) <= m d_x."""
    x = S[-1]
    return sum(1 for i in S if d[i] <= d[x]) <= m * d[x]


# --------------------------------------------------------------------- el goloso
def goloso(d, w, m, oraculo, cuenta=None):
    """Recorre las tareas de mayor a menor penalización y agrega las que caben."""
    d, D = recortar(d, m)
    S = []
    for i in sorted(range(len(d)), key=lambda i: -w[i]):
        if oraculo(S + [i], d, m, D, cuenta):
            S.append(i)
    return S


def horario(S, d, m):
    """Por plazo creciente: la posición p (desde 1) va al instante ceil(p / m), máquina
    (p - 1) mod m. Devuelve {tarea: (máquina, instante)} y comprueba los plazos."""
    asig = {}
    for p, i in enumerate(sorted(S, key=lambda i: d[i]), 1):
        j, t = (p - 1) % m, (p - 1) // m + 1
        assert t <= d[i], "una tarea del conjunto llega tarde"
        asig[i] = (j, t)
    return asig


def horario_hk(S, d, m):
    """El horario que sale del emparejamiento: el turno (t - 1) m + j es (j, t)."""
    tam, par = hopcroft_karp(red(S, d, m), m * horizonte(len(d), m))
    assert tam == len(S)
    asig = {S[k]: (v % m, v // m + 1) for k, v in enumerate(par)}
    usados = list(asig.values())
    assert len(set(usados)) == len(usados)
    assert all(asig[i][1] <= d[i] for i in S)
    return asig


def penalizacion(S, w):
    return sum(w) - sum(w[i] for i in S)


def penalizacion_minima_bruta(d, w, m):
    """Recorre todos los subconjuntos, decide cada uno por fuerza bruta, y devuelve
    la menor penalización de un conjunto que se puede atender a tiempo."""
    d, D = recortar(d, m)
    n = len(d)
    mejor = 0
    for r in range(n + 1):
        for C in itertools.combinations(range(n), r):
            if cabe_bruta(list(C), d, m, D):
                mejor = max(mejor, sum(w[i] for i in C))
    return sum(w) - mejor


# ----------------------------------------------------------------------- pruebas
def instancia(rng, n, m, plazo_max=None):
    plazo_max = plazo_max or max(1, math.ceil(n / m) + 1)
    return ([rng.randint(1, plazo_max) for _ in range(n)],
            [rng.randint(1, 60) for _ in range(n)])


def probar(rng):
    # 1. Los tres oráculos coinciden en conjuntos al azar.
    for _ in range(4000):
        n, m = rng.randint(1, 9), rng.randint(1, 4)
        d, D = recortar(instancia(rng, n, m)[0], m)
        S = [i for i in range(n) if rng.random() < 0.7]
        a, b, c = cabe_conteo(S, d, m, D), cabe_hk(S, d, m, D), cabe_bruta(S, d, m, D)
        assert a == b == c, (d, m, S)
        if a:
            horario(S, d, m)
            horario_hk(S, d, m)
    # 2. El goloso con los dos oráculos da la penalización mínima de la fuerza bruta.
    for _ in range(1500):
        n, m = rng.randint(1, 8), rng.randint(1, 3)
        d, w = instancia(rng, n, m)
        opt = penalizacion_minima_bruta(d, w, m)
        for oraculo in (cabe_conteo, cabe_hk):
            S = goloso(d, w, m, oraculo)
            assert penalizacion(S, w) == opt, (d, w, m)
            horario(S, recortar(d, m)[0], m)
    # 3. Intercambio (I3) comprobado en conjuntos al azar.
    for _ in range(2000):
        n, m = rng.randint(2, 9), rng.randint(1, 3)
        d, D = recortar(instancia(rng, n, m)[0], m)
        A = [i for i in range(n) if rng.random() < 0.4 and True]
        B = [i for i in range(n) if rng.random() < 0.6]
        if cabe_conteo(A, d, m, D) and cabe_conteo(B, d, m, D) and len(A) < len(B):
            assert any(cabe_conteo(A + [x], d, m, D) for x in B if x not in A)


def menor_contraejemplo(m):
    """La instancia más chica (n, luego plazos) con m máquinas donde el goloso con el
    oráculo con error no es óptimo."""
    for n in range(1, 8):
        if True:
            D = horizonte(n, m)
            for d in itertools.product(range(1, D + 1), repeat=n):
                w = list(range(n, 0, -1))       # pesos distintos, ya ordenados
                S = goloso(list(d), w, m, cabe_error)
                if penalizacion(S, w) != penalizacion_minima_bruta(list(d), w, m):
                    return list(d), w, m, S
    return None


def medir(rng):
    filas = []
    for n in (25, 50, 100, 200, 400):
        m = 4
        d, w = instancia(rng, n, m, plazo_max=horizonte(n, m))
        c1, c2 = [0], [0]
        t0 = time.perf_counter()
        S1 = goloso(d, w, m, cabe_conteo, c1)
        t1 = time.perf_counter()
        if n <= 200:
            S2 = goloso(d, w, m, cabe_hk, c2)
            t2 = time.perf_counter()
            assert penalizacion(S1, w) == penalizacion(S2, w)
            hk_tot, hk_seg = c2[0], t2 - t1
        else:
            hk_tot = hk_seg = float("nan")
        filas.append((n, m, c1[0], t1 - t0, hk_tot, hk_seg))
    return filas


def miles(x):
    return "-" if x != x else f"{x:,.0f}".replace(",", " ")


if __name__ == "__main__":
    rng = random.Random(10)
    probar(rng)
    print("pruebas: todas pasan (4000 conjuntos con los tres oráculos, 1500 instancias "
          "del goloso contra fuerza bruta, 2000 pruebas de intercambio)\n")

    d = [1, 1, 1, 2, 3, 2, 2]
    w = [70, 60, 50, 40, 30, 20, 10]
    m = 2
    dr, D = recortar(d, m)
    print(f"ejemplo: m = {m}, plazos {d}, penalizaciones {w}, horizonte ceil(7/2) = {D}")
    S = []
    for i in sorted(range(len(d)), key=lambda i: -w[i]):
        prueba = S + [i]
        N = [sum(1 for k in prueba if dr[k] <= t) for t in range(1, D + 1)]
        ok = cabe_conteo(prueba, dr, m, D)
        print(f"  tarea {i + 1} (plazo {d[i]}, w = {w[i]}): N_1..N_{D} = {N} contra "
              f"{[m * t for t in range(1, D + 1)]} -> {'entra' if ok else 'se rechaza'}")
        if ok:
            S = prueba
    asig = horario(S, dr, m)
    print(f"  elegidas {sorted(i + 1 for i in S)}, penalización {penalizacion(S, w)}, "
          f"fuerza bruta {penalizacion_minima_bruta(d, w, m)}")
    for t in range(1, max(t for _, t in asig.values()) + 1):
        print(f"  instante {t}: " + ", ".join(f"máquina {j + 1} -> tarea {i + 1}"
                                              for i, (j, tt) in sorted(asig.items(), key=lambda x: x[1])
                                              if tt == t))
    print()

    malas, total = 0, 0
    r2 = random.Random(7)
    for _ in range(2000):
        n, mm = r2.randint(1, 8), r2.randint(1, 3)
        dd, ww = instancia(r2, n, mm)
        total += 1
        malas += penalizacion(goloso(dd, ww, mm, cabe_error), ww) != penalizacion_minima_bruta(dd, ww, mm)
    print(f"error plantado (solo mira el plazo de la tarea nueva): no óptimo en {malas} de {total}")
    for mm in (1, 2):
        print(f"  menor contraejemplo con m = {mm} (plazos, penalizaciones, m, elegidas): "
              f"{menor_contraejemplo(mm)}")
    print()

    print(f"{'n':>4} {'m':>2} {'pasos conteo':>13} {'s conteo':>9} {'aristas HK':>12} {'s HK':>8}")
    for n, m, c1, s1, c2, s2 in medir(random.Random(3)):
        s2t = "-" if s2 != s2 else f"{s2:.2f}"
        print(f"{n:>4} {m:>2} {miles(c1):>13} {s1:>9.4f} {miles(c2):>12} {s2t:>8}")
