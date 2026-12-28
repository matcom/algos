"""Ejercicio 10: tres situaciones del laboratorio, modeladas y medidas.

(a) makespan con 4 servidores y 200 trabajos: LPT, su garantía y cuándo es óptimo;
    qué pasa con m = 200;
(b) un servidor de 8 horas: mochila 0-1, tabla por pesos contra FPTAS;
(c) 12 locales: viajante métrico, Held-Karp exacto contra doble árbol y Christofides;
    qué pasa con 120 locales.

Uso:  python3 ej10_modelos.py
"""
import heapq
import itertools
import math
import random
import time
from functools import lru_cache


# =================================================================== (a) makespan
def lpt(t, m):
    """Capítulo 21, §6: las tareas de mayor a menor, cada una a la máquina menos cargada."""
    cargas = [(0, i) for i in range(m)]
    heapq.heapify(cargas)
    for x in sorted(t, reverse=True):
        c, i = heapq.heappop(cargas)
        heapq.heappush(cargas, (c + x, i))
    return max(c for c, _ in cargas)


def graham(t, m):
    """Capítulo 21, §5: en el orden dado, cada una a la máquina menos cargada."""
    cargas = [0] * m
    for x in t:
        cargas[cargas.index(min(cargas))] += x
    return max(cargas)


def optimo_carga(t, m):
    """Fuerza bruta con simetría rota, para instancias chicas."""
    t = sorted(t, reverse=True)
    mejor = [sum(t)]

    def rec(i, cargas):
        if max(cargas) >= mejor[0]:
            return
        if i == len(t):
            mejor[0] = max(cargas)
            return
        vistos = set()
        for j in range(m):
            if cargas[j] not in vistos:
                vistos.add(cargas[j])
                cargas[j] += t[i]
                rec(i + 1, cargas)
                cargas[j] -= t[i]

    rec(0, [0] * m)
    return mejor[0]


# =================================================================== (b) mochila
def mochila_pesos(p, v, W):
    """Tabla por pesos, O(n W); devuelve (valor, conjunto)."""
    mejor = [0] * (W + 1)
    tomo = []
    for pi, vi in zip(p, v):
        fila = bytearray(W + 1)
        for c in range(W, pi - 1, -1):
            if mejor[c - pi] + vi > mejor[c]:
                mejor[c] = mejor[c - pi] + vi
                fila[c] = 1
        tomo.append(fila)
    S, c = [], max(range(W + 1), key=lambda x: mejor[x])
    c = W
    for i in reversed(range(len(p))):
        if tomo[i][c]:
            S.append(i)
            c -= p[i]
    return mejor[W], S[::-1]


def mochila_bruta(p, v, W):
    return max(sum(vi for vi, b in zip(v, bits) if b)
               for bits in itertools.product((0, 1), repeat=len(p))
               if sum(pi for pi, b in zip(p, bits) if b) <= W)


# =================================================================== (c) viajante
def held_karp(d):
    n = len(d)
    todas = (1 << (n - 1)) - 1
    g = [[math.inf] * n for _ in range(todas + 1)]
    for j in range(1, n):
        g[1 << (j - 1)][j] = d[0][j]
    for S in range(1, todas + 1):
        for j in range(1, n):
            bit = 1 << (j - 1)
            if S & bit and S != bit:
                resto = S ^ bit
                g[S][j] = min(g[resto][i] + d[i][j] for i in range(1, n) if resto >> (i - 1) & 1)
    return min(g[todas][j] + d[j][0] for j in range(1, n))


def prim(d):
    n = len(d)
    en, dist, padre, T = {0}, [d[0][v] for v in range(n)], [0] * n, []
    while len(en) < n:
        v = min((x for x in range(n) if x not in en), key=lambda x: dist[x])
        T.append((padre[v], v))
        en.add(v)
        for x in range(n):
            if x not in en and d[v][x] < dist[x]:
                dist[x], padre[x] = d[v][x], v
    return T


def costo(d, tour):
    return sum(d[tour[i]][tour[(i + 1) % len(tour)]] for i in range(len(tour)))


def preorden(n, arbol):
    vec = [[] for _ in range(n)]
    for u, v in arbol:
        vec[u].append(v)
        vec[v].append(u)
    orden, visto = [], [False] * n

    def bajar(u):
        visto[u] = True
        orden.append(u)
        for v in sorted(vec[u]):
            if not visto[v]:
                bajar(v)
    bajar(0)
    return orden


