"""Ejercicio 10 — Tareas unitarias con plazos en $m$ máquinas

Código extraído de ejercicio-10.md, en el mismo orden en que aparece allí.
Ejecutar con:  python ejercicio-10.py
La salida esperada es la de la sección "Salida" de ejercicio-10.md.
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")   # para que la consola de Windows imprima δ, ≤, ⌈⌉...

# ----------------------------------------------------------------------
# Del md, sección: 5. (d) El algoritmo y los dos oráculos
# ----------------------------------------------------------------------

def cabe_conteo(S, d, m, T):
    """(b): N_t(S) <= m t para todo t. O(|S| + T)."""
    cuenta = [0] * (T + 1)
    for i in S:
        cuenta[min(d[i], T)] += 1
    acumulado = 0
    for t in range(1, T + 1):
        acumulado += cuenta[t]
        if acumulado > m * t:
            return False
    return True

def hopcroft_karp(izq, ady):
    """Emparejamiento máximo: izq son los vértices de la izquierda, ady[u] sus vecinos."""
    pareja_u, pareja_v = {u: None for u in izq}, {}
    while True:
        dist, cola = {}, []
        for u in izq:                              # BFS desde los libres
            if pareja_u[u] is None:
                dist[u] = 0
                cola.append(u)
        encontrado, i = False, 0
        while i < len(cola):
            u = cola[i]; i += 1
            for v in ady[u]:
                w = pareja_v.get(v)
                if w is None:
                    encontrado = True
                elif w not in dist:
                    dist[w] = dist[u] + 1
                    cola.append(w)
        if not encontrado:
            return sum(p is not None for p in pareja_u.values())
        def dfs(u):                                # caminos más cortos, disjuntos
            for v in ady[u]:
                w = pareja_v.get(v)
                if w is None or (dist.get(w) == dist[u] + 1 and dfs(w)):
                    pareja_u[u], pareja_v[v] = v, u
                    return True
            dist[u] = None
            return False
        for u in izq:
            if pareja_u[u] is None:
                dfs(u)

def cabe_flujo(S, d, m, T):
    """(a): el emparejamiento máximo entre S y los turnos cubre a S."""
    ady = {i: [(j, tau) for tau in range(1, min(d[i], T) + 1) for j in range(m)] for i in S}
    return hopcroft_karp(list(S), ady) == len(S)

def tareas_m(d, w, m, cabe):
    n = len(d)
    T = -(-n // m)                                  # ⌈n/m⌉
    S = []
    for i in sorted(range(n), key=lambda i: -w[i]):
        if cabe(S + [i], d, m, T):
            S.append(i)
    rechazadas = [i for i in range(n) if i not in S]
    return S, sum(w[i] for i in rechazadas)

# ----------------------------------------------------------------------
# Del md, sección: 6. Casos de prueba
# ----------------------------------------------------------------------

import itertools, random, time

def cabe_bruto(S, d, m):
    """Asignar cada tarea a un instante <= su plazo, con a lo sumo m por instante."""
    S = list(S)
    T = max([min(d[i], len(d)) for i in S], default=0)
    for instantes in itertools.product(range(1, T + 1), repeat=len(S)):
        if all(instantes[k] <= d[i] for k, i in enumerate(S)) and \
           all(instantes.count(tau) <= m for tau in set(instantes)):
            return True
    return not S

def es_matroide(I):
    if frozenset() not in I or any(A - {x} not in I for A in I for x in A):
        return False
    return all(any(A | {e} in I for e in B - A) for A in I for B in I if len(A) < len(B))

rng = random.Random(10)
casos = 0
for _ in range(400):
    n, m = rng.randint(1, 6), rng.randint(1, 3)
    d = [rng.randint(1, n) for _ in range(n)]
    T = -(-n // m)
    for r in range(n + 1):
        for S in itertools.combinations(range(n), r):
            b = cabe_bruto(S, d, m)
            assert cabe_conteo(S, d, m, T) == b == cabe_flujo(S, d, m, T)
            casos += 1
print(f"1) conteo == Hopcroft-Karp == fuerza bruta en {casos} conjuntos")

matroides = 0
for _ in range(300):
    n, m = rng.randint(1, 6), rng.randint(1, 3)
    d = [rng.randint(1, n) for _ in range(n)]
    T = -(-n // m)
    I = {frozenset(S) for r in range(n + 1) for S in itertools.combinations(range(n), r)
         if cabe_conteo(S, d, m, T)}
    matroides += es_matroide(I)
print(f"2) los factibles son matroide en {matroides} de 300 instancias")

def penalizacion_bruta(d, w, m):
    n = len(d)
    mejor = sum(w)
    for r in range(n + 1):
        for S in itertools.combinations(range(n), r):
            if cabe_bruto(S, d, m):
                mejor = min(mejor, sum(w) - sum(w[i] for i in S))
    return mejor

malas = 0
for _ in range(300):
    n, m = rng.randint(1, 6), rng.randint(1, 3)
    d = [rng.randint(1, n) for _ in range(n)]
    w = [rng.randint(1, 50) for _ in range(n)]
    p1 = tareas_m(d, w, m, cabe_conteo)[1]
    p2 = tareas_m(d, w, m, cabe_flujo)[1]
    malas += not (p1 == p2 == penalizacion_bruta(d, w, m))
print(f"3) el goloso con cada oráculo no es óptimo en {malas} de 300")

# 4) el certificado: un ejemplo y el instante que lo prueba
d4, m4 = [1, 1, 1, 2, 2], 2
S4 = [0, 1, 2]
t4 = next(t for t in range(1, 4) if sum(d4[i] <= t for i in S4) > m4 * t)
print(f"4) S = {S4} con plazos {[d4[i] for i in S4]} y m = {m4}: no cabe;"
      f" N_{t4} = {sum(d4[i] <= t4 for i in S4)} > m·{t4} = {m4 * t4}")
assert not cabe_flujo(S4, d4, m4, 3)

# 5) tiempos y tamaño de la red
print(f"\n5) {'n':>5} {'m':>3} {'conteo':>9} {'Hopcroft-Karp':>14} {'aristas de la última red':>25}")
for n, m in ((50, 3), (100, 3), (200, 3), (400, 3)):
    d = [rng.randint(1, n) for _ in range(n)]
    w = [rng.randint(1, 1000) for _ in range(n)]
    t0 = time.perf_counter(); S1, p1 = tareas_m(d, w, m, cabe_conteo); t1 = time.perf_counter() - t0
    t0 = time.perf_counter(); S2, p2 = tareas_m(d, w, m, cabe_flujo); t2 = time.perf_counter() - t0
    assert p1 == p2
    T = -(-n // m)
    E = sum(m * min(d[i], T) for i in S2)
    print(f"   {n:5} {m:3} {t1:8.3f}s {t2:13.3f}s {E:25}")
