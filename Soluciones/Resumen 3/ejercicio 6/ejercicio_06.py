"""
Ejercicio 6 del Resumen de la Parte III: la propuesta «cierre métrico + Christofides».

Un compañero propone, para el TSP con distancias simétricas arbitrarias:
    1. reemplazar d(u, v) por d*(u, v), el costo del camino más corto de u a v;
    2. correr Christofides con d*;
    3. devolver el recorrido que sale.
y dice que, como d* es métrica, la razón es 3/2.

Este módulo reúne lo necesario para demostrar (a), construir el contraejemplo de (b) y
comprobar el paseo cerrado de (c). Procedencia:

    prim, euleriano, emparejamiento_minimo, atajos, christofides_pasos,
    costo, held_karp .................... cap. 22 (§1, §3, §6, §7), SIN cambiar su lógica
    cierre, camino_minimo, es_metrica ... NUESTRO (Floyd-Warshall; ver §a del texto)
    todas_las_corridas .................. NUESTRO: enumera TODAS las ejecuciones que el
                                          algoritmo permite cuando hay empates (árbol
                                          mínimo, emparejamiento mínimo, circuito euleriano)
    propuesta_recorrido / propuesta_paseo NUESTRO: la propuesta del compañero y su arreglo (c)
    optimo_paseo ........................ NUESTRO: oráculo independiente para el inciso (c)

Solo biblioteca estándar. Las distancias son enteros positivos (cap. 19, §7), así que todo
cálculo de costos y comparaciones con 3/2 es exacto (se compara 2*costo con 3*optimo).
"""
import heapq
import itertools
import math
import random
from functools import lru_cache


# ====================================================================================
# 0. Instancias
# ====================================================================================
def matriz(n, pesos, base=1):
    """Matriz simétrica n x n con d(u,v) = base, salvo los pares de `pesos`."""
    d = [[0 if i == j else base for j in range(n)] for i in range(n)]
    for (i, j), w in pesos.items():
        d[i][j] = d[j][i] = w
    return d


def instancia_principal(M=10):
    """K4 con todas las distancias 1 salvo d(2,3) = M. Con M = 10 es la del texto (§3)."""
    return matriz(4, {(2, 3): M})


# Variante SIN empates: el árbol, el emparejamiento y el circuito quedan forzados.
INSTANCIA_SIN_EMPATES = matriz(4, {(0, 2): 10, (0, 1): 10, (1, 3): 10,
                                   (1, 2): 11, (0, 3): 11, (2, 3): 100})


# ====================================================================================
# 1. El cierre métrico d*  (inciso (a))
# ====================================================================================
def cierre(d):
    """d*(u,v) = costo del camino más corto de u a v (Floyd-Warshall, O(n^3)).
    Invariante: tras el paso k, D[i][j] es el costo mínimo de un camino de i a j cuyos
    vértices intermedios están todos en {0,...,k}."""
    n = len(d)
    D = [fila[:] for fila in d]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if D[i][k] + D[k][j] < D[i][j]:
                    D[i][j] = D[i][k] + D[k][j]
    return D


def es_metrica(d):
    n = len(d)
    return (all(d[i][i] == 0 for i in range(n))
            and all(d[i][j] == d[j][i] for i in range(n) for j in range(n))
            and all(d[i][j] > 0 for i in range(n) for j in range(n) if i != j)
            and all(d[i][k] <= d[i][j] + d[j][k]
                    for i in range(n) for j in range(n) for k in range(n)))


def camino_minimo(d, D, u, v):
    """Un camino más corto de u a v, como lista de vértices [u, ..., v], de costo D[u][v].
    En cada paso avanza a un vecino w con d[u][w] + D[w][v] == D[u][v] (el de menor índice);
    como d > 0, la distancia restante baja estrictamente y el camino termina."""
    camino = [u]
    while u != v:
        u = next(w for w in range(len(d)) if w != u and d[u][w] + D[w][v] == D[u][v])
        camino.append(u)
    return camino


