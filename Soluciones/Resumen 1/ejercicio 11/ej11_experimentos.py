"""
Experimentos del ejercicio 11: contamos operaciones de verdad (no segundos) y las
ponemos en función de los BITS del número que manda.

    python3 ej11_experimentos.py            (unos 6 segundos)

- Mochila: n = 5 objetos fijos, W = 2^b - 1 para b = 1..20. Celdas medidas.
- División: el mayor primo menor que 2^b, para b = 4..40. Divisiones medidas.
- Pendiente = cuánto sube log2(costo) por cada bit más. Exponencial en los bits
  <=> pendiente constante > 0. Polinomial en los bits <=> la pendiente tiende a 0.
"""

import math
import random

import numpy as np

from ej11_mochila import es_primo, mayor_primo_menor_que, mochila_01


def medir_mochila(n=5, bmax=20, semilla=11):
    rng = random.Random(semilla)
    filas = []
    for b in range(1, bmax + 1):
        W = 2 ** b - 1
        pesos = [rng.randint(1, W) for _ in range(n)]
        valores = [rng.randint(1, 100) for _ in range(n)]
        cuenta = [0]
        mochila_01(W, pesos, valores, cuenta)
        filas.append((b, cuenta[0]))
    return filas


def medir_division(bmin=4, bmax=40):
    filas = []
    for b in range(bmin, bmax + 1):
        p = mayor_primo_menor_que(2 ** b)
        filas.append((b, es_primo(p)[1]))
    return filas


def pendiente(filas, desde=1):
    """Pendiente por mínimos cuadrados de log2(costo) contra b."""
    xs = np.array([b for b, _ in filas if b >= desde], dtype=float)
    ys = np.array([math.log2(c) for b, c in filas if b >= desde])
    return float(np.polyfit(xs, ys, 1)[0])


if __name__ == "__main__":
    m = medir_mochila()
    d = medir_division()
    print(f"{'b':>3} {'celdas (n=5)':>14} {'n·2^b':>12}")
    for b, c in m:
        print(f"{b:>3} {c:>14,} {5 * 2 ** b:>12,}")
    print(f"\npendiente de log2(celdas) contra b:     {pendiente(m):.4f}   (teoría: 1)")
    print(f"\n{'b':>3} {'primo':>14} {'divisiones':>12} {'2^(b/2)':>12}")
    for b, c in d[::4]:
        print(f"{b:>3} {mayor_primo_menor_que(2 ** b):>14,} {c:>12,} {2 ** (b / 2):>12,.0f}")
    print(f"\npendiente de log2(divisiones) contra b: {pendiente(d, 8):.4f}   (teoría: 1/2)")
