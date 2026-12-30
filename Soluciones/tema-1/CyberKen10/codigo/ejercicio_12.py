"""Ejercicio 12. El ciclo completo: buscar un pico."""
import random
from itertools import product


class Sensor:
    """El arreglo A[1..n], que solo se puede leer consultando. Cuenta las consultas a
    posiciones distintas."""

    def __init__(self, valores):
        self.valores, self.leidas = valores, set()

    def __getitem__(self, i):
        self.leidas.add(i)
        return self.valores[i - 1]


def pico(A, n, vigilar=None):
    lo, hi = 1, n
    while lo < hi:
        if vigilar:
            vigilar(lo, hi)
        mid = (lo + hi) // 2
        if A[mid] < A[mid + 1]:
            lo = mid + 1
        else:
            hi = mid
    if vigilar:
        vigilar(lo, hi)
    return lo


def es_pico(V, i):
    valor = lambda j: V[j - 1] if 1 <= j <= len(V) else float("-inf")
    return valor(i) >= valor(i - 1) and valor(i) >= valor(i + 1)


def mi_invariante(V, lo, hi):
    """Los dos bordes dominan a sus vecinos exteriores. Índices desde uno."""
    return (1 <= lo <= hi <= len(V)
            and (lo == 1 or V[lo - 1] >= V[lo - 2])
            and (hi == len(V) or V[hi - 1] >= V[hi]))


def mi_potencial(lo, hi):
    """La distancia entre extremos se reduce como mínimo a la mitad."""
    return hi - lo


estado = {"inv": 0, "pot": 0}


def probar(V):
    previo = [None]

    def vigilar(lo, hi):
        r, p = mi_invariante(V, lo, hi), mi_potencial(lo, hi)
        assert r is True, f"falla el invariante: V={V} lo={lo} hi={hi}"
        assert p is not None
        assert p >= 0, "tu potencial es negativo"
        assert previo[0] is None or 2 * p <= previo[0], "tu potencial no baja"
        previo[0] = p
        estado["pot"] += 1
        estado["inv"] += r is True

    s = Sensor(V)
    i = pico(s, len(V), vigilar)
    assert es_pico(V, i), (V, i)
    assert len(s.leidas) <= 2 * (len(V) - 1).bit_length()
    return len(s.leidas)


if __name__ == "__main__":
    casos = 0
    for n in range(1, 8):                        # todos los arreglos con valores 0..3
        for V in product(range(4), repeat=n):
            probar(list(V))
            casos += 1
    print(f"exhaustivo, n de 1 a 7 con valores repetidos: {casos} casos correctos")
    random.seed(12)
    print(f"\n{'n':>9}{'peor nº de consultas medido':>29}")
    for n in [1, 2, 4, 16, 100, 1000, 10_000, 1_000_000]:
        peor = 0
        for r in range(300 if n <= 10_000 else 3):
            V = [random.random() for _ in range(n)]
            if r == 0:
                V.sort()                         # creciente: el pico está al final
            elif r == 1:
                V.sort(reverse=True)
            peor = max(peor, probar(V))
        print(f"{n:>9}{peor:>29}")
    for clave, nombre in [("inv", "invariante"), ("pot", "potencial")]:
        k = estado[clave]
        print(f"{nombre}: comprobado en {k} estados")
