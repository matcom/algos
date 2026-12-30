"""Pruebas del subproblema de ML. Ejecutar con python verificar.py."""
from itertools import combinations, product

import aislamiento_minimo as ml


def aislamiento():
    x = [0, 0, 0]
    normales = [[-1, -1, 0]]*2 + [[-1, 0, -1]]*2 + [[0, -1, 0], [0, 0, -1]]
    assert len(ml.optimo(x, normales, 1)) == 2
    assert len(ml.goloso(x, normales, 1)) == 3
    for f in [ml.optimo, ml.goloso]:
        assert f(x, [], 1) == []
        assert f(x, [x], 0) is None
    for datos in product((0, -1), repeat=9):
        V = [datos[i:i+3] for i in (0, 3, 6)]
        opt = next((r for r in range(4) for js in combinations(range(3), r)
                    if all(any(fila[j] == -1 for j in js) for fila in V)), None)
        o, g = ml.optimo(x, V, 1), ml.goloso(x, V, 1)
        assert (o is None) == (g is None) == (opt is None)
        if opt is not None:
            assert opt == len(o) <= len(g) <= (1 + 1/2 + 1/3) * opt
    print("ML      Ejemplo 3 frente a 2, casos límite y 512 matrices de incidencia.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Ejecuta sin -O para habilitar las comprobaciones.")
    aislamiento()
    print("Todas las comprobaciones pasaron.")
