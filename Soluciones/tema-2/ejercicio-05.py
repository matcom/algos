"""
ejercicio-05: Dinic sobre la red bipartita, parado despues de p fases
=====================================================================

Implementa lo que pide el ejercicio 5 (capitulos 10 y 13).

  - `Red` y `fase`: la red del capitulo 13, seccion 12 (fuente s -> X -> Y -> sumidero t,
    todo de capacidad 1) y UNA fase de Dinic (BFS de niveles + flujo bloqueante con
    puntero de arista actual).
  - `dinic_por_fases`: corre p fases y guarda el emparejamiento despues de cada una.
  - (a) `es_maximal`, `goloso_maximal`: despues de la fase 1 el emparejamiento es maximal.
  - (b) `camino_aumento_mas_corto`: el j del enunciado, calculado SIN flujos (BFS
        alternante), para comprobar |M| >= j/(j+1) |M*| y la relacion d = 2j + 3.
  - (c) comprobacion de d_i >= 2i + 1 y de |M_p| >= p/(p+1) |M*|, y una familia
        de escaleras donde la fraccion se alcanza (cuando hay muchas copias).

Se corre con:  python3 ejercicio-05.py
"""

import random
import time
from collections import deque


# ----------------------------------------------------------------------------
# La red del capitulo 13, seccion 12, y una fase de Dinic
# ----------------------------------------------------------------------------

class Red:
    """Red bipartita unitaria. Vertices: s = 0, x = 1 + x, y = 1 + L + y, t = n - 1.
    El arco 2i va de u a v con capacidad 1 y su gemela 2i + 1 (de v a u) empieza
    en 0; la gemela de e es e ^ 1."""

    def __init__(self, L, R, aristas, orden_s=None):
        self.L, self.R, self.aristas = L, R, aristas
        self.n = L + R + 2
        self.s, self.t = 0, self.n - 1
        self.dest, self.cap = [], []
        self.ady = [[] for _ in range(self.n)]
        for x in (orden_s if orden_s is not None else range(L)):
            self._arco(self.s, 1 + x)
        self.id_arista = []                      # arco de cada arista (x, y)
        for x, y in aristas:
            self.id_arista.append(len(self.dest))
            self._arco(1 + x, 1 + L + y)
        for y in range(R):
            self._arco(1 + L + y, self.t)

    def _arco(self, u, v):
        self.ady[u].append(len(self.dest)); self.dest.append(v); self.cap.append(1)
        self.ady[v].append(len(self.dest)); self.dest.append(u); self.cap.append(0)

    def niveles(self):
        nivel = [-1] * self.n
        nivel[self.s] = 0
        cola = deque([self.s])
        while cola:
            u = cola.popleft()
            for e in self.ady[u]:
                if self.cap[e] > 0 and nivel[self.dest[e]] < 0:
                    nivel[self.dest[e]] = nivel[u] + 1
                    cola.append(self.dest[e])
        return nivel

    def distancia(self):
        """Distancia de s a t en la residual (None si t no es alcanzable)."""
        d = self.niveles()[self.t]
        return d if d >= 0 else None

    def emparejamiento(self):
        """Las aristas (x, y) con flujo 1."""
        return [a for a, e in zip(self.aristas, self.id_arista) if self.cap[e] == 0]


def fase(red):
    """Una fase de Dinic: niveles y flujo bloqueante. Devuelve (distancia, empujado),
    o None si t ya no es alcanzable. DFS iterativa con puntero de arista actual."""
    nivel = red.niveles()
    if nivel[red.t] < 0:
        return None
    ady, dest, cap = red.ady, red.dest, red.cap
    it = [0] * red.n
    total = 0
    camino = []                                  # arcos del camino actual desde s
    u = red.s
    while True:
        if u == red.t:                           # hay camino: mandar el cuello
            cuello = min(cap[e] for e in camino)
            for e in camino:
                cap[e] -= cuello
                cap[e ^ 1] += cuello
            total += cuello
            camino.clear()
            u = red.s
            continue
        while it[u] < len(ady[u]):
            e = ady[u][it[u]]
            if cap[e] > 0 and nivel[dest[e]] == nivel[u] + 1:
                break
            it[u] += 1                           # no es de nivel o esta saturada
        else:                                    # callejon sin salida
            if u == red.s:
                return nivel[red.t], total
            e = camino.pop()
            u = dest[e ^ 1]
            it[u] += 1                           # por esa arista no se llega a t
            continue
        camino.append(e)
        u = dest[e]


