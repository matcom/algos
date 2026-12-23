"""
Comprobación independiente de la teoría: en vez de resolver costo(n) <= presupuesto
con una fórmula, corremos algoritmos de verdad, contamos sus operaciones, y
miramos qué pasa al multiplicar el presupuesto por 1000.

Medir en segundos no sirve (conferencia 1, sección 2). Contamos operaciones.

Experimento: elegimos un tamaño base n0 y el tamaño n1 = f · n0 que predice la
teoría. Si la teoría está bien, el algoritmo con entrada n1 debe hacer casi
exactamente 1000 veces las operaciones que hizo con n0.
"""

import math
import random

from ej01_factores import factor_nlogn, mayor_n, peor_mergesort, ACELERACION


def pares_iguales(A):
    """Θ(n²): compara cada par (i < j). Devuelve (cuántos pares iguales, comparaciones)."""
    iguales = comparaciones = 0
    n = len(A)
    for i in range(n):
        for j in range(i + 1, n):
            comparaciones += 1
            if A[i] == A[j]:
                iguales += 1
    return iguales, comparaciones


def mezclar(I, D, cuenta):
    """La mezcla de la conferencia 5, contando comparaciones en cuenta[0]."""
    R, i, j = [], 0, 0
    while i < len(I) and j < len(D):
        cuenta[0] += 1
        if I[i] <= D[j]:
            R.append(I[i])
            i += 1
        else:
            R.append(D[j])
            j += 1
    return R + I[i:] + D[j:]


def mergesort(A, cuenta):
    """Θ(n log n): mergesort que cuenta comparaciones en cuenta[0]."""
    if len(A) <= 1:
        return list(A)
    m = len(A) // 2
    return mezclar(mergesort(A[:m], cuenta), mergesort(A[m:], cuenta), cuenta)


def comparaciones_mergesort(A):
    cuenta = [0]
    salida = mergesort(A, cuenta)
    assert salida == sorted(A)          # que además ordene bien
    return cuenta[0]


def experimento(n0=100, semilla=2026, aceleracion=ACELERACION, incluir_cuadratico=True):
    """
    Devuelve un diccionario con, para cada algoritmo: tamaños base y predicho,
    operaciones reales en cada uno y la razón entre ellas (que debe rondar a).
    """
    rng = random.Random(semilla)

    resultado = {}

    # --- cuadrático: el factor predicho es sqrt(a)
    # (con n0 grande tarda: n1 = 31,6·n0 y se hacen n1²/2 comparaciones)
    if incluir_cuadratico:
        f2 = math.sqrt(aceleracion)
        n1 = round(f2 * n0)
        _, c0 = pares_iguales([rng.randrange(10**6) for _ in range(n0)])
        _, c1 = pares_iguales([rng.randrange(10**6) for _ in range(n1)])
        resultado["cuadratico"] = {"n0": n0, "factor_teoria": f2, "n1": n1, "ops0": c0, "ops1": c1,
                                   "razon": c1 / c0}

    # --- n log n: el factor predicho depende del tamaño base (ecuación de punto fijo)
    fl = factor_nlogn(n0, aceleracion)
    n1 = round(fl * n0)
    c0 = comparaciones_mergesort([rng.random() for _ in range(n0)])
    c1 = comparaciones_mergesort([rng.random() for _ in range(n1)])
    resultado["nlogn"] = {"n0": n0, "factor_teoria": fl, "n1": n1, "ops0": c0, "ops1": c1, "razon": c1 / c0}

    # --- n log n, pero resolviendo con el costo exacto del peor caso de mergesort
    # W(n) = n⌈log2 n⌉ − 2^⌈log2 n⌉ + 1 en lugar del modelo puro n log2 n.
    # Las entradas son aleatorias (no el peor caso), así que queda un error pequeño.
    n1 = mayor_n(peor_mergesort, aceleracion * peor_mergesort(n0))
    c1 = comparaciones_mergesort([rng.random() for _ in range(n1)])
    resultado["nlogn_con_W"] = {"n0": n0, "factor_teoria": n1 / n0, "n1": n1, "ops0": c0, "ops1": c1,
                                "razon": c1 / c0}
    return resultado


if __name__ == "__main__":
    import sys
    # python3 ej01_conteo.py          -> n0 = 100 (instantáneo)
    # python3 ej01_conteo.py 1000     -> n0 = 1000, sólo mergesort (unos 5 s)
    n0 = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    for nombre, r in experimento(n0, incluir_cuadratico=(n0 <= 200)).items():
        print(f"{nombre:>10}: n0 = {r['n0']}, factor de la teoría = {r['factor_teoria']:.2f}, "
              f"n1 = {r['n1']:,}")
        print(f"{'':>10}  operaciones: {r['ops0']:,} -> {r['ops1']:,}   razón = {r['razon']:.1f}  (objetivo: {ACELERACION})")
