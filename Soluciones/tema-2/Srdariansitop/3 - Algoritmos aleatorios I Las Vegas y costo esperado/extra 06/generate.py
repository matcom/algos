"""Ejercicio 6 (tema 2, clase 3): la entrada mala para el pivote del medio.

Con pivote A[len(A) // 2] y la partición de la §2 (que conserva el orden relativo),
construye A_n, una permutación de {0, ..., n-1} con la que quicksort hace n(n-1)/2
comparaciones: A_n se obtiene insertando 0 en la posición n // 2 de A_{n-1} + 1.
Comprueba la forma cerrada (los de la paridad de n-1 bajando, los otros subiendo),
las comparaciones para n hasta 1000, y cuenta por fuerza bruta las permutaciones que
alcanzan el peor caso (2^(n-1)) para n <= 9.
"""
import builtins
import math
import os
import random
import sys
from itertools import permutations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

sys.setrecursionlimit(20_000)
_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: rojo = pivote (siempre el mínimo), azul = elementos del subarreglo actual,
# verde = ya en su lugar, gris = referencias, naranja = permutaciones al azar.
ROJO, AZUL, VERDE, GRIS, NARANJA = "#d64545", "#2f6fdd", "#2e9e5b", "#7b8794", "#e08a1e"


# ----------------------------------------------------------------------------
# El código de la §2 con el pivote del medio
# ----------------------------------------------------------------------------
def quicksort(A, pivote, cuenta, registro=None):
    if len(A) <= 1:
        return list(A)
    x = pivote(A)
    cuenta[0] += len(A) - 1
    if registro is not None:
        registro.append((x, list(A)))
    menores = [a for a in A if a < x]
    iguales = [a for a in A if a == x]
    mayores = [a for a in A if a > x]
    return (quicksort(menores, pivote, cuenta, registro) + iguales
            + quicksort(mayores, pivote, cuenta, registro))


