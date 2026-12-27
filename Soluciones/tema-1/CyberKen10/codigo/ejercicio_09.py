"""Ejercicio 9. La mezcla que ahorra una comparación, contra la mezcla normal."""
import random
from itertools import combinations


def mezclar(A, B):
    """La mezcla normal. Devuelve (salida, comparaciones)."""
    i = j = comparaciones = 0
    S = []
    while i < len(A) and j < len(B):
        comparaciones += 1
        if A[i] < B[j]:
            S.append(A[i])
            i += 1
        else:
            S.append(B[j])
            j += 1
    return S + A[i:] + B[j:], comparaciones


def mezcla_optimizada(A, B):
    """Deja de comparar cuando a A le queda un elemento: pone el resto de B y después
    ese elemento. Si B se acaba antes, vuelca lo que queda de A."""
    i = j = comparaciones = 0
    S = []
    while len(A) - i > 1 and j < len(B):
        comparaciones += 1
        if A[i] < B[j]:
            S.append(A[i])
            i += 1
        else:
            S.append(B[j])
            j += 1
    return S + B[j:] + A[i:], comparaciones


def entradas(n):
    """Todas las entradas distintas: qué n de los 2n valores van en A."""
    for idx in combinations(range(2 * n), n):
        yield list(idx), [v for v in range(2 * n) if v not in idx]


def torneo_atajo(A):
    """El segundo mayor del capítulo 5, §8, que se salta al rival de la primera ronda."""
    jugadores = [(x, []) for x in A]
    while len(jugadores) > 1:
        jugadores = [(a, va + [b]) if a > b else (b, vb + [a])
                     for (a, va), (b, vb) in zip(jugadores[::2], jugadores[1::2])]
    return max(jugadores[0][1][1:])


if __name__ == "__main__":
    print("todas las entradas con n = 2")
    for A, B in entradas(2):
        S, _ = mezcla_optimizada(A, B)
        print(f"    A = {A}  B = {B}  salida = {S}  {'bien' if S == sorted(S) else 'FALLA'}")

    print("\nexhaustivo")
    print(f"{'n':>3}{'entradas':>10}{'peor normal':>13}{'peor optimizada':>17}{'fallos':>9}{'%':>8}")
    for n in range(1, 9):
        total = fallos = peor_n = peor_o = 0
        for A, B in entradas(n):
            S, c = mezclar(A, B)
            assert S == list(range(2 * n))
            T, d = mezcla_optimizada(A, B)
            assert (T != S) == (A[-1] < B[-1])
            total, fallos = total + 1, fallos + (T != S)
            peor_n, peor_o = max(peor_n, c), max(peor_o, d)
        assert 2 * fallos == total and peor_o == 2 * n - 2 and peor_n == 2 * n - 1
        print(f"{n:>3}{total:>10}{peor_n:>13}{peor_o:>17}{fallos:>9}{100 * fallos / total:>7.1f}%")

    random.seed(9)
    pruebas = 4000
    print(f"\n{pruebas} pruebas al azar por fila: % de fallos de cada atajo")
    print(f"{'tamaño':>8}{'mezcla optimizada':>19}{'torneo con atajo':>18}")
    for n in [8, 64, 1024]:
        fm = ft = 0
        for _ in range(pruebas):
            V = random.sample(range(10 * n), 2 * n)
            A, B = sorted(V[:n]), sorted(V[n:])
            fm += mezcla_optimizada(A, B)[0] != sorted(V)
            W = V[:n]
            ft += torneo_atajo(W) != sorted(W)[-2]
        print(f"{n:>8}{100 * fm / pruebas:>18.2f}%{100 * ft / pruebas:>17.2f}%")
