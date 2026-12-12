"""Ejercicio 11: la mochila entera y el tamaño de la entrada en bits.

* mochila(pesos, valores, W): la programación dinámica clásica, contando celdas.
* bits_entrada(...): el tamaño de la entrada en binario.
* familia(n): n objetos con pesos y valores de n bits y W = 2^n - 1. El tamaño es
  Theta(n^2) bits y la tabla tiene (n + 1) * 2^n celdas: 2^Theta(sqrt(b)).
* division_de_prueba(N): primalidad por división, contando divisiones.

Comprueba la DP contra fuerza bruta y la cuenta de bits.

Uso:  python3 ej11_mochila.py
"""
import itertools
import math
import random


def mochila(pesos, valores, W):
    """Valor máximo con peso total <= W. Devuelve (valor, celdas calculadas)."""
    n = len(pesos)
    fila = [0] * (W + 1)                    # fila i: mejor valor con los i primeros objetos
    celdas = W + 1
    for i in range(n):
        nueva = fila[:]
        for c in range(W + 1):
            if pesos[i] <= c:
                nueva[c] = max(fila[c], fila[c - pesos[i]] + valores[i])
        fila = nueva
        celdas += W + 1
    return fila[W], celdas


def fuerza_bruta(pesos, valores, W):
    mejor = 0
    for elige in itertools.product([0, 1], repeat=len(pesos)):
        if sum(p for p, e in zip(pesos, elige) if e) <= W:
            mejor = max(mejor, sum(v for v, e in zip(valores, elige) if e))
    return mejor


def bits(x):
    return max(1, x.bit_length())


def bits_entrada(pesos, valores, W):
    """Tamaño en binario: cada número con sus bits (más un separador, que no cambia el orden)."""
    return sum(bits(p) + 1 for p in pesos) + sum(bits(v) + 1 for v in valores) + bits(W) + 1


def familia(n, rng):
    """n objetos con pesos y valores de exactamente n bits, y W = 2^n - 1."""
    pesos = [rng.randint(2 ** (n - 1), 2 ** n - 1) for _ in range(n)]
    valores = [rng.randint(2 ** (n - 1), 2 ** n - 1) for _ in range(n)]
    return pesos, valores, 2 ** n - 1


def division_de_prueba(N):
    """¿Es N primo? Devuelve (respuesta, divisiones)."""
    if N < 2:
        return False, 0
    d, div = 2, 0
    while d * d <= N:
        div += 1
        if N % d == 0:
            return False, div
        d += 1
    return True, div


def primo_de_bits(b, rng):
    """Un primo de exactamente b bits (por Bertrand existe)."""
    while True:
        N = rng.randint(2 ** (b - 1), 2 ** b - 1)
        if division_de_prueba(N)[0]:
            return N


def probar(rng):
    for _ in range(400):
        n = rng.randint(0, 10)
        pesos = [rng.randint(1, 20) for _ in range(n)]
        valores = [rng.randint(1, 30) for _ in range(n)]
        W = rng.randint(0, 60)
        v, celdas = mochila(pesos, valores, W)
        assert v == fuerza_bruta(pesos, valores, W)
        assert celdas == (n + 1) * (W + 1)
    for n in range(1, 14):
        P, V, W = familia(n, rng)
        b = bits_entrada(P, V, W)
        assert 2 * n * n <= b <= 2 * n * n + 3 * n + 1        # Theta(n^2)
    for N in range(2, 3000):
        assert division_de_prueba(N)[0] == all(N % d for d in range(2, N))


if __name__ == "__main__":
    rng = random.Random(11)
    probar(rng)
    print("pruebas: todas pasan (DP contra fuerza bruta, cuenta de bits, primalidad)\n")

    print("Mochila: la familia con pesos de n bits y W = 2^n - 1")
    print(f"{'n':>3} {'bits b':>7} {'celdas (n+1)(W+1)':>18} {'log2(celdas)':>13} "
          f"{'sqrt(b/2)':>10} {'b^2':>8}")
    for n in (4, 8, 12, 16, 18, 20):
        P, V, W = familia(n, rng)
        b = bits_entrada(P, V, W)
        celdas = (n + 1) * (W + 1)
        if n <= 16:
            assert mochila(P, V, W)[1] == celdas
        print(f"{n:>3} {b:>7} {celdas:>18,} {math.log2(celdas):>13.1f} "
              f"{math.sqrt(b / 2):>10.1f} {b * b:>8,}")
    print()

    print("Mismos n = 10 objetos, W con cada vez más bits (pesos de a lo sumo 8 bits)")
    print(f"{'bits de W':>10} {'bits b':>7} {'celdas':>14}")
    P = [rng.randint(1, 255) for _ in range(10)]
    V = [rng.randint(1, 255) for _ in range(10)]
    for bw in (8, 12, 16, 20, 24):
        W = 2 ** bw - 1
        print(f"{bw:>10} {bits_entrada(P, V, W):>7} {11 * (W + 1):>14,}")
    print()

    print("Primalidad por división: divisiones con un primo de b bits")
    print(f"{'b':>4} {'primo':>12} {'divisiones':>11} {'2^(b/2)':>9}")
    for b in (8, 12, 16, 20, 24, 28, 32):
        N = primo_de_bits(b, rng)
        print(f"{b:>4} {N:>12} {division_de_prueba(N)[1]:>11,} {2 ** (b / 2):>9,.0f}")