def dinic_por_fases(L, R, aristas, orden_s=None, max_fases=None):
    """Corre Dinic fase por fase (todas, o solo `max_fases`).
    Devuelve (red, traza), con traza[i] = (d_i, |M| despues de la fase i + 1)."""
    red = Red(L, R, aristas, orden_s)
    traza = []
    while max_fases is None or len(traza) < max_fases:
        r = fase(red)
        if r is None:
            break
        traza.append((r[0], len(red.emparejamiento())))
    return red, traza


# ----------------------------------------------------------------------------
# Oraculos independientes de los flujos
# ----------------------------------------------------------------------------

def maximo_kuhn(L, R, aristas):
    """|M*| con el algoritmo de caminos de aumento de Kuhn (DFS, sin flujos)."""
    ady = [[] for _ in range(L)]
    for x, y in aristas:
        ady[x].append(y)
    par = [-1] * R

    def aumentar(x, visto):
        for y in ady[x]:
            if y not in visto:
                visto.add(y)
                if par[y] < 0 or aumentar(par[y], visto):
                    par[y] = x
                    return True
        return False

    return sum(aumentar(x, set()) for x in range(L))


def camino_aumento_mas_corto(L, R, aristas, M):
    """El j del enunciado: cuantas aristas de M tiene un camino de aumento mas
    corto (alternante, de un x libre a un y libre). None si no hay ninguno.
    BFS sobre los x; cada paso por una arista de M sube el nivel en 1."""
    par_y = {y: x for x, y in M}
    libre_x = set(range(L)) - {x for x, _ in M}
    ady = [[] for _ in range(L)]
    for x, y in aristas:
        ady[x].append(y)
    nivel = {x: 0 for x in libre_x}
    cola = deque(sorted(libre_x))
    while cola:
        x = cola.popleft()
        for y in ady[x]:
            if y not in par_y:                   # y libre: camino de aumento
                return nivel[x]
            x2 = par_y[y]                        # y esta emparejado: volver por su arista
            if x2 not in nivel:
                nivel[x2] = nivel[x] + 1
                cola.append(x2)
    return None


def es_emparejamiento(M):
    return (len({x for x, _ in M}) == len(M) and len({y for _, y in M}) == len(M))


def es_maximal(aristas, M):
    """Ninguna arista del grafo tiene sus dos extremos libres."""
    xs, ys = {x for x, _ in M}, {y for _, y in M}
    return all(x in xs or y in ys for x, y in aristas)


def goloso_maximal(aristas):
    """El goloso del capitulo 10, seccion 10, con pesos iguales: recorrer las
    aristas y tomar la que tiene los dos extremos libres."""
    M, xs, ys = [], set(), set()
    for x, y in aristas:
        if x not in xs and y not in ys:
            M.append((x, y)); xs.add(x); ys.add(y)
    return M


# ----------------------------------------------------------------------------
# Generadores
# ----------------------------------------------------------------------------

def bipartito_aleatorio(rng, L, R, prob):
    return [(x, y) for x in range(L) for y in range(R) if rng.random() < prob]


