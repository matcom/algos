from functools import cache
from itertools import permutations


def optimo(f):
    @cache
    def costo(i, j):
        if i == j:
            return 0
        return sum(f[i:j]) + min(
            costo(i, k) + costo(k + 1, j) for k in range(i, j)
        )

    return costo(0, len(f))


def goloso(f, regla):
    """Devuelve None si la regla (ii) empata en cualquier subárbol."""
    if not f:
        return 0
    if regla == 1:
        k = f.index(max(f))
    else:
        pesos = [max(sum(f[:i]), sum(f[i + 1:])) for i in range(len(f))]
        menor = min(pesos)
        if pesos.count(menor) > 1:
            return None
        k = pesos.index(menor)
    izq = goloso(f[:k], regla)
    der = goloso(f[k + 1:], regla)
    if izq is None or der is None:
        return None
    return sum(f) + izq + der


if __name__ == "__main__":
    assert optimo((2, 1)) == 4
    assert goloso((10, 3, 1, 2), 2) is None  # Empate en el subárbol derecho.
    for regla in (1, 2):
        for f in permutations(range(1, 6), 3):
            a, b = goloso(f, 1), goloso(f, 2)
            if b is None:
                continue
            c = optimo(f)
            assert c <= min(a, b)
            if (a, b)[regla - 1] > c:
                print(f"{f}: (i) {a}, (ii) {b}, óptimo {c}")
                break
        else:
            raise AssertionError(f"Falta un contraejemplo para la regla {regla}")
