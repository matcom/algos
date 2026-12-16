"""Ejercicio 5: Dinic como emparejamiento bipartito (cap. 13, §12) y qué garantiza tras p fases.

Las funciones `red`, `niveles`, `empujar`, `empujar_roto` y `dinic` son las del capítulo 13
(§2, §8, §10), copiadas sin cambios salvo que `dinic` devuelve también, por fase, una copia
de las capacidades residuales (ya la guardaba la traza del libro).  Lo demás (la red
bipartita, los emparejamientos, la residual, los caminos de aumento, los oráculos) es nuevo.

Convenciones: los vértices de X son 0..L-1 y los de Y son 0..R-1 (en la red, 1+x y 1+L+y);
una arista del grafo es el par (x, y); un emparejamiento es un conjunto de pares.
Se corre con `python ejercicio_05.py` y escribe el informe de las cuentas.
"""
from __future__ import annotations

import itertools
import random
import sys
from collections import deque

sys.setrecursionlimit(10000)
INF = float("inf")


# --------------------------------------------------------------------------- #
# Del capítulo 13, copiado tal cual
# --------------------------------------------------------------------------- #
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
    """Manda hasta x unidades de u a t por el grafo de niveles."""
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
                return y              # el puntero se queda: a e le puede sobrar
        it[u] += 1                    # e no sirve más en esta fase
    return 0


def empujar_roto(u, x, t, ady, hacia, cap, nivel, it):
    """El error plantado de la §10: avanza el puntero aunque a la arista le sobre capacidad."""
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


def dinic(n, aristas, s, t, empujar=empujar, traza=None):
    R = red(n, aristas)
    ady, hacia, cap = R
    total = 0
    while True:
        nivel = niveles(ady, hacia, cap, s)
        if nivel[t] < 0:
            return total, R
        antes, it, fase = cap[:], [0] * n, 0
        while (y := empujar(s, INF, t, ady, hacia, cap, nivel, it)) > 0:
            fase += y
        total += fase
        if traza is not None:
            traza.append((nivel[t], fase, nivel, antes, cap[:]))


def red_bipartita(L, R, aristas_xy, orden_s=None):
    n = L + R + 2
    A = [(0, 1 + x, 1) for x in (orden_s or range(L))]
    A += [(1 + x, 1 + L + y, 1) for x, y in aristas_xy]
    A += [(1 + L + y, n - 1, 1) for y in range(R)]
    return n, A


# --------------------------------------------------------------------------- #
# Dinic fase por fase sobre la red bipartita
# --------------------------------------------------------------------------- #
def emparejamiento_de(cap, L, aristas_xy):
    """El emparejamiento que codifica el flujo: las aristas x->y con flujo 1.
    La arista k del grafo es la arista L + k de la red, en la posición 2(L + k) de `cap`."""
    return frozenset(par for k, par in enumerate(aristas_xy) if cap[2 * (L + k)] == 0)


class TrazaAcotada(list):
    """La traza de `dinic`, que además vigila el corolario del Lema 3: a lo sumo V - 1 fases.
    Si una variante rota no termina, falla con un mensaje en lugar de colgarse."""

    def __init__(self, n):
        super().__init__()
        self.n = n

    def append(self, x):
        super().append(x)
        assert len(self) <= self.n - 1, "más de V-1 fases: la distancia no sube y Dinic no termina"


def fases(L, R, aristas_xy, orden_s=None, empujar=empujar):
    """Lista de fases de Dinic: (distancia al empezar, valor tras la fase, emparejamiento tras la fase)."""
    n, A = red_bipartita(L, R, aristas_xy, orden_s)
    traza = TrazaAcotada(n)
    dinic(n, A, 0, n - 1, empujar=empujar, traza=traza)
    return [(d, None, emparejamiento_de(cap_despues, L, aristas_xy))
            for d, _, _, _, cap_despues in traza]


def fases_con_valor(L, R, aristas_xy, orden_s=None, empujar=empujar):
    """Igual, pero el segundo campo es |M| tras la fase."""
    return [(d, len(M), M) for d, _, M in fases(L, R, aristas_xy, orden_s, empujar)]


# --------------------------------------------------------------------------- #
# Emparejamientos: propiedades y oráculos
# --------------------------------------------------------------------------- #
def es_emparejamiento(M):
    xs = [x for x, _ in M]
    ys = [y for _, y in M]
    return len(set(xs)) == len(xs) and len(set(ys)) == len(ys)