def escaleras(tamanos):
    """Una escalera x1 y1 ... xm ym por cada m de `tamanos` (capitulo 13, seccion 12):
    x_i es vecino de y_{i-1} (primero en su lista) y de y_i; x_1 va ultimo en la
    lista de s. La fase 1 deja libres a x_1 y a y_m, y el unico camino de aumento
    recorre la escalera entera: se completa en la fase m."""
    aristas, orden_s, base = [], [], 0
    for m in tamanos:
        xs = list(range(base, base + m))
        orden_s += xs[1:] + xs[:1]
        for i in range(m):
            if i > 0:
                aristas.append((base + i, base + i - 1))
            aristas.append((base + i, base + i))
        base += m
    return base, base, aristas, orden_s


# ----------------------------------------------------------------------------
# Pruebas
# ----------------------------------------------------------------------------

def prueba_a():
    print("(a) Despues de la fase 1, M es maximal")
    rng = random.Random(1)
    peor, N = 1.0, 0
    for _ in range(2000):
        L, R = rng.randint(1, 10), rng.randint(1, 10)
        E = bipartito_aleatorio(rng, L, R, rng.choice([0.1, 0.2, 0.4]))
        if not E:
            continue
        N += 1
        red, _ = dinic_por_fases(L, R, E, max_fases=1)
        M = red.emparejamiento()
        assert es_emparejamiento(M) and es_maximal(E, M)
        opt = maximo_kuhn(L, R, E)
        assert 2 * len(M) >= opt                   # |M| >= |M*| / 2
        peor = min(peor, len(M) / opt)
    print(f"    {N} grafos: siempre maximal y |M| >= |M*|/2; peor razon vista {peor:.3f}")

    # la mitad se alcanza: camino de 3 aristas, con el orden de la lista malo
    E = [(1, 0), (1, 1), (0, 0)]
    red, _ = dinic_por_fases(2, 2, E, orden_s=[1, 0], max_fases=1)
    print(f"    camino de 3 aristas: fase 1 -> {len(red.emparejamiento())}, "
          f"optimo {maximo_kuhn(2, 2, E)}  (goloso: {len(goloso_maximal(E))})")

    # la fase 1 hace lo mismo que un goloso: mismo tamano con el orden de las listas
    iguales = total = 0
    for _ in range(500):
        L, R = rng.randint(1, 10), rng.randint(1, 10)
        E = bipartito_aleatorio(rng, L, R, 0.3)
        if not E:
            continue
        total += 1
        red, _ = dinic_por_fases(L, R, E, max_fases=1)
        orden_x = sorted(E)                         # s lista x en orden, cada x sus y en orden
        iguales += len(red.emparejamiento()) == len(goloso_maximal(orden_x))
    print(f"    fase 1 == goloso por filas (x en orden, y en orden): {iguales}/{total} grafos")


def prueba_b():
    print("\n(b) |M| >= j/(j+1) |M*|, con j calculado por BFS alternante")
    rng = random.Random(2)
    verificaciones = 0
    for _ in range(1500):
        L, R = rng.randint(2, 14), rng.randint(2, 14)
        E = bipartito_aleatorio(rng, L, R, rng.choice([0.08, 0.15, 0.3]))
        if not E:
            continue
        opt = maximo_kuhn(L, R, E)
        red = Red(L, R, E, orden_s=rng.sample(range(L), L))
        while True:
            M = red.emparejamiento()
            j = camino_aumento_mas_corto(L, R, E, M)
            d = red.distancia()
            assert (j is None) == (d is None)       # hay camino de aumento <=> t alcanzable
            if j is None:
                assert len(M) == opt                # sin camino de aumento: es maximo
                break
            assert d == 2 * j + 3                   # distancia en la residual = 2j + 3
            assert (j + 1) * len(M) >= j * opt      # la cota del enunciado
            verificaciones += 1
            fase(red)
    print(f"    {verificaciones} emparejamientos intermedios: d = 2j + 3 y la cota se cumple")


