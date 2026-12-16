"""
Ejercicio 1 del Resumen de la Parte III: vertex cover en el ciclo C5, cuatro métodos.

Este módulo reúne, sin cambiar su lógica, las funciones del libro que el ejercicio
manda correr, más tres cosas nuestras (marcadas con «NUESTRO»):

  * cover_k_traza  -> la misma búsqueda de cover_k, pero guardando todo el árbol
                      (aristas que quedan en cada nodo, resultado de cada hoja);
  * la enumeración de vértices del poliedro, ya usada en el cap. 22, §10, aplicada a C5;
  * helpers para el complemento (lema 5 del cap. 16).

Solo depende de la biblioteca estándar, y todo lo numérico del LP va en fracciones
exactas (Fraction): ningún número de la explicación sale de un float.

Procedencia de cada función:
    cubrimiento_emparejamiento, es_cubrimiento, cubrimiento_optimo ... cap. 21, §3
    cover_k, cover_bruta ............................................. cap. 20, §8
    resolver, restricciones, vertices, simplex, relajacion,
    redondeo, optimo ................................................. cap. 22, §10-§12
    independiente_desde_cubrimiento .................................. cap. 16, lema 5
"""
import itertools
from fractions import Fraction

# --------------------------------------------------------------------------------
# La entrada del ejercicio: C5, con las aristas EN ESTE ORDEN (importa en (a) y (b)).
# --------------------------------------------------------------------------------
N = 5
ARISTAS = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)]


# --------------------------------------------------------------------------------
# (a) Cap. 21, §3: emparejamiento maximal, razón 2
# --------------------------------------------------------------------------------
def cubrimiento_emparejamiento(aristas):
    C, M = set(), []
    for u, v in aristas:
        if u not in C and v not in C:   # arista descubierta
            C |= {u, v}
            M.append((u, v))
    return C, M


def es_cubrimiento(C, aristas):
    return all(u in C or v in C for u, v in aristas)


def cubrimiento_optimo(n, aristas):          # el oráculo: fuerza bruta (tamaño)
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if es_cubrimiento(set(S), aristas):
                return k


def cubrimientos_minimos(n, aristas):        # NUESTRO: todos los óptimos, no solo el tamaño
    k = cubrimiento_optimo(n, aristas)
    return [set(S) for S in itertools.combinations(range(n), k)
            if es_cubrimiento(set(S), aristas)]


def traza_emparejamiento(aristas):           # NUESTRO: el mismo algoritmo, paso a paso
    """Devuelve, tras cada arista, (arista, ¿descubierta?, C, M) para dibujar y comprobar."""
    C, M, pasos = set(), [], []
    for u, v in aristas:
        descubierta = u not in C and v not in C
        if descubierta:
            C |= {u, v}
            M.append((u, v))
        pasos.append(((u, v), descubierta, set(C), list(M)))
    return pasos


# --------------------------------------------------------------------------------
# (b) Cap. 20, §8: el árbol de profundidad k
# --------------------------------------------------------------------------------
def cover_k(aristas, k, cuenta=None, registro=None, padre=None, etiqueta="raíz"):
    if cuenta is not None:
        cuenta[0] += 1
    yo = len(registro) if registro is not None else None
    if registro is not None:
        registro.append(dict(padre=padre, etiqueta=etiqueta, k=k,
                             arista=aristas[0] if aristas else None))
    if not aristas:
        if registro is not None: registro[yo]["fin"] = "sí"
        return True
    if k == 0:
        if registro is not None: registro[yo]["fin"] = "no"
        return False
    u, v = aristas[0]
    for x in (u, v):
        resto = [(a, b) for a, b in aristas if a != x and b != x]
        if cover_k(resto, k - 1, cuenta, registro, yo, str(x)):
            return True
    return False


def cover_bruta(n, aristas, k):
    return any(all(a in S or b in S for a, b in aristas)
               for t in range(min(k, n) + 1)
               for S in map(set, itertools.combinations(range(n), t)))


def cover_k_traza(aristas, k):
    """NUESTRO. Igual que cover_k (mismo orden de exploración, misma parada en el primer
    sí), pero cada nodo guarda: su k, las aristas que le quedan, la arista elegida, el
    vértice con que se llegó a él, el cover parcial del camino y cómo terminó.
    Devuelve (respuesta, nodos). `nodos[0]` es la raíz y el orden es el de visita."""
    nodos = []

    def rec(E, k, padre, etiqueta, camino):
        yo = len(nodos)
        nodos.append(dict(id=yo, padre=padre, etiqueta=etiqueta, k=k, quedan=list(E),
                          arista=E[0] if E else None, camino=list(camino), fin=None))
        if not E:
            nodos[yo]["fin"] = "sí"
            return True
        if k == 0:
            nodos[yo]["fin"] = "no"
            return False
        u, v = E[0]
        for x in (u, v):
            resto = [(a, b) for a, b in E if a != x and b != x]
            if rec(resto, k - 1, yo, x, camino + [x]):
                return True
        nodos[yo]["fin"] = "no"
        return False

    r = rec(list(aristas), k, None, None, [])
    return r, nodos


