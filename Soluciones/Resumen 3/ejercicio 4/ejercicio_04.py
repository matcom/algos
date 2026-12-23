"""
Ejercicio 4 del Resumen de la Parte III: conjunto dominante, set cover y k-center.

Reúne, sin cambiar su lógica, las funciones del libro que el ejercicio usa, y agrega
lo nuestro (marcado «NUESTRO»).  Solo biblioteca estándar; todo lo que no es una
distancia usa Fraction, así que ningún número del texto sale de un float.

Procedencia:
    set_cover_goloso, set_cover_optimo, H ............ cap. 21, §10–§11
    mas_lejano (versión para una matriz de distancias)  cap. 21, §8  (el libro lo escribe
                                                        para puntos del plano; aquí la
                                                        lógica es idéntica, la distancia
                                                        viene de una matriz)
    reducción dominante -> k-center con distancias 1 y 2 ... cap. 21, §9, teorema 7

NUESTRO:
    a_set_cover / dominante_goloso ........................ apartado (a)
    a_kcentro / heuristica_por_k / estrella ................ apartado (b)
    set_cover_a_dominante .................................. la reducción recíproca (§6 del .md)
"""
import itertools
import random
from fractions import Fraction


# =============================================================================
# Grafos y conjuntos dominantes
# =============================================================================
def cerrados(n, E):
    """N[v] = {v} ∪ vecinos de v, para cada vértice (la vecindad CERRADA)."""
    N = [{v} for v in range(n)]
    for a, b in E:
        N[a].add(b)
        N[b].add(a)
    return N


def es_dominante(D, n, E):
    N = cerrados(n, E)
    cubierto = set().union(*(N[v] for v in D)) if D else set()
    return cubierto == set(range(n))


def gamma(n, E):
    """Tamaño del dominante mínimo (el oráculo: fuerza bruta)."""
    for k in range(n + 1):
        for D in itertools.combinations(range(n), k):
            if es_dominante(D, n, E):
                return k


def dominantes_minimos(n, E):
    k = gamma(n, E)
    return [set(D) for D in itertools.combinations(range(n), k) if es_dominante(D, n, E)]


def grado_maximo(n, E):
    return max(len(c) - 1 for c in cerrados(n, E))


def grafo_al_azar(n, p, rng):
    return [e for e in itertools.combinations(range(n), 2) if rng.random() < p]


# =============================================================================
# (a)  Dominante mínimo  =  set cover con costos 1
# =============================================================================
def a_set_cover(n, E, pesos=None):
    """Universo U = V; un conjunto S_v = N[v] por vértice, de costo w_v (1 si no hay pesos).
    El conjunto número v es el vértice v: los índices son los vértices."""
    U = set(range(n))
    conjuntos = cerrados(n, E)
    costo = [1] * n if pesos is None else list(pesos)
    return U, conjuntos, costo


def familia_de(D, conjuntos):
    return [conjuntos[v] for v in sorted(D)]


# --- del libro, cap. 21 §10 (tal cual) ---------------------------------------
def set_cover_goloso(U, conjuntos, costo):
    falta, elegidos, precio = set(U), [], {}
    while falta:
        j = min((j for j in range(len(conjuntos)) if conjuntos[j] & falta),
                key=lambda j: Fraction(costo[j], len(conjuntos[j] & falta)))
        nuevos = conjuntos[j] & falta
        for e in nuevos:
            precio[e] = Fraction(costo[j], len(nuevos))
        falta -= nuevos
        elegidos.append(j)
    return elegidos, precio


def set_cover_optimo(U, conjuntos, costo):
    return min(sum(costo[j] for j in T)
               for r in range(1, len(conjuntos) + 1)
               for T in itertools.combinations(range(len(conjuntos)), r)
               if set().union(*(conjuntos[j] for j in T)) >= U)


def H(d):
    return sum(Fraction(1, i) for i in range(1, d + 1))


