"""Ejercicio 5: el emparejamiento que tiene Dinic después de p fases.

* dinic_fases: Dinic sobre la red bipartita s -> X -> Y -> t (capacidades 1) que se
  detiene después de p fases y devuelve el emparejamiento y la distancia de cada fase.
* emparejamiento_maximo: oráculo independiente (caminos de aumento uno por uno, Kuhn).
* j_minimo: aristas de M en un camino de aumento más corto, por BFS alternante sobre el
  grafo, sin usar la red de flujo.
* probar: en miles de grafos al azar comprueba (a) maximal tras la fase 1,
  (b) |M| >= j/(j+1) |M*|, (c) distancias impares que suben de 2 en 2 y
  |M| >= p/(p+1) |M*| tras p fases.

Uso:  python3 ej05_dinic_fases.py
"""
import random
from collections import deque
from fractions import Fraction

INF = float("inf")


# ---------- Dinic, como en la red bipartita: aristas en el orden de la lista ----------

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


def red_bipartita(L, R, aristas_xy, orden_s=None):
    """s = 0, x -> 1 + x, y -> 1 + L + y, t = L + R + 1."""
    n = L + R + 2
    A = [(0, 1 + x, 1) for x in (orden_s if orden_s is not None else range(L))]
    A += [(1 + x, 1 + L + y, 1) for x, y in aristas_xy]
    A += [(1 + L + y, n - 1, 1) for y in range(R)]
    return n, A


def dinic_fases(L, R, aristas_xy, p=None, orden_s=None, tamanos=None):
    """Corre a lo sumo p fases (todas si p es None). Devuelve (M, distancias).
    Si se da la lista tamanos, le agrega |M| al terminar cada fase."""
    n, A = red_bipartita(L, R, aristas_xy, orden_s)
    ady, hacia, cap = red(n, A)
    s, t = 0, n - 1
    distancias = []
    while p is None or len(distancias) < p:
        nivel = niveles(ady, hacia, cap, s)
        if nivel[t] < 0:
            break
        distancias.append(nivel[t])
        it = [0] * n
        while empujar(s, INF, t, ady, hacia, cap, nivel, it) > 0:
            pass
        if tamanos is not None:
            tamanos.append(sum(1 for e in ady[s] if cap[e] == 0 and e % 2 == 0))
    M = set()
    for k, (u, v, _) in enumerate(A):
        if 1 <= u <= L and v > L and cap[2 * k] == 0:
            M.add((u - 1, v - 1 - L))
    return M, distancias


# ---------- oráculos independientes de la red de flujo ----------

def emparejamiento_maximo(L, R, aristas_xy):
    vec = [[] for _ in range(L)]
    for x, y in aristas_xy:
        vec[x].append(y)
    de_y = [-1] * R

    def aumentar(x, visto):
        for y in vec[x]:
            if not visto[y]:
                visto[y] = True
                if de_y[y] < 0 or aumentar(de_y[y], visto):
                    de_y[y] = x
                    return True
        return False

    return sum(aumentar(x, [False] * R) for x in range(L))


def es_emparejamiento(M):
    return len({x for x, _ in M}) == len(M) == len({y for _, y in M})


def es_maximal(aristas_xy, M):
    xs, ys = {x for x, _ in M}, {y for _, y in M}
    return all(x in xs or y in ys for x, y in aristas_xy)


def j_minimo(L, R, aristas_xy, M):
    """Mínimo número de aristas de M en un camino de aumento (None si no hay)."""
    pareja_x = {x: y for x, y in M}
    pareja_y = {y: x for x, y in M}
    vec = [[] for _ in range(L)]
    for x, y in aristas_xy:
        vec[x].append(y)
    dist = {x: 0 for x in range(L) if x not in pareja_x}     # x libres, 0 aristas de M
    cola = deque(dist)
    while cola:
        x = cola.popleft()
        for y in vec[x]:
            if pareja_x.get(x) == y:
                continue
            if y not in pareja_y:
                return dist[x]
            x2 = pareja_y[y]
            if x2 not in dist:
                dist[x2] = dist[x] + 1
                cola.append(x2)
    return None


