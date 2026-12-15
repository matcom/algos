"""Ejercicio 6: Christofides con las distancias del camino más corto d*.

* (a) d* es métrica (comprobada en instancias al azar).
* (b) con cuatro ciudades, una ejecución permitida por los empates cuyo recorrido,
  medido con d, cuesta 7 contra un óptimo de 4 (7 > 1,5 * 4); búsqueda exhaustiva.
* (c) si se permiten visitas repetidas, el costo en d* de la salida es el de un paseo
  cerrado real en d, y vale a lo sumo 3/2 del mejor paseo cerrado.

Uso:  python3 ej06_christofides.py
"""
import heapq
import itertools
import math
import random
from functools import lru_cache


def minimos(d):
    """Floyd-Warshall: d*(u, v) = costo del camino más corto con las distancias d."""
    n = len(d)
    s = [fila[:] for fila in d]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                s[i][j] = min(s[i][j], s[i][k] + s[k][j])
    return s


def costo(d, tour):
    n = len(tour)
    return sum(d[tour[i]][tour[(i + 1) % n]] for i in range(n))


def optimo_tour(d):
    n = len(d)
    return min(costo(d, (0,) + p) for p in itertools.permutations(range(1, n)))


def matriz(n, pesos):
    """pesos: dict (u, v) -> d(u, v) con u < v."""
    return [[0 if i == j else pesos[(min(i, j), max(i, j))] for j in range(n)] for i in range(n)]


# ---------- todas las ejecuciones de Christofides con d* ----------
def arboles_minimos(ds):
    n = len(ds)
    pares = list(itertools.combinations(range(n), 2))
    mejor, res = None, []
    for T in itertools.combinations(pares, n - 1):
        padre = list(range(n))

        def f(x):
            while padre[x] != x:
                x = padre[x]
            return x

        ok = True
        for u, v in T:
            a, b = f(u), f(v)
            if a == b:
                ok = False
                break
            padre[a] = b
        if not ok:
            continue
        c = sum(ds[u][v] for u, v in T)
        if mejor is None or c < mejor:
            mejor, res = c, [T]
        elif c == mejor:
            res.append(T)
    return res


def emparejamientos_minimos(ds, impares):
    def todos(libres):
        if not libres:
            yield ()
            return
        a = libres[0]
        for b in libres[1:]:
            resto = [x for x in libres if x not in (a, b)]
            for m in todos(resto):
                yield ((a, b),) + m

    ms = list(todos(list(impares)))
    costos = [sum(ds[u][v] for u, v in m) for m in ms]
    return [m for m, c in zip(ms, costos) if c == min(costos)]


def circuitos_eulerianos(aristas, inicio=0):
    m = len(aristas)
    res = set()

    def rec(u, usadas, camino):
        if len(camino) == m + 1:
            if camino[-1] == camino[0]:
                res.add(tuple(camino))
            return
        for i, (a, b) in enumerate(aristas):
            if i in usadas:
                continue
            if a == u:
                rec(b, usadas | {i}, camino + [b])
            elif b == u:
                rec(a, usadas | {i}, camino + [a])

    rec(inicio, frozenset(), [inicio])
    return res


def atajos(circuito):
    visto = []
    for v in circuito[:-1]:
        if v not in visto:
            visto.append(v)
    return tuple(visto)


def ejecuciones(ds):
    """Todas las salidas posibles de Christofides con d*: (tour, árbol, emparejamiento, circuito)."""
    n = len(ds)
    salida = []
    for T in arboles_minimos(ds):
        grado = [0] * n
        for u, v in T:
            grado[u] += 1
            grado[v] += 1
        impares = [v for v in range(n) if grado[v] % 2]
        for M in emparejamientos_minimos(ds, impares):
            for c in sorted(circuitos_eulerianos(list(T) + list(M))):
                salida.append((atajos(c), T, M, c))
    return salida


# ---------- (c) mejor paseo cerrado que visita todas las ciudades ----------
def mejor_paseo_cerrado(d):
    """Dijkstra sobre estados (ciudades visitadas, ciudad actual) con las distancias d
    originales: no usa d*, así que es independiente de la afirmación que se prueba."""
    n = len(d)
    lleno = (1 << n) - 1
    dist = {(1, 0): 0}
    cola = [(0, 1, 0)]
    while cola:
        c, mask, u = heapq.heappop(cola)
        if dist.get((mask, u), math.inf) < c:
            continue
        if mask == lleno and u == 0:
            return c
        for v in range(n):
            if v != u:
                nm, nc = mask | (1 << v), c + d[u][v]
                if nc < dist.get((nm, v), math.inf):
                    dist[(nm, v)] = nc
                    heapq.heappush(cola, (nc, nm, v))
    return None