medio = lambda A: A[len(A) // 2]


def comparaciones(A):
    cuenta = [0]
    assert quicksort(A, medio, cuenta) == sorted(A)
    return cuenta[0]


# ----------------------------------------------------------------------------
# La construcción
# ----------------------------------------------------------------------------
def mala_recursiva(n):
    """A_0 = [], A_n = A_{n-1} + 1 con el 0 insertado en la posición n // 2."""
    A = []
    for k in range(1, n + 1):
        A = [x + 1 for x in A]
        A.insert(k // 2, 0)
    return A


def mala_cerrada(n):
    """Los valores de la paridad de n - 1, bajando; después los otros, subiendo."""
    baja = list(range(n - 1, -1, -2))
    sube = list(range(n - 2, -1, -2))[::-1]
    return baja + sube


def comprobar():
    print("A_n para n = 1..10:")
    for n in range(1, 11):
        print(f"  A_{n} = {mala_recursiva(n)}")

    N = 1000
    for n in range(0, N + 1):
        A = mala_cerrada(n)
        assert sorted(A) == list(range(n))
        assert comparaciones(A) == n * (n - 1) // 2, n
    print(f"forma cerrada es permutación y hace n(n-1)/2 comparaciones, n = 0..{N}: sí")
    for n in range(0, 301):
        assert mala_recursiva(n) == mala_cerrada(n)
    print("forma recursiva = forma cerrada, n = 0..300: sí")
    for n in [10, 100, 1000]:
        A = mala_cerrada(n)
        reg = []
        quicksort(A, medio, [0], reg)
        assert all(x == min(B) for x, B in reg)
        print(f"  n = {n:>4}: {comparaciones(A)} comparaciones = n(n-1)/2 = "
              f"{n * (n - 1) // 2}; todos los pivotes son el mínimo de su subarreglo")

    rng = random.Random(0)
    print("comparación con otras entradas (pivote del medio):")
    filas = []
    for n in [10, 100, 1000]:
        al_azar = sum(comparaciones(rng.sample(range(n), n)) for _ in range(50)) / 50
        exacta = 2 * (n + 1) * sum(1 / k for k in range(1, n + 1)) - 4 * n
        ordenada = comparaciones(list(range(n)))
        filas.append((n, n * (n - 1) // 2, al_azar, exacta, ordenada))
        print(f"  n = {n:>4}: A_n {n * (n - 1) // 2:>6}, al azar (media de 50) "
              f"{al_azar:8.1f}, 2(n+1)H_n - 4n = {exacta:8.1f}, ordenada {ordenada}")

    print("permutaciones de {0..n-1} con n(n-1)/2 comparaciones (fuerza bruta):")
    conteo = []
    for n in range(1, 10):
        c = sum(1 for P in permutations(range(n)) if comparaciones(list(P)) == n * (n - 1) // 2)
        conteo.append((n, c))
        assert c == 2 ** (n - 1)
        print(f"  n = {n}: {c} de {math.factorial(n)}  (2^(n-1) = {2 ** (n - 1)})")
    return filas, conteo


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1():
    """La construcción: A_n = (A_{n-1} + 1) con 0 insertado en n // 2."""
    nmax = 9
    fig, ax = plt.subplots(figsize=(10, 5.4))
    ax.set_xlim(-0.6, nmax + 3.6)
    ax.set_ylim(-0.6, nmax + 0.4)
    ax.axis("off")
    for n in range(1, nmax + 1):
        A = mala_recursiva(n)
        y = nmax - n
        ax.text(-0.3, y, f"A_{n}", ha="right", va="center", fontsize=10, weight="bold")
        for i, v in enumerate(A):
            col = ROJO if i == n // 2 else "#dbe7fb"
            ax.add_patch(plt.Rectangle((i, y - 0.38), 0.92, 0.76, fc=col, ec="black", lw=0.8))
            ax.text(i + 0.46, y, str(v), ha="center", va="center", fontsize=9,
                    color="white" if i == n // 2 else "black")
        ax.text(nmax + 0.3, y, f"0 en la posición {n // 2}", va="center", fontsize=8,
                color="#444")
    ax.set_title("A_n: se suma 1 a A_{n−1} y se inserta el 0 (rojo) en la posición del "
                 "medio, n // 2", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_construccion.png"), dpi=130)
    plt.close(fig)


def fig2():
    """Traza de quicksort sobre A_10: cada pivote del medio es el mínimo."""
    n = 10
    A = mala_cerrada(n)
    reg = []
    quicksort(A, medio, [0], reg)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    total = [0]

    def dibujar(t):
        ax.clear()
        ax.set_xlim(-0.5, n + 0.5)
        ax.set_ylim(-1.3, n + 1.6)
        ax.axis("off")
        if t < len(reg):
            x, B = reg[t]
            hechos = set(range(n)) - set(B)
            c = sum(len(Bj) - 1 for _, Bj in reg[:t + 1])
            texto = (f"subarreglo de {len(B)}: el del medio es {x}, el mínimo; "
                     f"cuesta {len(B) - 1}  →  total {c}")
        else:
            x, B, hechos = None, [], set(range(n))
            texto = f"terminado: {n * (n - 1) // 2} = n(n−1)/2 comparaciones"
        for i, v in enumerate(B):
            col = ROJO if v == x else AZUL
            ax.bar(i + len(hechos), v + 1, color=col, width=0.8)
            ax.text(i + len(hechos), v + 1.2, str(v), ha="center", fontsize=8)
        for j, v in enumerate(sorted(hechos)):
            ax.bar(j, v + 1, color=VERDE, width=0.8)
        ax.text(n / 2, -0.8, texto, ha="center", fontsize=9)
        ax.set_title(f"Quicksort con pivote A[len(A)//2] sobre A_{n} = {A}", fontsize=9)

    frames = len(reg) + 2
    anim = FuncAnimation(fig, dibujar, frames=frames, interval=900)
    anim.save(os.path.join(OUT, "fig2_traza.gif"), writer=PillowWriter(fps=1))
    plt.close(fig)


def fig3(filas):
    ns = list(range(2, 1001, 20))
    rng = random.Random(1)
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.plot(ns, [n * (n - 1) / 2 for n in ns], color=GRIS, lw=4, alpha=0.5,
            label="n(n−1)/2")
    ax.plot(ns, [comparaciones(mala_cerrada(n)) for n in ns], "o", color=ROJO, ms=3,
            label="A_n (medido)")
    ax.plot(ns, [comparaciones(rng.sample(range(n), n)) for n in ns], ".", color=NARANJA,
            label="permutación al azar")
    ax.plot(ns, [comparaciones(list(range(n))) for n in ns], "-", color=VERDE,
            label="arreglo ordenado")
    ax.set_yscale("log")
    ax.set_xlabel("n")
    ax.set_ylabel("comparaciones")
    ax.set_title("Pivote del medio: A_n alcanza el peor caso para todo n")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_comparaciones.png"), dpi=130)
    plt.close(fig)


def fig4(conteo):
    fig, ax = plt.subplots(figsize=(7, 4))
    ns = [n for n, _ in conteo]
    ax.semilogy(ns, [math.factorial(n) for n in ns], "s-", color=GRIS, label="n! (todas)")
    ax.semilogy(ns, [c for _, c in conteo], "o-", color=ROJO,
                label="con n(n−1)/2 comparaciones (fuerza bruta)")
    ax.semilogy(ns, [2 ** (n - 1) for n in ns], ":", color="black", label="2^(n−1)")
    ax.set_xlabel("n")
    ax.set_ylabel("permutaciones")
    ax.set_title("Cuántas entradas son peores casos")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_cuantas_malas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    filas, conteo = comprobar()
    fig1()
    fig2()
    fig3(filas)
    fig4(conteo)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