# --------------------------------------------------------------------------------
# (c) Cap. 22, §10-§12: la relajación lineal y el redondeo (con pesos; aquí todos 1)
# --------------------------------------------------------------------------------
def resolver(A, r):                         # Gauss con fracciones; None si es singular
    n = len(A)
    M = [list(fila) + [ri] for fila, ri in zip(A, r)]
    for c in range(n):
        p = next((i for i in range(c, n) if M[i][c] != 0), None)
        if p is None:
            return None
        M[c], M[p] = M[p], M[c]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c] / M[c][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[c])]
    return tuple(M[i][-1] / M[i][i] for i in range(n))


def restricciones(n, aristas):              # cada una es (a, r), con a·x >= r
    e = lambda S: tuple(Fraction(int(k in S)) for k in range(n))
    return ([(e(set(a)), 1) for a in aristas] + [(e({v}), 0) for v in range(n)]
            + [(tuple(-x for x in e({v})), -1) for v in range(n)])


def vertices(n, aristas):
    R = restricciones(n, aristas)
    V = set()
    for S in itertools.combinations(R, n):
        x = resolver([a for a, _ in S], [r for _, r in S])
        if x and all(sum(ai * xi for ai, xi in zip(a, x)) >= r for a, r in R):
            V.add(x)
    return sorted(V)


def simplex(A, b, c):
    """max c·z con A z <= b, z >= 0 y b >= 0, en fracciones exactas (regla de Bland)."""
    m, n = len(A), len(c)
    T = [[Fraction(x) for x in A[i]] + [Fraction(int(i == k)) for k in range(m)]
         + [Fraction(b[i])] for i in range(m)]
    obj = [Fraction(-x) for x in c] + [Fraction(0)] * (m + 1)
    base = list(range(n, n + m))
    while (e := next((j for j in range(n + m) if obj[j] < 0), None)) is not None:
        r = min((i for i in range(m) if T[i][e] > 0),
                key=lambda i: (T[i][-1] / T[i][e], base[i]))
        T[r] = [x / T[r][e] for x in T[r]]
        for i in range(m):
            if i != r and T[i][e] != 0:
                T[i] = [a - T[i][e] * b for a, b in zip(T[i], T[r])]
        obj = [a - obj[e] * b for a, b in zip(obj, T[r])]
        base[r] = e
    z = [Fraction(0)] * n
    for i, v in enumerate(base):
        if v < n:
            z[v] = T[i][-1]
    return obj[-1], z


def relajacion(n, aristas, w):
    A = ([[int(k in a) for k in range(n)] for a in aristas]
         + [[int(k == v) for k in range(n)] for v in range(n)])
    valor, z = simplex(A, [1] * (len(aristas) + n), w)
    return sum(w) - valor, [1 - zi for zi in z]


def redondeo(n, aristas, w):
    lp, x = relajacion(n, aristas, w)
    return {v for v in range(n) if x[v] >= Fraction(1, 2)}, lp, x


def optimo(n, aristas, w):
    return min(sum(w[v] for v in S) for k in range(n + 1)
               for S in itertools.combinations(range(n), k)
               if all(u in S or v in S for u, v in aristas))


# --------------------------------------------------------------------------------
# (d) Cap. 16, lema 5: S es independiente  <=>  V - S es un vertex cover
# --------------------------------------------------------------------------------
def es_independiente(S, aristas):
    S = set(S)
    return not any(u in S and v in S for u, v in aristas)


def independiente_desde_cubrimiento(n, C):  # NUESTRO: la mitad "cubrimiento -> independiente"
    return set(range(n)) - set(C)


def independiente_maximo_bruto(n, aristas):  # NUESTRO: el oráculo de (d)
    for k in range(n, -1, -1):
        sol = [set(S) for S in itertools.combinations(range(n), k)
               if es_independiente(S, aristas)]
        if sol:
            return k, sol


# --------------------------------------------------------------------------------
# Ciclos (para la extensión del final: C5 es el caso n = 5 de una familia)
# --------------------------------------------------------------------------------
def ciclo(n):
    return [(i, i + 1) for i in range(n - 1)] + [(0, n - 1)]


if __name__ == "__main__":
    # Ejecutar este archivo imprime el recorrido completo del ejercicio.
    C, M = cubrimiento_emparejamiento(ARISTAS)
    print("(a) emparejamiento:", sorted(C), "M =", M)
    for k in (2, 3):
        cuenta = [0]
        r = cover_k(ARISTAS, k, cuenta)
        print(f"(b) cover_k k={k}: {r}, {cuenta[0]} nodos")
    S, lp, x = redondeo(N, ARISTAS, [1] * N)
    print("(c) LP =", lp, "x =", [str(v) for v in x], "redondeo =", sorted(S))
    print("(d) independiente máximo (por lema 5):",
          sorted(independiente_desde_cubrimiento(N, {0, 1, 3})))