# ====================================================================================
# 2. Christofides, tal como está en el cap. 22 (verbatim)
# ====================================================================================
def held_karp(d):
    n = len(d)
    todas = (1 << (n - 1)) - 1                       # el bit j-1 es la ciudad j
    g = [[math.inf] * n for _ in range(todas + 1)]
    for j in range(1, n):
        g[1 << (j - 1)][j] = d[0][j]
    for S in range(1, todas + 1):
        for j in range(1, n):
            bit = 1 << (j - 1)
            if S & bit and S != bit:
                resto = S ^ bit
                g[S][j] = min(g[resto][i] + d[i][j] for i in range(1, n)
                              if resto >> (i - 1) & 1)
    return min(g[todas][j] + d[j][0] for j in range(1, n))


def costo(d, gira):
    return sum(d[a][b] for a, b in zip(gira, gira[1:] + gira[:1]))


def prim(d):
    n = len(d)
    dentro, mejor, padre = [False] * n, [math.inf] * n, [None] * n
    mejor[0], arbol = 0, []
    for _ in range(n):
        u = min((v for v in range(n) if not dentro[v]), key=lambda v: mejor[v])
        dentro[u] = True
        if padre[u] is not None:
            arbol.append((padre[u], u))
        for v in range(n):
            if not dentro[v] and d[u][v] < mejor[v]:
                mejor[v], padre[v] = d[u][v], u
    return arbol


def euleriano(n, aristas):
    vecinos = [[] for _ in range(n)]
    for k, (u, v) in enumerate(aristas):
        vecinos[u].append((v, k))
        vecinos[v].append((u, k))
    usada, pila, circuito = [False] * len(aristas), [aristas[0][0]], []
    while pila:
        u = pila[-1]
        while vecinos[u] and usada[vecinos[u][-1][1]]:
            vecinos[u].pop()
        if vecinos[u]:
            v, k = vecinos[u].pop()
            usada[k] = True
            pila.append(v)
        else:
            circuito.append(pila.pop())
    assert len(circuito) == len(aristas) + 1          # usó cada arista una vez
    return circuito[::-1]


def emparejamiento_minimo(d, impares):
    @lru_cache(maxsize=None)
    def mejor(libres):                  # libres: máscara sobre la lista de impares
        if libres == 0:
            return 0.0, ()
        i = (libres & -libres).bit_length() - 1
        opciones = []
        for j in range(i + 1, len(impares)):
            if libres >> j & 1:
                c, M = mejor(libres & ~(1 << i) & ~(1 << j))
                opciones.append((c + d[impares[i]][impares[j]],
                                 M + ((impares[i], impares[j]),)))
        return min(opciones)
    return mejor((1 << len(impares)) - 1)[1]


def atajos(circuito):
    visto, gira = set(), []
    for v in circuito:
        if v not in visto:
            visto.add(v)
            gira.append(v)
    return gira


def christofides_pasos(d):
    n, T = len(d), prim(d)
    grado = [0] * n
    for u, v in T:
        grado[u] += 1
        grado[v] += 1
    impares = [v for v in range(n) if grado[v] % 2 == 1]
    M = emparejamiento_minimo(d, impares)
    return atajos(euleriano(n, T + list(M))), T, impares, M


def christofides(d):
    return christofides_pasos(d)[0]


# ====================================================================================
# 3. Todas las ejecuciones permitidas (NUESTRO): el algoritmo del libro es determinista,
#    pero su descripción (§7) deja libres tres cosas cuando hay empates.
# ====================================================================================
def arboles_minimos(D):
    """Todos los árboles generadores de peso mínimo de K_n con pesos D (n pequeño)."""
    n = len(D)
    todas = list(itertools.combinations(range(n), 2))
    mejor, res = None, []
    for T in itertools.combinations(todas, n - 1):
        p = list(range(n))                              # unión-búsqueda para detectar ciclos

        def raiz(x):
            while p[x] != x:
                p[x] = p[p[x]]
                x = p[x]
            return x
        hay_ciclo = False
        for u, v in T:
            a, b = raiz(u), raiz(v)
            if a == b:
                hay_ciclo = True
                break
            p[a] = b
        if hay_ciclo:
            continue                                   # n-1 aristas sin ciclo = árbol
        w = sum(D[u][v] for u, v in T)
        if mejor is None or w < mejor:
            mejor, res = w, [T]
        elif w == mejor:
            res.append(T)
    return res


