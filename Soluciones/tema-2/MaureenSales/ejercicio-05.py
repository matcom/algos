"""Ejercicio 5 — Lo que garantiza Dinic si se detiene antes en un emparejamiento

Código extraído de ejercicio-05.md, en el mismo orden en que aparece allí.
Ejecutar con:  python ejercicio-05.py
La salida esperada es la de la sección "Salida" de ejercicio-05.md.
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")   # para que la consola de Windows imprima δ, ≤, ⌈⌉...

# ----------------------------------------------------------------------
# Del md, sección: 5. Casos de prueba
# ----------------------------------------------------------------------

import random
from collections import deque

INF = float("inf")

def red(n, aristas):
    """Aristas e y e^1 = su inversa. Devuelve listas de adyacencia, destino y capacidad."""
    ady, hacia, cap = [[] for _ in range(n)], [], []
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

def dinic_por_fases(L, R, aristas_xy, orden_s=None):
    """Emparejamiento (como conjunto de pares) y distancia al empezar cada fase."""
    n, s, t = L + R + 2, 0, L + R + 1
    A = [(s, 1 + x, 1) for x in (orden_s or range(L))]
    primera = len(A)
    A += [(1 + x, 1 + L + y, 1) for x, y in aristas_xy]
    A += [(1 + L + y, t, 1) for y in range(R)]
    ady, hacia, cap = red(n, A)
    fases = []
    while True:
        nivel = niveles(ady, hacia, cap, s)
        if nivel[t] < 0:
            return fases
        it = [0] * n
        while empujar(s, INF, t, ady, hacia, cap, nivel, it) > 0:
            pass
        M = {aristas_xy[k] for k in range(len(aristas_xy)) if cap[2 * (primera + k)] == 0}
        fases.append((nivel[t], M))

import itertools

def es_emparejamiento(M):
    xs, ys = [x for x, _ in M], [y for _, y in M]
    return len(xs) == len(set(xs)) and len(ys) == len(set(ys))

def es_maximal(M, aristas_xy):
    xs, ys = {x for x, _ in M}, {y for _, y in M}
    return all(x in xs or y in ys for x, y in aristas_xy)

def maximo_bruto(aristas_xy):
    for k in range(len(aristas_xy), -1, -1):
        if any(es_emparejamiento(C) for C in itertools.combinations(aristas_xy, k)):
            return k

def j_mas_corto(M, L, R, aristas_xy):
    """Aristas de M en un camino de aumento más corto (None si M es máximo)."""
    pareja_y = {y: x for x, y in M}
    libres_x = [x for x in range(L) if x not in {a for a, _ in M}]
    vecinos = {x: [y for a, y in aristas_xy if a == x] for x in range(L)}
    dist = {x: 0 for x in libres_x}              # dist[x] = aristas de M usadas para llegar a x
    cola = deque(libres_x)
    while cola:
        x = cola.popleft()
        for y in vecinos[x]:
            if (x, y) in M:
                continue
            if y not in pareja_y:
                return dist[x]                   # BFS: el primero que se encuentra es el más corto
            x2 = pareja_y[y]
            if x2 not in dist:
                dist[x2] = dist[x] + 1
                cola.append(x2)
    return None

def bipartito_al_azar(rng, L, R, p):
    return [(x, y) for x in range(L) for y in range(R) if rng.random() < p]

rng = random.Random(5)
grafos = fases_vistas = 0
peor_b, peor_c = INF, INF
for _ in range(400):
    L, R = rng.randint(1, 6), rng.randint(1, 6)
    E = bipartito_al_azar(rng, L, R, rng.choice([0.3, 0.5]))
    rng.shuffle(E)
    if not E:
        continue
    fases = dinic_por_fases(L, R, E)
    opt = maximo_bruto(E)
    assert len(fases[-1][1]) == opt
    assert es_maximal(fases[0][1], E)                                   # (a)
    ds = [d for d, _ in fases]
    assert ds[0] == 3 and all(d % 2 == 1 for d in ds)                   # paridad
    assert all(b >= a + 2 for a, b in zip(ds, ds[1:]))                  # suben de a 2
    for p, (_, M) in enumerate(fases, start=1):
        j = j_mas_corto(M, L, R, E)
        if j is not None:
            assert len(M) * (j + 1) >= j * opt                          # (b)
            peor_b = min(peor_b, len(M) * (j + 1) / (j * opt))
        assert len(M) * (p + 1) >= p * opt                              # (c)
        peor_c = min(peor_c, len(M) * (p + 1) / (p * opt))
        fases_vistas += 1
    grafos += 1
print(f"{grafos} grafos bipartitos chicos, {fases_vistas} fases: maximal tras la primera,")
print(f"  distancias impares que suben de a 2, y las cotas (b) y (c) en cada fase")
print(f"  menor |M| / cota: (b) {peor_b:.3f}   (c) {peor_c:.3f}   (1.000 = se alcanza)")

# grafos más grandes: el máximo es el de la última fase
print(f"\n{'L=R':>5} {'fases':>6} {'distancias':>22} {'|M| tras cada fase / |M*|':>40}")
for n in (30, 100, 300):
    E = bipartito_al_azar(rng, n, n, 3 / n)
    fases = dinic_por_fases(n, n, E)
    opt = len(fases[-1][1])
    for p, (_, M) in enumerate(fases, start=1):
        assert len(M) * (p + 1) >= p * opt
    print(f"{n:5} {len(fases):6} {str([d for d, _ in fases]):>22} "
          f"{' '.join(f'{len(M) / opt:.3f}' for _, M in fases):>40}")

def escalera(m):
    aristas, orden_s = [], list(range(1, m)) + [0]        # x_1 al final de la lista de s
    for i in range(m):
        if i > 0:
            aristas.append((i, i - 1))                      # primero y_{i-1}
        aristas.append((i, i))
    return m, m, aristas, orden_s

print(f"\n{'m':>3} {'|M| tras fase 1':>16} {'j':>3} {'j/(j+1)·|M*|':>13} {'fases':>6}")
for m in (2, 3, 5, 10):
    L, R, E, orden = escalera(m)
    fases = dinic_por_fases(L, R, E, orden)
    M1 = fases[0][1]
    j = j_mas_corto(M1, L, R, E)
    print(f"{m:3} {len(M1):16} {j:3} {j / (j + 1) * m:13.2f} {len(fases):6}")
    assert len(M1) == m - 1 == j
