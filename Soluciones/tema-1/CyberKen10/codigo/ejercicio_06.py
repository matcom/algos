"""Ejercicio 6. La mediana de dos arreglos: búsqueda binaria y pruebas."""
import random
from itertools import combinations


def mediana(A, B, vigilar=None):
    """n-ésimo menor de los 2n elementos. Busca con búsqueda binaria cuántos de los
    n menores salen de A. Devuelve (valor, comparaciones)."""
    n = len(A)
    lo, hi, comparaciones = 0, n, 0
    while lo < hi:
        if vigilar:
            vigilar(lo, hi)
        i = (lo + hi) // 2
        comparaciones += 1
        if A[i] < B[n - 1 - i]:
            lo = i + 1
        else:
            hi = i
    if vigilar:
        vigilar(lo, hi)
    if lo == 0:                                  # los n menores son todo B
        return B[n - 1], comparaciones
    if lo == n:                                  # los n menores son todo A
        return A[n - 1], comparaciones
    a, b = A[lo - 1], B[n - 1 - lo]
    return (b if a < b else a), comparaciones + 1


def mi_invariante(A, B, lo, hi):
    """El primer índice con A[i] >= B[n-1-i], o n, está en [lo, hi]."""
    n = len(A)
    return (0 <= lo <= hi <= n
            and (lo == 0 or A[lo - 1] < B[n - lo])
            and (hi == n or not A[hi] < B[n - 1 - hi]))


def mi_potencial(lo, hi):
    """La distancia entre extremos se reduce como mínimo a la mitad."""
    return hi - lo


estado = {"inv": 0, "pot": 0}


def vigilante(A, B):
    previo = [None]

    def vigilar(lo, hi):
        r, p = mi_invariante(A, B, lo, hi), mi_potencial(lo, hi)
        assert r is True, f"falla el invariante: A={A} B={B} lo={lo} hi={hi}"
        assert p is not None
        assert p >= 0, "tu potencial es negativo"
        assert previo[0] is None or 2 * p <= previo[0], "tu potencial no baja"
        previo[0] = p
        estado["pot"] += 1
        estado["inv"] += r is True
    return vigilar


def pruebas():
    casos = 0
    for n in range(1, 8):                        # todos los intercalados posibles
        for idx in combinations(range(2 * n), n):
            A, B = list(idx), [v for v in range(2 * n) if v not in idx]
            assert mediana(A, B, vigilante(A, B))[0] == n - 1
            casos += 1
    print(f"todos los intercalados con n de 1 a 7: {casos} casos correctos")
    random.seed(6)
    for _ in range(20_000):                      # con valores repetidos
        n = random.randint(1, 12)
        A = sorted(random.randrange(6) for _ in range(n))
        B = sorted(random.randrange(6) for _ in range(n))
        assert mediana(A, B, vigilante(A, B))[0] == sorted(A + B)[n - 1]
    print("20000 casos al azar con repetidos, todos correctos")
    print(f"\n{'n':>8}{'peor medido':>13}")
    for n in [1, 2, 4, 8, 10, 100, 1000, 10_000, 100_000]:
        peor = 0
        for _ in range(500 if n <= 1000 else 20):
            S = random.sample(range(10 * n), 2 * n)
            v, c = mediana(sorted(S[:n]), sorted(S[n:]))
            assert v == sorted(S)[n - 1]
            peor = max(peor, c)
        print(f"{n:>8}{peor:>13}")
    for clave, nombre in [("inv", "invariante"), ("pot", "potencial")]:
        k = estado[clave]
        print(f"{nombre}: comprobado en {k} estados")


if __name__ == "__main__":
    pruebas()