# Instancia (encontrada por búsqueda al azar y reducida a mano de aristas sobrantes) donde
# la cota se alcanza a la vez tras la fase 1 (1/2) y tras la fase 2 (2/3).
AJUSTADA_P2 = (6, 6, [(1, 1), (2, 2), (5, 1), (1, 4), (2, 5), (3, 0), (1, 3), (5, 2), (0, 1),
                      (4, 0), (3, 4)], [3, 1, 2, 5, 0, 4])


def grafo_al_azar(rng, L, R, prob):
    E = [(x, y) for x in range(L) for y in range(R) if rng.random() < prob]
    rng.shuffle(E)
    orden = list(range(L))
    rng.shuffle(orden)
    return E, orden


def escalera(m):
    """x_i ~ y_i y x_i ~ y_{i-1} (este primero); x_0 último en la lista de s."""
    E = []
    for i in range(m):
        if i > 0:
            E.append((i, i - 1))
        E.append((i, i))
    return E, list(range(1, m)) + [0]


def goloso_sin_pesos(aristas_xy):
    """El goloso de la intersección de dos matroides con todos los pesos iguales:
    recorre las aristas en orden y toma la que no choca."""
    xs, ys, M = set(), set(), set()
    for x, y in aristas_xy:
        if x not in xs and y not in ys:
            M.add((x, y)); xs.add(x); ys.add(y)
    return M


# ---------- pruebas ----------

def probar(rng, casos=4000):
    peor = {}           # p -> menor |M|/|M*| visto tras p fases (sin terminar)
    for _ in range(casos):
        L, R = rng.randint(1, 9), rng.randint(1, 9)
        E, orden = grafo_al_azar(rng, L, R, rng.choice([0.15, 0.3, 0.5]))
        opt = emparejamiento_maximo(L, R, E)
        _, todas = dinic_fases(L, R, E, None, orden)
        assert all(d % 2 == 1 for d in todas), todas                   # paridad
        assert all(b >= a + 2 for a, b in zip(todas, todas[1:])), todas  # suben de 2 en 2
        for p in range(1, len(todas) + 1):
            M, _ = dinic_fases(L, R, E, p, orden)
            assert es_emparejamiento(M) and all(e in set(E) for e in M)
            if p == 1:
                assert es_maximal(E, M)                                  # (a)
                assert 2 * len(M) >= opt
            j = j_minimo(L, R, E, M)
            if j is None:
                assert len(M) == opt
            else:
                assert len(M) * (j + 1) >= j * opt                       # (b)
                assert j >= p                                            # (c), paridad
            assert len(M) * (p + 1) >= p * opt                           # (c)
            if len(M) < opt:
                r = Fraction(len(M), opt)
                peor[p] = min(peor.get(p, r), r)
        M, _ = dinic_fases(L, R, E, None, orden)
        assert len(M) == opt
    return peor


def buscar_ajustado(rng, p, intentos):
    """Busca una instancia donde, tras p fases, |M| = p/(p+1) |M*|."""
    for _ in range(intentos):
        L, R = rng.randint(p + 1, 2 * p + 3), rng.randint(p + 1, 2 * p + 3)
        E, orden = grafo_al_azar(rng, L, R, rng.choice([0.2, 0.3, 0.4]))
        M, ds = dinic_fases(L, R, E, p, orden)
        opt = emparejamiento_maximo(L, R, E)
        if len(ds) == p and len(M) * (p + 1) == p * opt:
            return L, R, E, orden, M, opt, ds
    return None