def es_maximal(M, aristas_xy):
    """Ninguna arista del grafo tiene sus dos extremos libres."""
    xs = {x for x, _ in M}
    ys = {y for _, y in M}
    return all(x in xs or y in ys for x, y in aristas_xy)


def maximo_kuhn(L, R, aristas_xy):
    """Oráculo: emparejamiento máximo por caminos de aumento (algoritmo de Kuhn)."""
    vecinos = [[] for _ in range(L)]
    for x, y in aristas_xy:
        vecinos[x].append(y)
    mate_y = [-1] * R

    def intentar(x, visto):
        for y in vecinos[x]:
            if y in visto:
                continue
            visto.add(y)
            if mate_y[y] < 0 or intentar(mate_y[y], visto):
                mate_y[y] = x
                return True
        return False

    for x in range(L):
        intentar(x, set())
    return frozenset((x, y) for y, x in enumerate(mate_y) if x >= 0)


def maximo_bruto(L, R, aristas_xy):
    """Oráculo para grafos chicos: tamaño del mayor emparejamiento mirando todos los subconjuntos."""
    mejor = 0
    for k in range(len(aristas_xy), 0, -1):
        if k <= mejor:
            break
        for sub in itertools.combinations(aristas_xy, k):
            if es_emparejamiento(sub):
                return k
    return mejor


def goloso(aristas_en_orden):
    """El goloso del cap. 10 sin pesos: agrega la arista si sigue siendo emparejamiento."""
    M, xs, ys = set(), set(), set()
    for x, y in aristas_en_orden:
        if x not in xs and y not in ys:
            M.add((x, y)); xs.add(x); ys.add(y)
    return frozenset(M)


def goloso_ponderado(aristas, w):
    """El goloso del cap. 10, §10: por peso decreciente, desempata por el orden de la lista."""
    orden = sorted(range(len(aristas)), key=lambda i: -w[i])
    M, xs, ys, peso = set(), set(), set(), 0
    for i in orden:
        x, y = aristas[i]
        if x not in xs and y not in ys:
            M.add((x, y)); xs.add(x); ys.add(y); peso += w[i]
    return peso


def optimo_ponderado_bruto(aristas, w):
    mejor = 0
    for k in range(1, len(aristas) + 1):
        for sub in itertools.combinations(range(len(aristas)), k):
            if es_emparejamiento([aristas[i] for i in sub]):
                mejor = max(mejor, sum(w[i] for i in sub))
    return mejor


def goloso_primer_vecino_libre(L, aristas_xy, orden_s=None):
    """Lo que hace la fase 1 de Dinic: cada x, en el orden de la lista de s, toma su primer vecino libre."""
    vecinos = [[] for _ in range(L)]
    for x, y in aristas_xy:
        vecinos[x].append(y)
    M, ys = set(), set()
    for x in (orden_s or range(L)):
        for y in vecinos[x]:
            if y not in ys:
                M.add((x, y)); ys.add(y)
                break
    return frozenset(M)


# --------------------------------------------------------------------------- #
# Caminos de aumento más cortos: j
# --------------------------------------------------------------------------- #
def j_de(L, R, aristas_xy, M):
    """Número de aristas de M en un camino de aumento más corto, o None si M es máximo.

    BFS por capas de x: un x libre está en la capa 0; desde x se baja por una arista que NO
    es de M a un y; si y está libre se encontró el camino, y si no se sube por la arista de M
    de y a su pareja, que queda una capa más abajo.  La capa es el número de aristas de M usadas."""
    mate_x = dict(M)
    mate_y = {y: x for x, y in M}
    vecinos = [[] for _ in range(L)]
    for x, y in aristas_xy:
        vecinos[x].append(y)
    capa = {x: 0 for x in range(L) if x not in mate_x}
    cola = deque(capa)
    while cola:
        x = cola.popleft()
        for y in vecinos[x]:
            if mate_x.get(x) == y:
                continue
            if y not in mate_y:
                return capa[x]
            x2 = mate_y[y]
            if x2 not in capa:
                capa[x2] = capa[x] + 1
                cola.append(x2)
    return None


