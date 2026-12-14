"""Ejercicio 4: intervalos que no se solapan. Sistema de independencia, golosos y
programación dinámica con pesos.

* es_matroide / menor_no_matroide: búsqueda exhaustiva del sistema más chico que falla (I3).
* pesos_teorema2: los pesos a + 2 / a + 1 / 0 que hacen fallar al goloso por peso.
* termina_primero: el goloso por fin más temprano (óptimo para la cantidad).
* dp(I, w): programación dinámica O(n log n) sobre los intervalos ordenados por fin.
* dp_con_error: calcula p(j) con f_i < s_j estricto; falla cuando dos intervalos se tocan.

Uso:  python3 ej04_intervalos.py
"""
import bisect
import itertools
import random
import time


def se_solapan(a, b):
    """[s, f) y [s', f') se solapan si y solo si s < f' y s' < f."""
    return a[0] < b[1] and b[0] < a[1]


def independiente(I, S):
    return all(not se_solapan(I[i], I[j]) for i, j in itertools.combinations(S, 2))


def independientes(I):
    n = len(I)
    return [frozenset(S) for r in range(n + 1) for S in itertools.combinations(range(n), r)
            if independiente(I, S)]


def falla_intercambio(I):
    """Un par (A, B) con |A| < |B| que viola (I3), o None si el sistema es un matroide."""
    fam = independientes(I)
    conjunto = set(fam)
    for A in fam:
        for B in fam:
            if len(A) < len(B) and not any(A | {e} in conjunto for e in B - A):
                return A, B
    return None


def herencia(I):
    fam = set(independientes(I))
    return frozenset() in fam and all(S - {x} in fam for S in fam for x in S)


def instancias(n, M):
    """Todas las listas de n intervalos [s, f) con 0 <= s < f <= M, sin repetir, en orden."""
    todos = [(s, f) for s in range(M) for f in range(s + 1, M + 1)]
    return itertools.combinations(todos, n)


def peso(S, w):
    return sum(w[i] for i in S)


def optimo(I, w):
    return max(peso(S, w) for S in independientes(I))


def goloso_por_peso(I, w):
    """El goloso de los matroides: de mayor a menor peso, agrega lo que no se solapa."""
    S = []
    for e in sorted(range(len(I)), key=lambda e: -w[e]):
        if independiente(I, S + [e]):
            S.append(e)
    return S


def goloso_en_orden(I, orden):
    S = []
    for e in orden:
        if independiente(I, S + [e]):
            S.append(e)
    return S


def termina_primero(I):
    return goloso_en_orden(I, sorted(range(len(I)), key=lambda e: (I[e][1], I[e][0])))


def empieza_primero(I):
    return goloso_en_orden(I, sorted(range(len(I)), key=lambda e: (I[e][0], I[e][1])))


def pesos_teorema2(n, A, B):
    a = len(A)
    return [a + 2 if e in A else a + 1 if e in B else 0 for e in range(n)]


class Cuenta:
    def __init__(self):
        self.c = 0


def dp(I, w, cuenta=None, estricto=False):
    """Mejor peso y un conjunto óptimo. Ordena por fin; OPT(j) = max(OPT(j-1), w_j + OPT(p(j)))."""
    cuenta = cuenta or Cuenta()
    orden = sorted(range(len(I)), key=lambda e: I[e][1])
    fines = [I[e][1] for e in orden]
    n = len(orden)
    p = [0] * (n + 1)
    for j in range(1, n + 1):
        s = I[orden[j - 1]][0]
        # p(j): cuántos intervalos terminan en o antes de s (o antes de s, con el error)
        p[j] = bisect.bisect_left(fines, s, 0, j - 1) if estricto else bisect.bisect_right(fines, s, 0, j - 1)
        cuenta.c += max(1, (j - 1).bit_length())
    OPT = [0] * (n + 1)
    for j in range(1, n + 1):
        OPT[j] = max(OPT[j - 1], w[orden[j - 1]] + OPT[p[j]])
        cuenta.c += 1
    S, j = [], n
    while j > 0:                      # reconstrucción
        if w[orden[j - 1]] + OPT[p[j]] >= OPT[j - 1]:
            S.append(orden[j - 1])
            j = p[j]
        else:
            j -= 1
    return OPT[n], sorted(S), p, OPT, orden


def al_azar(rng, n, M, entero=True):
    I = []
    for _ in range(n):
        if entero:
            s = rng.randrange(M)
            I.append((s, rng.randint(s + 1, M)))
        else:
            s = rng.random() * M
            I.append((s, s + rng.random() * M / 3 + 1e-9))
    return I


def probar(rng):
    for _ in range(3000):
        n = rng.randint(0, 10)
        I = al_azar(rng, n, rng.choice([4, 8, 20]))
        assert herencia(I)                                        # (I1) e (I2)
        w = [rng.randint(0, 9) for _ in range(n)]
        mejor = optimo(I, w)
        val, S, *_ = dp(I, w)
        assert val == mejor == peso(S, w) and independiente(I, S)  # DP correcta y reconstruida
        if n:
            assert len(termina_primero(I)) == optimo(I, [1] * n)   # ejercicio 6 del capítulo 9
        AB = falla_intercambio(I)
        if AB:                                                    # Teorema 2 sobre la instancia
            A, B = AB
            wt = pesos_teorema2(n, A, B)
            assert peso(goloso_por_peso(I, wt), wt) < optimo(I, wt)