def curva_grande(n=2000, semilla=55):
    """(p, |M|/|M*|, distancia de la fase p) en un grafo al azar grande."""
    import sys
    sys.setrecursionlimit(100000)
    rng = random.Random(semilla)
    E = list({(rng.randrange(n), rng.randrange(n)) for _ in range(3 * n)})
    rng.shuffle(E)
    opt = emparejamiento_maximo(n, n, E)
    tam = []
    _, ds = dinic_fases(n, n, E, tamanos=tam)
    assert tam[-1] == opt
    return [(p + 1, tam[p] / opt, ds[p]) for p in range(len(ds))]


if __name__ == "__main__":
    rng = random.Random(5)
    peor = probar(rng)
    print("pruebas: 4000 grafos al azar, todas pasan "
          "(maximal tras la fase 1, j/(j+1), p/(p+1), distancias impares de 2 en 2)\n")

    print("Menor |M|/|M*| visto tras p fases (cuando Dinic aún no terminó):")
    print(f"{'p':>3} {'menor visto':>12} {'cota p/(p+1)':>13}")
    for p in sorted(peor):
        print(f"{p:>3} {str(peor[p]):>12} {str(Fraction(p, p + 1)):>13}")
    print()

    print("(a) El caso que alcanza 1/2: aristas x0y0, x0y1, x1y0, x0 primero en todo")
    E = [(0, 0), (0, 1), (1, 0)]
    M, ds = dinic_fases(2, 2, E, 1)
    print(f"  tras la fase 1: M = {sorted(M)}, |M| = {len(M)}, |M*| = "
          f"{emparejamiento_maximo(2, 2, E)}, maximal: {es_maximal(E, M)}")
    G = goloso_sin_pesos(E)
    print(f"  goloso con pesos iguales, mismo orden: {sorted(G)}, |M| = {len(G)}\n")

    print("(b) Escaleras: tras la fase 1, j = m - 1 y |M| = j/(j+1) |M*| exactamente")
    print(f"{'m':>4} {'|M|':>5} {'|M*|':>5} {'j':>3} {'j/(j+1)':>8} {'fases en total':>15}")
    for m in (2, 3, 4, 6, 10, 50):
        E, orden = escalera(m)
        M, _ = dinic_fases(m, m, E, 1, orden)
        j = j_minimo(m, m, E, M)
        _, todas = dinic_fases(m, m, E, None, orden)
        opt = emparejamiento_maximo(m, m, E)
        assert len(M) * (j + 1) == j * opt
        print(f"{m:>4} {len(M):>5} {opt:>5} {j:>3} {str(Fraction(j, j + 1)):>8} {len(todas):>15}")
    print()

    print("(c) Instancia donde la cota se alcanza tras la fase 1 y tras la fase 2:")
    L, R, E, orden = AJUSTADA_P2
    opt = emparejamiento_maximo(L, R, E)
    print(f"  |X| = {L}, |Y| = {R}, aristas en orden: {E}, orden de s: {orden}")
    for p in (1, 2):
        M, ds = dinic_fases(L, R, E, p, orden)
        j = j_minimo(L, R, E, M)
        assert len(M) * (p + 1) == p * opt and j == p
        print(f"  tras {p} fase(s): M = {sorted(M)}, |M| = {len(M)}, |M*| = {opt}, "
              f"j = {j}, cota {p}/{p + 1}")
    intentos = 100000
    r = buscar_ajustado(random.Random(53), 3, intentos)
    print(f"  p = 3: {'ninguna' if r is None else 'una'} en {intentos} grafos al azar chicos")
    print()

    print("Grafos grandes al azar (|X| = |Y| = 2000, 6000 sorteos de arista): |M|/|M*| tras p fases")
    print(f"{'p':>3} {'|M|/|M*|':>9} {'cota p/(p+1)':>13} {'distancia':>10}")
    for p, r, d in curva_grande():
        print(f"{p:>3} {r:>9.4f} {p / (p + 1):>13.4f} {d:>10}")