def _perfectos(I):
    if not I:
        yield ()
        return
    for j in range(1, len(I)):
        for resto in _perfectos(I[1:j] + I[j + 1:]):
            yield ((I[0], I[j]),) + resto


def emparejamientos_minimos(D, I):
    """Todos los emparejamientos perfectos de costo mínimo sobre I."""
    todos = list(_perfectos(list(I)))
    w = lambda m: sum(D[u][v] for u, v in m)
    mejor = min(w(m) for m in todos)
    return [m for m in todos if w(m) == mejor]


def circuitos_eulerianos(aristas):
    """Todos los circuitos eulerianos (como listas de vértices, con cualquier vértice de
    arranque y cualquier sentido) de un multigrafo conexo con grados pares. Las aristas
    paralelas son indistinguibles: no se ramifica entre copias de la misma arista."""
    m, res = len(aristas), set()

    def rec(u, usadas, camino, inicio):
        if len(camino) == m + 1:
            if u == inicio:
                res.add(tuple(camino))
            return
        vistos = set()
        for k, (a, b) in enumerate(aristas):
            if k in usadas or u not in (a, b):
                continue
            v = b if u == a else a
            if (min(a, b), max(a, b)) in vistos:
                continue
            vistos.add((min(a, b), max(a, b)))
            rec(v, usadas | {k}, camino + [v], inicio)
    for s in sorted({x for e in aristas for x in e}):
        rec(s, frozenset(), [s], s)
    return res


def todas_las_corridas(D):
    """Todas las ejecuciones posibles de Christofides con las distancias D: lista de
    (árbol, emparejamiento, circuito, recorrido) donde el recorrido es el circuito con atajos."""
    corridas = []
    for T in arboles_minimos(D):
        grado = [0] * len(D)
        for u, v in T:
            grado[u] += 1
            grado[v] += 1
        I = [v for v in range(len(D)) if grado[v] % 2]
        for M in emparejamientos_minimos(D, I):
            for c in circuitos_eulerianos(list(T) + list(M)):
                corridas.append((T, M, c, tuple(atajos(c))))
    return corridas


def recorrido_canonico(g):
    """Un recorrido es un ciclo: lo escribimos empezando por su ciudad menor y en el sentido
    que da la lista lexicográficamente menor, para contar recorridos distintos una sola vez."""
    g = list(g)
    i = g.index(min(g))
    a = tuple(g[i:] + g[:i])
    b = tuple([a[0]] + list(reversed(a[1:])))
    return min(a, b)


def pesos_del_arbol(D, T):
    return sum(D[u][v] for u, v in T)


# ====================================================================================
# 4. Óptimos
# ====================================================================================
def optimo_recorrido(d):
    """El óptimo del TSP con d: Held-Karp del cap. 22."""
    return held_karp(d)


def optimo_recorrido_bruto(d):
    """El mismo óptimo por fuerza bruta (oráculo del oráculo, n <= 8)."""
    n = len(d)
    return min(costo(d, [0] + list(p)) for p in itertools.permutations(range(1, n)))


def es_paseo_cerrado_que_visita_todo(n, w):
    return len(w) >= 2 and w[0] == w[-1] and set(w) == set(range(n))


def costo_paseo(d, w):
    """Costo, con las distancias d, de un paseo w = [w0, w1, ..., wm] (m tramos)."""
    return sum(d[a][b] for a, b in zip(w, w[1:]))