# --------------------------------------------------------------------------- #
# La residual de un emparejamiento, el Lema 5, el Lema 6 y la descomposición en caminos
# --------------------------------------------------------------------------- #
def residual_de(L, R, aristas_xy, M):
    """Aristas (u, v, 1) de la red residual del flujo que codifica M, sobre la red bipartita
    (fuente 0, X = 1..L, Y = L+1..L+R, sumidero L+R+1).  Cada arista de la red deja exactamente
    una arista residual: (u, v) si su flujo es 0 y (v, u) si es 1."""
    n, A = red_bipartita(L, R, aristas_xy)
    xs = {x for x, _ in M}
    ys = {y for _, y in M}
    res = []
    for u, v, _ in A:
        if u == 0:
            lleno = (v - 1) in xs
        elif v == n - 1:
            lleno = (u - 1 - L) in ys
        else:
            lleno = (u - 1, v - 1 - L) in M
        res.append((v, u, 1) if lleno else (u, v, 1))
    return n, res


def es_unitaria(n, aristas, s, t):
    """Definición de red unitaria de la §12: capacidades 1, sin antiparalelas y cada vértice
    interno con una sola arista de entrada o una sola de salida."""
    if any(c != 1 for _, _, c in aristas):
        return False
    pares = {(u, v) for u, v, _ in aristas}
    if len(pares) != len(aristas) or any((v, u) in pares for u, v in pares):
        return False
    for v in range(n):
        if v in (s, t):
            continue
        entran = sum(1 for _, b, _ in aristas if b == v)
        salen = sum(1 for a, _, _ in aristas if a == v)
        if entran > 1 and salen > 1:
            return False
    return True


def flujo_maximo_residual(L, R, aristas_xy, M):
    """Flujo máximo de G_f (Lema 6 dice que vale |M*| - |M|), con el dinic del capítulo, y sus caminos."""
    n, res = residual_de(L, R, aristas_xy, M)
    valor, Rf = dinic(n, res, 0, n - 1, traza=TrazaAcotada(n))
    flujo = [Rf[2][2 * i + 1] for i in range(len(res))]       # lo que tiene la gemela
    return valor, descomponer(n, res, flujo, 0, n - 1), (n, res)


def descomponer(n, aristas, flujo, s, t):
    """Descompone un flujo entero en caminos simples de s a t: busca un camino por las aristas con
    flujo positivo, le resta 1 y repite.  Salen tantos caminos como el valor del flujo."""
    resto = list(flujo)
    caminos = []
    while True:
        previa = {s: None}
        cola = deque([s])
        while cola and t not in previa:
            u = cola.popleft()
            for i, (a, b, _) in enumerate(aristas):
                if a == u and resto[i] > 0 and b not in previa:
                    previa[b] = (u, i)
                    cola.append(b)
        if t not in previa:
            return caminos
        camino, v = [], t
        while v != s:
            u, i = previa[v]
            resto[i] -= 1
            camino.append((u, v))
            v = u
        caminos.append(camino[::-1])


def aristas_de_M_usadas(camino, L):
    """Cuántas aristas de M recorre un camino de G_f: son las flechas de Y a X (inversas de x->y)."""
    return sum(1 for u, v in camino if 1 + L <= u and 1 <= v <= L)


def lados(L, R):
    """La bipartición de la red: A = {s} ∪ Y y B = X ∪ {t}.  Toda arista residual une A con B."""
    n = L + R + 2
    A = {0} | set(range(1 + L, 1 + L + R))
    B = set(range(1, 1 + L)) | {n - 1}
    return A, B


# --------------------------------------------------------------------------- #
# Familias de grafos
# --------------------------------------------------------------------------- #
def grafo_al_azar(rng, Lmax=9, Rmax=9):
    L, R = rng.randint(1, Lmax), rng.randint(1, Rmax)
    dens = rng.choice([0.15, 0.25, 0.4, 0.6])
    return L, R, [(x, y) for x in range(L) for y in range(R) if rng.random() < dens]