def prueba_c():
    print("\n(c) Despues de p fases: d >= 2p + 3 y |M| >= p/(p+1) |M*|")
    rng = random.Random(3)
    peor = {}                                       # p -> peor razon vista
    N = 0
    for _ in range(3000):
        L, R = rng.randint(2, 16), rng.randint(2, 16)
        E = bipartito_aleatorio(rng, L, R, rng.choice([0.08, 0.15, 0.3]))
        if not E:
            continue
        N += 1
        opt = maximo_kuhn(L, R, E)
        red, traza = dinic_por_fases(L, R, E, orden_s=rng.sample(range(L), L))
        for i, (d, _) in enumerate(traza, start=1):
            assert d >= 2 * i + 1                   # distancia de la fase i
            assert d % 2 == 1                       # y siempre impar
        for p, (_, tam) in enumerate(traza, start=1):
            assert (p + 1) * tam >= p * opt         # |M_p| >= p/(p+1) |M*|
            peor[p] = min(peor.get(p, 1.0), tam / opt)
    print(f"    {N} grafos: las distancias son impares y d_i >= 2i + 1")
    print(f"    {'p':>3} {'p/(p+1)':>8} {'peor razon vista':>17}")
    for p in sorted(peor):
        if p <= 4:
            print(f"    {p:>3} {p / (p + 1):>8.3f} {peor[p]:>17.3f}")

    print("\n    La fraccion se alcanza: escaleras 2..p mas c copias de la escalera p + 1")
    print(f"    {'p':>3} {'c':>5} {'|M_p|':>6} {'|M*|':>6} {'razon':>7} {'p/(p+1)':>8}")
    for p in (1, 2, 3, 4):
        for c in (1, 10, 100):
            tamanos = list(range(2, p + 1)) + [p + 1] * c
            L, R, E, orden = escaleras(tamanos)
            red, traza = dinic_por_fases(L, R, E, orden, max_fases=p)
            opt = maximo_kuhn(L, R, E)
            tam = traza[-1][1]
            assert (p + 1) * tam >= p * opt
            if c in (1, 100):
                print(f"    {p:>3} {c:>5} {tam:>6} {opt:>6} {tam / opt:>7.3f} {p / (p + 1):>8.3f}")


def prueba_costo():
    print("\nCosto: p fases cuestan O(p E); la 'aproximacion' sale casi gratis")
    rng = random.Random(4)
    L = R = 30000
    E = [(x, rng.randrange(R)) for x in range(L) for _ in range(4)]
    E = sorted(set(E))
    opt = maximo_kuhn_rapido(L, R, E)
    print(f"    L = R = {L}, |E| = {len(E)}, |M*| = {opt}")
    print(f"    {'fases':>6} {'segundos':>9} {'|M|/|M*|':>9} {'cota p/(p+1)':>13}")
    for p in (1, 2, 3, 5, None):
        t0 = time.perf_counter()
        red, traza = dinic_por_fases(L, R, E, max_fases=p)
        dt = time.perf_counter() - t0
        etiqueta = p if p is not None else f"{len(traza)} (todas)"
        cota = f"{p / (p + 1):.3f}" if p is not None else "1.000"
        print(f"    {str(etiqueta):>6} {dt:>9.2f} {len(red.emparejamiento()) / opt:>9.3f} {cota:>13}")


def maximo_kuhn_rapido(L, R, aristas):
    """|M*| para el grafo grande: se usa Dinic completo (ya comprobado contra Kuhn)."""
    red, _ = dinic_por_fases(L, R, aristas)
    return len(red.emparejamiento())


def prueba_dinic_completo():
    print("Dinic completo contra Kuhn en 1000 grafos bipartitos")
    rng = random.Random(5)
    for _ in range(1000):
        L, R = rng.randint(1, 12), rng.randint(1, 12)
        E = bipartito_aleatorio(rng, L, R, rng.choice([0.1, 0.25, 0.5]))
        red, _ = dinic_por_fases(L, R, E)
        assert len(red.emparejamiento()) == maximo_kuhn(L, R, E)
    print("    siempre igual")


if __name__ == "__main__":
    prueba_dinic_completo()
    prueba_a()
    prueba_b()
    prueba_c()
    prueba_costo()