# --- NUESTRO: el mismo goloso, dicho en el lenguaje del grafo ------------------
def dominante_goloso(n, E):
    """Mientras quede un vértice sin dominar, elige el vértice que domina más vértices
    todavía sin dominar (empates: el de menor índice) y reparte su costo 1 en partes
    iguales entre los que domina por primera vez.  Devuelve (D en orden de elección, precio)."""
    N = cerrados(n, E)
    falta, D, precio = set(range(n)), [], {}
    while falta:
        v = max(range(n), key=lambda v: (len(N[v] & falta), -v))
        nuevos = N[v] & falta
        for e in nuevos:
            precio[e] = Fraction(1, len(nuevos))
        falta -= nuevos
        D.append(v)
    return D, precio


# =============================================================================
# (b)  Dominante -> k-center (cap. 21 §9) y el algoritmo del más lejano (cap. 21 §8)
# =============================================================================
def a_kcentro(n, E):
    """Matriz de distancias del teorema 7: 0 en la diagonal, 1 entre vecinos, 2 el resto."""
    adj = set(E) | {(b, a) for a, b in E}
    return [[0 if u == v else (1 if (u, v) in adj else 2) for v in range(n)] for u in range(n)]


def es_metrica(d):
    n = len(d)
    return (all(d[u][v] == d[v][u] and (d[u][v] == 0) == (u == v) for u in range(n) for v in range(n))
            and all(d[x][z] <= d[x][y] + d[y][z] for x in range(n) for y in range(n) for z in range(n)))


def radio(d, C):
    return max(min(d[p][c] for c in C) for p in range(len(d)))


def radio_optimo(d, k):
    return min(radio(d, S) for S in itertools.combinations(range(len(d)), k))


def mas_lejano(d, k, primero=0):
    """El algoritmo del libro (cap. 21 §8): un primer centro cualquiera y, cada vez, el
    punto más lejano de los centros actuales (empates: el de menor índice, como `max`)."""
    C = [primero]
    while len(C) < k:
        C.append(max(range(len(d)), key=lambda j: min(d[j][c] for c in C)))
    return C


def heuristica_por_k(n, E, primero=0):
    """NUESTRO.  El «rescate» que intentaría el compañero: probar k = 1, 2, ... y quedarse con
    el primer k para el que el más lejano devuelve radio 1 (eso SÍ es un dominante)."""
    d = a_kcentro(n, E)
    for k in range(1, n + 1):
        C = mas_lejano(d, k, primero)
        if radio(d, C) <= 1:
            return k, C


def estrella(n):
    """K_{1,n-1}: las hojas son 0..n-2 y el centro es el vértice n-1.  gamma = 1."""
    return [(i, n - 1) for i in range(n - 1)]


# =============================================================================
# La reducción recíproca: set cover (sin pesos) -> dominante, que conserva el costo
# =============================================================================
def set_cover_a_dominante(m, conjuntos):
    """NUESTRO.  Universo {0..m-1} y conjuntos S_0..S_{t-1}.  El grafo tiene un vértice por
    elemento (0..m-1) y uno por conjunto (m..m+t-1); los vértices-conjunto forman un clique
    y cada vértice-elemento se une a los conjuntos que lo contienen.
    Devuelve (n, E)."""
    t = len(conjuntos)
    E = [(m + i, m + j) for i in range(t) for j in range(i + 1, t)]
    E += [(e, m + j) for j, S in enumerate(conjuntos) for e in sorted(S)]
    return m + t, E


def cover_desde_dominante(D, m, conjuntos):
    """La otra dirección: de un dominante saca un set cover de tamaño <= |D|.
    Un vértice-conjunto j aporta el conjunto j; un vértice-elemento e aporta algún
    conjunto que lo contiene."""
    F = set()
    for v in D:
        if v >= m:
            F.add(v - m)
        else:
            F.add(min(j for j, S in enumerate(conjuntos) if v in S))
    return F


if __name__ == "__main__":
    # Ejecutar este archivo imprime el recorrido del ejercicio.
    n, E = 5, [(0, 1), (0, 2), (1, 4), (2, 3)]
    U, S, c = a_set_cover(n, E)
    print("(a) conjuntos N[v]:", [sorted(s) for s in S])
    D, precio = dominante_goloso(n, E)
    print("    goloso:", D, "precios", {v: str(p) for v, p in sorted(precio.items())},
          "gamma =", gamma(n, E))
    k, C = heuristica_por_k(11, estrella(11))
    print("(b) estrella n=11: primer k con radio 1 =", k, " gamma =", gamma(11, estrella(11)))