def grafo_ralo(rng, Lmax=40):
    """Grafos con grado pequeño y listas desordenadas: dan caminos de aumento largos y varias fases.
    Devuelve (L, R, aristas_xy, orden_s)."""
    L = rng.randint(4, Lmax)
    R = rng.randint(max(2, L // 2), L + 3)
    aristas = set()
    for x in range(L):
        for _ in range(rng.choice([1, 2, 2, 3])):
            aristas.add((x, rng.randrange(R)))
    aristas = list(aristas)
    rng.shuffle(aristas)
    orden = list(range(L))
    rng.shuffle(orden)
    return L, R, aristas, orden


def emparejamiento_al_azar(rng, L, R, aristas_xy, maximal=False):
    """Un emparejamiento cualquiera (no el de Dinic): aristas en orden al azar, cada una con probabilidad
    1/2 de intentarse; con maximal=True se completa hasta que ninguna arista cabe."""
    orden = aristas_xy[:]
    rng.shuffle(orden)
    M, xs, ys = set(), set(), set()
    for x, y in orden:
        if (maximal or rng.random() < 0.5) and x not in xs and y not in ys:
            M.add((x, y)); xs.add(x); ys.add(y)
    return frozenset(M)


def escaleras(tamanos):
    """Escaleras del capítulo 13 (§12), una por tamaño m: x_1 y_1 x_2 y_2 ... x_m y_m, cada x_i vecino
    de y_i y, si i > 1, de y_{i-1}, que va primero; x_1 va último en la lista de s.
    Devuelve (L, R, aristas_xy, orden_s)."""
    aristas_xy, orden_s, base = [], [], 0
    for m in tamanos:
        xs = list(range(base, base + m))
        orden_s += xs[1:] + xs[:1]
        for i in range(m):
            if i > 0:
                aristas_xy.append((base + i, base + i - 1))
            aristas_xy.append((base + i, base + i))
        base += m
    return base, base, aristas_xy, orden_s


def familia_adversaria(p, copias):
    """Tamaños 2, ..., p (fuerzan p fases) y `copias` escaleras de tamaño p + 1 (se terminan en la fase p + 1)."""
    return escaleras(list(range(2, p + 1)) + [p + 1] * copias)


def camino_alterno(j):
    """Un camino con 2j+1 aristas x_0 y_0 x_1 y_1 ... x_j y_j.  M* son las j+1 aristas x_i y_i y M son las
    j aristas x_i y_{i-1} (i = 1..j): el camino es un camino de aumento para M con j aristas de M.
    Devuelve (L, R, aristas_xy, M)."""
    aristas = [(i, i) for i in range(j + 1)] + [(i, i - 1) for i in range(1, j + 1)]
    M = frozenset((i, i - 1) for i in range(1, j + 1))
    return j + 1, j + 1, aristas, M


# --------------------------------------------------------------------------- #
# Informe
# --------------------------------------------------------------------------- #
def informe():
    print("== (a) Fase 1 sobre el camino de 3 aristas x1-y1-x2-y2 (el caso ajustado) ==")
    # x0 = x_1 (solo vecino y0), x1 = x_2 (vecinos y0, y1); s lista primero a x1.
    L, R, E = 2, 2, [(0, 0), (1, 0), (1, 1)]
    for d, v, M in fases_con_valor(L, R, E, orden_s=[1, 0]):
        print(f"distancia {d}  |M| = {v}  M = {sorted(M)}")
    print(f"|M*| = {len(maximo_kuhn(L, R, E))}")

    print("\n== (b) El ejemplo resuelto: caminos con j = 2 y j = 3 y una arista suelta ==")
    L1, R1, E1, M1 = camino_alterno(2)
    L2, R2, E2, M2 = camino_alterno(3)
    L = L1 + L2 + 1
    R = R1 + R2 + 1
    E = list(E1) + [(x + L1, y + R1) for x, y in E2] + [(L1 + L2, R1 + R2)]
    M = set(M1) | {(x + L1, y + R1) for x, y in M2} | {(L1 + L2, R1 + R2)}
    M = frozenset(M)
    Mstar = maximo_kuhn(L, R, E)
    j = j_de(L, R, E, M)
    print(f"|M| = {len(M)}, |M*| = {len(Mstar)}, j = {j}, cota j/(j+1)|M*| = {j / (j + 1) * len(Mstar):.3f}")
    valor, caminos, (n, res) = flujo_maximo_residual(L, R, E, M)
    print(f"flujo máximo de G_f = {valor} (Lema 6: |M*| - |M| = {len(Mstar) - len(M)}); "
          f"G_f unitaria: {es_unitaria(n, res, 0, n - 1)}")
    for c in caminos:
        print(f"  camino con {len(c)} aristas, {aristas_de_M_usadas(c, L)} de M:",
              " -> ".join(str(u) for u, _ in c) + f" -> {c[-1][1]}")

    print("\n== (c) Distancias y garantía por fase: familia adversaria p=4, 30 copias ==")
    L, R, E, orden = familia_adversaria(4, 30)
    Mstar = len(maximo_kuhn(L, R, E))
    print(f"V = {L + R + 2}, |M*| = {Mstar}")
    for q, (d, v, M) in enumerate(fases_con_valor(L, R, E, orden), 1):
        print(f"fase {q}: distancia {d}  |M| = {v}  |M|/|M*| = {v / Mstar:.4f}  cota q/(q+1) = {q / (q + 1):.4f}")


if __name__ == "__main__":
    informe()