def doble_arbol(d):
    return preorden(len(d), prim(d))


def emparejamiento_minimo(d, impares):
    @lru_cache(maxsize=None)
    def mejor(libres):
        if libres == 0:
            return 0.0, ()
        i = (libres & -libres).bit_length() - 1
        ops = []
        for j in range(i + 1, len(impares)):
            if libres >> j & 1:
                c, M = mejor(libres & ~(1 << i) & ~(1 << j))
                ops.append((c + d[impares[i]][impares[j]], M + ((impares[i], impares[j]),)))
        return min(ops)
    return mejor((1 << len(impares)) - 1)[1]


def euleriano(n, aristas):
    vec = [[] for _ in range(n)]
    for k, (u, v) in enumerate(aristas):
        vec[u].append((v, k))
        vec[v].append((u, k))
    usada, pila, circ = [False] * len(aristas), [0], []
    while pila:
        u = pila[-1]
        while vec[u] and usada[vec[u][-1][1]]:
            vec[u].pop()
        if vec[u]:
            v, k = vec[u].pop()
            usada[k] = True
            pila.append(v)
        else:
            circ.append(pila.pop())
    return circ


def christofides(d):
    n, T = len(d), prim(d)
    grado = [0] * n
    for u, v in T:
        grado[u] += 1
        grado[v] += 1
    impares = [v for v in range(n) if grado[v] % 2]
    M = emparejamiento_minimo(d, impares)
    visto, tour = set(), []
    for v in euleriano(n, T + list(M)):
        if v not in visto:
            visto.add(v)
            tour.append(v)
    return tour


def plano(n, rng):
    P = [(rng.random(), rng.random()) for _ in range(n)]
    return [[math.dist(a, b) for b in P] for a in P]