def optimo_paseo(d):
    """El paseo cerrado más barato que visita todas las ciudades, pudiendo repetir ciudades
    y tramos. Es un camino más corto en el grafo de estados (conjunto visitado, ciudad
    actual), calculado con Dijkstra: no usa ni d* ni Held-Karp, así que es un oráculo
    independiente. Estados: 2^n * n."""
    n = len(d)
    lleno = (1 << n) - 1
    dist = {(1, 0): 0}
    cola = [(0, 1, 0)]
    while cola:
        c, m, v = heapq.heappop(cola)
        if dist.get((m, v), math.inf) < c:
            continue
        if m == lleno and v == 0:
            return c
        for w in range(n):
            if w != v:
                s, nc = (m | 1 << w, w), c + d[v][w]
                if nc < dist.get(s, math.inf):
                    dist[s] = nc
                    heapq.heappush(cola, (nc,) + s)


# ====================================================================================
# 5. La propuesta del compañero y su arreglo (inciso (c))
# ====================================================================================
def propuesta_recorrido(d):
    """Lo que propone el compañero: Christofides con d*, y devolver el recorrido (la lista de
    ciudades). Se mide, como todo recorrido del TSP original, con d."""
    return christofides(cierre(d))


def expandir_a_paseo(d, D, recorrido):
    """Cambia cada tramo (u, v) del recorrido por un camino más corto de u a v con las
    distancias d. El resultado es un paseo cerrado que visita todas las ciudades y cuesta,
    con d, exactamente lo que el recorrido cuesta con D = d*."""
    paseo = [recorrido[0]]
    for u, v in zip(recorrido, recorrido[1:] + recorrido[:1]):
        paseo += camino_minimo(d, D, u, v)[1:]
    return paseo


def propuesta_paseo(d):
    """La propuesta arreglada: en lugar de devolver la lista de ciudades, devuelve el paseo."""
    D = cierre(d)
    return expandir_a_paseo(d, D, christofides(D))


def primeras_apariciones(w):
    """Los atajos: la lista de ciudades en el orden de su primera aparición en el paseo."""
    return atajos(w[:-1] if w[0] == w[-1] else w)


# ====================================================================================
# 6. Baterías al azar (las del texto y las figuras)
# ====================================================================================
def instancia_al_azar(rng, n, maximo=100):
    d = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            d[i][j] = d[j][i] = rng.randint(1, maximo)
    return d


def bateria(n, veces=300, semilla=None):
    """Sobre `veces` matrices simétricas al azar con distancias en 1..100: cuántas veces el
    recorrido de la propuesta pasa de 3/2 del óptimo (con d), la peor razón, y la peor razón
    del paseo de (c) contra el mejor paseo."""
    rng = random.Random(60 + n if semilla is None else semilla)
    mal, peor, peor_paseo = 0, 0.0, 0.0
    for _ in range(veces):
        d = instancia_al_azar(rng, n)
        D = cierre(d)
        g = christofides(D)
        r = costo(d, g) / optimo_recorrido(d)
        mal += 2 * costo(d, g) > 3 * optimo_recorrido(d)
        peor = max(peor, r)
        w = expandir_a_paseo(d, D, g)
        peor_paseo = max(peor_paseo, costo_paseo(d, w) / optimo_paseo(d))
    return dict(n=n, veces=veces, mal=mal, peor=peor, peor_paseo=peor_paseo)


if __name__ == "__main__":
    d = instancia_principal()
    D = cierre(d)
    g, T, I, M = christofides_pasos(D)
    print("d  =", d)
    print("d* =", D)
    print("óptimo con d:", optimo_recorrido(d), "  óptimo con d*:", optimo_recorrido(D))
    print("Christofides(d*) del libro:", g, " costo con d*:", costo(D, g), " costo con d:", costo(d, g))
    w = expandir_a_paseo(d, D, g)
    print("paseo:", w, " costo con d:", costo_paseo(d, w), " mejor paseo:", optimo_paseo(d))
