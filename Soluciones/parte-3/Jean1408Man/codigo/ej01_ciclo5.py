"""Ejercicio 1: cuatro métodos sobre el ciclo C5.

* cubrimiento_emparejamiento: emparejamiento maximal, razón 2.
* cover_k: árbol de búsqueda de profundidad k (exacto).
* relajacion + redondeo: programa lineal con simplex en fracciones, razón 2.
* lema 5: un independiente es el complemento de un cubrimiento.

Uso:  python3 ej01_ciclo5.py
"""
import itertools
from fractions import Fraction

N = 5
ARISTAS = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)]


def cubrimiento_emparejamiento(aristas):
    C, M = set(), []
    for u, v in aristas:
        if u not in C and v not in C:
            C |= {u, v}
            M.append((u, v))
    return C, M


def es_cubrimiento(C, aristas):
    return all(u in C or v in C for u, v in aristas)


def es_independiente(S, aristas):
    return all(not (u in S and v in S) for u, v in aristas)


def cover_k(aristas, k, registro, padre=None, etiqueta="raíz"):
    """Como en el libro, pero cada nodo se anota en `registro`."""
    yo = len(registro)
    registro.append(dict(padre=padre, etiqueta=etiqueta, k=k,
                         arista=aristas[0] if aristas else None, fin=None, resto=aristas))
    if not aristas:
        registro[yo]["fin"] = "sí"
        return True
    if k == 0:
        registro[yo]["fin"] = "no"
        return False
    u, v = aristas[0]
    for x in (u, v):
        resto = [(a, b) for a, b in aristas if a != x and b != x]
        if cover_k(resto, k - 1, registro, yo, str(x)):
            return True
    return False


def cubrimiento_de_cover_k(aristas, k, n=N):
    """El conjunto que sale de seguir el camino de elecciones hasta la hoja 'sí'."""
    registro = []
    if not cover_k(aristas, k, registro):
        return None, registro
    hoja = next(i for i, r in enumerate(registro) if r["fin"] == "sí")
    C, i = set(), hoja
    while registro[i]["padre"] is not None:
        C.add(int(registro[i]["etiqueta"]))
        i = registro[i]["padre"]
    return C, registro


def cubrimiento_optimo(n, aristas):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if es_cubrimiento(set(S), aristas):
                return k, set(S)


# ----- relajación lineal, copiada del capítulo 22 -----
def simplex(A, b, c):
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


def resolver(A, r):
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


def vertices(n, aristas):
    e = lambda S: tuple(Fraction(int(k in S)) for k in range(n))
    R = ([(e(set(a)), 1) for a in aristas] + [(e({v}), 0) for v in range(n)]
         + [(tuple(-x for x in e({v})), -1) for v in range(n)])
    V = set()
    for S in itertools.combinations(R, n):
        x = resolver([a for a, _ in S], [r for _, r in S])
        if x and all(sum(ai * xi for ai, xi in zip(a, x)) >= r for a, r in R):
            V.add(x)
    return sorted(V)


def optimos_lp(n, aristas):
    """Todos los óptimos de la relajación con pesos 1: el conjunto de vértices que
    alcanzan el mínimo, más el valor."""
    V = vertices(n, aristas)
    valor = min(sum(v) for v in V)
    return valor, [v for v in V if sum(v) == valor]


def redondeo(x):
    return {v for v in range(len(x)) if x[v] >= Fraction(1, 2)}


if __name__ == "__main__":
    n, E = N, ARISTAS
    opt, C_opt = cubrimiento_optimo(n, E)

    # (a)
    C, M = cubrimiento_emparejamiento(E)
    assert es_cubrimiento(C, E)
    print(f"(a) emparejamiento {M}, cubrimiento {sorted(C)} (tamaño {len(C)}), óptimo {opt}")
    tamanos = set()
    for perm in itertools.permutations(E):
        Cp, Mp = cubrimiento_emparejamiento(list(perm))
        assert es_cubrimiento(Cp, E)
        tamanos.add(len(Cp))
    print(f"    con las 120 órdenes de las aristas el tamaño es siempre {sorted(tamanos)}")

    # (b)
    print()
    for k in (2, 3):
        registro = []
        r = cover_k(E, k, registro)
        print(f"(b) cover_k con k = {k}: {'sí' if r else 'no'}, {len(registro)} nodos")
        for i, nodo in enumerate(registro):
            print(f"    nodo {i}: padre {nodo['padre']}, tomó {nodo['etiqueta']}, k = {nodo['k']}, "
                  f"aristas {len(nodo['resto'])}, {nodo['fin'] or 'sigue'}")
        if r:
            Ck, _ = cubrimiento_de_cover_k(E, k)
            assert es_cubrimiento(Ck, E) and len(Ck) <= k
            print(f"    cubrimiento encontrado: {sorted(Ck)}")
    assert not cover_k(E, 2, []) and cover_k(E, 3, [])

    # (c)
    print()
    lp, x = relajacion(n, E, [1] * n)
    print(f"(c) simplex: LP = {lp}, x = {[str(v) for v in x]}")
    V = vertices(n, E)
    valor, optimos = optimos_lp(n, E)
    print(f"    el poliedro tiene {len(V)} vértices; el mínimo {valor} se alcanza en "
          f"{len(optimos)}: {[[str(c) for c in o] for o in optimos]}")
    assert lp == valor == Fraction(5, 2) and optimos == [tuple([Fraction(1, 2)] * n)]
    # certificado dual: y_e = 1/2 en cada arista
    y = Fraction(1, 2)
    for v in range(n):
        assert sum(y for e in E if v in e) <= 1
    print(f"    certificado dual: y_e = 1/2 en las {len(E)} aristas, cada vértice suma 1, "
          f"valor {len(E) * y}")
    R = redondeo(x)
    assert es_cubrimiento(R, E)
    print(f"    redondeo: {sorted(R)} (tamaño {len(R)})")

    # (d)
    print()
    S_opt = set(range(n)) - C_opt
    assert es_independiente(S_opt, E)
    alfa = max(len(S) for k in range(n + 1) for S in map(set, itertools.combinations(range(n), k))
               if es_independiente(S, E))
    print(f"(d) independiente máximo = complemento de {sorted(C_opt)}: {sorted(S_opt)} "
          f"(tamaño {len(S_opt)}; fuerza bruta {alfa})")
    assert len(S_opt) == alfa == n - opt
    for nombre, Cx in (("emparejamiento", C), ("redondeo", R)):
        Sx = set(range(n)) - Cx
        assert es_independiente(Sx, E)
        print(f"    complemento del cubrimiento por {nombre}: {sorted(Sx)} (tamaño {len(Sx)})")

    print("\nTabla (vertex cover):")
    print(f"{'método':<26} {'tamaño':>7} {'óptimo':>7} {'razón':>7} {'garantía':>9}")
    for nombre, t, g in (("emparejamiento maximal", len(C), "2"), ("cover_k (k = 3)", 3, "1"),
                         ("redondeo de la relajación", len(R), "2")):
        print(f"{nombre:<26} {t:>7} {opt:>7} {t / opt:>7.3f} {g:>9}")
    print(f"{'LP (cota inferior)':<26} {float(lp):>7.1f} {opt:>7} {float(lp) / opt:>7.3f}")