if __name__ == "__main__":
    rng = random.Random(10)

    # ---------------- (a)
    print("(a) makespan, m = 4 servidores")
    t_ej = [9, 7, 6, 5, 5, 4, 4, 3, 2]
    for _ in range(300):
        n = rng.randint(1, 9)
        t = [rng.randint(1, 20) for _ in range(n)]
        m = rng.randint(2, 4)
        o = optimo_carga(t, m)
        assert lpt(t, m) <= (4 / 3 - 1 / (3 * m)) * o + 1e-9 and graham(t, m) <= (2 - 1 / m) * o + 1e-9
    print("    300 instancias chicas: LPT <= (4/3 - 1/3m) OPT y Graham <= (2 - 1/m) OPT")
    m = 4
    ajustada = [7, 7, 6, 6, 5, 5, 4, 4, 4]                # la de Graham para m = 4: 2m+1 tareas
    print(f"    instancia ajustada {ajustada}: LPT {lpt(ajustada, m)}, óptimo {optimo_carga(ajustada, m)}, "
          f"razón {lpt(ajustada, m) / optimo_carga(ajustada, m):.4f}, cota {4 / 3 - 1 / 12:.4f}")
    assert lpt(ajustada, m) == 15 and optimo_carga(ajustada, m) == 12
    optimos = tot = 0
    peor = 0.0
    for _ in range(1000):
        t = [rng.randint(5, 180) for _ in range(200)]    # minutos
        cota = max(max(t), math.ceil(sum(t) / m))        # cota inferior: max t_j y T/m
        l = lpt(t, m)
        assert l >= cota
        optimos += l == cota
        peor = max(peor, l / cota)
        tot += l
    print(f"    1000 noches de 200 trabajos (5 a 180 min): LPT igual a la cota inferior en {optimos} "
          f"(óptimo certificado); peor razón LPT/cota {peor:.5f}; garantía {4 / 3 - 1 / 12:.4f}")
    t = [rng.randint(5, 180) for _ in range(200)]
    print(f"    una noche: T/m = {sum(t) / m:.1f} min, Graham en el orden dado {graham(t, m)}, LPT {lpt(t, m)}")
    print("    PTAS con m fijo (m^k asignaciones, k = m(q-1), q = ceil(1/eps)):")
    for q in (2, 3, 4, 10):
        k = m * (q - 1)
        print(f"      eps = 1/{q}: k = {k}, m^k = {float(m ** k):.2g}, garantía {1 + (1 - 1 / m) / q:.3f}")
    print("    con m = 200:")
    t = [rng.randint(5, 180) for _ in range(200)]
    print(f"      200 trabajos: óptimo = mayor duración = {max(t)}, LPT {lpt(t, 200)}")
    assert lpt(t, 200) == max(t)
    t = [rng.randint(5, 180) for _ in range(5000)]
    cota = max(max(t), math.ceil(sum(t) / 200))
    t0 = time.perf_counter()
    l = lpt(t, 200)
    print(f"      5000 trabajos: cota {cota}, LPT {l} (razón {l / cota:.4f}) en {time.perf_counter() - t0:.3f} s; "
          f"garantía {4 / 3 - 1 / 600:.4f}")
    k = 200 * (2 - 1)
    print(f"      PTAS con m fijo y eps = 1/2: m^k = 200^{k} = 10^{k * math.log10(200):.0f} asignaciones")

    # ---------------- (b)
    print("\n(b) un servidor, 8 horas = 480 minutos: mochila 0-1")
    for _ in range(300):
        n = rng.randint(1, 9)
        p = [rng.randint(1, 20) for _ in range(n)]
        v = [rng.randint(1, 30) for _ in range(n)]
        W = rng.randint(1, sum(p))
        val, S = mochila_pesos(p, v, W)
        assert val == mochila_bruta(p, v, W) and sum(p[i] for i in S) <= W and sum(v[i] for i in S) == val
    print("    300 instancias chicas: la tabla por pesos coincide con la fuerza bruta (valor y conjunto)")
    n, W = 200, 480
    p = [rng.randint(10, 240) for _ in range(n)]
    v = [rng.randint(1, 100) for _ in range(n)]
    t0 = time.perf_counter()
    val, S = mochila_pesos(p, v, W)
    dt = time.perf_counter() - t0
    print(f"    {n} trabajos, W = {W}: valor {val}, {len(S)} trabajos, {sum(p[i] for i in S)} min, "
          f"{n * (W + 1)} celdas, {dt:.3f} s")
    vmax = max(v)
    for k in (10, 100):
        vr = [(vi * n * k) // vmax for vi in v]
        print(f"    FPTAS con eps = 1/{k}: tabla de {n * (sum(vr) + 1):,} celdas (la exacta: {n * (W + 1):,})")
    Wseg = 480 * 60
    pseg = [x * 60 for x in p]
    t0 = time.perf_counter()
    valseg, _ = mochila_pesos(pseg, v, Wseg)
    print(f"    mismos trabajos en segundos (W = {Wseg}): valor {valseg} (igual: {valseg == val}), "
          f"{n * (Wseg + 1):,} celdas, {time.perf_counter() - t0:.2f} s")
    assert valseg == val

    # ---------------- (c)
    print("\n(c) el técnico y los locales: viajante métrico")
    razones_d, razones_c = [], []
    for _ in range(60):
        d = plano(rng.randint(8, 12), rng)
        o = held_karp(d)
        rd, rc = costo(d, doble_arbol(d)) / o, costo(d, christofides(d)) / o
        assert 1 - 1e-9 <= rd <= 2 + 1e-9 and 1 - 1e-9 <= rc <= 1.5 + 1e-9
        razones_d.append(rd)
        razones_c.append(rc)
    print(f"    60 instancias de 8 a 12 locales en el plano: razón sobre el óptimo exacto")
    print(f"      doble árbol:  promedio {sum(razones_d) / 60:.3f}, peor {max(razones_d):.3f}  (garantía 2)")
    print(f"      Christofides: promedio {sum(razones_c) / 60:.3f}, peor {max(razones_c):.3f}  (garantía 1,5)")
    print("    Held-Karp, tiempo y operaciones 2^(n-1) n^2 (n = número de locales):")
    for n in (8, 10, 12, 14, 16):
        d = plano(n, rng)
        t0 = time.perf_counter()
        held_karp(d)
        print(f"      n = {n:>3}: {time.perf_counter() - t0:8.3f} s   {2 ** (n - 1) * n * n:>12,} operaciones")
    n = 120
    ops = 2 ** (n - 1) * n * n
    anios = ops / 1e9 / 3600 / 24 / 365
    print(f"      n = 120: {ops:.2e} operaciones; a 10^9 por segundo, {anios:.1e} años")
    print(f"      Christofides con Edmonds: O(n^3) = {120 ** 3:,} operaciones")