def menor(n_max, M, prueba):
    for n in range(1, n_max + 1):
        for I in instancias(n, M):
            r = prueba(list(I))
            if r is not None:
                return list(I), r
    return None


def fmt(I):
    return ", ".join(f"[{s}, {f})" for s, f in I)


if __name__ == "__main__":
    rng = random.Random(4)
    probar(rng)
    print("pruebas: todas pasan (3000 instancias contra fuerza bruta)\n")

    # (a) el sistema más chico que no es matroide
    I, (A, B) = menor(4, 4, falla_intercambio)
    print("(a) menor sistema que no es matroide (búsqueda exhaustiva, extremos 0..4):")
    print(f"    I = {fmt(I)}")
    print(f"    A = {sorted(A)}, B = {sorted(B)}: ningún elemento de B se puede agregar a A")
    for n in (1, 2):
        assert all(falla_intercambio(list(J)) is None for J in instancias(n, 5))
    print("    con 1 o 2 intervalos (extremos 0..5) todos los sistemas son matroides")
    wt = pesos_teorema2(len(I), A, B)
    g = goloso_por_peso(I, wt)
    print(f"    pesos del Teorema 2: {wt}; goloso {sorted(g)} pesa {peso(g, wt)}, óptimo {optimo(I, wt)}\n")

    # (b) cantidad: termina primero acierta; con pesos 1 y otro desempate, el goloso falla
    J, _ = menor(4, 4, lambda J: True if len(empieza_primero(J)) < optimo(J, [1] * len(J)) else None)
    print("(b) pesos todos 1: el goloso de los matroides depende del desempate")
    print(f"    I = {fmt(J)}: termina primero toma {len(termina_primero(J))}, "
          f"empieza primero toma {len(empieza_primero(J))}, óptimo {optimo(J, [1] * len(J))}")
    total = sum(1 for n in range(1, 6) for K in instancias(n, 5)
                if len(termina_primero(list(K))) != optimo(list(K), [1] * n))
    print(f"    termina primero no óptimo en {total} instancias de todas las de hasta 5 intervalos "
          "con extremos 0..5\n")

    # (c) contraejemplos mínimos con pesos distintos en 1..4
    def falla_peso(K):
        for w in itertools.permutations(range(1, 5), len(K)):
            if peso(goloso_por_peso(K, list(w)), w) < optimo(K, list(w)):
                return list(w)

    def falla_fin(K):
        for w in itertools.permutations(range(1, 5), len(K)):
            if peso(termina_primero(K), w) < optimo(K, list(w)):
                return list(w)

    for nombre, prueba, regla in (("goloso por peso", falla_peso, goloso_por_peso),
                                  ("termina primero", falla_fin, None)):
        K, w = menor(4, 4, prueba)
        G = regla(K, w) if regla else termina_primero(K)
        print(f"(c) {nombre}: menor instancia que falla (pesos distintos en 1..4): I = {fmt(K)}, w = {w}")
        print(f"    toma {sorted(G)} con peso {peso(G, w)}; óptimo {optimo(K, w)}")
    print()

    # (d) la DP en un ejemplo
    I = [(0, 3), (1, 5), (4, 6), (3, 8), (6, 9), (8, 11)]
    w = [2, 4, 4, 7, 2, 1]
    val, S, p, OPT, orden = dp(I, w)
    print(f"(d) ejemplo: I = {fmt(I)}, w = {w}")
    print(f"    {'j':>3} {'intervalo':>10} {'w':>3} {'p(j)':>5} {'OPT(j)':>7}")
    for j in range(1, len(I) + 1):
        e = orden[j - 1]
        print(f"    {j:>3} {fmt([I[e]]):>10} {w[e]:>3} {p[j]:>5} {OPT[j]:>7}")
    print(f"    óptimo {val}, intervalos {[orden.index(e) + 1 for e in S]} (numerados por fin)\n")

    # error plantado: f_i < s_j estricto
    def falla_estricto(K):
        for w in itertools.product(range(1, 4), repeat=len(K)):
            if dp(K, list(w), estricto=True)[0] != optimo(K, list(w)):
                return list(w)
    K, w = menor(4, 4, falla_estricto)
    print("error plantado (p(j) con f_i < s_j):")
    print(f"    menor instancia: I = {fmt(K)}, w = {w}: da {dp(K, w, estricto=True)[0]}, óptimo {optimo(K, w)}")
    for entero, nombre in ((True, "extremos enteros 0..8"), (False, "extremos reales al azar")):
        f = 0
        for _ in range(2000):
            n = rng.randint(1, 8)
            K = al_azar(rng, n, 8, entero)
            w = [rng.randint(1, 9) for _ in range(n)]
            f += dp(K, w, estricto=True)[0] != dp(K, w)[0]
        print(f"    {nombre}: falla en {f} de 2000")
    print()

    print(f"{'n':>8} {'comparaciones':>14} {'comp / (n log2 n)':>18} {'segundos':>9}")
    for n in (10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6):
        K = al_azar(rng, n, 10 ** 6, entero=False)
        w = [rng.random() for _ in range(n)]
        c = Cuenta()
        t = time.perf_counter()
        dp(K, w, c)
        t = time.perf_counter() - t
        print(f"{n:>8} {c.c:>14} {c.c / (n * n.bit_length()):>18.3f} {t:>9.2f}")