def aleatoria(n, rng, tope=9):
    return matriz(n, {(i, j): rng.randint(1, tope) for i, j in itertools.combinations(range(n), 2)})


if __name__ == "__main__":
    rng = random.Random(6)

    # (a)
    for _ in range(500):
        n = rng.randint(2, 8)
        d = aleatoria(n, rng)
        s = minimos(d)
        for i, j, k in itertools.product(range(n), repeat=3):
            assert s[i][j] <= s[i][k] + s[k][j]
        assert all(s[i][j] == s[j][i] and s[i][j] <= d[i][j] and (s[i][j] > 0) == (i != j)
                   for i in range(n) for j in range(n))
    print("(a) d* es simétrica, <= d, positiva fuera de la diagonal y cumple la desigualdad triangular "
          "en 500 matrices (n <= 8)\n")

    # (b) búsqueda exhaustiva en cuatro ciudades
    pares = list(itertools.combinations(range(4), 2))
    hallados = []
    for vals in itertools.product(range(1, 6), repeat=6):
        d = matriz(4, dict(zip(pares, vals)))
        ds = minimos(d)
        opt = optimo_tour(d)
        peor = max(costo(d, t[0]) for t in ejecuciones(ds))
        if 2 * peor > 3 * opt:
            hallados.append((max(vals), sum(vals), vals, opt, peor))
    hallados.sort()
    print(f"(b) pesos en 1..5 sobre las 6 aristas de 4 ciudades: {len(hallados)} instancias admiten una ejecución "
          f"con costo > 3/2 del óptimo")
    print("    las menores:", hallados[0], "...")
    assert hallados[0][2] == (1, 1, 1, 1, 1, 4)

    pesos = dict(zip(pares, (1, 1, 1, 1, 1, 4)))                    # d(2,3) = 4, el resto vale 1
    d = matriz(4, pesos)
    ds = minimos(d)
    print("\n    la instancia: d(2,3) = 4 y las otras cinco distancias valen 1")
    print("    d  =", d)
    print("    d* =", ds, "  (d*(2,3) = 2, por la ciudad 0 o la 1)")
    opt = optimo_tour(d)
    mejores = [t for t in itertools.permutations(range(1, 4)) if costo(d, (0,) + t) == opt]
    print(f"    óptimo con d: {opt} (recorridos {[(0,) + t for t in mejores]}); con d*: {optimo_tour(ds)}")
    ej = ejecuciones(ds)
    costos = sorted({(costo(d, t[0]), costo(ds, t[0])) for t in ej})
    print(f"    {len(ej)} ejecuciones posibles; pares (costo en d, costo en d*): {costos}")
    malo = max(ej, key=lambda t: costo(d, t[0]))
    tour, T, M, c = malo
    print(f"    ejecución mala: árbol {T}, emparejamiento {M}, circuito {c}, recorrido {tour}")
    print(f"    costo en d* = {costo(ds, tour)} <= 3/2 * {optimo_tour(ds)} = {1.5 * optimo_tour(ds)};  "
          f"costo en d = {costo(d, tour)} > 3/2 * {opt} = {1.5 * opt}")
    assert costo(d, tour) == 7 and opt == 4 and costo(ds, tour) <= 1.5 * optimo_tour(ds)
    for t in ej:
        assert costo(ds, t[0]) <= 1.5 * optimo_tour(ds)               # lo que sí vale: la razón se cumple en d*

    print("\n    con d(2,3) = M, la peor ejecución (el óptimo sigue siendo 4):")
    for Mc in (4, 5, 8, 20, 100):
        dM = matriz(4, {**pesos, (2, 3): Mc})
        dsM = minimos(dM)
        peorM = max(costo(dM, t[0]) for t in ejecuciones(dsM))
        assert optimo_tour(dM) == 4 and peorM == 3 + Mc
        print(f"      M = {Mc:>3}: costo {peorM:>3}, razón {peorM / 4:.2f}")

    # (c) paseo cerrado
    peor_razon = 0.0
    for _ in range(300):
        n = rng.randint(3, 6)
        d = aleatoria(n, rng)
        ds = minimos(d)
        paseo = mejor_paseo_cerrado(d)
        assert optimo_tour(ds) == paseo                                  # OPT* = mejor paseo cerrado
        assert paseo <= optimo_tour(d)
        if n <= 5:
            for t in ejecuciones(ds):
                assert costo(ds, t[0]) <= 1.5 * paseo + 1e-9
                peor_razon = max(peor_razon, costo(ds, t[0]) / paseo)
    print(f"\n(c) 300 matrices (n entre 3 y 6): el mejor paseo cerrado (Dijkstra sobre estados, con d) "
          f"es igual al mejor recorrido con d*; peor razón de toda ejecución: {peor_razon:.3f} <= 1,5")
